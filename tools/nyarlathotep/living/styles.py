"""Three ways the whole boss could look (asked by him 2026-12-31: "iterate all designs, 3 versions with some ideas to make it more appealing"). One look at a time, for every body:
    python3 styles.py gilded|eclipse|flayed [one two three tower heir]    -> /tmp/styles/<body>_<look>.png        python3 styles.py sheet -> pictures/looks_<body>.png
A look is a set of ramps (brush.py), a last grade over every picture, and pieces of its own on each body. Nothing here changes the bodies that are exported."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import king, thrall, tower, heir, abyss, brush
from thrall import *
from brush import hx, ramp, mix, sm, fb, vein, paint_, loc, bone, gilt, hide, fibre
LOOK = sys.argv[1] if len(sys.argv) > 1 else "gilded"
RAMPS = dict(
    gilded=dict(SLICK=("030304", "080708", "110e0e", "1d1714", "33271d", "5e4830", "a98452"), BELLY=("100b09", "2a1c13", "553a20", "8a6432", "c39a55"), BONE=("060404", "17100d", "35271c", "66503a", "9c835e", "cdb588", "f0e2bc"), MEAT=("060404", "140b0a", "2a1512", "4c2a20", "7a5038", "b48c5c"), GOLD=("140a04", "3c2008", "74440f", "b2762a", "dfab5c", "ffe9b8"), GRIS=("14100e", "3a2e22", "6e5a3e", "ab9264", "e0caa0")),
    eclipse=dict(SLICK=("010102", "030406", "070a0f", "0d131b", "18222e", "33475a", "8fb0c8"), BELLY=("06090d", "10181f", "202e3a", "42586a", "8aa6ba"), BONE=("0a0d12", "28303a", "5c6874", "95a2ac", "c6d0d6", "e8eef0", "ffffff"), MEAT=("020305", "070b10", "101820", "22303c", "44586a", "8fa6b6"), GOLD=("10161c", "33404c", "72838f", "b2c2cb", "e0eaee", "ffffff"), FIRE=("020812", "0a2848", "2272a8", "74c4ea", "cdf0ff", "ffffff"), GRIS=("10141a", "3a444e", "7c8a94", "b8c4ca", "eef4f6"), TOOTH=("1a222a", "4a5a66", "90a2ac", "c4d2d8", "e8f0f2", "ffffff")),
    flayed=dict(SLICK=("1c0a0c", "42191b", "7a423e", "b07f72", "d2b09f", "e8d6c6", "fbf4ea"), BELLY=("28040a", "5a0a14", "931a22", "c24a42", "eb9a80"), BONE=("1c1210", "4e3a30", "8f7a66", "c4b299", "e4d8c2", "f5eede", "ffffff"), MEAT=("180206", "420810", "7c1218", "ae2a28", "d6604c", "f0a88c"), GOLD=("2a1410", "62382c", "a4745c", "d4ac8e", "f0dac0", "fff8ec"), GRIS=("2a1c1a", "6a504a", "a88c80", "d6c2b2", "f6ece0")))
def dress_up():
    for k, v in RAMPS[LOOK].items(): getattr(brush, k)[:] = hx(*v)
    if LOOK == "eclipse": abyss.COLD[:] = hx("000103", "041022", "0c4070", "58b4e4", "d0f4ff", "ffffff")
def grade(c, q, B):
    """the last hand: one colour for the flesh instead of spots everywhere, dark roots, ends that say what it is made of"""
    l = (c @ np.array((.35, .45, .20)))[..., None]; P = q.P; up = np.clip(q.N[..., 1], 0, 1)[..., None]; far = np.clip((np.linalg.norm((P - B.heart) * (1, .55, 1), axis=-1) - B.near_) / B.far_, 0, 1)[..., None]; hot = sm(c[..., 0] - c[..., 2], 70, 120)[..., None]
    if LOOK == "gilded":
        d = l * np.array((1.10, .96, .78)); c = c * hot + (c * .30 + d * .70) * (1 - hot); g, _, _ = gilt(P, .60); k = sm(far[..., 0] + .22 * (fb(P, 5, 301, 3) - .5), .80, .90)[..., None]; k = k * (l < 90); return c * (1 - k) + g * (.35 + .008 * l) * k                                         # the ends are dipped in gold
    if LOOK == "eclipse":
        cold = sm(c[..., 2] - c[..., 0], 45, 95)[..., None] * (l > 60); keep = c; head = sm(np.linalg.norm(P - B.head, axis=-1), 27, 21)[..., None] if B.head is not None else 0.; c = l * np.array((.84, .98, 1.16)); c = np.where(l < 70, c * (.55 + .45 * l / 70), c * 1.06); c = c * (1 - .45 * far) + up ** 3 * np.array((26, 40, 54)); c = np.clip(c * (1 + .75 * head) + 16 * head, 0, 250); return c * (1 - cold) + keep * 1.15 * cold               # moonlight lies on what looks up
    t = far ** .8; w_ = (.62 if B.pale else .25) * (1 - sm(c[..., 0] - c[..., 2], 110, 150))[..., None]; c = c * (1 - w_) + l * np.array((1.16, 1.04, .92)) * w_ * 1.08; return c * ((1 - t) * np.array((.86, .68, .66)) + t * np.array((1.06, 1.02, .98))) + up ** 2 * np.array((14, 10, 8))
def coat(mod):
    old = mod.dust
    def new(spots):
        f = old(spots)
        def g(c, q, o, raw, soil): c = f(c, q, o, raw, soil * (.35 if LOOK == "eclipse" else .7)); return c if raw and LOOK != "eclipse" else np.clip(grade(c, q, BODY[0]), 0, 255)
        return g
    mod.dust = new
BODY = [None]
def moon():
    def f(q): P = loc(q); a, h, w = bone(P, .74, (1, .6, 1), gore=0); m = fb(P, 2.6, 303, 3) - .5; return mix(a, (150, 170, 186), sm(m, .06, .2) * .6), h + .4 * m, 1.5 + 0 * m
    return paint_(f, 5, .1)
def oldgold():
    """whole gold, worn dark in the hollows; not the leaf that comes off in spots"""
    def f(q): P = loc(q); d = fb(P, 1.7, 81, 3) - .5; big = fb(P, 6, 311, 2) - .5; e = np.abs(np.sin(q.th)); return ramp(brush.GOLD, .60 + .42 * d + .5 * big - .10 * e), .5 * d, 1.5 + 0 * d
    return paint_(f, 5, .1, .3)
def membrane(hole=.60):
    """skin with the light behind it: crimson, veined, torn at the edges"""
    def f(q): P = q.P; m = fb(P, 3.4, 305, 3) - .5; e = np.minimum(np.minimum(q.u, 1 - q.u) * 1.6, 1 - q.v); c = ramp(hx("2a0408", "6a0c12", "a81e1c", "d8503a", "f2a07a"), .34 + .7 * m + .34 * q.v); c = mix(c, (60, 4, 10), sm(vein(P * (1, .5, 1), 4.6, 307), .05, .008) * .8); return c, .5 * sm(vein(P, 4.6, 307), .06, 0) + .3 * m, 1.6 + 0 * m, fb(P, 3.0, 309, 2) + .34 * (q.v > .82) * (.6 + q.v - .82) > hole + .12
    return paint_(f, 4.2, .1)
# ---- pieces
def halo(go, b, c, R, u, v, rays, rim, gap=None, thick=2.4, paint=None, ring=1.0, N=22):
    n = np.cross(u, v); at = lambda a, r: c + u * math.sin(a) * r + v * math.cos(a) * r; paint = paint or oldgold(); inn = lambda a: gap and gap[0] < a % (2 * math.pi) < gap[1]
    for i in range(N):
        a0, a1 = 2 * math.pi * (i - .04) / N, 2 * math.pi * (i + 1.04) / N
        if not inn((a0 + a1) / 2): w = rim((a0 + a1) / 2) if callable(rim) else rim; go(b, [at(a0, R), at(a1, R)], [w, w], paint, [thick] * 2, 5, n, turn=.5, solid=False)
    for i, L in enumerate(rays):
        a = 2 * math.pi * (i + .5) / len(rays)
        if not inn(a) and L: go(b, [at(a, R + .2), at(a + .02, R + L * .55), at(a + .05, R + L)], [3.2, 1.9, .12], paint, [thick * .8, 1.2, .12], 4, n, solid=False)
def crescent(go, b, c, R, u, v, w, thick=3.0, a0=.35, N=24):
    """a moon: thickest below, two points that nearly meet above"""
    n = np.cross(u, v); A = np.linspace(a0, 2 * math.pi - a0, N + 1); W = w * np.maximum(0, np.sin((A - a0) / (2 * math.pi - 2 * a0) * math.pi)) ** .8 + .15
    for i in range(N): p = [c + u * math.sin(a) * (R - W[i + k] * .5) + v * math.cos(a) * (R - W[i + k] * .5) for k, a in ((0, A[i]), (1, A[i + 1]))]; d = p[1] - p[0]; go(b, [p[0] - d * .06, p[1] + d * .06], [W[i], W[i + 1]], moon(), [thick * min(1, W[i] / 3), thick * min(1, W[i + 1] / 3)], 6, n, turn=.5, solid=False)
def hood(B, b, foot, tips, w=2.4, dip=.72, pale=None):
    """spines with skin between them. foot, tips: a row of points each"""
    F, T_ = [V(*p) for p in foot], [V(*p) for p in tips]; pt = pale or biopaint(.62); mid = [f * .45 + t * .55 + (t - f) @ V(0, 0, 1) * V(0, 0, -.10) + V(0, .06 * np.linalg.norm(t - f), 0) for f, t in zip(F, T_)]
    for f, m, t in zip(F, mid, T_): B.loft(b, [f, m, t], [w, w * .62, .15], pt, None, 5, (0, 0, -1), solid=False)
    for i in range(len(F) - 1): B.sheet(b, (F[i], F[i + 1], mid[i + 1], mid[i]), membrane(.70), 3.6, (0, 0, -1)); p, q = mid[i] * (1 - dip) + T_[i] * dip, mid[i + 1] * (1 - dip) + T_[i + 1] * dip; B.sheet(b, (mid[i], mid[i + 1], q, p), membrane(.60), 3.6, (0, 0, -1))
def bands(go, row, P, w, d, at_=((0, .75), (1, .5), (2, .5), (3, .5)), wide=4.2):
    for j, t in at_: u = P[j + 1] - P[j]; L = np.linalg.norm(u); c = P[j] + u * t; x = u / L * wide / 2; r = w[j] * (1 - t) + w[j + 1] * t + 1.3; sd = unit(np.cross(u, V(0, 1, 0)) + 1e-3); go(row[j], [c - x, c + x], [r * 1.02, r * .98], goldpaint(.60, lines=2.1), None, 9, np.cross(sd, unit(u)), solid=False)
def horns(B, S, k=1.0):
    for e in (-1, 1): B.loft("skull", [S(e * 5.6, 15.5, -1), S(e * 9.5, 21, 6), S(e * 11.0, 26.5, 17), S(e * 8.5, 30, 29 * k), S(e * 4.0, 31.5, 39 * k)], [4.2, 3.6, 2.7, 1.6, .1], moon(), None, 6, (0, 1, 0), smooth=8, solid=False)
def crown(B, S):
    c = S(0, 14, 6); u, v = S.dirv(1, 0, 0), S.dirv(0, .86, .5)
    for i in range(11): a = -1.75 + 3.5 * i / 10; L = (15, 24, 18, 30, 21, 36, 21, 30, 18, 24, 15)[i]; d = u * math.sin(a) + v * math.cos(a); p = c + d * 9.5 * S.k; B.loft("skull", [p, p + d * L * .5, p + d * L + S.dirv(0, 0, 3)], [3.6, 2.3, .12], oldgold(), [1.8, 1.3, .1], 4, S.dirv(0, 0, 1), solid=False)
# ---- each body
X_, Y_ = V(1, 0, 0), V(0, 1, 0)
def royal(s, go, bn, gb):
    B = s.B; one = s.phase == 1; c = V(0, 89.5, 6.5)
    if LOOK == "gilded":
        B.hi = np.array((62, 136, 62.)); up = unit(V(0, .985, -.16)); halo(go, "sun", c, 17.5, X_, up, [(17, 8, 12, 8)[i % 4] * (1 + .12 * math.sin(i * 5)) for i in range(28)], lambda a: 4.4, None if one else (.5, 2.5), 2.6); halo(go, "sun", c, 12.4, X_, up, [], 1.5, None if one else (.4, 1.9), 1.6, N=16)
        for r_, (R, n, L) in enumerate(((9.5, 9, 6.0), (13.2, 11, 7.0))):                             # the broad collar of a king, grown onto his bones
            for i in range(n): a = -1.25 + 2.5 * i / (n - 1); p = V(math.sin(a) * R, 78.5 - r_ * 1.2 - math.cos(a) * R * .42, -3.6 - math.cos(a) * 5.6 + r_ * .4); d = unit(V(math.sin(a) * .55, -1, -.10)); go("chest", [p, p + d * L * .6, p + d * L], [3.3, 3.5, .5], goldpaint(.62), [1.2, 1.2, .3], 5, (0, 0, -1), solid=False)
        for e in (-1, 1): go("sun", [V(e * 6.5, 74, 8.4), V(e * 7.4, 77.5, 8), c + V(e * 8.4, -15.4, 2)], [2.2, 1.8, 2.2], leafpaint(), 1.4, 5, (0, 0, 1))
    elif LOOK == "eclipse":
        B.hi = np.array((62, 134, 74.)); crescent(go, "sun", c + V(0, 4 if one else 0, 0), 23, unit(V(1, .28, 0) if one else V(1, -.35, 0)), unit(V(-.28, 1, -.1) if one else V(.35, 1, -.1)), 8.5); [go("sun", [V(e * 6.5, 74, 8.4), V(e * 5, 76, 8.4), c + V(e * 4.4, -15.5, .4)], [2.2, 1.8, 2.2], bn, 1.6, 5, (0, 0, 1)) for e in (-1, 1)]
        for e in (-1, 1): [go("clav" + "RL"[e > 0], [V(e * x, 79, 4), V(e * (x + 4), 79 + L * .5, 7), V(e * (x + 5), 79 + L, 13)], [2.8, 1.8, .1], moon(), None, 5, (0, 0, -1), solid=False) for x, L in ((9, 14), (13, 22), (17, 12))]
    else:
        B.hi = np.array((64, 134, 74.)); B.lo = np.array((-64, -4, -70.)); A = np.linspace(-2.0, 2.0, 11); L = 34 if one else 27; hood(B, "chest", [(math.sin(a) * 9, 77 + 4 * math.cos(a), 7) for a in A], [(math.sin(a) * L * (1 + .14 * math.sin(i * 3.1)), 82 + math.cos(a) * L * (1 + .14 * math.sin(i * 3.1)), 13 + 4 * abs(math.sin(a))) for i, a in enumerate(A)], 3.0)      # his own ribs, turned outwards and grown long, with the skin still on
king.King.royal = royal
def after(cls, f):
    old = cls.flesh
    def flesh(s): old(s); f(s, s.B.loft)
    cls.flesh = flesh
def on_king(s, go):
    B = s.B; two = s.phase == 2; S = s.skull; B.heart, B.near_, B.far_ = (V(0, 66, 4), 18, 34) if s.phase < 3 else (V(0, 74, 10), 26, 66)
    if LOOK == "gilded":
        crown(B, S) if two else None
        for e, n in ((-1, "R"), (1, "L")):
            J = [V(*p) for p in s.ARM[e]]; d = J[1] - J[0]; go("upper" + n, [J[0] + d * .34, J[0] + d * .56], [6.4, 5.8], goldpaint(.6, lines=2.2), None, 8, (0, 0, -1), solid=False); K = [V(*p) for p in s.LEG[e]]; d = K[2] - K[1]; go("shin" + n, [K[1] + d * .55, K[1] + d * .88], [6.0, 5.2], goldpaint(.6, lines=2.2), None, 8, (0, 0, -1), solid=False)
        if LOOK == "flayed" and two: hood(B, "maw5", [S(math.sin(a) * 6, 6 + 6 * math.cos(a), 13) for a in np.linspace(-2.1, 2.1, 9)], [S(math.sin(a) * 27, 9 + 25 * math.cos(a), 19) for a in np.linspace(-2.1, 2.1, 9)], 2.4)
    if two and LOOK == "gilded":
        M = s.maw; w = (7.4, 8.6, 9.0, 8.4, 7.6, 6.8, 6.0, 5.0); bands(go, s.maws, M, w, 0, ((1, .6), (5, .5)), 4.5)
    if s.phase == 3:
        if LOOK == "gilded": B.hi = np.array((112, 152, 122.)); halo(go, "mass", V(0, 92, 24), 33, X_, unit(V(0, 1, .22)), [(26, 11, 17, 11)[i % 4] for i in range(32)], 6.0, (2.2, 4.1), 3.6, N=26); halo(go, "mass", V(0, 92, 23), 25, X_, unit(V(0, 1, .22)), [], 2.2, (2.0, 4.3), 2.2); W = np.array((19, 15.5, 12.6, 10.0, 7.8, 5.6, 3.4, .2)); [bands(go, r, P, W * FAT[k], d, ((1, .35), (4, .5)), 5.5) for k, (r, P, d) in enumerate(s.legs)]
        if LOOK == "eclipse": B.hi = np.array((112, 160, 122.)); crescent(go, "mass", V(0, 112, 25), 38, unit(V(1, .2, 0)), unit(V(-.2, 1, .2)), 14, 4.4); [go("mass", [V(0, y, z), V(lean, y + h * .30, z + h * .62), V(lean * 1.6, y + h * .75, z + h)], [4.6, 2.8, .15], moon(), None, 5, (0, 1, 0), solid=False) for y, z, h, lean in ((56, 28, 22, 3), (64, 31, 34, -4), (72, 33, 40, 3), (81, 31, 38, -3))]
        if LOOK == "flayed":
            B.hi = np.array((112, 152, 122.)); A = np.linspace(-1.9, 1.9, 13); hood(B, "mass", [(math.sin(a) * 17, 82 + 13 * math.cos(a), 21) for a in A], [(math.sin(a) * (50 + 7 * math.sin(i * 2.7)), 88 + math.cos(a) * (48 + 7 * math.sin(i * 2.7)), 38) for i, a in enumerate(A)], 4.6)
        if LOOK == "gilded": crown(B, S)
after(king.King, on_king)
def on_tower(s, go):
    B = s.B; B.heart, B.near_, B.far_ = V(0, 86, 6), 34, 92
    if LOOK == "gilded":
        halo(go, "t3", V(0, 146, 10), 34, X_, Y_, [(28, 12, 18, 12)[i % 4] for i in range(32)], 6.4, None, 4, N=28); halo(go, "t3", V(0, 146, 9), 25.5, X_, Y_, [], 2.4, None, 2.4); [go("t3", [V(e * 6, 146, 3), V(e * 33, 146, 10)], [3.4, 2.6], leafpaint(), 2, 5, (0, 0, -1), solid=False) for e in (-1, 1)]; W = np.array((25, 21, 17.4, 14, 11, 8, 4.8, .25)); [bands(go, r, P, W * FAT[k], d, ((1, .35), (4, .5)), 8) for k, (r, P, d) in enumerate(s.legs)]; W = np.array((17, 14.4, 12, 9.8, 7.8, 5.6, 3.2, .2)); [bands(go, r, P, W * (1.06, 1.12, .86, .82)[k], d, ((1, .3), (4, .4)), 7) for k, (r, P, d) in enumerate(s.arms)]
    if LOOK == "eclipse": crescent(go, "t3", V(0, 158, 12), 43, unit(V(1, .25, 0)), unit(V(-.25, 1, 0)), 17, 5.5, .28, 30)
    if LOOK == "flayed":                                                                         # the seam becomes a flower
        A = np.linspace(-2.75, 2.75, 15); hood(B, "t3", [(math.sin(a) * 11, 138 + 7 * math.cos(a), 1) for a in A], [(math.sin(a) * (46 + 9 * math.sin(i * 2.3)), 143 + math.cos(a) * (42 + 9 * math.sin(i * 2.3)), -7 + 9 * math.sin(i * 1.7)) for i, a in enumerate(A)], 5.0)
        for e, n in ((-1, "R"), (1, "L")):
            for i in range(3): Y = np.linspace(tower.SEAM[i], tower.SEAM[i + 1], 4); hood(B, f"lip{i}{n}", [(e * 10, y, tower.front(y) + 3) for y in Y], [(e * (30 + 4 * math.sin(y)), y + 4, tower.front(y) - 6) for y in Y], 2.6)
after(tower.Tower, on_tower)
def on_heir(s, go):
    B = s.B; B.heart, B.near_, B.far_ = V(0, 24, 10), 22, 60; X = s.X
    if LOOK == "gilded": crown(B, s.skull); bands(go, s.body, X, heir.WID, 0, ((1, .5), (4, .5)), 5)
    if LOOK == "eclipse":
        horns(B, s.skull, 1.15)
        for i in range(1, 9):
            u = unit(X[i + 1] - X[i]); f = unit(np.cross(np.cross(u, V(0, 1, .35)), u))
            for h in (.2, .7): p = X[i] + (X[i + 1] - X[i]) * h + f * heir.WID[i] * .42; L = (13, 19, 24, 22, 18, 14, 10, 7)[i - 1] * (1 if h < .5 else .7); go(s.body[i], [p, p + f * L * .55 + u * 2, p + f * L + u * 7], [3.0, 1.8, .12], moon(), None, 5, u, solid=False)
    if LOOK == "flayed": A = np.linspace(-2.2, 2.2, 13); p0 = X[1] * .7 + X[0] * .3; B.hi = np.array((62, 104, 108.)); hood(B, "b0", [p0 + V(math.sin(a) * 5, math.cos(a) * 5, 0) for a in A], [p0 + V(math.sin(a) * (33 + 5 * math.sin(i * 2.9)), 5 + math.cos(a) * (36 + 5 * math.sin(i * 2.9)), 11) for i, a in enumerate(A)], 3.0)
after(heir.Heir, on_heir)
[coat(m) for m in (king, tower, heir)]
class Late(object): pass
def make(cls, *a, **k):
    old = cls.flesh
    def f(s): BODY[0] = s.B; s.B.heart, s.B.near_, s.B.far_ = V(0, 60, 0), 20, 40; s.B.head = s.skull(0, 10, 0) if hasattr(s, 'skull') else None; s.B.pale = cls.__name__ in ('Thrall', 'Tower', 'Heir'); old(s)
    cls.flesh = f
    try: return cls(*a, **k)
    finally: cls.flesh = old
SHOTS = dict(one=(158, 5, 6.9, (0, 64, -4)), two=(156, 5, 5.4, (0, 66, -10)), three=(158, 5, 4.6, (0, 74, -6)), tower=(162, 5, 3.4, (0, 100, 0)), heir=(146, 7, 7.2, (0, 42, 0)))
if __name__ == "__main__":
    from PIL import Image, ImageDraw, ImageFont; out = Path("/tmp/styles"); out.mkdir(exist_ok=True); names = sys.argv[2:] or list(SHOTS)
    if LOOK == "sheet":
        for n in names:
            I = [Image.open(out / f"{n}_{l}.png") for l in RAMPS]; W = sum(i.width for i in I); o = Image.new("RGB", (W + 16, I[0].height + 64), (22, 22, 26)); d = ImageDraw.Draw(o); x = 0; ft = ImageFont.load_default(34)
            for k, (i, l) in enumerate(zip(I, RAMPS)): o.paste(i, (x, 64)); d.text((x + 18, 12), f"{k + 1}  {l.capitalize()}", fill=(238, 232, 220), font=ft); x += i.width + 8
            o.save(HERE / "pictures" / f"looks_{n}.png")
        sys.exit()
    dress_up(); from moves import sand_, moves_of; import moves3; G = sand_()
    for n in names:
        if n in ("one", "two"): ph = 1 if n == "one" else 2; M = make(king.King, phase=ph); P = moves_of(ph)["idle"](M)[0][0]
        if n == "three": M = make(Thrall); P = moves3.idle3(M)[0][0]
        if n == "tower": M = make(tower.Tower); P = tower.tower(M, .1, gape=(26, 44, 26), twist=4)
        if n == "heir": M = make(heir.Heir); P = heir.HMOVES["idle"](M)[0][12]
        y, p, sc, at = SHOTS[n]; Image.fromarray(scene(M.B.quads, P.bones(), y, p, sc, 780, 940, at, G, 2, (66, 66, 76), (), (170, 110))).save(out / f"{n}_{LOOK}.png"); print(n, LOOK, len(M.B.quads), flush=True)
