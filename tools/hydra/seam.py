"""Is every phase as far unstitched as it should be, in every tick of every move? Measures the finished game file, not the drawing. python3 seam.py"""
import json, math, sys
import numpy as np
import moves as V, attacks as A, install as I
def gaps(o):
    """how far the halves stand apart, in units: snout sideways, neck in its middle and at its root, chest, hips; and how far one is turned against the other at the skull, in degrees"""
    def at(b, p): R, t = o[b]; return R @ p + t
    d = lambda n, p: float(np.linalg.norm(at(n + "R", p) - at(n + "L", p))); hd = V.PIV[V.IX["hd"]]
    return dict(snout=d("hd", I.SN), neck=max(d(f"nk{i}", V.PIV[V.IX[f"nk{i}"]]) for i in range(1, 8)), root=d("nk10", V.PIV[V.IX["nk10"]]), chest=d("bd0", V.PIV[V.IX["bd0"]]), hips=d("bd3", V.PIV[V.IX["bd3"]]))
MOST = {"1": dict(snout=1, neck=1, root=1, chest=1, hips=1), "2": dict(neck=1, root=1, chest=1, hips=1), "3": dict(chest=3, hips=3), "4": {}}; LEAST = {"2": dict(snout=10), "3": dict(neck=8), "4": dict(neck=30)}          # units: a sewn seam may not gape, a torn one may not heal
FREE = {("1", "crack"), ("3", "split"), ("4", "split")}
def check(b, name, F):
    """-> what is wrong with this move, in words"""
    if b not in MOST or (b, name) in FREE: return []
    G = [gaps(V.Pose(P).bones()) for P in F]; bad = []
    for k, v in MOST[b].items():
        w = max(g[k] for g in G)
        v = 3 if (b, name) == ("2", "split") else v
        if w > v and not (b == "2" and name == "split" and k in ("neck", "root")): bad.append(f"{k} gapes {w:.0f} units")
    for k, v in LEAST.get(b, {}).items():
        w = min(g[k] for g in G)
        if w < v: bad.append(f"{k} closes to {w:.0f} units")
    if b in "34" and name != "split":
        w = max(A.between(P) for P in F)
        if w > 5: bad.append(f"the two necks cross by {w:.0f} units")
    lace = {round(P[1].lace) for P in F}
    if lace != ({0} if b == "4" else {1}): bad.append("the laces of the chest are wrong")
    return [f"body {b}, {name}: {x}" for x in bad]
if __name__ == "__main__":
    bad = [x for b in "1234" for n in A.M[b] for x in check(b, n, A.frames(b, n))]; print("\n".join(bad) or "every seam is as far open as its phase, in every tick of every move"); sys.exit(bool(bad))
