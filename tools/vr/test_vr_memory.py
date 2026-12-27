#!/usr/bin/env python3
"""A movie in the headset, whole (BetterVR 1.0.3 mended movies and subtitles cut off; no bug here): a memory watched
again from the adventure log (a completed save), against fake_xr. Checks:
  - the virtual screen's picture is the movie's own, edge to edge: it matches a frame of the file (decoded by ffmpeg)
    better than the same frame with its edges cut off, and goes on (a later picture matches a later frame);
  - the subtitles (drawn by the game over the movie) are there, in two pictures of three, clear of the picture's edges.

  python tools/vr/test_vr_memory.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/memory]
"""
import argparse
import os
import re
import subprocess
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

W, H, FPS = 160, 90, 30   # (the film's own rate: at 5 a second a moving shot was 0.93 alike with its nearest frame)


def small(im):
    return np.asarray(im.convert('L').resize((W, H), Image.BOX)).astype(float)


def like(a, b):
    a, b = a[:H * 3 // 4], b[:H * 3 // 4]   # (above the subtitles, which the file has not)
    if a.std() < 1 or b.std() < 1:   # (a black frame)
        return 0.0
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/memory')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    ok = True

    def check(c, what):
        nonlocal ok
        ok &= bool(c)
        print('{:4} {}'.format('ok' if c else 'FAIL', what), flush=True)

    s = handsim.Sim(a.save, out, {})
    pics = []
    try:
        g = s.game

        def press(k, wait):
            g.cmd('press', k, ok=False)
            time.sleep(wait)
        s.run('head 0 1.7 0 0 0 0')
        time.sleep(1)
        press('plus', 2.5)
        press('l', 2.5)          # (the adventure log)
        for _ in range(3):       # (its last page: the memories)
            g.cmd('stick', 'l', '1', '0', '5', ok=False)
            time.sleep(1.2)
        press('a', 2)            # (the first; "Watch again")
        press('a', 9)
        for k in range(3):
            s.run('xshot m%d' % k)
            pics.append(os.path.join(out, 'cap', 'm%d_layer0_quad.ppm' % k))
            time.sleep(5)
    finally:
        s.stop()
    log = open(os.path.join(out, 'game.log'), errors='replace').read()
    m = re.findall(r'\[movie\] open .* -> (.+)', log)
    check(m, 'a movie played (%s)' % (os.path.basename(m[-1]) if m else 'none'))
    pics = [p for p in pics if os.path.exists(p)]
    check(len(pics) == 3, 'on the virtual screen (%d pictures of it)' % len(pics))
    if not m or not pics:
        print('FAIL')
        return 1
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-t', '30', '-i', m[-1], '-vf', 'fps=%d,scale=%d:%d:flags=area' % (FPS, W, H),
                          '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, check=True).stdout
    film = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(float)
    last, titled = -1, 0
    for p in pics:
        im = Image.open(p).convert('RGB')
        seen = small(im)
        fits = [like(seen, f) for f in film]
        at = int(np.argmax(fits))
        cx, cy = W // 25, H // 25
        cut = small(Image.fromarray(film[at].astype(np.uint8)).crop((cx, cy, W - cx, H - cy)))
        check(fits[at] > 0.95 and fits[at] > like(seen, cut) + 0.02,
              '%s: the movie at %.1f s, whole (%.3f alike; its edges cut off, %.3f)' % (os.path.basename(p)[:2], at / FPS, fits[at], like(seen, cut)))
        check(at > last, 'and it goes on')
        last = at
        # the subtitles: near-white strokes in the lowest third, away from the picture's edges, that the film has not
        px = np.asarray(im).astype(int)
        h, w = px.shape[:2]
        bare = np.asarray(Image.fromarray(film[at].astype(np.uint8)).resize((w, h), Image.BILINEAR))
        low = ((px > 225).all(axis=2) & (bare < 190))[h * 2 // 3:]
        xs = np.nonzero(low.any(axis=0))[0]
        inside = low.sum() > 300 and xs.min() > w * 0.03 and xs.max() < w * 0.97
        titled += inside
        print('     subtitles: %d white pixels the film has not%s' % (low.sum(), ', columns %d-%d of %d' % (xs.min(), xs.max(), w) if len(xs) else ''), flush=True)
    check(titled >= 2, 'the subtitles in %d of 3, clear of the edges' % titled)
    for f in os.listdir(os.path.join(out, 'cap')):
        if re.match(r'm\d_layer[1-9]', f) or f.startswith('frame'):
            os.remove(os.path.join(out, 'cap', f))
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
