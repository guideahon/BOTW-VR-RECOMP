#!/usr/bin/env python3
"""A mod's code patches in VR (STATUS section 3, "which mods break VR"). SWMM+ turns a mod's .pchtxt / .ips into
savagewind-code/<mod>/patches.txt in the folder it deploys (runtime/codemods.c), and each function a patch changes is
translated again with it (tools/gen.py generate_patched). VR's own changes to the game's code are hook sites inside
those functions (tools/patches.py): this checks that a mod patching the function an arrow is shot in (main+0x931364,
the site arrow_aim at +0x22c) leaves the bow aimed by the hand.

The mod rewrites one instruction of that function with itself, so the game is the same and only the path differs: the
function runs from the mod's library. Then test_vr_bow.py runs with it, and the log has to show the function built and
run with the mod's change.

--site: the change goes on the hook site's own instruction instead: Savage Wind's change stays there and the mod's is
left out (no function runs from the mod's library), the bow still aimed by the hand.
Negative control: --env SAVAGEWIND_CODEMODS_NO_SITES=1 translates the changed function without the hook sites (the
bug this guards against): the arrow flies where the head looks and this fails."""
import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import nso  # noqa: E402

FN = 0x931364     # the arrow's shoot step (tools/patches.py _arrow_aim)
SITE = 0x931590   # arrow_aim (tools/game_sites.py)
INSIDE = 0x931370  # an instruction of the same function, away from the site


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default='build/native-vr/savagewind')
    ap.add_argument('--out', default='build/vr/mod_code')
    ap.add_argument('--site', action='store_true', help="change the hook site's own instruction")
    ap.add_argument('--no-mod', action='store_true')
    ap.add_argument('--env', action='append', default=[], help='NAME=VALUE for the game')
    a = ap.parse_args()
    root = os.path.abspath(os.path.join(HERE, '..', '..'))
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    main_nso = nso.Nso(os.path.join(root, 'extracted', 'exefs', 'main'))
    off = SITE if a.site else INSIDE
    word = main_nso.u32(off)
    overlay = os.path.join(out, 'overlay')
    code = os.path.join(overlay, 'savagewind-code', 'vrtest-same-code')
    os.makedirs(code, exist_ok=True)
    with open(os.path.join(code, 'patches.txt'), 'w') as f:
        f.write('%s %x %s\n' % (main_nso.build_id, off, word.to_bytes(4, 'little').hex()))
    with open(os.path.join(overlay, 'savagewind-mods.txt'), 'w') as f:
        f.write('# deployed by tools/vr/test_vr_mod_code.py\nvrtest-same-code\n')
    env = dict(os.environ)
    env.pop('SAVAGEWIND_NO_CODE_MODS', None)   # (regress.py sets it for the other cases: this one never passed there)
    if not a.no_mod:
        env['SAVAGEWIND_ROMFS_OVERLAY'] = overlay
    for kv in a.env:
        k, v = kv.split('=', 1)
        env[k] = v
    # the libraries built for the patched functions are kept in <data root>/cache/codemods by their changes, not by
    # how they were built: this run's are removed after it, so a run with --env SAVAGEWIND_CODEMODS_NO_SITES=1 builds
    # its own and never leaves one for the next (an interrupted run's: delete cache/codemods)
    cache = os.path.join(root, 'cache', 'codemods')
    had = set(os.listdir(cache)) if os.path.isdir(cache) else set()
    bow_out = os.path.join(out, 'bow')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'test_vr_bow.py'), '--save', a.save, '--exe', a.exe,
                        '--out', bow_out], env=env, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True)
    print(r.stdout[-3000:])
    for f in set(os.listdir(cache)) - had if os.path.isdir(cache) else ():
        if f.startswith('patch-main-'):
            os.remove(os.path.join(cache, f))
    text = open(os.path.join(bow_out, 'game.log'), errors='replace').read()
    ok = r.returncode == 0
    print('bow test with the mod:', 'PASS' if ok else 'FAIL')
    if not a.no_mod:
        got = re.search(r'\[codemods\] vrtest-same-code: (\d+) changes', text)
        ran = re.search(r'\[codemods\] main: (\d+) functions run with the mods\' changes', text)
        print('mod read:', got.group(0) if got else None)
        print('functions run from the mod library:', ran.group(0) if ran else None)
        left = re.search(r"\[codemods\] the mods' changes to main are left out[^\n]*", text)
        if left:
            print(left.group(0))
        ok = ok and bool(got) and got.group(1) == '1' and bool(ran) and (int(ran.group(1)) == 0 if a.site else int(ran.group(1)) >= 1)
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
