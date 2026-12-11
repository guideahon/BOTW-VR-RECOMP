"""Both eyes' pictures as the headset gets them, on demand, through fake_xr's live file (FAKE_XR_LIVE) and its `shot`
command; used by test_vr_colour.py and test_vr_video.py. Every line is waited for (fake_xr's ack, sent again if none
came) and every shot for its files, so a slow frame does not lose one (the older tests wait 5 s and go on).

  sh = Shots(out)                   # before booting: sh.env() into the game's environment
  sh.send('head 0 1.7 0 0 0 0')
  left, right = sh.shot('base')     # each: stats() of that eye's picture, or None
"""
import os
import re
import time


def read_ppm(path):
    data = open(path, 'rb').read()
    head = data.split(b'\n', 3)
    w, h = map(int, head[1].split())
    return w, h, head[3]


def complete(path):
    """the PPM is there and holds all its pixels"""
    try:
        w, h, px = read_ppm(path)
        return len(px) >= w * h * 3
    except (OSError, ValueError, IndexError):
        return False


def stats(path):
    """dict: rgb (means), colour (mean max-min of a pixel's channels), sharp (mean |difference| between neighbours,
    across and down, over the picture's middle half), w, h"""
    w, h, px = read_ppm(path)
    n = w * h
    step = max(1, n // 40000) * 3
    s = [0, 0, 0]
    c = k = 0
    for i in range(0, n * 3 - 2, step):
        r, g, b = px[i], px[i + 1], px[i + 2]
        s[0] += r
        s[1] += g
        s[2] += b
        c += max(r, g, b) - min(r, g, b)
        k += 1
    d = m = 0
    ys = range(h // 4, 3 * h // 4, max(1, h // 200))
    for y in ys:
        row = y * w * 3
        for x in range(w // 4, 3 * w // 4 - 1):
            i = row + x * 3 + 1   # (green)
            d += abs(px[i] - px[i + 3]) + abs(px[i] - px[i + w * 3])
            m += 2
    return {'rgb': [v / k for v in s], 'colour': c / k, 'sharp': d / m if m else 0, 'w': w, 'h': h}


class Shots:
    def __init__(self, out):
        self.out = out
        self.live = os.path.join(out, 'fake_xr_live.txt')
        self.cap = os.path.join(out, 'cap')
        self.seq = 0
        os.makedirs(out, exist_ok=True)
        for p in (self.live, self.live + '.ack'):
            if os.path.exists(p):
                os.unlink(p)

    def env(self):
        return {'FAKE_XR_LIVE': self.live, 'FAKE_XR_CAPTURE_EVERY': '0'}

    def send(self, *lines):
        for _ in range(4):
            self.seq += 1
            with open(self.live, 'w') as f:
                f.write('seq {}\n{}\n'.format(self.seq, '\n'.join(lines)))
            until = time.monotonic() + 8
            while time.monotonic() < until:
                try:
                    with open(self.live + '.ack') as f:
                        if int(f.read().split()[0]) >= self.seq:
                            return True
                except (OSError, ValueError, IndexError):
                    pass
                time.sleep(0.05)
        return False

    def shot(self, tag, head='head 0 1.7 0 0 0 0'):
        """(left, right) stats of the projection layer's two views, or None"""
        if os.path.isdir(self.cap):
            for f in os.listdir(self.cap):
                if f.startswith(tag + '_'):
                    os.unlink(os.path.join(self.cap, f))
        self.send(head, 'shot ' + tag)
        until = time.monotonic() + 20
        while time.monotonic() < until:
            names = os.listdir(self.cap) if os.path.isdir(self.cap) else []
            for f in sorted(names):
                if re.fullmatch(re.escape(tag) + r'_layer(\d+)_view1\.ppm', f):
                    left = os.path.join(self.cap, f.replace('_view1', '_view0'))
                    right = os.path.join(self.cap, f)
                    if complete(left) and complete(right):   # (fake_xr may still be writing them)
                        return stats(left), stats(right)
            time.sleep(0.2)
        return None
