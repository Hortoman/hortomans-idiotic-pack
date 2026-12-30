#!/usr/bin/env python3
"""2.27.0 GIANT SOLIFUGE (docs/ARTHROPODS.md): the three designs of design/arthropods.py as three random variants of one mob. Run from QoL_BP: python3 make_solifuge.py"""
if __name__ == "__main__": __import__("guard").old(__file__)
import base64, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import arthropods as R
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
KEYS = list(R.SOLI)   # a, b, c = variant 0, 1, 2 (2.28.0: COLOURS of one body, like vanilla variants)
SHAPE = R.SOLI["a"]
COLOURS = ("body", "head", "leg", "joint", "jaw", "hair", "belly")

def resources():
    anims = None; geos = []
    for k in KEYS:
        look = dict(SHAPE, **{c: R.SOLI[k][c] for c in COLOURS})
        s = json.load(open(R.solifuge(k, look, shape_seed="a"))); geo = s["files"]["geometry"]
        d = geo["minecraft:geometry"][0]["description"]; d.update(visible_bounds_width=8, visible_bounds_height=5, visible_bounds_offset=[0, 1.5, 0])
        d["identifier"] = "geometry.qol_solifuge"; geos.append(geo)
        wj(os.path.join(H, "mobspecs", f"solifuge_{k}.mobspec.json"), s)
        open(os.path.join(RP, "textures", "entity", f"qol_solifuge_{k}.png"), "wb").write(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))
        if anims is None: anims = {n.replace("solifuge_a", "solifuge"): v for n, v in s["files"]["animation"]["animations"].items()}
    assert all(g == geos[0] for g in geos), "the three colours must share one model"
    wj(os.path.join(RP, "models", "entity", "solifuge.geo.json"), geos[0])
    for k in KEYS:
        old = os.path.join(RP, "models", "entity", f"solifuge_{k}.geo.json")
        if os.path.exists(old): os.remove(old)
    wj(os.path.join(RP, "animations", "solifuge.animation.json"), {"format_version": "1.8.0", "animations": anims})
    wj(os.path.join(RP, "render_controllers", "qol_solifuge.render_controllers.json"), {"format_version": "1.8.0", "render_controllers": {"controller.render.qol_solifuge": {
        "arrays": {"textures": {"Array.skins": [f"Texture.{k}" for k in KEYS]}},
        "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.skins[query.variant]"]}}})
    wj(os.path.join(RP, "entity", "solifuge.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {
        "identifier": "qol:solifuge", "materials": {"default": "entity_alphatest"},
        "textures": {k: f"textures/entity/qol_solifuge_{k}" for k in KEYS}, "geometry": {"default": "geometry.qol_solifuge"},
        "animations": {"walk": "animation.qol_solifuge.walk", "attack": "animation.qol_solifuge.attack"},
        "scripts": {"animate": [{"walk": "query.modified_move_speed > 0.01"}, {"attack": "query.property('qol:strike')"}]},
        "render_controllers": ["controller.render.qol_solifuge"], "spawn_egg": {"base_color": "#b2864e", "overlay_color": "#96441c"}}}})

def behaviour():
    family = lambda *f: {"family": ["qol_solifuge", "qol_mount", "arthropod", *f]}
    hunt = {"minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "within_radius": 20, "reselect_targets": True,
            "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 20}]}}
    components = {
        "minecraft:health": {"value": 40, "max": 40}, "minecraft:collision_box": {"width": 1.6, "height": 1.5}, "minecraft:movement": {"value": 0.34},   # as quick as the best horse
        "minecraft:nameable": {}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True, "breathes_water": False},
        "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True}, "minecraft:jump.static": {}, "minecraft:movement.basic": {"max_turn": 90},
        "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 0.5625},
        "minecraft:navigation.walk": {"can_path_over_water": False, "avoid_damage_blocks": True}, "minecraft:conditional_bandwidth_optimization": {},
        "minecraft:loot": {"table": "loot_tables/entities/empty.json"}, "minecraft:attack": {"damage": 3}, "minecraft:knockback_resistance": {"value": 0.4},
        "minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.25, "track_target": True, "cooldown_time": 0.5},
        "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 10, "probability": 0.02}, "minecraft:behavior.random_look_around": {"priority": 9}}
    groups = {
        "qol:wild": {"minecraft:type_family": family("monster"), "minecraft:despawn": {"despawn_from_distance": {}},
                     "minecraft:tameable": {"probability": 1.0, "tame_items": []},                     # tamed by script (mounts.js): thrown meat
                     "minecraft:behavior.hurt_by_target": {"priority": 1}, "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.6}},
        "qol:hunt": hunt,
        "qol:tamed": {"minecraft:type_family": family("mob"), "minecraft:is_tamed": {}, "minecraft:persistent": {},
                      "minecraft:rideable": {"seat_count": 1, "crouching_skip_interact": True, "family_types": ["player"], "interact_text": "action.interact.ride.horse",
                                             "seats": [{"position": [0, 1.45, 0]}]},
                      "minecraft:input_ground_controlled": {}, "minecraft:can_power_jump": {}, "minecraft:horse.jump_strength": {"value": 0.6},
                      "minecraft:behavior.player_ride_tamed": {}},
        "qol:follow": {"minecraft:movement": {"value": 0.34}, "minecraft:behavior.follow_owner": {"priority": 4, "speed_multiplier": 1.0, "start_distance": 8, "stop_distance": 3, "can_teleport": True},
                       "minecraft:behavior.owner_hurt_by_target": {"priority": 1}, "minecraft:behavior.owner_hurt_target": {"priority": 2}},
        "qol:waiting": {"minecraft:movement": {"value": 0.0}}}
    variant = [{"weight": 1, "add": {"component_groups": [f"qol:v{i}"]}} for i in range(3)]
    for i in range(3): groups[f"qol:v{i}"] = {"minecraft:variant": {"value": i}}
    events = {
        "minecraft:entity_spawned": {"sequence": [{"add": {"component_groups": ["qol:wild", "qol:hunt"]}}, {"randomize": variant}]},
        "qol:calm": {"remove": {"component_groups": ["qol:hunt"]}}, "qol:hunt": {"add": {"component_groups": ["qol:hunt"]}},
        "qol:tamed": {"remove": {"component_groups": ["qol:wild", "qol:hunt"]}, "add": {"component_groups": ["qol:tamed", "qol:follow"]}},
        "qol:wait": {"remove": {"component_groups": ["qol:follow"]}, "add": {"component_groups": ["qol:waiting"]}},
        "qol:follow": {"remove": {"component_groups": ["qol:waiting"]}, "add": {"component_groups": ["qol:follow"]}}}
    wj(os.path.join(H, "entities", "solifuge.json"), {"format_version": "1.21.0", "minecraft:entity": {"description": {
        "identifier": "qol:solifuge", "is_spawnable": True, "is_summonable": True, "is_experimental": False,
        "properties": {"qol:strike": {"type": "bool", "default": False, "client_sync": True}, "qol:waiting": {"type": "bool", "default": False, "client_sync": True}}},
        "components": components, "component_groups": groups, "events": events}})

def lang():
    names = {"entity.qol:solifuge.name": "Giant Solifuge", "item.spawn_egg.entity.qol:solifuge.name": "Giant Solifuge Spawn Egg"}
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

if __name__ == "__main__":
    resources(); behaviour(); lang(); print("solifuge made")
