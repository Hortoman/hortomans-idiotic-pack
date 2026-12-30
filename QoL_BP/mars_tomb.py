#!/usr/bin/env python3
"""The landing, the town and the temple of the black pharaoh on Mars (T40.8), one line from north to south. Python + numpy + node (the ground comes from the game's own marsgeo.js).
Cells are dx, dz from the landing pad and y as in the world. The axis is x 0: town and landing (z -20..30) | steps down the north wall (to z 46) | bridge | terrace with sphinxes and pyramids
(z 82..117) | front, z 118 | great hall | the two stairs down | room of the scales | gallery up | hall of the coffin, under the great pyramid on the mesa | the hole, down to the gate of the land below (HELL; mars_hell.py).
What is cut away is air, so the layers of the cliff run on over columns and statues. The parts drawn for the first temple keep their old numbers and go through at(): old (18, 40) is (0, 118) now.
babel_gen.py calls emit(): one small structure per chunk (scripts/mars.js places it when the ground of that chunk is there) and scripts/mars_tomb_data.js.
python3 mars_tomb.py [grid.npz]   builds it and runs the proofs. Pictures: python3 tools/tomb_view.py OUTDIR"""
import heapq, json, math, os, random, subprocess, sys, tempfile
from collections import deque
import numpy as np
import babel_gen as G
from babel_tower import smooth_noise

HERE = os.path.dirname(os.path.abspath(__file__))
XA, ZA, NX, NZ, NY = 80, 33, 160, 272, 192              # index = dx + 80, dz + 33 (both on chunk borders), y
CX, FRONT, FLOOR = 18, 40, 57                           # in the old numbers: the axis and the plane of the front. FLOOR: bridge, terrace and great hall
FZ = 118                                                # the plane of the front today
LOW, HIGH = 45, 84                                      # floors of the room of the scales and of the hall of the coffin
HELL = (0, 62, 210)                                     # before the gate: the land below begins behind it (T41, mars_hell.py)
CELL = (32, 58, 144)                                    # where the abducted wake up

names, states, RGB = ["", "air"], [None, {}], {"air": (0, 0, 0)}
def ident(t, **st):
    key = t + (json.dumps(st, sort_keys=True) if st else "")
    if key not in names: names.append(key); states.append(st)
    return names.index(key)
grid = ground = rock = heights = None
def load():
    """The natural ground as the game builds it, and the layers as they would run where the cliff has already fallen away."""
    global grid, ground, rock, heights
    sim = '''const G = await import("./scripts/marsgeo.js"), fs = await import("node:fs"), P = { x: Math.floor(G.LANDING.x), z: Math.floor(G.LANDING.z) }, NX=%d, NZ=%d, NY=%d, x0 = P.x - %d, z0 = P.z - %d, ids = ["air"], num = (t) => { let i = ids.indexOf(t); return i < 0 ? ids.push(t) - 1 : i; }, a = new Uint8Array(NX * NZ * NY), b = new Uint8Array(NX * NZ * NY), h = [];
for (let cx = x0 >> 4; cx < (x0 + NX) >> 4; cx++) for (let cz = z0 >> 4; cz < (z0 + NZ) >> 4; cz++) for (const [x1, y1, z1, x2, y2, z2, t] of G.chunkBoxes(cx, cz).boxes) { const n = num(t); for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) for (let y = y1; y <= Math.min(NY - 1, y2); y++) a[((x - x0) * NZ + z - z0) * NY + y] = n; }
for (let x = 0; x < NX; x++) for (let z = 0; z < NZ; z++) { const mx = x0 + x + 0.5 - G.X0, mz = z0 + z + 0.5 - G.Z0; h.push(G.heightIn(mx, mz)); for (let y = 1; y < NY; y++) b[(x * NZ + z) * NY + y] = num(G.strata("sand", mx, y, mz, 9)); }
fs.writeFileSync(process.env.TOMB_OUT, Buffer.concat([Buffer.from(a), Buffer.from(b)])); fs.writeFileSync(process.env.TOMB_OUT + ".json", JSON.stringify({ ids, h, P }));''' % (NX, NZ, NY, XA, ZA)
    out, probe = os.path.join(tempfile.mkdtemp(), "ground"), os.path.join(HERE, "tests", "zz_tomb.mjs"); open(probe, "w").write(sim)
    try: subprocess.run(["sh", "tests/run_tests.sh", "zz_tomb.mjs"], cwd=HERE, check=True, capture_output=True, text=True, env={**os.environ, "TOMB_OUT": out})
    finally: os.remove(probe)
    info = json.load(open(out + ".json")); raw = np.fromfile(out, np.uint8).reshape(2, NX, NZ, NY); lut = np.array([1 if t == "air" else ident(t) for t in info["ids"]], np.uint8)
    assert (info["P"]["x"] - XA) % 16 == 0 and (info["P"]["z"] - ZA) % 16 == 0
    ground, rock = lut[raw[0]], lut[raw[1]]; ground[raw[0] == 0] = 1; heights = np.array(info["h"]).reshape(NX, NZ); grid = np.zeros((NX, NZ, NY), np.uint8)

def surface_of(H):
    """Heights of the ground over the land below, from the game's own marsgeo.js, and proof that no cave or tube of Mars comes near it."""
    sim = '''const G = await import("./scripts/marsgeo.js"), fs = await import("node:fs"), x0 = Math.floor(G.LANDING.x) + %d, z0 = Math.floor(G.LANDING.z) + %d, h = []; let holes = 0;
for (let x = 0; x < %d; x++) for (let z = 0; z < %d; z++) h.push(G.heightIn(x0 + x + 0.5 - G.X0, z0 + z + 0.5 - G.Z0));
for (let i = 0; i < %d; i += 16) for (let j = 0; j < %d; j += 16) holes += G.chunkBoxes((x0 + i) >> 4, (z0 + j) >> 4).boxes.filter((b) => b[6] === "air" || b[6] === "water").length;
fs.writeFileSync(process.env.TOMB_OUT, JSON.stringify({ h, holes }));''' % (H.OX, H.OZ, H.NX, H.NZ, H.NX, H.NZ)
    out, probe = os.path.join(tempfile.mkdtemp(), "h"), os.path.join(HERE, "tests", "zz_hell.mjs"); open(probe, "w").write(sim)
    try: subprocess.run(["sh", "tests/run_tests.sh", "zz_hell.mjs"], cwd=HERE, check=True, capture_output=True, text=True, env={**os.environ, "TOMB_OUT": out})
    finally: os.remove(probe)
    v = json.load(open(out)); assert v["holes"] == 0, ("caves over the land below", v["holes"]); return np.array(v["h"]).reshape(H.NX, H.NZ)

def rng(a, b): return (min(a, b), max(a, b))
OLD = False
class old:
    """with old(): the cells are the first temple's; its front looked south, today's looks north."""
    def __enter__(s): global OLD; OLD = True
    def __exit__(s, *_): global OLD; OLD = False
MINE = []                                               # the mines have a turn of their own: old z 113 is z 1
def at(x, z): return (x - CX, 114 - z) if MINE else (x - CX, FZ + FRONT - z) if OLD else (x, z)
def box(x1, y1, z1, x2, y2, z2, t, **st):
    (x1, z1), (x2, z2) = at(x1, z1), at(x2, z2)
    (x1, x2), (y1, y2), (z1, z2) = rng(x1, x2), rng(y1, y2), rng(z1, z2); s = (slice(max(0, x1 + XA), max(0, x2 + XA + 1)), slice(max(0, z1 + ZA), max(0, z2 + ZA + 1)), slice(max(1, y1), max(1, y2 + 1)))
    grid[s] = rock[s] if t == "rock" else ident(t, **st)
def air(*a): box(*a, "air")
def one(x, y, z, t, **st): box(x, y, z, x, y, z, t, **st)
def now(x, y, z):
    x, z = at(x, z); v = grid[x + XA, z + ZA, y]; return names[v or ground[x + XA, z + ZA, y]]
def solid(x, y, z): return now(x, y, z) != "air"
def high(x, z): return int(heights[x + XA, z + ZA])
chests, spawns, sites, houses, N = [], [], {}, [], None
def chest(x, y, z, loot): air(x, y, z, x, y, z); x, z = at(x, z); chests.append([x, y, z, loot])
def live(kind, x, y, z): x, z = at(x, z); spawns.append([kind, x + .5, y, z + .5])
STAIR = {(1, 0): 0, (-1, 0): 1, (0, 1): 2, (0, -1): 3}
def step(x, y, z, up, kind="red_sandstone"): one(x, y, z, kind + "_stairs", weirdo_direction=STAIR[up], upside_down_bit=False)
R = random.Random(1890)

def fill(x, z, top):
    """Makes the ground under a cell solid up to top, in the layers of the place."""
    h = high(x, z); 
    if h < top: box(x, max(1, h - 1), z, x, top, z, "rock")

# ---------------- the monuments ----------------
def pyramid(x, z, y, half, rise, body, trim, door=-1):
    """rise = layers for each block it draws in. A gold point, courses that show where the casing has gone, a small chapel on the side of door."""
    last = int(half * rise)
    for k in range(last + 1):
        w = half - int(k / rise); q = y + k
        for a in range(-w, w + 1):
            for b in range(-w, w + 1):
                if max(abs(a), abs(b)) < w - 2 and k < last - 6: 
                    if max(abs(a), abs(b)) >= w - 3: one(x + a, q, z + b, "rock")
                    elif not solid(x + a, q, z + b): one(x + a, q, z + b, "rock")
                    continue
                v = N[(abs(a) * 2 + 7) % NX, (b * 2 + 90) % NZ, (k * 3 + 11) % NY]; one(x + a, q, z + b, "gold_block" if k > last - 3 else trim[1] if k == int(last * .62) or k == 0 else trim[0] if v > .66 and k < last * .6 else body)
    for h, w in ((1, 1), (2, 1), (3, 1)): box(x - w, y + h - 1, z + door * half, x + w, y + h - 1, z + door * (half - 2), "air")
    for s in (-2, 2): box(x + s, y, z + door * (half + 1), x + s, y + 3, z + door * (half - 3), trim[1])
    box(x - 2, y + 3, z + door * (half + 1), x + 2, y + 4, z + door * (half - 3), trim[1]); one(x, y + 4, z + door * (half + 1), "gold_block"); box(x - 1, y, z + door * (half - 3), x + 1, y + 2, z + door * (half - 3), "black_concrete"); one(x, y, z + door * (half - 2), "soul_lantern", hanging=False)

def sphinx(x, z, h, m):
    """The first temple's beast, block for block ("I liked the old sphynx design", 2026-12-30): h = the ground, z = the front of its base, 15 long, looking north."""
    st = "smooth_red_sandstone"; box(x - 3, h - 3, z, x + 3, h + 2, z + 14, "cut_red_sandstone")
    box(x - 2, h + 3, z + 5, x + 2, h + 5, z + 13, st); box(x - 1, h + 6, z + 6, x + 1, h + 6, z + 12, st)
    for s in (-2, 2): box(x + s, h + 3, z, x + s, h + 3, z + 4, st); box(x + s, h + 3, z + 11, x + s, h + 4, z + 14, st)
    head(x, h + 6, z + 4, 2, st, -1, m)

def obelisk(x, z, y, h):
    box(x - 2, y, z - 2, x + 2, y + 1, z + 2, "polished_blackstone_bricks")
    for q in range(2, h): one(x, y + q, z, "blackstone"); [box(x - 1, y + q, z - 1, x + 1, y + q, z + 1, "gilded_blackstone" if q % 6 == 4 else "blackstone") for _ in (0,) if q < h - 2]
    one(x, y + h, z, "gold_block")

# ---------------- the north side: down from the town ----------------
def descent_steps():
    """An open cut straight south from the landing, a balcony where the temple comes into sight, then on each side a tall passage back into the rock and out again at the bridge."""
    top = high(0, 11); y = top; z = 12
    for z in range(11, 34):
        if z > 11: y -= 1
        for x in range(-4, 5):
            wall = 3 + (1 if N[x + XA, z + ZA, 60] > .55 else 0)
            for q in range(y + 1, NY - 1):
                if abs(x) <= 3 or q - y > 9 and abs(x) <= wall: grid[x + XA, z + ZA, q] = 1
        for x in range(-3, 4):
            one(x, y, z, "polished_blackstone" if abs(x) == 3 else "smooth_red_sandstone"); step(x, y + 1, z, (0, -1)) if z > 11 and abs(x) < 3 else None
        if z % 6 == 0: [(one(s * 4, y + 3, z, "polished_blackstone"), one(s * 4, y + 4, z, "soul_lantern", hanging=False)) for s in (-1, 1)]
    b = y                                                                               # the balcony, y 121
    for x in range(-9, 10):
        for z in range(34, 40 - (abs(x) > 7)):
            for q in range(b + 1, b + 12 + int(5 * N[x + XA, z + ZA, 40])): grid[x + XA, z + ZA, q] = 1
            for q in range(max(FLOOR + 14, high(x, z) - 1), b): 
                if b - q <= 3 + (40 - z) * 3.2 + 4 * N[x + XA, z + ZA, q]: one(x, q, z, "rock")
            one(x, b, z, "polished_blackstone" if abs(x) == 9 or z == 39 else "cut_red_sandstone")
            if z == 39 - (abs(x) > 7) or abs(x) == 9 and z > 33: one(x, b + 1, z, "polished_blackstone_brick_wall")
    for s in (-1, 1):
        box(s * 9, b + 1, 39, s * 9, b + 3, 38, "polished_blackstone_bricks"); one(s * 9, b + 4, 38, "shroomlight")
        run = [(z, b - min(31, 35 - z), 6) for z in range(35, 2, -1)]; e = run[-1][1]; back = [(z, max(FLOOR, e - (z - 3)), 12) for z in range(3, 48)]
        for z, f, lane in run + back:
            tall = 8 if lane == 6 else 9
            for q in range(1, tall + 1):
                w = 1 if q < tall - 1 else 0
                air(s * lane - w, f + q, z, s * lane + w, f + q, z)
        for z, f, lane in run + back:
            up = (0, 1) if lane == 6 else (0, -1); flat = lane == 12 and z > 3 + e - FLOOR or z == 3 or lane == 6 and z == 35 
            for a in (-1, 0, 1): one(s * lane + a, f, z, "smooth_red_sandstone"); None if flat else step(s * lane + a, f + 1, z, up)
            if z % 7 == 3: one(s * (lane + 2), f + 4, z, "soul_lantern", hanging=False); one(s * (lane + 2), f + 3, z, "polished_blackstone")
        for q in range(1, 8): air(s * 5, e + q, 1, s * 13, e + q, 3)
        box(s * 5, e, 1, s * 13, e, 3, "polished_blackstone"); one(s * 9, e + 1, 1, "soul_lantern", hanging=False)
        air(s * 5, b + 1, 34, s * 7, b + 5, 36); box(s * 5, b, 34, s * 7, b, 36, "cut_red_sandstone")
    # the foot of the wall: a shelf at the height of the bridge, three doors in the cut face (passages, mines)
    for x in range(-17, 18):
        for z in range(39, 51):
            roof = 84 + 8 * N[x + XA, z + ZA, 70] - (x / 17) ** 2 * 12 + (z - 39) * 3
            for q in range(FLOOR + 1, NY):
                if q < roof and q < b - 3 and abs(x) <= 15.5 + N[x + XA, z + ZA, q]: grid[x + XA, z + ZA, q] = 1
            edge = 48 + 2 * N[x + XA, z + ZA, 5] - (abs(x) > 15)
            if z <= edge:
                for q in range(max(1, high(x, z) - 1), FLOOR):
                    if FLOOR - q <= 3 + (edge - z) * 2.4 + 3 * N[x + XA, z + ZA, q]: one(x, q, z, "rock")
                one(x, FLOOR, z, "cut_red_sandstone" if (x // 2 + z // 2) % 2 else "smooth_red_sandstone")
    for c in (-12, 0, 12):
        t = "polished_blackstone_bricks" if c else "iron_block"
        for s in (-2, 2): box(c + s, FLOOR + 1, 38, c + s, FLOOR + 9, 39, t) if c else box(c + s * 3 // 2, FLOOR + 1, 38, c + s * 3 // 2, FLOOR + 5, 39, t)
        box(c - 2 - (not c), FLOOR + (10 if c else 6), 38, c + 2 + (not c), FLOOR + (11 if c else 6), 39, "gilded_blackstone" if c else t)
    for c in (-6, 6): box(c, FLOOR + 1, 40, c, FLOOR + 3, 40, "iron_bars"); one(c, FLOOR + 4, 40, "verdant_froglight", pillar_axis="y")

def bridge():
    """The aliens' iron bridge, straight from their wall to the temple: today the only way over."""
    y = FLOOR; z1, z2 = 47, 85; box(-2, y, z1, 2, y, z2, "iron_block"); towers = (57, 75); air(-2, y + 1, z1, 2, y + 5, z2)
    for z in range(z1, z2 + 1):
        for s in (-3, 3):
            one(s, y, z, "polished_andesite"); one(s, y + 1, z, "iron_bars") if z % 6 else box(s, y + 1, z, s, y + 2, z, "iron_block")
        d = min(abs(z - t) for t in towers); sag = min(13, round(1 + (d / 9) ** 2 * 12)); [one(s, y + 15 - sag, z, "iron_chain", pillar_axis="z") for s in (-3, 3)]
        if z % 4 == 0 and 15 - sag > 3: [box(s, y + 3, z, s, y + 14 - sag, z, "iron_chain", pillar_axis="y") for s in (-3, 3)]
        if z % 8 == 4: box(-2, y - 2, z, 2, y - 1, z, "iron_bars")
    for z in towers:
        for s in (-4, 4):
            low = min(high(s + a, z + b) for a in (0, 1) for b in (0, 1)); box(s, max(1, low - 3), z - 1, s, y + 16, z + 1, "iron_block"); [air(s, q, z, s, q + 3, z) for q in range(max(low + 4, 8), y - 6, 6)]
        for q in range(14, y - 4, 9): box(-3, q, z, 3, q, z, "polished_andesite")
        box(-4, y + 15, z - 1, 4, y + 16, z + 1, "iron_block"); one(0, y + 14, z, "sea_lantern"); [one(s, y + 17, z, "verdant_froglight", pillar_axis="y") for s in (-4, 4)]
        live("qol:alien_gun", -2, y + 17, z); live("qol:alien_gun", 2, y + 17, z)

# ---------------- the south side: the court of the temple ----------------
def terrace():
    """A platform that grows out of the foot of the cliff, cut where the rock was higher and walled up where it was lower, the same on both sides of the axis."""
    x0, z0 = 47, 84
    for x in range(-62, 63):
        for z in range(70, FZ + 8):
            a = abs(x); n = N[a + XA, z + ZA, 57]; out = max(a - x0, z0 - z, 0); h = high(x, z)
            if z < FZ and out == 0:                                                     # the platform itself, open to the sky but for the overhang over the front
                lid = 127 - 15 * (a / 26) ** 3 - 5 * n + (FZ - z) * .35 if a <= 27 else NY
                for y in range(FLOOR + 1, NY):
                    if y <= lid: grid[x + XA, z + ZA, y] = 1
                for y in range(max(1, h - 1), FLOOR): one(x, y, z, "rock")
                edge = a == x0 or z == z0
                one(x, FLOOR, z, "polished_blackstone" if edge or a == 4 else "smooth_red_sandstone" if a < 4 else "red_sand" if n > .76 else "cut_red_sandstone" if (a // 3 + z // 3) % 2 else "smooth_red_sandstone")
                if edge and a > 3: one(x, FLOOR + 1, z, "polished_blackstone_brick_wall")
                if edge and (a % 6 == 5 if z == z0 else z % 6 == 0) : box(x, max(1, h - 1), z, x, FLOOR - 1, z, "cut_red_sandstone")
            elif 0 < out:
                for y in range(max(1, h - 1), FLOOR):                                   # scree against the wall
                    if y <= FLOOR - 6 - out * 2.1 + 5 * n: one(x, y, z, "rock")
                cap = FLOOR + 2 + (out - 1) * 2.6 + 6 * n                                 # the spur beside it falls back in a natural slope
                if h > cap and z < FZ:
                    for y in range(int(cap) + 1, h + 1): grid[x + XA, z + ZA, y] = 1
    for x in range(-27, 28): box(x, FLOOR, FZ, x, 126, FZ + 4, "rock")                  # a whole face to carve
    for x in list(range(-47, -27)) + list(range(28, 48)):                                # behind the pyramids the bare cliff
        for z in range(FZ - 1, FZ + 3): 
            if high(x, z) < 110: box(x, FLOOR, z, x, 104 + int(8 * N[abs(x) + XA, z + ZA, 90]), z, "rock") if z >= FZ else None

def monuments():
    y = FLOOR + 1
    for s in (-1, 1):
        sphinx(s * 13, 87, FLOOR, s); pyramid(s * 34, 101, y, 11, 1.6, "smooth_sandstone", ("sandstone", "gilded_blackstone")); obelisk(s * 7, 87, y, 19)
        for z in (93, 99, 105): box(s * 5, y, z, s * 5, y + 1, z, "polished_blackstone_bricks"); one(s * 5, y + 2, z, "soul_lantern", hanging=False)

def mesa():
    """On the plateau above: the great black pyramid right over the coffin, a lesser one on each side. Seen from the town they stand behind the temple."""
    for x, z, half, rise, body, trim in ((0, 188, 25, 1.35, "blackstone", ("cobbled_deepslate", "gilded_blackstone")), (-54, 170, 15, 1.35, "smooth_sandstone", ("sandstone", "gilded_blackstone")), (54, 170, 15, 1.35, "smooth_sandstone", ("sandstone", "gilded_blackstone"))):
        y = int(np.median(heights[x - half + XA:x + half + 1 + XA, z - half + ZA:z + half + 1 + ZA]))
        for a in range(-half - 5, half + 6):
            for b in range(-half - 5, half + 6):
                d = max(abs(a), abs(b)) - half; p, q = x + a, z + b
                if not (0 <= p + XA < NX and 0 <= q + ZA < NZ): continue
                h = high(p, q); to = y if d <= 1 else h + round((y - h) * (6 - d) / 6)
                if to > h: box(p, h, q, p, to - 1, q, "rock"); one(p, to, q, "red_sand")
                elif to < h: air(p, to + 1, q, p, h, q); one(p, to, q, "red_sand")
                if d >= 1 and d <= 3 and N[p + XA, q + ZA, 100] > .45 + d * .1 and abs(a) > 4: one(p, to + 1, q, "red_sand")
        pyramid(x, z, y + 1, half, rise, body, trim)

# ---------------- the town at the landing ----------------
def level(x1, z1, x2, z2, g):
    for x in range(x1 - 3, x2 + 4):
        for z in range(z1 - 3, z2 + 4):
            d = max(x1 - x, x - x2, z1 - z, z - z2, 0); h = high(x, z); to = g if not d else h + round((g - h) * (4 - d) / 4)
            if (x, z) in kept: continue
            if to < h: air(x, to + 1, z, x, h + 1, z)
            if to != h: box(x, min(h, to), z, x, to, z, "red_sand") if to > h else one(x, to, z, "red_sand")
            tops[x, z] = to
            if not d: kept.add((x, z))
kept, tops = set(), {}
def ground_at(x, z): return tops.get((x, z), high(x, z))
def dome(x, z, side, n):
    """A house of the settlers: a round shell, sand blown half way up it, a porch as low as they are."""
    r = 4; g = sorted(high(x + a, z + b) for a in range(-r, r + 1) for b in range(-r, r + 1))[40]; level(x - r, z - r, x + r, z + r, g); level(x - 1, z + side * 5, x + 1, z + side * 7, g) if side > 0 else level(x - 1, z - 7, x + 1, z - 5, g)
    for a in range(-5, 6):
        for b in range(-5, 6):
            for q in range(1, 6):
                d = math.sqrt(a * a + b * b + (q - .5) ** 2 * 1.15)
                if d < 3.5: air(x + a, g + q, z + b, x + a, g + q, z + b)
                elif d < 4.6: one(x + a, g + q, z + b, "ochre_froglight" if q == 5 and a == b == 0 else "glass" if q == 3 and (abs(a) <= 1 or abs(b) <= 1) else "iron_block" if a == 0 or b == 0 else "white_terracotta")
            d = math.hypot(a, b)
            if d < 3.6: one(x + a, g, z + b, "red_sandstone")
    one(x, g + 5, z, "ochre_froglight", pillar_axis="y")
    for a in range(-6, 7):
        for b in range(-6, 7):
            d = math.hypot(a, b); p, q = x + a, z + b
            if 4.1 < d < 6.3 and not (abs(a) <= 2 and b * side > 0):
                top = ground_at(p, q)
                for k in range(1, 3 - int(d - 4.1) + (N[p + XA, q + ZA, 33] > .5)):
                    if not solid(p, top + k, q): one(p, top + k, q, "red_sand")
    for k in (4, 5): box(x - 1, g + 1, z + side * k, x + 1, g + 2, z + side * k, "smooth_red_sandstone"); air(x, g + 1, z + side * k, x, g + 1, z + side * k)
    air(x, g + 1, z + side * 3, x, g + 1, z + side * 3); air(x - 1, g + 1, z + side * 6, x + 1, g + 3, z + side * 7)
    one(x, g + 1, z + side * 5, "iron_trapdoor", direction=2, open_bit=True, upside_down_bit=False); one(x, g + 1, z + side * 6, "stone_pressure_plate", redstone_signal=0); one(x, g + 3, z + side * 5, "verdant_froglight", pillar_axis="y")
    b = z - side * 2; one(x - 1, g + 1, b, "bed", direction=3, head_piece_bit=False); one(x, g + 1, b, "bed", direction=3, head_piece_bit=True)
    houses.append(dict(door=[x, g + 1, z + side * 5], plate=[x, g + 1, z + side * 6], bed=[x - 1, g + 1, b], spawn=[x + .5, g + 1, z + .5], kind=("gun", "dome", "cat")[n % 3]))
    return (x, z + side * 7)
def greenhouse(x, z):
    """Their field under glass: open at both ends, a ditch of water in the middle."""
    g = sorted(high(x + a, z + b) for a in range(-6, 7) for b in range(-3, 4))[45]; level(x - 7, z - 3, x + 7, z + 3, g)
    for a in range(-6, 7):
        for b in range(-3, 4):
            for q in range(1, 5):
                d = math.hypot(b, q - .5)
                if 2.7 <= d < 3.7: one(x + a, g + q, z + b, "iron_block" if a % 6 == 0 else "glass")
                elif d < 2.7: air(x + a, g + q, z + b, x + a, g + q, z + b)
            if abs(b) <= 2 and abs(a) <= 5:
                if b == 1 : one(x + a, g, z + b, "water", liquid_depth=0)
                elif b == 0: one(x + a, g, z + b, "red_sandstone")
                else: one(x + a, g, z + b, "farmland", moisturized_amount=7); one(x + a, g + 1, z + b, ("wheat", "beetroot")[b > 0], growth=7 if N[x + a + XA, z + b + ZA, 77] > .4 else 4)
    for a in (-6, 6): one(x + a, g + 4, z, "ochre_froglight", pillar_axis="y")
    return (x - 7, z)
def town():
    """The aliens live here now, round the open place where one lands. The two things that stood here before them, sphinxes and small pyramids, mark the way down."""
    kept.clear(); tops.clear(); kept.update((x, z) for x in range(-5, 6) for z in range(8, 45)); h0 = high(0, 0)
    for s in (-1, 1):
        g = high(s * 9, 10); level(min(s * 5, s * 13), 7, max(s * 5, s * 13), 21, g); sphinx(s * 9, 7, g, s)
        g = int(np.median([high(s * 27 + a, 16 + b) for a in range(-9, 10) for b in range(-9, 10)])); level(s * 27 - 8, 8, s * 27 + 8, 24, g); [fill(x, z, g) for x in range(s * 27 - 8, s * 27 + 9) for z in range(8, 25)]; pyramid(s * 27, 16, g + 1, 8, 1.6, "smooth_sandstone", ("sandstone", "gilded_blackstone"))
    ends = [dome(x, z, side, n) for n, (x, z, side) in enumerate(((-13, -13, 1), (72, 14, 1), (-26, -13, 1), (-38, -12, 1), (-17, 4, -1), (17, 4, -1), (44, 6, 1), (57, 7, 1), (43, 24, -1), (58, 26, -1)))]
    ends += [greenhouse(-31, 1), greenhouse(31, 1)]
    # trodden ways from the open place to every door, as people walk: never up or down more than one
    best, way = {(0, 0): 0}, {}; heap = [(0, (0, 0))]; free = lambda x, z: -60 < x < 74 and -22 < z < 34 and ground_at(x, z) > 100 and now(x, ground_at(x, z) + 1, z) in ("air", "stone_pressure_plate") and now(x, ground_at(x, z) + 2, z) == "air" and now(x, ground_at(x, z), z) not in ("air", "water", "farmland")
    while heap:
        c, p = heapq.heappop(heap)
        if c > best[p]: continue
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (p[0] + a, p[1] + b)
            if not free(*q): continue
            d = abs(ground_at(*q) - ground_at(*p))
            if d <= 1 and c + 1 + 3 * d < best.get(q, 1e9): best[q] = c + 1 + 3 * d; way[q] = p; heapq.heappush(heap, (best[q], q))
    for e in ends + [(0, 10)]:
        assert e in best, ("no street to", e)
        while e in way:
            for a, b in ((0, 0), (1, 0), (0, 1)):
                p = (e[0] + a, e[1] + b)
                if free(*p) and (a + b == 0 or N[p[0] + XA, p[1] + ZA, 3] > .35): one(p[0], ground_at(*p), p[1], "red_sandstone" if N[p[0] + XA, p[1] + ZA, 50] > .5 else "smooth_red_sandstone")
            e = way[e]
    for x in range(-7, 8):                                                              # the landing: a worn ring, its middle left bare for the beacon
        for z in range(-7, 8):
            d = math.hypot(x, z)
            if 5.5 < d < 7.2: one(x, ground_at(x, z), z, "cut_red_sandstone")
    for x, z in ((-7, -7), (7, -7), (-6, 7), (6, 7)): y = ground_at(x, z); box(x, y + 1, z, x, y + 3, z, "iron_bars"); one(x, y + 4, z, "verdant_froglight", pillar_axis="y")
    x, z = 22, -2; y = ground_at(x, z)                                                    # their workshop, as in every town
    level(x - 2, z - 1, x + 2, z + 1, y); one(x - 2, y + 1, z, "furnace"); one(x - 1, y + 1, z, "blast_furnace"); one(x, y + 1, z, "crafting_table"); chest(x + 2, y + 1, z, "lasers")

def head(x, y, z, r, stone, face, m=1):
    """A head in a royal headcloth, r blocks to each side, looking along z * face: no features, only holes, all on one side."""
    box(x - r, y, z - 1, x + r, y + 2 * r, z + 1, stone)
    for q in range(0, 2 * r + 2):
        w = r + (2 if q < r else 1 if q < 2 * r else 0); box(x - w, y + q - 1, z - face, x + w, y + q - 1, z - 2 * face, "gilded_blackstone" if q % 2 else "blackstone")
    box(x - r + 1, y, z + face, x + r - 1, y + 2 * r - 1, z + face, "blackstone")
    for i, (a, b) in enumerate([(0, 1.5), (1, 2), (0, .7), (1, 1.1), (-.7, 1.6), (1, .4)][:3 if r < 3 else 6]):
        if r >= 3 or i < 2: one(x + m * round(a * (r - 1)), y + round(b * (r - 1)), z + face, "shroomlight" if i % 2 == 0 else "crying_obsidian")
    one(x, y + 2 * r + 1, z + face * 0, "gold_block"); one(x, y + 2 * r, z + face, "gold_block")

# ---------------- the front ----------------
def relief(depth_of, y0, y1, x0=-4, x1=40):
    """Cuts the front plane back by depth_of(x, y) blocks: what is not cut stands out."""
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            d = depth_of(x - CX, y)
            if d > 0: air(x, y, FRONT - d + 1, x, y, FRONT)

def front():
    def shape(a, y):
        b = abs(a); h = y - FLOOR
        if h > 66 - (b / 22) ** 2 * 6: return 0
        if b > 22: return 0
        if h <= 40: return 3 if b < 6 else 0 if 6 <= b <= 7 else 2 if b < 22 else 0     # the door bay between two pillars, the colossi against the wall behind
        if h <= 46: return 0                                                           # the great beam
        if h <= 47: return 1
        if b <= 5: return 1 if h > 62 else 4 if not (b in (4, 5)) else 0                # a round shrine in the middle of the upper floor
        if b in (10, 11, 19, 20): return 0
        return 3 if h < 62 else 1
    relief(shape, FLOOR + 1, FLOOR + 66)
    air(-4, FLOOR + 1, FRONT + 1, 40, FLOOR + 40, FRONT + 2)
    # the beam: a row of eyes under a gilded rolled edge, a broken end
    for x in range(-4, 41):
        for y, t in ((97, "polished_blackstone"), (98, "blackstone"), (99, "blackstone"), (100, "polished_blackstone"), (101, "smooth_red_sandstone"), (102, "smooth_red_sandstone"), (103, "cut_red_sandstone")):
            out = 1 + (y >= 101) + (y >= 102); box(x, y, FRONT, x, y, FRONT + out, t)
        if x % 3 == 0: one(x, 98, FRONT + 2, "gold_block" if x != CX else "shroomlight"); one(x, 99, FRONT + 2, "gilded_blackstone")
    # the shrine: a drum with a black stone on it
    for y in range(105, 120):
        for a in range(-3, 4):
            if a * a <= 10: box(CX + a, y, FRONT - 3, CX + a, y, FRONT - 3 + round(math.sqrt(max(0, 10 - a * a))), "rock" if y < 117 else "polished_blackstone")
    for q, w in enumerate((2, 1, 1)): box(CX - w, 120 + q, FRONT - w, CX + w, 120 + q, FRONT + w, "obsidian")
    air(CX - 1, 107, FRONT - 1, CX + 1, 112, FRONT + 2); box(CX - 1, 107, FRONT - 2, CX + 1, 112, FRONT - 2, "black_concrete")
    # pillars of the lower floor get foot and head
    for s in (-7, -6, 6, 7):
        box(CX + s, FLOOR + 1, FRONT + 1, CX + s, FLOOR + 3, FRONT + 2, "cut_red_sandstone"); box(CX + s, FLOOR + 37, FRONT + 1, CX + s, FLOOR + 40, FRONT + 2, "chiseled_red_sandstone")
    # the door: frames inside frames, each narrower towards the top, as in Egypt
    for k, (w, h, t) in enumerate(((5, 19, "cut_red_sandstone"), (4, 16, "polished_blackstone_bricks"), (3, 13, "gilded_blackstone"))):
        z = FRONT - 3 + (2 - k)
        for y in range(1, h + 2):
            for a in range(-w - 1, w + 2):
                if abs(a) > w - (y > h * .6) or y > h: box(CX + a, FLOOR + y, z, CX + a, FLOOR + y, z, t)
                else: air(CX + a, FLOOR + y, z, CX + a, FLOOR + y, z)
    air(CX - 2, FLOOR + 1, 36, CX + 2, FLOOR + 11, FRONT); box(CX - 3, FLOOR, 36, CX + 3, FLOOR, FRONT, "polished_blackstone")
    for a in (0, 9, 27, 36): colossus(a)

def colossus(x):
    """A seated king 36 high, cut from the cliff itself (his body keeps the layers of the rock)."""
    y, z = FLOOR + 1, FRONT; body = "rock"
    def part(x1, y1, z1, x2, y2, z2, t=body): box(x + x1, y + y1, z + z1, x + x2, y + y2, z + z2, t)
    part(-4, 0, 0, 4, 2, 9, "cut_red_sandstone"); part(-4, 3, -1, 4, 13, 2)             # base, throne
    for s in (-3, 1):
        part(s, 3, 6, s + 2, 13, 8); part(s, 3, 8, s + 2, 4, 9); part(s, 11, 2, s + 2, 13, 7)      # shin, foot, thigh
    part(-3, 14, -1, 3, 25, 2)
    for _ in (0,):
        for s in (-4, 4): part(s, 15, 0, s, 24, 2); part(s, 14, 2, s, 15, 6)
        part(-3, 26, -1, 3, 26, 2, "gilded_blackstone"); part(-1, 27, 0, 1, 27, 1); head(x, y + 28, z + 1, 3, "blackstone", 1, 1 if x > CX else -1)
        part(-1, 14, 3, 1, 14, 5, "gold_block")
# ---------------- the upper temple ----------------
def painted(x1, z1, x2, z2, y0, high):
    """Bands on the walls of a room (cells just outside it that are rock): black foot, a painted strip at eye height, a gilt line under the ceiling."""
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            if x1 <= x <= x2 and z1 <= z <= z2 or not solid(x, y0 + 1, z): continue
            for q in range(1, high + 1):
                k = (x + z) % 6; t = "polished_blackstone" if q == 1 else ["lapis_block", "gold_block", "red_terracotta", "cut_red_sandstone", "white_terracotta", "red_terracotta"][k] if q == 4 and (x + 2 * z) % 2 == 0 else "cut_red_sandstone" if q in (3, 5) else "gilded_blackstone" if q == high - 1 and k % 2 else None
                if q == 4 and t == "gold_block": t = "yellow_terracotta"
                if t and solid(x, y0 + q, z): one(x, y0 + q, z, t)
def eye(x, y, z, way): one(x, y, z, "observer", **{"minecraft:facing_direction": way, "powered_bit": False})      # carved faces look towards the real way down

def great_hall():
    x1, x2, z1, z2, y = 5, 31, 14, 35, FLOOR; air(x1, y + 1, z1, x2, y + 15, z2)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            u = abs(x - CX); one(x, y, z, "polished_blackstone" if u <= 2 else "red_sand" if N[x + XA, z + ZA, 8] > .74 else "cut_red_sandstone" if (x + z) % 2 else "smooth_red_sandstone")
            one(x, y + 16, z, "yellow_terracotta" if (x * 7 + z * 13) % 11 == 0 else "blue_terracotta")
    painted(x1, z1, x2, z2, y, 14)
    for a in (-9, -4, 4, 9):
        for n, z in enumerate((17, 22, 27, 32)):
            x = CX + a; broken = (a, z) in ((-9, 27), (9, 27)); h = 5 if broken else 15
            box(x, y + 1, z, x + (a > 0) - (a < 0), y + h, z + 1, "rock"); box(min(x, x + (a > 0) - (a < 0)), y + 7, z, max(x, x + (a > 0) - (a < 0)), y + 7, z + 1, "gilded_blackstone") if not broken else None
            if not broken:
                for e in (-1, 1): box(x + e * 1, y + 14, z - 1, x + e * 1 + (a > 0) - (a < 0), y + 15, z + 2, "smooth_red_sandstone")
                if n % 2: one(x - (1 if a > 0 else -1), y + 6, z, "soul_lantern", hanging=False); one(x - (1 if a > 0 else -1), y + 5, z, "polished_blackstone_brick_wall")
            else:
                for _ in range(9):
                    p, q = x + R.randint(-3, 3), z + R.randint(-3, 3)
                    if x1 < p < x2 and z1 < q < z2 and not solid(p, y + 1, q): one(p, y + 1, q, R.choice(["red_sandstone_slab", "red_sandstone", "smooth_red_sandstone"]))
    # the false door: the grandest thing in the room, and only a painting of a way
    for k, (w, h, t) in enumerate(((6, 13, "polished_blackstone_bricks"), (4, 11, "gilded_blackstone"), (3, 9, "polished_blackstone"), (2, 8, "black_concrete"))): box(CX - w, y + 1, z1 - 1 - k, CX + w, y + h, z1 - 1 - k, t); air(CX - w + 1, y + 1, z1 - 1 - k, CX + w - 1, y + h - 1, z1 - 1 - k) if k < 3 else None
    for a in (-5, 5): eye(CX + a, y + 5, z1 - 1, "east")
    box(CX - 2, y + 1, z1 + 1, CX + 2, y + 1, z1 + 2, "polished_blackstone_slab"); one(CX, y + 1, z1 + 3, "decorated_pot"); one(CX - 3, y + 1, z1 + 1, "decorated_pot"); one(CX + 3, y + 1, z1 + 1, "decorated_pot")
    # west: a robbed side tomb, one more false door in it
    air(4, y + 1, 24, 2, y + 3, 25); air(-4, y + 1, 20, 1, y + 5, 28); box(-4, y, 20, 1, y, 28, "smooth_red_sandstone"); painted(-4, 20, 1, 28, y, 5); box(-3, y + 1, 22, -2, y + 1, 26, "polished_blackstone"); air(-3, y + 1, 23, -2, y + 1, 25); one(0, y + 1, 21, "red_sandstone_slab"); one(-4, y + 5, 24, "web"); one(1, y + 4, 28, "web"); chest(-2, y + 1, 24, "tomb"); live("minecraft:husk", 0, y + 1, 26); eye(-5, y + 4, 24, "east")

# ---------------- below the great hall ----------------
def slope(x, z, y, n, dz, up, w=1, tall=5, every=5):
    """n steps along z from (z, floor y); up = +1 climbs, -1 goes down. Returns the last floor."""
    for k in range(1, n + 1):
        zz = z + dz * (k - 1); f = y + (k if up > 0 else -k); st = f if up > 0 else f + 1
        air(x - w, f + 1 if up < 0 else f, zz, x + w, f + tall + (up < 0), zz)
        for a in range(-w, w + 1): step(x + a, st, zz, (0, dz * up)); one(x + a, st - 1, zz, "smooth_red_sandstone")
        if k % every == 2: [(one(x + s * (w + 1), f + 4, zz, "soul_lantern", hanging=False), one(x + s * (w + 1), f + 3, zz, "polished_blackstone")) for s in (-1, 1)]
    return y + n * up
def down():
    """From both rear corners of the great hall the same stair goes down to the same small tomb. West: gold, and what is under it. East: robbed, and loose gravel in its far wall."""
    for s in (-1, 1):
        x = s * 11; air(x - 1, FLOOR + 1, 145, x + 1, FLOOR + 5, 146); box(x - 1, FLOOR, 145, x + 1, FLOOR, 146, "cut_red_sandstone")
        f = slope(x, 147, FLOOR, 12, 1, -1); assert f == LOW
        air(x - 1, f + 1, 159, x + 1, f + 5, 159); box(x - 1, f, 159, x + 1, f, 159, "smooth_red_sandstone")
        air(x - 4, f + 1, 160, x + 4, f + 6, 168); box(x - 4, f, 160, x + 4, f, 168, "cut_red_sandstone"); painted(x - 4, 160, x + 4, 168, f, 6); [eye(x + 5 * q, f + 5, 164, "south") for q in (-1, 1)] if s > 0 else [eye(x + 5 * q, f + 5, 164, "east") for q in (-1, 1)]
        box(x - 3, f + 1, 166, x + 3, f + 1, 167, "polished_blackstone") if s < 0 else (box(x - 3, f + 1, 166, x - 2, f + 1, 167, "polished_blackstone"), box(x + 2, f + 1, 166, x + 3, f + 1, 167, "polished_blackstone"))
    f, x = LOW, -11
    for a in (-2, 0, 2): chest(x + a, f + 2, 167, "decoy")
    for a in range(-2, 3):
        one(x + a, f - 1, 164, "tnt", explode_bit=False)
        if a % 2 == 0: one(x + a, f + 1, 164, "stone_pressure_plate", redstone_signal=0)
    live("minecraft:husk", x - 3, f + 1, 161); live("minecraft:husk", 14, f + 1, 162)
    x = 11; one(x - 3, f + 2, 166, "decorated_pot"); one(x + 3, f + 1, 161, "red_sandstone_slab"); one(x - 4, f + 6, 160, "web")
    air(x - 1, f + 1, 170, x + 1, f + 4, 173); box(x - 1, f, 169, x + 1, f, 173, "polished_blackstone"); box(x, f + 1, 169, x, f + 3, 169, "gravel"); [box(x + q, f + 1, 169, x + q, f + 3, 169, "cracked_polished_blackstone_bricks") for q in (-1, 1)]; box(x - 1, f + 4, 169, x + 1, f + 4, 169, "polished_blackstone"); one(x, f + 4, 171, "soul_lantern", hanging=True)

def scales():
    """The room of the scales: doors that lie on three sides; the way on is the hollow altar in the middle. Here things begin to be wrong."""
    f, h, x1, x2, z1, z2 = LOW, 9, -12, 12, 174, 190; air(x1, f + 1, z1, x2, f + h, z2); box(x1, f, z1, x2, f, z2, "polished_blackstone_bricks"); painted(x1, z1, x2, z2, f, h); air(10, f + 1, 173, 12, f + 4, 174)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if N[x + XA, z + ZA, 50] > .8: one(x, f, z, "sculk")
            one(x, f + h + 1, z, "yellow_terracotta" if (abs(x) * 5 + z * 11) % 13 == 0 else "blue_terracotta" if N[x + XA, z + ZA, 90] < .6 else "black_concrete")
    for x in (-8, 8):
        for z in (178, 186): box(x, f + 1, z, x, f + h, z, "rock"); box(x - 1, f + h, z - 1, x + 1, f + h, z + 1, "gilded_blackstone"); e = 1 if x < 0 else -1; one(x + e, f + 4, z, "soul_lantern", hanging=False); one(x + e, f + 3, z, "polished_blackstone_brick_wall")
    for k in range(3): box(-3 + k, f + 1, z2 + 1 + k, 3 - k, f + 8 - k, z2 + 1 + k, ("gilded_blackstone", "polished_blackstone", "black_concrete")[k]); air(-2 + k, f + 1, z2 + 1 + k, 2 - k, f + 7 - k, z2 + 1 + k) if k < 2 else None      # south: a painted door
    air(-13, f + 1, 181, -14, f + 3, 182); air(-20, f + 1, 178, -15, f + 5, 185); box(-20, f, 178, -13, f, 185, "chiseled_stone_bricks"); painted(-20, 178, -15, 185, f, 5)      # west: a tomb full of what gnaws
    for x, z in ((-19, 179), (-17, 179), (-20, 182), (-20, 184), (-17, 185)): box(x, f + 1, z, x, f + 2, z, "infested_chiseled_stone_bricks")
    chest(-19, f + 1, 182, "tomb"); one(-16, f + 5, 180, "web")
    air(13, f + 1, 181, 20, f + 3, 182); box(13, f, 181, 20, f, 182, "polished_blackstone"); one(19, f + 1, 181, "bone_block", pillar_axis="x"); one(19, f + 1, 182, "skeleton_skull", facing_direction=1); eye(21, f + 2, 182, "west")      # east: a short way to nothing
    box(-3, f + 1, 179, 3, f + 1, 185, "polished_blackstone_brick_slab" if False else "polished_blackstone"); box(-2, f + 2, 180, 2, f + 2, 184, "gold_block"); air(-1, f + 2, 181, 1, f + 2, 183); one(-3, f + 1, 182, "polished_blackstone_slab"); [one(q, f + 1, 178, "polished_blackstone_slab") for q in range(-1, 2)]
    box(0, f + 3, 185, 0, f + 7, 185, "gilded_blackstone"); box(-4, f + 7, 185, 4, f + 7, 185, "gold_block")
    for q, d in ((-4, 4), (4, 5)): box(q, f + d + 1, 185, q, f + 6, 185, "iron_chain", pillar_axis="y"); one(q, f + d, 185, "gold_block")      # the scales: one pan hangs lower
    for q in range(f - 4, f + 2): air(0, q, 182, 0, q, 182); one(0, q, 182, "ladder", facing_direction=3); one(0, q, 181, "polished_blackstone") if q <= f else None
    for x, z, w in ((-5, 179, "south"), (5, 185, "north"), (-5, 185, "east"), (5, 179, "west")): box(x, f + 1, z, x, f + 1, z, "polished_blackstone"); eye(x, f + 2, z, w)
    live("minecraft:husk", -10, f + 1, 176); live("minecraft:husk", 10, f + 1, 188)

def gallery():
    """Under the altar a low passage creeps west; at its end the great gallery climbs back through the mountain to the hall of the coffin."""
    f = LOW - 5; air(-1, f + 1, 182, 1, f + 3, 184); box(-1, f, 182, 1, f, 184, "polished_blackstone"); [one(0, q, 182, "ladder", facing_direction=3) for q in (f + 1, f + 2, f + 3)]; [one(0, q, 181, "polished_blackstone") for q in (f + 1, f + 2, f + 3)]
    for x in range(-24, 0): lean = round(1.2 * math.sin(x * .5)); air(x, f + 1, 183 + lean - 1, x, f + 3, 183 + lean + 1); box(x, f, 183 + lean - 1, x, f, 183 + lean + 1, "blackstone" if N[x + XA, 183 + ZA, 9] < .5 else "sculk"); x % 8 == 0 and one(x, f + 4, 183 + lean, "shroomlight")
    air(-29, f + 1, 181, -23, f + 9, 206); box(-29, f, 181, -23, f, 206, "polished_blackstone"); box(-26, f + 1, 181, -23, f + 9, 197, "rock"); air(-26, f + 1, 181, -23, f + 4, 185); box(-29, f + 1, 181, -27, f + 9, 197, "rock"); air(-26, f + 1, 184, -24, f + 4, 200)
    for a in (-1, 1): one(-26 + a * 3, f + 3, 203, "soul_lantern", hanging=False); one(-26 + a * 3, f + 2, 203, "polished_blackstone"); one(-26 + a * 3, f + 1, 203, "polished_blackstone")
    # the gallery runs beside the low passage: x -34, from z 203 north
    air(-36, f + 1, 200, -29, f + 6, 204); box(-36, f, 200, -29, f, 204, "polished_blackstone"); n = HIGH - f; z0 = 199
    for k in range(1, n + 1):
        z = z0 - k + 1; y = f + k
        for q in range(0, 11): w = 2 - (q >= 4) - (q >= 8); air(-34 - w, y + q, z, -34 + w, y + q, z)
        for a in range(-2, 3): step(-34 + a, y, z, (0, -1), "polished_blackstone" if abs(a) == 2 else "red_sandstone"); one(-34 + a, y - 1, z, "smooth_red_sandstone")
        for a in (-3, 3):
            if k % 6 == 3: one(-34 + a, y + 3, z, "soul_lantern" if k < 24 else "shroomlight", **({"hanging": False} if k < 24 else {})); one(-34 + a, y + 2, z, "gilded_blackstone")
    z = z0 - n; air(-36, HIGH + 1, z - 4, 2, HIGH + 7, z); box(-36, HIGH, z - 4, 2, HIGH, z, "polished_blackstone")      # and a pillared way to the axis
    for x in range(-30, -3, 5): [box(x, HIGH + 1, q, x, HIGH + 7, q, "rock") for q in (z - 4, z)]; one(x, HIGH + 8, z - 2, "shroomlight" if x % 2 else "crying_obsidian")
    air(-3, HIGH + 1, z - 4, 3, HIGH + 11, z + 9); box(-3, HIGH, z - 4, 3, HIGH, z + 9, "polished_blackstone")
    return z

def coffin():
    """His hall: a pyramid hollowed out inside the mountain, under the pyramid on top of it. He stands in his coffin at the end, without a head; right before him the floor is torn open."""
    f, x0, z1, z2 = HIGH, 17, 164, 208; mid = (z1 + z2) / 2
    for h in range(1, 27):
        c = max(0, h - 10); wx, wz = x0 - c, (z2 - z1) / 2 - c * 1.25
        if wx < 0: break
        air(-wx, f + h, math.ceil(mid - wz), wx, f + h, math.floor(mid + wz))
        if h > 10:                                                                     # a gilt line on every third step of the vault, broken by what grows here
            for s in (-1, 1):
                for z in range(math.ceil(mid - wz), math.floor(mid + wz) + 1): t = "gilded_blackstone" if h % 3 == 0 else "polished_blackstone" if N[abs(s) + XA + h, z + ZA, h] < .62 else "sculk"; one(s * (wx + 1), f + h, z, t)
            for x in range(-wx, wx + 1): [one(x, f + h, q, "gilded_blackstone" if h % 3 == 0 else "polished_blackstone") for q in (math.ceil(mid - wz) - 1, math.floor(mid + wz) + 1)]
    painted(-x0, z1, x0, z2, f, 10); hz, rx, rz = 184, 8.4, 8
    for x in range(-x0, x0 + 1):
        for z in range(z1, z2 + 1):
            d = math.hypot(x / rx, (z - hz) / rz); v = N[abs(x) + XA, z + ZA, 5]; one(x, f, z, "polished_blackstone" if abs(x) <= 2 and z < hz else "gold_block" if abs(x) == 3 and z < hz - rz else "nether_wart_block" if d < 1.5 and v > .5 else "sculk" if d < 2.1 and v > .62 else "blackstone" if (x + z) % 2 else "polished_blackstone_bricks")
    for s in (-1, 1):
        for z in (168, 176, 184, 192, 200):
            box(s * 13, f + 1, z, s * 14, f + 10, z + 1, "rock"); box(s * 13, f + 1, z, s * 14, f + 1, z + 1, "gilded_blackstone"); box(s * 13, f + 10, z, s * 14, f + 10, z + 1, "gilded_blackstone"); one(s * 12, f + 5, z, "shroomlight"); one(s * 12, f + 4, z, "polished_blackstone_brick_wall")
    # the coffin on its steps
    for k in range(3): box(-9 + 2 * k, f + 1 + k, 198 + 2 * k, 9 - 2 * k, f + 1 + k, z2, "polished_blackstone"); [one(x, f + 1 + k, 197 + 2 * k, "polished_blackstone_slab") for x in range(-3, 4)]
    y = f + 4
    for h in range(15):
        w = 3 + (h > 2) + (h > 5) - (h > 11) - (h > 12); 
        for x in range(-w, w + 1): box(x, y + h, 205, x, y + h, 208, "gold_block" if abs(x) == w or h in (0, 14) else "black_concrete"); None if abs(x) == w or h in (0, 14) else air(x, y + h, 205, x, y + h, 206)
        if h in (4, 9): one(-w, y + h, 204, "lapis_block"); one(w, y + h, 204, "lapis_block")
    for h in range(1, 10):                                                              # wrapped, arms crossed, and above the shoulders nothing
        w = 1 if h < 3 else 2 if h > 6 else 1; box(-w, y + h, 206, w, y + h, 206, "bone_block" if h % 3 else "white_terracotta")
    box(-1, y + 7, 205, 1, y + 7, 205, "gold_block"); one(0, y + 10, 206, "crying_obsidian")
    for s in (-1, 1):
        box(s * 8, f + 1, 203, s * 8, f + 8, 203, "polished_blackstone_bricks"); one(s * 8, f + 9, 203, "shroomlight"); [chest(s * 15, f + 1, q, l) for q, l in ((203, "treasure"), (206, "treasure" if s < 0 else "bones"))]
        for _ in range(26):
            x, z = s * R.randint(11, 16), R.randint(203, 207); q = f + 1 + (R.random() < .3 and solid(x, f + 1, z))
            if abs(x) != 14 and [x, z] not in [[c[0], c[2]] for c in chests] and not solid(x, q, z) and (abs(x) > 11 or z > 205) and not any(abs(c[0] - x) + abs(c[2] - z) == 1 for c in chests): one(x, q, z, R.choice(["raw_gold_block", "yellow_terracotta", "gold_block", "bone_block"]))
    # the hole: a stair of bones from its near edge down under his feet, to a gate that is shut
    n = HIGH - (HELL[1] - 1); zs = hz - 6; prof = {}
    for z in range(int(hz - rz) - 1, zs + n + 1):
        k = max(0, min(n, z - zs + 1)); prof[z] = f - k
        for x in range(-9, 10):
            d = math.hypot(x / rx, (z - hz) / rz) + .22 * (N[abs(x) + XA, z + ZA, 60] - .5)
            for y in range(f - k + 1 - (0 if abs(x) <= 2 else 1 if d < 1 and k > 3 else 0), f + 1):
                throat = abs(x) <= 3.4 and y - (f - k) <= 6 + 1.5 * math.sin(z)
                if d < 1 and z >= zs or throat and z > hz: grid[x + XA, z + ZA, y] = 1
    for z, y in prof.items():
        if z < zs: continue
        for x in range(-2, 3): one(x, y, z, "bone_block" if abs(x) < 2 else "nether_wart_block"); step(x, y + 1, z, (0, -1), "polished_blackstone") if False else None
        if (z - zs) % 4 == 1 and y + 3 < HIGH:
            for s in (-1, 1): one(s * next(a for a in range(3, 16) if solid(s * a, y + 3, z)), y + 3, z, "shroomlight")
    z = zs + n; f2 = HELL[1] - 1; air(-4, f2 + 1, z, 4, f2 + 9, HELL[2] + 1); box(-4, f2, z, 4, f2, HELL[2] + 1, "polished_blackstone")
    for x in range(-4, 5):
        for q in range(1, 10): one(x, f2 + q, HELL[2] + 2, "obsidian" if abs(x) == 4 or q == 9 else "crying_obsidian" if (abs(x) + q * 2) % 5 == 0 else "blackstone"); one(x, f2 + q, HELL[2] + 3, "obsidian")
    air(-2, f2 + 1, HELL[2] + 2, 2, f2 + 6, HELL[2] + 3); box(-2, f2, HELL[2] + 2, 2, f2, HELL[2] + 3, "polished_blackstone")      # open since 2.77.0: mars_hell.py begins behind it
    for x, q in ((0, 8), (-2, 7), (2, 7), (-3, 5), (3, 5)): one(x, f2 + q, HELL[2] + 2, "shroomlight")

# ---------------- the aliens' camp: they found it open and moved in ----------------
def camp():
    y = FLOOR; W, H = "iron_block", "verdant_froglight"
    air(32, y + 1, 24, 35, y + 3, 26); box(32, y, 24, 35, y, 26, "smooth_stone"); box(32, y + 4, 24, 32, y + 4, 26, W); [box(32, y + 1, z, 32, y + 4, z, W) for z in (23, 27)]
    def room(x1, z1, x2, z2, high=5):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                low = x in (x1, x2) or z in (z1, z2); h = high - (1 if low and N[x + XA, z + ZA, 70] > .45 else 0); air(x, y + 1, z, x, y + h, z); one(x, y, z, "smooth_stone" if (x // 2 + z // 2) % 3 else "polished_andesite")
        for x in range(x1 + 2, x2, 5): one(x, y + high + 1, (z1 + z2) // 2, H)
        for x, z in ((x1, z1), (x1, z2), (x2, z1), (x2, z2)): box(x, y + 1, z, x, y + high, z, W)
    room(36, 22, 57, 28)                                                               # the spine: a corridor, cable along the roof
    for x in range(36, 58): one(x, y + 5, 22, "iron_chain", pillar_axis="x")
    # prison, north: three cells each side of a short passage
    air(46, y + 1, 9, 48, y + 4, 21); box(46, y, 9, 48, y, 21, "smooth_stone"); one(47, y + 5, 12, H); one(47, y + 5, 18, H)
    for z in (9, 13, 17):
        for x1, x2, bars in ((49, 53, 49), (41, 45, 45)):
            air(x1, y + 1, z, x2, y + 3, z + 2); box(x1, y, z, x2, y, z + 2, "cobbled_deepslate"); box(bars, y + 1, z, bars, y + 3, z + 2, "iron_bars"); box(bars, y + 1, z + 1, bars, y + 2, z + 1, "gravel"); far = x2 if bars == x1 else x1
            one(far, y + 1, z, "brown_wool"); one(far, y + 1, z + 2, "cauldron", cauldron_liquid="water", fill_level=0) if z != 13 else one(far, y + 1, z + 2, "bone_block", pillar_axis="z")
    chest(46, y + 1, 21, "guard")
    # bunks, mess and store south of the corridor; hatchery and workshop at the end
    room(37, 30, 43, 36); air(40, y + 1, 29, 41, y + 3, 29); [box(x, y + q, 35, x, y + q, 36, "red_wool") for x in (37, 39, 41, 43) for q in (1, 3)]
    room(46, 30, 53, 37); air(49, y + 1, 29, 50, y + 3, 29); box(48, y + 1, 33, 51, y + 1, 34, "smooth_stone_slab"); chest(46, y + 1, 36, "food"); chest(46, y + 1, 34, "food"); chest(53, y + 1, 36, "store"); chest(53, y + 1, 34, "store"); one(52, y + 1, 37, "furnace")
    room(56, 9, 61, 19); air(56, y + 1, 20, 57, y + 3, 21); box(56, y, 20, 57, y, 21, "smooth_stone")
    for x, z in ((57, 11), (59, 13), (60, 10), (58, 16), (60, 17)): one(x, y + 1, z, "slime"); one(x, y + 2, z, H)
    room(56, 30, 61, 37); air(56, y + 1, 29, 57, y + 3, 29); [one(x, y + 1, 37, t) for x, t in ((57, "smithing_table"), (58, "crafting_table"), (59, "blast_furnace"), (60, "redstone_block"))]; chest(61, y + 1, 35, "lasers")
    for x in (56, 57): box(x, y, 29, x, y, 29, "smooth_stone")
    for k, x, z in (("dome", 47, 24), ("dome", 47, 15), ("gun", 40, 25), ("cat", 58, 14), ("dome", 40, 32), ("cat", 50, 32), ("gun", 58, 33)): live("qol:alien_" + k, x, y + 1, z)

def mines():
    """The aliens' diggings, in the wall under their own town: three floors round one stair, entered from the foot of the bridge."""
    global OLD
    y, m = FLOOR, CX
    air(-2, y + 1, 1, 2, y + 4, 38); box(-2, y, 1, 2, y, 38, "oak_planks")
    for z in range(4, 38, 6): box(-2, y + 1, z, -2, y + 3, z, "oak_fence"); box(2, y + 1, z, 2, y + 3, z, "oak_fence"); box(-2, y + 4, z, 2, y + 4, z, "stripped_oak_log", pillar_axis="x"); one(0, y + 5, z, "ochre_froglight", pillar_axis="y")
    for z in range(2, 47): one(0, y + 1, z, "rail", rail_direction=0) if N[XA, z + ZA, 9] < .85 else None
    MINE.append(1)
    for fy in (y - 12, y, y + 12):
        for x in (m - 20, m, m + 18):
            for z in range(113, 139):
                h = 3 + (N[x + XA, z + ZA, fy] > .5); air(x, fy + 1, z, x + 2, fy + h, z); box(x, fy, z, x + 2, fy, z, "oak_planks" if (x + z) % 5 else "coarse_dirt"); one(x + 1, fy + 1, z, "rail", rail_direction=0) if z < 138 and N[x + XA, z + ZA, 3] < .8 else None
            for z in range(116, 137, 5): box(x, fy + 4, z, x + 2, fy + 4, z, "stripped_oak_log", pillar_axis="x"); box(x, fy + 1, z, x, fy + 3, z, "oak_fence"); one(x, fy + 4, z + 1, "ochre_froglight", pillar_axis="y")
        for z in (113, 126, 137): air(m - 20, fy + 1, z, m + 20, fy + 3, z + 1); box(m - 20, fy, z, m + 20, fy, z + 1, "oak_planks")
        for x, z, ore in ((-17, 120, "iron_ore"), (-6, 131, "gold_ore"), (8, 119, "redstone_ore"), (14, 133, "emerald_ore"), (-12, 133, "iron_ore"), (5, 140, "diamond_ore")): box(m + x, fy + 1, z, m + x + 1, fy + 2, z + 1, ore)
        for x, z in ((-13, 126), (9, 137), (-2, 113)): box(m + x, fy + 1, z, m + x + 1, fy + 2, z + 1, "qol:coltan_ore")
        chest(m - 19, fy + 1, 138, "mine"); chest(m + 19, fy + 1, 114, "mine"); live("qol:alien_dome", m + 4, fy + 1, 126)
    for i in range(1, 13):
        air(m + 8, y + i + 1, 112 + i, m + 10, y + i + 4, 112 + i); box(m + 8, y + i, 112 + i, m + 10, y + i, 112 + i, "oak_planks"); air(m - 11, y - i + 1, 112 + i, m - 9, y - i + 4, 112 + i); box(m - 11, y - i, 112 + i, m - 9, y - i, 112 + i, "oak_planks")
    box(m + 3, y + 12, 125, m + 10, y + 12, 127, "oak_planks"); air(m + 3, y + 13, 125, m + 10, y + 15, 127); box(m - 18, y - 12, 125, m - 9, y - 12, 127, "oak_planks"); air(m - 18, y - 11, 125, m - 9, y - 9, 127)

    MINE.clear()

def master():
    global N
    names[:], states[:] = ["", "air"], [None, {}]; [v.clear() for v in (chests, spawns, sites, houses, MINE)]; R.seed(1890); load(); N = smooth_noise(41, 5, (NX, NZ, NY))
    descent_steps(); mines(); bridge(); terrace(); monuments()
    with old(): front(); great_hall(); camp()
    down(); scales(); gallery(); coffin(); mesa(); town()
    sites.update(stairs=[0, 122, 35], hall=[0, FLOOR + 1, 128], cell=list(CELL), mines=[1, FLOOR + 1, -4], coffin=[0, HIGH + 1, 170], gate=[0, HELL[1], HELL[2] - 2], court=[0, FLOOR + 1, 90])
    return grid

# ---------------- proofs ----------------
SOFT = ("ladder", "rail", "stone_pressure_plate", "soul_lantern", "web", "skeleton_skull", "red_carpet", "candle", "iron_chain")
def walk(start, open_gravel=True):
    full = np.where(grid > 0, grid, ground); base = [n.split("{")[0] for n in names]; go = np.array([b in ("air",) + SOFT or (open_gravel and b == "gravel") for b in base]); lad = np.array([b == "ladder" for b in base]); bad = np.array([b in ("iron_bars",) for b in base])
    P, L = go[full], lad[full]; F = ~P & ~bad[full]; x, y, z = start; s = (x + XA, z + ZA, y); assert P[s] and F[s[0], s[1], y - 1], ("start blocked", start, now(x, y, z), now(x, y - 1, z)); seen = np.zeros(full.shape, bool); seen[s] = True; q = deque([s])
    while q:
        a, b, c = q.popleft()
        nxt = [(a + dx, b + dz, c + dy) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) for dy in (-1, 0, 1)] + ([(a, b, c + 1), (a, b, c - 1)] if L[a, b, c] or L[a, b, c - 1] else [])
        for n in nxt:
            i, j, k = n
            if not (0 <= i < NX and 0 <= j < NZ and 1 < k < NY - 2) or seen[n] or not P[n] or not P[i, j, k + 1] or not (F[i, j, k - 1] or L[n] or L[i, j, k - 1]) or k > c and not P[a, b, c + 2] or k < c and not P[i, j, c + 1]: continue
            seen[n] = True; q.append(n)
    return seen
def check():
    h = int(heights[XA, ZA]); seen = walk((0, h + 1, 0)); at = lambda p: seen[p[0] + XA, p[2] + ZA, p[1]]
    for k, p in sites.items(): assert at(p), ("cannot be walked to", k, p, now(*p), now(p[0], p[1] - 1, p[2]))
    for q in houses: assert at(q["plate"]), ("no way to the house", q)
    lost = [c for c in chests if not any(seen[c[0] + a + XA, c[2] + b + ZA, c[1] + d] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)) for d in (-1, 0, 1))]; assert not lost, lost
    for s in spawns: assert not solid(int(s[1] - .5), s[2], int(s[3] - .5)) and solid(int(s[1] - .5), s[2] - 1, int(s[3] - .5)), ("stands in something", s, now(int(s[1] - .5), s[2], int(s[3] - .5)))
    shut = walk((0, h + 1, 0), False); s = lambda k: shut[sites[k][0] + XA, sites[k][2] + ZA, sites[k][1]]; assert not s("coffin") and not s("gate") and s("hall"), "the gravel must be the only way on"
    cell = walk(CELL, False); assert cell.sum() < 40, ("the cell is open", cell.sum())
    from_cell = walk(CELL); assert from_cell[XA, ZA, h + 1], "from the cell there is no way home"
    full = np.where(grid > 0, grid, ground); court = full[:, FZ - 34 + ZA:FZ + ZA, FLOOR + 1:FLOOR + 40] > 1; half = court[XA - 46:XA + 47]; odd = int((half != half[::-1]).sum()); assert odd < 40, ("the court is not the same on both sides", odd)
    return dict(cells=int(seen.sum()), chests=len(chests), houses=len(houses), spawns=len(spawns), blocks=int((grid > 1).sum()), cut=int((grid == 1).sum()))

def emit():
    master(); proof = check(); pieces = []
    base = [n.split("{")[0] for n in names]
    for i in range(0, NX, 16):
        for j in range(0, NZ, 16):
            part = grid[i:i + 16, j:j + 16]; ys = np.nonzero(part.any((0, 1)))[0]
            if not len(ys): continue
            lo, hi = int(ys[0]), int(ys[-1]) + 1; arr = part[:, :, lo:hi].transpose(0, 2, 1); used = sorted(int(v) for v in np.unique(arr) if v); lut = np.full(256, -1, "<i4")
            for k, v in enumerate(used): lut[v] = k
            blocks = [G.block(base[v] if ":" in base[v] else "minecraft:" + base[v], **states[v]) for v in used]; name = f"tomb_{i // 16}_{j // 16}"
            G.write(f"structures/qol/{name}.mcstructure", G.structure(lut[arr], blocks)); pieces.append([i // 16, j // 16, lo])
    dump = lambda v: json.dumps(v, separators=(",", ":"))
    G.write("scripts/mars_tomb_data.js", "// GENERATED by mars_tomb.py. Do not edit by hand. Cells are dx, dz from the landing pad; y as in the world.\n"
            f"export const CORNER = [{-XA}, {-ZA}];   // the first piece's corner\nexport const PIECES = {dump(pieces)};   // [chunk x, chunk z from the corner, lowest y]: structure qol:tomb_x_z\nexport const CHESTS = {dump(chests)};\nexport const SPAWNS = {dump(spawns)};\nexport const SITES = {dump(sites)};\nexport const CELL = {dump(CELL)};\nexport const LEDGE = {FLOOR};\nexport const HOUSES = {dump(houses)};   // the town at the landing: door, doormat, bed, where he stands, kind\nexport const GROUND = {dump([[x, z, high(x, z)] for x in range(-70, 71, 28) for z in range(-20, 221, 40)])};   // some heights of the ground it was made for: [dx, dz, y]\nexport const HELL = {dump(HELL)};   // before the sealed gate\n", "w")
    print("tomb:", len(pieces), "pieces,", proof)

if __name__ == "__main__":
    master(); np.savez_compressed(sys.argv[1], grid=np.where(grid > 0, grid, ground), names=np.array(names)) if len(sys.argv) > 1 else None; print(check())
