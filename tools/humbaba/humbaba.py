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
flesh, dark = mottled(FLESH, .55, .5, 1.6, .35), mottled(DARK, .5)
def wet_bone(x, y, z):
    """bone fresh out of the meat: smeared, running, shining"""
    c = ramp(BONEP, np.clip(.56 + (smooth(x, y, z, 2.2, 31) - .5) * .5, 0, .99))
    mix = lambda c, col, a: c * (1 - a[..., None]) + np.array(col, float) * a[..., None]
    c = mix(c, (112, 14, 14), np.clip((smooth(x, y, z, 2.0, 32) - .42) * 4, 0, .88))          # smears
    c = mix(c, (74, 4, 8), np.where(smooth(x * 3.4, y * .4, z * 3.4, 1.7, 33) > .6, .92, 0))   # runs
    return mix(c, (255, 214, 206), np.where(smooth(x, y * .7, z, .75, 34) > .76, .7, 0))      # wet glints
bone_ = Paint(wet_bone, 3)
gut, gut_d, horn_ = ringed(GUT, .62, .95, gloss=True), ringed(GUT, .34, .95, gloss=True), ringed(HORNP, .5, 1.5)
def strands(tone, seed, torn=.3):
    """a ragged hanging sheet: hair or loose skin, with holes"""
    def f(x, y, z):
        c = ramp(tone, np.clip(.3 + .6 * smooth(x * 3, y * .5, z * 3, 1.6, seed) + (noise(x, y, z, 2) - .5) * .2, 0, .99))
        return put(c, smooth(x * 2.4, y * .55, z * 2.4, 1.1, seed + 3) < torn, NOT)
    return Paint(f, 2.5)
m = {k: M(k, 2) for k in ("skin", "flesh", "bone")}; n_ = [0]; SPEC = []
def wrong(p):
    """the trunk is wrung like a cloth: it snakes sideways, twists on itself, and one shoulder rides high"""
    x, y, z = p; up = max(0, y - 25)
    x += 3.4 * math.sin(up / 7.2) - .6 * min(up, 4) * .3
    a = math.radians(max(-6, min(30, (y - 30) * 2.2))); x, z = x * math.cos(a) + (z - 4) * math.sin(a), 4 - x * math.sin(a) + (z - 4) * math.cos(a)
    y -= p[0] * .3 * min(1, max(0, (y - 34) / 6))
    return np.array((x, y, z))
H = np.array((2.5, 38.5, -13.5)); TILT = rot(8, -14, 27); SLACK = rot(-30, 0, -7); HANG = rot(-24, 6, 10); LIFT = 11
HEAD = ("head", "brow", "cheek", "muzzle", "gum", "tooth", "jaw", "throat", "maw", "socket", "eye", "pupil", "gut", "horn", "hornR", "hornL")
TRUNK = ("crack", "hilt", "pelvis", "waist", "chest", "hump", "spine", "rib", "collar", "hip", "blade", "hair", "rag")
def seg(layer, part, p, q, w, d, mat, round_=False):
    """a box from p to q; round_ adds a second one crossed with it, so the corners are cut"""
    p, q = np.array(p, float), np.array(q, float)
    if layer == "skin": SPEC.append((part, p.copy(), q.copy(), w, d, mat, round_))
    up = layer == "tall"
    if up and part in HEAD: p, q = p + (-2.5, 13, 8.5), q + (-2.5, 13, 8.5)
    if layer == "three" and (part == "jaw" or (part in ("gum", "tooth") and p[1] - H[1] < -6.5)):
        J_ = H + (0, -1.4, -.6); p, q = J_ + SLACK @ (p - J_), J_ + SLACK @ (q - J_)
    if up: pass
    elif part in HEAD: p, q = H + TILT @ (p - H), H + TILT @ (q - H)
    if layer == "three" and part in HEAD: p, q = H + HANG @ (p - H) + (0, -3.5, .5), H + HANG @ (q - H) + (0, -3.5, .5)
    elif part in TRUNK: p, q = wrong(p), wrong(q)
    elif part == "neck": p, q = wrong(p), q
    if layer == "three": p, q = p + (0, LIFT, 0), q + (0, LIFT, 0)
    v = q - p; L = float(np.linalg.norm(v)); u = v / L
    turn = (math.degrees(math.asin(float(np.clip(-u[2], -1, 1)))), 0, math.degrees(math.atan2(u[0], -u[1]))); n_[0] += 1
    Q = rot(*turn)
    def world(x, y, z):
        L_ = np.stack(np.broadcast_arrays(x, y, z), -1) - p; W = L_ @ Q.T + p; return mat(W[..., 0], W[..., 1], W[..., 2])
    g = Paint(world, getattr(mat, "res", 2))
    def cube_(w_, d_, e): return [A(p[0] - w_ / 2, p[1] - L - e, p[2] - d_ / 2), A(w_, L + 2 * e, d_), g, {}]
    cubes = [cube_(w, d * .68, .22), cube_(w * .68, d, .1)] if round_ and min(w, d) > 2.6 else [cube_(w, d, .25)]
    m[layer].bone(f"{part}.{n_[0]}", None, tuple(p), cubes, turn)
def limb3(part, p, q, w, d=None, mat=None, profile=None, bend=(0, 0, 0)):
    """a limb in slices: `profile` is the width along it, so muscle swells and joints pinch"""
    d = d or w; mat = mat or skin; p, q = np.array(p, float), np.array(q, float); prof = profile or (1.0, 1.22, .98, .78, .9)
    if len(prof) > 4: prof = (prof[0], prof[1], (prof[-3] + prof[-2]) / 2, prof[-1])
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
    for k, h in ((1, .55), (.72, .95)): seg("skin", part, c + (0, s * h / 2, 0), c - (0, s * h / 2, 0), s * k * .92, s * k * .92, mat, True)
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
for a_, b_, w_ in (((0, 43, -3), (-2.5, 40, -7), 4.4), ((-2.5, 40, -7), (-1, 46, -10), 3.2), ((-1, 46, -10), tuple(H + (0, 2, 2.5)), 3.8)):
    a_ = wrong(a_) if a_ == (0, 43, -3) else np.array(a_, float); seg("skin", "throatcord", a_, b_, w_, w_, skin_lo, True); seg("flesh", "neck_", a_, b_, w_ * .7, w_ * .7, flesh); seg("bone", "neck_", a_, b_, 1.4, 1.4, bone_)
for s_ in (-1, 1):
    seg("skin", "blade", (s_ * 2.2, 46.2, 3.4), (s_ * 5.2, 40.5, 7.8), 2.6, 1.3, skin_hi, True)               # shoulder blades standing out
for i, (y, z) in enumerate(((29, 8), (32, 8.3), (35, 9), (38, 9.4), (41, 8.6))): knob("spine", (0, y, z), 1.9 - (i < 3) * .3)
for s in (-1, 1):
    # ribs that show through: ridges on the skin, curved bones under it
    for i in range(4):
        t = i / 4; a = np.array((s * 1.2, 35.6 + i * 1.9, 1.9 - i * 1.15)); b = a + (s * 4.4, 1.2, .5); c = np.array((s * 5.9, 38 + i * 1.8, 7.5 - i * 1.3))
        for p, q in ((a, b), (b, c)):
            seg("skin", "rib", p + (0, 0, -.35), q + (0, 0, -.35), .8, .8, skin_hi); seg("bone", "rib", p + (-s * .5, 0, 1.3), q + (-s * .8, 0, 1), .75, .75, bone_)
    seg("skin", "collar", (s * .8, 44.5, -3.6), (s * 7.4, 46, -1.6), 1.1, 1.1, skin_hi); seg("skin", "hip", (s * 1, 25.5, 1.4), (s * 4.8, 29.2, 2.6), 1.3, 1.3, skin_hi)

# arms that do not match: one dislocated backwards and dragging, one with an elbow too many
ARMS = {-1: [wrong((-7.8, 44, 0)), (-16, 40, 10), (-12.5, 10.5, -3)], 1: [wrong((7.8, 44, 0)), (13, 27, -4), (17.5, 22, 7), (10, 19, -12)]}
for s, J_ in ARMS.items():
    arm = "armR" if s < 0 else "armL"; knob(arm, J_[0], 4.6)
    for n, (a_, b_) in enumerate(zip(J_, J_[1:])):
        limb3(arm, a_, b_, 3.3 - .35 * n, profile=(1.15, 1.22, .95, .74, .68, .82), bend=(s * .8, 0, .9 - n)); knob(arm, b_, 3.3 - .2 * n)
    wr = np.array(J_[-1], float); hd = "handR" if s < 0 else "handL"; at = lambda x, y, z: wr + (x, y, z)
    limb3(hd, wr, at(-s * .6, -3.2, -2), 4, 2.4, gore)
    for i in range(4):
        k = i - 1.5; L = (.9, 1.35, 1.6, 1.1)[i if s > 0 else 3 - i]
        J = [at(k * 1.25, -2.8, -2), at(k * 2, -2.8 - 4 * L, -3.6), at(k * 2.3, -2.8 - 7 * L, -2.4)]
        chain(("skin",), "finger" + arm[-1], J, 1.05, .75, gore)
        for c_ in J[1:]: seg("skin", "finger" + arm[-1], c_ + (0, .65, 0), c_ - (0, .65, 0), 1.35, 1.35, gore, True)
        chain(("skin",), "finger" + arm[-1], [J[2], J[2] + (k * .2, -1.7, 1.4), J[2] + (k * .1, -2, 3.2)], .75, .2, horn_)
        chain(("bone",), "finger" + arm[-1], J, .55, .4, bone_)
    T_ = [at(-s * 2.4, -1, -1), at(-s * 4.6, -4.5, -3), at(-s * 4.2, -8, -1.5)]; chain(("skin",), "thumb" + arm[-1], T_, 1.1, .5, gore); chain(("bone",), "thumb" + arm[-1], T_, .6, .4, bone_)
# legs: one knee flung out, the other turned in; neither foot under the weight
LEGS = {-1: ((-3.4, 26, 4.5), (-11.5, 19.5, -2), (-3.5, 8.5, 8), (-8.5, 1.6, 2)), 1: ((3.4, 26, 4.5), (2.5, 15, -9), (8.5, 10, 2), (4.5, 1.6, -4))}
for s, (hp, kn, hk, ft) in LEGS.items():
    part = "legR" if s < 0 else "legL"; limb3(part, hp, kn, 4.4, profile=(1.2, 1.28, 1.02, .78, .66, .76), bend=(s * .5, .6, -.9)); knob(part, kn, 3.8)
    limb3(part, kn, hk, 2.7, profile=(1.1, 1.28, 1.0, .74, .66, .8), bend=(0, .5, 1)); knob(part, hk, 2.8); limb3(part, hk, ft, 2.2, profile=(1.0, .82, .78, .95, 1.15))
    limb3(part, (ft[0], 1.4, ft[2] + 1), (ft[0] - s * .6, 1, ft[2] - 4), 3.6, 2)
    for i in (-1, 0, 1): chain(("skin", "bone"), "claw", [(ft[0] + i * 1.3, 1.3, ft[2] - 3.4), (ft[0] + i * 2.2, 1.2, ft[2] - 6.4), (ft[0] + i * 2.4, -.2, ft[2] - 7.6)], 1.1, .35, horn_)
# head: deep and long. An underslung jaw like a deep-sea fish, bared gums and fangs like a gelada, tendrils draped over both
gum, tooth = mottled(hexs("2b080d", "46101a", "662029", "884049", "ab6a6b"), .5, .45, 1.2, .25, 3), mottled(hexs("7d6a45", "a8956a", "cdbd92", "e8dcb6"), .65, .4, 1.0, 0, 3)
V = lambda x, y, z: H + (x, y, z)
limb3("head", V(0, 6, 1.5), V(0, -.4, 0), 8, 6.6, skin)
seg("skin", "maw", V(0, -.8, -1.5), V(0, -6.4, -2.6), 5.4, 3.6, dark, True)
for s in (-1, 1):
    seg("skin", "brow", V(.3 * s, 2.9, -4.2), V(4.9 * s, 5 + .4 * s, -2), 1.9, 2.4, skin, True)
    seg("skin", "cheek", V(4.7 * s, 1.4, -1.6), V(2.3 * s, -1.2, -5.4), 1.7, 1.7, skin_hi, True)
    e = V(2.85 * s, 1.75 + .35 * s, 0)
    seg("skin", "socket", e + (0, 1.25, -3.5), e + (0, -1.25, -3.5), 2.7, 1, dark)
    seg("skin", "eye", e + (0, .7, -4.7), e + (0, -.7, -4.7), 1.45, .5, solid(245, 232, 168)); seg("skin", "pupil", e + (-s * .12, .22, -5.05), e + (-s * .12, -.22, -5.05), .34, .2, solid(8, 2, 2))
# upper muzzle: thrust out, the lip peeled back off the gum
for a_, b_, w_, d_ in ((V(0, 1.6, -2.5), V(0, -.2, -6.5), 3.8, 3.4), (V(0, -.2, -6.5), V(0, -1.3, -10), 3.2, 2.6)): seg("skin", "muzzle", a_, b_, w_, d_, skin_lo, True); seg("bone", "muzzle", a_, b_, 1.6, 1.4, bone_)
upper = [(-3, -2, -3.6), (-2.6, -2.5, -7), (-1.6, -2.7, -9.8), (0, -2.8, -10.7), (1.6, -2.7, -9.8), (2.6, -2.5, -7), (3, -2, -3.6)]
chain(("skin", "flesh"), "gum", [V(*p) for p in upper], 1.6, 1.6, gum, True)
chain(("skin",), "gum", [V(x * 1.14, y + 1, z - .1) for x, y, z in upper], .8, .8, gum)
# lower jaw: longer than the upper, curving up in front of it
lower = [(-3.9, -1.4, -.6), (-3.5, -8.2, -3.8), (-2.7, -10.6, -8.4), (-1.2, -10.8, -11.8), (0, -10.6, -12.5), (1.2, -10.8, -11.8), (2.7, -10.6, -8.4), (3.5, -8.2, -3.8), (3.9, -1.4, -.6)]
chain(("skin", "flesh", "bone"), "jaw", [V(*p) for p in lower], 1.7, 1.7, skin_lo)
chain(("skin",), "gum", [V(x * .9, y + 1.05, z + .25) for x, y, z in lower[1:-1]], 1.2, 1.2, gum, True)
def fang(x, y, z, dx, dy, dz, w):
    w *= 1.4
    a_ = V(x, y, z); m_ = a_ + (dx * .5, dy * .55, dz * .9)
    if abs(dy) < 3: seg("skin", "tooth", a_, a_ + (dx, dy, dz), w * .8, w * .8, tooth); return
    seg("skin", "tooth", a_, m_, w, w, tooth); seg("skin", "tooth", m_, a_ + (dx, dy, dz), w * .55, w * .55, tooth)
for s in (-1, 1):
    fang(1.9 * s, -3, -9.6, .5 * s, -5.2 - .6 * s, -.9, .95)                                   # the great canines
    for i, (x, z, L) in enumerate(((.45, -10.8, 1.5), (1.15, -10.4, 2.1), (2.5, -8.4, 1.2), (2.7, -7, 2.3), (2.85, -5.6, 1), (3, -4.4, 1.6))): fang(x * s, -3, z, .12 * s, -L * 1.25, -.5, .45)
    for i, (x, y, z, L) in enumerate(((.55, -9.7, -12.1, 4.2), (1.6, -9.8, -11.2, 2.2), (2.5, -9.6, -9.2, 5), (3, -9, -7.4, 2.1), (3.2, -8.2, -5.8, 3.2), (3.4, -7.2, -4.3, 1.6))): fang(x * s, y, z, .5 * s * (i % 2 + .4), L, -.9, .48)
    chain(("skin",), "throat", [V(3.7 * s, -2.4, -1.4), V(2.6 * s, -6.4, -2.8), V(3.2 * s, -8.8, -4.6)], .8, .8, skin_lo)   # webbing at the hinge
# the tendrils start on the brow, crawl over the muzzle and hang: each its own way, the mouth showing from under them
def rope(pts, w0, w1, mat=gut):
    P_ = [V(*p) for p in pts]; fine = P_
    chain(("skin",), "gut", fine, w0, w1, mat, True); chain(("flesh",), "gut", P_, w0 * .6, w1 * .6, gut_d)
rope([(-1, 6.4, -2), (-.5, 4.2, -4.6), (-.1, 2.2, -5.4), (-.7, .9, -7.4), (-1.3, -.4, -9.8), (-2.2, -2.8, -11.2), (-2.6, -6.5, -10.8), (-3.6, -10.5, -10)], 1.61, 0.78)
rope([(1.3, 6.2, -2.2), (.8, 3.9, -4.8), (.4, 2, -5.6), (1.2, 1, -7.6), (.7, .2, -10), (1.3, -1.6, -11.6), (.5, -5, -12.8), (1.2, -10, -12.4), (.6, -14, -10.5)], 1.55, 0.62)
rope([(-2.6, 5.8, -2), (-4.6, 4.6, -3.6), (-5, 1.6, -3.8), (-4.6, -.6, -5.2), (-4.2, -3.5, -6.2), (-3.4, -7, -6.4), (-4.8, -12, -5.4), (-4, -17, -4)], 1.43, 0.62, gut_d)
rope([(2.8, 5.8, -1.8), (4.9, 4, -3.4), (4.4, .6, -4.2), (3.1, -1, -6), (4, -4, -7), (3.7, -9, -7.4), (4.6, -11.5, -6)], 1.37, 0.70)
# horns: an antelope's, wound like a drill, the two not quite alike
for s, turns, L in ((-1, 2.4, 23), (1, 2.15, 20)):
    base = H + (s * 3.3, 5.2, .8); axis = np.array((s * .55, .78, .30)); axis /= np.linalg.norm(axis); e1 = np.cross(axis, (0, 0, 1.)); e1 /= np.linalg.norm(e1); e2 = np.cross(axis, e1)
    pts = [base + axis * L * t + np.array((s * 2.5 * t * t, 0, 4.5 * t * t)) + (e1 * math.cos(s * t * turns * 2 * math.pi) + e2 * math.sin(s * t * turns * 2 * math.pi)) * 2.1 * math.sin(math.pi * min(1, t * 1.15)) for t in np.linspace(0, 1, 19)]
    for i, (p_, q_) in enumerate(zip(pts, pts[1:])):
        w_ = 3.1 - 2.6 * (i / 18) ** .9; seg("skin", "hornR" if s < 0 else "hornL", p_, q_, w_, w_, horn_, True)
        if i % 2 == 0: seg("flesh", "hornR" if s < 0 else "hornL", p_, q_, w_ * .7, w_ * .7, horn_); seg("bone", "hornR" if s < 0 else "hornL", p_, q_, w_ * .5, w_ * .5, bone_)
# no mane: its own entrails spill over the hump and hang in fat loops and loose ends. Few, thick, plain.
bowel = [ringed(GUT, t, 2.6, gloss=True) for t in (.66, .46, .28)]
def entrail(part, pts, w, k, taper=.85, layer="skin"):
    pts = [np.array(p, float) for p in pts]
    for n, (p, q) in enumerate(zip(pts, pts[1:])):
        w_ = w * (1 - (1 - taper) * n / max(1, len(pts) - 2)); seg(layer, part, p, q, w_, w_, bowel[k % 3], True)
def loop(part, a, b, sag, w, k, out=(0, 0, 0)):
    """a length of gut slung between two places"""
    a, b, out = np.array(a, float), np.array(b, float), np.array(out, float)
    entrail(part, [a + (b - a) * t + out * math.sin(math.pi * t) - (0, sag * math.sin(math.pi * t) ** .8, 0) for t in (0, .14, .34, .5, .66, .86, 1)], w, k, 1)
for s_ in (-1, 1):
    loop("hair", (s_ * 2.5, 47.5, -4), (s_ * 4.5, 46, 6), 11 + 2 * s_, 2.5, 0, (s_ * 4.5, 0, 0))      # slung along each flank
    loop("hair", (s_ * 1.5, 48.5, 0), (s_ * 5.5, 43, 7), 17 - 2 * s_, 2.1, 1, (s_ * 3.5, 0, 2))
    loop("hair", (s_ * 2, 46, -6), (s_ * 2.5, 36, 2), 8, 1.8, 2, (s_ * 5, 0, -2))
loop("hair", (-3, 47, 6), (3.5, 45, 7), 13, 2.3, 1, (0, 0, 5))                                        # one across the back
for k, (x, y, z, drop, w) in enumerate(((-4.5, 46, 3, 19, 2.4), (5, 46.5, 4, 14, 2.6), (1, 48.5, 7, 22, 2), (-2, 48, -5, 12, 1.8), (4, 43, -3, 16, 1.9))):
    s_ = 1 if x > 0 else -1; entrail("hair", [(x, y, z), (x + s_ * 2.8, y - 2, z + .8), (x + s_ * 3.4, y - drop * .45, z + 1.8), (x + s_ * 2.2, y - drop * .75, z + .6), (x + s_ * 3, y - drop, z + 1.6)], w, k, .6)
loop("rag", (-3.4, 27, 2), (3.6, 26.5, 2.5), 8, 2.2, 0, (0, 0, -3))                                   # a coil at the belly
entrail("rag", [(.6, 27, 1.4), (1.4, 22, -.6), (.2, 17, -.2), (1.2, 12.5, -1.2)], 1.9, 2, .65)
for s_, J_ in ARMS.items():                                                                           # one end over each arm
    a_, b_ = np.array(J_[0], float), np.array(J_[1], float); m_ = a_ + (b_ - a_) * .55
    entrail("armR" if s_ < 0 else "armL", [a_ + (0, 2.2, 0), m_ + (s_ * .6, 2, 0), m_ + (s_ * 2, -2, .8), m_ + (s_ * 1.4, -9 - 2 * s_, 1.4)], 1.8, 1 + (s_ > 0), .65)
# Gilgamesh's broken hilt, driven into the back, its chain hanging: in every phase
def solidish(R, k): return mottled(R, .55, .4, .9, 0, 3)
GOLD = solidish(hexs("7a5410", "b98a1d", "e2b23c", "ffd96b"), 1); GRIP = solidish(hexs("2a130c", "4a2317", "733422", "8f4a30"), 1)
STEEL = solidish(hexs("1d181c", "342b31", "4c3f46", "6b5c65"), 1); IRON = solidish(hexs("26252a", "4a4950", "75747d", "a3a2ab"), 1)
def hilt(layer):
    a, g, t = np.array((1.2, 45.5, 3.0)), np.array((2.6, 51.5, 7.4)), np.array((3.6, 56.6, 10.6))
    seg(layer, "hilt", a, g, 2.6, 1.2, STEEL); seg(layer, "hilt", g + (-4.4, .9, -.3), g + (4.4, -.9, .3), 1.7, 1.7, GOLD)
    seg(layer, "hilt", g, t, 1.5, 1.5, GRIP); seg(layer, "hilt", t + (0, -.3, 0), t + (.3, 1.6, 1), 2.3, 2.3, GOLD)
    c = t + (.3, 1, .9)
    for i in range(13):
        nxt = c + (.45 * math.sin(i * .9), -2.3 if i > 1 else -.6, 1.7 if i < 3 else .12)
        seg(layer, "hilt", c, nxt + (nxt - c) * .2, 1.5 if i % 2 else .45, .45 if i % 2 else 1.5, IRON); c = nxt
hilt("skin")
def view(parts, yaw, pitch=6, W=520, H_=640): return framed(parts, yaw, pitch, W, H_, sky=(78, 72, 72))
def items(layer, only=None): return D.items(m[layer], {}, only=None if only is None else only)
def broken(open_skin, open_flesh=()):
    """phase 1 with some parts opened: skin gone (flesh shows), or flesh gone too (bone shows)"""
    part = lambda n: n.split(".")[0]
    return (items("skin", lambda n: part(n) not in open_skin and part(n) not in open_flesh) + items("flesh", lambda n: part(n) in open_skin) + items("bone", lambda n: part(n) in open_flesh or part(n) in open_skin))
# phase 2: the same calls replayed. Skin gone, limbs stripped to the bone, belly opened; nothing grows outside phase 1 but what spills.
def fibres(x, y, z):
    t = .5 + (smooth(x * 3.2, y * .45, z * 3.2, 1.6, 21) - .5) * 1.1 + (smooth(x, y, z, 4, 22) - .5) * .3
    c = ramp(FLESH, np.clip(t, 0, .99))
    return np.clip(c * np.where(np.abs(smooth(x * 3, y * .4, z * 3, 2.1, 23) - .5) < .05, 1.35, 1)[..., None], 0, 255)   # sinew
muscle = Paint(fibres, 2.5)
LIMB = ("armR", "armL", "legR", "legL", "handR", "handL", "fingerR", "fingerL", "thumbR", "thumbL")
m["two"] = M("two", 2); count = {}
for part, p, q, w, d, mat, rnd in list(SPEC):
    if part in LIMB:
        count[part] = count.get(part, 0) + 1
        if part[:3] in ("arm", "leg") and count[part] % 5 == 2: seg("two", part, p, q, w * .46, d * .46, muscle)   # shreds left on the bone
    elif part in ("waist", "rag"): continue
    elif part == "hair":                                                                          # most of the back's guts have fallen: the cage shows
        count[part] = count.get(part, 0) + 1
        if count[part] <= 6: seg("two", part, p, q, w * .8, d * .8, mat, rnd)
    elif part in ("rib", "collar", "hip", "blade"): seg("two", part, p, q, w, d, bone_, rnd)
    elif part in ("pelvis", "chest", "hump", "neck", "throatcord", "head", "brow", "cheek", "muzzle", "jaw", "jawR", "jawL", "throat"): seg("two", part, p, q, w * .84, d * .84, muscle, rnd)
    else: seg("two", part, p, q, w, d, mat, rnd)                                                  # guts, eyes, teeth, gums, horns, claws
for pts, w_, k in (([(-1.6, 34.5, 2), (-3.2, 29, -1), (-1, 23, -2.6), (-2.6, 16, -1.6), (-1.4, 9, -2.6)], 2.4, 0), ([(1.8, 34, 2.4), (3.6, 27, -.6), (2, 21, -1.4), (3.4, 15.5, -.4)], 2.1, 1),
                   ([(0, 35, 1.6), (-.6, 30, -2.4), (2.4, 27.5, -3), (3.2, 30.5, -1), (1, 33.5, 2)], 1.9, 2)):
    entrail("two", pts, w_, k, .75, "two")   # opened: it spills
two = items("two") + items("bone", lambda n: n.split(".")[0] in LIMB + ("spine", "waist", "claw", "rib"))
# phase 3: what is left, worked like a puppet by its own dark self, the hilt torn from its back and in its one hand
m["three"] = M("three", 2); rng = np.random.default_rng(3); count = {}
def add(part, p, q, w, d=None, mat=None, rnd=False, layer="three"): seg(layer, part, p, q, w, d or w, mat or bone_, rnd)
def glow(R, seed):
    def f(x, y, z): return ramp(R, np.clip(.25 + smooth(x, y, z, 1.4, seed) * .8, 0, .99))
    return Paint(f, 2)
VOID = glow(hexs("040207", "0b0611", "150a22", "231036", "35174f"), 51); LIT = glow(hexs("6a22b8", "8e3fe0", "b46bff", "d6a6ff"), 52); EMBER = glow(hexs("ff2a12", "ff6a1c", "ffb23a", "fff0b0"), 53)
GOLD_, GRIP_, STEEL_, IRON_ = GOLD, GRIP, STEEL, IRON
for part, p, q, w, d, mat, rnd in list(SPEC):
    count[part] = count.get(part, 0) + 1; n = count[part]
    if part in ("head", "brow", "cheek", "muzzle", "jaw", "jawR", "jawL"): add(part, p, q, w * .82, d * .82, bone_, rnd)
    elif part in ("gum", "tooth", "hornR"): add(part, p, q, w, d, mat, rnd)
    elif part == "hornL" and n <= 7:
        add(part, p, q, w, d, mat, rnd)
        if n == 7:
            v = (q - p) / np.linalg.norm(q - p)
            for off, L in (((.5, .3, 0), 2.6), ((-.5, -.2, .3), 1.4)): add(part, q, q + v * L + off, .7)
    elif part == "rib" and n % 4: add(part, p, q, w * 1.3, d * 1.3, bone_)
    elif part in ("hip", "collar"): add(part, p, q, w * 1.3, d * 1.3, bone_)
for s_ in (-1, 1):   # empty sockets, ringed in bone
    e = H + (2.85 * s_, 1.75 + .35 * s_, 0)
    add("socket", e + (0, 1.7, -3.9), e + (0, -1.7, -3.9), 3.5, 1.2, glow(hexs("000000", "060304"), 1))
    for a_, b_ in (((-2.1, 2), (2.1, 2.2)), ((-2.1, -2), (2.1, -1.9)), ((-2.1, 2), (-2, -2)), ((2.1, 2.2), (2.1, -1.9))):
        add("socket", e + (a_[0], a_[1], -4.6), e + (b_[0], b_[1], -4.6), 1.1, 1.3)
for i in range(7):
    a_, b_ = np.array((0, 26 + i * 3, 5 + 1.6 * math.sin(i))), np.array((0, 28 + i * 3, 5 + 1.6 * math.sin(i + .6))); add("spine", a_, b_, 3, 3, bone_, True)
def broken(part, p, q, w):
    p, q = np.array(p, float), np.array(q, float); add(part, p, q, w, w, bone_, True); v = (q - p) / np.linalg.norm(q - p)
    for off, L in (((.7, 0, .2), 2.4), ((-.6, 0, -.3), 1.4)): add(part, q + np.array(off) * .6, q + v * L + off, .7)
def sinew(part, a_, b_): add(part, a_, b_, .8, .8, muscle)
# the one arm, broken at the forearm and hoisted: it holds the hilt out in front
sh = wrong((-7.8, 44, 0)); el = sh + (-11, -13, -1); br = el + (-4, -4, -6); hd = br + (-1, 1, -6.5)
broken("armX", sh, el, 2.8); broken("armX", el, br, 2.3); sinew("armX", br, br + (1, 0, -2.4)); broken("armX", br + (1, -.4, -2.4), hd, 2.2)
add("handX", hd + (0, 2, 0), hd + (0, -1.8, 0), 3.4, 3, bone_, True)
for i in range(4): add("handX", hd + (-1.8, 1.4 - i * 1.05, -1.4), hd + (1.9, 1.2 - i * 1.05, -1.9), .8)
# the broken hilt in that fist, and its chain thrown out to a hook
BLADE = solidish(hexs("8d8794", "bbb5c2", "ded9e4", "ffffff"), 1)
def energy(cols, torn):
    def f(x, y, z):
        c = ramp(hexs(*cols), np.clip(.2 + smooth(x * 1.5, y * .7, z * 1.5, 1.5, 91) * .85, 0, .99))
        return put(c, smooth(x, y * .7, z, 1.1, 92) < torn, NOT)
    return Paint(f, 3)
ENERGY, ENERGY_HOT = energy(("4a14a0", "7a2fe0", "a95cff", "d9a8ff"), .4), energy(("d9b8ff", "f0e0ff", "ffffff"), 0)
def held(layer, hand, blade_dir, full):
    h = np.array(hand, float); v = np.array(blade_dir, float); v /= np.linalg.norm(v); side = np.cross(v, (1., 0, 0)); side /= np.linalg.norm(side)
    g = h + v * 3.2; seg(layer, "sword", h - v * 4, g, 1.6, 1.6, GRIP); seg(layer, "sword", h - v * 5.8, h - v * 3.8, 2.6, 2.6, GOLD); seg(layer, "sword", g - side * 4.6, g + side * 4.6, 1.8, 1.8, GOLD)
    # a broken hilt, and where the blade is gone, the dark burns in its shape
    seg(layer, "sword", g, g + v * 4.5, 1.2, 3.2, STEEL); seg(layer, "sword", g + v * 4.5 + side, g + v * 6.8 + side * 1.3, .9, 1.1, STEEL)
    pts = [g + v * L + side * c for L, c in ((3.5, 0), (7.5, .2), (12, 1.8), (16, 4.8), (18.8, 8.4), (19.8, 11.8), (18.8, 14.4))]
    for i, (a_, b_) in enumerate(zip(pts, pts[1:])):
        w_ = 4.4 - .55 * i; seg(layer, "sword", a_, b_ + (b_ - a_) * .12, .5, w_ * .45, ENERGY_HOT); seg(layer, "sword", a_, b_ + (b_ - a_) * .12, 1.5, w_, ENERGY)
def links(layer, pts, k=1.0):
    path = []
    for a_, b_ in zip(pts, pts[1:]):
        a_, b_ = np.array(a_, float), np.array(b_, float); n = max(1, int(np.linalg.norm(b_ - a_) / (2.4 * k)))
        path += [a_ + (b_ - a_) * i / n for i in range(n)]
    path.append(np.array(pts[-1], float))
    for i, (a_, b_) in enumerate(zip(path, path[1:])): seg(layer, "chain", a_, b_ + (b_ - a_) * .22, (1.7 if i % 2 else .55) * k, (.55 if i % 2 else 1.7) * k, IRON)
top = hd + (0, LIFT, 0)   # where the fist really is, once lifted
held("three", hd, (.1, .9, -.45), False)
grip_end = hd - np.array((.1, .9, -.45)) / np.linalg.norm((.1, .9, -.45)) * 5.6
links("three", [grip_end, grip_end + (-2, -8, -3), grip_end + (1, -13, -10), grip_end + (8, -12, -17), grip_end + (14, -7, -21)])
hk = grip_end + (14, -7, -21)
for a_, b_, w_ in (((0, 0, 0), (2.6, -1.4, -1.6), 1.6), ((2.6, -1.4, -1.6), (3.4, -4.6, -1.4), 1.4), ((3.4, -4.6, -1.4), (1.4, -6.4, -.6), 1.1), ((1.4, -6.4, -.6), (-.4, -4.8, -.2), .7)):
    add("hook", hk + a_, hk + b_, w_, w_, STEEL)
# the one leg hangs; the others end at the joint
hp = np.array((3.4, 26, 4.5)); broken("legX", hp, hp + (4, -10, -2), 2.9); sinew("legX", hp + (4, -10, -2), hp + (2, -13, 0))
broken("legX", hp + (2, -13, 0), hp + (5.5, -22, 3), 2.2); add("legX", hp + (5.5, -22, 3), hp + (4, -26, 0), 1.6)
broken("legY", (-3.4, 26, 4.5), (-5.6, 21, 3), 2.6); broken("armY", wrong((7.8, 44, 0)), wrong((7.8, 44, 0)) + (3.6, -4.2, 1), 2.4)
for pts, w_, k in (([(-1.4, 30, 2), (-2.6, 22, 1), (-1, 15, 2), (-2.4, 7, 1.5)], 2.1, 0), ([(2, 29, 3), (3, 21, 2.5), (1.4, 15, 3)], 1.7, 1)): entrail("three", pts, w_, k, .65, "three")
# no puppeteer to be seen: a round shadow on the ground, and stilts of dark that rise straight out of it and bind the joints
m["strings"] = M("strings", 2)
DARKEST = glow(hexs("010002", "050308", "0a0611", "110a1c"), 61); STILT = glow(hexs("050308", "0d0816", "181028", "2a1a44"), 62)
def low(part, p, q, w, d, mat): seg("strings", part, p, q, w, d, mat)
R_ = 23
for k in range(-6, 7):                                                            # the disc, in strips
    z = k * R_ / 6.5; half = math.sqrt(R_ * R_ - z * z)
    low("pool", (0, .35 + .004 * k, z), (0, -.35, z), 2 * half, R_ / 6.3, DARKEST)
nape = H + HANG @ (TILT @ (0, .5, 2.5)) + (0, -3.5, .5)
spine_at = lambda y: wrong((0, y, 5 + 1.6 * math.sin((y - 26) / 3)))
wrist = br + (1, -.4, -2.4) + (hd - (br + (1, -.4, -2.4))) * .7
knee = hp + (4, -10, -2)
GRIPS = (("the wrist", wrist, hd - br, 3.6), ("the elbow", el, br - sh, 4.2), ("the nape", nape, (0, 1, .5), 4.4),
         ("the upper back", spine_at(41), (0, 1, 0), 4.6), ("the hips", spine_at(27), (0, 1, 0), 4.6), ("the knee", knee, (-2, -3, 2), 4.2))
for name, j, along, w_ in GRIPS:
    j = np.array(j, float) + (0, LIFT, 0); u = np.array(along, float); u /= np.linalg.norm(u); foot = np.array((j[0], 0, j[2]))
    low("stilt", foot, foot + (j - foot) * .45, 1.4, 1.4, STILT); low("stilt", foot + (j - foot) * .45, j, .9, .9, STILT)
    low("stilt", foot + (0, 1.4, 0), foot, 2.8, 2.8, DARKEST)
    low("bind", j - u * 1.3, j + u * 1.3, w_, w_, STILT)                              # the cuff
    for o in (-1.9, 1.9): low("bind", j + u * (o - .35), j + u * (o + .35), w_ * .82, w_ * .82, DARKEST)
# ---- phase 4: the demon as it truly is. Phase 1 fed and whole: symmetric, still wrong, all meat and viscera, at full strength.
m["four"] = M("four", 2)
def gore_(x, y, z):
    c = fibres(x, y, z); mix = lambda c, col, a: c * (1 - a[..., None]) + np.array(col, float) * a[..., None]
    c = mix(c, (54, 2, 6), np.clip((smooth(x, y, z, 3.4, 71) - .48) * 3.5, 0, .8))          # clotted
    c = mix(c, (196, 92, 84), np.clip((smooth(x, y, z, 3.6, 72) - .7) * 3, 0, .45))       # raw pale seams
    return mix(c, (255, 196, 186), np.where(smooth(x, y * .7, z, 1.1, 73) > .8, .5, 0))   # wet
raw = Paint(gore_, 2.5)
def big(part, pts, ws, mat=raw):
    """a heavy limb: widths given at each step along it"""
    for i, (a_, b_) in enumerate(zip(pts, pts[1:])): add(part, a_, b_, (ws[i] + ws[i + 1]) / 2, (ws[i] + ws[i + 1]) / 2, mat, True, "four")
def bend(a_, b_, ws, part, out=(0, 0, 0)):
    a_, b_ = np.array(a_, float), np.array(b_, float)
    big(part, [a_ + (b_ - a_) * t + np.array(out, float) * math.sin(math.pi * t) for t in np.linspace(0, 1, len(ws))], ws)
big("bodyf", [(0, 24, 5), (0, 29, 5.5), (0, 34, 5.5), (0, 40, 4), (0, 46, 2.5), (0, 50, 0)], [10, 9.5, 9, 15, 16, 10])
for s_ in (-1, 1):
    add("bodyf", (s_ * 1, 46.5, -2), (s_ * 9.5, 43, -1), 7.5, 7, raw, True, "four")          # chest slabs
    add("bodyf", (s_ * 2, 51.5, 1), (s_ * 12, 49, 1), 6.5, 6.5, raw, True, "four")           # the great shoulder ridge
    for i in range(3):                                                                      # ribs grown into armour
        y = 42.5 - i * 3.4; add("bodyf", (s_ * 1, y, -5.6 + i * .7), (s_ * 7.6, y + 1.8, -3.4 + i * .8), 1.5, 1.5, bone_, False, "four")
    sh, el_, wr = (s_ * 13, 48, 0), (s_ * 21, 34, 2.5), (s_ * 17, 19, -9)
    bend(sh, el_, [8.5, 9, 6.5, 4.6], "armf", (s_ * 1.4, 0, 1.5)); bend(el_, wr, [4.8, 8.2, 7, 4.2], "armf", (s_ * 1.6, 0, -.6))
    add("armf", (el_[0], el_[1] + 1, el_[2] + 1), (el_[0] + s_ * 4, el_[1] - 1, el_[2] + 7), 1.6, 1.6, bone_, False, "four")     # elbow spur
    add("armf", wr, (s_ * 17.4, 14, -11.5), 6.4, 4.2, raw, True, "four")
    for i in range(4):
        x = s_ * 17.4 + (i - 1.5) * 1.75; J = [(x, 14.6, -11.5), (x + (i - 1.5) * .9, 9, -13.8), (x + (i - 1.5) * 1, 5.6, -11.8)]
        big("fingerf", J, [2.1, 1.8, 1.4]); big("fingerf", [J[2], (J[2][0], 2.4, -10.6), (J[2][0] - (i - 1.5) * .3, 1.6, -7.6)], [1.3, .8, .25], horn_)
    hp_, kn, hk, ft = (s_ * 5.5, 27, 4.5), (s_ * 11.5, 18, -7.5), (s_ * 8.5, 9, 8), (s_ * 10, 2, 0)
    bend(hp_, kn, [9.5, 10, 7.5, 5], "legf", (s_ * 1, 1, -1)); bend(kn, hk, [5, 6.4, 4.2, 3.2], "legf", (0, .8, 1.4)); bend(hk, ft, [3.6, 3, 4], "legf")
    add("legf", (ft[0], 1.8, 1.5), (ft[0], 1.4, -4.5), 6, 3, raw, True, "four")
    for i in (-1, 0, 1): big("clawf", [(ft[0] + i * 2, 1.6, -4), (ft[0] + i * 3.2, 1.6, -8), (ft[0] + i * 3.4, -.3, -10)], [1.9, 1.1, .4], horn_)
for i, (y, z, h) in enumerate(((31, 9, 4), (36, 9.5, 5.5), (41, 9.5, 7), (46, 8.5, 8.5), (51, 5, 7))):   # spines of the back
    add("bodyf", (0, y, z - 1), (0, y + h * .5, z + h * .8), 2.2, 2.2, bone_, True, "four"); add("bodyf", (0, y + h * .5, z + h * .8), (0, y + h * 1.05, z + h), .9, .9, bone_, False, "four")
# the head: the same jaws, larger and level, both horns whole and huge
N_ = np.array((0, 47.0, -7)); HC = H + (0, 2, 0); TO = np.array((0, 49.5, -13.0))
def out(p, k=1.22): return TO + (p - HC) * k
seg_head = ("head", "brow", "cheek", "muzzle", "jaw", "jawR", "jawL", "gum", "tooth", "eye", "pupil", "socket", "maw", "throat", "gut")
for part, p, q, w, d, mat, rnd in list(SPEC):
    if part not in seg_head: continue
    paint_ = raw if part in ("head", "brow", "cheek", "muzzle", "jaw", "jawR", "jawL", "throat") else mat
    if part == "gut":
        if (p[0] + q[0]) / 2 > H[0]: continue                                     # one half of the coils, mirrored
        add(part + "f", out(p), out(q), w * 1.25, d * 1.25, paint_, rnd, "four"); add(part + "f", out(p) * (-1, 1, 1), out(q) * (-1, 1, 1), w * 1.25, d * 1.25, paint_, rnd, "four")
    else: add(part + "f", out(p), out(q), w * 1.22, d * 1.22, paint_, rnd, "four")
horn = [(p, q, w, d) for part, p, q, w, d, mat, rnd in SPEC if part == "hornR"]
base = horn[0][0]
for p, q, w, d in horn:
    a_, b_ = out(base) + (p - base) * 1.5, out(base) + (q - base) * 1.5
    for mir in ((1, 1, 1), (-1, 1, 1)): add("hornf", a_ * mir, b_ * mir, w * 1.6, d * 1.6, horn_, True, "four")
big("neckf", [(0, 46, 0), (0, 49, -5), tuple(TO + (0, 0, 3))], [10, 8.5, 8])
# viscera worn like trophies, the same on both sides
for s_ in (-1, 1):
    for a_, b_, sag, w_, k, o in (((s_ * 3, 50, -3), (s_ * 12, 49, 3), 11, 2.6, 0, (s_ * 3, 0, -5)), ((s_ * 1, 30, -1), (s_ * 8, 29, 6), 9, 2.3, 1, (s_ * 3, 0, -3)), ((s_ * 2, 49, 7), (s_ * 9, 34, 9), 7, 2.1, 2, (s_ * 3, 0, 3))):
        a_, b_, o = np.array(a_, float), np.array(b_, float), np.array(o, float)
        entrail("fourgut", [a_ + (b_ - a_) * t + o * math.sin(math.pi * t) - (0, sag * math.sin(math.pi * t) ** .8, 0) for t in (0, .2, .5, .8, 1)], w_, k, 1, "four")
    entrail("fourgut", [(s_ * 11.5, 50, 1), (s_ * 15, 42, 3), (s_ * 13.5, 33, 3), (s_ * 15, 27, 2)], 2, 1, .6, "four")
# the sword whole in one fist, its chain wound across to the other
wr = np.array((-17.4, 14, -11.5)); held("four", wr + (0, 1, -2), (-.35, .92, -.2), True)
links("four", [wr + (.6, -4.5, -.4), (-9, 7, -15), (0, 11, -15), (9, 7, -15), (17.4, 13, -13.5), (20, 16, -11)])
P = HERE / "pictures"
sheet([view(items("skin"), y, p, 700, 820) for y, p in ((180, 4), (142, 6), (90, 4))], 3, P / "phase1.png")
head_parts = lambda n: n.split(".")[0] in HEAD + ("throatcord",)
sheet([view(items("skin", head_parts), y, p, 700, 760) for y, p in ((180, 0), (142, 6), (96, 0))], 3, P / "face.png")
three = items("three") + D.items(m["strings"], {})
four = items("four")
sheet([view(items("skin"), 150, 5, 900, 920), view(two, 150, 5, 900, 920), view(three, 160, 9, 900, 920), view(four, 160, 5, 900, 920)], 2, P / "all_phases.png")
sheet([view(two, y, p, 700, 820) for y, p in ((180, 4), (90, 4))], 2, P / "phase2.png")
sheet([view(three, y, p, 900, 940) for y, p in ((170, 10), (125, 16))], 2, P / "phase3.png")
sheet([view(four, y, p, 1000, 1000) for y, p in ((180, 3), (145, 5))], 2, P / "phase4.png")
print({k: sum(len(c) for _, _, c in v.b.values()) for k, v in m.items()})
from collections import Counter
print(sorted(Counter(n.split(".")[0] for n, b in m["skin"].b.items() for _ in b[2]).items(), key=lambda q: -q[1]))
