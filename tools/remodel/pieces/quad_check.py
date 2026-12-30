"""Measures how a clip moves, from what the game will play: the written keys, with straight lines between them. It never asks the engine what it meant to do.

    python quad_check.py thylacoleo|diprotodon [clip ...]   the new clips, one line each
    python quad_check.py old thylacoleo|diprotodon    the clips of the pack today, on the new body
    python quad_check.py faults thylacoleo|diprotodon one fault at a time put into a good clip: the number that names it has to pass its limit
Units are those of the model, 32 to a block. The floor is y = 0, as in the game: nothing is lifted or lowered before measuring. Hairs of the face and plates of the eye are left out."""
import copy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import quad as Q
from kit import A, Z, rot
FPS = 60; CORN = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)
# name: (limit, what it says). A clip fails if the number is above the limit
LIMIT = dict(slide=(1.0, "units a planted foot drifts over the ground in one stance"), under=(.6, "units below the floor, deepest"), air=(1.0, "units between the floor and the lowest point, when it should stand"), inhead=(.05, "share of the worst hand or foot inside the head"), inbelly=(.20, "share of the worst foot inside the trunk"),
             twist=(25., "degrees a limb turns about its own length"), step=(24., "degrees a joint turns in one picture, 20 a second: a knee that folds 60 in a quarter of a second turns 18 to 22"), kink=(30., "degrees by which that turn changes from one picture to the next"), gap=(.05, "units between the last picture and the first"), seam=(4., "degrees by which the speed of a joint changes there, over the most it, or its twin of the other side, changes anywhere else"),
             still=(.10, "share of pictures in which nothing moves"), mirror=(.90, "both sides do the same at the same moment, 1 = always"), beat=(.75, "all joints start and stop together, 1 = always"))
STRIKE = dict(step=48., kink=60., keys=1200)                          # for signatures: two or three pictures from rest to contact
COST = dict(bones=70, keys=1000)                          # budget: bones that move (mob-bodies.md) and keys of one clip (ours; the clips of the pack today have up to 1,920)
class Body:
    def __init__(s, rig):
        m = s.m = rig.m; s.rig = rig; calm = getattr(m, "calm", {}); s.par = {}; s.order = []
        def lay(n):
            if n in s.par: return
            if m.b[n][0]: lay(m.b[n][0])
            s.par[n] = m.b[n][0]; s.order.append(n)
        for n in m.b: lay(n)
        s.eyes = lambda n: n in calm or any(k in n for k in ("whisk", "brow", "iris", "pupil", "glint", "lid", "low", "veil", "eye", "ball", "rim", "hair"))
        s.hard = [n for n in m.b if m.b[n][2] and not s.eyes(n)]; s.joints = [n for n in m.b if n[0] not in "~_"]
        s.pts = {n: np.concatenate([c[0] + c[1] * CORN for c in m.b[n][2]]) for n in s.hard}
        s.foot = {}; s.limb = []
        for k, L in rig.legs.items(): a, b, c = L["bones"]; u = m.under(c); s.foot[k] = [n for n in s.hard if u(n)]; s.limb += [a, b, c]
        top = set(rig.legs[k]["bones"][0] for k in rig.legs); isleg = m.under(*top); hd = m.under(rig.neck[-1]); tl = m.under(*rig.tail) if rig.tail else (lambda n: False)
        s.head = [n for n in s.hard if hd(n)]; s.trunk = [n for n in s.hard if not isleg(n) and not hd(n) and not tl(n) and n not in rig.neck]; s.cloud = {}
        for k, ns in s.foot.items(): s.cloud[k] = {n: np.concatenate([(c[0] + c[1] * np.stack(np.meshgrid(*[np.linspace(0, 1, 5)] * 3, indexing="ij"), -1).reshape(-1, 3)) for c in m.b[n][2]]) for n in ns}
        s.axis = {}
        for n in s.limb:
            kid = [w for w in s.joints if m.b[w][0] == n and w in s.limb]
            if kid: s.axis[n] = Q.unit(m.b[kid[0]][1] - m.b[n][1])
        s.zero = s.world({}); s.base = s.inside(s.zero, s.trunk)
    def world(s, P):
        o = {}
        for n in s.order:
            v = P.get(n) or getattr(s.m, "calm", {}).get(n) or (Z, Z); rs = s.m.rest[n]; q = rot(*(v[0][i] + rs[i] for i in range(3))); p = s.m.b[n][1]; R, t = o[s.par[n]] if s.par[n] else (np.eye(3), np.zeros(3)); o[n] = (R @ q, R @ (p - q @ p + A(*v[1])) + t)
        return o
    def inside(s, W, boxes, legs=None):
        o = []; B = [(W[n][0].T, W[n][1], c[0], c[0] + c[1]) for n in boxes for c in s.m.b[n][2]]
        for k in legs or s.foot:
            hit = tot = 0
            for n, p in s.cloud[k].items():
                g = p @ W[n][0].T + W[n][1]; ok = np.zeros(len(g), bool)
                for R, t, a, b in B: l = (g - t) @ R.T; ok |= ((l > a + .15) & (l < b - .15)).all(1)
                hit += ok.sum(); tot += len(g)
            o.append(hit / tot)
        return max(o)          # the worst foot: a mean over four hides one bad hand
def rel(a, b):
    """smallest turn between two rotations, degrees"""
    return math.degrees(math.acos(max(-1, min(1, (np.trace(a.T @ b) - 1) / 2))))
def twist(R, d):
    """part of the turn R that is about d, degrees"""
    w = math.sqrt(max(0, 1 + np.trace(R))) / 2; v = A(R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]) / max(1e-6, 4 * w); a = math.degrees(2 * math.atan2(float(v @ d), w)); return abs((a + 180) % 360 - 180)
def measure(b, c, life=None, brief=False):
    """a clip that plays once has an end: nothing is compared across it. brief: only what a blend can spoil"""
    m = b.m; N = max(8, round(c.sec * FPS)); T = np.arange(N) * c.sec / N; loop = not c.once; nx = (lambda i: i % N) if loop else (lambda i: min(max(i, 0), N - 1)); Ps = [c.at(t) for t in T]; Ps = [Q.wear(m, P, life.at(t)) for P, t in zip(Ps, T)] if life else Ps; W = [b.world(P) for P in Ps]; tr = np.array([c.travel(t) for t in T]); o = {}; end = c.travel(c.sec) - c.travel(0)
    # feet: the lowest points of each, in the world that stands still
    slide = 0.; who = ""; under = 9.; where = ""; air = 0.; lows = np.full(N, 9e9)
    G = {n: np.stack([p @ w[n][0].T + w[n][1] for w in W]) for n, p in b.pts.items()}
    for n, g in G.items():
        y = g[..., 1].min(); lows = np.minimum(lows, g[..., 1].min(1))
        if y < under: under, where = y, n
    for k, ns in b.foot.items():
        c3 = b.rig.legs[k]["bones"][2]; R0 = b.zero[c3][0]; flat = [(w[c3][0] @ R0.T)[1, 1] > .6 for w in W]          # a foot folded under a lying animal, sole up or back, stands on nothing
        g = np.concatenate([G[n] for n in ns], 1); more_ = max(2, N // 2) if loop else 0; g2 = np.concatenate([g, g[:more_]]); d2 = np.concatenate([tr, tr[:more_] + end]); run_ = np.zeros(2); path = [run_.copy()]
        for i in range(1, len(g2)):
            y = np.maximum(g2[i - 1][:, 1], g2[i][:, 1]); j = int(y.argmin())
            if y[j] < .45 and flat[i % N]: near = y < y[j] + .12; s_ = (g2[i] - g2[i - 1])[near][:, [0, 2]]; s_[:, 1] -= d2[i] - d2[i - 1]; s_ = s_[np.hypot(*s_.T).argmin()]; run_ = run_ + s_; path.append(run_.copy())
            else: run_ = np.zeros(2); path = [run_.copy()]
            e = np.ptp(np.array(path), 0); e = float(np.hypot(*e))
            if e > slide: slide, who = e, f"{k} {T[i % N]:.2f}s"
    o["slide"], o["slide_at"], o["under"], o["under_at"], o["air"] = slide, who, max(0., -under), where, max(0., lows.max())
    pick = range(0, N, max(1, N // 40)); o["inhead"] = max(b.inside(W[i], b.head) for i in pick); o["inbelly"] = max(0., max(b.inside(W[i], b.trunk) for i in pick) - b.base)
    # joints
    moved = [n for n in dict.fromkeys(k for P in Ps for k in P) if n in m.b]
    solid = [n for n in moved if not b.eyes(n) and n in b.joints]; L = {n: [rot(*A(*(P.get(n) or (Z, Z))[0])) for P in Ps] for n in solid}; worst = 0, ""
    for n in b.axis:
        rs = rot(*m.rest[n])
        for P in Ps[::2]:
            q = rot(*(A(*(P.get(n) or (Z, Z))[0]) + A(*m.rest[n]))); a = twist(rs.T @ q, b.axis[n])
            if a > worst[0]: worst = a, n
    o["twist"], o["twist_at"] = worst; k20 = max(4, round(c.sec * 20)); T2 = np.arange(k20 + 3) * c.sec / k20; P2 = [c.at(t) for t in T2]; R2 = {n: [rot(*(A(*(P.get(n) or (Z, Z))[0]) + A(*m.rest[n]))) for P in P2] for n in solid}; V = {n: np.array([rel(x, y) for x, y in zip(r, r[1:])]) for n, r in R2.items()}
    RF = {n: [rot(*(A(*(P.get(n) or (Z, Z))[0]) + A(*m.rest[n]))) for P in Ps] for n in solid}; f = lambda q: max(((max(v), n) for n, v in q.items()), default=(0., ""))
    # in any twentieth of a second, looked at 60 times a second: a spike of one key falls between pictures taken 20 a second
    o["step"], o["step_at"] = f({n: [max(rel(r[i], r[nx(i + 1)]), rel(r[i], r[nx(i + 3)])) for i in range(N)] for n, r in RF.items()}); o["kink"], o["kink_at"] = f({n: [rel(r[nx(i - 3)].T @ r[i], r[i].T @ r[nx(i + 3)]) for i in (range(N) if loop else range(3, N - 3))] for n, r in RF.items()})
    if brief: return o
    e0, e1 = b.world(c.at(0)), b.world(c.at(c.sec, wrap=False)); o["gap"] = max(float(np.linalg.norm(p @ e0[n][0].T + e0[n][1] - p @ e1[n][0].T - e1[n][1], axis=1).max()) for n, p in b.pts.items()); seam = lambda r: [rel(r[i - 1].T @ r[i], r[i].T @ r[(i + 1) % N]) * FPS / 20 for i in range(N)]; K = {n: seam(r) for n, r in RF.items()}; twin = lambda n: K.get(n.replace("L", "R") if "L" in n else n.replace("R", "L"), [0]); o["seam"] = max((max(0., max(k[0], k[-1]) - max(*k[1:-1], *twin(n))) for n, k in K.items()), default=0.)
    G2 = [b.world(P) for P in P2[:k20 + 1]]; mv = np.array([max(max(np.linalg.norm(p @ (y[n][0] - x[n][0]).T + (y[n][1] - x[n][1]), axis=1).max() for n, p in b.pts.items()), 0) for x, y in zip(G2, G2[1:])]); face = [n for n in moved if b.eyes(n)]
    fv = np.array([max((np.abs(np.concatenate([A(*(x.get(n) or (Z, Z))[0]) * .05, A(*(x.get(n) or (Z, Z))[1])]) - np.concatenate([A(*(y.get(n) or (Z, Z))[0]) * .05, A(*(y.get(n) or (Z, Z))[1])])).max() for n in face), default=0) for x, y in zip(P2[:k20], P2[1:k20 + 1])]); o["still"] = float(np.mean((mv < .02) & (fv < .02)))
    # sides, beat
    sides = []
    for n in solid:
        if n.count("L") == 1 and n.replace("L", "R") in solid:
            x, y = (np.array([(P.get(q) or (Z, Z))[0] for P in P2]) for q in (n, n.replace("L", "R"))); y = y * A(1, -1, -1); x, y = x - x.mean(0), y - y.mean(0); a = math.sqrt((x ** 2).sum() + (y ** 2).sum())
            if a > 2: sides.append(1 - math.sqrt(((x - y) ** 2).sum()) / a)
    o["mirror"] = float(max(0, np.mean(sides))) if sides else 0.; big = [v for v in V.values() if v.max() > .25]; X = np.array([v - v.mean() for v in big]) if big else np.zeros((0, 1)); X = X / np.maximum(1e-9, np.linalg.norm(X, axis=1))[:, None] if len(X) else X; C = X @ X.T if len(X) > 1 else np.zeros((1, 1)); o["beat"] = float(max(0, (C.sum() - len(C)) / max(1, len(C) * (len(C) - 1)))) if len(X) > 1 else 0.
    if not loop: o["gap"] = o["seam"] = 0.
    # told, without a limit: the head against the trunk, the weight, the face
    hd = [w[b.rig.neck[-1]][0] @ A(0, 0, -1) for w in W]; bd = [w[b.rig.root][0] @ A(0, 0, -1) for w in W]; el = lambda q: np.degrees(np.arcsin(np.clip([v[1] for v in q], -1, 1))); o["aim"] = float(np.ptp(el(hd))); o["trunk"] = float(np.ptp(el(bd))); r0 = [w[b.rig.root][1] + w[b.rig.root][0] @ m.b[b.rig.root][1] for w in W]; o["sway"], o["bob"] = float(np.ptp([v[0] for v in r0])), float(np.ptp([v[1] for v in r0])); o["face"] = len(face)
    o["bones"] = len([n for n, q in c.tracks.items() if any(len(t) > 1 for t, _ in q.values())]); o["keys"] = c.keys(); o["rate"] = c.keys() / c.sec; return o
def limits(c):
    lim = {**{k: v[0] for k, v in LIMIT.items()}, **COST, **(STRIKE if c.strike else {}), **getattr(c, "allow", {})}
    if c.step and c.sec < 1: lim["step"], lim["kink"] = lim["step"] / c.sec, lim["kink"] / c.sec          # a short stride goes through the same angles in less time
    return lim
def verdict(c, o): return [k for k, v in limits(c).items() if o[k] > v]
HEAD = ("slide", "under", "air", "inhead", "inbelly", "twist", "step", "kink", "gap", "seam", "still", "mirror", "beat", "aim", "trunk", "sway", "bob", "face", "bones", "keys", "rate")
def line(c, o): return f"{c.name:9s}{c.sec:5.2f} " + " ".join(f"{o[k]:7.2f}" if isinstance(o[k], float) and k != "rate" else f"{o[k]:7.0f}" for k in HEAD) + "  " + (" ".join(f"{k}({o[k + '_at']})" if k + "_at" in o else k for k in verdict(c, o)) or "pass")
def table(b, cs, life=None):
    print(f"{'clip':9s}{'sec':>5s} " + " ".join(f"{k:>7s}" for k in HEAD)); R = {}
    for c in cs: R[c.name] = o = measure(b, c, None if c.face else life); print(line(c, o), flush=True)
    return R
# ---- faults on purpose --------------------------------------------------------------------------------------------------------------------------
def faulty(b, c, kind):
    c = copy.deepcopy(c); rig = b.rig; n = next(iter(rig.legs)); a, k, f = rig.legs[n]["bones"]; T = c.tracks
    def alter(bone, ch, fn):
        t = np.linspace(0, c.sec, 61); v = np.array([(c.at(x, False).get(bone) or (Z, Z))[ch] for x in t], float); T.setdefault(bone, {})[ch] = (t, fn(t, v))
    mid = lambda t: np.exp(-((t - c.sec * .5) / (c.sec * .08)) ** 2)[:, None]
    if kind == "slide": old = c.travel; c.travel = lambda t: old(t) * .85 if c.step else old(t) + 6 * math.sin(2 * math.pi * t / c.sec)
    if kind == "under": alter(rig.root, 1, lambda t, v: v - A(0, 1.5, 0))
    if kind == "air": alter(rig.root, 1, lambda t, v: v + A(0, 2.5, 0) * mid(t))
    if kind == "twist": alter(k, 0, lambda t, v: v + A(0, 45, 0) * mid(t))
    if kind == "step": alter(rig.neck[-1], 0, lambda t, v: v + A(0, 60, 0) * (t[:, None] > c.sec * .5) * (t[:, None] < c.sec * .53))
    if kind == "kink": alter(k, 0, lambda t, v: v + A(130 if n[0] == "F" else -130, 0, 0) * (np.abs(t - c.sec * .5) < c.sec / 100)[:, None])          # the knee of the old clips: for one key it bends the other way
    if kind == "gap": alter(rig.neck[0], 0, lambda t, v: v + A(6, 0, 0) * (t / c.sec)[:, None] ** 3)
    if kind == "inhead": alter(rig.neck[0], 0, lambda t, v: v + A(-75, 0, 0) * mid(t)); alter(rig.neck[-1], 0, lambda t, v: v + A(-40, 0, 0) * mid(t))
    if kind == "inbelly": alter(a, 0, lambda t, v: v + A(-50 if n[0] == "F" else 50, 0, 0) * mid(t)); alter(k, 0, lambda t, v: v + A(130 if n[0] == "F" else -130, 0, 0) * mid(t))
    if kind == "still":
        for q in T.values():
            for ch, (t, v) in list(q.items()): t2 = t * .6; q[ch] = (np.append(t2, c.sec), np.vstack([v, v[-1:]]))
        c.travel = lambda t: 0.
    if kind == "mirror":
        for q in [q for q in list(T) if q.count("L") == 1 and q.replace("L", "R") in T]: T[q.replace("L", "R")] = {ch: (t, v * (A(1, -1, -1) if ch == 0 else A(-1, 1, 1) if ch == 1 else 1)) for ch, (t, v) in T[q].items()}
    if kind == "beat":
        for i, q in enumerate(b.joints): alter(q, 0, lambda t, v: v * 0 + A(6 + i % 5, 0, 0) * mid(t)) if not b.eyes(q) else None
    return c
FAULTS = ("slide", "under", "air", "inhead", "inbelly", "twist", "step", "kink", "gap", "still", "mirror", "beat")
def faults(b, c):
    good = measure(b, c); lim = limits(c); print(f"{c.name}: fault put in, number before, number after, limit"); ok = True
    for k in FAULTS:
        v = measure(b, faulty(b, c, k))[k]; hit = v > lim[k] >= good[k]; ok &= hit; print(f"  {k:8s}{good[k]:8.2f}{v:8.2f}{lim[k]:8.2f}  {'caught' if hit else 'NOT CAUGHT'}", flush=True)
    return ok
OLD = f"{os.path.dirname(os.path.abspath(__file__))}/../../../QoL_RP/animations/look_%s_adult.animation.json"; STEP = dict(thylacoleo=.9, diprotodon=1.9, megatherium=2.1, whollydooleya=1.1, palorchestes=1.1, pangolin=1., echidna=.5); HITS = ("bite", "drop", "grab", "charge", "plug")
def old(rig, animal):
    cs = Q.load(OLD % animal, rig.m)
    for c in cs.values():
        c.strike = c.name in HITS
        if c.name == "walk": c.step = STEP[animal]; c.travel = lambda t, c=c: STEP[animal] * rig.unit * t / c.sec
        if c.name == "charge": c.travel = lambda t, c=c: 5 * 98.8 * t / c.sec          # five strides over the ground its author drew it on (films.py); the game plays it on the spot
    return cs
if __name__ == "__main__":
    import importlib
    what, animal = (sys.argv[1:] + [""])[:2]
    if what not in ("old", "faults"): what, animal = "new", what
    M = importlib.import_module(f"quad_{animal}"); rig = M.rig(); b = Body(rig); print(f"{animal}: lowest point at rest {Q.low(rig.m, {}, lambda n: not b.eyes(n)):.2f}, feet in the trunk at rest {b.base:.3f}")
    if what == "old": table(b, old(rig, animal).values())
    elif what == "faults": sys.exit(not faults(b, M.clips(rig, "walk")["walk"]))
    else:
        cs = M.clips(rig, *sys.argv[2:]); life = cs.pop("life", None); table(b, [*cs.values(), *([life] if life else [])], None)
