"""A jointed preview rig for phase 1: idle, walk and the six moves. python3 rig.py 0 1 ... (frames), then python3 rig.py join -> pictures/moves.gif"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
HERE = Path(__file__).resolve().parent; FRAMES = Path("/tmp/rig"); FRAMES.mkdir(exist_ok=True)
NAMES = ("Idle (breathing)", "Walk", "A  swipes", "B  lunge", "C  grab and bites", "D  frenzy", "E  skitter back", "F  burst: phase 1 to 2"); N = 36
if sys.argv[1] == "join":
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); cuts = []
    for k in range(8):
        boxes = []
        for p in (q_ for q_ in FRAMES.glob(f"{k}_*.png") if not (k == 7 and q_.stem[2:] in ("15", "16"))):
            im = Image.open(p).convert("RGB"); boxes.append(ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((0, 0)))).getbbox())
        l, t, r, b = min(x[0] for x in boxes), min(x[1] for x in boxes), max(x[2] for x in boxes), max(x[3] for x in boxes)
        cx, cy = (l + r) / 2, (t + b) / 2; w = max(r - l, (b - t) * 560 / 440) + 8; h = w * 440 / 560; cuts.append((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2)))
    frames = []
    for f in range(N):
        g = Image.new("RGB", (800, 4 * 344), (30, 27, 27)); d = ImageDraw.Draw(g)
        for k, name in enumerate(NAMES):
            x, y = (k % 2) * 400, (k // 2) * 344; im = Image.open(FRAMES / f"{k}_{f:02d}.png").convert("RGB")
            back = Image.new("RGB", (cuts[k][2] - cuts[k][0], cuts[k][3] - cuts[k][1]), im.getpixel((0, 0))); back.paste(im, (-cuts[k][0], -cuts[k][1]))
            g.paste(back.resize((400, 314), Image.LANCZOS), (x, y + 30)); d.text((x + 10, y + 3), name, font=font, fill=(240, 232, 220))
        frames.append(g.convert("P", palette=Image.ADAPTIVE, colors=96))
    frames[0].save(HERE / "pictures" / "moves.gif", save_all=True, append_images=frames[1:], duration=50, loop=0, optimize=True)
    sys.exit()
MV = (HERE / "moves.py").read_text(); exec(compile(MV[:MV.index("MOVES = [")], "moves", "exec"))
exec(MV[MV.index("rng = np.random.default_rng(5)"):MV.index("try: font")])

# ---- the skeleton
CHEST_P, NECK_P, HEAD_P, JAW_P = np.array((0, 31.0, 5)), wrong((0, 45, -3)), H + (0, 1.5, 2.5), H + (0, -1.4, -.6)
ARM = {s: [np.array(p, float) for p in ARMS[s]] for s in (-1, 1)}
LEG = {s: [np.array(p, float) for p in LEGS[s]] for s in (-1, 1)}
SIDE = {"armR": -1, "handR": -1, "fingerR": -1, "thumbR": -1, "armL": 1, "handL": 1, "fingerL": 1, "thumbL": 1}
def seg_dist(p, a, b):
    t = np.clip(np.dot(p - a, b - a) / np.dot(b - a, b - a), 0, 1); return np.linalg.norm(p - a - (b - a) * t)
def sorted_cubes(by_part):
    out = []
    for part, (R, t, c) in by_part:
        mid = R @ (c[0][0] + c[0][1] / 2) + t
        if part in SIDE:
            s = SIDE[part]; k = len(ARM[s]) - 1 if not part.startswith("arm") else min(range(len(ARM[s]) - 1), key=lambda i: seg_dist(mid, ARM[s][i], ARM[s][i + 1])); g = ("arm", s, k)
        elif part in ("legR", "legL", "claw"):
            s = -1 if part == "legR" else 1 if part == "legL" else (1 if mid[0] > 0 else -1); hp_, kn, hk, ft = LEG[s]
            k = 3 if part == "claw" or mid[1] < 2.6 else min(range(3), key=lambda i: seg_dist(mid, LEG[s][i], LEG[s][i + 1])); g = ("leg", s, k)
        elif part == "jaw" or (part in ("gum", "tooth") and mid[1] < H[1] - 6): g = ("jaw",)
        elif part == "throatcord": g = ("neck",)
        elif part in HEAD: g = ("head",)
        else: g = ("trunk",)
        out.append((part, g, mid, R, t, c))
    return out
CUBES = sorted_cubes(BY_PART)
def by_part(layer, keep=lambda part: True):
    names = sorted({n.split(".")[0] for n in m[layer].b})
    return [(part, item) for part in names if keep(part) for item in D.items(m[layer], {}, only=lambda n, part=part: n.split(".")[0] == part)]
CUBES_2 = sorted_cubes(by_part("two") + by_part("bone", lambda p_: p_ in LIMB + ("spine", "waist", "claw", "rib")))
def minrot(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = float(a @ b)
    if c < -.999: return -np.eye(3)
    K_ = np.array(((0, -v[2], v[1]), (v[2], 0, -v[0]), (-v[1], v[0], 0))); return np.eye(3) + K_ + K_ @ K_ / (1 + c)
def about(Q, piv, parent):
    """turn about a point of the rest shape, then ride on the parent"""
    A_, u = parent; return A_ @ Q, A_ @ (piv - Q @ piv) + u
def reach(rest, parent, target):
    """bend a chain so its end finds the target; lengths hold (FABRIK)"""
    A_, u = parent; P = [A_ @ p + u for p in rest]; base = P[0].copy(); L = [np.linalg.norm(b - a) for a, b in zip(rest, rest[1:])]
    for _ in range(10):
        P[-1] = target.copy()
        for i in range(len(P) - 2, -1, -1): P[i] = P[i + 1] + (P[i] - P[i + 1]) / np.linalg.norm(P[i] - P[i + 1]) * L[i]
        P[0] = base.copy()
        for i in range(1, len(P)): P[i] = P[i - 1] + (P[i] - P[i - 1]) / np.linalg.norm(P[i] - P[i - 1]) * L[i - 1]
    out = []
    for i in range(len(P) - 1):
        Q = minrot(A_ @ (rest[i + 1] - rest[i]), P[i + 1] - P[i]) @ A_; out.append((Q, P[i] - Q @ rest[i]))
    return out
Z = dict(y=0, fwd=0, lean=0, yaw=0, roll=0, chest=0, twist=0, head=0, look=0, tilt=0, jaw=0, breath=0, hr=(0, 0, 0), hl=(0, 0, 0), fr=(0, 0, 0), fl=(0, 0, 0), sway=0, phase=0, man=(-34, 0, 0))
WRIST = {}
def rig(p, cubes=None):
    root = about(rot(-p["lean"], p["yaw"], p["roll"]), np.array((0, 26.0, 5)), (np.eye(3), np.array((0, p["y"], -p["fwd"]), float)))
    spine = lambda w: about(rot(-p["chest"] * w, p["twist"] * w, 0), CHEST_P, root)
    chest = spine(1)
    neck = about(rot(p["head"] * .45, p["look"] * .4, p["tilt"] * .4), NECK_P, chest)
    head = about(rot(p["head"] * .55, p["look"] * .6, p["tilt"] * .6), HEAD_P, neck)
    jaw = about(rot(-p["jaw"], 0, 0), JAW_P, head)
    arms, legs = {}, {}
    for s, off in ((-1, p["hr"]), (1, p["hl"])):
        A_, u = chest; aim = ARM[s][-1] + off if p.get("plant") else A_ @ (ARM[s][-1] + off) + u   # planted hands stay where the ground is
        arms[s] = reach(ARM[s], chest, aim); Q_, u_ = arms[s][-1]; WRIST[s] = Q_ @ ARM[s][-1] + u_
    for s, off in ((-1, p["fr"]), (1, p["fl"])):
        hp_, kn, hk, ft = LEG[s]; two = reach([hp_, kn, hk], root, hk + off); end = two[1][0] @ hk + two[1][1]
        legs[s] = two + [(np.eye(3), end - hk)] * 2                                     # hock and foot go where the leg reaches
    out = []
    for part, g, mid, R, t, c in (CUBES if cubes is None else cubes):
        extra = np.zeros(3)
        if g[0] == "arm": Q, u = arms[g[1]][min(g[2], len(arms[g[1]]) - 1)]
        elif g[0] == "leg": Q, u = legs[g[1]][g[2]]
        elif g[0] == "jaw": Q, u = jaw
        elif g[0] == "neck": Q, u = neck
        elif g[0] == "head": Q, u = head
        else: Q, u = spine(min(1, max(0, (mid[1] - 27) / 9)))
        if part in ("hair", "gut", "rag") or (part == "hilt" and mid[2] > 9 and mid[1] < 55):     # what hangs, swings late
            hang = max(0, (48 if part != "gut" else H[1] + 4) - mid[1]) / 14
            extra = np.array((math.sin(p["phase"] - hang * 2.4) * 1.3, 0, math.cos(p["phase"] - hang * 2) * .9 + p["sway"])) * hang * (1.6 if part != "rag" else .8)
        if part in ("rib", "chest", "hump", "collar"): extra = extra + (mid - np.array((0, 40, 3))) * .06 * p["breath"]
        out.append((Q @ R, Q @ t + u + extra, c))
    return out
# ---- the motions
def ease(t, kind):
    if kind == "snap": return t ** 3
    if kind == "out": return 1 - (1 - t) ** 3
    if kind == "over": s = 2.2; t -= 1; return t * t * ((s + 1) * t + s) + 1
    return t * t * (3 - 2 * t)
def mix(a, b, t):
    f = lambda x, y: tuple(f(i, j) for i, j in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * t
    return {k: f(a[k], b[k]) for k in a}
def K(**k): return {**Z, **k}
def keyed(keys):
    """keys: (frame, pose, how to get there)"""
    o = []
    for f in range(N):
        for (f0, a, _), (f1, b, how) in zip(keys, keys[1:]):
            if f0 <= f <= f1:
                q = mix(a, b, ease((f - f0) / (f1 - f0), how)); q["phase"] = f / N * 2 * math.pi * 2; o.append(q); break
    return o
def attack(wind, hit, follow, man=-34, man_hit=None):
    at = lambda q, m_: {**q, "man": m_}
    I = at(K(), (man, 0, 0)); w, h_, fo = at(wind, (man, 0, 0)), at(hit, man_hit or (man, 0, 0)), at(follow, man_hit or (man, 0, 0))
    return keyed([(0, I, "io"), (11, w, "out"), (14, at(mix(w, I, -.08), (man, 0, 0)), "io"), (17, h_, "snap"), (20, fo, "over"), (25, fo, "io"), (35, I, "io")])
def idle():
    o = []
    for f in range(N):
        a = f / N * 2 * math.pi; b = math.sin(a); tic = max(0, 1 - abs(f - 22) / 2.0)
        o.append(K(breath=b, chest=-3 * b, y=-.8 + .8 * b, head=3 * math.sin(a - .9) + 6 * tic, tilt=24 * tic, look=-14 * tic, jaw=3 + 4 * max(0, b) + 9 * tic,
                   hr=(0, .9 * math.sin(a - 1.2), 0), hl=(0, .9 * math.sin(a - 1.6), 0), phase=a))
    return o
from scipy.interpolate import PchipInterpolator
# what leads and what follows: the hips start a move, the hands and head finish it
LAG = dict(y=-1.2, fwd=-1.2, lean=-.8, yaw=-1, roll=-.5, chest=0, twist=0, head=1.2, look=.8, tilt=1.2, jaw=0, hr=.8, hl=1.1)
def flow(keys, loop=False, lag=None):
    """keys: (frame, {what differs from rest}); curves through them, no sliding stops"""
    ks = [(f, K(**d)) for f, d in keys]; F = [f for f, _ in ks]
    names = [n for n in Z if n != "phase"]; curve = {n: PchipInterpolator(F, np.array([k[n] for _, k in ks], float), axis=0) for n in names}
    def at(n, f):
        f = f % N if loop else min(max(f, 0), N - 1); v = curve[n](f); return tuple(v) if v.ndim else float(v)
    o = []
    for f in range(N):
        q = {n: at(n, f - {**LAG, **(lag or {})}.get(n, 0)) for n in names}
        for foot in ("fr", "fl"):                                        # a foot that travels is lifted, not dragged
            a, b = np.array(at(foot, f - 1)), np.array(at(foot, f + 1)); q[foot] = tuple(np.array(q[foot]) + (0, min(6, np.linalg.norm((b - a)[[0, 2]]) * .55), 0))
        q["sway"] = q["sway"] - (at("fwd", f) - at("fwd", f - 3)) * .3 - (at("twist", f) - at("twist", f - 3)) * .04; q["phase"] = f / N * 4 * math.pi; o.append(q)
    return o
def walk():
    """a prowl on all fours, hands and feet in turn, the head held level while the body rolls"""
    def step(u, front, back, high, down=.66):
        u %= 1
        if u < down: return (front + (back - front) * u / down, 0.0)
        v = (u - down) / (1 - down); v_ = v * v * (3 - 2 * v); return (back + (front - back) * v_, high * math.sin(math.pi * v) ** .8)
    o = []
    for f in range(N):
        u = f / N; a = u * 2 * math.pi
        def foot(ph): z, y = step(u + ph, -10, 9, 7); return (0, y, z)
        def hand(s, ph):
            z, y = step(u + ph, -26, -2, 11); r = ARM[s][-1]; return tuple(np.array((s * 13.5, 12.5 + y, z)) - r)
        roll = 4 * math.sin(a)
        o.append(K(plant=1, fr=foot(0), fl=foot(.5), hl=hand(1, .18), hr=hand(-1, .68), y=-5 + 1.3 * math.cos(2 * a), lean=17 + 2 * math.sin(2 * a), roll=roll, yaw=5 * math.sin(a + .6), twist=-9 * math.sin(a + .9),
                   chest=6 + 3 * math.sin(2 * a - .9), head=12 - 3 * math.sin(2 * a - 1.4), tilt=-roll * 1.4, look=-5 * math.sin(a + .2), jaw=7 + 3 * math.sin(2 * a - 2), breath=math.sin(a), phase=a * 2, sway=2.4 * math.sin(2 * a - 1), man=(-55, 0, 0)))
    return o
def swipes():
    """two great haymakers, right then left: each arm starts behind and outside him and ends across the far side"""
    m_ = (-34, 0, 0)
    back = dict(hr=(-38, 32, 18), hl=(12, 4, -8), twist=-52, yaw=-16, chest=-6, lean=2, y=-3, head=4, look=38, jaw=18, fr=(-4, 0, 6), fl=(2, 0, -4), man=m_)
    mid1 = dict(hr=(-24, 24, -40), hl=(16, 8, 4), twist=0, chest=14, lean=12, y=-5, fwd=5, head=-4, jaw=28, fr=(-4, 0, -4), fl=(2, 0, -4), man=m_)
    end1 = dict(hr=(40, 18, -28), hl=(36, 24, 20), twist=52, yaw=18, chest=18, lean=14, y=-5, fwd=8, head=-2, look=-34, jaw=14, fr=(-2, 0, -10), fl=(2, 0, -4), man=m_)
    mid2 = dict(hl=(24, 14, -34), hr=(8, 4, 2), twist=0, chest=16, lean=16, y=-6, fwd=11, head=-8, jaw=30, fr=(-2, 0, -10), fl=(4, 0, -10), man=m_)
    end2 = dict(hl=(-42, 8, -20), hr=(-22, 14, 16), twist=-50, yaw=-16, chest=18, lean=15, y=-5, fwd=13, look=34, jaw=12, fr=(-2, 0, -10), fl=(3, 0, -16), man=m_)
    return flow([(0, dict(man=m_)), (8, back), (11, {**back, "twist": -58, "hr": (-42, 36, 22), "y": -4}), (13, mid1), (15, end1), (19, {**end1, "twist": 58, "hl": (40, 28, 24)}), (21, mid2), (23, end2), (27, end2), (35, dict(man=m_))])
def lunge():
    """coil, spring with the right claw high behind, and bring it down as he arrives"""
    m_ = (-64, 0, 0)
    coil = dict(y=-11, lean=24, chest=16, head=30, hr=(-18, 6, 26), hl=(10, -2, 6), fr=(-2, 0, 4), fl=(2, 0, 2), jaw=8, man=m_)
    push = dict(y=2, fwd=6, lean=20, chest=-8, head=20, hr=(-22, 56, 28), hl=(8, 2, 20), fr=(0, 0, 8), fl=(0, 1, 10), jaw=20, man=m_)
    peak = dict(y=19, fwd=22, lean=10, chest=-24, head=12, twist=-24, look=14, hr=(-6, 82, 6), hl=(16, 16, -16), fr=(-3, 16, -16), fl=(3, 20, -8), jaw=40, man=m_)
    drop = dict(y=10, fwd=31, lean=22, chest=2, head=4, twist=-4, hr=(-2, 72, -36), hl=(20, 10, 0), fr=(-3, 6, -30), fl=(3, 12, -22), jaw=44, man=m_)
    hit = dict(y=-9, fwd=36, lean=34, chest=30, head=-10, twist=26, look=-14, hr=(8, -4, -40), hl=(22, 8, 14), fr=(-3, 0, -36), fl=(3, 0, -28), jaw=16, man=m_)
    rest_ = {**hit, "y": -11, "chest": 34, "hr": (16, -6, -34), "jaw": 8}
    return flow([(0, dict(man=m_)), (8, coil), (10, {**coil, "y": -12}), (13, push), (17, peak), (19, drop), (21, hit), (25, rest_), (30, {**rest_, "y": -5, "chest": 14, "lean": 20}), (35, dict(fwd=36, fr=(0, 0, -36), fl=(0, 0, -36), man=m_))])
def grab():
    """arms thrown wide, a held breath, a stride in, the clasp; then up to the jaws, a shake, and away"""
    m_ = (-33, 0, 0); r, l = ARM[-1][-1], ARM[1][-1]
    wide = dict(hr=(-26, 24, -6), hl=(28, 18, 0), chest=-10, lean=6, y=-4, head=16, jaw=30, fr=(-5, 0, 4), fl=(5, 0, 2), man=m_)
    stride = dict(hr=(-18, 14, -26), hl=(22, 8, -20), chest=14, lean=18, y=-8, fwd=10, head=6, jaw=36, fr=(-4, 0, -20), fl=(5, 0, 2), man=m_)
    clasp = dict(hr=(12, 10, -26), hl=(-10, 4, -20), chest=22, lean=22, y=-8, fwd=12, head=-6, jaw=30, fr=(-4, 0, -20), fl=(5, 0, -4), man=m_)
    lift = dict(hr=(9, 30, -12), hl=(-8, 22, -6), chest=-10, lean=0, y=-1, fwd=10, head=10, jaw=44, fr=(-4, 0, -20), fl=(4, 0, -8), man=m_)
    open_ = {**lift, "head": 24, "chest": -16, "jaw": 50}
    bite = {**lift, "head": -30, "chest": 12, "jaw": 0}
    sh = lambda a: {**bite, "tilt": 28 * a, "look": 24 * a, "twist": 10 * a, "jaw": 6}
    wind = {**lift, "twist": -40, "hr": (-6, 28, 4), "hl": (-22, 24, -10), "look": 20, "jaw": 20}
    fling = dict(hr=(-30, 6, -12), hl=(-14, 2, -18), twist=40, chest=18, lean=16, y=-6, fwd=8, head=0, look=-30, jaw=24, fr=(-4, 0, -20), fl=(4, 0, -8), man=m_)
    return flow([(0, dict(man=m_)), (5, wide), (8, {**wide, "y": -5, "jaw": 34}), (11, stride), (13, clasp), (15, lift), (17, open_), (19, bite), (21, {**open_, "tilt": 16}), (23, {**bite, "tilt": -14, "look": -10}),
                 (25, {**open_, "tilt": -12}), (26, bite), (27, sh(1)), (28, sh(-1)), (29, wind), (31, fling), (32, fling), (35, dict(man=m_))], lag=dict(head=0, tilt=0, look=0))
def frenzy():
    """four raking claws from high to low, a step behind every other one, the whole trunk thrown into each"""
    m_ = (-40, 0, 0)
    def rake(s, i, done):
        hi, lo = (s * 14, 36, -10), (-s * 16, -2, -26)
        mine, other = (lo, (-s * 16, 32, -4)) if done else (hi, (s * 12, 2, -16))
        return dict(**({"hr": mine, "hl": other} if s < 0 else {"hl": mine, "hr": other}), twist=-s * (-34 if done else -34) * (-1 if done else 1), chest=20 if done else -2, lean=18 if done else 8, y=-7 if done else -2,
                    fwd=3 + i * 4, head=-8 if done else 10, look=18 * s * (1 if done else -1), roll=s * (5 if done else -3), jaw=34 if done else 20,
                    fr=(-3, 0, -(3 + (i // 2) * 12)), fl=(3, 0, -(((i + 1) // 2) * 12)), man=m_)
    keys = [(0, dict(man=m_)), (6, dict(chest=-22, lean=-6, head=30, jaw=42, hr=(-20, 30, 4), hl=(20, 24, 4), y=-2, man=m_))]
    for i, f in enumerate((10, 15, 20, 25)):
        s = -1 if i % 2 == 0 else 1; keys += [(f, rake(s, i, False)), (f + 2, rake(s, i, True))]
    return flow(keys + [(30, {**rake(1, 3, True), "jaw": 14}), (35, dict(fwd=15, fr=(0, 0, -15), fl=(0, 0, -24), man=m_))])
def skitter():
    """like a startled ape: shoves off with his hands, bounds back, catches himself, bounds again, and stays low watching"""
    m_ = (-30, 0, 0)
    def pose_(fwd, y, hands_z, hands_y, **k):
        hand = lambda s_: tuple(np.array((s_ * 15.0, hands_y, hands_z - fwd)) - ARM[s_][-1])
        return dict(plant=1, fwd=fwd, y=y, hr=hand(-1), hl=hand(1), man=m_, **k)
    feet = lambda z, up=0, spread=4: dict(fr=(-spread, up, z), fl=(spread, up, z + 6))
    stand = pose_(0, -3, -14, 17, lean=8, **feet(0, 0, 0))
    crouch = pose_(2, -13, -22, 12, lean=30, chest=16, head=24, jaw=10, **feet(-1))
    shove = pose_(-7, -3, -22, 12, lean=2, chest=-14, head=30, jaw=26, **feet(2, 0, 4))
    fly = pose_(-22, 12, -20, 30, lean=18, chest=18, head=8, jaw=20, **feet(8, 20, 6))
    catch = pose_(-33, -9, -24, 12, lean=28, chest=10, head=26, jaw=16, **feet(30, 0, 7))
    again = pose_(-37, -4, -24, 13, lean=6, chest=-8, head=28, jaw=24, **feet(36, 0, 6))
    fly2 = pose_(-48, 6, -20, 24, lean=16, chest=14, head=14, roll=-9, tilt=14, jaw=18, **feet(48, 13, 7))
    low = pose_(-56, -13, -22, 12, lean=32, chest=18, head=38, roll=4, jaw=30, **feet(56, 0, 8))
    watch = {**low, "tilt": 24, "look": -16, "jaw": 38, "y": -11}
    return flow([(0, stand), (5, crouch), (7, crouch), (9, shove), (12, fly), (15, catch), (17, again), (20, fly2), (23, low), (26, {**low, "y": -14}), (28, watch), (32, watch), (35, {**watch, "look": 8, "tilt": -6})])
ANIM = [idle, walk, swipes, lunge, grab, frenzy, skitter,
    lambda: attack(K(y=-9, lean=30, chest=28, head=-30, hr=(10, 10, -6), hl=(-10, 6, -4), jaw=2, breath=-1.5),
                   K(y=2, lean=-20, chest=-30, head=46, jaw=46, hr=(-24, 24, 2), hl=(22, 18, 6), breath=3, fr=(-4, 0, 0), fl=(4, 0, 0), sway=5),
                   K(y=0, lean=-24, chest=-34, head=52, tilt=10, jaw=40, hr=(-26, 18, 6), hl=(24, 12, 10), breath=2, fr=(-4, 0, 0), fl=(4, 0, 0))),
]
def still():
    m["anchor"] = M("anchor", 2); nothing = Paint(lambda x, y, z: put(ramp(DARK, np.zeros(np.shape(x + y + z))), np.ones(np.shape(x + y + z), bool), NOT), 1)
    for y in (-2, 100):
        for z in (-86, 40): seg("anchor", "dummy", (0, y, z), (0, y + 1, z), 1, 1, nothing)
    return D.items(m["anchor"], {})
STILL = still()
VIEW = (112, 108, 146, 108, 138, 146, 104, 112)       # wide moves are seen more from the front
for k in map(int, sys.argv[1:]):
    hist = []
    for f, p in enumerate(ANIM[k]()):
        z, y, tip = p["man"]; body = rig(p, CUBES_2 if (k == 7 and 16 <= f <= 33) else CUBES); x = 0
        if k == 4 and 13 <= f <= 29:                                      # held: he goes where the hands go
            c = (WRIST[-1] + WRIST[1]) / 2; x, y, z = float(c[0]), float(c[1]) - 11, float(c[2]) - 4; tip = 40
        if k == 4 and 30 <= f <= 34: t_ = (f - 29) / 5; x, y, z, tip = -34 * t_, 28 * (1 - t_ * t_), -36, 90 * t_
        items_ = body + STILL + (man(z, y, x, tip) if k else man(-55))
        if k == 7 and 17 <= f <= 24: items_ += spray()
        if k == 4 and f in (19, 20, 23, 24, 26, 27):                        # blood at each bite
            m["bite"] = M("bite", 2); red = mottled(FLESH, .65, .6, 1); c_ = np.array((x, y + 12, z)); g_ = np.random.default_rng(f)
            for _ in range(22):
                d_ = g_.normal(size=3); d_ /= np.linalg.norm(d_); r_ = g_.uniform(4, 13); seg("bite", "dummy", c_ + d_ * r_, c_ + d_ * (r_ + 2.2), 1, 1, red)
            items_ += D.items(m["bite"], {})
        if k == 7 and f in (14, 15, 16, 18):                                  # lightning into the hilt on his back
            m["bolt"] = M("bolt", 2); white = solid(236, 244, 255); g_ = np.random.default_rng(f)
            hit_ = max((R_ @ c_[0][0] + t_ for R_, t_, c_ in body), key=lambda v_: v_[1])
            pts = [hit_ + np.array((0, 1, 0)) * h_ + (np.array((g_.uniform(-7, 7), 0, g_.uniform(-7, 7))) if h_ else 0) for h_ in (0, 8, 15, 23, 30, 40)]
            for a_, b_ in zip(pts, pts[1:]): seg("bolt", "dummy", a_, b_, 1.8, 1.8, white)
            seg("bolt", "dummy", pts[2], pts[2] + (11, 6, 3), .8, .8, white); seg("bolt", "dummy", pts[3], pts[3] + (-12, 2, -4), .8, .8, white)
            items_ += D.items(m["bolt"], {})
        hist.append({s_: WRIST[s_].copy() for s_ in (-1, 1)})
        if k in (2, 3, 5) and f:
            m["trail"] = M("trail", 2); pale = mottled(hexs("b9b0a8", "d8d0c6", "f2ece2"), .6, .3, 2)
            for s_ in (-1, 1):
                if np.linalg.norm(hist[-1][s_] - hist[-2][s_]) > 11:
                    P_ = [h_[s_] for h_ in hist[-3:]]; fine = P_
                    if len(P_) == 3:
                        p0, p1, p2 = P_; fine = [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * (2 * p1 - (p0 + p2) / 2) + t * t * p2 for t in np.linspace(0, 1, 11)]   # an arc through all three
                    for n_i, (a_, b_) in enumerate(zip(fine, fine[1:])):
                        w_ = .25 + 1.1 * n_i / len(fine); seg("trail", "dummy", a_, b_ + (b_ - a_) * .15, w_, w_, pale)
            if any(m["trail"].b): items_ += D.items(m["trail"], {})
        sheet([view(items_, VIEW[k], 7, 560, 440)], 1, str(FRAMES / f"{k}_{f:02d}.png"))
        if k == 7 and f in (15, 16):                                          # the flash
            im_ = Image.open(FRAMES / f"{k}_{f:02d}.png").convert("RGB"); Image.blend(im_, Image.new("RGB", im_.size, (235, 240, 255)), .5 if f == 16 else .25).save(FRAMES / f"{k}_{f:02d}.png")
