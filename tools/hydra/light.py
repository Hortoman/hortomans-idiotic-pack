"""The Grin for the game: a plain body that wears a photograph of the sculpt. python3 light.py -> pictures/grin_light.jpg, models/light.npz
Each plain face looks straight at the sculpt and takes over what it sees there (colour, holes). What stood out (strings, knots, pits, vessels) becomes paint; what makes the outline stays as shape."""
import sys, math
import numpy as np
from numba import njit, prange
from PIL import Image, ImageDraw
import head as H, grin as G
from grin import path, LEN, dentition, ring, UP, JAW, warp, FT, HERE, label
@njit(parallel=True, fastmath=True, cache=True)
def cast(O, D, far, A, E1, E2, UVa, UVb, UVc, off, na, nb, buf, lo, hi):
    n = O.shape[0]; out = np.full((n, 3), -1., np.float32)
    for r in prange(n):
        ox, oy, oz = O[r]; dx, dy, dz = D[r]; best = far; x0, x1 = min(ox, ox + dx*far), max(ox, ox + dx*far); y0, y1 = min(oy, oy + dy*far), max(oy, oy + dy*far); z0, z1 = min(oz, oz + dz*far), max(oz, oz + dz*far)
        for t in range(A.shape[0]):
            if hi[t, 0] < x0 or lo[t, 0] > x1 or hi[t, 1] < y0 or lo[t, 1] > y1 or hi[t, 2] < z0 or lo[t, 2] > z1: continue
            ax, ay, az = E1[t]; bx, by, bz = E2[t]; px, py, pz = dy*bz - dz*by, dz*bx - dx*bz, dx*by - dy*bx; det = ax*px + ay*py + az*pz
            if abs(det) < 1e-9: continue
            tx, ty, tz = ox - A[t, 0], oy - A[t, 1], oz - A[t, 2]; u = (tx*px + ty*py + tz*pz) / det
            if u < 0 or u > 1: continue
            qx, qy, qz = ty*az - tz*ay, tz*ax - tx*az, tx*ay - ty*ax; v = (dx*qx + dy*qy + dz*qz) / det
            if v < 0 or u + v > 1: continue
            s = (bx*qx + by*qy + bz*qz) / det
            if s < 0 or s >= best: continue
            w = 1 - u - v; U = w*UVa[t, 0] + u*UVb[t, 0] + v*UVc[t, 0]; V = w*UVa[t, 1] + u*UVb[t, 1] + v*UVc[t, 1]; i = min(na[t]-1, max(0, int(U*na[t]))); j = min(nb[t]-1, max(0, int(V*nb[t]))); k = off[t] + i*nb[t] + j
            if buf[k, 0] < -.5: continue
            best = s; out[r, 0] = buf[k, 0]; out[r, 1] = buf[k, 1]; out[r, 2] = buf[k, 2]
    return out
class Sculpt:
    def __init__(s, h):
        s.t = {}
        for q, tag in zip(h.q, h.tags): s.t.setdefault((tag, q.side), []).append(q)
    def look(s, O, D, far, tags, side, part=None):
        """side 0: both"""
        A, E1, E2, a_, b_, c_, off, na, nb, buf, n = [], [], [], [], [], [], [], [], [], [], 0; uv = np.array(((0, 0), (1, 0), (1, 1), (0, 1.)))
        for (tag, sd), qs in s.t.items():
            if tag not in tags or (side and sd not in (side, 0)): continue
            for q in qs:
                if part and q.part != part: continue
                for i, j, k in ((0, 1, 2), (0, 2, 3)): A.append(q.K[i]); E1.append(q.K[j] - q.K[i]); E2.append(q.K[k] - q.K[i]); a_.append(uv[i]); b_.append(uv[j]); c_.append(uv[k]); off.append(n); na.append(q.tex.shape[0]); nb.append(q.tex.shape[1])
                buf.append(q.tex.reshape(-1, 3)); n += len(buf[-1])
        if not A: return np.full((len(O), 3), -1., np.float32)
        A, E1, E2 = (np.array(t, float) for t in (A, E1, E2)); C = np.stack((A, A + E1, A + E2)); return cast(O, D, float(far), A, E1, E2, np.array(a_), np.array(b_), np.array(c_), np.array(off), np.array(na), np.array(nb), np.concatenate(buf).astype(np.float32), C.min(0) - 1e-3, C.max(0) + 1e-3)
class Light:
    def __init__(s, mode, sculpt, shut, res=4.2):
        s.k, s.q, s.S, s.res, s.mode, s.h = "G", [], Sculpt(sculpt), res, mode, sculpt; s.shut, s.shutS = shut, Sculpt(shut); s.group = {}
        now = lambda n: s.group.__setitem__(n, -len(s.q)) or n; done = lambda n: s.group.__setitem__(n, s.group[n] + len(s.q))
        g = now("skull"); s.tube(UP, "up", [-64, -60, -50, -36, -23.5, -13, -3, 1], 8, ("tube", "cord")); s.tube(JAW, "jaw", [-63, -58, -42, -26, -14, -6, -4], 6, ("tube",)); s.tube(H.NECK, "neck", [-6, 16, 40], 8, ("tube",)); done(g)
        g = now("teeth"); [s.teeth(low, sd) for low in (0, 1) for sd in (1, -1)]; done(g)
        g = now("skin, muscle, strings"); [s.coarse(tag, sd) for sd in (1, -1) for tag in ("cheek", "skin")]; done(g)
        g = now("eyes, ears, staples"); [s.eye(sd) for sd in (1, -1)]; [s.grids("ear", sd, 4, 4, 2, 2) for sd in (1, -1)]; s.comb(); done(g)
        g = now("tongue"); s.tongue(); done(g)
        if mode in ("split", "four"): g = now("cut and spikes"); s.cut(); done(g)
        if mode == "four": g = now("throat"); s.throat(); done(g)
    def face(s, K, part, side, tags, out=3.0, far=7.0, back=False, flat=None, res=None, who=None, fill=True, n=None, NK=None, S=None):
        """K in material space a0 b0 b1 a1; looks from outside inwards. fill: a miss takes the nearest colour, else it is a hole"""
        W = warp(np.array(K, float), "G"); w = max(np.linalg.norm(W[1] - W[0]), np.linalg.norm(W[2] - W[3])); l = max(np.linalg.norm(W[3] - W[0]), np.linalg.norm(W[2] - W[1])); res = res or s.res
        if w * l < 1e-3: return
        a, b = max(1, round(w * res)), max(1, round(l * res)); acc = np.zeros((a * b, 3)); cnt = np.zeros(a * b)
        if n is None: n = np.cross(W[2] - W[0], W[3] - W[1])
        n = n / (np.linalg.norm(n) + 1e-9); n = -n if back else n; NK = np.tile(n, (4, 1)) if NK is None else np.array(NK, float)
        for du, dv in ((.25, .25), (.75, .25), (.25, .75), (.75, .75)):
            u, v = np.meshgrid((np.arange(a) + du) / a, (np.arange(b) + dv) / b, indexing="ij"); U, V_ = u.reshape(-1, 1), v.reshape(-1, 1); P = (W[0] * (1 - U) + W[1] * U) * (1 - V_) + (W[3] * (1 - U) + W[2] * U) * V_; d_ = (NK[0] * (1 - U) + NK[1] * U) * (1 - V_) + (NK[3] * (1 - U) + NK[2] * U) * V_; d_ = d_ / (np.linalg.norm(d_, axis=1, keepdims=True) + 1e-9); c = (S or s.S).look(P + d_ * out, -d_, far, tags, who if who is not None else side, part); ok = c[:, 0] > -.5; acc[ok] += c[ok]; cnt += ok
        t = np.where((cnt >= (1 if fill else 2))[:, None], acc / np.maximum(cnt, 1)[:, None], -1).reshape(a, b, 3)
        if fill and (t[..., 0] < 0).any() and (t[..., 0] >= 0).any(): from scipy.ndimage import distance_transform_edt as edt; i = edt(t[..., 0] < 0, return_distances=False, return_indices=True); t = t[i[0], i[1]]
        if (t[..., 0] < 0).all(): return
        q = H.Q_(); q.K, q.part, q.side, q.n, q.tex = W, part, side, n, t.astype(np.float32); s.q.append(q)
    def tube(s, G_, part, zs, n, tags):
        th = np.arange(n + 1) / n * 2 * np.pi; R = np.array([ring(G_, z, th) for z in zs]); R = np.stack([(r - r.mean(0)) * (1.03, 1.03, 1) + r.mean(0) for r in R])
        Wr = warp(R, 'G'); Nr = np.cross(np.gradient(Wr, axis=1), np.gradient(Wr, axis=0)); Nr[:, 0] = Nr[:, -1] = Nr[:, 0] + Nr[:, -1]; Nr /= np.linalg.norm(Nr, axis=-1, keepdims=True) + 1e-9; Nr *= np.sign((Nr * (Wr - Wr.mean(1, keepdims=True))).sum(-1, keepdims=True) + 1e-9)
        for i in range(len(zs) - 1):
            for j in range(n):
                K = np.array((R[i, j], R[i, j+1], R[i+1, j+1], R[i+1, j])); W = warp(K, "G"); m = np.cross(W[2] - W[0], W[3] - W[1]); o = W.mean(0) - warp(np.array([R[i].mean(0), R[i+1].mean(0)]), "G").mean(0); s.face(K, part, 1 if th[j] < np.pi - .01 else -1, tags, 4.2, 10, n=m if m @ o > 0 else -m, who=0, NK=(Nr[i, j], Nr[i, j+1], Nr[i+1, j+1], Nr[i+1, j]))
        for sd in (1, -1):                                                 # the blunt end behind the teeth
            r = R[0]; h_ = n // 2; I = [j if sd > 0 else n - j for j in range(h_ + 1)]
            for j in range(0, h_, 2): K = [r[I[j]] * 1, r[I[j+1]], r[I[min(j+2, h_)]], (r[I[j]] + r[I[min(j+2, h_)]]) / 2]; s.face(K, part, sd, tags, 2, 8, n=np.array((0, 0, -1.)))
    def teeth(s, low, sd):
        """rows of teeth as cut-out strips: the front eight broad ones by twos on three bends, the back ones by threes; the crooked second row is seen through the gaps and painted with them"""
        M = np.array((sd, 1, 1.)); part = "jaw" if low else "up"; S = [.0, 4.6, 9.4, 14.6, 21, 29, 38, LEN - 4.4]; m = 3; e = lambda p: p + (p[-1] - p[-2]) / (np.linalg.norm(p[-1] - p[-2]) + 1e-9) * np.array([0, 0, 0, 1.5])[:, None]
        R = np.array([e(path(a, low, m * 4 + 1)[::4]) for a in S]); R[0, :, 0] = 0; T = np.gradient(warp(R * M, "G"), axis=0); V_ = np.gradient(warp(R * M, "G"), axis=1); N = np.cross(T, V_); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; cen = warp(np.array((0, 2., -44.)), "G"); N *= np.sign((N * (warp(R * M, "G") - cen)).sum(-1, keepdims=True)); N[0, :, 0] *= .15; N /= np.linalg.norm(N, axis=-1, keepdims=True)
        out = np.array([.1, .55, .55, .35]); R2 = R + np.stack([(N[i] * M) * out[:, None] * (.15 if i == len(S) - 1 else 1) for i in range(len(S))]); R2[0, :, 0] = 0; R2[5, 1] = (R2[5, 0] + R2[5, 2]) / 2          # three rows meet two here: the odd corner has to lie on the longer edge, or a slit opens
        for i in range(len(S) - 1):
            rows = [(0, 1), (1, 2), (2, 3)] if i < 4 else [(0, 2), (2, 3)] if i > 4 else [(0, 1), (1, 2), (2, 3)]
            for a, b in rows: s.face(np.array((R2[i, a], R2[i+1, a], R2[i+1, b], R2[i, b])) * M, part, sd, ("tooth",), 3.4, 6.4, n=N[i, a] + N[i+1, b], NK=(N[i, a], N[i+1, a], N[i+1, b], N[i, b]), fill=False, res=s.res * 1.1)
        s.face([K for K, q, t in zip(s.h.mat, s.h.q, s.h.tags) if t == 'back' and q.side == sd and q.part == part][0], part, sd, ('back',), 1, 2, n=np.array((float(sd), 0, 0)), res=2)
        gm = G.gum([0, 5, 10, 15, 22, 34, LEN - 1.5], low); [s.face(np.array((gm[i, 0], gm[i+1, 0], gm[i+1, 2], gm[i, 2])) * M, part, sd, ("liner",), 3, 6, res=1.6) for i in range(len(gm) - 1)]
    def grids(s, tag, sd, n, m, a, b, start=0, tags=None, out=1.2, far=3.4):
        """a net of n x m faces of the sculpt redrawn with a x b"""
        mats = [(K, q) for K, q, t in zip(s.h.mat, s.h.q, s.h.tags) if t == tag and q.side == sd][start:start + n * m]; at = lambda i, j: mats[min(i, n-1) * m + min(j, m-1)][0][{(0, 0): 0, (1, 0): 1, (1, 1): 2, (0, 1): 3}[(int(i == n), int(j == m))]] if tag != "ear" else mats[min(i, n-1) * m + min(j, m-1)][0][{(0, 0): 0, (0, 1): 1, (1, 1): 2, (1, 0): 3}[(int(i == n), int(j == m))]]; I, J = [round(x) for x in np.linspace(0, n, a + 1)], [round(x) for x in np.linspace(0, m, b + 1)]
        for i in range(a):
            for j in range(b): K = np.array((at(I[i], J[j]), at(I[i+1], J[j]), at(I[i+1], J[j+1]), at(I[i], J[j+1]))); W = warp(K, "G"); n_ = np.cross(W[2] - W[0], W[3] - W[1]); n_ = n_ if n_[0] * sd > 0 else -n_; s.face(K, mats[0][1].part, sd, tags or (tag,), out, far, n=n_, fill=False)
    def coarse(s, tag, sd):
        if tag == "cheek": s.grids(tag, sd, 5, 4, 1, 2, 0); s.grids(tag, sd, 5, 4, 1, 2, 20); return
        s.grids(tag, sd, 6, 5, 4, 3, 0, ("skin",), 2.4, 4.8); s.grids(tag, sd, 4, 4, 2, 2, 30 + 10, ("skin",), 2.2, 4.4)
        for sd_, part, a_, b_ in s.h.walls:
            if sd_ == sd: I = [round(x) for x in np.linspace(0, len(a_) - 1, 5 if part == "up" else 3)]; M = np.array((sd, 1, 1.)); [s.face(np.array((a_[i], a_[j], b_[j], b_[i])) * M, part, sd, ("skin",), 1.2, 2.6, n=np.array((sd * .25, 0, -1.)), res=2) for i, j in zip(I[:-1], I[1:])]
        for sd_, part, a_, b_ in s.h.skirts:
            if sd_ == sd: I = [0, 2, len(a_) - 1]; M = np.array((sd, 1, 1.)); [s.face(np.array((a_[i], a_[j], b_[j], b_[i])) * M, part, sd, ("skin",), 1.2, 2.6, n=np.array((sd * .2, 1., 0)), res=2) for i, j in zip(I[:-1], I[1:])]
        for sd_, part, q in s.h.free:                                                     # the strings that hold it, from the tie to the head
            if sd_ == sd:
                M = np.array((sd, 1, 1.)); a, b = q[0], q[-1]; u = b - a; o = np.cross(u, (1., 0, 0)); o /= np.linalg.norm(o) + 1e-9; o = o * 1.15; a = a - u / (np.linalg.norm(u) + 1e-9) * .9; s.face(np.array((a - o, b - o, b + o, a + o)) * M, part, sd, ("freecord", "knot"), 2.4, 5, n=np.cross(u, o) * M if (np.cross(u, o))[0] > 0 else -np.cross(u, o) * M, fill=False)
        for sd_, part, E, o, f in s.h.lips:
            if sd_ == sd:
                I = [round(x) for x in np.linspace(0, len(E) - 1, 5 if part == "up" else 3)]; M = np.array((sd, 1, 1.))
                for a, b in zip(I[:-1], I[1:]): A = lambda i: E[i] - f[i] * .25 + o[i] * .1; tp = lambda i: 1. if 0 < i < len(E) - 1 or (i == 0 and part == 'up') else .08; B = lambda i: E[i] + (f[i] * .95 - o[i] * .55) * tp(i); s.face(np.array((A(a), A(b), B(b), B(a))) * M, part, sd, ("skin",), 1.5, 3.5, n=((o[a] + o[b]) / 2 + (0, 0, -.35)) * M, fill=False)
    def eye(s, sd):
        r, bulge = s.h.v["eye"]; cx = float(H.sx(*H.EYE)) - r + 1.1 + bulge; C = np.array((sd * cx, H.EYE[1], H.EYE[0])); ax = np.array((sd * .93, .06, -.36)); ax /= np.linalg.norm(ax); e1 = np.cross((0, 1, 0), ax); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); P = lambda a, b: C + r * 1.02 * (ax * math.cos(a) + (e1 * math.cos(b) + e2 * math.sin(b)) * math.sin(a)); A = [.58, 1.5]; n = 8
        for j in range(n): b, c = j / n * 2 * np.pi, (j + 1) / n * 2 * np.pi; K = np.array((P(A[0], b), P(A[0], c), P(A[1], c), P(A[1], b))); W = warp(K, "G"); m = np.cross(W[2] - W[0], W[3] - W[1]); o = W.mean(0) - warp(C, "G"); s.face(K, "up", sd, ("eye",), 1, 3, n=m if m @ o > 0 else -m, res=4)
        for a in (0, 4, 8): s.face(np.array([P(A[0], q / n * 2 * np.pi) for q in ((0, 1, 2, 3) if a == 0 else (4, 5, 6, 7) if a == 4 else (3, 4, 7, 8))]), "up", sd, ("eye",), 2, 4, n=ax, res=4)
    def comb(s):
        """the staples: a low roof of cut-out paper over the seam, one slope for each half; when the head splits each half keeps its slope"""
        for G_, Z, part in ((UP, [-47, -29, -14, -1.2], "up"), (H.NECK, [2, 21, 40], "neck")):
            for a, b in zip(Z[:-1], Z[1:]):
                for sd in (1, -1):
                    y = lambda z, x: float(ring(G_, z, np.array([np.arcsin(min(.99, (x / float(G_["W"](z))) ** (1 / G_["p"])))]))[0, 1]); K = np.array(((0, float(G_["T"](a)) + 1.15, a), (0, float(G_["T"](b)) + 1.15, b), (sd * 2.7, y(b, 2.7) - .05, b), (sd * 2.7, y(a, 2.7) - .05, a))); s.face(K, part, sd, ("steel",), 2.2, 4.0, n=np.array((sd * .25, 1., 0)), fill=False, who=0, S=s.shutS, res=s.res * 1.15)
    def tongue(s):
        for sd in (1, -1):
            m = [K for K, q, t in zip(s.h.mat, s.h.q, s.h.tags) if t == "tongue" and q.side == sd]; n = len(m) // 5; st = [round(x) for x in np.linspace(0, n, {"shut": 2, "open": 9, "four": 9, "split": 6}[s.mode])]
            pt = lambda i, j: m[min(i, n - 1) * 5 + min(j, 3)][{(0, 0): 0, (0, 1): 1, (1, 1): 2, (1, 0): 3}[(int(i == n), int(j == 4))]]
            for a, b in zip(st[:-1], st[1:]):
                for c, d in ((0, 2), (2, 4), (4, 0)):
                    K = np.array((pt(a, c), pt(a, d), pt(b, d), pt(b, c))); W = warp(K, "G"); w = np.cross(W[2] - W[0], W[3] - W[1]); cen = warp(np.array([(pt(a, 0) + pt(a, 4)) / 2 * .5 + pt(a, 2) * .5, (pt(b, 0) + pt(b, 4)) / 2 * .5 + pt(b, 2) * .5]), "G").mean(0); s.face(K, "jaw", sd, ("tongue",), 2.5, 6, n=w if w @ (W.mean(0) - cen) > 0 else -w, res=3.4)
    def throat(s):
        n = 8; R = ring(H.NECK, -3.2, np.arange(n + 1) / n * 2 * np.pi); c = np.array((0, .4, 2.4)); [s.face(np.array((R[j], R[j+1], c + (R[j+1] - c) * .3, c + (R[j] - c) * .3)), "neck", 0, ("gullet",), 3, 8, n=np.array((0, 0, -1.))) for j in range(n)]; q = [c + (R[j] - c) * .3 for j in range(n)]; [s.face(np.array((q[a], q[a+1], q[b], q[b+1 if b < 7 else 0])), "neck", 0, ("gullet",), 3, 8, n=np.array((0, 0, -1.))) for a, b in ((0, 2), (4, 6))]; s.face(np.array((q[0], q[3], q[4], q[7])), "neck", 0, ("gullet",), 3, 8, n=np.array((0, 0, -1.)))
    def cut(s):
        for sd in (1, -1):
            for part, Z, y0, y1 in (("up", [-76, -60, -42, -20, 6, 40], -13, 27), ("jaw", [-76, -52, -28, -4], -16, 6)):
                for a, b in zip(Z[:-1], Z[1:]):
                    if s.mode == "four" and a >= 6: continue
                    b = min(b, 1) if s.mode == "four" else b; s.face(np.array(((sd * .05, y0, a), (sd * .05, y1, a), (sd * .05, y1, b), (sd * .05, y0, b))), part, sd, ("cut_" + part,), 1.6, 3.2, n=np.array((-float(sd), 0, 0)), fill=False, res=5.2)
        for sd in (1, -1):
            m = [K for K, q, t in zip(s.h.mat, s.h.q, s.h.tags) if t == "spike" and q.side == sd]
            for k in range(0, len(m), 18):
                r0, r1 = m[k:k + 6], m[k + 12:k + 18]; B = [r0[j][0] for j in range(6)]; T = [r1[j][3] for j in range(6)]; mid = [m[k + 6 + j][3] for j in range(6)]
                for A_, C_ in ((B, T),):
                    for j in (0, 2, 4): i2 = (j + 2) % 6; K = np.array((A_[j], A_[i2], C_[i2], C_[j])); W = warp(K, "G"); w = np.cross(W[2] - W[0], W[3] - W[1]); cen = warp(np.array([np.mean(A_, 0), np.mean(C_, 0)]), "G").mean(0); s.face(K, "neck", sd, ("spike",), 2, 5, n=w if w @ (W.mean(0) - cen) > 0 else -w, res=4)
def visible(L_, poses):
    """how many points of each face are ever seen, from all sides and in all poses"""
    from numba.typed import List
    best = np.zeros(len(L_.q)); N = 520
    for mv, jaw, turn in poses:
        for pitch in (-40, -8, 25, 60):
            for yaw in range(0, 360, 30):
                im = np.zeros((N, N, 3), np.float32); zb = np.zeros((N, N)); cam = H.rot(yaw, pitch); piv = warp(np.array((0, 1., -8)), "G"); f = 4.6 * 330
                for k, q in enumerate(L_.q):
                    K = q.K
                    if jaw and q.part == "jaw": K = (K - piv) @ H.rot(0, -jaw).T + piv
                    if turn and q.side: K = (K - (0, 0, 44)) @ H.rot(-q.side * turn, 0).T + (0, 0, 44) + (q.side * 3, 0, 0)
                    if mv: K = mv(q, K)
                    C = (K - (0, 2, -22)) @ cam.T; Z = 330 - C[:, 2]; X, Y = N / 2 + C[:, 0] / Z * f, N / 2 - C[:, 1] / Z * f; t = np.full_like(q.tex, k + 1.0); t[q.tex[..., 0] < -.5] = -1
                    for I in ((0, 1, 2), (0, 2, 3)): i = np.array(I); H._tri(im, zb, X[i], Y[i], 1 / Z[i], np.array((0, 1, 1, 0.))[i], np.array((0, 0, 1, 1.))[i], t, 1.0)
                best = np.maximum(best, np.bincount(np.round(im[..., 0]).astype(int).ravel(), minlength=len(L_.q) + 1)[1:])
    return best
def tight(q):
    """cut the empty border off a face with holes: less to store, less to draw"""
    a = q.tex[..., 0] >= 0
    if a.all(): return q
    I, J = np.where(a.any(1))[0], np.where(a.any(0))[0]; n, m = a.shape
    if (I[-1] - I[0] + 1) * (J[-1] - J[0] + 1) > .8 * n * m: return q                       # a small gain is not worth an edge that no longer meets its neighbour's
    u0, u1, v0, v1 = I[0] / n, (I[-1] + 1) / n, J[0] / m, (J[-1] + 1) / m; P = lambda u, v: (q.K[0] * (1 - u) + q.K[1] * u) * (1 - v) + (q.K[3] * (1 - u) + q.K[2] * u) * v; q.K, q.tex = np.array((P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1))), q.tex[I[0]:I[-1] + 1, J[0]:J[-1] + 1]; return q
def scan(qs, yaw, pitch, mv=None, turn=0, jaw=0, N=460):
    im = np.zeros((N, N, 3), np.float32); zb = np.zeros((N, N)); cam = H.rot(yaw, pitch); piv = warp(np.array((0, 1., -8)), "G"); f = 4.2 * 330
    for q in qs:
        K = q.K
        if jaw and q.part == "jaw": K = (K - piv) @ H.rot(0, -jaw).T + piv
        if turn and q.side: K = (K - (0, 0, 44)) @ H.rot(-q.side * turn, 0).T + (0, 0, 44) + (q.side * 3, 0, 0)
        if mv: K = mv(q, K)
        C = (K - (0, 2, -22)) @ cam.T; Z = 330 - C[:, 2]; X, Y = N / 2 + C[:, 0] / Z * f, N / 2 - C[:, 1] / Z * f
        for I in ((0, 1, 2), (0, 2, 3)): i = np.array(I); H._tri(im, zb, X[i], Y[i], 1 / Z[i], np.array((0, 1, 1, 0.))[i], np.array((0, 0, 1, 1.))[i], q.tex, 1.0)
    return im, np.where(zb > 0, 330 - 1 / np.maximum(zb, 1e-9), np.nan)
def faults(big, small, **pose):
    """where the light head leaves the sculpt: hangs in the air, sticks out over 1.5 units, or lets one look through. Shares of the picture of the head"""
    from scipy.ndimage import binary_erosion as er, binary_dilation as di
    air = out = hole = n = 0; worst = (0, None)
    for pitch in (-30, 5, 40):
        for yaw in range(45, 360, 45): a, b = scan(big, yaw, pitch, **pose)[1], scan(small, yaw, pitch, **pose)[1]; A, B = ~np.isnan(a), ~np.isnan(b); x = (B & ~di(A, iterations=3)).sum(); y = (A & B & er(A, iterations=2) & (b - a > 1.5)).sum(); h = (er(A, iterations=4) & ~B).sum() + (er(A, iterations=4) & B & (a - b > 6)).sum(); air += x; out += y; hole += h; n += A.sum(); w = (x + y + h) / A.sum(); worst = max(worst, (w, (yaw, pitch)), key=lambda t: t[0])
    return dict(air=f"{100*air/n:.2f} %", out=f"{100*out/n:.2f} %", through=f"{100*hole/n:.2f} %", worst=f"{100*worst[0]:.1f} % at {worst[1]}")
def main():
    H_, L_ = {}, {}; key = lambda q: (q.part, q.side) + tuple(np.round(q.K, 1).ravel()); seen = {}
    for mode, poses in (("shut", ((None, 0, 0), (None, 20, 0))), ("four", ((G.four(), 0, 0), (G.four(8, 3, 6), 0, 0))), ("split", ((None, 0, 14), (None, 22, 14), (None, 10, 30)))):
        H_[mode] = G.Grin(mode).bake(); L_[mode] = l = Light(mode, H_[mode], H_['shut']); l.tag = np.array([next(n for n, c in zip(l.group, np.cumsum(list(l.group.values()))) if i < c) for i in range(len(l.q))]); b = visible(l, poses)
        for q, x in zip(l.q, b): seen[key(q)] = max(seen.get(key(q), 0), x)
    whole = {}; stats = {}
    for mode, l in L_.items():
        keep = [seen[key(q)] >= 14 for q in l.q]; l.keys = [key(q) for q, k in zip(l.q, keep) if k]; tags = l.tag[np.array(keep)]; n0 = len(l.q); l.q = [tight(q) for q, k in zip(l.q, keep) if k]; tx = [q.tex.shape[0] * q.tex.shape[1] for q in l.q]; stats[mode] = (len(H_[mode].q), len(l.q), sum(tx)); print(mode, stats[mode][0], "->", n0, "->", len(l.q), "faces", sum(tx), "texels", {t: int((tags == t).sum()) for t in l.group})
        for k, t, x in zip(l.keys, tags, tx):
            if t != "tongue" or mode == "four": whole[k] = x
    for m, p in (("shut", {}), ("four", dict(mv=G.four())), ("split", dict(turn=14))): print("faults", m, faults(H_[m].q, L_[m].q, **p))
    print("one model with everything:", len(whole), "faces", sum(whole.values()), "texels"); h, l, lo, ls = H_["shut"], L_["shut"], L_["four"], L_["split"]
    W = 1200; im = Image.new("RGB", (W, 90 + 480 * 2 + 560 + 520), (14, 17, 17)); d = ImageDraw.Draw(im); d.text((24, 10), "The light head, mended", font=FT(40), fill=(236, 226, 214)); d.text((26, 58), f"all phases together in one model: {len(whole)} faces", font=FT(20), fill=(170, 164, 154)); y = 90
    for a, t in ((h, f"sculpt: {stats['shut'][0]} faces"), (l, f"light: {stats['shut'][1]} faces")): im.paste(H.shot(a, W, 476, 90, 5, 9.4, (0, 7, -24)), (0, y)); label(d, (0, y), t); y += 480
    im.paste(H.shot(l, 398, 556, 180, 2, 10.4, (3, 6, -30)), (0, y)); im.paste(H.shot(lo, 398, 556, 180, 2, 3.7, (1, 0, -30), mv=G.four()), (401, y)); im.paste(H.shot(ls, 398, 556, 180, 14, 3.9, (3, -8, -20), 3, 15, 12, pv=44), (802, y)); [label(d, (x, y), t, 20) for x, t in ((0, "light, front"), (401, f"four-way: {stats['four'][1]} faces"), (802, f"split: {stats['split'][1]} faces"))]; y += 560
    im.paste(H.shot(ls, W, 520, 90, 2, 8.6, (0, 2, -22), jaw=10, only=1), (0, y)); label(d, (0, y), "light, inside"); im.save(HERE / "pictures/grin_light.jpg", quality=93)
if __name__ == "__main__": main()
