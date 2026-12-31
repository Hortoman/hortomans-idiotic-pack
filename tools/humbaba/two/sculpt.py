"""A whole creature sculpted in clay and photographed onto few faces. After ../../ik/clay.py (heads), made for bodies:
every form is a chain of round or flat bars with a bone and a material; a form knows its own direction, so fibres, wrinkles and rings run along it by themselves.
    C = Sculpt(); C.bar(bone, mat, points, widths, depths, front, k)     k: how far it melts into others of its material
    C.cut(bones, mats, points, radii, k)                                  taken out
    C.skin(bone, faces, step)  C.wrap(bone, points, sides, ...)           few faces over it: thinned, or as rings along a limb
    C.photo(B, look)                                                      each texel looks inwards, finds the sculpt, asks for colour, height, wetness"""
import sys, math, os
os.environ.setdefault("NUMBA_NUM_THREADS", "1")                                      # the work is shared out by processes
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; TOOLS = HERE.parents[1]
[sys.path.insert(0, str(p)) for p in (TOOLS / "hydra", TOOLS / "ik", TOOLS / "humbaba" / "phase1", TOOLS / "humbaba" / "living")]
from clay import thin, pair, nrm_, join, axes
from brush import lit, paint_, mat as mat_
from numba import njit
from types import SimpleNamespace as NS
from mesh import Body
def curve(pts, n):
    """through the points, n places evenly along; the other columns (widths) go with them"""
    from scipy.interpolate import PchipInterpolator as Pc
    P = np.array(pts, float)
    if len(P) < 3: t = np.linspace(0, 1, n)[:, None]; return P[0] * (1 - t) + P[-1] * t
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1))]; from scipy.interpolate import CubicSpline as Cs
    a = a + np.arange(len(a)) * 1e-6; X = Cs(a, P[:, :3], bc_type="natural"); W = Pc(a, P[:, 3:]) if P.shape[1] > 3 else None; q = np.linspace(0, a[-1], n * 8); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X(q), axis=0), axis=1))]; t = np.interp(np.linspace(0, L[-1], n), L, q)
    return np.concatenate((X(t), W(t)), 1) if W is not None else X(t)
@njit(fastmath=True, cache=True)
def _field(P, a, u, w, v, G, ci, mt, kk, nch, cm, ck):
    """bars sorted by form; forms of one material melt, cuts are taken out, the nearest material wins"""
    n, S, M = len(P), len(a), cm.shape[1]; D, MM, J = np.empty(n), np.zeros(n, np.int64), np.zeros(n, np.int64); X, Y, Z = np.empty(M), np.empty(M), np.zeros(M, np.int64); C = np.empty(len(ck))
    for p in range(n):
        X[:] = 1e9; Y[:] = 1e9; C[:] = 1e9; i = 0
        while i < S:
            c = ci[i]; best = 1e9; bj = i
            while i < S and ci[i] == c:
                q0, q1, q2 = P[p, 0] - a[i, 0], P[p, 1] - a[i, 1], P[p, 2] - a[i, 2]; t = q0 * u[i, 0] + q1 * u[i, 1] + q2 * u[i, 2]; L = G[i, 0]; tt = min(max(t, 0.), L); z = t - tt; f = tt / L; W = G[i, 1] + (G[i, 2] - G[i, 1]) * f; H = G[i, 3] + (G[i, 4] - G[i, 3]) * f
                x = q0 * w[i, 0] + q1 * w[i, 1] + q2 * w[i, 2]; y = q0 * v[i, 0] + q1 * v[i, 1] + q2 * v[i, 2]; m = min(W, H); nn = math.sqrt((x / W) ** 2 + (y / H) ** 2 + (z / m) ** 2)
                if nn < .05: d = -m
                else: d = (nn - 1) * nn / (math.sqrt((x / W ** 2) ** 2 + (y / H ** 2) ** 2 + (z / m ** 2) ** 2) + 1e-6)
                if d < best: best = d; bj = i
                i += 1
            if c >= nch: C[c - nch] = best; continue
            m_ = mt[bj]; k = kk[bj]
            if k > .01 and X[m_] < 1e8: h = min(1., max(0., .5 + .5 * (best - X[m_]) / k)); X[m_] = best + (X[m_] - best) * h - k * h * (1 - h)
            else: X[m_] = min(X[m_], best)
            if best < Y[m_]: Y[m_] = best; Z[m_] = bj
        for c in range(len(ck)):
            if C[c] < 1e8:
                for m_ in range(M):
                    if cm[c, m_] and X[m_] < 1e8: g, b = -X[m_], C[c]; k = max(ck[c], 1e-3); h = min(1., max(0., .5 + .5 * (b - g) / k)); X[m_] = -(b + (g - b) * h - k * h * (1 - h))
        m_ = 0
        for z_ in range(1, M):
            if X[z_] < X[m_]: m_ = z_
        D[p] = min(X[m_], 9.); MM[p] = m_; J[p] = Z[m_]
    return D, MM, J
class Sculpt:
    def __init__(s): s.ch, s.cu, s.mesh, s.clan, s.A = [], [], [], {}, None
    def bar(s, bone, mat, pts, W, D=None, F=(0, 0, -1), k=.5, n=0, s0=0.):
        P = np.array([tuple(p) for p in pts], float); W = np.full(len(P), W, float) if np.isscalar(W) else np.array(W, float); D = W.copy() if D is None else np.full(len(P), D, float) if np.isscalar(D) else np.array(D, float); Q = np.c_[P, W, D]
        if n: Q = curve(Q, n); Q[:, 3:] = np.maximum(Q[:, 3:], .03)
        s.ch.append(dict(bone=bone, mat=mat, Q=Q, F=np.array(F, float), k=k, s0=s0)); s.A = None; return Q[:, :3]
    def cut(s, bones, mats, pts, R, k=.3, n=0, D=None, F=(0, 0, -1)): t = Sculpt(); t.bar("x", "x", pts, R, D, F, k, n); s.cu.append((set(bones.split()), set(mats.split()), t.ch[0], k)); s.A = None
    def pack(s):
        """all bars as arrays"""
        A = {q: [] for q in "a e L u v w W0 W1 D0 D1 c s0".split()}
        for i, h in enumerate(s.ch + [c[2] for c in s.cu]):
            Q = h["Q"]; run = h["s0"]
            for p, q in zip(Q, Q[1:]):
                e = q[:3] - p[:3]; L = np.linalg.norm(e)
                if L < 1e-6: continue
                u = e / L; v = h["F"] - u * (h["F"] @ u); v = v / np.linalg.norm(v) if np.linalg.norm(v) > 1e-3 else nrm_(np.cross(u, (1., .3, .2))); [A[k_].append(x) for k_, x in zip("a e L u v w W0 W1 D0 D1 c s0".split(), (p[:3], e, L, u, v, np.cross(u, v), p[3], q[3], p[4], q[4], i, run))]; run += L
        s.A = {k_: np.array(x) for k_, x in A.items()}; s.A["c"] = s.A["c"].astype(int); s.mid = s.A["a"] + s.A["e"] / 2; s.rad = s.A["L"] / 2 + np.maximum(np.maximum(s.A["W0"], s.A["W1"]), np.maximum(s.A["D0"], s.A["D1"])); s.kf = np.array([h["k"] for h in s.ch]); s.mats = sorted({h["mat"] for h in s.ch}); s.cm = np.array([s.mats.index(h["mat"]) for h in s.ch]); s.cb = [h["bone"] for h in s.ch]; s.nch = len(s.ch); s.clan = {}
    def pick(s, bones, P, margin):
        """the bars near these points"""
        if s.A is None: s.pack()
        c = P.reshape(-1, 3); lo, hi = c.min(0), c.max(0); m = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2; near = np.linalg.norm(s.mid - m, axis=1) - s.rad < r + margin
        key = tuple(sorted(bones)); own = s.clan.get(key)
        if own is None: own = s.clan[key] = np.array([b in bones for b in s.cb] + [bool(c_[0] & set(bones)) for c_ in s.cu])
        return np.nonzero(near & own[s.A["c"]])[0]
    def field(s, I, P, full=False):
        """distance; full: also material, and where on its bar"""
        n = len(P)
        if not len(I): return (np.full(n, 9.), None) if full else np.full(n, 9.)
        A = s.A; ci = A["c"][I]; o = np.argsort(ci, kind="stable"); J = I[o]; ci = ci[o]; cu = ci >= s.nch; mt = np.where(cu, -1, s.cm[np.minimum(ci, s.nch - 1)]); kk = np.where(cu, 0, s.kf[np.minimum(ci, s.nch - 1)]); nc = len(s.cu); cm = np.zeros((max(1, nc), len(s.mats)), np.bool_); ck = np.zeros(max(1, nc))
        for i, c in enumerate(s.cu): cm[i] = [m in c[1] for m in s.mats]; ck[i] = c[3]
        d, m, j = _field(np.ascontiguousarray(P, np.float64), A["a"][J], A["u"][J], A["w"][J], A["v"][J], np.stack([A[k][J] for k in ("L", "W0", "W1", "D0", "D1")], 1), ci, mt, kk, s.nch, cm, ck)
        if not full: return d
        Z = J[j]; q = P - A["a"][Z]; t = np.clip((q * A["u"][Z]).sum(-1), 0, A["L"][Z]); q = q - t[:, None] * A["u"][Z]; x, y = (q * A["w"][Z]).sum(-1), (q * A["v"][Z]).sum(-1); f = t / A["L"][Z]
        return d, NS(mat=m, s=A["s0"][Z] + t, th=np.arctan2(x, y), u=A["u"][Z], w=A["w"][Z], v=A["v"][Z], r=(A["W0"][Z] * (1 - f) + A["W1"][Z] * f + A["D0"][Z] * (1 - f) + A["D1"][Z] * f) / 2, c=A["c"][Z], x=x, y=y)
    def norm(s, I, P, e=.12): E = np.eye(3) * e; return nrm_(np.stack([s.field(I, P + E[i]) - s.field(I, P - E[i]) for i in range(3)], -1))
    # ---- few faces
    def box(s, bone):
        if s.A is None: s.pack()
        k = np.array([b == bone for b in s.cb] + [False] * len(s.cu))[s.A["c"]]; r = np.maximum(np.maximum(s.A["W0"], s.A["W1"]), np.maximum(s.A["D0"], s.A["D1"]))[k][:, None]; a, b = s.A["a"][k], s.A["a"][k] + s.A["e"][k]; return np.minimum(a - r, b - r).min(0) - .8, np.maximum(a + r, b + r).max(0) + .8
    def skin(s, bone, n, step=.5, flat=.90, crumb=60):
        from skimage.measure import marching_cubes; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
        lo, hi = s.box(bone); X = [np.arange(lo[i], hi[i] + step, step) for i in range(3)]; G = np.stack(np.meshgrid(*X, indexing="ij"), -1); D = np.full(G.shape[:3], 5., np.float32); b = 10
        for i in range(0, G.shape[0], b):
            for j in range(0, G.shape[1], b):
                for l in range(0, G.shape[2], b): Q = G[i:i + b, j:j + b, l:l + b]; I = s.pick([bone], Q, 2.5); D[i:i + b, j:j + b, l:l + b] = s.field(I, Q.reshape(-1, 3)).reshape(Q.shape[:3]) if len(I) else 5
        V, T, *_ = marching_cubes(D, 0.0, spacing=(step,) * 3); V = V + lo; W_ = V[T]; m = np.cross(W_[:, 1] - W_[:, 0], W_[:, 2] - W_[:, 0]); vol = (W_[:, 0] * m).sum(); T = T if vol > 0 else T[:, [0, 2, 1]]
        lab = cc(coo_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), shape=(len(V),) * 2), directed=False)[1]; big = np.bincount(lab[T[:, 0]]); T = T[big[lab[T[:, 0]]] > crumb]; V, keep = thin(V, T, int(n * 1.65)); I = s.pick([bone], V, 3)
        for _ in range(5): d = s.field(I, V); V = V - s.norm(I, V, .2) * np.clip(d - .07, -.8, .8)[:, None] * .8                  # no corner may stand off the clay
        Fq = pair(V, keep, flat); use = np.unique([i for t in Fq for i in t]); new = {o: i for i, o in enumerate(use)}; return bone, V[use], [[new[i] for i in t] for t in Fq]
    def wrap(s, bone, pts, sides, F=(0, 0, -1), R=3.0, tip=False, turn=.5, base=True, grow=1.0):
        """rings along a limb, each corner let fall onto the sculpt. tip: closes in one point; base: a lid at the start"""
        P = np.array(pts, float); T = nrm_(np.gradient(P, axis=0)); V, Fs = [], []; n = len(P)
        for i in range(n):
            f = np.array(F, float); f = nrm_(f - T[i] * (f @ T[i])); w = np.cross(T[i], f); a = (np.arange(sides) + turn) * 2 * np.pi / sides; d = np.cos(a)[:, None] * f + np.sin(a)[:, None] * w; q = P[i] + d * R; I = s.pick([bone], np.concatenate((q, P[i:i + 1])), 2); go = np.full(sides, .06)                     # from the middle outwards: from outside it would stop at the next coil
            for _ in range(30): x = s.field(I, P[i] + d * go[:, None]); go = np.clip(go - x * .8, .42 if bone[0] == '~' else .06, R)
            V += list(P[i] + d * (go * grow)[:, None])
        for i in range(n - 1): Fs += [[i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j] for j in range(sides)]
        V = np.array(V); N = [np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[1]]) for f in Fs]; c = V.reshape(n, sides, 3).mean(1); Fs = [f if n_ @ (V[f].mean(0) - (c[k // sides] + c[k // sides + 1]) / 2) > 0 else f[::-1] for k, (f, n_) in enumerate(zip(Fs, N))]
        for end, ok in ((0, base), (n - 1, not tip)):
            if ok and sides >= 4:
                r = [end * sides + j for j in range(sides)]; L = [[r[0], r[1], r[2], r[3]]] + ([[r[0], r[3], r[4], r[min(5, sides - 1)]]] if sides > 4 else [])
                for f in L: f = f if len(set(f)) == 4 else f[:3]; m = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); Fs.append(f if m @ T[end] * (1 if end else -1) > 0 else f[::-1])
        return bone, V, Fs
    def photo(s, B, bone, V, F, look, res=6., out=1.0, far=3.2, clan=None, sss=1.0, two=False):
        """clan: bones that throw shadow on this one (they move together)"""
        own = [bone]; clan = list(set(own + list(clan or [])))
        I0 = s.pick(own, V, 4); NV = s.norm(I0, V, .45); 
        for t in F:
            q4 = len(t) == 4; ix = list(t) if q4 else [t[0], t[1], t[2], t[2]]; K, M = [V[i] for i in ix], [NV[i] for i in ix]; n0 = nrm_(np.cross(K[2] - K[0], K[3] - K[1])) if q4 else nrm_(np.cross(K[1] - K[0], K[2] - K[0]))
            if not np.isfinite(n0).all() or np.linalg.norm(n0) < .5: continue
            mid = sum(K) / 4; M = [m if m @ n0 > -.1 else n0 for m in M]
            def args(u, v, M=M, n0=n0): A = (M[0] * (1 - u[..., None]) + M[1] * u[..., None]) * (1 - v[..., None]) + (M[3] * (1 - u[..., None]) + M[2] * u[..., None]) * v[..., None]; return NS(N=nrm_(A), aim=nrm_(A * .6 + n0), u=u, v=v, s=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False)
            def f(q, n0=n0):
                sh = q.P.shape[:-1]; P = q.P.reshape(-1, 3); aim = q.aim.reshape(-1, 3); H = P + aim * out; Is = s.pick(own, np.concatenate((P + aim * out, P - aim * far * .6)), 1.5); d = s.field(Is, H); go = 0 * d
                for _ in range(16): st = np.clip(d, -.3, 1.2) * .9; go = go + st; H = H - aim * st[:, None]; d = s.field(Is, H)
                miss = (np.abs(d) > .15) | (go > far + out); H = np.where(miss[:, None], P, H); n = s.norm(Is, H); n = np.where(((n * aim).sum(-1) < -.2)[:, None], aim, n); _, I = s.field(Is, H, True); edge = np.clip(1 + s.field(Is, H - n * .5) / .5, 0, 1) * 1.6
                Ic = s.pick(clan, P, 5); oc = sum(np.clip(1 - s.field(Ic, H + n * r) / r, 0, 1.2) * a for r, a in ((.45, .34), (1.2, .40), (2.8, .44)))
                c, h, w = look(s, I, H, n, np.clip(edge - .25, 0, 1), np.clip(oc - .22, 0, 1.2), oc); raw = w < 0; a = np.clip(oc * .82, 0, .93)[:, None] * ~raw[:, None]; keep = c.copy(); c = c * (1 - a * np.array((.90, .98, .96))); w = np.where(raw, 0, w * (1 - .7 * np.clip(oc, 0, 1)))
                R = lambda x: x.reshape(sh + x.shape[1:]); c = lit(R(c), R(h), R(w), R(n), *axes(q.P), res, sss); return np.where(R(raw)[..., None], R(keep), c)
            B.face(bone, K, mid - n0 * 2, mat_(f, res, True), args, res, grow=.10, two=two)
_B = None
def _tex(i): q = _B.quads[i]; return i, q.f()
def bake(B, procs=2):
    """all textures, on every core"""
    global _B; import multiprocessing as mp; _B = B
    with mp.get_context("fork").Pool(procs) as p:
        for i, t in p.imap_unordered(_tex, [i for i, q in enumerate(B.quads) if q.tex is None], 12): B.quads[i].tex = t
    return B
