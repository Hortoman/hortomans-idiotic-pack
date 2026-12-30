"""Humbaba's moves, asked of his skeleton through ../../ik. python3 moves.py -> pictures/ and models/
four()   the knuckle-walk on four, broken: long right arm like a crutch, the left one with an elbow too many comes late, takes little weight and, every second stride, gives way
three()  the same beast on three: the left hand is busy, the right arm vaults the body over itself, the legs hop after it, one of them dragged
seize()  the hand finds a man, closes until every finger touches, lifts him to the eyes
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
def ripple(h_, u, amp=14, lag=.12): """the fingers one after the other: what makes a hand look alive"""; f, sp, th = h_; f = np.array(f, float); return np.array([[a + amp * k * math.sin(2 * math.pi * (u - i * lag)) for a, k in zip(x, (.6, 1, .7))] for i, x in enumerate(f)]), sp, th
class Humbaba:
    def __init__(s, paint=True):
        s.S, s.B = build(paint); s.J = {"R": ("upperR", "foreR"), "L": ("upperL", "midL", "foreL")}; S = s.S; s.hand0 = {n: np.stack((np.cross(s.B.hands[n].back, s.B.hands[n].along), s.B.hands[n].along, s.B.hands[n].back), 1) for n in "RL"}; s.meta0 = {n: S["shin" + n]["tail"] - S["meta" + n]["tail"] for n in "RL"}; s.pole = {n: unit(S["thigh" + n]["tail"] - (S["thigh" + n]["head"] + S["shin" + n]["tail"]) / 2) for n in "RL"}
        s.knuckle = {n: s.reach_of(n) for n in "RL"}
    def body(s, at=(0, 0, 0), hips=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), jaw=0, clav=((0, 0, 0), (0, 0, 0))):
        """turns in degrees (nod back +, look to +x -, lean); hips and head in the world, spine and chest on what carries them"""
        T = lambda a: ry(a[1]) @ rx(a[0]) @ rz(a[2]); P = Pose(s.S); P.root("hips", T(hips), s.S["hips"]["head"] + at); P.turn("spine", T(spine)); P.turn("chest", T(chest)); P.blend(("neck1", "neck2", "head"), T(head)); P.turn("jaw", TILT @ rx(-jaw) @ TILT.T)
        for n, a in zip("RL", clav): P.turn("clav" + n, T(a))
        return P
    def eyes(s, P, at, lids=0.0):
        """both eyes find a place; lids: -1 wide, 1 almost shut"""
        for n, k in (("R", -1), ("L", 1)):
            e = "eye" + n; c = P.seat(e); P.turn(e); f = P.R["head"] @ (s.S[e]["tail"] - s.S[e]["head"]); d = unit(V(*at) - c); g = math.degrees(math.acos(np.clip(unit(f) @ d, -1, 1))); d = d if g < 32 else unit(unit(f) + (d - unit(f)) * 32 / g); P.aim(e, d, P.R["head"] @ (TILT @ V(0, 1, 0))); ax = TILT @ V(1, 0, 0); P.turn("lid" + n, spin(ax, 17 * lids) @ spin(TILT @ V(0, 0, 1), 5 * k * max(0, lids)))
    def reach_of(s, n, fingers="knuckles"):
        """from the wrist to where the bent middle fingers touch the ground, in the axes of the hand at rest"""
        T = Pose(s.S); T.root("hand" + n, np.eye(3), (0, 0, 0)); curl(T, s.B.hands[n], *FINGERS[fingers]); return np.mean([(T.H[f[1]] + T.tail(f[1])) / 2 for f in s.B.hands[n].fingers[1:3]], 0)
    def arm(s, P, n, wrist, hand, fingers, bow=None):
        """hand: (along, back) of the hand in the world"""
        names = s.J[n]; w = P.limb(names, wrist, bow if bow is not None else (-.5, .55, .75)) if n == "R" else P.chain(names, wrist, bow if bow is not None else (.7, .3, .5), .35)
        a, b = unit(V(*hand[0])), V(*hand[1]); b = unit(b - a * (a @ b)); P.world("hand" + n, np.stack((np.cross(b, a), a, b), 1) @ s.hand0[n].T); curl(P, s.B.hands[n], *(FINGERS[fingers] if isinstance(fingers, str) else fingers)); return w
    def planted(s, P, n, ground, tilt, fingers="knuckles", bow=None, yaw=0):
        """on its knuckles: the middle of the bent fingers stays on `ground` while the hand rolls over it"""
        Q = ry(yaw) @ rx(-tilt); a, b = Q @ V(0, -1, 0), Q @ V(0, 0, -1); R = np.stack((np.cross(b, a), a, b), 1) @ s.hand0[n].T; k = s.knuckle[n] if isinstance(fingers, str) else s.knuckle[n]; s.arm(P, n, V(*ground) + (0, .95 * HS * .75, 0) - R @ k, (a, b), fingers, bow)
    def leg(s, P, n, foot, pitch=0.0, yaw=0.0, heel=0.0):
        """foot: where the ankle would be if the sole lay flat. pitch lifts the heel about the toes; heel leans the long foot"""
        toe = V(0, -1.4, -5.0); Q = ry(yaw); F = Q @ rx(-pitch); ankle = V(*foot) + Q @ toe - F @ toe; hock = ankle + Q @ rx(-pitch * .55 + heel) @ s.meta0[n]; e = P.limb(("thigh" + n, "shin" + n), hock, P.R["hips"] @ s.pole[n] * .5 + s.pole[n] * .5); P.aim("meta" + n, ankle - e, F @ V(0, 0, -1)); P.world("foot" + n, F)
    def finish(s, poses, loop=True): return Strands(s.S, s.B.chains, damp=.93, weight=.42).run(poses, loop, sub=3)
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
# ---- a man, 1.8 blocks to his 6
def man():
    B = Body(); S = Skeleton(); S.add("man", None, (0, 9, 0), (0, 18, 0)); sh, tr, sk = [mat(lambda q, R=R: shade(R, .5 + (smooth(q.P, .8, 3) - .5) * .35 + .12 * q.N[..., 1]), 3) for R in (hexs("1c5a66", "2b8a93", "45b0b4"), hexs("26275c", "383b86", "5054a8"), hexs("7c5238", "b07c5a", "cf9d78"))]; hair_ = mat(lambda q: shade(hexs("20130c", "3a2416", "553722"), .5 + (smooth(q.P, .7, 4) - .5)), 3)
    for x in (-1.3, 1.3): S.add("legA" if x < 0 else "legB", "man", (x, 7.6, 0), (x, 0, 0)); B.loft("legA" if x < 0 else "legB", [(x, 0, 0), (x, 7.7, 0)], 2.5 * 1.41, tr, 2.5 * 1.41, 4, (0, 0, -1)); S.add("armA" if x < 0 else "armB", "man", (x * 2.95, 14.6, 0), (x * 2.95, 7.6, 0)); B.loft("armA" if x < 0 else "armB", [(x * 2.95, 15.2, 0), (x * 2.95, 11.4, 0)], 2.4 * 1.41, sh, 2.4 * 1.41, 4, (0, 0, -1), (.01, 0)); B.loft("armA" if x < 0 else "armB", [(x * 2.95, 11.4, 0), (x * 2.95, 7.7, 0)], 2.4 * 1.41, sk, 2.4 * 1.41, 4, (0, 0, -1))
    B.loft("man", [(0, 7.7, 0), (0, 15.3, 0)], 5.1 * 1.41, sh, 2.5 * 1.41, 4, (0, 0, -1), (0, .01)); S.add("skull", "man", (0, 15.3, 0), (0, 20.4, 0)); B.loft("skull", [(0, 15.3, 0), (0, 18.8, 0)], 5.1 * 1.41, sk, 5.1 * 1.41, 4, (0, 0, -1)); B.loft("skull", [(0, 18.8, 0), (0, 20.4, 0), (0, 20.45, 0)], [7.26, 7.26, .1], hair_, None, 4, (0, 0, -1))
    for x in (-1.2, 1.2): B.sheet("skull", [(x - .5, 17.2, -2.62), (x + .5, 17.2, -2.62), (x + .5, 18.1, -2.62), (x - .5, 18.1, -2.62)], mat(lambda q: np.where((q.th * 1 > 0)[..., None], np.array((34, 30, 70.)), np.array((240, 240, 240.))), 4, True), up=(0, 0, -1))
    B.paint(); return S, B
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
def film():
    """pictures/walks.mp4, grab.mp4, sheet.png and ../living/models"""
    import subprocess, multiprocessing as mp, bedrock as K; from PIL import Image, ImageDraw, ImageFont
    T = Path("/tmp/living"); T.mkdir(exist_ok=True); P_ = HERE / "pictures"; f_ = lambda n: ImageFont.truetype("DejaVuSans-Bold.ttf", n); M = Humbaba(); Q = M.B.quads; f4, g4, s4 = four(M); f3, g3, s3 = three(M); Mn = man(); fs, men = seize(M, Mn); report(M, f4, g4, s4, 2); report(M, f3, g3, s3, 1)
    for nm, F, st, k in (("four", f4, s4, 2), ("three", f3, s3, 1)):
        for i, p in enumerate(F):
            fl = tiles(st * k * i / len(F)); b = p.bones(); JOBS.append((dict(quads=Q, bones=b, yaw=116, pitch=8, sc=9.0, W=640, H=560, at=(0, 25, -4), floor=fl), T / f"{nm}_a{i:03d}.png")); JOBS.append((dict(quads=Q, bones=b, yaw=168, pitch=11, sc=8.0, W=440, H=560, at=(0, 24, -6), floor=fl), T / f"{nm}_b{i:03d}.png"))
    for i, (p, m) in enumerate(zip(fs, men)): b, more = p.bones(), [(Mn[1].quads, m.bones())]; c = p.at("handR", M.S["handR"]["tail"]) * .5 + (m.at("man", (0, 12, 0)) if i > 40 else p.at("handR", M.S["handR"]["tail"])) * .5; JOBS.append((dict(quads=Q, bones=b, yaw=152, pitch=8, sc=8.8, W=600, H=640, at=(-2, 31, -10), floor=tiles(0), more=more), T / f"grab_a{i:03d}.png")); JOBS.append((dict(quads=Q, bones=b, yaw=152 - 14, pitch=8, sc=22, W=480, H=640, at=c, floor=tiles(0), more=more), T / f"grab_b{i:03d}.png"))
    rest = Pose(M.S); rest.root("hips", np.eye(3), M.S["hips"]["head"]); M.eyes(rest, (0, 26, -90), .2); Strands(M.S, M.B.chains, damp=.9).run([rest], False); b = rest.bones()
    for k, (y, p, sc, at, W, H_) in enumerate(((146, 5, 14.6, (1, 32, -2), 900, 1000), (150, 3, 30, h(0, -1.5, -5), 900, 1000), (322, 8, 12.4, (0, 32, 0), 600, 760), (180, 3, 12.4, (0, 32, 0), 600, 760), (90, 4, 12.4, (0, 32, 0), 600, 760))): JOBS.append((dict(quads=Q, bones=b, yaw=y, pitch=p, sc=sc, W=W, H=H_, at=at), T / f"s{k}.png"))
    for k, f in enumerate(SHOW):
        p = Pose(M.S); p.root("hips", np.eye(3), M.S["hips"]["head"]); curl(p, M.B.hands["R"], *FINGERS[f]); only = [q for q in Q if q.bone in M.B.hands["R"].thumb + sum(M.B.hands["R"].fingers, []) + ["handR", "foreR"]]; JOBS.append((dict(quads=only, bones=p.bones(), yaw=158 if f != "fist" else 215, pitch=5, sc=20, W=300, H=400, at=p.at("handR", M.S["handR"]["head"] + (.5, -6.5, -3))), T / f"h{k}.png"))
    with mp.get_context("fork").Pool(2) as pool: pool.map(_shot, range(len(JOBS)), 8)
    ink = (30, 27, 27)
    def join(name, n, rows, W, bar=46):
        """rows: (caption, prefix, pictures in it)"""
        for i in range(n):
            y, ims = 0, [(c, [Image.open(T / f"{q}_{ab}{i % m:03d}.png") for ab in "ab"]) for c, q, m in rows]; g = Image.new("RGB", (W, sum(a[0].height + bar for _, a in ims)), ink); d = ImageDraw.Draw(g)
            for c, a in ims: d.text((16, y + 9), c, font=f_(24), fill=(240, 232, 220)); g.paste(a[0], (0, y + bar)); g.paste(a[1], (a[0].width, y + bar)); y += a[0].height + bar
            g.save(T / f"out_{name}_{i:03d}.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", str(T / f"out_{name}_%03d.png"), "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(P_ / f"{name}.mp4")], check=True)
    join("walks", 228, (("On four: the left arm is late and gives way", "four", len(f4)), ("On three: he vaults over the long arm", "three", len(f3))), 1080); [f.unlink() for f in T.glob("out_grab*")]
    for i in range(len(fs), len(fs) + 14): [Image.open(T / f"grab_{ab}{len(fs) - 1:03d}.png").save(T / f"grab_{ab}{i:03d}.png") for ab in "ab"]
    join("grab", len(fs) + 14, (("The hand closes until every finger touches", "grab", 999),), 1080)
    g = Image.new("RGB", (1800, 1000 + 760 + 400 + 46), ink); [g.paste(Image.open(T / f"s{k}.png"), p) for k, p in enumerate(((0, 0), (900, 0), (0, 1000), (600, 1000), (1200, 1000)))]; d = ImageDraw.Draw(g)
    for k, f in enumerate(SHOW): g.paste(Image.open(T / f"h{k}.png"), (300 * k, 1806)); d.text((300 * k + 14, 1768), f.capitalize(), font=f_(24), fill=(240, 232, 220))
    g.save(P_ / "sheet.png"); mv = {"walk_four": (f4, 3.8, True), "walk_three": (f3, 2.3, True), "grab": (fs, 4.8, False)}; print("texture", K.write(HERE / "models", "humbaba_binding", M.S, M.B, mv), "| files read back, worst corner off by", K.check(HERE / "models", "humbaba_binding", M.S, M.B, mv), "| faces", len(Q), "bones", len(M.S.b))
if __name__ == "__main__": film()
