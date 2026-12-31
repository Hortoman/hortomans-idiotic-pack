"""ONE BLOW OUT OF THE OTHER (T59, his order 2026-12-31: moves that allow for combinations). Without these he stood up straight after every blow and began again from there, and whoever was hit had walked away by then.
`embrace_from_leap` is the embrace that begins where he lies after the leap. Nothing is drawn anew: the second move is entered late (its first hit comes `warn` seconds after the first one has gone by) and grown out of the first one's last picture, every bone in the space of the bone it hangs on, so that a tentacle bends and does not tear.
    LIST[body] = [(first, second, warn)]      used by moves.moves_of; then ../fight/install.py 1:embrace_from_leap,... draws only these
The script finds them by their names (boss_flow.js)."""
import numpy as np
from scipy.spatial.transform import Rotation as Ro
giant = [("sweep", "crush", .95), ("sweep", "maw", .85), ("crush", "maw", .85), ("crush", "gather", .80), ("maw", "gather", .80)]
LIST = {1: [("rake", "stab", .60), ("rake", "reap", .60), ("reap", "embrace", .72), ("leap", "embrace", .75), ("leap", "rake", .62), ("stab", "mace", .70), ("mace", "embrace", .72), ("flail", "stab", .62)],
    2: [("strike", "maul", .60), ("strike", "rend", .60), ("rend", "strike", .60), ("maul", "seize", .68), ("held", "rend", .60), ("scythe", "anvil", .72), ("anvil", "seize", .70), ("haul", "seize", .70), ("haul", "rend", .60)],
    3: [("snap", "puppet", .60), ("snap", "pillars", .78), ("later", "snap", .60), ("puppet", "offer", .70), ("fall", "offer", .75), ("fall", "snap", .62), ("pillars", "offer", .72), ("pillars", "snap", .62), ("sweep", "pillars", .78)],
    4: giant, "grown": giant,
    "heir": [("snap", "twice", .56), ("snap", "whirl", .60), ("twice", "snap", .56), ("whirl", "twice", .58), ("spring", "twice", .58), ("spring", "clutch", .66), ("bore", "clutch", .68)]}
PAIRS = ("hits", "sheds", "sinks", "swell"); ONE = ("tell", "open", "voice", "under", "air"); LONE = ("feasts", "claws", "heaves", "throws", "swallows", "heals")
soft = lambda x: x * x * (3 - 2 * x)
class Mixed:
    """a picture between two others"""
    def __init__(s, S, A, B, w): s.S, s.A, s.B, s.w, s.miss, s.done = S, A, B, w, {}, None
    def bones(s):
        if s.done is None:
            A, B, o, L = s.A.bones(), s.B.bones(), {}, {}
            for n in s.S.names():
                p, c = s.S[n]["par"], s.S[n]["head"]; q = []
                for W in (A, B): R, t = W[n]; Rp, tp = W[p] if p else (np.eye(3), np.zeros(3)); q.append((Rp.T @ R, Rp.T @ (R @ c + t - tp)))
                (Ra, xa), (Rb, xb) = q; R = Ra @ Ro.from_rotvec(Ro.from_matrix(Ra.T @ Rb).as_rotvec() * s.w).as_matrix(); x = xa * (1 - s.w) + xb * s.w; Rp, tp = o[p] if p else (np.eye(3), np.zeros(3)); R_ = Rp @ R; o[n] = (R_, Rp @ x + tp - R_ @ c)
            s.done = o
        return s.done
def flowing(fa, fb, warn, over=15):
    def f(M):
        A, xa = fa(M); B, xb = fb(M); last = max(h[1] for h in xa["hits"]) + 2; d = max(0, int(min(h[0] for h in xb["hits"]) - warn * 30)); n = len(B) - d
        P = [B[d + i] if i >= over else Mixed(M.S, A[min(len(A) - 1, int(last + .4 * i))], B[d + i], soft(i / over)) for i in range(n)]; x = {"loop": False}; T = np.asarray(xb.get("travel", np.zeros(len(B))), float); x["travel"] = T[d:] - T[d]
        for k, v in xb.items():
            if k in ("loop", "travel"): continue
            if k in PAIRS: x[k] = [(q[0] - d, *((q[1] - d,) if k == "hits" else (q[1],)), *q[2:]) for q in v if q[0] >= d]
            elif k in ONE: x[k] = (max(0, v[0] - d), max(0, v[1] - d))
            elif k in LONE: x[k] = [q - d for q in v if q >= d] if isinstance(v, list) else v - d
            else: x[k] = v
        return P, x
    return f
def more(ph, moves): return {**moves, **{f"{b}_from_{a}": flowing(moves[a], moves[b], w) for a, b, w in LIST.get(ph, ())}}
names = lambda ph: [f"{b}_from_{a}" for a, b, _ in LIST.get(ph, ())]
