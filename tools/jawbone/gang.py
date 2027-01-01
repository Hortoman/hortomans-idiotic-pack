"""What skeletons do when nobody is looking (his order, 2027-01-01): little scenes for one to four of them, each a clip a role, all starting and ending in the same slouch (`STAND`).
A scene is written in the frame of its first actor, units of the drawing, he looks to -z; the others stand at (x, z, yaw). Whoever touches somebody reaches for the place where that bone really is in that picture (`Actor.to`).
    ACTS       number of qol:act and who can play it: w two arms and two legs (jawbone, thighbone), a one arm (spare_arm), l legless, h a head on legs
    SCENES     who stands where, how long, what is heard and seen when; written to QoL_BP/scripts/skeleton_gang_data.js by install.py
    python3 gang.py [scene ...]     /tmp/gang_<scene>.png"""
import math, sys
from copy import deepcopy
import numpy as np
import jawbone as J, jawmoves as M, cousinmoves as N, extras as E
from ik import between, rx, ry, rz, V, unit
from jawmoves import hold, open_, S1, sm_, FPS
from mocks import mixed, laugh
ease = lambda i, a, b: float(sm_(i, a, b)); pulse = lambda i, a, b, c, d: ease(i, a, b) * (1 - ease(i, c, d)); bump = lambda i, c, w: math.exp(-((i - c) / w) ** 2); R_ = lambda fingers, thumb: hold(thumb, fingers)          # the right hand: where the fingers go, where the thumb is
STAND = dict(hip=(0, -2.4, 0), hipr=(-3, 0, 0), trunk=(-9, 0, 0), head=(0, 0, 4), bow=J.BOW, jaw=5., wr=(11.5, 27, -5), wl=(-11.5, 27, -5), R=R_((.1, -1, -.15), (0, .15, -1)), L=open_((-.05, -1, -.12), (1, 0, -.1)), fl=(-4.6, 3, -1), fr=(4.6, 3, 1), tl=0., tr=0., yl=12., yr=-14., knee=(0., 0., -1.), out=(1.2, -.1, .6), flat=0., point=0.)
class Actor:
    def __init__(s, x=0., z=0., yaw=0.): s.p, s.U, s.at = V(x, 0, z), ry(yaw), (x, z, yaw)
    def to(s, w): return s.U.T @ (np.asarray(w, float) - s.p)                             # a point of the scene, seen by him
    def out(s, p): return s.U @ np.asarray(p, float) + s.p
def hand(P, n, t, R=None, pole=None, u=1.):
    """one hand to a place, as much as u; what hangs on it comes along"""
    if u < .002 or n == "L" and P.S["armL"]["par"] == "weapon": return
    s = 1 if n == "R" else -1; kids = [k for k in P.S.names() if P.S[k]["par"] == "hand" + n and not k.startswith("weapon") or k[:3] == "tip" and n == "L"]; rel = {k: P.R[P.S[k]["par"]].T @ P.R[k] for k in kids if k in P.R}; w0, R0 = P.H["hand" + n].copy(), P.R["hand" + n].copy()
    P.limb(("arm" + n, "fore" + n), w0 * (1 - u) + np.asarray(t, float) * u, V(*(pole or (s * 1.2, -.5, .4)))); P.world("hand" + n, R0 if R is None else between(R0, R, u)); [P.turn(k, r) for k, r in rel.items()]
def lay(P, u, at=(17, 2.2, 5)):
    """his weapon lies beside him, he needs the hand"""
    flat = hold((.75, -.02, -.66), (.66, -.01, .75)); P.turn("weapon"); P.H["weapon"] = P.H["weapon"] * (1 - u) + V(*at) * u + V(0, 3 * math.sin(math.pi * u), 0); P.R["weapon"] = between(P.R["weapon"], flat, u)
    for k in P.S.names():
        if k in ("armL", "foreL", "handL") and P.S["armL"]["par"] == "weapon" or k[:-1] in ("claw", "tip") and P.S["armL"]["par"] == "weapon": P.turn(k)
def skull(P, H, R, jaw=8.):
    """the head somewhere else than on the neck"""
    P.H["head"], P.R["head"] = np.asarray(H, float), R; P.turn("jaw", rx(-jaw)); P.turn("eyeL"); P.turn("eyeR")
def ring(P, u):
    """his photo: thumb and first finger a ring, the other three off it"""
    for i, (a, b) in enumerate(((62, 88), (14, 6), (4, 2), (-8, 0))): P.turn(f"claw{i}", between(np.eye(3), rz(a), u)); P.turn(f"tip{i}", between(np.eye(3), rz(b), u))
def face(P): return P.at("head", P.S["head"]["head"] + V(0, 1.6, -5.2))
def clip(S, K, n, over=None):
    """keys on top of STAND; begins and ends in it; the weapon is put down in the first ticks and taken up in the last"""
    keep = dict(M.REST); M.REST.clear(); M.REST.update(STAND)
    try: P = M.keys(S, {0: {}, **K, n: {**STAND}}, n + 1, over)
    finally: M.REST.clear(); M.REST.update(keep)
    for i, p in enumerate(P): lay(p, pulse(i, 0, 8, n - 9, n))
    return P
def ha(i, k, a, b, big=1.):
    """he laughs from a to b"""
    l = laugh(i, a, b) * big; c, w = S1(i / 4., .2), S1(i / 4.); k["jaw"] = max(0, k["jaw"] + 13 * l * (1 + w)); k["trunk"] = tuple(np.array(k["trunk"]) + np.array((3.4 * l * c, 0, 1.4 * l * w))); k["hip"] = tuple(np.array(k["hip"]) + np.array((0, .6 * l * w, 0))); k["head"] = tuple(np.array(k["head"]) + np.array((3 * l * w, 0, 2.5 * l * c))); return k
add = lambda k, n, v: k.__setitem__(n, tuple(np.array(k[n]) + np.array(v)))
POINT = dict(L=open_((.12, -.02, -1), (.2, -1, 0)), flat=1., point=1.)
# ------------------------------------------------------------------ the scenes: f(S, T) -> [(role, Actor, poses)]. S: whose arms; T: the head on legs
def circle(S, T):
    """the schoolyard game: who looks at the ring is hit. Here the one who was made to look does the hitting"""
    n = 250; hi, lo = Actor(0, 0, -12), Actor(23, -2, 14); N_ = V(0, 63.2, -1.2)
    KN = [(87, N_), (95, V(-2, 43, -17)), (108, V(3.5, 37, -21)), (121, V(0, 41, -15))]                   # where the skull is when a hand meets it
    def fly(i):
        for (a, p), (b, q), up in zip(KN, KN[1:], (5, 15, 14)):
            if i <= b: u = (i - a) / (b - a); return p * (1 - u) + q * u + V(0, up * 4 * u * (1 - u), 0)
        return KN[-1][1]
    def spin_(i): return rx(-34 * (i - 87)) @ rz(9 * (i - 87)) if i < 121 else None
    def lo_(i, k):
        k = dict(k); e = bump(i, 18, 2.2) + bump(i, 27, 2.2); add(k, "hip", (-3.2 * e, 0, 0)); add(k, "trunk", (0, 0, 7 * e)); ha(i, k, 62, 84); d = pulse(i, 86, 90, 196, 210); add(k, "trunk", (-9 * bump(i, 89, 4), 0, 0)); w = bump(i, 184, 9) * S1(i / 5.); add(k, "head", (0, 30 * w, 0)); return k
    L = clip(S, {12: dict(wl=(-5, 44, -8), L=open_((.9, .1, -.3), (.2, -1, 0)), head=(0, 30, 3)), 30: dict(wl=(-5, 44, -8), head=(0, 34, 3)), 40: dict(wl=(-14.5, 24.5, -9), L=open_((-.1, -.95, -.3), (.75, .1, -.65)), head=(12, -30, 8), jaw=2), 62: dict(head=(8, -18, 10)), 68: dict(head=(0, 32, 4), jaw=14), 85: dict(wl=(-13, 26, -9)),
        91: dict(trunk=(-30, 0, 0), hip=(0, -4, 2), wl=(-9, 40, -20), wr=(9, 42, -18), L=open_((.2, -.1, -1), (.9, .4, 0)), flat=1.), 110: dict(trunk=(-34, -6, 0), hip=(0, -6, 3)), 122: dict(trunk=(-26, 0, 0)), 132: dict(trunk=(-10, 0, 0), hip=(0, -2.4, 0)), 150: dict(wl=(-9, 64, -6), wr=(9, 64, -6)), 158: dict(wl=(-13, 34, -12), wr=(13, 34, -12), L=STAND["L"], flat=0.), 176: dict(wl=(-16, 38, -10), wr=(16, 38, -10)), 186: dict(wl=(-12, 30, -8), wr=(8, 62, 3)), 206: dict(wr=(8, 62, 3)), 222: {**STAND}}, n, lo_)
    for i, P in enumerate(L):
        ring(P, pulse(i, 34, 40, 84, 88)); back = ry(180 * (1 - ease(i, 180, 185))) @ ry(24 * bump(i, 187, 3.)); own = P.R["head"].copy(); top = P.H["head"].copy()
        if 87 <= i < 180 or i < 188 and i >= 180:
            if i < 121: H, R = P.H["head"] * max(0, 1 - (i - 87) / 3) + fly(i) * min(1, (i - 87) / 3), own @ spin_(i)
            else: u = ease(i, 128, 147); H = KN[-1][1] * (1 - u) + top * u + V(0, 6 * math.sin(math.pi * u), 0); R = between(between(ry(20) @ rx(-20), own @ spin_(120), 1 - ease(i, 121, 125)), own @ back, u)
            skull(P, H, R, 30 if i < 121 else 12 + 12 * bump(i, 126, 5))
            if i < 150:                                                                 # twice he only slaps it up again, the third time he has it
                near = max(bump(i, 95, 3.2), bump(i, 108, 3.2), ease(i, 114, 120)) * (1 - ease(i, 148, 152)); g = 7.2 if i < 117 else 5.2
                for s, h in ((1, "R"), (-1, "L")): hand(P, h, H + V(s * g, -2.5 if i < 121 else .5, 1.5), None, (s * 1.4, -.6, .5), near)
    def hi_(i, k): k = dict(k); e = bump(i, 20, 2.4) + bump(i, 29, 2.4); add(k, "hip", (-2.2 * e, 0, 0)); add(k, "trunk", (0, 0, 6 * e)); ha(i, k, 96, 168, 1.2); ha(i, k, 190, 214, .7); return k
    H = clip(S, {24: dict(head=(0, -12, 4)), 33: dict(head=(2, -48, 4)), 46: dict(head=(-8, -50, 6)), 54: dict(head=(-42, -52, 6), trunk=(-14, -14, -4)), 66: dict(jaw=4), 70: dict(head=(-38, -50, 2), jaw=20), 76: dict(head=(0, -50, 6), trunk=(-9, -4, 0), jaw=6), 82: dict(wr=(20, 58, 20), trunk=(-4, -34, 0), R=R_((.4, .8, .4), (0, .4, -.9))), 87: dict(wr=(21, 65, -10), trunk=(-12, 8, 0), R=R_((.5, .3, -.8), (-.8, .2, -.5))), 92: dict(wr=(4, 52, -24), trunk=(-14, 20, 0)), 100: dict(wr=(13, 52, -24), R=R_((.55, .05, -.85), (0, 1, .1)), trunk=(-14, -20, 0), head=(6, -46, 8)), 120: dict(trunk=(-30, -14, 0), hip=(0, -5, 2)), 140: dict(trunk=(6, -18, 0), hip=(0, -2, 0), head=(18, -40, 6)), 160: dict(trunk=(-16, -18, 0), wr=(12, 30, -16), head=(0, -46, 4)),
        172: dict(wr=(24, 56, 12), R=R_((.4, .8, .4), (0, .4, -.9)), trunk=(-6, -30, 0)), 180: dict(wr=(20, 64, -14), R=R_((.5, .3, -.8), (-.8, .2, -.5)), trunk=(-12, 2, 0)), 186: dict(wr=(8, 50, -26), trunk=(-12, 10, 0)), 200: dict(wr=(4, 44, -14), head=(0, -30, 5)), 216: {**STAND}}, n, hi_)
    for i, P in enumerate(H):                                                           # the slaps land on the skull that is there
        q = L[min(n, 86)] if i < 100 else L[min(n, 179)]; t = hi.to(lo.out(q.H["head"] + V(-1.5, 3.5, 5.5 if i < 100 else -1))); hand(P, "R", t, None, (1.3, -.2, .5), max(bump(i, 87, 1.6), bump(i, 180, 1.6)))
    return [("circle_hi", hi, H), ("circle_lo", lo, L)]
def xylo(S, T):
    """two pull, one lies in the air between them and screams, one plays on his ribs"""
    n = 250; vi, ar, le, pl = Actor(0, 0, 0), Actor(0, 66, 0), Actor(0, -49, 180), Actor(25, 15, 90)
    def up(i): return pulse(i, 14, 30, 204, 209)
    def vic(i, k): k = dict(k); u = up(i); s = S1(i / 24.); add(k, "hip", (1.1 * u * s, .9 * u * S1(i / 12.), 1.6 * u * s)); a = pulse(i, 34, 42, 200, 206); add(k, "head", (8 * a * S1(i / 9.), 48 * a * S1(i / 5.), 0)); k["jaw"] += a * (26 + 12 * S1(i / 3.)); return k
    FLAT = dict(hip=(0, -9.5, 0), hipr=(86, 0, 0), trunk=(4, 0, 0), head=(74, 0, 0), jaw=14, wr=(7, 28, 47), wl=(-7, 28, 47), R=R_((0, .1, 1), (0, 1, -.1)), L=open_((0, .1, 1), (0, 1, 0)), fl=(-5, 26, -33), fr=(5, 26, -33), tl=-70, tr=-70, knee=(0, 1, 0), out=(1, .6, 0))
    A = clip(S, {8: dict(head=(0, 40, 4)), 13: dict(head=(0, -40, 8), jaw=22, trunk=(0, 0, 0)), 30: FLAT, 203: FLAT, 209: {**FLAT, "hip": (0, -33.0, 0), "wr": (19, 3, 30), "wl": (-19, 3, 30), "fl": (-9, 4, -32), "fr": (9, 4, -32), "jaw": 30}, 222: dict(jaw=6), 236: dict(hip=(0, -29, 6), hipr=(20, 0, 0), trunk=(-20, 0, 0), head=(-10, 0, 6), wr=(6, 40, -8), wl=(-12, 4, 10), fl=(-8, 4, -22), fr=(8, 4, -22), tl=-40, tr=-40)}, n, vic)
    def pull(i, k): k = dict(k); u = up(i); add(k, "hip", (0, 0, 1.6 * u * S1(i / 24.))); ha(i, k, 90, 130, .7); ha(i, k, 206, 244, 1.); return k
    LEAN = dict(hip=(0, -5, 5), hipr=(4, 0, 0), trunk=(6, 0, 0), head=(-20, 0, 5), jaw=10, wr=(7, 30, -17), wl=(-7, 30, -17), R=R_((0, -.5, -.85), (-1, 0, 0)), L=open_((0, -.5, -.85), (1, 0, 0)), fl=(-7, 3, -7), fr=(7, 3, -6), out=(1.2, -.3, .5))
    holds = {10: dict(trunk=(-24, 0, 0), wr=(10, 36, -24), wl=(-10, 36, -24)), 30: LEAN, 202: LEAN, 208: dict(wr=(14, 44, -14), wl=(-14, 44, -14), jaw=20), 222: {**STAND}}; B, C_ = clip(S, holds, n, pull), clip(S, {**holds, 10: dict(hip=(0, -14, 0), trunk=(-44, 0, 0), wr=(8, 14, -22), wl=(-8, 14, -22))}, n, pull)
    for i in range(n + 1):
        for s, h in ((1, "R"), (-1, "L")): hand(B[i], h, ar.to(vi.out(A[i].at("hand" + h, S["hand" + h]["head"])) + V(0, 1, 4.5)) if h == "R" or S["armL"]["par"] != "weapon" else B[i].H["hand" + h], None, (s * 1.3, -.4, .3), up(i) * (1 - ease(i, 200, 204))); hand(C_[i], h, le.to(vi.out(A[i].H["foot" + ("L" if h == "R" else "R")]) + V(0, 1, 2)), None, (s * 1.3, -.4, .3), up(i) * (1 - ease(i, 200, 204)))
    notes = [(t, h, b) for t, h, b in TUNE]
    def play(i, k): k = dict(k); a = pulse(i, 36, 44, 198, 204); add(k, "hip", (1.8 * a * S1(i / 24.), .8 * a * S1(i / 12.), 0)); add(k, "head", (-4 * a * S1(i / 12.), 14 * a * S1(i / 48.), 7 * a * S1(i / 24.))); ha(i, k, 206, 240); return k
    D = clip(S, {20: dict(wr=(8, 46, -18), wl=(-8, 46, -18), head=(-10, 0, 5)), 36: dict(trunk=(-16, 0, 0), head=(-32, 0, 5), jaw=12), 200: dict(wr=(8, 48, -16), wl=(-8, 48, -16)), 206: dict(wr=(16, 60, -8), wl=(-16, 60, -8), head=(10, 0, 5), jaw=26), 226: {**STAND}}, n, play)
    for i, P in enumerate(D):
        for s, h in ((1, "R"), (-1, "L")):
            hit = max([0.] + [bump(i, t, 1.5) for t, q, _ in notes if q == h]); nxt = next((b for t, q, b in notes if q == h and t >= i - 2), 2); tip = V(-1.5 if h == "R" else 1.5, 34.5 + 9.5 * (1 - hit), 9 + 2.6 * nxt); w = pl.to(tip) + V(s * 1.5, 7, 9.5); a = pulse(i, 30, 40, 200, 205)
            hand(P, h, w, hold((-s * .1, -.62 - .15 * hit, -.78), (0, -.78, .62)), (s * 1.3, -.2, .5), a)
            if h == "L" and S["armL"]["par"] != "weapon" and a > .3: [(P.turn(f"claw{c}", rz(70)), P.turn(f"tip{c}", rz(78))) for c in range(4)]
    return [("xylo_victim", vi, A), ("xylo_arms", ar, B), ("xylo_legs", le, C_), ("xylo_play", pl, D)]
RIFF = (0, 2, 4, 2, 5, 4, 2, 0, 3, 2, 0, 3, 5, 3, 1, 0, 2, 4, 5, 4, 3, 2, 1, 0, 5, 0)          # eight bars of my own, in six notes: bar of the ribs
TUNE = [(44 + 6 * i, "RL"[i % 2], b) for i, b in enumerate(RIFF)]
def nose(S, T):
    """he digs for something, has it, and sticks it into the other one's eye. Somebody lives there"""
    n = 210; a, b = Actor(0, 0, 0), Actor(0, -29, 180)
    def doze(i, k): k = dict(k); s = 1 - ease(i, 84, 88); add(k, "head", (-16 * s + 2 * s * S1(i / 40.), 0, 0)); add(k, "trunk", (-4 * s, 0, 0)); add(k, "head", (0, 26 * bump(i, 96, 7) * S1(i / 7.), 0)); ha(i, k, 128, 176, 1.1); return k
    B = clip(S, {84: {}, 88: dict(head=(14, 0, 3), jaw=24, trunk=(2, 0, 0), hip=(0, -2, 3)), 106: dict(jaw=30), 116: dict(head=(0, 0, 4), jaw=10, trunk=(-9, 0, 0), hip=(0, -2.4, 0)), 124: dict(wr=(4, 62, -14), R=R_((-.3, .8, -.5), (-.9, 0, .4))), 140: dict(wr=(12, 50, -22), R=R_((.1, 0, -1), (0, 1, 0)), head=(6, 0, 6)), 172: dict(wr=(10, 30, -14)), 184: {**STAND}}, n, doze)
    def dig(i, k): k = dict(k); d = pulse(i, 20, 26, 54, 58); add(k, "head", (6 * d, 7 * d * S1(i / 9.), 6 * d * S1(i / 11.))); s = pulse(i, 108, 111, 146, 152); add(k, "hip", (1.5 * s * S1(i / 5.), 1.3 * s * abs(S1(i / 10.)), 0)); add(k, "trunk", (4 * s, 9 * s * S1(i / 5.), 0)); return k
    A = clip(S, {18: dict(wl=(-4, 56, -14), **POINT, head=(6, 8, 0), jaw=7), 56: dict(jaw=9), 64: dict(wl=(-4, 52, -19), L=open_((.2, .75, -.6), (.9, 0, .3)), head=(-14, 4, 3), jaw=3), 78: dict(head=(-4, 0, 3), jaw=14), 86: dict(wl=(-4, 58, -24), L=open_((.15, 0, -1), (.2, -1, 0)), trunk=(-14, -8, 0), hip=(0, -2.4, -2)), 102: dict(jaw=10), 108: dict(wl=(-15, 50, -19), L=open_((-.2, .3, -.9), (.3, -.9, -.2)), flat=1., point=0., trunk=(8, 14, 0), hip=(0, -4, 6), head=(6, 24, 8), jaw=40, fl=(-6, 3, 2), fr=(6, 3, 8)), 146: dict(jaw=30), 156: dict(wl=(-12, 40, -16), head=(-20, 20, 5), jaw=10, trunk=(-9, 0, 0), hip=(0, -2.4, 0)), 170: dict(wl=(-9, 34, -10), L=open_((.3, -.9, -.2), (1, .2, 0)), head=(0, 10, 4)), 186: {**STAND}}, n, dig)
    for i, P in enumerate(A):
        d = pulse(i, 18, 25, 55, 59); hand(P, "L", face(P) + P.R["head"] @ V(-.4, -1.3, .2) + V(-3.2 + .7 * S1(i / 9.), -8.3 + .8 * S1(i / 9., .25), -2.2), open_((.30, .9, .32), (.85, -.2, -.3)), (-1.2, -.6, .3), d)
        e = a.to(b.out(B[i].at("eyeR", S["eyeR"]["head"]))); tip = 9.8 if i < 84 else 8.6; hand(P, "L", e + V(-1.4, -.4, tip) + V(.5 * S1(i / 6.), .5 * S1(i / 6., .25), 0), open_((.15, .05, -1), (.2, -1, 0)), (-1.2, -.5, .3), pulse(i, 78, 85, 104, 108))
        s = pulse(i, 108, 111, 146, 152)
        if s: q = P.H["handL"] + V(4.5 * S1(i / 4.) * s, 4.5 * S1(i / 4., .3) * s, 0); hand(P, "L", q, None, (-1.2, -.5, .3), 1.)
    if S["armL"]["par"] != "weapon": WORM[:] = [[i, *np.round(A[i].at("tip0", S["tip0"]["tail"]) * M.SCALE / 16, 2).tolist()] for i in range(101, 141)]          # where the finger is, in blocks: there the larva hangs
    return [("nose_pick", a, A), ("nose_eye", b, B)]
WORM = []
def chain(P, n, at, R0, a=0.):
    """an arm that is not on him any more: shoulder end at `at`, lying along R0"""
    P.H["arm" + n], P.R["arm" + n] = np.asarray(at, float), R0; P.turn("fore" + n, rx(a)); P.turn("hand" + n, rx(a * .5))
    for k in P.S.names():
        if P.S[k]["par"] == "hand" + n and k != "weapon" or k[:3] == "tip" and n == "L": P.turn(k)
def shake(S, T):
    """a handshake that is a little too hearty"""
    n = 230; a, b = Actor(0, 0, 0), Actor(0, -37, 180); mid = V(0, 41, -18.5)
    SH = dict(wr=(4, 41, -17), R=R_((-.15, .05, -1), (0, 1, .05)))
    def pump(i, k): k = dict(k); u = pulse(i, 22, 28, 60, 64); add(k, "trunk", (2.5 * u * S1(i / 9.), 0, 0)); return k
    def bb(i, k): k = pump(i, k); ha(i, k, 92, 146, .9); return k
    A = clip(S, {16: SH, 60: SH, 68: dict(trunk=(8, 10, 0), hip=(0, -2, 4), head=(8, 0, 6), jaw=34), 78: dict(head=(-30, -60, 0), trunk=(-6, 0, 0), jaw=10), 90: dict(head=(-20, -62, 8)), 97: dict(head=(0, 0, 4), jaw=24), 112: dict(wl=(-7, 44, -20), L=open_((.1, .2, -1), (0, 1, .2)), head=(-2, 0, 10)), 136: dict(head=(-4, 0, -8), wl=(-7, 46, -24), jaw=8), 160: dict(wl=(-9, 34, -12), L=STAND["L"]), 172: dict(head=(-14, -50, 4)), 186: dict(head=(-6, -40, 4)), 206: {**STAND}}, n, pump)
    B = clip(S, {16: SH, 60: SH, 66: dict(wr=(8, 47, -6), trunk=(4, -12, 0), hip=(0, -2, 4), jaw=14), 84: dict(wr=(9, 50, -14), head=(-8, -10, 4)), 94: dict(wr=(13, 60, -12), jaw=20, R=R_((.1, .9, -.3), (-.1, .3, 1))), 140: dict(wr=(13, 60, -12)), 152: dict(wr=(4, 46, -20), R=SH["R"], head=(-4, 0, 4)), 160: dict(wr=(-1, 50, -27)), 168: dict(wr=(-2, 54, -28), trunk=(-16, 0, 0)), 182: dict(wr=(11, 30, -8), trunk=(-9, 0, 0)), 206: {**STAND}}, n, bb)
    for i in range(n + 1):
        u = pulse(i, 16, 22, 60, 62); y = V(0, (2 + 3.5 * ease(i, 24, 58)) * S1(i / 9.), 0); hand(A[i], "R", mid + y + V(1.2, 0, 4.2), None, (1.2, -.6, .3), u); hand(B[i], "R", b.to(a.out(mid + y)) + V(1.2, 0, 4.2), None, (1.2, -.6, .3), u)
        w = pulse(i, 94, 100, 136, 142)
        if w: hand(B[i], "R", B[i].H["handR"] + V(6 * S1(i / 11.) * w, 0, 0), None, (1.2, -.4, .3), 1.)
        if 61 <= i < 172:                                                               # he has my arm
            g = a.to(b.out(B[i].at("handR", S["handR"]["tail"]))); way = a.U.T @ b.U @ B[i].R["handR"] @ V(0, -1, 0); R0 = between(between(np.eye(3), rx(-78), 1.), rz(12 * S1(i / 11.)) @ rx(178), w); home, hR = A[i].seat("armR"), A[i].R["collarR"].copy(); v = R0 @ (S["handR"]["head"] - S["armR"]["head"] + V(0, -3, 0)); top = g - v; k = ease(i, 160, 171); q = ease(i, 61, 64); chain(A[i], "R", (home * (1 - q) + top * q) * (1 - k) + home * k, between(R0, hR @ rx(-6), k)); lay(A[i], 1.)
    return [("shake_off", a, A), ("shake_pull", b, B)]
def stool(S, T):
    """a place to sit that complains"""
    n = 210; u_, s_ = Actor(0, 0, 0), Actor(2, 9, 78); L = None
    SIT = dict(hip=(0, -20.5, 4), hipr=(4, 0, 0), trunk=(-16, 0, 0), head=(0, 0, 5), fl=(-6, 3, -15), fr=(5, 3, -17), wl=(-7, 21, -14), wr=(7, 21, -15), L=open_((.2, -.5, -.85), (0, -.85, .5)), R=R_((-.1, -.6, -.8), (-1, 0, 0)), flat=.6)
    def sit(i, k): k = dict(k); b = pulse(i, 96, 100, 128, 132); add(k, "hip", (0, 2.6 * b * abs(S1(i / 16.)) + 2.2 * bump(i, 66, 5) * S1(i / 5.), 0)); ha(i, k, 96, 132, .8); add(k, "fr", (0, 5 * pulse(i, 40, 48, 168, 176), -2 * pulse(i, 40, 48, 168, 176))); return k
    A = clip(S, {12: dict(hip=(0, -8, 2), trunk=(-30, 0, 0), head=(-10, 30, 4)), 24: SIT, 52: dict(head=(0, 24, 8)), 90: dict(head=(0, -24, 3)), 140: dict(head=(-34, 30, 4), wl=(-15, 27, -7), L=open_((-.2, -.9, -.3), (0, .3, -1))), 166: {**SIT, "head": (8, 0, 4)}, 176: dict(hip=(0, -8, -2), trunk=(-34, 0, 0)), 188: {**STAND}}, n, sit)
    for i, P in enumerate(A): hand(P, "L", P.H["handL"] + V(0, 2.2 * abs(S1(i / 12.)), 0), None, None, pulse(i, 142, 146, 160, 164))
    if S["footR"]["par"] == "shinR" and T is not None:                                 # T is here the legless one
        C0 = dict(N.CREST); flat = dict(sh=8.6, arch=4, jaw=20, head=(-6, 0, 4)); up = dict(sh=12.5, arch=8, jaw=14, head=(6, 0, -6))
        def groan(i, k): k = dict(k); t = pulse(i, 54, 60, 78, 80) + pulse(i, 104, 108, 128, 130); k["sh"] += t * .5 * S1(i / 3.); k["roll"] += t * 2 * S1(i / 4.); k["jaw"] += 6 * abs(S1(i / 14.)) * pulse(i, 30, 40, 170, 180); return k
        L = N.lkeys(T, {0: C0, 16: dict(head=(8, 20, 5)), 24: {**flat, "jaw": 34}, 30: flat, 50: dict(head=(-4, 30, 8)), 60: up, 76: up, 82: {**flat, "jaw": 30}, 100: dict(head=(-10, -20, 4)), 108: {**up, "sh": 11.5}, 128: {**up, "sh": 11.5}, 134: {**flat, "jaw": 6}, 150: dict(head=(-14, 0, -4)), 172: flat, 182: dict(sh=17, arch=14, head=(8, 50, 6), jaw=26, wl=(-12, 30, -12), L=open_((0, .9, -.3), (.3, .2, -.9))), 196: dict(wl=(-12, 30, -14)), n: {**C0, "wr": C0["wr"]}}, n + 1, groan)
        for i, P in enumerate(L): hand(P, "L", P.H["handL"] + V(0, 0, 4 * S1(i / 6.)), None, None, pulse(i, 182, 185, 196, 199))
    return [("stool_under", u_, L or A), ("stool_sit", s_, A)]
def lift(S, T):
    """what a head on legs is good for: a hat"""
    n = 220; a, b = Actor(0, 0, 0), Actor(0, -21, 180); G0 = V(0, 41, -19)
    def chuckle(i, k): k = dict(k); ha(i, k, 118, 156, .8); add(k, "head", (0, 0, 10 * pulse(i, 52, 58, 78, 84) * S1(i / 26.))); return k
    A = clip(S, {14: dict(wr=(6, 42, -18), wl=(-6, 42, -18), trunk=(-24, 0, 0), head=(-14, 0, 4)), 24: dict(trunk=(-22, 0, 0)), 42: dict(trunk=(-4, 0, 0), head=(0, 0, 5)), 86: dict(hip=(0, -1.6, 2), trunk=(4, 0, 0)), 104: dict(trunk=(-6, 0, 0), head=(-4, 0, 3)), 116: dict(wr=(14, 38, -4), wl=(-14, 38, -4), R=R_((-.9, -.3, .1), (-.2, .3, -1)), L=open_((.9, -.3, -.1), (.2, 0, 1))), 156: dict(wr=(14, 38, -4), wl=(-14, 38, -4)), 166: dict(wr=(8, 74, -8), wl=(-8, 74, -8), head=(0, 0, 3)), 188: dict(wr=(6, 42, -18), wl=(-6, 42, -18), trunk=(-22, 0, 0), R=STAND["R"], L=STAND["L"]), 198: dict(wl=(-3, 58, -20)), 206: {**STAND}}, n, chuckle)
    K = [(0, V(0, 0, 0)), (24, V(0, 0, 0)), (42, V(0, 15, 1)), (80, V(0, 16, 1)), (100, V(0, 50, -14)), (110, V(0, 38.5, -20.5)), (160, V(0, 38.5, -20.5)), (172, V(0, 47, -14)), (190, V(0, 0, 0)), (n, V(0, 0, 0))]; way = J.np.array([[np.interp(i, [t for t, _ in K], [v[c] for _, v in K]) for c in range(3)] for i in range(n + 1)]); H = []
    for i in range(n + 1):
        air = pulse(i, 24, 32, 182, 190); hat = pulse(i, 100, 110, 160, 172); f = i / 7.; kick = air * (1 - .35 * hat); d = way[i]; giddy = pulse(i, 190, 194, 210, 218)
        foot = lambda s, ph: V(s * (4.4 + 3.5 * hat), 3 + d[1] + kick * (7 + 6 * S1(f + ph)) - 1.5 * hat, d[2] + kick * 11 * S1(f + ph + .25) - 3 * hat)
        H.append(E.lpose(T, y=-3.5 + d[1], z=d[2], x=2.5 * giddy * S1(i / 14.), tip=(0, 0, 4 * air * S1(i / 9.) + 12 * giddy * S1(i / 14.)), head=(-2, 30 * giddy * S1(i / 10.), 0), jaw=4 + air * (18 + 14 * S1(i / 8.)), fr=tuple(foot(1, 0)), fl=tuple(foot(-1, .5)), tr=20 * kick, tl=20 * kick, grip=0.))
    sk = T["head"]["head"]
    for i, P in enumerate(A):
        g = pulse(i, 12, 20, 108, 112) + pulse(i, 160, 166, 190, 195)
        for s, h in ((1, "R"), (-1, "L")): hand(P, h, a.to(b.out(H[i].at("head", sk + V(-s * 6.6, 3.5, 0)))) + V(s * 1.5, -1.5, 3), R_((-.35, .75, -.55), (-.3, .4, .8)) if h == "R" else open_((.35, .75, -.55), (.9, -.2, .2)), (s * 1.4, -.5, .2), min(1, g))
        hand(P, "L", a.to(b.out(H[i].at("head", sk + V(0, 10.5 + 1.5 * abs(S1(i / 10.)), 0)))) + V(-1, 1.5, 4), open_((.1, -.2, -1), (0, -1, .2)), None, pulse(i, 194, 198, 206, 211))
    return [("lift_up", a, A), ("lift_head", b, H)]
def scare(S, T):
    """boo. He jumps out of his skin, if he had one: out of everything else"""
    n = 190; v, b = Actor(0, 0, 0), Actor(3, 27, 0)
    def nod(i, k): k = dict(k); add(k, "head", (-14 * (1 - ease(i, 40, 43)) + 2 * S1(i / 30.), 0, 0)); k["wr"] = tuple(np.array(k["wr"]) + np.array((0, 0, 7 * S1(i / 5.) * pulse(i, 146, 150, 172, 177)))); return k
    A = clip(S, {40: {}, 44: dict(hip=(0, 3, 0), fl=(-7, 8, -2), fr=(7, 8, 0), wl=(-20, 54, -4), wr=(20, 54, -4), head=(14, 0, 4), jaw=44, trunk=(6, 0, 0)), 47: dict(hip=(0, 1, 0)), 138: {**STAND}, 146: dict(head=(0, -58, 5), trunk=(-9, -24, 0), wr=(13, 52, -18), R=R_((-.1, .9, -.3), (-.6, .2, .8)), jaw=18), 172: dict(head=(0, -50, 5)), 182: {**STAND}}, n, nod)
    lie = E.heap(S); start, goal = A[46], A[136]; names = [m for m in E.ORDER if m in S.b]; pl, _, _ = E.pile(S, goal)
    for i in range(47, 137):
        P = J.Pose(S)
        if i < 104:
            for c, m in enumerate(names): s = 2.2 * ((c * 7) % 5) / 5; u = min(1., max(0., (i - 47 - s) / 13.)); q = start.H[m] * (1 - u) + lie.H[m] * u; q = q + V(0, 26 * u * (1 - u) * (1 + .4 * (c % 3)) - 6 * u * (1 - u), 0); rat = .35 * bump(i, 80, 5) * math.sin(i * 2.1 + c); P.H[m] = q + V(0, rat, 0); P.R[m] = between(start.R[m], lie.R[m], u) @ rz(200 * u * (1 - u) * (-1) ** c)
            E.rest_of(P, names)
        else: P = deepcopy(pl[min(len(pl) - 1, i - 106 if i > 106 else 0)])
        lay(P, 1.); A[i] = P
    def tip(i, k): k = dict(k); t = pulse(i, 4, 10, 30, 36); add(k, "hip", (0, 1.6 * t * abs(S1(i / 20.)), 0)); ha(i, k, 58, 122, 1.3); ha(i, k, 150, 176, .7); return k
    B = clip(S, {10: dict(wl=(-9, 50, -14), wr=(9, 50, -14), L=open_((.1, .3, -1), (0, -1, -.3)), R=R_((-.1, .3, -1), (-1, 0, 0)), trunk=(-22, 0, 0), head=(-4, 0, 4)), 34: dict(jaw=4), 41: dict(wl=(-15, 66, -12), wr=(15, 66, -12), jaw=46, hip=(0, -1, -5), trunk=(-16, 0, 0), L=open_((-.2, .9, -.4), (0, -.4, -.9)), R=R_((.2, .9, -.4), (-.9, .2, .2))), 54: dict(jaw=30), 66: dict(**POINT, wl=(-5, 40, -24), wr=(8, 40, -9), R=R_((-.9, 0, -.2), (0, .5, -1)), trunk=(-30, 0, 0), head=(-20, 0, 8)), 92: dict(trunk=(8, 0, 0), head=(16, 0, -6), wl=(-7, 42, -12)), 118: dict(trunk=(-26, 0, 0), head=(-12, 0, 5)), 134: dict(wl=(-11, 30, -8), L=STAND["L"], flat=0., point=0.), 176: {**STAND}}, n, tip)
    return [("scare_fall", v, A), ("scare_boo", b, B)]
SQUAT = dict(hip=(0, -21.5, 6), hipr=(-10, 0, 0), trunk=(-26, 0, 0), head=(-8, 0, 4), fl=(-8, 4, -5), fr=(8, 4, -4), tl=24, tr=24, knee=(0, 0, -1), wl=(-9, 21, -14), wr=(9, 21, -14), L=open_((.3, -.7, -.5), (.6, 0, -.3)), R=R_((-.3, -.7, -.5), (-.4, .2, -1)), out=(1.5, 0, .4))
def dice(S, T):
    """knucklebones, his own"""
    n = 220; a = Actor(0, 0, 0); R = 30.; w = [Actor(R * .98 * math.sin(math.radians(g)), -R + R * math.cos(math.radians(g)), g) for g in (180, 90, 270)]
    def th(i, k): k = dict(k); u = pulse(i, 24, 28, 52, 55); k["wr"] = tuple(np.array(k["wr"]) + np.array((0, 1.8 * u * S1(i / 5.), 0))); v = pulse(i, 98, 103, 150, 158); add(k, "hip", (0, 5 * v * abs(S1(i / 16.)), 0)); ha(i, k, 98, 156, 1.); return k
    A = clip(S, {16: SQUAT, 26: dict(wr=(11, 58, -6), R=R_((-.2, .8, -.3), (-.3, .2, 1)), head=(0, -22, 12)), 50: dict(head=(4, -26, 14)), 58: dict(wr=(4, 14, -26), R=R_((-.2, -.4, -.9), (-1, 0, .2)), head=(-24, 0, 4), trunk=(-36, 0, 0)), 70: dict(wr=(9, 18, -16), head=(-34, 0, 6)), 92: dict(head=(-38, 0, 2)), 102: {**SQUAT, "hip": (0, -12, 4), "trunk": (2, 0, 0), "wl": (-15, 64, -8), "wr": (15, 64, -8), "L": open_((-.2, .9, -.4), (0, -.4, -.9)), "R": R_((.2, .9, -.4), (-.9, .2, .2)), "jaw": 36, "head": (12, 0, 4)}, 150: dict(jaw=24), 168: SQUAT, 180: dict(wr=(2, 13, -25), head=(-30, 0, 4)), 192: SQUAT, 206: {**STAND}}, n, th)
    def wa(i, k): k = dict(k); u = pulse(i, 106, 112, 150, 158); add(k, "head", (0, 20 * u * S1(i / 12.), 0)); add(k, "trunk", (1.5 * S1(i / 40.), 0, 2 * S1(i / 52.))); return k
    B = clip(S, {16: SQUAT, 40: dict(head=(-4, 24, 4)), 58: dict(head=(-30, 0, 4), trunk=(-36, 0, 0), jaw=10), 92: dict(head=(-36, 0, 2), trunk=(-40, 0, 0), jaw=16), 100: dict(trunk=(-10, 0, 0), head=(10, 0, 4), jaw=34), 112: dict(wr=(2, 44, -13), R=R_((-.2, .8, .5), (-.9, 0, -.4)), trunk=(-34, 0, 0), head=(-34, 0, 3), jaw=6), 152: dict(head=(-30, 0, 3)), 168: SQUAT, 178: dict(wr=(3, 13, -25), head=(-34, 0, 8)), 192: SQUAT, 206: {**STAND}}, n, wa)
    for i, P in enumerate(B): hand(P, "R", face(P) + P.R["head"] @ V(2.5, -1.5, -3.6), None, (1.3, -.6, .3), pulse(i, 106, 112, 150, 158))
    return [("dice_throw", a, A), ("dice_watch", w[0], B), ("dice_watch", w[1], B), ("dice_watch", w[2], B)]
def scratch(S, T):
    """the itch of his superior"""
    n = 200; a, b = Actor(0, 0, 0), Actor(2, 27, 0)
    def bliss(i, k): k = dict(k); u = pulse(i, 58, 66, 160, 166); k["fr"] = tuple(np.array(k["fr"]) + np.array((1, 4.5 * u * abs(S1(i / 8.)), 0))); k["tr"] = 20 * u * abs(S1(i / 8.)); add(k, "trunk", (0, 3 * u * S1(i / 18.), 4 * u * S1(i / 36.))); add(k, "head", (4 * u * S1(i / 18.), 0, 9 * u * S1(i / 36.))); return k
    A = clip(S, {14: dict(wr=(13, 47, 8), R=R_((-.5, .4, .8), (-.2, .9, -.3)), head=(0, -36, 8)), 30: dict(wr=(13, 50, 10), head=(0, 36, 8)), 42: dict(head=(0, -60, 5), wr=(15, 46, 4), jaw=12), 52: {**STAND, "trunk": (-18, 0, 0)}, 66: dict(trunk=(-26, 0, 0), hip=(0, -4, -1), head=(16, 0, 6), jaw=22, wl=(-10, 24, -14), wr=(10, 24, -14)), 158: dict(head=(20, 0, 8)), 170: dict(trunk=(-4, 0, 0), head=(0, 0, 4), jaw=6), 178: dict(head=(0, -56, 4), wr=(16, 34, 14), R=R_((.3, -.3, .9), (0, 1, .3))), 186: dict(wr=(13, 28, 2))}, n, bliss)
    def srv(i, k): k = dict(k); u = pulse(i, 58, 64, 160, 164); add(k, "trunk", (1.5 * u * S1(i / 9.), 0, 0)); return k
    B = clip(S, {40: dict(head=(0, 0, 4)), 48: dict(head=(0, 30, 3), jaw=3), 58: dict(wr=(6, 52, -19), wl=(-6, 48, -19), R=R_((-.1, .4, -.9), (-1, 0, 0)), L=open_((.1, .3, -1), (0, -1, -.3)), flat=.5, trunk=(-16, 0, 0), head=(0, 26, 4)), 110: dict(head=(0, -30, 4)), 140: dict(head=(14, 0, 4), jaw=16), 160: dict(wr=(6, 48, -18), head=(0, 0, 4), jaw=5), 168: dict(wr=(10, 40, -14), wl=(-7, 52, -12), L=open_((.3, .5, -.8), (.2, -.7, -.5)), head=(-14, 0, 3)), 180: dict(head=(0, 30, 4), jaw=12), 190: {**STAND}}, n, srv)
    for i, P in enumerate(B):
        for s, h in ((1, "R"), (-1, "L")): q = b.to(a.out(A[i].at("chest", V(-s * 3.2 * 0 + s * 3.4, 50 + 4.2 * S1(i / 9., 0 if s > 0 else .5), 6.2)))); hand(P, h, q + V(0, 0, 6.5), None, (s * 1.3, -.6, .3), pulse(i, 56, 62, 160, 165))
    return [("scratch_boss", a, A), ("scratch_low", b, B)]
def smoke(S, T):
    """Marrow has always a light"""
    n = 220; a, b = Actor(0, 0, 0), Actor(0, -30, 180)
    def drag_(i, k): k = dict(k); add(k, "trunk", (5 * bump(i, 118, 8) + 5 * bump(i, 168, 8), 0, 0)); return k
    A = clip(S, {16: dict(wr=(5, 58, -14), R=R_((-.9, .1, -.1), (-.1, .1, -1)), head=(0, 0, 4), jaw=8), 30: dict(head=(6, 0, 12)), 48: dict(head=(-26, 0, 3), trunk=(-30, 0, 0), hip=(0, -5, -5)), 80: dict(head=(-26, 0, 3)), 92: dict(trunk=(-4, 0, 0), hip=(0, -2, 2), head=(4, 0, 4)), 118: dict(head=(16, 0, 6)), 128: dict(wr=(12, 46, -17), head=(20, 0, 4), jaw=24), 150: dict(head=(0, 0, 6), jaw=5), 162: dict(wr=(5, 58, -14)), 168: dict(head=(12, 0, 4)), 178: dict(wr=(12, 46, -17), jaw=22), 200: {**STAND}}, n, drag_)
    for i, P in enumerate(A): hand(P, "R", face(P) + P.R["head"] @ V(4.2, -4.3, -5.0), hold(P.R["head"] @ V(-.15, .1, -1), P.R["head"] @ V(-1, 0, .15)), (1.3, -.8, .2), pulse(i, 12, 18, 120, 126) + pulse(i, 156, 162, 170, 175))
    B = clip(S, {20: dict(wr=(13, 39, -2), wl=(-13, 39, -2), R=R_((-.9, -.3, .1), (-.2, .3, -1)), L=open_((.9, -.3, -.1), (.2, 0, 1)), head=(6, 0, 4)), 48: dict(head=(-30, 0, 4), trunk=(0, 0, 0)), 60: dict(head=(-10, 50, 4), jaw=12), 84: dict(head=(-30, 10, 3), jaw=4), 100: dict(head=(0, 0, 4)), 134: dict(head=(6, 40, 6), jaw=14), 146: dict(wr=(4, 54, -18), R=R_((-.9, .3, -.2), (0, .2, -1))), 154: dict(wr=(12, 54, -16)), 160: dict(wr=(4, 54, -18)), 172: dict(wr=(12, 30, -6)), 196: {**STAND}}, n)
    return [("smoke_low", a, A), ("smoke_hot", b, B)]
def whisper(S, T):
    """did you hear about the one with the arm"""
    n = 170; a, b = Actor(0, 0, -10), Actor(-22, -1, -52)
    def w1(i, k): k = dict(k); u = pulse(i, 20, 26, 72, 78); k["jaw"] += u * 6 * (1 + S1(i / 5.)); add(k, "head", (2 * u * S1(i / 11.), 3 * u * S1(i / 17.), 0)); ha(i, k, 84, 142, 1.1); return k
    def w2(i, k): k = dict(k); add(k, "head", (-3 * abs(S1(i / 16.)) * pulse(i, 26, 32, 70, 76), 0, 0)); ha(i, k, 78, 146, 1.3); return k
    A = clip(S, {10: dict(head=(0, -50, 4)), 20: dict(head=(0, 62, 8), trunk=(-12, 30, 12), hip=(-3, -3, 0), wr=(-3, 60, -14), R=R_((-.3, .9, -.1), (-.8, -.2, -.3))), 74: dict(head=(0, 60, 6)), 84: dict(trunk=(-6, 10, 0), hip=(0, -2.4, 0), wr=(10, 38, -12), R=STAND["R"], head=(4, 30, 4)), 110: dict(trunk=(-26, 10, 0)), 134: dict(trunk=(0, 0, 0), head=(12, 20, 4)), 152: {**STAND}}, n, w1)
    B = clip(S, {20: dict(head=(0, 8, 16), trunk=(-10, 0, -6)), 70: dict(head=(-4, 0, 14), jaw=4), 80: dict(head=(6, 0, 4), jaw=26), 94: dict(trunk=(-34, 0, 0), hip=(0, -6, 0), wl=(-8, 24, -13), wr=(8, 24, -13), head=(-16, 0, 4)), 116: dict(trunk=(8, 0, 0), hip=(0, -2, 0), head=(20, 0, -5)), 136: dict(trunk=(-20, 0, 0), head=(0, -30, 4)), 156: {**STAND}}, n, w2)
    for i, P in enumerate(B): hand(P, "R", P.H["shinR"] + V(2, 5 + 4 * abs(S1(i / 9.)), -2), None, (1.3, 0, .3), pulse(i, 90, 95, 106, 112))
    return [("whisper_a", a, A), ("whisper_b", b, B)]
def spin(S, T):
    """what else would he do with his skull"""
    n = 170; a = Actor(0, 0, 0)
    A = clip(S, {14: dict(wl=(-7, 63, -6), wr=(7, 63, -6)), 28: dict(wl=(-7, 52, -18), wr=(7, 52, -18)), 40: dict(wl=(-7, 54, -19), L=open_((.1, .96, -.2), (0, -.2, -1)), flat=1., point=1., wr=(13, 50, -16), trunk=(-3, 0, 0)), 52: dict(wr=(14, 34, -8)), 118: dict(wl=(-7, 54, -19)), 128: dict(wr=(6, 56, -19)), 136: dict(L=open_((.3, .5, -.8), (.9, .2, .2)), flat=.5, point=0.), 150: dict(wl=(-7, 63, -6), wr=(7, 63, -6)), 160: {**STAND}}, n, lambda i, k: {**k, "hip": tuple(np.array(k["hip"]) + np.array((1.2 * S1(i / 34.) * pulse(i, 44, 50, 114, 120), 0, 0)))})
    for i, P in enumerate(A):
        home, hR = P.H["head"].copy(), P.R["head"].copy(); o = ease(i, 16, 26) * (1 - ease(i, 138, 150)); f = pulse(i, 32, 42, 120, 128); tip = P.at("tip0", S["tip0"]["tail"]) if "tip0" in S.b and S["armL"]["par"] != "weapon" else home; out = V(0, 56, -19.5) * (1 - f) + (tip + V(1.0 * S1(i / 11.), .6, 1.0 * S1(i / 11., .25))) * f; up = V(0, 7 * math.sin(math.pi * o) if o < 1 else 0, 0); H = home * (1 - o) + out * o + up; turn_ = 0 if i < 40 else 31. * (i - 40) if i < 112 else 31. * 72 + 31 * (i - 112) * max(0, 1 - (i - 112) / 32.) if i < 128 else None
        last = 31. * 72 + 31 * 16 * .5; g = turn_ if turn_ is not None else last + (math.ceil(last / 360) * 360 - last) * ease(i, 128, 140); R = between(hR, ry(-g) @ rx(-J.BOW + 4) @ rz(6 * S1(i / 11.) * f), o) if o < 1 else ry(-g) @ rx(-J.BOW + 4) @ rz(6 * S1(i / 11.) * f)
        if o > 0: skull(P, H, R, 6 + 10 * f)
        for s, h in ((1, "R"), (-1, "L")): hand(P, h, H + R_0(s), None, (s * 1.4, -.5, .3), pulse(i, 12, 16, 34, 40) + pulse(i, 126, 132, 150, 155))
    return [("spin", a, A)]
R_0 = lambda s: V(s * 6.4, .5, 2.5)
def harp(S, T):
    """he plays a little tune on himself"""
    n = 130; a = Actor(0, 0, 0); A = clip(S, {14: dict(wr=(8, 46, -14), head=(-22, 0, 8), jaw=6), 100: dict(head=(-20, 0, -4)), 108: dict(wr=(14, 52, -16), R=R_((.3, .6, -.7), (-.6, .6, .2)), head=(4, 0, 8), jaw=20), 120: {**STAND}}, n, lambda i, k: {**k, "head": tuple(np.array(k["head"]) + np.array((0, 0, 7 * S1(i / 24.) * pulse(i, 20, 26, 96, 102))))})
    for i, P in enumerate(A):
        u = pulse(i, 14, 20, 98, 104); x = (i - 20) % 24; y = 54 - 12 * min(1, x / 15.) if x < 18 else 42 + 12 * (x - 18) / 6.; hand(P, "R", P.at("chest", V(-2.6, y, -7.5 - (2.5 if x >= 18 else 0))) + V(4.5, -1.5, -1.5), R_((-.85, .35, .35), (-.2, .7, -.6)), (1.3, -.6, .2), u)
    return [("harp", a, A)]
def greet(S, T):
    """who bows to whom"""
    n = 80; a, b = Actor(0, 0, 0), Actor(0, -34, 180)
    A = clip(S, {16: dict(trunk=(6, 0, 0), head=(4, 0, 4)), 30: dict(hip=(0, -3, 7), hipr=(-24, 0, 0), trunk=(-52, 0, 0), head=(-60, 0, 0), wr=(-1, 36, -14), R=R_((-.8, .2, .4), (0, 1, .1)), wl=(-20, 44, 4)), 52: dict(head=(-56, 0, 0)), 66: {**STAND}}, n); B = clip(S, {18: dict(head=(14, 0, 4)), 36: dict(head=(16, 20, 8), wr=(13, 52, -15), R=R_((.2, .8, -.5), (-.9, .1, -.2))), 44: dict(wr=(18, 54, -12)), 52: dict(wr=(13, 52, -15)), 66: {**STAND}}, n)
    return [("greet_low", a, A), ("greet_high", b, B)]
def football(S, T):
    """the head on legs has made itself round. That was a mistake"""
    n = 250; a, b, h = Actor(0, 0, 0), Actor(0, -86, 180), Actor(0, -43, 0); KICK = [(34, 0), (66, 1), (98, 0), (130, 1), (162, 0)]; C0 = T["head"]["head"] + V(0, 5, -2) - T["pelvis"]["head"]
    def boot(who):
        K = {}
        for t, w in KICK:
            if w == who: K.update({t - 9: dict(fr=(4.6, 9, 13), tr=35, trunk=(-4, 8, 0), head=(-20, 0, 4)), t: dict(fr=(4.0, 6, -16), tr=-10, trunk=(-12, -10, 0), jaw=14), t + 5: dict(fr=(4.0, 17, -22), tr=-25, trunk=(4, -10, 0), wl=(-16, 40, -10), wr=(16, 38, 2)), t + 15: dict(fr=(4.6, 3, 1), tr=0, trunk=(-9, 0, 0), wl=(-12, 30, -6), wr=(12, 30, -6), jaw=6)})
        return K
    A = clip(S, {12: dict(head=(-26, 0, 4)), **boot(0), 186: dict(wl=(-14, 62, -6), wr=(14, 62, -6), jaw=26, head=(8, 0, 4)), 214: dict(wl=(-9, 30, -13), wr=(9, 30, -13), trunk=(-26, 0, 0)), 236: {**STAND}}, n, lambda i, k: ha(i, dict(k), 196, 236, 1.2))
    def ow(i, k): k = dict(k); u = pulse(i, 200, 203, 230, 236); add(k, "hip", (0, 3.2 * u * abs(S1(i / 11.)), 0)); return k
    B = clip(S, {12: dict(head=(-20, 0, 4)), **boot(1), 176: dict(head=(-36, 0, 4)), 196: dict(head=(-40, 0, 4), jaw=4), 201: dict(fr=(3, 22, -13), tr=10, hip=(-1.5, -3, 1), trunk=(-34, 0, 0), wr=(7, 24, -14), wl=(-2, 22, -15), head=(6, 0, 6), jaw=42), 228: dict(fr=(3, 22, -13), jaw=30), 238: {**STAND}}, n, ow)
    far = [(0, V(0, 46, 0)), (14, V(0, 46, 0)), (22, V(4, 7.5, 22)), (34, V(4, 7.5, 25)), (60, V(-3, 7.5, -25)), (66, V(-4, 7.5, -25)), (92, V(3, 7.5, 25)), (98, V(4, 7.5, 25)), (124, V(-3, 7.5, -25)), (130, V(-4, 7.5, -25)), (156, V(3, 7.5, 25)), (162, V(4, 7.5, 25)), (182, V(-2, 7.5, -13)), (192, V(-2, 43, -13)), (199, V(-2, 24, -22)), (206, V(-2, 43, -12)), (n - 8, V(0, 46, 0)), (n, V(0, 46, 0))]; H, ang, last = [], 0., None
    for i in range(n + 1):
        j = max(x for x in range(len(far)) if far[x][0] <= i); (t0, p0), (t1, p1) = far[j], far[min(j + 1, len(far) - 1)]; u = 0 if t1 == t0 else (i - t0) / (t1 - t0); rolling = 34 <= i <= 182 and abs(p1[2] - p0[2]) > 20; u = 1 - (1 - u) ** 1.6 if rolling else u * u * (3 - 2 * u); W = p0 * (1 - u) + p1 * u + V(0, 9 * abs(math.sin(math.pi * u * 2)) * (1 - u) if rolling else 0, 0); g = pulse(i, 14, 21, 182, 189)
        if last is not None and g > .5: ang += math.degrees((W[2] - last[2]) / 7.)
        last = W; end = round(ang / 360) * 360; an = ang if i < 182 else ang + (end - ang) * ease(i, 182, 190); bite = bump(i, 199, 3); R = rx(an) @ rx(-38 * bite); w_ = pulse(i, 192, 196, n - 14, n - 8) * (1 - bite); o = W - R @ C0 - T["pelvis"]["head"]; dizzy = 10 * w_ * S1(i / 15.); cheek = lambda s: W + R @ V(s * 8.0, -2.5, -1.0); step = lambda s, ph: V(s * 4.4 + W[0], 3 + 3.5 * w_ * max(0, S1(i / 10. + ph)), W[2])
        H.append(E.lpose(T, x=o[0], y=o[1], z=o[2], tip=(an - 38 * bite, 0, 0), head=(0, 0, dizzy), jaw=5 + 20 * bump(i, 195, 3) + 14 * g * abs(S1(i / 9.)), fr=tuple(step(1, 0) * (1 - g) + cheek(1) * g), fl=tuple(step(-1, .5) * (1 - g) + cheek(-1) * g), grip=g, pole=None if g < .02 else (.3 + g, -.2 * g, -1 + .4 * g)))
    return [("foot_a", a, A), ("foot_b", b, B), ("foot_ball", h, H)]
def swap(S, T):
    """let me see how I look from over there"""
    n = 230; a, b = Actor(0, 0, 0), Actor(0, -35, 180); TAKE = dict(wl=(-7, 63, -6), wr=(7, 63, -6)); MID = dict(wl=(-7, 54, -17), wr=(7, 54, -17))
    K = {14: TAKE, 30: MID, 46: TAKE, 58: dict(wl=(-13, 38, -10), wr=(13, 38, -10)), 74: dict(head=(-44, 0, 4)), 92: dict(head=(0, 0, 14), wr=(5, 48, -15)), 108: dict(head=(0, 0, -10), jaw=20), 136: dict(wl=(-9, 30, -12), wr=(9, 30, -12), head=(0, 0, 4), trunk=(-20, 0, 0)), 152: {**TAKE, "trunk": (-9, 0, 0), "jaw": 5}, 168: MID, 184: TAKE, 200: {**STAND}}
    A, B = clip(S, K, n, lambda i, k: ha(i, dict(k), 108, 142, 1.1)), clip(S, {**K, 74: dict(head=(0, 40, 4)), 84: dict(head=(0, -40, 4)), 92: dict(head=(-40, 0, 4))}, n, lambda i, k: ha(i, dict(k), 110, 144, 1.1)); out = {}
    for me, he, P, Q, nm, sx in ((a, b, A, B, "a", 3.5), (b, a, B, A, "b", 3.5)):
        for i in range(n + 1):
            go = ease(i, 15, 45) * (1 - ease(i, 153, 183)); own, oR = P[i].H["head"].copy(), P[i].R["head"].copy(); there, tR = me.to(he.out(Q[i].H["neck"] * 0 + Q[i].at("neck", S["neck"]["tail"]))), me.U.T @ he.U @ (Q[i].R["chest"] @ rx(-J.BOW) if True else 0)
            H = own * (1 - go) + there * go + V(sx * math.sin(math.pi * go), 5 * math.sin(math.pi * go) ** .7, 0); R = between(oR, tR @ rx(8), go) if go not in (0., 1.) or True else tR; out[(nm, i)] = (H, R, go)
    for me, he, P, nm, ot in ((a, b, A, "a", "b"), (b, a, B, "b", "a")):
        for i, p in enumerate(P):
            H, R, go = out[(nm, i)]; H2 = me.to(he.out(out[(ot, i)][0])); tgt = H if go < .5 else H2; u = pulse(i, 11, 16, 44, 50) + pulse(i, 148, 154, 182, 188)
            for s, h in ((1, "R"), (-1, "L")): hand(p, h, tgt + V(s * 6.2, .5, 2.0), None, (s * 1.4, -.5, .3), min(1, u))
            if go > .002: skull(p, H, R, 6 + 12 * pulse(i, 108, 114, 136, 142) * (1 + S1(i / 4.)) * .6)
    return [("swap_a", a, A), ("swap_b", b, B)]
def conga(S, T):
    """one, two, three, and"""
    n = 240; gap = 27.; w = [Actor(0, gap * i, 0) for i in range(4)]
    def groove(lead):
        def f(i, k):
            k = dict(k); u = pulse(i, 18, 28, 212, 222); t = i / 20.; add(k, "hip", (3.6 * u * S1(t), u * (-3 + 1.6 * abs(S1(t))), 0)); add(k, "hipr", (0, 0, -9 * u * S1(t))); add(k, "trunk", (0, 5 * u * S1(t), 12 * u * S1(t, -.05))); add(k, "head", (0, 0, -7 * u * S1(t, -.1))); k["jaw"] += u * (7 + 7 * S1(i / 10.)); x = i % 80
            for s, m, q in ((1, "fr", 60), (-1, "fl", 20)): z = bump(x, q, 4.5) * u; add(k, m, (s * 15 * z, 11 * z + 2.2 * u * max(0, s * S1(t)) * (1 - z), 0))
            if lead: e = S1(i / 10.) * u; k["wr"] = tuple(np.array(k["wr"]) + np.array((0, 3 * e, 3 * e))); k["wl"] = tuple(np.array(k["wl"]) + np.array((0, -3 * e, -3 * e)))
            return k
        return f
    A = clip(S, {20: dict(wr=(13, 42, -12), wl=(-13, 42, -12), R=R_((-.2, .3, -1), (-.9, .2, .2)), L=open_((.2, .3, -1), (.9, -.2, 0)), head=(4, 0, 4)), 214: {}, 230: {**STAND}}, n, groove(True)); B = clip(S, {20: dict(wr=(8, 58, -22), wl=(-8, 58, -22), R=R_((-.05, -.3, -1), (-1, 0, 0)), L=open_((.05, -.3, -1), (0, -1, .3)), flat=.6, head=(4, 0, 4)), 214: {}, 230: {**STAND}}, n, groove(False))
    for i, P in enumerate(B):
        for s, h in ((1, "R"), (-1, "L")): hand(P, h, A[i].at("arm" + h, S["arm" + h]["head"]) + V(-s * 1.5, 2.4, 4.5 - gap), None, (s * 1.4, -.5, .3), pulse(i, 16, 24, 212, 220))
    return [("conga_lead", w[0], A)] + [("conga_tail", w[i], B) for i in (1, 2, 3)]
def tug(S, T):
    """he will not let go"""
    n = 210; a, l = Actor(0, 0, 0), Actor(5, -31, 180)
    def leg(i, k): k = dict(k); u = pulse(i, 44, 50, 74, 80); add(k, "fr", (3.5 * u * S1(i / 7.), 7 * u + 1.5 * u * S1(i / 5.), -4 * u)); add(k, "hip", (-2.5 * u, 0, 1.5 * u)); add(k, "trunk", (3 * u * S1(i / 7.), 0, 0)); d = pulse(i, 104, 112, 138, 146); add(k, "fr", (0, 2.5 * d * max(0, S1((i - 104) / 17.)), 4.0 * d * S1((i - 104) / 17., -.25))); add(k, "trunk", (-5 * d, 0, 0)); return k
    A = clip(S, {22: dict(head=(0, 0, 4)), 30: dict(head=(-46, -12, 4), trunk=(-16, -6, 0)), 46: dict(jaw=18, wl=(-18, 46, -6), wr=(18, 44, -2), head=(-40, -12, 4)), 78: dict(jaw=6, wl=(-12, 32, -6), wr=(13, 38, -3), R=R_((-.9, -.3, .1), (-.2, .3, -1))), 96: dict(head=(10, 30, 8), trunk=(-6, 0, 0)), 110: dict(head=(0, 0, 4)), 146: dict(head=(-46, -12, 4), trunk=(-20, -6, 0)), 156: dict(wr=(13, 58, -4), trunk=(-12, 0, 0), R=STAND["R"]), 162: dict(hip=(0, -12, 2), trunk=(-52, -6, 0), wr=(7, 23, -25), jaw=14), 172: dict(hip=(0, -2.4, 0), trunk=(-9, 0, 0), wr=(12, 34, -8), head=(-36, -12, 4), jaw=5), 190: {**STAND}}, n, leg)
    if T is None or "footR" in T.b: return [("tug_leg", a, A), ("tug_low", l, A)]
    C0 = dict(N.CREST); HUG = dict(sh=13, arch=6, pz=8, head=(-4, 40, 12), wl=(-4, 6, -22), wr=(6, 9, -24), jaw=6)
    def drg(i, k): k = dict(k); u = pulse(i, 44, 50, 74, 80); k["px"] += -3.5 * u * S1(i / 7.); k["sh"] += 3 * u; k["roll"] += 9 * u * S1(i / 7., .1); add(k, "head", (0, 8 * u * S1(i / 7.), 0)); k["jaw"] += 14 * u; return k
    L = N.lkeys(T, {0: C0, 20: HUG, 44: HUG, 82: HUG, 100: {**HUG, "head": (4, 30, 20)}, 150: HUG, 161: {**HUG, "head": (10, 0, 4), "jaw": 10}, 163: dict(sh=8.6, arch=3, head=(-16, 0, -6), jaw=34, wl=(-10, 2.4, -19), wr=C0["wr"]), 176: dict(jaw=10, wl=(-4, 17, -15), L=open_((.3, .5, .7), (.8, -.2, -.3)), sh=10.5), 192: dict(wl=(-4, 17, -15)), n: C0}, n + 1, drg)
    for i, P in enumerate(L):
        f = l.to(a.out(A[i].H["footR"])); u = pulse(i, 14, 21, 160, 164); hand(P, "L", f + V(-1.5, 4, 2.5), None, (-1.3, .6, .4), u); hand(P, "R", f + V(4, 8.5, 1), None, (1.3, .6, .4), u); hand(P, "L", P.H["handL"] + V(1.5 * S1(i / 8.), 0, 1.2 * S1(i / 8., .25)), None, None, pulse(i, 176, 180, 190, 196)); P.turn("weapon"); lay(P, pulse(i, 0, 14, n - 9, n), (17, 2.2, -4))
    return [("tug_leg", a, A), ("tug_low", l, L)]
ACTS = {r: 30 + i for i, r in enumerate(("circle_hi", "circle_lo", "xylo_victim", "xylo_arms", "xylo_legs", "xylo_play", "nose_pick", "nose_eye", "shake_off", "shake_pull", "stool_under", "stool_sit", "lift_up", "lift_head", "scare_fall", "scare_boo", "dice_throw", "dice_watch", "scratch_boss", "scratch_low", "smoke_low", "smoke_hot", "whisper_a", "whisper_b", "spin", "harp", "greet_low", "greet_high", "foot_a", "foot_b", "foot_ball", "swap_a", "swap_b", "conga_lead", "conga_tail", "tug_leg", "tug_low"))}
WHO = {**{r: "w" for r in ACTS}, **{r: "wa" for r in ("circle_hi", "xylo_victim", "nose_eye", "shake_pull", "stool_sit", "scare_fall", "scare_boo", "dice_throw", "dice_watch", "smoke_hot", "whisper_a", "whisper_b", "harp", "greet_low", "greet_high", "smoke_low")}, "foot_a": "wa", "foot_b": "wa", "conga_lead": "wa", "tug_leg": "wa", "stool_under": "l", "tug_low": "l", "lift_head": "h", "foot_ball": "h"}
SCENES = (circle, xylo, nose, shake, stool, lift, scare, dice, scratch, smoke, whisper, spin, harp, greet, football, swap, conga, tug)
def body(kind):
    """a finished body, kept in the temporary folder for a day of work: making one takes minutes"""
    import os, pickle, tempfile, time; f = os.path.join(tempfile.gettempdir(), f"bones_{kind}.pickle")
    if os.path.exists(f) and time.time() - os.path.getmtime(f) < 86400 and os.path.getmtime(f) > os.path.getmtime(J.__file__): S, Q = pickle.load(open(f, "rb"))
    else:
        import cousins as C; S, B = J.build() if kind == "jawbone" else E.build_legs() if kind == "legs" else C.build(kind); Q = [(q.o, q.eu, q.ev, q.bone, q.tex, q.n, q.res, q.two) for q in B.quads]; pickle.dump((S, Q), open(f, "wb"))
    B = J.Body()
    for t in Q: q = type("Q", (), {})(); q.o, q.eu, q.ev, q.bone, q.tex, q.n, q.res, q.two = t; B.quads.append(q)
    return S, B
def write():
    """out/gang/<w|a|l|h>.json: {role: clip}, and where everybody stands"""
    import json, bedrock, cousins as C
    O = J.HERE / "out" / "gang"; O.mkdir(parents=True, exist_ok=True); out = {k: {} for k in "walh"}; data = []
    M.KIND = "jaw"; M.PTS = N.JAWPTS; W, H, L, A = (body(k)[0] for k in ("jawbone", "legs", "legless", "spare_arm"))
    for letter, S in (("w", W), ("a", A)):
        M.KIND = "jaw" if letter == "w" else "arm"
        for f in SCENES:
            R = f(S, L if f in (stool, tug) else H)
            if letter == "w": data.append(dict(id=f.__name__, n=max(len(P) for _, _, P in R) - 1, roles=[dict(act=ACTS[r], who=WHO[r], x=round(a.at[0] * M.SCALE / 16, 3), z=round(a.at[1] * M.SCALE / 16, 3), yaw=a.at[2], name=r) for r, a, _ in R])); print(data[-1]["id"], data[-1]["n"])
            for r, a, P in R:
                k = WHO[r][0] if WHO[r] in "lh" else letter
                if k in WHO[r] and r not in out[k]: out[k][r] = bedrock.animation(P[0].S, P, (len(P) - 1) / FPS, False)
        if letter == "w": worm = [list(x) for x in WORM]
    for k, v in out.items(): (O / f"{k}.json").write_text(json.dumps(v, separators=(",", ":")))
    (O / "data.json").write_text(json.dumps(dict(scenes=data, worm=worm, tune=[[t, b] for t, _, b in TUNE]), separators=(",", ":"))); print({k: (len(v), len(json.dumps(v)) // 1024) for k, v in out.items()})
LOOK = dict(circle=((10, 20, 29, 42, 56, 72, 82, 87, 91, 96, 102, 109, 116, 124), (134, 142, 150, 160, 168, 176, 180, 183, 188, 196, 206, 216, 230, 250)), xylo=((8, 14, 20, 30, 44, 50, 57), (100, 140, 196, 205, 210, 224, 240)), nose=((12, 24, 40, 56, 66, 78, 86, 96), (104, 109, 120, 133, 146, 156, 170, 196)),
    shake=((16, 30, 44, 58, 63, 70, 82, 98), (106, 120, 136, 150, 160, 168, 175, 200)), stool=((10, 18, 24, 40, 60, 74), (82, 100, 116, 146, 176, 190)), lift=((12, 22, 32, 42, 60, 84, 98, 110), (124, 140, 160, 170, 182, 192, 200, 215)), scare=((20, 38, 42, 46, 50, 56, 62, 75), (95, 108, 114, 122, 130, 136, 150, 165)),
    dice=((16, 30, 50, 58), (80, 100, 125, 150)), scratch=((14, 30, 42, 52, 62, 72, 90), (110, 140, 160, 170, 178, 186, 196)), smoke=((16, 30, 50, 70, 92, 110), (120, 130, 146, 154, 170, 182)), whisper=((10, 22, 44, 70, 84, 94), (100, 110, 120, 136, 150, 165)), spin=((10, 16, 22, 30, 42, 52, 64), (80, 100, 116, 126, 134, 144, 154)), harp=((14, 22, 32, 40, 50, 100, 110),), greet=((10, 20, 30, 42, 52, 66),), football=((10, 20, 28, 34, 40, 50), (66, 98, 150, 182, 192, 200)), swap=((14, 24, 31, 38, 46, 60, 74), (92, 120, 146, 160, 168, 178, 200)), conga=((14, 30, 40, 50, 60, 70),), tug=((12, 24, 34, 50, 56, 62, 80), (98, 112, 130, 156, 163, 170, 186)))
VIEW = dict(circle=(205, 0), xylo=(70, 10), nose=(290, -14), shake=(285, 0), stool=(215, 0), lift=(290, 0), scare=(230, 0), dice=(215, 0), scratch=(250, 0), smoke=(285, 0), greet=(285, 0), football=(280, 0), swap=(285, 0), conga=(245, 0), tug=(250, 0))
if __name__ == "__main__" and sys.argv[1:] == ["write"]: write()
elif __name__ == "__main__":
    import cousins as C, ribs
    from mesh import scene as draw; from PIL import Image
    SF = {}; M.KIND = "jaw"; M.PTS = N.JAWPTS; S, B = body("jawbone"); BODY = dict(w=(S, B)); T = None
    want = sys.argv[1:] or list(LOOK)
    if {"lift", "football"} & set(want): T = BODY["h"] = body("legs")
    if {"stool", "tug"} & set(want): BODY["l"] = body("legless")
    fl = lambda x, z: np.stack([86 + 8 * ((np.floor(x / 16) + np.floor(z / 16)) % 2)] * 3, -1)
    for w in want:
        R = globals()[w](S, BODY["l"][0] if w in ("stool", "tug") else T and T[0]); yaw, zc = VIEW.get(w, (205, 0)); rows = []
        for row in LOOK[w]:
            pics = []
            for i in row:
                X = []
                for role, a, P in R:
                    k = "h" if role in ("lift_head", "foot_ball") else "l" if role in ("stool_under", "tug_low") else "w"; q = [x for x in ribs.shown(BODY[k][1].quads, 3 if role in ("xylo_play", "smoke_low") else 0, "jawbone") if not (k == "h" and x.bone[:3] == "eye")]; X.append((q, {n: (a.U @ r, a.U @ t + a.p) for n, (r, t) in P[min(i, len(P) - 1)].bones().items()}))
                wide = 260 if len(row) > 10 else 430 if w in ("xylo", "dice", "football", "conga") else 330; pics.append(draw(X[0][0], X[0][1], yaw, 9, 3.3 if len(row) > 10 else 2.9 if w in ("xylo", "dice", "football", "conga") else 3.6, wide, 330, (V(0, 0, 0) + sum(a.p for _, a, _ in R) / len(R)) * (1, 0, 1) + V(0, 34, 0), fl, 2, (96, 98, 98), X[1:], fog=(120, 60)))
            rows.append(np.concatenate(pics, 1))
        m = max(r.shape[1] for r in rows); Image.fromarray(np.concatenate([np.pad(r, ((0, 0), (0, m - r.shape[1]), (0, 0))) for r in rows], 0)).save(f"/tmp/gang_{w}.png"); print(w, {r: len(P) - 1 for r, _, P in R}, "missed", {r: round(max(max(p.miss.values(), default=0) for p in P), 1) for r, _, P in R})
