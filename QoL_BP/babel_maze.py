#!/usr/bin/env python3
"""The mazes of the Tower of Babel, as plans (no blocks yet): 35 floors in seven stages, one maze a floor (his order, 2026-12-30).
Every floor is a grid of cells six blocks apart (five open, one of wall). The way up is the dead end FURTHEST from where you arrive, and it is in the same place on the
next floor, where the next maze starts. Treasure hides in sealed cells that only a ladder from the floor above or below reaches. `python3 babel_maze.py` prints the plans."""
import random
from collections import deque

#        floors, outer half width, inner half width (a multiple of 6), kind
STAGES = [(6, 46, 42, "cistern"), (5, 43, 36, "granary"), (5, 39, 36, "labyrinth"), (5, 35, 30, "crypt"), (5, 31, 24, "chamber"), (5, 27, 24, "vault"), (4, 23, 18, "shrine")]
FLOOR_H, FIRST = 10, 1                      # a floor every ten layers; the first floor's slab is layer 1
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
#        chance of halls, sizes, tall halls per stage, secret cells per floor, extra doors (a way round), narrow doors
STYLE = {"cistern": (9, [(3, 3), (3, 2), (2, 3), (2, 2)], 3, 3, .10, .1), "granary": (7, [(3, 2), (2, 3), (2, 2)], 2, 3, .08, .2), "labyrinth": (1, [(2, 2)], 1, 3, .04, .35),
         "crypt": (4, [(2, 2), (2, 1), (1, 2)], 1, 2, .05, .4), "chamber": (3, [(2, 2), (2, 1), (1, 2)], 1, 2, .05, .4), "vault": (2, [(2, 2), (1, 2), (2, 1)], 1, 2, .04, .5), "shrine": (1, [(2, 2)], 1, 1, 0, .6)}

WIND = {"cistern": .35, "granary": .4, "labyrinth": .8, "crypt": .55, "chamber": .6, "vault": .7, "shrine": .7}      # high: long winding passages; low: many short branches

class Floor:
    """cells (cx, cz) cover x 6cx+1 .. 6cx+5. doors: {frozenset(two cells): width}. start / up: (cell, direction of its one door)."""
    def __init__(s, n, stage, half, kind): s.n, s.stage, s.half, s.kind = n, stage, half, kind; s.Lf = FIRST + n * FLOOR_H; s.halls, s.doors, s.start, s.up, s.secret, s.shafts, s.tall_up, s.tall_down, s.guards, s.garden = [], {}, None, None, [], [], [], [], [], None
    def inside(s, c, half=None): k = (half or s.half) // 6; return -k <= c[0] < k and -k <= c[1] < k
    def cells(s): k = s.half // 6; return [(a, b) for a in range(-k, k) for b in range(-k, k)]
    def hall_of(s, c): return next((h for h in s.halls if h[0] <= c[0] < h[0] + h[2] and h[1] <= c[1] < h[1] + h[3]), None)
    def degree(s, c): return sum(c in d for d in s.doors)

def step(c, d): return c[0] + DIRS[d][0], c[1] + DIRS[d][1]
def rect(h): return [(a, b) for a in range(h[0], h[0] + h[2]) for b in range(h[1], h[1] + h[3])]

def build(rng, f, start, below_tall, next_half, last):
    """Fills in one floor. `below_tall`: halls of the floor below that rise through this one."""
    tries, sizes, tall, _, extra, narrow = STYLE[f.kind]; k = f.half // 6; taken = {}
    def claim(h, name=None):
        for c in rect(h): taken[c] = name or tuple(h)
        f.halls.append(tuple(h))
    f.start = start
    if start: taken[start[0]] = "start"
    else:                                          # the ground floor: a gate in the middle of each side; only the north one leads on, the rest are guard rooms
        for h in ((-1, -k, 2, 1), (-1, k - 1, 2, 1), (-k, -1, 1, 2), (k - 1, -1, 1, 2)): claim(h)
        f.guards = [tuple(h) for h in f.halls[1:]]
    for h in below_tall: claim(h); f.tall_down.append(tuple(h))
    gate = {step(*start)} if start else set()
    for _ in range(tries * 6):
        if len(f.halls) >= tries + 4 * (not start): break
        w, d = rng.choice(sizes); h = (rng.randrange(-k, k - w + 1), rng.randrange(-k, k - d + 1), w, d); near = [(a, b) for a in range(h[0] - 1, h[0] + w + 1) for b in range(h[1] - 1, h[1] + d + 1)]
        if any(c in taken for c in near) or gate & set(rect(h)): continue
        claim(h)
    node = {c: taken.get(c, c) for c in f.cells()}; shut = {"start"} | set(f.guards)
    root = node[step(*start)] if start else f.halls[0]
    links = {}
    for c in f.cells():
        for d in (0, 2):
            e = step(c, d)
            if f.inside(e) and node[c] != node[e] and node[c] not in shut and node[e] not in shut: links.setdefault(node[c], []).append((node[e], c, e)); links.setdefault(node[e], []).append((node[c], e, c))
    for v in links.values(): rng.shuffle(v)
    width = lambda: 1 if rng.random() < narrow else 3
    seen, stack = {root}, [root]
    while stack:
        here = stack[-1] if rng.random() < WIND[f.kind] else rng.choice(stack); way = next((l for l in links[here] if l[0] not in seen), None)
        if not way: stack.remove(here); continue
        seen.add(way[0]); f.doors[frozenset(way[1:])] = width(); stack.append(way[0])
    f.live = {c for c in f.cells() if node[c] in seen}
    if start: f.doors[frozenset((start[0], step(*start)))] = 3; f.live.add(start[0])
    f.tall_next = [h for h in f.halls if last is False and h not in f.tall_down and h not in f.guards and h != (-1, -k, 2, 1) and h[2] * h[3] >= 4 and all(f.inside(c, next_half) for c in rect(h))][:tall if rng.random() < .75 else 0]
    f.node = node; far = distances(f, root); blocked = {c for h in f.tall_next for c in rect(h)}
    ends = []
    for c in f.live:
        if node[c] != c or f.degree(c) != 1 or c in blocked: continue
        d = next(d for d in range(4) if frozenset((c, step(c, d))) in f.doors); q = step(c, d)
        if all(f.inside(p, next_half) for p in (c, q)): ends.append((far[c] * rng.uniform(.85, 1), c, d))
    _, c, d = max(ends); f.up = (c, d); f.doors[frozenset((c, step(c, d)))] = 3
    long = distances(f, root)[c]                    # a few extra doors, so it is not one single thread; never a real short cut
    for v in list(links):
        for (o, a, b) in links[v]:
            key = frozenset((a, b))
            if rng.random() > extra / 2 or key in f.doors or c in (a, b) or any(frozenset((x, y)) in f.doors for x in f.cells() if node[x] == v for y in (step(x, i) for i in range(4)) if node.get(y) == o): continue
            f.doors[key] = 1
            if distances(f, root)[c] < long * .8: del f.doors[key]
    f.way = path(f, root, c); f.steps = len(f.way)
    return f

def neighbours(f, v):
    for key in f.doors:
        a, b = key
        if f.node[a] == v: yield f.node[b]
        elif f.node[b] == v: yield f.node[a]
def distances(f, root):
    near = {}
    for key in f.doors: a, b = (f.node[c] for c in key); near.setdefault(a, []).append(b); near.setdefault(b, []).append(a)
    out, q = {root: 0}, deque([root])
    while q:
        v = q.popleft()
        for o in near.get(v, []):
            if o not in out: out[o] = out[v] + 1; q.append(o)
    return out
def path(f, root, goal):
    far = distances(f, root); out = [goal]
    while out[-1] != root: out.append(min(neighbours(f, out[-1]), key=lambda v: far.get(v, 1e9)))
    return out[::-1]

def plans(seed=1906):
    rng = random.Random(seed); floors, start, tall = [], None, []
    kinds = [(s, half, kind) for s, (count, _, half, kind) in enumerate(STAGES) for _ in range(count)]
    for n, (s, half, kind) in enumerate(kinds):
        last = n + 1 == len(kinds) or kinds[n + 1][0] != s
        f = build(rng, Floor(n, s, half, kind), start, tall, kinds[n + 1][1] if n + 1 < len(kinds) else half, last); f.tall_up = f.tall_next
        floors.append(f); start, tall = f.up, f.tall_next
    for f in floors:                                # a door to the hanging gardens on the first floor of every stage above the ground
        if f.n and floors[f.n - 1].stage != f.stage:
            k = f.half // 6; edge = [(c, d) for c in f.live for d in range(4) if f.node[c] == c and c not in (f.start[0], f.up[0]) and not f.inside(step(c, d)) and (2 if d < 2 else 1) and abs((c[1] if d < 2 else c[0]) * 6 + 3) in (15, 27) and abs((c[1] if d < 2 else c[0]) * 6 + 3) <= STAGES[f.stage][1] - 5]
            f.garden = max(edge, key=lambda e: distances(f, f.node[step(*f.start)])[f.node[e[0]]] * rng.uniform(.6, 1))
    # secrets: a dead end walled up, and a ladder to it from the floor above or below
    for f in floors:
        busy = lambda g, c: c not in g.live or g.node[c] != c or c in ((g.start or [None])[0], g.up[0]) or c in [s for s in g.secret] or c in [s[0] for s in g.shafts] or (g.garden and c == g.garden[0])
        ends = [c for c in f.live if not busy(f, c) and f.degree(c) == 1]; rng.shuffle(ends); want = STYLE[f.kind][3]
        for c in ends:
            if want == 0: break
            for o in rng.sample([f.n - 1, f.n + 1], 2):
                if not 0 <= o < len(floors) or busy(floors[o], c): continue
                g = floors[o]; low, high = (f, g) if o > f.n else (g, f)
                shut = next(k for k in f.doors if c in k)
                free = [d for d in range(4) if frozenset((c, step(c, d))) not in g.doors]
                if not free: continue
                del f.doors[shut]; f.secret.append(c); d = rng.choice(free)
                for t in (low, high): t.shafts.append((c, d, t is low))
                want -= 1; break
    return floors

if __name__ == "__main__":
    for f in plans():
        print(f"floor {f.n + 1:2d} stage {f.stage + 1} {f.kind:9s} {len(f.live):3d} cells, {len(f.halls)} halls, way up {f.steps} rooms on, secrets {len(f.secret)}, tall {len(f.tall_up)}, garden {bool(f.garden)}")
