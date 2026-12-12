#!/usr/bin/env python3
"""Roomscale against a wall (K09, docs/vr/FEATURES.md), against fake_xr in first person: Link walks with the stick up to
the rock ahead of the Great Plateau's start (as test_vr_through_walls.py), then the player steps 60 cm forward in the
room, into the rock. Roomscale pushes Link toward the head; the rock stops him, and the view must not stay inside it:
roomscale gives up (the log's "Link could not reach the head") and puts the view back over him - the eye back within
40 cm of his head (`vr` eye_from_head_flat). A step in the open, before reaching the rock, is followed by Link instead
(he moves about as far; the eye over him again).

  python tools/vr/test_vr_roomscale_wall.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/rs_wall]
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

LS = '/user/hand/left/input/thumbstick'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/rs_wall')
    ap.add_argument('--walk', type=float, default=5.0)
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    sh = Shots(out)
    env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_ROOMSCALE='1')
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    pos = lambda: game.cmd('pos', ok=False)  # noqa: E731
    try:
        sh.send('head 0 1.7 0 0 0 0')
        time.sleep(2)
        # a step in the open first: 50 cm to the side
        p0 = pos()
        sh.send('head 0.5 1.7 0 0 0 0')
        time.sleep(3)
        p1 = pos()
        open_eye = T.vr_state(game).get('eye_from_head_flat')
        open_move = math.hypot(p1['x'] - p0['x'], p1['z'] - p0['z'])
        # walk to the rock (the stick), the head back over Link
        sh.send('head 0.5 1.7 0 0 0 0', 'stick %s 0 1' % LS)
        time.sleep(a.walk)
        sh.send('head 0.5 1.7 0 0 0 0', 'stick %s 0 0' % LS)
        time.sleep(1.5)
        n0 = open(os.path.join(out, 'game.log'), errors='replace').read().count('Link could not reach the head')
        p2 = pos()
        sh.send('head 0.5 1.7 -0.6 0 0 0')   # (60 cm forward in the room: into the rock)
        time.sleep(3)
        p3 = pos()
        v = T.vr_state(game)
        n1 = open(os.path.join(out, 'game.log'), errors='replace').read().count('Link could not reach the head')
    finally:
        perf_routes.stop_game(game, proc, log)
    wall_move = math.hypot(p3['x'] - p2['x'], p3['z'] - p2['z'])
    print('in the open: Link moved %.2f m for a 0.5 m step, the eye %.2f m from his head after' % (open_move, open_eye or -1))
    print('at the rock: Link moved %.2f m for a 0.6 m step into it; gave up %d time(s); the eye %.2f m from his head after'
          % (wall_move, n1 - n0, v.get('eye_from_head_flat') or -1))
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    check(open_move > 0.3 and (open_eye or 9) < 0.4, 'in the open Link follows the head')
    check(wall_move < 0.4, 'the rock stops him (%.2f m)' % wall_move)
    check(n1 > n0, 'roomscale gives up against the rock')
    check((v.get('eye_from_head_flat') or 9) < 0.4, 'the view back over him, not inside the rock')
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
