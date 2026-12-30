"""The pale hydra whole: three bodies for the Grin, drawn at the weight of the game. python3 body.py [A B C] -> pictures/body_<x>.jpg
16 units a block; front is -z; the floor is y 0. A body is a line from the nape to the tail (`line`) with a width, a height above and a depth below at each point, four splayed legs, a chest that is a second mouth, and stakes along the cut."""
import sys, math, pickle, os
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import uniform_filter, gaussian_filter, map_coordinates
from PIL import Image, ImageDraw
import head as H, grin as G, light as LT, anatomy as A
from head import fb, vn, vein, sm, mix, ramp, FT, HERE
old = H.warp
H.warp = lambda P, k: np.array(P, float) if k == "N" else old(P, k)
G.warp = LT.warp = H.warp
def heads():
    """the light head, shut and split, without its own bit of neck; kept in a file, for it takes a minute to bake"""
    f = f"/tmp/hydra_heads_{int(max(os.path.getmtime(HERE / n) for n in ('head.py', 'grin.py', 'light.py', 'anatomy.py')))}.pkl"
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    out = {}; shut = G.Grin("shut").bake()
    for m in ("shut", "split"): h = shut if m == "shut" else G.Grin(m).bake(); l = LT.Light(m, h, shut); b = LT.visible(l, ((None, 0, 0), (None, 20, 0)) if m == "shut" else ((None, 0, 14), (None, 22, 30))); out[m] = [(q.K, q.tex, q.part, q.side) for q, x in zip(l.q, b) if x >= 14 and q.part != "neck" and q.K[:, 2].mean() < 9]
    pickle.dump(out, open(f, "wb")); return out
#            z, y, half width, up, down, squareness of the back (small is flat)
B = dict(
 A=dict(name="A  THE CROCODILE", sub="low and heavy, a river beast that forgot to die: S neck, broad flat back, long dragging tail", line=[(-118, 118, 8.4, 15, 14.6, .9), (-104, 122, 8.6, 14, 13.6, .9), (-86, 120, 8.8, 12.4, 12.4, .9), (-72, 109, 9.2, 11.6, 12, .9), (-68, 94, 10, 11.6, 12.6, .9), (-73, 80, 11.5, 12.4, 14, .88), (-77, 66, 14.5, 14, 16, .84), (-70, 53, 19.5, 15, 18, .76), (-54, 45, 26, 14.5, 22, .64), (-34, 43, 34, 13, 26, .5), (-8, 42, 38, 12.5, 29, .45), (20, 42, 38, 12.5, 29, .45), (46, 41, 33, 13, 25, .5), (68, 39, 26, 13, 20, .6), (88, 34, 17, 12, 15, .75), (112, 26, 11, 9.5, 11, .85), (142, 17, 7, 7, 8, .9), (172, 10, 4.6, 5, 5.6, .9), (200, 6, 2.4, 3, 3.6, .9), (212, 5, .5, .8, .8, .9)],
    legs=[((30, 42, -36), (61, 47, -27), (72, 14, -44), (76, 4, -57), (13, 9, 6.2)), ((23, 40, 62), (60, 50, 50), (68, 15, 70), (74, 4, 58), (13.5, 10, 6.2))], rib=.75, sag=.35, rot=.455, folds=1.0, toe=13),
 B=dict(name="B  THE BLOATED", sub="a drowned carcass full of water: belly on the ground, skin in folds, short useless legs", line=[(-112, 100, 8.4, 15, 14.6, .9), (-99, 104, 9, 14.6, 14.6, .9), (-83, 102, 10.4, 14, 15, .9), (-70, 92, 12.2, 14, 16.4, .88), (-67, 78, 14.6, 14.4, 18, .86), (-71, 64, 18.5, 15.5, 20.5, .82), (-66, 53, 25, 15.5, 25, .74), (-53, 47, 33, 14.5, 30, .62), (-36, 45, 42, 13.5, 35, .52), (-8, 44, 50, 12.5, 41, .45), (22, 44, 52, 12.5, 42, .45), (50, 43, 45, 13, 39, .5), (76, 39, 33, 13.5, 32, .6), (100, 32, 21, 13, 24, .75), (124, 23, 13, 11, 16.5, .85), (148, 14, 7.5, 7.5, 10, .9), (168, 8, 3.6, 4.4, 5.6, .9), (176, 6, .6, 1, 1, .9)],
    legs=[((39, 36, -34), (70, 33, -26), (82, 12, -38), (86, 4, -48), (14, 10.5, 7.6)), ((36, 34, 64), (68, 34, 58), (80, 12, 74), (85, 4, 64), (15, 11.5, 7.8))], rib=.18, sag=1.0, rot=.485, folds=1.9, toe=10),
 C=dict(name="C  THE STARVED", sub="skin over bone on legs like a harvestman: elbows higher than the back, belly gone, a whip of a tail", line=[(-126, 146, 8.2, 15, 14.4, .9), (-112, 151, 7.8, 13, 12.6, .9), (-94, 149, 7.2, 10.6, 10.8, .9), (-78, 137, 7.0, 9.4, 10, .9), (-72, 120, 7.2, 9.2, 10, .9), (-78, 104, 8, 9.6, 10.6, .9), (-85, 90, 9.6, 10.6, 12.4, .86), (-78, 77, 13.5, 11.6, 15.6, .76), (-60, 70, 19.5, 11.6, 20.5, .60), (-38, 68, 25, 11, 26, .48), (-12, 67, 27.5, 10.5, 27, .44), (12, 67, 26, 10.5, 20, .44), (34, 67, 21, 10.5, 12.5, .5), (56, 66, 23, 12, 13, .52), (74, 62, 16, 11, 12, .7), (94, 54, 9, 8.4, 9, .85), (122, 41, 5.4, 6, 6.4, .9), (154, 28, 3.6, 4.2, 4.4, .9), (186, 20, 2.2, 2.6, 2.8, .9), (214, 17, .5, .7, .7, .9)],
    legs=[((22, 68, -36), (68, 97, -28), (90, 36, -46), (95, 4, -60), (9, 6.4, 4.4)), ((19, 65, 58), (66, 93, 72), (90, 34, 86), (95, 4, 74), (9.5, 6.6, 4.4))], rib=1.15, sag=.1, rot=.45, folds=.7, toe=17))
class Whole(H.Head):
    def __init__(s, k, mode, head):
        s.k, s.b, s.v, s.q, s.mode, s.split = "N", B[k], dict(H.V["G"], rub=.7, veins=.75), [], mode, mode == "open"; s.count = {}
        L = np.array(s.b["line"], float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; s.len = t[-1]; f = H.Pc(t, L); s.at = lambda a: f(np.clip(a, 0, s.len)); s.az = lambda z: float(np.interp(z, L[8:, 0], t[8:])); s.S = np.linspace(0, s.len, 400); s.SP = s.at(s.S); s.T = np.gradient(s.SP[:, :2], axis=0); s.T /= np.linalg.norm(s.T, axis=1, keepdims=True); s.tree = cKDTree(s.SP[:, :2]); s.c0, s.c1 = s.az(-50), s.az(52)
        s.volume(); n0 = 0
        def done(name): nonlocal n0; s.count[name] = len(s.q) - n0; n0 = len(s.q)
        s.trunk(); done("neck, body, tail"); [s.leg(l, sd, i) for i, l in enumerate(s.b["legs"]) for sd in (1, -1)]; done("legs"); s.stakes(); done("stakes, staples")
        if s.split: s.inside(); done("the inside")
        s.bake(); s.head = s.wear(head); s.count["head"] = len(s.head); s.q += s.head
    def frame(s, a): p = s.at(a); i = np.argmin(np.abs(s.S - a)); t = s.T[i]; return np.array((0, p[1], p[0])), np.array((0, t[0], -t[1])), np.array((0, t[1], t[0])), p[2:]      # place, up, along, sizes
    def ring(s, a, th, k=1.0):
        c, u, t, (w, hu, hd, p) = s.frame(a); S_, C_ = np.sin(th), np.cos(th); pb = .5 + .4 * (p - .45) / .45; q = np.where(C_ > 0, p, np.clip(pb, .55, .9)); X = w * np.sign(S_) * np.abs(S_) ** q * (1 + s.b["sag"] * .10 * np.clip(-C_, 0, 1)); Y = np.where(C_ > 0, hu, hd) * np.sign(C_) * np.abs(C_) ** q; return c + k * (X[:, None] * np.array((1., 0, 0)) + Y[:, None] * u)
    def volume(s):
        lo, st = np.array((-110, -4, -130.)), 4.0; g = np.zeros((55, 44, 88), np.float32); pts = []
        th = np.linspace(0, 2 * np.pi, 40)
        for a in np.linspace(0, s.len, 200): R = s.ring(a, th); c = R.mean(0); pts += [c + (R - c) * k for k in (.1, .35, .6, .85)]
        for l in s.b["legs"]:
            P = np.array(l[:4], float)
            for i in range(3):
                for t in np.linspace(0, 1, 16): c = P[i] * (1 - t) + P[i+1] * t; r = l[4][min(i, 2)] * .7; o = np.random.default_rng(1).normal(size=(30, 3)); pts += [(c + o / np.linalg.norm(o, axis=1, keepdims=True) * r) * (sd, 1, 1) for sd in (1, -1)]
        I = ((np.concatenate(pts) - lo) / st).astype(int); I = I[((I >= 0) & (I < g.shape)).all(1)]; g[tuple(I.T)] = 1; bl = lambda k: uniform_filter(uniform_filter(g, k), k); s.lo, s.st, s.raw, s.g = lo, st, g, [(bl(3), 7), (bl(5), 14), (bl(7), 24)]
    def ao(s, P, N): return np.clip(sum(w * map_coordinates(g, ((P + N * o - s.lo) / s.st - .5).reshape(-1, 3).T, order=1, mode="constant").reshape(P.shape[:-1]) for (g, o), w in zip(s.g, (.55, .6, .6))) * 1.25 - .06, 0, .92)
    def where(s, P): d, i = s.tree.query(np.stack((P[..., 2], P[..., 1]), -1)); q = s.SP[i]; dz, dy = P[..., 2] - q[..., 0], P[..., 1] - q[..., 1]; T = s.T[i]; return s.S[i], -dz * T[..., 1] + dy * T[..., 0], q          # how far along, how high over the middle line, sizes there
    RIB = 11.5
    def ribs(s, a, h, q): x = np.mod((a - s.c0 + .55 * (q[..., 3] - h)) / s.RIB, 1); return 1 - np.abs(x - .5) * 2, sm(a, s.c0 - 4, s.c0 + 12) * sm(a, s.c1 + 4, s.c1 - 14)
    def skin_(s, P, N, u, v_, limb=False):
        b, x, y = s.b, P[..., 0], P[..., 1]; ax = np.abs(x); a, h, q = s.where(P); nx = np.abs(N[..., 0]); Q = P * .50; big = fb(P, 34, 801, 3); under = sm(-N[..., 1], -.1, .8); soil = np.clip(sm(y + 26 * (fb(P, 17, 803, 4) - .5), 34, 4) * .85 + .28 * under * (y < 60) + (.25 * sm(y, 40, 8) if limb else 0), 0, 1); near = np.zeros(ax.shape) if limb else np.exp(-(ax / 3.6) ** 1.3)
        sore = np.clip(.75 * near + .5 * sm(fb(P, 15, 805, 3), .58, .72), 0, 1); c, hh, w = H.skin(Q, s.v, sore, soil); hh = hh * 1.2
        shade = 0 * ax
        if not limb:
            r, env = s.ribs(a, h, q); side = sm(nx, .25, .8) * sm(h, q[..., 3] * .75, 0); k = b["rib"] * env * side; rr = sm(r, .30, .75); shade = shade + k * (rr - .55); hh = hh + 3.0 * k * rr                       # the cage under the skin
            sp = np.mod(a / 10.8, 1); kn = np.exp(-((sp - .5) / .2) ** 2) * np.exp(-((ax - 5.5) / 3.2) ** 2) * sm(N[..., 1] * 0 + h, 0, 4); tl = 1 - env * .6; hh = hh + 2.4 * kn * tl * (.5 + b["rib"] * .7); shade = shade + .34 * kn * tl * (.4 + b["rib"] * .6) - .12 * np.exp(-((ax - 11) / 4) ** 2) * tl * (h > 0) * b["rib"]
            neck = sm(a, s.c0 + 6, s.c0 - 26); pit = np.mod(a / (9.5 / b["folds"] ** .5) + .9 * fb(P, 20, 807, 2) + .012 * h * np.sin(a * .3), 1); f = np.exp(-(np.minimum(pit, 1 - pit) / .10) ** 2) * np.clip(neck * .75 + b["sag"] * env * sm(-h, 4, 22) * .9, 0, 1) * b["folds"] ** .5; hh = hh - 2.2 * f + 1.1 * np.sin(np.pi * pit) * neck * .5; shade = shade - .30 * f
            cord = np.abs(np.sin(h * .24 + 1.4 * fb(P * (1, .5, 1), 30, 809, 2) * 2)) ; shade = shade + neck * .16 * (cord - .6) * sm(nx, .3, .9); hh = hh + neck * 1.6 * cord * sm(nx, .3, .9)               # long muscles of the neck
        else: mu = np.sin((x * .5 + P[..., 2] * .35 + y * .12) * .55 + 3 * fb(P, 22, 811, 2)); shade = shade + .13 * mu; hh = hh + 1.4 * mu
        c = c * (1 + shade)[..., None]; c = mix(c, c * (.90, .80, .76), np.clip(-shade * 2.2, 0, .8)); c = c * (.90 + .20 * big)[..., None]
        bru = sm(fb(P, 24, 813, 3), .56, .70); c = mix(c, c * (.78, .76, .86), bru * .7); c = c * (1.0, .965, .885); grime = sm(fb(P * (1, .30, 1), 13, 875, 4) + .10 * under, .50, .66); c = c * (1 - grime * .42)[..., None]; crease = np.abs(fb(P, 9, 877, 3) - .5); c = c * (1 - .13 * sm(crease, .030, .002))[..., None]; hh = hh * .72 - .35 * sm(crease, .035, .002); green = sm(fb(P, 28, 815, 4) + .10 * under, .57, .68); c = mix(c, (134, 132, 96), green * .42)
        # where the hide has given way: meat, sinew, bone behind it
        m = fb(P * (1, .8, 1), 21, 817, 4) + .05 * (0 if limb else 1) * env_(s, a) - (.05 if limb else 0) - .5 * near; lim = 1.085 - b["rot"] + .02; rag = .030 * (fb(P, 3.2, 871, 3) - .5); m = m + rag; k = sm(m, lim, lim + .012); dying = sm(m, lim - .085, lim - .005); c = mix(c, c * (.62, .56, .50), dying * .80); c = mix(c, (112, 98, 66), sm(m, lim - .05, lim - .015) * .45); old_ = sm(m, lim + .03, lim + .10); lip = np.exp(-((m - lim) / .010) ** 2)
        R, hr, wr = H.raw(P * .45, .06); R = mix(R, R * (.62, .50, .46), old_ * .8); R = mix(R, (120, 96, 70), sm(fb(P, 6, 873, 3), .54, .66) * .45)
        if not limb: r, env = s.ribs(a, h, q); bo = env * sm(r, .42, .60) * sm(nx, .2, .5); BO, hb, wb = H.bone(P * .5, s.v); R = R * (1 - bo[..., None]) + BO * bo[..., None]; hr = hr + 2.6 * bo; R = R * (1 - .55 * env * sm(r, .28, .05))[..., None]
        c = c * (1 - k[..., None]) + R * k[..., None]; hh = hh * (1 - k) + (hr - 1.6) * k + .9 * lip; w = w * (1 - k) + 1.2 * k; c = mix(c, (94, 34, 28), lip * .65); c = mix(c, (198, 186, 138), np.exp(-((m - lim + .022) / .010) ** 2) * sm(fb(P, 7, 819), .5, .7) * .7)
        if not limb: c, hh, w = H.crust(c, hh, w, Q, near * 1.05, 61, 1.1); cut = sm(ax, 1.15, .55); c = mix(c, (20, 4, 6), cut); hh = hh - 2 * cut
        return c, hh, np.clip(w, .5, 1.4)
    def tube(s, As, n, paint, res): 
        th = np.arange(n + 1) / n * 2 * np.pi; R = np.array([s.ring(a, th) for a in As]); s.net(R, paint, res, lambda j: 1 if th[j] < np.pi - .01 else -1)
        return R
    def net(s, R, paint, res, side, part="body", ao=None, sss=1.0):
        N = np.cross(np.gradient(R, axis=1), np.gradient(R, axis=0)); N[:, 0] = N[:, -1] = N[:, 0] + N[:, -1]; N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; C = R.mean(1, keepdims=True); N *= np.sign((N * (R - C)).sum(-1, keepdims=True).mean((0, 1)) or 1)
        for i in range(R.shape[0] - 1):
            for j in range(R.shape[1] - 1): s.quad((R[i, j], R[i, j+1], R[i+1, j+1], R[i+1, j]), (N[i, j], N[i, j+1], N[i+1, j+1], N[i+1, j]), paint, part, side(j), res, ao, sss)
    def trunk(s):
        body = lambda P, N, u, v_: s.skin_(P, N, u, v_); c0, c1 = s.c0, s.c1
        s.tube(np.linspace(0, c0 - 6, 13), 10, body, 2.6); s.tube(np.r_[np.linspace(c0 - 6, c1 + 14, 9)], 14, body, 2.4); s.tube(np.linspace(c1 + 14, s.len, 10), 8, body, 2.2)
    def leg(s, l, sd, idx):
        P = np.array(l[:4], float); r = l[4]; M = np.array((sd, 1, 1.)); limb = lambda P_, N, u, v_: s.skin_(P_, N, u, v_, True)
        P = P.copy(); j = np.random.default_rng(5 + idx * 2 + (sd > 0)); P[1:3] += j.uniform(-1, 1, (2, 3)) * (3, 3, 4); P[3] += j.uniform(-1, 1, 3) * (4, 0, 6)
        mid = [P[0] * .9 + P[1] * .1 - (8, 0, 0), P[0] * .62 + P[1] * .38, P[0] * .25 + P[1] * .75, P[1], P[1] * .72 + P[2] * .28, P[1] * .30 + P[2] * .70, P[2], P[2] * .4 + P[3] * .6 + (0, .8, 0), P[3] + (P[3] - P[2]) * (.25, 0, .25)]; rad = [r[0] * 1.15, r[0], r[1] * .86, r[1] * 1.02, r[1] * .98, r[2] * .80, r[2] * 1.06, r[2] * .92, r[2] * .55]; s.limb_(np.array(mid), rad, 7, limb, sd, 2.4)
        d = (P[3] - P[2]) * (1, 0, 1); d /= np.linalg.norm(d); base = np.arctan2(d[0], -d[2]); L = s.b["toe"]
        for i, a in enumerate(np.linspace(-.85, .85, 5)):
            k = L * (1 - .22 * abs(a)) * (.55 if (idx == 0 and sd < 0 and i in (1, 2)) else 1); an = base + a; e = np.array((math.sin(an), 0, -math.cos(an))); o = P[3] * (1, 0, 1) + (0, 3.4, 0) + e * r[2] * .4; t = [o, o + e * k * .45 + (0, 1.8, 0), o + e * k * .8 - (0, 1.2, 0)]; s.limb_(np.array(t), [r[2] * .52, r[2] * .40, r[2] * .32], 4, limb, sd, 2.4); s.claw(np.array([t[2], t[2] + e * k * .30 + (0, .6, 0), t[2] + e * k * .62 - (0, 1.8, 0)]), [r[2] * .32, r[2] * .22, .15], sd)
    def limb_(s, P, r, n, paint, sd, res, part="leg"):
        P = np.array(P, float); ao = .12 if part in ("chest", "neck") else None
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.cross(T, (0, 0, 1.)); X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-9
        for i in range(1, len(X)): X[i] = X[i] if X[i] @ X[i-1] > 0 else -X[i]
        Y = np.cross(T, X); th = np.arange(n + 1) / n * 2 * np.pi; R = np.array([p + (x * np.cos(th)[:, None] + y * np.sin(th)[:, None]) * q for p, x, y, q in zip(P, X, Y, r)]); s.net(R * (sd, 1, 1), paint, res, lambda j: sd, part, ao)
    def claw(s, P, r, sd):
        def f(P_, N, u, v_): t = ramp([(38, 30, 26), (84, 68, 54), (138, 118, 92), (190, 174, 142)], .35 + .5 * v_ + .5 * (fb(P_ * .7, 1.2, 821, 3) - .5)); return t, .5 * fb(P_, 2, 823), .8 + 0 * u
        s.limb_(P, r, 3, f, sd, 3)
    def iron(s, P, N, u, v_): k = fb(P * .6, 1.6, 421, 3); c = ramp([(34, 26, 24), (80, 70, 66), (128, 122, 118), (176, 172, 168)], .55 + .6 * (k - .5)); ru = sm(fb(P * .5, 1.8, 423, 3), .45, .58); return mix(c, (104, 50, 26), ru * .85), 1.0 * k, 1 + 0 * k
    def stakes(s):
        """staples along the neck and tail; on the back great iron stakes, the ones to be broken, driven in by pairs and laced across the cut"""
        g = np.random.default_rng(3); iron = s.iron; rope = lambda P, N, u, v_: (lambda t: (mix(ramp([(44, 28, 22), (98, 72, 52), (146, 118, 90), (176, 152, 122)], .3 + .6 * t + .4 * (fb(P, 2, 427, 2) - .5)), (92, 16, 16), sm(fb(P, 7, 429, 3), .47, .60) * .7), 1.0 * t, .6 + 0 * t))(np.abs(np.sin(P[..., 0] * 1.3 + P[..., 2] * .9)))
        def top(a, x): c, u, t, (w, hu, hd, p) = s.frame(a); q = min(.98, abs(x) / w); return c + np.array((x, 0, 0)) + u * hu * (1 - q ** (1 / p)) ** p, u, t
        for a in np.r_[np.linspace(10, s.c0 - 16, 11), np.linspace(s.c1 + 24, s.len * .86, 6)]:
            w = min(5.2, s.at(a)[2] * .55); k = g.uniform(-3, 3); ends = [top(a - k, -w), top(a, 0), top(a + k, w)]; u = ends[1][1]; P = [ends[0][0] - u * 1.2, ends[0][0] + u * 2.2, ends[2][0] + u * 2.2, ends[2][0] - u * 1.2]
            if not s.split: s.limb_(np.array(P), [.85] * 4, 4, iron, 1, 2.6, "staple"); [setattr(q, "side", 0) for q in s.q[-12:]]
            else:
                for sd in (1, -1): p = P if sd < 0 else P[::-1]; m = (p[1] + p[2]) / 2 + u * 3; s.limb_(np.array([p[0], p[1], p[1] * .45 + m * .55]) * (sd, 1, 1), [.85, .85, .7], 4, iron, sd, 2.6, "staple")
        A_ = np.linspace(s.c0 - 2, s.c1 + 6, 8); prev = {}
        for i, a in enumerate(A_):
            for sd in (1, -1):
                x = sd * (8.2 + 1.2 * (i % 2)); p, u, t = top(a + 2 * sd, x); lean = np.array((-sd * .34 * (1 if (i % 2) else -.4), 0, 0)) + t * g.uniform(-.28, .28); d = u + lean; d /= np.linalg.norm(d); hgt = g.uniform(13, 19); Q = np.array([p - d * 3, p + d * hgt * .55, p + d * hgt]); s.limb_(Q * (sd, 1, 1), [2.3, 1.9, 1.7], 5, iron, sd, 2.6, "stake"); s.limb_(np.array([p + d * (hgt - .4), p + d * (hgt + 1.9)]) * (sd, 1, 1), [3.6, 3.2], 5, iron, sd, 2.6, "stake"); e = p + d * (hgt + 1.9); xx = np.cross(d, (0, 0, 1.)); xx /= np.linalg.norm(xx); zz = np.cross(d, xx); s.quad([e + xx * 2.9 + zz * 2.0, e + xx * 2.9 - zz * 2.0, e - xx * 2.9 - zz * 2.0, e - xx * 2.9 + zz * 2.0], [d] * 4, iron, "stake", sd, 2.6, .05); prev[i, sd] = p + d * 4.5
        if not s.split:
            for i in range(len(A_)):
                for A1, B1 in ((prev[i, 1], prev[i, -1]),) + (((prev[i, 1], prev[i+1, -1]),) if i < len(A_) - 1 else ()): m = (A1 + B1) / 2 + (0, -.6, 0); s.limb_(np.array([A1, m, B1]), [.75, .7, .75], 3, rope, 1, 2.6, "lace"); [setattr(q, "side", 0) for q in s.q[-6:]]
    def inside(s):
        """the chest as a mouth: the rim of the cut, a wet hollow behind it, ribs that cross over to the other side; and the neck cut lengthwise with its bones for teeth"""
        c0, c1 = s.c0 - 8, s.c1 + 2; As = np.linspace(c0, c1, 9); K_ = .76
        def rim(P, N, u, v_):
            a, h, q = s.where(P); up_ = h > 0; full = np.where(up_, q[..., 3], q[..., 4]); d = (1 - np.abs(h) / full) / (1 - K_); Q = P * .42; c, hh = A.fibres(.1, .5, 1.6)(Q, np.ones(d.shape)); bx = np.abs(np.mod(a / 10.8, 1) - .5) * 2; bone_ = up_ & (d > .34) & (d < .86) & (bx < .82); sc, sh = A.spongy(Q * 1.2, np.minimum(np.minimum(d - .34, .86 - d) * 4, (.82 - bx) * 3)); c = np.where(bone_[..., None], sc, c); hh = np.where(bone_, sh + .5, hh); fa = d < .30 + .1 * (fb(P, 6, 831) - .5); fc, fh = A.fatty(Q, d); c = np.where(fa[..., None], fc, c); hh = np.where(fa, fh, hh); hi = d < .11; hc, hq = A.hide(Q, d); c = np.where(hi[..., None], hc, c); hh = np.where(hi, hq, hh); return H.crust(c, 1.6 * hh, 1.1 + 0 * d, Q, .55 * sm(d, .35, 0) + .4 * sm(d, .8, 1), 63, .9)
        def hollow(P, N, u, v_):
            a, h, q = s.where(P); r, env = s.ribs(a, h, q); n = fb(P, 9, 833, 4); c = ramp([(26, 7, 9), (70, 18, 20), (118, 42, 40), (160, 84, 74), (196, 132, 114)], .50 + .9 * (n - .5) + .10 * (r - .5)); rr = sm(r, .45, .72); c = mix(c, (190, 158, 128), rr * .60); vs = np.maximum(sm(vein(P, 17, 835), .030, .005), .7 * sm(vein(P, 8, 837), .022, .004)); c = mix(c, (92, 14, 24), vs * .75); web = sm(fb(P, 12, 839, 3), .56, .66); c = mix(c, (206, 176, 156), web * .35); deep = sm(np.abs(P[..., 0]) / np.maximum(q[..., 2], 1), .25, .85); c = c * (1 - .50 * deep)[..., None]; pu = sm(fb(P * (1, .4, 1), 10, 841, 3), .60, .70); c = mix(c, (176, 162, 104), pu * .4 * (h < 0)); return c, 2.6 * rr + 1.2 * n + .8 * vs, 1.6 + 0 * n
        for sd in (1, -1):
            M = np.array((sd, 1, 1.)); th = np.linspace(0, np.pi, 8); R = np.array([s.ring(a, th, K_) for a in As]) * M; n0 = len(s.q); s.net(R, hollow, 2.4, lambda j: sd, "chest", .18)
            for i in range(len(As) - 1):
                for t in (0, np.pi): o, n = [s.ring(a, np.array([t]))[0] for a in As[i:i+2]], [s.ring(a, np.array([t]), K_)[0] for a in As[i:i+2]]; s.quad([p * (0, 1, 1) + (sd * .1, 0, 0) for p in (o[0], o[1], n[1], n[0])], [(-sd, 0, 0)] * 4, rim, "chest", sd, 4, .05, .4)
        def tooth(P, N, u, v_, base=None):
            Q = P * .5; t = ramp(H.TOOTH_, .70 + .6 * (fb(Q * (1, 1, .4), 1.6, 843, 3) - .5)); BO, hb, w = H.bone(Q, s.v); k = sm(v_t(P), .12, .40)[..., None]; c = BO * (1 - k) + t * k; bl = fb(Q * (1, .3, 1), 2, 845, 2) + .30 * sm(v_t(P), .5, 0); return mix(c, (84, 22, 20), sm(bl, .62, .76) * .75), 1.0 * hb, .8 + 0 * w
        v_t = lambda P: np.clip(1 - np.abs(P[..., 0]) / 30, .15, 1)
        for i, a in enumerate(np.arange(s.c0 + 2, s.c1 - 2, s.RIB)):
            sd = 1 if i % 2 else -1; c, u, t, (w, hu, hd, p) = s.frame(a); X = np.array((1., 0, 0)); Q = [c + X * w * .74 - u * hd * .10, c + X * w * .66 - u * hd * .52, c + X * w * .34 - u * hd * .80 - t * 1.5, c - X * 2 - u * hd * .82 - t * 3, c - X * 15 - u * hd * .60 - t * 4.5, c - X * 21 - u * hd * .34 - t * 5]; s.limb_(np.array(Q) * (sd, 1, 1), [2.4, 2.9, 2.9, 2.6, 1.6, .15], 5, tooth, sd, 2.8, "chest")
            Q = [c + X * 2 + u * hu * .55, c - X * 6 + u * hu * .35 - t, c - X * 14 - u * 3 - t * 2]; s.limb_(np.array(Q) * (sd, 1, 1), [3.0, 2.2, .15], 4, tooth, sd, 2.8, "chest")
        cv = {1: A.upper(prof(), 0), -1: A.upper(prof(), 1)}; As = np.linspace(0, c0, 14)
        for sd in (1, -1):
            def cutp(P, N, u, v_, sd=sd): a, h, q = s.where(P); z = 17.2 + np.mod(a / 2.0, 10.8); lo, hi = H.NECK["B"](z), H.NECK["T"](z); t = np.clip(np.where(h > 0, .5 + .5 * h / q[..., 3], .5 + .5 * h / q[..., 4]), .012, .988); c, hh, w = A.sample(cv[sd], z, lo + (hi - lo) * t); return np.nan_to_num(c, nan=60.), 1.6 * np.nan_to_num(hh), np.nan_to_num(w, nan=1.)
            for a, b in zip(As[:-1], As[1:]): p = [s.ring(a, np.array([t]))[0] for t in (0, np.pi)] + [s.ring(b, np.array([t]))[0] for t in (np.pi, 0)]; s.quad([x * (0, 1, 1) + (sd * .1, 0, 0) for x in p], [(-sd, 0, 0)] * 4, cutp, "neck", sd, 4.4, .03, .4)
        for i, a in enumerate(np.arange(8, c0 - 4, 10.8)):
            sd = 1 if i % 2 else -1; c, u, t, (w, hu, hd, p) = s.frame(a); X = np.array((1., 0, 0)); Q = [c + X + u * hu * .10, c - X * 5 + u * hu * .06 + t * .6, c - X * min(12, w * 1.15) + t * 2.6]; s.limb_(np.array(Q) * (sd, 1, 1), [3.2, 2.3, .12], 4, tooth, sd, 2.8, "neck")
        heart = lambda P, N, u, v_: (lambda n: (mix(ramp([(58, 10, 14), (118, 26, 30), (164, 60, 56), (206, 150, 120)], .45 + .9 * (n - .5)), (222, 196, 140), sm(fb(P, 8, 851, 3), .58, .68) * .6), 1.5 * n, 1.8 + 0 * n))(fb(P, 6, 853, 3)); c, u, t, z = s.frame(s.c0 + 20); s.limb_(np.array([c + (8, 6, -7), c + (10, 3, -2), c + (10, -4, 3), c + (7, -11, 6)]), [2.2, 7.6, 6.8, .8], 6, heart, 1, 3, "chest")
        gut = lambda P, N, u, v_: (lambda n: (ramp([(92, 62, 52), (146, 112, 88), (188, 158, 126), (214, 192, 160)], .5 + .9 * (n - .5) + .2 * np.sin(P[..., 2] * 1.6 + P[..., 0])), 1.6 * n + .6 * np.sin(P[..., 2] * 1.6), 1.7 + 0 * n))(fb(P, 6, 857, 3)); c, u, t, z = s.frame(s.c1 - 16); q = np.linspace(0, 1, 9); w, hd = z[0], z[2]; s.limb_(np.array([c + (w * (.30 + .22 * math.sin(k * 16)), -hd * (.15 + .5 * k), 9 * math.cos(k * 16)) for k in q]), [3.6] * 9, 5, gut, -1, 2.6, "chest")
    def wear(s, qs):
        """the head on the end of the neck"""
        p, u, t, z = s.frame(0); th = math.atan2(t[1], t[2]); tilt = math.radians(s.b.get("nod", 9)); R = H.rot(0, -math.degrees(th) * .5 + math.degrees(tilt)); o = np.array((0, 7.6, -4.0)); out = []
        for K, tex, part, side in qs: q = H.Q_(); q.K, q.tex, q.part, q.side = (K - o) @ R.T + p + np.array((0, 0, 1.5)), tex, "head_" + part, side; out.append(q)
        s.mouth = p; return out
env_ = lambda s, a: sm(a, s.c0, s.c0 + 14) * sm(a, s.c1, s.c1 - 14)
def prof(): p = G.path(.12, 0, 14)[:, 1:][:, ::-1]; return p, np.full(14, 2.)
def part(s, wide=30, neck=24):
    """the maw open: the halves part from the hips forward, the necks swing out like two arms"""
    zh = 70.; z0 = -58.; e = lambda z: wide * np.clip((zh - z) / (zh - z0), 0, 1.25) ** 1.35
    def mv(q, K):
        if not q.side: return K
        K = K.copy(); front = q.part.startswith("head") or q.part == "neck" or K[:, 2].mean() < z0; K[:, 0] += q.side * e(np.maximum(K[:, 2], z0 - 6))
        if front: k = np.clip((z0 - K[:, 2]) / 40, 0, 1) if not q.part.startswith("head") else np.ones(4); a = math.radians(neck) * q.side; dz = np.minimum(K[:, 2] - z0, 0); x = K[:, 0] - q.side * e(z0); ca, sa = np.cos(a * k), np.sin(a * k); K[:, 0], K[:, 2] = q.side * e(z0) + x * ca - dz * sa, z0 + np.maximum(K[:, 2] - z0, 0) + x * sa * .6 + dz * ca
        return K
    return mv
def ground(s, mv=None):
    """cave floor with the shadow of what stands on it"""
    n = 420; X, Z = np.meshgrid((np.arange(n) + .5) * 1.4 - 294, (np.arange(n) + .5) * 1.4 - 294, indexing="ij"); P = np.stack((X, 0 * X, Z), -1); c = ramp([(30, 31, 30), (52, 53, 50), (74, 74, 69), (98, 96, 88)], .42 + .9 * (fb(P, 38, 861, 5) - .5)); c = mix(c, (30, 34, 33), sm(fb(P, 60, 863, 3), .54, .66) * .7); g = np.zeros((n, n), np.float32)
    for q in s.q:
        K = mv(q, q.K) if mv else q.K
        for u in np.linspace(.1, .9, 5):
            for v in np.linspace(.1, .9, 5): p = (K[0] * (1-u) + K[1] * u) * (1-v) + (K[3] * (1-u) + K[2] * u) * v; i, j = int((p[0] + 294) / 1.4), int((p[2] + 294) / 1.4); g[i, j] = max(g[i, j], 1 - min(.8, max(p[1], 0) / 110)) if 0 <= i < n and 0 <= j < n else 0
    g = np.clip(gaussian_filter(g, 3) * 1.5 + gaussian_filter(g, 9), 0, 1); c = c * (1 - .78 * g)[..., None]; r = sm(np.hypot(X, Z), 285, 190); c = c * r[..., None] + np.array((16, 20, 20)) * (1 - r[..., None]); q = H.Q_(); q.K = np.array(((-294, 0, -294), (294, 0, -294), (294, 0, 294), (-294, 0, 294.))); q.tex, q.part, q.side = c.astype(np.float32), "floor", 0; return q
def man(x, z):
    """a player, 1.8 blocks, for the size"""
    out = []
    for (w, h, d), (cx, cy, cz), col in (((8, 12, 4), (0, 18, 0), (58, 104, 112)), ((8, 8, 8), (0, 28, 0), (176, 134, 108)), ((8, 12, 4), (0, 6, 0), (54, 56, 104)), ((4, 12, 4), (6, 18, 0), (170, 128, 104)), ((4, 12, 4), (-6, 18, 0), (170, 128, 104))):
        c = np.array((x + cx * .9, cy * .9, z + cz)); e = np.array((w, h, d)) * .45
        for ax in range(3):
            for sg in (1, -1): u, v = np.eye(3)[(ax + 1) % 3] * e, np.eye(3)[(ax + 2) % 3] * e; n = np.eye(3)[ax] * e * sg; q = H.Q_(); q.K = np.array([c + n + u + v, c + n - u + v, c + n - u - v, c + n + u - v]); q.tex, q.part, q.side = np.full((2, 2, 3), col, np.float32) * (.75 + .25 * (n[1] > 0)), "man", 0; out.append(q)
    return out
class Scene: pass
def picture(k, hd):
    a = Whole(k, "whole", hd["shut"]); b = Whole(k, "open", hd["split"]); v = B[k]; mv = part(b); W = 1200; m = man(108, -96)
    for s, f in ((a, None), (b, mv)): s.view = Scene(); s.view.k = "N"; s.view.q = [ground(s, f)] + s.q + m
    im = Image.new("RGB", (W, 100 + 640 + 4 + 520 + 4 + 660 + 4 + 760), (14, 17, 17)); d = ImageDraw.Draw(im); d.text((24, 12), v["name"], font=FT(42), fill=(236, 226, 214)); d.text((26, 64), v["sub"], font=FT(18), fill=(170, 164, 154)); hy = v["line"][0][1]; z_ = .86 if k == 'C' else 1.0
    for pic, p, t in ((H.shot(a.view, W, 640, 90, 7, 2.75 * z_, (0, hy * .5, 12), dist=1100), (0, 100), "side"), (H.shot(a.view, W, 520, 90, 82, 2.75 * z_, (0, 30, 12), dist=1300), (0, 744), "from above: the back you climb"), (H.shot(a.view, W, 660, 142, 14, 3.5 * z_, (0, hy * .44, -40), dist=620), (0, 1268), "three quarters"), (H.shot(b.view, W, 760, 180, 17, 4.0 * z_, (0, hy * .42, -40), dist=560, mv=mv), (0, 1932), "last phase: necks for arms, ribs for teeth")): im.paste(pic, p); d.text((p[0] + 20, p[1] + 14), t, font=FT(22), fill=(206, 200, 188))
    im.save(HERE / "pictures" / f"body_{k}.jpg", quality=91); tx = lambda s: sum(q.tex.shape[0] * q.tex.shape[1] for q in s.q); print(k, "whole", len(a.q), a.count, tx(a), "| open", len(b.q), b.count, tx(b), flush=True)
if __name__ == "__main__":
    hd = heads()
    for k in sys.argv[1:] or "ABC": picture(k, hd)
