"""Bedrock files of the giant echidna: three forms, five coats, young, skull, and the controller that hides its pieces. Same method as pangolin_export.py.
uv run -q --with pillow --with numpy python echidna_export.py needles|thorns|crest|young ...   -> export/echidna/
Stops if a coat changes shape or texture layout, or if the written boxes do not land where the preview draws them."""
import json, sys
import echidna_v2 as E, pangolin_export as X
from echidna_v2 import *
from export import export
DIR = f"{OUT}/export/echidna"; os.makedirs(DIR, exist_ok=True)
K = 10; to = lambda a, b: [blend(a, b, ease(0, 1, i / K)) for i in range(K + 1)]
def upright():
    """standing against a trunk, with the lift in the root so that the feet stay on the ground"""
    m = wear(beast()); low = lambda P: min((R @ (c[0] + c[1] * A(i, j, l)) + t)[1] for R, t, cs in D.items(m, P) for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1)); return {**UP, "hips": (UP["hips"][0], (0, -low(UP), 0))}
W2 = {**WALK, "FL": r(20), "FL2": r(-14), "FR": r(-16), "FR2": r(10), "HL": r(18), "HL2": r(-10), "HR": r(-12), "HR2": r(8), "hips": r(0, -3, -4), "chest": r(0, 5, 0)}
FILMS = lambda: [("stand", [STAND], 1, True), ("walk", [blend(WALK, W2, .5 - .5 * math.cos(2 * math.pi * i / 8)) for i in range(9)], .8, True), ("rise", to(STAND, upright()), .8, False), ("sink", [sink(i) for i in range(N + 1)], 1.45, False), ("sunk", [SUNK], 1, True), ("nose", to(SUNK, NOSE), .7, False), ("flat", to(STAND, FLAT), .5, False)]
YOUNG = lambda: [("stand", [STAND], 1, True), ("walk", FILMS()[1][1], .6, True), ("sink", to(STAND, YOUNG_SUNK), 1.2, False)]
def write(make, name, films, skull=False):
    first = None; kb = 0; w = lambda f, d: json.dump(d, open(f"{DIR}/{f}", "w"), separators=(",", ":"))
    for i, coat in enumerate(COATS):
        m = make(coat); spec, bare, im, rep = export(m, films, ident=name); geo = X.merge(spec["files"]["geometry"]); ce = spec["files"]["client_entity"]["minecraft:client_entity"]["description"]; ce["scripts"]["scale"] = str(round(SIZE / m.den, 4)); s = json.dumps(geo); first = first or s; assert s == first, (name, coat, "shape or layout changed")
        f = f"{DIR}/qol_{name}_{i}_{coat}.png"; Image.fromarray(im).save(f, optimize=True); kb += os.path.getsize(f) / 1024
        if i: continue
        a, b = X.corners(geo), X.drawn(m); gap = max(X.apart(a, b), X.apart(b, a)); assert gap < .09 and len(a) == len(b), (name, "boxes moved", gap)
        names = {b["name"] for b in geo["minecraft:geometry"][0]["bones"]}
        if "young" not in name:
            ce["render_controllers"] = ["controller.render.qol_echidna"]; need = {f"side{j}" for j in WORN} | {f"stub{j}" for j in WORN} | {"scar", "nape", "tuft"}; assert need <= names, need - names
        w(f"{name}.mobspec.json", spec); w(f"{name}.geo.json", geo); w(f"{name}.animation.json", spec["files"]["animation"]); w(f"{name}.entity.json", spec["files"]["client_entity"])
        if skull: w(f"{name}_skull.geo.json", X.merge(bare)); [m.sole(x).save(f"{DIR}/{name}_print_{n}.png") for x, n in (("FL3", "front"), ("HL3", "hind"))]
        shown = len(a) // 8 - sum(len(b.get("cubes", [])) for b in geo["minecraft:geometry"][0]["bones"] if b["name"] in hides()); note = f"{len(a) // 8} boxes ({shown} shown), {len(names)} bones, sheet {rep['sheet']}, furthest corner off {gap:.3f} units, nudged {rep['nudged']}"
    print(f"{name}: {note}; 5 coats same layout, {kb:.0f} KB")
def controller():
    """which pieces this individual shows. Three entity properties, drawn at birth, never changed"""
    q = lambda p, v: f"query.property('qol:{p}') == {v}"; vis = [{"*": True}, {"side*": q("flank", 0)}, {"stub*": q("flank", 1)}, {"scar": q("flank", 2)}, {"nape": q("nape", 1)}, {"tuft": q("tuft", 1)}]
    json.dump({"format_version": "1.10.0", "render_controllers": {"controller.render.qol_echidna": {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"], "part_visibility": vis}}}, open(f"{DIR}/echidna.render_controllers.json", "w"), indent=1)
    json.dump({p: {"type": "int", "range": [0, hi], "default": 0, "client_sync": True} for p, hi in (("qol:flank", 2), ("qol:nape", 1), ("qol:tuft", 1))}, open(f"{DIR}/echidna.properties.json", "w"), indent=1)
if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a == "controller": controller(); continue
        if a == "young": write(lambda c: beast(coat=c, young=True), "echidna_young", YOUNG()); continue
        write(lambda c: beast(a, c), "echidna" + ("" if a == "needles" else "_" + a), FILMS(), a == "needles")
