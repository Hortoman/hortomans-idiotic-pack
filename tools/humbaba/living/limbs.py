"""BODY 4 LOSES ITS LIMBS. Any of the four, in any order: 16 states. m is the sum of what is gone: 1 right arm, 2 left arm, 4 right leg, 8 left leg; code(m) names it ("4ac": a right arm, b left arm, c right leg, d left leg).
Every state has its own stance, gait, blows, the moment in which it is made (hurt) and its death. Whole (0) keeps the moves it has.
The sword goes where something can hold it: right hand, left hand, and when both are gone he bites it.
What moves him is a spring, not a drawn curve: a limb pushes, and when it lets go he FALLS until the next one catches him.
    MOVES(m) -> name -> f(M) -> (poses, x)      python3 limbs.py [state ...] -> /tmp/moves/limb_*.png"""
from gaits import *
from mesh import Quad
from attacks import flat, palm_at
A_, B_, C_, D_ = 1, 2, 4, 8; ALL16 = range(1, 16); code = lambda m: "".join("abcd"[i] for i in range(4) if m >> i & 1)
ARM = dict(R=1, L=2); LEG = dict(R=4, L=8); SD = dict(R=-1, L=1)
arms = lambda m: [q for q in "RL" if not m & ARM[q]]; legs = lambda m: [q for q in "RL" if not m & LEG[q]]
holder = lambda m: (arms(m) or ["J"])[0]                                   # who has the sword
def spring(T, hz=1.7, z=.38, loop=False, warm=3):
    """a heavy thing that is pulled to T (picture by picture): late, past it, and back"""
    T = np.asarray(T, float); T = T[:, None] if T.ndim == 1 else T; n = len(T); w = 2 * math.pi * hz; x, v = T[0].copy(), T[0] * 0; out = np.zeros_like(T); sub = 4; h_ = 1 / FPS / sub
    for i in range(n * (warm + 1 if loop else 1)):
        for _ in range(sub): v = v + h_ * (w * w * (T[i % n] - x) - 2 * z * w * v); x = x + h_ * v
        out[i % n] = x
    return out
def held_keys(keys, n, loop=False):
    """[(picture, value)]: straight from one to the next, before the spring makes it alive"""
    k = sorted(keys, key=lambda a: a[0]); f = [a for a, _ in k]; v = np.array([np.atleast_1d(np.array(b, float)) for _, b in k]); return np.stack([np.interp(np.arange(n), f, v[:, j], **(dict(period=n) if loop else {})) for j in range(v.shape[1])], 1)
def heavy(keys, n, loop=False, hz=1.7, z=.38, home=True):
    T = held_keys(keys, n, loop); X = spring(T, hz, z, loop)
    if not loop and home: w = np.array([mj(i, n - 12, n - 1) for i in range(n)])[:, None]; X = X * (1 - w) + T[-1] * w          # and at the end exactly where the next clip begins
    return [(i, X[i]) for i in range(n)]
# ---- how he stands
def stand_(m):
    """hips (x, y, z, nod, yaw, roll) from rest, chest on top, where hands and feet are set down. Two arms, two legs: nobody asks"""
    a, l = arms(m), legs(m); na, nl = len(a), len(l); s = SD[a[0]] if na == 1 else 0; t = SD[l[0]] if nl == 1 else 0; o = -s or 0
    if nl == 2: S = dict(body=(1.5 * s, 1, 4, -37, 6 * s, 5 * s), chest=(-10, 5 * s, 4 * s), hands={}, feet=dict(R=(-11, 1), L=(11, -3))) if na else dict(body=(0, 1.5, 9, -62, 0, 0), chest=(-8, 0, 0), hands={}, feet=dict(R=(-9, -5), L=(9, -9)))
    elif nl == 1: S = {2: dict(body=(3 * t, -3, 6, -48, -6 * t, -5 * t), chest=(-4, 0, 3 * t)), 1: dict(body=(2 * t + 2 * s, -9, 6, -56, 7 * s, 6 * s), chest=(-6, 4 * s, 4 * s)), 0: dict(body=(3 * t, -10, 13, -104, 7 * t, 11 * t), chest=(9, 5 * t, 6 * t))}[na]; S.update(hands={}, feet={l[0]: (3.5 * t, 3)})
    else: S = {2: dict(body=(0, -21, 8, -47, 3, 2), chest=(-3, 0, 0)), 1: dict(body=(1.5 * s, -21, 9, -66, 9 * s, 13 * s), chest=(-3, 8 * s, 8 * s)), 0: dict(body=(0, -20.5, 10, -99, 5, 7), chest=(24, 4, 8))}[na]; S.update(hands={}, feet={})
    H_ = holder(m); free_ = [q for q in a if q != H_]                          # who has no sword to carry leans on that hand; with one hand he leans on the fist with the hilt in it
    reach_ = {2: (17, -24), 1: (15, -27), 0: (22, -22)}[nl]
    for q in (free_ or a if (na < 2 or nl < 2) else []): S["hands"][q] = (SD[q] * reach_[0] * (.62 if na == 1 else 1), reach_[1])
    if nl < 2 and na == 2: S["hands"][H_] = (SD[H_] * reach_[0] * 1.08, reach_[1] + 5)
    if nl == 1 and H_ != "J" and SD[H_] == t: S["hands"][H_] = (SD[H_] * 27, reach_[1] + 9)          # he leans to the side of his only leg: there the fist with the sword stands further out, not under his face
    if nl == 1 and na == 1 and H_ != "J" and SD[H_] != t: S["hands"][H_] = (SD[H_] * 21, reach_[1] + 4)
    if nl == 0 and na == 2: S["hands"][H_] = (SD[H_] * 27, reach_[1] + 6)
    S["head"] = {2: (-6, 0, -10), 1: (-2, 0, -12 * (s or t)), 0: (6, 0, 16)}[nl] if na else {2: (-4, 6, 0), 1: (8, -6 * t, -16 * t), 0: (12, 5, -20)}[nl]; S["jaw"] = 8 if na else 4; return S
def fist(M, q, m, wrist, blade=(.1, .0), lift=0.0):
    """a hand on the ground: open if it is empty, on its knuckles if it holds the hilt"""
    x, z = wrist
    if q == holder(m): Q = ry(-SD[q] * 12) @ rx(8); al, bk = Q @ V(0, -1, 0), Q @ V(0, 0, -1); R = np.stack((np.cross(bk, al), al, bk), 1) @ M.hand0[q].T; return V(x, .95 * HS * .75 + 1.6 + lift, z) - R @ M.knuckle[q], al, bk
    return flat(M, q, (x, 1.2 + lift, z), SD[q] * -16)
GRIP = lambda P: P.at("head", h(0, -5.6, -12.5))
def sword_to(M, m, D, rev=None):
    """the sword follows its holder. D: per picture (share along the forearm, x, y, z) of the direction of the blade; in the mouth: a direction as the head sees it"""
    if M.phase < 4: return lambda i, P: None
    K = Blade(M); q = holder(m)
    def f(i, P):
        e = D[i]
        if q == "J": d = unit(P.R["head"] @ V(*e[1:])); p = GRIP(P); ed = P.R["head"] @ V(0, -.2, -1)
        else: fd = unit(P.tail(M.J[q][-1]) - P.H[M.J[q][-1]]); d = unit(fd * e[0] + e[1:]); p = palm_at(M, P, q); ed = fd
        ln = 40.0; low = (p + d * ln)[1]                                       # the point does not go into the floor: it lies on it
        if low < 1.0: y_ = max(-.95, min(.95, (1.0 - p[1]) / ln)); w_ = V(d[0], 0, d[2]); w_ = unit(w_) if np.linalg.norm(w_) > .05 else V(0, 0, -1); d = w_ * math.sqrt(1 - y_ * y_) + V(0, y_, 0)
        if q != "J":                                                          # the fist closes round the hilt: the wrist turns to the blade, and what it cannot turn the blade gives way
            wr = P.H["hand" + q]; c = float(d @ fd); lim = math.cos(math.radians(38))
            if abs(c) > lim: s_ = d - fd * c; s_ = s_ / max(1e-6, np.linalg.norm(s_)) if np.linalg.norm(s_) > .02 else unit(np.cross(fd, (0, 1, .1))); d = unit(fd * math.copysign(lim, c) + s_ * math.sqrt(1 - lim * lim))
            al = unit(fd - d * (fd @ d)); H_ = M.B.hands[q]; sd_ = 1.0 if np.cross(K.u if q == "R" else K.u * V(-1, 1, 1), H_.along) @ H_.back > 0 else -1.0; old = was.get(q); bk = np.cross(d, al) * sd_
            Rn = np.stack((np.cross(bk, al), al, bk), 1) @ M.hand0[q].T; turned_ = Rn @ P.R["hand" + q].T
            for b in below(M, "hand" + q): P.R[b] = turned_ @ P.R[b]; P.H[b] = wr + turned_ @ (P.H[b] - wr)
            p = palm_at(M, P, q); ed = al
            low = min(min(P.tail(b_)[1], P.H[b_][1]) for g_ in H_.fingers for b_ in g_) if not i % 1 else 1          # and no knuckle in the floor
            if low < .3: P.lift_ = .3 - low
        if rev is not None and rev[i] > 0 and q != "J": d = spin(ed, 180 * rev[i]) @ d                 # turned over in the fist: the blade comes out below the little finger
        P.R["sword"], P.H["sword"] = K.from_grip(p, d, ed)
    was = {}; return f
def unsink(M, F, qs="RL"):
    """no hand goes through the floor: where fingers would, the wrist is lifted by as much, arm and sword with it"""
    from scipy.ndimage import maximum_filter1d
    for q in qs:
        fb = [b for g_ in M.B.hands[q].fingers for b in g_]; low = np.array([min(min(P.tail(b)[1], P.H[b][1]) for b in fb) for P in F]); d = np.maximum(0, .4 - low)
        if d.max() < .8: continue
        d = np.maximum(d, gaussian_filter1d(maximum_filter1d(d, 3), 1.0, mode="nearest")); sub = below(M, "hand" + q)
        for P, y in zip(F, d):
            if y < .05: continue
            has = np.linalg.norm(P.H["sword"] - P.H["hand" + q]) < 12 if "sword" in P.H else False; n0 = M.J[q]; a, k, w = P.H[n0[0]].copy(), P.H[n0[1]].copy(), P.H["hand" + q].copy(); pole = k - (a + w) / 2; new = P.limb(n0, w + V(0, y, 0), pole if np.linalg.norm(pole) > .5 else V(0, 1, 0)); mv = new - w
            for b in sub: P.H[b] = P.H[b] + mv
            if has:
                for b in P.H:
                    if b == "sword" or b.startswith("link"): P.H[b] = P.H[b] + mv
    return F
def clear_head(M, F, room=None, most=40.0, only=None):
    """the blade is not carried through his own face: where it would be, it turns away about the fist, no further than it must"""
    n = len(F); A = np.zeros(n); X = np.zeros((n, 3)); C_ = np.array([q.o + (q.eu + q.ev) / 2 for q in M.B.quads if q.bone == "head"]); c0 = np.median(C_, 0); room = room or 1.5 + .52 * float(np.median(np.linalg.norm(C_ - c0, axis=1)))
    for i, P in enumerate(F):
        a, b, c = P.H["sword"], P.at("sword", M.tip), P.at("head", c0); d = b - a; L = np.linalg.norm(d); d = d / L; u = float(np.clip((c - a) @ d, 0, L)); v = a + d * u - c; z = np.linalg.norm(v)
        if z < room and u > 3: v = v / z if z > .3 else unit(np.cross(d, (0, 1, 0))); X[i] = unit(np.cross(d, v)); A[i] = min(most, math.degrees(math.asin(min(1.0, (room - z) / u))))
    if A.max() < 1.5: return F
    S = np.stack([gaussian_filter1d(X[:, j] * A, 2.0, mode="nearest") for j in range(3)], 1); peak = np.linalg.norm(S, axis=1)
    for i, P in enumerate(F):
        r = S[i] if A[i] == 0 or peak[i] >= A[i] else X[i] * A[i]; g = float(np.linalg.norm(r))
        if g < .4 or (only and not only(i)): continue
        R = spin(unit(r), g); p = palm_at(M, P, "R") if np.linalg.norm(P.H["handR"] - P.H["sword"]) < np.linalg.norm(P.H["handL"] - P.H["sword"]) else palm_at(M, P, "L")
        for b in list(P.H):
            if b == "sword" or b.startswith("link"): P.R[b] = R @ P.R[b]; P.H[b] = p + R @ (P.H[b] - p)
    return F
def calm_legs(M, F, loop=False):
    """a knee that has two ways to bend must not change its mind between two pictures: there the leg is drawn out over a few"""
    for q in "RL":
        J_ = np.array([P.tail("meta" + q) for P in F]); v = np.diff(J_, axis=0); ac = np.r_[0, np.linalg.norm(np.diff(v, axis=0), axis=1), 0]; bad = [i for i in range(1, len(F) - 1) if ac[i] > 16]
        if not bad: continue
        G_ = [[bad[0]]]
        for i in bad[1:]: G_[-1].append(i) if i - G_[-1][-1] < 7 else G_.append([i])
        for bad in G_: _calm(M, F, q, max(0, min(bad) - 4), min(len(F) - 1, max(bad) + 4))
    return F
def _calm(M, F, q, lo, hi):
    if True:
        names = [b for b in ("thigh" + q, "shin" + q, "meta" + q, "foot" + q, "heel" + q) if b in M.S.b]; loc = lambda P, b: P.R[M.S[b]["par"]].T @ P.R[b]; A_, B_ = {b: loc(F[lo], b) for b in names}, {b: loc(F[hi], b) for b in names}
        for i in range(lo + 1, hi): [F[i].turn(b, between(A_[b], B_[b], mj(i, lo, hi))) for b in names]
    return F
def raised(M, F, bones):
    """he rolls: what would be under the floor lifts all of him"""
    low = np.array([min(min(P.H[b][1], P.tail(b)[1]) for b in bones) for P in F]); d = np.maximum(0, 1.0 - low)
    if d.max() < 1.5: return F
    from scipy.ndimage import maximum_filter1d
    d = np.maximum(d, gaussian_filter1d(maximum_filter1d(d, 5), 1.6, mode="nearest"))
    for P, y in zip(F, d):
        for b in P.H: P.H[b] = P.H[b] + V(0, y, 0)
    return F
def decent(M, F, a, m):
    """what no body can do, taken out at the very end (sense.py finds it): blade through his own face, a snapping knee, limbs in the floor"""
    q_ = [q for q in "RL" if not m & ARM[q]]; l_ = [q for q in "RL" if not m & LEG[q]]
    if m and a in ("roll", "leap"): F = calm_legs(M, F)
    if a == "roll": F = raised(M, F, ["hips", "chest", "head", *[b + q for q in q_ for b in ("upper", "fore")], *[b + q for q in l_ for b in ("thigh", "shin", "meta", "foot")]])
    if holder(m) in ("R", "L") and not a.endswith("slice"): F = clear_head(M, F, most=14 if a.endswith("carrot") else 40)
    return unsink(M, F, q_) if a not in ("idle", "walk", "run") else F
def below(M, b0):
    """a bone and all that hangs on it, but not the sword"""
    out = [b0]
    for b in M.S.names():
        if M.S[b]["par"] in out and b != "sword" and not b.startswith(("link", "blood")): out.append(b)
    return out
def rest_blade(m):
    q = holder(m); return (0, SD.get(q, 1) * .30, -.10, -.9) if q != "J" else (0, .95, -.12, -.30)
def GRIPS(M, q):
    """the hand closed on the hilt; the left one is the right one in a mirror"""
    if M.phase < 4: return "fist"
    f, sp, th = M.hilt; return M.hilt if q == "R" else (list(f)[::-1], tuple(-z for z in list(sp)[::-1]), th)
def one_(fn):
    def g(i): return fn(i)
    return g
def act_(M, m, n, loop=False, body=(), chest=(), head=(), jaw=(), swings=None, blade=None, hold=None, feet=None, hz=1.7, z=.38, stand=None, extra=(), stiff=False, rev=None, **k):
    """one move of one state. Everything is added to the stance: body, chest, head: [(picture, change)]; swings: hand -> keys of Act; hold: hand -> [(from, to, in, out, f)]; feet: f(P, i)"""
    S = stand or stand_(m); e = n - 1; B, C_0, H0 = V(*S["body"]), V(*S["chest"]), V(*S["head"]); home = [(0, 0 * B), (e, 0 * B)]
    ks = lambda base, q: [(0, base)] + [(f, base + V(*v)) for f, v in q if 0 < f < e] + ([] if loop else [(e, base)]) if not (loop and q and q[0][0] == 0) else [(f, base + V(*v)) for f, v in q]
    bd = heavy(ks(B, body), n, loop, hz, z); ch = heavy(ks(C_0, chest), n, loop, hz * .85, z * .9); hd = heavy(ks(H0, head), n, loop, hz * .75, z * .75); jw = heavy(ks(V(S["jaw"]), [(f, (v,)) for f, v in jaw]), n, loop, hz * 1.3, .3)
    AR = {}
    for q in "RL":
        w = dict((swings or {}).get(q, {})); sd = SD[q]; "fingers" in w or M.phase == 4 and q == "R" and w.update(fingers=[(0, M.hilt)]); w.setdefault("swing", [(0, (30, -52, .8))]); w.setdefault("palm", [(0, (-.6 * sd, -.2, .5))]); w.setdefault("fingers", [(0, GRIPS(M, q) if q == holder(m) else "claw" if q in arms(m) else "limp")])
        if q in arms(m) and hold is None and q in S["hands"]: w["hold"] = [(-9, 999, 1, 0, lambda i, q=q: fist(M, q, m, S["hands"][q]))]; w["fingers"] = [(0, "fist" if q == holder(m) else "splay")] if "fingers" not in (swings or {}).get(q, {}) else w["fingers"]
        elif hold and q in hold: w["hold"] = hold[q]
        if q == holder(m) and M.phase == 4: w["fingers"] = [(0, GRIPS(M, q))]                        # what holds the sword does not let go of it for a gesture
        if w.get("hold"): w["hold"] = [(*z[:4], one_(z[4])) for z in w["hold"]]
        AR[q] = w
    A = Act(M, n, loop, soft=.8 if not stiff else 1.4, body=bd, chest=ch, head=hd, jaw=jw, R=AR["R"], L=AR["L"], breath=k.pop("breath", .7), look=k.pop("look", (0, 16, -80)), weightless=True, clavmax=34, **k); A.no_weight = True
    ft = S["feet"]
    def still(P, i):
        for q in "RL":
            if q in ft: M.leg(P, q, (ft[q][0], M.S["foot" + q]["head"][1], ft[q][1]), 0, -SD[q] * 14, -14)
            else: P.turn("thigh" + q, rx(20)); P.turn("shin" + q); P.turn("meta" + q); P.turn("foot" + q)
    def both(P, i):
        still(P, i); feet(P, i) if feet else None
    A.feet = both; bl = held_keys(blade or [(0, rest_blade(m))], n, loop); A.after.append(sword_to(M, m, spring(bl, 3.2 if rev is None else 5.0, .55, loop), rev)); A.after += list(extra); A.k["R"].pop("blade", None); A.run0 = A.run; A.run = lambda: grounded(M, A, loop); return A
_PT = {}
def under(M, F):
    """how deep head and trunk are in the floor, picture by picture"""
    if id(M) not in _PT:
        g = {"head": ("head",), "trunk": ("hips", "spine", "chest")}; _PT[id(M)] = {k: {b: np.array([c for q in M.B.quads if q.bone == b for c in (q.o, q.o + q.eu, q.o + q.ev, q.o + q.eu + q.ev)][::3]) for b in v} for k, v in g.items()}
    out = np.zeros((len(F), 2))
    for i, P in enumerate(F):
        T = P.bones()
        for j, k in enumerate(("head", "trunk")): out[i, j] = max(0, (1.0 if j == 0 else .6) - min(float(np.percentile(X @ T[b][0][1] + T[b][1][1], (16, 14)[j])) for b, X in _PT[id(M)][k].items() if len(X)))
    return out
def grounded(M, A, loop):
    """he lies ON the floor: what is under it is lifted out, the trunk by the hips, the head by back and neck"""
    from scipy.ndimage import maximum_filter1d
    for turn_ in range(3):
        F = A.run0(); d = under(M, F)
        if d.max() < 1.2: break
        md = "wrap" if loop else "nearest"; s = gaussian_filter1d(maximum_filter1d(d, 5, axis=0, mode=md), 2.0, axis=0, mode=md); s[:, 0] = np.maximum(0, s[:, 0] - s[:, 1]); up_ = np.array([v[3] > 15 for _, v in A.k["body"]]); s[:, 1] = np.where(up_, np.minimum(s[:, 1], 4), s[:, 1]); a = np.where(up_, 0, np.degrees(s[:, 0] / 34))
        A.k["body"] = [(i, v + V(0, s[i, 1] * .9, 0, a[i] * .45, 0, 0)) for i, v in A.k["body"]]; A.k["chest"] = [(i, v + V(a[i] * .45, 0, 0)) for i, v in A.k["chest"]]; A.k["head"] = [(i, v + V(min(a[i] * .9, 24), 0, 0)) for i, v in A.k["head"]]
    return F
def ended(M, A, name, tell=(0, 0), hits=(), **k): F = A.run() if not hasattr(A, "ran") else A.ran; return done(M, F, name, tell, hits, **k)
# ---- waiting
def idle_(m):
    def f(M):
        n = 84; a, l = arms(m), legs(m); s = 1 if len(a) == 2 else SD[a[0]] if a else -1; low = not l
        # he sinks, catches himself late, sinks again. Never at one beat. The head has given up and only remembers you now and then
        b = [(0, (0, 0, 0, 0, 0, 0)), (20, (1.4 * s, -2.2, 0, -5, 3, 4 * s)), (27, (1.0 * s, -3.0, 0, -7, 3, 5 * s)), (31, (-.6 * s, 1.0, .5, 4, -2, -2 * s)), (56, (-1.2 * s, -1.4, 0, -3, -3, -3 * s)), (62, (0, .6, 0, 2, 0, 0))]; c = [(0, (0, 0, 0)), (22, (-4, 3, 2)), (32, (6, -4, -4)), (58, (-3, -4, 0))]; hd = [(0, (0, 0, 0)), (14, (-22, 5, 14)), (28, (-34, 8, 22)), (33, (6, -4, -12)), (50, (2, 0, -6)), (57, (4, 3, 30)), (70, (0, 0, 4))]
        if low and not a: b = [(t, (v[0], max(0, v[1]) * .8, v[2], v[3] * .5, v[4] * 2, v[5] * 2.4)) for t, v in b]
        return ended(M, act_(M, m, n, True, body=b, chest=c, head=hd, jaw=[(0, 0), (30, 26), (40, 4), (58, 16)], hz=1.25, twitch=[(31, .9), (57, .7)]), "idle", loop=True)
    return f
# ---- going. on, off: when a limb stands, in shares of the turn; (x, z) where it comes down
def go_(m):
    a, l = arms(m), legs(m); na, nl = len(a), len(l); s = SD[a[0]] if na == 1 else 0; t = SD[l[0]] if nl == 1 else 0
    if nl == 2 and na == 1:                                                    # hand, one leg past it, the other dragged after: he hurries and nearly falls every time
        far = "R" if a[0] == "L" else "L"; near_ = a[0]; return dict(n=22, sp=62, hands={a[0]: (0, .42, 11 * s, -40, 13)}, feet={far: (.36, .78, 11 * SD[far], -20, 7), near_: (.60, 1.0, 8 * SD[near_], -14, 3)}, body=[(0, (0, -3, 0, -8, 9 * s, 8 * s)), (.16, (2 * s, -5, -2, -12, 2 * s, 12 * s)), (.36, (0, 4, 2, 6, -8 * s, 0)), (.60, (-3 * s, 1, 2, 9, -6 * s, -9 * s)), (.84, (-2 * s, 3, 0, 0, 2 * s, -4 * s))], chest=[(0, (-8, 9 * s, 6 * s)), (.4, (9, -8 * s, 0)), (.8, (-5, 0, -5 * s))], head=[(0, (0, 0, 0)), (.2, (-14, 0, 12)), (.5, (10, 0, -8))])
    if nl == 2: return dict(n=16, sp=78, hands={}, feet=dict(R=(0, .44, -7, -23, 11), L=(.5, .94, 7, -23, 11)), body=[(0, (-2.5, -2, -2, -4, -6, -5)), (.22, (-2.5, 3, 0, 2, 0, -4)), (.5, (2.5, -2, -2, -4, 6, 5)), (.72, (2.5, 3, 0, 2, 0, 4))], chest=[(0, (-3, 8, 0)), (.5, (-3, -8, 0))], head=[(0, (-6, 0, 5)), (.25, (4, 0, 0)), (.5, (-6, 0, -5)), (.75, (4, 0, 0))])          # nothing to catch himself with: he runs so as not to fall
    if nl == 1 and na == 2: return dict(n=24, sp=52, hands=dict(R=(0, .46, -15, -40, 13), L=(.07, .50, 15, -37, 12)), feet={l[0]: (.44, .96, 4 * t, -15, 9)}, body=[(0, (0, -3, 0, -9, -4 * t, 0)), (.18, (0, 1, -3, -3, 0, 3 * t)), (.42, (0, 7, -1, 12, 4 * t, 5 * t)), (.60, (2 * t, -2, 3, 6, 0, -7 * t)), (.85, (0, 0, 2, -6, -4 * t, -4 * t))], chest=[(0, (-9, 0, 0)), (.42, (13, 0, 0)), (.7, (2, 0, 0))], head=[(0, (6, 0, 0)), (.2, (-18, 0, 6)), (.5, (8, 0, -9))])          # a man on crutches who wants to kill you
    if nl == 1 and na == 1:
        same = a[0] == l[0]; return dict(n=26, sp=36, hands={a[0]: (0, .50, 12 * s, -40, 13)}, feet={l[0]: (.42, .98, 5 * t, -13, 8)}, body=[(0, (2 * s, -5, 0, -11, 11 * s, 10 * s)), (.22, (3 * s, -1, -4, -4, 0, 15 * s if same else 8 * s)), (.46, (0, 5, 0, 9, -11 * s, -4 * s)), (.66, (2 * t, -5, 3, 2, -4 * s, 13 * t if same else -10 * s)), (.9, (0, 0, 2, -5, 6 * s, 4 * s))], chest=[(0, (-10, 12 * s, 6 * s)), (.45, (9, -11 * s, -4 * s)), (.75, (0, 0, 0))], head=[(0, (0, 0, 0)), (.25, (-24, 6, 16)), (.55, (10, 0, -14)), (.8, (-6, 0, 22))])
    if nl == 1: return dict(n=20, sp=30, hands={}, feet={l[0]: (0, .56, 5 * t, -9, 9)}, body=[(0, (0, 0, 3, 3, 0, 0)), (.20, (0, 6, -2, 12, -5 * t, -7 * t)), (.50, (0, 3, -6, -3, 5 * t, 5 * t)), (.62, (0, -3, -4, -7, 7 * t, 12 * t)), (.80, (0, -2, 0, 0, 0, 4 * t))], chest=[(0, (4, 0, 0)), (.25, (14, 4 * t, 0)), (.62, (-9, -6 * t, 6 * t))], head=[(0, (6, 0, 0)), (.3, (12, 0, 10)), (.62, (-14, 0, -20)), (.75, (10, 0, 0))])          # one leg shoves, the face ploughs
    if na == 2: return dict(n=30, sp=33, hands=dict(R=(0, .56, -13, -45, 11), L=(.5, 1.06, 13, -45, 11)), feet={}, body=[(0, (-3, -1, 1, -7, -13, -7)), (.20, (-3, 2.5, -4, 3, -4, -9)), (.5, (3, -1, 1, -7, 13, 7)), (.70, (3, 2.5, -4, 3, 4, 9))], chest=[(0, (-6, -15, -5)), (.22, (6, 2, 0)), (.5, (-6, 15, 5)), (.72, (6, -2, 0))], head=[(0, (2, 0, 8)), (.22, (-10, 0, -6)), (.5, (2, 0, -8)), (.72, (-10, 0, 6))])          # hand over hand, and fast: that is what is wrong with it
    if na == 1: return dict(n=32, sp=21, hands={a[0]: (0, .58, 7 * s, -46, 14)}, feet={}, body=[(0, (2 * s, -1, 3, -7, 15 * s, 8 * s)), (.18, (2 * s, 3.5, -2, 5, 4 * s, 15 * s)), (.40, (0, 1.0, -8, 3, -9 * s, 4 * s)), (.62, (-1 * s, -1, -5, -5, -4 * s, -7 * s)), (.85, (0, 0, 0, -3, 7 * s, 0))], chest=[(0, (-11, 15 * s, 0)), (.3, (11, -4 * s, 7 * s)), (.62, (-4, -9 * s, 0))], head=[(0, (6, 0, 0)), (.22, (-20, 0, 12)), (.45, (8, 0, -10)), (.64, (-26, 0, 26)), (.8, (6, 0, 0))])
    return dict(n=26, sp=15, hands={}, feet={}, body=[(0, (0, 0, 4, 0, 5, 3)), (.22, (0, 6.5, 5, 15, -3, -8)), (.44, (0, 3, -3, 7, -7, -14)), (.56, (0, -.5, -7, -4, -3, 8)), (.80, (0, 0, -2, 0, 6, 15))], chest=[(0, (4, -5, 0)), (.24, (-31, 4, 6)), (.48, (13, 6, -6)), (.60, (7, 0, 9))], head=[(0, (4, 0, 0)), (.24, (-22, 0, 14)), (.42, (22, 0, -10)), (.56, (-26, 0, 24)), (.75, (12, 0, 0))])          # what is left is a worm with teeth: it bites the floor and pulls itself after
def gait_(m, slow=1.0):
    def f(M):
        G = go_(m); n = round(G["n"] * slow); sp = G["sp"] / slow ** 1.6; T = n / FPS; k = .82 + .18 / slow; lm = {}
        for q, (on, off, x, z, up) in G["hands"].items(): lm["hand" + q] = [(on * T, off * T, (x, 0, z * k), up)]
        for q, (on, off, x, z, up) in G["feet"].items(): lm["foot" + q] = [(on * T, off * T, (x, 1.9, z * k), up)]
        g = Glide(sp, T, **lm) if lm else None; hold = {}
        for q in G["hands"]:
            def paw(i, q=q):
                p, down, x, _ = g.foot("hand" + q, i / FPS); al0 = fist(M, q, m, (p[0], p[2]), lift=p[1]); tl = -20 + 44 * x if down else 24 - 44 * mj(x, .05, 1) + 40 * math.sin(math.pi * x ** .8) ** 2
                if q == holder(m): Q = ry(-SD[q] * 10) @ rx(-tl); al, bk = Q @ V(0, -1, 0), Q @ V(0, 0, -1); R = np.stack((np.cross(bk, al), al, bk), 1) @ M.hand0[q].T; return p + (0, .95 * HS * .75 + 1.4, 0) - R @ M.knuckle[q], al, bk
                Q = rx(-tl * .8) if not down or x > .6 else np.eye(3); return al0[0] + (0, 4 * (x - .6) if down and x > .6 else 2.0 * (not down), 0), Q @ al0[1], Q @ al0[2]
            hold[q] = [(-9, 999, 1, 0, paw)]
        def feet(P, i):
            for q in G["feet"]:
                p, down, x, _ = g.foot("foot" + q, i / FPS); drag_ = G["feet"][q][4] < 5; M.leg(P, q, p, 40 * mj(x, .45, 1) if down else 40 * (1 - mj(x, 0, .9)) + (24 if drag_ else 12) * math.sin(math.pi * x) ** 2, -SD[q] * (26 if drag_ else 12), -10 - 10 * x if down else -20 + 10 * mj(x))
        K = lambda q, w=1.0: [(a * n, tuple(w * z for z in v)) for a, v in G[q]]; w = 1.0 if slow == 1 else .72; sw = {}
        for q in arms(m):
            if q not in G["hands"]: sw[q] = dict(swing=[(0, (112, -34, .92)), (n * .5, (104, -40, .90))])
        bl = [(0, (0, .95, .10, -.30)), (n * .5, (0, .95, -.16, -.2))] if holder(m) == "J" else [(0, (0, SD[holder(m)] * .35, .10, .95)), (n * .5, (0, SD[holder(m)] * .5, -.05, .85))]          # the blade is dragged behind him
        A = act_(M, m, n, True, body=K("body", w), chest=K("chest", w), head=K("head", w), jaw=[(0, 4), (n * .3, 24), (n * .6, 8)], hold=hold, feet=feet, swings=sw, blade=bl, hz=2.3 * 24 / n + .5, z=.42, breath=.2, look=(0, 14, -110)); return ended(M, A, "run" if slow == 1 else "walk", loop=True, speed=sp)
    return f
# ---- the whole one, and the two before him: the same carcass with all four
W_ = {1: dict(body=(1.5, 5, 6, -26, -5, 4), chest=(-10, -4, 3), head=(2, 0, -14), hand=("R", -17, -30)), 2: dict(body=(1, 4.5, 6, -28, 4, -4), chest=(-10, 4, -3), head=(4, 0, -12), hand=("L", 15, -27)), 4: dict(body=(2, 4, 5, -27, 7, 5), chest=(-9, 5, 3), head=(-4, 0, -10), hand=("L", 16, -28))}
def whole_(M):
    w = W_[M.phase]; q, x, z = w["hand"]; hm = HOME(M); return dict(body=w["body"], chest=w["chest"], head=w["head"], jaw=9, hands={q: (x, z)}, feet={k: hm["feet" + k][0][2] for k in "RL"}, free="L" if q == "R" else "R")
def whole_arms(M, S, n, sway=0):
    q = S["free"]; hm = HOME(M)[q]; a, b, r = hm["swing"][0][1]; g = {"swing": [(0, (a + 4, b - 6, r + .04)), (n * .5, (a - 6, b - 10 - sway, r + .06))], "palm": hm["palm"], "fingers": hm["fingers"] if M.phase == 4 else [(0, "limp"), (n * .4, "claw"), (n * .6, "limp")]}; return {q: g}
def idle_dead(M):
    """the free hand holds him up. He sinks on it, it gives way, he catches himself; the head hangs and only now and then remembers"""
    n = 104; S = whole_(M); q = list(S["hands"])[0]; s = SD[q]; sh = 1.25 if M.phase == 2 else 1.0
    b = [(0, (0, 0, 0, 0, 0, 0)), (22, (1.6 * s, -2.6, 0, -6, 3 * s, 5 * s)), (34, (1.2 * s, -4.0, -1, -9, 4 * s, 7 * s)), (39, (-1.0 * s, 1.6, 1, 6, -3 * s, -3 * s)), (66, (-2.4 * s, -1.6, 0, -3, -5 * s, -5 * s)), (74, (-.6 * s, .8, 0, 3, 0, 0))]; c = [(0, (0, 0, 0)), (30, (-6, 4 * s, 3 * s)), (40, (8, -5 * s, -4 * s)), (68, (-4, -5 * s, 0))]; hd = [(0, (0, 0, 0)), (16, (-24, 8 * s, 16)), (35, (-40, 12 * s, 26)), (41, (10, -6 * s, -14)), (60, (4, 0, -8)), (67, (6, 4, 34)), (84, (0, 0, 2))]
    A = act_(M, 0, n, True, body=[(t, tuple(sh * z for z in v)) for t, v in b], chest=c, head=hd, jaw=[(0, 0), (34, 26), (44, 4), (70, 18)], stand=S, hz=1.15, twitch=[(38, .8), (66, .8), (71, -.5)], swings=whole_arms(M, S, n, 8), hold={q: [(-9, 999, 1, 0, lambda i: (lambda r: (r[0] + (0, 0, .8 * mj(i, 34, 38) * (1 - mj(i, 60, 80))), *r[1:]))(palm_down(M, q, *S["hands"][q], .35 * mj(i, 30, 38) * (1 - mj(i, 44, 60)))))]}, blade=[(0, (.35, .15, .30, -.9))]); return ended(M, A, "idle", loop=True)
def palm_down(M, q, x, z, claw=0.0, y=0.0): return flat(M, q, (x, 1.2 + y, z), SD[q] * -16, claw)
def drag(M):
    """the walk: one leg steps, the other is pulled after it on its instep, and the hand is put down at every step or he would fall on his face. Uneven on purpose"""
    ph = M.phase; S = whole_(M); q = list(S["hands"])[0]; s = SD[q]; bad = q; good = S["free"]; n, sp = {1: (40, 27), 2: (34, 31), 4: (32, 38)}[ph]; T = n / FPS; g = Glide(sp, T, **{"hand" + q: [(.02 * T, .52 * T, (S["hands"][q][0], 0, S["hands"][q][1] - sp * T * .10), 11)], "foot" + good: [(.38 * T, .98 * T, (SD[good] * 10, 1.9, -sp * T * .34), 8)], "foot" + bad: [(.74 * T, 1.30 * T, (SD[bad] * 13, 1.9, -sp * T * .18), 1.6)]})
    def paw(i): p, down, x, _ = g.foot("hand" + q, i / FPS); r = palm_down(M, q, p[0], p[2], .5 * mj(x, .7, 1) if down else .5 * (1 - x), p[1]); return r
    def feet(P, i):
        for k in "RL":
            p, down, x, _ = g.foot("foot" + k, i / FPS); d = k == bad; M.leg(P, k, p, (46 if d else 40) * mj(x, .45, 1) if down else (62 * (1 - mj(x, .55, 1)) if d else 40 * (1 - mj(x, 0, .9)) + 12 * math.sin(math.pi * x) ** 2), -SD[k] * (34 if d else 12), -10 - 10 * x if down else -20 + 10 * mj(x))
    f = lambda a: a * n; b = [(0, (1 * s, -3, -1, -8, 5 * s, 8 * s)), (f(.18), (2 * s, -4, -3, -9, 0, 11 * s)), (f(.40), (0, 3, 0, 4, -7 * s, 1 * s)), (f(.58), (-3 * s, 1, 2, 5, -5 * s, -8 * s)), (f(.78), (-2 * s, 3, 1, 1, 3 * s, -5 * s))]
    A = act_(M, 0, n, True, body=b, chest=[(0, (-6, 7 * s, 5 * s)), (f(.42), (8, -7 * s, -2 * s)), (f(.75), (-2, 2 * s, -5 * s))], head=[(0, (-4, 0, 0)), (f(.20), (-20, 6 * s, 14)), (f(.46), (12, 0, -8)), (f(.70), (-4, 0, 6))], jaw=[(0, 6), (f(.24), 26), (f(.6), 4)], stand=S, hold={q: [(-9, 999, 1, 0, paw)]}, feet=feet, swings=whole_arms(M, S, n, 10), blade=[(0, (.35, -.12, -.10, 1)) if False else (0, (.20, -.35, -.25, .9)), (f(.5), (.20, -.45, -.10, .85))], hz=2.0, z=.36, breath=.3, look=(0, 16, -110)); return ended(M, A, "walk", loop=True, speed=sp)
def skid(M):
    """he was running and must stop: hips down, one leg out in front, the hand claws a furrow, and what hangs from him goes on without him. The script lets him slide"""
    n = 26; S = whole_(M); e = n - 1; hold = {}; 
    for q in "RL":
        x, z = (SD[q] * 20, -24); own = S["hands"].get(q); hold[q] = [(-9, 13, 1, 9, lambda i, q=q, x=x, z=z: (palm_down(M, q, x, z - 5 + 9 * mj(i, 0, 14), .75) if not (M.phase == 4 and q == "R") else fist(M, q, 0, (x, z + 8 * mj(i, 0, 14)))))] + ([(20, 999, 7, 0, lambda i, q=q, p=own: palm_down(M, q, *p))] if own else [])
    def feet(P, i):
        w = 1 - mj(i, 13, e)
        for q in "RL": x, z = S["feet"][q]; k = -21 if q == "R" else 9; M.leg(P, q, (x + SD[q] * 5 * w, M.S["foot" + q]["head"][1] + 1.2 * math.sin(math.pi * min(1, i / 16)) * 0, z + k * w), 0 if q == "R" else 30 * w, -SD[q] * (14 + 22 * w), -14)
    A = act_(M, 0, n, body=[(1, (0, -11, 9, 18, 0, 0)), (6, (-3, -15, 12, 20, -24, -13)), (12, (-3, -14, 9, 9, -19, -11)), (18, (0, -3, 0, -7, 0, 0))], chest=[(4, (8, -10, 0)), (13, (-9, 6, 0))], head=[(3, (24, 0, 16)), (9, (-26, 8, -12)), (17, (4, 0, 4))], jaw=[(3, 34), (15, 8)], stand=S, hold=hold, feet=feet, swings=whole_arms(M, S, n), blade=[(0, (.2, -.5, -.1, .8)), (16, (.35, .15, .30, -.9))], hz=3.0, z=.45, breath=.2); A.k["lock"] = (1, 6); F = A.run(); return done(M, F, "skid", events=[dict(frame=1, what="skid")])
# ---- blows
def road(n, far, a, b): return np.array([-far * mj(i, a, b) for i in range(n)])
def base_hold(M, m, q, a, b, n):
    """a hand that leans, lets go for the blow (a..b) and finds the floor again"""
    p = stand_(m)["hands"].get(q); return None if p is None else [(-9, a, 1, 7, lambda i: fist(M, q, m, p)), (b, 999, 9, 0, lambda i: fist(M, q, m, p))]
def arm_blow(m, kind, q, name, late=0, quick=1.0):
    """kind: cut (round), chop (down), stab (out). q the arm; with the sword if it holds it. The trunk throws, the arm follows, and then the whole of him falls after it"""
    def f(M):
        S = stand_(m); sd = SD[q]; sw = q == holder(m); low = not legs(m); w0 = round((13 if sw else 11) / quick); c = w0 + late; e = c + 6; n = c + round((34 if kind != "stab" else 38) / quick); far = {"cut": 13, "chop": 16, "stab": 34}[kind] * (.7 if low else 1); T = road(n, far, c - 4, e + 2)
        lean = len(legs(m)) < 2; up = 0 if low else 3
        if kind == "cut":
            B = [(w0 - 1, (-3 * sd, up, 5, 8, -31 * sd, -8 * sd)), (c, (-3 * sd, up, 6, 9, -36 * sd, -9 * sd)), (e, (4 * sd, -3, -4, -16, 34 * sd, 10 * sd)), (e + 6, (5 * sd, -4, -4, -18, 40 * sd, 15 * sd))]; C = [(c, (5, -24 * sd, 0)), (e, (-9, 26 * sd, 0)), (e + 7, (-9, 30 * sd, 6 * sd))]; sg = [(0, None), (w0 - 1, (116, 4 if not low else 12, .96)), (c + 1, (118, 2 if not low else 10, .97)), (c + 3, (60, -14, 1.0)), (e, (-8, -20, 1.03)), (e + 4, (-54, -22, .95)), (e + 13, (-30, -44, .84))]; bl = [(w0, (.8, .5 * sd, .3, .4)), (c + 2, (.95, .2 * sd, 0, .1)), (e, (.95, -.3 * sd, 0, -.3)), (e + 5, (.8, -.6 * sd, 0, .2))]
        elif kind == "chop":
            B = [(w0 - 1, (0, up + 4, 7, 24, -6 * sd, -5 * sd)), (c, (0, up + 5, 8, 28, -6 * sd, -5 * sd)), (e, (0, -5, -5, -24, 5 * sd, 4 * sd)), (e + 8, (2 * sd, -5, -4, -22, 6 * sd, 9 * sd))]; C = [(c, (18, -8 * sd, 0)), (e, (-20, 8 * sd, 0)), (e + 8, (-14, 6 * sd, 0))]; sg = [(0, None), (w0 - 2, (22, 84, .96)), (c + 1, (16, 100, .97)), (c + 4, (4, 30, 1.02)), (e, (0, -30, 1.03)), (e + 9, (4, -36, .97))]; bl = [(w0, (.5, 0, .5, .6)), (c + 1, (.5, 0, .4, .7)), (e, (.95, 0, -.1, -.2)), (e + 9, (.95, 0, -.1, -.1))]
        else:
            B = [(w0 - 1, (-2 * sd, up - 2, 11, 6, -25 * sd, -5 * sd)), (c, (-2 * sd, up - 3, 12, 7, -28 * sd, -5 * sd)), (e, (0, -2, -9, -16, 17 * sd, 3 * sd)), (e + 9, (1 * sd, -5, -8, -22, 15 * sd, 9 * sd))]; C = [(c, (6, -19 * sd, 0)), (e, (-9, 20 * sd, 0)), (e + 8, (-12, 16 * sd, 0))]; sg = [(0, None), (w0, (98, -22, .52)), (c + 1, (92, -24, .50)), (c + 4, (12, -14, .96)), (e, (-6, -15, 1.04)), (e + 8, (-4, -26, 1.0)), (e + 16, (14, -40, .86))]; bl = [(w0, (.2, 0, 0, -1)), (e, (.6, 0, 0, -.8)), (e + 9, (.6, 0, 0, -.7))]
        hs = {z: base_hold(M, m, z, 1, n - 12, n) if z == q else [(-9, 999, 1, 0, lambda i, z=z: (lambda r: (r[0] + (0, 0, T[i]), *r[1:]))(fist(M, z, m, S["hands"][z], lift=5.0 * bump(np.array(float(i)), c, 3.0))))] for z in arms(m) if z in S["hands"]}
        sg = [(0, (30, -48, .84))] + sg[1:] + [(n - 1, (30, -48, .84))]; sws = {q: dict(swing=sg, fingers=[(0, "fist" if sw else "claw"), (c, "fist" if sw else "splay"), (e + 4, "fist" if sw else "hook"), (n - 1, "fist" if sw else "claw")])}
        for z in arms(m):
            if z != q and z not in hs: sws[z] = dict(swing=[(0, (34, -46, .84)), (c, (70, -22, .8)), (e, (96, -10, .92)), (n - 1, (34, -46, .84))])
        A = act_(M, m, n, body=B, chest=C, head=[(w0, (6, 0, 8 * sd)), (e, (-4, 0, -10 * sd)), (e + 9, (-26, 6, 18 * sd))], jaw=[(w0, 2), (e, 34), (e + 12, 14)], swings=sws, hold=hs, feet=stepping(M, m, T, c - 4, e + 2), blade=bl + [(n - 1, rest_blade(m))] if sw else None, hz=2.6, z=.42, breath=.3); A.shift = T; F = A.run()
        tip = "blade" if sw else q; pw = (9 if sw else 6) + (3 if kind == "chop" else 1 if kind == "stab" else 0); at_ = lambda i: F[i].at("sword", M.tip) if sw else hand_at(M, F[i], q); r = range(c + 1, min(n, e + 5)); fr = min(r, key=(lambda i: abs(at_(i)[0])) if kind == "cut" else (lambda i: at_(i)[1]) if kind == "chop" else (lambda i: at_(i)[2] - T[i])); return done(M, F, name, (2, c), [dict(hit(M, F, fr, tip, (8, 2, 4), pw), **({"thrust": True} if kind == "stab" else {}))], travel=T, open=(e + 5, n - 6))
    return f
def stepping(M, m, T, a, b):
    """the feet go with him when he throws himself forward: one after the other, the last one dragged"""
    S = stand_(m); l = legs(m)
    def f(P, i):
        for j, q in enumerate(l):
            a1, b1 = (a, b) if j == 0 else (b - 2, b + 7); w = mj(i, a1, b1); x, z = S["feet"][q]; M.leg(P, q, (x, M.S["foot" + q]["head"][1] + (6 if j == 0 else 1.5) * math.sin(math.pi * min(1, max(0, (i - a1) / (b1 - a1)))), z + T[-1] * w), 28 * math.sin(math.pi * w) if 0 < w < 1 else 0, -SD[q] * 14, -14)
    return f
def carried_hands(M, m, T, lift=None):
    S = stand_(m); return {z: [(-9, 999, 1, 0, lambda i, z=z: (lambda r: (r[0] + (0, 0, T[i]), *r[1:]))(fist(M, z, m, S["hands"][z], lift=lift(i) if lift else 0.0)))] for z in S["hands"]}
def bite_(m, name="bite", far=26, late=0, sword=False):
    """the head goes first and drags the rest of him after it. With the sword in his teeth it is a stroke, not a bite"""
    def f(M):
        w0 = 11; c = w0 + late; e = c + 5; n = c + 32; T = road(n, far, c - 3, e + 2); low = not legs(m); J = sword and holder(m) == "J"
        B = [(w0, (0, 1 if low else -2, 9, 11, 0, 0)), (c, (0, 1 if low else -3, 10, 13, 0, 0)), (e, (0, 3 if low else 1, -9, -11, 0, 0)), (e + 8, (0, -3 * (not low), -7, -15, 0, 6))]; C = [(c, (12, 0, 0)), (e, (-9, 0, 0)), (e + 8, (-9, 0, 0))]
        hd = [(w0, (16, 0, 14)), (c, (20, 0, 18)), (e, (-12, 0, -12)), (e + 3, (-14, 18, 10)), (e + 7, (-10, -18, -10)), (e + 13, (-24, 0, 14))] if not J else [(w0, (8, -48, 8)), (c, (8, -54, 10)), (c + 3, (0, 0, 0)), (e, (-6, 44, -8)), (e + 7, (-12, 52, -16)), (e + 15, (-16, 20, 0))]
        A = act_(M, m, n, body=B, chest=C, head=hd, jaw=[(w0, 34), (c, 40), (e - 1, 40), (e + 1, 0), (e + 12, 10)] if not J else [(w0, 2)], hold=carried_hands(M, m, T, lambda i: 6 * bump(np.array(float(i)), c + 1, 2.5)), feet=stepping(M, m, T, c - 3, e + 2), hz=2.9, z=.40, breath=.3, blade=[(0, rest_blade(m)), (c, (0, .97, .1, -.1)), (e, (0, .95, 0, -.4)), (n - 1, rest_blade(m))] if J else None, look=(0, 14, -120)); A.shift = T; F = A.run()
        y = (lambda i: F[i].at("sword", M.tip)) if J else (lambda i: F[i].at("head", h(0, -7, -14))); fr = min(range(c + 1, e + 4), key=lambda i: abs(y(i)[0]) if J else y(i)[2] - T[i]); return done(M, F, name, (2, c), [hit(M, F, fr, "blade" if J else "jaw", (4, 3, 4), 10 if J else 9, at=y(fr))], travel=T, open=(e + 5, n - 6))
    return f
def leap_(m, name="leap", far=62, high=20, tool=None):
    """whatever limb is left throws him. He does not land, he is dropped"""
    def f(M):
        up = 15; t0, t1 = up, up + 15; n = t1 + 32; a, l = arms(m), legs(m); T = road(n, far, t0 - 1, t1 + 1); T = np.array([-far * min(1, max(0, (i - t0) / (t1 - t0))) for i in range(n)]); T = np.array([T[i] - 9 * mj(i, t1, t1 + 9) for i in range(n)]); y = np.array([high * 4 * u * (1 - u) if 0 < (u := (i - t0) / (t1 - t0)) < 1 else 0. for i in range(n)]); low = not l
        S = stand_(m); B0 = S["body"][1]; floor_ = -21 - B0                      # how far he can still fall
        crouch = max(floor_, -7) if not low else -.5; crash = max(floor_, -13)
        B = [(up - 5, (0, crouch, 8, 8, 0, 0)), (up - 1, (0, crouch, 9, 9, 0, 0)), (up + 3, (0, 3, -2, 5, 0, 4)), (t1 - 3, (0, 0, -3, -13, 6, -7)), (t1 + 1, (0, crash, -4, -21, 9, 6)), (t1 + 10, (0, crash, -2, -17, 9, 15)), (t1 + 20, (0, crash * .5, 0, -6, 0, 5))]
        def feet(P, i):
            for q in l:
                x, z = S["feet"][q]; u = (i - t0) / (t1 - t0); y0 = M.S["foot" + q]["head"][1]
                if u <= 0: M.leg(P, q, (x, y0, z), 26 * mj(i, t0 - 4, t0), -SD[q] * 14, -14)
                elif u < 1: M.leg(P, q, (x, y0 + y[i] + 5 * math.sin(math.pi * u), z + T[i] + 17 * math.sin(math.pi * u * .9)), 60 * (1 - u) + 16, -SD[q] * 14, -20)
                else: M.leg(P, q, (x + SD[q] * 5, y0, z + T[t1] - 4 + (T[i] - T[t1])), 0, -SD[q] * 34, -14)
        def hand(q):
            x, z = S["hands"].get(q, (SD[q] * 19, -22)); return [(-9, t0, 1, 5, lambda i: fist(M, q, m, (x, z))), (t1 - 1, 999, 7, 0, lambda i: (lambda r: (r[0] + (0, 0, T[i]), *r[1:]))(fist(M, q, m, (x * 1.15, z - 5))))]
        q = tool if tool in a else None; hold = {z: hand(z) for z in a if z in S["hands"] and z != q}; sw = {z: dict(swing=[(0, (34, -48, .84)), (t0 + 4, (60, 60, .92)), (t1 - 2, (24, 60, .97)), (t1 + 1, (8, -26, 1.0)), (n - 1, (34, -48, .84))], fingers=[(0, "fist" if z == holder(m) else "claw"), (t0 + 6, "fist" if z == holder(m) else "splay")]) for z in a}
        if q in S["hands"]: hold[q] = [(-9, t0 - 4, 1, 6, lambda i: fist(M, q, m, S["hands"][q])), (n - 10, 999, 9, 0, lambda i: (lambda r: (r[0] + (0, 0, T[i]), *r[1:]))(fist(M, q, m, S["hands"][q])))]
        A = act_(M, m, n, body=B, chest=[(up, (12, 0, 0)), (t1 - 3, (12, 0, 0)), (t1 + 1, (-15, 0, 0)), (t1 + 10, (-8, 0, 0))], head=[(up - 2, (10, 0, 6)), (t0 + 6, (6, 0, -10)), (t1 + 2, (-22, 0, 16)), (t1 + 11, (-30, 9, 26)), (t1 + 20, (0, 0, 0))], jaw=[(up, 3), (t1 - 4, 38), (t1 + 2, 6), (t1 + 10, 24)], hold=hold, swings=sw, feet=feet, hz=2.6, z=.40, breath=.2, blade=[(0, rest_blade(m)), (t1 - 5, (.6, 0, .6, .5) if holder(m) != "J" else (0, .9, 0, -.5)), (t1 + 1, (.95, 0, -.1, -.3) if holder(m) != "J" else (0, .9, 0, -.5)), (n - 1, rest_blade(m))], look=(0, 12, -150)); A.shift = T; A.lift_ = y
        c0 = A.curve; A.curve = lambda key, late=0.0, soft=None, src=None: c0(key, late, soft, src) + (np.outer(y, (0, 1, 0, 0, 0, 0)) if key == "body" and src is None else 0); F = A.run(); tip = "blade" if holder(m) != "J" and (q or not S["hands"]) else "trunk"
        at0 = ground(F[t1]) + V(0, 1, -14); return done(M, F, name, (2, up), [hit(M, F, t1 + 1, tip, (5, 2, 5), 12, at=at0)], travel=T, open=(t1 + 6, n - 7), events=[dict(frame=t1 + 1, what="crash")])
    return f
def thrash_(m, name="thrash", beats=4):
    """nobody aims this. The trunk whips, and what still hangs from it hits what is there"""
    def f(M):
        p = 9; w0 = 9; n = w0 + p * beats + 24; a = arms(m); S = stand_(m); low = not legs(m); B, C, H_, J, hits = [], [], [], [], []; sw = {q: dict(swing=[(0, (34, -46, .84)), (w0, (110, 4, .95))], fingers=[(0, "fist" if q == holder(m) else "splay")]) for q in a}; bl = [(0, rest_blade(m))]; T = road(n, 26, w0, w0 + p * beats)
        for b in range(beats):
            s = 1 if b % 2 else -1; f0 = w0 + b * p; B += [(f0 + 3, (4 * s, 3 if b % 2 else -1, -3, -5, 27 * s, 17 * s))]; C += [(f0 + 3, (-5, 24 * s, 9 * s))]; H_ += [(f0 + 4, (-6, (46 if not a else 24) * s, 20 * s))]; J += [(f0 + 1, 8), (f0 + 5, 40)]
            for q in a: sd = SD[q]; sw[q]["swing"] += [(f0 + 4, (-40, -20, 1.0) if s == sd else (106, 0, .98))]
            bl += [(f0 + 4, (.9, s * .5, 0, -.2) if a else (0, .95, 0, -.3))]
        B.append((n - 14, (0, max(-5, -21 - S["body"][1]), 0, -10, 0, 12))); hs = carried_hands(M, m, T); keep = {q: [(-9, w0 - 5, 1, 6, hs[q][0][4]), (n - 11, 999, 10, 0, hs[q][0][4])] for q in hs} if (legs(m) or not a) else {q: v for q, v in hs.items() if q != holder(m) and len(a) == 2}
        for q in hs: keep.setdefault(q, [(-9, w0 - 5, 1, 6, hs[q][0][4]), (n - 11, 999, 10, 0, hs[q][0][4])])
        [v["swing"].append((n - 1, (34, -46, .84))) for v in sw.values()]; A = act_(M, m, n, body=B, chest=C, head=H_ + [(n - 14, (-30, 6, 20))], jaw=J, swings=sw, hold=keep, feet=stepping(M, m, T, w0, w0 + p * beats), blade=bl + [(n - 1, rest_blade(m))], hz=3.0, z=.36, breath=.2); A.shift = T; F = A.run(); tip = "blade"
        for b in range(beats): f1 = min(range(w0 + b * p, w0 + b * p + 8), key=lambda i: abs((F[i].at("sword", M.tip) - F[i].H["hips"])[0])); hits.append(hit(M, F, f1, "blade" if b % 2 == 0 or not a else a[-1] if a[-1] != holder(m) else "jaw", (7, 3, 6), 6, at=F[f1].at("sword", M.tip)))
        return done(M, F, name, (1, w0), hits, travel=T, open=(n - 20, n - 6))
    return f
def spin_(m, name="spin"):
    """for who stands at his back: he throws himself round. `round` in the script turns him, the body only leans into it and the blade trails out"""
    def f(M):
        n = 44; w0, e = 9, 21; a = arms(m); S = stand_(m); sd = SD.get(holder(m), 1); low = not legs(m)
        B = [(w0, (-3 * sd, 0 if low else -2, 3, 5, -26 * sd, -8 * sd)), (e - 6, (-4 * sd, 1, -2, -6, -24 * sd, -17 * sd)), (e, (4 * sd, 0 if low else -4, -3, -14, 26 * sd, 12 * sd)), (e + 8, (3 * sd, 0 if low else -4, 0, -10, 24 * sd, 14 * sd))]; q = holder(m); hs = carried_hands(M, m, np.zeros(n)); sw = {}
        if q in a: hs[q] = [(-9, 4, 1, 5, hs[q][0][4]), (n - 9, 999, 9, 0, hs[q][0][4])] if q in hs else []; sw[q] = dict(swing=[(0, (34, -46, .84)), (w0, (122, -4, .95)), (e - 5, (84, -10, 1.0)), (e, (2, -18, 1.03)), (e + 6, (-46, -20, .95)), (n - 1, (34, -46, .84))], fingers=[(0, "fist")])
        hs = {k: v for k, v in hs.items() if v}; A = act_(M, m, n, body=B, chest=[(w0, (0, -20 * sd, 0)), (e, (-6, 24 * sd, 8 * sd)), (e + 8, (-4, 22 * sd, 0))], head=[(w0, (4, -56 * sd, 8)), (e - 4, (4, -50 * sd, 10)), (e, (0, 20 * sd, 0)), (e + 5, (-4, 56 * sd, 14)), (e + 14, (-10, 14 * sd, 0))], jaw=[(w0, 4), (e, 36)], hold=hs, swings=sw, blade=[(0, rest_blade(m)), (w0, (.9, .4 * sd, .1, .2) if q != "J" else (0, .97, 0, -.2)), (e, (.97, 0, 0, -.2) if q != "J" else (0, .9, 0, -.45)), (n - 1, rest_blade(m))], hz=2.8, z=.38, breath=.2); F = A.run(); return done(M, F, name, (1, w0), (lambda fr: [hit(M, F, fr, "blade", (8, 3, 8), 8, at=F[fr].at("sword", M.tip))])(min(range(e - 6, e + 6), key=lambda i: abs(F[i].at("sword", M.tip)[0]))), behind=True, open=(e + 6, n - 6))
    return f
def roll_(m, name="roll", far=58):
    """he lies down on you and keeps going: one whole turn about his own length"""
    def f(M):
        n = 60; a0, a1 = 12, 36; s = 1 if not m & D_ else -1; T = road(n, far, a0, a1 + 2); S = stand_(m); B0 = V(*S["body"])
        A = act_(M, m, n, body=[(8, (0, 1, 5, 6, -20 * s, -10 * s)), (a0, (0, 1, 5, 6, -26 * s, -14 * s)), (a1 + 4, (0, -2, 0, -4, 0, 12 * s))], chest=[(a0, (8, 0, 0)), (22, (-2, 0, 0)), (a1, (-6, 0, 0))], head=[(a0, (6, 0, 0)), (24, (20, 0, 0)), (a1 + 6, (-24, 0, 20))], jaw=[(a0, 2), (24, 34), (a1 + 6, 12)], hold={}, swings={q: dict(swing=[(0, (34, -46, .84)), (16, (24, -60, .5)), (a1, (24, -60, .5)), (n - 1, (34, -46, .84))]) for q in arms(m)}, feet=lambda P, i: [(P.limb(("thigh" + q, "shin" + q), P.at("hips", M.S["thigh" + q]["head"]) + P.R["hips"] @ V(SD[q] * 3, -20, -4), P.R["hips"] @ V(0, 0, -1)), P.turn("meta" + q), P.turn("foot" + q)) for q in legs(m)] if a0 - 4 < i < a1 + 6 else None, hz=2.4, breath=.2); A.shift = T; F = A.run()
        for i, P in enumerate(F):                                               # the turn itself: all of him about the line of his trunk, laid across the way
            w = mj(i, a0, a1); side = mj(i, 8, a0 + 6) * (1 - mj(i, a1, n - 6)); c = P.H["hips"] * .45 + P.at("chest", M.S["chest"]["tail"]) * .55; Ry = ry(80 * s * side); Rx = rx(-360 * w); R = Rx @ Ry; c2 = V(c[0], max(c[1], 12.5 * side + c[1] * (1 - side)), c[2]); P.H = {k: R @ (v - c) + c2 for k, v in P.H.items()}; P.R = {k: R @ v for k, v in P.R.items()}
            lo = min(min(P.H[b][1] for b in ("hips", "chest", "head", "neck1")) - 7.5, 0); P.H = {k: v - (0, lo, 0) for k, v in P.H.items()} if side > .3 else P.H
        return done(M, F, name, (2, a0), [hit(M, F, 18, "trunk", (6, 3, 4), 9, at=ground(F[18]) + V(0, 3, 0)), hit(M, F, 30, "trunk", (6, 3, 4), 9, at=ground(F[30]) + V(0, 3, 0))], travel=T, open=(a1 + 6, n - 6))
    return f
# ---- the moment it comes off
def hurt_(m):
    """thrown over to the side where nothing is any more, down, and up again as something else"""
    def f(M):
        n = 50; a, l = arms(m), legs(m); S = stand_(m); s = (1 if m & B_ else -1) if m & 3 else (1 if m & D_ else -1); room = -21.5 - S["body"][1]; q = holder(m)
        A = act_(M, m, n, body=[(1, (0, 5, 6, 26, 0, -8 * s)), (6, (5 * s, 3, 5, 14, 14 * s, -20 * s)), (14, (6 * s, max(room, -13), 0, -10, 20 * s, -26 * s)), (26, (4 * s, max(room, -11), 0, -12, 10 * s, -16 * s)), (36, (0, 1, 2, 5, 0, 5 * s))], chest=[(2, (24, 0, 0)), (14, (-14, 12 * s, -9 * s)), (28, (-10, 0, 0)), (36, (8, 0, 0))], head=[(3, (26, 10 * s, 20)), (15, (-34, 24 * s, -34 * s)), (27, (-38, 12 * s, -22)), (35, (12, 0, 8)), (42, (-4, 0, -8))], jaw=[(2, 42), (16, 18), (34, 40), (44, 6)], hold=None, hz=2.2, z=.34, breath=.3, blade=[(0, (0, .4, .9, .1)), (14, (0, .7, .1, -.4)), (n - 1, rest_blade(m))]); A.k["lock"] = (2, 14); F = A.run()
        if m & 3 and not (m & 3 == B_):                                         # the sword was in the hand that is gone: it hangs in the air for a moment and is snatched out of it
            K = Blade(M); up = np.array([(27 + 16 * math.sin(math.pi * min(1, i / 17)), i) for i in range(n)])
            for i in range(20): P = F[i]; w = mj(i, 11, 19); tgt = (P.R["sword"].copy(), P.H["sword"].copy()); fly = K.from_grip(V(-13 + 9 * i / 17, up[i][0], -19), (math.cos(i * .55), math.sin(i * .55), -.3), (0, .4, 1)); P.R["sword"], P.H["sword"] = CH_.mix(fly, tgt, w)
            M.finish(F, False)
        return done(M, F, "stagger", open=(8, n - 8), events=[dict(frame=3, what="torn"), dict(frame=14, what="lands")])
    return f
import chains as CH_
# ---- the end: one for each
def die_(m):
    """what kills him is always the same; what he still tries with what he has left is not. The last picture lies still: there the darkness goes out, the eye opens and the bolt comes"""
    def f(M):
        a, l = arms(m), legs(m); na, nl = len(a), len(l); S = stand_(m) if m else dict(body=(0, 7, 5, -3, 0, 0), chest=(-2, 0, 0), head=(0, 0, 0), jaw=3, hands={}, feet=dict(R=(-11, 4), L=(11, -4))); n = 120; e = n - 1; room = -22 - S["body"][1]; s = SD[a[0]] if na == 1 else SD[l[0]] if nl == 1 else 1; H0 = V(*S["head"]); g = lambda *v: tuple(V(*v)); nod0 = S["body"][3]; face = -96 - nod0; back = 78 - nod0; hold = {}; sw = {}; K0 = S["hands"]; grab_ = lambda q, x, z, t0, t1: (lambda i: (lambda r: r)(fist(M, q, m, (x, z - 0), lift=0)))
        def plant(q, x, z, a0, a1=999, fi=8, fo=6): hold.setdefault(q, []).append((a0, a1, fi, fo, lambda i, q=q, x=x, z=z: fist(M, q, m, (x, z))))
        for q in K0: plant(q, *K0[q], -9, 14)
        fold = nl and [(14, 40)]; tw = []
        if nl == 2 and na == 2:   # knees, the sword as a prop, both hands on it, and the head goes last
            B = [(14, g(0, 2, 5, 13, 0, 4)), (26, g(0, -13, 3, -9, 0, 0)), (44, g(0, -12, 3, -3, 4, 3)), (62, g(0, -13, 1, -20, -3, -3)), (82, g(0, -15, 0, -32, 0, 5)), (96, g(3, -28, -4, -80, 6, 16)), (108, g(4, -28, -4, -82, 8, 24))]; C = [(14, (14, 0, 0)), (28, (-10, 0, 0)), (62, (-14, 0, 0)), (100, (-24, 0, 0))]; Hd = [(12, (24, 0, 10)), (30, (-22, 0, -12)), (50, (14, 0, 8)), (82, (-34, 6, 16)), (100, (-26, 14, 44))]; sw = dict(R=dict(swing=[(0, (34, -50, .86)), (30, (8, -30, .74)), (90, (6, -34, .74)), (e, (14, -52, .9))]), L=dict(swing=[(0, (34, -46, .84)), (32, (2, -34, .74)), (80, (4, -36, .74)), (92, (40, -60, .95)), (e, (46, -64, .97))])); bl = [(0, (0, -.3, -.1, -.9)), (26, (0, .05, -1, -.12)), (92, (0, .05, -1, -.12)), (104, (0, -.7, -.6, -.4))]
        elif nl == 2 and na == 1:  # he walks on, two steps, looks at where the arm was, and the legs do not hear him any more
            B = [(12, g(-3 * s, 3, 4, 16, -20 * s, -9 * s)), (30, g(-3 * s, 2, 4, 12, -26 * s, -9 * s)), (42, g(4 * s, -15, 1, -18, 12 * s, 10 * s)), (62, g(4 * s, -14, 0, -20, 14 * s, 12 * s)), (76, g(-6 * s, max(room, -21), 0, face * .8, -6 * s, -34 * s)), (92, g(-7 * s, max(room, -21), 0, face * .8, -8 * s, -42 * s))]; C = [(14, (10, -16 * s, 0)), (44, (-10, 6 * s, 0)), (78, (4, -8 * s, -10 * s))]; Hd = [(12, (0, -30 * s, 0)), (28, (-20, -64 * s, 0)), (44, (12, 0, 0)), (62, (-20, 0, 14 * s)), (80, (-24, -20 * s, -50 * s))]; plant(a[0], 13 * s, -25, 42, 70); sw = {a[0]: dict(swing=[(0, (30, -52, .8)), (22, (40, -30, .7)), (84, (74, -40, .95)), (e, (80, -44, .97))])}; bl = [(0, rest_blade(m)), (70, (.5, .4 * s, -.2, -.8)), (90, (.7, .5 * s, -.2, -.4))]
        elif nl == 2:              # runs, as if that could still help, and falls over the blade in his own mouth
            B = [(8, g(-3, 0, -4, -5, 8, 6)), (16, g(3, 2, -6, -2, -8, -6)), (24, g(-3, 0, -8, -6, 8, 7)), (32, g(2, 3, -10, 4, -6, -6)), (42, g(0, max(room, -16), -14, face * .85, 0, 0)), (54, g(0, max(room, -21.5), -13, face, 4, 9)), (72, g(0, max(room, -19), -12, face * .85, 4, 5)), (82, g(0, max(room, -21.5), -12, face, 5, 11))]; C = [(32, (12, 0, 0)), (42, (-12, 0, 0)), (72, (14, 0, 0)), (84, (2, 0, 5))]; Hd = [(8, (-6, 10, 8)), (24, (-6, 10, 8)), (34, (14, 0, 0)), (42, (-34, 0, 0)), (56, (-8, 14, 34)), (70, (16, 6, 20)), (84, (-10, 18, 42))]; bl = [(0, rest_blade(m)), (42, (0, .8, .3, -.6)), (54, (0, .6, .7, -.3))]
        elif nl == 1 and na == 2:  # sits down like somebody who is tired, on the leg that is there; pulls at the floor; lies back
            B = [(16, g(0, -6, 6, 20, 0, 6 * s)), (32, g(-4 * s, max(room, -19), 7, 40, 6 * s, -11 * s)), (56, g(-4 * s, max(room, -19), 6, 30, 6 * s, -12 * s)), (74, g(-3 * s, max(room, -19), 6, 48, 6 * s, -7 * s)), (90, g(-3 * s, max(room, -21), 8, back, 9 * s, -5 * s))]; C = [(30, (6, 0, 0)), (56, (-18, 0, 0)), (78, (8, 0, 0)), (92, (14, 0, 0))]; Hd = [(16, (18, 0, 0)), (34, (-26, -20 * s, 0)), (56, (-40, -34 * s, -10)), (76, (12, 0, 0)), (93, (54, 14, 24))]; sw = {q: dict(swing=[(0, (34, -46, .84)), (30, (54, -50, .85)), (56, (10, -40, .85)), (78, (80, 10, .92)), (94, (100, 4, .97))]) for q in "RL"}; bl = [(0, rest_blade(m)), (90, (.8, SD[holder(m)] * .6, 0, .3))]
        elif nl == 1 and na == 1:  # one side of him is still fighting the other
            B = [(10, g(6 * s, 3, 0, 6, 28 * s, 20 * s)), (22, g(-5 * s, -3, 0, -6, -24 * s, -20 * s)), (34, g(6 * s, 0, 0, 0, 28 * s, 20 * s)), (46, g(-7 * s, max(room, -13), 0, -22, -22 * s, -44 * s)), (64, g(-6 * s, max(room, -10), 0, -14, -16 * s, -34 * s)), (76, g(-8 * s, max(room, -13), 0, -22, -20 * s, -58 * s))]; C = [(10, (6, 14 * s, 8 * s)), (22, (-6, -14 * s, -8 * s)), (34, (6, 12 * s, 6 * s)), (48, (-10, -10 * s, -10 * s))]; Hd = [(10, (8, 30 * s, 20)), (22, (0, -36 * s, -24)), (34, (10, 30 * s, 20)), (50, (-16, 0, -50 * s)), (64, (12, 10, -30 * s)), (78, (-20, 0, -64 * s))]; plant(a[0], 12 * s, -28, 30, 46); sw = {a[0]: dict(swing=[(0, (30, -52, .8)), (20, (70, 0, .9)), (60, (10, 20, .95)), (80, (24, -8, .95)), (e, (26, -14, .97))])}; bl = [(0, rest_blade(m)), (80, (.9, 0, -.2, -.3))]
        elif nl == 1:              # the leg goes on kicking when nobody is there any more
            B = [(8, g(0, 7, -4, 12, 0, 8 * s)), (16, g(0, max(room, -9), -5, 0, 6 * s, 16 * s)), (26, g(0, 5, -7, 10, 0, 8 * s)), (34, g(0, max(room, -11), -8, 0, 8 * s, 24 * s)), (52, g(0, max(room, -11), -8, 0, 9 * s, 40 * s)), (70, g(0, max(room, -11), -8, 0, 11 * s, 58 * s))]; C = [(8, (12, 0, 0)), (17, (-4, 0, 0)), (26, (12, 0, 0)), (36, (0, 6 * s, 8 * s))]; Hd = [(8, (12, 0, 0)), (17, (-20, 0, 20)), (26, (10, 0, 0)), (38, (-16, 0, 44 * s)), (56, (0, 12, 34 * s)), (74, (-10, 6, 60 * s))]; bl = [(0, rest_blade(m)), (60, (0, .7, .5, -.4))]; tw = [(44, 1), (52, .8), (63, .9), (74, .5), (88, .35)]
        elif na == 2:              # drags himself towards you, one hand, the other hand, and the third time the hand does not come down
            B = [(12, g(-3, 2, -7, 5, -12, -8)), (24, g(3, 1, -13, 3, 12, 8)), (38, g(-3, 3, -20, 6, -12, -8)), (50, g(0, max(room, -.5), -23, face * .8, -4, 6)), (68, g(0, 1, -23, face * .5, -4, 4)), (80, g(0, max(room, -.5), -23, face * .85, -6, 9))]; C = [(12, (6, -10, 0)), (24, (6, 10, 0)), (38, (8, -10, 0)), (52, (0, 0, 0)), (68, (18, 0, 0)), (82, (2, 0, 6))]; Hd = [(12, (4, 0, 0)), (38, (10, 0, 0)), (52, (-26, 0, 20)), (68, (18, 0, 6)), (84, (-16, 16, 44))]; hold.clear(); plant("R", -17, -28, -9, 10, 1); plant("L", 17, -26, -9, 2, 1); plant("L", 13, -46, 10, 26, 7); plant("R", -13, -53, 22, 40, 9); plant("L", 14, -58, 36, 999, 8); sw = dict(R=dict(swing=[(0, (30, -46, .8)), (54, (12, 26, .9)), (70, (8, 34, .97)), (84, (20, -20, .95)), (e, (22, -24, .97))], fingers=[(0, "fist"), (80, "fist"), (92, "limp")])); bl = [(0, rest_blade(m)), (70, (.6, 0, .3, -.7)), (86, (.8, -.3, 0, -.5))]
        elif na == 1:              # one arm holds all of him up, higher than before; it shakes; it folds
            B = [(16, g(0, 2, 0, 20, 4 * s, 8 * s)), (40, g(0, 3, -1, 32, 0, 3 * s)), (48, g(1, 2.4, -1, 30, 2, 5 * s)), (56, g(-1, 3, -1, 31, -2, 2 * s)), (66, g(-3 * s, max(room, -.5), -3, face * .8, -14 * s, -34 * s)), (84, g(-4 * s, max(room, -.5), -3, face * .8, -18 * s, -52 * s))]; C = [(40, (14, 0, 0)), (66, (-4, -8 * s, -9 * s))]; Hd = [(16, (6, 0, 0)), (44, (30, 0, 6)), (56, (26, 6, -6)), (68, (-24, 0, -30 * s)), (86, (-14, 12, -58 * s))]; hold.clear(); plant(a[0], 9 * s, -20, -9, 62, 1, 7); sw = {a[0]: dict(swing=[(0, (20, -60, .9)), (74, (60, 0, .9)), (e, (66, -8, .95))])}; bl = [(0, rest_blade(m)), (80, (.9, 0, -.1, -.4))]; tw = [(45, .8), (51, .9), (57, 1)]
        else:                      # nothing left to die with. He bites once more, holds, and it goes out of him from the back forward
            B = [(14, g(0, 7, 4, 22, 0, 0)), (22, g(0, 0, -8, -2, 0, 8)), (40, g(0, 3, -7, 6, 10, 18)), (48, g(0, 0, -8, 0, -8, -16)), (60, g(0, 2, -7, 4, 6, 14)), (74, g(0, max(room, -.8), -7, -2, 4, 28)), (90, g(0, max(room, -.8), -7, -2, 4, 34))]; C = [(14, (-30, 0, 0)), (22, (14, 0, 0)), (40, (-12, 8, 0)), (60, (-8, 0, 0)), (76, (0, 0, 8))]; Hd = [(14, (34, 0, 0)), (22, (-22, 0, 12)), (40, (-16, 34, 30)), (48, (-16, -34, -30)), (60, (-14, 24, 24)), (78, (-12, 8, 52))]; bl = [(0, rest_blade(m)), (30, (0, .9, .2, -.2)), (70, (0, .8, .5, -.3))]
        def feet(P, i):
            for q in l:
                x, z = S["feet"][q]; sd = SD[q]; w = mj(i, 14, 40); hip = P.at("hips", M.S["thigh" + q]["head"]); y0 = M.S["foot" + q]["head"][1]
                if nl == 1 and na == 0: k_ = sum(bump(np.array(float(i)), t, 2.0) * a_ for t, a_ in tw); M.leg(P, q, (x + 4 * sd * w, y0 + 7 * k_, z + 9 * w - 15 * k_), 40 * w * (1 - k_), -sd * 14, -14)
                elif hip[1] > 17: M.leg(P, q, (x, y0, z), 0, -sd * 14, -14)
                else: M.leg(P, q, (x + 5 * sd * w, y0, z + (13 if nod0 + 60 > -40 and nl == 2 else -9) * w), 44 * w, -sd * (14 + 26 * w), -14)
        if not m: hold = {}
        A = act_(M, m, n, body=B + [(e, B[-1][1])], chest=C, head=Hd, jaw=[(12, 26), (30, 10), (60, 22), (100, 34)], hold=hold, swings=sw, feet=feet, stand=S, blade=bl + [(e, bl[-1][1])], hz=1.7, z=.40, breath=.5, twitch=tw, look=(0, 14, -90)); q_ = lambda keys, base, hz: (lambda T: [(i, v) for i, v in enumerate(spring(T, hz, .42))])(held_keys([(0, base)] + [(f_, V(*base) + V(*v)) for f_, v in keys], n))
        A.k["body"], A.k["chest"], A.k["head"] = q_(B, S["body"], 1.7), q_(C, S["chest"], 1.5), q_(Hd, S["head"], 1.3); A.k["lock"] = (4, 1); br = np.array([1 - mj(i, 60, 96) for i in range(n)]); A.k["breath"] = 0.0; F = A.run(); return done(M, F, "death", events=[dict(frame=26, what="lands"), dict(frame=60, what="breath"), dict(frame=88, what="lands")])
    return f
def MOVES(m):
    """each state fights with what it has; no two lists are the same"""
    if not m: return dict(death=die_(0))
    a, l = arms(m), legs(m); na, nl = len(a), len(l); q = holder(m); o = [z for z in a if z != q]; d = dict(idle=idle_(m), walk=gait_(m, 1.45), run=gait_(m), stagger=hurt_(m), death=die_(m), spin=spin_(m))
    if na: d["cut"] = arm_blow(m, "cut", q, "cut")
    if na and nl: d["chop"] = arm_blow(m, "chop", q, "chop", quick=1.0 if nl == 2 else .92); d["chop_late"] = arm_blow(m, "chop", q, "chop_late", late=11)
    if na and nl == 2: d["stab"] = arm_blow(m, "stab", q, "stab"); d["leap"] = leap_(m, tool=q)
    if o: d["claw"] = arm_blow(m, "cut", o[0], "claw", quick=1.2); d["maul"] = arm_blow(m, "chop", o[0], "maul", quick=1.1)
    if na == 2: d["leap"] = leap_(m, far=56 if nl else 44, high=17 if nl else 12)
    if na == 1 and nl == 1: d["leap"] = leap_(m, "leap", 44, 15); d["thrash"] = thrash_(m)
    if na == 1 and nl == 0: d["stab"] = arm_blow(m, "stab", q, "stab"); d["roll"] = roll_(m, far=46)
    if na == 0: d["slash"] = bite_(m, "slash", 18 if nl else 10, sword=True); d["slash_late"] = bite_(m, "slash_late", 18 if nl else 10, late=10, sword=True); d["thrash"] = thrash_(m, beats=5 if nl == 2 else 4)
    if na == 0 and nl: d["leap"] = leap_(m, far=74 if nl == 2 else 60, high=18 if nl == 2 else 13)
    if na == 0 and nl < 2: d["roll"] = roll_(m, far=62 if not nl else 48)
    if na: d["bite"] = bite_(m, far=28 if nl else 16)
    return d
def stumps(M):
    """what is left at the joint: the first third of the limb, torn, with the bone looking out of it. A bone of its own, "stump<limb>", that goes where the missing limb would go: he still uses it"""
    out = {}; rg = np.random.default_rng(4)
    for q in "RL":
        for limb, par, cut in (("upper", "clav", .40), ("thigh", "hips", .46)):
            b = limb + q; S = M.S[b]; h0, u, L = S["head"], unit(S["tail"] - S["head"]), S["L"]; N = [x for x in M.B.quads if x.bone == b and ((x.o + (x.eu + x.ev) / 2) - h0) @ u < cut * L]; new = []
            for x in N: z = Quad(); z.o, z.eu, z.ev, z.n, z.bone, z.two, z.f, z.res, z.tex = x.o, x.eu, x.ev, x.n, "stump" + b, x.two, None, 6, x.tex; new.append(z)
            a = unit(np.cross(u, (0, 0, 1.))); c = np.cross(u, a); mid = h0 + u * cut * L * .82; r = 3.3 if limb == "upper" else 3.6
            def tex(w, h_, bone):
                g = rg.random((w, h_, 1)); T = (np.array((206, 188, 150)) * (.72 + .3 * g) if bone else np.array((122, 14, 14)) * (.45 + .9 * g)).astype(np.float32); T[:, int(h_ * .55):] *= (.5 if bone else .6)
                if not bone:
                    for i in range(w): T[i, h_ - rg.integers(0, max(2, h_ // 2)):] = np.nan
                return T
            for k in range(6):                                                     # rags all round, standing off like a burst sleeve
                t0, t1 = k * math.pi / 3, (k + 1.1) * math.pi / 3; e0, e1 = (a * math.cos(z) + c * math.sin(z) for z in (t0, t1)); z = Quad(); z.o = mid + e0 * r; z.eu = (e1 - e0) * r; z.ev = u * (3.4 + 2.6 * rg.random()) - (e0 + e1) * r * .22; z.n = unit(e0 + e1); z.bone, z.two, z.f, z.res = "stump" + b, True, None, 6; z.tex = tex(20, 26, False); new.append(z)
            for k in range(3):                                                     # the bone, broken aslant
                t0, t1 = k * 2.094, (k + 1) * 2.094; e0, e1 = (a * math.cos(z) + c * math.sin(z) for z in (t0, t1)); z = Quad(); z.o = mid + e0 * 1.15 - u; z.eu = (e1 - e0) * 1.15; z.ev = u * (6.2 + 1.5 * k) - (e0 + e1) * .5; z.n = unit(e0 + e1); z.bone, z.two, z.f, z.res = "stump" + b, True, None, 6; z.tex = tex(10, 34, True); new.append(z)
            out["stump" + b] = (par + q if par == "clav" else par, h0, new)
    return out
def bare(M, m):
    """the drawing without what is gone"""
    dead = set()
    for q in "RL":
        if m & ARM[q]: dead |= {"upper" + q}
        if m & LEG[q]: dead |= {"thigh" + q}
    for b in M.S.names():
        if M.S[b]["par"] in dead and b != "sword" and not b.startswith("link"): dead.add(b)
    return dead
if __name__ == "__main__":
    import time; sys.path.insert(0, str(HERE.parent / "two")); from show import load; from PIL import Image, ImageDraw
    M = load(4); stance(4); HOME(M); Q = M.B.quads; todo = [int(a) for a in sys.argv[1:] if a.isdigit()] or list(ALL16); only = [a for a in sys.argv[1:] if not a.isdigit()]
    for m in todo:
        dead = bare(M, m); M.B.quads = [q for q in Q if q.bone not in dead]; rows = []; t = time.time()
        for k, fn in MOVES(m).items():
            if only and k not in only: continue
            F, x = fn(M); n = len(F); fr = [round(j * (n - (0 if x["loop"] else 1)) / 6) for j in range(6)] if not x["hits"] else [0, x["tell"][1], *[h_["frame"] for h_ in x["hits"]][:2], x["hits"][-1]["frame"] + 7, n - 1]; fr = (fr + [n - 1] * 6)[:6]
            im = [scene(M.B.quads, F[i].bones(), yaw=130, pitch=8, sc=2.7, W=300, H=230, at=V(0, 24, -12 + x["travel"][i]), floor=tiles(x["travel"][i]) if "tiles" in globals() else None, ss=1) for i in fr]; r = Image.fromarray(np.hstack(im)); ImageDraw.Draw(r).text((4, 4), f"{code(m)} {k} {n}  " + str(fr), fill=(255, 255, 120)); rows.append(np.array(r))
        Path("/tmp/moves").mkdir(exist_ok=True); f = f"/tmp/moves/limb_{code(m) or 'whole'}{'_' + only[0] if only else ''}.png"; Image.fromarray(np.vstack(rows)).save(f); print(f, round(time.time() - t), "s", flush=True)
