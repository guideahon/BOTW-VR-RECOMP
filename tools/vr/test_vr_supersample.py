#!/usr/bin/env python3
"""Render scale over 100% in Multiview, against fake_xr: the larger scene averaged over each pixel's area in both eyes
(opt scene_area_down), as flat and Stereo have since #1720, in place of the composite's one bilinear tap - far detail
under a pixel pulsed as the head moved. One boot, the switch flipped live, Anti-aliasing off. Checks:
  - the log says the scene is averaged per eye;
  - in each eye the light as a whole stays (the average loses none: within 2%), and the finest detail changes;
  - in each eye far detail flickers less than with the tap, over head turns of a fraction of a pixel.

  python tools/vr/test_vr_supersample.py --save <scratch save> [--exe build/native-vr/savagewind] [--scale 125|150]
                                         [--tap]   (the control: the tap in both halves, must fail)
"""
import argparse
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'bench')]
import common  # noqa: E402
from vr_shots import Shots, read_ppm  # noqa: E402

YAW, PITCH = 20, 0
ROUNDS = 4
STEPS, STEP = 6, 0.012   # (head turns, degrees: about a fifth of a pixel each)
BAND = (0.15, 0.25, 0.85, 0.6)   # (the picture's far part)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default='build/native-vr/savagewind')
    ap.add_argument('--out', default='build/vr/supersample')
    ap.add_argument('--port', type=int, default=7900)
    ap.add_argument('--scale', choices=('125', '150'), default='150')
    ap.add_argument('--place', default='Dueling Peaks Stable')
    ap.add_argument('--tap', action='store_true')
    ap.add_argument('--keep', action='store_true')
    ap.add_argument('--env', nargs='*', default=[])
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    sh = Shots(out)
    n = argparse.Namespace(exe=os.path.abspath(a.exe), save=a.save, data=os.getcwd(), port=a.port, visible=False,
                           ini=['antialias=off', 'render_scale=' + a.scale],
                           env=['SAVAGEWIND_VR_RENDER=multiview', 'SAVAGEWIND_VR_EXPERIMENTAL=1'] + a.env)
    e = ['%s=%s' % kv for kv in sh.env().items() if kv[0] != 'FAKE_XR_LIVE']
    game, proc, log = common.launch(n, out, live=sh.env()['FAKE_XR_LIVE'], extra_env=e + [
        'SAVAGEWIND_VR_ROOMSCALE=0', 'SAVAGEWIND_TEST_WEATHER=0', 'SAVAGEWIND_TEST_TIME=12', 'FAKE_XR_HZ=90'])
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def luma(name, eye):
        f = [x for x in sorted(os.listdir(sh.cap)) if x.startswith('%s_layer0_view%d' % (name, eye))][0]
        p = os.path.join(sh.cap, f)
        w, h, px = read_ppm(p)
        im = np.frombuffer(px[:w * h * 3], np.uint8).reshape(h, w, 3).astype(np.float32) @ np.float32([.299, .587, .114])
        if not a.keep:
            os.unlink(p)
        return im[int(BAND[1] * h):int(BAND[3] * h), int(BAND[0] * w):int(BAND[2] * w)]

    pics = {}
    try:
        common.ready(game, proc, 120)
        game.cmd('goto', a.place, ok=False, timeout=90)
        time.sleep(8)
        game.cmd('press', 'b', ok=False)
        time.sleep(4)
        # the light still coming up after the trip (109 -> 143 over two rounds) was measured as the switch's, 2026-12-26:
        # begun once two pictures 2 s apart are within 1%, 40 s at most
        was = None
        for i in range(20):
            sh.shot('settle%d' % i, 'head 0 1.7 0 %g %g 0' % (YAW, PITCH))
            now = [luma('settle%d' % i, eye).mean() for eye in (0, 1)]
            if was and max(abs(n_ / w - 1) for n_, w in zip(now, was)) < 0.01:
                break
            was = now
            time.sleep(2)
        print('       the light settled after %d pictures: %.1f' % (i + 1, now[0]), flush=True)
        for r in range(ROUNDS):   # (each way in turn, the first one too: the clouds and leaves move on)
            for on in ((1, 0) if r % 2 == 0 else (0, 1)):
                game.cmd('opt', 'scene_area_down', '0' if a.tap else str(on), ok=False)
                sh.send('head 0 1.7 0 %g %g 0' % (YAW, PITCH))
                time.sleep(1)
                for i in range(STEPS):
                    name, head = '%s%d_%d' % ('avg' if on else 'tap', r, i), 'head 0 1.7 0 %.4f %g 0' % (YAW + i * STEP, PITCH)
                    sh.shot(name, head)
                    for eye in (0, 1):
                        pics[on, r, i, eye] = luma(name, eye)
    finally:
        common.stop(game, proc, log)
    text = open(os.path.join(out, 'game.log'), errors='replace').read()
    check('averaged down to' in text and 'per eye' in text, 'the scene averaged down per eye (the log)')

    def fine(im):   # (what one pixel has apart from its neighbours)
        return im[1:-1, 1:-1] - (im[:-2, 1:-1] + im[2:, 1:-1] + im[1:-1, :-2] + im[1:-1, 2:]) / 4

    for eye, side in ((0, 'left'), (1, 'right')):
        light = [[np.mean([pics[on, r, i, eye].mean() for i in range(STEPS)]) for on in (1, 0)] for r in range(ROUNDS)]
        detail = {on: np.mean([np.abs(fine(pics[on, r, i, eye])).mean() for r in range(ROUNDS) for i in range(STEPS)]) for on in (1, 0)}
        flick = {}
        for on in (1, 0):
            v = []
            for r in range(ROUNDS):
                s = np.stack([fine(pics[on, r, i, eye]) for i in range(STEPS)])
                d = np.abs(np.diff(s, axis=0))
                v.append(np.percentile(d, 99))
            flick[on] = np.mean(v)
        print('       %-5s light by round, averaged / tap: %s' % (side, ', '.join('%.1f / %.1f' % tuple(v) for v in light)))
        same = np.median([v[0] / v[1] for v in light])   # (the median: a shadow over the scene is in one round, a loss in all)
        check(abs(same - 1) < 0.02, '%-5s light %.3f of the tap\'s' % (side, same))
        check(detail[1] < detail[0] * 0.97, '%-5s finest detail %.2f, with the tap %.2f' % (side, detail[1], detail[0]))
        check(flick[1] < flick[0] * 0.95, '%-5s its flicker over a fifth of a pixel (99th percentile) %.1f, with the tap %.1f'
              % (side, flick[1], flick[0]))
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
