"""What the cut shows: a halved head and neck, organ by organ, after the middle section of a horse. Each organ is a smooth outline laid on a canvas with its own matter, rim, relief and shadow.
canvas(kind, tooth) -> colour, height, wetness, alpha over (z, y); sample(...) reads it for the model"""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, map_coordinates, gaussian_filter
from scipy.interpolate import CubicSpline
import head as H
from head import fb, vn, vein, warpP, sm, mix, ramp
K = 14; Z0, Z1, Y0, Y1 = -78., 42., -20., 30.
def smooth(p, closed=True, n=18):
    p = np.array(p, float); q = np.r_[p, p[:1]] if closed else p; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1)) ** 1]; return CubicSpline(t, q, bc_type="periodic" if closed else "natural")(np.linspace(0, t[-1], n * len(p)))
class Canvas:
    def __init__(s):
        s.w, s.h = int((Z1 - Z0) * K), int((Y1 - Y0) * K); Y, Z = np.mgrid[0:s.h, 0:s.w]; s.z, s.y = Z0 + (Z + .5) / K, Y0 + (Y + .5) / K; s.P = np.stack((0 * s.z + 50, s.y, s.z), -1); s.c = np.zeros((s.h, s.w, 3)); s.t = np.zeros((s.h, s.w)); s.wet = s.t + 1.; s.a = s.t > 1
    def mask(s, p): im = Image.new("L", (s.w, s.h)); ImageDraw.Draw(im).polygon([((z - Z0) * K, (y - Y0) * K) for z, y in p], fill=1); return np.asarray(im) > 0
    def lay(s, p, matter, puff=.5, rim=None, rw=.22, wet=1.1, closed=True, soft=True, shade=.5, width=None, only=None, base=0.):
        """p: outline (or with width: a line of that thickness). matter(P, d, box) -> colour, relief"""
        if width is not None:
            l = smooth(p, False) if soft else np.array(p, float); T = np.gradient(l, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.stack((-T[:, 1], T[:, 0]), 1); w = np.interp(np.linspace(0, 1, len(l)), np.linspace(0, 1, np.size(width)), np.atleast_1d(width))[:, None] / 2; q = np.r_[l + N * w, (l - N * w)[::-1]]
        else: q = smooth(p) if soft else np.array(p, float)
        m = s.mask(q)
        if only is not None: m &= only
        if not m.any(): return m
        ys, xs = np.where(m); g = 12; b = np.s_[max(0, ys.min() - g):ys.max() + g, max(0, xs.min() - g):xs.max() + g]; M = m[b]; d = edt(M) / K; o = edt(~M) / K; s.c[b] *= (1 - shade * np.exp(-o / .20) * ~M)[..., None]
        c, h = matter(s.P[b], d); c = np.array(c, float)
        if rim is not None: c = mix(c, rim, sm(d, rw, rw * .35) * .85)
        s.c[b][M] = c[M]; s.t[b][M] = (base + puff * (1 - np.exp(-d / .45)) + h)[M]; s.wet[b][M] = wet; s.a[b] |= M; return m
# ---- matters
def fibres(ang, tone=.5, bundle=1.5, fan=None, pale=.5, ends='lr', sinew=.20):
    def f(P, d):
        z, y = P[..., 2], P[..., 1]
        if fan: a = np.arctan2(y - fan[1], z - fan[0]); r = np.hypot(z - fan[0], y - fan[1]); A, B = a * 14, r * .30
        else: c, s_ = np.cos(ang), np.sin(ang); wob = 1.1 * (fb(P, 7, 501, 2) - .5) * 2; A, B = (-z * s_ + y * c) + wob, (z * c + y * s_)
        Q = np.stack((0 * A, A, B * .13), -1); fi = fb(Q, .34, 503, 3); bu = vn(Q, bundle, 505); ed = np.abs(np.mod(A / bundle + .35 * fb(P, 3, 507, 2), 1) - .5) * 2; c = ramp([(58, 22, 20), (104, 44, 38), (146, 78, 64), (180, 114, 94), (212, 160, 134)], tone + .75 * (fi - .5) + .35 * (bu - .5)); c = mix(c, (30, 10, 10), sm(ed, .80, .90) * sm(ed, .99, .92) * .7); c = mix(c, (222, 206, 182), sm(ed, .93, .985) * pale); bel = np.sqrt(np.clip(1 - ed, 0, 1)); c = c * (.86 + .22 * bel)[..., None]
        web = sm(fb(np.stack((0 * A, A * .8, B * .35), -1), 1.1, 509, 3), .56, .66); c = mix(c, (200, 172, 150), web * .34)                                     # torn sheath left lying on it
        i = d > 0; b0, b1 = np.percentile(B[i], (1, 99)) if i.any() else (0, 1); b = (B - b0) / (b1 - b0 + 1e-6); e = np.minimum(b if 'l' in ends else 9 + b * 0, 1 - b if 'r' in ends else 9 + b * 0); st = fb(np.stack((0 * A, A * 2.2, B * .10), -1), .5, 510, 2); te = sm(e + .30 * (st - .5), sinew, sinew * .25); tc = ramp([(128, 104, 84), (186, 170, 146), (220, 212, 192), (240, 236, 222)], .55 + 1.3 * (st - .5)); c = c * (1 - te[..., None]) + tc * te[..., None]                       # fibre by fibre it turns to tendon
        return c, .5 * (fi - .5) - .55 * sm(ed, .82, 1) + .45 * bel + te * (.35 + .5 * (st - .5))
    return f
def spongy(P, d, table=.38):
    """bone cut through: a hard pale rind, inside a net of beams with marrow in the holes"""
    e = np.minimum(vein(P, .95, 511), vein(P, .75, 513)); beam = sm(e, .085, .03); m = ramp([(52, 12, 14), (104, 28, 26), (146, 60, 48)], .4 + .9 * (fb(P, 1.6, 515, 2) - .5)); b = ramp([(168, 132, 98), (206, 180, 142), (230, 212, 180)], .5 + 1.1 * (fb(P, 1.1, 517, 2) - .5)); k = np.maximum(beam, sm(d, table + .15, table - .05))[..., None]; return m * (1 - k) + b * k, .55 * k[..., 0] - .35
def rind(P, d): c = ramp([(170, 138, 104), (210, 186, 150), (232, 216, 186)], .55 + .9 * (fb(P * (1, 1, .4), 1, 519, 3) - .5)); return c, .25 * fb(P, .8, 521)
def fatty(P, d): l = vein(P, .9, 523); v = vn(P, .8, 525); return mix(ramp([(168, 126, 84), (206, 172, 122), (228, 204, 160)], .3 + .7 * v), (138, 88, 62), sm(l, .05, .01) * .7), .6 * v - .5 * sm(l, .06, .01)
def hide(P, d): return ramp([(150, 132, 122), (204, 192, 180), (232, 226, 214)], .55 + .8 * (fb(P, .8, 527) - .5)), .2 * vn(P, .4, 529)
def cave(P, d): c = ramp([(12, 5, 6), (34, 13, 14), (72, 32, 30), (112, 62, 54)], .66 * np.exp(-d / .55) + .55 * (fb(P, 1.8, 531, 3) - .5) + .14); return mix(c, (120, 30, 32), sm(vein(P, 1.8, 533), .03, .005) * .4), -1.1 * (1 - np.exp(-d / .4))
def lining(tone=.55, step=0, ang=0., puffy=.5):
    """wet skin of nose, throat and mouth; step: folds across"""
    def f(P, d):
        n = fb(P, 1.5, 535, 3); f_ = 0 * d
        if step: x = P[..., 2] * np.cos(ang) + P[..., 1] * np.sin(ang) + .5 * (fb(P, 3, 537, 2) - .5); f_ = np.abs(np.sin(x * np.pi / step))
        c = ramp([(92, 48, 46), (142, 88, 82), (182, 132, 120), (212, 176, 160)], tone + .8 * (n - .5) + .30 * (f_ - .5) * (step > 0)); c = mix(c, (128, 32, 36), sm(vein(P, 1.6, 539), .028, .005) * .55); c = mix(c, (98, 82, 112), sm(vein(P, 3, 541), .022, .004) * .5); return c, puffy * f_ + .3 * (n - .5)
    return f
def scroll(P, d):
    """a turbinate: thin bone rolled up like a carpet, skin on both sides, holes of the vein net between"""
    x = np.mod(d / .62 + .12 * (fb(P, 2, 543, 2) - .5), 1); c, h = lining(.62)(P, d); gap = sm(np.abs(x - .5), .20, .08); bone_ = sm(np.minimum(x, 1 - x), .10, .03); c = mix(c, (30, 9, 11), gap * .88); c = mix(c, (228, 208, 176), bone_ * .75 * (d > .25)); pl = sm(vn(P, .42, 545), .74, .86) * (1 - gap) * (d < .55); c = mix(c, (74, 18, 30), pl * .7); return c, h - .9 * gap + .3 * bone_
def cortex(P, d):
    """folds of the brain: grey bark over white, dark clefts with vessels in them"""
    g = np.abs(fb(warpP(P, 1.8, 1.7, 547), 1.15, 549, 2, .3) - .5); cleft = sm(g, .040, .010); bark = sm(g, .15, .115); c = ramp([(150, 112, 100), (186, 150, 134), (208, 178, 160)], .55 + .6 * (fb(P, .8, 551) - .5)); c = mix(c, (232, 218, 196), sm(g, .13, .17) * .85); c = mix(c, (64, 16, 20), cleft * .9); v = sm(vein(P, 2.2, 553), .022, .004); return mix(c, (134, 24, 30), v * .75), .75 * bark * (1 - cleft) - .5 * cleft + .1
def white(P, d): c = ramp([(188, 168, 142), (222, 208, 184), (242, 234, 216)], .6 + .9 * (fb(P * (1, 1, .3), .8, 555, 3) - .5)); return mix(c, (150, 62, 58), sm(vein(P, 1.5, 557), .02, .004) * .45), .2 * fb(P, .6, 559)
def tree(cz, cy):
    def f(P, d):
        a = np.arctan2(P[..., 1] - cy, P[..., 2] - cz); r = np.hypot(P[..., 1] - cy, P[..., 2] - cz); br = np.abs(np.mod(a / (2 * np.pi) * 11 + .15 * np.sin(r * 5), 1) - .5) * 2; leaf = np.abs(np.sin(r * 6.5 + 3 * br)); w = sm(br, .80, .95) * sm(r, 2.3, 1.9) + sm(r, .75, .55); c = ramp([(112, 56, 52), (164, 108, 96), (196, 150, 132)], .35 + .6 * leaf); c = mix(c, (240, 230, 208), w * .92); return mix(c, (56, 14, 18), sm(br, .10, .02) * .7), .45 * leaf + .3 * w
    return f
def gristle(P, d): return ramp([(118, 118, 112), (160, 162, 152), (194, 194, 180)], .30 + .7 * (1 - np.exp(-d / .3)) + .5 * (fb(P, .8, 561) - .5) - .3), 0 * d
def cord(P, d): c, h = white(P, d); return mix(c, (168, 132, 116), sm(np.abs(d - .72), .22, .05) * .6), h
def rope(ang): return lambda P, d: (lambda c: (ramp([(150, 122, 78), (196, 172, 118), (226, 210, 164)], .55 + 1.1 * (fb(np.stack((0 * d, -P[..., 2] * np.sin(ang) + P[..., 1] * np.cos(ang), (P[..., 2] * np.cos(ang) + P[..., 1] * np.sin(ang)) * .1), -1), .3, 563, 3) - .5)), .3 * c))(fb(P, .7, 565))
def dentine(P, d): c = ramp([(150, 112, 70), (196, 162, 112), (224, 200, 156), (240, 230, 200)], .92 - .5 * sm(d, .15, 1.1) + .5 * (fb(P, .6, 567, 3) - .5)); return c, .1 * fb(P, .5, 569)
def pulp(P, d): return ramp([(44, 8, 10), (110, 26, 28), (160, 66, 58)], .3 + .8 * fb(P, .6, 571)), 0 * d
def sheath(P, d): return ramp([(150, 120, 104), (196, 170, 150), (222, 204, 184)], .5 + .8 * (fb(P, .7, 573) - .5)), 0 * d
CORD = lambda z: np.interp(z, [-3, 1, 5, 12, 22, 32, 42], [13.4, 12.4, 11.2, 8.9, 6.4, 4.8, 4.2])
VERT = []                                          # (number, kind, outline) of every bone of the neck, for the spikes
def hollow(P, d): c, h = spongy(P, d, .30); k = sm(d, .25, .75)[..., None]; q, g = cave(P, d); return c * (1 - k) + mix(q, (70, 22, 20), .25 + .5 * fb(P, .8, 591)) * k, h * (1 - k[..., 0]) - 2.0 * k[..., 0]
def upper(tooth, odd=0):
    """skull and neck in one piece"""
    VERT.clear(); M_ = lambda i: spongy if i % 2 == odd else hollow
    C = Canvas(); q = np.linspace(-64, 1, 60); n = np.linspace(1, 42, 40); T = lambda z: np.where(z < 1, H.UP["T"](np.clip(z, -64, 1)), H.NECK["T"](np.clip(z, -6, 40)) + .8 * sm(z, 5, 1)); B = lambda z: np.where(z < 1, H.UP["B"](np.clip(z, -64, 1)), H.NECK["B"](np.clip(z, -6, 40)) + 3.5 * sm(z, 6, 1)); al = np.r_[q, n]; out = np.r_[np.stack((al, T(al)), 1), np.stack((al, B(al)), 1)[::-1]]
    L = C.lay; body = L(out, fibres(-.22, .48), .2, soft=False); band = lambda a, b, z0, z1, n=30: (lambda z: np.r_[np.stack((z, T(z) - a), 1), np.stack((z, T(z) - b), 1)[::-1]])(np.linspace(z0, z1, n))
    kw = dict(only=body)
    # ---- the neck, from the back down
    L([(2, 21.6), (14, 18.6), (28, 15.4), (42, 13.6), (42, 6.5), (28, 8.8), (14, 12.6), (3, 15.6)], fibres(-.62, .50, 1.3), .3, **kw); L([(6, 13.8), (18, 10.6), (42, 6.8), (42, 5.6), (18, 8.6), (6, 12)], fibres(.35, .42, .9), .3, **kw)
    for z in np.arange(5, 40, 3.1): L([(z, CORD(z) + 2.8), (z - 3.4, CORD(z) + 6.2), (z - 5.8, float(T(np.array(z - 5.8))) - 2.6)], rope(-1.1), .3, width=[.35, .9, .6], shade=.35, **kw)      # sheets of the neck band down to each spine
    L([(-1.5, 23.4), (6, 20.2), (16, 17.4), (28, 14.6), (42, 13.0)], rope(-.22), .9, width=[1.2, 1.9, 1.8, 1.6, 1.5], rim=(120, 92, 60), **kw)
    L([(4, 7.4), (14, 4.6), (28, 1.6), (42, .2), (42, -2.6), (28, -1.4), (14, 1.2), (5, 4.4)], fibres(-.16, .46, 1.1, sinew=.07), .4, **kw)                               # under the spine
    L([(1, -5.4), (12, -8.4), (42, -10.4), (42, -9.0), (12, -6.8), (2, -4)], fibres(-.05, .5, .7), .4, **kw)                                                       # straps in front of the windpipe
    L([(a, float(CORD(a))) for a in (1, 5, 12, 22, 32, 42)], cave, 0, width=2.7, **kw)
    VERT.append((-1, 'arch', [(2.0, 15.6), (4.6, 14.6), (4.9, 13.1), (2.6, 13.8)])); L([(2.0, 15.6), (4.6, 14.6), (4.9, 13.1), (2.6, 13.8)], M_(-1), .5, rim=(214, 194, 158), **kw); L([(2.2, 9.9), (4.9, 9.2), (4.7, 7.7), (2.4, 8.2)], spongy, .5, rim=(214, 194, 158), **kw)              # atlas: two arches, no body
    edges = [5.4, 11.8, 17.2, 22.6, 28.0, 33.4, 38.8]
    for i, (a, b) in enumerate(zip(edges[:-1], edges[1:])):
        ya, yb = float(CORD(a)) - 1.55, float(CORD(b)) - 1.55; m = (a + b) / 2; ym = float(CORD(m)) - 1.6
        body_ = [(a - .75, ya - 1.5), (a, ya - .15), (m, ym - .1), (b - .55, yb - .1), (b - .95, yb - 1.4), (b - .35, yb - 3.0), (m, ym - 2.3), (a + .2, ya - 2.9)]
        VERT.append((i, 'body', body_)); L(body_, M_(i), .65, rim=(222, 202, 168), rw=.30, **kw)
        if i == 0: L([(3.4, 11.0), (4.4, 11.4), (5.8, 10.6), (5.8, 8.6), (4.2, 9.2)], spongy, .6, rim=(222, 202, 168), rw=.3, **kw)                                  # the tooth of the axis
        if b < 41: L([(b - .75, yb - .35), (b - .15, yb - .4), (b + .02, yb - 1.5), (b - .1, yb - 2.8), (b - .62, yb - 2.75), (b - .95, yb - 1.5)], gristle, .7, **kw)
        ta, tb = float(CORD(a + 1)) + 1.5, float(CORD(b - 1.2)) + 1.5; sp = [(a + .6, ta), (a - .2, ta + 3.4), (a + 2.6, ta + 4.3), (b + 1.2, tb + 3.6), (b + .5, tb + 1.4), (b - 1.4, tb)] if i == 0 else [(a + 1.2, ta), (m - .6, ta + 2.7), (m + 1.6, tb + 2.7), (b - 1.2, tb)]; VERT.append((i, 'spine', sp)); L(sp, M_(i), .6, rim=(222, 202, 168), rw=.28, **kw)
    for a, b, w_ in (([(5, 5.6), (16, 2.6), (30, -.2), (42, -1.6)], sheath, .55), ([(3, 3.0), (14, .2), (28, -2.0), (42, -2.6)], pulp, .85), ([(9, -7.6), (24, -8.6), (42, -9.4)], pulp, .6)): L(a, b, .8, width=[w_ * .5, w_, w_ * .8], rim=(96, 40, 38), rw=.1, **kw)
    for z in np.arange(7, 41, 4.4): yy = float(CORD(z)); L([(z, yy - 5.6), (z + 1.6, yy - 7.0), (z + 4.2, yy - 8.2)], fibres(-.5, .8, .3, sinew=.6), .5, width=[.9, .5, .15], shade=.6, **kw)                 # a tendon to the foot of each bone
    # ---- throat, windpipe, gullet
    TR = [(8, -5.0), (16, -5.6), (28, -6.2), (42, -7.0)]; L(TR, lining(.5), .2, width=4.0, **kw)
    for z in np.arange(8.6, 42, 1.75): y = np.interp(z, *zip(*TR)); [L([(z - .52, y + k * 1.72 + .42), (z + .52, y + k * 1.72 + .42), (z + .55, y + k * 1.72 - .38), (z - .55, y + k * 1.72 - .38)], gristle, .7, **kw) for k in (1, -1)]
    L(TR, lambda P, d: (lambda c, h: (mix(c, (150, 92, 84), sm(np.abs(np.mod((P[..., 2] - 8.6) / 1.75, 1) - .5), .25, .5) * .42), h))(*cave(P, d)), 0, width=2.5, **kw)
    L([(5, -.7), (10, -1.9), (18, -2.8), (30, -3.4), (42, -4.0)], lining(.46), .7, width=[1.7, 2.0, 1.8, 1.9, 1.8], rim=(120, 52, 48), **kw); L([(5, -.7), (10, -1.9), (18, -2.8), (30, -3.4), (42, -4.0)], lambda P, d: (np.full(P.shape, 1.) * (52, 16, 18), 0 * d - .5), 0, width=.34, **kw); [L([(5, -.7 + k), (10, -1.9 + k), (18, -2.8 + k), (30, -3.4 + k), (42, -4 + k)], lambda P, d: (np.full(P.shape, 1.) * (150, 84, 78), 0 * d - .2), 0, width=.13, shade=0, **kw) for k in (.42, -.42)]
    # ---- skull
    L([(-20, 23.4), (-12, 24.4), (-4, 24.6), (1, 22.6), (2, 18), (1.6, 14.4), (-1.5, 15), (-5, 11), (-19, 11.6), (-22, 15), (-22.5, 19)], spongy, .3, rim=(224, 206, 172), rw=.42, **kw)
    L(band(1.2, 3.1, -23, -1), spongy, .5, rim=(224, 206, 172), rw=.34, soft=False, **kw); L(band(1.6, 4.2, -52, -23), spongy, .4, soft=False, rim=(214, 194, 158), rw=.3, **kw); L(band(.0, 2.0, -58, -22), rind, .4, soft=False, rim=(150, 110, 78), **kw)
    L([(-62, 10.2), (-57, 13.2), (-52, 14.2), (-51, 9.5), (-53, 5.6), (-62, 6.2)], spongy, .3, rim=(214, 194, 158), **kw)
    vault = L([(-19.6, 16.2), (-18.4, 20.4), (-13, 22.6), (-6.4, 22.9), (-1.2, 21.2), (.4, 17.6), (1.4, 13.6), (1.2, 11.2), (-3, 11.8), (-7, 13.2), (-12, 13.4), (-17.5, 14)], cave, 0, rim=(196, 150, 128), rw=.2, **kw)
    L([(-18.7, 16.6), (-17.6, 20.0), (-12.6, 22.0), (-7, 22.2), (-3.6, 20.4), (-3.6, 18.4), (-6.4, 17), (-9, 17.4), (-13.6, 15.6), (-17.6, 15.2)], cortex, .8, rim=(96, 44, 42), rw=.12, **kw)
    L([(-20.2, 15.0), (-18.2, 16.1), (-16.6, 15.4), (-18.2, 14.6)], white, .6, **kw); L([(-13.4, 16.6), (-13.6, 18.4), (-10.6, 19.7), (-7.2, 19.1), (-6.0, 17.7)], white, .5, width=[.4, .75, .62, .62, .95], shade=.6, **kw); L([(-12.7, 17.2), (-10.4, 18.9), (-7.4, 18.3), (-9.4, 17.5)], cave, 0, **kw)
    L([(-11.4, 16.8), (-9, 17.7), (-6.8, 17), (-6.7, 15.2), (-9.4, 14.7), (-11.4, 15.3)], white, .8, rim=(166, 128, 110), **kw); L([(-10, 16.6), (-8.6, 17), (-8, 16.1), (-9.4, 15.8)], lining(.7), .5, **kw)
    L([(-7.4, 16.4), (-5.2, 16), (-3.2, 14.9), (1.4, 13.2), (1.4, 11.8), (-2.2, 12.4), (-4.2, 12.3), (-6.4, 13), (-7.8, 14.6)], white, .8, rim=(168, 130, 112), **kw); L([(-6.4, 13.3), (-4.9, 14), (-3.4, 13), (-4.4, 12.2)], fibres(1.4, .8, .4), .5, **kw)
    L([(-3.9, 15.8), (-2.2, 15.6), (-1.6, 14.6), (-2.6, 14.6)], cave, 0, **kw); L([(-4.2, 17.6), (-3.2, 19.6), (-1.2, 19.7), (.1, 17.8), (-.4, 15.8), (-2, 15.3), (-3.8, 16)], tree(-2.6, 16.9), .8, rim=(110, 60, 54), rw=.12, **kw)
    L([(-11.6, 15), (-11.9, 13.9)], white, .3, width=.35, **kw); L([(-12.9, 13.6), (-11.6, 14), (-10.8, 13.1), (-11.8, 12.4), (-12.9, 12.8)], lining(.35), .7, rim=(206, 176, 146), **kw)                         # pituitary in its saddle
    L([(a, float(CORD(a))) for a in (.6, 5, 12, 22, 32, 42)], cord, .8, width=[1.7, 1.6, 1.5, 1.5, 1.5, 1.5], rim=(150, 104, 92), rw=.12, wet=1.4, **kw)
    # ---- the hollows of the face
    for p in ([(-29, 19.2), (-25.6, 20.8), (-22.6, 21.2), (-23.4, 18.8), (-26.6, 18.2)], [(-21.8, 21.4), (-19.4, 21.8), (-19.8, 18.2), (-22.4, 17.6), (-22.8, 19.2)], [(-18.4, 13.4), (-15.2, 12.9), (-14.6, 11.9), (-17.6, 12.1)]): L(p, cave, 0, rim=(206, 178, 142), rw=.3, **kw)
    L([(-55, 8.4), (-54.4, 12.0), (-48, 14.3), (-38, 16.0), (-29, 17.6), (-23.4, 17), (-20.4, 14.4), (-16.6, 11), (-14.6, 9.0), (-17.4, 7.0), (-25, 8.8), (-34, 8.4), (-46, 7.4)], cave, 0, rim=(190, 128, 112), rw=.3, **kw)
    L([(-53, 11.0), (-47, 13.2), (-38, 14.9), (-29, 16.4), (-25, 15.6), (-29, 13.8), (-38, 12.7), (-47, 11.3)], scroll, .8, **kw); L([(-51, 9.4), (-44, 10.6), (-35, 12.0), (-28, 11.9), (-26.4, 10.4), (-31, 9.2), (-40, 8.6), (-48, 8.3)], scroll, .8, **kw)
    for i, a in enumerate(np.linspace(2.35, 3.75, 6)): r = 5.2 - .5 * abs(i - 2.5); o = np.array((-19.4, 13.3)); u = np.array((np.cos(a), np.sin(a))); v = np.array((-u[1], u[0])); L([o + u * .6, o + u * r * .6 + v * .52, o + u * r, o + u * r * .6 - v * .52], scroll, .6, **kw)          # the leaves he smells with
    L([(-56, 7.0), (-46, 6.6), (-34, 7.5), (-25, 7.9), (-24, 7.2), (-34, 6.4), (-46, 5.3), (-56, 5.0)], spongy, .5, rim=(222, 202, 168), rw=.26, **kw); zz = np.linspace(-61, -24, 40); L(np.r_[np.stack((zz, B(zz) + 1.05), 1), np.stack((zz, B(zz) - .02), 1)[::-1]], lining(.62, 1.55), .3, soft=False, wet=1.6, **kw)
    L([(-25, 7.6), (-20, 6.4), (-15, 3.3), (-11.2, -.4), (-10.6, -1.8), (-12.4, -1.2), (-16.4, 1.6), (-21, 4.4), (-25, 5.8)], lining(.52), .7, wet=1.5, **kw); L([(-23, 6.4), (-18, 4.4), (-13, .4)], fibres(-.7, .45, .5), .3, width=.8, **kw)
    L([(-17, 7.4), (-14.4, 9.2), (-10.4, 6.9), (-6, 2.4), (-2, -.6), (3, -2.6), (9, -4.2), (9, -5.9), (4, -5.4), (-2, -4), (-7, -2), (-10, .2), (-14, 3.8), (-17, 5.8)], cave, 0, rim=(186, 120, 108), rw=.34, **kw)
    L([(-10.4, 9.3), (-5, 9.0), (0, 6.6), (1.6, 3.0), (-.6, 1.8), (-4.4, 5.0), (-8.6, 7.6)], cave, 0, rim=(206, 172, 154), rw=.24, **kw); L([(-8, 8.9), (-5.4, 7.2), (-2, 5.6), (.6, 2.8)], sheath, .4, width=.24, **kw); L([(-4, 8.6), (-2.6, 6.6), (-2.2, 4.4)], pulp, .5, width=.42, **kw)      # the air bag behind a horse's throat, with the artery in its wall
    L([(-6.4, -1.0), (-4.2, 1.6), (-3.2, 1.9), (-3.4, .2), (-3.8, -2.6)], gristle, .6, rim=(196, 134, 122), rw=.3, **kw); L([(1.4, -1.6), (3.4, -1.0), (5.0, -2.2), (4.4, -3.6), (2.2, -3.2)], gristle, .7, rim=(196, 134, 122), rw=.3, **kw); L([(2.6, -4.2), (4.4, -4.2), (4.6, -5.3), (3, -5.5)], lining(.8), .7, wet=1.7, **kw); L([(5.4, -6.0), (7.2, -5.9), (7.4, -7.4), (5.6, -7.3)], gristle, .7, **kw); L([(-3, -4.6), (1, -5.8), (4.6, -6.6), (4.4, -7.4), (-1, -6.4)], gristle, .6, **kw)
    # ---- fat and hide on top
    L(band(.75, 2.0, -21.5, 42, 60), fatty, .5, soft=False, wet=1.2, **kw); L(band(0, .8, -23, 42, 60), hide, .4, soft=False, **kw); zz = np.linspace(4, 42, 30); L(np.r_[np.stack((zz, B(zz) + 1.5), 1), np.stack((zz, B(zz)), 1)[::-1]], fatty, .4, soft=False, **kw); L(np.r_[np.stack((zz, B(zz) + .7), 1), np.stack((zz, B(zz)), 1)[::-1]], hide, .4, soft=False, **kw)
    front(C, tooth, spine=[(-44, 15.0), (-47.5, 15.6)]); return finish(C, 1)
def front(C, tooth, spine):
    """the middle tooth cut lengthwise: how deep it sits, the hollow with the nerve, the thread that holds it in its socket"""
    p, w = tooth; p = np.r_[np.array(spine, float), p]; w = np.r_[np.linspace(.5, .9, len(spine)) * w[0], w]
    inn = np.gradient(p, axis=0); inn /= np.linalg.norm(inn, axis=1, keepdims=True) + 1e-9; n = np.stack((-inn[:, 1], inn[:, 0]), 1); c = np.array((-54., 2.)) if p[-1, 1] > -2 and p[0, 1] > 0 else np.array((-54., -2.)); n *= np.sign(((c - p) * n).sum(1, keepdims=True)); mid = p + n * w[:, None] / 2; k = len(spine) + 3
    C.lay(mid[:k + 1], sheath, .3, width=w[:k + 1] + .7, soft=False); C.lay(mid, dentine, 1.0, width=w, soft=False, rim=(238, 230, 204), rw=.2); C.lay(mid[:int(len(mid) * .72)], pulp, .1, width=np.linspace(.75, .16, int(len(mid) * .72)) * w.max() * .38, soft=False)
def lower(tooth):
    C = Canvas(); L = C.lay; z = np.linspace(-63, -4, 60); T = lambda z: np.interp(z, [-63, -57, -52, -47, -40, -30, -22, -15, -8, -4], [-5.4, -4.2, -1.6, 1.0, 2.4, 3.4, 3.4, 1.4, -1.4, -2.6]); B = lambda z: H.JAW["B"](np.clip(z, -63, -4)); body = L(np.r_[np.stack((z, T(z)), 1), np.stack((z, B(z)), 1)[::-1]], fibres(0, .5, fan=(-56, -7.2)), .2, soft=False); kw = dict(only=body)
    L([(-55, -4), (-46, .2), (-34, 2.2), (-22, 2.2), (-10, -1.4), (-14, -4.2), (-24, -5.4), (-40, -6.2), (-55, -6.6)], fibres(0, .52, 1.1, fan=(-57, -6.6)), .4, **kw); L([(-49, -1.0), (-42, 1.4), (-30, 2.5), (-20, 2.2), (-11, -.6)], fibres(-.02, .62, .55), .6, width=[.6, 1.5, 1.7, 1.5, .8], **kw)
    L([(-52, -7.0), (-38, -6.9), (-24, -7.6), (-15, -7.0), (-15, -5.4), (-26, -5.6), (-40, -5.4), (-52, -5.8)], fibres(-.02, .44, .7), .5, **kw); L([(-50, -8.4), (-34, -8.6), (-22, -10.6), (-12, -11.6), (-8, -9.6), (-14, -8.0), (-30, -7.4), (-50, -7.5)], fibres(-.18, .5, .6), .4, **kw)
    L([(-26, -6.6), (-19, -5.6), (-15.4, -4.2), (-12.6, -5.2), (-13.0, -7.6), (-15.6, -7.8), (-19, -6.8)], spongy, .7, rim=(224, 206, 172), rw=.3, **kw)                                # the tongue bone, with the spur horses have
    for c, a in (((-20, -9.6), 1.3), ((-16.4, -10.9), 1.0), ((-22.6, -9.2), .7)): L([(c[0] - a, c[1]), (c[0], c[1] + a * .6), (c[0] + a, c[1]), (c[0], c[1] - a * .6)], lining(.42), .8, rim=(206, 170, 140), **kw)          # glands under the jaw
    L([(-46, -4.6), (-34, -3.2), (-22, -3.0), (-14, -3.4)], pulp, .5, width=[.25, .5, .6, .4], **kw)
    q = np.linspace(-50, -5, 40); L(np.r_[np.stack((q, T(q)), 1), np.stack((q, T(q) - .62), 1)[::-1]], lambda P, d: (lambda c, h: (c, h + .9 * vn(P, .5, 575)))(*lining(.66)(P, d)), .5, soft=False, wet=1.7, **kw)
    L([(-63, -5.6), (-56, -4.6), (-50, -4.4), (-47.6, -6.2), (-50, -8.9), (-57, -8.7), (-62, -7.4)], spongy, .5, rim=(224, 206, 172), rw=.42, **kw); q = np.linspace(-52, -20, 30); L(np.r_[np.stack((q, B(q) + .8), 1), np.stack((q, B(q)), 1)[::-1]], rind, .4, soft=False, **kw)
    q = np.linspace(-20, -4, 20); L(np.r_[np.stack((q, B(q) + 1.9), 1), np.stack((q, B(q)), 1)[::-1]], fatty, .5, soft=False, **kw); L(np.r_[np.stack((q, B(q) + .8), 1), np.stack((q, B(q)), 1)[::-1]], hide, .4, soft=False, **kw)
    front(C, tooth, spine=[(-47.5, -7.0), (-51, -7.3)]); return finish(C, 2)
def finish(C, seed):
    """weeks in the cold: greyed, a brown film running down, old blood at the rim, matter only where it can lie"""
    P, c, h, w = C.P, C.c, C.t, C.wet; g = c.mean(-1, keepdims=True); k = (.16 + .30 * sm(fb(P, 7, 581, 3), .42, .66))[..., None]; c = c * (1 - k) + g * np.array((1.08, 1.0, .85)) * k; cav = np.clip(gaussian_filter(h, 7) - h, 0, 1.2); c = c * (1 - .42 * cav)[..., None]; d = edt(C.a) / K; c, h, w = H.crust(c, h, w, P, np.exp(-d / 1.0) * .55, 23 + seed, .5)
    b = fb(P * (1, .2, 1), 1.6, 583, 3); c = mix(c, (92, 26, 20), sm(b, .62, .74) * .42); pool = sm(cav + .5 * (fb(P, 1.6, 585, 3) - .5), .42, .62) * sm(fb(P, 6, 587, 2), .52, .62); c = mix(c, (188, 174, 116), pool * .55); return c, h, w, C.a
def sample(S, z, y):
    c, h, w, a = S; q = [np.clip((y - Y0) * K - .5, 0, c.shape[0] - 1), np.clip((z - Z0) * K - .5, 0, c.shape[1] - 1)]; f = lambda m: map_coordinates(m, q, order=1); o = np.stack([f(c[..., i]) for i in range(3)], -1); n = f(a.astype(np.float32)) < .5; o[n] = np.nan; return o, f(h), f(w)
