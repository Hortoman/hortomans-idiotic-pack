"""Phase 4 comes apart. Four limbs, lost in any order: 16 states (a right arm, b left arm, c right leg, d left leg; body "4ac": right arm and right leg gone). Every state stands, goes, strikes and dies in its own way.
Where an arm is missing the head of that side walks in its place; where the legs are missing the hips are dragged; with nothing left the necks haul the rest. The twins keep what is left, and so does their end.
Adds its moves to attacks.M; install.py writes them."""
import math
import numpy as np
import moves as V, attacks as A
from moves import S, out, bump, blend, wave, each, cp, pair, NECK, IX, PIV, PAR, LIMB, TAG, sin, cos, pi, unit, F0, mat
from attacks import fr_, ev, hits, yaw, share, both
from scipy.spatial.transform import Rotation as Rot
BIT = {(1, "ar"): 1, (-1, "ar"): 2, (1, "lg"): 4, (-1, "lg"): 8}; code = lambda m: "".join("abcd"[i] for i in range(4) if m >> i & 1); gone = lambda m, sd, k: bool(m & BIT[sd, k]); left = lambda m, sd: 2 - gone(m, sd, "ar") - gone(m, sd, "lg")
X, Y, Z = (1., 0, 0), (0, 1., 0), (0, 0, 1.); DROP = 17.3; TDROP = 41.; TIP = PIV[IX["hd"]] + F0 @ np.array((0, -2., -72.)); HOLD = {}
def shape(m):
    """how far shoulders and hips have sunk (1 lies), how each end leans"""
    na, nl = gone(m, 1, "ar") + gone(m, -1, "ar"), gone(m, 1, "lg") + gone(m, -1, "lg"); f, h = (0, .5, .75)[na], (0, .55, 1.)[nl]
    if na == 2 and nl < 2: h -= .55          # on its two faces, rump up
    if nl == 2 and na < 2: f -= .45          # on its arms, chest up
    if na == 2 and nl == 2: f = 1.
    rf, rh = 12. * (gone(m, -1, "ar") - gone(m, 1, "ar")), 11. * (gone(m, -1, "lg") - gone(m, 1, "lg")); return f, h, rf * (1.5 if rf * rh > 0 else 1), rh * (1.5 if rf * rh > 0 else 1)
def tips(s):
    R = s.world(); P = [None] * len(R)
    for i in range(len(R)): P[i] = s.p if PAR[i] < 0 else P[PAR[i]] + R[PAR[i]] @ (PIV[i] - PIV[PAR[i]])
    h = IX["hd"]; return P[h] + R[h] @ (TIP - PIV[h]), P, R
JO = ("nk10", "nk7", "nk4", "nk2")
def head_to(s, goal, n=6, w=1.):
    """the neck finds a way for the teeth to a place on the floor"""
    for _ in range(n):
        t, P, R = tips(s); e = (np.array(goal, float) - t) * w; L = np.linalg.norm(e)
        if L < .8: break
        e *= min(1, 26 / L); J = np.array([np.cross(a, t - P[IX[j]]) for j in JO for a in (X, Y)]).T; q = J.T @ np.linalg.solve(J @ J.T + 90 * np.eye(3), e); q = np.clip(np.degrees(q), -14, 14); [(s.turn(j, X, q[2 * i]), s.turn(j, Y, q[2 * i + 1])) for i, j in enumerate(JO)]
    return s
def lay(s, sd, m, k=1.):
    """a stance of the whole body, given to a body that lacks something"""
    f, h, rf, rh = [v * k for v in shape(m)]; mean = (rf + rh) / 2; a = math.radians(mean); x = s.p[0]; s.p[0] = x * cos(a); s.p[1] += -DROP * (f + h) / 2 + x * sin(a) + abs(mean) * .5 + 1.5 * (max(f, h) > .5); pit = -math.degrees(math.atan2(DROP * (f - h), 98)); s.turn("bd1", Z, mean); s.turn("bd1", X, pit); s.turn("bd0", Z, rf - mean); s.turn("bd3", Z, rh - mean); s.turn("nk11", Z, -rf * .7); s.turn("nk11", X, -pit)
    if not gone(m, sd, "ar") and gone(m, -sd, "ar"): s.arm[0] = s.arm[0] + (-sd * 15 * k, 0, -5 * k)
    if not gone(m, sd, "lg") and gone(m, -sd, "lg"): s.leg[0] = s.leg[0] + (-sd * 13 * k, 0, 0)
    return s
plant_ = [(-118, 74), (-116, 89), (-109, 105), (-95, 115), (-80, 111), (-71, 99), (-69, 84), (-71, 70), (-61, 52)]; PLANTED = both(lambda sd: A.stance(plant_, 4, sd)); FOOT = lambda sd: np.array((sd * 34., 8., -114.))
_st = {}
def state(m):
    if m not in _st:
        d = {}
        for n, src in (("BASE", A.OPEN), ("LOW", A.LOW[4]), ("NEAR", A.NEAR[4]), ("REAR", A.REAR[4]), ("CLOSE", A.CLOSE[4])): d[n] = {sd: lay(src[sd].copy(), sd, m) for sd in (1, -1)}
        for sd in (1, -1):
            if gone(m, sd, "ar"): b = d["BASE"][sd]; q = lay(PLANTED[sd].copy(), sd, m); yaw(q, -sd * 14); q.arm, q.leg, q.p = b.arm, b.leg, b.p.copy(); q.jaw = 3.; q.limp = 1.; q.lace = 0.; d["BASE"][sd] = head_to(q, FOOT(sd), 9)
        _st[m] = d
    return _st[m]
SWAP4 = [(A.BASE, 4, "BASE"), (A.LOW, 4, "LOW"), (A.NEAR, 4, "NEAR"), (A.REAR, 4, "REAR"), (A.CLOSE, 4, "CLOSE")]
def stump(s, k, t, wild=1.):
    """what is left of a limb points where the limb would be, and will not believe it"""
    sd = s.sd; L = LIMB[sd, k]; _, P, R = tips(s); h = IX[L.home]; S_ = P[h] + R[h] @ (L.p[0] - PIV[h]); w = t * 8.3 + sd + (k == "ar") * 2; B = R[h]; d = unit(B @ np.array((sd * (.80 + .22 * wild * sin(w)), -.30 + .34 * wild * sin(w * .73 + 1), (-.55 if k == "ar" else .5) + .3 * wild * cos(w))))
    low = (13. - S_[1]) / L.l[0]; d = d if d[1] > low else np.array((*(d[[0, 2]] / np.hypot(d[0], d[2]) * math.sqrt(max(0, 1 - min(low, .9) ** 2))), min(low, .9)))[[0, 2, 1]]          # not through the floor
    v = s.arm if k == "ar" else s.leg; v[0] = S_ + d * L.l[:2].sum() * .975 - (L.p[2] - L.p[3]); v[1] = np.array(0.); v[2] = unit(np.cross(d, (0, 0, 1.)) + (0, .4, 0))
def finish(P, m, t, wild=1., sag=True):
    if sag and m & 3 and 1 in P and -1 in P:          # a head that walks and is lifted to bite: nothing holds the shoulders
        g = sum(S(tips(P[sd])[0][1], 14, 62) for sd in (1, -1) if gone(m, sd, "ar")) / max(1, gone(m, 1, "ar") + gone(m, -1, "ar"))
        for sd in P: P[sd].p[1] -= 6.5 * g; P[sd].turn("bd1", Z, 4. * g * (gone(m, -1, "ar") - gone(m, 1, "ar"))); P[sd].turn("bd1", X, -3.5 * g); P[sd].turn("nk11", X, 3.5 * g)
    for sd in P:
        s = P[sd]; s.lace = 0.; s.t = t; s.limp = max(s.limp, .9) if sag else s.limp; [stump(s, k, t, wild) for k in ("ar", "lg") if gone(m, sd, k)]
    return P
def within(m, f, **kw):
    """f, drawn for a whole body, played by one that lacks something"""
    def g(t):
        st = state(m); keep = [d[k] for d, k, _ in SWAP4]; o, v = A.OPEN, V.OPEN
        for d, k, n in SWAP4: d[k] = st[n]
        A.OPEN = V.OPEN = st["BASE"]
        try: P = f(t)
        finally:
            for (d, k, _), z in zip(SWAP4, keep): d[k] = z
            A.OPEN, V.OPEN = o, v
        return finish(P, m, t, **kw)
    return g
# ---- standing and going
def idle(m):
    def f(t):
        P = V.openidle(t); w = 2 * pi * t / 4
        for sd in (1, -1):
            if gone(m, sd, "ar"): b = state(m)["BASE"][sd]; q = P[sd]; o = b.copy(); o.p, o.arm, o.leg = q.p, q.arm, q.leg; o.q[IX["bd0"]] = q.q[IX["bd0"]]; o.wt = q.wt; P[sd] = head_to(o, FOOT(sd)); o.jaw = 3 + 2 * bump(t, 1.1, 1.5); o.bend("hd", Z, 4 * sin(w))
            elif m & 3: [P[sd].bend(f"nk{i}", X, -.8) for i in range(4, 12)]          # the one that is free holds itself higher
        n = bin(m).count("1"); tr = .5 * n * sin(2 * pi * 11 * t / 4)          # what still holds trembles
        for sd in P: P[sd].p[1] += tr * .5; P[sd].bend("bd1", Z, .35 * tr)
        return P
    return f
def style(m):
    """seconds, reach of a step, how long a foot stays, when each lands (arm or the head in its place, then leg), surge, heave, roll, swing of the hips, twist"""
    a, l = m & 3, m & 12; both_a, both_l = a == 3, l == 12
    if m == 15: return dict(T=2.6, A=30, duty=.58, ph={(1, "ar"): 0., (-1, "ar"): .07}, surge=15, heave=5, roll=3, yaw=4, twist=0, pitch=5)                                # both faces bite the floor and haul
    if both_a and not l: return dict(T=1.7, A=24, duty=.62, ph={(1, "ar"): 0., (-1, "ar"): .32, (1, "lg"): .55, (-1, "lg"): .80}, surge=6, heave=5, roll=5, yaw=4, twist=4, pitch=4)          # a canter on its faces
    if both_a: g = 1 if l == 8 else -1; return dict(T=2.1, A=22, duty=.64, ph={(1, "ar"): .30 if g > 0 else .62, (-1, "ar"): .62 if g > 0 else .30, (1, "lg"): 0., (-1, "lg"): 0.}, surge=11, heave=3, roll=6 * g, yaw=7 * g, twist=5, pitch=-4)          # one leg shoves, the faces plough
    if both_l and not a: return dict(T=2.2, A=27, duty=.60, ph={(1, "ar"): 0., (-1, "ar"): .10}, surge=13, heave=6, roll=3, yaw=11, twist=0, pitch=7)                    # a seal: both arms, then the chest is thrown after them
    if both_l: g = 1 if a == 2 else -1; return dict(T=2.3, A=24, duty=.60, ph={(g, "ar"): 0., (-g, "ar"): .50}, surge=10, heave=3, roll=9 * g, yaw=13 * g, twist=7, pitch=3)          # an arm and a face, hand over jaw
    if not a: g = 1 if l == 4 else -1; return dict(T=1.8, A=21, duty=.68, ph={(g, "ar"): .0, (-g, "ar"): .36, (-g, "lg"): .70, (g, "lg"): 0.}, surge=7, heave=4, roll=6 * g, yaw=6, twist=5, pitch=3)          # three feet and a hip that scrapes
    if not l: g = 1 if a == 1 else -1; return dict(T=1.9, A=21, duty=.68, ph={(g, "ar"): .62, (-g, "ar"): .25, (g, "lg"): .0, (-g, "lg"): .45}, surge=8, heave=4.5, roll=-7 * g, yaw=5, twist=4, pitch=4)          # the head comes down like a crutch
    if m in (9, 6): g = 1 if m == 9 else -1; return dict(T=1.6, A=20, duty=.60, ph={(-g, "ar"): .0, (g, "lg"): .06, (g, "ar"): .52, (-g, "lg"): 0.}, surge=8, heave=6, roll=10 * g, yaw=6, twist=12 * g, pitch=5)          # rocks from corner to corner
    g = 1 if m == 5 else -1; return dict(T=2.0, A=20, duty=.64, ph={(g, "ar"): .55, (-g, "ar"): .12, (-g, "lg"): .0, (g, "lg"): 0.}, surge=8, heave=3, roll=-9 * g, yaw=9 * g, twist=4, pitch=2)          # on its flank, rowed along by the other side
def walk(m, deg=0.):
    y = style(m); T, Ad, du = y["T"], y["A"], y["duty"]
    def step(ph, u):
        x = (u - ph) % 1
        if x < du: return -Ad + 2 * Ad * x / du, 0.
        q = (x - du) / (1 - du); return Ad - 2 * Ad * S(q, 0, 1), sin(pi * q)
    def f(t):
        u = t / T; w = 2 * pi * u; P = cp(A.BASE[4]); H = {}
        for sd in (1, -1):
            s = P[sd]
            for k in ("ar", "lg"):
                dz, up = step(y["ph"].get((sd, k), 0), u); part = "head" if k == "ar" and gone(m, sd, k) else k
                if k == "lg" and gone(m, sd, k): continue
                h0 = np.array(FOOT(sd)) if part == "head" else (s.arm if k == "ar" else s.leg)[0].copy(); hi = 26 if part == "head" else 11
                if deg: r = math.radians(-dz / Ad * deg * du / 2); p = np.array((h0[0] * cos(r) + h0[2] * sin(r), h0[1] + hi * up, -h0[0] * sin(r) + h0[2] * cos(r)))
                else: p = h0 + (0, hi * up, dz)
                if part == "head": H[sd] = p, up
                else: (s.arm if k == "ar" else s.leg)[0] = p
        z = sin(w - .6) + .3 * sin(2 * w); one = np.sign(deg)
        for sd in (1, -1):
            s = P[sd]; s.p += np.array((3 * sin(w + .4), y["heave"] * (.5 - .5 * cos(2 * w + .5)), -y["surge"] * z * (.3 if deg else 1))); s.turn("bd1", Z, y["roll"] * sin(w)); s.turn("bd1", X, y["pitch"] * sin(w + 1.1)); s.turn("bd0", Z, y["twist"] * .5 * sin(w + .3)); s.turn("bd3", Z, -y["twist"] * sin(w + .9)); s.turn("bd2", Y, y["yaw"] * sin(w + .5)); s.turn("bd3", Y, y["yaw"] * .6 * sin(w)); [s.bend(f"tl{i}", Y, 8 * sin(w - i)) for i in range(3)]; s.wt += np.array((12, 6, 14)) * sin(w - 1.2)
            if sd in H: head_to(s, H[sd][0], 7); s.jaw = 3 + 12 * H[sd][1]
            else: [s.bend(f"nk{i}", X, 1.7 * sin(w - 1 - .2 * (11 - i))) for i in range(12)]; [s.bend(f"nk{i}", Y, 1.1 * sin(w - .2 * i)) for i in range(12)]; yaw(s, one * 16); s.jaw += 6 + 5 * sin(w)
        return P
    return f, T, (deg / fr_(T) if deg else 2 * Ad / du / 16 / T)
def lose(m, T=2.5):
    """it is off. the body drops onto the place where it stood, the heads look for what did it"""
    side = np.sign(sum(sd for (sd, k), b in BIT.items() if m & b)) or 1
    def f(t):
        k = out(t, .05, .42); P = pair(cp(V.OPEN if False else WHOLE), A.BASE[4], k, wave(t, .1, 1.1, NECK, .03)); bo = bump(t, .38, .72) + .4 * bump(t, .72, .95); e = 1 - S(t, 1.5, T - .1)
        for sd in P:
            s = P[sd]; s.p += np.array((side * 7 * bump(t, .1, .9), 5 * bo, 5 * bump(t, .1, .8))); s.bend("bd1", Z, -side * 10 * bump(t, .08, .8)); fr = not gone(m, sd, "ar")
            [s.bend(f"nk{i}", X, -2.6 * bump(t, .2, 1.4)) for i in range(4, 12)]; [s.bend(f"nk{i}", Y, 3.2 * sin(t * 9 - .2 * i) * S(t, .1, .4) * e) for i in range(12)]; yaw(s, -side * 34 * bump(t, .5, 2.2) * (1 if fr else .3)); s.jaw += 34 * bump(t, .15, 1.9); s.nod += 5 * bump(t, .15, 1.6); s.wt += np.array((20, 30, 40)) * sin(t * 13) * e
            if not fr and t > 1.3: head_to(s, FOOT(sd), 5, S(t, 1.3, 2.0))
        return P
    return f, T
WHOLE = cp(A.OPEN)
# ---- blows only a cripple has
def scythe(sd0, go=.75, end=1.25):
    """the head it walks on lets go of the floor and mows"""
    def f(t):
        def g(s, sd):
            if sd != sd0: [s.bend(f"nk{i}", X, -1.2 * bump(t, .1, end + .6)) for i in range(12)]; return s
            dn, x, up = S(t, 0, go * .85), S(t, go, end), S(t, end + .2, end + 1.0); q = blend(blend(s, A.LOW[4][sd], dn), s, up); q.arm, q.leg = s.arm, s.leg; yaw(q, sd * (-72 * dn * (1 - x) + 52 * x) * (1 - up)); q.jaw = s.jaw + 22 * dn * (1 - up); [q.bend(f"nk{i}", Y, -sd * 1.8 * bump(t, go, end)) for i in range(6)]; return q
        return share(cp(A.BASE[4]), g)
    return f, end + 1.15
def turned(P, th):
    c, s_ = cos(math.radians(th)), sin(math.radians(th)); R = np.array(((c, 0, s_), (0, 1, 0), (-s_, 0, c)))
    for s in P.values():
        s.p = R @ s.p; s.turn("bd1", Y, th)
        for v in (s.arm, s.leg): v[0] = R @ v[0]; v[1] = v[1] + th; v[2] = R @ v[2]
    return P
def reel(d, go=.8, end=2.0):
    """round and round on what it has left, both necks flung out by it"""
    def f(t):
        dn, up = S(t, 0, go * .9), S(t, end + .1, end + 1.0); x = S(t, go, end + .15)
        def g(s, sd): q = blend(blend(s, A.LOW[4][sd], dn), s, up); q.arm, q.leg = s.arm, s.leg; yaw(q, -sd * 34 * bump(t, go, end + .4) - d * 22 * dn * (1 - S(t, go, go + .4))); q.jaw = s.jaw + 26 * dn * (1 - up); hop = abs(sin(x * pi * 3)) * bump(t, go, end + .2); q.p[1] += 7 * hop; [v[0].__iadd__((0, 9 * hop, 0)) for v in (q.arm, q.leg)]; q.bend("bd1", Z, -d * 8 * bump(t, go, end + .3)); return q
        return turned(share(cp(A.BASE[4]), g), d * 360 * x)
    return f, end + 1.2
def flop(d, go=.6, end=.86):
    """to the side that no longer holds it: it lets itself fall on you"""
    def f(t):
        P = cp(A.BASE[4]); c, x, bk = S(t, 0, go), out(t, go, end), S(t, end + .35, end + 1.5)
        def g(s, sd):
            sh = d * (-10 * c * (1 - x) + 46 * x * (1 - bk)); r = -d * (-12 * c * (1 - x) + 27 * x * (1 - bk)); a = math.radians(r); q = s.p[0]; s.p[0] = q * cos(a) + sh; s.p[1] += q * sin(a) + 9 * c * (1 - x) + 11 * bump(t, go, end) - 3 * x * (1 - bk) + 4 * bump(t, end, end + .3); s.turn("bd1", Z, r); s.turn("nk11", Z, -r * .6)
            for v in (s.arm, s.leg): v[0] = v[0] + (sh * .85, 12 * bump(t, go, end) + 5 * bump(t, end + .5, end + 1.1), 0)
            [s.bend(f"nk{i}", Y, d * 2.6 * bump(t, go, end + .7) * sin(t * 9 - .25 * i)) for i in range(12)]; [s.bend(f"nk{i}", X, -2.2 * x * (1 - bk)) for i in range(5, 12)]; s.jaw += 24 * bump(t, go, end + .6)
        return each(P, g)
    return f, end + 1.65
def tail(d, go=.55, end=.85):
    """hips that no leg holds any more are a flail"""
    def f(t):
        P = cp(A.BASE[4]); c, x, bk = S(t, 0, go), S(t, go, end), S(t, end + .15, end + 1.0)
        def g(s, sd):
            y = d * (-30 * c * (1 - x) + 58 * x) * (1 - bk); s.turn("bd2", Y, y * .75); s.turn("bd3", Y, y * .45); [s.turn(f"tl{i}", Y, y * .2) for i in range(3)]; s.p[1] += 7 * bump(t, go - .1, end + .1); s.turn("bd0", Y, y * .25); yaw(s, -y * .4)
            if not gone(m_[0], sd, "lg"): r = math.radians(y); v = s.leg[0]; s.leg[0] = np.array((v[0] * cos(r) + v[2] * sin(r), v[1] + 8 * bump(t, go, end), -v[0] * sin(r) + v[2] * cos(r)))
        return each(P, g)
    return f, end + 1.1
m_ = [0]
def yank(go=.55, bite=.72, pull=.95, end=1.35, way=4.3):
    """teeth into the floor in front of you, and the rest of it comes after"""
    def f(t):
        dn, x, bk = S(t, 0, go), S(t, pull, end), S(t, end + .15, end + 1.0); hit = out(t, go, bite)
        def g(s, sd):
            q = blend(s, A.REAR[4][sd], dn * .85) if t < go else blend(blend(s, A.REAR[4][sd], .85), A.LOW[4][sd], hit); q = blend(q, A.CLOSE[4][sd], x) if t > pull else q; q = blend(q, s, bk); q.arm, q.leg = [v.copy() for v in s.arm], [v.copy() for v in s.leg]; q.p = s.p + np.array((0, 3 * dn - 4 * hit * (1 - bk) + 9 * bump(t, pull, end), 13 * dn * (1 - x))); q.turn("bd1", X, -6 * bump(t, pull, end + .1)); q.jaw = s.jaw + (34 * dn * (1 - hit) - (s.jaw - 1) * hit) * (1 - bk); q.arm[0] = q.arm[0] + np.array((0, 10 * bump(t, pull, end), -16 * bump(t, pull, end + .4))); return q
        return share(cp(A.BASE[4]), g)
    return f, end + 1.15, (lambda t: 16 * way * S(t, pull, end))
def coil(go=.95, end=1.45, way=6.5):
    """no limb left: it gathers itself like a spring and comes through the air"""
    def f(t):
        c, x, bk = S(t, 0, go), min(1, max(0, (t - go) / (end - go))), S(t, end + .15, end + 1.1); a = sin(pi * x)
        def g(s, sd): q = blend(blend(s, A.CLOSE[4][sd], c), A.LOW[4][sd], S(t, go, end)) if t < end + .15 else blend(A.LOW[4][sd], s, bk); q.arm, q.leg = s.arm, s.leg; q.p = s.p + np.array((0, -3 * c * (1 - x) + 36 * a + 4 * bump(t, end, end + .35), 22 * c * (1 - S(t, go, go + .2)))); q.turn("bd1", X, 13 * a * cos(pi * x)); q.turn("bd0", X, 9 * c * (1 - x)); q.turn("bd3", X, -10 * c * (1 - x)); yaw(q, -sd * 24 * a); q.jaw = s.jaw + 32 * S(t, go - .2, go) * (1 - S(t, end, end + .1)) * (1 - bk); return q
        return share(cp(A.BASE[4]), g)
    return f, end + 1.25, (lambda t: 16 * way * min(1, max(0, (t - go) / (end - go))))
# ---- which state does what
def add4(m, name, f, T, loop=0, **i):
    def h(t): m_[0] = m; return f(t)
    A.add("4" + code(m), name, within(m, h), T, loop, joined=("body",), **i)
two = lambda t, *n: [x for q in n for x in t(q)]
def build(m):
    a = [sd for sd in (1, -1) if not gone(m, sd, "ar")]; l = [sd for sd in (1, -1) if not gone(m, sd, "lg")]; lost = 4 - len(a) - len(l); st = "step"
    add4(m, "idle", idle(m), 4., 1, slow=1, events=ev((1.2, "breath"), (2.6, "drag"))); f, T, p = walk(m); add4(m, "walk", f, T, 1, pace=p, events=ev((.05, st), (T * .5, "drag"), (T * .62, st)))
    for n, g in (("turn_r", -1), ("turn_l", 1)): f, T, w = walk(m, g * 34.); add4(m, n, f, T, 1, turns=w, events=ev((.1, st), (T * .5, "drag")))
    f, T = lose(m); add4(m, "lose", f, T, slow=1, open=[4, fr_(2.0)], events=ev((.0, "burst"), (.1, "wail"), (.4, "thud"), (1.5, "gasp"))); f, T = A.hurt(4); add4(m, "stagger", f, T, slow=1, events=ev((0., "pain"))); f, T = A.pant(4); add4(m, "pant", f, T, slow=1, open=[2, fr_(2.4)], events=ev((.3, "gasp"), (1., "gasp"), (1.7, "gasp")))
    add4(m, "fall", A.down(4, V.LCH), 1.95, slow=1, events=ev((.1, "pain"), (1.3, "thud"))); f, T = A.rise(V.LCH, 4); add4(m, "rise", f, T, slow=1, events=ev((.1, "creak"), (1., "throw"), (1.1, "roar")))
    H = A.HEADS[4]; f, T = A.single(4, A.REAR, A.CLOSE, go=.55, at=.68, hold=.25, back=.7, inward=54); add4(m, "nip", f, T, strikes=hits(.56, .74, H, 7), events=ev((.05, "creak"), (.55, "swish"), (.70, "snap")), links=[fr_(1.2)])
    f, T = A.herd(); add4(m, "herd", f, T, strikes=[], danger=[fr_(1.), fr_(1.5)], events=ev((.1, "breath"), (.95, "swish"), (1.45, "snap"))); f, T = A.fed(); add4(m, "fed", f, T, slow=1, held="maw", release=fr_(3.75), events=ev((.1, "chew"), (1.6, "bite2"), (2.1, "bite2"), (2.6, "bite2"), (3.7, "throw")))
    N = lambda sd: TAG[sd].lower()
    if len(a) == 2:
        f, T = A.many(4, [(1, 0, 27), (-1, .28, -27), (1, 1.2, 25), (-1, 1.2, -25)], 2.7); add4(m, "pecks", f, T, strikes=[*hits(.43, .60, ("headR",), 6), *hits(.71, .88, ("headL",), 6), *hits(1.63, 1.80, H, 8)], events=ev((.57, "snap"), (.85, "snap"), (1.77, "snap")), open=[fr_(1.95), fr_(2.6)])
    if len(a) != 1 or lost == 3:
        f, T = A.scissor(4, .75, .95); add4(m, "scissor", f, T, strikes=hits(.77, .98, H + ("neck",), 9), events=ev((.1, "breath"), (.75, "swish"), (.97, "snap")))
    if len(a) == 1:
        fr, cr = a[0], -a[0]; f, T = A.single(4, A.REAR, A.LOW, go=.6, at=.73, hold=.2, back=.75, sides=fr, yaw_=fr * 27); add4(m, "peck_" + N(fr), f, T, strikes=hits(.61, .78, ("head" + TAG[fr],), 8), events=ev((.05, "creak"), (.6, "swish"), (.75, "snap")), links=[fr_(1.2)])
        f, T = scythe(cr); add4(m, "scythe_" + N(cr), f, T, strikes=hits(.77, 1.24, ("head" + TAG[cr], "neck"), 9), events=ev((.05, "creak"), (.75, "swish"), (1.6, "thud")), open=[fr_(1.4), fr_(2.2)])
    if not a: f, T = A.hammer(4, .7, .85, lag=.5); add4(m, "stomps", f, T, strikes=[*hits(.73, .89, ("headR", "neck"), 9), *hits(1.23, 1.39, ("headL", "neck"), 9)], events=ev((.1, "creak"), (.86, "thud"), (1.36, "thud")), open=[fr_(1.5), fr_(2.3)])
    for sd in a: f, T = A.paw(4, sd); add4(m, "paw_" + N(sd), f, T, strikes=hits(.56, .82, ("hand" + TAG[sd],), 6), events=ev((.1, "grunt"), (.56, "swish")))
    for sd in l: f, T = A.mule(4, sd); add4(m, "mule_" + N(sd), f, T, behind=1, strikes=hits(.5, .72, ("foot" + TAG[sd],), 7), events=ev((.1, "grunt"), (.5, "swish")))
    if not l and a:
        for n, d in (("tail_r", 1), ("tail_l", -1)): f, T = tail(d); add4(m, n, f, T, behind=1, strikes=hits(.57, .87, ("tail",), 8), events=ev((.1, "drag"), (.55, "swish"), (.9, "thud")))
    if not l: f, T, r = yank(); add4(m, "yank", f, T, road=r, strikes=[*hits(.57, .76, H, 7), *hits(.98, 1.36, ("belly",), 9)], events=ev((.05, "creak"), (.55, "swish"), (.74, "snap"), (1., "drag"), (1.35, "thud")), open=[fr_(1.5), fr_(2.3)])
    if l and a: f, T, r = A.maw(); add4(m, "maw", f, T, road=r, strikes=hits(.87, 1.3, ("maw",), 12), events=ev((.1, "inhale"), (.85, "roar"), (1.08, "snap")), open=[fr_(1.25), fr_(2.2)])
    if l and (lost == 1 or not a):
        f, T, r, end = A.charge(4, T=1.15 if lost > 1 else 1., way=8. if lost > 1 else 9.); add4(m, "charge", f, T, road=r, strikes=hits(.98, end + .05, (*H, "belly"), 9), events=ev((.05, "grunt"), (.95, "roar"), (1.2, st), (1.5, "drag"), (1.8, st), (end + .2, "drag"))); f, T = A.crash(4); add4(m, "crash", f, T, slow=1, k=1.3, open=[fr_(.3), fr_(2.4)], events=ev((0., "crash"), (.45, "thud")))
    if lost == 3 or m in (9, 6): d = 1 if (a or l)[0] > 0 else -1; f, T = reel(d); add4(m, "reel", f, T, k=.6, strikes=hits(.95, 2.0, H + ("neck",), 9), events=ev((.05, "wail"), (.8, "swish"), (1.2, "thud"), (1.6, "thud"), (2., "thud")), open=[fr_(2.2), fr_(3.1)])
    side = [sd for sd in (1, -1) if left(m, sd) == 0]
    for sd in side: f, T = flop(sd); add4(m, "flop_" + N(sd), f, T, strikes=hits(.62, .90, ("belly",), 10), events=ev((.05, "creak"), (.6, "wail"), (.86, "thud")), open=[fr_(1.), fr_(2.)])
    if not a: f, T = A.inhale(); add4(m, "inhale", f, T, strikes=[], danger=[fr_(2.74), fr_(2.92)], events=ev((.4, "inhale"), (1.5, "inhale"), (2.8, "snap")), open=[fr_(3.), fr_(3.5)])
    if m == 15: f, T, r = coil(); add4(m, "coil", f, T, road=r, strikes=hits(1.0, 1.5, (*H, "belly"), 11), events=ev((.05, "creak"), (.5, "breath"), (.95, "wail"), (1.45, "thud")), open=[fr_(1.6), fr_(2.4)])
    f, T, i = death4(m); A.add("4" + code(m), "split", f, T, joined=(), k=.5, slow=1, place="tear", late=i, events=ev((.1, "tear"), (1.3, "burst"), (1.4, "throw"), (2.25 + max(i.values()), "thud"), (3.6, "twitch"), (5.7, "wail"), (7., "wail")))
# ---- its death in phase 4: who tears, who follows, who gets up first, and on what
def tlay(s, sd, m, k=1.):
    """one half that lacks something, on its side"""
    f, h = gone(m, sd, "ar") * k, gone(m, sd, "lg") * k; g = (f * 1., h * 1.); s.p[1] -= TDROP * (g[0] + g[1]) / 2 * .97; pit = -math.degrees(math.atan2(TDROP * (g[0] - g[1]), 98)); s.turn("bd1", X, pit); s.turn("nk11", X, -pit * .8); return s
_tw = {}
def tstate(m):
    if m not in _tw: _tw[m] = {n: {sd: tlay(src[sd].copy(), sd, m, k) for sd in (1, -1)} for n, src, k in (("LOOK", LOOK0, 1.), ("GRAB", GRAB0, 1.), ("RING", RING0, .55), ("DROP", DROP0, 1.))}
    return _tw[m]
LOOK0, GRAB0, RING0, DROP0 = cp(V.LOOK), cp(V.GRAB), cp(V.RING), cp(A.DROP)
GAIT2 = {(0, 0): (1., 0.), (1, 0): (.68, 1.), (0, 1): (.58, 1.), (1, 1): (.42, 1.)}          # how far a stride goes
def run2(m):
    """both legs: a gallop. hind leg alone: it shoves its own shoulder along. arm alone: it hauls. nothing: it throws itself in waves, like a landed fish"""
    def run(t):
        T = V.RUN_T; u = t / T; P = {}
        for sd in (1, -1):
            ga, gl = gone(m, sd, "ar"), gone(m, sd, "lg"); k, _ = GAIT2[int(ga), int(gl)]; L = tstate(m); s = blend(L["LOOK"][sd], L["GRAB"][sd], .45); uu = u + (0 if sd > 0 else .37); w = 2 * pi * uu; o = 0 if sd > 0 else 2.
            if not ga and not gl: V.runner(s, sd, uu)
            else:
                for v, S0, lost, ph in ((s.arm, LOOK0[sd].arm[0], ga, 0.), (s.leg, LOOK0[sd].leg[0], gl, .5)):
                    if lost: continue
                    x = (uu - ph) % 1; d = .44; Ad = 34 * k; z, y = (-Ad + 2 * Ad * x / d, 0) if x < d else (Ad - 2 * Ad * S((x - d) / (1 - d), 0, 1), 24 * sin(pi * (x - d) / (1 - d))); v[0] = np.array((S0[0], 4.5 + y, (-56 if v is s.arm else 62) + z)); v[1] = np.array(0.); v[2] = unit((sd * .15, 1, 1. if v is s.arm else -1.))
                if ga and gl: s.p += np.array((sd * 7 * sin(w), 11 * max(0, sin(w * 2)), 0)); s.turn("bd1", X, 6 * sin(w * 2 + .8)); [s.turn(b, Y, 15 * sin(w - j * 1.1)) for j, b in enumerate(("bd0", "bd2", "bd3"))]; s.turn("nk11", Y, -15 * sin(w))
                elif ga: s.p += np.array((3 * sin(w), 8 * max(0, sin(w + 2.4)), 0)); s.turn("bd1", X, 6 * sin(w + 2.0)); s.turn("bd3", Y, 8 * sin(w)); s.turn("nk11", X, -5 * sin(w + 2.))
                else: s.p += np.array((3 * sin(w), 7 * max(0, sin(w - .8)), 0)); s.turn("bd1", X, 7 * sin(w - .5)); s.turn("bd2", Y, 13 * sin(w)); s.turn("bd3", Y, 11 * sin(w - .7))
            z = 1. + .5 * (ga + gl)
            for i in range(12): s.bend(f"nk{i}", X, 2.7 * z * sin(w - .34 * (11 - i) + o)); s.bend(f"nk{i}", Y, 2.4 * z * sin(w - .28 * (11 - i) + o + 1))
            s.jaw = 26 + 9 * sin(w + o); s.lash = .35; s.limp = .25; s.t = 0; s.cord = 0; s.lace = 0; s.wt += np.array((20, 12, 26)) * sin(w + 1); P[sd] = s
        return P
    return run
def twin_within(m, f, **kw):
    def g(t):
        st = tstate(m); keep = V.LOOK, V.GRAB, V.RING, V.run, A.LOOK, A.GRAB, A.DROP; V.LOOK, V.GRAB, V.RING, A.LOOK, A.GRAB, A.DROP = st["LOOK"], st["GRAB"], st["RING"], st["LOOK"], st["GRAB"], st["DROP"]; V.run = run2(m)
        try: P = f(t)
        finally: V.LOOK, V.GRAB, V.RING, V.run, A.LOOK, A.GRAB, A.DROP = keep
        return finish(P, m, t, sag=False, **kw)
    return g
def death4(m):
    nR, nL = left(m, 1), left(m, -1); w = {1: nR, -1: nL}; late = {1: .0, -1: .0} if nR == nL else {1 if nR < nL else -1: .5, -1 if nR < nL else 1: 0.}          # the side that still has legs walks off, the other is torn along
    first = -1 if nL >= nR else 1; up = {first: 4.1, -first: 5.4 - .5 * (nR == nL == 0)}; pull = [sd for sd in (1, -1) if w[sd] == 0]
    def tear(t):
        P = {}; O, L_ = A.OPEN, tstate(m)["LOOK"]
        for sd in (1, -1):
            a, dl = up[sd], late[sd]; sh = S(t, .1, .8) * (1 - S(t, 1. + dl, 1.5 + dl)); g = S(t, 1. + dl, 1.95 + dl) ** 1.5; s0 = O[sd].copy(); s0.p[0] += sd * 5 * S(t, .3, 1.)
            hl = S(t, .2, .95) * (1 - g)                          # how it is torn: arms claw outwards, legs step away, a half with neither hangs its teeth into the floor and hauls
            if gone(m, sd, "ar") and gone(m, sd, "lg"): yaw(s0, -sd * 62 * hl); [s0.bend(f"nk{i}", X, 1.6 * hl * (1 + sin(t * 9))) for i in range(5, 12)]
            elif gone(m, sd, "lg"): s0.turn("bd1", Y, sd * 7 * hl); s0.arm[0] = s0.arm[0] + (sd * 20 * hl, 0, -8 * hl)
            elif gone(m, sd, "ar"): s0.turn("bd1", Y, -sd * 7 * hl); s0.leg[0] = s0.leg[0] + (sd * 18 * hl, 0, 8 * hl)
            else: s0.arm[0] = s0.arm[0] + (sd * 12 * hl, 0, 0); s0.leg[0] = s0.leg[0] + (sd * 12 * hl, 0, 0)
            s = blend(s0, V.FELL[sd], g, wave(t, 1.15 + dl, 2.05 + dl, NECK, .03)); s.p[1] += 3 * bump(t, 1.93 + dl, 2.25 + dl) + 1.2 * bump(t, 2.3 + dl, 2.5 + dl); s.p[0] += 1.6 * sh * sin(t * 47 + sd); tw = bump(t, a - .9, a - .65) + .7 * bump(t, a - .5, a - .3); s.arm[0] = s.arm[0] + np.array((0, 7, -6)) * tw; [s.bend(f"nk{i}", Z, (1.6 + 1.2 * (w[sd] == 0)) * tw * sin(i)) for i in range(12)]; s.jaw = 12 + 22 * sh + 9 * tw
            if t > a - .1:
                k = S(t, a, a + 1.5); q = blend(s, L_[sd], k, {**wave(t, a + .25, a + 1.35, NECK, .055), **{n: S(t, a - .1, a + 1.3) for n in ("bd0", "bd1", "bd2", "bd3", "tl0", "tl1", "tl2")}}); b = bump(t, a + .3, a + 2.); q.p[0] += (3.5 + 3 * (2 - w[sd])) * b * sin(t * 9); q.p[1] -= 7 * bump(t, a + .75, a + 1.35) * (w[sd] > 0); q.bend("bd1", Z, 4 * b * sin(t * 9 + 1)); q.limp = 1 - .4 * k; q.jaw += 14 * bump(t, a + 1.3, a + 2.2); s = q
                if w[sd] == 1: j = bump(t, a + .5, a + 1.1); s.p[1] -= 12 * j; s.jaw += 14 * j          # tries to stand on what is not there, and goes down again
            s.lace = 0.; s.t = t; P[sd] = s
        return P
    def f(t):
        a = S(t, 0, .9); return tear(t - .3) if t > .9 else {q: V.blend(V.LCH[q], A.OPEN[q], a) for q in (1, -1)}
    return within(m, f, sag=False), 8.1, late
# ---- the common end, for every state
def end_of(m):
    nR, nL = left(m, 1), left(m, -1); n = nR + nL; info = dict(spin=.30 + .70 * n / 4, arm=(1 + .22 * (nR - nL), 1 - .22 * (nR - nL)), lead={1: .9 * max(0, nL - nR) / 2, -1: .9 * max(0, nR - nL) / 2}, code=code(m))
    def feast(t):
        P = V.feast(t); k = S(t, 1.4, 2.2)
        for sd in (1, -1):
            s, w = P[sd], left(m, sd)
            if w == 0: q = sin(2 * pi * .9 * t + sd); [s.turn(b, Y, 9 * k * sin(2 * pi * .9 * t - j)) for j, b in enumerate(("bd2", "bd3"))]; [s.bend(f"nk{i}", X, 2.6 * k * sin(2 * pi * 1.1 * t - .5 * i)) for i in range(3, 12)]; s.p[1] += 3 * k * q          # it can only chew and coil
            elif w == 1: j = bump((t * .9 + (sd > 0) * .4) % 1, .0, .55); s.p[1] -= 9 * k * j; s.bend("bd1", X, (-7 if gone(m, sd, "ar") else 7) * k * j)          # it keeps falling over the missing one, and never lets go
        return P
    def death(t):
        P = V.death(t); k = 1 - S(t, 3.2, 4.6)
        for sd in (1, -1):
            s, w = P[sd], left(m, sd); od = 0 if sd > 0 else .37
            if not gone(m, sd, "ar"): s.arm[0] = s.arm[0] + np.array((sd * 10, 16, -14)) * abs(sin(t * (5 + w) + od)) * k * S(t, .4, 1.) * (1.6 if n < 4 else .5)          # what is left paddles for the edge
            if not gone(m, sd, "lg"): s.leg[0] = s.leg[0] + np.array((sd * 6, 14, 16)) * abs(sin(t * (4 + w) + od + 1)) * k * S(t, .7, 1.4) * (1.6 if n < 4 else .5)
            if w == 0: [s.bend(f"nk{i}", X, (3.2 * S(t, .8, 3.4) + 1.5 * k * sin(t * 6 - .4 * i))) for i in range(6, 12)]; s.jaw += 16 * bump(t, 1.6, 2.4) + 16 * bump(t, 3.4, 4.)          # a knot, pulled tight
            if w == 1: s.turn("bd1", X, (-1 if gone(m, sd, "ar") else 1) * 12 * S(t, .9, 2.4)); s.p[1] -= 5 * S(t, 1., 2.4)          # the end without a limb goes under first
        return P
    return twin_within(m, feast), twin_within(m, death), info
def twins(x, y):
    m = (3 if x else 0) | (12 if y else 0); s = ("a" if x else "") + ("c" if y else ""); s2 = ("b" if x else "") + ("d" if y else ""); k = GAIT2[int(x), int(y)][0]; far = dict(snatch=k, pounce=.55 + .45 * k)
    for name, (f, T, loop, i) in list(A.M["R"].items()):
        i = dict(i); 
        if name in ("walk", "run"): i["pace"] *= k
        if i.get("road"): r = i["road"]; i["road"] = (lambda t, r=r, q=far.get(name, 1): r(t) * q)
        g = (lambda t, f=f: V.run(t * V.RUN_T / 1.3)) if name == "walk" else (lambda t: V.run(t)) if name == "run" else f; A.M.setdefault("R" + s, {})[name] = A.M.setdefault("L" + s2, {})[name] = (twin_within(m, g), T, loop, i)
    if s == "ac":          # nothing to jump with: it rolls over you
        def roll(t, go=.55, end=1.25):
            P = cp(V.LOOK); c, z, b = S(t, 0, go), S(t, go, end), S(t, end + .1, end + .7)
            for sd in P: q = P[sd]; q.p[1] += 16 * bump(t, go, end); q.turn("bd1", Z, sd * (-14 * c * (1 - z) + 0 * z) + sd * 24 * bump(t, go, end)); [q.turn(b_, Y, sd * 24 * bump(t, go - .2, end) * (1 if j else -1)) for j, b_ in enumerate(("bd0", "bd3"))]; [q.bend(f"nk{i}", Y, sd * 4 * bump(t, go - .1, end + .3)) for i in range(12)]; q.jaw += 22 * bump(t, .2, end); q.lace = 0
            return P
        i = dict(joined=(), k=1.1, strikes=hits(.6, 1.25, ("head", "belly"), 8), road=lambda t: 16 * 4.6 * S(t, .55, 1.25), events=ev((.05, "creak"), (.55, "wail"), (1.2, "thud"))); A.M["R" + s]["pounce"] = A.M["L" + s2]["pounce"] = (twin_within(m, roll), 1.95, 0, i)
def guard(b, F):
    m = sum(1 << "abcd".index(c) for c in b[1:]); up = []
    for P in F:
        g = {}
        for sd in P:
            _, Q, R = tips(P[sd]); w = 0
            for k in ("ar", "lg"):
                L = LIMB[sd, k]; h = IX[L.home]; S_ = Q[h] + R[h] @ (L.p[0] - PIV[h]); w = max(w, (15. if k == "lg" else 13.) - S_[1])
                if gone(m, sd, k): v = P[sd].arm if k == "ar" else P[sd].leg; W = v[0] + (L.p[2] - L.p[3]); E = S_ + unit(W - S_) * L.l[0]; w = max(w, 11. - E[1])
            g[sd] = min(max(w, 0), 20)
        up.append([max(g.values())] * 2 if b[0] == "4" else [g[1], g[-1]])
    up = np.array(up); n = len(up); soft = np.array([[up[max(0, i-2):i+3, j].max() * .5 + up[max(0, i-2):i+3, j].mean() * .5 for j in (0, 1)] for i in range(n)])
    for P, (x, y) in zip(F, soft): P[1].p[1] += x; P[-1].p[1] += y
    return F
A.GUARD = guard
for m in range(1, 16): build(m)
for x, y in ((1, 0), (0, 1), (1, 1)): twins(x, y)
for m in range(1, 16):
    fe, de, info = end_of(m); A.M["5" + code(m)] = {}
    for n, f in (("idle", fe), ("death", de)): o = A.M["5"][n]; A.M["5" + code(m)][n] = (f, o[1], 0, dict(o[3], end=info, slow=1))
if __name__ == "__main__": print({b: len(v) for b, v in A.M.items()}, sum(len(v) for v in A.M.values())); print({b: [n for n in v if n not in ("idle", "walk", "turn_r", "turn_l", "lose", "stagger", "pant", "fall", "rise", "split", "nip", "herd", "fed")] for b, v in A.M.items() if b[0] == "4"})
