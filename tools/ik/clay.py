"""Sculpting in the round, for heads and whatever has holes, edges and bones that cross: forms run into each other like clay (distance fields), a plain mesh of few faces is laid over it, and each face photographs the sculpt below: true shadow in the holes, pale worn edges, height from the brushes.
    f = lambda P: join(cut(ball(P, ...), beam(P, ...), .2), cap(P, ...), .5)                        P (..., 3) -> distance, negative inside
    S = Clay([("bone", f), ("fire", eye)]); V, F = S.mesh(lo, hi, step, triangles)                    ("fire" and "void" are not shaded)
    S.dress(body, "skull", V, F, place, turn, scale, look, res)                                       look(name, P, N, edge 0..1, hollow 0..1) -> colour, height, wetness
    rows of small teeth: a strip of faces with hole=True, two=True over a Clay of the teeth alone     Example: ../nyarlathotep/living/skull.py. How and why: .synaptic/knowledge/building/clay-heads.md"""
import heapq
from types import SimpleNamespace as NS
import numpy as np
from brush import *
nrm_ = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
# ---- forms
def cap(P, *k):
    """a tube through points (x, y, z, radius)"""
    d = np.full(P.shape[:-1], 1e9)
    for a, b in zip(k, k[1:]): a, b = np.array(a, float), np.array(b, float); e = b[:3] - a[:3]; t = np.clip(((P - a[:3]) @ e) / (e @ e + 1e-9), 0, 1); d = np.minimum(d, np.linalg.norm(P - a[:3] - t[..., None] * e, axis=-1) - a[3] - (b[3] - a[3]) * t)
    return d
def beam(P, *k, sharp=1.0):
    """the same with an edge: a bar whose cut is a lozenge. points (x, y, z, half breadth, half height); height lies along y as far as it can"""
    D = np.full(P.shape[:-1], 1e9)
    for i, (a, b) in enumerate(zip(k, k[1:])):
        a, b = np.array(a, float), np.array(b, float); x0, x1 = (.8 * min(a[3:]) if i else 0), (.8 * min(b[3:]) if i < len(k) - 2 else 0)      # at a bend each bar runs on a little into the next, or a black wedge stays open
        e = b[:3] - a[:3]; L = np.linalg.norm(e); u = e / (L + 1e-9); t0 = (P - a[:3]) @ u; t = np.clip(t0 / (L + 1e-9), 0, 1); v = np.array((0, 1., 0)) if abs(u[1]) < .9 else np.array((0, 0, 1.)); v = v - u * (u @ v); v = v / np.linalg.norm(v); w = np.cross(u, v); q = P - a[:3] - (t * L)[..., None] * u; x, y = np.abs(q @ w), np.abs(q @ v); B, H = a[3] + (b[3] - a[3]) * t, a[4] + (b[4] - a[4]) * t; m = np.maximum(np.minimum(B, H), .02); d = (x / B + y / H - 1) * m / np.sqrt(1 + (m / np.maximum(B, H)) ** 2); D = np.minimum(D, np.where((t0 < -x0) | (t0 > L + x1), np.sqrt(np.maximum(d, 0) ** 2 + np.maximum(np.maximum(-t0 - x0, t0 - L - x1), 0) ** 2), d))
    return D
def onto(f, p, out=0.0):
    """the point of the clay nearest to p, and out from there"""
    p = np.array(p, float)
    for _ in range(12): d = float(f(p[None])[0]); g = np.array([float(f((p + e)[None])[0] - f((p - e)[None])[0]) for e in np.eye(3) * .1]); g = g / (np.linalg.norm(g) + 1e-9); p = p - g * d * .8
    return p + g * out
def ball(P, c, r): q = (P - np.array(c, float)) / np.array(r, float); n = np.linalg.norm(q, axis=-1); return (n - 1) * n / (np.linalg.norm(q / np.array(r, float), axis=-1) + 1e-6)
def join(a, b, k=.6): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def cut(a, b, k=.3): return -join(-a, b, k)                                                        # b taken out of a
def both(a, b, k=.3): return -join(-a, -b, k)
half = lambda P: np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1)
lin = lambda x, *k: np.interp(x, [a for a, _ in k], [b for _, b in k])
# ---- from clay to faces
def thin(V, T, n, seam=False, hold=0.0, even=1e-4, fit=None, off=1.0):
    """fewer triangles, the least loss first (quadric errors). hold: how hard the line of the seam keeps its profile (0 as before; a high round forehead caves in without it). even: higher gives faces of more equal size; fit: the sculpt, no face may end up further from it than off, in its middle or on its sides"""
    on = [seam and abs(v[0]) < 1e-6 for v in V]; V = [np.array(v, float) for v in V]; T = [list(t) for t in T]; at = [set() for _ in V]; Q = [np.zeros((4, 4)) for _ in V]
    for i, t in enumerate(T):
        a, b, c = (V[k] for k in t); m = np.cross(b - a, c - a); L = np.linalg.norm(m); p = np.r_[m / (L + 1e-12), 0]; p[3] = -p[:3] @ a
        for k in t: at[k].add(i); Q[k] = Q[k] + np.outer(p, p) * L
    if hold:
        ed = {}; [ed.setdefault(tuple(sorted((t[i], t[i - 1]))), []).append(1) for t in T for i in range(3)]
        for (a, b), k in ed.items():
            if len(k) == 1 and on[a] and on[b]: m = np.cross(V[b] - V[a], (1., 0, 0)); L = np.linalg.norm(m); p = np.r_[m / (L + 1e-12), 0]; p[3] = -p[:3] @ V[a]; Q[a] = Q[a] + np.outer(p, p) * L * hold; Q[b] = Q[b] + np.outer(p, p) * L * hold
    live = len(T); dead = [False] * len(T); ver = [0] * len(V); H = []
    def cost(a, b):
        q = Q[a] + Q[b]; best = None
        try: x = np.linalg.solve(q[:3, :3] + np.eye(3) * 1e-6, -q[:3, 3])
        except Exception: x = (V[a] + V[b]) / 2
        if np.linalg.norm(x - (V[a] + V[b]) / 2) > 1.5 * np.linalg.norm(V[a] - V[b]): x = (V[a] + V[b]) / 2
        if on[a] or on[b]: x = V[a] if on[a] and not on[b] else V[b] if on[b] and not on[a] else min((V[a], V[b], (V[a] + V[b]) / 2), key=lambda m: float(np.r_[m, 1] @ q @ np.r_[m, 1]))                      # the seam keeps its own line
        h = np.r_[x, 1]; return float(h @ q @ h) + even * float((V[a] - V[b]) @ (V[a] - V[b])), x
    def push(a, b): c, x = cost(a, b); heapq.heappush(H, (c, a, b, ver[a], ver[b], tuple(x)))
    E = {tuple(sorted((t[i], t[i - 1]))) for t in T for i in range(3)}; [push(*e) for e in E]
    slack = 0
    while live > n:
        if not H:
            slack += 1
            if slack > 3: break
            [push(*e) for e in {tuple(sorted((t[i], t[i - 1]))) for t, d in zip(T, dead) if not d for i in range(3)}]
        c, a, b, va, vb, x = heapq.heappop(H)
        if va != ver[a] or vb != ver[b] or not at[a] or not at[b]: continue
        x = np.array(x); ok = True; sh = at[a] & at[b]
        if len({k for i in at[a] for k in T[i]} & {k for i in at[b] for k in T[i]}) != 2 + len(sh): continue
        for i in (at[a] | at[b]) - sh:
            o = [V[k] for k in T[i]]; m = [x if k in (a, b) else V[k] for k in T[i]]; n0, n1 = np.cross(o[1] - o[0], o[2] - o[0]), np.cross(m[1] - m[0], m[2] - m[0]); l = np.linalg.norm(n0) * np.linalg.norm(n1)
            if n0 @ n1 < (.25, .05, -.05, -.05)[slack] * l or np.linalg.norm(n1) < (.02, .006, .002, .001)[slack] * max(np.linalg.norm(m[1] - m[0]), np.linalg.norm(m[2] - m[0]), np.linalg.norm(m[2] - m[1])) ** 2 * 4: ok = False; break
        if not ok: continue
        if fit is not None:
            C_ = [[x if k in (a, b) else V[k] for k in T[i]] for i in (at[a] | at[b]) - sh]; C_ = np.array([p for o in C_ for p in ((o[0] + o[1] + o[2]) / 3, (o[0] + o[1]) / 2, (o[1] + o[2]) / 2, (o[2] + o[0]) / 2)])
            if len(C_) and np.abs(fit(C_)).max() > off * (1 + .25 * slack): continue
        V[a] = x; on[a] = on[a] or on[b]; Q[a] = Q[a] + Q[b]; ver[a] += 1; ver[b] += 1
        for i in sh: dead[i] = True; live -= 1; [at[k].discard(i) for k in T[i]]
        for i in list(at[b]): T[i] = [a if k == b else k for k in T[i]]; at[a].add(i)
        at[b] = set(); [push(a, k) for k in {k for i in at[a] for k in T[i]} - {a}]
    return np.array(V), [t for t, d in zip(T, dead) if not d]
def pair(V, T, flat=.93):
    """two triangles that lie nearly in one plane become one face with four corners"""
    N = [nrm_(np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])) for t in T]; E = {}; [E.setdefault(tuple(sorted((t[i], t[(i + 1) % 3]))), []).append(j) for j, t in enumerate(T) for i in range(3)]; C = []
    for (a, b), js in E.items():
        if len(js) != 2: continue
        i, j = js; d = float(N[i] @ N[j])
        if d < flat: continue
        t = T[i]; k = next(x for x in t if x not in (a, b)); m = next(x for x in T[j] if x not in (a, b)); s = t.index(k); p, q = t[(s + 1) % 3], t[(s + 2) % 3]; R = [k, p, m, q]; n = nrm_(N[i] + N[j]); c = [np.cross(V[R[(z + 1) % 4]] - V[R[z]], V[R[(z + 2) % 4]] - V[R[(z + 1) % 4]]) @ n for z in range(4)]
        if min(c) <= 0: continue
        L = [np.linalg.norm(V[R[(z + 1) % 4]] - V[R[z]]) for z in range(4)]; sq = min(c) / max(c); C.append((-(d + .15 * sq), i, j, R))
    used, out = set(), []
    for _, i, j, R in sorted(C, key=lambda c: c[0]):
        if i in used or j in used: continue
        used |= {i, j}; out.append(R)
    return out + [list(t) for j, t in enumerate(T) if j not in used]
class Clay:
    def __init__(s, parts): s.parts = parts
    def d(s, P): return np.min([f(P) for _, f in s.parts], 0)
    def who(s, P): return np.argmin([f(P) for _, f in s.parts], 0)
    def N(s, P, e=.14): I = np.eye(3) * e; return nrm_(np.stack([s.d(P + I[i]) - s.d(P - I[i]) for i in range(3)], -1))
    def mesh(s, lo, hi, step, n, flat=.93, twin=False, **k):
        """twin: only the half x > 0 is made and then mirrored; sockets stay equal and every face counts twice"""
        if twin: lo = (0.0,) + tuple(lo[1:]); n = n // 2
        from skimage.measure import marching_cubes
        lo, hi = np.array(lo, float), np.array(hi, float); X = [np.arange(lo[i], hi[i] + step, step) for i in range(3)]; G = np.stack(np.meshgrid(*X, indexing="ij"), -1); D = s.d(G); V, T, *_ = marching_cubes(D, 0.0, spacing=(step,) * 3); V = V + lo
        W_ = V[T]; m = np.cross(W_[:, 1] - W_[:, 0], W_[:, 2] - W_[:, 0]); g = s.N(W_.mean(1)); T = T if (m * g).sum() > 0 else T[:, [0, 2, 1]]                 # which way round: asked once for the whole, a single face can be mistaken
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
        lab = cc(coo_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), shape=(len(V),) * 2), directed=False)[1]; big = np.bincount(lab[T[:, 0]]); T = T[big[lab[T[:, 0]]] > max(40, .03 * len(T))]; V[np.abs(V[:, 0]) < 1e-3, 0] = 0; V, keep = thin(V, T, n, twin, **k)                                    # crumbs out
        F = pair(V, keep, flat)
        if twin: m = len(V); V = np.concatenate((V, V * (-1, 1, 1))); F = F + [[i + m for i in f][::-1] for f in F]
        return V, F
    def dress(s, B, bone, V, F, place, turn, k, look, res=6., out=1.3, far=3.4, sss=1.0, hole=False, two=False, NV=None, even=.85, dim=.93, weld=False, over=None):
        """place(p): from the clay's measure into the body's; turn: its rotation; k: its scale. hole: where the look inwards meets nothing the face is open (or a function of P that says where). dim: the deepest shadow (a face that lies inside the sculpt until something moves would bake black). weld: one skin without seams: the colour depends on the place on the sculpt alone, never on the face, and the flat light of the game is taken out exactly (Ares, 2027-01-01); "near": also never stretched, for a body without holes. over: (another Clay, its look, f(P) -> 0..1): how much of the other sculpt is shown instead, where a part dives into another"""
        NV = {i: s.N(V[i], .5) for t in F for i in t} if NV is None else NV
        for t in F:
            K = [V[i] for i in t] if len(t) == 4 else [V[t[0]], V[t[1]], V[t[2]], V[t[2]]]; M = [NV[i] for i in t] if len(t) == 4 else [NV[t[0]], NV[t[1]], NV[t[2]], NV[t[2]]]; W = [place(*p) for p in K]; n0 = nrm_(np.cross(K[2] - K[0], K[3] - K[1])); mid = sum(W) / 4
            def args(u, v, M=M, n0=n0): A = (M[0] * (1 - u[..., None]) + M[1] * u[..., None]) * (1 - v[..., None]) + (M[3] * (1 - u[..., None]) + M[2] * u[..., None]) * v[..., None]; win = .6 if not weld else (.6 * np.clip(16 * u * (1 - u) * v * (1 - v), 0, 1) ** .5)[..., None]; return NS(smooth=nrm_(A), N=nrm_(A), aim=nrm_(A + win * n0), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u)
            def f(q, n0=n0, W=W, mid=mid, args=args):
                if not weld or getattr(q, "sub", False): return shade(q, n0)
                ex = nrm_(W[1] - W[0] + W[2] - W[3]); ex = nrm_(ex - q.n * (ex @ q.n)); ey = np.cross(q.n, ex); c2 = np.array([((x - mid) @ ex, (x - mid) @ ey) for x in W]); hh = np.array([float((x - mid) @ q.n) for x in W]); X = np.stack(((q.P - mid) @ ex, (q.P - mid) @ ey), -1); u_, v_ = np.full(X.shape[:-1], .5), np.full(X.shape[:-1], .5)
                for _ in range(7):                                                                       # where on the crooked face: solved exactly. mesh.face takes v from the height alone, which is wrong along every slanted edge
                    F_ = (c2[0] * ((1 - u_) * (1 - v_))[..., None] + c2[1] * (u_ * (1 - v_))[..., None] + c2[2] * (u_ * v_)[..., None] + c2[3] * ((1 - u_) * v_)[..., None]) - X; Ju = (c2[1] - c2[0]) * (1 - v_)[..., None] + (c2[2] - c2[3]) * v_[..., None]; Jv = (c2[3] - c2[0]) * (1 - u_)[..., None] + (c2[2] - c2[1]) * u_[..., None]; det = Ju[..., 0] * Jv[..., 1] - Ju[..., 1] * Jv[..., 0]; det = np.where(np.abs(det) < 1e-4, 1e-4, det)
                    u_ = np.clip(u_ - (F_[..., 0] * Jv[..., 1] - F_[..., 1] * Jv[..., 0]) / det, -.25, 1.25); v_ = np.clip(v_ - (Ju[..., 0] * F_[..., 1] - Ju[..., 1] * F_[..., 0]) / det, -.25, 1.25)
                q.P = q.P + ((hh[0] * (1 - u_) + hh[1] * u_) * (1 - v_) + (hh[3] * (1 - u_) + hh[2] * u_) * v_)[..., None] * q.n; ku, kv = np.clip(u_, 0, 1), np.clip(v_, 0, 1); t_ = args(ku, kv); q.aim, q.smooth, q.u, q.v = t_.aim, t_.smooth, ku, kv      # the face is flat, its four corners seldom are: the paint is taken from the bent surface, so two neighbours agree along their edge
                e1, e2 = axes(q.P); P0 = q.P; out_ = 0; q.sub = True                                                    # four looks for every point, or fine marks break up differently on each face
                for a, b in ((-.25, -.25), (.25, -.25), (-.25, .25), (.25, .25)): q.P = P0 + (e1 * a + e2 * b) / (res * __import__("brush").FINE); out_ = out_ + shade(q, n0) / 4
                q.P = P0; return out_
            def shade(q, n0):
                if over is None: return shot(q, s, look, n0)
                g = over[2](((q.P - place(0, 0, 0)) @ turn) / k)[..., None]; return shot(q, over[0], over[1], n0) * g + shot(q, s, look, n0) * (1 - g)
            def shot(q, s, look, n0):
                P = ((q.P - place(0, 0, 0)) @ turn) / k; D = -q.aim; H = P - D * out; go = np.zeros(P.shape[:-1]); d = s.d(H)
                for _ in range(26): st = np.clip(d, -.3, 1.2) * .85; go = go + st; H = H + D * st[..., None]; d = s.d(H)
                if weld == "near":                                                                            # the nearest point of the sculpt instead of the look along the face: the same point for every face, and nothing is stretched
                    H = P; d = s.d(H)
                    for e_ in (.5, .5, .3, .2, .14): H = H - s.N(H, e_) * np.clip(d, -2, 2)[..., None] * .95; d = s.d(H)
                    go = go * 0
                miss = (np.abs(d) > .12) | (go > far); H = np.where(miss[..., None], P, H); n = s.N(H); n = np.where(((n * q.aim).sum(-1) < -.2)[..., None], q.aim, n); w = s.who(H); edge = np.clip(1 + s.d(H - n * .55) / .55, 0, 1) * 1.6; oc = sum(np.clip(1 - s.d(H + n * r) / r, 0, 1.2) * a for r, a in ((.5, .34), (1.3, .40), (3.0, .42)))
                c, h, wt = np.zeros(P.shape), np.zeros(w.shape), np.zeros(w.shape); raw = np.zeros(w.shape, bool)
                for i, (nm, _) in enumerate(s.parts):
                    m = w == i
                    if m.any(): c[m], h[m], wt[m] = look(nm, (P if weld else H)[m], n[m], np.clip(edge[m] - .25, 0, 1), np.clip(oc[m] - .25, 0, 1)); raw |= m & (nm in ("fire", "void"))
                q.N = nrm_(n @ turn.T); slope = None
                if weld:
                    t1 = nrm_(np.cross(n, np.where(np.abs(n[..., 1:2]) < .8, np.array((0, 1., 0)), np.array((1., 0, 0))))); t2 = np.cross(n, t1); st_ = .2 / k; slope = 0
                    for t_ in (t1, t2):
                        H2 = P + t_ * st_; h2 = h.copy()
                        for i, (nm, _) in enumerate(s.parts):
                            m = w == i
                            if m.any(): h2[m] = look(nm, H2[m], n[m], np.clip(edge[m] - .25, 0, 1), np.clip(oc[m] - .25, 0, 1))[1]
                        slope = slope + np.clip((h2 - h) / (st_ * k), -3, 3)[..., None] * (t_ @ turn.T)
                a = np.clip(oc * .80, 0, dim)[..., None] * (1 - raw[..., None]); keep_ = c.copy(); c = c * (1 - a * np.array((.90, .98, .96))); r = (c, h, wt * (1 - .7 * np.clip(oc, 0, 1)))
                c = lit(c, h, r[2], q.N, *axes(q.P), res, sss, slope=slope); c = np.where(raw[..., None], keep_, c)
                if weld: c = c * np.clip(plate((s.N(H, .9) if weld == "near" else q.smooth) @ turn.T, q.n), .6, 1.45)[..., None]; top = c.max(-1, keepdims=True); c = c * np.where(top > 205, (205 + (top - 205) * .30) / np.maximum(top, 1), 1)
                elif even: g = lambda y: .66 + .40 * np.clip(.5 + .5 * y, 0, 1); c = c * (1 + even * (np.clip(g(q.N[..., 1]) / g(float((turn @ n0)[1])), .72, 1.38) - 1))[..., None]       # the game lights each flat plate by itself; what it will do wrong is painted in the other way, so the seams go
                if hole: c = c.copy(); c[hole(P) if callable(hole) else miss] = np.nan
                return c
            p = mat(f, res, True); tw = max(abs(float((x - mid) @ (turn @ n0))) for x in W) if weld else 0; B.face(bone, W, mid - turn @ n0 * 2, p, args, res, grow=(.16 if weld else .09) + min(.35, .7 * tw), two=two, free=bool(weld))
def gamelight(N): return .725 + .275 * N[..., 1] - .1 * N[..., 0] ** 2 + .1 * N[..., 2] ** 2         # what the game does to a face that looks towards N; the page does nearly the same
def plate(N, n): """what a flat face that looks towards n must be painted with, so that the game shows it as if it were round and looked towards N"""; return np.clip(gamelight(N) / gamelight(np.asarray(n, float)), .6, 1.7)
def axes(P): u = P[-1, 0] - P[0, 0] if P.shape[0] > 1 else np.array((1., 0, 0)); v = P[0, -1] - P[0, 0] if P.shape[1] > 1 else np.array((0, 1., 0)); return u / (np.linalg.norm(u) + 1e-9), v / (np.linalg.norm(v) + 1e-9)
