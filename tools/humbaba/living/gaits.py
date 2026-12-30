"""A walk for every body, and the moves that the first round had left out.
    hunt(M)      phase 2: a gallop on all fours, too fast for what is left of him; every second bound the left hand gives way
    hauled(M)    phase 3: he does not walk. The shadow slides on, its stilts yank him after it one by one, the point of the sword scrapes the floor behind
    flail(M)     phase 3: three cuts that nobody aims: up, across, down        drop(M)   phase 3: hoisted two blocks high and let go
    whirl(M)     phase 4: the sword on its chain in a wide ring round him, three times        cleave(M)  phase 4: both hands, straight down
    stagger(M)   all: struck hard, he loses his footing. For the end of a miss, a parry, a phase
python3 gaits.py [name ...] -> contact sheets in /tmp/moves"""
from chains import *
import curve as CV
def hunt(M, n=44):
    sp, T = 52.0, n / FPS; b = T / 2; hR = [(0, .34 * b, (-15, 0, -45), 13), (b, 1.34 * b, (-17, 0, -43), 13)]; hL = [(.13 * b, .44 * b, (14, 0, -47), 12), (1.10 * b, 1.30 * b, (17, 0, -40), 12)]; fL = [(.50 * b, .82 * b, (8, 1.9, -13), 8), (1.48 * b, 1.80 * b, (8, 1.9, -13), 8)]; fR = [(.60 * b, .90 * b, (-9, 1.9, -15), 8), (1.60 * b, 1.90 * b, (-10, 1.9, -15), 8)]
    g = Glide(sp, T, handR=hR, handL=hL, footL=fL, footR=fR); g = CV.bent(g); h_ = n / 2; k = lambda a: a * n / 44
    body = [(k(0), (-1, 6, 2, -34, -5, 3)), (k(4), (0, 2.5, 4, -40, 0, -2)), (k(9), (1, 6.5, 8, -30, 4, -3)), (k(13), (0, 3, 9, -20, 3, 0)), (k(17), (0, 6, 5, -17, -2, 2)), (k(22), (-2, 6, 2, -34, -6, 4)), (k(26), (2, 1.0, 4, -43, 4, 8)), (k(31), (2, 5, 8, -30, 6, 4)), (k(35), (0, 3, 9, -20, 2, 0)), (k(39), (0, 6.5, 5, -16, -3, 0))]
    A = Act(M, n, True, soft=1.7, body=body, chest=[(0, (-14, -8, 0)), (k(5), (-4, 2, 0)), (k(12), (8, 6, 0)), (k(18), (-6, -2, 0)), (k(22), (-14, -8, 0)), (k(27), (-10, 10, 10)), (k(34), (8, 4, 0)), (k(40), (-6, -4, 0))], head=[(0, (6, 0, -6)), (k(10), (0, 2, -14)), (k(22), (6, 0, -6)), (k(27), (14, -14, 24)), (k(33), (0, 6, -20))], jaw=[(0, 22), (k(8), 8), (k(18), 26), (k(27), 40), (k(34), 10)], breath=.3, look=(0, 16, -110), clavmax=34,
        R=dict(fingers=[(0, "knuckles"), (k(12), "claw"), (k(22), "knuckles"), (k(34), "claw")], hold=[(-5, 999, 1, 0, None)]), L=dict(fingers=[(0, "knuckles"), (k(14), "claw"), (k(24), "knuckles"), (k(30), "limp"), (k(38), "claw")], hold=[(-5, 999, 1, 0, None)]))
    def paw(q):
        def at(i):
            p, down, x, _ = g.foot("hand" + q, i / FPS); tl = -24 + 46 * x if down else 22 - 46 * mj(x, .05, 1) + 44 * math.sin(math.pi * x ** .8) ** 2; Q = ry(7 if q == "R" else -14) @ rx(-tl); al, bk = Q @ V(0, -1, 0), Q @ V(0, 0, -1); R = np.stack((np.cross(bk, al), al, bk), 1) @ M.hand0[q].T; return p + (0, .95 * HS * .75, 0) - R @ M.knuckle[q], al, bk
        return at
    for q in "RL": A.k[q]["hold"] = [(-5, 999, 1, 0, paw(q))]
    def feet(P, i):
        for q, yw in (("R", 14), ("L", -15)): p, down, x, _ = g.foot("foot" + q, i / FPS); M.leg(P, q, p, 40 * mj(x, .45, 1) if down else 40 * (1 - mj(x, 0, .9)) + 14 * math.sin(math.pi * x) ** 2, yw, -10 - 10 * x if down else -20 + 10 * mj(x))
    CV.bank(A); A.feet = feet; A.k["carried"] = carried(g, n); return done(M, A.run(), "hunt", loop=True, speed=sp)
def with_shade(M, F, x):
    from phases import Shade
    Sh = M.shade = getattr(M, "shade", None) or Shade(M); x["shade"] = Sh; old = x.get("more"); x["more"] = lambda i: (old(i) if old else []) + [(Sh.B.quads, Sh.at(F[i], i / FPS))]; return F, x
def hauled(M, n=64):
    J = (2, 18, 36, 50); yk = lambda i, a, w=9.0: (lambda d: math.exp(-d / w) * (1 - math.exp(-d / 1.6)) * 1.9 if d >= 0 else 0.0)((i - a) % n)
    row = []
    for i in range(n): a, b, c, d = (yk(i, q) for q in J); w = 2 * math.pi * i / n; row.append((i, (2.2 * math.sin(w) + 3 * b - 3 * d, 5.5 + 4.5 * a + 3.5 * c + 1.2 * b - 1.0 * math.sin(2 * w), 6 - 8 * a - 6 * c + 2 * math.sin(w + 1), -20 + 13 * a + 10 * c, 9 * b - 11 * d + 3 * math.sin(w), -3 + 8 * b - 7 * d)))
    ch = [(i, (-16 + 14 * yk(i - 3, J[0]) + 8 * yk(i - 3, J[2]), -8 * yk(i - 3, J[1]) + 9 * yk(i - 3, J[3]), 5 - 5 * yk(i - 3, J[1]))) for i in range(n)]; hd = [(i, (-16 - 16 * yk(i - 2, J[0]) + 22 * yk(i - 7, J[0]) - 12 * yk(i - 2, J[2]) + 14 * yk(i - 7, J[2]), -10 + 16 * yk(i - 4, J[1]) - 14 * yk(i - 4, J[3]), -18 + 14 * yk(i - 4, J[1]) - 10 * yk(i - 4, J[3]))) for i in range(n)]
    A = Act(M, n, True, soft=.8, body=row, chest=ch, head=hd, jaw=[(i, 14 + 16 * yk(i - 2, J[0]) + 12 * yk(i - 2, J[2])) for i in range(n)], breath=.6, look=(0, 14, -80), R=dict(swing=[(i, (62 - 10 * yk(i, J[3]), -50 + 16 * yk(i, J[1]) + 8 * yk(i, J[3]), .84 - .10 * yk(i, J[1]))) for i in range(n)], blade=[(0, (-.1, -.30, -.52, 1.0))]))
    base = dangling(M, n, ())
    def feet(P, i): w = 2 * math.pi * i / n; P.limb(("thighL", "shinL"), P.at("hips", M.S["thighL"]["head"]) + V(2 + 1.5 * math.sin(w), -17.5, 9 + 3 * math.sin(2 * w)), (.2, .1, -1)); P.aim("metaL", V(.05, -.8, .7), V(0, 0, -1)); P.world("footL", rx(-74 + 8 * math.sin(2 * w)))
    A.feet = feet; F = A.run(); return with_shade(M, *done(M, F, "hauled", loop=True, speed=17.0, events=[dict(frame=a, what="jerk", at="stilts") for a in J]))
def flail(M, n=98):
    hm = HOME(M); r0, b0 = hm["R"]["swing"][0][1], hm["R"]["blade"][0][1]; e = n - 1
    A = Act(M, n, soft=2.0, body=[(0, (0, 7, 0, -10, 0, -3)), (12, (0, 6, 1, -14, 4, -5)), (16, (-3, 12, 4, 0, 30, 8)), (24, (-3, 11, 4, -2, 34, 8)), (30, (3, 4, -2, -26, -30, -8)), (38, (4, 5, -1, -22, -36, -8)), (42, (3, 12, 4, 0, -30, 2)), (50, (-2, 5, -2, -26, 20, 2)), (58, (0, 7, 1, -14, 6, 0)), (62, (0, 15, 6, 14, 0, 0)), (68, (0, 14, 6, 14, 0, 0)), (73, (0, 1.5, -3, -40, 0, 0)), (84, (0, 3, -1, -30, 0, -2)), (e, (0, 7, 0, -10, 0, -3))], chest=[(0, (-14, 0, 6)), (17, (0, 20, 4)), (25, (0, 26, 4)), (31, (-14, -20, -4)), (39, (-10, -26, 0)), (43, (0, -16, 0)), (51, (-14, 18, 4)), (63, (12, 0, 0)), (74, (-24, 0, 0)), (e, (-14, 0, 6))],
        head=[(0, (-14, -8, -16)), (18, (-26, 14, 12)), (32, (0, -20, -34)), (44, (-28, 0, 10)), (52, (-4, 22, 24)), (64, (-34, 0, 0)), (75, (8, 0, -20)), (e, (-14, -8, -16))], jaw=[(0, 14), (30, 40), (42, 12), (51, 38), (64, 14), (73, 46), (e, 14)], sharp=[(a, 4, .7) for a in (15, 30, 41, 50, 61, 73)], breath=.8, look=(0, 14, -80),
        R=dict(swing=[(0, r0), (12, (50, -44, .78)), (16, (96, -8, .88)), (24, (104, -4, .90)), (28, (50, -24, 1.0)), (31, (-14, -28, 1.0)), (38, (-44, -18, .92)), (42, (-40, 14, .84)), (47, (4, -14, 1.0)), (51, (62, -18, 1.0)), (57, (70, -20, .88)), (62, (20, 86, .96)), (68, (14, 96, .97)), (71, (6, 20, 1.0)), (73, (2, -34, 1.02)), (84, (6, -36, .96)), (e, r0)], blade=[(0, b0), (20, (.7, -.7, .2, .3)), (28, (.8, -.3, .1, -.5)), (32, (.8, .6, .1, -.2)), (43, (.5, .5, .4, .4)), (48, (.8, .3, .1, -.5)), (53, (.8, -.6, .2, -.1)), (64, (.7, .1, .3, .7)), (72, (.8, 0, .4, -.6)), (74, (.85, 0, 0, -.5)), (e, b0)]))
    A.feet = dangling(M, n, (13, 28, 40, 60)); F = A.run(); fr = lambda a, b: min(range(a, b), key=lambda i: abs(F[i].at("sword", M.tip)[0])); lo = min(range(69, 78), key=lambda i: F[i].at("sword", M.tip)[1]); return with_shade(M, *done(M, F, "flail", (12, 26), [hit(M, F, fr(26, 34), "blade", (10, 2, 5), 8), hit(M, F, fr(44, 52), "blade", (10, 2, 5), 8), hit(M, F, lo, "blade", (2.5, 3, 5), 12)], links=[38, 57]))
def drop(M, n=84):
    hm = HOME(M); r0, b0 = hm["R"]["swing"][0][1], hm["R"]["blade"][0][1]; e = n - 1; y = [(0, 7), (8, 4), (13, 14), (20, 16), (25, 30), (33, 31), (39, 46), (46, 47)]
    A = Act(M, n, soft=1.6, body=[(a, (0 if a % 2 else 1.5, b, 2, -12 - (a % 5) * 3, 6 * math.sin(a), 6 * math.sin(a * 1.7))) for a, b in y] + [(50, (0, 26, 0, -6, 0, 0)), (52, (0, -5, -1, -34, 0, 0)), (60, (0, -4.5, -1, -32, 3, 2)), (68, (0, 0, 0, -22, -3, -4)), (e, (0, 7, 0, -10, 0, -3))], chest=[(0, (-14, 0, 6)), (40, (-22, 0, 0)), (50, (6, 0, 0)), (53, (-26, 0, 0)), (e, (-14, 0, 6))], head=[(0, (-14, -8, -16)), (14, (-30, 4, 10)), (40, (-36, 0, -10)), (50, (20, 0, 0)), (54, (-30, 0, 16)), (e, (-14, -8, -16))], jaw=[(0, 14), (46, 20), (52, 48), (62, 30), (e, 14)], sharp=[(12, 3, .7), (24, 3, .7), (38, 3, .7), (51, 4, .6)], breath=.5, look=(0, 8, -60),
        R=dict(swing=[(0, r0), (14, (56, -60, .84)), (40, (50, -70, .88)), (49, (80, 40, .92)), (53, (70, -24, .94)), (62, (66, -24, .90)), (e, r0)], blade=[(0, b0), (30, (.4, -.2, -.6, -.4)), (52, (.7, -.5, 0, -.4)), (e, b0)]))
    A.feet = dangling(M, n, (9, 21, 35)); F = A.run(); return with_shade(M, *done(M, F, "drop", (8, 48), [hit(M, F, 52, "R", (8, 2, 8), 12, at=ground(F[52]) + V(0, 1, 0))], events=[dict(frame=a, what="jerk", at="stilts") for a in (9, 21, 35)] + [dict(frame=48, what="let_go"), dict(frame=52, what="crash")]))
def whirl(M, n=124):
    K = Blade(M); hm = HOME(M); r0, b0 = hm["R"]["swing"][0][1], hm["R"]["blade"][0][1]; e = n - 1; f = dict(R=[(0, 10, (-11, 4), 14, 0), (20, 49, (-19, 9), 26, 5), (57, 72, (-16, 13), 34, 5), (80, 100, (-20, 7), 22, 5), (112, 999, (-11, 4), 14, 4)], L=[(0, 14, (11, -4), -14, 0), (24, 60, (18, -11), -26, 5), (68, 84, (20, -6), -34, 5), (91, 97, (16, -12), -18, 4), (108, 999, (11, -4), -14, 4)]); S0, S1, a0, a1, b_ = 12, 24, 26, 92, (94, 110)
    th = lambda i: 2 * math.pi * 3.25 * (lambda u: (.35 * u + .65 * u * u) if u < .62 else (.35 * .62 + .65 * .62 ** 2) + (u - .62) * (.35 + 1.3 * .62) if u < 1 else 0)(min(.999, max(0, (i - a0) / (a1 - a0)))); q = lambda i: math.pi * .5 + th(i)
    # what flies pulls: he hangs against it like a man with a heavy dog on a rope
    lean = lambda i: mj(i, 26, 40) * (1 - mj(i, 90, 100))
    A = Act(M, n, soft=2.4, body=[(0, (0, 7, 5, -3, 0, 0)), (20, (3, 2.5, 8, -8, -14, -5))] + [(i, (7.0 * math.sin(q(i) + math.pi) * lean(i), 1.6 + 1.1 * math.cos(2 * q(i)), 5 + 6.0 * math.cos(q(i)) * lean(i), -8 + 13 * math.cos(q(i)) * lean(i), 12 * math.cos(q(i) + .5) * lean(i), 14 * math.sin(q(i)) * lean(i))) for i in range(30, 94, 2)] + [(e, (0, 7, 5, -3, 0, 0))], chest=[(0, (-2, 0, 0))] + [(i, (3 + 8 * math.cos(q(i) - .5) * lean(i), 12 * math.sin(q(i) - .4) * lean(i), 6 * math.sin(q(i) - .5) * lean(i))) for i in range(30, 98, 2)] + [(e, (-2, 0, 0))], head=[(0, (0, 0, 0))] + [(i, (-4 - 8 * math.cos(q(i) - .9) * lean(i), -10 * math.sin(q(i) - .8) * lean(i), -9 * math.sin(q(i) - .8) * lean(i))) for i in range(32, 98, 2)] + [(e, (0, 0, 0))], jaw=[(0, 3), (30, 8), (46, 30), (88, 34), (100, 6), (e, 3)], feetR=f["R"], feetL=f["L"], breath=.4, look=(0, 14, -90),
        R=dict(swing=[(0, r0), (12, (44, -30, .84)), (24, (40, 44, .88)), (34, (24, 78, .95)), (90, (24, 78, .95)), (108, (44, -20, .84)), (e, r0)], blade=[(0, b0), (e, b0)], fingers=[(0, M.hilt), (S0, M.hilt), (S1, "fist"), (b_[1] - 4, "fist"), (b_[1], M.hilt), (e, M.hilt)]), L=dict(swing=[(0, (34, -46, .84)), (30, (60, -24, .84))] + [(i, (84 + 22 * math.cos(q(i) - .7), -10 + 16 * math.sin(q(i) - .7), .90)) for i in range(36, 92, 3)] + [(102, (60, -36, .84)), (e, (34, -46, .84))], palm=[(0, (-.6, -.2, .5)), (40, (-.2, -1, 0)), (90, (-.2, -1, 0)), (e, (-.6, -.2, .5))], fingers=[(0, "claw"), (40, "splay"), (90, "splay"), (e, "claw")]))
    F0 = A.run(); sw, plus = [None] * n, [None] * n
    for i, P in enumerate(F0):
        h_ = K.held(P); a = palm_at(M, P, "R"); el = math.radians(-90 + 90 * mj(i, 24, 44)); el = el if a[1] > 0 else el; r = 8 + 74 * mj(i, 30, 60) * (1 - mj(i, 84, 98)); goal = 16.0; dip = -math.asin(min(.95, max(0, a[1] - goal) / (r + 30))) if i > 30 else el; el = el * (1 - mj(i, 30, 46)) + dip * mj(i, 30, 46); d = V(math.sin(q(i)) * math.cos(el), math.sin(el), -math.cos(q(i)) * math.cos(el)); tan = V(math.cos(q(i)), 0, math.sin(q(i))); free = K.from_ring(a + d * r, d, tan); w = mj(i, S0, S1) * (1 - mj(i, *b_)); T = mix(h_, free, w) if w > 0 else h_; sw[i] = T; out_ = S0 < i < b_[1]
        pl = chain_at(a, K.ring(T), 0) if out_ else {f"seg{j}": (np.eye(3), a, 1e-3) for j in range(NSEG)}; plus[i] = ({k_: (R_, t_, (1, v, 1) if v > 2e-3 else (1e-3,) * 3) for k_, (R_, t_, v) in pl.items()}, max(1e-3, 1 - mj(i, S0 - 2, S0 + 5) + mj(i, b_[1] - 2, b_[1] + 10)))
    A.after.append(lambda i, P: (P.R.__setitem__("sword", sw[i][0]), P.H.__setitem__("sword", sw[i][1]))); F = A.run(); hits = []
    for i in range(44, 92):
        x0, x1 = (F[j].at("sword", M.tip) for j in (i - 1, i))
        if x0[0] * x1[0] <= 0 and x1[2] < -40: hits.append(hit(M, F, i, "blade", (14, 2, 14), 9)); hits[-1]["ring"] = True
    return done(M, F, "whirl", (12, 44), hits, plants=f, plus=plussed(M, F, plus, K), more=lambda i: [(CQ, drawn(plus[i][0]))])
CQ = chain_quads()
def plussed(M, F, plus, K):
    piv = {b: M.S[b]["head"] for b in M.S.names()}; lk = [b for b in M.S.names() if b.startswith("link")]
    def f(i):
        o = dict(plus[i][0]); z = plus[i][1]
        if z < .999: T = F[i].bones(); sR, st = T["sword"]; c1 = sR @ K.pom + st; [o.__setitem__(b, (T[b][0], T[b][1] + (c1 - (T[b][0] @ piv[b] + T[b][1])) * (1 - z), (z, z, z))) for b in lk]
        return o
    return f
SG = None
def cleave(M, n=92):
    hm = HOME(M); r0, b0 = hm["R"]["swing"][0][1], hm["R"]["blade"][0][1]; e = n - 1; f = dict(R=[(0, 14, (-11, 4), 14, 0), (24, 72, (-13, 13), 20, 5), (84, 999, (-11, 4), 14, 4)], L=[(0, 32, (11, -4), -14, 0), (42, 74, (11, -17), -8, 8), (86, 999, (11, -4), -14, 5)])
    side = lambda i, P: None
    def both(i, P):
        """the left hand under the right one on the grip"""
        g = P.at("handR", M.B.hands["R"].along * 0 + M.S["sword"]["head"]); Rh = P.R["handR"]; d = Rh @ unit(M.S["sword"]["tail"] - M.S["sword"]["head"]); al = Rh @ M.B.hands["R"].along; bk = Rh @ M.B.hands["R"].back; g = g - d * 6.5; al2 = unit(al * .4 + V(-.9, 0, 0)); al2 = unit(al2 - d * (al2 @ d)); bk2 = np.cross(d, al2) * (SG or -Blade(M).side); return g - al2 * 5.6 * HS + bk2 * 1.7 * HS, al2, bk2
    A = Act(M, n, body=[(0, (0, 7, 5, -3, 0, 0)), (24, (0, 7.5, 10, 12, 4, 0)), (36, (0, 8, 11, 16, 5, 0)), (43, (0, 1.5, 0, -34, -2, 0)), (56, (0, 1.5, 0, -32, -2, 0)), (66, (0, 4, 5, -14, 4, 0)), (e, (0, 7, 5, -3, 0, 0))], chest=[(0, (-2, 0, 0)), (26, (14, 6, 0)), (37, (18, 8, 0)), (44, (-20, -4, 0)), (58, (-14, 0, 0)), (e, (-2, 0, 0))], head=[(0, (0, 0, 0)), (30, (6, 0, 4)), (45, (8, 0, -4)), (e, (0, 0, 0))], jaw=[(0, 3), (34, 4), (42, 40), (58, 10), (e, 3)], feetR=f["R"], feetL=f["L"], sharp=[(42, 7, .9)], breath=.5, look=(0, 14, -80),
        R=dict(swing=[(0, r0), (14, (30, 0, .84)), (26, (8, 80, .84)), (36, (4, 98, .84)), (39, (2, 50, .94)), (42, (-4, -18, 1.0)), (45, (-4, -34, 1.0)), (57, (0, -34, .98)), (66, (20, -34, .84)), (e, r0)], blade=[(0, b0), (26, (.2, .1, .5, 1)), (37, (.1, .1, 0, 1)), (41, (.8, 0, .3, -.6)), (44, (.8, 0, .1, -.8)), (58, (.8, 0, .1, -.8)), (66, (.6, 0, .4, -.7)), (e, b0)]), L=dict(swing=[(0, (34, -46, .84)), (14, (20, 0, .8)), (30, (0, 60, .8)), (60, (0, -30, .9)), (74, (30, -30, .8)), (e, (34, -46, .84))], palm=[(0, (-.6, -.2, .5)), (e, (-.6, -.2, .5))], fingers=[(0, "claw"), (16, "claw"), (26, "fist"), (58, "fist"), (64, "splay"), (e, "claw")]))
    F = A.run(); A.after.append(lambda i, P: None)
    keep = [both(i, P) for i, P in enumerate(F)]; A.k["L"]["hold"] = [(30, 56, 14, 16, lambda i: keep[i])]; F = A.run(); c = min(range(39, 50), key=lambda i: F[i].at("sword", M.tip)[1]); return done(M, F, "cleave", (12, 38), [hit(M, F, c, "blade", (2.5, 3, 5), 16)], plants=f)
def stagger(M, n=52):
    hm = HOME(M); ph = M.phase; e = n - 1; B0, C0, H0 = V(*hm["body"][0][1]), V(*hm["chest"][0][1]), V(0, 0, 0) if ph == 4 else V(-14, -8, -16) if ph == 3 else V(4, 0, -8); j0 = {3: 14, 4: 3}.get(ph, 5); add = lambda b, *ks: [(0, b)] + [(f, b + V(*d)) for f, d in ks] + [(e, b)]
    arm = lambda q, k: dict(swing=[(0, hm[q]["swing"][0][1]), (6, V(*hm[q]["swing"][0][1]) + V(46, 60, .06) * k), (16, V(*hm[q]["swing"][0][1]) + V(30, 26, 0) * k), (30, V(*hm[q]["swing"][0][1]) + V(6, -6, -.1) * k), (e, hm[q]["swing"][0][1])])
    fR, fL = hm["feetR"][0], hm["feetL"][0]; k = dict(feetR=[(0, 3, fR[2], fR[3], 0), (10, 34, (fR[2][0] - 3, fR[2][1] + 13), fR[3] + 10, 6), (44, 999, fR[2], fR[3], 3)], feetL=[(0, 9, fL[2], fL[3], 0), (17, 24, (fL[2][0] + 3, fL[2][1] + 10), fL[3] - 8, 6), (34, 999, fL[2], fL[3], 3)]) if ph != 3 else {}
    A = Act(M, n, soft=1.8, body=add(B0, (5, (-3, -1, 8, 24, -14, 7)), (13, (-2, -5, 13, 8, -8, 9)), (22, (1, -4, 12, -10, 6, -4)), (34, (0, -2, 5, -8, 2, 0))), chest=add(C0, (5, (22, -14, 6)), (14, (6, -8, 0)), (24, (-14, 6, 0))), head=add(H0, (5, (34, -20, 26)), (13, (-4, 16, -14)), (22, (-22, -8, 4)), (36, (-6, 0, 0))), jaw=[(0, j0), (6, 40), (18, 24), (32, 12), (e, j0)], sharp=[(3, 4, .8)], breath=.6, R=arm("R", 1.0), L=arm("L", .8), **k)
    if ph == 3: A.feet = dangling(M, n, (3, 14))
    F = A.run(); x = done(M, F, "stagger"); return with_shade(M, *x) if ph == 3 else x
def idle3(M, n=88):
    """held, not standing: tugged at, never at an even beat"""
    J = (6, 30, 47, 70); yk = lambda i, a, w=8.0: (lambda d: math.exp(-d / w) * (1 - math.exp(-d / 1.6)) * 1.7)((i - a) % n); hm = HOME(M); B0, C0, S0 = V(*hm["body"][0][1]), V(*hm["chest"][0][1]), V(*hm["R"]["swing"][0][1]); g = lambda i: 1 - max(0, 1 - min(i, n - i) / 6.0)          # it begins and ends in the common stance
    I = range(0, n, 2); w = lambda i: 2 * math.pi * i / n
    A = Act(M, n, True, soft=1.0, body=[(i, B0 + g(i) * V(1.5 * math.sin(w(i)) + 2.5 * yk(i, 70), 3.6 * yk(i, 6) - 2.0 * yk(i, 47) + .7 * math.sin(2 * w(i)), 1.2 * math.sin(w(i) + 1), 8 * yk(i, 6) - 5 * yk(i, 47), 6 * math.sin(w(i)) - 10 * yk(i, 70), 6 * yk(i, 47) - 4 * yk(i, 30))) for i in I], chest=[(i, C0 + g(i) * V(12 * yk(i - 2, 30) - 5 * yk(i - 2, 47), -7 * math.sin(w(i)), -8 * yk(i - 2, 30))) for i in I],
        head=[(i, V(-14, -8, -16) + g(i) * V(5 * math.sin(w(i)) - 14 * yk(i - 3, 47) + 26 * yk(i - 3, 30), 20 * yk(i - 3, 70), -12 * yk(i - 3, 6) + 12 * yk(i - 3, 70))) for i in I], jaw=[(i, 14 + g(i) * (14 * yk(i - 2, 30) + 5 * yk(i - 2, 6))) for i in I], breath=.5, look=(0, 14, -80), R=dict(swing=[(i, S0 + g(i) * V(6 * yk(i, 70), 26 * yk(i, 30) + 8 * yk(i, 70), .03 * yk(i, 30))) for i in I]))
    A.feet = dangling(M, n, ()); F = A.run(); return with_shade(M, *done(M, F, "idle", loop=True))
def idle4(M, n=100):
    """he waits, and he has time: deep breath, the sword turned over once in the fist, one finger after the other"""
    hm = HOME(M); a, b = hm["R"], hm["L"]; A = Act(M, n, True, body=[(0, hm["body"][0][1]), (26, (-1.6, 8.2, 5, 0, 3, 1.5)), (52, (0, 6.4, 5, -4, 0, 0)), (78, (1.8, 7.8, 5, -1, -4, -1.5))], chest=[(0, hm["chest"][0][1]), (28, (3, -4, 0)), (54, (-4, 0, 0)), (80, (2, 5, 0))], head=[(0, (0, 0, 0)), (30, (2, 2, 5)), (56, (-2, 0, -3)), (82, (2, -2, -6))], jaw=[(0, 3), (28, 9), (54, 3), (80, 8)], breath=.8, look=(0, 20, -90),
        R=dict(swing=[(0, a["swing"][0][1]), (40, (40, -46, .87)), (74, (30, -52, .85))], blade=[(0, a["blade"][0][1]), (22, (.35, .10, .10, -1)), (44, (.30, -.10, .55, -.75)), (70, (.35, .30, .25, -.9))]), L=dict(swing=[(0, b["swing"][0][1]), (36, (40, -40, .82)), (72, (28, -52, .85))], fingers=[(0, "claw"), (24, "splay"), (44, "claw"), (66, "limp"), (86, "claw")]))
    return done(M, A.run(), "idle", loop=True)
def roar(M, n=66):
    hm = HOME(M); ph = M.phase; e = n - 1; B0, C0 = V(*hm["body"][0][1]), V(*hm["chest"][0][1]); H0 = V(0, 0, 0) if ph == 4 else V(-14, -8, -16) if ph == 3 else V(4, 0, -8); j0 = {3: 14, 4: 3}.get(ph, 5); I = range(22, 48, 2); a, b = hm["R"]["swing"][0][1], hm["L"]["swing"][0][1]; sh_ = lambda i, k: k * math.sin(i * 2.7)
    A = Act(M, n, soft=1.8, body=[(0, B0), (11, B0 + V(0, -4, 3, -14, 0, 0)), (19, B0 + V(0, 3, 1, 14, 0, 0)), (46, B0 + V(0, 3, 1, 12, 0, 0)), (e, B0)], chest=[(0, C0), (11, C0 + V(-10, 0, 0)), (19, C0 + V(20, 0, 0)), (46, C0 + V(18, 0, 0)), (e, C0)], head=[(0, H0), (11, H0 * .4 + V(-14, 0, 0)), (19, V(10, 0, 0))] + [(i, V(12 + sh_(i, 1.5), sh_(i + 1, 5), sh_(i, 5))) for i in I] + [(e, H0)], jaw=[(0, j0), (11, 0), (18, 46)] + [(i, 44 + sh_(i, 4)) for i in I] + [(e, j0)], sharp=[(17, 6, .9), (34, 14, .7)], breath=.3, look=(0, 18, -90),
        R=dict(swing=[(0, a), (11, (16, -56, .70)), (20, (86, 2, .96)), (46, (84, -2, .95)), (e, a)], palm=[(0, hm["R"]["palm"][0][1]), (20, (0, 0, -1)), (46, (0, 0, -1)), (e, hm["R"]["palm"][0][1])]), L=dict(swing=[(0, b), (11, (14, -50, .62)), (20, (88, 6, .95)), (46, (86, 2, .94)), (e, b)] if ph != 3 else [(0, b), (e, b)], palm=[(0, (-.5, -.5, .6)), (20, (0, 0, -1)), (46, (0, 0, -1)), (e, (-.5, -.5, .6))], fingers=[(0, "claw"), (19, "splay"), (46, "splay"), (e, "claw")] if ph != 3 else [(0, "limp")]))
    if ph == 3: A.feet = dangling(M, n, (14,))
    F = A.run(); x = done(M, F, "roar", (0, 18), events=[dict(frame=18, what="roar")]); return with_shade(M, *x) if ph == 3 else x
def pant(M):
    """out of breath: THE opening, so it must be read from far. He sinks, the head hangs, the jaw falls open, one hand looks for the floor; three heavy breaths, each a little smaller; then he gathers himself and that is the warning that it is over
    1 leans on the long arm, 2 the same but shorter and shaking, 3 the threads go slack and he hangs like washing, 4 stands over his sword"""
    ph = M.phase; n = {1: 76, 2: 60, 3: 70, 4: 58}[ph]; hm = HOME(M); e = n - 1; B0, C0, H0 = V(*hm["body"][0][1]), V(*hm["chest"][0][1]), V(0, 0, 0) if ph == 4 else V(-14, -8, -16) if ph == 3 else V(4, 0, -8); j0 = {3: 14, 4: 3}.get(ph, 5); T = 13 if ph in (1, 3) else 10; a_, b_ = 13, n - 17
    S_ = {1: V(1.5, -4.2, -1, -13, -6, -3), 2: V(1, -3.4, 0, -12, 7, 3), 3: V(-2, -9, 4, -16, 10, 7), 4: V(1, -2.6, 1, -13, 0, 0)}[ph]; k = 1.5 if ph < 3 else 1.2; I = range(a_, b_ + 1, 2); br = lambda i, d=0.0: math.sin(2 * math.pi * (i - a_ - d) / T) * (1 - .4 * (i - a_) / (b_ - a_)); tw = (lambda i: .8 * math.sin(i * 2.9)) if ph == 2 else (lambda i: 0.0)
    body = [(0, B0), (5, B0 + V(0, 1.2, 0, 4, 0, 0))] + [(i, B0 + S_ + V(tw(i) * .4, .55 * k * br(i), 0, 2.4 * k * br(i), tw(i), 0)) for i in I] + [(n - 7, B0 + V(0, 1.0, .5, 5, 0, 0)), (e, B0)]
    chest = [(0, C0), (5, C0 + V(5, 0, 0))] + [(i, C0 + V(-11 + 5.5 * k * br(i, 1.5), 0, S_[5])) for i in I] + [(n - 7, C0 + V(8, 0, 0)), (e, C0)]
    hang = V(-30, 0, 0) if ph < 3 else V(-26, 14, 10) if ph == 3 else V(-34, 0, 0); head = [(0, H0), (6, H0 + V(8, 0, 0))] + [(i, H0 * .3 + hang + V(7 * k * br(i, 3), 2 * tw(i), 2.5 * br(i, 5))) for i in I] + [(n - 6, H0 + V(10, 0, 0)), (e, H0)]
    jaw = [(0, j0), (5, j0 + 4)] + [(i, 27 + 10 * br(i, 2.5)) for i in I] + [(n - 7, 6), (e, j0)]; r0, l0 = hm["R"]["swing"][0][1], hm["L"]["swing"][0][1]; ends = lambda v, *q: [(0, v)] + list(q) + [(e, v)]; pr, pl = hm["R"]["palm"][0][1], hm["L"]["palm"][0][1]
    if ph < 3:
        R = dict(swing=ends(r0, (7, (40, -40, .84)), (15, (24, -64, .97)), (b_, (24, -65, .97)), (n - 8, (40, -44, .84))), palm=ends(pr, (14, (0, -1, -.35)), (b_, (0, -1, -.35))), fingers=ends("rest", (13, "splay"), (b_, "splay")), flex=[(0, 6), (14, -34), (b_, -34), (e, 6)])
        L = dict(swing=ends(l0, (14, (22, -74, .80)), (b_, (20, -76, .80))), palm=ends(pl), fingers=ends("claw", (14, "limp"), (b_, "limp"), (n - 7, "claw")), flex=[(0, 14), (15, 4), (b_, 4), (e, 14)])
    elif ph == 3: R = dict(swing=ends(r0, (8, V(*r0) + V(4, 6, 0)), (18, V(*r0) + V(-8, -14, .04)), (b_, V(*r0) + V(-9, -15, .04)), (n - 7, V(*r0) + V(4, 8, 0)))); L = dict(swing=ends(l0))
    else:
        R = dict(swing=ends(r0, (7, (44, -30, .82)), (15, (30, -46, .80)), (b_, (30, -47, .80)), (n - 8, (44, -40, .84))), blade=ends(hm["R"]["blade"][0][1], (15, (.35, .06, -.80, -.60)), (b_, (.35, .06, -.80, -.60))))
        L = dict(swing=ends(l0, (14, (26, -62, .80)), (b_, (25, -63, .80))), fingers=ends("claw", (14, "limp"), (b_, "limp"), (n - 7, "claw")))
    A = Act(M, n, soft=1.4, body=body, chest=chest, head=head, jaw=jaw, breath=0.0, thud=[(14, .5)] if ph != 3 else [], R=R, L=L)
    if ph == 3: A.feet = dangling(M, n, ())
    F = A.run(); x = done(M, F, "pant", events=[dict(frame=f, what="breath") for f in range(a_ + 3, b_, T)], open=(4, n - 9)); return with_shade(M, *x) if ph == 3 else x
MORE = {1: {}, 2: dict(walk=hunt), 3: dict(idle=idle3, walk=hauled, flail=flail, drop=drop), 4: dict(idle=idle4, whirl=whirl, cleave=cleave)}
if __name__ == "__main__":
    import engine
    for ph, d in MORE.items():
        todo = {k: v for k, v in {**d, "stagger": stagger, "roar": roar, "pant": pant}.items() if not sys.argv[1:] or f"{k}{ph}" in sys.argv[1:]}
        if not todo: continue
        M = engine.cast(ph, True); M.phase = ph; stance(ph)
        for k, fn in todo.items(): F, x = fn(M); check(M, F, x); m = len(F); print(look(M, F, x, out=f"{k}{ph}", frames=[round(j * (m - 1 if not x["loop"] else m) / (15 if not x["loop"] else 15)) for j in range(15 + (not x["loop"]) * 0)], sc=2.6, at=(0, 36, -24)), flush=True)
