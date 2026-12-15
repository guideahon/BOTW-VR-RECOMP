#!/usr/bin/env python3
"""A quick menu does not turn the view (C35, docs/vr/FEATURES.md), against fake_xr with the hand simulator.

The right hand goes over the right shoulder and its grip is held - the weapons' quick menu - then the right stick is
pushed to one side and the other to pick in it, and the grip let go with the stick still pushed (as a player picks an
item). While the menu is up the game's camera turns with the stick too; its whole turn came on closing and the view was
left looking elsewhere (2026-11-24; with --keep-view 0 the view ends 27 degrees off, 2026-12-14). The `vr` command's
view_yaw (the heading the view is drawn with) must end where it was. The same push with no menu open must turn the
view (snap or smooth turn: the positive control, so a stick that did nothing cannot pass).

  python tools/vr/test_vr_quickmenu_view.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/quickmenu]
  --keep-view 0: SAVAGEWIND_VR_KEEP_VIEW=0, the camera's turns put on the view (the negative control: must fail)
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import re_run  # noqa: E402
import test_vr_game as T  # noqa: E402


def turned(a, b):
    return abs((b - a + 180) % 360 - 180)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/quickmenu')
    ap.add_argument('--port', type=int, default=7871)
    ap.add_argument('--keep-view', default='1')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    re_run._next_port = a.port
    env = {'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_TRACE_GESTURES': '1'}
    if a.keep_view == '0':
        env['SAVAGEWIND_VR_KEEP_VIEW'] = '0'
    sim = handsim.Sim(a.save, a.out, env)
    g, r = sim.game, sim.run
    ok = True

    def vr():
        return g.cmd('vr', ok=False, timeout=60)

    def yaw():
        v = vr().get('view_yaw')
        return None if v is None else float(v)

    def check(c, what):
        nonlocal ok
        ok &= bool(c)
        print('{:4} {}'.format('ok' if c else 'FAIL', what), flush=True)

    try:
        r('pose ahead')
        time.sleep(2)
        y0 = yaw()
        check(y0 is not None, 'the build tells the view\'s heading (view_yaw)')
        if y0 is None:
            return 1
        # the menu: the right hand over the right shoulder, its grip held
        r('move right 0.15 1.65 0.12 0 0 0 0.4')
        r('grip right 1')
        time.sleep(1.2)
        opened = str(vr().get('quick_menu', '0')).lower() in ('1', 'true')
        check(opened, 'the grip over the shoulder opens a quick menu')
        for sx in (1, -1, 1):
            r('stick right {} 0'.format(sx))
            time.sleep(0.6)
        # (as a player picks: the grip let go with the stick still on the item, the stick a moment after)
        r('grip right 0')
        r('stick right 0 0')
        r('pose ahead')
        time.sleep(2.0)
        y1 = yaw()
        d_menu = turned(y0, y1)
        print('     view {:.1f} -> {:.1f} deg across the menu'.format(y0, y1), flush=True)
        check(d_menu < 5, 'the view looks where it did after the menu ({:.1f} deg)'.format(d_menu))
        # the positive control: the same push with no menu turns the view
        r('stick right 1 0')
        time.sleep(0.6)
        r('stick right 0 0')
        time.sleep(1.0)
        y2 = yaw()
        d_free = turned(y1, y2)
        print('     view {:.1f} -> {:.1f} deg for the push with no menu'.format(y1, y2), flush=True)
        check(d_free > 15, 'with no menu the stick turns the view ({:.1f} deg)'.format(d_free))
    finally:
        sim.stop()
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
