"""Ares, War Engine: phase 1, under iron (T64). Fifth armour, his word of 2027-01-01, 04:40: snug, the neck protected, heavy cast iron like the caps on the stumps, the wrists and the blades; heavy and angular like power armour and the great fighting machines of cartoons; grey, cold.
How: below lies his own outline as a tight black suit (the same one hide, few faces). On the surface of the sculpt stand plates: thick castings of FEW flat faces, their corners worked out on the sculpt itself, so they are snug by themselves. Each hangs on one bone; what lies on a jaw moves with that jaw.
    python3 moves.py armour [write]"""
import naked
from naked import *
from types import SimpleNamespace as NS
COLD = hx("07080a", "13161a", "262b31", "414850", "656e76", "98a2a8", "dbe1e4")
def suit_at(P, N, e, o):
    """between the plates: black hide of ribs that run across the limb, oil on it"""
    G0, _ = grain(P); n = fb(P, 4, 651, 2) - .5; t = np.mod(G0[..., 1] / 1.5 + .25 * n, 1); rb = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)); c = ramp(COLD, .15 + .10 * (rb - .5) + .10 * n - .10 * np.asarray(o)); return c, .5 * rb, .45 + 0 * n
def suit(*a, **k): return soft(paint_(lambda q: suit_at(q.P, q.N, 0., .1), 3., .3))
RUST = hx("1c100c", "3a2018", "643522", "8e4d2a", "b2693a", "cf9058")
def rusted(c, h, P, amount=1.):
    """rust as it grows on thick steel: first a brown film in large clouds, in it orange that is alive, in that dark scale that lifts; and it runs down. All from the place alone, so it goes over every edge of a block without a break"""
    big = .62 * fb(P, 9.5, 711, 4) + .38 * fb(P, 3.0, 721, 4); film = sm(big, .47, .70) * amount; live = sm(fb(P, 2.2, 713, 4) + .30 * film, .68, .88) * film; scale = sm(fb(P, 1.2, 715, 3) + .25 * live, .70, .84) * film; run = sm(fb(P * (1.1, .12, 1.1), .8, 717, 2) + .22 * sm(fb(P + (0, 2.4, 0), 6, 711, 3), .46, .62), .60, .80); g = fb(P, .7, 719, 2) - .5
    c = c * (1 - film[..., None] * np.array((.02, .18, .30))); c = mix(c, ramp(RUST, .36 + .40 * g), film * .34); c = mix(c, ramp(RUST, .54 + .5 * g), live * .46); c = mix(c, ramp(RUST, .14 + .4 * g), scale * .42); c = mix(c, (72, 46, 35), run * .34 * amount); return c, h + .10 * live + .06 * g * film - .08 * scale, film * .6 + live * .4
def cast(tone=.50, kind="top", bolts=False, groove=False, web=False, solid=True):
    """a block of steel, rolled and cast thick, gone rusty (his word, 2027-01-01, 06:22: "like every piece is a single solid block of steel"). Nothing in it follows the faces: no outline, no groove, unless asked for; flat faces stay flat and only the light tells them apart"""
    tone_ = tone
    def f(q):
        P = q.P; tone = tone_ - (.11 if LOOK[0] == 3 else 0); cloud, mid = fb(P, 14, 661, 2) - .5, fb(P, 3.6, 663, 3) - .5; fine = fb(P * (1, .55, 1), .8, 665, 2) - .5; up = q.N[..., 1]; d = np.minimum(np.minimum(q.u, 1 - q.u) * q.W, np.minimum(q.v, 1 - q.v) * q.L)
        _ = hollow(q, (.42, .5), (.34, .5)) if kind == "top" else q; c = ramp(COLD, tone + .05 + .16 * cloud + .09 * mid + .045 * fine + .04 * up + .05 * (vn(P, 1.9, 731) - .5) - (.06 if kind == "side" else 0)); h = .07 * mid + .05 * fine; dent = sm(vn(P, 2.4, 667), .72, .90); h = h - .30 * dent; c, h, ru = rusted(c, h, P) if LOOK[0] != 3 else oxide(c, h, P, .50 if kind == "side" else .40, q)
        if groove:                                                          # a groove follows the rim: the plate was cast in two thicknesses
            g = sm(np.abs(d - 1.15), .17, .05); g2 = sm(np.abs(d - 1.42), .14, .03); c = c * (1 - .62 * g[..., None]); c = mix(c, (150, 158, 164), g2 * .28); h = h - .45 * g
            if bolts:
                a, b = np.abs((q.u - .5) * q.W), np.abs((q.v - .5) * q.L); k = np.hypot(a - (q.W / 2 - 2.0), b - (q.L / 2 - 2.0)); c = mix(c, (18, 20, 23), sm(np.abs(k - .50), .16, .04) * .8); c = mix(c, (128, 136, 142), sm(k, .42, .25) * .45); h = h + .4 * sm(k, .46, .30)
        if web:                                                                                            # a girder: thick rims, the web between them sunk, with round holes to save weight
            long_ = q.L >= q.W; a, b = (q.v * q.L, (q.u - .5) * q.W) if long_ else (q.u * q.W, (q.v - .5) * q.L); wd = min(q.W, q.L); rim = .22 * wd; k = sm(np.minimum(wd / 2 - np.abs(b), np.minimum(a, max(q.W, q.L) - a)), rim, rim + .22); c = c * (1 - .50 * k)[..., None]; h = h - .5 * k; st_ = max(wd * .95, 2.2); n_ = max(1, int((max(q.W, q.L) - wd * .4) // st_)); x = (a - max(q.W, q.L) / 2) / st_ + (n_ % 2) * .5; i = np.floor(x); ho = np.hypot((x - i - .5) * st_, b) - wd * .20; inside = np.abs(i + .5 - (n_ % 2) * .5) < n_ / 2; c = mix(c, (9, 10, 12), sm(ho, .10, -.06) * inside * .95); c = mix(c, (150, 158, 164), sm(np.abs(ho - .16), .13, .02) * inside * .5)
        sc = sm(vein(P * (1, .22, 1), 3.4, 677), .012, .003) * sm(fb(P, 6, 679, 2), .52, .64) * (1 - ru); c = mix(c, (150, 158, 163), sc * .30)
        if not solid: c = mix(c, (150, 156, 160), sm(d + .5 * mid, .30, .05) * .30 * (1 - ru))
        if kind == "top":          # hollow as well, and its rim has seen use
            nick = sm(vn(P, 1.1, 733), .66, .86); wr = sm(d - .25 * nick - .2 * mid, .42, .05) * sm(np.minimum(q.W, q.L), 2., 3.5); c = mix(c, (160, 168, 175), wr * (.50 - .3 * nick)); k_ = sm(d, 1.0, min(4.5, .42 * min(float(np.max(q.W)), float(np.max(q.L))) + .2)); c = c * (1 - .16 * k_)[..., None]; h = h + .2 * wr
        return c, h - .05 * sc, .42 * (1 - ru) + .05
    p = paint_(f, 5., .2, .1); p.raw_look = f; return p
def hollow(q, du, dv):
    """bends the light inwards: a flat face then reads as beaten hollow. du, dv: how strongly across and along, each with the place of its deepest line (0 to 1)"""
    P = q.P; u = P[-1, 0] - P[0, 0] if P.shape[0] > 1 else V(1, 0, 0); v = P[0, -1] - P[0, 0] if P.shape[1] > 1 else V(0, 1, 0); u, v = u / (np.linalg.norm(u) + 1e-9), v / (np.linalg.norm(v) + 1e-9); N = q.N + u * ((du[1] - q.u) * du[0])[..., None] + v * ((dv[1] - q.v) * dv[0])[..., None]; q.N = N / np.linalg.norm(N, axis=-1, keepdims=True); return q
LOOK = [3]          # which way the steel is beaten (his word, 2027-01-01, 15:47: three versions): 1 deep folds, 2 swept and flared, 3 black, few keels with a real hollow between
def forged(tone=.50, ridge=0, tip=None):
    """steel beaten hollow between a sharp ridge and a deep fold (his word, 2027-01-01, 11:04: "less flat planes and more like concave angular shapes, and a bit more advanced texture"). ridge: 0 the sharp side lies at u = 0, 1 at u = 1. tip: the end of the piece (v) that stands free and gets its edge from use"""
    lk = LOOK[0]; tone = tone + (0, .01, .05, -.17)[lk]; ru_, soot, lit, dv = ((1., .62, .82, .25), (.9, .80, .95, .25), (1.15, .50, .80, .95), (.45, .45, 1.15, .45))[lk]
    def f(q):
        r = (q.u if ridge == 0 else 1 - q.u) if ridge != 2 else .80 + .16 * (1 - np.abs(2 * q.u - 1)); W, L = max(q.W, .1), max(q.L, .1); a = r * W; P = q.P; hollow(q, (.95, 1. if ridge == 0 else 0. if ridge == 1 else .5), (dv, .5)); big, mid = fb(P, 13, 661, 2) - .5, fb(P, 3.4, 663, 3) - .5; fine = fb(P * (1, .5, 1), .8, 665, 2) - .5
        ham = vn(P, 1.9, 731) - .5; c = ramp(COLD, tone - .05 + .15 * big + .10 * mid + .05 * fine + .07 * ham + (.13, .24, .20, .22)[lk] * (1 - r) ** 2 - (.16, .27, .20, .14)[lk] * sm(r, .45, 1.)); h = .10 * ham + .05 * fine + .05 * mid; c, h, ru = rusted(c, h, P, (.30 + .75 * r) * ru_) if lk != 3 else oxide(c, h, P, sm(r + .25 * mid, .30, 1.) * .95, q)
        deep = sm(r + .18 * mid, .78, 1.02); c = mix(c, (13, 13, 15), deep * soot * (.55 if lk == 3 else 1)); c = mix(c, ramp(RUST, .30 + .5 * (fine + .5)), sm(r + .30 * mid, .62, .90) * (1 - deep) * (.30 if lk != 3 else 0))          # soot and rust lie where nothing rubs
        for at, w_ in ((min(1.5, .34 * W), .16), (min(2.15, .46 * W), .10)): g = sm(np.abs(a - at - .12 * mid), w_, .03) * sm(W, 3.0, 4.2); c = c * (1 - .55 * g)[..., None]; c = mix(c, (150, 158, 165), sm(np.abs(a - at + w_ * 1.5), w_, .03) * sm(W, 3.0, 4.2) * .20); h = h - .30 * g          # two lines cut along the ridge
        nick = sm(vn(P, 1.1, 733), .66, .86); wear = sm(a - .30 * nick - .22 * mid, .62, .06); c = mix(c, (176, 184, 191), np.clip(wear * (.82 - .5 * nick) * lit, 0, 1)); c = mix(c, (122, 108, 120), sm(a, 1.5, .5) * (1 - wear) * .16); h = h + .35 * wear - .4 * nick * sm(a, .9, .1)          # the ridge: bright, chipped, and blue-brown from the fire beside it
        if tip is not None: e = (np.abs(q.v - tip)) * L; t_ = sm(e - .25 * nick, .55, .05); c = mix(c, (158, 166, 173), t_ * .70); g = sm(np.abs(e - 1.1), .15, .03) * sm(L, 3.5, 5.); c = c * (1 - .5 * g)[..., None]; h = h + .3 * t_ - .25 * g
        sc = sm(vein(P * (.35, 1, .35), 2.6, 737), .012, .002) * sm(fb(P, 5, 739, 2), .48, .62) * (1 - ru); c = mix(c, (158, 166, 172), sc * .13)
        return c, h - .06 * sc, .55 * (1 - ru) + .05 - .3 * deep
    p = paint_(f, 5.4, .25, .1); p.raw_look = f; return p
def put(B, bone, K, C, paint, s=1):
    """one flat face; s -1: the same on the other side, with its corners in the same places, so that both can wear one paint"""
    K = [np.array(p, float) for p in K]
    if s < 0: M = np.array((-1., 1, 1)); K = [K[1] * M, K[0] * M, K[3] * M, K[2] * M]; C = np.array(C) * M
    n = np.cross(K[2] - K[0], K[3] - K[1]); ln = np.linalg.norm(n)
    if ln < .05: return
    n = n / ln; n = n if n @ (sum(K) / 4 - C) > 0 else -n; W = (np.linalg.norm(K[1] - K[0]) + np.linalg.norm(K[2] - K[3])) / 2; L = (np.linalg.norm(K[3] - K[0]) + np.linalg.norm(K[2] - K[1])) / 2; k0 = len(B.quads)
    B.face(bone, K, np.array(C, float), paint, lambda u, v: NS(N=np.broadcast_to(n, u.shape + (3,)).copy(), s=v, v=v, L=L, th=u, W=W, l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 5., grow=.06); B.iron += B.quads[k0:]
def axis(pts, out, kind, far=17.):
    """the surface of the sculpt round a line: f(along 0..1, degrees from `out`, how far off the surface) -> point (left side)"""
    P = np.array(pts, float); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; a = a / a[-1]; T = nrm_(np.gradient(P, axis=0) if len(P) > 2 else np.tile(P[1] - P[0], (2, 1))); g_ = flesh(kind)
    def f(s, th, t):
        p = np.array([np.interp(s, a, P[:, i]) for i in range(3)]); d = nrm_(np.array([np.interp(s, a, T[:, i]) for i in range(3)])); g = V(*out); g = un(g - d * (g @ d)); S = np.cross(d, g); u = g * math.cos(math.radians(th)) + S * math.sin(math.radians(th)); ts = np.linspace(.2, far, 260); v = g_(p + ts[:, None] * u); k = np.where(v > 0)[0]; h = ts[k[0]] if len(k) else far * .6; return p + u * (h + t)
    f.mid = lambda s: np.array([np.interp(s, a, P[:, i]) for i in range(3)]); return f
def plate(B, bone, surf, S, TH, thick=2.0, keel=0., bev=.85, base=.25, tone=.50, both=True, TH1=None, end=(1., 1.), bolts=False, groove=False, stack=(), flute=None):
    """a casting: S the piece along the line (two or three stations), TH the angles of its corners (the middle ones are ridges, raised by keel), TH1 those at the far end when it tapers. Top faces flat, flanks slope down to the skin. end: how high it still is at its ends. stack: (station, corner, how high, margins at the four sides, how much narrower at the far end): blocks on one of its flat faces"""
    if flute and LOOK[0]: k, l_ = ((1, 1), (1.6, 3.0), (1.3, 2.2), (1.9, 2.6))[LOOK[0]]; flute = tuple(x * k if x > 0 else x * l_ for x in flute)
    if flute and LOOK[0] == 2: end = (end[0] * .8, end[1] * 1.7)
    TH1 = TH1 or TH; n, m = len(S), len(TH); th = lambda i, j: TH[j] + (TH1[j] - TH[j]) * (i / (n - 1)); mid = surf.mid(sum(S) / n); paint, side = cast(tone, "top", bolts, groove or bolts), cast(tone, "side"); sm0 = (S[0] + S[-1]) / 2; Ls = np.linalg.norm(surf(S[-1], sum(TH) / m, 0) - surf(S[0], sum(TH) / m, 0)); Lt = sum(np.linalg.norm(surf(sm0, a, thick) - surf(sm0, b, thick)) for a, b in zip(TH, TH[1:])); ds, dt = (S[-1] - S[0]) * min(.3, bev / Ls), min(.5, 2 * bev / Lt)
    lo = [[surf(S[i], th(i, j), base - .5) for j in range(m)] for i in range(n)]; hi = []
    for i in range(n):
        si = S[i] + (ds if i == 0 else -ds if i == n - 1 else 0); row = []
        for j in range(m): c_ = (TH[0] + TH[-1]) / 2; tj = th(i, j); tj = tj + (c_ - tj) * dt if j in (0, m - 1) else tj; row.append(surf(si, tj, base + thick * (end[0] if i == 0 else end[1] if i == n - 1 else 1) + (flute[j] if flute else keel if 0 < j < m - 1 else 0)))
        hi.append(row)
    for s in (1, -1) if both else (1,):
        bn = bone + ("l" if s > 0 else "r") if bone.endswith("_") else bone
        for i in range(n - 1):
            for j in range(m - 1): put(B, bn, [hi[i][j], hi[i][j + 1], hi[i + 1][j + 1], hi[i + 1][j]], mid, paint if not flute or flute[j] == flute[j + 1] else forged(tone, int((flute[j + 1] > flute[j]) != (s < 0)), 0 if i == 0 else 1 if i == n - 2 else None), s)
            for j, k in ((0, 1), (m - 1, m - 2)): c_ = (hi[i][k] + hi[i + 1][k]) / 2 * .5 + mid * .5; put(B, bn, [lo[i][j], hi[i][j], hi[i + 1][j], lo[i + 1][j]], c_, side, s)
        for i, j, up_, (a0, a1, b0, b1), nar in stack:
            Q = lambda a, b: (np.array(hi[i][j]) * (1 - a) + np.array(hi[i][j + 1]) * a) * (1 - b) + (np.array(hi[i + 1][j]) * (1 - a) + np.array(hi[i + 1][j + 1]) * a) * b; nn = np.cross(Q(1, 0) - Q(0, 1), Q(1, 1) - Q(0, 0)); nn = un(nn if nn @ (Q(.5, .5) - mid) > 0 else -nn); lo_ = [Q(a0, b0), Q(1 - a1, b0), Q(1 - a1 - nar, 1 - b1), Q(a0 + nar, 1 - b1)]; ce = sum(lo_) / 4; tp = [x + (ce - x) * min(.35, .7 / np.linalg.norm(ce - x)) + nn * up_ for x in lo_]; put(B, bn, tp, ce - nn * 3, cast(tone - .08, "top", bolts), s)
            for x in range(4): y = (x + 1) % 4; put(B, bn, [lo_[x] - nn * .3, lo_[y] - nn * .3, tp[y], tp[x]], ce, side, s)
        for i, k in ((0, 1), (n - 1, n - 2)):
            for j in range(m - 1): c_ = (hi[k][j] + hi[k][j + 1]) / 2 * .5 + mid * .5; put(B, bn, [lo[i][j], lo[i][j + 1], hi[i][j + 1], hi[i][j]], c_, side, s)
def lames(B, bones, pts, surf, out0, out1, sides=8, turn=.5, tone=.48, flare=1.1, lap=.16, crest=0.):
    """rings like the tail of a lobster: each angular, its front edge lifted over the back of the next, every one on its own bone"""
    n = len(bones); A = [360 * (k + turn) / sides for k in range(sides)]
    for i, bn in enumerate(bones):
        a, b = i / n, (i + 1) / n + (lap / n if i < n - 1 else 0); t = out0 + (out1 - out0) * i / max(1, n - 1); kl = lambda x: crest if abs(x) < 1 else 0; R0 = [surf(a, x, t + kl(x) * .6) for x in A]; R1 = [surf(min(b, 1), x, t + flare + kl(x)) for x in A]; R2 = [surf(min(b, 1), x, t - .6) for x in A]; mid = surf.mid((a + b) / 2); top, side = cast(tone + (.03 if i % 2 else 0)), cast(tone - .05, "side")
        for k in range(sides): j = (k + 1) % sides; put(B, bn, [R0[k], R0[j], R1[j], R1[k]], mid, top); e = un(surf.mid(1.) - surf.mid(0.)); put(B, bn, [R1[k], R1[j], R2[j], R2[k]], (R1[k] + R2[j]) / 2 - e * 3, side)
# ---------------------------------------------------------------- the helm: his own outline, cut into flat faces. It has no eyes, for he has none. The edge of the mouth is one ragged line, where the two halves meet
LINE = ((4, -4.2), (-1, -3.2), (-6, -2.1), (-10, -1.0), (-14, .1), (-18, .2), (-20.6, -.7), (-23.6, 1.3), (-26, .5), (-28.6, 2.2), (-31.2, 2.3)); seam = lambda z: float(np.interp(-z, [-a for a, _ in LINE], [b for _, b in LINE])); gumline = lambda z: np.interp(-np.asarray(z), (8, 14, 20, 26, 31.2), (-1.2, -.3, .0, .9, 2.0))
def teeth(jaw):
    """the plates along the mouth lie shut, edge to edge; a band over both jaws has been painted white once, long ago (his drawing, 2027-01-01, 06:11). Faded: the iron shows through, every joint between two plates stays dark, and only so it looks like teeth"""
    O = (JAW_AT if jaw else HEAD_AT)(0, 0, 0); R_ = (TILT @ JO if jaw else TILT); up = -1 if jaw else 1; raw = cast(.44, "side").raw_look
    def f(q):
        c, h, w = raw(q); P = ((q.P - O) @ R_) / HK; y, z = P[..., 1], P[..., 2]; n = fb(q.P, 1.6, 701, 3) - .5; a = (y - gumline(z)) * up; e = np.minimum(np.minimum(q.u, 1 - q.u) * q.W, np.minimum(q.v, 1 - q.v) * q.L); band = sm(a + .9 * n, 2.0 if jaw else 1.9, 1.3 if jaw else 1.2) * sm(z, -9.4, -11.6) * sm(e, .22, .50); worn = sm(fb(q.P, 2.2, 703, 4) - .10 * sm(e, .5, 1.6), .66, .40); rub = sm(fb(q.P * (1, .22, 1), .8, 707, 2), .66, .46); k = band * (.22 + .52 * worn) * (.55 + .45 * rub); m = fb(q.P, 2.4, 705, 2) - .5
        c = mix(c, np.stack((198 + 26 * m, 196 + 26 * m, 184 + 28 * m), -1), k); return mix(c, (14, 15, 17), sm(e, .30, .08) * sm(z, -9.4, -11.6) * .65), h + .05 * k, w
    return paint_(f, 5., .2, .1)
def outline():
    from scipy.ndimage import gaussian_filter1d; Z = np.linspace(-31, 4, 141); Y = np.linspace(-11, 13, 481); G_ = np.meshgrid(Y, Z, indexing="ij"); up = np.maximum(np.maximum(SKULLT(*G_), LUMPT(*G_)), HOOKT(*G_)) > 0; lo = JAWT(*G_) > 0
    top = np.array([Y[up[:, i]].max() if up[:, i].any() else np.nan for i in range(len(Z))]); bot = np.array([Y[lo[:, i]].min() if lo[:, i].any() else np.nan for i in range(len(Z))]); k = ~np.isnan(top); top = np.interp(Z, np.r_[-31, Z[k]], np.r_[seam(-31) + .5, top[k]]); k = ~np.isnan(bot) & (Z < -7); bot = np.interp(Z, np.r_[-31.5, Z[k], 4], np.r_[seam(-31) - .5, bot[k], -6.2]); return Z, gaussian_filter1d(top, 3), gaussian_filter1d(bot, 3)
OUT = outline(); breadth = lambda z: float(lin(z, (-31.5, .9), (-29, 2.1), (-26, 2.5), (-21, 2.8), (-16, 3.5), (-11, 4.7), (-5, 5.5), (0, 5.3), (4, 4.6)))
KNOT = (4., -5., -14.5, -23., -31.2)                                                                    # the great faces of the helm; only the edge of the mouth is finer
def helm(B, brows=True):
    ZU = tuple(a for a, _ in LINE); top, side = cast(.52, solid=True), cast(.44, "side", solid=True); tipup = lambda z: float(lin(z, (-31, 1.3), (-27, 1.9), (-23, 1.9), (-17, .7), (-12, .2), (-2, .2), (4, 1.0)))
    def coarse(g, z):
        k = max(i for i in range(len(KNOT)) if KNOT[i] >= z - 1e-6); k = min(k, len(KNOT) - 2); w_ = (KNOT[k] - z) / (KNOT[k] - KNOT[k + 1]); return np.array(g(KNOT[k])) * (1 - w_) + np.array(g(KNOT[k + 1])) * w_
    H_ = lambda z: float(np.interp(z, OUT[0], OUT[1])) - seam(z) + tipup(z); D_ = lambda z: seam(z) - float(np.interp(z, OUT[0], OUT[2])) + float(lin(z, (-31, .8), (-27, 1.9), (-21, 1.5), (-14, 1.4), (-6, 2.4)))
    def up(z, a, t): return HEAD_AT(*((breadth(z) * .93 + t * .5, seam(z), z) if a == 0 else coarse(lambda y: {1: (breadth(y) * (1., .93, .97, .90)[LOOK[0]] + t, seam(y) + H_(y) * (.40, .46, .40, .50)[LOOK[0]], y), 2: (breadth(y) * (.80, 1.0, 1.06, .98)[LOOK[0]] + t * .9, seam(y) + H_(y) * (.80, .84, .82, .86)[LOOK[0]] + t * .5, y), 3: (0., seam(y) + H_(y) + t * 1.2, y)}[a], z)))
    def dn(z, a, t): return JAW_AT(*((breadth(z) * .93 + t * .5, seam(z) - .08, z) if a == 0 else coarse(lambda y: {1: (breadth(y) * .86 + t, seam(y) - D_(y) * .50, y), 2: (breadth(y) * .50 + t * .6, seam(y) - D_(y) - t * .9, y)}[a], z)))
    def skin_(bone, f, m, c, Z0):
        big = [z for z in KNOT if z <= Z0]; fine = [z for z in ZU if z <= Z0]; big = ([Z0] if big[0] != Z0 else []) + big
        for s in (1, -1):
            k0 = len(B.quads); edge_ = teeth(bone == "jaw"); [put(B, bone, [f(a, 0, .5), f(a, 1, .5), f(b, 1, .5), f(b, 0, .5)], c((a + b) / 2), edge_, s) for a, b in zip(fine, fine[1:])]
            for j in range(1, m - 1): [put(B, bone, [f(a, j, .5), f(a, j + 1, .5), f(b, j + 1, .5), f(b, j, .5)], c((a + b) / 2), forged(.53, int((j == 1) != (s < 0))) if j == 1 else top, s) for a, b in zip(big, big[1:])]          # the cheek is hollow under the brow, the lower jaw under its rim
            for q in B.quads[k0:]: q.two = True                                                             # when the mouth opens the inside is seen as well
        if bone == "jaw": M = np.array((-1, 1, 1)); [put(B, bone, [f(a, 2, .5), f(a, 2, .5) * M, f(b, 2, .5) * M, f(b, 2, .5)], c((a + b) / 2), top) for a, b in zip(big, big[1:])]
        z = ZU[-1]; E = [f(z, j, .5) for j in range(m)]; tip = (HEAD_AT if bone == "mask" else JAW_AT)(0, seam(z) + (-.12 if bone == "mask" else -.02), z - 1.6)
        for s in (1, -1): [put(B, bone, [E[j], E[j + 1], tip, tip], c(z), side, s) for j in range(m - 1)]
        if bone == "jaw": put(B, bone, [E[2], E[2] * np.array((-1, 1, 1)), tip, tip], c(z), side)                # the point of the chin below: it was missing, and his beak looked out of the hole
    skin_("mask", up, 4, lambda z: HEAD_AT(0, seam(z) + .4, z), 4); skin_("jaw", dn, 3, lambda z: JAW_AT(0, seam(z) - .6, z), -6)
    def block(bone, f, Z_, J, thick, tone=.56, J1=None):                                                    # a second casting on the first, from corner line J[0] to J[1], narrowing to J1
        J1 = J1 or J; w_ = lambda i: i / (len(Z_) - 1); ja = lambda i, k: J[k] + (J1[k] - J[k]) * w_(i); g = lambda z, x, h: f(z, int(x), h) * (1 - x % 1) + (f(z, min(int(x) + 1, 3), h) if x % 1 else 0) * (x % 1); mid = HEAD_AT(0, 1, sum(Z_) / len(Z_)); pt, sd = cast(tone), cast(tone - .05, "side"); zi = lambda i: Z_[i] + (-.6 if i == 0 else .6 if i == len(Z_) - 1 else 0); e = .09; n = len(Z_); hi = [[g(zi(i), ja(i, 0) + e, .5 + thick), g(zi(i), ja(i, 1) - e, .5 + thick)] for i in range(n)]; lo = [[g(Z_[i], ja(i, 0), .2), g(Z_[i], ja(i, 1), .2)] for i in range(n)]
        for s in (1, -1):
            for i in range(n - 1): put(B, bone, [hi[i][0], hi[i][1], hi[i + 1][1], hi[i + 1][0]], mid, pt, s); [put(B, bone, [lo[i][k], hi[i][k], hi[i + 1][k], lo[i + 1][k]], sum(lo[i]) / 4 + sum(lo[i + 1]) / 4, sd, s) for k in (0, 1)]
            for i, d in ((0, 1), (n - 1, n - 2)): put(B, bone, [lo[i][0], lo[i][1], hi[i][1], hi[i][0]], sum(lo[d]) / 2, sd, s)
    if brows:                                                                                              # one crest in one piece over the whole top of the head, from side to side; nothing is split
        pt, sd = cast(.56, solid=True), cast(.53, "side", solid=True); Z_ = (3.8, -5., -14.5, -23., -29.5); wd = (1.85, 1.75, 1.85, 2.1, 2.6); hi_ = (.6, .8, .8, .7, .1); M = np.array((-1., 1, 1))
        g = lambda z, x, h: up(z, int(x), h) * (1 - x % 1) + (up(z, min(int(x) + 1, 3), h) if x % 1 else 0) * (x % 1); E = [[g(z, w_, .45), g(z, w_ + .36, .5 + h_), up(z, 3, .5 + h_)] for z, w_, h_ in zip(Z_, wd, hi_)]
        for s in (1, -1):
            for a, b in zip(E, E[1:]): mid = HEAD_AT(0, 0, -10); put(B, "mask", [a[0], a[1], b[1], b[0]], mid, sd, s); put(B, "mask", [a[1], a[2], b[2], b[1]], mid, pt, s)
            put(B, "mask", [E[0][0], E[0][1], E[0][2], E[0][2] * .5 + E[0][0] * .5], E[1][1], sd, s)
    for s in (1, -1): x = V(s, 0, 0); p = JC + x * 6.6; B.loft("mask", [p, p + x * 1.4, p + x * 2.3, p + x * 2.4], [8.4, 8.0, 6.0, .2], iron(.50), sides=8, F=(0, 0, -1)); B.loft("mask", [p + x * 2.2, p + x * 3.0, p + x * 3.3], [3.2, 2.7, .1], bronze(.5), sides=6, F=(0, 0, -1))                      # the bolt the jaw turns on
def ivory(t):
    """the same marks in old pale bone: in the dark of the helm blood on them would read as a tongue"""
    l = np.nan_to_num(t.mean(-1)); c = ramp(SKULL, .46 + .52 * np.clip(l / 150, 0, 1)); c[np.isnan(t[..., 0])] = np.nan; return c
LIFT = V(0, -.4, .8), V(0, 1.5, 1.2)                                                                      # how his beak sits in the steel: the upper half, the lower half (measure of the head)
def beak_(B, k0):
    """his own beak inside the steel, whole and in its own paint (his word, 2027-01-01, 07:05: "the same beak inside the armor"); only moved a little, so that the shut helm covers it. What nobody can see is left out later by moves.py"""
    RJ = TILT @ JO
    O = HEAD_AT(0, 0, 0); back = lambda q: q.bone == "head" and 6 < q.res and (lambda l: l[2] > -3.5 and l[1] > 2.0)(((q.o + (q.eu + q.ev) / 2 - O) @ TILT) / HK); B.quads[k0:] = [q for q in B.quads[k0:] if not back(q)]                # the back of the skull: under the crest nobody sees it, and its edge came through
    for q in B.quads[k0:]:
        if q.bone == "head": q.o = q.o + TILT @ LIFT[0] * HK
        elif q.bone == "jaw": q.o = q.o + RJ @ LIFT[1] * HK
def under_iron(B, hide, deep=3.5, far=11.):
    """leave out the hide that lies below iron of its OWN bone: it can never be seen, and where the two nearly touch it came through the steel in scraps. Looked from a little below the hide straight outwards"""
    by = {}; [by.setdefault(q.bone, []).append(q) for q in B.iron]; core = [q for b in by for q in by[b] if b[:4] in ("ches", "bell", "pelv", "neck", "tail")]; gone = set()
    pack = lambda L: (np.array([q.o for q in L]), np.array([q.eu for q in L]), np.array([q.ev for q in L]), np.array([np.cross(q.eu, q.ev) for q in L])) if L else None; by = {b: pack(L) for b, L in by.items()}; core = pack(core)
    def hit(I, p, n):
        if I is None: return False
        O, U, W, N = I; den = N @ n; t = ((O - p) * N).sum(1) / np.where(np.abs(den) < 1e-9, 1e-9, den); h = p + t[:, None] * n - O; a, b = (h * U).sum(1) / (U * U).sum(1), (h * W).sum(1) / (W * W).sum(1); return bool(((t > 0) & (t < far) & (a > 0) & (a < 1) & (b > 0) & (b < 1)).any())
    for q in hide:
        c = q.o + (q.eu + q.ev) / 2 - q.n * deep; P = [c + q.eu * a + q.ev * b for a, b in ((0, 0), (-.36, -.36), (.36, -.36), (-.36, .36), (.36, .36))]; own = [hit(by.get(q.bone), p, q.n) for p in P]
        if all(own) or (q.bone[:4] in ("ches", "bell", "pelv", "neck", "tail") and sum(own) >= 2 and all(o or hit(core, p, q.n) for o, p in zip(own, P))): gone.add(id(q))
    B.quads = [q for q in B.quads if id(q) not in gone]; return [q for q in hide if id(q) not in gone]
def dressed(heads=10, iron_=None, brows=True, feet=None):
    """iron_(S, B): another set of iron instead of the plates (exo.py)"""
    keep = naked.hide_at, naked.leather, naked.gullet, naked.fan, naked.peel, naked.flap; naked.mesh.finer(1.)                                                                       # below the iron he is bald: his own hide, no black suit (his word, 2027-01-01, 07:05)
    try:
        S = skeleton(); B = Body(lo=(-52, -6, -96), hi=(52, 76, 84), step=.8); B.iron = []; naked.onehide(B, n=430, res=5.0); hide = list(B.hide); naked.sleeve(B, 8, 5.0); below = list(B.quads); zs_ = [20, 8, 0, -8, -16, -23]; Zt = [p[2] for p in TRUNK[0]][::-1]; at_ = lambda x: [float(np.interp(z, Zt, x[::-1])) for z in zs_]; naked.lining(B, ["belly"] * 2 + ["chest"] * 3, list(zip([0] * 6, at_([p[1] for p in TRUNK[0]]), zs_)), at_(TRUNK[1]), at_(TRUNK[2]), 10, (0, -1, 0), 1.32, caps=(0, 1), own="core"); k0 = len(B.quads); naked.mesh.finer(1.4); naked.head_(B, 14); beak_(B, k0); naked.mesh.finer(1.)
        def side(s, n):
            m = lambda p: V(p[0] * s, p[1], p[2]); naked.lining(B, "arm_" + n, [m(x) for x in ((12.8, 41.0, -14.2), (15.4, 36.4, -9.6), (18.2, 32.0, -4.0), (21.9, 26.6, 3.4))], (10.6, 11.4, 10.4, 5.4), (13.6, 14.4, 13, 6.4), 7, (0, 0, -1), 1.35, caps=(1, 1)); naked.lining(B, "fore_" + n, [m(x) for x in ((21.7, 28.4, 3.2), (19.8, 19.6, -3.8), (17.0, 10.4, -11.6))], (5.8, 9.0, 5.8), (6.2, 9.6, 6.2), 7, (0, 0, -1), 1.35, caps=(1, 0)); naked.lining(B, "thigh_" + n, [m(x) for x in ((6.6, 35.6, 34.6), (10.4, 26.0, 29.2), (12.7, 17.9, 23.6))], (11, 10.6, 5.0), (15, 14, 5.8), 7, (0, 0, -1), 1.35, caps=(1, 1))
            for bn, j, r_ in (("scap_" + n, SHO + V(.6, -1.2, 1.5), 6.2), ("hh_" + n, LEG[0] + V(1.2, -1, -1), 6.6)): B.loft(bn, [m(j + V(0, y_, 0) * r_) for y_ in (-.9, -.55, 0, .55, .9)], [2 * r_ * math.sqrt(1 - y_ * y_) for y_ in (-.9, -.55, 0, .55, .9)], naked.ballhide(), sides=8, F=(0, 0, -1))
            naked.iron_hand(B, n, s); naked.cap_(B, n, s); naked.leather = feet or naked.leather; naked.legs_(B, n, s); naked.leather = keep[1]
        mirror(side); import chains, grab; chains.links(S, B); grab.doll(S, B); naked.tailend(B, .9)
    finally: naked.hide_at, naked.leather, naked.gullet, naked.fan, naked.peel, naked.flap = keep; naked.mesh.finer(1.4)
    k1 = len(B.quads); helm(B, brows); NOD = rx(-4.5)                                                      # the helm sits pitched down on him: it covers the hooks above and bares the one below (his word, 2027-01-01, 06:34). Turned round the joint of the jaw, both halves alike, so that they still shut
    for q in B.quads[k1:]: q.o, q.eu, q.ev, q.n = JC + NOD @ (q.o - JC), NOD @ q.eu, NOD @ q.ev, NOD @ q.n
    top, side = cast(.48), cast(.42, "side"); A_ = [22.5 + 45 * k for k in range(8)]                                       # the throat: three bands of iron from the jaw to the first ring of the neck, fixed below the helm
    for i, (y0, z0, w0, d0, y1, z1, w1, d1) in enumerate(((30.2, -39.5, 5.4, 5.4, 28.8, -44.6, 6.6, 6.2), (28.9, -44.2, 6.0, 5.6, 26.9, -49.2, 7.2, 6.8), (27.0, -48.8, 6.6, 6.0, 25.2, -54.0, 7.4, 6.4))):
        pt = lambda y, z, w, d, a: V(w * math.sin(math.radians(a)), y + d * math.cos(math.radians(a)), z); R0, R1, R2 = ([pt(y, z, w, d, a) for a in A_] for y, z, w, d in ((y0, z0, w0, d0), (y1, z1, w1, d1), (y1, z1, w1 - 1.6, d1 - 1.6)))
        for k in range(8):
            j = (k + 1) % 8
            if k in (7, 0): continue                                                                       # above it lies the skull
            put(B, "mask", [R0[k], R0[j], R1[j], R1[k]], V(0, (y0 + y1) / 2, (z0 + z1) / 2), top); put(B, "mask", [R1[k], R1[j], R2[j], R2[k]], V(0, y1, z1 + 4), side)
    if iron_:
        iron_(S, B); off = {id(q) for q in hide if q.bone[:4] != "stub"}; B.quads = [q for q in B.quads if id(q) not in off]; below = [q for q in below if id(q) not in off]                # the hide made for the naked body bulges where limb and trunk meet, and came through the castings in scraps. Under iron the smooth rings of each limb and the balls in the joints are his skin
        left = {id(q) for q in under_iron(B, below)}; return S, B.twins(middle=[q for q in hide if id(q) in left] + B.iron)
    T, _, _ = TRUNK; zs = [p[2] for p in T]; cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(T, float), axis=0), axis=1))]; L = lambda z: float(np.interp(-z, [-a for a in zs], cum / cum[-1])); tr = axis(T, (0, 1, 0), "core"); P = lambda bone, a, b, TH, th=2.0, **k: plate(B, bone, tr, (L(a), L(b)), TH, th, **k)
    # neck: six rings like a lobster's tail with a ridge along the nape, and a gorget they run out of
    nk = axis(NZ, (0, 1, 0), "core"); lames(B, [f"neck{i+1}" for i in range(NN)], NZ, nk, 1.1, .8, 8, 0., crest=1.3); P("chest", -14.5, -25.8, (23, 66, 106, 143), 3.0, keel=.5, end=(1., .9), stack=((0, 1, 1.0, (.14, .14, .16, .16), .05),))
    # back: one keel of seven pieces, edge to edge
    for bn, a, b, w in (("chest", -14.2, -25.4, 21), ("chest", -3.6, -13.6, 22), ("chest", 6.2, -3.0, 27), ("belly", 14.2, 6.8, 37), ("belly", 22.2, 14.8, 38), ("pelvis", 31.8, 22.8, 37), ("pelvis", 41.8, 32.4, 35)): P(bn, a, b, (-w, 0, w), 1.7, keel=1.5, both=False, tone=.55)
    # breast: a prow; belly and flanks: bands that close round him
    P("chest", 6.2, -13.8, (126, 180, 234), 2.4, keel=1.0, both=False, TH1=(112, 180, 248)); P("chest", -14.5, -25.4, (145, 180, 215), 2.4, keel=1.0, both=False)
    P("chest", 6.2, -6.5, (58, 92, 124), 1.9, TH1=(70, 92, 110))
    for a, b in ((14.2, 6.8), (22.2, 14.8)): P("belly", a, b, (39, 90, 139), 1.7, keel=.5, tone=.47); P("belly", a, b, (141, 180, 219), 1.5, keel=.5, both=False, tone=.46)
    P("pelvis", 33.4, 22.8, (39, 82), 2.2, TH1=(39, 92), stack=((0, 0, 1.0, (.16, .16, .16, .16), .06),)); P("pelvis", 44.5, 34.0, (37, 88, 140), 2.0, keel=.5, TH1=(37, 74, 120)); P("pelvis", 32, 22.8, (141, 180, 219), 1.5, keel=.5, both=False, tone=.46)
    # shoulder, arm, forearm
    X = (1, 0, 0); sh = axis([(7.6, 49.0, -8.2), (11.2, 43.4, -12.4), (15.0, 36.6, -9.6)], X, "all", 15); ar = axis([(13.4, 40, -12.4), (15.4, 36.4, -9.6), (18.2, 32.0, -4.0), (21.6, 27.2, 2.6)], X, "limbs", 13); fo = axis([(21.5, 27, 2.4), (21.0, 24.4, .2), (19.8, 19.6, -3.8), (18.2, 14.6, -8.0), (17.2, 11.4, -10.8)], X, "limbs", 11)
    plate(B, "hs_", sh, (.24, .58, 1.), (-80, -28, 34, 78), 2.7, .9, tone=.54, end=(.8, 1.), bev=1.1, stack=((1, 1, 1.2, (.13, .13, .14, .16), .10),))
    plate(B, "arm_", ar, (.40, .90), (-118, -36, 36, 112), 2.0, .5); plate(B, "arm_", ar, (.46, .88), (116, 180, 238), 1.4, tone=.44)
    plate(B, "fore_", fo, (.10, .44, .76), (-112, -36, 30, 106), 2.7, .6, tone=.54, end=(1., .7), bev=1.1, stack=((0, 1, 1.2, (.14, .14, .14, .04), .04), (1, 1, 1.0, (.18, .18, .10, .18), .10))); plate(B, "fore_", fo, (.16, .74), (110, 178, 244), 1.8, tone=.44)
    el = axis([(20.2, 29.4, -.4), (22.2, 24.6, 1.4)], (0, .2, 1), "limbs", 9); plate(B, "he_", el, (.0, 1.), (-70, 0, 70), 2.0, 1.8, tone=.56)
    # hind leg
    th_ = axis([(7.4, 33.4, 33.4), (8.4, 31.2, 32.4), (10.4, 26.0, 29.2), (11.9, 21.0, 25.8), (12.7, 17.9, 23.6)], X, "limbs", 13); plate(B, "thigh_", th_, (.10, .46, .86), (-108, -26, 42, 112), 2.3, .6, tone=.53, end=(.8, .8), bev=1.1, stack=((0, 1, 1.2, (.14, .14, .18, .08), .03), (1, 1, 1.0, (.17, .17, .10, .22), .12))); plate(B, "thigh_", th_, (.34, .84), (116, 180, 248), 1.4, tone=.44)
    kn = axis([(12.3, 21.2, 24.0), (12.5, 15.8, 23.8)], (0, 0, -1), "limbs", 8); plate(B, "hk_", kn, (.05, .9), (-66, 0, 66), 1.8, 1.4, tone=.56); si = axis([(12.5, 18.4, 24.6), (12.4, 16.6, 27), (11.9, 13.8, 30.6), (11.0, 10.7, 34.4)], (.2, -.7, -.7), "limbs", 8); plate(B, "shin_", si, (.16, .96), (-116, -40, 40, 116), 1.5, .4); plate(B, "shin_", si, (.3, .9), (122, 180, 238), 1.1, tone=.44)
    ft = axis([(11.0, 10.6, 34.3), (11.5, 3.6, 27.9)], (0, .5, -.9), "limbs", 7); plate(B, "foot_", ft, (.10, .94), (-100, 0, 100), 1.2, .7)
    # tail: rings to the end
    tl = axis(TAIL, (0, 1, 0), "core", 12); lames(B, [f"tail{i+1}" for i in range(4)], TAIL, tl, 1.0, .5, 8, 0., flare=-.5, lap=.10, crest=1.0); d = un(TAIL[4] - TAIL[3]); a = TAIL[4]; B.loft("tail4", [a - d * 2, a + d * 1.2, a + d * 2.2, a + d * 2.3], [6.4, 6.0, 4.2, .1], iron(.46), sides=8, F=(0, 1, 0))
    return S, B.twins(middle=hide + B.iron)
