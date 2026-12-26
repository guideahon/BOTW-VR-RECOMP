#!/usr/bin/env python3
"""A torch in the hand catches fire and gives it (A10), against fake_xr: a copy of the save with a Torch equipped, drawn
over the shoulder; its tip is held in the fire under the pot of Dueling Peaks Stable, then (it stays lit through the
teleport) cut and held down in the Great Plateau's tall grass. Checks:
  - the torch burns when it is held up again: flames at its tip, none before;
  - the grass takes fire: burnt (black) blades ahead that were not there before.
Pictures <out>/*.png.

  python tools/vr/test_vr_torch.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/torch] [--off]
--off: the torch is never brought to the fire (1.5 m from it, held up, its tip is in the flames already), the control
(must fail).
"""
import argparse
import math
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
import test_vr_swing_element as E  # noqa: E402
from PIL import Image  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PLACE, POT = 'Dueling Peaks Stable', 'CookSet_A'
STICK = '/user/hand/left/input/thumbstick'


def flames(path):   # thousandths of the picture about the torch's tip, held up, that are flame orange
    im = Image.open(path).convert('RGB').resize((400, 420))
    px = list(im.crop((160, 120, 240, 200)).getdata())
    return 1000 * sum(r > 235 and 110 < g < 215 and b < 130 and r - b > 120 for r, g, b in px) / len(px)


def black(path):   # % of the tall grass ahead that is dark and no longer green (burnt: 28 to 42, before under 1)
    im = Image.open(path).convert('RGB').resize((600, 630))
    px = list(im.crop((180, 310, 340, 420)).getdata())
    return 100 * sum(max(p) < 170 and p[0] >= p[1] for p in px) / len(px)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/torch')
    ap.add_argument('--off', action='store_true')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    save = out + '_save'
    subprocess.run([sys.executable, os.path.join(HERE, 'save_equip.py'), a.save, save, 'Weapon_Sword_043'], check=True)
    live = os.path.join(out, 'fake_xr_live.txt')
    for p in (live, live + '.ack'):
        if os.path.exists(p):
            os.unlink(p)
    env = {'SAVAGEWIND_VR_LOG_MODELS': POT, 'FAKE_XR_LIVE': live, 'FAKE_XR_CAPTURE_EVERY': '0', 'SAVAGEWIND_VR_ROOMSCALE': '0',
           'SAVAGEWIND_TEST_TIME': '12', 'SAVAGEWIND_TEST_WEATHER': '0'}
    game, proc, log = re_run.boot(save, out, env, ['0 head 0 1.7 0 0 0 0'])
    seq, ok, head = [0], True, ['head 0 1.7 0 0 0 0']

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def send(*lines):
        seq[0] += 1
        with open(live + '.tmp', 'w') as f:
            f.write('seq {}\n{}\n'.format(seq[0], '\n'.join((head[0], 'hand left -0.25 1.0 -0.1 0 0 0') + lines)))
        os.replace(live + '.tmp', live)
        time.sleep(0.05)   # (read every third frame)

    def shot(name):
        path = os.path.join(out, name + '.png')
        game.cmd('shot', os.path.relpath(path, T.TREE), ok=False)
        time.sleep(0.5)
        return path

    def pos():
        p = game.cmd('pos', ok=False)
        return p['x'], p['y'], p['z']

    def to(x, y, z, wait):
        game.cmd('teleport', '%.2f' % x, '%.2f' % y, '%.2f' % z, ok=False, timeout=60)
        time.sleep(wait)

    def pot():
        m = re.findall(r'\[vr-model\] \d+ %s \S+ (\S+) (\S+) (\S+)' % POT,
                       open(os.path.join(out, 'game.log'), errors='replace').read())
        return tuple(map(float, m[-1])) if m else None

    try:
        home = pos()
        game.cmd('goto', PLACE, ok=False, timeout=60)
        for _ in range(40):
            if pot():
                break
            time.sleep(1)
        p = pot()
        if not p:
            raise RuntimeError('%s was not drawn at %s' % (POT, PLACE))
        time.sleep(4)
        to(p[0] - 9, p[1] + 1, p[2], 3)   # (which way the view looks: where the stick walks)
        p0 = pos()
        send('stick %s 0 1' % STICK)
        time.sleep(1.2)
        send('stick %s 0 0' % STICK)
        p1 = pos()
        d = math.hypot(p1[0] - p0[0], p1[2] - p0[2])
        if d < 1:
            raise RuntimeError('the thumbstick did not walk Link (%.2f m)' % d)
        fx, fz = (p1[0] - p0[0]) / d, (p1[2] - p0[2]) / d
        held = 0
        for _ in range(4):   # (drawn over the shoulder; a grab can miss while Link is still settling)
            send(E.REST)
            time.sleep(1)
            send('hand right 0.15 1.65 0.12 0 0 0')
            time.sleep(0.6)
            send('value %s 1' % E.GRIP)
            time.sleep(0.3)
            send('value %s 0' % E.GRIP)
            time.sleep(0.5)
            send(E.REST)
            time.sleep(1.5)
            held = int(game.cmd('vr', ok=False).get('melee_weapon') or '0', 16)
            if held:
                break
        check(held, 'the torch is in the hand')
        head[0] = 'head 0 1.7 0 0 -30 0'
        send(E.REST)
        time.sleep(0.8)
        cold = flames(shot('unlit'))
        if not a.off:
            to(p[0] - 1.5 * fx, p[1] + 0.6, p[2] - 1.5 * fz, 2.5)
            send('hand right 0.05 0.7 -0.7 0 -80 0')
            time.sleep(2.5)
            shot('in_the_fire')
            send(E.REST)
            time.sleep(0.8)
        to(home[0], home[1] + 0.5, home[2], 1)
        for _ in range(40):
            if math.dist(pos(), home) < 3 and game.cmd('vr', ok=False).get('world_view'):
                break
            time.sleep(1)
        time.sleep(6)   # (the grass drawn)
        before = shot('before')
        lit = flames(before)
        check(lit > cold + 20, 'held up, it burns: %.0f thousandths of flame at its tip, %.0f before the fire' % (lit, cold))
        for _ in range(2):
            send('hand right 0.4 1.3 -0.4 0 0 0')
            time.sleep(0.6)
            send('hand right -0.2 0.6 -0.6 0 -110 0')
            time.sleep(0.8)
        send('hand right 0 0.6 -0.6 0 -60 0')
        time.sleep(4)
        send(E.REST)
        time.sleep(1)
        b, c = black(before), black(shot('after'))
        check(c - b > 10, 'the grass took fire: %.2f %% of the ground black, %.2f %% before' % (c, b))
    finally:
        perf_routes.stop_game(game, proc, log)
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
