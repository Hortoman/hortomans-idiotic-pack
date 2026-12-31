"""Humbaba's attacks: he stays back and lets his arms do it. Every move is a dict of keys for one small engine (Act); the engine makes it smooth.
    from attacks import *;  poses, x = ALL["long_swipe"](M)          M = Humbaba(1 or 2); 3 for chain_cast; 4 for the lord's
    sheet("long_swipe") -> contact sheet from the side, a man where the blow lands, floor tiles as a ruler.   python3 attacks.py [names]  checks and draws them
x: seconds, loop, tell (first and last picture of the warning), hits [frame, at (units from his hips on the ground, front is -z), blocks, tip, size (blocks: across, high, deep), power], travel (how far the mob itself has gone, picture by picture: take it off with on_spot for the game), more: props(i) -> what else to draw
Curves: flow() of moves.py. The trunk leads, then the shoulder, the elbow, the wrist drags behind the forearm, each finger a little after the one before"""
from moves import *
import curve as CV
BLOCK = 11.0
FPS = 20
def f19(n): a, b, c = FINGERS[n] if isinstance(n, str) else n; return np.concatenate((np.ravel(a), np.ravel(b), np.ravel(c))).astype(float)
def f3(v): return v[:12].reshape(4, 3), tuple(v[12:16]), tuple(v[16:19])
def ball(az, el, side): a, e = math.radians(az), math.radians(el); return V(side * math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e))
def drift(t, *w): """never quite still: slow waves that do not meet"""; return sum(a * math.sin(2 * math.pi * t / p + q) for a, p, q in w)
def ang(A, B): return math.degrees(math.acos(np.clip((np.trace(A.T @ B) - 1) / 2, -1, 1)))
DEATH = 1                                                                  # Humbaba 2.0: nothing in him is held up by will. 0: the first fight
def dead_weight(s, key, c):
    """what muscles drew, carried out by a carcass: every trunk and neck is a weight on a soft spring. It comes late, goes past, and is caught; the head is the loosest of all. Faster than it was drawn at the blow, never softer"""
    hz, z = dict(body=(2.9, .50), chest=(2.5, .46), head=(1.7, .34))[key]; n = len(c); w = 2 * math.pi * hz; x, v = c[0].copy(), c[0] * 0; out = np.zeros_like(c); h_ = 1 / FPS / 4
    for i in range(n * (4 if s.loop else 1)):
        j = i % n; j2 = (j + 1) % n if s.loop else min(n - 1, j + 1)
        for u in range(4): T = c[j] * (1 - u / 4) + c[j2] * u / 4; v = v + h_ * (w * w * (T - x) - 2 * z * w * v); x = x + h_ * v
        out[(j2)] = x
    if not s.loop: out[0] = c[0]
    return out
class Act:
    """body: (x, y, z, nod, yaw, roll) offsets of the hips; chest: turned on top of it, late; head: (nod, yaw, lean) in the world; jaw: degrees
    R, L: dicts of an arm. swing: (azimuth from straight ahead outwards, elevation, share of his full length) round the shoulder; palm: where the palm looks; flex: bend of the wrist; fingers: names from FINGERS;
          hold: [(from, to, frames in, frames out, i -> (wrist, along, back))]: there the hand is somewhere in the world, and `swing` waits
    feet: R, L: [(lands, leaves, (x, z), yaw, lift)]: planted in the world, carried over in between
    sharp: where a blow may be sudden; twitch: [(frame, size)]"""
    def __init__(s, M, n, loop=False, **k): s.M, s.n, s.loop = M, n, loop; s.k = dict(head=[(0, (4, 0, -8))], jaw=[(0, 5)], sharp=(), twitch=(), soft=3.0, look=(0, 16, -66), clavmax=26, **HOME(M), breath=1.0); s.k.update(k); s.after, s.shift = [], None          # shift: how far he has travelled, picture by picture
    def curve(s, key, late=0.0, soft=None, src=None):
        q = sorted((src or s.k)[key], key=lambda a: a[0]); n = s.n; c = flow(q, n, soft or s.k["soft"], [(f + late, h_, m) for f, h_, m in s.k["sharp"]], s.loop, late)
        if DEATH and src is None and key in ("body", "chest", "head") and s.M.phase in (1, 2, 4) and not s.k.get("alive"): c = dead_weight(s, key, c)
        if not s.loop: ends = [np.atleast_1d(np.array(q[j][1], float)) for j in (0, -1)]; I = np.arange(n); k0, k1 = s.k.get("lock", (12, 15)); c = c + (ends[0] - c[0]) * np.array([1 - mj(i, 0, k0) for i in I])[:, None] + (ends[1] - c[-1]) * np.array([mj(i, n - k1, n - 2) for i in I])[:, None]          # begins and ends exactly in the pose that was written
        return c
    def feet(s, P, i):
        for q in "RL":
            F = s.k["feet" + q]; y = s.M.S["foot" + q]["head"][1]; j = max([a for a in range(len(F)) if F[a][0] <= i], default=0); a, b, p, yw, _ = F[j]
            if i <= b or j == len(F) - 1: s.M.leg(P, q, (p[0], y, p[1]), 0 if i < b - 5 or j == len(F) - 1 else 26 * mj(i, b - 5, b), yw, -14); continue
            a1, _, p1, yw1, h_ = F[j + 1]; w = (i - b) / (a1 - b); e = mj(w); d = math.hypot(p1[0] - p[0], p1[1] - p[1]); s.M.leg(P, q, (p[0] + (p1[0] - p[0]) * e, y + h_ * math.sin(math.pi * w) ** 2, p[1] + (p1[1] - p[1]) * e), 26 * (1 - mj(w, 0, .8)) + 10 * math.sin(math.pi * w) ** 2 * min(1, d / 14), yw + (yw1 - yw) * e, -14 - 6 * math.sin(math.pi * w))
    def run(s):
        """draws; lets balance.py judge; draws again with the weight where it must be"""
        import balance as BL
        s.heavy = np.zeros((s.n, 2)); s.give = np.zeros((s.n, 3)); F = s.draw(); held = s.M.phase == 3 or s.k.get("weightless") or getattr(s, "no_weight", False)
        if held or (type(s).feet is not getattr(s.feet, "__func__", None) and not s.k.get("carried")): return F
        s.give = BL.thuds(s) * s.k.get("window", 1); sup = s.k.get("carried")
        for _ in range(3): s.heavy = np.clip(s.heavy + .85 * BL.settle(s, F, loop=s.loop, sup=sup), -12, 12) * s.k.get("window", 1); F = s.draw()
        s.off = BL.off(s, F, sup, s.loop); return F
    def draw(s):
        M, k, n = s.M, s.k, s.n; b = s.curve("body"); c0, c1 = s.curve("chest"), s.curve("chest", 2.0); hd, jw_ = s.curve("head", 3.0), s.curve("jaw"); look = s.curve("look", 1.0) if isinstance(k["look"], list) else None; arms = {}
        for q in "RL":
            A = {"flex": [(0, 0)], **HOME(M)[q], **k[q]}; f = [(a, f19(v)) for a, v in A["fingers"]]; F = [s.curve("f", 3.0 + 1.1 * (3 - j) , src={"f": f}) for j in range(4)]; G = np.stack([F[min(3, j // 3)][:, j] if j < 12 else F[j - 12][:, j] if j < 16 else F[2][:, j] for j in range(19)], 1)
            lag = lambda j: 1.0 * (j % 3); G2 = G.copy()
            for j in range(12): x = np.arange(n) - lag(j); G2[:, j] = np.interp(x % n if s.loop else np.clip(x, 0, n - 1), np.arange(n), G[:, j])
            arms[q] = NS(swing=s.curve("swing", 1.0, src=A), palm=s.curve("palm", 2.0, src=A), flex=s.curve("flex", 2.5, src=A), f=G2, hold=A.get("hold", ()), bow=A.get("bow"), blade=s.curve("blade", 1.5, src=A) if "blade" in A else None)
        drag = {}; out = []
        for turn_ in range(2 if s.loop else 1):
            out = []
            for i in range(n):
                t = i / FPS; w = 2 * math.pi / (n / FPS); br = k["breath"]; sway = lambda m, p: math.sin(w * m * t + p) if s.loop else math.sin(2 * math.pi * m * max(1, round(n / 112)) * i / (n - 1) + p)          # whole waves, so a move ends in the pose it began in
                tic = sum(a * (bump(np.array(float(i)), f, .75) - .7 * bump(np.array(float(i)), f + 3, .9)) for f, a in k["twitch"])
                x, y, z, nod, yaw, roll = b[i]; hx, hz = s.heavy[i]; gv = s.give[i]; x, y, z = x + hx, y + gv[0], z + hz; roll += -.55 * hx; nod += .35 * hz; ch = c0[i] * .38, c1[i] * .62 + V(gv[1] - .25 * hz, 0, .45 * hx); at = (x + br * .8 * sway(1, .4), y + br * .55 * sway(2, 0), z + br * .5 * sway(1, 2) + (s.shift[i] if s.shift is not None else 0)); s.i = i
                mk = lambda cl: M.body(at, (nod + br * .8 * sway(2, .7), yaw, roll + br * .8 * sway(1, 0)), ch[0] + (br * .5 * sway(2, .3), 0, 0), ch[1] + (br * 1.0 * sway(2, -.2), 0, tic * 3), hd[i] + V(gv[2], 0, 0) + V(5 * tic, 17 * tic, 24 * tic) + br * V(.8 * sway(2, 1.4), 1.2 * sway(1, 1), 1.2 * sway(1, 2.2)), float(jw_[i][0]) + br * 1.2 * sway(2, 2) + 7 * abs(tic), cl)
                P = mk(((0, 0, 0), (0, 0, 0))); goal = {}
                for q, sd in (("R", -1), ("L", 1)):
                    A = arms[q]; az, el, r = A.swing[i]; full = sum(M.S[j]["L"] for j in M.J[q]); T = P.seat(M.J[q][0]) + ball(az, el, sd) * full * r + br * V(.5 * sway(2, 1 + sd), .6 * sway(1, sd), .5 * sway(2, 2 * sd)); wt = 0.0; H_ = None
                    for f0, f1, fi, fo, fn in A.hold:
                        u = mj(i, f0 - fi, f0) * (1 - mj(i, f1, f1 + fo)) if fo else mj(i, f0 - fi, f0) * (i <= f1)
                        if u > 0: H_ = fn(i, P) if fn.__code__.co_argcount == 2 else fn(i); T = T * (1 - u) + H_[0] * u; wt = u
                    goal[q] = T, wt, H_
                cl = []
                for q, sd in (("R", -1), ("L", 1)):                                # the shoulder goes after its hand
                    C = P.R["chest"]; d0 = unit(M.S["clav" + q]["tail"] - M.S["clav" + q]["head"]); d1 = C.T @ unit(goal[q][0] - P.seat("clav" + q)); ax = np.cross(d0, d1); g = math.degrees(math.atan2(np.linalg.norm(ax), d0 @ d1)); cl.append(spin(ax, k["clavmax"] * math.tanh(g / 60.0)))
                for q, R_ in zip("RL", cl): P.turn("clav" + q, R_)
                s.feet(P, i)
                for q, sd in (("R", -1), ("L", 1)):
                    A = arms[q]; T, wt, H_ = goal[q]; p0 = P.seat(M.J[q][0]); full = sum(M.S[j]["L"] for j in M.J[q]); v = T - p0; L = np.linalg.norm(v); a_, m_ = .93 * full, .997 * full; Ls = a_ + (m_ - a_) * (1 - math.exp(-(L - a_) / (m_ - a_))) if L > a_ else L; T2 = p0 + v / max(L, 1e-9) * (Ls * (1 - wt) + min(L, m_ if wt > .99 else L) * wt)          # near full length he goes softly, so the elbow never snaps straight
                    bow = A.bow(i, P) if callable(A.bow) else A.bow; M.arm(P, q, T2, ((0, -1, 0), (0, 0, -1)), f3(A.f[i]), bow); fd = unit(P.tail(M.J[q][-1]) - P.H[M.J[q][-1]]); old = drag.get(q, fd); old = unit(old * .62 + fd * .38); drag[q] = old          # the hand trails its forearm
                    pal = unit(A.palm[i]); fx = math.radians(float(A.flex[i][0])); al = unit(old - pal * (old @ pal) * .6); was = drag.get(q + "p", pal); pa = pal - al * (al @ pal) + .45 * was; pa = unit(pa - al * (al @ pa)); drag[q + "p"] = pa; al, pa = al * math.cos(fx) + pa * math.sin(fx), pa * math.cos(fx) - al * math.sin(fx); bk = -pa
                    if A.blade is not None:                                            # the hilt lies across the palm: the blade points partly on along the forearm, partly where it is told
                        e_ = A.blade[i]; sd_ = unit(old * e_[0] + e_[1:]); al = fd - sd_ * (fd @ sd_) + .35 * drag.get(q + "a", fd * 0); al = unit(al - sd_ * (al @ sd_)); drag[q + "a"] = al; bk = np.cross(sd_, al)
                    if q + "w" in drag:                                                # no hand spins faster than a wrist can
                        a0, b0 = drag[q + "w"]; f_ = lambda a, b: np.stack((np.cross(a, b), a, b), 1); g = ang(f_(a0, b0), f_(al, bk))
                        if g > 34: al, bk = turned((a0, b0), (al, bk), 34 / g)
                    drag[q + "w"] = al, bk
                    if wt > 0: al, bk = turned((al, bk), (H_[1], H_[2]), wt)
                    if tic and q == "L": al = unit(al + V(.25, .2, 0) * tic)
                    M.arm(P, q, T2, (al, bk), f3(A.f[i]), bow)
                    if wt < .99:                                                      # no finger goes through the ground: the wrist gives way, softly
                        low = min(P.tail(b)[1] for b in [g_[-1] for g_ in M.B.hands[q].fingers] + [M.B.hands[q].thumb[-1]]); up = 1.0 * math.log1p(math.exp(min(30, 1.4 - low)))
                        if up > .02: M.arm(P, q, T2 + (0, up * (1 - wt), 0), (al, bk), f3(A.f[i]), bow)
                    P.off = getattr(P, "off", 0) if wt < .99 else max(getattr(P, "off", 0), max(0, L - m_))
                [fn(i, P) for fn in s.after]
                M.eyes(P, getattr(P, "look", look[i] if look is not None else k["look"])); out.append(P)
        s.poses = M.finish(out, s.loop); return s.poses
def HOME(M):
    """how he stands when nothing happens, and where every move begins and ends: high on his legs, hands hanging far from him"""
    if M.phase > 2 and not hasattr(M, "hilt"): M.hilt, M.tip = hilt(M)
    if M.phase == 3: return dict(body=[(0, (0, 7, 0, -10, 0, -3))], chest=[(0, (-14, 0, 6))], feetR=[(0, 999, (-12, 9), 16, 0)], feetL=[(0, 999, (8, -1), -14, 0)], R=dict(swing=[(0, (46, -40, .78))], palm=[(0, (.5, -.2, .8))], fingers=[(0, M.hilt)], blade=[(0, (.2, .1, .5, -.8))]), L=dict(swing=[(0, (20, -70, .8))], palm=[(0, (-.5, -.5, .6))], flex=[(0, 14)], fingers=[(0, "limp")]))
    if M.phase == 4:
        return dict(body=[(0, (0, 7, 5, -3, 0, 0))], chest=[(0, (-2, 0, 0))], feetR=[(0, 999, (-11, 4), 14, 0)], feetL=[(0, 999, (11, -4), -14, 0)], R=dict(swing=[(0, (34, -50, .86))], palm=[(0, (.6, -.2, .5))], fingers=[(0, M.hilt)], blade=[(0, (.35, .15, .30, -.9))]), L=dict(swing=[(0, (34, -46, .84))], palm=[(0, (-.6, -.2, .5))], flex=[(0, 8)], fingers=[(0, "claw")]))
    return dict(body=[(0, (0, 10.5, 6, -10, 0, 0))], chest=[(0, (-6, 0, 0))], feetR=[(0, 999, (-12, 9), 16, 0)], feetL=[(0, 999, (8, -1), -14, 0)], R=dict(swing=[(0, (34, -58, .88))], palm=[(0, (.55, -.1, .8))], flex=[(0, 6)], fingers=[(0, "rest")]), L=dict(swing=[(0, (38, -48, .78))], palm=[(0, (-.5, -.5, .6))], flex=[(0, 14)], fingers=[(0, "claw")]))
def hilt(M):
    """how the right hand closes on the sword, and where the point of the blade is at rest"""
    from phases import sword
    P = M.body(); keep_ = {}; import phases; c = phases.curl; phases.curl = lambda P_, h_, *a: (keep_.setdefault("f", a), c(P_, h_, *a))
    try: sword(M, P, M.S["handR"]["head"], (1, 0, 0), (0, -1, 0), (-1, .3, .4))
    finally: phases.curl = c
    pts = np.concatenate([[q.o, q.o + q.eu + q.ev] for q in M.B.quads if q.bone == "sword"]); return keep_["f"], pts[np.argmax(pts[:, 0])]
def hand_at(M, P, q): """the middle of the outer joints of its fingers"""; return np.mean([P.tail(f[1]) for f in M.B.hands[q].fingers], 0)
def ground(P): return V(P.H["hips"][0], 0, P.H["hips"][2])
def hit(M, F, i, q="R", size=(3, 2, 3), power=8, at=None): p = ((F[i].at("sword", M.tip) if q == "blade" else hand_at(M, F[i], q)) if at is None else V(*at)) - ground(F[i]); return dict(frame=i, at=tuple(round(float(x), 1) for x in p), blocks=round(float(math.hypot(p[0], p[2])) / BLOCK, 1), tip=q, size=size, power=power)
def front(M, F, a, b, q="R", x=0.0): """the picture in which the hand crosses the line straight ahead of him"""; return min(range(a, b), key=lambda i: abs(hand_at(M, F[i], q)[0] - x))
def done(M, F, name, tell=(0, 0), hits=(), loop=False, travel=None, **k): return F, dict(name=name, seconds=round(len(F) / FPS, 2), frames=len(F), loop=loop, tell=tell, hits=list(hits), travel=np.zeros(len(F)) if travel is None else np.asarray(travel, float), **k)
def on_spot(F, x):
    """the same poses without the way he travels: the game moves the mob itself"""
    for P, z in zip(F, x["travel"]): P.H = {k: v - (0, 0, z) for k, v in P.H.items()}
    return F
# ---- 1
def idle(M, n=156):
    """he cannot stand still: his weight hangs in one hip, then he heaves it over into the other and sets a foot anew. One hand opens and shuts, the head holds the look. One twitch, not in the middle"""
    A = Act(M, n, True, body=[(0, (-4.6, 9.8, 6, -11, 3, 3.5)), (30, (-5.4, 10.8, 6.5, -8, 5, 4.5)), (56, (-4.8, 9.6, 6, -12, 2, 3)), (72, (4.8, 10.2, 5.2, -10, -4, -4)), (100, (5.6, 11.0, 6, -7, -6, -5)), (128, (4.6, 9.7, 6, -12, -2, -3)), (144, (-2.5, 10, 6, -11, 1, 1))], chest=[(0, (-6, -3, -4)), (32, (-2, -7, -6)), (60, (-9, -2, -3)), (78, (-8, 5, 5)), (104, (-3, 8, 6)), (132, (-9, 3, 3))],
        head=[(0, (4, 0, -8)), (34, (5, 2, -14)), (74, (2, -1, -4)), (104, (2, -1, -3)), (112, (6, 3, -28)), (136, (6, 2, -24))], jaw=[(0, 4), (32, 10), (58, 3), (100, 11), (130, 3)], twitch=[(93, 1.0)], breath=1.0, feetR=[(-64, 68, (-12, 9), 16, 0), (76, 9999, (-12, 9), 16, 2.6)], feetL=[(-20, 138, (8, -1), -14, 0), (146, 9999, (8, -1), -14, 2.4)],
        R=dict(swing=[(0, (34, -58, .88)), (40, (30, -60, .90)), (84, (44, -52, .90)), (116, (36, -58, .86))], fingers=[(0, "rest"), (40, "claw"), (66, "splay"), (96, "rest")]), L=dict(swing=[(0, (42, -44, .80)), (44, (50, -40, .84)), (86, (32, -54, .76)), (120, (36, -50, .78))], fingers=[(0, "claw"), (26, "limp"), (70, "claw"), (120, "splay")]))
    return done(M, A.run(), "idle", loop=True)
# ---- 2
def walk_(M): F, g = walk(M); return done(M, F, "walk", loop=True, speed=SPEED)
# ---- 3
def long_swipe(M, n=92):
    """the right arm unfolds to the side, all of it, slowly; then it goes round at the height of a man's chest, 5 to 6 blocks out, and the left one follows it shorter. The body never comes closer"""
    f = dict(R=[(0, 12, (-12, 9), 16, 0), (26, 47, (-19, 13), 26, 6), (57, 74, (-12, -4), 6, 6), (87, 999, (-12, 9), 16, 5)], L=[(0, 22, (8, -1), -14, 0), (34, 66, (13, -8), -24, 5), (80, 999, (8, -1), -14, 4)])
    A = Act(M, n, body=[(0, (0, 10.5, 6, -10, 0, 0)), (26, (-6, 9, 12, -4, 32, 8)), (36, (-8, 7.4, 13.5, -5, 42, 11)), (43, (3, 4, 4, -29, -14, -5)), (50, (7, 2.6, 1, -33, -42, -12)), (58, (8.4, 2.2, -1, -35, -52, -14)), (68, (4, 5, 3, -27, -30, -6)), (78, (1, 9, 5, -15, -8, 0)), (n - 1, (0, 10.5, 6, -10, 0, 0))], chest=[(0, (-6, 0, 0)), (28, (-2, 22, 6)), (37, (-2, 28, 8)), (45, (-13, -16, -4)), (52, (-14, -32, -8)), (60, (-15, -36, -8)), (72, (-9, -12, 0)), (n - 1, (-6, 0, 0))],
        head=[(0, (4, 0, -8)), (24, (8, -4, 8)), (37, (10, -4, 14)), (46, (2, 2, -18)), (56, (10, 26, -26)), (66, (12, 20, -14)), (78, (4, 2, -14)), (n - 1, (4, 0, -8))], jaw=[(0, 5), (30, 3), (37, 6), (43, 30), (54, 16), (n - 1, 5)], feetR=f["R"], feetL=f["L"], sharp=[(42, 7, .9)], twitch=[(33, .8)],
        R=dict(swing=[(0, (34, -58, .88)), (14, (66, -34, .92)), (28, (118, 2, .97)), (37, (132, 6, .99)), (40, (84, -18, 1)), (42, (26, -34, 1.03)), (44, (-26, -34, 1)), (48, (-62, -26, .96)), (57, (-64, -28, .92)), (66, (-46, -34, .86)), (72, (-14, -44, .84)), (80, (18, -55, .86)), (n - 1, (34, -58, .88))], palm=[(0, (.55, -.1, .8)), (26, (.2, -.6, -.9)), (37, (.3, -.4, -1)), (42, (1, -.1, .1)), (50, (.4, -.2, 1)), (n - 1, (.55, -.1, .8))], flex=[(0, 6), (30, -24), (37, -26), (43, 10), (52, 34), (n - 1, 6)], fingers=[(0, "rest"), (20, "limp"), (32, "splay"), (40, "claw"), (54, "hook"), (70, "rest")]),
        L=dict(swing=[(0, (38, -48, .78)), (26, (30, -30, .55)), (38, (70, -18, .70)), (44, (92, -10, .84)), (49, (22, -32, .92)), (53, (-30, -34, .84)), (64, (0, -46, .7)), (n - 1, (38, -48, .78))], palm=[(0, (-.5, -.5, .6)), (20, (-1, -.5, 0)), (40, (-.2, -.4, -1)), (49, (-1, -.1, .1)), (n - 1, (-.5, -.5, .6))], flex=[(0, 14), (42, -18), (52, 26), (n - 1, 14)], fingers=[(0, "claw"), (42, "splay"), (50, "claw")]))
    F = A.run(); return done(M, F, "long_swipe", (12, 38), [hit(M, F, front(M, F, 38, 48), "R", (9, 2, 3), 9), hit(M, F, front(M, F, 46, 56, "L"), "L", (6, 2, 3), 6)], plants=f)
# ---- 4
def flat(M, q, wrist, turn=0.0, claw=0.0):
    """a hand laid on the ground, fingers away from him (claw 0), or raised on its nails (claw 1)"""
    D = ry(turn) @ rx(-(6 + 46 * claw)); return V(*wrist) + (0, 2.6 + 11 * claw, 0), D @ V(0, 0, -1), D @ V(0, 1, 0)
def overhead(M, n=92):
    """the long arm goes up over him until it is a pole, waits there leaning, and falls: the open hand slaps the ground 6 blocks away, then claws its way back with whatever is under it"""
    f = dict(R=[(0, 14, (-12, 9), 16, 0), (26, 70, (-15, 15), 22, 5), (84, 999, (-12, 9), 16, 4)], L=[(0, 30, (8, -1), -14, 0), (41, 72, (9, -12), -12, 7), (86, 999, (8, -1), -14, 5)])
    path = lambda i: flat(M, "R", V(-9 + 3 * mj(i, 47, 68), 0, -43.5 + 20 * mj(i, 47, 70)), 6, mj(i, 45, 53))
    A = Act(M, n, body=[(0, (0, 10.5, 6, -10, 0, 0)), (24, (2, 12, 10, 8, 8, -5)), (36, (3, 12.5, 12, 13, 12, -6)), (42, (0, 4, 3, -38, -4, 0)), (47, (0, 2.5, 1, -43, -6, 2)), (58, (0, 4, 3, -37, -2, 2)), (70, (0, 6, 5, -26, 2, 2)), (n - 1, (0, 10.5, 6, -10, 0, 0))], chest=[(0, (-6, 0, 0)), (26, (10, 10, -10)), (37, (14, 13, -12)), (44, (-20, -8, 4)), (56, (-16, -6, 4)), (72, (-8, 4, 2)), (n - 1, (-6, 0, 0))],
        head=[(0, (4, 0, -8)), (26, (-4, 0, 10)), (37, (-8, 0, 18)), (46, (16, 0, -14)), (58, (14, 2, -26)), (n - 1, (4, 0, -8))], jaw=[(0, 5), (34, 4), (43, 34), (56, 14), (n - 1, 5)], feetR=f["R"], feetL=f["L"], sharp=[(42, 7, .9)], twitch=[(31, .8)],
        R=dict(swing=[(0, (34, -58, .88)), (12, (30, -8, .90)), (22, (22, 58, .96)), (34, (12, 102, .99)), (37, (10, 106, .99)), (40, (6, 40, 1)), (42, (4, -14, 1)), (45, (4, -44, 1)), (72, (16, -52, .82)), (n - 1, (34, -58, .88))], palm=[(0, (.55, -.1, .8)), (20, (.2, -.3, -1)), (35, (0, .5, -1)), (43, (0, -1, -.3)), (72, (.2, -.5, .8)), (n - 1, (.55, -.1, .8))], flex=[(0, 6), (22, -20), (36, -30), (43, 0), (76, 12), (n - 1, 6)], fingers=[(0, "rest"), (22, "limp"), (34, "splay"), (45, "splay"), (52, "claw"), (68, "hook"), (82, "rest")], hold=[(44, 70, 3, 12, path)]),
        L=dict(swing=[(0, (38, -48, .78)), (28, (64, -30, .80)), (37, (74, -24, .84)), (46, (104, 6, .86)), (62, (70, -28, .8)), (n - 1, (38, -48, .78))], palm=[(0, (-.5, -.5, .6)), (46, (-.3, -.8, .2)), (n - 1, (-.5, -.5, .6))], fingers=[(0, "claw"), (40, "splay"), (60, "limp"), (80, "claw")]))
    F = A.run(); return done(M, F, "overhead", (14, 38), [hit(M, F, 44, "R", (2.5, 2, 3), 12), hit(M, F, 58, "R", (2.5, 1, 4), 3)], plants=f)
# ---- 9
REACH = -50.0; CATCH, BITES = 2, (2, 2, 2, 4)
def head_comes_off(health): """the rule for the game: health when the hands close. If the four bites would kill him anyway, he loses the head instead"""; return health - CATCH <= sum(BITES)
def body_of(R, o): """a man's trunk and arms, for grip()"""; return [(o + R @ V(x, 9, 0), o + R @ V(x, 14.4, 0), 1.35) for x in (-1.3, 1.3)] + [(o + R @ V(x * 2.95, 8, 0), o + R @ V(x * 2.95, 14.6, 0), 1.2) for x in (-1.3, 1.3)]
def lie(R, o): """lifts a falling thing out of the ground"""; y = min((o + R @ V(x, y_, z))[1] for x in (-3.8, 3.8) for y_ in (0, 15) for z in (-1.8, 1.8)); return o + V(0, max(0, .2 - y), 0)
def grab(M, hp="high", Mn=None):
    """after the Blood-starved Beast: a breath without movement, up, arms thrown wide, and both hands close on a man 5 blocks away while the body stays where it was. Then he is drawn in.
    hp "high": four bites, never in time, a shake, and the rest thrown away. hp "low": held at arm's length, looked at; the other hand takes the head between finger and thumb and lifts it off"""
    low = hp == "low"; n = 186 if low else 156; got = 48; Sm, Bm = Mn or man(); C0 = V(0, 0, REACH); R0 = ry(180); blood = Blood(230 if low else 110); men, keep = [None] * n, {}; Hd = M.B.hands; EX = M.S["hips"]["head"]
    f = dict(R=[(0, 40, (-12, 9), 16, 0), (47, n - 18, (-15, 12), 22, 4), (n - 8, 999, (-12, 9), 16, 3)], L=[(0, 38, (8, -1), -14, 0), (47, n - 26, (10, -12), -12, 6), (n - 17, 999, (8, -1), -14, 4)])
    body = [(0, (0, 10.5, 6, -10, 0, 0)), (10, (0, 9, 7, -16, 0, 1)), (20, (0, 8.8, 7.4, -17, 0, 1)), (32, (0, 13, 9, 14, 0, 0)), (40, (0, 13.4, 10, 19, 0, 0)), (46, (0, 5, 2, -32, 0, 0)), (50, (0, 3.5, 1, -38, 0, 0))]; chest = [(0, (-6, 0, 0)), (20, (-8, 0, 0)), (32, (12, 0, 0)), (40, (16, 0, 0)), (48, (-14, 0, 0)), (54, (-14, 0, 0))]; head = [(0, (4, 0, -8)), (10, (6, 0, -20)), (20, (6, 0, -21)), (32, (12, 0, -8)), (40, (16, 0, -4)), (48, (6, 0, -20))]; jw_ = [(0, 5), (10, 2), (20, 2), (32, 22), (40, 38), (48, 44)]
    wide = lambda sd: [(0, (34, -58, .88) if sd < 0 else (38, -48, .78)), (12, (36, -54, .86)), (20, (38, -52, .86)), (33, (84, 12, .97)), (40, (92, 20, .99)), (44, (60, -14, 1)), (47, (12, -40, .98))]; back_ = [(n - 1, (34, -58, .88))], [(n - 1, (38, -48, .78))]
    pr = lambda sd: [(0, (sd * .5, -.4, .7)), (30, (0, -.1, -1)), (42, (-sd * .5, 0, -1)), (48, (-sd, 0, -.1)), (n - 1, (sd * .5, -.4, .7))]; fg = lambda: [(0, "rest"), (12, "claw"), (30, "splay"), (n - 1, "rest")]; bites = ((78, 0), (86, 1), (100, 0), (107, 1)); hold_ = (3, 6, 3, 15); I = np.arange(n); snap, shake, pull = np.zeros(n), np.zeros(n), np.zeros(n); throw = 134
    if low:
        body += [(58, (0, 5, 3, -26, 0, 0)), (74, (0, 11, 4, -4, 4, 2)), (92, (0, 11.2, 3, -7, 4, 3)), (102, (0, 11, 3, -7, 4, 2)), (124, (0, 11.6, 3.5, -5, 3, -1)), (146, (0, 11, 8, -6, -8, -3)), (n - 1, (0, 10.5, 6, -10, 0, 0))]; chest += [(76, (-2, -6, 0)), (100, (-4, 4, 4)), (124, (-3, 2, -2)), (146, (-6, -8, -3)), (n - 1, (-6, 0, 0))]
        head += [(60, (4, 0, -16)), (74, (0, 6, -10)), (94, (-2, 6, 26)), (104, (-2, 4, 27)), (116, (0, -14, 2)), (126, (-2, -18, -12)), (146, (-4, -18, -34)), (156, (-16, -14, -22)), (n - 1, (4, 0, -8))]; jw_ += [(62, 16), (76, 6), (98, 3), (108, 12), (128, 6), (148, 9), (n - 1, 5)]
    else:
        body += [(58, (0, 5, 3, -24, 0, 0)), (74, (0, 8.5, 7, -4, 3, 2)), (118, (0, 8.5, 7, -5, -3, -2)), (125, (0, 9.5, 9, 4, 22, 4)), (131, (0, 7, 5, -16, -26, -8)), (140, (0, 8, 5, -16, -20, -5)), (n - 1, (0, 10.5, 6, -10, 0, 0))]; chest += [(74, (-2, 0, 0)), (120, (-4, 0, 0)), (126, (2, 16, 4)), (133, (-10, -20, -4)), (n - 1, (-6, 0, 0))]
        head += [(64, (4, 2, -22)), (74, (8, 6, -26)), (118, (6, 4, -28)), (125, (16, 26, -20)), (132, (-4, -30, -24)), (142, (-2, -20, -20)), (n - 1, (4, 0, -8))]; jw_ += [(66, 34)]
        for (b_, _), hl in zip(bites, hold_):
            jw_ += [(b_ - 3, 38), (b_, -6), (b_ + hl, -6)]; snap += bump(I, b_ + .5, 1.6)
            if hl > 8: k = I - b_ - 2.0; shake += np.where((k > 0) & (k < 16), np.sin(k * 1.25) * np.exp(-np.maximum(k, 0) / 8.0), 0)
        jw_ += [(125, 4), (131, 40), (142, 24), (n - 1, 5)]; pull = np.interp(I, (0, 70, 75, 78, 81, 83, 86, 93, 97, 100, 102, 104, 107, 120, 125), (0, 0, 1, 0, .1, 1, 0, .1, 1, 0, .1, 1, 0, 0, 0)); pull = gaussian_filter1d(pull, .8)
        head = [(a, V(*b)) for a, b in head]
    TWIST = lambda P: P.R["head"] @ TILT @ rz(-27) @ ry(180) @ rx(-16) @ rz(30)
    ARM = V(-8, 24, -46.5) if low else None; OFF, PULL, DROP, OPEN = 101, 99, 124, 152          # low: head off, begins to pull, body dropped, head dropped
    def where(i, P):
        """the man, as the hands and the teeth have him"""
        if i in keep: return keep[i]
        if i <= got + 1: R, o = R0, C0
        elif low:
            if i <= DROP: u = mj(i, got + 2, 76); o = C0 + (ARM - C0) * u + V(0, 5 * math.sin(math.pi * u), 0) + V(drift(i / 20, (.5, 2.3, 0), (.3, 1.3, 1)), .5 * math.sin(i * .2) + 1.0 * mj(i, PULL, OFF) - 1.4 * mj(i, OFF, OFF + 4), 0) * u; R = R0 @ rz(-5 * u) @ rx(-8 * u)
            else: a = (i - DROP) / FPS; R1, o1 = keep[DROP]; q = mj(a, .10, .74); R = R1 @ rx(98 * q) @ rz(16 * q); o = lie(R, o1 + V(2 * q, -62 * a * a, -3 * q)); 
        else:
            mouth = P.at("head", h(0, -6.4, -9.5)); u = mj(i, got + 2, 73); R = between(R0, TWIST(P), .8 * mj(i, 56, 74)); o1 = mouth + P.R["head"] @ (TILT @ V(.25, -.35, -1)) * (6.5 * pull[i]) - R @ V(1.6, 14.6, 0); o = C0 * (1 - u) + o1 * u + V(0, 4 * math.sin(math.pi * u), -3 * math.sin(math.pi * u))
            if i > throw: a = (i - throw) / FPS; R1, o1 = keep[throw]; u = mj(a, 0, .85); R = spin((.9, .3, 0), 360 * u) @ between(R1, ry(35) @ rx(90), u); s_ = .9 * (1 - math.exp(-a / .6)) * 1.3; o = lie(R, o1 + V(50 * s_, 18 * a - 62 * a * a, -34 * s_))
        keep[i] = R, o; return keep[i]
    clap = {"R": (V(-7.0, 11.4, 5.2), (V(.18, .05, -1), V(-1, .1, -.18))), "L": (V(7.0, 10.6, 5.2), (V(-.18, .05, -1), V(1, .1, -.18)))}; full, rel = {}, {}
    T_ = Pose(M.S); T_.root("hips", np.eye(3), EX); axes = lambda q, al, bk: (lambda a, b: np.stack((np.cross(b, a), a, b), 1) @ M.hand0[q].T)(unit(al), unit(bk - unit(al) * (unit(al) @ bk)))
    for q in "RL": w, (al, bk) = clap[q]; T_.root("hand" + q, axes(q, al, bk), C0 + w); a, th = grip(T_, Hd[q], body_of(R0, C0), (-5, -2, 2, 5)); full[q] = (np.array(a), (-5, -2, 2, 5), th); rel[q] = R0.T @ w, R0.T @ al, R0.T @ bk
    def held(q):
        def fn(i, P):
            if i < got: return C0 + clap[q][0] + V((-1 if q == "R" else 1) * 7, 1, 2) * (1 - mj(i, got - 6, got)), *clap[q][1]
            R, o = where(min(i, (56 if q == "L" else DROP) if low else throw), P); return tuple([o + R @ rel[q][0]] + [R @ v for v in rel[q][1:]])
        return fn
    shut = f19(full["R"]), f19(full["L"]); R_ = dict(swing=wide(-1) + back_[0], palm=pr(-1), fingers=fg()); L_ = dict(swing=wide(1) + back_[1], palm=pr(1), fingers=fg())
    if low:                                                                                 # finger and thumb: where the hand must be for the skull to lie between them
        sk = V(0, 17.7, 0); Ro, Oo = R0 @ rz(-5) @ rx(-8), ARM; al0, pa0 = unit(V(-.62, -.50, -.60)), V(-.55, -.25, .62); pa0 = unit(pa0 - al0 * (al0 @ pa0)); side = Hd["L"]; T_.root("handL", axes("L", al0, -pa0), V(0, 0, 0)); curl(T_, side, *FINGERS["claw"]); ix = max(range(4), key=lambda j: float((T_.H[side.fingers[j][0]] - T_.tail(side.thumb[0])) @ (T_.H[side.thumb[0]] - T_.tail(side.thumb[0])))); tip = (T_.tail(side.fingers[ix][2]) + T_.tail(side.thumb[2])) / 2
        c = Ro @ sk; pw = c - tip * .94; T_.root("handL", axes("L", al0, -pa0), pw); a, th = grip(T_, side, [(Ro @ V(x, 16.8, z), Ro @ V(x, 18.6, z), 1.9) for x in (-1.5, 1.5) for z in (-1.5, 1.5)], (-4, -2, 2, 4)); a = np.array(a); lim = np.array(((8, 24, 14), (16, 34, 22), (24, 42, 28), (30, 48, 32)))
        for j in range(4): a[j] = a[j] if j == ix else lim[abs(j - ix)]
        pinch = f19((a, (-6, -2, 4, 10), th)); near = f19((np.where(np.arange(4)[:, None] == ix, a * .45, a * .7), (-9, -3, 5, 13), np.array(th) * .3)); s_rel = Ro.T @ pw, Ro.T @ al0, Ro.T @ -pa0; print("grab: finger", ix, "and thumb close at", np.round(a[ix]), np.round(th))
        face = V(10, 45, -40)
        def pick(i, P):
            """the left hand: over him, on the skull, away with it, before his own eyes"""
            R, o = where(min(i, OFF), P); w0, al, bk = o + R @ s_rel[0], R @ s_rel[1], R @ s_rel[2]; up = mj(i, 113, 130); w = w0 + V(1, 24, 3) * mj(i, PULL, 113); w = w + (face - w) * up + (1 - mj(i, 84, 95)) * V(9, 7, 6); al2, bk2 = turned((al, bk), (V(-.75, .15, -.55), V(.35, .85, -.2)), mj(i, 111, 130)); al2, bk2 = turned((al2, bk2), (V(-.80, -.25, -.5), V(.1, .3, -1)), mj(i, 128, 146)); return w + V(0, .5 * math.sin(i * .17), 0) * up, al2, bk2
        L_["swing"] = L_["swing"][:-1] + [(62, (30, -18, .8)), (74, (40, 0, .72)), (OPEN + 8, (30, -10, .8))] + back_[1]; L_["fingers"] = [(0, "rest"), (12, "claw"), (30, "splay"), (45, "splay"), (49, full["L"]), (52, full["L"]), (60, "splay"), (78, "claw"), (90, f3(near)), (95, f3(near)), (99, f3(pinch)), (OPEN - 2, f3(pinch)), (OPEN + 3, "splay"), (n - 1, "claw")]; L_["hold"] = [(got, 55, 6, 12, held("L")), (94, OPEN + 3, 14, 22, pick)]; L_["palm"] = pr(1)[:-1] + [(60, (-.6, -.4, -.6)), (90, (-.6, -.5, .3))] + pr(1)[-1:]
        R_["fingers"] = [(0, "rest"), (12, "claw"), (30, "splay"), (45, "splay"), (49, full["R"]), (DROP - 1, full["R"]), (DROP + 5, "splay"), (n - 1, "rest")]; R_["hold"] = [(got, DROP, 6, 30, held("R"))]
    else:
        for q, A in (("R", R_), ("L", L_)): A["fingers"] = [(0, "rest"), (12, "claw"), (30, "splay"), (45, "splay"), (49, full[q]), (throw - 2, full[q]), (throw + 2, "splay"), (n - 1, "rest")]; A["hold"] = [(got, throw, 6, 16, held(q))]
    A = Act(M, n, body=body, chest=chest, head=head, jaw=jw_, feetR=f["R"], feetL=f["L"], R=R_, L=L_, sharp=[(45.5, 7, 1.0)] + ([] if low else [(b_, 3, .7) for b_, _ in bites] + [(130, 6, 1.4)]), twitch=[(27, .7)] + ([(140, .8)] if low else []), breath=.8)
    neck = {}
    def after(i, P):
        t = i / FPS; R, o = where(i, P); Q = Pose(Sm); Q.root("man", R, o + R @ V(0, 9, 0)); live = (i < OFF if low else i < 108); al_ = (1.0 if live and i > got else 0) * (.45 if low and i > 76 else 1); run_ = 1 if 40 <= i <= got else 0; dead = (.0 if live else 1.0) * math.exp(-max(0, i - (OFF if low else 108)) / 9) * 14 * math.sin(i * 1.9); kick = 30 * al_; Q.turn("legA", rx(kick * math.sin(i * 1.15) + 16 * run_ + dead)); Q.turn("legB", rx(-kick * math.sin(i * 1.15 + .6) - 16 * run_ + dead * .6))
        Q.turn("skull", rx(mj(i, 24, 34) * 20 * (i <= got) + (i > 74) * -20 * (not low)) @ ry(18 * al_ * math.sin(i * .9) * (1 - .9 * (low and i > 94)))); P.look = R @ V(0, 17, 0) + o
        if low and i >= PULL:
            hR, hH = P.R["handL"], P.H["handL"]
            if i == PULL: neck["rel"] = hR.T @ Q.R["skull"], hR.T @ (Q.H["skull"] - hH)
            if i <= OPEN: SR, SH = hR @ neck["rel"][0], hR @ neck["rel"][1] + hH; neck["at"] = SR, SH
            else:
                a = (i - OPEN) / FPS; SR, SH = neck["at"]; mid = V(0, 2.5, 0); fall = SH + SR @ mid - V(0, 62 * a * a, 0); tf = math.sqrt(max(0.01, (SH + SR @ mid)[1] - 2.7) / 62); b_ = max(0, a - tf); roll = 230 * a if a < tf else 230 * tf + 160 * (1 - math.exp(-3 * b_)); fall = V(fall[0], max(fall[1], 2.7 + max(0, 9 * b_ - 40 * b_ * b_)), fall[2]) + V(3, 0, -9) * (1 - math.exp(-3 * b_)); SR = rx(-roll) @ SR; SH = fall - SR @ mid
            Q.root("skull", SR, SH); P.look = SH + SR @ V(0, 2.5, 0) if i > OFF + 5 else P.look; top = o + R @ V(0, 15.6, 0); up = R @ V(0, 1, 0)
            if OFF <= i < DROP + 14: beat = .55 + .45 * abs(math.sin((i - OFF) * .42)); force = (58 - 1.1 * (i - OFF)) * beat; blood.burst(t, top, up * 2.2 + V(.05, 0, .1), 6 if i < DROP else 3, max(8, force), i)
            if OFF <= i < 134 and i % 3 == 0: blood.burst(t, SH + SR @ V(0, -4, 0), V(0, -1, 0), 2, 6, i)
        if not low:
            mouth = P.at("head", h(0, -6.4, -9.5)); Hh = P.R["head"]
            for (b_, _), hl in zip(bites, hold_):
                if i in (b_, b_ + 1): blood.burst(t, mouth, Hh @ (TILT @ V(0, -.2, -1)), 13, 25, 7)
                if hl > 8 and b_ + 2 < i < b_ + 15 and i % 2 == 0: blood.burst(t, mouth, V(math.copysign(1, shake[i]), .3, -.4), 5, 30, 3)
            if i in (128, 129, 130): blood.burst(t, mouth, V(.3, .5, -.8), 9, 32, 5)
        men[i] = Q
    A.after.append(after)
    if not low:
        hd = A.curve; A.k["bite"] = [(0, 0)]                                                # the bites and the shake go on top of the smooth head
        A.curve = lambda key, late=0.0, soft=None, src=None: hd(key, late, soft, src) + (np.stack((-10 * snap, 12 * shake, 30 * shake), 1) if key == "head" and src is None else 0)
    F = A.run(); drops = [blood.at(i / FPS) for i in range(n)]
    ev = [dict(frame=got, what="caught", at="between the hands", power=CATCH)] + ([dict(frame=OFF, what="head_off", at="neck"), dict(frame=DROP, what="body_dropped", at="right hand"), dict(frame=OPEN, what="head_dropped", at="left hand")] if low else [dict(frame=b_, what="bite", at="mouth", power=w) for (b_, _), w in zip(bites, BITES)] + [dict(frame=throw, what="thrown", at="mouth")])
    return done(M, F, "grab_" + hp, (10, 42), [hit(M, F, got, "R", (4, 2.5, 3), CATCH, at=C0 + (0, 11, 0))], plants=f, men=men, man=Mn or (Sm, Bm), blood=blood, events=ev, more=lambda i: [(Bm.quads, men[i].bones()), (blood.B.quads, drops[i])])
def grab_high(M): return grab(M, "high")
def grab_low(M): return grab(M, "low")
# ---- 5
def lunge(M, n=72):
    """from 8 to 9 blocks away: he sinks onto his hands, stretches, and is suddenly there. The right arm goes from behind his head down to the ground and lands in the picture in which his feet do"""
    go = -40.0; T = flow([(0, 0), (29, 1.5), (34, 0), (43, go), (n - 1, go)], n, 2.2, [(39, 8, 1.1)])[:, 0]
    f = dict(R=[(0, 18, (-12, 9), 16, 0), (24, 35, (-15, 15), 20, 3), (44, 999, (-12, 9 + go), 16, 9)], L=[(0, 14, (8, -1), -14, 0), (20, 34, (11, 3), -16, 3), (42, 58, (9, -14 + go), -12, 11), (68, 999, (8, -1 + go), -14, 4)])
    base = [(0, (0, 10.5, 6, -10, 0, 0)), (16, (0, 4, 10, -30, -3, 2)), (28, (0, 1.5, 13, -34, -5, 3)), (33, (0, 4, 10, -20, 2, 0)), (38, (0, 13, 6, 0, 8, -3)), (43, (0, 1, 1, -43, -9, 2)), (46, (-1, -3.2, 0, -50, -14, 5)), (51, (0, 1.6, 1, -41, -8, 1)), (56, (0, .6, 3, -38, -5, 0)), (63, (0, 6.5, 6, -22, -2, 0)), (n - 1, (0, 10.5, 6, -10, 0, 0))]
    A = Act(M, n, body=base, chest=[(0, (-6, 0, 0)), (28, (-14, 4, 4)), (38, (10, 14, -8)), (44, (-22, -12, 4)), (47, (-28, -12, 5)), (52, (-14, -8, 0)), (60, (-10, -2, 0)), (n - 1, (-6, 0, 0))], head=[(0, (4, 0, -8)), (18, (10, 0, -20)), (30, (12, 0, -26)), (38, (4, 0, 6)), (45, (20, 2, -16)), (49, (-16, 0, 4)), (57, (12, 6, -18)), (n - 1, (4, 0, -8))], jaw=[(0, 5), (26, 2), (34, 10), (42, 40), (54, 14), (n - 1, 5)], feetR=f["R"], feetL=f["L"], sharp=[(41, 8, 1.0)], twitch=[(24, .9)], look=(0, 14, -96),
        R=dict(swing=[(0, (34, -58, .88)), (16, (46, -30, .82)), (29, (70, -16, .84)), (33, (46, 46, .95)), (36, (16, 94, .99)), (38, (10, 76, 1)), (40, (6, 34, 1)), (42, (4, -10, 1)), (44, (4, -46, 1)), (58, (18, -54, .86)), (n - 1, (34, -58, .88))], palm=[(0, (.55, -.1, .8)), (24, (0, -.9, -.3)), (38, (0, .4, -1)), (43, (0, -1, -.3)), (n - 1, (.55, -.1, .8))], flex=[(0, 6), (30, -8), (38, -30), (44, 4), (n - 1, 6)], fingers=[(0, "rest"), (20, "claw"), (36, "splay"), (47, "splay"), (56, "hook"), (n - 1, "rest")], hold=[(44, 54, 3, 10, lambda i: flat(M, "R", V(-8, 0, -41.5 + go + 8 * mj(i, 46, 56)), 5, .8 * mj(i, 45, 52)))]),
        L=dict(swing=[(0, (38, -48, .78)), (16, (22, -40, .84)), (30, (14, -36, .88)), (38, (76, -10, .86)), (46, (108, 8, .88)), (60, (56, -40, .8)), (n - 1, (38, -48, .78))], palm=[(0, (-.5, -.5, .6)), (22, (-.2, -1, 0)), (46, (-.3, -.8, .2)), (n - 1, (-.5, -.5, .6))], flex=[(0, 14), (28, -20), (n - 1, 14)], fingers=[(0, "claw"), (22, "splay"), (34, "claw"), (46, "splay"), (n - 1, "claw")]))
    A.shift = T; F = A.run(); h_ = hit(M, F, 44, "R", (3, 3, 3.5), 11); s0 = ground(F[0]); x_ = hand_at(M, F[44], "R") - s0; h_["from_start"] = round(float(math.hypot(x_[0], x_[2])) / BLOCK, 1)
    return done(M, F, "lunge", (8, 34), [h_], travel=T, plants=f)
# ---- 6
def rakes(sd, home, *k):
    """keys for one arm that rakes: (picture of the hit, azimuth from, to, elevation, share of his length, how long it was drawn back)"""
    s = [(0, home)]
    for f, a, b, e, r, w in k: s += [(f - w, (a, e + 34, r * .90)), (f - 2, (a * .75 + b * .25, e + 16, r * .97)), (f + 1, (a * .2 + b * .8, e - 2, r)), (f + 4, (b, e + 4, r * .92))]
    return sorted(s, key=lambda q: q[0])
def frenzy(M, n=126):
    """rakes from both arms at different distances and heights: near, far, across, down, and at last both together. No two alike and no beat to learn, only the hand that draws back before each"""
    f = dict(R=[(0, 18, (-12, 9), 16, 0), (25, 48, (-15, 6), 20, 5), (56, 84, (-14, -2), 18, 5), (92, 112, (-17, 4), 24, 5), (120, 999, (-12, 9), 16, 4)], L=[(0, 30, (8, -1), -14, 0), (37, 64, (10, -9), -16, 5), (72, 104, (12, -6), -20, 5), (113, 999, (8, -1), -14, 4)])
    H_ = HOME(M); r0, l0 = H_["R"]["swing"][0][1], H_["L"]["swing"][0][1]; end = lambda v: [(n - 14, V(*v) * (1, 1, .97)), (n - 1, v)]
    A = Act(M, n, soft=2.4, body=[(0, (0, 10.5, 6, -10, 0, 0)), (16, (-1, 11, 9, -4, 12, 4)), (27, (1, 6, 3, -26, -10, -4)), (36, (0, 7, 4, -22, 12, 4)), (47, (-2, 9, 8, -10, 16, 5)), (56, (1, 4, 1, -36, -12, -5)), (64, (2, 6, 3, -28, 14, 5)), (76, (0, 11, 8, -4, 4, 0)), (87, (0, 3.5, 2, -38, -2, 2)), (98, (0, 9, 8, -8, 0, 0)), (106, (0, 4, 1, -36, 0, 0)), (n - 1, (0, 10.5, 6, -10, 0, 0))],
        chest=[(0, (-6, 0, 0)), (17, (2, 16, 6)), (28, (-12, -16, -5)), (37, (-10, 18, 5)), (48, (0, 18, 8)), (57, (-16, -20, -6)), (65, (-12, 20, 7)), (77, (8, 8, -8)), (88, (-18, -6, 4)), (98, (6, 0, 0)), (107, (-16, 0, 0)), (n - 1, (-6, 0, 0))],
        head=[(0, (4, 0, -8)), (20, (4, 0, 6)), (40, (6, 0, -22)), (58, (4, 0, 2)), (74, (0, 0, 14)), (90, (10, 0, -20)), (106, (6, 0, -4)), (n - 1, (4, 0, -8))], jaw=[(0, 5), (18, 8), (28, 26), (44, 12), (57, 32), (76, 14), (88, 38), (98, 20), (107, 42), (n - 1, 5)], feetR=f["R"], feetL=f["L"], sharp=[(g_, 5, .85) for g_ in (27, 37, 56, 64, 87, 106)], twitch=[(9, .7), (74, .8)],
        R=dict(swing=rakes(-1, r0, (27, 88, -34, -46, .92, 9), (56, 110, -40, -34, 1.03, 10)) + [(66, (0, -20, .8)), (76, (10, 96, .98)), (81, (8, 100, .99)), (84, (5, 40, 1)), (87, (0, -40, 1)), (90, (-4, -50, .96)), (97, (74, -6, .95)), (102, (84, -14, 1)), (106, (6, -34, 1.02)), (109, (-24, -36, .92))] + end(r0), palm=[(0, (.55, -.1, .8)), (18, (.4, -.3, -.9)), (27, (1, -.2, .2)), (44, (.4, -.3, -.9)), (57, (1, 0, .3)), (76, (0, .3, -1)), (87, (0, -1, .3)), (98, (.5, 0, -1)), (107, (1, 0, .2)), (n - 1, (.55, -.1, .8))], flex=[(0, 6), (18, -26), (29, 30), (47, -28), (58, 34), (78, -30), (89, 30), (99, -24), (108, 34), (n - 1, 6)], fingers=[(0, "rest"), (16, "splay"), (27, "claw"), (31, "hook"), (46, "splay"), (56, "claw"), (61, "hook"), (78, "splay"), (88, "hook"), (99, "splay"), (108, "hook"), (n - 1, "rest")]),
        L=dict(swing=rakes(1, l0, (37, 76, -30, -52, .74, 7), (64, 98, -26, -30, .97, 6)) + [(76, (50, -40, .7)), (90, (70, -20, .8)), (102, (86, -12, .94)), (106, (6, -32, .97)), (109, (-20, -34, .88))] + end(l0), palm=[(0, (-.5, -.5, .6)), (22, (-1, -.5, 0)), (30, (-.4, -.3, -.9)), (38, (-1, -.2, .2)), (58, (-.4, -.3, -.9)), (65, (-1, 0, .3)), (98, (-.5, 0, -1)), (107, (-1, 0, .2)), (n - 1, (-.5, -.5, .6))], flex=[(0, 14), (30, -24), (39, 34), (57, -26), (66, 34), (98, -24), (108, 34), (n - 1, 14)], fingers=[(0, "claw"), (28, "splay"), (38, "hook"), (57, "splay"), (66, "hook"), (98, "splay"), (108, "hook"), (n - 1, "claw")]))
    F = A.run(); far = lambda q, a, b: min(range(a, b), key=lambda i: float(hand_at(M, F[i], q)[2])); fr = lambda q, a, b: far(q, a, b)
    return done(M, F, "frenzy", (10, 25), [hit(M, F, fr("R", 24, 31), "R", (5, 2, 2.5), 5), hit(M, F, fr("L", 34, 41), "L", (4, 2, 2.5), 4), hit(M, F, fr("R", 53, 60), "R", (6, 2, 3), 6), hit(M, F, fr("L", 61, 68), "L", (6, 2, 3), 5), hit(M, F, min(range(85, 93), key=lambda i: abs(hand_at(M, F[i], "R")[1] - 9)), "R", (2.5, 2, 3), 8), hit(M, F, fr("R", 103, 109), "R", (7, 2.5, 3), 9)], plants=f)
# ---- 7
def knuckled(M, q, plants):
    """a hand that walks by itself: [(lands, leaves, (x, z), lift)] on its knuckles, rolling over them while the body goes on"""
    def at(i):
        j = max([a for a in range(len(plants)) if plants[a][0] <= i], default=0); a, b, p, _ = plants[j]
        if i <= b or j == len(plants) - 1: x = min(1, max(0, (i - a) / max(1, b - a))); g, tl, up = p, 14 - 28 * x, 0.0
        else: a1, _, p1, h_ = plants[j + 1]; w = (i - b) / (a1 - b); e = mj(w); g, tl, up = V(*p) * (1 - e) + V(*p1) * e, -14 + 28 * e, h_ * math.sin(math.pi * w) ** 2
        Q = ry(7 if q == "R" else -14) @ rx(-tl); al, bk = Q @ V(0, -1, 0), Q @ V(0, 0, -1); R = np.stack((np.cross(bk, al), al, bk), 1) @ M.hand0[q].T; return V(g[0], up + .95 * HS * .75, g[1]) - R @ M.knuckle[q], al, bk
    return at
def skitter(M, n=78):
    """gone, backwards, on all fours, far too quick and quite level: only the hands and feet hurry. The eyes never leave you. It ends coiled, 5 to 6 blocks further off"""
    go = 62.0; T = np.array([go * mj(i, 11, 62) for i in range(n)]); per = 11; land = 6; at = lambda i: go * mj(min(i, n), 11, 62)
    def steps_(x, z, t0, lift, h_):
        o = [(0, t0, (x, z), 0)]; t = t0
        while t < 58: a = t + land - 1; b = a + per - land + 1; o.append((a, b if b < 60 else 999, (x * 1.12, z * (1 - mj(a, 40, 62)) + h_ * mj(a, 40, 62) + at((a + min(b, 66)) / 2)), lift)); t = b
        o[-1] = (o[-1][0], 999, o[-1][2], lift); return o
    hR, hL, fR, fL = steps_(-17, -27, 15, 6, -34), steps_(16, -29, 9, 6, -36), steps_(-13, 10, 10, 3.2, 12), steps_(11, 3, 16, 3.2, 1); foot = lambda F, yw: [(a, b, p, yw, l) for a, b, p, l in F]; f = dict(R=foot(fR, 20), L=foot(fL, -18))
    A = Act(M, n, soft=3.2, body=[(0, (0, 10.5, 6, -10, 0, 0)), (9, (0, 5, 5, -36, 0, 0)), (30, (0, 5.5, 5, -34, 5, 2)), (48, (0, 5, 6, -34, -5, -2)), (62, (0, 1.5, 9, -36, 2, 0)), (n - 1, (0, 0, 10, -37, 0, 1))], chest=[(0, (-6, 0, 0)), (12, (-12, 0, 0)), (30, (-10, -7, 3)), (48, (-10, 7, -3)), (n - 1, (-12, 0, 0))],
        head=[(0, (4, 0, -8)), (12, (12, 0, -10)), (60, (14, 0, -12)), (n - 1, (16, 0, -26))], jaw=[(0, 5), (12, 14), (60, 10), (n - 1, 3)], feetR=f["R"], feetL=f["L"], twitch=[(70, .9)], look=(0, 14, -60),
        R=dict(fingers=[(0, "rest"), (6, "knuckles"), (n - 1, "knuckles")], hold=[(8, 999, 8, 0, knuckled(M, "R", hR))]), L=dict(fingers=[(0, "claw"), (6, "knuckles"), (n - 1, "knuckles")], hold=[(8, 999, 8, 0, knuckled(M, "L", hL))]))
    A.shift = T; F = A.run(); return done(M, F, "skitter", (0, 10), travel=T, plants=f, ends="coiled, not at HOME: blend .3 s into whatever comes next")
# ---- 8
def burst(M, n=116):
    """he folds up over his own belly, holds himself together with both arms, shakes harder and harder, goes still; then everything opens at once. In picture `swap` the skin is gone: from there on the poses belong to the body of phase 2, whose skeleton is the same"""
    swap = 64; f = dict(R=[(0, 14, (-12, 9), 16, 0), (24, 92, (-15, 11), 24, 4), (102, 999, (-12, 9), 16, 4)], L=[(0, 20, (8, -1), -14, 0), (30, 98, (12, 2), -24, 4), (109, 999, (8, -1), -14, 4)]); q = lambda i: mj(i, 26, 54) * (1 - mj(i, 55, 58))
    A = Act(M, n, body=[(0, (0, 10.5, 6, -10, 0, 0)), (24, (0, 2, 9, -34, 0, 0)), (54, (0, 2, 11, -36, 0, 2)), (62, (0, 1.2, 11, -39, 0, 2)), (66, (0, 13, 5, 16, 0, 0)), (76, (0, 14, 6, 20, 0, 0)), (92, (0, 11, 7, -2, 4, 2)), (n - 1, (0, 10.5, 6, -10, 0, 0))], chest=[(0, (-6, 0, 0)), (26, (-20, 4, 0)), (62, (-24, 0, 0)), (67, (22, 0, 0)), (78, (18, 0, 0)), (94, (-8, 0, 0)), (n - 1, (-6, 0, 0))],
        head=[(0, (4, 0, -8)), (26, (-14, 6, -20)), (62, (-16, 0, -10)), (68, (34, 0, 0)), (78, (30, 0, 10)), (92, (0, 0, -26)), (n - 1, (4, 0, -8))], jaw=[(0, 5), (30, 16), (56, 4), (62, 0), (67, 48), (80, 44), (94, 10), (n - 1, 5)], feetR=f["R"], feetL=f["L"], sharp=[(65, 6, .8)], twitch=[(94, 1.0)], breath=.5,
        R=dict(swing=[(0, (34, -58, .88)), (22, (16, -52, .62)), (62, (-16, -58, .50)), (65, (70, 4, .97)), (69, (98, 26, .99)), (80, (92, 20, .97)), (96, (50, -44, .90)), (n - 1, (34, -58, .88))], palm=[(0, (.55, -.1, .8)), (24, (.3, .2, 1)), (62, (.2, .3, 1)), (68, (0, .1, -1)), (82, (0, .1, -1)), (n - 1, (.55, -.1, .8))], flex=[(0, 6), (30, 50), (62, 60), (68, -30), (84, -24), (n - 1, 6)], fingers=[(0, "rest"), (28, "claw"), (60, "hook"), (67, "splay"), (82, "splay"), (n - 1, "rest")]),
        L=dict(swing=[(0, (38, -48, .78)), (22, (14, -46, .52)), (62, (-18, -50, .44)), (65, (70, 6, .95)), (69, (100, 30, .99)), (80, (94, 24, .97)), (96, (50, -40, .8)), (n - 1, (38, -48, .78))], palm=[(0, (-.5, -.5, .6)), (24, (-.3, .2, 1)), (62, (-.2, .3, 1)), (68, (0, .1, -1)), (82, (0, .1, -1)), (n - 1, (-.5, -.5, .6))], flex=[(0, 14), (30, 50), (62, 60), (68, -30), (84, -24), (n - 1, 14)], fingers=[(0, "claw"), (28, "claw"), (60, "hook"), (67, "splay"), (82, "splay"), (n - 1, "claw")]))
    plain = A.curve; I = np.arange(n); s_ = np.array([q(i) for i in I]); sh = np.stack((np.sin(I * 2.2) * .35, np.sin(I * 1.7 + 1) * .25, 0 * I, np.sin(I * 2.0) * 1.5, np.sin(I * 1.6 + 2) * 1.4, np.sin(I * 2.35) * 1.8), 1) * s_[:, None]          # the shaking grows, then stops dead for a third of a second
    jolt = lambda late: sum(k * np.where(I >= a + late, np.exp(-(I - a - late) / 4.5) * (1 - np.exp(-(I - a - late) / .9)), 0) for a, k in ((36, 1.0), (44, 1.3), (50, 1.6), (55, 2.0)))[:, None] * np.array([1 - mj(i, 57, 61) for i in I])[:, None]          # and with every crack something in him hits against the skin from inside
    more = dict(body=2.0 * sh + jolt(0) * np.array((1.4, 3.4, 0, 13, 5, 8.)), chest=jolt(1.5) * np.array((17, -9, 6.)), head=jolt(3) * np.array((-26, 14, 18.)), jaw=jolt(2) * 24)
    def shaken(key, late=0.0, soft=None, src=None): c = plain(key, late, soft, src); return c + more[key].reshape(c.shape if c.ndim == 1 else more[key].shape) if key in more and src is None else c
    A.curve = shaken; F = A.run(); spot = lambda b, i: tuple(round(float(v), 1) for v in F[i].at(b, M.S[b]["tail"]) - ground(F[i]))
    ev = [dict(frame=a, what=w, at=spot(b, a), bone=b, count=c, force=v) for a, w, b, c, v in ((26, "drip", "spine", 6, 4), (36, "crack", "chest", 10, 12), (44, "crack", "neck1", 10, 14), (50, "crack", "spine", 14, 16), (55, "crack", "chest", 18, 18), (swap, "burst", "chest", 90, 55), (swap, "burst", "spine", 60, 45), (swap + 1, "skin_rags", "chest", 24, 38), (swap + 2, "mist", "chest", 40, 14), (72, "rain", "chest", 40, 0))]
    return done(M, F, "burst", (20, 62), [hit(M, F, swap + 2, "R", (9, 4, 9), 6, at=ground(F[swap + 2]) + (0, 12, -46))], plants=f, swap=swap, events=ev)
# ---- 11
def carried(g, n):
    """what carries a walker, picture by picture, from the plan of his steps"""
    return [[(p[0], p[2] - (2 if k[:4] == "foot" else 0), max(0.0, g.load(k, i / FPS))) for k in g.limbs for p in (g.foot(k, i / FPS)[0],) if g.foot(k, i / FPS)[1]] for i in range(n)]
def lord_walk(M, n=52):
    """phase 4: he walks as if he had never done anything else. Two long legs, a level head, both hands ready; the sword does not swing, the body goes round it"""
    sp = 27.0; g = CV.bent(Glide(sp, n / FPS, footL=[(0, 1.58, (10, 1.9, -15), 5)], footR=[(1.3, 2.88, (-10, 1.9, -15), 5)]))
    A = Act(M, n, True, soft=3.4, body=[(0, (1.6, 6.6, 4, -1, -5, 2)), (13, (3.2, 8.2, 4, 0, 0, 0)), (26, (-1.6, 6.6, 4, -1, 5, -2)), (39, (-3.2, 8.2, 4, 0, 0, 0))], chest=[(0, (1, 11, -3)), (26, (1, -11, 3))], head=[(0, (-2, 0, 0))], jaw=[(0, 3), (20, 6)], breath=.35, look=(0, 22, -90),
        R=dict(swing=[(0, (38, -46, .84)), (26, (30, -52, .86))], blade=[(0, (.35, .15, .30, -.9))]), L=dict(swing=[(0, (28, -50, .82)), (26, (40, -40, .84))], fingers=[(0, "claw"), (18, "splay"), (34, "claw")]))
    def feet(P, i):
        for q, yw in (("R", 8), ("L", -8)): p, down, x, _ = g.foot("foot" + q, i / FPS); M.leg(P, q, p, 34 * mj(x, .55, 1) if down else 34 * (1 - mj(x, 0, .85)) + 6 * math.sin(math.pi * x) ** 2, yw, -8 - 8 * x if down else -16 + 8 * mj(x))
    CV.bank(A); A.feet = feet; A.k["carried"] = carried(g, n); F = A.run(); toe = lambda P, q: P.at("foot" + q, M.S["foot" + q]["head"] + (0, -1.4, -5.0)); print("lord_walk: worst slip", round(max(float(np.linalg.norm(toe(F[i + 1], q) - toe(F[i], q) - (0, 0, sp / FPS))) for q in "RL" for i in range(n - 1) if all(g.foot("foot" + q, j / FPS)[1] for j in (i, i + 1))), 3))
    return done(M, F, "lord_walk", loop=True, speed=sp)
# ---- 12
def blade_sweep(M, n=94):
    """phase 4: the sword goes back behind him, all of it, and waits level, the whole of him wound up over his right leg; then one long cut from his right to his left at the height of a throat. He steps through it, and it does not let him go: it pulls him round and down over his front leg before he has it back"""
    f = dict(R=[(0, 34, (-11, 4), 14, 0), (43, 72, (-7, -19), -16, 7), (86, 999, (-11, 4), 14, 5)], L=[(0, 12, (11, -4), -14, 0), (24, 52, (17, -7), -26, 6), (61, 74, (15, 4), -30, 4), (84, 999, (11, -4), -14, 3)])
    A = Act(M, n, body=[(0, (0, 7, 5, -3, 0, 0)), (26, (-6, 1.4, 11, -6, 34, 9)), (37, (-7, .2, 12.5, -7, 42, 11)), (41, (-3, 0, 6, -20, 20, 4)), (44, (1, .6, -2, -29, -8, -4)), (50, (6, .4, -7, -33, -44, -13)), (56, (7, -.6, -8, -35, -54, -15)), (66, (4, 2, -3, -24, -38, -8)), (76, (1, 5, 3, -10, -14, -2)), (n - 1, (0, 7, 5, -3, 0, 0))], chest=[(0, (-2, 0, 0)), (28, (-4, 28, 5)), (38, (-4, 36, 7)), (45, (-14, -6, -3)), (52, (-13, -36, -8)), (58, (-14, -40, -8)), (70, (-6, -18, 0)), (n - 1, (-2, 0, 0))], head=[(0, (0, 0, 0)), (30, (4, -14, 6)), (46, (4, 6, -6)), (56, (10, 34, -14)), (70, (6, 16, 0)), (n - 1, (0, 0, 0))], jaw=[(0, 3), (36, 1), (44, 40), (58, 20), (n - 1, 3)], feetR=f["R"], feetL=f["L"], sharp=[(43, 7, .9)], thud=[(44, 1.2), (57, .5)], breath=.6, look=(0, 18, -80),
        R=dict(swing=[(0, (34, -50, .86)), (16, (72, -24, .90)), (28, (114, -4, .97)), (38, (126, -2, .99)), (41, (70, -20, 1)), (43, (22, -30, 1.02)), (45, (-24, -30, 1.02)), (50, (-66, -18, .92)), (57, (-76, -14, .86)), (70, (-20, -34, .82)), (n - 1, (34, -50, .86))], blade=[(0, (.35, .15, .30, -.9)), (20, (.5, -.6, .55, -.2)), (30, (.75, -.3, .30, .35)), (38, (.8, -.2, .28, .40)), (42, (.9, -.35, .42, -.2)), (45, (.9, .20, .46, -.35)), (52, (.8, .5, .35, -.1)), (58, (.7, .7, .3, .1)), (72, (.4, .4, .5, -.6)), (n - 1, (.35, .15, .30, -.9))]),
        L=dict(swing=[(0, (34, -46, .84)), (30, (4, -20, .76)), (39, (-8, -14, .74)), (46, (84, -2, .94)), (55, (124, 8, .97)), (64, (112, -10, .92)), (n - 1, (34, -46, .84))], palm=[(0, (-.6, -.2, .5)), (34, (-.4, -.8, -.4)), (50, (0, -.9, -.4)), (n - 1, (-.6, -.2, .5))], fingers=[(0, "claw"), (30, "splay"), (64, "splay"), (76, "limp"), (n - 1, "claw")]))
    F = A.run(); c = min(range(39, 50), key=lambda i: abs(F[i].at("sword", M.tip)[0])); return done(M, F, "blade_sweep", (12, 38), [hit(M, F, c, "blade", (12, 1.5, 6), 14)], plants=f, open=(54, 80))
# ---- 13
class Chain:
    """a chain with a hook, paid out of a hand. at(A, B, sag) -> bones to draw. In the game: a row of small links or a beam, plus the hook as a thrown thing"""
    P_ = 3.3
    def __init__(s, n=34):
        s.n, s.B = n, Body(); st = mat(lambda q: shade(hexs("17181b", "3a3d42", "8f9498"), .42 + .5 * (smooth(q.P, .7, 3) - .5) + .22 * q.N[..., 1]), 3); y = lambda *a: [(0, v, 0) for v in a]
        for i in range(n): f_ = (0, 0, 1) if i % 2 else (1, 0, 0); s.B.loft(f"k{i}", y(-.4, .4, 2.9, 3.7), [1.0, 2.0, 2.0, 1.0], st, .75, 4, f_, solid=False)
        s.B.loft("khook", [(0, -1, 0), (0, 3.4, 0), (0, 6.0, -1.4), (0, 6.6, -4.2), (0, 4.6, -6.4), (0, 1.8, -6.0)], [1.6, 1.8, 2.3, 2.3, 1.7, .2], st, None, 5, (1, 0, 0), solid=False); s.B.paint()
    def at(s, A, B, sag=0.0, face=None):
        """A: the hand, B: the ring of the hook. Links that are not needed yet stay in the hand, too small to be seen"""
        A, B = V(*A), V(*B); D = float(np.linalg.norm(B - A)); t = np.linspace(0, 1, 60); X = A + (B - A) * t[:, None] - V(0, 1, 0) * (4 * sag * t * (1 - t))[:, None]; X[:, 1] = np.maximum(X[:, 1], .8); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; o = {}; at = lambda l: np.array([np.interp(l, L, X[:, j]) for j in range(3)])
        for i in range(s.n): e = L[-1] - i * s.P_; o[f"k{i}"] = (np.eye(3) * 1e-6, V(0, -500, 0)) if e < 1.0 else (frame(at(e) - at(max(0, e - s.P_)) + V(0, 1e-6, 0), V(0, 0, -1)) @ np.diag((1, -1, 1)) @ np.diag((-1, 1, 1)), at(e))
        d = unit(X[-1] - X[-3]) if D > 1 else V(0, -1, 0); d = unit(V(*face)) if face is not None else d; o["khook"] = (frame(d, V(0, 1, 0)) , B); return o
def palm_at(M, P, q): """the middle of the closed hand"""; h_ = M.B.hands[q]; return P.at("hand" + q, M.S["hand" + q]["head"] + h_.along * 5.6 * HS - h_.back * 1.7 * HS)
def dragged(Mn, C0, f0, t0, t1, to, n, lift=2.0):
    """a man who stands, is hooked at f0, and from t0 to t1 comes over the ground on his back to `to`"""
    men, spot = [], []
    for i in range(n):
        a = mj(i, f0, f0 + 5); u = mj(i, t0, t1); fall = mj(i, t0 - 1, t0 + 7); R = ry(180) @ rx(-16 * a * (1 - fall) + 80 * fall) @ rz(10 * math.sin(i * .8) * u * (1 - u) * 4); o = V(*C0) * (1 - u) + V(*to) * u + V(0, 7 * math.sin(math.pi * min(1, max(0, (i - t0) / 11))) ** 2 * (t0 <= i < t0 + 11), 0); y = min((o + R @ V(x, y_, z))[1] for x in (-3.8, 3.8) for y_ in (0, 20) for z in (-1.8, 1.8)); o = o + V(0, max(0, .1 - y), 0)
        Q = Pose(Mn[0]); Q.root("man", R, o + R @ V(0, 9, 0)); k = (i > f0) * 24 * (1 - .6 * u); Q.turn("legA", rx(k * math.sin(i * 1.1))); Q.turn("legB", rx(-k * math.sin(i * 1.1 + .7))); Q.turn("skull", rx(-20 * a)); men.append(Q); spot.append(o + R @ V(0, 12.5, 1.6))
    return men, spot
def chain_throw(M, n=118):
    """phase 4: the left hand lets a hook down on its chain, swings it round once, slowly, and once not slowly; it flies 9 blocks, holds, and he pulls with his whole back"""
    rel, got, pull0, pull1 = 50, 57, 66, 84; f = dict(R=[(0, 60, (-11, 4), 14, 0), (68, 98, (-14, 12), 18, 5), (108, 999, (-11, 4), 14, 4)], L=[(0, 38, (11, -4), -14, 0), (48, 72, (11, -15), -8, 6), (82, 999, (11, -4), -14, 5)]); Mn = man(); ch = Chain(); A = Act(M, n, body=[(0, (0, 7, 5, -3, 0, 0)), (24, (2, 5.6, 7, -5, -8, -3)), (42, (3, 5, 9, -2, -22, -5)), (51, (0, 2, 1, -28, 14, 3)), (60, (0, 2, 1, -28, 14, 2)), (67, (0, 3, 2, -22, 6, 2)), (80, (1, 4, 9, 6, -24, -5)), (96, (0, 4, 7, -4, -12, -2)), (n - 1, (0, 7, 5, -3, 0, 0))],
        chest=[(0, (-2, 0, 0)), (42, (6, -22, -5)), (52, (-14, 18, 4)), (66, (-12, 14, 2)), (80, (8, -22, -4)), (n - 1, (-2, 0, 0))], head=[(0, (0, 0, 0)), (40, (0, 0, -8)), (56, (2, 0, 4)), (84, (2, 0, -12)), (n - 1, (0, 0, 0))], jaw=[(0, 3), (44, 8), (53, 26), (66, 4), (76, 34), (n - 1, 3)], feetR=f["R"], feetL=f["L"], sharp=[(50, 6, 1.0), (68, 5, 1.1)], breath=.6, look=(0, 16, -90),
        L=dict(swing=[(0, (34, -46, .84)), (16, (58, -20, .84)), (30, (72, 8, .88)), (42, (104, 34, .95)), (47, (60, 40, .97)), (50, (14, 14, 1.0)), (54, (0, -8, 1.02)), (65, (0, -12, 1.0)), (76, (50, -24, .62)), (86, (74, -22, .66)), (n - 1, (34, -46, .84))], palm=[(0, (-.6, -.2, .5)), (30, (-.2, -.9, -.3)), (n - 1, (-.6, -.2, .5))], fingers=[(0, "claw"), (12, "fist"), (48, "fist"), (51, "splay"), (56, "hook"), (62, "fist"), (100, "fist"), (n - 1, "claw")]),
        R=dict(swing=[(0, (34, -50, .86)), (44, (30, -40, .84)), (54, (78, -26, .92)), (80, (20, -40, .84)), (n - 1, (34, -50, .86))], blade=[(0, (.35, .15, .30, -.9)), (54, (.5, -.4, .5, .3)), (n - 1, (.35, .15, .30, -.9))]))
    F = A.run(); Z = ground(F[got])[2]; C0 = V(0, 0, Z - 9 * BLOCK); men, spot = dragged(Mn, C0, got, pull0, pull1, V(4, 0, Z - 3.4 * BLOCK), n); th = lambda i: -90 + 360 * mj(i, 14, 40) + 330 * mj(i, 33, 50); ring = []
    for i in range(n):
        H_ = palm_at(M, F[i], "L"); r = 5 + 13 * mj(i, 6, 26); a = math.radians(th(i)); w = H_ + V(3 * math.cos(a), r * math.sin(a), -r * math.cos(a)); w[1] = max(w[1], 1.5)
        if i > rel: u = min(1, (i - rel) / (got - rel)); w = ring[rel][1] * (1 - u) + spot[got] * u + V(0, 9 * math.sin(math.pi * u), 0)
        if i >= got: w = spot[i]
        ring.append((H_, w))
    slack = lambda i: 0 if i < rel else 7 * mj(i, got, got + 4) * (1 - mj(i, pull0 - 6, pull0)) + 5 * mj(i, pull1, pull1 + 10); return done(M, F, "chain_throw", (14, 48), [hit(M, F, got, "L", (1.5, 2, 1.5), 7, at=C0 + (0, 12, 0))], plants=f, men=men, man=Mn, chain=ch, ring=ring, events=[dict(frame=rel, what="hook_leaves"), dict(frame=got, what="hooked"), dict(frame=pull0, what="pull", to_blocks=3.4)], more=lambda i: [(Mn[1].quads, men[i].bones()), (ch.B.quads, ch.at(*ring[i], slack(i)))])
# ---- 14
def chain_cast(M, n=104):
    """phase 3: he does not throw, he is thrown. The stilts jerk the hung arm up in three pulls, elbow, wrist, elbow, and crack it down like a whip; the chain on the sword flies 8 blocks. Everything that is not held comes late"""
    rel, got, p0, p1 = 52, 59, 68, 82; Mn = man(); ch = Chain(30); from phases import Shade; Sh = M.shade = getattr(M, "shade", None) or Shade(M)
    A = Act(M, n, soft=2.0, body=[(0, (0, 7, 0, -10, 0, -3)), (14, (0, 6, 1, -14, 2, -5)), (18, (-2, 9, 2, -4, 10, 4)), (28, (-2, 8, 2, -8, 12, 2)), (31, (-3, 11.5, 4, 4, 20, 8)), (42, (-3, 10.5, 4, 0, 20, 7)), (45, (-3, 13, 6, 10, 26, 10)), (50, (-2, 12.5, 6, 8, 24, 9)), (54, (1, 3, -3, -32, -14, -7)), (66, (1, 4.5, -2, -27, -12, -4)), (70, (0, 11, 5, 4, 14, 6)), (84, (0, 7.5, 2, -8, 6, 0)), (n - 1, (0, 7, 0, -10, 0, -3))], chest=[(0, (-14, 0, 6)), (30, (-4, 12, 2)), (46, (8, 20, -4)), (55, (-24, -16, 4)), (71, (4, 12, 0)), (n - 1, (-14, 0, 6))],
        head=[(0, (-14, -8, -16)), (18, (-24, -4, -26)), (32, (-28, 6, -8)), (47, (-6, 10, 12)), (57, (4, 0, -30)), (72, (-26, 6, 10)), (n - 1, (-14, -8, -16))], jaw=[(0, 14), (32, 22), (56, 40), (72, 24), (n - 1, 14)], sharp=[(17, 4, .7), (30, 4, .7), (44, 4, .7), (52, 5, .8), (69, 4, .7)], breath=1.0, look=(0, 14, -80),
        R=dict(swing=[(0, (46, -40, .78)), (14, (44, -42, .78)), (18, (62, -16, .72)), (28, (64, -20, .74)), (31, (84, 22, .78)), (41, (86, 24, .80)), (46, (72, 66, .93)), (49, (52, 80, .97)), (52, (16, 20, 1)), (55, (2, -26, 1.02)), (66, (2, -25, 1.0)), (71, (44, 8, .80)), (90, (52, -26, .78)), (n - 1, (46, -40, .78))], blade=[(0, (.2, .1, .5, -.8)), (31, (.3, -.2, .8, -.3)), (47, (.4, .1, .4, .8)), (55, (.6, .1, .5, -.6)), (71, (.2, -.1, .9, -.3)), (n - 1, (.2, .1, .5, -.8))]))
    def dangle(P, i): w_ = 4 * math.pi / (n - 1); k = max(0.0, 1 - abs(i - 47) / 9) + max(0.0, 1 - abs(i - 71) / 9); P.limb(("thighL", "shinL"), P.at("hips", M.S["thighL"]["head"]) + V(2.5 + 1.5 * math.sin(w_ * i), -17 + 10 * mj(i, 52, 60) * (1 - mj(i, 64, 76)), -1 + 3 * math.sin(w_ * i - 1) + 6 * k), (.2, .1, -1)); P.aim("metaL", V(.05, -1, -.35 + .2 * math.sin(w_ * i - 1.6)), V(0, 0, -1)); P.world("footL", rx(-52 + 10 * math.sin(w_ * i - 2)))
    A.feet = dangle; F = A.run(); Z = ground(F[got])[2]; C0 = V(0, 0, Z - 8 * BLOCK); men, spot = dragged(Mn, C0, got, p0, p1, V(-3, 0, Z - 3.6 * BLOCK), n); butt = M.S["handR"]["head"] + V(-7.5, -6.5, -2.5); ring = []; w = None; v = V(0, 0, 0)
    for i in range(n):
        H_ = F[i].at("handR", butt); want = H_ + V(0, -13, 0)
        if w is None: w = want.copy()
        for _ in range(4): v = (v + (want - w) * .010 + V(0, -.05, 0)) * .93; w = w + v; d = w - H_; L = np.linalg.norm(d); w = H_ + d / max(L, 1e-9) * min(L, 14); w[1] = max(w[1], 1.5)
        o = w
        if i > rel: u = min(1, (i - rel) / (got - rel)); o = ring[rel][1] * (1 - u) + spot[got] * u + V(0, 10 * math.sin(math.pi * u), 0)
        if i >= got: o = spot[i]
        ring.append((H_, V(*o)))
    slack = lambda i: 0 if i < rel else 6 * mj(i, got, got + 4) * (1 - mj(i, p0 - 5, p0)) + 5 * mj(i, p1, p1 + 10); return done(M, F, "chain_cast", (14, 50), [hit(M, F, got, "R", (1.5, 2, 1.5), 6, at=C0 + (0, 12, 0))], men=men, man=Mn, chain=ch, ring=ring, shade=Sh, events=[dict(frame=a, what="jerk", at=b) for a, b in ((17, "elbow"), (30, "wrist"), (44, "elbow"), (69, "both"))] + [dict(frame=rel, what="hook_leaves"), dict(frame=got, what="hooked"), dict(frame=p0, what="pull", to_blocks=3.6)], more=lambda i: [(Mn[1].quads, men[i].bones()), (ch.B.quads, ch.at(*ring[i], slack(i))), (Sh.B.quads, Sh.at(F[i], i / FPS))])
ALL = {"idle": idle, "walk": walk_, "long_swipe": long_swipe, "overhead": overhead, "grab_high": grab_high, "grab_low": grab_low, "lunge": lunge, "frenzy": frenzy, "skitter": skitter, "burst": burst, "lord_walk": lord_walk, "blade_sweep": blade_sweep, "chain_throw": chain_throw, "chain_cast": chain_cast}
# ---- looking
MAIN = ("hips", "spine", "chest", "clavR", "clavL", "upperR", "upperL", "midL", "foreR", "foreL", "handR", "handL", "thighR", "thighL", "shinR", "shinL", "metaR", "metaL", "footR", "footL", "neck1", "neck2", "head")
def check(M, F, x, limit=40):
    """bones that turn more than `limit` degrees on their parent from one picture to the next; planted feet that slide; hands and feet that did not get there"""
    bad = []; top = (0, "", 0); n = len(F); near = [h_["frame"] for h_ in x["hits"]] + [e["frame"] for e in x.get("events", ()) if e["what"] == "jerk"]
    for b in MAIN:
        if b not in M.S.b or b not in F[0].R: continue
        par = M.S[b]["par"]; T = [P.R[par].T @ P.R[b] if par else P.R[b] for P in F]
        for i in range(n if x["loop"] else n - 1):
            a = ang(T[i], T[(i + 1) % n]); top = max(top, (round(a), b, i))
            if a > limit: bad.append((b, i, round(a), "in a blow or jerk" if any(-7 <= i - f <= 3 for f in near) else "FLIP"))
    slip = 0.0
    if x.get("plants"):
        for q in "RL":
            t = [P.at("foot" + q, M.S["foot" + q]["head"] + (0, -1.4, -5.0)) for P in F]
            for (a, b, *_) in x["plants"][q]: slip = max([slip] + [float(np.linalg.norm(t[i + 1] - t[i])) for i in range(int(a), min(int(b), n - 1))])
    m = max(max([v for k, v in P.miss.items()] + [getattr(P, "off", 0)]) for P in F); low = min(min(P.tail(b)[1] for b in M.S.b if b[:4] in ("hand", "foot") or (b[0] in "ft" and b[1].isdigit() and b[2] in "abc")) for P in F)
    print(f"{x['name']:12} {x['seconds']:5.2f} s | hits", [(h_["frame"], h_["at"], h_["blocks"]) for h_ in x["hits"]], f"| tell {x['tell']} | biggest turn {top} | over {limit}: {bad[:6]} | slip {slip:.2f} | missed {m:.2f} | lowest {low:.1f}", flush=True); return bad
def sheet(name, M=None, every=5, yaw=90, out="/tmp/moves", sc=3.0, W=430, H=300, at=(0, 30, -28), cols=4, frames=None, move=None, pitch=6, ss=1):
    """contact sheet; a block is 11 units, a floor tile 19"""
    from PIL import Image, ImageDraw
    M = M or Humbaba(phase=PHASE.get(name, 1)); F, x = move or ALL[name](M); fr = list(frames or range(0, len(F), every)); G = Image.new("RGB", (W * cols, H * -(-len(fr) // cols))); d = ImageDraw.Draw(G); Mn = None
    if "more" not in x and x["hits"]: Mn = man(); h0 = x["hits"][0]; R_ = ry(180); stand = V(*h0["at"]) * (1, 0, 1) + ground(F[h0["frame"]]); Q = Pose(Mn[0]); Q.root("man", R_, stand + V(0, 9, 0)); Mn = [(Mn[1].quads, Q.bones())]
    for k, i in enumerate(fr): c = V(*at) + (0, 0, x["travel"][i] * .6); G.paste(Image.fromarray(scene(M.B.quads, F[i].bones(), yaw=yaw, pitch=pitch, sc=sc, W=W, H=H, at=c, floor=tiles(SPEED * i / 20 if name == "walk" else 0), ss=ss, more=x["more"](i) if "more" in x else Mn or [])), (k % cols * W, k // cols * H)); hot = any(i == h_["frame"] for h_ in x["hits"]); d.text((k % cols * W + 6, k // cols * H + 4), f"{i}" + (" HIT" if hot else " tell" if x["tell"][0] <= i < x["tell"][1] else ""), fill=(255, 80, 60) if hot else (255, 255, 255))
    p = Path(out); p.mkdir(exist_ok=True, parents=True); G.save(p / f"{name}.png"); return p / f"{name}.png"
PHASE = {"lord_walk": 4, "blade_sweep": 4, "chain_throw": 4, "chain_cast": 3}
if __name__ == "__main__":
    for ph in (1, 3, 4):
        todo = [a for a in (sys.argv[1:] or ALL) if PHASE.get(a, 1) == ph]
        if todo:
            M = Humbaba(phase=ph)
            for a in todo: mv = ALL[a](M); check(M, *mv); print(sheet(a, M, move=mv))
