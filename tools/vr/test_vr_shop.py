#!/usr/bin/env python3
"""Buying in a shop in VR (I07), against fake_xr: Kakariko's general store, Link in front of the fire arrows on its
counter, the right controller's A pressed. Twice, checks:
  - A opens the purchase, on the virtual screen (`world_view` false all through it);
  - A through the seller's questions (one, yes) buys: the rupees go down by the price;
  - the world comes back, looking the same way, and the goods can be bought again (the second time).

  python tools/vr/test_vr_shop.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/shop]
                                  [--away]   (the control: the head turned from the goods, must fail)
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

AT = ('1828.2', '222.6', '1040')   # (before the counter, the arrows ahead at 180 degrees)
A = '/user/hand/right/input/a/click'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/shop')
    ap.add_argument('--away', action='store_true')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    live = os.path.join(out, 'fake_xr_live.txt')
    for p in (live, live + '.ack'):
        if os.path.exists(p):
            os.unlink(p)
    head = 'head 0 1.7 0 %d -10 0' % (0 if a.away else 180)
    game, proc, log = re_run.boot(a.save, out, {'FAKE_XR_LIVE': live, 'FAKE_XR_CAPTURE_EVERY': '0', 'SAVAGEWIND_TEST_TIME': '12',
                                                'SAVAGEWIND_VR_ROOMSCALE': '0'}, ['0 head 0 1.7 0 0 0 0'])   # (the head's way at the start is the front)
    seq, ok = [0], True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def send(*lines):
        seq[0] += 1
        with open(live + '.tmp', 'w') as f:
            f.write('seq {}\n{}\n'.format(seq[0], '\n'.join((head,) + lines)))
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

    def press_a():
        send('button %s 1' % A)
        time.sleep(0.15)
        send('button %s 0' % A)

    def vr():
        return game.cmd('vr', ok=False)

    def rupees():
        return game.cmd('rupees', ok=False).get('rupees')

    def shot(name):
        game.cmd('shot', os.path.relpath(os.path.join(out, name + '.png'), T.TREE), ok=False)

    try:
        game.cmd('goto', 'Kakariko', ok=False, timeout=60)
        time.sleep(8)
        game.cmd('teleport', *AT, ok=False, timeout=60)
        time.sleep(3)
        send()
        time.sleep(5)
        for k in (1, 2):
            had, before = rupees(), vr()
            event, screen, presses = '', True, 0
            for presses in range(1, 13):
                press_a()
                until = time.monotonic() + 1.6
                while time.monotonic() < until:
                    st = vr()
                    if st.get('event'):
                        event = st['event']
                        screen &= st.get('world_view') is False
                    time.sleep(0.1)
                if presses == 2:
                    shot('buying%d' % k)
                if (event and not vr().get('event')) or (presses == 3 and not event):
                    break
            time.sleep(2)
            left, after = rupees(), vr()
            shot('after%d' % k)
            print('     purchase %d: event %r, %d presses of A, rupees %s -> %s' % (k, event, presses, had, left), flush=True)
            check(event and screen, 'the purchase, on the virtual screen')
            check(isinstance(had, (int, float)) and isinstance(left, (int, float)) and 0 < had - left <= 100, 'bought: the rupees paid')
            turned = abs(math.remainder(after.get('view_yaw', 0) - before.get('view_yaw', 0), 360))
            check(after.get('world_view') is True and turned < 3, 'the world back, the same way (%.1f off)' % turned)
            if not event:
                break
    finally:
        perf_routes.stop_game(game, proc, log)
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
