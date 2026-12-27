#!/usr/bin/env python3
"""The light shafts' veil over the air reaches every edge of each eye's picture.

The game draws it on slices of air as wide as a view with its axis in the middle. An eye's field is off-centre, so the
veil stopped short: a band of bluer sky with a straight edge along the left 12% of Stereo's left eye (2026-12-26). In
Multiview, whose field is both eyes' together, none was seen; it is run to keep it so.

The slices' pass is turned off and on (`skipfs`) in one run, several times, looking at the sky, and what it changes is
searched for a straight edge across the picture. How much veil there is changes from run to run with the clouds, so it is
not compared between one side and the other (that failed once with nothing wrong). SAVAGEWIND_VR_SLICE_FIX=0 must fail.

  python3 tools/vr/test_vr_air_slices.py --exe build/native-vr/savagewind --save <save> --out <dir> [--env A=B]
"""
import argparse
import glob
import os
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

VEIL = '0f2db3c5362debb1'   # (the slices lit by the shadow map: without them the rest add nothing)
ROUNDS = 4


def shot(s, out, name):
    s.push(['shot ' + name], settle=0.05)
    ims = []
    for v in (0, 1):
        f = '%s/cap/%s_layer0_view%d.ppm' % (out, name, v)
        end, size = time.time() + 6, -1
        while time.time() < end:
            now = os.path.getsize(f) if os.path.exists(f) else 0
            if now and now == size:
                break
            size = now
            time.sleep(0.06)
        ims.append(np.asarray(Image.open(f).convert('RGB')).astype(np.float32))
    return ims


def straight_edge(d):
    """The largest step across a whole column in the outer quarters of a picture: (step, column, part of the rows)."""
    w = d.shape[1]
    best = (0.0, 0, 0.0)
    for lo, hi in ((8, w // 4), (w * 3 // 4, w - 8)):
        c = np.arange(lo, hi)
        s = d[:, c + 4] - d[:, c - 4]
        m = np.median(s, 0)
        agree = (np.sign(s) == np.sign(m)).mean(0) * (m != 0)
        q = np.abs(m) * (agree > .75)
        k = int(q.argmax())
        best = max(best, (float(q[k]), int(c[k]), float(agree[k])))
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--exe', required=True)
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--modes', default='stereo,multiview')
    ap.add_argument('--pitch', type=float, default=50)
    ap.add_argument('--env', action='append', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    ok = True
    for mode in a.modes.split(','):
        out = os.path.join(os.path.abspath(a.out), mode)
        for f in glob.glob(out + '/cap/*'):
            os.unlink(f)
        env = {'SAVAGEWIND_VR_RENDER': mode, 'SAVAGEWIND_TEST_WEATHER': '0', 'SAVAGEWIND_TEST_TIME': '14',
               'SAVAGEWIND_VR_ROOMSCALE': '0'}
        env.update(e.split('=', 1) for e in a.env)
        s = handsim.Sim(a.save, out, env)
        diff = [[], []]
        try:
            s.run('pose down')
            s.run('head 0 1.7 0 37 %g 0' % a.pitch)   # (the sky: grass and trees move more than the veil shows)
            time.sleep(4)
            for r in range(ROUNDS):
                s.game.cmd('skipfs', 'off')
                time.sleep(0.4)
                on = shot(s, out, 'on%d' % r)
                s.game.cmd('skipfs', VEIL)
                time.sleep(0.4)
                off = shot(s, out, 'off%d' % r)
                for v in (0, 1):
                    diff[v].append(on[v] - off[v])
        finally:
            s.stop()
        for v, eye in enumerate(('left', 'right')):
            # (red: what the veil adds most to; the middle one of the rounds, for grass and clouds that move)
            d = np.median(np.stack([x[:, :, 0] for x in diff[v]]), 0)
            h, w = d.shape
            Image.fromarray(np.clip(128 + d * 4, 0, 255).astype(np.uint8)).save('%s/veil_%s.png' % (out, eye))
            top = d[:int(h * .85)]   # (the last rows are grass, which moves)
            shown = float(np.percentile(top, 90))
            if shown < 4:
                print('  FAIL %s, %s eye: no veil to look at (%.1f)' % (mode, eye, shown))
                ok = False
                continue
            for name, m in (('side', top), ('top or bottom', top.T)):
                step, at, agree = straight_edge(m)
                good = step < 2
                ok &= good
                print('  %s %s, %s eye, %s: %s' % (
                    'ok  ' if good else 'FAIL', mode, eye, name, 'no straight edge in the veil (it adds up to %.0f)' % shown
                    if good else 'the veil steps by %.1f along a straight line at %d of %d (%.0f%% of it)' % (
                        step, at, m.shape[1], agree * 100)))
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
