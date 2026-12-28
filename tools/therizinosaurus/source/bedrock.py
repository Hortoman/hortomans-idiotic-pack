"""Bedrock files of the Therizinosaurus, one folder for each shape: model, textures, moves.
    uv run --with pillow --with numpy python bedrock.py [crane young ...]     -> ../models/<shape>/
Stops if a coat changes the shape, or if a written box does not land where the drawing has it
(a side that would flicker against another one is moved .06 units, up to twice)."""
import json, re, sys
from concurrent.futures import ProcessPoolExecutor
from therizinosaurus import *
import export as E
from pangolin_export import apart, corners, drawn, mirrored
E.SIDE = re.compile(r"^(U|F|W|V|X|T|S|M|P|C|lid|lidd|brow|drop)([LR])(\d*)$")
HOLE_ = (1, 254, 1)                              # stands for "no texel here" until the sheet is packed
_faces = kit.faces
E.faces = lambda c: {k: (*q[:4], np.where(np.isnan(q[4]), A(*HOLE_), q[4])) for k, q in _faces(c).items()}
STEP = 36 * K_ / .62                             # pixels of ground for each turn of the walk
MOVES = dict(idle=(6, True, idle), walk=(1.4, True, lambda m, t: walk(m, t * STEP)), warn=(5, False, warn), attack=(5.3, False, attack), snub=(5, False, snub), soft=(5.3, False, soft), comb=(3.6, False, comb), wind=(5, True, wind), copy=(8, False, copy_))
SHAPES = dict(crane=(("crane", "umber", "moss", "night", "ivory"), {}), cassowary=(("night",), dict(show="cassowary")), pheasant=(("moss",), dict(show="pheasant")), hornbill=(("ink",), dict(show="hornbill")), canon=(("earth",), dict(show="canon")), female=(("crane",), dict(female=True)), young=(("crane",), dict(young=True)))
def moves(m): return [(n, [f(m, i / round(s * 10)) for i in range(round(s * 10) + 1)], s, lp) for n, (s, lp, f) in MOVES.items() if (n in ("idle", "walk", "copy") if m.young else n != "copy")]
def merge(geo):
    """feather plates and claw joints (`~`) become turned boxes of the bone that carries them; a chain of joints bends about x only, so one turn about one point says it all"""
    for g in geo["minecraft:geometry"]:
        by = {b["name"]: b for b in g["bones"]}; first = lambda b: [q for q in ("pivot", "rotation") if q in b]
        for b in g["bones"]:
            if b["name"][0] != "~": continue
            chain = [b]
            while chain[0]["parent"][0] == "~": chain.insert(0, by[chain[0]["parent"]])
            if len(chain) == 1: turn = {k: b[k] for k in first(b)}
            else:
                R, t = I, A(0., 0, 0); a = 0
                for o in chain: p, q = A(*o["pivot"]), o.get("rotation", Z); assert not q[1] and not q[2], b["name"]; Q = mirrored(*q); t = R @ (p - Q @ p) + t; R = R @ Q; a += q[0]
                p = np.linalg.lstsq(I - R, t, rcond=None)[0]; p[0] = b["pivot"][0]; assert np.abs((I - R) @ p - t).max() < 1e-6, b["name"]; turn = dict(pivot=[E.num(v) for v in p], rotation=[E.num(a), 0, 0])
            by[chain[0]["parent"]].setdefault("cubes", []).extend({"origin": c["origin"], "size": c["size"], **turn, "uv": c["uv"]} for c in b.get("cubes", []))
        g["bones"] = [b for b in g["bones"] if b["name"][0] != "~"]
    return geo
def write(shape):
    out = HERE / "models" / shape; out.mkdir(parents=True, exist_ok=True); w = lambda f, d: (out / f).write_text(json.dumps(d, separators=(",", ":"))); name = f"therizinosaurus_{shape}"; first = None; coats, kind = SHAPES[shape]
    for coat in coats:
        m = beast(coat, **kind); mv = moves(m) if first is None else []; assert not any(b[0] == "~" for _, fr, *_ in mv for P in fr for b in P); spec, skull, im, rep = E.export(m, mv, ident=name); geo = merge(spec["files"]["geometry"]); s = json.dumps(geo)
        im = im.copy(); im[(im[..., :3] == HOLE_).all(-1)] = 0; Image.fromarray(im).save(out / f"qol_{name}_{coat}.png", optimize=True)
        if first is None:
            first = s; a, b = corners(geo), drawn(m); gap = max(apart(a, b), apart(b, a)); assert gap < .15 and len(a) == len(b), (shape, "boxes moved", gap)
            d = spec["files"]["client_entity"]["minecraft:client_entity"]["description"]; d["textures"] = {"default" if c == coat else c: f"textures/entity/qol_{name}_{c}" for c in coats}
            w(f"{name}.geo.json", geo); w(f"{name}.animation.json", spec["files"]["animation"]); w(f"{name}.entity.json", spec["files"]["client_entity"]); w(f"{name}_skull.geo.json", merge(skull))
            print(f"{shape}: {len(a) // 8} boxes, {len(geo['minecraft:geometry'][0]['bones'])} bones, sheet {rep['sheet']}, {rep['filled']:.0%} full, scale {1 / m.den:.3f}, furthest corner off {gap:.3f} units", flush=True)
        assert s == first, (shape, coat, "another shape or layout")
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as p: list(p.map(write, sys.argv[1:] or SHAPES))
