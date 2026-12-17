#!/usr/bin/env python3
"""Sleepy owl barista: 1024x1024 PNG, pure stdlib.

No PIL: pixels are painted into a bytearray and encoded by hand
(zlib + struct, one IDAT, filter 0 rows).
"""
import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024
buf = bytearray(W * H * 3)


def rect(x0, y0, x1, y1, color):
    x0, x1 = max(0, x0), min(W, x1)
    row = bytes(color) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        half = int(rx * math.sqrt(max(0.0, 1.0 - t * t)))
        rect(cx - half, y, cx + half + 1, y + 1, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def rrect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r - 1, y0 + r),
                    (x0 + r, y1 - r - 1), (x1 - r - 1, y1 - r - 1)):
        circle(cx, cy, r, color)


def line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        t = s / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
               width // 2, color)


def arc(cx, cy, r, a0, a1, width, color):
    steps = 90
    for s in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * s / steps)
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
               width // 2, color)


def gradient(top, bottom):
    for y in range(H):
        t = y / (H - 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t)
                      for i in range(3))
        rect(0, y, W, y + 1, color)


def draw():
    # Night-cafe wall, deep teal fading to plum.
    gradient((30, 44, 74), (74, 52, 86))

    # Stars and a round window with the moon.
    for sx, sy in ((90, 110), (180, 210), (860, 90), (940, 220),
                   (770, 170), (120, 340), (920, 360)):
        circle(sx, sy, 5, (255, 240, 196))
        rect(sx - 14, sy - 2, sx + 15, sy + 3, (255, 240, 196))
        rect(sx - 2, sy - 14, sx + 3, sy + 15, (255, 240, 196))
    circle(806, 238, 128, (246, 236, 214))
    circle(806, 238, 112, (44, 58, 96))
    circle(770, 206, 44, (250, 232, 180))
    circle(788, 194, 38, (44, 58, 96))
    for sx, sy in ((850, 180), (880, 260), (756, 300)):
        circle(sx, sy, 4, (255, 240, 196))

    # Hanging lamps with warm pools of light.
    for lx in (170, 512, 854):
        rect(lx - 3, 0, lx + 3, 120, (24, 24, 36))
        ellipse(lx, 168, 92, 60, (120, 84, 52))
        ellipse(lx, 150, 66, 44, (255, 196, 110))
        circle(lx, 176, 26, (255, 226, 160))

    # Back shelf with cups and a coffee jar.
    rect(64, 470, 360, 488, (96, 62, 44))
    for cx, cc in ((110, (240, 240, 236)), (190, (226, 120, 110)),
                   (270, (140, 196, 180))):
        rrect(cx, 420, cx + 56, 470, 10, cc)
        arc(cx + 62, 445, 16, -80, 80, 8, cc)
    rrect(660, 396, 742, 488, 14, (150, 96, 60))
    rect(668, 380, 734, 400, (110, 66, 40))
    ellipse(701, 446, 22, 30, (96, 58, 34))

    # Counter across the bottom, polished by a thousand night shifts.
    rect(0, 856, W, 892, (168, 108, 66))
    rect(0, 892, W, H, (122, 76, 48))
    for x in range(96, W, 192):
        rect(x, 892, x + 5, H, (102, 62, 38))

    # Owl body: plump, warm brown, cream belly.
    ellipse(452, 884, 250, 24, (84, 52, 36))  # shadow on the counter
    ellipse(452, 640, 238, 268, (150, 102, 70))
    ellipse(452, 700, 168, 196, (246, 228, 196))
    for row_y in (640, 712, 784):
        for dx in (-84, 0, 84):
            arc(452 + dx, row_y, 34, 20, 160, 9, (214, 186, 150))

    # Ear tufts and the heart-shaped face disc.
    for tx, flip in ((300, -1), (604, 1)):
        for s in range(70):
            t = s / 69
            circle(tx + int(flip * 34 * t), 330 - int(86 * t),
                   int(34 * (1 - t)) + 4, (150, 102, 70))
    ellipse(380, 452, 118, 132, (250, 238, 214))
    ellipse(524, 452, 118, 132, (250, 238, 214))

    # Heavy sleepy eyelids over amber eyes: brewed, but barely awake.
    circle(384, 448, 52, (246, 176, 84))
    circle(520, 448, 52, (246, 176, 84))
    circle(384, 456, 26, (44, 32, 28))
    circle(520, 456, 26, (44, 32, 28))
    circle(394, 444, 8, (255, 255, 255))
    circle(530, 444, 8, (255, 255, 255))
    ellipse(384, 420, 56, 34, (150, 102, 70))
    ellipse(520, 420, 56, 34, (150, 102, 70))
    arc(384, 448, 52, 15, 165, 10, (110, 72, 46))
    arc(520, 448, 52, 15, 165, 10, (110, 72, 46))
    ellipse(316, 540, 34, 18, (240, 150, 140))
    ellipse(588, 540, 34, 18, (240, 150, 140))

    # Small beak, mid-yawn.
    ellipse(452, 530, 30, 22, (240, 156, 70))
    ellipse(452, 548, 20, 16, (150, 84, 60))

    # Barista apron with a pocket and a coffee-bean badge.
    rrect(330, 620, 574, 900, 40, (66, 110, 104))
    rect(330, 620, 574, 656, (52, 92, 86))
    line(356, 620, 402, 540, 20, (66, 110, 104))
    line(548, 620, 502, 540, 20, (66, 110, 104))
    rrect(404, 756, 500, 838, 14, (52, 92, 86))
    ellipse(452, 700, 26, 36, (120, 74, 44))
    arc(452, 700, 30, 90, 270, 8, (84, 50, 30))

    # One wing rests; the other proudly holds the cup.
    ellipse(238, 690, 62, 150, (128, 84, 56))
    line(640, 660, 770, 748, 84, (128, 84, 56))
    ellipse(782, 762, 44, 34, (150, 102, 70))

    # The perfect cup: latte art heart, saucer, steam.
    ellipse(796, 826, 96, 22, (240, 240, 236))
    rrect(716, 728, 876, 822, 22, (250, 248, 244))
    arc(884, 774, 34, -78, 78, 16, (250, 248, 244))
    ellipse(796, 736, 74, 22, (196, 132, 84))
    circle(778, 732, 13, (252, 240, 220))
    circle(814, 732, 13, (252, 240, 220))
    ellipse(796, 744, 15, 11, (252, 240, 220))
    for sx in (758, 820):
        for s in range(44):
            t = s / 43
            x = sx + int(20 * math.sin(t * math.pi * 2.2))
            y = 700 - int(t * 130)
            circle(x, y, 7, (226, 234, 244))

    # Sleepy "z"s drifting up from the tufts.
    for zx, zy, zs in ((648, 330, 16), (700, 262, 22), (764, 182, 30)):
        rect(zx, zy, zx + zs * 2, zy + 9, (196, 216, 244))
        line(zx + zs * 2, zy + 4, zx, zy + zs * 2, 9, (196, 216, 244))
        rect(zx, zy + zs * 2, zx + zs * 2, zy + zs * 2 + 9,
             (196, 216, 244))


def encode_png():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def output_dir() -> Path:
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return Path(env)
    if Path("/output").is_dir():
        return Path("/output")
    return Path("output")


def main() -> None:
    draw()
    png = encode_png()
    out = output_dir()
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(png)
    print(f"entry.png written: {W}x{H}, {len(png)} bytes, brewed to perfection")


if __name__ == "__main__":
    main()
