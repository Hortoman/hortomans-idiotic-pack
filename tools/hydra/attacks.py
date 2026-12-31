"""All it can do, body by body: 1 whole, 2 four-way mouth, 3 two heads, 4 open chest, R and L the twins, 5 their end. Each move: function(t) -> both halves, seconds, loop, and what the fight must know of it (strikes, road, held, events).
Everything goes through react.py, so no part moves without the others."""
import math
import numpy as np
import moves as V, react as RE, changes as C
from moves import St, S, out, bump, blend, wave, pair, each, cp, both, NECK, IX, PIV, D, WAIT, SQZ, FOUR, TWO, OPEN, LIE, LNECK, LCH, LOOK, GRAB, RING, fr, sin, cos, pi, unit, above, shifted, zero, On, Oc
import unborn as U
YAWS = ("bd0", "nk11", "nk10", "nk9", "nk8", "nk7", "nk6"); BODY = ("bd0", "bd1", "bd2", "bd3", "tl0", "tl1", "tl2")
def yaw(s, a): [s.turn(n, (0, 1, 0), a / len(YAWS)) for n in YAWS] if abs(a) > .01 else 0; return s
# ---- where necks can be: low and far, reared up, for a neck that is whole, parted, or on an opened body
rows = lambda zy: [(0, z, y, 0) for z, y in zy]
low_ = [(-196, 25), (-181, 28), (-164, 33), (-147, 40), (-131, 47), (-114, 52), (-98, 54), (-81, 53), (-61, 51)]; near_ = [(-150, 24), (-140, 33), (-127, 45), (-113, 57), (-101, 66), (-91, 69), (-83, 66), (-75, 59), (-61, 52)]; close_ = [(-124, 88), (-120, 103), (-112, 119), (-97, 128), (-80, 122), (-70, 107), (-68, 90), (-71, 72), (-61, 52)]; rear_ = [(-134, 126), (-121, 138), (-105, 147), (-88, 144), (-78, 129), (-76, 110), (-78, 91), (-76, 73), (-62, 56)]
def stance(zy, b, sd):
    base = U.rows(rows(zy), [47, 47, 48, 48, 45, 41, 34, 26, 18, 11, 7.5])
    if b in (1, 2): return St(sd, base)
    R = {q: [((q * (11 - i * 1.1) if i < 8 else 0) + (Oc[q][i][0] if b == 4 else 0), r[1], r[2], 0) for i, r in enumerate(base)] for q in (1, -1)}
    return St(sd, R, *(shifted(sd, Oc, zero, U.LEGS) if b == 4 else (None, None)), limp=1.)
BASE = {1: WAIT, 2: FOUR, 3: TWO, 4: OPEN}; LOW, NEAR, REAR, CLOSE = ({b: both(lambda sd: stance(z, b, sd)) for b in (1, 2, 3, 4)} for z in (low_, near_, rear_, close_))
def fix(P, b, t):
    def f(s, sd): s.lace = 0. if b == 4 else 1.; s.t = t; s.limp = 1. if b > 2 else s.limp; s.splay = s.splay if b == 2 else 0.
    return each(P, f)
def blow(s0, wind, hit, t, a, go, b, hold, back, jaw=40., rest=None, open_=True):
    """one head: draws back from a, flies at go, arrives at b, stays, comes home. jaws open on the way and shut where it arrives"""
    rest = rest if rest is not None else s0.jaw; w = S(t, a, go); x = out(t, go, b); h = S(t, b + hold, b + hold + back); P = blend(s0, wind, w * .92) if x <= 0 else blend(blend(s0, wind, .92), hit, x, wave(t, go, b, NECK, .006)); P = blend(P, s0, h, wave(t, b + hold, b + hold + back * .8, NECK, back * .016)) if h > 0 else P
    P.jaw = rest + (jaw - rest) * S(t, go - .12, go + .06) * (1 - out(t, b - .03, b + .04)) - rest * out(t, b - .03, b + .04) * (1 - h) if open_ else rest; P.nod += 3 * x * (1 - h); return P
def share(P, f): return {sd: f(P[sd], sd) for sd in (1, -1)}
M = {}          # body -> name -> (function, seconds, loop, facts)
def add(b, name, f, T, loop=0, joined=None, k=1., **info): M.setdefault(str(b), {})[name] = (f, T, loop, dict(joined=joined or {1: ("body", "neck"), 2: ("body", "neck"), 3: ("body",), 4: ("body",)}.get(b, ()), k=k, **info))
fr_ = lambda s: round(s * V.FPS)
# ---- legs for any body
def gait(b, T, A, lean=1., low=0.):
    def f(t):
        u = t / T; w = 2 * pi * u; P = cp(BASE[b]); lurch = sin(w) + .35 * sin(2 * w + .6)
        if low: P = pair(P, NEAR[b], low); [setattr(P[q], "arm", [x.copy() if hasattr(x, "copy") else x for x in BASE[b][q].arm]) or setattr(P[q], "leg", [x.copy() if hasattr(x, "copy") else x for x in BASE[b][q].leg]) for q in P]
        def g(s, sd):
            V.walkfeet(s, sd, u, A); s.p += np.array((3.2 * sin(w + .5), 2.2 * cos(2 * w), -4.5 * lurch)) * lean; s.bend("bd1", (0, 0, 1), 4.5 * lean * sin(w + .4)); s.bend("bd1", (0, 1, 0), 3.5 * lean * cos(w)); s.bend("bd0", (0, 1, 0), -3 * lean * cos(w - .4)); s.bend("bd3", (0, 1, 0), 4 * lean * cos(w + .5)); o = 0 if b < 3 else sd * .9
            [s.bend(f"nk{i}", (1, 0, 0), 1.2 * lean * sin(w - 1 - .16 * (11 - i) + o)) for i in range(12)]; [s.bend(f"tl{i}", (0, 1, 0), 7 * sin(w - i)) for i in range(3)]; s.jaw += (1 if b == 1 else 5) * (1 + sin(2 * w + o)); s.nod += 0
        return fix(each(P, g), b, t)
    return f
def spinfeet(b, sign, T=1.5, deg=38.):
    """turning on the spot: every foot walks round the middle, the neck looks where it wants to go before the body does"""
    def f(t):
        u = t / T; w = 2 * pi * u; P = cp(BASE[b])
        def g(s, sd):
            for k in ("ar", "lg"):
                ph, duty, h_ = V.GAIT[sd, k]; duty = .70; h_ = max(h_, 5); x = (u - ph) % 1; v = s.arm if k == "ar" else s.leg; a = (-.5 + x / duty if x < duty else .5 - S((x - duty) / (1 - duty), 0, 1)) * deg * duty * -sign; r = math.radians(a); p = v[0]; v[0] = np.array((p[0] * cos(r) + p[2] * sin(r), p[1] + (h_ * sin(pi * (x - duty) / (1 - duty)) if x > duty else 0), -p[0] * sin(r) + p[2] * cos(r))); v[1] = v[1] + a
            s.p += (2 * sin(w), 1.6 * cos(2 * w), 0); s.bend("bd1", (0, 0, 1), 3 * sin(w)); s.turn("bd0", (0, 1, 0), sign * 7); yaw(s, sign * 16); [s.turn(f"tl{i}", (0, 1, 0), sign * 6) for i in range(3)]
        return fix(each(P, g), b, t)
    return f, T, deg / fr_(T)
HEADS = {1: ("head",), 2: ("headR", "headL"), 3: ("headR", "headL"), 4: ("headR", "headL")}
def hits(a, b, names, p): return [dict(a=fr_(a), b=fr_(b), limb=n, power=p) for n in names]
def ev(*l): return [dict(frame=fr_(t), what=w) for t, w in l]
def single(b, wind, hit, yaw_=0., a=0., go=.75, at=.90, hold=.28, back=.85, jaw=42, splay=0., chat=.0, sides=None, inward=0.):
    def f(t):
        def g(s, sd):
            if sides and sd != sides: q = s.copy(); m = bump(t, go - .1, at + hold + .3); [q.bend(f"nk{i}", (1, 0, 0), -.9 * m) for i in range(12)]; [q.turn(n, (0, 1, 0), -sd * 1.2 * m) for n in YAWS]; return q
            q = blow(s, wind[b][sd], hit[b][sd], t, a, go, at, hold, back, jaw=jaw, rest=s.jaw); m = S(t, a, go) * (1 - S(t, at + hold, at + hold + back)); yaw(q, (yaw_ + sd * inward) * m)
            if chat: q.jaw = q.jaw + chat * S(t, a, a + .1) * (1 - S(t, go - .2, go - .12)) * abs(sin(pi * 8.5 * t))
            if b == 2: q.splay = s.splay + (splay - s.splay) * S(t, go - .15, go + .05) * (1 - out(t, at - .02, at + .05)) - s.splay * out(t, at - .02, at + .05) * (1 - S(t, at + hold, at + hold + back))
            push = out(t, go, at) * (1 - S(t, at + hold, at + hold + back)); q.p = q.p + np.array((0, -3, 8.)) * S(t, a, go) * (1 - push) * (1 - out(t, go, at)) + np.array((0, -2, -13.)) * push; return q
        return fix(share(cp(BASE[b]), g), b, t)
    return f, at + hold + back + .1
def sweep(b, frm, to, go=.8, end=1.35, back=.9, jaw=20, splay=0., counter=False):
    """the neck laid low to one side, dragged across the whole front"""
    def f(t):
        def g(s, sd):
            d = -1 if counter and sd < 0 else 1; dn = S(t, 0, go * .85); up = S(t, end + .15, end + .15 + back); q = blend(blend(s, LOW[b][sd], dn), s, up); x = S(t, go, end); yaw(q, d * (frm * dn * (1 - x) + to * x) * (1 - up)); q.jaw = s.jaw + (jaw - s.jaw) * dn * (1 - up); q.p[0] += d * -9 * bump(t, go - .1, end + .3) * np.sign(to); q.bend("bd1", (0, 0, 1), d * 6 * bump(t, go - .1, end + .3) * np.sign(to)); q.splay = s.splay + (splay - s.splay) * dn * (1 - up) if b == 2 else 0
            [q.bend(f"nk{i}", (0, 1, 0), -d * 1.6 * bump(t, go, end) * np.sign(to)) for i in range(6)]; return q
        return fix(share(cp(BASE[b]), g), b, t)
    return f, end + .25 + back
def paw(b, sd0, go=.55, end=.80):
    """the arm that is too close to you: up, across the ground in front of the chest, back under the weight"""
    def f(t):
        P = cp(BASE[b])
        def g(s, sd):
            up, x, bk = S(t, .05, go - .05), S(t, go, end), S(t, end + .15, end + .75); s.p[0] += -sd0 * 7 * up * (1 - bk); s.bend("bd1", (0, 0, 1), sd0 * 7 * up * (1 - x)); [s.turn(n, (0, 1, 0), sd0 * 2.0 * bump(t, .1, end + .5)) for n in YAWS]; [s.bend(f"nk{i}", (1, 0, 0), -1.0 * up * (1 - bk)) for i in range(12)]
            if sd == sd0: h = s.arm[0].copy(); A_, B_ = h + (sd * 26, 34, 4), np.array((-sd * 22, 7., -88.)); mid = np.array((sd * 34, 12, -92.)); p = h * (1 - up) + A_ * up if t < go else (1 - x) ** 2 * A_ + 2 * x * (1 - x) * mid + x * x * B_; s.arm[0] = p * (1 - bk) + h * bk + np.array((0, 9 * sin(pi * bk), 0))
        return fix(each(P, g), b, t)
    return f, end + .9
LIMB_ = V.LIMB
def mule(b, sd0, go=.5, end=.74):
    """the leg goes straight back and mows round to its own side: the whole quarter behind that hip"""
    def f(t):
        P = cp(BASE[b])
        def g(s, sd):
            up, x, bk = S(t, .05, go - .04), out(t, go, end), S(t, end + .15, end + .7); s.p += np.array((-sd0 * 5, 3, -9.)) * up * (1 - bk); s.bend("bd1", (1, 0, 0), 5 * up * (1 - bk)); s.turn("bd3", (0, 1, 0), sd0 * 16 * up * (1 - 2 * x) * (1 - bk)); [s.turn(n, (0, 1, 0), -sd0 * 5.5 * up * (1 - bk)) for n in YAWS]
            if sd == sd0: h = s.leg[0].copy(); hp = LIMB_[sd, 'lg'].p[0]; an = math.radians((-14 + 124 * x) if t >= go else -14 * up); rad = 62 + 26 * S(t, go - .12, go + .06); A_ = np.array((hp[0] + sd * rad * sin(an), 20. + 6 * bump(t, go, end), hp[2] + rad * cos(an))); p = h * (1 - up) + A_ * up; s.leg[0] = p * (1 - bk) + h * bk
        return fix(each(P, g), b, t)
    return f, end + .85
def belly(b, go=.75, end=.92):
    """who leans on it is leant on"""
    def f(t):
        P = cp(BASE[b])
        def g(s, sd):
            up, x, bk = S(t, 0, go), out(t, go, end), S(t, end + .35, end + 1.2); s.p[1] += 13 * up * (1 - x) - 17 * x * (1 - bk); s.bend("bd1", (1, 0, 0), -7 * up * (1 - x) + 2 * x * (1 - bk)); [s.bend(f"nk{i}", (1, 0, 0), (-1.6 * up * (1 - x) + 2.0 * x) * (1 - bk)) for i in range(12)]; s.jaw += 16 * bump(t, go, end + .5); s.arm[0][0] += sd * 10 * x * (1 - bk); s.leg[0][0] += sd * 8 * x * (1 - bk)
        return fix(each(P, g), b, t)
    return f, end + 1.3
def charge(b, wind=.95, T=1.0, n=2, way=9.6):
    """head down between the shoulders and everything it has behind it. it cannot turn, and it cannot stop"""
    end = wind + n * T * .62 + .1
    def f(t):
        w = S(t, 0, wind); r = S(t, wind, wind + .25) * (1 - S(t, end, end + .3)); u = max(0, t - wind) / (T * .62); P = pair(cp(BASE[b]), NEAR[b], w * (1 - S(t, end + .1, end + 1.0)))
        for q in P: P[q].arm, P[q].leg = BASE[b][q].copy().arm, BASE[b][q].copy().leg
        def g(s, sd):
            if r > 0: V.walkfeet(s, sd, u, 30 * r)
            a = 2 * pi * u; s.p += np.array((3 * sin(a), 4 * sin(2 * a), 10 * w * (1 - S(t, wind, wind + .2)) - 6 * r)) * (r if t > wind else 1); s.bend("bd1", (1, 0, 0), 4 * r * sin(a) - 3 * w * (1 - r)); paws = bump(t, .2, .5) + bump(t, .55, .85); s.arm[0][2] += (12 * paws if sd > 0 else 0); s.arm[0][1] += (8 * paws if sd > 0 else 0); yaw(s, sd * {3: 6, 4: 40}.get(b, 0) * w * (1 - S(t, end + .1, end + 1.0))); s.jaw = BASE[b][sd].jaw + 14 * r; stop = bump(t, end, end + .7); s.p[2] -= 10 * stop; s.bend("bd1", (1, 0, 0), 7 * stop); s.splay = s.splay
        return fix(each(P, g), b, t)
    road = lambda t: 16 * way * (S(t, wind, wind + .3) * .10 + max(0, min(1, (t - wind - .1) / (end - wind + .1))) * .82 + S(t, end, end + .5) * .08); return f, end + 1.15, road, end
def hurt(b, T=1.9):
    def f(t):
        P = cp(BASE[b]); e = 1 - S(t, .9, T - .1); j = bump(t, 0, .5)
        def g(s, sd): s.p += np.array((9 * sin(t * 7) * e * S(t, 0, .2), -9 * S(t, .1, .5) * e, 14 * j)); s.bend("bd1", (0, 0, 1), 8 * sin(t * 7 + .5) * e * S(t, 0, .2)); [s.bend(f"nk{i}", (0, 1, 0), 3.4 * sin(t * 7 - .16 * i) * e * S(t, 0, .2)) for i in range(12)]; [s.bend(f"nk{i}", (1, 0, 0), -2.6 * j) for i in range(12)]; s.jaw += 24 * j; s.nod += 4 * j
        return fix(each(P, g), b, t)
    return f, T
def crash(b, T=3.0):
    """it has run into something harder than itself: folds up behind its own head, sits, shakes it off"""
    def f(t):
        x, e = out(t, 0, .16), S(t, 1.9, T - .1); P = pair(cp(BASE[b]), NEAR[b], (1 - .0) * (1 - e))
        for q in P: P[q].arm, P[q].leg = BASE[b][q].copy().arm, BASE[b][q].copy().leg
        def g(s, sd): k = x * (1 - e); s.p += np.array((4 * sin(t * 5) * k, -13 * S(t, .15, .5) * (1 - e), -9 * k + 15 * bump(t, .1, .7))); [s.bend(f"nk{i}", (0, 1, 0), (8 if i % 2 else -8) * k * (1 - S(t, .3, 1.4)) + 2.5 * sin(t * 6 - .3 * i) * k) for i in range(12)]; s.bend("bd1", (1, 0, 0), 6 * k); s.jaw = BASE[b][sd].jaw + 22 * k * (1 - S(t, .5, 1.6)); s.nod += 10 * k * bump(t, 1.2, 1.9)
        return fix(each(P, g), b, t)
    return f, T
def roar(b, T=2.4):
    def f(t):
        r = S(t, .35, .65) * (1 - S(t, 1.7, 2.2)); P = pair(cp(BASE[b]), REAR[b], S(t, 0, .5) * (1 - S(t, 1.75, T - .05)) * .9)
        def g(s, sd): s.arm, s.leg = BASE[b][sd].copy().arm, BASE[b][sd].copy().leg; s.jaw = BASE[b][sd].jaw + 28 * r + 2 * r * sin(t * 31); s.nod += 7 * r; s.splay = s.splay + 14 * r; s.lash = 1. * r; [s.bend(f"nk{i}", (0, 1, 0), 2 * r * sin(t * 6 - .3 * i + (sd if b > 2 else 0))) for i in range(12)]; s.p[2] += 8 * r
        return fix(each(P, g), b, t)
    return f, T
def pant(b, T=2.8):
    def f(t):
        e = S(t, 0, .4) * (1 - S(t, T - .6, T - .05)); P = pair(cp(BASE[b]), NEAR[b], e); w = 2 * pi * t / .7
        def g(s, sd): s.arm, s.leg = BASE[b][sd].copy().arm, BASE[b][sd].copy().leg; s.p[1] += (-8 + 2.6 * sin(w)) * e; s.bend("bd0", (1, 0, 0), -2.6 * sin(w) * e); s.jaw = BASE[b][sd].jaw + (13 + 6 * sin(w)) * e
        return fix(each(P, g), b, t)
    return f, T
def down(b, L):
    """the legs go from under it. from here on you can climb"""
    return lambda t: fix(V.fall(cp(BASE[b]), L, t), b if b != 4 else 4, t)
def lying(L, b, T=3.):
    def f(t):
        P = cp(L); w = 2 * pi * t / T
        def g(s, sd): s.p[1] += .9 * sin(w); s.bend("bd0", (1, 0, 0), -.7 * sin(w)); s.jaw += 3 * bump(t, 1.2, 1.9); s.wt += np.array((0, 0, 9)) * bump(t, .8, 1.2)
        return fix(each(P, g), b, t)
    return f
def rise(L, b, T=2.6):
    """nobody has torn anything: up again, all at once, and whoever stands on it flies"""
    def f(t):
        x = S(t, .75, 1.75); P = pair(cp(L), BASE[b], x, {**wave(t, .7, 1.5, NECK, .03), **{n: S(t, .7, 1.45) for n in BODY}}); h = bump(t, 0, .75)
        def g(s, sd): s.p[1] -= 3.5 * h; s.p[1] += 9 * bump(t, 1.0, 1.7); s.bend("bd1", (0, 0, 1), 9 * bump(t, .9, 1.9) * sin(t * 9)); [s.bend(f"nk{i}", (0, 1, 0), 2.4 * bump(t, .8, 2.2) * sin(t * 9 - .3 * i)) for i in range(12)]; s.jaw += 20 * bump(t, 1.1, 2.1)
        return fix({q: above(s) for q, s in each(P, g).items()}, b, t)
    return f, T
# ---- caught: how it is held, and where
def seized(b, T, drop):
    """phase 2: all four jaws round you, shaken like a rat. phase 4: one head swings you over its shoulder into the chest"""
    def f(t):
        P = pair(cp(LOW[b]), REAR[b], S(t, .1, .7)); P = pair(P, BASE[b], S(t, T - .8, T - .05))
        def g(s, sd):
            s.arm, s.leg = BASE[b][sd].copy().arm, BASE[b][sd].copy().leg; k = S(t, .5, .8) * (1 - S(t, drop, drop + .25)); [s.bend(f"nk{i}", (0, 1, 0), 5.0 * k * sin(t * 11 - .25 * i)) for i in range(9)]; s.splay = (8 if t < drop else 26 * (1 - S(t, drop + .3, T - .3)) + 15 * S(t, drop + .3, T - .3)) if b == 2 else 0; s.jaw = 7 + 3 * abs(sin(t * 14)) * k if t < drop else 30 * (1 - S(t, drop + .3, T - .3)) + BASE[b][sd].jaw * S(t, drop + .3, T - .3); w = bump(t, drop - .35, drop + .4); [s.bend(f"nk{i}", (1, 0, 0), 3.0 * w) for i in range(4, 12)]; s.p[0] += 5 * k * sin(t * 11 + 1)
        return fix({q: above(s) for q, s in each(P, g).items()}, b, t)
    return f, T
def fed(T=4.6, drop=1.25):
    """over the shoulder, into the hollow; the ribs shut over you, chew three times, and spit"""
    def f(t):
        P = {}; o = cp(OPEN)
        for sd in (1, -1):
            s = o[sd]; up = S(t, 0, .55); ov = S(t, .5, drop); bk = S(t, drop + .25, drop + 1.1); q = blend(LOW[4][sd], REAR[4][sd], up) if sd > 0 else blend(LOW[4][sd], s, S(t, .1, .9)); q.arm, q.leg = s.arm, s.leg
            if sd > 0: [q.turn(f"nk{i}", (1, 0, 0), 9.5 * ov * (1 - bk)) for i in range(2, 11)]; [q.turn(f"nk{i}", (0, 1, 0), 3.0 * ov * (1 - bk)) for i in range(0, 8)]; q = blend(q, s, bk); q.jaw = 6 + 32 * bump(t, drop - .1, drop + .7) + s.jaw * bk
            ch = sum(bump(t, a, a + .42) for a in (drop + .3, drop + .8, drop + 1.3)); sp = bump(t, T - .95, T - .3); q.p[0] += -sd * 9.5 * ch * 1.0 + sd * 6 * sp; q.p[1] += 4 * ch * 0 - 5 * bump(t, T - 1.2, T - .8); q.arm = [q.arm[0].copy(), *q.arm[1:]]; [q.turn(f"nk{i}", (0, 1, 0), -sd * 1.2 * ch) for i in range(6, 12)]; q.bend("bd0", (1, 0, 0), -7 * sp + 4 * ch); q.mo = 36 * S(t, .3, drop) * (1 - S(t, drop + .2, drop + .4)) + 40 * sp; q.maw = S(t, drop + .25, drop + .45) * (1 - S(t, T - 1.2, T - .9)); q.mt = 2 * pi * 2.6 * t; P[sd] = q
        return fix({q: above(s) for q, s in P.items()}, 4, t)
    return f, T
def maw(go=.85, end=1.05):
    """the whole body thrown forward with the chest wide, and shut"""
    def f(t):
        P = cp(OPEN)
        def g(s, sd):
            w, x, bk = S(t, 0, go), out(t, go, end), S(t, end + .4, end + 1.25); [s.bend(f"nk{i}", (1, 0, 0), (-1.8 * w + 0.6 * x) * (1 - bk)) for i in range(12)]; yaw(s, sd * -24 * w * (1 - bk)); s.p += np.array((sd * (7 * w * (1 - x) - 15 * out(t, end - .02, end + .06) * (1 - bk)), 6 * w * (1 - x) - 9 * x * (1 - bk), 12 * w * (1 - x))); s.bend("bd0", (1, 0, 0), (-9 * w * (1 - x) + 6 * x) * (1 - bk)); s.jaw += 18 * w * (1 - x); s.mo = 40 * w * (1 - out(t, end - .02, end + .06)) - 26 * out(t, end - .02, end + .06) * (1 - bk)
        return fix(each(P, g), 4, t)
    road = lambda t: 16 * 4.6 * S(t, go - .05, end + .12); return f, end + 1.35, road
def inhale(T=3.6):
    def f(t):
        P = cp(OPEN); i = S(t, .5, 1.0) * (1 - S(t, 2.5, 2.8)); sn = out(t, 2.75, 2.85) * (1 - S(t, 3.0, T - .05))
        def g(s, sd): s.p[0] += sd * (6 * i - 11 * sn); s.p[1] += 3 * i - 3 * sn; s.bend("bd0", (1, 0, 0), -6 * i + 3 * sn); yaw(s, sd * -20 * i); [s.bend(f"nk{j}", (1, 0, 0), -1.5 * i) for j in range(4, 12)]; s.jaw += 20 * i + 2 * i * sin(t * 29); s.mo = 34 * i + 4 * i * sin(t * 23) - 26 * sn; s.p[0] += sd * 1.2 * i * sin(t * 26)
        return fix(each(P, g), 4, t)
    return f, T
def herd(go=.95, end=1.45):
    """phase 4, together at last: both heads go wide round you and close, and what is between them is brought home"""
    def f(t):
        def g(s, sd): dn = S(t, 0, go * .85); x = S(t, go, end); up = S(t, end + .1, end + 1.0); q = blend(blend(s, LOW[4][sd], dn), s, up); q.arm, q.leg = s.arm, s.leg; yaw(q, -sd * (58 * dn * (1 - x) - 14 * x) * (1 - up)); [q.turn(f"nk{i}", (0, 1, 0), sd * 5.5 * x * (1 - up)) for i in range(0, 5)]; q.jaw = s.jaw + 24 * dn * (1 - out(t, end - .05, end + .02)) * (1 - up); q.p[2] -= 6 * x * (1 - up); return q
        return fix(share(cp(OPEN), g), 4, t)
    return f, end + 1.1
def many(b, plan, T):
    """[(side, starts, yaw)]: heads that strike in turn, while the other is still on its way home"""
    def f(t):
        P = {}
        for sd in (1, -1):
            s = BASE[b][sd].copy(); q = s
            for side, a, y in plan:
                if side == sd and t >= a: z = blow(s, REAR[b][sd], LOW[b][sd], t - a, 0, .42, .55, .16, .5, jaw=40, rest=s.jaw); m = S(t - a, 0, .42) * (1 - S(t - a, .71, 1.21)); q = yaw(z, y * m) if t - a < 1.25 else q
            q.arm, q.leg = s.arm, s.leg; P[sd] = q
        return fix(P, b, t)
    return f, T
def scissor(b, go=.85, end=1.05):
    def f(t):
        def g(s, sd): dn = S(t, 0, go * .8); x = out(t, go, end); up = S(t, end + .3, end + 1.2); q = blend(blend(s, LOW[b][sd], dn), s, up); q.arm, q.leg = s.arm, s.leg; yaw(q, -sd * (50 * dn * (1 - x) - 22 * x) * (1 - up)); q.p[1] += -sd * 2 * x; [q.turn(f"nk{i}", (1, 0, 0), sd * 1.4 * x * (1 - up)) for i in range(6, 12)]; q.jaw = s.jaw + (12 - s.jaw) * dn * (1 - up) - 8 * out(t, end, end + .06) * (1 - up); q.p[1] -= 7 * dn * (1 - up); return q
        return fix(share(cp(BASE[b]), g), b, t)
    return f, end + 1.3
def hammer(b, go=.95, at=1.12, sides=(1, -1), lag=0.):
    """reared to its full height, then all of it comes down"""
    def f(t):
        def g(s, sd):
            if sd not in sides: return s
            u = t - (lag if sd < 0 else 0); up, x, bk = S(u, 0, go - .1), S(u, go, at) ** 1.6, S(u, at + .75, at + 1.7); q = blend(blend(s, REAR[b][sd], up), NEAR[b][sd], x); [q.bend(f"nk{i}", (1, 0, 0), -1.7 * up * (1 - x)) for i in range(5, 12)]; q = blend(q, s, bk); yaw(q, sd * {3: 7, 4: 31}.get(b, 0) * up * (1 - bk)); q.arm, q.leg = s.copy().arm, s.copy().leg; q.p += np.array((0, 7 * up * (1 - x) - 7 * x * (1 - bk), 9 * up * (1 - x))); q.jaw = s.jaw * (1 - x) + 2 * x * (1 - bk) + s.jaw * bk; q.splay = s.splay; return q
        return fix(share(cp(BASE[b]), g), b, t)
    return f, at + 1.8 + lag
# ==== the four bodies
for b in (1, 2, 3, 4):
    H = HEADS[b]; idle = {1: V.watch, 2: V.fouridle, 3: V.twoidle, 4: V.openidle}[b]; add(b, "idle", idle, {1: 5., 2: 4., 3: 5., 4: 4.}[b], 1, events=ev((1.2, "breath")))
    add(b, "walk", gait(b, 2.0, 21), 2.0, 1, pace=42 / .72 / 16 / 2.0, events=ev((.05, "step"), (.55, "step"), (1.0, "drag"), (1.5, "step"))); add(b, "run", gait(b, 1.0, 29, 1.25, .35), 1.0, 1, pace=58 / .72 / 16 / 1.0, events=ev((.02, "step"), (.27, "step"), (.5, "drag"), (.76, "step")))
    for n, sg in (("turn_r", -1), ("turn_l", 1)): f, T, w = spinfeet(b, sg); add(b, n, f, T, 1, turns=w, events=ev((.1, "step"), (.8, "step")))
    f, T = hurt(b); add(b, "stagger", f, T, events=ev((0., "pain"))); f, T = crash(b); add(b, "crash", f, T, k=1.3, open=[fr_(.3), fr_(2.4)], events=ev((0., "crash"), (.45, "thud"))); f, T = roar(b); add(b, "roar", f, T, events=ev((.45, "roar"))); f, T = pant(b); add(b, "pant", f, T, open=[2, fr_(2.4)], events=ev((.3, "gasp"), (1.0, "gasp"), (1.7, "gasp")))
    for sd, n in ((1, "paw_r"), (-1, "paw_l")): f, T = paw(b, sd); add(b, n, f, T, strikes=hits(.56, .82, ("hand" + V.TAG[sd],), 6), events=ev((.1, "grunt"), (.56, "swish")))
    for sd, n in ((1, "mule_r"), (-1, "mule_l")): f, T = mule(b, sd); add(b, n, f, T, behind=1, strikes=hits(.48, .78, ("foot" + V.TAG[sd],), 7), events=ev((.1, "grunt"), (.5, "swish")))
    f, T = belly(b); add(b, "belly", f, T, strikes=hits(.78, .95, ("belly",), 9), events=ev((.1, "breath"), (.93, "thud")))
    f, T, road, end = charge(b); add(b, "charge", f, T, road=road, strikes=hits(.98, end + .05, (*H, "belly"), 9), events=ev((.05, "grunt"), (.95, "roar"), (1.2, "step"), (1.5, "step"), (1.8, "step"), (end + .2, "drag")))
for b in (1, 2, 3, 4): f, T = single(b, REAR, CLOSE, go=.55, at=.68, hold=.25, back=.7, splay=24, inward={3: 6, 4: 62}.get(b, 0)); add(b, "nip", f, T, strikes=hits(.56, .74, HEADS[b], 7), events=ev((.05, "creak"), (.55, "swish"), (.70, "snap")), links=[fr_(1.2)])          # for who stands between the hands and the teeth
# ---- over you: who stands under the head has it above him. It comes down slowly, chattering, stops chattering, and then
over_ = [(-112, 112), (-110, 126), (-103, 141), (-90, 149), (-77, 143), (-70, 128), (-69, 110), (-71, 90), (-61, 52)]; HOVER = {b: both(lambda sd: stance(over_, b, sd)) for b in (1, 2, 3, 4)}; TIP_ = PIV[IX["hd"]] + V.F0 @ np.array((0, -2., -72.)); JO = ("nk10", "nk7", "nk4", "nk2")
def tips(s):
    R = s.world(); P = [None] * len(R)
    for i in range(len(R)): P[i] = s.p if V.PAR[i] < 0 else P[V.PAR[i]] + R[V.PAR[i]] @ (PIV[i] - PIV[V.PAR[i]])
    h = IX["hd"]; return P[h] + R[h] @ (TIP_ - PIV[h]), P
def head_to(s, goal, n=6):
    """the neck finds a way for the teeth to a place"""
    for _ in range(n):
        t, P = tips(s); e = np.array(goal, float) - t; L = np.linalg.norm(e)
        if L < .8: break
        e *= min(1, 26 / L); J = np.array([np.cross(a, t - P[IX[j]]) for j in JO for a in ((1., 0, 0), (0, 1., 0))]).T; q = np.clip(np.degrees(J.T @ np.linalg.solve(J @ J.T + 90 * np.eye(3), e)), -14, 14); [(s.turn(j, (1, 0, 0), q[2 * i]), s.turn(j, (0, 1, 0), q[2 * i + 1])) for i, j in enumerate(JO)]
    return s
UNDER = -106.          # how far before it the player stands who is right under it
def above_you(t, sd, b, drop=1.36, floor_=1.48, off=2.35):
    """where the teeth are: circling over his hair, lower and lower; still; down; and if he got away, after him along the ground"""
    x0 = sd * (15 if b > 2 else 0); c = S(t, .3, .7) * (1 - S(t, 1.1, 1.3)); d = out(t, drop, floor_); m = S(t, floor_ + .05, floor_ + .25) * (1 - S(t, off - .1, off + .1)); w = 2 * pi * t
    return np.array((x0 * (1 - .55 * d) + 9 * c * sin(w * 1.15) + (17 if b < 3 else 13) * m * sin(w * 1.5), smooth_(58 - 16 * S(t, .5, 1.25), 11., d) + 2.5 * m * abs(sin(w * 5)), UNDER + 7 * c * cos(w * 1.15) - 12 * m * sin(w * .9)))
smooth_ = lambda a, b, w: a * (1 - w) + b * w
def mince(b, T=3.2, drop=1.36, floor_=1.48, off=2.35):
    def f(t):
        def g(s, sd):
            up, dn, bk = S(t, 0, .45), out(t, drop, floor_), S(t, off, T - .08); q = blend(s, HOVER[b][sd], up) if bk <= 0 else blend(HOVER[b][sd], s, bk); q.arm, q.leg = [v.copy() for v in s.arm], [v.copy() for v in s.leg]; k = up * (1 - bk)
            q.p = q.p + np.array((0, 5 * up * (1 - dn) - 13 * dn, 9 * up * (1 - dn) + 2 * dn)) * (1 - bk); q.turn("bd1", (1, 0, 0), (4 * up * (1 - dn) - 5 * dn) * (1 - bk)); q.arm[0] = q.arm[0] + np.array((sd * 9 * k, 0, 6 * k))
            if t > .12 and k > .02: q = blend(q, head_to(q.copy(), above_you(t, sd, b), 8), min(1, k * 1.15))
            q.jaw = s.jaw * (1 - k) + k * (6 + 44 * S(t, drop - .1, drop) * (1 - out(t, floor_ - .02, floor_ + .05))); q.nod += 6 * k * (1 - dn); q.splay = (s.splay + (26 * S(t, .2, .8) * (1 - dn)) * k) if b == 2 else 0
            if b == 4: q.mo = 24 * k
            return q
        return fix(share(cp(BASE[b]), g), b, t)
    return f, T
def gnaw(b, T=3.3, let=2.55):
    """it has you by the head and shoulders, lifted off the ground, and goes on chattering. Two heads: each wants you"""
    def f(t):
        def g(s, sd):
            up, bk = S(t, .12, .75), S(t, let + .1, T - .08); q = blend(HOVER[b][sd], s, bk); q.arm, q.leg = [v.copy() for v in s.arm], [v.copy() for v in s.leg]; k = S(t, .1, .35) * (1 - S(t, let - .25, let)); w = 2 * pi * t; th = bump(t, let - .4, let + .35)
            q.p = q.p + np.array((0, -11 * (1 - up) + 3 * k * sin(w * 2.1), 7 * up * (1 - bk) - 9 * th)); q.turn("bd1", (1, 0, 0), -4 * (1 - up) + 4 * up * (1 - bk)); x = (sd * (10 + 9 * k * sin(w * 1.6)) if b > 2 else 13 * k * sin(w * 1.45)); q = blend(q, head_to(q.copy(), (x, smooth_(12, 52, up) + 7 * k * sin(w * 2.9 + (sd if b > 2 else 0)) - 16 * th, UNDER - 6 * k * cos(w * 1.45) - 22 * th), 8), 1 - bk); q.jaw = (7 if t < let else 38 * (1 - bk)) + s.jaw * bk; q.bend("hd", (0, 0, 1), 11 * k * sin(w * 1.45 + 1) * (sd if b > 2 else 1)); q.splay = (10 + 8 * k * abs(sin(w * 2.2))) * (1 - bk) + s.splay * bk if b == 2 else 0; return q
        return fix(share(cp(BASE[b]), g), b, t)
    return f, T
for b in (1, 2, 3, 4):
    f, T = mince(b); add(b, "mince", f, T, strikes=[], danger=[fr_(1.40), fr_(2.30)], events=ev((.05, "breath"), (1.36, "swish"), (1.5, "snap"), (2.4, "breath")), open=[fr_(2.35), fr_(3.1)])
    if b < 4: f, T = gnaw(b); add(b, "gnaw", f, T, held="mouth", release=fr_(2.55), events=ev((.05, "burst"), (.45, "bite1"), (.9, "bite1"), (1.35, "bite1"), (1.8, "bite1"), (2.25, "chew"), (2.55, "throw")))
# ---- 1: whole. one long neck, one long mouth
f, T = single(1, {1: V.SQZ}, LOW, go=1.15, at=1.29, hold=.75, back=1.0); add(1, "snap", f, T, strikes=hits(1.17, 1.36, HEADS[1], 9), events=ev((.75, "creak"), (1.13, "swish"), (1.31, "snap")), open=[fr_(1.45), fr_(2.6)])
f, T = single(1, REAR, LOW, go=.55, at=.68, hold=.12, back=.6); add(1, "peck", f, T, strikes=hits(.56, .72, HEADS[1], 6), events=ev((.05, "creak"), (.55, "swish"), (.70, "snap")), links=[fr_(1.1)])
for n, a in (("reap_r", 66), ("reap_l", -66)): f, T = sweep(1, a, -a); add(1, n, f, T, strikes=hits(.82, 1.34, HEADS[1] + ("neck",), 8), events=ev((.1, "breath"), (.82, "swish")))
f, T = hammer(1); add(1, "hammer", f, T, strikes=hits(.98, 1.16, HEADS[1] + ("neck",), 11), events=ev((.1, "creak"), (.95, "swish"), (1.13, "thud")), open=[fr_(1.2), fr_(2.1)])
f, T = hammer(1, 1.3, 1.45); add(1, "hammer_late", f, T, strikes=hits(1.32, 1.49, HEADS[1] + ("neck",), 11), events=ev((.1, "creak"), (1.3, "swish"), (1.46, "thud")), open=[fr_(1.55), fr_(2.4)])
add(1, "crack", V.crack, 5.8, events=ev((.42, "hit"), (1.05, "hit"), (1.65, "hit"), (2.0, "staples_head"), (2.5, "staples_head"), (3.15, "burst"), (3.2, "roar")))
# ---- 2: one mouth, four ways, two tongues
f, T = single(2, REAR, LOW, go=.95, at=1.1, hold=.75, back=.95, jaw=40, splay=36); add(2, "gape", f, T, strikes=[], danger=[fr_(.97), fr_(1.16)], events=ev((.05, "breath"), (.6, "roar"), (1.12, "snap")), open=[fr_(1.3), fr_(2.1)])
f, T = seized(2, 3.4, 2.2); add(2, "shake", f, T, held="mouth", release=fr_(2.25), events=ev((.1, "chew"), (.7, "bite1"), (1.2, "bite1"), (1.7, "bite1"), (2.22, "throw")))
f, T = single(2, REAR, LOW, go=.5, at=.63, hold=.12, back=.6, splay=26); add(2, "peck", f, T, strikes=hits(.51, .68, HEADS[2], 7), events=ev((.05, "creak"), (.5, "swish"), (.65, "snap")), links=[fr_(1.05)])
for n, a in (("reap_r", 66), ("reap_l", -66)): f, T = sweep(2, a, -a, go=.7, end=1.2, splay=34, jaw=30); add(2, n, f, T, strikes=hits(.72, 1.19, HEADS[2] + ("neck",), 9), events=ev((.1, "breath"), (.72, "swish")))
f, T = hammer(2, .85, 1.0); add(2, "hammer", f, T, strikes=hits(.88, 1.04, HEADS[2] + ("neck",), 11), events=ev((.1, "creak"), (.85, "swish"), (1.01, "thud")), open=[fr_(1.1), fr_(1.9)])
f, T = roar(2, 2.6); add(2, "scream", f, T, strikes=[], danger=[fr_(.7), fr_(1.6)], events=ev((.05, "breath"), (.5, "roar"), (.7, "scream"), (1.1, "scream"), (1.5, "scream")))
fx = lambda t: fix({q: above(s) for q, s in V.neck(t + 4.3).items()}, 2, t); add(2, "split", fx, 4.7, joined=(), k=.6, events=ev((.0, "tear"), (.2, "staples_neck"), (.9, "staples_neck"), (1.5, "staples_neck"), (2.6, "throw"), (2.7, "roar")))
# ---- 3: two heads, two minds
for sd, n in ((1, "peck_r"), (-1, "peck_l")): f, T = single(3, REAR, LOW, go=.6, at=.73, hold=.2, back=.75, sides=sd, yaw_=sd * 6); add(3, n, f, T, strikes=hits(.61, .78, ("head" + V.TAG[sd],), 7), events=ev((.05, "creak"), (.6, "swish"), (.75, "snap")), links=[fr_(1.2)])
f, T = many(3, [(1, 0, 6), (-1, .5, -6), (1, 1.25, 8), (-1, 1.75, -8)], 3.2); add(3, "pecks", f, T, strikes=[*hits(.43, .60, ("headR",), 6), *hits(.93, 1.10, ("headL",), 6), *hits(1.68, 1.85, ("headR",), 6), *hits(2.18, 2.35, ("headL",), 7)], events=ev((.42, "swish"), (.57, "snap"), (1.07, "snap"), (1.82, "snap"), (2.32, "snap")), open=[fr_(2.5), fr_(3.1)])
f, T = scissor(3, 1.1, 1.3); add(3, "scissor", f, T, strikes=hits(1.25, 1.35, HEADS[3], 9), events=ev((.1, "breath"), (1.1, "swish"), (1.32, "snap")), open=[fr_(1.45), fr_(2.25)])
f, T = many(3, [(1, 0, -26), (-1, .72, -7)], 2.1); add(3, "feint", f, T, strikes=hits(1.15, 1.32, ("headL",), 9), events=ev((.05, "creak"), (.42, "swish"), (.57, "click"), (1.14, "swish"), (1.29, "snap")))
f, T = hammer(3, .85, 1.0, lag=.55); add(3, "hammers", f, T, strikes=[*hits(.88, 1.04, ("headR", "neck"), 10), *hits(1.43, 1.59, ("headL", "neck"), 10)], events=ev((.1, "creak"), (1.01, "thud"), (1.56, "thud")), open=[fr_(1.7), fr_(2.6)])
for n, a in (("reap_r", 60), ("reap_l", -60)): f, T = sweep(3, a, -a, go=.7, end=1.2); add(3, n, f, T, strikes=hits(.72, 1.19, HEADS[3] + ("neck",), 8), events=ev((.1, "breath"), (.72, "swish")))
fx = lambda t: {q: above(s) for q, s in V.chest(t + 3.9).items()}; add(3, "split", fx, 6.1, joined=(), k=.6, events=ev((.05, "tear"), (.55, "laces"), (1.1, "burst"), (2.6, "throw"), (3.45, "inhale"), (5.0, "roar")))
# ---- 4: the heads have learnt to share, and there is a third mouth
f, T = herd(); add(4, "herd", f, T, strikes=[], danger=[fr_(1.0), fr_(1.5)], events=ev((.1, "breath"), (.95, "swish"), (1.45, "snap")))
f, T = fed(); add(4, "fed", f, T, held="maw", release=fr_(3.75), events=ev((.1, "chew"), (1.6, "bite2"), (2.1, "bite2"), (2.6, "bite2"), (3.7, "throw")))
f, T, road = maw(); add(4, "maw", f, T, road=road, strikes=hits(.87, 1.3, ("maw",), 12), events=ev((.1, "inhale"), (.85, "roar"), (1.08, "snap")), open=[fr_(1.25), fr_(2.2)])
f, T = inhale(); add(4, "inhale", f, T, strikes=[], danger=[fr_(2.74), fr_(2.92)], events=ev((.4, "inhale"), (1.5, "inhale"), (2.8, "snap")), open=[fr_(3.0), fr_(3.5)])
f, T = many(4, [(1, 0, 27), (-1, .28, -27), (1, 1.2, 25), (-1, 1.2, -25)], 2.7); add(4, "pecks", f, T, strikes=[*hits(.43, .60, ("headR",), 6), *hits(.71, .88, ("headL",), 6), *hits(1.63, 1.80, HEADS[4], 8)], events=ev((.57, "snap"), (.85, "snap"), (1.77, "snap")), open=[fr_(1.95), fr_(2.6)])
f, T = scissor(4, .95, 1.15); add(4, "scissor", f, T, strikes=hits(1.1, 1.2, HEADS[4], 9), events=ev((.1, "breath"), (.95, "swish"), (1.17, "snap")))
f, T = hammer(4, .8, .95, lag=.0); add(4, "hammers", f, T, strikes=hits(.82, .99, HEADS[4], 11), events=ev((.1, "creak"), (.96, "thud")), open=[fr_(1.05), fr_(1.9)])
def tearlow(t): a = S(t, 0, .9); L = {q: V.blend(LCH[q], OPEN[q], a) for q in (1, -1)}; P = V.tear(t - .3) if t > .9 else L; return each(P, lambda s, sd: setattr(s, "lace", 0.))
add(4, "split", tearlow, 8.1, joined=(), k=.5, place="tear", events=ev((.1, "tear"), (1.3, "burst"), (1.4, "throw"), (2.25, "thud"), (3.6, "twitch"), (5.7, "wail"), (7.0, "wail")))
# ==== one blow out of the other (T59, his order 2026-12-31: moves that allow for combinations). Without these it stood up to its full height after every blow and began again from there.
# `hammer_from_reap_r` is the hammer that begins where the neck lies when the sweep has gone by: no way home in between, and still so many seconds (warn) in which it can be read
FLOWS = {1: [("reap_r", "reap_l", .68), ("reap_l", "reap_r", .68), ("reap_r", "hammer", .70), ("reap_l", "hammer", .70), ("hammer", "snap", .70)],
         2: [("reap_r", "reap_l", .60), ("reap_l", "reap_r", .60), ("reap_r", "gape", .68), ("reap_l", "gape", .68), ("hammer", "gape", .68)],
         3: [("reap_r", "reap_l", .66), ("reap_l", "reap_r", .66), ("reap_r", "scissor", .68), ("reap_l", "scissor", .68), ("scissor", "hammers", .66)],
         4: [("scissor", "hammers", .66), ("scissor", "herd", .70), ("hammers", "herd", .70), ("pecks", "herd", .70)]}
LATE = {}
for _b in FLOWS: FLOWS[_b] += [("paw_r", "paw_l", .62), ("paw_l", "paw_r", .62), ("paw_r", "nip", .60), ("paw_l", "nip", .60), ("nip", "paw_r", .62)]          # close to it: hand, hand, teeth
FLOWS[1] += [("peck", "snap", .72), ("peck", "reap_l", .64)]; FLOWS[2] += [("peck", "gape", .70), ("peck", "reap_r", .62)]; FLOWS[4] += [("pecks", "scissor", .68)]
def flowing(b, one, two, warn, over=.46):
    fa, _, _, ia = M[str(b)][one]; fb, Tb, _, ib = M[str(b)][two]; last = max(h["b"] for h in ia["strikes"]) / V.FPS + (.38 if one == "pecks" or (b, one) == (1, "peck") else .12);          # the springs let a string of pecks end later than drawn
    first = (ib["danger"][0] if ib.get("danger") else min(h["a"] for h in ib["strikes"])) / V.FPS; t0 = max(0., first - warn); d = fr_(t0); LATE[str(b), f"{two}_from_{one}"] = d / V.FPS
    def f(t):
        P = fb(d / V.FPS + t)
        if t >= over: return P
        Q = fa(last + .4 * t); w = S(t, 0, over); return fix({s: blend(Q[s], P[s], w) for s in P}, b, d / V.FPS + t)
    i = {k: v for k, v in ib.items() if k not in ("strikes", "danger", "events", "open", "links")}; i["strikes"] = [{**h, "a": h["a"] - d, "b": h["b"] - d} for h in ib["strikes"]]
    if ib.get("danger"): i["danger"] = [q - d for q in ib["danger"]]
    if ib.get("open"): i["open"] = [q - d for q in ib["open"]]
    i["events"] = [{**e, "frame": max(1, e["frame"] - d)} for e in ib["events"] if e["frame"] - d > -5]; joined = i.pop("joined"); k = i.pop("k"); add(b, f"{two}_from_{one}", f, Tb - d / V.FPS, joined=joined, k=k, **i)
for _b, _l in FLOWS.items():
    for _q in _l: flowing(_b, *_q)
for b, L in ((2, LIE), (3, LNECK), (4, LCH)): add(b, "fall", down(b, L), 1.95, events=ev((.1, "pain"), (1.3, "thud"))); add(b, "lie", lying(L, b), 3., 1); f, T = rise(L, b); add(b, "rise", f, T, events=ev((.1, "creak"), (1.0, "throw"), (1.1, "roar")))
# ==== the twins: no head to hit, only two animals that hate everything, each other included
def twin(name, f, T, loop=0, **i): add("R", name, f, T, loop, k=1.1, **i); M.setdefault("L", {})[name] = M["R"][name]
def stand(t, T=2.4):
    w = 2 * pi * t / T; P = cp(LOOK)
    def g(s, sd): s.lace = 0; s.cord = 0; s.p[1] += 2.5 * sin(w); s.p[0] += 2 * sin(w * 2); [s.bend(f"nk{i}", (1, 0, 0), 2.0 * (sin(2 * w - .3 * i) + sin(.3 * i))) for i in range(12)]; [s.bend(f"nk{i}", (0, 1, 0), 1.6 * sin(w - .2 * i)) for i in range(12)]; s.jaw = 18 + 9 * sin(3 * w); s.t = 0; s.wt += np.array((14, 9, 20)) * sin(3 * w); s.maw = .30; s.mt = 2 * w
    return each(P, g)
twin("idle", stand, 2.4, 1, events=ev((.3, "breath")))
def gnash(P, k, ph):
    for s in P.values(): s.maw = k; s.mt = ph; s.mo = 6.
    return P
WALK_T, WALK_K, WALK_D = 1.5, .66, .62
def trot(t): return gnash(V.run(t * V.RUN_T / WALK_T, WALK_K, WALK_D, 13.), .45, 2 * pi * t / WALK_T)
def gallop(t): return gnash(V.run(t), .55, 2 * pi * t / V.RUN_T)
twin("walk", trot, WALK_T, 1, pace=2 * V.STEP * WALK_K / WALK_D / 16 / WALK_T, events=ev((0., "step"), (.75, "step"))); twin("run", gallop, V.RUN_T, 1, pace=V.RUN_STRIDE / 16 / V.RUN_T, events=ev((0., "gallop"), (.46, "gallop")))
def snatch(t, go=.42, end=.60):
    """in full run: jaws laid flat like mandibles, wide, then shut on what is there"""
    P = V.run(t); Q = {}
    for sd in (1, -1): s = P[sd]; g = S(t, .05, go) * (1 - S(t, end + .15, end + .75)); q = blend(s, GRAB[sd], g * .95); q.p, q.arm, q.leg = s.p, s.arm, s.leg; q.q[IX["bd1"]] = s.q[IX["bd1"]]; x = out(t, go, end); [q.turn(f"nk{i}", (1, 0, 0), (3.0 * g * (1 - x) - 2.3 * x * g)) for i in range(3, 12)]; q = blend(q, head_to(q.copy(), (0, 27, -152), 8), x * g) if x * g > .01 else q; q.jaw = s.jaw * (1 - g) + g * (48 * (1 - out(t, end - .04, end + .02)) + 1 * out(t, end - .04, end + .02)); q.t = 0; q.maw = .5; q.mt = 2 * pi * t / V.RUN_T; q.mo = 6 + 22 * S(t, .3, end); Q[sd] = q
    return Q
N3 = V.RUN_T * 1.5; twin("snatch", snatch, V.RUN_T * 2, road=lambda t: V.RUN_STRIDE * t / V.RUN_T, danger=[fr_(.42), fr_(.66)], strikes=[], events=ev((.05, "wail"), (.42, "swish"), (.6, "snap"), (.92, "gallop"), (1.4, "gallop")))
def swallow(t, T=3.4, drop=1.0):
    """over its own shoulder, into its own open back"""
    P = {}; w = 2 * pi * t / .8
    for sd in (1, -1):
        s = LOOK[sd].copy(); d = DROP[sd]; ov = S(t, 0, drop - .1); bk = S(t, drop + .35, drop + 1.3); q = blend(blend(GRAB[sd], d, ov), s, bk); q.arm, q.leg = s.arm, s.leg; q.jaw = 5 * (1 - S(t, drop - .1, drop)) + 36 * S(t, drop - .1, drop) * (1 - bk) + s.jaw * bk; ch = S(t, drop + .3, drop + .5) * (1 - S(t, T - .9, T - .7)); q.p[1] += 3.4 * ch * sin(w * 1.6); q.bend("bd1", (0, 0, 1), 7 * ch * sin(w * .8)); sp = bump(t, T - .85, T - .3); q.p[1] += -7 * bump(t, T - 1.1, T - .7) + 11 * sp; q.lace = 0; q.mo = 40 * S(t, .1, drop - .1) * (1 - S(t, drop + .12, drop + .30)) + 44 * sp; q.maw = 1.1 * ch; q.mt = 2 * pi * 2.8 * t; P[sd] = q
    return P
DROP = both(lambda sd: St(sd, *fr.twin(sd, 0, "drop", .4), jaw=20, limp=.6)); V.upright(DROP); twin("swallow", swallow, 3.4, held="back", release=fr_(2.85), events=ev((.1, "chew"), (1.3, "grind"), (1.5, "bite2"), (1.75, "grind"), (2.0, "bite2"), (2.25, "grind"), (2.45, "bite2"), (2.65, "grind"), (2.85, "throw")))
def whip(t, go=.6, end=.95):
    P = cp(LOOK)
    def g(s, sd): dn = S(t, 0, go * .8); x = S(t, go, end); up = S(t, end + .1, end + .8); q = blend(s, GRAB[sd], dn * (1 - up)); q.arm, q.leg = s.arm, s.leg; [q.turn(f"nk{i}", (0, 1, 0), sd * (-9 * dn * (1 - x) + 9 * x) * (1 - up)) for i in range(4, 12)]; [q.turn(f"nk{i}", (1, 0, 0), -1.5 * dn * (1 - up)) for i in (10, 9, 8, 7)]; q.jaw = 34 * dn * (1 - up) + s.jaw * up; q.lace = 0; return q
    return share(P, g)
twin("whip", whip, 1.85, strikes=hits(.61, .96, ("head", "neck"), 7), events=ev((.05, "wail"), (.6, "swish")))
def pounce(t, go=.55, end=1.05):
    P = cp(LOOK)
    def g(s, sd):
        c, x, bk = S(t, 0, go), (t - go) / (end - go), S(t, end + .1, end + .7); a = sin(pi * min(max(x, 0), 1)); s.p[1] += -12 * c * (1 - out(t, go, go + .1)) + 34 * a - 8 * bump(t, end, end + .5); s.turn("bd1", (1, 0, 0), 13 * a * cos(pi * min(max(x, 0), 1)) if 0 < x < 1 else 0); [setattr(v, "__class__", v.__class__) for v in ()]
        for v, z in ((s.arm, -30), (s.leg, 34)): v[0] = v[0] + np.array((0, 30 * a, z * a))
        q = blend(s, GRAB[sd], S(t, .2, go + .2) * (1 - bk)); q.arm, q.leg, q.p = s.arm, s.leg, s.p; q.q[IX["bd1"]] = s.q[IX["bd1"]]; q.jaw = s.jaw * bk + (1 - bk) * (44 * (1 - out(t, end, end + .06)) + 2); q.lace = 0; return q
    return share(P, g)
twin("pounce", pounce, 1.95, road=lambda t: 16 * 7.5 * max(0, min(1, (t - .55) / .5)), strikes=hits(.75, 1.12, ("head", "belly"), 9), events=ev((.05, "creak"), (.55, "wail"), (1.05, "thud")))
def stumble(t, T=1.7):
    P = V.run(t) if t < .3 else cp(LOOK)
    def g(s, sd): e = 1 - S(t, .8, T - .05); j = bump(t, 0, .6); s = blend(s, LOOK[sd], S(t, 0, .3)) if t < .3 else s; s.p += np.array((sd * 16 * j, -10 * S(t, .1, .4) * e, 0)); s.bend("bd1", (0, 0, 1), sd * 14 * sin(t * 6) * e * S(t, 0, .2)); [s.bend(f"nk{i}", (0, 1, 0), sd * 5 * sin(t * 8 - .2 * i) * e * S(t, 0, .15)) for i in range(12)]; s.jaw = 18 + 22 * j; s.lace = 0; return s
    return share(P, g)
twin("stumble", stumble, 1.7, open=[2, 28], events=ev((0., "burst"), (.05, "wail"), (.4, "thud")))
HOLE = (0., 66., -118.); BITE_T = 2.3          # where the head hangs when the back of the other has it, and for how long
def mince2(t, T=3.1, drop=1.32, floor_=1.44, off=2.3):
    """the same, on two legs: the whole half stands over you and its head hangs between its own hands and yours"""
    P = cp(LOOK)
    def g(s, sd):
        up, dn, bk = S(t, 0, .42), out(t, drop, floor_), S(t, off, T - .08); k = up * (1 - bk); q = s.copy(); q.p = q.p + np.array((0, 4 * up * (1 - dn) - 12 * dn, 8 * up * (1 - dn))) * (1 - bk); q.turn("bd1", (1, 0, 0), (5 * up * (1 - dn) - 6 * dn) * (1 - bk)); goal = above_you(t, 0, 1, drop, floor_, off); q = blend(s, head_to(q.copy(), goal, 10), k) if k > .02 else q; q.arm, q.leg = s.arm, s.leg
        q.jaw = s.jaw * (1 - k) + k * (6 + 44 * S(t, drop - .1, drop) * (1 - out(t, floor_ - .02, floor_ + .05))); q.lace = 0; q.maw = .5; q.mt = t * 9; q.mo = 20 * k; return q
    return share(P, g)
twin("mince", mince2, 3.1, strikes=[], danger=[fr_(1.36), fr_(2.26)], events=ev((.05, "wail"), (1.32, "swish"), (1.46, "snap")), open=[fr_(2.3), fr_(3.0)])
def snagged(t, T=BITE_T):
    """it bit into the other one's back, and the back bit back: head in the grinder to the eyes, pulls, pulls, tears loose"""
    P = cp(LOOK); hold = 1 - S(t, T - .55, T - .38); tug = sin(2 * pi * 2.4 * t) * hold * S(t, .15, .4); free_ = bump(t, T - .5, T)
    def g(s, sd):
        s.p[2] += 9 * abs(tug) - 5 * hold + 20 * free_; s.p[1] += -5 * abs(tug) + 10 * free_; s.bend("bd1", (0, 0, 1), sd * 5 * tug); s = head_to(s, np.array(HOLE) + (4 * sin(t * 21), -7 * S(t, .3, T - .6) + 3 * tug, 2 * tug), 9) if hold > .02 else s; q = blend(LOOK[sd], s, 1 - S(t, T - .5, T - .1)) if t > T - .5 else s; q.arm, q.leg = s.arm, s.leg; [q.bend(f"nk{i}", (1, 0, 0), -3.4 * free_) for i in range(4, 12)]
        q.bend("hd", (0, 0, 1), 16 * tug); q.jaw = 14 + 10 * abs(tug) + 26 * free_; q.lace = 0; q.maw = .5; q.mt = t * 9; q.wt = q.wt + np.array((25, 12, 30)) * sin(t * 19) * hold; return q
    return share(P, g)
def chomp(t, T=BITE_T):
    """and this one feels something in its back, and does what a back like that does"""
    P = cp(LOOK); on = S(t, .02, .2) * (1 - S(t, T - .6, T - .35)); w = 2 * pi * 2.4 * t
    def g(s, sd):
        s.p[1] += -9 * on - 4 * on * sin(w); s.p[0] += sd * 5 * on * sin(w * .5); s.bend("bd1", (0, 0, 1), sd * 6 * on * sin(w * .5 + 1)); s.arm[0] = s.arm[0] + (sd * 12 * on, 0, -8 * on); s.leg[0] = s.leg[0] + (sd * 12 * on, 0, 8 * on); [s.bend(f"nk{i}", (1, 0, 0), (-3.0 + 1.2 * sin(w - .3 * i)) * on) for i in range(3, 12)]; [s.bend(f"nk{i}", (0, 1, 0), sd * 2.6 * on * sin(w * .5 - .2 * i)) for i in range(12)]; s.jaw += 20 * on; s.lace = 0; s.maw = 1.15 * on; s.mt = w; s.mo = 30 * bump(t, 0, .22) + 40 * bump(t, T - .6, T - .1); return s
    return share(P, g)
def slam(d, T=1.7):
    """the other one runs into its side (d 1: its right). It is thrown, catches itself, and snaps at what it was"""
    def f(t):
        P = cp(LOOK); hit = bump(t, -.12, .62) if t < .25 else bump(t, -.12, .62); lean = d * (17 * bump(t, -.1, .55) - 7 * bump(t, .45, .9) - 9 * bump(t, 1.05, 1.45)); at_ = S(t, .28, .5) * (1 - S(t, 1.2, T - .05)); sn = bump(t, .42, .72) + bump(t, .80, 1.1)
        def g(s, sd):
            s.p[0] += -d * 15 * hit + d * 9 * bump(t, 1.0, 1.45); s.p[1] += -9 * bump(t, .02, .6) - 4 * bump(t, 1.05, 1.5); s.turn("bd1", (0, 0, 1), lean); s.turn("bd1", (0, 1, 0), d * 7 * bump(t, 0, .8)); s.turn("nk11", (0, 0, 1), -lean * .6)
            for v, a, i in ((s.arm, .06, 0), (s.leg, .20, 1)): x = S(t, a, a + .2) * (1 - S(t, .95 + a, 1.25 + a)); v[0] = v[0] + np.array((-d * 20 * x, 15 * (bump(t, a, a + .2) + .7 * bump(t, .95 + a, 1.25 + a)), 0)); s.heel[i] = -14 * bump(t, a - .05, a + .12)          # two quick steps, or it would fall
            yaw(s, d * 30 * bump(t, .0, .34) - d * 74 * at_); [s.bend(f"nk{i}", (1, 0, 0), 2.4 * sn - 1.6 * bump(t, .0, .4)) for i in range(4, 12)]; s.jaw = 18 + 26 * at_ * (1 - sn) - 14 * sn; s.lace = 0; s.maw = .5; s.mt = t * 8; s.mo = 18 * hit; s.wt += np.array((20, 30, 40)) * sin(t * 15) * (1 - S(t, .6, 1.4)); return s
        return share(P, g)
    return f, T
def bicker(d, T=2.5):
    """side by side and neither gives way: ears back, necks laid on each other, bite, shove, bite"""
    def f(t):
        P = cp(LOOK); on = S(t, .0, .35) * (1 - S(t, T - .55, T - .05)); b = [bump(t, a, a + .34) for a in (.40, .95, 1.55)]; sn = sum(b); w = 2 * pi * t
        def g(s, sd):
            s.p[0] += d * (5 * on * sin(w * .9) + 9 * b[1]); s.p[1] += -5 * on + 5 * b[2]; s.turn("bd1", (0, 0, 1), -d * (5 * on + 7 * b[1])); s.turn("bd1", (0, 1, 0), -d * 9 * on); st = lambda a: sin(pi * min(1, max(0, (t - a) / .3)))
            s.arm[0] = s.arm[0] + (0, 11 * (st(.25) + st(1.3)) * on, 0); s.leg[0] = s.leg[0] + (0, 9 * (st(.75) + st(1.75)) * on, 0); yaw(s, -d * (62 + 16 * sin(w * 1.3)) * on); [s.bend(f"nk{i}", (1, 0, 0), (-2.2 + 5.0 * sn) * on) for i in range(5, 12)]; [s.bend(f"nk{i}", (0, 0, 1), d * 1.6 * on * sin(w * 1.1 - .3 * i)) for i in range(12)]; s.jaw = 18 + (24 * (1 - sn) - 15 * sn) * on; s.lace = 0; s.maw = .4 + .3 * on; s.mt = t * 8; s.wt += np.array((14, 20, 30)) * sin(t * 13) * on; return s
        return share(P, g)
    return f, T
def butt(T=1.8):
    """head on: skull on skull. up it goes, back it goes, and down with open jaws"""
    def f(t):
        P = cp(LOOK); k = out(t, 0, .09) * (1 - S(t, .3, .9)); up = bump(t, .1, .95); sn = bump(t, .78, 1.08) + .8 * bump(t, 1.12, 1.4)
        def g(s, sd):
            s.p[2] += 22 * k; s.p[1] += 7 * up; s.turn("bd1", (1, 0, 0), 13 * up); v = s.arm[0]; s.arm[0] = v + np.array((0, 30 * up, -12 * up)); s.leg[0] = s.leg[0] + np.array((0, 9 * bump(t, .1, .35), 14 * S(t, .1, .35) * (1 - S(t, 1.1, 1.5)))); [s.bend(f"nk{i}", (1, 0, 0), -5.2 * k - 1.5 * up + 4.4 * sn) for i in range(4, 12)]; [s.bend(f"nk{i}", (0, 1, 0), sd * 3 * k * sin(t * 26 - .4 * i)) for i in range(12)]; s.bend("hd", (0, 0, 1), 14 * k * sin(t * 30)); s.jaw = 18 - 14 * k + 28 * up * (1 - min(1, sn)) - 12 * sn; s.lace = 0; s.maw = .5; s.mt = t * 8; return s
        return share(P, g)
    return f, T
for _n, _d in (("slam_r", 1), ("slam_l", -1)): f, T = slam(_d); twin(_n, f, T, events=ev((.0, "ram"), (.05, "wail"), (.58, "snap"), (.96, "snap"), (1.2, "gallop")))
for _n, _d in (("bicker_r", 1), ("bicker_l", -1)): f, T = bicker(_d); twin(_n, f, T, events=ev((.05, "roar"), (.57, "snap"), (1.12, "snap"), (1.3, "wail"), (1.72, "snap")))
f, T = butt(); twin("butt", f, T, events=ev((.0, "ram"), (.02, "snap"), (.35, "wail"), (.95, "snap"), (1.27, "snap"), (1.0, "gallop")))
bites = ev(*[(.15 + .29 * i, "grind") for i in range(6)]); twin("snagged", snagged, BITE_T, events=ev((.02, "wail"), (1.0, "wail"), (1.85, "burst"))); twin("chomp", chomp, BITE_T, events=[*ev((.02, "snap")), *bites, *ev((1.85, "burst"))])
def feast(t):
    """each has its head in the back of the other, and each back chews"""
    P = V.feast(t); g = S(t, 1.2, 1.7); w = 2 * pi * 2.2 * t
    for sd in (1, -1): s = P[sd]; o = .5 * (sd < 0); s.mo = 40 * S(t, .3, 1.0) * (1 - S(t, 1.25, 1.45)); s.maw = .5 * (1 - g) + 1.2 * g; s.mt = w + o; plunge = g * (.5 + .5 * sin(w * .5 + o)); [s.bend(f"nk{i}", (1, 0, 0), 1.1 * plunge) for i in range(0, 9)]; s.bend("hd", (0, 0, 1), 14 * g * sin(w + o)); s.p[1] -= 3 * g * abs(sin(w * .5 + o))
    return P
JOIN = 1.35          # from this moment of the ring on, all endings are the same one
def smooth(a, b, w): return a * (1 - w) + b * w
def entered(how, t):
    """how they find each other: (states, places) up to the moment the ring closes. places: x, z, yaw of each half. pass: past each other and into the back. clash: head on, rear, wrestle, then past. chase: one takes the other from behind and is swung round by its bite"""
    R0 = feast(JOIN); Q = {}; pl = {}
    if how == "clash":
        E = 2.55; run = 1 - S(t, .42, .55); go = S(t, 1.55, E); z = 190 - 92 * min(1, t / .5) + 10 * bump(t, .5, .95) if t < 1.55 else smooth(98., 0., go); P = V.run(t) if run > 0 else None; lock = S(t, .48, .56) * (1 - go)
        for sd in (1, -1):
            s = V.LOOK[sd].copy(); V.runner(s, sd, t / V.RUN_T + (0 if sd > 0 else .37), max(run, .55 * bump(t, 1.5, E))); s = blend(s, V.GRAB[sd], .8 * (1 - go)); up = bump(t, .5, 1.05) + .55 * bump(t, 1.0, 1.5); s.turn("bd1", (1, 0, 0), 12 * up); s.p[1] += 7 * up; s.arm[0] = s.arm[0] + np.array((0, 26, -8)) * up; wr = lock * sin(2 * pi * 1.7 * t)
            [s.bend(f"nk{i}", (0, 1, 0), 3.4 * wr) for i in range(12)]; [s.bend(f"nk{i}", (0, 0, 1), 2.2 * lock * sin(2 * pi * 1.7 * t - .35 * i)) for i in range(12)]; [s.bend(f"nk{i}", (1, 0, 0), -3.2 * bump(t, .5, .8)) for i in range(4, 12)]; s.bend("hd", (0, 0, 1), sd * 26 * lock); s.jaw = 40 * (1 - lock) * (1 - go) + 9 * lock + R0[sd].jaw * go; s.maw = .6; s.mt = 9 * t; s.lace = 0
            Q[sd] = blend(s, R0[sd], go, wave(t, 1.6, E - .1, NECK, .025)); pl[sd] = (sd * smooth(5., 34., S(t, 1.45, 2.2)), sd * z, 0. if sd > 0 else 180.)
        return Q, pl, E
    a = 1 if how == "chase_r" else -1; b = -a; E = 2.6; run = 1 - S(t, .5, .75); go = S(t, .95, 2.35); fin = S(t, 1.5, E)          # a hunts, b is caught
    for sd in (1, -1):
        s = V.LOOK[sd].copy(); V.runner(s, sd, t / V.RUN_T + (0 if sd > 0 else .37), max(run, .75 * bump(t, .85, 2.45)))
        if sd == a: s = blend(s, V.GRAB[sd], .6); bite = S(t, .45, .62); s = head_to(s, (0., 78. - 8 * sin(t * 15) * bite, -112.), 6) if bite > 0 and fin < 1 else s; s.jaw = 44 * (1 - bite) + (6 + 5 * abs(sin(t * 16))) * bite
        else: c = S(t, .55, .85); [s.bend(f"nk{i}", (1, 0, 0), -3.0 * bump(t, .55, 1.3)) for i in range(4, 12)]; yaw(s, a * 58 * S(t, .7, 1.2)); s.p[1] -= 7 * bump(t, .55, 1.1); s.jaw = 18 + 24 * bump(t, .5, 2.0); s.mo = 34 * bump(t, .35, .75); s.maw = 1.1 * c
        s.mt = 2 * pi * 2.2 * t; s.lace = 0; s.heel = s.heel; Q[sd] = blend(s, R0[sd], fin, wave(t, 1.55, E - .05, NECK, .02))
    ang = pi / 2 * go; rad = 210. - 88 * S(t, 0, .6) if t < .6 else smooth(122., 68., go); A = (34 - rad * sin(ang), rad * cos(ang), -180. * go) if a < 0 else (-(34 - rad * sin(ang)), -rad * cos(ang), 180. - 180. * go); B = (34., 14 * (1 - S(t, 0, .7)), 0.) if a < 0 else (-34., -14 * (1 - S(t, 0, .7)), 180.); pl[a], pl[b] = A, B; return Q, pl, E
ENTER = {"clash": 2.55, "chase_r": 2.6, "chase_l": 2.6}
def ending(how):
    E = ENTER[how]; return lambda t: entered(how, t)[0] if t < E else feast(t - E + JOIN)
MELT_T = 8.5
def death(late=None):
    """nothing in it holds any more: the necks slump out of the backs, the legs go soft, and what is left runs down into its own muck. late: that half holds out for two seconds longer and goes on chewing the one that already runs"""
    def f(t):
        P = feast(V.END_T + min(t, .8) * (1 - .4 * min(t, .8)));
        for sd in (1, -1):
            dl = 2.1 if sd == late else 0.; u = max(0., t - dl); s = P[sd]; k = 1 - S(u, .2, 2.6); a = 1.3 + (.35 if late is None and sd < 0 else 0); sag, run_ = S(u, a, a + 2.9), S(u, 2.6, 5.6); w = 2 * pi * 2.2 * (V.END_T + t)
            if dl: j = S(t, .8, 1.2) * (1 - S(t, dl + .5, dl + 1.6)); [s.bend(f"nk{i}", (1, 0, 0), 2.6 * j * abs(sin(w * .35))) for i in range(9)]; s.bend("hd", (0, 0, 1), 18 * j * sin(w * .7)); s.p[1] -= 6 * j * abs(sin(w * .35))
            [s.bend(f"nk{i}", (1, 0, 0), 1.2 * k * sin(t * 9 - i * .3)) for i in range(12)]; s.p[0] += 1.6 * sin(t * 23 + sd) * k; F = V.FELL[sd].copy(); F.p[1] -= 7
            s = blend(s, F, sag, {**wave(u, a - .1, a + 2.1, NECK, .07), **{n: sag for n in BODY}}); s.maw = 1.2 * k; s.mt = 2 * pi * 2.2 * V.END_T + 2 * pi * (2.2 * t - .30 * min(u, 2.6) ** 2); s.mo = 30 * run_; s.p[1] += 4 * bump(u, a + 1.9, a + 2.5); s.jaw = 12 + 26 * bump(u, a, a + 2.8) + 16 * run_ + (18 * abs(sin(w * .35)) * bump(t, .6, dl + 1.2) if dl else 0); [s.bend(f"nk{i}", (0, 0, 1), 1.6 * run_ * sin(i * 1.3 + sd)) for i in range(12)]; s.wt += np.array((20, 0, 40)) * bump(u, 3.2, 3.7); s.splay = 0; s.lace = 0; P[sd] = s
        return P
    return f
grinds = lambda a, b: [(a + .3 * i, "grind") for i in range(int((b - a) / .3))]
add("5", "idle", feast, V.END_T, k=.8, place="ring", events=ev((0., "wail"), (1.0, "snap"), (1.35, "burst"), *grinds(1.9, 7.2), (4.2, "wail")))
for _n, _e in ENTER.items(): add("5", _n, ending(_n), V.END_T - JOIN + _e, k=.8, place="enter", how=_n, events=ev((0., "wail"), *((.52, "ram"), (.54, "snap"), (.8, "wail"), (1.2, "snap")) if _n == "clash" else ((.55, "snap"), (.6, "burst"), *grinds(.8, 2.4), (1.0, "wail")), (_e, "burst"), *grinds(_e + .4, V.END_T - JOIN + _e - .2)))
melt = lambda l: ev((.1, "grind"), (.5, "grind"), (.9, "grind"), (1.2, "goop"), (1.7, "wail"), (2.6, "slump"), (3.5 + l, "slump"), (3.9 + l, "gasp"), (5.0 + l, "slump"), (6.2 + l, "bubble"), (7.2 + l, "bubble"))
add("5", "death", death(), MELT_T, k=.4, place="melt", events=melt(0.))
for _n, _l in (("death_r", 1), ("death_l", -1)): add("5", _n, death(_l), MELT_T + 2.1, k=.4, place="melt", late={_l: 2.1, -_l: 0.}, events=[*melt(2.1), *ev(*[(1.3 + .3 * i, "grind") for i in range(5)])])
add(1, "limp", V.limp, 3., 1); add(1, "wake", V.wake, 7.2, events=ev((.4, "twitch"), (1.5, "gasp"), (2.9, "creak"), (3.6, "creak"), (5.55, "roar")))
def stitched(b, name, F):
    """what is still sewn stays sewn, whatever the move and the springs do to it. 1: one neck, one head. 2: one neck, the head in four, never shut again. 3: two necks, but one laced chest. 4: open. Only a change of phase (crack, split) may break its own seam"""
    if b not in ("1", "2", "3") or name == "crack" or name == "split" and b == "3": return F
    bite = name in ("gape", "peck", "nip", "hammer", "shake"); body = [IX[n] for n in BODY]
    for j, P in enumerate(F):
        R, L = P[1], P[-1]; t = j / V.FPS; k = 1.
        if name == "split":          # body 2: the neck goes first, the head was open before that, the chest holds to the end
            least = 9. * (1 - S(t, .2, 1.4)); [setattr(q, "splay", max(q.splay, least)) for q in (R, L)]; m = (R.p + L.p) / 2; half = (R.p - L.p) / 2; half = np.clip(half, -1.3, 1.3); R.p, L.p = m + half, m - half; q = V.mix(R.q, L.q, .5); R.q[body] = q[body]; L.q[body] = q[body]; continue
        m = (R.p + L.p) / 2
        if b == "3":
            off = np.array((min(1.2, abs(R.p[0] - L.p[0]) / 2), 0, 0)); R.p, L.p = m + off, m - off; q = V.mix(R.q, L.q, .5); R.q[body] = q[body]; L.q[body] = q[body]; continue
        q = V.mix(R.q, L.q, .5); R.p, L.p = m.copy(), m.copy(); R.q, L.q = q.copy(), q.copy()
        for a in ("jaw", "nod"): v = (getattr(R, a) + getattr(L, a)) / 2; setattr(R, a, v); setattr(L, a, v)
        v = 0. if b == "1" else max((R.splay + L.splay) / 2, 5. if bite else 9.); R.splay = L.splay = v
    return F
# ==== the teeth. They are its voice: which teeth, how fast, and when they stop, says what comes. One score for all moves
BEAT = {2: (1., 0.), 3: (1., .55, 0.), 4: (.7, 1., .6, 0.), 6: (.5, .9, 1., .9, .5, 0.)}          # ticks from one clack to the next: 2 frantic, 3 fast, 4 at a run, 6 slow. the last tick is shut
B_ = "both"
def many_teeth(s2=None):
    c = {}
    for b in "1234":
        c[b] = dict(idle=[(.55, 1.30, 3, 13, B_), (3.0, 3.6, 2, 10, B_)], walk=[(.80, 1.0, 4, 11, B_), (1.60, 1.80, 4, 8, B_)], run=[(None, None, 4, 15, B_)], turn_r=[(.3, .9, 3, 10, B_)], turn_l=[(.3, .9, 3, 10, B_)], stagger=[(.9, 1.6, 3, 9, B_)], crash=[(.9, 1.9, 2, 10, B_)], pant=[(2.0, 2.65, 3, 11, B_)], roar=[(.35, 1.75, 2, 40, B_)],
            paw_r=[(.05, .45, 3, 11, B_)], paw_l=[(.05, .45, 3, 11, B_)], mule_r=[(.05, .4, 3, 11, B_)], mule_l=[(.05, .4, 3, 11, B_)], belly=[(.1, .65, 2, 12, B_)], charge=[(.15, .9, 3, 18, B_), (.98, 2.3, 4, 20, B_)], nip=[(.04, .42, 2, 18, B_)], mince=[(.30, .75, 3, 22, B_), (.75, 1.25, 2, 28, B_), (1.55, 2.35, 2, 30, B_)], gnaw=[(.15, 2.2, 3, 20, B_)])
    c["1"].update(snap=[(.0, .55, 3, 20, B_), (.55, 1.0, 2, 24, B_)], peck=[(.04, .42, 2, 18, B_)], reap_r=[(.1, .62, 3, 16, B_), (.82, 1.36, 2, 17, B_)], reap_l=[(.1, .62, 3, 16, B_), (.82, 1.36, 2, 17, B_)], hammer=[(.2, .5, 3, 22, B_), (.5, .82, 2, 26, B_)], hammer_late=[(.2, .6, 3, 22, B_), (.85, 1.16, 2, 28, B_)], wake=[(4.6, 5.3, 3, 12, B_), (5.5, 6.7, 2, 34, B_)])
    c["2"].update(gape=[(.05, .5, 3, 28, B_), (.5, .84, 2, 36, B_)], peck=[(.04, .38, 2, 22, B_)], reap_r=[(.1, .55, 3, 18, B_), (.72, 1.2, 2, 17, B_)], reap_l=[(.1, .55, 3, 18, B_), (.72, 1.2, 2, 17, B_)], hammer=[(.2, .45, 3, 24, B_), (.45, .74, 2, 30, B_)], scream=[(.35, .66, 2, 26, B_), (.70, 1.85, 2, 44, B_)], shake=[(.2, 2.1, 3, 20, B_)])
    c["3"].update(idle=[(.5, 1.2, 3, 16, 1), (1.4, 2.1, 3, 16, -1), (3.6, 4.2, 2, 13, B_)], peck_r=[(.04, .47, 2, 22, 1), (1.0, 1.4, 3, 16, -1)], peck_l=[(.04, .47, 2, 22, -1), (1.0, 1.4, 3, 16, 1)], pecks=[(.0, .32, 2, 22, 1), (.5, .82, 2, 22, -1), (1.25, 1.57, 2, 22, 1), (1.75, 2.07, 2, 22, -1)], feint=[(.0, .36, 2, 26, 1), (.60, 1.6, 2, 26, 1)], scissor=[(.1, .6, 3, 20, B_), (.6, 1.02, 2, 28, B_)], hammers=[(.2, .7, 3, 22, B_), (1.05, 1.35, 2, 24, -1)], reap_r=[(.1, .55, 3, 16, B_), (.72, 1.2, 2, 17, B_)], reap_l=[(.1, .55, 3, 16, B_), (.72, 1.2, 2, 17, B_)])          # one asks, the other answers. the feint: the loud one is not the one that bites
    c["4"].update(idle=[(.4, 1.1, 3, 15, B_), (2.3, 2.9, 2, 14, "lips")], herd=[(.1, .5, 3, 24, B_), (.5, .9, 2, 30, B_), (.98, 1.38, 2, 38, B_)], pecks=[(.0, .30, 2, 22, B_), (.95, 1.5, 2, 24, B_)], scissor=[(.1, .55, 3, 20, B_), (.55, .88, 2, 28, B_)], hammers=[(.2, .45, 3, 22, B_), (.45, .70, 2, 28, B_)], maw=[(.05, .45, 3, 24, "lips"), (.45, .82, 2, 30, "lips"), (.1, .8, 2, 18, B_)], inhale=[(1.0, 2.5, 2, 18, "lips")], fed=[(.05, .9, 3, 14, 1)])
    t = dict(idle=[(.3, 1.05, 3, 19, B_), (1.45, 2.05, 2, 16, B_)], walk=[(None, None, 3, 14, B_)], run=[(None, None, 3, 22, B_)], snatch=[(.04, .38, 2, 44, B_)], swallow=[(1.9, 2.8, 3, 26, B_)], whip=[(.04, .48, 2, 28, B_), (.62, .96, 2, 18, B_)], pounce=[(.04, .48, 2, 28, B_)], slam_r=[(.62, 1.2, 2, 26, B_)], slam_l=[(.62, 1.2, 2, 26, B_)], bicker_r=[(.10, 2.0, 2, 28, B_)], bicker_l=[(.10, 2.0, 2, 28, B_)], butt=[(.45, .8, 2, 30, B_)], stumble=[(.8, 1.5, 3, 16, B_)], mince=[(.25, .7, 3, 24, B_), (.7, 1.2, 2, 30, B_), (1.5, 2.3, 2, 30, B_)]); c["R"] = c["L"] = t
    return c
SCORE = many_teeth()
for (_b, _n), _d in LATE.items():          # a blow that begins later has the same voice, only the first part of it is missing
    _s = [(None if q[0] is None else max(.04, q[0] - _d), q[1] - _d, *q[2:]) for q in SCORE.get(_b, {}).get(_n.split("_from_")[0], ()) if q[1] - _d > .2]
    if _s: SCORE.setdefault(_b, {})[_n] = _s
def chatter(b, name, F):
    """jaws clap from open to quite shut, the skull shakes with it, and in body 2 all four quarters do. returns the ticks in which teeth meet"""
    hit = {}; N = len(F)
    for a, z, p, amp, who in SCORE.get(b, {}).get(name, ()):
        for j, P in enumerate(F):
            t = j / V.FPS; e = 1. if a is None else S(t, a, a + .10) * (1 - S(t, z - .08, z + .02)); k = j % p
            if e <= 0: continue
            v = BEAT[p][k]
            for sd in P:
                s = P[sd]
                if who == "lips": s.mo = s.mo * (1 - e) + e * (amp * v - 8); continue
                if who != B_ and sd != who: continue
                s.top = max(getattr(s, "top", 0.), e * amp); s.jaw = s.jaw * (1 - e) + e * (amp * v + .5); s.nod += e * 2.2 * v; s.bend("hd", (0, 0, 1), e * 1.8 * (v - .5) * (1 if (j // p) % 2 else -1))
                if b == "2": w = BEAT[p][(k + p // 2) % p]; s.splay = s.splay * (1 - .6 * e) + .6 * e * (8 + 22 * w)
            if e > .5 and k == p - 1 and (p > 2 or (j // 2) % 2 == 0): hit[j] = "clack" if who != "lips" else "clack_low"
    return hit
# ==== two necks, two sides. They may meet, skull on skull and tooth in gap, but never pass through or over to the other side
HALF = np.array([V.PIV[V.IX["hd"]] + V.F0 @ np.array((0, 0, -z)) for z in (22., 46., 72.)])
def line(s):
    """the cut edge of one half from the shoulders to the lips"""
    R = s.world(); P = [None] * len(R)
    for i in range(len(R)): P[i] = s.p if V.PAR[i] < 0 else P[V.PAR[i]] + R[V.PAR[i]] @ (PIV[i] - PIV[V.PAR[i]])
    h = IX["hd"]; return np.array([P[IX[n]] for n in NECK] + [P[h] + R[h] @ (q - PIV[h]) for q in HALF])
_n = len(NECK) + len(HALF); PLACE = np.concatenate([np.arange(_n - 1) + u for u in (0, .34, .67)] + [[_n - 1.]]); ROOM = np.interp(PLACE, (0, 3, 8, 12, _n - 1), (-9, -2, 5, 7, 6)); FAR_ = 60
def between(P):
    """how much is missing between the two, in units: more than 0 means they touch or have crossed. Seen from above, square to the way they both point (a head that hangs straight down points nowhere, so the body's own way counts too). At the root they are one flesh, there nothing is asked"""
    a, b = line(P[1])[:, [0, 2]], line(P[-1])[:, [0, 2]]; mid = lambda q: np.concatenate([q[:-1] + (q[1:] - q[:-1]) * u for u in (0, .34, .67)] + [q[-1:]]); A, B = mid(a), mid(b); d = A[:, None] - B[None]; D_ = np.linalg.norm(d, axis=2)
    way = (a[-1] - a[0]) + (b[-1] - b[0]) + np.array((0., -60.)); n = np.linalg.norm(way); way = way / n if n > 1 else np.array((0., -1.)); side = np.array((-way[1], way[0])); x, y = D_.argmin(1), D_.argmin(0); k = np.arange(len(A)); one = np.where(D_.min(1) < FAR_, np.minimum(ROOM, ROOM[x]) - (A - B[x]) @ side, -99.); two_ = np.where(D_.min(0) < FAR_, np.minimum(ROOM, ROOM[y]) - (A[y] - B) @ side, -99.); return float(max(one.max(), two_.max()))
def aside(P, a):
    """both turned outwards by so many degrees, from the root of the neck on"""
    Q = cp(P)
    for sd in (1, -1): [Q[sd].turn(n, (0, 1, 0), -sd * a / 6) for n in YAWS[1:7]]
    return Q
def uncrossed(F, loop):
    need = []
    for P in F:
        if between(P) <= .5: need.append(0.); continue
        g = [(between(aside(P, x)), x) for x in (3., 6., 10., 15., 21., 28., 36., 46., 58.)]; ok_ = next((x for v, x in g if v <= .5), None); hi = ok_ if ok_ is not None else min(g)[1]; lo = max([0.] + [x for _, x in g if x < hi])
        if ok_ is not None:
            for _ in range(3): m = (lo + hi) / 2; lo, hi = (m, hi) if between(aside(P, m)) > .5 else (lo, m)
        need.append(hi)
    n = len(need)
    if max(need, default=0) == 0: return F
    at = lambda i: need[i % n] if loop else need[min(max(i, 0), n - 1)]; top = [max(at(i + j) for j in (-1, 0, 1)) for i in range(n)]; tp = lambda i: top[i % n] if loop else top[min(max(i, 0), n - 1)]          # they start to give way a moment before they meet, and part a moment after
    out = []
    for i, P in enumerate(F): a = max(need[i], .25 * tp(i - 1) + .5 * tp(i) + .25 * tp(i + 1)); out.append(aside(P, a) if a > .05 else P)
    return out
CLACKS = {}
def clear_(s):
    """off the floor with the jaws as wide as they get in this rattle, or the neck would jump with every clack"""
    j = s.jaw; s.jaw = max(j, getattr(s, "top", 0.)); V.above(s, 4.6); s.jaw = j; s.top = 0.; return s
def frames(b, name):
    """a move, drawn and then felt"""
    f, T, loop, i = M[b][name]; N = fr_(T); F = [f(j * T / N) for j in range(N if loop else N + 1)]; CLACKS[b, name] = chatter(b, name, F); F = RE.react(F, loop, i["joined"], i["k"])
    if b in "RL5" or (b, name) == ("4", "split"): [V.legs(s) for P in F for s in P.values()]
    if b == "5": return F
    F = [{sd: clear_(s) for sd, s in P.items()} for P in F]
    if b in "34" and name != "split": F = uncrossed(F, loop)
    return stitched(b, name, F)          # the floor is a part too, and so are the seam and the other half
