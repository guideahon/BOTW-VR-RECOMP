#!/usr/bin/env python3
"""Magnesis: the wrist turns the held object (U08, docs/vr/FEATURES.md; BetterVR's GetMagnesisHeldBodySpin), against
fake_xr with the hand simulator. Link is put a few metres from an iron box on the Great Plateau (Obj_BreakBoxIron near
Oman Au Shrine), Magnesis is chosen and used, the box aimed at by its highlight in the picture (magenta, yellow once
targeted) and grabbed (A, the Quest layout), lifted with the grip held. Then the hand turns 60 degrees about the
vertical: the box must turn with it (its heading, `vr` magnesis_body_yaw, from the held body's Havok transform, over 35
degrees), and with the grip let go the hand turning back must leave it (under 15 degrees).

  python tools/vr/test_vr_magnesis_spin.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/magnesis_spin]
  --no-spin: SAVAGEWIND_VR_MAGNESIS_SPIN=0 (the negative control: must fail)
  --stuck: SAVAGEWIND_VR_SPIN_DRY=1, an object that does not turn: the spin must give up on it (doors, sliding blocks)
  --gone <magnesis|stasis>: the box taken out of the world (Link teleported 1.5 km off) while Magnesis holds it and the hand drives it
    and then aims at it, or stopped by Stasis: the game must play on (Savage Wind #1829, BetterVR 1.0.3's crash)
  --turn <deg>: the hand's turn (default 60)
"""
import argparse
import math
import os
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import re_run  # noqa: E402
import test_vr_game as T  # noqa: E402

BOX = (-704.2, 171.7, 1534.7)
Y = '/user/hand/left/input/y/click'
A = '/user/hand/right/input/a/click'


def turned(a, b):
    return abs((b - a + 180) % 360 - 180)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/magnesis_spin')
    ap.add_argument('--port', type=int, default=7875)
    ap.add_argument('--no-spin', action='store_true')
    ap.add_argument('--turn', type=float, default=60)
    ap.add_argument('--stuck', action='store_true', help='SAVAGEWIND_VR_SPIN_DRY=1: an object that does not turn; the '
                    'spin must give up on it (the watchdog for doors and sliding blocks)')
    ap.add_argument('--gone', choices=('magnesis', 'stasis'))
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    re_run._next_port = a.port
    out = os.path.abspath(a.out)
    env = {'SAVAGEWIND_VR_STEREO': '1'}
    if a.no_spin:
        env['SAVAGEWIND_VR_MAGNESIS_SPIN'] = '0'
    if a.stuck:
        env['SAVAGEWIND_VR_SPIN_DRY'] = '1'
    def session(attempt, xoff):
        nonlocal ok
        sim = handsim.Sim(a.save, out, env)
        g, r = sim.game, sim.run
        ok = True

        def check(c, what):
            nonlocal ok
            ok &= bool(c)
            print('{:4} {}'.format('ok' if c else 'FAIL', what), flush=True)

        def vr():
            return g.cmd('vr', ok=False, timeout=60)

        def rune(right, home=False):   # (the rune menu: that many pushes right, from the rune in use or the row's start; used: L)
            r('button %s 1' % Y)
            time.sleep(1.0)
            for _ in range(6 if home else 0):
                r('stick right -1 0'); time.sleep(0.15); r('stick right 0 0'); time.sleep(0.25)
            for _ in range(right):   # (short ones, a rune each: held for 0.3 s the row goes on by two)
                sim.state['rs'] = 'stick /user/hand/right/input/thumbstick 1 0'; sim.push(settle=0); time.sleep(0.08)
                sim.state['rs'] = 'stick /user/hand/right/input/thumbstick 0 0'; sim.push(settle=0); time.sleep(0.6)
            r('shot rune%d' % right)
            r('button %s 0' % Y); time.sleep(1.5)
            r('button %s 1' % Y); time.sleep(0.15); r('button %s 0' % Y); time.sleep(1.5)

        def vanish(what):   # (Link far off at once: the box's part of the world unloaded; then back by it)
            r('move right 0.35 1.5 -0.35 %.1f %.1f 0 0.1' % (hy + 20, hp))
            g.cmd('teleport', '1811.7', '222', '982.6', ok=False)
            for k in range(8):
                r('move right %.2f 1.5 -0.35 %.1f %.1f 0 0.3' % (0.1 + 0.1 * (k & 3), hy + 10 * (k & 3), hp))
                time.sleep(0.4)
            f0 = vr().get('world_frames', 0)
            time.sleep(1)
            v = vr()
            check(v.get('world_frames', 0) > f0 + 20, '%s, the box gone: the game plays on (%d frames in a second)' % (what, v.get('world_frames', 0) - f0))
            r('shot gone_' + what.split()[0])
            r('button /user/hand/right/input/b/click 1'); time.sleep(0.15); r('button /user/hand/right/input/b/click 0')
            r('grip right 0')
            g.cmd('teleport', '%.2f' % (BOX[0] + xoff), '%.2f' % (BOX[1] + 1.0), '%.2f' % (BOX[2] + 5), ok=False)
            time.sleep(4)
            r('hand right 0.2 1.35 -0.4 %.1f %.1f 0' % (hy, hp))

        try:
            r('pose ahead')
            time.sleep(2)
            g.cmd('teleport', '%.2f' % (BOX[0] + xoff), '%.2f' % (BOX[1] + 1.0), '%.2f' % (BOX[2] + 5), ok=False)
            time.sleep(3)
            rune(2, home=True)   # (Magnesis: two bombs before it)
            cam = g.cmd('camera', ok=False)
            dx, dy, dz = BOX[0] - cam['x'], BOX[1] + 0.3 - cam['y'], BOX[2] - cam['z']
            hy = -(((math.degrees(math.atan2(dx, dz)) - cam['yaw']) + 180) % 360 - 180)
            hp = max(math.degrees(math.atan2(dy, math.hypot(dx, dz))), -60)
            r('head 0 1.66 -0.03 %.1f %.1f 0' % (hy, hp))
            r('hand right 0.2 1.35 -0.4 %.1f %.1f 0' % (hy, hp)); time.sleep(1.5)
            for it in range(6):   # (aimed on the picture: the box's magenta highlight to the middle, yellow when targeted)
                r('shot aim%d' % it); time.sleep(0.8)
                im = np.asarray(Image.open(os.path.join(out, 'aim%d.png' % it)).convert('RGB')).astype(int)
                yel = (im[..., 0] > 200) & (im[..., 1] > 170) & (im[..., 2] < 80)
                mag = (im[..., 0] > 180) & (im[..., 2] > 120) & (im[..., 1] < 110)
                h, w = mag.shape
                if yel.sum() > 300 or mag.sum() < 30:
                    break
                ys, xs = np.nonzero(mag)
                f = w / 2.74
                hy -= math.degrees(math.atan((xs.mean() - w / 2) / f)) * 0.8
                hp -= math.degrees(math.atan((ys.mean() - h / 2) / f)) * 0.8
                r('head 0 1.66 -0.03 %.1f %.1f 0' % (hy, hp))
                r('hand right 0.2 1.35 -0.4 %.1f %.1f 0' % (hy, hp)); time.sleep(1.0)
            if a.gone == 'stasis':   # (the box in the middle, found by Magnesis's own light: B, and Stasis there)
                r('button /user/hand/right/input/b/click 1'); time.sleep(0.15); r('button /user/hand/right/input/b/click 0'); time.sleep(0.8)
                rune(1)
                r('shot aimed_stasis')
            r('button %s 1' % A); time.sleep(0.15); r('button %s 0' % A); time.sleep(1.5)   # (grabbed: A)
            if a.gone == 'stasis':
                r('shot stopped')
                im = np.asarray(Image.open(os.path.join(out, 'stopped.png')).convert('RGB')).astype(int)
                gold = int(((im[..., 0] > 200) & (im[..., 1] > 150) & (im[..., 2] < 110)).sum())
                check(gold > 200, 'the box stopped by Stasis (%d golden pixels)' % gold)
                vanish('Stasis on it')
                return (0 if ok else 1), False
            held = vr().get('magnesis_action', 0)
            check(held, 'Magnesis holds the box')
            if not held:
                return 1, False
            r('grip right 1'); time.sleep(0.3)
            r('move right 0.2 1.6 -0.4 %.1f %.1f 0 0.6' % (hy, hp)); time.sleep(2.0)   # (lifted, the grip held)
            v = vr()
            y0 = v.get('magnesis_body_yaw')
            if a.gone:
                check(y0 is not None, 'the held body found')
                vanish('Magnesis holding it')
                check(not vr().get('magnesis_action', 0), 'nothing held any more')
                rune(0)
                r('shot aimed')
                vanish('Aimed at by Magnesis')
                return (0 if ok else 1), False
            check(y0 is not None, 'the held body found (its heading %s)' % y0)
            if y0 is None:
                return 1, False
            y0 = float(y0)
            r('shot 1_before')
            r('move right 0.2 1.6 -0.4 %.1f %.1f 0 1.0' % (hy + a.turn, hp)); time.sleep(2.5)   # (the hand turned left)
            v = vr()
            y1 = float(v.get('magnesis_body_yaw', y0))
            r('shot 2_turned')
            d1 = turned(y0, y1)
            print('     the box %.1f -> %.1f deg (%.1f) with the hand turned %.0f, spin %.2f rad/s'
                  % (y0, y1, d1, a.turn, float(v.get('magnesis_spin_rate', 0))), flush=True)
            if a.stuck:   # (nothing written: the box stays and the spin gives up within a second)
                log = open(os.path.join(out, 'game.log'), errors='replace').read()
                check(d1 < 5, 'the stuck object did not turn (%.1f deg)' % d1)
                check('does not turn' in log and float(v.get('magnesis_spin_rate', 1)) == 0,
                      'the spin gave up on it (logged; asking %.2f rad/s now)' % float(v.get('magnesis_spin_rate', 1)))
                print('PASS' if ok else 'FAIL', flush=True)
                return (0 if ok else 1), False
            log = open(os.path.join(out, 'game.log'), errors='replace').read()
            if d1 < 5 and 'does not turn' in log and attempt == 0:   # (an object that does not turn was picked: another)
                print('     the object picked does not turn (the spin gave it up): once more from a step aside', flush=True)
                return 1, True
            check(d1 > a.turn * 0.6, 'the box turns with the wrist (%.1f deg)' % d1)
            r('grip right 0')
            trail = []
            for k in range(8):
                time.sleep(0.25)
                trail.append(vr().get('magnesis_body_yaw'))
                if k == 1:
                    r('move right 0.2 1.6 -0.4 %.1f %.1f 0 1.0' % (hy, hp))   # (the grip let go, the hand back)
            print('     after letting go: ' + ' '.join('%.1f' % float(t) if t is not None else '-' for t in trail), flush=True)
            time.sleep(0.5)
            y2 = vr().get('magnesis_body_yaw')
            if y2 is not None:
                d2 = turned(y1, float(y2))
                print('     with the grip let go, the hand back: the box %.1f -> %.1f deg (%.1f)' % (y1, float(y2), d2),
                      flush=True)
                check(d2 < 15 or d1 <= a.turn * 0.6, 'the grip let go, the box stays (%.1f deg)' % d2)
            r('shot 3_after')
        finally:
            sim.stop()

        return (0 if ok else 1), False

    for attempt, xoff in enumerate((0.0, 3.0)):
        ok = True
        rc, again = session(attempt, xoff)
        if not again:
            break
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
