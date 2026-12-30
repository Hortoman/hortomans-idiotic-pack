"""One entity that draws a group of animals from afar: each a body of a few whole blocks, built around the real one in a real pose and painted with its own sheet. For the herds of herds.js.
    python3 tools/light/herd.py                 writes qol:far_herd: entity, body, moves, render controller
Taking boxes away (far.py) ends at about half: with fewer, holes show. From there a body has to be built anew. Each group: SEVEN animals, two bones each (the body, the head that nods). How high each stands is an entity property, so a group fits a slope.
Its paint comes from the plain body of far.py, which only has the boxes that show. Run it again after far.py. Needs numpy and pillow."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); from unseen import faces, pose
ROOT = Path(__file__).resolve().parents[2]; RP, BP = ROOT / "QoL_RP", ROOT / "QoL_BP"; ANIMAL = "look_diprotodon_adult"; NAME = "far_herd"; BLOCK = 32      # units in a block: the animal is drawn at half size
POSES = (("eat", .6), ("idle", .5), ("walk", .3))
# where each stands, in blocks from the middle; which way it looks; how big; its pose. herds.js knows the same places (SPOTS)
SPOTS = ((0, 0, 20, 1, 0), (6, -3, 75, 1, 1), (-6, 1, -30, 1, 0), (3, 6, 140, 1, 2), (-3, -6, 50, 1, 0), (8, 2, -15, .6, 1), (-8, -4, 200, .6, 0))
PARTS = {"trunk": ("body", "rump", "tail", "tail2"), "neck": ("neck",), "head": ("head", "jaw", "nose", "lip1", "lip2"), "FL": ("FL", "FL2", "FL3"), "FR": ("FR", "FR2", "FR3"), "HL": ("HL", "HL2", "HL3"), "HR": ("HR", "HR2", "HR3"), "earL": ("earL",), "earR": ("earR",)}
SLICES = {"trunk": 4}; SIDES = ("north", "south", "east", "west", "up", "down")
def body(g, clip, t, skin):
    """[part, low corner, high corner, paint of each side] in the space of the model"""
    T = pose(g, clip, t); F = faces(g, skin[..., 3]); C = faces(g, skin[..., 3], skin); cubes = {b["name"]: b.get("cubes", []) for b in g["bones"]}; out = []; grid = [(x, y) for x in np.linspace(0, 1, 7) for y in np.linspace(0, 1, 7)]
    for part, bones in PARTS.items():
        mine = [f for f in F if f[0] in bones]; pts = np.array([T[b][0] @ (a + x * r + y * d) + T[b][1] for b, _, _, a, r, d, _ in mine for x, y in grid]); w = np.repeat([np.linalg.norm(np.cross(r, d)) for _, _, _, _, r, d, _ in mine], len(grid)); best = {}
        for f in SIDES:              # the piece of the sheet that comes nearest to the colour this side has as a whole, among the larger ones without holes
            own = [(c[6].reshape(-1, 4).astype(float), np.linalg.norm(np.cross(c[4], c[5])), cubes[c[0]][c[1]]["uv"][f]) for c in C if c[0] in bones and c[2] == f]
            if not own: continue
            tone = lambda t: t[t[:, 3] > 127][:, :3].mean(0) if (t[:, 3] > 127).any() else np.zeros(3); want = sum(tone(t) * a for t, a, _ in own) / sum(a for _, a, _ in own); big = max(a for _, a, _ in own)
            for t, a, q in own: k = (t[:, 3].min() > 127, a > big * .2, -np.linalg.norm(tone(t) - want)); best[f] = max(best.get(f, (k, q)), (k, q), key=lambda v: v[0])
        side = {f: best.get(f, max(best.values(), key=lambda v: v[0]))[1] for f in SIDES}; cut = np.quantile(pts[:, 2], np.linspace(0, 1, 21)); edges = np.linspace(pts[:, 2].min(), pts[:, 2].max(), SLICES.get(part, 1) + 1)
        for z0, z1 in zip(edges, edges[1:]):
            k = (pts[:, 2] >= z0) & (pts[:, 2] <= z1); p, v = pts[k], w[k]; lo, hi = [], []
            for ax in range(3):      # hair and claws are thin: the outermost twentieth of the skin does not count
                o = np.argsort(p[:, ax]); c = np.cumsum(v[o]) / v.sum(); lo.append(p[o[np.searchsorted(c, .04)], ax]); hi.append(p[o[min(len(o) - 1, np.searchsorted(c, .96))], ax])
            lo[2], hi[2] = (z0, z1) if part in SLICES else (lo[2], hi[2])
            if part[0] in "FH" and part != "head": lo[1] = 0.
            out.append((part, np.array(lo), np.array(hi), side))
    return out
def build():
    g = json.loads((RP / f"models/entity/{ANIMAL}_far.geo.json").read_text())["minecraft:geometry"][0]; clips = json.loads((RP / f"animations/{ANIMAL}.animation.json").read_text())["animations"]; pic = sorted(RP.glob(f"textures/entity/{ANIMAL}_[a-z]_*.png"))[0]; skin = np.asarray(Image.open(pic).convert("RGBA"))
    made = [body(g, clips[f"animation.qol_{ANIMAL}.{c}"], t, skin) for c, t in POSES]; bones, moves = [{"name": "root", "pivot": [0, 0, 0]}], {}; r = lambda v: [round(float(x), 2) for x in v]
    for n, (x, z, yaw, size, p) in enumerate(SPOTS):
        at = np.array([x * BLOCK, 0, z * BLOCK]); neck = next(b for b in made[p] if b[0] == "neck"); pivot = np.array([0, neck[1][1] * .3 + neck[2][1] * .7, neck[2][2]]) * size + at; box = lambda b: {"origin": r(b[1] * size + at), "size": r((b[2] - b[1]) * size), "uv": b[3]}; ishead = lambda b: b[0] in ("neck", "head", "earL", "earR")
        bones += [{"name": f"a{n}", "parent": "root", "pivot": r(at), "rotation": [0, yaw, 0], "cubes": [box(b) for b in made[p] if not ishead(b)]}, {"name": f"n{n}", "parent": f"a{n}", "pivot": r(pivot), "cubes": [box(b) for b in made[p] if ishead(b)]}]
        moves[f"a{n}"] = {"position": [0, f"query.property('qol:h{n}') * {BLOCK}", 0]}; moves[f"n{n}"] = {"rotation": [f"4 + 7 * math.sin(query.life_time * {17 + 3 * n} + {n * 97})", f"6 * math.sin(query.life_time * {11 + 2 * n} + {n * 61})", 0]}
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {**g["description"], "identifier": f"geometry.qol_{NAME}", "visible_bounds_width": 24, "visible_bounds_height": 8, "visible_bounds_offset": [0, 2, 0]}, "bones": bones}]}, {"format_version": "1.8.0", "animations": {f"animation.qol_{NAME}.graze": {"loop": True, "bones": moves}}}
def entity():
    c = json.loads((RP / f"entity/{ANIMAL}.entity.json").read_text())["minecraft:client_entity"]["description"]; coats = c["textures"]
    client = {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{NAME}", "materials": {"default": "entity_alphatest"}, "textures": coats, "geometry": {"default": f"geometry.qol_{NAME}"}, "animations": {"graze": f"animation.qol_{NAME}.graze"}, "scripts": {"scale": c["scripts"]["scale"], "animate": ["graze"]}, "render_controllers": [f"controller.render.qol_{NAME}"]}}}
    draw = {"format_version": "1.8.0", "render_controllers": {f"controller.render.qol_{NAME}": {"arrays": {"textures": {"Array.coats": [f"Texture.{k}" for k in coats]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.coats[query.property('qol:look_coat')]"]}}}
    props = {f"qol:h{n}": {"type": "int", "range": [-6, 6], "default": 0, "client_sync": True} for n in range(len(SPOTS))} | {"qol:look_coat": {"type": "int", "range": [0, len(coats) - 1], "default": 0, "client_sync": True}}
    thing = {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": f"qol:{NAME}", "is_spawnable": False, "is_summonable": True, "is_experimental": False, "properties": props}, "components": {"minecraft:type_family": {"family": ["qol_thing"]}, "minecraft:collision_box": {"width": 0.1, "height": 0.1}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:damage_sensor": {"triggers": {"cause": "all", "deals_damage": False}}, "minecraft:conditional_bandwidth_optimization": {}, "minecraft:transient": {}}}}
    return client, draw, thing
if __name__ == "__main__":
    geo, anim = build(); client, draw, thing = entity(); b = geo["minecraft:geometry"][0]["bones"]
    for p, v in ((RP / f"models/entity/{NAME}.geo.json", geo), (RP / f"animations/{NAME}.animation.json", anim), (RP / f"entity/{NAME}.entity.json", client), (RP / f"render_controllers/{NAME}.render_controllers.json", draw), (BP / f"entities/{NAME}.json", thing)): p.write_text(json.dumps(v, separators=(",", ":")) + "\n")
    print(f"qol:{NAME}: {len(SPOTS)} animals, {sum(len(x.get('cubes', [])) for x in b)} boxes, {len(b)} bones")
