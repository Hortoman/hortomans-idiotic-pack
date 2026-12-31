"""The pale hydra, one body for every phase. python3 hydra.py -> pictures/hydra_<n>.jpg and a check in words.
New here: one cut from nape to tail, painted whole (`Section`), closed behind, so that each half can live alone; teeth of bone by one rule (`reach`), the same on both sides; one skin over head and body (`marry`);
`pose` bends each half its own way; `Leg` finds elbow and wrist for a foot, so that every limb can be asked to carry the beast."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
import unborn as U, misborn as M, body as BD, head as H, anatomy as A, grin as G
from head import fb, vn, vein, sm, mix, ramp, FT, HERE
from body import man, heads
from misborn import view, lift
from scipy.ndimage import gaussian_filter as blur
LINE = M.B["D"]["line"]; ROWL = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(LINE)[:, :2], axis=0).T))]
def straight(line):
    """the neck laid out before it is painted: an S folds paint together, and whatever pose comes later would show it as streaks"""
    L = [list(l) for l in line]; an = math.atan2(L[8][1] - L[9][1], L[9][0] - L[8][0]); z, y = L[8][:2]
    for i in range(7, -1, -1): d = ROWL[i+1] - ROWL[i]; an += (.30 - an) * .5; z -= d * math.cos(an); y += d * math.sin(an); L[i][0], L[i][1] = z, y
    return L
class Section:
    """the whole animal cut lengthwise, laid out straight: along (a) and height over the middle line (h). odd: which bones this half has kept"""
    K = 7
    def __init__(s, w, odd):
        old = A.K, A.Z0, A.Z1, A.Y0, A.Y1; A.K, A.Z0, A.Z1, A.Y0, A.Y1 = s.K, -4., w.len + 4, -34., 20.; s.box = A.K, A.Z0, A.Y0
        try: s.pic = s.draw(w, odd)
        finally: A.K, A.Z0, A.Z1, A.Y0, A.Y1 = old
    def at(s, a, h):
        K, Z0, Y0 = s.box; c, hh, w, al = s.pic; q = [np.clip((h - Y0) * K - .5, 0, c.shape[0] - 1), np.clip((a - Z0) * K - .5, 0, c.shape[1] - 1)]; f = lambda m: H.map_coordinates(m, q, order=1); o = np.stack([f(c[..., i]) for i in range(3)], -1); o[f(al.astype(np.float32)) < .5] = np.nan; return o, f(hh) * 1.7, f(w)
    def draw(s, w, odd):
        C = A.Canvas(); L = C.lay; a = np.linspace(0, w.len - .5, 160); Z = w.at(a); hu, hd = Z[:, 3], Z[:, 4]; up = lambda x: np.interp(x, a, hu); dn = lambda x: np.interp(x, a, hd); band = lambda f, g, a0, a1, n=70: (lambda q: np.r_[np.stack((q, f(q)), 1), np.stack((q, g(q)), 1)[::-1]])(np.linspace(a0, a1, n)); F = A.fibres
        body = L(band(up, lambda x: -dn(x), 0, w.len - .5, 160), F(.05, .46, 2.0), .3, soft=False); kw = dict(only=body); c0, c1, end = w.c0, w.c1, w.len
        # muscle in long bellies, each going over into tendon
        for i, x in enumerate(np.arange(2, end - 14, 21)): L([(x, up(x) * .92), (x + 13, up(x + 13) * .90), (x + 30, w.spine(x + 30) + 3.4), (x + 17, w.spine(x + 17) + 3.0)], F(-.26, .50, 1.3, sinew=.24), .6, **kw)
        for i, x in enumerate(np.arange(0, c0 - 20, 27)): L([(x, w.spine(x) - 4), (x + 16, w.spine(x + 16) - 3.4), (x + 36, w.spine(x + 36) - 5.2), (x + 18, w.spine(x + 18) - 7.4)], F(-.05, .44, 1.2, sinew=.22), .6, **kw)
        for x in np.arange(w.c1 + 6, end - 26, 15): L([(x, -dn(x) * .22), (x + 14, -dn(x + 14) * .16), (x + 25, -dn(x + 25) * .60), (x + 9, -dn(x + 9) * .74)], F(-.35, .52, 1.4, sinew=.26), .7, **kw)
        # the band that carries the neck, sheets of it down to every spine
        for x in np.arange(8, c0 - 8, 7.0): L([(x, up(x) - 2.4), (x + 3.4, w.spine(x) + 4.4)], A.rope(-1.0), .4, width=[1.5, .6], shade=.35, **kw)
        L([(x, up(x) - 2.0) for x in np.linspace(1, c1 + 6, 16)], A.rope(-.05), .9, width=[1.7] * 3 + [2.2] * 3 + [1.4] * 3, rim=(120, 92, 60), **kw)
        # cord in its canal, then the bones
        L([(x, w.spine(x) + 3.05 * w.size(x)) for x in np.linspace(0, end - 24, 34)], A.cave, 0, width=[3.0, 3.0, 2.8, 1.6], **kw); L([(x, w.spine(x) + 3.05 * w.size(x)) for x in np.linspace(0, end - 26, 34)], A.cord, .9, width=[1.8, 1.8, 1.6, .8], rim=(150, 104, 92), rw=.12, wet=1.5, **kw)
        for i, x in enumerate(w.bones):
            z, y, r = w.size(x), w.spine(x), w.STEP / 2; m = A.spongy if i % 2 == odd else A.hollow; e = r - .55
            L([(x - e, y + 1.0 * z), (x, y + 1.35 * z), (x + e, y + 1.0 * z), (x + e + .3, y - .8 * z), (x + e, y - 2.2 * z), (x, y - 1.8 * z), (x - e, y - 2.2 * z), (x - e + .3, y - .8 * z)], m, .8, rim=(222, 202, 168), rw=.36, **kw); L([(x + r, y + .8 * z), (x + r, y - 2.0 * z)], A.gristle, .7, width=1.0, **kw)
            t = min(4.2, max(1.2, up(x) - y - 6.4 * z)) * 1.0; L([(x - 1.8, y + 4.8 * z), (x + 1.4, y + 4.8 * z), (x + 3.0, y + 4.8 * z + t), (x + .4, y + 5.2 * z + t)], A.spongy, .6, rim=(222, 202, 168), rw=.3, **kw)
        # neck: gullet and windpipe, both open into the chest
        g = lambda k: (lambda x: -dn(x) * k); L([(x, g(.50)(x)) for x in np.linspace(0, c0 + 8, 14)], A.lining(.46), .7, width=[2.4, 2.4, 3.4], rim=(120, 52, 48), **kw); L([(x, g(.50)(x)) for x in np.linspace(0, c0 + 8, 14)], A.cave, 0, width=[.6, .6, 1.8], **kw)
        L([(x, g(.77)(x)) for x in np.linspace(0, c0 + 8, 14)], A.lining(.5), .2, width=[4.6, 4.6, 6.0], **kw)
        for x in np.arange(1.4, c0 + 6, 2.7): k = 1.95 + .5 * (x / c0) ** 3; [L([(x - .75, g(.77)(x) + b * k + .5), (x + .75, g(.77)(x) + b * k + .5), (x + .75, g(.77)(x) + b * k - .5), (x - .75, g(.77)(x) + b * k - .5)], A.gristle, .8, **kw) for b in (1, -1)]
        L([(x, g(.77)(x)) for x in np.linspace(0, c0 + 8, 14)], A.cave, 0, width=[2.9, 2.9, 4.0], **kw)
        for k, m, ww in ((.34, A.pulp, .9), (.93, A.pulp, .7), (.28, A.sheath, .6)): L([(x, g(k)(x)) for x in np.linspace(0, c0 + 4, 14)], m, .8, width=ww, rim=(96, 40, 38), rw=.1, **kw)
        # hips: the seat bone and what is left of the bowel's end
        x = c1 + 17; L([(x - 9, -3.5), (x, -2.0), (x + 9, -4.6), (x + 5, -9.6), (x - 5, -10.4)], A.spongy, .8, rim=(224, 206, 172), rw=.5, **kw)
        # hide and fat all round; round the hollow of the chest a lip of its own
        L(band(up, lambda x: up(x) - 1.9, 0, end - 1), A.fatty, .5, soft=False, **kw); L(band(up, lambda x: up(x) - .85, 0, end - 1), A.hide, .4, soft=False, **kw); L(band(lambda x: 2.4 - dn(x), lambda x: -dn(x), 0, end - 1), A.fatty, .5, soft=False, **kw); L(band(lambda x: 1.0 - dn(x), lambda x: -dn(x), 0, end - 1), A.hide, .4, soft=False, **kw)
        c, h, wt, al = A.finish(C, 5 + odd); q = np.linspace(c0 - 10, c1 + 1, 60); hole = C.mask(np.r_[np.stack((q, w.roof(q)), 1), np.stack((q, w.floor(q)), 1)[::-1]]); from scipy.ndimage import distance_transform_edt as edt; d = edt(~hole) / s.K; lip = sm(d, 2.3, .5) * (~hole); lc = ramp([(70, 20, 22), (128, 58, 54), (182, 118, 104), (214, 176, 152)], .50 + .9 * (fb(C.P, 1.8, 977, 3) - .5) + .3 * np.sin(np.clip(d, 0, 2.3) / 2.3 * np.pi)); c = c * (1 - lip[..., None]) + lc * lip[..., None]; h = h + lip * 1.3 * np.sin(np.clip(d, 0, 2.3) / 2.3 * np.pi); return c, h, wt + .5 * lip, al & ~hole
class Leg:
    """three bones of fixed length. foot and shoulder given, it finds the joints: the ankle stands over the foot, the elbow bends towards `pole`"""
    def __init__(s, spec): s.sd, p, s.r, s.digits, s.turn = spec; p = np.array(p, float); s.l = np.linalg.norm(np.diff(p, axis=0), axis=1); s.p = p
    def to(s, S, F, pole, heel=(0, 1, .25), root=None):
        S, F, pole = (np.array(t, float) for t in (S, F, pole)); k = np.array(heel, float); W = F + k / np.linalg.norm(k) * s.l[2]; d = W - S; D = np.linalg.norm(d); a, b = s.l[:2]; s.stretch = D / (a + b); D2 = min(D, (a + b) * .985); u = d / D; x = (a * a - b * b + D2 * D2) / (2 * D2); y = math.sqrt(max(a * a - x * x, 0)); n = pole - S; n = n - u * (n @ u); n /= np.linalg.norm(n); return (s.sd, (S, S + u * x + n * y, W, F), s.r, s.digits, s.turn, (-7, 0, 0) if root is None else root)
class Hydra(U.Unborn):
    STEP = 9.2
    def __init__(s, mode, head):
        s.keyed = None; keep = M.B["D"]; M.B["D"] = dict(keep, line=straight(LINE))
        try: super().__init__(mode, head)
        finally: M.B["D"] = keep
        s.marry()
    # ---- where the bones run
    def spine(s, a): return np.interp(a, [0, s.c0 - 30, s.c0 + 6, s.c1 - 4, s.c1 + 16, s.len], [1.6, 1.8, 3.1, 3.1, 2.4, .2])
    def size(s, a): return np.interp(a, [0, 30, s.c0, s.c1, s.c1 + 14, s.len], [.95, .92, 1.0, 1.0, .9, .22])
    def roof(s, a): return s.spine(a) - 3.6 * s.size(a) - 1.2 * np.sin(np.clip((np.asarray(a) - s.c0 + 10) / (s.c1 - s.c0 + 11), 0, 1) * np.pi) ** .5 + np.where(np.asarray(a) < s.c0, (np.asarray(a) - s.c0) * .35, 0)
    def floor(s, a): return -np.interp(a, s.S, s.SP[:, 4]) * .86 + np.where(np.asarray(a) < s.c0, (s.c0 - np.asarray(a)) * .55, 0) + 5 * sm(a, s.c1 - 12, s.c1 + 1)
    def volume(s): super().volume(); s.bones = np.arange(6.0, s.len - 26, s.STEP)
    def reach(s, a, kind):
        """how far a tooth stands over the cut: never further than the other half is thick, longest in the middle of its row"""
        w = float(s.at(a)[2]); m = np.clip((a - s.c0) / (s.c1 - s.c0), 0, 1); return min(w * .80, 7.6) if kind == "neck" else 6.5 + 4.0 * math.sin(m * math.pi) if kind == "spine" else 10 + 8.5 * math.sin(np.clip(m * .9 + .08, 0, 1) * math.pi)
    def tube(s, As, n, paint, res):
        """as before, but the light at the first and last ring knows how the skin goes on: no seam where two pieces meet"""
        th = np.arange(n + 1) / n * 2 * np.pi; X = np.r_[max(As[0] - 6, 0), As, min(As[-1] + 6, s.len)]; R = np.array([s.ring(a, th) for a in X]); d = lambda a: s.ring(np.clip(a, 0, s.len), th); N = np.array([np.cross(np.gradient(r_, axis=0), d(a + 3) - d(a - 3)) for a, r_ in zip(X, R)]); N[:, 0] = N[:, -1] = N[:, 0] + N[:, -1]; N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; N *= np.sign((N * (R - R.mean(1, keepdims=True))).sum(-1).mean()) or 1; res = 3.1 if As[0] == 0 else res
        for i in range(1, len(X) - 2):
            for j in range(n): s.quad((R[i, j], R[i, j+1], R[i+1, j+1], R[i+1, j]), (N[i, j], N[i, j+1], N[i+1, j+1], N[i+1, j]), paint, "body", 1 if th[j] < np.pi - .01 else -1, res, None, 1.0)
        return R[1:-1]
    def quad(s, K, *a, **k):
        n = len(s.q); super().quad(K, *a, **k)
        if s.keyed is not None and len(s.q) > n: s.loc[n] = (s.keyed,) * 4
    # ---- outside
    def limb(s, l, dead=False):
        if len(l) < 6 and not s.split: return super().limb(l, dead)
        sd, pts, r, dg, tn = l[:5]; root = l[5] if len(l) > 5 else None; old = s.limb_; first = [True]
        def moved(P, *a, **k):
            if first[0]:                                                          # a root may sit in the flesh, not come out in the hollow of the chest
                P = np.array(P, float); first[0] = False; P[0] = np.array(pts[0]) + (np.array(root) if root is not None else (3.0 if dead else -2.5, 0, 0)); a = (([a[0][0] * (.62 if s.split else 1)] + list(a[0][1:])),) + a[1:]
            return old(P, *a, **k)
        s.limb_ = moved
        try: super().limb((sd, pts, r, dg, tn), dead)
        finally: s.limb_ = old
    def stakes(s):
        s.legq = [len(s.q)]; [s.limb(l) for l in U.LEGS]; s.limb(U.WITHERED, True); s.cord(U.CORD); s.legq.append(len(s.q)); s.count["legs, cord"] = s.legq[1] - s.legq[0]; n0 = len(s.q)
        g = np.random.default_rng(3); iron = s.iron; rope = lambda P, N, u, v_: (lambda t: (mix(ramp([(44, 28, 22), (98, 72, 52), (146, 118, 90), (176, 152, 122)], .3 + .6 * t + .4 * (fb(P, 2, 427, 2) - .5)), (92, 16, 16), sm(fb(P, 7, 429, 3), .47, .60) * .7), 1.0 * t, .6 + 0 * t))(np.abs(np.sin(P[..., 0] * 1.3 + P[..., 2] * .9)))
        def top(a, x): c, u, t, (w, hu, hd, p) = s.frame(a); q = min(.98, abs(x) / w); return c + np.array((x, 0, 0)) + u * hu * (1 - q ** (1 / p)) ** p, u, t
        for a in np.r_[np.linspace(10, s.c0 - 16, 10), np.linspace(s.c1 + 16, s.len - 26, 2)]:
            w = min(5.0, s.at(a)[2] * .55); k = g.uniform(-3, 3); e = [top(a - k, -w), top(a, 0), top(a + k, w)]; u = e[1][1]; P = [e[0][0] - u * 1.4, e[0][0] + u * 2.2, e[2][0] + u * 2.2, e[2][0] - u * 1.4]; s.keyed = a; n = len(s.q)
            if not s.split: s.limb_(np.array(P), [.9] * 4, 3, iron, 1, 2.6, "staple"); [setattr(q, "side", 0) for q in s.q[n:]]
            else:
                for sd in (1, -1): p = P if sd < 0 else P[::-1]; p = [np.array((abs(z[0]), z[1], z[2])) for z in p[:2]]; s.limb_(np.array([p[0], p[1], p[1] * (.35, 1, 1) + u * 1.8]), [.9, .9, .7], 3, iron, sd, 2.6, "staple")
        A_ = np.linspace(s.c0 - 2, s.c1 + 4, 8); prev = {}
        for i, a in enumerate(A_):
            for sd in (1, -1):
                x = 8.4 + 1.2 * (i % 2); p, u, t = top(a + 2 * sd, x); lean = np.array((-.34 * (1 if i % 2 else -.4), 0, 0)) + t * g.uniform(-.28, .28); d = u + lean; d /= np.linalg.norm(d); hg = g.uniform(13, 18.5); s.keyed = a; s.limb_(np.array([p - d * 3, p + d * hg]), [2.3, 1.8], 4, iron, sd, 2.6, "stake"); s.limb_(np.array([p + d * (hg - .5), p + d * (hg + 1.9)]), [3.7, 3.3], 4, iron, sd, 2.6, "stake"); e = p + d * (hg + 1.9); xx = np.cross(d, (0, 0, 1.)); xx /= np.linalg.norm(xx); zz = np.cross(d, xx); q = np.array([e + (xx + zz) * 2.3, e + (xx - zz) * 2.3, e - (xx + zz) * 2.3, e + (zz - xx) * 2.3]) * (sd, 1, 1); s.quad(q, [d * (sd, 1, 1)] * 4, iron, "stake", sd, 2.6, .05); prev[i, sd] = (p + d * 4.5) * (sd, 1, 1)
        s.keyed = None
        if not s.split or getattr(s, "laced", False):
            for i in range(len(A_)):
                for A1, B1 in ((prev[i, 1], prev[i, -1]),) + (((prev[i, 1], prev[i+1, -1]),) if i < len(A_) - 1 else ()): n = len(s.q); s.limb_(np.array([A1, B1]), [.8, .8], 3, rope, 1, 2.6, "lace"); [setattr(q, "side", 0) for q in s.q[n:]]
        s.nst = len(s.q) - n0
    # ---- inside
    def inside(s):
        cut = {1: Section(s, 0), -1: Section(s, 1)}; As = np.r_[np.linspace(0, s.c0 - 10, 12), np.linspace(s.c0 - 10, s.c1 + 1, 9)[1:], np.linspace(s.c1 + 1, s.len, 7)[1:]]; As = getattr(s, "cuts", As)
        for sd in (1, -1):
            for a, b in zip(As[:-1], As[1:]):
                pa, pb = [s.frame(t) for t in (a, b)]; n = len(s.q)
                def f(P, N, u, v_, a=a, b=b, C=cut[sd]): t = a + (b - a) * v_; z = s.at(t.ravel()).reshape(*t.shape, 6); return C.at(t, z[..., 3] - .15 - (z[..., 3] + z[..., 4] - .3) * u)
                x = np.array((sd * .1, 0, 0)); K = [pa[0] + pa[1] * pa[3][1] + x, pa[0] - pa[1] * pa[3][2] + x, pb[0] - pb[1] * pb[3][2] + x, pb[0] + pb[1] * pb[3][1] + x]; s.quad(K, [(-sd, 0, 0)] * 4, f, "cut", sd, 4.4, .02, .35); s.loc[n] = (a, a, b, b)
        # the hollow: a throat as long as the chest, ribs in its wall, and an end
        def wall(P, N, u, v_):
            a, h, q = s.where(P); r, env = s.ribs(a, h, q); n = fb(P, 8, 833, 4); rr = sm(r, .40, .72); dp = sm(np.abs(P[..., 0]) / np.maximum(q[..., 2], 1), .15, .80); fold = np.abs(np.sin(h * .55 + 3 * fb(P, 14, 981, 2) * 2)); c = ramp([(30, 8, 10), (78, 22, 24), (126, 52, 48), (166, 96, 84), (198, 140, 122)], .54 + .8 * (n - .5) + .16 * (fold - .5) - .10 * dp); c = mix(c, (204, 178, 146), rr * .72); c = mix(c, (64, 14, 18), sm(r, .34, .12) * .55); vs = np.maximum(sm(vein(P, 17, 835), .026, .005), .7 * sm(vein(P, 8, 837), .020, .004)); c = mix(c, (84, 14, 24), vs * .65 * (1 - .6 * rr)); web = sm(fb(P, 10, 839, 3), .55, .66); c = mix(c, (214, 192, 170), web * .30); back = sm(a, s.c1 - 34, s.c1); c = c * (1 - .55 * back - .20 * dp)[..., None]; pu = sm(fb(P * (1, .4, 1), 10, 841, 3), .62, .72); return mix(c, (186, 172, 120), pu * .4 * (h < -8)), 3.0 * rr + 1.0 * n + .8 * fold + .8 * vs, 1.7 + 0 * n
        Ah = getattr(s, "walls", np.linspace(s.c0 - 10, s.c1 + 1, 7)); th = np.linspace(0, np.pi, 7)
        for sd in (1, -1):
            R = []
            for a in Ah: c, u, t, (w, hu, hd, p) = s.frame(a); tp, bt = float(s.roof(a)), float(s.floor(a)); deep = .72 * w * math.sin(np.clip((s.c1 + 5 - a) / 26, .28, 1) * math.pi / 2); R.append([c + np.array((sd * (.1 + deep * math.sin(x) ** .72), 0, 0)) + u * ((tp + bt) / 2 + (tp - bt) / 2 * math.copysign(abs(math.cos(x)) ** .8, math.cos(x))) for x in th])
            R = np.array(R); s.net(R, wall, 2.6, lambda j: sd, "chest", .14); e = R[-1]; m = e.mean(0) * (.5, 1, 1) + (0, 0, 5); black = s.keep("end", lambda P, N, u, v_: (np.full(u.shape + (3,), 1.) * (16, 6, 8) * (1 + .8 * fb(P, 5, 983, 3))[..., None], 0 * u, 1 + 0 * u))
            for j in (0, 2, 4): s.quad([e[j], e[j+1], e[j+2], m], [(0, 0, -1.)] * 4, black, "chest", sd, 1.4, .2)
        s.grow()
    def grow(s):
        # teeth of bone: root in a socket of gum, belly, point. v runs from root to point
        def paint(i, n, seed):
            def f(P, N, u, v_):
                t = (i + v_) / n; Q = P * .5; lon = fb(np.stack((u * 4 + seed, t * 2.0, 0 * u + seed * 3.1), -1), .55, 183, 3); BO, hb, w = H.bone(Q, s.v); c = ramp(H.TOOTH_, .74 + .5 * (lon - .5) + .16 * t - .10 * np.abs(u - .5)); k = sm(t + .12 * (lon - .5), .16, .36)[..., None]; c = BO * (1 - k) + c * k; gum = sm(t, .13, .04); c = mix(c, (122, 50, 48), gum * .85); c = mix(c, (52, 26, 18), np.exp(-((t - .17) / .035) ** 2) * .55); bl = lon * .5 + fb(Q, 3, 985, 2) * .5 + .30 * sm(t, .5, .1); c = mix(c, (86, 26, 22), sm(bl, .60, .74) * .6); return c, 1.0 * lon + .6 * hb * (1 - k[..., 0]), .8 + .6 * gum
            return f
        def tooth(Q, r, sd, n, part, a, seed):
            s.keyed = a; Q = np.array(Q); m = len(Q) - 1; T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); Z = np.array((0, 0, 1.)); X = Z - T * (T @ Z)[:, None]; X /= np.linalg.norm(X, axis=1, keepdims=True); Y = np.cross(T, X); th = np.arange(n + 1) / n * 2 * np.pi + .4; R = np.array([q + (x * np.cos(th)[:, None] * 1.15 + y * np.sin(th)[:, None]) * k for q, x, y, k in zip(Q, X, Y, r)]); D = np.array([x * np.cos(th)[:, None] + y * np.sin(th)[:, None] for x, y in zip(X, Y)]); mir = np.array((sd, 1, 1.))
            for i in range(m):
                f = paint(i, m, seed)
                for j in range(n): s.quad([R[i, j] * mir, R[i, j+1] * mir, R[i+1, j+1] * mir, R[i+1, j] * mir], [D[i, j] * mir, D[i, j+1] * mir, D[i+1, j+1] * mir, D[i+1, j] * mir], f, part, sd, 3, .08)
            s.keyed = None; s.teeth.append((part, sd, a, float(-R[..., 0].min())))
        s.teeth = []; X = np.array((1., 0, 0))
        for i, a in enumerate(s.bones):                                          # the spine: nape to hips
            if a > s.c1 + 10: break
            c, u, t, z = s.frame(a); o = c + u * (float(s.spine(a)) - .4 * float(s.size(a))); chest = a > s.c0 - 8; L = s.reach(a, "spine" if chest else "neck"); r = 3.0 * float(s.size(a)); drop = u * (-2.6 if chest else -.4); tooth([o + X * 1.2, o - X * L * .45 + drop * .25 + t * .5, o - X * L + drop + t * 1.8], [r, r * .74, .16], 1 if i % 2 == 0 else -1, 4, "bone", a, i)
        for i, a in enumerate(np.arange(s.c0 - 3, s.c1 - 5, 8.6)):                # the ribs: down the wall, over the lip, across
            c, u, t, (w, hu, hd, p) = s.frame(a); fl = float(s.floor(a)); L = s.reach(a, "rib"); Q = [c + X * w * .70 + u * fl * .34, c + X * w * .50 + u * fl * .78, c + X * w * .16 + u * (fl + 1.4) - t * .8, c - X * L * .28 + u * (fl * .92) - t * 1.4, c - X * L * .62 + u * (fl * .80) - t * 1.9, c - X * L + u * fl * .56 - t * 2.4]; tooth(Q, [1.9, 2.5, 2.6, 2.2, 1.4, .16], 1 if i % 2 else -1, 4, "rib", a, 40 + i)
    def check(s):
        """both rows, both sides: how many, how far they reach, and whether any lost its point"""
        out = {}
        for part in ("bone", "rib"):
            for sd in (1, -1): r = [x[3] for x in s.teeth if x[0] == part and x[1] == sd]; out[part, "right" if sd > 0 else "left"] = (len(r), round(min(r), 1), round(max(r), 1))
        bad = [t for t in s.teeth if t[3] < s.reach(t[2], "rib" if t[0] == "rib" else "spine" if t[2] > s.c0 - 8 else "neck") * .97 or t[3] > float(s.at(t[2])[2]) * .95]; tips = sum(1 for q in s.q if q.part in ("bone", "rib")); want = sum((5 if t[0] == "rib" else 2) * 4 for t in s.teeth); return out, "BROKEN: %d" % len(bad) if bad or tips != want else "no tooth broken, none longer than the other half is thick", (tips, want)
    # ---- one skin
    def skin_(s, P, N, u, v_, limb=False):
        """the body in the head's own words: brown old blood in washes, hide that ends in a pale lip with yellow fat, bone worn bare where it goes on it; at the nape both are the same"""
        c, hh, w = super().skin_(P, N, u, v_, limb); a, h, q = s.where(P); run = fb(P * (1, .22, 1), 9, 991, 3); st = fb(P, 23, 993, 4) * .62 + run * .38 + (0 if limb else .10 * sm(a, 46, 0)); c = mix(c, c * (.74, .54, .46), sm(st, .52, .64) * .62); c = mix(c, (92, 34, 26), sm(st, .60, .70) * .55); g = fb(P, 2.2, 995, 3); c = c * (1 + .22 * (g - .5))[..., None]
        if limb: worn = [(l[1][j], l[0], 10.5 if j == 1 else 8) for l in U.LEGS for j in (1,)]
        else: worn = []
        f = fb(P, 13, 997, 4); k0 = np.zeros(c.shape[:-1]); lift_ = k0.copy()
        for p, sd, r in worn: d = np.linalg.norm(P - np.array(p) * (sd, 1, 1), axis=-1) / r + (f - .5) * 1.5; k0 = np.maximum(k0, sm(d, .80, .74)); lift_ = np.maximum(lift_, np.exp(-((d - .86) / .07) ** 2))
        if not limb: d = (.66 - f) * 9 + 2.4 * sm(np.abs(a - (s.c0 - 12)), 34, 60) + 2.0 * np.exp(-(P[..., 0] / 6) ** 2); k0 = sm(d, .35, .28); lift_ = np.exp(-((d - .42) / .10) ** 2)
        if k0.max() > 0: B_, hb, wb = H.bone(P * .5, s.v); mu, hm, wm = H.raw(P * .45, .04); e = sm(fb(P, 7, 999, 3), .44, .56)[..., None] if limb else np.full(k0.shape + (1,), .25); I = B_ * e + mu * (1 - e); c = c * (1 - k0[..., None]) + I * k0[..., None]; hh = hh * (1 - k0) + (hb - 1.2) * k0
        c = mix(c, (216, 190, 150), lift_ * .8); return c, blur(hh + 1.1 * lift_, .8), w
    def marry(s):
        """the head takes the wax, the stains and the grease of the body from the nape forward; its bone, teeth, eye and torn hide stay as they are"""
        fin = lambda c: np.clip(c, 0, 255)
        for i, (q, raw) in enumerate(zip(s.head, s.raw_head)):
            K0 = raw[0]; n, m = q.tex.shape[:2]; U_, V_ = np.meshgrid((np.arange(n) + .5) / n, (np.arange(m) + .5) / m, indexing="ij"); U_, V_ = U_[..., None], V_[..., None]; at = lambda K: (K[0] * (1 - U_) + K[1] * U_) * (1 - V_) + (K[3] * (1 - U_) + K[2] * U_) * V_; P, L = at(q.K), at(K0); t = q.tex; ok = t[..., 0] >= 0
            if not ok.any(): continue
            lum = t.mean(-1); sat = (t.max(-1) - t.min(-1)) / (t.max(-1) + 1); hide_ = sm(lum, 96, 140) * sm(sat, .46, .28); eye = np.linalg.norm((L - (0, 7.6, -4)) / U.SC + (0, 7.6, -4) - np.array((np.sign(L[..., :1]) * 13, 0 * L[..., :1] + 9.4, 0 * L[..., :1] - 11.6)).squeeze(-1).transpose(1, 2, 0), axis=-1); hide_ = hide_ * sm(eye, 5.0, 7.0); w = sm(L[..., 2], -44, -8) * hide_
            if raw[2] and abs((q.K[:, 0]).max() - (q.K[:, 0]).min()) < .4 and s.split: continue                                                       # the flat cut keeps its own colours
            b, _, _ = s.skin_(P, np.broadcast_to(np.array((np.sign(P[..., :1].mean()) * .9, .3, 0)), P.shape), U_[..., 0], V_[..., 0]); t2 = t * (1 - .72 * w[..., None]) + b * (.45 + .55 * lum / 178)[..., None] * .72 * w[..., None]; gr = sm(fb(P, 9, 941, 4), .56, .68) * (.15 + .85 * hide_); t2 = mix(t2, (222, 214, 190), gr * .26); t2 = t2 * (.975, .945, .90); q.tex = np.where(ok[..., None], fin(t2), t).astype(np.float32)
        s.raw_head = [(r[0], q.tex, r[2], r[3]) for q, r in zip(s.head, s.raw_head)]; s.q[-len(s.head):] = s.head
    # ---- bending
    def pose(s, rows, legs, jaw=0, nod=0, dead=None, cord=None, spread=0):
        """rows: one list for the whole, or {1: right half, -1: left half}. legs as in LEGS, in the same order"""
        R = rows if isinstance(rows, dict) else {1: rows, -1: rows, 0: rows}; F = {k: s.bend(v) for k, v in R.items()}; F.setdefault(0, F[1]); un = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True); at = lambda A_, a: np.stack([np.interp(a, s.S, A_[:, i]) for i in range(3)], -1); out = []
        s.dry = []; [s.limb(l) for l in legs]; s.limb(dead or U.WITHERED, True); s.cord(cord or U.CORD); leg, s.dry = s.dry, None; assert len(leg) == s.legq[1] - s.legq[0], (len(leg), s.legq)
        for i, q in enumerate(s.q):
            if q.part.startswith("head"): continue
            r = H.Q_(); r.tex, r.part, r.side = q.tex, q.part, q.side
            if s.legq[0] <= i < s.legq[1]: r.K = s.flesh(np.array(leg[i - s.legq[0]], float), F[q.side], q.side) if s.split and q.side else leg[i - s.legq[0]]
            else:
                p, X, V, T, _ = F[q.side]; K = q.K; a = np.array(s.loc[i], float) if i in s.loc else s.where(K)[0]; c0 = np.stack((0 * a, np.interp(a, s.S, s.SP[:, 1]), np.interp(a, s.S, s.SP[:, 0])), -1); tz, ty = np.interp(a, s.S, s.T[:, 0]), np.interp(a, s.S, s.T[:, 1]); m = np.hypot(tz, ty); tz, ty = tz / m, ty / m; dz, dy = K[:, 2] - c0[:, 2], K[:, 1] - c0[:, 1]; r.K = at(p, a) + un(at(X, a)) * K[:, :1] + un(at(V, a)) * (-dz * ty + dy * tz)[:, None] + un(at(T, a)) * (dz * tz + dy * ty)[:, None]
            out.append(r)
        o = np.array((0, 7.6, -4.0)); N = H.rot(0, -nod).T; piv = np.array((4.0, 1.0, -8.0)); jw = jaw if isinstance(jaw, dict) else {1: jaw, -1: jaw, 0: jaw}
        for K, tex, pt, side in s.raw_head:
            p, X, V, T, _ = F[side]; J = jw.get(side, 0); K = (K - piv) @ H.rot(0, -J).T + piv if J and pt == "jaw" else K; r = H.Q_(); r.K = ((K - o) @ N) @ np.stack((X[0], V[0], T[0])) + p[0] + T[0] * 1.5; r.tex, r.part, r.side = tex, "head_" + pt, side; out.append(r)
        if not s.split and not jaw: K = np.array(((0, 9, -64), (0, 12, -20), (0, -3, -20), (0, -4, -64.))); p, X, V, T, _ = F[0]; r = H.Q_(); r.K = ((H.warp(K, "G") - o) @ N) @ np.stack((X[0], V[0], T[0])) + p[0] + T[0] * 1.5; r.tex, r.part, r.side = np.full((4, 4, 3), (34, 13, 13), np.float32), "head_up", 0; out.append(r)
        return out
    def flesh(s, K, F, sd):
        """a buried end of a limb stays between hide and hollow: what would come out in the chest is pressed back into the wall"""
        p, X, V, T, _ = F; i = np.argmin(np.linalg.norm(K[:, None] - p[None], axis=-1), 1); a = s.S[i]; d = K - p[i]; x = (d * X[i]).sum(-1) * sd; h = (d * V[i]).sum(-1); w = s.SP[i, 2]; need = .77 * w; m = (a > s.c0 - 12) & (a < s.c1 + 3) & (x < need) & (h < s.roof(a) + 3) & (h > s.floor(a) - 3) & (x > -.5 * w); K[m] += (X[i] * sd * (need - x)[:, None])[m]; return K
    def bend(s, rows):
        W = np.array(rows, float); f = H.Pc(ROWL, W); q = f(s.S); p = q[:, [0, 2, 1]]; roll = np.radians(q[:, 3]); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.array((1., 0, 0)) - T * T[:, :1]; X /= np.linalg.norm(X, axis=1, keepdims=True); V = np.cross(T, X); c, n = np.cos(roll)[:, None], np.sin(roll)[:, None]; return p, X * c + V * n, V * c - X * n, T, f
    def spot(s, rows, a, x, h):
        """a place of the body at rest (along, out, up), where it is after bending"""
        p, X, V, T, _ = s.bend(rows); i = int(np.argmin(np.abs(s.S - a))); return p[i] + X[i] * x + V[i] * h
# ---- the ways it can stand
def opened(wide=26, neck=26):
    """last phase before the parting: halves apart from the hips forward, necks as arms"""
    out = {}
    for sd in (1, -1):
        r = []
        for i, l in enumerate(LINE):
            z, y = l[0], l[1]; g = wide * np.clip((66 - z) / 126, 0, 1) ** 1.35 if i >= 8 else wide; k = np.clip((8 - i) / 3, 0, 1) if i < 8 else 0; dz = z + 60 if i < 8 else 0; an = math.radians(neck) * k; r.append((sd * (g + 1.2 - dz * math.sin(an)), -60 + dz * math.cos(an) if i < 8 else z, y, 0))
        out[sd] = r
    return out
def runner(s, sd, x0=0., phase=0., lean=0.):
    """one half alone, fallen on its side and up again: the cut looks at the sky, its one arm and one leg stand under it, one behind the other"""
    H0 = 74; rs = []
    for i, l in enumerate(LINE):
        if i < 9: Y = [150, 158, 152, 137, 120, 104, 91, 82, 77][i]; Z = [-122, -108, -92, -82, -80, -84, -84, -76, -60][i]; roll = [-20, -24, -32, -44, -56, -68, -78, -86, -90][i]; X = [2, 2, 1, 0, 0, 0, 0, 0, 0][i]
        else: Z, X, roll = l[0], 0, -90; Y = H0 + [2, 1, 0, -1, -3, -7, -13, -20, -27, -34, -38][i - 9]
        rs.append((x0 + sd * X, Z, Y, roll * sd))
    ar, lg = Leg(U.LEGS[0 if sd > 0 else 1]), Leg(U.LEGS[2 if sd > 0 else 3]); a1, a2 = s.az(-40), s.az(57); S1, S2 = s.spot(rs, a1, sd * 17, -3), s.spot(rs, a2, sd * 15, -5); st = 26 * math.sin(phase); up1, up2 = max(0, math.cos(phase)) * 13, max(0, -math.cos(phase)) * 13; F1, F2 = np.array((S1[0], 4.6 + up1, S1[2] - 8 - st)), np.array((S2[0], 4.6 + up2, S2[2] + 6 + st)); mir = lambda v: np.array(v) * (sd, 1, 1)
    L1 = ar.to(mir(S1), mir(F1), mir(S1 + (0, -30, 60)), (0, 1, .35), (0, 0, 0)); L2 = lg.to(mir(S2), mir(F2), mir(S2 + (0, -30, -60)), (0, 1, .45), (0, 0, 0)); return rs, L1, L2, (ar.stretch, lg.stretch)
def main():
    hd = heads(); S = H.shot; w = Hydra("whole", hd["shut"]); print("whole", len(w.q), {k: v for k, v in w.count.items() if v and k != "stakes, staples"}, "iron", w.nst, "texels", sum(q.tex.shape[0] * q.tex.shape[1] for q in w.q), flush=True); b = Hydra("open", hd["split"]); print("open", len(b.q), "inside", b.count["the inside"], "texels", sum(q.tex.shape[0] * q.tex.shape[1] for q in b.q)); print(b.check(), flush=True)
    wait = w.pose(U.WAIT, U.LEGS); down = w.pose(U.LYING, U.DOWN, jaw=5, nod=4, dead=U.DEADDOWN, cord=U.CORDDOWN); op = opened(); sh = lambda l, k: (l[0], tuple(np.array(p) + (op[l[0]][8 + k][0] * l[0], 0, 0) for p in l[1])) + tuple(l[2:]); ol = [sh(U.LEGS[0], 1), sh(U.LEGS[1], 1), U.LEGS[2], U.LEGS[3]]; wd = (U.L_, tuple(np.array(p) + (12, 0, 0) for p in U.WITHERED[1])) + tuple(U.WITHERED[2:]); opn = b.pose(op, ol, dead=wd)
    r1, a1, l1, s1 = runner(b, 1, 78, .75); r2, a2, l2, s2 = runner(b, -1, -78, -.9); print("runner: how far each leg is stretched", [round(x, 2) for x in s1 + s2]); dy = b.spot(r2, b.az(-8), -30, -12); lp = np.array(U.WITHERED[1][0]); wr = (U.L_, tuple((np.array((-dy[0], dy[1], dy[2])) + (np.array(p) - lp) * (.5, 1, 1)) for p in U.WITHERED[1])) + tuple(U.WITHERED[2:]); run = b.pose({1: r1, -1: r2}, [a1, a2, l1, l2], dead=wr, cord=[(78 + 4, 66 - 6 * i, 10 + 5 * i) for i in range(9)], jaw=14)
    vw, vd, vo, vr = view(wait, [man(82, -128)]), view(down, [lift(man(-6, -118), 24), lift(man(10, -10), 38)]), view(opn, [man(108, -96)]), view(run, [man(0, -120)]); half = view([q for q in opn if q.side == -1])
    P = [(1, "waiting", vw, 860, (180, 4, 4.1, (0, 86, -60)), 700), (2, "waiting, side", vw, 660, (90, 6, 3.05, (0, 82, 0)), 1100), (3, "head and neck: one skin", vw, 800, (150, 6, 8.4, (0, 112, -84)), 700), (4, "staggered", vd, 660, (122, 26, 3.0, (0, 12, -66)), 1000), (5, "open", vo, 780, (180, 17, 3.7, (0, 58, -40)), 600), (6, "the chest and neck mouths", vo, 860, (180, 26, 7.4, (0, 46, -40)), 600), (7, "one half from its inner side", half, 760, (262, 10, 3.9, (-20, 66, -20)), 1000), (8, "ready for later: each half on its own two legs", vr, 800, (152, 14, 2.75, (0, 74, -10)), 1000), (9, "ready for later, side", vr, 660, (90, 6, 2.9, (0, 82, -10)), 1200)]
    for n, t, v, h, (yw, pt, sc, at), dist in P: im = S(v, 1200, h, yw, pt, sc, at, dist=dist); ImageDraw.Draw(im).text((18, 12), t, font=FT(22), fill=(206, 200, 188)); im.save(HERE / "pictures" / f"hydra_{n}.jpg", quality=89)
if __name__ == "__main__": main()
