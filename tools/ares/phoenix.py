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
    # like an angel's (his word, 2027-01-01, 21:51): the body stands upright, the wrists meet above its head, and the long feathers hang down before face, breast and flanks. Nothing of it can be seen
    "veil": dict(f=P_((way(2, -62), (.85, .1, .5)), (way(-36, -58), (.55, -.5, -.6)), (way(183, 1), (.30, -.95, .1)), (way(179, 10), (.34, -.94, 0)), -.1, .9), b=P_((way(26, -16), (.75, .6, .2)), (way(-10, -14), (.85, -.3, -.3)), (way(176, 2), (.86, -.50, 0)), (way(177, 3), (.92, -.38, 0)), -.1, .9)),
    # going on its wrists (21:51: "in the same posture as the abomination"): the long part of the wing stands up beside the arm and back, as his scythes do; arm and forearm are led by the wrist on the ground
    "stalk": dict(f=P_((way(120, -45), (.6, .7, 0)), (way(20, -60), (.7, .5, .2)), (way(152, 52), (.90, .42, 0)), (way(164, 38), (.86, .5, 0)), 1.15, 1.1), b=P_((way(150, 14), (.45, .88, 0)), (way(22, -4), (.5, .86, 0)), (way(178, 8), (.42, .9, 0)), (way(182, 3), (.4, .92, 0)), 1.15, 1.)),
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
DOWN = .36                          # the way down takes this share of a beat, the way up the rest: a blow, and a breath
def W(u):
    """time within a beat -> where the wing is. 0: at the top, the blow begins"""
    k = math.floor(u); f = u - k; return k + (.25 + .5 * f / DOWN if f < DOWN else .75 + .5 * (f - DOWN) / (1 - DOWN))
BEND = [1.5 if i < 4 else -5 if i < 8 else 4 if i < 11 else 15 + 4.2 * (i - 11) for i in range(24)]          # how the tail is drawn, from piece to piece (species.swirl)
TUCK = dict(thigh=((.22, -.80, .30), (0, 0, 1)), shin=((-.10, .16, 1), (0, 1, 0)), foot=((-.06, .08, 1), (0, 1, 0)), toes=((0, -.45, 1), (0, 1, 0)))          # laid back under the tail, as a hawk carries them
LAID = dict(thigh=((.85, .10, -.50), (0, 1, 0)), shin=((.25, -.12, .95), (0, 1, 0)), foot=((.15, .0, 1), (0, 1, 0)), toes=((.1, -.03, 1), (0, 1, 0)))          # sprawled, when it lies on its belly
def legs_(S, P, on, feet, splay, lay=0.):
    """on 0: laid back; 1: on the ground where `feet` says, as his are (moves.pose)"""
    for n, s in (("l", 1), ("r", -1)):
        M1 = {}; Rp = P.R["pelvis"]
        if on > .001:
            t_ = V(*feet.get(n, S["foot_" + n]["tail"])); P.chain((f"thigh_{n}", f"shin_{n}", f"foot_{n}"), t_); P.world("toes_" + n, rx(-min(38, max(0, t_[1] - 2.9) * 6))); M1 = {b: P.R[f"{b}_{n}"].copy() for b in TUCK}
        for b, (d, u) in TUCK.items():
            k = f"{b}_{n}"; d0 = unit(S[k]["tail"] - S[k]["head"]); d = unit(V(d[0] * s + (splay * s if b != "toes" else 0), d[1], d[2])); R0 = Rp @ frame(d, V(*u)) @ frame(d0, V(*u)).T; 
            if lay > .001: d = V(*LAID[b][0]) * V(s, 1, 1); d1 = unit(V(*(Rp @ unit(d)))); d1[1] = max(d1[1], -.25 if b == "thigh" else -.06) * (b != "toes"); R0 = between(R0, frame(unit(d1), V(0, 1, 0)) @ frame(d0, V(0, 1, 0)).T, lay)
            P.world(k, between(R0, M1[b], on) if M1 else R0)
def bird(S, y=0., z=0., x=0., pitch=0., roll=0., yaw=0., chest=(0, 0, 0), neck=(0, 0, 0), arch=0., head=(0, 0, 0), jaw=0., tail=(0, 0), curl=0., wave=0., t=0., wings=None, beat=(0., 0.), ph=0., shiver=0., ground=0., reef=0., lag=.16, now=0., tongue=0., stream=0., kick=0., stand=0., wrist=None, feet=0., soles=None, legs=None, splay=0., apart=.12, twist=0.):
    """neck: shared by its three bones; arch: an S in it (up at the root, down at the skull). tail (up, side); curl: how far it is rolled up, 0 as drawn. wings {f, b: keys}, beat (front, back) as a share of a full beat at phase ph"""
    rests(S); P = Pose(S); P.root("root", np.eye(3), V(0, 0, 0)); R_ = ry(yaw) @ rx(pitch) @ rz(roll); P.root("pelvis", R_, MID + V(x, y, z) + R_ @ (S["pelvis"]["head"] - MID)); c = V(*chest) / 2
    for b in ("belly", "chest"): P.turn(b, ry(c[1]) @ rx(c[0]) @ rz(c[2]))
    k = V(*neck) / 3
    for i, a in enumerate((1., .1, -1.1)): P.turn(f"neck{i+1}", ry(k[1]) @ rx(k[0] + arch * a) @ rz(k[2]))
    P.turn("head", ry(head[1]) @ rx(head[0]) @ rz(head[2])); P.turn("jaw", rx(-jaw) if False else rx(jaw * -1.)); [P.turn(f"tongue{i+1}") for i in range(NT)]
    LOC = {}
    for i in range(24): w = 2 * math.pi * t - i * .34; LOC[i] = ry(tail[1] / 24 + wave * (.5 + .07 * i) * math.sin(w)) @ rx(tail[0] / 24 + curl * (6 + .9 * i) + wave * (.4 + .05 * i) * math.sin(w + 1.1) + stream * (BEND[i] if i else 0) + kick * (1 - .018 * i) * math.sin(2 * math.pi * (W(ph) - .20 - .045 * i))); P.turn(f"tail{i+1}", LOC[i])
    if ground:          # the tail lies on the floor instead of going through it
        for i in range(24):
            b = f"tail{i+1}"; r = 8.4 * (1 - i / 24) ** 1.5 + 1.2 - 260 * (1 - ground); Ro = P.R[f"tail{i}" if i else "pelvis"]; P.turn(b, Ro.T @ P.R[b]); e = P.tail(b); d = e - P.H[b]; L = np.linalg.norm(d)
            if e[1] < r: q = d.copy(); q[1] = max(-L * .999, min(L * .9, r - P.H[b][1])); h = math.hypot(q[0], q[2]); k_ = math.sqrt(max(1e-6, L * L - q[1] ** 2)) / h if h > .3 else 0; q = V(q[0] * k_, q[1], q[2] * k_) if k_ else V(0, q[1], math.sqrt(max(0, L * L - q[1] ** 2))); ax = np.cross(d, q); n_ = np.linalg.norm(ax); P.world(b, (spin(ax, math.degrees(math.atan2(n_, d @ q))) if n_ > 1e-6 else np.eye(3)) @ P.R[b])
            for j in range(i + 1, 24): P.turn(f"tail{j+1}", LOC[j])
    for w in "fb":
        keys = (wings or {}).get(w) or [(0, "out")]; A = beat[0 if w == "f" else 1]; p0 = W(ph - (0 if w == "f" else apart))
        Rs, cl, se = [], 0, 0
        for i, q in enumerate(SEG):
            a, b, u = along_(keys, now - lag * i * (1.25 if w == "b" else 1.)); pa, pb = posture(a)[w], posture(b)[w]; Rs.append(between(pa["R"][i], pb["R"][i], u))
            if reef:          # on the way up of a beat the wing is drawn in
                r = reef * max(0., math.cos(2 * math.pi * (p0 - .07 * i))); Rs[-1] = between(Rs[-1], posture("half")[w]["R"][i], r)
            if i == 2: cl, se = pa["close"] * (1 - u) + pb["close"] * u, pa["sec"] * (1 - u) + pb["sec"] * u
        s2 = lambda d: math.sin(2 * math.pi * (p0 - d)); add = np.cumsum([A * (30 * s2(0) + 4), A * (14 * s2(.11) - 2), A * (17 * s2(.20) - 3), A * (20 * s2(.29) - 4)])
        for n, s in (("l", 1), ("r", -1)):
            ch = P.R["chest"]; m = (lambda R: R) if s > 0 else (lambda R: M_ @ R @ M_); sh = shiver * math.sin(97 * now + s + (w == "b") * 2)
            for i, q in enumerate(SEG): P.world(f"{w}_{q}_{n}", ch @ m(rz(add[i] + sh * (i + 1) * .5) @ Rs[i] @ rx(twist * math.cos(2 * math.pi * (p0 - .10 - .07 * i)) * (.35 + .3 * i))))
            if w == "f" and stand > .001:          # the wrist on the ground
                g0 = {q: P.R[f"f_{q}_{n}"].copy() for q in ("arm", "fore")}; t_ = V(*wrist[n]); P.limb((f"f_arm_{n}", f"f_fore_{n}"), t_, V(s * .45, .1, 1.)); g1 = {q: P.R[f"f_{q}_{n}"].copy() for q in g0}; P.world(f"f_arm_{n}", between(g0["arm"], g1["arm"], stand)); P.world(f"f_fore_{n}", between(g0["fore"], g1["fore"], stand)); [P.world(f"f_{q}_{n}", P.R[f"f_{q}_{n}"]) for q in ("hand", "tip")]
            fa, fb_ = FINGER[w]; H = P.R[f"{w}_hand_{n}"]; P.world(f"{w}_fana_{n}", H @ ry(s * fa * cl)); P.world(f"{w}_fanb_{n}", H @ ry(s * fb_ * cl)); P.world(f"{w}_sec_{n}", P.R[f"{w}_fore_{n}"] @ ry(-s * 78 * se))
    legs_(S, P, stand if legs is None else legs, soles or {}, splay, ground * max(0., min(1., (30. - P.H["pelvis"][1]) / 12.)))
    return P
def sheet(S, B, poses, path, views=((142, 10),), sc=2.0, W=420, H=420, at=(0, 40, 0), cols=6):
    n = len(poses) * len(views); cols = min(cols, n); o = Image.new("RGB", (W * cols, H * -(-n // cols))); k = 0
    for P in poses:
        for y, p in views: shot(B, P, "/tmp/_b.png", y, p, sc, W, H, at); o.paste(Image.open("/tmp/_b.png").convert("RGB"), (W * (k % cols), H * (k // cols))); k += 1
    o.save(path)
def clip(S, sec, K, f, b=None, loop=False, late=0., lag=.16, rate=None, **fix):
    """K: name -> [(second, value)]; f, b: the postures of the two pairs over time (b: the same, `late` seconds later); rate: beats a second over time"""
    n = round(sec * FPS); m = n if loop else n + 1; tr = {k: periodic([(t / sec, v) for t, v in q if t < sec - 1e-6], n) if loop else through([(t * FPS, v) for t, v in q], m) for k, q in K.items()}; b = b or [(t + (late if i else 0), p) for i, (t, p) in enumerate(f)]; out = []; ph = 0.
    vec = ("chest", "neck", "head", "tail", "beat", "wl", "wr")
    for i in range(m):
        g = {k: (tuple(float(x) for x in v[i]) if k in vec else float(np.ravel(v[i])[0])) for k, v in tr.items()}; r = g.pop("rate", 0.); ph = g.pop("phase", ph); wl, wr = g.pop("wl", None), g.pop("wr", None); g.update(dict(wrist=dict(l=wl, r=wr)) if wl else {}); out.append(bird(S, **{**dict(t=i / max(1, n), now=i / FPS + (0 if not loop else 0), wings=dict(f=f, b=b), lag=lag, ph=ph), **fix, **g})); ph += r / FPS
    return out
def cyc(sec, n, f): return [(sec * i / n, f(i / n)) for i in range(n)]
SIN = lambda u, d=0.: math.sin(2 * math.pi * (u - d))
FLOOR = -25.5                       # so deep its middle sinks when it lies on its belly
HOME_ = V(16., 6.0, -15.)           # where a wrist stands
def at_(s_, z=0., y=0., x=0.): return (s_ * (HOME_[0] + x), HOME_[1] + y, HOME_[2] + z)
STAND = dict(y=-2.5, pitch=7., chest=(2, 0, 0), neck=(17, 0, 0), arch=9., head=(-19, 0, 0), jaw=3., tail=(-2, 8), stream=.45)
def birth(S):
    """it pops out of the wound like a cork, its wings over its head as an angel has them: no face, no eye, only black feathers, wet. It stands there and trembles. Then it tears them open and roars, both in one breath, for the first time in who knows how long. Then it smells the air from above"""
    K = dict(y=[(0, -112), (.20, -112), (.55, -44), (.75, -50), (1.05, -47), (1.40, 4), (1.62, -14), (1.9, -8), (3.1, -11), (3.45, -17), (3.8, 2), (4.2, -3), (5.6, -4), (6.4, -8), (7.2, -7)], pitch=[(0, 82), (.55, 86), (.9, 80), (1.4, 88), (1.7, 80), (3.1, 82), (3.45, 92), (3.85, 60), (5.5, 63), (6.4, 78), (7.2, 74)], roll=[(0, 0), (.6, 4), (.9, -3), (1.4, -4), (1.8, 2), (3.1, 0), (7.2, 0)], yaw=[(0, 0), (.6, 7), (1.0, -5), (1.5, -7), (1.9, 2), (3.1, 0), (7.2, 0)],
             chest=[(0, (-8, 0, 0)), (3.1, (-10, 0, 0)), (3.45, (-22, 0, 0)), (3.85, (14, 0, 0)), (4.3, (2, 0, 0)), (5.6, (0, 0, 0)), (6.4, (8, 0, 0)), (7.2, (8, 0, 0))], neck=[(0, (-118, 0, 0)), (3.1, (-114, 0, 0)), (3.45, (-124, 0, 0)), (3.8, (16, 0, 0)), (4.1, (-34, 0, 0)), (4.6, (-30, 9, 0)), (5.0, (-30, -8, 0)), (5.5, (-28, 3, 0)), (6.3, (20, 6, 0)), (7.2, (20, -5, 0))], arch=[(0, 0), (3.3, 0), (4.1, 22), (5.5, 18), (6.4, 6), (7.2, 6)], head=[(0, (-50, 0, 0)), (3.45, (-54, 0, 0)), (3.8, (-8, 0, 0)), (4.15, (-36, 0, 0)), (5.5, (-30, 0, 0)), (6.3, (4, 0, 7)), (7.2, (4, 0, -7))],
             jaw=[(0, 0), (3.5, 0), (3.75, 40), (5.2, 36), (5.7, 4), (7.2, 6)], curl=[(0, 3.2), (6.9, 3.2), (7.2, 2.6)], shiver=[(0, .4), (1.9, .5), (3.2, 1.1), (3.5, 0), (3.95, 0), (4.1, 1.1), (5.3, .8), (5.7, 0), (7.2, 0)], beat=[(0, (0, 0)), (3.8, (0, 0)), (4.2, (.18, .18)), (5.4, (.15, .15)), (7.2, (.08, .08))], rate=[(0, 1.), (7.2, 1.)])
    return clip(S, 7.2, K, [(0, "veil"), (3.45, "veil"), (4.35, "wide"), (7.2, "wide")], [(0, "veil"), (3.55, "veil"), (4.5, "wide"), (7.2, "wide")], lag=.10)
def takeoff(S):
    """it sinks, every wing goes up, and then it strikes itself off the ground: the first blow throws it, the next ones throw it again. The body goes with them, like a fish"""
    T0 = .40; B_ = .80; tops = [T0 + B_ * i for i in range(4)]; hit = [t + .14 for t in tops[:3]]; rest = [t + .50 for t in tops[:3]]
    zz = lambda a, b, first, last: [*first, *[q for h, r in zip(hit, rest) for q in ((h, a), (r, b))], last]
    K = dict(y=zz(-5, 9, [(0, -7), (.30, -21), (T0, -20)], (2.8, -11)), pitch=zz(70, 54, [(0, 74), (.30, 50), (T0, 56)], (2.8, 60)), chest=[(0, (8, 0, 0)), (.30, (-20, 0, 0)), *[q for h, r in zip(hit, rest) for q in ((h, (15, 0, 0)), (r, (-9, 0, 0)))], (2.8, (0, 0, 0))], neck=[(0, (20, 0, 0)), (.30, (-26, 0, 0)), *[q for h, r in zip(hit, rest) for q in ((h, (-14, 0, 0)), (r, (16, 0, 0)))], (2.8, (4, 0, 0))], head=[(0, (4, 0, 0)), (.30, (8, 0, 0)), *[q for h, r in zip(hit, rest) for q in ((h, (8, 0, 0)), (r, (-12, 0, 0)))], (2.8, (-4, 0, 0))],
             jaw=[(0, 6), (.38, 2), (.55, 34), (1.1, 18), (2.8, 8)], curl=[(0, 2.6), (.3, 2.2), (.62, 0), (2.8, 0)], stream=[(0, 0), (.3, .2), (.66, .95), (2.8, .9)], kick=[(0, 0), (.4, 0), (.8, 3.4), (2.8, 2.6)], ground=[(0, 1), (.38, 1), (.46, 0), (2.8, 0)], beat=[(0, (.08, .08)), (.28, (1.9, 1.8)), (1.4, (1.95, 1.8)), (2.8, (1.6, 1.5))], phase=[(0, .45), (.14, .6), (T0, 1.), *[(t, 1. + i + 1) for i, t in enumerate(tops[1:])]], reef=[(0, 0), (.6, .2), (1.0, .6), (2.8, .6)])
    return clip(S, 2.8, K, [(0, "wide"), (.3, "wide"), (.8, "out"), (2.8, "out")], lag=.03, apart=APART, twist=16.)
APART = .42          # the second pair strikes this much of a beat after the first: two blows a beat, and the bird is thrown twice (the owner, 22:24: "the wings beat in pairs, the first and the second beat")
def strokes(S, n, pitch, heave, beat, reef, kick, post="out", neck=0., arch=0., head=0., jaw=6., swing=8., twist=16., wave=.8):
    """one beat, round and round, as a dragon goes: first pair, second pair, and one long wave through all of it, from the skull over breast and rump to the end of the tail, each a little later than the one before"""
    out = []
    for i in range(n):
        u = i / n; one = lambda d=0.: -math.sin(2 * math.pi * W(u - d)); S_ = lambda d=0.: (.72 * one(d) + .42 * one(d + APART)); a, b, c, e = S_(.03), S_(.13), S_(.24), S_(-.06)          # -1: the wings are at the top, 1: at the bottom
        out.append(bird(S, y=heave * a, z=-.25 * heave * b, pitch=pitch - swing * b, chest=(swing * 1.1 * c, 0, 0), neck=(neck + swing * 1.0 * b - .55 * swing * c, 0, 0), arch=arch + 3.5 * e, head=(head + swing * .25 * e - .4 * swing * b, 0, 0), jaw=jaw, wave=wave, kick=kick, stream=.95, t=u, ph=u, beat=beat, reef=reef, apart=APART, twist=twist, splay=.02, wings=dict(f=[(0, post)], b=[(0, post)])))
    return out
def climb(S): return strokes(S, 16, 58., 10., (1.6, 1.5), .55, 3.2, neck=4., arch=3., head=-4., swing=9.)
def fly(S): return strokes(S, 26, 5., 8., (1.3, 1.2), .45, 2.8, neck=5., arch=4., head=-4., swing=8.)
def hover(S): return strokes(S, 18, 44., 9., (1.45, 1.35), .5, 2.4, post="wide", neck=-16., arch=10., head=-16., jaw=8., swing=7.)
def glide(S):
    """wings held, and even so nothing stands still: it rides up and down on the air, and the wave goes on through it, slowly"""
    return [bird(S, y=3. * SIN(2 * u), pitch=-1 - 2.6 * SIN(2 * u, .22), roll=4 * SIN(u, .1), yaw=1.5 * SIN(u, .2), chest=(2.2 * SIN(2 * u, .34), 1.5 * SIN(u, .25), 1.5 * SIN(u, .2)), neck=(6 + 3 * SIN(2 * u, .1), 7 * SIN(u, .4), 0), arch=4., head=(-4 - 2 * SIN(2 * u, .2), 6 * SIN(u, .5), -3 * SIN(u, .15)), jaw=4, wave=1.9, kick=.8, stream=.92, t=2 * u, ph=2 * u, beat=(.20, .18), apart=.2, twist=5., wings=dict(f=[(0, "out")], b=[(0, "out")])) for u in np.arange(120) / 120]
# ---- ridden (the owner, 22:24): whoever sits on it sits still in the saddle, so in these clips the saddle stands still and everything else moves round it
SADDLE = V(0, 49, 4)
def held(P):
    d = SADDLE - P.at("chest", V(0, 50, 2)); [P.need(b) for b in P.S.names()]
    for b in P.S.names():
        if b != "root": P.H[b] = P.H[b] + d
    return P
def soar(S): return [held(P) for P in glide(S)]
FLAP = 26
def beats(S):
    """one beat, first pair, second pair, and its end is its beginning: held down it goes on and on without a seam, and out of the glide and back into it the game blends (ridden() in install.py). phoenix_ride.js pushes at the same ticks"""
    return [held(P) for P in strokes(S, FLAP, 2., 8., (1.4, 1.3), .45, 3.0, neck=5., arch=4., head=-4., swing=8.)]
def stoop(S): return [held(bird(S, pitch=2 + 1.2 * SIN(u), roll=1.5 * SIN(u, .2), neck=(4, 2 * SIN(u, .3), 0), head=(-3, 0, 0), jaw=3, wave=.9, stream=1., kick=.8, t=u, now=u, ph=2 * u, shiver=.4, beat=(.06, .06), wings={w: [(0, {q: dict(R=[between(a, b, .30) for a, b in zip(posture("dart")[q]["R"], posture("out")[q]["R"])], close=.75, sec=.6) for q in "fb"})] for w in "fb"})) for u in np.arange(40) / 40]
def maw(S):
    """only the neck and the head, laid over whatever it does: the bite, the mouth held open to take hold, and shut on what it holds"""
    Z = dict(neck=(0, 0, 0), head=(0, 0, 0), jaw=0.); f = lambda **k: bird(S, **{**Z, **k}); D_, G_ = DOWN_, GRIP_
    K = dict(neck=[(0, (0, 0, 0)), (.13, (22, 0, 0)), (.27, D_["neck"]), (.38, (-50, 0, 0)), (.75, (0, 0, 0))], head=[(0, (0, 0, 0)), (.13, (16, 0, 0)), (.27, D_["head"]), (.75, (0, 0, 0))], jaw=[(0, 0), (.13, 62), (.22, 60), (.28, -3), (.5, -2), (.75, 0)], arch=[(0, 0), (.13, 14), (.27, -5), (.75, 0)])
    C = dict(neck=[(0, G_["neck"]), (.14, (-12, 6, 0)), (.26, (-34, -4, 0)), (.38, (-16, -7, 0)), (.5, (-33, 3, 0)), (.7, G_["neck"])], head=[(0, G_["head"]), (.14, (6, 0, 14)), (.26, (-8, 0, -6)), (.38, (4, 0, -14)), (.5, (-8, 0, 4)), (.7, G_["head"])], jaw=[(0, 13), (.13, 40), (.25, 4), (.37, 34), (.49, 5), (.7, 13)])
    return dict(chew=(clip(S, .7, C, [(0, "out")]), .7, False), bite=(clip(S, .75, K, [(0, "out")]), .75, False), reach=([f(**D_)] * 4, .2, True), grip=([f(**G_)] * 4, .2, True))
DOWN_, GRIP_ = dict(neck=(-62, 0, 0), head=(-4, 0, 0), jaw=48.), dict(neck=(-30, 0, 0), head=(-6, 0, 0), jaw=13.)          # the neck goes down for what is under it (the owner, 23:30), and holds it where one sees it
def beaks(S):
    """where the middle of the beak is, blocks from the saddle (ahead, up), grown: with the neck stretched down, and with something in it. In the glide, in every tick of a beat, and on its feet. The script puts the prey exactly there"""
    def at(P, L):
        Q = {b: P.R[b].copy() for b in P.S.names()}; N = Pose(P.S); A, Z = bird(S, neck=L["neck"], head=L["head"], jaw=L["jaw"]), bird(S)
        for b in P.S.names():
            par = P.S[b]["par"]
            if par is None: N.R[b], N.H[b] = P.R[b], P.H[b]; continue
            l = P.R[par].T @ P.R[b]
            if b.startswith(("neck", "head", "jaw")): l = (A.R[par].T @ A.R[b]) @ (Z.R[par].T @ Z.R[b]).T @ l
            N.R[b] = N.R[par] @ l; N.H[b] = N.H[par] + N.R[par] @ (P.R[par].T @ (P.H[b] - P.H[par]))
        m = (N.at("head", HEAD_AT(0, -3, -25)) + N.at("jaw", JAW_AT(0, -3, -20))) / 2 - SADDLE; return [round(-float(m[2]) / 8, 2), round(float(m[1]) / 8, 2)]
    mean = lambda F, L: np.round(np.mean([at(P, L) for P in F], 0), 2).tolist(); out = {}
    for k, L in (("down", DOWN_), ("grip", GRIP_)): out[k] = dict(air=mean(soar(S)[::12], L), beat=[at(P, L) for P in beats(S)], foot=mean([held(P) if False else P for P in hope(S)[::20]], L))
    return out
def dart(S): return [bird(S, pitch=80 + 1.5 * SIN(u), neck=(6, 0, 0), head=(-2, 0, 0), wave=.5, stream=1., kick=1.2, t=u, now=u, ph=2 * u, shiver=.5, wings=dict(f=[(0, "dart")], b=[(0, "dart")])) for u in np.arange(20) / 20]
def bump(S):
    """the lid. Skull first, then everything behind it"""
    K = dict(y=[(0, 0), (.1, 3), (.25, -9), (1.0, -4)], pitch=[(0, 56), (.1, 62), (.35, 24), (1.0, -18)], roll=[(0, 0), (.3, 14), (1.0, 30)], yaw=[(0, 0), (.3, 10), (1.0, 24)], chest=[(0, (0, 0, 0)), (.12, (-20, 0, 0)), (.5, (12, 0, 0)), (1., (6, 0, 0))], neck=[(0, (6, 0, 0)), (.09, (-52, 12, 0)), (.3, (22, -24, 0)), (1., (-10, 14, 0))], head=[(0, (-4, 0, 0)), (.09, (-44, 0, 18)), (.35, (18, 0, -20)), (1., (0, 0, 20))], jaw=[(0, 8), (.12, 36), (.6, 24), (1., 28)], beat=[(0, (1., 1.)), (.15, (.2, .2)), (1., (.3, .3))], rate=[(0, 1.2), (1., 2.)], wave=[(0, 1.5), (1., 3.)])
    return clip(S, 1.0, K, [(0, "out"), (.35, "drag"), (1., "drag")], lag=.05)
def tumble(S): return [bird(S, pitch=-26 + 20 * SIN(u), roll=30 + 26 * SIN(u, .3), yaw=24 + 16 * SIN(u, .55), neck=(-8 + 20 * SIN(u, .2), 20 * SIN(u, .5), 0), head=(0, 0, 24 * SIN(u, .7)), jaw=28 + 8 * SIN(2 * u), wave=1.6, stream=.6, kick=3., t=u, ph=2 * u, beat=(.35, .5), wings=dict(f=[(0, "drag")], b=[(0, "drag")])) for u in np.arange(20) / 20]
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
def hope(S):
    """it stands as he stood, on the wrists of the lower wings, the long feathers folded up behind them (his word, 21:51)"""
    return [bird(S, ground=1., **{**STAND, "y": STAND["y"] + .8 * SIN(2 * u), "pitch": STAND["pitch"] + .7 * SIN(2 * u), "roll": 1.5 * SIN(u), "x": 1.2 * SIN(u), "neck": (17 + 2 * SIN(2 * u, .1), 3 * SIN(u, .3), 0), "head": (-19 + 2 * SIN(2 * u, .2), 0, 7 * SIN(u, .2)), "jaw": 3 + 2 * SIN(2 * u, .2)}, t=0., now=5 * u, wave=.6, shiver=.2 * max(0, SIN(u)), stand=1., wrist=dict(l=at_(1), r=at_(-1)), wings=dict(f=[(0, "stalk")], b=[(0, "stalk")])) for u in np.arange(100) / 100]
import gaits
def gait(S, kind, mouth=0.):
    """his own walk and run, phase 3, from the same numbers (gaits.BULL; the owner, 22:27): where he sets his fists it sets the wrists of the lower wings, and the trunk, the neck and the head go exactly as his do. Its own: the folded wings that spring on its back, and the long tail"""
    G = gaits.Going(kind, 0., True); n = G.q["n"]; out = []; H = S["pelvis"]["head"]; run = kind == "run"
    for i in range(n):
        q = G.set(i / n); R_ = ry(q["yaw"]) @ rx(q["pitch"]) @ rz(q["roll"]); v = H + V(q["x"], q["y"], q["z"]) - MID - R_ @ (H - MID); u = i / n; hd, nk = V(*q["head"]), V(*q["neck"]) + .45 * V(*q["head"]); l = G.at(G.late[2], u)
        out.append(bird(S, x=v[0], y=v[1], z=v[2], pitch=q["pitch"], roll=q["roll"], yaw=q["yaw"], chest=q["chest"], neck=tuple(nk + V(14 if run else 6, 0, 0)), arch=7. if not run else 3., head=tuple(.55 * hd + V(-12. if not run else -10., 0, 0)), jaw=3. + 3 * max(0, l), tail=(-4. + (10. if run else 4.) * G.at(G.late[5], u), 6 * q["yaw"] / 8), stream=.5 if not run else .75, wave=1.3 if not run else 1.7, kick=1.6 if run else .6, ground=1., t=u, ph=u, now=u, beat=(.05 + .05 * run, .10 + .10 * run), stand=1., wrist={k: V(*p) * V(1 if k == "l" else -1, 1, 1) if p[0] > 0 and k == "r" else V(*p) for k, p in q["hands"].items()}, soles={k: S["foot_" + k]["tail"] + V(p[0] * (1 if k == "l" else -1), p[1], p[2]) for k, p in q["feet"].items()}, wings=dict(f=[(0, "stalk")], b=[(0, "stalk")])))
    return out
def stalk(S): return gait(S, "walk")
def trot(S): return gait(S, "trot")
def run(S): return gait(S, "run")
# ---- in the wild, grown, on its nest on Pavonis Mons (his order, 2027-01-01, 20:04 and 23:19)
BROOD = dict(y=-15.5, pitch=2., chest=(3, 0, 0), neck=(30, 0, 0), arch=16., head=(-26, 0, 0), jaw=2., tail=(4, 30), stream=.25)
def brood(S):
    """over its egg: down on folded legs, wings shut round it, only the neck up"""
    return [bird(S, ground=1., **{**BROOD, "y": BROOD["y"] + .7 * SIN(2 * u), "chest": (3 + 1.6 * SIN(2 * u), 0, 0), "neck": (30 + 2 * SIN(2 * u, .15), 5 * SIN(u), 0), "head": (-26 + 2 * SIN(2 * u, .2), 6 * SIN(u, .1), 5 * SIN(u, .25))}, t=0., now=6 * u, wave=.5, shiver=.15 * max(0, SIN(u, .4)), wings=dict(f=[(0, "fold")], b=[(0, "fold")])) for u in np.arange(120) / 120]
def stands(S):
    """up off the egg, and with care"""
    G, B_ = STAND, BROOD; T = 2.4; k = lambda a, b, c, d: [(0, a), (.5, b), (1.5, c), (T, d)]
    return clip(S, T, dict(y=k(B_["y"], -17, -5, G["y"]), pitch=k(2, 4, 9, G["pitch"]), chest=k(B_["chest"], (5, 0, 0), (4, 0, 0), G["chest"]), neck=k(B_["neck"], (20, 0, 0), (-4, 0, 0), G["neck"]), arch=k(16, 14, 8, G["arch"]), head=k(B_["head"], (-22, 0, 0), (-18, 0, 0), G["head"]), jaw=[(0, 2), (T, 3)], tail=k(B_["tail"], (4, 26), (0, 14), G["tail"]), stream=[(0, .25), (T, G["stream"])], stand=[(0, 0), (.3, 0), (1.2, 1), (T, 1)], wl=[(0, at_(1, 4, 0, 4)), (1.3, at_(1)), (T, at_(1))], wr=[(0, at_(-1, 4, 0, 4)), (1.5, at_(-1)), (T, at_(-1))]), [(0, "fold"), (1.2, "stalk"), (T, "stalk")], [(0, "fold"), (1.4, "stalk"), (T, "stalk")], lag=.05, ground=1.)
BACKN = 52
def back(S):
    """away from the egg, backwards, one foot after the other, its head low over the ground between you: take it"""
    G = gaits.Going("walk", 0., True); H = S["pelvis"]["head"]; out = []
    for i in range(BACKN):
        u = -i / BACKN; q = G.set(u % 1); R_ = ry(q["yaw"]) @ rx(q["pitch"]) @ rz(q["roll"]); v = H + V(q["x"], q["y"], q["z"]) - MID - R_ @ (H - MID)
        out.append(bird(S, x=v[0], y=v[1] - 2, z=v[2], pitch=q["pitch"] - 2, roll=.7 * q["roll"], yaw=.7 * q["yaw"], chest=q["chest"], neck=(-26 + 3 * SIN(u), 3 * SIN(u, .2), 0), arch=4., head=(8 + 3 * SIN(u, .3), 0, 4 * SIN(u, .1)), jaw=2., tail=(2, 6 * SIN(u)), stream=.5, wave=.8, kick=.4, ground=1., t=u % 1, ph=u % 1, now=u % 1, beat=(.04, .07), stand=1., wrist={k: V(*p) for k, p in q["hands"].items()}, soles={k: S["foot_" + k]["tail"] + V(p[0] * (1 if k == "l" else -1), p[1], p[2]) for k, p in q["feet"].items()}, wings=dict(f=[(0, "stalk")], b=[(0, "stalk")])))
    return out
def bow(S):
    """and there it stays, head on the ground, looking up at you"""
    return [bird(S, ground=1., **{**STAND, "y": STAND["y"] - 4 + .7 * SIN(2 * u), "pitch": 1 + .6 * SIN(2 * u), "neck": (-36 + 2 * SIN(2 * u, .1), 4 * SIN(u, .3), 0), "arch": 3., "head": (16 + 2 * SIN(2 * u, .2), 0, 8 * SIN(u, .2)), "jaw": 2 + 1.5 * SIN(2 * u, .2)}, t=0., now=5 * u, wave=.6, stand=1., wrist=dict(l=at_(1), r=at_(-1)), wings=dict(f=[(0, "stalk")], b=[(0, "stalk")])) for u in np.arange(100) / 100]
def threat(S):
    """for everybody else: up it goes before the egg, every wing out, screams, and beats twice at whoever stands there"""
    G = STAND; T = 3.4
    return clip(S, T, dict(y=[(0, G["y"]), (.35, -9), (.8, 2), (2.6, 2), (T, G["y"])], pitch=[(0, G["pitch"]), (.35, 2), (.85, 48), (1.5, 44), (1.72, 34), (2.1, 46), (2.32, 34), (2.7, 30), (T, G["pitch"])], chest=[(0, G["chest"]), (.35, (-8, 0, 0)), (.85, (12, 0, 0)), (1.72, (-9, 0, 0)), (2.1, (9, 0, 0)), (2.32, (-9, 0, 0)), (T, G["chest"])], neck=[(0, G["neck"]), (.4, (20, 0, 0)), (.9, (-30, 0, 0)), (1.5, (-32, 6, 0)), (2.4, (-30, -5, 0)), (T, G["neck"])], arch=[(0, G["arch"]), (.9, 20), (2.5, 16), (T, G["arch"])], head=[(0, G["head"]), (.9, (-14, 0, 0)), (2.5, (-14, 0, 0)), (T, G["head"])], jaw=[(0, 3), (.6, 10), (.95, 42), (2.3, 38), (2.8, 6), (T, 3)], tail=[(0, G["tail"]), (.9, (10, 0)), (T, G["tail"])], stream=[(0, G["stream"]), (T, G["stream"])], shiver=[(0, 0), (.9, .8), (2.4, .6), (2.8, 0), (T, 0)], stand=[(0, 1), (.45, 1), (.7, 0), (2.7, 0), (3.1, 1), (T, 1)], legs=[(0, 1), (T, 1)], wl=[(0, at_(1)), (T, at_(1))], wr=[(0, at_(-1)), (T, at_(-1))], beat=[(0, (0, 0)), (.7, (.2, .2)), (1.3, (1.1, 1.)), (2.4, (1.1, 1.)), (2.8, (0, 0)), (T, (0, 0))], phase=[(0, .5), (1.3, .9), (1.5, 1.), (2.1, 2.), (2.7, 3.), (T, 3.)]), [(0, "stalk"), (.45, "stalk"), (.9, "wide"), (2.6, "wide"), (3.1, "stalk"), (T, "stalk")], lag=.05, ground=1.)
def lift(S):
    """out of its heap up onto the wrists, one after the other"""
    G = STAND; return clip(S, 2.0, dict(y=[(0, FLOOR), (.5, -24), (.9, -17), (1.15, -18), (1.6, -6), (2., G["y"])], pitch=[(0, 1), (.5, 4), (.9, 13), (1.6, 23), (2., G["pitch"])], roll=[(0, 5), (.5, -7), (.95, 6), (1.5, 0), (2., 0)], chest=[(0, (0, 0, 0)), (1.3, (9, 0, 0)), (2., G["chest"])], neck=[(0, (-15, 16, 0)), (.6, (-14, 8, 0)), (1.3, (6, 0, 0)), (2., G["neck"])], arch=[(0, 0), (2., G["arch"])], head=[(0, (1, 0, 10)), (1.0, (-16, 0, -8)), (2., G["head"])], jaw=[(0, 5), (1., 12), (2., 3)], tail=[(0, (6, 26)), (2., G["tail"])], stream=[(0, 0), (2., G["stream"])], shiver=[(0, .5), (.9, .9), (2., .1)], stand=[(0, 0), (.35, 0), (.75, 1), (2., 1)], wl=[(0, at_(1, -2, 6, 8)), (.5, at_(1, -4, 8, 6)), (.8, at_(1)), (2., at_(1))], wr=[(0, at_(-1, 4, 5, 10)), (.95, at_(-1, 4, 0, 10)), (1.15, at_(-1, -2, 9, 4)), (1.4, at_(-1)), (2., at_(-1))]), [(0, "limp"), (1.1, "stalk"), (2., "stalk")], lag=.06, ground=1.)
def rise(S):
    """the light falls on it. It looks up, shakes the wet off, from the neck to the tail, looks at you once more, and opens its wings"""
    sh = [(1.05 + .1 * i, 15. * (-1) ** i * (1 - i / 8)) for i in range(7)]; G = STAND
    K = dict(y=[(0, G["y"]), (.7, -3), (1.0, -9), (1.8, -9), (2.5, -7), (3.2, -7)], pitch=[(0, G["pitch"]), (.7, 32), (1.0, 20), (1.8, 20), (2.5, 24), (3.2, 74)], roll=[(0, 0), *[(t + .04, v * .6) for t, v in sh], (1.9, 0), (3.2, 0)], chest=[(0, G["chest"]), (.7, (9, 0, 0)), (1.8, (2, 0, 0)), (3.2, (8, 0, 0))], neck=[(0, G["neck"]), (.65, (34, 0, 0)), (1.0, (10, 0, 0)), *[(t, (6, v * .5, 0)) for t, v in sh], (2.0, (-10, 0, 0)), (2.5, (-10, 0, 0)), (3.2, (20, 0, 0))], arch=[(0, 12), (3.2, 6)], head=[(0, G["head"]), (.65, (14, 0, 0)), (1.0, (-16, 0, 0)), *[(t + .02, (-14, 0, 1.9 * v)) for t, v in sh], (2.0, (-18, 0, 12)), (2.5, (-18, 0, 14)), (3.2, (4, 0, 0))], jaw=[(0, 3), (.65, 10), (1.0, 0), (2.0, 4), (3.2, 6)], tail=[(0, G["tail"]), (1.8, (10, 4)), (3.2, (0, 0))], stream=[(0, .35), (3.2, .6)], wave=[(0, .6), (1.3, 1.6), (2.0, .6), (3.2, .4)], shiver=[(0, 0), (1.0, 0), (1.15, 2.2), (1.7, 1.2), (1.9, 0), (3.2, 0)], stand=[(0, 1), (2.45, 1), (2.75, 0), (3.2, 0)], wl=[(0, at_(1)), (3.2, at_(1))], wr=[(0, at_(-1)), (3.2, at_(-1))], beat=[(0, (0, 0)), (3.2, (.08, .08))], rate=[(0, 1.), (3.2, 1.)])
    return clip(S, 3.2, K, [(0, "stalk"), (2.5, "stalk"), (3.1, "wide"), (3.2, "wide")], [(0, "stalk"), (1.0, "stalk"), (1.2, "half"), (1.8, "half"), (2.1, "stalk"), (2.5, "stalk"), (3.1, "wide"), (3.2, "wide")], lag=.06, ground=1.)
def gaze(S, a): return [bird(S, neck=(0, a * .75, 0), head=(0, a * .35, 0))] * 4
EVENTS = dict(stands=[(10, "rustle"), (26, "thud")], back=[(13, "step"), (26, "step"), (39, "step"), (51, "step")], bow=[(20, "coo")], threat=[(12, "unfold"), (17, "scream"), (31, "gust"), (43, "gust")], brood=[(40, "coo")], birth=[(5, "squelch"), (22, "squelch"), (30, "rustle"), (70, "unfold"), (73, "scream"), (116, "sniff")], takeoff=[(8, "beat"), (15, "beat"), (24, "beat"), (31, "beat"), (40, "beat"), (47, "beat")], climb=[(0, "beat"), (7, "beat")], fly=[(0, "beat"), (11, "beat")], hover=[(0, "beat"), (8, "beat")], bump=[(1, "clang")], splat=[(1, "slam"), (8, "thud"), (35, "moan")], flinch=[(1, "shriek")], recoil=[(3, "scream"), (8, "beat"), (17, "beat"), (31, "thud")], lie=[(20, "wheeze"), (80, "wheeze")], hope=[(30, "coo")], lift=[(15, "thud"), (28, "thud")], stalk=[(6, "step"), (12, "step"), (18, "step"), (23, "step")], trot=[(6, "step"), (13, "step")], run=[(0, "step"), (2, "step"), (6, "step"), (8, "step")], rise=[(8, "coo"), (21, "rustle"), (29, "rustle"), (52, "unfold")])
def all_(S):
    """name: (poses, seconds, loops, what the script knows)"""
    M = dict(idle=(hope(S), 5.0, True), fly=(fly(S), 1.3, True), glide=(glide(S), 6.0, True), hover=(hover(S), .9, True), climb=(climb(S), .8, True), dart=(dart(S), 1.0, True), brood=(brood(S), 6.0, True), stands=(stands(S), 2.4, False), back=(back(S), BACKN / FPS, True), bow=(bow(S), 5.0, True), threat=(threat(S), 3.4, False), peep=(peep(S), 6.0, True), patter=(patter(S), .45, True), soar=(soar(S), 6.0, True), beats=(beats(S), FLAP / FPS, True), stoop=(stoop(S), 2.0, True), birth=(birth(S), 7.2, False), takeoff=(takeoff(S), 2.8, False), bump=(bump(S), 1.0, False), tumble=(tumble(S), 1.0, True), splat=(splat(S), 3.0, False), lie=(lie(S), 6.0, True), flinch=(flinch(S), .7, False), recoil=(recoil(S), 2.4, False), lift=(lift(S), 2.0, False), stalk=(stalk(S), 1.2, True), trot=(trot(S), .7, True), run=(run(S), .7, True), hope=(hope(S), 5.0, True), rise=(rise(S), 3.2, False))
    return {k: (*v, dict(events=EVENTS.get(k, []))) for k, v in M.items()}
# ---- young: the same bones in other measures; `young` 1 when it hatches, 0 when it is grown (ridden() in install.py writes it into the game)
CHICK = dict(pelvis=(1.02, 1.02, .86), neck1=.9, head=(1.62, 1.66, 1.30), f_arm_l=.40, f_arm_r=.40, b_arm_l=.34, b_arm_r=.34, tail1=.42, thigh_l=1.12, thigh_r=1.12); TINY = .34          # how much larger or smaller each grows, with everything that hangs on it; how big the whole bird is then (grown: 2)
def chick_(S, u, go=0., **q):
    """on two legs, as a chick does, breast up, beak level; go: how far it steps"""
    f = lambda v: (lambda w, d: (-go * (.5 - w / .55) if d else go * (.5 - ease((w - .55) / .45)) * -1. * -1., 0. if d else 7. * math.sin(math.pi * (w - .55) / .45)))(v % 1, v % 1 < .55)
    so = {}
    for n, s_, v in (("l", 1, u), ("r", -1, u + .5)): z, y = f(v) if go else (0., 0.); so[n] = V(s_ * 9.5, 2.9 + y, 15. + z)
    return bird(S, **{**dict(y=6., z=0., pitch=36., neck=(-16, 0, 0), arch=10., head=(-22, 0, 0), jaw=3., tail=(-14, 0), stream=.5, ground=1., legs=1., soles=so, t=u % 1, now=u, wings=dict(f=[(0, "fold")], b=[(0, "fold")])), **q})
def peep(S):
    """it looks about, shakes itself, calls with its whole body"""
    out = []
    for i in range(120):
        u = i / 120; c = math.exp(-((u - .55) / .035) ** 2) + math.exp(-((u - .66) / .035) ** 2); sh = math.exp(-((u - .28) / .04) ** 2); look = 26 * (1 / (1 + math.exp(-60 * (u - .08))) - 1 / (1 + math.exp(-60 * (u - .22)))) - 30 * (1 / (1 + math.exp(-60 * (u - .76))) - 1 / (1 + math.exp(-60 * (u - .93))))
        out.append(chick_(S, 0., y=6 + .8 * SIN(4 * u) + 2.5 * c, pitch=36 + 9 * c, roll=5 * sh * SIN(24 * u), neck=(-16 + 14 * c, .5 * look, 0), head=(-22 - 8 * c, .5 * look, .4 * look), jaw=3 + 34 * c, shiver=5. * sh + 2.5 * c, wave=.8, ph=u, beat=(.5 * c, .5 * c)))
    return out
def patter(S): return [chick_(S, i / 9, 17., y=6 + 1.8 * abs(SIN(i / 9, .1)), pitch=30 + 2 * SIN(2 * i / 9), roll=6 * SIN(i / 9, .1), yaw=5 * SIN(i / 9, .3), neck=(-13 + 7 * SIN(2 * i / 9, .2), -4 * SIN(i / 9, .3), 0), head=(-20 - 6 * SIN(2 * i / 9, .2), 0, 0), wave=1.2, ph=i / 9, beat=(.18, .18), shiver=1.) for i in range(9)]
class Small:
    """a pose drawn in these measures, for pictures only"""
    def __init__(s, P, young): s.P, s.k = P, {b: 1 + young * (np.array(v) * np.ones(3) - 1) for b, v in CHICK.items()}
    def bones(s):
        S, B, M = s.P.S, s.P.bones(), {}
        for b in S.names():
            par = S[b]["par"]; R, t = B[b]
            if par is None: M[b] = (R, t); continue
            Rp, tp = B[par]; Rl, tl = Rp.T @ R, Rp.T @ (t - tp); c = S[b]["head"]; k = s.k.get(b, np.ones(3)); A = Rl * k; tl = tl + Rl @ c - A @ c; Ap, ap = M[par]; M[b] = (Ap @ A, Ap @ tl + ap)
        return M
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
    for k in [a for a in sys.argv[1:] if a != "big"]:
        if ":" in k: k, ts = k.split(":"); F = M[k][0]; I = [min(len(F) - 1, round(float(t) * FPS)) for t in ts.split(",")]
        else: F = M[k][0]; I = np.linspace(0, len(F) - 1, 12).round().astype(int)
        sheet(S, B, [F[i] for i in I], f"/tmp/bird_{k}.png", ((138, 10),), 1.25, 420, 380, at=(0, 70, 0), cols=6)
    if "big" in sys.argv: sheet(S, B, [M["birth"][0][50], M["birth"][0][74], M["birth"][0][79], M["birth"][0][86]], "/tmp/bird_veil.png", ((180, 6), (138, 14), (90, 4), (0, 10)), 2.6, 480, 420, at=(0, 52, 0), cols=4); sheet(S, B, [M["stalk"][0][4], M["stalk"][0][17]], "/tmp/bird_st.png", ((180, 6), (138, 14), (90, 4), (30, 14)), 2.2, 480, 420, at=(0, 50, 20), cols=4); sys.exit()
    low = {k: round(min(min(float((R @ (q.o + q.eu * a + q.ev * b) + t)[1]) for q in B.quads[::3] for R, t in [bn[q.bone]] for a in (0, 1) for b in (0, 1)) for f in F[::12] for bn in [f.bones()]), 1) for k, (F, *_r) in M.items() if k in ("lie", "hope", "lift", "rise", "splat", "recoil")}; print("lowest", low)
