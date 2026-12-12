#!/usr/bin/env python3
"""Each eye draws its own place, with the eyes apart (docs/vr/PERFORMANCE.md; O18): against fake_xr with a real IPD,
in one boot (the game camera's heading is the same for every capture), the head is captured at A (x = 0) and then
moved right by the IPD to B, so that B's left eye stands where A's right eye stood, looking the same way. Every
difference between A's right eye and B's left eye - placed by the fields they were submitted with - is either what
moved in the seconds between the captures (smoke, leaves, water: the same in every mode) or something an eye drew from
the other eye's place: a pass drawn for the left eye only (multiview's mixed passes: smoke in one eye, ground in one eye
only, a marker moved between the eyes - the 2026-11-25 headset report). A control pair, A's right eye against A's left,
shows how much the IPD itself changes the picture (the test means nothing when that is small), and a third capture
back at A (C) how much changed in the time alone; what the shift leaves beyond that is judged. Only the picture's upper
60% (the world): Link's hands below follow the tracked head with a lag of their own.

The mode passes when its A-right/B-left difference is under --limit percent at every yaw (and, with --against, within
--margin of the other mode's at the same place).

  python tools/vr/test_vr_eye_shift.py --save <scratch save> [--mode multiview|stereo] [--place Kakariko]
        [--yaws 0 90 180 270] [--pitch -15] [--out build/vr/eye_shift] [--exe <game>]
"""
import argparse
import math
import os
import re
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
from test_vr_eye_match import placed, common  # noqa: E402
from vr_shots import Shots  # noqa: E402

IPD = 0.063


def run(a, mode):
    out = os.path.abspath('%s_%s' % (a.out, mode))
    sh = Shots(out)
    env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_RENDER=mode,
               SAVAGEWIND_VR_EXPERIMENTAL='1' if mode == 'multiview' else '0', FAKE_XR_IPD=str(IPD),
               SAVAGEWIND_VR_ROOMSCALE='1')
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    try:
        if a.place:
            game.cmd('goto', a.place, ok=False, timeout=60)
            time.sleep(12)
        game.cmd('time', 'set', a.hour, ok=False)
        time.sleep(8)   # (the eyes' exposure adapts to the new hour for a few seconds: A and B would differ in brightness)
        for y in a.yaws:
            r = math.radians(y)
            dx, dz = IPD * math.cos(r), -IPD * math.sin(r)   # (the head's right at yaw y)
            ha = 'head 0 1.7 0 %d %g 0' % (y, a.pitch)
            hb = 'head %.4f 1.7 %.4f %d %g 0' % (dx, dz, y, a.pitch)
            sh.send(ha)
            time.sleep(2)
            sh.shot('a%d' % y, ha)
            sh.send(hb)
            time.sleep(1.5)
            sh.shot('b%d' % y, hb)
            sh.send(ha)
            time.sleep(1.5)
            sh.shot('c%d' % y, ha)   # (back at A: what moved over the same seconds, the same eye in the same place)
    finally:
        perf_routes.stop_game(game, proc, log)
    fl = T.fake_log(out)
    fov = dict((t, [float(x) for x in f]) for t, *f in re.findall(r'capture (\S+) fov (\S+) (\S+) (\S+) (\S+)', fl))
    res = {}
    for y in a.yaws:
        def pick(tag, view):
            return next((t for t in sorted(fov) if re.fullmatch(r'%s%d_layer\d+_view%d' % (tag, y, view), t)), None)
        al, ar, bl, cr = pick('a', 0), pick('a', 1), pick('b', 0), pick('c', 1)
        if not (al and ar and bl and cr):
            res[y] = None
            continue
        load = lambda t: placed(os.path.join(sh.cap, t + '.ppm'), fov[t])  # noqa: E731
        A_l, A_r, B_l, C_r = load(al), load(ar), load(bl), load(cr)

        def part(X, Y):   # (the picture's upper 60%: the world; Link's hands below follow the head with their own lag)
            p, q = common(X, Y)
            top = slice(0, int(p.shape[0] * 0.6))
            return 100.0 * (np.abs(p[top] - q[top]).max(axis=2) > a.level).mean()
        # (the shift's difference, the IPD's, and time's: the right eye at A against itself at A again, after B)
        res[y] = (part(A_r, B_l), part(A_r, A_l), part(A_r, C_r))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', default='build/vr/eye_shift')
    ap.add_argument('--mode', default='multiview', choices=('multiview', 'stereo'))
    ap.add_argument('--against', default='stereo', help="a mode to compare with ('' for none)")
    ap.add_argument('--place', default='Kakariko')
    ap.add_argument('--hour', default='12')
    ap.add_argument('--yaws', type=int, nargs='+', default=[0, 90, 180, 270])
    ap.add_argument('--pitch', type=float, default=-15)
    ap.add_argument('--level', type=int, default=24)
    ap.add_argument('--limit', type=float, default=3.0)
    ap.add_argument('--margin', type=float, default=1.5)
    ap.add_argument('--exe', default=T.EXE)
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    modes = [a.mode] + ([a.against] if a.against and a.against != a.mode else [])
    R = {m: run(a, m) for m in modes}
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    for y in a.yaws:
        line = 'yaw %3d:' % y
        for m in modes:
            r = R[m][y]
            line += '  %s A-right/B-left %s (IPD alone %s, time alone %s)' % (
                m, '%.2f%%' % r[0] if r else '-', '%.2f%%' % r[1] if r else '-', '%.2f%%' % r[2] if r else '-')
        print(line)
    for y in a.yaws:
        r = R[a.mode][y]
        check(r is not None, 'yaw %d: captured' % y)
        if not r:
            continue
        ex = r[0] - r[2]   # (what the shift leaves beyond what moved in the time)
        check(r[1] > a.limit + 1, 'yaw %d: the IPD changes the picture (%.2f%%: the test can see an eye drawn from the '
              'other\'s place)' % (y, r[1]))
        check(ex < a.limit, 'yaw %d: %s, the right eye drew from its own place (%.2f%% beyond time\'s %.2f%%, under %.1f)' % (
            y, a.mode, ex, r[2], a.limit))
        if len(modes) > 1 and R[modes[1]][y]:
            o = max(0.0, R[modes[1]][y][0] - R[modes[1]][y][2])   # (below time's own: nothing beyond it)
            check(ex <= o + a.margin, 'yaw %d: %s within %.1f of %s (%.2f against %.2f beyond time)' % (y, a.mode, a.margin, modes[1], ex, o))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
