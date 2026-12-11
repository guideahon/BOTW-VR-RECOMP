#!/usr/bin/env python3
"""Video settings in the headset (docs/vr/FEATURES.md V09, V17, S02), against fake_xr in Stereo, the head still, each
change made live through the control `set` (as the Options page stores it):
  V09 render_scale 150     the 3D scene drawn at 1.5 times the final image's size (`vr` scene_per_mille 1500; the
                           default 1000)
  V17 upscaler sgsr + render_scale 75   the scene smaller than 0.75 (75% divided by the upscaler's mode) and brought
                           up by Snapdragon GSR (" sgsr1" in the log's [post] scene line), both eyes alike
  S02 graphics_preset Potato, then Savage   each taken (the reply's render scale, upscaler, anti-aliasing), the scene
                           at most half the image's size with Potato (50%, Dynamic) and at Savage's own render scale (150% to 0.7.0, 100% from 0.7.1)
The pictures' sharpness (mean difference between neighbours) is printed, not judged: supersampling lowers it (less
aliasing) and Potato's sharpening raises it.
Every step: the eyes keep getting pictures (world frames go on), both eyes captured (fake_xr `shot`, tools/vr/vr_shots.py).
The pictures are kept in <out>/cap.

  python tools/vr/test_vr_video.py --save <scratch save> [--out build/vr/video] [--exe build/native-vr/savagewind]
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
from vr_shots import Shots  # noqa: E402

HEAD = 'head 0 1.7 0 0 0 0'
POST = re.compile(r'\[post\] scene (\d+)x(\d+)([^-]*)-> (\d+)x(\d+)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', default='build/vr/video')
    ap.add_argument('--exe', default=T.EXE)
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    sh = Shots(out)
    env = dict(sh.env(), SAVAGEWIND_VR_STEREO='1', SAVAGEWIND_VR_RENDER='stereo', SAVAGEWIND_VR_ROOMSCALE='0')
    game, proc, log = re_run.boot(a.save, out, env, ['0 ' + HEAD])
    glog = os.path.join(out, 'game.log')

    def post():   # the last [post] scene line: (scene w, h, flags, out w, h)
        m = POST.findall(open(glog, errors='replace').read())
        return (int(m[-1][0]), int(m[-1][1]), m[-1][2], int(m[-1][3]), int(m[-1][4])) if m else None

    def frames():
        v1 = T.vr_state(game).get('world_frames', 0)
        time.sleep(1)
        return T.vr_state(game).get('world_frames', 0) - v1

    steps = []   # (name, reply, post line, world frames a second, shot)

    def step(name, *sets):
        replies = []
        for k, v in sets:
            replies.append(game.cmd('set', k, v, ok=False))
        time.sleep(4)
        pm = T.vr_state(game).get('scene_per_mille', 0)
        steps.append((name, replies, post(), frames(), sh.shot(name, HEAD), pm))
        print(name, replies, steps[-1][2], 'scene %d/1000,' % pm, '%d world frames/s' % steps[-1][3])

    try:
        sh.send(HEAD)
        time.sleep(4)
        step('base')
        step('scale150', ('render_scale', '150'))
        step('gsr75', ('upscaler', 'sgsr'), ('render_scale', '75'))
        for up in ('fsr3', 'dlss', 'xess'):   # (S04: the temporal upscalers, at render scale 100% and their Quality mode)
            step(up, ('upscaler', up), ('render_scale', '100'), ('upscale_quality', 'quality'))
        step('potato', ('graphics_preset', 'Potato'))
        step('savage', ('graphics_preset', 'Savage'))
    finally:
        perf_routes.stop_game(game, proc, log)
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    S = {s[0]: s for s in steps}
    for name, replies, pl, fr, shot, pm in steps:
        check(fr > 20, '%s: the eyes keep getting pictures (%d world frames a second)' % (name, fr))
        check(shot is not None, '%s: both eyes captured' % name)
        if shot:
            l, r = shot
            check(sum(l['rgb']) / 3 > 30 and sum(r['rgb']) / 3 > 30, '%s: both eyes lit (%.0f, %.0f)' % (
                name, sum(l['rgb']) / 3, sum(r['rgb']) / 3))
            print('         %-8s sharpness left %.2f right %.2f' % (name, l['sharp'], r['sharp']))
    if not ok:
        print('FAIL')
        sys.exit(1)

    pm = {k: v[5] for k, v in S.items()}
    check(pm['base'] == 1000, 'the default: the scene at the image\'s size (%d/1000)' % pm['base'])
    check(abs(pm['scale150'] - 1500) <= 10, 'V09 render scale 150: the scene 1.5 times the image (%d/1000)' % pm['scale150'])
    pl = S['gsr75'][2]
    check(pl is not None and 'sgsr1' in pl[2] and 0 < pm['gsr75'] <= 760,
          'V17 Snapdragon GSR at 75%%: the scene %d/1000, upscaled by "%s"' % (pm['gsr75'], pl[2].strip() if pl else '-'))
    def gap(name):   # the right eye's mean level less the left's (each eye sees its own side: ~10 apart already)
        l, rr = S[name][4]
        return (sum(rr['rgb']) - sum(l['rgb'])) / 3
    check(abs(gap('gsr75') - gap('base')) < 6, 'V17: the eyes as far apart in brightness as without it (%.1f, base %.1f)' % (
        gap('gsr75'), gap('base')))
    for up, flag in (('fsr3', 'fsr3'), ('dlss', 'dlss'), ('xess', 'xess')):
        rep = S[up][1][0] if S[up][1] else None
        taken = isinstance(rep, dict) and rep.get('upscaler') == up and not rep.get('error')
        if not taken:
            print('  note S04 %s not offered here (%s): not judged' % (up, rep))
            continue
        pl = S[up][2]
        check(0 < pm[up] < 1000, 'S04 %s: the scene drawn smaller (%d/1000)' % (up, pm[up]))
        # (reported, not judged: FSR 3 moved the eyes' brightness gap from -12.8 to -4.1, but with the eyes 25 cm apart a
        #  sideways shift explained as much of their difference as with SMAA - 45% against 49%, 2026-12-11 - so no
        #  eye's picture blended into the other's; its sharpening changes the levels)
        print('         S04 %s: the eyes\' brightness gap %.1f (base %.1f)' % (up, gap(up), gap('base')))
        print('         %s: [post] %s' % (up, pl))
    rp = [x for x in S['potato'][1] if isinstance(x, dict)]
    rs = [x for x in S['savage'][1] if isinstance(x, dict)]
    check(rp and rp[0].get('graphics_preset') == 'Potato' and rp[0].get('render_scale') == 0, 'S02 Potato taken (%s)' % rp)
    check(rs and rs[0].get('graphics_preset') == 'Savage' and rs[0].get('render_scale', 0) >= 2 and rs[0].get('upscaler') == 0,
          'S02 Savage taken: render scale 100%% or more, no upscaler (%s)' % rs)
    check(0 < pm['potato'] <= 500, 'S02 Potato: the scene at most half the image (%d/1000)' % pm['potato'])
    # (the preset's own render scale: 150% to Savage Wind 0.7.0, 100% from 0.7.1)
    want = {0: 500, 1: 750, 2: 1000, 3: 1250, 4: 1500, 5: 2000}.get(rs[0].get('render_scale') if rs else -1, -1)
    check(abs(pm['savage'] - want) <= 10, 'S02 Savage: the scene at its render scale (%d/1000, the preset says %d)' % (
        pm['savage'], want))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
