#!/usr/bin/env python3
"""Roomscale (docs/VR.md), against fake_xr, first person: the head steps 50 cm to the right in the room and stays there.
With roomscale on, Link walks under it: he moves about as far, and ends with the drawn eye (the camera, read from the
TAA matrix) above him again (within 25 cm: the eye sits 18 cm ahead of his centre) while the eye itself stayed where the head put it. With it off (a second step,
`set vr_roomscale 1`), Link does not move and the eye moves away from him by the step.

  python tools/vr/test_vr_roomscale.py --save <scratch save> [--out build/vr/roomscale]
"""
import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', default='build/vr/roomscale')
    a = ap.parse_args()
    sim = handsim.Sim(a.save, a.out, {})   # (live: the headset's clock runs faster than the real one here)
    game = sim.game
    ok = True

    def check(cond, what):
        nonlocal ok
        ok &= bool(cond)
        print(('  ok   ' if cond else '  FAIL ') + what)

    def at(wait):
        time.sleep(wait)
        p, c = game.cmd('pos', ok=False), T.camera(game)
        return (p['x'], p['z']), (c['x'], c['z'])

    def dist(u, v):
        return math.hypot(u[0] - v[0], u[1] - v[1])

    try:
        sim.run('head 0 1.7 0 0 0 0')
        link0, eye0 = at(3)
        f0 = game.cmd('vr', ok=False).get('roomscale_frames', 0)
        sim.run('head 0.5 1.7 0 0 0 0')
        link1, eye1 = at(0)          # right after the step: the eye moved, Link not yet much
        link2, eye2 = at(5)          # settled
        f1 = game.cmd('vr', ok=False).get('roomscale_frames', 0)
        print('Link moved {:.2f} m, the eye {:.2f} m (then {:.2f} m more while he caught up); eye to Link at the end '
              '{:.2f} m; roomscale on {} cameras'.format(dist(link0, link2), dist(eye0, eye1), dist(eye1, eye2),
                                                          dist(eye2, link2), f1 - f0))
        check(0.3 < dist(link0, link2) < 0.8, 'roomscale on: Link walked about the step')
        check(dist(eye1, eye2) < 0.15, 'the eye stayed where the head put it while he walked')
        check(dist(eye2, link2) < 0.25, 'the eye ended above Link again (its 0.18 m ahead of his centre)')
        check(f1 > f0, 'roomscale walked him')
        sim.run('head 0 1.7 0 0 0 0')
        time.sleep(4)
        game.cmd('set', 'vr_roomscale', '1', ok=False)
        link3, eye3 = at(1)
        sim.run('head 0.5 1.7 0 0 0 0')
        link4, eye4 = at(4)
        print('roomscale off: Link moved {:.2f} m, the eye {:.2f} m'.format(dist(link3, link4), dist(eye3, eye4)))
        check(dist(link3, link4) < 0.1 and dist(eye3, eye4) > 0.35, 'roomscale off: the eye moves alone')
    finally:
        sim.stop()
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
