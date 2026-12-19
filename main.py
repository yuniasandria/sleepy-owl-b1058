"""Sleepy owl barista pouring a crooked-heart latte. Stdlib-only PNG painter."""
import math, os, struct, zlib
from pathlib import Path

W = H = 1024
px = bytearray(W * H * 3)

def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)

def span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(math.ceil(x0))); x1 = min(W - 1, int(math.floor(x1)))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, c)

def ring(cx, cy, rx, ry, thick, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        irx, iry = rx - thick, ry - thick
        ti = (y - cy) / iry if iry > 0 else 2
        if abs(ti) <= 1:
            idx = irx * math.sqrt(1 - ti * ti)
            span(y, cx - dx, cx - idx, c)
            span(y, cx + idx, cx + dx, c)
        else:
            span(y, cx - dx, cx + dx, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], c)

def capsule(x0, y0, x1, y1, r, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / max(2, r * 0.4)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, c)

def rrect(x0, y0, x1, y1, r, c):
    poly([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
          (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)], c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, c)

def heart(cx, cy, s, c, tilt=0.0, squash=1.0):
    pts = []
    for i in range(90):
        t = 2 * math.pi * i / 90
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        # lopsided: stretch the left lobe, shrink the right one
        x = x * (1.35 if x < 0 else 0.55)
        xr = x * math.cos(tilt) + y * math.sin(tilt)
        yr = -x * math.sin(tilt) + y * math.cos(tilt)
        pts.append((cx + xr * s, cy - yr * s * squash))
    poly(pts, c)

# palette
CREAM = (250, 238, 214); WALL = (246, 224, 188); NAVY = (38, 48, 84)
INK = (74, 48, 34); CARAMEL = (176, 116, 66); CARAMEL_D = (146, 90, 48)
FACE = (252, 240, 216); TEAL = (38, 128, 128); TEAL_D = (28, 102, 104)
TERRA = (196, 92, 60); TERRA_D = (164, 70, 44); COFFEE = (92, 54, 34)
FOAM = (255, 248, 230); ORANGE = (238, 138, 44); PINK = (244, 168, 152)
STEEL = (196, 206, 214); STEEL_D = (140, 154, 166); WHITE = (255, 255, 255)
WOOD = (150, 102, 64); WOOD_D = (122, 80, 48)

# background: warm wall, arched night window, counter
for y in range(H):
    t = y / H
    span(y, 0, W - 1, (int(250 - 14 * t), int(238 - 26 * t), int(214 - 34 * t)))
ellipse(838, 196, 150, 176, NAVY)
ellipse(838, 196, 150, 176, NAVY)
ring(838, 196, 158, 184, 14, WOOD)
ellipse(800, 150, 52, 52, (250, 226, 150))          # crescent moon
ellipse(826, 138, 48, 48, NAVY)
for sx, sy, sr in ((742, 96, 7), (910, 110, 6), (884, 262, 7), (756, 282, 6), (930, 196, 5)):
    ellipse(sx, sy, sr, sr, (250, 230, 170))
poly([(0, 900), (W, 900), (W, H), (0, H)], WOOD)    # counter
span(900, 0, W - 1, WOOD_D)
for i in range(4):
    span(930 + i * 26, 0, W - 1, WOOD_D)

# owl body (huge, left of centre)
ellipse(408, 548, 312, 352, INK)
ellipse(408, 540, 300, 340, CARAMEL)
# ruffled ear tufts
for pts in ([(150, 300), (196, 128), (268, 252)], [(238, 238), (316, 104), (352, 238)],
            [(470, 232), (560, 116), (574, 268)], [(574, 286), (676, 196), (648, 340)]):
    poly(pts, CARAMEL_D)
for pts in ([(168, 292), (204, 168), (252, 250)], [(500, 228), (552, 152), (556, 256)]):
    poly(pts, CARAMEL)
# face: two cream discs + chin
ellipse(318, 428, 132, 128, FACE)
ellipse(508, 428, 132, 128, FACE)
ellipse(413, 522, 120, 92, FACE)
# belly feathers peeking below apron sides
ellipse(408, 800, 210, 130, FACE)
# wide earnest eye (left)
ellipse(322, 434, 58, 62, WHITE)
ellipse(336, 446, 30, 34, INK)
ellipse(346, 432, 11, 13, WHITE)
ring(322, 434, 58, 62, 7, INK)
# half-shut sleepy eye (right): droopy lid over most of the eye
ellipse(506, 434, 58, 62, WHITE)
ellipse(492, 452, 26, 28, INK)
ellipse(500, 442, 9, 11, WHITE)
lid = [(506 + 66 * math.cos(a), 434 + 70 * math.sin(a))
       for a in [math.pi + i * math.pi / 24 for i in range(25)]]
lid += [(572, 448), (540, 466), (506, 472), (472, 466), (440, 448)]
poly(lid, CARAMEL)
capsule(446, 450, 566, 450, 8, INK)
for lx in (466, 506, 546):
    capsule(lx, 450, lx - 6, 474, 6, INK)
# sleepy brow over wide eye, cheeks, beak
capsule(262, 356, 382, 342, 11, CARAMEL_D)
ellipse(238, 534, 44, 28, PINK)
ellipse(592, 534, 44, 28, PINK)
poly([(378, 500), (448, 500), (413, 552)], ORANGE)
capsule(413, 500, 413, 540, 5, (204, 108, 32))
# speckles on forehead
for sx, sy in ((360, 300), (420, 282), (478, 300), (392, 330), (448, 330)):
    ellipse(sx, sy, 10, 6, CARAMEL_D)

# apron (teal, straps, pocket, crooked heart pin)
capsule(300, 560, 268, 690, 20, TEAL_D)
capsule(528, 560, 560, 690, 20, TEAL_D)
poly([(252, 668), (574, 668), (610, 920), (216, 920)], INK)
poly([(262, 676), (564, 676), (598, 912), (228, 912)], TEAL)
poly([(262, 676), (564, 676), (572, 736), (254, 736)], TEAL_D)
rrect(356, 792, 470, 884, 18, TEAL_D)
rrect(366, 802, 460, 874, 14, TEAL)
heart(532, 700, 1.5, (232, 84, 84), tilt=0.5)
# left wing resting, sleepy droop
ellipse(150, 700, 74, 150, INK)
ellipse(156, 694, 64, 140, CARAMEL_D)
for i in range(3):
    capsule(128 + i * 26, 760, 122 + i * 26, 822, 7, INK)
# feet on counter
ellipse(300, 934, 62, 24, ORANGE)
ellipse(520, 934, 62, 24, ORANGE)

# right wing reaching out holding the pitcher
capsule(560, 640, 712, 520, 52, INK)
capsule(560, 640, 712, 520, 42, CARAMEL_D)
# tilted steel pitcher, spout pointing down at the mug
poly([(676, 408), (806, 452), (770, 596), (664, 566)], INK)
poly([(686, 420), (794, 460), (762, 584), (674, 556)], STEEL)
poly([(686, 420), (794, 460), (786, 500), (680, 466)], STEEL_D)
poly([(794, 460), (852, 512), (786, 512)], STEEL)          # spout
ring(676, 492, 34, 52, 13, STEEL_D)                          # handle
ellipse(712, 540, 30, 44, CARAMEL)                           # wing tip gripping
# milk stream from spout into the mug
capsule(838, 518, 796, 700, 13, FOAM)
capsule(838, 518, 796, 700, 6, WHITE)
ellipse(796, 706, 26, 12, FOAM)

# oversized mug, foreground right
ring(946, 812, 74, 92, 30, INK)
ring(946, 812, 66, 84, 26, TERRA_D)
rrect(566, 684, 928, 972, 56, INK)
rrect(576, 692, 918, 962, 50, TERRA)
poly([(576, 880), (918, 880), (918, 912), (576, 912)], TERRA_D)
ellipse(747, 700, 172, 62, INK)
ellipse(747, 698, 164, 55, COFFEE)
# the gag: hilariously crooked foam heart, one huge lobe, one tiny
heart(738, 700, 6.2, FOAM, tilt=0.42, squash=0.42)
heart(738, 700, 4.8, (250, 232, 200), tilt=0.42, squash=0.42)
ellipse(640, 682, 20, 8, FOAM)
ellipse(852, 720, 14, 6, FOAM)
# soft steam puffs rising off the mug
for bx, by, br in ((884, 606, 18), (902, 554, 14)):
    ellipse(bx, by, br, int(br * 0.72), (232, 220, 202))
# sleepy Z drifting from the half-shut eye
for (zx, zy, s) in ((648, 330, 30), (700, 272, 22)):
    capsule(zx, zy, zx + s, zy, 8, NAVY)
    capsule(zx + s, zy, zx, zy + s, 8, NAVY)
    capsule(zx, zy + s, zx + s, zy + s, 8, NAVY)

def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(png)

if __name__ == "__main__":
    out = os.environ.get("ENTRY_OUT") or os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out and not out.endswith(".png"):
        out = str(Path(out) / "entry.png")
    write_png(out or "/output/entry.png")
