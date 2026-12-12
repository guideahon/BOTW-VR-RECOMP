#!/usr/bin/env python3
"""Foveated rendering (O07, Options > VR > Foveated rendering; SAVAGEWIND_VR_FOVEATED=low|medium|high), against fake_xr:
the eyes' full-size scene passes get a shading rate map (VK_KHR_fragment_shading_rate: 1x1 around the eye's axis,
2x2 and 4x4 further out). For each mode: one run at High and one with it off, a capture each, looking ahead. Checks:
  - the log says it is on and the map was made (its share of 1x1 / 2x2 / 4x4); `vr` foveated_passes counts passes
  - the picture's edge shaded in 4x4 blocks: there the horizontal gradient sits at the 4-pixel block boundaries (High)
    and not with it off; the middle the same with it on and off (no blocks)
Skips (passes, saying so) on a driver without the attachment rate.

  python tools/vr/test_vr_foveated.py --save <scratch save> [--modes multiview stereo] [--out build/vr/foveated] [--exe ...]
"""
import argparse
import os
import re
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
from vr_shots import Shots, read_ppm  # noqa: E402

HEAD = 'head 0 1.7 0 0 -5 0'


def run(a, mode, level):
    out = os.path.abspath('%s_%s_%s' % (a.out, mode, level))
    sh = Shots(out)
    env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_RENDER=mode, SAVAGEWIND_VR_ROOMSCALE='0',
               SAVAGEWIND_VR_FOVEATED=level)
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    try:
        time.sleep(4)
        sh.shot('p', HEAD)
        passes = T.vr_state(game).get('foveated_passes', 0)
    finally:
        perf_routes.stop_game(game, proc, log)
    f = [x for x in sorted(os.listdir(sh.cap)) if x.startswith('p_layer') and x.endswith('_view0.ppm')][0]
    w, h, px = read_ppm(os.path.join(sh.cap, f))
    img = np.frombuffer(px[:w * h * 3], np.uint8).reshape(h, w, 3).astype(np.float64)
    return img, passes, open(os.path.join(out, 'game.log'), errors='replace').read()


def blocks(img, region):
    """horizontal gradient at 4-pixel block boundaries against inside the blocks (high: 4x4 shading)"""
    y0, y1, x0, x1 = region
    c = img[y0:y1, x0:x1].mean(axis=2)
    gx = np.abs(np.diff(c, axis=1))
    cols = np.arange(gx.shape[1]) % 4
    at, inside = gx[:, cols == 3].mean(), gx[:, cols != 3].mean()
    return at / max(inside, 1e-3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--modes', nargs='+', default=['multiview', 'stereo'])
    ap.add_argument('--out', default='build/vr/foveated')
    ap.add_argument('--exe', default=T.EXE)
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    for mode in a.modes:
        on, passes, log = run(a, mode, 'high')
        if 'foveated rendering asked for, but' in log or 'not available' in log:
            print('%s: the driver has no attachment shading rate: skipped' % mode)
            continue
        off, _, _ = run(a, mode, '0')
        m = re.search(r'\[vr\] foveated rendering: a .*?(\d+)% 1x1, (\d+)% 2x2, (\d+)% 4x4', log)
        print('%s: %s; %d passes with the map' % (mode, m.group(0) if m else 'no map', passes))
        check('[vk] foveated rendering (level 3): on' in log and m, '%s: on, the map made' % mode)
        check(passes > 100, '%s: the scene passes drawn with it (%d)' % (mode, passes))
        h, w = on.shape[:2]
        edge = (h * 2 // 5, h * 3 // 5, 0, w // 8)
        mid = (h * 2 // 5, h * 3 // 5, w * 2 // 5, w * 3 // 5)
        e_on, e_off, m_on, m_off = blocks(on, edge), blocks(off, edge), blocks(on, mid), blocks(off, mid)
        print('  block boundary gradient ratio: edge %.2f (off %.2f), middle %.2f (off %.2f)' % (e_on, e_off, m_on, m_off))
        check(e_on > 3 and e_off < 1.5, '%s: the edge shaded in 4x4 blocks with it on, not off' % mode)
        check(m_on < 1.5 and m_off < 1.5, '%s: the middle at full rate either way' % mode)
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
