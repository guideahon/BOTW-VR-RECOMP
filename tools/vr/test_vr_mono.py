#!/usr/bin/env python3
"""Mono (SAVAGEWIND_VR_STEREO=0: one picture for both eyes, docs/vr/PERFORMANCE.md), against fake_xr with the head
turned off the world's axes: the checks the performance plan asks of it before any player option.

- the log says mono;
- each capture's two eye images are the same bytes (the scene before the runtime's composition);
- both projection views are submitted from the head's centre (FAKE_XR_LOG_VIEWS: under 1 mm from it), with the same,
  symmetric field;
- with --control, one game update a headset frame: the `vr` command's camera_updates a headset frame half normal
  stereo's (the game sets a few cameras a frame, so the count is compared, not taken as 1).

What it cannot show: comfort, legibility and whether mono serves people with one working eye - those need a person in a
headset. --control runs stereo (SAVAGEWIND_VR_RENDER=stereo: a game frame per eye) the same way: its views must come out half the IPD off the centre (the check
sees a stereo submission), its images differ.

  python tools/vr/test_vr_mono.py --save <scratch save> [--out build/vr/mono] [--control]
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

EVERY = 300


def run(save, out, stereo, mode=None):
    mode = mode or ('stereo' if stereo else 'mono')
    env = {'SAVAGEWIND_VR_STEREO': '1' if stereo else '0', 'FAKE_XR_CAPTURE_EVERY': str(EVERY),
           'SAVAGEWIND_VR_RENDER': mode, 'SAVAGEWIND_VR_EXPERIMENTAL': '1',
           'FAKE_XR_LOG_VIEWS': str(EVERY), 'SAVAGEWIND_VR_ROOMSCALE': '0',
           # (the same light in both runs: grass in the sun and under a cloud differs three times as much, 2026-12-26)
           'SAVAGEWIND_TEST_WEATHER': '0', 'SAVAGEWIND_TEST_TIME': '12'}
    game, proc, log = re_run.boot(save, out, env, ['0 head 0 1.7 0 37 0 0'])
    try:
        v0 = T.vr_state(game)
        time.sleep(10)
        v1 = T.vr_state(game)
    finally:
        perf_routes.stop_game(game, proc, log)
    fl = T.fake_log(out)
    gl = open(os.path.join(out, 'game.log'), encoding='utf-8', errors='replace').read()
    caps = sorted(set(re.findall(r'capture (\S+)_view0 ', fl)))
    fov = dict((t, [float(x) for x in f]) for t, *f in re.findall(r'capture (\S+) fov (\S+) (\S+) (\S+) (\S+)', fl))
    same, apart = [], []
    for c in caps:
        a, b = os.path.join(out, 'cap', c + '_view0.ppm'), os.path.join(out, 'cap', c + '_view1.ppm')
        if os.path.exists(a) and os.path.exists(b):
            same.append(open(a, 'rb').read() == open(b, 'rb').read())
            apart.append(eyes_apart(a, b, fov.get(c + '_view0'), fov.get(c + '_view1')))
    run.apart = apart
    views = [(int(v), [float(x) for x in (p + ' ' + f).split()])
             for v, p, f in re.findall(r'^view (\d) frame \d+ from head (\S+ \S+ \S+) fov (.+)$', fl, re.M)]
    frames = v1.get('frames', 0) - v0.get('frames', 0)
    upd = (v1.get('camera_updates', 0) - v0.get('camera_updates', 0)) / max(frames, 1)
    return gl, same, views, upd


def eyes_apart(a, b, fa, fb):
    """the part of the common field (%) differing between the eyes by more than half again its own mean step from a point to
    the next (24 grey levels were four times fewer points under a cloud's shadow than in the sun, 2026-12-27), each eye's picture laid
    on the same directions first (bench/quick.py grid: Stereo's eyes have their own off-centre fields, Multiview's one
    wider centred field - raw pixels compared the fields, not the depth): the parallax of a scene seen from two places,
    0 for one picture shown twice"""
    import numpy as np
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bench'))
    import quick
    if not fa or not fb:
        return 100.0
    A, B = quick.grid(a, fa), quick.grid(b, fb)
    step = float(np.abs(A[:, 1:] - A[:, :-1]).max(axis=2).mean())
    return float((np.abs(A - B).max(axis=2) > max(1.5 * step, 2)).mean() * 100)


def depth(a):
    """--depth <mode>: that mode against Stereo, the eyes 63 mm apart (fake_xr's IPD) - both must give the eyes two
    pictures from two places: views half the IPD off the head's centre each way, and the pictures apart about as much as
    Stereo's. (Multiview's own check, bench/validate.py eyes-multiview, puts the eyes 0 m apart and wants one picture: it
    passed with no depth at all. A tester found Multiview "the same as Mono", 2026-11-29 - it had run Stereo.)"""
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    res = {}
    for mode in (a.depth, 'stereo'):
        print('== ' + mode)
        gl, same, views, _ = run(a.save, os.path.abspath(a.out) + '_' + mode, True, mode)
        m = re.search(r'^\[vr\] rendering: (.*)$', gl, re.M)
        xs = sorted(round(v[0], 4) for _, v in views)
        ap = sorted(run.apart)
        res[mode] = ap
        print('    rendering: {}; views x {} .. {}; eyes apart {} % (median {})'.format(
            m.group(1) if m else '?', xs[0] if xs else '?', xs[-1] if xs else '?',
            ' '.join('%.1f' % x for x in ap), '%.1f' % ap[len(ap) // 2] if ap else '?'))
        check(m and m.group(1).startswith(mode), 'the log says ' + mode)
        check(len(same) >= 2 and not any(same), 'the eyes two pictures: {} of {} captures the same bytes'.format(
            sum(same), len(same)))
        check(xs and xs[0] < -0.02 and xs[-1] > 0.02, 'views half the IPD off the head\'s centre')
    med = lambda v: v[len(v) // 2] if v else 0.0
    check(med(res[a.depth]) >= 0.5 * med(res['stereo']) and med(res[a.depth]) > 0.5,
          '{} as far apart as Stereo (median {:.1f}% against {:.1f}%)'.format(a.depth, med(res[a.depth]), med(res['stereo'])))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/mono')
    ap.add_argument('--control', action='store_true', help='also run normal stereo, which must fail the mono checks')
    ap.add_argument('--depth', metavar='MODE', help='check MODE (multiview) has stereoscopic depth, against stereo')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    if a.depth:
        depth(a)
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    print('== mono')
    gl, same, views, upd = run(a.save, os.path.abspath(a.out), False)
    check('[vr] mono: one picture for both eyes' in gl, 'the log says mono')
    check(len(same) >= 2 and all(same), 'both eyes the same bytes: {} of {} captures'.format(sum(same), len(same)))
    off = max((max(abs(x) for x in v[:3]) for _, v in views), default=None)
    check(off is not None and off < 0.001, 'views submitted from the head\'s centre: furthest {} m ({} views logged)'
          .format('?' if off is None else '{:.4f}'.format(off), len(views)))
    fovs = {tuple(round(x, 4) for x in v[3:]) for _, v in views}
    sym = all(abs(f[0] + f[1]) < 1e-3 for f in fovs)
    check(len(fovs) == 1 and sym, 'one symmetric field for both views: {}'.format(sorted(fovs)))
    # (camera_updates counts every world camera the game sets, a few a game frame: compared against normal stereo's,
    # which updates the game twice a headset frame)
    print('    camera updates a headset frame: {:.2f}'.format(upd))
    if a.control:
        print('== control: normal stereo (these must differ from mono)')
        gl, same, views, upd_s = run(a.save, os.path.abspath(a.out) + '_stereo', True)
        xs = sorted(round(v[0], 4) for _, v in views)
        print('    eyes the same bytes: {} of {}; views x from the head: {} .. {}; camera updates a headset frame {:.2f}'
              .format(sum(same), len(same), xs[0] if xs else '?', xs[-1] if xs else '?', upd_s))
        check(not any(same) and xs and xs[0] < -0.02 and xs[-1] > 0.02, 'the control is told apart from mono')
        check(upd_s > 0 and 0.4 <= upd / upd_s <= 0.6,
              'one game update a headset frame: mono {:.2f} against stereo {:.2f} camera updates'.format(upd, upd_s))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
