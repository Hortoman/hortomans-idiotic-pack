#!/usr/bin/env python3
"""Pictures of the Tower of Babel from the generator's own blocks, on made-up hills.   python3 tools/babel_view.py OUTDIR [view ...]"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "QoL_BP")]
from voxel_view import shoot
import babel_tower as T
W, P = 270, 39                                   # the picture's land, and where the 192 blocks of the build start in it
O = P + 96                                       # block 0, 0
SEE = {"glass": .3, "water": .75, "fall": .6, "lantern": 1, "bars": .5, "web": .3, "chain": .6, "palehang": .6, "fern": .55, "shortgrass": .5, "dead": .5, "poppy": .5}
def scene(g):
    n = len(T.KEYS); pal = [(0, 0, 0, 0)] + [(*T.RGB[k], 0 if k == "air" else SEE.get("bars" if k.startswith("bars") else k, 1)) for k in T.KEYS] + [(110, 146, 70, 1), (134, 96, 67, 1), (125, 125, 125, 1)]
    hill = T.smooth_noise(11, 34, (W, W, 1))[:, :, 0] * 13 + T.smooth_noise(12, 11, (W, W, 1))[:, :, 0] * 3 - 3; top = 127 + np.round(np.maximum(hill, -2)).astype(int)
    v = np.zeros((W, 384, W), np.uint8)
    for y in range(110, 150): v[:, y][top > y] = n + 2; v[:, y][top == y] = n + 1
    v[:, :110] = n + 3; own = g.transpose(0, 2, 1); part = v[P:P + 192, :, P:P + 192]; part[own > 0] = own[own > 0]; part[own == T.AIR] = 0
    return v, pal
def room(kind, pick, high=2.6):                    # stand in a corner of a hall of this kind and look across it
    f = [p for p in T.PLAN if p.kind == kind and pick(p)][0]; hs = [h for h in f.halls if h not in f.guards]; h = max([q for q in hs if q not in f.tall_down] or hs, key=lambda q: (q in f.tall_up, q[2] * q[3]) if kind == "granary" else q[2] * q[3]); x, z, w, d = T.span(h); return (x + 1.2, f.Lf + 1 + high, z + 1.5), (x + w, f.Lf + 2, z + d - 1)
VIEWS = {"far": ((235, 262, 190), (0, 215, 0)), "ground": ((112, 136, 74), (0, 200, 0)), "rim": ((88, 134, -60), (10, 72, 10)), "gate": ((9, 17, 54), (-3, 8, 44)), "ledge": ((45, 124, 30), (38, 108, -40)), "bridge": ((3, 14, 60), (0, 30, 20)), "upper": ((75, 300, 60), (0, 285, 0)), "arena": ((34, 376, 14), (-6, 350, -6)), "arena_eye": ((-14, 353.6, 14), (6, 358, -6)),
         "cistern": ("cistern", lambda p: p.tall_up), "granary": ("granary", lambda p: p.halls), "labyrinth": ("labyrinth", lambda p: p.halls), "crypt": ("crypt", lambda p: p.halls), "chamber": ("chamber", lambda p: p.halls), "vault": ("vault", lambda p: p.halls), "shrine": ("shrine", lambda p: p.halls)}
if __name__ == "__main__":
    out = sys.argv[1]; pick = sys.argv[2:]; g = np.load(os.environ["BABEL"]) if os.environ.get("BABEL") else T.master(); v, pal = scene(g)
    for name, (eye, look) in VIEWS.items():
        if pick and name not in pick: continue
        if isinstance(eye, str): T.PLAN or T.PLAN.extend(T.M.plans()); eye, look = room(eye, look)
        shoot(v, pal, (eye[0] + O, eye[1], eye[2] + O), (look[0] + O, look[1], look[2] + O), 900, 640).save(os.path.join(out, f"babel_{name}.png")); print(name, flush=True)
