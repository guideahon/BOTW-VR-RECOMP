// Magnesis moved by the hand (BetterVR's DriveMagnesisAimFromController, src/game/botw/player/magnesis.cpp): while
// Magnesis holds something, the held object follows the main hand's moves since the grab, scaled up by its distance:
// the hand raised or lowered raises or lowers it, moved to a side swings it round Link that way - and the right stick
// only brings it nearer or sends it away. (BetterVR hangs it on a stick turned by the wrist; in a Quest 3, 2026-11-20,
// that went left and right far too readily and hardly up or down. Then the arm's direction from the chest: with the
// hand near the body the angles were lopsided the same way. The hand's own travel, smoothed, reads both ways alike.)
//
// The game's Magnesis action (1.9.0: the AI action whose vtable is main+0x1bd3b00; its loadParams_ main+0x5e87a8 reads
// MaxMagneForceRange, MinMagneForceRange ... CancelHeightFixed into +0x20 .. +0x98, pointers to the values; its calc_
// main+0x5e74b4 runs each frame while something is held). Found with the scratch save, the sword dropped on the plateau
// and Magnesis taken to it (fnprof on the vtable's functions, then mem path from the player), 2026-11-20:
//   player + 0x4e0, then + 0x180, then + 0x238: the action, while something is held (null otherwise)
//   + 0x20 / + 0x28 MaxMagneForceRange / MinMagneForceRange (pointers to floats), + 0x78 MaxMagneHeight
//   + 0xd0 the point the object is pulled to (the game's result: Link + direction x distance, + the height)
//   + 0xe8 Link's position (vec3), + 0x108 the distance (flat), + 0x10c the height (over Link), + 0x110 a yaw added to
//   the direction by the right stick, + 0x148 the direction (vec3, flat) - BetterVR's PlayerPos 0x80, Distance 0xA0,
//   Height 0xA4, Yaw 0xA8 and BaseDirection 0xC4 on the Wii U
// The game adds the sticks to the distance, height and yaw when it computes the point; they are written here before
// that (the game's input is read first in its frame) and the right stick is kept from the game while this drives.
// SAVAGEWIND_VR_MAGNESIS_HAND=0: the game's own Magnesis controls (the right stick, the d-pad).
#include <math.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdint.h>
#include <time.h>
#include <stdlib.h>
#include <string.h>

#include "../rt.h"
#include "../platform.h"
#include "../game_sites.h"

#include "vr.h"
#include "vr_math.h"

bool vr_tracking_to_world(const vr_pose *in, vr_pose *out);   // vr_camera.c
bool vr_hand_pose(int hand, vr_pose *out);                    // vr_input.c
bool vr_world_view(void);                                     // vr_camera.c

#define MAG_GUEST_OK(a) ((a) >= 0x7000000000ull && (a) < 0x7800000000ull && !((a) & 7))
#define MAG_REACH 0.6f            // m: the hand moved this far moves the object as far as it is away (up and down),
                                  // or swings it round Link by a radian (to the sides) - 10 cm about 10 degrees
#define MAG_SMOOTH 0.10f          // s: the hand's position smoothed over this (the tracking's jitter, a tremor)
#define MAG_PULL_RATE 1.2f        // the stick's length grows or shrinks by e^this a second with the stick pushed fully
#define MAG_TURN_RATE 3.0f        // rad/s: the direction the object is pulled to turns no faster (it lags behind)
#define MAG_RISE_RATE 8.0f        // m/s: the height changes no faster

static struct {
    bool on;
    uint64_t act;
    float obj_yaw, obj_height, obj_flat;   // at the grab: the object's way from Link, height over him, distance
    vr_vec3 hand0;                // at the grab: the hand from Link's feet
    vr_vec3 hand_sm;              // the hand from Link's feet, smoothed
    float scale;                  // the stick's length over the one at the grab (the right stick)
    uint64_t last_ns;
    uint32_t frames;
    // the wrist's spin (U08): while the grip is held, the object turns as the hand has since the grip went down
    bool spin_on;
    vr_quat spin_hand0, spin_body0;
    float spin_rate;              // the last angular velocity given (rad/s), for the `vr` command
    float body_yaw;               // the held body's heading (rad), for the `vr` command
    bool spin_blocked;            // the object did not follow the spin (on a constraint: a door, a sliding block): not
    float stuck_err;              // driven again until another grab; stuck_err / stuck_ns: the error when a stall began
    uint64_t stuck_ns;
    uint64_t spin_acc;            // the accessor the spin began on (another one: not the same body any more)
    bool spin_hold;               // the grip let go after a spin: the object kept as it was then (spin_hold_q), not left to
    vr_quat spin_hold_q;          // the game, which puts it back at the nearest quarter turn from how it was grabbed
    bool body_ok;
} m;

static uint64_t rd64(uint64_t a) { return MAG_GUEST_OK(a) ? *(const uint64_t *)(uintptr_t)a : 0; }
static float *f32(uint64_t a) { return (float *)(uintptr_t)a; }

static float param(uint64_t act, uint32_t off, float fallback) {
    uint64_t p = rd64(act + off);
    if (!p || (p & 3)) return fallback;
    float v = *f32(p);
    return isfinite(v) && v > 0 ? v : fallback;
}

// the action while Magnesis holds something (0 otherwise)
static uint64_t mag_action(void) {
    if (!g_site.player_info) return 0;
    uint64_t pinfo = *(const uint64_t *)(uintptr_t)g_site.player_info;
    uint64_t a = rd64(pinfo + 0x60);
    static const uint32_t chain[] = {0x4e0, 0x180, 0x238};
    for (int i = 0; i < 3 && a; i++) a = rd64(a + chain[i]);
    if (!a) return 0;
    // (the shape of it: a vtable in main, Link's position near the one PlayerInfo keeps, a sane distance)
    uint64_t vt = rd64(a);
    if (vt < 0x7000000000ull || (g_site.main_end && vt >= g_site.main_end)) return 0;
    const float *lp = f32(pinfo + 0x88), *ap = f32(a + 0xe8);
    float d = *f32(a + 0x108);
    if (!(fabsf(ap[0] - lp[0]) < 3 && fabsf(ap[2] - lp[2]) < 3 && isfinite(d) && d > 0.01f && d < 200)) return 0;
    return a;
}

static float wrap(float a) {
    while (a > 3.14159265f) a -= 6.2831853f;
    while (a < -3.14159265f) a += 6.2831853f;
    return a;
}

// The held object's rigid body (U08, 2026-12-15, fake_xr; docs/vr/re-notes.md): the action + 0x250, then + 0x48, then
// + 0x190 is the game's ksys::phys::RigidBody; its + 0x78 the hkpRigidBody (whose + 0x18, its user data, points back),
// whose motion is at + 0x170: an hkTransform first (three rotation columns, then the place, 16 bytes each), the swept
// transform after it, the velocities at + 0xc0 / + 0xd0. Havok's own are written over each step from the RigidBody's
// motion accessor (its + 0x40; at the RigidBody + 0x1e8): linear velocity at + 0x130, angular at + 0x140 - an angular
// velocity written there turns the object (1 s at 2 rad/s written from outside the frame: 10 degrees), while the game,
// left alone, turns it back as it was grabbed. Its rotation and the accessor, or false.
static bool mag_body(uint64_t act, uint64_t *acc, uint64_t *body, vr_quat *q) {
    uint64_t a = rd64(act + 0x250), b = rd64(a + 0x48), rb = rd64(b + 0x190), hb = rd64(rb + 0x78);
    if (!rb || !hb || rd64(hb + 0x18) != rb) return false;
    uint64_t ac = rd64(rb + 0x40);
    if (!ac) return false;
    const float *t = f32(hb + 0x170);
    vr_vec3 c0 = vr_v3(t[0], t[1], t[2]), c1 = vr_v3(t[4], t[5], t[6]), c2 = vr_v3(t[8], t[9], t[10]);
    float n0 = vr_v3_dot(c0, c0), n1 = vr_v3_dot(c1, c1), n2 = vr_v3_dot(c2, c2);
    if (!(fabsf(n0 - 1) < 0.05f && fabsf(n1 - 1) < 0.05f && fabsf(n2 - 1) < 0.05f)) return false;
    // (the rotation matrix's columns to a quaternion; R[i][j]: row i of column j)
    float r00 = c0.x, r10 = c0.y, r20 = c0.z, r01 = c1.x, r11 = c1.y, r21 = c1.z, r02 = c2.x, r12 = c2.y, r22 = c2.z;
    float tr = r00 + r11 + r22;
    vr_quat o;
    if (tr > 0) {
        float k = sqrtf(tr + 1) * 2;
        o.w = 0.25f * k, o.x = (r21 - r12) / k, o.y = (r02 - r20) / k, o.z = (r10 - r01) / k;
    } else if (r00 > r11 && r00 > r22) {
        float k = sqrtf(1 + r00 - r11 - r22) * 2;
        o.w = (r21 - r12) / k, o.x = 0.25f * k, o.y = (r01 + r10) / k, o.z = (r02 + r20) / k;
    } else if (r11 > r22) {
        float k = sqrtf(1 + r11 - r00 - r22) * 2;
        o.w = (r02 - r20) / k, o.x = (r01 + r10) / k, o.y = 0.25f * k, o.z = (r12 + r21) / k;
    } else {
        float k = sqrtf(1 + r22 - r00 - r11) * 2;
        o.w = (r10 - r01) / k, o.x = (r02 + r20) / k, o.y = (r12 + r21) / k, o.z = 0.25f * k;
    }
    if (!isfinite(o.x) || !isfinite(o.y) || !isfinite(o.z) || !isfinite(o.w)) return false;
    *q = vr_quat_normalize(o), *acc = ac, *body = rb;
    return true;
}

// The angular velocity is kept written by a thread of its own, every 100 us while the spin is held: written once a
// frame - as the game's input is read, as models are posed, as bound actors update - it was always written over before
// Havok took it and the object did not turn (2026-12-15), while the control port's writes, at any moment, turned it.
// So the accessor's +0x140 is set and read again in one stretch of the frame; written often, the hand's value is the
// one there for most of it. (The thread sleeps 5 ms at a time otherwise.)
// The object may go away at any moment (it burns, breaks, the game loads another place) and its memory is then
// something else's: before each write the body is looked at again (still this accessor's, still its Havok body's), and
// the thread stops by itself MAG_SPIN_LIFE after the last frame that asked for the turn.
#define MAG_SPIN_LIFE 50000000ull   // ns
static _Atomic uint64_t spin_acc_live, spin_body_live, spin_until;
static _Atomic uint32_t spin_w_live[3];
static void *spin_writer(void *unused) {
    (void)unused;
    struct timespec ts = {0, 100000};
    for (;;) {
        uint64_t a = atomic_load(&spin_acc_live), rb = atomic_load(&spin_body_live);
        uint64_t hb = a ? rd64(rb + 0x78) : 0;
        bool gone = a && (rd64(rb + 0x40) != a || !hb || rd64(hb + 0x18) != rb);
        if (gone || (a && plat_now_ns() > atomic_load(&spin_until))) {   // (late: the next frame that asks starts it again)
            // (only this one: the game's thread may have given another meanwhile)
            if (atomic_compare_exchange_strong(&spin_acc_live, &a, 0) && gone) LOG("[vr] magnesis: the spin's body gone, not written any more\n");
            a = 0;
        }
        if (a) {
            uint32_t *av = (uint32_t *)(uintptr_t)(a + 0x140);
            for (int k = 0; k < 3; k++) av[k] = atomic_load(&spin_w_live[k]);
        } else {
            ts.tv_nsec = 5000000;
        }
        nanosleep(&ts, NULL);
        ts.tv_nsec = 100000;
    }
    return NULL;
}
static void spin_live(uint64_t acc, uint64_t body, const float w[3]) {
    static bool started;
    if (!started) {
        pthread_t t;
        if (!pthread_create(&t, NULL, spin_writer, NULL)) pthread_detach(t);
        started = true;
    }
    for (int k = 0; k < 3; k++) {
        uint32_t u;
        memcpy(&u, &w[k], 4);
        atomic_store(&spin_w_live[k], u);
    }
    atomic_store(&spin_until, plat_now_ns() + MAG_SPIN_LIFE);
    if (atomic_load(&spin_body_live) != body) atomic_store(&spin_acc_live, 0);   // (never one's accessor with another's body)
    atomic_store(&spin_body_live, body);
    atomic_store(&spin_acc_live, acc);
}
// The wrist's spin (U08, BetterVR's GetMagnesisHeldBodySpin): while the main hand's grip is held, the object is turned
// toward its rotation at the grip times the hand's turn since then, through its angular velocity: the angle it is
// behind times MAG_SPIN_GAIN, at most MAG_SPIN_MAX. SAVAGEWIND_VR_MAGNESIS_SPIN=0: off.
#define MAG_SPIN_GAIN 15.0f
#define MAG_SPIN_MAX 20.0f
#define MAG_STUCK_ERR 0.35f       // rad: behind more than this ...
#define MAG_STUCK_S 0.6f          // s: ... for this long, no nearer: held by something
static void mag_spin(uint64_t act, bool grip, vr_quat hand) {
    static int enabled = -1;
    if (enabled < 0) enabled = !(getenv("SAVAGEWIND_VR_MAGNESIS_SPIN") && *getenv("SAVAGEWIND_VR_MAGNESIS_SPIN") == '0');
    uint64_t acc, rb;
    vr_quat body;
    m.body_ok = mag_body(act, &acc, &rb, &body);
    if (m.body_ok) m.body_yaw = atan2f(2 * (body.w * body.y + body.x * body.z), 1 - 2 * (body.y * body.y + body.x * body.x));
    if (!m.body_ok || ((m.spin_on || m.spin_hold) && acc != m.spin_acc)) {   // (the body gone or another: not ours to write)
        atomic_store(&spin_acc_live, 0);
        if (m.spin_on || m.spin_hold) LOG("[vr] magnesis: the wrist's spin lost its body\n");
        m.spin_on = m.spin_hold = false, m.spin_rate = 0;
        return;
    }
    if (!enabled) {
        if (m.spin_on || m.spin_hold) atomic_store(&spin_acc_live, 0);
        m.spin_on = m.spin_hold = false, m.spin_rate = 0;
        return;
    }
    vr_quat target;
    if (!grip) {
        if (m.spin_on) {   // (let go: held as it is now; left to the game it turned to a quarter turn, up to 45 degrees)
            LOG("[vr] magnesis: the wrist's spin let go, the object held at %.1f deg\n", m.body_yaw * 57.29578f);
            m.spin_hold = true, m.spin_hold_q = body;
        }
        m.spin_on = false;
        if (!m.spin_hold) return;
        target = m.spin_hold_q;
    } else {
        if (!m.spin_on) {
            m.spin_on = true, m.spin_hold = false, m.spin_hand0 = hand, m.spin_body0 = body, m.stuck_ns = 0;
            m.spin_acc = acc;
            LOG("[vr] magnesis: the wrist's spin held (the object at %.1f deg)\n", m.body_yaw * 57.29578f);
        }
        target = vr_quat_mul(vr_quat_mul(hand, vr_quat_conj(m.spin_hand0)), m.spin_body0);
    }
    if (m.spin_blocked) return;
    vr_quat err = vr_quat_normalize(vr_quat_mul(target, vr_quat_conj(body)));
    if (err.w < 0) err.x = -err.x, err.y = -err.y, err.z = -err.z, err.w = -err.w;
    float len = sqrtf(err.x * err.x + err.y * err.y + err.z * err.z);
    float w[3] = {0, 0, 0};
    m.spin_rate = 0;
    // (BetterVR leaves doors and sliding blocks alone by a Magnesis manager flag, not found on the Switch yet: here an
    // object that does not come any nearer the turn asked of it for MAG_STUCK_S is let be until it is grabbed again)
    float ang_now = len > 1e-4f ? 2 * atan2f(len, err.w) : 0;
    uint64_t now = plat_now_ns();
    if (ang_now < MAG_STUCK_ERR || ang_now < m.stuck_err - 0.05f) m.stuck_err = ang_now, m.stuck_ns = now;
    else if (m.stuck_ns && now - m.stuck_ns > (uint64_t)(MAG_STUCK_S * 1e9f)) {
        LOG("[vr] magnesis: the object does not turn (%.0f deg behind for %.1f s: held by something), the spin left off "
            "until the next grab\n", ang_now * 57.29578f, MAG_STUCK_S);
        m.spin_blocked = true, m.spin_on = m.spin_hold = false;
        static const float zero[3] = {0, 0, 0};
        spin_live(acc, rb, zero);
        atomic_store(&spin_acc_live, 0);
        return;
    }
    if (len > 1e-4f) {
        float ang = ang_now, rate = ang * MAG_SPIN_GAIN;
        rate = rate > MAG_SPIN_MAX ? MAG_SPIN_MAX : rate;
        w[0] = err.x / len * rate, w[1] = err.y / len * rate, w[2] = err.z / len * rate;
        m.spin_rate = rate;
    }
    static int dry = -1;   // (tests: SAVAGEWIND_VR_SPIN_DRY=1 asks for the turn but never writes it: a stuck object)
    if (dry < 0) dry = getenv("SAVAGEWIND_VR_SPIN_DRY") && *getenv("SAVAGEWIND_VR_SPIN_DRY") == '1';
    if (dry) return;
    float *av = f32(acc + 0x140);
    av[0] = w[0], av[1] = w[1], av[2] = w[2];
    spin_live(acc, rb, w);
}
float vr_magnesis_body_yaw(void) { return m.on && m.body_ok ? m.body_yaw : NAN; }
float vr_magnesis_spin_rate(void) { return m.on ? m.spin_rate : 0; }

// vr_camera.c: the held object is moved by the hand now (the game's camera turning after it is kept from the view)
bool vr_magnesis_active(void) { return m.on; }
uint64_t vr_magnesis_action(void) { return m.on ? m.act : 0; }   // (the `vr` command: reverse engineering, tests)

// vr_input.c, the game's thread as its input is read: drive the held object from the main hand (hand: 1 right, 0 the
// left-handed's); pull: the right stick's up-down, -1..1 (up sends it away). True while it drives - the right stick and
// the d-pad's up and down are then kept from the game. grip: the main hand's grip held (the wrist's spin, mag_spin).
bool vr_magnesis_drive(int hand, float pull, bool grip) {
    static int enabled = -1;
    if (enabled < 0) enabled = !(getenv("SAVAGEWIND_VR_MAGNESIS_HAND") && *getenv("SAVAGEWIND_VR_MAGNESIS_HAND") == '0');
    uint64_t act = enabled && vr_world_view() ? mag_action() : 0;
    vr_pose hp, hw;
    if (!act || !vr_hand_pose(hand, &hp) || !vr_tracking_to_world(&hp, &hw)) {
        if (m.on) LOG("[vr] magnesis by hand: off (%u frames)\n", m.frames);
        m.on = false, m.spin_on = m.spin_hold = false;
        atomic_store(&spin_acc_live, 0);   // (let go of: its body may be gone soon)
        return act != 0 && m.act == act;   // (the hand lost a moment: still keep the stick from the game)
    }
    uint64_t now = plat_now_ns();
    float dt = m.last_ns ? (float)(now - m.last_ns) / 1e9f : 0;
    dt = dt > 0.1f ? 0.1f : dt;
    m.last_ns = now;
    vr_vec3 player = vr_v3(f32(act + 0xe8)[0], f32(act + 0xe8)[1], f32(act + 0xe8)[2]);
    float *dist = f32(act + 0x108), *height = f32(act + 0x10c), *yaw = f32(act + 0x110), *dir = f32(act + 0x148);
    vr_vec3 rel = vr_v3_sub(hw.p, player);   // (from his feet: his walking does not move the object about him)
    float cy = cosf(*yaw), sy = sinf(*yaw);
    float have = atan2f(dir[0] * cy + dir[2] * sy, -dir[0] * sy + dir[2] * cy);   // (+0x148 turned by +0x110)
    if (!m.on || m.act != act) {
        if (!isfinite(have)) return true;
        m.obj_yaw = have, m.obj_height = *height, m.obj_flat = *dist;
        m.hand0 = m.hand_sm = rel;
        m.scale = 1;
        m.on = true, m.act = act, m.frames = 0;
        m.spin_blocked = false, m.stuck_ns = 0, m.stuck_err = 0;
        LOG("[vr] magnesis by hand: on, %.2f m out, %.2f m up\n", *dist, *height);
    }
    m.frames++;
    float k = dt > 0 ? 1 - expf(-dt / MAG_SMOOTH) : 1;
    m.hand_sm = vr_v3_add(m.hand_sm, vr_v3_scale(vr_v3_sub(rel, m.hand_sm), k));
    vr_vec3 d = vr_v3_sub(m.hand_sm, m.hand0);
    // the right stick: nearer or further (within the game's range)
    float minr = param(act, 0x28, 1.0f), maxr = param(act, 0x20, 30.0f), maxh = param(act, 0x78, 30.0f);
    if (fabsf(pull) > 0.15f) m.scale *= expf(pull * MAG_PULL_RATE * dt);
    if (m.obj_flat > 1e-3f) {
        float lo = minr * 0.9f / m.obj_flat, hi = (maxr + 1.0f) / m.obj_flat;
        m.scale = m.scale < lo ? lo : m.scale > hi ? hi : m.scale;
    }
    float flat = m.obj_flat * m.scale;
    // to the left (the grab's way turned a quarter left: x cos, z -sin) swings it left, up raises it
    float left = d.x * cosf(m.obj_yaw) - d.z * sinf(m.obj_yaw);
    float want = m.obj_yaw + left / MAG_REACH;
    float hwant = m.obj_height + d.y * (flat > 1.0f ? flat : 1.0f) / MAG_REACH;
    if (!isfinite(want) || !isfinite(hwant)) return true;
    // to the game: no faster than the object can follow (left far behind, the game lets go of it past its cancel angle)
    float step = wrap(want - have), maxs = MAG_TURN_RATE * (dt > 0 ? dt : 0.011f);
    float a = have + (step > maxs ? maxs : step < -maxs ? -maxs : step);
    float h = hwant, hmax = MAG_RISE_RATE * (dt > 0 ? dt : 0.011f);
    h = h > *height + hmax ? *height + hmax : h < *height - hmax ? *height - hmax : h;
    h = h > maxh ? maxh : h < -maxh ? -maxh : h;
    dir[0] = sinf(a), dir[1] = 0, dir[2] = cosf(a);
    *yaw = 0;
    *dist = flat < minr ? minr : flat > maxr ? maxr : flat;
    *height = h;
    mag_spin(act, grip, hw.q);
    if (getenv("SAVAGEWIND_VR_TRACE_MAGNESIS") && m.frames % 30 == 0)
        LOG("[vr] magnesis: hand moved %.2f left %.2f up -> %.1f deg, %.2f m out, %.2f m up\n", left, d.y,
            a * 57.3f, *dist, *height);
    return true;
}
