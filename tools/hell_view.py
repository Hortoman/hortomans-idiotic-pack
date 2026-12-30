#!/usr/bin/env python3
"""CONCEPT, not in the pack (his order, 2026-12-30: "Show me but dont add yet"): the land under the south rim of the canyon, after the Hell of Bosch's Garden of Earthly Delights
(about 1500, free for all to use) and in the rust-and-bone mood of heavy metal sleeves of the eighties, with pictures of our own.   python3 tools/hell_view.py OUTDIR [view ...]
Size 256 x 320, 100 high: it fits in the solid rock at dx -120 .. 136, dz 180 .. 500 from the landing (lowest surface there y 113)."""
import math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "QoL_BP")]
from voxel_view import shoot, glow_of
from babel_tower import smooth_noise
NX, NY, NZ = 256, 104, 320
C = {"air": (0, 0, 0), "rock": (88, 48, 36), "rust": (124, 58, 36), "ash": (62, 50, 48), "black": (30, 25, 28), "ice": (58, 70, 84), "blood": (118, 14, 12), "bone": (222, 212, 184), "bone2": (184, 166, 132), "bark": (150, 128, 100), "pale": (206, 182, 160), "pink": (190, 110, 108), "iron": (150, 152, 156), "dark iron": (74, 76, 84), "wood": (104, 72, 44), "gold": (214, 164, 48),
     "robe": (52, 84, 122), "skin": (160, 150, 132), "glass": (90, 130, 170), "string": (190, 180, 150), "fire": (255, 150, 50), "ember": (232, 78, 24), "window": (255, 176, 80), "lamp": (255, 206, 130), "wart": (112, 10, 8), "red": (150, 34, 26), "stone": (92, 74, 66), "sculk": (16, 34, 40)}
K = {k: i for i, k in enumerate(C)}; LAMPS = {K["fire"]: (1, .45, .12), K["ember"]: (.8, .22, .05), K["window"]: (.8, .42, .14), K["lamp"]: (.9, .62, .3)}
R = random.Random(1504); g = None; X = Y = Z = None; N1 = N2 = None; floor = None
def put(mask, k, only_air=False, x0=0, y0=0, z0=0):
    s = tuple(slice(o, o + n) for o, n in zip((x0, y0, z0), mask.shape)); part = g[s]; part[mask & (part == 0) if only_air else mask] = K[k]
class Block:
    """A window on the world for one sculpture: coordinates round its own foot."""
    def __init__(s, cx, cy, cz, rx, up, rz, down=4):
        s.lo = [max(0, cx - rx), max(0, cy - down), max(0, cz - rz)]; hi = [min(NX, cx + rx + 1), min(NY, cy + up + 1), min(NZ, cz + rz + 1)]
        a = [np.arange(l, h) for l, h in zip(s.lo, hi)]; s.x, s.y, s.z = np.meshgrid(*a, indexing="ij"); s.x, s.y, s.z = s.x - cx, s.y - cy, s.z - cz
    def put(s, m, k, only_air=False): put(m, k, only_air, *s.lo)
    def ball(s, x, y, z, rx, ry=None, rz=None): ry = ry or rx; rz = rz or rx; return ((s.x - x) / rx) ** 2 + ((s.y - y) / ry) ** 2 + ((s.z - z) / rz) ** 2
    def bar(s, a, b, r0, r1=None):
        """a round beam from a to b"""
        a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((s.x - a[0]) * d[0] + (s.y - a[1]) * d[1] + (s.z - a[2]) * d[2]) / (d @ d), 0, 1); r1 = r0 if r1 is None else r1
        return np.sqrt((s.x - a[0] - t * d[0]) ** 2 + (s.y - a[1] - t * d[1]) ** 2 + (s.z - a[2] - t * d[2]) ** 2) <= r0 + (r1 - r0) * t

def cave():
    global g, N1, N2, floor
    N1, N2 = smooth_noise(5, 23, (NX, NZ, NY)).transpose(0, 2, 1), smooth_noise(6, 8, (NX, NZ, NY)).transpose(0, 2, 1); x, y, z = np.meshgrid(np.arange(NX), np.arange(NY), np.arange(NZ), indexing="ij", sparse=True)
    fx, fz = np.meshgrid(np.arange(NX), np.arange(NZ), indexing="ij"); u, w = (fx - 128) / 122, (fz - 160) / 154; edge = np.maximum(np.abs(u) ** 3 + np.abs(w) ** 4, 0)
    floor = 13 + 7 * N1[:, 20, :] + 3 * N2[:, 20, :] + 34 * np.clip(edge - .62, 0, 1) ** 1.3 * 1.6
    lake = ((fx - 130) / (52 + 16 * N1[:, 50, :])) ** 2 + ((fz - 150) / (50 + 12 * N1[:, 70, :])) ** 2; river = np.abs(fx - 128 - 26 * np.sin(fz / 31) - 10 * np.sin(fz / 13)) + 60 * (fz < 190)
    floor = np.where(lake < 1.25, np.minimum(floor, 12 + 14 * np.clip(lake - 1, 0, 1)), floor); floor = np.where(river < 9, np.minimum(floor, 11 + np.maximum(0, river - 4)), floor)
    roof = 96 - 9 * N1[:, 90, :] - 5 * N2[:, 90, :] - 60 * np.clip(edge - .55, 0, 1.2)
    f, r = floor[:, None, :], roof[:, None, :]; g = np.zeros((NX, NY, NZ), np.uint8); solid = (y <= f) | (y >= r)
    v = N2 * .6 + N1 * .4; g[solid] = np.array([K["black"], K["ash"], K["rock"], K["rust"], K["rock"]], np.uint8)[np.clip((v * 5).astype(int), 0, 4)][solid]
    m = (lake < 1)[:, None, :] & (y <= 12); g[np.broadcast_to(m, g.shape)] = K["ice"]; m = (lake < .96)[:, None, :] & (y == 12) & (N2 > .62); g[np.broadcast_to(m, g.shape)] = K["black"]
    m = (river < 5)[:, None, :] & (y <= 10) & (lake >= 1)[:, None, :]; g[np.broadcast_to(m, g.shape)] = K["blood"]
    m = (river < 5)[:, None, :] & (y > 10) & (y < 14) & (lake >= 1)[:, None, :]; g[np.broadcast_to(m, g.shape)] = 0

def ground(x, z): return int(floor[min(NX - 1, max(0, x)), min(NZ - 1, max(0, z))])

def tree_man(cx=126, cz=160):
    """Seen from the way in as in the painting: the broken egg of his body open on the left, and the face looking back at you from the right."""
    b = Block(cx, 12, cz, 52, 74, 36); b.x = -b.x                                    # east is on your left when you look south
    for sx in (-1, 1):                                                                 # two boats, two hollow trunks for legs
        o = 11 * sx; b.put((b.ball(o, 1, -2, 7, 5, 16) <= 1) & (b.y <= 2), "wood"); b.put((b.ball(o, 2, -2, 5, 4, 14) <= 1) & (b.y > 0), "air"); b.put(b.bar((o, 0, -15), (o, 9, -20), 1), "wood")
        b.put(b.bar((o, 0, 0), (o * .85, 27, 2), 5, 4), "bark"); b.put(b.bar((o * 1.02, 8, -5), (o * .9, 17, -5), 1.5), "black")
        for k in range(5): a = k * 1.26 + sx; b.put(b.bar((o, 4, 0), (o + 9 * math.cos(a), -1, 9 * math.sin(a)), 1.7, .8), "bark")
        for dx, dy, dz in ((11, 14, -9), (6, 23, -13), (13, 6, 8), (3, 26, 14)): b.put(b.bar((o * .85, 24, 2), (o * .85 + sx * dx, 24 + dy, 2 + dz), 1.6, .5), "bark"); b.put(b.bar((o * .85 + sx * dx * .6, 24 + dy * .6, 2 + dz * .6), (o * .85 + sx * dx * 1.1, 24 + dy * .7, 2 + dz * 1.3), .8, .4), "bark")
    shell = b.ball(-1, 38, 4, 25, 14, 16); edge = -11 + 3 * np.sin(b.y * .9) + 2.5 * np.sin(b.z * 1.1); b.put(shell <= 1, "pale"); b.put((shell <= .8) & (b.x < 12), "stone"); b.put((shell <= .74) & (b.x < 10), "air"); b.put((shell <= 1.06) & (b.x < edge), "air")
    b.put((shell <= .78) & (b.y <= 29) & (b.y > 27) & (b.x < 12), "wood"); b.put((abs(b.x) <= 4) & (abs(b.z - 4) <= 2) & (b.y == 32), "wood"); b.put((b.ball(7, 33, 8, 3) <= 1), "fire"); b.put((abs(b.x + 2) < 5) & (b.x % 4 == 0) & (b.z == 4) & (b.y == 33), "lamp"); b.put((abs(b.x) < 6) & (b.x % 5 == 0) & (abs(b.z - 4) == 4) & (b.y > 29) & (b.y < 33), "skin"); b.put(b.ball(4, 33, 13, 3, 3, 2) <= 1, "red")      # the tavern in his belly
    for q in (-3, 3): b.put(b.bar((-34, 0, 2 + q), (-14, 29, 4 + q * .8), .6), "wood")     # the ladder up to it
    for k in range(2, 29, 3): t = k / 29; b.put((b.y == k) & (abs(b.x + 34 - 20 * t) < 1) & (abs(b.z - 2 - 2 * t) < 3), "wood")
    b.put(b.bar((-14, 40, 4), (-16, 62, 4), .6), "wood"); b.put((abs(b.x + 21) <= 5) & (abs(b.z - 4) <= 0) & (b.y > 53) & (b.y < 61), "red")
    hx, hy, hz = 27, 44, -9; b.put(b.bar((18, 39, 1), (hx, hy - 5, hz + 2), 7.5, 6), "pale"); f = (b.ball(hx, hy + 2, hz, 9, 9, 9) <= 1) | (b.ball(hx - .6, hy - 5, hz - 1.4, 6.6, 8, 7) <= 1); b.put(f, "pale")      # the head
    for sx, ex in ((-1, hx - 4.4), (1, hx + 3.4)):
        b.put((b.ball(ex, hy + 2, hz - 8, 2.8, 2, 1.8) <= 1), "bone2"); b.put(b.ball(ex, hy + 1.9, hz - 8.5, 2.3, 1.2, 1.9) <= 1, "bone"); b.put(b.ball(ex - 1, hy + 1.9, hz - 10, 1.1, 1.3, 1.2) <= 1, "black"); b.put(b.bar((ex - 2.4, hy + 3.4, hz - 9.4), (ex + 2.4, hy + 3, hz - 9), .75), "skin"); b.put(b.bar((ex - 2.6, hy + 4.2 + (sx < 0) * .3, hz - 8.2), (ex + 2.6, hy + 4.4 + (sx > 0) * .3, hz - 8), .8), "bark"); b.put(b.ball(ex + sx * .8, hy - 3.4, hz - 6.4, 2.6, 2.6, 2) <= 1, "pale")
    b.put(b.bar((hx - .6, hy + 3, hz - 8.6), (hx - 1, hy - 2.6, hz - 10.6), .9, 1.7), "pale"); b.put(b.bar((hx - 3.2, hy - 6.6, hz - 8.2), (hx + 1.6, hy - 6.3, hz - 8.6), .7), "pink"); b.put(b.ball(hx + 9, hy, hz + 1, 1.6, 3, 2.4) <= 1, "pink"); b.put(b.ball(hx - 9.4, hy, hz + 1, 1.6, 3, 2.4) <= 1, "pink"); b.put((f) & (b.z > hz + 2) & (b.y > hy - 3), "bark")
    disc = np.sqrt((b.x - hx) ** 2 + (b.z - hz) ** 2); b.put((disc <= 17) & (b.y >= hy + 10) & (b.y <= hy + 11), "stone"); b.put((disc <= 17.4) & (disc > 15.8) & (b.y == hy + 12), "bone2")      # the millstone he wears, and his bagpipes
    b.put(b.ball(hx, hy + 17, hz, 7, 6, 6) <= 1, "pink"); b.put(b.bar((hx + 3, hy + 20, hz), (hx + 10, hy + 26, hz - 4), 1), "wood"); b.put(b.bar((hx - 3, hy + 20, hz), (hx - 9, hy + 27, hz + 4), 1), "wood"); b.put(b.bar((hx, hy + 15, hz - 5), (hx - 1, hy + 13, hz - 14), 1.1, 1.8), "wood")
    for k in range(9): a = k * .7; p = Block(round(cx - hx - 14 * math.cos(a)), 12 + hy + 12, round(cz + hz + 14 * math.sin(a)), 1, 4, 1, 0); p.put((p.x == 0) & (p.z == 0) & (p.y < 3), "skin"); p.put((p.x == 0) & (p.z == 0) & (p.y == 3), "bone" if k % 2 else "red")

def ears(cx=58, cz=214):
    y = ground(cx, cz); b = Block(cx, y, cz, 24, 50, 44, 6)
    for sx in (-1, 1):
        o = 7 * sx; r = np.sqrt((b.y - 22) ** 2 / 1.7 + (b.z - (b.y - 22) * .12) ** 2); body = (r <= 15) & (abs(b.x - o) <= 3); low = b.ball(o, 6, -2, 4, 8, 8) <= 1; b.put(body | low, "pink")
        rim = (r <= 15) & (r > 12.2) & (abs(b.x - o - 1.5 * sx) <= 4); b.put(rim, "pale"); b.put((r <= 11) & ((b.x - o) * sx > 1), "air", False); b.put((abs(r - 8) < 1.3) & (abs(b.x - o) <= 3) & (b.z > -5), "pale"); b.put(((b.y - 18) ** 2 + (b.z + 3) ** 2 < 9) & (abs(b.x - o) <= 4), "black")
    blade = (abs(b.x) <= 1) & (b.z < -4) & (b.z > -42) & (b.y < 26) & (b.y > 13 + np.maximum(0, (-b.z - 28)) * .9); b.put(blade, "iron"); b.put((abs(b.x) <= 0) & (b.z < -4) & (b.z > -42) & (b.y == 13), "bone"); b.put((abs(b.x) <= 2) & (b.z >= -4) & (b.z < 26) & (abs(b.y - 21) < 3), "wood")
    b.put((abs(b.x) == 1) & (abs(b.z + 12) < 3) & (abs(b.y - 21) < 3), "gold"); b.put(b.bar((0, 30, 5), (0, 48, 9), .8), "wood")

def bird_king(cx=206, cz=96):
    y = ground(cx, cz); b = Block(cx, y, cz, 24, 62, 24, 8)
    for dx in (-8, 8):
        for dz in (-6, 8): b.put(b.bar((dx, -4, dz), (dx * .9, 20, dz * .9), 1.3), "gold")
    b.put((abs(b.x) <= 9) & (abs(b.z - 1) <= 8) & (abs(b.y - 20) <= 1), "wood"); b.put((abs(b.x) <= 9) & (b.z >= 8) & (b.z <= 9) & (b.y > 20) & (b.y < 48), "wood"); b.put((abs(b.x) <= 9) & (b.z >= 8) & (b.z <= 9) & (b.y >= 44) & ((b.x + b.y) % 4 == 0), "gold")
    b.put(b.ball(0, 30, 3, 7.5, 12, 6) <= 1, "robe"); b.put(b.ball(0, 23, -2, 7, 4.5, 8) <= 1, "robe")
    for sx in (-1, 1): b.put(b.bar((4 * sx, 22, -8), (4.4 * sx, 6, -11), 2.6, 1.7), "robe"); b.put(b.ball(4.4 * sx, 4, -12, 3, 2.6, 4.6) <= 1, "stone"); b.put(b.bar((6 * sx, 37, 2), (8 * sx, 29, -6), 1.9, 1.5), "robe")
    b.put(b.bar((8, 29, -6), (3, 40, -14), 1.5, 1.2), "robe"); b.put(b.ball(0, 45, 0, 5, 5.5, 6) <= 1, "robe"); b.put(b.bar((0, 46, -4), (0, 41, -16), 3, .8), "dark iron"); b.put(b.bar((0, 43, -5), (0, 38.6, -13), 1.8, .6), "dark iron")
    for sx in (-1, 1): b.put(b.ball(4 * sx, 47, -2.6, 1.5) <= 1, "lamp")
    r = np.sqrt(b.x ** 2 + (b.z - .5) ** 2); b.put((r <= 6.6) & (b.y >= 50) & (b.y <= 57), "dark iron"); b.put((r <= 5) & (b.y >= 53) & (b.y <= 57), "air"); [b.put(b.bar((5 * sx, 57, 0), (8 * sx, 60, 0), .9), "dark iron") for sx in (-1, 1)]      # a cauldron for a crown
    b.put(b.bar((2, 39, -14), (0, 33, -20), 1.4, 1), "skin"); [b.put(b.bar((s, 33, -20), (s * 2.4, 26, -21), .8), "skin") for s in (-1, 1)]      # what he eats
    pit = np.sqrt(b.x ** 2 + (b.z + 1) ** 2); b.put((pit <= 5.5) & (b.y <= 0), "black"); b.put((pit <= 7) & (pit > 5.5) & (b.y <= 1) & (b.y > -2), "bone2"); b.put((b.ball(0, 9, 0, 5.6, 7, 5.6) <= 1) & (b.ball(0, 9, 0, 4.6, 6, 4.6) > 1), "glass")

def music(cx=52, cz=88):
    y = ground(cx, cz); b = Block(cx, y, cz, 40, 70, 34, 8)
    b.put((b.ball(4, 9, 6, 13, 9, 17) <= 1), "wood"); b.put((b.ball(4, 9, 6, 13, 9, 17) <= 1) & (b.y > 12), "air"); b.put((((b.x - 4) / 12.4) ** 2 + ((b.z - 6) / 16.4) ** 2 <= 1) & (b.y == 12), "bark"); b.put(((b.x - 4) ** 2 + (b.z - 4) ** 2 <= 14) & (b.y == 12), "black"); b.put(b.bar((4, 12, -8), (4, 17, -30), 2.4), "wood"); [b.put(b.bar((4 + s, 13.6, 16), (4 + s, 19, -29), .5), "string") for s in (-1, 1)]      # a lute
    b.put(b.bar((-6, 4, 12), (-6, 58, 20), 2.2, 1.6), "gold"); b.put(b.bar((-6, 4, 12), (-6, 40, -20), 3.2, 2), "wood"); b.put(b.bar((-6, 58, 20), (-6, 52, 4), 2.2), "gold"); b.put(b.bar((-6, 52, 4), (-6, 40, -20), 2.2), "gold")      # a harp grown out of it
    for k in range(1, 12): t = k / 12; b.put(b.bar((-6, 4 + 36 * t, 12 - 32 * t), (-6, 57 - 16 * t, 18 - 36 * t), .45), "string", True)
    b.put(b.ball(-6, 34, 3, 2, 2.4, 1.6) <= 1, "skin"); b.put(b.bar((-6, 32, 3), (-6, 25, 5), 1.6, 1), "skin"); [b.put(b.bar((-6, 31, 3), (-6, 36, 3 + s * 7), .8), "skin") for s in (-1, 1)]; [b.put(b.bar((-6, 26, 5), (-6, 18, 5 + s * 3), .9), "skin") for s in (-1, 1)]      # somebody strung in it
    r = np.sqrt((b.y - 9) ** 2 + (b.z + 14) ** 2); b.put((r <= 10) & (b.x > 18) & (b.x < 32), "red"); b.put((r <= 10) & ((b.x == 18) | (b.x == 32)), "bone"); b.put((r <= 10.6) & (r > 9) & ((b.x == 19) | (b.x == 31)), "gold")      # a drum

def city():
    """Along the far end: a town that has been burning for ever, black against its own light."""
    for k in range(120):
        x = R.randint(6, 248); d = abs(x - 128) / 122; z = R.randint(int(258 - 14 * d), 304); y = ground(x, z)
        if abs(x - 128) < 27 and z < 296: continue
        kind = R.random(); w = R.randint(3, 7); h = R.randint(10, 30) + (14 if kind > .8 else 0); b = Block(x, y, z, 10, 60, 10, 6); wall = np.maximum(abs(b.x), abs(b.z)); top = h - 5 * (N2[x, 40, z] > .5) * (abs(b.x) // 2 % 2) - (b.x + w) * R.choice((0, 0, 1))
        if kind > .8: r = np.sqrt(b.x ** 2 + b.z ** 2); b.put((r <= w) & (b.y <= h), "black"); b.put((r <= w * (1 - (b.y - h) / 14)) & (b.y > h) & (b.y < h + 14), "ash")
        else: b.put((wall <= w) & (b.y <= top), "black" if kind < .5 else "ash"); b.put((wall <= w - 1) & (b.y > 2) & (b.y <= top + 1), "air"); b.put((wall <= w - 2) & (b.y == 3) & ((b.x + b.z) % 3 == 0), "fire")
        b.put((wall == w) & (b.y > 4) & (b.y < h - 3) & (b.y % 6 < 3) & ((b.x + b.z) % 4 == 0) & (kind < .95), "window")
    for k in range(46): x, z = R.randint(4, 250), R.randint(268, 308); y = ground(x, z); r = R.uniform(2, 5); b = Block(x, y, z, 6, 20, 6, 2); b.put((np.sqrt(b.x ** 2 + b.z ** 2) <= r * (1 - b.y / (r * 3.4))) & (b.y >= 0) & (b.y < r * 3.4), "fire" if k % 3 else "ember", True)

def skull(cx=128, cz=276):
    """The gate at the end: a skull as big as a hill, a ram's horns, the river of blood coming out of its mouth."""
    b = Block(cx, 12, cz, 46, 80, 32, 6); s = b.ball(0, 42, 6, 27, 27, 24) <= 1; s |= b.ball(0, 24, -6, 19, 16, 17) <= 1; b.put(s, "bone")
    for sx in (-1, 1): b.put(b.ball(17 * sx, 30, -5, 8, 6, 12) <= 1, "bone2"); b.put(b.bar((4 * sx, 46, -18), (20 * sx, 42, -11), 3), "bone")
    whole = np.isin(g[tuple(slice(o, o + n) for o, n in zip(b.lo, b.x.shape))], (K["bone"], K["bone2"]))
    def hole(m, rim): b.put(rim & whole, "black"); b.put(m, "air")                    # carved in, dark round the inside
    for sx in (-1, 1): e = b.ball(10.5 * sx, 35 + abs(b.x) * .08, -15, 7.4, 7, 13); hole((e <= 1) & (b.z < 2), (e <= 1.45) & (b.z > -13)); b.put(b.ball(10.5 * sx, 35, -4, 2.6) <= 1, "ember")
    n = (abs(b.x) < 4.8 - (b.y - 20) * .36) & (b.y > 20) & (b.y < 32); hole(n & (b.z < -9), (abs(b.x) < 5.8 - (b.y - 20) * .36) & (b.y > 19) & (b.y < 33) & (b.z >= -10) & (b.z < -7)); b.put(n & (abs(b.x) < 1) & (b.z < -11) & (b.z > -19) & (b.y > 26), "bone")
    mouth = (abs(b.x) < 12) & (b.y < 13) & (b.y > -2) & (b.z < 26); b.put((abs(b.x) < 14) & (b.y < 15) & (b.y > -2) & (b.z < 25) & (b.z > -16) & whole, "black"); b.put(mouth, "air"); b.put((abs(b.x) < 13) & (b.y < 15) & (b.z > 14) & (b.z < 27), "ember")
    for x in range(-11, 12, 4): b.put((abs(b.x - x) <= 1) & (b.y >= 8 + abs(x) // 5) & (b.y < 15) & (b.z < -17) & (b.z > -23), "bone"); b.put((abs(b.x - x) <= 1) & (abs(x) > 4) & (b.y < 4) & (b.y >= -1) & (b.z < -17) & (b.z > -21), "bone2")
    b.put((abs(b.x) < 5) & (b.y <= -2) & (b.z < 24), "blood")
    for sx in (-1, 1):
        last = None
        for k in range(46): a = -.6 + k * .15; r = 17 - k * .22; p = (sx * (24 + 15 - r * math.cos(a) * .9 + k * .05), 50 + r * math.sin(a) * 1.05, 2 - k * .45); last and b.put(b.bar(last, p, 5.4 - k * .1), "bark" if k % 4 else "ash"); last = p
    for _ in range(26): x, y, z = R.randint(-22, 22), R.randint(30, 66), R.randint(-22, 10); b.put((b.bar((x, y, z), (x + R.randint(-7, 7), y - R.randint(4, 13), z - R.randint(0, 5)), .8)) & s, "bone2")

def heaven():
    """Overhead a cathedral hangs upside down, towers pointing at you, its lamps still lit: you are south of it."""
    for k in range(7): 
        z = 116 + k * 20; b = Block(128, 60, z, 60, 43, 11, 34); up = -b.y + 36                                       # up = how far below the roof
        if k in (0, 6): b.put((abs(b.x) <= 26) & (abs(b.z) <= 3) & (up < 30 - abs(b.x) * .5) & (up > -9), "stone")
        b.put((abs(abs(b.x) - 24) <= 1) & (up < 20) & (up > -9), "stone"); b.put((abs(abs(b.x) - 24) <= 1) & (abs(b.z) < 3) & (up > 3) & (up < 15), "window"); b.put((abs(b.x) - 24 + up * .9 > 18) & (abs(b.x) < 40) & (abs(b.z) < 2) & (up < 14) & (up > -9) & (abs(b.x) > 24), "stone")
        b.put((up >= 20) & (up <= 20 + (24 - abs(b.x)) * .5) & (up >= 18.4 + (24 - abs(b.x)) * .5) & (abs(b.x) <= 25), "ash")
    for x, z, h, w in ((104, 108, 36, 6), (152, 108, 40, 6), (128, 206, 36, 8), (86, 200, 34, 4), (170, 200, 36, 4), (60, 130, 26, 4), (200, 150, 30, 4), (212, 220, 24, 3), (40, 250, 26, 3)):
        b = Block(x, 60, z, 12, 43, 12, 60); up = -b.y + 34; e = np.maximum(abs(b.x), abs(b.z)); cone = np.where(up < h * .55, w, w * (1 - (up - h * .55) / (h * .45))); b.put((e <= cone) & (up <= h) & (up > -9), "stone"); b.put((e == w) & (up > 4) & (up < h * .5) & (np.minimum(abs(b.x), abs(b.z)) <= 1) & (up % 9 < 5), "window"); b.put((e <= .5) & (up > h) & (up < h + 7), "gold"); b.put(((b.x == 0) & (abs(b.z) < 3) | (b.z == 0) & (abs(b.x) < 3)) & (np.round(up) == round(h + 4)), "gold")
    for k in range(22):                                                                # chains, cages on some
        x, z, l = R.randint(30, 226), R.randint(50, 250), R.randint(16, 48); b = Block(x, 60, z, 3, 42, 3, 46); up = -b.y + 34; b.put((b.x == 0) & (b.z == 0) & (up < l) & (up > -9), "dark iron", True)
        if k % 2: e = np.maximum(abs(b.x), abs(b.z)); b.put((e == 2) & ((b.x + b.z) % 2 == 0) & (up >= l) & (up < l + 6), "iron"); b.put((e <= 2) & ((up == l) | (up == l + 6)), "dark iron"); b.put((e == 0) & (up > l + 3) & (up < l + 6), "lamp" if k % 4 == 1 else "bone")

def way_in():
    """Where the passage from the temple ends: a balcony half way up the near wall, and a spine for a staircase."""
    y = 58; b = Block(128, y, 14, 16, 20, 18, 60); b.put((abs(b.x) <= 5) & (b.y > 0) & (b.y < 11 - abs(b.x) * .6) & (b.z < 16), "air"); r = np.sqrt(b.x ** 2 + (b.z - 2) ** 2); b.put((r <= 12) & (b.y <= 0) & (b.y > -3 - (12 - r) * 1.6), "stone"); b.put((r <= 12) & (b.y > 0) & (b.y < 13), "air"); b.put((r <= 12) & (r > 11) & (b.y == 1) & (b.x % 3 != 0) & ~((abs(b.x) < 3) & (b.z > 8)), "bone")
    pts = [(128 + 26 * math.sin(k / 19), 58 - k * .62, 26 + k * .95) for k in range(74)]
    for k, (x, yy, z) in enumerate(pts):
        b = Block(round(x), round(yy), round(z), 9, 9, 3, 12); b.put((abs(b.x) <= 3) & (b.y <= 0) & (b.y > -3) & (abs(b.z) <= 1), "bone"); b.put((abs(b.x) <= 3) & (b.y > 0) & (abs(b.z) <= 1) & (b.y < 6), "air")
        if k % 5 == 0 and k > 9: [b.put(b.bar((3 * sx, -1, 0), (8 * sx, 7, 0), 1.2, .6), "bone2") for sx in (-1, 1)]; b.put(b.bar((0, -2, 0), (0, -8, 0), 1.4, .7), "bone2")
        if k % 15 == 7: b.put((abs(b.x) == 3) & (b.y == 1) & (b.z == 0), "lamp")

def litter():
    for _ in range(90):
        x, z = R.randint(14, 242), R.randint(34, 250); y = ground(x, z)
        if g[x, y + 1, z] or g[x, y, z] in (K["ice"], K["blood"]): continue
        k = R.random(); b = Block(x, y, z, 7, 18, 7, 2)
        if k < .4: h = R.randint(5, 14); a = R.uniform(0, 6); b.put(b.bar((0, -1, 0), (h * .3 * math.cos(a), h, h * .3 * math.sin(a)), 1.2, .5), "black"); [b.put(b.bar((h * .15 * math.cos(a), h * .5, h * .15 * math.sin(a)), (4 * math.cos(a + q), h * .8, 4 * math.sin(a + q)), .6), "black") for q in (1.5, 4)]      # dead trees
        elif k < .6: [b.put(b.bar((q, -1, 0), (q * .7, 6 - abs(q) * .5, 3), .7), "bone") for q in (-4, -2, 0, 2, 4)]                      # ribs
        elif k < .75: b.put((np.sqrt(b.x ** 2 + b.z ** 2) <= 1.6) & (b.y >= 0) & (b.y < 4), "ember")
        elif k < .9: b.put(b.bar((0, 0, 0), (0, 10, 0), .5), "wood"); r = np.sqrt(b.x ** 2 + b.z ** 2); b.put((r <= 4.2) & (r > 3) & (b.y == 10), "wood"); b.put((b.x == 0) & (b.z == 0) & (b.y == 11), "skin")      # wheels on poles
        else: b.put(b.ball(0, 1, 0, 3, 3, 3.6) <= 1, "bone"); [b.put(b.ball(1.3 * s, 2, -3, 1) <= 1, "black") for s in (-1, 1)]

def build(): cave(); way_in(); litter(); city(); skull(); heaven(); music(); ears(); bird_king(); tree_man(); return g
VIEWS = {"arrival": ((128, 63, 17), (131, 40, 170)), "tree_man": ((128, 30, 88), (124, 50, 160)), "gate": ((116, 24, 206), (129, 42, 276)), "king": ((172, 26, 58), (208, 50, 100)), "ears": ((90, 24, 160), (54, 40, 214)), "music": ((66, 34, 34), (48, 36, 92)), "heaven": ((92, 20, 84), (134, 82, 172))}
if __name__ == "__main__":
    out = sys.argv[1]; build(); print("blocks", int((g > 0).sum())); pal = [(*C[k], 0 if k == "air" else .45 if k == "glass" else 1) for k in C]; light = glow_of(g, LAMPS, 4, 9, .42)
    for n, (e, l) in VIEWS.items():
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        shoot(g, pal, [c + .5 for c in e], [c + .5 for c in l], 1100, 720, 82, sun=(.2, .8, -.5), haze=250, sky=np.array((96, 34, 22), np.float32), ambient=.42, direct=.2, glow=light).save(os.path.join(out, f"hell_{n}.png")); print(n, flush=True)
