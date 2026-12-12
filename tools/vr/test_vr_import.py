#!/usr/bin/env python3
"""A Wii U (Cemu) save imported and played in the headset (S10, docs/vr/FEATURES.md): the test save converted to the Wii U's
format and back (tools/botw_save_convert.py, from the game's own Bootup.pack; the in-game import does the Wii U ->
Switch step byte for byte as this tool), then booted in VR against fake_xr next to the original. Passes when the
imported one plays (the headset gets the world: `vr` world_view, world frames) and holds the same game: every slot's
game_data.sav has the original's flags with the same values (read as the converter reads them), and the same slots.

  python tools/vr/test_vr_import.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/import]
"""
import argparse
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402

BOOTUP = os.path.join(T.TREE, 'extracted', 'romfs', 'Pack', 'Bootup.pack')


def play(save, out):
    game, proc, log = re_run.boot(save, out, {'SAVAGEWIND_VR_STEREO': '1', 'FAKE_XR_CAPTURE_EVERY': '0'},
                                  ['0 head 0 1.7 0 0 0 0'])
    try:
        rupees = None
        for _ in range(30):   # (the wallet is found by a background thread: a few seconds)
            r = game.cmd('rupees', ok=False)
            v = r.get('rupees', r.get('wallet', r.get('count'))) if isinstance(r, dict) else None
            if isinstance(v, (int, float)) and v >= 0:
                rupees = int(v)
                break
            time.sleep(1)
        v1 = T.vr_state(game)
        time.sleep(2)
        v2 = T.vr_state(game)
        return rupees, v2.get('world_view'), v2.get('world_frames', 0) - v1.get('world_frames', 0), r
    finally:
        perf_routes.stop_game(game, proc, log)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/import')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    wiiu, back = os.path.join(out, 'wiiu'), os.path.join(out, 'imported', 'save_0')
    for d in (wiiu, os.path.join(out, 'imported')):
        shutil.rmtree(d, ignore_errors=True)
    conv = os.path.join(HERE, '..', 'botw_save_convert.py')
    for src, dst, to in ((os.path.join(a.save, 'save_0'), wiiu, 'wiiu'), (wiiu, back, 'switch')):
        p = subprocess.run([sys.executable, conv, '--src', src, '--dst', dst, '--to', to, '--bootup', BOOTUP],
                           capture_output=True, text=True)
        print('to %s: %s' % (to, (p.stdout.strip().splitlines() or ['?'])[-1]))
        if p.returncode:
            print(p.stderr[-800:])
            print('FAIL')
            sys.exit(1)
    o = play(a.save, os.path.join(out, 'run_original'))
    i = play(os.path.join(out, 'imported'), os.path.join(out, 'run_imported'))
    print('original: world view %s, %d world frames in 2 s' % (o[1], o[2]))
    print('imported: world view %s, %d world frames in 2 s' % (i[1], i[2]))
    slots = lambda d: sorted(x for x in os.listdir(d) if x.isdigit())  # noqa: E731
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    check(i[1] is True and i[2] > 50, 'the imported save plays in the headset')
    sys.path.insert(0, os.path.join(HERE, '..'))
    from botw_save_convert import read_entries
    same = 0
    for sl in slots(back):
        _, _, eo = read_entries(open(os.path.join(a.save, 'save_0', sl, 'game_data.sav'), 'rb').read())
        _, _, ei = read_entries(open(os.path.join(back, sl, 'game_data.sav'), 'rb').read())
        # (the test save is an older revision than this game's: the converter writes this revision's flag list, the
        # new flags at their defaults; every flag both have must hold the same value)
        same += all(eo[h] == ei[h] for h in set(eo) & set(ei)) and set(eo) <= set(ei)
    check(same == len(slots(back)), 'every slot\'s flags the same as the original\'s (%d of %d)' % (same, len(slots(back))))
    check(slots(back) == slots(os.path.join(a.save, 'save_0')), 'the same slots (%s)' % ','.join(slots(back)))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
