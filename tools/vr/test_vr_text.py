#!/usr/bin/env python3
"""Menus' and dialogues' text readable in the headset (H09, docs/vr/FEATURES.md), against fake_xr: the pause menu opened
(`press plus`) - like a dialogue, it leaves the world for the virtual screen (vr_camera.c world_view: a dialogue, the
pause state) - and the headset's layers captured. Checks: the eyes leave the world (`vr` world_view false), a quad layer
(the virtual screen) carries the game's picture at least 1280x720, sharp: its text's fine edges - the share of
neighbouring pixels more than 64 levels apart - well above a blurred copy's (a picture shrunk and stretched back to
half its size, as an unreadable one would look).

  python tools/vr/test_vr_text.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/text]
"""
import argparse
import os
import re
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
from vr_shots import Shots  # noqa: E402


def edges(im):
    g = im.astype(np.float32).mean(axis=2)
    return float(((np.abs(np.diff(g, axis=1)) > 64).mean() + (np.abs(np.diff(g, axis=0)) > 64).mean()) * 50)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/text')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    sh = Shots(out)
    game, proc, log = re_run.boot(a.save, out, dict(sh.env(), SAVAGEWIND_VR_STEREO='1'), ['0 head 0 1.7 0 0 0 0'])
    try:
        v0 = T.vr_state(game)
        game.cmd('press', 'plus', ok=False)
        time.sleep(3)
        v1 = T.vr_state(game)
        sh.shot('menu', 'head 0 1.7 0 0 0 0')
        game.cmd('press', 'plus', ok=False)
        time.sleep(2)
        v2 = T.vr_state(game)
    finally:
        perf_routes.stop_game(game, proc, log)
    quads = [f for f in sorted(os.listdir(sh.cap)) if re.fullmatch(r'menu_layer\d+_quad\.ppm', f)]
    best = None
    for f in quads:
        im = np.asarray(Image.open(os.path.join(sh.cap, f)).convert('RGB'))
        if best is None or im.shape[0] * im.shape[1] > best[1].shape[0] * best[1].shape[1]:
            best = (f, im)
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    print('world view: before %s, menu %s, after %s; quad layers %s' % (v0.get('world_view'), v1.get('world_view'),
                                                                         v2.get('world_view'), quads))
    check(v0.get('world_view') is True and v1.get('world_view') is False and v2.get('world_view') is True,
          'the menu on the virtual screen, the world back after it')
    check(best is not None, 'the virtual screen is a layer of its own')
    if best:
        f, im = best
        h, w = im.shape[:2]
        blur = np.asarray(Image.fromarray(im).resize((w // 2, h // 2), Image.BILINEAR).resize((w, h), Image.BILINEAR))
        e, eb = edges(im), edges(blur)
        print('%s: %dx%d, sharp edges %.2f%% (blurred to half: %.2f%%)' % (f, w, h, e, eb))
        check(w >= 1280 and h >= 720, 'the virtual screen at least 1280x720 (%dx%d)' % (w, h))
        check(e > 1.5 * eb and e > 0.5, 'its text sharp (%.2f%% against %.2f%% blurred)' % (e, eb))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
