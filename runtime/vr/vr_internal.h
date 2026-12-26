// What the files of runtime/vr/ share: the OpenXR instance and system vr.c keeps for the whole run, the session
// xr_vulkan.c runs, and the views vr_camera.c gives the game.
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <openxr/openxr.h>

XrInstance vr_xr_instance(void);  // XR_NULL_HANDLE unless vr_enabled()
XrSystemId vr_xr_system(void);

// "[vr] what failed: XR_ERROR_..." through the runtime's own names; false when r failed
bool vr_xr_ok(XrResult r, const char *what);

// VR stops for the rest of the run (the session was lost, a call failed): the game goes on flat
void vr_disable(const char *why);

// xr_vulkan.c: the session, its LOCAL space, and when the frame being made now should be shown (0 before frames)
bool vr_session_running(void);
XrSession vr_xr_session(void);
XrSpace vr_xr_local(void);
XrSpace vr_xr_view(void);  // the head (VIEW)
XrTime vr_next_display_time(void);

// What a frame was drawn as (vr_camera.c): the head's view in play (world), for one eye (0 left, 1 right) or both
// (-1), with the pose (LOCAL space) and the frustum the camera was given; else the virtual screen.
typedef struct {
    bool world;
    int eye;
    uint64_t pair_id; // nonzero id shared by the two images that may be composed together
    XrPosef pose;
    XrFovf fov;
    XrTime located;   // the display time the pose (and the hands drawn with it) was located for
    bool quick;       // a quick menu (weapons, runes) over play: the eyes keep their last pictures of the world under it
    bool hold;        // a screen frame the world latch kept off the eyes (the game's camera in it): not shown, the
                      // headset keeps the previous picture
} vr_view;

// vr_input.c: the controllers' actions on the session (at its start)
void vr_input_setup(XrSession session);

// the frame being presented now (the queue thread), in the order the game presented them
bool vr_present_take(vr_view *out);
void vr_window_aspect(float width_over_height);
