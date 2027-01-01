"""How he moves. Two blows and no more: light (the jaw across, hit in tick 9) and heavy (up over the skull, where he can WAIT, then down, hit in tick 7 of the second clip). The head keeps its bow in every one: the gaze is what he is.
Keys are whole poses in the world of the drawing (2 units one of the game); limbs by ik.py."""
import math
import numpy as np
from ik import Pose, Gait, Limb, frame, between, through, rx, ry, rz, V, unit
import jawbone as J
FPS = 20; W0 = frame(V(0, 0, -1), V(0, -1, 0)); H0 = frame(V(0, -1, 0), V(1, 0, 0)); S1 = lambda u, f=0.: math.sin(2 * math.pi * (u + f))
hold = lambda d, t: frame(V(*d), V(*t)) @ W0.T                                       # the right hand: where the jaw points, where its teeth look
open_ = lambda d, t: frame(V(*d), V(*t)) @ H0.T                                      # the left hand: where the fingers point, where the palm looks
REST = dict(hip=(0, -2.2, 0), hipr=(2, -14, 0), trunk=(-13, 14, 0), head=(0, 0, 0), bow=J.BOW, jaw=0., eye=0., wr=(13.2, 27, -5.5), wl=(-12.5, 30, -8), R=hold((-.10, -.42, -.90), (0, -.9, .42)), L=open_((.25, -.75, -.6), (1, 0, -.2)), fl=(-4.8, 3, -5.5), fr=(5.2, 3, 4.6), tl=0., tr=0.)
def pose(S, **k):
    """hip: moved from rest; hipr, trunk: nose up, to his left, tilted; head: turned away from you, in the world; wr, wl: wrists; fl, fr: ankles; tl, tr: heels up"""
    k = {**REST, **k}; P = Pose(S); e = lambda a: ry(a[1]) @ rx(a[0]) @ rz(a[2]); P.root("pelvis", e(k["hipr"]), S["pelvis"]["head"] + V(*k["hip"])); t = e(k["trunk"]); T = e(tuple(a + b for a, b in zip(k["hipr"], k["trunk"])))
    P.world("spine", between(P.R["pelvis"], T, .45)); P.world("chest", T); h = k["head"]; P.blend(("neck", "head"), ry(h[1]) @ rx(h[0] - k["bow"]) @ rz(h[2])); P.turn("jaw", rx(-k["jaw"])); [P.turn(x, rx(k["bow"] - h[0] + k["eye"])) for x in ("eyeL", "eyeR")]
    for n, w, r in (("R", k["wr"], k["R"]), ("L", k["wl"], k["L"])):
        P.turn("collar" + n); s = 1 if n == "R" else -1; P.limb(("arm" + n, "fore" + n), V(*w), V(s * .8, -.55, .9)); P.world("hand" + n, r)
    for n, f, u in (("R", k["fr"], k["tr"]), ("L", k["fl"], k["tl"])): P.limb(("thigh" + n, "shin" + n), V(*f), V(.10 if n == "R" else -.25, 0, -1)); P.world("foot" + n, ry(-9 if n == "R" else 7) @ rx(-u))
    for i in range(4): P.turn(f"claw{i}", rz(10 + 3 * i + 0)); P.turn(f"tip{i}", rz(24 + 4 * i))
    P.turn("weapon"); return P
def keys(S, K, n):
    """K: {tick: changes from the pose before}. Numbers run without overshoot, hands turn the short way"""
    full, last = [], dict(REST)
    for t in sorted(K): last = {**last, **K[t]}; full.append((t, last))
    ts = [t for t, _ in full]; num = {k: through([(t, np.atleast_1d(f[k])) for t, f in full], n) for k in REST if k not in "RL"}; out = []
    for i in range(n):
        j = max(a for a in range(len(ts)) if ts[a] <= i); k = {a: (tuple(v[i]) if len(v[i]) > 1 else float(v[i][0])) for a, v in num.items()}; x = 0 if j == len(ts) - 1 else (i - ts[j]) / (ts[j + 1] - ts[j]); x = x * x * (3 - 2 * x)
        for h in "RL": k[h] = full[j][1][h] if x == 0 else between(full[j][1][h], full[j + 1][1][h], x)
        out.append(pose(S, **k))
    return out
def moves(S):
    def loop(sec, f): n = round(sec * FPS); return [f(i / n) for i in range(n)], sec, True
    def once(K, n): return keys(S, K, n + 1), n / FPS, False
    def add(a, b): return tuple(x + y for x, y in zip(a, b))
    def idle(u):
        b = S1(2 * u); dart = 5 * (.5 + .5 * math.tanh(14 * (math.sin(2 * math.pi * u) - .8))); return pose(S, hip=(.5 * S1(u), -2.2 + .25 * b, 0), trunk=(-13 + 1.3 * b, 14, .8 * S1(u)), head=(.8 * S1(2 * u, .2), 2.0 * S1(u, .1), 5 + 1.2 * S1(u, .3)), bow=J.BOW + 1.5, jaw=1.2 + 1.2 * S1(2 * u, .25), wr=(13.2 + .3 * S1(u), 27 + .5 * S1(2 * u, .9), -5.5), wl=(-12.5, 30 + .5 * S1(2 * u, .85), -8 + .3 * b), R=hold((-.10 + .05 * S1(u, .2), -.42 + .04 * b, -.90), (0, -.9, .42)))
    def go(sec, stride, duty, lift, low, lean, bow, arm, drag):
        lead = stride * duty / 2; G = Gait(stride, R=Limb((4.2, 3, 0), 0., duty, lead, lift), L=Limb((-4.2, 3, 0), .5, duty, lead, lift))
        def f(u):
            c = {}
            for n in "RL": p, down, x = G.foot(n, u); c[n] = (tuple(p + V(0, 2.2 * max(0., x - .7) / .3 if down else 2.2 * (1 - x) ** 2, 0)), (38 * max(0., x - .7) / .3 if down else 38 * (1 - x) ** 2 - 16 * math.sin(math.pi * x) * x))
            t = S1(u, .25); return pose(S, hip=(.7 * S1(u, .05), low + .55 * S1(2 * u, .12), 0), hipr=(lean * .3, 7 * t, 1.6 * S1(u, .05)), trunk=(lean * .7 + 1.0 * S1(2 * u, .3), -15 * t, -1.5 * S1(u, .05)), head=(.7 * S1(2 * u, .5), 1.2 * t, 3), bow=bow, jaw=1.5 + 1.5 * S1(2 * u), fr=c["R"][0], tr=c["R"][1], fl=c["L"][0], tl=c["L"][1], wr=(13.0, 27.5 + .6 * S1(2 * u, .2) + drag * 1.5, -3 + 5 * drag + arm * .55 * t), wl=(-12.3, 29 + 2.0 * max(0, -t) + .5 * S1(2 * u, .2), -4 - arm * t), R=hold((.12, -.55 - .1 * drag, -.83 + 1.5 * drag), (0, -.83, .55)), L=open_((.2, -.9, -.4), (1, 0, -.2)))
        return loop(sec, f)
    def circle(u):
        """round you, never crossing the feet, the jaw ready: he is choosing"""
        fo = lambda p: (2.6 * S1(u + p), 2.4 * max(0., S1(u + p, .25))); (a, ha), (b, hb) = fo(0), fo(.5); q = S1(2 * u); return pose(S, hip=(.3 * S1(u), -3.6 + .3 * q, 0), hipr=(0, -16, 0), trunk=(-16, 18 + 1.5 * S1(u), 0), head=(0, 0, 4 + 2.5 * S1(u)), bow=J.BOW + 4, jaw=2, fr=(5.6 + a, 3 + ha, 4.6), fl=(-5.2 + b, 3 + hb, -5.5), tr=7 * ha, tl=7 * hb, wr=(13.5, 34 + .7 * q, -6), R=hold((-.25, .62 + .05 * q, -.70), (-.2, -.70, -.62)), wl=(-10.5, 37 + .5 * q, -13), L=open_((.3, .3, -.9), (.3, -.9, -.3)))
    light = once({0: {}, 6: dict(hip=(1.2, -3.4, 2.0), hipr=(0, -34, 0), trunk=(-7, -34, 4), head=(0, 4, 8), bow=J.BOW + 5, jaw=3, wr=(13.5, 46, 11), R=hold((.55, .50, .62), (.55, .1, -.8)), wl=(-7, 38, -14), fl=(-4.8, 3, -7), tr=8), 8: dict(hip=(1.3, -3.6, 2.3)), 9: dict(hip=(-.8, -3.4, -3), hipr=(-2, 4, 0), trunk=(-12, 12, -2), wr=(9, 43, -12), R=hold((.25, .05, -.97), (-.97, -.1, -.2)), wl=(-12, 36, -6), jaw=13, tr=22),
        11: dict(hip=(-1.6, -3.9, -4.2), hipr=(-3, 26, 0), trunk=(-15, 34, -5), wr=(-5.5, 37, -12.5), R=hold((-.90, -.15, -.38), (-.38, -.2, .9)), wl=(-14, 33, 2), head=(0, -4, -7), tr=30), 15: dict(wr=(-6.5, 36, -11.5), jaw=5), 24: {**REST}}, 24)
    up = dict(hip=(0, -1.2, 3.0), hipr=(7, -6, 0), trunk=(9, 4, 0), head=(0, 0, 0), bow=J.BOW + 7, jaw=6, wr=(5.0, 66, 1.5), R=hold((-.10, .62, .78), (0, .78, -.62)), wl=(1.0, 62.5, -1.0), L=open_((.5, .75, -.35), (.9, -.3, -.2)), fl=(-4.8, 3, -6.5), fr=(5.4, 3, 5.0), tl=-10)
    heavy_up = once({0: {}, 3: dict(hip=(0, -4.2, 0), trunk=(-20, 8, 0), wr=(11, 36, -9), R=hold((-.1, .25, -.97), (0, -.97, -.25)), wl=(-5, 36, -12)), 9: up}, 9)
    down = dict(hip=(0, -7.5, -6.0), hipr=(-20, 6, 0), trunk=(-32, 2, 0), head=(0, 0, 0), bow=J.BOW, jaw=15, wr=(3.4, 24, -21), R=hold((-.05, -.50, -.86), (0, -.86, .50)), wl=(-1.2, 25.5, -18.5), L=open_((.6, -.5, -.6), (.9, .2, .3)), fl=(-4.8, 3, -10.5), fr=(5.2, 3, 4.6), tl=0, tr=34)
    heavy_down = once({0: up, 3: {**up, "hip": (0, .4, 3.6), "trunk": (14, 4, 0), "jaw": 16, "wr": (5, 67, 4.0), "wl": (1.0, 64.0, 1.5), "R": hold((-.10, .25, .96), (0, .96, -.25))}, 5: dict(hip=(0, -3.0, -2), hipr=(-6, 2, 0), trunk=(-10, 2, 0), wr=(4.5, 56, -17), wl=(0, 54, -15), R=hold((-.05, .75, -.66), (0, -.66, -.75)), fl=(-4.8, 5, -9.5), tl=-8), 7: down, 9: {**down, "hip": (0, -7.0, -6), "jaw": 8}, 20: {**down, "jaw": 2, "hip": (0, -7.3, -5.8)}, 34: {**REST}}, 34)
    hurt = once({0: {}, 2: dict(wr=(12.5, 30, -4), hip=(0, -1.6, 2.2), hipr=(6, -6, 0), trunk=(6, -12, 5), head=(9, 14, 12), bow=4, jaw=14, wl=(-14, 36, -4)), 8: {**REST}}, 8)
    return dict(idle=loop(4., idle), walk=go(1.1, 21, .60, 3.0, -2.0, -9, J.BOW, 4, 0), run=go(.62, 37, .42, 6.0, -3.6, -24, J.BOW + 4, 8, 1), circle=loop(.9, circle), light=light, heavy_up=heavy_up, heavy_down=heavy_down, hurt=hurt)
def glow(out, a=130):
    """the eyes shine in the dark (entity_emissive_alpha: less alpha, more light); only the light in them, the glass stays black"""
    import json
    from PIL import Image
    g = json.loads((out / "jawbone.geo.json").read_text())["minecraft:geometry"][0]["bones"]; im = np.array(Image.open(out / "jawbone.png").convert("RGBA"))
    for b in g:
        if b["name"] in ("eyeL", "eyeR"):
            for c in b["cubes"]: (x, y), (w, h) = c["uv"]["north"]["uv"], c["uv"]["north"]["uv_size"]; t = im[y:y + h, x:x + w]; t[..., 3][(t[..., 3] > 0) & (t[..., 0] > 70)] = a
    Image.fromarray(im).save(out / "jawbone.png", optimize=True)
def write(quick=False):
    from PIL import Image
    from mesh import scene
    import bedrock
    S, B = J.build(); m = moves(S); print("faces", len(B.quads), "missed", {k: round(max(max(p.miss.values()) for p in v[0]), 1) for k, v in m.items()}); O = []
    for k, i, y in (("idle", 0, 205), ("idle", 0, 180), ("circle", 5, 205), ("walk", 5, 240), ("run", 3, 255), ("light", 7, 205), ("light", 9, 205), ("light", 12, 205), ("heavy_up", 9, 205), ("heavy_down", 5, 235), ("heavy_down", 8, 235), ("hurt", 2, 205)): O.append(scene(B.quads, m[k][0][i].bones(), y, 6, 6.6, 400, 640, (0, 42, -4), None, 2, (96, 98, 98)))
    Image.fromarray(np.concatenate([np.concatenate(O[:6], 1), np.concatenate(O[6:], 1)], 0)).save("/tmp/jb_moves.png")
    if not quick: out = J.HERE / "out"; size = bedrock.write(out, "jawbone", S, B, m); glow(out); print("sheet", size, "misread", bedrock.check(out, "jawbone", S, B, m))
