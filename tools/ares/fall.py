"""HOW HE COMES DOWN (his word, 2027-01-01, 21:56: "a pretty big fall ... fall like a solid stone and then go limp on its side. That's when he wakes up").
He hangs HIGH over the iron (17 blocks), shut like a fist, on three chains that go to the walls (the long part of them: wall_chains.py). One breaks, the second, the third. He falls without moving anything, strikes, goes over as he is, a lump; and only then does what held him shut let go: the neck runs out, the arms open, the skull knocks on the floor.
He lies on his side. For a while that is all. Then a fist closes.
The floor is where his outermost points are (models/iron_points.json): while he is a stone and while he lies there, the lowest of them touches it."""
import json
import moves as MV
from naked import *
from ik import Pose, between
FPS = 20; HIGH = 17 * 8.; G = 250.          # drawing units: 8 are one block in the game. G: 31 blocks a second a second
SNAP = dict(l=.35, r=.80, t=1.25)          # when which chain gives way
PTS = None
def low(P):
    global PTS
    if PTS is None: PTS = {k: np.array(v) for k, v in json.loads((HERE / "models/iron_points.json").read_text()).items()}
    Y = np.concatenate([((P.R[b] @ (p - P.S[b]["head"]).T).T[:, 1] + P.H[b][1]) for b, p in PTS.items() if b in P.R]); return float(np.partition(Y, 16)[16])          # not the one corner that sticks out farthest: some of it goes into the iron, he weighs enough
def moved(P, Q, c, t):
    """the whole of it turned and carried as one piece"""
    N = Pose(P.S); N.R = {b: Q @ R for b, R in P.R.items()}; N.H = {b: Q @ (h - c) + c + t for b, h in P.H.items()}; return N
def lifted(P, d): return moved(P, np.eye(3), V(0, 0, 0), V(0, d, 0))
def order(S):
    out, rest = [], list(S.names())
    while rest: out += (k := [b for b in rest if S[b]["par"] is None or S[b]["par"] in out]); rest = [b for b in rest if b not in k]
    return out
def mixed(A, B_, w):
    """from one pose to another, each bone by its own share w(bone), joints kept whole"""
    S = A.S; N = Pose(S)
    for b in ORDER: A.need(b); B_.need(b)
    for b in ORDER:
        k = float(np.clip(w(b), 0, 1)); par = S[b]["par"]
        if par is None or b == "pelvis": N.R[b] = between(A.R[b], B_.R[b], k); N.H[b] = A.H[b] * (1 - k) + B_.H[b] * k; continue
        la, lb = A.R[par].T @ A.R[b], B_.R[par].T @ B_.R[b]; N.R[b] = N.R[par] @ between(la, lb, k); oa, ob = A.R[par].T @ (A.H[b] - A.H[par]), B_.R[par].T @ (B_.H[b] - B_.H[par]); N.H[b] = N.H[par] + N.R[par] @ (oa * (1 - k) + ob * k)
    return N
ORDER = []
ease = lambda t: (lambda u: u * u * (3 - 2 * u))(float(np.clip(t, 0, 1)))
def at(keys, t):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b: return p + (q - p) * ease((t - a) / max(1e-6, b - a))
    return keys[-1][1]
SIDE = dict(y=-14., z=6., x=0., pitch=-3., roll=78., yaw=8., chest=(-3, 0, 0), neck=(-20, 36, 0), head=(-4, 6, -12), jaw=0., hand_l=(27, 7, -12), hand_r=(8, 6.5, -44), blade_l=FOLDED, blade_r=FOLDED, foot_l=(14, 10, -4), foot_r=(-6, 2, 6), tailup=6., tailside=0.) if (FOLDED := 40.) else None          # limp: where everything comes to lie. He lies on his right side
def rows_():
    """from lying there to standing: fight.sets, seconds from when he goes limp"""
    import fight; A = SIDE; K = {k: [(0, v), (2.9, v)] for k, v in A.items()}; W0, FOLD = fight.W0, fight.FOLD
    K["neck"] += [(3.1, (-16, 34, 0)), (3.5, (4, 12, 0)), (3.8, (-4, 24, 0)), (4.5, (16, 6, 0)), (5.2, (12, 0, 0)), (6.0, (0, 0, 0))]; K["head"] += [(3.4, (4, 0, 14)), (3.6, (2, 0, -12)), (3.8, (2, 0, 10)), (4.5, (0, 0, -6)), (6.0, (0, 0, 0))]; K["chest"] += [(3.2, (5, 0, 0)), (3.7, (-5, 0, 0)), (4.4, (7, 0, 0)), (6.0, (0, 0, 0))]
    K["roll"] += [(3.9, 76.), (4.45, 22.), (4.6, 12.), (4.9, 14.), (5.5, -4.), (6.0, 0.)]; K["y"] += [(3.9, -14.), (4.5, -17.), (4.9, -14.), (5.5, -5.), (6.0, 0.)]; K["pitch"] += [(4.0, -3.), (4.6, -6.), (5.4, 5.), (6.0, 0.)]; K["yaw"] += [(4.0, 8.), (6.0, 0.)]; K["z"] += [(4.0, 6.), (6.0, 0.)]
    K["hand_l"] += [(3.0, (27, 7, -12)), (3.12, (28, 9.5, -15)), (3.3, (27, 7, -12)), (3.9, (27, 7, -12)), (4.2, (29, 15, -26)), (4.45, (25, 6.5, -24)), (5.3, (25, 6.5, -24)), (5.45, (20, 11, -20)), (5.6, W0), (6.0, W0)]; K["hand_r"] += [(4.0, (8, 6.5, -44)), (4.4, (18, 9, -36)), (4.6, (25, 6.5, -26)), (5.5, (25, 6.5, -26)), (5.68, (20, 11, -20)), (5.85, W0), (6.0, W0)]
    for n in "lr": K["blade_" + n] += [(4.2, FOLDED), (4.9, FOLD), (6.0, FOLD)]; K["foot_" + n] += [(4.0, SIDE["foot_" + n]), (4.5, (5, 0, 4)), (5.4, (4, 0, 3)), (5.6, (2, 4, 1)), (5.75, (0, 0, 0)), (6.0, (0, 0, 0))]
    K["tailup"] += [(4.4, 14.), (6.0, 0.)]; K["tailside"] += [(4.0, 0.), (6.0, 6.)]; return fight.sets(6.0, K)
HIT = SNAP["t"] + math.sqrt(2 * HIGH / G); OVER = HIT + .78; LIMP = OVER + .42; END = LIMP + 6.0
def cut(S):
    """-> poses. What the script hears: EVENTS"""
    import fight
    ORDER[:] = order(S); D = fight.dangle(); stone = fight.draw(S, fight.sets(.05, {k: [(0, v), (.05, v)] for k, v in D.items()}))[0]; stone = lifted(stone, HIGH - low(stone)); c = (stone.H["pelvis"] + stone.H["chest"]) / 2; out = []
    R_ = fight.draw(S, rows_()); n = round(END * FPS) + 1
    pitch = [(0, 0), (SNAP["l"], 0), (SNAP["l"] + .16, -3), (SNAP["r"], -2), (SNAP["r"] + .16, 5), (SNAP["t"], 4), (HIT, 16), (HIT + .10, 20), (OVER, 88), (OVER + .12, 83), (OVER + .28, 87)]; roll = [(0, 0), (SNAP["l"], 0), (SNAP["l"] + .2, -9), (SNAP["r"], -8), (SNAP["r"] + .2, 3), (SNAP["t"], 2), (HIT, 10), (OVER, 70), (OVER + .12, 76), (OVER + .28, 74)]          # turned as one piece: first over the nape, then onto the side
    def solid(t): Q = rz(at(roll, t)) @ rx(at(pitch, t)); return moved(stone, Q, c, V(0, 0, 0))
    for i in range(n):
        t = i / FPS
        if t <= SNAP["t"]:          # the others still hold: it gives a little each time
            P = solid(t); s = (1.6 if t > SNAP["l"] else 0) * (1 - math.exp(-9 * max(0, t - SNAP["l"]))) + (3.0 if t > SNAP["r"] else 0) * (1 - math.exp(-9 * max(0, t - SNAP["r"]))); out.append(lifted(P, -s)); continue
        if t < HIT: out.append(lifted(solid(t), -4.6 - .5 * G * (t - SNAP["t"]) ** 2 + 4.6 * (t - SNAP["t"]) / (HIT - SNAP["t"]))); continue
        if t < LIMP:
            P = solid(t); u = t - HIT; hop = max(0., 7. * math.sin(math.pi * u / .30)) if u < .30 else 2.6 * math.sin(math.pi * (t - OVER) / .2) if OVER < t < OVER + .2 else 0.; out.append(lifted(P, -low(P) + hop)); continue
        u = t - LIMP; B_ = R_[min(len(R_) - 1, round(u * FPS))]; lag = lambda b: .0 if b in ("pelvis", "belly", "chest") else .10 if b.startswith(("arm", "scap", "thigh")) else .22 if b.startswith(("fore", "shin", "neck")) else .34 if b.startswith(("fist", "scythe", "foot", "toes")) else .30 if b.startswith("head") else .12
        arm = lambda b: b[:-2] in ("arm", "fore", "fist", "scythe", "he")          # the arms stay where they fell, only slack; the upper one is the first thing of him that wakes: up with the blade, over, and into the iron
        share = lambda b: (.13 * ease(u / .8) + .87 * ease((u - (3.12 if b.endswith("_l") else 3.55)) / (.95 if b.endswith("_l") else .8))) if arm(b) else min(1., max(0., (u - lag(b)) / .95)) ** 2
        P = B_ if u > 4.5 else mixed(solid(LIMP), B_, share)
        d = -low(P) if u < 4.2 else -low(P) * ease((5.3 - u) / 1.1); out.append(lifted(P, d) if abs(d) > .01 else P)
    return out
def hang(S):
    """how he is found: shut, high up, drawn tight between three chains. It turns him a hair to one side and back, he does not breathe"""
    import fight; ORDER[:] = ORDER or order(S); D = fight.dangle(); stone = fight.draw(S, fight.sets(.05, {k: [(0, v), (.05, v)] for k, v in D.items()}))[0]; stone = lifted(stone, HIGH - low(stone)); c = (stone.H["pelvis"] + stone.H["chest"]) / 2; n = 160
    return [moved(stone, ry(.9 * math.sin(2 * math.pi * i / n)) @ rx(.5 * math.sin(2 * math.pi * i / n + 1.1)) @ rz(.4 * math.sin(4 * math.pi * i / n)), c, V(0, 0, 0)) for i in range(n)]
def tick(t): return round(t * FPS)
EVENTS = [(tick(SNAP["l"]), "snap_chain"), (tick(SNAP["r"]), "snap_chain"), (tick(SNAP["t"]), "snap_chain"), (tick(HIT), "fall"), (tick(HIT) + 1, "stomp"), (tick(OVER), "slam"), (tick(OVER) + 4, "thud"), (tick(LIMP + .55), "clank"), (tick(LIMP + .9), "thud"), (tick(LIMP + 3.05), "scrape"), (tick(LIMP + 3.3), "breath"), (tick(LIMP + 3.55), "groan"), (tick(LIMP + 4.07), "stab"), (tick(LIMP + 5.0), "groan"), (tick(LIMP + 5.6), "thud")]
if __name__ == "__main__":
    import sys, points, fight, chains; from PIL import Image
    import pickle, os; from types import SimpleNamespace as NS; MV.SHUT[0] = 7.
    if os.path.exists("/tmp/ironB.pkl"): S, B = pickle.load(open("/tmp/ironB.pkl", "rb"))
    else:
        S, B = points.body(); B.quads = [q for q in B.quads if q.bone != "prey" and not q.bone.startswith(("jbc_", "jbr_", "jbo_", "jbj_"))]; B.paint()
        for q in B.quads: q.f = q.src = None
        B = NS(quads=B.quads); pickle.dump((S, B), open("/tmp/ironB.pkl", "wb"))
    F = cut(S); print(len(F), "ticks; strikes at", round(HIT, 2), "over", round(OVER, 2), "limp", round(LIMP, 2), "end", round(END, 2)); print([round(low(P), 1) for P in F[::8]])
    F = chains.hang(S, dict(idle=(fight.draw(S, fight.sets(1., {"y": [(0, 0), (1., 0)]}, True)), 1., True), cut=(F, END, False)), 4.2)["cut"][0]
    T = [float(x) for x in sys.argv[1].split(",")]; W, H_ = 420, 420; o = Image.new("RGB", (W * 6, H_ * -(-len(T) // 6)))
    for j, t in enumerate(T): P = F[min(len(F) - 1, round(t * FPS))]; y = max(26, float(P.H["belly"][1])); shot(B, P, "/tmp/_f.png", float(sys.argv[3]) if len(sys.argv) > 3 else 140, 10, 3.3, W, H_, (0, y if t < HIT - .01 else 30, 4)); o.paste(Image.open("/tmp/_f.png").convert("RGB"), (W * (j % 6), H_ * (j // 6)))
    o.save(sys.argv[2])
