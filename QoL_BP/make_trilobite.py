#!/usr/bin/env python3
"""2.29.0 TRILOBITE (docs/ARTHROPODS.md): design A, one flat slab, turtle-sized. A harmless wild animal: not tameable, not a mount.
It crawls the sea floor and the beaches. Run from QoL_BP: python3 make_trilobite.py"""
if __name__ == "__main__": __import__("guard").old(__file__)
import base64, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import arthropods3 as D
import arthropods2 as R
import arthropods as P
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
SCALE = 0.5

def resources():
    s = json.load(open(D.trilobite("a", D.TRI["a"]))); geo = s["files"]["geometry"]
    geo["minecraft:geometry"][0]["description"].update(identifier="geometry.qol_trilobite", visible_bounds_width=3, visible_bounds_height=2, visible_bounds_offset=[0, 0.5, 0])
    wj(os.path.join(H, "mobspecs", "trilobite.mobspec.json"), s); wj(os.path.join(RP, "models", "entity", "trilobite.geo.json"), geo)
    open(os.path.join(RP, "textures", "entity", "qol_trilobite.png"), "wb").write(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))
    walk = [v for n, v in s["files"]["animation"]["animations"].items() if n.endswith(".walk")][0]
    wj(os.path.join(RP, "animations", "trilobite.animation.json"), {"format_version": "1.8.0", "animations": {"animation.qol_trilobite.walk": walk}})
    wj(os.path.join(RP, "entity", "trilobite.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {
        "identifier": "qol:trilobite", "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/entity/qol_trilobite"},
        "geometry": {"default": "geometry.qol_trilobite"}, "animations": {"walk": "animation.qol_trilobite.walk"},
        "scripts": {"animate": [{"walk": "query.modified_move_speed > 0.01"}]},
        "render_controllers": ["controller.render.default"], "spawn_egg": {"base_color": "#806240", "overlay_color": "#1e6e64"}}}})

def behaviour():
    wj(os.path.join(H, "entities", "trilobite.json"), {"format_version": "1.21.0", "minecraft:entity": {"description": {
        "identifier": "qol:trilobite", "is_spawnable": True, "is_summonable": True, "is_experimental": False}, "components": {
        "minecraft:type_family": {"family": ["qol_trilobite", "arthropod", "aquatic", "mob"]},
        "minecraft:health": {"value": 14, "max": 14}, "minecraft:collision_box": {"width": 0.9, "height": 0.35}, "minecraft:scale": {"value": SCALE},
        "minecraft:movement": {"value": 0.09}, "minecraft:underwater_movement": {"value": 0.09}, "minecraft:movement.basic": {}, "minecraft:jump.static": {},
        "minecraft:navigation.walk": {"can_path_over_water": False, "can_sink": True, "avoid_damage_blocks": True, "can_walk_in_lava": False},
        "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 0.5625},
        "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True, "breathes_water": True},
        "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True}, "minecraft:nameable": {},
        "minecraft:despawn": {"despawn_from_distance": {}}, "minecraft:conditional_bandwidth_optimization": {},
        "minecraft:damage_sensor": {"triggers": {"cause": "entity_attack", "damage_multiplier": 0.6}},          # hard shell
        "minecraft:behavior.panic": {"priority": 1, "speed_multiplier": 1.5},
        "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 1.0, "xz_dist": 8, "y_dist": 3},
        "minecraft:behavior.random_look_around": {"priority": 9}}}})
    ground = [{"minecraft:spawns_on_surface": {}, "minecraft:spawns_on_block_filter": ["minecraft:sand", "minecraft:gravel"]}]
    conditions = [
        {"minecraft:spawns_underwater": {}, "minecraft:spawns_on_block_filter": ["minecraft:sand", "minecraft:gravel", "minecraft:clay", "minecraft:dirt", "minecraft:stone"],
         "minecraft:weight": {"default": 6}, "minecraft:herd": {"min_size": 1, "max_size": 3}, "minecraft:density_limit": {"underwater": 3},
         "minecraft:height_filter": {"min": 0, "max": 64}, "minecraft:biome_filter": {"test": "has_biome_tag", "operator": "==", "value": "ocean"}},
        dict(ground[0], **{"minecraft:weight": {"default": 4}, "minecraft:herd": {"min_size": 1, "max_size": 2}, "minecraft:density_limit": {"surface": 2},
                           "minecraft:biome_filter": {"test": "has_biome_tag", "operator": "==", "value": "beach"}})]
    wj(os.path.join(H, "spawn_rules", "trilobite.json"), {"format_version": "1.8.0", "minecraft:spawn_rules": {
        "description": {"identifier": "qol:trilobite", "population_control": "water_animal"}, "conditions": conditions}})

def lang():
    names = {"entity.qol:trilobite.name": "Trilobite", "item.spawn_egg.entity.qol:trilobite.name": "Trilobite Spawn Egg"}
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

def picture():
    from PIL import Image
    m = P.V(os.path.join(H, "mobspecs", "trilobite.mobspec.json")); frames = []
    for i in range(36):
        polys, Vm = m.pose(["walk"], i * 0.06 % 0.8, 30 + i * 10, 34)
        frames.append(P.paint(polys, 480, 360, 7.0, 0, -12).quantize(colors=200))
    frames[0].save(os.path.join(os.path.dirname(H), "images", "trilobite.gif"), save_all=True, append_images=frames[1:], duration=110, loop=0)

if __name__ == "__main__":
    resources(); behaviour(); lang(); picture(); print("trilobite made")
