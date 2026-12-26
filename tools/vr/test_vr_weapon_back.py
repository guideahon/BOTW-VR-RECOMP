#!/usr/bin/env python3
"""The bow put away over the left shoulder brings back the weapon it was taken out over (G15; BetterVR 1.0.3 does it too),
against fake_xr with the hand simulator: the weapon drawn at the right shoulder, the left hand's grip at the left one
(the bow), again there (the bow away). Read from the models in Link's hands (`vr` held_left, held_right: 1 a melee
weapon, 2 the bow, 3 a shield). Then the same with empty hands: the bow put away leaves them empty.

  python tools/vr/test_vr_weapon_back.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/weapon_back]
                                         [--env SAVAGEWIND_VR_WEAPON_BACK=0]   (the negative control: must fail)
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/weapon_back')
    ap.add_argument('--env', nargs='*', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    env = {'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_ROOMSCALE': '0'}
    env.update(e.split('=', 1) for e in a.env)
    sim = handsim.Sim(a.save, a.out, env)
    r = sim.run
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def hands():
        v = sim.game.cmd('vr', ok=False, timeout=60)
        return v.get('held_left'), v.get('held_right')

    def until(want, limit=4.0):   # the hands as `want` says for half a second (a draw's frames between the two aside)
        end, since = time.time() + limit, None
        while time.time() < end:
            if want(*hands()):
                since = since or time.time()
                if time.time() - since > 0.5:
                    return True
            else:
                since = None
            time.sleep(0.05)
        return False

    def shoulder(h):
        x = -0.15 if h == 'left' else 0.15
        r('move %s %g 1.65 0.12 0 0 0 0.4' % (h, x))
        r('tap grip ' + h)
        r('move %s %g 1.35 -0.40 0 0 0 0.4' % (h, 1.4 * x))

    def melee(l, rr): return rr == 1
    def bow(l, rr): return l == 2 and rr != 1
    def empty(l, rr): return rr != 1 and l != 2

    try:
        r('pose ahead')
        for _ in range(3):   # (a weapon already out is put away by the first)
            if until(melee, 1.5):
                break
            shoulder('right')
        check(until(melee), 'the weapon in the right hand %s' % (hands(),))
        shoulder('left')
        check(until(bow), 'the left shoulder: the bow, the weapon away %s' % (hands(),))
        shoulder('left')
        check(until(melee), 'again: the bow away and the weapon back in the hand %s' % (hands(),))
        shoulder('right')
        check(until(empty), 'the weapon put away %s' % (hands(),))
        shoulder('left')
        check(until(bow), 'the bow from empty hands %s' % (hands(),))
        shoulder('left')
        check(until(empty), 'put away: the hands empty as they were %s' % (hands(),))
    finally:
        sim.stop()
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
