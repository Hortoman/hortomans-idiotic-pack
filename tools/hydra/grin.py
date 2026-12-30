"""The Grin, round two (his pick, 2026-12-30): python3 grin.py writes pictures/grin_look.jpg and grin_inside.jpg.
Teeth are plates of their own, cut out by their paint, each curving out of a socket in the shrunken bone; a second crooked row fills the gaps. The whole face is wry, twisted as in foals born so."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
import head as H
from head import tab, sm, fb, vn, vein, mix, ramp, warpP, ring, sx, FT, HERE
H.UP = UP = dict(T=tab("-64:9.4 -62.5:11.6 -60:13.2 -56:14.6 -51:16 -45:17.2 -40:18.4 -30:21 -24:22.8 -18:24.1 -12:24.8 -6:25.5 -2:25.2 1:23.6"), B=tab("-64:6.8 -62.5:5.2 -60:4.3 -50:4 -44:4.2 -36:5 -29:5.6 -24:4 -20:.6 -14:-1.8 -8:-3 1:-4"), W=tab("-64:1.6 -62.5:3.2 -60:4.4 -55:5.6 -50:6.2 -45:6.6 -37:7.8 -29:9.8 -22:11.4 -16:12.2 -10:11.8 -4:10.2 1:8.8"),
    rings=[-64, -62.5, -60, -56, -51, -46, -40, -34, -28.5, -23.5, -19, -15, -11, -7, -3, 1], n=16, p=.66)
H.JAW = JAW = dict(T=tab("-63:-5.6 -61.5:-5 -57:-4.6 -50:-4.4 -40:-4.2 -31:-1.4 -25:1.6 -19:2.4 -13:1.8 -5:1 -4:.6"), B=tab("-63:-6.8 -61.5:-7.7 -57:-8.8 -50:-9.1 -40:-9.1 -32:-9.7 -25:-11.4 -18:-13.6 -12:-14.2 -8:-12.2 -5.5:-8.6 -4:-4.5"), W=tab("-63:1.6 -61.5:3.2 -57:4.6 -50:5.4 -42:5.9 -32:7 -24:8.9 -14:10.2 -8:9.4 -5.5:8.2 -4:5.5"),
    rings=[-63, -61.5, -57, -51, -44, -37, -30, -25, -20, -15, -10, -7.5, -5.5, -4], n=12, p=.66)
v = dict(H.V["C"]); v.update(name="THE GRIN", nostril=(-28.6, 18.6), staples=8, bonepale=.16); H.V["G"] = v
old = H.warp
def warp(P, k):
    if k != "G": return old(P, k)
    P = old(P, "C"); x, y, z = P[..., 0], P[..., 1], P[..., 2]; f = sm(z, -16, -84) ; a = np.radians(17) * f; x = x + 7.0 * f ** 1.5; cx, cy = 7.0 * f ** 1.5, 5.0; c, s = np.cos(a), np.sin(a); return np.stack((cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c - 1.5 * f, z), -1)
H.warp = warp
# ---------- the arch of the teeth
ARC, SIDE = 15.4, 38.5; LEN = ARC + SIDE; bite = tab("-73:.8 -64:-1.2 -55:-1.1 -47:.2 -39:2.9 -32:6.6 -26:10.0 -20:12.6")
def map_f(g, z, y):
    from_ = H.map_coordinates(g, [np.atleast_1d((np.asarray(y) + 14) * 2 - .5).ravel(), np.atleast_1d((np.asarray(z) + 40) * 2 - .5).ravel()], order=1, mode='nearest'); return from_.reshape(np.shape(z))
def path(s, low, n=9):
    """one tooth's way from its socket to the bite, at distance s from the middle: root, belly, tip as a curve"""
    if s < ARC: t = s / ARC * np.pi / 2; k = math.cos(t); xt, zt = 8.3 * math.sin(t), -61 - 11.4 * k
    else: q = (s - ARC) / SIDE; k = 0.; xt, zt = 8.3 + 3.5 * q ** 1.2, -61 + 38.5 * q
    k = k ** .8; yb = float(bite(zt)); e = min(s / 17, 1); e = 1 - (1 - e) ** 1.6
    if not low:
        rz = min(zt + 3.2 + 17.4 * k, -19.0 + .02 * zt); R = ring(UP, rz, np.array([math.radians(5 + 73 * e)]))[0]; tip = np.array((xt, yb - .7, zt)); M = np.array((max(xt, R[0]) + 1.5 - .4 * k, R[1] * (.80 + .22 * k) + yb * .2 * (1 - k), zt + (rz - zt) * (.30 - .22 * k) - .8 * k))
    else:
        rz = min(zt + 2.2 + 13.0 * k, -19.4 + .02 * zt); R = ring(JAW, rz, np.array([math.pi - math.radians(7 + 83 * e)]))[0]; tip = np.array((xt * .93, yb - .2, zt + 1.5 * k)); M = np.array((max(xt * .93, R[0]) + 1.3 - .4 * k, R[1] * (.82 + .12 * k) + yb * .15 * (1 - k), zt + (rz - zt) * .12 - .1 * k))
    t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * R + 2 * t * (1 - t) * M + t * t * tip
def gum(S, low):
    out = []
    for a in S: p = path(a, low, 21); h = np.interp(a, [0, 10, 18, LEN - 12, LEN - 1.5], [.97, .95, .84, .76, .52 if low else .66]); q = np.stack([np.interp(np.array((0, h / 2, h)) * 20, np.arange(21), p[:, i]) for i in range(3)], -1); out.append(q * (.82, 1, 1) + (0, 0, 1.7))
    g = np.array(out); g[0, :, 0] = .05; return g
def dentition(low, sd):
    """the teeth of one side: middle, half width, sideways bend, twist, how far out, length, row, own number"""
    g = np.random.default_rng(40 + 7 * low + 3 * (sd > 0)); out = []; s = .12; i = 0
    while s < LEN - 5.5:
        w = np.interp(s, [0, 12, 20, 36, LEN], [4.7, 4.3, 3.9, 3.3, 2.4] if not low else [3.6, 3.6, 3.6, 3.2, 2.4]) * g.uniform(.82, 1.18); out.append(dict(s=s + w / 2, w=w * .56, bend=g.uniform(-1.4, 1.4) * (i > 0) + .25 * (i > 0), twist=g.uniform(-.34, .34) * (i > 0), out=g.uniform(-.15, .75) * (i > 0) + .35, L=g.uniform(.88, 1.05) if i else 1.0, row=0, n=i + 20 * low + 50 * (sd > 0))); s += w * g.uniform(.93, 1.02); i += 1
    s = 2.6
    while s < LEN - 7: w = g.uniform(2.2, 3.4); out.append(dict(s=s + w / 2, w=w * .55, bend=g.uniform(-2.4, 2.4), twist=g.uniform(-.5, .5), out=-.95 + g.uniform(-.2, .2), L=g.uniform(.62, .9), row=1, n=i + 20 * low + 50 * (sd > 0))); s += w * g.uniform(1.1, 1.9); i += 1
    return out
def tooth_paint(t, low):
    N_ = t["n"]; g = np.random.default_rng(900 + N_); tone = g.uniform(-.13, .09) - .20 * t["row"]; slant = g.uniform(-.07, .07); ph = g.uniform(0, 9); chip = g.uniform(-.8, .8) if g.random() < .45 else 9
    def f(P, N, u, v_):
        U = u * 2 - 1; W = np.interp(v_, [0, .10, .22, .45, .75, .93, 1], [.44, .52, .66, .90, 1.0, .95, .86]); x = U / W; end = 1 - .012 - slant * U - .05 * np.exp(-((U - chip) / .22) ** 2) - .035 * np.abs(U) ** 3; ed = np.minimum(1 - np.abs(x), (end - v_) * 5); Lm = v_ * 14; Q = np.stack((U * t["w"] * .9, Lm * .10, 0 * U + N_ * 7.3), -1); line = fb(Q, .5, 183, 3); band = fb(np.stack((U * .5, Lm, 0 * U + N_ * 5.1), -1), 1.6, 187, 3)
        crown = sm(v_ + .05 * np.cos(U * 2.4) + .03 * (band - .5), .20, .30); base = ramp(H.TOOTH_, .80 + tone + .30 * (line - .5) + .30 * (band - .5) + .10 * v_); root = ramp([(48, 30, 20), (98, 66, 42), (146, 108, 70), (178, 142, 100)], .50 + tone + .8 * (line - .5) + .5 * (band - .5)); c = root * (1 - crown[..., None]) + base * crown[..., None]; c = mix(c, (58, 32, 22), np.exp(-((v_ - .25 + .05 * np.cos(U * 2.4)) / .030) ** 2) * .55); c = mix(c, (112, 80, 42), sm(line, .58, .74) * .45); c = mix(c, (100, 72, 40), sm(np.abs(x), .62, 1) * .55)
        rid = np.sin(Lm * 4.6 + 2 * line + ph) * sm(band, .40, .60) * crown; c = c * (1 + .045 * rid)[..., None]; cr = sm(np.abs(line - .5), .012, .001) * sm(band, .46, .60) * .35; c = mix(c, (96, 72, 46), cr * .6); c = mix(c, (244, 240, 222), sm(v_, end - .09, end - .02) * .45); c = mix(c, (72, 46, 28), sm(v_, end - .03, end) * .55); bl = fb(P * (1, .25, 1), 1.0, 199, 2) + .62 * sm(v_, .42, .0) - .10; c = mix(c, (74, 26, 20), sm(bl, .60, .76) * .72); c = mix(c, (24, 8, 8), sm(v_, .12, .0) * .85)
        c = c * (1 - .42 * t["row"]) if t["row"] else c; c = c.copy(); c[(np.abs(x) > 1) | (v_ > end)] = np.nan; h = .9 * np.sqrt(np.clip(1 - np.abs(x) ** 2.4, 0, 1)) + .30 * (line - .5) + .05 * rid - .4 * cr + .35 * crown; return c, h, .55 + .4 * crown
    return f
ROOTS = {}
def roots(low):
    if low not in ROOTS:
        out = []
        for sd in (1, -1):
            for t in dentition(low, sd):
                p = path(t["s"], low); a = p[0] - p[1]; out.append((p[0] * (sd, 1, 1), a / np.linalg.norm(a) * (sd, 1, 1), t["w"] * (.62 if t["row"] else .80), t["row"]))
        ROOTS[low] = out
    return ROOTS[low]
def sockets(P, v_, low, c, h, wet):
    """the bone round the teeth: a swelling over each root, a raised worn rim, the pit it stands in, old gum shrunk away"""
    pit = np.zeros(P.shape[:-1]); rim = pit * 0; jug = pit * 0; below = pit * 0; near = np.full(P.shape[:-1], 99.)
    for R, a, w, row in roots(low):
        q = P - R; al = q @ a; pe = np.linalg.norm(q - al[..., None] * a, axis=-1); r = np.sqrt((pe / w) ** 2 + (al / (w * 1.15)) ** 2); pit = np.maximum(pit, sm(r, 1.02, .70) * (1 - .4 * row)); near = np.minimum(near, r)
        if not row: rim = np.maximum(rim, np.exp(-((r - 1.32) / .24) ** 2)); jug = np.maximum(jug, np.exp(-(pe / (w * .62)) ** 2) * sm(al, .4, 1.8) * sm(al, 10, 3)); below = np.maximum(below, sm(pe, w * 1.7, w * 1.1) * sm(al, 0, -.8) * sm(al, -9, -7))
    n = fb(P, 1.1, 601, 3); gum = np.clip(np.exp(-np.maximum(near - 1, 0) / .55) * .9 * sm(n, .36, .58) + below, 0, 1); gc = ramp([(26, 10, 10), (62, 26, 22), (102, 54, 44), (138, 88, 70)], .46 + 1.0 * (n - .5)); c = mix(c, (236, 220, 188), jug * .34); lon = np.clip(jug - .15, 0, 1); c = c * (1 - .30 * sm(jug, .30, .02) * sm(near, 4.5, 2))[..., None]; c = c * (1 - gum[..., None] * .88) + gc * gum[..., None] * .88; c = mix(c, (228, 208, 172), rim * .55 * (1 - below)); c = mix(c, (22, 8, 8), pit * .88); return c, h + 1.5 * jug + .9 * rim - 2.2 * pit - .4 * below + .3 * (n - .5) * gum, np.maximum(wet, .9 * gum)
H.teeth = sockets
class Grin(H.Head):
    def __init__(s, mode, light=False):
        s.k, s.v, s.q, s.mode, s.split, s.tags, s.mat, s.now = "G", H.V["G"], [], mode, mode in ("split", "four"), [], [], ""; s.cords(); s.occupy()
        def do(tag, f, *a): s.now = tag; f(*a)
        for part, G in (("up", UP), ("jaw", JAW), ("neck", H.NECK)): do("tube", s.tube, part, G)
        for sd in (1, -1): do("eye", s.eye, sd)
        for low in (0, 1):
            for sd in (1, -1): do("liner", s.liner, low, sd); [do("tooth", s.tooth, t, low, sd) for t in dentition(low, sd)]
        s.F = {sd: s.field(sd) for sd in (1, -1)}; [(do("cheek", s.corner, sd), do("back", s.back, sd)) for sd in (1, -1)]; s.F = {sd: s.field(sd, 1) for sd in (1, -1)}; [do("skin", s.flap, sd) for sd in (1, -1)]; s.F = {sd: s.field(sd, 1) for sd in (1, -1)}
        for sd in (1, -1): do("cord", s.strings, sd); do("ear", s.ear, sd)
        do("tongue", s.tongue); do("steel", s.staples)
        if s.split: do("cut", s.cut)
        if mode == "four": do("gullet", s.gullet)
    def quad(s, K, *a, **k):
        n = len(s.q); super().quad(K, *a, **k)
        if len(s.q) > n: s.tags.append(s.now); s.mat.append(np.array(K, float))
    def field(s, sd, wide=2):
        """how far out the head already reaches at each place of the side view: whatever is laid over it keeps clear of that"""
        g = np.full((80, 100), -9.0); a = np.linspace(0, 1, 9); U, V_ = [t.ravel()[:, None] for t in np.meshgrid(a, a)]
        for K, q in zip(s.mat, s.q):
            if q.side == sd and q.K[:, 2].max() > -40: P = (K[0] * (1 - U) + K[1] * U) * (1 - V_) + (K[3] * (1 - U) + K[2] * U) * V_; i, j = ((P[:, 1] + 14) * 2).astype(int), ((P[:, 2] + 40) * 2).astype(int); k = (i >= 0) & (i < 80) & (j >= 0) & (j < 100); np.maximum.at(g, (i[k], j[k]), P[k, 0] * sd)
        from scipy.ndimage import maximum_filter; g = maximum_filter(g, 2 * wide + 1); return lambda z, y: map_f(g, z, y)
    def drape(s, sd, zy, x0, gap):
        """a cloth over the head: grid of side-view places, wished distance; pushed out where something is under it, then smoothed again and again"""
        f = s.F[sd](zy[..., 0], zy[..., 1]) + gap; X = np.maximum(x0, f)
        for _ in range(14): A = np.pad(X, 1, mode="edge"); X = np.maximum(.30 * X + .55 * (A[:-2, 1:-1] + A[2:, 1:-1] + A[1:-1, :-2] + A[1:-1, 2:]) / 4 + .15 * f, f)
        return np.stack((X, zy[..., 1], zy[..., 0]), -1)
    def lay(s, g, sd, f, part, flip=1, ao=.04, res=8):
        N = np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; N *= np.sign((N * (1, .15, 0)).sum(-1, keepdims=True) + 1e-9); M = np.array((sd, 1, 1.)); n, m = g.shape[0] - 1, g.shape[1] - 1
        for i in range(n):
            for j in range(m): fr = lambda P, N_, u, v_, i=i, j=j: f(P, N_, (i + u) / n, (j + v_) / m); s.quad([g[i, j] * M, g[i+1, j] * M, g[i+1, j+1] * M, g[i, j+1] * M], [N[i, j] * M, N[i+1, j] * M, N[i+1, j+1] * M, N[i, j+1] * M], fr, part, sd, res, ao=ao)
    def corner(s, sd):
        """the chewing muscle laid bare where the cheek was: two sheets, torn against each other, that part when the mouth opens"""
        for part, y0, y1, gap in (("up", 14.2, .6, .25), ("jaw", -5.2, 5.4, .55)):
            zz = np.linspace(-26.9, -18.0, 6); yy = np.linspace(0, 1, 5); zy = np.array([[(z + (1.2 * w if part == "up" else 0), y0 + (y1 - y0) * w) for w in yy] for z in zz]); g = s.drape(sd, zy, np.full(zy.shape[:2], 6.), gap)
            def f(P, N, u, v_, low=part == "jaw"):
                Q = P * (1, .16, 1) + (0, 0, 0); fi = fb(Q, .55, 651 + low, 3); bu = np.abs(np.mod(P[..., 2] / 1.15 + .06 * P[..., 1] + .5 * fb(P, 3, 653, 2), 1) - .5) * 2; c = ramp([(58, 22, 20), (104, 44, 38), (146, 78, 64), (180, 114, 94), (212, 160, 134)], .46 + .9 * (fi - .5)); c = c * (.80 + .30 * np.sqrt(np.clip(1 - bu, 0, 1)))[..., None]; c = mix(c, (26, 8, 8), sm(bu, .84, .97) * .7); te = sm(v_ + .5 * (fi - .5), .34, .08); c = mix(c, (218, 206, 184), te * .85); c, h, w = H.crust(c, .6 * fi - .5 * sm(bu, .8, 1) + .4 * te, 1.1 + 0 * fi, P, .30 * sm(v_, .5, 1), 81, .3)
                end = .62 + .75 * (fb(np.stack((0 * bu, 0 * bu, P[..., 2]), -1), 1.0, 655 + low, 2) - .25) - .20 * bu; ar = .17 * np.abs(u * 1.25 - .62) ** 1.6 * 2 + .05 * fb(P, .8, 657) * 2 * bu; fr = .05 + .10 * fb(np.stack((0 * bu, P[..., 1], 0 * bu), -1), 1.6, 659, 2) + .10 * (v_ - .5) ** 2; c = c.copy(); c[(v_ > end) | (v_ < ar) | (u < fr)] = np.nan; return c, h, w
            s.lay(g, sd, f, part)
    def back(s, sd):
        """dark flesh behind the corner of the mouth, one piece on each jaw: nobody looks through the head there"""
        M = np.array((sd, 1, 1.)); f = lambda P, N, u, v_: (lambda n: (ramp([(14, 6, 7), (40, 16, 15), (78, 34, 30)], .40 + .9 * (n - .5)), .5 * n, 1.0 + 0 * n))(fb(P * (1, .5, 1), 1.4, 701, 3))
        for part, y0, y1, x0, x1 in (("up", 14.5, 3.6, 9.2, 8.6), ("jaw", -4.0, 3.6, 6.8, 7.2)): s.quad([np.array(p) * M for p in ((x0 - 1.4, y0, -33), (x0, y0, -18.5), (x1, y1, -18.5), (x1 - 1.4, y1 - (2.6 if part == "jaw" else 0), -33))], [(sd, 0, 0)] * 4, f, part, sd, 4, ao=.1)
    def flap(s, sd):
        """the peeled skin: one clean sheet stretched from its fold to the knot, edges drawn in by the pull, its own thickness at the rim, a round lip where it turns over"""
        def sheet(E, T_, ties, part, n, m, seed, tent):
            """E: the fold it hangs from. T_: the far edge, held at `ties` places and drawn back in between, like a hide on a frame"""
            c_ = lambda p, k: (lambda p, t: H.Pc(t, p)(np.linspace(0, t[-1], k + 1)) if len(p) > 2 else np.linspace(p[0], p[1], k + 1))(np.array(p, float), np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(p, float), axis=0), axis=1))])
            E, F_ = c_(E, n), c_(T_, n); E[1:-1, 0] += np.array([.6, -.4, .5, -.6, .4])[:n - 1]; w = np.linspace(0, 1, m + 1); held = np.min([np.abs(np.arange(n + 1) - k) for k in ties], 0); pull = np.where(held > 0, .17, 0); ww = w[None] * (1 - pull[:, None] * w[None] ** 2); zy = E[:, None] * (1 - ww[..., None]) + F_[:, None] * ww[..., None]; mid = zy.mean(0, keepdims=True); bow = np.abs(np.linspace(-1, 1, n + 1))[:, None, None] ** 2; bow = bow * np.linspace(.7, 1.45 if part == 'up' else 1.0, n + 1)[:, None, None]; zy = zy + (mid - zy) * .24 * bow * np.sin(np.pi * w ** .8)[None, :, None]
            ridge = np.where(held == 0, 1.0, .25)[:, None]; x0 = np.array(s.F[sd](zy[..., 0], zy[..., 1])) + .28 + tent * np.sin(np.pi * np.clip(w * .92 + .04, 0, 1))[None] * (.55 + .45 * ridge) * np.linspace(1.1, .45, n + 1)[:, None]; g = s.drape(sd, zy, np.zeros(zy.shape[:2]), .28); g[..., 0] = np.maximum(g[..., 0], x0) ; g[:, -1, 0] += .35 * (held == 0); K_ = [g[k, -1] for k in ties]
            def f(P, N, u, v_):
                q = P * (sd, 1, 1); c, h, wet = H.flayed(P, P[..., 1] * .12); c = mix(c, (226, 190, 158), np.full(u.shape, .22)); U = u * n; kd = np.min([np.abs(U - k) for k in ties], 0); ray = np.cos(np.clip(kd, 0, 1.5) / 1.5 * np.pi * 2.0 + .8 * fb(P, 3, 661 + seed, 2)) * sm(v_, .10, .8); fine = np.sin((U + .6 * fb(P, 3, 663, 2)) * 9 * (1.25 - .5 * v_)) * sm(v_, .15, .9); fold = .8 * ray + .45 * fine; h = .5 * h + 1.25 * fold; c = c * (1 + .19 * fold)[..., None]; c = mix(c, (110, 48, 38), sm(fold, -.55, -1.1) * .6)
                thin = sm(v_, .25, .75) * sm(kd, .3, 1.2); c = mix(c, (214, 112, 84), thin * .30); vs = np.maximum(sm(vein(P, 5.5, 667), .020, .004), .7 * sm(vein(P, 2.6, 669), .016, .003)); c = mix(c, (118, 26, 32), vs * .7); h = h + .35 * vs; e = np.minimum(np.minimum(u, 1 - u) * n * .5, (1 - v_) * m * .5); c = mix(c, (236, 224, 210), sm(e, .20, .06) * .85); c = mix(c, (128, 26, 26), sm(np.abs(e - .34), .16, .03) * .5)
                k = np.min([np.linalg.norm(q - p, axis=-1) for p in K_], 0); c = mix(c, (122, 24, 24), sm(k, 2.8, .7) * .65); c = mix(c, (24, 6, 6), sm(k, .62, .42) * .95); return H.crust(c, h, wet * .8, P, .36 * sm(k, 2.6, .4) + .16 * sm(v_, .12, 0), 31 + seed, .4)
            s.lay(g, sd, f, part)
            hide_ = lambda P, N, u, v_: (lambda c, h, w: (c * (1 - .3 * v_)[..., None], h, w))(*H.skin(P, s.v, np.full(u.shape, .35), 0 * u))
            deep = lambda e: np.stack((np.minimum(sx(e[:, 2], np.clip(e[:, 1], *((-13, 1.2) if part == 'jaw' else (-1, 24))), JAW if part == 'jaw' else UP) - .3, e[:, 0] - .3), e[:, 1], e[:, 2]), -1); s.skirts = getattr(s, 'skirts', []); s.skirts.append((sd, part, g[0], deep(g[0]))); s.lay(np.swapaxes(np.stack((g[0], deep(g[0])), 0), 0, 1), sd, hide_, part, res=8)
            for k in (n,): e = np.stack((g[k], g[k] - (.6, 0, 0)), 0); s.lay(np.swapaxes(e, 0, 1), sd, hide_, part, res=8)          # the thickness of the cut
            return g, K_
        up, ku = sheet([(float(H.foldz(y)) + .1, y) for y in (21.6, 18.5, 15, 11.5, 8.4, 6.0)], [(-3.6, 23.4), (-5.2, 19.8), (-8.4, 16.6)], (0, 3, 6), "up", 6, 5, 1, 2.3); lo, kl = sheet([(-20.6, .9), (-21.2, -3), (-20.8, -7.0), (-19.6, -10.4)], [(-5.4, .4), (-5.8, -3.6)], (0, 4), "jaw", 4, 4, 2, 1.7); s.tips = ku, kl
        def lip(E, out, fwd, part):
            """half a tube along the fold"""
            r_ = 1.0; a = np.radians([0, 55, 110, 165]); s.lips = getattr(s, 'lips', []) + [(sd, part, E, out, fwd)]; tp = np.interp(np.arange(len(E)), [0, 1, len(E) - 2, len(E) - 1], [.35 if part == 'jaw' else 1, 1, .7, .08]); g = np.array([[p + o * r_ * t_ * (math.cos(b) - 1) + f_ * r_ * t_ * math.sin(b) for b in a] for p, o, f_, t_ in zip(E, out, fwd, tp)]); w_ = g[:, -1].copy(); G_ = JAW if part == 'jaw' else UP; w_[:, 0] = np.where(np.abs(out[:, 0]) > .95, np.minimum(sx(w_[:, 2], np.clip(w_[:, 1], *((-13, 1.2) if part == 'jaw' else (-1, 22.5))), G_) - .4, w_[:, 0] - .2), w_[:, 0] - out[:, 0] * .8); w_[:, 1] -= np.where(np.abs(out[:, 0]) > .95, 0, out[:, 1] * .8); s.walls = getattr(s, 'walls', []); s.walls.append((sd, part, g[:, -1], w_)); wall = lambda P, N, u, v_: (lambda c, h, w: H.crust(c, h, w, P, .25 + 0 * u, 43, .3))(*H.raw(P, .12)); s.lay(np.stack((g[:, -1], w_), 1), sd, wall, part, res=6, ao=.35)
            def f(P, N, u, v_): c, h, w = H.skin(P, s.v, np.full(u.shape, .30), 0 * u); return H.crust(c, h, w, P, .55 * sm(v_, .62, 1.0) + .05, 41, .4)
            s.lay(g, sd, f, part)
        z_ = lambda y: float(H.foldz(y)); top = []; 
        for a in (3, 16, 30, 44): z = -24.3; R = ring(UP, z, np.array([math.radians(a)]))[0]; R2 = ring(UP, z, np.array([math.radians(a + 2)]))[0]; t = R2 - R; o = np.array((-t[1], t[0], 0)); o = -o if o[1] < 0 else o; top.append((R + o / np.linalg.norm(o) * .75, o / np.linalg.norm(o)))
        top = [t for t in top if t[0][1] > up[0, 0, 1] + .8]; E = np.array([t[0] for t in top] + list(up[:, 0])); O = np.array([t[1] for t in top] + [(1, 0, 0)] * len(up)); F_ = np.tile((0, 0, -1.), (len(E), 1)); lip(E, O, F_, "up"); lip(lo[:, 0], np.tile((1., 0, 0), (len(lo), 1)), np.tile((0, 0, -1.), (len(lo), 1)), "jaw")
    def strings(s, sd):
        M = np.array((sd, 1, 1.)); F = s.F[sd]; T, L = s.tips; kn, cr = s.kn, s.crown; P = [[T[0], cr], [T[1], (0, 20.2, -2.4), (7.6, 21.0, .2)], [T[2], (0, 16.4, -4.6), (9.4, 16.6, .3)], [kn, (11.4, 8, -.6), (9.2, 16.5, .4), cr], [L[0], kn], [L[1], (0, -1.6, -4.0), kn], [(0, 2.6, -18.6), (0, 1.9, -12), kn]]
        for k, l in enumerate(P):
            l = np.array([np.array(p, float) for p in l]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l[:, 1:], axis=0), axis=1))]; q = H.Pc(t, l)(np.linspace(0, t[-1], max(3, int(t[-1] / 2.0)))) if len(l) > 2 else np.linspace(l[0], l[-1], 4); f = np.array([float(F(np.array(p[2]), np.array(p[1]))) for p in q]); w = q[:, 0] * (l[:, 0].min() > .1 if k == 3 else 0); x = np.maximum(w, f + .55); x[0] = max(x[0], l[0, 0] + .3) if l[0, 0] else x[0]
            for _ in range(6): x[1:-1] = np.maximum(.3 * x[1:-1] + .35 * (x[:-2] + x[2:]), f[1:-1] + .5)
            s.now = 'cord' if k in (3, 6) else 'freecord'; s.free = getattr(s, 'free', []); s.free += [] if k in (3, 6) else [(sd, 'jaw' if k in (4, 5) else 'up', q)]; q[:, 0] = np.where(q[:, 1] > 21.5, np.maximum(q[:, 0], f + .3), x); s.rope(q * M, .36, "cord", "jaw" if k in (4, 5) else "up", sd, 5)
        t = np.linspace(0, 2 * np.pi, 8); s.now = 'knot'
        for c, r1, a in ((T[0] + (.5, 0, .3), .8, .5), (T[1] + (.5, 0, .3), .8, .9), (T[2] + (.5, 0, .3), 1.0, .2), (L[1] + (.5, 0, .3), .8, -.4), (np.array((float(F(np.array(-3.4), np.array(.6))) + .6, .4, -3.2)), 1.25, -.5), (cr + (.2, .5, .3), .9, 1.1)):
            ca, sa = math.cos(a), math.sin(a); lp = np.stack((.3 * np.sin(t), r1 * np.sin(t) * .62, r1 * np.cos(t)), -1); lp = np.stack((lp[:, 0], lp[:, 1] * ca - lp[:, 2] * sa, lp[:, 1] * sa + lp[:, 2] * ca), -1); s.rope((c + (.35, 0, .8) + lp) * M, .28, "cord", "up", sd, 4); s.rope((c + np.array(((0, -.5, 0), (.15, 0, 0), (0, .5, 0)))) * M, [.35, .75, .35], "cord", "up", sd, 5); s.rope((c + np.array(((.2, -.3, .2), (.35, -1.4, .5), (.2, -2.6, .7)))) * M, [.3, .27, .15], "cord", "up", sd, 4)
    def gullet(s):
        """what the four jaws open round: the end of the neck, flesh drawn together about a hole, the stump of the cord above it"""
        n = 16; th = np.arange(n + 1) / n * 2 * np.pi; R = ring(H.NECK, -3.2, th); c = np.array((0, .4, 1.2)); g = np.array([c + (R - c) * k + np.array((0, 0, 3.4 * (1 - k) ** 1.5)) for k in (.99, .72, .42, .03)])
        def f(P, N, u, v_):
            x, y = P[..., 0], P[..., 1]; a = np.arctan2(y - .4, x); r_ = np.hypot(x / 8.6, (y - .4) / np.where(y > .4, 21, 8)); Q = np.stack((np.cos(a) * 3, np.sin(a) * 3, r_ * 1.2), -1); fi = fb(Q, .34, 691, 3); fo = np.abs(np.sin(a * 9 + 2 * fb(P, 4, 693, 2))); c = ramp(H.MEAT_, .46 + .8 * (fi - .5) + .22 * (fo - .5)); c = mix(c, (206, 176, 150), sm(fb(Q, .7, 695, 2), .60, .72) * .45); th_ = sm(r_, .40, .16); lip = np.exp(-((r_ - .36) / .07) ** 2); c = mix(c, (176, 116, 104), lip * .75); c = mix(c, (8, 3, 4), th_ * .97)
            d = np.hypot(x, y - 13.2); c = mix(c, (24, 8, 9), sm(d, 2.3, 1.9)); c = mix(c, (232, 222, 200), sm(d, 1.35, 1.1)); c = mix(c, (168, 130, 116), sm(np.abs(d - .5), .2, .05) * .7); return c, .7 * fo * (1 - th_) + 1.0 * lip - 2 * th_ + .5 * (fi - .5), 1.3 + 0 * r_
        for i in range(3):
            for j in range(n): s.quad([g[i, j], g[i, j+1], g[i+1, j+1], g[i+1, j]], [(0, .2, -1)] * 4, f, "neck", 0, 6, ao=.05)
    def spikes(s):
        """the bones of the neck as teeth: where one side keeps the bone it stands out across the cut, and the other side has the hole for it"""
        import anatomy as A
        for num, kind, o in list(A.VERT):
            sd = 1 if num % 2 == 0 else -1; o = A.smooth(o, True, 6); c = o.mean(0); a = np.arctan2(o[:, 1] - c[1], o[:, 0] - c[0]); k = np.argsort(a); th = np.linspace(-np.pi, np.pi, 7); r_ = np.interp(th, a[k], np.hypot(*(o - c).T)[k], period=2 * np.pi); D = dict(body=7.8, spine=6.4, arch=4.0)[kind]; xs, ks = np.array([0, .24, .64, 1.0]), np.array([.95, .80, .50, .10]); g = np.array([[(-(x * D) + .03, c[1] + r_[j] * math.sin(th[j]) * k_ + (.9 if kind == "body" else -.5) * x ** 2, c[0] + r_[j] * math.cos(th[j]) * k_ + 2.6 * x ** 2) for j in range(7)] for x, k_ in zip(xs, ks)]); M = np.array((sd, 1, 1.))
            def f(P, N, u, v_, n=num, D=D):
                x = np.clip(np.abs(P[..., 0]) / D, 0, 1); B, h, w = H.bone(P, s.v); L_ = fb(P * (.12, 1, 1), .55, 671 + n, 3); t = ramp(H.TOOTH_, .78 + .5 * (L_ - .5) + .12 * x); k = sm(x + .25 * (fb(P, 1.2, 673, 2) - .5), .16, .34)[..., None]; c = B * (1 - k) + t * k; c = mix(c, (64, 30, 20), np.exp(-((x - .24) / .07) ** 2) * .5); c = mix(c, (120, 92, 60), sm(L_, .60, .74) * .45); bl = fb(P * (.25, 1, 1), 1.0, 675, 2) + .45 * sm(x, .45, 0); c = mix(c, (80, 24, 20), sm(bl, .74, .88) * .75); c = c * (.93 + .10 * sm(x, .1, .6))[..., None]; return c, h * (1 - k[..., 0]) + .5 * L_, .5 + .4 * k[..., 0]
            for i in range(3):
                for j in range(6): K = [g[i, j], g[i, j+1], g[i+1, j+1], g[i+1, j]]; n_ = [np.array((-.25, math.sin(th[q]), math.cos(th[q]))) for q in (j, j + 1, j + 1, j)]; s.quad([p * M for p in K], [p * M for p in n_], f, "neck", sd, 8, ao=.10 * (i == 0))
    def tooth(s, t, low, sd):
        long_ = t["s"] < 19; m = 5 if long_ and not t["row"] else 3; n = 9; M = np.array((sd, 1, 1.)); C = path(t["s"], low, n * 4 - 3); a, b = path(max(t["s"] - .5, .02), low, len(C)), path(t["s"] + .5, low, len(C)); side = b - a; side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; side -= T * (side * T).sum(1, keepdims=True); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9; nn = np.cross(side, T); cen = np.array((0, C[-1, 1], -48.)); nn *= np.sign((nn * (C - cen)).sum(1, keepdims=True)); w = np.linspace(0, 1, len(C))
        C = C + side * (t["bend"] * w ** 1.7)[:, None] + nn * (t["out"] * np.sin(np.pi * np.clip(w * .62 + .04, 0, 1)))[:, None]; e = np.interp(w * t["L"], np.linspace(0, 1, len(C)), np.arange(len(C))); at = lambda A, i: np.stack([np.interp(i, np.arange(len(A)), A[:, j]) for j in range(3)], -1)
        idx = e[np.round(np.linspace(0, len(C) - 1, m + 1)).astype(int)]; C, S, Nn = at(C, idx), at(side, idx), at(nn, idx); q = np.linspace(0, 1, m + 1); tw = (t["twist"] * q)[:, None]; S2 = S * np.cos(tw) + Nn * np.sin(tw); N2 = Nn * np.cos(tw) - S * np.sin(tw); cols = 2 if not t["row"] else 1; g = np.zeros((m + 1, cols + 1, 3)); W = t["w"]
        for j in range(cols + 1): u = 2 * j / cols - 1; g[:, j] = C + S2 * W * u - N2 * (.34 * W * abs(u) ** 1.3 if cols == 2 else 0)
        f = tooth_paint(t, low); Ng = lambda j: N2 + S2 * (.55 * (2 * j / cols - 1))
        for i in range(m):
            for j in range(cols):
                fr = lambda P, N, u, v_, i=i, j=j: f(P, N, (j + u) / cols, (i + v_) / m); A = [g[i, j], g[i, j+1], g[i+1, j+1], g[i+1, j]]; B = [Ng(j)[i], Ng(j+1)[i], Ng(j+1)[i+1], Ng(j)[i+1]]; s.quad([p * M for p in A], [p * M for p in B], fr, "jaw" if low else "up", sd, 8, ao=.05 + .20 * t["row"] + (.12 if i == 0 else 0)); q_ = s.q[-1]; 
    def liner(s, low, sd):
        """behind the teeth: gum gone dark, so no daylight shows between them; from inside, their backs"""
        S = np.linspace(.0, LEN - 1.5, 14); g = gum(S, low); M = np.array((sd, 1, 1.))
        def f(P, N, u, v_): n = fb(P, 1.3, 611, 3); r = np.abs(np.sin((P[..., 2] * .95 + np.abs(P[..., 0]) * .5) * .9)); c = ramp([(18, 7, 8), (46, 18, 17), (84, 42, 36), (120, 76, 60)], .34 + .8 * (n - .5) + .18 * r); return c, .8 * r + .4 * n, np.full(u.shape, 1.1)
        for i in range(len(S) - 1):
            for j in range(2): s.quad([g[i, j] * M, g[i+1, j] * M, g[i+1, j+1] * M, g[i, j+1] * M], [(sd, 0, -.3)] * 4, f, "jaw" if low else "up", sd, 5, ao=.25)
    def tongue(s):
        """two halves of one tongue, each with a flat inner side. Shut: at rest. Open: out between the teeth, the cut makes the fork. Split: slack, over the edge of each half jaw"""
        for sd in (1, -1):
            if s.mode == "shut": p = [(0, -1, -12), (0, 1.4, -24), (0, 1.2, -38), (0, .6, -50), (0, .2, -58)]; w = [4.6, 5, 4.4, 3.4, .8]
            elif s.mode in ("open", "four"):
                p = [(0, -1, -12), (0, 1.6, -24), (0, 1.8, -38), (.0, 2.2, -50), (.1, 3.2, -61), (.0, 3.9, -70), (.0, 3.2, -78), (.25, 1.2, -85), (1.2, -.6, -91), (3.0, .2, -97), (4.6, 3.4, -102), (4.4, 7.2, -104.5), (3.0, 9.6, -103)] if sd > 0 else [(0, -1, -12), (0, 1.6, -24), (0, 1.8, -38), (.0, 2.2, -50), (.1, 3.2, -61), (.0, 3.9, -70), (.0, 3.2, -78), (.25, 1.2, -85), (1.6, -1.4, -91), (4.4, -3.8, -96), (7.4, -4.0, -100.5), (9.6, -1.6, -103), (9.4, 1.4, -103.6)]
                w = [4.6, 5, 4.6, 3.9, 3.4, 3.0, 2.7, 2.35, 1.95, 1.55, 1.1, .7, .15]; wave = lambda z: 4.2 * math.sin((z + 58) / 5.2) * min(1, max(0, (-56 - z) / 16)); up_ = lambda z: 2.6 * math.sin((z + 60) / 4.4 + 1) * min(1, max(0, (-64 - z) / 14)); p = np.array(p, float); tt = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; ww = w; qq = np.linspace(0, tt[-1], 40); p = H.Pc(tt, p)(qq); w = list(np.interp(qq, tt, ww)); p = [(a + sd * wave(z), b + up_(z), z) for a, b, z in p]
            else:
                p = [(.4, -.8, -12), (.3, 1.6, -24), (.1, 2.2, -36), (-.6, 1.9, -45), (-1.9, .2, -51), (-2.9, -4.2, -54), (-3.2, -11, -55), (-3.1, -16, -55), (-3.3, -21, -55.4), (-3.0, -26, -55), (-2.7, -30.5, -54.6)]; k = math.tan(math.radians(12)); r = 1 if sd > 0 else .84; p = [(a, b * (r if b < 0 else 1), z + k * min(0, b + 2)) for a, b, z in p]; w = [4.2, 4.4, 4.2, 4.0, 3.7, 3.4, 3.1, 3.0, 2.8, 2.2, .3]
            p = np.array(p, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = {"shut": 7, "open": 34, "four": 34, "split": 18}[s.mode]; q = np.linspace(0, t[-1], n); C = H.Pc(t, p)(q); w = np.interp(q, t, w); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.tile((1., 0, 0), (n, 1)); X -= T * (X * T).sum(1, keepdims=True); X /= np.linalg.norm(X, axis=1, keepdims=True); Yv = np.cross(X, T); Yv *= np.sign((Yv * ((0, 1, -.6) if s.mode == "split" else (0, 1, 0))).sum(1, keepdims=True) + 1e-9); th = np.radians([-90, -48, 0, 48, 90]); hh = .60 if s.mode != "split" else .48; R = C[:, None] + X[:, None] * (np.cos(th)[None, :, None] * w[:, None, None]) + Yv[:, None] * (np.sin(th)[None, :, None] * w[:, None, None] * hh); Nr = X[:, None] * np.cos(th)[None, :, None] + Yv[:, None] * np.sin(th)[None, :, None]; M = np.array((sd, 1, 1.)); tot = t[-1]
            def f(P, N, u, v_, flat=False):
                n_ = fb(P, 2, 631, 3); pa = vn(P, .42, 633); c = ramp([(52, 30, 34), (92, 60, 62), (134, 100, 96), (178, 150, 138)], .50 + .7 * (n_ - .5) + .22 * N[..., 1]); c = mix(c, (92, 80, 104), sm(vein(P, 2.6, 635), .030, .004) * .6); c = mix(c, (136, 36, 40), sm(vein(P, 1.6, 637), .024, .004) * .4); tipd = np.linalg.norm(P * M - C[-1], axis=-1); c = mix(c, (74, 34, 44), sm(tipd, 16, 2) * .55); return c, .55 * pa + .4 * n_, np.full(n_.shape, 1.9)
            def fl(P, N, u, v_): a = (u - .5) * 2; fi = fb(P, .5, 641, 3); c = ramp([(92, 34, 32), (142, 76, 66), (186, 126, 108), (214, 172, 150)], .50 + .9 * (fi - .5) + .22 * np.cos(a * 9)); c = mix(c, (206, 176, 150), sm(np.abs(a), .74, .86) * .7); c = mix(c, (70, 14, 16), sm(np.abs(a), .16, .02) * .55); c, h, w_ = H.crust(c, .5 * fi, 1.4 + 0 * fi, P, np.full(fi.shape, .30), 71, .4); return c, h, w_
            for i in range(n - 1):
                for j in range(4): s.quad([R[i, j] * M, R[i, j+1] * M, R[i+1, j+1] * M, R[i+1, j] * M], [Nr[i, j] * M, Nr[i, j+1] * M, Nr[i+1, j+1] * M, Nr[i+1, j] * M], f, "jaw", sd, 7, ao=.06)
                s.quad([R[i, 0] * M, R[i, 4] * M, R[i+1, 4] * M, R[i+1, 0] * M], [-X[i] * M] * 4, fl, "jaw", sd, 8, ao=.05)
    def cut(s):
        import anatomy as A
        def prof(low): p = path(.12, low, 14)[:, 1:][:, ::-1]; w = np.interp(np.linspace(0, 1, 14), [0, .3, .7, 1], [2.4, 3.0, 2.6, .7]) * (.8 if low else 1); return p, w
        s.canvas = {}
        for S, part, z0, z1 in (({1: A.upper(prof(0), 0), -1: A.upper(prof(0), 1)}, "up", -76, 40), (dict.fromkeys((1, -1), A.lower(prof(1))), "jaw", -76, -4)):
            zz = np.linspace(z0, z1, int((z1 - z0) / 4) + 1)
            for sd in (1, -1):
                f = lambda P, N, u, v_, S=S[sd]: A.sample(S, P[..., 2], P[..., 1])
                s.now = "cut_" + part
                for a, b in zip(zz[:-1], zz[1:]):
                    if s.mode == "four" and a >= 0: continue
                    s.quad([(sd * .05, -16, a), (sd * .05, 28, a), (sd * .05, 28, b), (sd * .05, -16, b)], [(-sd, 0, 0)] * 4, f, part, sd, 11, ao=0, sss=.35)
        s.now = "spike"
        if s.mode != "four": s.spikes()
def label(d, p, t, k=22): d.text((p[0] + 20, p[1] + 14), t, font=FT(k), fill=(206, 200, 188))
def page(a, o, b, file, title, sub):
    im = Image.new("RGB", (1200, 100 + 600 + 4 + 700 + 4 + 760), (14, 17, 17)); d = ImageDraw.Draw(im); d.text((24, 14), title, font=FT(44), fill=(236, 226, 214)); d.text((26, 66), sub, font=FT(20), fill=(170, 164, 154))
    for m, p, t in ((H.shot(a, 1200, 600, 90, 5, 10.0, (0, 6, -28)), (0, 100), "side, mouth shut"), (H.shot(a, 598, 700, 180, 2, 14.6, (3, 6, -30)), (0, 704), "front, stapled shut"), (H.shot(o, 598, 700, 132, 8, 5.9, (0, -2, -63), jaw=19), (602, 704), "phase 1: the forked tongue"), (H.shot(b, 1200, 760, 180, 16, 8.0, (3, -2, -20), 3.0, 17, 12, pv=44), (0, 1408), "phase 2: the bones of the neck are a second mouth")): im.paste(m, p); label(d, p, t)
    im.save(HERE / "pictures" / file, quality=93)
def four(turn=30, lift=16, drop=30):
    """four quarters of a head about one throat: right and left, up and down"""
    p = np.array((0, 3., 1.0))
    def mv(q, K):
        if q.part == "neck" or not q.side: return K
        return (K - p) @ H.rot(0, lift if q.part == "up" else -drop).T @ H.rot(-q.side * turn, 0).T + p + (q.side * .6, 0, 0)
    return mv
def fourpage(f, file, title, small=None):
    im = Image.new("RGB", (1200, 90 + 1000 + 4 + 720), (14, 17, 17)); d = ImageDraw.Draw(im); d.text((24, 10), title, font=FT(40), fill=(236, 226, 214)); d.text((26, 58), "the head cracked open, the neck still whole: four jaws round one throat, both ends of the tongue alive", font=FT(19), fill=(170, 164, 154))
    for m, p, t in ((H.shot(f, 1200, 1000, 180, 2, 7.7, (1, -6, -30), mv=four()), (0, 90), "from the front"), (H.shot(f, 598, 720, 138, 8, 4.9, (0, -4, -38), mv=four()), (0, 1094), "three quarters"), (H.shot(f, 598, 720, 180, 2, 7.6, (2, 5, -30), mv=four(7, 2, 6)), (602, 1094), "beginning to crack")): im.paste(m, p); label(d, p, t)
    im.save(HERE / "pictures" / file, quality=93)
def pictures():
    fourpage(Grin("four").bake(), "grin_fourway.jpg", "Phase 1, second half: the four-way mouth"); a, o, b = Grin("shut").bake(), Grin("open").bake(), Grin("split").bake(); page(a, o, b, "grin_look.jpg", "THE GRIN, round five", "the skin closed against the head, nothing left hanging in the air")
    n = H.shot(b, 1900, 1160, 90, 2, 15.4, (0, 1, -20), jaw=10, only=H.INNER); label(ImageDraw.Draw(n), (0, 0), "the inside of one half", 30); n.save(HERE / "pictures/grin_inside.jpg", quality=93); k = H.shot(a, 1300, 900, 108, 6, 25, (8, 7, -14)); k.save(HERE / "pictures/grin_skin.jpg", quality=93); z = H.shot(b, 1300, 900, 180, 50, 19, (0, 6, 17), 6.4, 4, 12, pv=44); label(ImageDraw.Draw(z), (0, 0), "the neck from above, opening: where one side has a bone, the other has its hole", 24); z.save(HERE / "pictures/grin_neck.jpg", quality=93); print("faces", len(a.q), len(o.q), len(b.q)); return a, o, b
if __name__ == "__main__": pictures()
