#!/usr/bin/env python3
"""The eyes' depth to the compositor (V15, docs/vr/FEATURES.md; SAVAGEWIND_VR_DEPTH=1), against fake_xr with a real
IPD: the runtime gets a depth image with each eye's projection view (XR_KHR_composition_layer_depth), for its
reprojection. fake_xr saves each eye's depth (<tag>_layer0_view<e>_depth.pgm, 16-bit) at a `shot`. Checks, per mode:
  - the mode asked for is the one drawing (multiview with depth fell back to Stereo until 2026-12-12)
  - both eyes' depth captured, most of it inside the far plane (the world, not an empty image)
  - each eye its own depth: the right eye's is not the left one's (multiview keeps the eyes as the depth's two layers:
    the right eye given the left eye's layer would make them the same), and it is the left one's moved sideways - the
    best horizontal shift matches it far better than none, as the eyes' pictures do

  python tools/vr/test_vr_depth.py --save <scratch save> [--modes multiview stereo] [--out build/vr/depth] [--exe ...]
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
from vr_shots import Shots  # noqa: E402
from test_vr_eye_match import common  # noqa: E402


def read_pgm16(path):
    data = open(path, 'rb').read()
    parts = data.split(b'\n', 3)
    w, h = map(int, parts[1].split())
    return np.frombuffer(parts[3][:w * h * 2], '>u2').reshape(h, w).astype(np.float64) / 65535.0


def best_shift(a, b, span=60):
    """(the mean difference with no shift, the least over horizontal shifts, that shift) on the middle rows"""
    h = a.shape[0]
    a, b = a[h // 4: 3 * h // 4], b[h // 4: 3 * h // 4]
    res = []
    for s in range(-span, span + 1):
        x, y = (a[:, s:], b[:, :b.shape[1] - s]) if s >= 0 else (a[:, :s], b[:, -s:])
        res.append((np.abs(x - y).mean(), s))
    zero = np.abs(a - b).mean()
    m = min(res)
    return zero, m[0], m[1]


def run(a, mode):
    out = os.path.abspath('%s_%s' % (a.out, mode))
    sh = Shots(out)
    env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_RENDER=mode, SAVAGEWIND_VR_DEPTH='1',
               SAVAGEWIND_VR_ROOMSCALE='0', FAKE_XR_IPD='0.063')
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    try:
        time.sleep(3)
        sh.shot('d', 'head 0 1.7 0 0 -20 0')
    finally:
        perf_routes.stop_game(game, proc, log)
    gl = open(os.path.join(out, 'game.log'), errors='replace').read()
    m = re.search(r'^\[vr\] rendering: (.*)$', gl, re.M)
    fl = T.fake_log(out)
    fov = dict((t, [float(x) for x in f]) for t, *f in re.findall(r'capture (\S+) fov (\S+) (\S+) (\S+) (\S+)', fl))
    pics = {}
    for e in (0, 1):
        f = [x for x in sorted(os.listdir(sh.cap)) if re.fullmatch(r'd_layer\d+_view%d_depth\.pgm' % e, x)]
        tag = f[0][:-len('_depth.pgm')] if f else None
        pics[e] = (read_pgm16(os.path.join(sh.cap, f[0])), fov.get(tag)) if f else None
    return (m.group(1) if m else '?'), pics, 'composition depth attached to both projection views' in gl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--modes', nargs='+', default=['multiview', 'stereo'])
    ap.add_argument('--out', default='build/vr/depth')
    ap.add_argument('--exe', default=T.EXE)
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    for mode in a.modes:
        drawing, pics, attached = run(a, mode)
        print('%s: rendering %s' % (mode, drawing))
        check(drawing.startswith(mode), '%s: the mode drawing is the one asked for, with the depth on' % mode)
        check(attached, '%s: the depth attached to both projection views' % mode)
        check(pics[0] is not None and pics[1] is not None and pics[0][1] and pics[1][1], '%s: both eyes\' depth captured' % mode)
        if not (pics[0] and pics[1] and pics[0][1] and pics[1][1]):
            continue
        L, R = pics[0][0], pics[1][0]
        # (each on the grid of view tangents both fields share - Stereo's eyes have fields of their own)
        def tang(d, f):
            h, w = d.shape
            return d[..., None], tuple(np.tan(x) for x in f), w, h
        cl, cr = common(tang(L, pics[0][1]), tang(R, pics[1][1]))
        cl, cr = cl[..., 0], cr[..., 0]
        inside = lambda d: float(((d > 0) & (d < 1)).mean() * 100)  # noqa: E731
        print('  depth inside the far plane: left %.1f%%, right %.1f%%; mean %.4f / %.4f' % (inside(L), inside(R), L.mean(), R.mean()))
        check(inside(L) > 30 and inside(R) > 30, '%s: the depth holds the world in both eyes' % mode)
        same = float((np.abs(cl - cr) < 1e-6).mean() * 100)
        z, m, s = best_shift(cl, cr)
        print('  right against left: %.1f%% the same; no shift %.5f, best shift %d grid steps %.5f' % (same, z, s, m))
        check(same < 90, '%s: the right eye\'s depth is not the left one\'s' % mode)
        check(s != 0 and m < 0.85 * z,   # (Stereo's eyes are two game frames: things moved between them)
              '%s: the right eye\'s depth is the left one\'s seen from the right eye (shifted %d grid steps)' % (mode, s))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
