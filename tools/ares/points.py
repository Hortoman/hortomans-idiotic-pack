"""The outermost points of every piece of Ares in his iron, so that a move can know where the floor is without drawing him.   python3 points.py      writes models/iron_points.json"""
import json, sys
from naked import *
def body():
    import naked, exo; none = lambda *a, **k: None; naked.onehide = lambda B, **k: setattr(B, "hide", []); [setattr(naked, n, none) for n in ("lining", "sleeve", "legs_")]; return exo.hull()
if __name__ == "__main__":
    from scipy.spatial import ConvexHull
    S, B = body(); D = {}
    for q in B.quads:
        if q.bone.startswith(("link", "prey", "jb")): continue
        D.setdefault(q.bone, []).extend([q.o + q.eu * a + q.ev * b for a in (0, 1) for b in (0, 1)])
    out = {}
    for b, P in D.items():
        P = np.array(P); P = P[ConvexHull(P).vertices] if len(P) > 8 and np.linalg.matrix_rank(P - P.mean(0), tol=.3) == 3 else P
        if len(P) > 26:          # the ones that stick out farthest in 26 directions
            V_ = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float); P = P[sorted({int((P @ v).argmax()) for v in V_})]
        out[b] = np.round(P, 2).tolist()
    (HERE / "models/iron_points.json").write_text(json.dumps(out)); print(len(out), "pieces", sum(map(len, out.values())), "points")
