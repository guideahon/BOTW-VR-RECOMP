#!/usr/bin/env python3
"""The teleport in the headset (S12, docs/vr/FEATURES.md), against fake_xr in Stereo: Link goes to several places (the
control `goto`, the same move as the Cheats page's teleport) and after each one the view arrives with him: the eyes
keep getting pictures (world frames), the eye is in Link's head again (`vr` eye_from_head_flat under 0.4 m,
eye_above_head within -0.3..0.4 m: first person) and Link is far from where he was (`pos`).

  python tools/vr/test_vr_teleport.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/teleport]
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

PLACES = ('Kakariko', 'Hebra', 'Gerudo', 'Lurelin')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/teleport')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    env = {'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_RENDER': 'stereo', 'SAVAGEWIND_VR_ROOMSCALE': '0',
           'FAKE_XR_CAPTURE_EVERY': '0'}
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    def pos():
        p = game.cmd('pos', ok=False)
        if isinstance(p, dict):
            for k in ('pos', 'position'):
                if k in p and isinstance(p[k], (list, tuple)) and len(p[k]) >= 3:
                    return [float(x) for x in p[k][:3]]
            if all(k in p for k in ('x', 'y', 'z')):
                return [float(p['x']), float(p['y']), float(p['z'])]
        return None

    try:
        before = pos()
        for place in PLACES:
            r = game.cmd('goto', place, ok=False, timeout=60)
            time.sleep(12)   # (the place loads, the camera settles)
            v1 = T.vr_state(game)
            time.sleep(2)
            v2 = T.vr_state(game)
            frames = v2.get('world_frames', 0) - v1.get('world_frames', 0)
            now = pos()
            moved = math.dist(before, now) if before and now else -1
            flat, up = v2.get('eye_from_head_flat'), v2.get('eye_above_head')
            print('%-10s goto %s; Link moved %.0f m; eye %.2f m from the head flat, %.2f above; %d world frames in 2 s' % (
                place, 'error ' + str(r.get('error')) if isinstance(r, dict) and r.get('error') else 'ok', moved,
                flat if flat is not None else -1, up if up is not None else -9, frames))
            check(frames > 20, '%s: the eyes keep getting pictures after the teleport' % place)
            check(moved > 50, '%s: Link is somewhere else (%.0f m away)' % (place, moved))
            check(v2.get('first_person') is True and flat is not None and flat < 0.4 and up is not None and -0.3 < up < 0.4,
                  '%s: the eye arrived in Link\'s head' % place)
            before = now
    finally:
        perf_routes.stop_game(game, proc, log)
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
