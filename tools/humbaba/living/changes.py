"""What happens between two bodies, and at the end. Frames for game.py: bone -> (R, t[, stretch]), one picture a tick.
    free(M1)  tears both hands off the hilt, drops from the post, stands          opened(M2)  the burst, seen from the body under the skin       Skin(M1, ...)  the skin itself, in rags
    gathered(...)  phase 3 out of the bones of phase 2: the shadow takes them one by one      risen(M4)  phase 4 climbs out of the pool, hand first, and the tar runs off him
    dying(M4)  the flesh is drawn off him; he sees his hands      Remains  then he is rubbed out, and the hilt and the EYE are all that is left lying there: two things to pick up, for two items"""
import ends as N, engine as E, phases as PH, gibbet as GB
from chains import *
from mesh import Quad, Body
def free(M):
    import fight
    F = fight.tears(M, A_idle(M)); T = np.array([-24.0 * mj(i, 26, 46) for i in range(len(F))]); on_spot(F, dict(travel=T)); return F, T
def A_idle(M): return idle(M)[0][0]
def opened(M1, M2):
    import fight
    F, x = burst(M1); s = x["swap"]; return fight.carry(M2, F)[s:], F[s - 1], s
class Skin:
    """phase 1's hide the moment it bursts: rags of it, each a bone, thrown out and down. An entity of two seconds"""
    def __init__(s, M, P, cell=10.5, seed=3):
        B = P.bones(); g = np.random.default_rng(seed); g0, g1 = V(2.6, 51.5, 7.4), V(4.0, 59, 12); near_ = lambda p: float(np.linalg.norm(p - g0 - (g1 - g0) * np.clip((p - g0) @ (g1 - g0) / ((g1 - g0) @ (g1 - g0)), 0, 1))); q = [k for k, z in zip(M.B.quads, M.mesh.kind) if z == 0 and not k.bone.startswith("link") and not (k.bone == "chest" and near_(k.o + (k.eu + k.ev) / 2) < 5.2)]; s.q, C, key = [], [], []
        for a in q:
            R, t = B[a.bone]; b = Quad(); b.o, b.eu, b.ev, b.n, b.tex, b.two, b.res, b.src = R @ a.o + t, R @ a.eu, R @ a.ev, R @ a.n, a.tex, True, a.res, None; s.q.append(b); c = b.o + (b.eu + b.ev) / 2; C.append(c); key.append((*np.floor(c / cell + .3), a.bone in ("head",)))
        C = np.array(C); _, l = np.unique(np.array(key), axis=0, return_inverse=True); s.l = l.ravel(); m = s.l.max() + 1; s.c = np.array([C[s.l == i].mean(0) for i in range(m)]); core = np.median(C, 0) + (0, -4, 5); d = s.c - core; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1); s.v = d * g.uniform(40, 105, (m, 1)) + g.normal(size=(m, 3)) * 12 + (0, 30, 0); s.w = g.normal(size=(m, 3)) * 5; s.end = g.uniform(1.5, 2.3, m); s.n = m
        for b, i in zip(s.q, s.l): b.bone = f"rag{i}"
    def at(s, t):
        from scipy.spatial.transform import Rotation as Rot
        o = {}
        for i in range(s.n):
            f = lambda t: s.c[i] + s.v[i] * (1 - math.exp(-1.5 * t)) / 1.5 - V(0, 62 * t * t, 0); x = f(t); down = x[1] < 1.0; tt = t
            if down:
                a, b = 0.0, t
                for _ in range(18): m = (a + b) / 2; a, b = (m, b) if f(m)[1] > 1.0 else (a, m)
                tt = b; x = f(tt) + s.v[i] * (.10, 0, .10) * (1 - math.exp(-4 * (t - tt))); x[1] = .9
            R = Rot.from_rotvec(s.w[i] * tt).as_matrix(); k = 1.0 - ease(t, s.end[i] - .5, s.end[i]); R = R if not down else between(R, R, 0); fl = 1.0 if not down else .22
            o[f"rag{i}"] = (R, x - R @ s.c[i], (max(1e-3, k),) * 3 if not down else (max(1e-3, k), max(1e-3, k * 1.0), max(1e-3, k)))
        return o
def gathered(M2, M3, Sh, G, owner, Pz, secs=4.0):
    """the bones come up out of the pool and find each other. G, owner: from game.falling of phase 3: which bone of the file belongs to which whole bone"""
    P0 = Pz[0].bones(); start = {n: b for n, b in E_stand(M2).items()}; F = N.Fall(M3, start, 1); Ga = N.Gather(M3, F, Sh, T=secs - .6); out = []; n = round(secs * 20); B0 = F.B0
    for i in range(n):
        t = i / 20; P = Pz[(i - n) % len(Pz)]; A_, p, u = Ga.place(P, t); W = {}
        for b in G.names:
            if b in ("away",) or b.startswith(("seg", "stilt", "pool", "wisp")): continue
            src = b if b in B0 else G.par[b]; r, t0 = B0[src] if src in B0 else W[G.par[b]][:2]; l = owner.get(b, -1)
            if b.endswith("_blade"): k = float(N.sm(t, secs - .55, secs - .1)) * (1 if i % 3 else .15) if t < secs - .1 else 1.0; W[b] = (*W[G.par[b]][:2], (max(.001, k),) * 3); continue
            if l >= 0:
                D = A_[l] @ F.R0[l].T; q = p[l].copy(); q[1] -= (18 + 14 * (u[l] <= 0)) * (1 - float(N.sm(u[l], 0, .30))); W[b] = (D @ r, D @ (t0 - F.X0[l]) + q)
            else: a = G.par[b]; W[b] = (W[a][0] @ B0[a][0].T @ r, W[a][0] @ B0[a][0].T @ (t0 - B0[a][1]) + W[a][1]) if a and a in B0 else (r, t0)
        # the last half second belongs to the pose itself, so that nothing jumps when the idle begins
        full = P.bones(); w = float(N.sm(t, secs - .5, secs - .1))
        if w > 0:
            for b in W:
                s_ = b if b in full else G.par[b]
                while s_ not in full: s_ = G.par[s_]
                R1, t1 = full[s_]; c = G.piv[b]; R = between(W[b][0], R1, w); x = (W[b][0] @ c + W[b][1]) * (1 - w) + (R1 @ c + t1) * w; W[b] = (R, x - R @ c, *W[b][2:])
        pl = float(N.sm(t, 0, 1.1)); S_ = Sh.at(P, (i - n) / 20)
        for nm, (A2, q) in S_.items():
            L = float(np.linalg.norm(A2[:, 1])); R = A2 / np.maximum(np.linalg.norm(A2, axis=0), 1e-9); R[:, 2] = np.cross(R[:, 0], R[:, 1])
            if nm.startswith("stilt"):
                j = int(nm[5:]); bn, c, *_ = Sh.ties[j]; at = W[bn][0] @ np.asarray(c, float) + W[bn][1]; l = owner.get(bn, 0); g = float(N.sm(t, Ga.t0[l] - .75, Ga.t0[l] - .02)); d = (at - q); top = q + d * g + V(math.sin(9 * t + j) * 5, 20 * math.sin(math.pi * g), 0) * (1 - g); d = top - q; L = float(np.linalg.norm(d)); y = d / max(L, 1e-6) if L > .05 else V(0, 1, 0); x = unit(np.cross(y, V(0, 0, 1))); W[nm] = (np.stack((x, y, np.cross(x, y)), 1), q, max(1e-3, L / Sh.L0))
            elif nm == "pool": W[nm] = (R, q, (max(1e-3, pl), 1.0, max(1e-3, pl)))
            else: W[nm] = (R, q, max(1e-3, L * pl))
        out.append(W)
    return out
def E_stand(M): return PH.stand(M)[0].bones()
def dragged(last, G, n=42):
    """what lay on the ground is fetched: a jerk, a halt, a jerk, and under it goes in the middle, the nearest first. Every loose piece moves as one, with all its bones"""
    def piece(b):
        while b and G.owner.get(b, -1) < 0: b = G.par.get(b)
        return G.owner[b] if b else -1
    at = {b: v[0] @ G.piv[b] + v[1] for b, v in last.items()}; own = {b: piece(b) for b in last}; ids = sorted(set(own.values())); C = {j: np.mean([at[b] for b in last if own[b] == j], 0) * (1, 0, 1) for j in ids}; far = {j: float(np.linalg.norm(C[j])) for j in ids}; rank = {j: k / max(1, len(ids) - 1) for k, j in enumerate(sorted(ids, key=lambda j: far[j]))}; out = []
    for i in range(n):
        W = {}
        for b, v in last.items():
            j = own[b]; c = C[j]; t0 = 2 + 16 * rank[j]; a = .5 * mj(i, t0, t0 + 4) + .4 * mj(i, t0 + 8, t0 + 13); down = 50 * mj(i, t0 + 11, t0 + 24) ** 1.2; tug = mj(i, t0, t0 + 3) * (1 - mj(i, t0 + 4, t0 + 8)) + mj(i, t0 + 8, t0 + 11); d = unit(-c) if far[j] > 1 else V(0, 0, 1); ax = np.cross(V(0, 1, 0), d); th = math.radians(-16 * tug); K = np.array(((0, -ax[2], ax[1]), (ax[2], 0, -ax[0]), (-ax[1], ax[0], 0))); Q = np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K
            W[b] = (Q @ v[0], Q @ (v[1] - c) + c * (1 - a) + V(0, 1.5 * tug - down, 0), *v[2:])
        out.append(W)
    return out
def sinks(last, n=26):
    """what lay on the ground goes under, the nearest first: the floor hides it"""
    out = []
    for i in range(n): d = 46 * mj(i, 0, n - 1) ** 1.3; out.append({b: (v[0], v[1] - V(0, d, 0), *v[2:]) for b, v in last.items()})
    return out
TAR = (0, 62, 74, 84, 94, 103, 112)                                      # phase 4: the pictures in which the coat changes: all tar, then less and less of it
def risen(M, n=146):
    """he climbs out of what held phase 3 up: a hand, the sword, the skull, two heaves; then the feet, and he stands up to his whole height for the first time and roars"""
    hm = HOME(M); e = n - 1; K = Blade(M); y0 = -98; B = [(0, (0, y0, 2, -30, 0, 0)), (6, (0, y0, 2, -30, 0, 0)), (15, (3, -52, 0, -14, 0, -8)), (24, (2, -56, 0, -22, 0, 0)), (32, (-2, -50, 0, -24, 0, 6)), (40, (0, -50, 0, -34, 0, 0)), (50, (0, -31, -2, -40, 6, 3)), (56, (0, -34, 0, -40, 3, 0)), (66, (0, -13, 0, -44, -5, -3)), (74, (0, -12, 2, -42, 0, 0)), (90, (0, -7, 5, -38, 2, 0)), (104, (0, -9, 7, -36, 0, 0)), (113, (0, 9, 5, 10, 0, 0)), (128, (0, 9, 5, 9, 0, 0)), (e, hm["body"][0][1])]
    A = Act(M, n, soft=2.0, body=B, chest=[(0, (-10, 0, 0)), (15, (6, 10, -10)), (32, (0, -10, 8)), (40, (-14, 0, 0)), (50, (6, 8, 4)), (56, (-12, 0, 0)), (66, (6, -8, -4)), (76, (-14, 0, 0)), (104, (-22, 0, 0)), (113, (20, 0, 0)), (128, (16, 0, 0)), (e, hm["chest"][0][1])], head=[(0, (0, 0, 0)), (30, (-10, 0, 0)), (44, (20, 0, -14)), (54, (-10, 6, 8)), (68, (22, -6, 6)), (78, (-20, 0, -12)), (104, (-30, 0, 0)), (113, (28, 0, 0)), (128, (22, 0, 0)), (e, (0, 0, 0))], jaw=[(0, 2), (40, 4), (50, 30), (58, 8), (67, 34), (80, 6), (104, 2), (112, 46), (128, 42), (138, 8), (e, 3)], sharp=[(12, 4, .8), (110, 6, .9)], breath=.3, look=(0, 16, -90),
        R=dict(swing=[(0, (10, -70, .4)), (17, (10, -40, .45)), (29, (10, 84, .98)), (36, (10, 70, .96)), (92, (30, -40, .84)), (104, (8, -46, .72)), (113, (96, 20, .97)), (128, (92, 16, .96)), (e, hm["R"]["swing"][0][1])], blade=[(0, (.1, 0, .2, -1)), (17, (.1, 0, .5, -1)), (28, (.1, 0, 1, 0)), (34, (.1, 0, 1, -.2)), (44, (.2, .1, .2, -1)), (92, (.35, .15, .3, -.9)), (104, (.4, .3, -.2, -.9)), (113, (.5, -.3, .9, .1)), (128, (.5, -.3, .9, .1)), (e, hm["R"]["blade"][0][1])]),
        L=dict(swing=[(0, (6, 84, .9)), (14, (4, 86, .99)), (92, (34, -46, .84)), (104, (10, -46, .70)), (113, (98, 24, .97)), (128, (94, 20, .96)), (e, hm["L"]["swing"][0][1])], palm=[(0, (0, -.2, -1)), (14, (0, 0, -1)), (92, (-.6, -.2, .5)), (113, (0, .2, -1)), (128, (0, .2, -1)), (e, (-.6, -.2, .5))], flex=[(0, 0), (e, 8)], fingers=[(0, "limp"), (10, "splay"), (18, "claw"), (28, "claw"), (90, "claw"), (112, "splay"), (128, "splay"), (e, "claw")]))
    def paw(i): Q = ry(-12); al, bk = Q @ unit(V(-.1, -.15 - .25 * mj(i, 60, 86), -1)), Q @ unit(V(0, 1, -.12)); return V(17, 3.2 + 6 * math.sin(math.pi * mj(i, 56, 62)), -25 - 8 * mj(i, 55, 62)), al, bk
    def fist(i): d = unit(V(-.35, .10, -1)); al = unit(V(.25, -1, -.2)); al = unit(al - d * (al @ d)); return K.hand(None, V(-17, 5.0, -27 - 7 * mj(i, 70, 76)) + V(0, 6 * math.sin(math.pi * mj(i, 70, 76)), 0), d, al)
    A.k["L"]["hold"] = [(25, 86, 8, 14, paw)]; A.k["R"]["hold"] = [(40, 88, 8, 14, fist)]; fR, fL = (-12.5, 1.9, 7), (12.5, 1.9, -2); land = dict(L=(66, 78), R=(80, 92)); fin = dict(R=(*hm["feetR"][0][2], hm["feetR"][0][3]), L=(*hm["feetL"][0][2], hm["feetL"][0][3]))
    def feet(P, i):
        for q, sd in (("R", -1), ("L", 1)):
            a, b = land[q]; y = M.S["foot" + q]["head"][1]; x, z, yw = fin[q]; goal = V(x + sd * 2 * (1 - mj(i, 128, 140)), y, z); under = P.seat("thigh" + q) + V(sd * 1.5, -30, 4 + 2 * math.sin(i * .4 + sd)); u = mj(i, a, b); p = under * (1 - u) + goal * u + V(sd * 3, 9, -2) * math.sin(math.pi * u); M.leg(P, q, p, 24 * (1 - u), yw * u, -14)
    A.feet = feet; F = A.run(); ev = [dict(frame=12, what="hand_out"), dict(frame=25, what="hand_down", at="left"), dict(frame=40, what="sword_down", at="right"), dict(frame=48, what="heave"), dict(frame=64, what="heave"), dict(frame=78, what="foot"), dict(frame=92, what="foot"), dict(frame=111, what="roar")]
    return done(M, F, "rise", (0, 110), events=ev, coats=[dict(frame=a, coat=("t%d" % (i + 1)) if i < len(TAR) - 1 else "a") for i, a in enumerate(TAR)])
def pool_at(i, n):
    k = (1 + .03 * math.sin(i * .5)) * (1 - mj(i, 84, 118)); return (ry(i * .6), V(0, 0, 0), (max(1e-3, k), 1.0, max(1e-3, k)))
def tar_sheets(M):
    """six coats of tar over his paint: all of him, then it runs down and off"""
    P, q = M.mesh.texel_rest(); T = N.tar(M); Y = P[:, 1] / np.percentile(P[:, 1], 99.5); f = .12 * np.sin(P[:, 0] * .55 + 1) + .09 * np.sin(P[:, 2] * .8 + P[:, 0] * .21) + .07 * np.sin(P[:, 0] * 1.9) + .05 * np.sin(P[:, 2] * 2.7 + 2); out = []
    for lim in (9, .82, .64, .47, .30, .13): on = (Y < lim + f); on |= (Y < lim + f + .30) & ((np.sin(P[:, 0] * 2.3 + 1.2 * np.sin(P[:, 2])) > .80)); out.append(np.where(on[:, None], T[:, :3], M.mesh.tex[:, :3]))
    return out
# ---- the end
SLOW, WAIT = 1.45, .55                                                    # the flesh goes slower than in the film, and only after a breath
def dying(M, first, n=196):
    """struck, lifted by nothing; when the flesh is gone the blade goes out, he brings both hands before his eye, turns them, and looks up at you"""
    import fight
    out = []
    for i in range(n):
        t = i / FPS; a = float(N.sm(t, .15, 1.0)); b = float(N.sm(t, 5.9, 7.3)); up = float(N.sm(t, 8.6, 9.5)); r = 1 - b; tr = r * a * (.8 * math.sin(t * 31) + .6 * math.sin(t * 47)) * (1 - ease(t, 4.8, 5.8)); arch = a * r
        P = M.body((0, -2.6 + 5.0 * arch + .3 * math.sin(t * 1.7) - 1.5 * b, 1.5 * a), (-5 + 14 * arch + tr * .5, 0, 0), (-3 + 7 * arch, tr, 0), (-3 + 14 * arch - 5 * b, 0, tr), (-2 + 30 * arch - 22 * b + 17 * up + tr, 5 * b * math.sin((t - 7) * 1.5) * (1 - up), 6 * b * (1 - up) + tr), 4 + 36 * arch + 7 * b)
        for k, e in (("R", -1), ("L", 1)): M.leg(P, k, M.S["foot" + k]["head"] + (e * 2.5, 0, -2 if e < 0 else 3), 7 * arch, -e * 12, 4)
        f = P.at("head", h(0, -6, -12)); wob = 1.2 * math.sin(t * 1.9) * b; wl = V(24, 21, -13) * (1 - a) + V(34, 32 + tr, -6) * a; wl = wl * r + (f + V(9.5, -15.0 + wob, -9) + V(3, -5, -3) * up) * b; wr = V(-24, 24, -13) * (1 - a) + V(-34, 29 + tr, -6) * a; wr = wr * r + (f + V(-11.5, -17.5 - wob, -8) + V(-3, -5, -2) * up) * b
        M.arm(P, "L", wl, (unit(V(.35, -.3 + .5 * a, -.7) * r + V(-.18, 1, -.10) * b), unit(V(.5, .5, -.5) * r + V(.25 + .5 * math.sin(t * 1.3) * b, .1, -1) * b)), ripple(mixh("splay", "rest", b), t * .7, 9 + 9 * b), (.9, -.2, .5)); PH.sword(M, P, wr, V(.22 - .5 * a, .85, -.35) * r + V(-.40, .85, -.15) * b, V(-.15, -.5, -.6) * r + V(.55, .35, -.70) * b, (-.9, -.1, .5)); M.eyes(P, (0, 40, -90)); out.append(P)
    out = [fight.mixed(M, first, P, ease(i, 0, 14)) if i < 14 else P for i, P in enumerate(out)]; return M.finish(out, False)
class Loose:
    """the eye, whole, with its root; for when nothing is round it any more"""
    def __init__(s, M4, M0):
        E0 = GB.Eye(M0); A, C = M0.S["head"], M4.S["head"]; T = C["F"] @ A["F"].T; s.d = T @ E0.d; s.r = r = E0.r * 1.02; s.c = C["head"] + T @ (E0.c - A["head"]); up = T @ (TILT @ V(0, 1, 0)); X = unit(np.cross(up, s.d)); Y = np.cross(s.d, X); s.up = Y; B = Body(); c, d = s.c, s.d
        def f(q):
            l = (q.P - c) / r; x, y, z = l @ X, l @ Y, l @ d; m = np.hypot(x, y); col = shade(hexs("8a5a04", "e0a80c", "ffd81e", "fff06a", "fffbd0"), 1.02 - .95 * np.clip(m, 0, 1) ** 1.6 + (smooth(q.P, .4, 903) - .5) * .25) * 1.25; col = put(col, np.abs(x) * 2.6 + np.abs(y) * .62 < .50, np.array((14, 3, 0.)))
            back = shade(hexs("6e4a26", "b99a5c", "e2cf9a", "efe6c4"), .75 + .35 * z + (smooth(q.P, .5, 77) - .5) * .5); vein = np.abs(np.sin(np.arctan2(y, x) * 5 + 2.4 * np.sin(z * 5) + 3 * smooth(q.P, .9, 12))) < .22 + .25 * np.clip(-z, 0, 1); back = put(back, vein, np.array((150, 26, 20.))); return np.where((z > .10)[..., None], col, back)
        k = np.array((-1.0, -.86, -.5, 0, .5, .86, 1.0)); B.loft("eye", [c + d * r * x for x in k], [2 * r * math.sqrt(max(.004, 1 - x * x)) for x in k], mat(f, 9, True), None, 8, Y, solid=False)
        red = mat(lambda q: shade(hexs("3a0a0a", "7c1c18", "b5463a", "d98a70"), .45 + 1.1 * (smooth(q.P, .7, 5) - .5) + .25 * np.sin(q.v * 20)), 5); s.root = c - d * r * .92; B.loft("nerve", [s.root, s.root - d * 1.6 - Y * .3, s.root - d * 3.4 - Y * 1.1 + X * .5, s.root - d * 5.0 - Y * 1.4 + X * 1.4], [1.5, 1.0, .85, .3], red, None, 5, Y, solid=False); B.paint(); s.q = B.quads
        for q in s.q: q.src = None
def bounce(p0, v0, t, floor, e=(.42, .30), g=62.0, roll=5.0):
    """a small heavy thing: falls, bounces twice, rolls out. -> place, seconds since it first touched"""
    x = V(*p0); v = V(*v0); tt = 0.0; first = None; k = 0
    while True:
        T = (v[1] + math.sqrt(max(0, v[1] ** 2 + 4 * g * (x[1] - floor)))) / (2 * g)
        if t - tt < T: d = t - tt; return x + v * d - V(0, g * d * d, 0), (None if first is None else t - first), v
        x = x + v * T - V(0, g * T * T, 0); x[1] = floor; vy = 2 * g * T - v[1]; tt += T; first = tt if first is None else first
        if k == len(e): break
        v = V(v[0] * .6, vy * e[k], v[2] * .6); k += 1
    d = t - tt; s_ = (1 - math.exp(-3 * d)) / 3; return x + V(v[0], 0, v[2]) * .6 * s_, t - first, v * 0
SHEETS = (-1, .08, .20, .33, .46, .59, .71, .82, .92, 9.0)
class Remains:
    """M4's last pose: the skeleton goes sheet by sheet; the hilt drops when the hand that held it goes, the eye hangs there a second longer, looks at you, and falls too"""
    FIRST, STEP, HANG = 12, 8, 20
    def __init__(s, M, M0, P, D):
        s.M, s.P, s.B = M, P, P.bones(); s.eye = Loose(M, M0); s.K = Blade(M); s.gone = s.FIRST + s.STEP * (len(SHEETS) - 2); s.drop_h = s.FIRST + s.STEP * 2 + 2; s.drop_e = s.gone + s.HANG; s.n = s.drop_e + 58
        k = M.mesh.kind; s.hilt = [q for q, z in zip(M.B.quads, k) if q.bone == "sword" and z != 2]; pts = np.concatenate([[q.o, q.o + q.eu, q.o + q.ev, q.o + q.eu + q.ev] for q in s.hilt]); K = s.K; nrm = np.cross(K.u, K.e); s.hc = pts.mean(0); s.th = float(np.ptp((pts - s.hc) @ nrm)) / 2; s.nrm = nrm; s.links = [q for q in M.B.quads if q.bone.startswith("link")]
    def hilt_at(s, i):
        R0, t0 = s.B["sword"]; c0 = R0 @ s.hc + t0; t = (i - s.drop_h) / 20
        if t <= 0: return R0, t0
        x, a, _ = bounce(c0, V(-17, 5, -9), t, s.th + .1, (.32, .22)); flat = frame(V(-.75, 0, -.66), V(.66, 0, -.75)) @ s.K.A0.T; flat = flat if (flat @ s.nrm)[1] > 0 else flat; w = mj(0 if a is None else a, 0, .55); air = spin(V(.9, .2, -.4), 240 * min(t, .75)) @ R0; R = between(air, flat, w); return R, x - R @ s.hc
    def eye_at(s, i, target=V(0, 18, -110)):
        R0, t0 = s.B["head"]; c0 = R0 @ s.eye.c + t0; A0 = frame(s.eye.d, s.eye.up); cur = R0 @ s.eye.d; lk = unit(target - c0); w = mj(i, s.gone - 26, s.gone - 14); d = unit(cur * (1 - w) + lk * w); R = frame(d, V(0, 1, 0)) @ A0.T if w > .99 else between(R0, frame(lk, V(0, 1, 0)) @ A0.T, w); t = (i - s.drop_e) / 20
        if t <= 0: c = c0 + V(0, .5 * math.sin(max(0, i - s.gone) * .35), 0); return R, c - R @ s.eye.c, c
        x, a, _ = bounce(c0, V(5.0, 3, -15), t, s.eye.r + .05, (.45, .34)); go = float(np.linalg.norm((x - c0)[[0, 2]])); Rr = spin(np.cross(V(0, 1, 0), unit(V(5.0, 0, -15))), math.degrees(go / s.eye.r) * (1 if a else .5)) @ R; w = mj(t, 1.35, 2.1); fin = frame(unit(target - x), V(0, 1, 0)) @ A0.T; R = between(Rr, fin, w); return R, x - R @ s.eye.c, x
    def rest(s): """where both lie in the end"""; return s.hilt_at(s.n + 60), s.eye_at(s.n + 60)
