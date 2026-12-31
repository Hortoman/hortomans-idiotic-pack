"""Writes the game files and the story. python3 story.py -> game/ (hydra.geo.json, hydra.animation.json, hydra.png, sequence.json)"""
import json, math, sys
import numpy as np
from PIL import Image
import moves as V, bedrock as K, final as F
from stump import caps
from moves import SK, FPS, CLIPS, S, NECK, pi, sin, cos
OUT = V.HERE / "game"; OUT.mkdir(exist_ok=True); W, HH = 2048, 1024
class Q_: pass
def faces():
    raw = V.RIG["faces"] + caps(V.RIG["limbs"]); k = 1.0; fit = lambda t, k: t if k == 1 else shrink(t, max(1, round(t.shape[0] * k)), max(1, round(t.shape[1] * k)))
    while True:
        size = [(max(1, round(f[4].shape[1] * k)), max(1, round(f[4].shape[0] * k))) for f in raw]; order = sorted(range(len(raw)), key=lambda i: (-size[i][0], -size[i][1])); sky = np.zeros(W, int); pos = {}; ok = True
        for i in order:
            h, w = size[i]; m = np.lib.stride_tricks.sliding_window_view(sky, w).max(1); x = int(m.argmin()); y = int(m[x])
            if y + h > HH: ok = False; break
            sky[x:x+w] = y + h; pos[i] = (x, y)
        if ok: break
        k *= .985
    qs = []
    for bone, o, eu, ev, t, part in raw: q = Q_(); q.bone, q.o, q.eu, q.ev = bone, o, eu, ev; q.n = np.cross(eu, ev); q.n /= np.linalg.norm(q.n); q.n = -q.n; q.tex = fit(t, k); qs.append(q)
    print("paint", W, HH, "scale %.2f" % k); return qs, pos
def shrink(t, a, b): s = t.copy(); s[np.isnan(s)] = -1; r = F.resize(s, a, b).astype(float); r[r[..., 0] < 0] = np.nan; return r
def export():
    qs, pos = faces(); by = {n: [] for n in SK.names()}; order = []
    B = Q_(); B.quads = qs
    def pack(texs):
        im = np.zeros((HH, W, 4), np.uint8)
        for i, t in enumerate(texs): x, y = pos[i]; ok = ~np.isnan(t[..., 0]); im[y:y+t.shape[0], x:x+t.shape[1], :3][ok] = np.clip(np.round(t[ok]), 0, 255).astype(np.uint8); im[y:y+t.shape[0], x:x+t.shape[1], 3] = ok * 255
        return im, pos
    K.pack = pack; geo, im = K.geometry("qol_hydra", SK, B); d = geo["minecraft:geometry"][0]["description"]; d.update(visible_bounds_width=40, visible_bounds_height=24, visible_bounds_offset=[0, 5, 0]); (OUT / "hydra.geo.json").write_text(json.dumps(geo, separators=(",", ":"))); Image.fromarray(im).save(OUT / "hydra.png", optimize=True); an = {}; test = {}
    for n, (f, T, loop) in CLIPS.items():
        P = V.sample(n); a = K.animation(SK, P, T, loop, tol=(.35, .06)); lace = [p.P[1].lace for p in P]; test[n] = (P, T, loop)
        if min(lace) < .5: j = next(i for i, v in enumerate(lace) if v < .5); a["bones"].setdefault("lace", {})["scale"] = [0, 0, 0] if j == 0 else {"0.0": [1, 1, 1], f"{(j - 1) / FPS:.4f}": [1, 1, 1], f"{j / FPS:.4f}": [0, 0, 0]}
        if n in ("tear", "run", "bite", "feast", "death"): a["bones"].setdefault("cd0", {})["scale"] = {"0.0": [1, 1, 1], "1.45": [1, 1, 1], "1.50": [0, 0, 0]} if n == "tear" else [0, 0, 0]
        an[f"animation.qol_hydra.{n}"] = a
    (OUT / "hydra.animation.json").write_text(json.dumps({"format_version": "1.8.0", "animations": an}, separators=(",", ":"))); return test
# ---- where, when, who
def turn(p, yaw): a = math.radians(yaw); return np.array((p[0] * cos(a) + p[1] * sin(a), -p[0] * sin(a) + p[1] * cos(a)))          # (x, z) turned round y
ahead = lambda yaw: turn((0, -1), yaw)
def path(pts, n=400):
    P = np.array([2 * np.array(pts[0]) - pts[1]] + list(pts) + [2 * np.array(pts[-1]) - pts[-2]], float); out = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P[i-1:i+3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.array(out + [P[-2]]); return out, np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
EV = dict(limp=[], wake=[(.4, "twitch"), (1.5, "gasp"), (2.9, "creak"), (3.6, "creak"), (5.55, "roar")], watch=[(1.2, "click"), (1.42, "click"), (2.2, "breath")], walk=[(.05, "step"), (.7, "step"), (1.15, "drag"), (1.85, "step")], circle=[(.05, "step"), (.5, "step"), (.95, "drag"), (1.4, "step")], strike=[(.15, "chatter"), (1.5, "creak"), (2.55, "swish"), (2.77, "snap")], crack=[(.42, "hit"), (1.05, "hit"), (1.65, "hit"), (2.0, "staples_head"), (2.5, "staples_head"), (3.15, "burst"), (3.2, "roar")], idle_four=[(.6, "breath"), (2.6, "breath")], neck=[(.3, "hit"), (1.3, "thud"), (4.3, "tear"), (4.5, "staples_neck"), (5.2, "staples_neck"), (5.8, "staples_neck"), (7.0, "roar")], idle_two=[(1.75, "snap"), (3.6, "snap")], chest=[(.3, "hit"), (1.3, "thud"), (3.95, "tear"), (4.45, "laces"), (5.0, "burst"), (7.35, "inhale"), (8.9, "roar")], idle_open=[(.4, "breath"), (2.4, "breath")], tear=[(.2, "tear"), (1.0, "burst"), (1.93, "thud"), (3.3, "twitch"), (4.7, "twitch"), (5.4, "wail"), (6.7, "wail")], run=[(.0, "gallop"), (.46, "gallop")], bite=[(.0, "gallop"), (.46, "gallop"), (.98, "snap"), (1.0, "gallop"), (1.4, "gallop")], feast=[(.0, "wail"), (1.0, "snap"), (1.35, "burst"), *[(1.9 + .385 * i, "chew") for i in range(14)], (4.2, "wail")], death=[(.1, "chew"), (.5, "chew"), (1.6, "wail"), (2.7, "thud"), (3.4, "gasp"), (4.0, "twitch")])
ORDER = [("limp", 2), ("wake", 1), ("watch", 1), ("walk", 3), ("circle", 5), ("strike", 1), ("crack", 1), ("idle_four", 1), ("neck", 1), ("idle_two", 1), ("chest", 1), ("idle_open", 1), ("tear", 1), ("run", 5), ("bite", 1), ("run", 3), ("bite", 1), ("run", 3), ("feast", 1), ("death", 1)]
def spot(clip, t, bone, rest, place): P = V.Pose(CLIPS[clip][0](t)).bones(); R, q = P[bone]; w = R @ rest + q; h = turn((w[0], w[2]), place[2]); return np.array((h[0] + place[0], w[1] + place[3], h[1] + place[1]))
def back(a):
    """top of the body at a, at rest, and the bone it belongs to"""
    z = V.fr.at(a); u = np.interp(a, V.fr.S, V.RF[:, 1, 1]), np.interp(a, V.fr.S, V.RF[:, 2, 1]); b = next((n for n, _, a0, a1, _ in V.SPN if a0 <= a <= a1), "bd0"); return b, np.array((0, z[1] + u[0] * z[3], z[0] + u[1] * z[3]))
FADE = dict(wake=.05, walk=.6, circle=.9, strike=.9, crack=.4, idle_four=.4, neck=.4, chest=.4, tear=.3, run=.35, bite=.2, feast=.2, death=.15)          # seconds in which one move melts into the next, as the controller of the game does it
def story():
    v = V.STRIDE / 2.4; v2 = V.STRIDE / 1.8; seg = []; R, L, M, C_, T_ = [], [], [], [], []; ev = []; pos = np.array((0., 0.)); yaw = 0.; man = np.array((26., 0., -400.)); runs = None; names = list(CLIPS); clock = 0.
    LAP = 13; v3 = V.RUN_STRIDE / V.RUN_T
    def put(c, ct, r, l, m): C_.append(names.index(c)); T_.append(round(ct, 3)); R.append([round(float(x), 2) for x in r]); L.append([round(float(x), 2) for x in l]); M.append([round(float(x), 2) for x in m])
    def face(m, to): d = np.array(to)[[0, 2]] - np.array(m)[[0, 2]]; return math.degrees(math.atan2(-d[0], -d[1]))
    last = [26., 0., -400., 180., 0., 0.]; fly = None
    for c, reps in ORDER:
        f, T, loop = CLIPS[c]; D = T * reps; n = round(D * FPS); t0 = clock; seg.append([c, round(t0, 3), round(D, 3)]); [ev.append([round(t0 + T * k + a, 3), e]) for k in range(reps) for a, e in EV[c]]
        if c in ("walk",): start = pos.copy()
        if c == "circle": ctr = man[[0, 2]].copy(); r0 = pos - ctr; rad = np.linalg.norm(r0); a0 = math.atan2(r0[1], r0[0]); y0 = yaw
        if c == "run" and runs is None:
            total = sum(rp * (1 if q == "run" else 2) for q, rp in ORDER if q in ("run", "bite")) * V.RUN_STRIDE - v3 * .6; base, by = pos.copy(), yaw; loc = lambda p: base + turn((p[0], -p[1]), by); ring = np.array((0., 330.)); A = [(74, 0), (110, 170), (230, 420), (60, 640), (-190, 560), (-90, 330), (150, 210), (330, 380), (180, 640), (-60, 610), (-280, 420), (-170, 130), (0, 60), (34, 150), (34, 260)]; B = [(-74, 0), (-120, 150), (-60, 380), (170, 480), (330, 250), (170, 40), (-120, 130), (-330, 260), (-260, 560), (20, 480), (250, 560), (170, 760), (-10, 720), (-34, 520), (-34, 400)]
            def fitp(P):
                lo, hi = .3, 3.
                for _ in range(30): k = (lo + hi) / 2; mid = np.mean(P[2:-3], 0); q = [np.array(p, float) if i < 2 or i >= len(P) - 3 else mid + (np.array(p) - mid) * k for i, p in enumerate(P)]; ln = path([loc(p) for p in q], 60)[1][-1]; lo, hi = (k, hi) if ln < total else (lo, k)
                print("path scale %.2f" % k, "length", round(ln), "of", round(total)); return path([loc(p) for p in q])
            runs = [fitp(A), fitp(B)]; dist = 0.; rt = 0.
        for i in range(n):
            t = i / FPS; ct = t % T; m = list(last)
            if c == "walk": p = start + ahead(yaw) * v * t; r = l = [*p, yaw, 0]
            elif c == "circle":
                e = S(t, 0, 1.0) * (1 - S(t, D - 1.1, D - .05)); a = a0 + v2 * t / rad; p = ctr + rad * np.array((cos(a), sin(a))); to = math.degrees(math.atan2(-(ctr - p)[0], -(ctr - p)[1])); y = to + 66 * e * CIRC; r = l = [*p, y, 0]; pos, yaw = p, to
            elif c in ("run", "bite"):
                d = v3 * (rt * rt / 2.4 if rt < 1.2 else rt - .6); pl = []
                for (P, A_) in runs: q = np.array([np.interp(d, A_, P[:, j]) for j in (0, 1)]); h = sum((np.array([np.interp(d + e, A_, P[:, j]) - np.interp(d + e - 8, A_, P[:, j]) for j in (0, 1)]) for e in range(-40, 81, 8))) * S(d, 0, 90) + ahead(by) * 128 * (1 - S(d, 0, 90)); e_ = total - d; last_ = ahead(by + (0 if P is runs[0][0] else 180)); h = h * S(e_, 0, 110) + last_ * 128 * (1 - S(e_, 0, 110)); pl.append([*q, math.degrees(math.atan2(-h[0], -h[1])), 0])
                r, l = pl; rt += 1 / FPS
            elif c in ("feast", "death"):
                k = t if c == "feast" else V.END_T + t; cen = loc(ring); sp = 0 if k < 1.6 else (k - 1.6) ** 1.5 * 9 if k < 6 else 4.4 ** 1.5 * 9 + 60 * (1 - math.exp(-(k - 6) * 1.2)); off = -70 * (1 - min(1, k / 1.25)) ** 3; sink = -150 * S(t, 2.6, 6.4) ** 1.2 if c == "death" else 0; pl = []
                for s, ya in ((1, 0.), (-1, 180.)): h = turn((s * 34, s * -off), sp); g = turn(h, by); pl.append([cen[0] + g[0], cen[1] + g[1], by + ya + sp, sink])
                r, l = pl
            elif c == "tear": g = S(t, 1.0, 1.95) ** 1.5; r, l = [[*(pos + turn((s * V.XF * g, 0), yaw)), yaw, 0] for s in (1, -1)]
            else: r = l = [*pos, yaw, 0]
            m = player(c, t, r, l, last, dict(pos=pos, yaw=yaw)); sp = math.hypot(m[0] - last[0], m[2] - last[2]) * FPS; m.append(sp if m[1] < 1 or c in ("neck", "chest") else 0); last = m[:6]; man = np.array(m[:3]); put(c, ct if loop else t, r, l, m)
        if c == "walk": pos = start + ahead(yaw) * v * D
        clock += n / FPS
    for _ in range(50): put("death", CLIPS["death"][1], r, l, [*last[:5], 0])
    out = dict(fade=FADE, fps=FPS, clips=names, length=clock + 2.5, segments=seg, events=sorted(ev), clip=C_, time=T_, right=R, left=L, man=M); (OUT / "sequence.json").write_text(json.dumps(out, separators=(",", ":"))); return out
CIRC = 1
FLY = {}
def player(c, t, r, l, last, w):
    """what a sensible person does. x, y, z, yaw, tumble"""
    pos, yaw = w["pos"], w["yaw"]; f = ahead(yaw); side = turn((1, 0), yaw); G_ = lambda x, d: np.array((*(pos + side * x + f * d),)); p = np.array(last[:3]); yw, tb = last[3], 0.
    look = lambda q, at: math.degrees(math.atan2(-(at[0] - q[0]), -(at[1] - q[2])))
    def go(to, speed): d = np.array(to) - p[[0, 2]]; n = np.linalg.norm(d); s = min(n, speed / FPS); q = p.copy(); q[[0, 2]] += d / (n + 1e-9) * s; q[1] = 0; return q
    def ride(clip, a): b, q = back(a); return spot(clip, t, b + "R", q, r) * .5 + spot(clip, t, b + "L", q, l) * .5
    def hop(k, a, b, h): x = np.clip(k, 0, 1); q = a * (1 - x) + b * x; q[1] += h * 4 * x * (1 - x); return q
    if c == "limp": q = go(G_(20, 270), 34 if t > 1 else 0); yw = look(q, pos)
    elif c == "wake": q = go(G_(26, 400), 0 if t < 2.0 else 62); yw = look(q, pos)
    elif c in ("watch", "walk", "circle"): q = go(p[[0, 2]], 0); yw = look(q, r[:2])
    elif c == "strike": q = go(G_(-92, 236), 0 if t < 2.4 else 150); yw = look(q, pos + f * 150)
    elif c == "crack": q = go(G_(-54, 218), 90) if t < 2.3 else go(G_(-100, 330), 120); yw = look(q, pos + f * 180)
    elif c == "idle_four": q = go(G_(-60, 330), 60); yw = look(q, pos)
    elif c == "neck":
        FLY.setdefault("n0", None)
        if t < 1.5: q = go(G_(-46, 262), 90); yw = look(q, pos + f * 180); FLY["n0"] = q.copy()
        elif t < 2.1: q = hop((t - 1.5) / .6, FLY["n0"], ride(c, 6), 22); yw = yaw + 180
        elif t < 6.95: q = ride(c, 6 + 128 * S(t, 2.1, 4.2)); yw = yaw + 180; FLY["n1"] = q.copy()
        else: k = (t - 6.95) / 1.25; e = np.array((*G_(-150, 330), 0))[[0, 2, 1]]; q = hop(k, FLY["n1"], e, 95); tb = 620 * min(k, 1) if k < 1 else 0; yw = look(q, pos)
    elif c == "idle_two": q = go(G_(-70, 330), 60); yw = look(q, pos)
    elif c == "chest":
        if t < 2.0: q = go(G_(0, 190), 130); yw = look(q, pos); FLY["c0"] = q.copy()
        elif t < 2.5: q = hop((t - 2.0) / .5, FLY["c0"], ride(c, 128), 20); yw = yaw + 180
        elif t < 6.4: q = ride(c, 128 + 42 * S(t, 2.5, 3.6)); yw = yaw + 180; FLY["c1"] = q.copy()
        else: k = (t - 6.4) / 1.2; e = np.array((*G_(90, 330), 0))[[0, 2, 1]]; q = hop(k, FLY["c1"], e, 110); tb = -700 * min(k, 1) if k < 1 else 0; yw = look(q, pos); q = go(G_(40, 230 + 70 * S(t, 8.9, 9.6)), 70) if t > 7.7 else q
    elif c in ("idle_open", "tear"): q = go(G_(0, 340), 70); yw = look(q, pos)
    elif c in ("run", "bite"):
        P = np.array([r[:2], l[:2]]) + np.array([ahead(r[2]), ahead(l[2])]) * 130; d = p[[0, 2]] - P; n = np.linalg.norm(d, axis=1); push = sum(d[i] / (n[i] + 1) * max(0, 190 - n[i]) / 190 for i in (0, 1)); home = G_(0, 330) - p[[0, 2]]; vv = push * 260 + home * .35; s = np.linalg.norm(vv); vv *= min(1, 135 / (s + 1e-6)); q = p.copy(); q[[0, 2]] += vv / FPS; q[1] = 0; near = int(n.argmin()); yw = look(q, (r, l)[near][:2])
    else: cen = w["pos"] + turn((0, -330), yaw); q = go(cen + f * 40 - side * 260, 135 if c == "feast" and t > .4 else 60 if c == "feast" else 0); yw = look(q, cen)
    return [float(q[0]), float(q[1]), float(q[2]), yw, tb]
if __name__ == "__main__":
    test = export()
    if "check" in sys.argv: qs = Q_(); qs.quads = []; print("worst corner off", K.check(OUT, "hydra", SK, faces_list(), test))
    s = story(); print(s["length"], "s", len(s["clip"]), "steps"); import os; [print(p.name, os.path.getsize(p) // 1024, "KB") for p in sorted(OUT.iterdir())]
