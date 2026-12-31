"""THE LAST OF EVERY CRIPPLE: the bolt takes his flesh, the bare bones look up at you once more and hold out what they have left, and go to dust while they beg. One end for each of the 15 states, on the same two bodies the whole one ends in (game.last): `dying` and `erased`.
The flesh leaves by one layer for all (`peel`): every strip flies off from its own bone, whichever way the bone lies."""
from limbs import *
import limbs as LB, changes as CG
H1 = 1e-3; BOLT = 8; N1 = 58
def family(S, b0):
    out = [b0]; [out.append(b) for b in S.names() if S[b]["par"] in out and b not in out]; return out
def bend(P, S, b0, R):
    """turns a bone about its joint, and all that hangs on it"""
    c = P.H[b0].copy()
    for b in family(S, b0):
        if b in P.R: P.R[b] = R @ P.R[b]; P.H[b] = c + R @ (P.H[b] - c)
def pleading(M, m, P0, n):
    """from the last picture of his death on: struck, stripped, and then the head comes up"""
    S = M.S; out = []; back = 1 if P0.H["head"][2] < P0.H["chest"][2] + 3 else -1; a = arms(m); tr_ = lambda i, k: k * (math.sin(i * 1.9) + .6 * math.sin(i * 3.1))
    f = V(0, 0, -1) @ TILT.T @ P0.R["head"].T; f = P0.R["head"] @ TILT @ V(0, 0, -1); goal = unit(V(.05, .30, -1)); ax = np.cross(f, goal); an = math.degrees(math.atan2(np.linalg.norm(ax), f @ goal)); ax = ax if np.linalg.norm(ax) > .02 else V(1, 0, 0)
    T = held_keys([(0, (0, 0, 0)), (2, (22, 26, 0)), (9, (10, 14, 0)), (16, (-3, 0, 0)), (24, (0, 0, 0)), (34, (5, 0, .55)), (44, (3, 0, .85)), (58, (5, 0, 1)), (84, (2, 0, .9)), (n + 99, (0, 0, .7))], n); T = spring(T, 2.4, .34)
    for i in range(n):
        P = Pose(S); P.R, P.H = dict(P0.R), dict(P0.H); P.jaw = getattr(P0, "jaw", (0, 0)); c, h_, u = T[i]; live = mj(i, 20, 40)
        bend(P, S, "chest", rx(back * c + live * tr_(i, .5)) @ rz(live * tr_(i + 3, .4))); bend(P, S, "neck1", spin(ax, min(an, 80) * u * .45)); bend(P, S, "head", spin(ax, min(an, 80) * u * .40) @ rx(back * h_ * .8) @ rz(live * (tr_(i, 1.1) + 9 * math.sin(i * .17))))
        for q in a:
            b = "upper" + q; d = unit(P.at("hand" + q, S["hand" + q]["head"]) - P.H[b]); g = unit(V(SD[q] * .25, .05 + .12 * math.sin(i * .15), -1)); w = u * (.62 if q != holder(m) or len(a) == 1 else .25); x = np.cross(d, g); an2 = math.degrees(math.atan2(np.linalg.norm(x), d @ g)); np.linalg.norm(x) > .02 and bend(P, S, b, spin(x, an2 * w + live * tr_(i, .7)))
        if holder(m) == "J": sword_follow(M, m, P, P0)
        elif holder(m) == "L": sword_follow(M, m, P, P0)
        lo = min(P.H[b][1] for b in ("hips", "chest", "head", "neck1")); lo < 3 and P.H.update({k: v + V(0, 3 - lo, 0) for k, v in P.H.items()}); out.append(P)
    ch = [c for c in M.B.chains]; return M.finish(out, False)
def sword_follow(M, m, P, P0):
    b = "head" if holder(m) == "J" else "hand" + holder(m); R = P.R[b] @ P0.R[b].T; P.R["sword"] = R @ P0.R["sword"]; P.H["sword"] = P.H[b] + R @ (P0.H["sword"] - P0.H[b])
def shown(M, m, P, G):
    dead = LB.bare(M, m); tops = {b for b in dead if M.S[b]["par"] not in dead}; T = P.bones(); w = {b: v for b, v in T.items() if b not in dead and b in G.q}; [w.__setitem__(b, (*T[M.S[b]["par"]], H1)) for b in tops if b in G.q]
    for t_ in tops: [w.__setitem__(b, T[M.S[t_]["par"]]) for b in family(M.S, t_)[1:] if b in dead and b in G.q]          # under it all: where it is, no keys of their own
    return w
def dying(M, G, n_whole):
    C, info, ends = {}, {}, {}; strips = [b for b in G.names if b.startswith("flesh_")]
    for m in LB.ALL16:
        P0 = LB.die_(m)(M)[0][-1]; F = pleading(M, m, P0, N1 + 90); ends[m] = F[N1:]; W = []
        for i, P in enumerate(F[:N1]): w = shown(M, m, P, G); w["blade"] = (*w["sword"][:2], (1.0 if i < BOLT else (.3 if i % 3 else .9) if i < BOLT + 8 else H1,) * 3); w["eye"] = w["head"]; W.append(w)
        C[LB.code(m)] = (W, False); info[LB.code(m)] = dict(seconds=N1 / 20, loop=False, layer="peel", events=[dict(frame=0, what="struck"), dict(frame=BOLT, what="flesh_off"), dict(frame=BOLT + 24, what="begs"), dict(frame=BOLT + 42, what="begs")])
    rg = np.random.default_rng(6); W = []; par = {b: G.par[b] for b in strips}; K = {b: (rg.uniform(0, .05), rg.uniform(3.4, 4.8), rg.uniform(-1, 1, 3), unit(np.mean([q.n for q in G.q[b]], 0) + 1e-3)) for b in strips}
    for i in range(N1):
        w = {b: (np.eye(3), np.zeros(3)) for b in G.names}; t = (i - BOLT) / 20
        for b, (t0, sp, r, o) in K.items():
            u = max(0., t - t0) * sp; c = G.piv[b]
            if u <= 0: w[b] = (np.eye(3), np.zeros(3), 1.0); continue
            Q = spin(unit(np.cross(o, (.3, 1, .2))), -(35 * (1 - math.exp(-6 * u)) + 90 * mj(u, .3, 1.6))) @ spin(o, 140 * r[0] * mj(u, .3, 2)); d = o * (7 * (1 - math.exp(-6 * u)) + 13 * max(0, u - .3)) + r * 7 * max(0, u - .4); k = max(H1, 1 - mj(u, .8, 1.9)); w[b] = (Q, c + d - Q @ c, (k, k, k))
        W.append(w)
    C["peel"] = (W, False); info["peel"] = dict(seconds=N1 / 20, loop=False, hidden=1); return C, info, ends
def erased(M, M0, G, ends, late, tb, skull):
    C, info = {}, {}; pl = lambda p: [round(float(v) * 1.55 / 16, 2) for v in p]
    for m, F in ends.items():
        q = holder(m); hand = np.array([b == "hand" + q or b[0] in "ft" and b[1:2].isdigit() and b[-1] == q for b in tb]) if q != "J" else np.char.startswith(tb.astype(str), "jaw"); X = CG.Remains(M, M0, F, late(hand, .75), late(skull, .8)); W = []
        for i in range(X.n): w = shown(M, m, F[min(i, len(F) - 1)], G); w["sword"] = X.hilt_at(i); w["eye"] = X.eye_at(i)[:2]; W.append(w)
        H_, Ey = X.rest(); k = LB.code(m); C[k] = (W, False); info[k] = dict(seconds=round(X.n / 20, 2), loop=False, coats=[dict(frame=0 if j == 0 else X.FIRST + X.STEP * (j - 1), coat=f"s{j + 1}") for j in range(len(CG.SHEETS))], hilt_at=pl(H_[0] @ X.hc + H_[1]), eye_at=pl(Ey[2]), events=[dict(frame=2, what="begs"), dict(frame=X.drop_h, what="hilt_falls"), dict(frame=X.gone, what="only_the_eye"), dict(frame=X.drop_e, what="eye_falls")] + [dict(frame=X.FIRST + X.STEP * j, what="dust", power=pl(F[min(X.FIRST + X.STEP * j, len(F) - 1)].H[b])) for j, b in enumerate(("head", "neck1", "chest", "chest", "spine", "hips", "hips"))])
    return C, info
