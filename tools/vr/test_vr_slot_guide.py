#!/usr/bin/env python3
"""The body slots' guide without the mouth's disc (2026-11-29: "saques el círculo celeste que aparece al poner las manos
cerca de la boca"), and the whistle still there, against fake_xr with the hand simulator.

Both hands are put at the mouth (cupped, a little below and ahead of the eyes) and both triggers held - the Quest
layout's whistle - then both grips (the other layouts'); the `vr` command gives the game's buttons (the whistle is the
d-pad's down) and the slots the guide shows (slot_guide_mask, 1 << VR_SLOT_...: 2 the right shoulder, 32 the mouth);
fake_xr logs the quads it is given (FAKE_XR_LOG_QUADS=1), and a guide's disc (0.09 or 0.14 m wide) by the mouth is the
circle (this part also tells an older build, without slot_guide_mask: the negative control). Then the right hand goes
over the right shoulder: its disc must still show.

  python tools/vr/test_vr_slot_guide.py --save <scratch save> [--exe build/savagewind] [--out build/vr/slot_guide]
Passes when the hands at the mouth whistle and show no mouth disc, and the shoulder's disc shows.
"""
import argparse
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import re_run  # noqa: E402
import test_vr_game as T  # noqa: E402

DOWN = 1 << 15         # (vr_input_map.h VRB_DOWN: the d-pad's down, the whistle)
MOUTH, RSHOULDER = 1 << 5, 1 << 1
MOUTH_AT = (0.0, 1.60, -0.08)   # (the head at 0 1.7 0 looking along -z: vr_gestures.h VR_G_MOUTH_BELOW, _AHEAD)


def mouth_discs(text):
    """the guide's discs fake_xr was given near the mouth, in its log's text"""
    n = 0
    for x, y, z, w in re.findall(r'quad \d+ space local at (\S+) (\S+) (\S+) size (\S+) \S+', text):
        if abs(float(w) - 0.09) < 1e-3 or abs(float(w) - 0.14) < 1e-3:
            n += math.dist((float(x), float(y), float(z)), MOUTH_AT) < 0.12
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/slot_guide')
    ap.add_argument('--port', type=int, default=7865)
    a = ap.parse_args()
    T.EXE = a.exe
    re_run._next_port = a.port   # (not another test's port: the regression suite may run beside this one)
    sim = handsim.Sim(a.save, a.out, {'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_TRACE_GESTURES': '1',
                                         'FAKE_XR_LOG_QUADS': '1'})
    g, r = sim.game, sim.run
    ok = True

    def vr():
        v = g.cmd('vr', ok=False, timeout=60)
        return int(v.get('controller_buttons', 0) or 0), int(v.get('slot_guide_mask', -1)), v

    def check(c, what):
        nonlocal ok
        ok &= bool(c)
        print('{:4} {}'.format('ok' if c else 'FAIL', what), flush=True)

    try:
        r('pose ahead')
        time.sleep(2)
        _, mask, v = vr()
        print('     slots shown with the hands ahead: {} (-1: this build does not tell)'.format(mask), flush=True)
        log0 = len(T.fake_log(sim.out))
        r('move left -0.03 1.58 -0.13 0 0 0 0.4')
        r('move right 0.03 1.58 -0.13 0 0 0 0.4')
        time.sleep(0.6)
        _, mask, _ = vr()
        check(mask >= 0 and not mask & MOUTH, 'hands at the mouth: no mouth disc (slots shown {})'.format(mask))
        whistled = False
        for press in ('trigger', 'grip'):
            r('{} left 1'.format(press))
            r('{} right 1'.format(press))
            seen, masks = 0, set()
            for _ in range(6):
                time.sleep(0.1)
                b, mask, _ = vr()
                seen |= b
                masks.add(mask)
            r('{} left 0'.format(press))
            r('{} right 0'.format(press))
            time.sleep(0.4)
            w = bool(seen & DOWN)
            whistled |= w
            print('     both {}s at the mouth: {} (buttons seen {:#x}; slots shown {})'.format(
                press, 'whistle' if w else 'no whistle', seen, sorted(masks)), flush=True)
            check(all(m >= 0 and not m & MOUTH for m in masks), 'both {}s held at the mouth: no mouth disc'.format(press))
        check(whistled, 'the hands at the mouth whistle (the d-pad\'s down)')
        n = mouth_discs(T.fake_log(sim.out)[log0:])
        check(n == 0, 'fake_xr given no disc at the mouth while the hands were there ({} quads)'.format(n))
        r('pose ahead')
        time.sleep(0.6)
        r('move right 0.15 1.65 0.12 0 0 0 0.4')
        time.sleep(0.8)
        _, mask, _ = vr()
        check(mask >= 0 and mask & RSHOULDER, 'the right hand over the right shoulder: its disc shows (slots {})'.format(mask))
    finally:
        sim.stop()
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
