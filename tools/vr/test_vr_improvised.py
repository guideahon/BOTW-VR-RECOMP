#!/usr/bin/env python3
"""Torches and branches as weapons (B07, docs/vr/FEATURES.md), against fake_xr: a copy of the save with a Torch
(Weapon_Sword_043) or a Tree Branch (Weapon_Sword_044) equipped (save_equip.py), then test_vr_swing_hits.py's run - the
right shoulder grip takes it out, the right controller cuts fast and goes back slowly, the game's attack not pressed.
Passes, for each, when the right hand is seen holding it (the log's "right hand holds <name>") and its attack sensor is
on during the cut and off before and after it: the improvised weapon swings and hits as a sword does.

  python tools/vr/test_vr_improvised.py --save <scratch save> [--out build/vr/improvised]   (SAVAGEWIND_TEST_EXE: the build)
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_vr_swing_hits as S  # noqa: E402

ITEMS = (('Weapon_Sword_043', 'Torch'), ('Weapon_Sword_044', 'Tree Branch'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', default='build/vr/improvised')
    a = ap.parse_args()
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    for item, name in ITEMS:
        save = os.path.abspath('%s_%s_save' % (a.out, item))
        subprocess.run([sys.executable, os.path.join(HERE, 'save_equip.py'), a.save, save, item], check=True,
                       capture_output=True)
        out = os.path.abspath('%s_%s' % (a.out, item))
        r = S.run(save, out, True)
        log = open(os.path.join(out, 'game.log'), errors='replace').read()
        held = 'right hand holds %s' % item in log
        print('%s (%s): held %s, swing_hits %s, sensor before %s, during the cut %s, after %s' % (
            name, item, held, r['swing_hits'], sorted(set(r['before'])), r['cut'], sorted(set(r['after']))))
        check(held, '%s: in the right hand' % name)
        check(r['swing_hits'] >= 1 and 1 in r['cut'], '%s: the cut turns its attack sensor on' % name)
        check(r['before'] and 1 not in r['before'] and r['after'] and 1 not in r['after'],
              '%s: the sensor off before and after the cut' % name)
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
