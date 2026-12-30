#!/usr/bin/env python3
"""The temple of the black pharaoh on Mars (T40.6), carved out of the living canyon wall. Python + numpy + node (the ground comes from the game's own marsgeo.js).
Cells are dx, dz from the landing pad and y as in the world. Everything cut away is air, so the coloured layers of the cliff run on over columns and statues; only what is added is a block.
babel_gen.py calls emit(): one small structure per chunk (scripts/mars.js places it when the ground of that chunk is there) and scripts/mars_tomb_data.js.
python3 mars_tomb.py [grid.npz]   builds it and runs the proofs. Pictures: python3 tools/tomb_view.py OUTDIR"""
import json, math, os, random, subprocess, sys, tempfile
from collections import deque
import numpy as np
import babel_gen as G
from babel_tower import smooth_noise

HERE = os.path.dirname(os.path.abspath(__file__))
XA, ZA, NX, NZ, NY = 64, 81, 128, 224, 176              # index = dx + 64, dz + 81 (both on chunk borders), y
CX, FRONT, FLOOR = 18, 40, 57                           # the axis of the temple, the plane its front was cut back to, the floor of forecourt and great hall
HX, HZ, DEEP = 18, -2, 8                                # the hall at the bottom: its middle and its floor
CELL = (50, 58, 14)                                     # where the abducted wake up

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

def rng(a, b): return (min(a, b), max(a, b))
def box(x1, y1, z1, x2, y2, z2, t, **st):
    (x1, x2), (y1, y2), (z1, z2) = rng(x1, x2), rng(y1, y2), rng(z1, z2); s = (slice(max(0, x1 + XA), x2 + XA + 1), slice(max(0, z1 + ZA), z2 + ZA + 1), slice(max(1, y1), y2 + 1))
    grid[s] = rock[s] if t == "rock" else ident(t, **st)
def air(*a): box(*a, "air")
def one(x, y, z, t, **st): box(x, y, z, x, y, z, t, **st)
def now(x, y, z):
    v = grid[x + XA, z + ZA, y]; return names[v or ground[x + XA, z + ZA, y]]
def solid(x, y, z): return now(x, y, z) != "air"
chests, spawns, sites, N = [], [], {}, None
def chest(x, y, z, loot): air(x, y, z, x, y, z); chests.append([x, y, z, loot])
def live(kind, x, y, z): spawns.append([kind, x + .5, y, z + .5])
STAIR = {(1, 0): 0, (-1, 0): 1, (0, 1): 2, (0, -1): 3}
def step(x, y, z, up, kind="red_sandstone"): one(x, y, z, kind + "_stairs", weirdo_direction=STAIR[up], upside_down_bit=False)
R = random.Random(1890)

# ---------------- from the landing down to the ledge ----------------
def gorge():
    """A slot cut from the surface: three narrow runs side by side, open to the sky, walls that lean and swell."""
    runs = [(-20, 4, 22, 1), (-14, 22, -6, -1), (-8, -6, 34, 1)]; y = int(heights[-20 + XA, 4 + ZA]) - 1; path = []
    for lane, a, b, d in runs:
        for z in range(a, b + d, d):
            if (z - a) * d >= 2 and y > FLOOR and (b - z) * d >= 2: y -= 1; path.append((lane, y, z, d))
            else: path.append((lane, y, z, 0))
    drop = y - FLOOR; assert 0 <= drop <= 2, drop
    for lane, y, z, d in path:
        for q in range(y + 1, 160):
            h = q - y; w = 1.6 + .9 * N[lane + XA, z + ZA, min(q, NY - 1)] + (.5 if h > 40 else 0); off = 1.3 * math.sin(q / 13 + z / 9 + lane)* min(1, h / 14)
            for x in range(lane - 3, lane + 4):
                if abs(x - lane - off) <= w or (h <= 4 and abs(x - lane) <= 1): air(x, q, z, x, q, z)
        for x in range(lane - 2, lane + 3):
            if d and abs(x - lane) <= 1: step(x, y + 1, z, (0, -d)); one(x, y, z, "smooth_red_sandstone")
            elif abs(x - lane) <= 1 or not solid(x, y, z): one(x, y, z, "smooth_red_sandstone")
        if z % 9 == 0: one(lane + (2 if lane != -8 else -2), y + 3, z, "air"); one(lane + (2 if lane != -8 else -2), y + 2, z, "polished_blackstone"); one(lane + (2 if lane != -8 else -2), y + 3, z, "soul_lantern", hanging=False)
    ends = {lane: [p[1] for p in path if p[0] == lane] for lane, *_ in runs}
    for (l1, _, z, _), (l2, *_r) in zip(runs, runs[1:]):                               # the turns: a small platform, the fin between two runs cut through
        y = ends[l1][-1]
        for q in range(y + 1, y + 7): air(l1 - 1, q, z - 1, l2 + 1, q, z + 1)
        box(l1 - 1, y, z - 1, l2 + 1, y, z + 1, "smooth_red_sandstone")
    y = ends[-20][-1]                                                                  # a window over the canyon at the first turn
    for q in range(y + 1, y + 5): air(-34, q, 21, -22, q, 23)
    box(-26, y, 21, -22, y, 23, "smooth_red_sandstone")
    y = ends[-8][-1]; air(-10, y + 1, 34, -6, y + 6, 46); box(-10, FLOOR - 1, 34, -6, FLOOR, 46, "smooth_red_sandstone")
    if y > FLOOR:
        for k in range(y - FLOOR): air(-10, FLOOR + 1, 36 + k, -6, y + 5, 46); [step(x, y - k, 35 + k, (0, -1)) for x in range(-9, -6)]
    top = int(heights[-20 + XA, 4 + ZA])                                               # two pylons where it begins, a paved way from the pad
    for sx in (-1, 1):
        px = -20 + sx * 5
        for q in range(-3, 13):
            w = 2 if q < 7 else 1; box(px - w, top + q, 3 - w, px + w, top + q, 3 + w, "polished_blackstone_bricks" if (q + px) % 5 else "cracked_polished_blackstone_bricks")
        box(px - 2, top + 13, 1, px + 2, top + 13, 5, "polished_blackstone"); one(px, top + 5, 0, "shroomlight")
    air(-22, top, 0, -18, top + 9, 4)
    for x in range(-17, 1):
        z0 = round(1 + (x / -20) * 1)
        for z in range(z0 - 2, z0 + 3):
            h = int(heights[x + XA, z + ZA])
            if N[x + XA, z + ZA, 30] > .3: one(x, h, z, "cut_red_sandstone" if (x + z) % 4 else "polished_blackstone")
    return path

def guardians():
    """On the rim, facing the landing: two obelisks, two lying beasts with the pharaoh's empty face."""
    for x in (-10, 9):
        h = int(heights[x + XA, 15 + ZA]); box(x - 2, h - 5, 13, x + 2, h + 1, 17, "polished_blackstone_bricks")
        for q in range(2, 18): w = 1; box(x - w, h + q, 15 - w, x + w, h + q, 15 + w, "blackstone" if (q + x) % 3 else "gilded_blackstone")
        one(x, h + 18, 15, "gold_block"); one(x, h + 19, 15, "lightning_rod") if x < 0 else None
    for x, sg in ((-16, 1), (16, -1)):
        h = int(min(heights[x + XA - 3:x + XA + 4, 4 + ZA:17 + ZA].ravel())); box(x - 3, h - 3, 4, x + 3, h + 2, 18, "cut_red_sandstone")
        box(x - 2, h + 3, 9, x + 2, h + 5, 17, "smooth_red_sandstone"); box(x - 1, h + 6, 10, x + 1, h + 6, 16, "smooth_red_sandstone")
        for s in (-2, 2): box(x + s, h + 3, 4, x + s, h + 3, 8, "smooth_red_sandstone"); box(x + s, h + 3, 15, x + s, h + 4, 18, "smooth_red_sandstone")
        head(x, h + 6, 8, 2, "smooth_red_sandstone", -1)

def head(x, y, z, r, stone, face):
    """A head in a royal headcloth, r blocks to each side, looking along z * face: no features, only holes, all on one side."""
    box(x - r, y, z - 1, x + r, y + 2 * r, z + 1, stone)
    for q in range(0, 2 * r + 2):
        w = r + (2 if q < r else 1 if q < 2 * r else 0); box(x - w, y + q - 1, z - face, x + w, y + q - 1, z - 2 * face, "gilded_blackstone" if q % 2 else "blackstone")
    box(x - r + 1, y, z + face, x + r - 1, y + 2 * r - 1, z + face, "blackstone")
    for i, (a, b) in enumerate([(0, 1.5), (1, 2), (0, .7), (1, 1.1), (-.7, 1.6), (1, .4)][:3 if r < 3 else 6]):
        if r >= 3 or i < 2: one(x + round(a * (r - 1)), y + round(b * (r - 1)), z + face, "shroomlight" if i % 2 == 0 else "crying_obsidian")
    one(x, y + 2 * r + 1, z + face * 0, "gold_block"); one(x, y + 2 * r, z + face, "gold_block")

# ---------------- the front ----------------
def alcove():
    """The cliff cut back to the plane of the front, under an overhang of natural rock."""
    for x in range(-7, 45):
        for z in range(FRONT + 1, 75):
            u = abs(x - CX) / 26; roof = 127 - 15 * u ** 3 - 5 * N[x + XA, z + ZA, 110] + (z - FRONT) * .35; side = 25 + 1.5 * N[x + XA, z + ZA, 80]
            if abs(x - CX) > side: continue
            for y in range(FLOOR + 1, NY):
                if y <= roof and y > FLOOR: grid[x + XA, z + ZA, y] = 1
    for x in range(-11, 46):                                                           # the forecourt, and a broken edge over the canyon
        edge = 53 + int(5 * N[x + XA, 60 + ZA, 57]) - (2 if x < -7 else 0)
        for z in range(FRONT + 1, 62):
            h = heights[x + XA, z + ZA]; mine = z <= edge + (6 if 3 <= x <= 17 else 0) or 15 <= x <= 21 and z <= 57
            if not mine or x < -7 and z < 44: continue
            for y in range(max(1, int(h) - 1), FLOOR):
                if h < FLOOR and FLOOR - y <= 3 + (edge - z) * 2.2 + 3 * N[x + XA, z + ZA, y]: box(x, y, z, x, y, z, "rock")
            v = N[x + XA, z + ZA, 20]; one(x, FLOOR, z, "red_sand" if v > .72 else "red_sandstone" if v > .55 else "cut_red_sandstone" if (x // 3 + z // 3) % 2 else "smooth_red_sandstone"); one(x, FLOOR - 1, z, "smooth_red_sandstone")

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
            if x > 33 and N[x + XA, FRONT + ZA, y] > .48: continue
            out = 1 + (y >= 101) + (y >= 102); box(x, y, FRONT, x, y, FRONT + out, t)
        if x % 3 == 0 and x <= 33: one(x, 98, FRONT + 2, "gold_block" if x != CX else "shroomlight"); one(x, 99, FRONT + 2, "gilded_blackstone")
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
    for a in (0, 9, 27, 36): colossus(a, fallen=a == 9)

def colossus(x, fallen):
    """A seated king 36 high, cut from the cliff itself (his body keeps the layers of the rock)."""
    y, z = FLOOR + 1, FRONT; body = "rock"
    def part(x1, y1, z1, x2, y2, z2, t=body): box(x + x1, y + y1, z + z1, x + x2, y + y2, z + z2, t)
    part(-4, 0, 0, 4, 2, 9, "cut_red_sandstone"); part(-4, 3, -1, 4, 13, 2)             # base, throne
    for s in (-3, 1):
        part(s, 3, 6, s + 2, 13, 8); part(s, 3, 8, s + 2, 4, 9); part(s, 11, 2, s + 2, 13, 7)      # shin, foot, thigh
    if N[x + XA, 45 + ZA, 60] > .5: air(x + 1, y + 3, z + 9, x + 3, y + 3, z + 9)
    high = 18 if fallen else 25
    part(-3, 14, -1, 3, high, 2)
    if not fallen:
        for s in (-4, 4): part(s, 15, 0, s, 24, 2); part(s, 14, 2, s, 15, 6)
        part(-3, 26, -1, 3, 26, 2, "gilded_blackstone"); part(-1, 27, 0, 1, 27, 1); head(x, y + 28, z + 1, 3, "blackstone", 1)
        part(-1, 14, 3, 1, 14, 5, "gold_block") if x == 27 else None
    else:
        for a in range(-3, 4):
            for c in range(-1, 3): air(x + a, y + 18 - (a + c) % 3, z + c, x + a, y + 19, z + c)
        # his upper half lies in the court, head to the canyon
        for q in range(0, 10): w = 3 if q < 7 else 1; box(x + 1 - w, y, z + 13 + q // 2, x + 1 + w, y + 3 - (q > 6), z + 13 + q // 2, body)
        hx, hz = 13, 57; box(hx - 3, y, hz - 3, hx + 3, y + 4, hz + 2, "blackstone"); box(hx - 4, y, hz - 4, hx + 4, y + 3, hz - 4, "gilded_blackstone"); box(hx - 2, y + 5, hz - 2, hx + 2, y + 5, hz + 1, "blackstone")
        for a, c in ((1, 0), (2, -1), (0, -1)): one(hx + a, y + 5, hz + c, "crying_obsidian")
        for _ in range(60):
            a, c = x + R.randint(-6, 9), z + R.randint(12, 17)
            if not solid(a, y, c) and not (CX - 3 <= a <= CX + 3): one(a, y, c, R.choice(["red_sandstone", "red_sandstone_slab", "smooth_red_sandstone_slab", "cobbled_deepslate"]))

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
            x = CX + a; broken = (a, z) in ((-9, 27), (9, 17)); h = 5 if broken else 15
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
    sites["hall"] = [CX, FLOOR + 1, 30]

def descent():
    """Behind the hall's east corner a corridor goes down as if it were the way: it ends in a treasure room with a surprise. Half way, a patch of loose gravel in the west wall."""
    x, y = 27, FLOOR; air(x - 1, y + 1, 11, x + 1, y + 4, 13); box(x - 1, y, 11, x + 1, y, 13, "cut_red_sandstone")
    for k in range(17):
        z = 10 - k; fl = y - 1 - k; air(x - 1, fl + 1, z, x + 1, fl + 5, z)
        for a in (-1, 0, 1): step(x + a, fl + 1, z, (0, 1)); one(x + a, fl, z, "smooth_red_sandstone")
        air(x - 1, fl + 2, z, x + 1, fl + 6, z)
        if k % 5 == 2: one(x + 2, fl + 4, z, "soul_lantern", hanging=False); one(x + 2, fl + 3, z, "polished_blackstone"); eye(x + 2, fl + 5, z, "west" if k == 7 else "north" if k < 7 else "south")
    b = y - 17                                                                          # y 39: the unfinished room
    for px in range(21, 36):
        for pz in range(-19, -6):
            if ((px - 28) / 7.4) ** 2 + ((pz + 13) / 6.4) ** 2 <= 1:
                h = 4 + int(3 * N[px + XA, pz + ZA, 42]); air(px, b + 1, pz, px, b + h, pz); one(px, b, pz, "red_sandstone")
    air(26, b + 1, -8, 28, b + 5, -7)
    box(25, b + 1, -16, 31, b + 1, -15, "polished_blackstone"); 
    for px in (26, 28, 30): chest(px, b + 2, -16, "decoy")
    for px in range(26, 31):
        one(px, b, -13, "cut_red_sandstone"); one(px, b - 1, -13, "tnt", explode_bit=False)
        if px % 2 == 0: one(px, b + 1, -13, "stone_pressure_plate", redstone_signal=0)
    live("minecraft:husk", 24, b + 1, -12); live("minecraft:husk", 32, b + 1, -12)
    # the real way: loose gravel in the wall, and a flat passage behind it
    fl = y - 1 - 7; z = 3
    air(18, fl, z - 1, 24, fl + 3, z + 1); box(18, fl - 1, z - 1, 24, fl - 1, z + 1, "polished_blackstone"); box(25, fl + 1, z, 25, fl + 3, z, "gravel"); box(25, fl, z, 25, fl, z, "red_sandstone")
    for q in (fl + 1, fl + 2): one(25, q, z - 1, "cracked_polished_blackstone_bricks"); one(25, q, z + 1, "cracked_polished_blackstone_bricks")
    one(24, fl + 3, z, "soul_lantern", hanging=True)
    return fl - 1

def judgement(y):
    """The room of the scales: four doors, three of them lies; the way on is inside the coffin. Here things begin to be wrong."""
    x1, x2, z1, z2 = 4, 20, -13, 1; y0 = y - 2; high = 8                                    # floor y 46
    air(x1, y0 + 1, z1, x2, y0 + high, z2); box(x1, y0, z1, x2, y0, z2, "polished_blackstone_bricks"); painted(x1, z1, x2, z2, y0, high)
    air(17, y0 + 1, 0, 19, y0 + 6, 4); 
    for k in range(2): [step(a, y0 + 2 - k, 2 - k, (0, 1), "polished_blackstone_brick") for a in (17, 18, 19)]; box(17, y0 + 1, 3, 19, y0 + 2 - 0, 4, "polished_blackstone_bricks")
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if N[x + XA, z + ZA, 50] > .8: one(x, y0, z, "sculk")
            one(x, y0 + high + 1, z, "yellow_terracotta" if (x * 5 + z * 11) % 13 == 0 else "blue_terracotta" if N[x + XA, z + ZA, 90] < .6 else "black_concrete")
    for x, z in ((7, -10), (17, -10), (7, -2)): box(x, y0 + 1, z, x, y0 + high, z, "rock"); box(x - 1, y0 + high, z - 1, x + 1, y0 + high, z + 1, "gilded_blackstone"); one(x + 1, y0 + 4, z, "soul_lantern", hanging=False); one(x + 1, y0 + 3, z, "polished_blackstone_brick_wall")
    # doors: north a painted one, west a tomb full of what gnaws, south-west a short way to nothing
    for k in range(3): box(10 - k + 1, y0 + 1, z1 - 1 - k, 14 + k - 1, y0 + 6 - k, z1 - 1 - k, ("gilded_blackstone", "polished_blackstone", "black_concrete")[k]); air(11, y0 + 1, z1 - 1 - k, 13, y0 + 5 - k, z1 - 1 - k) if k < 2 else None
    air(3, y0 + 1, -9, 1, y0 + 3, -8); air(-6, y0 + 1, -12, 0, y0 + 5, -5); box(-6, y0, -12, 0, y0, -5, "chiseled_stone_bricks"); painted(-6, -12, 0, -5, y0, 5)
    for x, z in ((-5, -11), (-3, -11), (-1, -11), (-6, -8), (-6, -6), (-3, -5)): box(x, y0 + 1, z, x, y0 + 2, z, "infested_chiseled_stone_bricks")
    chest(-5, y0 + 1, -8, "tomb"); one(-2, y0 + 5, -7, "web"); one(-6, y0 + 4, -12, "web")
    air(3, y0 + 1, -2, -5, y0 + 3, -1); box(3, y0, -2, -5, y0, -1, "polished_blackstone"); box(-6, y0 + 1, -2, -6, y0 + 3, -1, "polished_blackstone"); one(-5, y0 + 1, -2, "bone_block", pillar_axis="x"); one(-5, y0 + 1, -1, "skeleton_skull", facing_direction=1); eye(-6, y0 + 2, -1, "east")
    # the coffin
    box(10, y0 + 1, -8, 14, y0 + 2, -4, "polished_blackstone"); box(11, y0 + 1, -7, 13, y0 + 2, -5, "gold_block"); air(12, y0 - 9, -6, 12, y0 + 2, -6); box(10, y0 + 3, -8, 11, y0 + 3, -4, "polished_blackstone_slab"); one(14, y0 + 1, -9, "polished_blackstone_slab"); one(15, y0 + 1, -6, "polished_blackstone_slab")
    for q in range(y0 - 9, y0 + 3): one(12, q, -6, "ladder", facing_direction=3); one(12, q, -7, "polished_blackstone") if q <= y0 else None
    for x, z, w in ((9, -9, "south"), (15, -3, "north"), (9, -3, "east"), (15, -9, "west")): box(x, y0 + 1, z, x, y0 + 1, z, "polished_blackstone"); eye(x, y0 + 2, z, w)
    live("minecraft:husk", 6, y0 + 1, -6); live("minecraft:husk", 18, y0 + 1, -5)
    return y0

# ---------------- below ----------------
def winding(y0):
    """From the foot of the shaft a passage winds down round the hall at the bottom. It starts square and Egyptian; it ends as something else."""
    y = y0 - 10; air(10, y + 1, -7, 14, y + 4, -4); box(10, y, -7, 14, y, -4, "polished_blackstone"); one(12, y + 1, -6, "ladder", facing_direction=3)      # y 36
    for q in (1, 2, 3): one(12, y + q, -6, "ladder", facing_direction=3); one(12, y + q, -7, "polished_blackstone")
    for x in range(-6, 10): air(x, y + 1, -6, x, y + 4, -4); box(x, y, -6, x, y, -4, "polished_blackstone")
    turn, n = math.radians(322), 760; last = None; floor = y; route = []
    for k in range(n + 1):
        t = k / n; a = math.pi + .12 - t * turn; r = 25.2; px, pz = HX + r * math.cos(a), HZ + .98 * r * math.sin(a); yy = y - t * (y - DEEP - 1); route.append((px, yy, pz, t))
    for px, yy, pz, t in route:                                                        # first the hollow ...
        lean = t * 1.6 * math.sin(t * 31); tall = 4 + 3 * t * (.5 + .5 * math.sin(t * 47))
        for x in range(int(px) - 3, int(px) + 4):
            for z in range(int(pz) - 3, int(pz) + 4):
                f = round(yy)
                for q in range(f + 1, f + 1 + int(tall) + 1):
                    w = 1.65 + (.7 * t * math.sin(q * .9 + t * 60)) if q > f + 3 else 1.75; s = lean * (q - f) / 5
                    if math.hypot(x + .5 - px - s, z + .5 - pz) <= w: air(x, q, z, x, q, z)
    for px, yy, pz, t in route:                                                        # ... then the floor, whole steps
        f = round(yy)
        for x in range(int(px) - 2, int(px) + 3):
            for z in range(int(pz) - 2, int(pz) + 3):
                if math.hypot(x + .5 - px, z + .5 - pz) <= 1.75: one(x, f, z, "sculk" if t > .45 and N[x + XA, z + ZA, 12] > .8 - t * .35 else "polished_blackstone" if t < .5 else "blackstone")
    for k, (px, yy, pz, t) in enumerate(route):
        if k % 60 == 30:
            f = round(yy); a = math.pi + .12 - t * turn; ox, oz = round(HX + 28 * math.cos(a)), round(HZ + 27.4 * math.sin(a)); one(ox, f + 3, oz, "shroomlight" if t > .5 else "sea_lantern")
            if t > .25: one(round(HX + 22 * math.cos(a)), f + 2, round(HZ + 21.5 * math.sin(a)), "crying_obsidian")
    end = route[-1]; a = math.pi + .12 - turn                                          # through the wall into the hall
    for k in range(0, 9):
        x, z = HX + (26 - k) * math.cos(a), HZ + (25.5 - k) * math.sin(a)
        for p in range(-2, 3):
            for q in range(-2, 3):
                if math.hypot(p, q) <= 2.2: air(round(x) + p, DEEP + 2, round(z) + q, round(x) + p, DEEP + 6, round(z) + q); one(round(x) + p, DEEP + 1, round(z) + q, "blackstone")
    return a

def deep_hall():
    """Forty-three across, twenty-six high, nothing straight in it: a pyramid hangs from the roof point down over the place of the skull."""
    r, top = 21, 27
    for x in range(HX - r - 2, HX + r + 3):
        for z in range(HZ - r - 2, HZ + r + 3):
            d = math.hypot(x - HX, z - HZ); a = math.atan2(z - HZ, x - HX); wall = r - .8 + 1.1 * math.sin(a * 11) * .7 + 1.2 * (N[x + XA, z + ZA, 25] - .5)
            for y in range(DEEP - 2, DEEP + top + 3):
                h = y - DEEP; w = wall * math.sqrt(max(0, 1 - (max(0, h - 7) / (top - 6)) ** 2)) if h > 7 else wall
                if d <= w and h >= 1: grid[x + XA, z + ZA, y] = 1
                elif d <= w + 2.4 and grid[x + XA, z + ZA, y] == 0 or d <= w + 1 and h <= 0:
                    v = N[x + XA, z + ZA, y]; one(x, y, z, "blackstone" if v < .42 else "smooth_basalt" if v < .56 else "deepslate_tiles" if v < .7 else "sculk")
    for x in range(HX - r, HX + r + 1):                                                 # the floor: rings of black stone sinking into sculk
        for z in range(HZ - r, HZ + r + 1):
            d = math.hypot(x - HX, z - HZ)
            if d < r - 1: v = N[x + XA, z + ZA, 5]; one(x, DEEP, z, "gilded_blackstone" if abs(d - 9.5) < .5 and v < .5 else "polished_blackstone" if d < 7 else "sculk" if v > .62 else "blackstone" if int(d) % 4 else "polished_blackstone_bricks")
    for k in range(15):                                                                # the hanging pyramid, point down
        w = 13 - k; y = DEEP + 25 - k; 
        if w < 0: break
        for x in range(HX - w, HX + w + 1):
            for z in range(HZ - w, HZ + w + 1):
                e = max(abs(x - HX), abs(z - HZ))
                if e >= w - 1 and math.hypot(x - HX, z - HZ) < 20: one(x, y, z, "gilded_blackstone" if k % 5 == 4 else "obsidian" if (x + z + k) % 7 else "crying_obsidian")
    one(HX, DEEP + 11, HZ, "shroomlight")
    for i in range(9):                                                                 # ribs that climb the wall and close overhead
        a = i * 2 * math.pi / 9 + .25
        for h in range(1, 25):
            d = 19.4 * math.sqrt(max(0, 1 - (max(0, h - 5) / 23) ** 2)); b = a + .012 * h * (1 if i % 2 else -1); x, z = round(HX + d * math.cos(b)), round(HZ + d * math.sin(b)); w = 1 if h < 10 else 0
            box(x - w, DEEP + h, z, x + w, DEEP + h, z, "bone_block" if h % 6 else "nether_wart_block"); box(x, DEEP + h, z - w, x, DEEP + h, z + w, "bone_block" if h % 6 else "nether_wart_block")
        one(round(HX + 17 * math.cos(a)), DEEP + 1, round(HZ + 17 * math.sin(a)), "soul_lantern", hanging=False)
    for i in range(7):                                                                 # tendrils over the floor, all from the middle
        a = i * .897 + .2; x, z = HX + 4 * math.cos(a), HZ + 4 * math.sin(a)
        for k in range(30):
            a += .13 * math.sin(k * .5 + i * 2); x += .55 * math.cos(a); z += .55 * math.sin(a)
            if math.hypot(x - HX, z - HZ) < 19: one(round(x), DEEP, round(z), "nether_wart_block")
    for h, w in ((1, 3), (2, 2)):                                                      # the dais; his armor stand comes with the fight (T36)
        for x in range(HX - w, HX + w + 1):
            for z in range(HZ - w, HZ + w + 1):
                if abs(x - HX) + abs(z - HZ) < 2 * w: one(x, DEEP + h, z, "polished_blackstone_slab" if max(abs(x - HX), abs(z - HZ)) == w else "polished_blackstone")
    box(HX - 1, DEEP + 2, HZ - 1, HX + 1, DEEP + 2, HZ + 1, "gilded_blackstone")
    # the hoard: heaps against the far wall, a throne nobody sits on
    a0 = -2.2
    for _ in range(170):
        a, d = a0 + R.gauss(0, .3), R.uniform(12.5, 18.5); x, z = round(HX + d * math.cos(a)), round(HZ + d * math.sin(a)); h = max(1, round(3.6 - abs(d - 17) * .7 - abs(a - a0) * 3))
        for q in range(1, h + 1):
            if not solid(x, DEEP + q, z): one(x, DEEP + q, z, R.choices(["raw_gold_block", "gold_block", "yellow_terracotta", "bone_block", "gilded_blackstone"], (3, 1, 5, 2, 2))[0])
    x, z = round(HX + 15 * math.cos(a0)), round(HZ + 15 * math.sin(a0)); box(x - 2, DEEP + 1, z - 1, x + 2, DEEP + 3, z + 1, "polished_blackstone_bricks"); air(x - 1, DEEP + 3, z, x + 1, DEEP + 6, z + 3); box(x - 2, DEEP + 4, z - 1, x + 2, DEEP + 10, z - 1, "polished_blackstone_bricks"); box(x - 2, DEEP + 4, z, x - 2, DEEP + 4, z + 1, "gilded_blackstone"); box(x + 2, DEEP + 4, z, x + 2, DEEP + 4, z + 1, "gilded_blackstone")
    for q, (p, l) in enumerate(((-3, "treasure"), (3, "treasure"), (-5, "bones"), (5, "treasure"))): chest(x + p, DEEP + 1, z + 3 + q % 2, l)
    sites["deep"] = [HX, DEEP + 1, HZ + 9]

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
    # their lamps and scaffold in front of the fourth colossus
    for q in range(1, 22):
        for x, z in ((32, 50), (39, 50)): one(x, y + q, z, "scaffolding" if False else "iron_bars")
        if q % 7 == 0: box(32, y + q, 49, 39, y + q, 51, "smooth_stone_slab")
    for x, z in ((24, 48), (12, 47), (31, 53)): box(x, y + 1, z, x, y + 3, z, "iron_bars"); one(x, y + 4, z, H)
    for k, x, z in (("dome", 47, 24), ("dome", 47, 15), ("gun", 40, 25), ("cat", 58, 14), ("dome", 40, 32), ("cat", 50, 32), ("gun", 58, 33), ("gun", 28, 50), ("dome", 19, 47)): live("qol:alien_" + k, x, y + 1, z)
    sites["cell"] = [CELL[0], CELL[1], CELL[2]]

def bridge_and_mines():
    """The iron bridge over the canyon and the diggings in the far wall, both the aliens' work."""
    y = FLOOR; box(CX - 2, y, 54, CX + 2, y, 112, "iron_block"); air(CX - 2, y + 1, 58, CX + 2, y + 5, 112)
    for z in range(54, 113):
        for s in (-3, 3):
            one(CX + s, y, z, "polished_andesite"); one(CX + s, y + 1, z, "iron_bars") if z % 6 else box(CX + s, y + 1, z, CX + s, y + 2, z, "iron_block")
        d = min(abs(z - 68), abs(z - 94)); sag = min(13, round(1 + (d / 13) ** 2 * 12)); [one(CX + s, y + 15 - sag, z, "iron_chain", pillar_axis="z") for s in (-3, 3)]
        if z % 4 == 0 and 15 - sag > 3: [box(CX + s, y + 3, z, CX + s, y + 14 - sag, z, "iron_chain", pillar_axis="y") for s in (-3, 3)]
        if z % 2: one(CX, y - 1, z, "polished_andesite")
        if z % 8 == 4: box(CX - 2, y - 2, z, CX + 2, y - 1, z, "iron_bars")
    for z in (68, 94):
        for s in (-4, 4):
            low = int(min(heights[CX + s + XA + a, z + ZA + b] for a in (0, 1) for b in (0, 1))); box(CX + s, max(1, low - 3), z - 1, CX + s, y + 16, z + 1, "iron_block"); [air(CX + s, q, z, CX + s, q + 3, z) for q in range(max(low + 4, 8), y - 6, 6)]
        for q in range(14, y - 4, 9): box(CX - 3, q, z, CX + 3, q, z, "polished_andesite")
        box(CX - 4, y + 15, z - 1, CX + 4, y + 16, z + 1, "iron_block"); one(CX, y + 14, z, "sea_lantern"); one(CX - 4, y + 17, z, "verdant_froglight"); one(CX + 4, y + 17, z, "verdant_froglight")
        live("qol:alien_gun", CX - 2, y + 17, z); live("qol:alien_gun", CX + 2, y + 17, z)
    m = CX; box(m - 10, y - 1, 110, m + 10, y, 113, "oak_planks"); air(m - 10, y + 1, 110, m + 10, y + 5, 113)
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
    sites["mines"] = [m + 1, y + 1, 118]

def master():
    global N
    names[:], states[:] = ["", "air"], [None, {}]; chests.clear(); spawns.clear(); sites.clear(); R.seed(1890); load(); N = smooth_noise(41, 5, (NX, NZ, NY))
    alcove(); gorge(); guardians(); front(); great_hall(); y = descent(); y0 = judgement(y); deep_hall(); winding(y0); camp(); bridge_and_mines()
    sites["stairs"] = [-20, int(heights[-20 + XA, 4 + ZA]), 4]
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
    lost = [c for c in chests if not any(seen[c[0] + a + XA, c[2] + b + ZA, c[1] + d] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)) for d in (-1, 0, 1))]; assert not lost, lost
    for s in spawns: assert not solid(int(s[1] - .5), s[2], int(s[3] - .5)) and solid(int(s[1] - .5), s[2] - 1, int(s[3] - .5)), ("stands in something", s, now(int(s[1] - .5), s[2], int(s[3] - .5)))
    shut = walk((0, h + 1, 0), False); assert not shut[sites["deep"][0] + XA, sites["deep"][2] + ZA, sites["deep"][1]] and shut[sites["hall"][0] + XA, sites["hall"][2] + ZA, sites["hall"][1]], "the gravel must be the only way down"
    cell = walk(CELL, False); assert cell.sum() < 40, ("the cell is open", cell.sum())
    from_cell = walk(CELL); assert from_cell[XA, ZA, h + 1], "from the cell there is no way home"
    full = np.where(grid > 0, grid, ground); r = 18; ring = [(x, z) for x in range(-r, r + 1) for z in range(-r, r + 1) if x * x + z * z < 11 ** 2 and x * x + z * z > 25]; free = sum((full[HX + x + XA, HZ + z + ZA, DEEP + 1:DEEP + 8] == 1).all() for x, z in ring) / len(ring); assert free > .93, ("the fight has no room", free)
    return dict(cells=int(seen.sum()), chests=len(chests), spawns=len(spawns), blocks=int((grid > 1).sum()), cut=int((grid == 1).sum()))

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
            f"export const CORNER = [{-XA}, {-ZA}];   // the first piece's corner\nexport const PIECES = {dump(pieces)};   // [chunk x, chunk z from the corner, lowest y]: structure qol:tomb_x_z\nexport const CHESTS = {dump(chests)};\nexport const SPAWNS = {dump(spawns)};\nexport const SITES = {dump(sites)};\nexport const CELL = {dump(CELL)};\nexport const LEDGE = {FLOOR};\nexport const DAIS = {dump([HX, DEEP + 3, HZ])};\n", "w")
    print("tomb:", len(pieces), "pieces,", proof)

if __name__ == "__main__":
    master(); np.savez_compressed(sys.argv[1], grid=np.where(grid > 0, grid, ground), names=np.array(names)) if len(sys.argv) > 1 else None; print(check())
