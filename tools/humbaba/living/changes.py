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
# ---- his word (2026-12-30): the bones stay on the ground until the tethers pick them
THREADS = 34
def threads(G):
    """thin tethers of shadow, each one bone that stretches from the pool to what it holds. Children of `away`: whatever move does not show them has them hidden"""
    for k in range(THREADS):
        B = Body(); r = lambda v, th: 1 + .16 * math.sin(v * 23 + k); B.loft(f"thr{k}", [(0, 0, 0), (0, 5, 0), (0, 10, 0)], [1.9, 1.0, .7], PH.dark(), None, 4, (0, 0, -1), solid=False, form=r); B.paint(); G.add(f"thr{k}", "away", (0, 0, 0)); G.q[f"thr{k}"] += B.quads
def tether(foot, top):
    d = top - foot; L = max(.05, float(np.linalg.norm(d))); y = d / L if L > .06 else V(0, 1, 0); x = unit(np.cross(y, V(.02, 0, 1))); return np.stack((x, y, np.cross(x, y)), 1), foot, (1.0, L / 10, 1.0)
HID = (np.eye(3), np.zeros(3), 1e-3)
def foot_of(c, r=17.0): d = V(c[0], 0, c[2]); L = float(np.linalg.norm(d)); return d * min(.72, r / max(L, 1e-6)) + V(0, .2, 0)
def taken(c, i, t0, take=15):
    """a piece that is drawn in: held down at first, up with a pull, over to the middle, and under. -> how far it has gone, share of the tether"""
    g = mj(i, t0 - 7, t0); a = mj(i, t0, t0 + take); down = mj(i, t0 + take * .55, t0 + take + 7) ** 1.3; up = 7 * math.sin(math.pi * min(1.0, a * 1.25)) if a < .8 else 0.0; return V(-c[0] * a, up - 52 * down, -c[2] * a), g, a, down
def lying(G):
    """whole pieces: bone -> number of its piece"""
    def piece(b):
        while b and G.owner.get(b, -1) < 0: b = G.par.get(b)
        return G.owner[b] if b else -1
    return piece
def left_over(last, G2, M3):
    """what the third body has no use for: an arm and a leg. -> piece -> middle, when it is taken"""
    piece = lying(G2); has = {q.bone for q in M3.B.quads}; of = {}
    for b in last:
        if G2.q.get(b): of.setdefault(piece(b), []).append(b)
    out = [j for j, bs in of.items() if not any(b in has or any(b.startswith(h_ + "_") for h_ in has) for b in bs)]; C = {j: np.mean([last[b][0] @ G2.piv[b] + last[b][1] for b in of[j]], 0) for j in out}; out.sort(key=lambda j: float(np.hypot(C[j][0], C[j][2]))); return {j: (C[j], 44 + 26 * k / max(1, len(out) - 1)) for k, j in enumerate(out)}
def handed(last, G2, M3, n=100, swap=17):
    """the second body's part of it: everything lies as it fell. What the third is made of changes hands without moving; the rest is fetched later"""
    piece = lying(G2); L = left_over(last, G2, M3); out = []
    for i in range(n):
        W = {}
        for b, v in last.items():
            j = piece(b)
            if j in L: c, t0 = L[j]; d, *_ = taken(c, i, t0); W[b] = (v[0], v[1] + d, *v[2:])
            else: W[b] = v if i < swap else (v[0], v[1], (1e-3,) * 3)
        out.append(W)
    return out
def fetched(last, G, n=62):
    """the third body's bones, before the fourth climbs out: the tethers take them one by one, the nearest first, and pull them under"""
    piece = lying(G); of = {}
    for b in last:
        if G.q.get(b) and not b.startswith(("thr", "seg", "stilt", "pool", "wisp")): of.setdefault(piece(b), []).append(b)
    C = {j: np.mean([last[b][0] @ G.piv[b] + last[b][1] for b in bs], 0) for j, bs in of.items()}; o = sorted(C, key=lambda j: float(np.hypot(C[j][0], C[j][2]))); T0 = {j: 9 + 24 * k / max(1, len(o) - 1) for k, j in enumerate(o)}; out = []
    for i in range(n):
        W = {b: ((v[0], v[1] + taken(C[piece(b)], i, T0[piece(b)])[0], *v[2:]) if piece(b) in C else v) for b, v in last.items()}
        for k in range(THREADS): W[f"thr{k}"] = HID
        for k, j in enumerate(o[:THREADS]):
            d, g, a, dn = taken(C[j], i, T0[j])
            if g > .02 and dn < .55: f = foot_of(C[j]); W[f"thr{k}"] = tether(f, f + (C[j] + d - f) * g)
        out.append(W)
    return out
def gathered(M2, M3, Sh, G, owner, Pz, secs=4.6, pile=None):
    """pile: (last frame of the second body's fall, its rig): there the bones lie, and there they stay until a tether has hold of them.
    the bones come up and find each other. G, owner: from game.falling of phase 3: which bone of the file belongs to which whole bone"""
    P0 = Pz[0].bones(); start = {n: b for n, b in E_stand(M2).items()}; F = N.Fall(M3, start, 1); Ga = N.Gather(M3, F, Sh, T=secs - .6); out = []; n = round(secs * 20); B0 = F.B0; W2, G2 = pile; X_, R_ = (np.array(q) for q in F.frame(F.secs - .2)); left = left_over(W2, G2, M3)
    for l in range(len(F.names)):
        b = Ga.main[l]
        while b not in W2: b = M3.S[b]["par"]
        if Ga.main[l].startswith(("link", "sword")): continue          # the second body has no such thing: it lies where his own fall would have left it
        D = W2[b][0] @ B0[b][0].T; X_[l] = D @ (F.X0[l] - B0[b][1]) + W2[b][1]; R_[l] = D @ F.R0[l]
    print("   lies high:", [(F.names[l], Ga.main[l], Ga.main[l] in W2, [round(float(q)) for q in X_[l]]) for l in range(len(F.names)) if X_[l][1] > 9 or Ga.main[l] not in W2], flush=True); Ga.rest = (X_, R_); order = np.argsort(Ga.t0); more = list(left.values())
    for i in range(n):
        t = i / 20; P = Pz[(i - n) % len(Pz)]; A_, p, u = Ga.place(P, t); W = {}
        for b in G.names:
            if b in ("away",) or b.startswith(("seg", "thr", "stilt", "pool", "wisp")): continue
            src = b if b in B0 else G.par[b]; r, t0 = B0[src] if src in B0 else W[G.par[b]][:2]; l = owner.get(b, -1)
            if b.endswith("_blade"): k = float(N.sm(t, secs - .55, secs - .1)) * (1 if i % 3 else .15) if t < secs - .1 else 1.0; W[b] = (*W[G.par[b]][:2], (max(.001, k),) * 3); continue
            if l >= 0:
                D = A_[l] @ F.R0[l].T; q = p[l]; W[b] = (D @ r, D @ (t0 - F.X0[l]) + q)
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
        W["away"] = (np.eye(3), np.zeros(3))
        for k in range(THREADS): W[f"thr{k}"] = HID
        free_ = THREADS - len(more)
        for k, l in enumerate(order):                                          # out of the pool to the bone, up with it to its place, and there it lets go
            g = float(N.sm(t, Ga.t0[l] - .4, Ga.t0[l])); e = u[l]
            if g <= .02 or e >= .93: continue
            f = foot_of(X_[l]); W[f"thr{k % free_}"] = tether(f, f + (p[l] - f) * g)
        for k, (c, t0) in enumerate(more):                                     # the arm and the leg he has no use for lie in the second body's file, which began twelve pictures earlier
            d, g, a, dn = taken(c, i + 12, t0)
            if g > .02 and dn < .55: f = foot_of(c); W[f"thr{free_ + k}"] = tether(f, f + (c + d - f) * g)
        out.append(W)
    return out
def E_stand(M): return PH.stand(M)[0].bones()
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
BOLT, STILL = 9, 92                                                      # his word (2026-12-30, 19:22): the flesh goes in a bolt; then he pleads, and is still pleading while he goes to dust
def dying(M, first, n):
    """struck; the bolt takes the flesh off him; what is left goes down on its haunches, holds out the broken sword to you and begs with the other hand, rocking, shaking its head, up into your face, until there is nothing left of it that could"""
    import fight
    out = []
    for i in range(n):
        t = i / FPS; hit = mj(i, 0, BOLT) * (1 - mj(i, BOLT + 8, BOLT + 26)); d = mj(i, BOLT + 9, BOLT + 34); beg = mj(i, BOLT + 24, BOLT + 46); more = mj(i, STILL - 26, STILL + 6); sob = math.sin(t * 7.4) * beg; tr = (.9 * math.sin(t * 31) + .7 * math.sin(t * 47)) * (hit + .45 * beg + .5 * more); no = math.sin(t * 5.2) * beg; reach = .5 + .5 * math.sin(t * 2.9)
        bow = beg * (.5 - .5 * math.cos(t * 2.3)) * (1 - .6 * more)                  # he bows to you and comes up again to see whether it helped
        P = M.body((1.6 * no, -2.6 + 3.5 * hit - 17.5 * d + .8 * sob - 1.5 * bow, 1.5 * hit + 8 * d - 2.5 * more), (-5 + 14 * hit + 15 * d - 9 * bow + tr * .4, 0, 0), (-3 + 7 * hit + 12 * d - 7 * bow, tr * .6, 3 * no), (-3 + 14 * hit + 9 * d - 8 * bow + 1.6 * sob, 4 * no, tr), (-2 + 28 * hit + 10 * d + 6 * bow + 8 * more + 2.5 * sob + tr, 13 * no * (1 - .4 * more), 17 * d + 6 * d * math.sin(t * 1.35)), 4 + 30 * hit + 11 * beg + 7 * sob + 9 * more, ((0, 0, 12 * beg), (0, 0, -12 * beg)))          # shoulders drawn up, the head on one side and never still, always up at you
        for k, e in (("R", -1), ("L", 1)): M.leg(P, k, M.S["foot" + k]["head"] + (e * 3.5, 0, -2 if e < 0 else 3), 7 * hit + 24 * d, -e * 14, 4)
        z = d * .35 + beg * .65; wl0 = V(24, 21, -13) * (1 - hit) + V(34, 32, -6) * hit; wr0 = V(-24, 24, -13) * (1 - hit) + V(-34, 29, -6) * hit
        wl = wl0 * (1 - z) + V(9 - 2 * more + tr * .5, 27 + 3 * reach * beg - 5 * bow + 4 * more + sob, -30 - 6 * reach * beg - 5 * bow - 5 * more) * z; wr = wr0 * (1 - z) + V(-9 + tr * .4, 25 + 1.2 * sob - 5 * bow + 2 * more, -27 - 5 * bow - 2 * more) * z
        M.arm(P, "L", wl, (unit(V(.35, -.3 + .5 * hit, -.7) * (1 - z) + V(-.16, .42, -1) * z), unit(V(.5, .5, -.5) * (1 - z) + V(.12, -1, -.42) * z)), ripple(mixh("splay", "rest", .55 * beg), t * 1.1, 9 + 7 * beg), (.9, -.35, .4)); PH.sword(M, P, wr, V(.22 - .5 * hit, .85, -.35) * (1 - z) + V(.93, .22, -.30) * z, V(-.15, -.5, -.6) * (1 - z) + V(.18, .30, -.95) * z, (-.9, -.3, .4)); M.eyes(P, (0, 30, -90)); out.append(P)
    out = [fight.mixed(M, first, P, ease(i, 0, 7)) if i < 7 else P for i, P in enumerate(out)]; return M.finish(out, False)
# what goes to dust when. Nothing may hang in the air: the begging hand first, the sword hand, the arms up to the shoulders, the head, and then the trunk from above down to the feet
ORDER = dict(handL=(.00, .10), foreL=(.08, .20), upperL=(.17, .28), clavL=(.26, .32), handR=(.13, .23), foreR=(.21, .32), upperR=(.29, .40), clavR=(.38, .44), jaw=(.34, .44), head=(.36, .55), neck2=(.52, .60), neck1=(.57, .66), chest=(.62, .78), spine=(.74, .84), hips=(.80, .90), thigh=(.85, .94), shin=(.90, .97), meta=(.93, .99), foot=(.95, 1.0))
def crumbling(M, sk):
    """for every texel of his bones the moment it goes, 0 to 1"""
    P, q = sk.texel_rest(); names = [str(b) for b in sk.names]; out = np.zeros(len(P)); g = np.random.default_rng(4); which = sk.bone[q]
    for i, b in enumerate(names):
        k = which == i
        if not k.any(): continue
        z = "hand" + b[-1] if b[0] in "ft" and b[1].isdigit() or b.startswith(("ta", "tb", "tc")) else b; o = ORDER.get(z) or ORDER.get(z.rstrip("RL")) or next((v for n, v in ORDER.items() if z.startswith(n)), (.4, .6)); y = P[k, 1]; u = (y.max() - y) / max(1e-6, np.ptp(y))
        if z.startswith(("hand", "fore", "upper", "clav")): S = M.S[b] if b in M.S.b else M.S["hand" + b[-1]]; a = unit(S["tail"] - S["head"]); w = (P[k] - S["head"]) @ a; u = (w.max() - w) / max(1e-6, np.ptp(w))
        out[k] = o[0] + (o[1] - o[0]) * u
    return np.clip(out + .045 * (N._noise(P, 2.4, 1) - .5) + .05 * (N._noise(P, 1.0, 2) - .5) + .03 * (N._noise(P, .34, 3) - .5), 0, .995)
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
SHEETS = (-1, .07, .15, .24, .33, .42, .51, .60, .70, .80, .90, 9.0)
class Remains:
    """the skeleton goes to dust sheet by sheet while he begs on. The sword falls when the hand that held it is gone, the eye when the skull round it is gone: at once, from where they are"""
    FIRST, STEP = 3, 4
    def __init__(s, M, M0, F, hand, skull):
        """F: his poses from the first picture of this file on; hand, skull: when most of either has gone (0 to 1)"""
        s.M, s.B = M, [P.bones() for P in F]; s.eye = Loose(M, M0); s.K = Blade(M); s.gone = s.FIRST + s.STEP * (len(SHEETS) - 2); at = lambda w: next(s.FIRST + s.STEP * (j - 1) for j, e in enumerate(SHEETS) if e >= w); s.drop_h, s.drop_e = at(hand), at(skull); s.n = max(s.gone + 6, s.drop_e + 30)
        k = M.mesh.kind; s.hilt = [q for q, z in zip(M.B.quads, k) if q.bone == "sword" and z != 2]; pts = np.concatenate([[q.o, q.o + q.eu, q.o + q.ev, q.o + q.eu + q.ev] for q in s.hilt]); K = s.K; nrm = np.cross(K.u, K.e); s.hc = pts.mean(0); s.th = float(np.ptp((pts - s.hc) @ nrm)) / 2; s.nrm = nrm; s.links = [q for q in M.B.quads if q.bone.startswith("link")]
    def pose(s, i): return s.B[min(i, len(s.B) - 1)]
    def hilt_at(s, i):
        R0, t0 = s.pose(min(i, s.drop_h))["sword"]; c0 = R0 @ s.hc + t0; t = (i - s.drop_h) / 20
        if t <= 0: return R0, t0
        x, a, _ = bounce(c0, V(-5, 0, -4), t, s.th + .1, (.32, .22)); flat = frame(V(-.75, 0, -.66), V(.66, 0, -.75)) @ s.K.A0.T; flat = flat if (flat @ s.nrm)[1] > 0 else flat; w = mj(0 if a is None else a, 0, .5); air = spin(V(.9, .2, -.4), 170 * min(t, .6)) @ R0; R = between(air, flat, w); return R, x - R @ s.hc
    def eye_at(s, i, target=V(0, 18, -110)):
        R0, t0 = s.pose(min(i, s.drop_e))["head"]; c0 = R0 @ s.eye.c + t0; A0 = frame(s.eye.d, s.eye.up); t = (i - s.drop_e) / 20
        if t <= 0: return R0, t0, c0
        x, a, _ = bounce(c0, V(2.0, 0, -6), t, s.eye.r + .05, (.45, .34)); go = float(np.linalg.norm((x - c0)[[0, 2]])); Rr = spin(np.cross(V(0, 1, 0), unit(V(2.0, 0, -6))), math.degrees(go / s.eye.r) * (1 if a else .5)) @ R0; w = mj(t, .85, 1.4); fin = frame(unit(target - x), V(0, 1, 0)) @ A0.T; R = between(Rr, fin, w); return R, x - R @ s.eye.c, x
    def rest(s): """where both lie in the end"""; return s.hilt_at(s.n + 60), s.eye_at(s.n + 60)
