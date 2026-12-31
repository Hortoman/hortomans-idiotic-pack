"""How the hydra moves. Drawn as states (spine as turns of joint against joint, feet as places on the floor, jaw, tongue), worked out to bones, written as game animations by ../ik/bedrock.py.
python3 moves.py -> game/hydra.geo.json, hydra.animation.json, hydra.png, hydra.sequence.json (what comes when, where each half walks, what the player does)"""
import sys, json, math, pickle
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Rot
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[0] / "ik")]
import bedrock as K, unborn as U, head as H, changes as C, rig as G
from hydra import opened, LINE
from twins import Carried
FPS = 20; DT = 1 / FPS; RIG = pickle.load(open("/tmp/hydra_rig.pkl", "rb")); RIG["faces"] = [((("tu" if f[5] == "bone" else "tr") + f[0][2:], *f[1:]) if f[0][:2] == "bd" and f[5] in ("bone", "rib") else f) for f in RIG["faces"]]; fr = G.Frame(); SPN = G.spine(fr); NAMES = [z[0] for z in SPN] + ["hd"]; IX = {n: i for i, n in enumerate(NAMES)}; PAR = [IX[z[1]] if z[1] else -1 for z in SPN] + [IX["nk0"]]; TAG = {1: "R", -1: "L"}
unit = lambda v: np.array(v, float) / (np.linalg.norm(v) + 1e-12); sin, cos, pi = math.sin, math.cos, math.pi
def S(t, a, b): x = min(1., max(0., (t - a) / (b - a))); return x * x * (3 - 2 * x)          # soft step
def out(t, a, b): x = min(1., max(0., (t - a) / (b - a))); return 1 - (1 - x) ** 3
def bump(t, a, b): x = (t - a) / (b - a); return sin(pi * x) ** 2 if 0 < x < 1 else 0.
def wob(t, s=0.): return .5 * sin(t * 2.3 + s) + .3 * sin(t * 3.7 + 2.1 * s + 1) + .2 * sin(t * 6.1 + 3.3 * s + 2)          # never the same twice
# ---- turns
def mul(a, b): x1, y1, z1, w1 = np.moveaxis(a, -1, 0); x2, y2, z2, w2 = np.moveaxis(b, -1, 0); return np.stack((w1*x2 + x1*w2 + y1*z2 - z1*y2, w1*y2 - x1*z2 + y1*w2 + z1*x2, w1*z2 + x1*y2 - y1*x2 + z1*w2, w1*w2 - x1*x2 - y1*y2 - z1*z2), -1)
def ax(axis, deg): a = math.radians(deg) / 2; return np.r_[np.array(axis, float) * sin(a), cos(a)]
def mat(q): return Rot.from_quat(q).as_matrix()
def mix(a, b, w): s = np.sign((a * b).sum(-1, keepdims=True)); s[s == 0] = 1; q = a * (1 - w) + b * s * w; return q / np.linalg.norm(q, axis=-1, keepdims=True)
# ---- the body at rest
RP = np.stack((0 * fr.S, fr.SP[:, 1], fr.SP[:, 0]), -1); RT = np.stack((0 * fr.S, fr.T[:, 1], fr.T[:, 0]), -1); RX = np.tile((1., 0, 0), (len(fr.S), 1)); RF = np.stack((RX, np.cross(RT, RX), RT), -1)
at = lambda A, a: np.array([np.interp(a, fr.S, A[:, i]) for i in range(3)]); PIV = np.array([at(RP, z[4]) for z in SPN] + [RP[0]]); F0 = RF[0]
JAW = RP[0] + RT[0] * 1.5 + F0 @ np.array((0, 1., -8.))
def frames(rows, sd):
    """rows of the body line -> joint turns and the place of the middle"""
    p, X, V, T, _ = fr.bend(rows[sd] if isinstance(rows, dict) else rows); F = np.stack((X, V, T), -1); D = F @ np.swapaxes(RF, 1, 2); R = []
    for z in SPN: m = (fr.S >= z[2]) & (fr.S <= z[3]); u, _, v = np.linalg.svd(D[m].mean(0)); R.append(u @ v)
    R.append(D[0]); q = np.array([Rot.from_matrix(R[i] if PAR[i] < 0 else R[PAR[i]].T @ R[i]).as_quat() for i in range(len(R))]); return at(p, SPN[0][4]), q
class Limb:
    """two bones find a foot that stands; the hand stays flat"""
    def __init__(s, spec, home): s.sd, p, s.r = spec[0], np.array(spec[1], float) * (spec[0], 1, 1), spec[2]; s.p, s.home = p, home; s.l = np.linalg.norm(np.diff(p, axis=0), axis=1); s.n = [s.tri(p[0], p[1], p[2], p[2] - p[1]), s.tri(p[0], p[1], p[2], p[1] - p[0])]; s.A, s.B = s.box(p[1] - p[0], p[1], p[0], p[2]), s.box(p[2] - p[1], p[1], p[0], p[2])
    def tri(s, *a): return None
    def box(s, d, E, S_, W): d = unit(d); n = unit(np.cross(E - S_, W - E)); n = unit(n - d * (n @ d)); return np.stack((d, n, np.cross(d, n)), -1)
    def solve(s, S_, F, yaw, pole, heel=0.):
        """heel: how far the foot is peeled off the floor over its toes, in degrees"""
        Ry = Rot.from_euler("yx", (yaw, heel), degrees=True).as_matrix(); h = Ry @ (s.p[2] - s.p[3]); W = F + h; a, b = s.l[:2]; d = W - S_; D = np.linalg.norm(d); D2 = min(max(D, abs(a - b) * 1.05), (a + b) * .992); u = d / D; W = S_ + u * D2; x = (a * a - b * b + D2 * D2) / (2 * D2); y = math.sqrt(max(a * a - x * x, 0)); n = np.array(pole, float); n = unit(n - u * (n @ u)); E = S_ + u * x + n * y; return E, W, s.box(E - S_, E, S_, W) @ s.A.T, s.box(W - E, E, S_, W) @ s.B.T, Ry
LIMB = {(1, "ar"): Limb(RIG["limbs"][0][0], "bd0"), (-1, "ar"): Limb(RIG["limbs"][1][0], "bd0"), (1, "lg"): Limb(RIG["limbs"][2][0], "bd3"), (-1, "lg"): Limb(RIG["limbs"][3][0], "bd3")}; WT = np.array(RIG["limbs"][4][0][1], float) * (-1, 1, 1); CORD = [np.array(U.CORD[0], float)] + [np.array(U.CORD[i], float) for i in (3, 6)]; CEND = np.array(U.CORD[-1], float)
TP = {}
for s, sd in (("R", 1), ("L", -1)): e = [RIG["ends"][f"tg{i}{s}"].mean(0) for i in range(3)]; TP[sd] = [e[0] - (e[1] - e[0]) * .5, (e[0] + e[1]) / 2, (e[1] + e[2]) / 2, e[2] + (e[2] - e[1]) * .5]
LIPS = []
for i in range(4):          # where each piece of lip is hinged, on the right half, and which way the body runs there
    z = [f[1] + (f[2] + f[3]) / 2 for f in RIG["faces"] if f[0] in (f"tu{i}R", f"tr{i}R")]; m = float(np.mean([q[2] for q in z])); a = float(np.interp(m, RP[:, 2], fr.S)) if RP[-1, 2] > RP[0, 2] else 0.; c = at(RP, a); t = unit(at(RT, a)); up = unit(np.cross(t, (1., 0, 0))); up = up if up[1] > 0 else -up; LIPS.append((c + up * 5 + (4., 0, 0), c - up * 20 + (13., 0, 0), t))
class Skeleton:
    def __init__(s):
        s.d = {}; add = lambda n, par, h: s.d.__setitem__(n, dict(par=par, head=np.array(h, float))); add("root", None, (0, 0, 0))
        for sd, g in ((1, "R"), (-1, "L")):
            add("half" + g, "root", (0, 0, 0)); [add(NAMES[i] + g, NAMES[PAR[i]] + g if PAR[i] >= 0 else "half" + g, PIV[i]) for i in range(len(NAMES))]; add("jw" + g, "hd" + g, JAW); [add(f"tg{i}{g}", f"tg{i-1}{g}" if i else "jw" + g, TP[sd][i]) for i in range(3)]
            for k in ("ar", "lg"): L = LIMB[sd, k]; [add(f"{k}{j+1}{g}", f"{k}{j}{g}" if j else L.home + g, L.p[j]) for j in range(3)]
        for sd, g in ((1, "R"), (-1, "L")):
            for i in range(4): add(f"tu{i}{g}", f"bd{i}{g}", LIPS[i][0] * (sd, 1, 1)); add(f"tr{i}{g}", f"bd{i}{g}", LIPS[i][1] * (sd, 1, 1))
        add("wt1", "bd0L", WT[0]); add("wt2", "wt1", WT[1]); [add(f"cd{i}", f"cd{i-1}" if i else "bd1R", CORD[i]) for i in range(3)]; add("lace", "bd1R", PIV[0])
    def names(s): return list(s.d)
    def __getitem__(s, k): return s.d[k]
SK = Skeleton()
TURN = 1 if RT[len(RT) // 2][2] > 0 else -1          # a positive angle opens
class St:
    """how one half stands"""
    def __init__(s, sd, rows, arm=None, leg=None, jaw=0, nod=0, splay=0, limp=0.):
        s.sd = sd; s.p, s.q = frames(rows, sd); s.jaw, s.nod, s.splay, s.limp = jaw, nod, splay, limp; s.arm = foot(sd, "ar", arm); s.leg = foot(sd, "lg", leg); s.lash = 0.; s.t = 0.; s.wt = np.zeros(3); s.cord = 1.; s.lace = 1.; s.drag = np.zeros(3); s.maw = 0.; s.mo = 0.; s.mt = 0.; s.heel = np.zeros(2)          # the lips of the hollow: how hard they chew, how far they gape, where in the bite they are
    def copy(s): o = object.__new__(St); o.__dict__ = {k: (v.copy() if isinstance(v, np.ndarray) else list(np.copy(x) for x in v) if isinstance(v, list) else v) for k, v in s.__dict__.items()}; return o
    def world(s):
        R = [None] * len(NAMES); M = mat(s.q)
        for i in range(len(NAMES)): R[i] = M[i] if PAR[i] < 0 else R[PAR[i]] @ M[i]
        return R
    def turn(s, bone, axis, deg):
        """turns a bone and all that hangs on it, round an axis of the world"""
        i = IX[bone]; R = s.world(); A = Rot.from_rotvec(np.radians(deg) * np.array(axis, float)).as_matrix(); P = R[PAR[i]] if PAR[i] >= 0 else np.eye(3); s.q[i] = Rot.from_matrix(P.T @ A @ R[i]).as_quat(); return s
    def bend(s, bone, axis, deg): s.q[IX[bone]] = mul(s.q[IX[bone]], ax(axis, deg)); return s
    def bones(s, out):
        g = TAG[s.sd]; R = s.world(); P = [None] * len(NAMES)
        for i in range(len(NAMES)): P[i] = s.p if PAR[i] < 0 else P[PAR[i]] + R[PAR[i]] @ (PIV[i] - PIV[PAR[i]])
        h = IX["hd"]; a = math.radians(s.splay) * s.sd; Rs = np.array(((cos(a), 0, -sin(a)), (0, 1, 0), (sin(a), 0, cos(a)))); R[h] = R[h] @ F0 @ H.rot(0, -s.nod) @ Rs @ F0.T
        for i, n in enumerate(NAMES): out[n + g] = (R[i], P[i] - R[i] @ PIV[i])
        Rj = R[h] @ F0 @ H.rot(0, -s.jaw) @ F0.T; pj = P[h] + R[h] @ (JAW - PIV[h]); out["jw" + g] = (Rj, pj - Rj @ JAW); tp = TP[s.sd]; pt = pj + Rj @ (tp[0] - JAW); Rt = Rj
        for i in range(3):          # a tongue that lives whips from side to side, a dead one hangs
            d0 = unit(tp[i+1] - tp[i]); d = Rj @ d0; w = s.lash * (i + 1) * .30; side = Rj @ F0[:, 0]; up = Rj @ F0[:, 1]; d = unit(d - s.drag * .045 * (i + 1) + 0 * d) if np.abs(s.drag).max() > .01 else d; d = unit(d * (1 - s.limp * (.45 + .2 * i)) + np.array((0, -1., 0)) * s.limp * (.55 + .25 * i) + side * w * sin(s.t * 7.3 - i * 1.1 + s.sd) + up * w * .8 * sin(s.t * 5.1 - i * 1.3)); l_ = np.linalg.norm(tp[i+1] - tp[i])
            if pt[1] + d[1] * l_ < 2.2: d[1] = np.clip((2.2 - pt[1]) / l_, -.98, .98); hz = math.hypot(d[0], d[2]); d[[0, 2]] = (d[[0, 2]] / hz if hz > .05 else unit(Rj @ F0[:, 2])[[0, 2]] * -1) * math.sqrt(1 - d[1] ** 2)
            f = Rt @ d0; c = np.cross(f, d); A = Rot.from_rotvec(unit(c) * math.atan2(np.linalg.norm(c), f @ d)).as_matrix() if np.linalg.norm(c) > 1e-6 else np.eye(3); Rt = A @ Rt; out[f"tg{i}{g}"] = (Rt, pt - Rt @ tp[i]); pt = pt + Rt @ (tp[i+1] - tp[i])
        for i in range(4):
            Rb, tb = out[f"bd{i}{g}"]; a = s.mo + s.maw * (38 * sin(s.mt - i * .95) - 4)
            for n, j, q in (("tu", 0, -1), ("tr", 1, 1)): c = LIPS[i][j] * (s.sd, 1, 1); A = Rb @ Rot.from_rotvec(np.radians(a * q * s.sd * TURN * (1. if n == "tu" else .8)) * LIPS[i][2]).as_matrix(); out[f"{n}{i}{g}"] = (A, Rb @ c + tb - A @ c)
        for k, v in (("ar", s.arm), ("lg", s.leg)):
            L = LIMB[s.sd, k]; h = IX[L.home]; S_ = P[h] + R[h] @ (L.p[0] - PIV[h]); E, W, A, B, Ry = L.solve(S_, v[0], float(v[1]), v[2], s.heel[0 if k == "ar" else 1])
            for j, (r, p) in enumerate(((A, S_), (B, E), (Ry, W))): out[f"{k}{j+1}{g}"] = (r, p - r @ L.p[j])
        if s.sd < 0:
            Rb = R[IX["bd0"]]; pb = P[IX["bd0"]] + Rb @ (WT[0] - PIV[IX["bd0"]]); A = Rb @ Rot.from_euler("xyz", s.wt, degrees=True).as_matrix(); out["wt1"] = (A, pb - A @ WT[0]); pe = pb + A @ (WT[1] - WT[0]); B = A @ Rot.from_euler("xyz", s.wt[[2, 0, 1]] * 1.3, degrees=True).as_matrix(); out["wt2"] = (B, pe - B @ WT[1])
        else:
            i = IX["bd1"]; pt = P[i] + R[i] @ (CORD[0] - PIV[i]); e = CORD + [CEND]
            for j in range(3):      # the cord lies where the floor lets it
                v = e[j+1] - e[j]; l = np.linalg.norm(v); d = unit(v + np.array((sin(s.t * 1.9 + j), 0, cos(s.t * 1.3 + j))) * l * .10 - s.drag * l * .012 * (j + 1)); y = pt[1] + d[1] * l
                if y < 2.4: d[1] = np.clip((2.4 - pt[1]) / l, -.99, .99); f = math.sqrt(max(1 - d[1] ** 2, 0)) / (math.hypot(d[0], d[2]) + 1e-9); d[0] *= f; d[2] *= f
                v = unit(v); c = np.cross(v, d); A = Rot.from_rotvec(unit(c) * math.atan2(np.linalg.norm(c), v @ d)).as_matrix() if np.linalg.norm(c) > 1e-6 else np.eye(3); out[f"cd{j}"] = (A, pt - A @ e[j]); pt = pt + A @ (e[j+1] - e[j])
            out["lace"] = (R[i], P[i] - R[i] @ PIV[i])
        return out
TIPS = [RP[0] + F0 @ np.array(p, float) for p in ((0, 6, -80), (0, -8, -40))]; CHIN = RP[0] + F0 @ np.array((0, -9, -76.))
def above(s, low=5.5):
    """a head that would sink through the floor lifts its neck instead"""
    for _ in range(7):
        o = {}; s.bones(o); g = TAG[s.sd]; P = [o["hd" + g][0] @ p + o["hd" + g][1] for p in TIPS] + [o["jw" + g][0] @ CHIN + o["jw" + g][1]] + [o[f"nk{i}{g}"][0] @ PIV[IX[f"nk{i}"]] + o[f"nk{i}{g}"][1] - (0, 6, 0) for i in (0, 2, 4)]; q = min(P, key=lambda p: p[1])
        if q[1] >= low: break
        for b in ("nk9", "nk5"): c = o[b + g][0] @ PIV[IX[b]] + o[b + g][1]; d = q - c; h = np.array((d[0], 0, d[2])); L = np.linalg.norm(h) + 1e-6; s.turn(b, np.cross(h / L, (0, 1., 0)), min(12, math.degrees((low - q[1]) / max(L, 30)) * .6))
    return s
def foot(sd, k, spec):
    """(place, yaw, which way the elbow points) from the points of a drawn limb"""
    L = LIMB[sd, k]; p = L.p if spec is None else np.array(spec[1], float) * (sd, 1, 1); a, b = (p[2] - p[3])[[0, 2]], (L.p[2] - L.p[3])[[0, 2]]; yaw = 0. if spec is None else math.degrees(math.atan2(a[0], a[1]) - math.atan2(b[0], b[1])); return [p[3].copy(), np.array((yaw + 180) % 360 - 180), unit(p[1] - (p[0] + p[2]) / 2)]
def blend(A, B, w, by=None):
    """by: {bone: its own share}, so that a movement can run along the neck"""
    o = B.copy(); W = np.array([(by or {}).get(n, w) for n in NAMES])[:, None]; o.p = A.p * (1 - w) + B.p * w; o.q = mix(A.q, B.q, W)
    for k in ("jaw", "nod", "splay", "limp", "lash", "cord", "wt", "maw", "mo", "mt", "heel"): setattr(o, k, getattr(A, k) * (1 - w) + getattr(B, k) * w)
    for k in ("arm", "leg"): a, b = getattr(A, k), getattr(B, k); d = np.linalg.norm(a[0] - b[0]); f = a[0] * (1 - w) + b[0] * w; f[1] += min(d * .22, 12) * sin(pi * w); setattr(o, k, [f, a[1] * (1 - w) + b[1] * w, unit(a[2] * (1 - w) + b[2] * w + (np.array((A.sd * 1.1, 0, 0)) * sin(pi * w) if a[2] @ b[2] < .3 else 0))])
    o.lace = A.lace if w < .5 else B.lace; return o
def wave(t, a, b, order, lag):
    """the share of each bone, one after the other"""
    return {n: S(t, a + i * lag, b + i * lag) for i, n in enumerate(order)}
NECK = [f"nk{i}" for i in range(11, -1, -1)] + ["hd"]
# ---- the stances
D = {1: (U.DOWN[0], U.DOWN[2]), -1: (U.DOWN[1], U.DOWN[3])}; both = lambda f: {sd: f(sd) for sd in (1, -1)}
def shifted(sd, R, base, src): i = 0 if sd > 0 else 1; sh = lambda l, k: (l[0], tuple(np.array(p) + ((R[sd][k][0] - base[k][0]) * sd, 0, 0) for p in l[1])) + tuple(l[2:]); return sh(src[i], 9), sh(src[i + 2], 14)
bow = [(0, r[1], r[2] + 10 + {0: 13, 1: 9, 2: 6, 3: 4, 4: 2}.get(i, 0), 0) for i, r in enumerate(U.STRIKE)]; zero = [(0,)] * 20
Rn = C.apart(U.LYING, lambda i: 26 * max(0, 1 - i / 6.6) ** 1.25, -14); Rc = C.apart(U.LYING, lambda i: 34 * (1 - i / 10) ** .8 + 9 if i < 8 else 9 * float(np.clip((16 - i) / 6, 0, 1))); On, Oc = opened(0, 30), opened(26, 26)
LIE = both(lambda sd: St(sd, U.LYING, *D[sd], jaw=9, nod=2, limp=1.)); WAIT = both(lambda sd: St(sd, U.WAIT)); SQZ = both(lambda sd: St(sd, U.SQUEEZE)); HIT = both(lambda sd: St(sd, U.STRIKE, jaw=0, nod=4)); FOUR = both(lambda sd: St(sd, bow, jaw=14, nod=6, splay=15)); LNECK = both(lambda sd: St(sd, Rn, *D[sd], jaw=8, nod=2, splay=0, limp=1.)); TWO = both(lambda sd: St(sd, On, jaw=12, limp=1.)); LCH = both(lambda sd: St(sd, Rc, *shifted(sd, Rc, U.LYING, U.DOWN), jaw=10, limp=1.)); OPEN = both(lambda sd: St(sd, Oc, *shifted(sd, Oc, zero, U.LEGS), jaw=12, limp=1.))
def local(sd, x0, rs, a, l, **k): o = St(sd, rs, a, l, **k); o.p[0] -= x0; o.arm[0][0] -= x0; o.leg[0][0] -= x0; return o
XF = 74.
FELL = both(lambda sd: local(sd, sd * XF, *C.fallen(fr, sd, sd * XF), jaw=12, limp=1.)); LOOK = both(lambda sd: St(sd, *fr.twin(sd, 0, "look", .4, aim=(0, 40, -320)), jaw=16, limp=.6)); GRAB = both(lambda sd: St(sd, *fr.twin(sd, 0, "grab", .4, aim=(0, 30, -320)), jaw=34, limp=.4)); HIGH = 11.          # legs of 80 to 90 under a body of 60: it stood in a crouch, its knees had nowhere to go
def upright(P):
    for sd in (1, -1): P[sd].p[1] += HIGH; P[sd].arm = [np.array((sd * -3., 4.5, FEET["ar"])), np.array(0.), P[sd].arm[2]]; P[sd].leg = [np.array((sd * -5., 4.5, FEET["lg"])), np.array(0.), P[sd].leg[2]]
    return P
fr.BENDS = dict(fr.BENDS, ring=[(0, 1, .15), (.1, 1, 0), (.4, .9, -.1), (.8, .5, -.3), (1, 0, -.3), (.95, -.35, -.35), (.35, -.8, -.5), (.05, -.8, -.6)], gnir=[(0, 1, .15), (-.1, 1, 0), (-.4, .9, -.1), (-.8, .5, -.3), (-1, 0, -.3), (-.95, -.35, -.35), (-.35, -.8, -.5), (-.05, -.8, -.6)]); fr.AIMED = False
RING = {1: St(1, *fr.twin(1, 0, "ring", .4), jaw=18, limp=.2), -1: St(-1, *fr.twin(-1, 0, "gnir", .4), jaw=18, limp=.2)}
FEET = {"ar": -56., "lg": 66.}; [upright(P) for P in (LOOK, GRAB, RING)]
def pair(A, B, w, by=None): return {sd: blend(A[sd], B[sd], w, by) for sd in (1, -1)}
def each(P, f):
    for sd in (1, -1): f(P[sd], sd)
    return P
cp = lambda P: {sd: P[sd].copy() for sd in P}
# ---- the clips: each gives both halves at time t; what loops ends as it began
def breathe(s, t, T, k=1.): w = 2 * pi * t / T; s.p[1] += 1.5 * k * sin(w); s.bend("bd0", (1, 0, 0), -1.6 * k * sin(w)); s.bend("bd2", (1, 0, 0), 1.2 * k * sin(w)); [s.bend(f"nk{i}", (1, 0, 0), .5 * k * sin(w - .28 * (11 - i))) for i in range(12)]; return s
def limp(t):
    P = cp(LIE); f = bump(t, 1.9, 2.15) + .7 * bump(t, 2.2, 2.4); P[-1].wt += (0, 0, 26 * f); return P
def wake(t):
    P = cp(LIE); j = bump(t, .3, .55) + bump(t, .62, .8) + 1.2 * bump(t, .95, 1.25); g = bump(t, 1.5, 2.3); up = S(t, 3.0, 5.2)
    each(P, lambda s, sd: (s.wt.__iadd__((14 * j, 20 * j, 46 * j)), setattr(s, "jaw", 9 + 24 * g - 6 * S(t, 2.3, 2.6))))
    by = {**wave(t, 2.7, 4.6, NECK, .09), **{n: S(t, 2.5, 4.4) for n in ("bd0", "bd1", "bd2", "bd3", "tl0", "tl1", "tl2")}}; Q = pair(P, WAIT, up, by); heave = 5 * bump(t, 1.5, 2.5) + 2.5 * bump(t, 2.5, 3.1); shake = wob(t * 5) * 1.3 * bump(t, 2.8, 5.2); loll = bump(t, 4.3, 6.0); roar = S(t, 5.5, 5.8) * (1 - S(t, 6.7, 7.1))
    def f(s, sd): s.p[1] += heave * (1 - up); s.p[0] += shake; s.limp *= 1 - S(t, 1.4, 2.2); [s.bend(f"nk{i}", (0, 1, 0), 3.2 * loll * sin(t * 4 - i * .3) + 1.5 * shake) for i in range(12)]; s.jaw += 26 * roar + 2 * roar * sin(t * 31); s.nod += 6 * roar; s.lash = .9 * roar; s.t = t; s.p[2] += 5 * roar; [s.bend(f"nk{i}", (1, 0, 0), -1.7 * roar) for i in range(6, 12)]
    return each(Q, f)
def watch(t, T=5.):
    P = cp(WAIT); w = 2 * pi * t / T
    def f(s, sd): breathe(s, t, T / 2); [s.bend(f"nk{i}", (0, 0, 1), 1.1 * sin(w - .1 * i)) for i in range(4)]; [s.bend(f"nk{i}", (0, 1, 0), .8 * sin(w)) for i in range(5, 12)]; s.bend("hd", (0, 0, 1), 3.5 * sin(w) + 5 * bump(t, 3.2, 3.6)); s.jaw = 1.6 * bump(t, 1.2, 1.35) + 1.6 * bump(t, 1.42, 1.55); s.p[0] += 1.6 * sin(w); s.wt += np.array((4, 7, 9)) * sin(w * 2 + 1); s.t = t
    return each(P, f)
GAIT = {(1, "lg"): (.0, .66, 9.), (1, "ar"): (.27, .66, 10.), (-1, "lg"): (.50, .80, .8), (-1, "ar"): (.76, .74, 4.)}          # when it lands, how long it stays, how high: the left leg is only dragged
def walkfeet(s, sd, u, A):
    for k in ("ar", "lg"):
        ph, duty, h = GAIT[sd, k]; x = (u - ph) % 1; v = getattr(s, "arm" if k == "ar" else "leg"); a = A * duty / .72
        if x < duty: v[0][2] += -a + 2 * a * x / duty
        else: y = (x - duty) / (1 - duty); v[0][2] += a - 2 * a * (y * y * (3 - 2 * y)); v[0][1] += h * sin(pi * y)
STRIDE = 2 * 21 / .72
def walk(t, T=2.4, turn=0.):
    u = t / T; w = 2 * pi * u; P = cp(WAIT); lurch = sin(w) + .35 * sin(2 * w + .6)
    def f(s, sd):
        if turn: [s.turn(n, (0, 1, 0), turn / 7) for n in ("bd0", "nk11", "nk10", "nk9", "nk8", "nk7", "nk6")]
        walkfeet(s, sd, u, 21); s.p += (3.2 * sin(w + .5), 2.2 * cos(2 * w), -4.5 * lurch); s.bend("bd1", (0, 0, 1), 4.5 * sin(w + .4)); s.bend("bd1", (0, 1, 0), 3.5 * cos(w)); s.bend("bd0", (0, 1, 0), -3 * cos(w - .4)); s.bend("bd3", (0, 1, 0), 4 * cos(w + .5)); [s.bend(f"nk{i}", (1, 0, 0), 1.25 * sin(w * 1 - 1.0 - .16 * (11 - i))) for i in range(12)]; [s.bend(f"nk{i}", (0, 0, 1), -.45 * sin(w + .4)) for i in range(12)]; [s.bend(f"tl{i}", (0, 1, 0), 7 * sin(w - i)) for i in range(3)]; s.wt += np.array((12, 6, 14)) * sin(w - 1.2); s.t = t; s.jaw = .8 + .8 * sin(2 * w)
    return each(P, f)
def circle(t): return walk(t, 1.8, -66)
def strike(t):
    """teeth first, then the neck pulls tight, then it is there"""
    ch = S(t, .1, .4) * (1 - S(t, 1.75, 1.95)); clack = abs(sin(pi * 8.5 * t)) ** .7; q = S(t, 1.35, 2.35); P = pair(WAIT, SQZ, q); go = out(t, 2.55, 2.74); back = S(t, 3.25, 4.7); R = pair(P, HIT, go * (1 - back)) if go else P; opn = S(t, 2.45, 2.62) * (1 - out(t, 2.74, 2.80))
    def f(s, sd): s.jaw = 7.5 * ch * clack + 40 * opn + .6; s.p[2] += 9 * q * (1 - go) - 16 * bump(t, 2.5, 3.6); s.bend("hd", (0, 0, 1), 1.6 * ch * sin(t * 53)); jit = .5 * S(t, 1.9, 2.4) * (1 - go) * sin(t * 71); [s.bend(f"nk{i}", (0, 1, 0), jit) for i in range(12)]; aft = bump(t, 2.76, 3.3); [s.bend(f"nk{i}", (1, 0, 0), 1.3 * aft * sin(t * 24 - i * .6)) for i in range(12)]; s.nod += 3 * aft; s.lash = .5 * opn; s.t = t; s.wt += np.array((6, 9, 12)) * sin(t * 9) * ch
    return each(R, f)
def crack(t):
    """three blows to the head; the seam gives from the nose back; then all four corners at once"""
    b = [bump(t, a, a + .42) * (1 - .0 * a) for a in (.25, .85, 1.45)]; k = S(t, .1, 1.9); P = pair(WAIT, FOUR, k); part = S(t, 1.6, 2.9); burst = out(t, 3.15, 3.42); set_ = S(t, 4.5, 5.6); trem = S(t, 1.8, 3.1) * (1 - S(t, 3.1, 3.3))
    def f(s, sd): s.splay = 7 * part + (30 - 7) * burst * (1 - set_) + (15 - 7) * set_ + 1.2 * trem * sin(t * 47 + sd); s.jaw = 4 * k + 3 * trem * abs(sin(t * 39)) + 34 * burst * (1 - set_) + 10 * set_ - 0; s.nod = 6 * k + 9 * burst * (1 - set_); s.lash = .3 * k + 1.1 * burst * (1 - .5 * set_); s.t = t; [s.bend(f"nk{i}", (0, 1, 0), 4.2 * (b[0] - b[1] + b[2]) * (1 - .05 * i)) for i in range(9)]; [s.bend(f"nk{i}", (1, 0, 0), -2.4 * burst * (1 - set_)) for i in range(5, 12)]; s.p[2] += 8 * sum(b) + 10 * trem - 6 * burst * (1 - set_); s.bend("bd1", (0, 0, 1), 3 * (b[0] - b[1] + b[2])); [s.bend(f"nk{i}", (0, 0, 1), .9 * burst * (1 - set_) * sin(t * 21 - i * .5)) for i in range(12)]
    return each(P, f)
def fouridle(t, T=4.):
    P = cp(FOUR); w = 2 * pi * t / T
    def f(s, sd): breathe(s, t, T); s.splay = 15 + 7 * sin(w * 2) + 1.2 * sd * sin(w); s.jaw = 14 + 8 * sin(w * 2 - .9); s.lash = .6; s.t = 2 * pi * t / T * 2 / 7.3 * round(7.3 * T / (4 * pi)) if 0 else t; s.lash *= sin(pi * t / T) ** .5 if 0 < t < T else 0; [s.bend(f"nk{i}", (0, 1, 0), 1.5 * sin(w - .2 * i) + 1.5 * sin(.2 * i)) for i in range(12)]; [s.bend(f"nk{i}", (0, 0, 1), 1.0 * sin(2 * w)) for i in range(5)]; s.wt += np.array((5, 8, 10)) * sin(2 * w)
    return each(P, f)
def fall(P0, L, t, a=.0):
    """staggers, then the legs go from under it: chest first, neck last, a small bounce"""
    st = bump(t, a, a + .9); g = S(t, a + .55, a + 1.25) ** 1.4; by = {**wave(t, a + .75, a + 1.35, NECK, .035), **{n: g for n in ("bd0", "bd1", "bd2", "bd3", "tl0", "tl1", "tl2")}}; P = pair(P0, L, g, by); bo = bump(t, a + 1.22, a + 1.5)
    def f(s, sd): s.p[0] += 9 * st * sin(t * 7); s.p[1] += 3.2 * bo; s.bend("bd1", (0, 0, 1), 7 * st * sin(t * 7 + .5)); [s.bend(f"nk{i}", (0, 1, 0), 2.6 * st * sin(t * 7 - .15 * i)) for i in range(12)]; [s.bend(f"nk{i}", (1, 0, 0), -.9 * bump(t, a + 1.45, a + 1.8)) for i in range(3, 9)]; s.splay *= 1 - S(t, a + .3, a + 1.2); s.jaw += 8 * bump(t, a + 1.3, a + 1.7); s.t = t; s.lash = .6 * (1 - g)
    return each(P, f)
def neck(t):
    """down; you run up it; the neck unzips from the nape to your feet; up, and off you go"""
    if t < 4.3: P = fall(FOUR, LIE, t); tw = bump(t, 2.2, 2.5) + bump(t, 3.1, 3.5); return each(P, lambda s, sd: [s.bend(f"nk{i}", (0, 1, 0), .8 * tw * sin(t * 13 - i)) for i in range(12)])
    order = ["hd"] + [f"nk{i}" for i in range(12)]; by = {**wave(t, 4.3, 4.75, order, .13), **{n: 0. for n in ("bd0", "bd1", "bd2", "bd3", "tl0", "tl1", "tl2")}}; P = pair(LIE, LNECK, S(t, 4.3, 6.2), by); up = S(t, 6.25, 7.3); by2 = {**wave(t, 6.35, 7.05, NECK, .05), **{n: S(t, 6.2, 7.0) for n in ("bd0", "bd1", "bd2", "bd3", "tl0", "tl1", "tl2")}}; Q = pair(P, TWO, up, by2) if t > 6.2 else P; sh = S(t, 4.3, 4.8) * (1 - S(t, 6.3, 7.2)); wh = bump(t, 7.0, 8.4)
    def f(s, sd): s.p[0] += .9 * sh * sin(t * 43); [s.bend(f"nk{i}", (0, 1, 0), 1.0 * sh * sin(t * 37 + i) + sd * 2.6 * wh * sin(t * 9 - .4 * i)) for i in range(12)]; [s.bend(f"nk{i}", (1, 0, 0), -2.0 * wh * sin(t * 8 - .3 * i)) for i in range(12)]; s.jaw += 22 * bump(t, 6.9, 8.3); s.limp = 1.; s.t = t
    return each(Q, f)
def twoidle(t, T=5.):
    P = cp(TWO); w = 2 * pi * t / T
    def f(s, sd):
        breathe(s, t, T / 2); o = 0 if sd > 0 else 1.9
        for i in range(12): s.bend(f"nk{i}", (0, 1, 0), 2.3 * (sin(w + o - .22 * i) - sin(o - .22 * i))); s.bend(f"nk{i}", (1, 0, 0), 1.7 * (sin(w * (1 if sd > 0 else 2) + 2 * o - .3 * i) - sin(2 * o - .3 * i)))
        sn = bump(t, 1.4, 1.9) if sd > 0 else bump(t, 3.3, 3.75); s.jaw = 12 + 20 * sn; s.nod = 7 * sn; s.wt += np.array((9, 5, 12)) * sin(w * 2); s.t = t
    return each(P, f)
def chest(t):
    """down again; on its back you stand over the seam; laces, stakes, ribs; it breathes in"""
    if t < 3.9: P = fall(TWO, LNECK, t); tw = bump(t, 2.6, 2.9); return each(P, lambda s, sd: (s.p.__iadd__((0, 1.2 * tw, 0)), setattr(s, "limp", 1.)))
    o = S(t, 3.9, 5.7); P = pair(LNECK, LCH, o); up = S(t, 5.8, 7.1); by = {**wave(t, 5.9, 6.8, NECK, .05), **{n: S(t, 5.7, 6.9) for n in ("bd0", "bd1", "bd2", "bd3", "tl0", "tl1", "tl2")}}; Q = pair(P, OPEN, up, by) if t > 5.7 else P; sh = S(t, 3.9, 4.3) * (1 - S(t, 5.8, 6.6)); inn = S(t, 7.3, 8.1) * (1 - S(t, 9.0, 9.6))
    def f(s, sd): s.lace = 1. if t < 4.45 else 0.; s.p[0] += 1.1 * sh * sin(t * 41) + sd * 3.5 * inn; s.p[1] += 3 * inn; s.bend("bd0", (1, 0, 0), -5 * inn); [s.bend(f"nk{i}", (1, 0, 0), -1.6 * inn) for i in range(4, 12)]; s.jaw += 24 * inn + 2 * inn * sin(t * 29); s.limp = 1.; s.t = t; [s.bend(f"nk{i}", (0, 1, 0), sd * .5 * inn) for i in range(12)]
    return each(Q, f)
def openidle(t, T=4.):
    P = cp(OPEN); w = 2 * pi * t / T
    def f(s, sd): s.lace = 0.; breathe(s, t, T / 2, 1.2); s.p[0] += sd * 2.8 * (1 - cos(2 * w)) / 2 * 1.4; [(s.bend(f"nk{i}", (0, 1, 0), 1.6 * (sin(w - .22 * i + sd) - sin(-.22 * i + sd))), s.bend(f"nk{i}", (1, 0, 0), 1.3 * (sin(w - .3 * i) + sin(.3 * i)))) for i in range(12)]; s.jaw = 12 + 9 * (1 - cos(2 * w)) / 2; s.t = t; s.wt += np.array((9, 5, 12)) * sin(w * 2)
    return each(P, f)
def tear(t):
    """the hips go last. each half falls on its own side, lies still; a twitch; a hand; up. then the other"""
    sh = S(t, .1, .8) * (1 - S(t, 1.0, 1.5)); P = {}
    for sd in (1, -1):
        a = 4.1 if sd < 0 else 5.4; g = S(t, 1.0, 1.95) ** 1.5; A = OPEN[sd].copy(); A.lace = 0; A.p[0] += sd * 5 * S(t, .3, 1.0); s = blend(A, FELL[sd], g, {**wave(t, 1.15, 2.05, NECK, .03)}); s.lace = 0.; s.p[1] += 3 * bump(t, 1.93, 2.25) + 1.2 * bump(t, 2.3, 2.5); s.p[0] += 1.6 * sh * sin(t * 47 + sd); tw = bump(t, a - .9, a - .65) + .7 * bump(t, a - .5, a - .3); s.arm[0] += np.array((0, 7, -6)) * tw; [s.bend(f"nk{i}", (0, 0, 1), 1.6 * tw * sin(i)) for i in range(12)]; s.jaw = 12 + 22 * sh + 9 * tw
        up = S(t, a, a + 1.5); L = blend(s, LOOK[sd], up, {**wave(t, a + .25, a + 1.35, NECK, .055), **{n: S(t, a - .1, a + 1.3) for n in ("bd0", "bd1", "bd2", "bd3", "tl0", "tl1", "tl2")}}) if t > a - .1 else s; w = bump(t, a + .3, a + 2.0); L.p[0] += 3.5 * w * sin(t * 9); L.p[1] -= 7 * bump(t, a + .75, a + 1.35); L.bend("bd1", (0, 0, 1), 4 * w * sin(t * 9 + 1)); L.lace = 0.; L.t = t; L.limp = 1 - .4 * up; L.jaw += 14 * bump(t, a + 1.3, a + 2.2); P[sd] = L
    return P
def stride(x, d, A, lift):
    """one foot: on the floor it goes back exactly as fast as the body goes on, in the air it leaves and lands with that same speed, so nothing jerks. -> place along the way, height, heel"""
    if x < d: return -A + 2 * A * x / d, 0., -26 * max(0, (x / d - .70) / .30) ** 1.5
    q = (x - d) / (1 - d); m = 2 * A / d * (1 - d); z = (2*q**3 - 3*q*q + 1) * A + (q**3 - 2*q*q + q) * m + (-2*q**3 + 3*q*q) * -A + (q**3 - q*q) * m; return z, lift * sin(pi * q) ** 1.3, -26 * (1 - q) ** 2 + 16 * sin(pi * min(1, q * 1.1)) * q
FEET = {"ar": -56., "lg": 66.}; STEP = 30.
def runner(s, sd, u, k=1., d=.44, lift=20.):
    """on two legs, one behind the other: the hand pulls, the foot pushes, between them it flies. The end that carries sinks a little, the other rises"""
    w = 2 * pi * u; c = 2 * pi * (u - d / 2); s.p[1] += (3 - 4.5 * cos(2 * c)) * k; s.turn("bd1", (1, 0, 0), -4.5 * k * cos(c)); s.turn("bd1", (0, 0, 1), 3 * k * sin(w + 1)); s.turn("bd0", (0, 1, 0), 4 * k * sin(w + .7)); s.turn("bd3", (0, 1, 0), -5 * k * sin(w + .7)); s.bend("bd0", (1, 0, 0), 3.5 * k * sin(c)); s.bend("bd3", (1, 0, 0), -3.5 * k * sin(c))
    for i, (v, n, ph) in enumerate(((s.arm, "ar", .0), (s.leg, "lg", .5))): z, y, h = stride((u - ph) % 1, d, STEP * k, lift * k); v[0] = np.array((sd * (-3. if n == "ar" else -5.), 4.5 + y, FEET[n] + z)); v[1] = np.array(0.); s.heel[i] = h * k
    return s
def legs(s):
    """knees of a half that stands on its edge bend along the way it goes, outwards from the belly, and nowhere else: whatever hip and foot do, they cannot swing round. Lying down each limb falls as it was drawn"""
    w = S(s.p[1], 44, 66)
    if w <= 0: return s
    R = s.world(); P = [None] * len(NAMES)
    for i in range(len(NAMES)): P[i] = s.p if PAR[i] < 0 else P[PAR[i]] + R[PAR[i]] @ (PIV[i] - PIV[PAR[i]])
    ahead = R[IX["bd1"]] @ np.array((0, 0, -1.)); ahead[1] = 0; ahead = unit(ahead); side = np.array((-ahead[2], 0, ahead[0]))
    for j, (k, v, back) in enumerate((("ar", s.arm, 1), ("lg", s.leg, -1))):
        L = LIMB[s.sd, k]; h = IX[L.home]; S_ = P[h] + R[h] @ (L.p[0] - PIV[h]); Ry = Rot.from_euler("yx", (float(v[1]), s.heel[j]), degrees=True).as_matrix(); W = v[0] + Ry @ (L.p[2] - L.p[3]); u = unit(W - S_); g = np.cross(side, u) * back; g = unit(g) if np.linalg.norm(g) > .05 else ahead * -back; v[2] = unit(w * g + (1 - w) * unit(v[2]) + side * .10 * s.sd)
    return s
RUN_T = .92; RUN_STRIDE = 2 * STEP / .44
def run(t, k=1., d=.44, lift=20.):
    u = t / RUN_T; w = 2 * pi * u; P = {}
    for sd in (1, -1):
        s = blend(LOOK[sd], GRAB[sd], .45); runner(s, sd, u + (0 if sd > 0 else .37), k, d, lift); o = 0 if sd > 0 else 2.
        for i in range(12): s.bend(f"nk{i}", (1, 0, 0), 2.7 * sin(w - .34 * (11 - i) + o)); s.bend(f"nk{i}", (0, 1, 0), 2.4 * sin(w - .28 * (11 - i) + o + 1))
        s.jaw = 26 + 9 * sin(w + o); s.lash = .35; s.limp = .25; s.t = 0; s.cord = 0; s.lace = 0; s.wt += np.array((20, 12, 26)) * sin(w + 1); P[sd] = s
    return P
def bite(t):
    """in full run: the jaws go wide, sweep across, shut on what is there"""
    P = run(t); g = S(t, .25, .75) * (1 - S(t, 1.2, 1.8)); sh = out(t, .92, 1.0)
    for sd in (1, -1): s = blend(P[sd], GRAB[sd], g * .9, None); s.p, s.arm, s.leg = P[sd].p, P[sd].arm, P[sd].leg; s.q[IX["bd0"]], s.q[IX["bd1"]] = P[sd].q[IX["bd0"]], P[sd].q[IX["bd1"]]; sw = sin(pi * S(t, .3, 1.5)) ** 2; [s.bend(f"nk{i}", (0, 1, 0), sd * 3.2 * sw) for i in range(5, 12)]; s.jaw = s.jaw * (1 - g) + g * (44 * (1 - sh) + 1 * sh); s.lace = 0; P[sd] = s
    return P
END_T = 7.36
def feast(t):
    """each finds a back. neither lets go"""
    P = run(t % (RUN_T * 40)); g = S(t, .35, 1.35); Q = {}
    for sd in (1, -1):
        k = 1 - S(t, .5, 1.5); s = blend(LOOK[sd], GRAB[sd], .45); runner(s, sd, t / RUN_T + (0 if sd > 0 else .37), max(k, .0)); r = P[sd] if t < .02 else s; R = RING[sd].copy(); ch = S(t, 1.4, 1.9); j = 18 + 16 * (1 - ch) + ch * 13 * abs(sin(pi * 2.6 * t + (sd > 0))); q = blend(blend(P[sd], s, S(t, 0, .4)), R, g, wave(t, .3, 1.2, NECK, .02)); step = 2 * pi * (t * 1.7 + (0 if sd > 0 else .4)); m = S(t, 1.5, 2.2)
        q.arm = [R.arm[0] + (0, 9 * m * max(0, sin(step)), 9 * m * cos(step)), R.arm[1], R.arm[2]] if t > 1.35 else q.arm; q.leg = [R.leg[0] + (0, 9 * m * max(0, -sin(step)), -9 * m * cos(step)), R.leg[1], R.leg[2]] if t > 1.35 else q.leg
        q.jaw = P[sd].jaw * (1 - g) + g * j; pull = m * sin(2 * pi * 2.6 * t / 2 + sd); q.p[1] += 4 * pull - 4 * m; q.p[0] += 2.5 * m * sin(t * 17 + sd); q.bend("bd1", (0, 0, 1), 5 * pull); [q.bend(f"nk{i}", (1, 0, 0), 2.2 * m * sin(2 * pi * 1.3 * t - .3 * i)) for i in range(4, 12)]; [q.bend(f"nk{i}", (0, 0, 1), 1.6 * m * sin(t * 15 - i)) for i in range(12)]; q.lace = 0; q.wt += np.array((25, 12, 30)) * m * sin(t * 19); q.t = 0; Q[sd] = q
    return Q
def death(t):
    P = feast(END_T); g = S(t, 1.2, 3.0)
    def f(s, sd): k = 1 - S(t, .2, 2.2); [s.bend(f"nk{i}", (1, 0, 0), 1.2 * k * sin(t * 9 - i * .3)) for i in range(4, 12)]; s.p[1] -= 30 * g; s.p[0] += sd * 5 * g; s.bend("bd1", (0, 0, 1), sd * 7 * g); s.arm[0] = s.arm[0] + np.array((-sd * 16, 0, -26)) * g; s.leg[0] = s.leg[0] + np.array((sd * 10, 0, 26)) * g; s.jaw = s.jaw * (1 - g) + 9 * g + 7 * bump(t, 3.4, 3.9); [s.bend(f"nk{i}", (1, 0, 0), 2.0 * g) for i in range(7, 12)]; s.wt += np.array((20, 0, 40)) * bump(t, 4.0, 4.5); s.lace = 0
    return each(P, f)
CLIPS = dict(limp=(limp, 3., 1), wake=(wake, 7.2, 0), watch=(watch, 5., 1), walk=(walk, 2.4, 1), circle=(circle, 1.8, 1), strike=(strike, 4.9, 0), crack=(crack, 5.8, 0), idle_four=(fouridle, 4., 1), neck=(neck, 9., 0), idle_two=(twoidle, 5., 1), chest=(chest, 10., 0), idle_open=(openidle, 4., 1), tear=(tear, 7.8, 0), run=(run, RUN_T, 1), bite=(bite, RUN_T * 2, 0), feast=(feast, END_T, 0), death=(death, 6.5, 0))
for _n in ("wake", "crack", "neck", "chest", "tear", "strike"): CLIPS[_n] = ((lambda f: lambda t: {sd: above(s) for sd, s in f(t).items()})(CLIPS[_n][0]),) + CLIPS[_n][1:]
class Pose:
    def __init__(s, P): s.P = P; s.o = None
    def bones(s):
        if s.o is None: o = {"root": (np.eye(3), np.zeros(3)), "halfR": (np.eye(3), np.zeros(3)), "halfL": (np.eye(3), np.zeros(3))}; [s.P[sd].bones(o) for sd in (1, -1)]; s.o = o
        return s.o
def sample(n):
    f, T, loop = CLIPS[n]; N = round(T * FPS); return [Pose(f(i / N * T)) for i in range(N if loop else N + 1)]
