"""img2mob / spec: boxes + texture + part rules -> a `mobspec1` file (the same format Mob Forge saves and mob_import.py reads).
parts.json (optional) = {"parts": [ {"name": "leg_r", "where": {"x_min": 0, "y_max": 9}, "pivot": "top", "walk": "legA", "atk": "none", "parent": "body"} , ...], "stats": {...}}
 `where` tests the box CENTRE in model px (x centred on 0, y from the feet, z centred on 0): x_min x_max y_min y_max z_min z_max, or "boxes": [indices]. First matching rule wins, the rest is the `body`.
 pivot: "top" | "bottom" | "center" | [x, y, z] (absolute). walk: none legA legB armA armB head bob flapL flapR tail ; atk: none armA armB lunge headbutt slam jaw (Mob Forge names)."""
import base64, io, math, json
import numpy as np
from PIL import Image

DEFAULT_STATS = {"health": 10, "damage": 2, "speed": 0.25, "kh": 4, "kv": 0.3, "move": "walk"}

def _match(rule, i, c):
    if "boxes" in rule and i in rule["boxes"]: return True
    w = rule.get("where")
    if not w: return False
    x, y, z = c
    return (x >= w.get("x_min", -1e9) and x <= w.get("x_max", 1e9) and y >= w.get("y_min", -1e9) and y <= w.get("y_max", 1e9) and z >= w.get("z_min", -1e9) and z <= w.get("z_max", 1e9))

def _swing(deg, axis=0, n=8, phase=1):
    kf = {}
    for i in range(n + 1):
        t = i / n; r = [0, 0, 0]; r[axis] = round(deg * phase * math.sin(2 * math.pi * t), 3); kf[f"{t:.3f}".rstrip("0").rstrip(".") if 0 < t < 1 else f"{t:.1f}"] = r
    return {"rotation": kf}

def anim_for(bones):
    walk = {}
    for b in bones:
        w = b["walk"]
        if w == "legA" or w == "armA": walk[b["name"]] = _swing(35)
        elif w == "legB" or w == "armB": walk[b["name"]] = _swing(35, phase=-1)
        elif w == "head": walk[b["name"]] = _swing(12, axis=1)
        elif w == "tail": walk[b["name"]] = _swing(18, axis=1)
        elif w == "flapR": walk[b["name"]] = _swing(35, axis=2)
        elif w == "flapL": walk[b["name"]] = _swing(35, axis=2, phase=-1)
    return walk

def build_spec(name, boxes_model, uvs, sheet_rgba, parts=None, stats=None):
    """boxes_model: [(origin[3], size[3])] in model px; uvs: [(u, v)]; sheet_rgba: HxWx4 uint8"""
    parts = (parts or {}).get("parts", []); st = dict(DEFAULT_STATS); st.update(stats or {})
    centres = [tuple(np.array(o) + np.array(s) / 2) for o, s in boxes_model]
    assign = []
    for i, c in enumerate(centres):
        g = None
        for ri, rule in enumerate(parts):
            if _match(rule, i, c): g = ri; break
        assign.append(g)
    groups = {None: []}
    for i, g in enumerate(assign): groups.setdefault(g, []).append(i)
    bones = [{"id": 0, "name": "body", "parent": None, "pivot": [0, 0, 0], "rot": [0, 0, 0], "cubes": [], "walk": "none", "atk": "none"}]
    def cube(i): o, s = boxes_model[i]; return {"o": [round(float(v), 3) for v in o], "s": [int(round(v)) if abs(v - round(v)) < 1e-6 else float(v) for v in s], "uv": [int(uvs[i][0]), int(uvs[i][1])], "inf": 0, "m": False}
    bones[0]["cubes"] = [cube(i) for i in groups[None]]
    if groups[None]:
        lo = np.min([boxes_model[i][0] for i in groups[None]], 0); hi = np.max([np.array(boxes_model[i][0]) + boxes_model[i][1] for i in groups[None]], 0); bones[0]["pivot"] = [0, round(float((lo[1] + hi[1]) / 2), 3), 0]
    for ri, rule in enumerate(parts):
        idx = groups.get(ri, [])
        if not idx: continue
        lo = np.min([boxes_model[i][0] for i in idx], 0); hi = np.max([np.array(boxes_model[i][0]) + boxes_model[i][1] for i in idx], 0)
        pv = rule.get("pivot", "center"); c = (lo + hi) / 2
        pivot = pv if isinstance(pv, list) else [float(c[0]), float(hi[1] if pv == "top" else lo[1] if pv == "bottom" else c[1]), float(c[2])]
        bones.append({"id": len(bones), "name": rule["name"], "parent": None, "pivot": [round(float(p), 3) for p in pivot], "rot": [0, 0, 0], "cubes": [cube(i) for i in idx], "walk": rule.get("walk", "none"), "atk": rule.get("atk", "none"), "_parent": rule.get("parent", "body")})
    byname = {b["name"]: b["id"] for b in bones}
    for b in bones[1:]: b["parent"] = byname.get(b.pop("_parent"), 0)
    th, tw = sheet_rgba.shape[:2]; buf = io.BytesIO(); Image.fromarray(sheet_rgba, "RGBA").save(buf, "PNG")
    names = {b["id"]: b["name"] for b in bones}
    geo_bones = []
    for b in bones:
        g = {"name": b["name"], "pivot": b["pivot"], "cubes": [{"origin": c["o"], "size": c["s"], "uv": c["uv"]} for c in b["cubes"]]}
        if b["parent"] is not None: g["parent"] = names[b["parent"]]
        geo_bones.append(g)
    allc = [c for b in bones for c in b["cubes"]]; lo = np.min([c["o"] for c in allc], 0); hi = np.max([np.array(c["o"]) + c["s"] for c in allc], 0)
    geometry = {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.qol_{name}", "texture_width": tw, "texture_height": th,
                "visible_bounds_width": int(math.ceil(max(hi[0] - lo[0], hi[2] - lo[2]) / 16)) + 2, "visible_bounds_height": int(math.ceil(hi[1] / 16)) + 2, "visible_bounds_offset": [0, round(float(hi[1] / 32), 2), 0]}, "bones": geo_bones}]}
    animation = {"format_version": "1.8.0", "animations": {f"animation.qol_{name}.walk": {"loop": True, "animation_length": 1.0, "bones": anim_for(bones)}}}
    ce = {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{name}", "materials": {"default": "entity_alphatest"}, "textures": {"default": f"textures/entity/qol_{name}"},
          "geometry": {"default": f"geometry.qol_{name}"}, "animations": {"walk": f"animation.qol_{name}.walk"}, "scripts": {"animate": [{"walk": "query.modified_move_speed > 0.01"}]}, "render_controllers": ["controller.render.default"]}}}
    return {"format": "mobspec1", "name": name, "stats": st, "texture": {"width": tw, "height": th, "png": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()},
            "files": {"geometry": geometry, "animation": animation, "client_entity": ce}, "model": {"bones": bones}}
