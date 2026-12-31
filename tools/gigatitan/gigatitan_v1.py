"""Gigatitan: body, coats and moves, written straight as Bedrock files (geometry, two sheets, clips). Every picture is drawn from those files, never from this model.
    uv run -q --with pillow --with numpy python gigatitan_v1.py build OUT        geometry, sheets, clips, and the counts
    uv run -q --with pillow --with numpy python gigatitan_v1.py look OUT PNG [coat] [clip@second] [yaw,pitch ...]
Numbers of the file: 16 units a block, front is -z, the animal's left is x > 0 and is the only side drawn; the right one is its mirror and shares the paint.
Measures: Schubnel and others 2021, figure 6c (bar of 50 mm), .44 units a millimetre; trunk and legs 1.6 times as thick, to carry a rider (step)."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
A = lambda *v: np.array(v, float); unit = lambda v: np.asarray(v, float) / np.linalg.norm(v); MX = np.diag([-1., 1, 1])
AXIS = {"north": (2, 0, 0, 1, 1, -1), "south": (2, 1, 0, -1, 1, -1), "east": (0, 0, 2, -1, 1, -1), "west": (0, 1, 2, 1, 1, -1), "up": (1, 1, 0, 1, 2, -1), "down": (1, 0, 0, 1, 2, 1)}
def rot(x, y, z):
    x, y, z = np.radians([-x, y, -z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return A([cz, -sz, 0], [sz, cz, 0], [0, 0, 1]) @ A([cy, 0, sy], [0, 1, 0], [-sy, 0, cy]) @ A([1, 0, 0], [0, cx, -sx], [0, sx, cx])
def angles(R):
    b = math.asin(np.clip(-R[2, 0], -1, 1)); return np.round(np.degrees([-math.atan2(R[2, 1], R[2, 2]), b, -math.atan2(R[1, 0], R[0, 0])]), 3)
hx = lambda s: A(*[[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()])
def ramp(R, t): t = np.clip(np.nan_to_num(t), 0, 1) * (len(R) - 1); i = np.minimum(t.astype(int), len(R) - 2); f = (t - i)[..., None]; return R[i] * (1 - f) + R[i + 1] * f
def h3(i, j, k, s=0): n = np.sin(i * 127.1 + j * 311.7 + k * 74.7 + s * 53.3) * 43758.5453; return n - np.floor(n)
def noise(P, k, s=0):
    q = np.asarray(P, float) / k; i = np.floor(q); f = q - i; f = f * f * (3 - 2 * f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + h3(i[..., 0] + a, i[..., 1] + b, i[..., 2] + c, s) * np.abs(1 - a - f[..., 0]) * np.abs(1 - b - f[..., 1]) * np.abs(1 - c - f[..., 2])
    return o
def mixc(c, k, d): k = np.clip(k, 0, 1)[..., None]; return c * (1 - k) + d * k
# ---- the model ------------------------------------------------------------------------------------------------------------------------------
class Mob:
    def __init__(s): s.b, s.par, s.piv = {}, {}, {}
    def bone(s, n, par, piv): s.b[n] = []; s.par[n] = par; s.piv[n] = A(*piv)
    def box(s, n, c, size, f, res=2, R=np.eye(3), faces="north south east west up down", twin=False):
        """twin: the same box on the other side of the same bone (for bones in the middle)"""
        q = dict(c=A(*c), s=A(*size), R=np.asarray(R, float), f=f, res=res, faces=faces.split(), key=(n, len(s.b[n]))); s.b[n].append(q)
        if twin: s.b[n].append(flip(q))
    def rod(s, n, p, q, w0, w1, f, res=2, h=1., up=(0, 1, 0), parts=1, faces="north south east west up down", over=.0, twin=False):
        """a limb from p to q that tapers in steps; h: height against width"""
        p, q = A(*p), A(*q); z = unit(q - p); x = np.cross(up, z); x = unit(x); R = np.stack([x, np.cross(z, x), z], 1); L = np.linalg.norm(q - p)
        for i in range(parts):
            a, b = i / parts, (i + 1) / parts; w = w0 + (w1 - w0) * (a + b) / 2; m = p + (q - p) * (a + b) / 2; s.box(n, m, (w, w * h, L / parts + over * 2), f, res, R, faces, twin)
def flip(q): return {**q, "c": q["c"] * A(-1, 1, 1), "R": MX @ q["R"] @ MX, "flip": not q.get("flip", False)}
def paint(q, face):
    ax, far, r, rs, d, ds = AXIS[face]; S = q["s"]; w, h = (max(1, int(round(S[k] * q["res"]))) for k in (r, d)); u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); L = np.zeros((h, w, 3)); L[..., ax] = (far - .5) * S[ax]; L[..., r] = (u - .5) * S[r] * rs; L[..., d] = (v - .5) * S[d] * ds
    N = np.zeros(3); N[ax] = 1 if far else -1; return q["f"](L @ q["R"].T + q["c"], q["R"] @ N, L, S)
# ---- coats ----------------------------------------------------------------------------------------------------------------------------------
COATS = {   # bark and dead leaf: a hunter that waits on a trunk (Sharov: dark bands across the wings). lichen: grey, and a blue that only an open wing shows, as in band-winged grasshoppers (Oedipoda), its living kin
    "leaf": dict(body="1c110a 33200f 523619 74512a 94703f b7935c d9bd88", leg="1f130b 3a2412 5b3c1d 7d5930 a07d4c c8a874", wing="2a190c 4b2f15 74502a 9a7340 ba9358 d3b27a e9d2a2", band="1a0f08 2d1a0d 452b15", vein="e0c48f", hind="4a2208 7c3c0c ac5f16 cf8a30 e4b25c f2d592", rim="140b06 24140b 3a2111", eye="160b08 32170f 5a2c1a 8c4a28 b87342 dba56c"),
    "lichen": dict(body="15181a 282d2c 434a46 667067 8a9587 b0b9a8 d6dccb", leg="171a1a 2e3331 4b524c 6d776c 959f90 c2cab8", wing="1e2423 38413c 59655b 7d8b7a 9fab96 bfc8b2 dfe4d0", band="101413 1f2725 333d38", vein="d8dfca", hind="06264a 0b4678 1469a6 2b8fc8 5cb6de a2dbea", rim="07090c 10151b 1f2830", eye="0c0f12 1c2426 35443f 566a5c 80967e b2c2a2"),
}
class Look: pass
def look(c): k = Look(); [setattr(k, a, hx(b)) for a, b in COATS[c].items()]; return k
def bark(R, lo, hi, dark=(), k=1.6, amp=.34, ends=.0, seed=0, low=.3):
    """hard skin: pale above, deep below, streaks along the body, small pits; dark: (place on z, reach) of the seams"""
    def f(P, N, L, S):
        q = P * A(1.4, 1.4, .5); t = .36 + .26 * N[1] + .2 * np.clip((P[..., 1] - lo) / (hi - lo), 0, 1) + amp * (noise(q, k, seed) - .5) + .12 * (noise(P, .6, seed + 4) - .5); c = ramp(R, t)
        for z, w in dark: d = P[..., 2] - z; c = c * (1 - .62 * np.exp(-(d / w) ** 2))[..., None]; c = mixc(c, .5 * np.exp(-((d + 1.7 * w) / (.6 * w)) ** 2), R[-1])
        if ends: e = np.abs(L[..., 2]) / (S[2] / 2); c = c * (1 - ends * np.clip((e - .7) / .3, 0, 1))[..., None]
        return c * (1 - low * max(0, -N[1]))
    return f
def limb(R, p, q, rings=(), seed=0, joint=.16):
    """dark at both joints, pale ridge above, two broken rings"""
    p, q = A(*p), A(*q); L_ = np.linalg.norm(q - p); z = (q - p) / L_
    def f(P, N, L, S):
        s = (P - p) @ z / L_; n = noise(P * A(1.2, 1.2, 1.2), 1.3, seed); t = .42 + .24 * N[1] + .3 * (n - .5) + .1 * (noise(P, .55, seed + 2) - .5); c = ramp(R, t); k = np.clip(1 - s / joint, 0, 1) + np.clip(1 - (1 - s) / joint, 0, 1); c = c * (1 - .6 * np.clip(k, 0, 1))[..., None]
        for a, w in rings: c = c * (1 - .5 * np.exp(-((s - a + .05 * (n - .5)) / w) ** 4))[..., None]
        return c
    return f
def horn(R, p, q, tip="120b08"):
    p, q = A(*p), A(*q); L_ = np.linalg.norm(q - p); z = (q - p) / L_; T = hx(tip)[0]
    def f(P, N, L, S): s = np.clip((P - p) @ z / L_, 0, 1); return mixc(ramp(R, .62 + .2 * N[1] + .2 * (noise(P, .8, 7) - .5)), (s - .35) / .5, T + 18 * max(0, N[1]))
    return f
def face(R):
    """the skin of the head, a pale mask between two dark seams that run from the feelers to the jaws, and three small simple eyes"""
    base = bark(R, 9, 18, [(-12.4, .5)], 1.2, .32, seed=3)
    def f(P, N, L, S):
        c = base(P, N, L, S); x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; w = 1.5 + .16 * (17 - y) + .1 * (z + 21); c = c * (1 - .5 * np.exp(-((x - w) / .3) ** 2))[..., None]; c = mixc(c, .3 * (x < w - .4), R[-2])
        for a, b, q in ((0, 14.2, -20.1), (1.25, 16.1, -18.4)): d = np.sqrt((x - a) ** 2 + (y - b) ** 2 + (z - q) ** 2 * .5); c = mixc(c, np.clip(1.5 - d / .55, 0, 1), R[0] * .7)
        return c
    return f
flat = lambda c: (lambda P, N, L, S: np.broadcast_to(np.asarray(c, float), P.shape).copy() * (1 + .12 * N[1]))
def facets(R):
    """a compound eye: rows of facets, pale above, a dark belt across, deep edge. The dark false pupil is a piece of its own that slides"""
    def f(P, N, L, S):
        Q = (P - EYE * A(1, 1, 1)) @ ER; y, z = Q[..., 1], Q[..., 2]; row = np.floor(y / .66); on = np.mod(np.floor(z / .66 + .5 * np.mod(row, 2)), 2); r = np.hypot(y / 2.9, z / 3.2); t = .46 + .17 * y / 2.7 + .17 * on - .2 * np.clip(r - .55, 0, 1) + .1 * N[1]; belt = np.exp(-((y + .5 - .12 * z) / .5) ** 2); c = ramp(R, t - .2 * belt); d = np.hypot(y - 1.5, z + 1.2); c = mixc(c, .34 * np.clip(1.3 - d / .6, 0, 1) * (N @ EO > .8), A(255, 246, 226)); return mixc(c, np.clip((r - .9) / .12, 0, 1), hx("2c2114")[0])
    return f
# ---- the wings: one plane, s along the wing and q across it from the fore edge ----------------------------------------------------------------
FORE = dict(s=[0, 4, 14, 30, 50, 60, 65, 68], lead=[5.2, 3.4, 1., 0, .8, 3.0, 5.4, 9], trail=[8.4, 11., 14.6, 17, 16.6, 14.2, 11.8, 9.2])
HIND = dict(s=[0, 4, 14, 28, 44, 56, 62, 65], lead=[4.6, 3., 1.0, 0, .4, 2.6, 5, 8.4], trail=[9., 15.5, 19.6, 18.4, 15.4, 13., 11, 8.8])
def fore_paint(K):
    def f(s, q):
        P = np.stack([q, 0 * q, s], -1); a, b = np.interp(s, FORE["s"], FORE["lead"]), np.interp(s, FORE["s"], FORE["trail"]); w = np.maximum(b - a, .1); t = (q - a) / w; edge = np.minimum(q - a, b - q)
        n = noise(P * A(1, 1, .6), 3.2, 3); c = ramp(K.wing, .5 + .34 * (n - .5) + .16 * (noise(P * A(1.6, 1, .5), 1., 5) - .5) - .1 * t)
        # dark bands across, with torn borders (Sharov 1968)
        for at, wd in ((13, 2.6), (27, 3.2), (42.5, 3.6), (56, 3.)): d = np.abs(s - at + 3.4 * (t - .5) + 4.2 * (noise(P, 2.6, 9) - .5)) / wd; c = mixc(c, np.clip(2.6 - 2.6 * d, 0, .82), ramp(K.band, .3 + .7 * noise(P, 1.1, 11)))
        v = K.vein[0]; line = lambda k, r=.24: np.abs(q - k) < r
        fan = np.clip(s / 16, 0, 1); mid = a + w * (.56 - .04 * fan); half = 3.5 * np.sqrt(np.clip(1 - ((s - 29) / 20.) ** 2, 0, 1)); field = np.abs(q - mid) < half
        # short oblique veins of the fore edge, comb of the hind edge
        c = mixc(c, .34 * ((np.mod(s - 1.4 * (q - a), 2.4) < .5) & (t < .16)), v); c = mixc(c, .34 * ((np.mod(s - 1.25 * (q - mid), 3.2) < .45) & (q > mid + half + .3)), v); c = mixc(c, .26 * ((np.mod(s + .5 * q, 2.6) < .4) & (t > .17) & (q < mid - half - .2)), v)
        for k in (.16, .29): c = mixc(c, .62 * line(a + w * (k + (.5 - k) * .5 * (1 - fan) ** 2)), v)
        # the ridged field: large cells between two branches of one vein, each split by a fine net; ridge pale, furrow dark
        cell = np.mod(s + .16 * (q - mid) ** 2 * .3, 2.4) / 2.4; r = np.where(cell < .3, 1.34, np.where(cell > .66, .62, .92)); net = (np.mod(np.floor((q - mid) / .8) + np.floor(s / .8), 2) == 0) * .1; c = np.where(field[..., None], np.clip(c * (r + net)[..., None], 0, 255), c); rim = np.abs(np.abs(q - mid) - half) < .3; c = mixc(c, .75 * (rim & (half > .2)), v); c = mixc(c, .7 * (line(mid) & (half < .3)), v)
        c = c * (1 - .42 * np.clip(1 - edge / .9, 0, 1))[..., None]; bite = (noise(P, 2.1, 21) > .73) & (edge < .9) & (s > 20) & (t > .5); return np.where(((edge < 0) | bite)[..., None], np.nan, c)
    return f
def hind_paint(K):
    def f(s, q):
        P = np.stack([q, 0 * q, s], -1); a, b = np.interp(s, HIND["s"], HIND["lead"]), np.interp(s, HIND["s"], HIND["trail"]); w = np.maximum(b - a, .1); t = (q - a) / w; edge = np.minimum(q - a, b - q)
        c = ramp(K.hind, .52 + .26 * (noise(P * A(1, 1, .5), 3, 31) - .5) + .24 * (1 - s / 44) - .12 * t); d = (s - 43 + 9 * (t - .45) ** 2 * 3 + 2.6 * (noise(P, 2.4, 33) - .5)); c = mixc(c, np.clip(1 - np.abs(d) / 5.4, 0, 1) * 3, ramp(K.rim, .5 + .6 * (noise(P, 1.2, 35) - .5))); c = mixc(c, .85 * np.clip((s - 49.5) / 3, 0, 1), ramp(K.wing, .5 + .3 * (noise(P, 2, 37) - .5)))
        van = q - (6 + .34 * s); ray = np.arctan2(q - 6, s + 5) * 21; c = c * (1 - .3 * ((np.abs(np.mod(ray, 1) - .5) > .37) & (s > 3)))[..., None]; c = c * (1 - .16 * ((np.mod(s, 2.2) < .45)))[..., None]; c = c * (1 - .4 * np.clip(1 - edge / .9, 0, 1))[..., None]; return np.where((edge < 0)[..., None], np.nan, c)
    return f
def plate(m, n, o, sdir, qdir, s0, s1, q0, q1, f, res, squeeze=1.):
    """a rectangle of the wing plane, painted once and seen from both sides. o: where s = 0 and q = q0; squeeze: how narrow it is drawn, the clip widens it"""
    z, x = unit(sdir), unit(qdir); R = np.stack([-x, np.cross(z, -x), z], 1); w = (q1 - q0) * squeeze; c = A(*o) + z * (s0 + s1) / 2 + x * w / 2
    def g(P, N, L, S): return f(L[..., 2] + (s0 + s1) / 2, (w / 2 - L[..., 0]) / squeeze + q0)
    q = dict(c=c, s=A(w, .16, s1 - s0), R=R, f=g, res=res, faces=["up"], key=(n, len(m.b[n])), stretch=1 / squeeze); m.b[n].append(q)
HINGE, HINGE2, TIP, YL, SL = A(3.6, 18., -1), A(3.6, 17.2, 3.2), 42., 9.6, math.radians(4.2); NARROW = .5
def body(K):
    m = Mob(); B, G = K.body, K.leg
    m.bone("body", None, (0, 12.5, 0)); m.bone("abdomen", "body", (0, 12.6, 6)); m.bone("head", "body", (0, 13, -11.6))
    # thorax, and the saddle of the pronotum with its hanging lobes
    m.box("body", (0, 12.6, 1.6), (9.4, 8.4, 11), bark(B, 8, 17, [(1.2, .5)]), 1.5, faces="up down east west south"); m.box("body", (0, 12.8, 1.6), (7, 9.6, 11.4), bark(B, 8, 17, [(1.2, .5)]), 1.5, faces="up down south")
    m.box("body", (0, 12.4, -7), (7, 7.6, 9), bark(B, 8, 17), 1, faces="down north east west")
    sad = bark(B, 7, 18.4, [(-3.0, .4), (-11.2, .5)], 1.5, .4); m.box("body", (0, 17.2, -11), (8.6, 1.7, 2.6), sad, 2.5, faces="up north south east west"); m.box("body", (0, 16.8, -7.6), (8.2, 1.5, 4.6), sad, 2.5, faces="up north south east west"); m.box("body", (0, 17.4, -3.6), (10, 1.7, 4.2), sad, 2.5, faces="up north south east west")
    for z, y0, l, x in ((-10.6, 9.6, 3.4, 4.55), (-7.4, 8.8, 4, 4.6), (-3.7, 8.2, 4.2, 5.1)): m.box("body", (x, (y0 + 17) / 2, z), (1.1, 17 - y0, l), sad, 2, rot(0, 0, -7), "west north south down", twin=True)
    # abdomen: soft plates that overlap, two short cerci, a short ovipositor
    W = [(6, 5.8, 9.6, 8), (11.4, 5.6, 11, 8.2), (16.6, 5.4, 11, 7.8), (21.6, 5.2, 9.8, 7), (26.4, 4.6, 7.6, 5.8), (30.4, 3, 4.8, 4)]
    for z, l, w, h in W:
        y = 12.6 - (z - 6) * .055; f = bark(B, y - h / 2, y + h / 2, [(z + l - .4, .5)], 1.7, .4, seed=int(z)); m.box("abdomen", (0, y, z + l / 2), (w, h * .64, l), f, 1.5, faces="up down east west south"); m.box("abdomen", (0, y, z + l / 2), (w * .7, h, l + .2), f, 1.5, faces="up down south")
    m.rod("abdomen", (1.6, 12, 32.6), (3.6, 12.4, 37), 1.2, .5, horn(B, (1.6, 12, 32.6), (3.6, 12.4, 37)), 2, parts=2, twin=True); m.rod("abdomen", (0, 10.8, 32), (0, 10.6, 36), 1.1, .6, horn(B, (0, 10.8, 32), (0, 10.6, 36)), 2, h=1.7, parts=2)
    # head: longer than high, narrower ahead, jaws in front. Eyes high on the sides, turned a little up and ahead
    H = face(B); m.box("head", (0, 13.6, -14.8), (7.8, 6.8, 5.6), H, 2, faces="north up down east west"); m.box("head", (0, 13.4, -18), (6.8, 6.4, 4), H, 3, rot(5, 0, 0), "north up east west down"); m.box("head", (0, 12.6, -20.9), (5.4, 5.4, 3), H, 3, rot(12, 0, 0), "north up east west down"); m.box("head", (0, 16.2, -15.4), (4.6, 2.4, 5.4), H, 2.5, rot(7, 0, 0), "north up east west south"); m.box("head", (0, 10.6, -22.7), (3.8, 2.8, 1.4), bark(B[2:], 9, 13, k=.9, seed=8), 2.5, rot(14, 0, 0), "north up east west down")
    m.box("head", EYE - EO * 1.9, (2.2, 6., 6.6), bark(B * .5, 9, 20, k=1), 1, ER, "west north south up down", twin=True)
    for out_, h, w in ((-.4, 5.6, 4.2), (-.46, 4.2, 6.2), (.4, 4.7, 3.4), (.36, 3.4, 5.2), (1.0, 3., 3.4)): m.box("head", EYE + EO * (out_ - .5), (1.6, h, w), facets(K.eye), 3, ER, "west north south up down", twin=True)
    for p, q, w in (((2.2, 9.8, -20.4), (3.2, 7.2, -22.4), .9), ((3.2, 7.2, -22.4), (2.5, 5.8, -24.6), .75)): m.rod("head", p, q, w, w * .8, limb(G, p, q), 1.5, twin=True)
    eye = EYE + EO * 1.36
    for side, k in (("L", 1), ("R", -1)):
        X = A(k, 1, 1)
        def on(n, par, piv): m.bone(n + side, par, A(*piv) * X)
        def rod(n, *a, **o):
            if k > 0: m.rod(n + "L", *a, **o)
        on("pupil", "head", eye); on("jaw", "head", (2.7, 10.6, -21.4)); on("feeler", "head", (1.7, 16.4, -20.6)); on("arm", "body", (3.4, 12, -9.4)); on("shin", "arm" + side, ARM[1]); on("wing", "body", HINGE); on("tip", "wing" + side, wingpoint(TIP, 8.5)); on("hind", "body", HINGE2)
        for i, (hip, knee, *_r) in enumerate(LEGS): on(f"leg{i}", "body", hip); on(f"foot{i}", f"leg{i}{side}", knee)
    dark = flat((9, 7, 8)); m.box("pupilL", eye, (.3, 1.5, .8), dark, 1, ER, "north south west up down"); m.box("pupilL", eye, (.24, .8, 1.4), dark, 1, ER, "north south west up down")
    J = [(2.7, 10.6, -21), (4.1, 10.2, -24.4), (3.5, 9.9, -27.4), (1.2, 9.7, -29.2)]; JW = hx("1c0d08 3a1a0d 5a2c15 7a4624 a4713f")
    for i, w in enumerate((2.5, 2.1, 1.5)): m.rod("jawL", J[i], J[i + 1], w, w * .8, horn(JW, J[0], A(*J[3]) + A(0, 0, -1)), 3, h=1.15, over=.25)
    for a, b, w in (((3.2, 10, -26), (1.2, 9.8, -26.4), 1.1), ((3.4, 10.1, -24.6), (1.7, 9.9, -24.9), 1.2)): m.rod("jawL", a, b, w, w * .6, horn(JW, a, b), 3, parts=2)
    for i in range(len(FEEL) - 1): m.rod("feelerL", FEEL[i], FEEL[i + 1], 1.1 - .15 * i, 1. - .15 * i, limb(G, FEEL[i], FEEL[i + 1], [(.35, .1), (.8, .1)], i, .05), 1, over=.15)
    # the trap: thigh and shin, two rows of spines on the inner side of the shin (Sharov), one on the thigh that goes between them
    a, b, c, d = map(lambda v: A(*v), ARM); f = limb(G, a, b, [(.45, .1)], 1); m.rod("armL", a - unit(b - a) * .8, b, 4.4, 2.9, f, 2, h=1.25, parts=3, over=.25); f = limb(G, b, c, [(.6, .12)], 2); m.rod("shinL", b, c, 2.9, 1.8, f, 2.5, h=1.1, parts=2, over=.2); m.box("shinL", b, (3.1, 3.1, 3.1), bark(G * .7, 5, 20), 1.5, frame(b - a)); m.rod("shinL", c, d, 1.2, .7, limb(G, c, d, [(.3, .06), (.6, .06)], 5), 2, parts=2)
    inn, side_ = trap(); z = unit(c - b)
    for i, L_ in enumerate((3.2, 4.8, 3.6, 5.2, 3.8)):
        for e in (-1, 1): p = b + z * (2.2 + 2.05 * i) + side_ * e * .85 + inn * .7; q = p + unit(inn + side_ * e * .3 + z * .28) * L_; m.rod("shinL", p, p + (q - p) * .6, .95, .85, horn(G[2:], p, q), 2); m.rod("shinL", p + (q - p) * .5, q, .5, .4, horn(G[2:], p, q), 2)
    inn2 = unit(np.cross(side_, b - a)); inn2 = inn2 if inn2 @ (c - b) > 0 else -inn2; z = unit(b - a)
    for i, L_ in enumerate((2.8, 4., 3., 4.2, 2.8)): p = a + z * (5.6 + 2.2 * i) + inn2 * 1.5; q = p + unit(inn2 + z * .2) * L_; m.rod("armL", p, p + (q - p) * .6, 1., .9, horn(G[2:], p, q), 2); m.rod("armL", p + (q - p) * .5, q, .6, .5, horn(G[2:], p, q), 2)
    for i, (h, kn, an, to) in enumerate(LEGS):
        f = limb(G, h, kn, [(.42, .08), (.75, .06)], 10 + i); m.rod(f"leg{i}L", h, kn, 3.4, 2.1, f, 2, h=1.25, parts=3, over=.2); f = limb(G, kn, an, [(.3, .07), (.66, .07)], 20 + i); m.box(f"foot{i}L", kn, (2.3, 2.3, 2.3), bark(G * .7, 5, 24), 1.5, frame(A(*an) - A(*kn))); m.rod(f"foot{i}L", kn, an, 1.9, 1.2, f, 2, parts=2, over=.1); f = limb(G * .8, an, to, [(.3, .06), (.55, .06), (.8, .06)], 30 + i); m.rod(f"foot{i}L", an, to, 1.3, 1.5, f, 2, h=.7, parts=2)
        t = unit(A(*to) - A(*an)); s_ = unit(np.cross(t, (0, 1, 0)))
        for e in (-1, 1): p = A(*to) + s_ * e * .4; m.rod(f"foot{i}L", p, p + unit(t + s_ * e * .55 + A(0, -.18, 0)) * 1.9, .6, .4, flat((30, 20, 14)), 1)
    # wings: a strip that hangs along the fore edge, the broad field, and the tip on a joint of its own
    FP, HP = fore_paint(K), hind_paint(K); dz = A(0, -math.sin(SL), math.cos(SL)); cut = 3.4; o = lambda q: A(YL - q, HINGE[1], HINGE[2]); down = unit(A(-1, .62, 0))
    for n, s0, s1 in (("wingL", 0, TIP + 1), ("tipL", TIP - .6, 68)):
        plate(m, n, o(cut - .4), dz, (-1, 0, 0), s0, s1, cut - .4, 17.2, FP, 2.5); e = o(cut) - down * cut; plate(m, n, e, dz, down, s0, s1, 0, cut + .4, FP, 2.5)
    w0 = wingpoint(0, 6.4); m.rod("wingL", w0 - A(1.4, .5, 1), wingpoint(9, 3.4) - A(0, .5, 0), 2.6, 1.4, limb(G, w0, wingpoint(9, 3.4)), 2, h=.7, parts=2)
    o2 = lambda q: A(HINGE2[0] + 3.2 - q * NARROW, HINGE2[1], HINGE2[2]); plate(m, "hindL", o2(0), dz, (-1, 0, 0), 0, 65, 0, 19.8, HP, 2, NARROW)
    for n in [x for x in m.b if x.endswith("L")]: m.b[n[:-1] + "R"] = [flip(q) for q in m.b[n]]
    for n, up in (("wingR", .5), ("tipR", .5), ("hindR", .3)):
        for q in m.b[n]: q["c"] = q["c"] + A(0, up, 0)
        m.piv[n] = m.piv[n] + A(0, up, 0)
    return m
def wingpoint(s, q): return A(YL - q, HINGE[1] - s * math.sin(SL), HINGE[2] + s * math.cos(SL))
def frame(z): z = unit(z); x = unit(np.cross((0, 1, 0), z)); return np.stack([x, np.cross(z, x), z], 1)
def trap():
    """inner side of the shin (towards the thigh) and the line across both"""
    a, b, c, _ = map(lambda v: A(*v), ARM); s_ = unit(np.cross(b - a, c - b)); z = unit(c - b); i = np.cross(s_, z); return (i if i @ (a - b) > 0 else -i), s_
ER = rot(0, 24, -20); EO = ER @ A(1, 0, 0); EYE = A(4.4, 15.4, -16.6)
ARM = [(3.6, 10.6, -9.4), (15.8, 12.8, -20.6), (10.6, 5.6, -28.6), (9, 1.4, -32.2)]
LEGS = [((4.2, 12, 0), (17, 17, -8), (23, 2.2, -12.6), (26, .8, -16.8)), ((4.2, 12, 5.4), (15.2, 17.6, 13.4), (20, 2.2, 19.4), (22.4, .8, 24.2))]
FEEL = [(1.7, 16.4, -20.6), (5, 22.6, -28), (13, 27.4, -37), (25, 28.4, -44), (38, 25.4, -46.5), (50, 20, -44.5)]
# ---- writing the files ----------------------------------------------------------------------------------------------------------------------
def pack(tiles, W=256):
    """shelves with a sky line: (h, w) -> (x, y)"""
    sky = np.zeros(W, int); at = {}
    for k in sorted(tiles, key=lambda k: (-tiles[k][0], -tiles[k][1])):
        h, w = tiles[k]; best = min(((int(sky[x:x + w].max()), x) for x in range(0, W - w + 1)), key=lambda v: v); at[k] = (best[1], best[0]); sky[best[1]:best[1] + w] = best[0] + h
    return at, int(sky.max())
def export(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); M = {c: body(look(c)) for c in COATS}; first = M["leaf"]; T = {c: {} for c in COATS}
    for c, m in M.items():
        for n, qs in m.b.items():
            for q in qs:
                if q.get("flip"): continue
                for f in q["faces"]:
                    p = paint(q, f); T[c][q["key"], f] = np.dstack([np.nan_to_num(np.clip(p, 0, 255)), np.where(np.isnan(p[..., 0]), 0, 255)]).astype(np.uint8)
    at, H = pack({k: v.shape[:2] for k, v in T["leaf"].items()}); H = -(-H // 8) * 8; used = sum(v.shape[0] * v.shape[1] for v in T["leaf"].values())
    for c in COATS:
        im = np.zeros((H, 256, 4), np.uint8)
        for k, t in T[c].items(): x, y = at[k]; im[y:y + t.shape[0], x:x + t.shape[1]] = t
        Image.fromarray(im).save(out / f"qol_gigatitan_{c}.png", optimize=True)
    bones = []; r4 = lambda v: [round(float(x) + 0., 3) for x in v]; faces = 0
    for n, qs in first.b.items():
        cs = []
        for q in qs:
            uv = {}
            for f in q["faces"]:
                g = f
                if q.get("flip"): g = {"east": "west", "west": "east"}.get(f, f)
                h, w = T["leaf"][q["key"], f].shape[:2]; x, y = at[q["key"], f]; uv[g] = {"uv": [x + w, y], "uv_size": [-w, h]} if q.get("flip") else {"uv": [x, y], "uv_size": [w, h]}; faces += 1
            cube = {"origin": r4(q["c"] - q["s"] / 2), "size": r4(q["s"]), "uv": uv}; a = angles(q["R"])
            if np.abs(a).max() > .01: cube["pivot"] = r4(q["c"]); cube["rotation"] = r4(a)
            cs.append(cube)
        b = {"name": n, "pivot": r4(first.piv[n])}
        if first.par[n]: b["parent"] = first.par[n]
        if cs: b["cubes"] = cs
        bones.append(b)
    geo = {"format_version": "1.16.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_gigatitan", "texture_width": 256, "texture_height": H, "visible_bounds_width": 12, "visible_bounds_height": 6, "visible_bounds_offset": [0, 1.5, 0]}, "bones": bones}]}
    (out / "gigatitan.geo.json").write_text(json.dumps(geo, indent=1)); n = sum(len(b.get("cubes", [])) for b in bones); print(f"{len(bones)} bones, {n} boxes, {faces} faces, sheet 256x{H} ({used / 256 / H:.0%} full), {256 * H * 4 * len(COATS) / 1000:.0f} KB for {len(COATS)} coats")
    try: import gigatitan_moves as MV
    except ImportError: return
    MV.write(out, first)
# ---- looking at the files -------------------------------------------------------------------------------------------------------------------
def key(v, t, rest):
    if v is None: return A(*rest)
    if not isinstance(v, dict): return A(*(v if isinstance(v, list) else [v] * 3))
    k = sorted(v, key=float); T = [float(x) for x in k]; return A(*[np.interp(t, T, [v[x][i] if isinstance(v[x], list) else v[x] for x in k]) for i in range(3)])
class Files:
    def __init__(s, out):
        s.out = Path(out); s.g = json.loads((s.out / "gigatitan.geo.json").read_text())["minecraft:geometry"][0]; p = s.out / "gigatitan.animation.json"; s.clips = {k.rsplit(".", 1)[1]: v for k, v in json.loads(p.read_text())["animations"].items()} if p.exists() else {}; s.im = {c: np.asarray(Image.open(s.out / f"qol_gigatitan_{c}.png").convert("RGBA")) for c in COATS}
    def frames(s, parts, extra=None):
        """parts: [(clip, second, weight)]; turns are added to the rest, channel by channel, as the game does"""
        B = {b["name"]: b for b in s.g["bones"]}; memo = {}; V = {}
        for n in B:
            r, p, k = A(0, 0, 0), A(0, 0, 0), A(1, 1, 1)
            for c, t, w in parts:
                ch = s.clips[c]["bones"].get(n, {}); r = r + key(ch.get("rotation"), t, (0, 0, 0)) * w; p = p + key(ch.get("position"), t, (0, 0, 0)) * w; k = k * (1 + (key(ch.get("scale"), t, (1, 1, 1)) - 1) * w)
            e = (extra or {}).get(n, {}); V[n] = (r + A(*e.get("rotation", (0, 0, 0))), p + A(*e.get("position", (0, 0, 0))), k)
        def bone(n):
            if n not in memo: b = B[n]; R, t = bone(b["parent"]) if "parent" in b else (np.eye(3), np.zeros(3)); r, p, k = V[n]; o = A(*b["pivot"]); Q = rot(*(r + A(*b.get("rotation", (0, 0, 0))))) * k; memo[n] = R @ Q, R @ (o - Q @ o + p) + t
            return memo[n]
        return {n: bone(n) for n in B}
    def quads(s, parts=(), extra=None, place=None):
        F = s.frames(parts, extra); o = []; G, g0 = place or (np.eye(3), np.zeros(3))
        for b in s.g["bones"]:
            R, t = F[b["name"]]; R, t = G @ R, G @ t + g0
            for c in b.get("cubes", []):
                lo, S = A(*c["origin"]), A(*c["size"]); p = A(*c.get("pivot", (0, 0, 0))); Q = rot(*c.get("rotation", (0, 0, 0)))
                for f, u in c["uv"].items():
                    ax, far, r, rs, d, ds = AXIS[f]; a = lo.copy(); a[ax] += S[ax] * far; X, Y = np.zeros(3), np.zeros(3); X[r] = S[r] * rs; Y[d] = S[d] * ds; a -= np.minimum(X, 0) + np.minimum(Y, 0); o.append((R @ (Q @ (a - p) + p) + t, R @ Q @ X, R @ Q @ Y, *u["uv"], *u["uv_size"], 0))
        return o
def render(sets, yaw, pitch, W, H, px, mid, sky=(198, 205, 210), ss=2, cull=False):
    """sets: [(quads, sheet)]. yaw 0 looks at the face; the numbers of the file run against the game in x, so the picture is turned over"""
    W, H, px = W * ss, H * ss, px * ss; a, b = math.radians(yaw), math.radians(pitch); n = A(math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b)); r = unit(np.cross((0, 1, 0), n)); V = np.stack([r, np.cross(n, r), n]); im = np.empty((H, W, 3)); im[:] = sky; zb = np.full((H, W), -1e9); lit = unit(A(-.35, .85, .45)); m = V @ A(*mid) * px
    for Q, tex in sets:
        th, tw = tex.shape[:2]
        for o, x, y, u0, v0, uw, vh, *_ in Q:
            nn = np.cross(x, y); l = np.linalg.norm(nn)
            if l < 1e-9: continue
            nn = V @ nn / l; nn = nn if nn[2] > 0 else -nn; o, x, y = V @ o * px - m, V @ x * px, V @ y * px; ox, oy = o[0] + W / 2, H / 2 - o[1]; rx, ry, dx, dy = x[0], -x[1], y[0], -y[1]; E = rx * dy - ry * dx
            if abs(E) < .02: continue
            xs, ys = (ox, ox + rx, ox + dx, ox + rx + dx), (oy, oy + ry, oy + dy, oy + ry + dy); x0, x1, y0, y1 = max(0, int(min(xs))), min(W, int(max(xs)) + 2), max(0, int(min(ys))), min(H, int(max(ys)) + 2)
            if x0 >= x1 or y0 >= y1: continue
            X, Y = np.arange(x0, x1)[None] + .5 - ox, np.arange(y0, y1)[:, None] + .5 - oy; u, v = (X * dy - Y * dx) / E, (Y * rx - X * ry) / E; k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1); z = o[2] + u * x[2] + v * y[2]; s = (slice(y0, y1), slice(x0, x1)); k &= z > zb[s]
            if not k.any(): continue
            c = tex[np.clip(np.floor(v0 + v[k] * vh).astype(int), 0, th - 1), np.clip(np.floor(u0 + u[k] * uw).astype(int), 0, tw - 1)]; on = c[:, 3] > 127; k[k] = on; zb[s][k] = z[k]; im[s][k] = np.clip(c[on, :3] * (.6 + .46 * max(0, float(nn @ lit))), 0, 255)
    im = im.reshape(H // ss, ss, W // ss, ss, 3).mean((1, 3)); return Image.fromarray(im.astype(np.uint8)[:, ::-1])
if __name__ == "__main__":
    if sys.argv[1] == "build": export(sys.argv[2])
    if sys.argv[1] == "look":
        f = Files(sys.argv[2]); coat, parts, views = "leaf", [], []
        for a in sys.argv[4:]:
            if a in COATS: coat = a
            elif "@" in a: c, t = a.split("@"); parts.append((c, float(t), 1))
            else: views.append([float(x) for x in a.split(",")])
        q = f.quads(parts); ims = [render([(q, f.im[coat])], v[0], v[1], 760, 560, *(v[2:3] or [7]), v[3:6] or (0, 11, 12)) for v in views]; cols = min(2, len(ims)); S = Image.new("RGB", (760 * cols, 560 * -(-len(ims) // cols)))
        for i, x in enumerate(ims): S.paste(x, (i % cols * 760, i // cols * 560))
        S.save(sys.argv[3])
