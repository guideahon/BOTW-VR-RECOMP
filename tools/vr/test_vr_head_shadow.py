#!/usr/bin/env python3
"""Link's head hidden from the eyes but not from the sun in first person (B08, docs/vr/FEATURES.md), against fake_xr in
Stereo at noon with the weather held clear, looking down 80 degrees with the sun behind (his shadow ahead). One boot;
`vr head` switches the head's hiding live and each way is shot seconds after the last (three boots apart, the grass,
the clouds and Link's idle moved the pictures more than a head does, 2026-12-12 and 2026-12-15):
  materials  the default: the head's materials out of the camera's passes (vr_skel.c head_by_materials)
  shown      the head drawn: where it shows under the eye, and its shadow (the reference)
  squeeze    the head's bones squeezed, as before B08: his shadow without a head (the measure's control)
  again      the default once more: it comes back after being shown (the live switch puts the bytes back and again)
Passes when, in both materials shots, the head is not under the eye (the hair's colours under 0.3% of the picture's
lower middle; over 5% in the shown shot) and the shadow keeps the head: the shadow's top (its highest row in the upper middle,
the picture blurred so the grass's blades drop out) within 40 rows of the shown shot's, where the squeezed shot's must
end over 50 rows lower. Each shot waits for the sun (a cloud left no shadow at all once): up to four tries.
`vr` head_shapes_hidden counts the bytes cleared. Pictures in <out>/cap, deleted after (the numbers are kept).

2026-12-15: B08 had zeroed two draw switches of the head's shapes, the second of which also takes them out of the sun's
pass: the shadow had no head, and the old test (dark pixels counted across three boots) passed by chance.

  python tools/vr/test_vr_head_shadow.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/head_shadow]
  --switches 3: SAVAGEWIND_VR_HEAD_SWITCHES=3, the shape switches as before (the shadow's negative control: must fail)
  --switches 0: nothing hidden (the picture's negative control: must fail)
  --keep: keep the pictures
  --mode multiview: both eyes in one pass (the default: stereo)
"""
import argparse
import os
import sys
import time

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402
from vr_shots import Shots, read_ppm  # noqa: E402

HEAD = 'head 0 1.7 0 0 -80 0'


def picture(cap, tag):
    f = [x for x in sorted(os.listdir(cap)) if x.startswith(tag + '_layer') and x.endswith('_view0.ppm')][0]
    w, h, px = read_ppm(os.path.join(cap, f))
    return np.frombuffer(px[:w * h * 3], np.uint8).reshape(h, w, 3).astype(np.float32)


def shadow_top(im):
    """The shadow's highest row in the picture's upper middle, -1 when there is no shadow (no sun)."""
    h, w = im.shape[:2]
    g = np.asarray(Image.fromarray(im.mean(axis=2).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12)), np.float32)
    up = g[:h // 2, int(w * 0.25):int(w * 0.75)]
    dark = up < 70
    if dark.mean() > 0.6 or dark.mean() < 0.03:   # (all dark: overcast; nothing dark: no shadow)
        return -1
    rows = np.where(dark.sum(axis=1) > 15)[0]
    return int(rows.min()) if len(rows) else -1


def hair_share(im):
    """The share of the picture's lower middle in the hair's colours (orange to red-brown; the tunic's lining is ochre,
    its green more than 0.62 of its red): hidden 0.00%, drawn 11-21%, +0x30's outline 1.0% (2026-12-15). Pixels move
    with Link's idle between shots, so his colour is counted, not compared place by place."""
    h, w = im.shape[:2]
    x = im[int(h * 0.6):, int(w * 0.25):int(w * 0.75)]
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    return float(((r > 60) & (g < 0.62 * r) & (b < 0.45 * r)).mean() * 100)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/head_shadow')
    ap.add_argument('--switches', default='')
    ap.add_argument('--keep', action='store_true')
    ap.add_argument('--mode', default='stereo', choices=('stereo', 'multiview'))
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    sh = Shots(out)
    env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_RENDER=a.mode, SAVAGEWIND_VR_ROOMSCALE='0',
               # (the hour held, not set once: the sun went on and the same shadow's top moved 15 rows between the first
               # shot and the last, when the head is 50 to 80; 2026-12-25)
               SAVAGEWIND_TEST_TIME='12', SAVAGEWIND_TEST_WEATHER='clear')
    if a.switches:
        env['SAVAGEWIND_VR_HEAD_SWITCHES'] = a.switches
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    pics, tops, hidden = {}, {}, 0
    order = [('materials', 'materials'), ('shown', 'shown'), ('squeeze', 'squeeze'), ('again', 'materials')]
    try:
        game.cmd('time', 'set', '12', ok=False)
        game.cmd('weather', 'clear', ok=False)
        time.sleep(10)
        sh.send(HEAD)
        time.sleep(3)
        for tag, mode in order:
            game.cmd('vr', 'head', mode, ok=False)
            time.sleep(1.5)
            for k in range(12):   # (a cloud over the place: four tries were its whole length, 2026-12-27)
                name = '%s%d' % (tag, k)
                if not sh.shot(name, HEAD):
                    continue
                pics[tag] = picture(sh.cap, name)
                tops[tag] = shadow_top(pics[tag])
                if tops[tag] >= 0:   # (the middle of three: Link's idle moves the shadow's top 20 rows; 2026-12-27)
                    more = [tops[tag]]
                    for j in range(2):
                        time.sleep(0.8)
                        if sh.shot('%s_%d' % (name, j), HEAD):
                            more.append(shadow_top(picture(sh.cap, '%s_%d' % (name, j))))
                    more = sorted(t for t in more if t >= 0)
                    tops[tag] = more[len(more) // 2]
                    break
                print('     %s: no sun yet, again' % tag, flush=True)
                time.sleep(2)
                game.cmd('time', 'set', '12', ok=False)
                game.cmd('weather', 'clear', ok=False)
                time.sleep(8)
            if tag == 'materials':
                hidden = T.vr_state(game).get('head_shapes_hidden', 0)
        game.cmd('vr', 'head', 'config', ok=False)
    finally:
        perf_routes.stop_game(game, proc, log)
    log_text = open(os.path.join(out, 'game.log'), errors='replace').read()
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    check(len(pics) == len(order) and min(tops.values()) >= 0,
          'every way shot in the sun (%s)' % ', '.join('%s %d' % kv for kv in tops.items()))
    if len(pics) == len(order):
        check(hidden > 0, 'the head\'s materials out of the views (%d)' % hidden)
        check('its materials out of the views, its shadow kept' in log_text, 'the log says how the head was hidden')
        check(tops['shown'] > 20 and tops['squeeze'] > tops['shown'] + 50,
              'the measure sees the head: the squeezed shadow ends lower than the shown one (the control)')
        hair = {k: hair_share(v) for k, v in pics.items()}
        check(hair['shown'] > 5, 'the shown shot draws the head under the eye (%.2f%% hair; `vr head shown` once left it '
              'hidden)' % hair['shown'])
        for tag in ('materials', 'again'):
            check(hair[tag] < 0.3, '%s: the head not drawn under the eye (%.2f%% hair)' % (tag, hair[tag]))
            check(0 <= tops[tag] < tops['shown'] + 40, '%s: the shadow keeps the head (its top %d, shown %d)'
                  % (tag, tops[tag], tops['shown']))
    if ok and not a.keep:   # (a failure keeps its pictures: one run's head missing from `shown` could not be looked at, 2026-12-27)
        for f in os.listdir(sh.cap):
            if f.endswith(('.ppm', '.pgm')):
                os.unlink(os.path.join(sh.cap, f))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
