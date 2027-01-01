"""Moves of the three cousins. The two that walk borrow walk, idle and mockery from jawmoves.py and get blows of their own; the one without legs has a pose of his own, `low`."""
import math
import numpy as np
from ik import Pose, Gait, Limb, Strands, between, through, rx, ry, rz, V, unit
import jawbone as J, jawmoves as M, cousins as C
from jawmoves import hold, open_, trail, sweep, S1, sm_, jolt, FPS, SCALE
JAWPTS = M.PTS.copy()
REACHPTS = dict(thighbone=[(0, 0, -27.)], spare_arm=[(0, 0, -9.)], legless=JAWPTS)
def setkind(kind): M.KIND = dict(thighbone="spear", spare_arm="arm", legless="jaw")[kind]; M.PTS = np.array([(0, -.9, -17.), (0, .2, -27.)]) if kind == "thighbone" else JAWPTS
def spear(S):
    REST, keys = M.REST, M.keys
    def once(K, n, over=None): return keys(S, K, n + 1, over), n / FPS, False
    # light: the point comes round from behind, low past his side, and then everything he weighs is behind it
    A = {0: (0, 128, 168, 22, 1), 3: (1, 138, 168, 24, .8), 5: (1, 128, 140, 32, 0), 6: (1, 112, 96, 37, 0), 7: (1, 88, 48, 40, 0), 8: (1, 46, 14, 42, 0), 9: (1, 16, 2, 42, 0), 10: (1, 2, -2, 41, 0), 12: (1, -2, -3, 39, 0), 16: (1, 4, 0, 27, .5), 20: (1, 8, 2, 23, 1), 25: (1, 48, 46, 23, 1), 31: (1, 100, 120, 23, 1), 36: (0, 128, 168, 22, 1)}; Y = {0: (0, 0), 5: (.1, -.2), 9: (-.15, .5), 12: (-.2, .75), 17: (-.05, .15), 22: (0, -.1), 36: (0, -.02)}; arc, rope = through(list(A.items()), 37), through(list(Y.items()), 37)
    light = once({0: {}, 4: dict(hip=(1.6, -5, 3), hipr=(-6, -34, 0), trunk=(-12, -36, -3), head=(0, 0, 22), jaw=2), 7: dict(hip=(.8, -6, -2), hipr=(-12, -16, 0), trunk=(-18, -12, 0), jaw=20, fl=(-4.8, 6, -12)), 10: dict(hip=(-.4, -8.5, -12), hipr=(-20, 16, 0), trunk=(-26, 26, 0), head=(0, 0, 0), jaw=32, fl=(-5, 3, -19), tr=40), 12: dict(hip=(-.5, -9, -13), jaw=28), 20: dict(hip=(0, -9, -10), hipr=(-16, 8, 0), trunk=(-32, 10, -2), jaw=8, head=(0, 0, -12)), 28: dict(hip=(.5, -5, -4), fl=(-4.6, 3, -9), tr=14), 36: {**REST}}, 36, lambda i, k: {**k, "arc": tuple(arc[i]), "slack": tuple(rope[i])})
    # heavy: both hands carry it up over the skull, the point looks down at you; then he comes down on it, and it stays in the ground until he has pulled himself up by it
    up = dict(hip=(.4, -2.0, 4.0), hipr=(10, -4, 0), trunk=(22, -4, -3), head=(0, 0, 13), bow=J.BOW + 3, jaw=30, wr=(5.5, 71, -2), R=hold((-.05, -.34, -.94), (0, .94, -.34)), wl=(-1.5, 72, 4), L=open_((.5, .6, .6), (.9, -.3, -.2)), fl=(-4.8, 3, -7), fr=(5.4, 3, 5.0), tl=-4, tr=10)
    hu = once({0: {}, 3: dict(hip=(1.2, -6, -2), hipr=(-10, -18, -4), trunk=(-28, -22, -10), head=(0, 0, -6), jaw=3, wr=(13.5, 20, 6), R=M.scrape((13.5, 20, 6), 6)), 6: dict(hip=(.9, -4, 2), hipr=(4, -14, 0), trunk=(4, -18, -6), jaw=16, wr=(13.5, 48, 9), R=hold((.15, .62, .77), (0, -.77, .62)), wl=(-6, 50, -6)), 8: dict(wr=(8, 66, 2), R=hold((.05, .88, -.45), (0, .45, .88)), wl=(-2, 66, 3)), 10: up}, 10)
    down = dict(hip=(.4, -17, -11), hipr=(-32, 4, 0), trunk=(-32, 2, -3), head=(0, 0, 5), bow=J.BOW - 2, jaw=34, wr=(3.4, 21, -30), R=hold((-.04, -.72, -.69), (0, .69, -.72)), wl=(-5.5, 30, -31), L=open_((.6, -.3, -.7), (.9, .2, .3)), out=(1.7, .2, .2), fl=(-5.4, 3, -14), fr=(5.8, 3.6, 11), tl=14, tr=62)
    hd = once({0: up, 3: {**up, "hip": (.4, -.6, 3), "trunk": (30, -3, -3), "jaw": 44, "head": (0, 0, -12), "tr": 24, "wr": (5.5, 73, 2)}, 5: dict(hip=(.4, -5.5, -6), hipr=(-14, 2, 0), trunk=(-6, 2, 0), head=(0, 0, 0), wr=(4.6, 56, -19), wl=(-1.5, 60, -14), R=hold((-.04, -.52, -.85), (0, .85, -.52)), fl=(-5.2, 6, -13), tr=40), 7: down, 10: {**down, "jaw": 12}, 20: {**down, "jaw": 9, "head": (0, 0, 15)}, 24: dict(head=(0, 0, -14), jaw=20, hip=(.6, -12, -8), trunk=(-22, 0, -4), wr=(5, 25, -29)), 28: dict(wr=(9, 32, -24), R=hold((.45, -.55, -.70), (0, .70, -.55)), wl=(-8, 24, -14), L=M.LIMP), 33: dict(hip=(1.4, -7, -4), hipr=(-12, -6, -4), trunk=(-26, -12, -9), wr=(17, 27, -8), R=hold((.95, -.28, -.1), (.2, .6, -.77)), jaw=8, fl=(-4.8, 3, -9), fr=(5.4, 3, 6), tl=0, tr=20), 42: {**REST}}, 42)
    return dict(light=light, heavy_up=hu, heavy_down=hd)
def flop(S, m):
    """forearm and hand of the torn-off arm: a rope with two knots, that lies down where there is ground"""
    for P, *_ in m.values(): [p.turn("armL") for p in P]                              # where the weapon is now, thrown or not
    for k, (P, sec, loop) in m.items(): Strands(S, [["foreL", "handL"]], (.05, .01), .84, .55, floor=2.6).run(P, loop, warm=2)
    if "heavy_up" in m: up, down = m["heavy_up"][0], m["heavy_down"][0]; Strands(S, [["foreL", "handL"]], (.05, .01), .84, .55, floor=2.6).run(up[:-1] + down, False, warm=2)          # the second half of a blow begins with the rope as the first one left it
    for P, *_ in m.values():
        for p in P:
            for i in range(4): p.turn(f"claw{i}", rz(10 + 6 * (i % 2))); p.turn(f"tip{i}", rz(18 + 8 * ((i * 2) % 3)))          # after the rope: the fingers hang on the hand where it is NOW
    return m
# ---- without legs
CREST = dict(px=0., pz=11., ph=5.2, sh=14., arch=12., yaw=0., roll=0., head=(0, 0, 6), bow=J.BOW - 3, jaw=7., wr=(10.5, 9.5, -20.), wl=(-11., 2.2, -14.), R=M.scrape((10.5, 9.5, -20.), 186), L=open_((-.1, -.1, -1), (0, -1, .1)), flat=1., point=0., polr=(1.3, .8, .5), poll=(-1.3, .8, .5), st=(0., 0.))
def low(S, **k):
    """ph: height of the pelvis, sh: of the shoulders; arch: how much the chest lifts out of that line; st: how the two stumps row. However steep he stands, the stumps lie behind him on the ground"""
    k = {**CREST, **k}; P = Pose(S); g = math.degrees(math.asin(max(-.5, min(.98, (k["sh"] - k["ph"]) / 19.8)))); P.root("pelvis", ry(k["yaw"] * .35) @ rx(-(90 - g) - k["arch"] * .5) @ rz(k["roll"] * .4), V(k["px"], k["ph"], k["pz"])); T = ry(k["yaw"]) @ rx(-(90 - g) + k["arch"]) @ rz(k["roll"]); P.world("spine", between(P.R["pelvis"], T, .5)); P.world("chest", T)
    h = k["head"]; P.blend(("neck", "head"), ry(h[1]) @ rx(h[0] - k["bow"]) @ rz(h[2])); P.turn("jaw", rx(-k["jaw"])); [P.turn(x) for x in ("eyeL", "eyeR")]
    for n in "RL":
        P.turn("collar" + n); w, r, po = V(*(k["wr"] if n == "R" else k["wl"])), k["R"] if n == "R" else k["L"], V(*(k["polr"] if n == "R" else k["poll"]))
        if n == "R" and k.get("arc"): w, r, p2 = sweep(P.seat("armR"), w, r, *k["arc"]); po = po * (1 - k["arc"][0]) + V(p2[0], .5, p2[2]) * k["arc"][0]
        P.limb(("arm" + n, "fore" + n), w, po); P.world("hand" + n, r)
    for i in range(4): b = k["point"] * (i > 0); c = 1 - k["flat"]; P.turn(f"claw{i}", rz((8 + 6 * (i % 2)) * c + 78 * b)); P.turn(f"tip{i}", rz(20 * c + 84 * b))
    P.turn("weapon"); [P.turn("thigh" + n, rx(-8 + a - max(0., g - 18) * .95) @ rz(s * 7)) for n, a, s in (("R", k["st"][0], 1), ("L", k["st"][1], -1))]; return P
def lkeys(S, K, n, over=None):
    full, last = [], dict(CREST)
    for t in sorted(K): last = {**last, **K[t]}; full.append((t, last))
    ts = [t for t, _ in full]; num = {k: through([(t, np.atleast_1d(f[k])) for t, f in full], n) for k in CREST if k not in "RL"}; out = []
    for i in range(n):
        j = max(a for a in range(len(ts)) if ts[a] <= i); k = {a: (tuple(v[i]) if len(v[i]) > 1 else float(v[i][0])) for a, v in num.items()}; x = 0 if j == len(ts) - 1 else (i - ts[j]) / (ts[j + 1] - ts[j]); x = x * x * (3 - 2 * x)
        for h in "RL": k[h] = full[j][1][h] if x == 0 else between(full[j][1][h], full[j + 1][1][h], x)
        out.append(low(S, **(over(i, k) if over else k)))
    return out
def crawler(S):
    def loop(sec, f): n = round(sec * FPS); return [f(i / n) for i in range(n)], sec, True
    def once(K, n, over=None): return lkeys(S, K, n + 1, over), n / FPS, False
    def idle(u): t = u * 6; a, b = jolt(t, 1.9, 2.1), jolt(t, 4.6); return low(S, sh=13.5 + .8 * S1(u) - 2.5 * b, yaw=3 * S1(u, .2) + 7 * a, roll=3 * S1(u, .1), head=(0, 0, 6 + 4 * S1(u, .1) - 24 * a + 14 * b), jaw=7 + 10 * a + 3 * b, st=(3 * S1(u) + 22 * b, 3 * S1(u, .3) + 26 * a))
    def haul(sec, stride, duty, lift, sh, sway, late):
        """hook, pull, and the rest of him slides after; the other hand claws for its share"""
        L = stride * duty / 2; G = Gait(stride, R=Limb((10.5, 0, -19.), 0., duty, L, lift), L=Limb((-10.5, 0, -18.), .5, duty, L, lift * .8))
        def f(u):
            r, rd, rx_ = G.foot("R", u); l, ld, lx = G.foot("L", u); w = (r[0] + (0 if rd else 4 * math.sin(math.pi * rx_)), 9.5 + r[1] * .8, r[2]); pull = S1(u, .02); v = (l[0] - (0 if ld else 3.5 * math.sin(math.pi * lx)), 2.2 + l[1], l[2])
            return low(S, sh=sh + 1.6 * abs(S1(u, .02)) + 1.0 * S1(2 * u), px=1.4 * S1(u, .3), yaw=sway * S1(u, .24), roll=sway * .5 * S1(u, .1), head=(0, 0, 6 + 6 * S1(u, .1)), jaw=8 + 8 * abs(pull) ** 3, wr=w, R=M.scrape(w, 186 - 8 * S1(u, .25), max(0, r[1])), wl=v, L=open_((-.1, -.1 - .05 * v[1], -1), (0, -1, .1)), flat=1. if ld else .4, st=(18 * S1(u, late), 18 * S1(u, late + .5)))
        return loop(sec, f)
    # light: props himself on the left arm and mows your ankles away
    A = {0: (0, 100, 130, 10, 1), 4: (1, 112, 150, 11, .8), 6: (1, 108, 148, 11, .6), 7: (1, 88, 128, 10, 0), 8: (1, 58, 98, 9, 0), 9: (1, 24, 62, 9, 0), 10: (1, -10, 18, 9, 0), 11: (1, -32, -14, 9, 0), 13: (1, -52, -56, 9, .2), 17: (1, -50, -66, 9.5, 1), 22: (1, -30, -48, 9.5, 1), 28: (1, 0, -14, 9.5, 1), 34: (0, 10, 6, 9.5, 1)}; arc = through(list(A.items()), 35)
    light = once({0: {}, 5: dict(sh=18, yaw=-38, roll=-6, head=(0, 0, 24), jaw=2, wl=(-8, 2.2, -13), arch=8), 8: dict(yaw=-10, jaw=24), 10: dict(sh=14, yaw=18, roll=6, head=(0, 0, -4), jaw=30, pz=7, st=(20, -14)), 13: dict(sh=11, yaw=40, roll=10, head=(0, 0, -18)), 18: dict(sh=10, yaw=36, jaw=9), 27: dict(sh=12, yaw=12, head=(0, 0, 4)), 34: {**CREST}}, 34, lambda i, k: {**k, "arc": tuple(arc[i])})
    # heavy: pushes himself upright on one arm, the jaw over his skull, swaying; then lets go
    up = dict(sh=24.6, arch=14, pz=7, yaw=-6, roll=-7, head=(0, 0, 14), bow=J.BOW + 2, jaw=30, wr=(7.5, 48, 2), R=hold((.06, -.30, .95), (.0, .95, .30)), wl=(-9.5, 2.2, -5), flat=1., polr=(1.3, -.2, .3), poll=(-1., .2, .9), st=(16, -10))
    hu = once({0: {}, 3: dict(sh=10, head=(0, 0, -8), jaw=3), 6: dict(sh=18, pz=9, wr=(13, 24, -6), R=hold((.5, .55, .65), (.5, -.75, .4)), jaw=16), 10: up}, 10)
    down = dict(sh=8.5, arch=8, pz=1, yaw=3, roll=0, head=(0, 0, 4), bow=J.BOW - 4, jaw=34, wr=(5.5, 9, -36), R=M.scrape((5.5, 9, -36), 181), wl=(-12, 2.2, -22), polr=(1.3, .8, .5), poll=(-1.3, .8, .5), st=(-24, -30))
    hd = once({0: up, 3: {**up, "sh": 25, "arch": 22, "jaw": 44, "head": (0, 0, -10), "wr": (7, 48, 6)}, 5: dict(sh=18, arch=6, pz=4, wr=(6.5, 38, -22), R=hold((0, .62, -.78), (0, -.78, -.62)), wl=(-11, 6, -18)), 7: down, 10: {**down, "jaw": 12}, 20: {**down, "jaw": 9, "head": (0, 0, 16)}, 24: dict(head=(0, 0, -12), jaw=20, sh=10), 33: dict(pz=7, wr=(9, 9.5, -27), R=M.scrape((9, 9.5, -27), 184), jaw=8, head=(0, 0, 8)), 42: {**CREST}}, 42)
    # mockery: push-ups without legs
    fist = dict(wr=(10.5, 9.5, -15), R=M.scrape((10.5, 9.5, -15), 196)); P_ = dict(L=open_((.12, 0, -1), (.2, -1, 0)), point=1., flat=1., poll=(-1.2, -.3, .4)); LOOK = {**fist, **P_, "sh": 22, "arch": 20, "pz": 9, "yaw": 18, "head": (4, 0, 14), "jaw": 20, "wl": (-7, 30, -32)}; BENT = {**LOOK, "sh": 15, "arch": 8, "head": (2, 0, -13), "jaw": 24, "wl": (-9, 20, -33)}; THROWN = {**LOOK, "sh": 24, "arch": 34, "head": (30, 0, 10), "jaw": 34, "wl": (-9, 34, -28)}
    flat = dict(R=hold((.45, -.03, -.89), (.89, -.02, .45)), wr=(11.5, 2.2, -11), wl=(-12, 2.2, -11), L=open_((-.15, -.1, -1), (0, -1, .1)), point=0., flat=1., pz=9, yaw=0, polr=(1.5, .4, .5), poll=(-1.5, .4, .5), bow=J.BOW - 4); hi, lo = {**flat, "sh": 24, "arch": 10, "jaw": 10, "roll": 0, "st": (-10, -10)}, {**flat, "sh": 8.5, "arch": 6, "jaw": 3, "roll": 0, "st": (14, 14)}
    K = {0: {}, 7: LOOK, 20: {**LOOK, "head": (4, 0, 17)}, 27: BENT, 36: THROWN, 44: BENT, 53: THROWN, 60: {**BENT, "jaw": 12}, 68: {**lo, "sh": 14}, 76: hi}; t = 76
    for i in range(6): K[t + 6] = {**lo, "head": (0, 0, 5 * (-1) ** i)}; K[t + 12] = hi; t += 12
    one = {**P_, "wr": (5, 2.2, -11), "yaw": 10}; K[t + 6] = {**hi, **one, "wl": (-7, 31, -33), "jaw": 26, "head": (0, 0, 12), "roll": 8}; t += 6
    for i in range(4): K[t + 6] = {**lo, **one, "sh": 10.5, "wl": (-8, 17, -34), "jaw": 26, "head": (0, 0, -9), "roll": 7}; K[t + 12] = {**hi, **one, "wl": (-7, 31, -33), "jaw": 16, "head": (0, 0, 12), "roll": 8}; t += 12
    K[t + 6] = hi; K[t + 15] = {**lo, "sh": 13}; K[t + 26] = {**CREST}; END = t + 26; assert END == M.MOCK_END
    home = lambda u, k: between(k["R"], M.scrape(k["wr"], 153 + 33 * min(1, u)), sm_(k["wr"][1], 2.2, 4.5))
    def giggle(i, k): a = sm_(i, 5, 10) * sm_(i, 62, 56); b = sm_(i, 76, 82) * sm_(i, t + 8, t + 2); k = dict(k); k["jaw"] = max(0, k["jaw"] + (10 * a + 6 * b) * S1(i / 4.)); k["sh"] += .7 * a * S1(i / 4.); k["head"] = tuple(x + y for x, y in zip(k["head"], (2.5 * a * S1(i / 4.), 0, 2 * a * S1(i / 4., .2)))); k["R"] = home((i - t - 6) / 20., k) if i > t + 6 else between(flat["R"], M.scrape(k["wr"], 196 - 43 * (i - 60) / 16.), sm_(k["wr"][1], 2.2, 4.5)) if 60 < i < 76 else k["R"]; return k
    mock = (lkeys(S, K, END, giggle), END / FPS, True); rise = once({0: {**hi, "sh": 17}, 8: {**lo, "sh": 13}, 16: {**CREST}}, 16, lambda i, k: {**k, "R": home(i / 16., k)})
    # the sulk, lying down: the same arm, slapped on the floor; he claws himself round after it
    OFF = dict(sh=11.5, arch=8, head=(0, 0, 0), jaw=8, wr=(11, 3.4, -15), R=hold((.3, .1, -1), (0, -1, -.1)))
    q = lkeys(S, {0: {}, 5: dict(head=(0, 0, -10), jaw=2), 8: dict(sh=16, wr=(16, 17, -18), R=hold((.5, -.1, .85), (-.1, -.9, -.3))), 13: dict(sh=18, arch=16, yaw=-8, wr=(15, 29, -19), R=hold((.55, .65, .5), (-.35, -.35, -.85)), polr=(1.4, -.9, 0), head=(11, 7, -15), jaw=5), 17: dict(wr=(15.8, 28.5, -17), head=(13, 8, -17), jaw=9), 20: dict(wr=(15.4, 30, -18), R=hold((.45, .75, .5), (-.3, -.3, -.9)), head=(14, 8, -17), jaw=11), 22: dict(sh=14, yaw=4, wr=(14, 20, -28), R=hold((.35, .5, -.8), (-.1, -.85, -.5)), jaw=19, head=(6, 4, -6)), M.THROW: dict(sh=12.5, wr=(14, 9, -27), R=hold((.3, .05, -.9), (0, -.95, -.1)), polr=(1.3, .6, .4)), 26: dict(wr=(18, 3.6, -18), jaw=14, head=(0, 0, 0), R=OFF["R"]), 31: dict(wr=(15, 7, -14), yaw=0), 37: OFF, M.QUIT: OFF}, M.QUIT + 1,
        lambda i, k: {**k, "head": (k["head"][0], k["head"][1] + M.ahead_(i)[0], k["head"][2]), "yaw": k["yaw"] + M.ahead_(i)[1], "wl": tuple(V(*k["wl"]) + V(0, 4 * math.sin(math.pi * M.ease(i, 26, 34)), 0)), "st": (16 * M.ease(i, 22, 27) * (1 - M.ease(i, 32, 40)), -12 * M.ease(i, 24, 30) * (1 - M.ease(i, 34, 41)))})
    for i, P in enumerate(q): M.turned_off(P, .8 * M.ease(i, 32, M.QUIT))
    M.LANDS["at"] = M.thrown(S, q)
    off = haul(1.0, 24, .60, 7, 12.5, 11, .3); G = Gait(24, R=Limb((11, 0, -17.), 0., .6, 7.2, 7), L=Limb((-10.5, 0, -18.), .5, .6, 7.2, 5.6)); n = len(off[0])
    for i, P in enumerate(off[0]): w = G.foot("R", i / n)[0]; P.limb(("armR", "foreR"), w + V(0, 3.4, 0), V(1.3, .8, .5)); P.world("handR", OFF["R"]); P.turn("weapon"); M.turned_off(P, .8)
    return dict(quit=(q, M.QUIT / FPS, False), leave=off, mock=mock, rise=rise, idle=loop(6., idle), walk=haul(1.0, 24, .60, 7, 14, 10, .3), run=haul(.6, 34, .50, 10, 16, 15, .35), stalk=haul(1.1, 20, .64, 5, 11.5, 9, .3), light=light, heavy_up=hu, heavy_down=hd)
def moves(S, kind):
    setkind(kind)
    if kind == "legless": return crawler(S)
    r = M.REST; keep = r["R"]; r["R"] = M.scrape(r["wr"], 14)
    try:
        m = M.moves(S)
        if kind == "thighbone": m.update(spear(S))
        else: flop(S, m)
    finally: r["R"] = keep
    return m
def reach(S, m, kind):
    o = S["weapon"]["head"]; W = [("weapon", o + V(*p)) for p in REACHPTS[kind]] + ([("handL", S["handL"]["tail"]), ("tip1", S["tip1"]["tail"])] if kind == "spare_arm" else []); f = lambda k, i: round(float(max(-m[k][0][i].at(b, p)[2] for b, p in W)) * SCALE / 16, 2); return dict(light=[f("light", i) for i in (8, 9, 10, 11, 12)], heavy=[f("heavy_down", i) for i in (6, 7, 8)])
VIEW = (("idle", 0, 205), ("walk", 4, 215), ("run", 3, 240), ("light", 4, 215), ("light", 7, 215), ("light", 9, 215), ("light", 10, 215), ("light", 13, 215), ("light", 22, 215), ("heavy_up", 10, 225), ("heavy_down", 5, 235), ("heavy_down", 8, 235), ("mock", 36, 225), ("mock", 82, 225), ("mock", 166, 220), ("mock", 76, 235))
def write(kind, quick=False):
    import bedrock
    S, B = C.build(kind); m = moves(S, kind); print(kind, "faces", len(B.quads), "bones", len(S.names()), "missed", {k: round(max(max(p.miss.values(), default=0) for p in v[0]), 1) for k, v in m.items()}, reach(S, m, kind)); print("  arms in the ribs", {k: v for k, v in M.clip(S, m).items() if v[0] > .2}, "weapon in himself", {k: v for k, v in M.through_him(S, m).items() if v[0] < 1} if kind != "spare_arm" else "")
    M.sheet(B, m, VIEW, f"/tmp/{kind}.png", 4.4, 330, 400, (0, 14 if kind == "legless" else 33, -10))
    import extras, mocks, ribs; mocks.add(S, m, kind); ribs.add(S, m, kind); mocks.ribbed(S, m, kind); extras.add(S, m, kind); print("  ribs reach", ribs.reach(S, m))
    if not quick: out = J.HERE / "out" / kind; size = bedrock.write(out, kind, S, B, m); M.glow(out, kind); M.vanish(out, kind); print("  sheet", size, "misread", bedrock.check(out, kind, S, B, m))
