#!/usr/bin/env python3
"""The VR build's sources read by a compiler for Windows, from Linux (clang --target=x86_64-w64-mingw32 -fsyntax-only, a few
seconds): alpha 2026.12.27.1 went out without its Windows zip for an #include left inside #ifdef __linux__ and a variable
called `far`, a macro of windows.h. Nothing is linked or run. Needs clang, mingw-w64's headers and zlib's.

  python3 tools/vr/check_windows.py [DEPS, build/linux/x86_64/deps by default]
"""
import concurrent.futures
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

TARGET = 'x86_64-w64-mingw32'
# (what the Windows build defines, and what an older mingw-w64 needs besides)
FLAGS = ['--target=' + TARGET, '-fsyntax-only', '-w', '-D_WIN32_WINNT=0x0A00', '-D_FILE_OFFSET_BITS=64',
         '-DWIN32_LEAN_AND_MEAN', '-D_POSIX_THREAD_SAFE_FUNCTIONS', '-mavx2', '-mfma']


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    deps = sys.argv[1] if len(sys.argv) > 1 else 'build/linux/x86_64/deps'
    if not shutil.which('clang') or not os.path.exists('/usr/%s/include/windows.h' % TARGET):
        print('skipped: no clang or no mingw-w64')
        return 0
    plan = subprocess.run(['make', '-B', '-n', 'VR=1', 'DEPS=' + deps, 'B=build/native-vr'], capture_output=True, text=True).stdout
    files = {}
    for line in plan.splitlines():
        m = re.search(r' -c (runtime/\S+\.(?:c|cpp|mm))\b', line)
        if m and not re.search(r'platform/(linux|macos)|deck_imu|appimage', m[1]):
            files[m[1]] = line
    with tempfile.TemporaryDirectory() as inc:
        for h in ('zlib.h', 'zconf.h'):
            for d in ('/usr/include', '/usr/include/x86_64-linux-gnu'):
                if os.path.exists(os.path.join(d, h)):
                    shutil.copy(os.path.join(d, h), inc)

        def check(item):
            f, line = item
            args, skip = [], False
            for x in shlex.split(line.split('&&')[-1])[1:]:
                if skip:
                    skip = False
                elif x in ('-o', '-MF'):
                    skip = True
                elif x not in ('-c', f) and not x.startswith(('-MM', '-MP', '-march', '-fPIC', '-fprofile', '-D_GNU')) and '/usr/' not in x:
                    args.append(x)
            r = subprocess.run(['clang' if f.endswith('.c') else 'clang++', *FLAGS, '-I' + inc, *args, f], capture_output=True, text=True)
            return f, [e for e in r.stderr.splitlines() if 'error' in e][:5] if r.returncode else []

        with concurrent.futures.ThreadPoolExecutor(min(10, os.cpu_count() or 1)) as pool:
            bad = [(f, e) for f, e in pool.map(check, files.items()) if e]
    for f, errors in bad:
        print('  FAIL', f)
        for e in errors:
            print('      ', e)
    ok = len(files) > 150 and not bad
    print('%d files read for Windows, %d with errors' % (len(files), len(bad)))
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
