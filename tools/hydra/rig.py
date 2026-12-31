"""The hydra with bones: every face goes to one bone, every face becomes a rectangle, as the game wants it. python3 rig.py -> /tmp/hydra_rig.pkl (bones, faces) for moves.py
Joints of rigid pieces gape, so each piece reaches a sleeve under its neighbour (`sleeve`)."""
import sys, pickle, math
import numpy as np
from pathlib import Path
import body as BD, misborn as M, unborn as U, head as H, hydra as Y, twins as T, final as F
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt as edt
L_ = 1, -1
class Frame(T.Twins):
    """the line of the body without its flesh: enough to bend it"""
    def __init__(s):
        s.b = dict(M.B["D"], line=Y.straight(Y.LINE)); s.split = True; L = np.array(s.b["line"], float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; s.len = t[-1]; f = H.Pc(t, L); s.at = lambda a: f(np.clip(a, 0, s.len)); s.az = lambda z: float(np.interp(z, L[8:, 0], t[8:])); s.S = np.linspace(0, s.len, 400); s.SP = s.at(s.S); s.T = np.gradient(s.SP[:, :2], axis=0); s.T /= np.linalg.norm(s.T, axis=1, keepdims=True); s.tree = cKDTree(s.SP[:, :2]); s.c0, s.c1 = s.az(-50), s.az(52)
def borders(s):
    """where one bone ends and the next begins, along the body"""
    n = np.linspace(0, s.c0 - 6, 13); b = np.linspace(s.c0 - 6, s.c1 + 14, 9); t = np.linspace(s.c1 + 14, s.len, 10); return n, b, t
def spine(s):
    """name, parent, from, to, joint (all along the body)"""
    n, b, t = borders(s); out = [("bd1", None, b[2], b[4], b[4]), ("bd0", "bd1", b[0], b[2], b[2]), ("bd2", "bd1", b[4], b[6], b[4]), ("bd3", "bd2", b[6], b[8], b[6])]; out += [(f"nk{i}", f"nk{i+1}" if i < 11 else "bd0", n[i], n[i+1], n[i+1]) for i in range(11, -1, -1)]; out += [(f"tl{i}", f"tl{i-1}" if i else "bd3", t[3*i], t[3*i+3], t[3*i]) for i in range(3)]; return out
class Rigged(F.Final):
    def __init__(s): f = Frame(); n, b, t = borders(f); s.cuts = np.r_[n, b[1:], t[3::3]]; s.walls = np.r_[f.c0 - 10, b[1:7:1], f.c1 + 1][:8]; s.who = {}; s.now = None; s.count_ = 0; s.limbs = []; super().__init__()
    def limb(s, l, dead=False):
        if s.dry is None: s.limbs.append((l, dead)); s.now = [len(s.limbs) - 1, 0, 0]
        try: return super().limb(l, dead)
        finally: s.now = None
    def limb_(s, P, r, n, *a, **k):
        if s.now is not None and s.dry is None: s.now = [s.now[0], s.now[1] + 1, n]; s.count_ = 0
        return super().limb_(P, r, n, *a, **k)
    def quad(s, K, *a, **k):
        n = len(s.q); super().quad(K, *a, **k)
        if s.now is not None and s.dry is None:
            if len(s.q) > n: s.who[n] = (s.now[0], s.count_ // s.now[2] if s.now[1] == 1 else 99)          # which limb, which ring of it; 99: fingers
            s.count_ += 1
def reach(K, tex, e, end):
    """the face goes on by e units beyond its v end (1) or before its beginning (0), with its own paint mirrored"""
    K = K.copy(); l = (np.linalg.norm(K[3] - K[0]) + np.linalg.norm(K[2] - K[1])) / 2; f = min(e / max(l, 1e-6), .95); n = max(1, round(tex.shape[1] * f))
    if end: K[3], K[2] = K[3] + (K[3] - K[0]) * f, K[2] + (K[2] - K[1]) * f; tex = np.concatenate((tex, tex[:, ::-1][:, :n]), 1)
    else: K[0], K[1] = K[0] + (K[0] - K[3]) * f, K[1] + (K[1] - K[2]) * f; tex = np.concatenate((tex[:, ::-1][:, -n:], tex), 1)
    return K, tex
def rectangle(K, tex):
    """the smallest rectangle round a crooked face, what lies outside it is a hole -> corner, side, side, paint"""
    n = np.cross(K[2] - K[0], K[3] - K[1]); n /= np.linalg.norm(n) + 1e-12; c = K.mean(0); best = None
    for i in range(4):
        x = K[(i+1) % 4] - K[i]; x = x - n * (x @ n)
        if np.linalg.norm(x) < 1e-3: continue
        x /= np.linalg.norm(x); y = np.cross(n, x); p = np.stack(((K - c) @ x, (K - c) @ y), 1); lo, hi = p.min(0), p.max(0); A = np.prod(hi - lo + .3)
        if best is None or A < best[0] - 1e-6: best = A, x, y, p, lo, hi
    _, x, y, p, lo, hi = best; a, b = tex.shape[:2]; ru = a / max(np.linalg.norm(K[1] - K[0]), np.linalg.norm(K[2] - K[3]), .2); rv = b / max(np.linalg.norm(K[3] - K[0]), np.linalg.norm(K[2] - K[1]), .2); r = min(max(math.sqrt(ru * rv), 1.5), 4.2); w, h = np.maximum(np.ceil((hi - lo) * r).astype(int), 1) + 2; size = np.array((w, h)) / r; mid = (lo + hi) / 2; o = mid - size / 2
    g = 3; U_, V_ = np.meshgrid((np.arange(a * g) + .5) / (a * g), (np.arange(b * g) + .5) / (b * g), indexing="ij"); U_, V_ = U_.ravel()[:, None], V_.ravel()[:, None]; q = (p[0] * (1 - U_) + p[1] * U_) * (1 - V_) + (p[3] * (1 - U_) + p[2] * U_) * V_; ij = np.clip(((q - o) * r).astype(int), 0, (w - 1, h - 1)); c_ = np.repeat(np.repeat(tex, g, 0), g, 1).reshape(-1, 3); S, N, Hn = np.zeros((w, h, 3)), np.zeros((w, h)), np.zeros((w, h)); hole = c_[:, 0] < 0; k = ij[:, 0] * h + ij[:, 1]
    for z in range(3): S[..., z] = np.bincount(k[~hole], c_[~hole, z], w * h).reshape(w, h)
    N = np.bincount(k[~hole], minlength=w * h).reshape(w, h); Hn = np.bincount(k[hole], minlength=w * h).reshape(w, h); full = N > Hn; out = np.full((w, h, 3), np.nan); out[full] = S[full] / N[full][:, None]
    d, ix = edt(~full, return_indices=True); near = (~full) & (N + Hn == 0) & (d < 1.5); out[near] = out[ix[0][near], ix[1][near]]          # one dot over the edge, so that neighbours meet
    ok = ~np.isnan(out[..., 0])
    if ok.mean() < .35 and ok.sum() > 60:                                          # crumbs of paint at the rim of a mostly empty face
        from scipy.ndimage import label
        lb, m = label(ok, np.ones((3, 3))); cnt = np.bincount(lb.ravel()); cnt[0] = 0; out[(cnt[lb] < max(14, .03 * ok.sum())) | (lb == 0)] = np.nan; ok = ~np.isnan(out[..., 0])
    I, J = np.where(ok.any(1))[0], np.where(ok.any(0))[0]
    if not len(I): return None
    i0, i1, j0, j1 = I[0], I[-1] + 1, J[0], J[-1] + 1; o = o + np.array((i0, j0)) / r; size = np.array((i1 - i0, j1 - j0)) / r; out = out[i0:i1, j0:j1]
    return c + x * o[0] + y * o[1], x * size[0], y * size[1], out, n
def build():
    b = Rigged(); print("whole", len(b.q), flush=True); b.prune(); fr = Frame(); SPN = spine(fr); tag = {1: "R", -1: "L"}; Q = []; plain = [q for q in b.q if not q.part.startswith("head")]; nb = len(plain); heads_ = list(b.head)
    last = max(i for i, q in enumerate(heads_) if q.part == "head_up" and q.K[:, 2].max() < 9 and np.ptp(q.K[:, 0]) > .4 and i < len(heads_) - 14); tong = {i: 1 for i in range(last + 1, len(heads_)) if heads_[i].part == "head_jaw" and i < next(k for k in range(last + 1, len(heads_)) if heads_[k].part == "head_up")}          # between the ears and the cut
    print("tongue faces", len(tong)); c = lambda a: np.array((0, float(np.interp(a, b.S, b.SP[:, 1])), float(np.interp(a, b.S, b.SP[:, 0]))))
    for i, q in enumerate(plain + heads_):
        if i in b.hidden: continue
        K, tex, sd = q.K.astype(float).copy(), q.tex, q.side or 1; s = tag[sd]
        if i >= nb:
            j = i - nb; up = q.part == "head_up"; bone = ("hd" if up else "jw") + s
            if j in tong: bone = "tg?" + s
        elif q.part == "lace": bone = "lace"
        elif i in b.who:
            l, ring = b.who[i]
            if l < 4: seg = 3 if ring == 99 or ring >= 6 else 1 if ring < 3 else 2; bone = ("ar" if l < 2 else "lg") + str(seg) + s; r = b.limbs[l][0][2]; P = np.array(b.limbs[l][0][1], float) * (b.limbs[l][0][0], 1, 1); e = {(2, 1): (r[1], P[1], P[1] - P[0]), (3, 0): (r[1], P[1], P[1] - P[2]), (5, 1): (r[2], P[2], P[2] - P[1]), (6, 0): (r[2], P[2], P[2] - P[3])}
            else: seg = 1 if ring < 3 else 2; bone = f"wt{seg}"; e = {}
            for (rg, end), (rad, J, d) in e.items():
                if ring == rg:                                                    # a blunt end just past the joint: two of them make a knuckle
                    d = d / np.linalg.norm(d)
                    for v in ((2, 3) if end else (0, 1)): w = K[v] - J; al = w @ d; ra = w - d * al; ln = np.linalg.norm(ra); K[v] = J + d * rad * .42 + ra / (ln + 1e-9) * min(max(ln, rad * .8), rad * .98)
        elif q.part == "cord": bone = "cd?"
        else:
            a = np.array(b.loc[i], float) if i in b.loc else b.where(K)[0]; m = float(a.mean()); nm, par, a0, a1, jt = next((z for z in SPN if z[2] - 1e-6 <= m <= z[3] + 1e-6), SPN[-1] if m > 200 else SPN[-4]); bone = nm + s
            if q.part == "cut": up_ = K[[0, 3]] - K[[1, 2]]; up_ /= np.linalg.norm(up_, axis=1, keepdims=True) + 1e-9; K[[0, 3]] -= up_ * .8; K[[1, 2]] += up_ * .8          # stays inside the hide
            if q.part in ("body", "cut", "chest") and np.ptp(a) > 1:
                wide = float(b.at(jt)[2]); d = min(6.5, wide * .42)                                        # sleeve: under the parent, a little narrower there
                for end in (0, 1):
                    edge = a[[2, 3]].mean() if end else a[[0, 1]].mean()
                    if abs(edge - jt) < 5.5 and par:
                        K, tex = reach(K, tex, d, end); mv = (2, 3) if end else (0, 1)
                        for v in mv:
                            if q.part == "body": cc = c(jt); rel = K[v] - cc; ax = np.array((0, float(np.interp(jt, b.S, b.T[:, 1])), float(np.interp(jt, b.S, b.T[:, 0])))); al = rel @ ax; K[v] = cc + ax * al + (rel - ax * al) * .955
                            elif q.part == "cut": K[v, 0] += sd * .25
        Q.append([bone, K, tex, sd, q.part])
    # chains found by order: tongues and cord
    for s, sd in (("R", 1), ("L", -1)):
        t = [q for q in Q if q[0] == "tg?" + s]; z = np.array([q[1].mean(0) for q in t]); k = np.argsort(np.linalg.norm(z - b.frame(0)[0], axis=1))
        for n, j in enumerate(k): t[j][0] = f"tg{min(2, n * 3 // len(k))}{s}"
    t = [q for q in Q if q[0] == "cd?"]; [q.__setitem__(0, f"cd{min(2, n * 3 // len(t))}") for n, q in enumerate(t)]
    out = []
    for bone, K, tex, sd, part in Q:
        z = rectangle(K, tex)
        if z: out.append((bone, *z[:4], part))
    mids = {}
    for bone, K, *_ in Q: mids.setdefault(bone, []).append(K.mean(0))
    ends = {k: np.array(v) for k, v in mids.items()}
    pickle.dump(dict(faces=out, limbs=b.limbs, ends=ends), open("/tmp/hydra_rig.pkl", "wb")); import collections; print(len(out), "faces", sum(np.prod(f[4].shape[:2]) for f in out), "texels"); print(dict(collections.Counter(f[0] for f in out)))
if __name__ == "__main__": build()
