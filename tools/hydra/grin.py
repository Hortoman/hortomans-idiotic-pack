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
def dentition(low, sd):
    """the teeth of one side: middle, half width, sideways bend, twist, how far out, length, row, own number"""
    g = np.random.default_rng(40 + 7 * low + 3 * (sd > 0)); out = []; s = .12; i = 0
    while s < LEN - 1.4:
        w = np.interp(s, [0, 12, 20, 36, LEN], [4.7, 4.3, 3.9, 3.3, 2.4] if not low else [3.6, 3.6, 3.6, 3.2, 2.4]) * g.uniform(.82, 1.18); out.append(dict(s=s + w / 2, w=w * .56, bend=g.uniform(-1.4, 1.4) * (i > 0) + .25 * (i > 0), twist=g.uniform(-.34, .34) * (i > 0), out=g.uniform(-.15, .75) * (i > 0) + .35, L=g.uniform(.88, 1.05) if i else 1.0, row=0, n=i + 20 * low + 50 * (sd > 0))); s += w * g.uniform(.93, 1.02); i += 1
    s = 2.6
    while s < LEN - 3: w = g.uniform(2.2, 3.4); out.append(dict(s=s + w / 2, w=w * .55, bend=g.uniform(-2.4, 2.4), twist=g.uniform(-.5, .5), out=-.95 + g.uniform(-.2, .2), L=g.uniform(.62, .9), row=1, n=i + 20 * low + 50 * (sd > 0))); s += w * g.uniform(1.1, 1.9); i += 1
    return out
def tooth_paint(t, low):
    N_ = t["n"]; g = np.random.default_rng(900 + N_); tone = g.uniform(-.13, .09) - .20 * t["row"]; slant = g.uniform(-.07, .07); ph = g.uniform(0, 9); chip = g.uniform(-.8, .8) if g.random() < .45 else 9
    def f(P, N, u, v_):
        U = u * 2 - 1; W = np.interp(v_, [0, .10, .22, .45, .75, .93, 1], [.44, .52, .66, .90, 1.0, .95, .86]); x = U / W; end = 1 - .012 - slant * U - .05 * np.exp(-((U - chip) / .22) ** 2) - .035 * np.abs(U) ** 3; ed = np.minimum(1 - np.abs(x), (end - v_) * 5); Lm = v_ * 14; Q = np.stack((U * t["w"] * .9, Lm * .10, 0 * U + N_ * 7.3), -1); line = fb(Q, .5, 183, 3); band = fb(np.stack((U * .5, Lm, 0 * U + N_ * 5.1), -1), 1.6, 187, 3)
        crown = sm(v_ + .05 * np.cos(U * 2.4) + .03 * (band - .5), .20, .30); base = ramp(H.TOOTH_, .80 + tone + .30 * (line - .5) + .30 * (band - .5) + .10 * v_); root = ramp([(48, 30, 20), (98, 66, 42), (146, 108, 70), (178, 142, 100)], .50 + tone + .8 * (line - .5) + .5 * (band - .5)); c = root * (1 - crown[..., None]) + base * crown[..., None]; c = mix(c, (58, 32, 22), np.exp(-((v_ - .25 + .05 * np.cos(U * 2.4)) / .030) ** 2) * .55); c = mix(c, (112, 80, 42), sm(line, .58, .74) * .45); c = mix(c, (100, 72, 40), sm(np.abs(x), .62, 1) * .55)
        rid = np.sin(Lm * 4.6 + 2 * line + ph) * sm(band, .40, .60) * crown; c = c * (1 + .045 * rid)[..., None]; cr = sm(np.abs(line - .5), .012, .001) * sm(band, .46, .60); c = mix(c, (52, 36, 24), cr * .6); c = mix(c, (244, 240, 222), sm(v_, end - .09, end - .02) * .45); c = mix(c, (72, 46, 28), sm(v_, end - .03, end) * .55); bl = fb(P * (1, .25, 1), 1.0, 199, 2) + .62 * sm(v_, .42, .0) - .10; c = mix(c, (74, 26, 20), sm(bl, .60, .76) * .72); c = mix(c, (24, 8, 8), sm(v_, .12, .0) * .85)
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
    def __init__(s, mode):
        s.mode = mode; s.sec = None; super().__init__("G", mode == "split")
        for low in (0, 1):
            for sd in (1, -1): (s.corner(sd) if low else None); s.liner(low, sd); [s.tooth(t, low, sd) for t in dentition(low, sd)]
    def tooth(s, t, low, sd):
        long_ = t["s"] < 19; m = 5 if long_ and not t["row"] else 3; n = 9; M = np.array((sd, 1, 1.)); C = path(t["s"], low, n * 4 - 3); a, b = path(max(t["s"] - .5, .02), low, len(C)), path(t["s"] + .5, low, len(C)); side = b - a; side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; side -= T * (side * T).sum(1, keepdims=True); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9; nn = np.cross(side, T); cen = np.array((0, C[-1, 1], -48.)); nn *= np.sign((nn * (C - cen)).sum(1, keepdims=True)); w = np.linspace(0, 1, len(C))
        C = C + side * (t["bend"] * w ** 1.7)[:, None] + nn * (t["out"] * np.sin(np.pi * np.clip(w * .62 + .04, 0, 1)))[:, None]; e = np.interp(w * t["L"], np.linspace(0, 1, len(C)), np.arange(len(C))); at = lambda A, i: np.stack([np.interp(i, np.arange(len(A)), A[:, j]) for j in range(3)], -1)
        idx = e[np.round(np.linspace(0, len(C) - 1, m + 1)).astype(int)]; C, S, Nn = at(C, idx), at(side, idx), at(nn, idx); q = np.linspace(0, 1, m + 1); tw = (t["twist"] * q)[:, None]; S2 = S * np.cos(tw) + Nn * np.sin(tw); N2 = Nn * np.cos(tw) - S * np.sin(tw); cols = 2 if not t["row"] else 1; g = np.zeros((m + 1, cols + 1, 3)); W = t["w"]
        for j in range(cols + 1): u = 2 * j / cols - 1; g[:, j] = C + S2 * W * u - N2 * (.34 * W * abs(u) ** 1.3 if cols == 2 else 0)
        f = tooth_paint(t, low); Ng = lambda j: N2 + S2 * (.55 * (2 * j / cols - 1))
        for i in range(m):
            for j in range(cols):
                fr = lambda P, N, u, v_, i=i, j=j: f(P, N, (j + u) / cols, (i + v_) / m); A = [g[i, j], g[i, j+1], g[i+1, j+1], g[i+1, j]]; B = [Ng(j)[i], Ng(j+1)[i], Ng(j+1)[i+1], Ng(j)[i+1]]; s.quad([p * M for p in A], [p * M for p in B], fr, "jaw" if low else "up", sd, 8, ao=.05 + .20 * t["row"] + (.12 if i == 0 else 0)); q_ = s.q[-1]; 
    def corner(s, sd):
        """what is left of the cheek: a few cords of flesh from jaw to jaw, slack or torn when it opens"""
        M = np.array((sd, 1, 1.)); g = np.random.default_rng(77 + sd)
        for i in range(6):
            z = -23.6 + 1.15 * i; top = np.array((float(sx(z, 12.5)) + .7, 14.2 - .6 * i, z)); low_ = np.array((float(sx(z, -2.2, JAW)) + .8, -3.4 + .4 * i, z + .6)); m = (top + low_) / 2 + (1.0 + .5 * g.random(), g.uniform(-1, 1), g.uniform(-1, 1)); q = [top, (top * 2 + m) / 3 + (.3, 0, 0), m, (low_ * 2 + m) / 3, low_]; r_ = [1.0, .55, .34, .5, .95]
            if s.mode == "shut": s.rope(np.array(q) * M, r_, "flesh", "up", sd, 4)
            else: s.rope(np.array(q[:3] + [m + (0, -1.6 - 2 * g.random(), .3)]) * M, [1.0, .55, .34, .12], "flesh", "up", sd, 4); s.rope(np.array([low_, q[3], m * .6 + low_ * .4 + (.4, .3, .5)]) * M, [.95, .5, .12], "flesh", "jaw", sd, 4)
    def liner(s, low, sd):
        """behind the teeth: gum gone dark, so no daylight shows between them; from inside, their backs"""
        S = np.linspace(.0, LEN - .5, 12); V_ = [0, 4, 8]; g = np.array([[path(a, low)[j] for j in V_] for a in S]); g = g * (.86, 1, 1) + np.array((0, 0, 1.3)); g[:, 2, 1] += .9 if not low else -.9; g[0, :, 0] = .05; M = np.array((sd, 1, 1.))
        def f(P, N, u, v_): n = fb(P, 1.3, 611, 3); r = np.abs(np.sin((P[..., 2] * .95 + np.abs(P[..., 0]) * .5) * .9)); c = ramp([(18, 7, 8), (46, 18, 17), (84, 42, 36), (120, 76, 60)], .34 + .8 * (n - .5) + .18 * r); return c, .8 * r + .4 * n, np.full(u.shape, 1.1)
        for i in range(len(S) - 1):
            for j in range(2): s.quad([g[i, j] * M, g[i+1, j] * M, g[i+1, j+1] * M, g[i, j+1] * M], [(sd, 0, -.3)] * 4, f, "jaw" if low else "up", sd, 5, ao=.25)
    def tongue(s):
        """two halves of one tongue, each with a flat inner side. Shut: at rest. Open: out between the teeth, the cut makes the fork. Split: slack, over the edge of each half jaw"""
        for sd in (1, -1):
            if s.mode == "shut": p = [(0, -1, -12), (0, 1.4, -24), (0, 1.2, -38), (0, .6, -50), (0, .2, -58)]; w = [4.6, 5, 4.4, 3.4, .8]
            elif s.mode == "open":
                p = [(0, -1, -12), (0, 1.6, -24), (0, 1.8, -38), (.0, 2.2, -50), (.1, 3.2, -61), (.0, 3.9, -70), (.0, 3.2, -78), (.25, 1.2, -85), (1.2, -.6, -91), (3.0, .2, -97), (4.6, 3.4, -102), (4.4, 7.2, -104.5), (3.0, 9.6, -103)] if sd > 0 else [(0, -1, -12), (0, 1.6, -24), (0, 1.8, -38), (.0, 2.2, -50), (.1, 3.2, -61), (.0, 3.9, -70), (.0, 3.2, -78), (.25, 1.2, -85), (1.6, -1.4, -91), (4.4, -3.8, -96), (7.4, -4.0, -100.5), (9.6, -1.6, -103), (9.4, 1.4, -103.6)]
                w = [4.6, 5, 4.6, 3.9, 3.4, 3.0, 2.7, 2.35, 1.95, 1.55, 1.1, .7, .15]; wave = lambda z: 4.2 * math.sin((z + 58) / 5.2) * min(1, max(0, (-56 - z) / 16)); up_ = lambda z: 2.6 * math.sin((z + 60) / 4.4 + 1) * min(1, max(0, (-64 - z) / 14)); p = np.array(p, float); tt = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; ww = w; qq = np.linspace(0, tt[-1], 40); p = H.Pc(tt, p)(qq); w = list(np.interp(qq, tt, ww)); p = [(a + sd * wave(z), b + up_(z), z) for a, b, z in p]
            else:
                p = [(.4, -.8, -12), (.3, 1.6, -24), (.1, 2.2, -36), (-.6, 1.9, -45), (-1.9, .2, -51), (-2.9, -4.2, -54), (-3.2, -11, -55), (-3.1, -16, -55), (-3.3, -21, -55.4), (-3.0, -26, -55), (-2.7, -30.5, -54.6)]; k = math.tan(math.radians(12)); r = 1 if sd > 0 else .84; p = [(a, b * (r if b < 0 else 1), z + k * min(0, b + 2)) for a, b, z in p]; w = [4.2, 4.4, 4.2, 4.0, 3.7, 3.4, 3.1, 3.0, 2.8, 2.2, .3]
            p = np.array(p, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = {"shut": 7, "open": 34, "split": 18}[s.mode]; q = np.linspace(0, t[-1], n); C = H.Pc(t, p)(q); w = np.interp(q, t, w); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.tile((1., 0, 0), (n, 1)); X -= T * (X * T).sum(1, keepdims=True); X /= np.linalg.norm(X, axis=1, keepdims=True); Yv = np.cross(X, T); Yv *= np.sign((Yv * ((0, 1, -.6) if s.mode == "split" else (0, 1, 0))).sum(1, keepdims=True) + 1e-9); th = np.radians([-90, -48, 0, 48, 90]); hh = .60 if s.mode != "split" else .48; R = C[:, None] + X[:, None] * (np.cos(th)[None, :, None] * w[:, None, None]) + Yv[:, None] * (np.sin(th)[None, :, None] * w[:, None, None] * hh); Nr = X[:, None] * np.cos(th)[None, :, None] + Yv[:, None] * np.sin(th)[None, :, None]; M = np.array((sd, 1, 1.)); tot = t[-1]
            def f(P, N, u, v_, flat=False):
                n_ = fb(P, 2, 631, 3); pa = vn(P, .42, 633); c = ramp([(52, 30, 34), (92, 60, 62), (134, 100, 96), (178, 150, 138)], .50 + .7 * (n_ - .5) + .22 * N[..., 1]); c = mix(c, (92, 80, 104), sm(vein(P, 2.6, 635), .030, .004) * .6); c = mix(c, (136, 36, 40), sm(vein(P, 1.6, 637), .024, .004) * .4); tipd = np.linalg.norm(P * M - C[-1], axis=-1); c = mix(c, (74, 34, 44), sm(tipd, 16, 2) * .55); return c, .55 * pa + .4 * n_, np.full(n_.shape, 1.9)
            def fl(P, N, u, v_): a = (u - .5) * 2; fi = fb(P, .5, 641, 3); c = ramp([(92, 34, 32), (142, 76, 66), (186, 126, 108), (214, 172, 150)], .50 + .9 * (fi - .5) + .22 * np.cos(a * 9)); c = mix(c, (206, 176, 150), sm(np.abs(a), .74, .86) * .7); c = mix(c, (70, 14, 16), sm(np.abs(a), .16, .02) * .55); c, h, w_ = H.crust(c, .5 * fi, 1.4 + 0 * fi, P, np.full(fi.shape, .30), 71, .4); return c, h, w_
            for i in range(n - 1):
                for j in range(4): s.quad([R[i, j] * M, R[i, j+1] * M, R[i+1, j+1] * M, R[i+1, j] * M], [Nr[i, j] * M, Nr[i, j+1] * M, Nr[i+1, j+1] * M, Nr[i+1, j] * M], f, "jaw", sd, 7, ao=.06)
                s.quad([R[i, 0] * M, R[i, 4] * M, R[i+1, 4] * M, R[i+1, 0] * M], [-X[i] * M] * 4, fl, "jaw", sd, 8, ao=.05)
    def cut(s):
        import anatomy as A
        def prof(low): p = path(.12, low, 14)[:, 1:][:, ::-1]; w = np.interp(np.linspace(0, 1, 14), [0, .3, .7, 1], [2.4, 3.0, 2.6, .7]) * (.8 if low else 1); return p, w
        for S, part, z0, z1 in ((A.upper(prof(0)), "up", -76, 40), (A.lower(prof(1)), "jaw", -76, -4)):
            zz = np.linspace(z0, z1, int((z1 - z0) / 4) + 1)
            for sd in (1, -1):
                f = lambda P, N, u, v_, S=S: A.sample(S, P[..., 2], P[..., 1])
                for a, b in zip(zz[:-1], zz[1:]): s.quad([(sd * .05, -16, a), (sd * .05, 28, a), (sd * .05, 28, b), (sd * .05, -16, b)], [(-sd, 0, 0)] * 4, f, part, sd, 11, ao=0, sss=.35)
def label(d, p, t, k=22): d.text((p[0] + 20, p[1] + 14), t, font=FT(k), fill=(206, 200, 188))
def pictures():
    a, o, b = Grin("shut").bake(), Grin("open").bake(), Grin("split").bake(); (HERE / "pictures").mkdir(exist_ok=True); im = Image.new("RGB", (1200, 100 + 600 + 4 + 700 + 4 + 720), (14, 17, 17)); d = ImageDraw.Draw(im); d.text((24, 14), "THE GRIN, round two", font=FT(44), fill=(236, 226, 214)); d.text((26, 66), "every tooth its own curved plate, rooted in shrunken bone; the whole face born crooked", font=FT(20), fill=(170, 164, 154))
    for m, p, t in ((H.shot(a, 1200, 600, 90, 5, 10.0, (0, 6, -28)), (0, 100), "side, mouth shut"), (H.shot(a, 598, 700, 180, 2, 14.6, (3, 6, -30)), (0, 704), "front, stapled shut"), (H.shot(o, 598, 700, 132, 8, 5.9, (0, -2, -63), jaw=19), (602, 704), "phase 1: the forked tongue"), (H.shot(b, 1200, 720, 180, 2, 9.0, (3, -6, -30), 3.4, 21, 12), (0, 1408), "phase 2: split, tongues slack")): im.paste(m, p); label(d, p, t)
    im.save(HERE / "pictures/grin_look.jpg", quality=93); n = H.shot(b, 1900, 1160, 90, 2, 15.4, (0, 1, -20), jaw=10, only=H.INNER); label(ImageDraw.Draw(n), (0, 0), "the inside of one half", 30); n.save(HERE / "pictures/grin_inside.jpg", quality=93); print("faces", len(a.q), len(o.q), len(b.q), "texels", sum(q.tex.shape[0] * q.tex.shape[1] for q in b.q))
if __name__ == "__main__": pictures()
