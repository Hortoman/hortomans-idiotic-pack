"""SHORT BLOWS THAT GROW INTO LONG STRINGS. Every other move begins and ends standing (H). These do not: where one ends, the next begins, so the swing that has just been spent is the wind-up of the one that follows, and nothing is taken back.
    two linking stances:  a  the right limb (or the blade) has crossed over to his left and hangs there, the left one is cocked        b  the other way round
    open_a, open_b        H -> a, b        the only ones with a full warning            off_a, off_b          the same two for somebody who stands under him: he springs back a block and a half and the swing finds what is left there
    a_b, b_a    the links: quick, because half of them is already done; each steps a block forward
    slam_a, slam_b        a, b -> H        the end that hurts: everything goes up, waits, falls. slam_a_late, slam_b_late wait longer and look the same until then
    reach_a, reach_b      a, b -> H        the end for who has stepped back: a long stab, three to four blocks forward
    back_a, back_b        a, b -> H        he lets it go, and stands there with nothing done: the player's turn
Which follows which, and when it is over, the fight decides at every joint (boss_kit.js, strings).
python3 strings.py [name+phase ...] -> /tmp/moves"""
from basics import *
P1 = dict(open=36, link=28, coil=12, slam=62, hold=9, reach=60, back=34, step=9.0, off=13.0, far=30.0, power=(5, 5, 10, 8))
P2 = dict(open=28, link=20, coil=8, slam=52, hold=6, reach=50, back=27, step=11.0, off=17.0, far=28.0, power=(5, 5, 10, 8))
P4 = dict(open=30, link=22, coil=9, slam=58, hold=8, reach=56, back=30, step=12.0, off=16.0, far=32.0, power=(7, 7, 13, 11))
PACE = {1: P1, 2: P2, 4: P4}
def stances(M):
    hm = HOME(M); one = lambda k: hm[k][0][1]; arm = lambda q: {k: v[0][1] for k, v in hm[q].items()}; foot = lambda k: (hm[k][0][2], hm[k][0][3])
    H_ = dict(body=one("body"), chest=one("chest"), head=(0, 0, 0) if M.phase == 4 else (4, 0, -8), jaw=3 if M.phase == 4 else 5, R=arm("R"), L=arm("L"), feetR=foot("feetR"), feetL=foot("feetL"))
    if M.phase == 4:
        a = dict(body=(3, 4.4, 3, -13, -28, -5), chest=(-6, -26, -5), head=(4, 6, 0), jaw=9, R=dict(swing=(-50, -24, .82), palm=(.6, -.2, .5), fingers=M.hilt, blade=(.4, .92, .18, .12)), L=dict(swing=(66, -30, .84), palm=(-.3, -.3, -.8), flex=0, fingers="splay"), feetR=((-13, -9), 4), feetL=((11, 5), -20))
        b = dict(body=(-3, 4.8, 3, -11, 26, 5), chest=(-2, 26, 5), head=(4, -6, 2), jaw=9, R=dict(swing=(92, 2, .90), palm=(.6, -.2, .5), fingers=M.hilt, blade=(.6, -.72, .28, .30)), L=dict(swing=(16, -38, .72), palm=(-.6, -.2, .5), flex=10, fingers="claw"), feetR=((-13, 8), 20), feetL=((12, -11), -8))
    else:
        a = dict(body=(4, 6.4, 5, -20, -28, -6), chest=(-8, -26, -5), head=(2, 4, -16), jaw=12, R=dict(swing=(-38, -36, .88), palm=(.4, -.2, 1), flex=24, fingers="claw"), L=dict(swing=(92, -12, .86), palm=(-.4, -.4, -1), flex=-18, fingers="splay"), feetR=((-13, -6), 6), feetL=((10, 6), -20))
        b = dict(body=(-3.6, 6.8, 5, -18, 25, 5), chest=(-6, 23, 5), head=(4, -4, 0), jaw=12, R=dict(swing=(102, -6, .92), palm=(.2, -.5, -1), flex=-24, fingers="splay"), L=dict(swing=(-30, -40, .80), palm=(-.5, -.2, 1), flex=26, fingers="hook"), feetR=((-14, 11), 20), feetL=((11, -11), -8))
    return dict(H=H_, a=a, b=b)
_DONE = {}
def level(M, S):
    """the hips go where such a stance can be stood in, once and for all: a clip that begins there must find him exactly where the last one left him"""
    import balance as BL
    for _ in range(4):
        A = Act(M, 24, soft=1, **keys(S, S, 24, {})); A.heavy = np.zeros((24, 2)); A.give = np.zeros((24, 3)); F = A.draw(); d = BL.settle(A, F)[12]; x, y, z, *r = S["body"]; S["body"] = (x + .8 * float(d[0]), y, z + .8 * float(d[1]), *r)
    return S
def keys(S0, S1, n, mid, step=0.0, walk=(None, None), breath=.4):
    """mid: {body: [...], chest: ..., R: {swing: [...]}, ...} between the first and the last picture, which are the two stances. walk: (leaves, lands) of the right and of the left foot; step: how far forward all of it goes"""
    e = n - 1; w = lambda a, b, q: [(0, a)] + [z for z in q if 0 < z[0] < e - 1.5] + [(e, b)]; k = {c: w(S0[c], S1[c], mid.get(c, ())) for c in ("body", "chest", "head", "jaw")}
    for q in "RL": k[q] = {c: w(S0[q][c], S1[q][c], mid.get(q, {}).get(c, ())) for c in S0[q] if c in S1[q]}
    for q, t in zip("RL", walk):
        (p0, y0), (p1, y1) = S0["feet" + q], S1["feet" + q]
        k["feet" + q] = [(0, 999, p0, y0, 0)] if t is None else [(0, t[0], p0, y0, 0), (t[1], 999, (p1[0], p1[1] - step), y1, 5 + .12 * abs(step))]
    return dict(breath=breath, look=(0, 16, -80), **k)
def cut(M, name, s0, s1, n, mid, blows=(), step=0.0, go=(0, 1), walk=(None, None), **k):
    Z = _DONE.setdefault(M.phase, {}); Z or Z.update({q: (v if q == "H" else level(M, v)) for q, v in stances(M).items()}); T = np.array([-step * mj(i, *go) for i in range(n)]); x = k.pop("x", {})
    A = Act(M, n, soft=1.5, **{**keys(Z[s0], Z[s1], n, mid, step, walk), **k}); A.shift = T; A.k["lock"] = (3, 6)
    win = np.array([mj(i, 0, 6) * (1 - mj(i, n - 8, n - 1)) for i in range(n)])[:, None]; A.k["window"] = win; F = A.run()
    tip = lambda i: (F[i].at("sword", M.tip) if M.phase == 4 else None); hits = []
    for (a, b, q, size, pw, how) in blows:
        at = (lambda i: tip(i)) if q == "blade" else (lambda i: hand_at(M, F[i], q)); f = min(range(a, b), key=(lambda i: abs(at(i)[0])) if how == "cross" else (lambda i: at(i)[1]) if how == "down" else (lambda i: at(i)[2] - T[i])); hits.append({**hit(M, F, f, q, size, pw), **({"thrust": True} if how == "far" else {})})
    F, y = done(M, F, name, x.get("tell", (0, 0)), hits, travel=T, plants=dict(R=A.k["feetR"], L=A.k["feetL"]), **{z: v for z, v in x.items() if z != "tell"}); y["frm"], y["to"] = s0, s1; return on_spot_keep(F, y)
def on_spot_keep(F, y): return F, y
# ---- the four kinds, each for the limb that does it. Beasts: a is the end of the right arm's cut, b of the left's. The lord: a is the blade on his left, b on his right
def swings(M):
    """the way of the limb from cocked (over there) to spent (over here): share of the time -> key"""
    if M.phase == 4:
        return dict(a=dict(R=dict(swing=[(0, (112, 0, .95)), (.34, (62, -20, 1)), (.55, (10, -28, 1.03)), (.78, (-36, -26, .97))], blade=[(0, (.7, -.4, .3, .3)), (.40, (.9, -.3, .4, -.2)), (.70, (.9, .3, .4, -.3))]), L=dict(swing=[(0, (30, -24, .64)), (.6, (60, -26, .80))])),
            b=dict(R=dict(swing=[(0, (-56, -28, .74)), (.34, (-22, -26, .95)), (.55, (30, -20, 1.03)), (.78, (74, -2, .98))], blade=[(0, (.3, .95, .1, .3)), (.40, (.8, .5, .1, -.35)), (.70, (.8, -.5, .3, -.2))]), L=dict(swing=[(0, (72, -30, .82)), (.6, (34, -30, .74))])))
    return dict(a=dict(R=dict(swing=[(0, (108, -4, .95)), (.30, (72, -18, 1)), (.55, (16, -32, 1.03)), (.80, (-28, -35, .97))], palm=[(0, (.3, -.4, -1)), (.5, (1, -.1, .1))], flex=[(0, -28), (.6, 22)], fingers=[(0, "splay"), (.6, "claw")]), L=dict(swing=[(0, (28, -34, .58)), (.7, (80, -16, .82))], fingers=[(0, "hook")])),
        b=dict(L=dict(swing=[(0, (98, -8, .84)), (.30, (52, -24, 1)), (.55, (8, -34, 1.03)), (.80, (-26, -36, .96))], palm=[(0, (-.4, -.4, -1)), (.5, (-1, -.1, .1))], flex=[(0, -20), (.6, 26)], fingers=[(0, "splay"), (.6, "claw")]), R=dict(swing=[(0, (30, -30, .72)), (.7, (84, -12, .88))], fingers=[(0, "claw")])))
def blow(M, name, s0, to, n, c, step, first):
    """c: the picture in which the limb is furthest back. Then five or six pictures, and it is over there"""
    lord = M.phase == 4; sg = 1 if to == "a" else -1; B = stances(M)[to]["body"]; s = 9 if lord else 8; W = swings(M)[to]; at = lambda q: [(c + u * s, v) for u, v in q]; big = 1.0 if first else .55
    side = B[4]; mid = dict(body=[(c - 1, (-3.4 * sg, (5 if lord else 9), 8 + 1.5 * big, (-7 if lord else -7), -side * (.70 + .35 * big), 4 * sg)), (c + s * .5, (0, (2.6 if lord else 4.6), -.5, -24, side * .2, 0)), (c + s + 3, (3.6 * sg, 3.8 if lord else 5.6, 2.5, -20, side * 1.18, -6 * sg))],
        chest=[(c, (-1, 24 if side < 0 else -24, 4 * sg)), (c + s * .6, (-12, side * .35, 0)), (c + s + 3, (-9, side * 1.05, -5 * sg))], head=[(c, (6, -2 * sg, 6)), (c + s * .6, (0, 0, -6)), (c + s + 4, (4, 6 * sg, -12))], jaw=[(c - 1, 3), (c + s * .5, 30), (c + s + 5, 16)],
        **{q: {k: at(v) for k, v in W[q].items()} for q in W})
    lead = (c - 3, c + 5); trail = (c + s - 1, min(n - 3, c + s + 8)); walk = (lead, trail) if to == "a" else (trail, lead); pw = PACE[M.phase]["power"][0]; q = "blade" if lord else "R" if to == "a" else "L"
    return cut(M, name, s0, to, n, mid, [(c + 1, c + s + 2, q, (9, 2.5, 5) if lord else (7, 2, 3), pw, "cross")], step, (c - 5, c + 7) if step > 0 else (4, c + 3), walk if step > 0 else ((4, 12), (9, c + 3)) if to == "a" else ((9, c + 3), (4, 12)), sharp=[(c + s * .5, 5, .85)], thud=[(c + 6, .6)], x=dict(tell=(2, c)))
def slam(M, name, s0, n, hold):
    """everything goes up over his head on the swing that was left in it, stands there, and comes down in front of him. Both hands; the lord takes the hilt high and lets his back do it"""
    lord = M.phase == 4; up, top = 17, 17 + hold; c = top + 7; sd = 1 if s0 == "a" else -1
    mid = dict(body=[(7, (1.5 * sd, 5, 7, -8, -12 * sd, 0)), (up, (0, 9.4 if lord else 13, 10, 11, 4 * sd, 0)), (top, (0, 9.8 if lord else 13.6, 10.6, 14, 3 * sd, 0)), (c, (0, 1.4 if lord else 2.2, 0, -37, 0, 0)), (c + 14, (0, 2, 1.5, -32, 0, 0))], chest=[(up, (12, 6 * sd, 0)), (top + 1, (16, 5 * sd, 0)), (c + 1, (-21, 0, 0)), (c + 15, (-14, 0, 0))],
        head=[(up, (-2, 0, 8)), (c + 1, (9, 0, -10)), (c + 16, (8, 0, -16))], jaw=[(up, 4), (c, 44), (c + 14, 14)])
    if lord:
        mid["R"] = dict(swing=[(7, (30 if sd < 0 else -10, 24, .88)), (up, (10, 90, .93)), (top, (5, 102, .95)), (top + 4, (4, 40, 1)), (c, (-2, -22, 1.03)), (c + 3, (-2, -36, 1)), (c + 14, (10, -38, .92))], blade=[(8, (.4, .2 * sd, .6, .5)), (up, (.1, .1, .2, 1)), (top, (.1, .1, 0, 1)), (top + 4, (.8, 0, .3, -.5)), (c, (.8, 0, .1, -.8)), (c + 14, (.7, 0, .1, -.8))]); mid["L"] = dict(swing=[(10, (60, -10, .84)), (up, (84, 14, .92)), (top, (88, 18, .93)), (c, (70, -24, .90)), (c + 12, (50, -34, .84))], fingers=[(up, "splay"), (c + 8, "claw")])
    else:
        for q in "RL": z = 1 if q == "R" else .92; mid[q] = dict(swing=[(8, (40, 20, .82 * z)), (up, (20, 88, .97 * z)), (top, (15, 101, .99 * z)), (top + 4, (9, 40, 1)), (c, (4, -28, 1.03)), (c + 4, (4, -45, 1)), (c + 14, (14, -50, .87))], palm=[(up, (0, .4, -1)), (c, (0, -1, -.3)), (c + 14, (.2 if q == "R" else -.2, -.6, .7))], flex=[(up, -30), (c, 10)], fingers=[(up, "splay"), (c + 6, "claw")])
    walk = ((20, 26), (c - 6, c + 2)) if s0 == "b" else ((c - 6, c + 2), (20, 26))
    return cut(M, name, s0, "H", n, mid, [(c - 4, c + 4, "blade" if lord else "R", (3, 4, 4), PACE[M.phase]["power"][2], "down")], PACE[M.phase]["step"] * .7, (c - 8, c + 1), walk, sharp=[(c - 1, 6, .8)], thud=[(c, 2.0)], x=dict(tell=(4, top), open=(c + 6, n - 8)))
def reach(M, name, s0, n):
    """he has seen that you stepped back. The cocked limb does not swing: it goes straight out, and he falls after it, one leg long behind him"""
    lord = M.phase == 4; q = "R" if lord or s0 == "b" else "L"; o = "L" if q == "R" else "R"; sd = 1 if q == "R" else -1; c, s, far = 18, 6, PACE[M.phase]["far"]
    mid = dict(body=[(9, (-3 * sd, 5, 10, -8, 26 * sd, 3)), (c - 2, (-3 * sd, 3 if lord else 5, 12, -12, 32 * sd, 4 * sd)), (c + s, (1 * sd, 2 if lord else 2.4, -3, -33, -16 * sd, -3 * sd)), (c + s + 10, (1 * sd, 2.4 if lord else 3, -2, -29, -14 * sd, -3 * sd))], chest=[(c - 1, (2, 22 * sd, 4)), (c + s, (-14, -18 * sd, -3)), (c + s + 10, (-10, -14 * sd, 0))], head=[(c - 1, (4, 0, 4)), (c + s, (0, 0, -4)), (c + s + 12, (6, 0, -14))], jaw=[(c - 2, 2), (c + s, 38), (c + s + 10, 14)])
    arm = dict(swing=[(9, (110, -14, .62)), (c - 1, (104, -20, .54)), (c + 2, (40, -20, .80)), (c + s, (-6, -13 if lord or q == "L" else -25, 1.05)), (c + s + 7, (-7, -16 if lord or q == "L" else -28, 1.03)), (c + s + 16, (14, -36, .84))])
    if lord: arm["blade"] = [(9, (.3, -.3, 0, -.6)), (c, (.2, -.1, -.02, -1)), (c + s, (.3, .05, -.05, -1)), (c + s + 8, (.3, .05, -.05, -1)), (c + s + 16, (.4, .1, .1, -.9))]
    else: arm.update(palm=[(c, (0, -1, -.1)), (c + s, (0, -1, -.2))], flex=[(c, -10), (c + s, -6)], fingers=[(c - 2, "claw"), (c + s - 1, "splay"), (c + s + 6, "claw")])
    mid[q] = arm; mid[o] = dict(swing=[(c, (40, -34, .80)), (c + s, (112, -16, .90)), (c + s + 10, (100, -22, .88))], fingers=[(c + s, "splay")])
    lead, trail = (c - 4, c + s + 1), (c + s - 3, c + s + 13); walk = (lead, trail) if q == "R" else (trail, lead)
    A = cut(M, name, s0, "H", n, mid, [(c + 2, c + s + 5, "blade" if lord else q, (2.5, 2.5, 6), PACE[M.phase]["power"][3], "far")], far, (c - 3, c + s + 1), walk, sharp=[(c + s - 2, 5, .8)], thud=[(c + s + 1, 1.2)], x=dict(tell=(5, c), open=(c + s + 5, n - 9))); return A
def back(M, name, s0, n):
    """nothing more comes. The arm falls, he catches himself with one step, and looks for you"""
    sd = 1 if s0 == "a" else -1; w = ((6, 15), None) if s0 == "a" else (None, (6, 15)); w2 = tuple(z or (15, 24 if n > 28 else 22) for z in w)
    return cut(M, name, s0, "H", n, dict(body=[(int(n * .3), (4 * sd, 5.4, 4, -19, -22 * sd, -4 * sd)), (int(n * .62), (1 * sd, 9 if M.phase < 4 else 6, 6, -11, -8 * sd, 0))], head=[(int(n * .35), (8, 4 * sd, -14)), (int(n * .7), (0, 0, -4))], jaw=[(int(n * .4), 16)]), [], 0, (0, 1), w2, thud=[(15, .5)], x=dict(open=(2, n - 6)))
def make_all(ph):
    k = PACE[ph]; o, l, c = k["open"], k["link"], k["coil"]; st = k["step"]
    return dict(open_a=lambda M: blow(M, "open_a", "H", "a", o, o - l + c, st * .8, True), open_b=lambda M: blow(M, "open_b", "H", "b", o, o - l + c, st * .8, True), off_a=lambda M: blow(M, "off_a", "H", "a", o, o - l + c, -k["off"], True), off_b=lambda M: blow(M, "off_b", "H", "b", o, o - l + c, -k["off"], True), a_b=lambda M: blow(M, "a_b", "a", "b", l, c - 2, st, False), b_a=lambda M: blow(M, "b_a", "b", "a", l, c - 2, st, False),
        slam_a=lambda M: slam(M, "slam_a", "a", k["slam"], k["hold"]), slam_b=lambda M: slam(M, "slam_b", "b", k["slam"], k["hold"]), slam_a_late=lambda M: slam(M, "slam_a_late", "a", k["slam"] + 11, k["hold"] + 11), slam_b_late=lambda M: slam(M, "slam_b_late", "b", k["slam"] + 11, k["hold"] + 11),
        reach_a=lambda M: reach(M, "reach_a", "a", k["reach"]), reach_b=lambda M: reach(M, "reach_b", "b", k["reach"]), back_a=lambda M: back(M, "back_a", "a", k["back"]), back_b=lambda M: back(M, "back_b", "b", k["back"]))
STRINGS = {ph: make_all(ph) for ph in PACE}
if __name__ == "__main__":
    import engine
    for ph, d in STRINGS.items():
        todo = {k: v for k, v in d.items() if (sys.argv[1:] and f"{k}{ph}" in sys.argv[1:]) or not sys.argv[1:]}
        if not todo: continue
        M = engine.cast(ph, True); M.phase = ph; stance(ph)
        for k, fn in todo.items(): F, x = fn(M); check(M, F, x); m = len(F); look(M, F, x, out=f"{k}{ph}", frames=[round(j * (m - 1) / 11) for j in range(12)], cols=6, W=330, H=260, sc=2.3, at=(0, 36, -26), yaw=115)
