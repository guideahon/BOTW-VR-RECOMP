#!/usr/bin/env python3
"""The stamina wheel in first person (runtime/vr/vr_camera.c vr_ui_project, VR_UI_STAMINA), against fake_xr in Mono:
Link sprints at the Great Plateau and the window's picture (the eye's view in Mono, the HUD drawn in) is searched for
the wheel's green. It must be in the upper left, under the hearts, and to the right of the column of icons there
(the rune, the d-pad, the champions' abilities with their counts): at BetterVR's own place it sat on Mipha's Grace and
its "x1" (a tester's screenshot, 2026-11-28).

  python tools/vr/test_vr_stamina.py --save <the 100% save> [--exe build/native-vr/savagewind] [--out build/vr/stamina]
"""
import argparse
import os
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_vr_game as T  # noqa: E402


def wheel(path):
    """The green of the wheel in the window's left half: its box as shares of the picture (x0, y0, x1, y1), or None."""
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    h, w, _ = a.shape
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # (the wheel's green has blue in it, 72-141; sunlit leaves none: a tree by the hearts once stretched the box to the
    # picture's edge, 2026-12-15)
    m = (g > 170) & (r < 110) & (b > 40) & (b < 150) & (g - r > 90)
    m[:, w // 2:] = False
    m[int(h * 0.75):, :] = False   # (the hands, below)
    ys, xs = np.nonzero(m)
    if len(xs) < 40:
        return None
    near = (np.abs(xs - np.median(xs)) < 0.05 * w) & (np.abs(ys - np.median(ys)) < 0.05 * h)   # (stray pixels away)
    xs, ys = xs[near], ys[near]
    if len(xs) < 40:
        return None
    return xs.min() / w, ys.min() / h, xs.max() / w, ys.max() / h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=os.path.join(T.TREE, 'build', 'native-vr', 'savagewind'))
    ap.add_argument('--out', default=os.path.join(T.TREE, 'build', 'vr', 'stamina'))
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    import handsim  # noqa: E402 (after T.EXE: re_run boots with it)
    sim = handsim.Sim(a.save, os.path.abspath(a.out), {'SAVAGEWIND_VR_STEREO': '0'})
    found = []
    try:
        r = sim.run
        r('pose ahead')
        time.sleep(3)
        r('game stick l 0 1 1200')
        r('game hold b')
        for k in range(4):
            time.sleep(1.5)
            r('shot run%d' % k)
            box = wheel(os.path.join(os.path.abspath(a.out), 'run%d.png' % k))
            print('run%d wheel %s' % (k, box and ' '.join('%.3f' % v for v in box)), flush=True)
            if box:
                found.append(box)
        r('game release all')
    finally:
        sim.stop()
    T.check(bool(found), 'the stamina wheel shows while sprinting ({} of 4 pictures)'.format(len(found)))
    if not found:
        return 1
    # (the median box of the pictures that found it: a sprint that ends on a sunlit slope adds its brightest grass to
    #  the green, 2026-11-29: the last picture's box 0.10-0.16 x 0.25-0.65 failed a suite, the other three 0.25-0.28)
    x0, y0, x1, y1 = (float(np.median([b[i] for b in found])) for i in range(4))
    T.check(x1 < 0.35 and y1 < 0.6, 'the wheel is in the upper left, by the hearts (box {:.2f}-{:.2f} x {:.2f}-{:.2f})'
            .format(x0, x1, y0, y1))
    T.check(x0 > 0.11, 'the wheel is right of the icon column (its left edge at {:.3f} of the width, over 0.11: the icons end at about 0.09, and at -482 it was 0.07)'
            .format(x0))
    return 1 if T.failures else 0


if __name__ == '__main__':
    sys.exit(main())
