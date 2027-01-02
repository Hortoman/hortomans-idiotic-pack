#!/usr/bin/env python3
"""The trails of Mars, grown by a slime mould (T64's factory brought the order, 2027-01-01: "find a slime mold algorythm to populate mars with trails between areas with towns and other actual landmarks like the temple and factory as nodes of the network").

The mould is Physarum polycephalum as Tero and others put it into equations ("Rules for biologically inspired adaptive network design", Science 2010, the one that grew the railways of Tokyo): the land is a net of tubes; food lies at
the towns and landmarks; between two of them flows Q = D / L * (p_i - p_j); a tube that carries much grows, one that carries little withers: dD/dt = |Q|^g / (1 + |Q|^g) - D. What is left is a net that is short, and has ways round.
Here the length L of a tube is what it costs to WALK it on the real ground, so the mould goes round mountains, along canyons and through passes by itself. Another known model (Jones: a swarm of agents that follow their own trace)
draws prettier veins but does not promise that two towns are joined, so it was not taken.
Ways down into the underworld are food too, but thin food (his order, 18:24): one for each area, in the south 400 apart and half as strong as a town, in the north, where there are many, 650 apart and much weaker. They come from
tools/mars/entrances.json (every real one, found by walking the planet without trails; no trail may cross any of them). What only leads to one is a footpath: width 2 in the south, 1 in the north, no lamps.
At the crossroads stand signs; at some ways down a camp or a miner's hut: scripts/mars_posts_data.js.
Then every vein that lives is walked again on a fine grid, gets a bed one can walk, and is written to scripts/mars_trails_data.js.
    python3 make_trails.py [picture.jpg]      needs numpy, scipy, node; run it when towns, factory or the map change"""
import heapq, json, math, os, subprocess, sys
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu
HERE = os.path.dirname(os.path.abspath(__file__)); W, HZ, F, C = 8192, 4096, 8, 32          # the map, the fine grid, the net of the mould
GAMMA, FEED, STEPS, DT = 1.25, 1.0, 90, .25; DEAD = .02

def land():
    sim = '''const G = await import("./scripts/marsgeo.js"), T = await import("./scripts/mars_towns.js"), D = await import("./scripts/mars_tomb_data.js"), S = await import("./scripts/mars_spots.js"), A = await import("./scripts/mars_factory_data.js"), fs = await import("node:fs");
const h = new Uint16Array(%d * %d); for (let j = 0; j < %d; j++) for (let i = 0; i < %d; i++) h[j * %d + i] = G.natural(i * %d + %g, j * %d + %g); fs.writeFileSync(process.env.OUT, Buffer.from(h.buffer));
const open = []; for (let j = 0; j < %d; j++) for (let i = 0; i < %d; i++) if (G.deep.at(i * %d + 4, j * %d + 4)?.open) open.push([i, j]);
const ramps = []; for (let i = 0; i < 32; i++) for (let j = 0; j < 16; j++) { const t = G.tubeAt(i, j); if (!t) continue; const p = t.pts.map(([a, y, b, r]) => [i * 256 + a, j * 256 + b, r, y]), n = p.findIndex((q) => G.natural(((q[0] %% 8192) + 8192) %% 8192, q[1]) > q[3] + q[2] * .95 + 9); ramps.push(p.slice(0, Math.max(6, n < 0 ? p.length : n + 3)).map((q) => q.slice(0, 3).map((v) => Math.round(v * 10) / 10))); if (t.light >= 0) ramps.push([p[t.light].slice(0, 3)]); }
const P = [Math.floor(G.LANDING.x) - G.X0, Math.floor(G.LANDING.z) - G.Z0], m = (la, lo) => { const p = G.place(la, lo); return [Math.round(p.mx), Math.round(p.mz)]; };
fs.writeFileSync(process.env.OUT + ".json", JSON.stringify({ pad: P, towns: T.allTowns().map((t) => [t.mx, t.mz, t.variant]), tomb: D.PIECES.map(([i, j]) => [P[0] + D.CORNER[0] + i * 16, P[1] + D.CORNER[1] + j * 16]), open, ramps, factory: S.FACTORY, sites: A.SITES, olympus: m(17.2, 226.2), canyon: m(-10.5, 287), hellas: m(-42, 70) }));
''' % (W // F, HZ // F, HZ // F, W // F, W // F, F, F / 2, F, F / 2, HZ // F, W // F, F, F)
    import tempfile; out, probe = os.path.join(tempfile.mkdtemp(), "h"), os.path.join(HERE, "tests", "zz_trails.mjs"); open(probe, "w").write(sim)
    try: subprocess.run(["sh", "tests/run_tests.sh", "zz_trails.mjs"], cwd=HERE, check=True, capture_output=True, text=True, env={**os.environ, "OUT": out})
    finally: os.remove(probe)
    return np.fromfile(out, np.uint16).reshape(HZ // F, W // F).astype(float), json.load(open(out + ".json"))
NB = [(1, 0), (0, 1), (1, 1), (1, -1)]
price = lambda s: 1 + 2.5 * s + 70 * np.maximum(0, s - .42) ** 2 + 900 * np.maximum(0, s - .8) ** 2          # what a block of way costs, s = how steep

def nodes(I):
    """food: [name, mx, mz]; the ways down last"""
    px, pz = I["pad"]; f = I["factory"]; g, q = I["sites"]["gate"], I["sites"]["quarry"]
    out = [["landing", px + 108, pz + 4], ["factory", f["mx"] + f["w"] + 13, pz + g[2]], ["quarry", px + q[0], f["mz"] - 13], ["olympus", *I["olympus"]], ["canyon", *I["canyon"]], ["hellas", *I["hellas"]]]
    out += [["town", a, b] for a, b, _ in I["towns"]]; far = lambda a, b: math.hypot((a[0] - b[0] + W / 2) % W - W / 2, a[1] - b[1]); took = []; no = closed(I)
    for q in sorted((q for q in DOORS if q[4] == MAIN), key=lambda q: ({"tube": 0, "hollow": 1}.get(q[5], 2), -q[3])):
        south = q[1] > HZ / 2
        if min(far(q, (x, z)) for _, x, z in out) < (110 if south else 170) or any(far(q, o) < (400 if south else 650) for o in took) or no[q[1] // F, q[0] // F]: continue
        if q[5] == "tube":          # not its door, deep in the ramp, but the place before the ramp where one walks in
            t = min((t for t in I["ramps"] if len(t) > 1), key=lambda t: min(far(a, q) for a in t)); a, b = t[0], t[min(5, len(t) - 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; q = [int(a[0] - (b[0] - a[0]) / l * (a[2] + 11)) % W, int(a[1] - (b[1] - a[1]) / l * (a[2] + 11)), *q[2:]]
            if no[q[1] // F, q[0] // F]: continue
        took.append(q)
    return out + [["south" if q[1] > HZ / 2 else "north", q[0], q[1]] for q in took]
DOORS = json.load(open(os.path.join(HERE, "..", "tools", "mars", "entrances.json"))); MAIN = max({q[4] for q in DOORS}, key=[q[4] for q in DOORS].count)
def closed(I):
    """where no trail may lie: the ground of temple and factory, the ice"""
    no = np.zeros((HZ // F, W // F), bool); no[:8] = no[-8:] = True; f = I["factory"]; px, pz = I["pad"]
    no[f["mz"] // F - 1:(f["mz"] + f["h"]) // F + 1, f["mx"] // F - 1:(f["mx"] + f["w"]) // F + 1] = True
    for x, z in I["tomb"]: no[int(z) // F - 1:int(z) // F + 3, int(x) // F - 1:int(x) // F + 3] = True
    no[(pz + 200) // F:(pz + 540) // F, (px - 140) // F:(px + 140) // F] = True
    return no

def shun(I):
    """the mouths of all ways down: a trail may end before one, never run over it"""
    m = np.zeros((HZ // F, W // F), bool)
    for i, j in I["open"]: m[max(0, j - 1):j + 2, np.arange(i - 1, i + 2) % (W // F)] = True
    for t in I["ramps"]:
        for x, z, rad in t[::2]:
            k = int((rad + 7) // F) + 1; i, j = int(x // F), int(z // F)
            for a in range(-k, k + 1):
                for b in range(-k, k + 1):
                    if 0 <= j + b < HZ // F and math.hypot((i + a) * F + F / 2 - x, (j + b) * F + F / 2 - z) < rad + 9: m[j + b, (i + a) % (W // F)] = True
    for q in DOORS: i, j = q[0] // F, q[1] // F; m[max(0, j - 2):j + 3, np.arange(i - 2, i + 3) % (W // F)] = True
    return m
POWER = {"south": .5, "north": .16}
def mould(H, no, food, roads=None):
    """the mould on a net of 32 blocks: conductivity of every tube after STEPS. Its second life, with roads (the tubes of the first that became roads): they stay wide open, and only the ways down feed it, so a thin feeler grows from
    each of them to the nearest road, and feelers that run side by side become one"""
    k = C // F; ny, nx = HZ // C, W // C; n = nx * ny; idx = np.arange(n).reshape(ny, nx); E, L = [], []; wrap = np.pad(H, ((k, 2 * k), (k, 2 * k)), mode="wrap"); bad = np.pad(no, ((k, 2 * k), (k, 2 * k)), mode="wrap")
    for dx, dz in NB:
        best = None          # a tube is as good as the best of five strands through the square
        for off in (-2, -1, 0, 1, 2):
            ox, oz = (0, off) if dx and not dz else (off, 0) if dz and not dx else (off, -off * dz); cost = 0; last = None
            for s in range(k + 1):
                jj, ii = np.arange(ny) * k + k // 2 + k + oz + dz * s, np.arange(nx) * k + k // 2 + k + ox + dx * s; h = wrap[np.ix_(jj, ii)]; b = bad[np.ix_(jj, ii)]
                if last is not None: d = F * math.hypot(dx, dz); cost = cost + d * price(abs(h - last) / d) + 4000 * b
                last = h
            best = cost if best is None else np.minimum(best, cost)
        a = idx; b = np.roll(np.roll(idx, -dx, 1), -dz, 0); ok = np.ones((ny, nx), bool)
        if dz > 0: ok[-1:] = False
        if dz < 0: ok[:1] = False
        E.append(np.stack([a[ok], b[ok]], 1)); L.append(best[ok])
    E, L = np.concatenate(E), np.concatenate(L) / C; rng = np.random.default_rng(8); D = np.full(len(E), .5) * rng.uniform(.9, 1.1, len(E)); at = np.array([idx[min(ny - 1, int(z) // C), int(x) // C % nx] for _, x, z in food]); xy = np.array([[x, z] for _, x, z in food], float); m = len(food)
    dist = np.hypot((xy[:, None, 0] - xy[None, :, 0] + W / 2) % W - W / 2, xy[:, None, 1] - xy[None, :, 1]); S = [i for i, q in enumerate(food) if q[0] not in POWER]; ns = len(S); dist[:, ns:] = 1e9; near = np.array([[j for j in row if j != i][:8] for i, row in enumerate(np.argsort(dist, 1))])
    if roads is not None: D[:] = .3; D[roads] = 40.; note = [i for i in range(ns, m)]
    for step in range(STEPS if roads is None else STEPS // 2):
        g = D / L; A = sparse.coo_matrix((np.concatenate([g, g, -g, -g]), (np.concatenate([E[:, 0], E[:, 1], E[:, 0], E[:, 1]]), np.concatenate([E[:, 0], E[:, 1], E[:, 1], E[:, 0]]))), (n, n)).tocsc() + sparse.identity(n, format="csc") * 1e-9
        lu = splu(A, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0., options=dict(SymmetricMode=True)); grow = np.zeros(len(E)); pairs = [(i, int(near[i, rng.integers(0, 8 if i < ns else 3)])) for i in range(m)] + [(0, int(rng.integers(1, ns))), (1, int(rng.integers(2, ns)))] * 4
        if roads is not None: pairs = [(i, int(near[i, 0])) for i in range(ns, m)]
        rhs = np.zeros((n, len(pairs)))
        for c, (i, j) in enumerate(pairs): f = FEED * POWER.get(food[i][0], 1); rhs[at[i], c] += f; rhs[at[j], c] -= f
        p = lu.solve(rhs); total = np.zeros(len(E))
        for c in range(0, len(pairs), 24): total += (np.abs(g[:, None] * (p[E[:, 0], c:c + 24] - p[E[:, 1], c:c + 24])) ** GAMMA).sum(1)
        q = total * 1.6; D = np.maximum(1e-7, D + DT * (q / (1 + q) - D))
        if roads is not None: D[roads] = 40.
        if step % 15 == 14: print("  step", step + 1, "living tubes", int((D > DEAD).sum()), flush=True)
    return E, L, D, at, nx

def veins(E, L, D, at, food):
    """What lives, as strands between foods and forks: [[cells], thickness]. Then small meshes are closed up: a strand stays if without it the way is half as long again."""
    import itertools
    g = {}; [(g.setdefault(int(a), {}).__setitem__(int(b), i), g.setdefault(int(b), {}).__setitem__(int(a), i)) for i, (a, b) in enumerate(E) if D[i] > DEAD]; keep = set(map(int, at))
    def drop(a, b): g[a].pop(b, None); g[b].pop(a, None)
    def far(a, b, limit):
        seen = {a: 0}; heap = [(0, a)]
        while heap:
            d, u = heapq.heappop(heap)
            if u == b: return d
            if d > seen[u] or d > limit: continue
            for v, i in g[u].items():
                n = d + L[i]
                if n < seen.get(v, 1e9): seen[v] = n; heapq.heappush(heap, (n, v))
        return 1e9
    ends = [u for u in g if len(g[u]) == 1 and u not in keep]
    while ends:
        u = ends.pop()
        if u in keep or len(g[u]) != 1: continue
        v = next(iter(g[u])); drop(u, v); ends.append(v)
    def strands():
        knots = {u for u in g if g[u] and (len(g[u]) != 2 or u in keep)}; out = []; done = set()
        for a in knots:
            for b in list(g[a]):
                if (a, b) in done: continue
                path = [a, b]
                while path[-1] not in knots: u = path[-1]; path.append(next(v for v in g[u] if v != path[-2]))
                done |= {(path[0], path[1]), (path[-1], path[-2])}; out.append(path)
        return out
    size = lambda p: sum(L[g[a][b]] for a, b in zip(p, p[1:]))
    while True:          # the thinnest first
        cut = 0
        for p in sorted(strands(), key=lambda p: min(D[g[a][b]] for a, b in zip(p, p[1:]))):
            if not all(b in g[a] for a, b in zip(p, p[1:])): continue
            l = size(p); ids = [(a, b, g[a][b]) for a, b in zip(p, p[1:])]; [drop(a, b) for a, b, _ in ids]
            if p[0] != p[-1] and far(p[0], p[-1], l * 1.9 + 3) > l * 1.9 + 3: [(g[a].__setitem__(b, i), g[b].__setitem__(a, i)) for a, b, i in ids]
            else: cut += 1
        ends = [u for u in g if len(g[u]) == 1 and u not in keep]
        while ends:
            u = ends.pop()
            if u in keep or len(g[u]) != 1: continue
            v = next(iter(g[u])); drop(u, v); ends.append(v)
        if not cut: break
    return [[p, float(np.median([D[g[a][b]] for a, b in zip(p, p[1:])])), None] for p in strands()]
def feelers(E, L, D, at, V, ns):
    """from every way down along the widest tubes to a road, or to a feeler that is there already; strands as in veins()"""
    g = {}; [(g.setdefault(int(a), {}).__setitem__(int(b), i), g.setdefault(int(b), {}).__setitem__(int(a), i)) for i, (a, b) in enumerate(E) if D[i] > 1e-5]; home = {c for p, _, _ in V for c in p}; out = []
    for s0 in sorted(map(int, at[ns:])):
        if s0 in home: continue
        seen = {s0: 0.}; back = {}; heap = [(0., s0)]; end = None
        while heap:
            d, u = heapq.heappop(heap)
            if d > seen[u]: continue
            if u in home: end = u; break
            for v, i in g.get(u, {}).items():
                n = d + L[i] / (D[i] + .01)
                if n < seen.get(v, 1e18): seen[v] = n; back[v] = u; heapq.heappush(heap, (n, v))
        if end is None: continue
        p = [end]
        while p[-1] != s0: p.append(back[p[-1]])
        out.append([p[::-1], .1, "foot"]); home |= set(p)
    return out

def walk(H, no, a, b, laid, corridor):
    """the best way on the fine grid, inside the mould's vein; ground that is already a trail is cheaper"""
    ny, nx = H.shape; best = {a: 0.}; back = {}; heap = [(0., a)]; steps = [(x, z) for x in range(-2, 3) for z in range(-2, 3) if math.gcd(x, z) == 1]
    while heap:
        f, u = heapq.heappop(heap)
        if u == b: break
        i, j = u; d0 = best[u]
        for dx, dz in steps:
            x, z = i + dx, j + dz; c = (x % nx, z)
            if not 0 <= z < ny or not corridor[z, c[0]] or (no[z, c[0]] and c != (b[0] % nx, b[1])): continue
            l = F * math.hypot(dx, dz); s = abs(H[z, c[0]] - H[j, i % nx]) / l
            if max(abs(dx), abs(dz)) == 2: mid = (H[j + int(dz / 2 + (.5 if dz > 0 else -.5) * (abs(dz) == 1)), (i + int(dx / 2 + (.5 if dx > 0 else -.5) * (abs(dx) == 1))) % nx] + H[j + int(dz / 2), (i + int(dx / 2)) % nx]) / 2; s = max(s, abs(mid - H[j, i % nx]) / (l / 2) * .8, abs(mid - H[z, c[0]]) / (l / 2) * .8)
            n = d0 + l * float(price(s)) * (.55 if c in laid else 1); v = (x, z)
            if n < best.get(v, 1e18): best[v] = n; back[v] = u; heapq.heappush(heap, (n + math.hypot(x - b[0], z - b[1]) * F * .55, v))
    else: return None
    p = [b]
    while p[-1] != a: p.append(back[p[-1]])
    return p[::-1]

def bed(pts, H, steep=.62):
    """heights of a line: the ground, smoothed and made walkable; returns also how far it leaves the ground"""
    def g(x, z): x = (x - F / 2) / F; z = (z - F / 2) / F; return ndimage.map_coordinates(H, [[z], [x % H.shape[1]]], order=1, mode="nearest")[0]
    h = np.array([g(x, z) for x, z in pts]); y = ndimage.gaussian_filter1d(h, 1.0, mode="nearest"); y[0], y[-1] = h[0], h[-1]; l = np.hypot(*np.diff(np.array(pts, float), axis=0).T) * steep
    lo, hi = y.copy(), y.copy()
    for arr, op, sg in ((lo, max, -1), (hi, min, 1)):          # the highest line under, the lowest over; between them every step can be walked
        for i in range(1, len(y)): arr[i] = op(arr[i], arr[i - 1] + sg * l[i - 1])
        for i in range(len(y) - 2, -1, -1): arr[i] = op(arr[i], arr[i + 1] + sg * l[i])
    y = (lo + hi) / 2; return y, h

def main():
    H, I = land(); no = closed(I); food = nodes(I); print(len(food), "nodes"); ns = sum(f[0] not in POWER for f in food); E, L, D, at, nx = mould(H, no, food[:ns]); V = veins(E, L, D, at, food[:ns])
    idx = {}; [idx.update({(int(a), int(b)): i, (int(b), int(a)): i}) for i, (a, b) in enumerate(E)]; roads = np.array(sorted({idx[a, b] for p, _, _ in V for a, b in zip(p, p[1:])})); print("  second life: feelers to", len(food) - ns, "ways down"); _, _, D2, at, _ = mould(H, no, food, roads); V += feelers(E, L, D2, at, V, ns); print(len(V), "veins, thickness", np.round(np.quantile([t for _, t, _ in V], [0, .25, .5, .75, 1]), 2))
    name = {int(a): i for i, a in enumerate(at)}; fine = {}; k = C // F; V.sort(key=lambda v: (v[2] == "foot", -v[1])); q3, q1 = np.quantile([t for _, t, k_ in V if k_ != "foot"], [.72, .30]); holes = shun(I); laid = set(); lines = []; lost = []
    def spot(c):          # where a knot of the net lies on the fine grid: the food itself, or the flattest place of its square
        if c in fine: return fine[c]
        if c in name: _, x, z = food[name[c]]; fine[c] = (int(x // F) % (W // F), int(z // F)); return fine[c]
        i, j = c % nx * k, c // nx * k; sq = [(x, z) for x in range(i, i + k) for z in range(j, j + k)]; s = lambda u: float(np.ptp(H[max(0, u[1] - 1):u[1] + 2, max(0, u[0] - 1):u[0] + 2])) + 99 * (no[u[1], u[0]] or holes[u[1], u[0]]); fine[c] = min(sq, key=s); return fine[c]
    for cells, t, way in V:
        cor = np.zeros(H.shape, bool)
        for c in cells: i, j = c % nx * k, c // nx * k; cor[max(0, j - 12):j + k + 12][:, np.arange(i - 12, i + k + 12) % H.shape[1]] = True
        a, b = spot(cells[0]), spot(cells[-1]); 
        if way == "foot" and laid: nx_ = H.shape[1]; b = min(laid, key=lambda q: (abs((q[0] - b[0] + nx_ / 2) % nx_ - nx_ / 2) + abs(q[1] - b[1]), q))          # a footpath ends on the road itself
        if a == b: continue
        if abs(a[0] - b[0]) > H.shape[1] / 2: b = (b[0] + (H.shape[1] if a[0] > b[0] else -H.shape[1]), b[1])
        bar = no | holes
        for e in (a, b): j_, i_ = np.ix_(range(max(0, e[1] - 1), e[1] + 2), np.arange(e[0] - 1, e[0] + 2) % H.shape[1]); bar[j_, i_] = no[j_, i_]
        p = walk(H, bar, a, b, laid, cor)
        if p is None: p = walk(H, bar, a, b, laid, np.ones_like(cor)); print("  wide search for", food[name[cells[0]]][0] if cells[0] in name else "fork", a, "->", b, "found" if p else "nothing")
        if p is None: lost.append((a, b)); continue
        laid |= {(x % H.shape[1], z) for x, z in p}; lines.append([p, (2 if (a[1] + b[1]) * F / 2 > HZ / 2 else 1) if way == "foot" else 5 if t >= q3 else 4 if t >= q1 else 3])
    print("lost", lost) if lost else None
    # each step is laid once: the lines are cut where they join one that is laid already
    used = {}; out = []
    for p, w in lines:
        run = [p[0]]
        for a, b in zip(p, p[1:]):
            e = tuple(sorted(((a[0] % H.shape[1], a[1]), (b[0] % H.shape[1], b[1]))))
            if e in used:
                if len(run) > 1: out.append([run, w])
                run = [b]
            else: used[e] = w; run.append(b)
        if len(run) > 1: out.append([run, w])
    # crossroads: where three roads or more leave one place, not at a town's door
    fork = {}; [fork.setdefault(q, set()).add(e) for e, w in used.items() if w > 2 for q in e]; cross = []
    for q in sorted((q for q, e in fork.items() if len(e) > 2), key=lambda q: -len(fork[q])):
        x, z = q[0] * F + F / 2, q[1] * F + F / 2
        if all(max(abs((x - a + W / 2) % W - W / 2), abs(z - b)) > 44 for n, a, b in food if n == "town") and all(math.hypot((x - a + W / 2) % W - W / 2, z - b) > 60 for a, b in cross): cross.append((x, z))
    # rounder, cut at the towns' doors, points about 8 apart
    ends = {}; [ends.__setitem__(q, ends.get(q, 0) + 1) for p, _ in out for q in (((p[0][0] % H.shape[1]), p[0][1]), ((p[-1][0] % H.shape[1]), p[-1][1]))]
    towns = np.array([[x, z] for n, x, z in food if n == "town"], float); downs = np.array([[x, z] for n, x, z in food if n in POWER], float); keep_off = np.array([14 if any(abs(x - q[0]) + abs(z - q[1]) < 2 for q in DOORS) else 7 for x, z in downs])[None]; final = []; worst = []; total = 0; rng = np.random.default_rng(3)
    hub = {}          # one height where lines meet
    def line(p, sig):
        q = np.array([[x * F + F / 2, z * F + F / 2] for x, z in p], float); n = max(2, int(np.hypot(*np.diff(q, axis=0).T).sum() / 2)); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); u = np.linspace(0, s[-1], n); raw = np.stack([np.interp(u, s, q[:, i]) for i in (0, 1)], 1); r = raw
        if sig and n > 12: f = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / 9)[:, None]; r = ndimage.gaussian_filter1d(raw, sig, axis=0, mode="nearest") * f + (1 - f) * raw
        i = np.arange(0, n, 4); i = i if i[-1] == n - 1 else np.append(i, n - 1); return r, i
    for p, w in out:
        best = None          # as round as the land allows: on a wall the way keeps its corners
        for sig in (4.5, 2, 0):
            r, i = line(p, sig); off = max(np.abs(np.subtract(*bed(r[i], H, .8))).max(), 0)
            if best is None or off < best[0] - 1: best = (off, r)
            if off <= 5: break
        r = best[1]; d = np.maximum(np.abs((r[:, None, 0] - towns[None, :, 0] + W / 2) % W - W / 2), np.abs(r[:, None, 1] - towns[None, :, 1])).min(1); ok = (d >= 25) & (np.hypot((r[:, None, 0] - downs[None, :, 0] + W / 2) % W - W / 2, r[:, None, 1] - downs[None, :, 1]) >= keep_off).all(1); labs, cnt = ndimage.label(ok)
        for lab in range(1, cnt + 1):
            i = np.nonzero(labs == lab)[0]
            if len(i) < 4: continue
            i = i[::4] if (len(i) - 1) % 4 == 0 else np.append(i[::4], i[-1]); pts = np.round(r[i]).astype(int); pts = pts[np.append(True, np.any(np.diff(pts, axis=0), axis=1))]
            if len(pts) > 1: final.append([w, pts])
    roads_ = np.concatenate([q for w, q in final if w > 2])          # rounding moved the roads a little: a footpath's loose end is drawn on to the nearest point of one
    for n, (w, q) in enumerate(final):
        if w > 2: continue
        for e in (0, -1):
            v = q[e]; others = np.concatenate([roads_] + [o for m_, (w2, o) in enumerate(final) if w2 < 3 and m_ != n]); d = np.hypot((others[:, 0] - v[0] + W / 2) % W - W / 2, others[:, 1] - v[1]); i = int(d.argmin())
            if 0 < d[i] < 26 and np.hypot((downs[:, 0] - v[0] + W / 2) % W - W / 2, downs[:, 1] - v[1]).min() > 20: t = np.array([[v[0] + (others[i, 0] - v[0] + W / 2) % W - W / 2, others[i, 1]]]).astype(int); q = np.concatenate([t, q] if e == 0 else [q, t])
        final[n][1] = q
    data = []
    for w, pts in final:
        y, h = bed(pts, H)
        for st in (.8, 1.):          # steeper only where it must be: a block up for every block forward, which Mars lets one jump
            if np.abs(y - h).max() > 5: y, h = bed(pts, H, st)
        worst.append((float(np.abs(y - h).max()), tuple(pts[int(np.abs(y - h).argmax())]))); data.append([w, pts, y])
    # where lines meet they take the same height
    meet = {}; [meet.setdefault((int(p[e][0]) % W, int(p[e][1])), []).append((n, e)) for n, (w, p, y) in enumerate(data) for e in (0, -1)]
    inner = {}; [inner.setdefault((int(x) % W, int(z)), []).append(float(v)) for w, p, y in data for (x, z), v in zip(p, y)]
    for key, who in meet.items():
        v = float(np.mean(inner[key]))
        for n, e in who:
            y = data[n][2]; gap = v - y[e]; k_ = np.arange(len(y)) if e == 0 else np.arange(len(y))[::-1]; y += gap * np.clip(1 - k_ / max(3, abs(gap) * .8 + 2), 0, 1)
    B = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"; rows = []; steep = []
    for w, p, y in data:
        y = np.round(y).astype(int); s = ""; P = [list(p[0]) + [y[0]]]; 
        for (x, z), v in zip(p[1:], y[1:]):
            a = P[-1]; n = max(1, math.ceil(max(abs(x - a[0]), abs(z - a[1]), abs(v - a[2])) / 30)); base = list(a)
            for i in range(1, n + 1):
                c = [round(base[j] + (t - base[j]) * i / n) for j, t in enumerate((x, z, v))]; s += "".join(B[c[j] - P[-1][j] + 32] for j in range(3)); steep.append(abs(c[2] - P[-1][2]) / max(1, math.hypot(c[0] - P[-1][0], c[1] - P[-1][1]))); P.append(c)
        total += sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P, P[1:])); rows.append([w, int(P[0][0]), int(P[0][1]), int(P[0][2]), s])
    open(os.path.join(HERE, "scripts", "mars_trails_data.js"), "w").write("// GENERATED by make_trails.py (a slime mould). Do not edit by hand. [width, mx, mz, y of the first point, the steps to the next ones: three signs each, dx dz dy, 32 is none]\nexport const LINES = " + json.dumps(rows, separators=(",", ":")) + ";\n")
    worst.sort(reverse=True); print(len(rows), "lines,", round(total), "blocks of trail; widths", {w: sum(r[0] == w for r in rows) for w in (5, 4, 3, 2, 1)}, "steepest", round(max(steep), 2), "over .8:", sum(s > .8 for s in steep), "of", len(steep), "; farthest from the ground", [(round(a), tuple(map(int, b))) for a, b in worst[:8]], "lines over 6:", sum(a > 6 for a, _ in worst))
    beside(food, cross)
    np.savez("/tmp/trails.npz", H=H, food=np.array([[x, z] for _, x, z in food]), cross=np.array(cross), kinds=np.array([n for n, _, _ in food]), lines=np.array([(r[0], *map(int, a), *map(int, b)) for r, (w, p, y) in zip(rows, data) for a, b in zip(p, p[1:])]))
def beside(food, cross):
    """camps and huts on level ground near ways down (in the south at two of three, in the north at one of four), one to three signs at every crossroads"""
    sim = '''const G = await import("./scripts/marsgeo.js"), R = await import("./scripts/mars_trails.js"), S = await import("./scripts/mars_spots.js"), fs = await import("node:fs"); const { downs, cross } = JSON.parse(fs.readFileSync(process.env.IN)), W = 8192;
const hash = (a, b, n) => { let h = Math.imul(a * 374761393 ^ b * 668265263 ^ n * 1274126177, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return (h >>> 0) / 4294967296; }, wrap = (x) => ((x % W) + W) % W, h = (x, z) => G.groundAt(x + .5, z + .5), posts = [], signs = [], side = (a, b) => ((a - b + W * 1.5) % W) - W / 2;
const clear = (x, z, r, all) => { for (let a = -r; a <= r; a += 2) for (let b = -r; b <= r; b += 2) if (Math.hypot(a, b) <= r && (G.deep.at(x + a, z + b)?.open || all.some((q) => Math.hypot(side(q[0], x + a), q[1] - z - b) < q[2]))) return false; return true; }, doors = JSON.parse(fs.readFileSync(process.env.DOORS)).map((q) => [q[0], q[1], 9]);
const ramps = []; for (let i = 0; i < 32; i++) for (let j = 0; j < 16; j++) { const t = G.tubeAt(i, j); if (!t) continue; const p = t.pts.map(([a, y, b, r]) => [i * 256 + a, j * 256 + b, r, y]), n = p.findIndex((q) => G.natural(((q[0] % 8192) + 8192) % 8192, q[1]) > q[3] + q[2] * .95 + 9); ramps.push(p.slice(0, Math.max(6, n < 0 ? p.length : n + 3)).map((q) => q.slice(0, 3).map((v) => Math.round(v * 10) / 10))); if (t.light >= 0) ramps.push([p[t.light].slice(0, 3)]); }
for (const t of ramps) for (const q of t) doors.push([((q[0] % W) + W) % W, q[1], q[2] + 4]);
for (const [kind, x, z] of downs) { if (hash(x, z, 1) > (kind === "south" ? .67 : .25)) continue; let best = [6]; const all = doors.filter((q) => Math.abs(side(q[0], x)) < 60 && Math.abs(q[1] - z) < 60);
  for (let r = 19; r <= 40; r += 3) for (let a = 0; a < 24; a++) { const px = Math.round(x + r * Math.cos(a * .2618)), pz = Math.round(z + r * Math.sin(a * .2618)); if (pz < 90 || pz > 4000 || S.toTown(wrap(px), pz) < 50 || S.toFactory(wrap(px), pz) < 12) continue; const hs = []; let way = false; for (let i = -9; i <= 9; i += 3) for (let k = -9; k <= 9; k += 3) if (Math.hypot(i, k) < 10) { hs.push(h(px + i, pz + k)); if (R.trailAt(px + i + .5, pz + k + .5)) way = true; } const c = h(px, pz), s = Math.max(...hs) - Math.min(...hs) + Math.abs(Math.max(...hs) + Math.min(...hs) - 2 * c) * .5 + (r - 19) * .05; if (!way && s < best[0] && clear(px, pz, 11, all)) best = [s, px, pz]; }
  if (best.length < 2) continue; const [, px, pz] = best, dx = x - px, dz = z - pz; posts.push([hash(x, z, 2) < .5 ? 0 : 1, wrap(px), pz, Math.abs(dx) > Math.abs(dz) ? (dx > 0 ? 3 : 1) : dz > 0 ? 0 : 2, Math.floor(hash(x, z, 3) * 1000)]); }
for (const [x, z] of cross) { const want = 1 + Math.floor(hash(x, z, 4) * 3), got = []; for (let r = 2; r < 12 && got.length < want; r++) for (let a = 0; a < 16 && got.length < want; a++) { const t = (a + hash(x, z, 5) * 16) * .3927, px = Math.floor(x + r * Math.cos(t)), pz = Math.floor(z + r * Math.sin(t)), w = R.trailAt(wrap(px) + .5, pz + .5); if (!w || w.e < .8 || w.e > 2.6 || got.some((g) => Math.hypot(g[0] - px, g[1] - pz) < 2)) continue; if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([p, q]) => Math.abs(h(px + p, pz + q) - h(px, pz)) > 1)) continue; got.push([px, pz]); signs.push([wrap(px), pz, Math.floor(hash(px, pz, 6) * 16)]); } }
console.log(JSON.stringify({ posts, signs }));'''
    import tempfile; probe, fin = os.path.join(HERE, "tests", "zz_beside.mjs"), os.path.join(tempfile.mkdtemp(), "in"); open(probe, "w").write(sim); json.dump(dict(downs=[f for f in food if f[0] in POWER], cross=[list(map(float, c)) for c in cross]), open(fin, "w"))
    open(os.path.join(HERE, "scripts", "mars_posts_data.js"), "w").write("export const POSTS = [], SIGNS = [];\n")
    try: out = json.loads(subprocess.run(["sh", "tests/run_tests.sh", "zz_beside.mjs"], cwd=HERE, check=True, capture_output=True, text=True, env={**os.environ, "IN": fin, "DOORS": os.path.abspath(os.path.join(HERE, "..", "tools", "mars", "entrances.json"))}).stdout.strip().splitlines()[-1])
    finally: os.remove(probe)
    d = lambda v: json.dumps(v, separators=(",", ":"))
    open(os.path.join(HERE, "scripts", "mars_posts_data.js"), "w").write(f"// GENERATED by make_trails.py. Do not edit by hand. POSTS: [0 camp 1 hut, mx, mz, quarter turns, seed]; SIGNS: [mx, mz, direction]\nexport const POSTS = {d(out['posts'])};\nexport const SIGNS = {d(out['signs'])};\n")
    print("ways down", {k: sum(f[0] == k for f in food) for k in POWER}, "camps", sum(p[0] == 0 for p in out["posts"]), "huts", sum(p[0] == 1 for p in out["posts"]), "crossroads", len(cross), "signs", len(out["signs"]))
if __name__ == "__main__": main()
