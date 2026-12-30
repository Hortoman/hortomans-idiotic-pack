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
    lake = ((fx - 130) / (52 + 16 * N1[:, 50, :])) ** 2 + ((fz - 192) / (44 + 10 * N1[:, 70, :])) ** 2; river = np.abs(fx - 128 - 26 * np.sin(fz / 31) - 10 * np.sin(fz / 13)) + 60 * (fz < 225)
    floor = np.where(lake < 1.25, np.minimum(floor, 12 + 14 * np.clip(lake - 1, 0, 1)), floor); floor = np.where(river < 9, np.minimum(floor, 11 + np.maximum(0, river - 4)), floor)
    roof = 96 - 9 * N1[:, 90, :] - 5 * N2[:, 90, :] - 60 * np.clip(edge - .55, 0, 1.2)
    f, r = floor[:, None, :], roof[:, None, :]; g = np.zeros((NX, NY, NZ), np.uint8); solid = (y <= f) | (y >= r)
    v = N2 * .6 + N1 * .4; g[solid] = np.array([K["black"], K["black"], K["ash"], K["rock"], K["rust"]], np.uint8)[np.clip((v * 5).astype(int), 0, 4)][solid]
    m = (lake < 1)[:, None, :] & (y <= 12); g[np.broadcast_to(m, g.shape)] = K["ice"]; m = (lake < .96)[:, None, :] & (y == 12) & (N2 > .62); g[np.broadcast_to(m, g.shape)] = K["black"]
    m = (river < 5)[:, None, :] & (y <= 10) & (lake >= 1)[:, None, :]; g[np.broadcast_to(m, g.shape)] = K["blood"]
    m = (river < 5)[:, None, :] & (y > 10) & (y < 14) & (lake >= 1)[:, None, :]; g[np.broadcast_to(m, g.shape)] = 0

def ground(x, z): return int(floor[min(NX - 1, max(0, x)), min(NZ - 1, max(0, z))])

def ribs():
    """The way from the stairs to the lake runs through the chest of something that died here."""
    for k in range(7):
        z = 98 + k * 9; h = 40 - abs(k - 3) * 3; b = Block(128, 12, z, 34, 52, 8, 4)
        for sx in (-1, 1):
            last = None
            for q in range(15): a = q / 14 * 2.75; p = (sx * (25 * math.sin(a) ** .8 if a < 3.1 else 0), h * (1 + math.cos(a)) / 2 + 1, 3 * math.sin(a * 1.4) - q * .2); last and b.put(b.bar(last, p, 2.3 - q * .09), "bone2" if (q + k) % 5 else "bone", True); last = p
        b.put(b.ball(0, h + 2, 0, 4, 4, 3.4) <= 1, "bone2"); b.put(b.bar((0, h + 3, 0), (0, h + 11, 3), 1.8, .6), "bone2")

def altar(cx=128, cz=196):
    """The summoning place: an island in the frozen lake, the stand for his skull in the middle, nine black needles chained to the roof."""
    b = Block(cx, 12, cz, 30, 88, 30, 4); r = np.sqrt(b.x ** 2 + b.z ** 2); on = np.arctan2(b.z, b.x)
    for k in range(5): b.put((r <= 23 - k * 3.4 + 1.2 * np.sin(on * 9 + k)) & (b.y <= 1 + k) & (b.y > k - 4), "black" if k % 2 else "ash")
    b.put((r < 9.4) & (r > 8) & (b.y == 5), "blood"); b.put((np.abs(np.sin(on * 4.5)) < .12) & (r > 9) & (r < 22) & (b.y <= 5) & (b.y > 0), "blood")
    for k in range(9):
        a = k * 2 * math.pi / 9 + .35; x, z = 18 * math.cos(a), 18 * math.sin(a); h = 25 + 7 * (k % 3); t = np.clip(b.y / h, 0, 1); e = np.maximum(abs(b.x - x), abs(b.z - z)); b.put((e <= 2.8 * (1 - t) + .4) & (b.y >= 0) & (b.y < h), "black"); b.put((e <= 3) & (b.y == 9) & (e > 1), "dark iron"); b.put(b.bar((x, h - 4, z), (x * .35, 72, z * .35), .5), "dark iron", True); b.put((abs(b.x - x * .8) < 1) & (abs(b.z - z * .8) < 1) & (b.y > 3) & (b.y < 7), "fire", True)
    b.put((np.maximum(abs(b.x), abs(b.z)) <= 2) & (b.y <= 7) & (b.y > 4), "stone"); b.put((r < .8) & (b.y > 7) & (b.y < 12), "wood"); b.put((abs(b.x) <= 1) & (b.z == 0) & (b.y == 10), "wood"); b.put(b.ball(0, 13, 0, 1.6, 1.6, 1.8) <= 1, "bone")
    for sx in (-1, 1):                                                                 # a high back of blades behind the stand
        for k in range(6): b.put(b.bar((sx * (1.5 + k * 1.2), 4, 6), (sx * (3 + k * 3.4), 30 - k * 3.6, 9 - k * .6), 1, .3), "iron" if k % 2 else "dark iron")

def falls():
    """Blood out of the roof, down the side walls, into two pools."""
    for x, z, w in ((30, 150, 5), (226, 176, 6), (40, 232, 4), (214, 96, 4)):
        y = ground(x, z); b = Block(x, y, z, 14, 96, 14, 4); r = np.sqrt(b.x ** 2 + b.z ** 2); b.put((r <= 12 + 2 * np.sin(np.arctan2(b.z, b.x) * 5)) & (b.y <= 0) & (b.y > -3), "blood"); b.put((abs(b.x) <= w * .5) & (abs(b.z + np.round(1.4 * np.sin(b.y / 7))) <= w) & ((b.z * 7 + b.y // 9) % 5 != 0) & (b.y > 0), "blood", True)

def gallows():
    """Both sides of the way: gibbets, stakes, wheels, and swords as high as houses stuck in the ground."""
    for k in range(34):
        x, z = R.choice((R.randint(24, 92), R.randint(164, 232))), R.randint(48, 246); y = ground(x, z); kind = R.random(); b = Block(x, y, z, 12, 44, 12, 5)
        if kind < .4: h = R.randint(14, 24); b.put(b.bar((0, -2, 0), (0, h, 0), 1.1), "wood"); b.put(b.bar((0, h, 0), (8, h, 0), .9), "wood"); b.put(b.bar((0, h - 6, 0), (5, h, 0), .6), "wood"); b.put((b.x == 7) & (b.z == 0) & (b.y < h) & (b.y > h - 6), "dark iron"); e = np.maximum(abs(b.x - 7), abs(b.z)); b.put((e == 1) & ((b.x + b.z) % 2 == 0) & (b.y > h - 11) & (b.y <= h - 6), "iron"); b.put((e == 0) & (b.y > h - 11) & (b.y < h - 7), "bone")
        elif kind < .65:
            h = R.randint(26, 38); d = R.uniform(-6, 6); m = b.bar((0, -3, 0), (d, h * .7, 0), 1.9, 2.5) & (abs(b.z) <= 1); b.put(m, "iron"); b.put(m & (abs(b.x - d * b.y / (h * .7)) < 1), "dark iron"); b.put(b.bar((d - 7, h * .7, 0), (d + 7, h * .7 + 1, 0), 1.3), "black"); b.put(b.bar((d, h * .7, 0), (d * 1.4, h, 0), 1), "red"); b.put(b.ball(d * 1.4, h, 0, 2) <= 1, "black")
        else:
            for q in range(5): u, v, h = R.randint(-8, 8), R.randint(-8, 8), R.randint(7, 15); b.put((b.x == u) & (b.z == v) & (b.y < h) & (b.y > -4), "black"); b.put(b.ball(u, h - 1, v, 1.3, 1.5, 1.3) <= 1, "bone")

def temple_hall():
    """Seen apart: the bottom hall of the temple. His coffin at the end, and right in front of it the floor torn open: you cannot miss the way down."""
    global g
    g = np.zeros((72, 48, 96), np.uint8); x, y, z = np.meshgrid(np.arange(72) - 36, np.arange(48) - 16, np.arange(96), indexing="ij"); n1 = smooth_noise(9, 11, (72, 96, 48)).transpose(0, 2, 1)
    wall = (abs(x) > 27) | (y > 25) | (z > 82) | (z < 3) | (y <= 0); g[wall] = K["rust"]; g[wall & (n1 > .5)] = K["rock"]; g[(y == 0) & (abs(x) <= 27)] = K["ash"]; g[(y == 0) & (abs(x) <= 6) & (z < 50)] = K["black"]; g[(y == 0) & (abs(x) == 6) & (z < 50)] = K["gold"]
    for k in range(5):
        for sx in (-1, 1): r = np.maximum(abs(x - 19 * sx), abs(z - 14 - k * 14)); g[(r <= 3) & (y > 0) & (y < 26)] = K["rock"]; g[(r <= 4) & ((y < 3) | (y > 22)) & (y > 0) & (y < 26)] = K["black"]; g[(abs(x - 14 * sx) <= 0) & (abs(z - 14 - k * 14) <= 0) & (y > 0) & (y < 4)] = K["dark iron"]; g[(abs(x - 14 * sx) <= 0) & (abs(z - 14 - k * 14) <= 0) & (y == 4)] = K["fire"]
    for k in range(4): g[(abs(x) <= 13 - k * 2) & (z > 66 + k * 2) & (y <= k + 1) & (y > 0)] = K["black" if k % 2 else "stone"]                  # the steps of the coffin
    lie = (z - 75) / 6.5; wide = 3.6 - 1.6 * np.abs(x * 0) - .0; cof = (abs(x) <= np.where((y - 5) / 14 > .66, 4.4 - ((y - 5) / 14 - .66) * 5, 2.6 + (y - 5) / 14 * 2.7)) & (y >= 5) & (y <= 19) & (z >= 75) & (z <= 79)      # upright, leaning on the wall behind it, open
    g[cof] = K["gold"]; inner = cof & (abs(x) <= np.where((y - 5) / 14 > .66, 3 - ((y - 5) / 14 - .66) * 4, 1.4 + (y - 5) / 14 * 2.4)) & (y > 5) & (y < 18) & (z < 78); g[inner] = 0; g[inner & (z == 77)] = K["black"]
    body = (((x / 1.7) ** 2 + ((y - 10.5) / 5) ** 2 + ((z - 77) / 1.3) ** 2) <= 1); g[body] = K["bone2"]; g[body & (y % 3 == 0)] = K["bark"]; g[(abs(x) <= 2) & (y == 12) & (z == 75)] = K["gold"]                      # his body wrapped, and no head on it
    for sx in (-1, 1): g[(abs(x - 9 * sx) <= 1) & (abs(z - 76) <= 1) & (y > 4) & (y < 17)] = K["black"]; g[(abs(x - 9 * sx) <= 1) & (abs(z - 76) <= 1) & (y >= 17) & (y < 19)] = K["fire"]
    hole = ((x / 10.5) ** 2 + ((z - 53) / 9.5) ** 2) + .5 * (n1 - .5); g[(hole < 1) & (y <= 0) & (y > -16)] = 0; g[(hole < 1.35) & (hole >= 1) & (y == 0)] = K["red"]; g[(hole < 1.12) & (hole >= 1) & (y == 1) & ((x + z) % 3 == 0)] = K["bone"]; g[(hole < 1) & (y <= -15)] = K["ember"]
    for k in range(15): g[(abs(x) <= 3) & (np.abs(z - 45 - k) <= 0) & (y <= -k) & (y > -k - 2)] = K["bone"]                                 # a stair of bones going into it
    return g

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
    for x, z, h, w in ((104, 108, 36, 6), (152, 108, 40, 6), (128, 196, 34, 8), (86, 200, 34, 4), (170, 200, 36, 4), (60, 130, 26, 4), (200, 150, 30, 4), (212, 220, 24, 3), (40, 250, 26, 3)):
        b = Block(x, 60, z, 12, 43, 12, 60); up = -b.y + 34; e = np.maximum(abs(b.x), abs(b.z)); cone = np.where(up < h * .55, w, w * (1 - (up - h * .55) / (h * .45))); b.put((e <= cone) & (up <= h) & (up > -9), "stone"); b.put((e == w) & (up > 4) & (up < h * .5) & (np.minimum(abs(b.x), abs(b.z)) <= 1) & (up % 9 < 5), "window"); b.put((e <= .5) & (up > h) & (up < h + 9), "iron")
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

def build(): cave(); way_in(); litter(); falls(); city(); skull(); heaven(); ribs(); gallows(); altar(); return g
VIEWS = {"arrival": ((128, 65, 17), (128, 34, 170)), "ribs": ((131, 19, 88), (127, 30, 190)), "altar": ((140, 36, 162), (127, 24, 198)), "gate": ((116, 24, 222), (129, 42, 276)), "gallows": ((58, 34, 70), (96, 28, 190)), "coffin": ((40, 25, 14), (36, 19, 66))}
if __name__ == "__main__":
    out = sys.argv[1]; names = sys.argv[2:] or list(VIEWS); pal = [(*C[k], 1 if i else 0) for i, k in enumerate(C)]
    for hall in (True, False):
        todo = [n for n in names if (n == "coffin") == hall]
        if not todo: continue
        temple_hall() if hall else build(); light = glow_of(g, LAMPS, 4, 9, .42)
        for n in todo: e, l = VIEWS[n]; shoot(g, pal, [c + .5 for c in e], [c + .5 for c in l], 1100, 720, 82, sun=(.2, .8, -.5), haze=230, sky=np.array((80, 24, 16), np.float32), ambient=.4, direct=.18, glow=light).save(os.path.join(out, f"hell_{n}.png")); print(n, flush=True)
