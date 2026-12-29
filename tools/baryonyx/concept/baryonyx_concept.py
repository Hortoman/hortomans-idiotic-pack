"""Baryonyx from concept: the owner's words and references, not the earlier model. A drawing only, not in the pack.
python3 baryonyx_concept.py writes pictures beside it. Built like tools/humbaba: boxes from point to point, painted in world space."""
import sys, math
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / "remodel"))
from paint import *

SLATE = hexs("0f151b", "18212a", "222f3a", "2f404c", "405461", "556b76", "70858c")
BILL = hexs("3c3836", "55504a", "6d665b", "867c6c", "9d917e", "b5a995")
EYE = (214, 196, 92)
EYE_STYLE = "hooded"
PALE = hexs("5d5a52", "7d786c", "9b9584", "b8b19c", "d2cbb4", "e6e0c9")
BARE = hexs("3a2a2c", "57393a", "774c46", "976456", "b17e68")
INKY = hexs("06080b", "0b0f14", "12181f", "1b232b")
GUM = hexs("1d0509", "380a11", "58121a", "7a1e24", "9a3534")
TOOTH = hexs("5e4a2c", "8d7648", "b9a470", "d9caa0", "efe6c8")
CLAW = hexs("0d0a09", "1d1713", "362a20", "5a4632", "8c7452", "c8b58c")

def lattice(p, seed):
    return np.mod(np.sin(p @ np.array([127.1, 311.7, 74.7]) + seed * 19.19) * 43758.5453, 1)
def voronoi(x, y, z, k):
    """3D scales: which one a texel is on, and how near its rim. The same on every box, so nothing shows where boxes meet"""
    P = np.stack(np.broadcast_arrays(x, y, z), -1) / k; base = np.floor(P)
    f1 = np.full(P.shape[:-1], 9.0); f2 = f1.copy(); tone = f1 * 0
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for l in (-1, 0, 1):
                c = base + (i, j, l); q = c + np.stack([lattice(c, s) for s in (1, 2, 3)], -1); d = np.linalg.norm(P - q, axis=-1)
                near = d < f1; f2 = np.where(near, f1, np.minimum(f2, d)); tone = np.where(near, lattice(c, 4), tone); f1 = np.where(near, d, f1)
    return tone, f2 - f1, f1
def smooth(x, y, z, k, seed=0):
    X, Y, Z_ = x / k, y / k, z / k; i, j, l = np.floor(X), np.floor(Y), np.floor(Z_); u, v, w = (t * t * (3 - 2 * t) for t in (X - i, Y - j, Z_ - l))
    h = lambda a, b, c: np.mod(np.sin((i + a) * 127.1 + (j + b) * 311.7 + (l + c) * 74.7 + seed * 19.19) * 43758.5453, 1)
    mix = lambda p, q, t: p + (q - p) * t
    return mix(mix(mix(h(0, 0, 0), h(1, 0, 0), u), mix(h(0, 1, 0), h(1, 1, 0), u), v), mix(mix(h(0, 0, 1), h(1, 0, 1), u), mix(h(0, 1, 1), h(1, 1, 1), u), v), w)

def bloodied(mat, where, reach):
    where = np.array(where, float)
    def f(x, y, z):
        c = mat(x, y, z); d = np.linalg.norm(np.stack(np.broadcast_arrays(x, y, z), -1) - where, axis=-1) / reach
        wet = (smooth(x, y * .5, z, .9, 21) + .5 * (1 - d) > .92) & (d < 1)
        return put(c, wet, c * .25 + np.array((70, 6, 8.)) * .75)
    return Paint(f, getattr(mat, "res", 3))
def scaly(size=1.15, base=.55, frame=None, stripe=False, wet=True):
    """slate scales, each a low dome. `frame` = (start, along, up, width) of the part: under it lie pale belly plates, along its side the dark stripe"""
    def f(x, y, z):
        tone, rim, dist = voronoi(x, y, z, size)
        t = base + (tone - .5) * .2 + (smooth(x, y, z, 5, 3) - .5) * .42 - .12 * np.clip(dist - .35, 0, 1)
        c = ramp(SLATE, np.clip(t, 0, .99)); c = np.clip(c * np.where(rim < .11, .66, np.where(dist < .3, 1.1, 1.0))[..., None], 0, 255)
        if frame is not None:
            p0, u, up, w = frame; P = np.stack(np.broadcast_arrays(x, y, z), -1) - p0
            h = (P @ up) / (w / 2); s = P @ u
            jag = (smooth(x, y, z, 1.8, 7) - .5) * .5
            belly = h + jag < -.42
            plate = np.mod((s + .5 * np.abs(x)) / 1.45, 1)
            b = ramp(PALE, np.clip(.42 + (smooth(x, y, z, 2.4, 9) - .5) * .5 - .2 * np.clip(h + .8, -1, 1) + (tone - .5) * .08, 0, .99))
            b = np.clip(b * np.where(plate < .2, .6, np.where(plate < .42, 1.12, 1.0))[..., None], 0, 255)
            c = put(c, belly, b)
            if stripe: c = put(c, (np.abs(h + jag * .5 - .02) < .24), ramp(INKY, np.clip(.4 + (tone - .5), 0, .99)))
        for where, way in (((6, 36, -2), (.2, .75, .63)), ((-4.5, 33, 8), (.1, .9, -.4)), ((-7, 26, 3), (0, .6, .8))):
            Q_ = np.stack(np.broadcast_arrays(x, y, z), -1) - where; w_ = np.array(way) / np.linalg.norm(way); along = Q_ @ w_; side = np.linalg.norm(Q_ - along[..., None] * w_, axis=-1)
            rake = (np.abs(along) < 4.5) & (side < 3.2) & (np.mod(Q_ @ np.cross(w_, (1.0, 0, 0)), 1.5) < .42) & (smooth(x, y, z, .9, 31) > .25)
            c = put(c, rake, ramp(BARE, np.clip(.8 + (tone - .5) * .3, 0, .99)))
        if wet:
            c = put(c, (smooth(x, y * 3, z, 1.1, 11) > .76) & (rim > .3), np.clip(c * 1.25 + 16, 0, 255))
        return c
    return Paint(f, 3)
def grain(R, base=.55, blot=.5, k=1.6, res=3):
    def f(x, y, z):
        return ramp(R, np.clip(base + (smooth(x, y, z, k) - .5) * blot * 1.5 + (noise(x, y, z, 3) - .5) * .08, 0, .99))
    return Paint(f, res)
def horn(t0, t1, p0, p1):
    """dark at the root, pale at the point, ringed"""
    p0, p1 = np.array(p0, float), np.array(p1, float); v = p1 - p0; L2 = float(v @ v)
    def f(x, y, z):
        P = np.stack(np.broadcast_arrays(x, y, z), -1) - p0; s = np.clip(P @ v / L2, 0, 1); t = t0 + (t1 - t0) * s
        c = ramp(CLAW, np.clip(t + (smooth(x, y, z, .7, 5) - .5) * .3, 0, .99)); return np.clip(c * np.where(np.mod(s * math.sqrt(L2) / .9, 1) < .22, .72, 1.0)[..., None], 0, 255)
    return Paint(f, 3.5)

class Beast:
    def __init__(s): s.m = M("baryonyx_concept", 2); s.n = 0
    def seg(s, p, q, w, d, mat, round_=True, over=.2):
        """a box from p to q; a second one crossed with it cuts the corners"""
        p, q = np.array(p, float), np.array(q, float); v = q - p; L = float(np.linalg.norm(v)); u = v / L
        turn = (math.degrees(math.asin(float(np.clip(-u[2], -1, 1)))), 0, math.degrees(math.atan2(u[0], -u[1]))); s.n += 1; Q = rot(*turn)
        def world(x, y, z):
            W = (np.stack(np.broadcast_arrays(x, y, z), -1) - p) @ Q.T + p; return mat(W[..., 0], W[..., 1], W[..., 2])
        g = Paint(world, getattr(mat, "res", 3))
        def box_(w_, d_, e): return [A(p[0] - w_ / 2, p[1] - L - e, p[2] - d_ / 2), A(w_, L + 2 * e, d_), g, {}]
        cubes = [box_(w * .7, d, over), box_(w, d * .7, over * .5)] if round_ and min(w, d) > 1.8 else [box_(w, d, over)]
        s.m.bone(f"s{s.n}", None, tuple(p), cubes, turn)
    def turned(s, c, size, Q, mat):
        """a box with any orientation (the eyes): `Q` is its matrix"""
        ang = (math.degrees(math.atan2(Q[2, 1], Q[2, 2])), math.degrees(math.asin(float(np.clip(-Q[2, 0], -1, 1)))), math.degrees(math.atan2(Q[1, 0], Q[0, 0]))); assert np.allclose(rot(*ang), Q, atol=1e-6), "kit turns in another order"
        s.n += 1; c = np.array(c, float); size = np.array(size, float)
        def world(x, y, z):
            W = (np.stack(np.broadcast_arrays(x, y, z), -1) - c) @ Q.T + c; return mat(W[..., 0], W[..., 1], W[..., 2])
        s.m.bone(f"s{s.n}", None, tuple(c), [[c - size / 2, size, Paint(world, mat.res), {}]], ang)
    def body(s, pts, widths, depths=None, stripe=False, size=1.15, base=.55, n=None):
        """a smooth, flexible tube through control points: neck, trunk, tail"""
        P = [np.array(p, float) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; path = []
        for i in range(1, len(P) - 2):
            for t in np.linspace(0, 1, n or 4, endpoint=False):
                a, b, c, d = P[i - 1:i + 3]
                path.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
        path.append(P[-2]); k = np.linspace(0, 1, len(path)); kw = np.linspace(0, 1, len(widths))
        W = np.interp(k, kw, widths); D_ = np.interp(k, kw, depths or widths)
        for i, (p, q) in enumerate(zip(path, path[1:])):
            u = (q - p) / np.linalg.norm(q - p); up = np.array((0, 0, 1.0)) * u[1] + np.array((0, 1.0, 0)) * -u[2]
            if u[2] > 0: up = -up
            up -= u * (up @ u); up /= np.linalg.norm(up)
            w, d = (W[i] + W[i + 1]) / 2, (D_[i] + D_[i + 1]) / 2
            s.seg(p, q, w, d, scaly(size, base, (p, u, up, d), stripe), True, min(w, d) * .2)
        return path, W, D_

def creature(neck, head_at, aim=(-32, 0, 0), jaw=7.0, rage=False, arms="folded"):
    B = Beast(); seg = B.seg
    # ---- trunk: a bear's hump over the shoulders, a stork's narrow hips
    B.body([(0, 30, 13), (0, 32.5, 5), (0, 35.5, -3), (0, 34, -9.5)], [11, 16.5, 18, 11], [11.5, 17, 20, 12], size=1.35)
    B.body([(0, 37, 7), (0, 45, -1), (0, 42, -9)], [6, 13, 8], [4.5, 10, 6], size=1.3, base=.45)
    # ---- neck: long, flexible, scaled, pale plated throat
    path, W, D_ = B.body(neck, [10.5, 8, 6.2, 5.4, 5, 5.4], [12, 9.4, 7.2, 6.2, 5.6, 6], stripe=True, size=.95, n=5)
    # ---- a low ridge of blades from the skull to the tail, lying flat while calm
    ridge = grain(INKY, .6, .8, .8)
    for i in range(2, len(path) - 2, 2):
        p, q = path[i], path[i + 1]; u = (q - p) / np.linalg.norm(q - p); back = np.array((0, -u[2], u[1])); back = back if back[2] >= 0 or back[1] > .9 else -back
        r = p + back * D_[i] * .46; seg(r, r + back * (2.4 if rage else 1.1) - u * 1.6, .45, 1.1, ridge, False)
    for i, (y, z) in enumerate(((46, -6), (49, -2), (47, 3), (42.5, 7), (38, 11))):
        seg((0, y, z), (0, y + (4.2 if rage else 2.4) - i * .25, z + 2.8), .55, 2 - i * .2, ridge, False)
    # ---- tail: long, heavy at the root, carried low and dead still
    B.body([(0, 31, 11), (0, 30, 23), (0, 26, 36), (0, 23.5, 49), (0, 25, 61), (0, 29, 70)], [11, 8.4, 5.6, 3.6, 2, .8], [13, 10, 6.8, 4.4, 2.4, .9], stripe=True, size=1.15, n=3)
    # ---- legs: a grizzly's thigh on a stork's shank
    leg, shin = scaly(1.1, .5), scaly(.8, .3, wet=False)
    for k in (-1, 1):
        hip, knee, hock, foot = (k * 5, 31, 8), (k * 8.6, 20, -1.5), (k * 7.4, 9.5, 9), (k * 7.6, 1.5, 4)
        seg(hip, (k * 8, 25, 2.5), 7.4, 11.5, leg); seg((k * 8, 25, 2.5), knee, 5.8, 7.8, leg); seg(knee, hock, 3.4, 4.2, leg); seg(hock, foot, 1.8, 2.1, shin)
        for dx, L in ((-2.7, 6.5), (0, 8.4), (2.7, 6.2)):
            a = (foot[0] + dx * .55, 1.3, foot[2] - .5); b = (foot[0] + dx, .9, foot[2] - L * .72)
            seg(foot, a, 1.5, 1.6, shin, False); seg(a, b, 1.3, 1.2, shin, False); seg(b, (b[0] + dx * .12, -.1, b[2] - 2.2), .7, .8, horn(.2, .7, b, (b[0], 0, b[2] - 2.2)), False)
    # ---- arms: tucked against the chest, the hooks hanging, until they are not
    arm = scaly(.9, .52)
    for k in (-1, 1):
        if arms == "folded": sh, el, wr, hd = (k * 6.6, 36, -5), (k * 9, 25.5, -1), (k * 5.2, 28.5, -13), (k * 4.6, 24.5, -15.5)
        elif arms == "strike": sh, el, wr, hd = (k * 6.6, 35, -8), (k * 9.4, 27, -9), (k * 7, 25, -21), (k * 6.6, 21, -23.5)
        else: sh, el, wr, hd = (k * 6.6, 37, -5), (k * 16, 37, -9), (k * 17, 49, -17), (k * 16, 50, -21)
        seg(sh, el, 6.4, 7.6, arm); seg(el, wr, 4.2, 4.8, arm); seg(wr, hd, 4.2, 2.6, arm)
        v = np.array(hd, float) - wr; v /= np.linalg.norm(v)
        for i, dx in enumerate((-.2, 1.5)):                                              # two lesser fingers
            a = np.array(hd) + (k * dx, -1.8, -1.2); b = a + (k * .3, -2.8, -.2); seg(hd, a, 1.1, 1.2, shin, False); seg(a, b, .9, 1, shin, False)
            seg(b, b + (0, -1.8, 1.4), .6, .8, horn(.25, .75, b, b + (0, -1.8, 1.4)), False)
        r = np.array(hd) + (-k * 1.6, -.4, -.6); hook = [r, r + (0, -3, -3.6), r + (0, -7.8, -4.4), r + (0, -11.6, -2.2), r + (0, -13, 1.2)]      # the hook
        if arms == "rage": hook = [r, r + (0, 1.8, -4.6), r + (0, .5, -9.4), r + (0, -3.2, -12), r + (0, -7, -11.6)]
        for i, (a, b) in enumerate(zip(hook, hook[1:])):
            seg(a, b, (1.9, 1.5, 1.1, .7)[i], (3.6, 2.9, 2, 1.1)[i], bloodied(horn(.14 + i * .24, .4 + i * .24, a, b), hook[-1], 7), False, .35)
    head(B, np.array(head_at, float), aim, jaw, rage, path[-1])
    return B

def head(B, H, aim, jaw, rage, end):
    """small, long and held high: a swan's head with a fisher's jaws. Local axes: -z to the snout, y up"""
    B.first = B.n; R = rot(*aim); seg = B.seg; V = lambda x, y, z: H + R @ np.array((x, y, z), float)
    up = R @ (0, 1.0, 0); fwd = R @ (0, 0, -1.0)
    skin = lambda w, base=.55, stripe=False, d=None: scaly(.8, base, (H, fwd, up, d or w), stripe)
    face, mouth, gum = skin(5.4, .58, False, 6), grain(GUM, .2, .4), grain(GUM, .72, .5, .8)
    seg(end, V(0, 0, -.5), 3.8, 4.4, scaly(.8, .5))
    hide_, horny = scaly(.8, .52, wet=False), grain(BILL, .52, .75, 1.3)
    def skull(x, y, z):
        L = (np.stack(np.broadcast_arrays(x, y, z), -1) - H) @ R; lx, ly, lz = L[..., 0], L[..., 1], L[..., 2]
        c = hide_.f(x, y, z); wob = (smooth(x, y, z, 1.6, 41) - .5)
        bill = lz + 2.2 * wob + .55 * np.abs(lx) < -5.6                              # a shoebill's worn, blotched horn
        c = put(c, bill, horny.f(x, y, z))
        c = put(c, bill & (np.abs(lx) < .28 + .1 * wob), ramp(BILL, .86 + wob * .2))       # the ridge down the middle
        for k in (-1, 1): c = put(c, ((lx - k * .62) / .24) ** 2 + ((lz + 12.6) / .9) ** 2 < 1, ramp(INKY, .1 + 0 * lx))
        return put(c, (ly < -1.25) & (lz < -5), c * .5)                              # a dark lip over the teeth
    skin_ = Paint(skull, 4)
    Z_ = (2.2, -1.5, -4, -6.5, -9.5, -12.8, -14.8, -16.6, -17.8); W_ = (4.6, 6.8, 6.8, 5.6, 3.8, 2.7, 3.5, 3, 1.5); TOP = (2.3, 2.9, 2.7, 2, 1.25, .7, .55, .15, -.6); BOT = (-2, -2.1, -2.1, -1.95, -1.75, -1.8, -1.9, -2.2, -2.6)
    zs_ = np.linspace(Z_[0], Z_[-1], 18)
    for z0, z1 in zip(zs_, zs_[1:]):
        zm = (z0 + z1) / 2; w, t, u = (float(np.interp(-zm, [-q for q in Z_], v)) for v in (W_, TOP, BOT)); mid, hh = (t + u) / 2, t - u
        for fw, fh in ((1, .6), (.8, .84), (.5, 1)):
            B.turned(V(0, mid, zm), (w * fw, hh * fh, z0 - z1 + .16), R, skin_)
    # ---- jaw: thin, longer than it looks, its corner running up behind the eye: a smile it cannot stop
    a = math.radians(jaw); J = np.array((0, -.8, .4))
    Vj = lambda x, y, z: V(x, J[1] + (y - J[1]) * math.cos(a) + (z - J[2]) * math.sin(a), J[2] - (y - J[1]) * math.sin(a) + (z - J[2]) * math.cos(a))
    for k in (-1, 1):
        seg(V(k * 2.65, -.1, -.2), Vj(k * 2, -2.7, -4.2), 1.1, 1.3, skin(1.4, .5), False)
        seg(Vj(k * 2, -2.7, -4.2), Vj(k * .9, -3.05, -11), .9, 1.3, skin(1.4, .45), False)
        seg(Vj(k * .9, -3.05, -11), Vj(k * 1.2, -3, -15.6), .9, 1.2, skin(1.3, .4), False)
        seg(Vj(k * 1.6, -2.35, -4.2), Vj(k * .7, -2.6, -14.4), .45, .5, gum, False)
        seg(V(k * 2.75, -.3, 0), V(k * 2.2, -1.55, -3.4), .5, .8, mouth, False)          # the corner of the grin
    seg(Vj(0, -3.3, -3.6), Vj(0, -3.1, -15.4), 1.7, .7, mouth, False)
    seg(Vj(0, -3, -15), Vj(0, -2.5, -17.2), 2.4, 1.3, skin(1.6, .4))
    if jaw > 14:
        seg(V(0, -1.2, .6), Vj(0, -3, -6), 3.2, 1.2, grain(GUM, .35, .5), False); seg(Vj(0, -2.7, -5), Vj(0, -2.7, -13), 1, .5, grain(GUM, .8, .4), False)
    ivory = lambda p, q: (lambda p0, v, L2: Paint(lambda x, y, z: ramp(TOOTH, np.clip(.25 + .72 * np.clip((np.stack(np.broadcast_arrays(x, y, z), -1) - p0) @ v / L2, 0, 1) + (noise(x, y, z, 2) - .5) * .12, 0, .99)), 3.5))(p, q - p, float((q - p) @ (q - p)))
    def fang(p, q, w): seg(p, q, w * 1.1, w * 1.1, bloodied(ivory(p, q), V(0, -2, -16), 9), False, .1)
    # needle teeth of a fisher: uneven, outside the lips, locking past each other
    zs = (-3.6, -4.9, -6, -7.3, -8.4, -9.7, -10.8, -12.1, -13.2); Ls = (1.0, 1.7, 1.1, 2.3, 1.2, 1.9, 1.1, 2.1, 1.4)
    for k in (-1, 1):
        for z, L in zip(zs, Ls):
            x = np.interp(z, (-14.6, -3), (.95, 1.55)); y = np.interp(z, (-14.6, -3), (-1.9, -1.6))
            j = lattice(np.array((k, z, 0.0)), 2); j2 = lattice(np.array((k, z, 1.0)), 3); fang(V(k * x, y, z), V(k * (x + .35 + 1.5 * j), y - L * (1 - .25 * j), z + .3 + 1.6 * (j2 - .5)), .42)
            x2 = np.interp(z - .65, (-15, -4.2), (.95, 1.85)); fang(Vj(k * x2, -2.5, z - .65), Vj(k * (x2 + .25 + 1.4 * j2), -2.5 + L * (.8 - .2 * j2), z - .45 + 1.4 * (j - .5)), .38)
        for x, z, L in ((1.55, -15.2, 3.4), (1.5, -16.6, 2.2), (.6, -17.4, 2.8)): fang(V(k * x, -1.6, z), V(k * (x + .2), -1.6 - L, z + .5), .6)
        fang(Vj(k * 1.3, -2.6, -16), Vj(k * 1.7, .2, -16.4), .55)
    # ---- throat: a pelican's slack pouch
    pouch = grain(BARE, .45, .8, 1.2)
    for z, drop, w in ((-11, .7, 1.3), (-9.6, 1.2, 1.7), (-8.2, 1.7, 2), (-6.8, 2.2, 2.3), (-5.4, 2.5, 2.5), (-4, 2.6, 2.6), (-2.6, 2.4, 2.7), (-1.2, 2.1, 2.7), (.2, 1.7, 2.5)):
        t = Vj(0, -3.3, z) if z < -1 else V(0, -2.4, 1)
        seg(t, t - up * drop, w, 2.5, pouch, False)
    # ---- the eyes: small, pale, unblinking, looking over the muzzle from under a heavy ridge
    iris = np.array(EYE, float)
    for k in (-1, 1):
        n = np.array((k * .56, .82, -.12)); n /= np.linalg.norm(n); along = np.array((0, 0, 1.0)) - n * n[2]; along /= np.linalg.norm(along); across = np.cross(n, along)
        Q = R @ np.stack([across, n, along], 1); c = V(k * 2.55, 2.3, -4.5)
        def paint(x, y, z, c=c, Q=Q, k=k):
            L = (np.stack(np.broadcast_arrays(x, y, z), -1) - c) @ Q; u, v = L[..., 0] * k / 1.45, L[..., 2] / 1.2      # u > 0 outwards, v > 0 up when the head hangs
            t = v - .3 * u; skin_c = np.clip(hide_.f(x, y, z) * .5, 0, 255)
            if EYE_STYLE == "hollow":                       # nothing to read but a cold point deep in a hole
                col = ramp(INKY, .1 + .25 * smooth(x, y, z, .5)); dd = np.hypot(u + .06, t * 1.3)
                col = put(col, dd < .3, iris * .55); col = put(col, dd < .15, np.array((255, 255, 236.)))
                return put(col, (np.abs(u) ** 2 + (t / .62) ** 2) > 1, NOT)
            if EYE_STYLE == "pinpoint":                     # lidless, round, the pupil a needle point
                d = np.hypot(u * 1.25, v); col = np.clip(iris * (1.05 - .5 * np.clip(d, 0, 1))[..., None] + 20, 0, 255)
                col = put(col, d > .78, np.array((20, 12, 8.))); col = put(col, d < .17, np.array((3, 2, 2.)))
                return put(col, d > 1, NOT)
            top = .22 - .1 * u * u; bot = -.6 * (1 - u * u)  # hooded: a hard flat lid cuts the top off the eye and the pupil
            inside = (np.abs(u) < .92) & (t < top) & (t > bot)
            col = np.clip(iris * (.95 - .75 * np.clip((t - top + .42) / .42, 0, 1))[..., None], 0, 255)
            col = put(col, np.hypot((u + .08) / .13, (t + .04) / .34) < 1, np.array((3, 2, 2.)))
            col = put(col, np.hypot(u + .28, t + .12) < .07, np.array((235, 235, 220.)))
            col = put(col, ~inside, np.array((8, 6, 7.)))
            rim = (np.abs(u) < 1.04) & (t < top + .2) & (t > bot - .14)
            return put(put(col, ~inside & (t > top + .05), skin_c), ~rim & ~inside, NOT)
        B.turned(c, (3.0, .5, 2.6), Q, Paint(paint, 9))
        brow = scaly(.8, .46, wet=False)
        for p_, q_, w_, d_ in (((k * .5, 2.7, -4.4), (k * 2.2, 3.3, -3.55), 1.5, 1.3), ((k * 2.2, 3.3, -3.55), (k * 3.75, 2.5, -2.9), 1.7, 1.5), ((k * 3.75, 2.5, -2.9), (k * 3.3, .9, -.2), 1.3, 1.2)):
            seg(V(*p_), V(*q_), w_, d_, brow, True, .3)
        seg(V(k * 3.1, .5, -4.2), V(k * 2.1, .3, -7), .8, .8, scaly(.7, .34, wet=False), False)

NECK_CALM = [(0, 36, -9), (0, 36, -16.5), (0, 45, -16.5), (0, 54, -10.5), (0, 63, -10), (0, 66.5, -15.5)]
def calm(**k): return creature(NECK_CALM, (0, 66, -18), aim=k.pop("aim", (-72, 0, 0)), **k)
NECK_GAZE = [(0, 36, -9), (0, 34, -18), (0, 41, -22), (0, 49, -19), (0, 56, -20), (0, 57.5, -25)]
def gaze(): return creature(NECK_GAZE, (0, 57, -27.5), aim=(-76, 0, 0), jaw=4)
def stare(): return creature([(0, 36, -9), (0, 36, -17), (0, 45, -17.5), (1.2, 54, -12), (2.6, 63, -11), (3.2, 66.5, -16)], (3.4, 66, -18.5), aim=(-74, 48, 6), jaw=4)
def snap(): return creature([(0, 35, -10), (0, 33, -20), (0, 30, -30), (0, 28, -39), (0, 27, -47), (0, 26, -53)], (0, 26, -55), aim=(4, 0, 0), jaw=38, arms="strike")
def berserk(): return creature([(0, 36, -9), (0, 40, -18), (0, 50, -18), (-1, 57, -12), (-1.5, 65, -12), (-1, 70, -17)], (-1, 70, -19), aim=(30, 8, -14), jaw=66, rage=True, arms="rage")

def view(B, yaw, pitch=6, W=760, H_=700, only=None): return framed(D.items(B.m, {}) if only is None else only, yaw, pitch, W, H_, sky=(150, 160, 160))
if __name__ == "__main__":
    P = HERE / "pictures"; P.mkdir(exist_ok=True)
    a, b, c, d, g = calm(), stare(), snap(), berserk(), gaze()
    print(sum(len(q[2]) for q in a.m.b.values()), "boxes")
    sheet([view(a, 90), view(g, 180, -4), view(b, 180, -4), view(a, 148, -4), view(c, 90), view(d, 138, -4)], 2, P / "concept.png")
    def close(B, yaw, pitch):
        items = D.items(B.m, {}); keep = [it for n, it in zip(B.m.b, items) if int(n[1:]) > B.first]
        return framed(keep, yaw, pitch, 760, 620, sky=(150, 160, 160))
    sheet([close(g, 180, 0), close(b, 180, 0), close(a, 90, 0), close(a, 148, -8)], 2, P / "face.png")
