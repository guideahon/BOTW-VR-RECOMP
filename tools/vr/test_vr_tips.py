#!/usr/bin/env python3
"""BOTW VR's loading tips (2026-11-29: "podríamos cambiar los mensajes ingame de carga por instrucciones específicas del
juego en VR"), against fake_xr: the game's loading tips (Tips/*.msbt in Pack/Bootup_<language>.pack) become the
headset's controls and gestures, in the game's text language (runtime/services/fs.c vr_tips_patch, runtime/ui/vr_tips.mm).

The game is started in VR with --lang as its text language and the patched pack written out
(SAVAGEWIND_VR_TIPS_DUMP); that pack is read back: every tip of the loading tables (all but the game-over ones; the
notices' "Motion controls" is the first load's tip) must be one of BOTW VR's (its title starting with the language's
"VR"), each body at most --lines lines, and the game-over tips the game's own. The first load's screen (the save
continued at boot) is taken with the `shot` command while the game boots, <out>/loading.png, to look at.

  python tools/vr/test_vr_tips.py --save <scratch save> [--exe build/savagewind] [--out build/vr/tips] [--lang USes]
        [--env K=V ...]
Passes when the log says the tips were replaced and the pack read back is as above. SAVAGEWIND_VR_TIPS=0 (--env): the
game's tips (the negative control: fails).
"""
import argparse
import os
import re
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import perf_routes  # noqa: E402
import swctl  # noqa: E402
import test_vr_game as T  # noqa: E402
from botw_save_convert import sarc_files, yaz0_decompress  # noqa: E402

PREFIX = {'USes': 'RV', 'EUes': 'RV'}   # (the tips' titles: "VR: ...", in Spanish "RV: ...")
SEP = '\x0e\x00\x04\x00'                # (a tip's title ends here)


def texts(d):
    """the TXT2 strings of an MSBT, raw (control tags kept)"""
    nsec, = struct.unpack_from('<H', d, 0xE)
    o, sec = 0x20, {}
    for _ in range(nsec):
        size, = struct.unpack_from('<I', d, o + 4)
        sec[d[o:o + 4]] = d[o + 16:o + 16 + size]
        o = (o + 16 + size + 15) & ~15
    txt = sec[b'TXT2']
    n, = struct.unpack_from('<I', txt, 0)
    out = []
    for i in range(n):
        s, = struct.unpack_from('<I', txt, 4 + 4 * i)
        e = struct.unpack_from('<I', txt, 8 + 4 * i)[0] if i + 1 < n else len(txt)
        out.append(txt[s:e].decode('utf-16le'))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/tips')
    ap.add_argument('--lang', default='USes', help='the game\'s text language (a Pack/Bootup_<it>.pack)')
    ap.add_argument('--lines', type=int, default=3, help='at most this many lines a tip (the game\'s own have 3)')
    ap.add_argument('--port', type=int, default=7868)
    ap.add_argument('--env', nargs='*', default=[])
    a = ap.parse_args()
    T.EXE = a.exe
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    dump = os.path.join(out, 'Bootup_{}.pack'.format(a.lang))
    if os.path.exists(dump):
        os.unlink(dump)
    for f in os.listdir(out):
        if f.startswith('boot_') or f == 'loading.png':
            os.unlink(os.path.join(out, f))
    env = {'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_TIPS_DUMP': dump}
    for kv in a.env:
        k, v = kv.split('=', 1)
        env[k] = v
    os.environ['SAVAGEWIND_TEST_SETTINGS'] = 'text_language = {}'.format(a.lang)
    ok = True

    def check(c, what):
        nonlocal ok
        ok &= bool(c)
        print('{:4} {}'.format('ok' if c else 'FAIL', what), flush=True)

    # the boot, with the window's picture taken every second until play: the save's load shows a tip
    targs = argparse.Namespace(save=a.save, out=out, exe=T.EXE, port=a.port, place='plateau', boot=180.0, settle=8.0,
                               boot_estimate=60.0, capture_every=0, menu_rounds=0,
                               runtime_json=os.path.join(T.TREE, 'build', 'vr', 'fake_xr.json'))
    game, proc, log = T.launch(targs, out, ['0 head 0 1.7 0 0 0 0'], frame_rate=0, extra_env=env)
    shots = []
    try:
        t0 = time.monotonic()
        while time.monotonic() - t0 < 120:
            try:
                if not getattr(game, 'conn', None):
                    game.conn = swctl.connect('127.0.0.1', a.port, 2, 2)
                p = os.path.join(out, 'boot_{:03}.png'.format(len(shots)))
                game.cmd('shot', os.path.relpath(p, T.TREE), ok=False, timeout=10)
                shots.append(p)
                if game.cmd('vr', ok=False, timeout=10).get('first_person') in (True, 'true', 1):
                    break
            except Exception:   # (not up yet)
                game.conn = None
            time.sleep(1.0)
    finally:
        perf_routes.stop_game(game, proc, log)
    text = open(os.path.join(out, 'game.log'), encoding='utf-8', errors='replace').read()
    m = re.search(r'\[fs\] VR tips: (\d+) of the game\'s tips in (\d+) tables of (\S+) are BOTW VR\'s .*', text)
    check(m, 'the log: {}'.format(m.group(0) if m else 'no "[fs] VR tips" line'))
    check(os.path.exists(dump), 'the patched pack written out ({})'.format(dump))
    if m and os.path.exists(dump):
        pack = sarc_files(open(dump, 'rb').read())
        msgs = sarc_files(yaz0_decompress(pack['Message/Msg_{}.product.ssarc'.format(a.lang)]))
        orig = sarc_files(yaz0_decompress(sarc_files(open(os.path.join(T.TREE, 'extracted', 'romfs', 'Pack',
            'Bootup_{}.pack'.format(a.lang)), 'rb').read())['Message/Msg_{}.product.ssarc'.format(a.lang)]))
        prefix = PREFIX.get(a.lang, 'VR')
        n = vr = longest = 0
        titles = set()
        for name in sorted(msgs):
            if not name.startswith('Tips/'):
                continue
            mine, theirs = texts(msgs[name]), texts(orig[name])
            if 'GameOver' in name:
                check(mine == theirs, '{}: the game\'s own ({} messages)'.format(name, len(mine)))
                continue
            for t in mine:
                if SEP not in t:
                    continue
                n += 1
                title, body = t.split(SEP, 1)
                vr += title.startswith(prefix)
                titles.add(title)
                longest = max(longest, body.rstrip('\0').count('\n') + 1)
        check(n and vr == n, 'loading tips that are BOTW VR\'s: {} of {} ({} different)'.format(vr, n, len(titles)))
        check(longest <= a.lines, 'the longest tip: {} lines (at most {})'.format(longest, a.lines))
        print('     e.g.', repr(sorted(titles)[:3]))
        size = sum(len(v) for v in msgs.values())
        print('     message archive: {} files, {} bytes of data'.format(len(msgs), size))
    # the load's screen: the picture with the most of the tip panel's black under its light top (the first load's)
    best = None
    try:
        from PIL import Image
        for p in shots:
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert('L').resize((64, 36))
            px = list(im.getdata())
            top, low = sum(px[:64 * 12]) / (64 * 12), sum(px[64 * 14:]) / (64 * 22)
            score = top - low
            if best is None or score > best[0]:
                best = (score, p)
    except ImportError:
        pass
    if best:
        os.replace(best[1], os.path.join(out, 'loading.png'))
    for p in shots:
        if os.path.exists(p):
            os.unlink(p)
    if os.path.exists(dump) and not os.environ.get('KEEP_CAPTURES'):
        os.unlink(dump)
    print('the first load\'s screen:', os.path.join(out, 'loading.png') if best else 'not taken')
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
