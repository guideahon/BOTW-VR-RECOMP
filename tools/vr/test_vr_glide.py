#!/usr/bin/env python3
"""The paraglider in VR (I06, docs/vr/FEATURES.md), against fake_xr with the hand simulator, at Zora's Domain.

Link is given the paraglider and teleported 40 m up; in the air the Quest layout's jump (the right stick pushed up,
vr_gestures.h; play_water.py pressed B, the cancel, and the glider did not always open) opens it. The player's movement
flags must say gliding (1 << 15), Link must come down slowly (under 4 m a second; falling he drops ~15 m in the first
2 s), the stick must steer him (over 4 m across) and the eye must stay in his head (eye_from_head_flat under 0.4 m).

  python tools/vr/test_vr_glide.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/glide]
  --no-open: the jump left out (the negative control: must fail)
"""
import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import re_run  # noqa: E402
import test_vr_game as T  # noqa: E402

GLIDE = 1 << 15
RS = '/user/hand/right/input/thumbstick'
LS = '/user/hand/left/input/thumbstick'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/glide')
    ap.add_argument('--port', type=int, default=7873)
    ap.add_argument('--no-open', action='store_true')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    re_run._next_port = a.port
    sim = handsim.Sim(a.save, a.out, {'SAVAGEWIND_TEST_WARP': '3315.61,255.64,-501.00', 'SAVAGEWIND_VR_STEREO': '1'})
    g, r = sim.game, sim.run
    ok = True

    def vr():
        return g.cmd('vr', ok=False, timeout=60)

    def pos():
        p = g.cmd('pos', ok=False)
        return float(p['x']), float(p['y']), float(p['z'])

    def check(c, what):
        nonlocal ok
        ok &= bool(c)
        print('{:4} {}'.format('ok' if c else 'FAIL', what), flush=True)

    try:
        r('pose ahead')
        time.sleep(3)
        g.cmd('give', 'paraglider', ok=False, timeout=60)
        x0, y0, z0 = pos()
        g.cmd('teleport', '%.1f' % x0, '%.1f' % (y0 + 40), '%.1f' % z0, ok=False, timeout=60)
        time.sleep(0.8)
        flags, seen = 0, 0
        if not a.no_open:
            for _ in range(3):   # (a jump in the air opens it; once more if the first came before the fall)
                r('stick right 0 1')
                time.sleep(0.2)
                r('stick right 0 0')
                time.sleep(0.5)
                flags = int(vr().get('move_flags', -1))
                seen |= max(flags, 0)
                if flags > 0 and flags & GLIDE:
                    break
        else:
            time.sleep(1.5)
        _, ya, _ = pos()
        time.sleep(2.0)
        xb, yb, zb = pos()
        v = vr()
        f = int(v.get('move_flags', -1))
        seen |= max(f, 0)
        eye = v.get('eye_from_head_flat')
        sink = (ya - yb) / 2.0
        print('     flags {:#x} (seen {:#x}), sinking {:.1f} m/s, the eye {} m from his head'.format(f, seen, sink, eye),
              flush=True)
        check(seen & GLIDE, 'the jump in the air opens the paraglider (flags 1 << 15)')
        check(0 < sink < 4.0, 'Link comes down slowly ({:.1f} m/s)'.format(sink))
        check(eye is not None and float(eye) < 0.4, 'the eye in his head while gliding')
        r('stick left 1 0')
        time.sleep(2.0)
        r('stick left 0 0')
        xc, yc, zc = pos()
        moved = math.hypot(xc - xb, zc - zb)
        print('     steered {:.1f} m across, {:.1f} m down'.format(moved, yb - yc), flush=True)
        check(moved > 4.0, 'the stick steers him ({:.1f} m)'.format(moved))
    finally:
        sim.stop()
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
