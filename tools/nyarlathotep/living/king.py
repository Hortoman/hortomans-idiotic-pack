"""Nyarlathotep, first body: a naked skeleton that has grown into something which only now and then remembers a machine, whose sceptre is his own skull on its own torn spine. In the cage of his ribs lives what he will become. Skeleton (../../ik), closed skin of cut faces (mesh.py), paint by the order of paint.
    M = King(); M.S skeleton, M.B body      python3 king.py [out.png]: looks at him from four sides.      Front is -z. L is +x (the hand with the skull), R is -x."""
import sys, math
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np
HERE = Path(__file__).resolve().parent; T_ = HERE.parents[1]; [sys.path.insert(0, str(p)) for p in (T_ / "ik", T_ / "humbaba" / "phase1", T_ / "humbaba" / "living")]
from flesh import fractal, overlay, smooth, shade, over, bump, along_noise, mat, hexs, put, NOT
from flesh import curve as curve_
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
ASH_ = hexs("070405", "1b1212", "382823", "5f483d", "8b6f5b", "bb9d80", "e8d5b6"); SINEW_ = hexs("1a0a0c", "43201f", "7a4640", "a9766a", "d3a896", "f0d6c6")
def biopaint(tone=.58, seg=3.4, gilt=0.0, res=4.0, chan=1.0):
    """bone that grew too fast: it runs in twisted strands, sinew holds on to both ends, meat clings where nobody cleaned it, sponge shows through. Only in places it lies in rings, as if it had once meant to be a pipe"""
    def f(q):
        P = q.P; big, fib = fractal(P, 6, 11, 3) - .5, along_noise(q, .55, 11, 13) - .5; tw = np.sin(q.th * 2 + q.s * .20 + 3.4 * smooth(P, 7, 61) + q.seed); gr = np.exp(-(tw / .20) ** 2); lit = np.exp(-((tw - .45) / .18) ** 2); old = np.clip((fractal(P, 8, 63, 2) - .56) * 9, 0, 1); x = np.mod(q.s / 1.45 + .8 * smooth(P, 3, 64) + .2 * np.sin(q.th), 1)
        c = shade(ASH_, tone - .02 + .50 * big + .34 * fib + .28 * q.N[..., 1] - .26 * gr + .12 * lit + old * (.26 * np.sin(np.pi * x) - .18)); pit = smooth(P, .85, 65); c = np.where((pit > .84)[..., None], c * .48, np.where((pit > .78)[..., None], c * 1.16, c))
        e = np.clip(np.maximum(.17 - q.v, q.v - .83) * 7 + fib * 1.5, 0, 1); c = c * (1 - .70 * e[..., None]) + shade(SINEW_, tone + .9 * fib + .2 * q.N[..., 1]) * .70 * e[..., None]
        m = fractal(P * (1, .7, 1), 4.0, 67, 3) + .10 * fib; c = np.where(((m > .575) & (m < .60))[..., None], c * .5, c); c = put(c, m >= .60, shade(LIVE_, .46 + .9 * fib + .22 * q.N[..., 1])); ve = np.abs(smooth(P, 3.1, 69) - .5); c = over(c, (50, 14, 26), np.clip(1 - ve / .022, 0, 1) * .75); c = over(c, (190, 120, 96), np.clip(1 - np.abs(ve - .036) / .014, 0, 1) * .35)
        if gilt: c = put(c, cracks(P, 3.4, 19, .016) & (smooth(P, 5, 21) > 1 - gilt), shade(GOLD_, .60))
        return over(c, (255, 232, 214), np.clip((q.N @ WET - .46) * 3.2, 0, 1) * np.clip((along_noise(q, .6, 9, 23) - .56) * 6, 0, 1) * .60)
    f = mat(f, res); f.soil = .5; return f
def veinpaint(tone=.42, res=4.2):
    """a cord: strands wound round each other, wet, a dark vessel here and there"""
    def f(q): fib = along_noise(q, .38, 9, 121) - .5; tw = np.sin(q.th * 3 + q.s * .55 + 2 * smooth(q.P, 4, 123)); c = shade(SINEW_, tone + .7 * fib + .12 * tw + .26 * q.N[..., 1] + .4 * (fractal(q.P, 4, 125, 3) - .5)); c = c * np.where(tw < -.82, .48, 1)[..., None]; c = over(c, (60, 14, 24), (smooth(q.P, 2.2, 127) > .66) * .55); return over(c, (255, 236, 224), np.clip((q.N @ WET - .46) * 3.2, 0, 1) * (along_noise(q, .5, 6, 129) > .55) * .6)
    f = mat(f, res); f.soil = .35; return f
def webpaint(hole=.47):
    """skin between two bones, stretched until it tore: a net of strands with holes"""
    def f(q): P = q.P; e = np.minimum(np.minimum(q.u, 1 - q.u) * 1.3, np.minimum(q.v, 1 - q.v)); h = smooth(P, 2.4, 131) * .62 + smooth(P, 1.0, 133) * .38 + .16 * np.clip(e * 4, 0, 1) - .08; c = shade(SINEW_, .34 + 1.0 * (h - .4) + .5 * (smooth(P * (1, .3, 1), .8, 135) - .5)); c = np.where((h > hole - .05)[..., None], c * 1.25, c); c = over(c, (70, 16, 20), (smooth(P, 1.8, 137) > .6) * .4); return put(c, h > hole, NOT)
    f = mat(f, 4.4); f.soil = .3; return f
wrap_ = lambda a: (a + np.pi) % (2 * np.pi) - np.pi
def hosepaint(tone=.30, per=.95, R=None, hot=None, res=4.4, flesh=False):
    """a ribbed hose or a ribbed limb, one cannot tell which. hot: f(P) -> 0..1, where it glows between the rings"""
    def f(q):
        y = q.s / per + .16 * np.sin(q.th) + (.30 * (smooth(q.P, 2.2, 26) - .5) if flesh else 0); x = np.mod(y, 1); k = np.floor(y); h = np.mod(np.sin(k * 78.2 + q.seed) * 43758.5, 1) - .5; under = np.clip(-np.cos(q.th), 0, 1); t_ = tone + .20 * np.sin(np.pi * x) + .28 * q.N[..., 1] + .5 * (fractal(q.P, 3.4, 27, 3) - .5) + .10 * h
        if flesh: fib = np.abs(np.sin(q.th * 9 + 3 * h)); t_ = t_ - .12 * (fib < .28) * (x > .2) + .10 * under
        c = shade(ASH_ if R is None else R, t_); gone_ = np.clip((fractal(q.P, 5.5, 34, 2) - .46) * 7, 0, .85) if flesh else 0; c = c * np.where(x < .16, .36 + .64 * gone_, np.where(x < .30, 1.18 - .18 * gone_, 1))[..., None]; c = over(c, (110, 26, 24), np.clip((fractal(q.P, 4, 36, 3) - .57) * 6, 0, .6)) if flesh else c; c = over(c, (236, 232, 236), np.clip((q.N @ WET - .46) * 3.2, 0, 1) * bump(x, .50, .16) * (.35 + .65 * (smooth(q.P, 1.6, 24) > .5)) * .60)
        if hot is not None: h_ = hot(q.P); c = put(c, (x < .18) & (h_ > .18), shade(hexs("4a0c04", "b03008", "ff8418", "ffdc80"), h_ * (.5 + .7 * smooth(q.P, 1.1, 29)))); c = over(c, (150, 34, 12), np.clip(h_ - .1, 0, 1) * .42 * bump(x, .1, .35))
        return c
    f = mat(f, res); f.soil = .35; return f
BEAST_ = hexs("080405", "1b1012", "342124", "543a3b", "80605c", "b39083", "ead2bf")
heat = lambda P: np.clip(1 - np.linalg.norm((P - np.array((0, 66, -2.))) * (.9, .55, .9), axis=-1) / 11.5, 0, 1)
ROOTS = [V(0, 72, 11), V(-9, 75, 8), V(9, 75, 8), V(0, 81, -4)]
def fleshpaint(tone=.44, per=1.5, res=4.2):
    """the lodger: ashen, ringed like a worm, and in the rings near the heart of him it burns"""
    return hosepaint(tone, per, BEAST_, lambda P: np.maximum(heat(P), .62 * np.maximum.reduce([np.clip(1 - np.linalg.norm(P - c, axis=-1) / 11, 0, 1) for c in ROOTS])), res, True)
def railpaint():
    """the lips of the gate: knuckles that have run together, and out of their pores looks the fire"""
    def f(q):
        P = q.P; m = np.mod(q.s / 2.5 + .35 * smooth(P, 3, 141), 1); t_ = .40 + .20 * np.sin(np.pi * m) + .26 * q.N[..., 1] + .5 * (fractal(P, 2.4, 143, 3) - .5); c = shade(ASH_, t_); c = c * np.where(m < .12, .45, 1)[..., None]; c = over(c, (120, 60, 50), np.clip((fractal(P, 2.0, 145, 3) - .5) * 5, 0, .7)); p = smooth(P, 1.25, 147) + .20 * np.cos(q.th) - .12; return put(over(c, (150, 40, 14), np.clip((p - .60) * 7, 0, .8)), p > .70, shade(hexs("5a1004", "d04a08", "ff9a28", "ffe6a0"), (p - .70) * 5))
    return mat(f, 5, True)
def leafpaint():
    """gold leaf laid on something that went on growing: it has split and come off in scales"""
    g, b = goldpaint(.54), biopaint(.44)
    def f(q): m = fractal(q.P, 2.7, 151, 3) + .06 * (along_noise(q, .5, 5, 153) - .5); c = np.where((m > .475)[..., None], g(q), b(q)); return np.where((np.abs(m - .470) < .012)[..., None], c * .45, np.where(((m > .482) & (m < .50))[..., None], c * 1.18, c))
    f = mat(f, 3.8); f.soil = .4; return f
def goldpaint(tone=.56, res=3.6, lines=0.0):
    def f(q):
        P = q.P; c = shade(GOLD_, tone + .30 * q.N[..., 1] + .5 * (fractal(P, 2.6, 31, 3) - .5) + .25 * (smooth(P, .5, 33) - .5))
        if lines: m = np.mod(q.s / lines, 1); c = c * np.where(m < .22, .52, np.where(m < .40, 1.2, 1))[..., None]
        c = over(c, (44, 26, 14), np.clip((fractal(P, 2.0, 35, 3) - .52) * 6, 0, .8)); return over(c, (255, 248, 206), np.clip((q.N @ WET - .5) * 4, 0, 1) * (smooth(P, .8, 37) > .55) * .75)
    f = mat(f, res); f.soil = .35; return f
tendrilpaint = lambda tone=.46: fleshpaint(tone, 1.1)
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
LEAN = True
class Skin(Body):
    """one side less on every limb, three on what is thin, no rings where nothing bends: the paint is what makes it round. LEAN = False gives the heavy body"""
    def loft(s, bone, pts, W, paint, D=None, sides=6, F=(0, 0, -1), dome=(0, 0), **k):
        if LEAN and isinstance(bone, str) and bone != "skull":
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
    def __init__(s, paint=True, phase=1): s.phase = phase; s.S = Skeleton(); s.B = Skin((-60, -4, -48), (60, 112, 60), .9); s.frame(); s.flesh(); s.B.prune(); s.drop() ; s.B.last = dust(s.spots); (s.B.paint() and s.crumbs() and s.B.few(180)) if paint else None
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
        a("scep", "handL", g, g + up * 5, (0, 0, -1)); a("sc1", "scep", g + up * 5, g + up * 9); a("sc2", "sc1", g + up * 9, g + up * 13); top = g + up * 13.6; from skull import Wedge; s.skull = Wedge(top, ry(6) @ rx(4), 1.04); a("skull", "sc2", top, s.skull(0, 12, 0)); a("jaw", "skull", s.skull(0, 5.2, .6), s.skull(0, -4, -9))
        q = [g - up * 3.5, g - up * 7.5 + (.4, 0, .8), g - up * 11.2 + (1.4, 0, 2.2), g - up * 14.0 + (2.8, 0, 4.0)]; a("tail1", "scep", q[0], q[1]); a("tail2", "tail1", q[1], q[2]); a("tail3", "tail2", q[2], q[3]); s.tail = q
        # tendrils in the neck, cloth
        s.tend = []
        for i, pts in enumerate((((.6, 81, -5), (3.6, 86, -7.5), (2.0, 91.5, -9), (5.4, 95.5, -12), (9.6, 95, -14)), ((-.8, 81, -4.6), (-3.8, 85, -5), (-6.6, 89, -9), (-5.0, 91.6, -14), (-1.6, 90, -17)), ((.1, 81.4, -5.6), (-.8, 86.5, -9.5), (1.4, 86, -14.5), (.4, 82, -17.6), (-1.6, 79, -17)))): row = []; [row.append(a(f"n{i}{j}", row[-1] if row else "neck", pts[j], pts[j + 1])) for j in range(4)]; s.tend.append((row, [V(*p) for p in pts]))
        s.cape = {}
        for c, pts in enumerate((((-11, 77, 5), (-18, 62, 13), (-23, 42, 17), (-25, 20, 20), (-33, 5, 31)), ((-6.5, 73, 10), (-10, 55, 18), (-12, 35, 20), (-14, 15, 25), (-19, 3.5, 40)), ((0, 70, 12), (1.5, 52, 21), (-1, 32, 25), (1.5, 12, 31), (-3, 3, 49)), ((6.5, 73, 10), (9, 56, 19), (13, 37, 21), (13, 17, 24), (21, 3.5, 36)), ((11, 77, 5), (19, 63, 12), (22, 44, 18), (27, 23, 19), (31, 6, 33)))): pts = curve_([V(*p) for p in pts], 7); s.cape[c] = [[a(f"cape{c}{j}", f"cape{c}{j-1}" if j else "chest", pts[j], pts[j + 1], (0, 0, 1)) for j in range(6)], list(pts)]
        for e, n in ((-1, "R"), (1, "L")): a("rib" + n, "chest", V(e * 1.6, 67, 8.6), V(e * 12, 67, 2), (0, 1, 0))                                                    # the two leaves of the cage
        s.maw = [V(3.0, 53, 5.0), V(5.0, 59, 2.4), V(2.4, 66.0, .4), V(0, 64.2, -5.4)] if s.phase == 1 else [V(3.0, 53, 5.0), V(5.5, 61, 1.0), V(2.0, 69.5, -5.0), V(-3.0, 73.0, -14.0), V(-2.5, 68.5, -23.0), V(-1.0, 62.0, -28.5)]
        s.maws = [a(f"maw{j}", f"maw{j-1}" if j else "spine2", s.maw[j], s.maw[j + 1]) for j in range(len(s.maw) - 1)]
        s.webs = []
    def drop(s):
        """faces no move ever shows (slim.py finds them)"""
        import json; f = HERE / "models" / f"unseen_{s.phase}.json"; d = json.loads(f.read_text()) if f.exists() else {}
        if d.get("of") == len(s.B.quads): k = set(d["faces"]); gone = {id(s.B.quads[i]) for i in k}; s.B.quads = [q for i, q in enumerate(s.B.quads) if i not in k]; s.webs = [{a: q for a, q in w.items() if id(q) not in gone} for w in s.webs]
        elif d: print(f"unseen_{s.phase}.json is old: run slim.py")
    def crumbs(s):
        """a scrap of cloth that hangs on nothing above it falls: gone"""
        from scipy.ndimage import label
        for grid in s.webs:
            for (i, j), q in sorted(grid.items()):
                if i == 0 or (i - 1, j) not in grid: continue
                ok = ~np.isnan(q.tex[..., 0]); L, n = label(ok, np.ones((3, 3))); a = grid[i - 1, j].tex; low = ~np.isnan(a[:, -4:, 0]).all(1) if a.shape[1] > 4 else np.ones(len(a), bool); low = np.interp((np.arange(len(q.tex)) + .5) / len(q.tex), (np.arange(len(a)) + .5) / len(a), np.convolve(low.astype(float), np.ones(3), "same")) > .3; touch = set(L[:, :3][low].ravel()) - {0}; keep = np.isin(L, list(touch)) if touch else np.zeros(L.shape, bool); q.tex[~keep] = np.nan
        return True
    def flesh(s):
        B, S = s.B, s.S; go = B.loft; bn, gb = biopaint(.48), biopaint(.54, 4.2, .25); hose = veinpaint(.40); two = s.phase > 1; web = lambda b, K, up=(0, 0, -1): B.sheet(b, K, webpaint(), 4.4, up); s.spots = [(V(0, 80, -5), 10, .8), (s.skull(0, 0, -2), 7, .6)]
        P = [V(*p) for p in s.SPINE]; from flesh import curve; C = curve(P, 60); name = lambda y: "hips" if y < 53 else "spine1" if y < 62 else "spine2" if y < 70.5 else "chest" if y < 77 else "neck"
        fr = lambda i: (lambda u: (u, (lambda f: f if f[2] < 0 else -f)(unit(np.cross(V(1, 0, 0), u)))))(unit(C[min(59, i + 2)] - C[max(0, i - 2)]))
        # ---- spine: discs on a shaft, each with its fin; a pair of hoses runs up beside it
        for k in range(14):
            i = int(1 + k * 57 / 13); c = C[i]; u, f = fr(i); b = name(c[1]); w = 5.0 - 1.0 * abs(k - 6) / 8; go(b, [c - u * 1.5, c + u * .1, c + u * 1.4 + V(.3 * math.sin(k * 2.3), 0, 0)], [w * .9, w * .62, w * 1.06], gb, [w * .95, w * .64, w], 6, f)
            L = 4.4 + 3.6 * math.sin(math.pi * k / 13); go(b, [c - f * 1.6, c - f * (2 + L) - u * 2.4], [1.5 + .5 * math.sin(k * 1.9), .2], bn, [3.0 + .8 * math.sin(k * 1.3), .4], 4, u, solid=False)
        for e in (-1, 1):
            I = [int(x) for x in np.linspace(2, 56, 9)]; Q = [C[i] - fr(i)[1] * 2.2 + V(e * (3.4 + .5 * (j % 2)), 0, 0) for j, i in enumerate(I)]; go(lambda i, n, Q=Q: name((Q[i][1] + Q[min(i + 1, n)][1]) / 2), Q, 1.7, hose, None, 5, (e, 0, 0), solid=False)
        # ---- the cage: blades that sweep round from the spine and end in two rails. It is a gate, and it does not open outwards by itself
        tips, ribs = {-1: [], 1: []}, {-1: [], 1: []}
        for k, (y, w, dip) in enumerate(((76.2, 8.4, 2.2), (73.0, 11.6, 4.2), (69.6, 13.2, 6.0), (66.0, 13.8, 7.2), (62.4, 13.2, 7.6), (59.0, 11.4, 6.6))):
            c = C[int(np.argmin(np.abs(C[:, 1] - y)))]; ra = (.44, .36, .36, .37, .38, .42)[k]
            for e in (-1, 1):
                A = np.linspace(2.72, ra, 7); A = A[:7 if not two else (4, 6, 4, 5, 3, 5)[(k + (e > 0) * 2) % 6]]; Q = [V(e * (w + (two and a < 1.9) * 2.5 * (1.9 - a)) * math.sin(a) ** .85, y + .5 * math.sin(a * 3 + k * 2 + e) - dip * ((2.72 - a) / 2.4) ** 1.4, c[2] - 7.2 - 8.4 * math.cos(a)) for a in A]; T = np.linspace(0, 1, len(Q)); go("ribR" if e < 0 else "ribL", Q, (2.5 + .5 * math.sin(k * 2.1 + e) - .9 * np.abs(T - .45) * 2) * (1 - .8 * T ** 4 * two), gb if k % 2 else bn, (1.3 - .3 * T) * (1 - .6 * T ** 4 * two), 4, (0, 1, 0), smooth=6 if not two else len(Q), turn=0 if k % 2 else .5, solid=False); tips[e].append(Q[-1]); ribs[e].append(Q)
        for e in (-1, 1):
            for k in range(5):                                                                    # skin between the ribs, what is left of it
                a, b = ribs[e][k], ribs[e][k + 1]; n = min(len(a), len(b)) - 1; [web("ribR" if e < 0 else "ribL", (a[i], a[j], b[j], b[i]), unit(V(e, 0, -.4))) for i, j in ((1, 3), (3, 5)) if j <= n and (k + i + e) % 4]
        for e in (-1, 1) if not two else ():
            Q = [tips[e][0] + V(0, 2.2, .8)] + tips[e] + [tips[e][-1] + V(e * 1.0, -4.2, 2.0)]; go("ribR" if e < 0 else "ribL", Q, [1.0, 2.3, 3.0, 2.2, 2.8, 2.1, 2.6, .3], railpaint(), [1.0, 2.0, 2.5, 1.8, 2.3, 1.8, 2.1, .3], 5, (e * .2, 0, -1), solid=False)
        # ---- the lodger. It has wound itself round the spine from the pelvis up, and its head lies behind the gate
        A = np.linspace(-.4, 4.35 * math.pi, 19); Q = [V((5.0 + 1.0 * math.sin(a * .7)) * math.cos(a), 45.5 + 28.5 * i / 18, 5.0 - 2.2 * (i / 18) + 5.0 * math.sin(a)) for i, a in enumerate(A)]; go(lambda i, n: name(max(50, min(74, (Q[i][1] + Q[min(i + 1, n)][1]) / 2))), Q, 1.4 + 3.4 * np.sin(np.pi * np.linspace(.08, .80, 19)), fleshpaint(.42, 1.7), None, 6, (0, 1, 0), (0, 0))
        M = s.maw; k_ = 1.0 if not two else 1.35; [go(b, [M[j] - (M[j + 1] - M[j]) * .08, (M[j] + M[j + 1]) / 2 + V(.3, .3, 0), M[j + 1]], [(4.6 - .15 * j) * k_, (5.2 - .15 * j) * k_, 4.6 * k_], fleshpaint(.46, 1.3), None, 8, (0, .3, -1), (.7, .7), solid=False) for j, b in enumerate(s.maws[:-1])]; s.face(go, M[-2], M[-1], s.maws[-1], 1.0 if not two else 1.55)
        # ---- the girdle of the hips: two shells, a ribbed plate between them, hoses up to the ribs
        for e in (-1, 1):
            n = "RL"[e > 0]; go("hips", [V(e * 1.4, 45.4, 7.0), V(e * 5.4, 50.6, 6.6), V(e * 10.4, 51.6, 2.4), V(e * 10.8, 47.4, -1.6), V(e * 6.8, 45.2, .4)], [3.0, 8.6, 8.2, 4.6, 4.4], gb, [2.0, 1.3, 1.1, 1.3, 3.8], 6, (0, .4, 1), smooth=6); go("hips", [V(e * 6.4, 45, .8), V(e * 4.0, 41.6, -3.0), V(0, 40.0, -4.4)], [3.6, 2.4, 2.8], bn, [3.0, 2.0, 2.0], 5, (0, 0, -1))
            go("hips", [V(e * 9.6, 48.8, 0), V(e * 7.4, 53.5, -3.4), V(e * 6.6, 57.5, -3.0), V(e * 8.4, 61, -1.4)], 1.5, hose, None, 4, (e, 0, 0), smooth=5, solid=False)
            go("clav" + n, [V(e * .8, 75.4, -6.2), V(e * 6, 78.6, -5.6), V(e * 13, 78.4, -.8)], [2.2, 1.6, 3.0], gb, [2.0, 1.5, 2.8], 5, (0, 1, 0), smooth=5); go("clav" + n, [V(e * 4.4, 75, 10.4), V(e * 9.4, 71, 11.4), V(e * 8.2, 62, 12.6)], [4.6, 8.2, .8], gb, [1.4, 1.3, .7], 5, (0, .3, 1)); go("clav" + n, [V(e * 5, 76, 10), V(e * 11, 79.6, 5.4), V(e * 15.4, 78.8, 0)], [1.8, 2.6, 4.2], bn, [1.6, 1.8, 2.2], 5, (0, 1, 0))
            for i, (x, y, z, h, o) in enumerate(((7.0, 78.8, 4.6, 13, 6), (12.6, 79.6, 2.6, 8.5, 10))): p = V(e * x, y, z); go("clav" + n, [p, p + V(e * o * .60, h * .22, 1.0), p + V(e * o * 1.05, h * .62, .6), p + V(e * o * .92, h * 1.05, -1.8)], [3.2 - .4 * i, 2.5 - .3 * i, 1.4, .05], fleshpaint(.42, 1.0), None, 6, (0, 0, -1), smooth=6, solid=False)           # and it has begun to come through at the shoulders
        for e in (-1, 1): web("hips", (V(e * 5.4, 50.0, 6.2), V(e * 9.8, 50.6, 1.6), V(e * 6.4, 45.0, .6), V(e * 1.6, 44.6, 5.6)), (e * .3, 0, 1)); web("hips", (V(e * 10.2, 47.0, -1.4), V(e * 6.6, 45.0, -.6), V(e * 1.0, 40.4, -4.2), V(e * 4.4, 42.0, -3.4)), (0, 0, -1))
        if two:                                                                                  # it has begun with the arm he does not use
            def wind(b, r0, r1, w, turns, a0=0.0):
                p, q = S[b]["head"], S[b]["tail"]; d = unit(q - p); x = unit(np.cross(d, V(0, 0, 1))); y = np.cross(d, x); A = np.linspace(0, 1, 9); go(b, [p + (q - p) * t + (x * math.cos(a0 + turns * 2 * math.pi * t) + y * math.sin(a0 + turns * 2 * math.pi * t)) * (r0 + (r1 - r0) * t) for t in A], [w * (.7 + .5 * math.sin(math.pi * t)) for t in A], fleshpaint(.42, 1.2), None, 6, d, solid=False)
            wind("upperR", 2.6, 2.4, 3.0, 1.6); wind("foreR", 2.8, 2.0, 2.6, 1.4, 1.5); wind("thighL", 3.4, 2.6, 3.2, 1.3, .6); wind("shinR", 2.6, 1.9, 2.4, 1.5, 2.0); wind("upperL", 2.6, 2.4, 2.0, 1.1, 2.6)
        s.limbs(go, bn, gb, hose); s.royal(go, bn, gb); s.sleepers(go); s.sceptre(go, bn, gb)
        for (row, pts), w in zip(s.tend, (3.3, 2.9, 2.5) if not two else (4.2, 3.6, 5.0)):
            W = np.linspace(w, .35, 5); [go(b, [pts[j], (pts[j] + pts[j + 1]) / 2 + V(.2, .2, 0), pts[j + 1]], [W[j], (W[j] + W[j + 1]) / 2, W[j + 1]], fleshpaint(.44, 1.2), None, 6, (0, .4, -1), (.8, 0), solid=False) for j, b in enumerate(row)]
        go("neck", [V(0, 77.0, 1), V(0, 79.6, -2.4), V(0, 82.0, -5.2)], [6.4, 6.4, 4.8], fleshpaint(.36, 1.2), [6, 6.0, 4.4], 7, (0, 0, -1), (0, .7)); [go("neck", [p, p + V(x * .30, 2.4, -1.0), p + V(x * .55, h, -1.8)], [2.4, 1.6, .2], bn, 1.0, 4, (x, 0, -1), solid=False) for x, h, p in ((-3.0, 5.0, V(-2.8, 79.8, -3.4)), (3.0, 4.0, V(2.8, 79.8, -3.6)), (.6, 6.0, V(.4, 80.2, .6)))]
    def face(s, go, a, b, k, z=1.0):
        """what looks out between the ribs: no eyes, no nose. A blunt head that is one upright mouth, and its lips are drawn back"""
        d = unit(b - a); up = unit(V(0, 1, 0) - d * d[1]); sd = np.cross(up, d); w = lambda *x: [v * z for v in x]; go(k, [a - d * .8 * z, a + d * 1.6 * z, b - d * .4 * z, b + d * 1.4 * z], w(4.8, 6.4, 6.8, 4.8), fleshpaint(.52, 1.1), w(5.0, 7.8, 10.0, 8.6), 8, up, solid=False)
        c = b + d * 1.5 * z; T = np.linspace(0, 2 * math.pi, 9); ring = [c + (sd * math.sin(t) * 2.1 + up * math.cos(t) * 4.8 - d * .5 * abs(math.cos(t))) * z for t in T]; go(k, ring, 1.15 * z, veinpaint(.56), 1.3 * z, 4, d, solid=False)
        X, Y = sd * 2.2 * z, up * 4.8 * z; s.B.face(k, (c - X - Y, c + X - Y, c + X + Y, c - X + Y), c - d, mat(lambda q: put(shade(hexs("d85a10", "6a1806", "240805", "080203"), np.hypot(q.u * 2 - 1, (q.v * 2 - 1) * .9) * 1.05), np.hypot(q.u * 2 - 1, q.v * 2 - 1) > 1.05, NOT), 6, True), lambda u, v: NS(N=np.broadcast_to(d, u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 6)
        for g in (-1, 1): [go(k, [c + (up * g * 4.4 + sd * x + d * .5) * z, c + (up * g * (4.4 - L) + sd * x * .75 + d * 1.0) * z], w(.95, .10), toothpaint(), .9 * z, 4, d, solid=False) for x, L in ((-1.35, 2.0), (-.45, 3.2), (.5, 2.6), (1.35, 2.2))]
        for g in (-1, 1): [go(k, [c + (sd * g * 2.0 + up * y + d * .4) * z, c + (sd * g * .7 + up * y * .9 + d * .9) * z], w(.7, .08), toothpaint(), .7 * z, 3, d, solid=False) for y in (-1.8, 0, 1.8)]
    def sleepers(s, go):
        """five arms of it hang out of his back, asleep, and he drags them. Where a king wears a mantle"""
        for c, (row, P) in s.cape.items():
            W = np.array((4.8, 4.7, 4.2, 3.5, 2.7, 1.7, .15)) * (1.0 if s.phase == 1 else 1.22) * (1.12 if c == 2 else 1.0 if c in (1, 3) else .86)
            for j, b in enumerate(row):
                d = P[j + 1] - P[j]; go(b, [P[j] - d * .10, P[j + 1] + d * (.08 if j < 5 else 0)], [W[j], W[j + 1]], fleshpaint(.40, 1.9), None, 8, (0, 0, 1), (.5 if j else 0, 0), s0=j * 13.0)
    def limbs(s, go, bn, gb, hose):
        """each limb: the bone, a tendon behind it, a cord that feeds it, a double knuckle at the joint, torn skin where two bones lie side by side"""
        S = s.S; web = lambda b, K, up=(0, 0, -1): s.B.sheet(b, K, webpaint(), 4.4, up)
        def long(b, p, q, w, f=(0, 0, -1), sides=6, thin=.46, bow=0.0, paint=None, k=1.0):
            d = q - p; f = V(*f); T = (-.04, .02, .15, .5, .84, .97, 1.04); X = (.6, 1.20, thin * 1.15, thin, thin * 1.02, 1.12, .6); go(b, [p + d * t + f * bow * math.sin(math.pi * min(1, max(0, t))) for t in T], [w * x for x in X], paint or bn, [w * k * x for x in (.6, 1.0, thin * 1.1, thin, thin, 1.0, .6)], sides, f)
        def bearing(b, c, ax, w, r_): ax = unit(ax); f = np.cross(ax, V(0, 0, 1)); go(b, [c - ax * w * .56, c - ax * w * .30, c, c + ax * w * .30, c + ax * w * .56], [r_ * .30, r_ * 1.02, r_ * .72, r_ * .94, r_ * .24], gb, None, 7, f if np.linalg.norm(f) > .1 else (0, 1, 0), solid=False)
        def rod(b, p, q, w): d = q - p; o_ = unit(np.cross(d, V(1, 0, .2))); go(b, [p, p + d * .5 + o_ * .3, q], [w * 1.7, w * .62, w * 1.5], veinpaint(.56), [w * .9, w * .62, w * .8], 5, (0, .1, -1), solid=False)
        for e, n in ((-1, "R"), (1, "L")):
            J = [V(*p) for p in s.ARM[e]]; d0 = unit(J[1] - J[0]); long("upper" + n, J[0], J[1], 4.6, (0, .3, -1), bow=.6, paint=gb); d = unit(J[2] - J[1]); o = unit(np.cross(d, V(0, 0, -1) if abs(d[2]) < .8 else V(0, 1, 0))); f = np.cross(o, d); hinge = np.cross(d0, d)
            bearing("clav" + n, J[0], V(0, .25, 1), 5.4, 5.6); bearing("upper" + n, J[1], hinge, 6.0, 4.4); L0 = float(np.linalg.norm(J[1] - J[0])); s0 = unit(np.cross(d0, V(0, 0, 1))); rod("upper" + n, J[0] + d0 * 3 + V(0, 0, 2.6), J[1] - d0 * 2 + V(0, 0, 2.0), 1.5); go("upper" + n, [J[0] + d0 * 2 - V(0, 0, 2.2), J[0] + d0 * L0 * .5 - V(0, 0, 3.4) + s0 * .8, J[1] - d0 * 1.5 - V(0, 0, 2.4)], 1.6, hose, None, 5, (0, 0, -1), smooth=5, solid=False)
            go("fore" + n, [J[1] - d * 3.4 + o * .5, J[1] + d * .8 + o * .8, J[1] + d * 6 + o * 1.7, J[1] + d * 13 + o * 1.7, J[2] + o * .9], [.6, 3.4, 2.2, 1.9, 2.8], gb, [1.0, 3.4, 2.4, 2.0, 2.4], 6, f); go("fore" + n, [J[1] + d * 1.0 - o * 1.3, J[1] + d * 6 - o * 1.9, J[1] + d * 13 - o * 1.7, J[2] - o * .8], [2.4, 1.5, 1.7, 2.6], bn, [2.4, 1.5, 1.6, 2.2], 5, f)
            web("fore" + n, (J[1] + d * 3 + o * 1.4, J[1] + d * 3 - o * 1.4, J[1] + d * 9 - o * 1.8, J[1] + d * 9 + o * 1.7), f); web("fore" + n, (J[1] + d * 9 + o * 1.7, J[1] + d * 9 - o * 1.8, J[1] + d * 16 - o * 1.4, J[1] + d * 16 + o * 1.5), f)
            L = float(np.linalg.norm(J[2] - J[1])); rod("fore" + n, J[1] + d * 2.4 - f * 1.9, J[2] - d * 1.4 - f * 1.2, 1.35); go("fore" + n, [J[1] + d * 1.5 + f * 2.0, J[1] + d * L * .5 + f * 2.8, J[2] - d * .6 + f * 1.2], [1.6, 1.8, 1.2], fleshpaint(.40, .95), None, 5, f, smooth=5, solid=False); go("fore" + n, [J[1] + d * L * t for t in (.86, .97)], [5.4, 5.0], goldpaint(.52, lines=1.2), [4.2, 4.0], 8, f)
            F, th, fw, bk, sd = s.fing[n]; w = J[2]; go("hand" + n, [w - fw * .3, w + fw * 1.8], [3.6, 4.8], bn, [2.4, 2.3], 6, bk)
            for row in F:
                h = S[row[0]]["head"]; k = (h - w) @ sd; go("hand" + n, [w + fw * 1.4 + sd * k * .55, h - fw * 2 + bk * .3, h], [1.4, 1.0, 1.8], bn, [1.5, 1.1, 1.8], 5, bk)
            for row, t in [(r, 0) for r in F] + [(th, 1)]:
                for j, b in enumerate(row):
                    p, q = S[b]["head"], S[b]["tail"]; u = unit(q - p); fr = S[b]["F"][:, 2]; w0 = (1.95, 1.7, 1.45)[j] * (1.1 if t else 1)
                    if j < 2: go(b, [p - u * .35, p + u * .5, (p + q) / 2, q - u * .3, q + u * .2], [w0 * .8, w0 * 1.08, w0 * .66, w0 * .95, w0 * .6], bn, None, 5, fr, solid=False)
                    else: go(b, [p - u * .5, p + u * .2, q, q + u * 2.4 - fr * .3, q + u * 5.2 - fr * 1.5], [w0 * 1.0, w0 * 1.16, w0 * .98, w0 * .62, .12], goldpaint(.60, 4, .9), None, 5, fr, solid=False)                                                   # gold stalls, as they were buried with, and sharpened
            hp, kn, hk, ft = [V(*p) for p in s.LEG[e]]; d0, d1, d2 = unit(kn - hp), unit(hk - kn), unit(ft - hk); o = unit(d0 - d1); x = unit(np.cross(d0, d1)); LT, LS = float(np.linalg.norm(kn - hp)), float(np.linalg.norm(hk - kn))
            long("thigh" + n, hp, kn, 5.4, (0, .4, -1), bow=.9, paint=gb); bearing("hips", hp + V(e * .6, 0, 0), V(1, 0, 0), 5.6, 5.4); bearing("thigh" + n, kn, x, 6.4, 4.8); go("thigh" + n, [kn + o * 2.2 - d0 * 2.0, kn + o * 3.2, kn + o * 2.4 + d1 * 1.8], [1.2, 3.6, 1.2], gb, [.8, 1.4, .8], 6, o)
            rod("thigh" + n, hp + d0 * 3 - o * 2.6, kn - d0 * 2.4 - o * 2.2, 1.7); go("thigh" + n, [hp + d0 * 1 + x * 2.4, hp + d0 * LT * .5 + x * 3.6 + o * .6, kn - d0 * 2 + x * 2.6], 1.8, hose, None, 5, x, smooth=5, solid=False); go("thigh" + n, [hp + d0 * 2 - x * 2.2 + o * 1.4, hp + d0 * LT * .5 - x * 3.0 + o * 2.0, kn - d0 * 2.4 - x * 2.0 + o * 1.2], [2.0, 2.6, 1.4], fleshpaint(.40, 1.1), None, 5, x, smooth=5, solid=False)
            long("shin" + n, kn + x * .5, hk, 4.2, o, bow=.7, paint=bn); go("shin" + n, [kn - x * 2.2 + d1 * 2, (kn + hk) / 2 - x * 2.4, hk - x * 1.3 - d1 * .5], [1.7, 1.3, 2.0], gb, None, 5, o); rod("shin" + n, kn + d1 * 3 - o * 2.6, hk - d1 * 1.2 - o * 1.9, 1.5); bearing("shin" + n, hk, x, 5.0, 3.6)
            web("shin" + n, (kn + d1 * 3 + x * .6, kn + d1 * 3 - x * 2.2, kn + d1 * LS * .8 - x * 2.0, kn + d1 * LS * .8 + x * .6), o)
            long("meta" + n, hk, ft, 3.8, (0, 0, -1), thin=.72, paint=gb); go("meta" + n, [hk - d2 * 4.2 + V(0, .2, .8), hk + d2 * .8], [.6, 2.6], bn, None, 5, (0, 0, 1)); go("meta" + n, [hk + d2 * 1 + V(0, 0, 2.0), (hk + ft) / 2 + V(0, 0, 2.6), ft + V(0, .4, 1.8)], 1.2, hose, None, 4, (0, 0, 1), solid=False)
            for i in (-1, 0, 1):
                y = ft + V(i * 2.7 + e * .4, -.7, -5.2 - (i == 0) * 1.4); go("foot" + n, [ft + V(i * .9, .1, 0), y], [2.0, 1.8], bn, None, 5, (0, 1, 0)); z = y + V(i * .8, -.1, -3.2); go("foot" + n, [y, z], [1.8, 1.5], bn, None, 5, (0, 1, 0), solid=False); go("foot" + n, [z + (0, 0, .5), z + V(i * .3, .5, -1.6), z + V(i * .7, -1.0, -4.6)], [1.8, 1.6, .12], goldpaint(.55, 4, .9), None, 5, (0, 1, 0), solid=False)
    def royal(s, go, bn, gb):
        """the broken sun is all the gold that has not been taken from him"""
        c, R = V(0, 89.5, 4.6), 14.0; at = lambda a, r: c + V(r * math.sin(a), r * math.cos(a) * .98, -r * math.cos(a) * .16); N = 18; gone = (3, 4)                                                                                   # the sun behind the empty place, with a piece out of it
        for i in range(N):
            if i in gone: continue
            a0, a1 = (2 * math.pi * (i + k) / N for k in (-.02, 1.02)); rr = lambda a: R * (1 + .035 * math.sin(3 * a + 1) + .02 * math.sin(7 * a)); ww = lambda a: 3.0 + .9 * math.sin(5 * a + .6); go("sun", [at(a0, rr(a0)), at(a1, rr(a1))], [ww(a0), ww(a1)], leafpaint(), [2.0, 2.0], 5, (0, .16, 1), turn=.5, solid=True)
        for i in range(24):
            a = 2 * math.pi * i / 24 + .13; L = (6.4, 3.6)[i % 2] * (1 + .25 * math.sin(i * 7.7))
            if .95 < a < 1.75 or 2.75 < a < 3.6: continue
            if i in (9, 17): L *= .45
            go("sun", [at(a, R + .4), at(a + .05, R + .8 + L * .55), at(a + .16 + .05 * math.sin(i * 3), R + .8 + L)], [2.3, 1.3, .15], leafpaint(), [1.6, 1.0, .15], 3, (0, .16, 1), solid=False)
        for e in (-1, 1): go("sun", [V(e * 6.5, 74, 8.4), V(e * 7.4, 77.5, 7.6), at(math.pi - e * .52, R)], [2.2, 1.8, 2.2], leafpaint(), 1.4, 5, (0, 0, 1))
    def sceptre(s, go, bn, gb):
        up, g = s.rod, s.grip; vb = biopaint(.54, 2.7, .3); red = tendrilpaint(.42)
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
