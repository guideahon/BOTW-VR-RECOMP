#!/usr/bin/env python3
"""Talking to someone in VR (I07, H09), against fake_xr: Kakariko, Link walked up to the painter at his easel
(Npc_Shiekah_Artist, who stays put) with the left thumbstick, the right controller's A pressed. Checks:
  - a talk starts (an event while the game's `vr` says so) and the headset leaves the world for the virtual screen
    (`world_view` false, only quad layers in fake_xr's log, the game's picture at least 1280x720);
  - the switch comes first: the talk's first "[vr] event <name>" line is "on the virtual screen", not "first person"
    (2026-12-18: the painter's talk is NPC_artist_009, and only names starting Npc_ went to the screen at once; this
    one showed the eyes' picture until the dialogue box drew. SAVAGEWIND_VR_NPC_CASE=0: as before, fails);
  - A again goes through the talk to its end, and the world comes back (`world_view` true, a projection layer).

  python tools/vr/test_vr_talk.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/talk]
"""
import argparse
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re_run  # noqa: E402
import perf_routes  # noqa: E402
import test_vr_game as T  # noqa: E402

NPC = 'Npc_Shiekah_Artist'
HEAD = 'head 0 1.7 0 0 0 0'
STICK = '/user/hand/left/input/thumbstick'
A = '/user/hand/right/input/a/click'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/talk')
    ap.add_argument('--env', action='append', default=[], help='NAME=VALUE for the game')
    ap.add_argument('--place', default='Kakariko')
    ap.add_argument('--npc', default=NPC, help='the model of the one to talk to')
    ap.add_argument('--presses', type=int, default=30, help='A presses at most to the end of the talk')
    a = ap.parse_args()
    T.EXE = os.path.abspath(a.exe)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    live = os.path.join(out, 'fake_xr_live.txt')
    for p in (live, live + '.ack'):
        if os.path.exists(p):
            os.unlink(p)
    env = {'SAVAGEWIND_VR_LOG_MODELS': a.npc, 'FAKE_XR_LIVE': live, 'FAKE_XR_CAPTURE_EVERY': '0'}
    for kv in a.env:
        k, v = kv.split('=', 1)
        env[k] = v
    game, proc, log = re_run.boot(a.save, out, env, ['0 ' + HEAD])
    logp = os.path.join(out, 'game.log')
    seq = [0]

    def send(*lines):
        seq[0] += 1
        with open(live + '.tmp', 'w') as f:
            f.write('seq {}\n{}\n'.format(seq[0], '\n'.join((HEAD,) + lines)))
        os.replace(live + '.tmp', live)
        until = time.monotonic() + 5
        while time.monotonic() < until:
            try:
                with open(live + '.ack') as f:
                    if int(f.read().split()[0]) >= seq[0]:
                        return
            except (OSError, ValueError, IndexError):
                pass
            time.sleep(0.02)

    def npc():
        m = re.findall(r'\[vr-model\] \d+ %s \S+ (\S+) (\S+) (\S+)' % a.npc, open(logp, errors='replace').read())
        return tuple(map(float, m[-1])) if m else None

    def pos():
        p = game.cmd('pos', ok=False)
        return p['x'], p['y'], p['z']

    def walk(sec, y):
        send('stick %s 0 %g' % (STICK, y))
        time.sleep(sec)
        send('stick %s 0 0' % STICK)

    def press_a():
        send('button %s 1' % A)
        time.sleep(0.15)
        send('button %s 0' % A)

    talk, during, steps, back = '', [], 0, None
    try:
        game.cmd('goto', a.place, ok=False, timeout=60)
        for _ in range(60):
            if npc():
                break
            time.sleep(1)
        time.sleep(10)
        n = npc()
        if not n:
            raise RuntimeError('%s was not drawn near %s' % (a.npc, a.place))
        # which way the stick walks (the head's way, fixed here)
        game.cmd('teleport', '%.2f' % (n[0] - 8), '%.2f' % (n[1] + 0.3), '%.2f' % n[2], ok=False, timeout=60)
        time.sleep(4)
        p0 = pos()
        walk(1.5, 1.0)
        p1 = pos()
        fx, fz = p1[0] - p0[0], p1[2] - p0[2]
        d = math.hypot(fx, fz)
        if d < 1:
            raise RuntimeError('the thumbstick did not walk Link (%.2f m)' % d)
        fx, fz = fx / d, fz / d
        for attempt in range(10):
            n = npc()
            game.cmd('teleport', '%.2f' % (n[0] - 3 * fx), '%.2f' % (n[1] + 0.3), '%.2f' % (n[2] - 3 * fz), ok=False,
                     timeout=60)
            time.sleep(4)
            walk(0.8 + 0.1 * (attempt % 3), 0.5)
            time.sleep(1.5)
            press_a()
            for i in range(24):
                st = game.cmd('vr', ok=False)
                if st.get('event'):
                    talk = st['event']
                    break
                time.sleep(0.25)
                if i in (6, 12):
                    press_a()
            if talk:
                break
        if talk:
            time.sleep(1.5)
            st = game.cmd('vr', ok=False)
            during.append((st.get('event'), st.get('world_view'), st.get('frames', 0)))
            send('shot talk')
            time.sleep(1)
            for steps in range(1, a.presses + 1):
                press_a()
                time.sleep(1.2)
                st = game.cmd('vr', ok=False)
                if not st.get('event'):
                    break
                if steps in (10, 30, 60):
                    game.cmd('shot', os.path.relpath(os.path.join(out, 'game_%d.png' % steps), T.TREE), ok=False)
                during.append((st.get('event'), st.get('world_view'), st.get('frames', 0)))
            time.sleep(2)
            st = game.cmd('vr', ok=False)
            back = (st.get('event'), st.get('world_view'), st.get('frames', 0))
    finally:
        perf_routes.stop_game(game, proc, log)

    text = open(logp, errors='replace').read()
    lines = re.findall(r'\[vr\] event %s(:| on the virtual screen:) ([^\n]*)' % re.escape(talk), text) if talk else []
    first = ('screen: ' if lines and lines[0][0] != ':' else 'world: ') + lines[0][1] if lines else None
    kinds = {}
    frames = [f for _, _, f in during]
    for line in open(os.path.join(out, 'fake_xr.log'), errors='replace'):
        p = line.split()
        if len(p) >= 6 and p[0] == 'frame' and p[4] == 'layers' and frames and any(abs(int(p[1]) - f) < 3 for f in frames):
            kind = p[6] if len(p) > 6 else ''
            kinds[kind] = kinds.get(kind, 0) + 1
    size = None
    shot = os.path.join(out, 'cap', 'talk_layer0_quad.ppm')
    if os.path.exists(shot):
        m = re.match(rb'P6\s+(\d+)\s+(\d+)', open(shot, 'rb').read(32))
        size = (int(m.group(1)), int(m.group(2))) if m else None
    print('talk', repr(talk), '| first VR line for it:', first, '| world view while talking',
          sorted(set(w for _, w, _ in during)), '| headset layers then', kinds, '| screen', size)
    print('A presses to the end', steps, '| after it', back)
    ok = bool(talk) and first is not None and first.startswith('screen')
    ok &= bool(during) and all(w is False for _, w, _ in during)
    ok &= bool(kinds) and not any('projection' in k for k in kinds)
    ok &= size is not None and size[0] >= 1280 and size[1] >= 720
    ok &= back is not None and not back[0] and back[1] is True
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
