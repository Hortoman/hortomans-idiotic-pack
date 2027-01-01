"""THE BLACK PHOENIX, all it does (his order, 2027-01-01, 20:04 and 21:00): it comes out of the back of the Forgotten Abomination shut in its own wings, spreads them, roars, flies, finds the shaft closed, falls, lies there, is let go.
Body: species.py. It has the skull, the trunk and the measures of Ares in the same drawing, so drawn at his scale (2) it is exactly as big as he; the newborn is the same bird at half of it (YOUNG in install.py).
    python3 phoenix.py look [names]      contact sheets to /tmp/bird_<name>.png
Wings: a posture says for every piece of a wing where it points and where its upper side looks (left wing, seen from the chest; front -z); between postures every piece turns the short way, the far pieces later than the near ones."""
import sys, math
import species
from species import *
from ik import frame, between, periodic, through, unit
FPS = 20; MID = V(0, 38, 8)          # the middle of the trunk: every move is told from there, and there the entity stands
SEG = ("arm", "fore", "hand", "tip"); M_ = np.diag((-1., 1, 1))
def way(az, el): a, e = math.radians(az), math.radians(el); return V(math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e))          # az 0 ahead, 90 outwards, 180 back
def P_(arm, fore, hand, tip, close=0., sec=0.): return dict(seg=(arm, fore, hand, tip), close=close, sec=sec)
# each piece: (direction, where its upper side looks). None: as drawn
OUT = P_(None, None, None, None)
U = (0, 1, 0)
POSTURE = {
    "out": dict(f=OUT, b=OUT),
    # shut, along the body, as a swift sits: elbow back, wrist forward, the hand back over the tail
    "fold": dict(f=P_((way(158, 8), (.45, .88, 0)), (way(14, -6), (.5, .86, 0)), (way(181, 0), (.50, .86, 0)), (way(184, -2), (.45, .89, 0)), 1.15, 1.), b=P_((way(150, 14), (.45, .88, 0)), (way(22, -4), (.5, .86, 0)), (way(181, 1), (.42, .9, 0)), (way(184, -2), (.4, .92, 0)), 1.15, 1.)),
    # round itself like a cloak; the body stands upright then, so ahead is up and down is ahead: two leaves over breast and head, two round the sides, and the long ends laid back over the top
    "wrap": dict(f=P_((way(38, -66), (.85, .1, .5)), (way(-4, -52), (.62, -.75, 0)), (way(0, 12), (.52, -.85, 0)), (way(-3, 22), (.42, -.90, 0)), .25, .6), b=P_((way(58, -20), (.8, .5, .3)), (way(6, -34), (.97, .05, 0)), (way(-2, 12), (.97, .1, 0)), (way(-10, 6), (.95, .2, 0)), .3, .6)),
    # as it comes up through him: the arms drawn in under the throat, no wider than its own trunk
    "spear": dict(f=P_((way(-4, -52), (.9, .1, .3)), (way(-8, -24), (.8, -.6, 0)), (way(-2, 10), (.52, -.85, 0)), (way(-4, 20), (.42, -.90, 0)), .9, 1.3), b=P_((way(-8, -14), (.9, .4, 0)), (way(-2, -22), (.97, .05, 0)), (way(-3, 12), (.97, .1, 0)), (way(-8, 6), (.95, .2, 0)), .9, 1.3)),
    # the same, its ends standing up: a bud about to open
    "bud": dict(f=P_((way(46, -58), (.85, .0, .5)), (way(4, -48), (.66, -.72, 0)), (way(8, 2), (.52, -.85, 0)), (way(9, 8), (.42, -.90, 0)), .15, .4), b=P_((way(66, -8), (.75, .55, .3)), (way(14, -26), (.97, .05, 0)), (way(9, 4), (.97, .1, 0)), (way(8, 2), (.95, .2, 0)), .2, .4)),
    # held high and wide: the roar
    "wide": dict(f=P_((way(70, 22), (-.2, .9, .35)), (way(72, 34), (-.45, .85, .25)), (way(88, 30), (-.4, .88, .2)), (way(108, 20), (-.3, .93, .1)), 0., 0.), b=P_((way(95, 20), (-.3, .9, .2)), (way(92, 22), (-.3, .93, .1)), (way(108, 12), (-.2, .97, 0)), (way(124, 2), (0, 1, 0)), 0., 0.)),
    # half in, for the way up of a strong beat
    "half": dict(f=P_((way(95, 25), (-.1, 1, 0)), (way(62, 20), (0, 1, 0)), (way(140, 5), (.1, 1, 0)), (way(152, -6), (.15, 1, 0)), .6, .5), b=P_((way(105, 28), (0, 1, 0)), (way(70, 18), (0, 1, 0)), (way(145, 4), (.1, 1, 0)), (way(156, -6), (.1, 1, 0)), .6, .5)),
    # shut to shoot through a hole: all straight back
    "dart": dict(f=P_((way(145, 4), (.25, .97, 0)), (way(36, -4), (.25, .97, 0)), (way(172, -2), (.25, .97, 0)), (way(177, -2), (.25, .97, 0)), 1.1, 1.), b=P_((way(145, 10), (.2, .97, 0)), (way(50, 2), (.2, .97, 0)), (way(174, 0), (.2, .97, 0)), (way(178, 0), (.2, .97, 0)), 1.1, 1.)),
    # dragged upwards by the air while it falls
    "drag": dict(f=P_((way(80, 42), (-.5, .8, 0)), (way(70, 58), (-.7, .6, 0)), (way(110, 62), (-.8, .5, 0)), (way(130, 66), (-.8, .5, 0)), .2, 0.), b=P_((way(110, 38), (-.5, .8, 0)), (way(100, 50), (-.6, .7, 0)), (way(130, 55), (-.7, .6, 0)), (way(150, 60), (-.7, .6, 0)), .2, 0.)),
    # on its wrists, as it sits and as it crawls
    "prop": dict(f=P_((way(108, 4), (.2, .95, 0)), (way(38, -52), (.6, .7, 0)), (way(168, 9), (.42, .9, 0)), (way(174, 3), (.35, .93, 0)), .9, .9), b=P_((way(140, 18), (.45, .88, 0)), (way(40, -14), (.5, .86, 0)), (way(176, 0), (.35, .93, 0)), (way(180, -3), (.35, .93, 0)), 1., 1.)),
    # let fall on the ground, wet
    "limp": dict(f=P_((way(66, -22), (-.1, .95, -.2)), (way(78, -28), (.3, .95, 0)), (way(118, 1), (.06, 1, 0)), (way(128, .5), (.0, 1, 0)), .35, .15), b=P_((way(112, -30), (.3, .9, 0)), (way(98, -35), (.4, .9, 0)), (way(148, 0), (.05, 1, 0)), (way(156, 0), (0, 1, 0)), .5, .3)),
}
RESTDIR = {}
def rests(S):
    if not RESTDIR:
        for w in "fb":
            for q in SEG: b = S[f"{w}_{q}_l"]; RESTDIR[w, q] = frame(unit(b["tail"] - b["head"]), V(0, 1, 0))
def turnto(w, q, x):
    if x is None: return np.eye(3)
    d, n = x; return frame(unit(V(*d)), V(*n)) @ RESTDIR[w, q].T
def posture(name):
    if isinstance(name, dict): return name
    return {w: dict(R=[turnto(w, q, x) for q, x in zip(SEG, POSTURE[name][w]["seg"])], close=POSTURE[name][w]["close"], sec=POSTURE[name][w]["sec"]) for w in "fb"}
ease = lambda t: t * t * (3 - 2 * t)
def along_(keys, t):
    """keys (second, posture name): which two, and how far"""
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b: return p, q, ease(max(0., min(1., (t - a) / max(1e-6, b - a))))
    return keys[-1][1], keys[-1][1], 0.
FINGER = {"f": (40., 20.), "b": (36., 18.)}          # how far the two inner fans turn when the hand is shut
def bird(S, y=0., z=0., x=0., pitch=0., roll=0., yaw=0., chest=(0, 0, 0), neck=(0, 0, 0), arch=0., head=(0, 0, 0), jaw=0., tail=(0, 0), curl=0., wave=0., t=0., wings=None, beat=(0., 0.), ph=0., shiver=0., ground=0., reef=0., lag=.16, now=0., tongue=0.):
    """neck: shared by its three bones; arch: an S in it (up at the root, down at the skull). tail (up, side); curl: how far it is rolled up, 0 as drawn. wings {f, b: keys}, beat (front, back) as a share of a full beat at phase ph"""
    rests(S); P = Pose(S); P.root("root", np.eye(3), V(0, 0, 0)); R_ = ry(yaw) @ rx(pitch) @ rz(roll); P.root("pelvis", R_, MID + V(x, y, z) + R_ @ (S["pelvis"]["head"] - MID)); c = V(*chest) / 2
    for b in ("belly", "chest"): P.turn(b, ry(c[1]) @ rx(c[0]) @ rz(c[2]))
    k = V(*neck) / 3
    for i, a in enumerate((1., .1, -1.1)): P.turn(f"neck{i+1}", ry(k[1]) @ rx(k[0] + arch * a) @ rz(k[2]))
    P.turn("head", ry(head[1]) @ rx(head[0]) @ rz(head[2])); P.turn("jaw", rx(-jaw) if False else rx(jaw * -1.)); [P.turn(f"tongue{i+1}") for i in range(NT)]
    LOC = {}
    for i in range(24): w = 2 * math.pi * t - i * .34; LOC[i] = ry(tail[1] / 24 + wave * (.5 + .07 * i) * math.sin(w)) @ rx(tail[0] / 24 + curl * (6 + .9 * i) + wave * (.4 + .05 * i) * math.sin(w + 1.1)); P.turn(f"tail{i+1}", LOC[i])
    if ground:          # the tail lies on the floor instead of going through it
        for i in range(24):
            b = f"tail{i+1}"; r = 8.4 * (1 - i / 24) ** 1.5 + 1.2; Ro = P.R[f"tail{i}" if i else "pelvis"]; P.turn(b, Ro.T @ P.R[b]); e = P.tail(b); d = e - P.H[b]; L = np.linalg.norm(d)
            if e[1] < r: q = d.copy(); q[1] = max(-L * .999, min(L * .9, r - P.H[b][1])); h = math.hypot(q[0], q[2]); k_ = math.sqrt(max(1e-6, L * L - q[1] ** 2)) / h if h > .3 else 0; q = V(q[0] * k_, q[1], q[2] * k_) if k_ else V(0, q[1], math.sqrt(max(0, L * L - q[1] ** 2))); ax = np.cross(d, q); n_ = np.linalg.norm(ax); P.world(b, (spin(ax, math.degrees(math.atan2(n_, d @ q))) if n_ > 1e-6 else np.eye(3)) @ P.R[b])
            for j in range(i + 1, 24): P.turn(f"tail{j+1}", LOC[j])
    for w in "fb":
        keys = (wings or {}).get(w) or [(0, "out")]; A = beat[0 if w == "f" else 1]; p0 = ph - (0 if w == "f" else .33)
        Rs, cl, se = [], 0, 0
        for i, q in enumerate(SEG):
            a, b, u = along_(keys, now - lag * i * (1.25 if w == "b" else 1.)); pa, pb = posture(a)[w], posture(b)[w]; Rs.append(between(pa["R"][i], pb["R"][i], u))
            if reef:          # on the way up of a beat the wing is drawn in
                r = reef * max(0., math.cos(2 * math.pi * (p0 - .07 * i))); Rs[-1] = between(Rs[-1], posture("half")[w]["R"][i], r)
            if i == 2: cl, se = pa["close"] * (1 - u) + pb["close"] * u, pa["sec"] * (1 - u) + pb["sec"] * u
        s2 = lambda d: math.sin(2 * math.pi * (p0 - d)); add = np.cumsum([A * (30 * s2(0) + 4), A * (14 * s2(.11) - 2), A * (17 * s2(.20) - 3), A * (20 * s2(.29) - 4)])
        for n, s in (("l", 1), ("r", -1)):
            ch = P.R["chest"]; m = (lambda R: R) if s > 0 else (lambda R: M_ @ R @ M_); sh = shiver * math.sin(97 * now + s + (w == "b") * 2)
            for i, q in enumerate(SEG): P.world(f"{w}_{q}_{n}", ch @ m(rz(add[i] + sh * (i + 1) * .5) @ Rs[i]))
            fa, fb_ = FINGER[w]; H = P.R[f"{w}_hand_{n}"]; P.world(f"{w}_fana_{n}", H @ ry(s * fa * cl)); P.world(f"{w}_fanb_{n}", H @ ry(s * fb_ * cl)); P.world(f"{w}_sec_{n}", P.R[f"{w}_fore_{n}"] @ ry(-s * 78 * se))
    for n in "lr": P.turn("leg_" + n)
    return P
def sheet(S, B, poses, path, views=((142, 10),), sc=2.0, W=420, H=420, at=(0, 40, 0), cols=6):
    n = len(poses) * len(views); cols = min(cols, n); o = Image.new("RGB", (W * cols, H * -(-n // cols))); k = 0
    for P in poses:
        for y, p in views: shot(B, P, "/tmp/_b.png", y, p, sc, W, H, at); o.paste(Image.open("/tmp/_b.png").convert("RGB"), (W * (k % cols), H * (k // cols))); k += 1
    o.save(path)
def clip(S, sec, K, f, b=None, loop=False, late=0., lag=.16, rate=None, **fix):
    """K: name -> [(second, value)]; f, b: the postures of the two pairs over time (b: the same, `late` seconds later); rate: beats a second over time"""
    n = round(sec * FPS); m = n if loop else n + 1; tr = {k: periodic([(t / sec, v) for t, v in q if t < sec - 1e-6], n) if loop else through([(t * FPS, v) for t, v in q], m) for k, q in K.items()}; b = b or [(t + (late if i else 0), p) for i, (t, p) in enumerate(f)]; out = []; ph = 0.
    vec = ("chest", "neck", "head", "tail", "beat")
    for i in range(m):
        g = {k: (tuple(float(x) for x in v[i]) if k in vec else float(np.ravel(v[i])[0])) for k, v in tr.items()}; r = g.pop("rate", 0.); out.append(bird(S, **{**dict(t=i / max(1, n), now=i / FPS + (0 if not loop else 0), wings=dict(f=f, b=b), lag=lag, ph=ph), **fix, **g})); ph += r / FPS
    return out
def cyc(sec, n, f): return [(sec * i / n, f(i / n)) for i in range(n)]
SIN = lambda u, d=0.: math.sin(2 * math.pi * (u - d))
FLOOR = -25.5                       # so deep its middle sinks when it lies on its belly
def birth(S):
    """something black pushes out of the wound, in three heaves, like a flower out of the ground: shut, and nobody would say what it is. It stands still. Then the two leaves in front part, then those at the sides, slowly, and there is a head between them; and it roars, for the first time in who knows how long. Then it smells the air from above"""
    K = dict(y=[(0, -196), (.25, -196), (.9, -128), (1.25, -133), (2.1, -62), (2.5, -68), (3.5, -9), (3.8, -13), (5.2, -10), (7.7, -6), (8.1, -2), (9.6, -4), (10.4, -8), (11.2, -7)], pitch=[(0, 84), (.9, 81), (1.25, 86), (2.1, 80), (2.5, 86), (3.5, 82), (5.2, 84), (6.6, 80), (7.6, 86), (8.0, 62), (9.5, 64), (10.4, 78), (11.2, 76)], roll=[(0, 0), (.9, 3), (1.25, -2), (2.1, -4), (2.5, 2), (3.5, 0), (11.2, 0)], yaw=[(0, 0), (.9, 5), (2.1, -6), (3.5, 0), (11.2, 0)],
             chest=[(0, (-6, 0, 0)), (5.2, (-6, 0, 0)), (7.5, (10, 0, 0)), (8.0, (-4, 0, 0)), (9.6, (0, 0, 0)), (10.4, (8, 0, 0)), (11.2, (8, 0, 0))], neck=[(0, (26, 0, 0)), (5.2, (26, 0, 0)), (6.4, (14, 0, 0)), (7.5, (30, 0, 0)), (7.95, (-34, 0, 0)), (8.4, (-30, 7, 0)), (8.9, (-30, -7, 0)), (9.5, (-26, 0, 0)), (10.3, (22, 5, 0)), (11.2, (24, -4, 0))], arch=[(0, 0), (5.2, 0), (6.8, 16), (7.95, 20), (9.5, 18), (10.4, 4), (11.2, 4)], head=[(0, (-30, 0, 0)), (5.2, (-30, 0, 0)), (6.6, (-50, 0, 0)), (7.5, (-16, 0, 0)), (8.0, (-34, 0, 0)), (9.5, (-30, 0, 0)), (10.3, (8, 0, 6)), (11.2, (6, 0, -6))],
             jaw=[(0, 0), (7.55, 0), (7.95, 38), (9.1, 34), (9.6, 4), (11.2, 6)], curl=[(0, 3.2), (10.6, 3.2), (11.2, 2.4)], wave=[(0, 0), (11.2, 0)], shiver=[(0, 0), (3.9, .3), (5.0, .8), (5.4, 0), (7.9, 0), (8.05, .9), (9.3, .7), (9.7, 0), (11.2, 0)], beat=[(0, (0, 0)), (7.4, (0, 0)), (8.1, (.16, .16)), (9.4, (.14, .14)), (11.2, (.08, .08))], rate=[(0, 1.), (11.2, 1.)])
    return clip(S, 11.2, K, [(0, "spear"), (2.3, "spear"), (3.9, "wrap"), (4.6, "wrap"), (5.6, "bud"), (7.5, "wide"), (11.2, "wide")], [(0, "spear"), (2.3, "spear"), (3.9, "wrap"), (5.0, "wrap"), (6.0, "bud"), (8.0, "wide"), (11.2, "wide")], lag=.24)
def takeoff(S):
    """from where it stands: it sinks, rears, and beats itself off the ground (his word: "rearing and beating its wings powerfully")"""
    K = dict(y=[(0, -7), (.45, -18), (.75, -2), (1.1, 10), (1.5, 6), (2.0, 4), (2.6, 0)], pitch=[(0, 76), (.45, 58), (.8, 82), (1.4, 74), (2.0, 62), (2.6, 56)], chest=[(0, (8, 0, 0)), (.45, (-10, 0, 0)), (.9, (10, 0, 0)), (2.6, (0, 0, 0))], neck=[(0, (24, 0, 0)), (.45, (-14, 0, 0)), (.9, (16, 0, 0)), (2.6, (4, 0, 0))], head=[(0, (6, 0, 0)), (.45, (10, 0, 0)), (1., (-10, 0, 0)), (2.6, (-6, 0, 0))], jaw=[(0, 6), (.6, 4), (.9, 30), (1.5, 20), (2.6, 8)], wave=[(0, .2), (2.6, 1.6)], beat=[(0, (.1, .1)), (.35, (.2, .2)), (.6, (1.9, 1.7)), (2.6, (1.5, 1.35))], rate=[(0, .5), (.5, 1.1), (2.6, 1.25)], reef=[(0, 0), (.9, 0), (1.3, .5), (2.6, .55)])
    return clip(S, 2.6, K, [(0, "wide"), (.5, "wide"), (1.2, "out"), (2.6, "out")], ground=1.)
def climb(S):
    s = .8; return clip(S, s, dict(y=cyc(s, 8, lambda u: -7 * SIN(u, .16)), pitch=cyc(s, 8, lambda u: 56 + 4 * SIN(u, .3)), neck=cyc(s, 8, lambda u: (5 - 5 * SIN(u, .35), 0, 0)), head=cyc(s, 8, lambda u: (-6 + 5 * SIN(u, .4), 0, 0)), chest=cyc(s, 8, lambda u: (4 * SIN(u, .2), 0, 0))), [(0, "out")], loop=True, beat=(1.5, 1.35), rate=[(0, 0)]) if False else [bird(S, y=-7 * SIN(u, .16), pitch=56 + 4 * SIN(u, .3), neck=(5 - 5 * SIN(u, .35), 0, 0), head=(-6 + 5 * SIN(u, .4), 0, 0), chest=(4 * SIN(u, .2), 0, 0), jaw=7, wave=1.6, t=u, ph=u, beat=(1.5, 1.35), reef=.55, wings=dict(f=[(0, "out")], b=[(0, "out")])) for u in np.arange(16) / 16]
def fly(S): return [bird(S, y=-5 * SIN(u, .16), pitch=5 + 3 * SIN(u, .3), neck=(4 - 3 * SIN(u, .35), 0, 0), head=(-2 + 3 * SIN(u, .4), 0, 0), chest=(3 * SIN(u, .2), 0, 0), jaw=5, wave=1.5, t=u, ph=u, beat=(1.05, .9), reef=.38, wings=dict(f=[(0, "out")], b=[(0, "out")])) for u in np.arange(28) / 28]
def glide(S): return [bird(S, y=1.5 * SIN(u), pitch=-2 + 1.5 * SIN(u, .2), roll=3 * SIN(u, .1), neck=(4, 6 * SIN(u, .4), 0), head=(-2, 5 * SIN(u, .45), 0), jaw=4, wave=1.3, t=u, ph=u, beat=(.12, .12), wings=dict(f=[(0, "out")], b=[(0, "out")])) for u in np.arange(100) / 100]
def hover(S): return [bird(S, y=-9 * SIN(u, .16), pitch=42 + 4 * SIN(u, .3), neck=(-20 - 4 * SIN(u, .35), 0, 0), arch=10, head=(-16 + 4 * SIN(u, .4), 0, 0), jaw=8, wave=1.4, t=u, ph=u, beat=(1.3, 1.2), reef=.5, wings=dict(f=[(0, "wide")], b=[(0, "wide")])) for u in np.arange(20) / 20]
def dart(S): return [bird(S, pitch=80 + 1.5 * SIN(u), neck=(6, 0, 0), head=(-2, 0, 0), wave=2., t=u, now=u, shiver=.5, wings=dict(f=[(0, "dart")], b=[(0, "dart")])) for u in np.arange(20) / 20]
def bump(S):
    """the lid. Skull first, then everything behind it"""
    K = dict(y=[(0, 0), (.1, 3), (.25, -9), (1.0, -4)], pitch=[(0, 56), (.1, 62), (.35, 24), (1.0, -18)], roll=[(0, 0), (.3, 14), (1.0, 30)], yaw=[(0, 0), (.3, 10), (1.0, 24)], chest=[(0, (0, 0, 0)), (.12, (-20, 0, 0)), (.5, (12, 0, 0)), (1., (6, 0, 0))], neck=[(0, (6, 0, 0)), (.09, (-52, 12, 0)), (.3, (22, -24, 0)), (1., (-10, 14, 0))], head=[(0, (-4, 0, 0)), (.09, (-44, 0, 18)), (.35, (18, 0, -20)), (1., (0, 0, 20))], jaw=[(0, 8), (.12, 36), (.6, 24), (1., 28)], beat=[(0, (1., 1.)), (.15, (.2, .2)), (1., (.3, .3))], rate=[(0, 1.2), (1., 2.)], wave=[(0, 1.5), (1., 3.)])
    return clip(S, 1.0, K, [(0, "out"), (.35, "drag"), (1., "drag")], lag=.05)
def tumble(S): return [bird(S, pitch=-26 + 20 * SIN(u), roll=30 + 26 * SIN(u, .3), yaw=24 + 16 * SIN(u, .55), neck=(-8 + 20 * SIN(u, .2), 20 * SIN(u, .5), 0), head=(0, 0, 24 * SIN(u, .7)), jaw=28 + 8 * SIN(2 * u), wave=4., t=u, ph=2 * u, beat=(.35, .5), wings=dict(f=[(0, "drag")], b=[(0, "drag")])) for u in np.arange(20) / 20]
LIE = dict(y=FLOOR, pitch=1., roll=5., chest=(0, 0, 0), neck=(-15, 16, 0), head=(1, 0, 10), jaw=5., tail=(6, 26), curl=0.)
def splat(S):
    """on the iron, and it is heavier than it looks. Once more the wings try, and then not"""
    K = dict(y=[(0, -16), (.06, FLOOR - 2), (.22, -15), (.42, FLOOR - 1), (.55, -22.5), (.7, FLOOR), (1.5, FLOOR), (1.75, -20), (2.1, FLOOR), (3., FLOOR)], pitch=[(0, -20), (.1, -7), (.25, 5), (.45, -2), (.7, 1), (1.5, 1), (1.75, 8), (2.1, 0), (3., 1)], roll=[(0, 26), (.1, 10), (.3, -6), (.6, 5), (3., 5)], yaw=[(0, 20), (.5, 0), (3., 0)], chest=[(0, (0, 0, 0)), (.1, (-9, 0, 0)), (.3, (8, 0, 0)), (.6, (0, 0, 0)), (1.5, (0, 0, 0)), (1.75, (10, 0, 0)), (2.1, (0, 0, 0)), (3., (0, 0, 0))], neck=[(0, (-10, 10, 0)), (.07, (-24, 0, 0)), (.24, (26, -10, 0)), (.5, (-20, 10, 0)), (.62, (-10, 12, 0)), (.8, (-15, 14, 0)), (1.4, (-15, 14, 0)), (1.75, (20, 0, 0)), (2.2, (-17, 14, 0)), (3., (-15, 16, 0))], head=[(0, (0, 0, 0)), (.5, (8, 0, 12)), (1.4, (1, 0, 12)), (1.75, (-10, 0, 0)), (3., (1, 0, 10))], jaw=[(0, 30), (.1, 2), (.25, 30), (.9, 10), (1.6, 8), (1.8, 26), (2.3, 6), (3., 5)], tail=[(0, (20, 0)), (.3, (30, 10)), (.8, (6, 26)), (3., (6, 26))], beat=[(0, (0, 0)), (1.45, (0, 0)), (1.65, (.55, .4)), (1.95, (.3, .2)), (2.2, (0, 0)), (3., (0, 0))], rate=[(0, 2.2), (3., 2.2)], shiver=[(0, 0), (.9, .8), (3., .5)])
    return clip(S, 3., K, [(0, "drag"), (.34, "limp"), (3., "limp")], lag=.06, ground=1.)
def lie(S): return [bird(S, ground=1., **{**LIE, "y": FLOOR + .7 * SIN(3 * u), "chest": (2.2 * SIN(3 * u), 0, 0), "jaw": 5 + 3 * SIN(3 * u, .2), "neck": (-15 + 1.5 * SIN(3 * u, .15), 16 + 2 * SIN(u), 0)}, t=u, now=u * 6, wave=.3, shiver=.5 * max(0, SIN(2 * u)) ** 2, wings=dict(f=[(0, "limp")], b=[(0, "limp")])) for u in np.arange(120) / 120]
def flinch(S): return clip(S, .7, dict(y=[(0, FLOOR), (.1, FLOOR + 5), (.35, FLOOR), (.7, FLOOR)], pitch=[(0, 1), (.1, 6), (.7, 1)], roll=[(0, 5), (.1, -6), (.7, 5)], neck=[(0, (-15, 16, 0)), (.1, (16, -12, 0)), (.3, (6, -18, 0)), (.7, (-15, 16, 0))], head=[(0, (1, 0, 10)), (.12, (-20, 0, -12)), (.7, (1, 0, 10))], jaw=[(0, 5), (.12, 34), (.7, 5)], tail=[(0, (6, 26)), (.2, (12, 6)), (.7, (6, 26))], beat=[(0, (0, 0)), (.1, (.4, .4)), (.7, (0, 0))], rate=[(0, 3.), (.7, 3.)]), [(0, "limp")], lag=.02, ground=1.)
def recoil(S):
    """struck where it lies, it throws itself back from you, screaming, beating at you with everything, and falls down again further off"""
    K = dict(y=[(0, FLOOR), (.12, -12), (.5, 8), (.9, 6), (1.3, -6), (1.55, FLOOR - 1), (1.7, -21), (1.9, FLOOR), (2.4, FLOOR)], pitch=[(0, 1), (.15, 26), (.5, 52), (1.0, 44), (1.5, 4), (2.4, 1)], roll=[(0, 5), (.3, -8), (.9, 6), (2.4, 5)], chest=[(0, (0, 0, 0)), (.4, (14, 0, 0)), (1.5, (-6, 0, 0)), (2.4, (0, 0, 0))], neck=[(0, (-15, 16, 0)), (.2, (24, 0, 0)), (.5, (-26, 6, 0)), (.8, (-26, -8, 0)), (1.2, (-20, 4, 0)), (1.6, (-6, 8, 0)), (2.4, (-15, 16, 0))], arch=[(0, 0), (.4, 18), (1.2, 12), (1.8, 0), (2.4, 0)], head=[(0, (1, 0, 10)), (.3, (-20, 0, 0)), (1.2, (-24, 0, 0)), (2.4, (1, 0, 10))], jaw=[(0, 5), (.2, 40), (1.1, 36), (1.6, 12), (2.4, 5)], tail=[(0, (6, 26)), (.5, (-10, 0)), (1.6, (10, 10)), (2.4, (6, 26))], beat=[(0, (0, 0)), (.2, (1.2, 1.1)), (1.2, (1.1, 1.)), (1.5, (0, 0)), (2.4, (0, 0))], rate=[(0, 2.4), (2.4, 2.4)], shiver=[(0, 0), (1.7, 0), (2.4, .5)])
    return clip(S, 2.4, K, [(0, "limp"), (.25, "wide"), (1.2, "wide"), (1.62, "limp"), (2.4, "limp")], lag=.04, ground=1.)
def hope(S): return [bird(S, ground=1., y=-17 + .6 * SIN(2 * u), pitch=12 + .8 * SIN(2 * u), roll=2 * SIN(u), chest=(3 + 1.5 * SIN(2 * u), 0, 0), neck=(12 + 2 * SIN(2 * u, .1), 3 * SIN(u, .3), 0), arch=14, head=(-22 + 2 * SIN(2 * u, .2), 0, 7 * SIN(u, .2)), jaw=3 + 2 * SIN(2 * u, .2), tail=(10, 20), t=u, now=5 * u, wave=.5, shiver=.25 * max(0, SIN(u)), wings=dict(f=[(0, "prop")], b=[(0, "prop")])) for u in np.arange(100) / 100]
def lift(S): return clip(S, 1.6, dict(y=[(0, FLOOR), (.5, -24), (1.0, -15), (1.6, -17)], pitch=[(0, 1), (.5, 3), (1.1, 15), (1.6, 12)], roll=[(0, 5), (.6, -4), (1.6, 0)], chest=[(0, (0, 0, 0)), (1., (7, 0, 0)), (1.6, (3, 0, 0))], neck=[(0, (-15, 16, 0)), (.6, (-8, 8, 0)), (1.2, (18, 0, 0)), (1.6, (12, 0, 0))], arch=[(0, 0), (1.6, 14)], head=[(0, (1, 0, 10)), (1.6, (-22, 0, 0))], jaw=[(0, 5), (1.6, 3)], tail=[(0, (6, 26)), (1.6, (10, 20))], shiver=[(0, .5), (.8, .9), (1.6, .1)]), [(0, "limp"), (.9, "prop"), (1.6, "prop")], lag=.08, ground=1.)
def rise(S):
    """the light falls on it. It looks up, shakes the wet off, from the neck to the tail, looks at you once more, and opens its wings"""
    sh = [(1.35 + .1 * i, 15. * (-1) ** i * (1 - i / 9)) for i in range(8)]
    K = dict(y=[(0, -17), (.9, -12), (1.3, -14), (2.2, -14), (3.1, -12), (4.0, -7)], pitch=[(0, 12), (.9, 26), (1.3, 18), (2.2, 18), (3.1, 20), (4.0, 76)], roll=[(0, 0), *[(t + .04, v * .7) for t, v in sh], (2.3, 0), (4., 0)], chest=[(0, (3, 0, 0)), (.9, (10, 0, 0)), (2.2, (2, 0, 0)), (4., (8, 0, 0))], neck=[(0, (12, 0, 0)), (.8, (36, 0, 0)), (1.25, (16, 0, 0)), *[(t, (14, v * .5, 0)) for t, v in sh], (2.5, (-6, 0, 0)), (3.1, (-8, 0, 0)), (4., (24, 0, 0))], arch=[(0, 14), (4., 4)], head=[(0, (-22, 0, 0)), (.8, (14, 0, 0)), (1.25, (-16, 0, 0)), *[(t + .02, (-14, 0, 1.9 * v)) for t, v in sh], (2.5, (-8, 0, 12)), (3.1, (-8, 0, 14)), (4., (6, 0, 0))], jaw=[(0, 3), (.8, 10), (1.3, 0), (2.5, 4), (4., 6)], tail=[(0, (10, 20)), (2.2, (10, 4)), (4., (0, 0))], wave=[(0, .5), (1.5, 2.), (2.3, .6), (4., 1.)], shiver=[(0, 0), (1.3, 0), (1.45, 2.2), (2.1, 1.2), (2.4, 0), (4., 0)], beat=[(0, (0, 0)), (4., (.1, .1))], rate=[(0, 1.), (4., 1.)])
    return clip(S, 4., K, [(0, "prop"), (1.25, "prop"), (1.5, "half"), (2.2, "half"), (2.6, "prop"), (3.1, "prop"), (3.9, "wide"), (4., "wide")], lag=.1, ground=1.)
def gaze(S, a): return [bird(S, neck=(0, a * .75, 0), head=(0, a * .35, 0))] * 4
EVENTS = dict(birth=[(6, "squelch"), (30, "squelch"), (56, "squelch"), (98, "rustle"), (112, "unfold"), (158, "scream"), (206, "sniff")], takeoff=[(13, "beat"), (30, "beat"), (47, "beat")], climb=[(5, "beat")], fly=[(8, "beat")], hover=[(6, "beat")], bump=[(1, "clang")], splat=[(1, "slam"), (8, "thud"), (35, "moan")], flinch=[(1, "shriek")], recoil=[(3, "scream"), (8, "beat"), (17, "beat"), (31, "thud")], lie=[(20, "wheeze"), (80, "wheeze")], hope=[(30, "coo")], lift=[(6, "rustle")], rise=[(10, "coo"), (28, "rustle"), (36, "rustle"), (62, "unfold")])
def all_(S):
    """name: (poses, seconds, loops, what the script knows)"""
    M = dict(idle=(hope(S), 5.0, True), fly=(fly(S), 1.4, True), glide=(glide(S), 5.0, True), hover=(hover(S), 1.0, True), climb=(climb(S), .8, True), dart=(dart(S), 1.0, True), birth=(birth(S), 11.2, False), takeoff=(takeoff(S), 2.6, False), bump=(bump(S), 1.0, False), tumble=(tumble(S), 1.0, True), splat=(splat(S), 3.0, False), lie=(lie(S), 6.0, True), flinch=(flinch(S), .7, False), recoil=(recoil(S), 2.4, False), lift=(lift(S), 1.6, False), hope=(hope(S), 5.0, True), rise=(rise(S), 4.0, False))
    return {k: (*v, dict(events=EVENTS.get(k, []))) for k, v in M.items()}
def points(S, P): return np.array([P.at("chest", V(0, 38, -8)), P.at("head", HEAD_AT(0, 2, -14)), P.at("head", HEAD_AT(0, 0, -28)), P.tail("f_hand_l"), P.tail("f_hand_r"), P.at("pelvis", V(0, 36, 30)), P.tail("tail10")]) / 16          # chest, skull, beak, wrists, rump, tail
def loaded():
    import pickle, os, hashlib; k_ = "/tmp/bird_" + hashlib.md5(open(species.__file__, "rb").read()).hexdigest()[:8] + ".pkl"
    if os.path.exists(k_): return pickle.load(open(k_, "rb"))
    from types import SimpleNamespace as NS; S, B = living(); B.paint(); print(len(B.quads), "faces", len(S.names()), "bones")
    for q in B.quads: q.f = q.src = None
    B = NS(quads=B.quads); pickle.dump((S, B), open(k_, "wb")); return S, B
if __name__ == "__main__":
    if "write" in sys.argv: S, B = living(); B.paint(); M = {k: v[:3] for k, v in all_(S).items()}; D = HERE / "models/game/species"; print(len(B.quads), "faces", write(D, "ares_species", S, B, M), check(D, "ares_species", S, B, M)); sys.exit()
    S, B = loaded(); M = all_(S)
    for k in sys.argv[1:]:
        if ":" in k: k, ts = k.split(":"); F = M[k][0]; I = [min(len(F) - 1, round(float(t) * FPS)) for t in ts.split(",")]
        else: F = M[k][0]; I = np.linspace(0, len(F) - 1, 12).round().astype(int)
        sheet(S, B, [F[i] for i in I], f"/tmp/bird_{k}.png", ((138, 10),), 1.25, 420, 380, at=(0, 70, 0), cols=6)
    low = {k: round(min(min(float((R @ (q.o + q.eu * a + q.ev * b) + t)[1]) for q in B.quads[::3] for R, t in [bn[q.bone]] for a in (0, 1) for b in (0, 1)) for f in F[::12] for bn in [f.bones()]), 1) for k, (F, *_r) in M.items() if k in ("lie", "hope", "lift", "rise", "splat", "recoil")}; print("lowest", low)
