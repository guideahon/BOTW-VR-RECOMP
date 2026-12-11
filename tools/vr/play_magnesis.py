#!/usr/bin/env python3
"""(play, not a pass/fail test) Magnesis by hand in VR against fake_xr: the sword drawn and dropped (the right waist
gesture), Magnesis chosen from the rune menu (left Y held, right stick left), used (left Y tap), the right hand aimed
at the dropped weapon (its place read from SAVAGEWIND_VR_LOG_MODELS), grabbed (right trigger) and raised (the right
grip held, the hand up: the stick's push). Prints where the weapon was before and after the lift.

  python tools/vr/play_magnesis.py <scratch save>
"""
import math, os, re, sys, time
sys.path.insert(0, os.path.abspath('tools/vr'))
import handsim

out = os.path.abspath('build/vr/play_magnesis')
sim = handsim.Sim(sys.argv[1], out, {'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_TRACE_GESTURES': '1',
                                                'SAVAGEWIND_VR_LOG_MODELS': 'Weapon_'})
g = sim.game
Y = '/user/hand/left/input/y/click'
A = '/user/hand/right/input/a/click'
vr = lambda: g.cmd('vr', ok=False, timeout=60)  # noqa: E731


MINE = {}   # (the dropped weapon's model: its object address, picked as the melee weapon nearest Link at the drop)


def weapons():
    text = open(os.path.join(out, 'game.log'), 'rb').read()[-300000:].decode('utf-8', 'replace')
    last = {}
    for name, obj, x, y, z in re.findall(r'^\[vr-model\] \d+ (Weapon_(?:Sword|Lsword|Spear)\S*) (\S+) (\S+) (\S+) (\S+)$',
                                         text, re.M):
        last[(name, obj)] = (float(x), float(y), float(z))
    return last


def weapon():
    w = weapons()
    if 'key' not in MINE:
        p = g.cmd('pos', ok=False)
        here = (p['x'], p['y'], p['z'])
        if not w:
            return None
        MINE['key'] = min(w, key=lambda k: math.dist(w[k], here))
        print('the dropped weapon: %s %s' % MINE['key'], flush=True)
    return w.get(MINE['key'])


try:
    r = sim.run
    if os.environ.get('MAG_PLACE'):   # (somewhere the dropped sword lies in sight: not in the Plateau's tall grass)
        g.cmd('goto', os.environ['MAG_PLACE'], ok=False, timeout=60); time.sleep(12)
    r('pose ahead'); time.sleep(2)
    r('hand left -0.25 1.0 -0.2 0 -30 0')
    r('draw'); time.sleep(1)
    r('move right 0.25 1.0 0.05 0 0 0 0.4')                      # drop: right waist, grip held
    r('grip right 1'); time.sleep(2.0); r('grip right 0')
    r('move right 0.2 1.35 -0.4 0 0 0 0.4'); time.sleep(1.5)
    print('dropped at', weapon(), flush=True)
    r('stick left 0 -1'); time.sleep(0.8); r('stick left 0 0'); time.sleep(1)   # step back from it
    r('button %s 1' % Y); time.sleep(1.0)                         # the rune menu: Magnesis
    r('shot 2_runes')
    # (the runes' row, which does not wrap: Remote Bomb first, then the cube bomb, Magnesis. A push's auto-repeat moves
    #  one slot or two: to the row's start first, then one short push right moves two slots: the third, Magnesis)
    for _ in range(6):
        r('stick right -1 0'); time.sleep(0.15); r('stick right 0 0'); time.sleep(0.25)
    for k in range(int(os.environ.get('MAG_PUSHES', '1'))):
        r('stick right 1 0'); time.sleep(0.05); r('stick right 0 0'); time.sleep(0.6)
        r('shot 2_runes_%d' % k)
    r('button %s 0' % Y); time.sleep(1.5)
    r('button %s 1' % Y); time.sleep(0.15); r('button %s 0' % Y); time.sleep(1.5)   # use it (L)
    # aim the hand at the weapon: its way from the eye, in the game's world, as a yaw / pitch relative to the view
    w = weapon(); p = g.cmd('pos', ok=False); cam = g.cmd('camera', ok=False)
    dx, dy, dz = w[0] - cam['x'], w[1] - cam['y'], w[2] - cam['z']
    yaw = math.degrees(math.atan2(dx, dz)) - cam['yaw']
    pitch = math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    print('weapon', w, 'eye', cam['x'], cam['y'], cam['z'], 'aim yaw %.1f pitch %.1f' % (yaw, pitch), flush=True)
    r('head 0 1.66 -0.03 %.1f %.1f 0' % (-yaw, max(pitch, -60)))
    r('hand right 0.2 1.35 -0.4 %.1f %.1f 0' % (-yaw, pitch)); time.sleep(1)
    r('shot 3_aim'); r('xshot 3_aimeye')
    y0 = weapon()
    r('button %s 1' % A); time.sleep(0.15); r('button %s 0' % A); time.sleep(1.5)   # grab (A, the Quest layout)
    r('shot 4_grabbed')
    r('grip right 1'); time.sleep(0.3)                            # steer: grip held, hand raised
    r('move right 0.2 1.6 -0.4 %.1f %.1f 0 0.6' % (-yaw, pitch)); time.sleep(2)
    y1 = weapon()
    r('shot 5_lifted'); r('xshot 5_liftedeye')
    print('weapon before %s after lift %s' % (y0, y1), flush=True)
    v = vr(); print('vr', {k: v.get(k) for k in ('rune_aims', 'controller_ry', 'controller_buttons')}, flush=True)
    r('move right 0.2 1.35 -0.4 0 0 0 0.6'); r('grip right 0'); time.sleep(0.5)
    r('button %s 1' % A); time.sleep(0.15); r('button %s 0' % A); time.sleep(1)   # let go (A)
finally:
    sim.stop()
