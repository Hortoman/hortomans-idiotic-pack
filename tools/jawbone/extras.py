"""What his next round asked for (2027-01-01): "Make piggyback as just a composite of the two earlier versions. The heap as another version just a way to spawn ... Add one that is just a head on some legs and it skids around without actually doing anything but its fast as fuckkk and has a cartoony animation where his nonexistent eyes appear and bulge out of his head when caught unaware".
    heap, assemble      for every kind with a body: a pile of bones, and how it puts itself together (lay, pile)
    perch, perch_hit    only the legless: on the shoulders of another
    legs                a fifth kind: build_legs, leg_moves
    python3 extras.py look        /tmp/extras.png"""
import math, sys
import numpy as np
import jawbone as J, jawmoves as M                                                      # first: it knows the way to tools/ik
from ik import Pose, Gait, Limb, Skeleton, between, frame, through, rx, ry, rz, V, unit
from jawbone import *
from jawmoves import hold, open_, S1, sm_, FPS
ASSEMBLE, PERCH_HIT, NOD = 28, 30, 26
# ---- a pile of bones
LIE = dict(pelvis=((-8, 4.0, 8), (.35, .25, 1), (0, 1, 0)), spine=((3, 2.2, 11), (1, .05, .5), (0, 1, 0)), chest=((3.5, 5.4, 7.5), (-.35, .10, -1), (.1, 1, 0)), neck=((9, 1.6, -7), (.8, 0, -.5), (0, 1, 0)), collarR=((1.5, 2.0, -9), (1, .06, .25), (0, 0, -1)), collarL=((-10, 2.2, -4), (-.5, .08, 1), (0, 0, -1)), armR=((13, 1.6, 9), (-.25, .02, -1), (1, 0, 0)), foreR=((-3, 1.3, -10), (-1, .03, -.35), (0, 0, 1)), handR=((10.5, 2.3, -12), (.5, -.1, -1), (-.4, -1, 0)),
    armL=((-13, 1.5, 13), (.9, .02, .35), (0, 0, 1)), foreL=((6, 1.3, 15), (-1, .04, .1), (0, 0, 1)), handL=((-13, 1.6, -9), (-.3, -.05, -1), (.2, -1, 0)), thighR=((-3, 2.0, 15), (1, .03, -.25), (0, 1, 0)), shinR=((11, 1.8, 4), (.35, .03, -1), (0, 1, 0)), footR=((-13, 1.8, 3), (-.7, .1, -1), (0, 1, 0)), thighL=((-12, 1.9, -5), (.55, .04, 1), (0, 1, 0)), shinL=((-9, 3.4, -11), (1, -.05, .2), (0, 1, 0)), footL=((6, 1.8, -13), (.8, .1, -1), (0, 1, 0)))
ORDER = ("footR", "footL", "shinL", "shinR", "thighR", "thighL", "pelvis", "spine", "chest", "collarR", "collarL", "armR", "armL", "foreR", "foreL", "handR", "handL", "neck", "head", "jaw")
def lay(P, n, at, d, front): S = P.S; P.H[n] = V(*at); P.R[n] = frame(V(*d), V(*front)) @ S[n]["F"].T
def rest_of(P, done):
    for n in P.S.names():
        if n not in done: P.R.pop(n, None); P.H.pop(n, None)
    for n in P.S.names(): P.need(n)
    return P
def fingers(P, goal, u):
    """what hangs on the hands closes as it does in the goal, or the fingers would snap shut when the clip is over"""
    for n in P.S.names():
        if n[:-1] in ("claw", "tip"): q = P.S[n]["par"]; P.turn(n, between(np.eye(3), goal.R[q].T @ goal.R[n], u))
    return P
def heap(S, tw=0.):
    """every bone by itself on the ground, the skull on top of it all and looking your way, if it could look"""
    P = Pose(S); done = []
    for n, (at, d, f) in LIE.items():
        if n in S.b: lay(P, n, at, d, f); done.append(n)
    P.H["head"], P.R["head"] = V(-1.5, 11.6, 1.5), ry(-16 + 9 * tw) @ rx(-9) @ rz(11 + 5 * tw); P.H["jaw"], P.R["jaw"] = V(4.5, 2.6, -12.5), ry(38) @ rx(4) @ rz(6)
    return rest_of(P, done + ["head", "jaw"])
def pile(S, goal):
    """from the pile to `goal`, from the feet up, each bone in a hop of its own; the jaw snaps in last"""
    a = heap(S); names = [n for n in ORDER if n in S.b]; out = []
    for t in range(ASSEMBLE + 1):
        P = Pose(S)
        for i, n in enumerate(names):
            s = 15.5 * i / (len(names) - 1); u = sm_(t, s, s + 11.5); rattle = (1 - sm_(t, 1, 6)) * .5 * math.sin(t * 2.3 + i); P.H[n] = a.H[n] * (1 - u) + goal.H[n] * u + V(0, rattle + (5 + 4 * (i % 3)) * math.sin(math.pi * u) ** 1.2, 0); P.R[n] = between(a.R[n], goal.R[n], u) @ rz(25 * math.sin(math.pi * u) * (-1) ** i)
        out.append(fingers(rest_of(P, names), goal, sm_(t, 15, ASSEMBLE)))
    return out, ASSEMBLE / FPS, False
def piles(S, goal): n = 120; return dict(heap=([heap(S, math.exp(-abs(i - 90) / 1.6) * (-1) ** i) for i in range(n)], n / FPS, True), assemble=pile(S, goal))
# ---- on somebody's shoulders
def perched(S):
    import cousinmoves as N
    sit = dict(px=0., pz=1.5, ph=5.2, sh=24.0, arch=6., st=(104., 104.), bow=J.BOW + 2, head=(0, 0, 6), wl=(-4.5, 9.0, -11.5), L=open_((.35, -.75, -.6), (.3, -.5, .8)), flat=.3, poll=(-1.5, .1, .1), wr=(13.5, 15.5, 1.), R=hold((.25, -.92, .15), (0, -.2, -.97)), polr=(1.4, -.1, .6), jaw=7)
    def idle(i): u = i / 60; return N.low(S, **{**sit, "roll": 4 * S1(u), "yaw": 5 * S1(u, .3), "px": .5 * S1(u), "head": (0, 0, 6 - 5 * S1(u, .1)), "jaw": 8 + 5 * max(0, S1(2 * u)), "wr": (13.5 + .6 * S1(u, .2), 15.5 + .5 * S1(2 * u), 1 + 1.2 * S1(u, .4))})
    hit = N.lkeys(S, {0: sit, 6: {**sit, "wr": (11, 45, 5), "R": hold((.2, .55, .8), (0, .8, -.55)), "sh": 24.6, "arch": 14, "jaw": 24, "head": (4, 0, 16)}, 9: {**sit, "wr": (7, 26, -25), "R": hold((-.05, -.15, -1), (0, -1, .15)), "sh": 20, "arch": 0, "jaw": 30, "roll": -7}, 11: {**sit, "wr": (5, 12, -22), "R": hold((-.05, -.7, -.7), (0, -.7, .7)), "sh": 18.5, "arch": -4, "jaw": 20, "roll": -9}, 17: {**sit, "wr": (7, 11, -19), "R": hold((0, -.8, -.6), (0, -.6, .8)), "sh": 19, "arch": -2}, PERCH_HIT: sit}, PERCH_HIT + 1)
    return dict(perch=([idle(i) for i in range(60)], 3., True), perch_hit=(hit, PERCH_HIT / FPS, False))
def add(S, m, kind):
    """the clips of this file for a kind that is there already"""
    m.update(piles(S, m["idle"][0][0]))
    if kind == "legless": m.update(perched(S))
# ---- a head on some legs
HL, TOP = .74, V(0, 40.5, 2.6)
def toon(B, bone, s):
    """the eye he does not have: a white ball on a red string, for when he is frightened"""
    o = HEAD + EYE * V(s, 1, 1); c = o + V(s * .5, .2, -5.2); r_ = 3.0
    def f(q):
        n = (q.P - c) / r_; w = np.hypot(n[..., 0] + s * .06, n[..., 1]); col = ramp(hx("b9a27c", "e8dcbf", "fbf6e6", "ffffff"), .55 + .45 * n[..., 1] + .2 * (-n[..., 2])); v = sm(vein(q.P, 1.7, 611), .035, .006) * sm(w, .45, .9); col = mix(col, (190, 34, 24), v * .8); p = (w < .17) & (n[..., 2] < 0); col[p] = (10, 5, 4); g = (np.hypot(n[..., 0] - .07, n[..., 1] - .08) < .055) & (n[..., 2] < 0); col[g] = (255, 255, 255); return col
    A, E_ = np.linspace(0, 2 * np.pi, 9), np.linspace(-np.pi / 2, np.pi / 2, 6); pt = lambda a, e: c + r_ * V(math.cos(e) * math.sin(a), math.sin(e), -math.cos(e) * math.cos(a))
    for i in range(8):
        for j in range(5):
            K = [pt(A[i], E_[j]), pt(A[i + 1], E_[j]), pt(A[i + 1], E_[j + 1]), pt(A[i], E_[j + 1])]; K = [k + V(1e-4 * m, 0, 1e-4 * m) for m, k in enumerate(K)]; B.face(bone, K, c, mat(f, 5.0, True), lambda u, v: NS(N=np.broadcast_to(V(0, 0, -1), u.shape + (3,)).copy(), s=v, v=v, u=u, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False), 5.0, grow=.05)
    B.loft(bone, [o + V(0, 0, 1), o * .5 + c * .5 + V(0, -.3, 0), c + V(0, 0, r_ * .8)], [.9, .7, 1.1], mat(lambda q: ramp(hx("3a0806", "8a1c12", "c8402c"), .5 + .8 * (fb(q.P, .8, 613, 2) - .5)), 5, True), sides=5, solid=False)
def build_legs():
    keep = J.eyeball, J.HK; J.eyeball = toon; J.HK = HL
    try:
        S = skeleton(); B = Body((-18, 30, -30), (18, 84, 16), .55); G = Body((-12, -3, -12), (12, 46, 8), .55); head(B); body(Body(), G)
        d = TOP - S["head"]["head"]
        for s in (1, -1):                                                      # what holds the skull on the legs: strings of meat from its floor to the two hips
            for a, to in (((1.0, 1.2, -1.2), (.2, .6, -1.0)), ((2.0, 1.4, 1.6), (.9, .2, .6)), ((.6, 1.0, 3.2), (-.8, -.4, 1.2))): a = S["head"]["head"] + V(s * a[0], a[1], a[2] - 2.0); b_ = S["thigh" + ("R" if s > 0 else "L")]["head"] - d + V(s * to[0], to[1], to[2]); B.loft("head", [a, (a + b_) / 2 + V(s * .3, 0, .2), b_], [1.5, .8, 1.0], J.sinew_(), sides=4, solid=False)
        B.prune(); G.prune(); B.paint(); G.paint(); J.shrink(S, B)
    finally: J.eyeball, J.HK = keep
    d = TOP - S["head"]["head"]; T = Skeleton(); T.b["pelvis"] = {**S["pelvis"], "head": V(0, 37, 1), "tail": V(0, 40, 1)}
    for q in B.quads: q.o = q.o + d
    for n in ("head", "jaw", "eyeR", "eyeL"): T.b[n] = {**S[n], "par": "pelvis" if n == "head" else S[n]["par"], "head": S[n]["head"] + d, "tail": S[n]["tail"] + d}
    for n in J.LEGS: T.b[n] = S[n]
    B.quads += G.quads
    for q in B.quads:
        if q.bone not in ("eyeR", "eyeL"): q.tex = np.clip(q.tex * np.array((1.03, .99, .93), np.float32), 0, 255).astype(np.float32)          # clipped: what is over white comes out green in the file
    k = [q for q in B.quads if q.two or q.tex.size]; n = len(B.quads); P = Pose(T); P.root("pelvis", np.eye(3), T["pelvis"]["head"]); Q = lpose(T, jaw=45, head=(0, 30, 0), fr=(4, 8, -14), fl=(-4, 12, 12)); c = J.seen(B.quads, [P.bones(), Q.bones()], [(y, p) for y in range(0, 360, 45) for p in (-25, 15, 55)], 11., 900); B.quads = [q for q, x in zip(B.quads, c) if x > (1 if q.bone in ("jaw", "eyeR", "eyeL") else 6)]; print("legs never seen", n - len(B.quads)); return T, B
def lpose(S, y=0., z=0., x=0., tip=(0, 0, 0), head=(0, 0, 0), jaw=4., fr=(4.2, 3, 0), fl=(-4.2, 3, 0), tr=0., tl=0., yr=-10., yl=10., out=.12, grip=0., pole=None):
    """y, z, x: the hips moved; tip: the hips leaned (skull with them); head: on top of that, world turn of the skull; fr, fl ankles; out: knees apart"""
    P = Pose(S); e = lambda a: ry(a[1]) @ rx(a[0]) @ rz(a[2]); P.root("pelvis", e(tip), S["pelvis"]["head"] + V(x, y, z)); P.turn("head", e(head)); P.turn("jaw", rx(-jaw)); [P.turn(n) for n in ("eyeR", "eyeL")]
    for n, f, u, w, s in (("R", fr, tr, yr, 1), ("L", fl, tl, yl, -1)): f = f if grip > .3 else (f[0], max(f[1], 3 + 4.8 * math.sin(math.radians(max(0, u)))), f[2]); P.limb(("thigh" + n, "shin" + n), V(*f), V(s * out, 0, -1) if pole is None else V(s * pole[0], pole[1], pole[2])); g = ry(w) @ rx(-u); P.world("foot" + n, between(g, P.R["head"] @ hold((-s * .10, 1, .12), (-s, -.10, 0)), grip) if grip > .001 else g)          # grip: the foot is a hand, its sole on the cheek
    return P
BOO, SKID = 58, 16
def leg_moves(S):
    def loop(n, f): return [f(i / n, i) for i in range(n)], n / FPS, True
    whirl = lambda u, r, c=(0, 0), s=1: (lambda a: (s * 4.4, 3 + c[1] + r * .62 * max(0., math.sin(a) + .35), c[0] + r * math.cos(a)))(2 * math.pi * u)
    def idle(u, i): t = i / FPS; look_ = 34 * (sm_(t, .5, .6) - sm_(t, 1.1, 1.2)) - 40 * (sm_(t, 1.7, 1.8) - sm_(t, 2.5, 2.6)); tap = max(0, math.sin(2 * math.pi * t * 4)) * (sm_(t, 2.8, 2.9) - sm_(t, 3.7, 3.8)); return lpose(S, y=-3.5 + .6 * S1(2 * u), x=.7 * S1(u), tip=(-3, 0, 2.5 * S1(u)), head=(4 * abs(look_) / 40, look_, 9 * look_ / 40), jaw=4 + 3 * S1(4 * u), fr=(4.6, 3 + 1.2 * tap, -1), tr=-14 * tap, fl=(-4.6, 3, 2))
    G = Gait(26, R=Limb((3.4, 3, 0), 0., .56, 7.3, 7), L=Limb((-3.4, 3, 0), .5, .56, 7.3, 7))
    def walk(u, i): a, b = G.foot("R", u), G.foot("L", u); k = lambda f: 34 * max(0., f[2] - .7) / .3 if f[1] else 34 * (1 - f[2]) ** 2; return lpose(S, y=-3.0 + 1.2 * S1(2 * u, .1), tip=(-6, 4 * S1(u), 4 * S1(u, .1)), head=(3 * S1(2 * u, .4), 0, -3 * S1(u)), jaw=6 + 5 * S1(2 * u), fr=tuple(a[0]), fl=tuple(b[0]), tr=k(a), tl=k(b))
    def run(u, i): return lpose(S, y=-9 + 1.0 * S1(2 * u), z=-5, tip=(-27, 0, 3 * S1(u)), head=(14 + 3 * S1(2 * u, .3), 0, 0), jaw=17 + 7 * S1(2 * u), fr=whirl(u, 17, (-3, 0)), fl=whirl(u + .5, 17, (-3, 0), -1), tr=40, tl=40)
    def skid(t): a = sm_(t, 0, 3); b = sm_(t, 11, SKID); k = a * (1 - b); j = .5 * math.sin(t * 2.6) * k; return lpose(S, y=-3 - 11 * k + j, z=10 * k, tip=(26 * k, 6 * k, 0), head=(-12 * k, 0, 5 * math.sin(t * 1.9) * k), jaw=5 + 20 * k, fr=(4.8, 3, -17 * k), fl=(-4.8, 3, -13 * k + 1), tr=-20 * k, tl=-16 * k)
    def sleep(u, i): b = S1(u); return lpose(S, y=-25.5 + .7 * b, z=3, tip=(-3 + 2 * b, 0, 0), head=(-5 + 3 * b, 10, 16), jaw=5 + 11 * max(0, b) ** 1.5, fr=(8.0, 3, -7), fl=(-8.0, 3, -7), yr=-28, yl=28, out=1.0)
    def boo(t):
        """stiff; up in the air, and there both feet fly to its head like two hands; it comes down on its jaw and sits there, rocking, holding its face; lets go; the legs run before it does"""
        up = sm_(t, 2, 5) * (1 - sm_(t, 10, 14)); g = sm_(t, 4, 7) * (1 - sm_(t, 37, 41)); sit = sm_(t, 10, 14) * (1 - sm_(t, 37, 42)); hitg = math.exp(-((t - 14.5) / 1.3) ** 2) if t > 12 else 0; go = sm_(t, 42, 45); u = t / 5.; rock = math.sin(2 * math.pi * (t - 14) / 9.) * sit * sm_(t, 15, 18); shake = math.sin(t * 2.9) * g * .6
        y = -2 + 15 * up - 27.0 * sit - 2.0 * hitg - 5 * go; tip = (7 * up + 5 * sit - 16 * go, 0, 11 * rock + 2.5 * shake); head = (6 * up + 4 * sit + 6 * go, 0, 3 * rock + 3 * shake); x = 1.6 * rock + .5 * shake
        P = lpose(S, y=y, x=x, tip=tip, head=head); legs_ = (whirl(u, 15, (-2, 2)), whirl(u + .5, 15, (-2, 2), -1)); gnd = ((5, 3, 0), (-5, 3, 1)); f = []
        for i, s in enumerate((1, -1)): cheek = P.at("head", S["head"]["head"] + V(s * 8.6, 2.2, -2.6)); a, l = V(*gnd[i]), V(*legs_[i]); f.append(tuple((a * (1 - go) + l * go) * (1 - g) + cheek * g))
        return lpose(S, y=y, x=x, tip=tip, head=head, jaw=4 + 44 * up + 20 * sit + 5 * abs(shake) * 3 + 16 * go, fr=f[0], fl=f[1], tr=30 * go + 18 * g * (1 - sit), tl=30 * go + 18 * g * (1 - sit), grip=g, pole=None if g < .02 else (.12 + 1.5 * g, .9 * g, -1 + .55 * g))
    def nod(t):
        """it falls asleep standing: sinks, catches itself, sinks for good, the feet slip apart"""
        d = .30 * sm_(t, 0, 7) - .22 * sm_(t, 8, 11) + .92 * sm_(t, 13, 23); f = sm_(t, 13, 24); b = sleep(0, 0); k = lambda a, c: a * (1 - d) + c * d; m = lambda a, c: tuple(V(*a) * (1 - f) + V(*c) * f)
        return lpose(S, y=k(-3.5, -25.5), z=3 * f, tip=(-3 - 1.0 * math.sin(math.pi * d), 0, 0), head=(-5 * d, 10 * d, 16 * d), jaw=k(4, 5), fr=m((4.6, 3, -1), (8, 3, -7)), fl=m((-4.6, 3, 2), (-8, 3, -7)), yr=-10 - 18 * f, yl=10 + 18 * f, out=.12 + .88 * d)
    nods = [nod(t) for t in range(NOD + 1)]
    return dict(nod=(nods, NOD / FPS, False), wake=([nods[max(0, NOD - 2 * t)] for t in range(NOD // 2 + 1)], NOD / 2 / FPS, False), idle=loop(84, idle), walk=loop(14, walk), run=loop(6, run), sleep=loop(80, sleep), skid=([skid(t) for t in range(SKID + 1)], SKID / FPS, False), boo=([boo(t) for t in range(BOO + 1)], BOO / FPS, False))
def toon_scale(out):
    """the eyes are there, but of no size; in `boo` they are. And the skull stretches and squashes: the game can do that to a bone, our poses cannot"""
    import json
    f = out / "legs.animation.json"; d = json.loads(f.read_text()); s = lambda t, *v: (f"{t / FPS:.4f}", list(v) if len(v) > 1 else [v[0]] * 3)
    for k, a in d["animations"].items():
        for e in ("eyeR", "eyeL"): a["bones"].setdefault(e, {})["scale"] = dict([s(0, 0), s(2, 0), s(4, 2.1), s(6, 1.35), s(8, 1.75), s(10, 1.45), s(13, 1.7), s(15, 1.1), s(17, 1.9), s(20, 1.45), s(24, 1.7), s(28, 1.45), s(32, 1.7), s(36, 1.5), s(40, 1.3), s(46, 1.25), s(50, 0), s(BOO, 0)]) if k.endswith(".boo") else [0, 0, 0]
        if k.endswith(".boo"): a["bones"]["head"]["scale"] = dict([s(0, 1, 1, 1), s(2, 1.12, .86, 1.12), s(5, .82, 1.32, .86), s(8, 1.08, .95, 1.06), s(10, 1, 1, 1), s(13, .95, 1.08, .95), s(15, 1.28, .70, 1.22), s(18, .94, 1.1, .94), s(21, 1, 1, 1), s(39, 1, 1, 1), s(42, .94, 1.1, .94), s(45, 1, 1, 1)])
    f.write_text(json.dumps(d, separators=(",", ":")))
if __name__ == "__main__":
    from PIL import Image
    from mesh import scene
    import bedrock
    S, B = build_legs(); m = leg_moves(S); print("faces", len(B.quads), "bones", len(S.names()), "missed", {k: round(max(max(p.miss.values(), default=0) for p in v[0]), 1) for k, v in m.items()})
    if sys.argv[1] == "write": out = J.HERE / "out" / "legs"; print(bedrock.write(out, "legs", S, B, m), bedrock.check(out, "legs", S, B, m)); toon_scale(out)
    else:
        fl = lambda x, z: np.stack([86 + 8 * ((np.floor(x / 16) + np.floor(z / 16)) % 2)] * 3, -1); O = []
        for k, i, y in (("idle", 0, 205), ("idle", 15, 205), ("walk", 3, 235), ("run", 1, 245), ("run", 4, 215), ("skid", 6, 245), ("sleep", 20, 205), ("boo", 5, 205), ("boo", 8, 205), ("boo", 15, 205), ("boo", 21, 180), ("boo", 48, 235)):
            T = m[k][0][i].bones(); q = B.quads if k == "boo" and 3 < i < 50 else [q for q in B.quads if q.bone not in ("eyeR", "eyeL")]; O.append(scene(q, T, y, 7, 6.0, 340, 440, (0, 28, -3), fl, 2, (96, 98, 98), fog=(80, 60)))
        Image.fromarray(np.concatenate([np.concatenate(O[:6], 1), np.concatenate(O[6:], 1)], 0)).save("/tmp/extras.png")
