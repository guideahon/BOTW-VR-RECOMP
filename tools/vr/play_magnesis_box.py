#!/usr/bin/env python3
"""(play, not a pass/fail test) Magnesis by hand on an iron box: Link put a few metres from an iron box on the Great
Plateau (Obj_BreakBoxIron near Oman Au Shrine, from the map's placement), Magnesis chosen from the rune menu (left Y
held, the right stick), used (left Y tap), the right hand aimed at the box, grabbed (A) and moved. Prints the log's
Magnesis lines and the box's way.

  python tools/vr/play_magnesis_box.py <scratch save>      (MAG_DIST: metres from the box, default 5)
"""
import math, os, re, sys, time
sys.path.insert(0, os.path.abspath('tools/vr'))
import handsim

BOX = (-704.2, 171.7, 1534.7)
out = os.path.abspath('build/vr/play_magnesis_box')
sim = handsim.Sim(sys.argv[1], out, {'SAVAGEWIND_VR_STEREO': '1', 'SAVAGEWIND_VR_TRACE_GESTURES': '1'})
g = sim.game
Y = '/user/hand/left/input/y/click'
A = '/user/hand/right/input/a/click'
try:
    r = sim.run
    dist = float(os.environ.get('MAG_DIST', '5'))
    r('pose ahead'); time.sleep(2)
    # stand dist m from the box along +z of it (the box toward -z from Link), then turn the head to it
    g.cmd('teleport', '%.2f' % BOX[0], '%.2f' % (BOX[1] + 1.0), '%.2f' % (BOX[2] + dist), ok=False); time.sleep(3)
    r('button %s 1' % Y); time.sleep(1.0)                          # the rune menu: Magnesis
    for _ in range(6):
        r('stick right -1 0'); time.sleep(0.15); r('stick right 0 0'); time.sleep(0.25)
    r('stick right 1 0'); time.sleep(0.05); r('stick right 0 0'); time.sleep(0.6)
    r('shot 2_runes')
    r('button %s 0' % Y); time.sleep(1.5)
    r('button %s 1' % Y); time.sleep(0.15); r('button %s 0' % Y); time.sleep(1.5)   # use it (L)
    best = None
    for sweep in (0, 1):
        cam = g.cmd('camera', ok=False)
        dx, dy, dz = BOX[0] - cam['x'], BOX[1] + 0.3 - cam['y'], BOX[2] - cam['z']
        yaw = math.degrees(math.atan2(dx, dz)) - cam['yaw']
        pitch = math.degrees(math.atan2(dy, math.hypot(dx, dz)))
        yaw = (yaw + 180) % 360 - 180
        print('box from the eye: yaw %.1f pitch %.1f (camera yaw %.1f at %.1f %.1f %.1f)' % (yaw, pitch, cam['yaw'], cam['x'], cam['y'], cam['z']), flush=True)
        r('head 0 1.66 -0.03 %.1f %.1f 0' % (-yaw, max(pitch, -60)))
        r('hand right 0.2 1.35 -0.4 %.1f %.1f 0' % (-yaw, pitch)); time.sleep(1.5)
    # closed loop: the box's magenta highlight against the picture's middle (the reticle), the head and hand turned by it
    import numpy as np
    from PIL import Image
    hy, hp = -yaw, max(pitch, -60)
    for it in range(5):
        r('shot aim%d' % it); time.sleep(0.8)
        im = np.asarray(Image.open(os.path.join(out, 'aim%d.png' % it)).convert('RGB')).astype(int)
        yel = (im[..., 0] > 200) & (im[..., 1] > 170) & (im[..., 2] < 80)
        m = (im[..., 0] > 180) & (im[..., 2] > 120) & (im[..., 1] < 110)
        if yel.sum() > 300:   # (the box yellow: the reticle on it - targeted)
            print('aim %d: the box targeted (yellow, %d px)' % (it, yel.sum()), flush=True)
            break
        if m.sum() < 30:
            print('aim %d: no magenta' % it, flush=True)
            break
        ys, xs = np.nonzero(m)
        h, w = m.shape
        f = w / 2.74   # (pixels per unit of tangent: the union field's width)
        ex, ey = (xs.mean() - w / 2) / f, (ys.mean() - h / 2) / f
        dyaw, dpitch = math.degrees(math.atan(ex)), math.degrees(math.atan(ey))
        print('aim %d: the box %.0f,%.0f in %dx%d (%d px): off %.1f deg right, %.1f deg down' % (it, xs.mean(), ys.mean(), w, h, m.sum(), dyaw, dpitch), flush=True)
        if abs(dyaw) < 0.7 and abs(dpitch) < 0.7:
            break
        hy -= dyaw * 0.8; hp -= dpitch * 0.8
        r('head 0 1.66 -0.03 %.1f %.1f 0' % (hy, hp))
        r('hand right 0.2 1.35 -0.4 %.1f %.1f 0' % (hy, hp)); time.sleep(1.0)
    yaw, pitch = -hy, hp
    r('shot 3_aim')
    r('button %s 1' % A); time.sleep(0.15); r('button %s 0' % A); time.sleep(1.5)   # grab (A)
    print('after A: magnesis_action %#x' % g.cmd('vr', ok=False).get('magnesis_action', 0), flush=True)
    r('shot 4_grabbed')
    r('grip right 1'); time.sleep(0.3)
    r('move right 0.2 1.6 -0.4 %.1f %.1f 0 0.6' % (-yaw, pitch)); time.sleep(2)
    r('shot 5_lifted')
    if os.environ.get('MAG_DUMP'):   # (reverse engineering: the held object's action, dumped as it is turned about)
        import struct
        def dump(tag):
            act = g.cmd('vr', ok=False).get('magnesis_action', 0)
            if not act:
                print('dump %s: not holding' % tag, flush=True); return None
            d = g.cmd('mem', 'read', '%#x' % act, '2048', 'u8', ok=False)
            b = bytes(int(d.get('value.%d' % i, '0'), 0) for i in range(2048))
            open(os.path.join(out, 'act_%s.bin' % tag), 'wb').write(b)
            print('dump %s: act %#x' % (tag, act), flush=True)
            return b
        a0 = dump('a')
        if a0 and os.environ.get('MAG_DUMP') == '2':   # (the structs the action points to: where is the held object?)
            act = g.cmd('vr', ok=False).get('magnesis_action', 0)
            ptrs = sorted(set(struct.unpack_from('<Q', a0, o)[0] for o in range(0, 2048, 8)))
            ptrs = [q for q in ptrs if 0x7100000000 <= q < 0x7400000000]
            for q in ptrs:
                d = g.cmd('mem', 'read', '%#x' % q, '1024', 'u8', ok=False)
                b = bytes(int(d.get('value.%d' % i, '0'), 0) for i in range(1024))
                open(os.path.join(out, 'ptr_%x.bin' % q), 'wb').write(b)
            print('dumped %d pointed structs' % len(ptrs), flush=True)
        time.sleep(0.5); dump('a2')
        r('move right 0.2 1.6 -0.4 %.1f %.1f 0 0.6' % (-yaw + 25, pitch)); time.sleep(2); dump('b')   # (the hand 25 deg left)
        r('move right 0.2 1.6 -0.4 %.1f %.1f 45 0.6' % (-yaw + 25, pitch)); time.sleep(2); dump('c')  # (the wrist rolled 45)
    log = open(os.path.join(out, 'game.log'), errors='replace').read()
    print('\n'.join(l for l in log.splitlines() if 'magnesis' in l.lower() or 'rune' in l.lower())[-2000:], flush=True)
    r('move right 0.2 1.35 -0.4 0 0 0 0.6'); r('grip right 0'); time.sleep(0.5)
finally:
    sim.stop()
