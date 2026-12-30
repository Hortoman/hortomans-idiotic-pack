#!/usr/bin/env python3
"""THE HELL UNDER THE MARTIAN TEMPLE (T41): after the Hell of Bosch's Garden of Earthly Delights (about 1500, free for all to use) and in the rust-and-bone mood of heavy metal sleeves of the
eighties, with pictures of our own. Python + numpy. One hall in the solid rock behind the gate under the coffin (mars_tomb.py): 256 x 320 cells, about 85 high.
Its own cells: x 0..255, y as in the world, z 0..319; from the landing pad that is dx = x - 128, dz = z + 207. North wall with the balcony | stair of a spine | ribs | black lake with the
summoning place | burning town, the skull | overhead a cathedral upside down. No giant statues (his order).
babel_gen.py calls emit(): per chunk structures of what is not plain air, and scripts/mars_hell_data.js. Where nothing is written the rock of the place stays.
python3 mars_hell.py        builds it and runs the proofs. Pictures: python3 tools/hell_view.py OUTDIR"""
import json, math, os, random, sys
from collections import deque
import numpy as np
import babel_gen as G
from babel_tower import smooth_noise

OX, OZ, FACE = -128, 207, 61                               # first cell from the pad; the floor of the balcony (the gate of mars_tomb.py stands on it)
NX, NY, NZ = 256, 104, 320
# what each thing is made of: name: (block, colour in the pictures[, states])
C = {"air": ("air", (0, 0, 0)), "rock": ("brown_terracotta", (77, 51, 35)), "rust": ("red_terracotta", (143, 61, 46)), "ash": ("smooth_basalt", (72, 72, 78)), "black": ("blackstone", (42, 35, 40)), "ice": ("black_stained_glass", (34, 42, 56)), "deep": ("blue_ice", (116, 167, 253)),
     "blood": ("red_stained_glass", (150, 20, 16)), "glow": ("lava", (207, 91, 20), dict(liquid_depth=0)), "clot": ("nether_wart_block", (114, 3, 2)), "bone": ("bone_block", (229, 225, 207), dict(pillar_axis="y")), "bone2": ("smooth_sandstone", (223, 214, 170)), "bark": ("stripped_dark_oak_log", (96, 76, 49), dict(pillar_axis="y")),
     "iron": ("light_gray_concrete", (125, 125, 115)), "dark iron": ("polished_deepslate", (72, 72, 73)), "chain": ("iron_chain", (60, 65, 80), dict(pillar_axis="y")), "cage": ("iron_bars", (136, 139, 135)), "wood": ("dark_oak_planks", (66, 43, 20)), "red": ("red_nether_brick", (69, 7, 9)), "stone": ("mud_bricks", (137, 103, 79)), "slate": ("deepslate_tiles", (54, 54, 55)),
     "fire": ("shroomlight", (240, 146, 70)), "ember": ("magma", (190, 80, 30)), "flame": ("fire", (255, 170, 60), dict(age=0)), "window": ("ochre_froglight", (250, 220, 150), dict(pillar_axis="y")), "lamp": ("lantern", (255, 200, 120), dict(hanging=False)), "hung": ("lantern", (255, 200, 120), dict(hanging=True))}
K = {k: i for i, k in enumerate(C)}; LAMPS = {K["fire"]: (1, .45, .12), K["flame"]: (.8, .35, .1), K["ember"]: (.35, .1, .02), K["glow"]: (.5, .12, .03), K["window"]: (.8, .42, .14), K["lamp"]: (.9, .62, .3), K["hung"]: (.9, .62, .3)}
chests, spawns, sites = [], [], {}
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
    lake = ((fx - 130) / (52 + 16 * N1[:, 50, :])) ** 2 + ((fz - 192) / (44 + 10 * N1[:, 70, :])) ** 2; river = np.abs(fx - 128 - 26 * np.sin(fz / 31) - 10 * np.sin(fz / 13)) + 60 * ((fz < 225) | (fz > 300))
    floor = np.where(lake < 1.25, np.minimum(floor, 12 + 14 * np.clip(lake - 1, 0, 1)), floor); floor = np.where(river < 9, np.minimum(floor, 11 + np.maximum(0, river - 4)), floor)
    roof = 96 - 9 * N1[:, 90, :] - 5 * N2[:, 90, :] - 60 * np.clip(edge - .55, 0, 1.2)
    close = 300 * np.clip(edge - .9, 0, 1); floor = np.minimum(floor + close, 200); roof = roof - close                     # shut all round, well inside the edge
    f, r = floor[:, None, :], roof[:, None, :]; g = np.zeros((NX, NY, NZ), np.uint8); solid = (y <= f) | (y >= r)
    v = N2 * .6 + N1 * .4; g[solid] = np.array([K["black"], K["black"], K["ash"], K["rock"], K["rust"]], np.uint8)[np.clip((v * 5).astype(int), 0, 4)][solid]
    m = (lake < 1)[:, None, :] & (y <= 12); g[np.broadcast_to(m, g.shape)] = K["deep"]; g[np.broadcast_to(m & (y == 12), g.shape)] = K["ice"]; g[np.broadcast_to(m & (y < 11), g.shape)] = K["black"]; m = (lake < .96)[:, None, :] & (y == 12) & (N2 > .62); g[np.broadcast_to(m, g.shape)] = K["black"]
    m = (river < 5)[:, None, :] & (y <= 10) & (lake >= 1)[:, None, :]; g[np.broadcast_to(m, g.shape)] = K["black"]; g[np.broadcast_to(m & (y == 9), g.shape)] = K["glow"]; g[np.broadcast_to(m & (y == 10), g.shape)] = K["blood"]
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
    b.put((r < 9.4) & (r > 8) & (b.y == 5), "clot"); b.put((np.abs(np.sin(on * 4.5)) < .12) & (r > 9) & (r < 22) & (b.y <= 5) & (b.y > 0), "clot")
    for k in range(9):
        a = k * 2 * math.pi / 9 + .35; x, z = 18 * math.cos(a), 18 * math.sin(a); h = 25 + 7 * (k % 3); t = np.clip(b.y / h, 0, 1); e = np.maximum(abs(b.x - x), abs(b.z - z)); b.put((e <= 2.8 * (1 - t) + .4) & (b.y >= 0) & (b.y < h), "black"); b.put((e <= 3) & (b.y == 9) & (e > 1), "dark iron"); b.put((b.x == round(x)) & (b.z == round(z)) & (b.y >= h), "chain", True); b.put((abs(b.x - x * .8) < 1) & (abs(b.z - z * .8) < 1) & (b.y > 3) & (b.y < 7), "fire", True)
    b.put((np.maximum(abs(b.x), abs(b.z)) <= 2) & (b.y <= 7) & (b.y > 4), "stone"); spawns.append(["minecraft:armor_stand", cx, 20, cz])
    for sx in (-1, 1):                                                                 # a high back of blades behind the stand
        for k in range(6): b.put(b.bar((sx * (1.5 + k * 1.2), 4, 6), (sx * (3 + k * 3.4), 30 - k * 3.6, 9 - k * .6), 1, .3), "iron" if k % 2 else "dark iron")

def falls():
    """Blood out of the roof, down the side walls, into two pools."""
    for x, z, w in ((30, 150, 5), (226, 176, 6), (40, 232, 4), (214, 96, 4)):
        y = ground(x, z); b = Block(x, y, z, 14, 96, 14, 4); r = np.sqrt(b.x ** 2 + b.z ** 2); b.put((r <= 12 + 2 * np.sin(np.arctan2(b.z, b.x) * 5)) & (b.y <= -1) & (b.y > -3), "glow"); b.put((r <= 12 + 2 * np.sin(np.arctan2(b.z, b.x) * 5)) & (b.y == 0), "blood"); b.put((abs(b.x) <= w * .5) & (abs(b.z + np.round(1.4 * np.sin(b.y / 7))) <= w) & ((b.z * 7 + b.y // 9) % 5 != 0) & (b.y > 0), "blood", True)

def gallows():
    """Both sides of the way: gibbets, stakes, wheels, and swords as high as houses stuck in the ground."""
    for k in range(34):
        x, z = R.choice((R.randint(24, 92), R.randint(164, 232))), R.randint(48, 246); y = ground(x, z); kind = R.random(); b = Block(x, y, z, 12, 44, 12, 5)
        if kind < .4: h = R.randint(14, 24); b.put(b.bar((0, -2, 0), (0, h, 0), 1.1), "wood"); b.put(b.bar((0, h, 0), (8, h, 0), .9), "wood"); b.put(b.bar((0, h - 6, 0), (5, h, 0), .6), "wood"); b.put((b.x == 7) & (b.z == 0) & (b.y < h) & (b.y > h - 6), "chain"); e = np.maximum(abs(b.x - 7), abs(b.z)); b.put((e == 1) & ((b.x + b.z) % 2 == 0) & (b.y > h - 11) & (b.y <= h - 6), "cage"); b.put((e == 0) & (b.y > h - 11) & (b.y < h - 7), "bone")
        elif kind < .65:
            h = R.randint(26, 38); d = R.uniform(-6, 6); m = b.bar((0, -3, 0), (d, h * .7, 0), 1.9, 2.5) & (abs(b.z) <= 1); b.put(m, "iron"); b.put(m & (abs(b.x - d * b.y / (h * .7)) < 1), "dark iron"); b.put(b.bar((d - 7, h * .7, 0), (d + 7, h * .7 + 1, 0), 1.3), "black"); b.put(b.bar((d, h * .7, 0), (d * 1.4, h, 0), 1), "red"); b.put(b.ball(d * 1.4, h, 0, 2) <= 1, "black")
        else:
            for q in range(5): u, v, h = R.randint(-8, 8), R.randint(-8, 8), R.randint(7, 15); b.put((b.x == u) & (b.z == v) & (b.y < h) & (b.y > -4), "black"); b.put(b.ball(u, h - 1, v, 1.3, 1.5, 1.3) <= 1, "bone")

def city():
    """Along the far end: a town that has been burning for ever, black against its own light."""
    for k in range(120):
        x = R.randint(6, 248); d = abs(x - 128) / 122; z = R.randint(int(258 - 14 * d), 304); y = ground(x, z)
        if abs(x - 128) < 27 and z < 296 or y > 34: continue
        kind = R.random(); w = R.randint(3, 7); h = R.randint(10, 30) + (14 if kind > .8 else 0); b = Block(x, y, z, 10, 60, 10, 6); wall = np.maximum(abs(b.x), abs(b.z)); top = h - 5 * (N2[x, 40, z] > .5) * (abs(b.x) // 2 % 2) - (b.x + w) * R.choice((0, 0, 1))
        if kind > .8: r = np.sqrt(b.x ** 2 + b.z ** 2); b.put((r <= w) & (b.y <= h), "black"); b.put((r <= w * (1 - (b.y - h) / 14)) & (b.y > h) & (b.y < h + 14), "ash")
        else: b.put((wall <= w) & (b.y <= top), "black" if kind < .5 else "ash"); b.put((wall <= w - 1) & (b.y > 2) & (b.y <= top + 1), "air"); b.put((wall <= w - 2) & (b.y == 3) & ((b.x + b.z) % 3 == 0), "fire")
        b.put((wall == w) & (b.y > 4) & (b.y < h - 3) & (b.y % 6 < 3) & ((b.x + b.z) % 4 == 0) & (kind < .95), "window")
    for k in range(46): x, z = R.randint(4, 250), R.randint(268, 308); y = min(60, ground(x, z)); r = R.uniform(2, 5); b = Block(x, y, z, 6, 20, 6, 2); b.put((np.sqrt(b.x ** 2 + b.z ** 2) <= r * (1 - b.y / (r * 3.4))) & (b.y >= 0) & (b.y < r * 3.4), "fire" if k % 3 else "ember", True)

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
    b.put((abs(b.x) < 5) & (b.y == -2) & (b.z < 24), "blood"); b.put((abs(b.x) < 5) & (b.y == -3) & (b.z < 24), "glow")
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
        b.put((up >= 20) & (up <= 20 + (24 - abs(b.x)) * .5) & (up >= 18.4 + (24 - abs(b.x)) * .5) & (abs(b.x) <= 25), "slate")
    for x, z, h, w in ((104, 108, 36, 6), (152, 108, 40, 6), (128, 196, 34, 8), (86, 200, 34, 4), (170, 200, 36, 4), (60, 130, 26, 4), (200, 150, 30, 4), (212, 220, 24, 3), (40, 250, 26, 3)):
        b = Block(x, 60, z, 12, 43, 12, 60); up = -b.y + 34; e = np.maximum(abs(b.x), abs(b.z)); cone = np.where(up < h * .55, w, w * (1 - (up - h * .55) / (h * .45))); b.put((e <= cone) & (up <= h) & (up > -9), "stone"); b.put((e == w) & (up > 4) & (up < h * .5) & (np.minimum(abs(b.x), abs(b.z)) <= 1) & (up % 9 < 5), "window"); b.put((e <= .5) & (up > h) & (up < h + 9), "iron")
    for k in range(22):                                                                # chains, cages on some
        x, z, l = R.randint(30, 226), R.randint(50, 250), R.randint(16, 48); b = Block(x, 60, z, 3, 42, 3, 46); up = -b.y + 34; b.put((b.x == 0) & (b.z == 0) & (up < l) & (up > -9), "chain", True)
        if k % 2: e = np.maximum(abs(b.x), abs(b.z)); b.put((e == 2) & ((b.x + b.z) % 2 == 0) & (up >= l) & (up < l + 6), "cage"); b.put((e <= 2) & ((up == l) | (up == l + 6)), "dark iron"); b.put((e == 0) & (up > l + 3) & (up < l + 6), "bone"); b.put((e == 0) & (up == l + 1) & (k % 4 == 1), "hung")

def way_in():
    """Where the passage from the temple ends: a balcony half way up the near wall, and a spine for a staircase."""
    y = FACE; b = Block(128, y, 14, 16, 20, 18, 60); b.put((abs(b.x) <= 5) & (b.y > 0) & (b.y < 11 - abs(b.x) * .6) & (b.z < 16), "air"); r = np.sqrt(b.x ** 2 + (b.z - 2) ** 2); b.put((r <= 12) & (b.y <= 0) & (b.y > -3 - (12 - r) * 1.6), "stone"); b.put((r <= 12) & (b.y > 0) & (b.y < 13), "air"); b.put((r <= 12) & (r > 11) & (b.y == 1) & (b.x % 3 != 0) & ~((abs(b.x) < 3) & (b.z > 8)), "bone")
    pts = [(128 + 26 * math.sin(k / 19), FACE - k * .62, 26 + k * .95) for k in range(74)]
    for k, (x, yy, z) in enumerate(pts):
        b = Block(round(x), round(yy), round(z), 9, 9, 3, 12); b.put((abs(b.x) <= 3) & (b.y <= 0) & (b.y > -3) & (abs(b.z) <= 1), "bone"); b.put((abs(b.x) <= 3) & (b.y > 0) & (abs(b.z) <= 1) & (b.y < 6), "air")
        if k % 5 == 0 and k > 9: [b.put(b.bar((3 * sx, -1, 0), (8 * sx, 7, 0), 1.2, .6), "bone2") for sx in (-1, 1)]; b.put(b.bar((0, -2, 0), (0, -8, 0), 1.4, .7), "bone2")
        if k % 15 == 7: b.put((abs(b.x) == 3) & (b.y == 1) & (b.z == 0), "bone"); b.put((abs(b.x) == 3) & (b.y == 2) & (b.z == 0), "lamp")

def litter():
    for _ in range(90):
        x, z = R.randint(14, 242), R.randint(34, 250); y = ground(x, z)
        if g[x, y + 1, z] or g[x, y, z] in (K["ice"], K["blood"]): continue
        k = R.random(); b = Block(x, y, z, 7, 18, 7, 2)
        if k < .4: h = R.randint(5, 14); a = R.uniform(0, 6); b.put(b.bar((0, -1, 0), (h * .3 * math.cos(a), h, h * .3 * math.sin(a)), 1.2, .5), "black"); [b.put(b.bar((h * .15 * math.cos(a), h * .5, h * .15 * math.sin(a)), (4 * math.cos(a + q), h * .8, 4 * math.sin(a + q)), .6), "black") for q in (1.5, 4)]      # dead trees
        elif k < .6: [b.put(b.bar((q, -1, 0), (q * .7, 6 - abs(q) * .5, 3), .7), "bone") for q in (-4, -2, 0, 2, 4)]                      # ribs
        elif k < .75: b.put((np.sqrt(b.x ** 2 + b.z ** 2) <= 1.6) & (b.y >= 0) & (b.y < 2), "fire"); b.put((b.x == 0) & (b.z == 0) & (b.y == 2), "ember")
        elif k < .9: b.put(b.bar((0, 0, 0), (0, 10, 0), .5), "wood"); r = np.sqrt(b.x ** 2 + b.z ** 2); b.put((r <= 4.2) & (r > 3) & (b.y == 10), "wood"); b.put((b.x == 0) & (b.z == 0) & (b.y == 11), "bone")      # wheels on poles
        else: b.put(b.ball(0, 1, 0, 3, 3, 3.6) <= 1, "bone"); [b.put(b.ball(1.3 * s, 2, -3, 1) <= 1, "black") for s in (-1, 1)]

def flames():
    """Real fire on top of what burns in the town; nothing there can catch."""
    top = np.zeros(g.shape, bool); top[:, 1:, 248:] = (np.isin(g[:, :-1, 248:], (K["ember"],))) & (g[:, 1:, 248:] == 0); g[top] = K["flame"]

def open_roads():
    """What the walks need: from the foot of the spine through the ribs over the lake to the stand, and on to the mouth of the skull."""
    def lane(pts, w):
        for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
            n = max(abs(x2 - x1), abs(z2 - z1))
            for k in range(n + 1):
                x, z = round(x1 + (x2 - x1) * k / n), round(z1 + (z2 - z1) * k / n)
                for a in range(-w, w + 1):
                    y = ground(x + a, z); col = g[x + a, y + 1:y + 6, z]; col[np.isin(col, (K["black"], K["bone"], K["fire"], K["ember"], K["wood"], K["bone2"]))] = 0
    lane([(120, 92), (128, 100), (128, 150)], 2); lane([(128, 222), (128, 262)], 3)

def treasure():
    y = 12
    for x, z, l in ((122, 288, "treasure"), (134, 288, "treasure"), (128, 288, "hell")):
        if l == "hell": g[127:130, 11, 287:290] = K["black"]
        q = next(q for q in range(9, 24) if g[x, q, z] == 0 and g[x, q + 1, z] == 0 and g[x, q - 1, z]); chests.append([x, q, z, l])
    n = 0
    for _ in range(4000):                                                              # and in four of the burning houses, or before them
        x, z = R.randint(20, 236), R.randint(240, 268); y = ground(x, z) + 1
        if n < 4 and (g[x, y:y + 3, z] == 0).all() and g[x, y - 1, z] and seen[x, y, z] and all(abs(x - c[0]) > 30 for c in chests[3:]): chests.append([x, y, z, "hoard"]); n += 1

def build():
    global seen
    R.seed(1504); [v.clear() for v in (chests, spawns, sites)]
    cave(); way_in(); litter(); falls(); city(); skull(); heaven(); ribs(); gallows(); open_roads(); altar(); flames(); seen = walk(); treasure()
    sites.update(balcony=[128, FACE + 1, 16], stand=[128, next(q for q in range(12, 30) if (g[128, q:q + 3, 184] == 0).all()), 184], skull=[128, FEET(128, 270), 270])
    return g
def FEET(x, z): return next(int(q) for q in range(8, 40) if seen[x, q, z])

# ---------------- proofs ----------------
def walk():
    """Every cell somebody who came through the gate can stand in: one block up, any way down to 3."""
    soft = np.isin(g, [K[k] for k in ("air", "lamp", "hung", "chain")]); firm = ~soft & ~np.isin(g, [K[k] for k in ("glow", "flame", "cage")]); s = (128, FACE + 1, 8); assert soft[s] and firm[128, FACE, 8], "the gate is blocked"
    out = np.zeros(g.shape, bool); out[s] = True; q = deque([s])
    while q:
        x, y, z = q.popleft()
        for a, b in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if not (0 <= a < NX and 0 <= b < NZ): continue
            for c in (y + 1, y, y - 1, y - 2, y - 3):
                if c < 2 or not (soft[a, c, b] and soft[a, c + 1, b] and firm[a, c - 1, b]): continue
                if c > y and not soft[x, y + 2, z] or c < y and not soft[a, c:y + 2, b].all() or out[a, c, b]: break
                out[a, c, b] = True; q.append((a, c, b)); break
    return out
def check(surface=None):
    w = walk(); near = lambda x, y, z, r=1: w[x - r:x + r + 1, y - 1:y + 2, z - r:z + r + 1].any()
    for k, (x, y, z) in sites.items(): assert w[x, y, z], ("cannot be walked to", k)
    for c in chests: assert near(*c[:3]) and g[c[0], c[1], c[2]] == 0 and g[c[0], c[1] - 1, c[2]], ("chest", c)
    for i, x, y, z in spawns: assert g[x, y, z] == 0 and g[x, y - 1, z] and near(x, y - 2, z, 3), ("stands in something", i, y)
    assert w[:, :, 20:].sum() > 20000, int(w.sum())
    hollow = g == 0; assert not hollow[0].any() and not hollow[-1].any() and not hollow[:, :, -1].any() and not hollow[:, :3].any(), "open at the side"
    assert (g[126:131, FACE + 1:FACE + 6, 7:12] == 0).all() and (g[126:131, FACE, 7:12] > 0).all(), "the gate does not meet the balcony"
    if surface is not None: tops = np.where(hollow.any(1), NY - 1 - hollow[:, ::-1].argmax(1), 0); assert (surface - tops)[hollow.any(1)].min() >= 8, ("the roof is thin", int((surface - tops)[hollow.any(1)].min()))
    return dict(cells=int(w.sum()), chests=len(chests), blocks=int((g > 0).sum()), hollow=int(hollow.sum()))

def written():
    """What the game must be told: all the air, and what is solid within three cells of it. 0 = leave the rock."""
    near = g == 0
    for _ in range(3):
        n = near.copy()
        for ax in range(3): n |= np.roll(near, 1, ax) | np.roll(near, -1, ax)
        near = n
    out = np.zeros(g.shape, np.uint8); out[near] = g[near] + 1; out[:, :3] = 0; out[:, :, :7] = 0; return out      # z 0..6 is the temple's: its passage and the gate
def emit(surface=None):
    build(); proof = check(surface); w = written(); keys = list(C); pieces, air, cells = [], [], 0
    for i in range(0, NX, 16):
        for j in range(0, NZ, 16):
            part = w[i:i + 16, :, j:j + 16]; kind = ["x" if not part[:, y].any() else "a" if (part[:, y] == 1).all() else "b" for y in range(NY)]; y = 0
            while y < NY:
                e = y
                while e < NY and kind[e] == kind[y]: e += 1
                if kind[y] == "a" and e - y < 5 and y and kind[y - 1] == "b": kind[y:e] = ["b"] * (e - y); y = max(0, y - 1); continue
                y = e
            y = 0; n = 0
            while y < NY:
                e = y
                while e < NY and kind[e] == kind[y]: e += 1
                if kind[y] == "a": air.append([i // 16, j // 16, y, e - 1])
                if kind[y] == "b":
                    arr = part[:, y:e]; used = sorted(int(v) for v in np.unique(arr) if v); lut = np.full(256, -1, "<i4")
                    for k, v in enumerate(used): lut[v] = k
                    G.write(f"structures/qol/hell_{i // 16}_{j // 16}_{n}.mcstructure", G.structure(lut[arr], [G.block("minecraft:" + C[keys[v - 1]][0], **(C[keys[v - 1]][2] if len(C[keys[v - 1]]) > 2 else {})) for v in used])); pieces.append([i // 16, j // 16, n, y]); n += 1; cells += arr.size
                y = e
    at = lambda x, y, z: [x + OX, y, z + OZ]; dump = lambda v: json.dumps(v, separators=(",", ":"))
    G.write("scripts/mars_hell_data.js", "// GENERATED by mars_hell.py. Do not edit by hand. Cells are dx, dz from the landing pad; y as in the world.\n"
            f"export const CORNER = [{OX}, {OZ}], SIZE = [{NX}, {NY}, {NZ}];\nexport const PIECES = {dump(pieces)};   // [chunk x, chunk z from the corner, number, lowest y]: structure qol:hell_x_z_number\nexport const AIR = {dump(air)};   // [chunk x, chunk z, y from, y to]: only air, dug with one command\n"
            f"export const CHESTS = {dump([at(*c[:3]) + [c[3]] for c in chests])};\nexport const SPAWNS = {dump([[s[0], s[1] + OX + .5, s[2], s[3] + OZ + .5] for s in spawns])};\nexport const SITES = {dump({k: at(*v) for k, v in sites.items()})};\n", "w")
    print("hell:", len(pieces), "pieces,", len(air), "holes,", round(cells * 8 / 1e6), "MB,", proof)
if __name__ == "__main__": build(); print(check())
