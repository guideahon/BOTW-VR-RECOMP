#!/usr/bin/env python3
"""Closing a menu leaves the view looking where it did (2026-12-25), against fake_xr. For a few frames after the map the
game hands back cameras of ours blended with the one from before the menu. Not known as ours, one was taken as the game's
own and the turn kept from the view (c.turn: half a turn here, from the start's still event) was put on it again: the
view looked the other way for a frame or more, in one eye or in both, one close in ten (map-close-stereo).

The player stands turned 50 degrees from where the view was centred, which every such camera put on again (228 jumps in 30
closes before the fix, SAVAGEWIND_VR_BLENDED=0). The view turns slowly with the right stick while the map (or --menu plus) is opened and closed --rounds times, each camera
logged (SAVAGEWIND_VR_LOG_CAMERA=1). Passes when no camera in play turns the view by more than --jump degrees.

  python tools/vr/test_vr_menu_heading.py --save <scratch save> [--exe build/native-vr/savagewind] [--rounds 10]
                                          [--mode stereo|multiview] [--out build/vr/menu_heading]
"""
import argparse
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402

HEAD = 'head 0 1.7 0 50 0 0'   # (the player turned aside from where he centred the view)
R = '/user/hand/right/input/thumbstick'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/menu_heading')
    ap.add_argument('--mode', default='stereo')
    ap.add_argument('--menu', default='minus')
    ap.add_argument('--rounds', type=int, default=10)
    ap.add_argument('--jump', type=float, default=20.0)
    ap.add_argument('--env', nargs='*', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    live = os.path.join(out, 'fake_xr_live.txt')
    for p in (live, live + '.ack'):
        if os.path.exists(p):
            os.unlink(p)
    env = {'FAKE_XR_LIVE': live, 'FAKE_XR_CAPTURE_EVERY': '0', 'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_ROOMSCALE': '0',
           'SAVAGEWIND_VR_RENDER': a.mode, 'SAVAGEWIND_VR_LOG_CAMERA': '1', 'SAVAGEWIND_TEST_WEATHER': 'clear'}
    env.update(e.split('=', 1) for e in a.env)
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    logp = os.path.join(out, 'game.log')
    closed = 0

    def stick(k, x):
        with open(live + '.tmp', 'w') as f:
            f.write('seq %d\n%s\nstick %s %g 0\n' % (k + 1, HEAD, R, x))
        os.replace(live + '.tmp', live)

    def world(want, limit=10):
        t0 = time.monotonic()
        while time.monotonic() - t0 < limit:
            if T.vr_state(game).get('world_view') is want:
                return True
            time.sleep(0.05)
        return False

    try:
        stick(0, 0)   # (the head turned aside before anything is measured)
        time.sleep(3)
        start = os.path.getsize(logp)
        for r in range(a.rounds):
            stick(3 * r + 1, 0.4)
            time.sleep(0.6)
            stick(3 * r + 2, 0)
            time.sleep(0.3)
            game.cmd('press', a.menu, ok=False)
            up = world(False)
            time.sleep(1.2)
            game.cmd('press', a.menu, ok=False)
            stick(3 * r + 3, 0.4)
            closed += bool(up and world(True))
            time.sleep(0.6)
        blended = T.vr_state(game).get('blended_cameras')
    finally:
        perf_routes.stop_game(game, proc, log)
    with open(logp, encoding='utf-8', errors='replace') as f:
        f.seek(start)
        text = f.read()
    prev, jumps, cams = None, [], 0
    for m in re.finditer(r'^\[vr-cam\] eye (-?\d).* yaw (\S+) \| view yaw (\S+) .*$', text, re.M):
        cams += 1
        v = float(m[3])
        if prev is not None and abs((v - prev + 180) % 360 - 180) > a.jump:
            jumps.append((prev, v, m[0]))
        prev = v
    for p, v, line in jumps[:12]:
        print('  the view from %.0f to %.0f degrees: %s' % (p, v, line[:330]))
    ok = closed >= a.rounds * 0.8 and cams > 500 and not jumps
    print('%s: %d of %d closes, %d cameras, %s, %d jumps of the view' % ('PASS' if ok else 'FAIL', closed, a.rounds, cams,
          'blended %s' % blended, len(jumps)))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
