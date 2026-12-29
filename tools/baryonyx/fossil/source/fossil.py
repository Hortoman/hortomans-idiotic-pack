"""The fossil Baryonyx in full: head, arms with the palms facing each other, four readings of the same skeleton, and a mix of them.
Each reading leans on a published idea and a living animal; the bones stay the same in all.
    uv run --with pillow --with numpy --with scipy python fossil.py count | sheet <out> | heads <out> | big <look> <pose> <yaw> <pitch> <out> [near]"""
import sys, math
import numpy as np
import fossil_body as F
from fossil_body import S, C, kit, Image, NOT, V3, unit, rot, Frame, block, facet, rod, meat, claw, bend, ramp, hexs, smooth, lattice, put, scale_, jat, at, Beast, GUM, BARE
F.SCALE = .97                                      # the skull is about 95 cm and the whole animal 7.5 to 10 m: at 7.5 m this would be .91; the rest is licence
TRUNK0, RING0, JAW0, HIDE, FACE = F.TRUNK.copy(), F.RING.copy(), F.JAW.copy(), F.hide, F.face
W0 = Frame((0, 0, 0), np.eye(3))
S.COATS["heron"] = (hexs("12161a", "1f262c", "323c44", "4b5860", "66747b", "859194", "a9b0ae"), hexs("77746c", "98958b", "b7b4a8", "d0cdc1", "e4e1d6", "f1efe6"), hexs("0a0c0e", "101316", "181c20", "22272b"), hexs("1c2125", "30373c", "485157", "626b6f", "80878a", "a6aaa8"))
S.COATS["frigate"] = (hexs("0f0e0f", "1a1919", "292726", "3b3834", "524c45", "6c655b", "8d8575"), hexs("5e5548", "7f7462", "a0947e", "bdb199", "d6cbb3", "e9e0cb"), hexs("080808", "0e0d0d", "151413", "1f1d1b"), hexs("1b1918", "2e2a27", "453f39", "5e574e", "7b7265", "9d9382"))
S.COATS["bear"] = (hexs("16100c", "271c14", "3d2c1f", "57402c", "735639", "927150", "b3946c"), hexs("5f4b38", "80674d", "a08466", "bb9f7f", "d3b999", "e7d3b7"), hexs("0b0806", "130e0a", "1c150f", "281e16"), hexs("231a13", "3a2c20", "554231", "705a44", "8d745a", "ab9274"))
S.COATS["caiman"] = (hexs("15160d", "252615", "3a3a20", "55522e", "726c3f", "918855", "b3a873"), hexs("6a6344", "8a8159", "aaa072", "c5bb8c", "dcd3a7", "eee7c4"), hexs("0a0a06", "12120a", "1b1b10", "272617"), hexs("22210f", "39371d", "544f2d", "6f6840", "8d8456", "ada375"))
S.ACCENT.update(heron=(150, 52, 40.), frigate=(196, 52, 30.), bear=(158, 92, 44.), caiman=(196, 98, 34.))
LOOK = "base"
LOOKS = dict(base="bank", heron="heron", pouch="frigate", bear="bear", sail="caiman", mix="shore")
S.COATS["shore"] = (hexs("14130f", "232019", "383329", "514a3b", "6e6551", "8c826b", "ada389"), hexs("6d6454", "8f8571", "afa58f", "cac0a9", "dfd6c0", "eee7d5"), hexs("0a0908", "13110e", "1d1a15", "28241d"), hexs("221e18", "38332a", "524b3e", "6f6655", "8c826d", "ada28b"))
S.ACCENT.update(shore=(176, 78, 34.)); HAS = dict(crest=("heron", "mix"), pouch=("pouch", "mix"), hump=dict(bear=1.0, mix=.55))

# ---- paint of each reading, over the common skin. `belly` tells the part: limbs -3, trunk -.4, tail -.42, neck -.36
def hide(X, h, s, belly=-.36, **kw):
    x, y, z = np.moveaxis(X, -1, 0); q = np.abs(x); wob = smooth(x, y, z, 2.4, 51) - .5
    if LOOK in ("heron", "pouch", "bear"): kw["bars"] = .25 * kw.get("bars", 1.0)
    c = HIDE(X, h, s, belly=belly, **kw); neck, trunk, tail, limb = belly == -.36, belly == -.4, belly == -.42, belly < -1; dark = ramp(C.SLATE, np.clip(.16 + .2 * wob, .02, .99))
    mix = lambda c, k, d: c * (1 - np.clip(k, 0, 1)[..., None]) + d * np.clip(k, 0, 1)[..., None]
    if LOOK in ("heron", "mix"):
        if neck: c = mix(c, .85 * ((np.abs(q - 1.15 - .25 * np.sin(s * .7)) < .34) & (np.mod(s + 1.2 * wob, 2.1) < 1.25) & (h < -.35)), dark); c = mix(c, .75 * np.clip((h - .72) / .2, 0, 1), dark)
        if trunk or tail: c = mix(c, (.55 if LOOK == "heron" else .62) * np.exp(-((h - .02 + .2 * wob) / .16) ** 2), dark)
    if LOOK == "pouch" and trunk: c = mix(c, .55 * np.clip((smooth(x, y, z, 3.4, 5) - .5) * 5, 0, 1) * np.exp(-((h + .15) / .3) ** 2), ramp(C.PALE, .5 + .3 * wob))
    if LOOK in ("bear", "mix"):
        if trunk: c = c * (1 + (.34 if LOOK == "bear" else .24) * np.exp(-((z + 6) / 8) ** 2) * np.clip((h - .05) / .4, 0, 1) * (.6 + .8 * smooth(x, y, z, .8, 5)))[..., None]
        if limb: c = c * .8
    if LOOK == "sail":
        if trunk or tail: b = np.clip(np.sin(z * .42 + 1.9 * wob + .5 * h) * 3 - 1.5, 0, 1) * np.clip((h + .35) / .3, 0, 1); c = mix(c, .62 * b, dark)
        if limb: c = mix(c, .5 * np.clip(np.sin(s * 1.5 + 2 * wob) * 3 - 1.6, 0, 1), dark)
        if neck: c = mix(c, .55 * np.clip(np.sin(s * .8 + 1.6 * wob) * 3 - 1.6, 0, 1) * np.clip((h + .2) / .3, 0, 1), dark)
    return c
F.hide = S.hide = hide
def face(P, d=None, ax=None):
    c = FACE(P, d, ax); x, y, z = np.moveaxis(P, -1, 0); s = -z; q = np.abs(x); side = q > at(s, 1) * .5; wob = smooth(x, y, z, 1.3, 23) - .5; mix = lambda c, k, d: c * (1 - np.clip(k, 0, 1)[..., None]) + d * np.clip(k, 0, 1)[..., None]
    far = np.clip((np.hypot(s - 4.9, y - 2.72) - 1.15) / .3, 0, 1); dark = ramp(C.SLATE, np.clip(.14 + .2 * wob, .02, .99)); pale = ramp(C.PALE, np.clip(.62 + .4 * wob, .02, .99))
    if LOOK in ("heron", "mix"): top = np.clip((y - (3.15 - .2 * (s - 5)) + .5 * wob) / .3, 0, 1) * (s < 13); c = mix(c, .8 * top * far, dark); c = mix(c, .62 * np.clip((2.35 - .13 * (s - 5) - y + .5 * wob) / .4, 0, 1) * side * far * np.clip((13 - s) / 4, 0, 1) * (y > at(s, 3) + .55), pale)
    if LOOK == "pouch": c = mix(c, .6 * np.clip((1.35 - y + .4 * wob) / .5, 0, 1) * side * far * np.clip((9 - s) / 2.5, 0, 1), C.ACCENT * (.5 + .5 * smooth(x, y, z, .6, 3))[..., None])
    if LOOK == "bear": lum = c.mean(-1); c = mix(c, .4 * np.clip((s - 9) / 4, 0, 1) * (lum > 42), pale * .8)
    if LOOK == "sail": c = mix(c, .6 * np.clip(np.sin(s * 1.9 + 2.2 * wob) * 3 - 1.4, 0, 1) * side * np.clip((s - 7) / 1.5, 0, 1), dark)
    return c
F.face = face

def bar(B, fr, a, b, w, t, f, res=7, lap=.12):
    a, b = V3(*a), V3(*b); l = unit(b - a); x_ = unit(np.cross(V3(0, 1, 0), l)); block(B, fr, (a + b) / 2, (w, t, np.linalg.norm(b - a) + lap), np.stack([x_, np.cross(l, x_), l], 1), f, res)
def horny(P, d, ax):
    """horn over bone: fine growth lines, a warm edge"""
    x, y, z = np.moveaxis(P, -1, 0); k = np.clip(.55 + .5 * (smooth(x, y, z, .9, 4) - .5) + .12 * np.sign(np.sin(y * 9 + 1.5 * np.sin(z))), .1, 1)[..., None]; return C.ACCENT * (.45 + .6 * k)
# ---- the parts of each reading on the head, in the axes of the skull (s from the nape to the tip = -z)
def crest(B, F_):
    """a sheath of horn on the low bony crest: how far it went beyond the bone, nobody knows. Dark, worn, with colour in its middle only"""
    p = [(12.4, 1.7), (8.6, 4.0), (6.8, 4.95), (5.0, 5.35), (3.0, 5.0)]
    def f(P, d, ax):
        x, y, z = np.moveaxis(P, -1, 0); s = -z; top = np.interp(s, [a for a, _ in p][::-1], [b for _, b in p][::-1]); e = np.clip(top - y, 0, 2); g = np.exp(-((e - .85) / .42) ** 2) * np.clip((11.5 - s) / 3, 0, 1); n = smooth(x, y, z, .7, 4); gr = np.where(np.mod(s * 1.3 - y * 1.1 + .4 * n, 1) < .16, .74, 1)
        return (ramp(C.DUST, np.clip(.2 + .3 * n + .3 * (e < .2), .02, .99)) * (1 - g)[..., None] + C.ACCENT * (.55 + .5 * n)[..., None] * g[..., None]) * gr[..., None]
    for (s0, y0), (s1, y1) in zip(p, p[1:]): bar(B, F_, (0, y0 - .62, -s0), (0, y1 - .62, -s1), .34, 1.24, f, 9, .4)
def horns(B, F_):
    """the low horn before the eye with its sheath, and the knob behind the eye that its neighbour Ceratosuchops had: a brow of bone, not two antennae"""
    def f(P, d, ax): x, y, z = np.moveaxis(P, -1, 0); n = smooth(x, y, z, .6, 4); return ramp(C.DUST, np.clip(.3 + .4 * (n - .5) + .16 * (y - 3.6), .02, .99)) * np.where(np.mod(y * 2.2 + .5 * n, 1) < .2, .7, 1)[..., None]
    for k in (-1, 1):
        for a, b, w, t_ in (((1.2, 3.2, -8.0), (1.5, 4.15, -6.2), .9, 1.1), ((1.5, 4.1, -6.4), (1.72, 4.75, -5.0), .75, .8), ((1.95, 4.0, -3.9), (2.3, 4.1, -2.2), .85, .85), ((2.3, 4.1, -2.4), (2.3, 4.2, -1.1), .6, .6)): bar(B, F_, (k * a[0], *a[1:]), (k * b[0], *b[1:]), w, t_, f, 9)
def pouch(B, G, k_):
    """skin between the two halves of the lower jaw, that could spread apart; k_ is how full"""
    T = [(12.8, .6, .2), (8.6, 1.9, 2.4), (3.4, 2.6, 3.5), (-2.2, 2.0, 1.0)]; w_ = .8 + .28 * k_
    def pts(s, hw, dp): b = jat(max(s, -.9), 3); u = jat(max(s, -.9), 1) * .86; return V3(u, b + .45, -s), V3(max(u, hw * w_), b - .42 * dp * k_, -s), V3(hw * .55 * w_, b - dp * k_, -s)
    def f(P, d, ax):
        x, y, z = np.moveaxis(P, -1, 0); fold = np.sin((np.abs(x) * 1.2 - y) * 4.2 + 1.2 * np.sin(z * .5)); n = smooth(x, y, z, 1.1, 8); e = np.clip((-z + 1) / 13, 0, 1); T_ = .62 + .16 * fold * (1.3 - .7 * min(k_, 1)) + .5 * (n - .5) - .25 * e
        vein = np.abs(smooth(x, y, z, 2.1, 33) - .5) < .018; c = C.ACCENT * np.clip(T_, .2, 1.15)[..., None]; c = np.where(vein[..., None], c * .66, c); rim = np.clip((jat(np.clip(-z, -.9, 19), 3) + .55 - y + .5 * (n - .5)) / .7, 0, 1) * np.clip((-z + 3.2) / 2.4, 0, 1); rim = (rim * rim * (3 - 2 * rim) * (1 if LOOK == "pouch" else float(np.interp(k_, (.45, 1.1), (.22, 1)))))[..., None]; back = np.clip((-z - 1) / 7, 0, 1)[..., None]; return c * rim + (ramp(C.PALE, np.clip(.5 + .3 * (n - .5), .02, .99)) * back + ramp(C.SLATE, np.clip(.45 + .3 * (n - .5), .02, .99)) * (1 - back)) * (1 - rim)
    m = V3(-1, 1, 1)
    for a, b in zip(T, T[1:]):
        p, q = pts(*a), pts(*b); c = V3(0, (p[0][1] + p[2][1]) / 2, (p[0][2] + q[0][2]) / 2)
        for k in (V3(1, 1, 1), m): [facet(B, G, p[i] * k, p[i + 1] * k, q[i] * k, q[i + 1] * k, f, c, 7, .12, .2) for i in (0, 1)]
        facet(B, G, p[2], p[2] * m, q[2], q[2] * m, f, c, 7, .12, .2)
def tuft(L, seed):
    """one short dense layer of filaments that lies back, its end ragged"""
    def f(P, d, ax):
        z = d[..., 2] / L + .5; o = d[..., 0] if ax != 0 else d[..., 1]; i = np.floor(o * 5); r = lattice(np.stack([i, 0 * i + seed, 0 * i], -1), 3); c = ramp(C.SLATE, np.clip(.1 + .2 * r + .3 * z, .02, .99)); return put(c, z > .62 + .38 * r, NOT)
    return f

# ---- the arm. The palms face each other and could not be turned down (Senter and Sullivan 2019 for Dilophosaurus and other hunters): the hand goes on from the forearm, thumb on top, and the fingers close inwards
def arm(B, k, wrist=None, hand=(-.12, -.34, -1), flex=0.0, mus=1.0):
    sh = V3(k * 5.0, 26.8, -14.6); el, wr = bend(sh, V3(*(wrist or (k * 5.2, 18.6, -15.4))), F.ARM, F.FOREARM, (k * .5, -.35, 1)); up = V3(0, 1, 0); mx = lambda a, b, t: a + (b - a) * t
    meat(B, sh, el, (0, .2, -1), ((-.34, 4.4 * mus, 6.6 * mus), (.3, 5.2 * mus, 6.8 * mus), (1.06, 3.6 * mus, 4.2 * mus)), k, end=1, size=1); rod(B, el - unit(wr - el) * 1.1, mx(el, wr, .72), up, 3.6 * mus, 4.2 * mus, k, True, 5, start=1); rod(B, mx(el, wr, .5), wr, up, 2.5 * mus, 3.2 * mus, k, False, 5, end=1)
    d = unit(V3(hand[0] * k, hand[1], hand[2])); m = V3(-k, 0, 0); m = unit(m - d * (m @ d)); t = np.cross(d, m); t = t if t[1] > 0 else -t          # along the hand, towards the palm, towards the thumb
    hd = wr + d * 2.5; rod(B, wr - d * .3, hd, t, 1.9, 3.5, k, False, 6, end=1)
    for o, L1, L2, w in ((.15, 1.8, 1.6, 1.05), (-1.15, 1.45, 1.25, .9)):
        a = hd + t * o; b = a + unit(d + m * .05 - t * .06) * L1; u = unit(d + m * (.42 + flex) - t * .1); c = b + u * L2; rod(B, a - d * .4, b, t, w, w, k, False, 6, end=1); rod(B, b, c, t, w * .9, w * .9, k, False, 6); v = unit(d + m * (.8 + flex) - t * .16); e = c + v * 1.2; claw(B, (c - v * .2, e, e + unit(d * .6 + m * (1.1 + flex) - t * .3) * 1.05), (w * .8, w * .55), (w * .76, w * .5), m, .16)
    # the thumb stands apart from the fingers; its claw, 31 cm of bone plus horn, curves in and over the palm
    B.arms = {**getattr(B, 'arms', {}), k: (sh, el, wr, hd, hd - d * 1.1 + t * 1.25)}; t0 = hd - d * 1.1 + t * 1.25; x_ = unit(d * .86 + t * .5); t1 = t0 + x_ * 1.9; rod(B, t0 - x_ * .5, t1, t, 1.6, 1.5, k, False, 6, end=1); y_ = unit(m * .62 - t * .78); y_ = unit(y_ - x_ * (y_ @ x_)); claw(B, [t1 + x_ * p + y_ * q for p, q in ((-.3, 0), (1.2, .02), (2.5, .5), (3.5, 1.45), (4.0, 2.7), (3.9, 3.9))], (1.3, 1.12, .92, .68, .42), (2.4, 2.1, 1.7, 1.2, .65), unit(y_), .2)

def neck_(B, pts, W_, D_, n=3, mane=False):
    """a smooth tube through the points; gives back its last frame"""
    P = [V3(*p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; path = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P[i - 1:i + 3]; path.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    path.append(P[-2]); k = np.linspace(0, 1, len(path)); kw = np.linspace(0, 1, len(W_)); W, D = np.interp(k, kw, W_), np.interp(k, kw, D_); up = V3(0, 1, 0); run = 0
    for i, (p, q) in enumerate(zip(path, path[1:])):
        L = float(np.linalg.norm(q - p)); u = (q - p) / L; up = unit(up - u * (up @ u)); w, d = (W[i] + W[i + 1]) / 2, (D[i] + D[i + 1]) / 2; Fr = Frame(p, np.stack([np.cross(up, u), up, u], 1))
        def f(X, _, ax, run=run, d=d):
            h = X[..., 1] / (d / 2); s = run + X[..., 2]; c = F.hide(np.stack([X[..., 0], X[..., 1], s], -1), h, s); low = np.clip((-h - .1) / .4, 0, 1); cord = np.exp(-((np.abs(X[..., 0]) - .9 - .25 * np.sin(s * .5)) / .22) ** 2) * low; c = c * (1 - .16 * cord)[..., None]; return c * (.86 - .22 * low)[..., None] if ax == 2 else c
        e = min(w, d) * .22; [block(B, Fr, (0, 0, L / 2), (w_, d_, L + 2 * e_), np.eye(3), f, 3.5) for w_, d_, e_ in ((w * .72, d, e), (w, d * .72, e / 2))]; run += L
        if mane and i > 3: block(B, Fr, (0, d / 2 + .25, L * .5 - 1), (1.5 - .05 * i, 1.0, L + 2.4), rot(-7, 0, 0), tuft(-(L + 2.4), i), 5)
    return path
def sail(B):
    """the low sail of its cousin Suchomimus, highest over the hips"""
    p = [(-10, 37.2), (-4, 40.0), (3, 42.4), (10, 43.6), (17, 43.0), (24, 40.8), (31, 38.0), (37, 36.0)]
    def f(P, d, ax):
        x, y, z = np.moveaxis(P, -1, 0); e = np.clip((y - np.interp(z, [a for a, _ in p], [b for _, b in p]) + 3.4) / 3.2, 0, 1); rib = np.mod(z * .62 + .02 * y, 1); n = smooth(x, y, z, 2, 5); b = np.clip(np.sin(z * .42) * 3 - 1.5, 0, 1); c = ramp(C.SLATE, np.clip(.42 + .4 * (n - .5) + .1 * (rib > .3), .02, .99)) * (1 - .5 * b)[..., None]; g = (np.clip(e - .25, 0, 1) * (.75 + .3 * n) * (1 - .7 * b))[..., None]; return (c * (1 - g) + C.ACCENT * (.55 + .5 * n)[..., None] * g) * np.where(rib < .16, .72, 1)[..., None]
    for (z0, y0), (z1, y1) in zip(p, p[1:]): bar(B, W0, (0, y0 - 2.6, z0), (0, y1 - 2.6, z1), 1.3, 5.2, f, 4, .5)
BODY = dict(base=(1, 1), heron=(.9, .92), pouch=(1, 1), bear=(1.2, 1.22), sail=(1.02, 1.0), mix=(1.08, 1.1))          # neck: width, depth
def creature(neck, head_at, aim, jaw=0.0, wrists=None, hand=(-.12, -.34, -1), flex=0.0, legs=None, tail=None, eye="hollow", tilt=0, full=.55):
    B = Beast(); T = TRUNK0.copy()
    hk = HAS["hump"].get(LOOK, 0); T[:, 1] += np.array((0, 1.2, 3.8, 5.2, 4.2, 2.0)) * hk; T[:, 3] *= 1 + np.array((0, .04, .1, .16, .18, .2)) * hk; F.RING = S.RING = RING0.copy(); F.JAW = JAW0.copy()
    if LOOK == "bear": F.RING[:5, 2] += (.75, .85, .75, .45, .15); F.RING[:2, 1] += (.2, .2); F.JAW[:4, 3] -= (.5, .7, .6, .25)          # the deep back of the skull as its describers drew it in 1997; doubted since 1998
    F.TRUNK = S.TRUNK = T; M = rot(tilt, 0, 0); S.TRUNK_R = M; w, d = BODY[LOOK]; F.trunk(B); wn, dn = [np.array(a) for a in ((8.8, 8.6, 7.6, 6.5, 5.6, 4.9), (10.6, 10.4, 9.2, 7.9, 6.9, 5.9))]; g = np.linspace(1, .25, 6); path = neck_(B, neck, wn * (1 + (w - 1) * g), dn * (1 + (d - 1) * g), mane=LOOK == "heron"); F.tail_(B, tail or F.TAIL)
    if LOOK == "sail": sail(B)
    n0 = B.n; [F.leg(B, k, *(legs[k] if legs else ())) for k in (-1, 1)]; B.legs = (n0, B.n); [arm(B, k, (wrists or {}).get(k), hand, flex, 1 + .2 * hk) for k in (-1, 1)]
    H = V3(*head_at); F.head(B, H, aim, jaw, path[-1], eye); R = rot(*aim); a = math.radians(jaw); J = V3(0, .1, .3); Q = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); F_ = Frame(H, R, F.SCALE); G = Frame(F_.out(J - Q @ J), R @ Q, F.SCALE)
    if LOOK in HAS["crest"]: crest(B, F_)
    if LOOK == "heron":
        for i, (x, y, L, p) in enumerate(((0, 3.6, 5.4, 16), (-.6, 3.2, 4.4, 22), (.6, 3.2, 4.4, 22))): block(B, F_, V3(x, y - .5, 1.2 + L * .2), (1.3, .5, L), rot(p, 0, 0), tuft(L, 40 + i), 7)
    if LOOK == "sail": horns(B, F_)
    if LOOK in HAS["pouch"]: pouch(B, G, full * (1 if LOOK == "pouch" else .8))
    B.tilt = M; S.TRUNK_R = np.eye(3); return B
def parts(B, near=False):
    """as in the other files; the body leans over the hips, the legs stay on the ground"""
    p = V3(0, 31.5, 8); out = []
    for n, (R, t, cs) in zip(B.m.b, S.D.items(B.m, {})):
        i = int(n[1:])
        if near and i <= B.first: continue
        out.append((R, t, cs) if B.legs[0] < i <= B.legs[1] else (B.tilt @ R, B.tilt @ (np.asarray(t) - p) + p, cs))
    return out
STEP = F.STEP; P0 = F.POSES
POSES = dict(
    stand=dict(neck=P0["stand"]["neck"], head_at=(0, 40.7, -33.4), aim=(-12, 0, 0), legs=STEP),
    gape=dict(neck=P0["gape"]["neck"], head_at=(0, 40.2, -35), aim=(4, 0, 0), jaw=28, legs=STEP, full=.8),
    still=dict(neck=[(0, 30, -15), (0, 31.6, -21), (0, 36.6, -24.2), (0, 43, -23.4), (0, 47.6, -25.4), (0, 48.4, -29)], head_at=(0, 46.8, -30), aim=(-36, 0, 0), legs=STEP, eye="pinpoint"),
    show=dict(neck=[(0, 30, -15), (0, 31.6, -21), (0, 36, -25), (0, 41, -26.6), (0, 44.4, -29.4), (0, 45.2, -33)], head_at=(0, 44, -34), aim=(16, 0, 0), jaw=9, legs=STEP, full=1.45, tilt=8),
    dig=dict(neck=[(0, 30.6, -15), (0, 31.6, -21), (0, 33.4, -26.4), (0, 34.4, -31.4), (0, 34, -36), (0, 32.4, -39.4)], head_at=(0, 31, -40), aim=(-6, 0, 0), wrists={-1: (-5.2, 17.4, -17), 1: (5.2, 20, -14)}, hand=(-.1, -.5, -1), flex=.25, legs={-1: ((-6, 1.5, -7), 24), 1: ((6, 1.5, 9), 44)}, tilt=-20, tail=[(0, 31.8, 13), (0, 31, 28), (0, 28, 44), (0, 23, 59), (0, 18, 75), (0, 15, 93)]),
    stalk=dict(neck=[(0, 30, -15), (0, 30.6, -21), (0, 32.2, -26.4), (0, 32.8, -31.6), (0, 31.6, -36.4), (0, 29.6, -39.6)], head_at=(0, 28.2, -40), aim=(-4, 0, 0), jaw=8, legs=STEP, tilt=-9, tail=[(0, 31.8, 13), (0, 31.6, 28), (0, 29.6, 44), (0, 27, 60), (0, 25.6, 77), (0, 26, 95)]))
OWN = dict(base="gape", heron="still", pouch="show", bear="dig", sail="stalk", mix="show")
def build(look, pose, coat=None):
    global LOOK; LOOK = look; S.wear(coat or LOOKS[look]); p = dict(POSES[pose])
    hk = HAS["hump"].get(look, 0); p["neck"] = [(x, y + dy * hk, z) for (x, y, z), dy in zip(p["neck"], (1.4, 1.2, .6, 0, 0, 0))]
    return creature(**p)
def one(j):
    look, pose, near, yaw, pitch, W, H = j[:7]; it = parts(build(look, pose), near); s, x, y = S.camera(it, yaw, pitch, W, H, .05) if len(j) < 8 else j[7]; return kit.shot(it, yaw, pitch, s, x, y, W, H, sky=(150, 160, 160)).convert("RGB")
def many(J):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as p: return list(p.map(one, J))
TEXT = dict(base=("0. BASE", "What the bones say, and no more than they need to live"),
    heron=("1. HERON", "Still hunter of the shore. A sheath of horn on the bony crest, short filaments on the nape"),
    pouch=("2. POUCH", "The jaws of its family spread sideways to swallow. The skin of the throat turns red in display"),
    bear=("3. BEAR", "One tall spine of the back, read as a hump. A digger's arms, a deep back of the skull"),
    sail=("4. SAIL", "The same spine, read as the low sail of Suchomimus. Knobs of bone over the eyes, as in Ceratosuchops"),
    mix=("5. MIX", "Half the hump, a low crest, a throat that lights up only in display, a heron's stripes on the neck"))
if __name__ == "__main__":
    from PIL import ImageDraw, ImageFont
    a = sys.argv[1]
    if a == "count":
        for l in LOOKS: B = build(l, "stand"); cs = [c for q in B.m.b.values() for c in q[2]]; print(l, len(cs), "boxes,", len([1 for n in B.m.b if int(n[1:]) > B.first]), "in the head")
    if a == "sheet":
        W1, W2, H, g, top = 1240, 640, 560, 8, 64; J = [j for l in LOOKS for j in ((l, "stand", False, 90, 0, W1, H, (7.9, 450, 500)), (l, "stand", True, 140, -6, W2, H), (l, OWN[l], False, 90, 0, W1, H, (7.9, 478, 500)))]; L = many(J); o = Image.new("RGB", (2 * W1 + W2 + 2 * g, len(LOOKS) * (H + top + g)), (24, 24, 26)); D_ = ImageDraw.Draw(o); ft = lambda n: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", n)
        for i, l in enumerate(LOOKS):
            y = i * (H + top + g); D_.text((16, y + 8), TEXT[l][0], fill=(255, 208, 120), font=ft(42)); D_.text((16 + D_.textlength(TEXT[l][0], font=ft(42)) + 28, y + 17), TEXT[l][1], fill=(226, 226, 220), font=ft(31)); [o.paste(im, (x, y + top)) for im, x in zip(L[3 * i:], (0, W1 + g, W1 + W2 + 2 * g))]
        o.save(sys.argv[2])
    if a == "heads": kit.sheet(many([(l, "stand", True, y, t, 800, 640) for l in LOOKS for y, t in ((90, 0), (140, -6), (180, 0))]), 6, sys.argv[2])
    if a == "big": one((sys.argv[2], sys.argv[3], len(sys.argv) > 7, int(sys.argv[4]), int(sys.argv[5]), 1800, 1200)).save(sys.argv[6])
