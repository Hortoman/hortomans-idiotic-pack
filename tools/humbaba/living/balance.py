"""Weight. After a move is drawn once, this asks: where is his centre of mass, which feet and hands carry him, and could a body of six metres do that without falling over? Then it moves the hips until it could, and draws again.
    settle(act, poses) -> per picture: hips shift (x, z), so that the point his weight presses on stays near what carries him. Because the correction is melted over time both ways, he shifts his weight BEFORE a foot lifts, as an animal must
    thuds(act) -> a spring that gives when a foot, a hand or a blow comes down: hips drop, knees take it, chest later, head last
Gravity: 62 units are 6 metres. Physics is only a judge: what is meant to be impossible (phase 3, held by stilts) is left alone"""
import numpy as np, math
from scipy.ndimage import gaussian_filter1d
G = 101.0
MASS = {"hips": 17, "spine": 10, "chest": 24, "neck1": 3, "neck2": 3, "head": 8, "jaw": 1.5, "thigh": 7, "shin": 3, "meta": 1.4, "foot": 1.0, "upper": 4.2, "mid": 2.5, "fore": 2.8, "hand": 2.0, "sword": 2.2}
def com(M, P):
    w, c = 0.0, np.zeros(3)
    for b in M.S.b:
        m = MASS.get(b) or MASS.get(b[:-1] if b[-1] in "RL" else b)
        if not m or b not in P.R: continue
        c += m * (P.H[b] + P.tail(b)) / 2; w += m
    return c / w
def ramp(i, a, b, k=5.0):
    """how much a foot that lands at a and leaves at b carries: grows after it lands, is gone before it leaves"""
    f = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else x * x * (3 - 2 * x)
    return f((i - a + 1) / k) * f((b - i + 1) / k)
def feet_of(A):
    """what carries him at each picture: [(place x, z, how much)]"""
    out = []
    for i in range(A.n):
        s = []
        for q in "RL":
            for a, b, p, *_ in A.k["feet" + q]:
                w = ramp(i, a if a > 0 else -99, b if b < 900 else 1999)
                if w > 0: s.append((p[0], p[1] - 2.0, w))
        out.append(s)
    return out
def hands_of(A, F, out):
    """a hand low on the ground and still carries too"""
    M = A.M; n = len(F); y = {q: np.array([min(P.tail(g[-1])[1] for g in M.B.hands[q].fingers) for P in F]) for q in "RL"}; p = {q: np.array([np.mean([P.tail(g[1]) for g in M.B.hands[q].fingers], 0) for P in F]) for q in "RL"}
    for q in "RL":
        v = np.r_[np.linalg.norm(np.diff(p[q][:, [0, 2]], axis=0), axis=1), 0]
        for i in range(n):
            w = max(0, 1 - max(0, y[q][i] - 1.2) / 1.6) * max(0, 1 - v[i] / 1.6)
            if w > .05: out[i].append((p[q][i][0], p[q][i][2], w * .8))
    return out
def settle(A, F, free=4.5, most=10.0, loop=False, sup=None):
    M = A.M; n = len(F); C = np.array([com(M, P) for P in F]); s = sup or hands_of(A, F, feet_of(A)); mode = "wrap" if loop else "nearest"
    S = np.array([np.sum([(x * w, z * w) for x, z, w in q], 0) / max(1e-6, sum(w for *_, w in q)) if q and sum(w for *_, w in q) > .15 else (np.nan, np.nan) for q in s], float)
    ok = ~np.isnan(S[:, 0]); ix = np.arange(n)
    if ok.sum() < 3: return np.zeros((n, 2))
    S = np.stack([np.interp(ix, ix[ok], S[ok, j], period=n if loop else None) for j in (0, 1)], 1); c = gaussian_filter1d(C[:, [0, 2]], 1.6, axis=0, mode=mode); acc = np.gradient(np.gradient(c, axis=0), axis=0) * 400
    if loop: acc = (np.roll(c, -1, 0) - 2 * c + np.roll(c, 1, 0)) * 400
    press = c - np.clip(C[:, 1:2] / G * acc, -9, 9); e = S - press; r = np.linalg.norm(e, axis=1, keepdims=True); span = np.array([max([math.hypot(a[0] - b[0], a[1] - b[1]) / 2 * min(1, a[2], b[2]) for a in q for b in q] or [0]) for q in s])[:, None]; give = free + .45 * span
    fix = e * np.maximum(0, 1 - give / np.maximum(r, 1e-6)); return gaussian_filter1d(np.clip(fix, -most, most), 3.4, axis=0, mode=mode)
def off(A, F, sup=None, loop=False):
    """for the report: how far, on the average and at worst, his weight presses outside of what carries him"""
    f = settle(A, F, sup=sup, loop=loop, most=99); r = np.linalg.norm(f, axis=1); return round(float(r.mean()), 1), round(float(r.max()), 1)
def thuds(A, F=None):
    """(n, 3): hips y, chest nod, head nod"""
    n = A.n; ev = [(a, min(2.4, .32 * h_)) for q in "RL" for a, _, _, _, h_ in A.k["feet" + q] if 0 < a < n and h_ > 0] + list(A.k.get("thud", ())); Y = np.zeros((n, 3)); per = n if A.loop else None
    for f, s in ev:
        for i in range(n):
            t = (i - f) % n if per else i - f
            if t < -1: continue
            g = lambda t, w, d: 0.0 if t < 0 else math.sin(2 * math.pi * t / w) * math.exp(-t / d)
            Y[i] += (-s * 1.9 * g(t, 9.0, 4.0), -s * 2.2 * g(t - 1.2, 10, 4.5), s * 2.6 * g(t - 2.4, 11, 5.0))
    return Y
