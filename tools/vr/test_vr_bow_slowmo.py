#!/usr/bin/env python3
"""Slow motion drawing the bow in the air (R05, docs/vr/FEATURES.md), against fake_xr with the hands driven live: the bow
out with the left shoulder grip on the ground, then Link put 25 m up (`teleport`) twice - once falling with the hands
at rest, once drawing the bow with the hands (the bow hand ahead, the right trigger held at the string). The game's
bullet time slows its clock while the bow is drawn in the air, so Link falls far less in the same second. Passes when
the drawn fall is under half the free one (and the free one is a real fall: over 3 m).

  python tools/vr/test_vr_bow_slowmo.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/bow_slowmo]
"""
import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
from vr_shots import Shots  # noqa: E402

GL = '/user/hand/left/input/squeeze/value'
TR = '/user/hand/right/input/trigger/value'
HEAD = 'head 0 1.7 0 0 0 0'
REST = ['hand left -0.25 1.2 -0.3 0 0 0', 'hand right 0.25 1.2 -0.3 0 0 0']
STRING = (0.05, 1.5, -0.1)
BOW = (0.05, 1.5, -0.6)
AIM = ['hand left %.3f %.3f %.3f 0 0 0' % BOW, 'hand right %.3f %.3f %.3f 0 0 0' % STRING]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/bow_slowmo')
    ap.add_argument('--up', type=float, default=25.0)
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    sh = Shots(out)
    game, proc, log = re_run.boot(a.save, out, dict(sh.env(), SAVAGEWIND_VR_STEREO='1'), ['0 ' + HEAD])

    def pos():
        p = game.cmd('pos', ok=False)
        return (p.get('x', 0), p.get('y', 0), p.get('z', 0)) if isinstance(p, dict) else None

    def fall(draw):
        x, y, z = pos()
        sh.send(HEAD, *(AIM if draw else REST), 'value %s 0' % TR)
        game.cmd('teleport', '%.2f' % x, '%.2f' % (y + a.up), '%.2f' % z, ok=False)
        time.sleep(0.4)
        if draw:
            sh.send(HEAD, *AIM, 'value %s 1' % TR)   # (draw: the trigger at the string)
            time.sleep(0.4)
        y0 = pos()[1]
        time.sleep(1.0)
        y1 = pos()[1]
        sh.send(HEAD, *REST, 'value %s 0' % TR)
        time.sleep(6)   # (down again)
        return y0 - y1, y0 - y   # (the fall, and how high over the start it was measured from)

    try:
        sh.send(HEAD, *REST)
        time.sleep(1)
        sh.send(HEAD, 'hand left -0.15 1.65 0.12 0 0 0', REST[1])   # the bow out: left hand over the left shoulder
        time.sleep(0.5)
        sh.send(HEAD, 'hand left -0.15 1.65 0.12 0 0 0', REST[1], 'value %s 1' % GL)
        time.sleep(0.3)
        sh.send(HEAD, 'hand left -0.15 1.65 0.12 0 0 0', REST[1], 'value %s 0' % GL)
        time.sleep(1.5)
        free, h_free = fall(False)
        drawn, h_drawn = fall(True)
        aimed = T.vr_state(game).get('arrows_aimed', 0)
    finally:
        perf_routes.stop_game(game, proc, log)
    print('fell %.2f m in 1 s with the hands at rest, %.2f m drawing the bow (arrows aimed so far %s)' % (free, drawn, aimed))
    print('measured from %.1f m (free) and %.1f m (drawn) over the start' % (h_free, h_drawn))
    ok = free > 3 and drawn < 0.5 * free and h_drawn > 0.5 * a.up
    print('  %s in the air while drawing (%.1f m up)' % ('ok  ' if h_drawn > 0.5 * a.up else 'FAIL', h_drawn))
    print('  %s the free fall a real one (%.1f m)' % ('ok  ' if free > 3 else 'FAIL', free))
    print('  %s drawing the bow in the air slows the game (%.2f against %.2f m)' % ('ok  ' if drawn < 0.5 * free else 'FAIL',
                                                                                    drawn, free))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
