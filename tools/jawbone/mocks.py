"""More mockery, his orders (2027-01-01).
    dance    he points, laughs, and then weaves his hips with the weapon held in front of them; the hand is fixed to the pelvis (`on`), so it goes wherever the hips go. With ribs in his fists: d_dance, hands on his chest
    moon     he turns his back on you, bends over and bobs in the knees
    mock     the Spare Arm only: he does push-ups on the one arm he has, wants to point at you with it, hangs in the air for a moment, sees what he has done, falls flat, gets up and is ashamed
    python3 mocks.py [kinds]     /tmp/mocks_<kind>.png"""
import math, sys
from copy import deepcopy
import numpy as np
import jawbone as J, jawmoves as M
from ik import rx, ry, rz, between, V, unit
from jawmoves import hold, open_, scrape, S1, sm_, FPS
DANCE, MOON, BEAT, FALL = 160, 160, 20, 148          # ticks; BEAT: one sway to the right and back; FALL: the spare arm stops hanging there
def laugh(i, a, b): return float(sm_(i, a, a + 5) * (1 - sm_(i, b - 5, b)))
def on(P, bone, p, n, d, t, pole):
    """a hand on a place of his own body, held there however that moves"""
    s = 1 if n == "R" else -1; R = P.R[bone]; w = P.at(bone, V(*p)); P.limb(("arm" + n, "fore" + n), w, R @ V(*pole)); P.world("hand" + n, R @ hold(d, t))
def hang(P):
    for n in P.S.names():
        if n in ("weapon", "dagR", "dagL") or n in ("armL", "foreL", "handL") and P.S["armL"]["par"] == "weapon" or n[:-1] in ("claw", "tip") and P.S["armL"]["par"] == "weapon": P.turn(n)
def fist(P, u=1.):
    for i in range(4): P.turn(f"claw{i}", rz(8 + 64 * u)); P.turn(f"tip{i}", rz(20 + 60 * u))
def mixed(A, B, u):
    """between two poses, limb by limb"""
    if u < .001: return A
    if u > .999: return B
    [(A.need(n), B.need(n)) for n in A.S.names()]; P = deepcopy(A)
    for n in P.S.names():
        par = P.S[n]["par"]; loc = lambda Q: Q.R[par].T @ Q.R[n] if par else Q.R[n]
        if par: P.H[n] = P.seat(n); P.R[n] = P.R[par] @ between(loc(A), loc(B), u)
        else: P.H[n] = A.H[n] * (1 - u) + B.H[n] * u; P.R[n] = between(A.R[n], B.R[n], u)
    return P
def turned(poses, f):
    for i, p in enumerate(poses):
        U = ry(f(i))
        for n in p.H: p.H[n] = U @ p.H[n]; p.R[n] = U @ p.R[n]
    return poses
ON = lambda i: float(sm_(i, 34, 44) * (1 - sm_(i, 142, 154)))                            # the dance proper
ROUND = lambda i: 180. * float(sm_(i, 20, 34)) + 180. * float(sm_(i, 134, 148))
BENT = lambda i: float(sm_(i, 32, 41) * (1 - sm_(i, 126, 136)))
def walker(S, two_hands):
    T = M.TOOLS; arm = M.KIND == "arm"
    def sway(i, k):
        a, u = ON(i), i / BEAT; l = laugh(i, 5, 36); c = S1(i / 4.); k = dict(k); w, v = S1(u), S1(u, -.06)
        k["hip"] = tuple(np.array(k["hip"]) * (1 - a) + a * np.array((5.2 * w, -6.5 + 1.4 * math.cos(4 * math.pi * u), -1.5))); k["hipr"] = tuple(np.array(k["hipr"]) * (1 - a) + a * np.array((4, -7 * v, -13 * w))); k["trunk"] = tuple(np.array(k["trunk"]) * (1 - a) + a * np.array((-3, 6 * v, 20 * v)) + l * np.array((3 * c, 0, 1.2 * c)))
        k["head"] = tuple(np.array(k["head"]) + np.array((2.5 * l * c + 5 * a, 0, -9 * S1(u, -.14) * a))); k["jaw"] = max(0, k["jaw"] + 10 * l * c + a * (12 + 7 * c)); k["fl"], k["fr"] = tuple(np.array(k["fl"]) * (1 - a) + a * np.array((-6.5, 3, -2))), tuple(np.array(k["fr"]) * (1 - a) + a * np.array((6.5, 3, -2))); k["tl"], k["tr"] = a * 16 * max(0, w), a * 16 * max(0, -w); return k
    point = {7: T["LOOKAT"], 18: T["BENT"], 27: T["THROWN"], 35: {**T["LOOKAT"], "jaw": 16}}
    up = {} if arm else dict(wl=(-8, 52, -27), L=open_((.12, -.02, -1), (.2, -1, 0)), flat=1., point=1.)
    dance = M.keys(S, {0: {}, **point, 90: up, 96: {} if arm else dict(wl=(-10.5, 68, 3), L=open_((.9, .1, .3), (.2, -.2, 1)), flat=1., point=0.), 140: {}, DANCE: {**M.REST}}, DANCE, sway)
    for i, p in enumerate(dance):
        a = ON(i)
        if a > 0: q = deepcopy(p); on(q, "pelvis", (1.4, 36.0, -8.6), "R", (-.04, .42, -.9), (0, -.9, -.42), (1.3, .15, .7)); hang(q); dance[i] = mixed(p, q, a); hang(dance[i])
    def low(i, k):
        b, u = BENT(i), i / 14.; l = laugh(i, 4, 20) + .8 * b; c = S1(i / 4.); k = dict(k); bob = .5 - .5 * math.cos(2 * math.pi * u); t1, t2 = math.sin(math.pi * sm_(i, 20, 27)) + math.sin(math.pi * sm_(i, 134, 141)), math.sin(math.pi * sm_(i, 27, 34)) + math.sin(math.pi * sm_(i, 141, 148))
        k["hip"] = tuple(np.array(k["hip"]) * (1 - b) + b * np.array((2.4 * S1(u / 2), -5.0 - 7.5 * bob, 8.5))); k["hipr"] = tuple(np.array(k["hipr"]) * (1 - b) + b * np.array((-52, 0, 5 * S1(u / 2)))); k["trunk"] = tuple(np.array(k["trunk"]) * (1 - b) + b * np.array((-22, -12, 0))); k["head"] = tuple(np.array(k["head"]) * (1 - b) + b * np.array((-28, -112, 14 + 5 * c))); k["jaw"] = max(0, k["jaw"] + l * (9 + 9 * c))
        k["fl"], k["fr"] = tuple(np.array(k["fl"]) * (1 - b) + b * np.array((-6.5, 3, 0)) + np.array((0, 4 * t1, 0))), tuple(np.array(k["fr"]) * (1 - b) + b * np.array((6.5, 3, 0)) + np.array((0, 4 * t2, 0))); return k
    moon = M.keys(S, {0: {}, 6: T["LOOKAT"], 13: {**T["BENT"], "jaw": 18}, 20: {**M.REST}, MOON: {**M.REST}}, MOON, low)
    for i, p in enumerate(moon):
        b = BENT(i)
        if b > 0:
            q = deepcopy(p); kn = lambda n: q.H["shin" + n] + V(0, 2.4, -2.0)
            q.limb(("armR", "foreR"), kn("R") + V(2.2, 1.5, 0), V(1.3, .1, .4)); q.world("handR", hold((.75, -.15, .65), (.1, -1, -.15)))
            if not arm:
                sl = sum(math.exp(-((i - t) / 2.2) ** 2) for t in (68, 75, 110, 117)); q.limb(("armL", "foreL"), (kn("L") + V(-1.5, 1.5, 0)) * (1 - sl) + q.at("pelvis", V(-6.5, 35.5, 6.0)) * sl, V(-1.3, .3, .5)); q.world("handL", between(open_((.1, -.5, -1), (0, -1, .3)), q.R["pelvis"] @ open_((.2, -.6, .8), (1, 0, -.3)), sl))
                [(q.turn(f"claw{c}", rz(8)), q.turn(f"tip{c}", rz(18))) for c in range(4)]
            hang(q); moon[i] = mixed(p, q, b); hang(moon[i])
    return dict(dance=(dance, DANCE / FPS, True), moon=(turned(moon, ROUND), MOON / FPS, True))
def crawler(S):
    import cousinmoves as N
    LOOK = dict(wr=(10.5, 9.5, -15), R=scrape((10.5, 9.5, -15), 196), L=open_((.12, 0, -1), (.2, -1, 0)), point=1., flat=1., poll=(-1.2, -.3, .4), sh=22, arch=20, pz=9, yaw=14, head=(4, 0, 14), jaw=18, wl=(-7, 30, -32)); SIT = dict(ph=6.5, sh=26, arch=4, pz=5, yaw=0, bow=J.BOW + 2, head=(0, 0, 6), wl=(-13, 2.2, 1), L=open_((-.4, -.1, -1), (0, -1, .1)), point=0., flat=1., poll=(-1, .2, .8), polr=(1.4, .2, .6), st=(96, 96), wr=(9, 15, -12), R=hold((.1, .1, -1), (0, -1, -.1)))
    def sway(i, k): a, u = ON(i), i / BEAT; l = laugh(i, 5, 36); c = S1(i / 4.); k = dict(k); k["px"] += a * 2.6 * S1(u); k["roll"] += a * 15 * S1(u, -.05); k["ph"] += a * 1.3 * abs(S1(u)); k["jaw"] = max(0, k["jaw"] + 10 * l * c + a * (10 + 7 * c)); k["head"] = tuple(np.array(k["head"]) + np.array((3 * a, 0, -9 * S1(u, -.1) * a))); return k
    dance = N.lkeys(S, {0: {}, 7: LOOK, 18: {**LOOK, "sh": 16, "head": (2, 0, -12)}, 28: {**LOOK, "sh": 24, "arch": 30, "head": (24, 0, 10), "jaw": 30}, 44: SIT, 142: SIT, DANCE: {**N.CREST}}, DANCE, sway)
    for i, p in enumerate(dance):
        a = ON(i)
        if a > 0: q = deepcopy(p); on(q, "pelvis", (1.4, 39.5, -9.5), "R", (-.04, .55, -.84), (0, -.84, -.55), (1.3, .15, .7)); hang(q); dance[i] = mixed(p, q, a); hang(dance[i])
    UPSIDE = dict(polr=(1.7, .1, .6), ph=12.5, sh=7.5, arch=4, pz=3, yaw=0, head=(-10, -95, 10), wl=(-12.5, 2.2, -14), wr=(13, 9.5, -14), R=scrape((13, 9.5, -14), 165), st=(118, 118), jaw=14)
    def bob(i, k): b = BENT(i); u = i / 14.; c = S1(i / 4.); k = dict(k); k["ph"] += b * 2.6 * math.cos(2 * math.pi * u); k["px"] += b * 1.6 * S1(u / 2); k["roll"] += b * 5 * S1(u / 2); k["jaw"] = max(0, k["jaw"] + (laugh(i, 4, 20) + b) * 9 * c); k["R"] = between(k["R"], scrape(k["wr"], 186 - 21 * b), 1.); return k
    moon = N.lkeys(S, {0: {}, 6: LOOK, 14: {**LOOK, "sh": 17, "head": (2, 0, -12)}, 22: {**N.CREST}, 34: {**N.CREST}, 41: UPSIDE, 126: UPSIDE, 136: {**N.CREST}, MOON: {**N.CREST}}, MOON, bob)
    return dict(dance=(dance, DANCE / FPS, True), moon=(turned(moon, ROUND), MOON / FPS, True))
def oops(S):
    """Push-ups on his one arm, and the one arm wants to point"""
    T = M.TOOLS; plank = T["plank"]; HI, LO = 27.5, 10.5; K = {0: {}, 7: T["LOOKAT"], 20: {**T["LOOKAT"], "head": (4, 0, 17)}, 27: T["BENT"], 36: T["THROWN"], 44: T["BENT"], 53: T["THROWN"], 60: {**T["BENT"], "jaw": 12}}; z = plank(HI)["wr"][2]
    down = plank(HI + 2, hip=(0, -20, 6), hipr=(-48, 0, 0), trunk=(-14, 0, 0), fl=(-4, 3.5, 12), fr=(4, 3.5, 14), tl=30, tr=36, knee=(0, -.5, -1)); K[68] = down; K[76] = plank(HI); t = 76
    for i in range(4): K[t + 6] = plank(LO, jaw=3, head=(0, 0, 5 * (-1) ** i)); K[t + 12] = plank(HI, jaw=10); t += 12
    aim = {**plank(HI, jaw=26, head=(3, 0, 12)), "wr": (7, 32, z - 29), "R": hold((-.12, .08, -1), (0, -1, -.08)), "out": (1.4, -.5, .2)}; flat = {**plank(6.8, jaw=20, head=(2, 24, 0)), "wr": (17, 2.4, z - 17), "R": hold((.35, -.02, -.94), (.94, 0, .35)), "fl": (-7, 4.6, 27.5), "fr": (7, 4.6, 27.5), "tl": 84, "tr": 84}
    K.update({t + 6: aim, 138: {**aim, "jaw": 4, "head": (0, 0, 4)}, 141: {**aim, "jaw": 2, "head": (-34, 10, -4)}, 145: {**aim, "jaw": 0, "head": (-34, 10, -4)}, 147: {**aim, "jaw": 14, "head": (6, 0, 0)}, FALL: {**aim, "jaw": 24, "head": (6, 0, 0)}, FALL + 4: flat, FALL + 6: {**flat, **{k: plank(9)[k] for k in ("hip", "hipr")}}, FALL + 8: {**flat, "jaw": 6}, 170: {**flat, "jaw": 4, "head": (2, 30, 0)}})
    SHY = dict(hip=(1.5, -2.5, 2), hipr=(-4, 16, 0), trunk=(-20, 22, 5), head=(-16, 62, -8), jaw=3, wr=(11, 62, 5), R=hold((-.35, .5, .8), (-.4, .75, -.5)), out=(1.5, -.3, .3), fl=(-3.6, 3, -2), fr=(3.8, 3, -1), yl=-8, yr=10, tl=0, tr=0, knee=(0, 0, -1))
    K.update({180: {**down, "head": (-8, 30, 0)}, 192: {**M.REST, **SHY}, 201: {**M.REST, **SHY, "head": (-10, 20, -4)}, 205: {**M.REST, **SHY, "head": (-18, 66, -10), "trunk": (-24, 24, 6)}, 217: {**M.REST, **SHY, "head": (-18, 60, -10)}, M.MOCK_END: {**M.REST}})
    def shiver(i, k):
        k = dict(k); c = S1(i / 4.); l = laugh(i, 5, 60) + .6 * laugh(i, 74, 137); k["jaw"] = max(0, k["jaw"] + 10 * l * c); a = laugh(i, 5, 60); k["trunk"] = tuple(np.array(k["trunk"]) + np.array((3.2 * a * c, 0, 1.2 * a * c)))
        if 193 < i < 217: k["wr"] = tuple(np.array(k["wr"]) + np.array((1.3 * S1(i / 5.), .8 * S1(i / 5., .2), 0)))          # he scratches his skull with his own other hand
        if FALL - 10 < i < FALL: k["hip"] = tuple(np.array(k["hip"]) + np.array((0, .25 * S1(i / 2.), 0)))
        return k
    return dict(mock=(M.keys(S, K, M.MOCK_END, shiver), M.MOCK_END / FPS, True))
def add(S, m, kind):
    """before the ribs"""
    if kind == "legless": m.update(crawler(S)); return
    new = walker(S, kind != "spare_arm")
    if kind == "spare_arm":
        import cousinmoves as N
        new.update(oops(S)); N.flop(S, new)
    m.update(new)
def ribbed(S, m, kind):
    """the dance with ribs in his fists: both hands on his chest"""
    two = "dagL" in S.b; out = []
    for i, p in enumerate(m["dance"][0]):
        a = ON(i); q = deepcopy(p); g = .7 * abs(S1(i / BEAT, .1))
        on(q, "chest", (4.3, 49.8 + g, -8.2), "R", (.55, .80, -.15), (-.75, .45, .5), (1.5, -.5, .2))
        if two: on(q, "chest", (-4.3, 49.8 + .7 - g, -8.2), "L", (-.55, .80, -.15), (.75, .45, .5), (-1.5, -.5, .2))
        hang(q)
        if two: fist(q, .75)
        x = mixed(p, q, a); hang(x)
        if two: fist(x, .75 * max(a, sm_(i, 0, 3) * 0))
        out.append(x)
    m["d_dance"] = (out, *m["dance"][1:])
if __name__ == "__main__":
    import cousins as C, cousinmoves as N, ribs
    from mesh import scene; from PIL import Image
    fl = lambda x, z: np.stack([86 + 8 * ((np.floor(x / 16) + np.floor(z / 16)) % 2)] * 3, -1)
    for kind in sys.argv[1:] or ("jawbone",) + C.NAMES:
        if kind == "jawbone": M.KIND = "jaw"; M.PTS = N.JAWPTS; S, B = J.build(); m = M.moves(S)
        else: S, B = C.build(kind); m = N.moves(S, kind)
        add(S, m, kind); ribbed(S, m, kind); low = kind == "legless"; full = 3 if "dagL" in S.b else 2; print(kind, "missed", {k: round(max(max(p.miss.values(), default=0) for p in m[k][0]), 1) for k in ("dance", "moon", "d_dance", "mock")})
        pic = lambda c, i, a, y=205: scene(ribs.shown(B.quads, a, kind), m[c][0][i].bones(), y, 8, 4.9, 300, 380, (0, 16 if low else 33, -3), fl, 2, (96, 98, 98), fog=(90, 60))
        rows = [[pic("dance", i, 0) for i in (7, 27, 48, 55, 60, 65, 70, 105, 115)], [pic("d_dance", i, full) for i in (38, 48, 55, 60, 65, 70, 105, 115, 148)], [pic("moon", i, 0) for i in (8, 24, 29, 36, 42, 49, 56, 68, 141)]]
        if kind == "spare_arm": rows += [[pic("mock", i, 0, 225) for i in r] for r in ((70, 76, 82, 124, 130, 138, 143, 147, 149), (150, 152, 156, 168, 180, 186, 196, 203, 212))]
        Image.fromarray(np.concatenate([np.concatenate(r, 1) for r in rows], 0)).save(f"/tmp/mocks_{kind}.png")
