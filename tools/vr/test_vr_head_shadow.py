#!/usr/bin/env python3
"""Link's head hidden from the eyes but not from the sun in first person (B08, docs/vr/FEATURES.md), against fake_xr in
Stereo at noon, looking down 80 degrees with the sun behind (his shadow ahead): three runs
  new       the default: the head's materials switched out of the views (vr_skel.c head_by_materials)
  shown     SAVAGEWIND_VR_HIDE_HEAD=0: the head drawn (where it shows under the eye: the reference)
  squeezed  SAVAGEWIND_VR_HEAD_SHADOW=0: the head's bones squeezed, as before (his shadow without a head)
Passes when the new run hides the head where the shown run has it (the picture's lower middle like the squeezed run's,
unlike the shown run's), and its shadow keeps the head (more shadow in the picture's upper middle than the squeezed
run's). `vr` head_shapes_hidden counts the shapes switched off. Pictures in <out>_<run>/cap.

  python tools/vr/test_vr_head_shadow.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/head_shadow]
"""
import argparse
import os
import sys
import time

import numpy as np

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
    game, proc, log = re_run.boot(a.save, out, env, ['0 head 0 1.7 0 0 0 0'])
    try:
        game.cmd('time', 'set', '12', ok=False)
        time.sleep(3)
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
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    new, hidden, log_new = run(a, 'new', {})
    shown, _, _ = run(a, 'shown', {'SAVAGEWIND_VR_HIDE_HEAD': '0'})
    sq, _, _ = run(a, 'squeezed', {'SAVAGEWIND_VR_HEAD_SHADOW': '0'})
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    h, w = new.shape[:2]
    low = (slice(int(h * 0.72), h), slice(int(w * 0.3), int(w * 0.7)))      # (under the eye: where the head shows)
    up = (slice(int(h * 0.05), int(h * 0.5)), slice(int(w * 0.25), int(w * 0.75)))   # (his shadow ahead)
    d_shown = np.abs(new[low] - shown[low]).mean()
    d_sq = np.abs(new[low] - sq[low]).mean()
    print('lower middle: new against shown %.1f, against squeezed %.1f (mean level difference)' % (d_shown, d_sq))
    dark = lambda im: float((im[up].mean(axis=2) < 60).mean() * 100)  # noqa: E731
    print('shadow (upper middle, under 60): new %.2f%%, squeezed %.2f%%, shown %.2f%%' % (dark(new), dark(sq), dark(shown)))
    check(hidden > 0, 'the head\'s shapes switched out of the views (%d)' % hidden)
    check('its materials out of the views, its shadow kept' in log_new, "the log says how the head was hidden")
    check(d_shown > 2 * d_sq, 'the head is not drawn under the eye (like the squeezed run, not the shown one)')
    check(dark(new) > dark(sq) + 0.3, 'the shadow keeps the head (more shadow than with the bones squeezed)')
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
