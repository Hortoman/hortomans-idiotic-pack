#!/usr/bin/env python3
"""The trails of Mars, grown by a slime mould (T64's factory brought the order, 2027-01-01: "find a slime mold algorythm to populate mars with trails between areas with towns and other actual landmarks like the temple and factory as nodes of the network").

The mould is Physarum polycephalum as Tero and others put it into equations ("Rules for biologically inspired adaptive network design", Science 2010, the one that grew the railways of Tokyo): the land is a net of tubes; food lies at
the towns and landmarks; between two of them flows Q = D / L * (p_i - p_j); a tube that carries much grows, one that carries little withers: dD/dt = |Q|^g / (1 + |Q|^g) - D. What is left is a net that is short, and has ways round.
Here the length L of a tube is what it costs to WALK it on the real ground, so the mould goes round mountains, along canyons and through passes by itself. Another known model (Jones: a swarm of agents that follow their own trace)
draws prettier veins but does not promise that two towns are joined, so it was not taken.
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
const P = [Math.floor(G.LANDING.x) - G.X0, Math.floor(G.LANDING.z) - G.Z0], m = (la, lo) => { const p = G.place(la, lo); return [Math.round(p.mx), Math.round(p.mz)]; };
fs.writeFileSync(process.env.OUT + ".json", JSON.stringify({ pad: P, towns: T.allTowns().map((t) => [t.mx, t.mz, t.variant]), tomb: D.PIECES.map(([i, j]) => [P[0] + D.CORNER[0] + i * 16, P[1] + D.CORNER[1] + j * 16]), factory: S.FACTORY, sites: A.SITES, olympus: m(17.2, 226.2), canyon: m(-10.5, 287), hellas: m(-42, 70) }));
''' % (W // F, HZ // F, HZ // F, W // F, W // F, F, F / 2, F, F / 2)
    import tempfile; out, probe = os.path.join(tempfile.mkdtemp(), "h"), os.path.join(HERE, "tests", "zz_trails.mjs"); open(probe, "w").write(sim)
    try: subprocess.run(["sh", "tests/run_tests.sh", "zz_trails.mjs"], cwd=HERE, check=True, capture_output=True, text=True, env={**os.environ, "OUT": out})
    finally: os.remove(probe)
    return np.fromfile(out, np.uint16).reshape(HZ // F, W // F).astype(float), json.load(open(out + ".json"))
NB = [(1, 0), (0, 1), (1, 1), (1, -1)]
price = lambda s: 1 + 2.5 * s + 70 * np.maximum(0, s - .42) ** 2 + 900 * np.maximum(0, s - .8) ** 2          # what a block of way costs, s = how steep

def nodes(I):
    """food: [name, mx, mz]"""
    px, pz = I["pad"]; f = I["factory"]; g, q = I["sites"]["gate"], I["sites"]["quarry"]
    out = [["landing", px + 108, pz + 4], ["factory", f["mx"] + f["w"] + 13, pz + g[2]], ["quarry", px + q[0], f["mz"] - 13], ["olympus", *I["olympus"]], ["canyon", *I["canyon"]], ["hellas", *I["hellas"]]]
    return out + [["town", a, b] for a, b, _ in I["towns"]]
def closed(I):
    """where no trail may lie: the ground of temple and factory, the ice"""
    no = np.zeros((HZ // F, W // F), bool); no[:8] = no[-8:] = True; f = I["factory"]; px, pz = I["pad"]
    no[f["mz"] // F - 1:(f["mz"] + f["h"]) // F + 1, f["mx"] // F - 1:(f["mx"] + f["w"]) // F + 1] = True
    for x, z in I["tomb"]: no[int(z) // F - 1:int(z) // F + 3, int(x) // F - 1:int(x) // F + 3] = True
    no[(pz + 200) // F:(pz + 540) // F, (px - 140) // F:(px + 140) // F] = True
    return no

def mould(H, no, food):
    """the mould on a net of 32 blocks: conductivity of every tube after STEPS"""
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
    dist = np.hypot((xy[:, None, 0] - xy[None, :, 0] + W / 2) % W - W / 2, xy[:, None, 1] - xy[None, :, 1]); near = np.argsort(dist, 1)[:, 1:9]
    for step in range(STEPS):
        g = D / L; A = sparse.coo_matrix((np.concatenate([g, g, -g, -g]), (np.concatenate([E[:, 0], E[:, 1], E[:, 0], E[:, 1]]), np.concatenate([E[:, 0], E[:, 1], E[:, 1], E[:, 0]]))), (n, n)).tocsc() + sparse.identity(n, format="csc") * 1e-9
        lu = splu(A, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0., options=dict(SymmetricMode=True)); grow = np.zeros(len(E)); pairs = [(i, int(near[i, rng.integers(0, 8)])) for i in range(m)] + [(0, int(rng.integers(1, m))), (1, int(rng.integers(2, m)))] * 4
        rhs = np.zeros((n, len(pairs)))
        for c, (i, j) in enumerate(pairs): rhs[at[i], c] += FEED; rhs[at[j], c] -= FEED
        p = lu.solve(rhs); total = np.zeros(len(E))
        for c in range(0, len(pairs), 24): total += (np.abs(g[:, None] * (p[E[:, 0], c:c + 24] - p[E[:, 1], c:c + 24])) ** GAMMA).sum(1)
        q = total * 1.6; D = np.maximum(1e-7, D + DT * (q / (1 + q) - D))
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
    return [(p, float(np.median([D[g[a][b]] for a, b in zip(p, p[1:])]))) for p in strands()]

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
    H, I = land(); no = closed(I); food = nodes(I); print(len(food), "nodes"); E, L, D, at, nx = mould(H, no, food); V = veins(E, L, D, at, food); print(len(V), "veins, thickness", np.round(np.quantile([t for _, t in V], [0, .25, .5, .75, 1]), 2))
    name = {int(a): i for i, a in enumerate(at)}; fine = {}; k = C // F; V.sort(key=lambda v: -v[1]); q3, q1 = np.quantile([t for _, t in V], [.72, .30]); laid = set(); lines = []; lost = []
    def spot(c):          # where a knot of the net lies on the fine grid: the food itself, or the flattest place of its square
        if c in fine: return fine[c]
        if c in name: _, x, z = food[name[c]]; fine[c] = (int(x // F) % (W // F), int(z // F)); return fine[c]
        i, j = c % nx * k, c // nx * k; sq = [(x, z) for x in range(i, i + k) for z in range(j, j + k)]; s = lambda u: float(np.ptp(H[max(0, u[1] - 1):u[1] + 2, max(0, u[0] - 1):u[0] + 2])) + 99 * no[u[1], u[0]]; fine[c] = min(sq, key=s); return fine[c]
    for cells, t in V:
        cor = np.zeros(H.shape, bool)
        for c in cells: i, j = c % nx * k, c // nx * k; cor[max(0, j - 12):j + k + 12][:, np.arange(i - 12, i + k + 12) % H.shape[1]] = True
        a, b = spot(cells[0]), spot(cells[-1]); 
        if a == b: continue
        if abs(a[0] - b[0]) > H.shape[1] / 2: b = (b[0] + (H.shape[1] if a[0] > b[0] else -H.shape[1]), b[1])
        p = walk(H, no, a, b, laid, cor)
        if p is None: p0 = walk(H, no, a, (b[0], b[1]), laid, np.ones_like(cor)); p = p0
        if p is None: lost.append((a, b)); continue
        laid |= {(x % H.shape[1], z) for x, z in p}; lines.append([p, 5 if t >= q3 else 3 if t >= q1 else 2])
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
    # rounder, cut at the towns' doors, points about 8 apart
    ends = {}; [ends.__setitem__(q, ends.get(q, 0) + 1) for p, _ in out for q in (((p[0][0] % H.shape[1]), p[0][1]), ((p[-1][0] % H.shape[1]), p[-1][1]))]
    towns = np.array([[x, z] for n, x, z in food if n == "town"], float); final = []; worst = []; total = 0; rng = np.random.default_rng(3)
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
        r = best[1]; d = np.maximum(np.abs((r[:, None, 0] - towns[None, :, 0] + W / 2) % W - W / 2), np.abs(r[:, None, 1] - towns[None, :, 1])).min(1); ok = d >= 25; labs, cnt = ndimage.label(ok)
        for lab in range(1, cnt + 1):
            i = np.nonzero(labs == lab)[0]
            if len(i) < 4: continue
            i = i[::4] if (len(i) - 1) % 4 == 0 else np.append(i[::4], i[-1]); pts = np.round(r[i]).astype(int); pts = pts[np.append(True, np.any(np.diff(pts, axis=0), axis=1))]
            if len(pts) > 1: final.append([w, pts])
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
    worst.sort(reverse=True); print(len(rows), "lines,", round(total), "blocks of trail; widths", {w: sum(r[0] == w for r in rows) for w in (5, 3, 2)}, "steepest", round(max(steep), 2), "over .8:", sum(s > .8 for s in steep), "of", len(steep), "; farthest from the ground", [(round(a), tuple(map(int, b))) for a, b in worst[:8]], "lines over 6:", sum(a > 6 for a, _ in worst))
    np.savez("/tmp/trails.npz", H=H, food=np.array([[x, z] for _, x, z in food]), lines=np.array([(r[0], *map(int, a), *map(int, b)) for r, (w, p, y) in zip(rows, data) for a, b in zip(p, p[1:])]))
if __name__ == "__main__": main()
