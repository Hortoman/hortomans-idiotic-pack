"""Skin for a skeleton: closed bodies made of flat faces cut to shape, after Alfaromega's `facet` (../baryonyx/polished/source/baryonyx.py). A face is one thin box of which the game draws one side,
so six of them cost what one whole box does, and limbs really taper instead of going down in steps.
    B = Body(); B.loft(bone, rings, paint, sides)      rings: (middle, width, depth); paint: f(q) -> colours, q as in ../humbaba/phase1/body.py
    B.bake()                                             shadow of the whole body on itself, worked out once at rest
    draw(B.quads, pose.bones(), camera...)"""
import math
from types import SimpleNamespace as NS
import numpy as np
from scipy.ndimage import uniform_filter, map_coordinates, gaussian_filter
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
FINE = 1.0
def finer(k):
    """so many times as many points along every face"""
    global FINE
    import brush; FINE = brush.FINE = k
class Quad: __slots__ = ("o", "eu", "ev", "f", "bone", "tex", "n", "res", "two", "src")
class Body:
    def __init__(s, lo=(-52, -6, -52), hi=(52, 86, 44), step=.8): s.quads, s.occ, s.grid, s.lo, s.hi, s.st, s.seed, s.last = [], [], None, np.array(lo, float), np.array(hi, float), step, 0, None
    def face(s, bone, K, C, paint, args, res, grow=.1, two=False, free=False):
        """K: corners a0 b0 b1 a1 (a, b round the limb; 0, 1 along it); C a point inside; args(u, v) with u, v in 0..1 -> what the paint needs"""
        res = res * FINE; a0, b0, b1, a1 = K; m0, m1 = (a0 + b0) / 2, (a1 + b1) / 2; l = unit(m1 - m0); w = (b0 - a0) + (b1 - a1)
        if np.linalg.norm(w) < 1e-6 or np.linalg.norm(m1 - m0) < 1e-6: return
        w = unit(w - l * (w @ l)); n = np.cross(l, w); mid = (m0 + m1) / 2; grow = grow if free else min(grow, .07 * float(np.linalg.norm(b0 - a0) + np.linalg.norm(b1 - a1)) / 2 + .02)
        if n @ (mid - C) < 0: n = -n
        k = [((p - mid) @ w, (p - mid) @ l) for p in K]; W = max(abs(x) for x, _ in k) + grow; H = max(abs(y) for _, y in k) + grow; ni, nj = max(1, round(2 * W * res)), max(1, round(2 * H * res)); s.seed += 1
        def tex():
            U, T = np.meshgrid(((np.arange(ni) + .5) / ni * 2 - 1) * W, ((np.arange(nj) + .5) / nj * 2 - 1) * H, indexing="ij"); inn = np.ones(U.shape, bool); area = sum(k[i][0] * k[(i + 1) % 4][1] - k[(i + 1) % 4][0] * k[i][1] for i in range(4)); kk = k if area > 0 else k[::-1]
            for (x0, y0), (x1, y1) in zip(kk, kk[1:] + kk[:1]):
                L = math.hypot(x1 - x0, y1 - y0)
                if L > .03: inn &= ((x1 - x0) * (T - y0) - (y1 - y0) * (U - x0)) / L > -max(grow, .22 / res)
            if free:                                                                                  # the overlap goes round the corners: with straight sides a sharp corner would stick out like a thorn
                far = np.full(U.shape, 1e9)
                for (x0, y0), (x1, y1) in zip(kk, kk[1:] + kk[:1]): ex, ey = x1 - x0, y1 - y0; z = np.clip(((U - x0) * ex + (T - y0) * ey) / (ex * ex + ey * ey + 1e-9), 0, 1); far = np.minimum(far, np.hypot(U - x0 - z * ex, T - y0 - z * ey))
                core = np.ones(U.shape, bool)
                for (x0, y0), (x1, y1) in zip(kk, kk[1:] + kk[:1]):
                    L = math.hypot(x1 - x0, y1 - y0)
                    if L > .03: core &= ((x1 - x0) * (T - y0) - (y1 - y0) * (U - x0)) / L >= 0
                inn &= core | (far <= max(grow, .36 / res))
            v = np.clip((T - (k[0][1] + k[1][1]) / 2) / max(1e-6, (k[2][1] + k[3][1]) / 2 - (k[0][1] + k[1][1]) / 2), 0, 1); xa, xb = k[0][0] + (k[3][0] - k[0][0]) * v, k[1][0] + (k[2][0] - k[1][0]) * v; u = np.clip((U - xa) / np.where(np.abs(xb - xa) < 1e-6, 1e-6, xb - xa), 0, 1)
            P = mid + U[..., None] * w + T[..., None] * l; q = args(u, v); q.P, q.n = P, n; ev = getattr(paint, "even", False); N0 = unit(q.N); q.N = N0 if ev else unit(q.N * .8 + n * .35); c = paint(q)
            if ev: from clay import plate; c = c * plate(N0, n)[..., None]                       # soft round things: painted so that the flat light of the game does not show the faces
            if not getattr(paint, "raw", False): c = s.light(c, q)
            if s.last: c = s.last(c, q, s.hidden(P, q.N), bool(getattr(paint, "raw", False)), getattr(paint, "soil", 1.0))      # a last coat over everything: dirt, blood
            c = np.clip(c, 0, 255); c[~inn] = np.nan; return c.astype(np.float32)
        q = Quad(); q.o, q.eu, q.ev, q.f, q.bone, q.tex, q.n, q.res, q.two = mid - w * W - l * H, w * 2 * W, l * 2 * H, tex, bone, None, n, res, two; q.src = None; s.quads.append(q)
    def loft(s, bone, pts, W, paint, D=None, sides=6, F=(0, 0, -1), dome=(0, 0), res=None, solid=True, form=None, turn=.5, L=None, s0=0.0, smooth=0, cap=1):
        """a closed limb through rings. bone: one name, or a function of (piece, pieces). dome: round off the start and the end (1 a ball). form(v, th): swells and hollows, as a factor. smooth: so many rings laid along a curve through the points"""
        P = np.array(pts, float); n = len(P); W = np.full(n, W, float) if np.isscalar(W) else np.array(W, float); D = W * 1.0 if D is None else np.full(n, D, float) if np.isscalar(D) else np.array(D, float); F = np.array(F, float); F = np.tile(F, (n, 1)) if F.ndim == 1 else F
        if smooth:
            from scipy.interpolate import PchipInterpolator as Pc
            a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, a[-1], smooth)
            if n > 2:
                T = np.empty_like(P); T[1:-1] = (P[2:] - P[:-2]) / (a[2:] - a[:-2])[:, None]; T[0] = (P[1] - P[0]) / a[1]; T[-1] = (P[-1] - P[-2]) / (a[-1] - a[-2]); i = np.clip(np.searchsorted(a, t, "right") - 1, 0, n - 2); h = (a[i + 1] - a[i])[:, None]; u = (t - a[i])[:, None] / h
                Q = (2 * u ** 3 - 3 * u ** 2 + 1) * P[i] + (u ** 3 - 2 * u ** 2 + u) * h * T[i] + (-2 * u ** 3 + 3 * u ** 2) * P[i + 1] + (u ** 3 - u ** 2) * h * T[i + 1]; W, D = Pc(a, W)(t), Pc(a, D)(t)
            else: Q = np.stack([np.interp(t, a, P[:, i]) for i in range(3)], 1); W, D = np.interp(t, a, W), np.interp(t, a, D)
            F = np.stack([np.interp(t, a, F[:, i]) for i in range(3)], 1); P, n = Q, smooth
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] + s0; idx = list(range(n))
        rings_ = ((.62, .74), (.92, .3)) if cap == 2 else ((.78, .42),)
        for end, k in ((0, dome[0]), (1, dome[1])):               # two more rings, closing like a ball
            if not k: continue
            i, j = (0, 1) if end == 0 else (-1, -2); u = unit(P[i] - P[j]); w, d = W[i], D[i]; new = [(P[i] + u * w * .5 * k * a, w * b, d * b) for a, b in rings_]; new = new[::-1] if end == 0 else new; X = [np.array([z[m] for z in new]) for m in range(3)]
            P, W, D, F = (np.concatenate((x, y) if end == 0 else (y, x)) for x, y in ((X[0], P), (X[1], W), (X[2], D), (np.tile(F[i], (len(rings_), 1)), F))); idx = [0] * len(rings_) + idx if end == 0 else idx + [n - 1] * len(rings_); e = np.array([a * w * .5 * k for a, _ in rings_]); run = np.r_[run[0] - e[::-1], run] if end == 0 else np.r_[run, run[-1] + e]
        N = len(P); Lt = L or run[-1] - run[0]; r0 = 0.0 if L else run[0]; T = np.gradient(P, axis=0) if N > 2 else np.tile(P[1] - P[0], (2, 1)); T = unit(T); f = unit(F - T * (F * T).sum(1, keepdims=True)); S = np.cross(T, f); S = np.where((S[:, :1] >= 0) | True, S, S); flip = np.sign(S.mean(0)[0]) or 1; S = S * flip
        th = (np.arange(sides) + turn) / sides * 2 * np.pi; g = np.ones((N, sides)) if form is None else np.array([[form((run[i] - r0) / Lt, (t + np.pi) % (2 * np.pi) - np.pi) for t in th] for i in range(N)])
        R = P[:, None] + S[:, None] * (np.sin(th)[None, :, None] * (W[:, None] / 2 * g)[..., None]) + f[:, None] * (np.cos(th)[None, :, None] * (D[:, None] / 2 * g)[..., None]); Nr = unit(S[:, None] * (np.sin(th)[None, :, None] / W[:, None, None]) + f[:, None] * (np.cos(th)[None, :, None] / D[:, None, None]))
        res = res or getattr(paint, "res", 3); s.seed += 1; seed = s.seed
        for i in range(N - 1):
            b = bone if isinstance(bone, str) else bone(min(idx[i], n - 2), n - 1); C = (P[i] + P[i + 1]) / 2
            for j in range(sides):
                k = (j + 1) % sides; t0 = th[j]; dt = 2 * np.pi / sides
                def args(u, v, i=i, j=j, k=k, t0=t0):
                    A = lambda x: (x[i, j] * (1 - u[..., None]) + x[i, k] * u[..., None]) * (1 - v[..., None]) + (x[i + 1, j] * (1 - u[..., None]) + x[i + 1, k] * u[..., None]) * v[..., None]
                    t = (t0 + dt * u + np.pi) % (2 * np.pi) - np.pi; w = W[i] + (W[i + 1] - W[i]) * v; d = D[i] + (D[i + 1] - D[i]) * v; al = run[i] + (run[i + 1] - run[i]) * v - r0
                    return NS(N=unit(A(Nr)), s=al, v=np.clip(al / Lt, 0, 1), L=Lt, th=t, W=(w + d) / 2, l=np.stack((np.sin(t) * w / 2, -al, np.cos(t) * d / 2), -1), seed=seed, end=False, u=v)
                s.face(b, (R[i, j], R[i, k], R[i + 1, k], R[i + 1, j]), C, paint, args, res)
            if solid: d_ = P[i + 1] - P[i]; ln = np.linalg.norm(d_); s.occ.append((b,) + (np.stack((S[i], d_ / max(ln, 1e-6), f[i]), 1), P[i], np.array((-W[i:i + 2].mean() * .42, 0, -D[i:i + 2].mean() * .42)), np.array((W[i:i + 2].mean() * .42, ln, D[i:i + 2].mean() * .42))))
        return P
    def sheet(s, bone, K, paint, res=3, up=(0, 0, 1)):
        """one loose face seen from both sides: a web, a rag"""
        K = [np.array(p, float) for p in K]; C = sum(K) / 4 - np.array(up, float); L = np.linalg.norm(K[3] - K[0]); w = np.linalg.norm(K[1] - K[0]); N = unit(np.array(up, float)); s.seed += 1; seed = s.seed
        s.face(bone, K, C, paint, lambda u, v: NS(N=np.broadcast_to(N, u.shape + (3,)).copy(), s=v * L, v=v, L=L, th=u * 2 - 1, W=w, l=np.stack(((u - .5) * w, -v * L, 0 * u), -1), seed=seed, end=False, u=v), res, two=True)
    def prune(s):
        """leave out faces buried in the same bone: whatever moves, nobody will ever see them"""
        by, keep = {}, []; [by.setdefault(o[0], []).append(o[1:]) for o in s.occ]
        for q in s.quads:
            c = q.o + (q.eu + q.ev) / 2 + q.n * .25; P = np.array([c + q.eu * a + q.ev * b for a, b in ((0, 0), (-.4, -.4), (.4, -.4), (-.4, .4), (.4, .4))]); hid = np.zeros(5, bool)
            for Q, p, lo, hi in by.get(q.bone, ()): l = (P - p) @ Q; hid |= ((l > lo) & (l < hi)).all(-1)
            if not hid.all() or q.two: keep.append(q)
        n = len(s.quads) - len(keep); s.quads = keep; return n
    # the shadow of the body on itself
    def bake(s):
        n = np.ceil((s.hi - s.lo) / s.st).astype(int); g = np.zeros(n, np.float32)
        for _, Q, p, lo, hi in s.occ:
            c = np.array([Q @ np.array((x, y, z)) + p for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); a = np.clip(np.floor((c.min(0) - s.lo) / s.st).astype(int), 0, n - 1); b = np.clip(np.ceil((c.max(0) - s.lo) / s.st).astype(int) + 1, 1, n); I = np.stack(np.meshgrid(*[np.arange(a[i], b[i]) for i in range(3)], indexing="ij"), -1); l = (I * s.st + s.st / 2 + s.lo - p) @ Q
            g[a[0]:b[0], a[1]:b[1], a[2]:b[2]][((l > lo - .25) & (l < hi + .25)).all(-1)] = 1
        blur = lambda k: uniform_filter(uniform_filter(g, k), k); s.grid = [(blur(3), 1.6), (blur(5), 3.2), (blur(9), 6.5)]; return s
    def hidden(s, P, N):
        if s.grid is None: s.bake()
        o = 0
        for (g, off), w in zip(s.grid, (.5, .6, .55)): o = o + w * map_coordinates(g, ((P + N * off - s.lo) / s.st - .5).reshape(-1, 3).T, order=1, mode="constant").reshape(P.shape[:-1])
        return np.clip(o * 1.25 - .06, 0, 1)
    def light(s, c, q):
        o = s.hidden(q.P, q.N); k = .9 + .17 * q.N[..., 1] - .05 * q.N[..., 2]; return c * k[..., None] * (1 - o[..., None] * np.array((.60, .73, .71)))
    def paint(s):
        s.grid is None and s.bake()
        for q in s.quads:
            if q.tex is None and q.src is None: q.tex = q.f()
        for q in s.quads:
            if q.tex is None: l, a, b = q.src; l.tex = l.f() if l.tex is None else l.tex; q.tex = l.tex[::a, ::b]
        return s
    def twins(s, left="_l", right="_r", middle=()):
        """the right limb wears the paint of the left one, turned over: both lie once on the sheet, and the room goes into finer points"""
        M = np.array((-1., 1, 1)); mid = lambda q: q.o + (q.eu + q.ev) / 2; L = {}
        for q in s.quads:
            if q.bone.endswith(left): L.setdefault(q.bone[:-len(left)], []).append(q)
        for q in s.quads:
            if not q.bone.endswith(right): continue
            for l in L.get(q.bone[:-len(right)], ()):
                if np.abs(mid(l) * M - mid(q)).max() < .02 and abs(l.n * M @ q.n) > .999 and abs(np.linalg.norm(l.eu) - np.linalg.norm(q.eu)) < .02 and abs(np.linalg.norm(l.ev) - np.linalg.norm(q.ev)) < .02 and abs(unit(l.eu * M) @ unit(q.eu)) > .999: q.src = (l, 1 if l.eu * M @ q.eu > 0 else -1, 1 if l.ev * M @ q.ev > 0 else -1); break
        L = {}
        for q in middle:
            if mid(q)[0] > .05: L.setdefault((q.bone,) + tuple(np.round(mid(q)[1:]).astype(int)), []).append(q)
        for q in middle:                                                                     # the halves of the trunk as well
            if mid(q)[0] >= -.05 or q.src is not None: continue
            y, z = np.round(mid(q)[1:]).astype(int)
            for l in [l for dy in (-1, 0, 1) for dz in (-1, 0, 1) for l in L.get((q.bone, y + dy, z + dz), ())]:
                if np.abs(mid(l) * M - mid(q)).max() < .02 and abs(l.n * M @ q.n) > .999 and abs(np.linalg.norm(l.eu) - np.linalg.norm(q.eu)) < .02 and abs(np.linalg.norm(l.ev) - np.linalg.norm(q.ev)) < .02 and abs(unit(l.eu * M) @ unit(q.eu)) > .999: q.src = (l, 1 if l.eu * M @ q.eu > 0 else -1, 1 if l.ev * M @ q.ev > 0 else -1); break
        return s
    def few(s, n=128, skip=()):
        """as the old engines did: the whole body with so many colours and no more"""
        from PIL import Image
        Qs = [q for q in s.quads if q.bone not in skip]; ok = [~np.isnan(q.tex[..., 0]) for q in Qs]; A = np.concatenate([q.tex[k] for q, k in zip(Qs, ok)]).astype(np.uint8); w = 1024; pad = np.concatenate((A, np.zeros((-len(A) % w, 3), np.uint8))).reshape(-1, w, 3); B = np.asarray(Image.fromarray(pad).quantize(n, Image.Quantize.MAXCOVERAGE, kmeans=3, dither=Image.Dither.NONE).convert("RGB")).reshape(-1, 3)[:len(A)]; i = 0
        for q, k in zip(Qs, ok): m = int(k.sum()); q.tex[k] = B[i:i + m]; i += m
        return s
    def texels(s): return sum(q.tex.shape[0] * q.tex.shape[1] for q in s.quads)
# ---- the picture
def look(yaw, pitch):
    a, b = math.radians(yaw), math.radians(pitch); Y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); return X @ Y
GAMELIGHT = False                                                          # True: the pictures have the light of the game (fixed to the world) instead of a lamp beside the camera
def draw(im, zb, quads, bones, cam, cx, cy, sc, up=0.0):
    """into im (H, W, 3) and zb; light as the game: each face by where it looks"""
    L = np.array((-.4, .8, .5)); L = L / np.linalg.norm(L); H, W = zb.shape; T = {b: (cam @ R, cam @ (t + np.array((0, up, 0)))) for b, (R, t) in bones.items()}
    for q in quads:
        R, t = T[q.bone]; n = R @ q.n
        if n[2] <= .015:
            if not q.two: continue
            n = -n
        o = R @ q.o + t; a, b = R @ q.eu, R @ q.ev; ox, oy = cx + o[0] * sc, cy - o[1] * sc; ax, ay, bx, by = a[0] * sc, -a[1] * sc, b[0] * sc, -b[1] * sc; xs, ys = (ox, ox + ax, ox + bx, ox + ax + bx), (oy, oy + ay, oy + by, oy + ay + by); x0, x1, y0, y1 = max(0, int(min(xs))), min(W, int(max(xs)) + 2), max(0, int(min(ys))), min(H, int(max(ys)) + 2); E = ax * by - ay * bx
        if x0 >= x1 or y0 >= y1 or abs(E) < 1e-6: continue
        X = np.arange(x0, x1) + .5 - ox; Y = (np.arange(y0, y1) + .5 - oy)[:, None]; u = (X * by - Y * bx) / E; v = (Y * ax - X * ay) / E; d = o[2] * sc + u * a[2] * sc + v * b[2] * sc; k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1); zz = zb[y0:y1, x0:x1]; k &= d > zz
        if not k.any(): continue
        ni, nj = q.tex.shape[:2]; col = q.tex[(u[k] * ni).astype(int), (v[k] * nj).astype(int)]; ok = ~np.isnan(col[:, 0]); k[k] = ok; zz[k] = d[k]; im[y0:y1, x0:x1][k] = col[ok] * ((.62 + .44 * max(0.0, float(n @ L))) if not GAMELIGHT else .725 + .275 * (R @ q.n @ cam)[1] - .1 * (R @ q.n @ cam)[0] ** 2 + .1 * (R @ q.n @ cam)[2] ** 2)
def seen(quads, bones, views, sc=7.0, N=620):
    """how many points of each face are ever visible, the best of all `bones` (poses) and `views` (yaw, pitch). What stays at 0 can be left out of the model"""
    best = np.zeros(len(quads), int)
    for T in bones:
        mid = np.mean([T[q.bone][0] @ q.o + T[q.bone][1] for q in quads[::9]], 0)
        for yaw, pitch in views:
            cam = look(yaw, pitch); ids = np.full((N, N), -1, int); zb = np.full((N, N), -1e9, np.float32); c = cam @ mid; cx, cy = N / 2 - c[0] * sc, N / 2 + c[1] * sc
            for i, q in enumerate(quads):
                R, t = T[q.bone]; Rc = cam @ R; n = Rc @ q.n
                if n[2] <= .0 and not q.two: continue
                o = Rc @ q.o + cam @ t; a, b = Rc @ q.eu, Rc @ q.ev; ox, oy = cx + o[0] * sc, cy - o[1] * sc; ax, ay, bx, by = a[0] * sc, -a[1] * sc, b[0] * sc, -b[1] * sc; E = ax * by - ay * bx
                if abs(E) < 1e-6: continue
                x0, x1 = int(max(0, ox + min(0, ax, bx, ax + bx))), int(min(N, ox + max(0, ax, bx, ax + bx) + 2)); y0, y1 = int(max(0, oy + min(0, ay, by, ay + by))), int(min(N, oy + max(0, ay, by, ay + by) + 2))
                if x0 >= x1 or y0 >= y1: continue
                X = np.arange(x0, x1) + .5 - ox; Y = (np.arange(y0, y1) + .5 - oy)[:, None]; u = (X * by - Y * bx) / E; v = (Y * ax - X * ay) / E; d = o[2] + u * a[2] + v * b[2]; k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1) & (d > zb[y0:y1, x0:x1])
                if q.tex is not None and k.any(): ni, nj = q.tex.shape[:2]; k &= ~np.isnan(q.tex[np.clip((u * ni).astype(int), 0, ni - 1), np.clip((v * nj).astype(int), 0, nj - 1), 0])
                zb[y0:y1, x0:x1][k] = d[k]; ids[y0:y1, x0:x1][k] = i
            best = np.maximum(best, np.bincount(ids[ids >= 0], minlength=len(quads)))
    return best
def shadow(quads, bones, size=60, step=1.0):
    """where the body stands between the sky and the ground"""
    n = int(2 * size / step); g = np.zeros((n, n), np.float32); A = np.array([(q.o, q.eu, q.ev) for q in quads], float); names = {b: i for i, b in enumerate(bones)}; ix = np.array([names[q.bone] for q in quads]); R = np.array([bones[b][0] for b in names], float)[ix]; t = np.array([bones[b][1] for b in names], float)[ix]; A = np.einsum("nij,nkj->nki", R, A); A[:, 0] += t
    p = np.concatenate([A[:, 0] + A[:, 1] * u + A[:, 2] * v for u in (.2, .5, .8) for v in (.2, .5, .8)]); i, j = ((p[:, 0] + size) / step).astype(int), ((p[:, 2] + size) / step).astype(int); k = (i >= 0) & (i < n) & (j >= 0) & (j < n); np.maximum.at(g, (i[k], j[k]), (1 - np.minimum(.75, np.maximum(0, p[k, 1]) / 60)).astype(np.float32))
    return gaussian_filter(g, 1.6 / step)
def scene(quads, bones, yaw=142, pitch=8, sc=6, W=600, H=560, at=(0, 24, 0), floor=None, ss=2, sky=(92, 88, 90), more=(), fog=(58, 34)):
    """one picture. at: what the camera looks at; floor: f(x, z) -> colours of the ground, or None"""
    w, h, k = W * ss, H * ss, sc * ss; cam = look(yaw, pitch); im = np.empty((h, w, 3), np.float32); im[:] = sky; zb = np.full((h, w), -1e9, np.float32); c = cam @ np.array(at, float); cx, cy = w / 2 - c[0] * k, h / 2 + c[1] * k
    if floor is not None and pitch > 0:
        X, Y = np.meshgrid((np.arange(w) + .5 - cx) / k, -(np.arange(h) + .5 - cy) / k); inv = cam.T; d = inv @ np.array((0, 0, 1.)); p0 = X[..., None] * inv[:, 0] + Y[..., None] * inv[:, 1]; t = -p0[..., 1] / d[1]; G = p0 + t[..., None] * d; r = np.hypot(G[..., 0], G[..., 2]); col = floor(G[..., 0], G[..., 2]); sh = shadow(quads, bones); n = len(sh); i, j = np.clip((G[..., 0] + 60).astype(int), 0, n - 1), np.clip((G[..., 2] + 60).astype(int), 0, n - 1)
        col = col * (1 - .6 * sh[i, j])[..., None]; f = np.clip((r - fog[0]) / fog[1], 0, 1)[..., None]; im[:] = col * (1 - f) + im * f; zb[:] = t * k - .5
    draw(im, zb, quads, bones, cam, cx, cy, k)
    for qs, bs in more: draw(im, zb, qs, bs, cam, cx, cy, k)
    im = im.reshape(H, ss, W, ss, 3).mean((1, 3)); return np.clip(im, 0, 255).astype(np.uint8)
