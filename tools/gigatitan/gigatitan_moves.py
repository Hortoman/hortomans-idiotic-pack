"""Moves of the Gigatitan. Feet first (two bones and a hinge, solved for each picture), then the trunk, then head, feelers and wings a little later. Written as Bedrock clips, keys thinned."""
import json, math
import numpy as np
import gigatitan_v1 as G
from gigatitan_v1 import A, unit, rot, angles, MX
FPS = 20; sm = lambda t: (lambda x: x * x * (3 - 2 * x))(np.clip(t, 0, 1)); go = lambda t, a, b: sm((t - a) / (b - a)); sn = lambda t: math.sin(2 * math.pi * t)
def path(t, *k):
    """k: (second, value) ... eased from one to the next"""
    for (a, u), (b, v) in zip(k[:-1], k[1:]):
        if t <= b: return u + (v - u) * go(t, a, b)
    return k[-1][1]
A1 = lambda v: np.array(v, float)
class P:
    """one picture. Feet are places in the world unless held: then they hang from the body"""
    def __init__(s):
        s.body, s.at, s.belly, s.head, s.jaw = A1([0, 0, 0]), A1([0, 0, 0]), A1([0, 0, 0]), A1([0, 0, 0]), 0.
        s.feel = {k: A1([0, 0, 0]) for k in "LR"}; s.foot = {(i, k): A1(G.LEGS[i][3]) * A(1 if k == "L" else -1, 1, 1) for i in (0, 1) for k in "LR"}; s.held = 0.; s.hold = {}; s.arm = {k: A1(G.ARM[2]) for k in "LR"}; s.elbow = {k: A1(G.ARM[1]) for k in "LR"}
        s.open = 0.; s.lift = 0.; s.twist = 0.; s.tip = 0.; s.wing = {k: A1([0, 0, 0]) for k in "LR"}; s.hindlag = 0.
def solve(h, k0, e0, e, pole):
    """thigh and shin that bring the end to e, bent towards the pole; both share one hinge, so nothing turns about its own length"""
    l1, l2 = np.linalg.norm(k0 - h), np.linalg.norm(e0 - k0); d = e - h; D = np.linalg.norm(d); D2 = np.clip(D, abs(l1 - l2) + .5, (l1 + l2) * .995); z = d / D; c = (l1 ** 2 + D2 ** 2 - l2 ** 2) / (2 * l1 * D2); p = pole - h; p = unit(p - z * (p @ z)); k = h + z * l1 * c + p * l1 * math.sqrt(max(0, 1 - c * c)); e = h + z * D2
    fr = lambda a, b, c_: (lambda n, u: np.stack([np.cross(n, u), n, u], 1))(unit(np.cross(b - a, c_ - b)), unit(b - a)); fs = lambda a, b, c_: (lambda n, u: np.stack([np.cross(n, u), n, u], 1))(unit(np.cross(b - a, c_ - b)), unit(c_ - b))
    return fr(h, k, e) @ fr(h, k0, e0).T, fs(h, k, e) @ fs(h, k0, e0).T
def bones(p):
    o = {}; RB, piv = rot(*p.body), A(0, 12.5, 0); o["body"] = (angles(RB), p.at); inv = lambda w: RB.T @ (w - piv - p.at) + piv
    o["abdomen"] = (p.belly, None); o["head"] = (p.head, None)
    for k, e in (("L", 1), ("R", -1)):
        X = A(e, 1, 1)
        for i, (h, kn, _, to) in enumerate(G.LEGS):
            h, kn, to = (A1(v) * X for v in (h, kn, to)); f = inv(p.foot[i, k]); f = f + (A1(p.hold[i]) * X - f) * p.held if p.held else f; pole = h + (kn - h) + A(0, 5, 0) + (f - to) * .35; pole = pole + (h + A(9 * e, -1.5, 5 if i else -3) - pole) * p.held; r1, r2 = solve(h, kn, to, f, pole); o[f"leg{i}{k}"] = (angles(r1), None); o[f"foot{i}{k}"] = (angles(r1.T @ r2), None)
        a, b, c = (A1(v) * X for v in G.ARM[:3]); r1, r2 = solve(a, b, c, p.arm[k] * X, p.elbow[k] * X); o["arm" + k] = (angles(r1), None); o["shin" + k] = (angles(r1.T @ r2), None)
        o["jaw" + k] = (A(0, e * p.jaw, 0), None); o["feeler" + k] = (p.feel[k] * A(1, e, e), None)
        q = p.wing[k]; W = rot(0, 0, -e * (p.lift + q[2] + 8 * math.sin(math.pi * min(1, p.open)))) @ rot(0, e * (82 * p.open + q[1]), 0) @ rot(0, 0, e * p.twist) @ rot(q[0], 0, 0); o["wing" + k] = (angles(W), None); o["tip" + k] = (A(p.tip, 0, 0), None)
        u = np.clip((p.open - p.hindlag) / (1 - p.hindlag), 0, 1) if p.hindlag else p.open; W = rot(0, 0, -e * (p.lift * .8 + q[2] * .7)) @ rot(0, e * (76 * u + q[1] * .5), 0) @ rot(0, 0, e * p.twist * .7) @ rot(q[0], 0, 0); o["hind" + k] = (angles(W), None, 1 + np.clip(u * 1.25, 0, 1))
    return o
def near(a, b):
    """the same turn written nearest to the one before"""
    c = [a + 360 * np.round((b - a) / 360)]; f = A(180 - a[0] * 1, 180 - a[1], a[2] + 180) if 0 else A(a[0] + 180, 180 - a[1], a[2] + 180); c.append(f + 360 * np.round((b - f) / 360)); return min(c, key=lambda v: np.abs(v - b).sum())
def thin(T, V, tol):
    keep = {0, len(T) - 1}; todo = [(0, len(T) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        L = V[a] + (V[b] - V[a]) * ((T[a:b + 1] - T[a]) / (T[b] - T[a]))[:, None]; d = np.abs(V[a:b + 1] - L).max(1); i = int(d.argmax())
        if d[i] > tol: keep.add(a + i); todo += [(a, a + i), (a + i, b)]
    return sorted(keep)
CLIPS = {}
def clip(name, sec, loop=True): return lambda f: CLIPS.__setitem__(name, (sec, loop, f)) or f
TUCK = {0: (13, 5.6, 16), 1: (8.6, 7.4, 33)}; FOLD, FOLD_E = A(8.2, 8.4, -21), A(13, 6, -23.4)
def breathe(p, t, k=1.): p.belly += A(.9 * sn(t) * k, 0, 0); p.at += A(0, .18 * sn(t - .1) * k, 0)
def feelers(p, t, w=1., both=0.):
    p.feel["L"] += A(5 * sn(t) * w + both, 7 * sn(t * 2 + .2) * w, 0); p.feel["R"] += A(5 * sn(t + .37) * w + both, 7 * sn(t * 2 + .71) * w, 0)
@clip("stand", 5.2)
def stand(t):
    p = P(); u = t / 5.2; breathe(p, u * 2); feelers(p, u); p.body += A(0, 0, .8 * sn(u)); p.head += A(0, 0, -.8 * sn(u - .04)); p.jaw = 3 * max(0, sn(u * 2 - .3)); return p
@clip("watch", 7.4)
def watch(t):
    """nothing moves but the head and the feelers: it looks, holds, leans to see better, and looks back"""
    p = P(); y = path(t, (0, 0), (.7, 0), (.88, 24), (2.5, 24), (2.7, -19), (4.6, -19), (4.8, 0), (7.4, 0)); r = path(t, (0, 0), (1.5, 0), (1.75, 11), (2.4, 11), (2.7, 0), (3.4, 0), (3.7, -10), (4.5, -10), (4.8, 0), (7.4, 0)); x = path(t, (0, 0), (.7, 0), (.9, -7), (4.7, -7), (5.2, 5), (6.6, 5), (7.2, 0), (7.4, 0)); p.head = A1([x, y, r])
    late = path(t, (0, 0), (.85, 0), (1.1, 16), (2.7, 16), (3, -14), (4.8, -14), (5.2, 0), (7.4, 0)); f = path(t, (0, 0), (.8, 0), (1.3, 14), (4.8, 14), (5.6, 0), (7.4, 0)); q = 3.2 * sn(t * 2.1) * (1 if 1 < t < 5 else .3) * go(t, 0, .5) * (1 - go(t, 6.9, 7.4))
    for k, e in (("L", 1), ("R", -1)): p.feel[k] += A(f + q * e, e * late * .5 - f * .9, 0)
    return p
def feet(p, u, reach, duty, high, order, turn=0.):
    """order: when each foot sets off, in turns of the stride. The foot stays where it is while it is down"""
    lift = {}
    for (i, k), ph in order.items():
        v = (u + ph) % 1; f = p.foot[i, k]
        if v < duty: s = .5 - v / duty; h = 0
        else: w = (v - duty) / (1 - duty); s = -.5 + sm(w * 1.0); h = math.sin(math.pi * w) ** .8
        if turn: a = math.radians(turn * s); f0 = f.copy(); f[0], f[2] = f0[0] * math.cos(a) + f0[2] * math.sin(a), -f0[0] * math.sin(a) + f0[2] * math.cos(a)
        else: f[2] -= s * reach
        f[1] += h * high; lift[i, k] = h
    return lift
WALK = {(1, "L"): 0, (0, "L"): .25, (1, "R"): .5, (0, "R"): .75}
@clip("walk", 1.0)
def walk(t):
    p = P(); l = feet(p, t, 15, .68, 4.6, WALK); s = sum(v * (1 if k == "R" else -1) for (i, k), v in l.items()); d = sn(t); p.at += A(0, .35 * sn(2 * t + .1) - .3, 0); p.body += A(.7 * sn(2 * t), 2.2 * d, 1.5 * sn(t + .15)); p.belly += A(1.0 * sn(2 * t - .2), -3.6 * sn(t - .08), 0); p.head += A(-.7 * sn(2 * t), -2.2 * d, -1.5 * sn(t + .15))
    for k, e in (("L", 0), ("R", .5)): q = sn(t + e); p.arm[k] = p.arm[k] + A(0, .7 + .8 * q, 1.6 * q); p.feel[k] += A(4 + 6 * sn(t + e + .2), 5 * sn(t + e), 0)
    p.wing["L"] = A(0, 1.2 * sn(t - .12), .6 * sn(2 * t)); p.wing["R"] = A(0, 1.2 * sn(t + .38), .6 * sn(2 * t)); return p
@clip("turn", .9)
def turn(t):
    p = P(); u = t / .9; feet(p, u, 0, .66, 3.6, WALK, 26); p.body += A(0, 2.4 * sn(u), 1. * sn(u + .2)); p.head += A(0, 6 - 2.4 * sn(u), 0); p.belly += A(0, -5 + 2 * sn(u - .1), 0); feelers(p, u, .7); p.at += A(0, .25 * sn(2 * u) - .2, 0); return p
@clip("strike", .8, False)
def strike(t):
    """the trap: gather, then out in two pictures with the shins wide open, shut on what is there, hold, and draw it in"""
    p = P(); back = path(t, (0, 0), (.13, 1), (.23, -1), (.42, -.85), (.8, 0)); p.at = A(0, -1.3 * max(0, back) - .5 * max(0, -back), 2.8 * max(0, back) + 5. * min(0, back)); p.body = A(-2.5 * back, 0, 0); p.head = A(path(t, (0, 0), (.1, -8), (.24, 9), (.42, 6), (.8, 0)), 0, 0); p.jaw = path(t, (0, 0), (.12, 20), (.32, 24), (.44, -7), (.54, 10), (.64, -6), (.8, 0)); r, e = A1(G.ARM[2]), A1(G.ARM[1])
    for k in "LR": p.arm[k] = A(0, 0, 0) + path3(t, (0, r), (.13, A(7.4, 11, -19)), (.22, A(12.5, 10, -37)), (.30, A(3.6, 9.4, -30)), (.46, A(3.8, 9.2, -28.6)), (.8, r)); p.elbow[k] = path3(t, (0, e), (.13, A(16, 14, -14)), (.22, A(19, 19, -20)), (.30, A(17, 12, -22)), (.46, A(16, 12, -20)), (.8, e)); p.feel[k] += A(-26 * path(t, (0, 0), (.13, 1), (.5, 1), (.8, 0)), 0, 0)
    w = path(t, (0, 0), (.13, .4), (.24, 1), (.8, 0)); p.wing["L"] = A(1, 5 * w, 3 * w); p.wing["R"] = A(1, 5 * w, 3 * w); p.belly = A(3 * back, 0, 0); return p
def path3(t, *k):
    for (a, u), (b, v) in zip(k[:-1], k[1:]):
        if t <= b: return u + (v - u) * go(t, a, b)
    return k[-1][1]
@clip("call", 2.4, False)
def call(t):
    """the wings rise a little and rub flat over each other, three strokes, each a shiver; the wood goes quiet, and it listens"""
    p = P(); e = go(t, 0, .3) * (1 - go(t, 1.85, 2.35)); s = sum(math.exp(-((t - c) / .17) ** 2) for c in (.55, 1.05, 1.55)); shiver = math.sin(2 * math.pi * 5 * t) * s
    for k, d in (("L", 1), ("R", -1)): p.wing[k] = A(6 * e, 9 * e + d * 6. * shiver, 3 * e + 1.2 * s); p.feel[k] += A(-14 * e + 3 * shiver, 6 * e, 0)
    p.at = A(0, -2.2 * e + .25 * shiver, 0); p.body = A(-3 * e, 0, 0); p.belly = A(-5 * e + 1.2 * shiver, 0, 0); p.head = A(4 * e + 6 * go(t, 1.7, 1.85) * (1 - go(t, 2.1, 2.4)), 10 * go(t, 1.72, 1.84) * (1 - go(t, 2.1, 2.4)), 0); return p
def airborne(p, k, late=1.):
    p.held = k; p.hold = TUCK; r, e = A1(G.ARM[2]), A1(G.ARM[1])
    for s in "LR": p.arm[s] = r + (FOLD - r) * k; p.elbow[s] = e + (FOLD_E - e) * k; p.feel[s] += A(-8 * late, -46 * late, 0)
SPREAD = dict(lift=9., twist=-4., tip=6.)
def spread(p, k): p.open = k; p.lift = SPREAD["lift"] * k; p.twist = SPREAD["twist"] * k; p.tip = SPREAD["tip"] * k
@clip("open", .6, False)
def open_(t):
    """in the air: legs push away behind, the wings swing out from the shoulder, the coloured pair after the fore pair, and pass their place a little"""
    p = P(); k = .8 + .2 * go(t, 0, .3); airborne(p, k, .5 + .5 * go(t, .1, .55)); o = path(t, (0, 0), (.3, 1.05), (.44, .97), (.6, 1)); spread(p, o); p.open = min(o, 1.04); p.hindlag = .28 * (1 - go(t, .3, .6)); p.lift += 16 * math.sin(math.pi * go(t, 0, .42)); p.tip += -9 * math.sin(math.pi * go(t, .1, .5)); p.body = A(-13 * math.sin(math.pi * go(t, 0, .6)) - 2 * go(t, .3, .6), 0, 0); p.head = A(9 * math.sin(math.pi * go(t, .04, .6)) + 1 * go(t, .3, .6), 0, 0); p.belly = A(7 * math.sin(math.pi * go(t, .05, .6)), 0, 0); return p
@clip("glide", 4.8)
def glide(t):
    """nearly still: one slow correction to each side, tips that give, the belly steers"""
    p = P(); u = t / 4.8; airborne(p, 1); spread(p, 1); r = sn(u) + .35 * sn(2 * u + .2); p.body = A(-2 + .7 * sn(2 * u), 0, 2.6 * r); p.at = A(0, .5 * sn(u + .2), 0); p.head = A(1 - .7 * sn(2 * u), 3 * sn(u + .12), -2.6 * r); p.belly = A(1.1 * sn(2 * u - .1), -3.4 * sn(u - .1), 0); p.tip += 1.6 * sn(2 * u - .15) + .5 * sn(7 * u); 
    for k, e in (("L", 1), ("R", -1)): p.wing[k] = A(0, 0, -1.3 * e * sn(u - .06) + .8 * sn(2 * u - .1)); p.feel[k] += A(2.5 * sn(3 * u + .2 * e), 2 * sn(4 * u + .3 * e), 0)
    return p
@clip("hop", .5)
def hop(t):
    """a jump with the wings shut"""
    p = P(); airborne(p, .8, .5); p.lift = 3; p.tip = 2 + 1.2 * sn(2 * t); p.body = A(-5, 0, 0); p.head = A(4, 0, 0); return p
@clip("land", .8, False)
def land(t):
    """the wings brake, the feet reach down and forward, the body sinks into them; then the wings close, the coloured pair first"""
    p = P(); k = 1 - go(t, 0, .2); airborne(p, k, 1 - go(t, .1, .5)); o = path(t, (0, 1), (.2, 1), (.62, 0), (.8, 0)); spread(p, o); p.lift += 20 * math.sin(math.pi * go(t, 0, .5)); p.twist += -10 * math.sin(math.pi * go(t, 0, .4)); p.tip += -10 * math.sin(math.pi * go(t, .06, .5)); q = path(t, (0, 0), (.14, .25), (.26, 1), (.5, .3), (.8, 0)); p.at = A(0, -3.4 * q, -1.2 * q); p.body = A(path(t, (0, -2), (.14, -10), (.3, 3), (.55, 0), (.8, 0)), 0, 0); p.head = A(path(t, (0, 1), (.14, 8), (.34, -5), (.6, 0), (.8, 0)), 0, 0); p.belly = A(path(t, (0, 0), (.16, 5), (.36, -4), (.62, 0), (.8, 0)), 0, 0)
    if k == 0: return p
    return p
def table(name):
    sec, loop, f = CLIPS[name]; n = int(round(sec * FPS)); T = np.arange(n + 1) / FPS; T[-1] = sec; o = {}; last = {}
    for t in T:
        for b, v in bones(f(t)).items(): r = near(A1(v[0]), last.get(b, A(0, 0, 0))); last[b] = r; q = o.setdefault(b, ([], [], [])); q[0].append(r); q[1].append(A(0, 0, 0) if v[1] is None else v[1]); q[2].append(v[2] if len(v) > 2 else 1.)
    return T, o
def write(out, m):
    an = {}; count = {}; r = lambda v, k: [round(float(x) + 0., k) for x in v]; key = lambda t: f"{t:g}" if t else "0.0"
    for name, (sec, loop, f) in CLIPS.items():
        T, o = table(name); B = {}
        for b, (R, S, K) in o.items():
            R, S, K = np.array(R), np.array(S), np.array(K)[:, None]; c = {}; near_ = b[:4] in ("wing", "hind")
            if np.abs(R).max() > .06: i = thin(T, R, .12 if near_ else .3 if b[:3] in ("leg", "foo") else .4); c["rotation"] = r(R[0], 2) if len(i) == 2 and np.abs(R[0] - R[-1]).max() < .05 else {key(round(T[j], 3)): r(R[j], 2) for j in i}
            if np.abs(S).max() > .02: i = thin(T, S, .05); c["position"] = {key(round(T[j], 3)): r(S[j], 2) for j in i}
            if np.abs(K - 1).max() > .01: i = thin(T, K, .03); c["scale"] = {key(round(T[j], 3)): [round(float(K[j, 0]), 2), 1, 1] for j in i}
            if c: B[b] = c
        an[f"animation.qol_gigatitan.{name}"] = {**({"loop": True} if loop else {"loop": "hold_on_last_frame"}), "animation_length": sec, "bones": B}; count[name] = sum(len(v) if isinstance(v, dict) else 1 for c in B.values() for v in c.values())
    an["animation.qol_gigatitan.walk"]["anim_time_update"] = "variable.step / 1.38"      # 15 units of ground while a foot is down for .68 of the stride
    # the dark false pupil slides to the side of the camera; the whole body leans into a turn in the air
    ey, ez = G.ER @ A(0, 1, 0), G.ER @ A(0, 0, -1); f = {}
    for k, e in (("L", 1), ("R", -1)):
        u, v = f"math.clamp((variable.cam * {e} + 66.0) / 55.0, -1.0, 1.0)", "math.clamp(-query.rotation_to_camera(0) / 45.0, -1.0, 1.0)"; f["pupil" + k] = {"position": [f"{u} * {ez[i] * 1.0 * (e if i == 0 else 1):.3f} + {v} * {ey[i] * .8 * (e if i == 0 else 1):.3f}" for i in range(3)]}
    an["animation.qol_gigatitan.eyes"] = {"loop": True, "bones": f}
    an["animation.qol_gigatitan.bank"] = {"loop": True, "bones": {"body": {"rotation": [0, 0, "math.clamp(query.yaw_speed * 0.12, -16.0, 16.0)"]}}}
    (out / "gigatitan.animation.json").write_text(json.dumps({"format_version": "1.8.0", "animations": an}, indent=1)); print("keys", count, "KB", round((out / "gigatitan.animation.json").stat().st_size / 1000))
def pupils(yaw, pitch):
    """what the clip `eyes` gives for a camera seen from the picture's yaw (0 looks at the face, 90 at the animal's left) and pitch"""
    o = {}; ey, ez = G.ER @ A(0, 1, 0), G.ER @ A(0, 0, -1); cam = -((yaw + 180) % 360 - 180)
    for k, e in (("L", 1), ("R", -1)): u = np.clip((cam * e + 66) / 55, -1, 1); v = np.clip(pitch / 45, -1, 1); o["pupil" + k] = {"position": (ez * 1.0 * u + ey * .8 * v) * A(e, 1, 1)}
    return o
