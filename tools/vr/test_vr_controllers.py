#!/usr/bin/env python3
"""C29: every controller's bindings taken by the runtime (2026-12-18).

A runtime refuses a whole interaction profile's suggested bindings when one path is not the profile's, or when the
profile comes with an extension the app did not enable (Pico 4 / Neo 3: XR_BD_controller_interaction; Vive Cosmos:
XR_HTC_vive_cosmos_controller_interaction) - that controller then has none of the game's controls, unless the runtime
maps another profile onto it. Until 2026-12-18 neither extension was enabled.

fake_xr checks every suggested path against the OpenXR spec's list for the profile and refuses as a runtime does
(fake_xr.log: "profile ... refused" / "bindings taken"). The game boots into the world once with the controllers'
extensions offered (every profile must be taken: Touch, Index, Windows MR, Vive, Vive Cosmos, Pico 4, Pico Neo 3, the
simple one, Steam Frame), once without them (their three profiles left out, the rest taken, the game still in play).

    tools/vr/test_vr_controllers.py --exe <exe> --save <save> --out build/vr/controllers [--env NAME=value ...]
"""
import argparse
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, 'bench'), HERE, os.path.dirname(HERE)]
import common

PROFILES = ['khr/simple_controller', 'oculus/touch_controller', 'valve/index_controller',
            'microsoft/motion_controller', 'htc/vive_controller', 'htc/vive_cosmos_controller',
            'bytedance/pico4_controller', 'bytedance/pico_neo3_controller', 'valve/frame_controller_valve']
WITH_EXT = {'htc/vive_cosmos_controller', 'bytedance/pico4_controller', 'bytedance/pico_neo3_controller'}


def read(path):
    try:
        return open(path, errors='replace').read()
    except OSError:
        return ''


def run(a, out, env):
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    game, proc, log = common.launch(a, out, extra_env=env)
    alive = False
    try:
        common.ready(game, proc, 180, settle=4)
        v = game.cmd('vr', ok=False, timeout=60)
        alive = proc.poll() is None and isinstance(v, dict) and v.get('world_view') is True
    finally:
        common.stop(game, proc, log)
    fx = read(os.path.join(out, 'fake_xr.log'))
    gl = read(os.path.join(out, 'game.log'))
    taken = set(re.findall(r'^profile /interaction_profiles/(\S+): \d+ bindings taken', fx, re.M))
    refused = re.findall(r'^profile /interaction_profiles/(\S+) refused: (.*)$', fx, re.M)
    left_out = set(re.findall(r'^\[vr\] controllers: /interaction_profiles/(\S+) left out', gl, re.M))
    return alive, taken, refused, left_out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exe', required=True)
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--data', default=os.path.dirname(os.path.dirname(HERE)))
    ap.add_argument('--port', type=int, default=7906)
    ap.add_argument('--visible', action='store_true')
    ap.add_argument('--env', nargs='*', default=[])
    ap.add_argument('--ini', nargs='*', default=[])
    a = ap.parse_args()
    a.exe, a.save, a.data, out = (os.path.abspath(x) for x in (a.exe, a.save, a.data, a.out))
    fails = []
    for name, env, want in (('offered', [], set(PROFILES)),
                            ('not offered', ['FAKE_XR_CONTROLLER_EXTS=0'], set(PROFILES) - WITH_EXT)):
        alive, taken, refused, left_out = run(a, os.path.join(out, name.replace(' ', '_')), env + a.env)
        print('%-12s in play %s; taken %d: %s' % (name, alive, len(taken), ' '.join(sorted(taken))))
        for p, why in refused:
            print('             refused %s: %s' % (p, why))
        if not alive:
            fails.append('%s: the game did not get into play' % name)
        if taken != want:
            fails.append('%s: profiles not taken: %s' % (name, ' '.join(sorted(want - taken)) or '-'))
        if any(p not in WITH_EXT or name == 'offered' for p, _ in refused):
            fails.append('%s: refused: %s' % (name, '; '.join('%s (%s)' % r for r in refused)))
        if left_out != set(PROFILES) - want:
            fails.append('%s: the game says left out: %s' % (name, ' '.join(sorted(left_out)) or '-'))
    for f in fails:
        print('FAIL', f)
    print('PASS' if not fails else '%d failures' % len(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
