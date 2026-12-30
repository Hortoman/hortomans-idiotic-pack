"""Draws a fight that the real script has played (replay.json, written by a test run) from the game files. For checking: sliding, facing, dead time. Not a cinematic.
python3 replay.py /tmp/replay.json out.mp4 [from-to,from-to ... in seconds] [still=t1,t2]
FPS=20 for smooth, 10 for quick looks"""
import json, math, os, subprocess, sys, multiprocessing as mp, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from seegame import *
import moves
from mesh import look
K = 1.55 / 16; NAME = {"0": "phase0", "1": "phase1", "2": "phase2", "3": "phase3", "4": "phase4"}; W_, H_, FPS_ = 640, 440, int(os.environ.get("FPS", 10))
Sm, Bm = moves.man(); C = {}; F = np.diag((-1, 1, 1)); SONG = {"1": "1 Raining Blood", "2": "2 Blood and Thunder", "3": "3 Repulsive", "4": "4 Through Silver in Blood"}
def spin(a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array(((c, 0, -s), (0, 1, 0), (s, 0, c)))
SIGN = 1 if np.allclose(look(115 + 40, 0) @ spin(40), look(115, 0), atol=1e-6) else -1
def post():
    r = np.random.default_rng(2); h, w = 13 / K, 1 / K; out = []
    for a in range(4):
        R = spin(a * 90); q = Quad(); q.o, q.eu, q.ev, q.n = R @ V(-w / 2, 0, -w / 2), R @ V(w, 0, 0), V(0, h, 0), R @ V(0, 0, -1); t = np.repeat(r.uniform(.75, 1.05, (16, 1)), 208, 1)[..., None] * np.array((104, 84, 66.)) * r.uniform(.9, 1.08, (16, 208, 1)); q.tex, q.bone, q.two, q.res, q.f, q.src = t.clip(0, 255).astype(np.uint8), "post", True, 1, None, None; out.append(q)
    return out
POST = post()
def clod():
    r = np.random.default_rng(4); out = []; s = .30 / K
    for a in range(6):
        R = spin(a * 90) if a < 4 else np.array(((1, 0, 0), (0, 0, 1), (0, -1, 0.))) if a == 4 else np.array(((1, 0, 0), (0, 0, -1), (0, 1, 0.))); q = Quad(); q.o, q.eu, q.ev, q.n = R @ V(-s / 2, -s / 2, -s / 2), R @ V(s, 0, 0), R @ V(0, s, 0), R @ V(0, 0, -1); q.tex, q.bone, q.two, q.res, q.f, q.src = (r.uniform(.6, 1.3, (4, 4, 1)) * np.array((98, 64, 26.))).clip(0, 255).astype(np.uint8), "clod", True, 1, None, None; out.append(q)
    return out
CLOD = clod()
# ---- the summit (humbaba_summit.js): the star on the floor, the fires, the altars, in blocks; x and z are turned over, as in the drawing
def rnd_(v): return math.floor(v + .5)
def star(r): return [(rnd_(math.sin(i * .4 * math.pi) * r), rnd_(-math.cos(i * .4 * math.pi) * r)) for i in range(5)]
def rays(i, r):
    P = star(r); out = []
    for k in (2, 3): (x0, z0), (x1, z1) = P[i], P[(i + k) % 5]; n = max(abs(x1 - x0), abs(z1 - z0)); out.append([(rnd_(x0 + (x1 - x0) * q / n), rnd_(z0 + (z1 - z0) * q / n)) for q in range(1, math.ceil(n / 2) + 1)])
    return out
def ground(f):
    r = f["star"]; g = np.random.default_rng(5); G = np.array(((38, 34, 38), (52, 46, 42), (44, 40, 40), (60, 54, 44.)))[g.integers(0, 4, (61, 61))]; put = lambda x, z, c: G.__setitem__((x + 30, z + 30), c)
    for a in range(0, 720): put(rnd_(math.sin(a / 2 * math.pi / 180) * r), rnd_(math.cos(a / 2 * math.pi / 180) * r), (62, 56, 66))
    for i in range(5):
        for w, n in zip(rays(i, r), f["lit"][i]):
            for q, c in enumerate(w): put(*c, (205, 24, 10) if q < n else (78, 12, 14))
    def floor(x, z):
        x, z = -x * K + .5, -z * K + .5; X, Z = np.floor(x).astype(int), np.floor(z).astype(int); ok = (abs(X) < 30) & (abs(Z) < 30); c = G[np.clip(X, -30, 30) + 30, np.clip(Z, -30, 30) + 30]; e = ((x - X) < .06) | ((z - Z) < .06); n = np.mod(np.sin(np.floor(x * 8) * 12.9 + np.floor(z * 8) * 78.2) * 43758.5, 1); return c * np.where(e, .72, .86 + .28 * n)[..., None] * np.where(ok, 1, .5)[..., None]
    return floor
def cube(x0, y0, z0, x1, y1, z1, c, seed=1):
    """a box in blocks, its corners given; c: its colour"""
    g = np.random.default_rng(abs(seed)); A = np.array((-x1, y0, -z1)) / K; S_ = np.array((x1 - x0, y1 - y0, z1 - z0)) / K; out = []
    for ax, side in ((0, 0), (0, 1), (1, 1), (2, 0), (2, 1)):
        u, v = [(2, 1), (0, 2), (0, 1)][ax]; q = Quad(); o = A.copy(); o[ax] += S_[ax] * side; eu, ev, n = np.zeros(3), np.zeros(3), np.zeros(3); eu[u], ev[v], n[ax] = S_[u], S_[v], 1 if side else -1; t = g.uniform(.82, 1.12, (max(2, int(S_[v] * K * 8)), max(2, int(S_[u] * K * 8)), 1)) * np.array(c, float); q.o, q.eu, q.ev, q.n = o, eu, ev, n; q.tex, q.bone, q.two, q.res, q.f, q.src = t.clip(0, 255).astype(np.uint8), "s", True, 1, None, None; out.append(q)
    return out
ENT = Path(__file__).resolve().parents[3] / "QoL_BP" / "entities"
BAR = {n: (lambda c: (c["minecraft:boss"]["name"], c["minecraft:health"]["max"]))(json.load(open(ENT / f"humbaba_phase{n}.json"))["minecraft:entity"]["components"]) for n in "1234"}
def stone(f, i_):
    r = f["star"]; P = star(r); out = []; W, B, C_ = (104, 84, 66), (54, 48, 58), (206, 196, 170); x, z = P[0]; mid = lambda a, b, y0, y1, c, w=.5, s=1: cube(a - w, y0, b - w, a + w, y1, b + w, c, s)
    out += mid(x, z, 0, 13, W); [out.extend(mid(x + a, z + b, 0, .5, B, .5, 3 + a + 3 * b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    far = f["ph"] == "0" or f["act"] == "break_free"          # later they would only stand in the picture
    if r > 8 and far:
        for s in (-1, 1):
            for y, a in enumerate((4, 4, 4, 4, 4, 4, 3, 3, 3, 2)): out += mid(x + s * a, z - 2, y, y + 1, (120, 92, 40) if y == 6 else C_ if y > 7 else B, .5, y)
    for i in range(1, 5):
        x, z = P[i]; out += [q for a in (-.3, .3) for q in cube(x + a - .13, 0, z - .5, x + a + .13, .25, z + .5, (92, 66, 38), i)]
        if f["fires"][i]:
            g = np.random.default_rng(i_ // 2 * 7 + i)
            for _ in range(9): a, b, h, w = *g.uniform(-.28, .28, 2), g.uniform(.5, 1.5), g.uniform(.06, .17); out += cube(x + a - w, .2, z + b - w, x + a + w, h, z + b + w, ((255, 190, 60), (255, 120, 20), (255, 230, 140))[_ % 3], _)
        if r <= 8 or not far: continue
        k = (r + 3.4) / math.hypot(x, z); a, b = rnd_(x * k), rnd_(z * k); dx, dz = (-math.copysign(1, a), 0) if abs(a) > abs(b) else (0, -math.copysign(1, b)); out += mid(a, b, 0, 3, B, .5, i) + mid(a, b, 3, 4, C_, .5, i)
        for s in (-1, 1): p, q = a + (s if dz else 0), b + (s if dx else 0); out += mid(p, q, 0, 1, B, .25, i) + mid(p, q, 1, 1.45, (90, 200, 205), .18, i)
        cx, cz = a + dx * .55, b + dz * .55; e = lambda w, h, t, c: cube(cx - (w if dz else t), 1.5 - h, cz - (w if dx else t), cx + (w if dz else t), 1.5 + h, cz + (w if dx else t), c, i); out += e(.42, .42, .05, (150, 104, 56)) + e(.33, .33, .07, (96, 70, 44))
        if f.get("gift") == i: out += e(.2, .2, .14, ((168, 30, 40), (40, 60, 150), (24, 24, 26), (226, 214, 180))[i - 1])
    if f["bolt"] > .2 and f.get("at"):
        g = np.random.default_rng(int(f["bolt"] * 100)); x, z = f["at"][0] - .5, f["at"][1] - .5; y = 0
        while y < 40: a, b = x + g.uniform(-.7, .7), z + g.uniform(-.4, .4); out += cube(min(x, a) - .09, y, min(z, b) - .09, max(x, a) + .09, y + 1.6, max(z, b) + .09, (250, 250, 255), 1); x, z, y = a, b, y + 1.5
    return out
def body(b, m, t, coat, R, T, lean=0):
    if b not in C: C[b] = (load(b), {})
    (nn, bones, an, info, coats), qs = C[b]
    if m == "back": m, t = "walk", 1e4 * an[f"animation.{nn}.walk"]["animation_length"] * 20 - t          # the packer turns the walk round for it
    A = an[f"animation.{nn}.{m}"]; mv = info.get(m, {}); ch = mv.get("coats"); c = [z["coat"] for z in ch if z["frame"] <= t][-1] if ch else ("a" if "a" in coats else "s1")
    if c not in qs: qs[c] = quads(bones, coats[c])
    L = A["animation_length"]; s = (t / 20) % L if mv.get("loop") else min(t / 20, L); w = {k: (F @ r, F @ p) for k, (r, p) in pose(bones, A, s, (an[f"animation.{nn}.lean_{m}"], lean) if lean else None).items()}
    q = [a for a in qs[c] if (w[a.bone][0] @ (a.o + (a.eu + a.ev) / 2) + w[a.bone][1])[1] > -.6 and abs(np.linalg.det(w[a.bone][0])) > 1e-6]
    for a in q: a.two = True
    return q, {k: (R @ r, R @ p + T) for k, (r, p) in w.items()}
def melt(bones, v, w, u):                                                      # joint by joint, as the game does: blending finished places instead tears hands off arms
    out = {}; top = (np.eye(3), np.zeros(3)); ok = lambda m: abs(np.linalg.det(m[0])) > 1e-6
    for b in bones:
        n, p = b["name"], b.get("parent"); a0, a1, ao = (v[p], w[p], out[p]) if p else (top, top, top)
        if not all(ok(z) for z in (a0, a1, v[n], w[n])): out[n] = w[n]; continue
        l0, l1 = ((np.linalg.inv(q[0]) @ m[0], np.linalg.inv(q[0]) @ (m[0] @ V(*b["pivot"]) + m[1] - q[1])) for q, m in ((a0, v[n]), (a1, w[n])))
        M = l0[0] * (1 - u) + l1[0] * u; U, D, Vt = np.linalg.svd(M); size = lambda m: np.linalg.norm(m) / math.sqrt(3)
        R = ao[0] @ (U @ Vt * (size(l0[0]) * (1 - u) + size(l1[0]) * u)); x = ao[0] @ (l0[1] * (1 - u) + l1[1] * u) + ao[1]; out[n] = (R, x - R @ V(*b["pivot"]))
    return out
DUST = [e for e in json.loads((Path(__file__).resolve().parent / "models/game/erased/humbaba_erased.moves.json").read_text())["idle"]["events"] if e["what"] == "dust"]
def things(f):
    """hilt and eye as the game drops them: their icons, turning; and the splinters of the bolt"""
    out = []; R = Path(__file__).resolve().parents[3] / "QoL_RP/textures/items"; t = f["t"]
    for k, (x, y, z, e) in enumerate(f["loot"]):
        im = np.asarray(Image.open(R / ("qol_humbaba_eye.png" if e else "qol_broken_hilt.png")).convert("RGBA")).astype(float); a = t * .09 + k; w = np.array((math.cos(a), 0, math.sin(a))) * .8 / K; c = V(-x, y + .12 + .06 * math.sin(t * .15), -z) / K; tex = np.where(im[::-1, :, 3:] > 99, im[::-1, :, :3], np.nan); q = Quad(); q.o, q.eu, q.ev, q.n = c - w / 2, w, V(0, .8 / K, 0), np.array((-math.sin(a), 0, math.cos(a))); q.tex, q.bone, q.two, q.res, q.f, q.src = tex, "s", True, 1, None, None; out.append(q)
        g = np.random.default_rng(k)
        for _ in range(22 if t < 16 else 0):
            v = g.normal(size=3); v = v / np.linalg.norm(v) * g.uniform(3, 7) / 20; X, Z = x + v[0] * t, z + v[2] * t; Yy = .4 + abs(v[1]) * t - .5 * 14 / 400 * t * t; s = .09 * (1 - t / 26)
            if Yy > 0: out += cube(X - s, Yy, Z - s, X + s, Yy + 2 * s, Z + s, ((255, 226, 80), (244, 236, 200), (180, 34, 26))[_ % 3] if e else ((224, 174, 60), (250, 214, 110), (120, 84, 40))[_ % 3], _)
    return out
def draw1(job):
    i, f, cam, path = job; mid = V(cam[0], 0, cam[1]); tr = lambda x, y, z: V(-x / K, y / K, -z / K) - mid; ph = f["ph"]; b = NAME.get(ph, ph)
    gone = f["ph"] in ("loot", "none")
    if gone: b = "remains"
    q, w = body(b, "idle" if gone else f["act"], 0 if gone else f["t"], 0, spin(f["yaw"]), tr(f["x"], 0, f["z"]), f.get("lean", 0)); more = []
    if gone: q = []; more += [(things(f), {"s": (np.eye(3), -mid)})] if f["ph"] == "loot" else []
    for o in f.get("others") or ():                                               # the old body while it goes
        if o[1]: more.append(body(NAME.get(o[0], o[0]), o[1], o[2], 0, spin(o[5]), tr(o[3], 0, o[4])))
    if f["ph"] == "erased":                                                      # the dust, as the script lets it out
        g, D = np.random.default_rng(3), []
        for e in DUST:
            u = (f["t"] - e["frame"]) / 20
            for _ in range(7): v, c, r = g.normal(size=3) * .45, .7 + .3 * g.random(), g.uniform(.03, .07); X = np.array(e["power"]) + v * (.35 + max(u, 0)) * .8 + (0, -1.4 * u * u, 0); D += cube(X[0] - r, X[1] - r, X[2] - r, X[0] + r, X[1] + r, X[2] + r, (226 * c, 218 * c, 196 * c), _) if 0 <= u < 1.1 and X[1] > 0 else []
        c_, s_ = np.eye(3), tr(f["x"], 0, f["z"]); F2 = np.diag((-1., 1, -1.)); more.append((D, {"s": (spin(f["yaw"]) @ np.diag((-1., 1, 1)) @ np.diag((1., 1, -1.)) if False else spin(f["yaw"]) @ np.diag((-1., 1., -1.)), s_)}))
    if f.get("was"):                                                          # the game melts one move into the next (MELT in tools/boss/pack_boss.py): so does this
        act, t, u = f["was"]; _, v = body(b, act, t, 0, spin(f["yaw"]), tr(f["x"], 0, f["z"])); w = melt(C[b][0][1], v, w, u)
    a = math.degrees(math.atan2(-(f["x"] - f["px"]), f["z"] - f["pz"])); Rm = spin(a); g = i * 9 / FPS_ if f["mv"] else 0; pm = {}
    for n in {z.bone for z in Bm.quads}:
        r, t = np.eye(3), np.zeros(3)
        if n in ("legA", "legB", "armA", "armB") and not f["held"]: h_ = Sm[n]["head"]; e = math.sin(g) * .6 * (1 if n in ("legA", "armB") else -1); r = np.array(((1, 0, 0), (0, math.cos(e), -math.sin(e)), (0, math.sin(e), math.cos(e)))); t = h_ - r @ h_
        pm[n] = (Rm @ r, Rm @ t + tr(f["px"], f["py"], f["pz"]))
    if not (gone and f["ph"] == "loot") and ph != "remains": more.append((Bm.quads, pm))          # he stood before the two things
    if f.get("star"): more.append((stone(f, i), {"s": (np.eye(3), -mid)}))
    elif abs(cam[0]) + abs(cam[1]) < 150: more.append((POST, {"post": (np.eye(3), tr(0, 0, 0))}))
    for j, (x, y, z) in enumerate(f.get("air") or ()): more.append((CLOD, {"clod": (spin(i * 40 + j * 70), tr(x, y, z))}))
    under = ground(f) if f.get("star") else FL
    def floor(x, z): return under(x + mid[0], z + mid[2])
    im = Image.fromarray(scene(q, w, yaw=cam[2], pitch=cam[5] if len(cam) > 5 else 14, fog=(170, 90) if f.get("star") else (58, 34), sc=cam[3], W=W_, H=H_, ss=1, at=(0, cam[4], 0), floor=floor, more=more)); d = ImageDraw.Draw(im); fo = ImageFont.truetype("DejaVuSans-Bold.ttf", 17)
    d.text((10, 8), f"Body {SONG.get(ph, ph)}" if ph in "1234" else {"0": "The post and the four gifts" if f["act"] != "wake" else "The eye opens", "dying": "The end", "erased": "The end"}.get(ph, "He falls apart" if ph == "none" else "What is left"), fill=(255, 255, 255), font=fo); d.text((10, H_ - 28), f["act"].replace("_", " ") + ("  (out of breath)" if f["tired"] else "") + ("     you: slowed, poisoned" if f.get("slow") else ""), fill=(235, 220, 190), font=fo)
    if f.get("hp") is not None and ph in "1234":                                  # the bar over the screen, as minecraft:boss draws it
        n, mx = BAR[ph]; d.text((W_ / 2 - d.textlength(n, font=fo) / 2, 34), n, fill=(255, 255, 255), font=fo); d.rectangle((W_ / 2 - 130, 58, W_ / 2 + 130, 64), fill=(60, 20, 60)); d.rectangle((W_ / 2 - 130, 58, W_ / 2 - 130 + 260 * max(0, min(1, f["hp"])), 64), fill=(214, 40, 190))
    if f["hit"]: d.rectangle((0, 0, W_ - 1, H_ - 1), outline=(210, 30, 30), width=9)
    if f["bolt"]: im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), f["bolt"])
    im.save(path)
FL = moves.tiles(0)
def main():
    R = json.load(open(sys.argv[1])); cur = None; MELT = {"turn_r": 4, "turn_l": 4, "walk": 6, "back": 6, "run": 6, "idle": 4}
    for x in R:
        if not x: cur = None; continue
        if cur and cur["ph"] == x["ph"] and cur["act"] != x["act"]: cur["was"], cur["n"] = (cur["act"], cur["t"]), 0
        if not cur or cur["ph"] != x["ph"]: cur = dict(ph=x["ph"], act=x["act"], t=x["t"], n=99, was=None)
        cur["act"], cur["t"] = x["act"], x["t"]; m = MELT.get(cur["was"][0], 3) if cur["was"] else 1
        if cur["was"] and cur["n"] < m: x["was"] = (cur["was"][0], cur["was"][1] + cur["n"], (cur["n"] + 1) / (m + 1))
        cur["n"] += 1
    outp = sys.argv[2]; spans = [tuple(float(q) for q in a.split("-")) for a in sys.argv[3].split(",")] if len(sys.argv) > 3 else [(0, len(R) / 20)]; O = Path("/tmp/replay_png"); O.mkdir(exist_ok=True); [p.unlink() for p in O.glob("*.png")]; J = []; bolt = 0
    for a, b in spans:
        cam = None
        for i in range(int(a * 20), min(len(R), int(b * 20)), 20 // FPS_):
            f = R[i]
            if f is None: f = next((x for x in reversed(R[:i]) if x), None)
            f = dict(f); near = [x for x in R[i:i + 2] if x]; f["hit"] = any(x["hit"] for x in near + [x for x in R[max(0, i - 2):i] if x]); bolt = .85 if any(x["bolt"] for x in near) else bolt * .55; f["bolt"] = bolt if bolt > .08 else 0; o = R[max(0, i - 2)] or f; f["mv"] = math.hypot(o["px"] - f["px"], o["pz"] - f["pz"]) > .1
            show = f["ph"] in "1234" or f["ph"] == "none"; mx, mz = (-(f["x"] * .6 + f["px"] * .4) / K, -(f["z"] * .6 + f["pz"] * .4) / K) if show else (-f["x"] / K, -f["z"] / K); d = math.hypot(f["x"] - f["px"], f["z"] - f["pz"]); ang = math.degrees(math.atan2(-(f["px"] - f["x"]), f["pz"] - f["z"])) if show else f["yaw"]; sc = 3.4 if not show else max(1.8, min(2.75, 3.1 - d * .1)) * (1.22 if f["ph"] == "3" else 1)
            if ph0(f): sc, hy = 2.6, 66
            else: hy = 36 if show else 24
            if f["ph"] in ("dying", "erased", "remains", "loot"): ang = f["yaw"] + 38 * SIGN; sc, hy = (3.5, 27) if f["ph"] == "dying" else (4.1, 20)          # his face
            if f["ph"] in ("loot", "remains"): sc, hy = 5.6, 9          # close: two small things
            wide = f.get("star") and f["ph"] == "0" and f["act"] != "wake"; pi = 14
            if wide: mx, mz, sc, hy, pi, ang = 0, 25, 1.62, 34, 27, 52 * SIGN
            if cam is None: cam = [mx, mz, ang, sc, hy, pi]
            else:
                da = (ang - cam[2] + 540) % 360 - 180; cam = [cam[0] + (mx - cam[0]) * 1.6 / FPS_, cam[1] + (mz - cam[1]) * 1.6 / FPS_, cam[2] + max(-3, min(3, da * .06)) * 10 / FPS_, cam[3] + (sc - cam[3]) * (3 if sc > 5 else .8) / FPS_, cam[4] + (hy - cam[4]) * (3 if sc > 5 else 1.2) / FPS_, cam[5] + (pi - cam[5]) * 1.2 / FPS_]
            J.append((len(J), f, (cam[0], cam[1], 115 + SIGN * cam[2], cam[3], cam[4], cam[5]), str(O / f"{len(J):05d}.png")))
    print(len(J), "pictures", flush=True)
    with mp.get_context("fork").Pool(os.cpu_count()) as p: p.map(draw1, J, 8)
    subprocess.run(f"ffmpeg -y -loglevel error -framerate {FPS_} -i {O}/%05d.png -c:v libx264 -crf 25 -pix_fmt yuv420p -movflags +faststart {outp}", shell=True, check=True); print(outp)
def ph0(f): return f["ph"] == "0" or f["act"] == "break_free" and f["t"] < 40
if __name__ == "__main__": main()
