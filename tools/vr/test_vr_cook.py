#!/usr/bin/env python3
"""Cooking in VR (I07), against fake_xr: the pot at Dueling Peaks Stable (CookSet_A), five apples taken in the hands from
the inventory, Link walked up to it with the left thumbstick and the right controller's A pressed. Checks:
  - the inventory is on the virtual screen (`world_view` false) and closing it brings the world back;
  - A at the pot starts the cooking (the event Demo001_0), seen in first person with the view kept still (the log's
    "[vr] event" line) and the world in both eyes all through it (`world_view` true);
  - A goes through the dish's card to the end: no event any more, the world still there.

  python tools/vr/test_vr_cook.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/cook]
                                  [--no-food]   (the control, nothing in the hands: must fail)
                                  [--shots]     (the monitor's picture at each step, <out>/*.png)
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

PLACE, POT = 'Dueling Peaks Stable', 'CookSet_A'
HEAD = 'head 0 1.7 0 0 0 0'
STICK = '/user/hand/left/input/thumbstick'
A = '/user/hand/right/input/a/click'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/cook')
    ap.add_argument('--no-food', action='store_true')
    ap.add_argument('--shots', action='store_true')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    live = os.path.join(out, 'fake_xr_live.txt')
    for p in (live, live + '.ack'):
        if os.path.exists(p):
            os.unlink(p)
    env = {'SAVAGEWIND_VR_LOG_MODELS': POT, 'FAKE_XR_LIVE': live, 'FAKE_XR_CAPTURE_EVERY': '0', 'SAVAGEWIND_VR_ROOMSCALE': '0',
           'SAVAGEWIND_TEST_TIME': '12', 'SAVAGEWIND_TEST_WEATHER': '0'}
    game, proc, log = re_run.boot(a.save, out, env, ['0 ' + HEAD])
    logp = os.path.join(out, 'game.log')
    seq, ok = [0], True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def send(*lines):
        seq[0] += 1
        with open(live + '.tmp', 'w') as f:
            f.write('seq {}\n{}\n'.format(seq[0], '\n'.join((HEAD,) + lines)))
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

    def walk(sec, y):
        send('stick %s 0 %g' % (STICK, y))
        time.sleep(sec)
        send('stick %s 0 0' % STICK)

    def press_a():
        send('button %s 1' % A)
        time.sleep(0.15)
        send('button %s 0' % A)

    def pos():
        p = game.cmd('pos', ok=False)
        return p['x'], p['y'], p['z']

    def shot(name):
        if a.shots:
            game.cmd('shot', os.path.relpath(os.path.join(out, name + '.png'), T.TREE), ok=False)
            time.sleep(0.6)

    def pot():
        m = re.findall(r'\[vr-model\] \d+ %s \S+ (\S+) (\S+) (\S+)' % POT, open(logp, errors='replace').read())
        return tuple(map(float, m[-1])) if m else None

    def to(x, y, z, wait):
        game.cmd('teleport', '%.2f' % x, '%.2f' % y, '%.2f' % z, ok=False, timeout=60)
        time.sleep(wait)

    try:
        game.cmd('goto', PLACE, ok=False, timeout=60)
        for _ in range(40):
            if pot():
                break
            time.sleep(1)
        p = pot()
        if not p:
            raise RuntimeError('%s was not drawn at %s' % (POT, PLACE))
        time.sleep(4)
        # which way the stick walks (the head's way, fixed here)
        to(p[0] - 9, p[1] + 1, p[2], 3)
        p0 = pos()
        walk(1.2, 1.0)
        p1 = pos()
        fx, fz = p1[0] - p0[0], p1[2] - p0[2]
        d = math.hypot(fx, fz)
        if d < 1:
            raise RuntimeError('the thumbstick did not walk Link (%.2f m)' % d)
        fx, fz = fx / d, fz / d
        back = lambda m: to(p[0] - m * fx, p[1] + 0.6, p[2] - m * fz, 2.5)  # noqa: E731
        talk = ''
        for attempt in range(4):
            back(3.0)
            game.cmd('press', 'plus', ok=False)
            time.sleep(2.0)
            in_menu = game.cmd('vr', ok=False).get('world_view')
            if not a.no_food:
                # (to the materials: their first page. Each time: a push lost to a stall left it on another page, nothing
                # held, and every try after it opened there, 2026-12-27)
                for _ in range(8):
                    game.cmd('stick', 'r', '1', '0', '6', ok=False)
                    time.sleep(0.8)
                for _ in range(2):
                    game.cmd('stick', 'l', '1', '0', '4', ok=False)
                    time.sleep(0.4)
                game.cmd('press', 'x', ok=False)   # (hold; then one more for each A)
                time.sleep(0.8)
                for _ in range(5):
                    game.cmd('press', 'a', ok=False)
                    time.sleep(0.4)
            shot('hold%d' % attempt)
            game.cmd('press', 'b', ok=False)
            time.sleep(2.0)
            out_menu = game.cmd('vr', ok=False).get('world_view')
            if not attempt:
                check(in_menu is False and out_menu is True, 'the inventory on the virtual screen, the world after it')
            for step in range(6):
                walk(0.35, 0.5)
                time.sleep(0.5)
                q = pos()
                shot('near%d_%d' % (attempt, step))
                if math.hypot(q[0] - p[0], q[2] - p[2]) < 1.9 + 0.3 * (attempt & 1):
                    break
            press_a()
            for _ in range(16):
                talk = game.cmd('vr', ok=False).get('event') or ''
                if talk:
                    break
                time.sleep(0.2)
            print('     try %d: %.2f m from the pot, event %r' % (attempt, math.hypot(pos()[0] - p[0], pos()[2] - p[2]), talk),
                  flush=True)
            if talk:
                break
        check(talk == 'Demo001_0', 'A at the pot starts the cooking (%r)' % talk)
        if talk:
            seen, over = [], False
            for k in range(40):
                st = game.cmd('vr', ok=False)
                seen.append((st.get('event'), st.get('world_view')))
                shot('cook%02d' % k)
                if not st.get('event') and st.get('world_view') is True:
                    over = True
                    break
                if k > 2:
                    press_a()
                time.sleep(0.7)
            print('     seen', [s for i, s in enumerate(seen) if not i or s != seen[i - 1]])
            text = open(logp, errors='replace').read()
            lines = re.findall(r'\[vr\] event %s(:| on the virtual screen:) ([^\n]*)' % re.escape(talk), text)
            print('     the log:', lines[:2])
            check(bool(lines) and lines[0][1].startswith('first person') and all(w for _, w in seen),
                  'in first person all through, the view kept still')
            check(over, 'A goes through the dish to the end, and the world comes back')
    finally:
        perf_routes.stop_game(game, proc, log)
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
