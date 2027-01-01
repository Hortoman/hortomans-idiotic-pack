#!/usr/bin/env python3
"""An island of its own (a row of zoo_isles.js) as one sees it, from the real fills in half blocks: from the air, and from where one arrives. A check of shape, not a screenshot.
python3 tools/isle_view.py OUTDIR KEY [view ...]      a view is air, back, arrive, or ex,ey,ez,lx,ly,lz[,fov]: eye and what it looks at"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from zoo_common import dump, color
from zoo_island_view import halves, THIN
from voxel_view import shoot
import safari_view                                             # its block colours
F = 64
def scene(i, roof=None):
    """The island as a grid once, for all its views. roof: nothing above this height is drawn."""
    ls = i["land"]; x0, x1, z0, z1 = min(l["x0"] for l in ls) - 1, max(l["x1"] for l in ls) + 1, min(l["z0"] for l in ls) - 1, max(l["z1"] for l in ls) + 1
    ops = [o for o in i["ops"] if o[6] != "barrier"]; y0 = min(o[1] for o in ops) - 1; y1 = roof or max(o[4] for o in ops) + 2
    g, names = halves(ops, x0, x1, y0, y1, z0, z1)[:2]
    return g, [(0, 0, 0, 0)] + [(*color(n), .15 if n.endswith("glass") else .55 if n in THIN else .7 if n == "water" else 1) for n in names[1:]], (x0, y0, z0), (x1, y1, z1)
def views(i):
    ls = i["land"]; x0, x1, z0, z1 = min(l["x0"] for l in ls), max(l["x1"] for l in ls), min(l["z0"] for l in ls), max(l["z1"] for l in ls); mx, mz, w = (x0 + x1) / 2, (z0 + z1) / 2, max(x1 - x0, z1 - z0); a, k = i["arrive"], i["look"]
    return {"air": (x0 - w * .25, F + w * .62, z0 - w * .38, mx, F, mz, 56), "back": (x1 + w * .25, F + w * .62, z1 + w * .38, mx, F, mz, 56), "arrive": (a["x"], a["y"] + 1.62, a["z"], k["x"], k["y"], k["z"], 78)}
def view(sc, v, w=1100, h=720):
    g, P, lo, _ = sc; q = lambda p: tuple((a - o) * 2 for a, o in zip(p, lo)); return shoot(g, P, q(v[:3]), q(v[3:6]), w, h, v[6] if len(v) > 6 else 78, sun=(-.5, .75, -.42), haze=3000, steps=1500)
def island(key, d=None): return next(i for i in (d or dump(False, [key]))["isles"] if i["key"] == key)
if __name__ == "__main__":
    i = island(sys.argv[2]); sc = scene(i); V = views(i)
    for n, s in enumerate(sys.argv[3:] or V): view(sc, V[s] if s in V else tuple(map(float, s.split(",")))).save(f"{sys.argv[1]}/isle_{i['key']}_{s if s in V else n}.png"); print(s)
