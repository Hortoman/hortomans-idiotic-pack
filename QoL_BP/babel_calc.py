#!/usr/bin/env python3
"""Tower of Babel (docs/BABEL.md): the master model as PARAMETERS, with proofs.  Pure Python, no game.
Run:  python3 babel_calc.py                 the COMPACT scale (the default plan)
      python3 babel_calc.py --scale grand   the big scale (about 254 wide, close to the generation limit)
      python3 babel_calc.py --e 2           try another pit growth per tier (the proof says what breaks)
The NUMBERS are not sacred (the user: "exact numbers not important"); the ARCHITECTURE is.  Change a
parameter here, rerun, and every derived number and proof follows.  Nothing here is tested in game.
Coordinates: X/Z centred on the structure centre (cells -N..N-1, "ring" = distance from the centre),
Y absolute (-64..319), ground at 64."""
import os, sys
from collections import deque

SCALES = {
    # name: tower base width, insets per side for storeys 2..38 (37 steps), rim walkway, parapet
    "compact": dict(B=96,  insets=[2] * 7 + [1] * 30, rim=2, parapet=2),
    "grand":   dict(B=156, insets=[2] * 37,           rim=3, parapet=2),
}
scale = sys.argv[sys.argv.index("--scale") + 1] if "--scale" in sys.argv else "compact"
P = dict(SCALES[scale])
E = int(sys.argv[sys.argv.index("--e") + 1]) if "--e" in sys.argv else 3     # pit growth per side per tier

# ---- vertical (fixed by the game) ----
Y_MIN, Y_MAX = -64, 319
GROUND = int(os.environ.get("BABEL_RIM", "64"))     # 2.3.0: the rim height (64 / 88 / 112 = the three terrain variants); the pit ALWAYS reaches the world floor (Y -64, bedrock)
STOREYS, STOREY_H, CROWN_H = int(os.environ.get("BABEL_S", "38")), 10, 4      # 2.3.0: BABEL_S = 38 / 36 / 34 storeys for the three terrain variants (rim 64 / 84 / 104)
if scale == "compact" and STOREYS != 38:                    # same top width (8) with fewer storeys: more 2-steps
    _n = STOREYS - 1; _a = 44 - _n; P["insets"] = [2] * _a + [1] * (_n - _a)
TIERS = 13                                         # 12 of 10 layers + 1 of 8: 128 layers, Y -64..63
LIMIT = 128                                        # jigsaw: structure must stay within +-128 of its start piece

def widths():
    w, out = P["B"], []
    for n in range(STOREYS):
        out.append(w)
        if n < len(P["insets"]): w -= 2 * P["insets"][n]
    return out                                     # width of storey 1..38
W = widths()
def storey(n):                                     # n 1..38 -> (y0, y1, width)
    y0 = Y_MIN + STOREY_H * (n - 1)
    return y0, y0 + 9, W[n - 1]

# ---- pit ----
MOAT, QUAY = 5, 3
BASE_HALF = P["B"] // 2 + MOAT + QUAY              # open half width at the pit floor
DEPTH = GROUND - Y_MIN                             # 128 / 152 / 176 layers from the pit floor to the rim
if DEPTH == 128: TIER_H = [10] * 12 + [8]          # the original 2.2.x pit
else: TIER_H = [DEPTH // TIERS + (1 if k < DEPTH % TIERS else 0) for k in range(TIERS)]   # steeper: every tier rises 11-14 instead of 10, same footprint
assert sum(TIER_H) == DEPTH
ybot = {k: Y_MIN + sum(TIER_H[:k - 1]) for k in range(1, TIERS + 1)}
MOAT_BED = 1                                       # 2.2.6: tier 1 stands one layer higher so the moat (water, 1 deep) sits BELOW the quay: bed at the world floor -64, quay floor -63
walk = {k: ybot[k] + 1 for k in ybot}; walk[1] += MOAT_BED; walk[TIERS + 1] = GROUND
rise = {k: walk[k + 1] - walk[k] for k in range(1, TIERS + 1)}
R = {k: BASE_HALF - 1 + E * (k - 1) for k in range(1, TIERS + 1)}   # last open ring of tier k
RIM, PAR = P["rim"], P["parapet"]
HALF_OUT = R[TIERS] + 1 + RIM + PAR                # half width of the whole structure

def ring(x, z):
    ax = x if x >= 0 else -x - 1
    az = z if z >= 0 else -z - 1
    return max(ax, az), ax, az

def ramp_s(a, k):                                  # sawtooth: valley 2, up h, peak 2, down h
    h = rise[k]; p = a % (2 * h + 4)
    if p < 2: return 0
    if p < 2 + h: return p - 1
    if p < 4 + h: return h
    return max(h - (p - (4 + h)) - 1, 0)

def surface(x, z):
    r, ax, az = ring(x, z)
    if r >= HALF_OUT or r > R[TIERS] + RIM: return None          # parapet / outside
    if r > R[TIERS]: return GROUND                                # rim walkway
    k = 1
    while R[k] < r: k += 1
    base = walk[k]
    if r >= R[k] - 1 and abs(ax - az) >= 4:                       # the 2-wide ramp, not in the corners
        return base + ramp_s(min(ax, az), k)
    return base

def bfs():
    start = (0, R[TIERS] + 1); seen = {start}; q = deque([start]); low = GROUND
    while q:
        x, z = q.popleft(); s = surface(x, z)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, z + dz)
            if n in seen: continue
            t = surface(*n)
            if t is None or abs(t - s) > 1: continue
            seen.add(n); q.append(n); low = min(low, t)
    return seen, low

def pieces():
    cuts = [-96, -32, 32, 96] if HALF_OUT <= 96 else [-128, -96, -32, 32, 96, 128]
    return cuts

def main():
    ok = True
    print(f"== SCALE {scale}: tower base {P['B']}, pit growth {E}/tier, rim {RIM}, parapet {PAR}")
    print(f"== vertical: {Y_MAX - Y_MIN + 1} layers (Y {Y_MIN}..{Y_MAX}); {STOREYS} storeys x {STOREY_H} + crown {CROWN_H}")
    assert STOREYS * STOREY_H + CROWN_H == 384
    print("== tower widths: storey 1 %d, 7 %d, 13 %d (Y %d..%d), 25 %d, 38 %d; crown %d wide at Y 316..319"
          % (W[0], W[6], W[12], storey(13)[0], storey(13)[1], W[24], W[37], max(W[37] - 4, 2)))
    if W[37] < 6: ok = False; print("   !! top storey too narrow")
    print(f"== pit floor: tower {P['B']} + moat {MOAT} + quay {QUAY} each side = {2 * BASE_HALF} wide")
    for k in (1, 2, 7, 12, 13):
        print(f"   tier {k:2d}: floor layer {ybot[k]:4d}, standing {walk[k]:4d}, rise {rise[k]:2d}, open width {2 * (R[k] + 1)}")
    print(f"== pit top {2 * (R[TIERS] + 1)}; whole structure {2 * HALF_OUT} wide (half {HALF_OUT}); jigsaw limit +-{LIMIT}: "
          f"{'FITS' if HALF_OUT <= LIMIT else 'TOO WIDE'}, spare {LIMIT - HALF_OUT} per side")
    if HALF_OUT > LIMIT: ok = False
    seen, low = bfs()
    reach = any(surface(x, z) == walk[1] for (x, z) in seen)
    print(f"== walk proof (all four faces, ramp module): {len(seen)} cells reachable from the rim, lowest {low}, "
          f"floor {walk[1]} -> {'ROUTE OK' if reach else 'NO ROUTE'}")
    if not reach: ok = False
    # north face without ramps (pavilion): keep the three others, check the rim still reaches the floor
    global surface_orig
    surface_orig = surface
    def surface_n(x, z):
        r, ax, az = ring(x, z)
        if az > ax and z >= 0 and r >= 0:                         # north half-face (z >= 0 taken as north)
            k = 1
            while r <= R[TIERS] and R[k] < r: k += 1
            if r <= R[TIERS]: return walk[k]
        return surface_orig(x, z)
    globals()["surface"] = surface_n
    s2, l2 = bfs()
    globals()["surface"] = surface_orig
    print(f"   north face WITHOUT ramps (pavilion there): {'still reaches the floor' if l2 == walk[1] else 'CANNOT reach the floor'} ({len(s2)} cells)")
    if l2 != walk[1]: ok = False
    pit = sum((2 * (R[k] + 1)) ** 2 * (10 if k < TIERS else 7) for k in range(1, TIERS + 1))
    box = (2 * HALF_OUT) ** 2 * 128
    tw = sum((w * w - max(w - 6, 0) ** 2) * 10 + w * w for w in W)
    print(f"== volumes: pit air ~{pit:,}; solid fill ~{box - pit:,}; tower solid ~{tw:,} (3-thick walls + floor slabs)")
    cuts = pieces(); n = len(cuts) - 1
    full = sum((cuts[i + 1] - cuts[i]) * (cuts[j + 1] - cuts[j]) * 384 for i in range(n) for j in range(n))
    print(f"== pieces: {n} x {n} = {n * n}; columns {[(cuts[i], cuts[i + 1] - 1) for i in range(n)]}; "
          f"if every piece were full height {full:,} cells ~ {full * 8 / 1e6:,.0f} MB uncompressed (zipped far less)")
    print("ALL PROOFS PASS" if ok else "PROOF FAILED for these settings")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
