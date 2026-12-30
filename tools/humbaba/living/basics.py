"""The everyday blows: what he does most, so what he must do best. Short warning, one clear line, and a recovery that can be read.
1 and 2: swat, hooks (a string of three with a late last one), backhand (for whoever stands behind), kick, lunge (attacks.py)          3: jab, yank (his lunge: the shadow throws him), reel (behind)          4: slash, combo (three cuts, the last held back), turn_cut (behind), pounce (his lunge)
x["links"]: pictures at which the fight may leave the move for another one. late(F, x, at, k): the same move, held k pictures longer at its top: it begins alike and lands later
python3 basics.py [name+phase ...] -> /tmp/moves"""
from gaits import *
def ends_(M): hm = HOME(M); return hm, hm["R"]["swing"][0][1], hm["L"]["swing"][0][1], hm["body"][0][1], hm["chest"][0][1]
def beast(M, n, body, chest, head, jaw, R, L, fR=None, fL=None, **k):
    """keys without their ends: those are the common stance"""
    hm, r0, l0, b0, c0 = ends_(M); e = n - 1; w = lambda v, q: [(0, v)] + list(q) + [(e, v)]; pr, pl = hm["R"]["palm"][0][1], hm["L"]["palm"][0][1]
    arm = lambda d, s0, p0, f0: dict(swing=w(s0, d["swing"]), palm=w(p0, d.get("palm", ())), flex=w((6 if s0 is r0 else 14), d.get("flex", ())), fingers=w(f0, d.get("fingers", ())), **({"hold": d["hold"]} if "hold" in d else {}))
    fd = {**({"feetR": fR} if fR else {}), **({"feetL": fL} if fL else {})}
    return Act(M, n, body=w(b0, body), chest=w(c0, chest), head=w((4, 0, -8), head), jaw=w(5, jaw), R=arm(R, r0, pr, "rest"), L=arm(L, l0, pl, "claw"), **fd, **k)
ST = dict(R=(-12, 9), L=(8, -1))
def swat(M, n=52):
    """the short one, but all of him: the left hand comes up across his face while he sits back on the right leg; then he throws himself onto the left one and the hand is only the end of that. It misses or it does not: he goes on with it, and the long arm drags behind"""
    go = -8.0; T = np.array([go * mj(i, 11, 20) for i in range(n)])
    A = beast(M, n, [(9, (-5, 8.4, 11, -5, -25, -7)), (12, (-5.6, 7.4, 11.6, -6, -30, -8)), (17, (3, 4.6, 1, -26, 14, 7)), (22, (6, 3.8, 0, -28, 30, 11)), (27, (6.6, 4.4, .5, -27, 36, 12)), (37, (2.4, 8, 4, -16, 14, 4))], [(10, (-2, -26, -6)), (13, (-3, -31, -7)), (18, (-13, 14, 5)), (24, (-12, 30, 8)), (29, (-10, 32, 8))], [(10, (8, 10, 8)), (18, (4, -6, -18)), (27, (8, -20, -6)), (38, (6, -4, -14))], [(10, 2), (17, 32), (28, 14)],
        dict(swing=[(10, (30, -54, .84)), (17, (58, -44, .90)), (23, (96, -40, .92)), (30, (108, -44, .90)), (40, (62, -56, .88))], flex=[(24, -16)], fingers=[(20, "limp"), (38, "claw")]), dict(swing=[(8, (-20, -6, .60)), (12, (-40, 2, .58)), (15, (4, -18, .92)), (17, (46, -28, 1.03)), (20, (90, -20, 1.0)), (24, (112, -18, .94)), (30, (110, -30, .86))], palm=[(11, (.2, -.2, 1)), (17, (.4, -.1, -1)), (24, (.3, -.2, -1))], flex=[(11, 34), (17, -14), (25, -24)], fingers=[(11, "hook"), (16, "splay"), (30, "claw")]),
        fR=[(0, 15, ST["R"], 16, 0), (26, 999, (ST["R"][0], ST["R"][1] + go), 16, 5)], fL=[(0, 10, ST["L"], -14, 0), (17, 36, (15, -11 + go), -8, 7), (47, 999, (ST["L"][0], ST["L"][1] + go), -14, 4)], sharp=[(16, 4, .85)], thud=[(18, 1.0)])
    A.shift = T; F = A.run(); f = min(range(14, 21), key=lambda i: abs(hand_at(M, F[i], "L")[0] - 8)); return done(M, F, "swat", (3, 13), [hit(M, F, f, "L", (5, 2, 2.5), 4)], travel=T, plants=dict(R=A.k["feetR"], L=A.k["feetL"]), links=[31])
def hooks(M, n=104):
    """right, left, and then he waits. The third one comes over the top when the hand has already said it would not"""
    A = beast(M, n, [(12, (-4, 10, 10, -4, 26, 5)), (20, (3, 5, 3, -27, -20, -5)), (30, (4, 6, 5, -22, -28, -6)), (38, (-3, 5, 2, -28, 20, 5)), (46, (-3, 8, 6, -16, 24, 5)), (56, (0, 12, 9, 6, 4, 0)), (64, (0, 12.6, 9.6, 9, 3, 0)), (70, (0, 2.5, 1, -38, 0, 0)), (82, (0, 4, 3, -32, 0, 0))], [(13, (0, 22, 6)), (21, (-12, -20, -5)), (31, (-8, -26, -5)), (39, (-13, 20, 5)), (47, (-6, 22, 4)), (58, (10, 4, -4)), (65, (13, 4, -5)), (71, (-19, 0, 2)), (84, (-13, 0, 2))],
        [(13, (8, -3, 8)), (22, (2, 2, -18)), (40, (4, 0, 2)), (58, (-2, 0, 12)), (71, (10, 0, -16)), (84, (8, 0, -20))], [(12, 3), (20, 28), (30, 12), (38, 30), (50, 6), (64, 4), (70, 42), (84, 14)],
        dict(swing=[(12, (104, -4, .94)), (16, (70, -18, 1)), (19, (16, -32, 1.02)), (22, (-34, -34, .97)), (30, (-40, -34, .86)), (44, (20, -10, .86)), (56, (18, 88, .97)), (64, (14, 100, .99)), (67, (8, 40, 1)), (70, (2, -26, 1.02)), (74, (2, -44, 1)), (86, (14, -50, .86))], palm=[(12, (.3, -.4, -1)), (19, (1, -.1, .1)), (30, (.4, -.2, 1)), (58, (0, .4, -1)), (70, (0, -1, -.3)), (86, (.2, -.6, .7))], flex=[(12, -26), (20, 14), (30, 32), (62, -28), (71, 6)], fingers=[(12, "splay"), (19, "claw"), (30, "hook"), (58, "splay"), (73, "splay"), (84, "hook")]),
        dict(swing=[(14, (30, -34, .56)), (28, (84, -14, .84)), (33, (92, -10, .86)), (36, (40, -26, 1)), (38, (6, -32, 1.02)), (41, (-32, -34, .94)), (50, (-20, -40, .74)), (64, (60, -34, .8)), (72, (90, -14, .86)), (86, (56, -40, .8))], palm=[(32, (-.4, -.4, -1)), (38, (-1, -.1, .1)), (48, (-.5, -.2, 1))], flex=[(32, -20), (39, 26)], fingers=[(32, "splay"), (39, "claw"), (48, "hook"), (70, "splay")]),
        fR=[(0, 14, ST["R"], 16, 0), (21, 56, (-15, -2), 8, 5), (68, 88, (-14, 2), 12, 5), (97, 999, ST["R"], 16, 4)], fL=[(0, 30, ST["L"], -14, 0), (39, 80, (11, -13), -8, 6), (92, 999, ST["L"], -14, 5)], sharp=[(19, 5, .85), (38, 5, .85), (69, 6, .85)], twitch=[(60, .8)], thud=[(20, .6), (39, .6), (71, 1.6)])
    F = A.run(); return done(M, F, "hooks", (4, 15), [hit(M, F, front(M, F, 15, 25), "R", (7, 2, 3), 5), hit(M, F, front(M, F, 34, 43, "L"), "L", (6, 2, 3), 5), hit(M, F, 71, "R", (3, 3, 3.5), 9)], plants=dict(R=A.k["feetR"], L=A.k["feetL"]), links=[29, 47], tells=[(4, 15), (29, 35), (50, 66)])
def backhand(M, n=62):
    """somebody is behind him. He looks over his shoulder first; then the whole trunk comes round and the long arm with it"""
    A = beast(M, n, [(12, (2, 8, 5, -10, -16, -4)), (18, (2, 7.5, 5, -10, -20, -4)), (26, (-4, 5, 6, -8, 52, 6)), (32, (-5, 4.6, 7, -8, 70, 6)), (44, (-2, 9, 6, -11, 22, 2))], [(13, (0, -14, 0)), (19, (0, -18, 0)), (27, (4, 40, 4)), (33, (4, 46, 4)), (46, (-2, 16, 0))], [(8, (4, 58, 6)), (18, (4, 74, 10)), (28, (0, 62, -8)), (38, (2, 34, -10)), (50, (4, 4, -8))], [(12, 16), (26, 34), (40, 8)],
        dict(swing=[(12, (-16, -36, .74)), (18, (-28, -32, .70)), (22, (50, -26, .96)), (25, (104, -36, 1.02)), (28, (146, -42, 1.0)), (34, (176, -44, .96)), (46, (92, -48, .86))], palm=[(16, (.5, 0, .9)), (25, (-.2, -.1, 1)), (34, (0, -.4, 1))], flex=[(17, 30), (25, -20), (34, -26)], fingers=[(16, "hook"), (24, "splay"), (36, "claw")]), dict(swing=[(14, (60, -36, .8)), (26, (20, -40, .7)), (40, (30, -48, .76))]),
        fR=[(0, 16, ST["R"], 16, 0), (25, 46, (-17, 17), 58, 5), (56, 999, ST["R"], 16, 4)], fL=[(0, 26, ST["L"], -14, 0), (34, 42, (9, 5), 20, 4), (51, 999, ST["L"], -14, 4)], sharp=[(24, 5, .85)], thud=[(27, .8)], look=[(0, (0, 16, -66)), (10, (-40, 10, 40)), (34, (-44, 8, 44)), (50, (0, 16, -66)), (n - 1, (0, 16, -66))])
    F = A.run(); f = max(range(22, 34), key=lambda i: float(hand_at(M, F[i], "R")[2])); return done(M, F, "backhand", (4, 20), [hit(M, F, f, "R", (6, 2, 5), 7)], plants=dict(R=A.k["feetR"], L=A.k["feetL"]), behind=True)
def kick(M, n=60):
    """a mule's answer: he drops on both hands, the rump goes up over them, the knee comes to the belly, and the whole leg goes off behind him. It throws him forward onto his hands, and he has to find that leg again"""
    fold = lambda q: flat(M, q, V(-13 if q == "R" else 13, 0, -29), 8 if q == "R" else -8, .25)
    A = beast(M, n, [(8, (-2, -1.5, -1, -34, 0, 0)), (13, (-4, 7, -3, -52, -5, 4)), (17, (-4.6, 9, -3, -56, -7, 5)), (21, (-5, 14, -8, -70, 5, 10)), (26, (-5, 12.6, -9, -67, 6, 11)), (32, (-3, 3, -7, -50, 2, 5)), (37, (-2, 1, -4, -40, 0, 0)), (46, (0, 5, 3, -24, 0, 0))], [(12, (-8, 0, 0)), (17, (-16, 0, 0)), (21, (6, 0, 0)), (32, (-14, 0, 3)), (44, (-8, 0, 0))], [(7, (0, -44, 0)), (16, (4, -52, 0)), (22, (24, -10, -12)), (32, (-14, 4, 10)), (44, (6, 0, -20))], [(16, 3), (20, 36), (34, 10)],
        dict(swing=[(10, (20, -56, .9)), (42, (22, -58, .88))], hold=[(9, 38, 7, 10, lambda i: fold("R"))], fingers=[(8, "splay"), (40, "claw")]), dict(swing=[(10, (24, -52, .9)), (42, (28, -54, .84))], hold=[(9, 38, 7, 10, lambda i: fold("L"))], fingers=[(8, "splay"), (40, "claw")]), fR=[(0, 999, ST["R"], 16, 0)], fL=[(0, 10, ST["L"], -14, 0), (41, 999, ST["L"], -14, 6)], sharp=[(20, 4, .85)], thud=[(9, .6), (21, 1.0), (33, 1.0)])
    old = A.feet
    def feet(P, i):
        old(P, i)
        if 10 < i < 42:
            u = mj(i, 10, 16) * (1 - mj(i, 32, 42)); out_ = mj(i, 17, 22) * (1 - mj(i, 26, 35)); s = P.seat("thighL"); hock = P.at("metaL", M.S["metaL"]["head"]); toe_ = P.at("footL", M.S["footL"]["head"])          # from where the standing leg is, to the belly, and out: the knee looks forward, then down, never through the leg itself
            P.limb(("thighL", "shinL"), hock * (1 - u) + (s + V(2.5, -9 - 5 * out_, -9 + 27 * out_)) * u, unit(V(.15, 0, -1) * (1 - out_ * u) + V(.1, -1, -.1) * out_ * u)); P.aim("metaL", unit(unit(toe_ - hock) * (1 - u) + unit(V(0, -1 + .65 * out_, .25 + 1.0 * out_)) * u), V(0, 0, -1) if out_ * u < .02 else unit(V(0, -out_ * u, -1 + out_ * u)))
            P.world("footL", ry(14) @ rx(-(58 * u + 34 * out_ * u)))
    A.feet = feet; A.k["carried"] = [[(-12, 7, 1.0), (-13, -29, .9 * mj(i, 4, 9) * (1 - mj(i, 36, 42))), (13, -29, .9 * mj(i, 4, 9) * (1 - mj(i, 36, 42))), (8, -3, 1 - mj(i, 9, 13) + mj(i, 39, 44))] for i in range(n)]
    F = A.run(); toe = lambda P: P.at("footL", M.S["footL"]["head"] + (0, -1.4, -5.0)); f = max(range(16, 27), key=lambda i: float(toe(F[i])[2])); return done(M, F, "kick", (3, 17), [hit(M, F, f, "footL", (2, 2, 2.5), 6, at=toe(F[f]))], behind=True)
# ---- 3: the shadow does it with him
def shade_act(M, n, body, chest, head, jaw, R, jerks, **k):
    hm, r0, _, b0, c0 = ends_(M); e = n - 1; bl = hm["R"]["blade"][0][1]; w = lambda v, q: [(0, v)] + list(q) + [(e, v)]; A = Act(M, n, soft=1.9, body=w(b0, body), chest=w(c0, chest), head=w((-14, -8, -16), head), jaw=w(14, jaw), breath=.7, look=(0, 14, -80), R=dict(swing=w(r0, R["swing"]), blade=w(bl, R["blade"])), sharp=[(j + 1, 4, .7) for j in jerks], **k); A.feet = dangling(M, n, jerks); return A
def jab(M, n=48):
    """one jerk at the elbow, one at the wrist: the point comes straight out"""
    A = shade_act(M, n, [(9, (-1, 9.5, 4, -4, 16, 4)), (13, (-1, 9.5, 4.4, -4, 18, 4)), (18, (1, 4.5, -5, -25, -12, -5)), (26, (1, 5, -4, -22, -12, -4))], [(10, (0, 14, 0)), (18, (-20, -14, 2)), (28, (-16, -8, 3))], [(10, (-26, 6, 4)), (19, (0, -4, -26))], [(10, 18), (18, 38)], dict(swing=[(9, (74, -10, .64)), (13, (78, -8, .62)), (16, (20, -20, .95)), (18, (0, -24, 1.03)), (24, (0, -24, 1.0)), (34, (30, -30, .84))], blade=[(12, (.1, -.1, .1, -1)), (18, (.9, 0, .1, -.6)), (26, (.9, 0, .1, -.6))]), (6, 15))
    F = A.run(); f = min(range(15, 22), key=lambda i: F[i].at("sword", M.tip)[2]); return with_shade(M, *done(M, F, "jab", (4, 15), [hit(M, F, f, "blade", (2, 2, 4), 6)], links=[27]))
def yank(M, n=78):
    """his lunge: the pool shoots forward, the stilts drag what hangs on them after it and slam it down blade first"""
    go = -64.0; T = np.array([go * mj(i, 26, 42) for i in range(n)])
    A = shade_act(M, n, [(12, (0, 5, 5, 4, 0, 0)), (24, (0, 12, 9, 14, 0, -4)), (32, (0, 15, 12, 18, 0, -4)), (40, (0, 8, 2, -20, 0, 0)), (43, (0, 1.5, -4, -40, 0, 0)), (56, (0, 3, -2, -32, 0, 0))], [(24, (6, 0, 0)), (32, (16, 6, 0)), (43, (-24, -6, 0)), (56, (-18, 0, 0))], [(14, (-20, 0, 6)), (30, (-34, 0, 12)), (43, (6, 0, -18)), (58, (-18, 0, -10))], [(28, 24), (42, 48), (58, 22)],
        dict(swing=[(12, (50, -30, .8)), (24, (40, 50, .9)), (34, (18, 96, .97)), (39, (8, 40, 1)), (42, (2, -20, 1.02)), (45, (2, -38, 1.0)), (56, (8, -40, .94))], blade=[(24, (.3, .1, .4, .8)), (34, (.5, 0, .3, .8)), (42, (.85, 0, .2, -.5)), (56, (.8, 0, .1, -.5))]), (10, 22, 38))
    A.shift = T; F = A.run(); f = min(range(38, 48), key=lambda i: F[i].at("sword", M.tip)[1]); h_ = hit(M, F, f, "blade", (3, 3, 5), 10); from phases import Shade; Sh = M.shade = getattr(M, "shade", None) or Shade(M); x = done(M, F, "yank", (8, 26), [h_], travel=T)
    def more(i):
        T_ = Sh.at(F[i], i / FPS); lead = go * mj(i, 20, 36); moved = {b: (R, p + V(0, 0, lead)) for b, (R, p) in T_.items() if not b.startswith("stilt")}; f0 = [q.copy() for q in Sh.feet]; Sh.feet = [q + V(0, 0, lead) for q in f0]; T2 = Sh.at(F[i], i / FPS); T2.update({b: (R, p + V(0, 0, lead)) for b, (R, p) in T2.items() if b == "pool"}); Sh.feet = f0; return [(Sh.B.quads, T2 | {b: v for b, v in T2.items()})]
    x[1]["more"] = more; x[1]["shades"] = lambda i: more(i)[0][1]; return x
def reel(M, n=60):
    """somebody is behind: the stilts wind him up like a rope and let him spin"""
    A = shade_act(M, n, [(10, (0, 8, 1, -10, -26, -4)), (18, (0, 9, 1, -8, -34, -5)), (27, (0, 5, 1, -10, 60, 6)), (34, (0, 4, 1, -12, 82, 6)), (46, (0, 7, 0, -10, 18, 0))], [(18, (-6, -24, 0)), (28, (-8, 46, 6)), (36, (-10, 48, 6)), (48, (-14, 10, 6))], [(16, (-20, 60, 0)), (28, (-20, 70, -20)), (44, (-24, 10, 10))], [(18, 20), (27, 42)], dict(swing=[(12, (-10, -30, .7)), (18, (-22, -26, .7)), (23, (50, -22, .97)), (27, (120, -34, 1.02)), (31, (160, -32, 1)), (35, (176, -32, .98)), (43, (124, -30, .9))], blade=[(18, (.4, .8, .2, 0)), (25, (.8, -.3, .1, .3)), (31, (.9, 0, .1, .4)), (42, (.6, -.3, .3, 0))]), (8, 20))
    F = A.run(); f = max(range(22, 36), key=lambda i: float(F[i].at("sword", M.tip)[2])); return with_shade(M, *done(M, F, "reel", (4, 20), [hit(M, F, f, "blade", (8, 2, 6), 8)], behind=True))
# ---- 4: he knows what he is doing
SR, SL = (-11, 4), (11, -4)
def lord_act(M, n, body, chest, head, jaw, R, L, fR=None, fL=None, **k):
    hm, r0, l0, b0, c0 = ends_(M); e = n - 1; w = lambda v, q: [(0, v)] + list(q) + [(e, v)]; pl = hm["L"]["palm"][0][1]
    return Act(M, n, body=w(b0, body), chest=w(c0, chest), head=w((0, 0, 0), head), jaw=w(3, jaw), breath=.5, **{"look": (0, 16, -80), **k}, R=dict(swing=w(r0, R["swing"]), blade=w(hm["R"]["blade"][0][1], R["blade"])), L=dict(swing=w(l0, L.get("swing", ())), palm=w(pl, L.get("palm", ())), fingers=w("claw", L.get("fingers", ()))), feetR=fR or [(0, 999, SR, 14, 0)], feetL=fL or [(0, 999, SL, -14, 0)])
def slash(M, n=52):
    """one step, one cut, from his left hip up across; the hilt draws first and the blade is late. The step carries him into it, and then the weight of the blade carries him on"""
    go = -11.0; T = np.array([go * mj(i, 10, 20) for i in range(n)])
    A = lord_act(M, n, [(9, (4, 2.4, 9, -12, -30, -7)), (12, (4, 1.8, 9.4, -13, -34, -8)), (18, (-3, 1.6, -2, -25, 14, 6)), (22, (-5, 2.4, -2, -21, 30, 9)), (28, (-6, 3.6, 0, -15, 36, 9)), (38, (-2, 5.2, 4, -7, 12, 2))], [(10, (-6, -30, -7)), (13, (-6, -34, -7)), (19, (-12, 14, 4)), (25, (-2, 34, 8)), (31, (2, 34, 7))], [(12, (8, 14, 4)), (20, (6, -4, -8)), (28, (4, -16, 6))], [(12, 1), (18, 30), (30, 8)], dict(swing=[(8, (-30, -34, .72)), (12, (-48, -30, .70)), (15, (-14, -28, .96)), (18, (30, -20, 1.03)), (21, (78, 2, 1.0)), (25, (100, 16, .95)), (30, (104, 16, .88)), (40, (58, -32, .84))], blade=[(12, (.2, .9, -.1, .4)), (16, (.6, .7, 0, -.3)), (19, (.9, -.2, .2, -.4)), (24, (.6, -.8, .4, .2)), (36, (.4, -.2, .4, -.8))]), dict(swing=[(12, (66, -34, .80)), (20, (24, -24, .74)), (28, (6, -30, .72)), (38, (36, -36, .8))]),
        fR=[(0, 9, SR, 14, 0), (18, 34, (-13, -13 + go), 2, 6), (45, 999, (SR[0], SR[1] + go), 14, 4)], fL=[(0, 22, SL, -14, 0), (32, 999, (SL[0], SL[1] + go), -14, 4)], sharp=[(17, 4, .85)], thud=[(19, 1.0)])
    A.shift = T; F = A.run(); f = min(range(14, 23), key=lambda i: abs(F[i].at("sword", M.tip)[0])); return done(M, F, "slash", (3, 14), [hit(M, F, f, "blade", (9, 2.5, 5), 8)], travel=T, plants=dict(R=A.k["feetR"], L=A.k["feetL"]), links=[31])
def combo(M, n=118):
    """cut, cut back, and a third from above that he keeps in the air until you have rolled"""
    A = lord_act(M, n, [(12, (-4, 4, 8, -6, 28, 5)), (20, (2, 2, 0, -22, -16, -4)), (28, (3, 4, 2, -16, -28, -5)), (38, (-3, 2, -1, -22, 18, 5)), (47, (-4, 5, 3, -12, 26, 5)), (60, (0, 8, 9, 10, 6, 0)), (72, (0, 8.5, 10, 13, 6, 0)), (78, (0, 1.4, 0, -36, 0, 0)), (92, (0, 2, 1, -31, 0, 0))], [(13, (0, 28, 5)), (21, (-10, -18, -4)), (29, (-6, -28, -5)), (39, (-10, 20, 4)), (48, (-2, 26, 5)), (62, (12, 6, 0)), (73, (16, 6, 0)), (79, (-20, 0, 0)), (94, (-14, 0, 0))], [(20, (4, 0, -4)), (40, (4, 0, 4)), (66, (4, 0, 2)), (80, (8, 0, -4))], [(12, 1), (20, 26), (30, 8), (38, 28), (56, 4), (72, 3), (78, 42), (94, 10)],
        dict(swing=[(12, (108, -6, .95)), (17, (60, -20, 1)), (20, (10, -28, 1.02)), (23, (-34, -26, .97)), (30, (-52, -22, .80)), (35, (-20, -24, .95)), (38, (30, -18, 1.02)), (42, (78, 0, .97)), (50, (70, 40, .88)), (60, (12, 88, .92)), (72, (6, 100, .94)), (75, (4, 40, 1)), (78, (-2, -22, 1.02)), (81, (-2, -36, 1)), (94, (10, -38, .92))], blade=[(12, (.7, -.4, .3, .3)), (18, (.9, -.3, .4, -.2)), (22, (.9, .3, .4, -.3)), (30, (.4, .9, .2, .1)), (37, (.8, .4, .1, -.4)), (42, (.7, -.7, .4, 0)), (60, (.1, .1, .2, 1)), (72, (.1, .1, 0, 1)), (78, (.85, 0, .2, -.7)), (94, (.8, 0, .1, -.8))]), dict(swing=[(16, (60, -30, .8)), (24, (90, -8, .9)), (38, (30, -24, .76)), (60, (60, -10, .84)), (72, (66, -4, .86)), (80, (100, 0, .9)), (96, (50, -36, .82))], fingers=[(60, "splay"), (82, "splay")]),
        fR=[(0, 14, SR, 14, 0), (21, 50, (-13, -12), 2, 6), (62, 98, (-13, 8), 16, 4), (110, 999, SR, 14, 3)], fL=[(0, 31, SL, -14, 0), (39, 68, (12, -16), -10, 6), (78, 96, (11, -22), -8, 8), (108, 999, SL, -14, 6)], sharp=[(19, 5, .85), (37, 5, .85), (77, 6, .8)], thud=[(21, .7), (39, .7), (79, 1.8)])
    F = A.run(); f1 = min(range(15, 25), key=lambda i: abs(F[i].at("sword", M.tip)[0])); f2 = min(range(33, 43), key=lambda i: abs(F[i].at("sword", M.tip)[0])); f3 = min(range(75, 84), key=lambda i: F[i].at("sword", M.tip)[1]); return done(M, F, "combo", (4, 16), [hit(M, F, f1, "blade", (10, 2, 5), 7), hit(M, F, f2, "blade", (10, 2, 5), 7), hit(M, F, f3, "blade", (2.5, 4, 5), 13)], plants=dict(R=A.k["feetR"], L=A.k["feetL"]), links=[29, 48], tells=[(4, 16), (28, 34), (50, 74)])
def turn_cut(M, n=66):
    """he hears you behind him: the head first, then heel, hip, shoulder, and last of all the blade, low"""
    A = lord_act(M, n, [(12, (2, 4, 5, -6, -14, -3)), (18, (2, 3.4, 5, -6, -18, -3)), (27, (-3, 3, 5, -8, 56, 5)), (34, (-4, 3, 6, -8, 74, 5)), (48, (-1, 6, 5, -4, 22, 0))], [(18, (0, -22, 0)), (28, (2, 44, 4)), (35, (2, 50, 4)), (50, (0, 14, 0))], [(9, (0, 62, 0)), (20, (0, 72, 0)), (30, (0, 52, 0)), (46, (0, 10, 0))], [(18, 2), (27, 30), (40, 6)], dict(swing=[(12, (-22, -34, .72)), (18, (-40, -30, .70)), (23, (40, -30, .97)), (27, (114, -28, 1.02)), (31, (154, -28, 1)), (36, (172, -26, .95)), (50, (76, -42, .84))], blade=[(18, (.3, .9, 0, .2)), (25, (.8, -.4, .1, .3)), (31, (.9, 0, .1, .4)), (40, (.6, -.5, .3, .2))]), dict(swing=[(18, (70, -24, .84)), (30, (10, -26, .7)), (46, (30, -44, .8))]), fR=[(0, 17, SR, 14, 0), (27, 48, (-16, 16), 64, 5), (60, 999, SR, 14, 5)], fL=[(0, 28, SL, -14, 0), (36, 46, (10, 4), 24, 4), (56, 999, SL, -14, 4)], sharp=[(26, 5, .85)], thud=[(28, .9)], look=[(0, (0, 20, -90)), (10, (-44, 14, 40)), (36, (-44, 12, 44)), (52, (0, 20, -90)), (n - 1, (0, 20, -90))])
    F = A.run(); f = max(range(22, 36), key=lambda i: float(F[i].at("sword", M.tip)[2])); return done(M, F, "turn_cut", (4, 20), [hit(M, F, f, "blade", (8, 2, 6), 10)], plants=dict(R=A.k["feetR"], L=A.k["feetL"]), behind=True)
def pounce(M, n=88):
    """his lunge: he sinks until he is all spring, is gone, and comes down with the blade where you were. Then he has to pull it out of the floor"""
    go = -78.0; T = np.array([go * (.06 * mj(i, 20, 30) + .94 * mj(i, 30, 47)) for i in range(n)]); z = lambda i: float(T[min(n - 1, i)]); hop = lambda i: 24 * math.sin(math.pi * min(1, max(0, (i - 32) / 14.0)))
    A = lord_act(M, n, [(14, (0, -2, 9, -18, 0, 0)), (26, (0, -5, 10, -24, 0, 0)), (31, (0, 2, 6, -30, 0, 0)), (36, (0, 9, 2, -4, 0, 0)), (42, (0, 9, 4, 8, 0, 0)), (48, (0, -2.5, -2, -42, 0, 0)), (51, (0, -5.4, -1, -45, 0, -3)), (56, (0, -.5, 0, -36, 2, 0)), (60, (0, -1.4, 0, -38, 0, 0)), (63, (1, 1.8, 5, -25, 7, 4)), (66, (0, -.4, 2, -33, 3, 1)), (70, (2, 5, 10, -6, 16, 6)), (75, (1, 4.2, 8, -8, 9, 2))], [(26, (-10, 8, 0)), (38, (12, 6, 0)), (43, (18, 6, 0)), (49, (-24, 0, 0)), (52, (-28, 0, 3)), (57, (-14, 0, 0)), (63, (4, 8, 3)), (66, (-10, 3, 0)), (71, (12, 14, 4))], [(20, (6, 0, -4)), (30, (16, 0, 0)), (44, (0, 0, 0)), (50, (20, 0, -4)), (53, (-12, 0, 6)), (63, (-10, -8, 10)), (72, (10, -8, -6))], [(24, 1), (34, 14), (47, 46), (56, 14), (63, 34), (66, 12), (71, 30)],
        dict(swing=[(16, (60, -40, .8)), (28, (86, -24, .84)), (36, (30, 60, .94)), (42, (10, 100, .97)), (45, (4, 40, 1)), (48, (-2, -26, 1.02)), (52, (-2, -36, 1)), (60, (-1, -36, .97)), (63, (0, -33, 1.03)), (66, (0, -36, .97)), (70, (18, -10, .80)), (75, (30, -20, .78))], blade=[(26, (.3, -.2, .5, .6)), (40, (.2, 0, .3, 1)), (47, (.8, 0, .2, -.6)), (62, (.8, 0, .1, -.7)), (72, (.5, 0, .5, -.4))]), dict(swing=[(20, (20, -50, .84)), (30, (70, -20, .86)), (42, (104, 20, .95)), (49, (60, -40, .95)), (52, (44, -56, .92)), (60, (40, -56, .90)), (66, (44, -52, .88)), (76, (46, -40, .82))], palm=[(44, (-.2, -.6, -.6)), (51, (0, -1, -.2)), (62, (0, -1, -.2))], fingers=[(40, "splay"), (62, "splay"), (72, "claw")]),
        fR=[(0, 31, SR, 14, 0), (47, 74, (-13, 6 + z(47)), 12, 14), (84, 999, (-11, 4 + z(87)), 14, 3)], fL=[(0, 33, SL, -14, 0), (46, 70, (12, -14 + z(47)), -10, 16), (81, 999, (11, -4 + z(87)), -14, 4)], sharp=[(47, 6, .8), (33, 5, 1.2)], thud=[(48, 3.0), (51, 1.0)])
    A.k["carried"] = [[(-11, 2, 1.0), (11, -6, 1.0)] if i < 31 else [(0, z(i), 1.0)] if i < 47 else [(-13, 4 + z(i), 1.0), (12, -14 + z(i), 1.0)] for i in range(n)]; A.shift = T; sm_ = A.curve; A.curve = lambda key, *a, **kw: sm_(key, *a, **kw) + (np.array([(0, hop(i), 0, 0, 0, 0) for i in range(n)]) if key == "body" and not kw.get("src") and (len(a) < 3 or a[2] is None) else 0)
    F = A.run(); f = min(range(44, 54), key=lambda i: F[i].at("sword", M.tip)[1]); return done(M, F, "pounce", (8, 31), [hit(M, F, f, "blade", (3, 4, 5), 14)], travel=T, plants=dict(R=A.k["feetR"], L=A.k["feetL"]), open=(52, 74), events=[dict(frame=f, what="tug") for f in (62, 69)])
def late(move, at, k):
    """the same move, held k pictures longer at its top"""
    F, x = move; n = len(F); src = [i if i <= at else at if i <= at + k else i - k for i in range(n + k)]; y = dict(x); f = lambda a: a if a <= at else a + k; G = []
    for j, i in enumerate(src):
        P = F[i]
        if at < j <= at + k and i + 1 < n: from fight import mixed; P = mixed_(P.S, F[at], F[min(n - 1, at + 1)], .35 * math.sin(math.pi * (j - at) / (k + 1)))
        G.append(P)
    y.update(name=x["name"] + "_late", frames=n + k, seconds=round((n + k) / FPS, 2), tell=(x["tell"][0], f(x["tell"][1])), hits=[{**h_, "frame": f(h_["frame"])} for h_ in x["hits"]], travel=np.array([x["travel"][i] for i in src]), links=[f(a) for a in x.get("links", ())]); [y.pop(z, None) for z in ("plants",)]
    if x.get("open"): y["open"] = tuple(f(a) for a in x["open"])
    if "more" in x: y["more"] = lambda i: x["more"](src[i])
    if "plus" in x: y["plus"] = lambda i: x["plus"](src[i])
    return G, y
def mixed_(S, a, b, w):
    from fight import mixed
    class Q: pass
    q = Q(); q.S = S; return mixed(q, a, b, w)
def heel(M, n=56):
    """the last body, for whoever has crept in behind the blade: he does not look round. Weight onto the right leg, the trunk goes down over it with the sword held out before him against the fall, the knee comes to the belly and the heel goes off behind him"""
    hm = HOME(M); r0, b0 = hm["R"]["swing"][0][1], hm["R"]["blade"][0][1]; e = n - 1; a, c, d_, g = 9, 15, 21, 27
    A = Act(M, n, body=[(0, (0, 7, 5, -3, 0, 0)), (7, (-5, 4, 4, -10, -7, -4)), (c, (-7.5, 4.5, 2, -30, -10, -6)), (d_, (-8.5, 7, -5, -50, -13, -5)), (g, (-8, 6, -5, -48, -12, -5)), (36, (-4, 3, 1, -26, -3, 0)), (45, (0, 5, 5, -10, 0, 0)), (e, (0, 7, 5, -3, 0, 0))], chest=[(0, (-2, 0, 0)), (c, (-14, 6, 0)), (d_, (8, -8, 0)), (36, (-12, 0, 0)), (e, (-2, 0, 0))], head=[(0, (0, 0, 0)), (6, (0, -40, 0)), (c, (4, -46, 6)), (d_, (22, -12, -8)), (36, (-10, 0, 6)), (e, (0, 0, 0))], jaw=[(0, 3), (c, 4), (d_, 34), (36, 8), (e, 3)],
        feetR=[(0, 4, (-11, 4), 14, 0), (9, 44, (-9, 1), 10, 4), (54, 999, (-11, 4), 14, 3)], feetL=[(0, 9, (11, -4), -14, 0), (42, 999, (11, -4), -14, 5)], sharp=[(d_, 4, .85)], breath=.5, look=(0, 14, -80),
        R=dict(swing=[(0, r0), (c, (24, -20, .88)), (d_, (16, 6, .96)), (g, (16, 4, .96)), (42, (36, -24, .86)), (e, r0)], blade=[(0, b0), (d_, (.2, .15, .8, .3)), (g, (.2, .15, .8, .3)), (e, b0)]), L=dict(swing=[(0, (34, -46, .84)), (c, (50, -30, .8)), (d_, (70, 10, .92)), (g, (68, 6, .92)), (42, (40, -40, .84)), (e, (34, -46, .84))], palm=[(0, (-.6, -.2, .5)), (e, (-.6, -.2, .5))], fingers=[(0, "claw"), (d_, "splay"), (g, "splay"), (e, "claw")]))
    old = A.feet
    def feet(P, i):
        old(P, i)
        if a < i < 42:
            u = mj(i, a, c) * (1 - mj(i, 32, 42)); out_ = mj(i, c + 1, d_ + 1) * (1 - mj(i, g, 35)); s = P.seat("thighL"); hock = P.at("metaL", M.S["metaL"]["head"]); toe_ = P.at("footL", M.S["footL"]["head"])
            P.limb(("thighL", "shinL"), hock * (1 - u) + (s + V(2.5, -10 - 3 * out_, -8 + 27 * out_)) * u, unit(V(.15, 0, -1) * (1 - out_ * u) + V(.1, -1, -.1) * out_ * u)); P.aim("metaL", unit(unit(toe_ - hock) * (1 - u) + unit(V(0, -1 + .65 * out_, .25 + 1.0 * out_)) * u), V(0, 0, -1) if out_ * u < .02 else unit(V(0, -out_ * u, -1 + out_ * u)))
            P.world("footL", ry(-14 * (1 - u)) @ rx(-(58 * u + 34 * out_ * u)))
    A.feet = feet; F = A.run(); toe = lambda P: P.at("footL", M.S["footL"]["head"] + (0, -1.4, -5.0)); f = max(range(16, 28), key=lambda i: float(toe(F[i])[2])); return done(M, F, "kick", (3, 16), [hit(M, F, f, "footL", (2, 2, 2.5), 6, at=toe(F[f]))], behind=True)
BASIC = {1: dict(swat=swat, hooks=hooks, backhand=backhand, kick=kick), 3: dict(jab=jab, yank=yank, reel=reel), 4: dict(slash=slash, combo=combo, turn_cut=turn_cut, kick=heel, pounce=pounce)}
if __name__ == "__main__":
    import engine
    for ph, d in BASIC.items():
        todo = {k: v for k, v in d.items() if not sys.argv[1:] or f"{k}{ph}" in sys.argv[1:]}
        if not todo: continue
        M = engine.cast(ph, True); M.phase = ph; stance(ph)
        for k, fn in todo.items(): F, x = fn(M); check(M, F, x); m = len(F); beh = x.get("behind"); look(M, F, x, out=f"{k}{ph}", frames=[round(j * (m - 1) / 11) for j in range(12)], cols=6, W=330, H=260, sc=2.3, at=(0, 36, 6 if beh else -26), yaw=60 if beh else 115)
