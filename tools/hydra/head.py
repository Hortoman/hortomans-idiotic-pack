"""The pale hydra's head: concepts as real models (cut faces with painted skin, what the game can show). python3 head.py [A B C] writes pictures/head_<x>.jpg
Units: 16 to a block. Front is -z, up is y. Shape and paint live in one 'material' space (the drawing's proportions); warp() turns it into each version, so all share the brushes."""
import sys, math
from pathlib import Path
import numpy as np
from numba import njit, prange
from scipy.interpolate import PchipInterpolator as Pc
from scipy.ndimage import uniform_filter, map_coordinates, gaussian_filter
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; RES = 7.0
# ---------- noise
@njit(parallel=True, fastmath=True, cache=True)
def _vn(P, seed):
    out = np.empty(P.shape[0], np.float32)
    for n in prange(P.shape[0]):
        x, y, z = P[n, 0], P[n, 1], P[n, 2]; i, j, k = math.floor(x), math.floor(y), math.floor(z); u, v, w = x - i, y - j, z - k
        u, v, w = u*u*u*(u*(u*6-15)+10), v*v*v*(v*(v*6-15)+10), w*w*w*(w*(w*6-15)+10); s = 0.
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    h = (int(i+a)*374761393 + int(j+b)*668265263 + int(k+c)*1440662683 + seed*974711) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = (h ^ (h >> 16)) & 0xffff
                    s += h/65535. * (u if a else 1-u) * (v if b else 1-v) * (w if c else 1-w)
        out[n] = s
    return out
def vn(P, k, seed=0): return _vn((P / k + seed * 1.37 + 100).reshape(-1, 3).astype(np.float64), seed).reshape(P.shape[:-1])
def fb(P, k, seed=0, n=4, g=.55): return sum(vn(P, k / 2.03**i, seed + 11*i) * g**i for i in range(n)) / sum(g**i for i in range(n))
def warpP(P, k, a, seed): return P + a * np.stack([fb(P, k, seed + s, 2) - .5 for s in (1, 2, 3)], -1)
def vein(P, k, seed): return np.abs(fb(warpP(P, k*.8, k*.7, seed), k, seed+5, 2, .35) - .5)          # 0 on the line
sm = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x - a) / (b - a), 0, 1))
def mix(c, d, a): a = np.clip(a, 0, 1)[..., None]; return c * (1 - a) + np.asarray(d, float) * a
def ramp(cols, t): cols = np.array(cols, float); t = np.clip(t, 0, 1) * (len(cols) - 1); i = np.minimum(t.astype(int), len(cols) - 2); f = (t - i)[..., None]; return cols[i] * (1 - f) + cols[i+1] * f
def psd(z, y, poly):
    """signed distance to a polygon in the side view, inside negative"""
    P = np.array(poly, float); d = np.full(z.shape, 1e9); ins = np.zeros(z.shape, bool)
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        ex, ey = x1 - x0, y1 - y0; t = np.clip(((z-x0)*ex + (y-y0)*ey) / (ex*ex + ey*ey), 0, 1); d = np.minimum(d, np.hypot(z-x0-t*ex, y-y0-t*ey))
        ins ^= ((y0 > y) != (y1 > y)) & (z < (x1-x0) * (y-y0) / (y1-y0 + 1e-12) + x0)
    return np.where(ins, -d, d)
def seg(P, pts):
    d = np.full(P.shape[:-1], 1e9); at = d * 0; run = 0
    for a, b in zip(pts[:-1], pts[1:]):
        e = b - a; L = np.linalg.norm(e); t = np.clip(((P - a) @ e) / (L*L + 1e-9), 0, 1); q = np.linalg.norm(P - a - t[..., None]*e, axis=-1); at = np.where(q < d, run + t*L, at); d = np.minimum(d, q); run += L
    return d, at
# ---------- shape, from his drawing (72 units are 1280 pixels of it)
tab = lambda s: Pc(*np.array([[float(v) for v in p.split(":")] for p in s.split()]).T)
UP = dict(T=tab("-72:2.6 -71.6:6 -70.8:9.6 -69:12.6 -65:14.6 -58:15.9 -50:16.8 -40:18.6 -30:21 -24:22.8 -18:24.1 -12:24.8 -6:25.5 -2:25.2 1:23.6"), B=tab("-72:.2 -71.6:.12 -70.8:.1 -69:.1 -61:.1 -56:1.2 -51:3.8 -44:4.2 -36:3.0 -28:1.2 -22:-.4 -14:-1.8 -8:-3 1:-4"), W=tab("-72:5.2 -71.6:6.8 -70.8:7.6 -69:8.4 -65:8.7 -60:8.2 -53:6.3 -45:6.2 -37:7.6 -29:9.8 -22:11.4 -16:12.2 -10:11.8 -4:10.2 1:8.8"),
          rings=[-72, -71.6, -70.8, -69, -65, -61, -56, -51, -44, -36, -29, -23.5, -19, -15, -11, -7, -3, 1], n=16, p=.66)
JAW = dict(T=tab("-71:-.2 -70.6:-.12 -69:-.1 -61:-.15 -56:-1.4 -50:-3 -40:-3.1 -30:-1.8 -22:.2 -14:1.4 -5:1"), B=tab("-71:-1.4 -70.6:-3.6 -69:-5.4 -65:-6.6 -58:-7.4 -50:-7.6 -40:-7.6 -31:-8.6 -24:-11 -18:-13.6 -12:-14.2 -8:-12.2 -5.5:-8.6 -4:-4.5"), W=tab("-71:4.4 -70.6:5.8 -69:6.9 -65:7.4 -60:7 -53:5.3 -42:5.2 -32:6.4 -24:8.8 -14:10.2 -8:9.4 -5.5:8.2 -4:5.5"),
           rings=[-71, -70.6, -69, -65, -60, -54, -47, -39, -31, -25, -20, -15, -10, -7.5, -5.5, -4], n=12, p=.66)
NECK = dict(T=tab("-6:23.6 2:22.8 10:20.6 24:17 40:15"), B=tab("-6:-6.6 2:-7.6 12:-9.6 24:-11 40:-12"), W=tab("-6:8.8 2:8 12:7.8 24:8.2 40:8.6"), rings=[-6, 0, 6, 12, 18, 25, 32, 40], n=16, p=.9)
def pw(G, z, up):
    f = 1 - np.clip((np.asarray(z, float) + 60) / 10, 0, 1); return G["p"] - (.42 * f if (G is UP and not up) or (G is JAW and up) else .16 * f * (G is not NECK))
def ring(G, z, th):
    T, B, W = (float(G[k](z)) for k in "TBW"); m = (T + B) / 2 - (0 if G is not UP else .08 * (T - B)); s, c = np.sin(th), np.cos(th); p = np.where(c > 0, pw(G, z, True), pw(G, z, False))
    return np.stack((W * np.sign(s) * np.abs(s)**p, m + np.where(c > 0, T - m, m - B) * np.sign(c) * np.abs(c)**p, np.full(np.shape(th), z)), -1)
def sx(z, y, G=UP):
    T, B, W = (G[k](z) for k in "TBW"); m = (T + B) / 2 - (0 if G is not UP else .08 * (T - B)); u = np.clip(np.where(y > m, (y - m) / (T - m), (m - y) / (m - B)), 0, .995); p = np.where(y > m, pw(G, z, True), pw(G, z, False)); return W * (1 - u**(2 / p))**(p / 2)
# ---------- the three
V = dict(
 A=dict(lean=0.92, seed=3, extra=5, name="A  THE PATIENT", sub="closest to your drawing", teeth=[0, 13, 28, 46, 68, 94], top=[35, 38, 38, 33, 27], ltop=[17, 18, 18, 16, 13], eye=(4.7, 2.5), hue=(1, 1, 1), veins=1.0, rub=1.0, staples=7, ears=1, bonepale=.06),
 B=dict(lean=0.8, seed=11, extra=6, name="B  THE STILLBORN", sub="swollen skull, short face, one eye far too big", teeth=[0, 17, 36, 60, 92], top=[31, 39, 34, 28], ltop=[19, 16, 18, 14], eye=(6.3, 2.9), hue=(.985, .985, 1.03), veins=1.75, rub=1.25, staples=5, ears=3, bonepale=.1),
 C=dict(lean=1.45, seed=24, extra=7, name="C  THE GRIN", sub="long, starved, teeth climbing the nose as far as the nostrils", teeth=[0, 11, 23, 36, 51, 69, 92], top=[42, 48, 47, 46, 43, 37], ltop=[24, 25, 23, 20, 17, 13], eye=(3.9, 2.0), hue=(1.0, .99, .93), veins=.9, rub=.8, staples=10, ears=2, bonepale=.2))
def warp(P, k):
    P = np.array(P, float); x, y, z = P[..., 0], P[..., 1], P[..., 2]
    if k == "B":
        f = sm(z, -24, -62); z2 = np.where(z < -22, -22 + (z + 22) * .72, z); d = np.exp(-((z + 10) / 12.5)**2) * sm(y, 6, 26); y2 = y + 8.5 * d + f * np.where(y > 0, y * .10, 0); x2 = x * (1 + .22 * np.exp(-((z + 10) / 12)**2) * sm(y, 4, 24) + .10 * f) + .9 * f * sm(y, -4, 14)
        j = sm(-y, -.5, 2) * f; return np.stack((x2 - 1.2 * j, y2, z2 - 2.2 * j), -1)                 # the lower jaw a little too long and off to a side
    if k == "C":
        f = sm(z, -20, -60); z2 = np.where(z < -20, -20 + (z + 20) * 1.16, z); y2 = np.where(y > 0, y * (1 - .13 * f - .05 * (1 - f)), y * (1 + .12 * f)); hol = np.exp(-((z + 34) / 11)**2) * np.exp(-((y - 8) / 6)**2)
        return np.stack((x * (1 - .16 * f - .13 * hol - .04), y2, z2), -1)
    return P
# ---------- zones on the side of the face (z, y)
FOLD = [(-24.5, 23.4), (-23.7, 20), (-22.6, 15.5), (-21, 10), (-19.8, 6), (-19.4, 3)]; TIP = (-12.6, 17.6); JFOLD = [(-19, 1.6), (-19.8, -3), (-19.4, -7.5), (-17.4, -13.2)]; JTIP = (-7, 1.2)
foldz = lambda y: np.interp(y, [-15, -7, -3, 1.6, 3, 6, 10, 15.5, 20, 24], [-17.2, -19.4, -19.8, -19, -19.4, -19.8, -21, -22.6, -23.7, -24.5])
GAP = [(-13, 17), (-16.6, 13.5), (-18.4, 9), (-18.2, 4.2), (-13, 2.6), (-7.5, 3.4), (-5, 7.5), (-5.6, 12.5), (-8.6, 15.6)]
EYE = (-11.6, 9.4)
# ---------- brushes: each gives colour, height, wetness
SKIN_ = [(84, 72, 68), (134, 122, 114), (180, 170, 158), (210, 203, 190), (229, 224, 211), (243, 240, 230)]
BONE_ = [(50, 34, 24), (98, 72, 50), (148, 120, 88), (188, 164, 126), (214, 196, 160), (232, 220, 192)]
MEAT_ = [(26, 8, 8), (62, 18, 16), (102, 34, 28), (134, 58, 46), (168, 98, 78), (204, 154, 126)]
TOOTH_ = [(40, 28, 18), (92, 70, 44), (146, 120, 82), (190, 168, 126), (218, 204, 168), (240, 233, 208)]
FAT_ = [(86, 56, 40), (142, 106, 76), (186, 154, 114), (212, 188, 148), (230, 214, 182)]
def skin(P, v, sore, dirt):
    """pale, thin, blind-cave skin: blood shines through where it is thin, veins lie at two depths, capillaries break near the wounds"""
    big = fb(P, 9, 3); mid = fb(P, 2.6, 9); pore = vn(P, .42, 21); cell = vn(warpP(P, 1.2, .8, 5), .9, 23)
    wr = np.abs(fb(warpP(P * (1, .55, 1.5), 3, 2, 31), 2.2, 33, 3) - .5); crease = sm(wr, .045, 0) * v.get('crease', 1)
    neck = sm(P[..., 2], -2, 9); fold = np.mod(P[..., 2] * .27 + .10 * P[..., 1] * np.sin(P[..., 2]*.2) * .4 + 1.5 * fb(P, 8, 41, 2), 1); fd = np.exp(-(np.minimum(fold, 1-fold) / .09)**2) * neck
    h = .55 * (mid - .5) + .10 * (pore - .5) + .16 * (cell - .5) - .22 * crease - .5 * fd + .25 * np.sin(np.pi * fold) * neck + .9 * np.sin(1.1 * P[..., 1] + 2.2 * fb(P * (1, 1, .3), 6, 43, 2) * 3) * neck * .5
    c = ramp(SKIN_, .70 + .42 * (big - .5) + .24 * (mid - .5) + .05 * (pore - .5) - .16 * crease - .16 * fd)
    rub = np.clip((fb(P, 7, 51, 3) - .46) * 3.2, 0, 1) * .15 + sore * .46; c = mix(c, c * (1.0, .78, .74), np.clip(rub * v["rub"], 0, .95)); c = mix(c, (206, 118, 112), np.clip(sore * 1.2 - .35, 0, .5) * v["rub"])
    c = mix(c, c * (.90, .93, 1.0), sm(fb(P, 6, 57, 2), .54, .72) * .7)                          # cold patches
    d1 = vein(P * (1, 1, .75), 7.5, 61); k1 = v["veins"] * (.55 + .8 * vn(P, 9, 67)); c = mix(c, (140, 146, 156), sm(d1, .062, .0) * .40 * k1); core = sm(d1, .020, .004); c = mix(c, (98, 106, 130), core * .52 * k1); h = h + .30 * sm(d1, .05, 0) * np.minimum(k1, 1.2)
    d2 = vein(P, 3.4, 71); c = mix(c, (140, 104, 142), sm(d2, .022, .002) * .42 * v["veins"] * sm(fb(P, 5, 73, 2), .42, .6))
    d3 = vein(P, 1.7, 81); d4 = vein(P, .95, 83); cap = np.clip(sm(fb(P, 4.5, 87, 2), .48, .66) * .34 + sore * .9, 0, 1); c = mix(c, (150, 52, 52), sm(d3, .030, .004) * .62 * cap); c = mix(c, (168, 78, 72), sm(d4, .042, .006) * .42 * cap)
    pet = sm(vn(P, .55, 91), .84, .93); c = mix(c, (150, 34, 44), pet * cap * .55)                  # pin-prick bleedings
    g = np.clip(dirt * 1.5 + (fb(P, 3.2, 95) - .55) * 2.2 * (dirt > .02) + fd * .5 * dirt, 0, 1); c = c * (1 - g[..., None] * np.array((.46, .56, .66))); c = mix(c, (66, 48, 36), np.clip(g * 1.4 - .75, 0, .7) * (.5 + vn(P, .6, 97)))
    run = fb(P * (1, .14, 1), .9, 99, 2); wet = .55 + .8 * sm(run, .50, .66); return c, h, wet
def crust(c, h, wet, P, near, seed=0, pus=1.0):
    """old blood and pus along a cut: near 1 at the edge, 0 far away. Dark scab at the edge, a brown stain further off, runs downwards, yellow matter in beads"""
    a = fb(P, 2.0, 101 + seed); run = fb(P * (1, .16, 1), 1.0, 103 + seed, 2); w = near * 1.25 + (a - .5) * 1.5 + (run - .5) * 1.1 * (near > .02) - .42
    c = mix(c, (150, 84, 62), sm(w, -.28, .1) * .55 * (near > .01)); c = mix(c, (92, 26, 20), sm(w, .02, .18) * .85); s = sm(w, .26, .42); cr = vn(P, .7, 107 + seed); c = mix(c, np.stack((38 + 46*cr, 10 + 12*cr, 10 + 8*cr), -1), s * .93); h = h + s * (.25 + .5 * cr)
    p = sm(fb(P * (1, .55, 1), 1.5, 109 + seed, 3) + .34 * near, .76, .86) * (near > .08) * pus; pc = ramp([(112, 98, 58), (164, 150, 96), (200, 190, 142), (224, 218, 180)], .25 + .9 * vn(P, .8, 113)); c = c * (1 - p[..., None] * .92) + pc * p[..., None] * .92; h = h + .55 * p; return c, h, np.maximum(wet * (1 - .75 * s), p * .8)
def bone(P, v):
    """bare bone with what the knife left on it"""
    lon = fb(P * (1, 1, .22), 1.1, 121, 3); mid = fb(P, 3, 123); pit = sm(vn(P, .6, 127), .78, .92) * sm(fb(P, 5, 129, 2), .42, .6); cr = vein(P * (1, 1, .5), 5.5, 131); h = .5 * (mid - .5) + .22 * (lon - .5) - .55 * pit - .5 * sm(cr, .014, .002)
    c = ramp(BONE_, .70 + v["bonepale"] * .5 + .55 * (mid - .5) + .45 * (lon - .5)); c = mix(c, (52, 18, 14), pit * .8 + sm(cr, .013, .002) * .85)
    st = fb(P, 6, 133, 4); s = sm(st, .44, .60); c = mix(c, c * (.80, .56, .46), s * .75); run = fb(P * (1, .18, 1), 1.2, 135, 2); c = mix(c, (92, 22, 18), sm(st * .6 + run * .5, .585, .66) * .72)
    m = st * .55 + fb(P * (1, .8, .3), 2.4, 137, 3) * .5; mm = sm(m, .575, .60); fib = fb(P * (1.2, 1, .16), .5, 139, 2); mc = ramp(MEAT_, .52 + 1.1 * (fib - .5) + .5 * (mid - .5)); fas = sm(fb(P, 1.6, 141, 2), .58, .7); mc = mix(mc, (222, 190, 172), fas * .55); c = c * (1 - mm[..., None]) + mc * (.90, .82, .80) * mm[..., None]; h = h + mm * (.75 + .5 * (fib - .5)); c = mix(c, (30, 6, 8), sm(np.abs(m - .575), .012, 0) * .7)
    return c, h, .35 + .9 * mm + .5 * s
def raw(P, dark=0.):
    fib = fb(P * (1, .6, .25), .7, 151, 3); c = ramp(MEAT_, .46 - dark + 1.0 * (fib - .5) + .5 * (fb(P, 2.4, 153) - .5)); w = sm(vein(P, 2.2, 155), .03, .004); c = mix(c, (220, 176, 156), w * .5); return c, .6 * (fib - .5) + .5 * (fb(P, 1.6, 157) - .5), np.full(fib.shape, 1.1)
def flayed(P, rad):
    """the inside of the peeled skin: yellow fat in lobes, white web, vessels torn off; rad: folds that run to the point where it is tied"""
    f = np.sin(rad * 9 + 2.4 * fb(P, 3, 161, 2)); lobe = vn(warpP(P, .9, .6, 163), .85, 165); c = ramp(FAT_, .70 + .55 * (lobe - .5) + .16 * f + .5 * (fb(P, 3, 167) - .5)); c = mix(c, (196, 132, 108), sm(fb(P, 3.4, 169, 3), .47, .62) * .45); web = sm(vein(P, 1.4, 171), .035, .006); c = mix(c, (244, 224, 200), web * .45); ve = vein(P, 3.2, 173); c = mix(c, (134, 24, 30), sm(ve, .022, .004) * .85); c = mix(c, (96, 58, 92), sm(vein(P, 4.2, 175), .016, .003) * .6)
    return c, .55 * f + .5 * (lobe - .5), np.full(lobe.shape, 1.25)
def slabs(v, low):
    """each: side, middle (degrees round the front), half width, foot, top, lean, slant of the bite, slant of the root, how far it stands out. Back to front"""
    g = np.random.default_rng(v["seed"] + 50 * low); E, tops = v["teeth"], v["ltop"] if low else v["top"]; out = []
    for sd in (-1, 1):
        for i, (a, b) in enumerate(zip(E[:-1], E[1:])):
            w = (b - a) / 2; c = (a + b) / 2; out.append([sd, c + g.uniform(-.16, .16) * w * (i > 0), w * g.uniform(1.05, 1.5), g.uniform(-.2, .5), tops[i] * g.uniform(.72, 1.10), g.uniform(-1.15, 1.15) * w * (.35 if i == 0 else 1), g.uniform(-1.5, 1.5), g.uniform(-3.2, 3.2), g.uniform(.2, 1.9)])
        for i in range(v["extra"] // (1 + low)):                                                 # the ones too many: pushed out through the gum above the others
            c = g.uniform(6, 26) if i < 2 else g.uniform(26, E[-1] - 8); t = float(np.interp(c, [(p + q) / 2 for p, q in zip(E[:-1], E[1:])], tops)); f = g.uniform(.30, .62); out.append([sd, c, g.uniform(4.5, 8), t * f, t * min(1.12, f + g.uniform(.34, .55)), g.uniform(-9, 9), g.uniform(-3, 3), g.uniform(-3, 3), g.uniform(1.9, 2.6)])
    return sorted(out, key=lambda t: t[-1])
def teeth(P, v, low, c, h, wet):
    """incisors in a fan that leans back as it rises: drawn, not built"""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; yy = -y if low else y; zc = (-61.5 if low else -62.5) + (1.1 if low else v["lean"]) * yy; a = np.degrees(np.arctan2(np.abs(x) / 8.6, -(z - zc) / 10.5)); L = .72 * yy + .70 * (z + 72); E = v["teeth"]; tops = v["ltop"] if low else v["top"]
    tp = np.interp(a, [(p + q) / 2 for p, q in zip(E[:-1], E[1:])], tops); jag = 1.6 * np.abs(np.mod(a / 13 + .3, 1) - .5) * 2; lim = tp + 1.6 + jag + 1.5 * (fb(P, 2, 191, 2) - .5); s = np.where(a < E[-1] + 6, sm(L, lim, lim - .8), 0); deep = sm(L / tp, .66, .10); q = fb(P, 1.4, 193, 3)
    gc = ramp([(18, 11, 9), (48, 26, 20), (84, 48, 36), (124, 82, 62)], .52 + 1.0 * (q - .5)); gc = mix(gc, (14, 8, 7), deep * .9); c = c * (1 - s[..., None]) + gc * s[..., None]; h = h * (1 - s) + s * (.5 * q - 1.6 * deep); wet = np.where(s > 0, .9, wet)
    side = np.where(x >= 0, 1, -1)
    for n, (sd, ac, w, L0, L1, lean, s0, s1, out) in enumerate(slabs(v, low)):
        vv = (L - L0) / (L1 - L0); nar = 1 - .34 * np.clip((vv - .30) / .70, 0, 1); u = (a - ac - lean * (vv - .25)) / (w * nar); du = (1 - np.abs(u)) * w * nar * .15; lo = L - L0 - s0 * u * .7; hi = (L1 + s1 * u - np.abs(u) * 1.6 - L) * 1.0; d = np.minimum(np.minimum(du, lo), hi); same = (side == sd) & (a < 135); near = same & (d > -2.2)
        if not near.any(): continue
        sh = np.where(near & (d <= 0), np.exp(d / .70), 0); c = c * (1 - .80 * sh[..., None]); m = same & (d > 0)                      # its shadow on what it stands over
        if not m.any(): continue
        U, V_, D, Lm, Q = u[m], np.clip(vv[m], 0, 1), d[m], L[m], P[m]; T = np.stack((U * w * .15, Lm * .10, 0 * U + n * 7.3 + low * 40), -1); line = fb(T, .5, 183, 3); band = fb(np.stack((U * .5, Lm, 0 * U + n * 5.1), -1), 1.5, 187, 3); ridge = -1 + 2 * ((n * .37) % 1) * .8; bev = np.clip(D / .55, 0, 1); facet = np.where(U > ridge * .5, 1.0, .84)
        old = .17 * np.sin(n * 2.7 + 1); t = (.86 + old + .34 * (line - .5) + .34 * (band - .5)) * facet - .30 * sm(V_, .35, 1) - .20 * (1 - bev); C = ramp(TOOTH_, t); C = mix(C, (96, 78, 40), sm(line, .56, .72) * .50 * (.35 + V_)); C = mix(C, (104, 82, 44), sm(fb(Q, 3.2, 197, 3), .55, .68) * .30); C = mix(C, (58, 40, 24), sm(V_, .74, 1.0) * .65)
        rid = np.sin(Lm * 5.2 + 2 * line + n) * sm(fb(Q, 3, 195, 2), .42, .58); C = C * (1 + .06 * rid)[..., None]; C = mix(C, (36, 25, 16), sm(np.abs(line - .5), .010, .001) * sm(band, .46, .58) * .6); C = mix(C, (28, 18, 12), sm(D, .16, 0) * .85); C = mix(C, (238, 234, 212), sm(np.abs(D - .5), .28, 0) * (np.abs(lo[m]) < 1.1) * .5)
        bl = fb(Q * (1, .2, 1), 1.0, 199, 2) + .22 * V_; C = mix(C, (66, 28, 20), sm(bl, .68, .78) * .55); c[m] = C; h[m] = out * .8 + 1.5 * bev + .55 * np.where(U > ridge * .5, 1 - (U - ridge * .5) * .7, 1 + (U - ridge * .5) * .9) + .3 * (line - .5) + .06 * rid; wet[m] = .85
    return c, h, wet
def head_paint(P, N, v, part, S):
    """everything on the outside, by where it is"""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; ax = np.abs(x); e = (fb(P, 1.4, 201, 3) - .5) * 1.5; low = part == "jaw"
    if part == "neck": zs = z * 0 - 99.
    else: zs = foldz(np.where(low, np.minimum(y, 1.6), np.maximum(y, 3))) + e * .5
    onskin = z > zs; gap = psd(z, y, GAP) + e * .4 if part == "up" else np.full(x.shape, 99.); far = (ax > 3) | (z < -30)
    seam = ax + (fb(P, 2.4, 203, 2) - .5) * np.where(z < zs, .35, .9); top = (part != "jaw") * 1.0; nearseam = np.exp(-(ax / 1.5)**1.3); edge = np.exp(-np.maximum(z - zs, 0) / 1.6); rim = np.exp(-np.maximum(gap, 0) / 1.6)
    sore = np.clip(nearseam * .7 + edge * .8 + rim * .95 + .4 * np.exp(-np.maximum(gap, 0) / 5), 0, 1); dirt = np.clip(sm(y + 7 * (fb(P, 5, 205, 4) - .5), 3, -13) * .62 * sm(z, -20, -4) + .30 * sm(-N[..., 1], 0, .9) * (z > -18), 0, 1) if part != "up" else .25 * sm(y, 4, -4)
    c, h, wet = skin(P, v, sore, dirt)
    if part != "neck":
        B, hb, wb = bone(P, v)
        if part == "up":                                                                  # nostril: a hole in the bone, where he drew it, pushed back by the teeth
            nz, ny = v.get('nostril') or ((-37.5, 13.6) if v["top"][0] < 40 else (-29.5, 14.2)); q = np.hypot((z - nz + (y - ny) * .35) / 2.9, (y - ny) / 1.75) + e * .10; B = mix(B, (14, 3, 4), sm(q, 1.0, .72)); B = mix(B, (108, 26, 28), sm(np.abs(q - 1.12), .22, 0) * .75); hb = hb - 2.0 * sm(q, 1.05, .6) + .7 * sm(np.abs(q - 1.22), .3, 0)
            for fz, fy, r in ((-31.5, 7.6, .8), (-27.2, 18.0, .5), (-42.5, 8.4, .45)): q = np.hypot(z - fz, y - fy) / r; B = mix(B, (22, 5, 6), sm(q, 1.1, .7)); hb = hb - .9 * sm(q, 1.1, .6)
        B, hb, wb = teeth(P, v, low, B, hb, wb); near = np.exp(-np.maximum(zs - z, 0) / 1.8); B, hb, wb = crust(B, hb, wb, P, near * .85, 3, .5)                        # the knife's edge
        k = ~onskin; c[k], h[k], wet[k] = B[k], hb[k], wb[k]
    if part != "neck": c2, h2, w2 = crust(c, h, wet, P, np.clip(edge * .85, 0, 1), 5, .8); k = onskin; c[k], h[k], wet[k] = c2[k], h2[k], w2[k]
    if part == "up":                                                                      # the hole the eye sits in: open flesh, no lid, no skin
        k = (gap < 0) & onskin; R, hr, wr = raw(P, .12 + .22 * np.exp(-((z - EYE[0])**2 + (y - EYE[1])**2) / 40)); ringf = sm(np.sin(np.hypot(z - EYE[0], (y - EYE[1]) * 1.15) * 2.6 + 2 * fb(P, 2, 207, 2)), .3, 1); R = mix(R, (206, 160, 132), ringf * .35); R = mix(R, (212, 176, 96), sm(fb(P, 1.4, 209, 3), .58, .68) * .6); c2, h2, w2 = crust(c, h, wet, P, np.clip(rim * .8, 0, 1) * (gap > 0), 9, 1.1); m = (gap > 0) & (gap < 6) & onskin; c[m], h[m], wet[m] = c2[m], h2[m], w2[m]; c[k], h[k], wet[k] = R[k], hr[k] - 1.4 * sm(-gap[k], 0, 1.4), wr[k]
    cut = seam < .30; near = np.exp(-(ax / 1.9)**1.4); k = onskin | (part == "neck"); c2, h2, w2 = crust(c, h, wet, P, near * 1.02, 13, 1.25); c[k], h[k], wet[k] = c2[k], h2[k], w2[k]; k = ~k; c2, h2, w2 = crust(c, h, wet, P, near * .30, 17, .4); c[k], h[k], wet[k] = c2[k], h2[k], w2[k]
    c = np.where(cut[..., None], np.array((22, 4, 6.)), c); h = h - 1.6 * sm(seam, .7, .15); lip = np.exp(-((seam - .85) / .35)**2); h = h + .8 * lip
    c = c * np.where(onskin[..., None], np.array(v["hue"]), 1)
    for pts, r, wd in S: d, _ = seg(P, pts); c = c * (1 - .62 * np.exp(-(np.maximum(d - r, 0) / wd)**1.2))[..., None] ; c = mix(c, c * (1, .74, .72), np.exp(-(d / 2.2)**2) * onskin)       # cords press and shade
    return c, h, wet
def finish(c, h0, hu, hv, eu, ev, N, wet, ao, sss=1.0):
    """light baked in from the height: soft, with blood in the half shade, and hard wet glints"""
    n = N - 1.0 * ((hu - h0) / EPS)[..., None] * eu * .62 - ((hv - h0) / EPS)[..., None] * ev * .62; n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; Lg = np.array((0, .80, -.34)); Lg /= np.linalg.norm(Lg); s = np.abs(N[..., 0]) * .30; d = n @ Lg; lam = .5 + .5 * d + .30 * np.clip(np.sign(N[..., 0]) * n[..., 0], 0, 1) * s; soft = .50 + .62 * lam
    red = np.array((1.0, .87, .82)); k = np.clip((.62 - lam) * 1.6, 0, 1) * sss * .55; c = c * soft[..., None] * (1 - k[..., None] + k[..., None] * red); a = ao[..., None]; c = c * (1 - a * np.array((.52, .68, .68)))
    H = np.stack((np.sign(N[..., 0]) * .42, np.full(d.shape, .80), np.full(d.shape, -.42)), -1); H /= np.linalg.norm(H, axis=-1, keepdims=True); sp = np.clip((n * H).sum(-1), 0, 1); g = (sp**34 * .30 + sp**160 * .85) * wet * (1 - ao); return np.clip(c + g[..., None] * np.array((255, 250, 240)) * .62, 0, 255)
EPS = .16; TS = -1
# ---------- the section: what lies in the middle of the animal
def edge_(G, k, z, y):
    q = np.unique(np.r_[G["rings"], np.linspace(G["rings"][0], G["rings"][-1], 40)]); pts = np.stack((q, G[k](q)), 1)
    if G is not NECK: pts = np.r_[[(q[0], (G["T"](q[0]) + G["B"](q[0])) / 2)], pts]
    d = np.full(z.shape, 1e9)
    for (a, b), (c, e) in zip(pts[:-1], pts[1:]): t = np.clip(((z-a)*(c-a) + (y-b)*(e-b)) / ((c-a)**2 + (e-b)**2 + 1e-9), 0, 1); d = np.minimum(d, np.hypot(z-a-t*(c-a), y-b-t*(e-b)))
    return d
def section(z, y, v, part):
    """painted flat on the cut: skin, fat, bone, brain, the folds of the nose, tongue, spine, windpipe"""
    P = np.stack((0 * z + 50, y, z), -1); Pw = warpP(P, 2.2, .55, 301); zz, yy = Pw[..., 2], Pw[..., 1]; G = dict(up=UP, jaw=JAW, neck=NECK)[part]; z_ = np.clip(z, G["rings"][0], G["rings"][-1]); T = G["T"](z_)
    fib = fb(P * (1, .7, .16), .9, 303, 3); mid = fb(P, 2.5, 305); c = ramp([(74, 26, 26), (128, 62, 54), (172, 108, 90), (202, 148, 122), (222, 182, 152)], .50 + 1.0 * (fib - .5) + .5 * (mid - .5)); h = .5 * (fib - .5) + .3 * (mid - .5); wet = np.full(z.shape, .9)
    def lay(m, col, hh, w=1.0): c[m] = col[m]; h[m] = hh[m]; wet[m] = w
    def rimmed(d, col, w=.28, a=.8): return mix(col, (60, 16, 16), sm(np.abs(d), w, 0) * a)
    bo = lambda: ramp([(150, 92, 72), (194, 146, 112), (224, 190, 152), (240, 218, 186)], .62 + .9 * (fb(P, 1.1, 311, 2) - .5) + .4 * (mid - .5)); marrow = lambda: ramp([(96, 22, 24), (150, 50, 44), (190, 96, 78)], .5 + 1.3 * (fb(P, 1.2, 313, 2) - .5))
    dark = lambda: ramp([(16, 5, 7), (40, 12, 14), (64, 24, 24)], .35 + .9 * (mid - .5)); pink = lambda s=0.: ramp([(108, 40, 42), (164, 84, 78), (206, 134, 120), (230, 176, 156)], .56 + s + .7 * (fb(P, 1.3, 315, 3) - .5))
    B = JAW["B"](z_) if part == "jaw" else G["B"](z_); dt, db = edge_(G, 'T', z, y), edge_(G, 'B', z, y)
    cord = lambda q: np.interp(q, [-7, -2, 4, 14, 40], [13.6, 12.6, 10.6, 7.6, 3.8])                       # the spinal cord
    if part in ("up", "neck"):
        rimd = np.minimum(dt, db if part == "neck" else 99); sk = z > -23.4
        fat = sk & (rimd < 2.1 + .8 * (mid - .5)); lay(fat, ramp(FAT_, .7 + .8 * (vn(P, .7, 317) - .5)), .5 * vn(P, .7, 317)); lay(sk & (rimd < .95), ramp(SKIN_, .74 + .4 * (mid - .5)), h * 0 + .3)
        d = np.abs(yy - cord(z)); beh = z > -4.5
        for i in range(8):                                                             # vertebrae, a disc between each two
            z0 = 1.2 + i * 5.6; m0 = z0 + 2.4; sl = -.22; yc = cord(m0) - 3.1; q = np.maximum(np.abs(zz - m0) / 2.45, np.abs(yy - yc - (zz - m0) * sl) / 1.85); m = (q < 1) & beh; lay(m, rimmed(q - .84, np.where((q < .66)[..., None], marrow(), bo()), .14, .3), .6 * sm(q, 1, .7)); D = np.hypot((zz - m0 - 2.8) / .55, (yy - yc + .6) / 1.8); m = D < 1; lay(m, ramp([(170, 170, 160), (214, 214, 206), (236, 238, 232)], .5 + mid - .5), .5 * sm(D, 1, .3))
            yc2 = cord(m0) + 3.0; q = np.maximum(np.abs(zz - m0 - (yy - yc2) * .55) / 1.35, np.abs(yy - yc2) / 1.9); m = (q < 1) & beh; lay(m, rimmed(q - .9, np.where((q < .55)[..., None], marrow(), bo()), .14, .3), .6 * sm(q, 1, .7))
        m = (d < 1.35) & (z > -6); lay(m, dark(), h * 0 - .6); m = (d < .95) & (z > -7); lay(m, ramp([(196, 180, 150), (228, 218, 194), (244, 238, 222)], .5 + (fib - .5) * 1.2), .7 * sm(d, .95, .2), 1.3)
    if part == "up":
        mx = (z < -46) & (y > 4.4 + .8 * mid); lay(mx, np.where((fb(P, 2.6, 319, 2) > .5)[..., None], bo(), marrow()), .5 * mid); nb = (dt < 1.9 + .6 * (mid - .5)) & (z <= -23.4); lay(nb, bo(), .4 * mid)
        # frontal sinus, brain case, brain
        for sz, sy, a, b in ((-25.5, 18.8, 3.0, 1.9), (-20.6, 19.6, 1.8, 2.0)): q = np.hypot((zz - sz) / a, (yy - sy) / b); lay(q < 1.35, bo(), h * 0 + .3); lay(q < 1, mix(dark(), (150, 70, 66), sm(q, .6, 1) * .7), -1.5 * sm(q, 1, .6))
        br = np.hypot((zz + 9.4) / 7.6, (yy - 18.2) / 5.3); lay((br < 1.32) & (dt > .95), bo(), h * 0 + .5); lay(br < 1.05, dark(), h * 0 - .4); gy = np.abs(np.sin(6.4 * fb(warpP(P, 3, 2.4, 321), 2.7, 323, 2) * np.pi)); bc = ramp([(120, 62, 64), (188, 128, 120), (222, 176, 160), (238, 206, 190)], .30 + .75 * gy); bc = mix(bc, (150, 34, 40), sm(vein(P, 2.6, 325), .03, .004) * .8); lay(br < .97, bc, 1.1 * gy); wm = np.hypot((zz + 9) / 4.6, (yy - 16.8) / 1.5); lay(wm < 1, mix(ramp([(210, 186, 160), (240, 226, 204)], mid), (120, 60, 60), sm(np.abs(wm - .95), .1, 0)), .3 * mid); q = np.hypot((zz + 9.5) / 3.2, (yy - 15.6) / .65); lay(q < 1, dark(), h * 0 - .8)
        ce = np.hypot((zz + 1.0) / 2.9, (yy - 16.0) / 2.7); an = np.arctan2(yy - 14.6, zz + 1.6); tree = np.abs(np.sin(an * 7 + 1.2 * np.sin(ce * 7))); lay(ce < 1.15, dark(), h * 0 - .3); lay(ce < 1, ramp([(150, 70, 66), (206, 146, 130), (240, 222, 200)], .15 + .9 * sm(tree, .75, .1)), .6 * tree)
        st = psd(zz, yy, [(-12, 14.6), (-6, 14.4), (-2, 13.4), (-2, 11.4), (-7, 11.6), (-11, 12.8)]); lay(st < 0, ramp([(190, 160, 134), (230, 212, 186), (244, 234, 214)], .5 + fib - .5), .8 * sm(-st, 0, 1))
        lay((psd(zz, yy, [(-17, 13.2), (-3, 10.6), (0, 10), (0, 8.4), (-4, 8.8), (-17, 10.8)]) < 0), bo(), .5 * mid)
        # the nose: a long dark hall with three scrolls of thin wet bone
        nose = psd(zz, yy, [(-49, 17.2), (-38, 18.0), (-28, 16.6), (-19, 14.4), (-15.5, 10), (-17, 7.6), (-30, 7.6), (-42, 8.8), (-50, 10.5)]); lay(nose < 0, dark(), h * 0 - 1.2)
        for (a0, b0), (a1, b1), r in (((-47, 15.6), (-22, 13.6), 1.25), ((-46.5, 12.9), (-19, 11.4), 1.35), ((-45, 10.6), (-18, 9.2), 1.05)):
            t = np.clip((zz - a0) / (a1 - a0), 0, 1); yc = b0 + (b1 - b0) * t + 1.0 * np.sin(np.pi * t); q = np.hypot(np.maximum(np.maximum(a0 - zz, zz - a1), 0), yy - yc) / (r * (.55 + .55 * np.sin(np.pi * np.clip(t * .9 + .1, 0, 1)))); cu = np.abs(np.sin((zz * 1.1 + 2.0 * np.sin((yy - yc) * 1.6)) * 1.25)); lay((q < 1) & (nose < -.2), rimmed(q - 1, mix(pink(.05 * cu), (140, 36, 42), sm(cu, .3, 0) * .55), .22, .8), 1.0 * sm(q, 1, .2) + .35 * cu, 1.5)
        # palate: bone, then the ridged roof of the mouth
        pal = psd(zz, yy, [(-56, 9), (-50, 9.8), (-40, 8.0), (-24, 6.6), (-24, 5.2), (-40, 6.4), (-56, 6)]); lay(pal < 0, bo(), .5 * mid); rug = psd(zz, yy, [(-60, 6), (-50, 6.6), (-40, 6.4), (-20, 5.0), (-14, 2.6), (-14, 1.2), (-60, -2)]); r2 = np.abs(np.sin(zz * 1.15)); lay((rug < 0) & (pal > 0), pink(.10 * r2), .8 * r2, 1.4)
        air = psd(zz, yy, [(-19, 9.8), (-15.5, 10), (-9, 5.5), (-3, .8), (2, -2.4), (2, -5), (-6, -2.2), (-12, 3), (-19, 7.8)]); lay(air < 0, mix(dark(), (120, 40, 40), sm(-air, .6, 0) * .8), -1.2 * sm(-air, 0, 1))
    if part == "neck":
        ph = lambda q: np.interp(q, [-6, 2, 10, 40], [-1.5, -4.1, -5.4, -7.0]); d = np.abs(yy - ph(z)); lay(d < 2.3, pink(.05), h * 0 + .4); rg = np.mod(z / 2.1, 1); lay((d > 1.55) & (d < 2.2) & (rg < .62), ramp([(150, 160, 158), (206, 214, 208), (232, 238, 232)], .4 + mid * .6), h * 0 + .9); lay(d < 1.5, mix(dark(), (128, 50, 48), .55 * sm(np.abs(rg - .3), .3, 0) * (d > .5)), h * 0 - 1.2)
        d = np.abs(yy - ph(z) - 3.4 - .25 * np.sin(z * .5)); lay(d < 1.05, rimmed(d - 1.0, pink(-.06), .2, .8), .8 * sm(d, 1.05, .2), 1.5); lay(d < .22, dark(), h * 0 - .8)
        d = np.abs(yy - ph(z) + 3.0); lay((d < .55) & (z > 0), ramp([(96, 14, 20), (150, 32, 36), (196, 84, 74)], .5 + mid - .5), h * 0 + .6, 1.6)
    if part == "jaw":
        tg = tongue_top(z); to = (y > T - 1.6) & (z > -61) if True else 0; a = np.arctan2(yy + 6, zz + 22); s = np.abs(np.sin(a * 26 + 3 * mid)); m = (y > np.interp(z, [-60, -50, -36, -20, -6], [0, -3.4, -5.0, -5.6, -5])); lay(m, ramp([(110, 40, 42), (168, 88, 78), (204, 136, 116), (226, 176, 152)], .42 + .32 * s + .5 * (fib - .5)), .45 * s, 1.2); skin_ = (tg - y < .75) & m & (z > -61); lay(skin_, pink(.16), h * 0 + .5 + .5 * vn(P, .5, 331), 1.5)
        bn = (psd(zz, yy, [(-71, -1), (-60, -1), (-54, -4), (-46, -5.8), (-46, -8.6), (-71, -9)]) < 0); q = vn(P, .6, 333); lay(bn, np.where((vn(P, 3, 335) > .52)[..., None], marrow(), bo()), .5 * q); lay(((y - B) < .9) & (z < -20), bo(), .5 * mid)
        lay(((y - B) < 1.8) & (z > -19.4), ramp(FAT_, .7 + .8 * (vn(P, .7, 337) - .5)), .5 * mid); lay(((y - B) < .9) & (z > -19.4), ramp(SKIN_, .74 + .3 * (mid - .5)), h * 0 + .3)
    if part in ("up", "jaw"):                                                              # the root of the front tooth, back into the face as deep as it stands out
        low = part == "jaw"; yy_ = -y if low else y; top = (v["ltop"] if low else v["top"])[0]; L = .72 * yy_ + .70 * (z + 72); D = db if low else dt; q = np.maximum(np.abs(D - 1.75) / 1.85, 0); ok = (L < top) & (q < sm(L, top, top - 6) ** .5) & (yy_ > .1); st = fb(np.stack((D * 2.5, L * .2, 0 * L), -1), .8, 341, 3); lay(ok, mix(ramp(TOOTH_, .74 + .5 * (st - .5) - .2 * q), (70, 34, 20), sm(q, .82, 1) * .8), .8 * sm(q, 1, .3), .8); pu = ok & (np.abs(D - 1.85) < .42 * sm(L, 4, 12)); lay(pu, ramp([(50, 8, 12), (120, 28, 32)], mid), h * 0 - .6, 1.4)
    # weeks old: greyed, green at the thin places, blood gone brown, matter in the hollows
    grey = c.mean(-1, keepdims=True); k = (.30 + .30 * sm(fb(P, 6, 351, 3), .42, .66))[..., None]; c = c * (1 - k) + grey * np.array((1.07, 1.0, .86)) * k; ed = np.minimum(dt if part != "jaw" else tongue_top(z) - y, db if part != "up" else 99); near = np.exp(-np.maximum(ed, 0) / 1.5); c, h, wet = crust(c, h, wet, P, near * .62, 23, .8); b = fb(P * (1, .25, 1), 1.8, 353, 3); c = mix(c, (104, 22, 20), sm(b, .60, .72) * .55); q = sm(fb(P, 1.8, 355, 3) + .22 * (fb(P, 8, 357, 2) - .5), .73, .80); c = mix(c, (206, 194, 116), q * .7); return c, h + .5 * q, wet * 1.05
tongue_top = lambda z: JAW["T"](np.clip(z, -71, -5)) + np.interp(z, [-71, -62, -58, -48, -34, -20, -10], [0, 0, 1.2, 4.6, 5.2, 3.2, .6])
# ---------- building
class Q_: __slots__ = ("K", "tex", "part", "side", "n")
class Head:
    def __init__(s, k, split=False):
        s.k, s.v, s.q, s.split = k, V[k], [], split; s.cords(); s.occupy()
        for part, G in (("up", UP), ("jaw", JAW), ("neck", NECK)): s.tube(part, G)
        for sd in (1, -1): s.eye(sd); s.flap(sd); s.strings(sd); s.ear(sd)
        s.tongue(); s.staples()
        if split: s.cut()
    def cords(s):
        o = lambda z, y, l=.8, G=UP: np.array((float(sx(z, y, G)) + l, y, z)); tip = o(*TIP, 1.9); crown = np.array((3.4, 24.4, .6)); kn = np.array((float(sx(-3.6, 1.0)) + .9, .6, -3.4)); s.tip, s.kn, s.crown = tip, kn, crown
        c = [[tip, o(-9, 20.4, 1.0), o(-4.6, 22.2, .9), crown], [tip, o(-16.8, 13, 1.7), o(-18.4, 8.2, 1.2), o(-17.4, 3.4, 1.2)], [o(-17.4, 3.4, 1.2), o(-12.5, 1.9, 1.0), o(-8, 1.2, .9), kn], [kn, np.array((11.6, 8, -.6)), np.array((9.4, 16.5, .4)), crown]]
        if s.k == "C": c += [[o(-22.4, 9.4, 1.6), o(-17, 11.8, 2.4), np.array((14.8, 13.2, -9)), np.array((11.2, 15, -.2))], [o(-20.6, 5.4, 1.4), np.array((13.6, 4.4, -13)), np.array((13.0, 4.0, -8)), kn]]
        if s.k == "B": c += [[o(-23.4, 18.8, 1.4), o(-17, 21.6, 1.2), o(-10, 23.4, 1.0), crown]]
        s.cord = [[np.array(p) for p in l] for l in c]
        def sp(l): l = np.array(l); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; n = max(4, int(t[-1] / 2.6)); return Pc(t, l)(np.linspace(0, t[-1], n))
        s.path = [sp(l) for l in s.cord]
    def occupy(s):
        lo, hi, st = np.array((-20, -20, -76.)), np.array((20, 34, 44.)), 1.0; n = ((hi - lo) / st).astype(int); I = [lo[i] + st * (np.arange(n[i]) + .5) for i in range(3)]; X, Y, Z = np.meshgrid(*I, indexing="ij"); g = np.zeros(n, np.float32)
        for G in (UP, JAW, NECK):
            z = np.clip(Z, G["rings"][0], G["rings"][-1]); T, B = G["T"](z), G["B"](z); g[(np.abs(X) < sx(z, Y, G)) & (Y < T) & (Y > B) & (Z == z)] = 1
        bl = lambda k: uniform_filter(uniform_filter(g, k), k); s.lo, s.g = lo, [(bl(3), 1.8), (bl(5), 3.4), (bl(9), 6.5)]
    def ao(s, P, N): return np.clip(sum(w * map_coordinates(g, ((P + N * o - s.lo) - .5).reshape(-1, 3).T, order=1, mode="nearest").reshape(P.shape[:-1]) for (g, o), w in zip(s.g, (.5, .55, .5))) * 1.15 - .10, 0, 1)
    def quad(s, K, NK, paint, part, side, res=RES, ao=None, sss=1.0, raw_=False):
        """K a0 b0 b1 a1 in material space; paint(P, N, u, v) -> colour, height, wetness"""
        K = np.array(K, float); W = warp(K, s.k); w = max(np.linalg.norm(W[1] - W[0]), np.linalg.norm(W[2] - W[3])); l = max(np.linalg.norm(W[3] - W[0]), np.linalg.norm(W[2] - W[1]))
        if w * l < 1e-4: return
        a, b = max(1, round(w * res)), max(1, round(l * res)); u, v = np.meshgrid((np.arange(a) + .5) / a, (np.arange(b) + .5) / b, indexing="ij"); U, V_ = u[..., None], v[..., None]; f = lambda k: (k[0] * (1 - U) + k[1] * U) * (1 - V_) + (k[3] * (1 - U) + k[2] * U) * V_; P, N = f(K), f(np.array(NK, float)); N = N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9)
        eu = np.cross(N, np.array((.13, .21, .97))); eu /= np.linalg.norm(eu, axis=-1, keepdims=True) + 1e-9; ev = np.cross(N, eu); q = Q_(); q.K, q.part, q.side = W, part, side; s.q.append(q); q.tex = (P, N, eu, ev, u, v, paint, s.ao(P, N) if ao is None else np.full(u.shape, float(ao)), sss)
    def bake(s):
        """all faces of one brush together, for speed"""
        by = {}
        for q in s.q: by.setdefault(id(q.tex[6]), []).append(q)
        for qs in by.values():
            cat = lambda i: np.concatenate([q.tex[i].reshape(-1, *q.tex[i].shape[2:]) for q in qs])[None]; P, N, eu, ev, u, v, ao = (cat(i) for i in (0, 1, 2, 3, 4, 5, 7)); f = qs[0].tex[6]; c, h, w = f(P, N, u, v); hu = f(P + eu * EPS, N, u, v)[1]; hv = f(P + ev * EPS, N, u, v)[1]; nan = np.isnan(c[..., 0]); c = finish(np.nan_to_num(c), h, hu, hv, eu, ev, N, w, ao, qs[0].tex[8]); c[nan] = -1; i = 0
            for q in qs: sh = q.tex[4].shape; m = sh[0] * sh[1]; q.tex = c[0, i:i+m].reshape(*sh, 3).astype(np.float32); i += m
        return s
    def tube(s, part, G):
        n = G["n"]; th = np.arange(n + 1) / n * 2 * np.pi; z = G["rings"]; R = np.array([ring(G, q, th) for q in z]); N = np.cross(np.gradient(R, axis=1), np.gradient(R, axis=0)); N[:, 0] = N[:, -1] = N[:, 0] + N[:, -1]; N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; C = R.mean(1, keepdims=True); N *= np.sign((N * (R - C)).sum(-1, keepdims=True) + 1e-9); N[0] = (0, 0, -1) if part != "neck" else N[0]
        S = [(p * (sg, 1, 1), .35, .8) for p in s.path for sg in (1, -1)]; f = lambda P, N, u, v: head_paint(P, N, s.v, part, S if part != "jaw" else S[4:8])
        if part != 'neck':
            for j in range(n // 2): a, b = R[0, j], R[0, j+1]; a2, b2 = R[0, n - j], R[0, n - j - 1]; o = np.array((0, 1, 1.)); [s.quad((a_ * o, b_ * o, b_, a_), [(0, 0, -1)] * 4, f, part, sd) for a_, b_, sd in ((a, b, 1), (a2, b2, -1))]
        for i in range(len(z) - 1):
            for j in range(n): s.quad((R[i, j], R[i, j+1], R[i+1, j+1], R[i+1, j]), (N[i, j], N[i, j+1], N[i+1, j+1], N[i+1, j]), f, part, 1 if th[j] < np.pi - .01 else -1)
    def eye(s, sd):
        r, bulge = s.v["eye"]; r = r * (1.0 if sd == 1 or s.k != "B" else .72); cx = float(sx(*EYE)) - r + 1.1 + bulge; C = np.array((sd * cx, EYE[1], EYE[0])); ax = np.array((sd * .93, .06, -.36)); ax /= np.linalg.norm(ax); e1 = np.cross((0, 1, 0), ax); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); n, m = 10, 6
        pt = lambda i, j: (lambda a, b: ax * math.cos(a) + (e1 * math.cos(b) + e2 * math.sin(b)) * math.sin(a))(i / m * np.pi * .60, j / n * 2 * np.pi)
        def f(P, N, u, v):
            l = N; ca = l @ ax; X, Y = l @ e1, l @ e2; a = np.arccos(np.clip(ca, -1, 1)); an = np.arctan2(Y, X); Q = l * 5; cl = fb(Q, 3.2, 401 + sd, 4); c = ramp([(168, 150, 142), (210, 200, 190), (234, 230, 220), (246, 244, 236)], .72 + .8 * (cl - .5)); iris = sm(a, .66, .50); c = mix(c, (176, 194, 204), iris * .40); c = mix(c, (206, 218, 222), iris * sm(fb(np.stack((an * 3, a * 1.2, 0 * a), -1), .6, 403, 3), .45, .7) * .6); c = mix(c, (150, 164, 172), sm(np.abs(a - .60), .14, 0) * .34); c = mix(c, (134, 152, 166), sm(a, .30, .10) * .42); c = mix(c, (238, 240, 234), sm(fb(Q, 2.0, 405, 3), .54, .7) * iris * .55)       # the lens gone to milk, a ghost of a pupil behind it
            vv = np.abs(fb(warpP(Q, 1.6, 1.1, 407), 1.5, 409, 2) - .5); out = sm(a, .70, 1.25); c = mix(c, (176, 30, 34), sm(vv, .040, .006) * (.25 + .85 * out) * (a > .5)); c = mix(c, (196, 104, 96), out * .62); c = mix(c, (92, 14, 18), sm(a, 1.15, 1.55) * .9); pus = sm(fb(Q * (1, .6, 1), 1.4, 411, 3) + .25 * sm(-Y, .2, .9), .72, .8) * sm(a, .7, 1.0); c = mix(c, (212, 200, 120), pus * .85); return c, .10 * cl + .35 * iris + .4 * pus, np.full(a.shape, 2.3)
        for i in range(m):
            for j in range(n):
                K = [C + r * np.array(pt(i, j)) * (1, 1, 1), C + r * np.array(pt(i, j+1)), C + r * np.array(pt(i+1, j+1)), C + r * np.array(pt(i+1, j))]
                s.quad(K, [pt(i, j), pt(i, j+1), pt(i+1, j+1), pt(i+1, j)], f, "up", sd, 9, ao=0.04)
    def flap(s, sd):
        """the peeled skin, drawn back to a point and tied; and the thick roll where it folds over"""
        M = np.array((sd, 1, 1.)); o = lambda z, y, l, G=UP: np.array((float(sx(z, y, G)) + l, y, z))
        def one(E, tip, G, part, seed, n=5, m=5):
            E = np.array(E); t = np.linspace(0, len(E) - 1, n + 1); E = np.stack([np.interp(t, range(len(E)), E[:, i]) for i in (0, 1)], 1); g = np.zeros((n + 1, m + 1, 3))
            for i in range(n + 1):
                for j in range(m + 1):
                    w = j / m; k = w ** .9; z, y = E[i, 0] * (1 - k) + tip[2] * k, E[i, 1] * (1 - k) + tip[1] * k; sag = math.sin(math.pi * w); bow = (i / n - .5) * 2; y -= bow * 1.7 * sag * .55; l = .5 + .5 * sag + .35 * math.sin(i * 2.6 + seed) * sag * 1.1; x = max(float(sx(z, min(max(y, float(G["B"](z)) + .3), float(G["T"](z)) - .2), G)) + l, 0); g[i, j] = (x * (1 - k * k) + tip[0] * k * k, y, z)
            g[..., 0] = np.maximum(g[..., 0], 1.2); N = np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; N *= np.sign(N[..., :1] + 1e-9); grid = g * M; N = N * M
            def f(P, N_, u, v):
                a = np.arctan2(P[..., 1] - tip[1], tip[2] - P[..., 2] + 1.5); c, h, wet = flayed(P, a * 1.6); dt = np.hypot(P[..., 1] - tip[1], P[..., 2] - tip[2]); c = mix(c, (150, 26, 28), sm(dt, 3.2, .4) * .7); c = mix(c, (28, 5, 6), sm(dt, .9, .5) * .9); return crust(c, h, wet, P, .10 * sm(dt, 9, 5) + .55 * sm(dt, 3, 0), 31 + seed, .5)
            for i in range(n):
                for j in range(m):
                    K = [grid[i, j], grid[i+1, j], grid[i+1, j+1], grid[i, j+1]]; s.quad(K, [N[i, j], N[i+1, j], N[i+1, j+1], N[i, j+1]], f, part, sd, ao=.05 + .12 * (j == 0))
            path = g[:, 0] * 1.0; path[:, 0] += -.1; s.rope(path * M, [.8] * (n + 1), "roll", part, sd); 
            for e in (0, n): s.rope(np.array([g[e, j] for j in range(m + 1)]) * M, [.62, .5, .42, .36, .32, .3], "hem", part, sd, 4)
        one([(a, min(b, float(UP["T"](a)) - .35)) for a, b in FOLD], s.tip, UP, "up", 1); one(JFOLD, np.array((float(sx(-7.6, .8, UP)) + 1.7, .8, -7.2)), JAW, "up" if False else "jaw", 2, 4, 4)
    def rope(s, pts, r, kind, part, sd, sides=5):
        pts = np.array(pts, float); n = len(pts); r = np.full(n, r, float) if np.isscalar(r) else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; A = np.cross(T, (.31, .2, .93)); A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-9; B = np.cross(T, A); th = np.arange(sides + 1) / sides * 2 * np.pi; D = A[:, None] * np.cos(th)[None, :, None] + B[:, None] * np.sin(th)[None, :, None]; R = pts[:, None] + D * r[:, None, None]
        def f(P, N, u, v):
            d, at = seg(P, pts)
            if kind in ("roll", "hem"): c, h, w = skin(P, s.v, np.full(d.shape, .55), 0 * d); c = c * np.array(s.v["hue"]); return crust(c, h, w, P, np.full(d.shape, .10 if kind == "roll" else .30), 41, .8)
            if kind == "steel": k = fb(P, .8, 421, 3); c = ramp([(34, 26, 24), (84, 74, 70), (140, 134, 130), (196, 194, 190)], .62 + .5 * (k - .5)); ru = sm(fb(P, 1.1, 423, 3), .46, .58); c = mix(c, (112, 52, 24), ru * .8); return c, .3 * k + .3 * ru, np.full(k.shape, 1.2)
            if kind == "flesh": c, h, w = raw(P, .05); return mix(c, (196, 160, 136), sm(fb(P * (1, .3, 1), .8, 445, 2), .54, .66) * .5), h, w
            if kind == "slime": c = ramp([(120, 30, 34), (190, 96, 84), (232, 196, 160)], fb(P * (1, .5, 1), 1.2, 425, 3)); return c, 0 * d, np.full(d.shape, 2.0)
            if kind == "ear": return skin(P, s.v, np.full(d.shape, .75), 0 * d)
            tw = np.mod(at / .85 + np.arctan2(*(np.moveaxis(N, -1, 0)[:2])) / (2 * np.pi), 1); c = ramp([(44, 28, 22), (98, 72, 52), (146, 118, 90), (176, 152, 122)], .30 + .75 * np.sin(np.pi * tw) + .5 * (fb(P, .7, 427, 2) - .5)); c = mix(c, (92, 16, 16), sm(fb(P, 2.4, 429, 3), .47, .60) * .75); return c, .8 * np.sin(np.pi * tw), np.full(d.shape, .7)
        for i in range(n - 1):
            for j in range(sides): s.quad((R[i, j], R[i, j+1], R[i+1, j+1], R[i+1, j]), (D[i, j], D[i, j+1], D[i+1, j+1], D[i+1, j]), f, part, sd, 8, ao=.06)
    def strings(s, sd):
        M = np.array((sd, 1, 1.))
        for i, p in enumerate(s.path): s.rope(p * M, .36, "cord", "up", sd)
        t = np.linspace(0, 2 * np.pi, 9)
        for c, r1, a in ((s.tip + (.2, .3, .7), 1.35, .5), (s.kn + (.2, -.9, 1.0), 1.7, -.5), (s.crown + (.2, .7, .3), 1.1, 1.1)):                       # the loops he drew at each knot
            loop = np.stack((.25 * np.sin(t), r1 * np.sin(t) * .62, r1 * np.cos(t)), -1); ca, sa = math.cos(a), math.sin(a); loop = np.stack((loop[:, 0], loop[:, 1] * ca - loop[:, 2] * sa, loop[:, 1] * sa + loop[:, 2] * ca), -1); s.rope((c + loop) * M, .32, "cord", "up", sd, 4)
            s.rope((c + np.array(((0, .1, -.3), (.15, -.9, .2), (.05, -2.2, .5)))) * M, [.3, .28, .18], "cord", "up", sd, 4); s.rope((c + np.array(((-.1, -.55, 0), (.1, 0, 0), (.1, .55, 0)))) * M, [.3, .72, .3], "cord", "up", sd, 5)
    def ear(s, sd):
        """a horse's ear laid back, cropped or torn: a hollow leaf of two rows of faces"""
        kind = s.v["ears"]; M = np.array((sd, 1, 1.)); root = np.array((6.0, 22.2, -3.2)); ln, back, out = {1: (10.5, .85, .30), 2: (9.6, 1.05, .28), 3: (6.5, .9, 1.1)}[kind]
        if kind == 1 and sd < 0: ln = 6.0
        ax = np.array((out, 1, back)); ax /= np.linalg.norm(ax); sdv = np.cross(ax, (0, 0, 1.)); sdv = np.array((.75, -.2, -.62)); sdv -= ax * (sdv @ ax); sdv /= np.linalg.norm(sdv); nn = np.cross(ax, sdv); nn *= np.sign(-nn[2]); W = np.array([1.7, 2.7, 2.9, 2.3, 1.3 if ln > 8 else 2.0]); g = np.zeros((5, 5, 3))
        for i in range(5):
            for j in range(5): q = (j - 2) / 2; g[i, j] = root + ax * ln * (i / 4 + (.10 * math.sin(j * 4.1 + sd) if i == 4 else 0)) + sdv * W[i] * q * .9 + nn * (abs(q) ** 1.6 * 1.7 - .9)
        def f(P, N, u, v): c, h, w = skin(P, s.v, np.full(u.shape, .40), 0 * u); d = np.linalg.norm(P - root * M, axis=-1); return crust(c * np.array(s.v["hue"]), h, w, P, .75 * sm(d, ln - 2.4, ln), 47, .3)
        for i in range(4):
            for j in range(4): s.quad([g[i, j] * M, g[i, j+1] * M, g[i+1, j+1] * M, g[i+1, j] * M], [nn * M] * 4, f, "up", sd, 7, ao=.05 + .25 * (1 - i / 4))
    def tongue(s):
        z = np.array([-61, -58, -52, -45, -37, -29, -21, -13]); w = np.array([.6, 2.6, 3.7, 4.1, 4.4, 4.8, 5.2, 5]); th = np.arange(9) / 8 * 2 * np.pi; T = tongue_top(z); B = JAW["T"](z) - 1.2; R = np.stack([np.stack((w[i] * np.sin(th), (T[i] + B[i]) / 2 + (T[i] - B[i]) / 2 * np.cos(th), 0 * th + z[i]), -1) for i in range(8)]); N = np.stack([np.stack((np.sin(th), np.cos(th), 0 * th), -1)] * 8)
        def f(P, N, u, v): c = ramp([(58, 34, 34), (108, 76, 72), (150, 120, 110), (182, 156, 142)], .52 + .8 * (fb(P, 2, 431) - .5) + .25 * N[..., 1]); c = mix(c, (110, 82, 112), sm(vein(P, 3, 433), .03, .004) * .6); return c, .5 * vn(P, .5, 435), np.full(u.shape, 1.5)
        for i in range(7):
            for j in range(8): s.quad((R[i, j], R[i, j+1], R[i+1, j+1], R[i+1, j]), (N[i, j], N[i, j+1], N[i+1, j+1], N[i+1, j]), f, "jaw", 1 if j < 4 else -1, 5)
    def staples(s):
        r = np.random.default_rng(7); zs = list(np.linspace(-20.5, -2, s.v["staples"])) + list(np.arange(3, 38, 30 / s.v["staples"] * 1.1)) + ([-46, -38, -30] if s.k != "C" else [-23.6])
        for z in zs:
            G = UP if z < -1 else NECK; w = 1.9 + .5 * r.random(); y = float(G["T"](z)); yy = lambda x: float(ring(G, z, np.array([np.arcsin(min(.99, (x / float(G["W"](z)))**(1 / G["p"])))]))[0, 1]); a = (r.random() - .5) * 1.3; L = lambda x, up: np.array((x, yy(abs(x)) + up, z + a * x / w))
            if s.split and not (getattr(s, 'mode', '') == 'four' and z > -1):
                for sd in (1, -1): s.rope([L(sd * w, -.6), L(sd * w, .75), L(sd * w * .45, 1.3 + r.random()), L(sd * .1, 2.2 + 1.4 * r.random())], .30, "steel", "up" if z < -1 else "neck", sd, 4)
            else: s.rope([L(-w, -.6), L(-w, .7), L(0, .95), L(w, .7), L(w, -.6)], .32, "steel", "up" if z < -1 else "neck", 0, 4)
    def cut(s):
        for part, G in (("up", UP), ("jaw", JAW), ("neck", NECK)):
            z0, z1 = G["rings"][0], G["rings"][-1]; zz = np.linspace(z0, z1, max(2, int((z1 - z0) / 4)))
            for sd in (1, -1):
                def f(P, N, u, v, part=part, G=G):
                    z, y = P[..., 2], P[..., 1]; c, h, w = section(z, y, s.v, part); T = tongue_top(z) if part == "jaw" else G["T"](z); out = (y > T) | (y < G["B"](z)) | ((part == "neck") & (z < .5) & (y > -99)); c = c.copy(); c[out] = np.nan; return c, h, w
                for a, b in zip(zz[:-1], zz[1:]):
                    K = [(sd * .04, -13, a), (sd * .04, 27, a), (sd * .04, 27, b), (sd * .04, -13, b)]; s.quad(K, [(-sd, 0, 0)] * 4, f, part, sd, 8, ao=.0, sss=.6)
# ---------- the picture
@njit(cache=True, fastmath=True)
def _tri(img, zb, X, Y, Zi, U, Vv, tex, sh):
    H, W = zb.shape; x0, x1, y0, y1 = max(0, int(min(X))), min(W - 1, int(max(X)) + 1), max(0, int(min(Y))), min(H - 1, int(max(Y)) + 1); det = (Y[1]-Y[2])*(X[0]-X[2]) + (X[2]-X[1])*(Y[0]-Y[2])
    if abs(det) < 1e-9: return
    na, nb = tex.shape[0], tex.shape[1]
    for j in range(y0, y1 + 1):
        for i in range(x0, x1 + 1):
            px, py = i + .5, j + .5; a = ((Y[1]-Y[2])*(px-X[2]) + (X[2]-X[1])*(py-Y[2])) / det; b = ((Y[2]-Y[0])*(px-X[2]) + (X[0]-X[2])*(py-Y[2])) / det; c = 1 - a - b
            if a < -1e-4 or b < -1e-4 or c < -1e-4: continue
            iz = a*Zi[0] + b*Zi[1] + c*Zi[2]
            if iz <= zb[j, i]: continue
            u = (a*U[0]*Zi[0] + b*U[1]*Zi[1] + c*U[2]*Zi[2]) / iz; v = (a*Vv[0]*Zi[0] + b*Vv[1]*Zi[1] + c*Vv[2]*Zi[2]) / iz; p, q = min(na-1, max(0, int(u*na))), min(nb-1, max(0, int(v*nb))); t0 = tex[p, q, 0]
            if t0 < -.5: continue
            zb[j, i] = iz; img[j, i, 0] = t0*sh; img[j, i, 1] = tex[p, q, 1]*sh; img[j, i, 2] = tex[p, q, 2]*sh
def rot(y=0, x=0): a, b = math.radians(y), math.radians(x); return np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]) @ np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
def shot(hd, W, H, yaw, pitch, sc, at, apart=0, turn=0, jaw=0, only=0, dist=330, ss=2, pv=6, mv=None):
    """ordinary game light: every face one tone by where it looks, what is wet or deep is paint. apart, turn: how the halves part"""
    w, h = W * ss, H * ss; gy, gx = np.mgrid[0:h, 0:w]; r = np.hypot((gx / w - .5) * 1.1, gy / h - .46); im = np.empty((h, w, 3), np.float32); im[:] = np.array((62, 72, 70)) - np.clip(r * 1.25, 0, 1)[..., None] * np.array((44, 50, 48)); zb = np.zeros((h, w)); cam = rot(yaw, pitch); at = np.array(at, float); f = sc * ss * dist; piv = warp(np.array((0, 1.0, -8)), hd.k)
    for q in hd.q:
        if only and q.side != only: continue
        K = q.K
        if jaw and q.part == "jaw": K = (K - piv) @ rot(0, -jaw).T + piv
        if apart and q.side: K = (K - (0, 0, pv)) @ rot(q.side * turn * TS, 0).T + (0, 0, pv) + (q.side * apart, 0, 0)
        if mv: K = mv(q, K)
        C = (K - at) @ cam.T; Z = dist - C[:, 2]; X, Y = w / 2 + C[:, 0] / Z * f, h / 2 - C[:, 1] / Z * f; n = np.cross(K[2] - K[0], K[3] - K[1]); n = n / (np.linalg.norm(n) + 1e-9); nc = cam @ n; mid = C.mean(0) - (0, 0, dist); n = n if nc @ mid < 0 else -n; sh = .90 + .13 * n[1] + .05 * abs(n[0]) 
        for t in ((0, 1, 2), (0, 2, 3)): i = np.array(t); _tri(im, zb, X[i], Y[i], 1 / Z[i], np.array((0, 1, 1, 0.))[i], np.array((0, 0, 1, 1.))[i], q.tex, sh)
    return Image.fromarray(np.clip(im.reshape(H, ss, W, ss, 3).mean((1, 3)), 0, 255).astype(np.uint8))
INNER = 1
FT = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
def sheet(k):
    a, b = Head(k).bake(), Head(k, True).bake(); v = V[k]; L = {"A": 0, "B": 8, "C": -5}[k]; S = {"A": 10.6, "B": 11.4, "C": 9.8}[k]; up = {"A": 7.5, "B": 10, "C": 6.5}[k]
    side = shot(a, 1200, 600, 90, 5, S, (0, up, -21 + L)); fr = shot(a, 478, 700, 180, 2, 13.2, (0, up + 1, -30)); sp = shot(b, 718, 700, 180, 2, 8.2 if k != 'C' else 7.6, (0, up, -30), 3.0, 21, 11); inn = shot(b, 1200, 640, 90, 2, S, (0, up - 2, -21 + L), 0, 0, 10, only=INNER)
    out = Image.new("RGB", (1200, 100 + 600 + 4 + 700 + 4 + 640), (14, 17, 17)); d = ImageDraw.Draw(out); d.text((24, 14), v["name"], font=FT(44), fill=(236, 226, 214)); d.text((26, 66), v["sub"], font=FT(22), fill=(170, 164, 154))
    for im, p, t in ((side, (0, 100), "side"), (fr, (0, 704), "front, stapled shut"), (sp, (482, 704), "front, split"), (inn, (0, 1408), "inside of one half")): out.paste(im, p); d.text((p[0] + 20, p[1] + 14), t, font=FT(22), fill=(206, 200, 188))
    (HERE / "pictures").mkdir(exist_ok=True); out.save(HERE / "pictures" / f"head_{k}.jpg", quality=92); print(k, len(a.q), "faces,", sum(q.tex.shape[0] * q.tex.shape[1] for q in b.q), "texels with the cut"); return a, b
if __name__ == "__main__":
    for k in sys.argv[1:] or "ABC": sheet(k)
