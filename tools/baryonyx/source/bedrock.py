"""Bedrock files of the Baryonyx, one folder for each shape: model, textures, ten animations.
    uv run --with pillow --with numpy python bedrock.py [river young_river ...]     -> ../models/<shape>/
Stops if a coat changes the shape, or if a written box does not land where the drawing has it."""
import json, re, sys
from baryonyx import *
import export as E
from pangolin_export import apart, corners, drawn
E.SIDE = re.compile(r"^(U|F|W|T|S|M|P|Q|C|lid|eye|brow)([LR])(\d*)$")
HOLE_ = (1, 254, 1)                              # stands for "no texel here" until the sheet is packed
_faces = kit.faces
E.faces = lambda c: {k: (*q[:4], np.where(np.isnan(q[4]), A(*HOLE_), q[4])) for k, q in _faces(c).items()}
MOVES = dict(idle=(6, True, idle), walk=(1.6, True, lambda m, t: walk(m, t * 44 * K_ / .6)), lurk=(4, False, lurk), attack=(5.3, False, burst), hook=(3.4, False, fish_hook), strip=(4, True, strip), watch=(6, True, watch), snap=(1.5, False, snap), berserk=(3, True, berserk), swim=(3, True, swim))
SHAPES = dict(river=("river", "pike"), mud=("mud", "pale"), heron=("heron",), young_river=("river", "pike"), young_mud=("mud", "pale"), young_heron=("heron",))
def moves(m, young): return [(n, [f(m, i / round(s * 10)) for i in range(round(s * 10) + 1)], s, lp) for n, (s, lp, f) in MOVES.items() if not young or n in ("idle", "walk", "swim")]
def write(shape):
    out = HERE / "models" / shape; out.mkdir(parents=True, exist_ok=True); w = lambda f, d: (out / f).write_text(json.dumps(d, separators=(",", ":"))); young = shape[:5] == "young"; name = f"baryonyx_{shape}"; first = None
    for coat in SHAPES[shape]:
        m = beast(coat, young, weed=False); spec, skull, im, rep = E.export(m, moves(m, young) if first is None else [], ident=name); geo = spec["files"]["geometry"]; s = json.dumps(geo)
        im = im.copy(); im[(im[..., :3] == HOLE_).all(-1)] = 0; Image.fromarray(im).save(out / f"qol_baryonyx_{shape}_{coat}.png", optimize=True)
        if first is None:
            first = s; a, b = corners(geo), drawn(m); gap = max(apart(a, b), apart(b, a)); assert gap < .09 and len(a) == len(b), (shape, "boxes moved", gap)
            spec["files"]["client_entity"]["minecraft:client_entity"]["description"]["textures"] = {"default" if c == coat else c: f"textures/entity/qol_{name}_{c}" for c in SHAPES[shape]}
            w(f"{name}.geo.json", geo); w(f"{name}.animation.json", spec["files"]["animation"]); w(f"{name}.entity.json", spec["files"]["client_entity"]); w(f"{name}_skull.geo.json", skull)
            print(f"{shape}: {len(a) // 8} boxes, {len(geo['minecraft:geometry'][0]['bones'])} bones, sheet {rep['sheet']}, scale {1 / m.den:.3f}, furthest corner off {gap:.3f} units")
        assert s == first, (shape, coat, "another shape or layout")
if __name__ == "__main__":
    for a in sys.argv[1:] or SHAPES: write(a)
