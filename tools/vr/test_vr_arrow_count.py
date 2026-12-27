#!/usr/bin/env python3
"""The arrows left, by the bow hand (BetterVR 1.0.3's 3D arrow counter, our own), against fake_xr with the hand
simulator. Checks:
  - no count with the weapon in the hand; with the bow out (the left shoulder) it is a layer of its own at that hand;
  - an arrow shot takes one off it;
  - the bow put away, it is gone.
And the headset's list of layers with everything in it: the body slots' guide always on, the comfort vignette while the
stick walks, the HUD and the count are more than the six it had room for (written past, 2026-12-26).

  python tools/vr/test_vr_arrow_count.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/arrow_count]
                                         [--env SAVAGEWIND_VR_ARROW_COUNT=0]   (the negative control: must fail)
"""
import argparse
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/arrow_count')
    ap.add_argument('--env', nargs='*', default=[])
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    env = {'SAVAGEWIND_VR_RENDER': 'multiview', 'SAVAGEWIND_VR_EXPERIMENTAL': '1', 'SAVAGEWIND_VR_ROOMSCALE': '0',
           'FAKE_XR_LOG_QUADS': '1', 'SAVAGEWIND_VR_SLOT_GUIDE': 'always', 'SAVAGEWIND_VR_VIGNETTE': 'high'}
    env.update(e.split('=', 1) for e in a.env)
    sim = handsim.Sim(a.save, a.out, env)
    r, ok = sim.run, True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def vr():
        return sim.game.cmd('vr', ok=False, timeout=60)

    def shown():   # (is the count in the headset's frames now?)
        b = vr().get('arrow_count_frames', 0)
        time.sleep(0.4)
        return vr().get('arrow_count_frames', 0) > b

    def shoulder(h):
        x = -0.15 if h == 'left' else 0.15
        r('move %s %g 1.65 0.12 0 0 0 0.4' % (h, x))
        r('tap grip ' + h)
        r('move %s %g 1.35 -0.40 0 0 0 0.4' % (h, 1.4 * x))
        time.sleep(1.5)

    try:
        r('pose ahead')
        for _ in range(3):
            if vr().get('held_right') == 1:
                break
            shoulder('right')
        check(vr().get('held_right') == 1 and not shown(), 'the weapon in the hand: no count')
        for _ in range(3):
            if vr().get('held_left') == 2:
                break
            shoulder('left')
        n = vr().get('arrows_left', -1)
        check(vr().get('held_left') == 2 and n > 0 and shown(), 'the bow out: the count shown, %d' % n)
        r('xshot count')
        g = open(os.path.join(sim.out, 'game.log'), errors='replace').read()
        # (its line read past a table: noise in the log, and at times a crash as the bow first came out; 2026-12-27)
        check('[vr] arrow count swapchain' in g, 'its picture\'s line in the log whole')
        log = open(os.path.join(sim.out, 'fake_xr.log'), errors='replace').read()
        at = re.findall(r'space local at (\S+) (\S+) (\S+) size 0\.080 0\.040', log)
        at = [float(v) for v in at[-1]] if at else [9, 9, 9]
        far = sum((p - q) ** 2 for p, q in zip(at, (-0.21, 1.35, -0.40))) ** 0.5   # (where shoulder() leaves the hand)
        check(far < 0.13, '... beside the bow\'s hand (%.2f m from it)' % far)
        # a shot: drawn with the right hand back, let go
        r('move right -0.05 1.40 -0.28 0 0 0 0.3')
        r('trigger right 1')
        time.sleep(1)
        r('move right 0.12 1.40 0.02 0 0 0 0.5')
        r('xshot drawn')
        r('trigger right 0')
        time.sleep(1.5)
        left = vr().get('arrows_left', -1)
        check(left == n - 1, 'an arrow shot: %d -> %d' % (n, left))
        r('xshot shot')
        r('stick left 0 1')
        time.sleep(1)
        r('stick left 0 0')
        check(shown(), 'walking with the vignette and the slots\' guide on: the count still shown')
        most = max(int(n) for n in re.findall(r'layers (\d+)', open(os.path.join(sim.out, 'fake_xr.log'), errors='replace').read()))
        check(most > 6, '... %d layers in a frame, more than the list once held' % most)
        shoulder('left')
        check(vr().get('held_left') != 2 and not shown(), 'the bow put away: no count')
    finally:
        sim.stop()
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
