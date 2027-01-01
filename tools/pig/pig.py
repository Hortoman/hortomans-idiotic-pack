"""The pig he sent a picture of (2027-01-01): the face first. Sculpted in clay (../ik/clay.py), photographed onto few faces, moved with ../ik/ik.py.
    A the one in the picture, a ginger kunekune type · B woolly: the same face in curls, with wattles · C the old boar: the same face gone wild
Measured on the picture in eye distances (10 units here): nose disc .71 wide and .47 high, .43 below the eyes; nostrils .33 apart; crown .8 above; ears reach .97 past the eyes.
    python3 pig.py head A          /tmp/pig_head_A.png, from the same side as his picture
    python3 pig.py write [A B C]   out/<name>/ : model, sheet, moves, read back and measured"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[0] / "ik"))
from clay import *
from mesh import Body, scene, look as view, seen
from ik import Skeleton, Pose, Gait, periodic, through, rx, ry, rz, V, unit
# ---- colours, read from the picture: root of the hair to its lit tip
RUST = hx("1e0f0a", "42200f", "723a19", "a05a2a", "c47f42", "dea461", "f2cb90"); SAND = hx("2a150c", "5c3016", "90582a", "bd8444", "dcae68", "f0cf92", "fbe8bc"); UMBER = hx("100807", "26120c", "44241a", "684028", "916640", "b8905e")
NOSE = hx("1c0b0c", "42201f", "6e3c3a", "8a5652", "a87670", "c89c90", "e6c8ba"); HOOF = hx("120c0a", "2c201a", "51402f", "7d6850", "a8937a")
GREY = hx("0a0808", "1d1715", "352a26", "54453c", "7c6a58", "ab977c", "d6c7a8"); SOOT = hx("080606", "150f0e", "281d1a", "40302a", "5f4a3e", "87705c", "b39c80"); NIGHT = hx("0c0707", "241516", "402629", "5f3d40", "83595a", "aa8280", "d0aeaa")
CREAM = hx("33200f", "6c4826", "a0783f", "cba566", "e6cb90", "f5e5b8", "fff6da"); HONEY = hx("2a1408", "582c10", "915221", "c2803c", "e0a860", "f1cb8c", "fbe6b8")
KIND = dict(A=dict(name="pig_ginger", a=RUST, b=SAND, c=UMBER, nose=NOSE, curl=0, tusk=0, wattle=0, wild=0, scale=.5),
            B=dict(name="pig_woolly", a=HONEY, b=CREAM, c=RUST, nose=NOSE, curl=1, tusk=0, wattle=1, wild=0, scale=.5),
            C=dict(name="pig_boar", a=SOOT, b=GREY, c=SOOT, nose=NIGHT, curl=0, tusk=1, wattle=0, wild=1, scale=.8))
EYE = V(4.95, 0, -6.6); HEAD = V(0, 21.5, -19); DISC = V(0, -3.9, -13.4); TILT = 17.0
# ---- the head; its own measure: between the eyes at 0, face to -z
def discof(P):
    """the nose: an upright oval plate that looks a little up, with a rolled rim"""
    q = (P - DISC) @ rx(TILT); x, y, z = q[..., 0], q[..., 1], q[..., 2]; w = 3.65 - .10 * np.maximum(-y, 0); r = (np.abs(x / w) ** 2.5 + np.abs(y / 2.55) ** 2.5 + 1e-9) ** (1 / 2.5); return q, r
def nose(P):
    q, r = discof(P); d = both((r - 1) * 2.35, np.abs(q[..., 2] - .2) - .85, .55); d = d - .22 * np.exp(-((r - .84) / .17) ** 2) * (q[..., 2] < .2) * (1 + .5 * (q[..., 1] > 0))
    d = d + .18 * np.exp(-(q[..., 0] / .35) ** 2) * (q[..., 2] < 0) * (q[..., 1] < .2); return cut(d, ball(half(q), (1.62, .12, -.9), (.86, .66, 1.45)), .25)
def face(P, k):
    Q = half(P); w = k["wild"]; d = ball(P, (0, 1.4, 1.8), (8.6, 6.6, 8.9)); d = join(d, ball(Q, (4.4, 3.4, .6), (4.6, 4.3, 6.6)), 1.8); d = join(d, ball(Q, (4.9, -4.4, .6), (5.5, 5.6, 8.2)), 1.6); M = P * (.90, 1, 1)
    d = join(d, cap(M, (0, -2.6, -3.5, 5.4), (0, -3.5, -8.0, 4.0), (0, -3.9, -10.3, 3.15)), 1.6); d = join(d, ball(Q, (4.6, -4.6, -6.6), (2.9, 2.9, 3.6)), 1.1)                            # muzzle; the pale cushion of the cheek beside it
    d = join(d, cap(Q, (1.5, 2.0, -6.2, 1.2), (4.6, 1.85, -6.0, 1.15), (7.2, .6, -3.6, 1.0)), 1.1); d = join(d, cap(Q, (0, -5.9, -11.6, 1.45), (2.4, -6.2, -10.6, 1.5), (4.0, -6.4, -8, 1.5)), .8)   # brow roll; upper lip
    d = cut(d, ball(Q, EYE + (0, .05, -.9), (.92, .70, 1.3)), .45); return d
def mouthline(P):
    """height of the slit of the mouth: a small frown in front, then back along the cheek"""
    x, z = np.abs(P[..., 0]), P[..., 2]; return lin(z, (-14, -6.9), (-11, -7.2), (-7.5, -7.3), (-4, -6.6), (0, -6.2)) - .065 * np.minimum(x, 3.4) ** 2
def chin(P): Q = half(P); d = cap(P * (.72, 1, 1), (0, -7.9, -10.1, 1.7), (0, -8.3, -6, 2.5), (0, -7.6, -.5, 3.4)); return join(d, ball(Q, (3.8, -7.2, -1.5), (3.6, 3.4, 5.4)), 1)
def clays(k):
    lump = (lambda P: .55 * (fb(warpP(P, 2.2, .9, 5), 1.9, 7, 2) - .5)) if k["curl"] else (lambda P: .25 * (fb(P, 3.4, 7, 2) - .5))
    skull = lambda P: cut(face(P, k) + lump(P) * sm(P[..., 2], -10, -4) * sm(np.linalg.norm(half(P) - EYE, axis=-1), 1.8, 4), np.maximum(P[..., 1] - mouthline(P), np.abs(P[..., 0]) - 4.3 - .25 * np.maximum(P[..., 2] + 9, 0)) + np.maximum(0, P[..., 2] + 4.5) * .8, .12)
    jaw = lambda P: both(chin(P), P[..., 1] - mouthline(P) - .05, .1)
    holes = lambda P: ball(half(discof(P)[0]), (1.62, .12, 0), (.95, .78, 1.9))
    return dict(head=[("fur", lambda P: cut(skull(P), holes(P), .1)), ("nose", nose), ("eye", lambda P: ball(half(P), EYE + (0, 0, .22), (.66, .62, .7)))], jaw=[("chin", jaw)])
# ---- paint
def strands(P, c, across, length, seed=0):
    """hair that runs away from c: fine lanes round it, long along it"""
    d = P - np.array(c, float); r = np.linalg.norm(d, axis=-1, keepdims=True); u = d[..., :2]; n = np.linalg.norm(u, axis=-1, keepdims=True); u = u / np.maximum(n, 2); return fb(np.concatenate((u[..., :2] * 9.5, r * .24), -1), across, 31 + seed, 3) - .5, fb(np.concatenate((u[..., :2] * 9.5, r * .33), -1), length, 41 + seed, 2) - .5
def coat(P, N, a, b, c, tone, sandy, dark, fine, lock):
    w = np.clip(sandy, 0, 1)[..., None]; t = tone + .66 * fine + .40 * lock; col = ramp(a, t) * (1 - w) + ramp(b, t) * w; e = np.clip(dark, 0, 1)[..., None]; return col * (1 - e) + ramp(c, t - .04) * e
def curls(P, seed=0):
    """wool: small hooks that turn on themselves"""
    c = P / 1.9; i = np.floor(c); best = np.full(P.shape[:-1], 9.0); own = best * 0; an = best * 0
    for o in np.ndindex(3, 3, 3):
        j = i + np.array(o) - 1; h = np.mod(np.sin(j @ np.array((12.99, 78.23, 37.72)) + seed) * 43758.5, 1); h2 = np.mod(h * 917.3, 1); h3 = np.mod(h * 331.7, 1); d = c - j - .25 - .5 * np.stack((h, h2, h3), -1); r = np.linalg.norm(d, axis=-1); m = r < best; best = np.where(m, r, best); own = np.where(m, h, own); an = np.where(m, np.arctan2(d[..., 1], d[..., 2] + .7 * d[..., 0]), an)
    s = np.sin(best * 9.5 - an + own * 6); return .5 * s * sm(best, .95, .3) - .5 * sm(best, .5, .9) + .35 * (own - .5)
def looks(k):
    def look(nm, P, N, e, o):
        x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; zero = 0 * e; g = fb(P, 2.4, 3, 3) - .5
        if nm == "eye":
            u = (P - EYE * np.stack((np.sign(P[..., 0]), 0 * x + 1, 0 * x + 1), -1)); r = np.hypot(u[..., 0], u[..., 1]); c = ramp(hx("050303", "0e0706", "2c150c", "5a3018"), .15 + .7 * sm(-u[..., 1], -.1, .7)); gl = sm(np.hypot(u[..., 0] + .14, u[..., 1] - .22), .30, .20); return mix(c, (250, 244, 232), gl), zero, .9 + zero
        if nm == "nose":
            q, r = discof(P); xx, yy = np.abs(q[..., 0]), q[..., 1]; h = np.hypot((xx - 1.62) / .98, (yy - .12) / .80); t = .42 + .60 * g + .12 * np.clip(yy, -2, 2) - .05; t = t + .34 * sm(r, .74, .92) * sm(yy, .2, 1.8) - .15 * sm(r, .95, 1.1); t = t + .18 * np.exp(-((h - 1.22) / .16) ** 2); c = ramp(k["nose"], t); c = mix(c, (20, 7, 8), sm(h, 1.06, .72)); pit = sm(vn(P, .5, 61), .66, .86) * (h > 1.3); c = c * (1 - .28 * pit)[..., None]
            back = sm(q[..., 2], .5, 1.1); c = mix(c, ramp(k["c"], .35 + 1.3 * strands(P, (0, -4, -16), .7, 3)[0]), back); return c, .25 * np.exp(-((h - 1.25) / .2) ** 2) - .12 * pit + .15 * g, .45 - .35 * back
        f1, f2 = strands(P, (0, -3.4, -12.5), .62, 2.6)
        if k["curl"]: cu = curls(P) * sm(z, -10.5, -6.5); f1 = f1 * .5 + .30 * cu
        if nm == "chin":
            t = .40 + .16 * sm(z, -9, -3) * sm(x, 1, 4); inner = sm(N[..., 1], .55, .85) * sm(-y, 11, 9.2) * (z < 0); c = coat(P, N, k["a"], k["b"], k["c"], t, .2 + .6 * sm(x, 1.5, 4.5) * sm(z, -9, -4), sm(z, -7, -10.5) * .8 + .45 * sm(-y, 9.5, 11.5), f1, f2); lip = sm(z, -8.8, -10.4) * sm(y, -8.5, -7.6); c = mix(c, ramp(k["nose"], .30 + .6 * g), lip * .7); return mix(c, (52, 20, 22), inner), .5 * f1, .1 + .6 * inner
        # the places of his picture, one by one
        mid = sm(x, 3.4, .8) * sm(y, -.5, 2.5); side = sm(x, 2.6, 5.6) * sm(y, .6, 3.2); eyes = np.exp(-(((x - 4.95) / 2.7) ** 2 + ((y - .1) / 1.9) ** 2)); bridge = sm(x, 4.6, 1.5) * sm(y, 1.4, -.6) * sm(y, -3.6, -1.2); cush = np.exp(-(((x - 5.0) / 2.2) ** 2 + ((y + 4.8) / 3.0) ** 2)) * sm(z, 1, -5); band = sm(z, -9.9, -11.2) * sm(y, -8.8, -6.4)
        jowl = sm(y, -2.5, -6) * sm(z, -7, -2); under = sm(N[..., 1], -.25, -.8) * sm(y, -4, -8); sandy = .12 + .75 * eyes + .85 * bridge + .95 * cush + .62 * jowl - .35 * side; dark = .46 * mid * (.5 + 1.3 * np.clip(f2 + .3, 0, 1)) + .80 * band * sm(y, -8.4, -6) + .75 * under; tone = .56 + .05 * side + .10 * bridge + .12 * cush + .03 * jowl - .10 * band + .05 * sm(y, 2, 6) - .05 * under
        c = coat(P, N, k["a"], k["b"], k["c"], tone, sandy, dark, f1, f2); c = mix(c, ramp(k["nose"], .62 + f1), .28 * mid)                                  # skin shows through the thin hair of the forehead
        u = np.stack((x - EYE[0], y - EYE[1]), -1); r = np.hypot(u[..., 0] / .88, u[..., 1] / .74); front = sm(-z, 0, 3); lid = sm(r, 1.55, 1.0) * front; c = mix(c, ramp(k["nose"], .24 + .5 * g), lid * .85); crease = np.exp(-((np.hypot(u[..., 0] / 1.9, (u[..., 1] - .2) / 1.6) - 1) / .17) ** 2) * sm(u[..., 1], .1, .9); bag = np.exp(-((np.hypot(u[..., 0] / 1.8, (u[..., 1] + .1) / 1.7) - 1) / .14) ** 2) * sm(u[..., 1], -.3, -1.0); c = c * (1 - front * (.26 * crease + .18 * bag))[..., None]
        lips = sm(np.abs(y - mouthline(P) - .55), .75, .35) * sm(z, -5.5, -9) * sm(x, 4.6, 3.2); c = mix(c, ramp(k["nose"], .40 + .7 * g + .25 * sm(y - mouthline(P), .5, 1.0)), lips * .9); slit = sm(np.abs(y - mouthline(P) - .06), .30, .10) * sm(z, -3.5, -6); c = mix(c, (22, 7, 8), slit * .9)
        if k["wild"]:                                                         # old fights: pale, dry, dark at the edge
            for (ax, ay, bx, by, s) in ((2.2, 4.4, 6.6, -1.6, -1), (-1.4, .6, 1.8, -2.6, 1), (4.6, -3.0, 7.6, -5.4, 1)): A_, B_ = V(ax, ay), V(bx, by); p = np.stack((P[..., 0] * s, y), -1) - A_; L = B_ - A_; tt = np.clip((p @ L) / (L @ L), 0, 1); dd = np.linalg.norm(p - tt[..., None] * L, axis=-1) + .25 * g; on = sm(-z, 0, 3) * (1 - lid); c = mix(c, (26, 14, 13), sm(dd, .50, .26) * .6 * on); c = mix(c, (168, 142, 124), sm(dd, .24, .08) * .75 * on)
        return c, .85 * f1 + .3 * f2 - .4 * crease - .2 * slit, .05 + .6 * lips + .25 * lid
    return look
# ---- ears: a cup of two skins. base from the crown to the cheek, one tip
EA, EB, ET = V(4.9, 6.2, -.8), V(9.4, -3.2, .2), V(14.2, 8.7, -3.8)
def earpoint(u, v, front, k):
    b = EA * (1 - u) + EB * u - V(1.0, .2, 0) * (1 - v); q = b * (1 - v) + ET * v + V(1.7, -.5, 0) * np.sin(np.pi * np.clip(v, 0, 1) ** .8) * np.clip(u, 0, 1) ** 1.5; cup = np.sin(np.pi * u) ** .8 * (1 - v) ** .7; return q + V(-.25, .1, 1) * (1.35 * cup + (0 if front else .15 + .75 * cup * .8)) + V(0, 1.1, 0) * np.sin(np.pi * v) * (1 - u)
def earpaint(k, front, res=5.0):
    from types import SimpleNamespace
    def f(q):
        u, v = q.u, q.v; h = fb(np.stack(((u - .5) * (1 - v) * 13, v * 1.5, 0 * u), -1), .55, 77 + front, 3) - .5; g = fb(q.P, 2.2, 79, 2) - .5; rim = np.maximum(sm(np.minimum(u, 1 - u) * (1 - v), .085, .02), sm(v, .84, .97)); w = (.10 + .45 * rim + .35 * sm(u, .55, 1) * (v < .7) + .15 * v)[..., None]; t = .66 + .8 * h + .3 * g + .08 * v + (.02 * rim) - .10 * (front) * sm(np.sin(np.pi * u) * (1 - v), .35, .8)
        c = ramp(k["a"], t) * (1 - w) + ramp(k["b"], t - .08) * w * (1.02, .95, .86); c = mix(c, ramp(k["nose"], .5 + h), (.25 * front * sm(np.sin(np.pi * u) * (1 - v), .4, .9))); 
        if k["curl"] and not front: c = c * (1 + .35 * curls(q.P))[..., None]
        m = np.zeros(u.shape, bool)
        if k["wild"]: m = ((np.hypot((u - .95) * 5, (v - .48) * 7.5) < 1) | (np.hypot((u - .0) * 5, (v - .72) * 8) < .8)) & (q.P[..., 0] > 0)                # two bites out of the left one
        return c * (.98 if front else .84) * min(1.12, .92 / (.62 + .44 * max(0., float(q.n @ unit(V(-.2, .8, -.5)))))), .6 * h, .1 + 0 * u, m
    def g(q): return f(q)
    return paint_(g, res, .2, .4, True)
def ears(B, k):
    from types import SimpleNamespace as NS
    U, W = np.linspace(0, 1, 4), np.array((0, .36, .70, 1.0))
    for s, n in ((1, "earL"), (-1, "earR")):
        for front in (1, 0):
            g = lambda u, v: HEAD + earpoint(u, v, front, k) * V(s, 1, 1)
            for i in range(3):
                for j in range(3):
                    K = [g(U[i], W[j]), g(U[i + 1], W[j]), g(U[i + 1], min(W[j + 1], .985)), g(U[i], min(W[j + 1], .985))]; nn = np.cross(K[2] - K[0], K[3] - K[1]); nn = nn / np.linalg.norm(nn); nn = nn if nn[2] * (-1 if front else 1) > 0 else -nn
                    def args(u, v, i=i, j=j, nn=nn): return NS(N=np.broadcast_to(unit(nn * .45 + V(0, .35, -1 if front else .6)), u.shape + (3,)).copy(), s=v, v=W[j] + (W[j + 1] - W[j]) * v, u=U[i] + (U[i + 1] - U[i]) * u, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False)
                    B.face(n, K, sum(K) / 4 - nn, earpaint(k, front), args, 5.0, grow=.24, two=bool(k["wild"]))
# ---- loose locks: cards with cut ends
def tuft(B, bone, root, d, side, L, W, k, tone=.55, sandy=.3, n=4, seed=0, res=5, bend=(0, 0, 0)):
    """a lock of hair from root along d, W wide along `side`, seen from both sides"""
    root, d, side = V(*root), unit(V(*d)), unit(V(*side)); up = np.cross(side, d); up = up if up @ (root - (HEAD if bone != "body" else V(0, 16, root[2]))) > 0 else -up
    def f(q):
        x = q.th; v = q.v; lane = np.floor((x * .5 + .5) * n + .6 * (fb(np.stack((x * 2, v * 2, 0 * v + seed), -1), 1.2, 5) - .5)); own = np.mod(np.sin(lane * 12.99 + seed * 7.7) * 43758.5, 1); c0 = (lane + .5) / n * 2 - 1; lim = .6 + .4 * own; wid = np.sqrt(np.clip(1 - np.clip((v - .36) / (lim - .36), 0, 1), 0, 1)) * 1.3 / n; h = fb(np.stack((x * W * 1.4, v * .7, 0 * v + seed), -1), .5, 83, 2) - .5
        t = tone + .06 - .12 * (1 - v) ** 2 + .25 * (own - .5) + .8 * h + .22 * v; w = np.clip(sandy + .3 * v, 0, 1)[..., None]; c = ramp(k["a"], t) * (1 - w) + ramp(k["b"], t) * w; return c * .86, .5 * h, 0 * v, (np.abs(x - c0) > wid) & (v > .42) | (v > lim)
    a, b = root, root + d * L + V(*bend); B.sheet(bone, (a - side * W / 2, a + side * W / 2, b + side * W / 2, b - side * W / 2), paint_(f, res, .2, .3, True), res, up)
def hairs(B, k):
    rng = np.random.default_rng(4); H = lambda *p: HEAD + V(*p); w = k["wild"]; c = k["curl"]; f = lambda P: np.minimum(face(P, k), chin(P)); G = lambda *p: HEAD + onto(f, p, -.15)
    for i, (x, y, z, L) in enumerate(((0, 6.2, -4.5, 3.0), (1.9, 6.4, -4.0, 2.8), (-1.9, 6.3, -4.0, 2.9), (.6, 7.5, -2.0, 3.2), (-1.0, 7.8, 0, 3.2), (3.4, 6.6, -2.2, 2.6), (-3.4, 6.6, -2.2, 2.6), (.4, 7.8, 2.4, 3.4))): tuft(B, "head", G(x, y, z), (x * .05, .42 + .5 * w, 1), (1, .12 * (-1) ** i, 0), L * (1 + .9 * w) * (1 - .3 * c), 3.6, k, .47, .1, 3, i)                        # the fringe that stands on the forehead
    for s in (1, -1):
        for i, (x, y, z, L, d) in enumerate(((8.6, -4.6, -2.6, 3.0, (.25, -.6, .8)), (9.6, -5.4, .6, 3.4, (.2, -.6, .8)), (7.2, -7.6, -3.4, 3.2, (.15, -.7, .7)), (8.2, -8.0, .0, 3.6, (.15, -.7, .8)), (5.0, -9.6, -4.0, 3.0, (.12, -.95, .35)), (5.6, -10, -.6, 3.4, (.12, -.9, .5)))): tuft(B, "head" if i < 4 else "jaw", G(s * x, y, z), (s * d[0], d[1], d[2]), (s * .35, .1, 1), L * (1 - .35 * c), 3.9, k, .50, .5, 3, 20 + i + 9 * (s > 0))       # beard of the jowl
# ---- the rest of it
def trunk(k):
    w = k["wild"]; lump = (lambda P: .9 * (fb(warpP(P, 2.4, 1, 5), 2.1, 7, 2) - .5)) if k["curl"] else (lambda P: .3 * (fb(P, 4, 7, 2) - .5))
    def f(P):
        Q = half(P); d = ball(P, (0, 17, 2), (10.4 - 1.2 * w, 10.2, 16)); d = join(d, ball(P, (0, 13.2 + 2.2 * w, 3), (10.4 - 1.4 * w, 9.2 - .6 * w, 12.5)), 2); d = join(d, ball(P, (0, 19.2 + 2.6 * w, -8), (9.6 + .5 * w, 10.0 + 2.2 * w, 9.5)), 2.5); d = join(d, ball(Q, (3.4, 18.0 - .5 * w, 12), (6.6 - .8 * w, 9.4 - 1.0 * w, 8.2)), 2); d = join(d, ball(P, (0, 17.4, 13.5), (6.6, 8.0, 8.0)), 2); d = join(d, cap(P, (0, 20, -10, 9.0), (0, 20.0, -19, 8.3)), 2.5); d = join(d, ball(Q, (5.9, 12.5, -9), (4.4, 6.4, 5.0)), 1.6); d = join(d, ball(Q, (5.9, 12.8, 11.4), (4.8, 6.8, 6.2)), 1.6); d = d + .5 * np.exp(-(np.linalg.norm((P - V(0, 11, 19)) * (1.4, .5, 1), axis=-1) / 2.2) ** 2)
        return d + lump(P)
    return f
def bodylook(k):
    def look(nm, P, N, e, o):
        x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; lay = np.stack((P[..., 0] * 1.0, (y + .42 * z) * 1.0, (z - .42 * y) * .15), -1); f1 = fb(lay, .80, 131, 3) - .5; f2 = fb(lay * (1, 1, 1.6), 3.2, 133, 2) - .5; big = fb(P, 7, 135, 2) - .5
        if k["curl"]: f1 = .5 * f1 + .42 * curls(P)
        belly = sm(N[..., 1], -.1, -.8); top = sm(N[..., 1], .35, .95); patch = np.exp(-(((z - 8.5) / 2.6) ** 2 + ((y - 11.5 - .5 * (z - 8)) / 3.4) ** 2)) * sm(x, 4, 7) * (P[..., 0] > 0) * (1 - k["wild"])
        t = .56 + .30 * big + .08 * top - .12 * belly; c = coat(P, N, k["a"], k["b"], k["c"], t + .14 * patch * 1, .14 + .30 * belly + .5 * big + .95 * patch + .25 * sm(z, -8, -17), .5 * belly * k["wild"] + .25 * sm(x, 2.2, .3) * top + k["wild"] * .5 * sm(z, 0, -10), f1, f2)
        if k["wild"]: m = sm(y + 2.5 * big, 13, 8); c = mix(c, ramp(hx("2c2019", "55402e", "84694a", "a98d68"), .45 + 1.2 * f1 + .6 * big), m * .6)                                                # dried mud
        seat = np.exp(-(np.linalg.norm((P - V(0, 15.5, 21)) * (1, .45, .6), axis=-1) / 2.1) ** 2); c = mix(c, ramp(k["nose"], .45 + .8 * f2), seat * .75); return c, .8 * f1 + .25 * f2, .04 + 0 * x
    return look
LEG = dict(FL=(5.3, -9.5), FR=(-5.3, -9.5), HL=(5.4, 12.0), HR=(-5.4, 12.0)); KNEE, ANKLE = 7.2, 2.6
def skeleton(k):
    S = Skeleton(); S.add("body", None, (0, 17, 0), (0, 17, -10), (0, 1, 0)); S.add("head", "body", (0, 20.5, -13), (0, 20.5, -24), (0, 1, 0)); S.add("jaw", "head", HEAD + V(0, -5.2, 1.5), HEAD + V(0, -9, -10), (0, 1, 0))
    for s, n in ((1, "L"), (-1, "R")): S.add("ear" + n, "head", HEAD + V(s * 6.6, 1.8, 0), HEAD + V(s * 15, 7, -4), (0, 0, -1)); S.add("lid" + n, "head", HEAD + V(s * 4.95, 1.2, -4), HEAD + V(s * 4.95, -1, -4))
    if k["wattle"]: [S.add("wattle" + n, "head", HEAD + V(s * 4.6, -10.0, -1), HEAD + V(s * 4.9, -14.8, -1)) for s, n in ((1, "L"), (-1, "R"))]
    T = [(0, 21.0, 19.6), (.5, 22.0, 22.6), (1.5, 20.0, 24.4), (.1, 18.2, 23.6)]
    for i in range(3): S.add(f"tail{i}", f"tail{i - 1}" if i else "body", T[i], T[i + 1], (0, 1, 0))
    for n, (x, z) in LEG.items(): h = n[0] == "H"; S.add(n, "body", (x, 13.5, z), (x, KNEE, z + (-1.0 if h else .6))); S.add(n + "2", n, (x, KNEE, z + (-1.0 if h else .6)), (x, ANKLE, z + (1.0 if h else 0))); S.add(n + "3", n + "2", (x, ANKLE, z + (1.0 if h else 0)), (x, 0, z - 1.6 + (1.0 if h else 0)))
    return S
def legpaint(k, root):
    def f(q):
        P = q.P; lay = np.stack((P[..., 0], P[..., 2], P[..., 1] * .16), -1); h = fb(lay, .75, 141, 3) - .5; g = fb(P, 3, 143, 2) - .5; y = P[..., 1]; low = sm(y, 7.5, 2.5)
        if k["curl"]: h = .5 * h + .26 * curls(P) * sm(y, 3, 6)
        c = coat(P, P, k["a"], k["b"], k["c"], .55 - .10 * low + .25 * g, .12 + .25 * low * (1 - k["wild"]), .35 * low + k["wild"] * .35, h, 0 * h); c = mix(c, ramp(hx("2c2019", "55402e", "84694a", "a98d68"), .45 + 1.2 * h), k["wild"] * .5 * low); return c, .8 * h, .04 + 0 * h
    return paint_(f, 4.0, .3)
def hoofpaint():
    def f(q): g = fb(q.P * (1, 3, 1), 1.0, 151, 3) - .5; return ramp(HOOF, .40 + .9 * g + .25 * sm(q.P[..., 1], 1.6, .2)), .3 * g, .35 + 0 * g
    return paint_(f, 5.0, .2)
def tuskpaint():
    def f(q): g = fb(q.l * (1, .2, 1), .8, 161, 3) - .5; return ramp(TOOTH, .42 + .45 * q.v + .5 * g), .2 * g, .9 + 0 * g
    return paint_(f, 6.0, .2)
def lidpaint(k):
    def f(q): x, v = q.th, q.v; h = fb(np.stack((x * 1.6, v * .6, 0 * v), -1), .4, 171, 2) - .5; c = ramp(k["b"], .46 + .6 * h); c = mix(c, ramp(k["nose"], .36 + .5 * h), sm(v, .45, .85) * .45); c = mix(c, (24, 10, 8), sm(np.abs(v - .80 + .26 * x * x), .12, .05)); return c, .3 * h, 0 * v, (x ** 2 + ((v - .5) * 2) ** 2) > 1.12
    return paint_(f, 7.0, .2)
def nosefaces(B, C, lk):
    """the plate of the nose is what names him: an even ring of faces, not what the thinning leaves"""
    R = rx(TILT); n = 12; a = (np.arange(n) + .5) / n * 2 * np.pi; o = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8 * 3.75, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .8 * 2.6, 0 * a], 1); rings = [o * .84 + V(0, 0, -.72), o + V(0, 0, -.25), o * 1.0 + V(0, 0, .55), o * .80 + V(0, 0, 1.9)]; W = np.array([DISC + R @ p for r_ in rings for p in r_]); f = lambda i, j: i * n + j % n
    F = [[f(i, j), f(i, j + 1), f(i + 1, j + 1), f(i + 1, j)] for i in range(3) for j in range(n)] + [[f(0, 11), f(0, 0), f(0, 5), f(0, 6)], [f(0, 0), f(0, 1), f(0, 4), f(0, 5)], [f(0, 1), f(0, 2), f(0, 3), f(0, 4)], [f(0, 10), f(0, 11), f(0, 6), f(0, 7)], [f(0, 9), f(0, 10), f(0, 7), f(0, 8)]]
    NV = {i: unit((W[i] - DISC - R @ V(0, 0, 1.2)) * 1.0) for i in range(len(W))}; fw = R @ V(0, 0, -1); [NV.__setitem__(i, unit(NV[i] * .35 + fw)) for i in range(n)]
    F = [t if np.cross(W[t[2]] - W[t[0]], W[t[3]] - W[t[1]]) @ sum(NV[i] for i in t) > 0 else t[::-1] for t in F]
    Clay(C["head"]).dress(B, "head", W, F, lambda *p: HEAD + V(*p), np.eye(3), 1., lk, 7.5, far=3, NV=NV)
def build(kind, parts="all", faces=(340, 84, 330)):
    k = KIND[kind]; S = skeleton(k); B = Body((-20, -4, -42), (20, 40, 30), .7); face_ = B.face; B.face = lambda *a, grow=.1, **q: face_(*a, grow=.22 if grow == .09 else grow, **q); C = clays(k); place = lambda *p: HEAD + V(*p); I = np.eye(3); lk = looks(k)
    c = Clay([p for p in C["head"] if p[0] != "nose"]); v, t = c.mesh((-11.5, -12.5, -16.5), (11.5, 10, 10.5), .55, faces[0] * 2, twin=True); c.dress(B, "head", v, t, place, I, 1., lk, 5.5, far=4)
    nosefaces(B, C, lk)
    c = Clay(C["jaw"]); v, t = c.mesh((-8, -14, -14), (8, -4, 6), .55, faces[1] * 2, twin=True); c.dress(B, "jaw", v, t, place, I, 1., lk, 5.0, far=4)
    ears(B, k); hairs(B, k); B.occ.append(("head", I, HEAD, np.array((-7.5, -7.5, -5)), np.array((7.5, 6, 7)))); B.occ.append(("head", I, HEAD, np.array((-3, -7, -12)), np.array((3, -2, -4))))
    for s, n in ((1, "L"), (-1, "R")):                                                                 # lids wait a unit and a half inside the head
        o = HEAD + EYE * V(s, 1, 1) + V(s * .0, 0, -.95 + 2.3); d = unit(V(s * .30, 0, -1)); sd = np.cross(V(0, 1, 0), d); q = lambda a, b: o + sd * a + V(0, b, 0); B.sheet("lid" + n, (q(-1.35, 1.15), q(1.35, 1.15), q(1.35, -1.05), q(-1.35, -1.05)), lidpaint(k), 7, d)
    if k["tusk"]:
        for s in (1, -1):
            p = HEAD + V(s * 3.0, -8.6, -9.4); B.loft("jaw", [p, p + V(s * 1.5, 1.3, -.9), p + V(s * 2.3, 3.4, -.7), p + V(s * 2.0, 5.4, .5)], [1.35, 1.25, .9, .15], tuskpaint(), sides=5, smooth=5, solid=False)
            p = HEAD + V(s * 2.9, -7.6, -8.2); B.loft("head", [p, p + V(s * 1.3, .2, -.3), p + V(s * 1.9, 1.5, -.1)], [1.3, 1.0, .25], tuskpaint(), sides=5, solid=False)
    if k["wattle"]:
        for s, n in ((1, "L"), (-1, "R")): p = HEAD + V(s * 4.6, -9.4, -1); B.loft("wattle" + n, [p, p + V(s * .1, -2.6, -.2), p + V(s * .25, -5.2, 0)], [1.0, 1.25, 1.7], legpaint(k, 0), sides=5, dome=(0, 1), solid=False)
    if parts == "all":
        c = Clay([("fur", trunk(k))]); v, t = c.mesh((-13, 2, -28), (13, 34, 24), .8, faces[2] * 2, twin=True); c.dress(B, "body", v, t, lambda *p: V(*p), I, 1., bodylook(k), 3.4, far=4)
        B.occ.append(("body", I, V(0, 17, 2), np.array((-7.5, -7.5, -18)), np.array((7.5, 8, 15))))
        for n, (x, z) in LEG.items():
            h = n[0] == "H"; a, b_, d = (S[m]["head"] for m in (n, n + "2", n + "3")); P = legpaint(k, 0); w = 1.0
            B.loft(n, [a + V(0, 1.5, 0), (a + b_) / 2, b_], [7.6 if h else 6.8, 6.4 if h else 5.6, 4.5], P, [9.6 if h else 7.6, 7.6 if h else 6.0, 4.9], sides=7, dome=(0, 1)); B.loft(n + "2", [b_, (b_ + d) / 2, d], [4.4, 3.6, 3.4], P, [4.8, 3.9, 3.5], sides=7, dome=(0, 1))
            for s in (1, -1): q = d + V(s * .95, 0, -.5); B.loft(n + "3", [q + V(0, .5, .2), q + V(s * .05, -1.3, -.3), q + V(s * .12, -2.6, -.8)], [1.9, 1.9, 2.1], hoofpaint(), [2.9, 3.0, 3.6], sides=6, cap=1, solid=False)
            for s in (1, -1): q = d + V(s * 1.0, .2, 1.7); B.loft(n + "3", [q, q + V(s * .2, -1.1, .5)], [.9, .5], hoofpaint(), sides=4, solid=False)
        for i in range(3): a, b_ = S[f"tail{i}"]["head"], S[f"tail{i}"]["tail"]; B.loft(f"tail{i}", [a, b_], [2.0 - .4 * i, 1.6 - .4 * i], legpaint(k, 0), sides=6, dome=(1, 1))
        e = S["tail2"]["tail"]; [tuft(B, "tail2", e + V(0, .8, 0), (d * .2, -1, .25), (1 - i, 0, i), 3.4, 1.8, k, .5, .4, 4, 70 + i) for i, d in ((0, 0), (1, 0))]
        f = trunk(k)                                                                                 # the line of the back: short on A, curls on B, bristles on C
        for i, z in enumerate(np.linspace(-14, 12, 8)):
            r = onto(f, (0, 34, z), -.5); q = sm(z, 13, -6) * k["wild"]; tuft(B, "body", r, (0, .16, 1), (1, .3 * (-1) ** i, 0), 4.0 * (1 - .3 * k["curl"]), 5.4, k, .46, .08, 4, 80 + i)
            if q > .1: tuft(B, "body", r - V(0, 1.2, 0), (0, 1, .55), (.10 * (-1) ** i, -.12, 1), 2.6 + 4.2 * q, 4.6, k, .42, .2, 5, 180 + i)
        for s in (1, -1):
            for i, z in enumerate(np.linspace(-9, 9, 5)): r = onto(f, (s * 6.5, 6, z), -.3); tuft(B, "body", r, (s * .25, -.75, .55), (s * .1, .1, 1), 2.6, 5.2, k, .44, .25, 4, 95 + i + 7 * (s > 0))       # thin fringe of the belly
    B.paint(); return k, S, B
if __name__ == "__main__":
    from PIL import Image
    what, kinds = sys.argv[1], sys.argv[2:] or list("ABC")
    if what == "head":
        for x in kinds:
            k, S, B = build(x, "head"); print(x, "faces", len(B.quads), "texels", B.texels()); P = Pose(S); P.root("body", np.eye(3), S["body"]["head"]); Q = Pose(S); Q.root("body", np.eye(3), S["body"]["head"]); Q.turn("head", rz(9)); at = tuple(HEAD + V(0, -1, -4))
            Image.fromarray(np.concatenate([scene(B.quads, p.bones(), y, pi, 20, 660, 620, at, None, 2, (112, 118, 92)) for y, pi, p in ((180 - 13, -7, Q), (180, 0, P), (125, 6, P), (90, 3, P))], 1)).save(f"/tmp/pig_head_{x}.png")
    if what == "body":
        for x in kinds:
            k, S, B = build(x); print(x, "faces", len(B.quads), "texels", B.texels()); P = Pose(S); P.root("body", np.eye(3), S["body"]["head"])
            Image.fromarray(np.concatenate([scene(B.quads, P.bones(), y, pi, 10.5, 660, 560, (0, 17, c), None, 2, (112, 118, 92)) for y, pi, c in ((145, 10, -2), (90, 4, -4), (180, 3, 0), (30, 14, 0))], 1)).save(f"/tmp/pig_body_{x}.png")
    if what == "write":
        import pigmoves; pigmoves.write(kinds)
