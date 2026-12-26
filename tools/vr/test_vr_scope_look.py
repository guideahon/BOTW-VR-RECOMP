#!/usr/bin/env python3
"""The Sheikah Slate's scope opens where the player looks (BetterVR 1.0.3), against fake_xr: the head ahead, at each side
and up, the right stick's click held. Checks, for each way of the head:
  - with the scope up (the virtual screen) it points where the head looked, within 4 degrees;
  - the right stick aims it, up and sideways, and it stays up;
  - the scope put away, the world view is back and looks the same way as before (and as far as the stick
    turned it), within 4 degrees.
And the Camera rune, once: where the head looks.
Before (SAVAGEWIND_VR_SCOPE_LOOK=0) the scope opened the way the game's camera pointed, whatever the head did.

  python tools/vr/test_vr_scope_look.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/scope_look]
                                        [--env SAVAGEWIND_VR_SCOPE_LOOK=0]   (the control: must fail)
"""
import argparse
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402

LOOKS = [(0, 0), (90, 0), (-90, 0), (40, 20), (170, -10)]   # head yaw (+: to the left), pitch (+: up), degrees
STICKS = [(0, 0), (40, 20)]   # ... at which the right stick is pushed too
STICK = '/user/hand/right/input/thumbstick'
RUNES = '/user/hand/left/input/y/click'
CLICK = '/user/hand/right/input/thumbstick/click'


def off(a, b):
    return abs(math.remainder(a - b, 360))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/scope_look')
    ap.add_argument('--env', action='append', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    live = os.path.join(out, 'fake_xr_live.txt')
    for p in (live, live + '.ack'):
        if os.path.exists(p):
            os.unlink(p)
    env = {'FAKE_XR_LIVE': live, 'FAKE_XR_CAPTURE_EVERY': '0', 'SAVAGEWIND_VR_RENDER': 'multiview', 'SAVAGEWIND_VR_EXPERIMENTAL': '1'}
    env.update(kv.split('=', 1) for kv in a.env)
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    seq, ok = [0], True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def send(*lines):
        seq[0] += 1
        with open(live + '.tmp', 'w') as f:
            f.write('seq {}\n{}\n'.format(seq[0], '\n'.join(lines)))
        os.replace(live + '.tmp', live)
        until = time.monotonic() + 5
        while time.monotonic() < until:
            try:
                with open(live + '.ack') as f:
                    if int(f.read().split()[0]) >= seq[0]:
                        return
            except (OSError, ValueError, IndexError):
                pass
            time.sleep(0.02)

    try:
        for yaw, pitch in LOOKS:
            head = 'head 0 1.7 0 %g %g 0' % (yaw, pitch)
            send(head)
            time.sleep(2)
            before = game.cmd('vr', ok=False)
            for v in (1, 0):   # (held past the inventory's tap)
                send(head, 'button %s %d' % (CLICK, v))
                time.sleep(0.8)
            time.sleep(1.5)
            up, cam = game.cmd('vr', ok=False), game.cmd('camera', ok=False)
            aim = (cam.get('aim_yaw', 999), cam.get('aim_pitch', 999))
            turned = 0   # (what the stick turned it: the game's camera, and so the view, keep it)
            if (yaw, pitch) in STICKS:   # (the right stick aims it: up was a jump, which put it away; sideways snap turning's)
                for axes, k, name in (((0, 1), 1, 'up'), ((0.9, 0), 0, 'to the right')):
                    was = game.cmd('camera', ok=False)
                    send(head, 'stick %s %g %g' % (STICK, *axes))
                    time.sleep(0.35)
                    send(head, 'stick %s 0 0' % STICK)
                    time.sleep(0.4)
                    now, still = game.cmd('camera', ok=False), game.cmd('vr', ok=False)
                    d = (math.remainder(was.get('aim_yaw', 0) - now.get('aim_yaw', 0), 360), now.get('aim_pitch', 0) - was.get('aim_pitch', 0))
                    turned += d[0]
                    check(still.get('world_view') is False and d[k] > 2, 'the right stick %s aims it (%.1f), still up' % (name, d[k]))
            game.cmd('press', 'b', ok=False)
            time.sleep(2.5)
            after = game.cmd('vr', ok=False)
            want = before['view_yaw'] + yaw
            print('     head %4d %3d: view %.1f, scope at %.1f %.1f (the camera behind %.1f %.1f), view after %.1f'
                  % (yaw, pitch, before['view_yaw'], *aim, cam['yaw'], cam['pitch'], after['view_yaw']), flush=True)
            check(before.get('world_view') is True and up.get('world_view') is False, 'the scope up, on the virtual screen')
            check(off(aim[0], want) < 4 and abs(aim[1] - pitch) < 4, 'the scope where the head looks (%.1f off, %.1f up)'
                  % (off(aim[0], want), aim[1] - pitch))
            check(after.get('world_view') is True and off(after['view_yaw'], before['view_yaw'] - turned) < 4,
                  'put away: the world, the same way as before but for the stick (%.1f off)'
                  % off(after['view_yaw'], before['view_yaw'] - turned))
        # the Camera rune, the same: the runes gone through (Y held, the stick a step to the right) until its camera runs
        yaw, pitch, cam = 60, 10, {}
        head = 'head 0 1.7 0 %g %g 0' % (yaw, pitch)
        for _ in range(7):
            send(head)
            time.sleep(1)
            before = game.cmd('vr', ok=False)
            send(head, 'button %s 1' % RUNES)
            time.sleep(1.2)
            send(head, 'button %s 1' % RUNES, 'stick %s 1 0' % STICK)
            time.sleep(0.45)
            send(head, 'button %s 1' % RUNES, 'stick %s 0 0' % STICK)
            time.sleep(0.7)
            send(head, 'button %s 0' % RUNES)
            time.sleep(0.8)
            game.cmd('press', 'l', ok=False)
            time.sleep(1.5)
            cam, up = game.cmd('camera', ok=False), game.cmd('vr', ok=False)
            game.cmd('press', 'b', ok=False)
            time.sleep(1)
            if 'aim_yaw' in cam and up.get('world_view') is False:
                break
        check('aim_yaw' in cam, 'the Camera rune up')
        if 'aim_yaw' in cam:
            d = off(cam['aim_yaw'], before['view_yaw'] + yaw), cam['aim_pitch'] - pitch
            check(d[0] < 4 and abs(d[1]) < 4, 'the Camera rune where the head looks (%.1f off, %.1f up)' % d)
    finally:
        perf_routes.stop_game(game, proc, log)
    for m in re.findall(r'\[vr\] the scope turned [^\n]*', open(os.path.join(out, 'game.log'), errors='replace').read()):
        print('     ' + m)
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
