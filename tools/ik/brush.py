"""Brushes with height, for any mob or boss (first used on Nyarlathotep, 2026-12-31; the way of light comes from the pale hydra, ../hydra/head.py).
A brush gives colour, HEIGHT and wetness; the height is lit when it is baked: red in the half shade, small hard glints where it is wet. Flat noise looks like striped cloth beside it.
    paint = paint_(lambda q: (*bone(loc(q), .5), ), res=5)        a paint for mesh.Body: f(q) -> colour, height, wetness (, mask of holes)
    bone, hide, fibre, gilt (P, ...) -> colour, height, wetness   to mix by hand, also in clay.py
Your own animal: write another ramp (BONE, MEAT, SLICK ...) and pass its own tone. Colours are ramps from the darkest depth to the worn edge."""
import sys, math
from pathlib import Path
import numpy as np
_h = Path(__file__).resolve().parents[1]; sys.path.append(str(_h / "hydra")); [sys.path.append(str(p)) for p in (_h / "humbaba" / "phase1", _h / "humbaba" / "living")]
from head import vn, fb, vein, ramp, mix, sm, warpP
from flesh import mat, NOT
hx = lambda *a: [tuple(int(x[i:i + 2], 16) for i in (0, 2, 4)) for x in a]
BONE = hx("0a0809", "211a1d", "463a39", "746358", "a5957e", "d2c6aa", "f1ebd6")            # black in the depth, old ivory where it is worn
MEAT = hx("08060a", "17111a", "2c1c26", "472a30", "6d4a48", "a48c7c"); SLICK = hx("040509", "0b0f17", "161b28", "2a2c3c", "4a4452", "7a6a70", "b8a49c")      # flesh; and the hide of what lives in him: black with plum in it
BELLY = hx("1a161e", "3a3240", "645860", "968880", "c6b8a2"); GRIS = hx("1a1a22", "43424a", "77736f", "aea797", "dcd6c2"); GOLD = hx("160c06", "3c240c", "70491a", "a87a2c", "d8ac50", "ffe9a4"); FIRE = hx("2a0604", "7c1a06", "d8560c", "ff9c26", "ffda74", "fffbe2"); TOOTH = hx("22140e", "553a22", "8c6a40", "c0a06c", "e2cc9c", "faf0d4")
K_ = np.array((0, .80, -.36)); K_ = K_ / np.linalg.norm(K_)
FINE = 1.0                                                                 # more points for everything that is painted; set it in brush, clay and mesh together (mesh.finer)
def lit(c, h, wet, N, U, V_, res, sss=1.0, k=.62, slope=None):
    """light from the height. U, V_: the directions of the two sides of the picture, h: units. slope: the slope of the height in space, when it is known; then the light does not depend on the face"""
    res = res * FINE; gu = np.gradient(h, axis=0) * res if h.shape[0] > 1 else 0 * h; gv = np.gradient(h, axis=1) * res if h.shape[1] > 1 else 0 * h; gu, gv = np.clip(gu, -3, 3), np.clip(gv, -3, 3)
    n = N - gu[..., None] * U * k - gv[..., None] * V_ * k if slope is None else N - slope * k; n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9); side = np.sign(N[..., 0]) * np.abs(N[..., 0]) * .5; L = K_ + np.stack((side, 0 * side, 0 * side), -1); L = L / np.linalg.norm(L, axis=-1, keepdims=True); lam = .5 + .5 * (n * L).sum(-1)
    c = c * (.40 + .82 * lam)[..., None]; r = np.clip((.60 - lam) * 1.7, 0, 1) * sss * .6; c = c * (1 - r[..., None] * np.array((-.06, .24, .20)))
    H = np.stack((np.sign(N[..., 0]) * .40, np.full(h.shape, .80), np.full(h.shape, -.45)), -1); H = H / np.linalg.norm(H, axis=-1, keepdims=True); s = np.clip((n * H).sum(-1), 0, 1); g = (s ** 26 * .20 + s ** 120 * .80) * wet; R = np.clip(1 - np.abs(n[..., 2]) - .45, 0, 1) * np.clip(-n[..., 1] + .4, 0, 1) * .10 * wet; return np.clip(c + g[..., None] * np.array((214, 226, 250)) * .74 + R[..., None] * np.array((120, 130, 190)), 0, 255)
def paint_(f, res=5.0, soil=.4, sss=1.0, raw=False):
    """f(q) -> colour, height, wetness (+ mask of holes)"""
    def g(q):
        r = f(q); c, h, w = r[:3]; P = q.P; u = P[-1, 0] - P[0, 0] if P.shape[0] > 1 else np.array((1., 0, 0)); v = P[0, -1] - P[0, 0] if P.shape[1] > 1 else np.array((0, 1., 0)); u, v = u / (np.linalg.norm(u) + 1e-9), v / (np.linalg.norm(v) + 1e-9); c = lit(c, h, w, q.N, u, v, res, sss)
        if len(r) > 3: c = c.copy(); c[r[3]] = np.nan
        return c
    m = mat(g, res, raw); m.soil = soil; return m
def loc(q): """where on the limb, with every limb its own piece of the noise"""; return q.l + np.array((q.seed * 7.13 % 91, q.seed * 3.77 % 67, q.seed * 5.31 % 83))
ends = lambda q, a=.16: np.clip(np.maximum(a - q.v, q.v - 1 + a) / a, 0, 1)
# ---------- colour, height, wetness of what he is made of
def bone(P, tone=.55, lon=(1, .20, 1), edge=0., hollow=0., gore=.5, seed=0):
    """old wet bone. lon: how the grain is stretched; edge 0..1: worn pale; hollow 0..1: black and full of meat"""
    g = fb(P * lon, 1.0, 11 + seed, 3) - .5; mid = fb(P, 3.2, 13 + seed) - .5; big = fb(P, 8, 15 + seed, 2) - .5; pore = sm(vn(P, .55, 17), .80, .93) * sm(fb(P, 4, 19, 2), .44, .62); cr = vein(P * lon * 1.0 + 0, 4.4, 21); crk = sm(cr, .016, .002) * sm(fb(P, 5, 23, 2), .40, .55)
    c = ramp(BONE, tone + .42 * g + .42 * mid + .30 * big + .34 * edge - .50 * hollow); c = mix(c, c * (.94, .76, .72), sm(fb(P, 5.2, 25), .46, .62) * .7); c = mix(c, (20, 7, 8), pore * .75 + crk * .85); h = .34 * g + .40 * mid - .35 * pore - .34 * crk
    m = fb(P, 3.6, 27) * .62 + fb(P * lon, 1.7, 29, 3) * .38 + .22 * hollow - .20 * edge - (.5 - gore) * .25; k = sm(m, .575, .605); fib = fb(P * (np.array(lon) ** .9), .50, 31, 2) - .5; mc = ramp(MEAT, .44 + 1.05 * fib + .4 * mid - .15 * hollow); mc = mix(mc, (150, 128, 116), sm(fb(P, 1.3, 33, 2), .60, .74) * .40); c = c * (1 - k[..., None]) + mc * k[..., None]; c = mix(c, (12, 3, 5), sm(np.abs(m - .58), .016, 0) * .7); return c, h + k * (.26 + .30 * fib), .55 + .75 * k + .30 * (1 - edge)
def hide(P, tone=.42, under=None, seed=0, stretch=0.):
    """the hide of the thing: black and slick, plum where blood stands under it, veins lie on it like roots, scars. under 0..1: the belly side, pale"""
    big, mid, cell = fb(P, 7, 41 + seed, 3) - .5, fb(P, 2.2, 43 + seed, 3) - .5, vn(warpP(P, 1.2, .8, 45), .8, 47) - .5; t = tone + .5 * big + .30 * mid + .10 * cell; c = ramp(SLICK, t)
    if under is not None: b = np.clip(under + .5 * mid + .5 * big, 0, 1); c = c * (1 - b[..., None]) + ramp(BELLY, .42 + .6 * mid + .5 * big) * b[..., None]
    c = mix(c, (92, 24, 36), sm(fb(P, 4.4, 49, 3), .55, .70) * .45 + stretch * .3); d1 = vein(P, 5.2, 51); c = mix(c, (58, 38, 74), sm(d1, .050, .0) * .55); d2 = vein(P, 2.0, 53); c = mix(c, (126, 34, 40), sm(d2, .026, .004) * .55 * sm(fb(P, 5, 55, 2), .42, .6)); h = .42 * mid + .16 * cell + .42 * sm(d1, .055, 0) + .12 * sm(d2, .03, 0)
    sc = sm(np.abs(fb(P * (.5, 1.6, .7), 4, 57, 2) - .5), .014, 0) * sm(fb(P, 6, 59, 2), .56, .66); c = mix(c, (170, 118, 108), sc * .7); return c, h + .3 * sc, .95 + .5 * sm(fb(P * (1, .2, 1), 1.2, 61, 2), .5, .66)
def fibre(th, s, P, n=9, twist=.10, tone=.46, pale=.4):
    """muscle or sinew: bundles that lie beside each other, each round, each with its own tone"""
    a = th / (2 * np.pi) * n + s * twist + .55 * (fb(P, 3.4, 71, 2) - .5) * 2; i = np.floor(a); x = a - i; own = np.mod(np.sin(i * 12.99 + 3.1) * 43758.5, 1) - .5; r = np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)); fine = fb(np.stack((a * .8, s * .16, 0 * s), -1) + 40, .35, 73, 2) - .5; c = ramp(MEAT, tone + .30 * own + .30 * (r - .7) + .55 * fine); c = mix(c, (150, 142, 128), sm(own + pale * 1.0 - .5, 0, .3) * .50); c = mix(c, (14, 3, 6), sm(r, .45, .05) * .85); return c, .55 * r + .14 * fine, 1.1 + 0 * r
def gilt(P, tone=.62, seed=0):
    d = fb(P, 1.7, 81 + seed, 3) - .5; f = vn(P, .5, 83) - .5; t = fb(P, 3.4, 85, 3); c = ramp(GOLD, tone + .55 * d + .16 * f); c = mix(c, (30, 40, 34), sm(t, .56, .70) * .45); return mix(c, (36, 14, 10), sm(fb(P, 2.2, 87, 3), .58, .70) * .7), .5 * d + .10 * f, 1.15 + 0 * d
# ---------- the names king.py uses
ICE = hx("010206", "071222", "143654", "4a86ac", "b0daf0", "f4fbff")
def biopaint(tone=.44, seg=3.4, gold=0.0, res=5.0, chan=1.0, lume=0.0):
    """a bone of his limbs: grown in two strands that wind round each other, sinew at both ends. lume: every so many units a small cold light sits in it, on both outer sides"""
    def f(q):
        P = loc(q); e = ends(q, .20); tw = np.sin(q.th * 2 + q.s * .16 + 2.6 * (fb(P, 8, 5, 2) - .5) + q.seed); gr = np.exp(-((tw + .8) / .34) ** 2) * (1 - e); c, h, w = bone(P, tone + .06, edge=np.clip(tw - .55, 0, 1) * 1.1, hollow=gr * .9); h = h + .50 * tw - .45 * gr; f_, hf, wf = fibre(q.th, q.s, P, 7, .05, .50, .55); k = sm(e + .9 * (fb(P * (1, .25, 1), 1.2, 7, 2) - .5), .30, .62); c, h, w = c * (1 - k[..., None]) + f_ * k[..., None], h * (1 - k) + k * (hf + .25), w * (1 - k) + wf * k
        if lume: z = (np.mod(q.s / lume + .5, 1) - .5) * lume; y = np.minimum(np.abs(np.abs(q.th) - np.pi / 2), 9) * q.W / 2; d = np.hypot(z, y); c = mix(c, (10, 26, 44), sm(d, .95, .5) * .8); g = sm(d, .46, .16); c = c * (1 - g[..., None]) + ramp(ICE, .95 - .3 * d) * 1.35 * g[..., None]; w = w * (1 - g)
        return c, h, w
    return paint_(f, res, .45)
def veinpaint(tone=.46, res=5.0):
    def f(q): P = loc(q); c, h, w = fibre(q.th, q.s, P, 6, .12, tone + .02, .45); e = ends(q, .22); c = mix(c, ramp(GRIS, .55 + .8 * (fb(P * (1, .3, 1), .8, 9, 2) - .5)), sm(e, .1, .8) * .75); return c, h, w
    return paint_(f, res, .3)
def capsule(tone=.55):
    def f(q): P = loc(q); m = fb(P, 2.4, 91, 3) - .5; e = ends(q, .28); c = ramp(GRIS, tone + .5 * m - .20 * e); c = mix(c, (58, 26, 40), np.clip(e * 1.2 + m, 0, 1) * .7); d = vein(P, 2.2, 93); c = mix(c, (70, 62, 96), sm(d, .03, .004) * .5); return c, .5 * m + .2 * sm(d, .04, 0) + .35 * e, 1.35 + 0 * m
    return paint_(f, 5.2, .25)
def webpaint(hole=.47):
    def f(q): P = q.P; e = np.minimum(np.minimum(q.u, 1 - q.u) * 1.3, np.minimum(q.v, 1 - q.v)); h_ = fb(warpP(P, 2, 1.4, 95), 2.6, 97, 2) * .66 + vn(P, .9, 99) * .34 + .18 * np.clip(e * 4, 0, 1) - .09; c = ramp(BELLY, .34 + 1.1 * (h_ - .34) * -1 + .30 + .6 * (fb(P * (1, .3, 1), .7, 101, 2) - .5)); c = mix(c, (74, 20, 32), sm(vein(P, 2.2, 103), .04, .005) * .7); lip = sm(np.abs(h_ - hole + .03), .05, 0); c = mix(c, (196, 186, 168), lip * .5); return c, .5 * lip + .4 * (h_ - .4), 1.2 + 0 * e, h_ > hole
    return paint_(f, 5.0, .3)
def hosepaint(tone=.36, per=1.6, R=None, hot=None, res=5.0, flesh=True):
    """a tentacle. Rings only as folds, that come and go; a belly with two rows of small mouths; it burns in the folds where hot says so"""
    def f(q):
        P = loc(q); W = np.maximum(q.W, .5); wob = fb(P, 5, 105, 2) - .5; y = q.s / (per * 2.1) + .10 * np.sin(q.th) + .9 * wob; x = np.mod(y, 1); k = np.floor(y); own = np.mod(np.sin(k * 78.2 + q.seed) * 43758.5, 1); deep = sm(fb(P, 6, 107, 2), .34, .58) * (.45 + .55 * own); dome = np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)); under = sm(-np.cos(q.th), .45, .95)
        c, h, w = hide(P, tone + .02 + .10 * (dome - .6) * deep, under * .85); fold = sm(dome, .55, .10) * deep; c = c * (1 - fold[..., None] * np.array((.70, .78, .74))); h = h + .55 * dome * deep
        if W.max() > 2.4:                                                                         # the small mouths of the belly
            a = (np.abs(np.abs(q.th) - np.pi) * W / 2 - W * .17) / (W * .13); z = np.mod(q.s / (W * .42) + .5 * (q.th > 0), 1) - .5; r = np.hypot(a, z / .34); k_ = (under > .02) * .45; ring_ = np.exp(-((r - .85) / .22) ** 2) * k_; pit = sm(r, .72, .40) * k_; c = mix(c, (168, 154, 142), ring_ * .65); c = mix(c, (40, 6, 12), pit * .9); h = h + .45 * ring_ - .6 * pit
        if hot is not None: h_ = hot(q.P); b = np.clip(h_ * 1.25 - .15, 0, 1) * np.clip(sm(dome, .62, .18) * (.35 + .65 * deep) + .8 * sm(vein(P, 2.6, 109), .035, .008), 0, 1); c = mix(c, (150, 30, 14), np.clip(h_, 0, 1) * .30); c = c * (1 - b[..., None]) + ramp(FIRE, .22 + .55 * b * (.7 + .5 * h_)) * 1.15 * b[..., None]; w = w * (1 - b)
        return c, h, w
    return paint_(f, res, .3)
def railpaint():
    def f(q): P = loc(q); m = fb(P, 2.6, 111, 3) - .5; c, h, w = bone(P, .46, lon=(1, .5, 1)); p = fb(warpP(P, 2, 1.2, 113), 2.0, 115, 2) + .16 * np.cos(q.th); g = sm(p, .61, .72); c = mix(c, (96, 22, 14), sm(p, .52, .64) * .7); c = c * (1 - g[..., None]) + ramp(FIRE, np.minimum(.24 + (p - .61) * 2.4, .66)) * g[..., None]; return c, h - .8 * g, w * (1 - g)
    return paint_(f, 5.4, .1)
def goldpaint(tone=.62, res=5.0, lines=0.0):
    def f(q):
        P = loc(q); c, h, w = gilt(P, tone)
        if lines: x = np.mod(q.s / lines, 1); g = sm(np.abs(x - .5), .30, .42); c = c * (1 - .5 * g[..., None]); h = h - .3 * g
        return c, h, w
    return paint_(f, res, .3, .3)
def leafpaint():
    """gold laid on something that went on growing: it split and curled off"""
    def f(q): P = loc(q); a, ha, wa = gilt(P, .66); b, hb, wb = bone(P, .36); m = fb(warpP(P, 1.6, 1, 117), 2.8, 119, 3); k = sm(m, .462, .474); r = sm(np.abs(m - .476), .014, 0); c = b * (1 - k[..., None]) + a * k[..., None]; c = mix(c, (255, 236, 176), r * .55); c = c * (1 - sm(np.abs(m - .455), .016, 0) * .6)[..., None]; return c, ha * k + hb * (1 - k) + .35 * k, wa * k + wb * (1 - k)
    return paint_(f, 5.0, .3, .3)
def toothpaint(gold=False):
    def f(q):
        P = loc(q)
        if gold: return gilt(P, .66)
        l = fb(P * (1, .16, 1), .5, 121, 3) - .5; b = fb(P, 1.8, 123, 2) - .5; v = q.v; c = ramp(TOOTH, .34 + .62 * sm(v, .02, .5) + .30 * l + .30 * b); c = mix(c, (64, 22, 18), sm(v + .3 * b, .24, .0) * .85); c = mix(c, (70, 48, 26), sm(l, .10, .24) * .5); return c, .24 * l + .1 * b, 1.1 + 0 * v
    return paint_(f, 6, .15)
def pitch(t=.3): return paint_(lambda q: (ramp(hx("030103", "0c0508", "22090f", "44141a"), t * .6 + .9 * (fb(q.P, 2, 125, 3) - .5) + .1), .4 * fb(q.P, 1.6, 127, 3), .9 + 0 * q.P[..., 0]), 4, 0)
def glasspaint():
    """teeth one can see through: dark core, cold clear point, dirty at the root"""
    def f(q): P = loc(q); l = fb(P * (1, .14, 1), .5, 231, 3) - .5; c = ramp(hx("120b0a", "38281f", "6e5c48", "a3957a", "cfc5aa", "efe8d2"), .18 + .62 * sm(q.v, .02, .75) + .26 * l); core = np.exp(-(np.sin(q.th) / .5) ** 2) * sm(q.v, .9, .3); c = mix(c, (44, 62, 62), core * .40); c = mix(c, (30, 18, 16), sm(q.v, .28, .08) * .85); return c, .2 * l, 1.7 + 0 * l
    return paint_(f, 6, .05, .3)
def finpaint(rays=0):
    """the skin of a fin: dark, thin, torn at the edge, light seeps through"""
    def f(q): P = q.P; m = fb(warpP(P, 2, 1.2, 241), 2.6, 243, 2); c = ramp(hx("06080e", "101a26", "2a2c40", "5c4450", "a07468"), .30 + .9 * (m - .4) + .30 * q.v); v = vein(P, 2.4, 245); c = mix(c, (130, 34, 40), sm(v, .035, .006) * .55); fi = np.abs(np.sin(q.u * 9.4)) ** 8; c = mix(c, (176, 140, 104), fi * .35); tear = q.v + .55 * (fb(P, 1.6, 247, 2) - .5) - .10 * np.cos(q.u * 6.28); return c, .3 * fi + .3 * (m - .5), 1.4 + 0 * m, (tear > .80) | (vn(P, 1.5, 249) > .86)
    return paint_(f, 5.4, .1)
def gillpaint():
    """gills: a red comb, wet"""
    def f(q): P = q.P; a = q.u * 7.5 + .3 * fb(P, 1.2, 291, 2); x = np.mod(a, 1); r_ = np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)); c = ramp(hx("16040a", "4a0f18", "8a2428", "b84a42", "e09078"), .28 + .40 * r_ + .5 * (fb(P, 1.1, 293, 2) - .5) - .2 * q.v); return c, .4 * r_, 1.7 + 0 * r_, (x > .86) & (q.v > .25) | (q.v > .84 + .16 * np.sin(np.floor(a) * 2.7))
    return paint_(f, 5.4, .1)
