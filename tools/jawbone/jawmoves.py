"""How he moves (second round, 2027-01-01, his words: "he doesnt feel pain nor the need to raise his guard. Make him drag his weapon around and attack out of instinct").
He is dead weight that something pulls along. Rules: nothing breathes; no guard, no flinch, no wind-up a man would think of; the jaw hangs from a dead arm and its end lies ON THE GROUND behind him whenever he does not strike (`scrape` works out the turn); the skull alone is steady, on you. Long stillness, then a jerk.
Two blows: light (he falls at you and the jaw comes round after him, hit in tick 10) and heavy (torn up from the ground over his back, where it WAITS, then his whole body goes down with it, hit in tick 7 of the second clip).
Poses in the world of the drawing; limbs by ik.py."""
import math
import numpy as np
from ik import Pose, Gait, Limb, frame, between, through, rx, ry, rz, V, unit
import jawbone as J
FPS = 20; SCALE = .54; W0 = frame(V(0, 0, -1), V(0, -1, 0)); H0 = frame(V(0, -1, 0), V(1, 0, 0)); S1 = lambda u, f=0.: math.sin(2 * math.pi * (u + f))
hold = lambda d, t: frame(V(*d), V(*t)) @ W0.T                                       # the right hand: where the jaw points, where its teeth look
open_ = lambda d, t: frame(V(*d), V(*t)) @ H0.T                                      # the left hand: where the fingers point, where the palm looks
PTS = np.array([(0, -12.6, -16.5), (0, -11.4, -20.2), (0, 2.6, -16.), (0, -3.0, -14.5), (0, 2.4, -18.)]) + V(0, 0, 0)                       # what of the jaw can touch the ground, from the fist
def trail(out, a): a = math.radians(a); d = V(math.sin(math.radians(out)) * math.cos(a), -math.sin(a), math.cos(math.radians(out)) * math.cos(a)); t = V(0, -1., 0) - d * (-d[1]); return hold(d, unit(t))
KIND = "jaw"                                                                            # "spear", "arm": cousins.py sets it, with PTS
def scrape(w, out, lift=0.):
    """the turn in which the end of the jaw just lies on the ground behind him. out: degrees to his right; lift: it hops"""
    if KIND == "arm": return trail(out, 38)                                              # his own arm: its elbow bends, the rest lies down by itself (Strands)
    f = lambda a: (V(*w)[1] + (trail(out, a) @ ((J.PALM + V(0, -.6, 0) - J.WRI)[:, None] + PTS.T))[1].min()); lo, hi = -85., 80.
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) > lift else (lo, m)
    return trail(out, lo)
LIMPR = hold((.1, -.15, -1), (0, -1, .15))
LIMP = open_((-.05, -1, -.12), (1, 0, -.1))
#   hanging: pelvis low, trunk fallen forward and pulled down to the side of the jaw, the left arm a rope
REST = dict(hip=(.8, -2.6, 0), hipr=(-5, -8, -3), trunk=(-17, -14, -9), head=(0, 0, 7), bow=J.BOW, jaw=7., wr=(14.0, 21.5, 3.0), wl=(-9.5, 25.5, -10.5), R=scrape((14.0, 21.5, 3.0), 14), L=LIMP, fl=(-4.4, 3, -3.5), fr=(5.0, 3, 2.5), tl=0., tr=0., yl=12., yr=-22., knee=(0., 0., -1.), out=(1.5, -.15, .55), flat=0., point=0.)          # out: where the elbows go, away from the ribs (his word); flat: the left hand laid open
def sweep(sh, w, r, much, az, jaw, y, ground):
    """the right arm flung round, long and nearly straight, with the jaw trailing after it. az: where the arm points, jaw: where the jaw points (0 ahead, 90 to his right, 180 behind); y: height of the wrist; ground: how much the jaw lies on the floor; much: how much of all this, against the pose underneath"""
    dy = max(y, sh[1] - 25.2) - sh[1]; h = math.sqrt(max(9., 25.6 ** 2 - dy * dy)); a, j = math.radians(az), math.radians(jaw); arm = V(math.sin(a), 0, -math.cos(a)); v = sh + arm * h + V(0, dy, 0); d = unit(V(math.sin(j), -.10, -math.cos(j))); left = V(-math.cos(j), 0, -math.sin(j)); t = left * .55 + unit(v - sh) * .9; t = unit(t - d * (t @ d))
    R = hold(d, t); R = between(R, scrape(v, 180 - jaw), ground) if ground > .01 else R; return w + (v - w) * much, between(r, R, much), unit(V(.55 * math.cos(a) + .2, -.9, .55 * math.sin(a) + .2))
def pose(S, **k):
    """knee: where the knees go. hip: moved from rest; hipr, trunk: nose up, to his left, tilted to his left; head in the world; wr, wl: wrists; fl, fr: ankles; tl, tr heels up; yl, yr: toes turned. slack: the left arm hangs from wherever its shoulder is"""
    k = {**REST, **k}; P = Pose(S); e = lambda a: ry(a[1]) @ rx(a[0]) @ rz(a[2]); P.root("pelvis", e(k["hipr"]), S["pelvis"]["head"] + V(*k["hip"])); t = e(k["trunk"]); T = e(tuple(a + b for a, b in zip(k["hipr"], k["trunk"])))
    P.world("spine", between(P.R["pelvis"], T, .45)); P.world("chest", T); h = k["head"]; P.blend(("neck", "head"), ry(h[1]) @ rx(h[0] - k["bow"]) @ rz(h[2])); P.turn("jaw", rx(-k["jaw"])); [P.turn(x) for x in ("eyeL", "eyeR")]
    if KIND == "arm": P.turn("collarL")
    for n in "RL" if KIND != "arm" else "R":
        P.turn("collar" + n, rz(-6) if n == "R" else np.eye(3)); s = 1 if n == "R" else -1; w = V(*(k["wr"] if n == "R" else k["wl"])); r = k["R"] if n == "R" else k["L"]
        if n == "L" and k.get("slack") is not None: a = k["slack"]; w = P.seat("armL") + 26.0 * unit(V(-.10 + a[0], -1, a[1]))
        po = V(s * k["out"][0], k["out"][1], k["out"][2])
        if n == "L" and k.get("slack") is not None: po = V(-.95, -.1, .8)                 # a hanging arm bends backwards, it does not stand on the hip
        if n == "R" and k.get("arc"): w, r, p2 = sweep(P.seat("armR"), w, r, *k["arc"]); po = po * (1 - k["arc"][0]) + p2 * k["arc"][0]          # the elbow comes along as gradually as the hand, or the forearm twists 88 degrees in one picture
        P.limb(("arm" + n, "fore" + n), w, po); P.world("hand" + n, r)
    for n, f, u, y in (("R", k["fr"], k["tr"], k["yr"]), ("L", k["fl"], k["tl"], k["yl"])): f = (f[0], max(f[1], 3 + 4.8 * math.sin(math.radians(max(0, u)))), f[2]); P.limb(("thigh" + n, "shin" + n), V(*f), V(.12 if n == "R" else -.12, 0, 0) + V(*k["knee"])); P.world("foot" + n, ry(y) @ rx(-u))
    for i in range(4): c = 1 - k["flat"] if i == 0 or not k["point"] else 0; b = k["point"] * (i > 0); P.turn(f"claw{i}", rz((6 + 7 * (i % 2)) * c + 78 * b)); P.turn(f"tip{i}", rz((20 + 9 * ((i * 2) % 3)) * c + 84 * b))
    P.turn("weapon"); return P
def keys(S, K, n, over=None):
    """K: {tick: changes from the pose before}. Numbers run without overshoot, hands turn the short way. over(i, pose): what shakes on top of it"""
    full, last = [], dict(REST)
    for t in sorted(K): last = {**last, **K[t]}; full.append((t, last))
    ts = [t for t, _ in full]; num = {k: through([(t, np.atleast_1d(f[k])) for t, f in full], n) for k in REST if k not in "RL"}; out = []
    for i in range(n):
        j = max(a for a in range(len(ts)) if ts[a] <= i); k = {a: (tuple(v[i]) if len(v[i]) > 1 else float(v[i][0])) for a, v in num.items()}; x = 0 if j == len(ts) - 1 else (i - ts[j]) / (ts[j + 1] - ts[j]); x = x * x * (3 - 2 * x)
        for h in "RL": k[h] = full[j][1][h] if x == 0 else between(full[j][1][h], full[j + 1][1][h], x)
        out.append(pose(S, **(over(i, k) if over else k)))
    return out
MOCK_END = 228                                                                          # ticks; scripts/jawbone.js knows it, and from when to when he is on the floor
sm_ = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def clip(S, m):
    """how deep an arm is in the ribs, the worst picture of each move, in units (16 a block before SCALE): the ribs as an egg in the frame of the chest"""
    out = {}; c0 = V(0, 46 + J.LEG, -.6); W = V(7.1, 8.2, 5.9)
    for k, (P, *_) in m.items():
        d = (0., None)
        for i, p in enumerate(P):
            R, H = p.R["chest"], p.at("chest", c0)
            for s in "RL" if KIND != "arm" else "R":
                a, b, c = p.H["arm" + s], p.H["fore" + s], p.H["hand" + s]
                for q in [a + (b - a) * u for u in (.45, .6, .8, 1)] + [b + (c - b) * u for u in (.25, .5, .75, 1)]: x = R.T @ (q - H); r = float(np.linalg.norm(x / W)); d = max(d, ((1 - r) * 6.5, (i, s)), key=lambda z: z[0])
        out[k] = (round(d[0], 1), d[1])
    return out
def through_him(S, m):
    """does the jaw pass through his own body: the nearest it comes to hips, legs, spine, skull and the other arm, each as thick as it is, in units (below 0 it is inside)"""
    o = S["weapon"]["head"]; L = [o + V(0, 0, -4), o + V(0, 1, -10), o + V(0, 0, -16), o + V(0, -6, -18.5), o + V(0, -11, -20)]; W = np.concatenate([np.linspace(a, b, 6) for a, b in zip(L, L[1:])]); out = {}
    for k, (P, *_) in m.items():
        best = (99, None)
        for i, p in enumerate(P):
            w = np.array([p.at("weapon", x) for x in W])
            for b, a, c, r in [(n + s, S[n + s]["head"], S[n + s]["tail"], q) for n, q in (("thigh", 1.3), ("shin", 1.1), ("foot", 1.2)) for s in "RL" if n + s in S.b] + ([] if KIND == "arm" else [("armL", S["armL"]["head"], S["armL"]["tail"], .9), ("foreL", S["foreL"]["head"], S["foreL"]["tail"], .9)]) + [("pelvis", V(0, 36, 1), V(0, 40, 1), 4.2), ("chest", V(0, 47, 0), V(0, 55, -.5), 5.2), ("head", S["head"]["head"] + V(0, 1, -1), S["head"]["head"] + V(0, 3, -1), 3.2)]:
                a, c = p.at(b, a), p.at(b, c); e = c - a; t = np.clip((w - a) @ e / (e @ e), 0, 1); d = float(np.linalg.norm(w - a - t[:, None] * e, axis=1).min()) - r - .8
                if d < best[0]: best = (d, (i, b))
        out[k] = (round(best[0], 1), best[1])
    return out
# the sulk, after a clip he filmed of himself (2027-01-01): hand up beside the face, elbow out, chin up; the whole arm slapped down ("bah"); that swing takes him round: head, shoulders, feet, and off. Times are the clip's.
QUIT, THROW, LAND, TURN, AWAY = 42, 23, 33, (24, 38), 165.                              # ticks: all of it, the weapon leaves the hand, it lies on the ground, the feet turn; degrees to his right. scripts/evil_skeleton.js turns him and lets a real bone fall
ease = lambda t, a, b: float(sm_(t, a, b))
feet_ = lambda t: AWAY * ease(t, *TURN)                                                # the script does this one; the clip only holds what runs ahead of it
ahead_ = lambda t: (-(AWAY * ease(t, 21, 33) - feet_(t)), -(AWAY * ease(t, 22.5, 36) - feet_(t)))          # how far the skull, and the shoulders, are in front of the feet
def thrown(S, poses, v=(2.9, .7, -1.3), spin_=(1., .2, .4)):
    """the weapon is a bone of the hand, so once thrown it gets its own way through the air, and lies still where it lands, although he turns. -> how far to his right and in front of him that is, in blocks"""
    from ik import spin
    p0 = poses[THROW]; h, r = p0.H["weapon"].copy(), p0.R["weapon"].copy(); n = LAND - THROW; flat_ = hold((.75, -.02, -.66), (.66, -.01, .75)); g = 2 * (h[1] - 2.2 + v[1] * n) / n ** 2
    for i in range(THROW, len(poses)): t = min(i, LAND) - THROW; U = ry(feet_(i)); poses[i].H["weapon"] = U @ (h + V(v[0] * t, v[1] * t - g * t * t / 2, v[2] * t)); poses[i].R["weapon"] = U @ between(spin(V(*spin_), -34 * t) @ r, flat_, max(0., (t - n * .45) / (n * .55)) ** 1.5)
    for i in range(THROW + 1, len(poses)):                                              # however low he throws, it bounces along on the floor and not through it
        H, Q = poses[i].H["weapon"], poses[i].R["weapon"]; low = min((H + Q @ V(*e))[1] for e in ((0, 0, -21), (0, -11, -20), (0, -6, -18), (0, 0, 7))) - .6
        if low < 0: poses[i].H["weapon"] = H - V(0, low, 0)
    return round((h[0] + v[0] * n) * SCALE / 16, 2), round(-(h[2] + v[2] * n) * SCALE / 16, 2)
def turned_off(P, a):
    """a: 0 his eyes are on you, 1 he could not care less: the skull hangs and looks at the floor"""
    h = between(P.R["head"], P.R["chest"] @ rx(-26) @ rz(9), a); P.blend(("neck", "head"), h); P.turn("jaw", rx(-9)); [P.turn(x) for x in ("eyeL", "eyeR")]; return P
def jolt(t, *at): return sum(math.exp(-((t - a) / .035) ** 2) if t < a else math.exp(-(t - a) / .10) for a in at)                 # a jerk: there at once, gone slowly
TOOLS = {}
def moves(S):
    def loop(sec, f): n = round(sec * FPS); return [f(i / n) for i in range(n)], sec, True
    def once(K, n): return keys(S, K, n + 1), n / FPS, False
    def idle(u):
        """a thing on a hook: he sways and nothing breathes. Twice something runs through him"""
        t = u * 6; a, b = jolt(t, 2.2, 2.38), jolt(t, 4.9); w = (14.0 + .5 * S1(u), 21.5 + .8 * a, 3.0 + .7 * S1(u, .2)); return pose(S, hip=(.8 + .9 * S1(u), -2.6 - .5 * b, .4 * S1(u, .25)), hipr=(-5, -8, -3 + 1.2 * S1(u)), trunk=(-17 + 1.5 * S1(u, .2) + 5 * b, -14 + 6 * a, -9 + 2.2 * S1(u, .05) + 3 * a), head=(0, 0, 7 + 2.5 * S1(u, .1) - 17 * a + 9 * b), jaw=7 + 9 * a + 2 * b, wr=w, R=scrape(w, 14 + 2 * S1(u)), slack=(.05 * S1(u, .3) + .06 * a, -.02 + .06 * S1(u, .15) + .1 * b))
    def drag(sec, stride, dutyR, dutyL, lift, low, lean, surge, out, hop):
        """he hauls it: the left leg steps, the right one is pulled after; each step a surge and then a stall, and the jaw jumps over the ground"""
        G = Gait(stride, R=Limb((5.0, 3, 2.5), .52, dutyR, stride * dutyR * .36, lift * .55, drag=.85), L=Limb((-4.0, 3, 0), .0, dutyL, stride * dutyL * .58, lift))
        def f(u):
            c = {}
            for n in "RL": p, down, x = G.foot(n, u); q = (x - .62) / .38; c[n] = (tuple(p + V(0, (2.4 if n == "L" else 3.2) * (max(0., q) if down else (1 - x) ** 1.5), 0)), (1.15 if n == "R" else .8) * 40 * (max(0., q) if down else (1 - x) ** 1.5))
            pull = S1(u, -.12); hit = math.exp(-((u - .12) % 1) / .10); k = hop * (abs(S1(u * 3, .1)) * .6 + hit); w = (14.2 + .6 * pull, 21.0 + .7 * hit, 6.0 + surge * pull); t = lean
            return pose(S, hip=(.9 + 1.5 * S1(u, -.02), low - 1.5 * hit + .5 * S1(2 * u, .2), 0), hipr=(t * .35, -10 - 9 * pull, -4 - 4 * S1(u, .02)), trunk=(t * .65 - 4 * hit, -12 - 8 * pull, -10 + 4 * S1(u, .1)), head=(0, 0, 8 + 3.5 * S1(u, .2)), jaw=8 + 8 * hit, fr=c["R"][0], tr=c["R"][1], fl=c["L"][0], tl=c["L"][1], wr=w, R=scrape(w, out + 5 * pull, k), slack=(.10 * S1(u, .1), -.05 + (.20 + .1 * surge / 3) * S1(u, .55) - lean * .004))
        return loop(sec, f)
    # light: he twists away with the jaw far behind him, then falls round after it: the arm long as a rope, the jaw last, chest high across everything in front; it drags him on, drops, and he hauls it back round the front, over the ground
    J_ = {0: (0, 128, 168, 22, 1), 4: (1, 146, 172, 23, 1), 6: (1, 142, 172, 24, 1), 7: (1, 112, 160, 33, .3), 8: (1, 76, 128, 41, 0), 9: (1, 36, 84, 45, 0), 10: (1, -6, 34, 44, 0), 11: (1, -32, -4, 42, 0), 13: (1, -60, -62, 36, 0), 15: (1, -62, -84, 27, .7), 17: (1, -60, -80, 23, 1), 21: (1, -58, -78, 23, 1), 27: (1, 4, -40, 22, 1), 32: (1, 66, 24, 22, 1), 37: (1, 112, 128, 22, 1), 40: (0, 128, 168, 22, 1)}
    Y_ = {0: (0, 0), 6: (.10, -.10), 9: (-.10, .45), 11: (-.25, .75), 13: (-.40, .70), 17: (-.15, .10), 22: (.05, -.12), 30: (-.05, .10), 40: (0, -.02)}; arc, rope = through(list(J_.items()), 41), through(list(Y_.items()), 41)
    light = (keys(S, {0: {}, 5: dict(hip=(1.8, -5.0, 2.0), hipr=(-8, -30, 0), trunk=(-16, -34, -4), head=(0, 0, 24), jaw=2, tr=4), 7: dict(hip=(1.0, -5.6, -3), hipr=(-12, -22, 0), trunk=(-18, -22, -2), jaw=20, fl=(-4.8, 6, -11)), 10: dict(hip=(-.6, -7.0, -9), hipr=(-14, 10, 0), trunk=(-18, 20, 0), jaw=30, head=(0, 0, 2), fl=(-5.0, 3, -15), tr=34), 13: dict(hip=(-1.8, -7.6, -9), hipr=(-13, 26, 2), trunk=(-20, 36, 2), head=(0, 0, -16)),
        17: dict(hip=(-1.8, -9.0, -8.5), hipr=(-15, 24, 2), trunk=(-32, 32, 3), jaw=9), 18: dict(jaw=13, head=(0, 0, -11)), 22: dict(jaw=8), 31: dict(hip=(.4, -6.0, -4), hipr=(-9, 2, -2), trunk=(-24, 0, -5), head=(0, 0, 3), fl=(-4.6, 3, -9), tr=14), 40: {**REST}}, 41, lambda i, k: {**k, "arc": tuple(arc[i]), "slack": tuple(rope[i])}), 40 / FPS, False)
    # heavy: torn up from behind by both arms, the back bent further than a back bends; he hangs there under it, mouth open
    up = dict(hip=(.4, -3.0, 5.0), hipr=(14, -4, 0), trunk=(30, -4, -3), head=(0, 0, 13), bow=J.BOW + 3, jaw=30, wr=(5.5, 73, 12), R=hold((.06, -.30, .95), (.0, .95, .30)), wl=(1.6, 71.5, 8.5), out=(1.0, -.15, .55), L=open_((.5, .6, .6), (.9, -.3, -.2)), fl=(-4.8, 3, -7), fr=(5.4, 3, 5.0), tl=-4, tr=10)
    heavy_up = once({0: {}, 3: dict(hip=(1.2, -6.5, -2), hipr=(-10, -18, -4), trunk=(-30, -22, -10), head=(0, 0, -6), jaw=3, wr=(13.5, 19, 7), R=scrape((13.5, 19, 7), 6), wl=(-2, 27, -10)), 6: dict(hip=(.9, -4.0, 2), hipr=(4, -14, 0), trunk=(4, -18, -6), jaw=16, wr=(14.5, 46, 12), R=hold((.25, -.72, .64), (.2, .62, .75)), wl=(-6, 50, -6)), 10: up}, 10)
    down = dict(hip=(.4, -19.5, -11.0), hipr=(-34, 4, 0), trunk=(-34, 2, -3), head=(0, 0, 5), bow=J.BOW - 2, jaw=34, wr=(3.4, 15.5, -36), R=hold((-.05, -.18, -.98), (0, -.98, .18)), wl=(-2.4, 16.5, -33), L=open_((.6, -.3, -.7), (.9, .2, .3)), fl=(-5.4, 3, -14), fr=(5.8, 3.6, 11), tl=14, tr=62)
    heavy_down = once({0: up, 3: {**up, "hip": (.4, -1.6, 3.6), "hipr": (12, -3, 0), "trunk": (38, -3, -3), "jaw": 44, "head": (0, 0, -12), "tr": 24}, 5: dict(hip=(.4, -5.5, -6), hipr=(-14, 2, 0), trunk=(-6, 2, 0), head=(0, 0, 0), wr=(4.6, 62, -21), wl=(-1.5, 60, -19), R=hold((-.05, .62, -.78), (0, -.78, -.62)), fl=(-5.2, 6, -13), tr=40), 7: down, 8: {**down, "hip": (.4, -18.6, -11)}, 10: {**down, "jaw": 12}, 20: {**down, "jaw": 9, "head": (0, 0, 15), "trunk": (-38, 6, -6)},
        23: dict(head=(0, 0, -14), jaw=20), 31: dict(hip=(1.4, -10, -5), hipr=(-16, -4, -5), trunk=(-32, -10, -10), head=(0, 0, 9), jaw=8, wr=(12.5, 18, -12), R=hold((.45, -.20, -.87), (.1, -.97, .2)), wl=(-10, 20, -16), L=LIMP, fl=(-4.8, 3, -9), fr=(5.4, 3, 6), tl=0, tr=24), 42: {**REST}}, 42)
    # mockery: you are being torn apart by others and he has all the time in the world. Points, laughs, drops, push-ups with his eyes on you, the last ones on one fist while the other hand points at you
    def plank(h, **k):
        """on the floor, feet behind; h: how high the shoulders are. Hips on the line from ankle to shoulder"""
        a = V(0, 6.2, 27.); g = math.asin((h - 6.2) / 53.); hp = a + 32.2 * V(0, math.sin(g), -math.cos(g)); o = S["pelvis"]["head"]; c = hp - rx(-(90 - math.degrees(g))) @ (V(0, 35, .2) - o) - o; z = (hp + 20.5 * V(0, math.sin(g), -math.cos(g)))[2]
        return {**dict(hip=(0, c[1], c[2]), hipr=(-(90 - math.degrees(g)), 0, 0), trunk=(3, 0, 0), head=(0, 0, 0), bow=J.BOW - 4, jaw=6, wr=(11.5, 2.0, z - 1.5), R=hold((.45, -.03, -.89), (.89, -.02, .45)), wl=(-12.0, 1.9, z - 1.5), L=open_((-.15, -.10, -1), (0, -1, .1)), flat=1., point=0., fl=(-3.6, 6.2, 27), fr=(3.6, 6.2, 27), tl=66, tr=66, yl=0, yr=0, knee=(0, -1., -.15), out=(1.6, .25, .5)), **k}
    LOOKAT = dict(hip=(.4, -2.0, 1), hipr=(-2, 12, 0), trunk=(2, 20, 3), head=(4, 0, 14), jaw=20, wl=(-7.5, 54, -27), L=open_((.12, -.02, -1), (.2, -1, 0)), flat=1., point=1.)
    BENT = dict(hip=(.4, -5.5, 3), hipr=(-20, 8, 0), trunk=(-34, 12, 5), head=(2, 0, -13), jaw=24, wl=(-9, 42, -32), L=open_((.12, .05, -1), (.2, -1, 0)), flat=1., point=1.)
    THROWN = dict(hip=(.4, -2.4, -2), hipr=(8, 10, 0), trunk=(22, 14, 2), head=(30, 0, 10), jaw=34, wl=(-10, 50, -22), L=open_((-.05, .05, -1), (.2, -1, 0)), flat=1., point=1.)
    if KIND == "arm":                                                                 # he has one hand, and in it the other arm: he points with that
        pt = lambda y, z: dict(wr=(9.5, y, z), R=hold((-.22, .10, -1), (0, -1, -.1)), out=(1.3, -.6, .2)); LOOKAT, BENT, THROWN = {**LOOKAT, **pt(51, -19), "hipr": (-2, -6, 0), "trunk": (2, -10, 3)}, {**BENT, **pt(42, -26), "hipr": (-20, -4, 0), "trunk": (-34, -6, 5)}, {**THROWN, **pt(52, -14), "hipr": (8, -5, 0), "trunk": (22, -6, 2)}; two = plank; plank = lambda h, **k: two(h, **{**k, "wr": (4.5, 2.2, two(h)["wr"][2]) if h > 0 else 0, "R": hold((.75, -.03, -.66), (.66, -.02, .75))})
    TOOLS.update(plank=plank, LOOKAT=LOOKAT, BENT=BENT, THROWN=THROWN)                  # mocks.py goes on with these
    HI, LO, REP, ONE = 27.5, 10.5, 12, 4; K = {0: {}, 7: LOOKAT, 20: {**LOOKAT, "head": (4, 0, 17)}, 27: BENT, 36: THROWN, 44: BENT, 53: THROWN, 60: {**BENT, "jaw": 12}, 68: plank(HI + 2, hip=(0, -20, 6), hipr=(-48, 0, 0), trunk=(-14, 0, 0), wl=(-12, 8, -24), wr=(12, 8, -22), fl=(-4, 3.5, 12), fr=(4, 3.5, 14), tl=30, tr=36, knee=(0, -.5, -1)), 76: plank(HI)}
    t = 76
    for i in range(6): K[t + 6] = plank(LO, jaw=3, head=(0, 0, 5 * (-1) ** i)); K[t + REP] = plank(HI, jaw=10); t += REP
    K[t + 6] = plank(HI, hipr=(-62, 0, 9), wl=(-6, 31, -44), L=open_((.1, .05, -1), (.2, -1, 0)), fl=(-7.5, 6.2, 26), jaw=26, head=(0, 0, 12), point=1.); one = {k: K[t + 6][k] for k in ("L", "fl", "point")}; t += 6
    for i in range(ONE): K[t + 6] = plank(LO + 2, **one, wl=(-6, 17, -46), jaw=26, head=(0, 0, -9), trunk=(3, 0, 7)); K[t + REP] = plank(HI, **one, wl=(-6, 31, -44), jaw=16, head=(0, 0, 12), trunk=(3, 0, 7)); t += REP
    K[t + 6] = plank(HI); K[t + 15] = {**K[68]}; K[t + 26] = {**REST}; END = t + 26
    def getup(u, k): u = min(1, u); return k["R"] if KIND == "arm" else between(k["R"], scrape(k["wr"], 153 - 139 * u), min(1, u * 4))          # the weapon goes home over the floor, not through it
    FLAT = plank(HI)["R"]
    def giggle(i, k):
        """what is funny goes through all of him, five times a second"""
        a = float(sm_(i, 5, 10) * sm_(i, 62, 56)); b = float(sm_(i, 76, 82) * sm_(i, t + 8, t + 2)); w = S1(i / 4.); c = S1(i / 4., .2); k = dict(k); k["jaw"] = max(0, k["jaw"] + (10 * a + 6 * b) * w); k["trunk"] = tuple(x + y for x, y in zip(k["trunk"], (3.2 * a * c, 0, 1.2 * a * w))); k["hip"] = tuple(x + y for x, y in zip(k["hip"], (0, .5 * a * w, 0))); k["head"] = tuple(x + y for x, y in zip(k["head"], (2.5 * a * w, 0, 2 * a * c)))
        if a > .02 and i < 62 and KIND != "arm": k["R"] = between(k["R"], scrape(k["wr"], 14), min(1, a))
        if 60 < i < 76 and KIND != "arm": v = (i - 60) / 16.; k["R"] = between(scrape(k["wr"], 14 + 139 * v), FLAT, sm_(v, .5, 1))
        if i > t + 6: k["R"] = getup((i - t - 6) / 20., k)
        return k
    mock = (keys(S, K, END, giggle), END / FPS, True); rise = (keys(S, {0: plank(HI - 6), 7: {**K[68]}, 16: {**REST}}, 17, lambda i, k: {**k, "R": getup(i / 16., k)}), 16 / FPS, False); assert END == MOCK_END, END
    # the sulk
    up_h = dict(wr=(15.0, 63.5, -8.5), R=hold((.55, .65, .5), (-.35, -.35, -.85)), out=(1.3, -1.1, -.1))
    q = keys(S, {0: {}, 5: dict(head=(0, 0, -10), jaw=2), 8: dict(hip=(.7, -2.2, 0), trunk=(-12, -10, -5), wr=(15.5, 34, -7), R=hold((.5, -.1, .85), (-.1, -.9, -.3))), 13: {**up_h, "hip": (.6, -1.6, 1.0), "hipr": (1, -10, 0), "trunk": (2, -12, 3), "head": (11, 7, -15), "jaw": 5}, 17: dict(wr=(15.8, 63.0, -6.5), head=(13, 8, -17), jaw=9), 20: dict(wr=(15.4, 65.0, -7.5), R=hold((.45, .75, .5), (-.3, -.3, -.9)), head=(14, 8, -17), jaw=11),
        22: dict(hip=(.4, -2.8, -1.0), trunk=(-13, 4, -3), wr=(16.5, 52, -25.5), R=hold((.3, .55, -.8), (-.1, -.85, -.5)), out=(1.1, -1., .1), jaw=19, head=(6, 4, -6)), THROW: dict(wr=(18.5, 37, -23), R=hold((.3, -.3, -.9), (0, -.9, .3)), trunk=(-18, 8, -5), out=(1.3, -.6, .2)), 25: dict(hip=(.2, -3.8, -.5), wr=(23.5, 27.5, -9), out=(.9, -1, .3), jaw=14), 28: dict(wr=(23.0, 29.5, 7), R=LIMPR, head=(0, 0, 0), trunk=(-14, 0, -4)), 33: dict(hip=(.4, -3.0, 0), trunk=(-20, 0, -3), wr=(15.5, 27, 0), jaw=8), QUIT: dict(hip=(.6, -3.2, 0), hipr=(-7, 0, 0), trunk=(-15, 0, -3), wr=(12.5, 25.5, -7), fl=(-4.2, 3, -3), fr=(4.4, 3, 3))}, QUIT + 1,
        lambda i, k: {**k, "head": (k["head"][0], k["head"][1] + ahead_(i)[0], k["head"][2]), "trunk": (k["trunk"][0], k["trunk"][1] + ahead_(i)[1], k["trunk"][2]), "slack": (.05 + .10 * ease(i, 21, 25) * (1 - ease(i, 30, 40)), -.04 - .30 * ease(i, 22, 27) * (1 - ease(i, 31, 41))), "fl": tuple(V(*k["fl"]) + V(0, 4.0 * math.sin(math.pi * ease(i, 24, 31)), 0)), "fr": tuple(V(*k["fr"]) + V(0, 4.0 * math.sin(math.pi * ease(i, 30, 38)), 0))})
    for i, P in enumerate(q): turned_off(P, ease(i, 32, QUIT))
    LANDS["at"] = thrown(S, q); quit_ = (q, QUIT / FPS, False)
    # and off he goes: the same legs, nothing to drag, both arms ropes, the skull on his chest
    off = drag(1.1, 28, .62, .60, 3.4, -3.4, -22, 0., 12, 0.); n = len(off[0])
    for i, P in enumerate(off[0]): u = i / n; sh = P.seat("armR"); P.limb(("armR", "foreR"), sh + 26.3 * unit(V(.10, -1, -.06 - .17 * S1(u, .08))), V(.7, -.1, .8)); P.world("handR", LIMPR); P.turn("weapon"); turned_off(P, 1)
    return dict(quit=quit_, leave=off, mock=mock, rise=rise, idle=loop(6., idle), walk=drag(1.2, 28, .66, .60, 3.0, -4.0, -24, 1.6, 12, .5), run=drag(.54, 54, .42, .44, 6.5, -7.0, -46, 2.6, 8, 2.2), stalk=drag(1.3, 26, .68, .62, 2.0, -5.2, -32, 1.2, 20, .3), light=light, heavy_up=heavy_up, heavy_down=heavy_down)
def reach(S, m):
    """how far in front of his middle the jaw really is when it lands, in blocks of the game"""
    o = S["weapon"]["head"]; f = lambda k, i: round(float(max(-m[k][0][i].at("weapon", o + p)[2] for p in PTS)) * SCALE / 16, 2); g = lambda k, i: round(float(min(m[k][0][i].at("weapon", o + p)[1] for p in PTS)), 1); return dict(light=[f("light", i) for i in (9, 10, 11)], heavy=f("heavy_down", 7), lowest={k: min(g(k, i) for i in range(len(v[0]))) for k, v in m.items()})
LANDS = {}
def whole_sulk(S, m, walk=1.35):
    """only to look at, never for the game: the sulk WITH the turn that the script does, and then his way out. walk: blocks"""
    from copy import deepcopy
    A, B = m["quit"][0], m["leave"][0]; P = [deepcopy(p) for p in A] + [deepcopy(B[i % len(B)]) for i in range(len(B) * 3)]
    for i, p in enumerate(P):
        a = -feet_(min(i, QUIT)); U = ry(a); go = V(0, 0, -1.) * max(0, i - QUIT) * walk * 16 / SCALE / len(B)
        for n in p.H: p.H[n] = U @ (p.H[n] + go); p.R[n] = U @ p.R[n]
    return P, (len(P) - 1) / FPS, False
def vanish(out, n="jawbone"):
    """the thrown weapon is gone from his bones once it has landed: from there on a real bone lies on the ground"""
    import json
    f = out / f"{n}.animation.json"; d = json.loads(f.read_text()); A = d["animations"]; A[f"animation.{n}.leave"]["bones"].setdefault("weapon", {})["scale"] = [0, 0, 0]; t = LAND / FPS; A[f"animation.{n}.quit"]["bones"]["weapon"]["scale"] = {"0.0": [1, 1, 1], f"{t:.4f}": [1, 1, 1], f"{t + .01:.4f}": [0, 0, 0]}; t = .7; A[f"animation.{n}.throw"]["bones"].setdefault("weapon", {})["scale"] = {"0.0": [1, 1, 1], f"{t:.4f}": [1, 1, 1], f"{t + .01:.4f}": [0, 0, 0]}; f.write_text(json.dumps(d, separators=(",", ":")))          # .7 s: FREE in ribs.py
def glow(out, n="jawbone", a=130):
    """the ring of the iris shines in the dark (entity_emissive_alpha: less alpha, more light); the rest of the ball stays dark"""
    import json
    from PIL import Image
    g = json.loads((out / f"{n}.geo.json").read_text())["minecraft:geometry"][0]["bones"]; im = np.array(Image.open(out / f"{n}.png").convert("RGBA"))
    for b in g:
        if b["name"] in ("eyeL", "eyeR"):
            for c in b["cubes"]: (x, y), (w, h) = c["uv"]["north"]["uv"], c["uv"]["north"]["uv_size"]; t = im[y:y + h, x:x + w]; t[..., 3][(t[..., 3] > 0) & (t[..., 0] > 165)] = a
    Image.fromarray(im).save(out / f"{n}.png", optimize=True)
def sheet(B, m, show, path, sc=5.4, w=400, h=560, at=(0, 36, -4)):
    from PIL import Image
    from mesh import scene
    fl = lambda x, z: np.stack([86 + 8 * ((np.floor(x / 16) + np.floor(z / 16)) % 2)] * 3, -1); O = [scene(B.quads, m[k][0][i].bones(), y, 7, sc, w, h, at, fl, 2, (96, 98, 98), fog=(70, 60)) for k, i, y in show]; n = (len(O) + 1) // 2; Image.fromarray(np.concatenate([np.concatenate(O[:n], 1), np.concatenate(O[n:], 1)], 0)).save(path)
def write(quick=False):
    import bedrock
    S, B = J.build(); m = moves(S); print("faces", len(B.quads), "missed", {k: round(max(max(p.miss.values()) for p in v[0]), 1) for k, v in m.items()}, reach(S, m)); print("arms in the ribs", clip(S, m)); print("jaw to his own body", through_him(S, m))
    sheet(B, m, (("idle", 0, 205), ("walk", 4, 200), ("run", 3, 200), ("light", 10, 200), ("light", 12, 215), ("heavy_up", 10, 200), ("heavy_down", 8, 215), ("mock", 20, 205), ("mock", 36, 225), ("mock", 44, 225), ("mock", 76, 235), ("mock", 82, 235), ("mock", 88, 200), ("mock", 166, 225)), "/tmp/jb_moves.png", 5.0, 360, 480, (0, 34, -4))
    import extras, mocks, ribs; mocks.add(S, m, "jawbone"); ribs.add(S, m, "jawbone"); mocks.ribbed(S, m, "jawbone"); extras.add(S, m, "jawbone"); print("ribs reach", ribs.reach(S, m))
    if not quick: out = J.HERE / "out"; size = bedrock.write(out, "jawbone", S, B, m); glow(out); vanish(out); print("sheet", size, "misread", bedrock.check(out, "jawbone", S, B, m))
