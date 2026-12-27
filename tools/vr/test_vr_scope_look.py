#!/usr/bin/env python3
"""The Sheikah Slate's scope opens where the player looks (BetterVR 1.0.3), against fake_xr: the head ahead, at each side
and up, the right stick's click held. Checks, for each way of the head:
  - with the scope up (the virtual screen) it points where the head looked, within 4 degrees;
  - the right stick aims it, up and sideways, and it stays up;
  - the scope put away, the world view is back and looks the same way as before (and as far as the stick
    turned it), within 4 degrees.
And the Camera rune, once: where the head looks.
From both, a tap of the right stick's click opens the inventory and X the map (from the Camera rune its album, one page
from the map, as its prompt says), as in BetterVR 1.0.3, and closed the world is back, looking the same way (the game does it by itself: checked so that the gestures never take it away).
The Camera rune's zoom on the triggers (the d-pad, which nothing gave) and its picture of oneself on Y (X, the right stick
pushed up, which aims it): 2026-12-26.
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
from PIL import Image  # noqa: E402
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402

LOOKS = [(0, 0), (90, 0), (-90, 0), (40, 20), (170, -10)]   # head yaw (+: to the left), pitch (+: up), degrees
STICKS = [(0, 0), (40, 20)]   # ... at which the right stick is pushed too
STICK = '/user/hand/right/input/thumbstick'
RUNES = '/user/hand/left/input/y/click'
CLICK = '/user/hand/right/input/thumbstick/click'
MAP = '/user/hand/left/input/x/click'
TRIGGERS = {1: '/user/hand/right/input/trigger/value', -1: '/user/hand/left/input/trigger/value'}
MENUS = {'scope': [('inventory', CLICK, 0.1, False), ('map', MAP, 0.6, True)],
         'Camera rune': [('inventory', CLICK, 0.1, False), ('album', MAP, 0.6, False)]}


def off(a, b):
    return abs(math.remainder(a - b, 360))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/scope_look')
    ap.add_argument('--part', choices=('all', 'scope', 'rune'), default='all')
    ap.add_argument('--shots', action='store_true', help='pictures of what each menu button opened')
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

    def camera():   # (its angles are told for a tenth of a second after its camera ran: a hitch then gave none, 2026-12-27)
        for _ in range(10):
            c = game.cmd('camera', ok=False)
            if 'aim_yaw' in c:
                break
            time.sleep(0.1)
        return c

    def menus(head, what, open_it, view):
        for name, path, t, is_map in MENUS[what]:
            open_it()
            up, cam = game.cmd('vr', ok=False), camera()
            send(head, 'button %s 1' % path)
            time.sleep(t)
            send(head, 'button %s 0' % path)
            time.sleep(2)
            st = game.cmd('state', ok=False)
            if a.shots:
                game.cmd('shot', os.path.relpath(os.path.join(out, '%s_from_%s.png' % (name, what.replace(' ', '_')))), ok=False)
                time.sleep(0.5)
            check(up.get('world_view') is False and 'aim_yaw' in cam and st.get('game_menu') is True
                  and st.get('game_map') is is_map, 'the %s opens from the %s%s' % (
                      name, what, '' if 'aim_yaw' in cam else ' (which did not come up)'))
            for _ in range(3):
                game.cmd('press', 'b', ok=False)
                time.sleep(1.5)
                after = game.cmd('vr', ok=False)
                if after.get('world_view') is True:
                    break
            check(after.get('world_view') is True and off(after['view_yaw'], view) < 4,
                  'closed: the world, the same way as before (%.1f off)' % off(after.get('view_yaw', 999), view))

    links = []   # (of each picture, where Link stands in his own: the clouds going by are not in it)

    def picture(name):   # the middle of the camera's picture, small
        path = os.path.join(out, name + '.png')
        if os.path.exists(path):
            os.unlink(path)
        game.cmd('shot', os.path.relpath(path), ok=False)
        for _ in range(60):
            time.sleep(0.1)
            try:
                im = Image.open(path).convert('RGB')
                w, h = im.size
                links.append(im.crop((int(w * .42), int(h * .45), int(w * .58), int(h * .85))).resize((48, 48), Image.BOX).tobytes())
                im = im.convert('L')
                return im.crop((w // 4, h // 4, w * 3 // 4, h * 3 // 4)).resize((96, 54), Image.BOX)
            except (OSError, SyntaxError):
                pass
        raise SystemExit('no picture: ' + path)

    def difference(p, q):
        return sum(abs(x - y) for x, y in zip(p.tobytes(), q.tobytes())) / (96 * 54)

    def scope(head):
        send(head, 'button %s 1' % CLICK)
        time.sleep(0.8)
        send(head, 'button %s 0' % CLICK)
        time.sleep(1.5)

    def rune(head):
        game.cmd('press', 'l', ok=False)
        time.sleep(1.5)
        if a.shots:
            game.cmd('shot', os.path.relpath(os.path.join(out, 'rune.png')), ok=False)
            time.sleep(0.5)

    try:
        for yaw, pitch in LOOKS if a.part != 'rune' else ():
            head = 'head 0 1.7 0 %g %g 0' % (yaw, pitch)
            send(head)
            time.sleep(2)
            before = game.cmd('vr', ok=False)
            for v in (1, 0):   # (held past the inventory's tap)
                send(head, 'button %s %d' % (CLICK, v))
                time.sleep(0.8)
            time.sleep(1.5)
            up, cam = game.cmd('vr', ok=False), game.cmd('camera', ok=False)
            for _ in range(10):   # (its angles are told for a tenth of a second after its camera ran: a hitch at the
                if 'aim_yaw' in cam:   # one moment asked gave none, and the test failed with it up, 2026-12-26)
                    break
                time.sleep(0.1)
                cam = game.cmd('camera', ok=False)
            aim = (cam.get('aim_yaw', 999), cam.get('aim_pitch', 999))
            turned = 0   # (what the stick turned it: the game's camera, and so the view, keep it)
            if (yaw, pitch) in STICKS:   # (the right stick aims it: up was a jump, which put it away; sideways snap turning's)
                for axes, k, name in (((0, 1), 1, 'up'), ((0.9, 0), 0, 'to the right')):
                    for _ in range(10):
                        was = game.cmd('camera', ok=False)
                        if 'aim_yaw' in was:
                            break
                        time.sleep(0.1)
                    send(head, 'stick %s %g %g' % (STICK, *axes))
                    time.sleep(0.35)
                    send(head, 'stick %s 0 0' % STICK)
                    time.sleep(0.4)
                    for _ in range(10):   # (no aim for 0.1 s after a stall of the window: asked again, 2026-12-27)
                        now, still = game.cmd('camera', ok=False), game.cmd('vr', ok=False)
                        if 'aim_yaw' in now:
                            break
                        time.sleep(0.1)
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
        head = 'head 0 1.7 0 50 0 0'
        send(head)
        time.sleep(1.5)
        if a.part != 'rune':
            menus(head, 'scope', lambda: scope(head), game.cmd('vr', ok=False)['view_yaw'])
        # the Camera rune, the same: the runes gone through (Y held, the stick a step to the right) until its camera runs
        yaw, pitch, cam = 60, 10, {}
        head = 'head 0 1.7 0 %g %g 0' % (yaw, pitch)
        # (a short push, one rune: held longer the row goes on by itself, two or three at a time, over the Camera's)
        for step in range(9 if a.part != 'scope' else 0):
            send(head)
            time.sleep(1)
            before = game.cmd('vr', ok=False)
            send(head, 'button %s 1' % RUNES)
            time.sleep(1.2)
            send(head, 'button %s 1' % RUNES, 'stick %s %d 0' % (STICK, 1 if step < 6 else -1))
            time.sleep(0.08)
            send(head, 'button %s 1' % RUNES, 'stick %s 0 0' % STICK)
            time.sleep(0.7)
            send(head, 'button %s 0' % RUNES)
            time.sleep(0.8)
            game.cmd('press', 'l', ok=False)
            time.sleep(1.5)
            cam, up = camera(), game.cmd('vr', ok=False)
            game.cmd('press', 'b', ok=False)
            time.sleep(1)
            if 'aim_yaw' in cam and up.get('world_view') is False:
                break
        if a.part != 'scope':
            check('aim_yaw' in cam, 'the Camera rune up (%d steps along the runes)' % (step + 1))
        if a.part != 'scope' and 'aim_yaw' in cam:
            d = off(cam['aim_yaw'], before['view_yaw'] + yaw), cam['aim_pitch'] - pitch
            check(d[0] < 4 and abs(d[1]) < 4, 'the Camera rune where the head looks (%.1f off, %.1f up)' % d)
            rune(head)
            pics = []
            for y in (0, 1, -1):   # as it opens, nearer, back
                if y:
                    send(head, 'value %s 1' % TRIGGERS[y])
                    time.sleep(1.5)
                    send(head, 'value %s 0' % TRIGGERS[y])
                    time.sleep(0.5)
                pics.append(picture('zoom_%d' % len(pics)))
                c = camera()
                check(game.cmd('state', ok=False).get('camera_rune') is True and off(c.get('aim_yaw', 999), cam['aim_yaw']) < 4, 'the Camera rune still up, aimed the same way')
            near, back = difference(pics[0], pics[1]), difference(pics[0], pics[2])
            check(near > 2 * back and near > 8, 'the triggers zoom it (%.1f nearer, %.1f back again)' % (near, back))
            # the picture of oneself: Y, and Y again: ahead. (X in the game: still the Camera's screen, another picture)
            for k, what in enumerate(('of oneself', 'ahead again')):
                send(head, 'button %s 1' % RUNES)
                time.sleep(0.15)
                send(head, 'button %s 0' % RUNES)
                time.sleep(1.5)
                pics.append(picture('selfie_%d' % k))
                st = game.cmd('state', ok=False)
                d = sum(abs(x - y) for x, y in zip(links[-1], links[2])) / len(links[2])   # (pics' order: the third, ahead)
                check(st.get('camera_rune') is True and st.get('game_menu') is False and (d > 30 if k == 0 else d < 22),
                      'Y: the picture %s (%.1f from the one ahead)' % (what, d))
            for _ in range(3):
                game.cmd('press', 'b', ok=False)
                time.sleep(1.5)
                if game.cmd('vr', ok=False).get('world_view') is True:
                    break
            menus(head, 'Camera rune', lambda: rune(head), game.cmd('vr', ok=False)['view_yaw'])
    finally:
        perf_routes.stop_game(game, proc, log)
    for m in re.findall(r'\[vr\] the scope turned [^\n]*', open(os.path.join(out, 'game.log'), errors='replace').read()):
        print('     ' + m)
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
