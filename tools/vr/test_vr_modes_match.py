#!/usr/bin/env python3
"""Multiview draws what Mono draws, against fake_xr with both eyes in one place and one symmetric field: the same views of
Kakariko in each, compared. The other tests set one eye against the other, and both of Multiview's eyes can be wrong
alike: until 2026-12-25 every read of a target bound to its own pass (the terrain blended over what stands in it, by
the depth under it) got an empty texture in both - planks with hard edges, stones and stems on the bare
edge of the ground - and every test passed.

  python tools/vr/test_vr_modes_match.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/modes_match]
                                         [--env SAVAGEWIND_VR_MV_BOUND_READS=0]   (the negative control: must fail)
                                         [--keep]   (keep the pictures)

The pictures are averaged over blocks of 1/60 of their height (grass and leaves move; ground does not), a region's light
as a whole made equal (the moon behind a cloud), and the share of its blocks further apart than RATIO held under a limit.
"""
import argparse
import math
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'bench')]
import common  # noqa: E402
from vr_shots import Shots, read_ppm  # noqa: E402

HOUR = '22'      # (held)
RATIO = 0.25   # (of brightness, a natural logarithm)
SPAN, SIZE = 1.25, 1500
# name, head (yaw, pitch); then the regions compared: name, x0, y0, x1, y1 of the picture, the limit in % of its
# blocks. By night: by day a cloud over one of the two boots left the ground at half the light. Measured 2026-12-25 over two
# nights and a day, right / with the fault: planks up to 1.8 / 19 and more, rim 7.9 / 39, ground 10.1 / 7 to 51
VIEWS = [('bank', (90, -10), [('planks', (0.2, 0.72, 0.7, 0.95), 10.0), ('rim', (0.15, 0.55, 0.5, 0.9), 20.0)]),
         ('ground', (0, -35), [('ground', (0.1, 0.1, 0.9, 0.9), 22.0)])]


def shoot(a, mode, env, k=0):
    out = os.path.join(os.path.abspath(a.out), mode + str(k))
    sh = Shots(out)
    n = argparse.Namespace(exe=os.path.abspath(a.exe), save=a.save, data=os.getcwd(), port=a.port, visible=False, ini=[],
                           env=['SAVAGEWIND_VR_RENDER=' + mode, 'SAVAGEWIND_VR_EXPERIMENTAL=1'] + env)
    e = ['%s=%s' % kv for kv in sh.env().items() if kv[0] != 'FAKE_XR_LIVE']
    game, proc, log = common.launch(n, out, live=sh.env()['FAKE_XR_LIVE'], extra_env=e + [
        'FAKE_XR_IPD=0', 'FAKE_XR_FOV_SYM=1', 'SAVAGEWIND_VR_ROOMSCALE=0', 'SAVAGEWIND_TEST_WEATHER=0', 'SAVAGEWIND_TEST_TIME=' + HOUR])
    pics = {}
    try:
        common.ready(game, proc, 120)
        said = 'rendering: ' + mode in open(os.path.join(out, 'game.log'), errors='replace').read()
        game.cmd('goto', 'Kakariko', ok=False, timeout=90)
        time.sleep(7)
        game.cmd('press', 'b', ok=False)
        game.cmd('weather', 'clear', ok=False)
        time.sleep(4)
        for name, (yaw, pitch), _ in VIEWS:
            head = 'head 0 1.7 0 %g %g 0' % (yaw, pitch)
            sh.send(head)
            time.sleep(3)
            if sh.shot(name, head):
                f = [x for x in sorted(os.listdir(sh.cap)) if x.startswith(name + '_layer0_view0')][0]
                w, h, px = read_ppm(os.path.join(sh.cap, f))
                im = np.frombuffer(px[:w * h * 3], np.uint8).reshape(h, w, 3).astype(np.float32)
                pics[name] = straight(im, field(os.path.join(out, 'fake_xr.log'), name))
    finally:
        common.stop(game, proc, log)
    return said, pics


def field(log, name):
    """The picture's field as it was handed to the headset (left, right, up, down in radians; fake_xr.log): Mono's is
    symmetric, Multiview's the headset's own, so the same thing stands on other rows of the two pictures."""
    m = re.findall(r'capture %s_layer0_view0 fov (\S+) (\S+) (\S+) (\S+)' % name, open(log, errors='replace').read())
    return [math.tan(float(v)) for v in m[-1]]


def straight(im, f):
    """The picture over the same field for every mode: SPAN (a tangent) each way from straight ahead."""
    h, w = im.shape[:2]
    t = (np.arange(SIZE) + 0.5) / SIZE * 2 * SPAN - SPAN
    x = np.clip(((t - f[0]) / (f[1] - f[0]) * w).astype(int), 0, w - 1)
    y = np.clip(((f[2] + t) / (f[2] - f[3]) * h).astype(int), 0, h - 1)
    return im[y][:, x]


def blocks(im, box):
    h, w = im.shape[:2]
    x0, y0, x1, y1 = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
    n = max(1, h // 60)
    c = im[y0:y1, x0:x1]
    c = c[:c.shape[0] // n * n, :c.shape[1] // n * n]
    return c.reshape(c.shape[0] // n, n, c.shape[1] // n, n, 3).mean(axis=(1, 3))


def compare(a, k):
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    got = {}
    for mode in ('mono', 'multiview'):
        said, got[mode] = shoot(a, mode, a.env, k)
        check(said and len(got[mode]) == len(VIEWS), '%s: rendered so, %d of %d views' % (mode, len(got[mode]), len(VIEWS)))
    for name, _, regions in VIEWS:
        if name not in got['mono'] or name not in got['multiview']:
            continue
        for what, box, limit in regions:
            p, q = (blocks(got[m][name], box) + 4 for m in ('mono', 'multiview'))
            light = np.median(p, axis=(0, 1)) / np.median(q, axis=(0, 1))
            apart = (np.abs(np.log(p / (q * light))).max(axis=2) > RATIO).mean() * 100
            check(apart < limit, '%-7s %5.1f%% of it differs (limit %g%%); %.0f and %.0f bright'
                  % (what, apart, limit, p.mean(), q.mean()))
    if ok and not a.keep:   # (a failed round keeps its pictures)
        for mode in got:
            cap = os.path.join(os.path.abspath(a.out), mode + str(k), 'cap')
            for f in os.listdir(cap):
                if f.endswith(('.ppm', '.pgm')):
                    os.unlink(os.path.join(cap, f))
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default='build/native-vr/savagewind')
    ap.add_argument('--out', default='build/vr/modes_match')
    ap.add_argument('--port', type=int, default=7900)
    ap.add_argument('--env', nargs='*', default=[])
    ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()
    # (a second round when the first fails: in two boots of some thirty Mono's own ground came out a third darker, planks
    # 13 and 16% apart; why is not known, 15 more boots did not show it, and a failed round keeps its pictures. The fault
    # is in every boot: planks 19% and more in each)
    for k in range(2):
        if k:
            print('     again:', flush=True)
        ok = compare(a, k)
        if ok:
            break
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
