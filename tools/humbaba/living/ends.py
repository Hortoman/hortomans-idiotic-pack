"""How each phase ends. Everything is a function of time alone: ask for any moment, in any order, and it is the same every time. All give World(s) for engine.shoot.
    F = Fall(M, bones, seed)      F.at(t)          he falls APART: whole bones let go of each other, hands first, and drop as solid things: weight, bounce, roll, topple, rest. fall_apart(M, pose, t, seed) is the same in one call
    G = Gather(M3, F3, Shade)     G.at(P, t)       the pool forms, stilts rise and lift bone after bone into the pose P (phases.puppet)
    rise(M4, bones, t)                             the shadow takes his shape and runs off him like tar
    Burst(M1, bones).at(t)                         the skin of phase 1 thrown off
    D = Death(M4, M0)             D.at(P, t)       the flesh is drawn off him in strips, upwards; the skeleton that is left is erased texel by texel; the eye goes last; the hilt drops
python3 ends.py fall|gather|rise|burst|death -> SCRATCH/end_<name>.png, a contact sheet"""
import sys, math
import engine as E
from engine import np, nb, World, Mesh, boxes, along, unit, F4, _noise
from moves import *
from scipy.spatial.transform import Rotation as Rot, Slerp
sm = lambda x, a=0.0, b=1.0: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
bones_of = lambda P: P if isinstance(P, dict) else P.bones()
def fit(M, B):
    """the bones of one phase for the body of another: a bone it did not have goes with its parent"""
    B = dict(B)
    for n, b in M.S.b.items():
        if n not in B: B[n] = B[b["par"]]
    return B
# ---- 1. whole bones
def fragments(M, cut=True):
    """face -> bone in the sense of a butcher: skull, half a jaw, a rib, two vertebrae, a hand. -> (label per face, names); -1: what the shadow held, it is gone at once"""
    m = M.mesh; nm = np.array(m.names); lab = np.full(len(m.o), -1); names = []; mid = m.o + (m.eu + m.ev) / 2
    def name(b):
        if b in ("head", "eyeR", "eyeL", "drool1a"): return "skull"
        if b[:4] == "jawR" or b == "drool3a": return "jawR"
        if b in ("jaw", "jawL", "drool2a"): return "jawL"
        if b[:4] == "hand" or (b[0] == "f" and b[1].isdigit()) or b[:2] in ("ta", "tb", "tc"): return "hand" + b[-1]
        if b[:4] == "heel": return "shin" + b[-1]
        if b[:4] == "link": return b
        if b == "sword": return "hilt"
        if b[-1].isdigit() and not b.startswith("neck"): return b.rstrip("0123456789") + str((int(b[-1]) + 1) // 2)          # ropes: two lengths at a time
        return b
    of = [name(b) for b in nm]
    for i in range(len(m.o)):
        n = "hilt" if m.kind[i] in (1, 2) else of[m.bone[i]]
        if m.kind[i] == 4: continue
        if n not in names: names.append(n)
        lab[i] = names.index(n)
    if cut and M.phase in (0, 3):                                             # the bare trunk: every rib for itself, the spine by twos
        for b in ("chest", "spine", "neck1", "neck2"):
            if b not in names: continue
            k = lab == names.index(b); S = M.S[b]; ax = unit(S["tail"] - S["head"]); L = S["L"]; bins = {"chest": 5, "spine": 2}.get(b, 2); long_ = []
            for p in np.unique(m.part[k]):
                q = k & (m.part == p); c = mid[q]; size = np.ptp(c, 0); ext = float(np.linalg.norm(size)); at = c.mean(0)
                if b == "chest" and ext > 6.0: long_.append((q, at)); continue
                j = int(np.clip((at - S["head"]) @ ax / L * bins, 0, bins - 1)); n = f"{b}.{j}"; n in names or names.append(n); lab[q] = names.index(n)
            for i, (q, at) in enumerate(long_): n = f"rib{i}"; names.append(n); lab[q] = names.index(n)
    used = [i for i in range(len(names)) if (lab == i).any()]; new = np.full(len(names) + 1, -1); new[used] = range(len(used)); return new[lab], [names[i] for i in used]          # a name that lost all its faces to its parts is no bone
# who lets go when, from the ends inwards. A name not here goes with the trunk
LET = dict(link=.02, drool=.02, hilt=.05, handL=.00, handR=.12, foreL=.24, tongueR=.2, tongueL=.2, tonguerag=.2, tongue=.36, foreR=.34, gut=.30, gutB=.4, gutC=.5, gutD=.6, cord=.45, jawR=.46, midL=.44, jawL=.60, upperL=.62, skull=.80, upperR=.74, neck2=.90, neck1=.98)
LEGS = dict(foot=1.00, meta=.97, shin=.93, thigh=1.02); CORE = 1.0
@nb.njit(cache=True)
def _sim(X, R, V_, W, out, rel, mass, I, pts, npt, sph, nsp, core, steps, dt, keep, g0, outX, outR, hitT):
    """solid bodies under their own weight on a floor at y 0. rel: when each is let go; core >= 0: until then it rides on that body"""
    n = len(X); off = np.zeros((n, 3)); ro = np.zeros((n, 3, 3)); on = np.zeros(n, nb.boolean); land = 1e9; still = np.zeros(n)
    for i in range(n):
        if core[i] >= 0: c = core[i]; off[i] = R[c].T @ (X[i] - X[c]); ro[i] = R[c].T @ R[i]
    for s in range(steps):
        t = s * dt
        for i in range(n):
            if not on[i]:
                T = rel[i] if rel[i] < 100 else land + rel[i] - 100            # over 100: so long after the trunk has struck the ground
                if core[i] >= 0:
                    c = core[i]
                    if on[c]: d = R[c] @ off[i]; X[i] = X[c] + d; R[i] = R[c] @ ro[i]; V_[i] = V_[c] + np.cross(W[c], d); W[i] = W[c]
                if t < T: continue
                on[i] = True; W[i] = W[i] + np.array([math.sin(i * 7.1), .5 * math.sin(i * 3.3), math.sin(i * 5.7)]) * 1.3; V_[i] = V_[i] + out[i]
            if still[i] > .30: continue
            V_[i, 1] -= g0 * dt; X[i] += V_[i] * dt; w = W[i]; a = math.sqrt(w[0] ** 2 + w[1] ** 2 + w[2] ** 2)
            if a > 1e-6:
                k = w / a; c, q = math.cos(a * dt), math.sin(a * dt); K = np.array([[0., -k[2], k[1]], [k[2], 0., -k[0]], [-k[1], k[0], 0.]]); R[i] = (np.eye(3) + q * K + (1 - c) * (K @ K)) @ R[i]
            Ri = R[i]; Iv = np.ascontiguousarray(Ri) @ np.diag(1 / I[i]) @ np.ascontiguousarray(Ri.T); low = 0.0; m = 0
            for p in range(npt[i]):
                r = Ri @ pts[i, p]; y = X[i, 1] + r[1]
                if y < 0:
                    m += 1; low = min(low, y); v = V_[i] + np.cross(W[i], r); vn = v[1]
                    if land > 1e8 and i == n - 1: land = t; hitT[0] = t
                    if vn < 0:
                        rn = np.cross(r, np.array([0., 1., 0.])); den = 1 / mass[i] + rn @ (Iv @ rn); e = .36 if vn < -28 else 0.0; j = -(1 + e) * vn / den; J = np.array([0., j, 0.]); vt = math.sqrt(v[0] ** 2 + v[2] ** 2)
                        if vt > 1e-4: tx, tz = -v[0] / vt, -v[2] / vt; rt = np.cross(r, np.array([tx, 0., tz])); dn = 1 / mass[i] + rt @ (Iv @ rt); jt = min(.62 * j, vt / dn); J[0] = tx * jt; J[2] = tz * jt
                        V_[i] += J / mass[i]; W[i] += Iv @ np.cross(r, J)
            if m:
                X[i, 1] -= low * .35; V_[i] *= 1 - .9 * dt; W[i] *= 1 - 3.6 * dt; e = V_[i] @ V_[i] + 9 * (W[i] @ W[i]); still[i] = still[i] + dt if e < 14 else 0.0
        for a in range(n):                                                     # they push each other aside, softly: no two bones in one place
            if not on[a]: continue
            for b in range(a):
                if not on[b] or (still[a] > .3 and still[b] > .3) or a == n - 1 or b == n - 1: continue
                for p in range(nsp[a]):
                    ca = X[a] + R[a] @ sph[a, p, :3]
                    for q in range(nsp[b]):
                        cb = X[b] + R[b] @ sph[b, q, :3]; d = ca - cb; L = math.sqrt(d @ d) + 1e-6; o = sph[a, p, 3] + sph[b, q, 3] - L
                        if o > 0:
                            k = d / L; k[1] *= .25; M_ = mass[a] + mass[b]; push = min(o * 9, 30.) * dt * 9; V_[a] += k * push * mass[b] / M_; V_[b] -= k * push * mass[a] / M_
        if s % keep == 0: outX[s // keep] = X; outR[s // keep] = R
class Fall:
    RATE = 120
    def __init__(s, M, pose, seed=0, before=None, dt=.05, secs=6.0, legs=True, g=125.0, wild=1.0):
        """before: the bones dt seconds earlier, for the speed he falls with. legs False: he hangs, nothing of him stands"""
        B = s.B0 = fit(M, bones_of(pose)); before = before and fit(M, before); s.M = M; lab, s.names = fragments(M); s.keep = lab >= 0; W0 = M.mesh.pose(B); k = s.keep; s.lab = lab[k]; s.W = W0.pick(k); s.kind = M.mesh.kind[k]; n = len(s.names); o, eu, ev = (np.asarray(x, float) for x in (s.W.o, s.W.eu, s.W.ev)); C = np.stack([o, o + eu, o + ev, o + eu + ev], 1); rng = np.random.default_rng(seed)
        W1 = M.mesh.pose(before).pick(k).mid() if before is not None else s.W.mid(); v = (s.W.mid() - W1) / dt
        X, V_, mass, I = np.zeros((n + 1, 3)), np.zeros((n + 1, 3)), np.ones(n + 1), np.ones((n + 1, 3)); R = np.tile(np.eye(3), (n + 1, 1, 1)); pts, npt = np.zeros((n + 1, 40, 3)), np.zeros(n + 1, int); sph, nsp = np.zeros((n + 1, 4, 4)), np.zeros(n + 1, int); D = np.random.default_rng(1).normal(size=(38, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); rel = np.zeros(n + 1); core = np.full(n + 1, -1)
        def body(i, P):
            X[i] = (P.min(0) + P.max(0)) / 2; q = P - X[i]; _, _, A = np.linalg.svd(q - q.mean(0), full_matrices=False); A[2] = np.cross(A[0], A[1]); l = q @ A.T; h_ = np.maximum(np.ptp(l, 0) / 2, .5); mass[i] = max(.5, 8 * h_[0] * max(h_[1], .7) * max(h_[2], .7)) ** .8; J = mass[i] / 3 * np.array((h_[1] ** 2 + h_[2] ** 2, h_[0] ** 2 + h_[2] ** 2, h_[0] ** 2 + h_[1] ** 2)); R[i] = A.T; I[i] = J + mass[i] * .15
            q = l; u = np.unique(np.argmax(D @ q.T, 1)); pts[i, :len(u)] = q[u]; npt[i] = len(u); m = min(4, max(1, round(h_[0] / max(h_[1], .8)))); r = max(.5, min(h_[1], h_[2] * 1.4)) * .95; nsp[i] = m
            for a in range(m): sph[i, a] = ((-1 + (2 * a + 1) / m) * h_[0], 0, 0, r)
        key = lambda n_: next((LET[z] for z in sorted(LET, key=len, reverse=True) if n_.startswith(z)), None); trunk = []
        for i, nme in enumerate(s.names):
            f = s.lab == i; body(i, C[f].reshape(-1, 3)); V_[i] = v[f].mean(0); r = key(nme); j = rng.uniform(-.05, .05); leg = next((LEGS[z] for z in LEGS if nme.startswith(z)), None)
            if leg is not None: rel[i] = (leg if legs else .15 + 1.4 * (1.05 - leg)) + j; continue
            if r is None: core[i] = n; trunk.append(i); d = rng.uniform(.02, .30); rel[i] = 100 + (d if nme.startswith("rib") else .10 + d if "." in nme or nme.startswith("clav") else .16 if nme == "hips" else .12 + d); continue
            rel[i] = r * (1 if legs else .8) + j
        f = np.isin(s.lab, trunk) if trunk else np.ones(len(s.lab), bool); body(n, C[f].reshape(-1, 3)); V_[n] = v[f].mean(0); rel[n] = (CORE if legs else .70) if trunk else 99.0
        for i in range(n):                                                    # what hangs on something that falls first goes with it
            if core[i] < 0 and rel[i] > rel[n] + .02 and not any(s.names[i].startswith(z) for z in LEGS): rel[i] = rel[n] + .02
        s.T = rel.copy(); a_ = X[:n] - X[n]; a_[:, 1] = 0; a_ += rng.normal(size=a_.shape) * (3, 0, 3); a_ /= np.maximum(np.linalg.norm(a_, axis=1, keepdims=True), 3.0); s.push = a_ * np.array([rng.uniform(8, 14) if q == 'skull' else rng.uniform(9, 22) if q.startswith(('rib', 'jaw', 'clav')) or '.' in q else rng.uniform(4, 13) for q in s.names])[:, None] * wild; W_ = rng.normal(size=(n + 1, 3)) * .9 * wild; W_[n] = (-.55, .1, .25); V_[:, 1] = np.minimum(V_[:, 1], 5); V_ *= np.minimum(1, 26 / np.maximum(np.linalg.norm(V_, axis=1, keepdims=True), 1e-6)); steps = int(secs * 480); m = steps // 4 + 1; s.X, s.R, hitT = np.zeros((m, n + 1, 3)), np.zeros((m, n + 1, 3, 3)), np.zeros(1); s.X0, s.R0 = X.copy(), R.copy(); s.sphere = sph[:, 0, 3]
        s.off, s.eu, s.ev, s.n = (np.einsum("nji,nj->ni", s.R0[s.lab], q) for q in (o - s.X0[s.lab], eu, ev, np.asarray(s.W.n, float))); _sim(X, R, V_, W_, np.r_[s.push, np.zeros((1, 3))], rel, mass, I, pts, npt, sph, nsp, core, steps, 1 / 480, 4, float(g), s.X, s.R, hitT); s.land = float(hitT[0]); s.secs = secs
    def frame(s, t):
        x = min(max(t, 0) * s.RATE, len(s.X) - 1.001); i = int(x); w = x - i; R = s.R[i] * (1 - w) + s.R[i + 1] * w; a = R[:, :, 0] / np.linalg.norm(R[:, :, 0], axis=1, keepdims=True); b = R[:, :, 1] - a * (a * R[:, :, 1]).sum(1, keepdims=True); b /= np.linalg.norm(b, axis=1, keepdims=True); return s.X[i] * (1 - w) + s.X[i + 1] * w, np.stack((a, b, np.cross(a, b)), 2)
    def at(s, t, down=None):
        """down(centres) -> how deep each has sunk: into the pool"""
        X, R = s.frame(t); Rq, Xq = R[s.lab], X[s.lab].copy(); f = lambda q: np.einsum("nij,nj->ni", Rq, q); gone = np.zeros(len(s.lab), bool)
        if down is not None: d = down(X); Xq[:, 1] -= d[s.lab]; gone = d[s.lab] > 14
        dead = (s.kind == 2) & ((t > .5) | ((t > .12) & (int(t * 24) % 2 == 0)))                  # the blade flickers and is out
        w = s.W; return World(f(s.off) + Xq, f(s.eu), f(s.ev), f(s.n), w.two, w.glow, w.off, w.ni, w.nj, w.tex).pick(~dead & ~gone)
    def dust(s, t):
        """a puff of bone dust where something heavy has just struck"""
        at, h_, c = [], [], []; g = np.random.default_rng(9)
        for i in range(len(s.names)):
            y = s.X[:, i, 1]; v = np.diff(y) * s.RATE; hit = np.nonzero((v[1:] > v[:-1] + 22))[0]
            if len(hit): t0 = (hit[0] + 1) / s.RATE; a = t - t0; u = g.uniform(0, 6.3, 6); q = g.uniform(5, 15, 6); r = g.uniform(3, 11, 6); e = g.uniform(.2, .5, 6)
            if len(hit) and 0 <= a < .7:
                p = s.X[hit[0] + 1, i]; x = np.stack((p[0] + np.cos(u) * q * a, np.maximum(.2, .4 + r * a - 40 * a * a), p[2] + np.sin(u) * q * a), 1); at.append(x); h_.append(e * (1 - a / .7)); c += [(150, 136, 112)] * 6
        return boxes(np.concatenate(at), np.concatenate(h_), c) if at else None
_F = {}
def fall_apart(M, pose, t, seed=0, **k):
    B = bones_of(pose); q = (id(M), seed, round(float(sum(b[1].sum() for b in B.values())), 3))
    if q not in _F: _F[q] = Fall(M, B, seed, **k)
    return _F[q].at(t)
# ---- 2. the shadow picks him up again
class Gather:
    """T: when the last bone is in its place. The bones come up out of the pool where F (his own fall, from the pose the phase before died in) had left them"""
    ORDER = ("hips", "thigh", "spine", "chest", "rib", "neck1", "clav", "upper", "neck2", "skull", "jaw", "shin", "fore", "meta", "tongue", "hand", "foot", "hilt", "link", "cord", "gut", "drool")
    def __init__(s, M, F, Sh, T=3.4, R=34.0, at=(0, 0)):
        s.M, s.F, s.Sh, s.T, s.R, s.c = M, F, Sh, T, R, at; n = len(F.names); rank = [next((i for i, z in enumerate(s.ORDER) if q.startswith(z)), len(s.ORDER)) for q in F.names]; g = np.random.default_rng(2); o = np.argsort(np.array(rank) + g.uniform(-.8, .8, n)); s.t0 = np.empty(n); s.t0[o] = 1.0 + (T - 1.0 - .95) * np.arange(n) / max(1, n - 1); s.dur = .95; m = M.mesh; s.sh = Mesh(Sh.B.quads); s.main = {}
        for i, q in enumerate(F.names): f = np.nonzero(F.lab == i)[0]; b = np.bincount(m.bone[F.keep][f]); s.main[i] = m.names[int(np.argmax(b))] if not q.startswith("hand") else q
        s.held = m.kind == 4; s.rest = None          # rest: where the bones lie, if somebody knows better than F; then they start from there and not from under it
    def pool(s, t): return (s.c[0], s.c[1], s.R * float(sm(t, 0, 1.1)))
    def place(s, P, t):
        """the frame of each fragment now, and how far it is on its way"""
        B = bones_of(P); X, R = s.rest or s.F.frame(s.F.secs); n = len(s.F.names); A = np.empty((n, 3, 3)); p = np.empty((n, 3)); u = np.clip((t - s.t0) / s.dur, 0, 1); w = sm(u) + .10 * np.sin(np.pi * np.clip(u, 0, 1)) * (u > .5); w = np.where(u >= 1, 1.0, np.minimum(w, 1.06))
        for i in range(n):
            Rb, tb = B[s.main[i]]; b0 = s.F.B0[s.main[i]]; c_rest = b0[0].T @ (s.F.X0[i] - b0[1]); R_rest = b0[0].T @ s.F.R0[i]; goal, Rg = Rb @ c_rest + tb, Rb @ R_rest; e = float(w[i]); lift = V(0, -9 + 9 * float(sm(u[i], 0, .25)), 0) if u[i] < 1 and s.rest is None else 0
            if e >= 1 and u[i] >= 1: A[i], p[i] = Rg, goal; continue
            r = Rot.from_matrix(R[i].T @ Rg).as_rotvec(); A[i] = R[i] @ Rot.from_rotvec(r * min(e, 1)).as_matrix(); a = X[i] + lift; q = min(1.0, e); d = goal - a; p[i] = a + V(d[0] * q ** 1.6, d[1] * e, d[2] * q ** 1.6) + V(math.sin(6 * u[i] + i) * 2.5 * (1 - u[i]) * u[i] * 2, 0, 0)
        return A, p, u
    def at(s, P, t, clock=0.0):
        """-> [his bones, the stilts, the threads]"""
        B = bones_of(P); A, p, u = s.place(P, t); m = s.M.mesh; W = m.pose(B); k = s.F.keep; w = W.pick(k); lab = s.F.lab; here = np.zeros((len(s.F.names), 3, 3)); now = np.zeros((len(s.F.names), 3))
        for i in range(len(here)): Rb, tb = B[s.main[i]]; b0 = s.F.B0[s.main[i]]; here[i] = Rb @ b0[0].T @ s.F.R0[i]; now[i] = Rb @ (b0[0].T @ (s.F.X0[i] - b0[1])) + tb
        Q = np.einsum("nij,nkj->nik", A, here)[lab]; f = lambda q: np.einsum("nij,nj->ni", Q, np.asarray(q, float)); alive = (u > 0)[lab]; lit = (m.kind[k] != 2) | (t > s.T - .1) & ((t > s.T + .25) | (int(t * 24) % 2 == 0)); out = [World(f(np.asarray(w.o, float) - now[lab]) + p[lab], f(w.eu), f(w.ev), f(w.n), w.two, w.glow, w.off, w.ni, w.nj, w.tex).pick(alive & lit)]
        T = s.Sh.at(P, clock) if not isinstance(P, dict) else {}; grow = {}
        for j, (b, c, _, _) in enumerate(s.Sh.ties):
            q = f"stilt{j}"; i = next((i for i in range(len(p)) if s.main[i] == b), None)
            if q not in T or i is None: continue
            tip = A[i] @ (s.F.R0[i].T @ (s.F.B0[b][0] @ np.asarray(c, float) + s.F.B0[b][1] - s.F.X0[i])) + p[i]; g = float(sm(t, s.t0[i] - .75, s.t0[i] - .02)); d = tip - s.Sh.feet[j] ; top = s.Sh.feet[j] + d * g + V(math.sin(9 * t + j) * 7, 24 * math.sin(math.pi * g), 0) * (1 - g) * (g > 0); d = top - s.Sh.feet[j]; L = np.linalg.norm(d)
            if g <= .01: T.pop(q); continue
            y = d / max(L, 1e-6); x = unit(np.cross(y, V(0, 0, 1))); T[q] = np.stack((x, d / s.Sh.L0, np.cross(x, y)), 1), s.Sh.feet[j]
            g > .98 and out.append(W.pick(s.held & (m.bone == m.names.index(b))).shift(tip - (B[b][0] @ np.asarray(c, float) + B[b][1])))
        pl = float(sm(t, 0, 1.1)); T.pop("pool", None); T = {a: ((b[0] @ np.diag((pl, pl, pl)), b[1]) if a.startswith("wisp") else b) for a, b in T.items()}; out.append(s.sh.pose(T)); a, b, h_ = [], [], []
        for i in np.nonzero((u > 0) & (u < 1))[0]:                              # a thread of shadow under each bone on its way
            foot = V(p[i][0] * .75 + 2 * math.sin(i), 0, p[i][2] * .75 + 2 * math.cos(i)); q = [foot * (1 - x) + p[i] * x + V(math.sin(x * 5 + t * 6 + i), 0, math.cos(x * 4 + t * 5 + i)) * 1.6 * math.sin(math.pi * x) for x in (0, .25, .5, .75, 1)]; a += q[:-1]; b += q[1:]; h_ += [2.0, 1.5, 1.1, .9]
        if a: out.append(along(a, b, h_, (14, 7, 27)))
        return out
# ---- 3. the shadow becomes him
def tar(M):
    """his body in the paint of the shadow"""
    m = M.mesh
    if not hasattr(m, "_tar"): P, _ = m.texel_rest(); x = .55 * _noise(P * (1, .3, 1), 1.6, 3) + .45 * _noise(P * (1, .4, 1), .7, 8); m._tar = np.c_[E.ramp(((9, 6, 16), (15, 9, 28), (25, 14, 48), (44, 24, 82), (84, 46, 150)), np.clip((x - .15) * 1.15, 0, .99) ** 1.5), m.tex[:, 3]].astype(F4)
    return m._tar
SWELL, HOLD, POUR = 1.5, 1.8, 3.6
def rise(M, pose, t, at=(0, 0, 0)):
    """0..SWELL it wells up out of the pool; ..HOLD it stands, too big; ..POUR it runs off him. -> Worlds"""
    m = M.mesh; W = m.pose(bones_of(pose)); c = W.mid().astype(float); y = c[:, 1]; top = float(np.percentile(y, 99.5)); out = []; mid = np.array((np.median(c[:, 0]), 0, np.median(c[:, 2]))); P, q = m.texel_rest(); g = lambda k, a=1: _noise(c * a, k, 5)
    ht = y / top; front = lambda x, z: 1.12 - 1.24 * float(np.clip((t - HOLD) / (POUR - HOLD - .3), 0, 1)) ** 1.35 + .12 * np.sin(x * .55 + 1) + .09 * np.sin(z * .8 + x * .21) + .05 * np.sin(x * 1.9)
    if t > HOLD: Y = m._ty if hasattr(m, "_ty") else P[:, 1] / P[:, 1].max(); lim = front(P[:, 0], P[:, 2]); clean = Y > lim; T = m.tex.copy(); T[:, 3] *= clean; out.append(m.pose(bones_of(pose), tex=T)); shell = tar(M).copy(); shell[:, 3] = (Y <= lim)
    else: shell = tar(M).copy(); shell[:, 3] = 1
    if t < POUR:
        e = sm(t - ht * .62, 0, SWELL - .62); fat = (1.9 + 1.0 * np.sin(c[:, 1] * .4 - t * 5) * (1 - sm(t, SWELL, HOLD) * .6)) * (1 if t < HOLD else 1 - .55 * sm(t, HOLD, POUR)); blob = 1 + 1.1 * (1 - e) * np.sin(np.pi * np.clip(ht * 1.1, 0, 1)); d = c - mid; pull = .30 + .70 * e; n = np.asarray(W.n, float)
        new = mid + d * np.stack((pull * blob, e ** 1.15, pull * blob), 1) + n * fat[:, None] * (.35 + .65 * e)[:, None]; new[:, 0] += 3.2 * np.sin(y * .13 + t * 4.2) * (1 - e); new[:, 2] += 2.4 * np.cos(y * .16 + t * 3.6) * (1 - e); k = (1.22 + .9 * (1 - e))[:, None]; eu, ev = W.eu * k, W.ev * k; W2 = World(new - (eu + ev) / 2, eu, ev, W.n, W.two, np.zeros(len(e), F4), W.off, W.ni, W.nj, shell); out.append(W2.pick(e > .02))
        r = np.random.default_rng(7); n_ = 150; u = r.integers(0, len(c), n_); p0 = c[u] + n[u] * 2.2; s0 = r.uniform(.2, SWELL, n_)            # what it is made of climbs from the pool
        if t < HOLD: a = np.mod(t * .9 + r.uniform(0, 1, n_), 1); rad = 13 * (1 - a) ** .6 + 3; x = np.stack((mid[0] + np.cos(u + 5 * a) * rad, a * top * .8 * float(sm(t, 0, SWELL)), mid[2] + np.sin(u + 5 * a) * rad * .8), 1); out.append(boxes(x, np.stack((.5 + .7 * (1 - a), 1.2 + 1.6 * (1 - a), .5 + .7 * (1 - a)), 1) * float(1 - sm(t, SWELL, HOLD)) + 1e-3, (13, 7, 25)))
    if t > HOLD:                                                               # drops and long threads that run down and are drunk by the floor
        r = np.random.default_rng(11); n_ = 520; u = r.integers(0, len(c), n_); s0 = HOLD + (POUR - HOLD) * np.clip(1.05 - ht[u], 0, 1) ** .74 * .9 + r.uniform(0, .3, n_); a = t - s0; k = (a > 0); p0 = c[u] + np.asarray(W.n, float)[u] * 1.6; yy = p0[:, 1] - 6 * a - 62 * a * a; k &= yy > .1; L = np.clip(.8 + 5 * a, .8, 3.6) * r.uniform(.5, 1.3, n_); L = np.minimum(L, np.maximum(yy, .1)); w_ = r.uniform(.22, .55, n_)
        if k.any(): x = np.stack((p0[:, 0], np.maximum(yy, L * .5) , p0[:, 2]), 1)[k]; out.append(boxes(x, np.stack((w_[k], L[k], w_[k]), 1), (24, 13, 46)))
    return out
# ---- 4. the skin thrown off
class Burst:
    """scraps of his skin, a handful of faces each, thrown from the middle; and blood"""
    def __init__(s, M, pose, seed=3):
        m = M.mesh; W = m.pose(bones_of(pose)); c = W.mid().astype(float); g = np.random.default_rng(seed); k = (m.kind == 0) & (g.random(len(c)) < .92); s.W = W.pick(k); c = c[k]; cell_ = np.floor(c / 4.6 + g.uniform(0, 1, 3)); _, s.lab = np.unique(np.c_[cell_, m.bone[k]], axis=0, return_inverse=True); s.lab = s.lab.ravel(); n = s.lab.max() + 1; cnt = np.bincount(s.lab); s.c = np.stack([np.bincount(s.lab, c[:, i]) / cnt for i in range(3)], 1); core = np.array((np.median(c[:, 0]), np.median(c[:, 1]) - 4, np.median(c[:, 2]) + 5)); d = s.c - core; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1); s.v = d * g.uniform(45, 125, (n, 1)) + g.normal(size=(n, 3)) * 14 + (0, 26, 0); s.w = g.normal(size=(n, 3)) * 7; b = 420; j = g.integers(0, len(c), b); s.b0 = c[j]; e = c[j] - core; e /= np.linalg.norm(e, axis=1, keepdims=True); s.bv = e * g.uniform(50, 170, (b, 1)) + g.normal(size=(b, 3)) * 18 + (0, 22, 0); s.bh = g.uniform(.25, .8, b); s.bc = np.array(((110, 10, 14), (150, 16, 18), (80, 6, 10), (170, 120, 60)))[g.choice(4, b, p=(.4, .25, .3, .05))]
    def at(s, t):
        if t < 0: return []
        dr = (1 - math.exp(-1.5 * t)) / 1.5; x = s.c + s.v * dr; x[:, 1] -= 62 * t * t; low = x[:, 1] < .7; a = np.where(low, .55, 1.0)[:, None]; tl = t * np.where(low, .75, 1); x[:, 1] = np.maximum(x[:, 1], .5); Q = Rot.from_rotvec(s.w * tl[:, None]).as_matrix(); Q[low] = Q[low] * np.array((1, .12, 1))[None, :, None]; q = Q[s.lab]; f = lambda v: np.einsum("nij,nj->ni", q, np.asarray(v, float)); w = s.W; fade = np.random.default_rng(1).random(len(s.c)) > (t - 1.6) / 1.6; r = np.minimum(1, 1.35 - .12 * t); W = World(f((np.asarray(w.o, float) - s.c[s.lab])) * r + x[s.lab], f(w.eu) * r, f(w.ev) * r, f(w.n), np.ones(len(s.lab), bool), w.glow, w.off, w.ni, w.nj, w.tex).pick(fade[s.lab]); out = [W]
        b = s.b0 + s.bv * dr; b[:, 1] -= 68 * t * t; fl = b[:, 1] < .12; b[fl, 1] = .12; h_ = np.stack((s.bh * np.where(fl, 2.1, 1), s.bh * np.where(fl, .15, 1.5), s.bh * np.where(fl, 2.1, 1)), 1); out.append(boxes(b, h_, s.bc)); return out
# ---- 5. the end of him
def mapped(M0, M4):
    """the bones of phase 0 on the build of phase 4: each one stretched to its place. -> a Mesh with the bone names of M4"""
    m = M0.mesh; S0, S4 = M0.S, M4.S; nm = [str(n) for n in m.names]; fat = dict(chest=1.42, hips=1.42, spine=1.4, neck1=1.4, neck2=1.35, upper=1.3, fore=1.3, thigh=1.3, shin=1.25, meta=1.2, clav=1.2); o, eu, ev, bone, keep = [], [], [], [], []
    for b in range(len(nm)):
        n = nm[b]; k = np.nonzero(m.bone == b)[0]
        if n in ("upperL", "midL", "foreL") or n not in S4.b or not len(k): continue
        def put_(k, n0, n4, mir):
            A, C = S0[n0], S4[n4 if not mir else n4[:-1] + "R"]; b_ = n4[:-1] if n4[-1] in "RL" else n4; w = fat.get(b_, 1.0); T = C["F"] @ np.diag((w, C["L"] / A["L"] if b_ not in ("head",) else 1.0, w)) @ A["F"].T; X = np.diag((-1.0 if mir else 1.0, 1, 1)); o.append((m.o[k] - A["head"]) @ T.T @ X + C["head"] @ X); eu.append(m.eu[k] @ T.T @ X); ev.append(m.ev[k] @ T.T @ X); bone.extend([n4] * len(k)); keep.append(k)
        put_(k, n, n, False)
        if n in ("upperR", "foreR"): put_(k, n, n[:-1] + "L", True)
    k = np.concatenate(keep); r = m.sub(k); r.names = sorted(set(bone)); ix = {n: i for i, n in enumerate(r.names)}; r.bone = np.array([ix[n] for n in bone]); r.o, r.eu, r.ev = np.concatenate(o), np.concatenate(eu), np.concatenate(ev); n = np.cross(r.eu, r.ev); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    mid = r.o + (r.eu + r.ev) / 2; q = np.empty(len(k), int); u = {}                                       # which way is out: away from the middle of its own piece
    key_ = np.array([r.bone[i] * 100000 + r.part[i] for i in range(len(k))]); _, q = np.unique(key_, return_inverse=True); s0 = np.sign(np.einsum("ni,ni->n", np.cross(m.eu[k], m.ev[k]), m.n[k])); fl = np.array([1.0 if not (b_[-1] == "L" and b_[:-1] in ("upper", "fore")) else -1.0 for b_ in bone]); r.n = n * (s0 * fl)[:, None]
    T = [m.tex[a:a + c] for a, c in zip(r.off, r.ni * r.nj)]; r.tex = np.concatenate(T); c = r.ni * r.nj; r.off = np.r_[0, np.cumsum(c)[:-1]]; r.two = r.two.copy(); return r
@nb.njit(cache=True)
def _ribbons(first, count, U, C, T0, N0, S0, t0, speed, wind, now, outC, outT, outS, state, clock):
    """each strip is torn off from its far end; what is loose curls outwards and is drawn up. A strip leaves with the shape it has"""
    for s in range(len(first)):
        a, n = first[s], count[s]; L = U[a + n - 1] + .5; f = (now - t0[s]) * speed[s]
        if f <= 0: continue
        gone = max(0.0, (f - L) / speed[s]); f0 = min(f, L); i = a
        while i < a + n - 1 and U[i + 1] < f0: i += 1
        j = min(i + 1, a + n - 1); w = 0.0 if j == i else min(1.0, max(0.0, (f0 - U[i]) / max(1e-6, U[j] - U[i]))); p = C[i] * (1 - w) + C[j] * w; Td, N, S = T0[i], N0[i], S0[i]; g = min(gone, 3.0); ph = s * 1.7
        p = p + wind[s] * (9 * g + 34 * g * g) + N * 7 * (1 - math.exp(-3 * g)) + np.array([math.sin(3.1 * g + ph), 0., math.cos(2.7 * g + ph)]) * 5 * g; stay = math.exp(-5 * gone); d = 0.0; k = i
        while k >= a:
            want = f0 - U[k]
            while d < want:
                h = min(.5, want - d); q1, q2 = math.exp(-d / 1.6) * stay, math.exp(-((d - 2.5) / 2.6) ** 2) * (.35 + .65 * stay); wv = math.sin(d * .55 - clock * 8 + ph) * min(1.0, d / 6) * .55; D = Td * q1 + N * 1.15 * q2 + wind[s] * (1.15 - math.exp(-d / 4)) + S * wv + N * .5 * math.sin(d * .38 - clock * 6 + ph) * min(1.0, d / 5); D = D / math.sqrt(D @ D); p = p + D * h; d += h
            q1, q2 = math.exp(-d / 1.6) * stay, math.exp(-((d - 2.5) / 2.6) ** 2) * (.35 + .65 * stay); wv = math.sin(d * .55 - clock * 8 + ph) * min(1.0, d / 6) * .55; D = Td * q1 + N * 1.15 * q2 + wind[s] * (1.15 - math.exp(-d / 4)) + S * wv + N * .5 * math.sin(d * .38 - clock * 6 + ph) * min(1.0, d / 5); D = D / math.sqrt(D @ D)
            sd = S0[k] - D * (S0[k] @ D); l = math.sqrt(sd @ sd); sd = sd / l if l > 1e-4 else S; outC[k] = p; outT[k] = D; outS[k] = sd; state[k] = 1 + gone; k -= 1
FLAY = {"f": 0.0, "t": .0, "hand": .16, "fore": .45, "mid": .65, "upper": .95, "foot": .10, "meta": .40, "shin": .60, "thigh": 1.0, "heel": .5, "drool": .0, "tongue": .1, "cord": .45, "gut": .7, "jaw": .55, "head": .85, "neck2": 1.35, "neck1": 1.5, "clav": 1.35, "chest": 1.65, "spine": 1.9, "hips": 2.0}
class Death:
    """0 the first shred lifts; BARE only bones are left; LOOK he sees his hands; ERASE..GONE he is taken out of the world, from the ends inwards; the eye a little longer; the hilt falls"""
    BARE, ERASE, GONE, EYE = 4.3, 6.9, 9.5, 10.4
    def __init__(s, M4, M0, seed=5):
        s.M, m = M4, M4.mesh; nm = np.array(m.names)[m.bone]; s.sk = mapped(M0, M4); g = np.random.default_rng(seed); s.eye = s.last_eye(M4, M0); s.flesh = (m.kind == 0); s.arms = m.kind > 0; k = np.nonzero(s.flesh)[0]; mid = m.o + (m.eu + m.ev) / 2; strips = {}
        for p in np.unique(m.part[k]):                                          # a strip: faces of one piece that lie behind each other along it
            f = k[m.part[k] == p]; b = nm[f[0]]; S = M4.S[b]; ax = unit(S["tail"] - S["head"]); c = mid[f]; q = c - c.mean(0)
            if len(f) > 5: _, sv, A = np.linalg.svd(q, full_matrices=False); ax = A[0] if sv[0] > 1.35 * sv[1] else ax; ax = ax * np.sign(ax @ unit(S["tail"] - S["head"]) or 1)
            u = q @ ax; x = unit(np.cross(ax, V(.3, 1, .2))); y = np.cross(ax, x); an = np.arctan2(q @ y, q @ x); r = np.median(np.hypot(q @ x, q @ y)); n = int(np.clip(round(2 * math.pi * r / 3.2), 1, 9)); j = np.floor((an + math.pi) / (2 * math.pi) * n + .5).astype(int) % n
            for z in np.unique(j):
                h_ = f[j == z]; o = np.argsort(-u[j == z]); h_ = h_[o]; v = -np.sort(-u[j == z]); cut = [0]
                for i in range(1, len(h_)): v[i - 1] - v[cut[-1]] < -19 and cut.append(i)
                for a, e in zip(cut, cut[1:] + [len(h_)]): strips[len(strips)] = (h_[a:e], v[a] - v[a:e], ax)
        s.idx = np.concatenate([a for a, _, _ in strips.values()]); s.count = np.array([len(a) for a, _, _ in strips.values()]); s.first = np.r_[0, np.cumsum(s.count)[:-1]]; s.U = np.concatenate([u for _, u, _ in strips.values()]) + .5; s.ax = np.repeat(np.array([a for *_, a in strips.values()]), s.count, 0); n = len(strips)
        rank = lambda b: next((FLAY[z] for z in sorted(FLAY, key=len, reverse=True) if b.startswith(z)), 1.2); first_b = nm[s.idx[s.first]]; s.t0 = np.array([rank(str(b)) for b in first_b]) + g.uniform(0, .75, n) ** 1.0; along_ = np.array([np.linalg.norm(mid[i] - M4.S[str(b)]["tail"]) for i, b in zip(s.idx[s.first], first_b)]); s.t0 += np.clip(along_ / 40, 0, .4); s.speed = g.uniform(15, 26, n); w = np.stack((g.normal(.25, .22, n), np.full(n, 1.0), g.normal(.30, .18, n)), 1); s.wind = w / np.linalg.norm(w, axis=1, keepdims=True); s.torn_at = np.full(len(m.o), 0.0); s.torn_at[s.idx] = np.repeat(s.t0, s.count) + s.U / np.repeat(s.speed, s.count)
        from scipy.spatial import cKDTree; sm_ = s.sk.o + (s.sk.eu + s.sk.ev) / 2; d, i = cKDTree(mid[s.idx]).query(sm_, k=4); s.seen_at = np.min(s.torn_at[s.idx][i], 1); hd = np.array(s.sk.names)[s.sk.bone]; s.seen_at[(d[:, 0] > 5)] = .9
        P, q = s.sk.texel_rest(); nb_ = hd[q]; far = np.array([{"hand": .0, "f": -.05, "t": -.05, "fore": .20, "upper": .44, "foot": .02, "meta": .10, "shin": .22, "thigh": .42, "clav": .56, "hips": .58, "spine": .64, "chest": .66, "neck1": .74, "neck2": .78, "head": .80, "jaw": .72}[next(z for z in ("hand", "fore", "upper", "foot", "meta", "shin", "thigh", "clav", "hips", "spine", "chest", "neck1", "neck2", "head", "jaw", "f", "t") if b.startswith(z))] for b in s.sk.names])
        F = np.array([[*M4.S[b]["head"], *unit(M4.S[b]["tail"] - M4.S[b]["head"]), M4.S[b]["L"]] for b in s.sk.names])[s.sk.bone[q]]; al = np.clip(((P - F[:, :3]) * F[:, 3:6]).sum(1) / F[:, 6], 0, 1); s.when = far[s.sk.bone[q]] + .20 * (1 - al) + .13 * (_noise(P, 2.4, 1) - .5) + .10 * (_noise(P, 1.0, 2) - .5) + .05 * (_noise(P, .34, 3) - .5); s.when = (s.when - s.when.min()) / np.ptp(s.when); s.hilt = None
    def last_eye(s, M4, M0):
        """the yellow eye that opened on the post, in the same socket"""
        import gibbet; e = Mesh(gibbet.Eye(M0).B.quads); A, C = M0.S["head"], M4.S["head"]; T = C["F"] @ A["F"].T; e.o = (e.o - A["head"]) @ T.T + C["head"]; e.eu, e.ev, e.n = e.eu @ T.T, e.ev @ T.T, e.n @ T.T; e.names = ["head"]; e.bone[:] = 0; e.glow[:] = .95; return e
    def erased(s, t): return float(np.clip((t - s.ERASE) / (s.GONE - s.ERASE), 0, 1)) ** 1.15 * 1.02 if t > s.ERASE else -1.0
    def drop_at(s): return s.ERASE + .42 * (s.GONE - s.ERASE) * .62
    def at(s, P, t, hold=None):
        """P: his pose now; hold: his bones at the moment the hand lets the hilt go (drop_at)"""
        B = bones_of(P); m = s.M.mesh; out = []; W = m.pose(B); k = s.idx; w = W.pick(k); C = w.mid().astype(float); n = len(k)
        if t < s.BARE + 2.2:
            Rb = np.array([B[b][0] for b in m.names]); T0 = np.einsum("nij,nj->ni", Rb[m.bone[k]], s.ax); N0 = np.asarray(w.n, float); T0 -= N0 * (T0 * N0).sum(1, keepdims=True); l = np.linalg.norm(T0, axis=1, keepdims=True); a_ = np.asarray(w.ev, float); T0 = np.where(l > .25, T0 / np.maximum(l, 1e-6), a_ / np.linalg.norm(a_, axis=1, keepdims=True)); S0 = np.cross(T0, N0); oC, oT, oS, st = C.copy(), T0.copy(), S0.copy(), np.zeros(n)
            _ribbons(s.first, s.count, s.U, C, T0, N0, S0, s.t0, s.speed, s.wind, float(t), oC, oT, oS, st, float(t)); oN = np.cross(oS, oT); A = np.stack((S0, T0, N0), 2); Q = np.einsum("nij,nkj->nik", np.stack((oS, oT, oN), 2), A); Q[st == 0] = np.eye(3); f = lambda v: np.einsum("nij,nj->ni", Q, np.asarray(v, float)); z = np.clip(1.7 - (st - 1) * .72, 0, 1)[:, None] ** .5 * np.where(st > 0, 1, 1)[:, None]; z[st == 0] = 1; eu, ev = f(w.eu) * z, f(w.ev) * np.where(st[:, None] > 0, 1.08, 1) * z; W2 = World(oC - (eu + ev) / 2, eu, ev, f(w.n), np.asarray(w.two) | (st > 0), w.glow, w.off, w.ni, w.nj, w.tex); out.append(W2.pick(z[:, 0] > .02))
            g = np.random.default_rng(int(t * 20)); live = np.nonzero((st >= 1) & (st < 1.05))[0]                       # blood is drawn up as well
            if len(live): j = g.choice(live, min(110, len(live))); a = g.uniform(0, 1, len(j)); out.append(boxes(C[j] + (oC[j] - C[j]) * a[:, None] + g.normal(size=(len(j), 3)) * 1.2, g.uniform(.15, .42, len(j)), (128, 12, 16)))
        e = s.erased(t)
        if e < 1:
            sk = s.sk
            if t < s.BARE: v = t > s.seen_at; out.append(sk.pose(B, v))
            elif e < 0: out.append(sk.pose(B))
            else:
                T = sk.tex.copy(); T[:, 3] *= s.when > e; rim = (s.when > e) & (s.when < e + .020); T[rim, :3] = (214, 214, 226); out.append(sk.pose(B, tex=T))          # one texel wide it is already colourless
        if t > 1.3 and t < s.EYE: out.append(s.eye.pose(B, (np.arange(len(s.eye.o)) % 7 / 7 > (t - s.EYE + .12) / .12)))
        td = s.drop_at(); arm = s.arms
        if t < td: v = arm & ((m.kind != 2) | (t < s.BARE - .6) | ((t < s.BARE) & (int(t * 24) % 3 > 0))); out.append(m.pose(B, v))
        else: out.append(s.loot(hold or B).at(t - td))
        return out
    def loot(s, B):
        if s.hilt is None:
            m = s.M.mesh; k = m.kind == 1; c = m.kind == 3; q = object.__new__(type(s.M)); q.phase, q.S, q.mesh = 9, s.M.S, m.sub(k | c); q.mesh.names = m.names; s.hilt = Fall(q, B, 4, legs=False, secs=5.0, wild=2.0); 
        return s.hilt
# ---- looking at it
def lamps(t, sky=0.0): return [E.fire(x, z, E.flicker(i, t)) for i, (x, z) in enumerate(E.FIRES)] + [E.moon()]
def stage(t): return E.ruins() + sum((E.campfire(i, t, 1) for i in range(4)), [])
def sheet(name, fn, times, cam=None, size=(480, 300), cols=5):
    """fn(t) -> (Worlds, pool)"""
    import time; from PIL import Image, ImageDraw
    G = Image.new("RGB", (size[0] * cols, size[1] * -(-len(times) // cols))); d = ImageDraw.Draw(G); t0 = time.time()
    for i, t in enumerate(times): W, pool = fn(t); im = E.shoot(stage(t) + W, cam or E.Cam((0, 17, -92), (0, 30, 0)), lamps(t), size, 2, t, pool, map_=512); G.paste(Image.fromarray(im), (i % cols * size[0], i // cols * size[1])); d.text((i % cols * size[0] + 6, i // cols * size[1] + 4), f"{t:.2f}", fill=(255, 255, 255))
    G.save(E.SCRATCH / f"end_{name}.png"); print(name, round((time.time() - t0) / len(times), 2), "s a picture", flush=True)
def main(what):
    import phases
    for w in what:
        if w == "fall":
            for ph in (2, 3): M = E.cast(ph); P = phases.stand(M)[0] if ph == 2 else phases.puppet(M)[0]; F = Fall(M, P.bones(), 1, legs=ph == 2); print(ph, len(F.names), "bones, trunk lands", round(F.land, 2)); sheet(f"fall{ph}", lambda t: ([F.at(t), F.dust(t)], (0, 0, 0 if ph == 2 else 24)), np.r_[np.linspace(0, 2.4, 13), 3, 4.5])
        if w == "gather": M2, M = E.cast(2), E.cast(3); P0 = phases.stand(M2)[0].bones(); Pz = phases.puppet(M); Sh = phases.Shade(M); F2 = Fall(M2, P0, 1); F = Fall(M, P0, 1); G = Gather(M, F, Sh); sheet("gather", lambda t: ([F2.at(5, down=lambda X: 18 * sm(t - np.hypot(X[:, 0], X[:, 2]) / 60, .3, 1.0))] + G.at(Pz[int(t * 20) % 80], t, t), G.pool(t)), np.linspace(0, 4.2, 15))
        if w == "rise": M = E.cast(4); P = phases.lord(M); sheet("rise", lambda t: (rise(M, P[int(t * 20) % 80], t), (0, 0, 32 * (1 - float(sm(t, 3.0, 4.2))))), np.linspace(.1, 4.0, 15))
        if w == "burst": M, M2 = E.cast(1), E.cast(2); P = phases.stand(M)[0].bones(); P2 = phases.stand(M2)[0].bones(); b = Burst(M, P); sheet("burst", lambda t: ([M2.mesh.pose(P2)] + b.at(t), (0, 0, 0)), np.linspace(.0, 2.4, 10))
        if w == "death": M, M0 = E.cast(4), E.cast(0); P = phases.lord(M)[0]; D = Death(M, M0); print(len(D.count), "strips"); sheet("death", lambda t: (D.at(P, t), (0, 0, 0)), np.r_[np.linspace(0, 5, 15), np.linspace(D.ERASE + .2, D.GONE, 8), D.EYE - .3, D.EYE + .5])
if __name__ == "__main__": main(sys.argv[1:] or ["fall", "gather", "rise", "burst", "death"])
