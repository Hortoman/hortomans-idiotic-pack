"""Do the legs behave? For every move of the twins (or the bodies named): the fastest turn of each limb bone in a tick, knees that flip over, feet that cannot be reached, parts under the floor. python3 joints.py [R 5 1 ...]"""
import sys, math
import numpy as np
from scipy.spatial.transform import Rotation as Rot
import moves as V, attacks as A
def look(b, n, F, sides):
    T = A.M[b][n][1]; O = [V.Pose(P).bones() for P in F]; out = []
    for sd in sides:
        g = V.TAG[sd]
        for k in ("ar", "lg"):
            L = V.LIMB[sd, k]; H = L.home + g; R = [np.stack([o[H][0].T @ o[f"{k}1{g}"][0], o[f"{k}1{g}"][0].T @ o[f"{k}2{g}"][0], o[f"{k}2{g}"][0].T @ o[f"{k}3{g}"][0]]) for o in O]; w = np.array([[np.degrees(Rot.from_matrix(a[i].T @ c[i]).magnitude()) for i in range(3)] for a, c in zip(R, R[1:])]); at = lambda o, bn, p: o[bn][0] @ p + o[bn][1]
            S, E, W = (np.array([at(o, f"{k}{i}{g}", L.p[j]) for o in O]) for i, j in ((1, 0), (2, 1), (3, 2))); foot = np.array([at(o, f"{k}3{g}", L.p[3]) for o in O]); want = np.array([(P[sd].arm if k == "ar" else P[sd].leg)[0] for P in F]); miss = np.linalg.norm(foot - want, axis=1); u = W - S; m = E - (S + u * .5); m = np.cross(np.cross(u, m), u); m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9; flip = np.degrees(np.arccos(np.clip((m[1:] * m[:-1]).sum(1), -1, 1)))
            j = w.max(1).argmax() if len(w) else 0; bend = np.degrees(np.arccos(np.clip(((S - E) * (W - E)).sum(1) / np.linalg.norm(S - E, axis=1) / np.linalg.norm(W - E, axis=1), -1, 1)))
            out.append((k + g, w.max(0).round().astype(int).tolist(), int(j), round(float(flip.max())), int(flip.argmax()), round(float(miss.max()), 1), round(float(E[:, 1].min())), (round(float(bend.min())), round(float(bend.max())))))
    return out
if __name__ == "__main__":
    for b in sys.argv[1:] or ["R", "5"]:
        for n in A.M[b]:
            for r in look(b, n, A.frames(b, n), (1, -1)): 
                k, w, j, fl, fj, miss, ey, bend = r; bad = max(w[:2]) > 45 or w[2] > 60 or fl > 50 or miss > 6 or ey < 5
                print(f"{b} {n:9s} {k}  turn/tick {w} at {j:3d}  knee swings {fl:3d} at {fj:3d}  misses by {miss:5.1f}  knee {ey:3d} high  bend {bend} {'<<<' if bad else ''}")
