"""Baryonyx from concept: the owner's words and references, not the earlier model. A drawing only, not in the pack.
python3 baryonyx_concept.py writes pictures beside it. Built like tools/humbaba: boxes from point to point, painted in world space."""
import sys, math
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / "remodel"))
from paint import *

SLATE = hexs("0f151b", "18212a", "222f3a", "2f404c", "405461", "556b76", "70858c")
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
        for where, way in (((6, 36, -2), (.2, .75, .63)), ((-4.5, 33, 8), (.1, .9, -.4)), ((2.6, 47, -19), (.3, .5, .8)), ((-7, 26, 3), (0, .6, .8))):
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
    seg(V(0, .2, 1.6), V(0, .6, -4.8), 5.6, 4.6, face)                                  # skull, narrow
    seg(V(0, 1.5, -4), V(0, .1, -10), 2.9, 2.6, skin(3.2, .5))                           # the long snout, pinched
    seg(V(0, .1, -9.5), V(0, -.7, -15), 1.9, 2, skin(2.4, .46))
    seg(V(0, -.4, -14.4), V(0, -.9, -17.2), 3.3, 2.2, bloodied(skin(2.8, .42), V(0, -1.5, -17), 6))                    # the rosette
    seg(V(0, -.9, -16.8), V(0, -3, -18.4), 2.1, 1.6, skin(2, .36))                       # and its hooked tip
    seg(V(0, 2.6, -2.5), V(0, 3, -7.6), .5, 1.5, grain(INKY, .7, .6, .7), False)         # a thin blade of a crest
    for k in (-1, 1):
        seg(V(k * 1, -1.2, -3.4), V(k * .6, -1.45, -13.8), .55, .7, gum, False)        # lipless: the gum line shows
        seg(V(k * .9, 1.5, -6.8), V(k * .75, 1.1, -8.4), .5, .5, grain(INKY, .1), False)  # nostril, far back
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
            fang(V(k * x, y, z), V(k * (x + .35), y - L, z + .3), .42)
            x2 = np.interp(z - .65, (-15, -4.2), (.95, 1.85)); fang(Vj(k * x2, -2.5, z - .65), Vj(k * (x2 + .25), -2.5 + L * .8, z - .45), .38)
        for x, z, L in ((1.55, -15.2, 3.4), (1.5, -16.6, 2.2), (.6, -17.4, 2.8)): fang(V(k * x, -1.6, z), V(k * (x + .2), -1.6 - L, z + .5), .6)
        fang(Vj(k * 1.3, -2.6, -16), Vj(k * 1.7, .2, -16.4), .55)
    # ---- throat: a pelican's slack pouch
    pouch = grain(BARE, .45, .8, 1.2)
    for z, drop, w in ((-11, .9, 1.3), (-8.8, 2, 1.9), (-6.6, 3.3, 2.4), (-4.4, 4, 2.7), (-2.2, 3.6, 2.8), (0, 2.6, 2.6)):
        t = Vj(0, -3.3, z) if z < -1 else V(0, -2.4, 1)
        seg(t, t - up * drop, w, 2.5, pouch, False)
    # ---- the eyes: too high, too round, too far forward; a black mask round them and no lid to soften them
    for k in (-1, 1):
        c = V(k * 3.55, 1.35, -3.9)
        yaw = k * 74; Re = rot(0, yaw, 0)                                                # turned to look ahead
        def paint(x, y, z, c=c, Re=Re):
            L = (np.stack(np.broadcast_arrays(x, y, z), -1) - c) @ (R @ Re); u, v = L[..., 2] / 2.45, L[..., 1] / 2.45; d = np.hypot(u, v)
            col = ramp(INKY, .2 + .4 * smooth(x, y, z, .6))
            if rage:
                col = put(col, d < .92, ramp(PALE, np.clip(.99 - .3 * d, 0, .99))); col = put(col, (d < .92) & (np.abs(np.sin(np.arctan2(v, u) * 7 + d * 5)) < .1) & (d > .55), np.array((150, 40, 40.)))
                return col
            iris = np.clip(np.array((255, 178, 40.)) * (1.0 - .42 * np.clip(v + .25, 0, 1))[..., None] + np.array((0, 40, 20.)) * np.clip(-v, 0, 1)[..., None], 0, 255)
            col = put(col, d < .93, np.array((214, 208, 190.)))                          # a pale ring, like a swan drawn too carefully
            col = put(col, d < .76, iris); col = put(col, (d < .76) & (d > .64), iris * .45)
            col = put(col, np.hypot(u + .08, v - .02) < .3, np.array((4, 2, 4.)))
            col = put(col, np.hypot(u + .3, v - .32) < .13, np.array((255, 255, 250.))); col = put(col, np.hypot(u - .2, v + .38) < .07, np.array((255, 226, 190.)))
            return col
        B.turned(c, (1.3, 4.9, 4.9), R @ Re, Paint(paint, 6))
        seg(V(k * 2.1, 4.1, -.6), V(k * 3, 3.6, -4.6), 1.3, .8, skin(1.4, .24), False)     # a heavy ridge, falling to the snout
        seg(V(k * 2.6, -.2, -.6), V(k * 1.7, -.1, -5), .9, .9, skin(1.2, .2), False)

NECK_CALM = [(0, 36, -9), (0, 36.5, -18), (0, 45, -20), (0, 52, -13), (0, 59.5, -9), (0, 63, -13.5)]
def calm(**k): return creature(NECK_CALM, (0, 63, -16), aim=k.pop("aim", (-36, 0, 0)), **k)
NECK_GAZE = [(0, 36, -9), (0, 37, -19), (0, 46, -22), (0, 55, -17), (0, 63, -17), (0, 65, -22)]
def gaze(): return creature(NECK_GAZE, (0, 64.5, -24), aim=(-68, 0, 0), jaw=4)
def stare(): return creature([(0, 36, -9), (0, 37, -18), (0, 46, -20), (1.6, 53, -15), (4, 58, -13), (6, 58.5, -18)], (6.6, 58, -20.5), aim=(-20, -34, 38), jaw=5)
def snap(): return creature([(0, 35, -10), (0, 33, -20), (0, 30, -30), (0, 28, -39), (0, 27, -47), (0, 26, -53)], (0, 26, -55), aim=(4, 0, 0), jaw=38, arms="strike")
def berserk(): return creature([(0, 36, -9), (0, 40, -18), (0, 50, -18), (-1, 57, -12), (-1.5, 65, -12), (-1, 70, -17)], (-1, 70, -19), aim=(30, 8, -14), jaw=66, rage=True, arms="rage")

def view(B, yaw, pitch=6, W=760, H_=700, only=None): return framed(D.items(B.m, {}) if only is None else only, yaw, pitch, W, H_, sky=(150, 160, 160))
if __name__ == "__main__":
    P = HERE / "pictures"; P.mkdir(exist_ok=True)
    a, b, c, d, g = calm(), stare(), snap(), berserk(), gaze()
    print(sum(len(q[2]) for q in a.m.b.values()), "boxes")
    sheet([view(a, 90), view(g, 180, -8), view(b, 165, -4), view(d, 138, -4), view(c, 90), view(g, 135, -4)], 2, P / "concept.png")
    def close(B, yaw, pitch):
        items = D.items(B.m, {}); keep = [it for n, it in zip(B.m.b, items) if int(n[1:]) > B.first]
        return framed(keep, yaw, pitch, 760, 620, sky=(150, 160, 160))
    sheet([close(a, 90, 0), close(g, 180, -10), close(b, 165, -6), close(d, 140, 0)], 2, P / "face.png")
