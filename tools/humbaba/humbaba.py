"""Humbaba, phase 1, a drawing only: not in the pack. python3 humbaba.py writes pictures/.
Every part is built three deep on the same joint: bone inside flesh inside skin, so phases 2 and 3 fit inside phase 1
and one part can be broken open while the rest stays whole."""
import sys, math
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[0] / "remodel"))
from paint import *
SKINP = hexs("5e5349", "776b5e", "918474", "aa9d8a", "c2b6a1", "d5cab6"); DARK = hexs("150d0c", "231514", "331d1b")
FLESH = hexs("3d0c10", "5c1218", "7c1b20", "99282a", "b23a36"); GUT = hexs("5a2a2e", "7d3c40", "a15a58", "bd7b72", "d39d8d")
BONEP = hexs("6e6047", "948364", "b8a783", "d6c8a4", "ebe0c2"); HORNP = hexs("171210", "2b221c", "43362a", "5f4e3b", "877158"); HAIR = hexs("3b3733", "5d5851", "857e73", "aaa293")
def smooth(x, y, z, k, seed=0):
    """soft noise, 0..1, with features k units wide"""
    X, Y, Z_ = x / k, y / k, z / k; i, j, l = np.floor(X), np.floor(Y), np.floor(Z_); u, v, w = X - i, Y - j, Z_ - l; u, v, w = (t * t * (3 - 2 * t) for t in (u, v, w))
    h = lambda a, b, c: np.mod(np.sin((i + a) * 127.1 + (j + b) * 311.7 + (l + c) * 74.7 + seed * 19.19) * 43758.5453, 1)
    mix = lambda p, q, t: p + (q - p) * t
    return mix(mix(mix(h(0, 0, 0), h(1, 0, 0), u), mix(h(0, 1, 0), h(1, 1, 0), u), v), mix(mix(h(0, 0, 1), h(1, 0, 1), u), mix(h(0, 1, 1), h(1, 1, 1), u), v), w)
def skin_paint(base=.6, ribs=False, grime=True):
    def f(x, y, z):
        t = base + (smooth(x, y, z, 5.5) - .5) * .34 + (smooth(x, y, z, 1.7, 1) - .5) * .2 + (noise(x, y, z, 2) - .5) * .02 + .004 * (y - 34) - .2 * np.clip((smooth(x, y, z, 3.2, 12) - .55) * 3, 0, 1)
        if ribs:
            on = (y > 34.5) & (y < 45.5) & (np.abs(x) > 1.1); q = np.mod((y - np.abs(x) * .28 + z * .42) / 2.05, 1)
            t = t + np.where(on, np.where(q < .34, -.42, np.where(q < .66, .18, -.02)), 0)
        c = ramp(SKINP, np.clip(t, 0, .99)); mixc = lambda c, col, m: c * (1 - m[..., None]) + np.array(col, float) * m[..., None]
        c = mixc(c, (112, 92, 104), np.clip((smooth(x, y, z, 4, 2) - .62) * 3, 0, .55))                       # old bruises
        c = mixc(c, (96, 104, 112), np.where(np.abs(smooth(x, y, z, 3.6, 3) - .5) < .016, .38, 0))             # veins under thin skin
        c = np.clip(c * np.where(np.abs(smooth(x, y * 2.6, z, 2.2, 4) - .5) < .03, .74, 1)[..., None], 0, 255)  # creases
        if grime:
            g = np.clip((17 - y) / 12, 0, 1) * (.45 + .55 * smooth(x, y, z, 1.6, 5)); c = mixc(c, (58, 42, 34), np.clip(g, 0, .8))
            g = np.clip((smooth(x, y * .45, z, 1.3, 6) - .52) * 3.2, 0, .75) * ((y < 19) & (z < -8)); c = mixc(c, (86, 18, 16), g)   # dried blood on the hands
        return c
    return Paint(f, 2.5)
def mottled(R, base=.55, blot=.5, k=2.6, lines=0.0, res=2.5):
    def f(x, y, z):
        t = base + (smooth(x, y, z, k) - .5) * blot * 1.4 + (noise(x, y, z, 2) - .5) * .1; c = ramp(R, np.clip(t, 0, .99))
        return np.clip(c * np.where((lines > 0) & (np.abs(smooth(x, y, z, 1.4, 8) - .5) < .035), 1 - lines, 1)[..., None], 0, 255)
    return Paint(f, res)
def ringed(R, base, every, k_axis=1, gloss=False):
    def f(x, y, z):
        q = np.mod((y + .35 * z + .2 * x) / every, 1); t = base + (smooth(x, y, z, 1.3, 9) - .5) * .35 + np.where(q < .24, -.3, np.where(q < .5, .2, 0))
        c = ramp(R, np.clip(t, 0, .99))
        if gloss: c = np.where(((smooth(x, y, z, .7, 11) > .73) & (q > .4))[..., None], np.clip(c * 1.18 + 28, 0, 255), c)
        return c
    return Paint(f, 3)
skin, skin_hi, skin_lo, gore = skin_paint(.6), skin_paint(.76), skin_paint(.4), skin_paint(.56)
chest_skin = skin_paint(.6, True)
flesh, bone_, dark = mottled(FLESH, .55, .5, 1.6, .35), mottled(BONEP, .62, .35, 1.8, .25), mottled(DARK, .5)
gut, gut_d, horn_ = ringed(GUT, .62, .95, gloss=True), ringed(GUT, .34, .95, gloss=True), ringed(HORNP, .5, 1.5)
def strands(tone, seed, torn=.3):
    """a ragged hanging sheet: hair or loose skin, with holes"""
    def f(x, y, z):
        c = ramp(tone, np.clip(.3 + .6 * smooth(x * 3, y * .5, z * 3, 1.6, seed) + (noise(x, y, z, 2) - .5) * .2, 0, .99))
        return put(c, smooth(x * 2.4, y * .55, z * 2.4, 1.1, seed + 3) < torn, NOT)
    return Paint(f, 2.5)
m = {k: M(k, 2) for k in ("skin", "flesh", "bone")}; n_ = [0]
def seg(layer, part, p, q, w, d, mat, round_=False):
    """a box from p to q; round_ adds a second one crossed with it, so the corners are cut"""
    p, q = np.array(p, float), np.array(q, float); v = q - p; L = float(np.linalg.norm(v)); u = v / L
    turn = (math.degrees(math.asin(float(np.clip(-u[2], -1, 1)))), 0, math.degrees(math.atan2(u[0], -u[1]))); n_[0] += 1
    Q = rot(*turn)
    def world(x, y, z):
        L_ = np.stack(np.broadcast_arrays(x, y, z), -1) - p; W = L_ @ Q.T + p; return mat(W[..., 0], W[..., 1], W[..., 2])
    g = Paint(world, getattr(mat, "res", 2))
    def cube_(w_, d_, e): return [A(p[0] - w_ / 2, p[1] - L - e, p[2] - d_ / 2), A(w_, L + 2 * e, d_), g, {}]
    cubes = [cube_(w, d * .68, .22), cube_(w * .68, d, .1)] if round_ else [cube_(w, d, .25)]
    m[layer].bone(f"{part}.{n_[0]}", None, tuple(p), cubes, turn)
def limb3(part, p, q, w, d=None, mat=None, profile=None, bend=(0, 0, 0)):
    """a limb in slices: `profile` is the width along it, so muscle swells and joints pinch"""
    d = d or w; mat = mat or skin; p, q = np.array(p, float), np.array(q, float); prof = profile or (1.0, 1.22, .98, .78, .9)
    pts = [p + (q - p) * t + np.array(bend, float) * math.sin(math.pi * t) for t in np.linspace(0, 1, len(prof) + 1)]
    for i, k in enumerate(prof):
        seg("skin", part, pts[i], pts[i + 1], w * k, d * k, mat, True)
        if i % 2 == 0:
            j = min(i + 2, len(prof)); seg("flesh", part, pts[i], pts[j], w * k * .68, d * k * .68, flesh)
    seg("bone", part, p, q, max(.9, w * .34), max(.9, d * .34), bone_)
def loft(part, rings, mat):
    """a body through rings of (middle, width, depth)"""
    for (c0, w0, d0), (c1, w1, d1) in zip(rings, rings[1:]):
        c0, c1 = np.array(c0, float), np.array(c1, float); mid = (c0 + c1) / 2; w, d = (w0 + w1) / 2, (d0 + d1) / 2
        seg("skin", part, c0, mid, (w0 + w) / 2, (d0 + d) / 2, mat, True); seg("skin", part, mid, c1, (w1 + w) / 2, (d1 + d) / 2, mat, True)
        seg("flesh", part, c0, c1, w * .7, d * .7, flesh)
    for (c0, *_), (c1, *_) in zip(rings, rings[1:]): seg("bone", part, c0, c1, 1.7, 1.7, bone_)
def knob(part, c, s, mat=None):
    """a joint, round on three sides"""
    c = np.array(c, float); mat = mat or skin_hi
    for k, h in ((1, .5), (.66, .96), (.82, .74)): seg("skin", part, c + (0, s * h / 2, 0), c - (0, s * h / 2, 0), s * k * .92, s * k * .92, mat, True)
    for layer, k, mt in (("flesh", .66, flesh), ("bone", .46, bone_)): seg(layer, part, c + (0, s * k / 2, 0), c - (0, s * k / 2, 0), s * k, s * k, mt)
def chain(layers, part, pts, w0, w1, mat, knots=False):
    n = len(pts) - 1
    for i in range(n):
        w = w0 + (w1 - w0) * (i + .5) / n
        for layer in layers: seg(layer, part, pts[i], pts[i + 1], w * (1.18 if knots and i % 2 else 1), w * (1.18 if knots and i % 2 else 1), mat)
# one starved trunk: wide hip bones, a waist the hands could close round, a deep rib cage, a hump
loft("pelvis", [((0, 24, 4), 6.5, 4.5), ((0, 26.5, 4.6), 9.4, 5.6), ((0, 29.5, 5.4), 6.4, 4.2)], skin)
loft("waist", [((0, 29.5, 5.4), 5.8, 4), ((0, 32.5, 6.2), 4.2, 3.2), ((0, 36, 5.6), 6, 4)], skin_lo)
loft("chest", [((0, 35.5, 5.4), 8.4, 6.4), ((0, 39, 4.4), 11.4, 8.4), ((0, 43, 2.6), 12.4, 8.2), ((0, 45.6, -.5), 11, 6.6)], chest_skin)
loft("hump", [((0, 45, 2), 9, 5.5), ((0, 46.6, -2), 8, 5), ((0, 45.4, -5.5), 6, 4.4)], skin)
loft("neck", [((0, 45, -4), 4.6, 4.6), ((0, 44.6, -8), 3.6, 3.8), ((0, 42.8, -11.5), 4.4, 4.4)], skin_lo)
for s_ in (-1, 1):
    seg("skin", "neck", (s_ * 2.4, 45.2, -2.5), (s_ * 1.4, 39.8, -12.5), .9, .9, skin_hi)                       # cords of the throat
    seg("skin", "blade", (s_ * 2.2, 46.2, 3.4), (s_ * 5.2, 40.5, 7.8), 2.6, 1.3, skin_hi, True)               # shoulder blades standing out
for i, (y, z) in enumerate(((29, 8), (32, 8.3), (35, 9), (38, 9.4), (41, 8.6), (44, 6.8), (47, 3), (48, -1))): knob("spine", (0, y, z), 1.9 - (i < 3) * .3)
for s in (-1, 1):
    # ribs that show through: ridges on the skin, curved bones under it
    for i in range(5):
        t = i / 5; a = np.array((s * 1.2, 35.6 + i * 1.9, 1.9 - i * 1.15)); b = a + (s * 4.4, 1.2, .5); c = np.array((s * 5.9, 38 + i * 1.8, 7.5 - i * 1.3))
        for p, q in ((a, b), (b, c)):
            seg("skin", "rib", p + (0, 0, -.35), q + (0, 0, -.35), .8, .8, skin_hi); seg("bone", "rib", p + (-s * .5, 0, 1.3), q + (-s * .8, 0, 1), .75, .75, bone_)
    seg("skin", "collar", (s * .8, 44.5, -3.6), (s * 7.4, 46, -1.6), 1.1, 1.1, skin_hi); seg("skin", "hip", (s * 1, 25.5, 1.4), (s * 4.8, 29.2, 2.6), 1.3, 1.3, skin_hi)
    # arms: far too long, hands closing on nothing
    sh, el, wr = (s * 7.8, 44, 0), (s * 13, 29.5, 2.5), (s * 8.8, 18, -10)
    arm = "armR" if s < 0 else "armL"; knob(arm, sh, 4.6); limb3(arm, sh, el, 3.4, profile=(1.15, 1.25, 1.0, .78, .72, .84), bend=(s * .5, 0, .7)); knob(arm, el, 3.3); limb3(arm, el, wr, 2.9, profile=(1.05, 1.18, .98, .78, .64, .76), bend=(s * .7, 0, -.3))
    limb3("handR" if s < 0 else "handL", wr, (wr[0] - s * .6, 14.8, -12), 4, 2.4, gore)
    for i in range(4):
        x = wr[0] - s * .6 + (i - 1.5) * 1.25; J = [(x, 15.2, -12), (x + (i - 1.5) * .5, 11.6, -13.8), (x + (i - 1.5) * .55, 8.6, -12.8)]; chain(("skin",), "finger" + arm[-1], J, 1.05, .8, gore)
        for c_ in J[1:]: seg("skin", "finger" + arm[-1], np.array(c_) + (0, .65, 0), np.array(c_) - (0, .65, 0), 1.35, 1.35, gore, True)
        chain(("skin",), "finger" + arm[-1], [J[2], (x + (i - 1.5) * .5, 7.2, -11.4), (x + (i - 1.5) * .4, 6.7, -9.8)], .75, .25, horn_)
        chain(("bone",), "finger" + arm[-1], [(x, 15, -12), (x + (i - 1.5) * .5, 11.6, -13.8), (x + (i - 1.5) * .55, 8.8, -12.8)], .55, .4, bone_)
    chain(("skin", "bone"), "thumb" + arm[-1], [(wr[0] - s * 2.4, 17, -11), (wr[0] - s * 4.4, 13.8, -12.6), (wr[0] - s * 4.2, 11.4, -11.6)], 1.1, .6, gore)
    # legs: a beast's, bent the wrong way round, all knee
    hp, kn, hk, ft = (s * 3.4, 26, 4.5), (s * 7.2, 17.5, -6), (s * 5.4, 7.5, 5.5), (s * 6, 1.6, .5)
    part = "legR" if s < 0 else "legL"; limb3(part, hp, kn, 4.6, profile=(1.2, 1.3, 1.08, .82, .66, .76), bend=(s * .3, .5, -.8)); knob(part, kn, 3.9); limb3(part, kn, hk, 2.8, profile=(1.1, 1.3, 1.02, .76, .66, .8), bend=(0, .5, .9)); knob(part, hk, 2.9); limb3(part, hk, ft, 2.3, profile=(1.0, .82, .78, .95, 1.15))
    limb3(part, (ft[0], 1.4, 1.5), (ft[0], 1, -3.5), 3.6, 2)
    for i in (-1, 0, 1): chain(("skin", "bone"), "claw", [(ft[0] + i * 1.3, 1.3, -3), (ft[0] + i * 2, 1.2, -5.8), (ft[0] + i * 2.2, -.2, -7)], 1.1, .4, horn_)
# head: a long beast's skull, hung low; where the face should be, its bowels
H = np.array((0, 42.5, -13.5))
limb3("head", H + (0, 5, .8), H + (0, -2.6, -.4), 9, 6.4)
seg("skin", "brow", H + (-5, 4.2, -3), H + (5, 4.2, -3), 2.4, 2.4, skin); seg("skin", "maw", H + (0, -2.4, -3.2), H + (0, -8.6, -3.4), 5.2, 2.2, dark)
seg("bone", "jaw", H + (0, -3, -2), H + (0, -8, -3.4), 3.4, 1.4, bone_)
for s in (-1, 1):
    chain(("skin", "flesh", "bone"), "jawR" if s < 0 else "jawL", [H + (s * 4.2, -1, -1), H + (s * 3.9, -6.5, -2.6), H + (s * 1.6, -10.4, -4)], 1.7, 1.1, skin_lo)
    for i in range(4): seg("skin", "tooth", H + (s * (1 + i * .75), -8.8 + i * 1.1, -4.6), H + (s * (.9 + i * .7), -7.4 + i * 1.1 - (i % 2) * .3, -4.8), .5, .5, bone_)
    e = H + (s * 2.35, 1.9, 0)
    seg("skin", "socket", e + (0, 1.6, -3.5), e + (0, -1.6, -3.5), 3.2, .8, dark)
    seg("skin", "eye", e + (0, .7 + s * .12, -4.3), e + (0, -.7 - s * .05, -4.3), 1.5, .6, solid(238, 222, 160)); seg("skin", "pupil", e + (-s * .1, .2, -4.75), e + (-s * .1, -.2, -4.75), .4, .3, solid(20, 8, 6))
# the face is one gut wound over the skull: tight uneven whorls round sunk eyes, and under them a mouth that hangs open
seg("skin", "maw", H + (0, 3.8, -3.2), H + (0, -10, -3.6), 6.6, .5, dark)
def rope(pts, w, mat=gut):
    P_ = [H + p for p in pts]; fine = [P_[i] + (P_[i + 1] - P_[i]) * t for i in range(len(P_) - 1) for t in (0, .5)] + [P_[-1]]
    chain(("skin",), "gut", fine, w, w * .85, mat, True); chain(("flesh",), "gut", P_, w * .6, w * .5, gut_d)
def whorl(cx, cy, rx, ry, a0, a1, z, n, w, mat, grow=.0):
    rope([(cx + math.cos(a) * rx * (1 + grow * t), cy + math.sin(a) * ry * (1 + grow * t), z - .5 * math.sin(t * math.pi))
          for t, a in zip(np.linspace(0, 1, n), np.linspace(math.radians(a0), math.radians(a1), n))], w, mat)
whorl(-2.45, 1.7, 1.55, 1.75, 40, 390, -4.5, 9, 1.0, gut, .25); whorl(2.3, 2.1, 1.35, 1.4, 150, -200, -4.5, 9, .9, gut, .3)
whorl(-2.5, 1.9, 2.7, 2.9, 25, 215, -3.9, 7, 1.05, gut_d); whorl(2.5, 2.2, 2.5, 2.7, 160, -35, -3.9, 7, .95, gut_d)
rope([(-3.6, 5.6, -3.4), (-.9, 3.4, -4.7), (.3, 5.4, -4.4), (-.4, 1.4, -5.1), (.8, -.6, -5.2), (-.2, -1.8, -4.9)], 1.1)
rope([(-4.7, .2, -3.2), (-2.9, -1.4, -4.6), (-.9, -.5, -4.8), (1.6, -2, -4.8), (3.5, -.4, -4.3), (4.8, -2.2, -3.4)], 1.15)
rope([(-4.2, -1.8, -3.4), (-3.5, -5, -4.2), (-2.8, -8.2, -4.6), (-3.4, -11.6, -4.4), (-2.4, -15, -4)], 1.0, gut_d)
rope([(4.4, -2.6, -3.4), (3, -4.4, -4.5), (3.3, -7.8, -4.6), (2, -9, -4.8), (2.8, -13, -4.4)], 1.05)
rope([(.2, -1.8, -5), (-.7, -4.2, -4.8), (.3, -6.6, -4.9), (-.4, -10, -4.8), (.7, -13.5, -4.4), (0, -18, -3.8)], .85)
for s_ in (-1, 1):
    e = H + (s_ * 2.4, 1.9 + .25 * s_, 0)
    seg("skin", "socket", e + (0, 1.2, -3.75), e + (0, -1.2, -3.75), 2.5, .6, dark)
    seg("skin", "eye", e + (0, .55, -4.15), e + (0, -.55, -4.15), 1.15 - .15 * (s_ > 0), .45, solid(236, 230, 196))
    seg("skin", "pupil", e + (-s_ * .1, .17, -4.45), e + (-s_ * .1, -.17, -4.45), .32, .2, solid(12, 4, 4))
    for i in range(5):                                                                                          # teeth, long and uneven
        x = s_ * (.5 + i * .62); top = -3 - .25 * i; seg("skin", "tooth", H + (x, top, -4.3), H + (x * 1.04, top - (1.9, .9, 2.6, 1.2, .8)[i], -4.6), .42, .42, bone_)
        y_ = -10 + .75 * i; seg("skin", "tooth", H + (x, y_, -4.4), H + (x * .96, y_ + (1.4, 2.3, .8, 1.6, .9)[i], -4.6), .42, .42, bone_)
# horns: an antelope's, wound like a drill, the two not quite alike
for s, turns, L in ((-1, 2.4, 23), (1, 2.15, 20)):
    base = H + (s * 3.4, 4.6, .2); axis = np.array((s * .55, .78, .30)); axis /= np.linalg.norm(axis); e1 = np.cross(axis, (0, 0, 1.)); e1 /= np.linalg.norm(e1); e2 = np.cross(axis, e1)
    pts = [base + axis * L * t + np.array((s * 2.5 * t * t, 0, 4.5 * t * t)) + (e1 * math.cos(s * t * turns * 2 * math.pi) + e2 * math.sin(s * t * turns * 2 * math.pi)) * 2.1 * math.sin(math.pi * min(1, t * 1.15)) for t in np.linspace(0, 1, 34)]
    for i, (p_, q_) in enumerate(zip(pts, pts[1:])):
        w_ = 3.1 - 2.6 * (i / 33) ** .9; seg("skin", "hornR" if s < 0 else "hornL", p_, q_, w_, w_, horn_, True)
        if i % 2 == 0: seg("flesh", "hornR" if s < 0 else "hornL", p_, q_, w_ * .7, w_ * .7, horn_); seg("bone", "hornR" if s < 0 else "hornL", p_, q_, w_ * .5, w_ * .5, bone_)
# a filthy mane in ragged locks, and skin that hangs loose where the fat is gone
rng = np.random.default_rng(7)
locks = [strands(HAIR, k, .34) for k in (1, 2, 3)]
for i in range(30):
    t = i / 29; z = -9 + 17 * t; y = 46.5 + 2.6 * math.sin(math.pi * t) - 3.5 * (t > .75) * (t - .75) * 4
    for s in (-1, 1):
        if (i + (s > 0)) % 2: continue
        a = np.array((s * rng.uniform(1.6, 4.4), y + rng.uniform(-.6, .8), z)); b_ = a + (s * rng.uniform(1.2, 3.4), -rng.uniform(5, 11), rng.uniform(.8, 3))
        seg("skin", "hair", a, b_, rng.uniform(2, 3.4), .3, locks[i % 3])
for i in range(9):                                                                                             # a ridge standing along the back
    a = np.array((rng.uniform(-.5, .5), 48.6 - abs(i - 3) * .4, -5 + i * 1.6 - (i > 6) * 0)); seg("skin", "hair", a + (0, -1, 0), a + (rng.uniform(-.6, .6), rng.uniform(1.6, 3.4), 2.2), .3, 1.9, locks[i % 3])
rag = strands(SKINP, 5, .36)
for s in (-1, 1):
    for p, q, w in (((s * 3.6, 26.5, 1.6), (s * 3, 19, .6), 3.6), ((s * 4.6, 27, 6), (s * 5.4, 17.5, 8), 3), ((s * 9.6, 40, 1), (s * 11.8, 33, 3.6), 2.8), ((s * 2.2, 37, .2), (s * 2.6, 30.5, 1), 2.2)):
        seg("skin", "rag", p, q, w, .25, rag)
seg("skin", "rag", (0, 25.5, 1.2), (.4, 16.5, .2), 4.4, .25, rag)
def view(parts, yaw, pitch=6, W=520, H_=640): return framed(parts, yaw, pitch, W, H_, sky=(27, 22, 20))
def items(layer, only=None): return D.items(m[layer], {}, only=None if only is None else only)
def broken(open_skin, open_flesh=()):
    """phase 1 with some parts opened: skin gone (flesh shows), or flesh gone too (bone shows)"""
    part = lambda n: n.split(".")[0]
    return (items("skin", lambda n: part(n) not in open_skin and part(n) not in open_flesh) + items("flesh", lambda n: part(n) in open_skin) + items("bone", lambda n: part(n) in open_flesh or part(n) in open_skin))
def turned(part, piv, rx, rz=0):
    """the pose of one group: a turn about a point, as (matrix, shift)"""
    Q = rot(rx, 0, rz); piv = np.array(piv, float); return Q, piv - Q @ piv
def posed(shoulder, elbow, spread=0, head=0):
    o = []
    for n, (R, t, c) in zip(m["skin"].b, D.items(m["skin"], {})):
        part = n.split(".")[0]; side = part[-1] if part[:-1] in ("arm", "hand", "finger", "thumb") else None
        if side:
            s_ = -1 if side == "R" else 1
            if not (part.startswith("arm") and m["skin"].b[n][1][1] > 30):                                    # below the elbow
                Q, u = turned(part, (s_ * 13, 29.5, 2.5), elbow, 0); R, t = Q @ R, Q @ t + u
            Q, u = turned(part, (s_ * 7.8, 44, 0), shoulder, s_ * spread); R, t = Q @ R, Q @ t + u
        elif part in ("head", "brow", "maw", "jaw", "jawR", "jawL", "tooth", "socket", "eye", "pupil", "gut", "hornR", "hornL"):
            Q, u = turned(part, (0, 43, -11), head); R, t = Q @ R, Q @ t + u
        o.append((R, t, c))
    return o
P = HERE / "pictures"
sheet([view(items("skin"), y, 6, 700, 820) for y in (150, 92)], 2, P / "phase1.png")
head_parts = ("head", "brow", "maw", "jaw", "jawR", "jawL", "tooth", "socket", "eye", "pupil", "gut", "hornR", "hornL", "neck")
sheet([view(items("skin", lambda n: n.split(".")[0] in head_parts), y, 2, 700, 700) for y in (180, 145)], 2, P / "face.png")
sheet([view(posed(18, 58, 4, -6), 140, 6, 700, 820), view(posed(12, 25, -58, 22), 165, -4, 700, 820)], 2, P / "poses.png")
sheet([view(broken(("armR",), ("legL",)), 160), view(items("flesh") + items("bone", lambda n: n.split(".")[0].rstrip("RL") in ("rib", "finger", "thumb", "claw")) + items("skin", lambda n: n.split(".")[0] in ("eye", "pupil", "tooth", "hornR", "hornL", "claw", "gut")), 160), view(items("bone") + items("skin", lambda n: n.split(".")[0] in ("eye", "pupil", "claw", "tooth")), 160)], 3, P / "inside.png")
print({k: sum(len(c) for _, _, c in v.b.values()) for k, v in m.items()})
