"""The whole fight as a film, as the player on top of Babel sees it. A mock drawing: nothing here has been opened in the game.
python3 fight.py A B     pictures A..B-1 to SCRATCH/frames (those that exist are left alone, so it can be stopped and go on)      python3 fight.py join    -> SCRATCH/fight.mp4
python3 fight.py sheet   contact sheet of every 20th picture that is there -> SCRATCH/sheet.png                                      python3 fight.py plan    the shots, their first picture and length
SMALL=1 before it: a quick rough pass (426x240, own folder). LIGHT=1: the simple bodies of bake.py. FILM_OLD=1: do not build bodies again because flesh.py has changed
A shot is a function f(i) -> dict(w=[World...], cam=Cam, ...); SHOTS says which come and how long. Moves come from attacks.py, the post from gibbet.py, what ends a phase from ends.py"""
import os, sys, math, pickle, subprocess, time
import engine as E, ends as N
from engine import np, World, Mesh, Cam, boxes, along, F4
from moves import *
import attacks as A, gibbet as GB, phases as PH
LIGHT, SMALL = bool(os.environ.get("LIGHT")), bool(os.environ.get("SMALL")); FPS = 20; SIZE, SS, MAP = ((426, 240), 1, 384) if SMALL else ((854, 480), 2, 768); NAME = ("_light" if LIGHT else "") + ("_small" if SMALL else ""); OUT = E.SCRATCH / f"frames{NAME}"; OFF = V(0, 0, -24)          # he fights in front of the post
def body(ph): return E.cast(ph, LIGHT and ph > 0)
# ---- poses: everything is worked out once and kept
def mixed(M, a, b, w, H=None):
    """between two poses, joint by joint; H: where the hips are"""
    P = Pose(M.S)
    for n in M.S.names():
        par = M.S[n]["par"]; loc = lambda Q: (Q.R[par].T @ Q.R[n]) if par else Q.R[n]; [q.need(n) for q in (a, b)]; r = between(loc(a), loc(b), w)
        if par is None: P.root(n, r, a.H[n] * (1 - w) + b.H[n] * w if H is None else H)
        else: P.turn(n, r)
    ja, jb = getattr(a, 'jaw', (0, 0)), getattr(b, 'jaw', (0, 0)); P.jaw = tuple(x * (1 - w) + y * w for x, y in zip(ja, jb)); return P
def moved(P, d): Q = Pose(P.S); Q.R, Q.H = dict(P.R), {k: v + d for k, v in P.H.items()}; Q.jaw = getattr(P, 'jaw', (0, 0)); return Q
def carry(M, F, loop=False):
    """the same poses on the body of another phase; what hangs from it hangs anew"""
    ropes = {b for c in M.B.chains for b in c}; out = []
    for P in F: Q = Pose(M.S); keep = [n for n in M.S.names() if n in P.R and n not in ropes]; Q.R, Q.H = {n: P.R[n] for n in keep}, {n: P.H[n] for n in keep}; Q.jaw = getattr(P, "jaw", (0, 0)); out.append(Q)
    return Strands(M.S, M.B.chains, damp=.93, weight=.42, floor=.5).run(out, loop, sub=3)
FREE, LAND = 34, 45
def tears(M, home, n=74):
    """alive again and nailed to a post: he throws himself about, kicks, rips both wrists off the hilt, drops, takes the ground with all fours and rises"""
    g = lambda i, a, p, q: a * math.sin(2 * math.pi * i / p + q); hang = GB.hung(M, 0, 0); base = hang.H["hips"] - M.S["hips"]["head"]; W = {"R": hang.H["handR"].copy(), "L": hang.H["handL"].copy()}; al = {q: (V(.2 if q == "R" else -.2, .95, -.1), V(0, .1, 1)) for q in "RL"}; out = []
    crouch = M.body((0, -13, 2 + OFF[2]), (-30, 0, 0), (-8, 0, 0), (-6, 0, 0), (12, 0, -14), 30); [M.leg(crouch, q, M.S["foot" + q]["head"] + (k * 4, 0, OFF[2] + (4 if k < 0 else -2)), 0, -k * 18, 0) for q, k in (("R", -1), ("L", 1))]; [M.planted(crouch, q, V(k * 21, 0, -26 + OFF[2]), 6, "knuckles", yaw=-k * 14) for q, k in (("R", -1), ("L", 1))]; home = moved(home, OFF); last = None
    for i in range(n):
        if i <= FREE:
            a = ease(i, 0, 5) * (.55 + .45 * ease(i, 8, 30)); beat = math.sin(i * .92) ** 3; P = M.body(base + V(g(i, 3.4, 11, 0), g(i, 2.4, 7, 1) + 3 * ease(i, 24, 33), -5 * a - 5 * ease(i, 26, FREE)), (7 - 18 * a + 16 * a * beat, g(i, 20, 13, .4) * a, g(i, 13, 9, 0) * a), (5 - 10 * a, g(i, 9, 11, 1) * a, 0), (8 + 12 * a * beat, g(i, 15, 9, 2) * a, 0), (-20 + 36 * a + g(i, 24, 8, 1) * a, g(i, 34, 10, 0) * a, g(i, 24, 7, 2) * a - 10), 6 + 38 * a * (.6 + .4 * math.sin(i * 1.1)))
            for q, k in (("R", -1), ("L", 1)): M.arm(P, q, W[q] + (0, 0, -1.6 * a), al[q], mixh("claw", "splay", .5 + .5 * math.sin(i * .9 + k)), (k, 0, -.4)); M.leg(P, q, P.seat("thigh" + q) + (k * (5 + 5 * a * math.sin(i * .55)), -23 + 7 * a * math.sin(i * .75 + 2 * k), -2 - 9 * a * math.sin(i * .75 + 1.4 * k)), 20, -k * 10, 0)
            M.eyes(P, (0, 18, -110)); last = P
        elif i <= LAND: u = (i - FREE) / (LAND - FREE); h0, h1 = last.H["hips"], crouch.H["hips"]; H = h0 * (1 - u) + h1 * u; H[1] = h0[1] + (h1[1] - h0[1]) * u * u + 9 * u * (1 - u); P = mixed(M, last, crouch, ease(u, .1, 1), H)
        else: u = ease(i, LAND + 7, n - 1); P = mixed(M, crouch, home, u); P.H = {k: v - (0, 4.0 * math.exp(-((i - LAND - 3) / 2.2) ** 2) * (k not in ("footR", "footL", "metaR", "metaL")), 0) for k, v in P.H.items()} if False else P.H
        out.append(P)
    return M.finish(out, False)
def dying(M, first, n):
    """phase 4: struck, held upright by something; when the flesh is gone he lifts both hands before his eyes"""
    out = []; T = [i / FPS for i in range(n)]
    for t in T:
        a = float(N.sm(t, 0, .5)); b = float(N.sm(t, 4.0, 5.3)); r = 1 - b; tr = r * a * (.8 * math.sin(t * 31) + .6 * math.sin(t * 47)) * (1 - ease(t, 3.4, 4.2)); P = M.body((0, -2.6 + 3.2 * a * r + .3 * math.sin(t * 1.7), 1.5 * a), (-5 + 13 * a * r + tr * .5, 0, 0), (-3 + 6 * a * r, tr, 0), (-3 + 12 * a * r - 4 * b, 0, tr), (-2 + 26 * a * r - 20 * b + tr, 4 * b * math.sin((t - 5) * 1.5), 5 * b + tr), 4 + 34 * a * r + 7 * b)
        for k, e in (("R", -1), ("L", 1)): M.leg(P, k, M.S["foot" + k]["head"] + (e * 2.5, 0, -2 if e < 0 else 3), 0, -e * 12, 4)
        f = P.at("head", h(0, -6, -12)); tw = .5 + .5 * math.sin(t * 2.1); wl = V(24, 21, -13) * (1 - a) + V(33, 34 + tr, -8) * a; wl = wl * r + (f + V(9.5, -15.5, -9)) * b; wr = V(-24, 24, -13) * (1 - a) + V(-32, 30 + tr, -8) * a; wr = wr * r + (f + V(-10.5, -16.5, -8)) * b
        M.arm(P, "L", wl, (unit(V(.35, -.3 + .5 * a, -.7) * r + V(-.18, 1, -.10) * b), unit(V(.5, .5, -.5) * r + V(.25, .1, -1) * b)), ripple(mixh("splay", "rest", b), t * .7, 9 + 9 * b), (.9, -.2, .5)); PH.sword(M, P, wr, V(.22 - .4 * a, .8, -.5) * r + V(.5, .75, .1) * b, V(-.15, -.5, -.6) * r + V(.1, .55, -.7) * b, (-.9, -.1, .5)); M.eyes(P, (0, 40, -90)); out.append(P)
    out = [mixed(M, first, P, ease(i, 0, 9)) if i < 9 else P for i, P in enumerate(out)]; return M.finish(out, False)
RUN = 104; SPD = 1.75
def track(M, F, n=RUN):
    """phase 2 once round the post, uneven: the walk of attacks.py played faster, with two bursts of speed. -> bones for each picture, in his own axes round OFF"""
    c = V(0, 0, 17) - OFF; R0 = float(np.linalg.norm(c)); u = np.linspace(0, 1, n + 1); v = 1 + .30 * np.sin(2 * math.pi * 2.5 * u) + .18 * np.sin(2 * math.pi * 5.3 * u + 1); v *= np.clip(u / .06, .15, 1) * np.clip((1 - u) / .10, .1, 1); s = np.r_[0, np.cumsum(v[:-1])]; s = s / s[-1]; pts = []
    for x in s: a = 2 * math.pi * x; rr = R0 + 15 * math.sin(math.pi * x) ** 2; pts.append(c + V(-math.sin(a) * rr * 1.12, 0, -math.cos(a) * rr))
    pts = np.array(pts); d = np.gradient(pts, axis=0); yaw = np.unwrap(np.arctan2(-d[:, 0], -d[:, 2])); w = np.array([ease(i, 0, 9) * (1 - ease(i, n - 12, n - 1)) for i in range(n + 1)]); full = round(yaw[-1] / (2 * math.pi)) * 2 * math.pi; yaw = np.where(np.arange(n + 1) > n / 2, full + (yaw - full) * w, yaw * w); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; out = []; m = len(F)
    for i in range(n): f = run[i] / 27.0 * 20 % m; P = mixed(M, F[int(f)], F[(int(f) + 1) % m], f % 1); lean = -.10 * w[i]; out.append((P, ry(math.degrees(yaw[i])) @ rz(math.degrees(lean)), pts[i]))
    return out
def turn(B, Q, d): return {n: (Q @ R, Q @ t + d) for n, (R, t) in B.items()}
def pack(x, F):
    """what a move wants drawn beside him: each body once, its bones picture by picture"""
    seen_, meshes, rows = {}, [], []
    for i in range(len(F)):
        row = []
        for q, b in x["more"](i) if "more" in x else []:
            if not len(q): continue
            k = (len(q), q[0].bone, q[-1].bone, round(float(q[0].o.sum()), 3))
            if k not in seen_: seen_[k] = len(meshes); meshes.append(Mesh(q))
            row.append((seen_[k], {n: v for n, v in b.items() if n in meshes[seen_[k]].names}))
        rows.append(row)
    return meshes, rows
def make():
    S = {}; M1, M2, M3, M4 = (body(k) for k in (1, 2, 3, 4)); B = lambda F: [P.bones() for P in F]
    def take(name, M, key=None): F, x = A.ALL[name](M); S[key or name] = dict(F=B(F), side=pack(x, F), hits=x["hits"], travel=x["travel"], swap=x.get("swap")); return F
    idle = take("idle", M1); [take(n, M1) for n in ("long_swipe", "overhead", "lunge", "grab_high")]; take("frenzy", M2); take("grab_low", M2); b = take("burst", M1); S["burst2"] = dict(F=B(carry(M2, b)))
    S["tears"] = dict(F=B(tears(M1, idle[0]))); w = A.ALL["walk"](M2)[0]; T = track(M2, w); home = carry(M2, idle)[0]; T = [(mixed(M2, home, P, ease(i, 0, 8)) if i < 8 else mixed(M2, P, home, ease(i, RUN - 9, RUN - 1)) if i > RUN - 10 else P, Q, d) for i, (P, Q, d) in enumerate(T)]; S["run"] = dict(F=[turn(P.bones(), Q, d) for P, Q, d in T], at=[d for *_, d in T])
    c = take("chain_cast", M3); S["cast0"] = c[0]; S["shade"] = M3.shade if hasattr(M3, "shade") else PH.Shade(M3); s = take("blade_sweep", M4); t = take("chain_throw", M4); S["dying"] = dict(F=B(dying(M4, t[CUT_THROW - 1], 230))); Sm, Bm = man(); S["man"] = (Sm, Mesh(Bm.quads)); Sh = S["shade"]; Sh.B.occ, Sh.B.grid, Sh.B.last = [], None, None; [setattr(q, "f", None) for q in Sh.B.quads]; return S
CUT_THROW = 104
_S = {}
def show(): 
    if not _S:
        import hashlib; k = hashlib.md5((E.key("attacks.py", "moves.py", "phases.py", "gibbet.py", "flesh.py") + str(LIGHT) + Path(__file__).read_text().split("# ---- the shots")[0]).encode()).hexdigest()[:10]; _S.update(E.kept("show", k, make)); _S.update({f"M{i}": body(i) for i in range(5)}); G = Mesh(GB.post().quads); mid = G.o + (G.eu + G.ev) / 2; pin = (mid[:, 2] < GB.FRONT - 1.2) & (mid[:, 1] > GB.WRIST["R"][1] - 34); _S["post"], _S["bare"] = G.pose(GB.POST), G.pose(GB.POST, ~pin); _S["eye"] = GB.Eye(_S["M0"]); e = Mesh(_S["eye"].B.quads); e.glow[:] = 1.0; _S["eyemesh"] = e
    return _S
def him(k, B, tex=None): return show()[f"M{k}"].mesh.pose(B, tex=tex)
def side(c, i, skip=()): m, r = show()[c]["side"]; return [m[j].pose(b) for j, b in r[i] if j not in skip]
def fig(at, yaw=180, phase=0.0, run=0.0):
    """the player, seen from outside"""
    Sm, m = show()["man"]; Q = Pose(Sm); Q.root("man", ry(yaw) @ rx(-8 * run), V(*at) + (0, 9, 0)); a = 42 * run * math.sin(phase); [Q.turn(n, rx(k * a)) for n, k in (("legA", 1), ("legB", -1), ("armA", -1), ("armB", 1))]; Q.turn("skull", rx(14)); return m.pose(Q.bones())
def memo(k, f):
    if k not in _S: _S[k] = f()
    return _S[k]
# ---- the shots. i: picture in the shot; T: seconds since the film began. A shot says what is drawn, from where, and what the sky does
STRIKES = (24, 46, 66, 84); EYE_OPEN, WAKE, SMITE = 108, 116, 156
def hand(T, k=1.0): return V(.8 * math.sin(T * .9) + .4 * math.sin(T * 2.1), .5 * math.sin(T * 1.3), .5 * math.sin(T * .7)) * k          # held by a calm hand
def player(T, look=(0, 36, -20), z=-120, x=0, fov=56): return Cam(V(x, 17.6, z) + hand(T), V(*look) + hand(T + 5, .6), fov)
def hang(i, T):
    S = show(); t = i / FPS; w = ease(i, WAKE, WAKE + 26); look = V(0, 18, -110); P = GB.hung(S["M0"], t, w, look); lit_ = [i - s for s in STRIKES]; k = ease(i, EYE_OPEN, SMITE); d = dict(w=[S["post"], him(0, P.bones())], fires=[0 if a < 1 else 1 + .9 * math.exp(-a / 5) for a in lit_], bolts=[], cam=Cam(V(0, 17.6, -122 + 26 * k) + hand(T), V(0, 58 + 30 * k, 2) + hand(T + 5, .6), 66 - 14 * k))
    for j, a in enumerate(lit_):
        if 0 <= a < 9: d["bolts"].append(((E.FIRES[j][0], 5, E.FIRES[j][1]), a, j * 9 + 1, 2.4))
    if i > EYE_OPEN: o = ease(i, EYE_OPEN, EYE_OPEN + 6); B = S["eye"].at(P, look, o); d["w"].append(S["eyemesh"].pose(B)); c = P.at("head", S["eye"].c); d["sprites"] = [(c, V(120, 84, 14) * o * (.85 + .15 * math.sin(i * .5)), 3.0), (c, V(46, 30, 5) * o, 11)]
    return d
def torn(i, T):
    S = show(); F = S["tears"]["F"]; j = min(i, len(F) - 1); W = [S["post"] if i <= FREE else S["bare"], him(1, F[j])]; k = ease(i, FREE - 4, LAND); d = dict(w=W, cam=Cam(V(0, 17.6, -96 - 24 * k) + hand(T), V(0, 88 - 52 * k, 2 - 22 * k) + hand(T + 5, .6), 52 + 4 * k), bolts=[((0, 124, 14), i + 4, 77, 5.0)] if i < 7 else [], white=max(0, 1 - i / 6) ** 1.2)
    if FREE <= i < FREE + 24: a = (i - FREE) / FPS; g = np.random.default_rng(8); n = 90; v = g.normal(size=(n, 3)) * (22, 16, 14) + (0, 14, -30); x = V(0, 116, 8) + v * a - np.array((0, 62 * a * a, 0)); W.append(boxes(x, g.uniform(.2, .7, n), np.array(((120, 12, 14), (74, 52, 32)))[g.integers(0, 2, n)]))
    d["shake"] = 1.4 * (i < FREE) * ease(i, 0, 6) + 4.5 * N.sm(i, LAND - 1, LAND) * math.exp(-max(0, i - LAND) / 5); W.append(ring(V(0, 0, -30), i - LAND)); return d
def ring(at, a, n=70, col=(120, 110, 98), sp=62, seed=1):
    """dust and chips thrown from where something heavy came down"""
    if not 0 <= a < 18: return None
    t = a / FPS; g = np.random.default_rng(seed); u = g.uniform(0, 6.3, n); v = g.uniform(.4, 1, n) * sp; up = g.uniform(8, 34, n); return boxes(np.stack((at[0] + np.cos(u) * (6 + v * t), np.maximum(.3, .4 + up * t - 60 * t * t), at[2] + np.sin(u) * (6 + v * t)), 1), g.uniform(.3, 1.1, n) * (1 - t / .9), col)
def one(name, first=0, k=1, cam=None, man_=None):
    """a move of attacks.py from its picture `first` on, on the ground before the post"""
    if hasattr(cam, 'first'): cam.first = first
    def f(i, T):
        S = show(); c = S[name]; F = c["F"]; j = min(i + first, len(F) - 1); W = [S["bare"], him(k, F[j]).shift(OFF)] + [q.shift(OFF) for q in side(name, j)]; d = dict(w=W, cam=cam(i, T) if cam else player(T), shake=0.0)
        for h_ in c["hits"]:
            a = j - h_["frame"]; low = h_["at"][1] < 9
            if 0 <= a < 18 and low: d["shake"] = max(d["shake"], 3.2 * math.exp(-a / 4)); W.append(ring(V(*h_["at"]) * (1, 0, 1) + OFF, a, 46))
        if man_: W.append(man_(j).shift(OFF))
        return d
    return f
def beside(eye, look, fov=50): return lambda i, T: Cam(V(*eye) + hand(T), V(*look) + hand(T + 5, .5), fov)
def close(name, k, cut, wide, eye=(46, 6, -34), look=(0, -2, -4), fov=46, back=9999):
    """from picture `cut` of a move to `back` the camera is near his face, and goes with it slowly; otherwise the view `wide`"""
    def cam(i, T):
        j = i + cam.first
        if not cut <= j < back: return wide(i, T)
        F = show()[name]["F"]; stance(k); pt = lambda B: B["head"][0] @ h(0, -5, -9) + B["head"][1]; c = np.mean([pt(F[min(len(F) - 1, max(cut, a))]) for a in range(j - 8, j + 9)], 0) + OFF; return Cam(c + V(*eye) + hand(T, .7), c + V(*look) + hand(T + 5, .4), fov)
    cam.first = 0; return cam
def dodge(j, name="overhead"):
    """he stood where the fist comes down, and is no longer there"""
    h_ = show()[name]["hits"][0]; f = h_["frame"]; u = float(N.sm(j, f - 13, f + 1)); p = V(h_["at"][0], 0, h_["at"][2] + 11 + min(0, float(np.ravel(show()[name]["travel"][f])[-1]))); return fig(p + V(20 * u, 6 * math.sin(math.pi * u), -13 * u), 180 + 50 * u * (1 - u) * 4 * .5, j * .9, math.sin(math.pi * u))
def bursts(first=26):
    def f(i, T):
        S = show(); sw = S["burst"]["swap"]; j = i + first; new = j >= sw; F = S["burst2" if new else "burst"]["F"]; W = [S["bare"], him(2 if new else 1, F[min(j, len(F) - 1)]).shift(OFF)]; a = (j - sw) / FPS
        if new: W += [w.shift(OFF) for w in memo("scraps", lambda: N.Burst(S["M1"], S["burst"]["F"][sw])).at(a + .02)]
        return dict(w=W, cam=player(T, z=-116), bolts=[((0, 58, -22), j - sw + 2, 41, 3.6)] if sw - 2 <= j < sw + 6 else [], white=.95 * math.exp(-((j - sw) / 1.5) ** 2), shake=(.9 * ease(j, sw - 26, sw - 6) if not new else 4.0 * math.exp(-(j - sw) / 6)))
    return f
def runs(i, T):
    S = show(); at = S["run"]["at"][i] + OFF; W = [S["bare"], him(2, S["run"]["F"][i]).shift(OFF)]; s = [S["run"]["at"][min(RUN - 1, max(0, i + k))] + OFF for k in range(-3, 4)]; m = np.mean(s, 0); return dict(w=W, cam=player(T, (m[0] * .72, 33, m[2] * .5), -104, fov=52), shake=.5)
def falls(i, T):
    S = show(); F = memo("fall2", lambda: N.Fall(S["M2"], S["run"]["F"][-1], 1, S["run"]["F"][-2])); t = i / FPS - .15; L = F.land; return dict(w=[S["bare"], F.at(t).shift(OFF)] + [q.shift(OFF) for q in (F.dust(t),) if q is not None], cam=player(T, (0, 34 - 16 * ease(i, 8, 40), -26), -112), shake=2.6 * (t > L) * math.exp(-max(0, t - L) * 6))
def gathers(i, T):
    S = show(); t = i / FPS; F2 = memo("fall2", lambda: N.Fall(S["M2"], S["run"]["F"][-1], 1, S["run"]["F"][-2])); G = memo("gather", lambda: N.Gather(S["M3"], N.Fall(S["M3"], S["run"]["F"][-1], 1), S["shade"])); W = [S["bare"]]
    if t < 1.6: W.append(F2.at(4 + t, down=lambda X: 18 * N.sm(t - np.hypot(X[:, 0], X[:, 2]) / 60, .3, 1.0)).shift(OFF))
    p = G.pool(t); return dict(w=W + [q.shift(OFF) for q in G.at(S["cast0"], t, t)], pool=(0, OFF[2], p[2]), cam=player(T, (0, 18 + 17 * ease(i, 20, 60), -26), -112), dim=1 - .25 * ease(i, 0, 14))
def shaded(f):
    def g(i, T): d = f(i, T); d["pool"] = (0, OFF[2], 34); d["dim"] = .82; return d
    return g
def falls3(i, T):
    S = show(); B = S["chain_cast"]["F"]; F = memo("fall3", lambda: N.Fall(S["M3"], B[CAST_END], 7, B[CAST_END - 1], legs=False)); t = i / FPS - .05; Sh = S["shade"]; q = 1 - ease(i, 0, 9); T_ = Sh.at(S["cast0"], T); W = [S["bare"], F.at(t).shift(OFF)] + [z.shift(OFF) for z in (F.dust(t),) if z is not None]
    if q > .02: m = memo("shmesh", lambda: Mesh(Sh.B.quads)); W.append(m.pose({k: (R @ np.diag((1, q, 1)), p) for k, (R, p) in T_.items() if k.startswith("stilt")}).shift(OFF))          # they let go and sink back
    return dict(w=W, pool=(0, OFF[2], 34 - 6 * ease(i, 0, 20)), cam=player(T, (0, 34 - 15 * ease(i, 6, 34), -26), -112), shake=2.2 * (t > F.land) * math.exp(-max(0, t - F.land) * 6), dim=.82)
def rises(i, T):
    S = show(); t = i / FPS; F = memo("fall3", lambda: N.Fall(S["M3"], S["chain_cast"]["F"][CAST_END], 7, S["chain_cast"]["F"][CAST_END - 1], legs=False)); W = [S["bare"]] + [q.shift(OFF) for q in N.rise(S["M4"], S["blade_sweep"]["F"][0], t)]
    if t < 1.2: W.append(F.at(4 + t, down=lambda X: 18 * N.sm(t - np.hypot(X[:, 0], X[:, 2]) / 80, .05, .7)).shift(OFF))
    return dict(w=W, pool=(0, OFF[2], (28 + 8 * ease(t, 0, 1.2)) * (1 - ease(t, 3.2, 4.2))), cam=player(T, (0, 20 + 18 * ease(t, .2, 1.6), -26), -118), shake=1.1 * ease(t, .2, 1.2) * (1 - ease(t, 1.8, 2.4)), dim=.82 + .18 * ease(t, 2, 3.4))
def whole_hilt(D, S):
    """the hilt that stays behind is the full one, close to the eye as it is"""
    if LIGHT: D.loot = N.Death(E.cast(4), S["M0"]).loot
    return D
def dies(i, T):
    S = show(); t = i / FPS; D = memo("death", lambda: whole_hilt(N.Death(S["M4"], S["M0"]), S)); F = S["dying"]["F"]; j = min(i, len(F) - 1); W = [S["bare"]] + [q.shift(OFF) for q in D.at(F[j], t, F[min(len(F) - 1, int(D.drop_at() * FPS))])]; b = ease(t, 3.6, 5.4); e = ease(t, D.EYE + .1, D.EYE + 1.6); loot = D.loot(F[min(len(F) - 1, int(D.drop_at() * FPS))]); at = loot.X[-1][loot.names.index('hilt')] + OFF; return dict(w=W, cam=Cam(V(0, 17.6, -116 + 24 * b - 8 * e) + hand(T), V(0, 34 + 6 * b, -26) * (1 - e) + (at + V(0, 5, 0)) * e + hand(T + 5, .6), 56 - 8 * b - 18 * e), shake=1.3 * (1 - ease(t, 2.5, 4)) * ease(t, 0, .4), fires=[1 - .35 * ease(t, 6.4, 8)] * 4, dim=1 - .22 * ease(t, 6.4, 8.4))
CAST_END = 94
SHOTS = [("he hangs on his post, four bolts, four fires, one eye", hang, SMITE), ("the great bolt: alive, he tears free", torn, 74), ("idle", one("idle", cam=lambda i, T: player(T, (0, 36, -24), -100, 0, 54)), 34), ("the long swipe", one("long_swipe", 4, cam=lambda i, T: player(T, (0, 33, -26), -112, 6, 54)), 74), ("overhead, seen from the side", one("overhead", 12, cam=beside((-84, 20, -96), (4, 32, -48), 56), man_=dodge), 62), ("he leaps from far away", one("lunge", 8, cam=beside((96, 19, -112), (0, 28, -62), 58), man_=lambda j: dodge(j, "lunge")), 66),
         ("the grab: strong enough to be eaten", one("grab_high", 22, cam=close("grab_high", 1, 62, beside((66, 22, -112), (-2, 33, -50), 46), (38, 3, -44), (0, -3, 0), 48)), 108), ("the skin bursts", bursts(28), 72), ("phase 2 runs round the post", runs, RUN), ("phase 2 rakes about", one("frenzy", 6, 2, cam=lambda i, T: player(T, (0, 30, -30), -118, -14, 54)), 72), ("the grab: too weak, he takes the head", one("grab_low", 30, 2, cam=close("grab_low", 2, 66, beside((66, 22, -112), (-2, 33, -50), 46), (56, -4, -58), (0, -2, 0), 50)), 140), ("he falls apart", falls, 60),
         ("the shadow picks him up", gathers, 74), ("phase 3 throws the chain", shaded(one("chain_cast", 6, 3, beside((-84, 22, -132), (-2, 33, -60), 58))), CAST_END - 6), ("he falls apart again", falls3, 48), ("the shadow takes his shape", rises, 80), ("the sweep of the blade", one("blade_sweep", 8, 4, lambda i, T: player(T, (0, 36, -26), -112, 0, 54)), 70), ("the hook", one("chain_throw", 26, 4, beside((84, 23, -128), (0, 32, -58), 56)), CUT_THROW - 26), ("the flesh goes, he sees his hands, he is erased; the hilt stays", dies, 262)]
START = np.cumsum([0] + [n for *_, n in SHOTS]); END = int(START[-1])
def shoot(f):
    k = int(np.searchsorted(START, f, "right") - 1); T = f / FPS; d = SHOTS[k][1](f - int(START[k]), T); on = d.get("fires", [1] * 4); W = E.ruins() + sum((E.campfire(i, T, on[i]) for i in range(4)), []) + d["w"]; La = [E.fire(x, z, E.flicker(i, T) * on[i]) for i, (x, z) in enumerate(E.FIRES) if on[i] > 0] + [E.moon()]; sky = 0.0
    for to, a, seed, w in d.get("bolts", ()):                                    # a bolt: two strokes, then dark; its light throws hard shadows
        q = (.75, 1.0, .35, .8, .42, .2, .1, .05, .02, .01, .01, .01)[min(a, 11)]; sky = max(sky, q * min(1.3, .45 + w * .22)); La.append(E.lightning(to[0] * 1.6 - 30, to[2] - 60, q * min(1.5, .5 + w * .25))); a < 5 and a != 2 and W.append(E.bolt(to, seed + a // 3, w * (1 - a * .12)))
    La.append(E.Lamp(d["cam"].eye + V(0, 26, 0), V(.62, .56, .54), 105, shade=0)); cam = d["cam"]; s = d.get("shake", 0.0)
    if s > .02: g = np.random.default_rng(f); a, b = g.uniform(-1, 1, 2) * s * .006; cam.f = E.unit(cam.f + cam.r * a + cam.u * b); cam.r = E.unit(np.cross(cam.f, (0, 1.0, 0))); cam.u = np.cross(cam.r, cam.f)
    dim = d.get("dim", 1.0) * min(1, f / 12) * min(1, (END - 1 - f) / 14); return E.shoot(W, cam, La, SIZE, SS, T, d.get("pool", (0, 0, 0)), sky, d.get("white", 0.0), dim, MAP, d.get("sprites", ()))
def main(a):
    from PIL import Image, ImageDraw
    OUT.mkdir(exist_ok=True)
    if a[0] == "plan": [print(f"{int(s):5d} {int(s) / FPS:6.1f} s {n:4d}  {name}") for s, (name, _, n) in zip(START, SHOTS)]; print(END, "pictures,", END / FPS, "s"); return
    if a[0] == "join": subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(OUT / "%04d.png"), "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(E.SCRATCH / f"fight{NAME}.mp4")], check=True); return
    if a[0] == "sheet":
        st = int(a[1]) if len(a) > 1 else 20; lo, hi = (int(a[2]), int(a[3])) if len(a) > 3 else (0, END); fs = [f for f in range(lo, hi, st) if (OUT / f"{f:04d}.png").exists()]; c = 6; w, h_ = 320, 180; G = Image.new("RGB", (w * c, h_ * -(-len(fs) // c))); d = ImageDraw.Draw(G)
        for i, f in enumerate(fs): G.paste(Image.open(OUT / f"{f:04d}.png").resize((w, h_)), (i % c * w, i // c * h_)); d.text((i % c * w + 4, i // c * h_ + 2), str(f), fill=(255, 255, 255))
        G.save(E.SCRATCH / "sheet.png"); return
    t0 = time.time(); n = 0; step = int(a[2]) if len(a) > 2 else 1
    for f in range(int(a[0]), min(int(a[1]), END), step):
        p = OUT / f"{f:04d}.png"
        if p.exists(): continue
        im = Image.fromarray(shoot(f)); q = p.with_suffix(".tmp"); im.save(q, "PNG"); q.replace(p); n += 1
    print(n, "pictures,", round((time.time() - t0) / max(1, n), 2), "s each", flush=True)
if __name__ == "__main__": main(sys.argv[1:] or ["plan"])
