"""HOW HE COMES DOWN (his word, 2027-01-01, 21:56: "a pretty big fall ... fall like a solid stone and then go limp on its side. That's when he wakes up"; 22:24: what holds him is the chain on his tail, straight up through the shaft to the ceiling;
the lever shuts the gate of the pit and the gate cuts it, "thus making the other two chains fail from the weight"; and the landing in quicker succession).
He hangs HIGH over the iron (17 blocks), shut like a fist. t = 0: the gate has met in the middle. The main chain falls; he tips over in the two that are left, they give way one after the other, he falls without moving anything, strikes: and while he still goes over the blow runs through him, neck first, and there is nothing any more that holds him shut. He lies on his side. For a while that is all. Then the upper scythe.
The floor is where his outermost points are (models/iron_points.json): the lowest of them touch it."""
import json
import moves as MV
from naked import *
from ik import Pose, between
FPS = 20; HIGH = 17 * 8.; G = 250.          # drawing units: 8 are one block in the game. G: 31 blocks a second a second
SNAP = dict(t=.05, l=1.00, r=1.28)          # when which chain gives way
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
SIDE = dict(y=-14., z=6., x=0., pitch=-3., roll=78., yaw=8., chest=(-3, 0, 0), neck=(-58, 30, 0), head=(-30, 10, -10), jaw=0., hand_l=(27, 7, -12), hand_r=(8, 6.5, -44), blade_l=FOLDED, blade_r=FOLDED, foot_l=(14, 10, -4), foot_r=(-6, 2, 6), tailup=6., tailside=0.) if (FOLDED := 40.) else None          # limp: where everything comes to lie. He lies on his right side
def rows_():
    """from lying there to standing: fight.sets, seconds from when he goes limp"""
    import fight; A = SIDE; K = {k: [(0, v), (2.9, v)] for k, v in A.items()}; W0, FOLD = fight.W0, fight.FOLD
    K["neck"] += [(3.3, (-52, 28, 0)), (3.7, (-8, 12, 0)), (4.0, (-20, 20, 0)), (4.7, (14, 6, 0)), (5.4, (12, 0, 0)), (6.0, (0, 0, 0))]; K["head"] += [(3.3, (-26, 8, -6)), (3.7, (4, 0, 12)), (3.95, (2, 0, -10)), (4.6, (0, 0, -6)), (6.0, (0, 0, 0))]; K["chest"] += [(3.2, (5, 0, 0)), (3.7, (-5, 0, 0)), (4.4, (7, 0, 0)), (6.0, (0, 0, 0))]
    K["roll"] += [(3.9, 76.), (4.45, 22.), (4.6, 12.), (4.9, 14.), (5.5, -4.), (6.0, 0.)]; K["y"] += [(3.9, -14.), (4.5, -17.), (4.9, -14.), (5.5, -5.), (6.0, 0.)]; K["pitch"] += [(4.0, -3.), (4.6, -6.), (5.4, 5.), (6.0, 0.)]; K["yaw"] += [(4.0, 8.), (6.0, 0.)]; K["z"] += [(4.0, 6.), (6.0, 0.)]
    K["hand_l"] += [(3.0, (27, 7, -12)), (3.12, (28, 9.5, -15)), (3.3, (27, 7, -12)), (3.9, (27, 7, -12)), (4.2, (29, 15, -26)), (4.45, (25, 6.5, -24)), (5.3, (25, 6.5, -24)), (5.45, (20, 11, -20)), (5.6, W0), (6.0, W0)]; K["hand_r"] += [(4.0, (8, 6.5, -44)), (4.4, (18, 9, -36)), (4.6, (25, 6.5, -26)), (5.5, (25, 6.5, -26)), (5.68, (20, 11, -20)), (5.85, W0), (6.0, W0)]
    for n in "lr": K["blade_" + n] += [(4.2, FOLDED), (4.9, FOLD), (6.0, FOLD)]; K["foot_" + n] += [(4.0, SIDE["foot_" + n]), (4.5, (5, 0, 4)), (5.4, (4, 0, 3)), (5.6, (2, 4, 1)), (5.75, (0, 0, 0)), (6.0, (0, 0, 0))]
    K["tailup"] += [(4.4, 14.), (6.0, 0.)]; K["tailside"] += [(4.0, 0.), (6.0, 6.)]; return fight.sets(6.0, K)
LAST = max(SNAP.values()); LOW0 = 127.21392972624578          # how high his lowest point is when the last chain goes
HIT = LAST + math.sqrt(2 * LOW0 / G); OVER = HIT + .62; LIMP = HIT + .07; END = LIMP + 6.2          # LIMP: the blow has gone through him
def cut(S):
    """-> poses. What the script hears: EVENTS"""
    import fight
    ORDER[:] = order(S); D = fight.dangle(); stone = fight.draw(S, fight.sets(.05, {k: [(0, v), (.05, v)] for k, v in D.items()}))[0]; stone = lifted(stone, HIGH - low(stone)); c = (stone.H["pelvis"] + stone.H["chest"]) / 2; out = []
    R_ = fight.draw(S, rows_()); n = round(END * FPS) + 1
    a, b_, c_ = SNAP["t"], SNAP["l"], SNAP["r"]; pitch = [(0, 0), (a, 0), (a + .55, 46), (a + .80, 38), (b_, 41), (b_ + .22, 47), (c_, 48), (HIT, 64), (HIT + .10, 68), (OVER, 90), (OVER + .10, 86), (OVER + .22, 89)]; roll = [(0, 0), (b_, 0), (b_ + .25, 24), (c_, 22), (HIT, 34), (OVER, 74), (OVER + .10, 79), (OVER + .22, 77)]          # as one piece: the tail has lost its hold and comes down, he swings in the two at his shoulders
    sink = [(0, 0), (a, 0), (a + .55, 15), (a + .80, 11), (b_, 12.5), (b_ + .25, 20), (c_, 20)]
    def solid(t): Q = rz(at(roll, t)) @ rx(at(pitch, t)); return moved(stone, Q, c, V(0, 0, 0))
    for i in range(n):
        t = i / FPS
        if t <= LAST: out.append(lifted(solid(t), -at(sink, t))); continue
        if t < HIT: P = solid(t); out.append(lifted(P, LOW0 - .5 * G * (t - LAST) ** 2 - low(P))); continue
        u = t - LIMP; B_ = R_[max(0, min(len(R_) - 1, round(u * FPS)))]
        def drop_(b, x):          # how far it has sunk: falls, strikes, springs up a little, lies
            T_ = {"neck": .34, "head": .40, "jaw": .40}.get(b.rstrip("12345_lr"), .46); z = x / T_; return z * z if z < 1 else 1 - .10 * math.sin(math.pi * min(1, (z - 1) / .55)) * (b[:4] in ("neck", "head"))
        lag = lambda b: 0. if b in ("pelvis", "belly", "chest") else .0 if b.startswith("neck") else .05 if b.startswith("head") else .10 if b.startswith(("arm", "scap", "thigh", "tail")) else .16
        arm = lambda b: b[:-2] in ("arm", "fore", "fist", "scythe", "he")          # the arms only go slack where they are; the upper one is the first thing of him that wakes: up with the blade, over, and into the iron
        body_ = lambda x: ease(x / .55)
        share = lambda b: (.16 * ease(u / .5) + .84 * ease((u - (3.32 if b.endswith("_l") else 3.75)) / (.95 if b.endswith("_l") else .8))) if arm(b) else body_(u) if b in ("pelvis", "belly", "chest", "root") else drop_(b, max(0., u - lag(b)))
        P = B_ if u > 4.7 else mixed(solid(t), B_, share) if u > 0 else solid(t)
        hop = 3.2 * math.sin(math.pi * (t - HIT) / .22) if t < HIT + .22 else 0.; d = -low(P) if u < 4.4 else -low(P) * ease((5.5 - u) / 1.1); out.append(lifted(P, d + hop) if abs(d + hop) > .01 else P)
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
