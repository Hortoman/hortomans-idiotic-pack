"""The fossil Baryonyx into Bedrock files, with a skeleton and four plain moves, so that somebody else can go on from there. One reading at a time: LOOK=mix (or base, heron, pouch, bear, sail).
It uses the way of ../../polished/source/bedrock.py: the animal is drawn anew in every picture, always the same boxes in the same order, and each bone is the rigid turn that best takes its boxes there.
LOOK=... uv run --with pillow --with numpy --with scipy python fossil_bedrock.py [check | film <out.mp4> | sheet <out.png>]          -> ../models/<look>/"""
import math, os, sys
import numpy as np
import fossil as V, bedrock as X, baryonyx_moves as bf          # fossil first: it says where the other two are
F, S, V3, rot, unit = V.F, V.S, V.V3, V.rot, V.unit
LOOK = os.environ.get("LOOK", "mix"); HERE = os.path.dirname(os.path.abspath(__file__))
X.NAME, X.OUT, X.COATS = f"baryonyx_fossil_{LOOK}", os.path.join(HERE, "../models", LOOK), {V.LOOKS[LOOK]: V.LOOKS[LOOK]}
GAPE, CALM, LIT = 28.0, .55, 1.45                   # the mouth is always drawn open and folded shut by its bone; how full the throat is, at rest and in display
N0, H0, A0 = [V3(*p) for p in V.POSES["stand"]["neck"]], V3(*V.POSES["stand"]["head_at"]), V.POSES["stand"]["aim"]
hump = V.HAS["hump"].get(LOOK, 0); N0 = [p + (0, dy * hump, 0) for p, dy in zip(N0, (1.4, 1.2, .6, 0, 0, 0))]; LEN = [np.linalg.norm(q - p) for p, q in zip(N0, N0[1:])]; OFF = rot(*A0).T @ (H0 - N0[-1])
REST = dict(neck=N0, head_at=H0, aim=A0, legs=None, tail=None, wrists=None, hand=(-.12, -.34, -1), flex=0.0)
def built(f, eye="hollow", lids=(0, 0), full=LIT, log=None):
    V.LOOK = LOOK; S.wear(V.LOOKS[LOOK]); S.LIDS = lids; keep = []
    def spy(mod, n):
        g = getattr(mod, n); keep.append((mod, n, g))
        def h(B, *a, **q): s = B.n; r = g(B, *a, **q); log.append((n, s, B.n, a)); return r
        setattr(mod, n, h)
    if log is not None: [spy(F, n) for n in ("trunk", "tail_", "leg", "head", "block", "facet")]; [spy(V, n) for n in ("neck_", "sail", "arm", "pouch", "block")]
    try: return V.creature(tuple(tuple(p) for p in f["neck"]), tuple(f["head_at"]), tuple(f["aim"]), GAPE, f["wrists"], f["hand"], f["flex"], f["legs"], f["tail"], eye, 0, full)
    finally: S.LIDS = (0, 0); [setattr(m, n, g) for m, n, g in keep]
def hinge(jaw):
    """what the jaw does to the closed one, in the world, at rest"""
    a = math.radians(jaw); Q = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); R = rot(*A0); c = H0 + R @ V3(0, .1, .3) * F.SCALE; J = R @ Q @ R.T; return J, c - J @ c, c
def skeleton():
    log = []; B = built(REST, log=log); seg = lambda n: [(s, e, a) for t, s, e, a in log if t == n]; K = {"root": (None, V3(0, 0, 0), []), "body": ("root", bf.PIVOT, [i for n in ("trunk", "sail") for s, e, _ in seg(n) for i in range(s, e)])}
    for name, fn, k in (("neck", "neck_", 8), ("tail", "tail_", 5)):
        s0, e0, _ = seg(fn)[0]; steps = []
        for s, _, a in seg("block"):
            if s0 <= s < e0:
                if not steps or steps[-1][0] is not a[0]: steps.append((a[0], []))
                steps[-1][1].append(s)
        for i, q in enumerate(np.array_split(np.arange(len(steps)), k)): K[f"{name}{i + 1}"] = ("body" if i == 0 else f"{name}{i}", steps[q[0]][0].O, [x for j in q for x in steps[j][1]])
    for (s, e, _), k in zip(seg("leg"), (-1, 1)):
        n = X.SIDE[k]; hip, knee, hock, foot = S.leg_at(k, None, 32); r = lambda a, c: [*range(s + a, s + c)]; assert e - s == 43
        for b, par, piv, q in ((f"thigh_{n}", "body", hip * (.86, 1, 1), r(0, 12)), (f"knee_{n}", f"thigh_{n}", knee, r(12, 13)), (f"shin_{n}", f"thigh_{n}", knee, r(13, 26)), (f"foot_{n}", f"shin_{n}", hock, r(28, 29) + r(41, 43)), (f"ankle_{n}", f"foot_{n}", hock, r(26, 28)), (f"toes_{n}", f"foot_{n}", foot, r(29, 41))): K[b] = (par, V3(*piv), q)
    for (s, e, _), k in zip(seg("arm"), (-1, 1)):
        n = X.SIDE[k]; sh, el, wr, hd, th = B.arms[k]; r = lambda a, c: [*range(s + a, s + c)]; assert e - s == 30
        for b, par, piv, q in ((f"arm_{n}", "body", sh, r(0, 12)), (f"forearm_{n}", f"arm_{n}", el, r(12, 15)), (f"hand_{n}", f"forearm_{n}", wr, r(15, 16)), (f"fingers_{n}", f"hand_{n}", hd, r(16, 24)), (f"thumb_{n}", f"hand_{n}", th, r(24, 30))): K[b] = (par, V3(*piv), q)
    h0, h1, _ = seg("head")[0]; throat = [i for s, e, _ in seg("pouch") for i in range(s, e)]; part = {s: (t, a[0]) for t, s, e, a in log if t in ("block", "facet") and s >= h0 and e == s + 1}; up = rot(*A0); low = [i for i in range(h0, B.n) if i not in throat and i in part and np.abs(part[i][1].Q - up).max() > .05 and part[i][1].k == F.SCALE]
    skin = [i for i in range(low[0], h1) if part.get(i, ("", 0))[0] == "facet" and i not in low]; eye = [s for t, s, e, a in log if t == "block" and h0 <= s < h1 and len(a) > 5 and a[5] == 22]; assert len(skin) == 2 and len(eye) == 2, (skin, eye)
    K["head"] = ("neck8", H0, [i for i in range(h0, B.n) if i not in low + throat + skin + eye]); K["jaw"] = ("head", hinge(0)[2], low); return B, K, dict(skin=skin, eye=eye, throat=throat)
X.skeleton = lambda: skeleton()[:2]
EYES = dict(wide=("hollow", (0, 0)), needle=("pinpoint", (0, 0)), shut=("hollow", (1, 1)))
def model(coat):
    B, K, sp = skeleton(); m = S.kit.M(X.NAME, 2); kinds = {}; J, t, c = hinge(GAPE); num = lambda i: f"s{i + 1}"
    def plate(name, par, Y, i, fold=False):
        _, piv, cs = Y.m.b[num(i)]; piv, turn = V3(*piv), Y.m.rest[num(i)]; [S.kit.faces(q) for q in cs]
        if fold: new = J.T @ (piv - t); cs = [[q[0] - piv + new, q[1], q[2], q[3]] for q in cs]; piv, turn = new, X.b.angles(J.T @ rot(*turn))
        m.bone(name, par, tuple(piv), cs, turn)
    for q, (par, piv, bs) in K.items(): m.bone(q, par, tuple(piv), []); [plate(f"~{i}", q, B, i, q == "jaw") for i in bs]
    m.bone("mouth_open_skin", "head", tuple(c), []); kinds["mouth_open_skin"] = ("mouth", "open"); [plate(f"~skin{i}", "mouth_open_skin", B, i) for i in sp["skin"]]
    if sp["throat"]:
        piv = tuple(H0 + rot(*A0) @ V3(0, -2.2, -5) * F.SCALE)
        for hub, Y in (("throat_calm", built(REST, full=CALM)), ("throat_lit", B)): m.bone(hub, "jaw", piv, []); kinds[hub] = ("throat", hub); [plate(f"~{hub}{i}", hub, Y, i, True) for i in sp["throat"]]
    for n, (style, lids) in EYES.items(): Y = built(REST, style, lids); m.bone(f"eyes_{n}", "head", tuple(H0), []); kinds[f"eyes_{n}"] = ("eye", n); [plate(f"~{n}{i}", f"eyes_{n}", Y, i) for i in sp["eye"]]
    return m, B, K, kinds
X.model = model
def motion(B, K, frames, log=None):
    rest = X.D.items(B.m, {}); size = [it[2][0][1] for it in rest]; o = []; led = lambda n: K[n][2][:1] if n.startswith("foot_") else K[n][2]          # the drawing stretches the hind toe down to the ground; the bone follows the shank of the foot alone and carries the toe
    P = {n: np.concatenate([X.corners(rest[i], size[i]) for i in led(n)]) for n, q in K.items() if q[2] and n != "jaw"}
    for f in frames:
        it = f["body"].put(X.D.items(built(f).m, {})); W = {"root": (np.eye(3), V3(0, 0, 0))}
        for n, p in P.items():
            Q = np.concatenate([X.corners(it[i], size[i]) for i in led(n)]); R, t = W[n] = X.rigid(p, Q)
            if log is not None: d = np.linalg.norm(p @ R.T + t - Q, axis=1); log.setdefault(n, []).append((d.max(), d.mean()))
        (R, t), (J, tj, _) = W["head"], hinge(f["jaw"]); W["jaw"] = (R @ J, R @ tj + t); o.append(W)
    return o
X.motion = motion; X.gaze_of = lambda f: f["eye"]; TRACK = X.track
def track(K, Y, frames, kinds):
    o = TRACK(K, Y, frames, {n: k for n, k in kinds.items() if k[0] != "throat"}); num = X.E.num
    if "throat_lit" in kinds:
        v = [f["throat"] for f in frames]; on = [x > .06 for x in v]; val = dict(throat_calm=[float(not x) for x in on], throat_lit=[(.55 + .45 * x) if y else 0. for x, y in zip(v, on)])
        for n, q in val.items():
            d = {}
            for i, x in enumerate(q):
                if i and on[i] != on[i - 1]: d[f"{i / X.FPS:.2f}"] = {"pre": [num(q[i - 1])] * 3, "post": [num(x)] * 3}
                elif i in (0, len(q) - 1) or abs(q[i - 1] - 2 * x + q[min(i + 1, len(q) - 1)]) > 1e-3: d[f"{i / X.FPS:.2f}"] = [num(x)] * 3
            o[n] = {"scale": d if any(on) and not all(on) else [num(q[0])] * 3}
    return o
X.track = track
# ---- the moves. A pose is asked for in the world; the trunk moves under it and the neck makes up for it from its base
def pose(neck=N0, aim=A0, look=0.0, pitch=0.0, jaw=0.0, eye="wide", throat=0.0, body=None, feet=None, wave=0.0, reach=0.0, out=0.0, flex=0.0):
    B_ = body or bf.Body(); P = [V3(*neck[0])]
    for i, (p, q) in enumerate(zip(neck, neck[1:])): P.append(P[-1] + rot(0, look * .11 * i, 0) @ unit(V3(*q) - V3(*p)) * LEN[i])
    w = (0, .12, .35, .65, .9, 1); K = [(1 - a) * p + a * B_.into(p) for a, p in zip(w, P)]; R = rot(0, look, 0) @ rot(aim[0] + pitch, 0, 0); Rb = B_.R.T @ R
    feet = feet or {k: (V3(k * 7.6, 1.5, 1.5), 32, 0) for k in (-1, 1)}; T = [V3(*F.TAIL[0])]
    for i, (p, q) in enumerate(zip(F.TAIL, F.TAIL[1:])): T.append(T[-1] + rot(-B_.pitch * .2 * (i + 1), 3.2 * (.5 + .35 * i) * math.sin(wave - .75 * i), 0) @ (V3(*q) - V3(*p)))
    return dict(neck=K, head_at=K[-1] + Rb @ OFF, aim=tuple(bf.angles(Rb)), jaw=jaw, eye=eye, throat=throat, body=B_, legs={k: (tuple(B_.into(p)), lean, turn - B_.pitch) for k, (p, lean, turn) in feet.items()}, tail=[tuple(p) for p in T],
        wrists={k: (k * (5.2 + out), 18.6 + .8 * reach, -15.4 - 2.4 * reach) for k in (-1, 1)}, hand=(-.12 + .1 * out, -.34 + .2 * reach, -1), flex=flex)
mix = lambda a, c, t: [(1 - t) * V3(*p) + t * V3(*q) for p, q in zip(a, c)]
def between(t, *ks):
    """neck and aim between named poses, each (time, neck, pitch of the head)"""
    for (a, n, p), (c, m, q) in zip(ks, ks[1:]):
        if t <= c: e = bf.ease((t - a) / (c - a)); return mix(n, m, e), (p + (q - p) * e, 0, 0)
    return ks[-1][1], (ks[-1][2], 0, 0)
COIL = [(0, 30, -15), (0, 31.8, -20.8), (0, 36.8, -23.6), (0, 41.8, -23.2), (0, 45.2, -25.6), (0, 45.6, -29)]; LUNGE = [(0, 30, -15), (0, 30.8, -21), (0, 32.2, -26.6), (0, 31.8, -32.2), (0, 29.4, -37), (0, 26.6, -40.4)]; SHOW_ = V.POSES["show"]["neck"]
def idle():
    n = 140; o = []; near = lambda i, *t: max(0, 1 - min(abs(i - x) for x in t) / 2.2)
    for i in range(n):
        w = 2 * math.pi * i / 70; look = bf.keys(i, (0, 0), (18, 0), (23, 46), (58, 46), (63, -24), (96, -24), (103, 0), (n, 0)); pitch = bf.keys(i, (0, 0), (18, 0), (23, 5), (58, 5), (63, -20), (96, -20), (103, 0), (n, 0))
        o.append(pose(look=look, pitch=pitch + .5 * math.sin(w), body=bf.Body(.5 * math.sin(w), 0, 0, .3 * math.sin(w)), wave=w, eye="shut" if near(i, 20, 61, 99) > .3 else "needle" if 23 < i < 58 else "wide"))
    return o
def walk():
    n = 34; o = []
    for i in range(n):
        u = i / n; a = 2 * math.pi * u; feet = {}
        for k in (-1, 1): z, y, lean, turn = bf.stride_(u + (.5 if k > 0 else 0), .62, 10, 10, 4.2); feet[k] = (V3(k * 5.4, 1.5 + y, 2.5 + z), lean, turn)
        B_ = bf.Body(.8 * math.sin(2 * a), 2.2 * math.sin(a), 1.8 * math.cos(a), -.9 + .55 * math.cos(2 * a + .6)); N = [p + V3(0, 0, -.13 * j * math.sin(2 * a - .5)) for j, p in enumerate(N0)]; o.append(pose(neck=N, pitch=1.2 * math.sin(2 * a), body=B_, feet=feet, wave=a, reach=.12 * math.sin(a)))
    return o
def bite():
    n = 30; o = []
    for i in range(n + 1):
        t = i / n; N, A = between(t, (0, N0, A0[0]), (.3, COIL, -26), (.46, LUNGE, -30), (.6, LUNGE, -34), (1, N0, A0[0])); q = bf.keys(t, (0, 0), (.3, 3), (.46, -9), (.6, -8), (1, 0)); r = bf.keys(t, (0, 0), (.3, -.3), (.46, 1), (.62, .8), (1, 0))
        o.append(pose(neck=N, aim=A, jaw=bf.keys(t, (0, 0), (.28, 4), (.42, 34), (.5, 0), (1, 0)), eye="shut" if .47 < t < .62 else "needle", body=bf.Body(q, 0, 0, -.12 * abs(q)), reach=r, flex=.5 * max(r, 0)))
    return o
def show():
    n = 90; o = []
    for i in range(n + 1):
        t = i / n; N, A = between(t, (0, N0, A0[0]), (.24, SHOW_, 16), (.8, SHOW_, 16), (1, N0, A0[0])); on = bf.keys(t, (0, 0), (.24, 1), (.8, 1), (1, 0)); full = bf.keys(t, (0, 0), (.12, 0), (.32, 1), (.42, .72), (.52, 1), (.62, .74), (.72, 1), (.88, 0), (1, 0))
        o.append(pose(neck=N, aim=A, look=16 * on * math.sin(4 * math.pi * t), jaw=10 * on + 6 * on * math.sin(12 * math.pi * t) ** 2, throat=full if V.LOOK in V.HAS["pouch"] else 0, eye="needle" if .2 < t < .85 else "wide", body=bf.Body(5 * on, 0, 0, .3 * on), wave=6 * math.pi * t * 1.0, out=1.8 * on, reach=.4 * on))
    return o
V.LOOK = LOOK
def clips(): I_, W_ = idle(), walk(); return dict(idle=(I_ + I_[:1], True, 0), walk=(W_ + W_[:1], True, 0), bite=(bite(), False, 0), show=(show(), False, 0))
X.clips = clips
def check():
    """the written files against the drawing, every third picture; the jaw, which its bone folds, and the hind toes, which the drawing stretches, are left out"""
    from scipy.spatial import cKDTree
    fs = X.files(V.LOOKS[LOOK]); B, K, sp = skeleton(); out = {*K["jaw"][2], *K["foot_left"][2][1:], *K["foot_right"][2][1:], *sp["skin"], *sp["throat"], *sp["eye"]}; pts = lambda it: np.concatenate([X.corners((R, t, [c]), c[1]) for R, t, cs in it for c in cs])
    for n, (Fr, loop, _) in clips().items():
        d = []; low = []
        for i in range(0, len(Fr), 3):
            A_ = pts(X.scene(fs, n, i / X.FPS)); low.append(A_[:, 1].min()); it = [x for j, x in enumerate(Fr[i]["body"].put(X.D.items(built(Fr[i]).m, {}))) if j not in out]; d.append(cKDTree(A_).query(pts(it))[0])
        d = np.concatenate(d); a, z = (pts(X.scene(fs, n, q / X.FPS)) for q in (0, len(Fr) - 1)); print(f"{n:6s} mean {d.mean():.2f}, 99 in 100 under {np.percentile(d, 99):.2f}, worst {d.max():.2f} | lowest point {min(low):.1f}" + (f" | loop closes within {np.linalg.norm(a - z, axis=1).max():.2f}" if loop and len(a) == len(z) else ""))
def shot(j):
    k, name, t, folder = j; global FS
    if "FS" not in globals(): FS = X.files(V.LOOKS[LOOK])
    im = S.kit.shot(X.scene(FS, name, t), 125, 8, 6.6, 420, 470, 960, 560, sky=(150, 160, 160)).convert("RGB"); S.label(im, f"{name}  {t:.2f} s").save(f"{folder}/{k:04d}.png")
X.shot = shot; X.SHOW = ("idle", "walk", "walk", "walk", "bite", "show"); MOMENTS = [("idle", 0), ("idle", 1.8), ("idle", 4), ("walk", 0), ("walk", .4), ("walk", .85), ("walk", 1.3), ("bite", .45), ("bite", .68), ("bite", .8), ("show", 1.4), ("show", 2.4)]
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: X.write()
    elif a[0] == "check": check()
    elif a[0] == "film": X.film(a[1])
    elif a[0] == "sheet": X.film(a[1], MOMENTS)
