"""Three since 20:20 ("head down, chained from three stumps, wing and tail stumps"): l, r the wings, t the tail.
The chains he hung from: what is left of them on the eyes of both stumps (his word, 2027-01-01, 07:52: "the wing stubs should have hanging chains as that's where it hung from").
links(S, B) adds the bones and the iron; hang(S, moves) lets them fall: a real chain with weight, tied to the eye, that lies on his body and swings with every move. Worked out here once; the game only plays it back."""
from naked import *
N_, PITCH, LEN, WIDE, BAR = 5, 3.7, 5.9, 3.7, 1.15
EYE = STUB + un(STUB - STUB0) * 2.9; UP = un(V(.80, -.40, .45)); E1 = un(np.cross(UP, V(0, 0, 1))); E2 = np.cross(UP, E1);          # UP: the way the links are drawn, outwards and a little down: far from the opposite of anything they ever do
FPS = 20; G = 160.                      # 16 points are one block: 160 a second a second is the weight of the world
TD = un(TAIL[4] - TAIL[3]); TEYE = TAIL[4] + TD * 7.9; TUP = TD; T1 = V(1, 0, 0); T2 = np.cross(TUP, T1)
def side(n):
    """of a chain: its eye, the way it is drawn, two directions across, the bone it is tied to"""
    if n == "t": return TEYE, TUP, T1, T2, "tail4"
    M = np.array((1 if n == "l" else -1, 1., 1)); return EYE * M, UP * M, E1 * M, E2 * M, "stub_" + n
def links(S, B):
    """drawn standing straight out to the side, where nothing throws a shadow on them; hang() puts them where they belong"""
    for n in "lrt":
        eye_, up_, e1, e2, bn_ = side(n)
        for k in range(N_):
            a = eye_ + up_ * PITCH * k; bn = f"link{k+1}_{n}"; S.add(bn, f"link{k}_{n}" if k else bn_, a, a + up_ * PITCH); w = e2 if k % 2 == 0 else e1; c = a + up_ * PITCH / 2; h, b = (LEN - BAR) / 2, (WIDE - BAR) / 2
            P = [c + up_ * h * y + w * b * x for y, x in ((-1, 0), (-.55, 1), (.55, 1), (1, 0), (.55, -1), (-.55, -1))]; loop = P + [P[0] + (P[1] - P[0]) * .05]
            if k == N_ - 1: loop = [P[2] + up_ * 1.1 + w * .9, P[1], P[0], P[5], P[4] * .6 + P[5] * .4]                        # the last one: torn open
            B.loft(bn, loop, [BAR] * len(loop), iron(.43, 5), sides=4, F=e1 if k % 2 == 0 else e2, solid=False)
OUTWARD = {"l": V(0.856, 0.298, -0.422), "r": V(-0.851, 0.3, -0.431), "t": V(-0.0, 0.06, 0.998)}          # from his stumps to the walls (his word, 21:56): three ways, a third of a round apart. wall_chains.py goes on from there
import fall as FALL
def hang(S, moves, skin=1.3):
    """moves: name -> (frames, seconds, loops). skin: how far beyond his hide the iron lies"""
    if "link1_l" not in S.names(): return moves
    who = "lrt" if "link1_t" in S.names() else "lr"
    f = flesh(); C0 = S["chest"]["head"]; sub = 10; dt = 1 / FPS / sub
    def out(p, P):
        """push a point out of the body: the sculpt is carried by the chest"""
        R, H = P.R["chest"], P.H["chest"]; q = (p - H) @ R + C0; d = f(q) - skin - BAR / 2
        for i in np.where(d < 0)[0]:
            g = np.array([float(f((q[i] + e)[None])[0] - f((q[i] - e)[None])[0]) for e in np.eye(3) * .6]); q[i] = q[i] - un(g + 1e-9) * d[i]
        return (q - C0) @ R.T + H, d < 0
    def step(X, V_, P0, P1, n):
        eye_, _, _, _, bn_ = side(n); a0, a1 = P0.at(bn_, eye_), P1.at(bn_, eye_)
        for i in range(sub):
            a = a0 + (a1 - a0) * (i + 1) / sub; old = X.copy(); va = (a1 - a0) * FPS; V_ = va * .25 + (V_ - va * .25) * .978; V_[:, 1] -= G * dt * down[0]; sp = np.linalg.norm(V_ - va, axis=1, keepdims=True); V_ = va + (V_ - va) * np.minimum(1, 130 / np.maximum(sp, 1e-6)); X = X + V_ * dt
            for _ in range(14):
                X[0] = a
                for k in range(N_ - 1):                                                                # iron links cannot fold back on themselves
                    d = X[k + 2] - X[k]; l = np.linalg.norm(d); g = 1.45 * PITCH
                    if l < g: c = d * (1 - g / max(l, .1)); X[k + 2] -= c * (.5 if k else 1.); X[k] += c * (.5 if k else 0.)
                for k in range(N_): d = X[k + 1] - X[k]; l = np.linalg.norm(d); c = d * (1 - PITCH / l); X[k + 1] -= c * (.5 if k else 1.); X[k] += c * (.5 if k else 0.)
            X, hit = out(X, P1) if n != "t" else (X, X[:, 1] < 1.2); X[:, 1] = np.maximum(X[:, 1], 1.2); X[0] = a; V_ = (X - old) / dt; V_[hit] *= .90
        return X, V_
    def lay(P, X, n):
        _, u0, _, _, bn_ = side(n); R = P.R[bn_]                          # each link turns the shortest way from the one before: no twist, no flip
        for k in range(N_):
            d = un(X[k + 1] - X[k]); v = R @ u0; c = float(np.clip(v @ d, -1, 1)); w = np.cross(v, d); K = np.array(((0, -w[2], w[1]), (w[2], 0, -w[0]), (-w[1], w[0], 0))); R = (np.eye(3) + K + K @ K / max(1 + c, .02)) @ R; U_, _, W_ = np.linalg.svd(R); R = U_ @ W_; P.world(f"link{k+1}_{n}", R)
    down = [1]; rest = {}; order = sorted(moves, key=lambda k: k != "idle")
    for k in order:
        F, sec, loops = moves[k]; down[0] = -1 if k == "hang" else 1          # there they are what he hangs on: they stand straight up
        for n in who:
            M = np.array((1 if n == "l" else -1, 1., 1)); eye_, _, _, _, bn_ = side(n); a = F[0].at(bn_, eye_)
            if k in ("hang", "cut"): X = a + np.array([OUTWARD[n] * PITCH * i for i in range(N_ + 1)]); V_ = X * 0
            elif n in rest: X = rest[n] - rest[n][0] + a; V_ = X * 0
            elif n == "t": X = a + np.array([V(0, -.92, .39) * PITCH * i for i in range(N_ + 1)]); V_ = X * 0
            else: X = a + np.array([V(M[0] * .55, -.55, .62) * PITCH * i for i in range(N_ + 1)]); V_ = X * 0
            for _ in range(60 if n not in rest else 6): X, V_ = step(X, V_, F[0], F[0], n)
            rounds = 3 if loops else 1; rec = []
            for c in range(rounds):
                rec = []
                for i, P in enumerate(F):
                    if k == "hang" or k == "cut" and i < round(FALL.SNAP[n] * FPS): X = P.at(bn_, eye_) + np.array([OUTWARD[n] * PITCH * j for j in range(N_ + 1)]); V_ = X * 0; rec.append(X.copy()); continue          # still held: drawn tight towards the wall
                    X, V_ = step(X, V_, F[i - 1] if i else (F[-1] if loops and c else F[0]), P, n); rec.append(X.copy())
            z = len(F); w_ = 10
            if loops:                                                                                 # the end runs into the beginning
                for j in range(w_): t = (j + 1) / (w_ + 1); rec[z - w_ + j] = rec[z - w_ + j] * (1 - t * t * (3 - 2 * t)) + (rec[0] - rec[0][0] + rec[z - w_ + j][0]) * t * t * (3 - 2 * t)
            elif n in rest:
                for j in range(w_): t = (j + 1) / w_; rec[z - w_ + j] = rec[z - w_ + j] * (1 - t * t * (3 - 2 * t)) + (rest[n] - rest[n][0] + rec[z - w_ + j][0]) * t * t * (3 - 2 * t)
            if k == "idle": rest[n] = rec[0].copy()
            for P, x in zip(F, rec): lay(P, x, n)
    return moves
