#!/usr/bin/env python3
"""A fire lights the ground about it, whichever way the head is tilted, against fake_xr with the hand simulator: at night
by the pot of Dueling Peaks Stable the head is held upright and upside down, and the two pictures of the left eye, the
second turned back, are compared about the pot. The game's lighting passes make each pixel's place from its depth and the
centre of the view, which the runtime moves for an eye's off-centre frustum; not told of it they took every point 0.4 m
off at 3 m, up the picture: the ground was dark with the head upright, and the inside of the pot was lit upside down
(2026-12-26). Passes when both pictures have the same light on the ground and in the pot, and the ground is lit.

  python tools/vr/test_vr_fire_light.py --save <scratch save> [--exe ...] [--mode multiview|stereo] [--env K=V]
SAVAGEWIND_VR_LIGHT_OFFSET=0 (as before) must fail.
"""
import argparse
import glob
import math
import os
import re
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

PLACE, POT = 'Dueling Peaks Stable', 'CookSet_A'


def upright(path, fov, roll, n=700):
    """the picture on a grid of tangents (0.8 each way) about the head's axis, turned back by its roll"""
    im = np.asarray(Image.open(path).convert('RGB')).astype(float)
    h, w = im.shape[:2]
    left, right, up, down = (math.tan(a) for a in fov)
    g = np.linspace(-0.8, 0.8, n)
    x, y = np.meshgrid(g, -g)
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    x, y = c * x + s * y, -s * x + c * y
    u, v = ((x - left) / (right - left) * w).astype(int), ((up - y) / (up - down) * h).astype(int)
    ok = (u >= 0) & (u < w) & (v >= 0) & (v < h)
    out = np.zeros((n, n, 3))
    out[ok] = im[v[ok], u[ok]]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/fire_light')
    ap.add_argument('--mode', choices=('multiview', 'stereo'), default='multiview')
    ap.add_argument('--env', action='append', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    for f in glob.glob(os.path.join(out, 'cap', 'roll*')):
        os.unlink(f)
    env = {'SAVAGEWIND_VR_RENDER': a.mode, 'SAVAGEWIND_VR_LOG_MODELS': POT, 'SAVAGEWIND_VR_ROOMSCALE': '0',
           'SAVAGEWIND_TEST_TIME': '1', 'SAVAGEWIND_TEST_WEATHER': '0'}
    env.update(kv.split('=', 1) for kv in a.env)
    sim = handsim.Sim(a.save, out, env)
    g, r = sim.game, sim.run
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def pot():
        m = re.findall(r'\[vr-model\] \d+ %s \S+ (\S+) (\S+) (\S+)' % POT,
                       open(os.path.join(out, 'game.log'), errors='replace').read())
        return tuple(map(float, m[-1])) if m else None

    def pos():
        p = g.cmd('pos', ok=False)
        return p['x'], p['z']

    def to(x, y, z, wait):
        g.cmd('teleport', '%.2f' % x, '%.2f' % y, '%.2f' % z, ok=False, timeout=60)
        time.sleep(wait)

    try:
        g.cmd('goto', PLACE, ok=False, timeout=60)
        for _ in range(40):
            if pot():
                break
            time.sleep(1)
        p = pot()
        if not p:
            raise RuntimeError('%s was not drawn at %s' % (POT, PLACE))
        time.sleep(4)
        r('pose ahead_low')
        to(p[0] - 9, p[1] + 1, p[2], 3)   # (which way the view looks: where the stick walks)
        p0 = pos()
        r('stick left 0 1')
        time.sleep(1.2)
        r('stick left 0 0')
        p1 = pos()
        d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if d < 1:
            raise RuntimeError('the thumbstick did not walk Link (%.2f m)' % d)
        to(p[0] - 3 * (p1[0] - p0[0]) / d, p[1] + 0.5, p[2] - 3 * (p1[1] - p0[1]) / d, 3)
        for roll in (0, 180):
            r('head 0 1.7 0 0 -15 %d' % roll)
            time.sleep(0.8)
            for k in range(4):   # (the flames move: an average)
                r('xshot roll%d_%d' % (roll, k))
                time.sleep(0.2)
    finally:
        sim.stop()
    text = open(os.path.join(out, 'fake_xr.log'), errors='replace').read()
    fov = [float(x) for x in re.findall(r'layer0_view0 fov (\S+) (\S+) (\S+) (\S+)', text)[-1]]
    pics = {roll: np.mean([upright(f, fov, roll) for f in glob.glob(os.path.join(out, 'cap', 'roll%d_*_layer0_view0.ppm' % roll))], 0)
            for roll in (0, 180)}
    for roll, im in pics.items():
        Image.fromarray(im[250:560, 150:560].clip(0, 255).astype('uint8')).save(os.path.join(out, 'upright_%d.png' % roll))

    def orange(roll, y0, y1, x0, x1):   # how much more red than blue: the fire's light, which moonlight has none of
        c = pics[roll][y0:y1, x0:x1]
        return float((c[..., 0] - c[..., 2]).mean())
    ground = [orange(roll, 480, 530, 230, 480) for roll in (0, 180)]   # below the pot, before its feet
    inside = [orange(roll, 345, 380, 300, 420) for roll in (0, 180)]
    print('orange light on the ground %.1f upright, %.1f upside down; in the pot %.1f, %.1f' % (*ground, *inside))
    check(ground[0] > 90, 'the fire lights the ground about it')
    check(abs(ground[0] - ground[1]) < 12, '... the same with the head upside down')
    check(abs(inside[0] - inside[1]) < 12, 'the inside of the pot over it the same too')
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
