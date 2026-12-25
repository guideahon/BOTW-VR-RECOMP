#!/usr/bin/env python3
"""A flurry rush by swinging the sword (2026-12-25), against fake_xr: a perfect dodge slows the game and asks for the
attack button, once to start the rush and once for each blow. A swing in the headset hits with the weapon and no longer
presses that button (Swings play Link's attack is off by default), so the rush could only be started with Y.

Link with a melee weapon out locks on to a lone Moblin (the game starts no rush without a target) and hops to the side
(the left stick across, jump). Its blow cannot be timed here, so in the hop the state it would leave (the slow motion's time
and its flag) is written into the player, and the right hand cuts. Passes when the runtime sees the window (`vr` flurry 1), the swing presses the attack (flurry_swings) and the game
starts its rush (flurry 2: the rush's own action set its flag). Then, out of the slow motion, a swing presses nothing.

  python tools/vr/test_vr_flurry.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/flurry]
                                    [--env SAVAGEWIND_VR_FLURRY_SWING=0]   (the negative control: no rush)
"""
import argparse
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402
import test_vr_game as T  # noqa: E402

GUARD = '0.25 1.45 -0.45 0 0 0'
END = '-0.2 0.95 -0.5 0 -120 0'
SLOW, FLAGS, ATTACK, KIND, TARGET = 0x1d74, 0xc40, 0xcf0, 0xd1c, 0xd10
FOE = 132.6, 116.4, 1397.9   # a Moblin with a club, no other within 90 m
START = 2019.5, 137.5, 1680.5   # a quiet field, to draw the weapon in


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/flurry')
    ap.add_argument('--env', nargs='*', default=[])
    ap.add_argument('--slow', type=float, default=90.0, help='the slow motion written, in frames of the game')
    ap.add_argument('--watch', type=float, default=4.0, help='seconds to wait for the rush after the swing starts')
    ap.add_argument('--trace', action='store_true', help='print the state while the swing runs')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    env = {'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_ROOMSCALE': '0', 'SAVAGEWIND_TEST_TIME': '12',
           'SAVAGEWIND_TEST_WEATHER': 'clear'}
    env['SAVAGEWIND_TEST_WARP'] = '%.1f,%.1f,%.1f' % START
    env.update(e.split('=', 1) for e in a.env)
    sim = handsim.Sim(a.save, a.out, env)
    g, r = sim.game, sim.run
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what, flush=True)
        ok &= bool(c)

    def vr():
        return g.cmd('vr', ok=False, timeout=60)

    def rd(at, kind):
        v = g.cmd('mem', 'read', '{:#x}'.format(at), '8' if kind == 'u64' else '4', kind, ok=False)
        return v.get('value.0', v.get('value'))

    def wr(at, kind, v):
        d = g.cmd('mem', 'write', '{:#x}'.format(at), kind, str(v), ok=False)
        return d if isinstance(d, dict) and d.get('error') else None

    def cut():
        r('move right %s 0.12' % END)

    def go():   # to the Moblin, the world loaded
        g.cmd('teleport', FOE[0], FOE[1] + 1.5, FOE[2] + 7.0, ok=False, timeout=60)
        for _ in range(90):
            st = g.cmd('teleport', 'status', ok=False, timeout=60)
            if st.get('state', st.get('status')) in ('done', 'failed', 'idle'):
                break
            time.sleep(0.5)

    def ready():
        r('move right %s 0.6' % GUARD)
        time.sleep(0.5)

    try:
        r('pose ahead left')
        r('draw')
        if vr().get('swing_sensor', -1) == -1:
            r('draw')
        check(vr().get('swing_sensor', -1) != -1, 'a melee weapon in the hand')
        sites = g.cmd('sites', ok=False)
        at = [v for k, v in sites.items() if 'player_info' in k]
        print('     sites', at)
        info = int(str(at[0]), 0) if at else 0
        # (`sites` gives the root's address or the object it points at)
        p = int(str(rd(info + 0x60, 'u64')), 0) if info else 0
        if not 0x7000000000 <= p < 0x8000000000 or not int(str(rd(p + 0xcec, 'u32')), 0) >= 0:
            info = int(str(rd(info, 'u64')), 0)
            p = int(str(rd(info + 0x60, 'u64')), 0)
        print('     player {:#x}'.format(p), flush=True)
        seen, pressed, rush, target, more = 0, 0, False, False, 0
        for k in range(12):
            if vr().get('swing_sensor', -1) == -1:
                r('draw')
            r('move right %s 0.6' % GUARD)
            go()
            # (facing him: he is toward -z of where Link lands. Without it one hop in six to one in two locked on)
            g.cmd('look', '180', '-5', ok=False)
            time.sleep(1.5)
            locked = 0
            for _ in range(40):   # (turning until he is in view; he comes by himself too)
                g.cmd('hold', 'zl', ok=False)
                time.sleep(0.3)
                locked = int(rd(p + TARGET, 'u8'))
                if locked:
                    break
                g.cmd('release', 'all', ok=False)
                g.cmd('stick', 'r', '1', '0', '20', ok=False)
                time.sleep(0.5)
            print('     locked on: {} at {}'.format(locked, g.cmd('pos', ok=False)), flush=True)
            target |= bool(locked)
            if not locked:
                g.cmd('release', 'all', ok=False)
                continue
            v0 = vr()
            g.cmd('stick', 'l', '1', '0', '40', ok=False)
            time.sleep(0.1)
            g.cmd('press', 'x', '6', ok=False)
            time.sleep(0.12)
            wr(p + KIND, 'u8', 1)
            for at_, val in ((SLOW, a.slow), (SLOW + 4, a.slow)):
                e = wr(p + at_, 'f32', val)
                if e:
                    print('     write', e)
            fl = int(str(rd(p + FLAGS, 'u32')), 0)
            wr(p + FLAGS, 'u32', (fl | 0x4000) & ~0x200)
            seen = max(seen, vr().get('flurry', 0))
            t = threading.Thread(target=cut)
            t.start()
            end = time.time() + a.watch
            while time.time() < end:
                v = vr()
                if a.trace:
                    print('       ', ' '.join('{}={}'.format(n, (lambda x: x if k_ == 'f32' else hex(int(x)))(rd(p + o, k_))) for n, o, k_ in (
                        ('slow', SLOW, 'f32'), ('c40', FLAGS, 'u32'), ('c44', 0xc44, 'u32'), ('cec', 0xcec, 'u32'), ('cf0', ATTACK, 'u32'),
                        ('kind', KIND & ~3, 'u32'), ('d10', 0xd10, 'u32'))), 'pressed', v.get('flurry_swings'), flush=True)
                seen = max(seen, v.get('flurry', 0))
                if v.get('flurry') == 2:
                    rush = True
                    break
            t.join()
            if rush:   # another blow of it
                n = vr().get('flurry_swings', 0)
                r('move right %s 0.3' % GUARD)
                if vr().get('flurry') == 2:
                    cut()
                    more = vr().get('flurry_swings', 0) - n
            g.cmd('release', 'all', ok=False)
            v1 = vr()
            pressed = v1.get('flurry_swings', 0) - v0.get('flurry_swings', 0)
            print('     hop {}: flurry seen {}, swings read {}, pressed {}, slow {}'.format(
                k, seen, v1.get('motion_attacks', 0) - v0.get('motion_attacks', 0), pressed, rd(p + SLOW, 'f32')), flush=True)
            if rush and pressed:
                break
            time.sleep(2)
        check(target, 'locked on to an enemy')
        check(seen >= 1, "the perfect dodge's window seen")
        check(pressed >= 1, 'the swing pressed the attack in it (%d)' % pressed)
        check(rush, 'the game started its flurry rush')
        check(more >= 1, 'the next swing gives its next blow (%d)' % more)
        wr(p + SLOW, 'f32', 0)
        time.sleep(3)
        ready()
        v0 = vr()
        cut()
        time.sleep(0.5)
        v1 = vr()
        check(v1.get('motion_attacks', 0) > v0.get('motion_attacks', 0) and v1.get('flurry_swings', 0) == v0.get('flurry_swings', 0),
              'out of the slow motion a swing presses nothing')
    finally:
        sim.stop()
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
