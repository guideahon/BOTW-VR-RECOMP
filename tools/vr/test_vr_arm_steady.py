#!/usr/bin/env python3
"""Link's arms in every frame (docs/VR.md), against fake_xr: the head looks down at him, the head and the controllers
still, and every frame of some runs is captured. A frame that differs from the one before and the one after it, while
those two are alike, is something shown for a frame alone. An arm was, one frame in a hundred: it hung by his side, off
its controller (2026-12-26; his armor calculated on one of the game's threads while his arm was solved on another).
Passes with none in --frames frames.

  python tools/vr/test_vr_arm_steady.py --save <save> [--exe ...] [--render multiview] [--env SAVAGEWIND_VR_SKEL_LOCK=0]
"""
import argparse
import glob
import os
import re
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

RUN = 60   # frames captured in a row


def small(path):
    return np.asarray(Image.open(path).resize((172, 180))).astype(int)


def differ(a, b):
    """% of the picture that differs clearly"""
    return float((abs(a - b).max(2) > 45).mean() * 100)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/arm_steady')
    ap.add_argument('--render', default='multiview')
    ap.add_argument('--frames', type=int, default=1200)
    ap.add_argument('--env', nargs='*', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    env = {'SAVAGEWIND_VR_RENDER': a.render, 'SAVAGEWIND_VR_ROOMSCALE': '0'}
    env.update(e.split('=', 1) for e in a.env)
    sim = handsim.Sim(a.save, out, env)
    total, alone, r = 0, [], 0
    try:
        sim.game.cmd('goto', 'Kakariko', ok=False, timeout=90)
        time.sleep(9)
        sim.game.cmd('time', 'set', '12', ok=False)
        sim.game.cmd('weather', 'clear', ok=False)
        time.sleep(3)
        sim.run('hand left -0.20 1.30 -0.30 0 0 0')
        sim.run('hand right 0.20 1.30 -0.30 0 0 0')
        sim.run('head 0 1.7 0 0 -60 0')
        time.sleep(1.5)
        t0 = time.time()
        while total < a.frames and time.time() - t0 < 240:
            sim.push(['shot q%d %d' % (r, RUN)], settle=0)
            t = time.time()
            while time.time() - t < 40 and not glob.glob('%s/cap/q%d_%d_*view1.ppm' % (out, r, RUN - 1)):
                time.sleep(0.1)
            time.sleep(0.3)   # (the last one written whole)
            files = sorted(glob.glob('%s/cap/q%d_*_view0.ppm' % (out, r)),
                           key=lambda p: int(re.search(r'q\d+_(\d+)_', p).group(1)))
            ims = [small(p) for p in files]
            for i in range(1, len(ims) - 1):
                total += 1
                d, e = min(differ(ims[i], ims[i - 1]), differ(ims[i], ims[i + 1])), differ(ims[i - 1], ims[i + 1])
                if d > 1 and d > 2 * e + 0.5:
                    alone.append((os.path.basename(files[i]), d))
                    print('  %s alone: %.1f%% of the picture (the frames about it: %.1f%%)' % (alone[-1] + (e,)), flush=True)
                    if len(alone) <= 3:
                        sheet = Image.new('RGB', (1290, 450))
                        for c in range(3):
                            sheet.paste(Image.open(files[i - 1 + c]).resize((425, 445)), (c * 430, 0))
                        sheet.save('%s/alone%d.png' % (out, len(alone)))
            for p in glob.glob('%s/cap/q%d_*' % (out, r)):   # (some GB otherwise)
                os.remove(p)
            r += 1
    finally:
        sim.stop()
    print('%d frames, %d shown for a frame alone' % (total, len(alone)))
    ok = total >= a.frames and not alone
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
