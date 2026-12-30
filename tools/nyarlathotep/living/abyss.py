"""His head, fourth design (his word, 2026-12-30, 23:35: anglerfish, viperfish, giant abyssal eyes, nothing of an insect; 23:39: "it should still be a skull and the eyes should be void and cold"). Bare bone, still narrow, angular, strong and evil.
The bones of a viperfish in the measure of a king: fangs that do not fit into their own mouth, a lower jaw that stands out in front, orbits as big as the brow allows with nothing in them but cold, plates over the gills. His crown is a torn fin with rays of gold; where a pharaoh wears the serpent he wears a light on a stalk.
Same measure as before: neck hole at 0, face to -z.        python3 abyss.py: /tmp/abyss.png"""
import sys
from king import *
from clay import *
EYE_, ER = V(4.35, 12.4, -5.7), 4.35; LOOK_ = unit(V(.60, -.06, -.80)); HINGE = V(0, 4.6, 2.6)
COLD = hx("010206", "071222", "143654", "4a86ac", "b0daf0", "f4fbff")                             # the light of deep water: his. Fire belongs to the other one
SNOUT = ((3.6, -13.3), (6.5, -13.5), (9, -12.6), (12, -10.9), (16, -8.2), (20, -3.6)); WIDE = ((3.6, 2.7), (6, 3.0), (9, 3.2), (12, 3.9), (15, 5.0), (18, 4.6), (21, 3.0))
def brain(P):
    """the head behind the eyes: a fish's, high and narrow, drawn out backwards"""
    X = np.abs(P[..., 0]); a, b = V(0, 12.4, -2.5), V(0, 24.0, 19.5); e = b - a; L = np.linalg.norm(e); u = e / L; t = (P - a) @ u; q = P - a - np.clip(t, 0, L)[..., None] * u; up = V(0, u[2], -u[1]); y = q @ up; k = t / L; r = lin(k, (-.2, 5.6), (0, 6.0), (.25, 5.9), (.5, 4.6), (.75, 2.8), (1, .5)); d = np.maximum(X * 1.16, X * .80 + np.abs(y - .6) * .60) - r
    d = d + .6 * np.exp(-((np.abs(y - .2) - r * .38) / .6) ** 2) * sm(X, .5, 2) * sm(k, .05, .25) * sm(k, .98, .8); return np.maximum(d, np.maximum(-t - 3, t - L)) * .80
def snout(P):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; d = both(x - lin(y, *WIDE), (lin(y, *SNOUT) - z + x * .92) * .73, .25); return both(both(d, z - 3.0, .5), np.maximum(3.9 + .12 * (z + 13) * -1 - y, y - 20), .35) * .86
def upperbone(P):
    Q = half(P); d = join(brain(P), snout(P), .9); eye = np.linalg.norm(Q - EYE_, axis=-1)
    d = cut(d, np.minimum(orbit(P), orbit(P, 0, 1.8)), .2); d = cut(d, ball(Q, (5.6, 13.2, 4.6), (2.6, 2.3, 3.6)), .25); d = cut(d, ball(Q, (4.9, 6.4, 1.0), (2.0, 2.6, 4.2)), .5); d = cut(d, cap(Q, (.5, 10.6, -12.4, .3), (1.1, 9.4, -12.4, .62), (1.5, 8.6, -11.9, .3)), .2); d = cut(d, ball(Q, (7.4, 17.6, 3.6), (1.9, 1.8, 4.4)), .5)
    ax = (Q - EYE_) @ LOOK_; d = join(d, np.maximum((np.abs(orbit(P) - .45) + np.abs(ax - .8) * .75 - .85) * .75, (1.7 - Q[..., 0]) * .8), .4)                                                                                             # a heavy rim all round the hole
    d = join(d, beam(Q, (0, 10.8, -12.6, 1.3, 1.5), (2.2, 13.4, -11.7, 1.7, 1.5), (4.9, 16.2, -9.3, 1.8, 1.45), (7.7, 18.4, -4.0, 1.4, 1.3), (9.4, 23.4, 4.6, .12, .12)), .35)                     # the brow lies across the upper third of the eye: a round eye alone is only astonished
    d = join(d, beam(Q, (1.6, 7.9, -12.0, .6, .7), (3.9, 7.7, -10.2, .9, .9), (6.4, 8.0, -6.8, .8, 1.15), (7.8, 10.2, -2.2, .7, 1.2), (6.9, 14.0, 2.2, .6, .9)), .3)                          # the ring of thin bones below it
    d = join(d, beam(Q, (0, 5.0, -13.6, 1.2, 1.35), (2.3, 4.7, -11.6, 1.1, 1.3), (3.9, 4.8, -6.4, .9, 1.25), (5.0, 5.4, -.6, .7, 1.7), (5.5, 4.4, 3.4, .5, 1.2)), .4)                      # upper jaw, one long blade
    return join(d, beam(Q, (5.0, 11.0, 2.0, 1.3, 2.0), (5.4, 6.8, 3.6, 1.1, 1.6), (5.3, 4.2, 3.0, 1.2, 1.1)), .5)                                                    # what the lower jaw hangs on
OUT = unit(np.cross(V(0, 1, 0), -LOOK_)); OUT = OUT if OUT[0] > 0 else -OUT; UPW = unit(np.cross(LOOK_, OUT)); UPW = UPW if UPW[1] > 0 else -UPW; LONG = unit(OUT * math.cos(math.radians(24)) + UPW * math.sin(math.radians(24))); SHORT = unit(np.cross(LOOK_, LONG)); SHORT = SHORT if SHORT[1] > 0 else -SHORT
def orbit(P, g=0.0, back=0.0):
    """the hole of the eye: long, slanting up and outwards, pointed at both ends"""
    X = half(P) - EYE_ + LOOK_ * back; a, b, c = X @ LONG, X @ SHORT, X @ LOOK_; q = np.sqrt((a / (4.75 + g)) ** 2 + (c / (4.6 + g)) ** 2) ** 1.5 + np.abs(b / (3.75 + g)) ** 1.75; return (q ** .62 - 1) * (3.6 + g)
def void(P): return orbit(P, -.15, 2.1)
def plates(P): Q = half(P); return np.min([beam(Q, (5.2, 12.6 - i * .8, 4.4 + i * 1.7, .7, 1.2), (7.4 + .3 * i, 7.8 - i * .6, 6.4 + i * 2.4, .9, 2.0), (6.8 + .3 * i, 2.4 - i * .6, 6.0 + i * 2.6, .8, 1.6), (5.0, -2.4 - i * .4, 3.8 + i * 2.5, .3, .5)) for i in range(2)], 0)          # gill covers, three behind each other
def gills(P): Q = half(P); d = cap(Q, (4.4, 11.0, 5.4, 1.4), (5.6, 6.6, 7.0, 1.9), (4.6, 1.4, 6.6, 1.3)); return d + .22 * np.sin(P[..., 1] * 5.2 + P[..., 2] * 2.6)
def underjaw(P):
    Q = half(P); d = beam(Q, (5.4, 5.6, 3.2, 1.1, 1.3), (5.6, 1.6, 2.4, 1.0, 2.3), (4.9, -1.8, -3.0, 1.05, 2.3), (3.5, -3.7, -9.0, 1.1, 2.0), (1.4, -4.8, -14.4, 1.3, 2.0), (0, -4.9, -15.6, 1.3, 2.1)); d = join(d, beam(Q, (0, -5.6, -15.2, 1.4, 1.7), (0, -9.6, -14.9, 1.0, 1.3), (0, -14.6, -12.6, .2, .2)), .6)
    d = join(d, beam(Q, (5.4, .6, 3.0, .9, 1.4), (6.2, -2.6, 5.6, .6, .8), (6.6, -5.8, 9.6, .06, .06)), .5); return join(d, beam(Q, (2.6, -5.0, -11.0, .6, .5), (3.4, -7.4, -8.6, .4, .3), (3.4, -9.4, -5.0, .05, .05)), .4)
def throat(P): Q = P * (1, 1, 1); return both(ball(Q, (0, -2.2, -5.0), (4.3, 1.5, 10.0)), P[..., 1] + 1.6, .3)                        # the floor of the mouth, a taut skin
def lights(P): Q = half(P); return np.min([np.linalg.norm(Q - V(*p), axis=-1) - r for p, r in DOTS], 0)
def jawlights(P): Q = half(P); return np.min([np.linalg.norm(Q - V(*p), axis=-1) - r for p, r in JDOTS], 0)
DOTS = [(onto(upperbone, p, .05), r) for p, r in (((4.0, 7.0, -11.5), .34), ((6.4, 6.6, -8.6), .38), ((8.2, 7.6, -5.4), .42), ((9.4, 9.8, -1.8), .38), ((8.6, 13.4, 2.2), .32))]; JDOTS = [(onto(underjaw, p, .05), r) for p, r in (((3.2, -5.4, -14.6), .34), ((4.8, -5.0, -10.4), .38), ((5.8, -4.0, -6.0), .40), ((6.8, -2.0, -1.6), .36), ((7.2, 1.0, 1.4), .30))]
def FANG(e):
    """foot, along the way, point, thickness, which bone. Not the same left and right"""
    k = .4 * e; return [("jaw", (1.55, -4.0, -15.0), (2.5, 1.6, -16.6), (2.9, 6.4, -16.0), (2.7 + k, 11.6 + k * 2, -13.6), 1.0), ("jaw", (3.5, -3.0, -11.6), (4.9, .8, -12.8), (5.2, 3.8, -12.2), (5.0, 6.9 - k * 2, -10.6), .78), ("jaw", (4.6, -1.6, -7.4), (5.9, 1.0, -8.0), (6.1, 2.8, -7.6), (5.9, 4.6 + k, -6.6), .60),
        ("skull", (.62, 4.4, -13.6), (.8, 1.8, -14.4), (.8, .0, -14.3), (.55, -1.9 + k * 2, -13.6), .55), ("skull", (2.5, 4.6, -11.6), (2.9, .4, -13.0), (2.9, -3.2, -13.0), (2.4, -6.9 - k * 2, -11.4), .92), ("skull", (3.9, 4.6, -7.6), (4.3, 1.4, -8.8), (4.3, -.8, -8.9), (3.9, -3.2 + k, -8.0), .66), ("skull", (4.8, 4.8, -3.6), (5.0, 2.8, -4.4), (5.0, 1.4, -4.6), (4.7, 0, -4.2), .48)]
def lumepaint():
    def f(q): r = np.abs(q.v * 2 - 1); return ramp(COLD, .80 - .34 * r ** 2 - .25 * (fb(q.P, .8, 251, 2) - .5)) * 1.0, 0 * r, .6 + 0 * r
    m = mat(lambda q: f(q)[0], 6, True); return m
def lookabyss(tone=.36, eyes=None):
    base = None
    def look(nm, P, N, e, o):
        if nm == "void":                                                                       # nothing. And very far back in it, something cold
            X = half(P) - EYE_ + LOOK_ * 2.0; n = X / (np.linalg.norm(X, axis=-1, keepdims=True) + 1e-9); a = np.arccos(np.clip(n @ LOOK_, -1, 1)); g = .20 * np.exp(-(a / .34) ** 1.4) + .85 * np.exp(-(a / .085) ** 2); return ramp(COLD, g), 0 * e, 0 * e
        if nm == "fire": r = fb(P, .5, 271, 2) - .5; return ramp(COLD, .84 + .3 * r - .30 * np.clip(o - .5, 0, 1)), 0 * e, 0 * e
        if nm == "gills": c, h, w = fibre(P[..., 1] * 3.4 + P[..., 2] * 1.7, P[..., 2], P, 9, 0, .40, .1); return mix(c, (20, 2, 6), np.clip(o - .2, 0, .8)), h, 1.6 + 0 * e
        if nm == "skin": c, h, w = hide(P, .30, seed=9); return c, h, w * 1.3
        c, h, w = bone(P, tone, (1, .5, .28), e, np.clip(o * 1.15 - .12, 0, 1), .30, 5); c = mix(c, ramp(BONE, .82 + .5 * (fb(P, 1.2, 273, 2) - .5)), sm(e, .18, .75) * .72); c = mix(c, (6, 7, 13), np.clip(o - .25, 0, 1) * .95)
        pat = fb(warpP(P, 3, 1.6, 275), 4.6, 277, 3) + .10 * sm(P[..., 2], 2, 16) + .10 * o - .14 * e; k = sm(pat, .655, .675); H, hh, hw = hide(P, .34 + .1 * e, seed=11); c = c * (1 - k[..., None]) + H * k[..., None]; h = h * (1 - k) + (hh + .5) * k; w = w * (1 - k) + 1.35 * hw * k; c = mix(c, (8, 4, 8), sm(np.abs(pat - .662), .016, 0) * .7)                              # black hide still sits on him in places, and shines
        x = np.sin(P[..., 2] * 1.5 + P[..., 1] * .5 + 3 * fb(P, 4, 279, 2)); h = h + .16 * x * (1 - k); st = sm(vein(P * (1, .8, .5), 6.5, 283), .012, .004); c = mix(c, (10, 6, 8), st * .85); return c, h - .4 * st, w + .15
    return look
class Abyss:
    """what king.py asks of a skull"""
    faces = dict(skull=300, jaw=125)
    def __init__(s, at, R, k, kind=None): s.at, s.R, s.k = np.array(at, float), R, k; s.O = rx(-3); s.jaw = lambda *p: s(*(HINGE + s.O @ (np.array(p, float) - HINGE))); s.hinge = s(*HINGE)
    def __call__(s, *p): return s.at + s.R @ (np.array(p, float) * s.k)
    def back(s, P): return (P - s.at) @ s.R / s.k
    def dirv(s, *p): return s.R @ np.array(p, float)
    def build(s, B, open_=0):
        lk = lookabyss(); J = lambda *p: s.jaw(*p); RJ = s.R @ s.O; k = s.k; F = Abyss.faces; near_black = None
        S = Clay([("bone", upperbone), ("void", void), ("plate", plates)]); V_, T = S.mesh((-11.5, -6, -17), (11.5, 28, 23), .85, int(F["skull"] * 1.62), twin=True); S.dress(B, "skull", V_, T, s, s.R, k, lk, 6.2)
        S = Clay([("bone", underjaw), ("skin", throat)]); V_, T = S.mesh((-8.5, -16.5, -19), (8.5, 9, 12), .75, int(F["jaw"] * 1.7), twin=True); S.dress(B, "jaw", V_, T, J, RJ, k, lk, 6.2)
        for e in (-1, 1):
            for b, *p, r in FANG(e): m = s if b == "skull" else J; B.loft(b, [m(e * x, y, z) for x, y, z in p], np.array((2.1, 1.7, 1.15, .07)) * r * k, glasspaint(), None, 4, s.dirv(0, 0, -1), turn=0, solid=False)
        g = np.random.default_rng(5)
        for tab, sg, b, pl, rot in ((((0, 4.0, -14.0), (2.5, 4.0, -12.0), (4.1, 4.0, -6.6), (5.0, 4.2, -1.2)), -1, "skull", s, s.R), (((0, -3.2, -15.8), (1.6, -3.1, -14.8), (3.6, -2.2, -9.4), (5.0, -.3, -3.2)), 1, "jaw", J, RJ)):
            R = [(along(tab, t), g.uniform(1.0, 2.8) * (1 - .3 * abs(t)), g.uniform(.30, .44), g.uniform(-.25, .25)) for t in np.linspace(-.94, .94, 27)]; S = Clay([("tooth", lambda P, R=R, sg=sg: needles(P, R, sg))]); ts = np.linspace(-.97, .97, 9); m = len(ts); Vs = np.array([along(tab, t) + V(0, y, .05) for y in (-.35 * sg, 2.9 * sg) for t in ts]); nv = {}
            for i in range(2 * m): a = along(tab, min(.97, ts[i % m] + .06)) - along(tab, max(-.97, ts[i % m] - .06)); n = np.array((-a[2], 0, a[0])); n = n if n @ (Vs[i] - V(0, Vs[i][1], -5)) > 0 else -n; nv[i] = nrm_(n)
            tl = lambda nm, P, N, e, o: ((lambda l: mix(ramp(hx("1c100e", "5a4638", "a8a08a", "d8e2d2", "f4fff4"), .55 + .5 * l - .6 * o + .3 * e), (60, 20, 20), sm(o, .4, .8) * .6))(fb(P * (1, .16, 1), .45, 281, 2) - .5), 0 * e, 1.5 + 0 * e); S.dress(B, b, Vs, [[i, i + 1, i + 1 + m, i + m] for i in range(m - 1)], pl, rot, k, tl, 6.5, .9, 2.2, hole=True, two=True, NV=nv)
        # the crown: a fin
        K = [((0, 16.0, -8.6), (0, 21.5, -10.4)), ((0, 18.6, -5.0), (.2, 28.5, -5.6)), ((0, 20.0, -.8), (-.3, 32.6, .8)), ((0, 21.0, 3.4), (.3, 33.4, 7.6)), ((0, 22.2, 7.6), (-.2, 32.2, 14.0)), ((0, 23.2, 11.8), (.2, 29.8, 19.6)), ((0, 23.8, 15.6), (0, 27.2, 23.6))]; W = [(V(*a), V(*b)) for a, b in K]
        for i, (a, b) in enumerate(W): m = (a + b) / 2 + V((-1) ** i * .25, 0, -.8); L = [a - (b - a) * .10, m, b]; L = L if i != 4 else [L[0], m, m + (b - m) * .25]; B.loft("skull", [s(*p) for p in L], np.array((1.5, .95, .10 if i != 4 else .7)) * k, leafpaint() if i % 2 else goldpaint(.60), np.array((1.9, 1.2, .1 if i != 4 else .8)) * k, 4, s.dirv(0, 0, -1), turn=0, solid=False)
        for i in range(6): (a, b), (c, d) = W[i], W[i + 1]; t = (.72, .86, .80, .52, .70, .84)[i]; B.sheet("skull", [s(*p) for p in (a, c, c + (d - c) * t, a + (b - a) * t)], finpaint(), 5.4, s.dirv(1, 0, 0))
        # the lure
        C = curve_([V(0, 15.6, -9.2), V(.3, 21.0, -13.4), V(1.0, 23.8, -19.0), V(1.6, 21.6, -23.4)], 6); B.loft("skull", [s(*p) for p in C], np.array((1.5, 1.05, .85, .75, .65, .8)) * k, biopaint(.42), None, 5, s.dirv(1, 0, 0), solid=False); q = C[-1]; B.loft("skull", [s(*(q + p)) for p in (V(0, .7, 0), V(0, -.4, -.1), V(.05, -2.0, -.3), V(.1, -3.5, -.2))], np.array((.8, 2.2, 2.5, .5)) * k, lumepaint(), None, 6, s.dirv(0, 0, -1), turn=0, solid=False)
        for i in range(4): a = i * 1.7; p = q + V(math.cos(a) * .6, -3.0, math.sin(a) * .6); B.loft("skull", [s(*p), s(*(p + V(math.cos(a) * 1.1, -2.2, math.sin(a) * 1.1))), s(*(p + V(math.cos(a + .6) * 1.0, -4.4 - i * .5, math.sin(a) * .8)))], np.array((.45, .3, .06)) * k, hosepaint(.42, .6), None, 3, s.dirv(0, 0, -1), solid=False)
        for e in (-1, 1): B.loft("jaw", [J(e * .6, -7.0, -14.8), J(e * 1.5, -11.4, -15.4), J(e * 1.0, -16.0 - e, -14.0)], np.array((.6, .45, .06)) * k, hosepaint(.40, .6), None, 3, s.dirv(0, 0, -1), solid=False)                                                    # barbels
        for c, h in ((s(0, 13, 0), (4.4, 5, 7)), (s(0, 8, -8), (2.4, 3.4, 4))): B.occ.append(("skull", s.R, c, -np.array(h) * k * .8, np.array(h) * k * .8))
        return s
def along(tab, t): Q = np.array(tab, float); Q = np.concatenate((Q[:0:-1] * (-1, 1, 1), Q)); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; return np.array([np.interp((t * .5 + .5) * a[-1], a, Q[:, i]) for i in range(3)])
def needles(P, R, sg): return np.min([cap(P, (*a, r), (*(a + V(le * .4, sg * L * .5, -.22 * L * .5)), r * .72), (*(a + V(le, sg * L, .02 * L)), .05)) for a, L, r, le in R], 0)
if __name__ == "__main__":
    from PIL import Image
    B = Body((-20, -20, -26), (20, 40, 34), .8); s = Abyss(V(0, 0, 0), np.eye(3), 1.0); s.build(B); B.paint(); print("faces", len(B.quads), {b: sum(q.bone == b for q in B.quads) for b in ("skull", "jaw")}, "texels", B.texels()); h = s.hinge; g = lambda a: {"skull": (np.eye(3), np.zeros(3)), "jaw": (rx(a), h - rx(a) @ h)}
    Image.fromarray(np.concatenate([np.concatenate([scene(B.quads, b, y, p, 15, 700, 800, (0, 9, c), None, 2, (46, 46, 54)) for y, p, c, b in r], 1) for r in (((180, 2, 0, g(0)), (146, 5, 0, g(0)), (92, 3, 2, g(0))), ((160, -14, 0, g(-26)), (118, 6, 0, g(-34)), (30, 10, 2, g(0))))], 0)).save("/tmp/abyss.png")
