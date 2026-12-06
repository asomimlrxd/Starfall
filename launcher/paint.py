# Orbitals PC Recomp, a work based on SwitchRecomp by MZ Labs. GNU AGPL v3.0 with the additional terms of NOTICE.txt (LICENSE.txt).
"""Flat shapes with smooth edges, which Tk's own do not have: plates with cut corners, sparkles, small icons. Each is made once, at the
screen's scale, and kept as a picture. One colour each, like the panels of a ship's console they are for."""
import base64
import math
import struct
import tkinter as tk
import zlib
from functools import lru_cache

from . import look

_root, _kept = None, {}   # a picture belongs to the Tk application it was made in


def use(root):
    """Make the pictures for this window."""
    global _root
    if root is not _root:
        _root = root
        _kept.clear()


def rgb(colour):
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    """The colour t of the way from a to b."""
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(rgb(a), rgb(b)))


def png(w, h, rows):
    """A PNG of rows of RGBA bytes."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + row for row in rows), 1)) + chunk(b"IEND", b""))


def picture(key, make):
    if key not in _kept:
        _kept[key] = tk.PhotoImage(master=_root, data=base64.b64encode(make()))
    return _kept[key]


def _cut(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def _rgba(colour, alpha):
    return bytes((*rgb(colour), round(_cut(alpha) * 255)))


@lru_cache(maxsize=256)
def _plate(w, h, cut, colour, slab, slab_colour):
    first, main = rgb(slab_colour or colour), rgb(colour)
    root2 = math.sqrt(2)
    rows = []
    for y in range(h):
        cy = y + 0.5

        def pixel(x):
            cx = x + 0.5
            inside = min(cx, w - cx, cy, h - cy, (cx + cy - cut) / root2, (w - cx + h - cy - cut) / root2)
            share = _cut(0.5 + cx - slab) if slab else 1.0
            return bytes((*(round(a + (b - a) * share) for a, b in zip(first, main)), round(_cut(inside + 0.5) * 255)))

        low, high = int(max(0.0, cut - cy) + slab) + 3, int(w - max(0.0, cut - (h - cy))) - 2
        rows.append(b"".join(pixel(x) for x in range(min(low, w))) + bytes((*main, 255)) * max(0, high - low)
                    + b"".join(pixel(x) for x in range(max(low, high), w)))
    return png(w, h, rows)


def plate(w, h, cut, colour, slab=0, slab_colour=None):
    """A plate with its top left and bottom right corners cut by `cut` pixels. slab: how much of its left is of another colour."""
    args = (int(w), int(h), int(cut), colour, int(slab), slab_colour)
    return picture(("plate", *args), lambda: _plate(*args))


@lru_cache(maxsize=64)
def _shape(kind, size, colour, scale=4):
    """Small shapes: how much of each pixel they cover, from `scale` x `scale` points in it."""
    inside = {"dot": lambda x, y: x * x + y * y <= 1,
              "sparkle": lambda x, y: abs(x) ** 0.52 + abs(y) ** 0.52 <= 1,
              "next": lambda x, y: -0.62 <= x and abs(y) <= (0.86 - x) * 0.60,
              "before": lambda x, y: x <= 0.62 and abs(y) <= (0.86 + x) * 0.60,
              "ring": lambda x, y: 0.50 <= x * x + y * y <= 1}[kind]
    rows = []
    for py in range(size):
        row = b""
        for px_ in range(size):
            hits = sum(inside(((px_ + (i + 0.5) / scale) / size) * 2 - 1, ((py + (j + 0.5) / scale) / size) * 2 - 1)
                       for i in range(scale) for j in range(scale))
            row += _rgba(colour, hits / scale ** 2)
        rows.append(row)
    return png(size, size, rows)


def shape(kind, size, colour):
    """A dot, a ring, a sparkle, a pointer (next, before), `size` pixels wide."""
    args = (kind, max(1, round(size)), colour)
    return picture(("shape", *args), lambda: _shape(*args))


def arc(cx, cy, r, start, end, steps=10):
    return [(cx + r * math.cos(math.radians(start + (end - start) * i / steps)), cy + r * math.sin(math.radians(start + (end - start) * i / steps)))
            for i in range(steps + 1)]


# the icons' lines, on a square of 24
ICONS = {
    "pad": [[(7.4, 7.4), (16.6, 7.4), *arc(16.6, 11.4, 4.0, -90, 10, 8), (21.6, 15.8), *arc(19.6, 16.4, 2.1, -10, 140, 7), (15.4, 14.8),
             (8.6, 14.8), (6.0, 17.8), *arc(4.4, 16.4, 2.1, 40, 190, 7), (3.4, 12.1), *arc(7.4, 11.4, 4.0, 170, 270, 8)],
            [(7.6, 9.8), (7.6, 12.6)], [(6.2, 11.2), (9.0, 11.2)], arc(15.4, 10.2, 0.35, 0, 360, 8), arc(17.1, 12.0, 0.35, 0, 360, 8)],
    "keys": [[(2.5, 6.5), (21.5, 6.5), (21.5, 17.5), (2.5, 17.5), (2.5, 6.5)], *[[(x, y), (x + 1.2, y)] for y in (9.8, 12.6)
             for x in (5.4, 9.4, 13.4, 17.4)], [(7.5, 15.2), (16.5, 15.2)]],
}


@lru_cache(maxsize=128)
def _icon(name, size, colour, width):
    scale = size / 24
    lines = [[(x * scale, y * scale) for x, y in path] for path in ICONS[name]]
    rows = []
    for y in range(size):
        row = b""
        for x in range(size):
            best = 1e9
            for path in lines:
                for (ax, ay), (bx, by) in zip(path, path[1:]):
                    dx, dy = bx - ax, by - ay
                    t = _cut(((x + 0.5 - ax) * dx + (y + 0.5 - ay) * dy) / max(1e-9, dx * dx + dy * dy))
                    best = min(best, (x + 0.5 - ax - t * dx) ** 2 + (y + 0.5 - ay - t * dy) ** 2)
            row += _rgba(colour, width * scale / 2 + 0.5 - math.sqrt(best))
        rows.append(row)
    return png(size, size, rows)


def icon(name, colour, size=20, width=2.0):
    args = (name, look.px(size), colour, width)
    return picture(("icon", *args), lambda: _icon(*args))
