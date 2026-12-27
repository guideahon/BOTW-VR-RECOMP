#!/usr/bin/env python3
"""Opening and closing a menu, the map and the scope with the monitor's window hidden (the default in VR) does not stop
the game: X11 kept that window's first present for 0.3 s each time play gave way to a menu, 2026-12-27. The game's frames
(SAVAGEWIND_FRAME_LOG=1) while they open and close, eight times each: no present held, at most three longer
than 200 ms (the pictures' size changes too, and the pictures taken here; 12 to 15 before), and the virtual screen's picture there (not black).

  python tools/vr/test_vr_menu_hitch.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/menu_hitch]
"""
import argparse
import os
import re
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

CLICK = '/user/hand/right/input/thumbstick/click'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/menu_hitch')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    s = handsim.Sim(a.save, out, {'SAVAGEWIND_FRAME_LOG': '1', 'SAVAGEWIND_VR_RENDER': 'multiview'})
    ok, lum = True, {}
    path = os.path.join(out, 'game.log')

    def check(c, what):
        nonlocal ok
        ok &= bool(c)
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)

    try:
        s.run('head 0 1.7 0 0 0 0')
        time.sleep(1.5)
        start = os.path.getsize(path)
        for i in range(8):
            for name in ('plus', 'minus', 'scope'):
                if name == 'scope':
                    s.run('button %s 1' % CLICK)
                    time.sleep(0.6)
                    s.run('button %s 0' % CLICK)
                else:
                    s.game.cmd('press', name, ok=False)
                time.sleep(0.9)
                if i == 7:
                    s.run('xshot ' + name)
                    p = os.path.join(out, 'cap', name + '_layer0_quad.ppm')
                    lum[name] = float(np.asarray(Image.open(p).convert('L')).std()) if os.path.exists(p) else None
                s.game.cmd('press', 'b', ok=False)
                time.sleep(0.9)
        end = os.path.getsize(path)
    finally:
        s.stop()
    with open(path, 'rb') as f:
        f.seek(start)
        text = f.read(end - start).decode(errors='replace')
    t = [float(x) for x in re.findall(r'\[ft\] ([\d.]+) ', text)]
    gaps = sorted((b - c for b, c in zip(t[1:], t)), reverse=True)
    held = len(re.findall(r'\[vk\] present took', text))
    long = [g for g in gaps if g > 200]
    print('     %d frames in %.0f s; the longest %s ms' % (len(t), (t[-1] - t[0]) / 1000, ' '.join('%.0f' % g for g in gaps[:12])))
    check(len(t) > 1000 and len(long) <= 3 and not held, '%d frames over 200 ms in 48 openings and closings (%d presents held)' % (len(long), held))
    for name, v in lum.items():
        check(v is not None and v > 5, '%s: a picture on the virtual screen (contrast %s)' % (name, v if v is None else '%.0f' % v))
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
