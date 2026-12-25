#!/usr/bin/env python3
"""A controller's gyroscope does not turn the view while aiming in VR (2026-12-18), against fake_xr and fake_dsu.py: a
DSU controller swinging 120 deg/s back and forth every 2 s (SAVAGEWIND_DSU=on), the bow drawn as test_vr_bow.py draws
it. The game's motion aiming turned its aiming camera with the gyroscope, and the view built from that camera swung
with it (12.8 to 29.7 degrees within the draw). Passes when the DSU controller connected, the game said it does not aim
with it, and the view's heading (the `vr` command's view_yaw) moves less than --limit degrees while the bow is drawn
and just after.

  python tools/vr/test_vr_gyro_aim.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/gyro_aim]
                                      [--env SAVAGEWIND_VR_GYRO_AIM=1]   (the old behaviour: fails)
"""
import argparse
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
import test_vr_bow as B  # noqa: E402

PORT = 26791


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/gyro_aim')
    ap.add_argument('--limit', type=float, default=4.0, help='degrees the view may move while drawing')
    ap.add_argument('--env', nargs='*', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    dsu = subprocess.Popen([sys.executable, os.path.join(HERE, 'fake_dsu.py'), '--port', str(PORT), '--yaw', '120',
                            '--wave', '2', '--seconds', '900'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    env = {'SAVAGEWIND_DSU': 'on', 'SAVAGEWIND_DSU_ENDPOINT': '127.0.0.1:%d' % PORT}
    env.update(e.split('=', 1) for e in a.env)
    yaws = []
    try:
        game, proc, log = re_run.boot(a.save, out, env, B.script())
        try:
            # (a round of the script draws from +9 s to +12 s of fake_xr's time: sampled by that clock, as test_vr_bow.py.
            # By this PC's, the draw fell out of the window when the boot was slower: no arrow, nothing measured,
            # 2026-12-24)
            now = lambda: game.cmd('vr', ok=False, timeout=30).get('frames', 0) / 90.0  # noqa: E731
            base = (now() // 40 + 1) * 40
            # (the grip at a round's +5 s takes the bow out, or puts it away if a round before took it out: the round
            # measured is the first that looses an arrow)
            for _ in range(3):
                yaws = []
                while now() < base + 8.5:
                    time.sleep(0.1)
                while True:
                    v = game.cmd('vr', ok=False, timeout=30)
                    t = v.get('frames', 0) / 90.0 - base
                    yaws.append((round(t, 1), v.get('view_yaw'), v.get('arrows_aimed')))
                    if t > 14:
                        break
                    time.sleep(0.05)
                if (yaws[-1][2] or 0) > (yaws[0][2] or 0):
                    break
                base += 40
        finally:
            perf_routes.stop_game(game, proc, log)
    finally:
        dsu.kill()
    text = open(os.path.join(out, 'game.log'), 'rb').read().decode('utf-8', 'replace')
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    got = [y for _, y, _ in yaws if y is not None]
    span = max(got) - min(got) if got else None
    shot = [s for _, _, s in yaws if s is not None]
    print('view_yaw while drawing:', ' '.join('%.1f' % y for y in got))
    check('[dsu] connected' in text, 'the DSU controller connected')
    check('gyroscope does not aim' in text, "the game says the gyroscope does not aim in VR")
    check(len(shot) > 1 and shot[-1] > shot[0], 'the bow was drawn and loosed (arrows_aimed %s -> %s)' % (
        shot[0] if shot else '-', shot[-1] if shot else '-'))
    check(span is not None and span < a.limit, 'the view moved %s degrees while drawing (at most %s)' % (
        '%.1f' % span if span is not None else '-', a.limit))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
