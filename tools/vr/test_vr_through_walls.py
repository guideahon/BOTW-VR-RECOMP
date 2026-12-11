#!/usr/bin/env python3
"""Options > VR > Camera through walls (P14), against fake_xr in third person: Link walks up to the rock ahead of the
Great Plateau's start, then the head turns round, so the game's camera, behind him, would be in the rock and is
pulled in toward him (the game's collision). Two runs: off (the game's: the camera pulled in) and on (vr_camera.c: the
distance of the last 2 s kept). Each samples the eye's distance from Link's head (`vr` eye_from_head_flat) for a few
seconds facing away from the rock; with it on the camera must be put back (`vr` third_unpushed) and further than off.
If the camera is never pulled in (the rock out of reach), it says so and fails.

  python tools/vr/test_vr_through_walls.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/walls]
"""
import argparse
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
from vr_shots import Shots  # noqa: E402

LS = '/user/hand/left/input/thumbstick'


def run(a, on):
    out = os.path.abspath('%s_%s' % (a.out, 'on' if on else 'off'))
    sh = Shots(out)
    env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_RENDER='stereo', SAVAGEWIND_VR_ROOMSCALE='0',
               SAVAGEWIND_VR_VIEW='third', SAVAGEWIND_VR_CAMERA_THROUGH_WALLS='1' if on else '0')
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    try:
        sh.send('head 0 1.7 0 0 0 0', 'stick %s 0 1' % LS)   # (walk to the rock ahead)
        time.sleep(a.walk)
        sh.send('head 0 1.7 0 0 0 0', 'stick %s 0 0' % LS)
        time.sleep(1)
        sh.send('head 0 1.7 0 180 -5 0')                      # (face away: the camera between him and the rock)
        time.sleep(2)
        d = []
        for _ in range(12):
            v = T.vr_state(game)
            if v.get('eye_from_head_flat') is not None:
                d.append(v['eye_from_head_flat'])
            time.sleep(0.25)
        sh.shot('away', 'head 0 1.7 0 180 -5 0')
        unpushed = T.vr_state(game).get('third_unpushed', 0)
    finally:
        perf_routes.stop_game(game, proc, log)
    return (statistics.median(d) if d else -1), unpushed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/walls')
    ap.add_argument('--walk', type=float, default=5.0)
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    d_off, u_off = run(a, False)
    d_on, u_on = run(a, True)
    print('off: the eye %.2f m from Link\'s head (flat), put back %d frames' % (d_off, u_off))
    print('on:  the eye %.2f m from Link\'s head (flat), put back %d frames' % (d_on, u_on))
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    check(u_off == 0, 'off: the game\'s camera left as it is')
    check(u_on > 0, 'on: the camera put back where the game pulled it in (the rock reached)')
    check(d_on > d_off + 0.3, 'on: the camera further from Link than the game\'s pulled-in one')
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
