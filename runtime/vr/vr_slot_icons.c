// The pictures of the body slots' guide (Options > VR > Body slot guide; BetterVR 1.0.3's guide of the held items, our
// own): what is at the right shoulder (the equipped weapon), the left one (the bow) and the left hip (the Sheikah
// Slate), each the game's own inventory picture out of the player's files on a dark disc. The game's thread names the
// items (runtime/quick_drop_action.c), a thread of its own reads and scales the pictures (a file and its unpacking:
// not in a frame), the headset's frame copies them (xr_vulkan.c).
#ifdef SW_VR
#include <math.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdlib.h>
#include <string.h>
#include "items.h"
#include "rt.h"
#include "vr_slot_icons.h"

static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static struct {
    char want[VR_ICONS][100], have[VR_ICONS][100];
    uint8_t px[VR_ICONS][VR_ICON_SIZE * VR_ICON_SIZE * 4];
    bool ok[VR_ICONS], busy;
    uint32_t gen;
} ic;

// the disc and, over it, the picture kept in its middle (averaged down: the pictures are larger than their place)
static void compose(uint8_t *out, const uint8_t *src, int w, int h) {
    const int S = VR_ICON_SIZE;
    const float inner = S * 0.72f, scale = (w > h ? w : h) / inner;
    for (int y = 0; y < S; y++)
        for (int x = 0; x < S; x++) {
            float dx = (x + 0.5f) / S * 2 - 1, dy = (y + 0.5f) / S * 2 - 1, r = sqrtf(dx * dx + dy * dy);
            float edge = (1 - r) * S / 2, cover = edge < 0 ? 0 : edge > 1 ? 1 : edge;
            float rim = (r - 0.92f) * S / 2;
            rim = rim < 0 ? 0 : rim > 1 ? 1 : rim;
            float c[3] = {18 + rim * 190, 30 + rim * 200, 46 + rim * 209}, a = cover * (0.72f + 0.28f * rim);
            float x0 = (x - S / 2.0f) * scale + w / 2.0f, y0 = (y - S / 2.0f) * scale + h / 2.0f;
            float sum[4] = {0};
            int n = 0;
            for (int v = (int)floorf(y0); v < y0 + scale; v++)
                for (int u = (int)floorf(x0); u < x0 + scale; u++, n++) {
                    if (u < 0 || v < 0 || u >= w || v >= h) continue;
                    const uint8_t *s = src + 4 * (v * w + u);
                    for (int k = 0; k < 3; k++) sum[k] += s[k] * (s[3] / 255.0f);
                    sum[3] += s[3] / 255.0f;
                }
            float sa = n ? sum[3] / n * cover : 0, oa = sa + a * (1 - sa);
            uint8_t *q = out + 4 * (y * S + x);
            for (int k = 0; k < 3; k++) {
                float pc = sum[3] > 0 ? sum[k] / sum[3] : 0;
                q[k] = (uint8_t)(oa > 0 ? (pc * sa + c[k] * a * (1 - sa)) / oa + 0.5f : 0);
            }
            q[3] = (uint8_t)(oa * 255 + 0.5f);
        }
}

static void *reader(void *arg) {
    (void)arg;
    pthread_mutex_lock(&lock);
    for (;;) {
        int i = 0;
        while (i < VR_ICONS && !strcmp(ic.want[i], ic.have[i])) i++;
        if (i == VR_ICONS) break;
        char name[100];
        memcpy(name, ic.want[i], sizeof name);
        pthread_mutex_unlock(&lock);
        int w = 0, h = 0;
        unsigned char *src = *name ? items_icon_of(name, &w, &h) : NULL;
        uint8_t *cell = src ? malloc(sizeof ic.px[0]) : NULL;
        if (cell) compose(cell, src, w, h);
        free(src);
        pthread_mutex_lock(&lock);
        memcpy(ic.have[i], name, sizeof name);
        ic.ok[i] = cell != NULL;
        if (cell) memcpy(ic.px[i], cell, sizeof ic.px[0]);
        free(cell);
        ic.gen++;
        LOG("[vr] slot guide: %s at the %s%s\n", *name ? name : "nothing",
            i == VR_ICON_WEAPON ? "right shoulder" : i == VR_ICON_BOW ? "left shoulder" : "left hip",
            *name && !ic.ok[i] ? " (no picture of it: a plain disc)" : "");
    }
    ic.busy = false;
    pthread_mutex_unlock(&lock);
    return NULL;
}

void vr_slot_icons_want(const char *weapon, const char *bow) {
    const char *names[VR_ICONS] = {weapon, bow, "Obj_DRStone_Get"};
    pthread_mutex_lock(&lock);
    bool changed = false;
    for (int i = 0; i < VR_ICONS; i++) {
        char n[100] = "";
        strncpy(n, names[i] ? names[i] : "", sizeof n - 1);
        memcpy(ic.want[i], n, sizeof n);
        changed |= strcmp(ic.want[i], ic.have[i]) != 0;
    }
    if (changed && !ic.busy) {
        pthread_t t;
        if (!pthread_create(&t, NULL, reader, NULL)) pthread_detach(t), ic.busy = true;
    }
    pthread_mutex_unlock(&lock);
}

uint32_t vr_slot_icons_state(void) {
    pthread_mutex_lock(&lock);
    uint32_t g = ic.gen;
    pthread_mutex_unlock(&lock);
    return g;
}

// (only while the picture is of what is there now: not the last weapon's for the moment the next one's is read)
bool vr_slot_icon_ready(int i) {
    if (i < 0 || i >= VR_ICONS) return false;
    pthread_mutex_lock(&lock);
    bool ok = ic.ok[i] && !strcmp(ic.want[i], ic.have[i]);
    pthread_mutex_unlock(&lock);
    return ok;
}

// side by side into p (VR_ICONS * VR_ICON_SIZE wide); those of `faded` (a bit each) see-through: already in Link's hand
void vr_slot_icons_copy(uint8_t *p, uint32_t faded, bool bgr) {
    pthread_mutex_lock(&lock);
    for (int i = 0; i < VR_ICONS; i++)
        for (int y = 0; y < VR_ICON_SIZE; y++)
            for (int x = 0; x < VR_ICON_SIZE; x++) {
                const uint8_t *s = ic.px[i] + 4 * (y * VR_ICON_SIZE + x);
                uint8_t *q = p + 4 * ((size_t)y * VR_ICONS * VR_ICON_SIZE + i * VR_ICON_SIZE + x);
                q[0] = s[bgr ? 2 : 0], q[1] = s[1], q[2] = s[bgr ? 0 : 2];
                q[3] = !ic.ok[i] ? 0 : faded >> i & 1 ? (uint8_t)(s[3] * 0.4f) : s[3];
            }
    pthread_mutex_unlock(&lock);
}
#endif
