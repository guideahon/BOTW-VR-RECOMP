#!/usr/bin/env python3
"""The scope opens where the player looks although the game stalls as it opens: its turn was given up after a second
whatever the frames in it, and a stall of 2.3 s left it five frames and 4.5 degrees short (2026-12-27). The game is
stopped (SIGSTOP) for 1.3 s at several moments of its opening, the head to one side and the other.

  python3 tools/vr/test_vr_scope_stall.py --save <scratch save> [--exe ...] [--out build/vr/scope_stall]
"""
import argparse
import math
import os
import signal
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

CLICK = '/user/hand/right/input/thumbstick/click'
AT = (0.05, 0.15, 0.35, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.85)   # (s after the button)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/scope_stall')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    s = handsim.Sim(a.save, a.out, {'SAVAGEWIND_VR_RENDER': 'multiview', 'SAVAGEWIND_VR_ROOMSCALE': '0'})
    ok, none = True, 0
    try:
        pids = [int(p) for p in subprocess.run(['pgrep', '-x', 'savagewind'], capture_output=True, text=True).stdout.split()]
        for i, at in enumerate(AT):
            yaw = 100 if i % 2 else -100
            s.run('head 0 1.7 0 %d 0 0' % yaw)
            time.sleep(1.2)
            want = s.game.cmd('vr', ok=False)['view_yaw'] + yaw
            s.state['r'] = 'button %s 1' % CLICK
            s.push(settle=0)
            time.sleep(at)
            for p in pids:
                os.kill(p, signal.SIGSTOP)
            try:
                time.sleep(1.3)
            finally:
                for p in pids:
                    os.kill(p, signal.SIGCONT)
            time.sleep(0.8)
            s.state['r'] = 'button %s 0' % CLICK
            s.push(settle=0)
            time.sleep(1.5)
            for _ in range(8):   # (its direction is told for a tenth of a second after a frame: a hitch hides it)
                cam = s.game.cmd('camera', ok=False)
                if 'aim_yaw' in cam:
                    break
                time.sleep(0.2)
            if 'aim_yaw' not in cam:   # (the stop took the button's hold: no scope, nothing to say about its place)
                none += 1
                s.game.cmd('shot', os.path.join(a.out, 'none%d.png' % i), ok=False)
                time.sleep(0.5)
                print('       stopped %.2f s after the button: no scope came up' % at, flush=True)
                continue
            d = abs(math.remainder(cam['aim_yaw'] - want, 360))
            good = d < 2
            ok &= good
            print('  %s stopped %.2f s after the button: %s' % (
                'ok  ' if good else 'FAIL', at, 'the scope %.1f degrees off' % d), flush=True)
            s.game.cmd('press', 'b', ok=False)
            time.sleep(1.5)
            v = math.remainder(s.game.cmd('vr', ok=False)['view_yaw'] + yaw - want, 360)
            ok &= abs(v) < 2
            print('  %s   put away: the view %.1f degrees from where it was' % ('ok  ' if abs(v) < 2 else 'FAIL', v), flush=True)
    finally:
        s.stop()
    ok &= none <= len(AT) // 2
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
