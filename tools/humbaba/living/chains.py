"""The sword on its chain (phases 3 and 4). The sword is a bone of its own (flesh.py, "sword"): it hangs from the hand, circles, flies, STICKS IN THE VICTIM, and only then does he pull on the chain, until the hilt is back in his fist with the victim still on the blade.
    from chains import *;   F, x = chain_grab(M, "high" | "low" | "miss")      M = Humbaba(3 or 4), or the light body engine.cast(ph, True)
x["plus"](i) -> {bone: (R, t, stretch)} what is not in the pose: the chain (seg0..), and the short chain of the hilt drawn in while the long one is out. x["man"], x["men"] as in attacks.py
Outcomes: high = he lives through the blow and is bitten or thrown; low = the head comes off (attacks.head_comes_off); miss = the blade stands in the floor and he must tear it out: the moment to hit him
python3 chains.py [3|4] [move ...] -> contact sheets in /tmp/moves"""
from attacks import *
from mesh import Quad
SEG, NSEG, HID = 9.0, 14, (np.eye(3), V(0, 0, 0), 1e-3)
def links_paint(n=18, w=6):
    """a length of chain on one flat sheet, holes and all: rings seen flat and rings seen edge on, by turns"""
    T = np.full((w, n, 3), np.nan); a, b, c = V(26, 27, 31), V(70, 74, 82), V(140, 146, 152)
    for k in range(3):
        o = k * 6
        for x, y, q in ((1, 0, b), (2, 0, c), (3, 0, b), (4, 0, a), (1, 3, a), (2, 3, b), (3, 3, b), (4, 3, a), (0, 1, b), (0, 2, a), (5, 1, a), (5, 2, b)): T[y + 1, (o + x) % n] = q
    return T
def chain_quads():
    out = []
    for k in range(NSEG):
        for j, ax in enumerate((V(1, 0, 0), V(0, 0, 1))):
            q = Quad(); w = 3.0; q.o, q.eu, q.ev, q.n, q.bone, q.two, q.res = -ax * w / 2, ax * w, V(0, SEG, 0), np.cross(ax, V(0, 1, 0)), f"seg{k}", True, 2; q.tex = np.roll(links_paint(), 3 * j, 1); q.f = None; q.src = None; out.append(q)
    return out
def chain_at(A, B, slack=0.0, floor=.8):
    """from the hand A to the ring B: lengths laid from B back to A; the last one is shortened, the rest are nowhere"""
    A, B = V(*A), V(*B); t = np.linspace(0, 1, 80); X = B + (A - B) * t[:, None] - V(0, 1, 0) * (4 * slack * t * (1 - t))[:, None]; X[:, 1] = np.maximum(X[:, 1], floor); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; at = lambda l: np.array([np.interp(l, L, X[:, j]) for j in range(3)]); o = {}
    for k in range(NSEG):
        a, b = k * SEG, min(L[-1], (k + 1) * SEG)
        if b - a < .05: o[f"seg{k}"] = (np.eye(3), B, 1e-3); continue
        p, q = at(a), at(b); o[f"seg{k}"] = (frame(q - p + V(0, 1e-6, 0), V(.13, .2, -1)), p, max(1e-3, float(np.linalg.norm(q - p)) / SEG))
    return o
def drawn(W, piv=None):
    """(R, t[, stretch]) -> what scene() can draw"""
    o = {}
    for n, v in W.items():
        if len(v) < 3: o[n] = v; continue
        k = V(1, v[2], 1) if np.isscalar(v[2]) else V(*v[2]); c = V(0, 0, 0) if piv is None or n not in piv else piv[n]; R = v[0] @ np.diag(k); o[n] = (R, v[0] @ c + v[1] - R @ c)
    return o
class Blade:
    """where the parts of the sword are at rest, and how to put it anywhere"""
    def __init__(s, M):
        S = M.S["sword"]; s.M, s.g = M, S["head"]; s.u, s.e = unit(S["tail"] - S["head"]), unit(M.B.hands["R"].along); s.pom = M.S["link1"]["head"]; s.A0 = frame(s.u, s.e); s.stick = 3.4 * HS + 21.0; s.tip = 3.4 * HS + 30.0; s.tail = float((s.g - s.pom) @ s.u); HOME(M)
    def R(s, d, edge): return frame(d, edge) @ s.A0.T
    def from_ring(s, p, d, edge): R = s.R(d, edge); return R, p + R @ (s.g - s.pom)
    def from_grip(s, p, d, edge): return s.R(d, edge), V(*p)
    def ring(s, T): return T[1] + T[0] @ (s.pom - s.g)
    def dir(s, T): return T[0] @ s.u
    def bite(s, T): """the place on the blade where a man hangs"""; return T[1] + T[0] @ (s.u * s.stick + s.e * 3.0)
    def held(s, P): return P.R["handR"].copy(), P.at("handR", s.g)
    def hand(s, P, g, d, al=None):
        """wrist, along, back for a hand that holds the grip at g with the blade along d"""
        d = unit(d); al = g - P.seat(s.M.J["R"][0]) if al is None else V(*al); al = unit(al - d * (al @ d)); bk = np.cross(d, al); bk = bk * s.side; return g - al * 5.6 * HS + bk * 1.7 * HS, al, bk
    @property
    def side(s): H_ = s.M.B.hands["R"]; return 1.0 if np.cross(s.u, H_.along) @ H_.back > 0 else -1.0
def mix(a, b, w): return between(a[0], b[0], w), a[1] * (1 - w) + b[1] * w
CH = V(0, 12.5, 0)                                                       # a man's breastbone, from his feet
def upright(o): return o + V(0, 9, 0)
def ways(ph):
    """the body of each phase: what it does while the sword is out"""
    if ph == 4:
        return NS(slide=(12, 24), spin=(22, 45), turns=1.75, rel=52, got=59, pulls=((70, 80, 11.0, 5.2), (86, 96, 5.2, 0)), fist=(88, 98), far=11.0, r=(9, 17))
    return NS(slide=(18, 31), spin=(28, 44), turns=1.0, rel=52, got=59, pulls=((68, 74, 9.5, 6.4), (80, 86, 6.4, 3.0), (92, 99, 3.0, 0)), fist=(92, 100), far=9.5, r=(8, 14))
def lord_keys(out):
    """phase 4: he does it all himself, with both hands and his whole back"""
    n = dict(high=172, low=196, miss=150)[out]; e = n - 1; f = dict(R=[(0, 56, (-11, 4), 14, 0), (64, n - 26, (-14, 12), 18, 5), (n - 14, 999, (-11, 4), 14, 4)], L=[(0, 40, (11, -4), -14, 0), (49, n - 34, (11, -15), -8, 6), (n - 22, 999, (11, -4), -14, 5)])
    B = [(0, (0, 7, 5, -3, 0, 0)), (22, (2, 6, 7, 0, -8, -3)), (40, (1, 7.5, 9, 4, 4, 3)), (47, (0, 8, 10, 12, 4, 0)), (53, (0, 2.5, 0, -30, 0, 0)), (62, (0, 2, 0, -28, 2, 0))]; C = [(0, (-2, 0, 0)), (22, (4, 8, 4)), (40, (8, -6, 0)), (47, (14, 6, 0)), (53, (-18, -4, 0)), (62, (-14, -6, 0))]; Hd = [(0, (0, 0, 0)), (24, (0, 0, -6)), (46, (4, 0, 0)), (56, (2, 0, 4))]; J = [(0, 3), (40, 6), (48, 12), (54, 34), (64, 6)]
    R = [(0, (34, -50, .86)), (12, (44, -30, .84)), (22, (40, 44, .88)), (30, (22, 74, .94)), (44, (16, 80, .96)), (48, (12, 96, .97)), (52, (4, 24, 1.0)), (56, (0, -6, 1.02)), (66, (0, -8, 1.0))]; bl = [(0, (.35, .15, .30, -.9)), (14, (.2, .1, -.6, -.5)), (54, (.8, 0, .1, -.8)), (e - 24, (.5, .1, .4, -.8)), (e, (.35, .15, .30, -.9))]
    if out == "miss":
        tug = ((72, 80), (88, 98)); B += [(68, (0, 3, 2, -22, 4, 0)), (76, (1, 4, 9, 6, -20, -4)), (84, (0, 3, 4, -14, 0, 0)), (94, (1, 4, 11, 10, -24, -5)), (100, (0, 5, 12, 14, -10, 0)), (118, (0, 6, 8, 0, 0, 0)), (e, (0, 7, 5, -3, 0, 0))]; C += [(76, (8, -18, -4)), (84, (-6, 0, 0)), (94, (10, -20, -4)), (118, (0, 0, 0)), (e, (-2, 0, 0))]; Hd += [(78, (4, 0, -14)), (96, (6, 0, -18)), (116, (0, 0, 0)), (e, (0, 0, 0))]; J += [(78, 22), (84, 6), (95, 36), (110, 6), (e, 3)]
        R += [(76, (24, -26, .70)), (84, (4, -12, .95)), (94, (30, -22, .62)), (102, (40, 10, .8)), (116, (36, -40, .84)), (e, (34, -50, .86))]
    else:
        B += [(68, (0, 3, 2, -22, 4, 0)), (79, (1, 4, 9, 6, -22, -5)), (85, (0, 3, 4, -14, 2, 0)), (95, (1, 4, 14, 8, -20, -5)), (104, (0, 6, 10, 2, 0, 0))]; C += [(79, (8, -20, -4)), (86, (-6, 4, 0)), (95, (8, -18, -4)), (106, (0, 0, 0))]; Hd += [(80, (2, 0, -12)), (96, (4, 0, -16)), (106, (0, 0, -4))]; J += [(77, 30), (85, 8), (94, 36), (104, 8)]
        R += [(79, (26, -24, .68)), (86, (6, -12, .92)), (96, (26, -14, .62)), (e - 30, (30, -30, .8)), (e, (34, -50, .86))]
        if out == "high": B += [(120, (0, 9, 10, 14, -4, 0)), (128, (0, 9, 10, 16, -4, 0)), (136, (0, 1.5, 0, -34, 4, 0)), (146, (0, 2, 1, -30, 4, 0)), (e, (0, 7, 5, -3, 0, 0))]; C += [(120, (12, 0, 0)), (128, (14, 0, 0)), (136, (-18, 0, 0)), (e, (-2, 0, 0))]; Hd += [(118, (26, 0, 0)), (128, (22, 0, 0)), (138, (6, 0, -8)), (e, (0, 0, 0))]; J += [(112, 10), (118, 40), (128, 38), (136, 20), (150, 6), (e, 3)]
        else: B += [(118, (0, 6, 6, -6, 2, 0)), (140, (0, 7, 8, 4, -2, 0)), (164, (0, 6, 6, -6, -4, 0)), (e, (0, 7, 5, -3, 0, 0))]; C += [(118, (-2, 6, 0)), (136, (4, -4, 0)), (164, (-4, 0, 0)), (e, (-2, 0, 0))]; Hd += [(118, (0, 4, 14)), (132, (0, 2, 10)), (146, (-2, -10, -16)), (164, (-4, -10, -20)), (e, (0, 0, 0))]; J += [(118, 6), (130, 22), (136, 10), (150, 8), (164, 26), (e, 3)]
    return n, dict(body=B, chest=C, head=Hd, jaw=J, feetR=f["R"], feetL=f["L"], sharp=[(52, 6, 1.0), (72, 5, 1.2), (88, 5, 1.2)] + ([(133, 6, 1.0)] if out == "high" else []), breath=.6, look=(0, 16, -90)), R, bl
def puppet_keys(out):
    """phase 3: he does not throw, he is thrown. The shadow jerks the arm up, cracks it down, and reels it in with three jerks; what is not held comes late"""
    n = dict(high=170, low=178, miss=140)[out]; e = n - 1; B = [(0, (0, 7, 0, -10, 0, -3)), (14, (0, 6, 1, -14, 2, -5)), (18, (-2, 9, 2, -4, 10, 4)), (28, (-2, 8, 2, -8, 12, 2)), (31, (-3, 11.5, 4, 4, 14, 8)), (42, (-3, 10.5, 4, 0, 14, 7)), (46, (-3, 13, 6, 12, 14, 8)), (54, (1, 3, -3, -32, -8, -7)), (65, (1, 4.5, -2, -27, -6, -4))]; C = [(0, (-14, 0, 6)), (30, (-4, 12, 2)), (46, (10, 14, -4)), (55, (-24, -10, 4))]; Hd = [(0, (-14, -8, -16)), (18, (-24, -4, -26)), (32, (-28, 6, -8)), (47, (-6, 10, 12)), (57, (4, 0, -30))]; J = [(0, 14), (32, 22), (56, 40)]
    R = [(0, (46, -40, .78)), (14, (44, -34, .78)), (18, (62, 0, .76)), (28, (60, -4, .76)), (31, (60, 44, .86)), (41, (56, 48, .86)), (46, (30, 78, .95)), (49, (18, 92, .97)), (52, (6, 24, 1)), (55, (0, -14, 1.02)), (66, (0, -14, 1.0))]; bl = [(0, (.2, .1, .5, -.8)), (54, (.8, 0, .1, -.8)), (e - 20, (.4, .1, .5, -.7)), (e, (.2, .1, .5, -.8))]; J3 = (68, 80, 92)
    for k, a in enumerate(J3): B += [(a, (0, 5, -1, -20, 0, -4)), (a + 4, (0, 11, 5, 2, 10, 5)), (a + 9, (0, 8, 2, -12, 2, 0))]; C += [(a, (-16, 0, 4)), (a + 5, (4, 10, 0))]; Hd += [(a, (-10, -4, -20)), (a + 6, (-28, 8, 6))]; J += [(a, 20), (a + 4, 34)]; R += [(a, (4, -10, .96 - .1 * k)), (a + 4, (34, 14, .74)), (a + 9, (12, -4, .86 - .08 * k))]
    if out == "miss": B += [(116, (0, 6, 1, -14, -4, -3))]; C += [(116, (-14, 0, 6))]; R += [(116, (50, -30, .76))]
    elif out == "high": B += [(110, (0, 9, 3, -8, 0, 0)), (134, (0, 9, 3, -8, 0, 0)), (140, (2, 12, 5, 4, 22, 8)), (146, (-2, 8, 2, -14, -20, -8))]; C += [(110, (-8, 0, 0)), (134, (-8, 0, 0)), (141, (4, 14, 4)), (147, (-14, -16, -4))]; J += [(e - 26, 26)]
    else: B += [(110, (0, 9, 3, -8, 0, 0)), (120, (0, 9, 3, -10, 0, 0)), (126, (0, 14, 6, 10, 0, 3)), (146, (0, 9, 3, -8, 6, 2))]; C += [(110, (-8, 0, 0)), (120, (-8, 0, 0)), (127, (10, 0, 0)), (146, (-10, 0, 4))]
    B += [(e, (0, 7, 0, -10, 0, -3))]; C += [(e, (-14, 0, 6))]; Hd += [(e, (-14, -8, -16))]; R += [(e - 24, (52, -30, .78)), (e, (46, -40, .78))]
    if out == "high": Hd += [(108, (4, 0, 2)), (110, (-8, 0, 0)), (113, (-6, 0, 16)), (119, (6, 0, -4)), (122, (-8, 0, -2)), (125, (-6, 0, -20)), (131, (4, 0, 0)), (134, (-8, 0, 0)), (142, (-4, 30, 20)), (148, (-10, -26, -24))]; J += [(106, 44), (110, -2), (114, 0), (118, 44), (122, -2), (126, 0), (130, 46), (134, -2), (138, 0), (142, 40)]
    if out == "low": Hd += [(108, (6, 0, 4)), (112, (-10, 0, 0)), (120, (-8, 0, 0)), (126, (30, 0, 10)), (140, (22, 8, 20)), (150, (-10, 6, -10))]; J += [(107, 48), (112, 0), (142, 0), (150, 40)]
    J += [(e, 14)]; [k.sort(key=lambda q: q[0]) for k in (B, C, Hd, J, R)]
    return n, dict(soft=2.0, body=B, chest=C, head=Hd, jaw=J, breath=1.0, look=(0, 14, -80), sharp=[(17, 4, .7), (30, 4, .7), (45, 4, .7), (52, 5, .8)] + [(a + 2, 4, .7) for a in J3] + [(a, 3, .7) for a in ((110, 122, 134) if out == "high" else (112, 124) if out == "low" else ())]), R, bl
def dangling(M, n, jerks):
    def f(P, i): w_ = 4 * math.pi / (n - 1); k = sum(max(0.0, 1 - abs(i - a - 3) / 9) for a in jerks); P.limb(("thighL", "shinL"), P.at("hips", M.S["thighL"]["head"]) + V(2.5 + 1.5 * math.sin(w_ * i), -16 + 2 * k, -1 + 3 * math.sin(w_ * i - 1) + 6 * k), (.2, .1, -1)); P.aim("metaL", V(.05, -1, -.35 + .2 * math.sin(w_ * i - 1.6)), V(0, 0, -1)); P.world("footL", rx(-52 + 10 * math.sin(w_ * i - 2)))
    return f
def chain_grab(M, out="high", Mn=None):
    ph = M.phase; W = ways(ph); K = Blade(M); n, k, R_, bl = (lord_keys if ph == 4 else puppet_keys)(out); Sm, Bm = Mn or man(); e = n - 1; hm = HOME(M); S0, S1 = W.slide; rel, got = W.rel, W.got; f0, f1 = W.fist; miss = out == "miss"
    grabbing = not miss; TORN = 100 if miss else None; BACK = (100, 112) if miss else None
    OFFB = dict(high=135 if ph == 4 else 145, low=158 if ph == 4 else 146, miss=999)[out]                       # he leaves the blade
    HEAD = (128 if ph == 4 else 118) if out == "low" else 999; HEADOFF = (170 if ph == 4 else 148)
    L_ = dict(swing=[(0, hm["L"]["swing"][0][1]), (e, hm["L"]["swing"][0][1])]) if ph == 3 else dict(palm=[(0, (-.6, -.2, .5)), (30, (-.7, -.7, .1)), (62, (-.1, -1, -.2)), (98, (-.1, -1, -.2)), (118, (-.7, -.6, .1)), (e, (-.6, -.2, .5))], swing=[(0, (34, -46, .84)), (24, (60, -20, .8)), (46, (70, 10, .86)), (54, (40, -20, .9)), (62, (10, -10, .9)), (100, (50, -20, .7)), (112, (50, -16, .74)), (e - 26, (56, -30, .8)), (e, (34, -46, .84))], fingers=[(0, "claw"), (46, "splay"), (60, "claw"), (68, "fist"), (96, "fist"), (102, "splay"), (e, "claw")])
    fm, sh = f19(M.hilt), f19("claw")                                              # the hand opens a little to let the chain run, and closes on it
    R_ = dict(swing=R_, blade=bl, fingers=[(0, M.hilt), (S0, M.hilt), (S0 + 5, f3(fm * .8 + sh * .2)), (S1, "fist"), (rel - 1, "fist"), (rel + 1, "hook"), (got + 2, "fist"), ((BACK or (f0, 0))[0] - 3, "fist"), ((BACK or (0, f1))[1], M.hilt), (e, M.hilt)])
    # ---- the man
    men, stuck = [None] * n, {}; C0 = [None]; dz = V(*(0.4, 0, 0))
    def line(i): return next((a + (b - a) * mj(i, t0, t1) for t0, t1, a, b in reversed(W.pulls) if i >= t0), W.far)
    # ---- after the hilt is back: where his breast shall be, and how the blade points
    def carry(i, P):
        if ph == 4:
            if out == "high": c = flow_at(((98, (-4, 26, -56)), (106, (-3, 30, -56)), (118, (-8, 92, -26)), (127, (-8, 94, -22)), (131, (-6, 66, -52)), (134.5, (-4, 5, -62)), (140, (-4, 4, -62))), i); d = flow_at(((98, (.25, -.05, -1)), (106, (.25, .1, -1)), (118, (.1, 1, -.12)), (127, (.1, 1, 0)), (131, (.1, .3, -1)), (134.5, (.1, -.35, -1)), (140, (.1, -.3, -1))), i)
            else: c = flow_at(((98, (-4, 26, -56)), (108, (4, 31, -46)), (122, (6, 33, -42)), (136, (6, 32, -42)), (150, (2, 28, -48)), (158, (-8, 20, -56)), (166, (-22, 22, -50))), i); d = flow_at(((98, (.25, -.05, -1)), (108, (.55, .12, -.8)), (136, (.55, .12, -.8)), (152, (.3, -.2, -1)), (160, (-.3, -.35, -1)), (168, (-.5, .1, -.8))), i)
            return c + V(P.H["hips"][0], 0, P.H["hips"][2]) * .5, unit(d)
        m = P.at("head", h(0, -6.8, -9.0)); want = m - V(0, 15.0 if out == "high" else 17.6, 0) + CH + V(-1.0, 0, 0); free = V(-6, 27, -40); w = mj(i, 100, 109); w = w * (1 - mj(i, OFFB - 6, OFFB) if out == "high" else 1 - mj(i, 118, 126) * .75); slack_ = V(0, -5, -5) * (.5 * mj(i, 113, 116) * (1 - mj(i, 119, 122)) + .5 * mj(i, 125, 128) * (1 - mj(i, 131, 134))) if out == "high" else V(0, 0, 0)
        c = free * (1 - w) + want * w + slack_; d = V(.66, .50, -.40); d0 = V(.15, -.1, -1); d = d0 * (1 - mj(i, 98, 108)) + d * mj(i, 98, 108)
        if out == "high" and i > OFFB - 8: q = mj(i, OFFB - 8, OFFB - 3); s_ = mj(i, OFFB - 4, OFFB + 3); c = c + V(-26, 14, 8) * q + V(56, -4, -14) * s_; d = d + V(-1.2, .3, .3) * q + V(1.8, -.2, -.5) * s_
        if out == "low" and i > 128: q = mj(i, 134, OFFB); c = c + V(-8, -10, -8) * q; d = d + V(-.6, -.6, -.4) * q
        return c, unit(d)
    end_hold = OFFB + (4 if ph == 4 and out == "high" else 6)
    def fist(i, P): c, d = carry(i, P); s_ = np.array(P.seat(M.J["R"][0])); g = c - d * K.stick; al = unit((g - s_) - d * ((g - s_) @ d)); g = c - d * K.stick - al * 3.0; return K.hand(P, g, d, al)
    if grabbing: R_["hold"] = [(f1, end_hold, f1 - f0, 14, fist)]
    palms = {}; grip_ = {}
    def left(i, P):
        """phase 4: the other hand on the chain, further out, and it comes in with it"""
        j = min(i, 87 if grabbing else 95); a = palms[i]; d = stuck["ring"][j] - palms[j]; b = a + d; d = unit(d); r = (22 - 9 * mj(i, 70, 80) + 9 * mj(i, 81, 86) - 9 * mj(i, 86, 95)) if grabbing else (20 - 8 * mj(i, 72, 78) + 8 * mj(i, 82, 87) - 8 * mj(i, 88, 96)); r = min(r, .9 * float(np.linalg.norm(b - a))); p = a + d * r; al = unit(np.cross(d, V(0, 1, 0)) * 1.0 + V(0, .25, 0)); al = unit(al - d * (al @ d)); al = al if al[0] < 0 else -al; bk = unit(V(0, 1, 0) - d * d[1]); bk = unit(bk - al * (bk @ al)); return p - al * 5.6 * HS + bk * 1.7 * HS, al, bk
    def skull_grab(i, P):
        """phase 4, a weak one: the free hand closes over the whole head, turns it, takes it away"""
        Q = men[min(i, HEAD)] if men[min(i, HEAD)] is not None else None; c = grip_["at"][min(i, HEAD)] + V(0, 2.5, 0); al = unit(V(-.50, -.72, -.45)); bk = unit(V(.55, .15, .75)); bk = unit(bk - al * (al @ bk)); lift = mj(i, HEAD - 4, HEAD + 14); far = 1 - mj(i, HEAD - 26, HEAD - 14); p = c - al * 7.5 * HS + bk * 2.6 * HS + V(16, 12, 6) * far + (V(18, 50, -30) - c) * lift; tw = 60 * mj(i, HEAD - 6, HEAD + 3) * (1 - mj(i, HEAD + 6, HEAD + 20)); T = spin(V(0, 1, 0), tw); al2, bk2 = turned((T @ al, T @ bk), (V(-.8, .35, -.45), V(.3, .2, -.9)), lift); return p, al2, bk2
    if ph == 4: L_["hold"] = [(68, 87 if grabbing else 95, 8, 20, left)]
    if ph == 4 and out == "low": L_["hold"].append((HEAD - 14, HEADOFF, 14, 16, skull_grab)); L_["fingers"] = [q for q in L_["fingers"] if q[0] < 104] + [(HEAD - 18, "splay"), (HEAD - 11, "claw"), (HEAD - 7, f3(f19("claw") * .5 + f19("fist") * .5)), (HEADOFF - 1, f3(f19("claw") * .5 + f19("fist") * .5)), (HEADOFF + 3, "splay"), (e, "claw")]
    Hq = V(0, 0, 0); rings = [None] * n; sw = [None] * n; plus = [None] * n; heads = {}
    def way(i):
        """the free sword before it strikes: direction from the hand, length of chain"""
        a, b = W.spin; u = (i - a) / (b - a); th = 2 * math.pi * W.turns * (0 if u <= 0 else (.55 * u * u + .45 * u) if u < 1 else 1.0); el = math.radians(-90 + (84 if ph == 4 else 60) * mj(i, a - 2, a + 15)); q0 = math.pi * (.5 if ph == 4 else 1); d = V(math.sin(q0 + th) * math.cos(el), math.sin(el), -math.cos(q0 + th) * math.cos(el)); v = mj(i, b - 2, rel + 1); back = V(-.12, 0, 1)
        if v > 0: g = math.pi * (1.02 * v) ; over = V(-.10 * math.cos(g), math.sin(g), math.cos(g)); d = unit(d * (1 - mj(i, b - 4, b + 2)) + over * mj(i, b - 4, b + 2))
        return d, W.r[0] + (W.r[1] - W.r[0]) * mj(i, a, b)
    def solve(F):
        """everything that is not him: sword, man, chain; from his poses alone"""
        Z = ground(F[got])[2]; far = V(0, 0, Z - W.far * BLOCK); C0[0] = far; prev = None; p_at = lambda i: palm_at(M, F[i], "R"); lean = 0.0; oldc = None; stand = far + CH
        for i in range(n):
            h_ = K.held(F[i]); a = p_at(i)
            if i <= rel:
                d, r = way(i); edge = np.cross(d, V(0, 1, .01)) if i < W.spin[1] else V(1, 0, 0); free = K.from_ring(a + d * r, d, edge); w = mj(i, S0, S1); T = mix(h_, free, w)
                if i == rel: launch = T
            elif i < got + 1 or miss:
                goal_c = stand if not miss else far + V(0, -4.0, -4); d1 = unit(goal_c - launch[1]) if not miss else unit(V(0, -.62, -1)); hit_ = K.from_grip(goal_c - d1 * K.stick, d1, V(0, 1, 0)); u = min(1, (i - rel) / (got - rel)); T = between(launch[0], hit_[0], mj(u, 0, .6)), launch[1] * (1 - u) + hit_[1] * u + V(0, 8 * math.sin(math.pi * u) * (1 - u), 0)
                if miss and i > got:
                    a_ = i - got; wob = 9 * math.exp(-a_ / 5) * math.sin(a_ * 1.9) + 7 * (mj(i, 71, 78) * (1 - mj(i, 79, 84)) + 1.3 * mj(i, 87, 97)) + 1.0 * math.sin(i * 2.3) * (mj(i, 72, 76) - mj(i, 78, 82) + mj(i, 88, 92) - mj(i, 97, 99)); Rw = rx(wob); tip = hit_[1] + d1 * K.stick; T = Rw @ hit_[0], tip + Rw @ (hit_[1] - tip); T = T[0], T[1] + V(0, 0, 3.0) * mj(i, 92, TORN)
                    if i >= TORN: u = mj(i, TORN, BACK[1]); T = mix(T, h_, u); T = spin(V(1, 0, 0), 360 * mj(i, TORN + 1, BACK[1] - 1)) @ T[0], T[1] + V(0, 20 * math.sin(math.pi * u), 0)
            else:                                                                    # in him: he hangs on the blade and the blade on the chain
                q = line(i) / W.far; c = V(0, 0, 0); p = a if i < f0 else a; low_ = 10.0 + 2.5 * (1 - q); lift = sum(4.5 * math.sin(math.pi * min(1, max(0, (i - t0) / (t1 - t0 + 3)))) for t0, t1, *_ in W.pulls); near = V(a[0] * .7, a[1], a[2]) + unit(V(0, -.1, -1)) * (K.stick + 6); tgt = V(near[0], low_ + 4 + lift, near[2]); c = stand * q + tgt * (1 - q) if q > 0 else tgt; c[1] = 12.5 * mj(i, 0, 1) if i < W.pulls[0][0] else low_ + lift + (12.5 - low_) * (1 - mj(i, W.pulls[0][0], W.pulls[0][0] + 6)); d = unit(c - a); g = c - d * K.stick; T = K.from_grip(g - unit(V(0, 1, 0) - d * d[1]) * 3.0, d, V(0, 1, 0)); T = mix(T, h_, mj(i, f0, f1))
                if i > end_hold: T = h_
            if i >= (BACK[1] if miss else f1): T = h_
            sw[i] = T; rings[i] = K.ring(T)
            out_ = mj(i, S0, S1) if i < rel else 1.0; out_ *= 1 - (mj(i, BACK[1] - 3, BACK[1]) if miss else mj(i, f1 - 3, f1)); s_ = 0 if i < rel else 10 * math.sin(math.pi * min(1, (i - rel) / (got - rel))) if i <= got else (9 * (1 - mj(i, W.pulls[0][0] - 5, W.pulls[0][0])) * mj(i, got, got + 4) + sum(7 * math.sin(math.pi * (i - b0) / (a1 - b0)) for (_, b0, *_), (a1, *_) in zip(W.pulls, W.pulls[1:]) if b0 < i < a1))
            if miss and i > got: s_ = 9 * mj(i, got, got + 4) * (1 - mj(i, 66, 71)) + 6 * mj(i, 80, 83) * (1 - mj(i, 84, 88)) + 12 * mj(i, TORN, TORN + 4)
            pl = chain_at(a, rings[i], s_) if S0 < i < (BACK[1] if miss else f1) else {f"seg{j}": (np.eye(3), a, 1e-3) for j in range(NSEG)}; pl = {k_: (R__, t__, (1, v, 1) if v > 2e-3 else (1e-3,) * 3) for k_, (R__, t__, v) in pl.items()}; z = max(1e-3, 1 - mj(i, S0 - 2, S0 + 5) + (mj(i, BACK[1] - 2, BACK[1] + 10) if miss else mj(i, f1 - 2, f1 + 10))); plus[i] = pl, z
            if miss: palms[i] = a; continue
            # ---- the man on it
            Q = Pose(Sm); c = K.bite(T)
            if i <= got: Rm, o = ry(180), far.copy(); lean = 0
            elif i <= OFFB:
                vel = V(0, 0, 0) if oldc is None else c - oldc; want = -8 * mj(i, got, got + 3) * (1 - mj(i, W.pulls[0][0] - 2, W.pulls[0][0] + 3)) * -1 + float(np.clip(-vel[2] * 7.0, -60, 30)) * -1 * (1 if i < f1 + 6 else .5); lean += (np.clip(want, -22, 62) - lean) * .30; side_ = float(np.clip(vel[0] * 5, -35, 35)); Rm = ry(180) @ rx(-lean) @ rz(side_ * .6); low_ = c[1] - 12.5 < 0 and i < f1; o = c - Rm @ (CH + V(0, 0, 1.0)); o = lie(Rm, o) if ph == 4 or i < f1 + 4 else o
                if ph == 4 and out == "high" and i > 108: up = mj(i, 108, 118) * (1 - mj(i, 128, 134)); Rm = between(Rm, ry(180) @ rx(-78), up); Rm = between(Rm, ry(180) @ rx(84), mj(i, 129, 134.5)); o = lie(Rm, c - Rm @ CH)
                if i == OFFB: stuck["off"] = Rm, o, (vel if ph == 3 else V(0, 0, 0))
            else:
                a_ = (i - OFFB) / FPS; R1, o1, v1 = stuck["off"]
                if ph == 4 and out == "high": Rm, o = R1, lie(R1, o1 + V(0, 5 * math.sin(math.pi * min(1, a_ / .3)), -6 * (1 - math.exp(-a_ * 5))))
                else: thrown = out == "high"; v0 = V(62, 26, -48) if thrown else V(-3, 0, -6); s1 = (1 - math.exp(-a_ * 1.5)) / 1.5; q = mj(a_, 0, .9 if thrown else .75); Rm = (spin(V(.9, .3, .1), 360 * q) if thrown else np.eye(3)) @ between(R1, ry(150 if thrown else 180) @ rx(88), q); o = lie(Rm, o1 + V(v0[0] * s1, v0[1] * a_ - 62 * a_ * a_, v0[2] * s1))
            oldc = c.copy(); Q.root("man", Rm, o + Rm @ V(0, 9, 0)); live = got < i < min(HEAD, OFFB); kick = 26 * live * (1 if i < f1 else .8); dead = 0 if live or i <= got else 13 * math.exp(-max(0, i - min(HEAD, OFFB)) / 9) * math.sin(i * 1.9); trail = 0 if i <= got else np.clip(lean * .35, -10, 25) * (i <= OFFB)
            Q.turn("legA", rx(kick * math.sin(i * 1.15) + dead - trail)); Q.turn("legB", rx(-kick * math.sin(i * 1.15 + .6) + dead * .6 - trail)); Q.turn("armA", rx(60 * live * (.7 + .3 * math.sin(i * .9)) + dead)); Q.turn("armB", rx(60 * live * (.7 + .3 * math.sin(i * 1.05 + 1)) + dead)); Q.turn("skull", rx(20 * mj(i, 20, 40) * (i <= got) - 16 * live + 10 * live * math.sin(i * .8))); grip_.setdefault("at", {})[i] = Q.H["skull"].copy(); grip_.setdefault("top", {})[i] = o + Rm @ V(0, 15.3, 0)
            if i >= HEAD:
                P = F[i]; b = "handL" if ph == 4 else "head"
                if i == HEAD: heads["rel"] = P.R[b].T @ Q.R["skull"], P.R[b].T @ (Q.H["skull"] - P.H[b])
                if i <= HEADOFF: SR, SH = P.R[b] @ heads["rel"][0], P.R[b] @ heads["rel"][1] + P.H[b]; SH = SH if ph == 4 else SH + (P.at("head", h(0, -6.2, -8.0)) - (SH + SR @ V(0, 2.5, 0))) * mj(i, HEAD, HEAD + 5); heads["at"] = SR, SH
                else:
                    a_ = (i - HEADOFF) / FPS; SR, SH = heads["at"]; m_ = V(0, 2.5, 0); y0 = (SH + SR @ m_)[1]; tf = math.sqrt(max(.01, y0 - 2.7) / 62); b_ = max(0, a_ - tf); roll = 230 * min(a_, tf) + 160 * (1 - math.exp(-3 * b_)); x = SH + SR @ m_ - V(0, 62 * a_ * a_, 0); x = V(x[0], max(x[1], 2.7 + max(0, 9 * b_ - 40 * b_ * b_)), x[2]) + V(3, 0, -9) * (1 - math.exp(-3 * b_)); SR = rx(-roll) @ SR; SH = x - SR @ m_
                Q.root("skull", SR, SH)
            men[i] = Q; palms[i] = a
        stuck["ring"] = rings
    def act(hold_left):
        L2 = dict(L_); L2["hold"] = [q for q in L_.get("hold", []) if hold_left]; A = Act(M, n, R=R_, L=L2, **k)
        if ph == 3: A.feet = dangling(M, n, (17, 30, 45, 68, 80, 92))
        return A
    A = act(False); F = A.run(); solve(F)
    if ph == 4: A = act(True); F = A.run(); solve(F)
    def put(i, P):
        P.R["sword"], P.H["sword"] = sw[i]
        if men[i] is not None: P.look = men[i].H["skull"] + V(0, 2, 0)
    if ph == 3:
        from phases import Shade
        Sh = M.shade = getattr(M, "shade", None) or Shade(M)
    A.after.append(put); F = A.run(); Q_ = chain_quads(); piv = {b: M.S[b]["head"] for b in M.S.names()}; lk = [b for b in M.S.names() if b.startswith("link")]
    def plus_(i):
        o = dict(plus[i][0]); z = plus[i][1]
        if z < .999: T = F[i].bones(); sR, st = T["sword"]; c0 = K.pom; c1 = sR @ c0 + st; [o.__setitem__(b, (T[b][0], T[b][1] + (c1 - (T[b][0] @ piv[b] + T[b][1])) * (1 - z), (z, z, z))) for b in lk]
        return o
    pull_ev = [dict(frame=t0, what="pull", to_blocks=b) for t0, _, _, b in W.pulls]; ev = [dict(frame=S0, what="sword_leaves_hand"), dict(frame=rel, what="sword_flies"), dict(frame=got, what="in_the_ground" if miss else "in_the_victim")]
    ev += [dict(frame=TORN, what="torn_out"), dict(frame=BACK[1], what="sword_in_hand")] if miss else pull_ev + [dict(frame=f1, what="sword_in_hand")] + ([dict(frame=HEAD, what="head_off"), dict(frame=OFFB, what="body_dropped"), dict(frame=HEADOFF, what="head_dropped")] if out == "low" else [dict(frame=134, what="slam", power=12), dict(frame=OFFB, what="let_go")] if ph == 4 else [dict(frame=a, what="bite", power=3) for a in (110, 122, 134)] + [dict(frame=OFFB, what="thrown")])
    for d in ev: d["bone"] = "sword"
    name = "chain_" + ("miss" if miss else "grab" if out == "high" else "grab_low"); t = lambda i: i / FPS
    return done(M, F, name, (S0, rel - 2), [hit(M, F, got, "blade", (1.5, 2, 1.5), 6 if ph == 3 else 7, at=C0[0] + (0, 12, 0))], **(dict(plants=dict(R=k["feetR"], L=k["feetL"])) if ph == 4 else {}), man=(Sm, Bm), men=men, plus=plus_, swords=sw, events=ev, open=(got, TORN) if miss else None, more=lambda i: ([(Bm.quads, men[i].bones())] if men[i] is not None else []) + [(Q_, drawn(plus[i][0]))] + ([(Sh.B.quads, Sh.at(F[i], t(i)))] if ph == 3 else []))
def flow_at(k, i):
    f = np.array([a for a, _ in k], float); v = np.array([b for _, b in k], float); return PchipInterpolator(f, v)(np.clip(i, f[0], f[-1]))
def shown(F, x, M):
    """the poses as scene() wants them, the drawn-in links included"""
    piv = {b: M.S[b]["head"] for b in M.S.names()}; return [{**p.bones(), **{b: v for b, v in drawn(x["plus"](i), piv).items() if not b.startswith("seg")}} if "plus" in x else p.bones() for i, p in enumerate(F)]
def look(M, F, x, out=None, every=6, yaw=90, sc=2.6, W=420, H=300, at=(0, 34, -40), cols=5, frames=None, pitch=8):
    from PIL import Image, ImageDraw
    B = shown(F, x, M); fr = list(frames or range(0, len(F), every)); G = Image.new("RGB", (W * cols, H * -(-len(fr) // cols))); d = ImageDraw.Draw(G)
    for k, i in enumerate(fr): G.paste(Image.fromarray(scene(M.B.quads, B[i], yaw=yaw, pitch=pitch, sc=sc, W=W, H=H, at=V(*at), floor=tiles(0), ss=1, more=x["more"](i) if "more" in x else [])), (k % cols * W, k // cols * H)); d.text((k % cols * W + 5, k // cols * H + 4), str(i), fill=(255, 255, 255))
    p = Path("/tmp/moves"); p.mkdir(exist_ok=True); f = p / f"{out or x['name'] + str(M.phase)}.png"; G.save(f); return f
if __name__ == "__main__":
    import engine
    ph = int(sys.argv[1]); M = engine.cast(ph, True); M.phase = ph; stance(ph)
    for o in sys.argv[2:] or ("high", "low", "miss"): F, x = chain_grab(M, o); check(M, F, x); print(look(M, F, x), flush=True)
