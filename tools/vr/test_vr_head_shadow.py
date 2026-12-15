#!/usr/bin/env python3
"""Link's head hidden from the eyes but not from the sun in first person (B08, docs/vr/FEATURES.md), against fake_xr in
Stereo at noon, looking down 80 degrees with the sun behind (his shadow ahead): three runs
  new       the default: the head's materials switched out of the views (vr_skel.c head_by_materials)
  shown     SAVAGEWIND_VR_HIDE_HEAD=0: the head drawn (where it shows under the eye: the reference)
  squeezed  SAVAGEWIND_VR_HEAD_SHADOW=0: the head's bones squeezed, as before (his shadow without a head)
Passes when the new run hides the head where the shown run has it (the picture's lower middle like the squeezed run's,
unlike the shown run's; the outline +0x30 alone leaves there in the tunic's colours is too small for a measure across
boots, Link's idle and the light differing more: it was seen in the pictures, 2026-12-15). With
--want-shadow (B08's shadow, still to do) its shadow must keep the head too: the shadow's top (its highest row in the upper middle, the
picture blurred so the grass's blades and its sway between boots drop out) within 50 rows of the shown run's, where the
squeezed run's must end over 50 rows lower (the measure's control). Counting dark pixels there, as before, passed and
failed alike on one build: B08 had zeroed the shadow's switch too and its shadow had no head (2026-12-15).
`vr` head_shapes_hidden counts the shapes switched off. Pictures in <out>_<run>/cap.

  python tools/vr/test_vr_head_shadow.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/head_shadow]
  --want-shadow: the shadow must keep the head (fails today: both switches zeroed, the shadow has no head)
  --switches 1|2|3: the new run's switches (SAVAGEWIND_VR_HEAD_SWITCHES); with 1 the shadow keeps the head (the
  shadow measure's positive control: '(B08 to do: the shadow keeps the head)') and the outline is left under the eye
  (look at <out>_new/cap)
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


def run(a, name, extra):
    out = os.path.abspath(a.out + '_' + name)
    sh = Shots(out)
    env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_RENDER='stereo', SAVAGEWIND_VR_ROOMSCALE='0', **extra)
    if a.warp:
        env['SAVAGEWIND_TEST_WARP'] = a.warp
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    try:
        game.cmd('time', 'set', '12', ok=False)
        game.cmd('weather', 'clear', ok=False)   # (a cloud over the sun in one boot left no shadow to compare)
        time.sleep(10)   # (the sky clears over seconds: 3 s left one run darker than the others)
        sh.send(HEAD)
        time.sleep(3)
        sh.shot('down', HEAD)
        hidden = T.vr_state(game).get('head_shapes_hidden', 0)
    finally:
        perf_routes.stop_game(game, proc, log)
    f = [x for x in sorted(os.listdir(sh.cap)) if x.startswith('down_layer') and x.endswith('_view0.ppm')][0]
    w, h, px = read_ppm(os.path.join(sh.cap, f))
    img = np.frombuffer(px[:w * h * 3], np.uint8).reshape(h, w, 3).astype(np.float32)
    log_text = open(os.path.join(out, 'game.log'), errors='replace').read()
    return img, hidden, log_text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/head_shadow')
    ap.add_argument('--switches', default='')
    ap.add_argument('--want-shadow', action='store_true')
    ap.add_argument('--warp', default='', help='SAVAGEWIND_TEST_WARP x,y,z (default: where the save stands)')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    new, hidden, log_new = run(a, 'new', {'SAVAGEWIND_VR_HEAD_SWITCHES': a.switches} if a.switches else {})
    shown, _, _ = run(a, 'shown', {'SAVAGEWIND_VR_HIDE_HEAD': '0'})
    sq, _, _ = run(a, 'squeezed', {'SAVAGEWIND_VR_HEAD_SHADOW': '0'})
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    h, w = new.shape[:2]
    low = (slice(int(h * 0.72), h), slice(int(w * 0.3), int(w * 0.7)))      # (under the eye: where the head shows)
    d_shown = np.abs(new[low] - shown[low]).mean()
    d_sq = np.abs(new[low] - sq[low]).mean()
    print('lower middle: new against shown %.1f, against squeezed %.1f (mean level difference)' % (d_shown, d_sq))
    def top(im):   # (the shadow's highest row in the upper middle, blurred: the grass's blades and sway smoothed out)
        g = np.asarray(Image.fromarray(im.mean(axis=2).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12)), np.float32)
        dark = g[:h // 2, int(w * 0.25):int(w * 0.75)] < 70
        rows = np.where(dark.sum(axis=1) > 15)[0]
        return int(rows.min()) if len(rows) else -1
    t = {'new': top(new), 'squeezed': top(sq), 'shown': top(shown)}
    print("the shadow's top (its row: smaller is higher): new %(new)d, squeezed %(squeezed)d, shown %(shown)d" % t)
    check(hidden > 0, 'the head\'s shapes switched out of the views (%d)' % hidden)
    check('its materials out of the views' in log_new, "the log says how the head was hidden")
    check(d_shown > 2 * d_sq, 'the head is not drawn under the eye (like the squeezed run, not the shown one: %.1fx)'
          % (d_shown / max(d_sq, 1e-3)))
    check(t['shown'] > 20 and t['squeezed'] > t['shown'] + 50,
          'the measure sees the head: the squeezed shadow ends lower than the shown one (the control)')
    keeps = t['shown'] >= 0 and 0 <= t['new'] < t['shown'] + 50
    if a.want_shadow:
        check(keeps, 'the shadow keeps the head (its top near the shown one\'s)')
    else:
        print('  (B08 to do: the shadow %s the head)' % ('keeps' if keeps else 'has not got'))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
