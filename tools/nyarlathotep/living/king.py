"""Nyarlathotep, first body: the headless pharaoh whose sceptre is his own skull on its own torn spine. Skeleton (../../ik), closed skin of cut faces (mesh.py), paint by the order of paint.
    M = King(); M.S skeleton, M.B body      python3 king.py [out.png]: looks at him from four sides.      Front is -z. L is +x (the hand with the skull), R is -x."""
import sys, math
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np
HERE = Path(__file__).resolve().parent; T_ = HERE.parents[1]; [sys.path.insert(0, str(p)) for p in (T_ / "ik", T_ / "humbaba" / "phase1", T_ / "humbaba" / "living")]
from flesh import fractal, overlay, smooth, shade, over, bump, along_noise, mat, hexs, put, NOT
from mesh import Body, scene, unit as nrm
from ik import *
WET = np.array((-.33, .8, -.5))
BLACK_ = hexs("070508", "15111a", "28222d", "40383f", "5e5350", "857362", "b09a7c"); GOLD_ = hexs("20120a", "4a2e10", "7a5418", "a97c28", "d2a748", "fbe4a0"); LAPIS_ = hexs("060a26", "0f1c5c", "1f3aa0", "4a70d2"); TEAL_ = hexs("06201f", "0e4a48", "24807a", "6cc0ae")
CLOTH_ = hexs("0c0408", "1d0a13", "33121f", "4c1f2c", "6a3338", "8a5248"); LINEN_ = hexs("1e150c", "3d2d1b", "64503a", "8d7757", "b39d78", "d2c09a"); LIVE_ = hexs("0c0206", "22050d", "410a16", "6a1220", "962a2c", "cf6a56"); IVORY_ = hexs("2c1c10", "5f4424", "94733c", "c2a263", "e4cf98", "fbf2cf")
def cracks(P, k, seed, w): return np.abs(smooth(P, k, seed) - .5) < w
# ---- paints
def bonepaint(tone=.50, gilt=0.0, ends=1.0, res=3.4):
    """black bone, polished by hands and by ages: soot in the depth, warm brown where it is worn, split along its length. gilt: cracks filled with gold, as one mends what is holy"""
    def f(q):
        P = q.P; big, fib, fine = fractal(P, 5, 11, 3) - .5, along_noise(q, .6, 9, 13) - .5, smooth(P, .8, 15) - .5; e = np.clip(np.maximum(.16 - q.v, q.v - .84) * 7, 0, 1) * ends
        c = shade(BLACK_, tone + .75 * big + .34 * fib + .10 * fine + .20 * q.N[..., 1] + .13 * e); cr = np.abs(along_noise(q, 1.4, 9, 17) - .5); c = np.where((cr < .018)[..., None], c * .40, np.where((cr < .045)[..., None], c * 1.16, c)); pit = fine > .42 - .10 * e; c = np.where(pit[..., None], c * .62, c)
        if gilt: g = cracks(P, 3.4, 19, .020) & (smooth(P, 5, 21) > 1 - gilt); c = put(c, g, shade(GOLD_, .62 + .5 * fine)); 
        return over(c, (236, 214, 178), np.clip((q.N @ WET - .55) * 3, 0, 1) * (along_noise(q, .5, 5, 23) > .70) * .28)
    return mat(f, res)
def goldpaint(tone=.56, res=3.6, lines=0.0):
    def f(q):
        P = q.P; c = shade(GOLD_, tone + .30 * q.N[..., 1] + .5 * (fractal(P, 2.6, 31, 3) - .5) + .25 * (smooth(P, .5, 33) - .5))
        if lines: m = np.mod(q.s / lines, 1); c = c * np.where(m < .22, .52, np.where(m < .40, 1.2, 1))[..., None]
        c = over(c, (44, 26, 14), np.clip((fractal(P, 2.0, 35, 3) - .52) * 6, 0, .8)); return over(c, (255, 248, 206), np.clip((q.N @ WET - .5) * 4, 0, 1) * (smooth(P, .8, 37) > .55) * .75)
    f = mat(f, res); f.soil = .35; return f
def rows(R): return lambda q, k: None
def collarpaint():
    """the broad collar: rows of beads, lapis, turquoise, gold, and drops at the rim. q.v from the neck out"""
    def f(q):
        v = q.v * 6; r_ = np.floor(v); y = v - r_; n = 20 + 5 * r_; a = q.th * n / 2.2 + .5 * np.mod(r_, 2); cell = np.floor(a); x = a - cell; h = np.mod(np.sin(cell * 12.9 + r_ * 78.2) * 43758.5, 1); d = np.hypot((x - .5) * 1.0, (y - .5) * .9); t = .72 - d * .9 + .2 * h; c = shade(GOLD_, t)
        for k, R in ((0, GOLD_), (1, LAPIS_), (2, GOLD_), (3, TEAL_), (4, LAPIS_), (5, GOLD_)): c = put(c, r_ == k, shade(R, t + (.12 if R is not GOLD_ else 0)))
        c = c * np.where((x < .10) | (y < .14), .35, 1)[..., None]; gone = h > .93; c = put(c, gone & (r_ > 0), np.array((20, 14, 12.))); return put(c, (r_ >= 5) & ((np.abs(x - .5) > .44 - .30 * y) | (h > .82)), NOT)
    f = mat(f, 4.2); f.soil = .4; return f
def clothpaint(top, long_, seed, holes=.5, border=None, R=CLOTH_, tone=.46, fold=1.9, edge=None):
    """old heavy cloth hanging from height `top`, long_ down. It is torn from the hem up, threads hang, light lies on the folds. border: f(q) -> 0..1, where the gold hem runs"""
    def f(q):
        P = q.P; d = np.clip((top - P[..., 1]) / long_, 0, 1.3); a = q.th * 1.0; X = np.stack((P[..., 0] * 1.0, P[..., 1] * .13, P[..., 2] * .5), -1); fo = np.sin(P[..., 0] * fold + 2.2 * smooth(X, 4, seed + 1) + P[..., 2] * .6); weave = np.mod(np.floor(P[..., 1] * 3.6) + np.floor(P[..., 0] * 3.6), 2) - .5
        t = tone + .17 * fo + .55 * (fractal(P * (1, .35, 1), 5, seed + 3, 3) - .5) + .05 * weave - .10 * d; c = shade(R, t); fade = np.clip((fractal(P, 7, seed + 5, 3) - .50) * 5, 0, .5); c = over(c, (128, 98, 80), fade * .45)
        if border is not None:
            b = border(q); m = b > .5; g = shade(GOLD_, .46 + .22 * fo + .5 * (smooth(P, 1, seed + 7) - .5)); k = np.mod(P[..., 1] / 2.6, 1); g = put(g, (np.abs(k - .5) < .22) & (b > .66) & (b < .9), shade(LAPIS_, .6 + .2 * fo)); c = put(c, m & (smooth(P, 1.4, seed + 9) > .24), g)
        X = X * (1, .10, 1); rag = smooth(X, 1.7, seed + 11) * .62 + smooth(X, .6, seed + 13) * .38; lim = np.clip((d - (1 - holes)) / holes, 0, 1.4); c = np.where(((rag < lim * .82 + .09) & (lim > 0))[..., None], c * .55, c); hole = (rag < lim * .82) & (lim > 0)
        h2 = fractal(P * (1, .55, 1), 4.2, seed + 15, 3); hole |= (h2 < .25 + .09 * d) & (d < 1 - holes * .8); c = np.where((h2 < .28 + .09 * d)[..., None], c * .6, c); return put(c, hole, NOT)
    f = mat(f, 3.0); f.soil = .75; return f
def wrappaint(tone=.56, gone=.40):
    """strips of burial linen wound round a limb; between them, and where they rotted, nothing"""
    def f(q):
        x = q.s / 2.3 + q.th / (2 * np.pi) + .20 * np.sin(q.th * 2 + q.seed); k, y = np.floor(x), np.mod(x, 1); h = np.mod(np.sin(k * 45.1 + q.seed * 3.3) * 43758.5, 1); fib = along_noise(q, .4, 2, 41) - .5; c = shade(LINEN_, tone + .25 * (h - .5) + .3 * fib + .18 * np.sin(np.pi * y) + .15 * q.N[..., 1] + .5 * (fractal(q.P, 3, 43, 3) - .5)); c = c * np.where(y < .14, .42, np.where(y < .28, 1.14, 1))[..., None]
        c = over(c, (38, 20, 12), np.clip((fractal(q.P, 2.6, 45, 3) - .50) * 5, 0, .8)); return put(c, (fractal(q.P, 3.4, 47, 3) + .10 * (h - .5) < gone) | (y > .93), NOT)
    return mat(f, 3.4)
def tendrilpaint(tone=.46):
    def f(q): x = np.mod(q.s / 1.0 + .25 * np.sin(q.th), 1); c = shade(LIVE_, tone + .10 * np.sin(np.pi * x) - .13 * (x < .2) + .22 * q.N[..., 1] + .5 * (smooth(q.P, 1.6, 51) - .5) + .18 * q.v); c = over(c, (206, 128, 110), (np.cos(q.th) < -.6) * bump(x, .5, .2) * .55); return over(c, (255, 214, 200), np.clip((q.N @ WET - .5) * 4, 0, 1) * (along_noise(q, .5, 3, 53) > .55) * .7)
    f = mat(f, 4); f.soil = .3; return f
def toothpaint(gold=False):
    def f(q): R = GOLD_ if gold else IVORY_; c = shade(R, .22 + .70 * np.clip(q.v * 1.4, 0, 1) + .35 * (along_noise(q, .4, 6, 61) - .5) + .12 * q.N[..., 1]); return over(np.where(cracks(q.P, .9, 63, .03)[..., None], c * .6, c), (30, 16, 10), np.clip(.55 - q.v * 2.0, 0, .85))
    f = mat(f, 4.6); f.soil = .25; return f
def pitch(t=.3): return mat(lambda q: shade(hexs("020102", "070406", "120a0e", "22131a"), t + (fractal(q.P, 1.4, 71, 3) - .5) * .8), 3, True)
def ember(): return mat(lambda q: shade(hexs("7a1c04", "d0560c", "ff9a20", "ffd766", "fffbe0"), 1.05 - 1.0 * np.hypot(q.u * 2 - 1, q.v * 2 - 1)), 7, True)
# ---- the coat over everything: sand in what looks up and in the hollows, embalmer's resin run down from the neck and the chest
def dust(spots):
    def f(c, q, o, raw, soil):
        if raw: return c
        P = q.P; big, fine = fractal(P, 5.4, 81), fractal(P, 1.5, 83); run = smooth(P * (1, .12, 1), .8, 85) * .65 + smooth(P * (1, .1, 1), 1.9, 87) * .35; c = overlay(c, .5 + (fine - .5) * 1.5 + (big - .5) * 1.1, .50); d = np.clip(o * 1.35 + (big - .5) * 1.4 + (run - .5) * .7 - .18, 0, 1) * soil; c = c * (1 - d[..., None] * np.array((.62, .68, .70)))
        s = np.clip((fractal(P, 2.6, 89) - .47) * 6 + 1.2 * (q.N[..., 1] - .55), 0, 1) * np.clip(q.N[..., 1] * 1.6 - .1, 0, 1); c = over(c, (150, 98, 60), s * .50 * soil); c = over(c, (128, 72, 42), np.clip((16 - P[..., 1]) / 16, 0, 1) * (.25 + .6 * fine) * .8)                         # the red sand of Mars, from below too
        w = np.clip(sum(np.maximum(0, 1 - np.linalg.norm((P - s_) * np.stack((np.ones(P.shape[:-1]), np.where(P[..., 1] < s_[1], .40, 1.4), np.ones(P.shape[:-1])), -1), axis=-1) / r) * a for s_, r, a in spots), 0, 1); k = w * .95 + (run - .5) * 2.0 + (fine - .5) - .50; a = np.clip(k * 6, 0, 1) * (.3 + .7 * soil); tar = shade(hexs("0a0406", "1a0a0a", "34140e", "5a2a16"), .3 + (fine - .5) * 1.6 + .2 * q.N[..., 1]); c = c * (1 - a[..., None] * .9) + tar * a[..., None] * .9; return over(c, (240, 176, 120), np.clip((q.N @ WET - .5) * 3, 0, 1) * a * (smooth(P, .6, 91) > .66) * .6)
    return f
def surf(B, bone, G, paint, inside, res=None, close=False):
    """a sheet of points G[row, column] as cut faces, lit by the normals of the sheet: for what no limb can be, a face"""
    n, m = G.shape[:2]; du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0); N = nrm(np.cross(du, dv)); C = np.asarray(inside, float); flip = np.sign(((G - C) * N).sum(-1).mean()) or 1; N = N * flip; res = res or getattr(paint, "res", 3); B.seed += 1; seed = B.seed
    for i in range(n - 1):
        for j in range(m - 1):
            def args(u, v, i=i, j=j):
                A = lambda x: (x[i, j] * (1 - u[..., None]) + x[i, j + 1] * u[..., None]) * (1 - v[..., None]) + (x[i + 1, j] * (1 - u[..., None]) + x[i + 1, j + 1] * u[..., None]) * v[..., None]
                return NS(N=nrm(A(N)), s=(i + v) * 1.3, v=(i + v) / (n - 1), L=n * 1.3, th=((j + u) / (m - 1) * 2 - 1) * 1.8, W=8.0, l=np.stack((u, v, u), -1), seed=seed, end=False, u=u)
            K = (G[i, j], G[i, j + 1], G[i + 1, j + 1], G[i + 1, j]); B.face(bone, K, sum(K) / 4 - N[i, j] * 2, paint, args, res, grow=.14)
# ---- the skull, in its own measure: the hole of the neck at 0, face to -z, about 21 high without the jaw
class Skull:
    """at: where its neck hole is; R: how it is turned; k: size"""
    HOLES = ((-3.45, 9.3, 2.75, 2.25, -.30), (3.0, 9.0, 1.75, 1.45, .35), (5.75, 10.6, .95, 1.25, .2), (3.7, 12.6, 1.25, .95, .3), (1.35, 14.4, .75, 1.05, 0), (6.0, 7.5, .65, .75, 0), (5.5, 14.3, .85, .70, .4), (3.2, 16.2, .8, .6, .2))
    def __init__(s, at, R, k): s.at, s.R, s.k = np.array(at, float), R, k
    def __call__(s, *p): return s.at + s.R @ (np.array(p, float) * s.k)
    def back(s, P): return (P - s.at) @ s.R / s.k
    def dirv(s, *p): return s.R @ np.array(p, float)
    def hole(s, x, y):
        """1 in the middle of a socket, 0 at its rim, below 0 outside; the nearest one"""
        out = np.full(np.shape(x), -9.0)
        for hx, hy, a, b, t in s.HOLES: c, z = math.cos(t), math.sin(t); u, v = x - hx, y - hy; out = np.maximum(out, 1 - np.sqrt(((u * c + v * z) / a) ** 2 + ((-u * z + v * c) / b) ** 2))
        n = 1 - np.maximum(np.abs(x) / (.35 + np.clip((6.6 - y) / 3.0, 0, 1) * 1.25), np.abs(y - 4.9) / 1.75); return np.maximum(out, np.where(np.abs(x) < .16, np.minimum(n, -.02), n))
    def build(s, B, open_=16):
        k = s.k; go = B.loft; w_ = lambda *a: [x * k for x in a]; base = bonepaint(.60, .52, .3, 4.4); up, fw = s.dirv(0, 1, 0), s.dirv(0, 0, -1)
        def facepaint(q):
            l = s.back(q.P); x, y = l[..., 0], l[..., 1]; h = s.hole(x, y); front = l[..., 2] < -1.0; c = base(q); c = c * np.where(front & (h > -.34), .62 + .38 * np.clip(-h / .34, 0, 1), 1)[..., None]; c = np.where((front & (h > -.55) & (h < -.26) & (q.N @ up > -.2))[..., None], c * 1.22, c)
            for x0, y0, x1, y1 in ((-1.6, 13.2, -6.4, 16.0), (-1.4, 14.8, -4.6, 18.0), (-2.6, 5.8, -6.0, 3.4), (2.2, 6.2, 5.6, 4.2)): u = np.clip(((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); d = np.hypot(x - x0 - u * (x1 - x0), y - y0 - u * (y1 - y0)) - .28 * np.sin(np.pi * u); c = np.where((front & (d < .12))[..., None], c * .32, np.where((front & (d < .42))[..., None], c * 1.18, c))          # furrows
            return put(c, front & (h > -.02), shade(hexs("020102", "080407", "160b0e", "2c1716"), .55 - .75 * np.clip(h, 0, 1) + .25 * (smooth(q.P, .8, 73) - .5)))
        fp = mat(facepaint, 4.6); fp.soil = .55
        Y = np.array((-.2, 1.6, 3.2, 4.9, 6.6, 8.0, 9.4, 10.8, 12.2, 13.8, 15.4, 17.0, 18.2, 19.0)); wd = np.interp(Y, (-.2, 1.6, 3.2, 5, 6.8, 8.4, 10.4, 13, 15.5, 18, 20.2), (4.3, 4.8, 4.7, 6.0, 8.1, 8.3, 7.0, 7.8, 7.3, 5.6, 3.6)); dp = np.interp(Y, (-.2, 1.6, 3.2, 5, 7, 9, 11, 13, 16, 18, 20.2), (10.4, 10.6, 10.0, 8.8, 7.8, 7.2, 8.0, 7.8, 6.4, 3.4, .8)); A = np.radians(np.array((-104, -84, -66, -52, -40, -29, -18, -7, 0, 7, 18, 29, 40, 52, 66, 84, 104)))
        G = np.empty((len(Y), len(A), 3))
        for i, y in enumerate(Y):
            for j, a in enumerate(A):
                x = wd[i] * math.copysign(abs(math.sin(a)) ** .86, a); z = -dp[i] * math.copysign(abs(math.cos(a)) ** .80, math.cos(a)); h = float(s.hole(np.array(x), np.array(y))) if z < 0 else -1; z += 2.6 * np.clip(h * 1.6 + .10, 0, 1)
                brow = math.exp(-((y - 11.7 - (.30 * abs(x) - .9) * (1 if x < 0 else .5)) / .85) ** 2) * (abs(x) < 7) * (.4 + .6 * min(1, abs(x) / 1.5)) * (h < .02); z -= 1.25 * brow * (z < 0); z -= .8 * math.exp(-(x / 1.0) ** 2 - ((y - 7.3) / 1.3) ** 2); z += .7 * math.exp(-((abs(x) - 5.2) / 1.4) ** 2 - ((y - 4.4) / 1.3) ** 2); G[i, j] = s(x, y, z)
        surf(B, "skull", G, fp, s(0, 9, 0))
        B.occ.append(("skull", s.R, s(0, 0, 0), np.array((-7.0, 1, -3.2)) * k, np.array((7.4, 18, 6)) * k))
        # the head drawn out backwards, as they bound the heads of the royal children
        go("skull", [s(0, 11.0, -3.4), s(0, 11.4, -.4), s(0, 12.2, 4.5), s(0, 15.0, 10), s(0, 19.0, 15.4), s(0, 22.8, 19.2), s(0, 24.8, 20.8)], w_(11.0, 15.0, 15.8, 13.8, 10.2, 6.0, 2.4), base, w_(13.0, 16.4, 16.2, 13.2, 9.8, 6.0, 2.4), 9, up, smooth=8)
        for t0, w, d in ((s(0, 14.0, 8.2), 15.0, 14.6), (s(0, 17.8, 13.8), 11.8, 11.6)): ax = s.R @ unit(V(0, .52, .85)); go("skull", [t0 - ax * .75 * k, t0 + ax * .75 * k], w_(w, w * .94), goldpaint(.55, lines=.75), w_(d, d * .94), 9, up)                                                       # gold bands round it
        for e in (-1, 1):
            go("skull", [s(6.6 * e, 6.4, -5.2), s(8.4 * e, 6.7, -2.6), s(8.7 * e, 6.8, .6), s(7.2 * e, 7.4, 3.4)], w_(2.3, 1.7, 1.3, 1.6), base, w_(1.5, 1.1, 1.0, 1.4), 5, up, solid=False)                                                                                            # cheek arch, with air behind it
            hx = 3.45 if e < 0 else 3.0; r0 = 2.7 if e < 0 else 1.8; go("skull", [s(e * .5, 10.9 if e < 0 else 10.2, -8.6), s(e * hx, 12.0 if e < 0 else 10.9, -8.8), s(e * (hx + r0), 13.4 if e < 0 else 11.8, -6.6), s(e * (hx + r0 + 1.0), 13.6 if e < 0 else 11.6, -4.2)], w_(1.0, 1.9, 1.7, .9), base, w_(1.6, 2.0, 1.8, 1.0), 5, fw, (.8, 0), solid=False)            # the scowl
        gum = mat(lambda q: over(shade(BLACK_, .30 + .3 * (np.cos(q.s * 2.6 / k)) * .4 + .4 * (smooth(q.P, 1, 75) - .5)), (70, 20, 18), .25 * (smooth(q.P, 1.5, 77) > .5)), 4)
        arc = lambda a, w, d, z0: (w * math.sin(a), -d * math.cos(a) + z0)
        go("skull", [s(*(lambda p: (p[0], -.1, p[1]))(arc(a, 4.7, 7.2, -3.0))) for a in np.linspace(-1.55, 1.55, 8)], w_(*[1.7] * 8), gum, w_(*[1.7] * 8), 4, up, solid=False); go("skull", [s(0, .4, -9.2), s(0, .8, -5), s(0, 1.4, .5)], w_(6.0, 7.0, 6.0), pitch(.35), w_(.5, .7, .6), 4, up)
        def tooth(b, at, d, L, r, gold=False, bend=0): p = np.array(at, float); d = np.array(d, float); F = s if b == "skull" else s.jaw; go(b, [F(*(p - d * .15 * L)), F(*(p + d * L * .55 + V(0, 0, bend))), F(*(p + d * L + V(0, 0, bend * 2.6)))], w_(r * 1.05, r * .82, .10), toothpaint(gold), w_(r * 1.15, r * .9, .10), 4, fw, solid=False)
        for i, (a, L, r, g) in enumerate(((-1.35, 2.0, 1.1, 0), (-1.08, 2.7, 1.2, 0), (-.80, 5.9, 1.75, 0), (-.50, 2.3, 1.2, 1), (-.24, 3.0, 1.25, 0), (.03, 2.2, 1.15, 0), (.27, 3.3, 1.25, 0), (.53, 2.1, 1.2, 0), (.80, 4.4, 1.7, 1), (1.10, 2.9, 1.2, 0), (1.36, 1.7, 1.05, 0))): x, z = arc(a, 4.7, 7.2, -3.0); tooth("skull", (x, -.4, z), (x * .035, -1, -.05), L, r, g, .28 if L > 4 else .05)
        # the jaw
        hinge = V(0, 5.2, .6); O = rx(-open_); s.jaw = lambda *p: s(*(hinge + O @ (np.array(p, float) - hinge))); s.hinge = s(*hinge); J = s.jaw
        for e in (-1, 1): go("jaw", [J(7.3 * e, 5.6, .8), J(7.5 * e, 2.4, .9), J(7.1 * e, -1.6, .4), J(6.3 * e, -3.6, -1.4)], w_(1.6, 3.2, 3.8, 2.6), base, w_(1.2, .9, 1.0, 1.5), 4, s.dirv(e, 0, 0), solid=False)
        go("jaw", [J(x, y, z) for x, y, z in ((-6.6, -2.8, .2), (-6.1, -3.7, -3.0), (-5.0, -4.2, -6.4), (-2.9, -4.7, -9.4), (0, -4.9, -10.5), (2.9, -4.7, -9.4), (5.0, -4.2, -6.4), (6.1, -3.7, -3.0), (6.6, -2.8, .2))], w_(2.4, 2.5, 2.6, 3.0, 3.4, 3.0, 2.6, 2.5, 2.4), base, w_(1.5, 1.6, 1.7, 1.9, 2.1, 1.9, 1.7, 1.6, 1.5), 5, up, solid=False)
        for a, L, r, g in ((-1.30, 1.7, 1.0, 0), (-1.02, 3.6, 1.45, 0), (-.72, 2.0, 1.1, 0), (-.42, 2.6, 1.1, 0), (-.13, 1.8, 1.05, 1), (.15, 2.5, 1.1, 0), (.45, 1.9, 1.05, 0), (.74, 2.3, 1.1, 0), (1.02, 4.3, 1.5, 0), (1.30, 1.9, 1.0, 0)): x, z = arc(a, 4.9, 7.4, -2.6); tooth("jaw", (x, -3.6, z), (x * .03, 1, 0), L, r, g, .12 if L > 3 else 0)
        # behind the teeth it is dark, and something lies in there
        go("jaw", [J(0, -3.4, -9.0), J(0, -3.7, -5), J(0, -3.0, -.2)], w_(5.4, 9.0, 11.0), pitch(.30), w_(.6, .7, .6), 4, up); go("skull", [s(0, .6, .2), s(0, -3.0, .9), s(0, -6.8, .4)], w_(11.5, 11.0, 8.0), pitch(.24), w_(.8, .8, .5), 4, fw, solid=False); go("jaw", [J(.3, -2.0, -.6), J(-.3, -2.2, -4.0), J(.5, -1.8, -7.2), J(1.3, -.6, -9.6)], w_(3.6, 3.4, 2.4, .5), tendrilpaint(.40), w_(1.8, 1.7, 1.2, .4), 5, up, smooth=5, solid=False)
        # circlet and serpent
        for a0, a1 in zip(np.linspace(-1.75, 1.75, 9)[:-1], np.linspace(-1.75, 1.75, 9)[1:]):
            p = [s(7.9 * math.sin(a), 16.0 + .4 * math.cos(a), -7.2 * math.cos(a) + .2) for a in (a0, a1)]; go("skull", p, w_(.9, .9), goldpaint(.54), w_(2.2, 2.2), 4, up, turn=.5, solid=False)
        for a in (-1.1, -.55, .55, 1.1): p = V(8.3 * math.sin(a), 16.0 + .4 * math.cos(a), -7.6 * math.cos(a) + .2); go("skull", [s(*(p - (0, .75, 0))), s(*(p + (0, .75, 0)))], w_(1.3, 1.3), mat(lambda q: shade(LAPIS_, .62 + .3 * q.N[..., 1] + .4 * (smooth(q.P, .7, 79) - .5)), 5), w_(.7, .7), 4, fw, solid=False)
        go("skull", [s(0, 15.6, -7.5), s(0, 17.4, -8.9), s(0, 19.6, -8.9), s(0, 21.6, -8.1), s(0, 23.0, -8.6), s(0, 23.3, -10.6)], w_(1.5, 2.2, 3.6, 2.6, 1.7, .9), goldpaint(.60, lines=.8), w_(1.3, 1.2, 1.0, 1.0, 1.4, .8), 6, fw, smooth=7, solid=False)
        for hx, hy, r in ((-3.45, 9.2, .85), (3.0, 9.0, .60), (5.6, 10.6, .36), (3.7, 12.6, .42), (1.35, 14.4, .30)):                                                            # what still looks out of it
            z = -4.9 if hx < 0 else -5.5 if r > .5 else -4.9 if hx > 5 else -5.5; c = s(hx, hy, z); X, U = s.dirv(1, 0, 0) * r * k, s.dirv(0, 1, 0) * r * k; B.face("skull", (c - X - U, c + X - U, c + X + U, c - X + U), c - fw, ember(), lambda u, v: NS(N=np.broadcast_to(fw, u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 7)
        return s
LEAN = True
class Skin(Body):
    """one side less on every limb, three on what is thin, no rings where nothing bends: the paint is what makes it round. LEAN = False gives the heavy body"""
    def loft(s, bone, pts, W, paint, D=None, sides=6, F=(0, 0, -1), dome=(0, 0), **k):
        if LEAN and bone not in ("skull",):
            big = float(np.max(W)); n = {4: 4 if big > 1.35 else 3, 5: 4, 6: 5, 7: 6, 8: 6, 9: 7}.get(sides, sides); g = math.sqrt(math.cos(math.pi / sides) / math.cos(math.pi / n)); W = np.array(W, float) * g; D = None if D is None else np.array(D, float) * g; sides = n
            if len(bone) == 4 and bone[0] in "ft" and len(pts) == 5 and bone[2] in "abc": W = np.broadcast_to(W, 5); i = [0, 2, 4] if W[-1] > .5 else [0, 2, 3, 4]; pts = [pts[a] for a in i]; W = W[i] * ((1.2, 1.15, 1.2) if len(i) == 3 else (1.1, 1.05, 1.0, 1.0))
            if len(pts) == 7 and not k: i = [0, 1, 3, 5, 6]; pts = [pts[a] for a in i]; W = W[i] * (1, 1, 1.12, 1, 1); D = D[i] * (1, 1, 1.12, 1, 1)
            if big < 3: dome = tuple(0 if d < .9 else d for d in dome)
        return Body.loft(s, bone, pts, W, paint, D, sides, F, dome, **k)
# ---- the king
class King:
    ARM = {-1: ((-14, 76, .5), (-24, 57, 6), (-24.5, 36, -4)), 1: ((14, 76, .5), (25.5, 58, 7), (25, 45, -11.5))}
    LEG = {-1: ((-5.8, 45.5, 3), (-10.5, 27, -5.5), (-9.0, 10.5, 6.5), (-10.0, 2.4, -.6)), 1: ((5.8, 45.5, 3), (9.6, 26.8, -3), (8.6, 10.5, 9.5), (9.4, 2.4, 2.4))}
    SPINE = ((0, 45, 4.5), (0, 53, 7.6), (0, 62, 8.8), (0, 70.5, 6.4), (0, 77, 1.2), (0, 81.5, -4.6))
    def __init__(s, paint=True): s.S = Skeleton(); s.B = Skin((-60, -4, -48), (60, 112, 60), .9); s.frame(); s.flesh(); s.B.prune(); s.drop() ; s.B.last = dust(s.spots); (s.B.paint() and s.crumbs() and s.B.few(180)) if paint else None
    def frame(s):
        a = s.S.add; P = [V(*p) for p in s.SPINE]; a("hips", None, P[0], P[1]); a("spine1", "hips", P[1], P[2]); a("spine2", "spine1", P[2], P[3]); a("chest", "spine2", P[3], P[4]); a("neck", "chest", P[4], P[5]); a("sun", "chest", V(0, 76.5, 7.6), V(0, 89.5, 5.0))
        s.fing = {}
        for e, n in ((-1, "R"), (1, "L")):
            J = [V(*p) for p in s.ARM[e]]; a("clav" + n, "chest", (e * 2, 75, 3), J[0], (0, 0, -1)); a("upper" + n, "clav" + n, J[0], J[1]); a("fore" + n, "upper" + n, J[1], J[2])
            if e < 0: fw, bk = unit(V(.05, -1, -.22)), unit(V(-1, 0, -.15)); th = V(0, -.1, -1)                              # the empty hand hangs, palm to the thigh
            else: fw, bk = unit(V(-.10, -.12, -1)), unit(V(1, .1, -.1)); th = V(0, 1, -.1)                                  # the other is a fist round the spine, thumb above
            sd = unit(th - fw * (th @ fw)); bk = unit(bk - fw * (bk @ fw) - sd * (bk @ sd)); w = J[2]; a("hand" + n, "fore" + n, w, w + fw * 5.4, bk); F = []
            for i in range(4):
                p = w + fw * (5.2 - .3 * abs(i - 1.5)) + sd * (2.1 - 1.45 * i); L = ((4.6, 3.5, 2.6), (5.0, 3.9, 2.8), (4.7, 3.6, 2.7), (3.9, 3.0, 2.3))[i]; fan = (.16, .05, -.06, -.18)[i]; bend = (12, 26, 22) if e < 0 else (58, 82, 62); ang = 0; row = []; ax = np.cross(fw, -bk); d0 = unit(fw + sd * (fan if e < 0 else 0))
                for j in range(3): ang += bend[j]; d = spin(ax, ang) @ d0; row.append(a(f"f{i}{'abc'[j]}{n}", row[-1] if row else "hand" + n, p, p + d * L[j], spin(ax, ang) @ bk)); p = p + d * L[j]
                F.append(row)
            p = w + fw * 2.0 + sd * 2.2; row = []; d = unit(sd * .8 + fw * .7 - bk * .35)
            for j, L in enumerate((3.4, 3.0, 2.4)): row.append(a(f"t{'abc'[j]}{n}", row[-1] if row else "hand" + n, p, p + d * L, bk)); p = p + d * L; d = unit(d + fw * .25 - bk * (.45 if e > 0 else .15) - (sd * .5 if e > 0 else 0))
            s.fing[n] = (F, row, fw, bk, sd)
            hp, kn, hk, ft = [V(*p) for p in s.LEG[e]]; a("thigh" + n, "hips", hp, kn); a("shin" + n, "thigh" + n, kn, hk); a("meta" + n, "shin" + n, hk, ft); a("foot" + n, "meta" + n, ft, ft + (0, -1, -8), (0, 1, 0))
        F, _, fw, bk, sd = s.fing["L"]; g = V(*s.ARM[1][2]) + fw * 6.3 - bk * 2.3; s.grip = g; up = unit(V(-.02, 1, -.10)); s.rod = up                                   # the torn spine runs through the fist
        a("scep", "handL", g, g + up * 5, (0, 0, -1)); a("sc1", "scep", g + up * 5, g + up * 9); a("sc2", "sc1", g + up * 9, g + up * 13); top = g + up * 13.6; s.skull = Skull(top, ry(6) @ rx(4), .92); a("skull", "sc2", top, s.skull(0, 12, 0)); a("jaw", "skull", s.skull(0, 5.2, .6), s.skull(0, -4, -9))
        q = [g - up * 3.5, g - up * 7.5 + (.4, 0, .8), g - up * 11.2 + (1.4, 0, 2.2), g - up * 14.0 + (2.8, 0, 4.0)]; a("tail1", "scep", q[0], q[1]); a("tail2", "tail1", q[1], q[2]); a("tail3", "tail2", q[2], q[3]); s.tail = q
        # tendrils in the neck, cloth
        s.tend = []
        for i, pts in enumerate((((.6, 81, -5), (3.6, 86, -7.5), (2.0, 91.5, -9), (5.4, 95.5, -12), (9.6, 95, -14)), ((-.8, 81, -4.6), (-3.8, 85, -5), (-6.6, 89, -9), (-5.0, 91.6, -14), (-1.6, 90, -17)), ((.1, 81.4, -5.6), (-.8, 86.5, -9.5), (1.4, 86, -14.5), (.4, 82, -17.6), (-1.6, 79, -17)))): row = []; [row.append(a(f"n{i}{j}", row[-1] if row else "neck", pts[j], pts[j + 1])) for j in range(4)]; s.tend.append((row, [V(*p) for p in pts]))
        s.cape = {}
        for c in range(5):
            row = []
            for r in range(4): row.append(a(f"cape{c}{r}", row[-1] if row else "chest", s.capeat(c / 4, r / 4), s.capeat(c / 4, (r + 1) / 4), (0, 0, 1)))
            s.cape[c] = row
        for n, e in (("R", -1), ("L", 1)): row = []; [row.append(a(f"stole{n}{r}", row[-1] if row else "chest", s.stole(e, .5, r / 3), s.stole(e, .5, (r + 1) / 3))) for r in range(3)]
        s.kiltbones = {}
        for name, t in (("F", 0.0), ("R", -.36), ("L", .36), ("B", 1.0)): row = []; [row.append(a(f"kilt{name}{r}", row[-1] if row else "hips", s.kilt(t, r / 3), s.kilt(t, (r + 1) / 3))) for r in range(3)]
    def drop(s):
        """faces no move ever shows (slim.py finds them)"""
        import json; f = HERE / "models" / "unseen_1.json"; d = json.loads(f.read_text()) if f.exists() else {}
        if d.get("of") == len(s.B.quads): k = set(d["faces"]); gone = {id(s.B.quads[i]) for i in k}; s.B.quads = [q for i, q in enumerate(s.B.quads) if i not in k]; s.webs = [{a: q for a, q in w.items() if id(q) not in gone} for w in s.webs]
        elif d: print("unseen_1.json is old: run slim.py")
    def crumbs(s):
        """a scrap of cloth that hangs on nothing above it falls: gone"""
        from scipy.ndimage import label
        for grid in s.webs:
            for (i, j), q in sorted(grid.items()):
                if i == 0 or (i - 1, j) not in grid: continue
                ok = ~np.isnan(q.tex[..., 0]); L, n = label(ok, np.ones((3, 3))); a = grid[i - 1, j].tex; low = ~np.isnan(a[:, -4:, 0]).all(1) if a.shape[1] > 4 else np.ones(len(a), bool); low = np.interp((np.arange(len(q.tex)) + .5) / len(q.tex), (np.arange(len(a)) + .5) / len(a), np.convolve(low.astype(float), np.ones(3), "same")) > .3; touch = set(L[:, :3][low].ravel()) - {0}; keep = np.isin(L, list(touch)) if touch else np.zeros(L.shape, bool); q.tex[~keep] = np.nan
        return True
    # shapes of cloth: (across 0..1, down 0..1)
    def capeat(s, u, v, fold=0.0):
        x = (u * 2 - 1); a = abs(x); w = 19.0 + 9.5 * v ** 1.3; e = a ** 3; return V(x * w, 80.6 - 4.2 * a ** 2 - (78.5 - 9 * a) * v, 8.5 + 4.5 * (1 - x * x) - 8.5 * e * (1 - min(1, v * 2.2)) + 4.0 * math.sin(math.pi * min(1, v * 1.3)) * (1 - x * x) + 15 * v ** 2.0 * (1 - .4 * x * x))
    def stole(s, e, u, v): return V(e * (9.6 + 7.6 * u + .8 * v), 79.0 - 1.5 * u - (43 - 6 * u) * v, -3.2 - 6.0 * math.sin(min(1, v * 2.4) * math.pi / 2) + 3.2 * u + 2.6 * v)
    def kilt(s, t, v): """t: -1..1 round the hips, 0 in front"""; a = t * math.pi; w, d = 11.4 + 6.4 * v, 7.4 + 6.8 * v; return V(w * math.sin(a), 48.0 - 33 * v * (1 - .12 * abs(math.sin(a))) - 1.6 * math.cos(a) * (1 - v), 3.6 - d * math.cos(a))
    def flesh(s):
        B, S = s.B, s.S; go = B.loft; bn, gb = bonepaint(.54), bonepaint(.60, .42); s.spots = [(V(0, 80, -5), 15, 1.15), (V(0, 66, -4), 11, .6), (s.skull(0, 0, -2), 9, .75), (s.grip, 7, .6)]
        P = [V(*p) for p in s.SPINE]; from flesh import curve; C = curve(P, 60); name = lambda y: "hips" if y < 53 else "spine1" if y < 62 else "spine2" if y < 70.5 else "chest" if y < 77 else "neck"
        # ---- spine
        for k in range(15):
            i = int(1 + k * 57 / 14); c = C[i]; u = unit(C[min(59, i + 2)] - C[max(0, i - 2)]); f = unit(np.cross(V(1, 0, 0), u)); f = f if f[2] < 0 else -f; b = name(c[1]); w = 4.6 - .9 * abs(k - 6) / 8; go(b, [c - u * 1.35, c, c + u * 1.35], [w, w * .74, w], gb, [w * .95, w * .72, w * .95], 6, f)
            L = 3.4 + 2.2 * math.sin(math.pi * k / 14); go(b, [c - f * 1.6, c - f * (2 + L) - u * 1.8], [1.3, .4], bn, [2.6, .7], 4, u, solid=False)
            if 2 < k < 13: [go(b, [c - f * .5, c + V(e * 4.4, 0, 0) - f * 1.6 + u * .6], [1.6, .7], bn, 1.0, 3, u, solid=False) for e in (-1, 1)]
        # ---- ribs: too many, too long, bent like fingers, not one closed
        for k, (y, w, reach_, dip) in enumerate(((75.5, 7.6, .30, 2.0), (72.6, 10.4, .26, 4.0), (69.4, 12.0, .24, 6.0), (66.0, 12.8, .28, 7.4), (62.6, 12.6, .36, 8.2), (59.4, 11.6, .46, 8.0), (56.4, 9.8, .62, 6.6))):
            i = int(np.argmin(np.abs(C[:, 1] - y))); c = C[i]; b = name(c[1])
            for e in (-1, 1):
                cut = {(3, 1): .56, (5, -1): .66, (1, -1): .8}.get((k, e), 1.0); A = np.linspace(2.75, reach_, 9)[:max(3, round(9 * cut))]; Q = [V(e * w * math.sin(a) ** .9, y - dip * ((2.75 - a) / 2.4) ** 1.5, c[2] - 7.0 - 7.4 * math.cos(a) * 1.0) for a in A]; n = len(Q); T = np.linspace(0, 1, n); go("chest" if y > 62 else "spine2" if y > 58 else "spine1", Q, 1.5 + .7 * np.sin(np.pi * T) - (.9 * T ** 3 if cut == 1 else 0), gb if k % 2 else bn, 1.0 + .3 * np.sin(np.pi * T), 3, (0, 1, 0), smooth=min(n, 5), solid=k % 2 == 0)
        # something red has begun to live in there
        for pts, w in ((((0, 73, 1), (3, 68, -4), (-2, 64, -5.5), (-4.6, 60, -1), (0, 55, 3)), 2.2), (((1, 74, 0), (-4, 70, -5), (1.5, 66.5, -7), (4.6, 61, -2.5), (1, 54, 4)), 1.9), (((-1, 70, 3), (-6, 66, 0), (-8.6, 61, -5), (-5.8, 56.5, -9), (-3.4, 54, -8)), 1.2)): go("spine2", [V(*p) for p in pts], [w * .8, w, w * 1.15, w, w * .4], tendrilpaint(), None, 5, (0, 0, -1), smooth=8, solid=False)
        # ---- pelvis
        for e in (-1, 1):
            go("hips", [V(e * 1.4, 46, 6.5), V(e * 5.4, 50.8, 6.0), V(e * 9.6, 50.6, 2.4), V(e * 9.6, 47.4, -.8), V(e * 6.6, 45.4, .6)], [3.0, 8.0, 7.6, 5.0, 4.2], gb, [1.8, 1.4, 1.3, 1.6, 3.6], 6, (0, .4, 1), smooth=6); go("hips", [V(e * 6.4, 45, .8), V(e * 3.4, 42.6, -2.8), V(0, 42.2, -3.8)], [3.4, 2.0, 2.4], bn, 2.0, 5, (0, 0, -1)); go("clav" + "RL"[e > 0], [V(e * .8, 73.8, -6.8), V(e * 6, 76.6, -6.6), V(e * 13, 78, -.8)], [2.0, 1.5, 2.6], gb, None, 5, (0, 1, 0), (.7, .7), smooth=5)
            n = "RL"[e > 0]; go("clav" + n, [V(e * 4, 74.6, 9.4), V(e * 8.6, 71, 10.6), V(e * 7.4, 64, 12.2)], [4.4, 7.6, 1.0], bn, [1.2, 1.2, .8], 5, (0, .3, 1)); go("clav" + n, [V(e * 5, 75, 9.4), V(e * 11, 78.6, 5), V(e * 15, 78.4, 0)], [1.6, 2.2, 3.4], gb, [1.4, 1.6, 1.8], 5, (0, 1, 0))
        s.limbs(go, bn, gb); s.royal(go, bn, gb); s.cloth(); s.sceptre(go, bn, gb)
        for (row, pts), w in zip(s.tend, (2.3, 1.9, 1.7)):
            W = np.linspace(w, .35, 5); [go(b, [pts[j], (pts[j] + pts[j + 1]) / 2 + V(.2, .2, 0), pts[j + 1]], [W[j], (W[j] + W[j + 1]) / 2, W[j + 1]], tendrilpaint(), None, 5, (0, .4, -1), (.8, .8 if j < 3 else 0), solid=False) for j, b in enumerate(row)]
        go("neck", [V(0, 77.4, 1), V(0, 80, -2.6), V(0, 82.2, -5.4)], [6.6, 5.8, 4.4], tendrilpaint(.30), [6, 5.4, 4.0], 7, (0, 0, -1), (0, .7)); [go("neck", [p, p + V(x * .22, 2.0, -1.4), p + V(x * .35, h, -2.6)], [2.0, 1.4, .3], bonepaint(.66), 1.0, 4, (x, 0, -1), solid=False) for x, h, p in ((-2.2, 4.4, V(-2.2, 80.6, -4.4)), (2.1, 3.2, V(2.1, 80.8, -4.6)), (.4, 5.2, V(.4, 80.6, -2.0)), (-1.4, 2.6, V(-1.4, 80.4, -6.8)))]
    def limbs(s, go, bn, gb):
        S = s.S
        def long(b, p, q, w, f=(0, 0, -1), sides=6, thin=.60, bow=0.0, paint=None, k=1.0):
            d = q - p; f = V(*f); T = (-.04, .02, .15, .5, .84, .97, 1.04); X = (.6, 1.20, thin * 1.15, thin, thin * 1.02, 1.12, .6); go(b, [p + d * t + f * bow * math.sin(math.pi * min(1, max(0, t))) for t in T], [w * x for x in X], paint or bn, [w * k * x for x in (.6, 1.0, thin * 1.1, thin, thin, 1.0, .6)], sides, f)
        for e, n in ((-1, "R"), (1, "L")):
            J = [V(*p) for p in s.ARM[e]]; long("upper" + n, J[0], J[1], 4.4, (0, .3, -1), bow=.6, paint=gb); d = unit(J[2] - J[1]); o = unit(np.cross(d, V(0, 0, -1) if abs(d[2]) < .8 else V(0, 1, 0))); f = np.cross(o, d)
            go("fore" + n, [J[1] - d * 2.6 + o * .5, J[1] + d * .8 + o * .8, J[1] + d * 6 + o * 1.5, J[1] + d * 13 + o * 1.5, J[2] + o * .9], [1.8, 3.8, 2.0, 1.7, 2.6], bn, [1.8, 3.4, 2.0, 1.7, 2.2], 6, f); go("fore" + n, [J[1] + d * 1.0 - o * 1.3, J[1] + d * 6 - o * 1.7, J[1] + d * 13 - o * 1.6, J[2] - o * .8], [2.6, 1.4, 1.6, 2.6], gb, [2.4, 1.4, 1.5, 2.2], 5, f)
            L = float(np.linalg.norm(J[2] - J[1])); go("fore" + n, [J[1] + d * L * t for t in (.28, .50, .70)], [5.0, 4.9, 4.7], wrappaint(.52, .43), [3.4, 3.4, 3.3], 7, f, solid=False); go("fore" + n, [J[1] + d * L * t for t in (.72, .76, .92, .96)], [6.4, 5.8, 5.4, 5.9], goldpaint(.55, lines=1.5), [5.0, 4.6, 4.3, 4.7], 8, f)
            F, th, fw, bk, sd = s.fing[n]; w = J[2]; go("hand" + n, [w - fw * .3, w + fw * 1.8], [3.6, 4.8], bn, [2.4, 2.3], 6, bk)
            for row in F:
                h = S[row[0]]["head"]; k = (h - w) @ sd; go("hand" + n, [w + fw * 1.4 + sd * k * .55, h - fw * 2 + bk * .3, h], [1.4, 1.0, 1.8], bn, [1.5, 1.1, 1.8], 5, bk)
            for row, t in [(r, 0) for r in F] + [(th, 1)]:
                for j, b in enumerate(row):
                    p, q = S[b]["head"], S[b]["tail"]; u = unit(q - p); fr = S[b]["F"][:, 2]; w0 = (1.95, 1.7, 1.45)[j] * (1.1 if t else 1)
                    if j < 2: go(b, [p - u * .35, p + u * .5, (p + q) / 2, q - u * .3, q + u * .2], [w0 * .8, w0 * 1.08, w0 * .66, w0 * .95, w0 * .6], bn, None, 5, fr, solid=False)
                    else: go(b, [p - u * .5, p + u * .2, q, q + u * 2.4 - fr * .3, q + u * 5.2 - fr * 1.5], [w0 * 1.0, w0 * 1.16, w0 * .98, w0 * .62, .12], goldpaint(.60, 4, .9), None, 5, fr, solid=False)                                                   # gold stalls, as they were buried with, and sharpened
            hp, kn, hk, ft = [V(*p) for p in s.LEG[e]]; long("thigh" + n, hp, kn, 5.0, (0, .4, -1), bow=.9, paint=gb); d0, d1, d2 = unit(kn - hp), unit(hk - kn), unit(ft - hk); o = unit(d0 - d1); x = unit(np.cross(d0, d1)); go("thigh" + n, [kn + o * 1.7 - d0 * 1.6, kn + o * 2.6, kn + o * 1.9 + d1 * 1.5], [1.2, 3.4, 1.4], gb, [.8, 1.4, .8], 6, o, (.6, .6)); long("shin" + n, kn + x * .4, hk, 4.0, o, bow=.7); go("shin" + n, [kn - x * 2.0 + d1 * 2, (kn + hk) / 2 - x * 2.2, hk - x * 1.3 - d1 * .5], [1.7, 1.2, 1.9], bn, None, 5, o)
            L = float(np.linalg.norm(hk - kn)); go("shin" + n, [kn + d1 * L * t - x * .4 for t in (.42, .62, .84)], [5.0, 4.4, 4.2], wrappaint(.50, .44), [3.6, 3.4, 3.4], 7, o, solid=False); go("shin" + n, [kn + d1 * L * t - x * .3 + o * .5 for t in (.10, .16, .38, .42)], [6.0, 5.8, 5.0, 5.4], goldpaint(.50, lines=2.4), [4.6, 4.6, 4.2, 4.6], 7, o); long("meta" + n, hk, ft, 3.6, (0, 0, -1), thin=.72); go("meta" + n, [hk - d2 * 3.4 + (0, .2, .8), hk + d2 * .8], [1.8, 2.6], bn, None, 5, (0, 0, 1), (.7, 0))
            for i in (-1, 0, 1):
                y = ft + V(i * 2.7 + e * .4, -.7, -5.2 - (i == 0) * 1.4); go("foot" + n, [ft + V(i * .9, .1, 0), y], [2.0, 1.8], bn, None, 5, (0, 1, 0)); z = y + V(i * .8, -.1, -3.2); go("foot" + n, [y, z], [1.8, 1.5], bn, None, 5, (0, 1, 0), solid=False); go("foot" + n, [z + (0, 0, .5), z + V(i * .3, .5, -1.6), z + V(i * .7, -1.0, -4.6)], [1.8, 1.6, .12], goldpaint(.55, 4, .9), None, 5, (0, 1, 0), solid=False)
    def royal(s, go, bn, gb):
        """collar, belt, the broken sun"""
        B = s.B; m = 13; G = np.empty((3, m, 3)); T = np.linspace(-2.05, 2.05, m)
        for i, r in enumerate((0, .55, 1.0)):
            for j, a in enumerate(T): R = 6.6 + 8.0 * r; G[i, j] = V(R * 1.12 * math.sin(a), 80.6 - 1.2 * r - (6.2 * r + 1.6) * max(0, math.cos(a)) ** .8 - 1.0 * r * (1 - math.cos(a)) * .5, -1.6 - (4.6 + 3.8 * r) * math.cos(a))
        cp = collarpaint(); surf(B, "chest", G[:, :8], cp, (0, 74, 2)); surf(B, "chest", G[:, 9:], cp, (0, 74, 2)); g2 = G[:, 8:10] + np.array([[[.3, -.5, -.2]] * 2, [[.8, -2.4, -.4]] * 2, [[1.0, -4.2, .4]] * 2]); surf(B, "chest", g2, cp, (0, 70, 2))                                      # one plate has slipped
        ring = [s.kilt(t, 0) + V(0, .3, 0) for t in np.linspace(-1, 1, 13)]; go("hips", ring, 1.3, goldpaint(.52, lines=1.6), 3.0, 4, (0, 1, 0), solid=False); go("hips", [V(0, 49.6, -4.4), V(0, 47, -5.2), V(0, 43.6, -5.0)], [6.0, 7.0, 3.0], goldpaint(.60), [1.6, 2.0, 1.2], 8, (0, 0, -1), (.6, .4)); go("hips", [V(0, 48.4, -6.0), V(0, 45.6, -6.1)], [3.0, 3.0], mat(lambda q: shade(LAPIS_, .60 + .4 * q.N[..., 1] + .5 * (smooth(q.P, 1, 95) - .5)), 4), [1.2, 1.2], 6, (0, 0, -1), (.8, .8))
        c, R = V(0, 89.5, 4.6), 14.0; at = lambda a, r: c + V(r * math.sin(a), r * math.cos(a) * .98, -r * math.cos(a) * .16); N = 18; gone = (3, 4)                                                                                   # the sun behind the empty place, with a piece out of it
        for i in range(N):
            if i in gone: continue
            a0, a1 = (2 * math.pi * (i + k) / N for k in (-.02, 1.02)); go("sun", [at(a0, R), at(a1, R)], 3.2, goldpaint(.52), 2.0, 4, (0, .16, 1), turn=.5, solid=True)
        for i in range(24):
            a = 2 * math.pi * i / 24 + .13; L = (6.4, 3.6)[i % 2] * (1 + .25 * math.sin(i * 7.7))
            if .95 < a < 1.75 or 2.75 < a < 3.6: continue
            if i in (9, 17): L *= .45
            go("sun", [at(a, R + .8), at(a + .02 * math.sin(i * 3), R + .8 + L)], [1.9, .25], goldpaint(.60, lines=0), [1.2, .25], 3, (0, .16, 1), solid=False)
        for e in (-1, 1): go("sun", [V(e * 6.5, 74, 8.4), V(e * 7.4, 77.5, 7.6), at(math.pi - e * .52, R)], [2.2, 1.8, 2.2], goldpaint(.46), 1.4, 5, (0, 0, 1))
        for e, n in ((-1, "R"), (1, "L")):                                                                       # shoulders: three plates like the wing of a vulture, laid one on the other
            for i in range(3): p = V(e * (11.0 + 3.2 * i), 80.8 - 1.7 * i ** 1.45, .6); go("clav" + n, [p - V(e * 1.6, -.6, 0), p + V(e * 2.4, -.6, 0), p + V(e * 5.4, -3.6, 0), p + V(e * 6.6, -7.0, 0)], [10.5 - i * .6, 12.4 - i * .7, 11.0 - i, 5.0 - i * .8], goldpaint(.40 + .05 * i, lines=0) if i != 1 else mat(lambda q: put(shade(LAPIS_, .42 + .3 * q.N[..., 1] + .5 * (smooth(q.P, 1.2, 97) - .5)), np.mod(q.l[..., 0] / 2.1, 1) < .24, shade(GOLD_, .50 + .3 * q.N[..., 1])), 3.4), [1.0, 1.1, 1.0, .6], 4, unit(V(e * .5, 1, 0)), solid=False)
    def cloth(s):
        B = s.B; s.webs = []
        def web(f, U, Vs, bone, paint, front, folds=0.0):
            G = np.array([[f(u, v) + (V(0, 0, folds * (1 if j % 2 else -1) * (.35 + .9 * v)) if folds else 0) for j, u in enumerate(U)] for v in Vs])
            grid = {}; s.webs.append(grid)
            for i in range(len(Vs) - 1):
                for j in range(len(U) - 1):
                    b_ = lambda j_, i_: bone((U[j_] + U[j_ + 1]) / 2, (Vs[i_] + Vs[i_ + 1]) / 2); me = b_(j, i); x0 = .32 if j and b_(j - 1, i) != me else 0; x1 = .32 if j + 2 < len(U) and b_(j + 1, i) != me else 0; y0 = .16 if i and b_(j, i - 1) != me else 0                      # laid over its neighbour wherever the two can part
                    a, b, c, d = G[i, j], G[i, j + 1], G[i + 1, j + 1], G[i + 1, j]; a, d = (a + (G[i, j - 1] - a) * x0, d + (G[i + 1, j - 1] - d) * x0) if x0 else (a, d); b, c = (b + (G[i, j + 2] - b) * x1, c + (G[i + 1, j + 2] - c) * x1) if x1 else (b, c); a, b = a + (a - d) * y0, b + (b - c) * y0
                    K = (a, b, c, d); n = unit(np.cross(K[1] - K[0], K[3] - K[0])); n = n if n @ front(sum(K) / 4) > 0 else -n; N = n; t0, t1 = U[j], U[j + 1]; B.seed += 1; sd = B.seed; C = sum(K) / 4 - n
                    B.face(bone((U[j] + U[j + 1]) / 2, (Vs[i] + Vs[i + 1]) / 2), K, C, paint, lambda u, v, N=N, t0=t0, t1=t1, sd=sd: NS(N=np.broadcast_to(N, u.shape + (3,)).copy(), s=v * 10, v=v, L=10., th=t0 + (t1 - t0) * u, W=6., l=np.stack((u, v, u), -1), seed=sd, end=False, u=u), paint.res, grow=.16, two=True); grid[i, j] = B.quads[-1]
        edge = lambda q: np.maximum(np.clip(1 - np.abs(np.abs(q.th - .5) * 2 - .955) / .09, 0, 1), 0)
        web(s.capeat, np.linspace(0, 1, 11), (0, .14, .27, .42, .56, .72, .86, 1.0), lambda u, v: f"cape{min(4, int(round(u * 4)))}{min(3, int(v * 4))}", clothpaint(80, 78, 200, .46, edge), lambda p: V(0, .1, 1), .85)
        roll = clothpaint(84, 60, 300, .2, None, CLOTH_, .56, 1.1); A = np.linspace(-1, 1, 13); Q = [V(16.8 * math.sin(a * 2.0) * (1 + .04 * math.sin(a * 9)), 80.6 - 3.2 * abs(a) ** 1.6 + .9 * math.sin(a * 11), 3.0 + 7.4 * math.cos(a * 2.0) - .6 * math.sin(a * 7)) for a in A]; B.loft("chest", Q, [2.6 + 2.6 * (1 - abs(a)) ** .5 + .8 * math.sin(a * 13) for a in A], roll, [4.6 + 1.8 * (1 - abs(a)) + .8 * math.cos(a * 11) for a in A], 6, (0, 1, 0), (.7, .7))                      # bunched where it lies on him
        for e, n in ((-1, "R"), (1, "L")): web(lambda u, v, e=e: s.stole(e, u, v), (0, .34, .67, 1), (0, .17, .34, .6, .82, 1.0), lambda u, v, n=n: f"stole{n}{min(2, int(v * 3))}", clothpaint(79, 40, 230 + 9 * e, .5, lambda q: np.clip(1 - np.abs(q.th - .10) / .20, 0, 1)), lambda p: V(0, 0, -1), .35)
        kb = lambda u, v: "kilt" + ("F" if abs(u) < .15 else "B" if abs(u) > .66 else "R" if u < 0 else "L") + str(min(2, int(v * 3))); web(s.kilt, np.r_[np.linspace(-1, -.17, 8)], (0, .33, .67, 1), kb, clothpaint(48, 33, 260, .62, None, LINEN_, .44), lambda p: V(p[0], 0, p[2] - 3.6)); web(s.kilt, np.r_[np.linspace(.17, 1, 8)], (0, .33, .67, 1), kb, clothpaint(48, 32, 270, .62, None, LINEN_, .44), lambda p: V(p[0], 0, p[2] - 3.6))
        web(lambda u, v: s.kilt(u, v) + V(0, -8 * v, -1.0 - .6 * v), (-.13, 0, .13), (0, .33, .67, 1), kb, clothpaint(48, 37, 280, .34, lambda q: np.maximum((np.abs(np.abs(q.th) - .105) < .022) * 1.0, (np.mod(q.P[..., 1] / 7.0, 1) < .16) * .6), CLOTH_, .52), lambda p: V(0, 0, -1))
    def sceptre(s, go, bn, gb):
        up, g = s.rod, s.grip; vb = bonepaint(.62, .35); red = tendrilpaint(.42)
        def vert(b, c, u, w): f = unit(V(0, 0, -1) - u * u[2] * -1); go(b, [c - u * 1.15, c, c + u * 1.15], [w, w * .72, w], vb, None, 6, f); [go(b, [c, c + unit(np.cross(u, f)) * e * w * .95 - f * .5], [1.2, .5], vb, .8, 3, u, solid=False) for e in (-1, 1)]; go(b, [c - f * w * .3, c - f * w * 1.15 - u * .9], [1.1, .3], vb, [1.6, .4], 4, u, solid=False)
        for i in range(0, 5): h = i * 2.75 - .6; vert("scep" if h < 4.5 else "sc1" if h < 8.5 else "sc2", g + up * h, up, 3.6 + .1 * i)
        for b, p, q, w in zip(("tail1", "tail2", "tail3"), s.tail, s.tail[1:], (3.3, 2.9, 2.4)): u = unit(q - p); vert(b, p + u * .9, -u, w); vert(b, p + u * 3.2, -u, w * .92)
        q = s.tail[-1]; go("tail3", [q - (0, 0, .6), q + V(.8, -3, .8), q + V(.4, -6, 2.4), q + V(1.6, -8.4, 2.2)], [1.6, 1.0, .8, .2], red, None, 5, (0, 0, -1), smooth=5, solid=False)
        A = np.linspace(0, 3.4 * math.pi, 12); go("sc1", [g + up * (3.4 + 9.6 * t / A[-1]) + V(math.cos(t), 0, math.sin(t)) * 2.3 for t in A], np.linspace(.9, 1.3, 12), red, None, 3, (0, 1, 0), solid=False)                                                                    # what holds it together
        s.skull.build(s.B)
    def rest(s): return Pose(s.S)
def sand(x, z): P = np.stack((x, 0 * x, z), -1); return shade(hexs("180c08", "2c170f", "44271a", "5e3a26"), .5 + .9 * (fractal(P * (1, 1, .5), 14, 301, 3) - .5) + .3 * (smooth(P, 1.2, 303) - .5))
def sheet(M, out, P=None, views=((180, 4), (142, 7), (92, 4), (28, 9)), sc=6.4, W=560, H=780, at=(0, 48, 0), sky=(104, 98, 100)):
    from PIL import Image
    T = (P or M.rest()).bones(); Image.fromarray(np.concatenate([scene(M.B.quads, T, y, p, sc, W, H, at, sand if p > 0 else None, 2, sky) for y, p in views], 1)).save(out)
if __name__ == "__main__":
    M = King(); print("faces", len(M.B.quads), "bones", len(M.S.b), "texels", M.B.texels()); o = sys.argv[1] if len(sys.argv) > 1 else "/tmp/king.png"; sheet(M, o); c = M.skull(0, 7, -2); sheet(M, o.replace(".png", "_face.png"), views=((180, 2), (146, 4), (214, -14), (95, 3)), sc=17, W=500, H=560, at=c)
