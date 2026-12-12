#!/usr/bin/env python3
"""Photo mode in the headset (S11, docs/vr/FEATURES.md): Savage Wind's free camera (`freecam on`, hle/freecam.c) in VR,
against fake_xr with a real IPD. Until 2026-12-12 the free camera's view went to the eyes as it was - no head tracking,
the eyes the same - and first person kept the eye in Link's head. Now the head is put on it as on the game's camera in
third person. Checks:
  - `freecam on` takes (in play), and VR leaves first person while it is on (`vr` first_person) and comes back after
  - the head turned 60 degrees changes the picture (the head on the free camera): left eye at yaw 0 against yaw 60
  - the eyes apart: the left and right pictures differ (stereo on the free camera)

  python tools/vr/test_vr_photo.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/photo]
"""
import argparse
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
from vr_shots import Shots, read_ppm  # noqa: E402


def pic(sh, tag, view):
    f = [x for x in sorted(os.listdir(sh.cap)) if x.startswith(tag + '_layer') and x.endswith('_view%d.ppm' % view)][0]
    w, h, px = read_ppm(os.path.join(sh.cap, f))
    return np.frombuffer(px[:w * h * 3], np.uint8).reshape(h, w, 3).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/photo')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    sh = Shots(out)
    env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_ROOMSCALE='0', FAKE_XR_IPD='0.063')
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    try:
        fp_before = T.vr_state(game).get('first_person')
        r = game.cmd('freecam', 'on', ok=False)
        time.sleep(2)
        on = isinstance(r, dict) and r.get('on') is True
        v = T.vr_state(game)
        sh.shot('y0', 'head 0 1.7 0 0 -5 0')
        sh.send('head 0 1.7 0 60 -5 0')
        time.sleep(1.5)
        sh.shot('y60', 'head 0 1.7 0 60 -5 0')
        v_after = T.vr_state(game)
        game.cmd('freecam', 'off', ok=False)
        time.sleep(2)
        fp_back = T.vr_state(game).get('first_person')
    finally:
        perf_routes.stop_game(game, proc, log)
    print('freecam on: %s; first person before %s, with it %s, after %s; world view %s, world frames %s -> %s' % (
        r, fp_before, v.get('first_person'), fp_back, v.get('world_view'), v.get('world_frames'), v_after.get('world_frames')))
    check(on, 'the free camera turns on in play')
    check(fp_before is True and v.get('first_person') is False and fp_back is True,
          'first person while it is off, third person (its view) while on')
    check(v.get('world_view') is True and v_after.get('world_frames', 0) > v.get('world_frames', 0) + 50,
          'the headset keeps the world (not the virtual screen) with it on')
    l0, r0, l60 = pic(sh, 'y0', 0), pic(sh, 'y0', 1), pic(sh, 'y60', 0)
    turn = float((np.abs(l0 - l60).max(axis=2) > 24).mean() * 100)
    eyes = float(np.abs(l0 - r0).mean())
    print('the head turned 60 deg: %.1f%% of the picture changed; left against right eye: mean difference %.1f' % (turn, eyes))
    check(turn > 30, 'the head turns the view on the free camera')
    check(eyes > 2, 'the eyes see from two places (stereo on the free camera)')
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
