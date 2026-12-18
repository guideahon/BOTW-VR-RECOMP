#!/usr/bin/env python3
"""Multiview's shared images per eye: the sun's shadow copy, the light shafts and their blur (2026-12-17).

Since the merge of 2026-12-15, about one boot in six drew the land and the sky apart between the eyes after a few
teleports: the sun's 3-layer shadow copy had become a per-eye image (layer L of eye e at 2 L + e), and upstream's
shadow_twin_layer brought its depth twin up to date by the game's layer numbers. SAVAGEWIND_VR_MV_FORCE makes it per-eye in
every boot. Both eyes get one camera (FAKE_XR_IPD=0, FAKE_XR_FOV_SYM=1): what differs is a fault.

Checked at each place, on two laps of teleports: the light shafts' image (200x112) the same for both eyes; its draws
given the right eye's camera, and the blur after it drawn for both eyes (until 2026-12-17 both had the left eye's);
the pictures' mean difference (constants kept too long: opt set_reuse, the same merge).

    tools/vr/test_vr_mv_layers.py --save <save dir> --out build/vr/mv-layers [--exe <exe>]
"""
import argparse
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, 'bench'), HERE, os.path.dirname(HERE)]
import numpy as np
import common
import quick

TOUR = [('Kakariko', '12', 'clear', [('kak0', 0, -10)]), ('Kakariko', '22', 'rain', [('kakn', 0, -10)]),
        ('Hyrule Castle', '12', 'clear', [('cas0', 0, 0), ('cas180', 180, 0)])]
SHAFTS = re.compile(r'^  c0 +200x112 \(image .*fmt 0x5 at \w+: (?:same|DIFFERS ([\d.]+)% amount ([-\d.]+)%)')
# (the amount is the differing light over all of the image's light: one pixel off in a dark image (rain at night,
# the padding column) came to 1.05% - fewer than 0.1% of the pixels are not counted; the build before the fix had 0.6%
# or more wherever its amount passed 1%)
MIN_PX = 0.1


def read(path):
    try:
        return open(path, errors='replace').read()
    except OSError:
        return ''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exe', required=True)
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--data', default=os.path.dirname(os.path.dirname(HERE)))
    ap.add_argument('--laps', type=int, default=2)
    ap.add_argument('--limit-shafts', type=float, default=1.0, help='%% of the shafts\' light that may differ')
    ap.add_argument('--limit-mean', type=float, default=0.2, help='mean difference of the pictures, of 255')
    ap.add_argument('--port', type=int, default=7900)
    ap.add_argument('--visible', action='store_true')
    ap.add_argument('--env', nargs='*', default=['SAVAGEWIND_VR_RENDER=multiview', 'SAVAGEWIND_VR_EXPERIMENTAL=1'])
    ap.add_argument('--ini', nargs='*', default=[])
    a = ap.parse_args()
    a.exe, a.save, a.data, out = (os.path.abspath(x) for x in (a.exe, a.save, a.data, a.out))
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    live, trig = out + '/live.txt', out + '/mvd'
    game, proc, log = common.launch(a, out, live=live, extra_env=[
        'FAKE_XR_IPD=0', 'FAKE_XR_FOV_SYM=1', 'SAVAGEWIND_VR_ROOMSCALE=0', 'SAVAGEWIND_VR_MV_FORCE=448x448',
        'SAVAGEWIND_VR_MV_DIFF=' + trig, 'SAVAGEWIND_VR_MV_DIFF_W=200'])
    seq, fails, tags = 0, [], []

    def send(*lines):
        nonlocal seq
        seq += 1
        with open(live, 'w') as f:
            f.write('seq %d\n%s\n' % (seq, '\n'.join(lines)))
        t = time.monotonic()
        while time.monotonic() - t < 10:
            ack = read(live + '.ack').split()
            if ack and ack[0].isdigit() and int(ack[0]) >= seq:
                return
            time.sleep(.03)

    try:
        common.ready(game, proc, 120)
        for lap in range(a.laps):
            for place, hour, weather, views in TOUR:
                game.cmd('goto', place, ok=False, timeout=90)
                time.sleep(10)
                game.cmd('press', 'b', ok=False)
                game.cmd('time', 'set', hour, ok=False)
                game.cmd('weather', weather, ok=False)
                time.sleep(4)
                for tag, yaw, pitch in views:
                    tag = '%s_%d' % (tag, lap)
                    send('head 0 1.7 0 %s %s 0' % (yaw, pitch))
                    time.sleep(1.5)
                    open(trig, 'w').close()
                    t = time.monotonic()
                    while time.monotonic() - t < 60 and not read(trig + '.txt').endswith('end\n'):
                        time.sleep(.2)
                    time.sleep(.3)
                    txt = read(trig + '.txt')
                    if not txt.endswith('end\n'):
                        fails.append(tag + ': no layer report')
                        continue
                    os.rename(trig + '.txt', out + '/layers_%s.txt' % tag)
                    amounts = [float(m[2]) if m[1] and float(m[1]) >= MIN_PX else 0.0 for m in map(SHAFTS.match, txt.splitlines()) if m]
                    cams = re.findall(r'^   st 0 c3 \S+ mv 1 rows 32: camera (\d) patched (\d)', txt, re.M)
                    mono = re.findall(r'^  c0 +(?:200x112|100x56) fmt 0x5 .*one layer for both eyes', txt, re.M)
                    forced = len(re.findall(r'^  c0 +448x448 \(image', txt, re.M))
                    worst = max(amounts, default=0)
                    print('%-9s shadow copy per eye in %d passes; shafts %d images, worst %.3f%%; %d slices, %d with the eye\'s '
                          'camera; %d blurs for one eye' % (tag, forced, len(amounts), worst, len(cams),
                                                             sum(p == '1' for _, p in cams), len(mono)), flush=True)
                    if worst > a.limit_shafts:
                        fails.append('%s: the light shafts differ by %.2f%% between the eyes' % (tag, worst))
                    if cams and any(p != '1' for _, p in cams):
                        fails.append(tag + ': light shafts drawn with the left eye\'s camera for both')
                    if lap:  # (a target becomes per-eye at the end of the first frame that needs it)
                        if not forced:
                            fails.append(tag + ': the shadow copy was not made per-eye: nothing tested')
                        if not amounts:
                            fails.append(tag + ': no light shafts image: nothing tested')
                        if mono:
                            fails.append(tag + ': the shafts\' blur drawn for the left eye only')
                    send('shot ' + tag)
                    t = time.monotonic()
                    while time.monotonic() - t < 60 and 'capture %s_' % tag not in read(out + '/fake_xr.log'):
                        time.sleep(.2)
                    time.sleep(.3)
                    tags.append(tag)
    finally:
        common.stop(game, proc, log)
    fov = {t: [float(x) for x in f] for t, *f in re.findall(r'capture (\S+) fov (\S+) (\S+) (\S+) (\S+)', read(out + '/fake_xr.log'))}
    for tag in tags:
        left = next((t for t in sorted(fov) if re.fullmatch(tag + r'(_layer\d+)?_view0', t)), None)
        if not left:
            fails.append(tag + ': no capture')
            continue
        eyes = [quick.grid(out + '/cap/' + left[:-1] + e + '.ppm', fov[left[:-1] + e]) for e in '01']
        mean = float(np.abs(eyes[0] - eyes[1]).mean())
        print('%-9s the eyes\' pictures: mean difference %.3f of 255' % (tag, mean), flush=True)
        if mean > a.limit_mean:
            fails.append('%s: the eyes\' pictures differ by %.2f on average' % (tag, mean))
    shutil.rmtree(out + '/cap', ignore_errors=True)
    for f in fails:
        print('FAIL', f)
    print('PASS' if not fails else '%d failures' % len(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
