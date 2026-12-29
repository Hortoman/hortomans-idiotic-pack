"""The pack owner's Baryonyx concept, polished. Same animal, same poses, same teeth; the eyes sit at the sides, as in the skull, so it must turn its head to fix one on you. It starts from ../../concept and reads it, never changes it.
The head: his skull tables, but as flat faces that taper (`facet`) instead of a stack of slices, and paint fixed to the head, so nothing slides when it moves.
No beak: the jaws of a spinosaurid in the skin of the rest, shut and quiet at rest; teeth, red mouth and throat are kept for the moment it breaks.
At rest and in the strike the palms face each other, as in the real animal.
uv run -q --with pillow --with numpy --with scipy python -W ignore baryonyx.py count|head <out>|look <his|ours> <pose> <yaw> <pitch> <out> [eye]"""
import sys, math
from pathlib import Path
import numpy as np
OWNER = Path(__file__).resolve().parents[2] / "concept"; sys.path.insert(0, str(OWNER))
import baryonyx_concept as C
from baryonyx_concept import *
import kit
from PIL import ImageDraw, ImageFont
HIS_HEAD, EYES = C.head, dict(hooded=(214, 196, 92), pinpoint=(236, 222, 140), hollow=(214, 196, 92), blank=(232, 230, 214))
MOOD = dict(calm="hollow", gaze="hollow", stare="pinpoint", left="pinpoint", snap="hollow", berserk="blank")       # his two eyes, each at its moment; the white one is his too
COATS = dict(blue=(hexs("10161a", "1b252c", "28363f", "3a4c56", "52646b", "707e7c", "959888"), hexs("5a5043", "7a6f5d", "988c76", "b4a990", "cac0a8", "ddd5c0"), C.INKY, hexs("20262a", "323a3e", "465054", "5c6664", "767c76", "929486")),
 river=(hexs("14170f", "1f2418", "2d3423", "414a31", "566040", "6e7752", "8d9470"), hexs("5a5646", "7a755e", "989277", "b4ad8e", "cec7a8", "e2dcc2"), hexs("0a0b07", "11130c", "191c12", "24281a"), hexs("20231a", "323628", "474b38", "5e614a", "787960", "95947a")),
 mud=(hexs("17110d", "241b14", "36291e", "4e3c2b", "675039", "816849", "a08762"), hexs("63533f", "83705a", "a28d72", "bda88a", "d5c3a5", "e8dabf"), hexs("0c0806", "150f0b", "1f1711", "2b2018"), hexs("241d17", "393026", "504538", "695c4b", "85765f", "a39378")))
ACCENT = dict(blue=(158, 84, 48.), river=(186, 122, 44.), mud=(158, 60, 42.))        # the one strong colour, on the crest and faint on the throat
def wear(coat): C.ACCENT = np.array(ACCENT[coat]); C.SLATE, C.PALE, C.INKY, C.DUST = COATS[coat]
wear("blue")
V3 = lambda *p: np.array(p, float)
unit = lambda v: v / np.linalg.norm(v)
gauss = lambda a, b: np.exp(-a * a - b * b)
class Frame:
    """a place and a turn: `out` from the part to the world, `back` the other way"""
    def __init__(s, O, Q, k=1.0, long=False): s.O, s.Q, s.k, s.long = np.array(O, float), Q, k, long
    def out(s, p): return s.O + s.k * np.asarray(p, float) @ s.Q.T
    def back(s, p): return (p - s.O) @ s.Q / s.k
BIG, LONG, FROM = 1.22, 1.17, 6.0                  # the whole head grows by the first; the snout, from there on, stretches by the second
WIDE = np.array([(-2.4, 1.2), (-.7, 1.25), (1.9, 1.28), (4.4, 1.24), (6.4, 1.2), (9.2, 1.12), (12.6, 1.08), (14.7, 1.22), (16.5, 1.24), (17.8, 1.2)])      # how much broader each stretch is: cheeks and tip open, the waist of the snout hardly
broad = lambda z: np.interp(-z, WIDE[:, 0], WIDE[:, 1])
def stretch(p): p = np.array(p, float); p[..., 0] = p[..., 0] * broad(p[..., 2]); p[..., 2] = np.where(p[..., 2] < -FROM, -FROM + (p[..., 2] + FROM) * LONG, p[..., 2]); return p
def shrink(p): p = np.array(p, float); p[..., 2] = np.where(p[..., 2] < -FROM, -FROM + (p[..., 2] + FROM) / LONG, p[..., 2]); p[..., 0] = p[..., 0] / broad(p[..., 2]); return p
def angles(Q): return (math.degrees(math.atan2(Q[2, 1], Q[2, 2])), math.degrees(math.asin(float(np.clip(-Q[2, 0], -1, 1)))), math.degrees(math.atan2(Q[1, 0], Q[0, 0])))
def block(B, F_, c, size, Q, f, res=5, only=None):
    """a box in the part's own axes. f(P, d, ax): P where the texel is in the part, d inside the box, ax the flat axis; `only` keeps one face"""
    W = F_.Q @ Q; c0 = F_.out(c); size = np.array(size, float); B.n += 1
    def g(x, y, z):
        d = np.stack(np.broadcast_arrays(x, y, z), -1) - c0; d = d / F_.k; ax = flat_ax(x, y, z); P = np.asarray(c, float) + d @ Q.T
        if only is not None and (ax != only or d[..., only].mean() < 0): return np.full(P.shape, np.nan)
        return np.clip(f(P, d, ax), 0, 255)
    B.m.bone(f"s{B.n}", None, tuple(c0), [[c0 - size * F_.k / 2, size * F_.k, Paint(g, res), {}]], angles(W))
def facet(B, F_, a0, b0, a1, b1, f, centre, res=5, grow=.09, thick=.3):
    """one flat face with four free corners: a thin box that shows only its outer side, cut to shape by holes in the paint"""
    a0, b0, a1, b1, centre = (np.array(p, float) for p in (a0, b0, a1, b1, centre)); a0, b0, a1, b1, centre = map(stretch, (a0, b0, a1, b1, centre)) if F_.long else (a0, b0, a1, b1, centre); m0, m1 = (a0 + b0) / 2, (a1 + b1) / 2; l = unit(m1 - m0); w = (b0 - a0) + (b1 - a1); w = unit(w - l * (w @ l)); n = np.cross(l, w); mid = (m0 + m1) / 2
    if n @ (mid - centre) < 0: w, n = -w, -n
    Q = np.stack([w, n, l], 1); K = [((p - mid) @ w, (p - mid) @ l) for p in (a0, b0, b1, a1)]; W = 2 * max(abs(k[0]) for k in K) + 2 * grow; H_ = 2 * max(abs(k[1]) for k in K) + 2 * grow
    if sum(K[i][0] * K[(i + 1) % 4][1] - K[(i + 1) % 4][0] * K[i][1] for i in range(4)) < 0: K = K[::-1]
    def g(P, d, ax):
        u, v = d[..., 0], d[..., 2]; inn = np.ones(u.shape, bool)
        for (x0, y0), (x1, y1) in zip(K, K[1:] + K[:1]):
            L = math.hypot(x1 - x0, y1 - y0)
            if L > .05: inn &= ((x1 - x0) * (v - y0) - (y1 - y0) * (u - x0)) / L > -grow
        return put(f(shrink(P) if F_.long else P, d, ax), ~inn, NOT)
    block(B, F_, mid - n * thick / 2, (W, thick, H_), Q, g, res, 1)
def scale_(P, k, up=(0, .35, 1), seed=0):
    """scales as low domes: tone of each one, light on the side that looks `up`, a soft seam"""
    P = P / k + seed; base = np.floor(P); f1 = np.full(P.shape[:-1], 9.0); f2 = f1.copy(); tone = f1 * 0; hi = f1 * 0; up = unit(np.array(up, float))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for l in (-1, 0, 1):
                c = base + (i, j, l); q = P - c - .15 - .7 * np.stack([lattice(c, s) for s in (1, 2, 3)], -1); d = np.linalg.norm(q, axis=-1); near = d < f1
                f2 = np.where(near, f1, np.minimum(f2, d)); tone = np.where(near, lattice(c, 4), tone); hi = np.where(near, q @ up, hi); f1 = np.where(near, d, f1)
    return tone - .5, np.clip(hi, -.6, .6), np.clip((f2 - f1) / .16, 0, 1)
def line(c, u, v, pts, w, k):
    """a crease: a dark line with a lit edge under it; u, v in the units of `pts`"""
    P = np.array(pts, float); best, side = np.full(u.shape, 9.0), u * 0; run = u * 0; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        e = b - a; t = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / (e @ e), 0, 1); dx, dy = u - a[0] - t * e[0], v - a[1] - t * e[1]; d = np.hypot(dx, dy); near = d < best
        best = np.where(near, d, best); side = np.where(near, np.sign(e[0] * dy - e[1] * dx), side); run = np.where(near, (L[i] + t * (L[i + 1] - L[i])) / L[-1], run)
    s = np.sin(np.clip(run, .04, .96) * math.pi) ** .5; return c * np.where(best < w, 1 - k * s, np.where((best < 2.6 * w) & (side < 0), 1 + .35 * k * s, 1))[..., None]
# ---- the head. s runs from the ear to the tip of the snout (his -z), y up, x to the side
RING = np.array([  # s, half width, top, bottom, height of the widest point, width of the flat top. The first four columns are his tables
    (-2.4, 2.6, 2.35, -1.7, .6, .62), (-.7, 3.3, 2.75, -2.05, .6, .66), (1.9, 3.5, 2.8, -2.1, .52, .7), (4.4, 3.35, 2.6, -2.1, .46, .7), (6.4, 2.6, 1.95, -2.15, .5, .52), (9.2, 1.72, 1.2, -2.6, .55, .46),
    (12.6, 1.05, .3, -1.25, .56, .56), (14.7, 1.88, .82, -2.2, .56, .56), (16.5, 1.74, .52, -2.7, .6, .56), (17.8, 1.0, -.45, -2.65, .6, .6)])
ring = lambda s: [np.interp(s, RING[:, 0], RING[:, i]) for i in range(1, 6)]
def corners(s): hw, t, u, f1, f2 = ring(s); return V3(.93 * hw, u, -s), V3(hw, u + f1 * (t - u), -s), V3(f2 * hw, t, -s)
EYE_R = 1.05; SOCKET = V3(2.95, .75, -4.2)                       # the middle of the eye
# teeth that lock: each lower one stands between two upper ones; long fangs at the tip, and a gap in the upper row for the great lower one, as the notch of the real snout.
# s, length, thickness; the disorder is in length, lean and age, and in one rebel for each side
UPPER = ((4.7, 1.0, .44), (6.2, 1.4, .48), (7.7, 1.35, .46), (9.2, 1.9, .5), (10.7, 1.5, .48), (11.9, 1.3, .44), (14.5, 3.0, .74), (15.8, 2.5, .66), (17, 1.9, .5))
LOWER = ((5.45, 1.0, .44), (6.95, 1.3, .46), (8.45, 1.7, .48), (9.95, 1.5, .46), (11.3, 1.5, .46), (12.9, 2.7, .68), (15.15, 2.1, .5), (16.4, 1.7, .5))
AJAR, DROP_ = 5.0, .55                               # the mouth never shuts: the lips stay apart and the rows lock in the gap
near_ = lambda s, set_, w=.42: np.max([np.exp(-((s - a) / w) ** 2) for a, *_ in set_], 0)          # 1 at the root of a tooth
def lip_tone(x, y, z, s, v):
    """the flesh of the lips: between the pale of the throat and bare skin, round and wet. v from 0 at the edge of the mouth to 1 at the skin"""
    n = smooth(x, y, z, .7, 14) - .5; w = np.mod(s * 2.1 + 1.4 * smooth(x, y, z, 1.3, 23), 1) < .16; T_ = np.clip(.44 + .3 * np.sin(np.clip(v, 0, 1) * 3.14) + .4 * n - .26 * w, .02, .99); c = .52 * ramp(C.PALE, T_) + .48 * ramp(BARE, T_); return c * np.where((v > .28) & (v < .42) & (n > .1), 1.22, 1)[..., None]
def flesh(P, s, v, roots, seed=0):
    """gum: swollen and pale round each root, dark and wet between. v from 0 at the bone to 1 at the free edge"""
    d = np.min(np.abs(s[..., None] - np.array(roots)), -1); t = .5 + .3 * np.clip(1 - d / .55, 0, 1) - .3 * v + .16 * (smooth(*np.moveaxis(P, -1, 0), .5, seed) - .5)
    return put(ramp(GUM, np.clip(t, .05, .99)), (smooth(*np.moveaxis(P * (1, 1, 2), -1, 0), .45, seed + 3) > .82), np.array((186, 96, 88.)))
def socket_axes(k):
    """at the side, a little up and forward: relatives saw some of the same thing with both eyes when the snout hung. u runs back, v up when the head hangs halfway"""
    n = unit(V3(k * .92, .35, -.18)); al = V3(0, .74, .67); al = unit(al - n * (n @ al)); return np.stack([np.cross(n, al), n, al], 1)
def eye_uv(P, k): L = (P - SOCKET * (k, 1, 1)) @ socket_axes(k); return L[..., 0] * k / EYE_R, L[..., 2] / EYE_R
def skull(P, d=None, ax=None):
    x, y, z = np.moveaxis(P, -1, 0); s = -z; q = np.abs(x); hw, t, u, f1, f2 = ring(s); h = np.clip((y - u) / (t - u), 0, 1); wob = smooth(x, y, z, 1.6, 41) - .5; fine = smooth(x, y, z, .55, 12) - .5
    # skin: broad domes on the crown, fine ones round the eye and the mouth
    big, hb, rb = scale_(P, 1.15); sm, hs, rs = scale_(P, .72, seed=5); m = np.clip(1.6 - .5 * np.hypot(s - 4.3, y - .8), 0, 1) * (q > hw * .6) + (h < .3) + (s > 6.2); m = m > .5
    tone, hi, seam = np.where(m, sm, big), np.where(m, hs, hb), np.where(m, rs, rb)
    light = .10 * gauss((s - 1.6) / 2.6, q / 1.5) + .13 * gauss((s - 1.5) / 3.4, (h - .62) / .1) * (q > 2) - .2 * gauss((s - 1.4) / 2.6, (h - .84) / .1) * (q > 1.4) - .2 * np.clip((.4 - h) / .4, 0, 1) - .2 * np.clip((-.4 - s) / 2, 0, 1)
    sn = np.clip((s - 5) / 5, 0, 1); bars = np.clip(np.sin(s * 1.75 + 2.2 * wob + .5 * q) * 2, 0, 1) * np.clip((h - .3) / .3, 0, 1) * np.clip((s - 5) / 2, 0, 1)
    light = light + sn * (.16 * np.exp(-(q / .45) ** 2) + .1 * np.exp(-((h - .5) / .14) ** 2) - .14 * np.exp(-((h - .8) / .1) ** 2)) - .13 * bars; T_ = np.clip(.53 + .17 * tone + .24 * hi + .24 * (smooth(x, y, z, 2.6, 3) - .5) + light, .02, .99)
    c = (ramp(C.SLATE, T_) * (1 - .55 * sn[..., None]) + ramp(C.DUST, T_) * .55 * sn[..., None]) * (.62 + .38 * seam)[..., None]
    e = np.hypot((s - 4.3) / 2.3, (y - .8) / 1.9); c = c * (1 - .3 * np.exp(-e ** 4) * (q > hw * .6))[..., None]
    pitf = np.hypot((s - 7.3) / 1.35, (h - .5 - .05 * (s - 7.3)) / .15); c = c * (1 - .42 * np.clip(1.5 - pitf, 0, 1) * (q > hw * .5))[..., None]; c = np.where(((q > hw * .5) & (np.abs(pitf - 1.5) < .16) & (h < .5))[..., None], c * 1.28, c)        # the window of the skull in front of the eye, sunk under the skin
    bone_ = np.exp(-((h - (.27 + .012 * (s - 1) ** 2)) / .05) ** 2) * (q > hw * .5) * np.clip((s + 1.5) / 1.5, 0, 1) * np.clip((6.6 - s) / 1.5, 0, 1); c = c * (1 + .42 * bone_)[..., None]                # cheek bone, from under the eye to the corner of the jaw
    for pts, w, k in ((((1.6, .2), (3.4, .13), (5.6, .16), (7.4, .26)), .1, .55), (((-1.4, .75), (.3, .56), (1, .25)), .11, .42), (((-.2, .82), (1.2, .68), (1.9, .44)), .09, .34)): c = np.where((q > hw * .5)[..., None], line(c, s / 3.4, h, [(a / 3.4, b) for a, b in pts], w * .42, k), c)
    eyel = np.exp(-((h - .6 + .012 * (s - 4) * (s > 4)) / .13) ** 4) * (q > hw * .5) * np.clip((s + 2.4) / 1.5, 0, 1) * np.clip((11.5 - s) / 4, 0, 1); c = c * (1 - .46 * eyel)[..., None]; over = np.exp(-((h - .82) / .05) ** 2) * (q > hw * .5) * np.clip((6.5 - s) / 3, 0, 1) * np.clip((s + 2) / 2, 0, 1); c = c * (1 + .3 * over[..., None] * np.array((1.1, 1, .75)))
    top = q > hw * .5; ny = y - (u + .66 * (t - u)) + .16 * (s - 11); wd_ = .36 - .11 * (s - 11); n1 = np.hypot(ny / np.maximum(wd_, .05), (s - 11) / 1.25); n2 = np.hypot(ny / np.maximum(wd_ + .3, .05), (s - 11) / 1.75); c = np.where((top & (n2 < 1.25) & (n2 >= 1))[..., None], c * .55, c); c = put(c, top & (n2 < 1), ramp(C.DUST, np.clip(.5 + .3 * (ny > 0) - .22 * (ny < -.1) + .3 * fine, .02, .99)) * (.72 + .28 * seam)[..., None]); c = put(c, top & (n1 < 1), np.where((ny < -.12)[..., None], ramp(GUM, .1 + .2 * n1), ramp(C.INKY, .04 + 0 * x)))
    # the lip: a pale scaly edge that hides the gum, a fold over it, and the pits that felt the water, as in the snouts of crocodiles and of this family
    up_l = y - u; H_ = (.62 + .16 * wob + .2 * near_(s, UPPER)) * np.interp(s, (.8, 4, 11, 13, 15), (.5, 1, .9, .85, 1.25)); on_ = (up_l < H_) & (s > .8) & (h < .75); v_ = up_l / H_; fade = np.clip((s - .8 + .8 * wob) / 2, 0, 1)[..., None]; c = np.where(on_[..., None], c * (1 - fade) + lip_tone(x, y, z, s, v_) * fade, c); c = np.where(((up_l >= H_) & (up_l < H_ + .2) & (s > .8) & (h < .8))[..., None], c * .5, c); root = near_(s, UPPER, .3); c = put(c, (up_l < .2 - .08 * root) & (s > 2) & (h < .75), ramp(GUM, np.clip(.16 + .4 * root + .24 * fine, .02, .99)))
    pit = np.hypot(np.mod(s, 1.15) - .57, (up_l - 1.02 - .1 * np.sin(np.floor(s / 1.15) * 5)) * .8) < .17; c = np.where((pit & (s > 6.6) & (s < 17))[..., None], c * .42, c)
    for k in (-1, 1):
        ue, ve = eye_uv(P, k); mine = (np.sign(x) == k) & (np.abs((P - SOCKET * (k, 1, 1)) @ socket_axes(k)[:, 1]) < 1); si, up_ = level(ue, ve, k); re = opening(si, up_); an = np.arctan2(up_, si); on = mine & (re < 2.1)
        row = np.floor((re - 1.12) / .27); ph = np.mod(an * (3.2 + .6 * row) + .5 * np.mod(row, 2), 1); inr = np.mod((re - 1.12) / .27, 1); bead = np.clip(1.25 - np.hypot((ph - .5) * 1.9, (inr - .5) * 1.9), 0, 1)                    # lids: rows of small scales round the opening
        skin = ramp(C.DUST, np.clip(.1 + .5 * bead + .18 * (lattice(np.stack([np.floor(an * (3.2 + .6 * row) + .5 * np.mod(row, 2)), row, 0 * re], -1), 8) - .5) + .14 * (up_ < 0), .02, .99)) * np.where(np.abs(re - 1.66) < .05, .6, 1)[..., None]
        fade = np.clip((2.05 - re) / .5, 0, 1)[..., None]; skin = skin * (1 - .5 * np.exp(-((re - 1.05) / .42) ** 2))[..., None]; c = np.where(on[..., None], c * (1 - fade) + skin * fade, c); wetrim = on & (re < 1.12); c = put(c, wetrim, rim_(up_)); c = put(c, mine & (re < 1), NOT)
    return c
STYLE = "hooded"; TRUNK_R = np.eye(3); LIDS = (0.0, 0.0); PUPIL = None; UP = V3(0, 1, 0)          # how the body leans (a film sets it); the third lid and the two lids, 0 open to 1 shut; where up is for this head
SKY = rot(-73, 0, 0).T @ V3(0, 1, 0)                # where up is, for a head that hangs
def level(u, v, k):
    """from the axes of the socket to those of the horizon: (along, up), with the head as it hangs when it looks at you"""
    X_ = socket_axes(k); a_, b_ = X_[:, 0] @ SKY * k, X_[:, 2] @ SKY; n_ = math.hypot(a_, b_); return (u * b_ - v * a_) / n_, (u * a_ + v * b_) / n_
def upright(u, v, k):
    """as level, but for the head as it is now: the eye rolls in its socket and the slit stays upright. Known in grazing animals, borrowed here"""
    X_ = socket_axes(k); a_, b_ = X_[:, 0] @ UP * k, X_[:, 2] @ UP; n_ = max(math.hypot(a_, b_), 1e-6); return (u * b_ - v * a_) / n_, (u * a_ + v * b_) / n_
LID_UP = rot(-18, 0, 0).T @ V3(0, 1, 0)             # the lids belong to the head: their corners run along the snout, whatever the horizon does
def along(u, v, k):
    X_ = socket_axes(k); a_, b_ = X_[:, 0] @ LID_UP * k, X_[:, 2] @ LID_UP; n_ = math.hypot(a_, b_); return (u * b_ - v * a_) / n_, (u * a_ + v * b_) / n_
def third_(c, u, v, k):
    """paint only: a clear skin with threads of blood that slides from the corner by the snout to the back"""
    m = LIDS[0]
    if m <= 0: return c
    si, up_ = along(u, v, k); e = -1.4 + 2.95 * m + .3 * up_ ** 2; w = smooth(si * 3, up_ * 3, 0 * u, 1, 17) - .5; film_ = np.array((150, 164, 160.)) * (.86 + .3 * w + .12 * np.sqrt(np.clip(1 - up_ * up_, 0, 1)))[..., None]; vein = np.abs(np.mod(up_ * 2.6 + .8 * w + .3 * si, 1) - .5) < .05; film_ = np.where(vein[..., None], film_ * (1.0, .78, .74), film_)
    c = np.where((si < e)[..., None], c * .5 + film_ * .5, c); return np.where((np.abs(si - e) < .05)[..., None], np.array((196, 198, 184.)), c)
def shut_(c, u, v, k):
    """paint only: the two scaly lids. Both edges are bows held at the corners, so what is left of the eye is always an almond"""
    s = LIDS[1]
    if s <= 0: return c, np.zeros(u.shape, bool)
    si, up_ = along(u, v, k); arc = np.sqrt(np.clip(1 - (si / 1.16) ** 2, 0, 1)); q = min(1, 3 * s); bow = 1 - q + q * arc; meet = -.1 - .26 * arc; hi, lo = meet + (1 - s) * 1.4 * bow, meet - (1 - s) * .85 * bow; on = (up_ >= hi) | (up_ <= lo)
    d = np.where(up_ >= hi, up_ - hi, lo - up_); row = np.floor(d / .23); ph = np.mod(si * 3 + .5 * np.mod(row, 2), 1); bead = np.clip(1.25 - np.hypot((ph - .5) * 1.8, (np.mod(d / .23, 1) - .5) * 1.8), 0, 1)
    c = put(c, on, ramp(C.DUST, np.clip(.16 + .44 * bead + .14 * np.where(up_ >= hi, 1 - np.abs(up_ - .15), -.3), .02, .99))); return put(c, (np.minimum(np.abs(up_ - hi), np.abs(up_ - lo)) < .05), np.array((26, 20, 20.))), on
def rim_(up_): t_ = np.clip(.5 - up_ / 1.1, 0, 1)[..., None]; return np.array((30, 22, 21.)) * (1 - t_) + np.array((92, 62, 54.)) * t_          # the wet edge of the lids, dark above; the ball wears it too past the opening, so no slit lets the sky through
def opening(si, up_): return (np.abs(si / 1.1) ** 2.3 + np.abs(up_ / np.where(up_ > 0, .84, .92)) ** 2.3) ** (1 / 2.3)          # below 1 between the lids: round, a little flat above, and level, so it has no temper
def iris_(style):
    """a crocodile's: gold and brown in threads, an upright pupil that is a hole in the shade and a needle in the light"""
    def f(P, k):
        u, v = eye_uv(P, k); si, up_ = upright(u, v, k); r = np.hypot(si, up_); a = np.arctan2(up_, si); soft = lambda q, lo, hi: np.clip((q - lo) / (hi - lo), 0, 1)
        thread = smooth(a * 9, r * 1.6, 0 * r, 1, 3) - .5; fine = lattice(np.stack([np.floor(a * 22), np.floor(r * 4 + 2 * thread), 0 * r], -1), 5) - .5; blot = smooth(si * 3.2, up_ * 3.2, 0 * r, 1, 8) - .5
        w = (.12 if style != "hollow" else .5) if PUPIL is None or style == "blank" else .12 + .38 * PUPIL; pup = np.abs(si) / np.maximum(w * np.sqrt(np.clip(1 - (up_ / .78) ** 2, 0, 1)), 1e-3); near = soft(pup * w - w, .26, 0)
        t_ = np.clip(.9 - .52 * r + .5 * thread + .22 * fine + .5 * blot + .22 * near, 0, 1)[..., None]; c = np.array((46, 32, 20.)) * (1 - t_) + np.array((246, 200, 84.)) * t_; c = np.where((t_ > .72), c * (1.02, 1.05, 1.02), c)
        c = np.where((r > .84)[..., None], c * .26, c); c = put(c, pup < 1, np.array((7, 6, 7.)))
        if style == "hollow": c = c + min(1, w / .5) * np.array((120, 104, 52.)) * (np.exp(-((si + .05) / .2) ** 2 - ((up_ + .16) / .24) ** 2) * (pup < 1))[..., None]        # what comes back from the bottom of the eye
        if style == "blank": c = np.array((206, 204, 192.)) * (1 + .1 * blot + .05 * fine)[..., None]; vein = (np.abs(np.mod(a * 2.4 + 1.6 * thread + 1.2 * r, 1.4) - .7) < .05) & (r > .42); c = np.where(vein[..., None], c * (.92, .58, .52), c); c = c * (1 - .1 * (pup < 1.6))[..., None]; c = c * (1 - np.array((.12, .34, .36)) * soft(r, .7, 1.05)[..., None])
        c = third_(c, u, v, k); si, up_ = level(u, v, k)
        corner = soft(r, .93, 1.0)[..., None]; c = c * (1 - corner) + np.array((104, 58, 52.)) * corner                  # the wet red of the corners
        c, shut = shut_(c, u, v, k); wet = np.where(shut, .12, 1.0); c = c * (1 - .62 * soft(up_ + .1 * si * si, .34, .82) - .2 * soft(-up_, .6, .95))[..., None] * (1.06 - .3 * np.minimum(r, 1) ** 3)[..., None]        # the lid throws its shade; the ball turns away
        sheen = (wet * np.exp(-((si + .3) / .26) ** 2 - ((up_ - .36) / .13) ** 2))[..., None]; c = c * (1 - .35 * sheen) + np.array((120, 140, 152.)) * .55 * sheen; return put(c, (np.hypot(si + .36, up_ - .38) < .12) & ~shut, np.array((236, 240, 238.))) * np.where(opening(si, up_) > 1.04, .0, 1)[..., None] + rim_(up_) * (opening(si, up_) > 1.04)[..., None]
    return f
def tooth(B, F_, p, way, L, w, hook, age):
    """a fang out of its gum: two or three pieces, each thinner and bent further back. Fine flutes along it, tartar at the root, a clean point"""
    n = 3 if w > .5 else 2; way = unit(V3(*way)); p = stretch(p); done = 0; side = unit(np.cross(way, V3(0, 0, 1)))
    for i in range(n):
        l_ = L * ((.6, .5) if n == 2 else (.42, .36, .3))[i]; wi = w * (1, .58)[i] if n == 2 else w * (1, .72, .42)[i]; q = p + way * l_; a = unit(side - way * (side @ way)); Q = np.stack([a, way, np.cross(a, way)], 1)
        def f(P, d, ax, l_=l_, wi=wi, done=done):
            t = np.clip((done + d[..., 1] + l_ / 2) / L, 0, 1); o = d[..., 2] if ax == 0 else d[..., 0]; g = lattice(np.floor(P * 4), 6) - .5
            c = ramp(TOOTH, np.clip(.62 - .5 * age + (.42 + .3 * age) * t + .08 * g - .16 * (o > wi * .2), .02, .99)); c = c * np.where((np.abs(np.mod(o * 5, 1) - .5) < .16) & (t < .75), .88, 1)[..., None]
            c = put(c, (t < .12 + .1 * g) & (w <= .5), ramp(GUM, .72 + .3 * g)); return np.where(((t > .12) & (t < .22))[..., None], c * .66, c)
        block(B, F_, (p + q) / 2, (wi, l_ + .12, wi), Q, f, 7); done += l_; p = q; way = unit(way + V3(0, 0, hook))
def head(B, H, aim, jaw, rage, end, style=None):
    wide = jaw > 14; jaw = max(jaw, AJAR); loose = 1.0 if wide else .2; global STYLE; STYLE = style = style or C.EYE_STYLE; B.first = B.n; R = rot(*aim); global UP; UP = (TRUNK_R @ R).T @ V3(0, 1, 0); F_ = Frame(H, R, BIG, True); a = math.radians(jaw); J = V3(0, -.8, .4); fall = V3(0, -DROP_ * min(1, max(0, (14 - jaw) / 9)), 0); T = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); G = Frame(F_.out(J - T @ J + fall), R @ T, BIG, True)
    rod(B, end, F_.out((0, 0, -.9)), F_.Q @ V3(0, 1, 0), 5.4, 5.8, 1, start=1, end=1); mid = lambda s: V3(0, (ring(s)[1] + ring(s)[2]) / 2, -s)
    for s0, s1 in zip(RING[:-1, 0], RING[1:, 0]):
        A0, A1 = corners(s0), corners(s1); c = mid((s0 + s1) / 2); m = V3(-1, 1, 1)
        for i in (0, 1):
            for f in (1, m): facet(B, F_, A0[i] * f, A0[i + 1] * f, A1[i] * f, A1[i + 1] * f, skull, c, 10 if 1.5 < s0 < 6 else 5, .2)
        facet(B, F_, A0[2], A0[2] * m, A1[2], A1[2] * m, skull, c)
    p = corners(17.8); m = V3(-1, 1, 1); facet(B, F_, p[0], p[0] * m, p[1], p[1] * m, skull, V3(0, -1.5, -15), 5, .02); facet(B, F_, p[1], p[1] * m, p[2], p[2] * m, skull, V3(0, -1.5, -15), 5, .02)
    dark = lambda P, d, ax: put(ramp(GUM, np.clip(.16 + .1 * np.cos(P[..., 2] * 4) * (np.abs(P[..., 0]) < 1.4) + .1 * smooth(*np.moveaxis(P, -1, 0), .7), 0, .99)), (P[..., 2] > -2.2) & (not wide), ramp(C.SLATE, np.clip(.2 + .3 * smooth(*np.moveaxis(P, -1, 0), .7), 0, .99)))
    for s0, s1 in ((-2, 6.4), (6.4, 12.7), (12.7, 17.6)): A0, A1 = corners(s0)[0], corners(s1)[0]; facet(B, F_, A0, A0 * (-1, 1, 1), A1, A1 * (-1, 1, 1), dark, V3(0, 3, -(s0 + s1) / 2), 4)
    block(B, F_, (0, -.2, -2.2), (4.6, 3.2, 6.6), np.eye(3), lambda P, d, ax: ramp(C.INKY, .1 + 0 * d[..., 0]), 1)
    E_ = iris_(style)
    for k in (-1, 1):
        Q = socket_axes(k); n = Q[:, 1]; sc = stretch(SOCKET * (k, 1, 1)); at = sc - SOCKET * (k, 1, 1); block(B, F_, sc - n * .34, (3.4, .5, 2.9), Q, lambda P, d, ax, k=k, at=at: (lambda u, v: put(E_(P - at, k), opening(*level(u, v, k)) > 1.15, NOT))(*eye_uv(P - at, k)), 16, 1)
    def comb(P, d, ax): x, y, z = np.moveaxis(P, -1, 0); to, hi, se = scale_(P, .62, seed=2); m_ = np.clip(d[..., 1] / .5, 0, 1)[..., None]; ac_ = np.clip(.25 + 1.3 * smooth(x, y, z, .9, 44) - .06 * np.abs(-z - 5.5) ** 1.5, 0, .85)[..., None]; w_ = np.clip(.5 + .16 * to + .2 * hi + .3 * d[..., 1], .02, .99); return (ramp(C.SLATE, w_) * (1 - .55 * m_) + ramp(C.DUST, w_) * .55 * m_) * (.68 + .32 * se)[..., None] * (1 - m_ * ac_) + C.ACCENT * (.3 + .85 * w_)[..., None] * (.68 + .32 * se)[..., None] * m_ * ac_
    top_ = lambda s: ring(s)[1]
    for s0, s1, h0, h1, w in ((2.7, 5.2, .5, 1.05, .8), (5.2, 8.0, 1.05, .7, .56), (8.0, 10.6, .7, .15, .44)):                 # the crest of the real skull: a low keel on the snout, a knob where it ends between the eyes
        a_, b_ = V3(0, top_(s0) + h0 - .55, -s0), V3(0, top_(s1) + h1 - .55, -s1); l = unit(b_ - a_); block(B, F_, (a_ + b_) / 2, (w, 1.1, np.linalg.norm(b_ - a_) + .2), np.stack([V3(-1, 0, 0), np.cross(l, V3(-1, 0, 0)), l], 1), comb)
    def bony(P, d, ax): x, y, z = np.moveaxis(P, -1, 0); to, hi, se = scale_(P, .7, seed=5); return ramp(C.SLATE, np.clip(.56 + .12 * to + .2 * hi + .22 * (d[..., 1] > .1) - .3 * (d[..., 1] < -.2), .02, .99)) * (.72 + .28 * se)[..., None]
    def crest_(P, d, ax): x, y, z = np.moveaxis(P, -1, 0); to, hi, se = scale_(P, .85, seed=6); return ramp(C.SLATE, np.clip(.4 + .14 * to + .22 * hi + .3 * np.clip(d[..., 1] / .5, -1, 1) - .16 * (np.abs(d[..., 0]) > .4), .02, .99)) * (.66 + .34 * se)[..., None]
    for k in (-1, 1):
        for s0, s1, h0, h1, w, o in ((2.8, 5.7, .3, .72, .95, .98), (5.7, 9.6, .72, .04, .7, 1.02)):                                  # a ridge of bone each side, along the edge of the roof: highest in front of the eye, and clear of it, so it does not frown
            a_, b_ = [V3(k * broad(-s) * ring(s)[4] * ring(s)[0] * o, top_(s) + h_ - .3, -s) for s, h_ in ((s0, h0), (s1, h1))]; l = unit(b_ - a_); x_ = unit(np.cross(V3(0, 1, 0), l)); block(B, F_, (a_ + b_) / 2, (w, .8, np.linalg.norm(b_ - a_) + .25), np.stack([x_, np.cross(l, x_), l], 1), bony)
        N_ = [V3(k * .1, 2.95, .1), V3(k * 2.7, 2.75, .7), V3(k * 4.12, .7, 1.1)]                                     # the occipital crest: a rim across the nape that comes down behind the jaw
        for a_, b_, w, h_ in ((N_[0], N_[1], 1.3, 1.2), (N_[1], N_[2], 1.2, 1.15)): l = unit(b_ - a_); z_ = V3(0, 0, -k); z_ = unit(z_ - l * (z_ @ l)); block(B, F_, (a_ + b_) / 2, (w, h_, np.linalg.norm(b_ - a_) + .5), np.stack([z_, np.cross(l, z_), l], 1), crest_)
    # ---- jaw: his line, his corner behind the eye; the flesh follows the bone
    lowroot = [a for a, *_ in LOWER]
    def low(P, d, ax):
        x, y, z = np.moveaxis(P, -1, 0); s = -z; to, hi, se = scale_(P, .95, seed=9); top = np.interp(s, (0, 4.2, 9.2, 12.7, 15.4, 17), (.3, -1.95, -2.32, -1.58, -2.4, -2.6)); v = (top - y) / 1.3
        to = np.where(s < 3, to * .5, to); c = ramp(C.PALE, np.clip(.62 + .12 * to + .14 * hi + .24 * (smooth(x, y, z, 1.9, 9) - .5) - .5 * np.clip(v - .62, 0, 1), .02, .99)) * (.76 + .24 * se)[..., None]; da = np.clip((6.4 - s + 1.4 * (smooth(x, y, z, 1.1, 4) - .5) - 1.6 * (v - .5)) / 2.6, 0, 1)[..., None]; c = c * (1 - da) + da * ramp(C.SLATE, np.clip(.42 + .14 * to + .16 * hi, 0, .99)) * (.72 + .28 * se)[..., None]; 
        if ax == 1 and d[..., 1].mean() > 0: return put(c, s > 1.5, flesh(P, s, .35 + 0 * s, lowroot, 4))
        if ax == 0:
            root = near_(s, LOWER, .3); g1 = np.interp(s, (2, 4.5, 12, 14), (.08, .26, .24, .2)) - .1 * root; on_ = s > 1.8; H_ = .32 + .1 * near_(s, LOWER); v_ = (v - g1) / H_; c = put(c, on_ & (v < g1), ramp(GUM, np.clip(.16 + .4 * root + .24 * (smooth(x, y, z, .5, 6) - .5), .02, .99)))
            c = put(c, on_ & (v >= g1) & (v_ < 1), lip_tone(x, y, z, s, 1 - v_)); c = np.where((on_ & (v_ >= 1) & (v_ < 1.35))[..., None], c * .55, c)
        return c
    red = lambda P, d, ax: ramp(GUM, np.clip(.3 + .3 * smooth(*np.moveaxis(P, -1, 0), .6, 2), 0, .99))
    def rail(fr, p, q, w, t, f, res=5): p, q = stretch(p), stretch(q); g = lambda P, d, ax: f(shrink(P), d, ax); l = unit(q - p); a_ = unit(np.cross(V3(0, 1, 0), l)); block(B, fr, (p + q) / 2, (w, t, np.linalg.norm(q - p) + .25), np.stack([a_, np.cross(l, a_), l], 1), g, res)
    for k in (-1, 1):
        p0 = G.back(F_.out((k * 2.5, -1.5, -1.3))); rail(G, p0 + (0, -.2, .1), (k * 2.2, -2.8, -4.3), 1.05, 1.8, low); rail(G, (k * 2.2, -2.62, -4.3), (k * 1.2, -3.0, -9.2), .95, 1.35, low); rail(G, (k * 1.2, -3.0, -9.2), (k * .72, -2.25, -12.7), .9, 1.35, low); rail(G, (k * .72, -2.25, -12.7), (k * 1.32, -3.05, -15.4), .95, 1.35, low); rail(G, G.back(F_.out((k * 2.4, -1, -1.4))), (k * 1.7, -2.3, -4.6), .7, 1.5, red if wide else lambda P, d, ax: put(dark(P, d, ax), (ax == 1) & (d[..., 1] < 0) | (P[..., 2] > -2.6), ramp(C.SLATE, .25 + 0 * P[..., 0])))
    rail(G, (0, -3.25, -3.4), (0, -3.1, -15.4), 2, .6, lambda P, d, ax: low(P * (1, 0, 1) + (0, -3.1, 0), d, ax) * .7 if ax == 0 or ax == 1 and d[..., 1].mean() < 0 else dark(P, d, ax), 4); rail(G, (0, -3.12, -14.8), (0, -3.2, -17.1), 3.5, 1.2, low)
    if jaw > 14: rail(F_, (0, -1.2, .6), F_.back(G.out((0, -3, -6))), 3.2, 1.2, red); rail(G, (0, -2.7, -5), (0, -2.7, -13), 1.1, .5, lambda P, d, ax: ramp(GUM, np.clip(.84 - .3 * (np.abs(P[..., 0]) < .12) + .2 * (smooth(*np.moveaxis(P, -1, 0), .4) - .5), 0, .99)))
    if not wide:                                         # the dark of the mouth, behind the teeth
        rail(F_, (0, -2.7, -3), (0, -2.9, -10.4), 1.5, 2.2, dark, 4); rail(F_, (0, -2.4, -10.2), (0, -3.2, -17), 1.0, 1.9, dark, 4)
    # ---- the teeth
    for k in (-1, 1):
        for row, set_ in enumerate((UPPER, LOWER)):
            for i, (s, L, w) in enumerate(set_):
                j, j2, j3 = (lattice(V3(k * 3, i * 7 + 1, row * 5 + 2), q) - .5 for q in (1, 2, 3)); front = np.clip((s - 12.5) / 4.5, 0, 1); rebel = (k, row, i) == (1, 0, 3); L = L * (1 + .34 * j); age = .5 + .9 * j3
                tip = s > 12.5; out = (.2 + .16 * j2 if tip and not row else .16 if tip and i == 5 else .08 * j2) + .5 * rebel; bone = np.interp(s, (4.3, 9.2, 12.7, 15.4, 17), (2.3, 1.2, .74, 1.35, .9)); base = np.interp(s, (4.3, 9.2, 12.7, 15.4, 17), (-2.6, -2.95, -2.35, -3.15, -3.2)); lean = -.3 * front + .3 * j
                if row == 0: hw, _, u, *_ = ring(s); tooth(B, F_, (k * (.93 * hw - (.1 if tip else .16)), u + (.5 if tip else .2), -s), (k * out, -1, lean), L, w, .36, age)
                else: tooth(B, G, (k * (bone + .12 + .2 * (i == 5)), base + .3, -s), (k * out, 1, lean), L, w, .36, age)
    # ---- his pelican's pouch: two slack sheets and a strip along the bottom, pleated from the jaw down
    DROP = lambda s: loose * (1 if wide else np.clip((s - 1.2) / 3.5, 0, 1)) * np.interp(s, (-1.2, .2, 1.2, 2.6, 4, 5.4, 6.8, 8.2, 9.6, 11, 12.2), (.6, 1.7, 2.1, 2.45, 2.65, 2.55, 2.25, 1.75, 1.2, .65, 0))
    def pouch(P, d, ax):
        x, y, z = np.moveaxis(P, -1, 0); s = -z; v = (-3.2 - y) / np.maximum(DROP(s), .05); w = np.mod((y * .9 + 4 + .35 * np.sin(s * .8) + .25 * (smooth(x, y, z, 1.2, 5) - .5)) / (.42 + .02 * s), 1); fold = np.sin(w * math.pi)
        c = ramp(BARE if wide else C.PALE, np.clip((.16 if wide else .1) + .5 * fold + .34 * (smooth(x, y, z, 1.6, 8) - .5) + .16 * np.clip(v, 0, 1) - .3 * np.exp(-np.clip(v, 0, 9) / .14), .02, .99)); vein = (np.abs(np.mod(s + 1.5 * v + .5 * np.sin(y * 3), 2.6) - 1.3) < .07) & (v > .15) & (v < .8); c = np.where(vein[..., None], c * .68, c); c = np.where((v > .88)[..., None], c * 1.18, c); return put(c, (v > 1) | ((s < 4.2) & (not wide)), NOT)
    wd = lambda s: np.interp(s, (-1.2, 1, 5, 12.2), (1.2, 1.5, 1.35, .5))
    for k in (-1, 1):
        for s0, s1 in ((-1.2, 5), (5, 12.2)): facet(B, G, (k * wd(s0), -3, -s0), (k * wd(s0) * .8, -3.05 - 2.9 * loose, -s0), (k * wd(s1), -3, -s1), (k * wd(s1) * .8, -3.05 - 2.9 * loose, -s1), pouch, V3(0, -4, -(s0 + s1) / 2), 5, .02)
    for s0, s1 in ((-1, 1.6), (1.6, 6), (6, 9), (9, 11.8)): a_, b_ = [V3(.8 * wd(s), -3.15 - DROP(s), -s) for s in (s0, s1)]; m = V3(-1, 1, 1); facet(B, G, a_, a_ * m, b_, b_ * m, lambda P, d, ax: pouch(P * (1, 0, 1) + (0, 1, 0) * (P[..., 1:2] + .35 + .2 * np.abs(P[..., :1])), d, ax), V3(0, -3, -(s0 + s1) / 2), 5, .06)
# ---- the body: his posture, joints and measures. Every part is painted in its own axes
def hide(X, h, s, belly=-.36, size=1.6, bars=1.0, light=0, wet=True, half=4.2):
    """skin of the whole animal. X place in the part, h from -1 under to 1 above, s along it. Pale plates below, whole scales change sides at the edge, broken bars come down from the back"""
    x, y, z = np.moveaxis(X, -1, 0); to, hi, se = scale_(X, size, (0, 1, .2)); f_, hf, sf = scale_(X, size * .55, (0, 1, .2), 7); small = h < -.05; to, hi, se = np.where(small, f_, to), np.where(small, hf, hi), np.where(small, sf, se); cloud = smooth(x, y, z, 4.5, 3) - .5
    bar = np.clip(np.sin(s * .7 + 3.2 * cloud + .8 * h) * 2.4 - .7, 0, 1) * np.clip((h + .25) / .5, 0, 1) * bars; spot = smooth(x, y, z, 1.7, 21) - .5; T = .5 + .11 * to + .17 * hi + .24 * cloud + .3 * spot - .1 * np.clip(h, -1, 1) - .22 * bar + light
    wr = np.mod(s * 1.15 + 2.6 * smooth(x, y, z, 3, 17) + .5 * h, 1); fold_ = (wr < .15) * np.clip(1 - np.abs(h - .05) / .75, 0, 1); lift_ = ((wr >= .15) & (wr < .34)) * np.clip(1 - np.abs(h - .05) / .75, 0, 1)
    warm = np.clip((smooth(x, y, z, 5.5, 31) - .42) / .3, 0, 1)[..., None]; c = ramp(C.SLATE, np.clip(T, .02, .99)) * (1 + warm * (np.array((1.24, 1.04, .78)) - 1)) * (.7 + .3 * se)[..., None]; pl = np.mod((s + .35 * np.abs(x)) / 1.5, 1)
    p = ramp(C.PALE, np.clip(.6 + .1 * f_ + .34 * cloud + .22 * spot - .34 * np.clip((-h - .5) / .5, 0, 1) + .6 * light, .02, .99)) * np.where(pl < .16, .76, np.where(pl < .36, 1.06, 1))[..., None] * (.84 + .16 * sf)[..., None]
    low_ = np.clip((belly + .42 - h - .5 * cloud) / .5, 0, 1)[..., None] * .42; c = c * (1 - low_) + p * .8 * low_; c = put(c, h + .46 * to + .5 * spot + .25 * cloud < belly, p); c = c * (1 - .26 * fold_ + .1 * lift_)[..., None]
    for hr, step in ((.84, 2.3), (.56, 2.9), (.2, 3.7)) if belly > -1 else ():                       # rows of low studs, on the neck, the back and the tail
        n_ = np.floor((s + 1.3 * (hr < .7)) / step); d_ = np.hypot((h - hr - .06 * np.sin(n_ * 9)) * half, np.mod(s + 1.3 * (hr < .7), step) - step / 2) / ((.62 if hr > .8 else .5) + .14 * np.sin(n_ * 5)); d_ = np.where(h < .93, d_, np.hypot(np.abs(x) - 1.3, np.mod(s, 2.3) - 1.15) / .6 if hr > .8 else 9); c = np.where((d_ < 1)[..., None], c * .35 + .65 * ramp(C.DUST, np.clip(.45 + .3 * (h - hr) * half, .1, .8)), c); c = np.where(((d_ >= 1) & (d_ < 1.6))[..., None], c * .66, c)
    if wet: g = (hi > .3) & (h > .25) & (smooth(x, y, z, 2.2, 11) > .62); c = np.where(g[..., None], c * 1.18 + 9, c)
    return c
def tube(B, pts, widths, depths, n, size=1.6, folds=0, bars=1.0):
    """his flexible tube: two crossed boxes for each step, one frame carried along it"""
    P = [V3(*p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; path = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P[i - 1:i + 3]; path.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    path.append(P[-2]); k = np.linspace(0, 1, len(path)); kw = np.linspace(0, 1, len(widths)); W = np.interp(k, kw, widths); D_ = np.interp(k, kw, depths); up = V3(0, 1, 0); run = 0; ups = []; us = [unit(q - p) for p, q in zip(path, path[1:])]
    for i, (p, q) in enumerate(zip(path, path[1:])):
        u = us[i]; up = unit(up - u * (up @ u)); ups.append(up); L = float(np.linalg.norm(q - p)); w, d = (W[i] + W[i + 1]) / 2, (D_[i] + D_[i + 1]) / 2; Q = np.stack([np.cross(up, u), up, u], 1); bend = float((us[min(i + 1, len(us) - 1)] - us[max(i - 1, 0)]) @ up)
        def f(X, _, ax, run=run, w=w, d=d, bend=bend):
            h = X[..., 1] / (d / 2); s = run + X[..., 2]; Y = np.stack([X[..., 0], X[..., 1], s], -1); c = hide(Y, h, s, size=size, bars=bars)
            if folds:                        # skin gathers on the inner side of the curve
                inn = np.clip(h * np.sign(bend) + .55, 0, 1) * min(1, abs(bend) * 2.2) * folds; m = np.mod((s + .5 * np.sin(X[..., 1] * .9)) / 1.25, 1); c = c * np.where(m < .2, 1 - .5 * inn, np.where(m < .45, 1 + .14 * inn, 1))[..., None]
            return c * .9 if ax == 2 else c
        e = min(w, d) * .2; Fr = Frame(p, Q)
        for w_, d_, e_ in ((w * .44, d, e), (w * .8, d * .84, e * .7), (w, d * .54, e / 2)) if w > 10.4 else ((w * .72, d, e), (w, d * .72, e / 2)) if w > 3 else ((w, d, e),): block(B, Fr, (0, 0, L / 2), (w_, d_, L + 2 * e_), np.eye(3), f, 3.5)
        run += L
    return path, D_, ups + ups[-1:]
TRUNK = np.array([  # z, top, bottom, half width, height of the widest point: longer, lower and leaner than his, with a rest of his bear's hump
    (17, 36.4, 26.4, 5, 31.5), (4.5, 42.8, 24.2, 8, 33), (-3, 44.8, 24.6, 8.2, 34.4), (-10, 45, 25.8, 8.1, 35.6), (-16, 43.6, 28.2, 7.4, 36), (-20, 41.4, 31.6, 5.4, 35.8)])
PAINTED = np.array([  # the first trunk: its paint is laid on the new one by the same places; z, top, bottom, half width, height of the widest point: his bear's hump, his stork's hips
    (15, 35.6, 26, 4.4, 31), (4, 45.2, 23.6, 8.5, 33), (-1, 49.6, 24.4, 9.1, 35), (-6, 48.8, 26.2, 8.9, 37), (-10.6, 44.4, 28.4, 7.2, 37.4), (-14.5, 41, 31, 4.6, 36.4)])
def trunk(B):
    at_ = lambda z: [np.interp(-z, -TRUNK[:, 0], TRUNK[:, i]) for i in range(1, 5)]; W0 = Frame((0, 0, 0), np.eye(3))
    def f(P, d, ax):
        x, y, z = np.moveaxis(P, -1, 0); t, b, hw, wy = at_(z); h = np.where(y > wy, (y - wy) / (t - wy), (y - wy) / (wy - b)); q = np.abs(x); z = np.interp(-z, -TRUNK[:, 0], PAINTED[:, 0]); y = (y - b) / (t - b); y = np.interp(-z, -PAINTED[:, 0], PAINTED[:, 2]) * (1 - y) + np.interp(-z, -PAINTED[:, 0], PAINTED[:, 1]) * y; side = np.clip(q / hw * 1.5 - .5, 0, 1); bl = lambda cz, cy, a, c_: np.exp(-((z - cz) / a) ** 2 - ((y - cy) / c_) ** 2)
        lit = side * (.17 * bl(-6.5, 42, 4, 3.4) + .12 * bl(8.5, 35, 4, 3.4) - .3 * bl(-.5, 32, 2.6, 5) - .22 * bl(-10.5, 36, 2, 4) + .06 * np.sin(z * 1.5) * bl(2.5, 33, 5, 6)) + .1 * np.clip((y - 44) / 5, 0, 1) - .16 * np.exp(-(x / .8) ** 2) * (y > wy)
        c = hide(P, h * .9, 20 - z, belly=-.42, size=1.25, light=lit, half=8)
        for pts, w, k in ((((1.4, 38), (3.6, 33.5), (3.8, 28.5)), .2, .42), (((-.6, 36), (1, 31.5), (.9, 27.6)), .18, .36), (((4.4, 40), (6.4, 36.6), (6.6, 33)), .18, .32), (((-9.6, 42.5), (-8.2, 39), (-8.6, 34.6)), .2, .36)): c = np.where((q > hw * .55)[..., None], line(c, z, y, pts, w, k), c)
        for k, cz, cy in ((1, 7.6, 37.5), (-1, 8.6, 35.6), (1, -4.6, 40.6)):          # his old claw marks
            v = np.mod((z - cz) + .45 * (y - cy) + 1.8, 1.3); on = (np.sign(x) == k) & (np.abs(z - cz + .45 * (y - cy)) < 1.8) & (np.abs(y - cy) < 2.4 - .5 * np.abs(z - cz)); c = put(c, on & (v < .34), c * .45 + .55 * ramp(BARE, .7 + 0 * x)); c = np.where((on & (v > .34) & (v < .6))[..., None], c * .66, c)
        return c
    def pts(r_): z, t, b, hw, wy = r_; return [V3(.42 * hw, b, z), V3(.9 * hw, b + .3 * (wy - b), z), V3(hw, wy, z), V3(.76 * hw, wy + .52 * (t - wy), z), V3(.2 * hw, t, z)]
    m = V3(-1, 1, 1)
    for A_, B_ in zip(TRUNK, TRUNK[1:]):
        p, q = pts(A_), pts(B_); c = V3(0, (A_[4] + B_[4]) / 2, (A_[0] + B_[0]) / 2)
        for i in range(4): [facet(B, W0, p[i] * k, p[i + 1] * k, q[i] * k, q[i + 1] * k, f, c, 3.5, .24) for k in (V3(1, 1, 1), m)]
        facet(B, W0, p[0], p[0] * m, q[0], q[0] * m, f, c, 3.5, .24)
        facet(B, W0, p[4], p[4] * m, q[4], q[4] * m, f, c, 3.5, .24)
def axes(p, q, front):
    u = unit(V3(*q) - V3(*p)); fr = V3(*front); fr = unit(fr - u * (fr @ u)); return Frame(p, np.stack([np.cross(fr, u), fr, u], 1)), float(np.linalg.norm(V3(*q) - V3(*p)))
def limb_skin(L, w, d, k, scutes=0, start=0, end=0, size=1.25, lift=0, cord=0, knob=(), rays=0):
    """a = outwards, f = forwards. Broad plates down the front, wrinkles at the joints, shade behind and inside"""
    def g(X, _, ax):
        a, f, z = X[..., 0] / (w / 2), X[..., 1] / (d / 2), X[..., 2]; t = z / L; out = np.clip(a * k, -1, 1); lit = .1 * f + .1 * out - .12 * np.clip(-f - .3, 0, 1) + lift + .12 * np.exp(-((t - .02) / .16) ** 2) * (f > 0)
        c = hide(X, .35 + 0 * a, z, belly=-3, size=size, bars=.5, light=lit, wet=False)
        if scutes: m = np.mod((z + .3 * np.abs(X[..., 0])) / scutes, 1); on = (f > .42) & (np.abs(a) < .8); s_ = np.array((1.08, 1, .86)) * ramp(C.DUST, np.clip(.24 + .24 * np.sin(m * 3.14) + .2 * (lattice(np.stack([np.floor(z / scutes), 0 * z, 0 * z], -1), 3) - .5), .02, .99)); c = put(c, on, s_ * np.where(m < .18, .6, 1)[..., None])
        for j, on in ((start, t < .2), (end, t > .8)):
            if j: m = np.mod((z + .25 * np.sin(X[..., 1] * 1.4)) / .95, 1); c = np.where((on & (m < .24))[..., None], c * .6, np.where((on & (m < .5))[..., None], c * 1.13, c))
        side = np.abs(a) > .55
        if cord: win = np.clip((t - .12) / .3, 0, 1); c = c * (1 - .58 * win * side * np.exp(-((f + .25) / .17) ** 2) + .8 * win * np.exp(-((f + .78) / .26) ** 2) + .2 * win * side * np.exp(-((f - .25) / .3) ** 2))[..., None]          # the hollow before the tendon, the cord behind it, the edge of the shin
        for t0, f0, r_ in knob: q = np.hypot((z - t0 * L) / r_, (X[..., 1] - f0 * d / 2) / r_); c = np.where(side[..., None], c * (1 + .42 * np.exp(-(q / .75) ** 2) - .45 * np.exp(-((q - 1.25) / .24) ** 2))[..., None], c)          # the round end of a bone under the skin
        if cord: c = c * (1 + .3 * (f < -.9) * np.cos(a * 6.3) * np.clip(t / .3, 0, 1))[..., None]
        if rays: c = c * (1 - .42 * np.exp(-((np.abs(a) - .36) / .1) ** 2) * (f > .3) * np.clip((t - .15) / .2, 0, 1))[..., None]          # three long bones side by side
        return c * .7 if ax == 2 else c
    return g
def sinew(L, w, d):
    """the great tendon of the heel: long fibres, skin gathered where it takes the bone"""
    def g(X, _, ax): x, y, z = np.moveaxis(X, -1, 0); t = z / L; fib = smooth(x * 3, y * 3, z * .35, .8, 13) - .5; m = np.mod((z + .3 * np.abs(x)) / .9, 1); m_ = (.8 * np.clip(t / .4, 0, 1))[..., None]; c = (1 - m_) * hide(X, .35 + 0 * x, z, belly=-3, size=1.2, bars=.5, light=.06, wet=False) + m_ * ramp(C.DUST, np.clip(.47 + .5 * fib, .02, .99)); return np.where(((t > .7) & (m < .2))[..., None], c * .6, c) * (.94 if ax == 0 else 1)
    return g
def oar(B, pts, n=2):
    """a tail to swim with, as a crocodile's: muscle at the root, then deeper than wide, a low keel of scales above and a fold of skin below. Two boxes for each step: the meat, and a blade cut to one long outline"""
    P = [V3(*p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; path = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P[i - 1:i + 3]; path.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    path.append(P[-2]); run = np.r_[0, np.cumsum([np.linalg.norm(q - p) for p, q in zip(path, path[1:])])]; tot = run[-1]; up = V3(0, 1, 0); at = lambda s, j: np.interp(s / tot, OAR[:, 0], OAR[:, j])
    for i, (p, q) in enumerate(zip(path, path[1:])):
        L = float(np.linalg.norm(q - p)); u = (q - p) / L; up = unit(up - u * (up @ u)); Fr = Frame(p, np.stack([np.cross(up, u), up, u], 1)); s0, s1 = run[i], run[i + 1]; sm = (s0 + s1) / 2; top = max(at(s0, 3), at(s1, 3)) + .5; low = max(at(s0, 4), at(s1, 4)) + .1
        def f(X, _, ax, s0=s0, blade=False):
            x, y, z = np.moveaxis(X, -1, 0); s = s0 + z; T_, B_ = at(s, 3), at(s, 4); h = np.where(y > 0, y / T_, y / B_); c = hide(np.stack([x, y, s], -1), h, s + 3, belly=-.52, size=1.2, half=5)
            flat = np.clip((s / tot - .18) / .2, 0, 1); mid = np.exp(-((h - .02) / .07) ** 2) * flat; c = c * (1 - .3 * mid + .2 * np.exp(-((h - .2) / .09) ** 2) * flat)[..., None]; myo = np.mod((s + 2.4 * np.abs(h - .1)) / 3.1, 1); c = c * (1 - .2 * flat * (myo < .13) * (np.abs(h) < .72))[..., None]          # the groove along the flank and the chevrons of the swimming muscle
            keel = (h > .74) & (s / tot > .1); ph = np.mod(s / 2.3, 1); kc = ramp(C.DUST, np.clip(.2 + .5 * (h - .74) / .26 + .22 * (ph - .5) + .2 * (smooth(x, y, s, .7, 5) - .5), .02, .99)); c = np.where((keel & (ph < .14))[..., None], c * .45, np.where(keel[..., None], c * .45 + kc * .55, c)); c = np.where((np.abs(h - .74) < .03)[..., None] & keel[..., None], c * .6, c)
            if blade: c = put(c, (y > T_ + .42 * ph * np.clip(s / tot * 5, 0, 1)) | (y < -B_), NOT)
            return c * .85 if ax == 2 else c
        w, d = at(sm, 1), at(sm, 2); e = w * .16; block(B, Fr, (0, 0, L / 2), (w, d, L + 2 * e), np.eye(3), f, 3.5); block(B, Fr, (0, (top - low) / 2, L / 2), (at(sm, 5), top + low, L + 1), np.eye(3), lambda X, d_, ax, f=f: f(X, d_, ax, blade=True), 4)
OAR = np.array([  # along the tail; the meat: width, depth; the blade: how far up, how far down, thickness
    (0, 12, 12.6, 6.9, 6.7, 6), (.2, 9.6, 11, 6.4, 5.7, 4.2), (.4, 7, 8.6, 5.7, 4.5, 2.6), (.6, 4.9, 6.2, 4.7, 3.3, 1.7), (.78, 3.2, 4.2, 3.6, 2.2, 1.2), (.92, 2, 2.4, 2.2, 1.2, .9), (1, 1, 1.1, .9, .5, .7)])
def meat(B, p, q, front, rings, k, **kw):
    """a limb with muscle: six flat faces for each step"""
    Fr, L = axes(p, q, front); w, d = max(r_[1] for r_ in rings), max(r_[2] for r_ in rings); f = limb_skin(L, w, d, k, **kw); hexa = lambda t, w, d, o=0: [V3(x * w, y * d + o, t * L) for x, y in ((.5, 0), (.29, .5), (-.29, .5), (-.5, 0), (-.29, -.5), (.29, -.5))]
    for A_, B_ in zip(rings, rings[1:]):
        P_, Q_ = hexa(*A_), hexa(*B_); c = V3(0, 0, (A_[0] + B_[0]) / 2 * L); [facet(B, Fr, P_[i], P_[(i + 1) % 6], Q_[i], Q_[(i + 1) % 6], f, c, 3.5, .24) for i in range(6)]
def rod(B, p, q, front, w, d, k, cross=True, res=3.5, **kw):
    Fr, L = axes(p, q, front); f = limb_skin(L, w, d, k, **kw)
    for w_, d_, e in (((w * .72, d, .3), (w, d * .72, .15)) if cross else ((w, d, .2),)): block(B, Fr, (0, 0, L / 2), (w_, d_, L + 2 * e), np.eye(3), f, res)
def claw(B, pts, ws, ds, front, sheath=.3):
    """one curved horn over all its pieces: skin folded over the root, a dark core, growth lines, a groove down each side, a pale worn point"""
    pts = [V3(*p) for p in pts]; Ls = [float(np.linalg.norm(b - a)) for a, b in zip(pts, pts[1:])]; tot = sum(Ls); run = 0
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        Fr, L = axes(p, q, front); w, d = ws[i], ds[i]
        def f(X, _, ax, run=run, w=w, d=d):
            t = (run + X[..., 2]) / tot; a, e = X[..., 0] / (w / 2), X[..., 1] / (d / 2); n_ = smooth(X[..., 0], X[..., 1], run + X[..., 2], .8, 5) - .5; long = smooth(X[..., 0] * 2.5, X[..., 1] * 2.5, (run + X[..., 2]) * .4, 1, 9) - .5
            c = ramp(CLAW, np.clip(.14 + .66 * t ** 1.4 + .2 * long + .1 * n_ + .1 * (e > .5) - .1 * (e < -.6), .02, .99)); ring_ = np.mod((run + X[..., 2] + .4 * e) / 1.5, 1) < .12; c = np.where((ring_ & (t < .6))[..., None], c * .78, c)
            if ax == 0: c = np.where((np.abs(e + .1) < .14)[..., None], c * .62, c); c = np.where(((e < -.24) & (e > -.42))[..., None], c * 1.2, c)
            worn = t > .86 + .12 * n_; c = put(c, worn, ramp(CLAW, np.clip(.9 + .3 * long, 0, .99))); cut = sheath + .1 * n_ + .06 * e; m = np.mod((run + X[..., 2] + .3 * e) / .85, 1); sk = ramp(C.DUST, np.clip(.4 + .3 * np.sin(m * 3.14) + .2 * n_, .02, .99)) * np.where(m < .2, .6, 1)[..., None]; c = np.where((np.abs(t - cut) < .025)[..., None], c * .4, c); return put(c, t < cut - .02, sk)
        block(B, Fr, (0, 0, L / 2), (w, d, L + .5), np.eye(3), f, 5); run += L
THIGH, SHIN, FOOT, UPPER_ARM, FORE = 15.3, 14.9, 9.45, 13.1, 13.2
def bend(p, q, a, b, pole):
    """the joint between two bones of fixed length; when the end is out of reach it comes back to where the bones get"""
    p, q, pole = V3(*p), V3(*q), V3(*pole); v = q - p; L = float(np.linalg.norm(v)); u = v / L; L = min(max(L, abs(a - b) + .3), (a + b) * .99); q = p + u * L; c = (a * a + L * L - b * b) / (2 * a * L); o = unit(pole - u * (pole @ u)); return p + u * a * c + o * a * math.sqrt(max(0, 1 - c * c)), q
def leg_at(k, foot=None, tilt=32, pole=(.25, .1, -1)):
    """hip, knee, hock, foot. The foot is asked for, the bones follow; tilt is how far back the long foot leans"""
    hip = V3(k * 5, 31.5, 8); foot = V3(k * 7.6, 1.5, 1.5) if foot is None else V3(*foot); a = math.radians(tilt); hock = foot + FOOT * V3(0, math.cos(a), math.sin(a)); knee, h2 = bend(hip, hock, THIGH, SHIN, (k * pole[0], *pole[1:])); return hip, knee, h2, foot + (h2 - hock)
def arm_at(k, wrist, hand=(0, -4, -2.6), out=.55):
    sh = V3(k * 6, 36, -13); el, wr = bend(sh, wrist, UPPER_ARM, FORE, (k * out, -.8, .45)); return sh, el, wr, wr + V3(*hand)
SH = V3(0, -1.4, -7.4)
def his_arms(k, arms):
    if arms == "folded": p = (k * 6, 37.5, -5.4), (k * 9, 25.5, -1), (k * 5.2, 28.5, -13), (k * 4.6, 24.5, -15.5)
    elif arms == "strike": p = (k * 6, 37, -7.4), (k * 9.4, 27, -9), (k * 7, 25, -21), (k * 6.6, 21, -23.5)
    else: p = (k * 6, 38, -5), (k * 14.5, 34, -10), (k * 15, 43, -20), (k * 14, 43, -24.5)
    p = [V3(*q) + SH for q in p]
    if arms != "rage": p[3] = p[2] + hand_(k, p[2], p[3]) @ (p[3] - p[2])
    return p
def hand_(k, wr, hd):
    """hands at rest: palms facing each other, in line with the forearm, thumb on top, fingers closing inwards. A hunting dinosaur could not turn them down (Senter and Sullivan 2019). With its elbows out, as he drew them, the palms look in and a little down, so the great claws hang free and do not cross. It is one turn of the whole hand about the wrist"""
    frame = lambda a, back: (lambda a, m: np.stack([a, m, np.cross(a, m)], 1))(unit(a), unit(back - unit(a) * (back @ unit(a)))); return frame(V3(k * .26, -.3, -1), V3(-k, -1.05, 0)) @ frame(hd - wr, V3(0, 0, 1)).T
TAIL = [(0, 31.4, 12), (0, 30.6, 24), (0, 27.4, 37), (0, 25.2, 50), (0, 25.4, 64), (0, 27.6, 79)]
def creature(neck, head_at, aim=(-32, 0, 0), jaw=7.0, rage=False, arms="folded", legs=None, tail=None):
    """arms: one of his poses, or {side: four points}; legs: {side: (foot, tilt)}"""
    B = Beast(); trunk(B); path, D_, ups = tube(B, neck, [13, 14, 12, 10.2, 8.6, 6.6], [14.6, 14.6, 13.4, 11.2, 9.4, 7.2], 4, size=1.1, folds=1); free = isinstance(arms, dict); up_claw = free or arms == "rage"
    oar(B, tail or TAIL)
    for k in (-1, 1):
        leg_ = legs[k] if legs else (); hip, knee, hock, foot = leg_at(k, *leg_[:3]); turn_ = rot(leg_[3] if len(leg_) > 3 else 0, 0, 0); fwd = (0, .2, -1); mix_ = lambda a, b, s: a + (b - a) * s
        meat(B, hip, knee, fwd, ((-.14, 8, 13.4), (.32, 10.4, 16), (1.02, 6.6, 8.8)), k, end=1, size=1.5, lift=.03); u_ = unit(unit(knee - hip) + unit(knee - hock)); rod(B, knee + u_ * .8 - unit(hock - hip) * 2.2, knee + u_ * .8 + unit(hock - hip) * 2.2, fwd, 5.8, 5, k, False, scutes=1.1, lift=.12)
        shin = unit(hock - knee); back = -unit(V3(*fwd) - shin * (V3(*fwd) @ shin)); meat(B, knee, hock, fwd, ((-.04, 6.2, 8), (.28, 7, 9.8), (1.02, 4.2, 4.6)), k, start=1, scutes=1.2, lift=.05, cord=1)
        heel = hock + back * 2.3; T0 = mix_(knee, hock, .42) + back * 3.7; Fr, L_ = axes(T0, heel + shin * .8, fwd); block(B, Fr, (0, 0, L_ / 2), (1.9, 1.7, L_ + .4), np.eye(3), sinew(L_, 1.9, 1.7), 5)          # the tendon, free of the shin above the heel
        rod(B, mix_(knee, hock, .9) + back * .4, mix_(hock, foot, .2) + back * .4, fwd, 5, 5.7, k, True, 5, start=1, end=1, lift=.08, knob=((.5, .1, 1.4),)); rod(B, hock, foot, fwd, 4.2, 4.2, k, False, 5, scutes=.95, size=.9, lift=.08, cord=1, rays=1, knob=((.93, .1, 1.1),))
        out_ = lambda x, y, z: V3(*foot) + turn_ @ V3(x, y, z); flat_ = turn_ @ V3(0, 1, 0)
        for dx, L in ((-3.5, 7.4), (0, 9.4), (3.5, 7.1)):
            a, b = out_(dx * .5, -.05, -.6), out_(dx, -.4, -L * .72); rod(B, V3(*foot) + (0, .3, .2), a, flat_, 2.9, 2.8, k, False, 5, scutes=.8, size=.8, lift=.08); rod(B, a, b, flat_, 2.5, 2.2, k, False, 5, scutes=.8, size=.8, lift=.08, knob=((.55, 0, .8),)); claw(B, (b, b + turn_ @ V3(dx * .12, -.35, -1.4), b + turn_ @ V3(dx * .16, -1, -2.7)), (1.4, .85), (1.5, .95), flat_, .16)
        up_ = unit(hock - foot); beh = -unit(V3(*fwd) - up_ * (V3(*fwd) @ up_)); h0 = foot + up_ * 3 + V3(-k * 1.5, 0, 0) + beh * 1.2; h1 = h0 + V3(-k * .9, 0, 0) + up_ * .7 + beh * 2.9; rod(B, h0, h1, (0, 1, 0), 2, 1.9, k, False, 5, scutes=.8, size=.8, lift=.12); claw(B, (h1 - (h1 - h0) * .1, h1 - up_ * .9 + beh * 1.9), (1.1,), (1.25,), (0, 1, 0), .2)          # the first toe, behind and above the ground
        sh, el, wr, hd = arms[k][:4] if free else his_arms(k, arms); fist = arms[k][4] if free and len(arms[k]) > 4 else 0.0; q_ = lambda o, c: V3(*o) * (1 - fist) + V3(*c) * fist; T_ = lambda v: V3(*v)          # the hand shut: it bears on the back of its fingers, the claws folded in
        if not up_claw: raw = {'folded': ((k * 5.2, 28.5, -13), (k * 4.6, 24.5, -15.5)), 'strike': ((k * 7, 25, -21), (k * 6.6, 21, -23.5))}[arms]; Z_ = hand_(k, V3(*raw[0]), V3(*raw[1])); T_ = lambda v: Z_ @ V3(*v)
        front = (0, 0, -1) if not up_claw else (0, 1, -.4); meat(B, sh, el, front, ((-.1, 5.2, 6.4), (.36, 6.8, 8.6), (1.03, 4.2, 4.8)), k, end=1, size=1.4); rod(B, el, mix_(el, wr, .58), (0, 1, -.3), 4.5, 5, k, False, start=1); rod(B, mix_(el, wr, .4), wr, (0, 1, -.3), 3.9, 4.4, k, end=1); rod(B, wr, hd, T_((0, .3, -1)), 4.2, 3.1, k, scutes=.95, size=1)
        for dx in (-.2, 1.5): a = V3(*hd) + T_(q_((k * dx, -1.8, -1.2), (k * dx, -.8, 1.5))); b = a + T_(q_((k * .3, -2.8, -.2), (0, 1.3, 2.4))); rod(B, hd, a, T_((0, 0, -1)), 1.2, 1.3, k, False, 5, scutes=.8, size=.8); rod(B, a, b, T_((0, 0, -1)), 1, 1.05, k, False, 5, scutes=.8, size=.8); claw(B, (b + T_(q_((0, .3, 0), (0, 0, -.2))), b + T_(q_((0, -1.1, .4), (0, 1.4, .3))), b + T_(q_((0, -2.1, 1.4), (0, 2.5, -.5)))), (.75, .5), (.9, .6), T_((0, 0, -1)), .16)
        r_ = V3(*hd) + T_((-k * 1.6, -.2, -.4)); cur = ((0, 0, 0), (0, -2.7, -3.2), (0, -6.2, -4.5), (0, -9.4, -3.8), (0, -11.8, -1.8), (0, -13, 1.2)) if not up_claw else [q_(o, c) for o, c in zip(((0, 0, 0), (0, 1.6, -3.8), (0, 1.3, -7.6), (0, -.8, -10.6), (0, -3.8, -12.1), (0, -7, -11.8)), ((0, 0, 0), (0, .5, 3.7), (0, 2.6, 6.9), (0, 5.7, 9), (0, 9, 9.7), (0, 12.1, 8.9)))]; ws_, ds_ = (2.1, 1.75, 1.4, 1.05, .65), (3.7, 3.2, 2.6, 1.8, .95); claw(B, [r_ + T_(c) for c in cur], *((ds_, ws_, (1, 0, 0)) if fist > .5 else (ws_, ds_, T_((0, 0, -1)) if not up_claw else (0, 1, 0))), .27)
    head(B, V3(*head_at), aim, jaw, rage, path[-1]); return B
# neck, place of the head, its turn, jaw. The same folded S, pulled further in over the chest
NECKS = dict(calm=([(0, 37, -14), (0, 37.4, -21.2), (0, 44, -21), (0, 51, -15.4), (0, 58, -17.4), (0, 60.8, -24)], (0, 60.4, -27.4), (-62, 0, 0), 0), gaze=([(0, 37, -14), (0, 34.5, -22.5), (0, 40.6, -24.6), (0, 47.4, -23.2), (0, 53.8, -26.4), (0, 55.6, -32.6)], (0, 55, -35.3), (-74, 0, 0), 0),
    stare=([(0, 37, -14), (0, 37.4, -21.4), (0, 44, -21.8), (1.2, 50.8, -17.6), (2.6, 57.4, -21.8), (3.4, 60, -29.4)], (3.6, 59.8, -33.4), (-62, 78, 6), 0), snap=([(0, 36, -15), (0, 34.6, -23.4), (0, 32.4, -31), (0, 30.4, -39.8), (0, 29, -46.6), (0, 28, -52.4)], (0, 28, -54.6), (4, 0, 0), 38),
    berserk=([(0, 37, -14), (0, 40.5, -21.6), (0, 48, -23), (-1, 56, -18), (-1.5, 62.8, -17.4), (-1, 66.4, -22)], (-1, 66.4, -24.2), (30, 8, -14), 66))
def ours(pose):
    n, h, a, j = NECKS["stare" if pose == "left" else pose]; m = V3(-1 if pose == "left" else 1, 1, 1); return creature([tuple(V3(*p) * m) for p in n], tuple(V3(*h) * m), (a[0], a[1] * m[0], a[2] * m[0]), j, pose == "berserk", {"snap": "strike", "berserk": "rage"}.get(pose, "folded"))
# ---- drawing: his model gives scale and place, ours is drawn with the same
HIS_CREATURE = C.creature
POSES = dict(calm=C.calm, gaze=C.gaze, stare=C.stare, left=C.stare, snap=C.snap, berserk=C.berserk)
def made(who, pose, eye=None, coat="blue"):
    mine_ = who == "ours"; C.EYE_STYLE = eye or (MOOD[pose] if mine_ else "hooded"); C.EYE = EYES[C.EYE_STYLE]; C.head = head if mine_ else HIS_HEAD; C.creature = creature if mine_ else HIS_CREATURE; wear(coat)
    try: return ours(pose) if mine_ else POSES[pose]()
    finally: C.head = HIS_HEAD; C.creature = HIS_CREATURE
def parts(B, near): it = D.items(B.m, {}); return [i for n, i in zip(B.m.b, it) if int(n[1:]) > B.first] if near else it
def camera(items, yaw, pitch, W, H, pad=.05):
    V = rot(pitch, 0, 0) @ rot(0, yaw, 0); p = np.array([V @ (R @ (c[0] + c[1] * A(i, j, l)) + t) for R, t, cs in items for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1)])[:, :2]; lo, hi = p.min(0), p.max(0); s = min(W * (1 - 2 * pad) / (hi[0] - lo[0]), H * (1 - 2 * pad) / (hi[1] - lo[1])); c = (lo + hi) / 2; return s, W / 2 - c[0] * s, H / 2 + c[1] * s
def one(j):
    who, pose, near, yaw, pitch, W, H, eye, *coat = j; s, x, y = camera(parts(made("his", pose, eye), near), yaw, pitch, W, H, .2) if near and who == "his" else camera(parts(made("ours", pose, eye), near), yaw, pitch, W, H) if near else camera(parts(made("his", pose, eye), near) + parts(made("ours", pose, eye), near), yaw, pitch, W, H); return kit.shot(parts(made(who, pose, eye, *coat), near), yaw, pitch, s, x, y, W, H, sky=(150, 160, 160)).convert("RGB")
def many(J):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(12) as p: return list(p.map(one, J))
def label(im, text):
    d = ImageDraw.Draw(im); f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 30); w = d.textlength(text, font=f); d.rectangle((0, 0, w + 24, 46), fill=(24, 24, 26)); d.text((12, 6), text, fill=(238, 238, 232), font=f); return im
def head_sheet(out):
    W, H, g = 620, 740, 8; n = len(VIEWS); full = (("gaze", 180, "De frente no enseña los ojos"), ("stare", 180, "Te clava un ojo..."), ("left", 180, "...y cambia de lado"), ("calm", 148, "Tranquilo, boca cerrada"), ("berserk", 138, "Furia"))
    J = [(w, p, True, y, t, W, H, None) for w in ("his", "ours") for p, y, t in VIEWS] + [("ours", p, False, y, -4, W, H, None) for p, y, _ in full] + [("ours", "calm", False, 148, -4, W, H, None, c) for c in ("river", "mud")] + [("ours", p, True, y, t, W, H, None, c) for p, y, t, c in (("stare", 180, 0, "river"), ("stare", 180, 0, "mud"), ("berserk", 138, -4, "river"))]
    L = many(J); o = Image.new("RGB", (n * W + (n - 1) * g, 4 * H + 3 * g), (24, 24, 26)); names = ["ANTES: la suya"] + [""] * 4 + ["AHORA", "Fijo en ti: punta de aguja", "En reposo: ojo hueco", "", "Furia: ojo en blanco"] + [q[2] for q in full] + ["Variante: río", "Variante: barro", "Río", "Barro", "Río, furia"]
    for i, im in enumerate(L): o.paste(label(im, names[i]) if names[i] else im, (i % n * (W + g), i // n * (H + g)))
    o.save(out)
def body_sheet(out):
    W, H, g = 900, 800, 8; full = (("calm", 90, 0), ("calm", 148, -4), ("stare", 180, -4), ("berserk", 138, -4)); near = (("calm", 120, 0, "En reposo: pupila abierta"), ("stare", 180, 0, "Te fija: se cierra a una aguja"), ("berserk", 90, 0, "Furia: en blanco"), ("snap", 90, 0, "Ataque"))
    J = [(w, p, False, y, t, W, H, None) for w in ("his", "ours") for p, y, t in full] + [("ours", p, p != "snap", y, t, W, H, None) for p, y, t, _ in near] + [("ours", "calm", False, 148, -4, W, H, None, "river"), ("ours", "calm", False, 148, -4, W, H, None, "mud"), ("ours", "stare", False, 180, -4, W, H, None, "river"), ("ours", "berserk", False, 138, -4, W, H, None, "mud")]
    L = many(J); names = ["ANTES: la suya", "", "", "", "AHORA", "", "Te mira", "Furia"] + [q[3] for q in near] + ["Variante: río", "Variante: barro", "Río, te mira", "Barro, furia"]; o = Image.new("RGB", (4 * W + 3 * g, 4 * H + 3 * g), (24, 24, 26))
    for i, im in enumerate(L): o.paste(label(im, names[i]) if names[i] else im, (i % 4 * (W + g), i // 4 * (H + g)))
    o.save(out)
def same(near=True):
    """how much of the outline is still his: pixels in both, over pixels in either"""
    J = [(w, p, near, y, t, 620, 740, None) for p, y, t in VIEWS for w in ("his", "ours")]; m = [np.abs(np.asarray(i).astype(int) - (150, 160, 160)).max(-1) > 3 for i in many(J)]; [print(v, round(float((a & b).sum() / (a | b).sum()), 3)) for v, a, b in zip(VIEWS, m[::2], m[1::2])]
VIEWS = (("gaze", 180, 0), ("stare", 180, 0), ("calm", 90, 0), ("calm", 148, -8), ("berserk", 90, 0))
if __name__ == "__main__":
    a = sys.argv[1]
    if a == "count":
        for who in ("his", "ours"): B = made(who, "calm"); cs = [c for q in B.m.b.values() for c in q[2]]; hd = [c for n, q in B.m.b.items() if int(n[1:]) > B.first for c in q[2]]; tx = lambda L: sum(int(np.sum(~np.isnan(f[4][..., 0]))) for c in L for f in D.faces(c).values()); print(who, len(cs), "boxes,", len(hd), "in the head;", tx(cs), "texels,", tx(hd), "in the head")
    if a == "try": ims = many([(w, p, True, y, t, 620, 760, None) for w in ("his", "ours") for p, y, t in VIEWS]); kit.sheet(ims, len(VIEWS), sys.argv[2])
    if a == "head": head_sheet(sys.argv[2])
    if a == "same": same()
    if a == "whole":
        VS = (("calm", 90, 0), ("calm", 148, -4), ("stare", 180, -4), ("calm", 30, 8), ("snap", 90, 0), ("berserk", 138, -4)); kit.sheet(many([(w, p, False, y, t, 900, 800, None) for w in (("his", "ours") if len(sys.argv) < 4 else (sys.argv[3],)) for p, y, t in VS]), 3, sys.argv[2])
    if a == "big": one((sys.argv[2], sys.argv[3], False, int(sys.argv[4]), int(sys.argv[5]), 2000, 1700, None, *sys.argv[7:])).save(sys.argv[6])
    if a == "body": body_sheet(sys.argv[2])
    if a == "look": one((sys.argv[2], sys.argv[3], True, int(sys.argv[4]), int(sys.argv[5]), 1100, 1300, sys.argv[7] if len(sys.argv) > 7 else None)).save(sys.argv[6])
