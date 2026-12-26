// runtime/vr/vr_gestures.h: BetterVR's body slots and control scheme. A standing player looking along -z, head at
// 1.7 m; hands put over each slot, grips and buttons pressed over time, and the game buttons that come out checked.
#include "vr/vr_gestures.h"
#include "vr_test.h"

#define BIT(k) (1ull << (k))

static vr_gesture_in base(double now) {
    vr_gesture_in in = {0};
    in.head = vr_g3v(0, 1.7f, 0);
    in.fwd = vr_g3v(0, 0, -1);
    in.right = vr_g3v(1, 0, 0);
    in.drop_enabled = true;
    in.hand[0] = vr_g3v(-0.25f, 1.1f, -0.35f);   // (hands ahead at the belly: no slot)
    in.hand[1] = vr_g3v(0.25f, 1.1f, -0.35f);
    in.now = now;
    return in;
}

// run frames at 90 Hz from t0 to t1 with in (its now set each frame); returns the OR of the buttons
static uint64_t run(vr_gesture_state *s, vr_gesture_in in, double t0, double t1) {
    uint64_t all = 0;
    for (double t = t0; t < t1; t += 1.0 / 90) {
        in.now = t;
        all |= vr_gestures(s, &in);
    }
    return all;
}

static const vr_g3 RSHOULDER = {0.15f, 1.65f, 0.12f}, LSHOULDER = {-0.15f, 1.65f, 0.12f},
                   LWAIST = {-0.25f, 1.0f, 0.05f}, RWAIST = {0.25f, 1.0f, 0.05f}, MOUTH = {0.02f, 1.62f, -0.1f};

int main(void) {
    VR_TEST("slots");
    vr_g3 h = vr_g3v(0, 1.7f, 0), f = vr_g3v(0, 0, -1), r = vr_g3v(1, 0, 0);
    CHECK_EQ_INT(vr_gesture_slot(h, f, r, RSHOULDER), VR_SLOT_RSHOULDER);
    CHECK_EQ_INT(vr_gesture_slot(h, f, r, LSHOULDER), VR_SLOT_LSHOULDER);
    CHECK_EQ_INT(vr_gesture_slot(h, f, r, LWAIST), VR_SLOT_LWAIST);
    CHECK_EQ_INT(vr_gesture_slot(h, f, r, RWAIST), VR_SLOT_RWAIST);
    CHECK_EQ_INT(vr_gesture_slot(h, f, r, MOUTH), VR_SLOT_MOUTH);
    CHECK_EQ_INT(vr_gesture_slot(h, f, r, vr_g3v(0.3f, 1.2f, -0.4f)), VR_SLOT_NONE);       // ahead
    CHECK_EQ_INT(vr_gesture_slot(h, f, r, vr_g3v(0.5f, 1.7f, 0.3f)), VR_SLOT_NONE);        // behind but far
    // the head turned 90 deg left (looking along -x): the right shoulder is now behind +x... rotated with it
    vr_g3 f2 = vr_g3v(-1, 0, 0), r2 = vr_g3v(0, 0, -1);
    CHECK_EQ_INT(vr_gesture_slot(h, f2, r2, vr_g3v(0.12f, 1.65f, -0.15f)), VR_SLOT_RSHOULDER);
    // a head pitched down: its flattened forward still decides behind / ahead
    vr_g3 f3 = vr_g3v(0, -0.7f, -0.714f);
    CHECK_EQ_INT(vr_gesture_slot(h, f3, r, RSHOULDER), VR_SLOT_RSHOULDER);

    // (BetterVR 1.0.1) the mouth sits below and ahead of the eyes: cupped hands there whistle, in front of the eyes not
    CHECK_EQ_INT(vr_gesture_slot(h, f, r, vr_g3v(0, 1.58f, -0.12f)), VR_SLOT_MOUTH);
    CHECK_EQ_INT(vr_gesture_slot(h, f, r, vr_g3v(0, 1.88f, -0.05f)), VR_SLOT_NONE);
    // seated: the hips are ahead of the head (leaning back), the waist slot reaches further forward
    CHECK_EQ_INT(vr_gesture_slot(h, f, r, vr_g3v(-0.25f, 1.0f, -0.1f)), VR_SLOT_NONE);
    CHECK_EQ_INT(vr_gesture_slot_ex(h, f, r, vr_g3v(-0.25f, 1.0f, -0.1f), true), VR_SLOT_LWAIST);

    VR_TEST("a hand swinging past the left hip takes no rune out (BetterVR 1.0.1)");
    {
        vr_gesture_state sw = {0};
        vr_gesture_in i2 = base(0);
        i2.hand[0] = LWAIST;
        i2.hand_speed[0] = 2.5f;   // a slash's follow-through
        i2.grip[0] = true;
        uint64_t b2 = run(&sw, i2, 0, 0.1);
        i2.grip[0] = false;
        b2 |= run(&sw, i2, 0.1, 0.2);
        CHECK(!(b2 & BIT(VRB_L)) && !(b2 & BIT(VRB_A)));
        CHECK_EQ_INT(sw.held, VR_HELD_NONE);
    }

    VR_TEST("a rune out: a grip away from the slots steers Magnesis, it does not press A (that lets go)");
    {
        vr_gesture_state mg = {0};
        mg.held = VR_HELD_RUNE;
        vr_gesture_in i3 = base(0);
        i3.grip[1] = true;
        uint64_t b3 = run(&mg, i3, 0, 0.6);
        i3.grip[1] = false;
        b3 |= run(&mg, i3, 0.6, 0.7);
        CHECK(!(b3 & BIT(VRB_A)));
    }

    VR_TEST("equip and put away from the shoulders and the waist");
    vr_gesture_state s = {0};
    vr_gesture_in in = base(0);
    CHECK(run(&s, in, 0, 0.2) == 0);   // nothing pressed, no slot: nothing
    in.hand[1] = RSHOULDER;
    in.grip[1] = true;
    uint64_t b = run(&s, in, 0.2, 0.3);
    in.grip[1] = false;
    b |= run(&s, in, 0.3, 0.5);
    CHECK(b & BIT(VRB_Y));
    CHECK(!(b & BIT(VRB_A)));
    CHECK_EQ_INT(s.held, VR_HELD_MELEE);
    in.grip[1] = true;   // again: put away
    b = run(&s, in, 0.5, 0.6);
    in.grip[1] = false;
    b |= run(&s, in, 0.6, 0.62);
    CHECK(b & BIT(VRB_B));
    CHECK_EQ_INT(s.held, VR_HELD_NONE);
    in.hand[1] = base(0).hand[1];
    run(&s, in, 0.62, 0.8);
    in.hand[0] = LSHOULDER;   // the left hand over the left shoulder: the bow
    in.grip[0] = true;
    b = run(&s, in, 0.8, 0.9);
    in.grip[0] = false;
    b |= run(&s, in, 0.9, 0.92);
    CHECK(b & BIT(VRB_ZR));
    CHECK_EQ_INT(s.held, VR_HELD_BOW);
    in.hand[0] = LWAIST;
    run(&s, in, 0.92, 1.0);
    in.grip[0] = true;   // the left waist: the rune
    b = run(&s, in, 1.0, 1.1);
    in.grip[0] = false;
    b |= run(&s, in, 1.1, 1.12);
    CHECK(b & BIT(VRB_L));
    CHECK_EQ_INT(s.held, VR_HELD_RUNE);
    run(&s, in, 1.12, 1.3);
    CHECK(s.haptic[0] == 0);

    VR_TEST("the bow put away brings back the weapon it was taken out over (Y), and only then");
    for (int k = 0; k < 3; k++) {   // 0: over the weapon; 1: with empty hands; 2: over the weapon, turned off
        vr_gesture_state w = {0};
        vr_gesture_in wi = base(0);
        wi.weapon_back = k != 2;
        w.held = k == 1 ? VR_HELD_NONE : VR_HELD_MELEE;
        run(&w, wi, 0, 0.2);
        wi.hand[0] = LSHOULDER, wi.grip[0] = true;
        uint64_t wb = run(&w, wi, 0.2, 0.3);
        wi.grip[0] = false;
        wb |= run(&w, wi, 0.3, 0.6);
        CHECK((wb & BIT(VRB_ZR)) && !(wb & BIT(VRB_Y)));
        CHECK_EQ_INT(w.held, VR_HELD_BOW);
        wi.grip[0] = true;
        wb = run(&w, wi, 0.6, 0.7);
        wi.grip[0] = false;
        wb |= run(&w, wi, 0.7, 1.0);
        CHECK((k == 0) == !!(wb & BIT(VRB_Y)) && (k != 0) == !!(wb & BIT(VRB_B)));
        CHECK_EQ_INT(w.held, k == 0 ? VR_HELD_MELEE : VR_HELD_NONE);
    }

    VR_TEST("quick menus: held over a slot, open while held, the choice taken out on letting go");
    vr_gesture_state q = {0};
    in = base(0);
    in.hand[1] = RSHOULDER;
    in.grip[1] = true;
    b = run(&q, in, 0, 0.45);
    CHECK(!(b & BIT(VRB_RIGHT)));   // not yet
    b = run(&q, in, 0.45, 1.5);
    CHECK(b & BIT(VRB_RIGHT));      // the weapons menu, held
    CHECK(q.menu_open[1]);
    in.grip[1] = false;
    b = run(&q, in, 1.5, 1.6);
    CHECK(!(b & BIT(VRB_RIGHT)));
    CHECK(b & BIT(VRB_Y));          // the chosen weapon out
    CHECK_EQ_INT(q.held, VR_HELD_MELEE);
    in.hand[1] = base(0).hand[1];
    in.hand[0] = LSHOULDER;          // with a melee weapon out, the left shoulder held: shields (d-pad left)
    in.grip[0] = true;
    b = run(&q, in, 1.6, 2.4);
    CHECK(b & BIT(VRB_LEFT));
    in.grip[0] = false;
    run(&q, in, 2.4, 2.6);
    in.hand[0] = LWAIST;             // the waist held: runes (d-pad up)
    in.grip[0] = true;
    b = run(&q, in, 2.6, 3.4);
    CHECK(b & BIT(VRB_UP));
    in.grip[0] = false;
    b = run(&q, in, 3.4, 3.5);
    CHECK(b & BIT(VRB_L));

    VR_TEST("drop: a grip held at the right waist");
    vr_gesture_state d = {0};
    d.held = VR_HELD_MELEE;
    in = base(0);
    in.hand[1] = RWAIST;
    in.hand_held[1] = VR_HAND_MELEE;
    in.grip[1] = true;
    b = run(&d, in, 0, 0.4);
    CHECK(b == 0);                         // no grab at the waist, nothing before the hold
    b = run(&d, in, 0.4, 0.8);
    CHECK(b & BIT(VRB_RIGHT));             // the weapons' quick menu (right hand)
    CHECK(!(b & BIT(VR_G_DROP_BUTTON)));
    b = run(&d, in, 0.8, 1.6);
    CHECK(b & BIT(VRB_RIGHT));
    CHECK(b & BIT(VR_G_DROP_BUTTON));                 // the selector's drop
    b = run(&d, in, 1.95, 2.5);
    CHECK(b == 0);                         // done: the menu let go, once a press though the grip stays down
    CHECK_EQ_INT(d.held, VR_HELD_NONE);
    in.grip[1] = false;
    run(&d, in, 2.5, 2.7);
    in.hand[0] = vr_g3v(0.2f, 1.0f, 0.05f);   // the left hand reaching across to the right waist: the shields
    in.hand_held[0] = VR_HAND_SHIELD;
    in.grip[0] = true;
    b = run(&d, in, 2.7, 4.3);
    CHECK(b & BIT(VRB_LEFT));
    CHECK(b & BIT(VR_G_DROP_BUTTON));
    CHECK(!(b & BIT(VRB_A)));
    in.grip[0] = false;
    run(&d, in, 4.3, 4.8);                 // (the drop ends at 1.4 s, the grip let go or not)
    in.hand[0] = base(0).hand[0];
    in.hand[1] = RWAIST;                   // a short press at the right waist: nothing
    in.grip[1] = true;
    b = run(&d, in, 4.8, 5.0);
    in.grip[1] = false;
    b |= run(&d, in, 5.0, 5.3);
    CHECK(b == 0);

    VR_TEST("drop: a bow in the left hand opens the bows selector");
    vr_gesture_state db = {0};
    db.held = VR_HELD_BOW;
    in = base(0);
    in.hand[0] = RWAIST;
    in.hand_held[0] = VR_HAND_BOW;
    in.grip[0] = true;
    b = run(&db, in, 0, 0.8);
    CHECK(b & BIT(VRB_RIGHT));
    CHECK(!(b & BIT(VRB_LEFT)));
    b = run(&db, in, 0.8, 1.6);
    CHECK(b & BIT(VR_G_DROP_BUTTON));
    CHECK(!(b & BIT(VRB_LEFT)));
    in.grip[0] = false;
    run(&db, in, 1.6, 2.1);
    CHECK(!db.drop_t0[0] && !db.drop_done[0]);
    CHECK_EQ_INT(db.held, VR_HELD_NONE);
    in.hand_held[0] = VR_HAND_EMPTY;
    in.grip[0] = true;
    b = run(&db, in, 2.1, 3.9);
    CHECK(!(b & (BIT(VRB_LEFT) | BIT(VRB_RIGHT) | BIT(VR_G_DROP_BUTTON))));

    VR_TEST("drop: the Sheikah Slate is not droppable");
    vr_gesture_state dr = {0};
    dr.held = VR_HELD_RUNE;
    in = base(0);
    in.hand[0] = RWAIST;
    in.grip[0] = true;
    b = run(&dr, in, 0, 2.0);
    CHECK(!(b & (BIT(VRB_LEFT) | BIT(VRB_RIGHT) | BIT(VR_G_DROP_BUTTON) | BIT(VRB_A))));
    CHECK_EQ_INT(dr.held, VR_HELD_RUNE);

    VR_TEST("drop: disabled option leaves the quick selector closed");
    vr_gesture_state off = {0};
    in = base(0);
    in.drop_enabled = false;
    in.hand[1] = RWAIST;
    in.hand_held[1] = VR_HAND_MELEE;
    in.grip[1] = true;
    b = run(&off, in, 0, 2.0);
    CHECK(!(b & (BIT(VRB_LEFT) | BIT(VRB_RIGHT) | BIT(VR_G_DROP_BUTTON) | BIT(VRB_A))));

    VR_TEST("a grip that takes hold of the weapon with both hands does not grab");
    vr_gesture_state n = {0};
    in = base(0);
    in.no_grab[0] = true;
    in.grip[0] = true;
    CHECK(!(run(&n, in, 0, 0.3) & BIT(VRB_A)));
    in.grip[0] = false;
    in.no_grab[0] = false;
    run(&n, in, 0.3, 0.5);
    in.grip[0] = true;
    CHECK(run(&n, in, 0.5, 0.7) & BIT(VRB_A));   // (elsewhere it grabs again)

    VR_TEST("grab, whistle");
    vr_gesture_state g = {0};
    in = base(0);
    in.grip[0] = true;   // a grip away from every slot: grab / interact
    b = run(&g, in, 0, 0.1);
    CHECK(b & BIT(VRB_A));
    in.grip[0] = false;
    run(&g, in, 0.1, 0.3);
    in.hand[0] = vr_g3v(-0.03f, 1.62f, -0.1f);
    in.hand[1] = MOUTH;
    in.grip[0] = in.grip[1] = true;
    b = run(&g, in, 0.3, 0.6);
    CHECK(b & BIT(VRB_DOWN));
    CHECK(!(b & BIT(VRB_A)));

    VR_TEST("right trigger: use what is in hand; throw from the shoulder");
    vr_gesture_state u = {0};
    in = base(0);
    in.trigger[1] = true;
    b = run(&u, in, 0, 0.1);
    CHECK(b & BIT(VRB_Y));           // nothing out: attack takes the weapon out
    CHECK_EQ_INT(u.held, VR_HELD_MELEE);
    in.trigger[1] = false;
    run(&u, in, 0.1, 0.2);
    in.hand[1] = RSHOULDER;          // the weapon out, the hand at the shoulder, trigger held: throw
    in.trigger[1] = true;
    b = run(&u, in, 0.2, 0.6);
    CHECK(b & BIT(VRB_R));
    in.hand[1] = vr_g3v(0.2f, 1.5f, -0.6f);   // swung forward still holding: still R
    b = run(&u, in, 0.6, 0.7);
    CHECK(b & BIT(VRB_R));
    in.trigger[1] = false;           // let go: thrown
    b = run(&u, in, 0.7, 0.8);
    CHECK(!(b & BIT(VRB_R)));
    CHECK_EQ_INT(u.held, VR_HELD_NONE);
    u.held = VR_HELD_BOW;
    in.trigger[1] = true;
    b = run(&u, in, 0.8, 0.9);
    CHECK(b & BIT(VRB_ZR));
    CHECK(!(b & BIT(VRB_Y)));
    u.held = VR_HELD_RUNE;
    b = run(&u, in, 0.9, 1.0);
    CHECK(b & BIT(VRB_A));
    CHECK(!(b & (BIT(VRB_R) | BIT(VRB_ZR) | BIT(VRB_Y))));

    VR_TEST("climbing or gliding: A lets go at once (B); riding: A is A, the grips spur and brake (BetterVR 1.0.1)");
    {
        vr_gesture_state c = {0};
        in = base(0);
        in.climbing = true;
        in.a = true;
        b = run(&c, in, 0, 0.05);
        CHECK(b & BIT(VRB_B));
        CHECK(!(b & BIT(VRB_A)));
        in.a = false;
        b = run(&c, in, 0.05, 0.3);
        CHECK(!(b & BIT(VRB_A)) && !(b & BIT(VRB_B)));   // (no tap left behind)
        // the Quest layout: A stays A on a wall (an apple reached from a tree; its B lets go - 2026-11-26)
        vr_gesture_state qc = {0};
        in = base(0);
        in.quest = true;
        in.climbing = true;
        in.a = true;
        b = run(&qc, in, 0, 0.05);
        CHECK(b & BIT(VRB_A));
        CHECK(!(b & BIT(VRB_B)));
        vr_gesture_state r = {0};
        in = base(1);
        in.riding = true;
        in.a = true;
        b = run(&r, in, 1, 1.6);
        CHECK(b & BIT(VRB_A));
        CHECK(!(b & BIT(VRB_B)));                        // (held: not run)
        in.a = false;
        in.grip[1] = true;                               // right grip away from the slots: A, and no grab tap
        b = run(&r, in, 1.6, 1.8);
        CHECK(b & BIT(VRB_A));
        in.grip[1] = false;
        b = run(&r, in, 1.8, 2.2);
        CHECK(!(b & BIT(VRB_A)));
        in.grip[0] = true;                               // left grip: B (brake)
        b = run(&r, in, 2.2, 2.4);
        CHECK(b & BIT(VRB_B));
        in.grip[0] = false;
        in.hand[1] = RSHOULDER;                          // over a slot the grip still takes the weapon out (Y)
        in.grip[1] = true;
        b = run(&r, in, 2.4, 2.5);
        in.grip[1] = false;
        b |= run(&r, in, 2.5, 2.8);
        CHECK(b & BIT(VRB_Y));
        CHECK(!(b & BIT(VRB_A)));
        // a pat on the horse's neck: the left hand low ahead, moving - L; still, or not riding, nothing
        vr_gesture_state p = {0};
        in = base(5);
        in.riding = true;
        in.hand[0] = vr_g3v(-0.1f, 0.95f, -0.45f);
        b = run(&p, in, 5, 5.3);
        CHECK(!(b & BIT(VRB_L)));
        in.hand_speed[0] = 1.5f;
        b = run(&p, in, 5.3, 5.5);
        CHECK(b & BIT(VRB_L));
        vr_gesture_state q = {0};
        in.riding = false;
        b = run(&q, in, 6, 6.5);
        CHECK(!(b & BIT(VRB_L)));
    }

    VR_TEST("on a sand seal the grip away from the slots does not grab (A would jump), over a slot it still works (P15)");
    for (int quest = 0; quest < 2; quest++) {
        vr_gesture_state ss = {0};
        in = base(1);
        in.quest = quest;
        in.seal = true;
        in.grip[0] = true;                               // left grip, away from the slots
        b = run(&ss, in, 1, 1.2);
        in.grip[0] = false;
        b |= run(&ss, in, 1.2, 1.6);
        CHECK(!(b & BIT(VRB_A)));
        CHECK(!(b & BIT(VRB_B)));                        // (not the horse's brake either)
        in.hand[1] = RSHOULDER;                          // over the shoulder: the weapon out (Y)
        in.grip[1] = true;
        b = run(&ss, in, 1.6, 1.7);
        in.grip[1] = false;
        b |= run(&ss, in, 1.7, 2.0);
        CHECK(b & BIT(VRB_Y));
        vr_gesture_state fs = {0};                       // (the control: on foot the same grip grabs)
        in = base(3);
        in.quest = quest;
        in.grip[0] = true;
        b = run(&fs, in, 3, 3.2);
        in.grip[0] = false;
        b |= run(&fs, in, 3.2, 3.6);
        CHECK(b & BIT(VRB_A));
    }

    VR_TEST("riding with nothing in hand: the right trigger soothes the horse (L), no weapon drawn (BetterVR 1.0.2)");
    for (int quest = 0; quest < 2; quest++) {
        vr_gesture_state s = {0};
        in = base(0);
        in.quest = quest;
        in.riding = true;
        in.trigger[1] = true;
        b = run(&s, in, 0, 1.2);                         // (held past the weapons' menu time: still soothing)
        CHECK(b & BIT(VRB_L));
        CHECK(!(b & (BIT(VRB_Y) | BIT(VRB_RIGHT))));
        CHECK(s.held == VR_HELD_NONE);
        CHECK(s.haptic[1] || s.trig_was_ride);
        in.trigger[1] = false;
        b = run(&s, in, 1.2, 1.5);
        CHECK(!(b & (BIT(VRB_L) | BIT(VRB_Y))));         // (let go: nothing, no attack tap left behind)
        // a weapon in hand: the trigger attacks on horseback as on foot
        s.held = VR_HELD_MELEE;
        in.trigger[1] = true;
        b = run(&s, in, 1.5, 1.6);
        CHECK(b & BIT(VRB_Y));
        CHECK(!(b & BIT(VRB_L)));
        // on foot, nothing in hand: the trigger draws (Y), never L
        vr_gesture_state f = {0};
        in = base(3);
        in.quest = quest;
        in.trigger[1] = true;
        b = run(&f, in, 3, 3.1);
        CHECK(b & BIT(VRB_Y));
        CHECK(!(b & BIT(VRB_L)));
    }

    VR_TEST("buttons: A tap grab / held run, B jump, Y rune / menu, stick clicks");
    vr_gesture_state k = {0};
    in = base(0);
    in.a = true;
    b = run(&k, in, 0, 0.2);
    CHECK(!(b & BIT(VRB_B)));
    in.a = false;
    b = run(&k, in, 0.2, 0.3);
    CHECK(b & BIT(VRB_A));
    in.a = true;
    b = run(&k, in, 0.3, 1.0);
    CHECK(b & BIT(VRB_B));            // held: run
    in.a = false;
    b = run(&k, in, 1.0, 1.1);
    CHECK(!(b & BIT(VRB_A)));         // (no grab after a run)
    in.b = true;
    CHECK(run(&k, in, 1.1, 1.2) & BIT(VRB_X));
    in.b = false;
    in.y = true;
    b = run(&k, in, 1.2, 1.3);
    in.y = false;
    b |= run(&k, in, 1.3, 1.4);
    CHECK(b & BIT(VRB_L));
    CHECK(!(b & BIT(VRB_UP)));
    in.y = true;
    b = run(&k, in, 1.4, 2.2);
    CHECK(b & BIT(VRB_UP));
    in.y = false;
    run(&k, in, 2.2, 2.4);
    in.lclick = true;
    run(&k, in, 2.4, 2.5);
    in.lclick = false;
    CHECK(run(&k, in, 2.5, 2.6) & BIT(VRB_LSTICK));
    in.lclick = true;
    CHECK(run(&k, in, 2.6, 3.4) & BIT(VRB_B));   // held: run
    in.lclick = false;
    run(&k, in, 3.4, 3.6);
    in.rclick = true;
    run(&k, in, 3.6, 3.7);
    in.rclick = false;
    CHECK(run(&k, in, 3.7, 3.8) & BIT(VRB_PLUS));
    in.rclick = true;
    CHECK(run(&k, in, 3.8, 4.6) & BIT(VRB_RSTICK));   // held: scope

    VR_TEST("the Quest layout: A, B, jump on the stick, the triggers' menus and parry, the grips' bows and arrows");
    VR_TEST("the rune selector uses the right stick without jumping");
    {
        vr_gesture_state q = {0};
        vr_gesture_in qi = base(0);
        qi.quest = true;
        qi.y = true;
        qi.ry = 0.9f;
        uint64_t qb = run(&q, qi, 0, 0.7);
        CHECK(qb & BIT(VRB_UP));
        CHECK(!(qb & BIT(VRB_X)));
        CHECK(vr_g_quick_menu(&q));
        qi.y = false;
        qi.quick_ui = true;
        qb = run(&q, qi, 0.7, 0.8);
        CHECK(!(qb & BIT(VRB_X)));
        qi.quick_ui = false;
        CHECK(run(&q, qi, 0.8, 0.9) & BIT(VRB_X));
    }
    VR_TEST("the scope's aim on the right stick: no jump, nor after it until the stick comes back");
    {
        vr_gesture_state q = {0};
        vr_gesture_in qi = base(0);
        qi.quest = qi.scope = true;
        qi.ry = 0.9f;
        CHECK(!(run(&q, qi, 0, 0.5) & BIT(VRB_X)));
        qi.scope = false;
        CHECK(!(run(&q, qi, 0.5, 1) & BIT(VRB_X)));
        qi.ry = 0;
        run(&q, qi, 1, 1.1);
        qi.ry = 0.9f;
        CHECK(run(&q, qi, 1.1, 1.2) & BIT(VRB_X));
    }
    {
        vr_gesture_state q = {0};
        vr_gesture_in qi = base(0);
        qi.quest = true;
        qi.trigger_menus = true;   // (SAVAGEWIND_VR_TRIGGER_MENUS=1: the triggers' menus; off by default, below)
        uint64_t qb;
        qi.a = true;
        CHECK(run(&q, qi, 0, 0.05) & BIT(VRB_A));
        qi.a = false, qi.b = true;
        qb = run(&q, qi, 0.05, 0.1);
        CHECK((qb & BIT(VRB_B)) && !(qb & BIT(VRB_X)));
        qi.b = false, qi.ry = 0.9f;
        CHECK(run(&q, qi, 0.1, 0.15) & BIT(VRB_X));   // jump
        qi.ry = 0.9f, qi.magnesis = true;
        CHECK(!(run(&q, qi, 0.15, 0.2) & BIT(VRB_X)));   // (not while Magnesis pulls)
        qi.ry = 0, qi.magnesis = false;
        run(&q, qi, 0.2, 0.3);
        // right trigger: a press attacks once; held, the weapons' menu; let go, the weapon out
        qi.trigger[1] = true;
        qb = run(&q, qi, 0.3, 0.5);
        CHECK((qb & BIT(VRB_Y)) && !(qb & BIT(VRB_RIGHT)));
        CHECK(run(&q, qi, 0.5, 1.0) & BIT(VRB_RIGHT));
        qi.trigger[1] = false;
        CHECK(run(&q, qi, 1.0, 1.1) & BIT(VRB_Y));
        run(&q, qi, 1.1, 1.4);
        // left trigger: guard at once; held 0.7 s: the shields' menu, the guard let go
        qi.trigger[0] = true;
        qb = run(&q, qi, 1.4, 1.9);
        CHECK((qb & BIT(VRB_ZL)) && !(qb & BIT(VRB_LEFT)));
        qb = run(&q, qi, 2.2, 2.4);
        CHECK((qb & BIT(VRB_LEFT)) && !(qb & BIT(VRB_ZL)));
        qi.trigger[0] = false;
        run(&q, qi, 2.4, 2.6);
        // right grip away from the slots: a press takes the bow out (ZR), not grab (A); held: the bows' menu
        q.held = VR_HELD_NONE;
        qi.grip[1] = true;
        qb = run(&q, qi, 2.6, 2.7);
        CHECK(!(qb & BIT(VRB_A)));
        qi.grip[1] = false;
        CHECK(run(&q, qi, 2.7, 2.8) & BIT(VRB_ZR));
        CHECK(q.held == VR_HELD_BOW);
        qi.grip[1] = true;   // (the bows' menu: the bow drawn, then d-pad right)
        qb = run(&q, qi, 2.8, 3.4);
        CHECK((qb & BIT(VRB_ZR)) && !(qb & BIT(VRB_RIGHT)));
        CHECK(run(&q, qi, 3.65, 3.9) & (BIT(VRB_RIGHT) | BIT(VRB_ZR)));
        qi.grip[1] = false;
        qb = run(&q, qi, 3.9, 4.2);   // let go: the draw cancelled (B under ZR), the bow still out
        CHECK((qb & BIT(VRB_B)) && (qb & BIT(VRB_ZR)));
        CHECK(q.held == VR_HELD_BOW);
        run(&q, qi, 4.2, 4.5);
        // with the bow out, the left grip held: the arrows' menu (ZR, then d-pad left), not grab
        qi.grip[0] = true;
        qb = run(&q, qi, 4.5, 4.6);
        CHECK(!(qb & BIT(VRB_A)));
        run(&q, qi, 4.6, 5.3);
        CHECK(run(&q, qi, 5.3, 5.6) & BIT(VRB_LEFT));
        qi.grip[0] = false;
        run(&q, qi, 5.6, 6.0);
        // nothing in hand: the left grip grabs
        q.held = VR_HELD_NONE;
        qi.grip[0] = true;
        CHECK(run(&q, qi, 6.0, 6.1) & BIT(VRB_A));
        qi.grip[0] = false;
        run(&q, qi, 6.1, 6.4);
        // the left trigger's press: the guard, then A (the parry); A itself does nothing while guarding
        qi.trigger[0] = true;
        qb = run(&q, qi, 6.4, 6.55);
        CHECK((qb & BIT(VRB_ZL)) && (qb & BIT(VRB_A)));
        qi.a = true;
        CHECK(!(run(&q, qi, 6.7, 6.8) & BIT(VRB_A)));
        qi.a = false, qi.trigger[0] = false;
        run(&q, qi, 6.8, 7.0);
        // the whistle: both hands at the mouth, both triggers; no guard, attack or parry meanwhile
        qi.hand[0] = vr_g3v(-0.06f, 1.6f, -0.12f), qi.hand[1] = vr_g3v(0.08f, 1.58f, -0.15f);
        qi.trigger[0] = true;
        qb = run(&q, qi, 7.0, 7.05);
        CHECK(!(qb & BIT(VRB_ZL)) && !(qb & BIT(VRB_A)) && !(qb & BIT(VRB_DOWN)));
        qi.trigger[1] = true;
        qb = run(&q, qi, 7.05, 7.1);
        CHECK((qb & BIT(VRB_DOWN)) && !(qb & BIT(VRB_ZL)) && !(qb & BIT(VRB_Y)));
        qi.trigger[0] = qi.trigger[1] = false;
        qi.hand[0] = base(0).hand[0], qi.hand[1] = base(0).hand[1];
        run(&q, qi, 7.1, 7.3);
        // B held: a tap, not a run
        qi.b = true;
        CHECK(run(&q, qi, 7.3, 7.35) & BIT(VRB_B));
        CHECK(!(run(&q, qi, 7.7, 8.3) & BIT(VRB_B)));
        qi.b = false;
    }
    VR_TEST("the Quest layout: with the weapon out the right trigger holds Y (charged attack), with the shield out the "
            "left trigger holds the guard - neither opens its quick menu");
    {
        vr_gesture_state w = {0};
        vr_gesture_in wi = base(0);
        wi.quest = true;
        wi.trigger_menus = true;
        wi.hand_held[1] = VR_HAND_MELEE, wi.hand_held[0] = VR_HAND_SHIELD;
        w.held = VR_HELD_MELEE;
        wi.trigger[1] = true;
        bool every = true;
        uint64_t any = 0;
        for (double t = 0; t < 1.5; t += 1.0 / 90) {   // (1.5 s: past the menu's 0.6 s)
            wi.now = t;
            uint64_t b = vr_gestures(&w, &wi);
            every &= (b & BIT(VRB_Y)) != 0;
            any |= b;
        }
        CHECK(every);                       // Y held the whole time: the game charges the attack
        CHECK(!(any & BIT(VRB_RIGHT)));     // no weapons' menu
        wi.trigger[1] = false;
        CHECK(!(run(&w, wi, 1.5, 1.6) & BIT(VRB_Y)));   // let go: Y let go (the charged attack)
        wi.trigger[0] = true;
        every = true, any = 0;
        for (double t = 1.6; t < 3.0; t += 1.0 / 90) {
            wi.now = t;
            uint64_t b = vr_gestures(&w, &wi);
            every &= (b & BIT(VRB_ZL)) != 0;
            any |= b;
        }
        CHECK(every);                       // the guard held as long as the trigger
        CHECK(!(any & BIT(VRB_LEFT)));      // no shields' menu
        wi.trigger[0] = false;
        run(&w, wi, 3.0, 3.2);
        // the hands empty again: the menus by trigger come back
        wi.hand_held[1] = wi.hand_held[0] = VR_HAND_EMPTY;
        w.held = VR_HELD_NONE;
        wi.trigger[1] = true;
        CHECK(run(&w, wi, 3.2, 4.2) & BIT(VRB_RIGHT));
        wi.trigger[1] = false;
        run(&w, wi, 4.2, 4.5);
    }

    VR_TEST("the Quest layout by default (BetterVR's triggers): the triggers held never open a menu, empty hands too");
    {
        vr_gesture_state d = {0};
        vr_gesture_in di = base(0);
        di.quest = true;
        di.trigger[1] = true;
        bool every = true;
        uint64_t any = 0;
        for (double t = 0; t < 1.5; t += 1.0 / 90) {
            di.now = t;
            uint64_t b = vr_gestures(&d, &di);
            every &= (b & BIT(VRB_Y)) != 0;
            any |= b;
        }
        CHECK(every && !(any & BIT(VRB_RIGHT)));   // Y held from an empty hand: taken out and charged, no menu
        di.trigger[1] = false;
        run(&d, di, 1.5, 1.7);
        di.trigger[0] = true;
        any = run(&d, di, 1.7, 3.0);
        CHECK((any & BIT(VRB_ZL)) && !(any & BIT(VRB_LEFT)));
        di.trigger[0] = false;
        run(&d, di, 3.0, 3.2);
        // the right shoulder's grip held: the weapons' menu (d-pad right)
        di.hand[1] = RSHOULDER, di.grip[1] = true;
        CHECK(run(&d, di, 3.2, 4.2) & BIT(VRB_RIGHT));
    }

    VR_TEST("the left shoulder's grip held, no weapon out: the bows' menu is the bow drawn's (ZR with the d-pad's right), "
            "not the weapons' (the d-pad alone); with a weapon out: the shields' (d-pad left)");
    {
        vr_gesture_state l = {0};
        vr_gesture_in li = base(0);
        li.quest = true;
        li.hand[0] = LSHOULDER, li.grip[0] = true;
        run(&l, li, 0, 0.6);   // (past the hold: the menu opens)
        uint64_t lb = run(&l, li, 0.6, 1.2);
        CHECK((lb & BIT(VRB_ZR)) && (lb & BIT(VRB_RIGHT)));
        li.grip[0] = false;
        run(&l, li, 1.2, 1.6);
        vr_gesture_state m = {0};
        vr_gesture_in mi = base(0);
        mi.quest = true;
        m.held = VR_HELD_MELEE;
        mi.hand[0] = LSHOULDER, mi.grip[0] = true;
        run(&m, mi, 0, 0.6);
        uint64_t mb = run(&m, mi, 0.6, 1.2);
        CHECK((mb & BIT(VRB_LEFT)) && !(mb & BIT(VRB_ZR)));
    }

    VR_TEST("parry: a fast left thrust ahead while guarding; not a jolt, a small move or a sideways swing");
    vr_gesture_state p = {0};
    in = base(0);
    in.trigger[0] = true;
    vr_g3 rest = in.hand[0];
    bool parried = false;
    for (int i = 0; i < 30; i++) {   // still, the tracking jittering 1 cm a frame at a speed reading of 2 m/s
        in.now = i / 90.0;
        in.hand[0] = vr_g3v(rest.x, rest.y, rest.z + (i & 1 ? 0.01f : -0.01f));
        in.hand_speed[0] = 2.0f;
        parried |= (vr_gestures(&p, &in) & BIT(VRB_A)) != 0;
    }
    CHECK(!parried);
    for (int i = 0; i < 10; i++) {   // 8 cm ahead, slowly: no parry
        in.now = (30 + i) / 90.0;
        in.hand[0] = vr_g3v(rest.x, rest.y, rest.z - 0.008f * i);
        in.hand_speed[0] = 0.7f;
        parried |= (vr_gestures(&p, &in) & BIT(VRB_A)) != 0;
    }
    CHECK(!parried);
    for (int i = 0; i < 10; i++) {   // 30 cm sideways, fast: no parry
        in.now = (40 + i) / 90.0;
        in.hand[0] = vr_g3v(rest.x + 0.03f * i, rest.y, rest.z - 0.08f);
        in.hand_speed[0] = 2.7f;
        parried |= (vr_gestures(&p, &in) & BIT(VRB_A)) != 0;
    }
    CHECK(!parried);
    for (int i = 0; i < 10; i++) {   // a short shove: 12 cm ahead in a tenth of a second at 1.3 m/s: parry
        in.now = (50 + i) / 90.0;
        in.hand[0] = vr_g3v(rest.x + 0.27f, rest.y, rest.z - 0.08f - 0.0133f * i);
        in.hand_speed[0] = 1.3f;
        parried |= (vr_gestures(&p, &in) & BIT(VRB_A)) != 0;
    }
    CHECK(parried);
    vr_gesture_state p2 = {0};
    in = base(0);
    in.trigger[0] = false;     // not guarding: no parry
    for (int i = 0; i < 10; i++) {
        in.now = i / 90.0;
        in.hand[0] = vr_g3v(rest.x, rest.y, rest.z - 0.03f * i);
        in.hand_speed[0] = 2.7f;
        CHECK(!(vr_gestures(&p2, &in) & BIT(VRB_A)));
    }
    VR_TEST("parry with the guard by the raised hand: a shove, not the hand's raising or lowering; the guard held for it");
    {
        vr_gesture_state r = {0};
        vr_gesture_in ri = base(0);
        vr_g3 up = vr_g3v(rest.x, 1.45f, -0.35f);
        uint64_t rb = 0;
        int n = 0;
        #define RAISED(z, y, speed, on) (ri.now = n++ / 90.0, ri.hand[0] = vr_g3v(up.x, (y), (z)), ri.hand_speed[0] = (speed), \
                                         ri.shield_up = (on), rb = vr_gestures(&r, &ri))
        for (int i = 0; i < 20; i++)   // raised in a fifth of a second, 2.5 m/s, seen as up halfway: no parry
            CHECK(!(RAISED(-0.05f - 0.015f * i, 0.95f + 0.025f * i, 2.5f, i > 10) & BIT(VRB_A)));
        for (int i = 0; i < 20; i++) CHECK(!(RAISED(up.z, up.y, 0.1f, true) & BIT(VRB_A)));
        bool hit = false, alone = false;
        for (int i = 0; i < 20; i++) {   // shoved ahead 40 cm: past the raised hand's reach on the way
            RAISED(up.z - 0.02f * i, up.y, 1.8f, i < 14);
            hit |= (rb & BIT(VRB_A)) != 0;
            alone |= (rb & BIT(VRB_A)) && !(rb & BIT(VRB_ZL));
        }
        CHECK(hit && !alone);
        for (int i = 0; i < 90; i++) RAISED(up.z, up.y, 0.1f, true);
        CHECK(!(rb & BIT(VRB_ZL)));   // (the guard itself is the raised hand's own: vr_input.c)
        for (int i = 0; i < 20; i++)   // lowered, fast: no parry
            CHECK(!(RAISED(up.z + 0.015f * i, up.y - 0.025f * i, 2.5f, i < 8) & BIT(VRB_A)));
        #undef RAISED
    }
    VR_TEST("magnesis: a rune out, a grip held: rise and fall to the stick, push and pull to the d-pad");
    vr_gesture_state m = {0};
    m.held = VR_HELD_RUNE;
    in = base(0);
    in.grip[1] = true;
    run(&m, in, 0, 0.1);
    CHECK(m.stick_ry_set);
    CHECK_NEAR(m.stick_ry, 0, 1e-6);
    in.hand[1].y += 0.15f;   // up 15 cm: the stick fully up
    b = run(&m, in, 0.1, 0.2);
    CHECK_NEAR(m.stick_ry, 1, 1e-4);
    in.hand[1].y -= 0.30f;   // down: fully down
    run(&m, in, 0.2, 0.3);
    CHECK_NEAR(m.stick_ry, -1, 1e-4);
    in.hand[1].y += 0.15f;
    in.hand[1].z -= 0.12f;   // pushed away (ahead is -z): d-pad up
    b = run(&m, in, 0.3, 0.4);
    CHECK(b & BIT(VRB_UP));
    in.hand[1].z += 0.24f;   // pulled near: d-pad down
    b = run(&m, in, 0.4, 0.5);
    CHECK(b & BIT(VRB_DOWN));
    in.grip[1] = false;      // let go: nothing more
    run(&m, in, 0.5, 0.6);
    CHECK(!m.stick_ry_set);
    vr_gesture_state m2 = {0};   // no rune out: a grip is a grab, no magnesis
    in = base(0);
    in.grip[1] = true;
    in.hand[1].y += 0.2f;
    run(&m2, in, 0, 0.2);
    CHECK(!m2.stick_ry_set);
    VR_TEST_END("test_vr_gestures");
}
