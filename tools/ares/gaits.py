"""HOW HE GOES (his word, 2027-01-01, 10:21: "very stiff movement. Look up animal kinematics and give it a hippo or rhino gait that is fluid and reactive"). fight.py and install.py take everything that walks from here.
What is real (Hutchinson & Pringle 2024, PeerJ 12:e17675, 169 strides of 32 hippos; rhino gaits from the same paper):
  hippo   trots at nearly every speed: diagonal feet almost together (left hind 0, left fore .46, right hind .51, right fore .94). Share of the stride on the ground .75 to .94 slow, .36 to .5 fast, and then for a moment no foot at all.
          Faster means shorter on the ground, hardly a faster swing
  rhino   slow: one foot after the other, hind before fore of the same side; then a true trot; charging: transverse gallop, both hinds, then both fores
So: walk = rhino, trot = hippo, run = rhino. What is mine: the amounts, drawn larger than life.
The feet command. From who carries how much at each tick follow rise, pitch and roll of the trunk (force is acceleration: integrated twice, round the closed stride); shoulders and hips turn with the limb that reaches; neck, head, jaw, tail come later, each after the one before it.
Settings go to moves.pose through fight.draw. l is x > 0. bend: degrees a tick he turns in the game while he goes, plus is towards +x (the game's yaw grows): the planted foot then runs on an arc, not on a line"""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ik"))
from ik import V, Limb, Gait, ry
HAND, FOOT = V(16, 6.5, -15), V(11.5, 2.9, 27.5)
# ticks of a stride, its length in units; when each limb lands, share on the ground, how high it swings; rise, pitch, roll, sway; twist of shoulders, hips; nod; bend at which the leaning layer is true, and how far he lies into it
KIND = {
    "walk": dict(n=24, stride=40., land=dict(hl=.27, fl=0., hr=.77, fr=.5), duty=(.68, .68), lift=(8., 6.), lead=(13., 15.), amp=(1.5, 2.0, 3.6, 2.6), low=-2.0, twist=(9., 6.), nod=6.5, lag=.10, bend=2.2, bank=3.5, flex=0.),
    "trot": dict(n=14, stride=56., land=dict(hl=.46, fl=0., hr=.94, fr=.51), duty=(.46, .44), lift=(9., 8.), lead=(14., 14.), amp=(3.0, 2.2, 2.8, 1.0), low=-3.0, twist=(9., 6.), nod=8.5, lag=.14, bend=3.0, bank=6., flex=0.),
    "run": dict(n=14, stride=104., land=dict(fl=0., fr=.11, hl=.42, hr=.54), duty=(.29, .27), lift=(13., 12.), lead=(19., 15.), amp=(5.6, 11.5, 3.0, .8), low=-3.5, twist=(6., 5.), nod=13., lag=.13, bend=3.0, bank=10., flex=15.),
}
# Phase 3, naked (his word, 10:27: "from the lower weight, make naked Ares have a more bovine gait"). Cattle: four clear beats, the hind foot comes down in the print of the fore, the hip of the free leg drops, the head hangs low and nods; they gallop transversely with the back held stiff, so the whole beast rocks like a horse of wood (vanat.ahc.umn.edu/gaits), tail up. He stands higher, steps longer, is less time on the ground
BULL = {
    "walk": dict(n=24, stride=50., land=dict(hl=.23, fl=0., hr=.73, fr=.5), duty=(.63, .63), lift=(9., 7.5), lead=(16., 18.), amp=(1.7, 2.4, 2.2, 1.6), low=.3, twist=(8., 8.), nod=9.0, lag=.12, bend=2.6, bank=2.5, flex=0., list=4.0, hang=6., tail=-2.),
    "trot": dict(n=14, stride=64., land=dict(hl=.48, fl=0., hr=.98, fr=.5), duty=(.41, .40), lift=(13., 11.), lead=(14., 14.), amp=(3.9, 1.6, 1.8, .6), low=-.8, twist=(7., 6.), nod=7., lag=.12, bend=3.4, bank=7., flex=0., list=2.5, hang=-3., tail=-14.),
    "run": dict(n=14, stride=112., land=dict(fl=0., fr=.12, hl=.45, hr=.58), duty=(.26, .25), lift=(16., 15.), lead=(19., 16.), amp=(6.4, 12., 2.2, .6), low=-1.5, twist=(5., 4.), nod=12., lag=.10, bend=3.4, bank=12., flex=3., list=1.5, hang=3., tail=-26.),
}
def closed(F, gone=0.):
    """what carries him, round one stride -> where that carries him: integrated twice, no drift, largest swing 1. gone: how much later, in strides"""
    A = np.fft.rfft(np.asarray(F, float)); k = np.arange(len(A)); k[0] = 1; A = -A / k ** 2.; A[0] = 0; A[6:] = 0; A = A * np.exp(-2j * np.pi * k * gone); y = np.fft.irfft(A, len(F)); return y / max(1e-9, np.abs(y).max())
class Going:
    def __init__(s, kind, bend=0., bull=False):
        q = s.q = (BULL if bull else KIND)[kind]; s.kind, s.bend, N = kind, bend, 240; s.N = N; d, l, h = q["duty"], q["land"], q["lift"]; B = lambda m, sd: (m[0] * sd, m[1], m[2])
        s.g = Gait(q["stride"], **{"h" + n: Limb(B(HAND, sd), l["h" + n], d[0], q["lead"][0], h[0], late=.12) for n, sd in (("l", 1), ("r", -1))}, **{"f" + n: Limb(B(FOOT, sd), l["f" + n], d[1], q["lead"][1], h[1], late=.12) for n, sd in (("l", 1), ("r", -1))})
        U = np.arange(N) / N; L = {k: np.array([s.g.load(k, u) for u in U]) for k in l}; s.L = L; F = sum(L.values()); reach = {k: np.array([-(s.g.foot(k, u)[0][2] - s.g.limbs[k].mark[2]) for u in U]) for k in l}; top = lambda x: x / max(1e-9, np.abs(x).max())
        s.y, s.late = closed(F), [closed(F, q["lag"] * i) for i in range(6)]; s.hip = closed(L["fl"] - L["fr"]) * -1; s.pitch = closed(L["hl"] + L["hr"] - L["fl"] - L["fr"]); s.roll = closed(L["hl"] + L["fl"] - L["hr"] - L["fr"]); s.sway = -s.roll if kind == "walk" else s.roll          # slowly he leans over the side that stands, fast there is no time for it
        s.tf, s.th = top(reach["hl"] - reach["hr"]), top(reach["fl"] - reach["fr"]); s.flex = top(reach["fl"] + reach["fr"] - reach["hl"] - reach["hr"])          # the back rounds up when hinds come under him and fores come back, and stretches when they part
    def at(s, a, u): return float(np.interp((u % 1) * s.N, np.arange(s.N + 1), np.r_[a, a[0]]))
    def foot(s, k, u):
        """planted it goes with the ground, and the ground goes round him while he turns"""
        p, down, x = s.g.foot(k, u % 1); d = s.g.limbs[k].duty; w = x - .5 if down else .5 - x * x * (3 - 2 * x); return ry(s.bend * d * s.q["n"] * w) @ p, down, x
    def set(s, u, mouth=0.):
        q, b = s.q, s.bend / s.q["bend"]; A = q["amp"]; a = s.at; run = s.kind == "run"; hands, blades, feet = {}, {}, {}
        for n, sd in (("l", 1), ("r", -1)):
            p, down, x = s.foot("h" + n, u); hands[n] = V(p[0] * sd, p[1], p[2]); blades[n] = np.array((-62. - (0 if down else (24 if run else 13) * math.sin(math.pi * x)), 18. + (4 if run else 0), -16.)) if FOLD_ is None else np.array((FOLD_[0] - (0 if down else (24 if run else 13) * math.sin(math.pi * x)), FOLD_[1] + (4 if run else 0), FOLD_[2]))
            p, down, x = s.foot("f" + n, u); p = p - V(FOOT[0] * sd, FOOT[1], FOOT[2]); feet[n] = V(p[0] * sd, p[1], p[2])
        hip, sh = q["twist"][1] * a(s.th, u), q["twist"][0] * a(s.tf, u); l = [a(c, u) for c in s.late]; flap = mouth * (9 + 7 * l[3] + (14 + 8 * l[4] if run else 0)); fx = q["flex"] * a(s.flex, u)
        return dict(x=A[3] * a(s.sway, u), y=q["low"] + A[0] * l[0], z=(-1.4 if run else -.7) * a(s.pitch, u), pitch=A[1] * a(s.pitch, u) - (1.5 if run else 0), roll=A[2] * a(s.roll, u) + q.get("list", 0.) * a(s.hip, u) - q["bank"] * b, yaw=hip - 3 * b, chest=(-fx - 1.5 * l[1], sh - hip - 5 * b, -1.1 * A[2] * a(s.roll, u - q["lag"]) - 1.3 * q.get("list", 0.) * a(s.hip, u - .05)),
                    neck=((6. if run else 1. if s.kind == "trot" else -2.) + q.get("hang", 0.) - .5 * A[1] * a(s.pitch, u - q["lag"]) - q["nod"] * l[2], -.55 * sh + .2 * hip - 17 * b, 2. * b), head=((3. if run else 0.) - .7 * q["nod"] * l[3], -.3 * a(s.tf, u - .12) * q["twist"][0] - 8 * b, -1.2 * A[2] * a(s.roll, u - .2) + 5 * b), jaw=flap,
                    hands=hands, blades=blades, feet=feet, tail=(5. if run else 7., q.get("tail", -10. if run else -3. if s.kind == "trot" else 0.) + (9. if run else 5.) * l[5]), t=u % 1, tongue=.05 * mouth * run, maskjaw=14. * mouth)
    def rows(s, mouth=0.): n = s.q["n"]; return [s.set(i / n, mouth) for i in range(n)]
    pace = property(lambda s: s.q["stride"] / 16 / (s.q["n"] / 20))
FOLD_ = None
TURN = dict(n=22, rate=4.0, duty=.64)
def turn(side, mouth=0.):
    """on the spot. side -1: towards +x (turn_r). Two feet are always nailed down and the trunk goes round over them; the head is there first, the hips come last"""
    n, S, d = TURN["n"], TURN["rate"] * TURN["n"] * TURN["duty"], TURN["duty"]; inn, out = ("r", "l") if side > 0 else ("l", "r"); land = {"h" + inn: 0., "f" + out: .22, "h" + out: .5, "f" + inn: .72}; rows = []
    def foot(k, u):
        sd = 1 if k[1] == "l" else -1; m = (HAND if k[0] == "h" else FOOT) * V(sd, 1, 1); x = (u - land[k]) % 1; down = x < d; w = x / d - .5 if down else .5 - (lambda e: e * e * (3 - 2 * e))((x - d) / (1 - d)); p = ry(-side * S * w) @ m; return p + V(0, 0 if down else (8 if k[0] == "h" else 6) * math.sin(math.pi * (x - d) / (1 - d)) ** .8, 0), down, x / d if down else (x - d) / (1 - d)
    U = np.arange(240) / 240; ld = {k: np.array([math.sin(math.pi * foot(k, u)[2]) ** .6 if foot(k, u)[1] else 0. for u in U]) for k in land}; roll = closed(ld["hl"] + ld["fl"] - ld["hr"] - ld["fr"]); y = [closed(sum(ld.values()), .1 * i) for i in range(4)]; at = lambda a, u: float(np.interp((u % 1) * 240, np.arange(241), np.r_[a, a[0]])); F = FOLD_ if FOLD_ is not None else (-62., 18., -16.)
    for i in range(n):
        u = i / n; H = {s: foot("h" + s, u) for s in "lr"}; f = {s: foot("f" + s, u)[0] - FOOT * V(1 if s == "l" else -1, 1, 1) for s in "lr"}
        rows.append(dict(x=-1.8 * at(roll, u), y=-1.8 + .9 * at(y[0], u), z=0., pitch=1.2 * at(y[1], u), roll=2.6 * at(roll, u) + 2.5 * side, yaw=-5. * side + 2 * math.sin(2 * math.pi * u), chest=(0., 11. * side, 2. * at(roll, u - .1)), neck=(-2. - 3 * at(y[2], u), 20. * side, 0.), head=(-2 * at(y[3], u), 10. * side, -6. * side), jaw=mouth * (8 + 6 * at(y[3], u)),
                         hands={s: H[s][0] * V(1 if s == "l" else -1, 1, 1) for s in "lr"}, blades={s: np.array((F[0] - (0 if H[s][1] else 10 * math.sin(math.pi * H[s][2])), F[1], F[2])) for s in "lr"}, feet={s: f[s] * V(1 if s == "l" else -1, 1, 1) for s in "lr"}, tail=(9., 0.), t=u, tongue=0., maskjaw=14. * mouth))
    return rows
def surge(way):
    """+1: he throws himself forward, the front comes up off its weight; -1: he brakes and everything that is heavy in front goes on. One still picture each, laid over the gait as strongly as he does it (qol:surge)"""
    F = FOLD_ if FOLD_ is not None else (-62., 18., -16.); r = dict(x=0., y=-1.2, z=2.6 * way, pitch=4.5 * way, roll=0., yaw=0., chest=(2.5 * way, 0., 0.), neck=(-7. * way, 0., 0.), head=(-4. * way, 0., 0.), jaw=0., hands={s: HAND.copy() for s in "lr"}, blades={s: np.array(F, float) for s in "lr"}, feet={s: V(0, 0, 0) for s in "lr"}, tail=(0., 9. * way), t=0., tongue=0., maskjaw=0.); return [r] * 3
GAZE = 48.
def gaze(way):
    """his head turned GAZE degrees to one side, as a layer over whatever he does (qol:gaze): he cannot see you and knows where you are all the same. plus: towards +x"""
    F = FOLD_ if FOLD_ is not None else (-62., 18., -16.)          # the neck takes 45 percent of the turn of the head besides its own: moves.pose
    return [dict(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., chest=(0., -5. * way, 0.), neck=(0., -(GAZE - 5 - 18) * way, 0.), head=(0., -18. * way, 7. * way), jaw=0., hands={s: HAND.copy() for s in "lr"}, blades={s: np.array(F, float) for s in "lr"}, feet={s: V(0, 0, 0) for s in "lr"}, tail=(0., 0.), t=0., tongue=0., maskjaw=0.)] * 3
def layer(plus, minus, straight, skip=("link", "prey")):
    """two clips of one length -> what lies over the straight one: half their difference, turns compared the short way round"""
    def at(c, t):
        if c is None: return np.zeros(3)
        if not isinstance(c, dict): return np.array(c, float)
        T = np.array([float(k) for k in c]); X = np.array([v if not isinstance(v, dict) else v.get("post", v.get("pre")) for v in c.values()], float); return np.array([np.interp(t, T, X[:, i]) for i in range(3)])
    n = round(plus["animation_length"] * 20); out = {}; near = lambda q, s: s + (q - s + 180) % 360 - 180
    for b in {*plus["bones"], *minus["bones"]}:
        if b.startswith(skip): continue
        ch = {}
        for c in ("rotation", "position"):
            P, M, S = (np.array([at(k["bones"].get(b, {}).get(c), i / 20) for i in range(n + 1)]) for k in (plus, minus, straight))
            if c == "rotation":
                best = lambda q: np.where(np.abs(near(q, S) - S).sum(1, keepdims=True) <= np.abs(near(np.stack((q[:, 0] + 180, 180 - q[:, 1], q[:, 2] + 180), 1), S) - S).sum(1, keepdims=True), near(q, S), near(np.stack((q[:, 0] + 180, 180 - q[:, 1], q[:, 2] + 180), 1), S)); P, M = best(P), best(M)
            d = (P - M) / 2; d[-1] = d[0]
            if c == "rotation": wild = np.abs(d).max(1) > 40; d[wild] = 0
            if np.abs(d).max() > .2: ch[c] = {f"{i / 20:.2f}": [round(float(v), 2) for v in d[i]] for i in range(n + 1)} if np.ptp(d, axis=0).max() > .2 else [round(float(v), 2) for v in d[0]]
        if ch: out[b] = ch
    return {"loop": True, "animation_length": plus["animation_length"], "bones": out}
def slide(kind, bend=0.):
    """the check: where the planted feet are in the world, tick after tick, while he goes and turns as the game would have him. Largest step in units"""
    G = Going(kind, bend); q = G.q; worst = 0.
    for k in G.g.limbs:
        was = None
        for i in range(q["n"] * 8 + 1):
            u = i / q["n"] / 8; p, down, _ = G.foot(k, u); yaw = math.radians(bend * i / 8); r = None
            if down: r = (p, i)
            if was and r: a = ry(bend / 8) @ (was[0]); worst = max(worst, float(np.hypot(*(r[0] - a - V(0, 0, q["stride"] / q["n"] / 8))[[0, 2]])) * 8)
            was = r
    return worst
if __name__ == "__main__":
    for k in KIND: G = Going(k, 0., True); print("bull", k, round(G.pace, 2))
    for k in KIND: print(k.ljust(5), f"{Going(k).pace:.2f} blocks/s", "slides straight", round(slide(k), 2), "in the bend", round(slide(k, KIND[k]["bend"]), 2), "units a tick")
