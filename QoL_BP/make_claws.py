#!/usr/bin/env python3
"""2.31.0 THE CLAWED MOBS (T18 to T20): chupacabra, three claw giants, three claw hunters, every colour he saw (2026-12-27: all accepted).
Behaviour: scripts/claws.js. Models: design/claws.py. Run from QoL_BP: python3 make_claws.py"""
if __name__ == "__main__": __import__("guard").old(__file__)
import base64, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import claws as D
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)

# id: (title, egg, box, health, damage, roam speed, hunt speed, biomes)
MOBS = {
 "chupacabra": ("Chupacabra", ("#38a2b8", "#c41414"), (1.1, 1.7), 30, 6, 0.28, 0.4, ["plains", "savanna", "desert", "mesa"]),
 "gigantoraptor": ("Gigantoraptor", ("#2c282c", "#bc281e"), (1.8, 3.4), 60, 9, 0.2, 0.34, ["savanna", "plains"]),
 "therizinosaurus": ("Therizinosaurus", ("#563e2c", "#d6c6a0"), (1.9, 3.8), 90, 14, 0.16, 0.28, ["forest", "taiga"]),
 "deinocheirus": ("Deinocheirus", ("#765c40", "#aa3c28"), (1.9, 3.9), 100, 12, 0.16, 0.28, ["swamp", "mangrove_swamp"]),
 "maip": ("Maip", ("#3a383c", "#c43c28"), (1.7, 3.0), 60, 11, 0.22, 0.38, ["cold", "taiga", "savanna"]),
 "baryonyx": ("Baryonyx", ("#506446", "#c85a28"), (1.6, 2.6), 50, 9, 0.22, 0.36, ["river", "swamp", "jungle"]),
 "saurophaganax": ("Saurophaganax", ("#a8703c", "#b0281e"), (1.9, 3.6), 80, 13, 0.2, 0.34, ["savanna", "mesa"]),
}
GIANTS, HUNTERS = ("gigantoraptor", "therizinosaurus", "deinocheirus"), ("maip", "baryonyx", "saurophaganax")

def build(mob, k):
    if mob == "chupacabra": D.chupacabra(k, D.CHUPA[k])
    else: D.theropod(mob, k, D.LOOKS[mob][k], D.SHAPES[mob])
    p = os.path.join(H, "design", "arthropods", f"{mob}_{k}.mobspec.json"); s = json.load(open(p)); os.remove(p); return s

def resources(mob):
    anims = None
    for i, k in enumerate("abc"):
        s = build(mob, k); geo = s["files"]["geometry"]
        geo["minecraft:geometry"][0]["description"].update(identifier=f"geometry.qol_{mob}_{k}", visible_bounds_width=12, visible_bounds_height=9, visible_bounds_offset=[0, 3.5, 0])
        wj(os.path.join(RP, "models", "entity", f"{mob}_{k}.geo.json"), geo)
        open(os.path.join(RP, "textures", "entity", f"qol_{mob}_{k}.png"), "wb").write(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))
        if i == 0: anims = {n.split(".")[-1]: v for n, v in s["files"]["animation"]["animations"].items()}
    wj(os.path.join(RP, "animations", f"{mob}.animation.json"), {"format_version": "1.8.0", "animations": {f"animation.qol_{mob}.{n}": a for n, a in anims.items()}})
    rc = f"controller.render.qol_{mob}"
    wj(os.path.join(RP, "render_controllers", f"qol_{mob}.render_controllers.json"), {"format_version": "1.8.0", "render_controllers": {rc: {
        "arrays": {"textures": {"Array.skins": [f"Texture.{k}" for k in "abc"]}, "geometries": {"Array.shapes": [f"Geometry.{k}" for k in "abc"]}},
        "geometry": "Array.shapes[query.variant]", "materials": [{"*": "Material.default"}], "textures": ["Array.skins[query.variant]"]}}})
    egg = MOBS[mob][1]
    wj(os.path.join(RP, "entity", f"{mob}.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {
        "identifier": f"qol:{mob}", "materials": {"default": "entity_alphatest"}, "textures": {k: f"textures/entity/qol_{mob}_{k}" for k in "abc"},
        "geometry": {k: f"geometry.qol_{mob}_{k}" for k in "abc"}, "animations": {n: f"animation.qol_{mob}.{n}" for n in anims},
        "scripts": {"animate": [{"walk": "query.modified_move_speed > 0.01"}, {"attack": "query.property('qol:strike') || variable.attack_time > 0.0"}]},
        "render_controllers": [rc], "spawn_egg": {"base_color": egg[0], "overlay_color": egg[1]}}}})

def behaviour(mob):
    title, egg, box, hp, dmg, slow, fast, biomes = MOBS[mob]; night = mob == "chupacabra"
    prey = ["player"] + (["pig", "cow", "sheep", "chicken", "mooshroom", "goat"] if night else [])
    c = {"minecraft:type_family": {"family": [f"qol_{mob}", "qol_claw", "monster"]}, "minecraft:health": {"value": hp, "max": hp}, "minecraft:collision_box": {"width": box[0], "height": box[1]},
         "minecraft:physics": {}, "minecraft:nameable": {}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": True},
         "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0}, "minecraft:despawn": {"despawn_from_distance": {}},
         "minecraft:navigation.walk": {"can_path_over_water": False, "avoid_damage_blocks": True}, "minecraft:movement.basic": {}, "minecraft:jump.static": {},
         "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 0.5625},
         "minecraft:conditional_bandwidth_optimization": {}, "minecraft:loot": {"table": "loot_tables/entities/empty.json"}, "minecraft:attack": {"damage": dmg},
         "minecraft:damage_sensor": {"triggers": {"cause": "fall", "deals_damage": False}}, "minecraft:behavior.float": {"priority": 0},
         "minecraft:behavior.hurt_by_target": {"priority": 1}, "minecraft:behavior.melee_box_attack": {"priority": 3, "speed_multiplier": 1.2, "track_target": True, "cooldown_time": 1.6},
         "minecraft:behavior.random_look_around": {"priority": 9}}
    move = lambda v: {"minecraft:movement": {"value": v}}
    target = {"minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "within_radius": 24, "reselect_targets": True,
              "entity_types": [{"filters": {"any_of": [{"test": "is_family", "subject": "other", "value": v} for v in prey]}, "max_dist": 24}]}}
    g = {"qol:roam": dict(move(slow), **{"minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.8}}),
         "qol:watch": move(0.0), "qol:stalk": dict(move(round(slow * 0.6, 3)), **target), "qol:pounce": dict(move(fast), **target)}
    if night: g["qol:roam"].update(target)   # it goes after farm animals on its own
    for i in range(3): g[f"qol:v{i}"] = {"minecraft:variant": {"value": i}}
    states = ("qol:roam", "qol:watch", "qol:stalk", "qol:pounce")
    swap = lambda on: {"sequence": [{"remove": {"component_groups": [x for x in states if x != on]}}, {"add": {"component_groups": [on]}}]}
    events = {"minecraft:entity_spawned": {"sequence": [{"add": {"component_groups": ["qol:roam"]}}, {"randomize": [{"weight": 1, "add": {"component_groups": [f"qol:v{i}"]}} for i in range(3)]}]}}
    events.update({s: swap(s) for s in states})
    wj(os.path.join(H, "entities", f"{mob}.json"), {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": f"qol:{mob}", "is_spawnable": True, "is_summonable": True,
        "is_experimental": False, "properties": {"qol:strike": {"type": "bool", "default": False, "client_sync": True}}}, "components": c, "component_groups": g, "events": events}})
    light = {"min": 0, "max": 7} if night else {"min": 7, "max": 15}
    cond = [{"minecraft:spawns_on_surface": {}, "minecraft:brightness_filter": dict(light, adjust_for_weather=False), "minecraft:density_limit": {"surface": 1},
             "minecraft:weight": {"default": 4 if night else 1}, "minecraft:herd": {"min_size": 1, "max_size": 1}, "minecraft:biome_filter": {"test": "has_biome_tag", "operator": "==", "value": t}} for t in biomes]
    wj(os.path.join(H, "spawn_rules", f"{mob}.json"), {"format_version": "1.8.0", "minecraft:spawn_rules": {"description": {"identifier": f"qol:{mob}", "population_control": "monster"}, "conditions": cond}})

def lang():
    names = {}
    for m, v in MOBS.items(): names.update({f"entity.qol:{m}.name": v[0], f"item.spawn_egg.entity.qol:{m}.name": v[0] + " Spawn Egg"})
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

def check():
    for mob in MOBS:
        a = json.load(open(os.path.join(RP, "animations", f"{mob}.animation.json")))["animations"]
        for k in "abc":
            bones = {b["name"] for b in json.load(open(os.path.join(RP, "models", "entity", f"{mob}_{k}.geo.json")))["minecraft:geometry"][0]["bones"]}
            for n, v in a.items(): assert not set(v["bones"]) - bones, (mob, k, n, set(v["bones"]) - bones)

if __name__ == "__main__":
    for mob in MOBS: resources(mob); behaviour(mob)
    lang(); check(); print("claws made")
