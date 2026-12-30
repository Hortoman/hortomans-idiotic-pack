"""Humbaba's moves, asked of his skeleton through ../../ik. python3 moves.py -> pictures/ and models/
walk()   the walk he uses: two strides on four, three skips on three, and back, as apes do
maul()   the grab, after the Blood-starved Beast
four()   the first study: the knuckle-walk on four, broken: long right arm like a crutch, the left one with an elbow too many comes late, takes little weight and, every second stride, gives way
three()  the same beast on three: the left hand is busy, the right arm vaults the body over itself, the legs hop after it, one of them dragged
seize()  a study of one hand: it finds a man, closes until every finger touches, lifts him to the eyes
hands()  what the fingers can say"""
import sys, math
from flesh import *
from mesh import scene
from scipy.ndimage import gaussian_filter1d
ROOT0 = None
FINGERS = {  # (knuckle, middle, end) of the four fingers from -x to +x; fan; thumb (across, bend, bend)
    "rest": ([(12, 18, 9), (9, 20, 9), (13, 22, 10), (18, 27, 12)], (-7, -2, 3, 8), (8, 12, 10)), "splay": ([(-24, 10, 6)] * 4, (-20, -7, 7, 20), (-14, 0, -6)), "hook": ([(-16, 80, 54)] * 4, (-10, -3, 4, 11), (18, 24, 34)),
    "fist": ([(80, 102, 62)] * 4, (0, 0, 0, 0), (74, 38, 44)), "knuckles": ([(-26, 98, 60)] * 4, (-5, -1, 2, 5), (24, 22, 24)), "limp": ([(34, 30, 16), (40, 36, 18), (38, 40, 20), (30, 34, 18)], (-3, -1, 1, 3), (20, 16, 14)), "claw": ([(4, 46, 34)] * 4, (-13, -4, 5, 14), (14, 22, 30))}
def mixh(a, b, t): f = lambda x, y: np.array(x, float) * (1 - t) + np.array(y, float) * t; return tuple(f(x, y) for x, y in zip(a if not isinstance(a, str) else FINGERS[a], b if not isinstance(b, str) else FINGERS[b]))
def ripple(h_, u, amp=14, lag=.12): """the fingers one after the other: what makes a hand look alive"""; f, sp, th = FINGERS[h_] if isinstance(h_, str) else h_; f = np.array(f, float); return np.array([[a + amp * k * math.sin(2 * math.pi * (u - i * lag)) for a, k in zip(x, (.6, 1, .7))] for i, x in enumerate(f)]), sp, th
class Humbaba:
    def __init__(s, paint=True, phase=1):
        s.phase = phase; s.S, s.B = build(paint, phase); s.J = {"R": ("upperR", "foreR"), "L": ("upperL", "foreL") if phase == 4 else ("upperL", "midL", "foreL")}; S = s.S; s.hand0 = {n: np.stack((np.cross(s.B.hands[n].back, s.B.hands[n].along), s.B.hands[n].along, s.B.hands[n].back), 1) for n in "RL"}; s.meta0 = {n: S["shin" + n]["tail"] - S["meta" + n]["tail"] for n in "RL"}; s.pole = {n: unit(S["thigh" + n]["tail"] - (S["thigh" + n]["head"] + S["shin" + n]["tail"]) / 2) for n in "RL"}
        s.knuckle = {n: s.reach_of(n) for n in "RL"}
    def body(s, at=(0, 0, 0), hips=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), jaw=0, clav=((0, 0, 0), (0, 0, 0)), split=None):
        """turns in degrees (nod back +, look to +x -, lean); hips and head in the world, spine and chest on what carries them"""
        stance(s.phase); T = lambda a: ry(a[1]) @ rx(a[0]) @ rz(a[2]); P = Pose(s.S); P.root("hips", T(hips), s.S["hips"]["head"] + at); P.turn("spine", T(spine)); P.turn("chest", T(chest)); P.blend(("neck1", "neck2", "head"), T(head)); P.turn("jaw", TILT @ rx(-jaw) @ TILT.T)
        P.jaw = (15 * min(1, max(0, (jaw + 5) / 9)) + max(0.0, (jaw - 6) * .55) if split is None else split, min(1, max(0, (jaw + 5) / 9))); s.halves(P)
        for n, a in zip("RL", clav): P.turn("clav" + n, T(a))
        return P
    def halves(s, P, drop=(0, 0)):
        """the two halves of the jaw, each on its own hinge: how far apart, and how far each has dropped. The left one hangs lower and twisted; shut, they come together like pincers"""
        sp, free = P.jaw
        for i, (n, k) in enumerate((("R", -1), ("L", 1))): P.turn("jaw" + n, TILT @ ry(-k * sp * (1.0 if k > 0 or s.phase == 4 else .85)) @ rz(k * sp * (.30 if k < 0 or s.phase == 4 else .62)) @ rx(-((0 if s.phase == 4 else (26 if s.phase == 3 else 9) if k > 0 else 1) + drop[i]) * free) @ TILT.T)
    def eyes(s, P, at, lids=0.0):
        """both eyes find a place; lids: no longer used, he has none"""
        for n, k in (("R", -1), ("L", 1)):
            e = "eye" + n; c = P.seat(e); P.turn(e); f = P.R["head"] @ (s.S[e]["tail"] - s.S[e]["head"]); d = unit(V(*at) - c); d = unit(d + P.R["head"] @ (TILT @ V(.20, -.13, 0))) if n == "L" and s.phase < 4 else d; g = math.degrees(math.acos(np.clip(unit(f) @ d, -1, 1))); d = d if g < 32 else unit(unit(f) + (d - unit(f)) * 32 / g); P.aim(e, d, P.R["head"] @ (TILT @ V(0, 1, 0)))
    def reach_of(s, n, fingers="knuckles"):
        """from the wrist to where the bent middle fingers touch the ground, in the axes of the hand at rest"""
        T = Pose(s.S); T.root("hand" + n, np.eye(3), (0, 0, 0)); curl(T, s.B.hands[n], *FINGERS[fingers]); return np.mean([(T.H[f[1]] + T.tail(f[1])) / 2 for f in s.B.hands[n].fingers[1:3]], 0)
    def elbow(s, P, n, wrist):
        """where the elbow goes if nobody says: out and high, whatever way the arm points, and never from one side to the other between two pictures"""
        u = unit(V(*wrist) - P.seat(s.J[n][0])); k = -1 if n == "R" else 1; q = 1 - u * u; return V(k * .95 * q[0], .80 * q[1], .40 * q[2])
    def three_(s, P, names, wrist, pole):
        """the arm with an elbow too many, worked out and not searched for: the two upper bones share one bow that opens as he reaches, so it cannot jump"""
        S = s.S; p = P.seat(names[0]); t = V(*wrist); A, B, C = (S[q]["L"] for q in names); v = t - p; L = float(np.linalg.norm(v)); u = v / max(L, 1e-9); top = (A + B + C) * .998; P.miss[names[-1]] = max(0.0, L - top); l = min(L, top); b = math.radians(58) * (1 - mj(l / top, .35, 1)); D = math.sqrt(A * A + B * B + 2 * A * B * math.cos(b)); l = min(max(l, abs(D - C) + .05), (D + C) * .9999)
        e = unit(V(*pole) - u * (u @ V(*pole))); c = (D * D + l * l - C * C) / (2 * D * l); k2 = p + u * D * c + e * D * math.sqrt(max(0, 1 - c * c)); w = unit(k2 - p); f = unit(e - w * (w @ e)); x = (D * D + A * A - B * B) / (2 * D); k1 = p + w * x + f * math.sqrt(max(0, A * A - x * x)); Q = [p, k1, k2, p + u * l]
        r = [S[names[0]]["head"]] + [S[q]["tail"] for q in names]; m = [unit(np.cross(r[i + 1] - r[i], r[i + 2] - r[i + 1])) for i in (0, 1)]; P._lay(names, Q, [m[0], m[0], m[1]], [np.cross(e, u)] * 3); return Q[-1]
    def arm(s, P, n, wrist, hand, fingers, bow=None):
        """hand: (along, back) of the hand in the world"""
        names = s.J[n]; bow = s.elbow(P, n, wrist) if bow is None else bow; w = P.limb(names, wrist, bow) if n == "R" or s.phase == 4 else s.three_(P, names, wrist, bow)
        a, b = unit(V(*hand[0])), V(*hand[1]); b = unit(b - a * (a @ b)); P.world("hand" + n, np.stack((np.cross(b, a), a, b), 1) @ s.hand0[n].T); curl(P, s.B.hands[n], *(FINGERS[fingers] if isinstance(fingers, str) else fingers)); return w
    def planted(s, P, n, ground, tilt, fingers="knuckles", bow=None, yaw=0):
        """on its knuckles: the middle of the bent fingers stays on `ground` while the hand rolls over it"""
        Q = ry(yaw) @ rx(-tilt); a, b = Q @ V(0, -1, 0), Q @ V(0, 0, -1); R = np.stack((np.cross(b, a), a, b), 1) @ s.hand0[n].T; k = s.knuckle[n] if isinstance(fingers, str) else s.knuckle[n]; s.arm(P, n, V(*ground) + (0, .95 * HS * .75, 0) - R @ k, (a, b), fingers, bow)
    def leg(s, P, n, foot, pitch=0.0, yaw=0.0, heel=0.0):
        """foot: where the ankle would be if the sole lay flat. pitch lifts the heel about the toes; heel leans the long foot"""
        toe = V(0, -1.4, -5.0); Q = ry(yaw); F = Q @ rx(-pitch); ankle = V(*foot) + Q @ toe - F @ toe; hock = ankle + Q @ rx(-pitch * .55 + heel) @ s.meta0[n]; u = unit(hock - P.seat("thigh" + n)); X = V(1, 0, 0); o = s.pole[n]; k = o[0] / math.hypot(o[1], o[2]); fore_ = unit(np.cross(X, u))          # the knee: before the line from hip to hock whichever way that line points, and as far out as at rest
        e = P.limb(("thigh" + n, "shin" + n), hock, fore_ + X * k); d = ankle - e; P.aim("meta" + n, d, np.cross(Q @ X, d)); P.world("foot" + n, F)
        if hasattr(s.B, "tips"): b = "heel" + n; P.turn(b); P.aim(b, P.at("meta" + n, s.B.tips[n]) - P.seat(b), P.R["shin" + n] @ s.S[b]["F"][:, 2])          # the tendon follows the heel bone
    def finish(s, poses, loop=True):
        """what hangs: first the halves of the jaw, thrown about by the head, each at its own pace; then every rope"""
        n = len(poses); y = np.array([P.at("head", h(0, -6, -8)) for P in poses]); order = list(range(n)) * (3 if loop else 1); x, v = np.zeros(2), np.zeros(2); k, c = np.array((.16, .095)), np.array((.80, .87))
        for m, i in enumerate(order):
            j, l = ((i - 1) % n, (i + 1) % n) if loop else (max(0, i - 1), min(n - 1, i + 1)); push = float(np.clip((y[l] - 2 * y[i] + y[j])[1], -2, 2)); v = v * c - k * x + np.array((1.7, 2.6)) * push; x = np.clip(x + v, -12, 24)
            if m >= len(order) - n: s.halves(poses[i], x)
        return Strands(s.S, s.B.chains, damp=.93, weight=.42, floor=.5).run(poses, loop, sub=3)
def smoothed(x, k, loop=True): return gaussian_filter1d(np.array(x, float), k, axis=0, mode="wrap" if loop else "nearest")
STRIDE4, N4 = 33.0, 76
def gait4(): return Gait(STRIDE4, footL=Limb((7.5, 1.9, 13), .00, .64, 11, 5.5), handR=Limb((-15, 0, -17), .17, .66, 13, 9), footR=Limb((-8.5, 1.9, 14), .53, .60, 10, 6.5, .3), handL=Limb((14, 0, -15), .80, .40, 8, 10, .75, .35))
def four(M, n=N4):
    g = gait4(); bodies = []
    for i in range(n):
        u = 2 * i / n; w = {k: g.load(k, u) for k in g.limbs}; slip = bump(np.array(u), 2.0, .13) + bump(np.array(u), 0.0, .13)                  # the second time the left hand takes weight, it gives way
        bodies.append((-3.2 * w["handR"] + 1.2 * w["handL"] + 1.4 * (w["footL"] - w["footR"]), -6.8 + 2.0 * w["handR"] - 2.4 * w["handL"] - 4.2 * slip, 7 + 1.5 * math.sin(2 * math.pi * (u - .1)), -31 - 4 * w["handL"] + 3.5 * w["handR"] - 4.5 * slip, 7 * math.sin(2 * math.pi * (u + .08)), 5.0 * (w["footR"] - w["footL"]), 9 * (w["handR"] - .5) - 9 * w["handL"] - 9 * slip, slip, w["handR"]))
    b = smoothed(bodies, 2.2); late = smoothed(np.roll(b, 3, axis=0), 1.6); poses = []
    for i in range(n):
        u = 2 * i / n; x, y, z, nod, yaw, roll, twist, slip, crutch = b[i]; L = late[i]; tic = bump(np.array(u), 1.30, .035) - .7 * bump(np.array(u), 1.37, .03)
        P = M.body((x, y, z), (nod, yaw, roll), (-4 - 3 * slip, -yaw * .5, -roll * .5), (-3, -twist * .7, -roll * .5 - twist * .35), (8 + (L[1] + 6.8) * 1.6 + 12 * L[7], L[4] * .6 + 24 * tic, -4 - L[6] * .5 + 26 * tic), 5 + 4 * math.sin(2 * math.pi * (u - .3)) + 20 * L[7] + 8 * tic, ((0, 0, 9 * crutch - 4), (0, 0, 6 - 10 * slip)))
        for n_ in "RL":
            p, down, q = g.foot("foot" + n_, u); drag = .6 if n_ == "R" else 0; yw = 10 if n_ == "R" else -14
            if down: M.leg(P, n_, p, 34 * ease(q, .62, 1), yw, 8 - 14 * q)
            else: M.leg(P, n_, p, 34 * (1 - ease(q, .0, .55)) + 18 * math.sin(math.pi * q) * (1 - drag) + 16 * drag * (1 - ease(q, .5, .95)), yw, -6 + 14 * q)
            p, down, q = g.foot("hand" + n_, u); weak = n_ == "L"; yw = 8 if n_ == "R" else -26
            if down: M.planted(P, n_, p, -20 + 44 * q, "knuckles", yaw=yw)
            else: k = ease(q, 0, .4) * (1 - ease(q, .62, .95)); M.planted(P, n_, p, 24 - 44 * ease(q, .35, 1) + 40 * k * (1 if weak else .8), mixh("knuckles", "limp" if weak else "rest", k), yaw=yw + (18 * k if weak else 0))
        M.eyes(P, (4 * math.sin(2 * math.pi * u / 2), 22, -90), .25 - .9 * L[7]); poses.append(P)
    return M.finish(poses), g, STRIDE4
def ease(t, a, b): t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)
STRIDE3, N3 = 38.0, 46
def gait3(): return Gait(STRIDE3, handR=Limb((-9, 0, -14), .0, .52, 15, 13), footL=Limb((7, 1.9, 12), .44, .52, 11, 7), footR=Limb((-7, 1.9, 14), .60, .52, 9, 5, .95))
def three(M, n=N3, held=None):
    g = gait3(); rows = []
    for i in range(n):
        u = i / n; w = {k: g.load(k, u) for k in g.limbs}; vault = math.sin(math.pi * min(1, u / .52)) if u < .52 else 0.0
        rows.append((-6.5 * w["handR"] + 3.0 * w["footL"], -4.5 + 4.0 * vault - 3.4 * w["footL"], 6 + 4.5 * math.sin(2 * math.pi * (u + .12)), -26 - 8 * bump(np.array(u), .02, .12) + 7 * vault - 8 * bump(np.array(u), 1.02, .12), -16 * math.cos(2 * math.pi * (u - .04)), 7 * w["handR"] - 6 * w["footL"], vault))
    b = smoothed(rows, 1.7); late = np.roll(b, 3, axis=0); poses = []
    for i in range(n):
        u = i / n; x, y, z, nod, yaw, roll, vault = b[i]; L = late[i]
        P = M.body((x, y, z), (nod, yaw, roll), (-5, -yaw * .3, 0), (-4 + 5 * vault, -yaw * .45, -roll * .4 + 6 * vault), (6 + (L[1] + 4) * 1.5, L[4] * .35, 2 + L[5] * .9), 8 + 7 * vault, ((0, 0, 14 * vault - 4), (0, 10, -6)))
        for n_ in "RL":
            p, down, q = g.foot("foot" + n_, u); drag = .9 if n_ == "R" else 0; yw = 16 if n_ == "R" else -12
            if down: M.leg(P, n_, p, 38 * ease(q, .58, 1), yw, 8 - 16 * q)
            else: M.leg(P, n_, p, 38 * (1 - ease(q, 0, .5)) * (1 - drag) + drag * 42 * (1 - ease(q, .55, .97)) + 16 * math.sin(math.pi * q) * (1 - drag), yw, -6 + 14 * q)
        p, down, q = g.foot("handR", u); k = 0 if down else ease(q, 0, .4) * (1 - ease(q, .6, .95)); M.planted(P, "R", p, -26 + 56 * q if down else 30 - 56 * ease(q, .3, 1) + 34 * k, mixh("knuckles", "claw", k), yaw=6)
        c = P.at("chest", wrong((5.5, 38, -7.5))); jig = V(.5 * math.sin(4 * math.pi * u), .8 * math.sin(4 * math.pi * u + 1), 0); C = P.R["chest"]; w = c + C @ V(5.5, -3.0, -8.5) + jig; M.arm(P, "L", w, (C @ V(-.80, .34, .16), C @ V(-.2, -.25, -1)), ripple(mixh("claw", "limp", .35), 2 * u, 15), (.8, -.2, .3))              # the free hand, held to the breast, never still
        M.eyes(P, (-6, 26, -90), .3 - .6 * vault); poses.append(P)
    return M.finish(poses), g, STRIDE3
# ---- curves without a jerk: what makes him uncanny is that nothing in him ever starts or stops
def mj(t, a=0.0, b=1.0): """minimum jerk: leaves and arrives with no speed and no push"""; t = min(1.0, max(0.0, (t - a) / (b - a))); return t * t * t * (10 - 15 * t + 6 * t * t)
def flow(keys, n, soft=2.6, sharp=(), loop=False, late=0.0):
    """(frame, value) -> n values whose speed and push never jump: the keys are joined, then melted over `soft` pictures. sharp: (frame, how far round it, melt) where a blow may be sudden. late: the same curve so many pictures later"""
    k = sorted(keys, key=lambda q: q[0]); f = np.array([a for a, _ in k], float); v = np.array([np.atleast_1d(np.array(b, float)) for _, b in k])
    if loop: f = np.concatenate((f - n, f, f + n)); v = np.concatenate((v, v, v))
    c = PchipInterpolator(f, v) if len(f) > 1 else (lambda x: np.repeat(v, len(x), 0)); g = np.linspace(-3, 3, 25); w = np.exp(-g * g / 2); w /= w.sum(); out = []
    for i in range(n):
        x = i - late; m = soft
        for at, half, melt in sharp: m = min(m, melt + (soft - melt) * mj(abs(x - at), half * .5, half * 1.5))
        out.append(w @ c(np.clip(x + g * m, f[0], f[-1])))
    return np.array(out)
def turned(a, b, t):
    """from one (along, back) of a hand to another: a true turn, so it never collapses half way"""
    f = lambda h_: (lambda x, y: np.stack((np.cross(x, unit(y - x * (x @ y))), x, unit(y - x * (x @ y))), 1))(unit(V(*h_[0])), V(*h_[1])); R = between(f(a), f(b), t); return R[:, 1], R[:, 2]
class Glide(Steps):
    """Steps whose swings are carried over the ground, not over the body: a foot leaves and lands without any jump in its speed"""
    def foot(s, name, t):
        F = s.limbs[name]; t %= s.loop; F = [(a + k * s.loop, b + k * s.loop, p, h) for k in (-1, 0, 1) for a, b, p, h in F]; i = max(j for j, f in enumerate(F) if f[0] <= t + 1e-9); a, b, p, _ = F[i]
        if t < b: return p + V(0, 0, s.speed * (t - a)), True, (t - a) / (b - a), 0.0
        a1, _, p1, h = F[i + 1]; w = (t - b) / (a1 - b); e = mj(w); return (p + V(0, 0, s.speed * (t - a))) * (1 - e) + (p1 - V(0, 0, s.speed * (a1 - t))) * e + V(0, h * math.sin(math.pi * w ** .85) ** 2 * (1.0 + .12 * math.sin(math.pi * w)), 0), False, w, a1 - b
# ---- the walk he uses: four, then three, then four again, as apes do; the trunk high and far back, hands and feet far from it, like a harvestman
SPEED, LOOP = 27.0, 7.3
def steps():
    R, L, fR, fL = (-17, 0), (16, 0), (-10, 1.9), (7, 1.9); at = lambda k, z: (k[0], k[1], z)
    return Glide(SPEED, LOOP,
        footL=[(0, .96, at(fL, -1), 6), (1.70, 2.64, at(fL, -1), 7), (3.08, 3.56, at(fL, 5), 5), (4.02, 4.56, at(fL, 2), 9), (5.30, 5.86, at(fL, 1), 11), (6.56, 7.04, at(fL, 3), 9)],
        footR=[(.86, 1.70, at(fR, 2), 9), (2.56, 3.42, at(fR, 2), 7), (4.16, 4.62, at(fR, 6), 9), (5.46, 5.90, at(fR, 5.5), 10), (6.76, 7.42, at(fR, 4), 8)],
        handR=[(.34, 1.42, at(R, -37), 17), (2.04, 3.06, at(R, -37), 17), (3.46, 4.16, at(R, -36), 20), (4.74, 5.42, at(R, -37), 24), (6.02, 6.72, at(R, -36), 21)],
        handL=[(1.34, 1.94, at(L, -42), 16), (3.02, 3.46, at(L, -40), 14), (6.98, 7.20, at(L, -34), 15)])          # on three from 3.5 to 7: the left hand stays up. It touches once, too early, before it dares
def walk(M, fps=20):
    import curve as CV
    g, n = CV.bent(steps()), round(LOOP * fps); T = np.arange(n) / fps; W = {k: smoothed([g.load(k, t) for t in T], 2.2) for k in g.limbs}; ev = lambda c, w: bump((T - c + LOOP / 2) % LOOP - LOOP / 2, 0, w); three_ = np.clip((T - 3.5) / .35, 0, 1) * np.clip((7.0 - T) / .3, 0, 1); three_ = smoothed(three_, 2.5)
    slip = ev(1.62, .18); vault = ev(3.92, .22) + 1.15 * ev(5.14, .24) + ev(6.46, .22); drop = ev(4.42, .17) + ev(5.72, .18) + ev(7.02, .17); b = {"x": -4.0 * W["handR"] + 3.0 * W["handL"] + 2.0 * (W["footL"] - W["footR"]), "y": 10.0 + 1.6 * W["handR"] - 1.4 * W["handL"] - 3.4 * slip + 4.6 * vault - 1.4 * drop, "z": 7 + 3.2 * vault - 2.0 * drop, "nod": -35 + 2.0 * W["handR"] - 3 * W["handL"] - 4.0 * slip - 9 * vault + 8 * drop, "yaw": 9 * np.sin(2 * np.pi * (T / 1.7 + .08)) * (1 - three_) - 13 * three_ * np.cos(2 * np.pi * (T - 3.5) / 1.27), "roll": 6 * (W["footR"] - W["footL"]) * (1 - .5 * three_) + 4 * vault, "tw": 11 * (W["handR"] - .5) * (1 - three_) - 9 * W["handL"] - 8 * slip}
    if CV.CURVE: s_ = 1 if CV.CURVE > 0 else -1; b["roll"] = b["roll"] - 6 * s_; b["yaw"] = b["yaw"] - 4 * s_; b["x"] = b["x"] + 1.6 * s_          # into the bend
    b = {k: smoothed(v, 2.6) for k, v in b.items()}; late = {k: np.roll(v, 3) for k, v in b.items()}
    look = flow([(0, (0, 0)), (17, (0, 0)), (21, (-20, 9)), (39, (-18, 8)), (43, (6, -5)), (60, (5, -4)), (74, (4, 0)), (78, (22, -10)), (96, (20, -10)), (100, (-4, 3)), (126, (-3, 2)), (131, (0, 0))], n, 1.6, loop=True)      # he looks somewhere, holds it, looks elsewhere
    tic = ev(2.42, .045) - .8 * ev(2.53, .04) + .7 * ev(4.93, .04); poses = []
    fwd = {q: smoothed([mj(-g.foot("hand" + q, t)[0][2], -6, 36) * (1 - (three_[i] if q == "L" else 0)) for i, t in enumerate(T)], 2.2) for q in "RL"}          # the shoulder goes after its hand
    def trunk(i, dx=0.0, dy=0.0):
        t = T[i]; q = {k: float(v[i]) for k, v in b.items()}; l = {k: float(v[i]) for k, v in late.items()}; th, sl, va = float(three_[i]), float(slip[i]), float(vault[i]); ly, lr = look[i]
        return M.body((q["x"] + dx, q["y"] + dy, q["z"]), (q["nod"], q["yaw"], q["roll"]), (-4 - 3 * sl + 5 * va, -q["yaw"] * .4, -q["roll"] * .4), (-9 + 4 * va, -q["tw"] * .7 - q["yaw"] * .3 * th, -q["roll"] * .4 - q["tw"] * .35), (4 + 8 * sl, l["yaw"] * .15 + ly + 22 * tic[i], -4 + lr - l["tw"] * .15 + 26 * tic[i]), 5 + 3 * math.sin(2 * math.pi * t / 1.46) + 20 * sl + 11 * va + 8 * abs(tic[i]), ((0, -34 * fwd["R"][i], 4 * W["handR"][i] - 4 + 5 * va), (0, 26 * fwd["L"][i], 6 - 10 * sl - 8 * th)))
    hd = np.array([P.at("head", M.S["head"]["head"]) for P in (trunk(i) for i in range(n))]); level = (smoothed(hd, 14) - hd) * .62                  # the head floats on: what is under it gives way instead
    for i, t in enumerate(T):
        P = trunk(i, level[i][0], level[i][1]); th, sl, va = float(three_[i]), float(slip[i]), float(vault[i]); ly, lr = look[i]
        for n_ in "RL":
            p, down, x, d = g.foot("foot" + n_, t); drag = .35 if n_ == "R" else 0; yw = 14 if n_ == "R" else -15; peel = lambda x: 40 * mj(x, .52, 1)
            if down: M.leg(P, n_, p, peel(x), yw, -14 - 8 * x)
            else: M.leg(P, n_, p, 40 * (1 - mj(x, 0, .9)) + 8 * math.sin(math.pi * x) ** 2 * (1 - drag), yw, -22 + 8 * mj(x))
        p, down, x, _ = g.foot("handR", t); k = 0 if down else math.sin(math.pi * x ** .8) ** 2; M.planted(P, "R", p, -22 + 48 * x if down else 26 - 48 * mj(x, .05, 1) + 40 * k, mixh("knuckles", mixh("rest", "claw", th), k), yaw=7)
        p, down, x, d = g.foot("handL", t)                                              # the left one: on the ground, on its way, or held up and busy
        k = 0 if down else math.sin(math.pi * x ** .8) ** 2; up = 0.0 if down or d < 2 else mj(x * d, .05, .60) * (1 - mj(x * d, d - .62, d - .04)); Q = ry(-20 + 18 * k) @ rx(-(-20 + 44 * x if down else 24 - 44 * mj(x, .05, 1) + 40 * k)); al, bk = Q @ V(0, -1, 0), Q @ V(0, 0, -1); R = np.stack((np.cross(bk, al), al, bk), 1) @ M.hand0["L"].T; w = p + (0, .95 * HS * .75, 0) - R @ M.knuckle["L"]
        if up > 0:
            C = P.R["chest"]; reach = ev(5.45, .24)[i]; j = V(.6 * math.sin(9 * t), .9 * math.sin(7 * t + 1), .5 * math.sin(11 * t)); hold = P.at("chest", wrong((5.5, 38, -7.5))) + C @ V(9.0 + 4 * reach, -5.0 + 9 * reach, -13 - 14 * reach) + j; al2, bk2 = (C @ x for x in turned(((-.80, .34, .16), (-.2, -.25, -1)), ((-.25, .30, -.92), (.15, .92, .25)), reach)); w = w * (1 - up) + hold * up; al, bk = turned((al, bk), (al2, bk2), up)
        f = mixh(mixh("knuckles", "limp", k), ripple(mixh("claw", "splay", float(ev(5.45, .24)[i])), t * 1.55, 16), up); M.arm(P, "L", w, (al, bk), f); M.eyes(P, (ly * -1.2, 23, -90), .25 - .9 * sl - .5 * va); poses.append(P)
    return M.finish(poses), g
def report_steps(M, F, g, fps=20):
    mid = lambda n: (lambda P: np.mean([(P.H[f[1]] + P.tail(f[1])) / 2 for f in M.B.hands[n].fingers[1:3]], 0)); toe = lambda n: (lambda P: P.at("foot" + n, M.S["foot" + n]["head"] + (0, -1.4, -5.0))); w = 0
    for a in g.limbs:
        at = (mid if a[:4] == "hand" else toe)(a[-1])
        for i in range(len(F) - 1):
            x, y = g.foot(a, i / fps), g.foot(a, (i + 1) / fps)
            if x[1] and y[1] and y[2] > x[2]: w = max(w, float(np.linalg.norm(at(F[i + 1]) - at(F[i]) - V(0, 0, g.speed / fps))))
    print("walk: worst slip", round(w, 3), "| worst target missed by", round(max(max(p.miss.values()) for p in F), 2))
# ---- a man, 1.8 blocks to his 6
def man():
    B = Body(); S = Skeleton(); S.add("man", None, (0, 9, 0), (0, 18, 0)); sh, tr, sk = [mat(lambda q, R=R: shade(R, .5 + (smooth(q.P, .8, 3) - .5) * .35 + .12 * q.N[..., 1]), 3) for R in (hexs("1c5a66", "2b8a93", "45b0b4"), hexs("26275c", "383b86", "5054a8"), hexs("7c5238", "b07c5a", "cf9d78"))]; hair_ = mat(lambda q: shade(hexs("20130c", "3a2416", "553722"), .5 + (smooth(q.P, .7, 4) - .5)), 3)
    for x in (-1.3, 1.3): S.add("legA" if x < 0 else "legB", "man", (x, 7.6, 0), (x, 0, 0)); B.loft("legA" if x < 0 else "legB", [(x, 0, 0), (x, 7.7, 0)], 2.5 * 1.41, tr, 2.5 * 1.41, 4, (0, 0, -1)); S.add("armA" if x < 0 else "armB", "man", (x * 2.95, 14.6, 0), (x * 2.95, 7.6, 0)); B.loft("armA" if x < 0 else "armB", [(x * 2.95, 15.2, 0), (x * 2.95, 11.4, 0)], 2.4 * 1.41, sh, 2.4 * 1.41, 4, (0, 0, -1), (.01, 0)); B.loft("armA" if x < 0 else "armB", [(x * 2.95, 11.4, 0), (x * 2.95, 7.7, 0)], 2.4 * 1.41, sk, 2.4 * 1.41, 4, (0, 0, -1))
    B.loft("man", [(0, 7.7, 0), (0, 15.3, 0)], 5.1 * 1.41, sh, 2.5 * 1.41, 4, (0, 0, -1), (0, .01)); S.add("skull", "man", (0, 15.3, 0), (0, 20.4, 0)); B.loft("skull", [(0, 15.3, 0), (0, 18.8, 0)], 5.1 * 1.41, sk, 5.1 * 1.41, 4, (0, 0, -1)); B.loft("skull", [(0, 18.8, 0), (0, 20.4, 0), (0, 20.45, 0)], [7.26, 7.26, .1], hair_, None, 4, (0, 0, -1))
    for x in (-1.2, 1.2): B.sheet("skull", [(x - .5, 17.2, -2.62), (x + .5, 17.2, -2.62), (x + .5, 18.1, -2.62), (x - .5, 18.1, -2.62)], mat(lambda q: np.where((q.th * 1 > 0)[..., None], np.array((34, 30, 70.)), np.array((240, 240, 240.))), 4, True), up=(0, 0, -1))
    B.paint(); G = Body(); red = mat(lambda q: shade(hexs("2a0305", "7a1012", "b8322a"), .45 + 1.1 * (smooth(q.P, .6, 5) - .5)), 4); bone = mat(lambda q: shade(hexs("5a1512", "c9b48c", "efe2c0"), .55 + 1.2 * (smooth(q.P, .5, 6) - .5)), 4); sq = lambda y, w: [(-w, y, -w), (w, y, -w), (w, y, w), (-w, y, w)]          # inside the neck, hidden until the head comes off: Pose.root("skull", R, H) puts it anywhere
    G.sheet("man", sq(15.34, 1.7), red, up=(0, 1, 0)); G.sheet("skull", sq(15.26, 2.4), red, up=(0, -1, 0)); G.loft("skull", [(0, 15.2, .3), (.2, 13.4, .5), (-.1, 11.6, .2), (.2, 10.2, .5)], [1.5, 1.1, 1.2, .5], bone, None, 4, (0, 0, -1)); G.loft("man", [(0, 15.0, 0), (.1, 16.0, .1)], [1.7, 1.0], red, None, 5, (0, 0, -1)); G.paint(); B.quads += G.quads; return S, B
def seize(M, Mn, n=96):
    """he sees him, the right hand opens over him, comes down, closes, lifts him to the face, and squeezes"""
    Sm, Bm = Mn; stand = V(-9, 0, -38); poses, men = [], []; rest = M.S["handR"]["head"]; K = lambda *k: through([(a * (n - 1), v) for a, v in k], n)
    wr = K((0, rest), (.10, rest + (0, 1, 1)), (.26, (-8, 44, -27)), (.36, (-3, 33, -31)), (.44, (-3.1, 11.9, -34.7)), (.52, (-3.1, 11.9, -34.7)), (.72, (-1, 29, -44)), (1, (-1, 30, -44))); al = K((0, (0, -.92, -.38)), (.10, (0, -.9, -.4)), (.26, (-.35, .35, -.9)), (.36, (-.75, -.3, -.55)), (.44, (-1, -.02, -.10)), (.52, (-1, -.02, -.10)), (.72, (-.94, .12, -.30)), (1, (-.94, .16, -.30))); bk = K((0, (0, .38, -.92)), (.10, (0, .4, -.9)), (.26, (.25, .95, .25)), (.36, (.2, .75, .65)), (.44, (-.08, .08, 1)), (.52, (-.08, .08, 1)), (.72, (.25, .25, .93)), (1, (.25, .2, .93)))
    bd = K((0, (0, 0, 0, 0, 0, 0)), (.10, (0, -1, 1, 5, 0, 4)), (.26, (0, 1, 1, 4, 10, 10)), (.44, (0, -9, -3, -27, 14, 12)), (.52, (0, -9, -3, -27, 14, 12)), (.72, (0, 0, 5, 6, 4, 6)), (1, (0, 0, 5, 5, 2, 5))); hd = K((0, (0, 0, 0)), (.10, (0, 12, -30)), (.18, (0, 14, -34)), (.40, (-4, 14, -20)), (.55, (-2, 12, -16)), (.74, (2, 14, -24)), (.84, (4, 12, -34)), (1, (4, 12, -30))); opn = K((0, 0), (.10, .1), (.28, 1), (.41, 1), (.42, 1)); jw_ = K((0, 4), (.3, 10), (.5, 4), (.74, 8), (.86, 34), (1, 26)); held = None; lw = M.S["handL"]["head"]; grab_at = int(.505 * (n - 1))
    def pose(i, fingers):
        b = bd[i]; P = M.body(b[:3], (b[3], b[4], b[5] * .3), (b[3] * .25, 0, 0), (b[3] * .3, b[4] * .5, 0), hd[i], float(jw_[i][0]), ((0, 0, 0), (0, 0, 0)))
        for q in "RL": M.leg(P, q, M.S["foot" + q]["head"], 0, 0, 0)
        M.arm(P, "R", wr[i], (al[i], bk[i]), fingers, (-.8, .5, .5)); t = i / (n - 1); M.arm(P, "L", lw + (3 * math.sin(t * 5), 2 + 2 * math.sin(t * 9), -2 * math.sin(t * 4)), ((-.12, -.72, -.68), (0, .68, -.72)), ripple(mixh("rest", "claw", .5 + .5 * math.sin(t * 7)), t * 3, 13)); return P
    P = pose(grab_at, "splay"); torso = lambda o, R: [(o + R @ V(x, 9, 0), o + R @ V(x, 14.4, 0), 1.35) for x in (-1.3, 1.3)] + [(o + R @ V(x * 2.95, 8, 0), o + R @ V(x * 2.95, 14.6, 0), 1.2) for x in (-1.3, 1.3)]; hold, th = grip(P, M.B.hands["R"], torso(stand, np.eye(3)), (-5, -2, 2, 5)); full = (hold, (-5, -2, 2, 5), th); hR, hH = P.R["handR"], P.H["handR"]; rel = (hR.T, hR.T @ (stand - hH))
    print("fingers closed at", [tuple(round(float(x)) for x in f) for f in hold], "thumb", [round(float(x)) for x in th])
    for i in range(n):
        t = i / (n - 1); o = float(opn[i][0]) if i < len(opn) else 1; c = ease(t, .43, .50); sq = .05 * bump(np.array(t), .86, .03) + .05 * bump(np.array(t), .94, .03); f = mixh(ripple(mixh("rest", "splay", o), t * 4, 6), full, c); f = (np.array(f[0]) * (1 + sq), f[1], np.array(f[2]) * (1 + sq)); P = pose(i, f); up_ = ease(t, .50, .52)
        if t < .505: R, H_ = np.eye(3), stand
        else: R, H_ = P.R["handR"] @ rel[0], P.R["handR"] @ rel[1] + P.H["handR"]
        Q = Pose(Sm); Q.root("man", R, H_ + R @ V(0, 9, 0)); kick = ease(t, .5, .6) * 26; Q.turn("legA", rx(kick * math.sin(t * 52))); Q.turn("legB", rx(-kick * math.sin(t * 52 + .5))); Q.turn("skull", rx((14 if t < .5 else 26) * ease(t, .15, .4)) @ ry(kick * .8 * math.sin(t * 46))); men.append(Q)
        M.eyes(P, H_ + R @ V(0, 17, 0), -.7 * bump(np.array(t), .12, .05) + .55 * ease(t, .7, .8) - .9 * bump(np.array(t), .86, .05)); poses.append(P)
    return M.finish(poses, False), men
class Blood:
    """drops with weight: thrown at a moment, gone when they reach the ground"""
    def __init__(s, n=90): s.B, s.n = Body(), n; paint = mat(lambda q: shade(hexs("3a0407", "6a0a0e", "9a1618"), .5 + (smooth(q.P, .5, 3) - .5)), 3); s.d = []; [s.B.loft(f"d{i}", [(0, -.5 - .5 * (i % 3 == 0), 0), (0, .5, 0)], .5 + .5 * (i % 4 == 0), paint, None, 4, (0, 0, -1), solid=False) for i in range(n)]; s.B.paint(); s.k = 0
    def burst(s, t, p, way, n, force=26, seed=0):
        g = np.random.default_rng(seed + int(t * 100))
        for _ in range(n): s.d.append((s.k % s.n, t, np.array(p) + g.normal(size=3) * .6, unit(np.array(way, float) + g.normal(size=3) * .55) * force * g.uniform(.4, 1.1))); s.k += 1
    def at(s, t):
        o = {f"d{i}": (np.eye(3) * 1e-6, np.array((0, -500, 0.))) for i in range(s.n)}
        for i, t0, p, v in s.d:
            a = t - t0
            if 0 <= a < 1.6:
                x = p + v * a + V(0, -45 * a * a, 0); u = v + V(0, -90 * a, 0)
                if x[1] < .15: x = np.array((x[0], .15, x[2])); o[f"d{i}"] = (np.diag((1.5, .15, 1.5)), x)
                else: o[f"d{i}"] = (frame(u, V(0, 0, -1)), x)
        return o
def maul(M, Mn, fps=20):
    """the grab, after the Blood-starved Beast: a breath with no movement, up on the hind legs, arms thrown out at the height of a man, the lunge, the clap; then bite on bite, a shake, and the rest thrown away"""
    Sm, Bm = Mn; n = 138; K = lambda *k: through([(f, v) for f, v in k], n); man_z = -66.0; C0 = V(0, 0, man_z); go = -25.0; blood = Blood()
    #      picture   x   y     z      nod  yaw roll
    bd = K((0, (0, -5, 5, -22, 0, 0)), (9, (0, -7, 6, -27, 0, 2)), (19, (0, -7, 6, -27, 0, 2)), (31, (0, 4.6, 3, 24, 0, 0)), (39, (0, 5.2, 4, 28, 0, 0)), (43, (0, -3, -4, -8, 0, 0)), (46, (0, -5, go + 3, -34, 0, 0)), (49, (0, -7, go, -38, 0, 0)), (54, (0, -6, go, -34, 0, 0)), (63, (0, -2, go + 4, -12, 3, 2)), (108, (0, -2, go + 4, -13, -3, -2)), (113, (0, -1, go + 6, -2, 22, 4)), (118, (0, -5, go + 1, -26, -34, -8)), (124, (0, -5, go + 1, -25, -30, -6)), (137, (0, -5, go + 5, -22, 0, 0)))
    hd = K((0, (4, 0, -8)), (9, (6, 0, -20)), (19, (6, 0, -20)), (31, (20, 0, -8)), (39, (24, 0, -4)), (46, (2, 0, -20)), (54, (0, 0, -24)), (62, (6, 6, -26)), (108, (4, 4, -28)), (113, (16, 26, -20)), (118, (-6, -30, -24)), (126, (-4, -22, -20)), (137, (4, 0, -8)))
    jw_ = [(0, 4), (10, 2), (19, 2), (31, 22), (39, 40), (47, 44), (54, 40)]; bites = ((62, 0), (70, 1), (82, 0), (90, 1)); t0 = 54; hold = (3, 6, 3, 15)                  # four bites, never in time; the last one stays shut and shakes
    for (f, _), hl in zip(bites, hold): jw_ += [(f - 3, 36), (f, -4), (f + hl, -5)]
    jw_ += [(108, -4), (113, 6), (117, 40), (126, 26), (137, 5)]; jaw = K(*jw_); shake = np.zeros(n); snap = np.zeros(n)
    for (f, _), hl in zip(bites, hold):
        snap += bump(np.arange(n), f + .5, 1.6)
        if hl > 8: k = np.arange(n) - f - 2; shake += np.where((k > 0) & (k < 15), np.sin(k * 1.35) * np.exp(-np.maximum(k, 0) / 8.0), 0)
    pull = np.interp(np.arange(n), (0, 54, 59, 62, 65, 67, 70, 76, 79, 82, 85, 87, 90, 104, 108), (0, 0, 1, 0, .1, 1, 0, .1, 1, 0, .1, 1, 0, 0, 0)); got = 49; poses, men, rel = [], [], None; spread = K((0, 0), (22, 0), (33, 1), (43, 1), (49, 0)); poses_R = {}
    def base(i): b = bd[i]; P = M.body(b[:3], (b[3], b[4], b[5]), (b[3] * .18, b[4] * .2, 0), (b[3] * .22, b[4] * .3, 0), hd[i] + V(-10 * snap[i], 12 * shake[i], 30 * shake[i]), float(jaw[i][0])); return P
    def feet(P, i):
        for q, k in (("R", -1), ("L", 1)):
            f0 = M.S["foot" + q]["head"] + (k * 1.5, 0, 6 if q == "R" else 9); s0, s1 = (40, 47) if q == "R" else (41, 49); x = ease(i, s0, s1); f = f0 + V(0, 5 * math.sin(math.pi * min(1, max(0, (i - s0) / (s1 - s0)))), (go + 2) * x); push = 26 * bump(np.array(float(i)), s0, 2.2); M.leg(P, q, f, push, -k * 12, 4)
    def standing(i): return np.eye(3) @ ry(180), C0
    R0, H0 = standing(0); torso = lambda R, o: [(o + R @ V(x, 9, 0), o + R @ V(x, 14.4, 0), 1.35) for x in (-1.3, 1.3)] + [(o + R @ V(x * 2.95, 8, 0), o + R @ V(x * 2.95, 14.6, 0), 1.2) for x in (-1.3, 1.3)]; clap = {"R": (H0 + (-7.0, 11.4, 5.2), (V(.18, .05, -1), V(-1, .1, -.18))), "L": (H0 + (7.0, 10.6, 5.2), (V(-.18, .05, -1), V(1, .1, -.18)))}; full = {}
    P = base(got); feet(P, got)
    for q in "RL": M.arm(P, q, clap[q][0], clap[q][1], "splay", (-1, .5, .3) if q == "R" else (1, .5, .3)); a, th = grip(P, M.B.hands[q], torso(R0, H0), (-5, -2, 2, 5)); full[q] = (a, (-5, -2, 2, 5), th); rel = rel or {}; rel[q] = (R0.T @ (clap[q][0] - H0), R0.T @ P.R["hand" + q])
    print("maul, the clap:", {q: [tuple(round(float(x)) for x in f) for f in full[q][0]] for q in "RL"}, "miss", round(max(P.miss.values()), 2))
    for i in range(n):
        t = i / fps; P = base(i); feet(P, i); mouth = P.at("head", h(0, -6.4, -9.5)); Hh = P.R["head"]
        if i <= got + 1: R, H_ = R0, H0
        else:
            u = ease(i, got + 1, 60); tip = rx(8) @ rz(24); want = Hh @ TILT @ rz(-27) @ ry(180) @ rx(-16) @ rz(30); R1 = between(R0, want, u * .8); neck = V(1.6, 14.6, 0); out = P.R["head"] @ (TILT @ V(.25, -.35, -1)) * (6.5 * pull[i]); H1 = mouth + out - R1 @ neck; a = V(*H0) * (1 - u) + H1 * u; R, H_ = R1, a + V(0, 3 * math.sin(math.pi * u), 0)
        if i > 114:
            k = i - 114; R, H_ = men[113][0] if False else R, H_
        if i >= 117: a = (i - 117) / fps; R = last[0] @ rx(-420 * a) @ rz(160 * a); H_ = last[1] + V(46, 20, -26) * a + V(0, -62 * a * a, 0); y = min((H_ + R @ V(x, yy, 0))[1] for x in (-4, 4) for yy in (0, 20)); H_ = H_ + V(0, max(0, .8 - y), 0)
        else: last = (R, H_)
        gone = ease(i, 116, 119); s_ = float(spread[i][0]); dread = .5 * math.sin(i * 2.1) * (30 < i < 41)
        for q, k in (("R", -1), ("L", 1)):
            rest_ = M.S["hand" + q]["head"] + V(0, 1.5 if q == "R" else -4, -3 if q == "R" else 2) + V(0, 0, bd[i][2] - 5); wide = V(k * 33, 21 + dread, bd[i][2] - 19); al_r, bk_r = V(0, -.95, -.3), V(0, .3, -.95); al_w, bk_w = V(k * .30, .06, -1), V(k * .95, .25, .25); w0 = rest_ * (1 - s_) + wide * s_; al, bk = unit(al_r * (1 - s_) + al_w * s_), unit(bk_r * (1 - s_) + bk_w * s_); c = ease(i, 42.5, got - .5)
            held = i > got - 2 and i < 117; wm, Rm = H_ + R @ rel[q][0], R @ rel[q][1]
            if i < got: cw = clap[q][0]; arc = V(k * 9, 2, 0) * math.sin(math.pi * c); w = w0 * (1 - c) + cw * c + arc; al, bk = unit(al * (1 - c) + unit(clap[q][1][0]) * c), unit(bk * (1 - c) + unit(clap[q][1][1]) * c); f = mixh(mixh("rest", ripple("claw", t, 10), min(1, i / 19)), "splay", s_); f = mixh(f, "splay", c)
            elif i < 117: w = wm; E = Rm @ M.hand0[q]; al, bk = E[:, 1], E[:, 2]; f = mixh("splay", full[q], ease(i, got, got + 2.5)); sq = 1 + .05 * snap[i]; f = (np.array(f[0]) * sq, f[1], np.array(f[2]) * sq); keep = (w.copy(), al.copy(), bk.copy()); M.last = getattr(M, "last", {}); M.last[q] = keep
            else: kw, ka, kb = M.last[q]; x = ease(i, 117, 134); throw = V(9, 1, -7) * math.sin(math.pi * min(1, (i - 117) / 9)) * (i < 126); w = kw * (1 - x) + rest_ * x + throw; al, bk = unit(ka * (1 - x) + al_r * x), unit(kb * (1 - x) + bk_r * x); f = mixh(full[q] if i < 118 else mixh("splay", "rest", ease(i, 120, 134)), mixh("splay", "rest", ease(i, 120, 134)), gone)
            bow = unit(V(k, .5, .4)) if i > 20 else ((-.5, .55, .75) if q == "R" else (.7, .3, .5)); M.arm(P, q, w, (al, bk), f, bow)
        for (f_, big), hl in zip(bites, hold):
            if i in (f_, f_ + 1): blood.burst(t, mouth, Hh @ (TILT @ V(0, -.2, -1)), 13, 25, 7)
            if hl > 8 and f_ + 2 < i < f_ + 15 and i % 2 == 0: blood.burst(t, mouth, V(math.copysign(1, shake[i]), .3, -.4), 5, 30, 3)
        if i in (112, 113, 114): blood.burst(t, mouth, V(-.3, .6, -.8), 9, 32, 5)
        Q = Pose(Sm); Q.root("man", R, H_ + R @ V(0, 9, 0)); al_ = 1 if got < i < 96 else .15 if i < 117 else 0; kick = 30 * al_; run_ = 0 if i < 40 or i > got else 1; Q.turn("legA", rx(kick * math.sin(i * 1.15) + 16 * run_)); Q.turn("legB", rx(-kick * math.sin(i * 1.15 + .6) - 16 * run_)); Q.turn("armA", rx((60 * al_ if i > got else 0)) @ np.eye(3) if False else np.eye(3)); Q.turn("armB", np.eye(3)); Q.turn("skull", rx(ease(i, 24, 34) * 20 * (i <= got) + (i > 62) * -22) @ ry(18 * al_ * math.sin(i * .9))); men.append((Q, blood.at(t)))
        M.eyes(P, H_ + R @ V(0, 16, 0), (.1 - .9 * ease(i, 9, 12)) * (i < 55) + (i >= 55) * (.55 - 1.4 * (float(jaw[i][0]) > 24))); poses.append(P)
    print("maul: worst target missed by", round(max(max(p.miss.values()) for p in poses), 2)); return M.finish(poses, False), men, blood
def sit(M, i, n, fingers):
    P = M.body((0, .4 * math.sin(2 * math.pi * i / n), 0)); [M.leg(P, q, M.S["foot" + q]["head"]) for q in "RL"]; return P
SHOW = ("rest", "splay", "claw", "hook", "fist", "knuckles")
def tiles(o):
    """the terrace of Babel going by"""
    def f(x, z):
        z = z - o; b = np.floor(z / 19); w = x / 19 + .5 * np.mod(b, 2); a = np.floor(w); h = np.mod(np.sin(a * 12.9 + b * 78.2) * 43758.5, 1); g = np.mod(np.sin(np.floor(x * 1.6) * 12.9 + np.floor(z * 1.6) * 78.2) * 43758.5, 1); e = (np.mod(w, 1) < .05) | (np.mod(z / 19, 1) < .05); return (np.array((150, 116, 84.)) * (.72 + .2 * h + .12 * g)[..., None]) * np.where(e, .6, 1)[..., None]
    return f
def report(M, F, g, st, k):
    mid = lambda n: (lambda P: np.mean([(P.H[f[1]] + P.tail(f[1])) / 2 for f in M.B.hands[n].fingers[1:3]], 0)); toe = lambda n: (lambda P: P.at("foot" + n, M.S["foot" + n]["head"] + (0, -1.4, -5.0))); ends = {q: (mid if q[:4] == "hand" else toe)(q[-1]) for q in g.limbs}; n = len(F); w = 0
    for a, at in ends.items():
        for i in range(n - 1):
            u, v = k * i / n, k * (i + 1) / n
            if g.foot(a, u)[1] and g.foot(a, v)[1] and int(u - g.limbs[a].phase + 9) == int(v - g.limbs[a].phase + 9): w = max(w, float(np.linalg.norm(at(F[i + 1]) - at(F[i]) - V(0, 0, k * st / n))))
    print("worst slip of a planted limb", round(w, 3), "| worst target missed by", round(max(max(p.miss.values()) for p in F), 2))
def _shot(j): kw, path = JOBS[j]; from PIL import Image; Image.fromarray(scene(**kw)).save(path)
JOBS = []
def film(stills=False):
    """pictures/walks.mp4, grab.mp4, sheet.png, jaw.png and models/"""
    import subprocess, multiprocessing as mp, bedrock as K; from PIL import Image, ImageDraw, ImageFont
    T = Path("/tmp/living"); T.mkdir(exist_ok=True); [f.unlink() for f in T.glob("*.png")]; P_ = HERE / "pictures"; f_ = lambda n: ImageFont.truetype("DejaVuSans-Bold.ttf", n); M = Humbaba(); Q = M.B.quads; w_, g = walk(M); report_steps(M, w_, g); Mn = man(); ma, men, bl = maul(M, Mn); add = lambda name, **k: JOBS.append((k, T / name))
    for i, p in enumerate(w_ if not stills else []): fl = tiles(SPEED * i / 20); b = p.bones(); add(f"w_a{i:03d}.png", quads=Q, bones=b, yaw=116, pitch=8, sc=10.4, W=1080, H=600, at=(0, 26, -6), floor=fl); add(f"w_b{i:03d}.png", quads=Q, bones=b, yaw=166, pitch=11, sc=10.4, W=1080, H=600, at=(0, 26, -8), floor=fl)
    for i, (p, (q, d)) in enumerate(zip(ma, men) if not stills else []):
        b, more = p.bones(), [(Mn[1].quads, q.bones()), (bl.B.quads, d)]; m = p.at("head", h(0, -4.5, -9)); u = ease(i, 40, 58) * (1 - ease(i, 112, 126)); add(f"m_a{i:03d}.png", quads=Q, bones=b, yaw=115, pitch=7, sc=8.2, W=1080, H=560, at=(0, 30, -34), floor=tiles(0), more=more); add(f"m_b{i:03d}.png", quads=Q, bones=b, yaw=205, pitch=4, sc=10.5 + 8 * u, W=1080, H=720, at=m * u + V(0, 31, -26) * (1 - u), floor=tiles(0), more=more)
    def still(jaw, aside=False): p = M.body(jaw=jaw); M.eyes(p, (0, 26, -90), .2 - .8 * (jaw > 20)); [M.leg(p, n, M.S["foot" + n]["head"]) for n in "RL"]; [curl(p, M.B.hands[n], *FINGERS["rest" if jaw < 20 else "claw"]) for n in "RL"]; aside and [M.arm(p, n, M.S["hand" + n]["head"] + V(-10 if n == "R" else 10, 0, 10), (V(0, -1, 0), V(0, 0, -1)), "rest") for n in "RL"]; M.finish([p], False); return p.bones()
    r, ra, o = still(3), still(3, True), still(36, True)
    for k, (b, y, p, sc, at, W, H_) in enumerate(((r, 146, 5, 14.6, (1, 32, -2), 900, 1000), (r, 180, 3, 14.6, (1, 32, 0), 900, 1000), (r, 322, 8, 11.6, (0, 32, 0), 600, 760), (r, 90, 4, 11.6, (0, 32, -4), 600, 760), (r, 36, 6, 11.6, (0, 32, 0), 600, 760))): add(f"s{k}.png", quads=Q, bones=b, yaw=y, pitch=p, sc=sc, W=W, H=H_, at=at)
    for k, (b, y, p) in enumerate(((ra, 205, 2), (ra, 180, -24), (ra, 325, 4), (ra, 96, 2), (o, 205, 2), (o, 160, -14))): add(f"j{k}.png", quads=Q, bones=b, yaw=y, pitch=p, sc=17.5, W=600, H=620, at=h(0, -7, -6))
    for k, f in enumerate(SHOW): p = Pose(M.S); p.root("hips", np.eye(3), M.S["hips"]["head"]); curl(p, M.B.hands["R"], *FINGERS[f]); only = [q for q in Q if q.bone in M.B.hands["R"].thumb + sum(M.B.hands["R"].fingers, []) + ["handR", "foreR"]]; add(f"h{k}.png", quads=only, bones=p.bones(), yaw=158 if f != "fist" else 215, pitch=5, sc=20, W=300, H=400, at=p.at("handR", M.S["handR"]["head"] + (.5, -6.5, -3)))
    with mp.get_context("fork").Pool(2) as pool: pool.map(_shot, range(len(JOBS)), 8)
    ink = (30, 27, 27)
    def join(name, k, order, caption, bar=46):
        for j, i in enumerate(order):
            a, b = (Image.open(T / f"{k}_{x}{i:03d}.png") for x in "ab"); g_ = Image.new("RGB", (1080, bar + a.height + b.height), ink); ImageDraw.Draw(g_).text((16, 9), caption(i), font=f_(24), fill=(240, 232, 220)); g_.paste(a, (0, bar)); g_.paste(b, (0, bar + a.height)); g_.save(T / f"out_{name}_{j:03d}.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", str(T / f"out_{name}_%03d.png"), "-c:v", "libx264", "-crf", "25", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(P_ / f"{name}.mp4")], check=True)
    if not stills: join("walks", "w", list(range(len(w_))) * 2, lambda i: "On three: he skips, the left hand held up" if 3.5 <= i / 20 < 6.98 else "On four: the left arm is late and gives way")
    if not stills: join("grab", "m", list(range(len(ma))) + [len(ma) - 1] * 10, lambda i: "He stops" if i < 20 else "Up, arms thrown wide" if i < 41 else "The lunge, the clap" if i < 54 else "Bite on bite" if i < 92 else "He shakes" if i < 108 else "And throws away the rest")
    g_ = Image.new("RGB", (1800, 1000 + 760 + 446), ink); [g_.paste(Image.open(T / f"s{k}.png"), p) for k, p in enumerate(((0, 0), (900, 0), (0, 1000), (600, 1000), (1200, 1000)))]; d = ImageDraw.Draw(g_)
    for k, f in enumerate(SHOW): g_.paste(Image.open(T / f"h{k}.png"), (300 * k, 1806)); d.text((300 * k + 14, 1768), f.capitalize(), font=f_(24), fill=(240, 232, 220))
    g_.save(P_ / "sheet.png"); g_ = Image.new("RGB", (1800, 1240), ink); [g_.paste(Image.open(T / f"j{k}.png"), (k % 3 * 600, k // 3 * 620)) for k in range(6)]; g_.save(P_ / "jaw.png")
    mv = {"walk": (w_, LOOP, True), "maul": (ma, (len(ma) - 1) / 20, False)}; print("texture", K.write(HERE / "models", "humbaba_binding", M.S, M.B, mv), "| files read back, worst corner off by", K.check(HERE / "models", "humbaba_binding", M.S, M.B, mv), "| faces", len(Q), "bones", len(M.S.b))
if __name__ == "__main__": film("stills" in sys.argv)          # stills: pictures and game files, no films
