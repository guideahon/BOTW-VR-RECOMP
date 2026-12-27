#!/usr/bin/env python3
"""Each eye's own off-centre frustum (docs/VR.md), against fake_xr in stereo (its eyes are off-centre, as a Quest's:
54 deg out, 40 deg in, 44 up, 51 down): the left eye's picture with the symmetric frustum (SAVAGEWIND_VR_ASYMMETRIC=0)
and with the eye's own, the head still. Each picture is mapped to view angles with the field it was submitted with
(fake_xr's `capture ... fov` lines) and the two compared there: they must line up (the scene where the headset is told
it is), at most 4 samples (0.01 of a tangent each) apart, and the asymmetric one must cover a smaller angle (the same
pixels on less: sharper). A run with the offset's sign flipped (SAVAGEWIND_VR_OFFSET_SIGN=-1) must line up elsewhere.

  python tools/vr/test_vr_frustum.py --save <scratch save> [--out build/vr/frustum]
"""
import argparse
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import numpy as np  # noqa: E402
import perf_routes  # noqa: E402

STEP = 0.01
GX = [-0.75 + STEP * i for i in range(int(1.35 / STEP))]    # (tangents both pictures cover)
GY = [0.75 - STEP * j for j in range(int(1.5 / STEP))]


def read_ppm(path):
    b = open(path, 'rb').read()
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+\d+\s', b)
    return int(m.group(1)), int(m.group(2)), b[m.end():]


def to_angles(path, fov):
    """the picture's grey levels on the common grid of tangents"""
    w, h, px = read_ppm(path)
    tl, tr, tu, td = (math.tan(a) for a in fov)
    grid = []
    for ty in GY:
        v = int((tu - ty) / (tu - td) * h)
        row = []
        for tx in GX:
            u = int((tx - tl) / (tr - tl) * w)
            if 0 <= u < w and 0 <= v < h:
                i = (v * w + u) * 3
                row.append((px[i] + px[i + 1] + px[i + 2]) / 3)
            else:
                row.append(None)
        grid.append(row)
    return grid


def box(a, k):
    p = np.pad(a, k, mode='edge')
    c = np.cumsum(np.cumsum(np.pad(p, ((1, 0), (1, 0))), 0), 1)
    n = 2 * k + 1
    return (c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]) / n / n


def shape(g):
    """the picture with each place's own light taken out (less its surroundings' mean, over their spread): a cloud over
    the place in one of the runs made it darker, and any shift then matched as badly (2026-12-26)"""
    a = box(np.nan_to_num(np.array([[np.nan if v is None else v for v in r] for r in g], float), nan=128.0), 1)
    mean = box(a, 8)
    return (a - mean) / np.sqrt(np.maximum(box(a * a, 8) - mean * mean, 1))


def best_shift(a, b, r=30, j0=30, j1=85):
    """1 less the correlation at the (dx, dy) in grid samples that best lines b up with a, over the trees and the cliff
    about the horizon"""
    a, b = shape(a), shape(b)
    w, best = a.shape[1], None
    x = a[j0:j1, r:w - r].ravel()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            y = b[j0 + dy:j1 + dy, r + dx:w - r + dx].ravel()
            e = 1 - np.corrcoef(x, y)[0, 1]
            if best is None or e < best[0]:
                best = (e, dx, dy)
    return best


def run(save, out, env_extra):
    # Compare projection geometry without TAA's per-frame sample or temporal history. TAA has its own stereo test
    # (test_vr_taa.py); this test checks only that the asymmetric FOV lands at the right view angles.
    env = {'FAKE_XR_CAPTURE_EVERY': '450', 'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_ROOMSCALE': '0',
           'SAVAGEWIND_VR_TAA': '0', 'SAVAGEWIND_JITTER': '0', 'SAVAGEWIND_TEST_TIME': '12', 'SAVAGEWIND_TEST_WEATHER': '0',
           'SAVAGEWIND_VR_RENDER': 'stereo'}   # (Multiview's eyes take the field of both together)
    env.update(env_extra)
    game, proc, log = re_run.boot(save, out, env, ['0 head 0 1.7 0 0 0 0'])
    try:
        time.sleep(12)
    finally:
        perf_routes.stop_game(game, proc, log)
    text = open(os.path.join(out, 'fake_xr.log'), errors='replace').read()
    fovs = re.findall(r'capture (frame\d+_layer0_view0) fov (\S+) (\S+) (\S+) (\S+)', text)
    tag, *f = fovs[-1]
    return to_angles(os.path.join(out, 'cap', tag + '.ppm'), [float(x) for x in f]), [float(x) for x in f]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', default='build/vr/frustum')
    a = ap.parse_args()
    sym, fs = run(a.save, a.out + '_sym', {'SAVAGEWIND_VR_ASYMMETRIC': '0'})
    asy, fa = run(a.save, a.out + '_asym', {})
    bad, fb = run(a.save, a.out + '_flipped', {'SAVAGEWIND_VR_OFFSET_SIGN': '-1'})
    deg = lambda f: ' '.join('{:.1f}'.format(math.degrees(x)) for x in f)  # noqa: E731
    area = lambda f: (math.tan(f[1]) - math.tan(f[0])) * (math.tan(f[2]) - math.tan(f[3]))  # noqa: E731
    print('left eye submitted with: symmetric {} | own {} (deg L R U D); angular area {:.2f} -> {:.2f} ({:+.0%})'.format(
        deg(fs), deg(fa), area(fs), area(fa), area(fa) / area(fs) - 1))
    # (a cloud's shadow over the place in one run alone, clear weather too: another light on every tree, 0.58 where the same
    # light is ~0.2, and the flipped one then matches anywhere, 2026-12-27. Another symmetric one, then another of each)
    for again in range(3):
        e1, dx1, dy1 = best_shift(sym, asy)
        if e1 < 0.4 or again == 2:
            break
        print('the two pictures are in another light (difference {:.3f}): again'.format(e1), flush=True)
        sym, fs = run(a.save, a.out + '_sym', {'SAVAGEWIND_VR_ASYMMETRIC': '0'})
        if again:
            asy, fa = run(a.save, a.out + '_asym', {})
            bad, fb = run(a.save, a.out + '_flipped', {'SAVAGEWIND_VR_OFFSET_SIGN': '-1'})
    e2, dx2, dy2 = best_shift(sym, bad)
    print('own frustum vs symmetric: best match at ({}, {}) samples, difference {:.3f}'.format(dx1, dy1, e1))
    print('offset sign flipped     : best match at ({}, {}) samples, difference {:.3f}'.format(dx2, dy2, e2))
    # Each run is a game of its own (another moment, another gust): within 4 samples (0.01 of a tangent each) it lines up.
    # The flipped offset moves this eye 2 x 0.27 of a tangent sideways, past the search, and up or down 27 samples
    ok = abs(dx1) <= 4 and abs(dy1) <= 4 and area(fa) < area(fs) * 0.9 and (abs(dx2) > 10 or abs(dy2) > 10)
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
