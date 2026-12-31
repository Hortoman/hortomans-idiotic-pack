"""WHO IS LOW LOSES HIS HEAD. The hand that has caught somebody goes on in one of several ways; the fight picks by the moment (humbaba.js, finish):
    two arms (4, 4c, 4d, 4cd): slam   not low: up, and into the floor
                               slice  the sword turns over in the fist (reverse grip) and is drawn through the neck of who hangs in the other hand
                               carrot laid flat on the floor under one hand, measured once, chopped
                               bite   the head goes into the mouth, the body is pulled off it
    one arm (the hand is busy with sword and floor): the jaws catch.  shake   not low        maw   low: torn off by shaking
Each is drawn in one piece from the first warning; game files get it cut where luck decides: `seize` / `snap`, then seize_<kind> / snap_<kind>.
The victim is drawn (moves.man); player_clip() turns what happens to him into an animation of the player's own model, so that in the game it is his own head, with his own face, that comes off.
python3 limbs_kill.py [state:kind ...] -> /tmp/moves/kill.png"""
from limbs import *
import limbs as LB
UNIT = 1.55 / .9375                                                       # one drawn unit in units of the player's model (16 of those are .9375 blocks)
G_OF = dict(seize=14, snap=15); TWO, ONE = ("slam", "slice", "carrot", "bite"), ("shake", "maw")
FLAT = np.array(((0., -1, 0), (0, 0, -1), (1, 0, 0)))                     # on his back, across the way, head to Humbaba's right
def fly(p0, v0, i, rad=3.4, floor=0.0):
    """thrown at picture 0: falls, bounces, rolls out. -> place, how far rolled"""
    x, v, roll = V(*p0), V(*v0), 0.0
    for _ in range(int(i)):
        v = v - V(0, 101 / 20 / 20 * 1.0, 0); x = x + v
        if x[1] < floor + rad: x[1] = floor + rad; v = V(v[0] * .62, abs(v[1]) * .32 if abs(v[1]) > .9 else 0, v[2] * .62); roll += math.hypot(v[0], v[2])
    return x, roll
class Man:
    """the one who is caught: a trunk that somebody else moves, limbs that hang from it, a head that is on it or not"""
    def __init__(s): s.S, s.B = man()
    def pose(s, R, chest, swing=0.0, head=None, dead=0.0, kick=0.0):
        P = Pose(s.S); c = V(0, 12.5, 0); H = V(*chest) - R @ (c - s.S["man"]["head"]); P.root("man", R, H); a = 16 * math.sin(kick) * (1 - dead)
        P.turn("legA", rx(swing + a)); P.turn("legB", rx(swing * .8 - a)); P.turn("armA", rx(swing * 1.2 - a * 1.4) @ rz(-8 - 22 * (1 - dead) * abs(math.sin(kick * .5)))); P.turn("armB", rx(swing + a * 1.4) @ rz(8 + 22 * (1 - dead) * abs(math.cos(kick * .5)))); P.turn("skull", rx(-14 * dead))
        if head is not None: P.R["skull"], P.H["skull"] = head
        return P
def victim(M, F, T, kind, g, off, drop, ko):
    """what happens to him, picture by picture, from what the hand and the mouth do. off: his head comes off; drop: the body is let go. -> poses"""
    Mn = Man(); n = len(F); out = []; loose = None; q = "L"; body0 = None; C0 = None; R0 = ry(180); last = None; vel = V(0, 0, 0)
    for i, P in enumerate(F):
        hand = palm_at(M, P, q); mouth = P.at("head", h(0, -6.2, -10.5)); mR = P.R["head"]; jaws = kind in ONE; dead = mj(i, off, off + 4) if off else 0; kk = i * .9
        if i < g: Rv, ch = R0, (F[g].at("head", h(0, -6.2, -10.5)) + V(0, -4.5, 0) if jaws else palm_at(M, F[g], q)) * V(1, 0, 1) + V(0, 12.5, 0); ch = ch + V(0, 0, 0)
        elif kind == "carrot":
            w = mj(i, g + 1, g + 10); Rv = between(R0, FLAT, w); ch = hand * (1 - w) + V(hand[0], 2.6, hand[2]) * w
        elif jaws: sw_ = mR @ TILT; Rv = between(R0, mR @ TILT @ ry(180) @ rx(-24), .75); ch = mouth - Rv @ V(0, 4.6, 0)
        elif kind == "bite": w = mj(i, g + 5, g + 14); Rv = R0 @ rx(-16 * w); ch = hand * (1 - w) + (mouth - Rv @ V(0, 4.6, 0)) * w if i < off else hand
        else: Rv = R0 @ rx(10 * math.sin(i * .4) * (1 - dead)); ch = hand + V(0, 1.0, 0)
        if i >= drop:
            if body0 is None: body0 = (last[0], last[1], vel)
            x, _ = fly(body0[1], body0[2] * .8 + (V(0, 0, 0) if kind != "slam" else V(1.2, 1.4, -2.4)), i - drop + 1, 2.6); w = mj(i, drop, drop + 9); Rv, ch = between(body0[0], FLAT if kind != "slam" else ry(180) @ rx(80), w), x
        if last is not None: vel = np.clip(ch - last[1], -6, 6)
        last = (Rv, ch); swing = float(np.clip(-vel[2] * 9 - vel[1] * 4, -60, 60)) if i > g else 0; Pm = Mn.pose(Rv, ch, swing, None, dead, kk if i >= g else 0)
        if off and i >= off:
            if loose is None: Q = out[-1]; loose = dict(R=Q.R["skull"].copy(), H=Q.H["skull"].copy(), rel=(mR.T @ Q.R["skull"], mR.T @ (Q.H["skull"] - P.H["head"])))
            spit = ko["spit"]
            if i < spit: R_, H_ = mR @ loose["rel"][0], P.H["head"] + mR @ loose["rel"][1]; loose["R"], loose["H"], i0 = R_, H_, spit
            else: k = i - max(off, spit) + 1; c_ = loose["H"] + loose["R"] @ V(0, 2.2, 0); x, rl = fly(c_, ko["v"], k); ax = unit(np.cross(V(0, 1, 0), V(*ko["v"]) * V(1, 0, 1)) + 1e-6); R_ = spin(ax, min(k, 14) * ko.get("tumble", 26) + rl * 9) @ loose["R"]; H_ = x - R_ @ V(0, 2.2, 0)
            Pm.R["skull"], Pm.H["skull"] = R_, H_
        out.append(Pm)
    return out, (Mn.S, Mn.B)
def kill(m, kind):
    """one piece from warning to rest. -> f(M) -> poses, x (men, man, cut)"""
    def f(M):
        S = whole_(M) if not m else stand_(m); low = not legs(m) if m else False; two = kind in TWO; g = G_OF["seize" if two else "snap"]; far = 13 if not low else 8; up = 0 if low else 1; off, drop, spit, v = None, 999, 999, (0, 0, 0); rev = None; e_ = {}
        if two:
            W0, C1 = 6, 11; Z = -(33 if low else 37); X = 5
            wr = lambda x, y, z, al=(-.25, -.30, -1), bk=(.25, 1, -.25): (V(x, y, z), unit(al), unit(V(*bk) - unit(al) * (unit(al) @ V(*bk))))
            keysL = [(0, None), (W0, wr(25, 27 if not low else 20, -4)), (C1, wr(X, 17, Z + 5)), (g, wr(X, 16, Z + 4))]; B = [(W0, (3, up * 2, 5, 8, 24, 5)), (C1, (0, -2 * up, -6, -10, -20, -3)), (g, (0, -2 * up, -6, -9, -18, -3))]; C = [(W0, (6, 16, 0)), (C1, (-6, -16, 0))]; Hd = [(W0, (6, 0, 8)), (C1, (-2, 0, -6))]; J = [(W0, 4), (C1, 26)]; sR = [(0, (34, -50, .86)), (C1, (70, -30, .9))]; bl = [(0, (.35, .15, .30, -.9) if not m else rest_blade(m)), (C1, (.5, -.5, .2, .2))]; ev = [dict(frame=C1, what="caught")]
            if kind == "slam": n = g + 44; hi = (40 if not low else 27); keysL += [(g + 9, wr(8, hi, -22)), (g + 12, wr(8, hi + 2, -20)), (g + 17, wr(2, 6.5, -40, (-.1, -.7, -1), (0, 1, -.7))), (g + 24, wr(2, 6.5, -40, (-.1, -.7, -1), (0, 1, -.7)))]; B += [(g + 11, (0, 4 * up, 6, 20, 6, 0)), (g + 17, (0, -6 * up, -5, -20, -4, 0)), (g + 25, (0, -5 * up, -4, -16, -3, 0))]; C += [(g + 11, (14, 6, 0)), (g + 17, (-16, -5, 0)), (g + 25, (-10, 0, 0))]; Hd += [(g + 11, (12, 0, 10)), (g + 18, (-16, 0, -10))]; J += [(g + 11, 6), (g + 17, 40), (g + 28, 10)]; drop = g + 20; ev += [dict(frame=g + 17, what="slam"), dict(frame=g + 20, what="thrown")]
            if kind == "slice":                                                       # his word (31 December): it has to be SEEN that the grip is reversed. Fist at his far shoulder, the blade lying back along the forearm; then the arm whips outward and takes the head with it
                n = g + 66; y = 33 if not low else 24; off = g + 26; keysL += [(g + 10, wr(8, y, -28, (-.45, .1, -1), (.5, 1, 0))), (g + 30, wr(9, y + 1, -29, (-.45, .1, -1), (.5, 1, 0))), (g + 40, wr(16, y - 10, -28))]; B += [(g + 12, (-1, 3 * up, 5, 4, -12, -3)), (g + 21, (-2, 4 * up, 7, 8, -24, -6)), (g + 27, (1, 1 * up, -1, -8, 16, 4)), (g + 36, (2, 1 * up, 0, -6, 26, 7))]; C += [(g + 20, (6, -20, 0)), (g + 27, (-6, 14, 0)), (g + 36, (-2, 20, 0))]; Hd += [(g + 12, (0, 0, 20)), (g + 22, (2, 8, 28)), (g + 28, (-2, -4, -8)), (g + 42, (-10, -26, -16))]; J += [(g + 14, 6), (g + 27, 34), (g + 44, 8)]
                rev = np.array([mj(i, g + 3, g + 10) * (1 - mj(i, g + 46, g + 55)) for i in range(n)]); hR = [(g + 7, (-20, y + 9, -28)), (g + 13, (2, y + 13, -30)), (g + 18, (17, y + 13, -28)), (g + 22, (19, y + 12, -26)), (g + 26, (22, y + 7, -34)), (g + 30, (0, y + 6, -53)), (g + 35, (-28, y + 4, -42)), (g + 42, (-30, y - 2, -22))]; bl += [(g + 10, (.80, 0, .05, .45)), (g + 22, (.80, 0, .10, .45)), (g + 28, (.80, 0, .05, .40)), (g + 40, (.75, 0, .1, .4)), (g + 47, (0, .1, -.4, .9)), (g + 58, (.35, .15, .3, -.9))]; drop = g + 40; spit = off; v = (-1.3, 1.9, -1.9); ev += [dict(frame=g + 6, what="turned_over"), dict(frame=off, what="head_off"), dict(frame=drop, what="body_dropped"), dict(frame=off + 17, what="head_dropped")]
            if kind == "carrot":
                n = g + 66; off = g + 33; fl = (-.55, -.25, -1), (0, 1, -.25); keysL += [(g + 10, wr(9, 6.0, Z + 7, *fl)), (g + 48, wr(9, 5.6, Z + 7, *fl))]; B += [(g + 11, (2, -7 * up, -3, -20, -3, 3)), (g + 28, (1, -3 * up, -1, -8, 5, 0)), (g + 33, (0, -8 * up, -4, -25, -3, 0)), (g + 47, (1, -7 * up, -3, -20, -3, 5))]; C += [(g + 11, (-10, 0, 0)), (g + 28, (6, 10, 0)), (g + 33, (-14, -6, 0)), (g + 46, (-8, 0, 0))]; Hd += [(g + 5, (16, -10, 16)), (g + 12, (22, -14, 22)), (g + 22, (20, -16, 34)), (g + 29, (12, -16, 36)), (g + 35, (8, -8, 12)), (g + 42, (4, -12, 14)), (g + 52, (-16, -30, 20))]; J += [(g + 14, 4), (g + 33, 30), (g + 44, 8)]
                hR = [(g + 6, (-20, 21, -22)), (g + 12, (-9, 18, -22)), (g + 16, (-2.2, 12, -17)), (g + 19, (-2.2, 11, -16)), (g + 23, (-17, 24, -19)), (g + 27, (-19, 46 if not low else 36, -14)), (g + 29, (-19, 47 if not low else 37, -13)), (g + 33, (-2.2, 10, -17)), (g + 41, (-2.2, 10, -17)), (g + 45, (-15, 15, -21)), (g + 52, (-21, 20, -20))]; bl += [(g + 12, (0, .02, -.1, -1)), (g + 17, (0, .02, -.22, -1)), (g + 20, (0, .02, -.2, -1)), (g + 27, (0, .05, .95, -.25)), (g + 30, (0, .05, .95, -.05)), (g + 33, (0, .02, -.24, -1)), (g + 42, (0, .02, -.24, -1)), (g + 56, (.35, .15, .3, -.9))]; drop = g + 47; spit = off; v = (-1.9, 1.0, -.3); ev += [dict(frame=g + 10, what="lands"), dict(frame=g + 17, what="tap"), dict(frame=off, what="head_off"), dict(frame=off + 14, what="head_dropped")]
            if kind == "bite": n = g + 76; off = g + 27; spit = g + 52; keysL += [(g + 9, wr(8, 24, -30)), (g + 24, None), (g + 27, None), (g + 32, wr(16, 20, -33)), (g + 40, wr(18, 18, -32))]; B += [(g + 12, (0, 1 * up, 3, 2, 0, 0)), (g + 26, (0, 0, 0, -4, 0, 0)), (g + 31, (-2, 3 * up, 5, 14, -10, -5)), (g + 48, (0, 1 * up, 5, 8, 0, 0)), (g + 53, (0, -2 * up, -3, -12, 0, 0))]; C += [(g + 12, (6, 0, 0)), (g + 26, (-4, 0, 0)), (g + 31, (12, -8, 0)), (g + 48, (10, 0, 0)), (g + 53, (-10, 0, 0))]; Hd += [(g + 10, (14, 0, 20)), (g + 18, (4, 0, 0)), (g + 26, (-8, 0, 0)), (g + 31, (22, -14, -30)), (g + 38, (16, 0, 14)), (g + 43, (18, 0, -12)), (g + 49, (22, 0, 8)), (g + 53, (-14, 0, 0))]; J += [(g + 12, 42), (g + 20, 44), (g + 24, 0), (g + 34, 2), (g + 37, 14), (g + 40, 1), (g + 44, 13), (g + 47, 1), (g + 52, 40), (g + 60, 10)]; drop = g + 40; v = (.4, .9, -3.2); ev += [dict(frame=g + 24, what="crack"), dict(frame=off, what="head_off"), dict(frame=drop, what="body_dropped"), dict(frame=g + 40, what="chew"), dict(frame=g + 47, what="chew"), dict(frame=spit, what="spat"), dict(frame=spit + 12, what="head_dropped")]
            T = np.array([-far * mj(i, 4, C1 + 1) for i in range(n)]); e = n - 1
        else:
            w0, c = 7, 11; T0 = 20 if not low else 13; n = g + (46 if kind == "shake" else 62); T = np.array([-T0 * mj(i, 6, 13) for i in range(n)]); e = n - 1; B = [(w0, (0, 1 if low else -2, 9, 11, 0, 0)), (13, (0, 3 if low else 1, -9, -11, 0, 0)), (g, (0, 3 if low else 1, -8, -10, 0, 0))]; C = [(w0, (12, 0, 0)), (13, (-9, 0, 0))]; Hd = [(w0, (18, 0, 16)), (13, (-10, 0, -10))]; J = [(w0, 40), (12, 42), (14, 7)]; ev = [dict(frame=13, what="caught")]; beats = 3 if kind == "shake" else 5
            B += [(g + 6, (0, 4, 2, 12, 0, 0))]; C += [(g + 6, (14, 0, 0))]; Hd += [(g + 6, (16, 0, 0))]
            for b in range(beats): s = 1 if b % 2 else -1; t_ = g + 10 + b * 5; B += [(t_, (3 * s, 4, 0, 6, 16 * s, 9 * s))]; C += [(t_, (10, 14 * s, 0))]; Hd += [(t_, (10, 38 * s, 30 * s))]; ev += [dict(frame=t_, what="bite", power=2)] if kind == "shake" else [dict(frame=t_, what="crack")] if b % 2 else []
            t_ = g + 10 + beats * 5
            if kind == "shake": drop = t_ + 1; ev += [dict(frame=drop, what="thrown")]; Hd += [(t_, (4, -46, -20)), (t_ + 8, (-10, -20, 0))]; J += [(t_, 6), (t_ + 1, 38), (t_ + 10, 10)]
            else: off = t_ - 3; drop = off; spit = off + 17; v = (-.5, -1.5, -2.6); ev += [dict(frame=off, what="head_off"), dict(frame=off + 9, what="chew"), dict(frame=spit, what="spat"), dict(frame=spit + 12, what="head_dropped")]; B += [(off + 6, (0, 3, 3, 10, 0, 0))]; Hd += [(off + 5, (20, 0, 10)), (off + 13, (22, 0, -10)), (spit + 1, (-14, 0, 0))]; J += [(off, 1), (off + 8, 13), (off + 11, 1), (spit, 40), (spit + 8, 10)]
        hold, sw = {}, {}; mend = np.zeros((n, 3))
        if two:
            own = S["hands"].get("L"); first = fist(M, "L", m, own) if own else None
            def build(mouths):
                K = [(t, (V(*(first[0])), first[1], first[2]) if k is None and t == 0 and first else k) for t, k in keysL]
                if K[0][1] is None: K = K[1:]
                K = [(t, k if k is not None else (mouths[min(t, n - 1)] + V(3.0, -9.5, 3.5), unit(V(-.5, .2, -1)), unit(V(.4, 1, .3)))) for t, k in K]
                if first: K += [(e - 8, (first[0] + V(0, 6, T[-1]), first[1], first[2])), (e, (first[0] + V(0, 0, T[-1]), first[1], first[2]))]
                tt = [t for t, _ in K]; Wr = spring(held_keys([(t, k[0] + V(0, 0, T[min(t, n - 1)] if 0 < t < e - 9 else 0)) for t, k in K], n), 5.2, .62); al = held_keys([(t, k[1]) for t, k in K], n); bk = held_keys([(t, k[2]) for t, k in K], n)
                def g_(i): a = unit(al[i]); b = unit(bk[i] - a * (a @ bk[i])); return Wr[i], a, b
                return [(0, 999, 1, 0, g_)] if first else [(K[0][0], e - 12, 5, 9, g_)]
            grip = ({"slam": (g + 19,), "slice": (drop - 1,), "carrot": (drop - 1,), "bite": (drop - 1,)}[kind])[0]; sw["L"] = dict(swing=[(0, (34, -46, .84)), (e, (34, -46, .84))], fingers=[(0, "claw"), (5, "splay"), (C1 - 1, "splay"), (g, "hook"), (grip, "hook"), (grip + 4, "splay"), (e, "splay" if first else "claw")]); sR += [(e, (34, -50, .86))]; sw["R"] = dict(swing=sR)
            if kind in ("slice", "carrot"):
                hW = spring(held_keys([(0, hR[0][1])] + [(t, p) for t, p in hR] + [(e, hR[-1][1])], n), 5.0, .6); hold["R"] = [(hR[0][0], hR[-1][0], 9, 11, lambda i: (hW[i] + mend[i] + V(0, 0, T[i]), V(0, -.3, -1), V(0, 1, -.3)))]
            if "R" in S["hands"]: p_ = S["hands"]["R"]; hold["R"] = [(-9, 2, 1, 7, lambda i: fist(M, "R", m, p_))] + hold.get("R", []) + [(e - 1, 999, 8, 0, lambda i: (lambda r: (r[0] + (0, 0, T[i]), *r[1:]))(fist(M, "R", m, p_)))]
        else: hold = carried_hands(M, m, T); bl = None
        ft = stepping(M, m, T, 4, 12) if m else (lambda P, i: [M.leg(P, q, (S["feet"][q][0], M.S["foot" + q]["head"][1] + (5 if j == 0 else 1.5) * math.sin(math.pi * min(1, max(0, (i - (3 + 4 * j)) / 9))), S["feet"][q][1] + T[-1] * mj(i, 3 + 4 * j, 12 + 4 * j)), 0, -SD[q] * 14, -14) for j, q in enumerate("LR")])
        def go(mouths):
            hd = {**hold, **({"L": build(mouths)} if two else {})}; A = act_(M, m, n, body=B, chest=C, head=Hd, jaw=J, swings=sw, hold=hd, feet=ft, stand=S, blade=(bl + [(e, bl[0][1])]) if bl else None, rev=rev, hz=2.9, z=.42, breath=.3, look=(0, 14, -70)); A.shift = T; return A.run()
        F = go([V(0, 30, -30)] * n)
        if kind == "bite": F = go([P.at("head", h(0, -6.2, -10.5)) - V(0, 0, T[i]) for i, P in enumerate(F)])
        if kind in ("slice", "carrot"):                                           # the edge has to go through the neck, not past it: measure the miss, move the stroke, again
            w = np.array([mj(i, off - (12 if kind == "slice" else 3), off) * (1 - mj(i, off + (3 if kind == "slice" else 9), off + 16)) for i in range(n)])[:, None]
            if kind == "carrot": w = np.maximum(w, np.array([mj(i, g + 9, g + 14) * (1 - mj(i, g + 21, g + 25)) for i in range(n)])[:, None] * V(1, 0, 0))          # he measures where he will strike
            for _ in range(5):
                W = victim(M, F, T, kind, g - 1, off, drop, dict(spit=spit, v=v))[0][off - 1].bones()["man"]; nk = W[0] @ V(0, 15.3 if kind == "slice" else 15.0, 0) + W[1] - (0, 1.0 if kind == "carrot" else 0, 0); a, b = F[off].at("sword", M.S["sword"]["head"]), F[off].at("sword", M.tip); u = float(np.clip(((nk - a) @ (b - a)) / ((b - a) @ (b - a)), .35, .85)); miss = nk - (a + (b - a) * u)
                if np.linalg.norm(miss) < 1.0: break
                mend += w * miss * .85; F = go([V(0, 30, -30)] * n)
        men, Mn = victim(M, F, T, kind, g - 1, off, drop, dict(spit=spit, v=v)); F, x = done(M, F, kind, (1, 9), travel=T, events=ev, men=men, man=Mn, more=lambda i: [(Mn[1].quads, men[i].bones())]); x["cut"] = g; x["frm"], x["to"] = "H", "H"; x["last"] = (max(e2["frame"] for e2 in ev if e2["what"] == "head_dropped") if off else None); return F, x
    return f
def kinds(m):
    a = arms(m) if m else ["R", "L"]; return ("seize", TWO) if len(a) == 2 else ("snap", ONE) if len(a) == 1 else (None, ())
_BX = lambda x, y, z, w, h_, d: np.array([(x + i * w, y + j * h_, z + k * d) for i in (0, 1) for j in (0, 1) for k in (0, 1)], float) / UNIT
BOXES = dict(man=_BX(-4, 12, -2, 8, 12, 4), legA=_BX(-3.9, 0, -2, 4, 12, 4), legB=_BX(-.1, 0, -2, 4, 12, 4), armA=_BX(-8, 12, -2, 4, 12, 4), armB=_BX(4, 12, -2, 4, 12, 4), skull=_BX(-4, 24, -4, 8, 8, 8))
LYING = rx(90) @ ry(180)                                                   # along the ground, feet away from Humbaba, face up
def above(men, travel):
    """nobody is pulled through the floor: where a low Humbaba holds him too low to hang, he is dragged along the ground instead, as flat as it takes"""
    W_ = [P.bones() for P in men]; low = lambda W, bs: min(float((BOXES[b] @ W[b][0].T + W[b][1])[:, 1].min()) for b in bs); own = lambda W: np.linalg.norm((W["skull"][0] @ V(0, 15.3, 0) + W["skull"][1]) - (W["man"][0] @ V(0, 15.3, 0) + W["man"][1])) < 1.5
    def tilt(W, w):
        R, t = W["man"]; p = V(0, 13.5, 0); D = between(R, LYING, w) @ R.T; c = R @ p + t; go = lambda A: (D @ A[0], D @ (A[1] - c) + c); return {b: go(A) if b != "skull" or own(W) else A for b, A in W.items() if b in BOXES}
    need = []
    for W in W_:
        bs = [b for b in BOXES if b != "skull" or own(W)]; w = 0.0
        while w < 1 and low(tilt(W, w), bs) < -.4: w += .05
        need.append(min(w, 1.0))
    n = len(need); a = np.array([max(need[max(0, i - 3):i + 4]) for i in range(n)]); a = np.array([a[max(0, i - 3):i + 4].mean() for i in range(n)]); W_ = [tilt(W, max(x, y)) for W, x, y in zip(W_, a, need)]; up = []
    for W in W_: up.append(max(0.0, -low(W, [b for b in BOXES if b != "skull" or own(W)])))
    up = np.array(up); s = np.array([max(up[i], up[max(0, i - 2):i + 3].mean()) for i in range(n)]); out = []
    for W, u in zip(W_, s): k = own(W); hd = max(0.0, -low(W, ["skull"])) if not k else 0; out.append({b: (R, t + V(0, u if b != "skull" or k else hd, 0)) for b, (R, t) in W.items()})
    return out
def player_clip(men, travel, name):
    """what happens to the caught one, as an animation of the player's own model: `root` carries all of him, `head` leaves. And where his feet are for the script (he always faces Humbaba)"""
    B0 = ry(180); feet, fr = [], []; men = list(men); have = [i for i, P in enumerate(men) if P is not None]; men = [P if P is not None else men[min(have, key=lambda j: abs(j - i))] for i, P in enumerate(men)]
    for W, z in zip(above(men, travel), travel):
        R, t = W["man"]; t = t - V(0, 0, z); mid = R @ V(0, 9, 0) + t; p = mid - V(0, 9, 0); p[1] = max(0, p[1]); feet.append([round(float(v) * 1.55 / 16, 2) for v in p]); L = B0.T @ R; root = (L, B0.T @ (t - p)); Rs, ts = W["skull"]; ts = ts - V(0, 0, z); Q = R.T @ Rs; c = V(0, 15.3, 0); hp = Q @ c + R.T @ (ts - t) - c; limbs_ = {b: R.T @ W[b][0] for b in ("legA", "legB", "armA", "armB")}; fr.append((root, (Q, hp), limbs_))
    import bedrock as K; n = len(fr); out = {}; NM = dict(legA="rightLeg", legB="leftLeg", armA="rightArm", armB="leftArm"); num = lambda v: [round(float(q), 2) + 0. for q in v]
    def put(bone, Rs, X=None):
        last = np.zeros(3); a = []
        for R in Rs: last = K.near(R, last); a.append(last * (-1, -1, 1))
        g = {}; a = np.array(a)
        if np.abs(a).max() > .4: g["rotation"] = {f"{i / 20:.2f}": num(a[i]) for i in K.thin(a, .7)}
        if X is not None and np.abs(X := np.array(X) * UNIT * (-1, 1, 1)).max() > .05: g["position"] = {f"{i / 20:.2f}": num(X[i]) for i in K.thin(X, .12)}
        if g: out[bone] = g
    put("root", [f[0][0] for f in fr], [f[0][1] for f in fr]); put("head", [f[1][0] for f in fr], [f[1][1] for f in fr]); [put(NM[b], [f[2][b] for f in fr]) for b in NM]; return feet, {"loop": "hold_on_last_frame", "animation_length": round((n - 1) / 20, 2), "bones": out}
def cuts(m):
    """name -> f(M) -> poses, x: the catching once, and an end for each kind, cut from pieces drawn whole"""
    base, K = kinds(m); out = {}
    if not base: return out
    memo = {}
    def whole(M, k): memo[k] = memo.get(k) or kill(m, k)(M); return memo[k]
    def first(M): F, x = whole(M, K[0]); g = x["cut"]; return cut_(F, x, 0, g, "H", "held")
    out[base] = first
    for k in K: out[f"{base}_{k}"] = (lambda k: lambda M: (lambda F, x: cut_(F, x, x["cut"] - 1, len(F), "held", "H"))(*whole(M, k)))(k)
    return out
def cut_(F, x, a, b, frm, to):
    z0 = x["travel"][a]; T = np.asarray(x["travel"][a:b]) - z0; G = []
    for P in F[a:b]: Q = Pose(P.S); Q.R, Q.H = dict(P.R), {k: v - V(0, 0, z0) for k, v in P.H.items()}; Q.jaw = getattr(P, "jaw", (0, 0)); G.append(Q)
    men = []
    for P in x["men"][a:b]: Q = Pose(P.S); Q.R, Q.H = dict(P.R), {k: v - V(0, 0, z0) for k, v in P.H.items()}; men.append(Q)
    feet, clip_ = player_clip(men, T, ""); ev = [{**e, "frame": e["frame"] - a} for e in x["events"] if a <= e["frame"] < b]; return G, dict(name=x["name"], seconds=round((b - a) / 20, 2), frames=b - a, loop=False, tell=(1, 9) if frm == "H" else (0, 0), hits=[], travel=T, events=ev, frm=frm, to=to, feet=feet, player=clip_)
def headless(M, F, men, off, spit, throw=None, v=(.4, -1.3, -2.6)):
    """the same poses, another end: from picture `off` on the head stays in his mouth, until he spits it out"""
    out = []; loose = None
    for i, (P, Pm) in enumerate(zip(F, men)):
        Q = Pose(Pm.S); Q.R, Q.H = dict(Pm.R), dict(Pm.H); [Q.need(b) if hasattr(Q, "need") else None for b in ("skull", "legA", "legB", "armA", "armB")]; mR = P.R["head"]
        if i >= off:
            if loose is None: loose = [mR.T @ Q.R["skull"], mR.T @ (Q.H["skull"] - P.H["head"])]
            if i < spit: Q.R["skull"], Q.H["skull"] = mR @ loose[0], P.H["head"] + mR @ loose[1]; keep = Q.R["skull"], Q.H["skull"]
            else: c = keep[1] + keep[0] @ V(0, 2.2, 0); x, rl = fly(c, v, i - spit + 1); R_ = spin(V(1, 0, 0), min(i - spit, 14) * 24 + rl * 9) @ keep[0]; Q.R["skull"], Q.H["skull"] = R_, x - R_ @ V(0, 2.2, 0)
        out.append(Q)
    return out
if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent / "two")); from show import load; from PIL import Image, ImageDraw
    M = load(4); stance(4); HOME(M); Q = M.B.quads; rows = []; todo = [a.split(":") for a in sys.argv[1:]] or [("0", k) for k in TWO] + [("1", k) for k in ONE]
    for m, k in todo:
        m = int(m); dead = bare(M, m) if m else set(); M.B.quads = [q for q in Q if q.bone not in dead]; F, x = kill(m, k)(M); n = len(F); fr = sorted({0, 7, x["cut"], n - 1, *[e["frame"] for e in x["events"]], *[e["frame"] + 5 for e in x["events"]][1:]}); fr = [f for f in fr if f < n]; fr = [fr[round(j * (len(fr) - 1) / 8)] for j in range(9)]; im = []
        for i in fr: a = Image.fromarray(scene(M.B.quads, F[i].bones(), yaw=212, pitch=10, sc=3.5, W=260, H=250, at=V(0, 22, -18 + x["travel"][i]), floor=tiles(0) if "tiles" in globals() else None, ss=1, more=x["more"](i))); ImageDraw.Draw(a).text((3, 3), f"{code(m) or '4'} {k} {i}/{n}", fill=(255, 255, 120)); im.append(np.array(a))
        rows.append(np.hstack(im))
    Image.fromarray(np.vstack(rows)).save("/tmp/moves/kill.png")
