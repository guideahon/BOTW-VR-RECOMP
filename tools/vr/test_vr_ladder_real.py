#!/usr/bin/env python3
"""Ladders on a real ladder (C34, docs/vr/FEATURES.md), against fake_xr: Link put 1.5 m from a ladder in the Gerudo
Highlands (FldObj_StageGerdoLadder_A_01 at -1583.6, 143.1, 2381.7, from the map's placement), the head turned to it and
the left thumbstick pushed forward: he steps onto it (the move flags' ladder bit, 1 << 4). Then the head turned aside
(0, 90, -90, 180 degrees from the ladder, each from the bottom again) and the stick pushed forward for 2 s: he must
climb over 1 m each time, wherever the player looks.
BetterVR turns the stick on a ladder from the view's way to Link's (its hook_FixLadder); here the game already reads it
against Link - without the turn he climbs 3.5 m in every direction, with it not at all looking 90 degrees aside
(2026-12-12) - so the turn is off by default (SAVAGEWIND_VR_LADDER=1: on). The run with it on is printed, not judged.

  python tools/vr/test_vr_ladder_real.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/ladder_real]
"""
import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
from vr_shots import Shots  # noqa: E402

LADDER, ROT = (-1583.63, 143.05, 2381.74), -1.7599996
LS = '/user/hand/left/input/thumbstick'
TURNS = (0, 90, -90, 180)


def run(a, fix):
    out = os.path.abspath('%s_%s' % (a.out, 'fix' if fix else 'default'))
    sh = Shots(out)
    env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_ROOMSCALE='0')
    if fix:
        env['SAVAGEWIND_VR_LADDER'] = '1'
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    res = []
    try:
        fx, fz = math.sin(ROT), math.cos(ROT)
        yaw = math.degrees(math.atan2(-fx, -fz))   # (head yaw 0 walks along +z here; this one faces the ladder)
        for turn in TURNS:
            sh.send('head 0 1.7 0 0 0 0', 'stick %s 0 0' % LS)
            game.cmd('teleport', '%.2f' % (LADDER[0] + 1.5 * fx), '%.2f' % (LADDER[1] + 0.5),
                     '%.2f' % (LADDER[2] + 1.5 * fz), ok=False)
            time.sleep(2.5)
            head = 'head 0 1.7 0 %.1f 0 0' % yaw
            sh.send(head)
            time.sleep(1)
            sh.send(head, 'stick %s 0 1' % LS)
            on, seen, start = False, [], game.cmd('pos', ok=False)
            for _ in range(30):   # (onto it)
                time.sleep(0.1)
                flags = T.vr_state(game).get('move_flags', 0)
                if not seen or seen[-1] != flags:
                    seen.append(flags)
                if (flags & 0x490) == 0x10:
                    on = True
                    break
            sh.send(head, 'stick %s 0 0' % LS)
            time.sleep(0.5)
            if not on:   # (three of four missed it once and none in the next run, 2026-12-26: what he did instead)
                at = game.cmd('pos', ok=False)
                print('       not onto it: from %s to %s, move flags %s' % (
                    *(' '.join('%.2f' % q.get(k, 0) for k in 'xyz') for q in (start, at)), ' '.join('%#x' % v for v in seen)), flush=True)
            y0 = game.cmd('pos', ok=False).get('y', 0)
            f0 = T.vr_state(game).get('ladder_frames', 0)
            aside = 'head 0 1.7 0 %.1f 0 0' % (yaw + turn)
            sh.send(aside)
            time.sleep(1)
            sh.send(aside, 'stick %s 0 1' % LS)
            time.sleep(2)
            sh.send(aside, 'stick %s 0 0' % LS)
            time.sleep(0.3)
            y1 = game.cmd('pos', ok=False).get('y', 0)
            res.append((turn, on, y1 - y0, T.vr_state(game).get('ladder_frames', 0) - f0))
    finally:
        perf_routes.stop_game(game, proc, log)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/ladder_real')
    ap.add_argument('--with-fix', action='store_true', help='also the run with BetterVR\'s turn on (printed only)')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    for turn, on, dy, fr in run(a, False):
        print('default, the head %4d deg aside: on the ladder %s, climbed %.2f m, %d frames turned' % (turn, on, dy, fr))
        check(on, 'onto the ladder (head %d)' % turn)
        check(dy > 1.0 and fr == 0, 'forward climbs looking %d deg aside (%.2f m)' % (turn, dy))
    if a.with_fix:
        for turn, on, dy, fr in run(a, True):
            print('SAVAGEWIND_VR_LADDER=1, the head %4d deg aside: on %s, climbed %.2f m, %d frames turned' % (turn, on, dy, fr))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
