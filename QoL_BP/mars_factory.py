#!/usr/bin/env python3
"""The abandoned factory of Ares on Mars (T64; his order and three pictures, 2027-01-01, 17:10; moved on his word at 17:53 "further from the temple, on a steep cliff"): a long hall on the south wall of Argyre, a shaft down
through the cliff, and at the bottom the round chamber where he hangs from his chains over the arena, in a ring of molten iron that comes out of a giant crucible, parts, meets again and runs out through the cliff into the
quarry they dug at its foot. Ours, not a copy: what it takes from the pictures is the idea of the cut, of the long dusty hall with galleries, of the round end over the water; here there is no water, so the round end hangs over the basin.
It is drawn in cells of its own, the round end towards +z; the cliff falls to the north, so the land is read and the blocks are written TURNED BY 180 DEGREES (MX, MZ: the corner on the map; away(): a cell as dx, dz from the
landing pad; turned(): the states of a block). Uses the tools of mars_tomb.py (a second copy of that module with its own corner). babel_gen.py calls emit().
    python3 mars_factory.py [grid.npz]   builds it and runs the proofs. Pictures: python3 tools/factory_view.py OUTDIR
Iron: the cubes of make_iron.py, always waxed here, so that thousands of blocks cost no ticks; how far each has rusted follows one field, and water of long ago: low, under windows and in the pit it is worst."""
import importlib.util, json, math, os, sys
from collections import deque
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import babel_gen as G
from babel_tower import smooth_noise
spec = importlib.util.spec_from_file_location("mars_tomb_factory", os.path.join(HERE, "mars_tomb.py")); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
T.XA, T.ZA, T.NX, T.NZ = XA, ZA, NX, NZ = -96, 33, 128, 208; NY = T.NY
MX, MZ = 4928, 3248          # its corner on the map (marsgeo.js), a multiple of 16; mars_spots.js knows the same place
def load():
    """the land there, turned round"""
    T.XA, T.ZA = 45312 - 40960 - MX, 43201 - 40960 - MZ; T.load(); T.XA, T.ZA = XA, ZA; T.ground, T.rock, T.heights = (np.ascontiguousarray(v[::-1, ::-1]) for v in (T.ground, T.rock, T.heights))
def away(x, y, z): return [NX - 1 - (x + XA) + MX - (45312 - 40960), y, NZ - 1 - (z + ZA) + MZ - (43201 - 40960)]
TURN = dict(north="south", south="north", east="west", west="east")
def turned(st):
    out = {}
    for k, v in (st or {}).items():
        if k == "weirdo_direction": v = v ^ 1
        elif k == "facing_direction": assert v in (0, 1), v
        elif k.startswith("minecraft:connection_"): k = "minecraft:connection_" + TURN[k.rsplit("_", 1)[1]]
        elif v in TURN if isinstance(v, str) else False: v = TURN[v]
        out[k] = v
    return out
CX, CZ = 160, 40          # the axis of the shaft
TOP, PIT = 130, 34        # floor of the hall, floor of the arena (one stands at 131 and 35)
HW, Z0, Z1 = 20, -26, 86  # the hall: half its width, its north end, where the round end begins
SH, CORE = 12, 8          # the shaft: its radius, and what stays open inside the ramp
RA, RL, RG, RC = 30, 35, 36, 42          # arena, outer edge of the molten ring, gallery from here, wall of the chamber
DOME = 74                 # its ceiling in the middle
box, one, step = T.box, T.one, T.step
def air(x1, y1, z1, x2=None, y2=None, z2=None): box(x1, y1, z1, x1 if x2 is None else x2, y1 if y2 is None else y2, z1 if z2 is None else z2, "air")
AGES = ("", "stained_", "rusted_", "corroded_"); N = M = None
def age(x, y, z, wear=0.):
    v = .62 * N[x + XA, z + ZA, y] + .30 * M[x + XA, z + ZA, y] + wear; return 0 if v < .26 else 1 if v < .48 else 2 if v < .74 else 3
def fe(x, y, z, form="iron_plating", wear=0.):
    if 0 <= x + XA < NX and 0 <= z + ZA < NZ: one(x, y, z, f"qol:waxed_{AGES[age(x, y, z, wear)]}{form}")
def feb(x1, y1, z1, x2, y2, z2, form="iron_plating", wear=0.):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1): fe(x, y, z, form, wear)
R = lambda x, z: math.hypot(x - CX, z - CZ)
def disc(r, cz=CZ):
    k = int(r) + 1; return [(CX + a, cz + b) for a in range(-k, k + 1) for b in range(-k, k + 1) if math.hypot(a, b) <= r + .3]
def half(x, y2, z, t="polished_blackstone_brick"):
    """a floor whose top lies at y2 halves of a block: a whole block or a slab"""
    if y2 % 2: one(x, y2 // 2, z, t + "_slab", **{"minecraft:vertical_half": "bottom"}); return y2 // 2
    fe(x, y2 // 2 - 1, z, "iron_plating", .1); return y2 // 2 - 1
def inside(x, z): return abs(x - CX) <= HW and Z0 <= z <= Z1 or z > Z1 and math.hypot(x - CX, z - Z1) <= HW + .4
def rim(x, z): return inside(x, z) and not all(inside(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
nz = lambda x, y, z: float(N[x + XA, z + ZA, y])
CELLS = None

# ---------------- the hall on the rim ----------------
def hall():
    for x in range(CX - HW - 1, CX + HW + 2):
        for z in range(Z0 - 1, Z1 + HW + 2):
            if not inside(x, z): continue
            g = T.high(x, z); air(x, TOP - 1, z, x, TOP + 34, z); e = rim(x, z)
            fe(x, TOP, z, "riveted_iron" if e or abs(x - CX) in (10, 9) else "iron_plating", .04); box(x, TOP - 1, z, x, TOP - 1, z, "polished_deepslate")
            if g < TOP - 2: air(x, g + 1, z, x, TOP - 2, z)
            if e or (abs(x - CX) == 10 or x == CX) and z % 9 == 5:          # footings and piles: the land falls away under it, and at the round end there is none at all
                deep = max(2, g - 2)
                if z <= Z1 + 2 and TOP - g < 48:
                    if e and g >= TOP - 7: box(x, deep, z, x, TOP - 2, z, "deepslate_bricks")
                    elif not e or (x + z) % 7 < 2: feb(x, deep, z, x, TOP - 2, z, "iron_girder", .15)
            if z > Z1 - 2 and g < TOP - 8:          # brackets under the round end, reaching back to the rock
                d = math.hypot(x - CX, z - Z1); k = TOP - 2 - int((HW - d) * .9)
                if (x - CX) % 5 == 0 and d > 3: feb(x, max(k, TOP - 16), z, x, TOP - 2, z, "iron_girder", .1)
    edge = [(x, z) for x in range(CX - HW - 1, CX + HW + 2) for z in range(Z0 - 1, Z1 + HW + 2) if rim(x, z)]
    for x, z in edge:          # the wall: three storeys of seven, a pier every six
        if z > Z1: s = int(round(math.atan2(x - CX, z - Z1) * HW)); out = (x + round((x - CX) / HW), z + round((z - Z1) / HW))
        elif z == Z0 and abs(x - CX) < HW: s = x - CX; out = (x, z - 1)
        else: s = z; out = (x + (1 if x > CX else -1), z)
        b = s % 6
        for y in range(TOP + 1, TOP + 22):
            k = (y - TOP - 1) % 7; n = nz(x, y, z)
            if b == 0: fe(x, y, z, "riveted_iron", .05); (fe(out[0], y, out[1], "iron_girder", .15) if y < TOP + 21 else None)
            elif k < 2: one(x, y, z, "brick_block" if n < .80 or k == 0 else "red_sandstone")
            elif k == 6: fe(x, y, z, "iron_plating", .22)
            elif b == 3: fe(x, y, z, "iron_girder", .15)
            elif n > .70: air(x, y, z)                                                                # a pane is gone
            elif n > .60: one(x, y, z, "iron_bars")
            else: one(x, y, z, "gray_stained_glass" if (x * 7 + y * 3 + z * 5) % 4 else "glass")
    # the roof: flat in the north, a lantern of glass over the nave, three gables over the south
    for x in range(CX - HW, CX + HW + 1):
        for z in range(Z0, Z1 + HW + 1):
            if not inside(x, z): continue
            a, n = abs(x - CX), nz(x, TOP + 22, z); y = TOP + 22
            if z > Z1: fe(x, y, z, "riveted_iron" if rim(x, z) else "iron_plating", .1); continue
            if a <= 9:
                if z < 52:
                    up = 3 - a // 3; gap = n > .66 or R(x, z) < 9
                    if z % 6 == 2: fe(x, y + up, z, "iron_girder", .1)
                    elif not gap: one(x, y + up, z, "gray_stained_glass" if (x + z) % 3 else "glass")
                    if a == 9: feb(x, y, z, x, y + up, z, "iron_plating", .1)
                else:
                    c = (z - 52) % 12; up = 2 + (c if c <= 6 else 12 - c); [fe(x, q, z, "iron_girder" if z % 3 else "riveted_iron", .1) for q in range(y, y + up) if a == 9]
                    if z % 3 == 0 or c == 6: fe(x, y + up, z, "iron_girder", .1)
                    elif n < .70: one(x, y + up, z, "gray_stained_glass")
            elif n < .86 or a > 17: fe(x, y, z, "iron_plating", .18)
            if z % 6 == 2 and a > 9: fe(x, y - 1, z, "iron_girder", .1)
    for s in (-1, 1):          # the galleries on both sides
        for lv in (TOP + 7, TOP + 14):
            for z in range(Z0 + 1, Z1 + 10):
                for d in range(10, HW):
                    x = CX + s * d
                    if not inside(x, z) or rim(x, z): continue
                    n = nz(x, lv, z)
                    if n > .80 and d < 17 and not 54 < z < 70: continue          # fallen through
                    fe(x, lv, z, "iron_grating" if d < 14 else "iron_plating", .12)
                    if d == 10 and n < .74 and z % 6: one(x, lv + 1, z, "iron_bars")
        for z in range(Z0 + 2, Z1 + 9, 6):
            if R(CX + s * 10, z) > SH + 2.5: feb(CX + s * 10, TOP + 1, z, CX + s * 10, TOP + 21, z, "iron_girder", .08)
            elif z: feb(CX + s * 10, TOP + 8, z, CX + s * 10, TOP + 21, z, "iron_girder", .08); feb(CX + s * 14, TOP + 1, z, CX + s * 14, TOP + 6, z, "iron_girder", .08)
        for lv, z0 in ((TOP, 78), (TOP + 7, 60)):          # stairs, seven up, walking north
            for k in range(7):
                for d in (16, 17): x = CX + s * d; air(x, lv + 1 + k, z0 - k, x, lv + 7 + 3, z0 - k); step(x, lv + 1 + k, z0 - k, (0, -1), "polished_blackstone_brick"); (feb(x, lv + 1, z0 - k, x, lv + k, z0 - k, "iron_girder", .1) if k else None)
                one(CX + s * 15, lv + 1 + k, z0 - k, "iron_bars")
    for z in range(Z0 + 5, 20, 9):          # presses on both sides of the nave, what they made is gone
        for s in (-1, 1):
            x = CX + s * 15; feb(x - 2, TOP + 1, z - 1, x + 2, TOP + 1, z + 1, "riveted_iron", .1); [feb(x + a, TOP + 2, z, x + a, TOP + 5, z, "iron_girder", .1) for a in (-2, 2)]; feb(x - 2, TOP + 6, z, x + 2, TOP + 6, z, "iron_plating", .2); one(x, TOP + 5, z, "piston", facing_direction=0); one(x, TOP + 2, z, "anvil", **{"minecraft:cardinal_direction": "north"}); one(x + s * 2, TOP + 2, z + 1, "blast_furnace", **{"minecraft:cardinal_direction": "west" if s > 0 else "east"})
    for s in (-1, 1): feb(CX + s * 4, TOP + 19, 20, CX + s * 4, TOP + 19, 60, "iron_girder", .1)          # the crane over the shaft
    feb(CX - 9, TOP + 20, CZ, CX + 9, TOP + 20, CZ, "riveted_iron", .1); [box(CX + a, TOP + 9 + 2 * abs(a), CZ, CX + a, TOP + 19, CZ, "iron_chain", pillar_axis="y") for a in (-2, 2)]
    for cz in (-17, -5):          # two chimneys
        for y in range(TOP + 23, TOP + 45):
            r = 2.6 if y < TOP + 42 else 3.3
            for a in range(-3, 4):
                for b in range(-3, 4):
                    d = math.hypot(a, b)
                    if r - 1.2 < d <= r and not (y > TOP + 36 and nz(CX + 15 + a, y, cz + b) > .62 and cz == -5): one(CX + 15 + a, y, cz + b, "brick_block" if (y // 5) % 4 else "polished_deepslate")
    for x in range(CX - HW + 1, CX + HW):          # the desert has come in
        for z in range(Z0 + 1, Z1 + HW - 1):
            if not inside(x, z) or rim(x, z) or R(x, z) < SH + 4: continue
            d = min(x - (CX - HW), z - Z0 + 2, 40); hi = 3.4 * nz(x, TOP + 40, z) + 1.2 - d * .42
            for q in range(1, int(hi) + 1):
                if not T.solid(x, TOP + q, z): one(x, TOP + q, z, "red_sand")
                else: break
            if hi <= 1 and not T.solid(x, TOP + 1, z) and nz(x, TOP + 44, z) > .78: one(x, TOP, z, "red_sand")
    # the way in: a gate in the west, a ramp of slabs down to the land
    gz = 39          # where a spur of the mountain comes nearest to the floor
    for z in range(gz - 3, gz + 4): air(CX - HW - 1, TOP + 1, z, CX - HW + 4, TOP + 6, z)
    for q in (gz - 4, gz + 4): feb(CX - HW - 2, TOP, q, CX - HW, TOP + 7, q, "riveted_iron", .05)
    feb(CX - HW - 2, TOP + 7, gz - 4, CX - HW, TOP + 7, gz + 4, "riveted_iron", .05)
    way = 1 if np.median([T.high(CX - HW - 8, z) for z in range(gz - 2, gz + 3)]) > TOP else -1          # the land may lie higher than the floor or lower
    for k in range(1, 40):
        x = CX - HW - k; top2 = 2 * (TOP + 1) + way * max(0, k - 2); g = [T.high(x, z) for z in range(gz - 3, gz + 4)]; up = (top2 + 1) // 2
        for z, h in zip(range(gz - 3, gz + 4), g):
            air(x, up, z, x, max(up + 5, h + 1), z)
            if abs(z - gz) == 3: feb(x, max(1, min(h, up - 1)), z, x, max(h, up - 1), z, "iron_plating", .2) if h >= up - 1 else None; continue          # walls where it is cut into the land
            y = half(x, top2, z)
            if h < y - 1: (feb(x, max(1, h), z, x, y - 1, z, "iron_girder", .1) if abs(z - gz) == 2 and k % 5 == 0 else fe(x, y - 1, z, "iron_grating", .1) if top2 % 2 else None)
            else: box(x, y - 3, z, x, y - 1, z, "rock")
        if k % 8 == 3: [(box(x, up, z, x, up + 2, z, "iron_bars"), one(x, up + 3, z, "soul_lantern", hanging=False)) for z in (gz - 2, gz + 2)]
        if k > 3 and (int(np.median(g)) if way < 0 else min(g[1:-1])) * way <= (top2 // 2 - 1) * way: break
    T.sites["gate"] = [CX - HW - k - 1, 0, gz]; x = CX - HW - k - 1; T.sites["gate"][1] = T.high(x, gz) + 1
    T.sites["hall"] = [CX, TOP + 1, 62]

# ---------------- the shaft and the ramp in it ----------------
SLOPE, TURN0 = 3.44, math.pi * 1.5          # blocks down for each radian, and where it begins: at the north side, looking along the hall... the ramp starts at angle TURN0
def ang(x, z, cz=CZ): return math.atan2(z - cz, x - CX) % (2 * math.pi)
CAGE = 62          # so low the cage with the ramp hangs into the chamber
def shaft():
    for x, z in disc(SH + 2):
        r = R(x, z); g = T.high(x, z)
        if r <= SH + .3: air(x, DOME - 2, z, x, TOP + 6, z)
        else:
            for y in range(DOME, TOP): fe(x, y, z, "riveted_iron" if y % 9 == 4 else "iron_plating", .10 + .25 * (TOP - y) / 70)
            fe(x, TOP, z, "riveted_iron", .05)
    low = {}
    for x, z in disc(SH - .2):
        r = R(x, z)
        if r < CORE + .4: continue
        t0 = (ang(x, z) - TURN0) % (2 * math.pi)
        for k in range(6):
            t = t0 + 2 * math.pi * k; y2 = 2 * (TOP + 1) - int(round(t * SLOPE * 2)); 
            if y2 < 2 * CAGE + 2: break
            y = half(x, y2, z); low[x, z] = y2
            if r < CORE + 1.4: one(x, y + 1, z, "iron_bars")
            elif y2 % 2 and r > SH - 1.3 and y > DOME + 1: fe(x, y - 1, z, "iron_girder", .2)
    for k in range(1, 20):          # lanterns on the outer wall, one every so many steps
        t = .6 + .85 * k; y = TOP + 1 - int(t * SLOPE); a = t + TURN0; x, z = CX + round((SH - .7) * math.cos(a)), CZ + round((SH - .7) * math.sin(a))
        if y > CAGE + 3 and not T.solid(x, y + 3, z) and T.solid(x, y - 1, z) | T.solid(x, y, z): fe(x, y + 4, z, "riveted_iron", .1) if not T.solid(x, y + 4, z) else None; one(x, y + 3, z, "lantern", hanging=True)
    return low
def rooms():
    """two rooms beside the shaft, where the ramp comes past their doors in the east"""
    t0 = (0 - TURN0) % (2 * math.pi); out = []
    for k, name in ((1, "control"), (2, "moulds")):
        y2 = 2 * (TOP + 1) - int(round((t0 + 2 * math.pi * k) * SLOPE * 2)); f = y2 // 2 - 1; x0, x1, z0, z1 = CX + SH + 1, CX + SH + 19, CZ - 7, CZ + 7          # f: the floor
        feb(x0, f - 1, z0, x1, f + 8, z1, "iron_plating", .15); air(x0 + 2, f + 1, z0 + 1, x1 - 1, f + 6, z1 - 1); feb(x0 + 2, f, z0 + 1, x1 - 1, f, z1 - 1, "riveted_iron", .1); air(x0 - 1, f + 1, CZ - 1, x0 + 2, f + 3, CZ + 1); feb(x0, f, CZ - 1, x0 + 2, f, CZ + 1, "iron_plating")
        [feb(x, f + 6, z0 + 1, x, f + 6, z1 - 1, "iron_girder", .1) for x in range(x0 + 4, x1 - 1, 4)]; [one(x, f + 5, CZ, "lantern", hanging=True) for x in range(x0 + 4, x1 - 1, 8)]
        if name == "control":
            for z in range(z0 + 3, z1 - 2):
                if abs(z - CZ) > 2: air(x0 - 1, f + 2, z, x0 + 1, f + 4, z); box(x0, f + 2, z, x0, f + 4, z, "gray_stained_glass")          # from here they watched the pit
            for z in range(z0 + 2, z1 - 1, 2): one(x1 - 1, f + 1, z, "redstone_lamp"); one(x1 - 1, f + 2, z, "observer", **{"minecraft:facing_direction": "west", "powered_bit": False}); one(x1 - 1, f + 3, z, "redstone_lamp")
            T.chest(x1 - 3, f + 1, z0 + 1, "foundry"); T.chest(x1 - 3, f + 1, z1 - 1, "foundry")
        else:
            for x in range(x0 + 4, x1 - 2, 4):          # the moulds of his armour, standing in rows, empty
                for s in (-1, 1): z = CZ + s * 5; feb(x - 1, f + 1, z, x + 1, f + 4, z, "iron_girder", .25); fe(x, f + 5, z, "riveted_iron", .2); air(x, f + 2, z, x, f + 3, z)
            T.chest(x1 - 2, f + 1, CZ, "foundry"); one(x1 - 2, f + 1, CZ - 2, "anvil", **{"minecraft:cardinal_direction": "north"}); one(x1 - 2, f + 1, CZ + 2, "anvil", **{"minecraft:cardinal_direction": "north"})
        T.sites[name] = [x0 + 8, f + 1, CZ]
def lid():
    """the opening for the two leaves of iron. It is built OPEN: scripts/factory.js draws them shut when the lever cuts him down, and apart again in the last phase"""
    for x, z in disc(CORE): air(x, TOP - 2, z, x, TOP - 2, z)
    for x, z in disc(SH + 1):
        r = R(x, z)
        if SH + .3 < r and not (abs(x - CX) <= 2 and z < CZ): one(x, TOP + 1, z, "iron_bars")
    for x, z in disc(CORE + 1):
        if R(x, z) > CORE + .4: one(x, TOP + 1, z, "iron_bars") if (ang(x, z) - TURN0) % (2 * math.pi) > .5 else None

# ---------------- the chamber ----------------
def chamber():
    """round, under a low dome; the channel is dug into its floor"""
    cru = lambda x, z: math.hypot(x - CX, z + 8) <= 15
    for x in range(CX - RC - 4, CX + RC + 5):
        for z in range(-27, CZ + RC + 5):
            r, c = R(x, z), cru(x, z); d = math.hypot(x - CX, z + 8)
            if r > RC + 3.3 and d > 18.3: continue
            roof = DOME - 5 * (min(r, RC) / RC) ** 4; roof = max(roof if r <= RC + .3 else 0, 68 if c else 0); roof = int(round(roof))
            if r > RC + .3 and not c:          # the wall, ribs every fifteen degrees
                rib = abs((math.degrees(ang(x, z)) + 3.75) % 15 - 3.75) < 2.4
                for y in range(PIT - 5, DOME + 2): fe(x, y, z, "riveted_iron" if rib else "iron_plating", .30 - .2 * (y - PIT) / 40) if (rib or nz(x, y, z) < .84) else one(x, y, z, "deepslate_bricks")
                continue
            air(x, PIT + 1, z, x, roof, z)
            for y in range(roof + 1, max(roof + 3, DOME + 3)):
                if r > SH + 2: fe(x, y, z, "riveted_iron" if (x - CX) % 7 == 0 else "iron_plating", .12)
            box(x, PIT - 5, z, x, PIT, z, "polished_deepslate")
            if r <= RA + .3: fe(x, PIT, z, "riveted_iron" if abs(r - 15) < .6 or abs(r - RA) < .8 or r < 4 else "iron_plating", .02 + .1 * nz(x, PIT + 1, z))
            elif r <= RL + .3: pass
            elif not c or r <= RC - .5: box(x, PIT + 1, z, x, PIT + 4, z, "polished_deepslate"); fe(x, PIT + 4, z, "iron_plating" if r > RG + .7 else "riveted_iron", .1); (one(x, PIT + 5, z, "iron_bars") if r <= RG + .7 else None)
            if r > SH + 3 and (abs(x - CX) in (0, 21) or abs(z - CZ) in (0, 21)) and r < RC: fe(x, roof, z, "iron_girder", .1)
    lava = lambda x, z: (one(x, PIT - 1, z, "lava", liquid_depth=0), one(x, PIT - 2, z, "lava", liquid_depth=0), air(x, PIT, z, x, PIT + 4, z))
    for x, z in disc(RL):          # the ring
        if R(x, z) > RA + .3: lava(x, z); air(x, PIT + 5, z, x, PIT + 7, z)
    return lava
def channels(lava):
    half_ = 3
    for z in range(-4, 7):          # from the crucible to where it parts
        for x in range(CX - half_ - 1, CX + half_ + 2):
            if R(x, z) <= RL + .3: continue
            air(x, PIT + 1, z, x, PIT + 6, z); box(x, PIT - 5, z, x, PIT, z, "polished_deepslate"); lava(x, z) if abs(x - CX) <= half_ else fe(x, PIT, z, "riveted_iron", .2)
    # the crucible: a pot of iron, as wide as a house, on two arms in the wall, and its lip
    cz, y0, y1, r1 = -9, 44, 62, 9
    for y in range(y0, y1 + 1):
        r = r1 if y > y0 + 5 else r1 - (y0 + 5 - y) * 1.1
        for a in range(-10, 11):
            for b in range(-10, 11):
                d = math.hypot(a, b)
                if d <= r + .3: (fe(CX + a, y, cz + b, "riveted_iron" if y in (y0 + 6, y1 - 1, y0 + 12) else "iron_plating", .22) if d > r - 1.4 or y < y0 + 2 else one(CX + a, y, cz + b, "lava", liquid_depth=0) if y in (y1 - 3, y1 - 2) else one(CX + a, y, cz + b, "magma") if y == y1 - 4 else one(CX + a, y, cz + b, "blackstone") if y < y1 - 4 else air(CX + a, y, cz + b))
    for s in (-1, 1): feb(CX + s * 10, 52, cz - 1, CX + s * 16, 54, cz + 1, "riveted_iron", .1); feb(CX + s * 10, 51, cz - 2, CX + s * 11, 55, cz + 2, "riveted_iron", .05)
    for z in range(cz + 7, cz + 12):          # the lip
        for x in range(CX - 2, CX + 3): fe(x, y1 - 3, z, "riveted_iron", .2); (fe(x, y1 - 2, z, "riveted_iron", .2) if abs(x - CX) == 2 else one(x, y1 - 2, z, "lava", liquid_depth=0))
    zf = cz + 12
    for x in range(CX - 1, CX + 2): one(x, y1 - 2, zf, "lava", liquid_depth=0); box(x, PIT, zf, x, y1 - 3, zf, "flowing_lava", liquid_depth=8)
    for x in range(CX - 2, CX + 3): fe(x, y1 - 2, zf + 1, "riveted_iron", .2); (fe(x, y1 - 2, zf, "riveted_iron", .2) if abs(x - CX) == 2 else None)          # it pours out from under its lip
    [box(CX + a, y1 + 1, cz + b, CX + a, 67, cz + b, "iron_chain", pillar_axis="y") for a, b in ((-8, 0), (8, 0), (0, -8))]
    # and out: where both arms have met it leaves through a tunnel to the foot of the cliff, and falls into the quarry
    quarry(); zf = next(z for z in range(CZ + RC + 4, NZ - ZA) if T.now(CX, PIT, z) == "air" and T.now(CX, PIT + 7, z) == "air" and T.now(CX, 50, z) == "air"); zc = zf - 2
    for z in range(CZ + RL - 1, zf):
        for x in range(CX - half_ - 2, CX + half_ + 3):
            if R(x, z) <= RL + .3: continue
            a = abs(x - CX); feb(x, PIT - 4, z, x, PIT - 3, z, "iron_plating", .3)
            if a <= half_: lava(x, z); air(x, PIT + 5, z, x, PIT + 7 - (a > 1) - (a > 2), z); (fe(x, PIT + 8 - (a > 1) - (a > 2), z, "riveted_iron", .3) if R(x, z) > RC else None)
            else: feb(x, PIT - 2, z, x, PIT + (6 if R(x, z) > RC - 1 else 0), z, "riveted_iron", .3)
            if R(x, z) > RC and abs(R(x, z) - RC - 1.5) < .8 and a <= half_ and a % 2: box(x, PIT, z, x, PIT + 6, z, "iron_bars")
    for x in range(CX - half_, CX + half_ + 1):          # the fall, and its bed down to the lake of slag
        one(x, PIT - 1, zf, "lava", liquid_depth=0); fe(x, PIT - 2, zf - 1, "riveted_iron", .3); box(x, QF + 1, zf, x, PIT - 2, zf, "flowing_lava", liquid_depth=8); air(x, PIT, zf, x, PIT + 6, zf)
    for a in (-1, 1): fe(CX + a * (half_ + 1), PIT - 1, zf, "riveted_iron", .3); fe(CX + a * (half_ + 1), PIT, zf, "riveted_iron", .3); box(CX + a * (half_ + 1), QF + 1, zf, CX + a * (half_ + 1), PIT - 2, zf, "blackstone")
    for x in range(CX - half_, CX + half_ + 1): fe(x, PIT - 1, zf + 1, "riveted_iron", .3); air(x, PIT, zf + 1, x, PIT + 6, zf + 1)
    k = {(x, z) for x in range(CX - 20, CX + 21) for z in range(zf, QZ + 20) if math.hypot(x - CX, z - QZ) <= 12 + 3 * nz(x, 20, z) or abs(x - CX) <= half_ and z <= QZ}
    for x, z in {(x + a, z + b) for x, z in k for a in (-1, 0, 1) for b in (-1, 0, 1)}:
        box(x, QF - 2, z, x, QF - 2, z, "blackstone")
        if (x, z) in k: one(x, QF - 1, z, "lava", liquid_depth=0); one(x, QF, z, "lava", liquid_depth=0)
        else: box(x, QF - 1, z, x, QF, z, "magma" if nz(x, 24, z) > .62 else "blackstone")
QZ, QR, QF = 123, 27, 28          # the quarry: its middle, its radius, the block one stands on at the bottom
def quarry():
    """What they dug at the foot of the cliff: a round hole, one road winding down its wall in a single turn. It begins out in the basin and ends beside the lake of slag."""
    lip = int(np.median([T.high(CX + a, QZ + QR + 3) for a in range(-3, 4)])); deep = lip - QF; begin = math.radians(100)
    for x in range(CX - QR - 1, CX + QR + 2):
        for z in range(QZ - QR - 1, QZ + QR + 2):
            r = math.hypot(x - CX, z - QZ); h = T.high(x, z)
            if r > QR + .3: continue
            t = ((math.atan2(z - QZ, x - CX) - begin) % (2 * math.pi)) / (2 * math.pi); road = lip - int(round(deep * min(1, t / .93)))
            if r <= QR - 4: y = QF
            else: y = max(QF, min(road, h) if t < .05 else road)
            air(x, y + 1, z, x, max(h + 2, y + 6, lip + 2), z)
            if r > QR - 4:
                if not T.solid(x, y, z) or not T.solid(x, y - 1, z): box(x, max(2, y - 3), z, x, y, z, "rock")
                one(x, y, z, "smooth_red_sandstone" if nz(x, y, z) > .5 else "red_sandstone")
                if r < QR - 3 and y > QF + 1 and round(t * 90) % 9 == 0: fe(x, y + 1, z, "iron_girder", .2)
            elif nz(x, 21, z) > .6: one(x, y, z, "gravel")
            else: one(x, y, z, "basalt" if nz(x, 22, z) > .5 else "blackstone")
    T.sites["quarry"] = [CX - 1, lip + 1, QZ + QR + 2]; T.sites["quarry"][1] = T.high(CX - 1, QZ + QR + 2) + 1; T.sites["outflow"] = [CX - 2, QF + 1, QZ + QR - 7]
def ways():
    """from the cage of the ramp over a hanging bridge to the wall, down along the wall to the gallery, over two bridges to him"""
    y = CAGE; d0 = CX - SH - 1
    for x in range(CX - RC + 1, CX - CORE - 1):
        for z in range(CZ - 1, CZ + 2):
            if R(x, z) > CORE + .9: fe(x, y, z, "iron_grating", .1); air(x, y + 1, z, x, y + 3, z)
        if R(x, CZ) > SH + 1 and x > CX - RC + 4:
            for s in (-2, 2): fe(x, y, CZ + s, "iron_girder", .1); one(x, y + 1, CZ + s, "iron_bars")
            if (x - CX) % 7 == 0: [box(x, y + 2, CZ + s, x, int(DOME - 5 * (R(x, CZ + s) / RC) ** 4) - 1, CZ + s, "iron_chain", pillar_axis="y") for s in (-2, 2)]
    for x, z in disc(SH - .2):          # the last round of the ramp ends on a ring of its own
        if CORE + .4 <= R(x, z): 
            for q in range(CAGE - 1, CAGE + 1): None
            t = (ang(x, z) - TURN0) % (2 * math.pi)
            if not T.solid(x, CAGE, z) and not T.solid(x, CAGE + 1, z): fe(x, CAGE, z, "iron_grating", .1); (one(x, CAGE + 1, z, "iron_bars") if R(x, z) < CORE + 1.4 or R(x, z) > SH - 1.3 and abs(z - CZ) > 1 else None)
    for a in range(0, 360, 30):          # what it hangs on
        x, z = CX + round((SH - .6) * math.cos(math.radians(a))), CZ + round((SH - .6) * math.sin(math.radians(a)))
        for q in range(CAGE + 1, DOME + 1):
            if not T.solid(x, q, z) and abs(z - CZ) > 2: one(x, q, z, "iron_chain", pillar_axis="y")
    slope = 18.; wall = [(x, z) for x, z in disc(RC) if R(x, z) > RC - 3.6]
    for x, z in wall:
        t = (math.pi - ang(x, z)) % (2 * math.pi)          # from the bridge in the west round over the south... the way goes against the clock
        y2 = 2 * (CAGE + 1) - int(round(t * slope * 2))
        if y2 <= 2 * (PIT + 5) or t > 2.2: continue
        q = half(x, y2, z); air(x, q + 1, z, x, q + 4, z)
        if R(x, z) < RC - 2.6: one(x, q + 1, z, "iron_bars")
        if y2 % 2: fe(x, q - 1, z, "iron_girder", .2)
    for s in (-1, 1):          # the two bridges to the arena: four down over the molten iron
        for z in range(CZ - 2, CZ + 3):
            for k, d in enumerate(range(RG + 1, RA, -1)):
                x = CX + s * d; h = max(PIT, PIT + 4 - max(0, k - 1)); air(x, PIT + 1, z, x, PIT + 8, z)
                if abs(z - CZ) == 2: feb(x, max(PIT + 1, h), z, x, h + 1, z, "iron_girder", .1); continue
                if k < 1: fe(x, PIT + 4, z, "iron_grating", .1); continue
                step(x, PIT + 5 - k, z, (s, 0), "polished_blackstone_brick") if 5 - k > 0 else fe(x, PIT, z, "iron_grating", .1)
                if 5 - k > 1: fe(x, PIT + 4 - k, z, "iron_grating", .1)
def furnish():
    """five stumps for him to run into, the beam he hangs from, the console, the line of lamps up to the lid"""
    for i, (a, r) in enumerate(((20, 19), (95, 17), (160, 20), (232, 18), (300, 20))):
        x, z = CX + round(r * math.cos(math.radians(a))), CZ + round(r * math.sin(math.radians(a))); h = (6, 4, 7, 5, 6)[i]
        for p in (0, 1):
            for q in (0, 1): feb(x + p, PIT + 1, z + q, x + p, PIT + h - (p + q > 1), z + q, "riveted_iron" if i % 2 else "iron_plating", .25)
    for s in (-2, 0, 2):
        feb(CX + s, DOME + 1, CZ - SH - 1, CX + s, DOME + 1, CZ + SH + 1, "riveted_iron", .05); feb(CX + s, DOME + 2, CZ - SH - 1, CX + s, DOME + 2, CZ + SH + 1, "iron_girder", .05)
    for a, b, y in CHAIN: box(CX + a, y, CZ + b, CX + a, DOME, CZ + b, "iron_chain", pillar_axis="y")
    x, z = CX + 20, CZ + 20          # the console: a lever that closes a real circuit
    feb(x - 1, PIT + 1, z, x + 1, PIT + 1, z, "riveted_iron", -.2); feb(x - 1, PIT + 2, z, x + 1, PIT + 2, z, "iron_plating", -.3); one(x, PIT + 3, z, "redstone_lamp"); one(x, PIT + 2, z - 1, "lever", lever_direction="north", open_bit=False); T.sites["console"] = [x, PIT + 1, z - 2]
    line = []
    for y in list(range(PIT + 7, 66, 5)):          # up the wall of the chamber in the south-east ...
        a = math.radians(45); x1, z1 = CX + round((RC + 1.2) * math.cos(a)), CZ + round((RC + 1.2) * math.sin(a)); one(x1, y, z1, "redstone_lamp"); fe(x1 + 1, y, z1 + 1, "riveted_iron"); line.append([[x1, y, z1], [x1 + 1, y, z1 + 1 - 1]])
    for y in range(DOME + 5, TOP - 2, 6): x1, z1 = CX + 9, CZ + 9; one(x1, y, z1, "redstone_lamp"); line.append([[x1, y, z1], [x1 + 1, y, z1]])          # ... and up the shaft
    global LINE; LINE = line
    for a in range(0, 360, 30):          # a few lanterns that still burn on the gallery
        x, z = CX + round((RC - .6) * math.cos(math.radians(a + 12))), CZ + round((RC - .6) * math.sin(math.radians(a + 12)))
        if not T.solid(x, PIT + 5, z): one(x, PIT + 5, z, "soul_lantern", hanging=False)
    T.sites["bridge"] = [CX - 24, CAGE + 1, CZ]; T.sites["gallery"] = [CX + RC - 3, PIT + 5, CZ]; T.sites["arena"] = [CX + 24, PIT + 1, CZ]
CHAIN = (); LINE = []          # no chains of blocks any more: they go to the walls now, and a chain of blocks cannot run aslant (qol:ares_5, tools/ares/wall_chains.py; his word, 2027-01-01, 21:56)
def bars():
    """iron bars know their neighbours by state; placed from a file nobody tells them"""
    full = np.where(T.grid > 0, T.grid, T.ground); base = [n.split("{")[0] for n in T.names]; holds = np.array([b not in ("", "air", "lava", "flowing_lava", "lantern", "soul_lantern", "iron_chain", "lever") and not b.endswith(("_slab", "_stairs")) for b in base]); k = [i for i, b in enumerate(base) if b == "iron_bars"]; cells = np.argwhere(np.isin(T.grid, k))
    for a, b, y in cells:
        st = {}
        for n, (p, q) in dict(east=(1, 0), west=(-1, 0), south=(0, 1), north=(0, -1)).items(): i, j = a + p, b + q; st["minecraft:connection_" + n] = bool(0 <= i < NX and 0 <= j < NZ and holds[full[i, j, y]])
        T.grid[a, b, y] = T.ident("iron_bars", **st)
def master():
    global N, M
    T.names[:], T.states[:] = ["", "air"], [None, {}]; [v.clear() for v in (T.chests, T.spawns, T.sites, T.houses, T.MINE)]; load(); T.N = N = smooth_noise(64, 6, (NX, NZ, NY)); M = smooth_noise(65, 2, (NX, NZ, NY))
    hall(); lava = chamber(); channels(lava); shaft(); rooms(); lid(); ways(); furnish()
    if "minecraft:connection_east" in json.load(open(os.path.join(HERE, "..", "tools", "blocks.json")))["blocks"]["iron_bars"]: bars()
    return T.grid

# ---------------- proofs ----------------
def walk(start, lid_open=False):
    """Where a player can go who climbs one block and falls three, and keeps out of the lava."""
    full = np.where(T.grid > 0, T.grid, T.ground); base = [n.split("{")[0] for n in T.names]; go = np.array([b in ("air", "lever", "soul_lantern", "lantern") for b in base]); no = np.array([b in ("iron_bars", "lava", "flowing_lava", "magma", "iron_chain") for b in base]); slab = np.array([b.endswith("_slab") for b in base]); P, F, S = go[full], ~go[full] & ~no[full], slab[full]
    s = (start[0] + XA, start[2] + ZA, start[1]); assert P[s] and F[s[0], s[1], s[2] - 1], ("start blocked", start, T.now(*start)); seen = np.zeros(full.shape, bool); seen[s] = True; q = deque([s])
    while q:
        a, b, c = q.popleft()
        for i, j in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
            if not (0 <= i < NX and 0 <= j < NZ): continue
            for k in (c + 1, c, c - 1, c - 2, c - 3):
                if not 2 < k < NY - 3 or not F[i, j, k - 1]: continue
                if not (P[i, j, k] and P[i, j, k + 1]) or k > c and not P[a, b, c + 2] or k < c and not P[i, j, k:c + 2].all(): break
                if not seen[i, j, k]: seen[i, j, k] = True; q.append((i, j, k))
                break
    return seen
def check():
    for x, z in disc(CORE): one(x, TOP - 2, z, "stone")          # shut: whoever is down there with him still has the ramp
    shut_ = walk(T.sites["arena"]); g = T.sites["gate"]; assert shut_[g[0] + XA, g[2] + ZA, g[1]], "with the lid shut there is no way home"
    for x, z in disc(CORE): air(x, TOP - 2, z, x, TOP - 2, z)
    seen = walk(T.sites["gate"]); at = lambda p: seen[p[0] + XA, p[2] + ZA, p[1]]
    for k, p in T.sites.items():
        if k not in ("outflow", "quarry"): assert at(p), ("cannot be walked to", k, p, T.now(*p), T.now(p[0], p[1] - 1, p[2]))
    back = walk(T.sites["arena"]); g = T.sites["gate"]; assert back[g[0] + XA, g[2] + ZA, g[1]], "from the arena there is no way home"
    dug = walk(T.sites["quarry"]); q = T.sites["outflow"]; assert dug[q[0] + XA, q[2] + ZA, q[1]], "no way down into the quarry"
    lost = [c for c in T.chests if not any(seen[c[0] + a + XA, c[2] + b + ZA, c[1]] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]; assert not lost, lost
    full = np.where(T.grid > 0, T.grid, T.ground); base = [n.split("{")[0] for n in T.names]; lava = np.array([b == "lava" for b in base])[full]; hold = np.array([b not in ("air", "iron_bars", "iron_chain", "lever", "soul_lantern", "") for b in base])[full]; leaks = []
    for a, b, c in np.argwhere(lava):
        for p, q, r in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1)):
            i, j, k = a + p, b + q, c + r
            if 0 <= i < NX and 0 <= j < NZ and not hold[i, j, k]: leaks.append((int(a) - XA, int(c), int(b) - ZA, T.names[full[i, j, k]])); break
    assert not leaks, ("the iron runs out", len(leaks), leaks[:8])
    clear = [(x, y, z) for x, z in disc(20) for y in range(PIT + 1, PIT + 36) if T.solid(x, y, z) and R(x, z) < (12 if y < PIT + 12 else 9 if y < CAGE - 1 else 7.5)]; assert not clear, ("something stands where he hangs", clear[:4])
    used = len(set(np.unique(T.grid))); assert len(T.names) < 255, len(T.names); return dict(cells=int(seen.sum()), chests=len(T.chests), blocks=int((T.grid > 1).sum()), cut=int((T.grid == 1).sum()), kinds=used)
def emit():
    master(); proof = check(); pieces = []; base = [n.split("{")[0] for n in T.names]
    for i in range(0, NX, 16):
        for j in range(0, NZ, 16):
            part = T.grid[::-1, ::-1][i:i + 16, j:j + 16]; ys = np.nonzero(part.any((0, 1)))[0]
            if not len(ys): continue
            lo, hi = int(ys[0]), int(ys[-1]) + 1; arr = part[:, :, lo:hi].transpose(0, 2, 1); used = sorted(int(v) for v in np.unique(arr) if v); lut = np.full(256, -1, "<i4")
            for k, v in enumerate(used): lut[v] = k
            G.write(f"structures/qol/factory_{i // 16}_{j // 16}.mcstructure", G.structure(lut[arr], [G.block(base[v] if ":" in base[v] else "minecraft:" + base[v], **turned(T.states[v])) for v in used])); pieces.append([i // 16, j // 16, lo])
    data(pieces); print("factory:", len(pieces), "pieces,", proof)
def data(pieces):
    d = lambda v: json.dumps(v, separators=(",", ":")); m = away(CX, PIT + 1, CZ); q = away(NX - 1 - XA, 0, NZ - 1 - ZA)
    G.write("scripts/mars_factory_data.js", "// GENERATED by mars_factory.py. Do not edit by hand. Cells are dx, dz from the landing pad; y as in the world.\n"
        f"export const CORNER = [{q[0]}, {q[2]}];\nexport const PIECES = {d(pieces)};   // [chunk x, chunk z from the corner, lowest y]: structure qol:factory_x_z\nexport const CHESTS = {d([away(*c[:3]) + c[3:] for c in T.chests])};\nexport const SITES = {d({k: away(*v) for k, v in T.sites.items()})};\n"
        f"export const PITMID = {d(m)};   // the middle of the arena, where one stands\nexport const ARENA = {RA};\nexport const LID = {d(dict(x=m[0], y=TOP - 2, z=m[2], r=CORE))};   // the two leaves over the shaft\nexport const CHAINS = {d([[*[p - q for p, q in zip(away(CX + a, 0, CZ + b), away(CX, 0, CZ))][::2], y, DOME] for a, b, y in CHAIN])};\nexport const LEVER = {d(away(CX + 20, PIT + 2, CZ + 19))};\nexport const LAMP = {d(away(CX + 20, PIT + 3, CZ + 20))};\nexport const LINE = {d([[away(*a), away(*b)] for a, b in LINE])};   // lamp after lamp up to the lid: [the lamp, the cell behind it that is given power]\n", "w")
if __name__ == "__main__":
    master(); np.savez_compressed(sys.argv[1], grid=np.where(T.grid > 0, T.grid, T.ground), names=np.array(T.names)) if len(sys.argv) > 1 else None; print(check())
