#!/usr/bin/env python3
"""Multiview's motion vectors per object, for TAA (Options > VR > Performance off: TAA in the headset) (2026-12-18).

Until 2026-12-18 multiview drew no object vectors (its passes left the motion target out), and its history never found
the frame before: a multiview frame is two presents, and the previous frame was looked for one present back, where
nothing is drawn. TAA had the camera's motion alone, so whatever moved - people, animals, Link's own body - smeared.
Now each multiview pass draws a two-layer motion target, the right eye's previous position made from the left eye's
(the history holds the game's constants, the left eye's camera: P_R V_R V_L^-1 P_L^-1).

Checked at Kakariko at noon (people walking) and looking down at Link's body, a few frames each, from the logged frame
of SAVAGEWIND_VR_MV_VECTORS: both eyes' layers have pixels with a vector of their own, about as many, and the eyes' vectors
close (the eyes' field and place as a headset's: a vector left in the left eye's clip space would be off by the eyes'
offset, ~0.1 of the screen). With --ipd 0 the eyes are one camera and the vectors must be the same.

    tools/vr/test_vr_mv_vectors.py --save <save dir> --out build/vr/mv-vectors [--exe <exe>]
"""
import argparse
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, 'bench'), HERE, os.path.dirname(HERE)]
import common
import threading

VIEWS = [('Kakariko', [('kak', 0, -10), ('kak_down', 0, -60)]), ('Hateno Village', [('hat', 0, -10)])]
LINE = re.compile(r'^vectors \d+x\d+: written left ([\d.]+)% right ([\d.]+)% both ([\d.]+)%; mean length \(NDC\) left '
                  r'([\d.]+) right ([\d.]+); apart where either wrote [\d.]+, where both did ([\d.]+)', re.M)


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
    ap.add_argument('--ipd', default='0.064', help='the eyes apart, m (0: one camera, both eyes\' fields the same)')
    ap.add_argument('--shots', type=int, default=3, help='logged frames a view')
    ap.add_argument('--min-written', type=float, default=0.05, help='%% of the picture with an object vector, at least '
                    'once in each eye')
    ap.add_argument('--limit-apart', type=float, default=0.01, help='the eyes\' vectors apart, NDC (0.0005 with --ipd 0)')
    ap.add_argument('--moving', type=float, default=0, help='the head turning meanwhile, deg/s: the eyes\' vectors alike then too')
    ap.add_argument('--port', type=int, default=7905)
    ap.add_argument('--visible', action='store_true')
    ap.add_argument('--env', nargs='*', default=['SAVAGEWIND_VR_RENDER=multiview', 'SAVAGEWIND_VR_EXPERIMENTAL=1'])
    ap.add_argument('--ini', nargs='*', default=[])
    a = ap.parse_args()
    a.exe, a.save, a.data, out = (os.path.abspath(x) for x in (a.exe, a.save, a.data, a.out))
    one = float(a.ipd) == 0
    limit = 0.0005 if one else a.limit_apart
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    live, trig = out + '/live.txt', out + '/mvd'
    env = ['FAKE_XR_IPD=' + a.ipd, 'SAVAGEWIND_VR_ROOMSCALE=0', 'SAVAGEWIND_VR_PERFORMANCE=0',
           'SAVAGEWIND_VR_MV_VECTORS=' + trig] + (['FAKE_XR_FOV_SYM=1'] if one else [])
    game, proc, log = common.launch(a, out, live=live, extra_env=env)
    seq, fails, best = 0, [], [0.0, 0.0]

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
        for place, views in VIEWS:
            game.cmd('goto', place, ok=False, timeout=90)
            time.sleep(10)
            game.cmd('press', 'b', ok=False)
            game.cmd('time', 'set', '12', ok=False)
            game.cmd('weather', 'clear', ok=False)
            time.sleep(4)
            for tag, yaw, pitch in views:
                send('head 0 1.7 0 %s %s 0' % (yaw, pitch))
                time.sleep(2)
                turning = threading.Event()

                def turn(t0=time.monotonic(), yaw=yaw, pitch=pitch):   # (to and fro, 20 degrees either way)
                    while not turning.wait(.02):
                        k = (time.monotonic() - t0) * a.moving % 80
                        send('head 0 1.7 0 %.3f %s 0' % (yaw + abs(k - 40) - 20, pitch))
                if a.moving:
                    threading.Thread(target=turn, daemon=True).start()
                for i in range(a.shots):
                    open(trig, 'w').close()
                    t = time.monotonic()
                    while time.monotonic() - t < 60 and not read(trig + '.txt').endswith('end\n'):
                        time.sleep(.2)
                    time.sleep(.3)
                    txt = read(trig + '.txt')
                    name = '%s_%d' % (tag, i)
                    if not txt.endswith('end\n'):
                        fails.append(name + ': no report')
                        continue
                    os.rename(trig + '.txt', out + '/frame_%s.txt' % name)
                    if os.path.exists(trig + '.ppm'):   # (long vectors: their picture)
                        os.rename(trig + '.ppm', out + '/frame_%s.ppm' % name)
                    m = LINE.search(txt)
                    if not m:
                        fails.append(name + ': no motion vectors drawn in the eyes\' passes (%s)' %
                                     (re.search(r'^vectors.*$', txt, re.M) or ['no line'])[0])
                        continue
                    wl, wr, wb, ll, lr, apart = (float(x) for x in m.groups())
                    print('%-11s written left %.3f%% right %.3f%% (both %.3f%%), mean length %.5f / %.5f, apart %.6f' %
                          (name, wl, wr, wb, ll, lr, apart), flush=True)
                    best = [max(best[0], wl), max(best[1], wr)]
                    if abs(wl - wr) > 0.25 * max(wl, wr) + 0.02:
                        fails.append('%s: the eyes have object vectors on %.3f%% and %.3f%% of the picture' % (name, wl, wr))
                    if apart > limit:
                        fails.append('%s: the eyes\' vectors %.5f apart (more than %g)' % (name, apart, limit))
                    time.sleep(0.7)
                turning.set()
    finally:
        common.stop(game, proc, log)
    if best[0] < a.min_written or best[1] < a.min_written:
        fails.append('object vectors on at most %.3f%% (left) and %.3f%% (right) of the picture: TAA has the camera\'s '
                     'motion alone' % tuple(best))
    for f in fails:
        print('FAIL', f)
    print('PASS' if not fails else '%d failures' % len(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
