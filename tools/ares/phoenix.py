"""THE BLACK PHOENIX, all it does (his order, 2027-01-01, 20:04 and 21:00): it comes out of the back of the Forgotten Abomination shut in its own wings, spreads them, roars, flies, finds the shaft closed, falls, lies there, is let go.
Body: species.py. It has the skull, the trunk and the measures of Ares in the same drawing, so drawn at his scale (2) it is exactly as big as he; the newborn is the same bird at half of it (YOUNG in install.py).
    python3 phoenix.py look [names]      contact sheets to /tmp/bird_<name>.png
Wings: a posture says for every piece of a wing where it points and where its upper side looks (left wing, seen from the chest; front -z); between postures every piece turns the short way, the far pieces later than the near ones."""
import sys, math
import species
from species import *
from ik import frame, between, periodic, through, unit
FPS = 20; SEG = ("arm", "fore", "hand", "tip"); M_ = np.diag((-1., 1, 1))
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
    # the same, its ends standing up: a bud about to open
    "bud": dict(f=P_((way(46, -58), (.85, .0, .5)), (way(4, -48), (.66, -.72, 0)), (way(8, 2), (.52, -.85, 0)), (way(9, 8), (.42, -.90, 0)), .15, .4), b=P_((way(66, -8), (.75, .55, .3)), (way(14, -26), (.97, .05, 0)), (way(9, 4), (.97, .1, 0)), (way(8, 2), (.95, .2, 0)), .2, .4)),
    # held high and wide: the roar
    "wide": dict(f=P_((way(70, 22), (-.2, .9, .35)), (way(72, 34), (-.45, .85, .25)), (way(88, 30), (-.4, .88, .2)), (way(108, 20), (-.3, .93, .1)), 0., 0.), b=P_((way(95, 20), (-.3, .9, .2)), (way(92, 22), (-.3, .93, .1)), (way(108, 12), (-.2, .97, 0)), (way(124, 2), (0, 1, 0)), 0., 0.)),
    # half in, for the way up of a strong beat
    "half": dict(f=P_((way(95, 25), (-.1, 1, 0)), (way(62, 20), (0, 1, 0)), (way(140, 5), (.1, 1, 0)), (way(152, -6), (.15, 1, 0)), .6, .5), b=P_((way(105, 28), (0, 1, 0)), (way(70, 18), (0, 1, 0)), (way(145, 4), (.1, 1, 0)), (way(156, -6), (.1, 1, 0)), .6, .5)),
    # shut to shoot through a hole: all straight back
    "dart": dict(f=P_((way(145, 4), (.25, .97, 0)), (way(36, -4), (.25, .97, 0)), (way(172, -2), (.25, .97, 0)), (way(177, -2), (.25, .97, 0)), 1.1, 1.), b=P_((way(145, 10), (.2, .97, 0)), (way(50, 2), (.2, .97, 0)), (way(174, 0), (.2, .97, 0)), (way(178, 0), (.2, .97, 0)), 1.1, 1.)),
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
def bird(S, y=0., z=0., x=0., pitch=0., roll=0., yaw=0., chest=(0, 0, 0), neck=(0, 0, 0), arch=0., head=(0, 0, 0), jaw=0., tail=(0, 0), curl=0., wave=0., t=0., wings=None, beat=(0., 0.), ph=0., shiver=0., lag=.16, now=0., tongue=0.):
    """neck: shared by its three bones; arch: an S in it (up at the root, down at the skull). tail (up, side); curl: how far it is rolled up, 0 as drawn. wings {f, b: keys}, beat (front, back) as a share of a full beat at phase ph"""
    rests(S); P = Pose(S); P.root("root", np.eye(3), V(0, 0, 0)); P.root("pelvis", ry(yaw) @ rx(pitch) @ rz(roll), S["pelvis"]["head"] + V(x, y, z)); c = V(*chest) / 2
    for b in ("belly", "chest"): P.turn(b, ry(c[1]) @ rx(c[0]) @ rz(c[2]))
    k = V(*neck) / 3
    for i, a in enumerate((1., .1, -1.1)): P.turn(f"neck{i+1}", ry(k[1]) @ rx(k[0] + arch * a) @ rz(k[2]))
    P.turn("head", ry(head[1]) @ rx(head[0]) @ rz(head[2])); P.turn("jaw", rx(-jaw) if False else rx(jaw * -1.)); [P.turn(f"tongue{i+1}") for i in range(NT)]
    for i in range(24): w = 2 * math.pi * t - i * .34; P.turn(f"tail{i+1}", ry(tail[1] / 24 + wave * (.5 + .07 * i) * math.sin(w)) @ rx(tail[0] / 24 + curl * (6 + .9 * i) + wave * (.4 + .05 * i) * math.sin(w + 1.1)))
    for w in "fb":
        keys = (wings or {}).get(w) or [(0, "out")]; A = beat[0 if w == "f" else 1]; p0 = ph - (0 if w == "f" else .33)
        Rs, cl, se = [], 0, 0
        for i, q in enumerate(SEG):
            a, b, u = along_(keys, now - lag * i * (1.25 if w == "b" else 1.)); pa, pb = posture(a)[w], posture(b)[w]; Rs.append(between(pa["R"][i], pb["R"][i], u))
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
if __name__ == "__main__":
    import pickle, os, hashlib
    k_ = "/tmp/bird_" + hashlib.md5(open(species.__file__, "rb").read()).hexdigest()[:8] + ".pkl"
    if os.path.exists(k_): S, B = pickle.load(open(k_, "rb"))
    else:
        S, B = living(); B.paint(); print(len(B.quads), "faces", len(S.names()), "bones")
        for q in B.quads: q.f = q.src = None
        from types import SimpleNamespace as NS; B = NS(quads=B.quads); pickle.dump((S, B), open(k_, "wb"))
    w = lambda n: dict(f=[(0, n)], b=[(0, n)])
    sheet(S, B, [bird(S, y=-10, pitch=84, neck=(26, 0, 0), head=(-30, 0, 0), wings=w("wrap"), curl=.6), bird(S, y=-10, pitch=80, neck=(26, 0, 0), head=(-20, 0, 0), wings=w("bud"), curl=.5)], "/tmp/bird_1.png", ((180, 6), (138, 14), (90, 4), (0, 10)), 1.9, 420, 560, at=(0, 120, 0), cols=4)
    sheet(S, B, [bird(S, y=-22, pitch=8, neck=(20, 0, 0), head=(-15, 0, 0), wings=w("fold")), bird(S, pitch=60, neck=(-20, 0, 0), wings=w("dart"))], "/tmp/bird_2.png", ((180, 8), (138, 30), (90, 4), (0, 60)), 1.7, at=(0, 40, 30), cols=4)
