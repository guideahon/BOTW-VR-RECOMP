#!/usr/bin/env python3
"""(reverse engineering) Boots the game into play (as tools/vr/test_vr_game.py, against fake_xr), then runs control
commands and prints the replies. In a command, {x} {y} {z} are Link's position; `sleep <s>` waits.

  python tools/vr/re_run.py --save <scratch save> "mem find mtx:{x},{y+1},{z},2 300" ...
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_vr_game as T  # noqa: E402
import perf_routes  # noqa: E402

_next_port = 7792


def boot(save, out, env=None, script=None, runtime_json=None):
    global _next_port
    port = _next_port
    _next_port += 1
    targs = argparse.Namespace(save=save, out=out, exe=T.EXE,
                               runtime_json=runtime_json or os.path.join(T.TREE, 'build', 'vr', 'fake_xr.json'), port=port,
                               place='plateau', boot=180.0, settle=8.0, boot_estimate=60.0, capture_every=0,
                               menu_rounds=0)
    os.makedirs(out, exist_ok=True)
    e = {'SAVAGEWIND_VR_STEREO': '0'}
    if 'SAVAGEWIND_VR_RENDER' in (env or {}):
        e.clear()   # (the mode asked for: STEREO=0, Mono, won over it, and three "Multiview" tests ran in Mono, 2026-12-26)
    e.update(env or {})
    game, proc, log = T.launch(targs, out, script or ['0 head 0 1.7 0 0 0 0'], frame_rate=0, extra_env=e)
    try:
        T.ready(targs, game, proc)
    except BaseException:   # (a boot that failed: the game is not left running, it would answer the next test's port)
        perf_routes.stop_game(game, proc, log)
        raise
    return game, proc, log


def probe(game, a, n):
    import struct
    d = game.cmd('mem', 'read', '{:#x}'.format(a), str(8 * n), 'u64', ok=False)
    print('\n== probe {:#x}'.format(a))
    for i in range(n):
        v = int(d.get('value.%d' % i, '0'), 0)
        extra = ''
        if 0x7000000000 <= v < 0x7400000000:
            r = game.cmd('mem', 'read', '{:#x}'.format(v), '32', 'u8', ok=False)
            try:
                b = bytes(int(r['value.%d' % k], 0) for k in range(32))
                magic = b[:4].decode('latin-1') if all(48 <= c < 123 for c in b[:4]) else ''
                fl = struct.unpack('<8f', b)
                extra = '{:4} {}'.format(magic, ' '.join('{:.3g}'.format(x) for x in fl))
            except Exception:
                extra = '(unreadable)'
        print('  +{:#05x} {:#018x} {}'.format(8 * i, v, extra))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', default='build/vr/re')
    ap.add_argument('--env', action='append', default=[])
    ap.add_argument('cmds', nargs='+')
    a = ap.parse_args()
    game, proc, log = boot(a.save, a.out, dict(kv.split('=', 1) for kv in a.env))
    try:
        pos = game.cmd('pos', ok=False)
        x, y, z = pos.get('x', 0), pos.get('y', 0), pos.get('z', 0)
        print('Link at {:.2f} {:.2f} {:.2f}'.format(x, y, z))
        for c in a.cmds:
            c = c.format(x=x, y=y, z=z, **{'y+1': y + 1, 'y+1.5': y + 1.5})
            words = c.split()
            if words[0] == 'sleep':
                time.sleep(float(words[1]))
                continue
            if words[0] == 'probe':   # probe <addr> <qwords>: each qword; a pointer's magic and first floats
                probe(game, int(words[1], 16), int(words[2]))
                continue
            print('\n$ ' + c)
            d = game.cmd(*words, ok=False, timeout=300)
            print(json.dumps(d, indent=None)[:6000])
    finally:
        perf_routes.stop_game(game, proc, log)


if __name__ == '__main__':
    main()
