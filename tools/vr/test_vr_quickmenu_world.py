#!/usr/bin/env python3
"""A quick menu (weapons, by the right shoulder) over the world in 3D (BetterVR 1.0.3 has it so; ours keeps the eyes'
last pictures, as the game draws no scene while the menu is up), against fake_xr with the hand simulator. Checks:
  - with the menu up the headset still gets the eyes' projection, each eye its own picture, the one of play (not the
    window's, between bars: a frame of play translated as the menu came up went there, 2026-12-26);
  - the menu's layer is the menu alone: most of it clear (its background was a blurred copy of the window);
  - the head turned and moved: the same pictures, given with the place they were drawn from (the world stays put), the
    menu where it opened;
  - picking with the stick changes the menu's layer; closed, play goes on in the eyes.

  python tools/vr/test_vr_quickmenu_world.py --save <scratch save> [--mode multiview|stereo] [--exe ...] [--out ...]
                                             [--env SAVAGEWIND_VR_QUICK_3D=0]   (the negative control: must fail)
"""
import argparse
import os
import re
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402
from vr_shots import read_ppm  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/quickmenu_world')
    ap.add_argument('--mode', choices=('multiview', 'stereo'), default='multiview')
    ap.add_argument('--env', nargs='*', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    env = {'SAVAGEWIND_VR_RENDER': a.mode, 'SAVAGEWIND_VR_ROOMSCALE': '0', 'FAKE_XR_LOG_VIEWS': '1', 'FAKE_XR_LOG_QUADS': '1'}
    env.update(e.split('=', 1) for e in a.env)
    sim = handsim.Sim(a.save, a.out, env)
    r, ok, cap = sim.run, True, os.path.join(sim.out, 'cap')

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def vr():
        return sim.game.cmd('vr', ok=False, timeout=60)

    def pic(name):
        p = os.path.join(cap, name + '.ppm')
        if not os.path.exists(p):
            return None
        w, h, px = read_ppm(p)
        return np.frombuffer(px[:w * h * 3], np.uint8).reshape(h, w, 3).astype(np.int16)

    def eyes(tag):
        r('xshot ' + tag)
        return [pic('%s_layer0_view%d' % (tag, e)) for e in (0, 1)]

    def menu(tag):   # (the menu's quad: the largest one) -> how much of it is clear, its picture
        best = None
        for f in os.listdir(cap):
            if re.match(r'%s_layer\d+_quad\.ppm$' % tag, f):
                p = pic(f[:-4])
                if p is not None and (best is None or p.size > best[1].size):
                    best = f[:-4], p
        if not best or not os.path.exists(os.path.join(cap, best[0] + '_alpha.pgm')):   # (an opaque one has none)
            return 0, best and best[1]
        d = open(os.path.join(cap, best[0] + '_alpha.pgm'), 'rb').read()
        h, w = best[1].shape[:2]
        return float((np.frombuffer(d[-w * h:], np.uint8) < 8).mean()), best[1]

    def last(pat):   # (the last such line of fake_xr's log)
        with open(os.path.join(sim.out, 'fake_xr.log'), 'rb') as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 40000))
            m = re.findall(pat, f.read().decode(errors='replace'))
        return [float(v) for v in m[-1]] if m else None

    VIEW, QUAD = r'view 0 frame \d+ from head (\S+) (\S+) (\S+)', r'space local at (\S+) (\S+) (\S+)'
    diff = lambda p, q: 999.0 if p is None or q is None or p.shape != q.shape else float(np.abs(p - q).mean())
    try:
        r('pose ahead')
        time.sleep(1)
        play = eyes('play')
        r('move right 0.15 1.65 0.12 0 0 0 0.4')
        r('grip right 1')
        time.sleep(1.5)
        check(vr().get('quick_menu') is True, 'the grip over the shoulder opens the weapons\' menu')
        up = eyes('menu')
        clear, first = menu('menu')
        check(up[0] is not None and up[1] is not None and up[0].shape == play[0].shape, 'the eyes still have the world')
        if up[0] is None or up[1] is None:
            raise SystemExit(1)
        band = up[0].shape[0] // 8   # (its upper and lower eighth: black bars around the window's picture)
        check(up[0][:band].mean() > 20 and up[0][-band:].mean() > 20, '... the scene, not the window between bars')
        # (what is far off, above the ground: the wind moves the grass, the hand has gone from the picture)
        half = up[0].shape[0] // 2
        check(diff(play[0][:half], up[0][:half]) < 25, '... as play had it (%.1f levels off)' % diff(play[0][:half], up[0][:half]))
        check(diff(up[0], up[1]) > 1, '... each eye its own (%.1f levels apart)' % diff(*up))
        check(clear > 0.8, 'the menu alone on its layer (%.0f%% of it clear)' % (100 * clear))
        v0, q0 = last(VIEW), last(QUAD)
        r('head 0.2 1.7 0 25 0 0')
        time.sleep(0.6)
        turned = eyes('turned')
        v1, q1 = last(VIEW), last(QUAD)
        check(diff(up[0], turned[0]) < 0.5 and diff(up[1], turned[1]) < 0.5, 'the head turned: the same pictures')
        moved = max(abs(x - y) for x, y in zip(v0, v1)) if v0 and v1 else 0
        check(moved > 0.1, '... given where they were drawn from (%.2f m from the head now)' % moved)
        off = max(abs(x - y) for x, y in zip(q0, q1)) if q0 and q1 else 9
        check(off < 0.01, '... and the menu where it opened (%.3f m off)' % off)
        r('stick right 1 0')
        time.sleep(0.5)
        r('stick right 0 0')
        time.sleep(0.4)
        r('xshot picked')
        _, second = menu('picked')
        check(diff(first, second) > 0.2 and first is not None, 'the stick picks in it (%.1f levels)' % diff(first, second))
        r('head 0 1.7 0 0 0 0')
        r('grip right 0')
        r('pose ahead')
        time.sleep(1.5)
        after = eyes('after')
        check(vr().get('world_view') is True and diff(after[0], after[1]) > 1 and diff(up[0], after[0]) > 0.5, 'closed: play goes on')
    finally:
        sim.stop()
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
