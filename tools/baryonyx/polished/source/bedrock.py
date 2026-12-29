"""The Baryonyx concept into Bedrock files, with a real skeleton and its moves.
baryonyx.creature() draws the animal anew in every pose, always the same boxes in the same order. So the bones are not guessed: each one is a group of boxes,
and its motion is the rigid turn that best takes the group from rest to where the film draws it. What does not fit is measured and printed.
uv run --with pillow --with numpy --with scipy python bedrock.py          -> ../models/
... bedrock.py check                                                     reads the files back and measures them against the film
... bedrock.py film <out.mp4>                                            draws the moves from the written files alone"""
import json, math, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import baryonyx as b, baryonyx_moves as bf, cadence as cd
import boxes as LE
from baryonyx import C, D, V3, rot
from PIL import Image
E, FPS, OUT, NAME = LE.E, 20, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../models"), "baryonyx_concept"
COATS = {"blue": "a_blue", "river": "b_river", "mud": "c_mud"}
NECK, SIDE = 10, {-1: "left", 1: "right"}            # we look along -z: -x is the animal's left
# ---- which box belongs to which bone, and where each bone turns
def built(neck, coat="blue", eye="hollow", lids=(0, 0), pupil=None, R=np.eye(3), log=None, **k):
    C.EYE_STYLE, C.EYE, b.LIDS, b.PUPIL, b.TRUNK_R = eye, b.EYES[eye], lids, pupil, R; b.wear(coat); keep = {}
    if log is not None:
        def spy(n):
            f = keep[n] = getattr(b, n)
            def g(B, *a, **q): s = B.n; r = f(B, *a, **q); log.append((n, s, B.n, a[0])); return r
            setattr(b, n, g)
        for n in ("rod", "claw", "meat", "block"): spy(n)
    try: B = b.creature([tuple(p) for p in neck[0]], tuple(neck[1]), aim=tuple(neck[2]), **k)
    finally: [setattr(b, n, f) for n, f in keep.items()]
    return B
def skeleton():
    """{bone: (parent, pivot, box numbers)} at rest, and the numbers of the boxes that change with the mouth and the eyes"""
    log = []; n, h, a, j = b.NECKS["calm"]; B = built((n, h, a), jaw=j, log=log); blocks = {s: f for t, s, _, f in log if t == "block"}; first = {s: p for t, s, _, p in log if t in ("rod", "claw")}; S = {"root": (None, V3(0, 0, 0), []), "body": ("root", bf.PIVOT, [*range(50)])}
    steps, last = [], None
    for i in range(50, B.n):                           # the tubes: one frame for each step
        if i not in blocks or blocks[i] is last and i > 50: steps and steps[-1][1].append(i); continue
        last = blocks[i]; steps.append((last.O, [i]))
        if i >= 121: break
    cut = next(i for i, (o, _) in enumerate(steps) if o[2] > 0); steps = [(o, [i for i in q if i < 122]) for o, q in steps if q[0] < 122]; ne, ta = steps[:cut], steps[cut:]
    for name, st, k in (("neck", ne, NECK), ("tail", ta, 5)):
        for i, q in enumerate(np.array_split(np.arange(len(st)), k)): S[f"{name}{i + 1}"] = ("body" if i == 0 else f"{name}{i}", st[q[0]][0], [x for s in q for x in st[s][1]])
    for k, o in ((-1, 122), (1, 195)):
        s = SIDE[k]; hip, knee, hock, foot = b.leg_at(k); sh, el, wr, hd = b.his_arms(k, "folded"); r = lambda a, c: [*range(o + a, o + c)]
        for n, par, piv, q in ((f"thigh_{s}", "body", hip, r(0, 12)), (f"knee_{s}", f"thigh_{s}", knee, r(12, 13)), (f"shin_{s}", f"thigh_{s}", knee, r(13, 26)), (f"foot_{s}", f"shin_{s}", hock, r(28, 29) + r(41, 43)), (f"ankle_{s}", f"foot_{s}", hock, r(26, 28)), (f"toes_{s}", f"foot_{s}", foot, r(29, 41)), (f"arm_{s}", "body", sh, r(43, 55)), (f"forearm_{s}", f"arm_{s}", el, r(55, 58)), (f"hand_{s}", f"forearm_{s}", wr, r(58, 60)),
            (f"fingers_{s}", f"hand_{s}", hd, r(60, 61) + r(64, 65)), (f"fingertips_{s}", f"fingers_{s}", (first[o + 61] + first[o + 65]) / 2, r(61, 64) + r(65, 68)), (f"claw_{s}", f"hand_{s}", V3(*hd), r(68, 70)), (f"clawtip_{s}", f"claw_{s}", V3(*blocks[o + 70].O) if o + 70 in blocks else V3(*hd), r(70, 73))): S[n] = (par, V3(*piv), q)
    H = [i for i in range(B.first, B.n)]; F_ = next(blocks[i] for i in H if blocks[i].k == b.BIG); up = [i for i in H if blocks[i] is F_]; low = [i for i in H if blocks[i].k == b.BIG and blocks[i] is not F_]; S["nape"] = (f"neck{NECK}", first[H[0]], H[:2]); S["head"] = (f"neck{NECK}", F_.O, [i for i in H[2:] if i not in low]); S["jaw"] = ("head", F_.out(V3(0, -.8, .4)), low); return B, S
def swap(B, S):
    """boxes that are drawn anew with the mouth open, and the two plates of the eyes, by number"""
    n, h, a, _ = b.NECKS["calm"]; log = []; W = built((n, h, a), jaw=44, log=log); W.jaw = {s for t, s, _, f in log if t == "block" and s >= W.first and f.k == b.BIG and f is not next(f for t, s, _, f in log if t == "block" and s >= W.first and f.k == b.BIG)}; s = lambda q, i: q.m.b[f"s{i + 1}"][2][0]; H = S["head"][2] + S["jaw"][2]; eye = [i for i in S["head"][2] if abs(s(B, i)[2].res - 16) < .1]; assert len(eye) == 2, eye; diff = []
    for i in H:
        x, y = s(B, i), s(W, i)
        if np.abs(x[1] - y[1]).max() > .02: diff.append(i); continue
        p, q = (b.kit.faces(c) for c in (x, y));
        if any(p[f][4].shape != q[f][4].shape or np.nan_to_num(np.abs(p[f][4] - q[f][4])).mean() > 6 for f in p): diff.append(i)
    return W, eye, [i for i in diff if i not in eye]
# ---- motion
def corners(it, size): R, t, cs = it; c = cs[0][0] + cs[0][1] / 2; return np.array([R @ (c + size * V3(i, j, l) / 2) + t for i in (-1, 1) for j in (-1, 1) for l in (-1, 1)])
def rigid(P, Q):
    p, q = P.mean(0), Q.mean(0); U, _, Vt = np.linalg.svd((P - p).T @ (Q - q)); d = np.sign(np.linalg.det(Vt.T @ U.T)); R = Vt.T @ np.diag((1, 1, d)) @ U.T; return R, q - R @ p
def near(R, last):
    """the angles of R closest to the ones before, so that nothing spins between two keys"""
    x, y, z = b.angles(R); o = [np.array(q) + 360 * np.round((last - np.array(q)) / 360) for q in ((x, y, z), (x + 180, 180 - y, z + 180))]; return min(o, key=lambda q: np.abs(q - last).sum())
EYES = {"wide": ("hollow", (0, 0), 1, True), "needle": ("pinpoint", (0, 0), 0, True), "veil_half": ("pinpoint", (.5, 0), 0, True), "veil": ("pinpoint", (1, 0), 0, True), "shut_half": ("pinpoint", (1, .5), 0, True), "shut": ("pinpoint", (1, 1), 0, True),
    "level": ("hollow", (0, 0), 1, False), "level_veil": ("hollow", (1, 0), 1, False), "blank": ("blank", (0, 0), None, False), "blank_veil": ("blank", (1, 0), None, False)}
def gaze_of(f):
    t, s = f["lids"]; hang = f["neck"][2][0] < -38
    if f["eye"] == "blank": return "blank_veil" if t > .5 else "blank"
    if s > .75: return "shut"
    if s > .25: return "shut_half"
    if not hang: return "level_veil" if t > .5 else "level"
    return "veil" if t > .75 else "veil_half" if t > .25 else "needle" if f["eye"] == "pinpoint" or f.get("pupil") is not None and f["pupil"] < .5 else "wide"
def idle():
    """standing: it breathes, and the head looks here and there on its own"""
    F, n = [], 120; M = ((0, *bf.AIM["watch"], 0, 0), (22, -52, 24, 0, 1, .9), (52, -62, bf.LOOK, -11, 0, 0), (84, -66, bf.LOOK + 3, 12, 1.5, 0), (108, *bf.AIM["watch"], 0, 0)); feet = {k: V3(k * 7.6, 1.5, 1.5) for k in (-1, 1)}
    for i in range(n):
        w = 2 * math.pi * i / 60; B_ = bf.Body(.7 * math.sin(w), 0, 0, .25 * math.sin(w)); *aim, far, pu = cd.look(i, M); lid = (max(0, 1 - abs(i - 40) / 4), max(0, 1 - abs(i - 41) / 2.2))
        F.append(dict(neck=bf.carry(bf.mix("watch", "watch", 0), B_, bf.Body(), 1.0, V3(*aim), bf.OUT * .5, far), body=B_, legs={k: (B_.into(feet[k]), 32, (.25, .1, -1), -B_.pitch) for k in (-1, 1)}, arms="folded", eye="hollow", jaw=0, rage=False, tail=bf.tail(5, 0, w), text="", lids=lid, pupil=pu))
    return F
def clips():
    """{name: (pictures, loop, pictures to close the loop over)}, cut from the approved film"""
    F = bf.script(); at = lambda t: next(i for i, f in enumerate(F) if f["text"].startswith(t)); st, fu, ru, sw = at("2. Se"), at("3."), at("4. "), at("5."); I_ = idle()
    o = dict(idle=(I_ + I_[:1], True, 0), walk=(F[14:135], True, 6), strike=(F[st:fu], False, 0), scream=(F[fu:ru + 12], False, 0), run=(F[ru + 11:ru + 25], True, 4), swim=(F[sw + 26:sw + 78] + F[sw + 26:sw + 27], True, 0))
    for n, s, m in (("bite", 24, 26), ("feint", 50, 39), ("gulp", 89, 39), ("snaps", 128, 26)): o[f"run_{n}"] = (F[ru + s:ru + s + m + 1], False, 0)
    return o
def motion(B, S, F, log=None):
    """for each picture, {bone: (R, t)} from rest to the film, in the world"""
    rest = D.items(B.m, {}); size = [it[2][0][1] for it in rest]; P = {n: np.concatenate([corners(rest[i], size[i]) for i in S[n][2]]) for n in S if S[n][2]}; o = []
    for f in F:
        X = built(f["neck"], jaw=f["jaw"], rage=f["rage"], arms=f["arms"], legs=f["legs"], tail=f["tail"], eye=f["eye"], lids=f["lids"], pupil=f.get("pupil"), R=f["body"].R); it = f["body"].put(D.items(X.m, {})); W = {"root": (np.eye(3), V3(0, 0, 0))}
        for n in P:
            ok = [i for i in S[n][2] if i not in SKIP]; Q = np.concatenate([corners(it[i], size[i]) for i in ok]); p = np.concatenate([corners(rest[i], size[i]) for i in ok]); R, t = W[n] = rigid(p, Q)
            if log is not None: d = np.linalg.norm(p @ R.T + t - Q, axis=1); log.setdefault(n, []).append((d.max(), d.mean()))
        o.append(W)
    return o
SKIP = set()
def local(S, W):
    """world motions to the keys of the game: a turn and a shift of each bone inside the one that carries it"""
    o, last = [], {n: np.zeros(3) for n in S}
    for w in W:
        P = {}
        for n, (par, c, q) in S.items():
            if n not in w: continue
            R, t = w[n]; Rp, tp = w[par] if par else (np.eye(3), np.zeros(3)); a = last[n] = near(Rp.T @ R, last[n]); P[n] = (a, Rp.T @ (R @ c + t - tp) - c)
        o.append(P)
    return o
def close(K, m):
    """the head has a longer beat than the feet: at the end of a loop it leans over to where it began. The rest already closes, and must not slide"""
    for j in range(m + 1 if m else 0):
        i = len(K) - 1 - m + j; g = bf.ease(j / m); K[i] = {n: tuple((1 - g) * np.array(K[i][n][q]) + g * np.array(K[0][n][q]) for q in (0, 1)) if n[:4] in ('neck', 'nape', 'head', 'jaw') else K[i][n] for n in K[i]}
    return K
def thin(V, tol):
    """keys that a straight line between their neighbours already gives are left out"""
    keep = {0, len(V) - 1}; todo = [(0, len(V) - 1)]
    while todo:
        a, c = todo.pop()
        if c - a < 2: continue
        u = np.linspace(0, 1, c - a + 1)[:, None]; d = np.abs(V[a:c + 1] - ((1 - u) * V[a] + u * V[c])).max(1); i = int(d.argmax())
        if d[i] > tol: keep.add(a + i); todo += [(a, a + i), (a + i, c)]
    return sorted(keep)
def track(S, K, F, kinds):
    num = E.num; key = lambda i: f"{i / FPS:.4g}" if i % 1 else f"{i / FPS:.2f}"; o = {}
    for n in S:
        if n not in K[0]: continue
        A_ = np.array([k[n][0] for k in K]); X = np.array([k[n][1] for k in K]); g = {}
        for what, V, tol in (("rotation", A_ * (-1, -1, 1), .25), ("position", X * (-1, 1, 1), .06)):
            if np.abs(V).max() < tol: continue
            ks = thin(V, tol); g[what] = [num(v) for v in V[0]] if len(ks) == 2 and np.abs(V - V[0]).max() < tol else {key(i): [num(v) for v in V[i]] for i in ks}
        if g: o[n] = g
    ey = [gaze_of(f) for f in F]; mo = ["open" if f["jaw"] > 14 else "shut" for f in F]
    def switch(on):
        if all(v == on[0] for v in on): return [int(on[0])] * 3
        d = {}
        for i, v in enumerate(on):
            if i == 0: d[key(0)] = [int(v)] * 3
            elif v != on[i - 1]: d[key(i)] = {"pre": [int(on[i - 1])] * 3, "post": [int(v)] * 3}
        d[key(len(on) - 1)] = d.get(key(len(on) - 1), [int(on[-1])] * 3); return d
    for n, (kind, which) in kinds.items(): o[n] = {"scale": switch([(ey if kind == "eye" else mo)[i] == which for i in range(len(F))])}
    return o
# ---- the model
def model(coat):
    """a kit model: bones that turn, and under each its boxes with their own turn, as they lie at rest"""
    global SKIP
    B, S = skeleton(); n, h, a, j = b.NECKS["calm"]; B = built((n, h, a), coat, jaw=j); W, eye, mouth = swap(B, S); low = W.jaw
    if coat != "blue": W = built((n, h, a), coat, jaw=44)
    m = b.kit.M(NAME, 2); kinds = {}; num_ = lambda i: f"s{i + 1}"; SKIP = {*mouth, *eye}
    def plate(name, par, piv, turn, cs): [b.kit.faces(c) for c in cs]; m.bone(name, par, tuple(piv), cs, turn)
    for q, (par, c, bs) in S.items():
        m.bone(q, par, tuple(c), [])
        for i in bs:
            if i in SKIP: continue
            _, piv, cs = B.m.b[num_(i)]; plate(f"~{i}", q, piv, B.m.rest[num_(i)], cs)
    Jb, Jw = (np.concatenate([corners(D.items(X.m, {})[i], B.m.b[num_(i)][2][0][1]) for i in S["jaw"][2] if i not in SKIP]) for X in (B, W)); R, t = rigid(Jw, Jb)          # the open jaw, folded back to rest
    for state, X in (("shut", B), ("open", W)):
        for q in ("head", "jaw"):
            bs = [i for i in mouth if ((i in low) if state == "open" else (i in S["jaw"][2])) == (q == "jaw")]
            if not bs: continue
            hub = f"mouth_{state}_{'upper' if q == 'head' else 'lower'}"; m.bone(hub, q, tuple(S[q][1]), []); kinds[hub] = ("mouth", state)
            for i in bs:
                _, piv, cs = X.m.b[num_(i)]; piv, turn = V3(*piv), X.m.rest[num_(i)]; [b.kit.faces(c) for c in cs]
                if q == "jaw" and state == "open": new = R @ piv + t; cs = [[c[0] - piv + new, c[1], c[2], c[3]] for c in cs]; piv, turn = new, b.angles(R @ rot(*turn))
                plate(f"~{state}{i}", hub, piv, turn, cs)
    for name, (style, lids, pupil, hang) in EYES.items():
        X = built((n, h, a if hang else (-8, 0, 0)), coat, style, lids, pupil, jaw=j); hub = f"eyes_{name}"; m.bone(hub, "head", tuple(S["head"][1]), []); kinds[hub] = ("eye", name)
        for i in eye: _, piv, cs = B.m.b[num_(i)]; got = b.kit.faces(X.m.b[num_(i)][2][0]); m.bone(f"~{name}{i}", hub, tuple(piv), [[cs[0][0], cs[0][1], cs[0][2], dict(got)]], B.m.rest[num_(i)])
    return m, B, S, kinds
def write():
    ms = [model(c) for c in COATS]; m, B, S, kinds = ms[0]; LE.one_shape([x[0] for x in ms]); got = []; gone = None; where = lambda m: {id(c): (n, i) for n in m.b for i, c in enumerate(m.b[n][2])}
    for x, *_ in ms: w = where(x); g = {(*w[q], ax, sg) for q, ax, sg in LE.unseen(x)[0]}; gone = g if gone is None else gone & g
    for x, *_ in ms:
        w = where(x); E.hidden = lambda c, ax, sg, cubes: (*w[id(c)], ax, sg) in gone; hold = []
        def pack_(rects):
            hold.append(rects)
            for r in rects: r[1][r[2]] = {"uv": [0, 0], "uv_size": [1, 1]}
            return np.zeros((4, 4, 4), "uint8"), 4, 4
        E.pack = pack_; x.bones, x.teeth = {}, {}; spec = E.export(x, [], ident=NAME)[0]; got.append((spec, hold[0]))
    spec, r0 = got[0]; ims, W, H, shared = LE.shelves([(LE.alike([h[i][0] for _, h in got]), r0[i][1], r0[i][2]) for i in range(len(r0))]); geo = LE.merge(spec["files"]["geometry"]); d = geo["minecraft:geometry"][0]["description"]; d["texture_width"], d["texture_height"] = W, H
    an = {}; log = {}
    for n, (F, loop, m_) in clips().items(): K = close(local(S, motion(B, S, F, log)), m_); an[f"animation.qol_{NAME}.{n}"] = {"loop": loop, "animation_length": E.num((len(F) - 1) / FPS), "bones": track(S, K, F, kinds)}
    os.makedirs(OUT, exist_ok=True); ce = spec["files"]["client_entity"]; q = ce["minecraft:client_entity"]["description"]; q["textures"] = {t: f"textures/entity/qol_{NAME}_{t}" for t in COATS.values()}; q["animations"] = {n.split(".")[-1]: n for n in an}; q["scripts"]["animate"] = ["idle"]
    for f, o in (("geo", geo), ("animation", {"format_version": "1.8.0", "animations": an}), ("entity", ce)): json.dump(o, open(f"{OUT}/{NAME}.{f}.json", "w"), separators=(",", ":"))
    for t, im in zip(COATS.values(), ims): Image.fromarray(im).save(f"{OUT}/qol_{NAME}_{t}.png", optimize=True)
    bs = geo["minecraft:geometry"][0]["bones"]; n_ = lambda ok: sum(len(q.get("cubes", [])) for q in bs if ok(q["name"])); print(f"{len(bs)} bones, {n_(lambda n: True)} boxes written, {n_(lambda n: n not in kinds or n in ('eyes_wide', 'mouth_shut_upper', 'mouth_shut_lower'))} seen at once, {W}x{H}, {shared} faces shared")
    print("what the bones cannot follow, in units (16 to a block, the animal is drawn at half): worst, mean"); [print(f"  {n:18s} {max(x[0] for x in v):5.2f} {np.mean([x[1] for x in v]):5.2f}") for n, v in sorted(log.items(), key=lambda q: -max(x[0] for x in q[1]))[:14]]
# ---- the files alone
def files(coat="a_blue"):
    geo, an = (json.load(open(f"{OUT}/{NAME}.{f}.json")) for f in ("geo", "animation")); bs = {q["name"]: q for q in geo["minecraft:geometry"][0]["bones"]}; it = read_(coat); names = [n for n, q in bs.items() for _ in q.get("cubes", [])]; assert len(names) == len(it); return bs, an["animations"], it, names
def read_(coat):
    with tempfile.TemporaryDirectory() as d: json.dump(json.load(open(f"{OUT}/{NAME}.geo.json")), open(f"{d}/x.geo.json", "w")); Image.open(f"{OUT}/qol_{NAME}_{coat}.png").save(f"{d}/qol_x.png"); return LE.read(d, "x")
def value(ch, t):
    if isinstance(ch, list): return np.array(ch, float)
    ks = sorted((float(k), v) for k, v in ch.items()); pre = lambda v: np.array(v["pre"] if isinstance(v, dict) else v, float); post = lambda v: np.array(v["post"] if isinstance(v, dict) else v, float); i = max([j for j, (k, _) in enumerate(ks) if k <= t + 1e-6], default=0)
    if i == len(ks) - 1: return post(ks[i][1])
    (a, x), (c, y) = ks[i], ks[i + 1]; g = (t - a) / (c - a); return (1 - g) * post(x) + g * pre(y)
def posed(bs, clip, t):
    """{bone: (R, t, scale)} in the world"""
    M_ = {}
    def of(n):
        if n not in M_:
            q = clip["bones"].get(n, {}); R0, t0, s0 = of(bs[n]["parent"]) if "parent" in bs[n] else (np.eye(3), np.zeros(3), 1.0); p = np.array(bs[n]["pivot"], float) * (-1, 1, 1); a = value(q.get("rotation", [0, 0, 0]), t); x = value(q.get("position", [0, 0, 0]), t) * (-1, 1, 1); L = rot(-a[0], -a[1], a[2]); M_[n] = (R0 @ L, R0 @ (p - L @ p + x) + t0, s0 * value(q.get("scale", [1, 1, 1]), t)[0])
        return M_[n]
    for n in bs: of(n)
    return M_
def scene(fs, name, t):
    bs, an, it, names = fs; W = posed(bs, an[f"animation.qol_{NAME}.{name}"], t); return [(W[n][0] @ R, W[n][0] @ q + W[n][1], cs) for n, (R, q, cs) in zip(names, it) if W[n][2] > .5]
def check():
    """every picture of every move: how far the written boxes are from the film's"""
    fs = files(); from scipy.spatial import cKDTree
    pts = lambda it: np.concatenate([corners((R, t, [c]), c[1]) for R, t, cs in it for c in cs])
    for n, (F, loop, m) in clips().items():
        w = []; low = []; end = len(F) - 1 - m
        for i, f in enumerate(F):
            A_ = pts(scene(fs, n, i / FPS)); low.append(A_[:, 1].min())
            if i > end or i % 3: continue
            X = built(f["neck"], jaw=f["jaw"], rage=f["rage"], arms=f["arms"], legs=f["legs"], tail=f["tail"], R=f["body"].R); d = cKDTree(pts(f["body"].put(D.items(X.m, {})))).query(A_)[0]; w.append((np.percentile(d, 99), d.max(), d.mean()))
        a, z = (pts(scene(fs, n, q / FPS)) for q in (0, len(F) - 1)); print(f"{n:10s} {len(F) - 1:4d} pictures | from the film: mean {np.mean([x[2] for x in w]):.2f}, 99 in 100 under {max(x[0] for x in w):.2f}, worst {max(x[1] for x in w):.2f} | lowest point {min(low):.1f}" + (f" | loop closes within {np.linalg.norm(a - z, axis=1).max():.2f}" if loop and len(a) == len(z) else ""))
SHOW = ("idle", "walk", "strike", "scream", "run", "run", "run_bite", "run", "run_feint", "run_gulp", "run_snaps", "swim", "swim")
W, H = 960, 600
def shot(j):
    k, name, t, folder = j; global FS
    if "FS" not in globals(): FS = files()
    im = b.kit.shot(scene(FS, name, t), 125, 12, 5.2, 480, 490, W, H, sky=(150, 160, 160)).convert("RGB"); b.label(im, f"{name}  {t:.2f} s").save(f"{folder}/{k:04d}.png")
def film(out, only=None):
    an = json.load(open(f"{OUT}/{NAME}.animation.json"))["animations"]; J = [(n, i / FPS) for n in SHOW for i in range(round(an[f"animation.qol_{NAME}.{n}"]["animation_length"] * FPS))]
    with tempfile.TemporaryDirectory() as d:
        J = [(k, *j, d) for k, j in enumerate(only or J)]
        with ProcessPoolExecutor(int(os.environ.get("JOBS", 10))) as p: list(p.map(shot, J))
        if only: b.kit.sheet([Image.open(f"{d}/{k:04d}.png") for k in range(len(only))], 4, out)
        else: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{d}/%04d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out], check=True)
MOMENTS = [("idle", 0), ("idle", 2.05), ("walk", .5), ("walk", 2.2), ("strike", .6), ("strike", 1.0), ("scream", .7), ("run", .0), ("run", .35), ("run_bite", .55), ("run_gulp", 1.0), ("swim", 1.0)]
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: write()
    elif a[0] == "check": check()
    elif a[0] == "film": film(a[1])
    elif a[0] == "sheet": film(a[1], MOMENTS)
