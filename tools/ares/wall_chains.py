"""THE THREE LONG CHAINS, from what hangs on his stumps (chains.py) to the walls of the chamber (his word, 2027-01-01, 21:56: "the chains need to reach the walls").
Drawn in his own frame, so they stand exactly where he hangs: one to the wall on his left, one to the right, one behind him, a third of a round apart. When one gives way it falls by its own weight, swings against the wall it is fixed to and piles up at its foot, and there it stays.
Body 5 of the pack (install.py): qol:ares_5, clips idle (holding) and cut.   python3 wall_chains.py      writes models/game/wall_chains and prints OUTWARD for chains.py"""
import sys
import moves as MV
from naked import *
import fall, fight, chains, bedrock
from mesh import Quad
from ik import Pose, frame
from types import SimpleNamespace as NS
B_ = 8.                                       # one block in his frame
MID_Z, RC, UP = 4.3 * B_, 42.3 * B_, 34.1 * B_          # the axis of the shaft as he hangs (factory.js BACK), the wall, and how high on it they are bolted
AWAY = {"l": (math.sin(math.radians(60)), -math.cos(math.radians(60))), "r": (-math.sin(math.radians(60)), -math.cos(math.radians(60))), "t": (0., 1.)}
SEG = 15; G = 250.; LAST = 15.          # seconds until they hang still
def wall(n): x, z = AWAY[n]; return V(x * RC, UP, MID_Z + z * RC)
def eyes(P): return {n: P.at(chains.side(n)[4], chains.side(n)[0]) for n in "lrt"}
def line(a, b, sag=.022):
    t = np.linspace(0, 1, SEG + 1)[:, None]; X = a * (1 - t) + b * t; X[:, 1] -= 4 * sag * np.linalg.norm(b - a) * (t[:, 0] * (1 - t[:, 0])); return X
def ring(seed, w=20, h=34):
    """one link, seen flat and seen from its edge"""
    y, x = np.mgrid[0:h, 0:w]; X, Y = (x + .5) / w * 2 - 1, (y + .5) / h * 2 - 1; d = np.maximum(np.abs(Y) * h / w - (h / w - 1), 0); r = np.hypot(X, d); m = (r < .98) & (r > .50); P = np.stack((X * 3, Y * 5, 0 * X + seed * 9.), -1); c = ramp(IRON, .36 + .25 * (fb(P, 2, 331 + seed, 3) - .5) + .30 * (1 - np.abs(r - .74) / .25) * (X < .2)); ru = sm(fb(P, 1.3, 77 + seed, 3), .42, .66); c = mix(c, np.array((108, 52, 24.)) * (.6 + .8 * fb(P, .7, 78 + seed, 2))[..., None], ru * .85); c = np.where(m[..., None], c, np.nan)
    k = 7; E = c[:, :k].copy(); f = ramp(IRON, .30 + .22 * (fb(P[:, :k], 1.6, 91 + seed, 3) - .5)); E = mix(f, (104, 50, 24), ru[:, :k] * .8); E[:2, :2] = E[-2:, -2:] = np.nan; return np.swapaxes(c, 0, 1).astype(np.float32), np.swapaxes(E, 0, 1).astype(np.float32)
def build():
    """in units of the game: 16 a block"""
    MV.SHUT[0] = 7.; S0 = iron_bones(); fall.ORDER[:] = fall.order(S0); P0 = fall.hang(S0)[0]; E = eyes(P0); S = Skeleton(); S.add("root", None, (0, 0, 0), (0, 4, 0)); quads, X0 = [], {}; pics = [ring(i) for i in range(4)]; first = {}
    def face(bone, c, u, l, w, h, pic, key):
        q = Quad(); n = un(np.cross(u, l)); q.o, q.eu, q.ev, q.f, q.bone, q.tex, q.n, q.res, q.two = c - u * w / 2 - l * h / 2, u * w, l * h, None, bone, pic, n, 2., True; q.src = (first[key],) if key in first else None; first.setdefault(key, q); quads.append(q)
    out = {}
    for n in "lrt":
        w = wall(n); d = un(w - E[n]); out[n] = d; a = E[n] + d * chains.PITCH * (chains.N_ - .3); X = line(a, w) * 2; X0[n] = X; k = 0
        for i in range(SEG):
            p, q = X[i], X[i + 1]; dr = un(q - p); L = float(np.linalg.norm(q - p)); b = f"c{n}{i}"; S.add(b, "root", p, q, (0, 1, 0)); s1 = un(np.cross(dr, V(0, 1, 0))); s2 = np.cross(s1, dr); m = max(1, round(L / 13.4)); pitch = L / m
            for j in range(m):
                c = p + dr * pitch * (j + .5); u, v = (s1, s2) if k % 2 == 0 else (s2, s1); A, E_ = pics[k % 4]; face(b, c, u, dr, 10., 17., A, ("a", k % 4)); face(b, c, v, dr, 3.4, 17., E_, ("e", k % 4)); k += 1
        plate = np.swapaxes(np.nan_to_num(ramp(IRON, .30 + .3 * (fb(np.stack([*np.meshgrid(np.arange(32.) / 6, np.arange(32.) / 6), np.zeros((32, 32))], -1), 1.5, 55, 3) - .5))), 0, 1).astype(np.float32); plate[:2] *= 1.3; plate[:, :2] *= 1.3; plate[-2:] *= .5; plate[:, -2:] *= .5; [plate.__setitem__((slice(a_, a_ + 3), slice(b_, b_ + 3)), (150, 150, 152)) for a_ in (4, 25) for b_ in (4, 25)]; x, z = AWAY[n]; nn = V(-x, 0, -z); u = un(np.cross(V(0, 1, 0), nn)); face("root", X[-1] + nn * 2., u, V(0, 1, 0), 36., 36., plate, ("p",))
    return S, NS(quads=quads), X0, out
def iron_bones():
    """only the bones of his iron: no need to draw him"""
    import pickle, os
    if os.path.exists("/tmp/ironS.pkl"): return pickle.load(open("/tmp/ironS.pkl", "rb"))
    import points; S, _ = points.body(); pickle.dump(S, open("/tmp/ironS.pkl", "wb")); return S
def drop(X0):
    """every chain as beads on a string, held at the wall; the other end is let go at its time"""
    n = round(LAST * 20) + 1; out = {}; dt = 1 / 20 / 12; g = G * 2
    for c, X in X0.items():
        X = X.copy(); V_ = X * 0; L = np.linalg.norm(np.diff(X, axis=0), axis=1); t0 = fall.SNAP[c]; rec = []; kick = un(X[-1] - X[0]) * 150
        for i in range(n):
            t = i / 20
            if t <= t0: rec.append(X.copy()); V_[:] = 0; V_[:4] = kick * np.linspace(1, .2, 4)[:, None]; continue          # the strain in it throws the torn end back
            for _ in range(12):
                old = X.copy(); V_ = V_ * (.9975 if t < t0 + 4 else .992); V_[:, 1] -= g * dt; X = X + V_ * dt
                for _ in range(22):
                    X[-1] = X0[c][-1]
                    for k in range(SEG): d = X[k + 1] - X[k]; l = np.linalg.norm(d); e = d * (1 - L[k] / l); w0 = 1. if k + 1 == SEG else .5; X[k] += e * w0; X[k + 1] -= e * (1 - w0)
                H_ = X[:, (0, 2)] - (0, MID_Z * 2); r = np.linalg.norm(H_, axis=1); far = r > (RC - 2.) * 2; far[-1] = False; H_[far] *= ((RC - 2.) * 2 / r[far])[:, None]; X[:, 0], X[:, 2] = H_[:, 0], H_[:, 1] + MID_Z * 2; low = np.where(np.linalg.norm(H_, axis=1) > 35.6 * 16, 4.2 * 16, 1.5); hit = X[:, 1] < low; hit[-1] = False; X[hit, 1] = low[hit]; X[-1] = X0[c][-1]; V_ = (X - old) / dt; V_[hit | far] *= .86
            rec.append(X.copy())
        out[c] = rec
    return out
def posed(S, X):
    P = Pose(S); P.R["root"] = np.eye(3); P.H["root"] = V(0, 0, 0)
    for c, Q in X.items():
        R = None
        for i in range(SEG):
            b = f"c{c}{i}"; d = un(Q[i + 1] - Q[i]); u0 = un(S[b]["tail"] - S[b]["head"]); R0 = np.eye(3) if R is None else R; v = R0 @ u0; w = np.cross(v, d); k = float(np.clip(v @ d, -1, 1)); K = np.array(((0, -w[2], w[1]), (w[2], 0, -w[0]), (-w[1], w[0], 0))); R = (np.eye(3) + K + K @ K / max(1 + k, .02)) @ R0; U_, _, W_ = np.linalg.svd(R); R = U_ @ W_; P.R[b] = R; P.H[b] = Q[i]
    return P
def moves_(S, X0):
    D = drop(X0); return dict(idle=([posed(S, X0)] * 4, .2, True), cut=([posed(S, {c: D[c][i] for c in D}) for i in range(len(D["l"]))], LAST, False))
if __name__ == "__main__":
    S, B, X0, out = build(); M = moves_(S, X0); D = HERE / "models/game/wall_chains"; print(len(B.quads), "faces", len(S.names()), "bones", bedrock.write(D, "ares_wall_chains", S, B, M)); print({k: v.round(3).tolist() for k, v in out.items()}); print({c: [M["cut"][0][-1].H[f"c{c}{i}"].round(0).tolist() for i in (0, 7, 14)] for c in "lrt"})
