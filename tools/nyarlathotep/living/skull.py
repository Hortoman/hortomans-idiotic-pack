"""His skull, third design (2026-12-31), sculpted in clay (../../ik/clay.py) and photographed onto few faces. His words: narrow, angular, strong, evil; "reimagine the concept skull".
    A the blade: an axe with a face · B the usurped: half of it is no longer his · C the seam: his face is an upright mouth that is still shut
In its own measure: the neck hole at 0, face to -z, half width some 6, chin at -13, the end of the crest at (0, 28, 21).       python3 skull.py [A B C]: /tmp/skull_<x>.png"""
import sys
from king import *
from clay import *
PICK = "C"
# ---- the bone all three share
FRONT = ((-1, -11.8), (4, -11.2), (8.5, -11.6), (12, -11.1), (16, -9.0), (21, -4.4)); PROW = ((0, .80), (6, .78), (12, .62), (18, .72))
def crest(P):
    """the head drawn out backwards: six planes, flutes along the sides, and along the top the knuckles of a second spine"""
    X = np.abs(P[..., 0]); a, b = V(0, 12.0, -3.8), V(0, 28.6, 21.8); e = b - a; L = np.linalg.norm(e); u = e / L; t = (P - a) @ u; q = P - a - np.clip(t, 0, L)[..., None] * u; up = V(0, u[2], -u[1]); y = q @ up; k = t / L; r = lin(k, (-.2, 5.2), (0, 5.8), (.20, 6.0), (.42, 4.9), (.66, 3.2), (.86, 1.7), (1, .1)); d = np.maximum(X * 1.08, X * .74 + np.abs(y - .8) * .66) - r
    d = d + .55 * np.exp(-((np.abs(y - .4) - r * .42) / .55) ** 2) * sm(X, .5, 2) * sm(k, .02, .2) * sm(k, .95, .8); d = d - .50 * np.exp(-(X / 1.0) ** 2) * sm(y, 0, 2) * (.35 + .65 * np.abs(np.cos(t * 1.25))) * sm(k, .16, .30); return np.maximum(d, np.maximum(-t - 3, t - L)) * .80
def mask(P):
    """the wedge of the face: a prow, widest at the temples, and it does not taper to nothing: there are teeth to carry"""
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; w = lin(y, (-1, 2.8), (2, 3.1), (7, 4.2), (11, 5.4), (15, 6.0), (18, 5.6), (21, 3.6)); d = both(x - w, (lin(y, *FRONT) - z + x * lin(y, *PROW)) * .78, .2); return both(both(d, z - 2.5, .5), np.maximum(-y - .2, y - 20.5), .3) * .86
def skullbone(P, nose=True, eyes=True):
    Q = half(P); d = join(crest(P), mask(P), .8); d = cut(d, ball(Q, (5.4, 3.9, -3.6), (2.2, 3.0, 4.4)), .4); d = cut(d, ball(Q, (7.6, 14.6, 2.4), (1.7, 2.2, 4.0)), .5)                             # hollow of the cheek, of the temple
    d = cut(d, beam(Q, (.9, 9.5, -11.0, 1.2, .9), (3.2, 11.2, -9.4, 1.9, 1.75), (5.7, 13.6, -7.0, 1.3, .9)), .2) if eyes else d; d = cut(d, cap(Q, (.35, 8.5, -11.5, .35), (.95, 5.4, -10.7, .85), (1.1, 4.4, -10.4, .5)), .2) if nose else d
    d = join(d, beam(Q, (0, 11.4, -11.0, 1.5, 1.5), (3.0, 14.2, -9.3, 1.9, 1.75), (6.0, 17.6, -5.2, 1.5, 1.6), (8.8, 23.6, 1.8, .15, .15)), .35)                                  # the brow: a blade that goes on past the temple
    return join(d, beam(Q, (1.5, 7.4, -10.4, .8, .8), (4.7, 8.5, -8.0, 1.5, 1.5), (6.7, 10.4, -3.4, 1.0, 1.6), (6.1, 13.4, 3.2, .7, 1.0)), .35)                                             # cheekbone
def rootsof(P, tab, r=.62, up=2.6): return np.min([cap(P, (*a, r), (a[0] * 1.02, a[1] + up, a[2] + .25, r * .4)) for a, *_ in tab], 0)
ARC = [(0, 0, -11.6), (1.7, 0, -10.3), (2.75, .2, -8.6), (2.95, .6, -3.6)]; JARC = [(0, -5.4, -12.4), (1.6, -5.2, -11.2), (2.75, -4.4, -8.4), (3.4, -2.8, -3.0)]
def along(tab, t): Q = np.array(tab, float); Q = np.concatenate((Q[:0:-1] * (-1, 1, 1), Q)); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; return np.array([np.interp((t * .5 + .5) * a[-1], a, Q[:, i]) for i in range(3)])
def row(tab, T, sg):
    """(foot, length, radius, lean) of each tooth"""
    return [(along(tab, t) + (0, .2 * sg, .35), L, r, le) for t, L, r, le in T]
UPPER = [(-.88, 1.9, .5, .3), (-.72, 2.7, .55, -.2), (-.56, 3.6, .62, .3), (-.40, 7.6, .82, .2), (-.25, 3.4, .55, -.3), (-.11, 4.4, .55, .1), (.02, 3.6, .50, .2), (.14, 5.0, .55, -.1), (.27, 3.2, .52, .2), (.41, 6.4, .80, -.2), (.56, 3.9, .60, .3), (.71, 2.8, .55, -.1), (.87, 1.8, .5, .2)]
LOWER = [(-.80, 1.9, .5, .2), (-.64, 2.8, .55, 0), (-.48, 3.6, .6, -.2), (-.32, 5.4, .72, .2), (-.18, 3.0, .5, .1), (-.05, 3.9, .5, -.2), (.08, 3.2, .5, .2), (.21, 4.2, .52, 0), (.34, 5.0, .72, -.2), (.49, 3.3, .58, .2), (.65, 2.6, .52, 0), (.80, 1.8, .5, .1)]
def needles(P, R, sg): return np.min([cap(P, (*a, r), (*(a + V(le * .4, sg * L * .5, -.22 * L * .5)), r * .72), (*(a + V(le, sg * L, .02 * L)), .05)) for a, L, r, le in R], 0)
def jawbone(P, prong=1.0):
    Q = half(P); d = beam(Q, (5.0, 9.2, 2.0, .8, 1.0), (5.5, 2.0, 2.4, 1.0, 2.0), (5.2, -2.2, 1.4, 1.15, 2.6)); d = join(d, beam(Q, (5.2, -2.6, 1.6, 1.2, 2.3), (3.9, -5.0, -4.4, 1.25, 2.3), (2.7, -6.8, -8.8, 1.35, 2.3), (0, -7.6, -12.0, 1.5, 2.6)), .5); d = join(d, beam(Q, (.6, -8.0, -11.6, 1.5, 1.6), (1.0, -11.4, -12.5, .8, .9), (1.3 * prong + .1, -15.4, -13.0, .07, .07)), .5)
    return join(d, beam(Q, (5.3, -2.8, 1.2, 1.1, 1.3), (6.3, -5.6, 2.8, .6, .8), (6.9, -9.2, 5.4, .06, .06)), .4)                                                       # and it ends in spurs, behind as in front
def lookbone(tone=.37, ruin=.42):
    def look(nm, P, N, e, o):
        if nm == "fire": r = fb(P, .9, 201, 2); t = np.clip(.92 - .75 * o - .6 * (r - .5), .1, .86); return ramp(FIRE, t) * 1.0, 0 * e, 0 * e
        if nm in ("gold", "ray"): c, h, w = gilt(P, .60); return mix(c, (255, 238, 182), e * .45), h, w
        if nm == "lapis": c = ramp(hx("02041a", "0b1658", "1d3cae", "6f96ea"), .5 + .9 * (fb(P, .8, 203) - .5) + .4 * e); return mix(c, (222, 178, 84), sm(vein(P, 1.0, 205), .03, .01) * .7), 0 * e, 1.5 + 0 * e
        if nm in ("tooth", "teeth"): l = fb(P * (1, .16, 1), .45, 207, 3) - .5; c = ramp(TOOTH, .62 + .40 * l - .62 * o + .2 * e); return mix(c, (70, 24, 20), sm(o + .4 * l, .35, .75) * .75), .25 * l, 1.2 + 0 * e
        if nm == "hide": c, h, w = hide(P, .40 + .16 * e, sm(-N[..., 1], .2, .9) * .6, 7); g = sm(vein(P, 2.4, 209), .035, .006) * np.clip(o * 1.2, 0, 1); return c * (1 - g[..., None]) + ramp(FIRE, .5 + .3 * g) * g[..., None], h, w
        if nm == "gum": c, h, w = fibre(P[..., 1] * 1.6, P[..., 0], P, 5, 0, .34, .1); return c, h, w
        c, h, w = bone(P, tone, (1, .28, .8), e, np.clip(o * 1.15 - .12, 0, 1), ruin, 3); s = np.abs(P[..., 0]) + 1.1 * (fb(P, 2, 211, 3) - .5); c = mix(c, ramp(BONE, .80 + .5 * (fb(P, 1.2, 217, 2) - .5)), sm(e, .12, .60) * .75); c = mix(c, (10, 5, 9), np.clip(o - .25, 0, 1) * .95)
        k = sm(vein(P * (1, .7, .7), 5.2, 213), .018, .006) * sm(fb(P, 6, 215, 2), .47, .56); c = c * (1 - k[..., None]) + gilt(P, .66)[0] * k[..., None]; return c, h - .2 * k, w                             # cracks mended with gold
    return look
class Wedge:
    """the name stays, king.py asks for it"""
    faces = dict(skull=240, jaw=95)
    def __init__(s, at, R, k, kind=None): s.at, s.R, s.k, s.kind = np.array(at, float), R, k, kind or PICK; h = V(0, 5.2, .6); s.O = rx(-4 if s.kind == 'C' else -13); s.h0 = h; s.jaw = lambda *p: s(*(h + s.O @ (np.array(p, float) - h))); s.hinge = s(*h)
    def __call__(s, *p): return s.at + s.R @ (np.array(p, float) * s.k)
    def back(s, P): return (P - s.at) @ s.R / s.k
    def dirv(s, *p): return s.R @ np.array(p, float)
    def clay(s):
        U, L = row(ARC, UPPER, -1), row(JARC, LOWER, 1); eye = lambda P: cap(half(P), (1.9, 10.3, -9.2, .36), (3.4, 11.4, -8.1, .50), (5.0, 12.9, -6.4, .22)); band = lambda P: np.maximum(np.abs(crest(P)) - .42, np.abs((P - V(0, 17.4, 4.8)) @ unit(V(0, .50, .86))) - .75); band2 = lambda P: np.maximum(np.abs(crest(P)) - .36, np.abs((P - V(0, 22.6, 12.6)) @ unit(V(0, .54, .84))) - .5)
        keel = lambda P: cap(P, (0, 9.6, -11.6, .16), (0, 13.6, -11.8, .5), (0, 17.0, -8.7, .7), (0, 21.0, -4.2, .5), (0, 23.4, 1.0, .3)); rays = lambda P: np.min([cap(half(P), (4.6, 18.4 + i * 1.6, 1.2 + i * 3.0, .62), (6.2 + i * .1, 22.2 + i * 2.0, 3.6 + i * 3.6, .42), (6.4 - i * .5, 26.6 + i * 2.2, 8.8 + i * 4.0, .05)) for i in range(3)], 0); gem = lambda P: ball(P, (0, 14.8, -11.4), (.62, 1.25, .8))
        if s.kind == "A": f = lambda P: join(skullbone(P), rootsof(P, U), .5); return dict(skull=[("bone", f), ("fire", eye), ("gold", lambda P: np.minimum(band(P), np.minimum(band2(P), keel(P)))), ("lapis", gem), ("ray", rays)], jaw=[("bone", lambda P: join(jawbone(P), rootsof(P, L, .6, -1.8), .5))], U=U, L=L)
        if s.kind == "B":                                                                      # what lived in him has come out through the left temple, and looks out with too many eyes
            def raw_(P): d = cap(P, (3.0, 21, 10, 2.8), (5.0, 19.0, 2.0, 2.4), (4.7, 16.8, -4.6, 2.1), (3.6, 13.4, -7.4, 1.7), (3.8, 8.8, -8.0, 1.3), (3.1, 4.0, -8.4, 1.0), (2.6, -.4, -8.8, .35)); d = join(d, cap(P, (5.0, 18.6, -1.4, 1.9), (6.8, 14.4, -2.6, 1.4), (6.9, 9.4, -2.4, 1.1), (4.8, 4.6, -4.4, .8), (3.8, -.2, -6.2, .2)), .7); d = join(d, cap(P, (3.6, 17.8, -5.0, 1.5), (1.4, 17.4, -7.6, 1.0), (-1.0, 15.0, -9.6, .65), (-2.0, 11.6, -10.6, .2)), .6); return join(d, cap(P, (6.4, 14, -2, 1.2), (8.8, 17.4, -.6, .7), (9.8, 21.0, 2.0, .1)), .5)
            H_ = [(*onto(lambda P: np.minimum(raw_(P), skullbone(P)), h[:3], .15), h[3]) for h in ((3.4, 13.6, -11, 1.25), (5.4, 16.4, -9, .95), (2.4, 17.4, -10, .7), (8, 13.0, -5, .85), (4.2, 9.4, -11, .75), (6.6, 19.6, -5, .7), (3.0, 5.4, -11, .55), (8.6, 9.4, -4, .55))]; C = lambda P: np.min([np.linalg.norm(P - V(*h[:3]), axis=-1) - h[3] for h in H_], 0); grown = lambda P: cut(raw_(P), C(P), .25); Hi = [(*onto(lambda P: cut(np.minimum(raw_(P), skullbone(P)), C(P), .25), h[:3], .1), h[3]) for h in H_]; E = lambda P: np.min([np.linalg.norm(P - V(*h[:3]), axis=-1) - h[3] * .60 for h in Hi], 0)
            f = lambda P: cut(join(skullbone(P), rootsof(P, U), .5), C(P), .3); lefteye = lambda P: np.maximum(eye(P), P[..., 0]); one = lambda P: np.min([cap(P * (-1, 1, 1), (4.6, 18.4 + i * 1.6, 1.2 + i * 3.0, .62), (6.2, 22.2 + i * 2.0, 3.6 + i * 3.6, .42), (6.4 - i * .5, 26.6 + i * 2.2, 8.8 + i * 4.0, .05)) for i in range(3)], 0); return dict(skull=[("bone", f), ("hide", grown), ("fire", lambda P: np.minimum(lefteye(P), E(P))), ("gold", lambda P: np.maximum(np.minimum(band(P), np.minimum(band2(P), keel(P))), P[..., 0] - .7)), ("ray", one)], jaw=[("bone", lambda P: join(jawbone(P), rootsof(P, L, .6, -1.8), .5))], U=U, L=L)
        # C: no nose, no lips: a mouth from the brow to the chin, and its teeth lie between each other like fingers
        g = lambda y: lin(y, (-14, 0), (-12, .30), (-4, .62), (3, .85), (9, .70), (13, .42), (15.6, 0)); line = lambda y: .30 * np.sin(y * .62) * lin(y, (-12, 0), (-6, 1), (10, 1), (15, 0))
        slit = lambda P: np.maximum(np.abs(P[..., 0] - line(P[..., 1])) - g(P[..., 1]), P[..., 2] + 7.0); lip = lambda P: np.min([cap(P, *[(line(y) + e * (g(y) + .75), y, z, r) for y, z, r in ((15.6, -9.6, .3), (12.0, -11.0, .85), (7, -10.9, 1.1), (2.5, -10.8, 1.05), (-.6, -10.9, .8))]) for e in (-1, 1)], 0); jlip = lambda P: np.min([cap(P, *[(line(y) + e * (g(y) + .65), y, z, r) for y, z, r in ((-1.4, -11.0, .85), (-5.2, -11.5, .95), (-8.5, -12.3, .95), (-11.5, -12.9, .6), (-14.2, -13.1, .2))]) for e in (-1, 1)], 0)
        def comb(lo, hi, n, zf):
            K = []
            for i in range(n): y = lo + (hi - lo) * (i + .5) / n; e = 1 if i % 2 else -1; G = float(g(y)); L_ = (1.15, 1.6, 1.3, 1.9)[i % 4] * (G + .55); c = float(line(y)); K.append(((c + e * (G + .75), y + .1, zf(y) + .3, .52), (c + e * .15, y, zf(y) - .75, .36), (c - e * (L_ - G) * .55, y - .12, zf(y) - .55, .04)))
            return lambda P: np.min([cap(P, *k) for k in K], 0)
        zf = lambda y: lin(y, (-14, -13.2), (-5, -12.4), (0, -11.2), (7, -11.4), (12, -11.3), (15, -9.8)); side = [(a + V(0, 0, 1.4), min(L_, 2.9), r_, le) for a, L_, r_, le in U if a[2] > -8.4]; sideL = [(a + V(0, 1.0, 1.4), min(L_, 2.6), r_, le) for a, L_, r_, le in L if a[2] > -8.0]
        low = lambda P: both(both(np.abs(P[..., 0]) - lin(P[..., 1], (-13, .5), (-9, 2.4), (-5, 3.0), (-1, 3.1)), (lin(P[..., 1], (-13, -12.9), (-6, -12.2), (-1, -11.7)) - P[..., 2] + np.abs(P[..., 0]) * .8) * .78, .2), both(P[..., 2] + 5.5, np.maximum(P[..., 1] + 1.0, -13 - P[..., 1]), .3), .3) * .86
        f = lambda P: join(cut(join(skullbone(P, nose=False), lip(P), .5), slit(P), .15), rootsof(P, side), .5); j = lambda P: join(cut(join(join(jawbone(P, .55), low(P), .4), jlip(P), .5), slit(P), .15), rootsof(P, sideL, .6, -1.8), .5); glow = lambda P: np.maximum(np.abs(P[..., 0] - line(P[..., 1])) - g(P[..., 1]) - .2, np.maximum(np.abs(P[..., 2] + 7.9) - .5, np.maximum(-P[..., 1] + .4, P[..., 1] - 13.4)))
        return dict(skull=[("bone", f), ("fire", lambda P: np.minimum(eye(P), glow(P))), ("teeth", comb(.2, 13.8, 13, zf)), ("gold", lambda P: np.minimum(band(P), np.minimum(band2(P), cap(P, (0, 16.4, -9.1, .5), (0, 18.4, -7.2, .72), (0, 21.0, -4.2, .5), (0, 23.4, 1.0, .3))))), ("ray", rays)], jaw=[("bone", j), ("fire", lambda P: np.maximum(np.maximum(np.abs(P[..., 0] - line(P[..., 1])) - g(P[..., 1]) - .15, np.abs(P[..., 2] + 8.8) - .5), np.maximum(-P[..., 1] - 11.5, P[..., 1] + 1.4))), ("teeth", comb(-12.8, -1.4, 10, zf))], U=side, L=sideL)
    def build(s, B, open_=0):
        C = s.clay(); lk = lookbone(); J = lambda *p: s.jaw(*p); RJ = s.R @ s.O; F = Wedge.faces
        solid = [p for p in C["skull"] if p[0] != "ray"]; S = Clay(solid); V_, T = S.mesh((-9.5, -2, -15), (9.5, 30.5, 24), .85, int(F["skull"] * 1.62)); S.dress(B, "skull", V_, T, s, s.R, s.k, lk)
        S = Clay(C["jaw"]); V_, T = S.mesh((-7.5, -15.5, -16), (7.5, 11, 5), .75, int(F["jaw"] * 1.7)); S.dress(B, "jaw", V_, T, J, RJ, s.k, lk)
        for R, tab, sg, b, pl, rot, ot in ((C["U"], ARC, -1, "skull", s, s.R, 0), (C["L"], JARC, 1, "jaw", J, RJ, 1)):                                  # the rows as cut-out strips that follow the gum; the great ones stand as bodies
            small, big = [t for t in R if t[1] < 5], [t for t in R if t[1] >= 5]; S = Clay([("tooth", lambda P, t=small, g=sg: needles(P, t, g))]); ts = np.linspace(-.95, .95, 9); lo, hi = -.2 * sg, 4.7 * sg; G = [[along(tab, t) + V(0, y, -.12 * abs(y - lo) - .1) for t in ts] for y in (lo, hi)]; Vs = np.array([p for r in G for p in r]); m = len(ts); nv = {}
            for i in range(2 * m): a = along(tab, min(.95, ts[i % m] + .06)) - along(tab, max(-.95, ts[i % m] - .06)); n = np.array((-a[2], 0, a[0])); n = n if n @ (Vs[i] - V(0, Vs[i][1], -5)) > 0 else -n; nv[i] = nrm_(n)
            S.dress(B, b, Vs, [[i, i + 1, i + 1 + m, i + m] for i in range(m - 1)], pl, rot, s.k, lk, 6.5, 1.0, 2.4, hole=True, two=True, NV=nv)
            for a, L, r, le in big: B.loft(b, [pl(*(a - V(0, sg * 1.3, -.4))), pl(*(a + V(le * .4, sg * L * .5, -.11 * L))), pl(*(a + V(le, sg * L, .02 * L)))], [r * 2.0 * s.k, r * 1.6 * s.k, .08], toothpaint(), None, 4, s.dirv(0, 0, -1), turn=0, solid=False)
        for e in (-1, 1) if s.kind != "B" else (-1,): [B.loft("skull", [s(e * 4.5, 18.0 + i * 1.6, 1.0 + i * 3.0), s(e * (6.2 + i * .1), 22.2 + i * 2.0, 3.6 + i * 3.6), s(e * (6.4 - i * .5), 26.6 + i * 2.2, 8.8 + i * 4.0)], np.array((1.7, 1.1, .1)) * s.k, goldpaint(.64), np.array((1.0, .7, .1)) * s.k, 4, s.dirv(e, 0, 0), turn=0, solid=False) for i in range(3)]       # what is left of the sun's rays, swept back
        B.occ.append(("skull", s.R, s(0, 0, 0), np.array((-3.6, 6, -4)) * s.k, np.array((3.6, 18, 6)) * s.k)); return s
if __name__ == "__main__":
    from PIL import Image
    for x in [a for a in sys.argv[1:] if a in "ABC"] or list("ABC"):
        B = Body((-20, -20, -24), (20, 40, 34), .8); s = Wedge(V(0, 0, 0), np.eye(3), 1.0, x); s.build(B); B.paint(); print(x, "faces", len(B.quads), {b: sum(q.bone == b for q in B.quads) for b in ("skull", "jaw")}, "texels", B.texels()); h = s.hinge; op = rx(4 if x == 'C' else 9); T = {"skull": (np.eye(3), np.zeros(3)), "jaw": (op, h - op @ h)}; T2 = {**T, "jaw": (rx(-14), h - rx(-14) @ h)}
        Image.fromarray(np.concatenate([scene(B.quads, b, y, p, 15, 520, 760, (0, 7.5, c), None, 2, (58, 54, 58)) for y, p, c, b in ((180, 2, 0, T), (148, 5, 2, T), (92, 3, 4, T), (205, -16, 2, T2))], 1)).save(f"/tmp/skull_{x}.png")
