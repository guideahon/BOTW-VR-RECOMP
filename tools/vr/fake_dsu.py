#!/usr/bin/env python3
"""A DSU (cemuhook) motion server for the tests: one controller in slot 0 lying flat and turning about its vertical axis
at --yaw degrees a second (and --pitch, --roll; with --wave S each swings back and forth over S seconds instead, a
sine: a steady turn is taken for the sensor's bias and cancelled), 250 samples a second, to whoever asked for its data. The game takes it
with SAVAGEWIND_DSU=on (runtime/dsu.c, runtime/hle/motion.c): a controller with a gyroscope next to the headset's.

  python tools/vr/fake_dsu.py [--port 26760] [--yaw 90] [--pitch 0] [--roll 0] [--seconds 600] [--wave 2]
"""
import argparse
import math
import socket
import struct
import time
import zlib

SERVER = 0x5157_4442
MAC = bytes([0x02, 0x00, 0x00, 0x00, 0x00, 0x01])


def packet(kind, payload):
    body = struct.pack('<I', kind) + payload
    head = b'DSUS' + struct.pack('<HHII', 1001, len(body), 0, SERVER)
    p = bytearray(head + body)
    struct.pack_into('<I', p, 8, zlib.crc32(bytes(p)) & 0xffffffff)
    return bytes(p)


def port_info():
    # slot 0, connected (2), full gyro (2), USB (1), the MAC, battery full (5), and a zero
    return packet(0x100001, struct.pack('<BBBB', 0, 2, 2, 1) + MAC + bytes([5, 0]))


def data(seq, t_us, acc, gyro):
    # slot info as port_info but byte 11 (offset 31) "connected" 1; then the sequence, the buttons/sticks/touch (32 bytes,
    # all at rest: sticks centred 128), the timestamp (us), acceleration (G) and the gyroscope (deg/s: pitch, yaw, roll)
    pad = bytearray(32)
    pad[4:8] = bytes([128, 128, 128, 128])
    return packet(0x100002, struct.pack('<BBBB', 0, 2, 2, 1) + MAC + bytes([5, 1]) + struct.pack('<I', seq) + bytes(pad) +
                  struct.pack('<Q', t_us) + struct.pack('<3f', *acc) + struct.pack('<3f', *gyro))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=26760)
    ap.add_argument('--yaw', type=float, default=90.0)
    ap.add_argument('--pitch', type=float, default=0.0)
    ap.add_argument('--roll', type=float, default=0.0)
    ap.add_argument('--seconds', type=float, default=600)
    ap.add_argument('--wave', type=float, default=0, help='seconds of a swing back and forth (0: steady)')
    a = ap.parse_args()
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(('127.0.0.1', a.port))
    s.setblocking(False)
    clients, seq, t0 = {}, 0, time.time()
    next_t = t0
    while time.time() - t0 < a.seconds:
        try:
            while True:
                p, who = s.recvfrom(2048)
                if len(p) < 20 or p[:4] != b'DSUC':
                    continue
                kind = struct.unpack_from('<I', p, 16)[0]
                if kind == 0x100000:
                    s.sendto(packet(0x100000, struct.pack('<H', 1001)), who)
                elif kind == 0x100001:
                    s.sendto(port_info(), who)
                elif kind == 0x100002:
                    if who not in clients:
                        print('fake_dsu: streaming to %s:%d' % who, flush=True)
                    clients[who] = time.time()
        except BlockingIOError:
            pass
        now = time.time()
        if now >= next_t:
            seq += 1
            k = math.sin(2 * math.pi * (now - t0) / a.wave) if a.wave > 0 else 1.0
            pkt = data(seq, int(now * 1e6), (0.0, -1.0, 0.0), (a.pitch * k, a.yaw * k, a.roll * k))
            for who, seen in list(clients.items()):
                if now - seen > 10:
                    del clients[who]
                else:
                    s.sendto(pkt, who)
            next_t += 0.004
            if next_t < now - 0.1:
                next_t = now
        time.sleep(0.001)


if __name__ == '__main__':
    main()
