#!/usr/bin/env python3
"""Gameplay > Mirrored world stays off in VR (Savage Wind 0.7.2's option), against fake_xr in Stereo, the head still.

Flipping each eye's picture left to right swaps the eyes' parallax (the world inside out) and fights the head's pose
and the controllers, so rt_mirror() is false in VR whatever the setting, and the row is left out of Options. The test
shoots both eyes with the setting off, turns it on (`set mirrored_world 1`, as the row would) and shoots again: each
eye must look like its unmirrored picture, not like that picture flipped (a correlation against both). The world moves
a little between shots (grass, clouds), which lowers both correlations alike.

  python tools/vr/test_vr_mirror_off.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/mirror_off]
"""
import argparse
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
from vr_shots import Shots  # noqa: E402

HEAD = 'head 0 1.7 0 0 0 0'


def ppm(path):
    with open(path, 'rb') as f:
        data = f.read()
    parts, i = [], 0
    while len(parts) < 4:   # P6 w h max, whitespace apart
        while data[i:i + 1].isspace():
            i += 1
        j = i
        while not data[j:j + 1].isspace():
            j += 1
        parts.append(data[i:j])
        i = j
    w, h = int(parts[1]), int(parts[2])
    img = np.frombuffer(data[i + 1:i + 1 + w * h * 3], np.uint8).reshape(h, w, 3)
    return img.astype(np.float32).mean(axis=2)


def corr(a, b):
    a, b = a - a.mean(), b - b.mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-9))


def eyes(cap, tag):
    for f in sorted(os.listdir(cap)):
        if f.startswith(tag + '_layer') and f.endswith('_view0.ppm'):
            return ppm(os.path.join(cap, f)), ppm(os.path.join(cap, f.replace('_view0', '_view1')))
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/mirror_off')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    sh = Shots(out)
    env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_RENDER='stereo', SAVAGEWIND_VR_ROOMSCALE='0')
    game, proc, log = re_run.boot(a.save, out, env, ['0 ' + HEAD])
    ok = True
    got = {}
    try:
        game.cmd('weather', 'clear', ok=False)
        sh.send(HEAD)
        time.sleep(4)
        got['off'] = sh.shot('off', HEAD) and eyes(sh.cap, 'off')
        print('set', game.cmd('set', 'mirrored_world', '1', ok=False), flush=True)
        time.sleep(3)
        got['on'] = sh.shot('on', HEAD) and eyes(sh.cap, 'on')
        game.cmd('set', 'mirrored_world', '0', ok=False)
    finally:
        perf_routes.stop_game(game, proc, log)

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    check(got.get('off') and got.get('on'), 'both eyes shot with the setting off and on')
    if got.get('off') and got.get('on'):
        for k, name in enumerate(('left', 'right')):
            base, now = got['off'][k], got['on'][k]
            same, flipped = corr(base, now), corr(base, now[:, ::-1])
            print('     %s eye: like before %.3f, like before flipped %.3f' % (name, same, flipped))
            # (a cloud's shadow between the two once took it to 0.76 against -0.18, 2026-12-27)
            check(same > 0.5 and same > flipped + 0.5, '%s eye not mirrored' % name)
    for f in os.listdir(sh.cap):   # (the pictures are large: only the numbers are kept)
        if f.endswith('.ppm'):
            os.unlink(os.path.join(sh.cap, f))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
