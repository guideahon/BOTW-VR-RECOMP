#!/usr/bin/env python3
"""The parry by hand (G10), against fake_xr: the weapon out and the shield with it, the guard by the raised left hand
(G11) and by the left trigger, and the shield shoved ahead. The game's parry is A with the guard (ZL) held. Checks:
  - raising the hand guards (ZL) and is no parry, nor is lowering it;
  - shoved ahead from there: A, with ZL held for as long as A is, and Link's state (`vr` move_flags) as in the left
    trigger's own parry at its press;
  - the same shove with the guard by the trigger.
Before 2026-12-26 the raised hand's guard never parried: only the trigger's was looked at.

  python tools/vr/test_vr_parry.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/parry]
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

A, ZL = 1 << 0, 1 << 8
DOWN, UP, OUT = (-0.22, 1.00, -0.15), (-0.10, 1.45, -0.35), (-0.10, 1.45, -0.62)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/parry')
    ap.add_argument('--env', nargs='*', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    env = {'SAVAGEWIND_VR_ROOMSCALE': '0', 'SAVAGEWIND_VR_RENDER': 'multiview', 'SAVAGEWIND_VR_EXPERIMENTAL': '1'}
    env.update(e.split('=', 1) for e in a.env)
    sim = handsim.Sim(a.save, a.out, env)
    r, ok = sim.run, True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def vr():
        return sim.game.cmd('vr', ok=False, timeout=60)

    def watch(seconds, got):   # the buttons and Link's state while it lasts
        end = time.time() + seconds
        while time.time() < end:
            v = vr()
            got.append((v.get('controller_buttons', 0), int(v.get('move_flags', -1)), v.get('motion_shield')))
        return got

    def move(q, got):   # the left hand to q in 0.15 s (fake_xr's own: a jump takes that long), watched for 0.7 s
        sim.set_hand('left', q, handsim.quat_euler(0, 0, 0))
        sim.push(settle=0)
        return watch(0.7, got)

    def tell(name, got):
        states = sorted({f & 0xffffffff for _, f, _ in got})
        print('     %s: A in %d of %d looks, ZL in %d; Link %s' % (
            name, sum(1 for b, _, _ in got if b & A), len(got), sum(1 for b, _, _ in got if b & ZL),
            ' '.join('%x' % s for s in states)), flush=True)
        return set(states)

    def parried(got):
        return any(b & A for b, _, _ in got) and all(b & ZL for b, _, _ in got if b & A)

    try:
        r('pose ahead')
        r('hand left %g %g %g 0 0 0' % DOWN)
        for _ in range(3):   # (the weapon out at the right shoulder, the shield with it)
            v = vr()
            if v.get('held_right') == 1 and v.get('held_left') == 3:
                break
            r('draw')
        v = vr()
        check(v.get('held_right') == 1 and v.get('held_left') == 3, 'a weapon and a shield in the hands (%s, %s)'
              % (v.get('held_right'), v.get('held_left')))
        idle = tell('still', watch(0.5, []))
        # the trigger's press: its own parry, what the game does with one
        sim.state['triggerleft'] = 'value /user/hand/left/input/trigger/value 1'
        sim.push(settle=0)
        got = watch(1.2, [])
        own = tell("the trigger's press", got)
        check(parried(got), "the trigger's press parries")
        own -= idle
        r('trigger left 0')
        time.sleep(1)
        # the raised hand
        got = move(UP, [])
        tell('raised', got)
        check(got[-1][0] & ZL and got[-1][2], 'the raised hand guards')
        check(not any(b & A for b, _, _ in got), 'raising it is no parry')
        got = move(OUT, [])
        did = tell('shoved ahead', got)
        check(parried(got), 'the raised shield shoved ahead parries, the guard held')
        check(own & did, "Link's state as in the trigger's own parry (%s)" % ' '.join('%x' % s for s in own & did))
        r('move left %g %g %g 0 0 0 0.5' % UP)
        time.sleep(0.8)
        got = move(DOWN, [])
        tell('lowered', got)
        check(not any(b & A for b, _, _ in got) and not got[-1][0] & ZL, 'lowering it is no parry, and the guard is gone')
        # the guard by the trigger, the hand at rest ahead, shoved
        r('hand left %g %g %g 0 0 0' % UP)
        r('trigger left 1')
        time.sleep(1.2)
        got = move(OUT, [])
        tell("the trigger's guard, shoved", got)
        check(parried(got), "the trigger's guard shoved ahead parries")
    finally:
        sim.stop()
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
