"""Does the fight flow? Reads the written story and looks for jumps, sliding feet and joints under the floor. python3 flow.py"""
import json, numpy as np, moves as V, story as Z
q = json.load(open(V.HERE / "game" / "sequence.json")); N = [n for n in V.SK.names() if n not in ("root", "halfR", "halfL", "lace") and n[:2] != "cd"]; cache = {}; X = []
def st(c, t):
    k = (c, round(t * 40)); 
    if k not in cache: B = V.Pose(V.CLIPS[c][0](t)).bones(); cache[k] = np.array([B[n][0] @ (V.SK[n]["head"] if n[2:3] != "3" or n[:2] not in ("ar", "lg") else V.LIMB[1 if n[-1] == "R" else -1, n[:2]].p[3]) + B[n][1] for n in N])
    return cache[k]
side = np.array([n[-1] != "L" and n[:2] != "wt" for n in N])
starts = [(z[1], z[0], q["segments"][i - 1][0] if i else None) for i, z in enumerate(q["segments"])]
for k, (c, t, r, l) in enumerate(zip(q["clip"], q["time"], q["right"], q["left"])):
    P = st(q["clips"][c], t).copy(); z = [w for w in starts if w[0] <= k / 20 + 1e-6][-1]; u = (k / 20 - z[0]) / q["fade"].get(z[1], .25)
    if z[2] and u < 1: f_, T_, lp = V.CLIPS[z[2]]; P = P * u + st(z[2], (k / 20 - z[0]) % T_ if lp else T_) * (1 - u)
    for m, w in ((side, r), (~side, l)): h = Z.turn((P[m, 0], P[m, 2]), w[2]); P[m, 0], P[m, 2] = h[0] + w[0], h[1] + w[1]; P[m, 1] += w[3]
    X.append(P)
X = np.array(X); v = np.diff(X, axis=0); a = np.linalg.norm(np.diff(v, axis=0), axis=-1); seg = np.array(q["clip"]); feet = [i for i, n in enumerate(N) if n[:3] in ("ar3", "lg3")]
for s, t0, d in q["segments"]:
    i0, i1 = round(t0 * 20), min(round((t0 + d) * 20), len(a) - 1); b = a[max(i0 - 2, 0):i0 + 2]; e = np.unravel_index(b.argmax(), b.shape) if len(b) else (0, 0); A = a[i0 + 2:i1 - 2]; m = np.unravel_index(A.argmax(), A.shape); down = X[i0:i1, feet, 1] < 5.3; sl = np.linalg.norm(v[i0:i1][:, feet][..., [0, 2]], axis=-1); sl = np.where(down, sl, 0); low = np.unravel_index(X[i0:i1, :, 1].argmin(), X[i0:i1, :, 1].shape)[1] if i1 > i0 else 0
    print(f"{s:10s} start jump {b.max() if len(b) else 0:5.1f} {N[e[1]]:5s} | worst jerk {A.max():5.1f} {N[m[1]]:5s} at {m[0] / 20 + .1:4.1f} | feet slide {sl.sum(1).mean() / max(down.sum(1).mean(), .1):4.2f} a tick | lowest {X[i0:i1, :, 1].min():5.1f} {N[low]}")
