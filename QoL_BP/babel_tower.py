#!/usr/bin/env python3
"""Tower of Babel, REAL build (docs/BABEL.md B5 + B6 in one go, 2.2.6).  OFFLINE tool, pure Python + numpy.
ONE master function (`master()`) turns the parameters of babel_calc.py into every block of the 192 x 192 x 384 structure
(cells x -96..95, z -96..95, y -64..319), then `pieces()` cuts it into the 3 x 3 pieces of 64 x 384 x 64 that the ghost
layout (babel_gen.py) already proved on paper.  babel_gen.py calls `build_tower()`.  Nothing here is tested in game.
Palette: sandstone / terracotta / moss / gold / sea lanterns (B8 will refine).  Not built yet: north pavilion, waterfalls (B7)."""
import sys
import numpy as np
import babel_calc as C
import babel_gen as G

X0 = 96                                   # array index = coordinate + 96
NX = NZ = 192; NY = 10 * C.STOREYS + 4                   # y index = Y + 64
GROUND_IDX = C.GROUND + 64                # layer index of Y 64
AIR_TOP = 10 * C.STOREYS + 3                        # air is carved up to Y 110 over the pit opening
SEAM_Y = 45                               # jigsaw height inside every piece (local layer; Y -19: air in the master, checked)

# ---------------- palette ----------------
BL = {}                                   # key -> palette entry
def reg(key, b): BL[key] = b; return b
reg("air", G.block("minecraft:air")); reg("stone", G.block("minecraft:stone"))
reg("cut", G.block("minecraft:cut_sandstone")); reg("smooth", G.block("minecraft:smooth_sandstone"))
reg("sand", G.block("minecraft:sandstone")); reg("brick", G.block("minecraft:stone_bricks"))
reg("orange", G.block("minecraft:orange_terracotta")); reg("cyan", G.block("minecraft:cyan_terracotta"))
reg("gold", G.block("minecraft:gold_block")); reg("moss", G.block("minecraft:moss_block"))
reg("lamp", G.block("minecraft:sea_lantern"))
reg("azalea", G.block("minecraft:azalea_leaves", persistent_bit=True, update_bit=False))
reg("fazalea", G.block("minecraft:flowering_azalea_leaves", persistent_bit=True, update_bit=False))
reg("mossy", G.block("minecraft:mossy_stone_bricks")); reg("cracked", G.block("minecraft:cracked_stone_bricks"))
reg("cobble", G.block("minecraft:cobblestone")); reg("deep", G.block("minecraft:deepslate_bricks")); reg("web", G.block("minecraft:web"))
reg("carpet", G.block("minecraft:red_carpet")); reg("shelf", G.block("minecraft:bookshelf"))
reg("lapis", G.block("minecraft:lapis_block")); reg("water", G.block("minecraft:water", liquid_depth=0))
for d, name in enumerate(("E", "W", "S", "N")):        # weirdo_direction 0 east 1 west 2 south 3 north = direction of ASCENT (tall side)
    reg("stair" + name, G.block("minecraft:sandstone_stairs", weirdo_direction=d, upside_down_bit=False))
KEYS = list(BL)                           # id 0 = void (keeps the world); id i+1 = KEYS[i]
ID = {k: i + 1 for i, k in enumerate(KEYS)}
AIRID = ID["air"]

def new_grid(): return np.zeros((NX, NZ, NY), dtype=np.uint8)      # [x, z, y]

# ---------------- the master function ----------------
def column_info(x, z):
    """(standing height S or None, ramp info or None) for the cell (x, z); mirrors babel_calc.surface() but also tells the ramp axis."""
    r, ax, az = C.ring(x, z)
    s = C.surface(x, z)
    if s is None or r > C.R[C.TIERS]: return s, None
    k = 1
    while C.R[k] < r: k += 1
    if r >= C.R[k] - 1 and abs(ax - az) >= 4:
        a = min(ax, az)
        if ax > az: inc = 2 if z >= 0 else 3            # east / west face: the strip runs along z
        else: inc = 0 if x >= 0 else 1                  # north / south face: along x
        up_f = C.ramp_s(a + 1, k) - C.ramp_s(a, k); up_b = C.ramp_s(a - 1, k) - C.ramp_s(a, k)
        if up_f == 1: face = inc
        elif up_b == 1: face = {0: 1, 1: 0, 2: 3, 3: 2}[inc]
        else: face = None
        return s, face
    return s, None

def pit(g):
    """Solid fill, ledges, ramps, moat, rim, parapet, air above the opening."""
    HALF = C.HALF_OUT
    tower_r = C.P["B"] // 2; moat_r = tower_r + C.MOAT
    for x in range(-HALF, HALF):
        for z in range(-HALF, HALF):
            i, j = x + X0, z + X0
            r, ax, az = C.ring(x, z)
            s, face = column_info(x, z)
            if s is None:                                          # parapet: solid to the ground, two layers above
                g[i, j, 0:GROUND_IDX] = ID["stone"]; g[i, j, GROUND_IDX - 2:GROUND_IDX] = ID["cut"]
                g[i, j, GROUND_IDX:GROUND_IDX + C.PAR] = ID["cut"]
                continue
            top = s - 1 + 64                                       # layer index of the topmost solid block
            if tower_r <= r < moat_r:                              # the moat: bed at the world floor, one layer of water
                g[i, j, 0] = ID["stone"]; g[i, j, 1] = ID["water"]; top = 1
            else:
                g[i, j, 0:top + 1] = ID["stone"]
                lo = max(0, top - max(C.rise.values()) - 1)
                kk = 1
                while kk < C.TIERS and C.R[kk] < r: kk += 1
                g[i, j, lo:top] = ID["brick"] if kk % 2 == 0 else ID["cut"]          # 2.2.8 (B8): risers alternate stone brick / cut sandstone
                if face is None: g[i, j, top] = ID["smooth"]
                else: g[i, j, top] = ID["stair" + "EWSN"[face]]
                if face is None and r >= moat_r and ax % 8 == 4 and az % 8 == 4: g[i, j, top] = ID["lamp"]   # ledge lanterns on an 8 grid
            up = min(top + 1, NY - 1)
            g[i, j, up:AIR_TOP + 1] = AIRID                        # air above: nothing can roof the pit over
    # four bridges over the moat, flush with the quay, and quay-level deck
    for a in range(-2, 2):
        for rr in range(tower_r, moat_r):
            for (x, z) in ((a, rr), (a, -rr - 1), (rr, a), (-rr - 1, a)):
                g[x + X0, z + X0, 1] = ID["cut"]

def storey_masks():
    ix = np.arange(-X0, X0); AX = np.where(ix >= 0, ix, -ix - 1)
    return np.maximum(AX[:, None], AX[None, :]), AX            # ring r(x, z), ax (broadcast)

RING = [(-2, -2), (-1, -2), (0, -2), (0, -1), (0, 0), (0, 1), (-1, 1), (-2, 1), (-2, 0), (-2, -1)]   # 3 x 4 outline = 10 cells = one storey
CORE = [(-1, -1), (-1, 0)]
def toward(a, b):                                              # weirdo direction from cell a to cell b
    dx, dz = b[0] - a[0], b[1] - a[1]
    return {(1, 0): 0, (-1, 0): 1, (0, 1): 2, (0, -1): 3}[(dx, dz)]

def tower(g):
    R, AXarr = storey_masks()
    ix = np.arange(-X0, X0)
    for n in range(1, C.STOREYS + 1):
        y0, _, W = C.storey(n); L0 = y0 + 64; half = W // 2
        t = 3 if W >= 10 else 2
        body = R < half; wall = body & (R >= half - t); inner = body & ~wall
        # --- block material
        mat = ID["brick"] if n <= 3 else ID["cut"]          # B8: the foot of the tower is stone brick
        for ly in range(L0, L0 + 10):
            sl = g[:, :, ly]
            sl[body] = ID["air"]; sl[wall] = mat
        g[:, :, L0][body] = ID["smooth"]                       # floor slab of this storey
        band = ID["cyan"] if n % 3 == 0 else ID["orange"]
        g[:, :, L0 + 9][wall] = band                           # accent band on top of the walls
        # --- terrace: the ring outside the NEXT storey on this roof is a garden (the roof is the next floor layer)
        # (done when the next storey is placed; see below)
        # --- arches
        for ax_dir in (0, 1):                                  # 0: faces at +-x (windows run along z), 1: faces at +-z
            for a in range(-half + 5, half - 5):
                if (a % 8) in (2, 3, 4, 5):
                    rows = (2, 3, 4, 5) if (a % 8) in (2, 5) else (2, 3, 4, 5, 6)
                    for dy in rows:
                        for e in range(half - t, half):
                            for sgn in (e, -e - 1):
                                (xx, zz) = (sgn, a) if ax_dir == 0 else (a, sgn)
                                g[xx + X0, zz + X0, L0 + dy] = AIRID
        if n == 1:                                             # four gates, 6 wide, 7 high, rounded top
            for a in range(-3, 3):
                for dy in range(1, 8 if -2 <= a <= 1 else 7):
                    for e in range(half - t, half):
                        for (xx, zz) in ((e, a), (-e - 1, a), (a, e), (a, -e - 1)):
                            g[xx + X0, zz + X0, L0 + dy] = AIRID
            for (sd, sg) in ((0, 1), (0, -1), (1, 1), (1, -1)):      # B8: Ishtar-style frame, turquoise with gold studs, around each gate
                e = half - 1 if sg > 0 else -half
                for a in range(-4, 4):
                    for dy in range(1, 9):
                        if -3 <= a <= 2 and dy <= 7 and not (dy == 7 and a in (-3, 2)): continue
                        mat2 = ID["gold"] if (dy % 3 == 0 and a in (-4, 3)) else ID["cyan"]
                        if dy == 8 and a in (-1, 0): mat2 = ID["gold"]
                        xx, zz = (e, a) if sd == 0 else (a, e)
                        g[xx + X0, zz + X0, L0 + dy] = mat2
        # --- floor lamps on an 8 grid (the halls stay lit: nothing spawns), never on the stair core
        if True:
            for xx in range(-half + t + 2, half - t - 1, 8):
                for zz in range(-half + t + 2, half - t - 1, 8):
                    if abs(xx) > 4 or abs(zz) > 4: g[xx + X0, zz + X0, L0] = ID["lamp"]
    # --- terraces / roofs: roof of storey n = floor layer of storey n+1; the strip outside the storey n+1 body is moss
    for n in range(1, C.STOREYS):
        y0, _, W = C.storey(n); _, _, W2 = C.storey(n + 1)
        Lr = y0 + 64 + 10; sl = g[:, :, Lr]
        strip = (R < W // 2) & (R >= W2 // 2)
        sl[strip] = ID["moss"]
        xs, zs = np.nonzero(strip)                                  # B8: hanging-gardens planting, a fixed pseudo-random scatter
        for xi, zi in zip(xs, zs):
            h = (int(xi) * 7 + int(zi) * 13 + n * 5) % 11
            if h in (0, 4): g[xi, zi, Lr + 1] = ID["azalea"]
            elif h == 7: g[xi, zi, Lr + 1] = ID["fazalea"]
    # --- the helix stair (10 cells per storey), the core pillar, holes in the slabs above the climb
    # 2.2.7: the user reported "the hole through the floor is too small". Open the whole stairwell (the 5 x 6 block around the core)
    # through every floor slab and ceiling, so the climber never meets an underside; then the stairs go in.
    for n in range(1, C.STOREYS + 1):
        y0, _, W = C.storey(n); L0 = y0 + 64; half = W // 2; t = 3 if W >= 10 else 2
        for xx in range(-3, 2):
            for zz in range(-3, 3):
                if (xx, zz) in CORE: continue
                if xx in (-3, 1) or zz in (-3, 2): continue        # 2.3.1: the rim of the stairwell keeps its floor: it is the landing where you step off the stair onto a storey
                if max(xx if xx >= 0 else -xx - 1, zz if zz >= 0 else -zz - 1) < half - t:
                    if n > 1: g[xx + X0, zz + X0, L0] = AIRID          # storey 1's floor is the ground: it stays
                    if n < C.STOREYS: g[xx + X0, zz + X0, L0 + 10] = AIRID
    for gi in range(0, 10 * (C.STOREYS - 1)):
        cell = RING[gi % 10]; nxt = RING[(gi + 1) % 10]; L = -64 + 64 + 1 + gi           # layer index of this stair block (Y = -63 + gi)
        g[cell[0] + X0, cell[1] + X0, L] = ID["stair" + "EWSN"[toward(cell, nxt)]]
        g[cell[0] + X0, cell[1] + X0, L + 1:L + 5] = AIRID                       # 2.2.7: FOUR air layers of head room (was 2: the slab above clipped the player's head)
    top_layer = 64 + C.storey(C.STOREYS)[0] + 9
    for c in CORE: g[c[0] + X0, c[1] + X0, 1:top_layer + 1] = ID["cut"]
    # --- roof of the top storey and the crown
    y0, _, W = C.storey(C.STOREYS); Lr = y0 + 64 + 10; half = W // 2
    g[:, :, Lr][R < half] = ID["cut"]
    for k, (cy, rr) in enumerate(((1, 2), (2, 2), (3, 1))):
        g[:, :, Lr + cy][R < rr] = ID["gold"]

PX = range(-9, 9); PZ = range(-96, -83)           # the north plateau: x -9..8, z -96..-84 (rings 83..95)
LANE = (-1, 0)                                      # the 2-wide waterfall lane on the north axis
def north_works(g):
    """B7 (2.2.8): a rim-level plateau over tiers 11-13 on the north axis with the pavilion, its pool, and a waterfall that cascades
    tier by tier (a 2-wide lane of water sources set into every ledge) down to the moat.  The other three faces keep their ramps."""
    G0 = GROUND_IDX
    for x in PX:
        for z in PZ:
            i, j = x + X0, z + X0
            g[i, j, 0:G0 - 3] = ID["stone"]; g[i, j, G0 - 3:G0 - 1] = ID["cut"]; g[i, j, G0 - 1] = ID["smooth"]
            g[i, j, G0:G0 + 14] = AIRID
            if z == -84:                                    # the front cliff face, from tier 10's floor up
                lo = C.walk[10] - 1 + 64
                g[i, j, lo:G0 - 1] = ID["brick"]
                g[i, j, G0 - 2] = ID["cyan"]; g[i, j, G0 - 1] = ID["cut"]
    # pool and the spill cell: water at floor level, fed everywhere by sources (it cannot drain)
    for x in range(-3, 3):
        for z in range(-90, -83): g[x + X0, z + X0, G0 - 1] = ID["water"]
    for x in range(-4, 4):                                  # coping around the pool
        for z in (-91,):
            g[x + X0, z + X0, G0 - 1] = ID["gold"] if x in (-4, 3) else ID["cut"]
    for x in (-4, 3):
        for z in range(-90, -83): g[x + X0, z + X0, G0 - 1] = ID["cut"]
    for x in LANE:
        g[x + X0, -84 + X0, G0 - 1] = ID["water"]
    # the lane in every ledge, tiers 10 .. 2, plus the quay (tier 1) so it joins the moat
    for k in range(1, 11):
        r_in = C.R[k - 1] + 1 if k > 1 else C.P["B"] // 2 + C.MOAT
        for r in range(r_in, C.R[k] + 1):
            for x in LANE:
                i, j = x + X0, -r - 1 + X0
                top = C.walk[k] - 1 + 64
                if k == 1: top = 1
                g[i, j, top] = ID["water"]
    # the pavilion: colonnade, back wall, flat roof with a turquoise frieze, gold finial, lanterns on the column heads
    for x in (-8, -4, 3, 7):
        for z in (-94, -90, -86):
            if x in (-4, 3) and z in (-90, -86): continue    # keep the pool free
            col = g[x + X0, z + X0]
            col[G0:G0 + 6] = ID["cut"]; col[G0 + 6] = ID["gold"]; col[G0 + 7] = ID["lamp"]
    for x in PX:
        for y in range(G0, G0 + 8): g[x + X0, -95 + X0, y] = ID["brick"] if y < G0 + 6 else ID["cut"]
        g[x + X0, -95 + X0, G0 + 5] = ID["cyan"]
    for x in PX:
        for z in range(-95, -84):
            edge = x in (-9, 8) or z in (-95, -85)
            g[x + X0, z + X0, G0 + 8] = ID["cyan"] if edge else ID["smooth"]
    for x in range(-2, 2):
        for z in range(-91, -88): g[x + X0, z + X0, G0 + 9] = ID["cut"]
    g[-1 + X0, -90 + X0, G0 + 10] = ID["gold"]; g[0 + X0, -90 + X0, G0 + 10] = ID["gold"]

ROOMS = []                                   # filled by master(): the floor data for scripts/babel_rooms.js
def gatehouse(g):
    """2.3.1 (user): a small room in the north pavilion and THE entrance of the whole complex from outside: a gate through the pavilion's back wall (z -95) on the
    north axis (x -1..0), reached from the row z -96 at the edge of the footprint.  The room (the 'gatehouse', west end of the colonnade, door towards the pool path)
    is lit, carpeted and lined with bookshelves; a chest is added by script (babel_rooms.js PAVILION_CHEST)."""
    G0 = GROUND_IDX
    for x in range(-9, -4):                                   # walls x -9..-5, z -95..-90, 5 high, roof at G0+5
        for z in range(-95, -89):
            for y in range(G0, G0 + 5): g[x + X0, z + X0, y] = ID["brick"]
            g[x + X0, z + X0, G0 + 5] = ID["cut"]
    for x in range(-8, -5):                                   # interior x -8..-6, z -94..-91
        for z in range(-94, -90):
            g[x + X0, z + X0, G0:G0 + 5] = AIRID
            g[x + X0, z + X0, G0] = ID["carpet"]
            g[x + X0, z + X0, G0 - 1] = ID["smooth"]
    for z in range(-94, -90):
        g[-8 + X0, z + X0, G0 + 1] = ID["shelf"]; g[-8 + X0, z + X0, G0 + 2] = ID["shelf"]; g[-8 + X0, z + X0, G0] = ID["shelf"]
    g[-7 + X0, -92 + X0, G0 + 4] = ID["lamp"]
    for z in (-92, -91):                                      # door on the east wall, 2 wide, 3 high
        for y in range(G0, G0 + 3): g[-5 + X0, z + X0, y] = AIRID
        g[-5 + X0, z + X0, G0] = ID["carpet"]
    g[-6 + X0, -94 + X0, G0] = ID["shelf"]                     # (the chest goes on the carpet at x -7, z -93)
    # the outside gate: x -1..0, 4 high with a cyan / gold frame, a lantern over it, and two gold posts outside
    for x in (-1, 0):
        for y in range(G0, G0 + 4): g[x + X0, -95 + X0, y] = AIRID
        g[x + X0, -95 + X0, G0 - 1] = ID["cut"]
    for y in range(G0, G0 + 5):
        for x in (-2, 1): g[x + X0, -95 + X0, y] = ID["cyan"] if y % 2 else ID["gold"]
    for x in (-2, -1, 0, 1): g[x + X0, -95 + X0, G0 + 4] = ID["gold"]
    for x in (-2, 1):
        for y in range(G0, G0 + 4): g[x + X0, -96 + X0, y] = ID["cut"]
        g[x + X0, -96 + X0, G0 + 4] = ID["lamp"]

def master():
    import babel_floors as F
    g = new_grid(); pit(g); north_works(g); gatehouse(g); tower(g)
    ROOMS[:] = F.populate(sys.modules[__name__], g)
    return g

# ---------------- checks on the finished grid ----------------
def check_floors(g):
    """2.3.1 proof: from the rim a player can stand in EVERY room and on EVERY chest spot of every storey (feet one layer above the floor block)."""
    S = check.seen; bad = []; rooms = 0
    for f in ROOMS:
        L = f["y"] + 64 + 1
        for (x0, z0, w, d, k) in f["rooms"]:
            ok = any(S[x + X0, z + X0, L] for x in range(x0, x0 + w) for z in range(z0, z0 + d)); rooms += 1
            if not ok: bad.append((f["n"], "room", x0, z0))
        for (x, z) in f["chests"]:
            # a chest sits ON the feet layer, so the player stands next to it
            if not any(S[x + dx + X0, z + dz + X0, L] for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))): bad.append((f["n"], "chest", x, z))
    assert not bad, bad[:10]
    return rooms

def check(g):
    """Proofs on the REAL blocks (not on the model): stair continuity and head room; a walk from the rim to the quay."""
    solid = lambda v: v not in (0, AIRID, ID["water"])
    # helix: every stair has 2 air blocks above it and the next stair is one layer up at the neighbouring cell
    for gi in range(0, 10 * (C.STOREYS - 1)):
        cell = RING[gi % 10]; L = 1 + gi
        i, j = cell[0] + X0, cell[1] + X0
        assert g[i, j, L] == ID["stair" + "EWSN"[toward(cell, RING[(gi + 1) % 10])]], ("stair", gi)
        assert all(g[i, j, L + k] == AIRID for k in (1, 2, 3, 4)), ("head room", gi)
        n2 = RING[(gi + 1) % 10]; assert solid(g[n2[0] + X0, n2[1] + X0, L + 1]) or gi == 10 * (C.STOREYS - 1) - 1, ("next stair", gi)
    # walk: 3D flood fill over STANDABLE cells (solid below, two air layers at the feet and head, no water), steps of at most 1 up or down,
    # started on the rim at Y 64. Stairs count as solid (a step of 1). Reports where the player can get to.
    air = np.isin(g, [0, AIRID])
    below = ~air & (g != ID["water"])
    stand = np.zeros(g.shape, dtype=bool)
    stand[:, :, 1:-2] = below[:, :, :-3] & air[:, :, 1:-2] & air[:, :, 2:-1]
    flat = stand.ravel(); seen = np.zeros(flat.size, dtype=bool)
    sy = NY; sz = NZ * NY                               # strides: x = sz, z = NY, y = 1
    start = (X0) * sz + (X0 + C.R[C.TIERS] + 1) * NY + GROUND_IDX
    assert flat[start], "the rim start cell is not standable"
    from collections import deque
    q = deque([start]); seen[start] = True
    ymin, ymax = 10**9, -1
    steps = [dx * sz + dz * NY + dy for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)) for dy in (-1, 0, 1)]
    n = flat.size
    while q:
        p = q.popleft(); y = p % NY
        ymin = min(ymin, y); ymax = max(ymax, y)
        xx = p // sz; zz = (p // NY) % NZ
        for dxz, dy in ((0, -1), (0, 0), (0, 1)):
            pass
        for k, st in enumerate(steps):
            q2 = p + st
            if q2 < 0 or q2 >= n or seen[q2] or not flat[q2]: continue
            dx, dz = ((1, 0), (-1, 0), (0, 1), (0, -1))[k // 3]
            if not (0 <= xx + dx < NX and 0 <= zz + dz < NZ): continue
            seen[q2] = True; q.append(q2)
    check.seen = seen.reshape(g.shape)                    # [x, z, y] of every cell a player can stand on and walk to from the rim
    gs = lambda x, z, y: bool(seen[(x + X0) * sz + (z + X0) * NY + y])
    assert gs(0, -96, GROUND_IDX), "the outside gate row is not reachable"
    assert gs(0, -94, GROUND_IDX) and (gs(-7, -92, GROUND_IDX) or gs(-7, -92, GROUND_IDX + 1)), "the gate / gatehouse is not reachable"
    return int(seen.sum()), ymin - 64, ymax - 64          # standable cells reached, lowest and highest standing layer (Y of the feet)

# ---------------- cut into pieces and write ----------------
def pieces(g):
    ids = {}                               # palette of the written files: air, void and used blocks, in a fixed order
    out = {}
    names = {(0, 1): "n", (1, 0): "w", (1, 2): "e", (2, 1): "s", (1, 1): "c", (0, 0): "nw", (0, 2): "ne", (2, 0): "sw", (2, 2): "se"}   # (row, col)
    for (row, col), role in names.items():
        sub = g[col * 64:(col + 1) * 64, row * 64:(row + 1) * 64, :]       # [x, z, y]
        out[role] = np.ascontiguousarray(sub.transpose(0, 2, 1))           # [x, y, z]
    return out

def jigsaw_cells(role, tag):
    """(x, y, z, facing, name, target, pool) for the jigsaw blocks of one piece (same tree as the ghost)."""
    res = []
    sides = list(G.GHOST_TREE.get(role, []))
    if role in G.PARENT_SIDE: sides.append(G.PARENT_SIDE[role])
    m = 32
    for sd in sides:
        f, dx, dz = G.SIDE[sd]; x = {-1: 0, 0: m, 1: 63}[dx]; z = {-1: 0, 0: m, 1: 63}[dz]
        if sd == G.PARENT_SIDE.get(role): name, target, pool = "qol:%s_in%s" % (tag, role), "minecraft:empty", "minecraft:empty"
        else:
            child = G.CHILD[(role, sd)]; name, target, pool = "qol:%s_%s%s" % (tag, role, sd), "qol:%s_in%s" % (tag, child), "qol:%s_%s" % (tag, child)
        res.append((x, SEAM_Y, z, f, name, target, pool))
    return res

def piece_bytes(arr, role, tag):
    """arr [x, y, z] of palette ids (0 = void) -> .mcstructure bytes; jigsaw blocks added at the seams (they turn into air)."""
    import struct
    from array import array
    sx, sy, sz = arr.shape; n = sx * sy * sz
    arr = arr.copy()
    jig = jigsaw_cells(role, tag)
    # palette: void -> -1 ; ids 1.. -> index into a local palette (all blocks), jigsaw appended last
    used = sorted(set(int(v) for v in np.unique(arr) if v != 0))
    local = {gid: idx for idx, gid in enumerate(used)}
    palette_entries = [BL[KEYS[gid - 1]] for gid in used]
    jig_index = {}
    for (x, y, z, f, *_rest) in jig:
        key = f
        if key not in jig_index: jig_index[key] = len(palette_entries); palette_entries.append(G.block("minecraft:jigsaw", facing_direction=f, rotation=0))
    lut = np.full(256, -1, dtype=np.int32)
    for gid, idx in local.items(): lut[gid] = idx
    flat = lut[arr].astype("<i4")                                          # -1 where void
    ents = {}
    for (x, y, z, f, name, target, pool) in jig:
        flat[x, y, z] = jig_index[f]
        ents[str((x * sy + y) * sz + z)] = G.comp({"block_entity_data": G.comp({
            "id": G.string("JigsawBlock"), "isMovable": G.i8(1), "x": G.i32(x), "y": G.i32(y), "z": G.i32(z),
            "name": G.string(name), "target": G.string(target), "target_pool": G.string(pool),
            "joint": G.string("rollable"), "final_state": G.string("minecraft:air")})})
    palette = G.lst(G.COMP, [G.comp({"name": G.string(b["name"]), "states": G.comp(b["states"]), "version": G.i32(G.BLOCK_VERSION)}) for b in palette_entries])
    head = struct.pack("<bi", G.INT, n)
    l0 = G.T(G.LIST, head + flat.tobytes()); l1 = G.T(G.LIST, head + np.full(n, -1, dtype="<i4").tobytes())
    root = {"format_version": G.i32(1), "size": G.lst(G.INT, [G.i32(sx), G.i32(sy), G.i32(sz)]),
            "structure_world_origin": G.lst(G.INT, [G.i32(0), G.i32(0), G.i32(0)]),
            "structure": G.comp({"block_indices": G.T(G.LIST, struct.pack("<bi", G.LIST, 2) + G._payload(l0) + G._payload(l1)),
                                 "entities": G.lst(G.COMP, []),
                                 "palette": G.comp({"default": G.comp({"block_palette": palette, "block_position_data": G.comp(ents)})})})}
    return G.nbt_file(root)

TAG = "babel"
ROLE_RC = {"c": (1, 1), "n": (0, 1), "s": (2, 1), "w": (1, 0), "e": (1, 2), "nw": (0, 0), "ne": (0, 2), "sw": (2, 0), "se": (2, 2)}
PIT_TOP = 110          # the highest layer the script digs (the carved air over the pit opening ends there)

def pit_rects(g):
    """Per layer Y -64..PIT_TOP: the cells that must END UP as air, as greedy rectangles (x1, z1, x2, z2) of array indexes."""
    layers = []
    for ly in range(0, PIT_TOP + 64 + 1):
        m = (g[:, :, ly] == AIRID).copy(); rects = []
        for x in range(NX):
            z = 0
            while z < NZ:
                if not m[x, z]: z += 1; continue
                z2 = z
                while z2 + 1 < NZ and m[x, z2 + 1]: z2 += 1
                x2 = x
                while x2 + 1 < NX and m[x2 + 1, z:z2 + 1].all(): x2 += 1
                m[x:x2 + 1, z:z2 + 1] = False; rects.append((x, z, x2, z2)); z = z2 + 1
        layers.append(rects)
    return layers

def water_rects(g):
    """2.16.0: per layer, the water the DESIGN wants (moat, pool, waterfall lanes), so the script never seals it."""
    out = []
    for ly in range(0, PIT_TOP + 64 + 1):
        m = (g[:, :, ly] == ID["water"]).copy(); rects = []
        for x in range(NX):
            z = 0
            while z < NZ:
                if not m[x, z]: z += 1; continue
                z2 = z
                while z2 + 1 < NZ and m[x, z2 + 1]: z2 += 1
                x2 = x
                while x2 + 1 < NX and m[x2 + 1, z:z2 + 1].all(): x2 += 1
                m[x:x2 + 1, z:z2 + 1] = False; rects.append((x, z, x2, z2)); z = z2 + 1
        out.append(rects)
    return out

def pit_js(g):
    seams = {role: [[x, y - 64, z] for (x, y, z, *_r) in jigsaw_cells(role, TAG)] for role in ROLE_RC}
    body = ",\n".join('"' + "".join("%02x%02x%02x%02x" % r for r in layer) + '"' for layer in pit_rects(g))
    import json
    return ("// GENERATED by babel_tower.py (2.13.0). Do not edit by hand.\n"
            "// PIT[i] = the cells of layer Y PIT_Y0 + i that are air in the finished tower: 8 hex digits per rectangle (x1 z1 x2 z2), 0..191 = cell + 96.\n"
            "// SEAMS = the jigsaw block of every piece as [local x, world Y, local z] (cleared after a script placement).\n"
            "export const PIT_Y0 = -64;\nexport const SEAMS = " + json.dumps(seams, separators=(",", ":")) + ";\nexport const PIT = [\n" + body + "];\nexport const WATER = [\n" + ",\n".join('"' + "".join("%02x%02x%02x%02x" % r for r in layer) + '"' for layer in water_rects(g)) + "];\n")

def emit(tag):
    """2.13.0: the nine pieces WORLD GENERATION places (solids and jigsaws only: air is left as void, so the pit stays ordinary ground until scripts/babel.js digs it)."""
    g = master()
    proof = check(g)
    print("floors proven walkable:", check_floors(g), "rooms")
    solids = g.copy(); solids[solids == AIRID] = 0
    for role, arr in pieces(solids).items():
        G.write("structures/qol/%s_%s.mcstructure" % (tag, role), piece_bytes(arr, role, tag))
    import babel_floors as F
    with open("scripts/babel_rooms.js", "w") as fh:
        fh.write(F.js(ROOMS)); fh.write("export const PAVILION_CHEST = [-7, -93];   // the gatehouse chest, relative to the tower centre, at the rim height\nexport const GATE = [0, -96];            // the outside gate: the row in front of it (x, z relative to the tower centre)\n")
    with open("scripts/babel_pit.js", "w") as fh: fh.write(pit_js(g))
    print("emitted", tag, "storeys", C.STOREYS, "height", NY, "proof", proof)

if __name__ == "__main__" and "--emit" in sys.argv:
    emit(sys.argv[sys.argv.index("--emit") + 1])
elif __name__ == "__main__":
    g = master()
    print("master grid built;", "cells:", g.size, "non-void:", int((g != 0).sum()))
    print("real-block proofs: (reachable columns from the rim, lowest standing Y) =", check(g))
    print("floors proven walkable:", check_floors(g), "rooms")
