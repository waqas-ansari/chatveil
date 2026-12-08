#!/usr/bin/env python3
"""Generate ChatVeil toolbar/store icons (PNG) using only the standard library.

Design: green rounded square, white chat bubble, three soft bars inside
(the "blurred message").  Usage:  python3 scripts/make_icons.py
"""
import math
import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "icons"
SIZES = (16, 32, 48, 128)
SS = 4  # supersampling factor for anti-aliasing

GREEN = (0, 168, 132)
WHITE = (255, 255, 255)
BAR = (160, 214, 200)


def rounded_rect(x, y, x0, y0, x1, y1, r):
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def in_triangle(px, py, a, b, c):
    def sign(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
    p = (px, py)
    d1, d2, d3 = sign(p, a, b), sign(p, b, c), sign(p, c, a)
    neg = d1 < 0 or d2 < 0 or d3 < 0
    pos = d1 > 0 or d2 > 0 or d3 > 0
    return not (neg and pos)


def shade(u, v):
    """Return RGBA for normalized coords u,v in [0,1)."""
    if not rounded_rect(u, v, 0.0, 0.0, 1.0, 1.0, 0.22):
        return (0, 0, 0, 0)
    # chat bubble: circle + tail
    cx, cy, r = 0.5, 0.47, 0.31
    in_bubble = (u - cx) ** 2 + (v - cy) ** 2 <= r * r or in_triangle(
        u, v, (0.27, 0.66), (0.40, 0.75), (0.20, 0.84))
    if not in_bubble:
        return (*GREEN, 255)
    # three "blurred text" bars
    for (y, x0, x1) in ((0.38, 0.33, 0.67), (0.47, 0.33, 0.67), (0.56, 0.33, 0.56)):
        if rounded_rect(u, v, x0, y - 0.03, x1, y + 0.03, 0.03):
            return (*BAR, 255)
    return (*WHITE, 255)


def render(size):
    rows = []
    n = size * SS
    for y in range(size):
        row = bytearray([0])  # filter byte
        for x in range(size):
            acc = [0, 0, 0, 0]
            for sy in range(SS):
                for sx in range(SS):
                    r, g, b, a = shade((x * SS + sx + 0.5) / n, (y * SS + sy + 0.5) / n)
                    acc[0] += r * a
                    acc[1] += g * a
                    acc[2] += b * a
                    acc[3] += a
            a = acc[3]
            if a:
                row += bytes((round(acc[0] / a), round(acc[1] / a), round(acc[2] / a), round(a / SS / SS)))
            else:
                row += b"\0\0\0\0"
        rows.append(bytes(row))
    return b"".join(rows)


def png(size, raw):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for s in SIZES:
        (OUT / f"icon{s}.png").write_bytes(png(s, render(s)))
        print(f"wrote icons/icon{s}.png")
