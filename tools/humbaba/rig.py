"""A jointed preview rig for phase 1: idle, walk and the six moves. python3 rig.py 0 1 ... (frames), then python3 rig.py join -> pictures/moves.gif"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
HERE = Path(__file__).resolve().parent; FRAMES = Path("/tmp/rig"); FRAMES.mkdir(exist_ok=True)
NAMES = ("Idle (breathing)", "Walk", "A  swipes", "B  lunge", "C  grab and bite", "D  frenzy", "E  skitter back", "F  gore burst"); N = 36
if sys.argv[1] == "join":
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); boxes = []
    for p in FRAMES.glob("*.png"):
        im = Image.open(p).convert("RGB"); boxes.append(ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((0, 0)))).getbbox())
    l, t, r, b = min(x[0] for x in boxes), min(x[1] for x in boxes), max(x[2] for x in boxes), max(x[3] for x in boxes)
    h = round(400 * (b - t) / (r - l)); row = h + 30; frames = []
    for f in range(N):
        g = Image.new("RGB", (800, 4 * row), (30, 27, 27)); d = ImageDraw.Draw(g)
        for k, name in enumerate(NAMES):
            x, y = (k % 2) * 400, (k // 2) * row; g.paste(Image.open(FRAMES / f"{k}_{f:02d}.png").convert("RGB").crop((l, t, r, b)).resize((400, h), Image.LANCZOS), (x, y + 30)); d.text((x + 10, y + 3), name, font=font, fill=(240, 232, 220))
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
CUBES = []
for part, (R, t, c) in BY_PART:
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
    CUBES.append((part, g, mid, R, t, c))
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
def rig(p):
    root = about(rot(-p["lean"], p["yaw"], p["roll"]), np.array((0, 26.0, 5)), (np.eye(3), np.array((0, p["y"], -p["fwd"]), float)))
    spine = lambda w: about(rot(-p["chest"] * w, p["twist"] * w, 0), CHEST_P, root)
    chest = spine(1)
    neck = about(rot(p["head"] * .45, p["look"] * .4, p["tilt"] * .4), NECK_P, chest)
    head = about(rot(p["head"] * .55, p["look"] * .6, p["tilt"] * .6), HEAD_P, neck)
    jaw = about(rot(-p["jaw"], 0, 0), JAW_P, head)
    arms, legs = {}, {}
    for s, off in ((-1, p["hr"]), (1, p["hl"])):
        A_, u = chest; arms[s] = reach(ARM[s], chest, A_ @ (ARM[s][-1] + off) + u)
    for s, off in ((-1, p["fr"]), (1, p["fl"])):
        hp_, kn, hk, ft = LEG[s]; two = reach([hp_, kn, hk], root, hk + off); end = two[1][0] @ hk + two[1][1]
        legs[s] = two + [(np.eye(3), end - hk)] * 2                                     # hock and foot go where the leg reaches
    out = []
    for part, g, mid, R, t, c in CUBES:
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
def walk():
    def foot(u):
        u %= 1
        if u < .62: return (0, 0, -8 + 16 * (u / .62))                                  # planted, sliding back under him
        v = (u - .62) / .38; return (0, 7.5 * math.sin(math.pi * v), 8 - 16 * ease(v, "io"))
    o = []
    for f in range(N):
        u = f / N; a = u * 2 * math.pi
        o.append(K(fr=foot(u), fl=foot(u + .44), y=-2.5 + 2.2 * abs(math.sin(a)) - 1.2 * max(0, math.sin(a + 2.2)), lean=9, roll=5 * math.sin(a), yaw=6 * math.sin(a), twist=-13 * math.sin(a), chest=4 * math.sin(2 * a),
                   head=-5 * math.sin(2 * a - .8), tilt=-9 * math.sin(a - .7), look=-6 * math.sin(a), jaw=6 + 5 * max(0, math.sin(2 * a - 1)),
                   hr=(0, 2.5 + 3 * max(0, -math.sin(a)), 9 * math.sin(a)), hl=(0, 2.5 + 4 * max(0, math.sin(a)), -9 * math.sin(a)), phase=a * 2, sway=2 * math.sin(2 * a), man=(-52, 0, 0)))
    return o
def frenzy():
    I = K(); I["man"] = (-33, 0, 0)
    def claw(s):
        up, dn = (s * 6, 30, -6), (s * -9, 8, -22)
        return K(hr=up if s < 0 else dn, hl=dn if s < 0 else up, twist=28 * s, chest=14, lean=12, head=-6, look=-14 * s, jaw=24, y=-3, fwd=4, roll=4 * s, fr=(0, 0, -4), fl=(0, 0, 3), man=(-33, 0, 0))
    wind = K(chest=-16, lean=-6, head=24, jaw=32, hr=(-10, 20, 6), hl=(10, 16, 6), y=-1, man=(-33, 0, 0))
    keys = [(0, I, "io"), (7, wind, "out"), (9, wind, "io")]
    for i, f in enumerate((12, 15, 18, 21, 24)): keys.append((f, claw(-1 if i % 2 else 1), "snap"))
    return keyed(keys + [(27, claw(1), "io"), (35, I, "io")])
ANIM = [idle, walk,
    lambda: attack(K(twist=-42, yaw=-12, chest=-10, lean=-4, head=8, look=30, hr=(-16, 22, 14), hl=(4, 4, -6), y=-2, fr=(-2, 0, 4), jaw=16),
                   K(twist=40, yaw=14, chest=18, lean=14, head=-8, look=-22, hr=(24, 14, -20), hl=(8, 2, 10), y=-4, fwd=8, fr=(0, 0, -12), jaw=24),
                   K(twist=52, yaw=18, chest=22, lean=16, hr=(28, 4, -10), hl=(10, 6, 12), y=-5, fwd=9, fr=(0, 0, -12), jaw=14, head=-4, look=-28)),
    lambda: attack(K(y=-10, lean=26, chest=14, head=34, jaw=14, hr=(-6, 2, 16), hl=(6, -2, 20), fr=(-2, 0, 3), fl=(2, 0, 3)),
                   K(y=14, fwd=26, lean=36, chest=-8, head=30, jaw=36, hr=(-8, 30, -26), hl=(6, 24, -18), fr=(0, 14, 30), fl=(0, 18, 34), sway=7),
                   K(y=-8, fwd=34, lean=20, chest=24, head=-8, jaw=10, hr=(8, 2, -20), hl=(-6, 0, -12), fr=(-3, 0, -30), fl=(3, 0, -30), sway=-6), -62),
    lambda: attack(K(lean=-10, chest=-20, head=28, jaw=38, y=1, hr=(-22, 28, -4), hl=(20, 20, 2), fr=(-3, 0, 2)),
                   K(lean=18, chest=18, head=-18, jaw=40, y=-5, fwd=6, hr=(12, 20, -20), hl=(-12, 14, -12), fr=(0, 0, -9)),
                   K(lean=-6, chest=-12, head=20, tilt=26, jaw=8, y=-1, fwd=4, hr=(12, 30, -10), hl=(-12, 24, -2), fr=(0, 0, -9)), -30, (-24, 17, 30)),
    frenzy,
    lambda: attack(K(y=-9, lean=14, chest=12, head=16, hr=(0, 0, -8), hl=(0, 0, -8), jaw=12),
                   K(y=13, fwd=-20, lean=-14, chest=-10, head=10, hr=(-8, 20, -18), hl=(8, 16, -10), fr=(-4, 12, -26), fl=(4, 14, -28), sway=-7, jaw=22),
                   K(y=-10, fwd=-26, lean=30, chest=16, head=34, hr=(-6, -2, -12), hl=(6, -4, -6), fr=(-4, 0, -28), fl=(4, 0, -22), sway=6, jaw=18), -30),
    lambda: attack(K(y=-9, lean=30, chest=28, head=-30, hr=(10, 10, -6), hl=(-10, 6, -4), jaw=2, breath=-1.5),
                   K(y=2, lean=-20, chest=-30, head=46, jaw=46, hr=(-24, 24, 2), hl=(22, 18, 6), breath=3, fr=(-4, 0, 0), fl=(4, 0, 0), sway=5),
                   K(y=0, lean=-24, chest=-34, head=52, tilt=10, jaw=40, hr=(-26, 18, 6), hl=(24, 12, 10), breath=2, fr=(-4, 0, 0), fl=(4, 0, 0))),
]
def still():
    m["anchor"] = M("anchor", 2); nothing = Paint(lambda x, y, z: put(ramp(DARK, np.zeros(np.shape(x + y + z))), np.ones(np.shape(x + y + z), bool), NOT), 1)
    for y in (-2, 84):
        for z in (-72, 34): seg("anchor", "dummy", (0, y, z), (0, y + 1, z), 1, 1, nothing)
    return D.items(m["anchor"], {})
STILL = still()
for k in map(int, sys.argv[1:]):
    for f, p in enumerate(ANIM[k]()):
        z, y, tip = p["man"]; items_ = rig(p) + STILL + (man(z, y, 0, tip) if k else man(-52))
        if k == 7 and 17 <= f <= 24: items_ += spray()
        sheet([view(items_, 112, 7, 560, 440)], 1, str(FRAMES / f"{k}_{f:02d}.png"))
