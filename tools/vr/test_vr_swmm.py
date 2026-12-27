#!/usr/bin/env python3
"""SWMM+ (Savage Wind's mod manager) with BOTW VR, against fake_xr, as a player uses it:
  1. Configuration's SWMM+ question answered yes (SAVAGEWIND_LAUNCHER_SHOT=<frame>:swmmask and
     SAVAGEWIND_LAUNCHER_SWMM_GO): SWMM+'s settings.yml (in $XDG_CONFIG_HOME/SWMM) names this BOTW VR executable as the
     game it manages, a stand-in SWMM+ (SAVAGEWIND_SWMM) is started, and Configuration closes
  2. SWMM+'s Launch (SWMM_LAUNCHED=1 with a romfs overlay, as SWMM+ starts it), with "Open this screen first" on: the
     game goes straight in, not to Configuration, and the headset gets the world (world frames)

  python tools/vr/test_vr_swmm.py --save <scratch save> [--exe build/native-vr/savagewind] [--out build/vr/swmm]
"""
import argparse
import os
import shutil
import stat
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import test_vr_game as T  # noqa: E402
import perf_routes  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', required=True)
    ap.add_argument('--exe', default=T.EXE)
    ap.add_argument('--out', default='build/vr/swmm')
    ap.add_argument('--port', type=int, default=7796)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    exe = os.path.abspath(a.exe)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    shutil.copytree(a.save, os.path.join(out, 'save'))
    ini = os.path.join(out, 'settings.ini')
    with open(ini, 'w') as f:
        f.write('window_size = 1280x720\nframe_rate = 0\nvsync = off\nfullscreen = 0\nmenu_tip_seen = 1\n'
                'start_in_config = 1\n')
    xdg = os.path.join(out, 'xdg')
    os.makedirs(xdg)
    fake = os.path.join(out, 'swmm')
    mark = os.path.join(out, 'swmm_started.txt')
    with open(fake, 'w') as f:
        f.write('#!/bin/sh\necho "started $*" > "%s"\n' % mark)
    os.chmod(fake, os.stat(fake).st_mode | stat.S_IXUSR)
    base = dict(os.environ, SAVAGEWIND_VR='1', XR_RUNTIME_JSON=os.path.join(T.TREE, 'build', 'vr', 'fake_xr.json'),
                FAKE_XR_LOG=os.path.join(out, 'fake_xr.log'), FAKE_XR_CAPTURE_EVERY='0',
                SAVAGEWIND_SAVE_DIR=os.path.join(out, 'save'), SAVAGEWIND_SETTINGS=ini, XDG_CONFIG_HOME=xdg,
                SAVAGEWIND_NO_ACH_REWARDS='1')
    for k in ('SAVAGEWIND_NO_LAUNCHER', 'SAVAGEWIND_HIDDEN', 'APPIMAGE', 'SWMM_LAUNCHED'):
        base.pop(k, None)
    ok = True

    def check(c, what):
        nonlocal ok
        print(('  ok   ' if c else '  FAIL ') + what)
        ok &= bool(c)

    # 1. Configuration -> SWMM+
    env = dict(base, SAVAGEWIND_LAUNCHER_SHOT='300:swmmask', SAVAGEWIND_LAUNCHER_SWMM_GO='1', SAVAGEWIND_SWMM=fake)
    with open(os.path.join(out, 'config.log'), 'wb') as log:
        p = subprocess.run([exe, '--config', 'extracted'], cwd=T.TREE, env=env, stdout=log, stderr=subprocess.STDOUT,
                           timeout=180)
    clog = open(os.path.join(out, 'config.log'), errors='replace').read()
    yml = os.path.join(xdg, 'SWMM', 'settings.yml')
    text = open(yml, errors='replace').read() if os.path.exists(yml) else ''
    for _ in range(20):
        if os.path.exists(mark):
            break
        time.sleep(0.25)
    check(os.path.exists(yml), "SWMM+'s settings.yml written (%s)" % yml)
    check("executable: '%s'" % exe in text, "it names this BOTW VR executable as the game (%s)" % text.strip().replace('\n', ' | '))
    check(os.path.exists(mark), 'SWMM+ was started')
    check('Configuration closes for SWMM+' in clog, 'Configuration closed for it (exit %d)' % p.returncode)

    # 2. SWMM+'s Launch -> the game in the headset
    overlay = os.path.join(out, 'romfs_overlay')
    os.makedirs(overlay)
    env = dict(base, SWMM_LAUNCHED='1', SAVAGEWIND_ROMFS_OVERLAY=overlay, SAVAGEWIND_CONTROL=str(a.port),
               SAVAGEWIND_SCRIPT_CLOCK='1', SAVAGEWIND_INPUT=perf_routes.CONTINUE, SAVAGEWIND_TEST_WARP='plateau')
    log = open(os.path.join(out, 'game.log'), 'wb')
    proc = subprocess.Popen([exe, 'extracted'], cwd=T.TREE, env=env, stdout=log, stderr=subprocess.STDOUT)
    game = None
    try:
        game = perf_routes.Game(a.port)
        perf_routes.wait_world(game, proc, 240)
        # (the opening's event still up 4 s after the world was there, on another card: up to 40 s for it; 2026-12-27)
        for _ in range(10):
            time.sleep(2)
            v1 = T.vr_state(game)
            time.sleep(2)
            v2 = T.vr_state(game)
            frames = v2.get('world_frames', 0) - v1.get('world_frames', 0)
            if frames > 20:
                break
        check(frames > 20, 'started by SWMM+, the game has the headset: %d world frames in 2 s' % frames)
    except Exception as e:  # noqa: BLE001
        check(False, 'the game reached the world after SWMM+ started it (%s)' % e)
    finally:
        if game:
            try:
                game.cmd('exit', ok=False)
            except Exception:  # noqa: BLE001
                pass
        time.sleep(2)
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        log.close()
    glog = open(os.path.join(out, 'game.log'), errors='replace').read()
    check('started by SWMM+: straight into the game' in glog, "the game's log says it went straight in for SWMM+")
    check('[vr] OpenXR runtime' in glog, 'in VR (an OpenXR session)')
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
