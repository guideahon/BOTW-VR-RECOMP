#!/usr/bin/env python3
"""An elemental blade swung by hand lets its element out, as in the game's own attacks (A10), against fake_xr: for the
Flameblade and the Thunderblade (each its own boot, from a copy of the save that has it equipped), drawn over the
shoulder, checks:
  - each of two swings spends as much of the blade's charge as an attack of the game's (the attack button) does, once,
    and taking the blade up again slowly nothing;
  - the grass the Flameblade cut is burnt (black blades that were not in the picture before; done before the game's
    attack, which burns it too).
With a magic rod (--items Weapon_Sword_060 Weapon_Sword_048 ...) the same charge checks for its spell, the head turned 40
degrees aside, and the spell leaves where the player looks (within 3 degrees; it left where Link faces).
Pictures <out>/<item>_before.png and _after.png.

  python tools/vr/test_vr_swing_element.py --save <scratch save> [--exe build/native-vr/savagewind]
                  [--out build/vr/swing_element] [--items Weapon_Sword_033 ...] [--off]
--off: SAVAGEWIND_VR_SWING_ELEMENT=0 and SAVAGEWIND_VR_SWING_ROD=0, the control (must fail).
"""
import argparse
import math
import os
import struct
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
from PIL import Image  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
GRIP = '/user/hand/right/input/squeeze/value'
REST = 'hand right 0.25 1.3 -0.4 0 0 0'
RODS = ['Weapon_Sword_%03d' % n for n in (48, 49, 50, 60, 61, 62)]
UP, LOW = (0.4, 1.3, -0.4, 0, 0), (-0.2, 0.6, -0.6, 0, -110)   # (a cut's ends: x y z yaw pitch)


def burnt(out, item, tag):   # % of the ground ahead that is dark and not green (burnt 0.46 to 1.6, never over 0.02 otherwise)
    im = Image.open(os.path.join(out, '%s_%s.png' % (item, tag))).convert('RGB').resize((687, 720))
    px = list(im.crop((240, 400, 440, 700)).getdata())
    light = sorted(max(p) for p in px)[len(px) // 2]
    return 100 * sum(max(p) < 0.5 * light and p[1] - (p[0] + p[2]) / 2 < 0.1 * max(p) for p in px) / len(px)


def blade(a, item, out):
    save = os.path.join(out, item + '_save')
    subprocess.run([sys.executable, os.path.join(HERE, 'save_equip.py'), a.save, save, item], check=True)
    run = os.path.join(out, item)
    os.makedirs(run, exist_ok=True)
    live = os.path.join(run, 'fake_xr_live.txt')
    for p in (live, live + '.ack'):
        if os.path.exists(p):
            os.unlink(p)
    env = {'FAKE_XR_LIVE': live, 'FAKE_XR_CAPTURE_EVERY': '0', 'SAVAGEWIND_TEST_TIME': '12', 'SAVAGEWIND_VR_ROOMSCALE': '0'}
    if a.off:
        env['SAVAGEWIND_VR_SWING_ELEMENT'] = env['SAVAGEWIND_VR_SWING_ROD'] = '0'
    game, proc, log = re_run.boot(save, run, env, ['0 head 0 1.7 0 0 0 0'])
    seq, ok = [0], True
    rod, look = item in RODS, [0, -30]   # (the head's yaw and pitch)

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def send(*lines):
        seq[0] += 1
        with open(live + '.tmp', 'w') as f:
            f.write('seq {}\n{}\n'.format(seq[0], '\n'.join(('head 0 1.7 0 %d %d 0' % tuple(look), 'hand left -0.25 1.0 -0.1 0 0 0') + lines)))
        os.replace(live + '.tmp', live)

    def mem(at, n):
        return bytes.fromhex(game.cmd('mem', 'read', '%#x' % at, str(n)).get('hex', ''))

    def shot(tag):
        game.cmd('shot', os.path.relpath(os.path.join(out, '%s_%s.png' % (item, tag))), ok=False)

    def held():
        return int(game.cmd('vr', ok=False).get('melee_weapon') or '0', 16)

    try:
        weapon = 0
        for _ in range(4):   # (drawn over the shoulder; a grab can miss while Link is still settling)
            send(REST)
            time.sleep(1)
            send('hand right 0.15 1.65 0.12 0 0 0')
            time.sleep(0.6)
            send('value %s 1' % GRIP)
            time.sleep(0.3)
            send('value %s 0' % GRIP)
            time.sleep(0.5)
            send(REST)
            time.sleep(1.5)
            weapon = held()
            if weapon:
                break
        check(weapon, 'the blade is in the hand')
        if not weapon:
            return False
        charge_at = struct.unpack('<Q', mem(weapon + 0xd38, 8))[0]
        check(charge_at, 'it has a charge')
        if not charge_at:
            return False

        if rod:
            look[:] = 40, -10
            send(REST)
            time.sleep(0.5)

        def charge():
            return struct.unpack('<f', mem(charge_at + 0x14, 4))[0]

        def watch(seconds):   # how much charge went at once (it fills again a second after an attack)
            spent, last, until = 0, charge(), time.monotonic() + seconds
            while time.monotonic() < until:
                now = charge()
                spent, last = max(spent, last - now), now
            return spent

        def glide(start):   # from there up to the start of a swing in a second, by small steps
            for i in range(21):
                send('hand right %.3f %.3f %.3f %.1f %.1f 0' % tuple(p + (q - p) * i / 20 for p, q in zip(start, UP)))
                spent = watch(0.05) if not i else max(spent, watch(0.05))
            return max(spent, watch(0.3))

        shot('before')
        spent = []
        for i in range(2):
            back = glide(LOW if i else UP)
            send('hand right -0.2 0.6 -0.6 0 -110 0')   # (fake_xr takes 0.15 s for a hand's way at most)
            spent.append((back, watch(0.7)))
        spent.append((glide(LOW), 0))
        shot('after')
        if rod:
            v = game.cmd('vr', ok=False)
            x, y, z = (v['rod_way_' + n] for n in 'xyz')
            yaw, pitch = math.degrees(math.atan2(x, z)), math.degrees(math.atan2(y, math.hypot(x, z)))
            check(v['rod_aimed'] >= 2 and abs(yaw - look[0]) < 3 and abs(pitch - look[1]) < 3,
                  '%d spells turned to the view: %.1f / %.1f deg, the head at %d / %d' % (v['rod_aimed'], yaw, pitch, *look))
        full = charge()
        game.cmd('press', 'y')
        cost = watch(1.5)
        check(cost > 0, "the game's attack spends %.0f of %.0f" % (cost, full))
        for i, (back, cut) in enumerate(spent[:2]):
            check(abs(cut - cost) < 0.1 * cost, 'swing %d: %.0f spent' % (i + 1, cut))
        check(max(b for b, _ in spent) == 0, 'the blade taken up again slowly: %s spent' % ', '.join('%.0f' % b for b, _ in spent))
        if item == 'Weapon_Sword_033':
            b, c = burnt(out, item, 'before'), burnt(out, item, 'after')
            check(c - b > 0.2, 'the cut grass is burnt: %.2f %% of the ground black, %.2f %% before' % (c, b))
    finally:
        perf_routes.stop_game(game, proc, log)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/swing_element')
    ap.add_argument('--items', nargs='+', default=['Weapon_Sword_033', 'Weapon_Sword_035'])
    ap.add_argument('--off', action='store_true')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    ok = True
    for item in a.items:
        print(item, flush=True)
        ok &= blade(a, item, out)
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
