"""The moves of the fight (station 3), for all three bodies: one skeleton, one stance. A move is a list of settings for moves.pose, one a tick, and what the script must know of it (INFO words of tools/boss/pack_boss.py).
His rule (2027-01-01, 08:23): the most blindly violent boss so far; every blow carries the whole weight, he falls after it, hits the ground with his chin, never guards himself.
l is x > 0, r is x < 0, as everywhere in our drawings. z back is plus, pitch plus lifts his front, neck plus lifts the head.      python3 fight.py [move ...]     prints how low chin and blades go"""
import math, sys
from naked import *
import grab, chains, importlib.util as _u
_s = _u.spec_from_file_location("ares_moves", Path(__file__).resolve().parent / "moves.py"); MV = _u.module_from_spec(_s); _s.loader.exec_module(MV)          # by its path: another tool on the way has a moves.py too
pose, FOLD, SW, FPS = MV.pose, MV.FOLD, MV.SW, MV.FPS
import gaits; gaits.FOLD_ = FOLD
W0, F0 = WRIST, None; DN = (-184, 0, 0)
def sets(sec, K, loop=False):
    """K: channel -> [(second, value)] -> one dict of settings a tick"""
    n = round(sec * FPS) + (0 if loop else 1); tr = {k: through([(a * FPS, v) for a, v in ks], n) for k, ks in K.items()}; out = []
    for i in range(n):
        g = {k: np.asarray(v[i], float) for k, v in tr.items()}; one = lambda k: float(np.ravel(g[k])[0]) if k in g else 0.; vec = lambda k: tuple(g[k]) if k in g else (0., 0., 0.)
        out.append(dict(x=one("x"), y=one("y"), z=one("z"), pitch=one("pitch"), roll=one("roll"), yaw=one("yaw"), chest=vec("chest"), neck=vec("neck"), head=vec("head"), jaw=one("jaw"), hands={s: np.array(g.get("hand_" + s, W0)) for s in "lr"}, blades={s: np.array(g.get("blade_" + s, FOLD), float) for s in "lr"}, feet={s: np.array(g.get("foot_" + s, (0., 0., 0.))) for s in "lr"}, tail=(one("tailside") if "tailside" in g else 6., one("tailup")), t=i / max(1, n - 1), tongue=one("tongue"), maskjaw=one("maskjaw")))
    return out
def mix(a, b, w):
    f = lambda x, y: {k: f(x[k], y[k]) for k in x} if isinstance(x, dict) else tuple(f(p, q) for p, q in zip(x, y)) if isinstance(x, tuple) else x * (1 - w) + y * w; return f(a, b)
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
    F = {s: S["foot_" + s]["tail"] for s in "lr"}; rows = [dict(r) for r in rows]
    for go in range(4):
        out = []
        for i, r in enumerate(rows):
            q = dict(r); h = {s: SW[s] * r["hands"][s] for s in "lr"}; ft = {s: F[s] + SW[s] * r["feet"][s] for s in "lr"}
            if turned:
                a, b = turned(i); H = S["pelvis"]["head"] + V(0, r["y"], r["z"]); R = ry(b) @ rz(a); h = {s: H + R @ (h[s] - H) for s in "lr"}; ft = {s: H + R @ (ft[s] - H) for s in "lr"}; q["roll"] = r["roll"] + a; q["yaw"] = r["yaw"] + b
            q["hands"], q["feet"] = h, ft; q["blades"] = {s: tuple(v) for s, v in r["blades"].items()}; out.append(pose(S, **q))
        low = np.array([min(1.2 - min(P.at("jaw", JAW_AT(0, -8, -25))[1], P.at("jaw", JAW_AT(0, -6.5, -30))[1], P.at("mask", HEAD_AT(0, 1, -31))[1]), 99) for P in out])
        if low.max() <= 0 or go == 3: break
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
def hook(mouth, right=False):
    """the folded blade swings out and comes round flat through everything in front of him; he throws his shoulder after it"""
    K = dict(z=[(0, 0), (.50, 5), (.66, -8), (.95, -8), (1.5, 0)], y=[(0, 0), (.5, 1), (.68, -3), (1.5, 0)], roll=[(0, 0), (.5, -9), (.68, 10), (.95, 8), (1.5, 0)], yaw=[(0, 0), (.5, -13), (.70, 15), (.95, 13), (1.5, 0)], pitch=[(0, 0), (.5, 3), (.7, -4), (1.5, 0)], neck=[(0, (0, 0, 0)), (.5, (8, 8, 0)), (.7, (12, -12, 0)), (1.5, (0, 0, 0))], head=[(0, (0, 0, 0)), (.5, (0, 0, 12)), (.7, (0, 0, -12)), (1.5, (0, 0, 0))], hand_l=[(0, W0), (.20, (27, 18, -16)), (.50, (35, 24, -16)), (.60, (28, 18, -42)), (.70, (6, 15, -56)), (.80, (-2, 13, -50)), (1.0, (2, 11, -44)), (1.25, (16, 15, -26)), (1.5, W0)], blade_l=[(0, FOLD), (.20, (-90, -20, -10)), (.50, (-150, -74, 0)), (.60, (-176, -38, 0)), (.70, (-180, 30, 0)), (.80, (-182, 62, 0)), (1.0, (-178, 64, 0)), (1.25, (-90, 18, -10)), (1.5, FOLD)], tailside=[(0, 6), (1.5, 6)], tailup=[(0, 0), (.5, -6), (.7, 8), (1.5, 0)])
    return sets(1.5, mouthed(flip(K) if right else K, mouth, [(.1, 0.), (.5, 16.), (.7, 30.), (1.3, 0.)])), dict(strikes=[(11, 16, "blade" + ("R" if right else "L"), 4)], events=[(11, "swish")], open=[18, 29], tells=[0, 11])
def pound(mouth):
    """up on his hind legs, and both iron fists and the chin come down together"""
    K = dict(pitch=[(0, 0), (.65, 27), (.92, 30), (1.08, -3), (1.5, -4), (2.2, 0)], y=[(0, 0), (.65, 0), (.92, 1), (1.08, -4), (1.5, -4), (2.2, 0)], z=[(0, 0), (.65, 5), (.92, 5), (1.08, -9), (1.5, -8), (2.2, 0)], neck=[(0, (0, 0, 0)), (.65, (-10, 0, 0)), (.92, (-4, 0, 0)), (1.08, (14, 0, 0)), (1.5, (12, 0, 0)), (2.2, (0, 0, 0))], head=[(0, (0, 0, 0)), (.65, (-14, 0, 0)), (.92, (-16, 0, 0)), (1.08, (2, 0, 0)), (2.2, (0, 0, 0))], hand_l=[(0, W0), (.30, (20, 30, -32)), (.65, (22, 62, -34)), (.92, (20, 68, -30)), (1.02, (13, 34, -56)), (1.08, (11, 8, -50)), (1.5, (11, 7, -48)), (1.85, (15, 13, -30)), (2.1, W0), (2.2, W0)], blade_l=[(0, FOLD), (.65, (-52, 10, -18)), (.92, (-56, 10, -18)), (1.08, (-30, 20, -14)), (2.2, FOLD)], tailup=[(0, 0), (.65, -30), (1.08, 12), (2.2, 0)]); K["hand_r"] = K["hand_l"]; K["blade_r"] = K["blade_l"]
    if mouth:          # and once more, a stride further on: whoever stepped back stands under it
        add = dict(pitch=[(1.28, -3), (1.62, 20), (1.72, 21), (1.86, -4), (2.25, -4), (2.95, 0)], y=[(1.28, -4), (1.62, 0), (1.72, 1), (1.86, -5), (2.25, -5), (2.95, 0)], z=[(1.28, -7), (1.62, 2), (1.72, 0), (1.86, -13), (2.25, -12), (2.95, 0)], neck=[(1.28, (12, 0, 0)), (1.62, (-8, 0, 0)), (1.72, (-4, 0, 0)), (1.86, (15, 0, 0)), (2.25, (13, 0, 0)), (2.95, (0, 0, 0))], head=[(1.28, (2, 0, 0)), (1.66, (-14, 0, 0)), (1.86, (2, 0, 0)), (2.95, (0, 0, 0))], hand_l=[(1.24, (11, 7, -50)), (1.62, (21, 56, -36)), (1.72, (19, 60, -34)), (1.80, (13, 32, -58)), (1.86, (11, 8, -54)), (2.25, (11, 7, -52)), (2.6, (15, 13, -30)), (2.85, W0), (2.95, W0)], blade_l=[(1.24, (-30, 20, -14)), (1.66, (-54, 10, -18)), (1.86, (-30, 20, -14)), (2.95, FOLD)], tailup=[(1.24, 8), (1.66, -28), (1.86, 12), (2.95, 0)])
        K = {k: [q for q in K[k] if q[0] < add[k][0][0] - .02] + add[k] for k in add}; K["hand_r"] = K["hand_l"]; K["blade_r"] = K["blade_l"]
        return sets(2.95, mouthed(K, mouth, [(.2, 0.), (.65, 30.), (.9, 38.), (1.08, 0.), (1.3, 12.), (1.7, 44.), (1.86, 0.), (2.2, 10.), (2.6, 0.), (2.95, 0.)])), dict(strikes=[(20, 23, "fistL", 6), (20, 23, "fistR", 6), (35, 39, "fistL", 6), (35, 39, "fistR", 6)], events=[(14, "groan"), (22, "slam"), (30, "groan"), (37, "slam")], open=[42, 57], tells=[0, 20])
    return sets(2.2, mouthed(K, mouth, [(.2, 0.), (.65, 30.), (.9, 38.), (1.08, 0.), (1.4, 10.), (1.8, 0.)])), dict(strikes=[(20, 23, "fistL", 6), (20, 23, "fistR", 6)], events=[(14, "groan"), (22, "slam")], open=[26, 42], tells=[0, 20])
def drop(mouth):
    """you crawl under him: he simply stops holding himself up"""
    K = dict(y=[(0, 0), (.35, 4), (.55, 5), (.68, -15), (1.1, -15), (1.7, 0)], pitch=[(0, 0), (.5, 4), (.68, 0), (1.7, 0)], roll=[(0, 0), (.55, -3), (.68, 3), (.9, -4), (1.1, 3), (1.7, 0)], neck=[(0, (0, 0, 0)), (.5, (-2, 0, 0)), (.68, (14, 0, 0)), (1.1, (14, 0, 0)), (1.7, (0, 0, 0))], head=[(0, (0, 0, 0)), (.5, (-10, 0, 0)), (.68, (8, 0, 0)), (1.7, (0, 0, 0))], hand_l=[(0, W0), (.5, W0), (.70, (25, 6.5, -18)), (1.15, (25, 6.5, -18)), (1.4, (20, 12, -16)), (1.6, W0), (1.7, W0)], tailup=[(0, 0), (.5, -12), (.7, 8), (1.7, 0)]); K["hand_r"] = K["hand_l"]
    return sets(1.7, mouthed(K, mouth, [(.1, 0.), (.5, 20.), (.7, 40.), (1.2, 0.)])), dict(strikes=[(11, 15, "belly", 5)], events=[(13, "slam")], open=[16, 30], tells=[0, 11])
def back(mouth, right=False):
    """the blade already lies pointing at you when you stand behind him: he rips it out and round without looking"""
    K = dict(yaw=[(0, 0), (.38, 9), (.62, -24), (.85, -22), (1.4, 0)], roll=[(0, 0), (.38, 6), (.62, -9), (1.4, 0)], z=[(0, 0), (.38, -4), (.62, 5), (1.4, 0)], y=[(0, 0), (.6, -2), (1.4, 0)], neck=[(0, (0, 0, 0)), (.38, (2, -10, 0)), (.62, (4, 26, 0)), (.85, (4, 24, 0)), (1.4, (0, 0, 0))], head=[(0, (0, 0, 0)), (.62, (0, 12, 10)), (1.4, (0, 0, 0))], hand_l=[(0, W0), (.22, (24, 14, -12)), (.38, (20, 16, -20)), (.52, (35, 9, 2)), (.64, (35, 7, 18)), (.76, (28, 7, 20)), (.88, (22, 7, 20)), (1.15, (24, 11, -4)), (1.4, W0)], blade_l=[(0, FOLD), (.38, (-14, -30, 0)), (.52, (-4, 50, 0)), (.64, (-2, 2, 0)), (.76, (-2, -48, 0)), (.90, (-4, -74, 0)), (1.4, FOLD)], tailside=[(0, 6), (.5, 16), (1.4, 6)], tailup=[(0, 0), (.38, -14), (.6, 46), (.88, 40), (1.4, 0)])
    return sets(1.4, mouthed(flip(K) if right else K, mouth, [(.1, 0.), (.4, 18.), (.62, 30.), (1.2, 0.)])), dict(strikes=[(9, 18, "blade" + ("R" if right else "L"), 4), (11, 17, "tail", 2.5)], events=[(9, "swish")], open=[18, 27], behind=True, tells=[0, 9])
def leap(mouth):
    """all four off the ground. He does not jump at you, he throws himself away in your direction"""
    K = dict(y=[(0, 0), (.50, -9), (.60, -4), (.78, 19), (.92, 20), (1.10, -5), (1.35, -6), (2.0, 0)], z=[(0, 0), (.5, 9), (.62, -4), (1.1, -8), (1.4, -7), (2.0, 0)], pitch=[(0, 0), (.50, 8), (.64, 19), (.90, 10), (1.10, -6), (1.4, -5), (2.0, 0)], neck=[(0, (0, 0, 0)), (.5, (4, 0, 0)), (.8, (-4, 0, 0)), (1.10, (20, 0, 0)), (1.4, (17, 0, 0)), (2.0, (0, 0, 0))], head=[(0, (0, 0, 0)), (.5, (-6, 0, 0)), (.9, (6, 0, 0)), (2.0, (0, 0, 0))], hand_l=[(0, W0), (.52, (18, 6.5, -14)), (.66, (19, 24, -26)), (.85, (22, 42, -42)), (1.02, (16, 30, -58)), (1.10, (14, 7, -52)), (1.45, (14, 7, -50)), (1.75, (16, 13, -30)), (1.95, W0), (2.0, W0)], foot_l=[(0, (0, 0, 0)), (.56, (0, 0, 0)), (.72, (0, 12, 10)), (.95, (0, 17, 4)), (1.12, (0, 0, -4)), (1.6, (0, 0, -4)), (1.8, (0, 3, 0)), (2.0, (0, 0, 0))], blade_l=[(0, FOLD), (.5, (-20, 12, -10)), (.85, (-64, -24, -22)), (1.10, (-34, -20, -14)), (2.0, FOLD)], tailup=[(0, 0), (.5, 16), (.8, -26), (1.1, 12), (2.0, 0)])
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
             blade_l=[(0, FOLD), (.4, (-40, -30, -20)), (1.7, (-44, -28, -18)), (2.6, FOLD), (3.1, FOLD)], tailside=[(0, 6), (.4, 26), (1.3, 20), (2.4, 6), (3.1, 6)], tailup=[(0, -10), (.3, -30), (.8, 4), (1.7, 8), (3.1, 0)])
    return sets(3.1, mouthed(flip(K) if right else K, mouth, b)), dict(strikes=[(3, 30, "body", 4), (8, 10, "skull", 4), (16, 18, "skull", 4), (24, 26, "skull", 4.5)], events=[(1, "skid"), (7, "fall"), (10, "snap"), (18, "snap"), (26, "snap"), (38, "groan"), (43, "thud")], open=[32, 58], tells=[0, 4])
def frenzy(mouth):
    """phase 3: nothing in him says stop. Four blows in one breath, left, right, left and the face"""
    a, _ = hook(1); b, _ = hook(1, True); c, _ = butt(1); rows = []; seq = [(a, 2, 18), (b, 5, 18), (a, 5, 18), (c, 3, 25)]; st = []; ev = []
    for i, (m, f, t) in enumerate(seq):
        p = m[f:t]; n0 = len(rows)
        if rows:
            for j in range(4): p[j] = mix(rows[-1], p[j], (j + 1) / 5)
        rows += p; h = {0: "bladeL", 1: "bladeR", 2: "bladeL", 3: "skull"}[i]; lo, hi = (11, 16) if i < 3 else (9, 12); st.append((n0 + lo - f, n0 + hi - f, h, 3.2 if i < 3 else 4.5)); ev.append((n0 + lo - f, "swish"))
    return rows, dict(road=[round(3.4 * i / (len(rows) - 1), 3) for i in range(len(rows))], strikes=st, events=ev, open=[len(rows) - 7, len(rows) - 1], tells=[0, 9], links=[13, 26])
# ---------------------------------------------------------------- what happens to him
def stagger(mouth):
    K = dict(z=[(0, 0), (.14, 12), (.5, 9), (1.0, 6), (1.8, 0)], y=[(0, 0), (.16, -7), (.6, -9), (1.2, -5), (1.8, 0)], roll=[(0, 0), (.14, 12), (.4, -10), (.8, 6), (1.8, 0)], pitch=[(0, 0), (.14, 8), (.5, -4), (1.8, 0)], neck=[(0, (0, 0, 0)), (.14, (20, 20, 0)), (.42, (4, -22, 0)), (.8, (10, 10, 0)), (1.8, (0, 0, 0))], head=[(0, (0, 0, 0)), (.14, (6, 0, 24)), (.42, (0, 0, -20)), (.9, (0, 0, 10)), (1.8, (0, 0, 0))], hand_l=[(0, W0), (.14, W0), (.28, (24, 12, -14)), (.40, (26, 6.5, -14)), (1.3, (26, 6.5, -14)), (1.5, (20, 11, -15)), (1.65, W0), (1.8, W0)], tailup=[(0, 0), (.15, -22), (.6, 8), (1.8, 0)]); return sets(1.8, mouthed(K, mouth, [(.0, 0.), (.16, 44.), (.5, 14.), (1.4, 0.)])), dict(events=[(1, "pain"), (8, "thud")], open=[2, 32])
def pant(mouth):
    """spent: the chin lies on the ground and the whole animal goes up and down with the air"""
    br = lambda a, b: [(t, a + b * (i % 2)) for i, t in enumerate(np.arange(.4, 3.0, .28))]; K = dict(y=[(0, 0), *br(-9, 3.0), (3.2, -8), (3.6, 0)], pitch=[(0, 0), *br(-5, 1.5), (3.2, -5), (3.6, 0)], neck=[(0, (0, 0, 0)), (.4, (14, 0, 0)), *[(t, (15 + 3 * (i % 2), 0, 0)) for i, t in enumerate(np.arange(.68, 3.0, .28))], (3.2, (12, 0, 0)), (3.6, (0, 0, 0))], head=[(0, (0, 0, 0)), (.5, (2, 0, 9)), (3.0, (2, 0, 7)), (3.6, (0, 0, 0))], tailup=[(0, 0), (.5, 16), (3.1, 16), (3.6, 0)])
    return sets(3.6, mouthed(K, mouth, [(0., 0.), (.4, 20.), *[(float(t), 16. + 12 * (i % 2)) for i, t in enumerate(np.arange(.68, 3.0, .28))], (3.5, 0.)])), dict(events=[(8 + 11 * i, "breath") for i in range(5)], open=[4, 66])
def crash(mouth):
    """his own charge, stopped by something harder than he is"""
    K = dict(z=[(0, -4), (.10, 14), (.5, 12), (2.0, 4), (2.7, 0)], y=[(0, -2), (.12, 2), (.4, -12), (2.0, -12), (2.7, 0)], roll=[(0, 0), (.14, -14), (.45, 10), (1.0, 7), (2.0, 7), (2.7, 0)], pitch=[(0, 0), (.1, 14), (.42, -3), (2.0, -2), (2.7, 0)], neck=[(0, (6, 0, 0)), (.08, (30, 22, 0)), (.42, (12, -12, 0)), (1.0, (13, 8, 0)), (1.5, (13, -8, 0)), (2.0, (12, 4, 0)), (2.7, (0, 0, 0))], head=[(0, (0, 0, 0)), (.1, (14, 0, 30)), (.45, (0, 0, -18)), (1.2, (0, 0, 14)), (2.7, (0, 0, 0))], hand_l=[(0, (17, 14, -26)), (.2, (28, 14, -10)), (.4, (28, 6.5, -8)), (2.1, (28, 6.5, -8)), (2.4, (20, 12, -14)), (2.6, W0), (2.7, W0)], tailup=[(0, 0), (.15, -26), (.6, 10), (2.7, 0)]); K["hand_r"] = [(t, v if t < .3 else (v[0] - 5 * (t < 2.3), v[1], v[2] + 4 * (t < 2.3))) for t, v in K["hand_l"]]
    return sets(2.7, mouthed(K, mouth, [(0., 20.), (.12, 50.), (.5, 20.), (1.2, 30.), (2.4, 0.)])), dict(events=[(1, "crash"), (8, "thud"), (20, "breath"), (34, "breath")], open=[3, 50])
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
def burst(mouth):
    """out of the silence: everything at once, upwards, and the mouth first"""
    K = dict(y=[(0, -17), (.3, -18), (.55, 12), (.8, 4), (1.1, -4), (2.0, 0)], z=[(0, -12), (.3, 0), (.6, -6), (2.0, 0)], pitch=[(0, -6), (.3, -4), (.55, 34), (.85, 28), (1.12, -4), (2.0, 0)], roll=[(0, 15), (.3, 8), (.6, 0), (2.0, 0)], neck=[(0, (10, 0, 0)), (.3, (8, 0, 0)), (.55, (-6, 0, 0)), (.85, (2, 0, 0)), (1.12, (18, 0, 0)), (2.0, (0, 0, 0))], head=[(0, (0, 0, 14)), (.3, (0, 0, 0)), (.55, (4, 0, 0)), (.85, (8, 0, 0)), (2.0, (0, 0, 0))], hand_l=[(0, (30, 6.5, -26)), (.3, (26, 6.5, -20)), (.55, (36, 62, -18)), (.85, (38, 60, -24)), (1.12, (20, 6.5, -32)), (1.5, (20, 6.5, -30)), (1.75, (17, 11, -20)), (2.0, W0)], blade_l=[(0, FOLD), (.3, FOLD), (.55, (-100, -40, 0)), (.85, (-104, -40, 0)), (1.12, (-60, -20, -14)), (2.0, FOLD)], tailup=[(0, 17), (.5, -30), (1.1, 12), (2.0, 0)]); K["hand_r"] = [((0, (16, 6.5, 4)) if t == 0 else (t, v)) for t, v in K["hand_l"]]; K["blade_r"] = K["blade_l"]
    return sets(2.0, mouthed(K, 1, [(0., 20.), (.3, 0.), (.55, 60.), (.85, 63.), (1.12, 20.), (1.9, 0.)])), dict(strikes=[(21, 24, "fistL", 4), (21, 24, "fistR", 4)], events=[(7, "burst"), (11, "roar"), (22, "slam")])
def die(mouth):
    """he still comes at you. Halfway the arms forget what they were for"""
    K = dict(z=[(0, 0), (.5, -8), (1.0, -13), (1.5, -14), (5.0, -14)], y=[(0, 0), (.5, -3), (.75, -7), (1.0, -5), (1.5, -12), (2.1, -17), (5.0, -18)], pitch=[(0, 0), (.5, 4), (.75, -7), (1.0, -3), (1.5, -7), (5.0, -6)], roll=[(0, 0), (.75, -7), (1.1, 5), (1.9, 12), (2.3, 14), (5.0, 14)], neck=[(0, (0, 0, 0)), (.5, (10, 8, 0)), (.75, (16, -8, 0)), (1.1, (20, 8, 0)), (1.6, (18, 0, 0)), (2.3, (11, -6, 0)), (3.0, (12, -6, 0)), (3.3, (10, -6, 0)), (5.0, (10, -6, 0))], head=[(0, (0, 0, 0)), (.75, (0, 0, -12)), (2.3, (0, 0, 16)), (5.0, (0, 0, 16))], hand_l=[(0, W0), (.3, (17, 15, -30)), (.5, (17, 6.5, -36)), (1.3, (18, 6.5, -36)), (1.9, (28, 6.5, -32)), (5.0, (29, 6.5, -32))], hand_r=[(0, W0), (.7, W0), (.95, (16, 12, -28)), (1.1, (15, 6.5, -32)), (1.6, (17, 6.5, -28)), (2.1, (24, 6.5, -10)), (5.0, (24, 6.5, -8))], tailup=[(0, 0), (1.0, -14), (2.2, 15), (5.0, 17)])
    return sets(5.0, mouthed(K, 1, [(0., 0.), (.4, 44.), (.7, 10.), (1.0, 40.), (1.6, 14.), (2.3, 24.), (3.0, 16.), (3.4, 20.), (5.0, 19.)])), dict(events=[(8, "pain"), (22, "thud"), (41, "slam"), (60, "breath")])
def rumble(mouth):
    """phase 1 has no voice to speak of: a roar that cannot get out shakes the steel"""
    sh = [(.5 + .07 * i, (8, 7. * (-1) ** i, 0)) for i in range(16)]; K = dict(y=[(0, 0), (.4, -4), (1.6, -3), (2.0, 0)], pitch=[(0, 0), (.4, -3), (1.6, 4), (2.0, 0)], neck=[(0, (0, 0, 0)), *sh, (2.0, (0, 0, 0))], head=[(0, (0, 0, 0)), *[(t, (4, 0, -1.6 * v[1])) for t, v in sh], (2.0, (0, 0, 0))], tailup=[(0, 0), (.5, -16), (1.5, -12), (2.0, 0)]); return sets(2.0, K), dict(events=[(8, "groan"), (12, "roar")])
# ---------------------------------------------------------------- all of it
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
    for name, f in dict(ram=ram, butt=butt, hook_l=hook, hook_r=lambda q: hook(q, True), pound=pound, drop=drop, back_l=back, back_r=lambda q: back(q, True), leap=leap, stagger=stagger, pant=pant, crash=crash, skid=skid, spill_l=spill, spill_r=lambda q: spill(q, True)).items(): r, x = f(m); out[name] = (d(loosen(r)), (len(r) - 1) / FPS, False, x)
    if body == 1: r, x = rumble(0); out["roar"] = (d(r), 2.0, False, x); r, x = rub(0); out["rub"] = (d(r), 5.4, False, x)
    else:
        M = {k: (v, s) for k, v, s in (("scissor", MV.scissor(S), 1.7), ("harpoon", MV.harpoon(S), 1.8), ("reap", MV.reap(S), 3.0), ("roar", grab.roar(MV.keyed, S), 3.0), ("skewer", grab.skewer(MV.keyed, S), 2.6), ("devour", grab.devour(MV.keyed, S), 3.8))}
        I = dict(scissor=dict(strikes=[(12, 15, "skull", 4), (17, 19, "skull", 3)], events=[(11, "swish"), (13, "snap"), (18, "snap")], open=[22, 33], tells=[0, 12]), harpoon=dict(strikes=[(13, 20, "tongue", 4.5)], events=[(13, "tongue")], open=[22, 35], tells=[0, 13]), reap=dict(strikes=[(23, 29, "bladeL", 6), (24, 30, "bladeR", 6)], events=[(13, "groan"), (23, "swish"), (28, "slam")], open=[31, 50], tells=[0, 23]), roar=dict(events=[(17, "roar")]),
            skewer=dict(danger=[10, 14], hold=True, events=[(11, "swish"), (33, "throw"), (35, "thud")], open=[36, 51], tells=[0, 10]), devour=dict(danger=[10, 14], hold=True, victim=False, events=[(11, "swish"), (37, "roarlet"), (41, "swallow"), (46, "gulp"), (53, "gulp")], open=[58, 75], tells=[0, 10]))
        for k, (F, s) in M.items(): out[k] = (F, s, False, I[k])
    if body == 2: r, x = topple(1); out["topple"] = (d(r), 3.0, False, x)
    if body == 3:
        for k, f in dict(frenzy=frenzy, burst=burst, die=die).items(): r, x = f(1); out[k] = (d(r), (len(r) - 1) / FPS, False, x)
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
