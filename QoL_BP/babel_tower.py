#!/usr/bin/env python3
"""The Tower of Babel, version 3 (T40): a ziggurat of seven stages with hanging gardens, one maze a floor, a dead cedar grove on top. Pure Python + numpy, offline.
`master()` makes every block of the 192 x 192 x 384 build: g[x + 96, z + 96, y + 64]. The tower is centred on block 0, 0 (odd widths), the pit round it is the one of babel_calc.py.
babel_maze.py plans the floors, this file builds them. babel_gen.py calls `emit()`. Pictures: `python3 tools/babel_view.py OUTDIR`."""
import random, struct, sys
from collections import deque
import numpy as np
import babel_calc as C
import babel_gen as G
import babel_maze as M

X0, NX, NZ, NY = 96, 192, 192, 384
G0 = C.GROUND + 64                          # layer of Y 64: where you stand on the rim
AIR_TOP = 174                               # over the pit the land is cut away up to Y 110
ARENA = M.FIRST + M.FLOOR_H * sum(s[0] for s in M.STAGES)     # the summit's floor layer
MARK = ARENA - 3                            # layer of the hidden gold the script finds the tower by (4 x 4 cells, -2 .. 1)

# ---------------- palette: name -> block, and its colour for the pictures ----------------
BL, RGB = {}, {}
def reg(key, ident, rgb, **states): BL[key] = G.block("minecraft:" + ident, **states); RGB[key] = rgb
reg("air", "air", (0, 0, 0))
for k, i, c in [("stone", "stone", (125, 125, 125)), ("cobble", "cobblestone", (122, 121, 121)), ("mossyc", "mossy_cobblestone", (110, 118, 94)), ("tuff", "tuff_bricks", (98, 103, 95)), ("brick", "stone_bricks", (122, 121, 122)), ("mossy", "mossy_stone_bricks", (115, 121, 105)), ("crackb", "cracked_stone_bricks", (118, 117, 118)),
    ("mud", "mud_bricks", (137, 103, 79)), ("packed", "packed_mud", (142, 106, 79)), ("browntc", "brown_terracotta", (77, 51, 35)), ("terra", "hardened_clay", (152, 94, 67)), ("redtc", "red_terracotta", (143, 61, 46)), ("bricks", "brick_block", (150, 97, 83)), ("orangetc", "orange_terracotta", (161, 83, 37)), ("whitetc", "white_terracotta", (209, 178, 161)),
    ("sand", "sandstone", (216, 203, 155)), ("cut", "cut_sandstone", (217, 206, 159)), ("smooth", "smooth_sandstone", (223, 214, 170)), ("chisel", "chiseled_sandstone", (216, 202, 154)), ("calcite", "calcite", (223, 224, 220)), ("diorite", "polished_diorite", (192, 193, 194)), ("quartz", "smooth_quartz", (235, 229, 222)),
    ("dripst", "dripstone_block", (134, 107, 92)), ("soulsoil", "soul_soil", (75, 57, 46)), ("deept", "deepslate_tiles", (54, 54, 55)), ("deepb", "deepslate_bricks", (70, 70, 71)), ("lapis", "lapis_block", (30, 67, 140)), ("bluetc", "blue_terracotta", (74, 59, 91)), ("bluec", "blue_concrete", (44, 46, 143)), ("cyantc", "cyan_terracotta", (86, 91, 91)), ("warped", "warped_planks", (43, 104, 99)), ("gold", "gold_block", (246, 208, 61)), ("yellow", "yellow_terracotta", (186, 133, 35)),
    ("blackst", "blackstone", (42, 35, 40)), ("blackb", "polished_blackstone_bricks", (48, 42, 49)), ("blackc", "cracked_polished_blackstone_bricks", (44, 37, 43)), ("wart", "nether_wart_block", (114, 2, 2)), ("crying", "crying_obsidian", (32, 10, 60)), ("magma", "magma", (142, 63, 31)),
    ("moss", "moss_block", (89, 109, 45)), ("grass", "grass_block", (110, 146, 70)), ("coarse", "coarse_dirt", (119, 85, 59)), ("rooted", "dirt_with_roots", (144, 103, 76)), ("podzol", "podzol", (91, 63, 24)), ("palemoss", "pale_moss_block", (106, 112, 105)), ("gravel", "gravel", (131, 127, 126)),
    ("lamp", "sea_lantern", (200, 230, 220)), ("frog", "ochre_froglight", (250, 245, 206)), ("shelf", "bookshelf", (117, 94, 59)), ("web", "web", (228, 233, 234)), ("spawnless", "smooth_basalt", (72, 72, 78)), ("coal", "coal_block", (16, 16, 16)), ("mosscarpet", "moss_carpet", (89, 109, 45)), ("redcarpet", "red_carpet", (160, 39, 34)), ("bars", "iron_bars", (136, 139, 135)), ("chain", "iron_chain", (60, 65, 80)),
    ("jar", "decorated_pot", (124, 68, 53)), ("azalea", "azalea", (101, 124, 47)), ("fazalea", "flowering_azalea", (112, 121, 64)), ("fern", "fern", (100, 140, 70)), ("shortgrass", "short_grass", (110, 150, 70)), ("dead", "deadbush", (107, 78, 40)), ("poppy", "poppy", (190, 50, 40)), ("mudwall", "mud_brick_wall", (137, 103, 79)), ("sandwall", "sandstone_wall", (216, 203, 155)), ("blackwall", "polished_blackstone_brick_wall", (48, 42, 49))]: reg(k, i, c)
for k, i, c in [("leaf", "azalea_leaves", (90, 114, 44)), ("fleaf", "azalea_leaves_flowered", (125, 115, 80)), ("oakleaf", "oak_leaves", (75, 115, 40)), ("jungleleaf", "jungle_leaves", (62, 120, 30))]: reg(k, i, c, persistent_bit=True, update_bit=False)
for k, i, c in [("hay", "hay_block", (166, 139, 12)), ("log", "stripped_dark_oak_log", (96, 76, 49)), ("burnt", "dark_oak_wood", (60, 46, 26)), ("palm", "jungle_wood", (85, 67, 25)), ("bone", "bone_block", (229, 225, 207)), ("basalt", "basalt", (73, 72, 77)), ("pillar", "quartz_pillar", (235, 230, 224))]: reg(k, i, c, pillar_axis="y")
reg("water", "water", (55, 95, 190), liquid_depth=0); reg("fall", "water", (90, 130, 215), liquid_depth=8)
reg("lantern", "lantern", (250, 200, 110), hanging=False); reg("lanternh", "lantern", (250, 200, 110), hanging=True); reg("soul", "soul_lantern", (110, 220, 225), hanging=False); reg("soulh", "soul_lantern", (110, 220, 225), hanging=True)
reg("fire0", "campfire", (90, 70, 50), extinguished=True); reg("palehang", "pale_hanging_moss", (106, 112, 105), tip=False); reg("barrel", "barrel", (134, 100, 58), facing_direction=1, open_bit=False)
reg("trap", "trapdoor", (124, 99, 56), direction=0, open_bit=False, upside_down_bit=True)
for d, (n, f) in enumerate([("E", 5), ("W", 4), ("S", 3), ("N", 2)]): reg("ladder" + n, "ladder", (124, 96, 54), facing_direction=f)        # named by the side it looks to
STAIRS = {"mud": "mud_brick_stairs", "sand": "sandstone_stairs", "brick": "stone_brick_stairs", "black": "polished_blackstone_brick_stairs", "deep": "deepslate_brick_stairs"}
for m, ident in STAIRS.items():
    for d, n in enumerate("EWSN"): reg(m + n, ident, RGB[{"mud": "mud", "sand": "sand", "brick": "brick", "black": "blackb", "deep": "deepb"}[m]], weirdo_direction=d, upside_down_bit=False)      # n = where it climbs to
JOIN = {}                                   # bars and low walls: one block for every set of neighbours (bits: east, west, south, north), chosen by connect()
for k, kind in (("bars", 0), ("mudwall", 1), ("sandwall", 1), ("blackwall", 1)):
    ident = BL[k]["name"][10:]; JOIN[k] = []
    for bits in range(16):
        on = {n: bool(bits >> i & 1) for i, n in enumerate(("east", "west", "south", "north"))}; key = f"{k}{bits}"; JOIN[k].append(key)
        if kind: reg(key, ident, RGB[k], wall_post_bit=bits not in (3, 12), **{"wall_connection_type_" + n: "short" if v else "none" for n, v in on.items()})
        else: reg(key, ident, RGB[k], **{"minecraft:connection_" + n: v for n, v in on.items()})
KEYS = list(BL); ID = {k: i + 1 for i, k in enumerate(KEYS)}; AIR = ID["air"]
THIN = {ID[k] for k in KEYS if k in ("mosscarpet", "redcarpet", "fern", "shortgrass", "dead", "poppy", "lanternh", "soulh", "web", "trap", "palehang") or k.startswith("ladder")}      # you walk through these
LOWWALL = [ID[k] for k in KEYS if "wall" in k]; assert len(KEYS) < 255

# ---------------- ground tools ----------------
cx = np.arange(NX) - X0; XX, ZZ = np.meshgrid(cx, cx, indexing="ij"); AX, AZ = np.abs(XX), np.abs(ZZ)
SQ = np.maximum(AX, AZ); TAN = np.where(AX >= AZ, ZZ, XX); AT = np.abs(TAN)          # ring round block 0, 0; position along a face
RING = np.maximum(np.where(XX >= 0, XX, -XX - 1), np.where(ZZ >= 0, ZZ, -ZZ - 1))    # the pit's rings (even width)
def smooth_noise(seed, cell, shape=(NX, NZ, NY)):
    """Soft random field, 0 .. 1, made of blobs about `cell` blocks wide."""
    r = np.random.default_rng(seed); a = r.random([s // cell + 3 for s in shape]).astype(np.float32)
    for ax, s in enumerate(shape):
        p = np.arange(s) / cell; i = p.astype(int); w = (p - i).astype(np.float32); w = w * w * (3 - 2 * w); w = w.reshape([-1 if k == ax else 1 for k in range(3)])
        a = np.take(a, i, ax) * (1 - w) + np.take(a, i + 1, ax) * w
    return np.clip((a - .5) * 1.7 + .5, 0, 1)
class Field: pass
N = Field()
def fields():
    N.big, N.mid = smooth_noise(1, 17), smooth_noise(2, 7); N.fine = np.random.default_rng(3).random((NX, NZ, NY), dtype=np.float32); N.wear = smooth_noise(4, 9)
def shade(ramp, value):
    """Blocks ordered dark to light, picked by a value 0 .. 1: neighbours are always one step apart, never sprinkled."""
    ids = np.array([ID[k] for k in ramp], np.uint8); return ids[np.clip((value * len(ids)).astype(int), 0, len(ids) - 1)]
def tone(y, lift=0.0): return N.big[:, :, y] * .55 + N.mid[:, :, y] * .35 + N.fine[:, :, y] * .1 + lift

# ---------------- the pit ----------------
PIT_LOW, PIT_MID, PIT_TOP = ["deepb", "tuff", "mossyc", "mossy", "brick", "cobble"], ["mud", "packed", "mud", "terra", "packed"], ["sand", "cut", "smooth"]
def pit(g):
    surf = np.full((NX, NZ), -1); face = np.full((NX, NZ), -1)
    for i in range(NX):
        for j in range(NZ):
            s = C.surface(i - X0, j - X0)
            if s is not None: surf[i, j] = s - 1 + 64
    for i in range(1, NX - 1):
        for j in range(1, NZ - 1):
            r = RING[i, j]; k = next((k for k in C.R if C.R[k] >= r), None)
            if k is None or surf[i, j] < 0 or r < C.R[k] - 1: continue
            a, b = (0, 1) if AX[i, j] < AZ[i, j] or (AX[i, j] == AZ[i, j]) else (1, 0)
            for d, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
                if RING[i + dx, j + dz] == r and surf[i + dx, j + dz] == surf[i, j] + 1: face[i, j] = d
    tr, mr = C.P["B"] // 2, C.P["B"] // 2 + C.MOAT
    moat = (RING >= tr) & (RING < mr); surf[moat] = 0
    for y in range(0, G0 + 1):
        h = y / G0; solid = surf >= y; v = tone(y)
        look = shade(PIT_LOW, v) if h < .34 + 0 else shade(PIT_MID, v)
        mixed = N.big[:, :, y] * .22 + N.fine[:, :, y] * .07 + .12 + h * 1.5                                          # the change from wet stone to mud brick to sandstone wanders up and down
        pick = np.where(mixed < .72, shade(PIT_LOW, v), np.where(mixed < 1.42, shade(PIT_MID, v), shade(PIT_TOP, v)))
        deep = surf > y + 13; g[:, :, y][solid] = pick[solid]; g[:, :, y][deep & solid] = ID["stone"]
        edge = (surf == y) & ~moat & (y > 0)
        green = edge & (N.wear[:, :, y] > .6 + h * .12); g[:, :, y][edge & (face < 0)] = np.where(green, ID["moss"], np.where(mixed < .72, shade(["mossy", "brick", "cobble"], v), np.where(mixed < 1.42, shade(["mud", "packed"], v), shade(["cut", "smooth"], v))))[edge & (face < 0)]
        for d in range(4):
            st = edge & (face == d); g[:, :, y][st] = np.where(mixed < .72, ID["brick" + "EWSN"[d]], np.where(mixed < 1.42, ID["mud" + "EWSN"[d]], ID["sand" + "EWSN"[d]]))[st]
        g[:, :, y][(surf >= 0) & (surf < y) & ~moat] = AIR; g[:, :, y][moat & (y > 0)] = AIR
    g[:, :, 0][moat] = ID["stone"]; g[:, :, 1][moat] = ID["water"]
    for a in range(-2, 3):                                                             # four bridges, flush with the quay
        for r in range(tr - 2, mr + 1):
            for x, z in ((a, r), (a, -r), (r, a), (-r, a)): g[x + X0, z + X0, 1] = ID["mossy" if (a + r) % 3 else "brick"]; g[x + X0, z + X0, 0] = ID["stone"]
    # niches in the walls where the stairs reach their lowest point: a lamp, a jar, a fall of leaves
    for k in range(2, C.TIERS + 1):
        base = C.walk[k] - 1 + 64; h = C.rise[k]
        if h < 10: continue
        for a in range(6, C.R[k] - 4):
            if C.ramp_s(a, k) or C.ramp_s(a + 1, k): continue
            for side in range(4):
                for sg in (0, 1):
                    kind = (a * 7 + k * 5 + side * 3 + sg) % 4; w = C.R[k] + 1
                    for b in range(a - 1, a + 3):
                        for y in range(base + 4, base + (8 if b in (a, a + 1) else 7)):
                            for r in (w, w + 1):
                                t = b if sg == 0 else -b - 1; x, z = ((r, t), (-r - 1, t), (t, r), (t, -r - 1))[side]
                                g[x + X0, z + X0, y] = AIR
                    t = a if sg == 0 else -a - 1; x, z = ((w, t), (-w - 1, t), (t, w), (t, -w - 1))[side]
                    g[x + X0, z + X0, base + 4] = ID[("lantern", "jar", "fazalea", "lantern")[kind]]
                    if kind == 2: g[x + X0, z + X0, base + 3] = ID["moss"]
    # gardens in the corners of every ledge, where no stair runs
    for k in range(2, C.TIERS + 1):
        base = C.walk[k] - 1 + 64
        for sx in (0, 1):
            for sz in (0, 1):
                r = C.R[k]; pt = lambda p, q: (p if sx else -p - 1, q if sz else -q - 1)
                for p in range(r - 2, r + 1):
                    for q in range(r - 2, r + 1):
                        x, z = pt(p, q); g[x + X0, z + X0, base] = ID["grass"]
                        if p == r or q == r: g[x + X0, z + X0, base + 1] = ID["leaf" if (p + q + k) % 3 else "fleaf"]
                if k % 2 == 0:
                    x, z = pt(r, r)
                    for y in range(base + 1, base + 6): g[x + X0, z + X0, y] = ID["palm"]
                    for p in range(-2, 1):
                        for q in range(-2, 1):
                            u, v = pt(r + p, r + q)
                            if p + q > -4: g[u + X0, v + X0, base + 5 + (p + q > -2)] = ID["oakleaf"]
    rim(g)

def rim(g):
    """The edge is no ruler line: the wall is broken, soil hangs in, and above it the land is cut back in an uneven slope."""
    for i in range(NX):
        for j in range(NZ):
            r = RING[i, j]; n = N.mid[i, j, G0]; w = N.wear[i, j, G0]
            if r > C.R[C.TIERS] + 2:                                # the old parapet
                g[i, j, max(0, G0 - 14):G0] = ID["packed"]; g[i, j, :G0 - 14] = ID["stone"]; g[i, j, G0 - 1] = ID["grass" if n > .45 else "coarse" if n > .25 else "cut"]; g[i, j, G0 - 4:G0 - 1] = ID["rooted" if n > .4 else "mud"]
                up = 0 if w > .6 else 1 if w > .42 else 2 if w > .3 else 3
                if r == 94 and up: g[i, j, G0 - 1] = ID["cut"]; g[i, j, G0:G0 + up] = ID["cut" if up < 3 else "sand"]
            elif r > C.R[C.TIERS]: g[i, j, G0 - 1] = ID["grass" if w > .62 else "coarse" if w > .52 else "smooth" if n > .5 else "cut"]
            cut = r - 91 - 2.4 * n                                  # how far up the ground may stay, further out
            low = G0 if r <= 93 else G0 + 3
            for y in range(low, AIR_TOP + 1):
                if g[i, j, y] == 0 and (y - G0) > (cut * 1.6 if r > 93 else -1) + (3 if r > 93 else 0): g[i, j, y] = AIR
    # leaves over the edge
    for i in range(NX):
        for j in range(NZ):
            if RING[i, j] == C.R[C.TIERS] and N.wear[i, j, G0 - 3] > .55 and abs(AX[i, j] - AZ[i, j]) > 12:
                for y in range(G0 - 1, G0 - 2 - int(6 * N.fine[i, j, 9]), -1):
                    if g[i, j, y] == AIR and g[i, j, y - 3] == AIR and g[i, j, y - 2] == AIR: g[i, j, y] = ID["leaf" if N.fine[i, j, y] > .3 else "fleaf"]

# ---------------- the outside of the tower ----------------
RAMPS = [["mud", "packed", "mud", "terra", "packed"], ["redtc", "bricks", "terra", "bricks", "orangetc"], ["sand", "cut", "smooth", "sand"], ["whitetc", "diorite", "calcite", "quartz"], ["soulsoil", "browntc", "dripst", "mud"], ["cyantc", "lapis", "lapis", "lapis", "warped"], ["blackst", "blackb", "deept", "blackc", "spawnless"]]
FRIEZE = [("orangetc", "cut", "yellow"), ("cut", "warped", "yellow"), ("warped", "bluec", "yellow"), ("lapis", "yellow", "warped"), ("redtc", "bone", "blackst"), ("cut", "lapis", "yellow"), ("wart", "bone", "blackst")]
CORE = ["mud", "packed", "mud", "packed", "browntc", "mud", "blackst"]
STAGE_Y = []; _y = M.FIRST
for _n, _r, _h, _k in M.STAGES: STAGE_Y.append((_y, _y + _n * M.FLOOR_H)); _y += _n * M.FLOOR_H

def outside(g):
    for s, (count, r, half, kind) in enumerate(M.STAGES):
        y0, y1 = STAGE_Y[s]; H = y1 - y0; bay = np.abs((AT - 9) % 12 - 6); inbay = (AT >= 9) & (AT <= r - 4); mid = H // 2
        for y in range(y0, y1):
            f = y - y0; dep = np.zeros((NX, NZ), int); at = AT
            dep[inbay & (bay <= 4) & (f >= 5) & (f <= H - 9)] = 1
            for low, high in ((7, mid - 4), (mid + 1, H - 11)):                       # two rows of tall arched niches
                crown = high - np.array([0, 0, 1, 3, 99, 99, 99])[bay]
                if low <= f <= high: dep[inbay & (bay <= 3) & (f <= crown)] = 2
            axis = at <= 7; dep[axis] = -1                                            # the great bay in the middle of every side stands forward ...
            tall = H - 13 - np.array([0, 0, 0, 1, 2, 99, 99, 99])[np.minimum(at, 7)]
            dep[(at <= 4) & (f >= 13) & (f <= tall)] = 1; dep[(at <= 3) & (f >= 14) & (f <= tall - 2)] = 2 if r - half >= 4 else 1     # ... with a giant niche in it
            if f < 4: dep[~axis] = -1 if s else 0
            face = np.full((NX, NZ), r) + (1 if f == H - 3 else 2 if f >= H - 2 else 0); dep[:] = np.where(f >= H - 3, 0, dep)
            body = SQ <= face - dep
            if s >= 4:                                                                # wrong above: pieces of the skin have fallen, corners first
                loss = (N.wear[:, :, y] - (.74 - .09 * (s - 4))) * 11 + np.maximum(0, AT - (r - 5)) * .35; body &= SQ <= face - dep - np.clip(loss, 0, min(3, r - half - 2)).astype(int)
            v = tone(y, .14 * (f / H - .5) - .10 * (f < 5) - .12 * (dep >= 1) - (.12 if f % 10 == 8 else 0)); skin = shade(RAMPS[s], v)
            if s == 5: skin = np.where(N.mid[:, :, y] * .6 + N.wear[:, :, y] * .4 > .63, shade(["browntc", "mud", "packed"], v), skin)     # the blue glaze has come off in sheets
            a, b, c = FRIEZE[s]
            if H - 8 <= f <= H - 5: skin = np.where((f == H - 8) | (f == H - 5), ID[a], np.where((AT + f) % 4 == 0, ID[c], np.where(AT % 4 == 2, ID[a], ID[b])))
            if s < 3: skin = np.where((f < 6) & (N.wear[:, :, y] > .52), ID["moss"], skin)
            g[:, :, y][body] = skin[body]; g[:, :, y][body & (SQ < face - dep - 1)] = ID[CORE[s]]
        lamp = "lantern" if s < 4 else "soul"
        for t in [k for k in range(15, r - 3, 12)]:                                    # lamps in the niches
            for low in (7, mid + 1):
                for x, z in around(r - 1, t):
                    if N.fine[x + X0, z + X0, low] < (.8 if s < 4 else .4) and g[x + X0, z + X0, y0 + low - 1] not in (0, AIR): g[x + X0, z + X0, y0 + low] = ID[lamp]
def around(r, t): return [(sx * r, st * t) for sx in (1, -1) for st in (1, -1)] + [(st * t, sx * r) for sx in (1, -1) for st in (1, -1)]

def gardens(g):
    """On every ledge between two stages: a path, a bed of plants, and greenery hanging over the edge. Green and flowering low, withered high."""
    for s in range(6):
        r, inner = M.STAGES[s][1] + 2, M.STAGES[s + 1][1]; y = STAGE_Y[s][1]
        ring = (SQ <= r) & (SQ > inner); path = ring & (SQ <= inner + 2); bed = ring & ~path & (SQ < r); lip = ring & (SQ == r); v = tone(y)
        g[:, :, y][ring] = shade(RAMPS[s], v)[ring]; g[:, :, y][path] = shade(["mud", "packed"] if s < 4 else ["deept", "blackb"], v)[path]
        g[:, :, y][bed] = np.where(v > .5, ID["grass"], ID["moss"])[bed] if s < 3 else np.where(v > .5, ID["podzol"], ID["coarse"])[bed] if s < 5 else ID["soulsoil"]
        whole = lip & (N.wear[:, :, y] < (.95 if s < 4 else .5)); g[:, :, y + 1][whole] = shade(RAMPS[s], v)[whole]
        n = N.fine[:, :, y + 1]; w = N.mid[:, :, y]
        if s < 4:
            for lo, hi, k in ((0, .13, "azalea"), (.13, .24, "fazalea"), (.24, .5, "leaf"), (.5, .58, "fleaf"), (.58, .7, "fern"), (.7, .8, "shortgrass"), (.8, .86, "poppy")):
                m = bed & (n >= lo) & (n < hi); g[:, :, y + 1][m] = ID[k if s < 3 or n is None or k in ("leaf", "azalea") else "dead"]
        else: g[:, :, y + 1][bed & (n < .25)] = ID["dead"]
        for t in [0, 9, 21, 33]:                                                       # palms, and higher up only their trunks
            if t > inner - 2: continue
            for x, z in set(around(r - 1, t)):
                h = 4 + int(3 * N.fine[x + X0, z + X0, y]); 
                if s >= 4 and h > 5: continue
                for q in range(y + 1, y + 1 + h): g[x + X0, z + X0, q] = ID["palm" if s < 4 else "burnt"]
                g[x + X0, z + X0, y] = ID["grass" if s < 4 else "soulsoil"]
                if s < 4:
                    for a in range(-2, 3):
                        for b in range(-2, 3):
                            d = abs(a) + abs(b); u, w2 = x + a + X0, z + b + X0
                            if d <= 2 and max(abs(x + a), abs(z + b)) > inner and g[u, w2, y + h + 1 - (d == 2)] in (0, AIR): g[u, w2, y + h + 1 - (d == 2)] = ID["jungleleaf"]
        out = (SQ == r + 1) & (AT <= r)                                                # the hanging part, one block out from the cornice
        for i, j in zip(*np.nonzero(out)):
            m, q = N.mid[i, j, y], N.fine[i, j, y]
            if s < 4 and m * .7 + q * .3 > .46:
                for k in range(int(3 + 15 * m * (.4 + .6 * q))): g[i, j, y + 1 - k] = ID["leaf" if N.fine[i, j, y - k] < .5 else "oakleaf" if N.fine[i, j, y - k] < .88 else "fleaf"]
            elif s >= 4 and q > .93:
                for k in range(int(4 + 9 * m)): g[i, j, y - k] = ID["chain"]
            elif s >= 3 and q > .8:
                g[i, j, y + 1] = ID["palemoss"]
                for k in range(int(3 + 6 * m)): g[i, j, y - k] = ID["palehang"]

def falls(g):
    """Water down the niches 27 blocks from the middle of each side, stage by stage, into a basin on the ledge below."""
    for s in range(3):
        r = M.STAGES[s][1]; y0, y1 = STAGE_Y[s]; top = y0 + (y1 - y0) // 2 - 6
        for x, z in around(r - 1, 27):
            i, j = x + X0, z + X0; ox, oz = (int(np.sign(x)), 0) if abs(x) > abs(z) else (0, int(np.sign(z)))
            g[i, j, top] = ID["water"]
            for q in range(y0 + 1, top): g[i, j, q] = ID["fall"]
            g[i, j, y0] = ID["water"]; g[i, j, y0 - 1] = ID[CORE[s]]
            for k in (-1, 1): g[i + k * oz, j + k * ox, y0 + 1:y0 + 7] = ID[RAMPS[s][1]]; g[i + k * oz, j + k * ox, top] = ID[RAMPS[s][1]]
            g[i + ox, j + oz, top] = ID["cut"]; g[i, j, top + 1] = ID["cut"]
            for k in (1, 2):
                if s == 0 and k == 2: continue
                g[i + k * ox, j + k * oz, y0 + 1:y0 + 7] = AIR
                if s: g[i + k * ox, j + k * oz, y0] = ID["water"]; g[i + k * ox, j + k * oz, y0 - 1] = ID[CORE[s]]

# ---------------- inside ----------------
LOOK = {  # floor ramp, walls ramp, ceiling, stair, lamp hanging, share of cells lit, column
    "cistern": (["mossyc", "mud", "packed"], ["mud", "packed", "mud", "terra"], "packed", "mud", "lanternh", .75, "cut"), "granary": (["terra", "bricks"], ["redtc", "bricks", "terra"], "mud", "mud", "lanternh", .65, "terra"),
    "labyrinth": (["sand", "smooth"], ["sand", "cut", "smooth"], "cut", "sand", "lanternh", .45, "chisel"), "crypt": (["diorite", "tuff"], ["whitetc", "calcite", "diorite"], "tuff", "brick", "lanternh", .3, "bone"),
    "chamber": (["soulsoil", "coarse"], ["browntc", "dripst", "mud"], "browntc", "mud", "soulh", .3, "basalt"), "vault": (["deept", "cyantc"], ["bluetc", "bluec", "lapis", "bluec"], "deept", "deep", "soulh", .28, "chisel"),
    "shrine": (["blackst", "blackc"], ["blackst", "blackb", "blackc"], "blackst", "black", "soulh", .22, "bone")}
BAND = {"cistern": ("terra", "cut"), "granary": ("cut", "orangetc"), "labyrinth": ("chisel", "smooth"), "crypt": ("tuff", "bone"), "chamber": ("redtc", "bone"), "vault": ("cut", "yellow"), "shrine": ("wart", "bone")}      # a course of two blocks round every room, over the doors
SPIRAL = [(-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (2, -1), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (-1, 2), (-2, 2), (-2, 1), (-2, 0), (-2, -1)]      # its open side is -x
TURN = [lambda u, v: (-u, -v), lambda u, v: (u, v), lambda u, v: (-v, -u), lambda u, v: (v, u)]      # so that the open side looks to +x, -x, +z, -z
def mid_of(c): return 6 * c[0] + 3, 6 * c[1] + 3
def span(h): return 6 * h[0] + 1, 6 * h[1] + 1, 6 * h[2] - 1, 6 * h[3] - 1             # x, z, width, depth of a hall's open floor

FLOORS = []                                 # for scripts/babel_rooms.js: [n, floor Y, letter, rooms, chests, secret chests]
def inside(g, floors, rng):
    A = lambda x0, z0, w, d, y0, y1, v: g.__setitem__((slice(x0 + X0, x0 + w + X0), slice(z0 + X0, z0 + d + X0), slice(y0, y1 + 1)), v)
    FLOORS.clear()
    for f in floors:                                                                  # the solid block of the floor, then its open cells
        L, h = f.Lf, f.half; ground, walls, *_ = LOOK[f.kind]; box = SQ <= h
        for y in range(L, L + 10): g[:, :, y][box] = shade(ground if y == L else walls, tone(y, -.35 if y == L + 1 else 0))[box]
        g[:, :, L + 6][box] = np.where((XX + ZZ) % 3 == 0, ID[BAND[f.kind][1]], ID[BAND[f.kind][0]])[box]
    for f in floors:
        L = f.Lf; ground, walls, ceil, st, lamp, lit, column = LOOK[f.kind]; vault = ID[ceil]; special = {f.up[0]} | ({f.start[0]} if f.start else set())
        for c in f.live | {c for h in f.guards for c in M.rect(h)}:
            if f.hall_of(c): continue
            x, z = 6 * c[0] + 1, 6 * c[1] + 1; A(x, z, 5, 5, L + 1, L + 9, AIR)
            if c in special: continue
            for a, b, w, d in ((0, 0, 5, 1), (0, 4, 5, 1), (0, 0, 1, 5), (4, 0, 1, 5)): A(x + a, z + b, w, d, L + 9, L + 9, vault)      # a low vault: ribs along the walls, corners lower
            for a, b in ((0, 0), (0, 4), (4, 0), (4, 4)): A(x + a, z + b, 1, 1, L + 7, L + 9, vault)
        for h in f.halls:
            x, z, w, d = span(h); A(x, z, w, d, L + 1, L + 9, AIR); low = h in f.tall_down; high = h in f.tall_up
            if not low and not high:                                                  # columns with capitals, beams from one to the next
                for a in range(1, h[2]): A(x + 6 * a - 1, z, 1, d, L + 9, L + 9, vault)
                for b in range(1, h[3]): A(x, z + 6 * b - 1, w, 1, L + 9, L + 9, vault)
                for a in range(1, h[2]):
                    for b in range(1, h[3]):
                        p, q = x + 6 * a - 1, z + 6 * b - 1; A(p - 1, q, 3, 1, L + 8, L + 8, ID[BAND[f.kind][0]]); A(p, q - 1, 1, 3, L + 8, L + 8, ID[BAND[f.kind][0]]); A(p, q, 1, 1, L + 1, L + 9, ID[column])
            if not high:
                for a, b, ww, dd in ((0, 0, w, 1), (0, d - 1, w, 1), (0, 0, 1, d), (w - 1, 0, 1, d)): A(x + a, z + b, ww, dd, L + 9, L + 9, vault)
            if low:                                                                   # you look down into the hall below
                A(x + 2, z + 2, w - 4, d - 4, L, L, AIR); rail = ID["mudwall" if f.stage < 2 else "sandwall" if f.stage < 4 else "blackwall"]
                for a in range(1, w - 1):
                    for b in (1, d - 2): A(x + a, z + b, 1, 1, L + 1, L + 1, rail)
                for b in range(1, d - 1):
                    for a in (1, w - 2): A(x + a, z + b, 1, 1, L + 1, L + 1, rail)
        for key, wide in f.doors.items():
            a, b = sorted(key); x, z = mid_of(a); along = a[1] == b[1]; k = wide // 2; top = 5 if wide == 3 else 3
            for t in range(-k, k + 1):
                hi = top - (abs(t) == 1)
                A(x + 3, z + t, 1, 1, L + 1, L + hi, AIR) if along else A(x + t, z + 3, 1, 1, L + 1, L + hi, AIR)
    for f in floors:                                                                  # the way up, open to the next floor
        L = f.Lf; (c, d) = f.up; x, z = mid_of(c); st = LOOK[f.kind][3]; pts = [tuple(np.add((x, z), TURN[d](*p))) for p in SPIRAL]
        A(x - 1, z - 1, 3, 3, L + 1, L + 9, ID[LOOK[f.kind][6]] if f.kind != "vault" else ID["lapis"]); A(x - 1, z - 1, 3, 3, L + 10, L + 10, ID[LOOK[f.kind][0][0]])
        for i in range(10):
            (px, pz), (qx, qz) = pts[i], pts[i + 1]; way = "EWSN"[M.DIRS.index((qx - px, qz - pz))]
            A(px, pz, 1, 1, L + 1, L + i, ID[LOOK[f.kind][1][0]]) if i else None
            A(px, pz, 1, 1, L + 1 + i, L + 1 + i, ID[st + way]); A(px, pz, 1, 1, L + 2 + i, L + 5 + i, AIR)
        for i in (2, 6):
            for q in (5, 6): pass
        ex, ez = pts[14]; g[x + X0 + int(np.sign(ex - x)), z + X0 + int(np.sign(ez - z)), L + 6] = ID["frog"]      # a light in the pillar, towards the door
        if f.n + 1 == len(floors): pass
    for f in floors:                                                                  # ladders to the walled-up cells
        for c, d, low in f.shafts:
            if not low: continue
            x, z = mid_of(c); lx, lz = x + 2 * M.DIRS[d][0], z + 2 * M.DIRS[d][1]; back = "EWSN"[[1, 0, 3, 2][d]]
            A(lx, lz, 1, 1, f.Lf + 1, f.Lf + 9, ID["ladder" + back]); A(lx, lz, 1, 1, f.Lf + 10, f.Lf + 10, ID["trap"]); A(lx, lz, 1, 1, f.Lf + 11, f.Lf + 13, AIR)
            for a in range(1, 8): 
                if g[lx + M.DIRS[d][0] + X0, lz + M.DIRS[d][1] + X0, f.Lf + a] == AIR: A(lx + M.DIRS[d][0], lz + M.DIRS[d][1], 1, 1, f.Lf + a, f.Lf + a, ID[LOOK[f.kind][1][0]])
    for f in floors: openings(g, f, A); furnish(g, f, A, rng)

def openings(g, f, A):
    """Slits that let the sun in, the four gates, and one door to each hanging garden."""
    L, r, k = f.Lf, M.STAGES[f.stage][1], f.half // 6
    for c in f.live:
        if f.node[c] != c or c in (f.up[0], (f.start or [None])[0]) or c in f.secret: continue
        for d in range(4):
            if f.inside(M.step(c, d)): continue
            x, z = mid_of(c); t = z if d < 2 else x; dx, dz = M.DIRS[d]
            if abs(t) not in (15, 27, 39) or abs(t) > r - 4: continue
            garden = f.garden == (c, d)
            for q in range(3, r + 2 - abs(x if d < 2 else z) + (2 if garden else 0)):
                px, pz = x + dx * q, z + dz * q
                if garden:
                    for w in (-1, 0, 1): A(px + w * abs(dz), pz + w * abs(dx), 1, 1, L + 1, L + (4 if w == 0 else 3), AIR)
                    for w in (-1, 0, 1):
                        if g[px + w * abs(dz) + X0, pz + w * abs(dx) + X0, L] in (0, AIR): A(px + w * abs(dz), pz + w * abs(dx), 1, 1, L, L, ID["mud"])
                elif (c[0] * 5 + c[1] * 3 + f.n) % 3: A(px, pz, 1, 1, L + 4, L + 6, AIR)
            if not garden and (c[0] * 5 + c[1] * 3 + f.n) % 3: A(x + 3 * dx, z + 3 * dz, 1, 1, L + 4, L + 6, ID["bars"])
    if f.n == 0:
        for d in range(4):
            dx, dz = M.DIRS[d]
            for q in range(f.half - 1, r + 3):
                for t in range(-3, 4):
                    A(dx * q + t * abs(dz), dz * q + t * abs(dx), 1, 1, L + 1, L + 9 - max(0, abs(t) - 1), AIR)
            q = r + 1
            for t in range(-5, 6):                                                    # the Ishtar gate frame
                for y in range(L + 1, L + 12):
                    if abs(t) <= 3 and y <= L + 9 - max(0, abs(t) - 1): continue
                    A(dx * q + t * abs(dz), dz * q + t * abs(dx), 1, 1, y, y, ID["gold" if (y - L) % 4 == 0 and abs(t) == 5 or y == L + 11 and t % 2 == 0 else "bluec" if (y + t) % 5 else "lapis"])

def furnish(g, f, A, rng):
    L = f.Lf; ground, walls, ceil, st, lamp, lit, column = LOOK[f.kind]; special = {f.up[0]} | ({f.start[0]} if f.start else set()); shaft = {c for c, *_ in f.shafts}
    rooms, chests, hidden = [], [], []; put = lambda x, z, y, k: g.__setitem__((x + X0, z + X0, y), ID[k])
    clear = lambda x, z: g[x + X0, z + X0, L + 1] == AIR and g[x + X0, z + X0, L] not in (0, AIR)
    way = set(f.way)
    for h in f.halls:
        x, z, w, d = span(h); low = h in f.tall_down; rooms.append([x, z, w, d, "hall"]); cxm, czm = x + w // 2, z + d // 2
        if low: continue
        for a in range(2, w - 1, 6):
            for b in range(2, d - 1, 6):
                if h not in f.tall_up: put(x + a, z + b, L + 9, "chain"); put(x + a, z + b, L + 8, lamp)
        for a, b in ((0, 0), (w - 1, 0), (0, d - 1), (w - 1, d - 1)): A(x + a, z + b, 1, 1, L + 1, L + 8, ID[column])
        if min(w, d) < 11: 
            if h in f.guards: chests.append([cxm, czm]); put(cxm, czm, L, "gold")
            continue
        pool = (x + 3, z + 3, w - 6, d - 6) if h in f.tall_up else None
        if f.kind == "cistern" and h in f.tall_up:                                    # an indoor pool under the tall hall, plants round it
            A(pool[0], pool[1], pool[2], pool[3], L, L, ID["water"]); A(pool[0], pool[1], pool[2], pool[3], L - 1, L - 1, ID["mud"]) if f.n == 0 or g[pool[0] + X0, pool[1] + X0, L - 1] != AIR else None
        elif f.kind == "cistern" and f.n not in (0,) and not any(M.rect(h) and set(M.rect(h)) & set(M.rect(o)) for o in PLAN[f.n - 1].halls):      # a tank between the columns
            p, q = x + 1 + 6 * ((h[2] - 1) // 2), z + 1 + 6 * ((h[3] - 1) // 2); A(p, q, 3, 3, L, L, ID["water"]); A(p, q, 3, 3, L - 1, L - 1, ID["mud"])
            for a, b in ((-1, -1), (3, -1), (-1, 3), (3, 3)):
                if clear(p + a, q + b): put(p + a, q + b, L + 1, rng.choice(["azalea", "fazalea", "jar"])); put(p + a, q + b, L, "moss")
        elif f.kind == "granary":
            for a in range(1, w - 1, 2):
                if clear(x + a, z) and rng.random() < .6: put(x + a, z, L + 1, rng.choice(["barrel", "hay", "jar"]))
        elif f.kind in ("crypt", "chamber"):
            for a in (3, w - 4):
                for b in range(2, d - 2, 3):
                    if clear(x + a, z + b): A(x + a, z + b, 1, 2, L + 1, L + 1, ID["bone" if f.kind == "crypt" else "dripst"])
        elif f.kind == "shrine":
            for a in (-3, 3):
                for b in (-3, 3):
                    if clear(cxm + a, czm + b): put(cxm + a, czm + b, L, "magma"); put(cxm + a, czm + b, L + 1, "air")
        if h not in f.tall_up and len(chests) < 4 and rng.random() < .5:
            q = (x + 1, z + d // 2 + 1)
            if clear(*q): chests.append(list(q))
    for c in sorted(f.live - special):
        if f.node[c] != c: continue
        x, z = mid_of(c); dead = f.degree(c) == 1 and c not in f.secret
        if c in f.secret:
            put(x, z, L, "gold"); hidden.append([x, z]); put(x, z, L + 9, "chain"); put(x, z, L + 8, lamp); continue
        if rng.random() < lit and c not in shaft: put(x, z, L + 9, "chain"); put(x, z, L + 8, lamp)
        if dead and c not in shaft and c != (f.garden or [None])[0]:
            if rng.random() < .5: rooms.append([x - 2, z - 2, 5, 5, "crypt" if f.kind in ("crypt", "chamber") else "maze"])
            if rng.random() < .3: chests.append([x, z])
        elif c not in shaft and rng.random() < .12: rooms.append([x - 2, z - 2, 5, 5, "maze"])
        spots = [(x + a, z + b) for a in (-2, 2) for b in (-2, 2)]
        for q in spots:                                                               # corners only: the way through stays open
            if not clear(*q) or rng.random() > .22 or c in shaft: continue
            put(*q, L + 1, {"cistern": rng.choice(["jar", "azalea", "fazalea"]), "granary": rng.choice(["jar", "barrel", "hay", "shelf"]), "labyrinth": rng.choice(["jar", "sand", "chisel"]), "crypt": rng.choice(["bone", "web", "jar"]), "chamber": rng.choice(["bone", "dripst", "web"]), "vault": rng.choice(["jar", "lapis", "barrel"]), "shrine": rng.choice(["bone", "wart", "web"])}[f.kind])
            if f.kind == "cistern": put(*q, L, "moss")
        if f.kind == "crypt" and rng.random() < .5:                                    # graves in the walls
            for d in range(4):
                dx, dz = M.DIRS[d]
                if frozenset((c, M.step(c, d))) in f.doors or not f.inside(M.step(c, d)) or c in shaft or M.step(c, d) in shaft | special: continue
                A(x + 3 * dx - abs(dz), z + 3 * dz - abs(dx), 1 + 2 * abs(dz), 1 + 2 * abs(dx), L + 2, L + 2, ID["bone"]); break
        if f.kind == "shrine" and rng.random() < .5:
            for a in range(-2, 3): g[x + a + X0, z + rng.randint(-2, 2) + X0, L] = ID["wart"]
    if f.garden:                                                                      # the garden's own treasure, on the far side of the tower
        c, d = f.garden; r = M.STAGES[f.stage][1]; x, z = mid_of(c); q = (-int(np.sign(x)) * (r + 1), 3) if d < 2 else (3, -int(np.sign(z)) * (r + 1)); hidden.append(list(q)); put(*q, L + 1, "air"); put(*q, L + 2, "air")
    FLOORS.append([f.n + 1, L - 64, "ABCDEFG"[f.stage], rooms, chests, hidden])

# ---------------- the summit ----------------
def arena(g, rng):
    """A dead cedar grove round an open court (his pick): burnt trunks at the edge, a post in the middle for Humbaba, four cold fires for the four offerings."""
    L = ARENA; r0 = M.STAGES[-1][1]
    for k, y in enumerate(range(L - 7, L + 1)):                                        # the top flares out on corbels
        m = SQ <= r0 + np.minimum(4, (k + 1) // 2 + (AT % 4 < 2)); fresh = m & (SQ >= r0 - 2) & np.isin(g[:, :, y], [0, AIR]); g[:, :, y][fresh] = shade(RAMPS[6], tone(y))[fresh]
    R = r0 + 4; v = tone(L); top = SQ <= R - 1
    floor = np.where(v < .40, ID["soulsoil"], np.where(v < .47, ID["palemoss"], np.where((v > .7), ID["palemoss"], shade(["blackst", "blackc", "blackb", "deept"], tone(L + 5))))); g[:, :, L][top] = floor[top]
    for y in range(L + 1, NY): g[:, :, y][SQ <= R] = AIR
    edge = (SQ == R) | (SQ == R - 1) & (N.wear[:, :, L] < .3); g[:, :, L][SQ == R] = ID["blackb"]
    for up in range(1, 5): m = edge & (N.mid[:, :, L] > .22 + up * .13); g[:, :, L + up][m] = shade(RAMPS[6], tone(L + up))[m]
    for n, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):                # four horned towers, one of them broken
        px, pz, high = sx * (R - 3), sz * (R - 3), 24 if n != 2 else 9
        for q in range(high):
            w = 3 if q < 8 else 2 if q < 17 else 1; m = (np.abs(XX - px) <= w) & (np.abs(ZZ - pz) <= w) & ((q < high - 3) | (N.fine[:, :, L + q] > .4)); col = shade(["bluec", "lapis", "bluec"], tone(L + 1 + q)); col = np.where(N.wear[:, :, L + q] > .55, ID["blackb"], col)
            g[:, :, L + 1 + q][m] = ID["gold"] if q in (7, 16) else col[m]
        if high > 20:
            for q in range(4): g[px + sx * (q // 2) + X0, pz + X0, L + 25 + q] = ID["bone"]; g[px + X0, pz + sz * (q // 2) + X0, L + 25 + q] = ID["bone"]
    spots, tries = [], 0
    while len(spots) < 15 and tries < 4000:                                           # the cedars: tall, bare, burnt
        tries += 1; a = rng.uniform(0, 6.283); d = rng.uniform(17, 24); x, z = int(round(np.cos(a) * d)), int(round(np.sin(a) * d))
        if any((x - p) ** 2 + (z - q) ** 2 < 25 for p, q in spots) or max(abs(x), abs(z)) > R - 3 or (abs(x) > R - 9 and abs(z) > R - 9): continue
        spots.append((x, z)); high = rng.randint(8, 19); wood = "burnt" if rng.random() < .7 else "log"; lx, lz = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)])
        if len(spots) % 5 == 0:                                                       # one in five has fallen
            for q in range(min(high, 11)):
                p, w = x + int(np.sign(-x)) * 0 + q * (1 if z > 0 else -1), z
                if max(abs(p), abs(w)) < R - 1 and p * p + w * w > 200: g[p + X0, w + X0, L + 1] = ID[wood]
            continue
        for q in range(high):
            ox, oz = (lx, lz) if q > high * .55 else (0, 0); g[x + ox + X0, z + oz + X0, L + 1 + q] = ID["coal" if q < 2 else wood]
            if q == 0:
                for p, w in M.DIRS:
                    if rng.random() < .7: g[x + p + X0, z + w + X0, L + 1] = ID[wood]
            if q > 4 and rng.random() < .55:
                p, w = rng.choice(M.DIRS)
                for e in range(1, rng.randint(2, 4)):
                    if g[x + ox + p * e + X0, z + oz + w * e + X0, L + 1 + q] == AIR and max(abs(x + ox + p * e), abs(z + oz + w * e)) <= R: g[x + ox + p * e + X0, z + oz + w * e + X0, L + 1 + q] = ID[wood]
                    if e == 2 and rng.random() < .4 and g[x + ox + p * e + X0, z + oz + w * e + X0, L + q] == AIR: g[x + ox + p * e + X0, z + oz + w * e + X0, L + q] = ID["palehang"]
    for a in range(-4, 5):
        for b in range(-4, 5):
            if a * a + b * b <= 18: g[a + X0, b + X0, L] = ID["blackb" if (a + b) % 2 else "wart" if a * a + b * b < 5 else "blackc"]
    for q in range(1, 10): g[X0, X0, L + q] = ID["log"]                                 # the post
    for a, b in ((5, 0), (-5, 0), (0, 5), (0, -5)): g[a + X0, b + X0, L] = ID["blackb"]; g[a + X0, b + X0, L + 1] = ID["fire0"]
    for a in range(-2, 2):
        for b in range(-2, 2): g[a + X0, b + X0, MARK] = ID["gold"]

def connect(g):
    solid = np.ones(256, bool); solid[[0, AIR, ID["water"], ID["fall"], ID["jar"], ID["azalea"], ID["fazalea"], *THIN]] = False
    for k, keys in JOIN.items():
        family = solid.copy(); family[[ID[q] for q in KEYS if "wall" in q or q.startswith("bars")]] = False; family[[ID[k]] + [ID[q] for q in keys]] = True
        for x, z, y in zip(*np.nonzero(g == ID[k])):
            g[x, z, y] = ID[keys[sum(int(family[g[x + dx, z + dz, y]]) << i for i, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))))]]

# ---------------- all of it ----------------
PLAN = []
def north_works(g):
    """The pavilion on the north rim and the water that steps down the pit from it (2.2.8), in the new stones."""
    top = G0 - 1; old = lambda x, z: (x + X0, z + X0)
    for x in range(-9, 9):
        for z in range(-96, -83):
            i, j = old(x, z); g[i, j, 0:G0 - 3] = ID["stone"]; g[i, j, G0 - 3:top] = ID["cut"]; g[i, j, top] = ID["smooth" if N.mid[i, j, top] > .4 else "cut"]; g[i, j, G0:G0 + 14] = AIR
            if z == -84:
                for y in range(C.walk[10] - 1 + 64, top): g[i, j, y] = shade(PIT_MID, tone(y))[i, j]
                g[i, j, top - 1] = ID["bluec"]
    for x in range(-4, 4):
        for z in range(-91, -83): g[old(x, z) + (top,)] = ID["water"] if -3 <= x < 3 and z > -91 else ID["gold" if (x + z) % 4 == 0 else "cut"]
    for x in range(-3, 3): g[old(x, -84) + (top,)] = ID["water" if x in (-1, 0) else "cut"]
    for k in range(1, 11):
        r_in = C.R[k - 1] + 1 if k > 1 else C.P["B"] // 2 + C.MOAT
        for r in range(r_in, C.R[k] + 1):
            for x in (-1, 0): g[old(x, -r - 1) + (1 if k == 1 else C.walk[k] - 1 + 64,)] = ID["water"]
    for x in (-9, -5, 4, 8):
        for z in (-95, -90, -85):
            i, j = old(x, z); g[i, j, G0:G0 + 7] = ID["pillar"]; g[i, j, G0 + 6] = ID["gold"]
    for x in range(-9, 9):
        for z in range(-96, -84):
            i, j = old(x, z); rimmed = x in (-9, 8) or z in (-96, -85)
            if (x + 4) ** 2 / 20 + (z + 90) ** 2 / 9 > 1 and N.wear[i, j, G0] < .8: g[i, j, G0 + 7] = ID["bluec" if rimmed else "sand"]        # the roof has a hole over the pool
            if rimmed and N.wear[i, j, G0] < .6: g[i, j, G0 + 8] = ID["cut"]
    for x in (-7, 6): g[old(x, -88) + (G0 + 6,)] = ID["lanternh"]
    for x in (-7, 6):
        for z in (-94, -87): g[old(x, z) + (G0,)] = ID["fazalea"]; g[old(x, z) + (top,)] = ID["moss"]

def master():
    fields(); g = np.zeros((NX, NZ, NY), np.uint8); rng = random.Random(77); pit(g); north_works(g)
    core = SQ <= 48; g[:, :, 2:][core] = AIR; g[:, :, 1][SQ <= M.STAGES[0][1]] = ID["mud"]
    outside(g); PLAN[:] = M.plans(); inside(g, PLAN, rng); gardens(g); falls(g)
    f = [p for p in PLAN if p.garden]
    A = lambda x0, z0, w, d, y0, y1, v: g.__setitem__((slice(x0 + X0, x0 + w + X0), slice(z0 + X0, z0 + d + X0), slice(y0, y1 + 1)), v)
    for p in f:                                                                       # the garden door again, through the plants
        c, d = p.garden; r = M.STAGES[p.stage][1]; x, z = mid_of(c); dx, dz = M.DIRS[d]
        for q in range(3, r + 3 - abs(x if d < 2 else z)):
            for w in (-1, 0, 1): A(x + dx * q + w * abs(dz), z + dz * q + w * abs(dx), 1, 1, p.Lf + 1, p.Lf + 3, AIR)
    arena(g, rng)
    last = PLAN[-1]; (c, d) = last.up; x, z = mid_of(c); pts = [tuple(np.add((x, z), TURN[d](*p))) for p in SPIRAL]       # the last stair comes out among the trees
    for i in range(10): A(pts[i][0], pts[i][1], 1, 1, last.Lf + 2 + i, last.Lf + 5 + i, AIR)
    for i in range(9, 16): A(pts[i][0], pts[i][1], 1, 1, ARENA + 1, ARENA + 3, AIR)
    for i in range(10, 16): A(pts[i][0], pts[i][1], 1, 1, ARENA, ARENA, ID["blackb"])
    A(x - 1, z - 1, 3, 3, ARENA + 1, ARENA + 3, AIR); A(x - 1, z - 1, 3, 3, ARENA, ARENA, ID["blackc"])
    dx, dz = M.DIRS[d]
    for q in range(3, 5): A(x + dx * q - abs(dz), z + dz * q - abs(dx), 1 + 2 * abs(dz), 1 + 2 * abs(dx), ARENA + 1, ARENA + 3, AIR)
    connect(g)
    return g

# ---------------- proofs, on the finished blocks ----------------
START = (0, C.R[C.TIERS] + 1, G0)
def walk(g, shut=None):
    """Where a player gets from the rim: one step up or down at a time, two blocks high, ladders. `shut`: a cell list made solid first."""
    if shut: g = g.copy(); [g.__setitem__((x + X0, z + X0, y), ID["stone"]) for x, z, y in shut]
    passable = np.zeros(256, bool); passable[[0, AIR, *THIN]] = True; wet = np.isin(np.arange(256), [ID["water"], ID["fall"]]); lad = np.zeros(256, bool); lad[[ID["ladder" + d] for d in "EWSN"] + [ID["trap"]]] = True
    P = passable[g]; Ld = lad[g]; tallw = np.isin(g, LOWWALL)
    stand = np.zeros(g.shape, bool); below = ~P & ~wet[g] & ~tallw; stand[:, :, 1:-1] = (below[:, :, :-2] | Ld[:, :, 1:-1] | Ld[:, :, :-2]) & P[:, :, 1:-1] & P[:, :, 2:]
    flat = stand.ravel(); seen = np.zeros(flat.size, bool); L = Ld.ravel(); sx, sz = NZ * NY, NY
    s = (START[0] + X0) * sx + (START[1] + X0) * sz + START[2]; assert flat[s], "the rim start is blocked"
    seen[s] = True; q = deque([s]); moves = [d + v for d in (sx, -sx, sz, -sz) for v in (-1, 0, 1)]; Pf = P.ravel()
    while q:
        p = q.popleft()
        for m in moves:
            n = p + m
            if 0 <= n < flat.size and flat[n] and not seen[n] and (m not in (sx + 1, 1 - sx, sz + 1, 1 - sz) or Pf[p + 2]): seen[n] = True; q.append(n)
        if L[p] or L[p - 1]:
            for n in (p + 1, p - 1):
                if flat[n] and not seen[n]: seen[n] = True; q.append(n)
    return seen.reshape(g.shape)

def check(g, thorough=True):
    seen = walk(g); at = lambda x, z, y: seen[x + X0, z + X0, y]; bad = []
    for f, (n, fy, _, rooms, chests, hidden) in zip(PLAN, FLOORS):
        L = fy + 64 + 1
        for x, z, w, d, k in rooms:
            if not seen[x + X0:x + w + X0, z + X0:z + d + X0, L].any(): bad.append((n, k, x, z))
        for x, z in chests + hidden:
            if not any(at(x + a, z + b, L) for a, b in M.DIRS): bad.append((n, "chest", x, z))
    top = seen[:, :, ARENA + 1].sum(); assert not bad, bad[:12]; assert top > 800, ("the summit is not reached", top)
    if thorough:                                                                      # no short cut: with one stair walled up, nothing above it can be reached, inside or outside
        for n in (0, 5, 6, 10, 15, 20, 25, 30, 33):
            f = PLAN[n]; x, z = mid_of(f.up[0]); s2 = walk(g, [(a, b, y) for a in range(x - 2, x + 3) for b in range(z - 2, z + 3) for y in range(f.Lf + 7, f.Lf + 9)])
            above = PLAN[n + 1].Lf + 2; assert not s2[:, :, above + 4:].any() or above + 4 <= G0 + 4 and not s2[X0 - 40:X0 + 40, X0 - 40:X0 + 40, above + 4:].any(), ("a way round the stair of floor", n + 1)
    return int(seen.sum()), int(top), sum(len(f[3]) for f in FLOORS), sum(len(f[4]) + len(f[5]) for f in FLOORS)

# ---------------- cut into pieces and write ----------------
def pieces(g): return {role: np.ascontiguousarray(g[c * 64:(c + 1) * 64, r * 64:(r + 1) * 64, :].transpose(0, 2, 1)) for role, (r, c) in G.ROLE_RC.items()}
def piece_bytes(arr):
    """arr [x, y, z] of palette ids (0 = leave the world as it is) -> .mcstructure bytes"""
    sx, sy, sz = arr.shape; n = arr.size; used = sorted(int(v) for v in np.unique(arr) if v); lut = np.full(256, -1, "<i4")
    for k, v in enumerate(used): lut[v] = k
    blocks = [BL[KEYS[v - 1]] for v in used]; head = struct.pack("<bi", G.INT, n)
    palette = G.lst(G.COMP, [G.comp({"name": G.string(b["name"]), "states": G.comp(b["states"]), "version": G.i32(G.BLOCK_VERSION)}) for b in blocks])
    l0, l1 = G.T(G.LIST, head + lut[arr].astype("<i4").tobytes()), G.T(G.LIST, head + np.full(n, -1, "<i4").tobytes())
    return G.nbt_file({"format_version": G.i32(1), "size": G.lst(G.INT, [G.i32(v) for v in (sx, sy, sz)]), "structure_world_origin": G.lst(G.INT, [G.i32(0)] * 3),
        "structure": G.comp({"block_indices": G.T(G.LIST, struct.pack("<bi", G.LIST, 2) + G._payload(l0) + G._payload(l1)), "entities": G.lst(G.COMP, []), "palette": G.comp({"default": G.comp({"block_palette": palette, "block_position_data": G.comp({})})})})})
def rooms_js():
    dump = lambda v: G.json.dumps(v, separators=(",", ":"))
    return ("// GENERATED by babel_tower.py. Do not edit by hand.\n// A floor: [n, floor Y, stage A to G, [[x, z, w, d, kind], ...], [[chest x, z], ...], [[hidden chest x, z], ...]]; x, z from the tower's middle block, feet at floor Y + 1.\n"
            f"export const MARK_Y = {MARK - 64}, ARENA_Y = {ARENA - 64};   // the hidden gold (cells -2 .. 1) the script finds the tower by; the summit's floor\nexport const FLOORS = [\n" + ",\n".join("  " + dump(f) for f in FLOORS) + "];\n")
def emit():
    g = master(); print("proofs (cells walked, on the summit, rooms, chests):", check(g))
    for role, arr in pieces(g).items(): G.write(f"structures/qol/babel_{role}.mcstructure", piece_bytes(arr))
    G.write("scripts/babel_rooms.js", rooms_js(), "w")

if __name__ == "__main__":
    g = master(); np.save(sys.argv[1], g) if len(sys.argv) > 1 else None; print("cells:", int((g > 1).sum()), "blocks,", len(KEYS), "kinds"); print("proofs (cells walked, on the summit, rooms, chests):", check(g, "--quick" not in sys.argv))
