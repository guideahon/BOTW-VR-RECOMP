#!/usr/bin/env python3
"""The world stays where it is as the head turns, against fake_xr: inside the four Divine Beasts (BetterVR 1.0.3 mended
the world moving with the head there) and on the Great Plateau. The left eye's picture with the head turned (yaw, pitch,
roll) is turned back by the head's own turn, and compared piece by piece with the one looking ahead: each piece's shift is
how far the world went with the head. Passes when the middle shift is under 0.4 degrees at every place and turn.

  python tools/vr/test_vr_world_still.py --save <scratch save> [--place medoh ruta rudania naboris plateau]
      [--mode multiview|stereo] [--exe ...] [--lie <degrees>]
--lie <degrees>: the pictures turned back by that much less yaw than the head's (a check of the test: it must fail).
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

N, HALF = 640, 0.7           # the grid the pictures are laid on: tangents -0.7..0.7 ahead
PX = math.degrees(2 * HALF / N)   # degrees a pixel, in the middle
TURNS = ((0, 0, 0), (15, 0, 0), (-15, 0, 0), (0, 12, 0), (0, 0, 30), (0, 0, 0))   # yaw, pitch, roll


def rot(yaw, pitch, roll):
    """fake_xr's euler_pose as a matrix: yaw(+Y) * pitch(+X) * roll(+Z)"""
    y, p, r = (math.radians(a) for a in (yaw, pitch, roll))
    ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    return ry @ rx @ rz


def ahead(path, fov, turn):
    """the picture laid on the grid that looks ahead (grey), and where it has any; turn: yaw, pitch, roll, or a matrix"""
    im = np.asarray(Image.open(path).convert('L')).astype(float)
    h, w = im.shape
    left, right, up, down = (math.tan(a) for a in fov)
    g = (np.arange(N) + 0.5) / N * 2 * HALF - HALF
    x, y = np.meshgrid(g, -g)
    d = np.stack([x, y, -np.ones_like(x)], -1) @ (turn if isinstance(turn, np.ndarray) else rot(*turn))    # (world to head: the matrix's inverse, on the right)
    tx, ty = d[..., 0] / -d[..., 2], d[..., 1] / -d[..., 2]
    u, v = (tx - left) / (right - left) * w - 0.5, (up - ty) / (up - down) * h - 0.5
    ok = (d[..., 2] < 0) & (u >= 0) & (u < w - 1) & (v >= 0) & (v < h - 1)
    u, v = np.where(ok, u, 0), np.where(ok, v, 0)
    iu, iv = u.astype(int), v.astype(int)
    fu, fv = u - iu, v - iv
    out = ((im[iv, iu] * (1 - fu) + im[iv, iu + 1] * fu) * (1 - fv) + (im[iv + 1, iu] * (1 - fu) + im[iv + 1, iu + 1] * fu) * fv)
    return np.where(ok, out, 0), ok


def shifts(a, oka, b, okb, size=80, reach=28):
    """each piece of a looked for in b: (dx, dy) of the ones found well"""
    got = []
    for y in range(reach, N - size - reach, size // 2):
        for x in range(reach, N - size - reach, size // 2):
            pa = a[y:y + size, x:x + size]
            if not oka[y:y + size, x:x + size].all() or pa.std() < 6:
                continue
            zone = b[y - reach:y + size + reach, x - reach:x + size + reach]
            if not okb[y - reach:y + size + reach, x - reach:x + size + reach].all():
                continue
            pz = pa - pa.mean()
            n = zone.shape[0]
            f = np.fft.irfft2(np.fft.rfft2(zone) * np.conj(np.fft.rfft2(pz, (n, n))), (n, n))[:2 * reach + 1, :2 * reach + 1]
            c = np.pad(np.cumsum(np.cumsum(zone, 0), 1), ((1, 0), (1, 0)))
            c2 = np.pad(np.cumsum(np.cumsum(zone ** 2, 0), 1), ((1, 0), (1, 0)))

            def box(q):
                return (q[size:, size:] - q[:-size, size:] - q[size:, :-size] + q[:-size, :-size])[:2 * reach + 1, :2 * reach + 1]
            var = np.maximum(box(c2) - box(c) ** 2 / size ** 2, 1)
            r = f / np.sqrt(var * (pz ** 2).sum())
            k = np.unravel_index(r.argmax(), r.shape)
            if r[k] > 0.75:
                got.append((k[1] - reach, k[0] - reach))
    return np.array(got, float).reshape(-1, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/world_still')
    ap.add_argument('--mode', choices=('multiview', 'stereo'), default='multiview')
    ap.add_argument('--place', nargs='+', default=['medoh', 'ruta', 'rudania', 'naboris', 'plateau'])
    ap.add_argument('--lie', type=float, default=0)
    ap.add_argument('--env', action='append', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    bad = 0
    for place in a.place:
        out = os.path.abspath(os.path.join(a.out, place))
        for f in glob.glob(os.path.join(out, 'cap', 'turn*')):
            os.unlink(f)
        env = {'SAVAGEWIND_TEST_WARP': place, 'SAVAGEWIND_VR_RENDER': a.mode, 'SAVAGEWIND_VR_ROOMSCALE': '0',
               'SAVAGEWIND_TEST_WEATHER': '0'}
        if place == 'plateau':
            env['SAVAGEWIND_VR_TRACE_LINK'] = '1'
        env.update(e.split('=', 1) for e in a.env)
        sim = handsim.Sim(a.save, out, env)
        try:
            sim.run('pose down')
            time.sleep(3)
            for i, t in enumerate(TURNS):
                sim.run('head 0 1.7 0 %g %g %g' % t)
                time.sleep(0.7)
                sim.run('xshot turn%d' % i)
        finally:
            sim.stop()
        text = open(os.path.join(out, 'fake_xr.log'), errors='replace').read()
        fov = [float(x) for x in re.findall(r'layer0_view0 fov (\S+) (\S+) (\S+) (\S+)', text)[-1]]
        if place != 'plateau':   # (the land outside: its camera, taken for Link's, turned the view after a hitch)
            ok = 'has its own camera: left as the game makes it' in open(os.path.join(out, 'game.log'), errors='replace').read()
            bad += not ok
            print('  %s %s: the camera of the land outside left alone' % ('ok  ' if ok else 'FAIL', place))
        if place == 'plateau':   # (what hangs from Link goes with his body, turned to the view: these two did not)
            log = open(os.path.join(out, 'game.log'), errors='replace').read()
            for name in ('Weapon_Quiver', 'Item_Conductor'):
                n = re.findall(r'turn-other %s\S* .* (turned|LEFT) \(' % name, log)
                ok = len(n) > 100 and n.count('LEFT') < len(n) * 0.02
                bad += not ok
                print('  %s %s turned with his body: %d of %d times' % ('ok  ' if ok else 'FAIL', name, n.count('turned'), len(n)))
        pics = []
        for i, t in enumerate(TURNS):
            lie = a.lie if t[0] > 0 else 0
            pics.append(ahead(os.path.join(out, 'cap', 'turn%d_layer0_view0.ppm' % i), fov, (t[0] - lie, t[1], t[2])))
        for i in range(1, len(TURNS)):
            s = shifts(*pics[0], *pics[i])
            if len(s) < 6:
                print('  FAIL %s, head turned %s: only %d pieces to compare' % (place, TURNS[i], len(s)))
                bad += 1
                continue
            m = np.median(s, 0) * PX
            far = float(np.hypot(*m))
            near = np.percentile(np.hypot(s[:, 0], s[:, 1]), 90) * PX
            # (the nearest ground is among the pieces that move most: it went up to 1.0 with the eye going round 22 cm
            # as the head turned, 2026-12-26, and 0.0-0.5 since, the grass in the wind)
            ok = far < 0.4 and (near < 0.6 or place in ('medoh', 'rudania'))   # (lava, a beast that flies)
            bad += not ok
            print('  %s %s, head turned %s: the world went %.2f degrees (%.2f %.2f; %d pieces, 9 of 10 within %.2f)' % (
                'ok  ' if ok else 'FAIL', place, TURNS[i], far, m[0], m[1], len(s),
                near), flush=True)
    print('PASS' if not bad else 'FAIL')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
