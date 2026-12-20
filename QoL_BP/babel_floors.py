#!/usr/bin/env python3
"""Tower of Babel, FLOORS (2.3.1).  OFFLINE tool (pure Python + numpy), called by babel_tower.master().
All three variants share the SAME 38 storeys (only the pit differs), so the floors are designed once and every variant gets them.

STEP 1, categories.  Every storey has its own inner footprint (an inner square of side s = W - 2t, W = 96, 92 .. 10, 8), so no two floors are identical; floors are
therefore grouped into CLASSES by footprint size, and one dungeon design is written per class.  It is a generator: it adapts to the exact footprint of each floor.
  A  s >= 74       storeys 1-5    HALLS      a few huge pillared halls (BSP, min 14, 5-wide doors)             [barracks / arena]
  B  s 58..70      storeys 6-10   LABYRINTH  a maze of 3-wide corridors, dead ends hold the mobs               [stronghold / raid maze]
  C  s 40..56      storeys 11-19  CATACOMBS  many crypt rooms (BSP, min 8, 3-wide doors), mossy, cobwebs        [dungeon / mansion]
  D  s 24..38      storeys 20-27  CHAMBERS   a set of trial-chamber style rooms (BSP, min 6, 2-wide doors), dark brick
  E  s 12..22      storeys 28-34  VAULTS     small vault rooms (BSP, min 4, 2-wide doors), gold trim
  F  s <= 10       storeys 35-38  NOOK       the stairwell fills the floor; one nook with a guard (the last floor is the crown)
STEP 2, per floor: the stairwell hub K (hole + one block) stays open and untouched; the rest of the inner square is filled solid (full 9 layers), the class layout is
carved out of it, anything not connected to the hub is filled back in, rooms get a ceiling lantern and class decoration.  Mobs and chests are NOT in the structure files:
rooms are written to scripts/babel_rooms.js and babel.js fills them when a player comes near (a structure file cannot hold a spawner's mob without NBT)."""
import random
import numpy as np
from collections import deque

KX = (-4, 2); KZ = (-4, 3)             # hub: the 5 x 6 stairwell hole (x -3..1, z -3..2) plus one block around it

def class_of(s):
    if s >= 74: return "A"
    if s >= 58: return "B"
    if s >= 40: return "C"
    if s >= 24: return "D"
    if s >= 12: return "E"
    return "F"
CLASSES = {"A": "halls", "B": "labyrinth", "C": "catacombs", "D": "chambers", "E": "vaults", "F": "nook"}

def bsp(rng, x0, z0, w, d, minsz, out, cuts):
    cw, cd = w >= 2 * minsz + 1, d >= 2 * minsz + 1
    if not (cw or cd): out.append((x0, z0, w, d)); return
    if cw and cd: split_x = w > d if abs(w - d) > 4 else rng.random() < 0.5
    else: split_x = cw
    if split_x:
        cut = rng.randint(x0 + minsz, x0 + w - minsz - 1)
        cuts.append(("x", cut, z0, d)); bsp(rng, x0, z0, cut - x0, d, minsz, out, cuts); bsp(rng, cut + 1, z0, x0 + w - cut - 1, d, minsz, out, cuts)
    else:
        cut = rng.randint(z0 + minsz, z0 + d - minsz - 1)
        cuts.append(("z", cut, x0, w)); bsp(rng, x0, z0, w, cut - z0, minsz, out, cuts); bsp(rng, x0, cut + 1, w, z0 + d - cut - 1, minsz, out, cuts)

def layout_bsp(rng, hh, minsz, door):
    """returns (open mask [s, s] indexed (x+hh, z+hh), rooms [(x0, z0, w, d)])"""
    s = 2 * hh
    leaves, cuts = [], []
    bsp(rng, -hh, -hh, s, s, minsz, leaves, cuts)
    op = np.zeros((s, s), dtype=bool)
    for (x0, z0, w, d) in leaves: op[x0 + hh:x0 + hh + w, z0 + hh:z0 + hh + d] = True
    for ax, cut, a0, ln in cuts:                      # one door through every cut line, where both sides are open room cells
        cands = []
        for p in range(a0, a0 + ln - door + 1):
            ok = True
            for q in range(p, p + door):
                if ax == "x": ok &= bool(op[cut - 1 + hh, q + hh]) and bool(op[cut + 1 + hh, q + hh])
                else: ok &= bool(op[q + hh, cut - 1 + hh]) and bool(op[q + hh, cut + 1 + hh])
            if ok: cands.append(p)
        if not cands: continue
        p = rng.choice(cands)
        for q in range(p, p + door):
            if ax == "x": op[cut + hh, q + hh] = True
            else: op[q + hh, cut + hh] = True
    return op, leaves

def layout_maze(rng, hh):
    s = 2 * hh; nc = (s - 1) // 4
    op = np.zeros((s, s), dtype=bool)
    wl = lambda c: -hh + 4 * c                           # wall line coordinate of cell index c
    hub = set()
    for c in range(nc):
        for r in range(nc):
            xs = range(wl(c) + 1, wl(c) + 4); zs = range(wl(r) + 1, wl(r) + 4)
            if any(KX[0] <= x <= KX[1] for x in xs) and any(KZ[0] <= z <= KZ[1] for z in zs): hub.add((c, r))
            for x in xs:
                for z in zs: op[x + hh, z + hh] = True
    seen = set(hub); frontier = []
    def push(c, r):
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c2, r2 = c + dc, r + dr
            if 0 <= c2 < nc and 0 <= r2 < nc and (c2, r2) not in seen: frontier.append((c, r, c2, r2))
    for c, r in hub: push(c, r)
    degree = {}
    carved = set()
    while frontier:
        i = rng.randrange(len(frontier)); c, r, c2, r2 = frontier.pop(i)
        if (c2, r2) in seen: continue
        seen.add((c2, r2)); carved.add((c, r, c2, r2)); degree[(c, r)] = degree.get((c, r), 0) + 1; degree[(c2, r2)] = degree.get((c2, r2), 0) + 1
        push(c2, r2)
    # passages: open the 3 cells of the wall line between the two cells
    op2 = np.zeros((s, s), dtype=bool)
    for c in range(nc):
        for r in range(nc):
            if (c, r) in seen:
                for x in range(wl(c) + 1, wl(c) + 4):
                    for z in range(wl(r) + 1, wl(r) + 4): op2[x + hh, z + hh] = True
    for c, r, c2, r2 in carved:
        if c2 != c:
            x = wl(max(c, c2))
            for z in range(wl(r) + 1, wl(r) + 4): op2[x + hh, z + hh] = True
        else:
            z = wl(max(r, r2))
            for x in range(wl(c) + 1, wl(c) + 4): op2[x + hh, z + hh] = True
    ends = [(wl(c) + 1, wl(r) + 1, 3, 3) for (c, r), dg in sorted(degree.items()) if dg == 1 and (c, r) not in hub]
    rooms = rng.sample(ends, min(14, len(ends)))          # a dead end every so often holds the mobs; the others stay empty
    return op2, rooms

def reach(op, hh):
    """cells of `op` connected to the hub (hub cells are open by definition)"""
    s = 2 * hh; seen = np.zeros_like(op); q = deque()
    for x in range(max(-hh, KX[0]), min(hh - 1, KX[1]) + 1):
        for z in range(max(-hh, KZ[0]), min(hh - 1, KZ[1]) + 1): seen[x + hh, z + hh] = True; q.append((x + hh, z + hh))
    while q:
        a, b = q.popleft()
        for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a2, b2 = a + da, b + db
            if 0 <= a2 < s and 0 <= b2 < s and not seen[a2, b2] and op[a2, b2]: seen[a2, b2] = True; q.append((a2, b2))
    return seen

def populate(T, g):
    """Builds every floor into the master grid g; returns the data for scripts/babel_rooms.js"""
    C, ID, AIRID, X0 = T.C, T.ID, T.AIRID, T.X0
    data = []
    for n in range(1, C.STOREYS + 1):
        y0, _, W = C.storey(n); half = W // 2; t = 3 if W >= 10 else 2; hh = half - t; s = 2 * hh
        L0 = y0 + 64; cls = class_of(s); rng = random.Random(20261906 * 7 + n)
        rooms = []; chests = []
        if cls == "F" and s <= 4:                         # storeys 37, 38: the stairwell IS the floor (no cell to stand on besides the stair)
            data.append(dict(n=n, y=y0, cls=cls, s=s, rooms=[], chests=[])); continue
        if cls == "F":                                   # nothing fits around the stairwell: one nook in the free corner
            rooms = [(hh - 1, hh - 1, 1, 1)]
            chests = [(hh - 1, hh - 1)]
            data.append(dict(n=n, y=y0, cls=cls, s=s, rooms=[(hh - 1, hh - 1, 1, 1, "nook")], chests=chests)); continue
        if cls == "A": op, leaves = layout_bsp(rng, hh, 14, 5); kind = "hall"
        elif cls == "B": op, leaves = layout_maze(rng, hh); kind = "maze"
        elif cls == "C": op, leaves = layout_bsp(rng, hh, 8, 3); kind = "crypt"
        elif cls == "D": op, leaves = layout_bsp(rng, hh, 6, 2); kind = "chamber"
        else: op, leaves = layout_bsp(rng, hh, 4, 2); kind = "vault"
        seen = reach(op, hh)
        op = op & seen
        leaves = [r for r in leaves if seen[r[0] + hh + r[2] // 2, r[1] + hh + r[3] // 2]]
        # material of this class
        if cls == "A": wall = [("brick", 5), ("cut", 3), ("mossy", 1)]
        elif cls == "B": wall = [("brick", 4), ("mossy", 4), ("cracked", 2)]
        elif cls == "C": wall = [("mossy", 5), ("cracked", 3), ("cobble", 2)]
        elif cls == "D": wall = [("deep", 8), ("cracked", 1), ("brick", 1)]
        else: wall = [("cut", 5), ("brick", 3), ("gold", 1)]
        pool = [k for k, w in wall for _ in range(w)]
        pillars = set()
        for (x0, z0, w, d) in leaves:                         # decoration decided before writing
            if cls == "A":
                for px in range(x0 + 2, x0 + w - 2, 4):
                    for pz in range(z0 + 2, z0 + d - 2, 4):
                        if not (KX[0] <= px <= KX[1] and KZ[0] <= pz <= KZ[1]): pillars.add((px, pz))
        # write the floor
        for x in range(-hh, hh):
            for z in range(-hh, hh):
                if KX[0] <= x <= KX[1] and KZ[0] <= z <= KZ[1]: continue
                i, j = x + X0, z + X0
                if op[x + hh, z + hh] and (x, z) not in pillars:
                    g[i, j, L0 + 1:L0 + 10] = AIRID
                    if cls in ("C",) and rng.random() < 0.05: g[i, j, L0 + 9] = ID["web"]
                else:
                    h = (x * 31 + z * 17 + n * 7) % len(pool)
                    g[i, j, L0 + 1:L0 + 10] = ID[pool[h]]
        for (x0, z0, w, d) in leaves:
            cx, cz = x0 + w // 2, z0 + d // 2
            if (cx, cz) not in pillars and not (KX[0] <= cx <= KX[1] and KZ[0] <= cz <= KZ[1]):
                g[cx + X0, cz + X0, L0 + 9] = ID["lamp"]                     # ceiling lantern: the room is lit, nothing spawns by itself
            rooms.append((cx - w // 2, cz - d // 2, w, d, kind))
            # a chest spot: the room cell nearest the centre that is open and not a pillar, never in the hub
            best = None
            for x in range(x0, x0 + w):
                for z in range(z0, z0 + d):
                    if (x, z) in pillars or (KX[0] <= x <= KX[1] and KZ[0] <= z <= KZ[1]) or not op[x + hh, z + hh]: continue
                    dd = abs(x - cx) + abs(z - cz)
                    if best is None or dd < best[0]: best = (dd, x, z)
            if best: chests.append((best[1], best[2]))
        # not every room keeps a chest: about one in three (and at least one per floor)
        keep = [c for k, c in enumerate(chests) if k % 3 == n % 3] or chests[:1]
        data.append(dict(n=n, y=y0, cls=cls, s=s, rooms=rooms, chests=keep))
    return data

def js(data):
    lines = ["// GENERATED by babel_floors.py (2.3.1): the rooms of every storey of the Tower of Babel. Do not edit by hand.",
             "// storey: [n, floorY, class letter, [[x, z, w, d, kind], ...], [[chestX, chestZ], ...]]; x, z relative to the tower centre, floor block at Y floorY (feet at floorY + 1).",
             "export const FLOORS = ["]
    for f in data:
        lines.append("  [%d, %d, %r, %s, %s]," % (f["n"], f["y"], f["cls"], str([list(r) for r in f["rooms"]]).replace("'", '"'), str([list(c) for c in f["chests"]])))
    lines.append("];")
    return "\n".join(lines).replace("'", '"') + "\n"
