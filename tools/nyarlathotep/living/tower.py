"""Nyarlathotep, fourth phase, the great one: nothing of him is left to see. A tower of ropes that have wound themselves round something, and no head on it: it narrows into one long arm that hangs over backwards. Down its whole front runs a seam. The seam is the mouth.
    M = Tower(); tower(M, **what) -> Pose      python3 tower.py [moves [name ...]]      files and faces: slim.py 4, game.py 4"""
from thrall import *
from flesh import curve
from scipy.interpolate import PchipInterpolator as Pc
LEG4 = (-50, 58, -97, 108, -146, 160); GR4 = (1.36, 1.28, 1.46, 1.34, 1.42, 1.50); RAD4 = (92, 88, 104, 94, 98, 106)
ARM4 = ((-78, 121, 1.22, .55), (84, 114, 1.30, -.50), (-112, 97, 1.02, -.45), (118, 102, .96, .55))         # where round the trunk, how high, how long, which way it bends
TR = ((0, 62, 9), (0, 84, 11), (0, 108, 7), (0, 131, 1), (0, 151, -3)); CREST = ((0, 151, -3), (1, 168, -4), (4, 183, 5), (7, 189, 21), (7, 182, 38), (3, 167, 49), (-3, 150, 51))
SEAM = (72, 96, 120, 143)                                                                          # the three pairs of lips meet at these heights
front = lambda y: float(np.interp(y, (62, 84, 108, 131, 151), (-11.5, -9.5, -11.5, -15, -15)))
class Tower:
    phase = 4
    def __init__(s, paint=True, crown=False):
        """crown: the second one, that the skull worm grows into when it has been fed enough. The skull is stuck in the open seam, and that is its weak place"""
        s.crown = crown; s.phase = "grown" if crown else 4; s.S = Skeleton(); s.B = Skin((-168, -16, -160), (168, 204, 176), 1.9); s.frame(); s.flesh(); s.B.prune(); s.drop(); s.B.last = dust([(V(0, 70, -14), 9, .6)]); (s.B.paint() and s.B.few(200)) if paint else None
    def drop(s):
        import json; f = HERE / "models" / f"unseen_{s.phase}.json"; d = json.loads(f.read_text()) if f.exists() else {}
        if d.get("of") == len(s.B.quads): k = set(d["faces"]); s.B.quads = [q for i, q in enumerate(s.B.quads) if i not in k]
        elif d: print(f.name, "is old")
    def frame(s):
        a = s.S.add; T = [V(*p) for p in TR]; s.tr = [a(f"t{i}", f"t{i-1}" if i else None, T[i], T[i + 1]) for i in range(4)]; C = [V(*p) for p in CREST]; s.cr = [a(f"c{i}", f"c{i-1}" if i else "t3", C[i], C[i + 1], (1, 0, 0)) for i in range(6)]
        for e, n in ((-1, "R"), (1, "L")): [a(f"lip{i}{n}", f"t{i+1}", V(e * (12.5, 12.5, 11.5)[i], SEAM[i], front(SEAM[i]) + 8), V(e * (12.5, 12.5, 11.5)[i], SEAM[i + 1], front(SEAM[i + 1]) + 8), (0, 0, -1)) for i in range(3)]
        s.legs, s.arms = [], []
        for k, g in enumerate(LEG4): d = out_(g); P, _ = arch(V(0, 62 + (3, 6, -2, 1, -4, 0)[k], 10) + d * 13, V(0, 3, 10) + d * RAD4[k], d, GR4[k], BEND[k]); s.legs.append(([a(f"l{k}{j}", f"l{k}{j-1}" if j else "t0", P[j], P[j + 1], (0, 1, 0)) for j in range(7)], P, d))
        for k, (g, y, gr, bd) in enumerate(ARM4): d = out_(g); b = "t2" if y > 108 else "t1"; P, _ = arch(V(0, y, 4) + d * 11, V(0, 52, -10) + d * 62, d, gr, bd); s.arms.append(([a(f"a{k}{j}", f"a{k}{j-1}" if j else b, P[j], P[j + 1], (0, 1, 0)) for j in range(7)], P, d))
        if s.crown: from abyss import Abyss; s.skull = Abyss(V(0, 101, -8.5), rx(-4), 1.12, host=2); a("skull", "t2", V(0, 106, 2), s.skull(0, 12, 0)); a("jaw", "skull", s.skull.hinge, s.skull.jaw(0, -4.4, -13))
    def flesh(s):
        B, S = s.B, s.S; go = B.loft; red = veinpaint(.30); deep = lambda P: .85 * np.clip(1 - np.abs(P[..., 0]) / 9, 0, 1) * np.clip((-P[..., 2] - 4) / 7, 0, 1) * np.clip((P[..., 1] - 62) / 10, 0, 1); fl = lambda t=.37, per=2.6, hot=deep: hosepaint(t, per, None, hot, 2.7)
        MIX = (gut(.55, 2.7), nightcrawler(3, None, .05, 2.7), sinew(.7, 3.0), deepworm(3, .7, 2.7), gut(.10, 2.7), veinblue(3.0), nightcrawler(3, (40, 54), 0., 2.7), artery(3.0), gut(.85, 2.7)); nm = lambda y: "t0" if y < 84 else "t1" if y < 108 else "t2" if y < 131 else "t3"
        go("t0", [V(0, 40, 9), V(0, 48, 9), V(0, 62, 10), V(0, 78, 12)], [12, 34, 41, 28], wetmeat(2.7), [12, 32, 36, 24], 11, (0, 0, -1), (.6, .3))
        for y0, y1, w0, w1, z0, z1 in ((74, 92, 27, 25, 15, 14), (90, 114, 25, 26, 14, 10), (112, 134, 26, 24, 10, 5), (131, 153, 24, 17, 5, 1)): go(nm(y0 + 4), [V(0, y0, z0), V(0, (y0 + y1) / 2, (z0 + z1) / 2 + .8), V(0, y1, z1)], [w0, (w0 + w1) / 2 + 1, w1], wetmeat(2.7), [15, 15.5, 14], 9, (0, 0, -1), (.3, .3))
        for k in range(9):                                                                         # the ropes: each goes up round the back on its own way, and none of them reaches the seam
            a0 = 52 + 256 * k / 8; tw = (22, -26, 30, -18, 26, -30, 20, -24, 18)[k]; Q = []
            for y in (56, 72, 88, 104, 120, 135, 149): v = (y - 56) / 93; g = math.radians(np.clip(a0 + tw * math.sin(v * 3.0 + k), 50, 310)); r_ = float(np.interp(y, (56, 72, 88, 104, 120, 135, 149), (17, 14.5, 12.5, 12.8, 13.4, 12, 8))); Q.append(V(math.sin(g) * r_ * 1.08, y, np.interp(y, (62, 84, 108, 131, 151), (11, 13, 9, 3, -1)) - math.cos(g) * r_ * .80))
            Q = list(curve(Q, 9)); go(lambda i, n, Q=Q: nm((Q[i][1] + Q[min(i + 1, n)][1]) / 2), Q, np.interp(np.linspace(0, 6, 9), range(7), (6, 8.6, 7.6, 8.4, 7.8, 7.4, 4.8)) * (1 + .16 * math.sin(k * 2.1)), MIX[k], None, 6, (0, 0, 1), solid=False)
        # the seam: what is behind it, and the three pairs of lips
        NSq = lambda n: (lambda u, v: NS(N=np.broadcast_to(V(*n), u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u))
        def gullet(lo, hi):
            """a throat, not a lamp: wet folds that run across it, black at the sides, and the fire only far back, between them"""
            def f(q):
                P = q.P; x = np.abs(q.u * 2 - 1); wob = fb(P, 5, 171, 3) - .5; y = P[..., 1] / 4.4 + 1.6 * wob + .9 * x * x; d = np.mod(y, 1); fold = np.sqrt(np.clip(1 - (2 * d - 1) ** 2, 0, 1)); c, h, w = hide(P, .24 + .16 * fold * (1 - x), seed=17); c = mix(c, (74, 12, 14), .45 * (1 - x) * fold); g = (lo + (hi - lo) * q.v) * np.clip(1.08 - 1.5 * x - .5 * np.abs(wob), 0, 1); b = np.clip(sm(fold, .92, .30) * g * 1.5 + .8 * g * sm(vein(P, 4.0, 175), .05, .01), 0, 1); return c * (1 - b[..., None]) + ramp(FIRE, .16 + .62 * b * g / max(lo, hi)) * b[..., None] * 1.1, h + .9 * fold, 1.5 * w * (1 - b)
            return paint_(f, 3.4, 0)
        for i, (lo, hi) in enumerate(((.42, .74), (.74, .66), (.66, .30))): y0, y1 = SEAM[i] - (i == 0) * 4, SEAM[i + 1]; w0, w1 = (6, 10.5, 10)[i], (10.5, 10, 4)[i]; z0, z1 = front(y0) + 6.4, front(y1) + 6.4; B.face(f"t{i+1}", (V(-w0, y0, z0), V(w0, y0, z0), V(w1, y1, z1), V(-w1, y1, z1)), V(0, (y0 + y1) / 2, 20), gullet(lo, hi), NSq((0, 0, -1)), 3.2)
        for e, n in ((-1, "R"), (1, "L")):
            for c, (x, w, t) in enumerate(((2.1, 5.0, .46), (6.2, 6.2, .36), (10.6, 6.6, .40))):
                for i in range(3):
                    b = f"lip{i}{n}"; ys = np.linspace(SEAM[i] - (5 if i == 0 else 1.2), SEAM[i + 1] + (4 if i == 2 else 1.2), 4); end = lambda y: .30 + .70 * min(1, (y - 64) / 16, (150 - y) / 16); go(b, [V(e * (x * (.55 + .45 * end(y)) + .7 * math.sin(y * .19 + c * 2 + e)), y, front(y) + (0, 1.2, 4.0)[c] + .8 * math.sin(y * .23 + c)) for y in ys], [w * max(.25, end(y)) for y in ys], (sinew(.85, 3.4), MIX[4] if e < 0 else MIX[0], MIX[1] if e < 0 else MIX[3])[c], None, 6, (0, 0, -1), solid=False)
            for i in range(3):                                                                      # teeth: not in a row, and not all of one kind
                for j, y in enumerate(np.linspace(SEAM[i] + 1.5, SEAM[i + 1] - 1.5, 7)): L = (8.5, 4.0, 6.5, 10.5, 3.6, 7.2, 5.0)[(j + 2 * i + 3 * (e > 0)) % 7] * min(1, (y - 60) / 18, (153 - y) / 18); o = V(e * 2.6, y, front(y) + 1.4); go(f"lip{i}{n}", [o, o + V(-e * L * .30, -.12 * L, .55 * L), o + V(-e * L * .62, -.34 * L, .80 * L)], [1.7, 1.1, .1], glasspaint(), 1.3, 4, (0, 1, 0), solid=False)
        # the long arm it ends in
        C = [V(*p) for p in CREST]; W = (14.5, 14.6, 12.6, 10.4, 8.0, 5.2, .3)
        go("t3", [C[0] - V(0, 9, 0), C[0] + V(0, 1, 0)], [13, 14.6], nightcrawler(3, None, 0., 2.7), None, 9, (0, 0, 1), solid=False); tentacle(go, s.cr, C, W, "crawler", lambda j: unit(np.cross(V(1, 0, 0), C[j + 1] - C[j])), 9, .05, 2.8)
        for k in range(4): g = (-.95, -.35, .4, 1.0)[k]; go("t3", [V(math.sin(g) * 11.5, 133, -math.cos(g) * 11 + 1), V(math.sin(g) * 10.6, 145, -math.cos(g) * 10 - 2), V(math.sin(g) * 8, 156, -math.cos(g) * 8 - 3.4), V(math.sin(g + .5) * 6.6, 166, -math.cos(g + .5) * 6.4 - 4)], [3, 6.4, 5.4, .8], MIX[(2 * k + 1) % 9], None, 6, (0, 0, -1), solid=False)
        for k in range(5): a = -1.9 + 3.8 * k / 4; o = V(math.sin(a), 0, .8 * abs(math.cos(a)) + .1); L = (21, 30, 24, 33, 19)[k]; p = V(0, 146 + 2 * (k % 2), 0) + o * 7.5; go("t3", [p, p + o * L * .32 + V(0, L * .40, 0), p + o * L * .62 + V(0, L * .50, 0), p + o * L * .92 + V(0, L * .22, 0)], [6, 4.6, 3, .15], MIX[(3 * k + 2) % 9], None, 6, (0, 1, 0), smooth=5, solid=False)     # and lesser ones round its root
        for k in range(12):                                                                         # below, what it has not yet found a use for
            g = math.radians(30 * k + 11); d = V(math.sin(g), 0, -math.cos(g)); L = (24, 38, 29, 43, 33, 26)[k % 6]; p = V(0, 54, 9) + d * 14; go("t0", [p, p + V(0, -L * .45, 0) + d * 4, p + V(0, -L * .8, 0) + d * 2.2, p + V(0, -L, 0) + d * 7], [6.4, 5, 3, .2], MIX[(4 * k + 1) % 9], None, 5, d, solid=False)
        for rows, fat in ((s.legs, np.array((25, 21, 17.4, 14, 11, 8, 4.8, .25))), (s.arms, np.array((17, 14.4, 12, 9.8, 7.8, 5.6, 3.2, .2)))):
            for k, (row, P, d) in enumerate(rows):
                w = fat * (FAT[k] if rows is s.legs else (1.06, 1.12, .86, .82)[k]); sd = np.cross(d, V(0, 1, 0))
                def bk(j): u = P[j + 1] - P[j]; f = unit(np.cross(sd, u)); return -f if f[1] < 0 else f
                tentacle(go, row, P, w, ("rot crawler deep cords gut flesh" if rows is s.legs else "crawler gut cords deep").split()[k], bk, 9, .03, 2.7)
        if s.crown:
            s.skull.build(B)
            for k, (g, y) in enumerate(((-1.2, 122), (1.1, 124), (-1.7, 104), (1.6, 100), (-.5, 128), (.6, 90))): o = V(math.sin(g) * 11, y, -7); c = s.skull(math.sin(g) * 5.4, 12 + 8 * math.cos(g), 1 - 3 * (k % 2)); go("skull", [o + V(0, 0, 5), (o + c) / 2 + V(math.sin(g) * 2, 1, -3), c, c + V(-math.sin(g) * 4, -2, -3)], [5, 3.8, 2.8, .4], MIX[(k * 2 + 1) % 9], None, 6, (0, 0, -1), smooth=6, solid=False)       # it is held, and held fast
        A = np.linspace(-2.5, 2.5, 15); fan(B, "t3", [(math.sin(a) * 11, 138 + 7 * math.cos(a), 5) for a in A], [(math.sin(a) * (58 + 8 * math.sin(i * 2.3)), 146 + math.cos(a) * (52 + 8 * math.sin(i * 2.3)), 14 + 6 * math.sin(i * 1.7)) for i, a in enumerate(A)], 5.0, .80, .46)
        empty(B, "t2", (-22, 128, 6), (-7, -38, -4), (1, 0, .2), 14); empty(B, "t2", (24, 122, 8), (8, -34, -3), (1, 0, -.2), 13); face_off(B, "t2", (19, 146, 4), (5, -23, -8), (1, 0, -.2), 17); face_off(B, "t1", (-21, 104, 6), (-6, -20, -7), (1, 0, .2), 15)
        [spike(go, nm(y), V(x, y, z), (x * .1, .55, 1), L, 5.0, (0, 0, 3)) for x, y, z, L in ((1, 66, 27, 22), (-2, 78, 28, 31), (1.5, 90, 26, 39), (-1, 102, 24, 42), (1, 114, 21, 38), (-1, 126, 16, 30))]
GR = {"l": GR4, "a": tuple(a[2] for a in ARM4)}
REST4 = dict(core=V(0, 0, 0), pitch=3.0, yaw=0.0, roll=0.0, bend=(3, 4, 5), twist=0.0, lean=0.0, crest=(0, 0), gape=(3, 7, 4), side=0.0, wild=1.0, **{f"l{k}": tuple(V(0, 4.6, 10) + out_(g) * r_) for k, (g, r_) in enumerate(zip(LEG4, RAD4))}, a0=(-66, 58, -46), a1=(70, 74, -34), a2=(-64, 44, 8), a3=(62, 52, 14))
def tower(M, t=0.0, **k):
    """core: moved from its place; bend: three parts of the trunk, + forward; crest: the long arm (+ forward, sideways); gape: how far the three pairs of lips stand open (degrees), from below; l0..l5 the ground, a0..a3 the free arms (upper right, upper left, lower right, lower left): where each touches"""
    q = {**REST4, **k}; S = M.S; P = Pose(S); w = q["wild"]; sn = lambda f, p: math.sin(2 * math.pi * (t * f + p)); P.root("t0", ry(q["yaw"]) @ rz(q["roll"]) @ rx(-q["pitch"]), S["t0"]["head"] + np.asarray(q["core"], float))
    for i, b in enumerate(("t1", "t2", "t3")): P.turn(b, ry(q["twist"] / 3) @ rx(-q["bend"][i] + w * .9 * sn(1, -.12 * i)) @ rz(q["lean"] / 3 + w * 1.0 * sn(1, .2 - .14 * i)))
    for i, b in enumerate(M.cr): P.turn(b, rx(-q["crest"][0] / 6 + w * (2 + 1.3 * i) * sn(1, -.11 * i)) @ rz(q["crest"][1] / 6 + w * (2 + 1.6 * i) * sn(1, .3 - .13 * i)))
    if M.crown: P.turn("jaw", rx(-min(46, 6 + .5 * q["gape"][1] + 5 * max(0, sn(2, .3))))); P.turn("skull", ry(8 * sn(1, .3)) @ rz(5 * sn(1, .1)))
    for i in range(3): g = q["gape"][i] * (.72 if M.crown else 1) + (28 * (.8, 1.1, .8)[i] if M.crown else 0) + w * 1.6 * sn(2, .17 * i); P.turn(f"lip{i}R", ry(max(0, g))); P.turn(f"lip{i}L", ry(-max(0, g)))
    for nm, rows in (("l", M.legs), ("a", M.arms)):
        for k_, (row, R0, d0) in enumerate(rows):
            p = P.seat(row[0]); o = np.array(q[f"{nm}{k_}"], float); o[1] = max(o[1], 4.6); g = V(o[0] - p[0], 0, o[2] - p[2]); g = unit(unit(g) * .7 + (P.R[S[row[0]]["par"]] @ d0) * (1, 0, 1) * .6); air = o[1] > 12; bd = BEND[k_] if nm == "l" else ARM4[k_][3]; amp = w * (3.4 if nm == "a" else 1.6) * air
            Q, miss = arch(p, o + amp * V(sn(1, .21 * k_), .8 * sn(1, .4 + .3 * k_), .7 * sn(1, .7 + .17 * k_)), g, GR[nm][k_], bd + q["side"] + .08 * sn(1, .18 * k_)); P.miss[row[-1]] = max(0., float(miss)); s0, s1 = np.cross(d0, V(0, 1, 0)), np.cross(g, V(0, 1, 0))
            for j, b in enumerate(row): a, c = R0[j + 1] - R0[j], Q[j + 1] - Q[j]; P.H[b] = Q[j].copy(); P.R[b] = frame(c, np.cross(s1, c)) @ frame(a, np.cross(s0, a)).T
    return P
def tkey(ks, n): f = np.array([k[0] for k in ks], float); v = np.array([np.asarray(k[1], float) for k in ks]); return Pc(f, v, axis=0)(np.clip(np.arange(n), f[0], f[-1])) if len(ks) > 1 else np.repeat(v, n, 0)
W4 = lambda k, x=0, z=0: (REST4[f"l{k}"][0] + x, REST4[f"l{k}"][2] + z)
def tact(M, n, travel=None, steps=(), end=None, **tr):
    K = {}
    for k, v in tr.items(): s = REST4[k]; v = list(v); v = ([(0, s)] if v[0][0] > 0 else []) + v; v = v + ([(n - 1, s)] if v[-1][0] < n - 1 and end is None else []); K[k] = tkey(v, n)
    T = tkey(travel, n) if travel else np.zeros(n); out = []
    for i in range(n):
        F = {}
        for k in range(6):
            if f"l{k}" in K: continue
            p = np.array(W4(k), float); h = 0.
            for q, a, b, xz, up in steps:
                if q == k and i >= a: u = min(1, (i - a) / (b - a)); u = u * u * u * (10 - 15 * u + 6 * u * u); p = p + (np.array(xz, float) - p) * u; h = up * math.sin(math.pi * u) if u < 1 else 0
            F[f"l{k}"] = (p[0], 4.6 + h, p[1] + T[i])
        out.append(tower(M, i / 120, **F, **{k: (float(v[i]) if v.ndim == 1 else tuple(v[i])) for k, v in K.items()}))
    return out, T
IT = lambda T, tell, hits, op, **k: dict(loop=False, travel=T, tell=tell, hits=hits, open=op, **k)
def t_idle(M, n=150):
    """it has no eyes, and still you know where it is looking: the seam turns after you"""
    out = []; g = tkey([(0, (3, 7, 4)), (34, (3, 7, 4)), (46, (10, 20, 9)), (60, (2, 5, 3)), (96, (3, 8, 4)), (108, (16, 30, 14)), (122, (2, 5, 3)), (n - 1, (3, 7, 4))], n); y = tkey([(0, 0), (30, 9), (62, 9), (90, -11), (124, -9), (n - 1, 0)], n); w = lambda p: math.sin(2 * math.pi * (i / n + p))
    for i in range(n): out.append(tower(M, i / n, core=V(1.5 * w(.2), 2.4 * w(0), 0), twist=float(y[i]), gape=tuple(g[i]), a0=tuple(np.add(REST4["a0"], (3 * w(.1), 7 * w(.3), 5 * w(.6)))), a1=tuple(np.add(REST4["a1"], (3 * w(.5), 8 * w(.8), 5 * w(.2))))))
    return out, dict(loop=True, travel=np.zeros(n))
def t_walk(M, n=66, stride=62.0):
    """the tower does not walk; the ground under it does, and it sways"""
    ph = (.00, .52, .36, .86, .70, .20); duty = .68; out = []
    for i in range(n):
        u = i / n; a = 2 * math.pi * u; s, c = math.sin, math.cos; F = {}
        for k in range(6):
            x = (u - ph[k]) % 1; x0, z0 = W4(k)
            if x < duty: F[f"l{k}"] = (x0, 4.6, z0 - stride * duty * .5 + stride * x)
            else: w = (x - duty) / (1 - duty); e = w * w * (3 - 2 * w); F[f"l{k}"] = (x0, 4.6 + 21 * s(math.pi * w), z0 + stride * duty * .5 - stride * duty * e)
        out.append(tower(M, u, **F, core=V(4 * s(a), 2.6 * c(2 * a + .4) - 1, 2 * s(2 * a)), pitch=6 + 1.5 * s(2 * a), roll=2.4 * s(a - .4), bend=(4 + 2 * s(2 * a - .6), 5 + 2 * s(2 * a - 1.2), 6 + 2 * s(2 * a - 1.8)), lean=-8 * s(a - .9), crest=(8 * s(2 * a - 2.2), 22 * s(a - 1.6)), a0=tuple(np.add(REST4["a0"], (0, 5 * s(a), 12 * s(a + 2)))), a1=tuple(np.add(REST4["a1"], (0, 5 * s(a + 1), -12 * s(a + 2))))))
    return out, dict(loop=True, travel=np.arange(n) / n * stride, stride=stride)
def t_sweep(M, n=100):
    """the long arm on its right, from behind, across the whole hall at the height of your belly"""
    Q = [(math.sin(math.radians(g)) * r, y, -math.cos(math.radians(g)) * r) for g, r, y in ((-120, 96, 60), (-84, 112, 26), (-46, 118, 15), (-8, 118, 13), (32, 112, 16), (66, 92, 34))]; P, T = tact(M, n, None, [(0, 28, 40, W4(0, 0, -14), 12), (0, 80, 94, W4(0), 10)], a0=[(18, (-84, 120, 40)), (30, Q[0])] + [(34 + 4 * i, q) for i, q in enumerate(Q[1:])] + [(66, (72, 60, -40)), (82, (-20, 96, -66))], twist=[(28, -34), (50, 36), (66, 28)], lean=[(28, 10), (48, -8)], core=[(28, (6, 0, 6)), (46, (-4, -10, -6)), (62, (-3, -8, -5))], bend=[(28, (0, 0, 0)), (46, (9, 9, 10)), (62, (8, 8, 9))], crest=[(28, (0, -40)), (50, (0, 50))], gape=[(28, (8, 22, 12)), (46, (2, 4, 2))], a1=[(28, (58, 60, -60)), (50, (92, 104, 10)), (70, (88, 96, 4))]); return P, IT(T, (8, 32), [(35, 51, "a05"), (35, 51, "a04")], (58, 86))
def t_crush(M, n=112):
    """two of the arms it stands on go up like doors. Under them it is dark"""
    u = lambda e, k, d: [(0, REST4[f"l{k}"]), (18 + d, (e * 74, 70, -58)), (36 + d, (e * 50, 172, -52)), (46 + d, (e * 46, 176, -50)), (53 + d, (e * 20, 4.6, -112)), (72 + d, (e * 20, 4.6, -112)), (92 + d, (e * 56, 34, -72)), (n - 1, REST4[f"l{k}"])]; P, T = tact(M, n, None, (), l0=u(-1, 0, 0), l1=u(1, 1, 5), core=[(36, (0, 10, 16)), (49, (0, 12, 18)), (56, (0, -18, -10)), (76, (0, -16, -8))], pitch=[(36, -10), (49, -13), (57, 14), (76, 12)], bend=[(40, (-6, -6, -6)), (57, (12, 12, 12)), (76, (10, 10, 10))], crest=[(46, (-30, 0)), (60, (60, 0))], gape=[(36, (14, 26, 14)), (49, (26, 44, 24)), (57, (2, 3, 2))], a0=[(40, (-98, 150, 10)), (58, (-60, 34, -60))], a1=[(40, (98, 150, 10)), (58, (62, 40, -56))]); return P, IT(T, (12, 50), [(50, 55, "l05"), (55, 60, "l15")], (62, 92))
def t_maw(M, n=104):
    """it bows. The whole seam opens, from the belly up to the crown, and it shuts on you like a book"""
    P, T = tact(M, n, None, [(1, 10, 24, W4(1, 6, -10), 12), (1, 84, 98, W4(1), 10)], core=[(24, (0, 8, 12)), (36, (0, 10, 14)), (44, (0, -42, -26)), (62, (0, -40, -24))], pitch=[(24, -6), (36, -9), (44, 42), (62, 40)], bend=[(30, (-8, -9, -8)), (36, (-9, -10, -9)), (44, (24, 26, 20)), (62, (23, 25, 19))], gape=[(20, (20, 30, 18)), (36, (70, 88, 62)), (43, (74, 92, 66)), (46, (0, 0, 0)), (54, (6, 9, 5)), (58, (0, 0, 0)), (72, (18, 24, 14))], crest=[(36, (-50, 0)), (47, (70, 0))], a0=[(30, (-104, 118, -10)), (45, (-44, 14, -82)), (62, (-44, 14, -80))], a1=[(30, (104, 118, -10)), (45, (46, 14, -80)), (62, (46, 14, -78))], a2=[(45, (-66, 22, -22))], a3=[(45, (64, 22, -16))]); return P, IT(T, (10, 38), [(42, 47, "lip1R"), (42, 47, "lip2R")], (50, 84))
def t_scream(M, n=150):
    """it draws itself up, and the seam opens as far as it goes: a wall of fire as high as itself, and it turns"""
    P, T = tact(M, n, None, (), core=[(28, (0, -16, 6)), (48, (0, 18, 0)), (116, (0, 16, 0)), (130, (0, -8, 0))], bend=[(28, (12, 13, 14)), (48, (-5, -5, -4)), (116, (-3, -3, -2)), (130, (10, 10, 10))], twist=[(48, -30), (58, -46), (112, 46), (126, 12)], yaw=[(58, -14), (112, 14)], gape=[(28, (0, 0, 0)), (44, (4, 6, 4)), (54, (84, 104, 76)), (112, (80, 100, 72)), (120, (2, 3, 2)), (134, (20, 28, 16))], crest=[(28, (60, 0)), (52, (-70, 0)), (112, (-66, 0))], a0=[(28, (-50, 40, -50)), (52, (-108, 150, 4)), (112, (-108, 148, 4))], a1=[(28, (52, 44, -48)), (52, (110, 146, 4)), (112, (110, 148, 4))], a2=[(52, (-104, 92, 30)), (112, (-104, 92, 30))], a3=[(52, (100, 96, 32)), (112, (100, 96, 32))]); return P, IT(T, (14, 56), [(58, 112, "fire")], (120, 144))
def t_rain(M, n=128):
    """all free arms into the dark above. Something up there lets go, and what comes down is alive"""
    up = lambda e, z, d, y=196: [(18, (e * 60, 40, z - 30)), (34 + d, (e * 46, y, z)), (44 + d, (e * 52, y - 16, z + 4)), (50 + d, (e * 44, y + 4, z)), (84, (e * 50, y - 6, z)), (100, (e * 80, 90, z))]; P, T = tact(M, n, None, (), a0=up(-1, -24, 0), a1=up(1, -20, 4), a2=up(-1.3, 14, 8, 160), a3=up(1.3, 18, 11, 160), core=[(18, (0, -14, 0)), (38, (0, 12, 0)), (84, (0, 10, 0)), (100, (0, -8, 0))], bend=[(18, (10, 12, 12)), (38, (-7, -8, -8)), (84, (-6, -7, -7)), (100, (8, 9, 10))], crest=[(38, (-60, 0)), (84, (-54, 0))], gape=[(18, (2, 3, 2)), (40, (10, 22, 40)), (84, (10, 24, 44)), (96, (2, 3, 2))]); return P, IT(T, (8, 40), [], (92, 122), sheds=[(50, "a06"), (56, "a16"), (62, "a26"), (68, "a36"), (76, "a06"), (82, "a16")])
def t_gather(M, n=132):
    """it reaches for you from four sides. One of them has you: it is carried to the seam, and the seam opens only as wide as you are"""
    g = lambda e, k, s: [(0, REST4[f"a{k}"]), (16, (e * (112 if s < 20 else 84), 64, -40 if s < 20 else -14)), (24, (e * (116 if s < 20 else 84), 46, -52 if s < 20 else -22)), (34, (e * s, 14, -102 if s < 20 else -58)), (44, (e * s * .7, 16, -96 if s < 20 else -56)), (60, (e * s * .6, 84, -52)), (96, (e * s * .6, 92, -34)), (108, (e * 100, 110, -40))]; P, T = tact(M, n, None, (), a0=g(-1, 0, 9), a1=g(1, 1, 9), a2=g(-1, 2, 40), a3=g(1, 3, 40), core=[(24, (0, 4, 8)), (34, (0, -14, -8)), (60, (0, 4, 4)), (96, (0, 4, 4))], bend=[(24, (-3, -3, -3)), (34, (12, 13, 12)), (60, (2, 4, 6)), (78, (8, 12, 14)), (96, (6, 10, 12)), (106, (-8, -9, -8))], gape=[(34, (4, 6, 3)), (62, (12, 34, 12)), (76, (12, 40, 14)), (80, (2, 6, 2)), (85, (8, 24, 8)), (89, (2, 5, 2)), (94, (8, 26, 8)), (98, (2, 4, 2)), (106, (34, 52, 30))], crest=[(60, (30, 0)), (98, (40, 0)), (108, (-30, 0))]); return P, IT(T, (6, 26), [(30, 37, "grab")], (112, 130), feasts=[80, 89, 98], throws=106)
def t_forest(M, n=160):
    """the free arms go into the floor, and a wood grows out of it round you. (The game raises them where they stand, ring after ring; the place beside the tower stays empty)"""
    d = lambda e, k, x, z, a: [(0, REST4[f"a{k}"]), (a, (e * x, 120, z)), (a + 9, (e * x * .92, 4.6, z)), (118, (e * x * .92, 4.6, z)), (132, (e * x, 90, z)), (n - 1, REST4[f"a{k}"])]; P, T = tact(M, n, None, (), a0=d(-1, 0, 62, -74, 14), a1=d(1, 1, 66, -68, 20), a2=d(-1, 2, 86, 10, 26), a3=d(1, 3, 84, 16, 31), core=[(16, (0, 8, 0)), (42, (0, -16, 0)), (118, (0, -15, 0)), (132, (0, 6, 0))], bend=[(16, (-4, -4, -4)), (42, (12, 13, 14)), (118, (12, 13, 14)), (132, (-4, -5, -5))], gape=[(42, (1, 2, 1)), (116, (1, 2, 1)), (132, (16, 30, 16))], crest=[(42, (50, 0)), (60, (50, 20)), (80, (50, -20)), (100, (50, 20)), (118, (50, 0))]); return P, IT(T, (10, 40), [(60, 64, "ground"), (76, 80, "ground"), (92, 96, "ground"), (108, 112, "ground")], (112, 150), heaves=[40, 56, 72, 88])
def t_rage(M, n=140):
    """the head is dead over there. It stands still for a long time. Then every arm it has goes out at once"""
    f = lambda e, x, y, z: [(50, (e * x * .5, 24, z - 20)), (70, (e * x * .45, 18, z - 20)), (82, (e * x, y, z)), (124, (e * x * .98, y - 6, z))]; P, T = tact(M, n, None, (), a0=f(-1, 112, 168, -30), a1=f(1, 114, 160, -26), a2=f(-1, 112, 106, 34), a3=f(1, 108, 112, 38), core=[(30, (0, 2, 0)), (56, (0, -22, 0)), (72, (0, -24, 0)), (84, (0, 18, 0)), (124, (0, 15, 0))], bend=[(30, (0, 0, 0)), (56, (16, 18, 20)), (72, (18, 20, 22)), (84, (-9, -10, -10)), (124, (-5, -6, -6))], twist=[(30, 24), (50, 24), (62, 0)], gape=[(30, (0, 0, 0)), (72, (0, 0, 0)), (86, (88, 108, 80)), (122, (80, 98, 72))], crest=[(56, (80, 0)), (84, (-80, 0)), (96, (-60, 40)), (108, (-60, -40)), (122, (-50, 0))], wild=[(20, .1), (72, .1), (86, 2.2), (124, 2.2)]); return P, IT(T, (0, 0), [], (0, 0), voice=(86, 124))
def t_stagger(M, n=72):
    P, T = tact(M, n, [(0, 0), (12, -14), (n - 1, -14)], [(4, 2, 14, W4(4, -10, 18), 8), (0, 40, 54, W4(0, 0, 14), 10), (4, 46, 60, W4(4, 0, 14), 8), (1, 50, 64, W4(1, 0, 14), 8), (2, 52, 66, W4(2, 0, 14), 8), (3, 54, 68, W4(3, 0, 14), 8), (5, 56, 70, W4(5, 0, 14), 8)], core=[(8, (-8, -8, 10)), (20, (-12, -20, 8)), (38, (-10, -18, 6))], roll=[(8, 10), (20, 13), (38, 11)], bend=[(7, (-14, -16, -16)), (22, (14, 18, 22)), (38, (12, 15, 18))], lean=[(8, 16), (22, 24), (38, 18)], gape=[(7, (50, 70, 50)), (22, (12, 20, 10))], crest=[(8, (-70, 40)), (22, (80, 30))], a0=[(8, (-104, 130, 10)), (22, (-70, 26, -50))], a1=[(8, (106, 140, 4)), (22, (60, 40, -60))]); return P, IT(T, (0, 0), [], (6, 56))
def t_pant(M, n=100):
    """the tower has sunk back against its own arms, like a drunk against a wall. The seam hangs open, and what is behind it glows and goes out and glows. Now"""
    w = lambda i, p: math.sin(2 * math.pi * (i / n + p)); return [tower(M, i / n, **{f"l{k}": tuple(np.array(REST4[f"l{k}"]) * (1.12, 1, 1.12)) for k in range(6)}, core=V(2, -34 + 2.4 * w(i, 0), 0), pitch=-9, roll=5, bend=(-11 + 2.5 * w(i, .05), -12 + 3 * w(i, .1), -6 + 3 * w(i, .15)), lean=12, gape=(44 + 8 * w(i, .1), 66 + 12 * w(i, .05), 50 + 8 * w(i, 0)), crest=(120, 40), a0=(-74, 4.6, -56), a1=(78, 4.6, -48), a2=(-84, 4.6, 16), a3=(80, 4.6, 22), wild=.5) for i in range(n)], dict(loop=True, travel=np.zeros(n), open=(0, n))
def t_birth(M, n=170):
    """the hump of the third body has closed over him. It swells, and goes on growing upwards"""
    low = lambda k: tuple(np.array(REST4[f"l{k}"]) * (.74, 1, .74)); near_ = lambda e, z: (e * 88, 4.6, z * 1.9); P, T = tact(M, n, None, (), **{f"l{k}": [(0, low(k)), (40 + 9 * j, low(k)), (50 + 9 * j, tuple(np.array(REST4[f"l{k}"]) * (.9, 0, .9) + (0, 40, 0))), (59 + 9 * j, REST4[f"l{k}"]), (n - 1, REST4[f"l{k}"])] for j, k in enumerate((3, 0, 5, 2, 1, 4))}, core=[(0, (0, -38, 0)), (36, (0, -36, 0)), (104, (0, -10, 0)), (124, (0, 14, 0)), (146, (0, 12, 0))], bend=[(0, (34, 38, 30)), (40, (34, 38, 30)), (104, (16, 24, 34)), (126, (-8, -9, -9)), (146, (-4, -5, -5))], lean=[(0, 8), (60, -10), (104, 8), (126, 0)], crest=[(0, (84, 30)), (100, (84, 0)), (128, (-60, 0)), (146, (-40, 0))], gape=[(0, (0, 0, 0)), (118, (0, 0, 0)), (130, (76, 96, 70)), (148, (60, 80, 56)), (156, (4, 6, 4))], a0=[(0, near_(-1, -46)), (92, near_(-1, -46)), (126, (-108, 156, 0)), (146, (-104, 146, 0))], a1=[(0, near_(1, -40)), (98, near_(1, -40)), (128, (108, 152, 0)), (146, (104, 144, 0))], a2=[(0, near_(-1.4, 20)), (98, near_(-1.4, 20)), (128, (-104, 100, 30)), (146, (-100, 96, 30))], a3=[(0, near_(1.4, 26)), (102, near_(1.4, 26)), (130, (100, 104, 32)), (146, (98, 98, 32))]); return P, IT(T, (0, 0), [], (0, 0), voice=(130, 150))
def t_death(M, n=150):
    """nothing holds the ropes together any more"""
    fl = lambda e, x, z: (e * x, 4.6, z); P, T = tact(M, n, None, (), end=1, core=[(14, (0, 12, 4)), (50, (0, 6, 2)), (84, (0, -44, -4)), (n - 1, (0, -48, -4))], bend=[(14, (-10, -12, -12)), (50, (-4, -5, 0)), (66, (12, 14, 18)), (88, (36, 40, 34)), (n - 1, (38, 43, 37))], pitch=[(60, 4), (88, 24), (n - 1, 25)], lean=[(20, 16), (34, -16), (50, 10), (88, 30), (n - 1, 34)], gape=[(12, (90, 110, 84)), (60, (80, 100, 74)), (90, (20, 30, 20)), (n - 1, (46, 60, 40))], crest=[(14, (-90, 0)), (50, (-40, 30)), (92, (60, 50)), (n - 1, (66, 56))], a0=[(16, (-110, 170, 0)), (56, (-104, 150, 0)), (80, fl(-1, 96, -50)), (n - 1, fl(-1, 100, -52))], a1=[(16, (110, 170, 0)), (62, (104, 156, 0)), (86, fl(1, 100, -40)), (n - 1, fl(1, 104, -40))], a2=[(16, (-104, 120, 30)), (72, fl(-1, 90, 30)), (n - 1, fl(-1, 92, 32))], a3=[(16, (104, 120, 30)), (76, fl(1, 88, 36)), (n - 1, fl(1, 90, 38))], **{f"l{k}": [(60, REST4[f"l{k}"]), (90, tuple(np.array(REST4[f"l{k}"]) * (1.18, 1, 1.18))), (n - 1, tuple(np.array(REST4[f"l{k}"]) * (1.2, 1, 1.2)))] for k in range(6)}, wild=[(12, 2.4), (60, 1.6), (90, .3), (n - 1, 0)]); return P, IT(T, (0, 0), [], (0, 0))
def t_fold(M, n=100):
    """empty: what the worms had brought is used up. It sinks into itself, the seam opens like a hand, and lets go of the skull. (The model changes at the end, behind blood: heir.birth goes on)"""
    fl = lambda e, x, z: (e * x, 4.6, z); P, T = tact(M, n, None, (), end=1, core=[(12, (0, 10, 6)), (30, (0, 0, 0)), (60, (0, -40, -2)), (n - 1, (0, -46, -4))], bend=[(12, (-9, -11, -12)), (30, (0, 4, 8)), (60, (20, 26, 24)), (n - 1, (30, 36, 30))], pitch=[(12, -6), (60, 16), (n - 1, 22)], lean=[(12, -14), (30, 14), (60, 4), (n - 1, 4)], gape=[(12, (30, 50, 30)), (34, (4, 6, 4)), (66, (70, 100, 70)), (n - 1, (90, 124, 90))], crest=[(12, (-70, 0)), (60, (70, 30)), (n - 1, (90, 40))], a0=[(12, (-104, 150, 0)), (60, fl(-1, 78, -40)), (n - 1, fl(-1, 74, -36))], a1=[(12, (104, 146, 0)), (64, fl(1, 82, -34)), (n - 1, fl(1, 78, -30))], a2=[(58, fl(-1, 84, 20)), (n - 1, fl(-1, 80, 20))], a3=[(62, fl(1, 80, 26)), (n - 1, fl(1, 76, 26))]); return P, IT(T, (0, 0), [], (12, 100))
def t_spit(M, n=116):
    """his order (2026-12-31, 22:25): it has the skull in it, and "immediately begins the skull feeding and spitting animation". It swallows three times, each time deeper, the arms press; then it bends back, and what it has cooked flies out (picture 75: 2.5 s)"""
    hug = lambda e, x, y, z: [(0, REST4["a0"] if e < 0 else REST4["a1"]), (12, (e * 84, 70, -66)), (22, (e * x, y, z)), (32, (e * (x + 12), y + 16, z)), (40, (e * x, y - 8, z)), (50, (e * (x + 12), y + 14, z)), (58, (e * x, y - 14, z)), (68, (e * 96, 118, 10)), (78, (e * 104, 96, -34)), (96, (e * 84, 60, -44))]
    P, T = tact(M, n, None, (), core=[(10, (0, -14, -8)), (20, (0, 10, 4)), (30, (2, -10, 2)), (40, (-2, 8, 2)), (50, (0, -14, 2)), (60, (0, 4, 6)), (70, (0, 14, 14)), (76, (0, -12, -16)), (90, (0, -10, -8))], pitch=[(10, 15), (20, -4), (58, 2), (70, -13), (76, 17), (90, 12)],
        bend=[(10, (12, 14, 14)), (18, (-2, 8, 14)), (25, (10, -4, 2)), (33, (-3, 11, 0)), (40, (-2, -4, 12)), (47, (13, -4, -2)), (54, (-3, 14, 2)), (61, (-2, -2, 14)), (70, (-9, -11, -11)), (76, (15, 16, 13)), (90, (10, 11, 10))], twist=[(22, 10), (36, -13), (50, 15), (62, 0)], lean=[(26, 7), (40, -8), (54, 9), (66, 0)],
        gape=[(8, (52, 78, 50)), (15, (0, 0, 0)), (26, (4, 24, 8)), (31, (0, 0, 0)), (42, (18, 8, 26)), (47, (0, 0, 0)), (57, (26, 34, 26)), (62, (0, 0, 0)), (71, (0, 2, 4)), (75, (66, 104, 74)), (84, (60, 92, 64)), (98, (10, 16, 8))], crest=[(10, (46, 0)), (24, (-10, 26)), (40, (-10, -26)), (56, (-14, 24)), (70, (-78, 0)), (77, (62, 0)), (92, (40, 0))], a0=hug(-1, 26, 104, -40), a1=hug(1, 26, 112, -40))
    return P, IT(T, (62, 75), [], (78, 108), looses=[75])
TMOVES = dict(birth=t_birth, idle=t_idle, walk=t_walk, sweep=t_sweep, crush=t_crush, maw=t_maw, scream=t_scream, rain=t_rain, gather=t_gather, forest=t_forest, rage=t_rage, stagger=t_stagger, pant=t_pant, death=t_death, spit=t_spit)
GMOVES = {**{k: v for k, v in TMOVES.items() if k not in ("rain", "rage", "death")}, "fold": t_fold}                    # the grown one sends no worms: it is made of them
if __name__ == "__main__":
    from PIL import Image; from moves import sand_, shifted
    M = Tower(); G = sand_(); print("faces", len(M.B.quads), "bones", len(M.S.b), "texels", M.B.texels(), flush=True)
    if sys.argv[1:2] == ["moves"]:
        import multiprocessing as mp; out = Path("/tmp/towerm"); out.mkdir(exist_ok=True)
        def job(name):
            P, x = TMOVES[name](M); n = len(P); T = x["travel"]; bad = {}; [bad.__setitem__(k, max(bad.get(k, 0), round(float(v), 1))) for p in P for k, v in p.miss.items() if v > 2]; I = np.linspace(0, n - 1, 8 if not x["loop"] else 4).round().astype(int); ims = [scene(M.B.quads, shifted(P[i], -T[i] * (not x["loop"])), 145, 7, 1.3, 330, 330, (0, 92, 0), G, 1, (74, 62, 62)) for i in I]; Image.fromarray(np.concatenate(ims, 1)).save(out / f"{name}.png"); return f"{name} {n} short {bad}"
        with mp.get_context("fork").Pool(2) as pool: [print(r, flush=True) for r in pool.imap(job, sys.argv[2:] or TMOVES)]
        sys.exit()
    P = [tower(M, .1), tower(M, .1, gape=(70, 90, 64))]; S = lambda Q, y, p, sc, at, W, H: scene(M.B.quads, Q.bones(), y, p, sc, W, H, at, G if p > 0 else None, 2, (30, 32, 40), (), (150, 90))
    Image.fromarray(np.concatenate([S(P[0], 164, 4, 4.0, (0, 92, 0), 900, 860), S(P[0], 116, 7, 4.0, (0, 92, 0), 900, 860)], 1)).save("/tmp/tower.png"); Image.fromarray(np.concatenate([S(P[0], 176, 2, 8, (0, 108, -8), 600, 860), S(P[1], 168, 2, 8, (0, 108, -8), 600, 860), S(P[1], 24, 10, 4, (0, 92, 0), 900, 860)], 1)).save("/tmp/tower2.png")
