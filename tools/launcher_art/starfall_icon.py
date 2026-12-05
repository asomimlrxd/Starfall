# Orbitals PC Recomp, a work based on SwitchRecomp by MZ Labs. GNU AGPL v3.0 with the additional terms of NOTICE.txt (LICENSE.txt).
"""Draw Starfall's icon (launcher/assets/starfall-icon.png and starfall.ico): a night disc with its rim, an orbit, and a falling star
with its trail, in the title screen's colours. Plain Python, no Pillow.

  python -B tools/launcher_art/starfall_icon.py [--out launcher/assets]"""
import argparse
import math
import struct
import sys
import zlib
from pathlib import Path

NIGHT, RIM, CREAM, ORANGE, RED, STAR = (6, 18, 30), (43, 106, 114), (236, 195, 178), (242, 138, 58), (224, 56, 58), (255, 241, 230)
SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)
TILT = math.radians(-24)
HEAD, TAIL = (-0.22, 0.24), (0.74, -0.70)   # the falling star, and where its trail starts


def colour_at(x, y):
    """The colour of a point of the icon (x, y from -1 to 1, y down), or None outside it."""
    r = math.hypot(x, y)
    if r > 0.97:
        return None
    out = RIM if r > 0.89 else NIGHT
    c, s = math.cos(TILT), math.sin(TILT)
    ox, oy = x * c + y * s, -x * s + y * c   # the orbit's own axes
    if abs(math.hypot(ox / 0.80, oy / 0.30) - 1) * 0.30 < 0.035 and r <= 0.89:
        out = CREAM
    hx, hy = HEAD
    dx, dy = TAIL[0] - hx, TAIL[1] - hy
    t = ((x - hx) * dx + (y - hy) * dy) / (dx * dx + dy * dy)
    if 0 <= t <= 1 and abs((x - hx) * dy - (y - hy) * dx) / math.hypot(dx, dy) < 0.15 * (1 - t):
        out = ORANGE if t < 0.55 else RED
    if (abs(x - hx) / 0.40) ** 0.52 + (abs(y - hy) / 0.40) ** 0.52 <= 1:
        out = STAR
    return out


def pixels(size, k=4):
    """RGBA rows of the icon at size x size, k x k points a pixel."""
    rows = []
    for py in range(size):
        row = bytearray()
        for px in range(size):
            total, hits = [0, 0, 0], 0
            for j in range(k):
                for i in range(k):
                    found = colour_at((px + (i + 0.5) / k) / size * 2 - 1, (py + (j + 0.5) / k) / size * 2 - 1)
                    if found:
                        hits += 1
                        total = [a + b for a, b in zip(total, found)]
            row += bytes((*(round(a / hits) for a in total), round(255 * hits / k / k))) if hits else bytes(4)
        rows.append(bytes(row))
    return rows


def png(size, rows):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + row for row in rows), 9)) + chunk(b"IEND", b""))


def bitmap(size, rows):
    """The icon as an icon file holds one: a bitmap from its last row to its first, then a mask. (Tk reads no PNG in an icon.)"""
    data = b"".join(bytes(b for x in range(size) for b in (row[4 * x + 2], row[4 * x + 1], row[4 * x], row[4 * x + 3])) for row in reversed(rows))
    stride = (size + 31) // 32 * 4
    mask = bytearray(stride * size)
    for y, row in enumerate(reversed(rows)):
        for x in range(size):
            if row[4 * x + 3] == 0:
                mask[y * stride + x // 8] |= 0x80 >> (x % 8)
    return struct.pack("<IiiHHIIiiII", 40, size, 2 * size, 1, 32, 0, len(data) + len(mask), 0, 0, 0, 0) + data + bytes(mask)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[2] / "launcher" / "assets")
    args = parser.parse_args()
    drawn = {size: pixels(size) for size in SIZES}
    (args.out / "starfall-icon.png").write_bytes(png(256, drawn[256]))
    pictures = {size: png(size, rows) if size == 256 else bitmap(size, rows) for size, rows in drawn.items()}   # the largest as PNG
    offset, head = 6 + 16 * len(SIZES), struct.pack("<HHH", 0, 1, len(SIZES))
    for size in SIZES:
        head += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(pictures[size]), offset)
        offset += len(pictures[size])
    (args.out / "starfall.ico").write_bytes(head + b"".join(pictures[size] for size in SIZES))
    print(f"  starfall-icon.png, starfall.ico ({', '.join(map(str, SIZES))})")


if __name__ == "__main__":
    sys.exit(main())
