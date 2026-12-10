#!/usr/bin/env python3
"""Video > Colour and Accessibility > Colour vision reach the headset (S07, docs/vr/FEATURES.md), against fake_xr in
Stereo, the head still: each eye's picture as the headset gets it, taken with fake_xr's `shot`
  base        the defaults
  grey        color_saturation -100 (Video > Colour > Saturation): both eyes grey (their colourfulness at most a
              fifth of base's)
  base2       back to 0: as colourful as base again
  vision      colour_vision tritanopia, strength 100 (Accessibility > Colour vision): both eyes' colour moved from
              base2 by clearly more than base and base2 differ from each other (the world's own change in a few s)
Colourfulness: the mean over the picture of max(r, g, b) - min(r, g, b). Every shot is waited for (fake_xr's ack, then
the file), so a slow frame does not lose one. The pictures are kept in <out>/cap.

  python tools/vr/test_vr_colour.py --save <scratch save> [--out build/vr/colour]
"""
import argparse
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402

HEAD = 'head 0 1.7 0 0 0 0'


def stats(path):
    """(mean r, g, b; mean colourfulness) over a sample of a binary PPM."""
    data = open(path, 'rb').read()
    head = data.split(b'\n', 3)
    w, h = map(int, head[1].split())
    px = head[3]
    n = w * h
    step = max(1, n // 40000) * 3
    s = [0, 0, 0]
    c = 0
    k = 0
    for i in range(0, n * 3 - 2, step):
        r, g, b = px[i], px[i + 1], px[i + 2]
        s[0] += r
        s[1] += g
        s[2] += b
        c += max(r, g, b) - min(r, g, b)
        k += 1
    return [v / k for v in s], c / k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', default='build/vr/colour')
    ap.add_argument('--exe', default=T.EXE)
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    live = os.path.join(out, 'fake_xr_live.txt')
    os.makedirs(out, exist_ok=True)
    for p in (live, live + '.ack'):
        if os.path.exists(p):
            os.unlink(p)
    env = {'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_RENDER': 'stereo', 'SAVAGEWIND_VR_ROOMSCALE': '0',
           'FAKE_XR_LIVE': live, 'FAKE_XR_CAPTURE_EVERY': '0'}
    game, proc, log = re_run.boot(a.save, out, env, ['0 ' + HEAD])
    cap = os.path.join(out, 'cap')
    seq = [0]

    def send(*lines):   # (waits for fake_xr's ack; sent again if none came)
        for _ in range(4):
            seq[0] += 1
            with open(live, 'w') as f:
                f.write('seq {}\n{}\n'.format(seq[0], '\n'.join(lines)))
            until = time.monotonic() + 8
            while time.monotonic() < until:
                try:
                    with open(live + '.ack') as f:
                        if int(f.read().split()[0]) >= seq[0]:
                            return True
                except (OSError, ValueError, IndexError):
                    pass
                time.sleep(0.05)
        return False

    def shot(tag):   # both eyes' pictures of the projection layer, or None
        if os.path.isdir(cap):
            for f in os.listdir(cap):
                if f.startswith(tag + '_'):
                    os.unlink(os.path.join(cap, f))
        send(HEAD, 'shot ' + tag)
        until = time.monotonic() + 20
        while time.monotonic() < until:
            names = os.listdir(cap) if os.path.isdir(cap) else []
            for f in sorted(names):
                m = re.fullmatch(re.escape(tag) + r'_layer(\d+)_view1\.ppm', f)
                if m:
                    left = os.path.join(cap, f.replace('_view1', '_view0'))
                    right = os.path.join(cap, f)
                    time.sleep(0.5)   # (the file written whole)
                    if os.path.exists(left):
                        return stats(left), stats(right)
            time.sleep(0.2)
        return None

    res = {}
    try:
        send(HEAD)
        time.sleep(4)
        res['base'] = shot('base')
        game.cmd('set', 'color_saturation', '-100', ok=False)
        time.sleep(2)
        res['grey'] = shot('grey')
        game.cmd('set', 'color_saturation', '0', ok=False)
        time.sleep(2)
        res['base2'] = shot('base2')
        print('set colour_vision', game.cmd('set', 'colour_vision', '3', ok=False),
              game.cmd('set', 'colour_vision_strength', '100', ok=False))
        time.sleep(2)
        res['vision'] = shot('vision')
        game.cmd('set', 'colour_vision', '0', ok=False)
    finally:
        perf_routes.stop_game(game, proc, log)
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    for k in ('base', 'grey', 'base2', 'vision'):
        v = res.get(k)
        check(v is not None, '%s: both eyes captured' % k)
        if v:
            print('         %-6s left rgb %s colour %.1f | right rgb %s colour %.1f' % (
                k, ' '.join('%.0f' % x for x in v[0][0]), v[0][1], ' '.join('%.0f' % x for x in v[1][0]), v[1][1]))
    if not ok:
        print('FAIL')
        sys.exit(1)

    def dist(p, q):   # how far apart two mean colours are
        return sum(abs(x - y) for x, y in zip(p, q))

    for e, name in ((0, 'left'), (1, 'right')):
        b, g, b2, v = res['base'][e], res['grey'][e], res['base2'][e], res['vision'][e]
        check(b[1] > 4, '%s eye: the base picture has colour (%.1f)' % (name, b[1]))
        check(g[1] <= max(1.5, b[1] / 5), '%s eye: Saturation -100 makes it grey (%.1f against %.1f)' % (name, g[1], b[1]))
        check(b2[1] >= b[1] * 0.6, '%s eye: Saturation 0 brings the colour back (%.1f)' % (name, b2[1]))
        noise = dist(b[0], b2[0])
        moved = dist(b2[0], v[0])
        check(moved > max(6, 3 * noise), '%s eye: Colour vision (tritanopia) changes the colours (%.1f, the world alone '
              '%.1f)' % (name, moved, noise))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
