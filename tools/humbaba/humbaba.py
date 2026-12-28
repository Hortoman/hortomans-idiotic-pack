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
def mottled(R, base=.55, blot=.5, k=2.6, blood=False):
    def f(x, y, z):
        t = base + (noise(x, y, z, k) - .5) * blot + (noise(x, y, z) - .5) * .18; c = ramp(R, np.clip(t, 0, .99))
        c = put(c, noise(x, y, z, 1.7) > .93, c * .78)
        return put(c, noise(x, y, z, 1.1) > .62, c * .45 + ramp(FLESH, .3 + .3 * noise(x, y, z)) * .55) if blood else c
    return f
skin, skin_hi, skin_lo, gore = mottled(SKINP, .56), mottled(SKINP, .76, .35), mottled(SKINP, .27, .35), mottled(SKINP, .42, .5, 2, True)
flesh, bone_, gut, gut_d, horn_, hair_, dark = mottled(FLESH, .55), mottled(BONEP, .6, .35), mottled(GUT, .62, .4, 1.6), mottled(GUT, .25, .3), mottled(HORNP, .5, .6, 1.4), mottled(HAIR, .5, .6, 1.2), mottled(DARK, .5)
m = {k: M(k, 2) for k in ("skin", "flesh", "bone")}; n_ = [0]
def seg(layer, part, p, q, w, d, mat):
    """a box from p to q"""
    p, q = np.array(p, float), np.array(q, float); v = q - p; L = float(np.linalg.norm(v)); u = v / L
    turn = (math.degrees(math.asin(float(np.clip(-u[2], -1, 1)))), 0, math.degrees(math.atan2(u[0], -u[1]))); n_[0] += 1
    m[layer].bone(f"{part}.{n_[0]}", None, tuple(p), [[A(p[0] - w / 2, p[1] - L - .25, p[2] - d / 2), A(w, L + .5, d), mat, {}]], turn)
def limb3(part, p, q, w, d=None, mat=skin, ridge=True):
    d = d or w; p, q = np.array(p, float), np.array(q, float); v = q - p
    seg("skin", part, p, q, w, d, mat)
    seg("flesh", part, p + v * .03, q - v * .03, w * .7, d * .7, flesh)
    seg("bone", part, p + v * .01, q - v * .01, max(.9, w * .32), max(.9, d * .32), bone_)
def knob(part, c, s, mat=skin_hi):
    c = np.array(c, float)
    for layer, k, mt in (("skin", 1, mat), ("flesh", .68, flesh), ("bone", .46, bone_)):
        seg(layer, part, c + (0, s * k / 2, 0), c - (0, s * k / 2, 0), s * k, s * k, mt)
def chain(layers, part, pts, w0, w1, mat, knots=False):
    n = len(pts) - 1
    for i in range(n):
        w = w0 + (w1 - w0) * (i + .5) / n
        for layer in layers: seg(layer, part, pts[i], pts[i + 1], w * (1.18 if knots and i % 2 else 1), w * (1.18 if knots and i % 2 else 1), mat)
# spine: the pelvis, a starved waist, then a hump that carries the head forward and low
limb3("pelvis", (0, 29, 5), (0, 24, 4), 9, 5.5)
limb3("waist", (0, 28, 5), (0, 36, 5.5), 4.6, 3.6, skin_lo)
limb3("chest", (0, 34.5, 6), (0, 45, 0), 11.5, 7.5)
limb3("hump", (0, 43, 3), (0, 46, -5), 9, 6)
limb3("neck", (0, 45, -3), (0, 42.5, -11), 4.2, 4.2, skin_lo)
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
    knob("armR" if s < 0 else "armL", sh, 4.6); limb3("armR" if s < 0 else "armL", sh, el, 3.1); knob("armR" if s < 0 else "armL", el, 3.4); limb3("armR" if s < 0 else "armL", el, wr, 2.6)
    limb3("handR" if s < 0 else "handL", wr, (wr[0] - s * .6, 14.8, -12), 4, 2.4, gore)
    for i in range(4):
        x = wr[0] - s * .6 + (i - 1.5) * 1.25; chain(("skin",), "finger", [(x, 15.2, -12), (x + (i - 1.5) * .5, 11.6, -13.8), (x + (i - 1.5) * .55, 8.6, -12.8), (x + (i - 1.5) * .4, 7, -10.6)], 1.15, .5, gore)
        chain(("bone",), "finger", [(x, 15, -12), (x + (i - 1.5) * .5, 11.6, -13.8), (x + (i - 1.5) * .55, 8.8, -12.8)], .55, .4, bone_)
    chain(("skin", "bone"), "thumb", [(wr[0] - s * 2.4, 17, -11), (wr[0] - s * 4.4, 13.8, -12.6), (wr[0] - s * 4.2, 11.4, -11.6)], 1.1, .6, gore)
    # legs: a beast's, bent the wrong way round, all knee
    hp, kn, hk, ft = (s * 3.4, 26, 4.5), (s * 7.2, 17.5, -6), (s * 5.4, 7.5, 5.5), (s * 6, 1.6, .5)
    part = "legR" if s < 0 else "legL"; limb3(part, hp, kn, 3.8); knob(part, kn, 4); limb3(part, kn, hk, 2.5); knob(part, hk, 3); limb3(part, hk, ft, 2)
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
# the face is one gut, folded like the old clay masks: rings round the eyes, folds on the brow and cheeks, a knot for a mouth
seg("skin", "maw", H + (0, 3.6, -3.25), H + (0, -4.6, -3.25), 8.6, .5, dark)
def rope(pts, w, mat=gut):
    P_ = [H + p for p in pts]; chain(("skin",), "gut", P_, w, w * .85, mat, True); chain(("flesh",), "gut", P_, w * .6, w * .5, gut_d)
def arc(cx, cy, rx, ry, a0, a1, z, n): return [(cx + math.cos(a) * rx, cy + math.sin(a) * ry, z) for a in np.linspace(math.radians(a0), math.radians(a1), n)]
for s in (-1, 1):
    mir = lambda pts: [(s * x, y, z) for x, y, z in pts]
    rope(mir(arc(2.35, 1.9, 2.05, 2.05, -120, 215, -4.4, 13)), 1.0)                      # round the eye
    rope(mir(arc(2.5, 2.1, 3.2, 3.2, 25, 140, -4.0, 7)), .95, gut_d)                     # the brow fold
    rope(mir([(.5, .2, -4.7), (1.7, -.9, -4.9), (3.6, -.7, -4.3), (4.8, .9, -3.7)]), 1.05)   # over the cheek
    rope(mir([(4.7, 1.6, -3.4), (4.9, -1.6, -3.9), (3.4, -2.6, -4.4), (1.8, -2.1, -4.8), (.5, -2.9, -4.9)]), 1.05, gut)
    rope(mir(arc(1.6, -4.1, 1.5, 1.2, 90, -200, -4.7, 9)), .9, gut_d)                      # the two knots of the mouth
rope([(0, 5.2, -3.9), (.6, 3.4, -4.6), (-.5, 1.7, -4.9), (.4, .2, -5), (-.3, -1.3, -5.2), (.2, -2.8, -5)], 1.05)
rope([(-2.9, -4.6, -4.4), (-3.4, -7.4, -4.8), (-2.2, -9.8, -4.6), (-3.1, -12.6, -4.2)], .95)
rope([(2.4, -5, -4.6), (1.5, -7.6, -5), (2.5, -9.4, -4.7)], .9, gut_d)
rope([(.2, -4.8, -4.8), (-.6, -8, -5), (.6, -11.4, -4.6), (-.2, -15, -4)], .8)
# horns: an antelope's, wound like a drill, the two not quite alike
for s, turns, L in ((-1, 2.4, 23), (1, 2.15, 20)):
    base = H + (s * 3.4, 4.6, .2); axis = np.array((s * .55, .78, .30)); axis /= np.linalg.norm(axis); e1 = np.cross(axis, (0, 0, 1.)); e1 /= np.linalg.norm(e1); e2 = np.cross(axis, e1)
    pts = [base + axis * L * t + np.array((s * 2.5 * t * t, 0, 4.5 * t * t)) + (e1 * math.cos(s * t * turns * 2 * math.pi) + e2 * math.sin(s * t * turns * 2 * math.pi)) * 2.1 * math.sin(math.pi * min(1, t * 1.15)) for t in np.linspace(0, 1, 30)]
    chain(("skin", "flesh", "bone"), "hornR" if s < 0 else "hornL", pts, 2.9, .6, horn_, True)
# a thin filthy mane
rng = np.random.default_rng(7)
for i in range(46):
    s = rng.choice((-1, 1)); a = np.array((s * rng.uniform(1.5, 6.5), rng.uniform(43, 48.5), rng.uniform(-9, 6)))
    if a[2] < -5: a[1] = min(a[1], 45.5); a[0] = s * rng.uniform(2.8, 5)
    b = a + (s * rng.uniform(.3, 2.6), -rng.uniform(2, 4), rng.uniform(.2, 2)); c = b + (s * rng.uniform(-.4, 1.2), -rng.uniform(2, 8), rng.uniform(-.3, 1))
    chain(("skin",), "hair", [a, b, c], .55, .3, hair_)
def view(parts, yaw, pitch=6, W=520, H_=640): return framed(parts, yaw, pitch, W, H_, sky=(27, 22, 20))
def items(layer, only=None): return D.items(m[layer], {}, only=None if only is None else only)
def broken(open_skin, open_flesh=()):
    """phase 1 with some parts opened: skin gone (flesh shows), or flesh gone too (bone shows)"""
    part = lambda n: n.split(".")[0]
    return (items("skin", lambda n: part(n) not in open_skin and part(n) not in open_flesh) + items("flesh", lambda n: part(n) in open_skin) + items("bone", lambda n: part(n) in open_flesh or part(n) in open_skin))
P = HERE / "pictures"
sheet([view(items("skin"), y) for y in (180, 142, 90)], 3, P / "phase1.png")
sheet([view(items("skin", lambda n: n.split(".")[0] in ("head", "brow", "maw", "jaw", "jawR", "jawL", "tooth", "socket", "eye", "pupil", "gut", "hornR", "hornL", "neck")), y, 2, 600, 600) for y in (180, 148)], 2, P / "face.png")
sheet([view(broken(("armR",), ("legL",)), 160), view(items("flesh") + items("bone", lambda n: n.split(".")[0] in ("rib", "finger", "thumb", "claw")) + items("skin", lambda n: n.split(".")[0] in ("eye", "pupil", "tooth", "hornR", "hornL", "claw", "gut")), 160), view(items("bone") + items("skin", lambda n: n.split(".")[0] in ("eye", "pupil", "claw", "tooth")), 160)], 3, P / "inside.png")
print({k: sum(len(c) for _, _, c in v.b.values()) for k, v in m.items()})
