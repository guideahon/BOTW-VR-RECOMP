#!/usr/bin/env python3
"""The runes' quick menu opens on the rune chosen and stays there with the left hand raised as if guarding: the guard's
ZL took the choice back to the row's first rune half a second later (2026-12-27).

  python3 tools/vr/test_vr_rune_stays.py --save <scratch save> [--exe ...] [--out build/vr/rune_stays]
"""
import argparse
import os
import sys
import time

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

RUNES = '/user/hand/left/input/y/click'
STICK = '/user/hand/right/input/thumbstick'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/rune_stays')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    s = handsim.Sim(a.save, a.out, {'SAVAGEWIND_VR_RENDER': 'multiview'})
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def put(key, line):
        s.state[key] = line
        s.push(settle=0)

    def chosen(name):   # the rune in the choice's frame, at the row's middle
        path = os.path.join(a.out, name + '.png')
        s.game.cmd('shot', os.path.relpath(path), ok=False)
        time.sleep(0.25)
        return Image.open(path).convert('RGB').resize((672, 378), Image.BOX).crop((317, 118, 353, 152))

    def blue(im):       # (the rune in use has a blue tile)
        px = list(im.getdata())
        return sum(b > 200 and r < 60 for r, g, b in px) / len(px)

    def apart(p, q):
        return sum(abs(x - y) for x, y in zip(p.tobytes(), q.tobytes())) / len(p.tobytes())

    try:
        s.run('head 0 1.7 0 0 0 0')
        time.sleep(1)
        put('r', 'button %s 1' % RUNES)
        time.sleep(1.2)
        first = chosen('first')
        for _ in range(2):
            put('s', 'stick %s 1 0' % STICK)
            time.sleep(0.3)
            put('s', 'stick %s 0 0' % STICK)
            time.sleep(0.5)
        moved = chosen('moved')
        put('r', 'button %s 0' % RUNES)
        time.sleep(1.5)
        check(apart(first, moved) > 25, 'another rune chosen (%.1f from the first)' % apart(first, moved))
        for i in range(4):
            put('r', 'button %s 1' % RUNES)   # (held until the pictures are taken)
            time.sleep(0.6)
            held = s.game.cmd('vr', ok=False)   # (the guard as the menu is open)
            for _ in range(4):   # (the menu's own picture: blue at its middle, or the eye's again)
                at = chosen('open%d' % i)
                if blue(at) > 0.2:
                    break
            time.sleep(0.8)
            # (a picture now and then is the eye's, squeezed, not the window's: the closest of four)
            d = min(apart(at, chosen('later%d_%d' % (i, k))) for k in range(4))
            put('r', 'button %s 0' % RUNES)
            time.sleep(1.4)
            check(blue(at) > 0.2 and d < 12, 'opened %d: on the rune in use, and still there (%.0f%% blue, %.1f apart)'
                  % (i + 1, blue(at) * 100, d))
        shield = held
        print('     guard:', {k: v for k, v in shield.items() if 'shield' in k or 'guard' in k}, flush=True)
    finally:
        s.stop()
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
