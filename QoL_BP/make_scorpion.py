#!/usr/bin/env python3
"""2.28.0 GIANT SCORPION (docs/ARTHROPODS.md): his pick C in three colours, random. Run from QoL_BP: python3 make_scorpion.py"""
if __name__ == "__main__": __import__("guard").old(__file__)
import base64, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import arthropods2 as R
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
KEYS = list(R.SCORP_C)   # variant 0, 1, 2
TAIL = ("tail", "bulb", "sting")

# 2.29.0: the old sting only curled the tail tighter, so nobody could tell whether it hit. Now the tail draws back, whips over the head and stabs down
# in front of it (scripts/scorpion.js applies the hit at the same moment, 9 ticks in).
STRIKE = dict(tail0=48, tail1=14, tail2=2, tail3=-4, tail4=-4, bulb=35, sting=35, sting_tip=20)
def sting_anim():
    keys = lambda v: {"0.000": [0, 0, 0], "0.200": [round(-0.2 * v[0], 2), round(-0.2 * v[1], 2), round(-0.2 * v[2], 2)], "0.450": list(v), "0.500": list(v), "0.600": [0, 0, 0]}
    bones = {b: {"rotation": keys((a, 0, 0))} for b, a in STRIKE.items()}
    bones["tail0"]["position"] = keys((0, 6, -28))
    return {"loop": True, "animation_length": 0.6, "bones": bones}

def resources():
    geos, anims = [], None
    for k in KEYS:
        s = json.load(open(R.scorpion(k, R.SCORP_C[k]))); geo = s["files"]["geometry"]
        d = geo["minecraft:geometry"][0]["description"]; d.update(identifier="geometry.qol_scorpion", visible_bounds_width=9, visible_bounds_height=6, visible_bounds_offset=[0, 2, 0])
        geos.append(geo); wj(os.path.join(H, "mobspecs", f"scorpion_{k}.mobspec.json"), s)
        open(os.path.join(RP, "textures", "entity", f"qol_scorpion_{k}.png"), "wb").write(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))
        if anims is None:
            a = {n.split(".")[-1]: v for n, v in s["files"]["animation"]["animations"].items()}
            claws = {b: v for b, v in a["attack"]["bones"].items() if not b.startswith(TAIL)}
            anims = {"animation.qol_scorpion.walk": a["walk"], "animation.qol_scorpion.attack": dict(a["attack"], bones=claws), "animation.qol_scorpion.sting": sting_anim()}
    assert all(g == geos[0] for g in geos), "the three colours must share one model"
    wj(os.path.join(RP, "models", "entity", "scorpion.geo.json"), geos[0])
    wj(os.path.join(RP, "animations", "scorpion.animation.json"), {"format_version": "1.8.0", "animations": anims})
    wj(os.path.join(RP, "render_controllers", "qol_scorpion.render_controllers.json"), {"format_version": "1.8.0", "render_controllers": {"controller.render.qol_scorpion": {
        "arrays": {"textures": {"Array.skins": [f"Texture.{k}" for k in KEYS]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.skins[query.variant]"]}}})
    wj(os.path.join(RP, "entity", "scorpion.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {
        "identifier": "qol:scorpion", "materials": {"default": "entity_alphatest"},
        "textures": {k: f"textures/entity/qol_scorpion_{k}" for k in KEYS}, "geometry": {"default": "geometry.qol_scorpion"},
        "animations": {n: f"animation.qol_scorpion.{n}" for n in ("walk", "attack", "sting")},
        "scripts": {"animate": [{"walk": "query.modified_move_speed > 0.01"}, {"attack": "query.property('qol:strike') || variable.attack_time > 0.0"}, {"sting": "query.property('qol:sting')"}]},
        "render_controllers": ["controller.render.qol_scorpion"], "spawn_egg": {"base_color": "#1c1428", "overlay_color": "#82182a"}}}})

def behaviour():
    family = lambda *f: {"family": ["qol_scorpion", "qol_mount", "arthropod", *f]}
    hunt = {"minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "within_radius": 14, "reselect_targets": True,
            "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 14}]}}
    components = {
        "minecraft:health": {"value": 80, "max": 80}, "minecraft:collision_box": {"width": 2.0, "height": 1.4}, "minecraft:movement": {"value": 0.2},   # heavy
        "minecraft:nameable": {}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True, "breathes_water": False},
        "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": True}, "minecraft:jump.static": {}, "minecraft:movement.basic": {"max_turn": 90},
        "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 0.5625},
        "minecraft:navigation.walk": {"can_path_over_water": False, "avoid_damage_blocks": True}, "minecraft:conditional_bandwidth_optimization": {},
        "minecraft:loot": {"table": "loot_tables/entities/empty.json"}, "minecraft:attack": {"damage": 6}, "minecraft:knockback_resistance": {"value": 1.0},
        "minecraft:damage_sensor": {"triggers": {"cause": "entity_attack", "damage_multiplier": 0.6}},                        # armour
        "minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.2, "track_target": True, "cooldown_time": 1.5},
        "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 10, "probability": 0.02}, "minecraft:behavior.random_look_around": {"priority": 9}}
    groups = {
        "qol:wild": {"minecraft:type_family": family("monster"), "minecraft:despawn": {"despawn_from_distance": {}},
                     "minecraft:tameable": {"probability": 1.0, "tame_items": []},                     # tamed by script (mounts.js): soul lantern + spider eyes
                     "minecraft:behavior.hurt_by_target": {"priority": 1}, "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.7}},
        "qol:hunt": hunt,
        "qol:tamed": {"minecraft:type_family": family("mob"), "minecraft:is_tamed": {}, "minecraft:persistent": {},
                      "minecraft:rideable": {"seat_count": 1, "crouching_skip_interact": True, "family_types": ["player"], "interact_text": "action.interact.ride.horse",
                                             "seats": [{"position": [0, 1.3, 0.35]}]},
                      "minecraft:input_ground_controlled": {}, "minecraft:behavior.player_ride_tamed": {}},
        "qol:follow": {"minecraft:movement": {"value": 0.2}, "minecraft:behavior.follow_owner": {"priority": 4, "speed_multiplier": 1.2, "start_distance": 8, "stop_distance": 3, "can_teleport": True},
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
    flag = {"type": "bool", "default": False, "client_sync": True}
    wj(os.path.join(H, "entities", "scorpion.json"), {"format_version": "1.21.0", "minecraft:entity": {"description": {
        "identifier": "qol:scorpion", "is_spawnable": True, "is_summonable": True, "is_experimental": False,
        "properties": {"qol:strike": flag, "qol:sting": flag, "qol:waiting": flag}},
        "components": components, "component_groups": groups, "events": events}})

def lang():
    names = {"entity.qol:scorpion.name": "Giant Scorpion", "item.spawn_egg.entity.qol:scorpion.name": "Giant Scorpion Spawn Egg"}
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

def picture():
    R.sheet([R.V(os.path.join(H, "mobspecs", f"scorpion_{k}.mobspec.json")) for k in KEYS], [R.SCORP_C[k]["title"] for k in KEYS],
            os.path.join(os.path.dirname(H), "images", "scorpions.gif"), ("hand", "fixed", "finger", "head", "jaw"), "crushing + stinging", (-58, -10), still=40, cview=(26, 40))

if __name__ == "__main__":
    resources(); behaviour(); lang(); picture(); print("scorpion made")
