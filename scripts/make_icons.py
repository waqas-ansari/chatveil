#!/usr/bin/env python3
"""Generate ChatVeil toolbar/store icons (PNG) using only the standard library.

Design: indigo rounded square with a white eye crossed by a slash ("hidden").
Deliberately not green / not a speech bubble, to avoid resembling any messaging brand.

Usage:  python3 scripts/make_icons.py
"""
import math
import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "icons"
SIZES = (16, 32, 48, 128)
SS = 4  # supersampling factor for anti-aliasing

TOP = (99, 102, 241)     # indigo-500
BOTTOM = (67, 56, 202)   # indigo-700
PUPIL = (49, 46, 129)    # indigo-900
WHITE = (255, 255, 255)


def rounded_rect(x, y, x0, y0, x1, y1, r):
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def shade(u, v, size):
    """Return RGBA for normalized coords u,v in [0,1). Eye with a slash: 'hidden'."""
    if not rounded_rect(u, v, 0.0, 0.0, 1.0, 1.0, 0.22):
        return (0, 0, 0, 0)
    bg = tuple(round(TOP[i] + (BOTTOM[i] - TOP[i]) * v) for i in range(3))
    d = seg_dist(u, v, 0.22, 0.22, 0.78, 0.78)
    small = size <= 32       # thicker strokes so the toolbar icon stays legible
    if d <= (0.06 if small else 0.045):
        return (*WHITE, 255)
    if d <= (0.12 if small else 0.09):   # gap around the slash
        return (*bg, 255)
    # almond eye: intersection of two circles
    R, off = 0.50, 0.27
    in_eye = (u - 0.5) ** 2 + (v - 0.5 + off) ** 2 <= R * R and (u - 0.5) ** 2 + (v - 0.5 - off) ** 2 <= R * R
    if not in_eye:
        return (*bg, 255)
    if (u - 0.5) ** 2 + (v - 0.5) ** 2 <= 0.15 ** 2:
        return (*PUPIL, 255)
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
                    r, g, b, a = shade((x * SS + sx + 0.5) / n, (y * SS + sy + 0.5) / n, size)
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
