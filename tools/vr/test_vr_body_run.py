#!/usr/bin/env python3
"""First person: what hangs from Link (the weapons on his back, his armor) turned with his body in every frame while he
runs and sprints (2026-11-29: "cuando corro a veces aparecen y desaparecen las armas o el cuerpo de link"), against
fake_xr.

His body is turned to where the head looks (vr_skel.c body_turn); each model on him gets the same turn when its root is
near one of his bones (body_turn_other). A weapon's root is 0.1-0.33 m from his nearest bone, and running it is placed
from his bones a frame behind or ahead now and then: against the old 0.25 m line the shield and the bow went in and out
of the turn frame to frame, jumping between his body's way and the game's.

Link sprints (the left stick held diagonally, so his body is turned from the run, and clicked) with the head looking
down at him, then runs; the `vr` command counts the frames a model within 0.6 m of his bones was left unturned while his
body was turned (body_other_left). Use a save with a claymore and another shield on his back (Weapon_Lsword_037,
Weapon_Shield_022; the regression case makes it with save_equip.py): with the 100% save's own sword and shield the
old line held at fake_xr's frame rate (a frame's run is far shorter than at a headset's). (--shots) a few headset frames in a row are captured, eyes 0 m apart, for a look (the captures slow the
game, so with them Link may not move far enough to pass).

  python tools/vr/test_vr_body_run.py --save <scratch save> [--exe build/savagewind] [--out build/vr/body_run]
        [--stick 0.7 0.7] [--pitch -40] [--yaw 90] [--seconds 5] [--shots 0] [--env K=V ...]
Passes when no frame left a model on him unturned (body_other_left stays 0) and Link moved (he ran).
SAVAGEWIND_VR_BODY_OTHER_GATE=0 (--env) is the old line: the negative control.
"""
import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402

L = '/user/hand/left/input/thumbstick'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/body_run')
    ap.add_argument('--stick', type=float, nargs=2, default=[0.7, 0.7], help='the left stick (x y) while running')
    ap.add_argument('--pitch', type=float, default=-40)
    ap.add_argument('--yaw', type=float, default=90, help='the head (the Great Plateau start: 90 is open ground)')
    ap.add_argument('--seconds', type=float, default=5)
    ap.add_argument('--shots', type=int, default=0, help='headset frames in a row captured sprinting (0: none)')
    ap.add_argument('--port', type=int, default=7860)
    ap.add_argument('--env', nargs='*', default=[])
    a = ap.parse_args()
    T.EXE = a.exe
    re_run._next_port = a.port   # (not another test's port: the regression suite may run beside this one)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    live = os.path.join(out, 'fake_xr_live.txt')
    for p in (live, live + '.ack'):
        if os.path.exists(p):
            os.unlink(p)
    env = {'SAVAGEWIND_VR_STEREO': '1', 'FAKE_XR_LIVE': live, 'FAKE_XR_CAPTURE_EVERY': '0',
           'SAVAGEWIND_VR_ROOMSCALE': '0', 'FAKE_XR_IPD': '0'}
    for kv in a.env:
        k, v = kv.split('=', 1)
        env[k] = v
    head = 'head 0 1.7 0 {} {} 0'.format(a.yaw, a.pitch)
    game, proc, log = re_run.boot(a.save, out, env, ['0 ' + head])
    seq = [0]

    def send(*lines):
        seq[0] += 1
        with open(live, 'w') as f:
            f.write('seq {}\n{}\n'.format(seq[0], '\n'.join(lines)))
        until = time.monotonic() + 5
        while time.monotonic() < until:
            try:
                with open(live + '.ack') as f:
                    if int(f.read().split()[0]) >= seq[0]:
                        return
            except (OSError, ValueError, IndexError):
                pass
            time.sleep(0.03)

    def state():
        v = game.cmd('vr', ok=False, timeout=60)
        p = game.cmd('pos', ok=False)
        return int(v.get('body_other_left', -1)), tuple(float(p.get(k, 0)) for k in 'xyz'), v.get('first_person')

    stick = 'stick {} {} {}'.format(L, a.stick[0], a.stick[1])
    ok = True
    try:
        send(head)
        time.sleep(2)
        left0, p0, fp = state()
        if left0 < 0:
            print('this build does not count body_other_left (the `vr` command): older than the fix')
            ok = False
        for what, extra in (('sprint', ['button {}/click 1'.format(L)]), ('run', ['button {}/click 0'.format(L)])):
            send(head, stick, *extra)
            time.sleep(a.seconds / 2)
            if a.shots and what == 'sprint':
                send(head, stick, *extra, 'shot {} {}'.format(what, a.shots))
            time.sleep(a.seconds / 2)
            left, p, fp = state()
            moved = math.dist(p0, p)
            print('{:6}: moved {:5.1f} m, first person {}, frames a model on him was left unturned: {}'.format(
                what, moved, fp, left - left0), flush=True)
            ok &= left == left0 and moved > 3 and fp in (True, 'true', 1)
            left0, p0 = left, p
        send(head, 'stick {} 0 0'.format(L), 'button {}/click 0'.format(L))
        time.sleep(0.5)
    finally:
        perf_routes.stop_game(game, proc, log)
    cap = os.path.join(out, 'cap')
    if a.shots:
        print('captures in', cap, '(kept: KEEP_CAPTURES=1)' if os.environ.get('KEEP_CAPTURES') else '')
    for f in os.listdir(cap) if os.path.isdir(cap) else []:
        if f.endswith(('.ppm', '.pgm')) and not os.environ.get('KEEP_CAPTURES'):
            os.unlink(os.path.join(cap, f))
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
