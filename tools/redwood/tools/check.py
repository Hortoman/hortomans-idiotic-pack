"""measures a scan: weight, faces to draw, and whether a player can walk from each burnt heart to the open. docker logs ... | python check.py"""
import re, sys
from collections import deque
import numpy as np
rows, pal, ms = {}, [], "?"
for l in sys.stdin:
    m = re.search(r"RWP (.*)", l)
    if not m: continue
    t = m[1].split()
    if t[0] == "loaded": rows = {}; ms = t[3]
    elif t[0] == "c": rows[int(t[1]), int(t[2])] = (int(t[3]), t[4])
    elif t[0] == "palette": pal = t[1:]
N = max(k[0] for k in rows) + 1; assert len(rows) == N * N, ("scan cut short", len(rows)); Y0 = 50; V = np.zeros((N, 101, N), int)
for (x, z), (y, s) in rows.items():
    for r in s.split(","): i, _, n = r.partition("*"); n = int(n or 1); V[x, y - n + 1 - Y0:y + 1 - Y0, z] = int(i); y -= n
ids = lambda f: [i for i, p in enumerate(pal) if f(p)]; is_ = lambda f: np.isin(V, ids(f)); soft = is_(lambda p: p in ("air", "fern", "large_fern", "short_grass", "tall_grass", "leaf_litter", "moss_carpet") or "mushroom" in p); leaf = is_(lambda p: "leaves" in p); wood = is_(lambda p: p.endswith(("_log", "_wood"))); see = is_(lambda p: p == "air") | leaf
pad = np.pad(see, 1, constant_values=False); show = lambda b: sum(int((b & pad[1 + a:N + 1 + a, 1 + c:102 + c, 1 + d:N + 1 + d]).sum()) for a, c, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
print(f"{N}x{N}, made and loaded in {ms} ms | wood {wood.sum()} leaves {leaf.sum()} | faces shown: wood {show(wood)} leaves {show(leaf)}")
hearts = {}; 
for x, y, z in np.argwhere(is_(lambda p: p == "black_concrete_powder")): hearts.setdefault(next((h for h in hearts if abs(h[0] - x) + abs(h[2] - z) < 6), (x, y, z)), []).append((x, y, z))
free = lambda x, y, z: soft[x, y, z] and soft[x, y + 1, z] and not soft[x, y - 1, z]; ok = 0; tried = 0
for (x, y, z), c in hearts.items():
    if min(x, z) < 12 or max(x, z) > N - 13: continue
    tried += 1; st = [(a, b + 1, d) for a, b, d in c if free(a, b + 1, d)]; q = deque(st); seen = set(st); out = False
    while q and not out:
        a, b, d = q.popleft(); out = max(abs(a - x), abs(d - z)) >= 9
        for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for h in (0, 1, -1, -2, -3):
                n = (a + i, b + h, d + k)
                if n not in seen and free(*n) and (h < 1 or soft[a, b + 2, d]): seen.add(n); q.append(n); break
    ok += out
print(f"hollow trees well inside the scan: {tried}, walk-in from outside: {ok}")
