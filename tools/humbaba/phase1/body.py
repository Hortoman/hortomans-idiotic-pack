"""What every new Humbaba is made of: tubes that bend, paint that knows where it is on the limb, and shadow baked into the paint.
Boxes are few and overlap; the roundness, the tendons and the ribs are painted. Same joints as ../humbaba.py, so ../rig.py moves it."""
import sys, math
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np
from scipy.ndimage import uniform_filter, map_coordinates
from scipy.interpolate import PchipInterpolator
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / "remodel"))
from paint import *
# ---- noise and colour
def smooth(p, k, seed=0):
    """soft noise 0..1 in space, features k units wide"""
    X = p / k; I_ = np.floor(X); f = X - I_; f = f * f * (3 - 2 * f); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = np.mod(np.sin((I_[..., 0] + a) * 127.1 + (I_[..., 1] + b) * 311.7 + (I_[..., 2] + c) * 74.7 + seed * 19.19) * 43758.5453, 1)
                out = out + h * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return out
def shade(R, t):
    """tones run into one another"""
    t = np.clip(t, 0, .999) * (len(R) - 1); i = np.floor(t).astype(int); f = (t - i)[..., None]; return R[i] * (1 - f) + R[i + 1] * f
def over(c, col, a): a = np.clip(a, 0, 1)[..., None]; return c * (1 - a) + np.array(col, float) * a
bump = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
wrap = lambda a: (a + np.pi) % (2 * np.pi) - np.pi
def along_noise(q, k, stretch, seed=0):
    """noise drawn out along the limb: hair, fibres, streaks"""
    return smooth(np.stack((np.cos(q.th) * q.W / 2, q.s / stretch, np.sin(q.th) * q.W / 2), -1), k, seed)
# ---- the beast
def euler(Q): return (math.degrees(math.atan2(Q[2, 1], Q[2, 2])), math.degrees(math.asin(np.clip(-Q[2, 0], -1, 1))), math.degrees(math.atan2(Q[1, 0], Q[0, 0])))
def section(w, d, six=4.4):
    """how a slice is rounded: thick and round, six sides out of three slabs; flat and thick, three steps; middling, two; thin, one"""
    big, r_ = max(w, d), max(w, d) / min(w, d)
    if big >= six and r_ < 1.3: g = lambda a: 1 / math.hypot(math.cos(a) / w, math.sin(a) / d); return tuple((phi, g(math.radians(phi)), .577 * g(math.radians(phi + 90)), e) for phi, e in ((0, 0), (60, -.05), (120, -.1)))
    if big >= 4.0: return ((0, w, d * .44, 0), (0, w * .8, d * .74, -.05), (0, w * .48, d, -.1))
    if big >= 2.1: return ((0, w, d * .7, 0), (0, w * .7, d, -.06))
    return ((0, w, d, 0),)
class Beast:
    def __init__(s, name, fine=False): s.name, s.m, s.n, s.occ, s.grid, s.fine = name, M(name, 2), 0, [], None, fine
    def count(s): return sum(len(c) for _, _, c in s.m.b.values())
    def texels(s): return sum(2 * (max(1, round(a * r_)) * max(1, round(b * r_))) for _, _, cs in s.m.b.values() for c in cs for r_ in (getattr(c[2], "res", 1),) for a, b in ((c[1][0], c[1][1]), (c[1][0], c[1][2]), (c[1][1], c[1][2])))
    def _seg(s, part, p, q, w, d, F, mat, s0, L_all, e0, e1, cross, solid_, res):
        v = q - p; L = float(np.linalg.norm(v)); u = v / L; F = F - u * (F @ u); F /= np.linalg.norm(F); S = np.cross(u, F); S = S if S[0] >= 0 else -S
        Y = -u; X = S; Zc = np.cross(X, Y); Q = np.stack((X, Y, Zc), 1); zf = float(Zc @ F)
        s.n += 1; seed = s.n; bones = {}
        if not s.fine: shapes = ((0, w, d * .66, 0), (0, w * .66, d, -.06)) if cross else ((0, w, d, 0),)
        else: shapes = section(w, d, 2.0 if cross == "six" else 4.4) if cross is not False else ((0, w, d, 0),)
        for phi, w_, d_, e in shapes:
            cp, sp = math.cos(math.radians(phi)), math.sin(math.radians(phi)); T = np.array(((cp, 0, sp), (0, 1, 0), (-sp, 0, cp))); Qs = Q @ T
            lo = np.array((-w_ / 2, -(L + e1 + e), -d_ / 2)); size = np.array((w_, L + e0 + e1 + 2 * e, d_)); half = size / 2; mid = lo + half
            def f(x, y, z, half=half, mid=mid, T=T):
                l = np.stack(np.broadcast_arrays(x, y, z), -1) - p; k = np.abs((l - mid) / half); ax = int(np.argmax([k[..., i].min() for i in range(3)])); sg = np.sign((l - mid)[..., ax].flat[0]); l = l @ T.T; fn = T[:, ax] * sg
                if ax == 1: N = np.zeros(l.shape); N[..., 1] = sg
                else: N = np.stack((l[..., 0] / w ** 2, 0 * l[..., 0], l[..., 2] / d ** 2), -1); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; N = N * .75 + fn * .4; N /= np.linalg.norm(N, axis=-1, keepdims=True)
                P = l @ Q.T + p; al = s0 - l[..., 1]
                g = NS(P=P, N=N @ Q.T, s=al, v=np.clip(al / L_all, 0, 1), L=L_all, th=np.arctan2(l[..., 0] / w, l[..., 2] * zf / d), W=(w + d) / 2, l=l, seed=seed, end=ax == 1, u=-l[..., 1] / L)
                c = mat(g)
                if not getattr(mat, "raw", False): c = s.light(c, g)
                return np.clip(c, 0, 255)
            bones.setdefault(phi, (Qs, []))[1].append([lo + p, size, Paint(f, res or getattr(mat, "res", 2.5)), {}])
        for phi, (Qs, cubes) in bones.items(): s.m.bone(f"{part}.{s.n}" + (f".{phi}" if phi else ""), None, tuple(p), cubes, euler(Qs))
        if solid_: s.occ.append((Q, p, np.array((-w / 2, -(L + e1), -d / 2)), np.array((w / 2, e0, d / 2))))
    def tube(s, part, pts, W, mat, D_=None, n=None, F=(0, 0, -1), cross=False, solid=True, res=None, curve=True, gap=.12, skip=(), swell=0, one=False, k=1.0, round_=False):
        """a bending limb: pts and widths W (and depths D_) are given at the joints, n boxes are laid along the curve; F says where its front is"""
        pts = np.array(pts, float); K = len(pts); W = np.full(K, W, float) if np.isscalar(W) else np.array(W, float); D_ = W if D_ is None else np.full(K, D_, float) if np.isscalar(D_) else np.array(D_, float)
        F = np.array(F, float); F = np.tile(F, (K, 1)) if F.ndim == 1 else F; n = n or K - 1
        a = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))))
        if len(W) != K: W = np.interp(np.linspace(0, 1, K), np.linspace(0, 1, len(W)), W); 
        t = np.linspace(0, a[-1], n + 1)
        if K > 2 and curve: P = PchipInterpolator(a, pts)(t) if curve == "tight" else self_curve(a, pts, t)
        else: P = np.stack([np.interp(t, a, pts[:, i]) for i in range(3)], 1)
        P[0], P[-1] = pts[0], pts[-1]; b = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1)))); tm = (t[1:] + t[:-1]) / 2
        w, d = np.interp(tm, a, W), np.interp(tm, a, D_); f = np.stack([np.interp(tm, a, F[:, i]) for i in range(3)], 1); dirs = np.diff(P, axis=0); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        if s.fine and not getattr(mat, "plain", False):
            q = np.linspace(0, a[-1], 241); C_ = self_curve(a, pts, q) if K > 2 and curve else np.stack([np.interp(q, a, pts[:, i]) for i in range(3)], 1); C_[0], C_[-1] = pts[0], pts[-1]
            pw = PchipInterpolator(a, W)(q) if K > 2 else np.interp(q, a, W); pd = PchipInterpolator(a, D_)(q) if K > 2 else np.interp(q, a, D_); u_ = np.diff(C_, axis=0); u_ /= np.linalg.norm(u_, axis=1, keepdims=True); m_ = np.maximum(pw, pd)
            lim = np.interp(m_[1:-1], (1.2, 2.4, 5, 9), (40, 27, 22, 19)) * s.fine * k; turn = np.degrees(np.arccos(np.clip((u_[1:] * u_[:-1]).sum(1), -1, 1))) / lim; grow = np.maximum(np.abs(np.diff(np.log(np.maximum(pw, 1.0)))), np.abs(np.diff(np.log(np.maximum(pd, 1.0)))))[1:] / np.interp(m_[1:-1], (1.2, 2.4, 5), (.5, .24, .16)) / s.fine / k
            cost = np.concatenate(([0], np.cumsum(np.sqrt(turn ** 2 + grow ** 2) + .5 / 240), )); cost = np.concatenate((cost, [cost[-1]])); cost += np.linspace(0, 1e-3, 241); n = max(1, math.ceil(cost[-1] - .25)); b_ = np.interp(np.linspace(0, cost[-1], n + 1), cost, q)
            b_ = .8 * b_ + .2 * np.linspace(0, a[-1], n + 1); P = np.stack([np.interp(b_, q, C_[:, i]) for i in range(3)], 1); tm = (b_[1:] + b_[:-1]) / 2; w, d = np.interp(tm, q, pw), np.interp(tm, q, pd); b = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
            f = np.stack([np.interp(tm, a, F[:, i]) for i in range(3)], 1); dirs = np.diff(P, axis=0); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True); cross = False if one else ("six" if round_ else True); swell = 0
        def ext(i, j):
            """how far two boxes must reach into each other to close the bend"""
            if not 0 <= j < n: return gap
            c = np.clip(dirs[i] @ dirs[j], -1, 1); return gap + min(.32 * min(w[i], d[i]), .42 * max(w[i], d[i]) * math.tan(math.acos(c) / 2))
        cr = cross if isinstance(cross, (list, tuple)) else [cross] * n
        if swell: k_ = 1 + swell * (-1.0) ** np.arange(n); w, d = w * k_, d * k_
        for i in range(n):
            if i in skip: continue
            s._seg(part, P[i], P[i + 1], w[i], d[i], f[i], mat, b[i], b[-1], ext(i, i - 1), ext(i, i + 1), cr[i % len(cr)], solid, res)
        return P
    # shadow: how much of the body stands round a point
    G0, G1, GS = np.array((-46, -4, -46.)), np.array((46, 80, 40.)), .8
    def bake(s):
        n = np.ceil((s.G1 - s.G0) / s.GS).astype(int); g = np.zeros(n, np.float32)
        for Q, p, lo, hi in s.occ:
            cs = np.array([Q @ np.array((x, y, z)) + p for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); a = np.clip(np.floor((cs.min(0) - s.G0) / s.GS).astype(int), 0, n - 1); b = np.clip(np.ceil((cs.max(0) - s.G0) / s.GS).astype(int) + 1, 1, n)
            I_ = np.stack(np.meshgrid(*[np.arange(a[i], b[i]) for i in range(3)], indexing="ij"), -1); l = (I_ * s.GS + s.GS / 2 + s.G0 - p) @ Q; ok = ((l > lo - .3) & (l < hi + .3)).all(-1); g[a[0]:b[0], a[1]:b[1], a[2]:b[2]][ok] = 1
        blur = lambda k: uniform_filter(uniform_filter(g, k), k); s.grid = [(blur(3), 1.5), (blur(5), 3.2), (blur(9), 6.5)]
    def hidden_(s, P, N):
        if s.grid is None: s.bake()
        o = 0
        for (g, off), w in zip(s.grid, (.5, .6, .55)): o = o + w * map_coordinates(g, ((P + N * off - s.G0) / s.GS - .5).reshape(-1, 3).T, order=1, mode="constant").reshape(P.shape[:-1])
        return np.clip(o * 1.25 - .06, 0, 1)
    def light(s, c, g):
        o = s.hidden_(g.P, g.N) * (.5 if g.end else 1); k = .9 + .17 * g.N[..., 1] - .05 * g.N[..., 2]
        return c * k[..., None] * (1 - o[..., None] * np.array((.62, .76, .74)))
    def items(s, P={}): return D.items(s.m, P)
def wind(pts, r, turns, n, start=0., grow=0.):
    """a path wound round a limb: pts its axis, r how far out"""
    pts = np.array(pts, float); a = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))); o = []
    for t in np.linspace(0, 1, n + 1):
        P = np.array([np.interp(t * a[-1], a, pts[:, i]) for i in range(3)]); k = min(np.searchsorted(a, t * a[-1], "right") - 1, len(pts) - 2); u = (pts[k + 1] - pts[k]) / (a[k + 1] - a[k])
        e = np.cross(u, (0, 0, 1.) if abs(u[2]) < .8 else (1., 0, 0)); e /= np.linalg.norm(e); g = np.cross(u, e); q = start + t * turns * 2 * np.pi; o.append(P + (e * np.cos(q) + g * np.sin(q)) * (r + grow * t))
    return o
def self_curve(a, pts, t):
    """Catmull-Rom through the joints"""
    T = np.empty_like(pts); T[1:-1] = (pts[2:] - pts[:-2]) / (a[2:] - a[:-2])[:, None]; T[0] = (pts[1] - pts[0]) / (a[1] - a[0]); T[-1] = (pts[-1] - pts[-2]) / (a[-1] - a[-2]); i = np.clip(np.searchsorted(a, t, "right") - 1, 0, len(a) - 2); h = (a[i + 1] - a[i])[:, None]; u = ((t - a[i])[:, None]) / h
    return (2 * u ** 3 - 3 * u ** 2 + 1) * pts[i] + (u ** 3 - 2 * u ** 2 + u) * h * T[i] + (-2 * u ** 3 + 3 * u ** 2) * pts[i + 1] + (u ** 3 - u ** 2) * h * T[i + 1]
# ---- paint
VEINS = [1.0]   # 0: no veins, the calm paint of the finished body
SKIN_ = hexs("2b1f1b", "54443a", "7d6e5e", "a2947e", "c2b69c", "ddd3b8"); GUT_ = hexs("3a1118", "652830", "8f474a", "b16a64", "cb8e80", "e2b8a2")
MEAT = hexs("2c0509", "560c12", "84191d", "a92c2b", "c44f45"); BONE_ = hexs("5d4c35", "8f7d5e", "bda985", "dccdab", "f1e7cd"); HORN_ = hexs("0f0b0a", "231a15", "3b2d23", "5a4734", "82694c", "a88f6c")
GOLD_ = hexs("5b3b0a", "93670f", "c9962a", "ecc552", "ffe794"); STEEL_ = hexs("17141a", "2f2a33", "514b57", "7f7987", "b1acb8"); GRIP_ = hexs("1d0c08", "3a1a10", "5f2c1b", "834329")
def mat(f, res=2.5, raw=False, plain=False): f.res, f.raw, f.plain = res, raw, plain; return f
def skin(form=None, tone=.62, soot=None, flush=None, blood=0., grime=True, bruise=.5, vein=.4, R=SKIN_):
    vein, calm = vein * VEINS[0], VEINS[0]
    """thin dead skin. form(q) says where the body under it swells and sinks; flush(q) where it is raw"""
    def f(q):
        t = tone + (smooth(q.P, 7) - .5) * .2 + (along_noise(q, 1.5, 4, 1) - .5) * .13 + (smooth(q.P, .8, 2) - .5) * (.03 + .04 * calm)
        if form is not None: t = t + form(q)
        c = shade(R, t); c = over(c, (92, 78, 48), (smooth(q.P, 8, 15) - .5) * 1.1); c = over(c, (88, 58, 78), (smooth(q.P, 5, 3) - .56) * 3 * bruise); c = over(c, (78, 92, 104), (np.abs(smooth(q.P, 4.4, 4) - .5) < .014) * vein)
        if flush is not None: c = over(c, (142, 54, 46), flush(q) * (.15 + .75 * smooth(q.P, 1.8, 5)))
        if soot is not None: c = over(c, (50, 37, 33), np.clip(soot(q) * (.72 + .5 * smooth(q.P, 2.6, 16)), 0, .86))
        if grime: g_ = np.clip((13 - q.P[..., 1]) / 13, 0, 1) * (.35 + .75 * smooth(q.P, 2.4, 6)); c = over(c, (52, 36, 30), g_ * .8)
        if blood: c = over(c, (96, 12, 14), np.clip((along_noise(q, 1.1, 8, 7) - .62 + .25 * (q.v - .7)) * 7, 0, .85) * blood)
        return c
    return mat(f)
def sinew(n=3, amt=.13, a=.0, b=1., bone=.16, bone_at=np.pi, lines=.12):
    """cords under the skin, running along the limb, and the edge of the bone behind"""
    def f(q):
        env = np.clip((q.v - a) / .18, 0, 1) * np.clip((b - q.v) / .18, 0, 1); w = np.cos(n * (q.th + .35 * np.sin(q.v * 4.2)) + 1.2 * (smooth(q.P, 6, 9) - .5))
        return env * (amt * w - lines * (w < -.86)) + bone * bump(wrap(q.th - bone_at), 0, .4) - .1 * bump(np.abs(wrap(q.th - bone_at)), .85, .3) * (bone > 0)
    return f
def folds(at, wide=.05, k=7, amt=.16):
    """creases of a joint, across the limb"""
    return lambda q: amt * bump(q.v, at, wide * 2) * np.sign(np.sin(q.s * k + 1.5 * smooth(q.P, 2, 13)))
def gut(tone=.62, ring=1.15, wet=1., R=GUT_, dark=0.):
    calm = VEINS[0]
    """bowel: swollen between its rings, blue veins, wet on top"""
    def f(q):
        per = ring * q.W; ph = q.s / per + .07 * np.sin(q.th * 2) + .12 * np.sin(q.s * .37); x = np.mod(ph, 1); swell = np.sin(np.pi * x) ** .55
        t = tone - .27 * np.exp(-(np.minimum(x, 1 - x) / .13) ** 2) - .2 * (1 - swell) + (smooth(q.P, 4, 22) - .5) * .16 + .12 * q.N[..., 1] - dark; c = shade(R, t)
        c = over(c, (122, 38, 52), (np.abs(smooth(q.P, 3.2, 23) - .5) < .02) * .4 * calm); hi = np.clip(q.N @ np.array((-.33, .8, -.5)) - .72, 0, 1) * 4 * swell * 1
        return over(c, (255, 232, 220), hi * .62 * wet)
    return mat(f)
def meat(tone=.5, wet=.6, torn=0.):
    def f(q):
        fib = along_noise(q, .7, 7, 31); t = tone + (fib - .5) * .75 + (smooth(q.P, 3, 32) - .5) * .3; c = shade(MEAT, t); c = over(c, (222, 168, 150), (np.abs(along_noise(q, 1.5, 9, 33) - .5) < .03) * .6)
        c = over(c, (255, 214, 200), (smooth(q.P, .9, 34) > .76) * .4 * wet)
        return put(c, along_noise(q, .9, 5, 35) < torn, NOT) if torn else c
    return mat(f)
def bone(dirty=.5):
    def f(q):
        t = .64 + (smooth(q.P, 2.2, 41) - .5) * .4 + (along_noise(q, .8, 6, 42) - .5) * .2; c = shade(BONE_, t); return over(c, (104, 22, 18), np.clip((smooth(q.P, 1.9, 43) - .55) * 3, 0, .8) * dirty)
    return mat(f)
def horn_mat(turn=1.55, tip=.72):
    """an antelope's: raised rings that wind round, bare and pale at the tip"""
    def f(q):
        x = np.mod(q.s / turn + q.th / (2 * np.pi) + .25 * smooth(q.P, 2, 51), 1); ridged = np.clip((tip + .12 - q.v) / .2, 0, 1); t = .46 + ridged * np.where(x < .25, -.26, np.where(x < .6, .16, .02)) + (along_noise(q, .6, 5, 52) - .5) * .22 + .3 * np.clip((q.v - .55) / .45, 0, 1); return shade(HORN_, t)
    return mat(f)
def tooth(): return mat(plain=True, res=3, f=lambda q: over(shade(BONE_, .42 + .55 * np.clip(q.v * 1.5, 0, 1) + (along_noise(q, .5, 5, 61) - .5) * .25), (92, 24, 20), np.clip(.55 - q.v * 2.2, 0, 1)))
def claw(): return mat(lambda q: shade(HORN_, .1 + .75 * q.v ** 1.4 + (along_noise(q, .5, 5, 62) - .5) * .3))
def metal(R, scratch=.3): return mat(plain=True, f=lambda q: shade(R, .5 + .32 * q.N[..., 1] + (smooth(q.P, 1.1, 71) - .5) * scratch + .25 * (smooth(q.P, .6, 72) > .74)))
def gumflesh(): return mat(lambda q: over(shade(hexs("23060b", "45101a", "6d202b", "98414a", "bd6f70"), .55 + (along_noise(q, .8, 2, 63) - .5) * .4 + .16 * np.cos(q.s * 3.4)), (255, 206, 200), (smooth(q.P, .8, 64) > .74) * .45), 3)
def void(): return mat(lambda q: shade(hexs("080304", "170608", "2a0b0e"), .4 + (smooth(q.P, 1.5, 65) - .5)), raw=True, plain=True)
def web(torn=.42, R=MEAT, tone=.55, edge=True, stretch=5, k=1.1):
    """skin or flesh pulled into threads: holes where it gave way, more of them towards the far end"""
    def f(q):
        h = smooth(np.stack((q.l[..., 0] * 1.1 + q.l[..., 2] * 1.1, q.s / stretch, 0 * q.s + q.seed), -1), k, 81); c = shade(R, tone + (h - .5) * .7 + (smooth(q.P, 2.5, 82) - .5) * .25 - .2 * q.v)
        return put(c, h < torn * (.35 + 1.1 * q.v if edge else 1), NOT)
    return mat(f, 3)
def pale_eye(size, pupil=.3):
    """a round eye cut out of one flat box: sour yellow, a burnt rim, a small dead pupil"""
    def f(q):
        x, y = q.l[..., 0], q.l[..., 1] + size / 2; r_ = np.maximum(np.hypot(x, y), .92 * np.maximum(abs(x), abs(y))) / (size / 2); c = shade(hexs("8c3a14", "d99a2c", "f4dc7c", "fff6c8"), 1.15 - .95 * r_ ** 2)
        c = put(c, np.maximum(np.abs(x) * 1.25, np.abs(y) * .85) / (size / 2) < pupil, np.array((8, 2, 2.))); return put(c, r_ > 1.03, NOT)
    return mat(f, 5, True, True)
