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
def scrape(w, out, lift=0.):
    """the turn in which the end of the jaw just lies on the ground behind him. out: degrees to his right; lift: it hops"""
    f = lambda a: (V(*w)[1] + (trail(out, a) @ ((J.PALM + V(0, -.6, 0) - J.WRI)[:, None] + PTS.T))[1].min()); lo, hi = -50., 80.
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) > lift else (lo, m)
    return trail(out, lo)
LIMP = open_((-.05, -1, -.12), (1, 0, -.1))
#   hanging: pelvis low, trunk fallen forward and pulled down to the side of the jaw, the left arm a rope
REST = dict(hip=(.8, -2.6, 0), hipr=(-5, -8, -3), trunk=(-17, -14, -9), head=(0, 0, 7), bow=J.BOW, jaw=7., wr=(14.0, 21.5, 3.0), wl=(-9.5, 25.5, -10.5), R=scrape((14.0, 21.5, 3.0), 14), L=LIMP, fl=(-4.4, 3, -3.5), fr=(5.0, 3, 2.5), tl=0., tr=0., yl=12., yr=-22.)
def pose(S, **k):
    """hip: moved from rest; hipr, trunk: nose up, to his left, tilted to his left; head in the world; wr, wl: wrists; fl, fr: ankles; tl, tr heels up; yl, yr: toes turned. slack: the left arm hangs from wherever its shoulder is"""
    k = {**REST, **k}; P = Pose(S); e = lambda a: ry(a[1]) @ rx(a[0]) @ rz(a[2]); P.root("pelvis", e(k["hipr"]), S["pelvis"]["head"] + V(*k["hip"])); t = e(k["trunk"]); T = e(tuple(a + b for a, b in zip(k["hipr"], k["trunk"])))
    P.world("spine", between(P.R["pelvis"], T, .45)); P.world("chest", T); h = k["head"]; P.blend(("neck", "head"), ry(h[1]) @ rx(h[0] - k["bow"]) @ rz(h[2])); P.turn("jaw", rx(-k["jaw"])); [P.turn(x) for x in ("eyeL", "eyeR")]
    for n in "RL":
        P.turn("collar" + n, rz(-6) if n == "R" else np.eye(3)); s = 1 if n == "R" else -1; w = V(*(k["wr"] if n == "R" else k["wl"])); r = k["R"] if n == "R" else k["L"]
        if n == "L" and k.get("slack") is not None: a = k["slack"]; w = P.seat("armL") + 26.0 * unit(V(-.10 + a[0], -1, a[1]))
        P.limb(("arm" + n, "fore" + n), w, V(s * .5, -.2, 1.)); P.world("hand" + n, r)
    for n, f, u, y in (("R", k["fr"], k["tr"], k["yr"]), ("L", k["fl"], k["tl"], k["yl"])): P.limb(("thigh" + n, "shin" + n), V(*f), V(.12 if n == "R" else -.12, 0, -1)); P.world("foot" + n, ry(y) @ rx(-u))
    for i in range(4): P.turn(f"claw{i}", rz(6 + 7 * (i % 2))); P.turn(f"tip{i}", rz(20 + 9 * ((i * 2) % 3)))
    P.turn("weapon"); return P
def keys(S, K, n):
    """K: {tick: changes from the pose before}. Numbers run without overshoot, hands turn the short way. snap: this key is reached late and all at once"""
    full, last = [], dict(REST)
    for t in sorted(K): last = {**last, **K[t]}; full.append((t, last))
    ts = [t for t, _ in full]; num = {k: through([(t, np.atleast_1d(f[k])) for t, f in full], n) for k in REST if k not in "RL"}; out = []
    for i in range(n):
        j = max(a for a in range(len(ts)) if ts[a] <= i); k = {a: (tuple(v[i]) if len(v[i]) > 1 else float(v[i][0])) for a, v in num.items()}; x = 0 if j == len(ts) - 1 else (i - ts[j]) / (ts[j + 1] - ts[j]); x = x * x * (3 - 2 * x)
        for h in "RL": k[h] = full[j][1][h] if x == 0 else between(full[j][1][h], full[j + 1][1][h], x)
        out.append(pose(S, **k))
    return out
def jolt(t, *at): return sum(math.exp(-((t - a) / .035) ** 2) if t < a else math.exp(-(t - a) / .10) for a in at)                 # a jerk: there at once, gone slowly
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
    # light: no wind-up. He tips over towards you and his feet catch him; the arm with the jaw is thrown round by that, like a rope with a stone in it
    light = once({0: {}, 4: dict(hip=(1.6, -3.2, 2.0), hipr=(3, -20, -5), trunk=(4, -30, -12), head=(0, 0, 26), jaw=3, wr=(15, 22, 9), R=scrape((15, 22, 9), 26), tr=6), 7: dict(hip=(.5, -4.6, -4), hipr=(-16, -18, -4), trunk=(-30, -26, -8), head=(0, 0, 24), jaw=22, wr=(17, 30, 7), R=hold((.85, -.25, .46), (.35, -.35, -.87)), fl=(-4.6, 5, -9), wl=(-10, 27, -12)),
        9: dict(hip=(-.6, -6.0, -8.5), hipr=(-18, 8, 0), trunk=(-24, 14, -2), jaw=28, wr=(12.5, 41, -17), R=hold((.66, .10, -.74), (-.74, -.1, -.66)), fl=(-4.8, 3, -14), tr=30, head=(0, 0, 4), wl=(-15, 29, -6)), 10: dict(hip=(-1.2, -6.2, -9.0), hipr=(-18, 18, 2), trunk=(-22, 26, 2), wr=(5, 42, -21), R=hold((-.10, .05, -1), (-1, -.1, .1))), 12: dict(hip=(-2.2, -6.6, -8.5), hipr=(-16, 34, 4), trunk=(-22, 40, 6), wr=(-7, 36, -18), R=hold((-.92, -.20, -.34), (-.30, -.35, .88)), head=(0, 0, -16), wl=(-15, 30, 4)),
        15: dict(hip=(-2.4, -7.4, -7), trunk=(-32, 36, 9), wr=(-5, 24, -16), R=hold((-.78, -.42, -.46), (-.35, -.90, .25)), jaw=10), 18: dict(jaw=14, head=(0, 0, -10)), 30: {**REST, "jaw": 7.}}, 30)
    # heavy: torn up from behind by both arms, the back bent further than a back bends; he hangs there under it, mouth open
    up = dict(hip=(.4, -3.0, 5.0), hipr=(14, -4, 0), trunk=(30, -4, -3), head=(0, 0, 13), bow=J.BOW + 3, jaw=30, wr=(5.5, 73, 12), R=hold((.06, -.30, .95), (.0, .95, .30)), wl=(-2.0, 71, 9.5), L=open_((.5, .6, .6), (.9, -.3, -.2)), fl=(-4.8, 3, -7), fr=(5.4, 3, 5.0), tl=-4, tr=10)
    heavy_up = once({0: {}, 3: dict(hip=(1.2, -6.5, -2), hipr=(-10, -18, -4), trunk=(-30, -22, -10), head=(0, 0, -6), jaw=3, wr=(13.5, 19, 7), R=scrape((13.5, 19, 7), 6), wl=(-2, 27, -10)), 6: dict(hip=(.9, -4.0, 2), hipr=(4, -14, 0), trunk=(4, -18, -6), jaw=16, wr=(14.5, 46, 12), R=hold((.25, -.72, .64), (.2, .62, .75)), wl=(-6, 50, -6)), 10: up}, 10)
    down = dict(hip=(.4, -19.5, -11.0), hipr=(-34, 4, 0), trunk=(-34, 2, -3), head=(0, 0, 5), bow=J.BOW - 2, jaw=34, wr=(3.4, 15.5, -36), R=hold((-.05, -.18, -.98), (0, -.98, .18)), wl=(-2.4, 16.5, -33), L=open_((.6, -.3, -.7), (.9, .2, .3)), fl=(-5.4, 3, -14), fr=(5.8, 3.6, 11), tl=14, tr=62)
    heavy_down = once({0: up, 3: {**up, "hip": (.4, -1.6, 3.6), "hipr": (12, -3, 0), "trunk": (38, -3, -3), "jaw": 44, "head": (0, 0, -12), "tr": 24}, 5: dict(hip=(.4, -5.5, -6), hipr=(-14, 2, 0), trunk=(-6, 2, 0), head=(0, 0, 0), wr=(4.6, 62, -21), wl=(-1.5, 60, -19), R=hold((-.05, .62, -.78), (0, -.78, -.62)), fl=(-5.2, 6, -13), tr=40), 7: down, 8: {**down, "hip": (.4, -18.6, -11)}, 10: {**down, "jaw": 12}, 20: {**down, "jaw": 9, "head": (0, 0, 15), "trunk": (-38, 6, -6)},
        23: dict(head=(0, 0, -14), jaw=20), 31: dict(hip=(1.4, -10, -5), hipr=(-16, -4, -5), trunk=(-32, -10, -10), head=(0, 0, 9), jaw=8, wr=(12.5, 18, -12), R=hold((.45, -.20, -.87), (.1, -.97, .2)), wl=(-10, 20, -16), L=LIMP, fl=(-4.8, 3, -9), fr=(5.4, 3, 6), tl=0, tr=24), 42: {**REST}}, 42)
    return dict(idle=loop(6., idle), walk=drag(1.2, 28, .66, .60, 3.0, -4.0, -24, 1.6, 12, .5), run=drag(.54, 54, .42, .44, 6.5, -7.0, -46, 2.6, 8, 2.2), stalk=drag(1.3, 26, .68, .62, 2.0, -5.2, -32, 1.2, 20, .3), light=light, heavy_up=heavy_up, heavy_down=heavy_down)
def reach(S, m):
    """how far in front of his middle the jaw really is when it lands, in blocks of the game"""
    o = S["weapon"]["head"]; f = lambda k, i: round(float(max(-m[k][0][i].at("weapon", o + p)[2] for p in PTS)) * SCALE / 16, 2); g = lambda k, i: round(float(min(m[k][0][i].at("weapon", o + p)[1] for p in PTS)), 1); return dict(light=[f("light", i) for i in (9, 10, 11)], heavy=f("heavy_down", 7), lowest={k: min(g(k, i) for i in range(len(v[0]))) for k, v in m.items()})
def glow(out, a=130):
    """the ring of the iris shines in the dark (entity_emissive_alpha: less alpha, more light); the rest of the ball stays dark"""
    import json
    from PIL import Image
    g = json.loads((out / "jawbone.geo.json").read_text())["minecraft:geometry"][0]["bones"]; im = np.array(Image.open(out / "jawbone.png").convert("RGBA"))
    for b in g:
        if b["name"] in ("eyeL", "eyeR"):
            for c in b["cubes"]: (x, y), (w, h) = c["uv"]["north"]["uv"], c["uv"]["north"]["uv_size"]; t = im[y:y + h, x:x + w]; t[..., 3][(t[..., 3] > 0) & (t[..., 0] > 165)] = a
    Image.fromarray(im).save(out / "jawbone.png", optimize=True)
def sheet(B, m, show, path, sc=5.4, w=400, h=560, at=(0, 36, -4)):
    from PIL import Image
    from mesh import scene
    fl = lambda x, z: np.stack([86 + 8 * ((np.floor(x / 16) + np.floor(z / 16)) % 2)] * 3, -1); O = [scene(B.quads, m[k][0][i].bones(), y, 7, sc, w, h, at, fl, 2, (96, 98, 98), fog=(70, 60)) for k, i, y in show]; n = (len(O) + 1) // 2; Image.fromarray(np.concatenate([np.concatenate(O[:n], 1), np.concatenate(O[n:], 1)], 0)).save(path)
def write(quick=False):
    import bedrock
    S, B = J.build(); m = moves(S); print("faces", len(B.quads), "missed", {k: round(max(max(p.miss.values()) for p in v[0]), 1) for k, v in m.items()}, reach(S, m))
    sheet(B, m, (("idle", 0, 205), ("walk", 4, 245), ("walk", 18, 245), ("run", 3, 250), ("run", 9, 215), ("light", 4, 215), ("light", 7, 215), ("light", 10, 215), ("light", 12, 215), ("heavy_up", 10, 240), ("heavy_down", 5, 240), ("heavy_down", 8, 240)), "/tmp/jb_moves.png")
    if not quick: out = J.HERE / "out"; size = bedrock.write(out, "jawbone", S, B, m); glow(out); print("sheet", size, "misread", bedrock.check(out, "jawbone", S, B, m))
