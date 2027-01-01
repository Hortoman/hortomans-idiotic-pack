#!/usr/bin/env python3
"""Every scene of the museum island, measured from the real fills and the pack's own models, in everything a figure does there (the star of a room also plays its acts, "See It Move").
  faces   degrees between the way a figure looks and the visitor, from where he stands and from where he comes, the worse of both: star 45 at most, nobody over 90
  feet    its lowest point over the block under it, held and in its small motion: 0.1 at most. An act may leap, or scrape a quarter of a block deep
  air     blocks to the next wall or ceiling (the largest of a house: 2 at least), to what stands in the room and to its neighbours: nobody touches anything
python3 tools/museum_check.py [title ...]       one line a figure, ! = wrong, and at the end how many are"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import diorama_view as V, still_space as S
from zoo_island_view import halves
CELL, SOFT = .2, ("grass", "fern", "bush", "flower", "poppy", "dandelion", "daisy", "cornflower", "bluet", "roots", "web", "carpet", "button", "sign", "vine", "chain", "sprouts", "mushroom", "petals")
FULL = ("grass_block", "dirt_with_roots", "brown_mushroom_block", "red_mushroom_block", "mushroom_stem")
DIGS = ("dig", "sink")          # poses with their claws in the earth, as they are meant
LOWER = {"look_humbaba_phase4": .8}          # his blade drags on the ground; his feet are on it (make_stills.py)
def dense(fs_sc, m, n=4):
    """points all over a figure's faces"""
    fs, sc = fs_sc; P = np.stack([p for p, _ in fs]); k = np.linspace(0, 1, n); a, b = [v.ravel() for v in np.meshgrid(k, k)]
    Q = ((1 - a) * (1 - b))[None, :, None] * P[:, None, 0] + (a * (1 - b))[None, :, None] * P[:, None, 1] + (a * b)[None, :, None] * P[:, None, 2] + ((1 - a) * b)[None, :, None] * P[:, None, 3]
    return V.corners(m, [(Q.reshape(-1, 3), 0)], sc)
def cloud(key):
    """of one figure at the origin: {part: (points in cells of CELL, lowest point at each moment)}, part = held, rest, acts"""
    mob, pose, coat, age = key; m = S.figure(mob, pose, coat, age); out = {"held": [dense(V.still(m), m)]}
    for n, t, b in S.moments(m, .25): out.setdefault("rest" if n == "rest" else "acts", []).append(dense(V.still(m, b), m, 3))
    return key, {k: (np.unique(np.round(np.concatenate(v) / CELL).astype(np.int32), axis=0) * CELL, [float(q[:, 1].min()) for q in v]) for k, v in out.items()}
def key(m): return (m["id"][10:], S.known(m["id"][10:])["poses"][m["still"]["pose"]], m["still"]["coat"], m["still"].get("age"))
def put(P, m):
    a = np.radians(m["still"]["yaw"]); return np.stack([np.cos(a) * P[:, 0] - np.sin(a) * P[:, 2] + m["spot"]["x"], P[:, 1] + m["y"], np.sin(a) * P[:, 0] + np.cos(a) * P[:, 2] + m["spot"]["z"]], 1)
def check(d, e, C):
    from scipy.spatial import cKDTree
    x0, x1, z0, z1, y = e["x0"], e["x1"], e["z0"], e["z1"], e["y"]; lo = np.array((x0 - 2, y - 1, z0 - 2)); g, names = halves(d["ops"], x0 - 2, x1 + 3, y - 1, y + e["high"] + 3, z0 - 2, z1 + 3)
    hard = np.array([False] + [n.startswith(FULL) or not any(s in n for s in SOFT) and n != "water" for n in names[1:]]); solid = hard[g]; st, come = V.stand(e); wrong = 0; W = []
    for i, m in enumerate(e["members"]):
        c = C[key(m)]; parts = ("held", "rest", "acts") if i == 0 and "acts" in c else ("held", "rest"); W.append(put(np.concatenate([c[p][0] for p in parts]), m))
    air = [(x0 + 1, x1, z0 + 1, z1, y + e["high"])][0]; air = (x0 + (0 if e["end"] or e["side"] < 0 else 2) + (1 if e["end"] else 0), x1 + 1 - (2 if e["side"] < 0 and not e["end"] else 0) - (1 if e["end"] else 0), z0 + (0 if e["end"] else 1), z1 + 1 - (2 if e["end"] else 1), y + e["high"])
    big = max(range(len(W)), key=lambda i: np.prod(np.ptp(W[i], 0)))
    for i, m in enumerate(e["members"]):
        P = W[i]; a = np.radians(m["still"]["yaw"]); fwd = np.array((-np.sin(a), np.cos(a))); at = np.array((m["spot"]["x"], m["spot"]["z"])); turn = [float(np.degrees(np.arccos(np.clip(fwd @ (q - at) / np.linalg.norm(q - at), -1, 1)))) for q in (st, come)]
        c = C[key(m)]; held = put(c["held"][0], m); foot = held[held[:, 1] < held[:, 1].min() + .25]; cells = np.floor((foot[:, [0, 2]] - lo[[0, 2]]) * 2).astype(int); top = []
        for cx, cz in np.unique(cells, axis=0):
            col = solid[cx, :, cz]; h = int(np.floor((m["y"] + .3 - lo[1]) * 2)); k = h
            while k >= 0 and not col[k]: k -= 1
            top.append((k + 1) / 2 + lo[1])
        ground = max(set(top), key=top.count); low = [v + m["y"] - ground for p in ("held", "rest") for v in c[p][1]]; acts = [v + m["y"] - ground for v in c["acts"][1]] if i == 0 and "acts" in c else [0]
        room = [P[:, 0].min() - air[0], air[1] - P[:, 0].max(), P[:, 2].min() - air[2], air[3] - P[:, 2].max(), air[4] - P[:, 1].max()]
        q = np.floor((P - lo) * 2).astype(int); ok = ((q >= 0) & (q < g.shape)).all(1) & (P[:, 1] > ground + .25); q = q[ok]; inside = solid[q[:, 0], q[:, 1], q[:, 2]]; touched = {names[v] for v in np.unique(g[q[inside][:, 0], q[inside][:, 1], q[inside][:, 2]])} if inside.sum() > 2 else set()
        near = min([(float(cKDTree(W[j]).query(P)[0].min()), j) for j in range(len(W)) if j != i], default=(99, -1))
        bad = [n for n, w in (("faces", max(turn) > (45 if i == 0 else 90)), ("feet", key(m)[1] not in DIGS and (max(low) > .1 or min(low) < -LOWER.get(key(m)[0], .1) or min(acts) < -max(.25, LOWER.get(key(m)[0], 0)))), ("wall", min(room) < (2 if i == big and e["house"] != "x" else .3)), ("touches", bool(touched)), ("neighbour", near[0] < .3)) if w]; wrong += bool(bad)
        print(f"{'!' if bad else ' '} {e['title'][:15]:15} {i} {key(m)[0][:26]:26} {key(m)[1][:9]:9} faces {turn[0]:4.0f} {turn[1]:4.0f} | feet {min(low):5.2f}..{max(low):4.2f} acts {min(acts):5.2f} | air w{room[0]:5.1f} e{room[1]:5.1f} n{room[2]:5.1f} s{room[3]:5.1f} up{room[4]:5.1f} | next {near[0]:4.1f} | {' '.join(bad)} {' '.join(sorted(touched))[:80]}")
    return wrong
if __name__ == "__main__":
    d = V.museum(); R = [e for e in d["rooms"] if not sys.argv[1:] or e["title"] in sys.argv[1:]]; keys = sorted({key(m) for e in R for m in e["members"]}, key=str)
    with ProcessPoolExecutor(3) as X: C = dict(X.map(cloud, keys, chunksize=1))
    n = sum(check(d, e, C) for e in R); print(f"{len(R)} rooms, {sum(len(e['members']) for e in R)} figures, {n} wrong"); sys.exit(bool(n))
