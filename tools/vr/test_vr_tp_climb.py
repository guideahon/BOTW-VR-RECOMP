#!/usr/bin/env python3
"""A teleport asked for while Link climbs: the wall takes him back every update, and the hold for a far jump sent him off
again each time - 36 ms a frame of the game's physics for up to two minutes (found 2026-12-27, looking for hitches).
Checks that it ends by itself within a few seconds, that what it says is true (there, or still on the wall), and that if it
gave up the same teleport arrives once he lets go.

python3 tools/vr/test_vr_tp_climb.py --save <dir> [--out <dir>]
"""
import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

PLACE = 'swr:1 x=1756.87 y=205.50 z=-999.12 yaw=102.1 pitch=10.0'  # by the stable, a rock face straight ahead
TO_WALL = math.atan2(1.0, 3.5)  # (from there to the rock, along the ground: x east, z south)
FAR = (-1000.0, 400.0, 1900.0)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/tp_climb')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    s = handsim.Sim(a.save, os.path.abspath(a.out), {})
    g = s.game
    bad = []

    def pos():
        q = g.cmd('pos', ok=False)
        return q['x'], q['y'], q['z']

    def tp(to, wait):
        """Asks for it; the state it ends in, and after how long."""
        g.cmd('teleport', *[str(v) for v in to], ok=False)
        t = time.time()
        while time.time() - t < wait:
            time.sleep(0.1)
            q = g.cmd('teleport', 'status', ok=False)
            if q.get('state') in ('done', 'failed'):
                break
        return q.get('state'), time.time() - t, q.get('message', '')

    try:
        time.sleep(1)
        climbing = False
        for n in range(3):
            g.cmd('goto', *PLACE.split(), ok=False)
            time.sleep(6 if not n else 3)
            print('try %d: at %.1f %.1f %.1f' % ((n + 1,) + pos()))
            stick = 0.0  # (the stick's turn from forward: where forward takes him differs from run to run, so it is steered)
            for _ in range(14):
                q0 = g.cmd('pos', ok=False)
                s.run('stick left %.3f %.3f' % (math.sin(stick), math.cos(stick)))
                time.sleep(0.4)
                q = g.cmd('pos', ok=False)
                climbing = q['y'] > q0['y'] + 0.1 and q['stamina'] < q0['stamina'] - 3
                if climbing:
                    break
                dx, dz = q['x'] - q0['x'], q['z'] - q0['z']
                if math.hypot(dx, dz) > 0.3:
                    stick += math.remainder(TO_WALL - math.atan2(dz, dx), math.tau)
            if climbing:
                break
            s.run('stick left 0 0')
        s.run('stick left 0 0')
        time.sleep(0.5)
        here = pos()
        print('on the wall at %.1f %.1f %.1f' % here)
        s.run('xshot wall')
        if not climbing:
            bad.append('he did not climb: nothing tested')
        else:
            st, t, why = tp(FAR, 15)
            now = pos()
            print('teleport while climbing: %s in %.1f s (%s), he is %.1f m from where he was' % (st, t, why, math.dist(now, here)))
            there = math.hypot(now[0] - FAR[0], now[2] - FAR[2]) < 20
            if t > 6:
                bad.append('the teleport did not end by itself')
            if (st == 'done') != there:
                bad.append('it says %s and he is %s' % (st, 'there' if there else 'not there'))
            if not there:
                g.cmd('press', 'b', '120', ok=False)
                time.sleep(2)
                print('let go: at %.1f %.1f %.1f' % pos())
                st, t, why = tp(FAR, 30)
                now = pos()
                print('after letting go: %s in %.1f s (%s)' % (st, t, why))
                if st != 'done' or math.hypot(now[0] - FAR[0], now[2] - FAR[2]) > 20:
                    bad.append('the teleport did not arrive after letting go')
    finally:
        s.stop()
    print('FAIL: ' + '; '.join(bad) if bad else 'PASS')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
