"""Starfall procedural level compiler. Usage: python generator/generate.py NEW_DIRECTORY."""
import random, struct, zlib
from pathlib import Path
from math import sin, cos, pi, radians
import argparse

parser = argparse.ArgumentParser(description="Build Starfall in a new folder without changing your saves.")
parser.add_argument("output", type=Path, help="New folder to create")
root = parser.parse_args().output
if root.exists():
    parser.error(f"{root} already exists. Choose a new folder name.")
try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    parser.error("From the project folder run: py -3.12 -m pip install -r generator/requirements.txt")

n = 3648
h = n // 2
art = Image.new('L', (n, n))
d = ImageDraw.Draw(art)
X = Y = A = 0
S = 1
def pose(x=0, y=0, a=0, s=1):
    global X, Y, A, S
    X, Y, A, S = (x, y, radians(a), s)
def xy(x, y):
    return (round(h + X + S * (x * cos(A) - y * sin(A))), round(h + Y + S * (x * sin(A) + y * cos(A))))
def line(*pts, w=9):
    d.line([xy(*p) for p in pts], 255, width=max(4, round(w * S)), joint='curve')
def arc(x, y, r, start, end, ry=None, w=9):
    line(*[(x + r * cos(radians(i)), y + (ry or r) * sin(radians(i))) for i in np.linspace(start, end, 1 + int(abs(end - start) / 2))], w=w)
def dot(x, y, r):
    a, b = xy(x, y)
    r = round(r * S)
    d.ellipse((a - r, b - r, a + r, b + r), 255)
def star(x, y, r):
    a, b = xy(x, y)
    d.polygon([(a + round(S * r * k * cos(i * pi / 4)), b + round(S * r * k * sin(i * pi / 4))) for i, k in enumerate([0.76, 0.24, 1, 0.24] * 2)], 255)

# Compass rose, broken rings and cardinal points
for i in range(8):
    pose(a=45 * i)
    R = 326 if i % 2 == 0 else 236
    line((-30, -109), (0, -R), (30, -109), w=12)
    if i % 2 == 0:
        line((0, -R + 10), (0, -139), w=6)
    arc(0, 0, 362, 5, 40)
    for j in range(1, 6):
        t = radians(7.5 * j)
        line((390 * cos(t), 390 * sin(t)), (409 * cos(t), 409 * sin(t)), w=5)
    star(203, 84, 26)

# Ringed planet
pose(-828, -772, -22)
arc(0, 0, 235, 203, 337, w=14)
arc(0, 0, 235, 29, 151, w=14)
arc(0, 0, 370, -40, 76, 82, 12)
arc(0, 0, 370, 85, 219, 82, 12)
arc(0, 0, 325, 20, 161, 50, 7)
arc(0, 0, 191, 207, 278, w=8)
arc(0, 0, 186, 60, 127, w=8)
dot(110, -101, 17)
dot(150, -66, 8)
star(-234, -215, 43)
star(301, 175, 57)

# Rocket
pose(804, -799, 37)
for a in (-1, 1):
    line((a * 85, 112), (a * 102, -24), (a * 83, -146), (a * 47, -228), (0, -286), w=13)
    line((a * 104, 2), (a * 171, 96), (a * 177, 192), (a * 111, 149), w=12)
    line((a * 80, 157), (a * 47, 247), (a * 29, 185), w=9)
    line((a * 199, -77), (a * 199, 19), w=7)
line((-85, 110), (-27, 110))
line((27, 110), (85, 110))
arc(0, -55, 56, -62, 254, w=11)
line((-41, -180), (41, -180))
line((0, 148), (0, 307), w=14)
star(180, -220, 48)
star(-219, 197, 35)

# Crescent
pose(814, 810, -17)
arc(0, 0, 262, 63, 297, w=14)
arc(133, 0, 218, 100, 259, w=13)
arc(0, 0, 216, 138, 206, w=7)
star(116, -42, 98)
star(231, 97, 51)
star(12, 125, 31)
dot(240, -167, 13)

# Observatory
pose(-826, 793)
arc(0, -20, 199, 180, 282, w=13)
arc(0, -20, 199, 314, 360, w=13)
line((58, -142), (192, -292), (253, -242), (111, -95), w=14)
line((179, -307), (265, -235), w=15)
line((-219, -16), (-119, -16))
line((-36, -16), (132, -16))
for a in (-1, 1):
    line((a * 178, -10), (a * 204, 193), (a * 46, 193), w=13)
    line((a * 115, 67), (a * 115, 125), w=16)
line((-49, 189), (-49, 94), (48, 94), (48, 149))
line((-257, 235), (260, 235), w=12)
star(-215, -240, 48)
star(-105, -282, 24)

# Solar crown
pose(0, -819)
for i in range(12):
    pose(0, -819, i * 30)
    arc(0, 0, 169, 0, 20)
    line((-30, -199), (0, -(296 if i % 2 == 0 else 236)), (30, -199))
arc(0, 0, 112, 10, 156)
arc(0, 0, 112, 191, 330)
star(0, 0, 57)

# Satellite
pose(814, 0, -17)
for a in [-1, 1]:
    line((a * 65, -68), (a * 65, 72), (a * 15, 72), w=12)
    line((a * 65, 0), (a * 268, 0))
    for b in [-1, 1]:
        line((a * 111, b * 24), (a * 111, b * 81), (a * 263, b * 81), (a * 263, b * 24))
        line((a * 182, b * 42), (a * 182, b * 81))
line((-65, -69), (65, -69))
arc(0, -198, 90, 12, 168)
line((0, -104), (0, -70))
dot(0, -186, 13)
arc(0, -179, 65, 215, 325, w=7)
arc(0, -179, 104, 217, 323, w=6)
star(0, 177, 43)

# Comet
pose(-823, 0, -32)
arc(-124, 0, 119, 42, 317, w=13)
star(-124, 0, 65)
for i, j in enumerate([149, 260, 202, 289, 141]):
    line((15, 60 * (i - 2)), (j, 68 * (i - 2)), w=10)
star(238, -146, 30)

# Flying saucer
pose(0, 826)
arc(0, -50, 132, 190, 350, 115, 12)
arc(0, -26, 282, -68, 81, 72, 13)
arc(0, -26, 282, 99, 244, 72, 13)
for i in range(-3, 4):
    dot(i * 58, -18, 10)
for a in [-1, 1]:
    line((a * 76, 81), (a * 151, 244), w=10)
star(0, 162, 51)
star(234, -172, 39)

# Outer orbit, constellations
for k in range(4):
    pose(a=k * 90)
    for i in range(-3, 4):
        u = i * 370
        arc(u, 0, 1280, -96, -84, 1280, w=7)
        star(u, -1298, 40 if i % 2 else 27)
    for i in range(-2, 3):
        u = i * 452
        pts = [(u - 165, -1500), (u - 80, -1400), (u + 34, -1511), (u + 155, -1450)]
        for j, (x, y) in enumerate(pts):
            if j == 2:
                star(x, y, 44)
            else:
                dot(x, y, 13)
        for j in range(3):
            x, y = pts[j]
            a, b = pts[j + 1]
            line((x, y), ((x + a) * 0.5, (y + b) * 0.5), w=6)
    for a in (-1, 1):
        for j in range(3):
            star(a * (405 + j * 43), -490 + j * 80, 27 - j * 5)
pose()
art = np.asarray(art) > 0
y, x = np.ogrid[-h:h, -h:h]
x = x.astype('f') + 0.5
y = y.astype('f') + 0.5
r = np.hypot(x, y)
score = (abs(x) / 1600) ** 3.6 + (abs(y) / 1600) ** 3.6
score[art] = 100
limit = np.partition(score.ravel(), 9999999)[9999999]
free = score < limit
idx = np.flatnonzero(score.ravel() == limit)
free.ravel()[idx[:10000000 - free.sum()]] = True
def connected(mask):
    result = np.zeros_like(mask)
    pending = [(h, h)]
    while pending:
        row, col = pending.pop()
        if result[row, col] or not mask[row, col]:
            continue
        gaps = np.flatnonzero(~mask[row])
        i = np.searchsorted(gaps, col)
        lo, hi = (int(gaps[i - 1]) + 1, int(gaps[i]))
        result[row, lo:hi] = True
        for neighbor in (row - 1, row + 1):
            fresh = mask[neighbor, lo:hi] & ~result[neighbor, lo:hi]
            for k in np.flatnonzero(fresh & ~np.r_[False, fresh[:-1]]):
                pending.append((neighbor, lo + int(k)))
    return result
if free[[0, -1]].any() or free[:, [0, -1]].any():
    raise ValueError('Map must have a solid border')
score[free & ~connected(free)] = 100
limit = np.partition(score.ravel(), 9999999)[9999999]
free = score < limit
free.ravel()[np.flatnonzero(score.ravel() == limit)[:10000000 - free.sum()]] = True
if free.sum() != 10000000 or not np.array_equal(free, connected(free)):
    raise ValueError('Unreachable pixel or incorrect count')
clearance = np.asarray(Image.fromarray(free.astype('uint8')).filter(ImageFilter.MinFilter(11))) > 0
if not np.array_equal(clearance, connected(clearance)):
    raise ValueError('Isolated ball chamber')
root.mkdir(exist_ok=False)

# A stable mix of sinuous bands and ridges. Preserve 1-4 inner core for native gold weighting.
wave = np.sin(x / 42 + np.sin(y / 71) * 2) + np.cos(y / 33 + np.sin(x / 59) * 2) + 0.5 * np.sin((x + y) / 12)
base = np.clip(1 + r / 235 + wave * 1.25, 1, 4)
outer = np.clip(5 + (r - 970) / 115 + wave * 2.25 + 2 * np.cos(np.arctan2(y, x) * 9 + r / 99), 5, 18)
kind = np.where(r < 970, base, outer).astype('i4')
kind[r < 22] = 1
kind[~free] = 1000
hp = kind.copy()
hp[~free] = 1
rng = random.Random(47031)
spots = []
def put(t, dist, i, angle, gap):
    for j in range(2000):
        a = angle + rng.uniform(-0.08, 0.08) * (1 + j / 18)
        l = dist + rng.uniform(-1, 1) * min(100, dist * 0.04 + j)
        u, v = (round(h + l * cos(a)), round(h + l * sin(a)))
        if not (0 < u < n and 0 < v < n and clearance[v, u] and (1 <= kind[v, u] <= 18)):
            continue
        if any(((u - b) ** 2 + (v - c) ** 2 < min(gap, g) ** 2 for b, c, g in spots)):
            continue
        spots.append((u, v, gap))
        kind[v, u] = t
        hp[v, u] = i
        return
    raise ValueError((t, i, dist))
for i, l in enumerate([98, 207, 315, 432, 567, 675, 784, 913, 1020, 1150, 1230, 1320, 1440, 1535, 1620]):
    put(54321, l, i + 1, 2.4 * i + 0.5, 78)
for i in range(80):
    put(600, 38 + 1570 * (i / 80) ** 1.38, 1, i * 2.4 + 1.5, 26)
for i in range(269):
    put(700, 13 + 1630 * (i / 269) ** 1.4, 1, i * 2.4 - 0.8, 10 if i < 12 else 24)
if not (kind[h - 3:h + 3, h - 3:h + 3] == 1).all():
    raise ValueError('Spawn obstructed')
(root / 'world.dat').write_bytes(struct.pack('<iifii', 2, 6400, 4242.5, 761231, -1))
(root / 'worldLayout.dat').write_bytes(struct.pack('<iii', 1, 269, 0))
fmt = np.dtype([('kind', '<i4'), ('hp', '<i4'), ('show', 'u1'), ('vis', '<i4'), ('coll', 'u1')])
block = np.zeros((32, 32), dtype=fmt)
buffers = {}
for i in range(n // 32):
    for j in range(n // 32):
        a, b = (i + 43, j + 43)
        buf = buffers.setdefault((a // 8, b // 8), bytearray(struct.pack('<4sii', b'REGN', 1, 8) + bytes(768)))
        for name, arr in [('kind', kind), ('hp', hp)]:
            block[name] = arr[::-1][j * 32:j * 32 + 32, i * 32:i * 32 + 32].T
        z = zlib.compress(block.tobytes(), 6, wbits=-15)
        struct.pack_into('<iii', buf, 12 + 12 * (a % 8 * 8 + b % 8), len(buf), len(z), 1)
        buf.extend(z)
for (a, b), buf in buffers.items():
    (root / f'region_{a}_{b}.dat').write_bytes(buf)
print(f"Created {root.resolve()} with {len(buffers)} regions and 10,000,000 breakable pixels.")
