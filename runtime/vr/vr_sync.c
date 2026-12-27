// Synchronous stereo (in progress, docs/vr/SYNC_STEREO.md): one game frame a stereo pair, its draws translated once
// for each eye, the right eye's with its own camera. As BetterVR 1.0.1 does on the Wii U (its Cemu repeats every draw
// of a stereo scope for the right view, with the right view's constants: resources/BreathOfTheWild_BetterVR/src and its
// Cemu's LatteView.cpp), here the translating thread (runtime/nvn/vulkan/exec.c) would run the frame's command lists
// twice.
//
// Step 1, the census (SAVAGEWIND_VR_SYNC_CENSUS=1): where the game's camera is in the constant buffers its draws read.
// Every few seconds, for one short window, each constant buffer a draw binds is searched for the view matrices of the
// last frames (sead::Camera's Matrix34f at camera + 0x8, row-major 3x4, read here when rt_lookat is called next: the
// game updates it right after) in the shapes the shaders may use: a row of the view (with its translation), minus its
// third row (the w row of a view-projection), a column (the inverse view's rows, or a column-major view), the eye's
// position, the view direction, and three numbers proportional to it (a view-projection's z row). Logged as
// "[vr-sync] census": shader, stage, buffer, offset, what was found, how many times, the target's size.
#include <math.h>
#include <pthread.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../rt.h"

uint64_t plat_now_ns(void);

#define RING 6
static float ring[RING][12];
static int ring_n, ring_head;
static pthread_mutex_t ring_lock = PTHREAD_MUTEX_INITIALIZER;

static int census_on(void) {
    static int on = -1;
    if (on < 0) on = getenv("SAVAGEWIND_VR_SYNC_CENSUS") && *getenv("SAVAGEWIND_VR_SYNC_CENSUS") == '1';
    return on;
}

// sead::LookAtCamera::doUpdateMatrix's view (row-major 3x4) from eye, at, up: z = eye - at, x = up x z, y = z x x
void vr_sync_lookat_matrix(const float *f, float *m) {
    float z[3] = {f[0] - f[3], f[1] - f[4], f[2] - f[5]};
    float zl = sqrtf(z[0] * z[0] + z[1] * z[1] + z[2] * z[2]);
    for (int i = 0; i < 3; i++) z[i] /= zl;
    float x[3] = {f[7] * z[2] - f[8] * z[1], f[8] * z[0] - f[6] * z[2], f[6] * z[1] - f[7] * z[0]};
    float xl = sqrtf(x[0] * x[0] + x[1] * x[1] + x[2] * x[2]);
    for (int i = 0; i < 3; i++) x[i] /= xl;
    float y[3] = {z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]};
    const float *r[3] = {x, y, z};
    for (int i = 0; i < 3; i++) {
        m[4 * i] = r[i][0], m[4 * i + 1] = r[i][1], m[4 * i + 2] = r[i][2];
        m[4 * i + 3] = -(r[i][0] * f[0] + r[i][1] * f[1] + r[i][2] * f[2]);
    }
}

// (SAVAGEWIND_VR_SYNC_CHECK=1) the view the last camera was given (vr_camera_lookat's output), to compare with the
// matrix the game made from it (vr_sync_note_camera, at the camera's next update)
static float last_out[9];
static bool last_out_ok;
void vr_sync_note_out(const float *f) { memcpy(last_out, f, sizeof last_out), last_out_ok = true; }

// rt_lookat (vr_camera_lookat), before the game recomputes the view: the matrix there is the one it computed last time
void vr_sync_note_camera(const float *f) {
    const float *m = (const float *)((const char *)f - 0x38 + 0x8);
    static int check = -1;
    if (check < 0) check = getenv("SAVAGEWIND_VR_SYNC_CHECK") && *getenv("SAVAGEWIND_VR_SYNC_CHECK") == '1';
    if (check && last_out_ok) {
        static uint64_t said, n;
        static float worst;
        float mine[12], d = 0;
        vr_sync_lookat_matrix(last_out, mine);
        for (int i = 0; i < 12; i++) d = fmaxf(d, fabsf(mine[i] - m[i]) / (1 + fabsf(m[i])));
        worst = fmaxf(worst, d), n++;
        uint64_t now = plat_now_ns();
        if (now - said > 2000000000ull) {
            said = now;
            LOG("[vr-sync] check: the view from eye/at/up against the game's, worst relative difference %.2e over %llu "
                "(game row0 %.6f %.6f %.6f %.4f, ours %.6f %.6f %.6f %.4f)\n", worst, (unsigned long long)n, m[0], m[1],
                m[2], m[3], mine[0], mine[1], mine[2], mine[3]);
            worst = 0, n = 0;
        }
    }
    if (!census_on()) return;
    float n = m[0] * m[0] + m[1] * m[1] + m[2] * m[2];
    if (!(n > 0.98f && n < 1.02f)) return;   // (not a rotation yet)
    // (cameras along the axes - the cube map's faces - are not the view, and match every identity matrix)
    if (fabsf(m[0]) > 0.999f || fabsf(m[0]) < 1e-3f || fabsf(m[2]) < 1e-3f || fabsf(m[9]) < 1e-3f) return;
    pthread_mutex_lock(&ring_lock);
    int last = (ring_head + RING - 1) % RING;
    if (!ring_n || memcmp(ring[last], m, 48)) {
        memcpy(ring[ring_head], m, 48);
        ring_head = (ring_head + 1) % RING;
        if (ring_n < RING) ring_n++;
    }
    pthread_mutex_unlock(&ring_lock);
}

enum { K_ROW0, K_ROW1, K_ROW2, K_NEGROW2, K_COL0, K_COL1, K_COL2, K_COLS4, K_EYE, K_DIR, K_ZPROP, K_COUNT };
static const char *const kname[K_COUNT] = {"row0", "row1", "row2", "-row2", "col0", "col1", "col2", "colmajor",
                                           "eye", "dir", "zprop"};

typedef struct { uint64_t prog; uint32_t off; uint8_t stage, k, kind, used; uint32_t count, w, h; } Hit;
#define NHIT 4096
static Hit hits[NHIT];
static uint64_t win_start, next_win, windows, buffers_scanned;
static bool in_win;

static bool close1(float a, float b) { return fabsf(a - b) <= 2e-5f + 2e-5f * fabsf(b); }

static void note(uint64_t prog, int stage, int k, uint32_t off, int kind, int w, int h) {
    uint64_t key = (prog * 31 + stage) * 131 + k * 7 + kind + (uint64_t)off * 2654435761u;
    for (int i = 0; i < 64; i++) {
        Hit *e = &hits[(key + i) % NHIT];
        if (e->used && e->prog == prog && e->off == off && e->stage == stage && e->k == k && e->kind == kind) {
            e->count++;
            return;
        }
        if (!e->used) {
            *e = (Hit){prog, off, (uint8_t)stage, (uint8_t)k, (uint8_t)kind, 1, 1, (uint32_t)w, (uint32_t)h};
            return;
        }
    }
}

static int cmp_hit(const void *a, const void *b) {
    const Hit *x = a, *y = b;
    if (x->used != y->used) return y->used - x->used;
    if (x->prog != y->prog) return x->prog < y->prog ? -1 : 1;
    if (x->stage != y->stage) return x->stage - y->stage;
    if (x->k != y->k) return x->k - y->k;
    return x->off < y->off ? -1 : x->off > y->off;
}

static void report(void) {
    int n = 0;
    for (int i = 0; i < NHIT; i++) n += hits[i].used;
    qsort(hits, NHIT, sizeof *hits, cmp_hit);
    LOG("[vr-sync] census %llu: %llu buffers searched, %d places with the camera in them\n", (unsigned long long)windows,
        (unsigned long long)buffers_scanned, n);
    for (int i = 0; i < n; i++) {
        Hit *e = &hits[i];
        LOG("[vr-sync]   shader %llx stage %d cbuf %d +%#x %s x%u (target %ux%u)\n", (unsigned long long)e->prog, e->stage,
            e->k, e->off, kname[e->kind], e->count, e->w, e->h);
    }
    memset(hits, 0, sizeof hits);
    buffers_scanned = 0;
}

// exec.c cbuf_info: constant buffer k of a draw's stage, its bytes as the draw will read them
void vr_sync_census(uint64_t prog, int stage, int k, const void *data, uint64_t size, int w, int h) {
    if (!census_on()) return;
    uint64_t now = plat_now_ns();
    if (!next_win) next_win = now + 20000000000ull;   // (the first after 20 s: in play)
    if (now >= next_win) {
        win_start = now;
        next_win = now + 4000000000ull;
        in_win = true;
    }
    if (!in_win) return;
    if (now - win_start > 30000000ull) {   // (a window: 30 ms, about a pair of frames)
        in_win = false;
        if (++windows % 3 == 0) report();   // (three windows a report)
        return;
    }
    float m[RING][12];
    int nm;
    pthread_mutex_lock(&ring_lock);
    nm = ring_n;
    memcpy(m, ring, sizeof m);
    pthread_mutex_unlock(&ring_lock);
    if (!nm) return;
    buffers_scanned++;
    const float *d = data;
    int n = (int)(size / 4);
    for (int j = 0; j < nm; j++) {
        const float *v = m[j];
        float eye[3];   // e = -R^T t
        for (int a = 0; a < 3; a++) eye[a] = -(v[0 + a] * v[3] + v[4 + a] * v[7] + v[8 + a] * v[11]);
        for (int i = 0; i + 3 <= n; i++) {
            float x = d[i];
            if (x == 0 || !isfinite(x)) continue;
            for (int r = 0; r < 3; r++)   // rows (with their translation)
                if (i + 4 <= n && close1(x, v[4 * r]) && close1(d[i + 1], v[4 * r + 1]) && close1(d[i + 2], v[4 * r + 2]) &&
                    close1(d[i + 3], v[4 * r + 3]) && fabsf(v[4 * r]) > 1e-3f)
                    note(prog, stage, k, i * 4, K_ROW0 + r, w, h);
            if (i + 4 <= n && close1(x, -v[8]) && close1(d[i + 1], -v[9]) && close1(d[i + 2], -v[10]) && close1(d[i + 3], -v[11]))
                note(prog, stage, k, i * 4, K_NEGROW2, w, h);
            for (int col = 0; col < 3; col++)   // columns contiguous: the inverse view's rows
                if (close1(x, v[col]) && close1(d[i + 1], v[4 + col]) && close1(d[i + 2], v[8 + col]) && fabsf(v[col]) > 1e-3f)
                    note(prog, stage, k, i * 4, K_COL0 + col, w, h);
            if (i + 9 <= n && close1(x, v[0]) && close1(d[i + 4], v[1]) && close1(d[i + 8], v[2]) && close1(d[i + 1], v[4]) &&
                fabsf(v[0]) > 1e-3f)   // column-major (stride 4)
                note(prog, stage, k, i * 4, K_COLS4, w, h);
            if (close1(x, eye[0]) && close1(d[i + 1], eye[1]) && close1(d[i + 2], eye[2]))
                note(prog, stage, k, i * 4, K_EYE, w, h);
            if (close1(x, -v[8]) && close1(d[i + 1], -v[9]) && close1(d[i + 2], -v[10]) && !(i + 4 <= n && close1(d[i + 3], -v[11])))
                note(prog, stage, k, i * 4, K_DIR, w, h);   // (the view direction: minus the third row)
            if (fabsf(v[8]) > 0.05f && fabsf(v[10]) > 0.05f) {   // proportional to the third row, not equal (+-)
                float s = x / v[8];
                if (fabsf(s) > 1e-3f && !close1(fabsf(s), 1) && close1(d[i + 1], s * v[9]) && close1(d[i + 2], s * v[10]))
                    note(prog, stage, k, i * 4, K_ZPROP, w, h);
            }
        }
    }
}

// ---- the right eye's pass (SAVAGEWIND_VR_SYNC=1) ----
// vr_camera.c, for each left frame: its camera (f0: eye, at, up as given to the game), the right eye's (f1) and each
// eye's field (tan half-width, half-height, centre x, y) - kept by pair id until the translator's replay of the frame
typedef struct { uint64_t id, serial; float f0[9], f1[9], t0[4], t1[4], vl[12], il[12], pl[16]; bool pl_ok; } SyncFrame;
static uint64_t rp_id;   // (the frame whose camera the patch has loaded: the one being translated)
static void inv_view(const float *v, float *o);
#define SYNC_FRAMES 64   // (a frame can hold several: one per camera the game makes in it)
static SyncFrame frames[SYNC_FRAMES];
static unsigned frames_next;
static unsigned frames_ver;   // (counts the records made: vr_sync_camera_rows' copy of them)
static pthread_mutex_t frames_lock = PTHREAD_MUTEX_INITIALIZER;

void vr_sync_frame(uint64_t pair_id, const float *f0, const float *f1, const float t0[4], const float t1[4]) {
    pthread_mutex_lock(&frames_lock);
    // A record per camera of a frame: the game makes its camera more than once a frame (the same head pose for all of
    // them, vr_camera.c, but the game's own camera moves between them - its follow, its smoothing), and the draws carry
    // any one of them. One record a frame, the last camera's, missed the one the frame was drawn with in about a third
    // of the frames in a Quest 3 - no camera block patched, the right eye the left eye's picture (2026-11-25). A repeat
    // of the latest record's camera is not kept again
    SyncFrame *s = &frames[(frames_next + SYNC_FRAMES - 1) % SYNC_FRAMES];
    if (frames_next && s->id == pair_id && pair_id && !memcmp(s->f0, f0, sizeof s->f0) && !memcmp(s->f1, f1, sizeof s->f1)) {
        pthread_mutex_unlock(&frames_lock);
        return;
    }
    s = &frames[frames_next++ % SYNC_FRAMES];
    s->pl_ok = false;
    for (int k = 0; k < SYNC_FRAMES; k++)   // (the frame's projection, once known, is the same for its other cameras)
        if (frames[k].id == pair_id && pair_id && frames[k].pl_ok) memcpy(s->pl, frames[k].pl, sizeof s->pl), s->pl_ok = true;
    s->id = pair_id;
    s->serial = frames_next;
    memcpy(s->f0, f0, sizeof s->f0), memcpy(s->f1, f1, sizeof s->f1);
    memcpy(s->t0, t0, sizeof s->t0), memcpy(s->t1, t1, sizeof s->t1);
    vr_sync_lookat_matrix(f0, s->vl);
    inv_view(s->vl, s->il);
    __atomic_add_fetch(&frames_ver, 1, __ATOMIC_RELEASE);
    pthread_mutex_unlock(&frames_lock);
}

// exec.c, the left pass: the vec4 rows (of the first 256) of a constant buffer that hold the camera of one of the last
// frames (its view or inverse: three rows each); false when none
bool vr_sync_camera_rows(const void *src, uint64_t size, uint64_t rows[4]) {
    rows[0] = rows[1] = rows[2] = rows[3] = 0;
    bool any = false;
    // (the records' views copied once per record made, not per call: a block found written again is looked at again,
    // hundreds of times a frame, and the lock and the copy each time cost multiview 4% of its frames, 2026-12-17)
    static __thread float m[SYNC_FRAMES][24], e[SYNC_FRAMES][3];
    static __thread int nm;
    static __thread unsigned ver = ~0u;
    if (__atomic_load_n(&frames_ver, __ATOMIC_ACQUIRE) != ver) {
        pthread_mutex_lock(&frames_lock);
        ver = frames_ver, nm = 0;
        uint64_t newest = frames[(frames_next + SYNC_FRAMES - 1) % SYNC_FRAMES].id;
        for (int k = 0; k < SYNC_FRAMES; k++) {   // (the last 8 frames': after a stall the game can be several frames ahead)
            const SyncFrame *f = &frames[(frames_next + SYNC_FRAMES - 1 - k) % SYNC_FRAMES];
            if (!f->id || f->id + 8 < newest) continue;
            memcpy(m[nm], f->vl, 48), memcpy(m[nm] + 12, f->il, 48), memcpy(e[nm], f->f0, 12), nm++;
        }
        pthread_mutex_unlock(&frames_lock);
    }
    const float *d = src;
    int n = (int)(size / 4);
    for (int i = 0; i + 12 <= n; i += 4) {
        // (a view's or inverse view's row starts with a rotation row: unit length. Most of a buffer's rows are not, and
        // this one test leaves out the 16 comparisons below: the search was 7% of the translating thread in multiview)
        float len2 = d[i] * d[i] + d[i + 1] * d[i + 1] + d[i + 2] * d[i + 2];
        if (!(len2 > 0.999f && len2 < 1.001f)) continue;
        for (int j = 0; j < nm; j++)
            for (int w = 0; w < 2; w++) {
                const float *v = m[j] + 12 * w;
                if (close1(d[i], v[0]) && close1(d[i + 1], v[1]) && close1(d[i + 2], v[2]) && close1(d[i + 3], v[3]) &&
                    close1(d[i + 4], v[4]) && close1(d[i + 8], v[8])) {
                    for (int r = i / 4; r < i / 4 + 3 && r < 256; r++) rows[r / 64] |= 1ull << (r % 64);
                    any = true;
                }
            }
    }
    for (int i = 0; i + 3 <= n && !any; i += 4)   // (the eye's place: patched in the right pass, not a reason to mark)
        for (int j = 0; j < nm; j++)
            if (close1(d[i], e[j][0]) && close1(d[i + 1], e[j][1]) && close1(d[i + 2], e[j][2])) {
                any = true;
            }
    return any;
}

// the pass's patch: the left view (as the game has it: searched for), and what goes in its place
static struct {
    bool on;
    float vl[12], vr[12];        // view, row-major 3x4
    float il[12], ir[12];        // inverse view (rotation transposed, the eye's place)
    float el[3], er[3];          // the eye's place
    float t0[4], t1[4];
    float d[16], di[16];         // left view space -> right view space (V_R V_L^-1), and back
    double dd[16], ddi[16];      // ... in double, from the eyes' places' difference (eye_step)
    uint64_t buffers, patched, n_v, n_vp, n_p, n_iv, n_eye, n_ctx;
    float sx, sy;                // the projection's offset per unit of field centre (tan / half-width)
} rp;

static void mul44(const float *a, const float *b, float *o) {   // row-major 4x4: o = a b
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++)
            o[4 * i + j] = a[4 * i] * b[j] + a[4 * i + 1] * b[4 + j] + a[4 * i + 2] * b[8 + j] + a[4 * i + 3] * b[12 + j];
}

static void inv_view(const float *v, float *o) {
    for (int i = 0; i < 3; i++) {
        o[4 * i] = v[i], o[4 * i + 1] = v[4 + i], o[4 * i + 2] = v[8 + i];
        o[4 * i + 3] = -(v[i] * v[3] + v[4 + i] * v[7] + v[8 + i] * v[11]);
    }
}

// The step from the left eye's view space to the right one's. As a product of the two whole matrices in float it
// carried the rounding of world coordinates in the thousands (0.1-0.3 mm at Kakariko), which should cancel: from the
// places' difference and in double. The right eye's matrices are then that step on the block's own, so the rounding
// the game put in the left eye's is in both: with the eyes in one place every camera block of a frame is the same bytes
// for both (538 of them, 2026-12-25). SAVAGEWIND_VR_SYNC_FLOAT=1: as before
static bool step_exact(void) {
    static int on = -1;
    if (on < 0) on = !(getenv("SAVAGEWIND_VR_SYNC_FLOAT") && *getenv("SAVAGEWIND_VR_SYNC_FLOAT") == '1');
    return on;
}
static void eye_step(void) {
    double e[3] = {(double)rp.el[0] - rp.er[0], (double)rp.el[1] - rp.er[1], (double)rp.el[2] - rp.er[2]};
    bool same = !memcmp(rp.vl, rp.vr, sizeof rp.vl);
    for (int i = 0; i < 3; i++) {
        const float *r = rp.vr + 4 * i, *l = rp.vl + 4 * i;
        for (int j = 0; j < 3; j++) {
            const float *lj = rp.vl + 4 * j;
            rp.dd[4 * i + j] = same ? i == j : (double)r[0] * lj[0] + (double)r[1] * lj[1] + (double)r[2] * lj[2];
            rp.ddi[4 * j + i] = rp.dd[4 * i + j];
        }
        rp.dd[4 * i + 3] = r[0] * e[0] + r[1] * e[1] + r[2] * e[2];
        rp.ddi[4 * i + 3] = -(l[0] * e[0] + l[1] * e[1] + l[2] * e[2]);
        rp.dd[12 + i] = rp.ddi[12 + i] = 0;
    }
    rp.dd[15] = rp.ddi[15] = 1;
}
// o = a b, `rows` rows of a (the fourth 0 0 0 1 when only three are there), b the step back; and the step on a view
static void step_back(const float *a, int rows, float *o) {
    double t[16];
    for (int i = 0; i < rows; i++)
        for (int j = 0; j < 4; j++)
            t[4 * i + j] = a[4 * i] * rp.ddi[j] + a[4 * i + 1] * rp.ddi[4 + j] + a[4 * i + 2] * rp.ddi[8 + j] + (j == 3 ? a[4 * i + 3] : 0.0);
    for (int i = 0; i < 4 * rows; i++) o[i] = (float)t[i];
}
static void step_view(const float *v, float *o) {
    double t[12];
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 4; j++)
            t[4 * i + j] = rp.dd[4 * i] * v[j] + rp.dd[4 * i + 1] * v[4 + j] + rp.dd[4 * i + 2] * v[8 + j] + (j == 3 ? rp.dd[4 * i + 3] : 0.0);
    for (int i = 0; i < 12; i++) o[i] = (float)t[i];
}
// the right eye's view-projection: the block's own plus what the right eye changes in it (P_R V_R - P_L V_L)
static void step_vp(const float *vp, const float *pl, const float *vl, const float *pr, const float *vr, float *o) {
    double t[16];
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) {
            double x = vp[4 * i + j];
            for (int k = 0; k < 3; k++) x += (double)pr[4 * i + k] * vr[4 * k + j] - (double)pl[4 * i + k] * vl[4 * k + j];
            if (j == 3) x += (double)pr[4 * i + 3] - pl[4 * i + 3];
            t[4 * i + j] = x;
        }
    for (int i = 0; i < 16; i++) o[i] = (float)t[i];
}

static void rp_load(const SyncFrame *sp);
bool vr_sync_patch(const void *src, uint64_t size, void *dst);
bool vr_sync_right_begin(uint64_t pair_id) {
    SyncFrame s;
    bool ok = false;
    pthread_mutex_lock(&frames_lock);
    for (int k = 0; k < SYNC_FRAMES && !ok; k++) {   // (the frame's latest camera)
        const SyncFrame *f = &frames[(frames_next + SYNC_FRAMES - 1 - k) % SYNC_FRAMES];
        if (f->id == pair_id && pair_id) s = *f, ok = true;
    }
    pthread_mutex_unlock(&frames_lock);
    if (!ok) return false;
    rp_load(&s);
    return true;
}

// (multiview, exec.c cbuf_info) the right eye's copy of a constant buffer, for whichever kept frame's camera it holds:
// the translating thread may be a frame or more behind the game. False: no camera in it (dst left as it was)
static float diag_block[64];
static int diag_n;
static uint64_t diag_newest;
// (debugging, exec.c vk_mv_frame_end) SAVAGEWIND_VR_SYNC_DIAG=1: a frame of multiview whose camera blocks no record matched
// (the right eye then the left eye's picture): the last such block's rows that look like a view's, and the records
void vr_sync_diag_frame(uint64_t patched, uint64_t plain) {
    static int on = -1, nd;
    if (on < 0) on = getenv("SAVAGEWIND_VR_SYNC_DIAG") != NULL;
    if (!on || plain < 50 || patched > plain || nd >= 12 || !diag_n) return;
    nd++;
    pthread_mutex_lock(&frames_lock);
    LOG("[vr-sync] a frame without its camera (patched %llu, not %llu), newest record %llu at the block; last block:\n",
        (unsigned long long)patched, (unsigned long long)plain, (unsigned long long)diag_newest);
    for (int r = 0; r + 4 <= diag_n; r += 4)
        LOG("[vr-sync]   row %2d %.7g %.7g %.7g %.7g\n", r / 4, diag_block[r], diag_block[r + 1], diag_block[r + 2], diag_block[r + 3]);
    for (int k = 0; k < 10; k++) {
        const SyncFrame *f = &frames[(frames_next + SYNC_FRAMES - 1 - k) % SYNC_FRAMES];
        LOG("[vr-sync]   record id %llu serial %llu: vl %.7g %.7g %.7g %.7g | %.7g %.7g %.7g %.7g | %.7g %.7g %.7g %.7g eye %.4g %.4g %.4g\n",
            (unsigned long long)f->id, (unsigned long long)f->serial, f->vl[0], f->vl[1], f->vl[2], f->vl[3], f->vl[4], f->vl[5],
            f->vl[6], f->vl[7], f->vl[8], f->vl[9], f->vl[10], f->vl[11], f->f0[0], f->f0[1], f->f0[2]);
    }
    pthread_mutex_unlock(&frames_lock);
}

bool vr_sync_patch_any(const void *src, uint64_t size, void *dst) {
    const float *d = src;
    int n = (int)((size < 0x400 ? size : 0x400) / 4);
    SyncFrame s;
    bool found = false;
    pthread_mutex_lock(&frames_lock);
    uint64_t newest = frames[(frames_next + SYNC_FRAMES - 1) % SYNC_FRAMES].id;
    for (int k = 0; k < SYNC_FRAMES && !found; k++) {
        const SyncFrame *f = &frames[(frames_next + SYNC_FRAMES - 1 - k) % SYNC_FRAMES];
        if (!f->id || f->id + 8 < newest) continue;
        for (int i = 0; i + 12 <= n && !found; i += 4)
            // (the view, or only its inverse: the light shafts' block, vr_sync_patch)
            if ((close1(d[i], f->vl[0]) && close1(d[i + 1], f->vl[1]) && close1(d[i + 3], f->vl[3]) && close1(d[i + 8], f->vl[8])) ||
                (close1(d[i], f->il[0]) && close1(d[i + 3], f->il[3]) && close1(d[i + 7], f->il[7]) && close1(d[i + 8], f->il[8]) &&
                 close1(d[i + 11], f->il[11])))
                s = *f, found = true;
    }
    if (!found) {   // (debugging, SAVAGEWIND_VR_SYNC_DIAG=1: the last block no record matched, for vr_sync_diag_frame)
        int m = n < 64 ? n : 64;
        memcpy(diag_block, d, (size_t)m * 4), diag_n = m, diag_newest = newest;
    }
    // No record with the block's camera: the block's own view, when it has one - three rows of a rotation, the
    // view-projection after them (its last row minus the view's third, the projection's last row 0 0 -1 0 after that).
    // In a Quest 3 (Virtual Desktop) about a third of the frames were drawn with a camera none of the records had - the
    // game's own camera not quite the one given (2026-11-25) - and their right eye got the left eye's picture. The right
    // eye's view is the eyes' offset (V_R V_L^-1, the same for any camera: the newest record's) on the block's view
    int adopt = -1;
    static int adopt_test = -1;   // (a test: SAVAGEWIND_VR_SYNC_ADOPT_TEST=1, every block from its own view)
    if (adopt_test < 0) adopt_test = getenv("SAVAGEWIND_VR_SYNC_ADOPT_TEST") && *getenv("SAVAGEWIND_VR_SYNC_ADOPT_TEST") == '1';
    if (adopt_test) found = false;
    if (!found && frames_next) {
        for (int i = 0; i + 44 <= n && adopt < 0; i += 4) {
            const float *v = d + i;
            bool rot = true;
            for (int r = 0; r < 3 && rot; r++)
                rot = fabsf(v[4 * r] * v[4 * r] + v[4 * r + 1] * v[4 * r + 1] + v[4 * r + 2] * v[4 * r + 2] - 1.0f) < 1e-3f;
            if (rot && close1(d[i + 24], -v[8]) && close1(d[i + 25], -v[9]) && close1(d[i + 26], -v[10]) &&
                close1(d[i + 27], -v[11]) && d[i + 40] == 0 && d[i + 41] == 0 && d[i + 42] == -1 && d[i + 43] == 0)
                adopt = i;
        }
        if (adopt >= 0) s = frames[(frames_next + SYNC_FRAMES - 1) % SYNC_FRAMES], found = s.id != 0;
    }
    pthread_mutex_unlock(&frames_lock);
    if (!found) return false;
    static uint64_t loaded;   // (the record's serial: a frame's cameras are records of the same id)
    if (adopt >= 0) {
        static uint64_t nadopt;
        if (nadopt++ % 20000 == 0) LOG("[vr-sync] camera blocks without a record: the right eye from the block's own view (%llu)\n",
                                      (unsigned long long)nadopt);
        rp_load(&s), loaded = 0;
        float v4[16], dv[16];
        memcpy(rp.vl, d + adopt, 48);
        memcpy(v4, rp.vl, 48), v4[12] = v4[13] = v4[14] = 0, v4[15] = 1;
        if (step_exact()) step_view(rp.vl, dv);
        else mul44(rp.d, v4, dv);
        memcpy(rp.vr, dv, 48);
        inv_view(rp.vl, rp.il);
        inv_view(rp.vr, rp.ir);
        rp.el[0] = rp.il[3], rp.el[1] = rp.il[7], rp.el[2] = rp.il[11];
        rp.er[0] = rp.ir[3], rp.er[1] = rp.ir[7], rp.er[2] = rp.ir[11];
    } else if (loaded != s.serial) rp_load(&s), loaded = s.serial;
    rp_id = s.id;
    bool was = rp.on;
    rp.on = true;
    bool r = vr_sync_patch(src, size, dst);
    rp.on = was;
    return r;
}

static void rp_load(const SyncFrame *sp) {
    SyncFrame s = *sp;
    vr_sync_lookat_matrix(s.f0, rp.vl);
    vr_sync_lookat_matrix(s.f1, rp.vr);
    inv_view(rp.vl, rp.il);
    inv_view(rp.vr, rp.ir);
    memcpy(rp.el, s.f0, 12), memcpy(rp.er, s.f1, 12);
    memcpy(rp.t0, s.t0, 16), memcpy(rp.t1, s.t1, 16);
    {   // D = V_R V_L^-1 and its inverse V_L V_R^-1 (4x4, rigid)
        float vl4[16], vr4[16], il4[16], ir4[16];
        for (int i = 0; i < 12; i++) vl4[i] = rp.vl[i], vr4[i] = rp.vr[i], il4[i] = rp.il[i], ir4[i] = rp.ir[i];
        vl4[12] = vl4[13] = vl4[14] = 0, vl4[15] = 1;
        memcpy(vr4 + 12, vl4 + 12, 16), memcpy(il4 + 12, vl4 + 12, 16), memcpy(ir4 + 12, vl4 + 12, 16);
        mul44(vr4, il4, rp.d);
        mul44(vl4, ir4, rp.di);
        eye_step();
    }
    rp.on = true;
}

static void right_proj(const float *pl, float *pr);

// (multiview TAA, exec.c mvec_scene_view) an eye's camera vectors for the frame being translated: the reprojection from
// this frame's clip space to the previous frame's (P_prev V_prev V_now^-1 P_now^-1, in double), the change of the
// projection's offset (the jitter's step), and near, far and the vertical field. False before two frames are known
static void mul44d(const double *a, const double *b, double *o) {
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) o[4 * i + j] = a[4 * i] * b[j] + a[4 * i + 1] * b[4 + j] + a[4 * i + 2] * b[8 + j] + a[4 * i + 3] * b[12 + j];
}
static bool inv44d(const double *m, double *o) {   // (general inverse: Gauss-Jordan)
    double a[4][8];
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 8; j++) a[i][j] = j < 4 ? m[4 * i + j] : (j - 4 == i);
    for (int c = 0; c < 4; c++) {
        int p = c;
        for (int r = c + 1; r < 4; r++) if (fabs(a[r][c]) > fabs(a[p][c])) p = r;
        if (fabs(a[p][c]) < 1e-30) return false;
        for (int j = 0; j < 8; j++) { double t = a[c][j]; a[c][j] = a[p][j]; a[p][j] = t; }
        double v = a[c][c];
        for (int j = 0; j < 8; j++) a[c][j] /= v;
        for (int r = 0; r < 4; r++)
            if (r != c) { double f = a[r][c]; for (int j = 0; j < 8; j++) a[r][j] -= f * a[c][j]; }
    }
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) o[4 * i + j] = a[i][4 + j];
    return true;
}
bool vr_sync_camera(int eye, float m[16], float jitter[2], float *near_, float *far_, float *fov_y, float proj_now[16]) {
    SyncFrame now, prev;
    bool hn = false, hp = false;
    pthread_mutex_lock(&frames_lock);
    for (int k = 0; k < SYNC_FRAMES; k++) {
        if (frames[k].id == rp_id && rp_id && frames[k].pl_ok) now = frames[k], hn = true;
        if (frames[k].id + 1 == rp_id && rp_id && frames[k].pl_ok) prev = frames[k], hp = true;
    }
    pthread_mutex_unlock(&frames_lock);
    if (!hn || !hp) return false;
    float vc[12], vp[12], pc[16], pp[16];
    vr_sync_lookat_matrix(eye ? now.f1 : now.f0, vc);
    vr_sync_lookat_matrix(eye ? prev.f1 : prev.f0, vp);
    if (eye) {
        memcpy(rp.t0, now.t0, 16), memcpy(rp.t1, now.t1, 16), right_proj(now.pl, pc);
        memcpy(rp.t0, prev.t0, 16), memcpy(rp.t1, prev.t1, 16), right_proj(prev.pl, pp);
        memcpy(rp.t0, now.t0, 16), memcpy(rp.t1, now.t1, 16);
    } else {
        memcpy(pc, now.pl, 64), memcpy(pp, prev.pl, 64);
    }
    double vc4[16] = {0}, vci[16] = {0}, vp4[16] = {0}, pcd[16], ppd[16], pinv[16], a[16], b[16], c[16];
    for (int i = 0; i < 12; i++) vc4[i] = vc[i], vp4[i] = vp[i];
    vc4[15] = vp4[15] = 1;
    for (int r = 0; r < 3; r++) {
        for (int q = 0; q < 3; q++) vci[r * 4 + q] = vc4[q * 4 + r];
        vci[r * 4 + 3] = -(vc4[r] * vc4[3] + vc4[4 + r] * vc4[7] + vc4[8 + r] * vc4[11]);
    }
    vci[15] = 1;
    for (int i = 0; i < 16; i++) pcd[i] = pc[i], ppd[i] = pp[i];
    if (!inv44d(pcd, pinv)) return false;
    mul44d(vp4, vci, a);
    mul44d(ppd, a, b);
    mul44d(b, pinv, c);
    for (int i = 0; i < 16; i++) m[i] = (float)c[i];
    jitter[0] = -(pc[2] - pp[2]), jitter[1] = -(pc[6] - pp[6]);
    float A = pc[10], B = pc[11];
    *near_ = B / (A - 1), *far_ = B / (A + 1), *fov_y = 2 * atanf(1 / pc[5]);
    if (proj_now) memcpy(proj_now, pc, 64);
    return true;
}

// (multiview motion vectors, exec.c) the frame being translated's left clip space -> right clip space, row-major:
// P_R V_R V_L^-1 P_L^-1 (in double). The right eye's previous position is made from the left eye's with it (mvec.c
// mvec_set_eye_clip). False before the frame's projection is known
bool vr_sync_eye_clip(float m[16]) {
    SyncFrame now;
    bool hn = false;
    pthread_mutex_lock(&frames_lock);
    for (int k = 0; k < SYNC_FRAMES; k++)
        if (frames[k].id == rp_id && rp_id && frames[k].pl_ok) now = frames[k], hn = true;
    pthread_mutex_unlock(&frames_lock);
    if (!hn) return false;
    float vl[12], vr[12], pr[16];
    vr_sync_lookat_matrix(now.f0, vl);
    vr_sync_lookat_matrix(now.f1, vr);
    float k0[4], k1[4];
    memcpy(k0, rp.t0, 16), memcpy(k1, rp.t1, 16);
    memcpy(rp.t0, now.t0, 16), memcpy(rp.t1, now.t1, 16), right_proj(now.pl, pr);
    memcpy(rp.t0, k0, 16), memcpy(rp.t1, k1, 16);
    double vl4[16] = {0}, vr4[16] = {0}, vli[16], pl[16], pli[16], prd[16], a[16], b[16], c[16];
    for (int i = 0; i < 12; i++) vl4[i] = vl[i], vr4[i] = vr[i];
    vl4[15] = vr4[15] = 1;
    for (int i = 0; i < 16; i++) pl[i] = now.pl[i], prd[i] = pr[i];
    if (!inv44d(vl4, vli) || !inv44d(pl, pli)) return false;
    mul44d(vr4, vli, a);    // V_R V_L^-1
    mul44d(prd, a, b);      // P_R V_R V_L^-1
    mul44d(b, pli, c);      // ... P_L^-1
    for (int i = 0; i < 16; i++) m[i] = (float)c[i];
    return true;
}

// (multiview, exec.c mv_scene_post) an eye's camera for the frame being translated: the inverse of its projection and of its
// view-projection as the shaders take them (column-major), its view-projection, its place, near and far. False before the
// frame's projection is known
bool vr_sync_eye_camera(int eye, float inv_proj[16], float inv_vp[16], float vp[16], float pos[3], float *near_,
                        float *far_) {
    SyncFrame now;
    bool hn = false;
    pthread_mutex_lock(&frames_lock);
    for (int k = 0; k < SYNC_FRAMES; k++)
        if (frames[k].id == rp_id && rp_id && frames[k].pl_ok) now = frames[k], hn = true;
    pthread_mutex_unlock(&frames_lock);
    if (!hn) return false;
    float v[12], p[16];
    vr_sync_lookat_matrix(eye ? now.f1 : now.f0, v);
    if (eye) {
        float k0[4], k1[4];
        memcpy(k0, rp.t0, 16), memcpy(k1, rp.t1, 16);
        memcpy(rp.t0, now.t0, 16), memcpy(rp.t1, now.t1, 16), right_proj(now.pl, p);
        memcpy(rp.t0, k0, 16), memcpy(rp.t1, k1, 16);
    } else memcpy(p, now.pl, 64);
    double v4[16] = {0}, pd[16], pv[16], pi[16], pvi[16];
    for (int i = 0; i < 12; i++) v4[i] = v[i];
    v4[15] = 1;
    for (int i = 0; i < 16; i++) pd[i] = p[i];
    mul44d(pd, v4, pv);
    if (!inv44d(pd, pi) || !inv44d(pv, pvi)) return false;
    for (int r = 0; r < 4; r++)
        for (int c = 0; c < 4; c++) inv_proj[c * 4 + r] = (float)pi[r * 4 + c], inv_vp[c * 4 + r] = (float)pvi[r * 4 + c];
    for (int i = 0; i < 16; i++) vp[i] = (float)pv[i];   // (by rows, as the game's: exec.c fog_pass)
    memcpy(pos, eye ? now.f1 : now.f0, 12);
    float A = p[10], B = p[11];
    *near_ = B / (A - 1), *far_ = B / (A + 1);
    return true;
}

// (exec.c's SAVAGEWIND_VR_MV_DIFF) the loaded frame's views, projection and fields
void vr_sync_write_camera(FILE *f) {
    pthread_mutex_lock(&frames_lock);
    for (int k = 0; k < SYNC_FRAMES; k++) {
        const SyncFrame *s = &frames[k];
        if (!s->id || s->id != rp_id) continue;
        fprintf(f, "  camera %llu view", (unsigned long long)s->id);
        for (int i = 0; i < 12; i++) fprintf(f, " %.6g", s->vl[i]);
        fprintf(f, " projection %d", s->pl_ok);
        for (int i = 0; i < 16; i++) fprintf(f, " %.6g", s->pl[i]);
        fprintf(f, " fields %.5g %.5g %.5g %.5g | %.5g %.5g %.5g %.5g\n", s->t0[0], s->t0[1], s->t0[2], s->t0[3], s->t1[0], s->t1[1], s->t1[2], s->t1[3]);
    }
    pthread_mutex_unlock(&frames_lock);
}

void vr_sync_log_camera(void) {   // (exec.c's dump: the latest frame's left view)
    pthread_mutex_lock(&frames_lock);
    const SyncFrame *f = &frames[(frames_next + SYNC_FRAMES - 1) % SYNC_FRAMES];
    for (int r = 0; r < 3; r++)
        LOG("[vr-dump] view row %d %.7g %.7g %.7g %.7g\n", r, f->vl[4 * r], f->vl[4 * r + 1], f->vl[4 * r + 2], f->vl[4 * r + 3]);
    pthread_mutex_unlock(&frames_lock);
}

void vr_sync_right_end(void) {
    rp.on = false;
    static uint64_t said;
    uint64_t now = plat_now_ns();
    if (now - said > 4000000000ull) {
        said = now;
        LOG("[vr-sync] right pass: %llu of %llu constant buffers patched (view %llu, view-projection %llu, projection %llu, "
            "inverse view %llu, eye %llu, context blocks with the last frame's camera and the shadow cascades %llu); "
            "projection offset scale %.3f %.3f\n", (unsigned long long)rp.patched,
            (unsigned long long)rp.buffers, (unsigned long long)rp.n_v, (unsigned long long)rp.n_vp,
            (unsigned long long)rp.n_p, (unsigned long long)rp.n_iv, (unsigned long long)rp.n_eye,
            (unsigned long long)rp.n_ctx, rp.sx, rp.sy);
        rp.buffers = rp.patched = rp.n_v = rp.n_vp = rp.n_p = rp.n_iv = rp.n_eye = rp.n_ctx = 0;
    }
}

static bool match(const float *d, const float *m, int n) {
    for (int i = 0; i < n; i++)
        if (!close1(d[i], m[i])) return false;
    return true;
}

// the right eye's projection from the left one's (row-major 4x4): its own field's scale and centre
static void right_proj(const float *pl, float *pr) {
    memcpy(pr, pl, 64);
    const float *a = rp.t0, *b = rp.t1;
    // (the ratio first: 1 exactly with the same field, where x * a / b is not always x)
    pr[0] = step_exact() ? pl[0] * (a[0] / b[0]) : pl[0] * a[0] / b[0];
    pr[5] = step_exact() ? pl[5] * (a[1] / b[1]) : pl[5] * a[1] / b[1];
    float cl = a[2] / a[0], cr = b[2] / b[0], ul = a[3] / a[1], ur = b[3] / b[1];
    // the offset per unit of centre, from the left projection itself (its jitter, a pixel's worth, is small beside it)
    float sx = fabsf(cl) > 0.02f ? pl[2] / cl : 1, sy = fabsf(ul) > 0.02f ? pl[6] / ul : 1;
    if (!(fabsf(sx) > 0.25f && fabsf(sx) < 4)) sx = 1;
    if (!(fabsf(sy) > 0.25f && fabsf(sy) < 4)) sy = 1;
    rp.sx = sx, rp.sy = sy;
    pr[2] = pl[2] + sx * (cr - cl);
    pr[6] = pl[6] + sy * (ur - ul);
}

static void mul_pv(const float *p, const float *v, float *o) {   // p 4x4 * [v; 0 0 0 1]
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++)
            o[4 * i + j] = p[4 * i] * v[j] + p[4 * i + 1] * v[4 + j] + p[4 * i + 2] * v[8 + j] + (j == 3 ? p[4 * i + 3] : 0);
}

// exec.c cbuf_info, in the right eye's pass: a constant buffer's bytes with the camera's matrices put for the right eye
// into dst; false when it has none (the caller uses its usual copy)
bool vr_sync_patch(const void *src, uint64_t size, void *dst) {
    if (!rp.on) return false;
    rp.buffers++;
    const float *d = src;
    int n = (int)((size < 0x400 ? size : 0x400) / 4);   // (the census found the camera's blocks within the first 0x310 bytes)
    bool any = false;
    float *o = dst;
    for (int i = 0; i + 12 <= n; i += 4) {
        if (match(d + i, rp.vl, 12)) {
            if (!any) memcpy(dst, src, size), any = true;
            bool exact = step_exact();
            float vr[12];
            if (exact) step_view(d + i, vr);
            else memcpy(vr, rp.vr, 48);
            memcpy(o + i, vr, 48), rp.n_v++;
            // view-projection after it: its last row minus the view's third
            if (i + 28 <= n && match(d + i + 24, (float[]){-rp.vl[8], -rp.vl[9], -rp.vl[10], -rp.vl[11]}, 4) &&
                i + 44 <= n && d[i + 40] == 0 && d[i + 41] == 0 && d[i + 42] == -1 && d[i + 43] == 0) {
                float pr[16];
                right_proj(d + i + 28, pr);
                memcpy(o + i + 28, pr, 64), rp.n_p++;
                if (rp_id) {   // (the frame's left projection, for TAA's camera: vr_sync_camera)
                    pthread_mutex_lock(&frames_lock);
                    for (int k = 0; k < SYNC_FRAMES; k++)
                        if (frames[k].id == rp_id && !frames[k].pl_ok) memcpy(frames[k].pl, d + i + 28, 64), frames[k].pl_ok = true;
                    pthread_mutex_unlock(&frames_lock);
                }
                if (exact) step_vp(d + i + 12, d + i + 28, d + i, pr, vr, o + i + 12);
                else mul_pv(pr, vr, o + i + 12);
                rp.n_vp++;
                // The context block (the scene's cbuf 3): the inverse at +0xb0, then the last frame's camera (rows 21-34:
                // view, view-projection, projection, inverse - TAA's and the motion vectors') and the sun's shadow
                // cascades (rows 42-53: three 4x4 from view space, S V^-1, read by the shadow pass at 42 + 4 x cascade).
                // Both go to the right eye's view space: the last view D V, the cascades M D^-1
                if (i + 54 * 4 <= n && match(d + i + 44, rp.il, 12)) {
                    const float *vp = d + i + 84;   // (row 21)
                    float v4[16], dv[16], pp[16];
                    memcpy(v4, vp, 48), v4[12] = v4[13] = v4[14] = 0, v4[15] = 1;
                    if (exact) step_view(vp, dv);
                    else mul44(rp.d, v4, dv);
                    memcpy(o + i + 84, dv, 48);
                    right_proj(d + i + 112, pp);   // (row 28)
                    memcpy(o + i + 112, pp, 64);
                    if (exact) step_vp(d + i + 96, d + i + 112, vp, pp, dv, o + i + 96);   // (row 24)
                    else mul_pv(pp, dv, o + i + 96);
                    float iv4[16], ivr[16];
                    memcpy(iv4, d + i + 128, 48), iv4[12] = iv4[13] = iv4[14] = 0, iv4[15] = 1;   // (row 32)
                    if (exact) step_back(iv4, 3, ivr);
                    else mul44(iv4, rp.di, ivr);
                    memcpy(o + i + 128, ivr, 48);
                    for (int c = 0; c < 3; c++) {   // (rows 42, 46, 50)
                        float mr[16];
                        if (exact) step_back(d + i + 168 + 16 * c, 4, mr);
                        else mul44(d + i + 168 + 16 * c, rp.di, mr);
                        memcpy(o + i + 168 + 16 * c, mr, 64);
                    }
                    rp.n_ctx++;
                }
            }
            i += 8;
            continue;
        }
        if (match(d + i, rp.il, 12)) {
            if (!any) memcpy(dst, src, size), any = true;
            if (step_exact()) step_back(d + i, 3, o + i);
            else memcpy(o + i, rp.ir, 48);
            rp.n_iv++;
            // the projection before it, with no view in the block: the light shafts' (the slices of air drawn over the
            // scene, lit by the shadow map: projection, inverse view, the slice, the cascades from the world)
            if (i >= 16 && d[i - 4] == 0 && d[i - 3] == 0 && d[i - 2] == -1 && d[i - 1] == 0 && d[i - 15] == 0 && d[i - 12] == 0 &&
                d[i - 16] > 0 && d[i - 11] > 0) {
                float pr[16];
                right_proj(d + i - 16, pr);
                memcpy(o + i - 16, pr, 64), rp.n_p++;
            }
            i += 8;
            continue;
        }
    }
    for (int i = 0; i + 3 <= n; i += 4)
        if (match(d + i, rp.el, 3)) {
            if (!any) memcpy(dst, src, size), any = true;
            memcpy(o + i, rp.er, 12), rp.n_eye++;
        }
    if (any) rp.patched++;
    return any;
}
