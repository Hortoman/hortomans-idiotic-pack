"""The hind leg of any animal that walks on its toes with a tail behind: how it bends, how it steps, how it is built. One file for all of them; each animal brings its measures.
Three rules, each one from a fault that was seen:
 1. Knee, ankle and toes are hinges. The whole leg lives in one plane, and every bone takes its axes from the hinge of that plane, never from a fixed "forward": a bone that points forward has no forward left, and spins about its own length.
 2. On the ground the foot commands: it stays where it was put, the ankle opens as asked and the thigh follows. In the air the joints command: they swing from one step to the next on one smooth curve, and the foot goes where they take it.
 3. The thigh drives. With a heavy tail behind, the thigh sweeps some 44 degrees in each step, the ankle lands at some 139 and leaves at 152 (hens with a tail of wood, Grossi and others 2014). A hen without it sweeps 15.
Toes land spread and flat, bend in the middle as the heel rises, leave last, and close and curl in the air (guineafowl, Turner and others 2020)."""
import math
import numpy as np
from scipy.interpolate import CubicSpline
V3 = lambda *a: np.array(a, float); unit = lambda v: v / np.linalg.norm(v); ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))
def rx(a): a = math.radians(a); return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
def ry(a): a = math.radians(a); return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
def about(u, a): a = math.radians(a); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K

# ---- how it bends
def plane(hip, foot, k, out=14.0, bones=(15.3, 14.9, 9.45), lean=32.0):
    """hip, knee, ankle, foot and the hinge. The foot is asked for and the bones follow; out of reach, the foot comes back. lean: how far back the long foot leans; out: how much the knee opens to its side, in degrees"""
    A, C, D = bones; hip, foot = V3(*hip), V3(*foot); a = math.radians(lean); ankle = foot + D * V3(0, math.cos(a), math.sin(a)); v = ankle - hip; L = float(np.linalg.norm(v)); u = v / L; L = min(max(L, abs(A - C) + .3), (A + C) * .992)
    side = V3(1, 0, 0); side = unit(side - u * (side @ u)); fore = about(u, k * out) @ np.cross(side, u); hinge = np.cross(u, fore)
    c = (A * A + L * L - C * C) / (2 * A * L); end = hip + u * L; return hip, hip + u * A * c + fore * A * math.sqrt(max(0, 1 - c * c)), end, foot + (end - ankle), hinge
front = lambda hinge, p, q: np.cross(hinge, V3(*q) - V3(*p))          # the front of a bone, square to it and to the hinge

# ---- how it steps
class Step:
    """one stride, in the axes of a level trunk. u: 0 when the foot lands, `stance` when it leaves, 1 when it lands again. Call it for (along, height, lean of the long foot, toes, tips, spread): along and height of the foot, toes and tips in degrees (down is negative; tips are measured from the toes), spread 1 open, 0 closed"""
    def __init__(s, m, hip=(31.5, 8), stance=.62, front=6.0, back=20.0, ankle=(139, 124, 151), ground=1.5, roll=52, stay=42, clear=.8, air=((.36, 26, 60, 84), (.70, 60, 70, 106))):
        L = m["toe_mid"][0]; s.toes = L * .46, L * .54 + 2.1 * m["claw"]; s.clear = clear; s.hip, s.bones, s.st, s.ground, s.roll, s.stay, s.front, s.back, s.ank = hip, m["bones"], stance, ground, roll, stay, front, back, ankle; T, J = [], []
        for x in np.linspace(0, 1, 25): T.append(x * stance); J.append(s.solve(*s.down(x)[:2], s.asked(x)))
        for w, *j in air: T.append(stance + w * (1 - stance)); J.append(j)
        T.append(1.0); J.append(J[0]); s.J = CubicSpline(T, np.array(J, float), bc_type="periodic")
    def asked(s, x): a, m, z = s.ank; return a + (m - a) * ease(x / .45) if x < .45 else m + (z - m) * ease((x - .45) / .55)
    def down(s, x):
        """on the ground: the tips stay where they landed; the heel of the toes rises at the end"""
        p = ease((x - .52) / .48); r = s.roll * p; t = min(r, s.stay * min(1, 1.6 * p)); a, b = s.toes; q = math.radians; return -s.front + (s.front + s.back) * x - a * (1 - math.cos(q(r))) - b * (1 - math.cos(q(r - t))), s.ground + a * math.sin(q(r)) + b * math.sin(q(r - t)), -r, t
    def solve(s, z, y, ankle):
        """thigh (forward from hanging), knee and ankle, from where the foot is and how open the ankle is"""
        A, C, D = s.bones; hy, hz = s.hip; C_ = math.sqrt(C * C + D * D - 2 * C * D * math.cos(math.radians(ankle))); dy, dz = hy - y, hz - z; L = min(math.hypot(dy, dz), (A + C_) * .995); line = math.degrees(math.atan2(dz, dy)); th = line + math.degrees(math.acos((A * A + L * L - C_ * C_) / (2 * A * L)))
        k2 = math.degrees(math.acos((A * A + C_ * C_ - L * L) / (2 * A * C_))); in_ = math.degrees(math.acos((C * C + C_ * C_ - D * D) / (2 * C * C_))); return th, k2 - in_, ankle
    def place(s, th, kn, an):
        """the other way round: along, height and lean of the long foot"""
        A, C, D = s.bones; a = math.radians(th); y, z = s.hip[0] - A * math.cos(a), s.hip[1] - A * math.sin(a); b = a - math.pi + math.radians(kn); y -= C * math.cos(b); z -= C * math.sin(b); c = b + math.pi - math.radians(an); return z - D * math.sin(c), y - D * math.cos(c), math.degrees(c)
    def angles(s, u): return s.J(u % 1)
    def __call__(s, u):
        u %= 1; z, y, lean = s.place(*s.J(u))
        if u <= s.st: x = u / s.st; gz, gy, toes, tips = s.down(x); return gz, gy, lean, toes, tips, 1.0
        w = (u - s.st) / (1 - s.st); f = lambda *k: s.curve(w, k); toes, tips = f((0, -s.roll), (.3, -s.roll - 8), (.78, 8), (1, 0)), f((0, s.stay), (.34, -24), (.74, 4), (1, 0)); return z, y, lean, *s.over(toes, tips, y - s.ground - s.clear * math.sin(math.pi * w)), f((0, 1), (.3, .12), (.62, .2), (.95, 1), (1, 1))
    def over(s, toes, tips, room):
        """toes that would touch the ground on their way hang less"""
        a, b = s.toes; low = lambda g: -a * math.sin(math.radians(g * toes)) - b * math.sin(math.radians(g * (toes + tips)))
        if low(1) <= room: return toes, tips
        lo, hi = 0.0, 1.0
        for _ in range(24): g = (lo + hi) / 2; lo, hi = (g, hi) if low(g) <= room else (lo, g)
        return lo * toes, lo * tips
    @staticmethod
    def curve(w, ks):
        for (a, x), (c, y) in zip(ks, ks[1:]):
            if w <= c: return x + (y - x) * ease((w - a) / (c - a))
        return ks[-1][1]

# ---- how it is built: 43 boxes, always in this order. S: the file with the brushes (meat, rod, claw, sinew, axes, block)
BOXES = dict(thigh=(0, 12), knee=(12, 13), shin=(13, 26), ankle=(26, 28), foot=(28, 29), toe_in=(29, 30), tip_in=(30, 33), toes=(33, 34), tip_mid=(34, 37), toe_out=(37, 38), tip_out=(38, 41), hind=(41, 43))
def digits(m, k, foot, toes, tips, spread, level=0.0):
    """for each of the three toes, from the inner one: root, middle joint, tip of the flesh, and the turns of its two halves"""
    o = []
    for side, L, a in ((-k, *m["toe_in"]), (0, *m["toe_mid"]), (k, *m["toe_out"])):
        R = rx(toes + level) @ ry(-side * a * (.38 + .62 * spread)); T = R @ rx(tips); r = foot + rx(toes + level) @ V3(side * m["root"], .1, -.2); j = r + R @ V3(0, m["arch"], -L * .46); o.append((r, j, j + T @ V3(0, -m["arch"] - .35, -L * .54), R, T, side))
    return o
def draw(S, B, k, P, m, toes=0.0, tips=0.0, spread=1.0, level=0.0):
    hip, knee, ankle, foot, h = P; mid = lambda a, b, t: a + (b - a) * t; f_ = lambda p, q: front(h, p, q); n0 = B.n
    S.meat(B, hip, knee, f_(hip, knee), m["thigh"], k, end=1, size=m["grain"], lift=.03); u = unit(unit(knee - hip) + unit(knee - ankle)); c = unit(ankle - hip); w, d, l, e = m["knee"]; S.rod(B, knee + u * e - c * l, knee + u * e + c * l, f_(hip, ankle), w, d, k, False, scutes=m["scutes"][0], lift=.1)
    shin = unit(ankle - knee); back = -unit(f_(knee, ankle)); S.meat(B, knee, ankle, f_(knee, ankle), m["shin"], k, start=1, scutes=m["scutes"][1], lift=.05, cord=1)
    a, b, w, d = m["tendon"]; T0 = mid(knee, ankle, .42) + back * a; Fr, L = S.axes(T0, ankle + back * b + shin * .75, f_(knee, ankle)); S.block(B, Fr, (0, 0, L / 2), (w, d, L + .4), np.eye(3), S.sinew(L, w, d), 5)
    w, d, o, r = m["ankle"]; long = unit(foot - ankle); beh = -unit(f_(ankle, foot)); p, q = mid(knee, ankle, .9) + back * o, mid(ankle, foot, .2) + beh * o; S.rod(B, p, q, f_(p, q), w, d, k, True, 5, start=1, end=1, lift=.07, knob=((.5, .1, r),))
    w, d = m["foot"]; S.rod(B, ankle, foot, f_(ankle, foot), w, d, k, False, 5, scutes=m["scutes"][2], size=.9, lift=.07, cord=1, rays=1, knob=((.93, .1, 1),))
    for r, j, e, R, T, side in digits(m, k, foot, toes, tips, spread, level):
        w, d = m["digit"]; up, up2 = R @ V3(0, 1, 0), T @ V3(0, 1, 0); f = T @ V3(0, 0, -1); S.rod(B, r - R @ V3(0, 0, -.5), j, up, w * 1.08, d * 1.1, k, False, 5, scutes=.75, size=.8, lift=.07, knob=((.95, 0, .8),)); S.rod(B, j, e, up2, w, d * .94, k, False, 5, scutes=.75, size=.8, lift=.08, knob=((.6, 0, .75),)); cl = m["claw"]; S.claw(B, (e - f * .2, e + f * 1.5 * cl - up2 * .15, e + f * 2.7 * cl - up2 * .95), (w * .62, w * .4), (d * .66, d * .44), up2, .16)
    w, d, L = m["hind"]; hi = V3(1, 0, 0) * -k; h0 = foot - long * m["high"] + hi * m["foot"][0] * .36 + beh * .9; h1 = h0 + hi * L * .3 + beh * L * .8 + long * L * .42; S.rod(B, h0, h1, -long, w, d, k, False, 5, scutes=.75, size=.8, lift=.1); g = unit(h1 - h0); S.claw(B, (h1 - g * .2, h1 + g * .9 + long * .9), (w * .6,), (d * .68,), -long, .2); assert B.n - n0 == 43; return P
SIDE = {-1: "right", 1: "left"}
def skeleton(k, P, m, o):
    """{bone: (parent, pivot, box numbers)} of one leg; P is the leg at rest, o its first box"""
    n = SIDE[k]; hip, knee, ankle, foot, _ = P; D = digits(m, k, foot, 0, 0, 1.0); r = lambda *a: [i for b in a for i in range(o + BOXES[b][0], o + BOXES[b][1])]; q = {}
    for b, par, piv, bs in (("thigh", "body", hip, r("thigh")), ("knee", "thigh", knee, r("knee")), ("shin", "thigh", knee, r("shin")), ("foot", "shin", ankle, r("foot", "hind")), ("ankle", "foot", ankle, r("ankle")), ("toes", "foot", foot, r("toes")), ("tip_mid", "toes", D[1][1], r("tip_mid")), ("toe_in", "foot", D[0][0], r("toe_in")), ("tip_in", "toe_in", D[0][1], r("tip_in")), ("toe_out", "foot", D[2][0], r("toe_out")), ("tip_out", "toe_out", D[2][1], r("tip_out"))): q[f"{b}_{n}"] = (par if par == "body" else f"{par}_{n}", V3(*piv), bs)
    return q
# measures. thigh, shin: along the bone, width, depth, and how far the middle sits to the front: the calf bulges behind, high up, and the bone runs thin to the ankle
LIGHT = dict(bones=(15.3, 14.9, 9.45), grain=1.25, scutes=(0, 0, 1.35), thigh=((-.1, 4.8, 11.0, -.3), (.26, 7.8, 14.8, -.2), (1.02, 5.0, 6.8, .2)), knee=(4.2, 3.6, 1.8, .5), shin=((-.04, 4.7, 6.8, -.2), (.25, 5.7, 8.8, -.9), (1.02, 3.1, 3.5, 0)), tendon=(3.1, 1.9, 1.5, 1.4), ankle=(3.7, 4.3, .3, 1.2), foot=(3.5, 3.1),
    root=1.2, toe_in=(6.3, 25), toe_mid=(8.1, 0), toe_out=(6.7, 27), arch=.35, digit=(2.2, 2.2), claw=.95, hind=(1.4, 1.35, 2.3), high=2.7)
HEAVY = {**LIGHT, **dict(grain=1.5, scutes=(1.1, 1.2, .95), thigh=((-.14, 8.2, 13.8, -.2), (.3, 10.6, 16.2, -.2), (1.02, 6.4, 8.4, .2)), knee=(5.6, 4.6, 2.1, .8), shin=((-.04, 6.1, 8.2, -.2), (.27, 7.2, 10.6, -1.0), (1.02, 4.0, 4.4, 0)), tendon=(3.9, 2.4, 1.9, 1.7), ankle=(4.8, 5.4, .4, 1.4), foot=(4.2, 3.9), root=1.5, toe_in=(6.9, 25), toe_mid=(8.8, 0), toe_out=(7.3, 27), digit=(2.7, 2.6), claw=1.05, hind=(1.8, 1.7, 2.6), high=3.1)}
