"""Inverse kinematics for any mob: say where a hand or a foot must be, and the limb finds its way. The game has no such thing, so moves are worked out here and baked into ordinary keys (bedrock.py).
    S = Skeleton(); S.add(name, parent, head, tail, front)      bones at rest, in the world of the drawing: front of the mob is -z
    P = Pose(S)                                                   a pose: every bone has a turn R and a place H for its root
    P.limb(("thigh", "shin"), target, pole)                       two bones: exact, the joint bends towards `pole`
    P.chain(("upper", "mid", "fore"), target, pole)               three or more: FABRIK, begun from the rest shape so it keeps its character
    P.aim(name, direction, front)   P.turn(name, R)   P.blend((names), R)     point a bone; turn it on its parent; share one turn along a neck
    curl(...)   grip(...)                                         fingers: joint by joint; closing until they touch
    Gait(...)                                                     who is on the ground when, and where. The feet command: they do not slide
    Steps(...)                                                    the same for a walk that is never twice alike: skips, stumbles, a hand that stays up
    Strands(...)                                                  what hangs: guts, chains, hair. Weight, lag and a memory of its shape
    slides(...)                                                   the check: how far planted feet move, how far targets were missed"""
import math
import numpy as np
from scipy.spatial.transform import Rotation as Rot, Slerp
from scipy.interpolate import PchipInterpolator, CubicSpline
V = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / max(1e-9, float(np.linalg.norm(v)))
def rx(a): return Rot.from_euler("x", a, degrees=True).as_matrix()
def ry(a): return Rot.from_euler("y", a, degrees=True).as_matrix()
def rz(a): return Rot.from_euler("z", a, degrees=True).as_matrix()
def spin(axis, a): return Rot.from_rotvec(unit(axis) * math.radians(a)).as_matrix()
def between(A, B, t): return Slerp([0, 1], Rot.from_matrix(np.stack([A, B])))(float(np.clip(t, 0, 1))).as_matrix()
def frame(d, front):
    """axes of a bone: along it, its front square to it, its side"""
    d = unit(d); f = np.asarray(front, float) - d * (d @ front)
    if np.linalg.norm(f) < 1e-4: f = np.cross(d, V(1, 0, 0)) if abs(d[0]) < .9 else np.cross(d, V(0, 1, 0))
    f = unit(f); return np.stack((np.cross(d, f), d, f), 1)
class Skeleton:
    def __init__(s): s.b = {}
    def add(s, name, parent, head, tail, front=(0, 0, -1)):
        head, tail = np.array(head, float), np.array(tail, float); s.b[name] = dict(par=parent, head=head, tail=tail, L=float(np.linalg.norm(tail - head)), F=frame(tail - head, np.array(front, float))); return name
    def __getitem__(s, n): return s.b[n]
    def names(s): return list(s.b)
class Pose:
    def __init__(s, S): s.S, s.R, s.H, s.miss = S, {}, {}, {}
    def at(s, name, p):
        """where a point of the rest shape is now, carried by that bone"""
        s.need(name); return s.R[name] @ (np.asarray(p, float) - s.S[name]["head"]) + s.H[name]
    def tail(s, name): return s.at(name, s.S[name]["tail"])
    def need(s, name):
        if name not in s.R: s.turn(name)
    def root(s, name, R, H): s.R[name], s.H[name] = R, np.asarray(H, float)
    def seat(s, name): par = s.S[name]["par"]; return s.at(par, s.S[name]["head"]) if par else s.S[name]["head"].copy()
    def turn(s, name, R=np.eye(3)):
        """on its parent, and turned by R in the axes of the rest drawing"""
        par = s.S[name]["par"]; s.H[name] = s.seat(name); s.R[name] = (s.R[par] if par and (s.need(par) or True) else np.eye(3)) @ R; return s
    def world(s, name, R): s.H[name] = s.seat(name); s.R[name] = R; return s
    def aim(s, name, d, front): s.H[name] = s.seat(name); s.R[name] = frame(d, front) @ s.S[name]["F"].T; return s
    def blend(s, names, R):
        """a neck: each bone takes a share of the way to the last one's turn"""
        a = s.R[s.S[names[0]]["par"]]
        for i, n in enumerate(names): s.world(n, between(a, R, (i + 1) / len(names)))
        return s
    def _lay(s, names, P, normal0, normal):
        """bones on points: each keeps its hinge square to the plane the limb bends in, so nothing spins about its own length"""
        for i, n in enumerate(names):
            d0, d = s.S[n]["tail"] - s.S[n]["head"], P[i + 1] - P[i]; n0, n1 = normal0[i], normal[i]; A = frame(d0, np.cross(n0, d0)); B = frame(d, np.cross(n1, d)); s.H[n] = P[i].copy(); s.R[n] = B @ A.T
    def limb(s, names, target, pole):
        a, b = names; p = s.seat(a); target = np.asarray(target, float); A, C = s.S[a]["L"], s.S[b]["L"]; v = target - p; L = float(np.linalg.norm(v)); u = v / max(L, 1e-9); l = min(max(L, abs(A - C) + .05), (A + C) * .998); s.miss[b] = abs(L - l)
        e = np.asarray(pole, float) - u * (u @ pole); e = unit(e); c = (A * A + l * l - C * C) / (2 * A * l); k = p + u * A * c + e * A * math.sqrt(max(0, 1 - c * c)); end = p + u * l
        d0, d1 = s.S[a]["tail"] - s.S[a]["head"], s.S[b]["tail"] - s.S[b]["head"]; n0 = unit(np.cross(d0, d1)); n1 = unit(np.cross(k - p, end - k)); s._lay(names, [p, k, end], [n0] * 2, [n1] * 2); return end
    def bow(s, names, target, pole, wave=0.0):
        """an arm without joints: one soft bow of exactly its length from its root to the target. chain() leaves what is too long in the last joint, and the end folds over like a straw"""
        p = s.seat(names[0]); target = np.asarray(target, float); par = s.S[names[0]]["par"]; F0 = s.R[par] if par else np.eye(3); Ls = np.array([s.S[n]["L"] for n in names]); v = target - p; D = np.linalg.norm(v); need = Ls.sum(); s.miss[names[-1]] = max(0.0, D - need * .995); v = v * min(1, need * .99 / max(D, 1e-6)); u = unit(v); o = np.asarray(pole, float); o = unit(o - u * (o @ u) * .75 + 1e-6); w = np.cross(u, o); T = np.linspace(0, 1, 90)[:, None]
        def line(h): return p + v * (T + .16 * np.sin(2 * np.pi * T) * 0) + o * h * np.sin(np.pi * T ** .85) + w * wave * h * np.sin(2 * np.pi * T)
        a, b = 0.0, 3.0 * need
        for _ in range(24): m = (a + b) / 2; a, b = (m, b) if np.linalg.norm(np.diff(line(m), axis=0), axis=1).sum() < need else (a, m)
        C = line(b); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; X = np.stack([np.interp(np.r_[0, np.cumsum(Ls)] / need * q[-1], q, C[:, i]) for i in range(3)], 1); h = p
        for n, d in zip(names, unit(np.diff(X, axis=0))): d0 = F0 @ unit(s.S[n]["tail"] - s.S[n]["head"]); ax = np.cross(d0, d); g = math.degrees(math.atan2(np.linalg.norm(ax), d0 @ d)); s.H[n] = h.copy(); s.R[n] = (spin(ax, g) if g > .01 else np.eye(3)) @ F0; F0 = s.R[n]; h = h + d * s.S[n]["L"]
    def chain(s, names, target, pole=None, pull=.25, rounds=24):
        """FABRIK; the start is the rest shape carried by the parent and swung towards the target, and `pole` bows it"""
        p = s.seat(names[0]); target = np.asarray(target, float); par = s.S[names[0]]["par"]; Rp = s.R[par] if par else np.eye(3); rest = [s.S[names[0]]["head"]] + [s.S[n]["tail"] for n in names]; Ls = [s.S[n]["L"] for n in names]
        Q = [Rp @ (q - rest[0]) + p for q in rest]; a, b = unit(Q[-1] - p), unit(target - p); ax = np.cross(a, b); g = math.degrees(math.atan2(np.linalg.norm(ax), a @ b)); W = spin(ax, g) if np.linalg.norm(ax) > 1e-6 else np.eye(3); Q = [W @ (q - p) + p for q in Q]
        if pole is not None: Q = [q + unit(pole) * pull * Ls[0] * math.sin(math.pi * i / (len(Q) - 1)) for i, q in enumerate(Q)]
        L = np.linalg.norm(target - p); reach = sum(Ls) * .995; goal = p + b * min(L, reach); s.miss[names[-1]] = max(0.0, L - reach)
        for _ in range(rounds):
            Q[-1] = goal.copy()
            for i in range(len(Q) - 2, -1, -1): Q[i] = Q[i + 1] + unit(Q[i] - Q[i + 1]) * Ls[i]
            Q[0] = p.copy()
            for i in range(1, len(Q)): Q[i] = Q[i - 1] + unit(Q[i] - Q[i - 1]) * Ls[i - 1]
            if np.linalg.norm(Q[-1] - goal) < .01: break
        def normals(X): m = [np.cross(X[i + 1] - X[i], X[i + 2] - X[i + 1]) for i in range(len(X) - 2)]; m = [m[0]] + m; return [unit(q) for q in m]
        s._lay(names, Q, normals(rest), normals(Q)); return Q[-1]
    def bones(s): return {n: (s.R[n], s.H[n] - s.R[n] @ s.S[n]["head"]) for n in s.S.names() if (s.need(n) or True)}
# ---- hands
class Hand:
    """fingers: list of lists of bone names, from the knuckle out; along: wrist to knuckles; back: out of the back of the hand; thumb_side"""
    LIMIT = ((-38, 88), (0, 112), (-12, 78))
    def __init__(s, hand, fingers, thumb, along, back, thumb_side, thick=.7):
        s.hand, s.fingers, s.thumb, s.thick = hand, fingers, thumb, thick; s.along, s.back, s.side = unit(along), unit(back), unit(thumb_side); s.axis = -np.cross(s.along, s.back)          # turning about it closes the hand
        s.apart = np.cross(s.along, V(1, 0, 0) - s.along * s.along[0]); s.apart = unit(s.apart)                       # opens the fan: + towards the world's +x at rest
        s.across = np.cross(s.side, -s.back); s.inward = unit(-s.back * .6 - s.side * .8 + s.along * .2)
def _finger(P, h, bones, angles, spread, axis=None):
    for i, (n, a) in enumerate(zip(bones, angles)):
        lo, hi = Hand.LIMIT[min(i, 2)]; R = spin(h.axis if axis is None else axis, float(np.clip(a, lo, hi))); P.turn(n, (spin(h.apart, spread) if i == 0 else np.eye(3)) @ R)
def curl(P, h, fingers, spread=(0, 0, 0, 0), thumb=(0, 0, 0)):
    """fingers: (knuckle, middle, end) in degrees for each, closing towards the palm. thumb: (across the palm, bend, bend)"""
    for f, a, sp in zip(h.fingers, fingers, spread): _finger(P, h, f, a, sp)
    d = unit(P.S[h.thumb[0]]["tail"] - P.S[h.thumb[0]]["head"]); bend = np.cross(d, h.inward); P.turn(h.thumb[0], spin(h.across, thumb[0])); [P.turn(n, spin(bend, a)) for n, a in zip(h.thumb[1:], thumb[1:])]
def _gap(a, b, p, q):
    """distance between two segments"""
    d1, d2, r = b - a, q - p, a - p; A, E, f = d1 @ d1, d2 @ d2, d2 @ r; c, B = d1 @ r, d1 @ d2; den = A * E - B * B; s = np.clip((B * f - c * E) / den, 0, 1) if den > 1e-9 else 0.0; t = (B * s + f) / max(E, 1e-9)
    if t < 0: t, s = 0.0, np.clip(-c / max(A, 1e-9), 0, 1)
    elif t > 1: t, s = 1.0, np.clip((B - c) / max(A, 1e-9), 0, 1)
    return float(np.linalg.norm(a + d1 * s - p - d2 * t))
def grip(P, h, things, spread=(-7, -2, 3, 8), open_=(-20, 8, 4), step=4.0, tight=1.0):
    """close every finger until it touches one of `things` (from, to, radius): first the knuckle, then each joint beyond it. tight below 1 leaves it half closed"""
    out = []
    for f, sp in zip(h.fingers, spread):
        a = list(open_)
        for j in range(3):
            while a[j] < Hand.LIMIT[j][1]:
                a[j] += step; _finger(P, h, f, a, sp); hit = False
                for i in range(j, 3):
                    q0, q1 = P.H[f[i]], P.tail(f[i]); hit |= any(_gap(q0, q1, V(*c0), V(*c1)) < r + h.thick for c0, c1, r in things)
                if hit: a[j] -= step * .5; break
        a = [o + (x - o) * tight for o, x in zip(open_, a)]; _finger(P, h, f, a, sp); out.append(tuple(a))
    d = unit(P.S[h.thumb[0]]["tail"] - P.S[h.thumb[0]]["head"]); bend = np.cross(d, h.inward); t = [0.0, 0.0, 0.0]                  # the thumb comes from the other side
    for j, (lo, hi) in enumerate(((0, 95), (0, 70), (0, 75))):
        while t[j] < hi:
            t[j] += step; [P.turn(n, spin(h.across if i == 0 else bend, t[i])) for i, n in enumerate(h.thumb)]
            if any(_gap(P.H[n], P.tail(n), V(*c0), V(*c1)) < r + h.thick for n in h.thumb[j:] for c0, c1, r in things): t[j] -= step * .5; break
    t = [x * tight for x in t]; [P.turn(n, spin(h.across if i == 0 else bend, t[i])) for i, n in enumerate(h.thumb)]
    return out, tuple(t)
# ---- walking
class Limb:
    """phase: when it lands, in turns of the stride; duty: share of the stride on the ground; lead, trail: how far before and behind its mark it lands and leaves; lift: how high it swings; side: marks moved outwards. drag: 0 clean, 1 hardly leaves the ground"""
    def __init__(s, mark, phase, duty=.62, lead=10, lift=6, drag=0.0, late=0.0): s.mark, s.phase, s.duty, s.lead, s.lift, s.drag, s.late = V(*mark), phase, duty, lead, lift, drag, late
class Gait:
    """the ground goes by at one speed for every limb: stride units in one turn. So a foot with a short step must stay down a short time: that is what a limp is"""
    def __init__(s, stride, **limbs): s.stride, s.limbs = stride, limbs
    def foot(s, name, u):
        """(where, down?, 0..1 inside its phase)"""
        l = s.limbs[name]; x = (u - l.phase) % 1; far = s.stride * l.duty
        if x < l.duty: return l.mark + V(0, 0, -l.lead + s.stride * x), True, x / l.duty
        w = (x - l.duty) / (1 - l.duty); w_ = w ** (1 + l.late); e = w_ * w_ * (3 - 2 * w_); high = l.lift * math.sin(math.pi * w_) ** (1 - .4 * l.drag) * (1 - .85 * l.drag * (w < .5) * (1 - 2 * w) if w < .5 else 1)
        return l.mark + V(0, high, -l.lead + far * (1 - e)), False, w
    def load(s, name, u):
        """how much weight it carries: rises after it lands, gone before it leaves"""
        _, down, x = s.foot(name, u); return math.sin(math.pi * min(1, max(0, x))) ** .6 if down else 0.0
class Steps:
    """a walk that changes its mind: every footfall written down, (lands, leaves, where, how high it was carried there), in seconds and in units from the body when it lands. One speed of the ground, so nothing slides; `loop` seconds later it all begins again"""
    def __init__(s, speed, loop, **limbs): s.speed, s.loop, s.limbs = speed, loop, {k: sorted((a, b, V(*p), h) for a, b, p, h in v) for k, v in limbs.items()}
    def foot(s, name, t):
        """(where, down?, 0..1 inside its phase, seconds this swing takes)"""
        F = s.limbs[name]; t %= s.loop; F = [(a + k * s.loop, b + k * s.loop, p, h) for k in (-1, 0, 1) for a, b, p, h in F]; i = max(j for j, f in enumerate(F) if f[0] <= t + 1e-9); a, b, p, _ = F[i]
        if t < b: return p + V(0, 0, s.speed * (t - a)), True, (t - a) / (b - a), 0.0
        a1, _, p1, h = F[i + 1]; w = (t - b) / (a1 - b); e = w * w * (3 - 2 * w); p0 = p + V(0, 0, s.speed * (b - a)); return p0 * (1 - e) + p1 * e + V(0, h * math.sin(math.pi * w) ** .8, 0), False, w, a1 - b
    def load(s, name, t): _, down, x, _ = s.foot(name, t); return math.sin(math.pi * min(1, max(0, x))) ** .6 if down else 0.0
def periodic(keys, n):
    """a smooth closed curve through (u, value)"""
    k = sorted(keys); u = [a for a, _ in k] + [k[0][0] + 1]; v = [np.atleast_1d(np.array(b, float)) for _, b in k]; v.append(v[0]); c = CubicSpline(u, np.array(v), bc_type="periodic"); return [c(k[0][0] + ((i / n - k[0][0]) % 1)) for i in range(n)]
def through(keys, n, loop=False):
    """(frame, value) with no overshoot: for blows and holds"""
    k = sorted(keys); f = PchipInterpolator([a for a, _ in k], np.array([np.atleast_1d(np.array(b, float)) for _, b in k])); return [f(i) for i in range(n)]
# ---- what hangs
class Strands:
    """chains of bones that hang. shape: how strongly they remember their rest shape (0 rope, 1 wire), first link and last. S.loose: names of first links that remember nothing and hang straight down (blood)"""
    def __init__(s, S, chains, shape=(.35, .05), damp=.90, weight=.32, floor=None): s.S, s.chains, s.shape, s.damp, s.w, s.floor = S, chains, shape, damp, weight, floor
    def run(s, poses, loop=True, warm=2, sub=3):
        """poses in order; fills in the bones of the chains. In a loop it runs some turns first, so the end meets the start"""
        n = len(poses); order = list(range(n)) * (warm + 1) if loop else [0] * 24 + list(range(n)); X, O = {}, {}
        for step, i in enumerate(order):
            P = poses[i]
            for c in s.chains:
                b0 = s.S[c[0]]; par = b0["par"]; rest = [b0["head"]] + [s.S[q]["tail"] for q in c]; want = np.array([P.at(par, r) for r in rest]); L = [s.S[q]["L"] for q in c]
                if c[0] not in X: X[c[0]] = want.copy(); O[c[0]] = want.copy()
                x, o = X[c[0]], O[c[0]]
                for _ in range(sub):
                    v = (x - o) * s.damp ** (1 / sub); o = x.copy(); x = x + v; x[:, 1] -= s.w / sub; k = np.linspace(*s.shape, len(rest))[:, None] / sub * (c[0] not in getattr(s.S, 'loose', ())); x = x + (want - x) * k; x[0] = want[0]
                    for _ in range(6):
                        for j, l in enumerate(L):
                            d = x[j + 1] - x[j]; m = np.linalg.norm(d); g = d / max(m, 1e-9) * (m - l)
                            if j == 0: x[1] -= g
                            else: x[j] += g * .5; x[j + 1] -= g * .5
                    if s.floor is not None: x[1:, 1] = np.maximum(x[1:, 1], s.floor)
                x[0] = want[0]
                for j, l in enumerate(L): x[j + 1] = x[j] + unit(x[j + 1] - x[j]) * l
                X[c[0]], O[c[0]] = x, o
                if step >= len(order) - n:
                    for j, q in enumerate(c): f0 = s.S[q]["F"][:, 2]; P.H[q] = x[j].copy(); P.R[q] = frame(x[j + 1] - x[j], P.R[par] @ f0) @ s.S[q]["F"].T
        return poses
# ---- the check
def slides(poses, gait, ends, stride):
    """worst slip of a planted limb from one picture to the next (the ground moves back by itself), and the worst miss of a target"""
    n = len(poses); worst = 0.0
    for k, where in ends.items():
        for i in range(n):
            j = (i + 1) % n
            if gait.foot(k, i / n)[1] and gait.foot(k, i / n + 1 / n)[1]: a, b = where(poses[i]), where(poses[j]); worst = max(worst, float(np.linalg.norm(b - a - V(0, 0, stride / n))))
    return worst, max(max(p.miss.values(), default=0) for p in poses)
