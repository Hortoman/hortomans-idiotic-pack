"""A new body for a mob that is already in the pack. Its joints, moves, size and behaviour stay; only boxes and paint change.
    python3 remodel.py list                    what there is, plainest first
    python3 remodel.py start mantis            writes mobs/mantis.py out of today's model, to be improved
    python3 remodel.py start wasp --from mantis    the same for a creature that does not exist yet: picture only
    python3 remodel.py look mantis             pictures/mantis.webp: before above, after below, and what is wrong
    python3 remodel.py apply [mantis]          into the pack; without a name, every one in applied.txt (after any old generator)
    python3 remodel.py undo mantis             today's model comes back
Needs numpy and pillow."""
import importlib.util, json, re, shutil, sys
from paint import *
import export as E
from pangolin_export import mirrored
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; RP = ROOT / "QoL_RP"; OLD = HERE / "old"; DONE = HERE / "applied.txt"
E.SIDE = re.compile(r"$^"); HOLE_ = (1, 254, 1); _faces = kit.faces       # HOLE_ stands for "no texel here" until the sheet is packed
E.faces = lambda c: {k: (*q[:4], np.where(np.isnan(q[4]), A(*HOLE_), q[4])) for k, q in _faces(c).items()}
load = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); flip = lambda v: (-v[0], -v[1], v[2])
class Body(M):
    """the old joints, empty. Coordinates: front is -z, y is up, one unit is a pixel. A joint that is turned holds its boxes as they were before the turn"""
    def __init__(s, name, old, k=1.0):
        super().__init__(name, 1); s.k = k; s.old = old; s.free = set()
        for n, (par, piv, _) in old.b.items(): M.bone(s, n, par, piv, [], old.rest[n])
    def _fit(s, cubes, piv):
        o = []
        for c in cubes:
            for q in flat(c):
                lo, size = np.asarray(q[0], float), np.maximum(np.asarray(q[1], float), .02); f = q[2]; f = f.bind(*(q[3].get('whole') if q[3] else None) or (lo, size), np.asarray(piv, float) / s.k) if isinstance(f, Mat) else f
                if s.k != 1: g_ = f; f = Paint((lambda g: lambda x, y, z: g(x / s.k, y / s.k, z / s.k))(g_), getattr(g_, "res", 1) / s.k)
                o.append([lo * s.k, size * s.k, f, {}])
        return o
    def on(s, joint, *cubes):
        """boxes that hang from an old joint"""
        if joint not in s.b: raise SystemExit(f"no joint '{joint}'; there are: {', '.join(s.b)}")
        s.b[joint][2].extend(s._fit(cubes, s.b[joint][1]))
    def turn(s, joint, pivot, turn, *cubes, both=False):
        """boxes with a turn of their own (degrees about x, y, z, round pivot), carried by an old joint: spikes, plates, feathers, bristles.
        A joint in the middle has no twin: both=True draws the other side too (and so does pair() for plain boxes)"""
        if both: s.turn(joint, (-pivot[0], *pivot[1:]), (turn[0], -turn[1], -turn[2]), *pair(*cubes)[1::2])
        p = np.asarray(pivot, float) * s.k; M.bone(s, f"~{len(s.b)}", joint, tuple(p), s._fit(cubes, p), turn)
    def curve(s, joint, at, turn, bend, lengths, w0, w1, mat, flat=1.0, both=False):
        """a chain that bends: claw, horn, feeler, tail tip, tongue. Without a turn it hangs down (-y); every piece is turned by bend more than the last"""
        p, t = np.array(at, float), np.array(turn, float); n = len(lengths)
        for i, L in enumerate(lengths):
            w = w0 + (w1 - w0) * (i + .5) / n; s.turn(joint, tuple(p), tuple(t), [p - A(w / 2, L, w * flat / 2), A(w, L + w * .3, w * flat), run(mat, i / n, 1 / n), {}], both=both); p = p + rot(*t) @ A(0., -L, 0.); t = t + A(*bend)
    def mirror(s):
        """what was drawn on one side only is copied to the other"""
        tw = twins(s.old)
        drawn = {a for a in tw if s.b[a][2] or any(n[0] == "~" and s.b[n][0] == a for n in s.b)}
        for a, b in tw.items():
            if a in drawn and b not in drawn:
                s.b[b][2].extend(map(other, s.b[a][2]))
                for n in [n for n in s.b if n[0] == "~" and s.b[n][0] == a]: p = s.b[n][1]; r_ = s.rest[n]; M.bone(s, f"~{len(s.b)}", b, (-p[0], p[1], p[2]), list(map(other, s.b[n][2])), (r_[0], -r_[1], -r_[2]))
        return s
def other(c): g = c[2]; return [A(-c[0][0] - c[1][0], c[0][1], c[0][2]).astype(float), c[1].copy(), Paint(lambda x, y, z: g(-x, y, z), getattr(g, "res", 1)), {}]
def twins(m):
    """the joint on the other side: same place in a mirror, hanging from the same or from its parent's twin"""
    t = {}
    for a, (par, p, _) in m.b.items():
        ra = m.rest[a]; ok = [b for b, (pb, q, _) in m.b.items() if pb == t.get(par, par) and np.allclose((-p[0], p[1], p[2]), q, atol=.06) and np.allclose(rot(ra[0], -ra[1], -ra[2]), rot(*m.rest[b]), atol=.02)]
        strip = lambda n: re.sub(r"[LR](?=\d*$)|\d+$", "", n); ok.sort(key=lambda b: (strip(b) != strip(a), b == a and bool(re.search(r"[LR]\d*$", a)) and any(o != a and strip(o) == strip(a) for o in ok), b != a)); t[a] = ok[0] if ok else a
    return t
# reading the pack ---------------------------------------------------------------------------------------------------------------------------
def files(): return {g["description"]["identifier"]: p for p in sorted((RP / "models" / "entity").glob("*.json")) for g in load(p).get("minecraft:geometry", [])}
def client(mob):
    p = RP / "entity" / f"{mob}.entity.json"
    if not p.exists(): raise SystemExit(f"no mob '{mob}'. Try: python3 remodel.py list")
    return load(p)["minecraft:client_entity"]["description"]
def looks(mob):
    """look -> (geometry id, geometry file, texture file)"""
    d = client(mob); F = files(); g = d["geometry"]; return {k: (i, F[i], next(p for p in (RP / f"{t}.png", RP / f"{t}.tga", RP / t) if p.exists())) for k, t in d["textures"].items() for i in [g.get(k) or g.get("default") or next(iter(g.values()))] if i in F}
def was(mob, p): q = OLD / mob / Path(p).name; return q if q.exists() else p
def read(mob, look=None):
    """today's model as it is in the pack, in the space of the kit"""
    L = looks(mob); look = look if look in L else next(iter(L)); gid, gp, tp = L[look]; geo = next(g for g in load(was(mob, gp))["minecraft:geometry"] if g["description"]["identifier"] == gid); im = np.asarray(Image.open(was(mob, tp)).convert("RGBA")).astype(float); tw, th = geo["description"]["texture_width"], geo["description"]["texture_height"]; m = M(mob, 1)
    for b in geo["bones"]:
        p = b.get("pivot", Z); cs = []
        def put_(c, par):
            lo, s = A(*c["origin"]).astype(float), A(*c["size"]).astype(float); e = c.get("inflate", 0); cache = {}; uv = c["uv"]; w, h, d = (math.floor(v) for v in s)
            if isinstance(uv, list): u, v = uv; uv = dict(up=((u + d, v), (w, d)), down=((u + d + w, v + d), (w, -d)), east=((u, v + d), (d, h)), north=((u + d, v + d), (w, h)), west=((u + d + w, v + d), (d, h)), south=((u + 2 * d + w, v + d), (w, h)))
            else: uv = {k: (q["uv"], q.get("uv_size", [0, 0])) for k, q in uv.items()}
            if c.get("mirror"): uv["east"], uv["west"] = uv.get("west"), uv.get("east")
            for f, (ax, sg, ua, ur, va, vr) in E.FACE.items():
                i, j = [k for k in range(3) if k != ax]; cache[ax, sg] = (i, j, 1, 1, np.full((1, 1, 3), np.nan))
                if not uv.get(f): continue
                (x, y), (a, b_) = uv[f]; x, y, a, b_ = (v * k for v, k in ((x, im.shape[1] / tw), (y, im.shape[0] / th), (a, im.shape[1] / tw), (b_, im.shape[0] / th))); x0, x1, y0, y1 = (int(round(v)) for v in (min(x, x + a), max(x, x + a), min(y, y + b_), max(y, y + b_))); t = im[y0:y1, x0:x1]
                if not t.size: continue
                t = t[:, ::-1] if a < 0 else t; t = t[::-1] if b_ < 0 else t; t = t[:, ::-1] if c.get("mirror") else t; t = np.where(t[..., 3:] > 8, t[..., :3], np.nan); t = np.swapaxes(t, 0, 1); t = t[::-1] if ur else t; t = t[:, ::-1] if vr else t; t = t if i == ua else np.swapaxes(t, 0, 1); cache[ax, sg] = (i, j, *t.shape[:2], t)
            return [A(-lo[0] - s[0] - e, lo[1] - e, lo[2] - e), s + 2 * e, None, cache]
        m.bone(b["name"], b.get("parent"), (-p[0], p[1], p[2]), [put_(c, b) for c in b.get("cubes", []) if "rotation" not in c], flip(b.get("rotation", Z)))
        for i, c in enumerate(c for c in b.get("cubes", []) if "rotation" in c): q = c.get("pivot", p); m.bone(f"~{b['name']}{i}", b["name"], (-q[0], q[1], q[2]), [put_(c, b)], flip(c["rotation"]))
    return m
def moves(mob):
    """name -> (seconds, pose at a moment). Turns written as formulas that need the game stand still"""
    all_ = {k: v for p in (RP / "animations").glob("*.json") for k, v in load(p).get("animations", {}).items()}; o = {}
    def val(v): return tuple(float(x) if isinstance(x, (int, float)) else 0. for x in (v if isinstance(v, list) else [v] * 3))
    def at(v, t):
        if not isinstance(v, dict): return A(*val(v))
        g = lambda k: val(k.get("post", k.get("pre")) if isinstance(k, dict) else k); T = sorted((float(k), g(w)) for k, w in v.items()); return A(*[np.interp(t, [a for a, _ in T], [w[i] for _, w in T]) for i in range(3)])
    for n, i in client(mob).get("animations", {}).items():
        if i not in all_: continue
        v = all_[i]; keys = [float(t) for b in v.get("bones", {}).values() for c in b.values() if isinstance(c, dict) for t in c]; o[n] = (v.get("animation_length", max(keys, default=1)), (lambda v: lambda t: {b: (flip(at(c.get("rotation", [0, 0, 0]), t)), (lambda q: (-q[0], q[1], q[2]))(at(c.get("position", [0, 0, 0]), t))) for b, c in v.get("bones", {}).items()})(v))
    return o
def peak(move): s, f = move; T = np.linspace(0, s, 25)[:-1]; return f(max(T, key=lambda t: sum(np.abs(np.array(q)).sum() for q in f(t).values())))
def same_joints(mob, m):
    """other mobs with the same joints at another size, such as the male: they get the new body as well"""
    o = {}
    for p in sorted((RP / "entity").glob("*.entity.json")):
        b = p.name[:-12]
        if b == mob or b.startswith("look_") or not looks(b) or set(looks(b)) != set(looks(mob)): continue
        q = read(b); J = [n for n in m.b if n[0] != "~"]
        if [n for n in q.b if n[0] != "~"] != J: continue
        P, Q = (np.array([v.b[n][1] for n in J], float) for v in (m, q)); k = float((P * Q).sum() / max((P * P).sum(), 1e-9))
        if k < .1: continue
        if np.abs(P * k - Q).max() < .3: o[b] = round(k, 3)
    return o
# a new file ---------------------------------------------------------------------------------------------------------------------------------
NAMES = ("main", "second", "third", "fourth", "fifth", "sixth")
def start(new, mob):
    out = HERE / "mobs" / f"{new}.py"
    if out.exists(): raise SystemExit(f"{out.relative_to(ROOT)} exists already")
    L = list(looks(mob)); old = {k: read(mob, k) for k in L}; m = old[L[0]]; mean = lambda c: (lambda t: t[~np.isnan(t[:, 0])].mean(0) if len(t) and not np.isnan(t).all() else A(128, 128, 128))(np.concatenate([q[4].reshape(-1, 3) for q in c[3].values()]))
    K = [(n, i, mean(c), float(np.prod(np.sort(c[1])[1:]))) for n in m.b for i, c in enumerate(m.b[n][2])]; seeds = []                  # few colours: the largest first, then whatever is far from all of them
    for _, _, c, a in sorted(K, key=lambda q: -q[3]):
        if len(seeds) < 6 and all(np.linalg.norm(c - s) > 44 for s in seeds): seeds.append(c)
    mine = {(n, i): int(np.argmin([np.linalg.norm(c - s) for s in seeds])) for n, i, c, _ in K}; hx = lambda c: "".join(f"{int(round(float(v))):02x}" for v in c)
    pal = {k: {NAMES[j]: hx(np.average([mean(o.b[n][2][i]) for (n, i), g in mine.items() if g == j and n in o.b and i < len(o.b[n][2])] or [seeds[j]], axis=0)) for j in range(len(seeds))} for k, o in old.items()}
    fam = str(load(ROOT / "QoL_BP" / "entities" / f"{mob}.json")) if (ROOT / "QoL_BP" / "entities" / f"{mob}.json").exists() else ""; mat = "shell" if "arthropod" in fam or "ant" in mob else "feathers" if (RP / "animations" / f"{mob}.animation.json").exists() and ".fly" in (RP / "animations" / f"{mob}.animation.json").read_text() else "scales"; tw = twins(m); seen = set(); body = []; n_ = lambda v: f"{round(float(v), 2) + 0.:g}"
    for n, (par, piv, cs) in m.b.items():
        if tw[n] in seen and tw[n] != n: continue
        seen.add(n); two = f"   # and {tw[n]}" if tw[n] != n else ""; row = [f"box({n_(c[0][0] + c[1][0] / 2)}, {n_(c[0][1])}, {n_(c[0][1] + c[1][1])}, {n_(c[0][2])}, {n_(c[0][2] + c[1][2])}, {n_(c[1][0])}, {mat}(K.{NAMES[mine[n, i]]}))" for i, c in enumerate(cs)]; at = ", ".join(map(n_, piv))
        if n[0] == "~": body.append(f'    m.turn("{par}", ({at}), ({", ".join(map(n_, m.rest[n]))}), {", ".join(row)})'); continue
        rest = f"; turned {', '.join(map(n_, m.rest[n]))}" if any(m.rest[n]) else ""; body.append(f"    # {n} on {par}, joint at {at}{rest}{two.replace('   #', ';')}")
        if row: body.append(f'    m.on("{n}", ' + (",\n         ").join(", ".join(row[i:i + 2]) for i in range(0, len(row), 2)) + ")")
    also = same_joints(mob, m) if new == mob else {}; out.parent.mkdir(exist_ok=True); out.write_text(f'''"""{new}: new body on the joints of today's {mob}. Written by remodel.py as a copy of the old boxes: replace them."""
from paint import *
OLD = "{mob}"
{f"ALSO = {also}    # same joints, this many times the size" + chr(10) if also else ""}LOOKS = {{
''' + "".join(f'    "{k}": dict({", ".join(f"{a}={chr(34)}{c}{chr(34)}" for a, c in p.items())}),\n' for k, p in pal.items()) + '''}
def shape(m, K):
    """one side is enough: what has a twin is copied to it"""
''' + "\n".join(body) + "\n", encoding="utf-8"); print(f"{out.relative_to(ROOT)}: {sum(len(c) for _, _, c in m.b.values())} boxes on {len(m.b)} joints, {len(L)} looks")
def model(new):
    p = HERE / "mobs" / f"{new}.py"
    if not p.exists(): raise SystemExit(f"first: python3 remodel.py start {new}")
    s = importlib.util.spec_from_file_location(f"mob_{new}", p); q = importlib.util.module_from_spec(s); s.loader.exec_module(q); return q
def build(q, look, mob=None): mob = mob or q.OLD; m = Body(mob, read(mob, look), getattr(q, "ALSO", {}).get(mob, 1)); q.shape(m, Look(q.LOOKS[look])); return m.mirror()
# looking ------------------------------------------------------------------------------------------------------------------------------------
def pts(items): return np.array([R @ (c[0] + c[1] * A(i, j, l)) + t for R, t, cs in items for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1)])
def scene(items, ref, yaw, W, H, pitch=9): V = rot(pitch, 0, 0) @ rot(0, yaw, 0); p = (pts(ref) @ V.T)[:, :2]; lo, hi = p.min(0), p.max(0); s = min(W * .92 / (hi[0] - lo[0]), H * .92 / (hi[1] - lo[1])); c = (lo + hi) / 2; return shot(items, yaw, pitch, s, W / 2 - c[0] * s, H / 2 + c[1] * s, W, H)
def loose(m):
    """boxes that touch nothing: in the game they float"""
    it = [(n, R, t, c) for n in m.b for R, t in [m.xf(n, {})] for c in m.b[n][2]]; o = []
    for a, (n, R, t, c) in enumerate(it):
        g = np.stack(np.meshgrid(*[np.linspace(c[0][i], c[0][i] + c[1][i], max(2, min(9, int(c[1][i] / 1.5) + 2))) for i in range(3)], indexing="ij"), -1).reshape(-1, 3) @ R.T + t
        if not any(((q > d[0] - .35) & (q < d[0] + d[1] + .35)).all(1).any() for b, (_, S, u, d) in enumerate(it) if b != a for q in [(g - u) @ S]): o.append(n if n[0] != "~" else f"{m.b[n][0]} (turned)")
    return sorted(set(o))
def check(m, old, same=True):
    a, b = pts(D.items(old, {})), pts(D.items(m, {})); n = sum(len(c) for _, _, c in m.b.values()); bad = []
    empty = [k for k, (_, _, c) in old.b.items() if c and not m.b[k][2] and not any(q[0] == "~" and m.b[q][0] == k for q in m.b) and k[0] != "~"]; was_ = loose(old); fl = [n for n in loose(m) if n not in was_]
    if empty: bad.append(f"nothing drawn on: {', '.join(empty)}")
    if fl: bad.append(f"floating boxes on: {', '.join(fl)}")
    if n > 1020: bad.append(f"{n} boxes; nobody has tried more than 1,020 on a phone (the budget: performance.md)")
    if same:
        if abs(a[:, 1].min() - b[:, 1].min()) > 1: bad.append(f"the feet are {b[:, 1].min() - a[:, 1].min():+.1f} pixels off the ground they had")
        for i, w in enumerate(("wide", "high", "long")):
            k = np.ptp(b[:, i]) / np.ptp(a[:, i])
            if not .85 < k < 1.2: bad.append(f"{k:.2f} times as {w} as before: blows and saddle were set for the old size")
    return n, bad
def look(new):
    q = model(new); L = list(q.LOOKS); old, m = read(q.OLD, L[0]), build(q, L[0]); mv = moves(q.OLD); hit = next((k for k in ("attack", "strike", "angry", "swoop") if k in mv), None); go = next((k for k in ("walk", "move", "swim", "fly", "ground") if k in mv), None); W, H = 460, 380; rows = []
    poses = [({}, 138), ({}, 92), (peak(mv[hit]) if hit else {}, 138 if hit else 200), (mv[go][1](mv[go][0] * .25) if go else {}, 40)]
    for b in (old, m): rows += [scene(D.items(b, P), D.items(old, P) + D.items(m, P), yaw, W, H) for P, yaw in poses]
    for r_ in (0, 4): s = rows[r_].resize((W // 5, H // 5), Image.LANCZOS); rows[r_].paste(s, (6, 6))                                         # as seen in the game, some twenty blocks away
    if len(L) > 1: rows += [scene(D.items(b, {}), D.items(b, {}), 138, W, H) for b in (build(q, k) for k in L[:4])]
    (HERE / "pictures").mkdir(exist_ok=True); p = HERE / "pictures" / f"{new}.webp"; sheet(rows, 4, p); n, bad = check(m, old, new == q.OLD); print(f"{p.relative_to(ROOT)}: {sum(len(c) for _, _, c in old.b.values())} -> {n} boxes"); [print("  look at this:", b) for b in bad]
# into the pack ------------------------------------------------------------------------------------------------------------------------------
def carried(bones):
    """turned boxes go into the joint that carries them"""
    by = {b["name"]: b for b in bones}
    for b in bones:
        if b["name"][0] == "~": by[b["parent"]].setdefault("cubes", []).extend({"origin": c["origin"], "size": c["size"], "pivot": b["pivot"], **({"rotation": b["rotation"]} if "rotation" in b else {}), "uv": c["uv"]} for c in b.get("cubes", []))
    return [b for b in bones if b["name"][0] != "~"]
def written(q, mob):
    """look -> (geometry id, bones, width, height, picture)"""
    o = {}
    for k, (gid, gp, tp) in looks(mob).items():
        m = build(q, k, mob); rects = []; bones = carried(E.part(m, list(m.b), lambda b: m.b[b][2], rects, dict(faces=0, hidden=0, nudged=0))); im, W, H = E.pack(rects); im = im.copy(); im[(im[..., :3] == HOLE_).all(-1)] = 0
        for g, b, *_ in o.values(): assert g != gid or b == bones, f"{mob}: the looks share one model in the pack, but '{k}' has other boxes. Only colours may differ"
        o[k] = (gid, bones, W, H, im)
    return o
def rejoined(old, new):
    """every old joint stays as it was written, with whatever else it carries; only its boxes are other ones"""
    by = {b["name"]: b for b in new}; assert [b["name"] for b in old] and set(by) == {b["name"] for b in old}, "joints missing or added"
    for b in old: n = by[b["name"]]; assert b.get("parent") == n.get("parent") and np.allclose(b.get("pivot", Z), n["pivot"], atol=.002) and np.allclose(b.get("rotation", Z), n.get("rotation", Z), atol=.002), (b["name"], "the joint moved")
    return [{**{k: v for k, v in b.items() if k not in ("cubes", "mirror", "inflate")}, **({"cubes": by[b["name"]]["cubes"]} if by[b["name"]].get("cubes") else {})} for b in old]
def apply(new):
    q = model(new)
    if new != q.OLD: raise SystemExit(f"{new} is not in the pack yet: a new mob needs a behaviour first (mob recipe)")
    for mob in (q.OLD, *getattr(q, "ALSO", {})):
        L = looks(mob); miss = set(L) - set(q.LOOKS); assert not miss, f"{mob}: no colours for {miss}"; w = written(q, mob); (OLD / mob).mkdir(parents=True, exist_ok=True)
        for k, (gid, gp, tp) in L.items():
            for p in (gp, tp):
                if not (OLD / mob / p.name).exists(): shutil.copyfile(p, OLD / mob / p.name)
            _, bones, W, H, im = w[k]; d = load(gp)
            for g in d["minecraft:geometry"]:
                if g["description"]["identifier"] == gid: g["description"].update(texture_width=W, texture_height=H); g["bones"] = rejoined(g["bones"], bones)
            gp.write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8"); Image.fromarray(im).save(tp, optimize=True)
        print(f"{mob}: in the pack, {sum(len(b.get('cubes', [])) for b in bones)} boxes, sheet {W}x{H}")
    names = set(DONE.read_text().split()) if DONE.exists() else set(); DONE.write_text("\n".join(sorted(names | {new})) + "\n")
def undo(new):
    q = model(new)
    for mob in (q.OLD, *getattr(q, "ALSO", {})):
        for gid, gp, tp in looks(mob).values():
            for p in (gp, tp):
                if (OLD / mob / p.name).exists(): shutil.copyfile(OLD / mob / p.name, p)
        shutil.rmtree(OLD / mob, ignore_errors=True); print(f"{mob}: as it was")
    left = [n for n in DONE.read_text().split() if n != new] if DONE.exists() else []; DONE.unlink(missing_ok=True)
    if left: DONE.write_text("\n".join(left) + "\n")
def list_():
    o = []; done = DONE.read_text().split() if DONE.exists() else []
    for p in sorted((RP / "entity").glob("*.entity.json")):
        mob = p.name[:-12]; e = ROOT / "QoL_BP" / "entities" / f"{mob}.json"
        if mob.startswith("look_") or not e.exists() or not load(e)["minecraft:entity"]["description"].get("is_spawnable") or not looks(mob): continue
        m = read(mob); o.append((sum(len(c) for _, _, c in m.b.values()), mob, len([b for b in m.b if b[0] != "~"]), len(looks(mob)), "new model in the pack" if mob in done else "new model drawn" if (HERE / "mobs" / f"{mob}.py").exists() else ""))
    print("boxes joints looks"); [print(f"{n:5} {j:6} {l:5}  {mob}  {s}") for n, mob, j, l, s in sorted(o)]
if __name__ == "__main__":
    a = sys.argv[1:] or [""]
    if a[0] == "list": list_()
    elif a[0] == "start" and len(a) > 1: start(a[1], a[3] if "--from" in a else a[1])
    elif a[0] == "apply": [apply(n) for n in (a[1:] or (DONE.read_text().split() if DONE.exists() else []))]
    elif a[0] in ("look", "undo") and len(a) > 1: [globals()[a[0]](n) for n in a[1:]]
    else: print(__doc__)
