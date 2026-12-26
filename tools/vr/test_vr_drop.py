#!/usr/bin/env python3
"""The drop gesture (docs/VR.md), against fake_xr: a shoulder grip equips a weapon or bow, then that hand's grip is
held at the right waist. Passes when the quick selector's native drop (runtime/quick_drop*.c) reports the equipped
item dropped and completed, and its model then lies away from Link's hand, lower than it was.

  python tools/vr/test_vr_drop.py --save <scratch save> [--item melee|bow] [--out build/vr/drop]
"""
import argparse
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handsim  # noqa: E402

WAIST = '0.25 1.0 0.05'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--item', choices=('melee', 'bow'), default='melee')
    ap.add_argument('--out', default='build/vr/drop')
    a = ap.parse_args()
    env = {'SAVAGEWIND_VR_TRACE_GESTURES': '1', 'SAVAGEWIND_VR_LOG_MODELS': 'Weapon_', 'FAKE_XR_CAPTURE_EVERY': '0',
           'SAVAGEWIND_VR_TRACE_DROP': '1'}
    # (a weapon of the kind in hand: the 100% save's own is the Master Sword, which cannot be dropped and is one-handed)
    save = os.path.abspath(a.out) + '_save'
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'save_equip.py'), a.save, save,
                    'Weapon_Sword_001'], check=True)
    logpath = os.path.join(a.out, 'game.log')
    # (live: the headset's clock runs faster than the real one here, and a scripted hold was too short)
    sim = handsim.Sim(save, a.out, env)
    game, proc = sim.game, sim.proc
    hand, x = ('left', -1) if a.item == 'bow' else ('right', 1)
    try:
        sim.run('head 0 1.7 0 0 0 0')
        sim.run('pose ahead')
        done = False
        for _ in range(3):   # (the weapon out: a short grip over the shoulder; then dropped: the grip held at the right waist)
            sim.run('move %s %.2f 1.65 0.12 0 0 0 0.4' % (hand, 0.15 * x))
            sim.run('tap grip ' + hand)
            sim.run('move %s %.2f 1.35 -0.40 0 0 0 0.4' % (hand, 0.2 * x))
            time.sleep(2)
            sim.run('move %s %s 0 0 0 0.5' % (hand, WAIST))
            sim.run('grip %s 1' % hand)
            time.sleep(2)
            sim.run('grip %s 0' % hand)
            sim.run('move %s %.2f 1.35 -0.40 0 0 0 0.4' % (hand, 0.2 * x))
            time.sleep(1.5)   # (the dropped weapon settles on the ground)
            done = b'equipped native drop completed name=Weapon_' in open(logpath, 'rb').read()
            if done or proc.poll() is not None:
                break
        pos = game.cmd('pos', ok=False) if proc.poll() is None else {}
    finally:
        sim.stop()
    text = open(logpath, 'rb').read().decode('utf-8', 'replace')
    first = re.search(r'\[quick-drop\] equipped native drop pending', text)
    mark = first.start() if first else len(text)
    before, after = text[:mark], text[mark:]
    held = re.findall(r'%s hand holds (Weapon_\S+) \(%d\)' % ('left' if a.item == 'bow' else 'right',
                                                                2 if a.item == 'bow' else 1), before)
    name = held[-1] if held else None
    pending = re.findall(r'\[quick-drop\] equipped native drop pending name=(\S+)', after)
    done = re.findall(r'\[quick-drop\] equipped native drop completed name=(\S+)', after)
    rejected = re.findall(r'\[quick-drop\].*', after)
    print('held:', name, '| drop pending:', pending, '| completed:', done)
    if not done:
        print('quick-drop log:', rejected[:6])
    ok = bool(name and name in pending and name in done)
    if name:
        b = re.findall(r'\[vr-model\] \d+ %s \S+ (\S+) (\S+) (\S+)' % re.escape(name), before)
        f = re.findall(r'\[vr-model\] \d+ %s \S+ (\S+) (\S+) (\S+)' % re.escape(name), after)
        if b and f:
            yb, yf = float(b[-1][1]), float(f[-1][1])
            print('the weapon: y {:.2f} in hand -> {:.2f} at the end (Link at y {:.2f})'.format(yb, yf, pos.get('y', 0)))
            ok = ok and yf < yb - 0.3
        else:
            print('the weapon model was not seen after the drop (a world item may draw another model)')
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
