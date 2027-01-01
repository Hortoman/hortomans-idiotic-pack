"""Ares under steel, step 1: the whole machine (T62). Fourth armour, his word of 2027-01-01, 01:35: completely snug, as little as possible beyond his outline, chunky blocks and no thin sheets, and quite stiff on him:
what sits on a jaw moves with that jaw. So: the naked body itself (naked.py), painted as a black undersuit, and on ITS surface thick slabs with bevelled edges, each fixed to one bone. Nothing has a movement of its own."""
import naked
from naked import *
from types import SimpleNamespace as NS
MARS = hx("1a0907", "43170e", "74301c", "a14e33", "c87c5c"); GUN = hx("060709", "12161b", "232a31", "3c464f", "626d76", "9aa5aa", "dde3e3"); COPPER = hx("160804", "431d0f", "7e3d20", "b9683a", "e2a06c", "f8d8b0")
def suit(*a, res=3.0, **k):
    """what is between the plates: black, ribbed across the limb, tight as a skin"""
    def f(q): P = q.P; n = fb(P, 5, 601, 2) - .5; x = np.mod(q.s / 1.5, 1); r = np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)); return ramp(GUN, .13 + .10 * (r - .5) + .10 * n), .45 * r, .9 + 0 * r
    return paint_(f, 2.6, .2)
def block(ink="gun", lines=(), part="top", seed=0):
    """top: broad and calm; rim: the bevel, worn bright, copper where it is an edge of red; wall: the thickness, dark"""
    def f(q):
        P = q.P; big, mid = fb(P, 13, 611, 2) - .5, fb(P, 3.2, 613, 3) - .5; up = sm(q.N[..., 1], -.3, .9)
        if part == "wall": return ramp(GUN, .22 + .14 * mid), .1 * mid, .7 + 0 * mid
        if part == "rim": w = fb(P, 2.2, 615, 2) - .5; c = ramp(GUN, .62 + .30 * w + .10 * up) if ink == "gun" else ramp(COPPER, .56 + .36 * w + .08 * up); return c, .1 * mid, 1.2 + 0 * mid
        c = ramp(GUN, .40 + .20 * big + .07 * mid + .12 * up) if ink == "gun" else ramp(MARS, .46 + .26 * big + .10 * mid + .14 * up); h = .05 * mid
        for ax, at in lines: a = q.gs if ax == "s" else q.gt; g = sm(np.abs(a - at), .022, .008); g2 = sm(np.abs(a - at - .024), .016, .004); c = c * (1 - .78 * g[..., None]); c = mix(c, (190, 198, 200), g2 * .30); h = h - .5 * g
        chip = sm(fb(P, 1.6, 617, 3) + .20 * (1 - 2 * np.minimum(np.minimum(q.gs, 1 - q.gs), np.minimum(q.gt, 1 - q.gt))), .78, .84); c = mix(c, ramp(GUN, .70 + .5 * mid), chip * .8); dust = sm(P[..., 1], 14, 1) * sm(fb(P, 4, 619, 3), .34, .62); return mix(c, ramp(MARS, .42 + .7 * mid), dust * .5), h - .15 * chip, 1.25 * (1 - .6 * dust)
    return paint_(f, 3.0, .25, .1)
def tube(pts, W, D, F=(0, 0, -1), form=None):
    """the surface B.loft would make of these numbers, as a function of (along 0..1, angle)"""
    P = np.array(pts, float); W = np.array(W, float); D = np.array(D, float); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; a = a / a[-1]; F = un(V(*F)); T = nrm_(np.gradient(P, axis=0) if len(P) > 2 else np.tile(P[1] - P[0], (2, 1)))
    def f(s, th): at = lambda X: np.stack([np.interp(s, a, X[:, i]) for i in range(3)], -1); t = nrm_(at(T)); g = nrm_(F - t * (t @ F)[..., None]); S = np.cross(t, g); S = S * (np.sign(S[..., :1]) + (S[..., :1] == 0)); k = 1 if form is None else np.vectorize(lambda u, v: form(u, (v + np.pi) % (2 * np.pi) - np.pi))(s, th); return at(P) + S * (np.sin(th) * np.interp(s, a, W) / 2 * k)[..., None] + g * (np.cos(th) * np.interp(s, a, D) / 2 * k)[..., None]
    return f
def slab(B, bone, surf, s, t, thick=1.8, ink="gun", ns=3, nt=4, ring=False, base=0., lines=(), rim=.55, mirror_=None, centre=None):
    """a block cast on a surface: s, t the piece of it that is covered; base: how far off it begins; rim: breadth of the bevel in units; ring: closed all round"""
    s0, s1 = s; t0, t1 = t; p = lambda a, b: surf(np.array([a], float), np.array([b], float))[0]; Ls = np.linalg.norm(p(s1, (t0 + t1) / 2) - p(s0, (t0 + t1) / 2)); sm_ = (s0 + s1) / 2; Lt = sum(np.linalg.norm(p(sm_, t0 + (t1 - t0) * (k + 1) / 8) - p(sm_, t0 + (t1 - t0) * k / 8)) for k in range(8)); bs, bt = min(.3, rim / max(Ls, .1)), min(.3, rim / max(Lt, .1))
    gs = np.r_[0, np.linspace(bs, 1 - bs, ns + 1), 1]; gt = np.linspace(0, 1, nt + 1) if ring else np.r_[0, np.linspace(bt, 1 - bt, nt + 1), 1]; A, Z = np.meshgrid(s0 + (s1 - s0) * gs, t0 + (t1 - t0) * gt, indexing="ij"); X = surf(A.ravel(), Z.ravel()).reshape(A.shape + (3,)); e = 1e-3; Xs = surf(np.clip(A + e, 0, 1).ravel(), Z.ravel()).reshape(X.shape) - surf(np.clip(A - e, 0, 1).ravel(), Z.ravel()).reshape(X.shape); Xt = surf(A.ravel(), (Z + e).ravel()).reshape(X.shape) - surf(A.ravel(), (Z - e).ravel()).reshape(X.shape); N = nrm_(np.cross(Xs, Xt)); c = X.mean((0, 1)) if centre is None else centre; out = X.mean(1, keepdims=True) if ring else c; N = N * (1 if ((X - out) * N).sum() > 0 else -1)
    hi = np.full(A.shape, thick); hi[[0, -1]] *= .55
    if not ring: hi[:, [0, -1]] = np.minimum(hi[:, [0, -1]], thick * .55)
    O = X + N * (base + hi)[..., None]; I = X + N * (base - .35); No = nrm_(np.cross(np.gradient(O, axis=0), np.gradient(O, axis=1))); No = No * np.where((No * N).sum(-1, keepdims=True) < 0, -1, 1); n, m = A.shape
    def put(K, M, paint, C, g, res):
        def args(u, v): a, b = u[..., None], v[..., None]; return NS(N=un((M[0] * (1 - a) + M[1] * a) * (1 - b) + (M[3] * (1 - a) + M[2] * a) * b), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u, gs=g[0] + (g[1] - g[0]) * v, gt=g[2] + (g[3] - g[2]) * u)
        B.face(bone, K, C, paint, args, res, grow=.05)
    top, edge_, wall = block(ink, lines), block(ink, (), "rim"), block(ink, (), "wall")
    for i in range(n - 1):
        for j in range(m - 1):
            K = [O[i, j], O[i, j + 1], O[i + 1, j + 1], O[i + 1, j]]; M = [N[i, j], N[i, j + 1], N[i + 1, j + 1], N[i + 1, j]]; b = i in (0, n - 2) or (not ring and j in (0, m - 2)); fl = un(np.cross(K[2] - K[0], K[3] - K[1])); fl = fl if fl @ M[0] > 0 else -fl; M = [fl] * 4 if b else M; put(K, M, edge_ if b else top, sum(K) / 4 - sum(M), (gs[i], gs[i + 1], gt[j], gt[j + 1]), 4 if b else 3)
    for i, d in ((0, -1), (n - 1, 1)):
        for j in range(m - 1): K = [I[i, j], I[i, j + 1], O[i, j + 1], O[i, j]]; w = un((X[i, j] - X[i - d, j])); put(K, [w] * 4, wall, sum(K) / 4 - w, (0, 1, 0, 1), 2)
    if not ring:
        for j, d in ((0, -1), (m - 1, 1)):
            for i in range(n - 1): K = [I[i, j], I[i + 1, j], O[i + 1, j], O[i, j]]; w = un((X[i, j] - X[i, j - d])); put(K, [w] * 4, wall, sum(K) / 4 - w, (0, 1, 0, 1), 2)
# ---------------------------------------------------------------- the steel of the head follows the traced outline itself: no outline of its own
LINE = ((-33, 2.3), (-28.6, 2.2), (-26, .5), (-23.6, 1.3), (-20.6, -.7), (-18, .2), (-14, .1), (-10, -1.0), (-6, -2.1), (-1, -3.2), (4, -4.2)); seam = lambda z: np.interp(z, [a for a, _ in LINE], [b for _, b in LINE])
def outline():
    from scipy.ndimage import gaussian_filter1d; Z = np.linspace(-31, 4, 141); Y = np.linspace(-11, 13, 481); G = np.meshgrid(Y, Z, indexing="ij"); up = np.maximum(np.maximum(SKULLT(*G), LUMPT(*G)), HOOKT(*G)) > 0; lo = JAWT(*G) > 0
    top = np.array([Y[up[:, i]].max() if up[:, i].any() else np.nan for i in range(len(Z))]); bot = np.array([Y[lo[:, i]].min() if lo[:, i].any() else np.nan for i in range(len(Z))]); k = ~np.isnan(top); top = np.interp(Z, np.r_[-31, Z[k]], np.r_[seam(-31) + .5, top[k]]); k = ~np.isnan(bot) & (Z < -7); bot = np.interp(Z, np.r_[-31.5, Z[k], 4], np.r_[seam(-31) - .5, bot[k], -6.2]); return Z, gaussian_filter1d(top, 3), gaussian_filter1d(bot, 3)
OUT = outline()
def breadth(z): return lin(z, (-31.5, .7), (-29, 2.0), (-26, 2.25), (-21, 2.45), (-16, 3.3), (-11, 4.9), (-5, 5.8), (0, 5.6), (4, 4.9))
def jawsurf(up, z0, z1, AT):
    """along 0..1 from the back to the tip; angle 0 .. pi from the right edge of the mouth over the top (or under the chin) to the left"""
    def f(s, th):
        z = z0 + (z1 - z0) * np.asarray(s, float); y0 = seam(z) + (.12 if up else -.12); H = np.maximum((np.interp(z, OUT[0], OUT[1]) - y0) if up else (y0 - np.interp(z, OUT[0], OUT[2])), .35); x = breadth(z) * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** .80; y = y0 + (1 if up else -1) * H * np.abs(np.sin(th)) ** .86 * np.sign(np.sin(th)); return np.array([AT(*p) for p in zip(x, y, z)])
    return f
def lining(B, bone, surf, n=9, m=8):
    """the inside of the steel, dark red: seen only when the mouth opens; and a thin black bed under the blocks"""
    for off, paint, inw in ((-.05, paint_(lambda q: (ramp(LIVID, .20 + .5 * (fb(q.P, 3, 631, 2) - .5)), .2 * fb(q.P, 2, 633, 2), .3 + 0 * q.u), 2, .2), True), (.5, suit(), False)):
        A, Z = np.meshgrid(np.linspace(0, 1, n), np.linspace(.0, np.pi, m), indexing="ij"); X = surf(A.ravel(), Z.ravel()).reshape(A.shape + (3,)); mid = X.mean(1, keepdims=True); mid = (X[:, :1] + X[:, -1:]) / 2; d = nrm_(X - mid + 1e-6); X = X + d * off
        for i in range(n - 1):
            for j in range(m - 1): K = [X[i, j], X[i, j + 1], X[i + 1, j + 1], X[i + 1, j]]; w = un(d[i, j] + d[i + 1, j + 1]) * (-1 if inw else 1); B.face(bone, K, sum(K) / 4 - w * 2, paint, lambda u, v, w=w: NS(N=np.broadcast_to(w, u.shape + (3,)).copy(), s=v * 3, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 2, grow=.05)
def dressed(heads=14):
    keep = naked.leather, naked.cloth, naked.sawn, naked.sawn_top; naked.leather = suit; naked.cloth = lambda *a, **k: None
    try: S, B = naked.build(heads)
    finally: naked.leather, naked.cloth, naked.sawn, naked.sawn_top = keep
    drop = {"stub"}; PI = np.pi; T, W, D = TRUNK; tr = tube(T, W, D, (0, -1, 0), trunkform); Z = [p[2] for p in T]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(T, float), axis=0), axis=1))]; L = L / L[-1]; at = lambda z: float(np.interp(-z, [-a for a in Z], L))
    # trunk: a heavy chest, a waist of three narrow ribs, a heavy pelvis; between them he bends
    full = (0, 2 * PI); slab(B, "chest", tr, (at(-24.5), at(-2.5))[::1], full, 2.3, "gun", 3, 14, True, lines=(("t", .5), ("t", .28), ("t", .72)))
    for z0, z1, b in ((0, 5.6, "belly"), (7.6, 13.2, "belly"), (15.2, 20.8, "belly")): slab(B, b, tr, (at(z0), at(z1)), full, 1.5, "red", 1, 12, True)
    slab(B, "pelvis", tr, (at(23), at(43.5)), full, 2.1, "gun", 2, 12, True, lines=(("t", .5),))
    for z0, z1, b in ((-21, -6, "chest"), (26, 38, "pelvis")): slab(B, b, tr, (at(z0), at(z1)), (PI - .34, PI + .34), 1.7, "red", 2, 2, base=2.0)                                                        # a second block along the spine
    slab(B, "chest", tr, (at(-22), at(-9)), (-.62, .62), 1.8, "red", 2, 3, base=2.0)                                                                                                                # breastbone
    nw = [(14.5, 21), (12.4, 16.5), (10.4, 13.6), (9.6, 12)]
    for i in range(3): slab(B, f"neck{i+1}", tube([NECK[i], NECK[i + 1]], [nw[i][0], nw[i + 1][0]], [nw[i][1], nw[i + 1][1]], (0, -1, -.2)), (.10, .80), full, 1.5, "gun" if i != 1 else "red", 1, 10, True)
    tw = [(11, 14), (8.4, 10), (5.8, 6.8), (3.6, 4.2), (.6, .7)]
    for i in range(4): slab(B, f"tail{i+1}", tube([TAIL[i], TAIL[i + 1]], [tw[i][0], tw[i + 1][0]], [tw[i][1], tw[i + 1][1]], (0, -1, 0)), (.12 if i else .2, .88 if i < 3 else 1.0), full, 1.5 - .15 * i, "gun" if i % 2 == 0 else "red", 1, 8, True)
    # head: crown, two cheeks, brow; chin, two sides. All of it on the bone it covers
    U, J = jawsurf(True, 3.6, -31.2, HEAD_AT), jawsurf(False, -4.2, -31.6, JAW_AT); lining(B, "head", U, 11, 9); lining(B, "jaw", J, 9, 7); h = 1.7
    slab(B, "head", U, (.02, .93), (1.00, PI - 1.00), h, "gun", 6, 3, base=.35, lines=(("s", .34),))
    slab(B, "head", U, (.03, .40), (.05, .90), h, "gun", 3, 3, base=.35); slab(B, "head", U, (.03, .40), (PI - .90, PI - .05), h, "gun", 3, 3, base=.35)
    for a, b in ((.03, .92), (PI - .92, PI - .03)): slab(B, "head", U, (.43, .985), (a, b), h, "gun", 5, 3, base=.35)
    for a, b in ((.56, 1.12), (PI - 1.12, PI - .56)): slab(B, "head", U, (.10, .62), (a, b), 1.25, "red", 3, 1, base=1.7)                                                                          # the brow: a beam over a groove, and nothing in the groove
    for a, b in ((.03, 1.02), (PI - 1.02, PI - .03)): slab(B, "jaw", J, (.04, .985), (a, b), h, "gun", 6, 3, base=.35)
    slab(B, "jaw", J, (.05, .93), (1.12, PI - 1.12), h, "red", 5, 2, base=.35)
    for s in (1, -1): p = HEAD_AT(5.9 * s, JP[1], JP[2] + .4); x = V(s, 0, 0); B.loft("head", [p - x * 2.0, p + x * 1.9, p + x * 2.7], [7.4, 7.0, 4.8], iron(.44, 3.5), sides=8, F=(0, 0, -1), dome=(0, .1)); B.loft("head", [p + x * 2.6, p + x * 3.5], [3.0, 2.4], bronze(.5), sides=6, F=(0, 0, -1), dome=(0, .3))      # the joint of the jaw, a bolt as thick as an arm
    def side(s, n):
        m = lambda p: V(p[0] * s, p[1], p[2]); L = lambda *p: [m(x) for x in p]; c = lambda *a, **k: slab(B, *a, **k); o = (PI / 2 if s > 0 else 3 * PI / 2)
        sc = tube(L((5.0, 49.5, -5), (8.6, 46.5, -9.5), (12, 41, -14.5), (12.8, 32, -14)), [6, 9.5, 11.5, 8], [11, 18, 20, 13]); flip = lambda a, b: (a, b)
        arm = tube(L((10.8, 43.5, -17), (14.5, 37.5, -10.5), (18.4, 32, -3.2), (21.5, 27, 3)), [12, 13, 10.4, 8.6], [14.5, 15.5, 12, 9.6]); fore = tube(L((21.5, 27, 3), (20.6, 22.6, -.8), (18.6, 15.4, -7.2), (17.4, 11.4, -10.7)), [9.0, 11.0, 8.0, 6.6], [10, 12, 8.8, 7.2])
        q = lambda f, a: f(np.array([.4]), np.array([a]))[0][0] * s; y = o if q(sc, o) > q(sc, o + PI) else o + PI                                                                                   # which angle looks outwards
        c("scap_" + n, sc, (.06, .84), (y - 1.25, y + 1.25), 2.4, "gun", 3, 4, lines=(("s", .62),)); c("scap_" + n, sc, (.20, .60), (y - .62, y + .62), 1.4, "red", 1, 2, base=2.2)
        c("arm_" + n, arm, (.30, .80), full, 1.9, "gun", 2, 10, True); c("fore_" + n, fore, (.16, .97), full, 2.4, "gun", 3, 10, True, lines=(("s", .72),)); yy = o if q(fore, o) > q(fore, o + PI) else o + PI; c("fore_" + n, fore, (.26, .84), (yy - .7, yy + .7), 1.5, "red", 2, 2, base=2.2)
        B.loft("arm_" + n, [m(ELBOW + V(-5.4, 0, 0)), m(ELBOW + V(5.4, 0, 0)), m(ELBOW + V(6.4, 0, 0))], [7.6, 7.6, 5.4], iron(.42, 3.5), sides=8, F=(0, 0, -1), dome=(0, .1))
        u = un(STUB - STUB0); st = tube([m(STUB0 - u * 1), m(STUB0 + u * 2.4), m(STUB0 + u * 6), m(STUB - u * 2.0)], [10.5, 8.6, 6.6, 6.2], [12.4, 10.4, 7.6, 7.2]); c("stub_" + n, st, (.10, .66), full, 2.2, "red", 2, 8, True)                                                                      # a collar round the stump, up to the cap
        th = tube(L((5.6, 35, 35), (8, 30, 33), (10.8, 24, 28.5), (12.5, 18.5, 24)), [9, 12, 11, 7.4], [15, 17, 14, 8.6]); yt = o if q(th, o) > q(th, o + PI) else o + PI; c("thigh_" + n, th, (.20, .80), full, 2.0, "gun", 2, 10, True); c("thigh_" + n, th, (.28, .70), (yt - .7, yt + .7), 1.3, "red", 1, 2, base=1.8)
        c("shin_" + n, tube(L((12.5, 18.5, 24), (12.4, 16.6, 27), (11.5, 13, 31), (11, 10.5, 34)), [7.0, 7.6, 5.2, 4.4], [8, 8.6, 5.8, 5.0], (0, .7, -.7)), (.18, .84), full, 1.6, "gun", 2, 8, True); c("foot_" + n, tube(L((11, 10.8, 34.2), (11.2, 6.8, 30.8), (11.5, 3.4, 27.5)), [4.8, 4.2, 5.2], [5.2, 4.6, 5.0]), (.22, .80), full, 1.3, "red", 1, 8, True)
    mirror(side); return S, B
