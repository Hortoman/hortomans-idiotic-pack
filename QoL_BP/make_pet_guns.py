#!/usr/bin/env python3
"""The guns a pet gun alien can hold (scripts/pet_guns.js): the models of make_lasers.py, made smaller and put into his hand, without blades; the property qol:gun, and a second render controller.  Run after make_lasers.py or make_mobs.py."""
import copy, glob, json, os
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
rj = lambda p: json.load(open(p, encoding="utf-8"))
def wj(p, d): json.dump(d, open(p, "w", encoding="utf-8"), indent=2)
GEO = {G["description"]["identifier"]: G for f in glob.glob(f"{RP}/models/entity/qol_laser*.geo.json") for G in rj(f)["minecraft:geometry"]}
HAND = (-5.0, 10.5, -8.5)          # where the middle of the gun lies in his right hand; his own gun is 9 long
def small(kind, G):
    k = .6 if "postal" in kind else .8; at = lambda p: [round(p[i] * k + HAND[i], 3) for i in range(3)]; out = [{"name": "torso", "pivot": [0, 4, 0]}, {"name": "armR", "parent": "torso", "pivot": [-4, 10, 0]}]
    for b in copy.deepcopy(G["bones"]):
        if b["name"].startswith("blade") or b["name"] in ("flash", "strap"): continue
        b.pop("binding", None); b["pivot"] = at(b.get("pivot", [0, 0, 0])); b["name"] = "pg_" + b["name"]; b["parent"] = "pg_" + b["parent"] if b.get("parent") else "armR"
        for c in b.get("cubes", []):
            c["origin"] = at(c["origin"]); c["size"] = [round(s * k, 3) for s in c["size"]]
            if "pivot" in c: c["pivot"] = at(c["pivot"])
            if "inflate" in c: c["inflate"] = round(c["inflate"] * k, 3)
        out.append(b)
    d = {**G["description"], "identifier": f"geometry.qol_pet_{kind}", "visible_bounds_width": 4, "visible_bounds_height": 3, "visible_bounds_offset": [0, 1, 0]}; return {"description": d, "bones": out}
guns = {}
for f in glob.glob(f"{RP}/attachables/qol_*.json"):
    a = rj(f)["minecraft:attachable"]["description"]; g = a["geometry"]["default"]
    if g in GEO and "first" in a.get("animations", {}) and not "nothing" in g: guns[a["identifier"]] = (g.replace("geometry.qol_laser_", ""), a["textures"]["default"])
ids = sorted(guns); kinds = sorted({k for k, _ in guns.values()})
if __name__ == "__main__":
    wj(f"{RP}/models/entity/qol_pet_guns.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [small(k, GEO["geometry.qol_laser_" + k]) for k in kinds]})
    p = f"{RP}/entity/alien_gun.entity.json"; d = rj(p); c = d["minecraft:client_entity"]["description"]
    c["geometry"] = {"default": c["geometry"]["default"], **{"pet_" + k: f"geometry.qol_pet_{k}" for k in kinds}}; c["textures"] = {"default": c["textures"]["default"], **{f"pet{i + 1}": guns[g][1] for i, g in enumerate(ids)}}
    c["render_controllers"] = ["controller.render.qol_alien_gun", {"controller.render.qol_pet_gun": "q.property('qol:gun') > 0"}]; wj(p, d)
    p = f"{RP}/render_controllers/qol_alien_gun.json"; d = rj(p); own = d["render_controllers"]["controller.render.qol_alien_gun"]; own["part_visibility"] = [v for v in own["part_visibility"] if "gun" not in v] + [{"gun": "q.property('qol:gun') == 0"}]
    n = "math.clamp(q.property('qol:gun') - 1.0, 0.0, %d.0)" % (len(ids) - 1)
    d["render_controllers"]["controller.render.qol_pet_gun"] = {"arrays": {"geometries": {"Array.guns": ["Geometry.pet_" + guns[g][0] for g in ids]}, "textures": {"Array.skins": [f"Texture.pet{i + 1}" for i in range(len(ids))]}}, "geometry": f"Array.guns[{n}]", "materials": [{"*": "Material.default"}], "textures": [f"Array.skins[{n}]"]}; wj(p, d)
    p = f"{H}/entities/alien_gun.json"; d = rj(p); e = d["minecraft:entity"]["description"]; e.setdefault("properties", {})["qol:gun"] = {"type": "int", "range": [0, len(ids)], "default": 0, "client_sync": True}; wj(p, d)
    print(len(ids), "guns,", len(kinds), "models:", ", ".join(ids))
