// VR mode: SAVAGEWIND_VR, the OpenXR instance and the headset (system). The instance is kept for the whole run;
// runtime/vr/xr_vulkan.c makes the Vulkan device and the session on it (docs/VR.md).
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <openxr/openxr.h>

#ifdef VR_TEST_BUILD  // (tests/vr/test_vr_init.c builds this file alone, without the rest of the runtime)
#define LOG(...) fprintf(stderr, __VA_ARGS__)
#else
#include "../rt.h"
#include "../settings.h"
#endif
#include "vr.h"
#include "vr_internal.h"
#include "vr_options.h"

static bool oculus_runtime;   // (Meta's own PC runtime: its hands' angular velocity needs BetterVR's fix)
bool vr_runtime_is_oculus(void) { return oculus_runtime; }

#define VULKAN_ENABLE2 "XR_KHR_vulkan_enable2"
#define COMPOSITION_DEPTH "XR_KHR_composition_layer_depth"

static bool asked, enabled;
static char status[192] = "off";
static XrInstance g_inst = XR_NULL_HANDLE;
static XrSystemId g_system = XR_NULL_SYSTEM_ID;
static bool g_depth;

bool vr_enabled(void) { return enabled; }
const char *vr_status_text(void) { return status; }
XrInstance vr_xr_instance(void) { return enabled ? g_inst : XR_NULL_HANDLE; }
XrSystemId vr_xr_system(void) { return g_system; }
bool vr_depth_enabled(void) { return enabled && g_depth; }

// A runtime failure, a lost session or instance: the session cannot go on (the runtime may already have let go of its
// swapchains' memory). xr_vulkan.c ends it at its next frame and the game goes on flat - copying into those images went
// on before, and a Quest 3 through Virtual Desktop lost the Vulkan device ("address write invalid 0") right after a
// runtime failure.
static volatile int g_xr_fatal;
const char *vr_xr_fatal(void) {
    return g_xr_fatal == 1 ? "the runtime failed" : g_xr_fatal == 2 ? "the session was lost" :
           g_xr_fatal == 3 ? "the runtime went away" : NULL;
}

bool vr_xr_ok(XrResult r, const char *what) {
    if (XR_SUCCEEDED(r)) return true;
    if (!g_xr_fatal)
        g_xr_fatal = r == XR_ERROR_RUNTIME_FAILURE ? 1 : r == XR_ERROR_SESSION_LOST ? 2 : r == XR_ERROR_INSTANCE_LOST ? 3 : 0;
    char name[XR_MAX_RESULT_STRING_SIZE] = "";
    if (g_inst == XR_NULL_HANDLE || XR_FAILED(xrResultToString(g_inst, r, name))) snprintf(name, sizeof name, "%d", (int)r);
    LOG("[vr] %s: %s\n", what, name);
    return false;
}

void vr_instance_release(void) {   // (xr_vulkan.c vr_release: the session gone first)
    enabled = false;
    if (g_inst != XR_NULL_HANDLE) xrDestroyInstance(g_inst);
    g_inst = XR_NULL_HANDLE;
}

void vr_disable(const char *why) {
    if (!enabled) return;
    enabled = false;
    snprintf(status, sizeof status, "stopped: %s", why);
    LOG("[vr] VR stopped (%s): the game goes on flat\n", why);
}

static bool env_on(const char *name) {
    const char *v = getenv(name);
    return v && *v && strcmp(v, "0") != 0 && strcmp(v, "off") != 0;
}

static bool env_off(const char *name) {
    const char *v = getenv(name);
    return v && (!strcmp(v, "0") || !strcmp(v, "off"));
}

static bool vr_requested(void) {
    const char *v = getenv("SAVAGEWIND_VR");
#ifdef SW_VR_DEFAULT
    if (!v) return true;
#endif
    return v && *v && !env_off("SAVAGEWIND_VR");
}

static bool runtime_has(const char *ext) {
    uint32_t n = 0;
    if (XR_FAILED(xrEnumerateInstanceExtensionProperties(NULL, 0, &n, NULL)) || !n) return false;
    XrExtensionProperties *p = calloc(n, sizeof *p);
    for (uint32_t i = 0; i < n; i++) p[i].type = XR_TYPE_EXTENSION_PROPERTIES;
    bool has = false;
    if (XR_SUCCEEDED(xrEnumerateInstanceExtensionProperties(NULL, n, &n, p)))
        for (uint32_t i = 0; i < n; i++) has |= !strcmp(p[i].extensionName, ext);
    free(p);
    return has;
}

// The window in the shape of the headset's eye images (the world is drawn in the headset's field, in the window's shape:
// runtime/vr/vr_camera.c), SAVAGEWIND_VR_HEIGHT lines high (1440). For this run only: savagewind.ini keeps its own.
static float eye_aspect;   // the headset's eye images, width over height (window_for_headset)

// Options > VR > Eye resolution, live: the game draws at g_settings.window_w x _h in VR whatever the window
// (nvn/vulkan/device.c), and the headset's swapchains follow the picture's size (xr_vulkan.c put_into)
void vr_eye_resolution_live(int h) {
#ifndef VR_TEST_BUILD
    if (!vr_enabled() || !(eye_aspect > 0.1f)) return;
    if (!h) h = 1440;
    if (h < 360 || h > 4096) return;
    int w = (int)((double)h * eye_aspect + 0.5) & ~1;
    if (w == g_settings.window_w && h == g_settings.window_h) return;
    LOG("[vr] eye resolution: %dx%d, from now on\n", w, h);
    g_settings.window_w = w, g_settings.window_h = h;
#else
    (void)h;
#endif
}

static void window_for_headset(void) {
    XrViewConfigurationView v[2] = {{XR_TYPE_VIEW_CONFIGURATION_VIEW}, {XR_TYPE_VIEW_CONFIGURATION_VIEW}};
    uint32_t n = 0;
    if (XR_FAILED(xrEnumerateViewConfigurationViews(g_inst, g_system, XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO, 2, &n,
                                                    v)) || n != 2 || !v[0].recommendedImageRectHeight)
        return;
#ifndef VR_TEST_BUILD
    int h = vr_opt(VR_OPT_EYE_RES);   // (Options > VR > Eye resolution; SAVAGEWIND_VR_HEIGHT wins)
    if (!h) h = 1440;
#else
    const char *e = getenv("SAVAGEWIND_VR_HEIGHT");
    int h = e && *e ? atoi(e) : 1440;
#endif
    if (h < 360 || h > 4096) h = 1440;
    eye_aspect = (float)v[0].recommendedImageRectWidth / (float)v[0].recommendedImageRectHeight;
    int w = (int)((double)h * v[0].recommendedImageRectWidth / v[0].recommendedImageRectHeight + 0.5) & ~1;
    LOG("[vr] headset eye images %ux%u: window %dx%d\n", v[0].recommendedImageRectWidth, v[0].recommendedImageRectHeight,
        w, h);
#ifndef VR_TEST_BUILD
    g_settings.window_w = w, g_settings.window_h = h;
    // Stereo draws the eyes in turn: TAA keeps a history per eye (runtime/nvn/vulkan/exec.c mvec_taa, mvec.c: each
    // eye's previous frame is two back). SAVAGEWIND_VR_TAA=0: SMAA in its place for this run, as before.
    const char *st = getenv("SAVAGEWIND_VR_STEREO"), *ta = getenv("SAVAGEWIND_VR_TAA");
    if (!(st && *st == '0') && ta && *ta == '0' && g_settings.antialias == AA_TAA) {
        g_settings.antialias = AA_SMAA;
        LOG("[vr] stereo: SMAA in place of TAA for this run (TAA would blend the eyes)\n");
    }
#endif
}

static void stay_flat(const char *fmt, const char *detail) {
    snprintf(status, sizeof status, fmt, detail);
    LOG("[vr] VR asked for, but %s: staying flat\n", status);
    if (g_inst != XR_NULL_HANDLE) xrDestroyInstance(g_inst);
    g_inst = XR_NULL_HANDLE;
}

void vr_init(void) {
    if (asked) return;
    asked = true;
    if (!vr_requested()) return;

    XrInstanceCreateInfo ci = {XR_TYPE_INSTANCE_CREATE_INFO};
    snprintf(ci.applicationInfo.applicationName, sizeof ci.applicationInfo.applicationName, "BOTW VR");
    snprintf(ci.applicationInfo.engineName, sizeof ci.applicationInfo.engineName, "Savage Wind");
    ci.applicationInfo.apiVersion = XR_MAKE_VERSION(1, 0, 0);
    bool vulkan = runtime_has(VULKAN_ENABLE2);
    // (opt-in, SAVAGEWIND_VR_DEPTH=1: a Quest 3 run through Virtual Desktop with it on lost the Vulkan device right after
    // the world came up; until a headset run shows it working, the eyes go without their depth)
    g_depth = vulkan && runtime_has(COMPOSITION_DEPTH) && env_on("SAVAGEWIND_VR_DEPTH");
    const char *ext[8] = {VULKAN_ENABLE2};
    uint32_t n_ext = vulkan ? 1 : 0;
    if (g_depth) ext[n_ext++] = COMPOSITION_DEPTH;
    // the controllers whose profiles come with an extension (vr_input.c profiles): without it enabled a runtime refuses
    // their bindings - a Pico's or a Vive Cosmos' on a runtime that knows them natively had none of ours (C29, 2026-12-18)
    static const char *const controllers[] = {"XR_BD_controller_interaction", "XR_HTC_vive_cosmos_controller_interaction"};
    // (SAVAGEWIND_VR_CONTROLLER_EXTS=0: not enabled, as before)
    bool ctl_ext = !(getenv("SAVAGEWIND_VR_CONTROLLER_EXTS") && *getenv("SAVAGEWIND_VR_CONTROLLER_EXTS") == '0');
    for (size_t i = 0; vulkan && ctl_ext && i < sizeof controllers / sizeof *controllers; i++)
        if (runtime_has(controllers[i])) ext[n_ext++] = controllers[i];
    ci.enabledExtensionCount = n_ext;
    ci.enabledExtensionNames = ext;
    XrResult r = xrCreateInstance(&ci, &g_inst);
    if (XR_FAILED(r)) {
        char code[32];
        snprintf(code, sizeof code, "%d", (int)r);
        g_inst = XR_NULL_HANDLE;
        stay_flat("no runtime (xrCreateInstance %s)", code);
        return;
    }
    XrInstanceProperties ip = {XR_TYPE_INSTANCE_PROPERTIES};
    xrGetInstanceProperties(g_inst, &ip);
    oculus_runtime = !strcmp(ip.runtimeName, "Oculus");
    char runtime[160];
    snprintf(runtime, sizeof runtime, "%s %u.%u.%u", ip.runtimeName, XR_VERSION_MAJOR(ip.runtimeVersion),
             XR_VERSION_MINOR(ip.runtimeVersion), XR_VERSION_PATCH(ip.runtimeVersion));
    {   // what the runtime offers (what a headset's first run tells: space warp, foveation, depth layers...)
        uint32_t n = 0;
        if (XR_SUCCEEDED(xrEnumerateInstanceExtensionProperties(NULL, 0, &n, NULL)) && n) {
            XrExtensionProperties *p = calloc(n, sizeof *p);
            for (uint32_t i = 0; i < n; i++) p[i].type = XR_TYPE_EXTENSION_PROPERTIES;
            if (XR_SUCCEEDED(xrEnumerateInstanceExtensionProperties(NULL, n, &n, p))) {
                char line[2048];
                int k = 0;
                for (uint32_t i = 0; i < n && k < (int)sizeof line - 80; i++)
                    k += snprintf(line + k, sizeof line - k, "%s%s", i ? " " : "", p[i].extensionName);
                LOG("[vr] runtime %s offers %u extensions: %s\n", runtime, n, line);
            }
            free(p);
        }
    }
    if (!vulkan) {
        stay_flat("runtime %s has no XR_KHR_vulkan_enable2", runtime);
        return;
    }
    XrSystemGetInfo gi = {XR_TYPE_SYSTEM_GET_INFO, NULL, XR_FORM_FACTOR_HEAD_MOUNTED_DISPLAY};
    r = xrGetSystem(g_inst, &gi, &g_system);
    if (XR_FAILED(r)) {  // (XR_ERROR_FORM_FACTOR_UNAVAILABLE: the headset is off or not connected)
        char why[200];
        snprintf(why, sizeof why, "%s found no headset (xrGetSystem %d)", runtime, (int)r);
        stay_flat("runtime %s", why);
        return;
    }
    XrSystemProperties sp = {XR_TYPE_SYSTEM_PROPERTIES};
    xrGetSystemProperties(g_inst, g_system, &sp);
    snprintf(status, sizeof status, "runtime %s, headset %s", runtime, sp.systemName);
    enabled = true;
    LOG("[vr] OpenXR %s\n", status);
    LOG("[vr] composition depth %s\n", g_depth ? "enabled (SAVAGEWIND_VR_DEPTH=1)" :
        runtime_has(COMPOSITION_DEPTH) ? "off (SAVAGEWIND_VR_DEPTH=1 turns it on)" : "unavailable");
    window_for_headset();
}
