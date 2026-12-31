"""Every part feels the others. Takes a drawn move, gives it back with weight: joints are springs that come late and overshoot, a head that is thrown pushes the shoulders the other way, a foot that lands runs up the neck,
jaws that shut kick the skull, two necks that meet shove each other, tongue, cord, tail and the small arm hang in all of it. Feet stay where they stand: legs give instead."""
import math
import numpy as np
from scipy.spatial.transform import Rotation as Rot
import moves as V
from moves import IX, NAMES, PAR, PIV, TAG, FPS, mul, mat
SUB = 4; h = 1 / FPS / SUB
CH = [f"nk{i}" for i in range(11, -1, -1)] + ["hd"]; TL = ["tl0", "tl1", "tl2"]
FREQ = {**{n: 15.5 - .55 * k for k, n in enumerate(CH)}, "tl0": 9., "tl1": 7.5, "tl2": 6.5, "bd0": 17., "bd2": 17., "bd3": 15.}; W = np.array([FREQ.get(n, 0) for n in NAMES]) * 2.55; Z = np.array([.42 if n in TL else .60 for n in NAMES]); FREE = W > 0
conj = lambda q: q * (-1, -1, -1, 1)
def vec(q): q = q * np.where(q[..., 3:] < 0, -1, 1); s = np.linalg.norm(q[..., :3], axis=-1, keepdims=True); return q[..., :3] * np.where(s > 1e-8, 2 * np.arctan2(s, q[..., 3:]) / np.maximum(s, 1e-8), 2.)
def rot(v): a = np.linalg.norm(v, axis=-1, keepdims=True); return np.concatenate((v * np.where(a > 1e-8, np.sin(a / 2) / np.maximum(a, 1e-8), .5), np.cos(a / 2)), -1)
def points(s):
    R = s.world(); P = [None] * len(NAMES)
    for i in range(len(NAMES)): P[i] = s.p if PAR[i] < 0 else P[PAR[i]] + R[PAR[i]] @ (PIV[i] - PIV[PAR[i]])
    return np.array(P), R
SNOUT = PIV[IX["hd"]] + V.F0 @ np.array((0, 0, -52.))
def react(F, loop, joined=("body", "neck"), k=1., grip=1.):
    """F: states [{1: right, -1: left}, ...] at 20 a second. joined: what both halves still share. grip: how hard two necks push"""
    n = len(F); order = list(range(n)) * (3 if loop else 1); keep = len(order) - n if loop else 0; sides = [s for s in (1, -1) if s in F[0]]; one = "neck" in joined
    q = {s: F[0][s].q.copy() for s in sides}; om = {s: np.zeros((len(NAMES), 3)) for s in sides}; r = {s: np.zeros(3) for s in sides}; rv = {s: np.zeros(3) for s in sides}; rt = {s: np.zeros(3) for s in sides}; rw = {s: np.zeros(3) for s in sides}; wt = {s: np.zeros(3) for s in sides}; wv = {s: np.zeros(3) for s in sides}
    tip = {s: [np.zeros(3)] * 3 for s in sides}; drag = {s: np.zeros(3) for s in sides}; old = {}; out = []; ji = [IX[c] for c in CH]
    for step, i in enumerate(order):
        prev = F[order[step - 1]] if step else F[i]; kick = {s: np.zeros((len(NAMES), 3)) for s in sides}; push = {s: np.zeros(3) for s in sides}; spin = {s: np.zeros(3) for s in sides}; now = {}
        for s in sides:
            a, b = prev[s], F[i][s]; P, R = points(b); now[s] = P; hd = P[IX["hd"]] + R[IX["hd"]] @ (SNOUT - PIV[IX["hd"]]); t = tip[s]; tip[s] = [hd if step == 0 else t[1], hd if step == 0 else t[2], hd]; t = tip[s]; acc = np.clip((t[2] - 2 * t[1] + t[0]), -42, 42)          # units a tick, a tick
            push[s] -= acc * (.95 if one else .55); lever = t[2] - b.p; spin[s] -= np.cross(lever, acc) * .000105 * (1 if one else .6)
            drag[s] = drag[s] * .55 + acc * .45
            for v0, v1, m in ((a.arm[0], b.arm[0], 1.), (a.leg[0], b.leg[0], .8)):          # a foot that comes down
                fall = v0[1] - v1[1]
                if v1[1] < 5.6 and fall > .9: g = min(fall, 14) * m; push[s] += (0, -1.7 * g, 0); spin[s] += np.array((.0045 * (1 if v1 is b.arm[0] else -1), 0, .0035 * s)) * g; kick[s][ji[:7], 0] += .20 * g; kick[s][[IX[x] for x in TL], 0] -= .35 * g
            dj = a.jaw - b.jaw
            if dj > 9 and b.jaw < 9: g = min(dj, 40); kick[s][ji[-5:], 0] -= .16 * g; kick[s][ji[-3:], 1] += .05 * g * s; push[s] += R[IX["hd"]] @ V.F0[:, 2] * g * .35          # jaws shut: the skull jumps, the neck takes it
        if not one and len(sides) == 2:
            A, B = {}, {}
            for s in sides: st = F[i][s].copy(); st.q = q[s]; A[s] = points(st)[0][ji]
            for x in range(3, len(CH)):                                               # two necks in one place: they shove each other apart
                d = A[1][x] - A[-1][3:]; e = np.linalg.norm(d, axis=1); y = int(e.argmin()); m = 21. if x > 9 else 17.
                if e[y] < m: f = (m - e[y]) / m * grip; w = np.array((0, 1., 0)); sg = 1 if d[y][0] >= 0 else -1; [kick[s].__setitem__((ji[j], 1), kick[s][ji[j], 1] - s * sg * s * 1.5 * f * (1 if s == 1 else -1)) for s, j in ((1, max(x - 2, 0)), (-1, max(y + 1, 0)))]
        if len(sides) == 2 and "body" in joined:
            for D in (push, spin): m = (D[1] + D[-1]) / 2; D[1], D[-1] = m, m.copy()
        if len(sides) == 2 and one: m = (kick[1] + kick[-1]) / 2; kick = {1: m, -1: m.copy()}
        for s in sides:
            tq = F[i][s].q; tp = prev[s].q
            for u in range(SUB):
                goal = V.mix(tp, tq, (u + 1) / SUB); er = vec(mul(conj(q[s]), goal)); acc_ = (W ** 2)[:, None] * er - (2 * Z * W)[:, None] * om[s]; om[s] += acc_ * h + kick[s] * (k / SUB); lim = 14.; ln = np.linalg.norm(om[s], axis=1, keepdims=True); om[s] *= np.minimum(1, lim / np.maximum(ln, 1e-9)); om[s][~FREE] = 0; q[s] = mul(q[s], rot(om[s] * h)); q[s] /= np.linalg.norm(q[s], axis=1, keepdims=True); q[s][~FREE] = goal[~FREE]
                rv[s] += (-(13. ** 2) * r[s] - 2 * .38 * 13. * rv[s]) * h + push[s] * k * 6.2 / SUB; r[s] += rv[s] * h; rw[s] += (-(12. ** 2) * rt[s] - 2 * .36 * 12. * rw[s]) * h + spin[s] * k * 9 / SUB; rt[s] += rw[s] * h
                wv[s] += (-(9. ** 2) * wt[s] - 2 * .2 * 9 * wv[s]) * h + (push[s][[2, 0, 1]] * (7, -5, 6)) * k * 1.6 / SUB; wt[s] += wv[s] * h
        if step >= keep:
            end = 1. if loop else min(1., (n - 1 - i) / 7); P = {}                     # a move that ends hands over a body at rest
            for s in sides:
                o = F[i][s].copy(); o.q = V.mix(o.q, q[s], end) if end < 1 else q[s].copy(); o.p = o.p + np.clip(r[s], -16, 16) * (1, .8, 1) * end; a = np.clip(rt[s], -.22, .22) * end; b = IX["bd1"]; o.q[b] = mul(rot(a), o.q[b]); o.wt = o.wt + np.clip(wt[s], -55, 55) * end; o.drag = drag[s] * end; P[s] = o
            out.append(P)
    return out
