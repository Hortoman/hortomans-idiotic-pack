#!/usr/bin/env python3
"""Ares in his chains in the chamber of the factory: his own drawn points in the blocks of mars_factory.py.   FACTORY=grid.npz python3 tools/ares/in_factory.py OUT.png"""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "ik"), str(H.parent)]
import numpy as np
import moves, naked, exo, fight, chains, fall, wall_chains
from moves import *
import factory_view as FV
from voxel_view import shoot, glow_of
import os, pickle
MV_ = moves; SHUT[0] = 7.
if os.path.exists("/tmp/ironB.pkl"): S, B = pickle.load(open("/tmp/ironB.pkl", "rb"))
else: import points; S, B = points.body(); B.quads = [q for q in B.quads if q.bone != "prey" and not q.bone.startswith(("jbc_", "jbr_", "jbo_", "jbj_"))]; B.paint()
WHEN = float(sys.argv[2]) if len(sys.argv) > 2 else 0.          # seconds after the lever
F = chains.hang(S, dict(idle=(fight.draw(S, fight.sets(1., {"y": [(0, 0), (1., 0)]}, True)), 1., True), cut=(fall.cut(S), fall.END, False)), 4.2)["cut"][0]; P = F[min(len(F) - 1, round(WHEN * 20))].bones(); pts, cols = [], []
Sc, Bc, X0, _ = wall_chains.build(); Pc = wall_chains.moves_(Sc, X0)["cut"][0][round(WHEN * 20)].bones()
def put(q, M, size):
    t = np.nan_to_num(np.asarray(q.tex, float), nan=-1); n, m = t.shape[:2]; k = 2 if size == 8 else 1; u, v = np.meshgrid((np.arange(n * k) + .5) / (n * k), (np.arange(m * k) + .5) / (m * k), indexing="ij"); R_, t_ = M[q.bone]; W = (q.o + u[..., None] * q.eu + v[..., None] * q.ev).reshape(-1, 3) @ R_.T + t_; N_ = R_ @ un(np.cross(q.eu, q.ev)); N_ = N_ * (1 if N_ @ (R_ @ q.n) >= 0 else -1); c = np.repeat(np.repeat(t, k, 0), k, 1).reshape(-1, t.shape[2]); ok = c[:, 0] >= 0
    nw = np.array((-N_[0], N_[1], -N_[2])); light = .42 + .55 * max(0, nw @ np.array((.0, .25, -.95))) * np.array((1.5, .9, .5)) + .30 * max(0, -nw[1]) * np.array((1.5, .8, .4)) + .22 * max(0, nw[2]); pts.append((W * (-1, 1, -1) / size)[ok]); cols.append((c[:, :3] * light)[ok])
[put(q, P, 8) for q in B.quads]; [put(q, Pc, 16) for q in Bc.quads]
pts, cols = np.concatenate(pts) + (64.5, 35, 40.5 + 4.3 + 33), np.concatenate(cols); v, pal, tex, base = FV.scene(); ids = lambda *n: [i for i, b in enumerate(base) if b in n]; lamps = {**{i: (1.1, .42, .10) for i in ids("lava", "flowing_lava")}, **{i: (.5, .2, .05) for i in ids("magma")}, **{i: (.25, .6, .65) for i in ids("soul_lantern")}, **{i: (1, .7, .35) for i in ids("lantern")}}
for name, e, l, fov in (("", (190, 41, 66), (160, 57, 40), 88), ("_2", (160, 40, 76), (160, 54, 38), 92)): shoot(v, pal, (e[0] - 95.5, e[1], e[2] + 33.5), (l[0] - 95.5, l[1], l[2] + 33.5), 1200, 900, fov=fov, tex=tex, glow=glow_of(v, lamps, power=.55), actor=(pts, cols, .05), **{**FV.IN, "ambient": .30}).save(sys.argv[1].replace(".png", name + ".png"))
