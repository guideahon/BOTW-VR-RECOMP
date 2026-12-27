#!/usr/bin/env python3
"""The body slots' guide's pictures (BetterVR 1.0.3's guide of the held items; Options > VR > Body slot guide), against
fake_xr with the hand simulator: with a hand over a slot, the game's picture of what is there, ahead of the player.

  python tools/vr/test_vr_slot_pictures.py --save <scratch save> [--exe build/savagewind] [--out build/vr/slot_pictures]
Passes when nothing shows with the hands ahead, a hand over the right shoulder, the left one and the left hip each brings
its own picture (0.11 m, within 30 degrees of straight ahead, on its side), the weapon's is see-through once the
weapon is in the hand, and with the guide off none shows.
"""
import argparse
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

OVER = {'weapon': ('right', 0.15, 1.65, 0.12), 'bow': ('left', -0.15, 1.65, 0.12), 'slate': ('left', -0.20, 1.08, 0.08)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/slot_pictures')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def run(guide, out):
        sim = handsim.Sim(a.save, out, {'SAVAGEWIND_VR_RENDER': 'multiview', 'FAKE_XR_LOG_QUADS': '1',
                                        'SAVAGEWIND_VR_ROOMSCALE': '0', 'SAVAGEWIND_VR_SLOT_GUIDE': guide})
        r = sim.run

        def vr():
            return sim.game.cmd('vr', ok=False, timeout=60)

        def shown():
            b = vr().get('slot_picture_frames', 0)
            time.sleep(0.4)
            return vr().get('slot_picture_frames', 0) > b

        def quads():   # where the pictures were last (the room's metres; the head at 0 1.7 0, looking along -z)
            t = T.fake_log(sim.out)[-40000:]
            q = re.findall(r'space local at (\S+) (\S+) (\S+) size 0\.110 0\.110', t)
            return [float(v) for v in q[-1]] if q else None

        def over(what):
            h, x, y, z = OVER[what]
            r('move %s %g %g %g 0 0 0 0.4' % (h, x, y, z))
            time.sleep(1.2)

        def picture(name):   # the picture as the headset has it: (its pixels, the middle's opacity)
            r('xshot ' + name)
            log = T.fake_log(sim.out)
            tags = re.findall(r'capture (\S*%s\S*quad) 160x160' % name, log)
            if not tags:
                return None, 0
            for root, _, files in os.walk(sim.out):
                if tags[-1] + '.ppm' in files:
                    px = open(os.path.join(root, tags[-1] + '.ppm'), 'rb').read()[-160 * 160 * 3:]
                    al = os.path.join(root, tags[-1] + '_alpha.pgm')
                    al = open(al, 'rb').read()[-160 * 160:] if os.path.exists(al) else b''
                    return px, max(al) if al else 0
            return None, 0

        try:
            r('pose ahead')
            time.sleep(1)
            check(not shown(), '%s: the hands ahead: no picture' % guide)
            if guide == 'off':
                over('weapon')
                check(not shown(), 'off: a hand over the shoulder: no picture')
                return
            got = {}
            for what in OVER:
                over(what)
                s, q = shown(), quads()
                side = 1 if what == 'weapon' else -1
                ang = math.degrees(math.atan2(math.hypot(q[0], q[1] - 1.7), -q[2])) if q else 180
                check(s and q and q[2] < 0 and q[0] * side > 0 and ang < 30,
                      '%s: its picture shown, %.0f degrees from straight ahead' % (what, ang))
                got[what], alpha = picture(what)
                check(got[what] and alpha > 230, '... opaque (%d of 255)' % alpha)
                r('pose ahead')
                time.sleep(0.6)
            pics = [p for p in got.values() if p]
            check(len(set(pics)) == 3, 'three different pictures')
            r('move right 0.15 1.65 0.12 0 0 0 0.4')
            r('tap grip right')
            r('pose ahead')
            time.sleep(1.5)
            held = vr().get('held_right') == 1
            over('weapon')
            _, alpha = picture('taken')
            check(held and 20 < alpha < 150, 'the weapon in the hand: its picture see-through (%d of 255)' % alpha)
            r('pose ahead')
            time.sleep(0.5)
            check(not shown(), 'the hand away again: no picture')
        finally:
            sim.stop()

    run('near', a.out)
    run('off', a.out + '_off')
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
