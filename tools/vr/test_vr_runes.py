#!/usr/bin/env python3
"""The runes from the hands, against fake_xr with the hand simulator: the left grip at the left hip takes the rune out
(the 100% save's: the round bomb), and the right trigger throws the bomb in Link's hands.

  python tools/vr/test_vr_runes.py --save <scratch save> [--exe build/savagewind] [--out build/vr/runes]
Passes when the gesture puts the rune in hand and the bomb in Link's, and the trigger gives the game R (the throw) alone -
not Y (the weapon), ZR (the bow) or A (dropping it) - and the bomb leaves his hands. All in play: the presses of the older
test were on a clock and could fall in the loading, where it passed with no bomb at all (2026-12-27).
"""
import argparse
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

A, Y, R, ZR = 1 << 0, 1 << 3, 1 << 7, 1 << 9


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/runes')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    sim = handsim.Sim(a.save, a.out, {'SAVAGEWIND_VR_TRACE_GESTURES': '1', 'SAVAGEWIND_VR_MOTION': '0'})
    r, ok, log = sim.run, True, os.path.join(sim.out, 'game.log')

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def since(at):
        with open(log, 'rb') as f:
            f.seek(at)
            return f.read().decode('utf-8', 'replace')

    try:
        r('pose ahead')
        time.sleep(3)
        at = os.path.getsize(log)
        r('move left -0.20 1.08 0.08 0 0 0 0.4')
        r('tap grip left')
        r('pose ahead')
        time.sleep(2)
        t = since(at)
        check('[vr] gesture: in hand 0 -> 3' in t, 'the left grip at the hip: the rune in hand')
        check('[vr] carried: Item_RemoteBomb' in t, 'the bomb in Link\'s hands')
        r('xshot bomb')
        at = os.path.getsize(log)
        r('trigger right 1')
        time.sleep(0.5)
        r('trigger right 0')
        time.sleep(1.2)
        t, seen = since(at), 0
        for b in re.findall(r'\[input\] id 0 buttons (0x[0-9a-fA-F]+)', t):
            seen |= int(b, 16)
        check(seen & R and not seen & (A | Y | ZR), 'the right trigger: the throw alone (buttons %#x)' % seen)
        check('[vr] throw:' in t, 'the bomb thrown')
        r('xshot thrown')
    finally:
        sim.stop()
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
