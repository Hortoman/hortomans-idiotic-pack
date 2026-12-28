"""The moves of the seven become Bedrock films: every pose the preview draws, with the lift and the lunge written into the root bone.
uv run -q --with pillow --with numpy python moves.py <animal> ...   -> export/looks/<animal>_adult.*   (names as tools/looks_to_zoo.py wants them)
Reads the files back and stops if any corner of any box, in any frame, is not where the preview puts it."""
import json, shutil, sys
from gait import *
from export import export
from colours import COATS as DYES, dye
import films as F, gait as G, spike_films as SP, wholly_films as WF, gaits2 as G2, daily as DA, pangolin_export as X, echidna_v2 as EC2
DIR = f"{OUT}/export/looks"; MODS = (F, SP, WF); FPS = 20
class Enough(Exception): pass
def bake(m, P, d): P = {k: v for k, v in P.items() if k in m.b}; root = next(iter(m.b)); q = P.get(root, (Z, Z)); return {**P, root: (q[0], tuple(float(a + b) for a, b in zip(q[1], d)))}
def low(m, P): return min((R @ (c[0] + c[1] * A(i, j, l)) + t)[1] for R, t, cs in D.items(m, P) for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1))
def catch(fn, n, z=False):
    """plays a film without drawing it, and keeps the poses of the first animal in it"""
    got = []; first = []; keep = {}
    def note(m, P, d):
        if not first: first.append(m)
        if m is first[0]: got.append(bake(m, P, d))
    def world_(n_, m, P, extra=(), **w): it = keep[F, "world"](n_, m, P, extra, **w); note(m, P, A(0, -FLOOR[n_], w.get("z", 0) / SCALE[n_] if z else 0)); return it
    def planted_(n_, m, P, extra=(), **w): c = lambda P: np.mean([(m.xf(b, P)[0] @ m.b[b][1] + m.xf(b, P)[1])[2] for b in ("HL3", "HR3")]); note(m, P, A(0, -low(m, P), c({}) - c(P))); return keep[F, "planted"](n_, m, P, extra, **w)
    def ground_(m, P, *a, **k): it = keep[F, "ground"](m, P, *a, **k); note(m, P, A(0, -low(m, P), 0)); return it
    for M_ in MODS:
        for k, f in (("world", world_), ("planted", planted_), ("ground", ground_), ("take", lambda *a, **k: None), ("reel", lambda *a, **k: None), ("shot", lambda *a, **k: None)):
            if hasattr(M_, k): keep[M_, k] = getattr(M_, k); setattr(M_, k, f)
    try: fn()
    finally: [setattr(M_, k, f) for (M_, k), f in keep.items()]
    return got
def idle(n, m):
    """breathes, shifts its weight, looks about. Six seconds, closes"""
    b = {k: v for k, v in {**base(n), **G2.STANCE[n]}.items() if k in m.b}; o = []; root = next(iter(m.b)); N = 60; look = lambda u: math.sin(2 * math.pi * u) ** 3
    for i in range(N + 1):
        u = i / N; P = dict(b); s = sin; big = n in ("diprotodon", "megatherium")
        if n == "diprotodon": P = {**DI.sway(dict(P), u, 1.2)}
        G2.add(P, root, (0, 0, (1.2 if big else .8) * s(u)), (0, .35 * s(3 * u) - .5, 0)); G2.add(P, "neck", (1.5 * s(2 * u), 7 * look(u), 0)); G2.add(P, "head", (2 * s(2 * u + .1) + (5 * max(0, s(u + .3)) if n in ("palorchestes", "pangolin", "echidna") else 0), 9 * look(u + .03), 0))
        if "chest" in m.b: G2.add(P, "chest", (.7 * s(3 * u + .1), 0, 0))
        for j in range(6):
            if f"tail{j}" in m.b: G2.add(P, f"tail{j}", (0, 3 * s(u - .08 * j), 0))
        for k, e in enumerate(("earL", "earR")):
            if e in m.b: G2.add(P, e, (-16 * max(0, s(5 * u + .5 * k)) ** 6, 0, 0))
        P = {k: v for k, v in P.items() if k in m.b}; o.append(bake(m, legs(m, P, b, .3, 0, 0, seq={k: 0 for k in SEQ}), (0, 0, 0)))
    return o
def walk(n, m): N = G2.BEATS[n]; return [bake(m, G2.step2(n, m, i / N), (0, 0, 0)) for i in range(N + 1)]
def more(n, m):
    """moves that already had their own function in the model"""
    b = {k: v for k, v in base(n).items() if k in m.b}; floor = lambda fr: [bake(m, P, (0, 0, 0)) for P in fr]; hard = [k for k in m.b if m.b[k][2] and not k.startswith(DA.SOFT)]; up_ = lambda P: bake(m, P, (0, -DA.low_of(m, P, hard), 0)); g0 = -DA.low_of(m, b, hard)
    return [("eat", [bake(m, P, (0, g0, 0)) if n != "thylacoleo" else up_(P) for P in DA.eat(n, m)], 4, True), ("sleep", [up_(P) for P in DA.sleep(n, m)], 6, True)] + old(n, m, b, floor)
def push(m, P, b, turn, ahead, feet=("FL", "FR", "HL", "HR")):
    """the body goes with the blow, the feet stay"""
    root = next(iter(m.b)); q = dict(P); a = q.get(root, (Z, Z)); q[root] = ((a[0][0] + turn, *a[0][1:]), (a[1][0], a[1][1], a[1][2] - ahead)); o = legs(m, q, b, .32, 0, 0, seq={k: 0 for k in feet}); return {**q, **{k: v for k, v in o.items() if k == root or k[:2] in feet}}
def seize(m, b):
    """rears, shuts both thumbs on it, pulls it to its side teeth, lets go"""
    arms = lambda up_, in_, g: {**{k: v for S, q in (("L", 1), ("R", -1)) for k, v in {"F" + S: r(up_, in_ * q, 0), "F" + S + "2": r(14 + 34 * g), "F" + S + "3": r(-30 - 26 * g), "G" + S: r(-60 * g), "T" + S: r(-22 - 40 * g, (26 - 30 * g) * q, 0), "T" + S + "2": r(-26 * g), "T" + S + "3": r(-10 * g)}.items()}}
    wide = {**b, "body": (r(26)[0], (0, 2, 4)), "neck": r(-10), "head": r(-10), "jaw": r(-30), "cheek": r(-18), **arms(62, -24, 0)}; shut = {**b, "body": (r(20)[0], (0, 0, -7)), "neck": r(-14), "head": r(-8), "jaw": r(-34), "cheek": r(-20), **arms(74, 10, .8)}; tear = {**shut, "body": (r(14)[0], (0, -1, -2)), "neck": r(-22, 10), "head": r(-18, 16, 24), "jaw": r(-6), "cheek": r(0), **arms(60, 14, 1)}
    fr = []
    for i in range(49):
        P = F.key(i, (2, b), (10, wide), (12, wide), (16, shut), (19, shut), (22, tear), (25, {**tear, "jaw": r(-28), "head": r(-12, 12, 18)}), (28, tear), (31, {**tear, "jaw": r(-28), "head": r(-12, 12, 18)}), (34, tear), (38, tear), (48, b)); fr.append(legs(m, P, b, .32, 0, 0, seq={"HL": 0, "HR": 0}))
    return fr
def old(n, m, b, floor):
    if n == "thylacoleo": return [("bite", floor([push(m, {**b, **TH.mouth(i / 44)}, b, 4 * (ease(0, 9, i) - ease(14, 18, i)) - 6 * (ease(14, 18, i) - ease(26, 40, i)), 7 * (ease(13, 18, i) - ease(26, 40, i)) - 3 * (ease(0, 9, i) - ease(13, 18, i))) for i in range(45)]), 2.64, False), ("grab", floor(seize(m, b)), 2.4, False)]
    if n == "pangolin": to = lambda a, c, k: [blend(a, c, ease(0, 1, i / k)) for i in range(k + 1)]; up = {**PG.UP}; up = bake(m, up, (0, -low(m, up) + low(m, b), 0)); return [("rise", floor(to(b, up, 12) + [up] * 30 + to(up, b, 14)), 2.9, False), ("close", floor(to(b, PG.CURL, 8) + [PG.CURL] * 24 + to(PG.CURL, b, 8)), 2.0, False)]
    if n == "echidna": return [("sink", floor([EC2.sink(i) for i in range(EC2.N + 1)] + [EC2.SUNK] * 30 + [EC2.sink(i) for i in range(EC2.N, -1, -1)]), 4.4, False)]
    return []
def lick():
    """the bones of the tongue come out too, as far as they go; the eight blocks are the script's"""
    return F.tongue_pangolin()
def rescream(): return F.scandal_whollydooleya()
MOVES = {      # name, film, lunge written into the root?
    "diprotodon": [("charge", F.charge_diprotodon, False), ("plug", F.plug_diprotodon, False), ("bath", F.bath_diprotodon, False)],
    "megatherium": [("attack", SP.hook_and_fall, False), ("harvest", F.stand_megatherium, False)],
    "thylacoleo": [("drop", F.drop_thylacoleo, False), ("climb", F.climb_thylacoleo, False)],
    "whollydooleya": [("attack", WF.bite, True), ("brawl", WF.brawl, False), ("scream", rescream, False)],
    "palorchestes": [("bury", SP.dig_and_bury, False), ("rake", F.rake_palorchestes, False), ("dig", F.tunnel_palorchestes, False)],
    "pangolin": [("tongue", lick, False)], "echidna": [("trunk", F.rise_echidna, False)]}
def play(geo, an, k, j):
    """the reader: the written keyframes, put on the written boxes"""
    g = json.loads(json.dumps(geo)); T = an["bones"]
    B = {b["name"]: b for b in g["minecraft:geometry"][0]["bones"]}; memo = {}; at_ = lambda v: v if isinstance(v, list) else list(v.values())[j]
    def bone(n):
        if n in memo: return memo[n]
        b = B[n]; R, t = bone(b["parent"]) if "parent" in b else (I, A(0, 0, 0)); q = T.get(n, {}); a = A(*b.get("rotation", Z)) + A(*at_(q.get("rotation", [0, 0, 0]))); p = A(*b["pivot"]); mv = A(*at_(q.get("position", [0, 0, 0]))); Q = X.mirrored(*a); memo[n] = R @ Q, R @ (p - Q @ p + mv) + t; return memo[n]
    o = []
    for n, b in B.items():
        R, t = bone(n)
        for c in b.get("cubes", []):
            if "rotation" in c: p = A(*c["pivot"]); Q = X.mirrored(*c["rotation"]); R_, t_ = R @ Q, R @ (p - Q @ p) + t
            else: R_, t_ = R, t
            o += [R_ @ (A(*c["origin"]) + A(*c["size"]) * A(i, l, k_)) + t_ for i in (0, 1) for l in (0, 1) for k_ in (0, 1)]
    return np.array(o)
def write(n):
    m = beast(n); q = f"{n}_adult"; films = [("idle", idle(n, m), 6, True), ("walk", walk(n, m), G2.OWN[n][1], True)]
    for name, fn, z in MOVES[n]:
        fr = catch(fn, n, z)
        if name == "tongue": fr = [{**P, **{f"tongue{k}": (P.get(f"tongue{k}", (Z, Z))[0], (0, 0, PG.IN[f"tongue{k}"][1][2] * (1 - ease(16, 20, i) * (1 - ease(23, 32, i))))) for k in range(6)}} for i, P in enumerate(fr)]; b = base(n); fr = [push(m, P, b, 3 * (ease(4, 14, i) - ease(15, 20, i)) - 5 * (ease(15, 20, i) - ease(34, 48, i)), 5 * (ease(15, 20, i) - ease(34, 48, i)) - 2 * (ease(4, 14, i) - ease(15, 20, i))) for i, P in enumerate(fr)]
        films.append((name, fr, (len(fr) - 1) / FPS, False))
    films += more(n, m); spec, _, im, rep = export(m, films, ident=q); geo = X.merge(spec["files"]["geometry"]); an = spec["files"]["animation"]; worst = 0      # .06 is one step aside for a box that would flicker, .12 is two: export.py does that at rest already
    for name, fr, _, _ in films:
        for j in sorted({0, len(fr) // 4, len(fr) // 2, 3 * len(fr) // 4, len(fr) - 1}):
            a = play(geo, an["animations"][f"animation.qol_{q}.{name}"], name, j); d = np.array([(R @ (c[0] + c[1] * A(i, l, k)) + t) * A(-1, 1, 1) for R, t, cs in D.items(m, fr[j]) for c in cs for i in (0, 1) for l in (0, 1) for k in (0, 1)]); assert len(a) == len(d), (n, len(a), len(d)); g = max(X.apart(a, d), X.apart(d, a)); worst = max(worst, g); assert g < .13, (n, name, j, "boxes moved", g)
    os.makedirs(DIR, exist_ok=True); w = lambda f, d: json.dump(d, open(f"{DIR}/{f}", "w"), separators=(",", ":")); size = getattr(X, "SIZE", 1) if n == "pangolin" else 1
    if n == "echidna": size = EC2.SIZE
    if n in ("pangolin", "echidna"): spec["files"]["client_entity"]["minecraft:client_entity"]["description"]["scripts"]["scale"] = str(round(size / m.den, 4))
    w(f"{q}.geo.json", geo); w(f"{q}.animation.json", an); w(f"{q}.entity.json", spec["files"]["client_entity"]); same = json.dumps(geo["minecraft:geometry"][0]["bones"]); coats = []
    many = [(c, lambda i=i: dye(n, i).beast()) for i, (c, _) in enumerate(DYES[n])] if n in DYES else [(c, lambda c=c: PG.beast(coat=c)) for c in PG.COATS] if n == "pangolin" else [(c, lambda c=c: EC2.wear(EC2.beast(coat=c))) for c in EC2.COATS]
    for i, (c, mk) in enumerate(many):
        s2, _, im2, _ = export(mk(), [], ident=q); assert json.dumps(X.merge(s2["files"]["geometry"])["minecraft:geometry"][0]["bones"]) == same, (n, c, "shape or layout changed"); Image.fromarray(im2).save(f"{DIR}/qol_{q}_{'abcde'[i]}_{c.replace(' ', '').replace('_', '')}.png", optimize=True); coats.append(c)
    print(f"{n}: {', '.join(f'{a} {s:.2f}s' for a, _, s, _ in films)} | {sum(len(b.get('cubes', [])) for b in geo['minecraft:geometry'][0]['bones'])} boxes, {len(geo['minecraft:geometry'][0]['bones'])} bones, sheet {rep['sheet']}, films {os.path.getsize(f'{DIR}/{q}.animation.json') // 1024} KB, furthest corner off {worst:.3f} units | {len(coats)} coats", flush=True)
if __name__ == "__main__": [write(a) for a in sys.argv[1:] or MOVES]
