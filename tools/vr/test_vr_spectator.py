#!/usr/bin/env python3
"""Options > VR > Spectator view (O08), against fake_xr in Stereo with the window shown (not SAVAGEWIND_HIDDEN): with
vr_spectator on, the window on the monitor is updated in play with one eye's HUD-less picture, its middle 16:9 across
the window's width and black above and below (`vr` spectator_frames counts the frames drawn so; the window's own
log line gives the boxes: the eye's middle 16:9 into a 16:9 box as wide as the window); turned off live, it stops. With
vr_spectator_steady the view follows the head with a lag: turned 3 degrees at once, it is left most of them behind (`vr`
spectator_off_x, tangents to the right), and straight ahead again 2 s later.
(The window's own picture can't be taken in play here: the `shot` command saves the game's picture, with the HUD.)

  python tools/vr/test_vr_spectator.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/spectator]
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/spectator')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    live = os.path.join(out, 'fake_xr_live.txt')
    for f in (live, live + '.ack'):
        if os.path.exists(f):
            os.unlink(f)
    env = {'FAKE_XR_LIVE': live, 'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_RENDER': 'stereo', 'SAVAGEWIND_VR_ROOMSCALE': '0',
           'SAVAGEWIND_HIDDEN': None, 'FAKE_XR_CAPTURE_EVERY': '0'}
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    res = {}
    try:
        st = lambda: T.vr_state(game)  # noqa: E731
        game.cmd('set', 'vr_spectator', '1', ok=False)
        time.sleep(3)
        f0 = st().get('spectator_frames', 0)
        time.sleep(2)
        res['on'] = st().get('spectator_frames', 0) - f0
        game.cmd('set', 'vr_spectator_steady', '1', ok=False)
        time.sleep(1.5)
        res['still'] = st().get('spectator_off_x', 9)
        with open(live, 'w') as f:
            f.write('seq 1\nhead 0 1.7 0 3 0 0\n')
        seen, end = [], time.time() + 1
        while time.time() < end:
            seen.append(st().get('spectator_off_x', 0))
        time.sleep(1.5)
        res['turned'], res['after'] = max(seen, key=abs), st().get('spectator_off_x', 9)
        game.cmd('set', 'vr_spectator', '0', ok=False)
        time.sleep(2)
        f0 = st().get('spectator_frames', 0)
        time.sleep(2)
        res['off'] = st().get('spectator_frames', 0) - f0
        res['world'] = st().get('world_frames', 0)
    finally:
        perf_routes.stop_game(game, proc, log)
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    check(res['on'] > 20, 'on: the window drawn as the spectator view (%d frames in 2 s)' % res['on'])
    check(abs(res['still']) < 0.004, 'steady, the head still: straight ahead (%.4f)' % res['still'])
    check(0.02 < res['turned'] < 0.056, 'the head turned 3 degrees left at once: the view left behind, %.4f to the right (all of it: 0.0524)' % res['turned'])
    check(abs(res['after']) < 0.004, '... and straight ahead again (%.4f)' % res['after'])
    check(res['off'] == 0, 'off again: no more spectator frames (%d)' % res['off'])
    log_text = open(os.path.join(out, 'game.log'), errors='replace').read()
    import re
    m = re.search(r"\[vr\] spectator view: the eye's (\d+)x(\d+) picture, its middle (\d+)x(\d+), into (\d+)x(\d+) of the (\d+)x(\d+) window", log_text)
    check(m is not None, "the game's log says the spectator view was drawn")
    if m:
        ew, eh, bw, bh, dw, dh, ww, wh = map(int, m.groups())
        print('         eye %dx%d -> its middle %dx%d -> %dx%d in the %dx%d window' % (ew, eh, bw, bh, dw, dh, ww, wh))
        check(abs(bw / bh - 16 / 9) < 0.01 and abs(dw / dh - 16 / 9) < 0.01, 'both boxes 16:9')
        check(dw == ww and dh < wh, 'the picture as wide as the window, black above and below')
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
