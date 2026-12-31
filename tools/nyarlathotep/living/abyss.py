"""His head, fifth design (his words, 2026-12-30: angler, viperfish, giant abyssal eyes, no insect, still a skull, eyes void and cold; then, 23:53: "less on the nose, especially no lure light").
So nothing of a fish is quoted. What is left of the deep is proportion: sockets far too large, a jaw a little too long, teeth that never quite close. A king's skull, narrow and drawn out backwards, with a seam of gold along the crest.
Same measure as before: neck hole at 0, face to -z.        python3 abyss.py: /tmp/abyss.png"""
import sys
from king import *
from clay import *
EYE_, ER = V(4.5, 11.9, -5.9), 4.35; LOOK_ = unit(V(.60, -.06, -.80)); HINGE = V(0, 4.6, 2.6)
COLD = hx("010206", "071222", "143654", "4a86ac", "b0daf0", "f4fbff")                             # the light of deep water: his. Fire belongs to the other one
SNOUT = ((1.4, -11.9), (5, -12.2), (8, -11.9), (12, -11.0), (15, -8.6), (18, -3.6)); WIDE = ((1.4, 3.3), (5, 3.5), (8, 3.8), (12, 4.6), (15, 5.2), (18, 4.4), (21, 2.8))
def brain(P):
    """the head behind the eyes: a fish's, high and narrow, drawn out backwards"""
    X = np.abs(P[..., 0]); a, b = V(0, 12.4, -3.0), V(0, 21.6, 25.0); e = b - a; L = np.linalg.norm(e); u = e / L; t = (P - a) @ u; q = P - a - np.clip(t, 0, L)[..., None] * u; up = V(0, u[2], -u[1]); y = q @ up; k = t / L; r = lin(k, (-.2, 5.0), (0, 5.6), (.20, 5.9), (.42, 5.0), (.66, 3.5), (.86, 1.9), (1, .4)); d = np.maximum(X * 1.16, X * .80 + np.abs(y - .6) * .60) - r
    d = d + .6 * np.exp(-((np.abs(y - .2) - r * .38) / .6) ** 2) * sm(X, .5, 2) * sm(k, .05, .25) * sm(k, .98, .8); return np.maximum(d, np.maximum(-t - 3, t - L)) * .80
def snout(P):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; d = both(x - lin(y, *WIDE), (lin(y, *SNOUT) - z + x * .92) * .73, .25); return both(both(d, z - 3.0, .5), np.maximum(1.5 - .10 * (z + 12) - y, y - 21), .35) * .86
def upperbone(P):
    Q = half(P); d = join(brain(P), snout(P), .9); eye = np.linalg.norm(Q - EYE_, axis=-1)
    d = cut(d, np.minimum(orbit(P), orbit(P, 0, 1.8)), .25); d = cut(d, ball(Q, (5.2, 5.2, -1.6), (2.0, 3.0, 4.2)), .5); d = cut(d, ball(Q, (7.0, 16.6, 5.0), (1.7, 2.6, 5.0)), .6)
    ax = (Q - EYE_) @ LOOK_; d = join(d, np.maximum((np.abs(orbit(P) - .35) + np.abs(ax - .6) * .8 - .62) * .75, (1.9 - Q[..., 0]) * .8), .5)                                       # a rim round the hole
    d = join(d, beam(Q, (0, 10.7, -12.0, 1.4, 1.5), (2.2, 12.9, -11.6, 2.0, 1.7), (5.0, 15.6, -9.6, 2.2, 1.7), (7.8, 17.8, -4.4, 1.7, 1.5), (8.8, 20.0, 5.0, .15, .15)), .5)          # the brow lies low across it
    d = join(d, beam(Q, (1.9, 5.6, -10.9, .7, .8), (4.4, 6.5, -9.3, 1.5, 1.5), (7.0, 7.9, -5.6, 1.4, 1.7), (7.6, 10.4, -.6, .9, 1.4), (6.4, 13.0, 4.6, .6, .9)), .4)
    d = join(d, beam(Q, (0, 2.6, -11.9, 1.2, 1.1), (2.4, 2.4, -10.2, 1.1, 1.1), (3.6, 2.6, -6.4, .9, 1.1), (4.4, 3.2, -1.6, .7, 1.0)), .4)                                         # the ledge the teeth stand in                       # one long cheekbone
    d = cut(d, cap(Q, (.45, 8.6, -12.2, .30), (.95, 6.9, -11.7, .85), (1.25, 5.2, -11.2, .70)), .15)                                                                      # the nose of a skull, last of all so that nothing fills it
    return join(d, beam(Q, (4.8, 11.0, 2.6, 1.2, 2.0), (5.1, 6.8, 3.8, 1.0, 1.6), (5.1, 4.4, 3.0, 1.1, 1.0)), .5)                                                    # what the lower jaw hangs on
OUT = unit(np.cross(V(0, 1, 0), -LOOK_)); OUT = OUT if OUT[0] > 0 else -OUT; UPW = unit(np.cross(LOOK_, OUT)); UPW = UPW if UPW[1] > 0 else -UPW; LONG = unit(OUT * math.cos(math.radians(33)) + UPW * math.sin(math.radians(33))); SHORT = unit(np.cross(LOOK_, LONG)); SHORT = SHORT if SHORT[1] > 0 else -SHORT
def orbit(P, g=0.0, back=0.0):
    """the hole of the eye: long, slanting up and outwards, pointed at both ends"""
    X = half(P) - EYE_ + LOOK_ * back; a, b, c = X @ LONG, X @ SHORT, X @ LOOK_; q = np.sqrt((a / (4.9 + g)) ** 2 + (c / (4.6 + g)) ** 2) ** 1.5 + np.abs(b / (3.05 + g)) ** 1.75; return (q ** .62 - 1) * (3.6 + g)
def void(P): return orbit(P, -.15, 2.1)
def plates(P): Q = half(P); return np.min([beam(Q, (5.2, 12.6 - i * .8, 4.4 + i * 1.7, .7, 1.2), (5.9, 8.4, 7.4, .7, 1.9), (5.6, 3.8, 7.0, .6, 1.5), (4.6, .2, 4.8, .3, .5)) for i in range(1)], 0)          # gill covers, three behind each other
def gills(P): Q = half(P); d = cap(Q, (4.4, 11.0, 5.4, 1.4), (5.6, 6.6, 7.0, 1.9), (4.6, 1.4, 6.6, 1.3)); return d + .22 * np.sin(P[..., 1] * 5.2 + P[..., 2] * 2.6)
def underjaw(P):
    Q = half(P); d = beam(Q, (5.6, 5.8, 3.0, 1.2, 1.5), (6.0, 1.4, 2.6, 1.2, 2.9), (5.6, -2.4, -2.4, 1.3, 3.0), (4.3, -5.0, -8.0, 1.4, 2.7), (2.2, -6.6, -12.2, 1.6, 2.8), (0, -6.8, -13.4, 1.6, 2.9)); d = join(d, beam(Q, (1.0, -8.0, -12.6, 1.6, 1.8), (1.5, -11.0, -13.0, 1.0, 1.3), (1.7, -14.4, -12.4, .2, .2)), .6)
    return join(d, beam(Q, (5.4, .6, 3.0, .9, 1.4), (5.9, -2.2, 4.8, .6, .8), (6.0, -4.8, 7.4, .06, .06)), .5)
def ridge(z):
    """how high the crest stands at z"""
    y = np.linspace(8, 34, 400); d = brain(np.stack((0 * y, y, 0 * y + z), -1)); return float(y[np.nonzero(d < 0)[0].max()])
SEAM = [(0, ridge(z) - .12, z, w) for z, w in ((-4.5, .25), (-1, .55), (3, .7), (8, .65), (13, .55), (18, .4), (22, .2))]                                 # gold poured along the seam of the crest: all the crown there is
def throat(P): Q = P * (1, 1, 1); return both(ball(Q, (0, -2.2, -5.0), (4.3, 1.5, 10.0)), P[..., 1] + 1.6, .3)                        # the floor of the mouth, a taut skin
def FANG(e):
    """foot, along the way, point, thickness, which bone. Not the same left and right"""
    k = .35 * e; return [("jaw", (1.9, -4.4, -12.6), (2.5, -.6, -13.6), (2.6, 2.6, -13.5), (2.2 + k, 6.0 + k * 3, -12.5), .72), ("jaw", (3.6, -3.2, -8.4), (4.3, -.6, -9.0), (4.4, 1.4, -8.9), (4.1, 3.6 - k * 2, -8.0), .55),
        ("skull", (.75, 2.0, -11.9), (.85, .2, -12.4), (.85, -1.2, -12.3), (.6, -2.8 + k * 2, -11.8), .46), ("skull", (2.7, 2.2, -9.8), (3.0, -1.0, -11.0), (3.0, -3.6, -11.0), (2.5, -6.6 - k * 3, -9.8), .78), ("skull", (3.6, 2.4, -6.2), (3.8, .2, -7.0), (3.8, -1.4, -7.0), (3.5, -3.4 + k, -6.4), .52)]
def lookabyss(tone=.36, host=False):
    """host: somebody else looks out of the one eye, and he burns"""
    def look(nm, P, N, e, o):
        if nm == "void":                                                                       # nothing. And very far back in it, something cold
            X = half(P) - EYE_ + LOOK_ * 2.0; n = X / (np.linalg.norm(X, axis=-1, keepdims=True) + 1e-9); a = np.arccos(np.clip(n @ LOOK_, -1, 1)); g = .13 * np.exp(-(a / .36) ** 1.4) + .62 * np.exp(-(a / .062) ** 2); g = g * (X @ LOOK_ > 2.6); c = ramp(COLD, g * (.55 if host else 1)); hot = np.clip(1.5 * np.exp(-(a / .20) ** 2) + .42 * np.exp(-(a / .62) ** 2) + .25 * (fb(P, 1.1, 269, 2) - .5) * np.exp(-(a / .8) ** 2), 0, .84); return np.where(((P[..., 0] < 0) & bool(host) | (host > 1))[..., None], ramp(FIRE, hot), c), 0 * e, 0 * e
        if nm == "fire": r = fb(P, .5, 271, 2) - .5; return ramp(COLD, .84 + .3 * r - .30 * np.clip(o - .5, 0, 1)), 0 * e, 0 * e
        if nm == "gills": c, h, w = fibre(P[..., 1] * 3.4 + P[..., 2] * 1.7, P[..., 2], P, 9, 0, .40, .1); return mix(c, (20, 2, 6), np.clip(o - .2, 0, .8)), h, 1.6 + 0 * e
        if nm == "gold": c, h, w = gilt(P, .56); m = fb(warpP(P, 1.6, 1, 285), 2.4, 287, 3); k = sm(m, .47, .49)[..., None]; b_, hb, wb = bone(P, tone, (1, .5, .28), e, 0 * o, .2, 5); return b_ * (1 - k) + c * k, h, w
        if nm == "skin": c, h, w = hide(P, .30, seed=9); return c, h, w * 1.3
        c, h, w = bone(P, tone, (1, .5, .28), e, np.clip(o * 1.15 - .12, 0, 1), .30, 5); c = mix(c, ramp(BONE, .82 + .5 * (fb(P, 1.2, 273, 2) - .5)), sm(e, .18, .75) * .72); c = mix(c, (6, 7, 13), np.clip(o - .25, 0, 1) * .95)
        pat = fb(warpP(P, 3, 1.6, 275), 4.6, 277, 3) + .10 * sm(P[..., 2], 2, 16) + .10 * o - .14 * e; k = sm(pat, .715, .735); H, hh, hw = hide(P, .34 + .1 * e, seed=11); c = c * (1 - k[..., None]) + H * k[..., None]; h = h * (1 - k) + (hh + .5) * k; w = w * (1 - k) + 1.35 * hw * k; c = mix(c, (8, 4, 8), sm(np.abs(pat - .722), .016, 0) * .7)                              # black hide still sits on him in places, and shines
        x = np.sin(P[..., 2] * 1.5 + P[..., 1] * .5 + 3 * fb(P, 4, 279, 2)); h = h + .16 * x * (1 - k); st = sm(vein(P * (1, .8, .5), 6.5, 283), .012, .004); c = mix(c, (10, 6, 8), st * .85); return c, h - .4 * st, w + .15
    return look
class Abyss:
    """what king.py asks of a skull"""
    faces = dict(skull=250, jaw=84)
    def __init__(s, at, R, k, host=False): s.host = host; s.at, s.R, s.k = np.array(at, float), R, k; s.O = rx(-3); s.jaw = lambda *p: s(*(HINGE + s.O @ (np.array(p, float) - HINGE))); s.hinge = s(*HINGE)
    def __call__(s, *p): return s.at + s.R @ (np.array(p, float) * s.k)
    def back(s, P): return (P - s.at) @ s.R / s.k
    def dirv(s, *p): return s.R @ np.array(p, float)
    def build(s, B, open_=0):
        lk = lookabyss(host=s.host); J = lambda *p: s.jaw(*p); RJ = s.R @ s.O; k = s.k; F = Abyss.faces; near_black = None
        S = Clay([("bone", upperbone), ("void", void), ("plate", plates), ("gold", lambda P: cap(P, *SEAM))]); V_, T = S.mesh((-11.5, -6, -18), (11.5, 30, 27), .85, int(F["skull"] * 1.62), twin=True); S.dress(B, "skull", V_, T, s, s.R, k, lk, 6.2)
        S = Clay([("bone", underjaw), ("skin", throat)]); V_, T = S.mesh((-8.5, -16.5, -19), (8.5, 9, 12), .75, int(F["jaw"] * 1.7), twin=True); S.dress(B, "jaw", V_, T, J, RJ, k, lk, 6.2)
        for e in (-1, 1):
            for b, *p, r in FANG(e): m = s if b == "skull" else J; B.loft(b, [m(e * p[0][0], p[0][1] + (1.6 if b == 'skull' else -1.6), p[0][2] + .8)] + [m(e * x, y, z) for x, y, z in p[1:]], np.array((2.1, 1.7, 1.15, .07)) * r * k, glasspaint(), None, 4 if r > .7 else 3, s.dirv(0, 0, -1), turn=0, solid=False)
        g = np.random.default_rng(5)
        for tab, sg, b, pl, rot in ((((0, 1.9, -12.3), (2.3, 1.8, -10.4), (3.3, 1.9, -6.6), (4.2, 2.4, -1.8)), -1, "skull", s, s.R), (((0, -3.9, -13.7), (1.7, -3.8, -12.6), (3.6, -2.4, -8.6), (4.8, -.5, -3.0)), 1, "jaw", J, RJ)):
            R = [(along(tab, t), g.uniform(1.0, 2.5) * (1 - .3 * abs(t)), g.uniform(.30, .44), g.uniform(-.25, .25)) for t in np.linspace(-.94, .94, 27)]; S = Clay([("tooth", lambda P, R=R, sg=sg: needles(P, R, sg))]); ts = np.linspace(-.97, .97, 7); m = len(ts); Vs = np.array([along(tab, t) + V(0, y, .05) for y in (-.35 * sg, 2.9 * sg) for t in ts]); nv = {}
            for i in range(2 * m): a = along(tab, min(.97, ts[i % m] + .06)) - along(tab, max(-.97, ts[i % m] - .06)); n = np.array((-a[2], 0, a[0])); n = n if n @ (Vs[i] - V(0, Vs[i][1], -5)) > 0 else -n; nv[i] = nrm_(n)
            tl = lambda nm, P, N, e, o: ((lambda l: mix(ramp(hx("150e0c", "46362a", "857660", "bcb096", "e6dfc8"), .55 + .5 * l - .6 * o + .3 * e), (60, 20, 20), sm(o, .4, .8) * .6))(fb(P * (1, .16, 1), .45, 281, 2) - .5), 0 * e, 1.5 + 0 * e); S.dress(B, b, Vs, [[i, i + 1, i + 1 + m, i + m] for i in range(m - 1)], pl, rot, k, tl, 6.5, .9, 2.2, hole=True, two=True, NV=nv)
        if s.host:                                                                                # and it holds on to him with its roots
            up_ = lambda *p: onto(upperbone, p, .35); lo_ = lambda *p: onto(underjaw, p, .30)
            for b, m, L, w in (("skull", s, [V(-3, -1.5, 5), up_(-5.4, 4, 5.4), up_(-7.6, 9, 2), up_(-7.4, 13.4, -1.6), up_(-7.2, 12.8, -5.6), V(-4.8, 11.8, -7.4)], 2.3), ("skull", s, [V(-1.5, 0, 6), up_(-5, 9, 8), up_(-5, 16, 7), up_(-3.4, 21, 3), up_(-1.2, 21, -4), up_(.8, 17.6, -8.4)], 2.0), ("skull", s, [V(3, -1.5, 5), up_(5.2, 4.6, 5.6), up_(7.4, 9.4, 1.4), up_(7.2, 8.4, -5)], 1.7), ("jaw", J, [V(-3.4, 1.6, 4), lo_(-6.8, -1.6, 1), lo_(-6.0, -5.6, -5), lo_(-4.0, -8.0, -10), lo_(-1.6, -9.6, -13.6)], 1.8), ("jaw", J, [V(3.4, 1.6, 4), lo_(6.8, -2.4, 1.4), lo_(6.2, -4.4, -4)], 1.5)):
                n = len(L); B.loft(b, [m(*p) for p in L], np.linspace(w, .25, n) * k, hosepaint(.38, .9), None, 5, s.dirv(0, 0, -1), smooth=n + 1, solid=False)
        for c, h in ((s(0, 13, 0), (4.4, 5, 7)), (s(0, 8, -8), (2.4, 3.4, 4))): B.occ.append(("skull", s.R, c, -np.array(h) * k * .8, np.array(h) * k * .8))
        return s
def along(tab, t): Q = np.array(tab, float); Q = np.concatenate((Q[:0:-1] * (-1, 1, 1), Q)); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; return np.array([np.interp((t * .5 + .5) * a[-1], a, Q[:, i]) for i in range(3)])
def needles(P, R, sg): return np.min([cap(P, (*a, r), (*(a + V(le * .4, sg * L * .5, -.22 * L * .5)), r * .72), (*(a + V(le, sg * L, .02 * L)), .05)) for a, L, r, le in R], 0)
if __name__ == "__main__":
    from PIL import Image
    B = Body((-20, -20, -26), (20, 40, 34), .8); s = Abyss(V(0, 0, 0), np.eye(3), 1.0); s.build(B); B.paint(); print("faces", len(B.quads), {b: sum(q.bone == b for q in B.quads) for b in ("skull", "jaw")}, "texels", B.texels()); h = s.hinge; g = lambda a: {"skull": (np.eye(3), np.zeros(3)), "jaw": (rx(a), h - rx(a) @ h)}
    Image.fromarray(np.concatenate([np.concatenate([scene(B.quads, b, y, p, 15, 700, 800, (0, 9, c), None, 2, (46, 46, 54)) for y, p, c, b in r], 1) for r in (((180, 2, 0, g(0)), (146, 5, 0, g(0)), (92, 3, 2, g(0))), ((160, -14, 0, g(-26)), (118, 6, 0, g(-34)), (30, 10, 2, g(0))))], 0)).save("/tmp/abyss.png")
