"""The fossil Baryonyx: the animal the bones allow. Own body, own skull, true proportions. Brushes, legs' joints and eyes come from ../../polished/source, which is only imported.
Measured on two published figures (credits in ../README.md): a skeleton (hip joint 1.95 m up, 8.8 m long) and a mounted skull. One metre is 16.2 units."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "polished/source"))
import sys, math
import numpy as np
import baryonyx as S
from baryonyx import V3, unit, gauss, Frame, block, facet, scale_, line, rod, meat, axes, claw, sinew, bend, socket_axes, eye_uv, level, opening, iris_, rim_, lip_tone, ring as _r
from baryonyx_concept import hexs, smooth, lattice, put, rot, GUM, TOOTH, BARE, Beast
C, kit, Image, NOT = S.C, S.kit, S.Image, S.NOT
SCALE = .775                                    # the skull is drawn 20 long; 0.95 m are 15.5 units
S.LONG = 1.0; S.WIDE = np.array([(-9, 1.), (30, 1.)])      # the concept stretches its snout; this one is drawn as it is
S.EYE_R = .74; S.SOCKET = V3(2.12, 2.72, -4.9)
S.COATS["bank"] = (hexs("131210", "22201b", "35312a", "4b4539", "645b4b", "7f745f", "a0947c"), hexs("5b5346", "7b7160", "9b907b", "b9ae97", "d3c9b2", "e6dec9"), hexs("0a0a08", "12110e", "1b1915", "26231d"), hexs("24211c", "38342c", "4f4a3f", "696253", "857d6b", "a59d89"))
S.COATS["reed"] = (hexs("11140f", "1e231a", "2f3628", "444c38", "5d644a", "797d60", "9c9c7e"), hexs("5a5747", "7a7660", "9a967d", "b8b399", "d3ceb4", "e6e2cb"), hexs("090b07", "10130d", "181c13", "22271b"), hexs("22241c", "36392d", "4d5140", "676a55", "83846c", "a3a289"))
S.COATS["ash"] = (hexs("121417", "1f2327", "30363b", "454c51", "5e6568", "7a7f7f", "9c9e9a"), hexs("59564f", "7a766c", "9b968a", "bab5a7", "d5d0c1", "e9e5d7"), hexs("090b0d", "101316", "181c20", "22272b"), hexs("212427", "35393b", "4c5051", "666968", "828481", "a3a39d"))
S.ACCENT.update(bank=(150, 78, 46.), reed=(164, 104, 44.), ash=(150, 62, 50.))
S.EYES["amber"] = (214, 196, 92)

def ramp(pal, t):
    """the colours of a palette without steps between them: in steps, wide soft shades turn into camouflage"""
    pal = np.asarray(pal, float); u = np.clip(t, 0, .999) * (len(pal) - 1); i = np.floor(u).astype(int); w = (u - i)[..., None]; return pal[i] * (1 - w) + pal[np.minimum(i + 1, len(pal) - 1)] * w
# ---- skin: no print of any of this family is known, so small grains, folds and light; no plates, no spikes
def hide(X, h, s, belly=-.36, size=1.0, bars=1.0, light=0, wet=True, half=4.2):
    x, y, z = np.moveaxis(X, -1, 0); to, hi, se = scale_(X, 1.35, (0, 1, .2)); f_, hf, sf = scale_(X, .95, (0, 1, .2), 7); small = h < .1; to, hi, se = np.where(small, f_, to), np.where(small, hf, hi), np.where(small, sf, se)
    cloud = smooth(x, y, z, 6, 3) - .5; patch = smooth(x, y, z, 2.2, 21) - .5; fine = smooth(x, y, z, .8, 11) - .5
    bar = np.clip(np.sin(s * .52 + 2.6 * cloud + .5 * np.sin(s * .21)) * 2 - .8, 0, 1) * np.clip((h + .15) / .6, 0, 1) * bars
    T = .52 + .07 * to + .13 * hi + .26 * cloud + .16 * patch + .06 * fine - .12 * np.clip(h - .2, 0, 1) - .17 * bar + light
    wr = np.mod(s * .92 + 2.4 * smooth(x, y, z, 3.4, 17) + .6 * h, 1); wk = np.clip(1 - np.abs(h + .1) / .8, 0, 1); fold = (wr < .13) * wk; lift = ((wr >= .13) & (wr < .32)) * wk
    warm = np.clip((smooth(x, y, z, 7, 31) - .4) / .35, 0, 1)[..., None]; c = ramp(C.SLATE, np.clip(T, .02, .99)) * (1 + warm * (np.array((1.12, 1.0, .84)) - 1)) * (.86 + .14 * se)[..., None]
    p = ramp(C.PALE, np.clip(.56 + .05 * f_ + .24 * cloud + .18 * patch - .13 * np.clip((-h - .5) / .5, 0, 1) + .5 * light, .02, .99)) * (.86 + .14 * sf)[..., None]
    if belly > -1: m = np.clip((belly + .34 - h + .5 * cloud + .3 * patch) / .62, 0, 1)[..., None]; m = m * m * (3 - 2 * m); c = c * (1 - m) + p * m           # dark above, pale below, with no edge
    c = c * (1 - .28 * fold + .1 * lift)[..., None]
    if belly > -1: top = np.exp(-(x / .75) ** 2) * (h > .8); ph = np.mod(s, 1.3); c = np.where(((top > .4))[..., None], c * np.where(ph < .24, .62, 1.12)[..., None], c)          # one row of low scales along the ridge
    if wet: g = (hi > .32) & (h > .3) & (smooth(x, y, z, 2.6, 13) > .66); c = np.where(g[..., None], c * 1.12 + 6, c)
    return c
S.hide = hide

# ---- the head. s from the nape to the tip, y from the line of the jaws. Off the mounted skull; the back a tenth lower, as argued for since 1998
RING = np.array([  # s, half width, top, bottom, height of the widest point, width of the flat top
    (-.9, 2.0, 3.3, .6, .5, .62), (.6, 2.55, 4.1, .1, .46, .6), (2.6, 2.7, 4.62, -.08, .44, .58), (4.9, 2.42, 4.2, -.1, .42, .66), (7.0, 1.92, 3.5, -.05, .38, .56), (8.9, 1.5, 2.62, -.2, .38, .5), (10.7, 1.22, 1.86, -.62, .42, .5),
    (13.0, 1.04, 1.3, -1.36, .46, .52), (15.1, 1.0, 1.02, -1.78, .46, .56), (17.2, .8, .82, -.86, .5, .6), (18.6, 1.16, .74, -.86, .48, .62), (19.7, .92, .16, -1.14, .5, .6)])
S.RING = RING
at = lambda s, i: np.interp(s, RING[:, 0], RING[:, i])
JAW = np.array([  # s, half width, top, bottom: a long shallow bone that turns up and widens at the tip, into the notch of the upper one
    (-.9, 1.7, .3, -1.3), (1.6, 2.1, -.12, -2.2), (4.6, 2.0, -.16, -2.75), (8.2, 1.45, -.3, -2.5), (11.4, 1.08, -.95, -2.5), (14.2, .9, -1.72, -2.86), (16.0, .84, -1.72, -2.98), (17.6, 1.06, -1.02, -2.72), (18.9, .8, -1.08, -2.1)])
jat = lambda s, i: np.interp(s, JAW[:, 0], JAW[:, i])
FANGS = ((19.55, .85, .32, .04), (19.1, 1.25, .4, .12), (18.55, 1.3, .4, .14), (18.0, .85, .34, .1), (16.3, .7, .3, .08), (15.65, 1.1, .36, .1), (15.0, 1.3, .4, .12), (14.35, 1.2, .38, .1), (13.7, 1.0, .34, .08), (13.05, .85, .32, .06))      # s, length, thickness, lean outwards
LOWS = ((18.3, .5, .28, .04), (17.6, .72, .34, .1), (17.1, .84, .34, .1), (16.7, .6, .28, .1))          # the great lower ones stand in the notch
NOSE = (13.4, 1.9)                                # a long low slit, far back from the tip: middle and half length
MOUTH = 6.0                                       # where the skin of the cheek closes the gape

def face(P, d=None, ax=None):
    x, y, z = np.moveaxis(P, -1, 0); s = -z; q = np.abs(x); hw, t, u = at(s, 1), at(s, 2), at(s, 3); h = np.clip((y - u) / (t - u), 0, 1); wob = smooth(x, y, z, 1.6, 41) - .5; fine = smooth(x, y, z, .5, 12) - .5; side = q > hw * .5
    big, hb, rb = scale_(P, .7); sm, hs, rs = scale_(P, .5, seed=5); m = (h < .42) | (s > 8); tone, hi, seam = np.where(m, sm, big), np.where(m, hs, hb), np.where(m, rs, rb); sn = np.clip((s - 6) / 7, 0, 1)
    hole = lambda cs, cy, a, b, tilt=0: np.clip(1.5 - np.hypot((s - cs) / a, (y - cy + tilt * (s - cs)) / b), 0, 1) * side         # skin sunk over an opening of the skull
    sunk = .9 * hole(8.4, 1.55, 1.9, .62, .4) + .6 * hole(1.9, 2.2, 1.0, 1.35) + .45 * hole(4.4, 1.0, .9, .5)
    ridge = np.exp(-((y - (3.05 - .52 * (s - 7))) / .2) ** 2) * side * np.clip((s - 6) / 1, 0, 1) * np.clip((11.5 - s) / 2, 0, 1) + np.exp(-((y - .62 + .1 * (s - 4)) / .24) ** 2) * side * np.clip((s - .5) / 2, 0, 1) * np.clip((10 - s) / 3, 0, 1)
    bars = np.clip(np.sin(s * 1.5 + 2.4 * wob) * 1.8 - .4, 0, 1) * np.clip((h - .35) / .3, 0, 1) * np.clip((s - 8) / 2, 0, 1)
    light = .12 * (1 - side) - .26 * sunk + .22 * ridge - .1 * bars - .1 * np.clip((.3 - h) / .3, 0, 1) - .16 * np.clip((.4 - s) / 1.2, 0, 1); T_ = np.clip(.5 + .07 * tone + .13 * hi + .32 * (smooth(x, y, z, 2.6, 3) - .5) + .07 * fine + light, .02, .99)
    c = (ramp(C.SLATE, T_) * (1 - .5 * sn[..., None]) + ramp(C.DUST, T_) * .5 * sn[..., None]) * (.72 + .28 * seam)[..., None]
    pale = np.clip((.34 - h + .3 * wob) / .3, 0, 1) * side * np.clip((s - .5) / 1.5, 0, 1); c = c * (1 - .6 * pale[..., None]) + ramp(C.PALE, np.clip(.45 + .14 * tone + .16 * hi + .3 * fine - .2 * sunk, .02, .99)) * .6 * pale[..., None]
    band = np.exp(-((y - 2.55 + .17 * (s - 4.9)) / .55) ** 4) * side * np.clip((s + .8) / 1, 0, 1) * np.clip((9.5 - s) / 3, 0, 1); c = c * (1 - .5 * band)[..., None]         # the dark line through the eye of animals that fish against the glare
    for pts, w, k in ((((1.2, 1.1), (3.0, .75), (5.6, .9), (7.6, .75)), .06, .5), (((-.2, 3.0), (1.4, 2.2), (2.2, .9)), .07, .42), (((6.0, 2.9), (6.6, 2.0), (6.4, 1.1)), .06, .42), (((5.8, .35), (6.6, .7), (7.0, 1.2)), .06, .5)): c = np.where(side[..., None], line(c, s, y, pts, w, k), c)
    # nostril: a slit with a soft rim, that a diver could shut
    ny = y - (at(NOSE[0], 2) * .28 + .22 - .19 * (s - NOSE[0])); L = (s - NOSE[0]) / NOSE[1]; wd = .25 * np.sqrt(np.clip(1 - L ** 2, 0, 1)) * (1 + .35 * L); rim = side & (np.abs(L) < 1.18) & (np.abs(ny) < wd + .22); c = np.where(rim[..., None], c * 1.24, c); c = put(c, side & (np.abs(ny) < wd), np.array((16, 11, 10.)) + 16 * (ny < -.06)[..., None])
    # lip: skin that covers the gums and the root of the teeth; only the points show. Pits along it, thick at the tip
    upl = y - u; H_ = np.interp(s, (4, 7, 12, 16, 17.2, 19), (.2, .4, .42, .4, .34, .42)) * (1 + .3 * wob); lip = side & (upl < H_) & (s > 4.6); c = put(c, lip, lip_tone(x * 1.6, y * 1.6, z * 1.6, s * 1.6, .25 + .75 * np.clip(upl / H_, 0, 1)) * .55 + c * .45); c = np.where((side & (np.abs(upl - H_ - .04) < .05) & (s > 5))[..., None], c * .55, c)
    pit = np.hypot(np.mod(s + .3 * np.floor(h * 6), .62) - .31, np.mod(h * 6, 1) / 2.2 - .22) < .085; c = np.where((pit & (s > 11.5) & (h < .86))[..., None], c * .46, c)
    for k in (-1, 1):
        ue, ve = eye_uv(P, k); mine = (np.sign(x) == k) & (np.abs((P - S.SOCKET * (k, 1, 1)) @ socket_axes(k)[:, 1]) < .9); si, up_ = level(ue, ve, k); re = opening(si, up_); an = np.arctan2(up_, si); on = mine & (re < 2.1)
        row = np.floor((re - 1.12) / .24); ph = np.mod(an * (3.6 + .6 * row) + .5 * np.mod(row, 2), 1); inr = np.mod((re - 1.12) / .24, 1); bead = np.clip(1.25 - np.hypot((ph - .5) * 1.9, (inr - .5) * 1.9), 0, 1)
        skin = ramp(C.DUST, np.clip(.06 + .44 * bead + .12 * (up_ > .5), .02, .99)) * np.where(np.abs(re - 1.6) < .05, .55, 1)[..., None]; fade = np.clip((2.05 - re) / .5, 0, 1)[..., None]; skin = skin * (1 - .55 * np.exp(-((re - 1.05) / .4) ** 2))[..., None]; c = np.where(on[..., None], c * (1 - fade) + skin * fade, c); c = put(c, on & (re < 1.14), rim_(up_)); c = put(c, on & (re < 1.0), NOT)
    return c
def chin(roots=()):
    def f(P, d, ax):
        x, y, z = np.moveaxis(P, -1, 0); s = -z; t, b = jat(s, 2), jat(s, 3); v = np.clip((t - y) / (t - b), 0, 1); to, hi, se = scale_(P, .42, seed=9); wob = smooth(x, y, z, 1.7, 9) - .5; T_ = .55 + .06 * to + .11 * hi + .3 * wob - .3 * np.clip(v - .7, 0, 1)
        c = ramp(C.PALE, np.clip(T_, .02, .99)) * (.8 + .2 * se)[..., None]; da = np.clip((8.5 - s + 2.4 * wob - 3.4 * (v - .4)) / 4, 0, 1)[..., None] * .85; c = c * (1 - da) + da * ramp(C.SLATE, np.clip(T_ - .1, .02, .99)) * (.76 + .24 * se)[..., None]
        for pts, w, k in ((((5.8, -.5), (4.2, -1.5), (3.2, -2.4)), .07, .5), (((7.6, -1.5), (5.4, -1.9), (2.4, -1.2)), .06, .42), (((14.5, -2.4), (10, -2.0), (7.6, -1.9)), .05, .3)): c = line(c, s, y, pts, w, k)
        lip = (v * (t - b) < .34 + .14 * wob) & (s > 5); c = put(c, lip, lip_tone(x * 1.6, y * 1.6, z * 1.6, s * 1.6, .3 + v) * .6 + c * .4); pit = np.hypot(np.mod(s, .62) - .31, (v - .42) * .8) < .085; return np.where((pit & (s > 12))[..., None], c * .46, c)
    return f
def comb(s0, s1, pts, seed):
    """rows of small teeth, behind the great ones: one plate for each stretch, with the gaps cut out. n to a unit; from the lip out"""
    step, long_ = pts
    def f(P, d, ax):
        s = -P[..., 2]; i = np.floor(s / step); r = (lattice(np.stack([i, 0 * i + seed, 0 * i], -1), 3) - .5); u = np.abs(np.mod(s / step, 1) - .5) * 2; down = d[..., 1] / long_ + .5; down = 1 - down if seed % 2 else down; tip = .82 + .5 * r
        c = ramp(TOOTH, np.clip(.4 + .5 * down + .2 * r, .02, .99)) * np.where(np.abs(u) > .5, .8, 1)[..., None]; return put(c, u > .84 * np.sqrt(np.clip(1 - down / tip, 0, 1)), NOT)
    return f
def fang(B, F_, p, way, L, w, age):
    way = unit(V3(*way)); hook = V3(0, 0, .3); side = unit(np.cross(way, V3(0, 0, 1))); done = 0
    for l_, wi in ((L * .58, w), (L * .5, w * .55)):
        a = unit(side - way * (side @ way)); Q = np.stack([a, way, np.cross(a, way)], 1); q = p + way * l_
        def f(P, d, ax, l_=l_, wi=wi, done=done): t = np.clip((done + d[..., 1] + l_ / 2) / L, 0, 1); o = d[..., 2] if ax == 0 else d[..., 0]; c = ramp(TOOTH, np.clip(.5 - .4 * age + .55 * t, .02, .99)); return c * np.where(np.abs(np.mod(o * 9, 1) - .5) < .16, .86, 1)[..., None]
        block(B, F_, (p + q) / 2, (wi, l_ + .06, wi), Q, f, 9); done += l_; p = q; way = unit(way + hook)
def head(B, H, aim, jaw, end, style):
    S.STYLE = style; B.first = B.n; R = rot(*aim); S.UP = (S.TRUNK_R @ R).T @ V3(0, 1, 0); F_ = Frame(H, R, SCALE); a = math.radians(jaw); J = V3(0, .1, .3); T = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); G = Frame(F_.out(J - T @ J), R @ T, SCALE); m = V3(-1, 1, 1); wide = jaw > 10
    corner = lambda s: (V3(.95 * at(s, 1), at(s, 3), -s), V3(at(s, 1), at(s, 3) + at(s, 4) * (at(s, 2) - at(s, 3)), -s), V3(at(s, 5) * at(s, 1), at(s, 2), -s))
    rod(B, end, F_.out((0, 1.5, -1.4)), F_.Q @ V3(0, 1, 0), 3.5, 4.1, 1)
    for s0, s1 in zip(RING[:-1, 0], RING[1:, 0]):
        A0, A1 = corner(s0), corner(s1); mid = V3(0, (at((s0 + s1) / 2, 2) + at((s0 + s1) / 2, 3)) / 2, -(s0 + s1) / 2); res = 11 if 2 < s0 < 6 else 8
        for i in (0, 1):
            for f in (1, m): facet(B, F_, A0[i] * f, A0[i + 1] * f, A1[i] * f, A1[i + 1] * f, face, mid, res, .12, .2)
        facet(B, F_, A0[2], A0[2] * m, A1[2], A1[2] * m, face, mid, 8, .1, .2)
    p = corner(19.7); [facet(B, F_, p[i], p[i] * m, p[i + 1], p[i + 1] * m, face, V3(0, -.5, -17), 8, .05, .2) for i in (0, 1)]
    gum = lambda P, d, ax: ramp(GUM, np.clip((.42 if wide else .1) + .2 * np.cos(P[..., 2] * 4) * (np.abs(P[..., 0]) < .8) + .2 * smooth(*np.moveaxis(P, -1, 0), .5), 0, .99))
    for s0, s1 in ((1, 9), (9, 15), (15, 19.6)): A0, A1 = corner(s0)[0], corner(s1)[0]; facet(B, F_, A0 * (.96, 1, 1), A0 * (-.96, 1, 1), A1 * (.96, 1, 1), A1 * (-.96, 1, 1), gum, V3(0, 3, -(s0 + s1) / 2), 5, .04, .2)          # the roof of the mouth
    E_ = iris_(style)
    for k in (-1, 1): Q = socket_axes(k); n = Q[:, 1]; block(B, F_, S.SOCKET * (k, 1, 1) - n * .2, (2.4, .3, 2.1), Q, lambda P, d, ax, k=k: (lambda u, v: put(E_(P, k), opening(*level(u, v, k)) > 1.18, NOT))(*eye_uv(P, k)), 22, 1)
    # what the bones put on the outline: a thin crest on the nose that ends in a small cross, and a low horn before each eye
    def bony(P, d, ax): to, hi, se = scale_(P, .4, seed=6); return ramp(C.DUST, np.clip(.46 + .12 * to + .18 * hi + .26 * np.clip(d[..., 1] / .3, -1, 1), .02, .99)) * (.74 + .26 * se)[..., None]
    def ac(P, d, ax): k_ = np.clip(.5 + d[..., 1] / .5, 0, 1)[..., None] * .7; return bony(P, d, ax) * (1 - k_) + C.ACCENT * (.45 + .7 * np.clip(.5 + .4 * (smooth(*np.moveaxis(P, -1, 0), .7, 4) - .5) + .3 * d[..., 1], 0, 1))[..., None] * k_
    def bar(fr, a_, b_, w, t, f, res=9): a_, b_ = V3(*a_), V3(*b_); l = unit(b_ - a_); x_ = unit(np.cross(V3(0, 1, 0), l)); block(B, fr, (a_ + b_) / 2, (w, t, np.linalg.norm(b_ - a_) + .12), np.stack([x_, np.cross(l, x_), l], 1), f, res)
    for s0, s1, h0, h1, w in ((6.2, 8.0, .22, .42, .3), (8.0, 10.2, .42, .06, .24)): bar(F_, (0, at(s0, 2) + h0 - .28, -s0), (0, at(s1, 2) + h1 - .28, -s1), w, .62, ac)
    block(B, F_, (0, at(6.1, 2) + .1, -6.1), (1.0, .34, .34), np.eye(3), ac, 9)
    for k in (-1, 1): x0 = at(6.3, 5) * at(6.3, 1); bar(F_, (k * x0 * 1.02, at(5.4, 2) - .1, -5.4), (k * x0 * 1.0, at(6.5, 2) + .24, -6.5), .5, .5, bony); bar(F_, (k * x0 * 1.0, at(6.5, 2) + .24, -6.5), (k * x0 * .92, at(7.9, 2) - .06, -7.9), .42, .46, bony)
    # ---- lower jaw
    jc = lambda s: (V3(jat(s, 1), jat(s, 2), -s), V3(jat(s, 1) * .72, jat(s, 3), -s)); f = chin()
    for s0, s1 in zip(JAW[:-1, 0], JAW[1:, 0]):
        A0, A1 = jc(s0), jc(s1); mid = V3(0, (A0[0][1] + A0[1][1]) / 2, -(s0 + s1) / 2); [facet(B, G, A0[0] * k, A0[1] * k, A1[0] * k, A1[1] * k, f, mid, 8, .12, .2) for k in (V3(1, 1, 1), m)]; facet(B, G, A0[1], A0[1] * m, A1[1], A1[1] * m, f, mid, 6, .1, .2)
    A1 = jc(18.9); facet(B, G, A1[0], A1[0] * m, A1[1], A1[1] * m, f, V3(0, -1.6, -17), 8, .05, .2)
    for s0, s1 in ((1, 8.2), (8.2, 14.2), (14.2, 18.8)): A0, A1 = jc(s0)[0], jc(s1)[0]; facet(B, G, A0 * (.94, 1, 1) - (0, .12, 0), A0 * (-.94, 1, 1) - (0, .12, 0), A1 * (.94, 1, 1) - (0, .12, 0), A1 * (-.94, 1, 1) - (0, .12, 0), gum, V3(0, -4, -(s0 + s1) / 2), 5, .04, .2)
    if wide:
        tong = lambda P, d, ax: ramp(BARE, np.clip(.62 - .3 * (np.abs(P[..., 0]) < .08) + .3 * (smooth(*np.moveaxis(P, -1, 0), .4) - .5), 0, .99)); bar(G, (0, -.05, -4), (0, -1.0, -11.6), .95, .3, tong, 6)
        skin = lambda P, d, ax: ramp(BARE, np.clip(.36 + .3 * np.sin(P[..., 1] * 5) * .5 + .2 * smooth(*np.moveaxis(P, -1, 0), .5, 2), .02, .99))
        for k in (-1, 1): up_, dn = V3(k * 1.9, -.05, -MOUTH), G.out((k * 1.72, -.2, -MOUTH)); dn = F_.back(dn); bk_, bd = V3(k * 2.1, 0, -1.4), F_.back(G.out((k * 1.9, -.2, -1.4))); facet(B, F_, bk_, bd, up_ * (.96, 1, 1), dn, skin, V3(0, -.5, -3), 7, .08, .2)
    # ---- teeth. The great ones are boxes; the many small ones, 32 to each lower jaw, are rows cut in a plate
    for k in (-1, 1):
        for i, (s, L, w, o) in enumerate(FANGS): j = lattice(V3(k * 3, i * 7 + 1, 2), 1) - .5; fang(B, F_, V3(k * (.9 * at(s, 1) if s < 19.4 else .45), at(s, 3) + .16, -s), (k * o, -1, -.12 + .16 * j - .2 * (s > 19)), L * (1 + .24 * j), w, .4 + .5 * j)
        for i, (s, L, w, o) in enumerate(LOWS): j = lattice(V3(k * 3, i * 7 + 1, 7), 1) - .5; fang(B, G, V3(k * (.92 * jat(s, 1)), jat(s, 2) - .14, -s), (k * o, 1, -.1 + .16 * j), L * (1 + .24 * j), w, .4 + .5 * j)
        for s0, s1, L, st in ((12.75, 10.2, .74, .46), (10.2, 7.6, .56, .42)): a_, b_ = [V3(k * .9 * at(s, 1), at(s, 3) - L / 2 + .14, -s) for s in (s1, s0)]; bar(F_, a_, b_, .1, L, comb(s0, s1, (st, L), 1), 12)
        for s0, s1, L, st in ((16.6, 13.6, .6, .36), (13.6, 10.4, .52, .34), (10.4, 7.4, .44, .32)): a_, b_ = [V3(k * .95 * jat(s, 1), jat(s, 2) + L / 2 - .12, -s) for s in (s1, s0)]; bar(G, a_, b_, .1, L, comb(s0, s1, (st, L), 2), 12)

# ---- the body, off the skeleton: level back, deep narrow chest, a low ridge that is highest over the hips
S.TRUNK = TRUNK = np.array([(18, 37.8, 25.4, 4.6, 32.4), (9.5, 39.0, 21.0, 6.1, 31.4), (1, 38.9, 20.7, 6.7, 29.8), (-7, 37.3, 21.3, 6.5, 28.8), (-14, 35.6, 23.2, 5.7, 28.8), (-19.6, 34.6, 26.2, 4.1, 30.2)])
def trunk(B):
    """shoulder, ribs, flank and hip: light where a muscle stands out, shade where the skin sinks between them"""
    at_ = lambda z: [np.interp(-z, -TRUNK[:, 0], TRUNK[:, i]) for i in range(1, 5)]; W0 = Frame((0, 0, 0), np.eye(3)); m = V3(-1, 1, 1)
    def f(P, d, ax):
        x, y, z = np.moveaxis(P, -1, 0); t, b, hw, wy = at_(z); h = (y - b) / (t - b) * 2 - 1; q = np.clip(np.abs(x) / hw * 1.5 - .4, 0, 1); bl = lambda cz, cy, a, c_: np.exp(-((z - cz) / a) ** 2 - ((y - cy) / c_) ** 2)
        ribs = np.sin((z + .35 * (y - 30)) * 1.7) * bl(-4, 28.5, 6.5, 4.5); lit = q * (.12 * bl(8, 35, 5.5, 3.4) + .11 * bl(-13, 31, 3.4, 4) + .05 * ribs - .2 * bl(2.2, 32.5, 1.9, 5) - .16 * bl(-9.6, 29.5, 1.5, 4.5) - .05 * bl(15, 31, 2, 4)) + .07 * np.clip((y - 36) / 3, 0, 1)
        c = hide(P, np.clip(h * .95 + .1, -1, 1), 20 - z, belly=-.4, light=lit, half=8)
        for pts, w, k in ((((3.4, 36.5), (1.6, 32), (2.4, 26.5)), .15, .4), (((5.2, 34), (3.4, 30.4), (4, 26.6)), .13, .3), (((-9, 34.8), (-10.4, 31), (-9.4, 26.4)), .15, .36), (((-15.8, 33.4), (-17.2, 30.6), (-16.4, 27.4)), .13, .34)): c = np.where((np.abs(x) > hw * .5)[..., None], line(c, z, y, pts, w, k), c)
        return c
    pts = lambda r_: (lambda z, t, b, hw, wy: [V3(.42 * hw, b, z), V3(.88 * hw, b + .3 * (wy - b), z), V3(hw, wy, z), V3(.74 * hw, wy + .55 * (t - wy), z), V3(.2 * hw, t, z)])(*r_)
    for A_, B_ in zip(TRUNK, TRUNK[1:]):
        p, q = pts(A_), pts(B_); c = V3(0, (A_[4] + B_[4]) / 2, (A_[0] + B_[0]) / 2); [facet(B, W0, p[i] * k, p[i + 1] * k, q[i] * k, q[i + 1] * k, f, c, 3.5, .24) for i in range(4) for k in (V3(1, 1, 1), m)]; [facet(B, W0, p[i], p[i] * m, q[i], q[i] * m, f, c, 3.5, .24) for i in (0, 4)]
OAR = np.array([  # along the tail; the meat: width, depth; the outline: how far up, how far down, thickness there
    (0, 8.6, 11.8, 6.1, 6.3, 3.6), (.14, 7.9, 10.8, 5.8, 5.4, 3), (.3, 6.4, 8.6, 4.7, 4.2, 2.2), (.5, 4.5, 6.2, 3.5, 3.0, 1.6), (.7, 3.0, 4.2, 2.4, 2.0, 1.1), (.88, 1.8, 2.4, 1.4, 1.1, .8), (1, .8, 1.0, .6, .5, .6)])
def tail_(B, pts, n=2):
    """a long ordinary tail: muscle that thins evenly to a point, no oar and no comb. A meat box and a plate cut to one clean outline for each step"""
    P = [V3(*p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; path = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P[i - 1:i + 3]; path.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    path.append(P[-2]); run = np.r_[0, np.cumsum([np.linalg.norm(q - p) for p, q in zip(path, path[1:])])]; tot = run[-1]; up = V3(0, 1, 0); at_ = lambda s, j: np.interp(s / tot, OAR[:, 0], OAR[:, j])
    for i, (p, q) in enumerate(zip(path, path[1:])):
        L = float(np.linalg.norm(q - p)); u = (q - p) / L; up = unit(up - u * (up @ u)); Fr = Frame(p, np.stack([np.cross(up, u), up, u], 1)); s0, s1 = run[i], run[i + 1]; sm = (s0 + s1) / 2; top, low = max(at_(s0, 3), at_(s1, 3)) + .1, max(at_(s0, 4), at_(s1, 4)) + .1
        def f(X, _, ax, s0=s0, blade=False):
            x, y, z = np.moveaxis(X, -1, 0); s = s0 + z; T_, B_ = at_(s, 3), at_(s, 4); h = np.where(y > 0, y / T_, y / B_); c = hide(np.stack([x, y + P[1][1], P[1][2] + s], -1), h, 20 - P[1][2] - s, belly=-.42, half=5)          # the same skin as the trunk, so that no seam shows where they meet
            flat = np.clip((s / tot - .1) / .2, 0, 1) * np.clip((1 - s / tot) / .3, 0, 1); c = c * (1 - .2 * np.exp(-((h - .02) / .08) ** 2) * flat + .12 * np.exp(-((h - .24) / .12) ** 2) * flat)[..., None]
            if blade: c = put(c, (y > T_) | (y < -B_), NOT)
            return c * .85 if ax == 2 else c
        w, d = at_(sm, 1), min(at_(sm, 2), 2 * min(at_(s1, 3), at_(s1, 4))); block(B, Fr, (0, 0, L / 2), (w, d, L + w * .2), np.eye(3), f, 3.5); block(B, Fr, (0, (top - low) / 2, L / 2), (at_(sm, 5), top + low, L + .6), np.eye(3), lambda X, d_, ax, f=f: f(X, d_, ax, blade=True), 4)
def neck_(B, pts, widths, depths, n=4):
    """two crossed boxes for each step, as in the concept; here the ends are painted as folds: lit ends made a ladder of the throat"""
    P = [V3(*p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; path = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P[i - 1:i + 3]; path.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    path.append(P[-2]); k = np.linspace(0, 1, len(path)); kw = np.linspace(0, 1, len(widths)); W, D_ = np.interp(k, kw, widths), np.interp(k, kw, depths); up = V3(0, 1, 0); run = 0
    for i, (p, q) in enumerate(zip(path, path[1:])):
        L = float(np.linalg.norm(q - p)); u = (q - p) / L; up = unit(up - u * (up @ u)); w, d = (W[i] + W[i + 1]) / 2, (D_[i] + D_[i + 1]) / 2
        def f(X, _, ax, run=run, d=d):
            h = X[..., 1] / (d / 2); s = run + X[..., 2]; c = hide(np.stack([X[..., 0], X[..., 1], s], -1), h, s)
            low = np.clip((-h - .1) / .4, 0, 1); cord = np.exp(-((np.abs(X[..., 0]) - .9 - .25 * np.sin(s * .5)) / .22) ** 2) * low          # two long cords under the throat, along the neck and not across it
            c = c * (1 - .16 * cord)[..., None]; return c * (.86 - .22 * low)[..., None] if ax == 2 else c
        e = min(w, d) * .2; [block(B, Frame(p, np.stack([np.cross(up, u), up, u], 1)), (0, 0, L / 2), (w_, d_, L + 2 * e_), np.eye(3), f, 3.5) for w_, d_, e_ in ((w * .72, d, e), (w, d * .72, e / 2))]; run += L
    return path
TAIL = [(0, 31.8, 13), (0, 32, 28), (0, 31.2, 44), (0, 30.4, 60), (0, 30.6, 77), (0, 32.4, 95)]
ARM, FOREARM = 7.6, 4.9                            # humerus and forearm to scale; the forearm is well under the upper arm
def arm(B, k, wrist, down=(0, -1, -.2), flex=0.0):
    """short and stout. The palms face each other; the thumb is the front one and bears a claw longer than the forearm"""
    sh = V3(k * 5.0, 26.8, -14.6); el, wr = bend(sh, V3(*wrist), ARM, FOREARM, (k * .5, -.35, 1)); front = (0, .2, -1); mix_ = lambda a, b, t: a + (b - a) * t
    meat(B, sh, el, front, ((-.34, 4.4, 6.6), (.3, 5.2, 6.8), (1.06, 3.6, 4.2)), k, end=1, size=1); rod(B, el - unit(wr - el) * .9, mix_(el, wr, .7), front, 3.6, 4.2, k, True, 5, start=1); rod(B, mix_(el, wr, .5), wr, front, 2.9, 3.3, k, True, 5, end=1)
    dn = unit(V3(*down)); fw = unit(V3(0, 0, -1) - dn * (V3(0, 0, -1) @ dn)); hd = wr + dn * 2.5; rod(B, wr, hd, fw, 2.1, 3.5, k, False, 6)
    for o, L1, L2, w in ((-.2, 1.7, 1.5, 1.05), (1.1, 1.45, 1.2, .9)):
        a = hd - fw * o * 1.1; b = a + unit(dn + fw * .16) * L1; c = b + unit(dn - fw * (.2 + flex)) * L2; rod(B, a - dn * .4, b, fw, w, w, k, False, 6, end=1); rod(B, b, c, fw, w * .9, w * .9, k, False, 6); u = unit(dn - fw * (.3 + flex)); claw(B, (c - u * .2, c + u * 1.1 - fw * .1, c + u * 1.9 - fw * .7), (w * .72, w * .46), (w * .9, w * .6), fw, .16)
    t0 = hd - dn * .9 + fw * 1.2; t1 = t0 + unit(fw + dn * .7) * 1.9; rod(B, t0 - fw * .5, t1, dn, 1.5, 1.6, k, False, 6, end=1)          # the thumb and its claw: 31 cm of bone, a quarter more with its horn
    x_, y_ = unit(fw * .75 + dn * .66), unit(dn * .75 - fw * .66); pts = [t1 + x_ * p + y_ * q for p, q in ((-.3, 0), (1.1, .05), (2.3, .6), (3.2, 1.65), (3.55, 2.9), (3.35, 4.2))]; claw(B, pts, (1.3, 1.12, .92, .68, .42), (2.4, 2.1, 1.7, 1.2, .65), unit(x_ - y_), .2)
def leg(B, k, foot=None, tilt=32, turn=0):
    hip, knee, hock, foot = S.leg_at(k, foot, tilt); hip = hip * (.86, 1, 1); fwd = (0, .2, -1); mix_ = lambda a, b, s: a + (b - a) * s; turn_ = rot(turn, 0, 0)
    meat(B, hip, knee, fwd, ((-.1, 4.6, 10.5), (.24, 7.6, 14.6), (1.02, 5.2, 7.2)), k, end=1, size=1, lift=.02); u_ = unit(unit(knee - hip) + unit(knee - hock)); rod(B, knee + u_ * .5 - unit(hock - hip) * 1.8, knee + u_ * .5 + unit(hock - hip) * 1.8, fwd, 4.4, 4, k, False, lift=.1)
    shin = unit(hock - knee); back = -unit(V3(*fwd) - shin * (V3(*fwd) @ shin)); meat(B, knee, hock, fwd, ((-.04, 4.8, 6.6), (.26, 5.5, 8.0), (1.02, 3.3, 3.8)), k, start=1, lift=.04, cord=1)
    heel = hock + back * 1.9; T0 = mix_(knee, hock, .42) + back * 2.9; Fr, L_ = axes(T0, heel + shin * .7, fwd); block(B, Fr, (0, 0, L_ / 2), (1.5, 1.4, L_ + .4), np.eye(3), sinew(L_, 1.5, 1.4), 5)
    rod(B, mix_(knee, hock, .9) + back * .3, mix_(hock, foot, .2) + back * .3, fwd, 4, 4.6, k, True, 5, start=1, end=1, lift=.06, knob=((.5, .1, 1.2),)); rod(B, hock, foot, fwd, 3.5, 3.5, k, False, 5, scutes=1.35, lift=.05, cord=1, rays=1, knob=((.93, .1, 1),))
    out_ = lambda x, y, z: foot + turn_ @ V3(x, y, z); flat_ = turn_ @ V3(0, 1, 0)
    for dx, L in ((-3.1, 6.8), (0, 8.6), (3.1, 6.6)):
        a, b = out_(dx * .5, -.05, -.6), out_(dx, -.45, -L * .72); rod(B, foot + (0, .3, .2), a, flat_, 2.5, 2.4, k, False, 5, scutes=.7, lift=.05); rod(B, a, b, flat_, 2.2, 1.9, k, False, 5, scutes=.7, lift=.05, knob=((.55, 0, .7),)); claw(B, (b, b + turn_ @ V3(dx * .12, -.2, -1.5), b + turn_ @ V3(dx * .16, -.7, -2.7)), (1.4, .85), (1.05, .7), flat_, .16)          # flat claws, little curved
    up_ = unit(hock - foot); beh = -unit(V3(*fwd) - up_ * (V3(*fwd) @ up_)); h0 = foot + up_ * 2.4 + V3(-k * 1.3, 0, 0) + beh * .8; h1 = V3(*h0) + V3(-k * 1.0, 0, 1.9); h1[1] = 1.7; rod(B, h0, h1, (0, 1, 0), 1.6, 1.5, k, False, 5, scutes=.7, lift=.08); claw(B, (h1 - (h1 - h0) * .1, h1 + V3(-k * .3, -1.0, 1.0)), (.9,), (1.0,), (0, 1, 0), .2)          # the first toe, long for a hunter's: it nearly bears weight
def creature(neck, head_at, aim, jaw=0.0, wrists=None, down=(0, -1, -.2), flex=0.0, legs=None, tail=None, eye="hollow"):
    B = Beast(); trunk(B); path = neck_(B, neck, [8.6, 8.4, 7.2, 5.9, 4.8, 3.9], [10.4, 10.2, 8.6, 7.1, 5.8, 4.6]); tail_(B, tail or TAIL)
    for k in (-1, 1): leg(B, k, *(legs[k] if legs else ())); arm(B, k, (wrists or {}).get(k, (k * 4.6, 17.6, -12.6)), down, flex)
    head(B, V3(*head_at), aim, jaw, path[-1], eye); return B
STEP = {-1: ((-5.4, 1.5, -4.5), 24), 1: ((5.4, 1.5, 7.0), 40)}
POSES = dict(
    stand=dict(neck=[(0, 30.0, -15), (0, 30.8, -21), (0, 33.8, -25), (0, 38, -26.4), (0, 41.4, -28.8), (0, 42.4, -32.2)], head_at=(0, 41.1, -33.2), aim=(-14, 0, 0), jaw=0, legs=STEP),
    look=dict(neck=[(0, 30.0, -15), (0, 30.8, -21), (.3, 34, -24.6), (1.2, 38.4, -25.8), (2.2, 42, -28), (3, 43.2, -31)], head_at=(3.2, 42, -31.8), aim=(-10, 68, 0), jaw=0, legs=STEP, eye="pinpoint"),
    fish=dict(neck=[(0, 30.0, -15), (0, 30.4, -21), (0, 31.2, -26.2), (0, 30.8, -31.6), (0, 28, -35.8), (0, 24.4, -38)], head_at=(0, 23, -37.8), aim=(-46, 0, 0), jaw=17, wrists={-1: (-4.6, 18, -17), 1: (4.6, 18.4, -15)}, down=(0, -.8, -.7), legs=STEP),
    low=dict(neck=[(0, 30.0, -15), (0, 30.6, -21), (0, 32, -26), (0, 33, -31), (0, 31.6, -35.6), (0, 28.6, -38.4)], head_at=(0, 27.4, -38.5), aim=(-40, 0, 0), jaw=17, legs=STEP),
    gape=dict(neck=[(0, 30.0, -15), (0, 31.2, -21), (0, 34.4, -25), (0, 38.4, -27), (0, 41.2, -30.2), (0, 41.6, -33.8)], head_at=(0, 40.4, -34.8), aim=(4, 0, 0), jaw=30, wrists={-1: (-5, 21, -19), 1: (5, 21, -19)}, down=(0, -.5, -1), legs=STEP))
def build(pose, coat="bank"): S.wear(coat); return creature(**POSES[pose])
def one(j):
    pose, coat, near, yaw, pitch, W, H = j[:7]; B = build(pose, coat); it = S.parts(B, near); s, x, y = S.camera(it, yaw, pitch, W, H, .05) if len(j) < 8 else j[7]; return kit.shot(it, yaw, pitch, s, x, y, W, H, sky=(150, 160, 160)).convert("RGB")
def many(J):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as p: return list(p.map(one, J))
