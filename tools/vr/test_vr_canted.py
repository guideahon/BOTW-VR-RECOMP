#!/usr/bin/env python3
"""A headset whose panels are turned away from each other (Pimax 10 degrees each, Index 5; --cant is both together), against fake_xr
(FAKE_XR_CANT), and the far fog with it: with the eyes in one place (IPD 0) and each turned its own way, the two pictures
of one frame, each turned back by its own turn, must be one: the same things in the same places (the eye's own rotation
drawn) in the same light (nothing goes by the eye's rotation: BetterVR 1.0.3 mended a far fog that did). One frame: no
cloud, wind or exposure between them.

  python tools/vr/test_vr_canted.py --save <scratch save> [--place hebra rito] [--hour 6 12] [--mode multiview|stereo]
"""
import argparse
import math
import os
import re
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402
from test_vr_world_still import N, PX, ahead, rot, shifts  # noqa: E402

BLOCK = 32
PANEL = (-0.942, 0.942, 0.768, -0.890)   # (fake_xr's field: left, right, up, down)


def matrix(x, y, z, w):
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def covered(fov, given, panel):
    """all of the panel's field is in the picture given for it"""
    left, right, up, down = (math.tan(v) for v in fov)
    for tx in (math.tan(PANEL[0]), math.tan(PANEL[1])):
        for ty in (math.tan(PANEL[2]), math.tan(PANEL[3])):
            d = given.T @ panel @ np.array([tx, ty, -1.0])
            x, y = d[0] / -d[2], d[1] / -d[2]
            if d[2] >= 0 or not (left - 0.02 <= x <= right + 0.02 and down - 0.02 <= y <= up + 0.02):
                return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/canted')
    ap.add_argument('--mode', choices=('multiview', 'stereo'), default='multiview')
    ap.add_argument('--place', nargs='+', default=['hebra'])
    ap.add_argument('--hour', nargs='+', default=['6', '12'])
    ap.add_argument('--cant', nargs='+', default=['20', '0,0,15'], help='yaw[,pitch,roll] between the two eyes, half each')
    ap.add_argument('--env', action='append', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    bad = 0
    # (Stereo's eyes are two game frames: the clouds and the dust went on between them)
    limit = 0.02 if a.mode == 'multiview' else 0.1
    for place in a.place:
        for cant in a.cant:
            turn = [float(x) for x in cant.split(',')] + [0, 0]
            out = os.path.abspath(os.path.join(a.out, '%s_%s_%s' % (a.mode, place, cant.replace(',', '_'))))
            env = {'SAVAGEWIND_TEST_WARP': place, 'SAVAGEWIND_VR_RENDER': a.mode, 'SAVAGEWIND_VR_ROOMSCALE': '0',
                   'SAVAGEWIND_TEST_WEATHER': '0', 'SAVAGEWIND_TEST_TIME': a.hour[0], 'FAKE_XR_IPD': '0', 'FAKE_XR_FOV_SYM': '1',
                   'FAKE_XR_CANT': cant}
            env.update(e.split('=', 1) for e in a.env)
            sim = handsim.Sim(a.save, out, env)
            try:
                sim.run('pose down')
                for hour in a.hour:
                    sim.game.cmd('time', 'set', hour, ok=False)
                    time.sleep(4)
                    sim.run('xshot h' + hour)
            finally:
                sim.stop()
            text = open(os.path.join(out, 'fake_xr.log'), errors='replace').read()
            for hour in a.hour:
                p, all_of_it = [], True
                for e in (0, 1):
                    tag = 'h%s_layer0_view%d' % (hour, e)
                    g = [float(x) for x in re.findall(r'capture %s fov (\S+) (\S+) (\S+) (\S+) turn (\S+) (\S+) (\S+) (\S+)' % tag, text)[-1]]
                    given = matrix(*g[4:])
                    all_of_it &= covered(g[:4], given, rot(*(t / 2 * (-1 if e else 1) for t in turn[:3])))
                    p.append(ahead(os.path.join(out, 'cap', tag + '.ppm'), g[:4], given))
                s = shifts(*p[0], *p[1])
                far = float(np.hypot(*np.median(s, 0))) * PX if len(s) > 5 else 99
                (l, okl), (r, okr) = p
                d = [r[y:y + BLOCK, x:x + BLOCK].mean() / max(l[y:y + BLOCK, x:x + BLOCK].mean(), 1) - 1
                     for y in range(0, N - BLOCK + 1, BLOCK) for x in range(0, N - BLOCK + 1, BLOCK)
                     if (okl & okr)[y:y + BLOCK, x:x + BLOCK].all()]
                mid, worst = float(np.median(d)), float(np.percentile(np.abs(d), 90))
                ok = all_of_it and far < 0.2 and abs(mid) < 0.02 and worst < limit
                bad += not ok
                print('  %s %s, %s h, the eyes turned %s apart: %.2f degrees apart (%d pieces), the light %+.1f%%, 9 of 10 pieces within %.1f%%%s'
                      % ('ok  ' if ok else 'FAIL', place, hour, cant, far, len(s), mid * 100, worst * 100, '' if all_of_it else '; NOT all of the panel covered'), flush=True)
    print('PASS' if not bad else 'FAIL')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
