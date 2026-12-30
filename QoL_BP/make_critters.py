#!/usr/bin/env python3
"""2.32.0 (T21 to T23), his picks of 2026-12-27: the brown shrew, Jaekelopterus (rideable water mount, three colours), Mixopterus (small wild spiny sea
scorpion, three colours). Models: design/critters.py. Run from QoL_BP: python3 make_critters.py"""
if __name__ == "__main__": __import__("guard").old(__file__)
import base64, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import critters as D
import arthropods3 as D3
import make_beasts as M
wj = M.wj

# id: title, design, table, colours used, size on screen, box (blocks), health, damage, egg
MOBS = {
 "shrew": ("Shrew", D.shrew, D.SHREW, "a", 0.15, (0.25, 0.2), 4, 1, ("#6c4c34", "#bca486")),
 "jaekelopterus": ("Jaekelopterus", D.jaekelopterus, D.JAEK, "abc", 0.45, (2.0, 0.9), 60, 9, ("#7a5838", "#b07038")),
 "anomalocaris": ("Anomalocaris", D3.anomalocaris, D3.ANO, "a", 0.55, (2.0, 1.6), 70, 10, ("#b04c28", "#e4b480")),
 "mixopterus": ("Mixopterus", D.mixopterus, D.MIXO, "abc", 0.3, (0.8, 0.5), 20, 4, ("#aa8a5c", "#be6032")),
}

def resources(mob):
    title, fn, table, keys, size, box, hp, dmg, egg = MOBS[mob]; geos, anims = [], None
    for k in keys:
        fn(k, table[k]); p = os.path.join(H, "design", "arthropods", f"{mob}_{k}.mobspec.json"); s = json.load(open(p))
        if mob != "anomalocaris": os.remove(p)   # its preview file is kept in the repository
        geo = s["files"]["geometry"]; geo["minecraft:geometry"][0]["description"].update(identifier=f"geometry.qol_{mob}", visible_bounds_width=10, visible_bounds_height=4, visible_bounds_offset=[0, 1, 0])
        geos.append(geo); open(os.path.join(RP, "textures", "entity", f"qol_{mob}_{k}.png"), "wb").write(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))
        a = {n.split(".")[-1]: v for n, v in s["files"]["animation"]["animations"].items()}
        T = a["attack"]["animation_length"]
        anims = {"walk": a["walk"], "attack": a["attack"] if mob == "anomalocaris" else dict(a["attack"], anim_time_update=f"variable.attack_time * {T}")}
    assert all(g == geos[0] for g in geos), "colours must share one model: " + mob
    wj(os.path.join(RP, "models", "entity", f"{mob}.geo.json"), geos[0])
    wj(os.path.join(RP, "animations", f"{mob}.animation.json"), {"format_version": "1.8.0", "animations": {f"animation.qol_{mob}.{n}": a for n, a in anims.items()}})
    rc = f"controller.render.qol_{mob}"
    wj(os.path.join(RP, "render_controllers", f"qol_{mob}.render_controllers.json"), {"format_version": "1.8.0", "render_controllers": {rc: {
        "arrays": {"textures": {"Array.skins": [f"Texture.{k}" for k in keys]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.skins[query.variant]"]}}})
    land = mob == "shrew"
    wj(os.path.join(RP, "entity", f"{mob}.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {
        "identifier": f"qol:{mob}", "materials": {"default": "entity_alphatest"}, "textures": {k: f"textures/entity/qol_{mob}_{k}" for k in keys},
        "geometry": {"default": f"geometry.qol_{mob}"}, "animations": {n: f"animation.qol_{mob}.{n}" for n in anims},
        "scripts": {"scale": str(size), "animate": [{"walk": "query.modified_move_speed > 0.01"} if land else "walk", {"attack": "query.property('qol:strike') || variable.attack_time > 0.0" if mob == "anomalocaris" else "variable.attack_time > 0.0"}]},
        "render_controllers": [rc], "spawn_egg": {"base_color": egg[0], "overlay_color": egg[1]}}}})

def behaviour(mob):
    title, fn, table, keys, size, box, hp, dmg, egg = MOBS[mob]
    prey = lambda *f: {"priority": 4, "within_radius": 12, "must_see": True, "attack_interval": {"min": 2, "max": 2}, "entity_types": [{"max_dist": 12, "filters": {"any_of": [{"test": "is_family", "subject": "other", "value": v} for v in f]}}]}
    c = {"minecraft:type_family": {"family": [f"qol_{mob}", "mob"] + (["lightweight"] if mob == "shrew" else ["aquatic", "arthropod"])}, "minecraft:health": {"value": hp, "max": hp},
         "minecraft:collision_box": {"width": box[0], "height": box[1]}, "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True},
         "minecraft:nameable": {}, "minecraft:despawn": {"despawn_from_distance": {}}, "minecraft:conditional_bandwidth_optimization": {},
         "minecraft:attack": {"damage": dmg}, "minecraft:behavior.melee_box_attack": {"priority": 3, "speed_multiplier": 1.3, "track_target": True},
         "minecraft:behavior.hurt_by_target": {"priority": 2}, "minecraft:behavior.random_look_around": {"priority": 9}}
    if mob == "shrew":
        c.update({"minecraft:movement": {"value": 0.3}, "minecraft:movement.basic": {}, "minecraft:jump.static": {}, "minecraft:navigation.walk": {"avoid_water": True, "avoid_damage_blocks": True},
                  "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0}, "minecraft:behavior.float": {"priority": 0},
                  "minecraft:behavior.avoid_mob_type": {"priority": 1, "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 5, "walk_speed_multiplier": 1.2, "sprint_speed_multiplier": 1.5}]},
                  "minecraft:behavior.nearest_attackable_target": prey("silverfish"), "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.9}})
    else:
        v = {"jaekelopterus": 0.12, "anomalocaris": 0.13, "mixopterus": 0.09}[mob]
        c.update({"minecraft:movement": {"value": v}, "minecraft:underwater_movement": {"value": v}, "minecraft:movement.sway": {"sway_amplitude": 0.0},
                  "minecraft:navigation.generic": {"is_amphibious": False, "can_path_over_water": False, "can_swim": True, "can_walk": False, "can_sink": False},
                  "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True, "breathes_water": True},
                  "minecraft:behavior.random_swim": {"priority": 6, "interval": 0, "xz_dist": 16, "y_dist": 4},
                  "minecraft:behavior.nearest_attackable_target": prey("fish")})
    if mob == "mixopterus": c["minecraft:attack"].update(effect_name="poison", effect_duration=4)
    ent = {"description": {"identifier": f"qol:{mob}", "is_spawnable": True, "is_summonable": True, "is_experimental": False}, "components": c}
    if mob == "jaekelopterus":
        M.SEATS[mob] = [0, 0.85, 0.1]; M.mount(mob, ent)
    if mob == "anomalocaris":   # look to steer like the others, but no jump dash: its boost is on the reins (mounts.js)
        M.SEATS[mob] = [0, 1.35, 0.2]; M.mount(mob, ent); ent["component_groups"]["qol:tamed"].pop("minecraft:dash_action")
    if len(keys) > 1:
        g = ent.setdefault("component_groups", {}); pick = []
        for i in range(len(keys)): g[f"qol:v{i}"] = {"minecraft:variant": {"value": i}}; pick.append({"weight": 1, "add": {"component_groups": [f"qol:v{i}"]}})
        ev = ent.setdefault("events", {}); first = ev.get("minecraft:entity_spawned")
        ev["minecraft:entity_spawned"] = {"sequence": ([first] if first else []) + [{"randomize": pick}]}
    wj(os.path.join(H, "entities", f"{mob}.json"), {"format_version": "1.26.0", "minecraft:entity": ent})

def spawns():
    def rule(mob, pop, tags, weight, herd, extra):
        cond = [dict(extra, **{"minecraft:weight": {"default": weight}, "minecraft:herd": {"min_size": herd[0], "max_size": herd[1]},
                               "minecraft:biome_filter": {"test": "has_biome_tag", "operator": "==", "value": t}}) for t in tags]
        wj(os.path.join(H, "spawn_rules", f"{mob}.json"), {"format_version": "1.8.0", "minecraft:spawn_rules": {"description": {"identifier": f"qol:{mob}", "population_control": pop}, "conditions": cond}})
    water = {"minecraft:spawns_underwater": {}, "minecraft:height_filter": {"min": 0, "max": 62}, "minecraft:density_limit": {"underwater": 1}}
    rule("jaekelopterus", "water_animal", ["river", "swamp", "ocean"], 2, (1, 1), water)
    rule("mixopterus", "water_animal", ["river", "swamp", "ocean"], 5, (1, 3), dict(water, **{"minecraft:density_limit": {"underwater": 3}}))
    rule("anomalocaris", "water_animal", ["ocean"], 2, (1, 1), water)
    rule("shrew", "animal", ["forest", "plains", "taiga", "swamp"], 6, (1, 2), {"minecraft:spawns_on_surface": {}, "minecraft:brightness_filter": {"min": 7, "max": 15, "adjust_for_weather": False}, "minecraft:density_limit": {"surface": 4}})

def lang():
    names = {}
    for m, v in MOBS.items(): names.update({f"entity.qol:{m}.name": v[0], f"item.spawn_egg.entity.qol:{m}.name": v[0] + " Spawn Egg"})
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

if __name__ == "__main__":
    for mob in MOBS: resources(mob); behaviour(mob)
    spawns(); lang(); print("critters made")
