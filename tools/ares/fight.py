"""The moves of the fight (station 3), for all three bodies: one skeleton, one stance. A move is a list of settings for moves.pose, one a tick, and what the script must know of it (INFO words of tools/boss/pack_boss.py).
His rule (2027-01-01, 08:23): the most blindly violent boss so far; every blow carries the whole weight, he falls after it, hits the ground with his chin, never guards himself.
l is x > 0, r is x < 0, as everywhere in our drawings. z back is plus, pitch plus lifts his front, neck plus lifts the head.      python3 fight.py [move ...]     prints how low chin and blades go"""
import math, sys
from naked import *
import grab, chains, importlib.util as _u
_s = _u.spec_from_file_location("ares_moves", Path(__file__).resolve().parent / "moves.py"); MV = _u.module_from_spec(_s); _s.loader.exec_module(MV)          # by its path: another tool on the way has a moves.py too
pose, FOLD, SW, FPS = MV.pose, MV.FOLD, MV.SW, MV.FPS
import gaits, blows; gaits.FOLD_ = FOLD
W0, F0 = WRIST, None; DN = (-184, 0, 0)
def clean(ks):
    """in order, and of two keys nearly at once only the one written later"""
    out = []
    for i, (a, v) in sorted(enumerate(ks), key=lambda q: (q[1][0], q[0])):
        if out and a - out[-1][0] < .022: out.pop()
        out.append((a, v))
    return out
def held(ks, n):
    """`through`, and before the first key and after the last one it stays where it is (the curve alone runs on: a jaw went right round through the skull)"""
    ks = [(0, ks[0][1])] * (ks[0][0] > 0) + ks + [(n, ks[-1][1])] * (ks[-1][0] < n); return through(ks, n)
def sets(sec, K, loop=False):
    """K: channel -> [(second, value)] -> one dict of settings a tick. None for a hand: where it stands"""
    K = {k: clean(ks) for k, ks in K.items()}; K = {k: [(a, W0 if v is None else v) for a, v in ks] for k, ks in K.items()}; K = {k: [(a, np.array(v if np.ndim(v) else (-13. - v, 0., 0.), float)) for a, v in ks] if k.startswith("blade") else ks for k, ks in K.items()}          # a blade in degrees open, next to older moves that name turns
    n = round(sec * FPS) + (0 if loop else 1); tr = {k: held([(a * FPS, v) for a, v in ks], n) for k, ks in K.items()}; out = []
    for i in range(n):
        g = {k: np.asarray(v[i], float) for k, v in tr.items()}; one = lambda k: float(np.ravel(g[k])[0]) if k in g else 0.; vec = lambda k: tuple(g[k]) if k in g else (0., 0., 0.)
        out.append(dict(x=one("x"), y=one("y"), z=one("z"), pitch=one("pitch"), roll=one("roll"), yaw=one("yaw"), chest=vec("chest"), neck=vec("neck"), head=vec("head"), jaw=one("jaw"), hands={s: np.array(g.get("hand_" + s, W0)) for s in "lr"}, blades={s: np.array(g.get("blade_" + s, FOLD), float) for s in "lr"}, feet={s: np.array(g.get("foot_" + s, (0., 0., 0.))) for s in "lr"}, tail=(one("tailside") if "tailside" in g else 6., one("tailup")), t=i / max(1, n - 1), tongue=one("tongue"), maskjaw=one("maskjaw"), mask=one("mask"), rip=one("rip"), fk={s: tuple(float(v) for v in g["fk_" + s]) if "fk_" + s in g else (0., 50., -60., 50., -50.) for s in "lr"}))
    return out
def mix(a, b, w):
    f = lambda x, y: {k: f(x[k], y[k]) if k in x and k in y else x.get(k, y.get(k)) for k in {**x, **y}} if isinstance(x, dict) else tuple(f(p, q) for p, q in zip(x, y)) if isinstance(x, tuple) else x * (1 - w) + y * w; return f(a, b)
def behind(P, hz=2.1, damp=.34):
    """what hangs on a heavy trunk does not stop when it stops: how far it is behind or beyond it, tick by tick (a soft spring, starts and ends at rest)"""
    w = 2 * math.pi * hz; x, v, out = P[0], 0., []
    for p in P:
        for _ in range(10): v += (w * w * (p - x) - 2 * damp * w * v) / (FPS * 10); x += v / (FPS * 10)
        out.append(x - p)
    n = len(P); e = np.clip((n - 1 - np.arange(n)) / 7, 0, 1); return np.array(out) * e * e * (3 - 2 * e)
def loosen(rows):
    """tail, neck and skull swing after every blow"""
    up = behind([r["pitch"] + .55 * r["y"] for r in rows]); side = behind([r["yaw"] + .5 * r["roll"] for r in rows]); out = []
    for r, u, s in zip(rows, up, side):
        q = dict(r); c = lambda v, m: float(np.clip(v, -m, m)); q["tail"] = (r["tail"][0], r["tail"][1] + c(1.5 * u, 20)); q["neck"] = (r["neck"][0] + c(.45 * u, 6), r["neck"][1] + c(.5 * s, 6), r["neck"][2]); q["head"] = (r["head"][0] + c(.25 * u, 4), r["head"][1], r["head"][2] + c(.7 * s, 9)); out.append(q)
    return out
def draw(S, rows, turned=None):
    """hands are given for the left side and turned over for the right; feet as shifts from where they stand. turned(i): (roll, yaw) with which hands and feet go along: he tumbles as one lump"""
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    F = {s: S["foot_" + s]["tail"] for s in "lr"}; rows = [{"fk": {q: (0., 50., -60., 50., -50.) for q in "lr"}, **r} for r in rows]
    for go in range(4):
        out = []
        for i, r in enumerate(rows):
            q = dict(r); h = {s: SW[s] * r["hands"][s] for s in "lr"}; ft = {s: F[s] + SW[s] * r["feet"][s] for s in "lr"}
            if turned:
                a, b = turned(i); H = S["pelvis"]["head"] + V(0, r["y"], r["z"]); R = ry(b) @ rz(a); h = {s: H + R @ (h[s] - H) for s in "lr"}; ft = {s: H + R @ (ft[s] - H) for s in "lr"}; q["roll"] = r["roll"] + a; q["yaw"] = r["yaw"] + b
            q["hands"], q["feet"] = h, ft; q["blades"] = {s: float(MV.opened(v)) for s, v in r["blades"].items()}; out.append(pose(S, **q))
        low = np.array([min(1.2 - min(P.at("jaw", JAW_AT(0, -8, -25))[1], P.at("jaw", JAW_AT(0, -6.5, -30))[1], P.at("mask", HEAD_AT(0, 1, -31))[1]), 99) for P in out])
        tip = {s: np.array([max(0., 1.4 - min(P.at("scythe_" + s, SW[s] * (WRIST + V(9.2, 8, 41)))[1], P.at("scythe_" + s, SW[s] * (WRIST + V(8.9, 1, 27)))[1])) if r["fk"][s][0] > .5 and MV.opened(r["blades"][s]) > 50 else 0. for r, P in zip(rows, out)]) for s in "lr"}; end = np.array([max(0., 2.2 - P.tail("tail4")[1]) for P in out])
        if (low.max() <= 0 and max(t.max() for t in tip.values()) <= .3 and end.max() <= .3) or go == 3: break
        for s in "lr":          # and the floor stops an open blade: the forearm lies flatter
            if tip[s].max() > .3:
                up = gaussian_filter1d(maximum_filter1d(tip[s], 3, mode="nearest"), .8, mode="nearest") * 1.25
                for r, d in zip(rows, up): k = r["fk"][s]; r["fk"] = {**r["fk"], s: (*k[:4], k[4] + d)}
        if end.max() > .3:          # and the tail: standing up he leans on it
            for r, d in zip(rows, gaussian_filter1d(maximum_filter1d(end, 3, mode="nearest"), 1., mode="nearest")): r["tail"] = (r["tail"][0], r["tail"][1] - 2.2 * d)
        up = gaussian_filter1d(maximum_filter1d(np.maximum(0, low), 5, mode="nearest"), 1.3, mode="nearest") / .78                          # the floor stops the chin: the neck gives way, spread over some ticks
        for r, d in zip(rows, up): r["neck"] = (r["neck"][0] + d, *r["neck"][1:])
    return out
def flip(K): return {(k[:-1] + "lr"[k[-1] == "l"] if k[-2:] in ("_l", "_r") else k): [(t, (v[0], -v[1], -v[2]) if k in ("neck", "head", "chest") else -v if k in ("roll", "yaw", "tailside") else v) for t, v in ks] for k, ks in K.items()}
# ---------------------------------------------------------------- how he goes
RUNS, RSTRIDE = .70, 104.
GALLOP = gaits.Going("run")
GALLOPS = {False: GALLOP, True: gaits.Going("run", 0., True)}
def gallop(u, mouth=0.): return GALLOP.set(u, mouth)          # the charge is his gallop, no second one: gaits.py
# ---------------------------------------------------------------- blows
def mouthed(K, mouth, open_):
    """with the pistons on, the mouth stays shut and only the steel grinds"""
    if mouth: K = {**K, "jaw": open_, "maskjaw": [(open_[0][0], 0.), (open_[0][0] + .15, 14.), (open_[-1][0] - .15, 14.), (open_[-1][0], 0.)]}
    return K
CH0, CHN, CHE, CHV = .90, 26, .95, .42          # CHV: blocks a tick while he charges; the legs keep up with it
def ram(mouth):
    """he digs his knuckles in, drops his skull and lets himself fall forwards: fifteen blocks. He does not aim while he runs and cannot stop"""
    a = sets(CH0, mouthed(dict(z=[(0, 0), (.45, 12), (.72, 14), (.9, 4)], y=[(0, 0), (.45, -3), (.72, -4), (.9, -3)], pitch=[(0, 0), (.45, 5), (.72, 6), (.9, -2)], neck=[(0, (0, 0, 0)), (.30, (-4, 10, 0)), (.50, (-4, -10, 0)), (.72, (2, 0, 0)), (.9, (8, 0, 0))], head=[(0, (0, 0, 0)), (.3, (0, 0, 12)), (.5, (0, 0, -12)), (.9, (5, 0, 0))], hand_l=[(0, W0), (.12, (18, 13, -24)), (.26, (18, 6.5, -2)), (.72, (18, 6.5, -4)), (.9, (16, 12, -24))], hand_r=[(0, W0), (.30, W0), (.42, (18, 13, -24)), (.56, (18, 6.5, -2)), (.72, (18, 6.5, -4)), (.9, (16, 11, -18))], tailup=[(0, 0), (.45, 14), (.9, -10)]), mouth, [(.3, 0.), (.5, 30.), (.72, 12.), (.9, 24.)]))
    b = [gallop((i + .5) / (RUNS * FPS) * CHV * 20 / GALLOP.pace, mouth) for i in range(CHN)]; c = sets(CHE, mouthed(dict(z=[(0, -6), (.25, -12), (.55, -6), (.95, 0)], y=[(0, -3), (.2, -6), (.5, -4), (.95, 0)], pitch=[(0, 0), (.2, -9), (.5, -5), (.95, 0)], roll=[(0, 0), (.25, 7), (.6, 2), (.95, 0)], neck=[(0, (7, 0, 0)), (.2, (19, -10, 0)), (.55, (15, 8, 0)), (.95, (0, 0, 0))], head=[(0, (4, 0, 0)), (.25, (0, 0, -12)), (.6, (0, 0, 8)), (.95, (0, 0, 0))], hand_l=[(0, (17, 9, -28)), (.14, (19, 6.5, -36)), (.55, (19, 6.5, -30)), (.75, (17, 12, -20)), (.95, W0)], hand_r=[(0, (17, 11, -22)), (.18, (19, 6.5, -32)), (.45, (19, 6.5, -26)), (.62, (17, 12, -18)), (.8, W0), (.95, W0)], tailup=[(0, -8), (.2, -24), (.6, 6), (.95, 0)]), mouth, [(0., 20.), (.2, 34.), (.5, 8.), (.95, 0.)]))
    for i in range(5): b[i] = mix(a[-1], b[i], (i + 1) / 6); c[i] = mix(b[-1], c[i], (i + 1) / 6)
    rows = a[:-1] + b + c; n0 = len(a) - 1; rd = [0.]; top = CHV
    for i in range(1, len(rows)): k = i - n0; rd.append(rd[-1] + (0 if k < 0 else top * min(1, (k + 1) / 5) if k < CHN else top * max(0, 1 - (k - CHN) / 13) ** 1.3))
    return rows, dict(road=rd, strikes=[(n0 + 1, n0 + CHN + 5, "skull", 6), (n0 + 3, n0 + CHN + 3, "body", 4)], events=[(4, "scrape"), (11, "scrape"), (n0, "launch"), *[(n0 + 3 + j, "gallop") for j in range(0, CHN, 7)], (n0 + CHN + 4, "thud")], open=[n0 + CHN + 7, len(rows) - 1], tells=[0, n0])
def butt(mouth):
    K = dict(z=[(0, 0), (.40, 7), (.52, -13), (.72, -12), (1.25, 0)], y=[(0, 0), (.40, -2), (.52, -4), (1.25, 0)], pitch=[(0, 0), (.40, 5), (.52, -3), (.72, 4), (1.25, 0)], neck=[(0, (0, 0, 0)), (.24, (10, -10, 0)), (.40, (14, -12, 0)), (.52, (-3, 6, 0)), (.64, (10, 8, 0)), (.80, (14, 4, 0)), (1.25, (0, 0, 0))], head=[(0, (0, 0, 0)), (.40, (-10, 0, -14)), (.52, (2, 0, 6)), (.66, (12, 0, 8)), (1.25, (0, 0, 0))], hand_l=[(0, W0), (.42, W0), (.52, (17, 9, -28)), (.58, (17, 6.5, -32)), (.95, (17, 6.5, -32)), (1.08, (17, 11, -22)), (1.25, W0)], tailup=[(0, 0), (.4, 12), (.54, -16), (1.25, 0)])
    if mouth:          # nothing holds him now: the first one is only the way to the second, from below, thrown from the hips
        U = .46; add = dict(z=[(1.02, -2), (1.18, -19), (1.34, -17), (1.9, 0)], y=[(1.02, -6), (1.18, 1), (1.34, 0), (1.9, 0)], pitch=[(1.02, -6), (1.18, 11), (1.34, 9), (1.9, 0)], neck=[(1.02, (20, 8, 0)), (1.18, (-4, -4, 0)), (1.34, (-2, -6, 0)), (1.9, (0, 0, 0))], head=[(1.02, (-12, 0, 16)), (1.18, (10, 0, -10)), (1.34, (8, 0, -12)), (1.9, (0, 0, 0))], hand_l=[(.95, (17, 6.5, -32)), (1.06, (17, 6.5, -32)), (1.20, (17, 10, -36)), (1.34, (17, 6.5, -40)), (1.6, (17, 11, -28)), (1.9, W0)], hand_r=[(0, W0), (.95, W0), (1.06, (17, 11, -22)), (1.20, (17, 6.5, -32)), (1.55, (17, 6.5, -30)), (1.72, (17, 11, -20)), (1.9, W0)], tailup=[(1.02, 10), (1.18, -26), (1.9, 0)])
        K = {k: [q for q in K.get(k, []) if q[0] < add[k][0][0] - .02] + add[k] if k != "hand_r" else add[k] for k in {*K, *add}}
        return sets(1.9, mouthed(K, mouth, [(.1, 0.), (.38, 26.), (.50, 34.), (.56, -7.), (.8, 4.), (1.04, 42.), (1.16, 46.), (1.22, -7.), (1.6, 0.), (1.9, 0.)])), dict(strikes=[(9, 12, "skull", 3.5), (21, 25, "skull", 4)], events=[(9, "swish"), (11, "snap"), (21, "swish"), (24, "snap")], open=[28, 37], tells=[0, 9])
    return sets(1.25, mouthed(K, mouth, [(.1, 0.), (.38, 26.), (.50, 34.), (.56, -7.), (1.0, 0.)])), dict(strikes=[(9, 12, "skull", 3.5)], events=[(9, "swish"), (11, "snap")], open=[15, 24], tells=[0, 9])
def drop(mouth):
    """you crawl under him: he simply stops holding himself up"""
    K = dict(y=[(0, 0), (.35, 4), (.55, 5), (.68, -15), (1.1, -15), (1.7, 0)], pitch=[(0, 0), (.5, 4), (.68, 0), (1.7, 0)], roll=[(0, 0), (.55, -3), (.68, 3), (.9, -4), (1.1, 3), (1.7, 0)], neck=[(0, (0, 0, 0)), (.5, (-2, 0, 0)), (.68, (14, 0, 0)), (1.1, (14, 0, 0)), (1.7, (0, 0, 0))], head=[(0, (0, 0, 0)), (.5, (-10, 0, 0)), (.68, (8, 0, 0)), (1.7, (0, 0, 0))], hand_l=[(0, W0), (.5, W0), (.70, (25, 6.5, -18)), (1.15, (25, 6.5, -18)), (1.4, (20, 12, -16)), (1.6, W0), (1.7, W0)], tailup=[(0, 0), (.5, -12), (.7, 8), (1.7, 0)]); K["hand_r"] = K["hand_l"]
    return sets(1.7, mouthed(K, mouth, [(.1, 0.), (.5, 20.), (.7, 40.), (1.2, 0.)])), dict(strikes=[(11, 15, "belly", 5)], events=[(13, "slam")], open=[16, 30], tells=[0, 11])
def leap(mouth):
    """all four off the ground. He does not jump at you, he throws himself away in your direction"""
    K = dict(y=[(0, 0), (.50, -9), (.60, -4), (.78, 19), (.92, 20), (1.10, -5), (1.35, -6), (2.0, 0)], z=[(0, 0), (.5, 9), (.62, -4), (1.1, -8), (1.4, -7), (2.0, 0)], pitch=[(0, 0), (.34, -5), (.50, 11), (.64, 30), (.78, 27), (.92, 13), (1.10, -7), (1.22, -3), (1.4, -5), (2.0, 0)], neck=[(0, (0, 0, 0)), (.34, (12, 0, 0)), (.5, (0, 0, 0)), (.66, (-14, 0, 0)), (.86, (-10, 0, 0)), (1.0, (16, 0, 0)), (1.12, (24, 0, 0)), (1.26, (10, 0, 0)), (1.4, (17, 0, 0)), (2.0, (0, 0, 0))], head=[(0, (0, 0, 0)), (.5, (-6, 0, 0)), (.9, (6, 0, 0)), (2.0, (0, 0, 0))], hand_l=[(0, W0), (.52, (18, 6.5, -14)), (.66, (19, 24, -26)), (.85, (22, 42, -42)), (1.02, (16, 30, -58)), (1.10, (14, 7, -52)), (1.45, (14, 7, -50)), (1.75, (16, 13, -30)), (1.95, W0), (2.0, W0)], foot_l=[(0, (0, 0, 0)), (.56, (0, 0, 0)), (.72, (0, 12, 10)), (.95, (0, 17, 4)), (1.12, (0, 0, -4)), (1.6, (0, 0, -4)), (1.8, (0, 3, 0)), (2.0, (0, 0, 0))], blade_l=[(0, 8.), (2.0, 8.)], tailup=[(0, 0), (.5, 16), (.8, -26), (1.1, 12), (2.0, 0)])
    for k in ("hand", "foot", "blade"): K[k + "_r"] = K[k + "_l"]
    rows = sets(2.0, mouthed(K, mouth, [(.3, 0.), (.6, 20.), (.9, 50.), (1.1, 4.), (1.7, 0.)])); rd = [round(7.0 * float(sm(np.array(i / 20), .52, 1.12)), 3) for i in range(len(rows))]
    return rows, dict(road=rd, strikes=[(18, 23, "fistL", 5), (18, 23, "fistR", 5), (17, 23, "skull", 4)], events=[(11, "launch"), (22, "slam")], open=[26, 39], tells=[0, 11])
def skid(mouth):
    """the charge went past you: everything he has is dug in, the back end comes round before the front has understood"""
    K = dict(y=[(0, -3), (.15, -9), (.5, -8), (.8, -2)], z=[(0, -6), (.15, 6), (.5, 5), (.8, 0)], pitch=[(0, -3), (.15, 8), (.5, 3), (.8, 0)], roll=[(0, 0), (.2, 12), (.5, 8), (.8, 0)], yaw=[(0, 0), (.2, 10), (.5, 16), (.8, 0)], neck=[(0, (8, 0, 0)), (.2, (10, -24, 0)), (.5, (8, -26, 0)), (.8, (0, 0, 0))], head=[(0, (4, 0, 0)), (.2, (0, -8, -14)), (.8, (0, 0, 0))], hand_l=[(0, (17, 9, -28)), (.12, (26, 6.5, -32)), (.55, (26, 6.5, -32)), (.8, W0)], hand_r=[(0, (17, 11, -22)), (.16, (22, 6.5, -18)), (.5, (22, 6.5, -18)), (.66, (18, 12, -15)), (.8, W0)], tailside=[(0, 6), (.25, 34), (.5, 28), (.8, 6)], tailup=[(0, -10), (.2, -20), (.8, 0)])
    return sets(.8, mouthed(K, mouth, [(0., 20.), (.2, 38.), (.7, 0.), (.8, 0.)])), dict(events=[(1, "skid"), (4, "thud")])
def spill(mouth, right=False):
    """too heavy to stop (his word, 2027-01-01, 10:33): the arms fold under him, he comes down on shoulder and belly and slides, the back end overtakes the front; and all the way the head stands up towards you and the mouth works. Then he has to get all that weight up again. The way he slides and how the head follows you: ares.js, gaze"""
    b = [(.0, 24.), (.22, 46.), (.42, 52.), (.50, -7.), (.62, 30.), (.82, 52.), (.90, -7.), (1.04, 30.), (1.22, 52.), (1.30, -7.), (1.7, 14.), (2.4, 4.), (3.1, 0.)]
    K = dict(y=[(0, -3), (.16, -8), (.34, -19), (.5, -17.5), (.7, -19), (1.7, -19), (2.1, -14), (2.6, -6), (3.1, 0)], z=[(0, -4), (.2, -10), (.5, -4), (1.7, 0), (3.1, 0)], pitch=[(0, -3), (.2, -10), (.36, -3), (.55, 2), (1.0, 0), (1.7, 0), (2.15, 7), (2.6, 2), (3.1, 0)], roll=[(0, 0), (.2, 8), (.40, 25), (.7, 20), (1.2, 23), (1.7, 21), (2.2, 7), (2.7, -3), (3.1, 0)], yaw=[(0, 0), (.3, 6), (.9, 13), (1.6, 11), (2.4, 2), (3.1, 0)],
             chest=[(0, (0, 0, 0)), (.3, (-4, 0, 0)), (.7, (7, 0, -7)), (1.7, (6, 0, -6)), (2.4, (0, 0, 0)), (3.1, (0, 0, 0))], neck=[(0, (4, 0, 0)), (.18, (-4, 0, 0)), (.36, (22, 0, -8)), (.50, (-2, 0, -10)), (.78, (24, 0, -8)), (.92, (-2, 0, -10)), (1.18, (24, 0, -8)), (1.32, (-2, 0, -10)), (1.7, (8, 0, -8)), (2.2, (4, 0, 0)), (3.1, (0, 0, 0))], head=[(0, (0, 0, 0)), (.34, (12, 0, 12)), (.50, (-10, 0, -10)), (.78, (12, 0, 10)), (.92, (-10, 0, -12)), (1.18, (12, 0, 12)), (1.32, (-10, 0, -8)), (1.8, (0, 0, 0)), (3.1, (0, 0, 0))],
             hand_l=[(0, (17, 9, -26)), (.18, (22, 6.5, -24)), (.40, (30, 6.5, -6)), (.9, (33, 6.5, 2)), (1.7, (31, 6.5, -2)), (1.95, (26, 10, -14)), (2.15, (22, 6.5, -24)), (2.7, (18, 9, -18)), (2.9, W0), (3.1, W0)], hand_r=[(0, (17, 11, -20)), (.2, (21, 6.5, -32)), (.45, (27, 6.5, -36)), (.9, (28, 6.5, -32)), (1.7, (27, 6.5, -30)), (2.35, (24, 6.5, -26)), (2.55, (19, 12, -20)), (2.75, W0), (3.1, W0)], foot_l=[(0, (0, 0, 0)), (.3, (4, 1, 14)), (.9, (9, 0, 16)), (1.8, (8, 0, 12)), (2.15, (3, 4, 2)), (2.4, (0, 0, 0)), (3.1, (0, 0, 0))], foot_r=[(0, (0, 0, 0)), (.3, (2, 1, 9)), (.9, (3, 0, 8)), (1.8, (3, 0, 6)), (2.35, (2, 4, 0)), (2.6, (0, 0, 0)), (3.1, (0, 0, 0))],
             blade_l=[(0, 8.), (.4, 14.), (1.7, 14.), (2.6, 8.), (3.1, 8.)], tailside=[(0, 6), (.4, 26), (1.3, 20), (2.4, 6), (3.1, 6)], tailup=[(0, -10), (.3, -30), (.8, 4), (1.7, 8), (3.1, 0)])
    return sets(3.1, mouthed(flip(K) if right else K, mouth, b)), dict(strikes=[(3, 30, "body", 4), (8, 10, "skull", 4), (16, 18, "skull", 4), (24, 26, "skull", 4.5)], events=[(1, "skid"), (7, "fall"), (10, "snap"), (18, "snap"), (26, "snap"), (38, "groan"), (43, "thud")], open=[32, 58], tells=[0, 4])
LIFT = dict(sweep=.15, chop=.15, back=.10, reap=.15)
def blow(f, right=False, *a):
    """one of blows.py: (seconds, channels, jaw, what the script knows) -> as the others here"""
    def made(mouth):
        sec, K, jaw, x = f(*a); K = dict(K)
        if d := LIFT.get(f.__name__):          # so much weight is not up in four ticks: the lifting takes longer, the blow itself does not
            w = lambda t: t + d * min(1., t / .22); up = round(d * FPS); K = {k: [(w(t), v) for t, v in ks] for k, ks in K.items()}; jaw = [(w(t), v) for t, v in jaw]; sec += d; x = {**x, "strikes": [(p + up, q + up, *r) for p, q, *r in x["strikes"]], "events": [(t + up if t > 4 else t, e) for t, e in x["events"]], "open": [t + up for t in x["open"]], "tells": [0, x["tells"][1] + up]}
        if "tongue" in K or f.__name__ in ("roar", "burst"): K = {**K, "jaw": jaw, "maskjaw": [(0, 0. if f.__name__ in ("roar", "burst") else 14.), (.5, 14.), (sec - .25, 14.), (sec, 0.)]} if mouth else K
        else: K = mouthed(K, mouth, jaw)
        if right:
            K = flip(K); sw = lambda n: n[:-1] + "RL"[n[-1] == "R"] if n[-1] in "LR" and n[:-1] in ("blade", "fist") else n; x = {**x, "strikes": [(p, q, sw(l), w) for p, q, l, w in x["strikes"]]}
        return sets(sec, K), x
    return made
def frenzy(mouth):
    """phase 3: nothing in him says stop. Left, right, the first blade again from above, and the face: each grown out of the one before"""
    made = [f(mouth) for f in (blow(blows.sweep), blow(blows.sweep, True), blow(blows.chop), butt)]; parts = [(made[0], 3)]; now = made[0]
    for m, warn in zip(made[1:], (.54, .50, .48)): now = flowed(now, m, warn, 7); parts.append((now, 0))
    rows, st, ev, links = [], [], [], []
    for i, ((r, x), a) in enumerate(parts):
        b = len(r) if i == 3 else max(q[1] for q in x["strikes"]) + 2; n0 = len(rows); links += [n0] * (i > 0); rows += r[a:b]; st += [(n0 + q[0] - a, n0 + q[1] - a, q[2], q[3] * .8) for q in x["strikes"]]; ev += [(n0 + t - a, w) for t, w in x["events"] if a <= t < b]
    n = len(rows); return rows, dict(road=[round(3.6 * min(1, i / (n - 12)), 3) for i in range(n)], strikes=st, events=ev, open=[n - 12, n - 2], tells=[0, 9], links=links)
def flowed(A, B, warn, over=9):
    """B, begun where A has ended: no standing up straight in between. warn: seconds in which it can still be read"""
    (ra, xa), (rb, xb) = A, B; last = max(q[1] for q in xa["strikes"]) + 2; first = min(q[0] for q in xb["strikes"]); d = max(0, first - round(warn * FPS)); rows = [dict(q) for q in rb[d:]]
    for j in range(min(over, len(rows))): w = (j + 1) / (over + 1); rows[j] = mix(ra[min(len(ra) - 1, last + int(.4 * j))], rows[j], w * w * (3 - 2 * w))
    for n in "lr":          # the arm that has struck goes home its own way, lifted and folding, while the rest of him is already at the next thing. Unless it is this arm again
        if max(r["fk"][n][0] for r in rb) > .05 or max(r["fk"][n][0] for r in ra) < .05: continue
        left = len(ra) - last
        for j in range(min(left, len(rows))):
            q, w = ra[last + j], max(0., (j - left + 7) / 7); g = lambda a_, b_: np.asarray(a_, float) * (1 - w) + np.asarray(b_, float) * w; k = rb[min(len(rb) - 1, d + j)]
            rows[j] = {**rows[j], "hands": {**rows[j]["hands"], n: g(q["hands"][n], k["hands"][n])}, "fk": {**rows[j]["fk"], n: tuple(g(q["fk"][n], k["fk"][n]))}, "blades": {**rows[j]["blades"], n: g(q["blades"][n], k["blades"][n])}}
    cut = lambda q: [t - d for t in q]; x = {**xb, "strikes": [(p - d, q - d, l, w) for p, q, l, w in xb["strikes"]], "events": [(max(1, t - d), w) for t, w in xb["events"] if t - d > -4], "open": cut(xb["open"]), "tells": [0, first - d]}; x.pop("links", None)
    if "road" in xb: x["road"] = [v - xb["road"][d] for v in xb["road"][d:]]
    return rows, x
# ---------------------------------------------------------------- what happens to him
def stagger(mouth):
    """struck off his balance: head first, then the shoulders, then all that weight goes after them and every limb in turn has to catch it"""
    K = dict(x=[(0, 0), (.22, -3), (.5, -8), (.95, -6), (1.8, 0)], z=[(0, 0), (.14, 8), (.45, 11), (1.0, 7), (1.8, 0)], y=[(0, 0), (.10, 2), (.34, -8), (.48, -5), (.72, -9), (.95, -5), (1.25, -4), (1.8, 0)], roll=[(0, 0), (.16, 9), (.42, 14), (.72, -11), (1.1, 5), (1.45, -2), (1.8, 0)], yaw=[(0, 0), (.2, -6), (.5, -11), (1.0, -5), (1.8, 0)], pitch=[(0, 0), (.14, 9), (.42, -4), (.72, 3), (1.1, -2), (1.8, 0)],
             chest=[(0, (0, 0, 0)), (.18, (-4, 10, 0)), (.5, (4, -10, 0)), (.9, (0, 6, 0)), (1.8, (0, 0, 0))], neck=[(0, (0, 0, 0)), (.10, (-12, 24, 0)), (.30, (14, 14, 0)), (.52, (20, -20, 0)), (.86, (6, 13, 0)), (1.2, (8, -6, 0)), (1.8, (0, 0, 0))], head=[(0, (0, 0, 0)), (.12, (-12, 0, 30)), (.34, (12, 0, 12)), (.58, (10, 0, -24)), (.94, (0, 0, 15)), (1.3, (2, 0, -7)), (1.8, (0, 0, 0))],
             hand_l=[(0, W0), (.10, W0), (.22, (23, 13, -18)), (.34, (28, 6.5, -20)), (1.16, (28, 6.5, -20)), (1.30, (22, 12, -17)), (1.44, W0), (1.8, W0)], hand_r=[(0, W0), (.40, W0), (.54, (17, 13, -12)), (.66, (23, 6.5, -6)), (1.42, (23, 6.5, -6)), (1.56, (19, 12, -11)), (1.70, W0), (1.8, W0)], foot_l=[(0, (0, 0, 0)), (.30, (0, 0, 0)), (.42, (3, 6, 5)), (.54, (6, 0, 7)), (1.28, (6, 0, 7)), (1.40, (3, 5, 3)), (1.52, (0, 0, 0)), (1.8, (0, 0, 0))], foot_r=[(0, (0, 0, 0)), (.56, (0, 0, 0)), (.68, (3, 6, 6)), (.80, (5, 0, 10)), (1.52, (5, 0, 10)), (1.63, (2, 5, 4)), (1.74, (0, 0, 0)), (1.8, (0, 0, 0))],
             tailup=[(0, 0), (.15, -24), (.6, 10), (1.1, -4), (1.8, 0)], tailside=[(0, 0), (.25, 18), (.6, -20), (1.0, 12), (1.8, 0)])
    return sets(1.8, mouthed(K, mouth, [(.0, 0.), (.14, 46.), (.40, 8.), (.6, 26.), (1.0, 8.), (1.4, 0.)])), dict(events=[(1, "pain"), (7, "thud"), (13, "thud")], open=[2, 32])
def harpoon(mouth):
    """a heron before a pond: all of him sinks back on his haunches and the neck folds up, and then nothing moves, only the jaw trembles. Then everything he weighs goes after the tongue at once. Whoever is on it: chew in blows.py"""
    K = dict(z=[(0, 0), (.22, 8), (.42, 12), (.60, 13), (.70, -8), (.82, -10), (1.02, -7), (1.3, 5), (1.8, 0)], y=[(0, 0), (.22, -3), (.42, -7), (.60, -8), (.70, 0), (.95, -1), (1.3, -2), (1.8, 0)], pitch=[(0, 0), (.25, 3), (.42, 5), (.60, 6), (.70, 0), (.95, 0), (1.3, 5), (1.8, 0)], yaw=[(0, 0), (.42, 5), (.60, 6), (.70, 0), (1.0, 0), (1.3, -5), (1.8, 0)], chest=[(0, (0, 0, 0)), (.42, (5, 0, 0)), (.60, (6, 0, 0)), (.72, (-4, 0, 0)), (1.0, (-2, 0, 0)), (1.35, (3, 0, 0)), (1.8, (0, 0, 0))],
             neck=[(0, (0, 0, 0)), (.25, (16, -4, 0)), (.42, (25, -6, 0)), (.60, (27, -6, 0)), (.70, (5, 0, 0)), (.95, (4, 0, 0)), (1.16, (16, 5, 0)), (1.35, (15, 4, 0)), (1.8, (0, 0, 0))], head=[(0, (0, 0, 0)), (.42, (-24, 0, 10)), (.60, (-28, 0, 11)), (.70, (-13, 0, 0)), (.95, (-4, 0, -8)), (1.2, (-10, 0, 8)), (1.5, (0, 0, -4)), (1.8, (0, 0, 0))],
             jaw=[(0, 0), (.40, 12), (.45, 15), (.49, 12), (.53, 15), (.57, 12), (.62, 16), (.70, 20), (1.2, 22), (1.36, 15), (1.44, -6), (1.6, 6), (1.8, 0)], maskjaw=[(0, 0), (.36, 16), (1.4, 16), (1.55, 0), (1.8, 0)], mask=[(0, 0), (.36, 22), (1.4, 22), (1.55, 0), (1.8, 0)], tongue=[(0, 0), (.62, -.04), (.70, 1), (.95, .97), (1.38, 0), (1.8, 0)],
             hand_l=[(0, W0), (.14, W0), (.24, (19, 10, -14)), (.34, (20, 6.5, -12)), (.62, (20, 6.5, -12)), (.69, (18, 11, -24)), (.76, (18, 6.5, -32)), (1.25, (18, 6.5, -32)), (1.42, (18, 12, -22)), (1.58, W0), (1.8, W0)], hand_r=[(0, W0), (1.45, W0), (1.8, W0)], tailup=[(0, 0), (.42, 14), (.60, 15), (.72, -26), (1.0, -8), (1.35, 8), (1.8, 0)], tailside=[(0, 6), (.5, -8), (.75, 14), (1.8, 6)])
    return sets(1.8, K), dict(strikes=[(13, 20, "tongue", 4)], events=[(6, "groan"), (13, "tongue")], open=[22, 35], tells=[0, 13])
def pant(mouth):
    """spent: the chin lies on the ground and the whole animal goes up and down with the air"""
    T = np.arange(.45, 3.0, .32); br = lambda a, b: [(t, a + b * (i % 2)) for i, t in enumerate(T)]; side = lambda a: [(t, a * math.sin(.9 * i)) for i, t in enumerate(T)]
    K = dict(y=[(0, 0), *br(-12, 5.0), (3.2, -9), (3.6, 0)], z=[(0, 0), (.4, 4), *[(t, 4 + 1.6 * (i % 2)) for i, t in enumerate(T)][1:], (3.6, 0)], pitch=[(0, 0), *br(-7, 3.5), (3.2, -5), (3.6, 0)], roll=[(0, 0), *side(3.5), (3.6, 0)], x=[(0, 0), *side(-1.5), (3.6, 0)], chest=[(0, (0, 0, 0)), *[(t + .05, (-5 + 9 * (i % 2), 0, 0)) for i, t in enumerate(T)], (3.6, (0, 0, 0))], neck=[(0, (0, 0, 0)), *[(t + .09, (6 + 8 * (i % 2), 4 * math.sin(.9 * i - .6), 0)) for i, t in enumerate(T)], (3.25, (10, 0, 0)), (3.6, (0, 0, 0))], head=[(0, (0, 0, 0)), *[(t + .13, (-3 + 6 * (i % 2), 0, 9 + 3 * math.sin(.9 * i))) for i, t in enumerate(T)], (3.3, (-8, 0, -4)), (3.6, (0, 0, 0))],
             hand_l=[(0, W0), (.12, W0), (.26, (22, 11, -19)), (.38, (26, 6.5, -21)), (3.02, (26, 6.5, -21)), (3.18, (21, 12, -18)), (3.32, W0), (3.6, W0)], hand_r=[(0, W0), (.26, W0), (.40, (21, 11, -12)), (.52, (25, 6.5, -10)), (3.2, (25, 6.5, -10)), (3.36, (20, 11, -13)), (3.5, W0), (3.6, W0)], tailup=[(0, 0), (.5, 16), (3.1, 16), (3.6, 0)], tailside=[(0, 6), (1.6, -5), (3.6, 6)], tongue=[(0, 0), (3.6, 0)])
    if mouth: K["tongue"] = [(0, 0), (.6, .05), (3.1, .06), (3.3, 0), (3.6, 0)]
    return sets(3.6, mouthed(K, mouth, [(0., 0.), (.4, 24.), *[(float(t) + .06, 18. + 16 * (i % 2)) for i, t in enumerate(T)][1:], (3.3, 6.), (3.5, 0.)])), dict(events=[(9, "thud"), *[(16 + 13 * i, "breath") for i in range(4)]], open=[4, 66])
LIFTED = 90.          # so many units his hips hang above where they stand; 8 are one block in the game
CROSS = {"l": (1., 136, 58, -112, 24), "r": (1., 136, 58, -112, 35)}          # his word, 21:00: the arms as a cross over the chest, the blades to be seen: one forearm lies on the other, the scythes stand in a V over the belly
def dangle(t=0.):
    """rolled up, head down, on three chains by the stumps of tail and wings (his word, 2027-01-01, 20:04 and 20:20: "fold up in a snug position like a chrysalis", "head down"): the neck rolled in, the skull on the breast between the forearms,
    the arms crossed over the breast, the hind legs under the fists. One drop, heavy end down. t turns it a little"""
    w = math.sin(2 * math.pi * t); v = math.sin(2 * math.pi * t + 1.1)
    return dict(y=LIFTED, pitch=-90 + .8 * v, roll=.9 * w, yaw=4.0 * v, chest=(-4, 0, 0), neck=(-96, 0, 0), head=(-88, 0, 0), jaw=0., fk_l=CROSS["l"], fk_r=CROSS["r"], blade_l=92., blade_r=92., foot_l=CURL, foot_r=CURL, tailup=.8 * v, tailside=0.)
CURL = (0., 100., 14.5)          # where the hind feet lie then, from where they stand
def hang(mouth):
    """how the player finds him: shut like a fist, for who knows how long. He turns a little, he does not breathe, and the chains creak"""
    n = 24; K = {}
    for i in range(n + 1):
        for k, v in dangle(i / n).items(): K.setdefault(k, []).append((8. * i / n, v))
    return sets(8., K, True), dict(events=[(40, "creak"), (118, "creak")])
def cut(mouth):
    """the chains give way, the wings first, then the tail. He falls shut as he is, strikes the iron with the nape, stands on it for the blink of an eye and goes over; it throws him open. He lies there as long as it takes to hope, and then the arms push"""
    D = dangle(); K = {k: [(0, v), (.30, v)] for k, v in D.items()}; a, b = .74, 1.22          # when the nape strikes, when the belly does
    K["pitch"] = [(0, -90), (.10, -90), (.20, -84), (.30, -92), (a, -90), (a + .14, -84), (b - .10, -30), (b, 4), (b + .10, 9), (b + .24, -4), (2.6, -4), (3.2, 3), (3.8, 0)]; K["y"] = [(0, LIFTED), (.30, LIFTED - 1), (.54, 74), (a, 51), (a + .07, 54), (a + .17, 50), (a + .30, 34), (b, -15), (b + .10, -11), (b + .22, -16), (2.6, -16), (3.2, -7), (3.8, 0)]
    K["roll"] += [(a, 0), (b, 6), (b + .25, 9), (2.6, 8), (3.1, -4), (3.8, 0)]; K["yaw"] += [(a, 3), (b, 2), (3.8, 0)]; K["z"] = [(0, 0), (a, 0), (b, 3), (2.6, 2), (3.8, 0)]
    K["chest"] += [(a, (-4, 0, 0)), (b, (-8, 0, 0)), (1.7, (0, 0, 0)), (3.3, (6, 0, 0)), (3.8, (0, 0, 0))]; K["neck"] += [(a + .10, (-96, 0, 0)), (b - .04, (-22, 0, 0)), (b + .06, (-12, 0, 0)), (b + .18, (12, 4, 0)), (1.6, (2, 6, 0)), (2.55, (2, 6, 0)), (2.85, (10, -14, 0)), (3.2, (16, 8, 0)), (3.8, (0, 0, 0))]; K["head"] += [(a + .10, (-88, 0, 0)), (b - .04, (-20, 0, 0)), (b + .06, (-10, 0, 8)), (1.7, (0, 0, 16)), (2.55, (0, 0, 16)), (2.8, (4, 0, -14)), (3.0, (4, 0, 12)), (3.3, (0, 0, -6)), (3.8, (0, 0, 0))]
    for n, (p, q) in dict(l=(29, -10), r=(26, -24)).items():
        K["fk_" + n] += [(a + .10, CROSS[n]), (b - .14, (1., 96, 20, 40, 10)), (b - .03, (.6, 70, -30, 20, -30)), (b + .05, (0., 70, -30, 20, -30))]; K["hand_" + n] = [(0, (p, 6.5, q)), (2.65, (p, 6.5, q)), *([(2.8, (22, 12, -16)), (2.94, W0)] if n == "l" else [(3.06, (21, 12, -18)), (3.22, W0)]), (3.8, W0)]
        K["blade_" + n] += [(a + .1, 92.), (b, 60.), (1.7, FOLD), (3.8, FOLD)]; K["foot_" + n] += [(a + .1, CURL), (b - .12, (2, 34, 12)), (b, (4, 0, 4)), (3.0, (4, 0, 4)), (3.15, (2, 4, 2)), (3.3, (0, 0, 0)), (3.8, (0, 0, 0))]
    K["tailup"] += [(a, 14), (b - .1, -26), (b, 10), (b + .12, -6), (1.7, 16), (2.9, 14), (3.8, 0)]; K["tailside"] += [(1.9, 10), (3.8, 6)]; K["jaw"] = [(0, 0), (3.8, 0)]
    return sets(3.8, K), dict(events=[(1, "snap_chain"), (6, "snap_chain"), (round(a * 20), "crash"), (round(b * 20), "stomp"), (round(b * 20) + 4, "thud"), (48, "groan"), (60, "swish")])
def crash(mouth):
    """his own charge, stopped by something harder than he is. The skull stands still and the rest does not: the rump comes up behind it, falls back, he sits there; the head hangs and swings; he shakes it like a wet dog and gets up one arm after the other"""
    shake = [(1.62 + .09 * i, (-1) ** i * (20 - 1.5 * i)) for i in range(8)]
    K = dict(z=[(0, -6), (.10, -12), (.24, 2), (.46, 13), (1.5, 12), (2.3, 6), (2.7, 0)], y=[(0, -2), (.14, 5), (.24, 6), (.44, -13), (.54, -10.5), (.66, -12.5), (1.5, -12), (2.0, -9), (2.35, -4), (2.7, 0)], roll=[(0, 0), (.14, -7), (.45, 9), (.9, -5), (1.35, 6), (1.7, 0), (2.1, -7), (2.4, 4), (2.7, 0)], yaw=[(0, 0), (.14, 5), (.45, -8), (1.5, -6), (2.7, 0)], pitch=[(0, 0), (.14, -13), (.24, -11), (.44, 9), (.54, 6), (.66, 8), (1.5, 6), (2.0, 7), (2.35, 3), (2.7, 0)],
             chest=[(0, (0, 0, 0)), (.12, (12, 6, 0)), (.45, (-6, -6, 0)), (.9, (3, 5, 0)), (1.4, (3, -5, 0)), (2.7, (0, 0, 0))], neck=[(0, (6, 0, 0)), (.08, (22, 14, 0)), (.16, (-16, 18, 0)), (.44, (20, -14, 0)), (.62, (-4, -10, 0)), (.78, (1, 2, 0)), (1.0, (-5, 17, 0)), (1.18, (0, 2, 0)), (1.40, (-5, -15, 0)), (1.56, (6, 0, 0)), *[(t, (8, .45 * v, 0)) for t, v in shake], (2.7, (0, 0, 0))], head=[(0, (0, 0, 0)), (.1, (16, 0, 26)), (.2, (-14, 0, 20)), (.46, (14, 0, -18)), (.68, (-8, 0, -12)), (1.02, (-6, 0, 20)), (1.42, (-6, 0, -20)), *[(t + .03, (2, 0, 1.5 * v)) for t, v in shake], (2.45, (0, 0, 0)), (2.7, (0, 0, 0))],
             hand_l=[(0, (17, 14, -26)), (.14, (24, 16, -30)), (.28, (29, 15, -14)), (.42, (29, 6.5, -12)), (1.72, (29, 6.5, -12)), (1.9, (23, 12, -18)), (2.02, (18, 6.5, -20)), (2.44, (18, 6.5, -20)), (2.56, (17, 9, -17)), (2.68, W0), (2.7, W0)], hand_r=[(0, (17, 12, -20)), (.12, (22, 13, -28)), (.30, (25, 14, -16)), (.46, (25, 6.5, -20)), (2.08, (25, 6.5, -20)), (2.24, (20, 12, -17)), (2.38, W0), (2.7, W0)], foot_l=[(0, (0, 0, 0)), (.06, (0, 0, 0)), (.17, (1, 9, 2)), (.28, (3, 7, -4)), (.42, (5, 0, -6)), (2.2, (5, 0, -6)), (2.32, (2, 4, -3)), (2.44, (0, 0, 0)), (2.7, (0, 0, 0))], foot_r=[(0, (0, 0, 0)), (.05, (0, 0, 0)), (.16, (1, 7, 0)), (.27, (2, 5, -6)), (.40, (4, 0, -9)), (2.4, (4, 0, -9)), (2.5, (2, 4, -4)), (2.62, (0, 0, 0)), (2.7, (0, 0, 0))],
             tailup=[(0, 0), (.15, -34), (.5, 16), (.7, 8), (1.5, 12), (2.7, 0)], tailside=[(0, 0), (.3, 10), (.95, -14), (1.38, 12), (2.0, -6), (2.7, 0)])
    return sets(2.7, mouthed(K, mouth, [(0., 20.), (.10, -5.), (.3, 50.), (.5, 20.), (.95, 34.), (1.4, 26.), (1.62, 6.), (1.9, 16.), (2.4, 0.)])), dict(events=[(1, "crash"), (9, "thud"), (20, "breath"), (34, "swish"), (38, "groan")], open=[3, 50])
def rub(mouth):
    """his own words: like a dog. One side of the face along the floor, the other side, harder; then he sits back and claws at it with both hands"""
    sw = [(1.0, 20), (1.45, -22), (1.9, 24), (2.3, -24), (2.7, 24)]
    K = dict(y=[(0, 0), (.6, -10), (2.8, -10), (3.3, -2), (5.0, -1), (5.4, 0)], pitch=[(0, 0), (.6, -8), (2.8, -8), (3.3, 16), (4.9, 18), (5.4, 6)], z=[(0, 0), (.6, 4), *[(t, 4 - 5 * (i % 2)) for i, (t, _) in enumerate(sw)], (3.3, 5), (5.4, 0)], yaw=[(0, 0), *[(t, .35 * v) for t, v in sw], (3.3, 0), (5.4, 0)], neck=[(0, (0, 0, 0)), (.6, (10, 0, 0)), *[(t, (11, .8 * v, 0)) for t, v in sw], (3.3, (-18, 0, 0)), *[(3.6 + .22 * i, (-20 + 4 * (i % 2), 9 * (-1) ** i, 0)) for i in range(6)], (5.1, (6, 0, 0)), (5.4, (10, 0, 0))], head=[(0, (0, 0, 0)), (.6, (0, 0, 0)), *[(t, (0, 0, 2.1 * v)) for t, v in sw], (3.3, (-16, 0, 0)), *[(3.6 + .22 * i, (-18, 0, 16 * (-1) ** i)) for i in range(6)], (5.1, (10, 0, 0)), (5.4, (8, 0, 0))],
        hand_l=[(0, W0), (.5, (20, 6.5, -6)), (2.9, (20, 6.5, -6)), (3.3, (17, 34, -40)), *[(3.6 + .44 * i, (13, 42, -46)) for i in range(3)], *[(3.82 + .44 * i, (15, 24, -52)) for i in range(3)], (5.1, (34, 30, -34)), (5.4, (26, 14, -20))], blade_l=[(0, FOLD), (3.3, (-60, 14, -30)), (4.9, (-70, 14, -34)), (5.1, (-96, -50, -20)), (5.4, (-60, 0, -14))], tailup=[(0, 0), (.6, -18), (2.8, -14), (3.4, 6), (5.4, 0)]); K["hand_l"] = sorted(K["hand_l"]); K["hand_r"] = sorted([(t, v) for t, v in K["hand_l"] if not 3.5 < t < 5.0] + [(3.6 + .44 * i, (15, 24, -52)) for i in range(3)] + [(3.82 + .44 * i, (13, 42, -46)) for i in range(3)]); K["blade_r"] = K["blade_l"]
    return sets(5.4, K), dict(events=[(6, "groan"), *[(round(t * 20) - 5, "scrape") for t, _ in sw], (68, "groan"), *[(76 + 4 * i, "claw") for i in range(6)], (102, "burst")])
def topple(mouth):
    """weakened and blind he goes over his own hands, over and down, biting all the way"""
    K = dict(y=[(0, -2), (.35, -7), (.7, -14), (1.0, -16), (3.0, -17)], z=[(0, 0), (.35, -10), (1.0, -12), (3.0, -12)], pitch=[(0, 0), (.35, -14), (.8, -7), (3.0, -6)], roll=[(0, 0), (.35, 6), (.8, 17), (1.1, 14), (3.0, 15)], neck=[(0, (8, 0, 0)), (.3, (26, 0, 0)), (.6, (18, -14, 0)), (.85, (20, 12, 0)), (1.1, (18, -12, 0)), (1.35, (17, 6, 0)), (1.8, (11, 0, 0)), (3.0, (10, 0, 0))], head=[(0, (0, 0, 0)), (.6, (0, 0, 20)), (.85, (0, 0, -18)), (1.35, (0, 0, 10)), (3.0, (0, 0, 14))], hand_l=[(0, (16, 12, -24)), (.3, (18, 7, -34)), (.8, (30, 6.5, -26)), (3.0, (30, 6.5, -26))], hand_r=[(0, (16, 12, -20)), (.35, (14, 10, -6)), (.8, (16, 6.5, 4)), (3.0, (16, 6.5, 4))], tailup=[(0, 0), (.35, -30), (.9, 14), (3.0, 17)])
    return sets(3.0, mouthed(K, mouth, [(0., 20.), (.3, 50.), (.45, 0.), (.6, 46.), (.75, 0.), (.9, 40.), (1.05, 4.), (1.3, 22.), (3.0, 20.)])) , dict(events=[(6, "launch"), (9, "snap"), (14, "slam"), (15, "snap"), (21, "snap"), (30, "breath")])
def die(mouth):
    """his word, 2027-01-01, 20:04, after the end of a bull in the ring: nobody strikes him down. In the middle of it he stops. He stands, he sways, the head sinks; he coughs, and the blood comes, three times, more each time, and he looks for his feet.
    The forelegs fold first. He lifts the head once more as if somebody had called; then the rest of him goes down, flat on the belly, the back up, for there is something in it"""
    st = [(.55, 0), (1.3, 3.2), (2.1, -3.0), (2.75, 2.2), (3.5, -4.6), (4.15, 3.8), (4.8, -2.5)]          # he sways
    K = dict(z=[(0, 0), (.35, -7), (.6, -9), (2.3, -8), (2.5, -10), (3.2, -9), (3.35, -12), (4.3, -12), (5.2, -17), (6.9, -17), (7.5, -19), (9.5, -19)], y=[(0, 0), (.35, -3), (.6, -.5), (1.3, -1.5), (1.7, -.6), (2.1, -2), (2.35, .5), (2.5, -3), (3.2, -2.5), (3.4, -5), (4.2, -4), (4.9, -7), (5.35, -13), (5.5, -12), (5.7, -13), (6.9, -12.5), (7.35, -19.5), (7.5, -18), (7.7, -21.5), (9.5, -22)],
             pitch=[(0, 0), (.35, -5), (.6, 1), (2.1, -2), (2.35, 3), (2.5, -5), (3.2, -2), (3.4, -7), (4.3, -6), (4.9, -10), (5.35, -19), (5.7, -17), (6.3, -14), (6.9, -16), (7.35, 1), (7.5, -1), (9.5, -.5)], roll=[(0, 0), *st, (5.35, 3), (6.9, 2), (7.4, -1.5), (9.5, 0)], x=[(0, 0), *[(t, .55 * v) for t, v in st], (5.4, 0), (9.5, 0)], yaw=[(0, 0), (1.3, -2), (3.5, 3), (4.8, -2), (7.4, 0), (9.5, 0)],
             chest=[(0, (0, 0, 0)), (1.3, (2, 0, 0)), (1.7, (-3, 0, 0)), (2.1, (2, 0, 0)), (2.35, (6, 0, 0)), (2.5, (-9, 0, 0)), (3.2, (3, 0, 0)), (3.38, (-11, 0, 0)), (4.0, (3, 0, 0)), (4.25, (-9, 0, 0)), (5.3, (0, 0, 0)), (6.3, (7, 0, 0)), (7.4, (0, 0, 0)), (9.5, (0, 0, 0))],
             neck=[(0, (0, 0, 0)), (.35, (14, 0, 0)), (.7, (4, 0, 0)), (1.3, (-8, 4, 0)), (2.1, (-16, -4, 0)), (2.33, (-2, 0, 0)), (2.5, (-26, 0, 0)), (3.0, (-22, 3, 0)), (3.2, (-6, 0, 0)), (3.38, (-30, 0, 0)), (3.9, (-26, -4, 0)), (4.1, (-10, 0, 0)), (4.25, (-32, 0, 0)), (4.9, (-22, 4, 0)), (5.4, (4, 0, 0)), (5.9, (6, 0, 0)), (6.4, (34, 5, 0)), (6.75, (32, 6, 0)), (7.4, (14, 0, 0)), (7.6, (12, 2, 0)), (9.5, (12, 2, 0))],
             head=[(0, (0, 0, 0)), (.7, (0, 0, 0)), (1.3, (-4, 0, 6)), (2.1, (-8, 0, -6)), (2.33, (6, 0, 0)), (2.5, (-14, 0, 4)), (3.2, (4, 0, -4)), (3.38, (-16, 0, 6)), (4.1, (2, 0, 4)), (4.25, (-18, 0, -5)), (5.4, (0, 0, 0)), (6.4, (10, 0, -9)), (6.75, (9, 0, -9)), (7.4, (0, 0, 5)), (9.5, (0, 0, 7))], tailup=[(0, 0), (.4, 14), (1.3, -8), (3.4, 10), (5.4, 12), (7.4, 4), (7.6, 8), (9.5, 4)], tailside=[(0, 6), (1.3, 3), (5, 1), (9.5, 0)])
    up = (19, 10, -21); K["hand_l"] = [(0, W0), (.3, (18, 9, -24)), (.45, (18, 6.5, -25)), (3.45, (18, 6.5, -25)), (3.6, up), (3.75, (23, 6.5, -24)), (4.9, (23, 6.5, -24)), (5.3, (25, 6.5, -3)), (7.2, (25, 6.5, -3)), (7.5, (32, 6.5, -8)), (9.5, (33, 6.5, -8))]; K["hand_r"] = [(0, W0), (.5, (17, 9, -19)), (.62, (17, 6.5, -18)), (2.6, (17, 6.5, -18)), (2.75, up), (2.9, (22, 6.5, -15)), (4.15, (22, 6.5, -15)), (4.3, (23, 9, -20)), (4.42, (24, 6.5, -22)), (4.95, (24, 6.5, -22)), (5.38, (26, 6.5, 0)), (7.2, (26, 6.5, 0)), (7.5, (33, 6.5, -14)), (9.5, (34, 6.5, -14))]
    for n in "lr": K["foot_" + n] = [(0, (0, 0, 0)), (.3, (0, 3, -5)), (.45, (0, 0, -7)), (6.9, (1, 0, -7)), (7.35, (11, 0, -2)), (9.5, (13, 0, -2))]
    return sets(9.5, mouthed(K, 1, [(0., 20.), (.4, 8.), (1.3, 12.), (1.6, 6.), (2.1, 14.), (2.35, 8.), (2.5, 44.), (3.0, 26.), (3.2, 10.), (3.38, 52.), (4.0, 30.), (4.1, 12.), (4.25, 56.), (4.9, 34.), (5.4, 20.), (6.4, 30.), (7.4, 12.), (7.6, 18.), (9.5, 16.)])), dict(events=[(7, "scrape"), (26, "breath"), (42, "breath"), (50, "blood"), (68, "blood2"), (85, "blood3"), (107, "stomp"), (128, "groan"), (147, "slam"), (150, "thud"), (170, "breath")])
LAID = {}
def split(mouth):
    """he lies there, and he is dead. Something in him is not: it knocks, once, and again; the back heaves, comes down, and on the third time the hide gives way along the spine, from the middle to both ends, and is laid open to the left and the right"""
    K = {k: [(0, v)] for k, v in LAST().items()}; y0, p0 = K["y"][0][1], K["pitch"][0][1]; kn = [(1.0, .06), (1.9, .10), (2.7, .15)]; K["rip"] = [(0, 0)]
    for t, v in kn: K["rip"] += [(t - .12, .0), (t, v), (t + .22, v * .2), (t + .4, 0.)] if v < .15 else [(t - .12, 0.), (t, v)]; K["y"] += [(t - .12, y0), (t, y0 + 22 * v), (t + .2, y0)]; K["pitch"] += [(t - .12, p0), (t + .03, p0 - 12 * v), (t + .25, p0)]
    K["rip"] += [(3.0, .30), (3.15, .26), (3.5, .62), (3.7, .58), (4.2, .92), (4.6, .96), (5.0, 1.), (5.3, .96), (6., 1.)]; K["y"] += [(3.3, y0 + 2.5), (3.7, y0 + 1), (4.3, y0), (6., y0)]; K["pitch"] += [(3.3, p0 + 2), (4.3, p0), (6., p0)]
    for k in K:
        if k not in ("rip", "y", "pitch"): K[k] += [(6., K[k][0][1])]
    n0 = K["neck"][0][1]; K["neck"] = [(0, n0), (2.6, n0), (2.75, (n0[0] + 9, n0[1], 0)), (3.1, (n0[0] - 2, n0[1], 0)), (6., n0)]
    return sets(6., K), dict(events=[(20, "knock"), (38, "knock"), (54, "rip"), (62, "rip"), (72, "rip"), (76, "hatch")])
def LAST():
    """how the death leaves him"""
    r = die(1)[0][-1]; d = dict(y=r["y"], z=r["z"], x=r["x"], pitch=r["pitch"], roll=r["roll"], yaw=r["yaw"], chest=r["chest"], neck=r["neck"], head=r["head"], jaw=r["jaw"], tailup=r["tail"][1], tailside=r["tail"][0], tongue=r["tongue"]); [d.update({f"hand_{n}": tuple(r["hands"][n]), f"blade_{n}": tuple(np.atleast_1d(r["blades"][n])), f"foot_{n}": tuple(r["feet"][n])}) for n in "lr"]; return d
def husk(mouth):
    """what is left of him, open"""
    K = {k: [(0, v), (1., v)] for k, v in {**LAST(), "rip": 1.}.items()}; return sets(1., K, True), {}
def rumble(mouth):
    """phase 1 has no voice to speak of: a roar that cannot get out shakes the steel"""
    sh = [(.5 + .07 * i, (8, 7. * (-1) ** i, 0)) for i in range(16)]; K = dict(y=[(0, 0), (.4, -4), (1.6, -3), (2.0, 0)], pitch=[(0, 0), (.4, -3), (1.6, 4), (2.0, 0)], neck=[(0, (0, 0, 0)), *sh, (2.0, (0, 0, 0))], head=[(0, (0, 0, 0)), *[(t, (4, 0, -1.6 * v[1])) for t, v in sh], (2.0, (0, 0, 0))], tailup=[(0, 0), (.5, -16), (1.5, -12), (2.0, 0)]); return sets(2.0, K), dict(events=[(8, "groan"), (12, "roar")])
# ---------------------------------------------------------------- all of it
ONLY = None          # for looking: draw only these
def all_(S, body):
    """body 1, 2, 3 -> name: (poses, seconds, loops, what the script knows)"""
    global GALLOP; GALLOP = GALLOPS[body == 3]; m = body > 1; out = {}; d = lambda r, **k: draw(S, r, **k); MV.SHUT[0] = 0. if body == 3 else 7.
    out["idle"] = ((MV.loose if body == 2 else MV.idle)(S), 5.0, True, {}); J_ = .8 if body == 2 else .45 if body == 3 else 0.
    for k in gaits.KIND:
        G = gaits.Going(k, 0., body == 3); know = dict(blocks_a_second=round(G.pace, 3), lean=G.q["bend"]); out[k] = (d(G.rows(J_)), G.q["n"] / FPS, True, know)
        for w, z in (("+", 1), ("-", -1)): out[k + w] = (d(gaits.Going(k, z * G.q["bend"], body == 3).rows(J_)), G.q["n"] / FPS, True, {})          # only to find the leaning layer: install.py
    for k, z in (("turn_r", -1), ("turn_l", 1)): out[k] = (d(gaits.turn(z, J_)), gaits.TURN["n"] / FPS, True, dict(turns=gaits.TURN["rate"]))
    for w, z in (("+", 1), ("-", -1)): out["gaze" + w] = (d(gaits.gaze(z)), .15, True, {})
    for w, z in (("+", 1), ("-", -1)): out["surge" + w] = (d(gaits.surge(z)), .15, True, {})
    lay = dict(ram=ram, butt=butt, sweep_l=blow(blows.sweep), sweep_r=blow(blows.sweep, True), chop_l=blow(blows.chop), chop_r=blow(blows.chop, True), stomp=blow(blows.stomp, False, body > 1), drop=drop, back_l=blow(blows.back), back_r=blow(blows.back, True), leap=leap, stagger=stagger, pant=pant, crash=crash, skid=skid, spill_l=spill, spill_r=lambda q: spill(q, True))
    if body == 1: lay.update(roar=rumble, rub=rub)
    else:
        def old(f, x): was = MV.keyed; MV.keyed = lambda S_, sec, K: sets(sec, K); rows = f(S); MV.keyed = was; return lambda q: (rows, x)
        lay.update(scissor=old(MV.scissor, dict(strikes=[(12, 15, "skull", 4), (17, 19, "skull", 3)], events=[(11, "swish"), (13, "snap"), (18, "snap")], open=[22, 33], tells=[0, 12])), harpoon=harpoon, reap=blow(blows.reap), roar=blow(blows.roar, False, grab.WIDE), skewer=blow(blows.stab), devour=blow(blows.stab, False, True), chew=blow(blows.chew), bolt=blow(blows.chew, False, True))
    if body == 2: lay["topple"] = topple
    if body == 1: lay.update(hang=hang, cut=cut)
    if body == 3: lay.update(frenzy=frenzy, burst=blow(blows.burst, False, grab.WIDE), die=die, split=split, husk=husk)
    done = {}; still = ("topple", "burst", "die", "split", "husk", "rub", "pant", "hang", "cut")
    for k, f in lay.items():
        r, x = f(m); done[k] = (r, x)
        if ONLY and k not in ONLY: continue
        out[k] = (d(r if k in still else loosen(r)), (len(r) - 1) / FPS, False, x)
    for a, b, warn in blows.FLOWS[body]:
        if ONLY and f"{b}_from_{a}" not in ONLY: continue
        r, x = flowed(done[a], done[b], warn); out[f"{b}_from_{a}"] = (d(loosen(r)), (len(r) - 1) / FPS, False, x)
    return out
def points(S, P):
    """the joints the script knows, in this order (JOINTS in ares.js): 0 chest 1 pelvis 2 tail 3 tail end 4 neck 5 skull 6 snout 7 chin · left 8 shoulder 9 elbow 10 wrist 11 blade 12 tip · right 13 to 17 · 18 19 feet · 20 tongue · 21 on the blade, where you hang · 22 23 knees"""
    at = lambda b, p: P.at(b, p); tip = lambda n: [at("scap_" + n, SW[n] * SHO), at("fore_" + n, SW[n] * ELBOW), at("fore_" + n, SW[n] * WRIST), at("scythe_" + n, SW[n] * (WRIST + V(8.4, -.2, 20))), at("scythe_" + n, SW[n] * (WRIST + V(9.2, 8, 41)))]
    Q = [at("chest", V(0, 37, -10)), at("pelvis", V(0, 35, 28)), at("tail1", TAIL[1]), at("tail4", TAIL[4]), at("head", NECK[-1]), at("head", HEAD_AT(0, 1, -12)), at("head", HEAD_AT(0, 2, -28)), at("jaw", JAW_AT(0, -5, -27)), *tip("l"), *tip("r"), P.tail("foot_l"), P.tail("foot_r"), at(f"tongue{NT}", TON + un(TAX) * (TL + 3)), at("scythe_l", WRIST + grab.ONB), P.tail("thigh_l"), P.tail("thigh_r")]
    return np.array(Q) / 16
LIMBS = 24
if __name__ == "__main__":
    S = skeleton(); only = sys.argv[1:]
    for b in (1, 2, 3):
        for k, (F, s, l, x) in all_(S, b).items():
            if only and k not in only: continue
            J = np.array([points(S, P) for P in F]) * 16; lo = J[:, :, 1]; c = lo[:, [6, 7]].min(1); bl = lo[:, [12, 17]].min(1); print(b, k.ljust(9), f"{s:4.2f}s", "chin", round(c.min(), 1), "at", round(int(c.argmin()) / 20, 2), " blade", round(bl.min(), 1), "at", round(int(bl.argmin()) / 20, 2), " foot", round(lo[:, [18, 19]].min(), 1), " elbow", round(lo[:, [9, 14]].min(), 1))
