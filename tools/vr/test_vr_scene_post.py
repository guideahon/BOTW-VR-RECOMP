#!/usr/bin/env python3
"""The scene's own effects in the headset, eye by eye, against fake_xr: Volumetric fog, Finer ambient occlusion, Debanding
(Video) and Outlines (Accessibility). In Multiview, the default, they were taken and did nothing: only colour and
sharpening ran on its two-layer scene (2026-12-25).

The eyes are in one place (FAKE_XR_IPD=0), so both pictures of a frame are one picture, and two boots tell the effects from
the world, which never stands still (grass, the clouds' shadows: far more than any of these effects):
  - SAVAGEWIND_VR_POST_EYES=1, the left eye alone gets them: the right one is that very frame without them. Each effect
    must part the eyes, which are alike with it off;
  - both eyes: the eyes must stay alike with each effect on (the right eye's own depth and camera), so the right eye has it.
Outlines need an enemy or an item in view: Link is taken to a Moblin and turned until the outline's colour shows.

  python tools/vr/test_vr_scene_post.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/scene_post]
Negative control: a build before 2026-12-25 (no change with any of them).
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
from vr_shots import Shots, read_ppm  # noqa: E402

HEAD = 'head 0 1.7 0 0 -4 0'
FOE = '132.6', '118', '1405'   # a Moblin about
# what it must add, in levels: the fog lightens and the occlusion darkens the picture (the mean signed difference: in some
# boots fine edges differ between the eyes by 0.15 levels with nothing on, as much one way as the other); debanding's
# dither goes both ways (the mean difference)
EFFECTS = [('fog', 'volumetric_fog', 0.05), ('ao', 'finer_ao', 0.15), ('debanded', 'debanding', 0.1)]


def picture(cap, tag, eye):
    f = [x for x in sorted(os.listdir(cap)) if x.startswith(tag + '_layer') and x.endswith('_view%d.ppm' % eye)][0]
    w, h, px = read_ppm(os.path.join(cap, f))
    return np.frombuffer(px[:w * h * 3], np.uint8).reshape(h, w, 3).astype(np.float32)


def cyan(a):   # the outline's colour (cyan) in a picture, pixels
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return int(((b > 215) & (g > 190) & (r < 90)).sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/scene_post')
    ap.add_argument('--keep', action='store_true', help='keep the pictures')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def boot(eyes):
        out = os.path.join(os.path.abspath(a.out), 'left' if eyes == 1 else 'both')
        sh = Shots(out)
        env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_RENDER='multiview', SAVAGEWIND_VR_ROOMSCALE='0',
                   SAVAGEWIND_TEST_TIME='7', SAVAGEWIND_TEST_WEATHER='clear', FAKE_XR_IPD='0',
                   SAVAGEWIND_VR_POST_EYES=str(eyes))
        game, proc, log = re_run.boot(a.save, out, env, ['0 ' + HEAD])

        def shot(tag):
            if not sh.shot(tag, HEAD):
                return None
            p = [picture(sh.cap, tag, 0), picture(sh.cap, tag, 1)]
            if not a.keep:
                for f in os.listdir(sh.cap):
                    if f.startswith(tag + '_'):
                        os.unlink(os.path.join(sh.cap, f))
            return p

        def parted(tag, name):   # the eyes of one frame, how far apart in levels
            p = shot(tag)
            if not p:
                return -1.0
            d = p[0] - p[1]
            return float(np.abs(d).mean() if eyes != 1 or name == 'debanded' else abs(d.mean()))

        try:
            for _, key, _ in EFFECTS:
                game.cmd('set', key, '0', ok=False)
            sh.send(HEAD)
            time.sleep(5)
            for name, key, least in EFFECTS:
                off = parted(name + '_off', name)
                game.cmd('set', key, '1', ok=False)
                time.sleep(1.5)
                on = parted(name + '_on', name)
                game.cmd('set', key, '0', ok=False)
                time.sleep(1.0)
                off2 = parted(name + '_off2', name)
                got = min(off, on, off2) >= 0
                still = max(off, off2)
                if eyes == 1:
                    check(got and on > still + least, '%s: drawn (the eye with it %.3f levels from the one without; off %.3f, %.3f)'
                          % (name, on, off, off2))
                else:
                    check(got and on < still + 0.10, '%s: alike in both eyes (%.3f levels apart; off %.3f, %.3f)' % (name, on, off, off2))
            game.cmd('goto', *FOE, ok=False, timeout=90)
            time.sleep(8)
            for k, v in (('outline_items', 'cyan'), ('outline_enemies', 'cyan'), ('outline_width', '6')):
                game.cmd('set', k, v, ok=False)
            n = [0, 0]
            for k in range(10):
                time.sleep(1.0)
                p = shot('lines%d' % k)
                if p:
                    n = [cyan(x) for x in p]
                if n[0] > 300:
                    break
                game.cmd('stick', 'r', '1', '0', '25', ok=False)
            if eyes == 1:
                check(n[0] > 300 and n[1] < n[0] / 4, 'outlines: drawn (%d pixels of their colour, %d in the eye without)' % tuple(n))
            else:
                check(min(n) > 200 and abs(n[0] - n[1]) < 0.2 * max(n), 'outlines: alike in both eyes (%d, %d pixels)' % tuple(n))
        finally:
            perf_routes.stop_game(game, proc, log)
        said = [x for x in open(os.path.join(out, 'game.log'), errors='replace') if '[post] multiview: the scene' in x]
        for w in [e[0] for e in EFFECTS] + ['outlines']:
            check(any(' ' + w in x for x in said), 'the log says %s ran per eye' % w)

    print('the left eye alone:')
    boot(1)
    print('both eyes:')
    boot(3)
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
