#!/usr/bin/env python3
"""2.31.0 THE MANTIS (T2), his picks of 2026-12-26: one body, three colours, head 1. Female (rideable, tamed with her head on yours), male (smaller, faster,
weaker), and the head you wear. Behaviour: scripts/mantis.js and scripts/mounts.js. Run from QoL_BP: python3 make_mantis.py"""
if __name__ == "__main__": __import__("guard").old(__file__)
import base64, io, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import arthropods2 as R
import arthropods3 as D
from PIL import Image, ImageDraw
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
COLOURS = [("green", "a"), ("leaf", "b"), ("devil", "c")]
HEAD = "qol:mantis_head"

def specs(sex):
    out = []
    for nm, k in reversed(COLOURS):   # the A colours last, so design/arthropods keeps them
        L = dict(R.MANT["a"], **{x: R.MANT[k][x] for x in ("body", "belly", "dark", "eye", "mark", "vein", "memb")})
        p = R.mantis("a", L, sex, head_fn=D.head_true); out.append((nm, json.load(open(p))))
    return out[::-1]

def resources(mob, sex, egg):
    geos, anims = [], None
    for nm, s in specs(sex):
        geo = s["files"]["geometry"]; geo["minecraft:geometry"][0]["description"].update(identifier=f"geometry.qol_{mob}", visible_bounds_width=9, visible_bounds_height=8, visible_bounds_offset=[0, 3, 0])
        geos.append(geo); os.makedirs(os.path.join(RP, "textures", "entity"), exist_ok=True)
        open(os.path.join(RP, "textures", "entity", f"qol_{mob}_{nm}.png"), "wb").write(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))
        a = {n.split(".")[-1]: v for n, v in s["files"]["animation"]["animations"].items()}
        jump = dict(a["jump"], bones={b: v for b, v in a["jump"]["bones"].items() if b != "root"})   # the game moves the body, the wings beat
        anims = {f"animation.qol_{mob}.walk": a["walk"], f"animation.qol_{mob}.attack": a["attack"], f"animation.qol_{mob}.jump": jump}
    assert all(g == geos[0] for g in geos), "the three colours must share one model: " + mob
    wj(os.path.join(RP, "models", "entity", f"{mob}.geo.json"), geos[0])
    wj(os.path.join(RP, "animations", f"{mob}.animation.json"), {"format_version": "1.8.0", "animations": anims})
    names = [n for n, _ in COLOURS]
    wj(os.path.join(RP, "render_controllers", f"qol_{mob}.render_controllers.json"), {"format_version": "1.8.0", "render_controllers": {f"controller.render.qol_{mob}": {
        "arrays": {"textures": {"Array.skins": [f"Texture.{k}" for k in names]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.skins[query.variant]"]}}})
    wj(os.path.join(RP, "entity", f"{mob}.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {
        "identifier": f"qol:{mob}", "materials": {"default": "entity_alphatest"}, "textures": {k: f"textures/entity/qol_{mob}_{k}" for k in names},
        "geometry": {"default": f"geometry.qol_{mob}"}, "animations": {n: f"animation.qol_{mob}.{n}" for n in ("walk", "attack", "jump")},
        "scripts": {"animate": [{"walk": "query.is_on_ground && query.modified_move_speed > 0.01"}, {"attack": "query.property('qol:strike') || variable.attack_time > 0.0"}, {"jump": "!query.is_on_ground"}]},
        "render_controllers": [f"controller.render.qol_{mob}"], "spawn_egg": {"base_color": egg[0], "overlay_color": egg[1]}}}})
    return geos[0]

def behaviour(mob, female):
    hp, dmg, box = (64, 12, (1.4, 2.2)) if female else (32, 6, (1.0, 1.5))
    family = lambda side: {"family": [f"qol_{mob}", "arthropod", side] + (["qol_mount"] if female else [])}
    prey = [{"test": "is_family", "subject": "other", "value": "player"}]
    if female: prey.append({"test": "has_equipment", "subject": "other", "domain": "head", "operator": "!=", "value": HEAD})
    c = {"minecraft:health": {"value": hp, "max": hp}, "minecraft:collision_box": {"width": box[0], "height": box[1]}, "minecraft:physics": {},
         "minecraft:nameable": {}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": True}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0},
         "minecraft:navigation.walk": {"can_path_over_water": False, "avoid_damage_blocks": True}, "minecraft:movement.basic": {"max_turn": 90}, "minecraft:jump.static": {},
         "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 0.5625},
         "minecraft:conditional_bandwidth_optimization": {}, "minecraft:loot": {"table": "loot_tables/entities/mantis.json"}, "minecraft:attack": {"damage": dmg},
         "minecraft:damage_sensor": {"triggers": {"cause": "fall", "deals_damage": "no"}}, "minecraft:behavior.float": {"priority": 0},
         "minecraft:behavior.melee_box_attack": {"priority": 3, "speed_multiplier": 1.2, "track_target": True, "cooldown_time": 2.2 if female else 1.4},
         "minecraft:behavior.random_look_around": {"priority": 9}}
    move = lambda v: {"minecraft:movement": {"value": v}}
    g = {"qol:wild": {"minecraft:type_family": family("monster"), "minecraft:despawn": {"despawn_from_distance": {}}, "minecraft:behavior.hurt_by_target": {"priority": 1}},
         "qol:roam": dict(move(0.2 if female else 0.3), **{"minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.8}}),
         "qol:watch": move(0.0),
         "qol:pounce": dict(move(0.32 if female else 0.42), **{"minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "within_radius": 24, "reselect_targets": True,
                                                                                                         "entity_types": [{"filters": {"all_of": prey}, "max_dist": 24}]}})}
    for i in range(3): g[f"qol:v{i}"] = {"minecraft:variant": {"value": i}}
    swap = lambda on: {"sequence": [{"remove": {"component_groups": [x for x in ("qol:roam", "qol:watch", "qol:pounce") if x != on]}}, {"add": {"component_groups": [on]}}]}
    events = {"minecraft:entity_spawned": {"sequence": [{"add": {"component_groups": ["qol:wild", "qol:roam"]}}, {"randomize": [{"weight": 1, "add": {"component_groups": [f"qol:v{i}"]}} for i in range(3)]}]},
              "qol:roam": swap("qol:roam"), "qol:watch": swap("qol:watch"), "qol:pounce": swap("qol:pounce")}
    if female:
        g["qol:wild"]["minecraft:tameable"] = {"probability": 1.0, "tame_items": []}
        g["qol:tamed"] = {"minecraft:type_family": family("mob"), "minecraft:is_tamed": {}, "minecraft:persistent": {},
                          "minecraft:rideable": {"seat_count": 1, "crouching_skip_interact": True, "family_types": ["player"], "interact_text": "action.interact.ride.horse",
                                                 "seats": [{"position": [0, 1.7, 0.1]}]},
                          "minecraft:input_ground_controlled": {}, "minecraft:can_power_jump": {}, "minecraft:horse.jump_strength": {"value": 1.0}, "minecraft:behavior.player_ride_tamed": {}}
        g["qol:follow"] = dict(move(0.32), **{"minecraft:behavior.follow_owner": {"priority": 4, "speed_multiplier": 1.2, "start_distance": 8, "stop_distance": 3, "can_teleport": True},
                                               "minecraft:behavior.owner_hurt_by_target": {"priority": 1}, "minecraft:behavior.owner_hurt_target": {"priority": 2}})
        g["qol:waiting"] = move(0.0)
        events.update({"qol:calm": swap("qol:roam"), "qol:hunt": swap("qol:roam"),
                       "qol:tamed": {"sequence": [{"remove": {"component_groups": ["qol:wild", "qol:roam", "qol:watch", "qol:pounce"]}}, {"add": {"component_groups": ["qol:tamed", "qol:follow"]}}]},
                       "qol:wait": {"sequence": [{"remove": {"component_groups": ["qol:follow"]}}, {"add": {"component_groups": ["qol:waiting"]}}]},
                       "qol:follow": {"sequence": [{"remove": {"component_groups": ["qol:waiting"]}}, {"add": {"component_groups": ["qol:follow"]}}]}})
    flag = {"type": "bool", "default": False, "client_sync": True}
    wj(os.path.join(H, "entities", f"{mob}.json"), {"format_version": "1.26.0", "minecraft:entity": {"description": {"identifier": f"qol:{mob}", "is_spawnable": True, "is_summonable": True,
        "is_experimental": False, "properties": {n: flag for n in ("qol:strike", "qol:sting", "qol:waiting")}}, "components": c, "component_groups": g, "events": events}})
    cond = [{"minecraft:spawns_on_surface": {}, "minecraft:brightness_filter": {"min": 7, "max": 15, "adjust_for_weather": False}, "minecraft:density_limit": {"surface": 1 if female else 2},
             "minecraft:weight": {"default": 1 if female else 2}, "minecraft:herd": {"min_size": 1, "max_size": 1}, "minecraft:biome_filter": {"test": "has_biome_tag", "operator": "==", "value": t}}
            for t in ("jungle",)]          # its own biome only (owner, 2026-12-31)
    wj(os.path.join(H, "spawn_rules", f"{mob}.json"), {"format_version": "1.8.0", "minecraft:spawn_rules": {"description": {"identifier": f"qol:{mob}", "population_control": "monster"}, "conditions": cond}})

def head(geo):
    """the item, and the mantis's own head worn over yours: her head bones at a bit over half size, in front of the face"""
    bones = geo["minecraft:geometry"][0]["bones"]; keep = {"head"}
    for b in bones:
        if b.get("parent") in keep: keep.add(b["name"])
    cubes = next(b for b in bones if b["name"] == "head")["cubes"]
    mid = [(min(c["origin"][i] for c in cubes) + max(c["origin"][i] + c["size"][i] for c in cubes)) / 2 for i in range(3)]
    d = [t - m for t, m in zip((0, 28, -5.5), mid)]; move = lambda v: [round(a + b, 2) for a, b in zip(v, d)]
    out = [{"name": "head", "pivot": [0, 24, 0]}, {"name": "mask", "parent": "head", "pivot": [0, 28, -5.5]}]
    for b in json.loads(json.dumps(bones)):
        if b["name"] not in keep: continue
        b["pivot"] = move(b["pivot"])
        for c in b.get("cubes", []):
            c["origin"] = move(c["origin"])
            if "pivot" in c: c["pivot"] = move(c["pivot"])
        if b["name"] == "head": b.update(name="face", parent="mask"); b.pop("rotation", None)
        elif b["parent"] == "head": b["parent"] = "face"
        out.append(b)
    desc = dict(geo["minecraft:geometry"][0]["description"], identifier="geometry.qol_mantis_head", visible_bounds_width=3, visible_bounds_height=3, visible_bounds_offset=[0, 1.5, 0])
    wj(os.path.join(RP, "models", "entity", "mantis_head.geo.json"), {"format_version": geo["format_version"], "minecraft:geometry": [{"description": desc, "bones": out}]})
    tex = Image.open(os.path.join(RP, "textures", "entity", "qol_mantis_green.png")); tex.save(os.path.join(RP, "textures", "attachable", "qol_mantis_head.png"))
    wj(os.path.join(RP, "animations", "mantis_head.animation.json"), {"format_version": "1.8.0", "animations": {"animation.qol_mantis_head.worn": {"loop": True, "bones": {"mask": {"scale": 0.55}}}}})
    wj(os.path.join(RP, "attachables", "qol_mantis_head.json"), {"format_version": "1.10.0", "minecraft:attachable": {"description": {
        "identifier": HEAD, "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/attachable/qol_mantis_head"}, "geometry": {"default": "geometry.qol_mantis_head"},
        "animations": {"worn": "animation.qol_mantis_head.worn"}, "scripts": {"animate": ["worn"]}, "render_controllers": ["controller.render.default"]}}})
    i = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); q = ImageDraw.Draw(i); L = R.MANT["a"]
    q.polygon([(2, 4), (13, 4), (8, 13), (7, 13)], fill=L["body"], outline=L["dark"])
    for x in (0, 11): q.ellipse([x, 2, x + 4, 7], fill=L["eye"], outline=L["dark"]); q.point((x + 2, 4), fill=(16, 12, 12))
    q.line([(6, 3), (4, 0)], fill=L["dark"]); q.line([(9, 3), (11, 0)], fill=L["dark"]); q.line([(7, 13), (6, 15)], fill=(16, 12, 12)); q.line([(8, 13), (9, 15)], fill=(16, 12, 12))
    i.save(os.path.join(RP, "textures", "items", "qol_mantis_head.png"))
    p = os.path.join(RP, "textures", "item_texture.json"); t = json.load(open(p)); t["texture_data"]["qol_mantis_head"] = {"textures": "textures/items/qol_mantis_head"}; wj(p, t)
    wj(os.path.join(H, "items", "mantis_head.json"), {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": HEAD, "menu_category": {"category": "equipment", "group": "minecraft:itemGroup.name.helmet"}},
        "components": {"minecraft:icon": {"textures": {"default": "qol_mantis_head"}}, "minecraft:max_stack_size": 1, "minecraft:wearable": {"slot": "slot.armor.head", "protection": 1}}}})
    wj(os.path.join(H, "loot_tables", "entities", "mantis.json"), {"pools": [{"rolls": 1, "entries": [{"type": "item", "name": HEAD, "weight": 1}]}]})

def lang():
    names = {"entity.qol:mantis.name": "Giant Mantis", "item.spawn_egg.entity.qol:mantis.name": "Giant Mantis Spawn Egg",
             "entity.qol:mantis_male.name": "Giant Mantis (male)", "item.spawn_egg.entity.qol:mantis_male.name": "Male Giant Mantis Spawn Egg", "item.qol:mantis_head": "Mantis Head"}
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

def check():
    for mob in ("mantis", "mantis_male"):
        bones = {b["name"] for b in json.load(open(os.path.join(RP, "models", "entity", f"{mob}.geo.json")))["minecraft:geometry"][0]["bones"]}
        for n, a in json.load(open(os.path.join(RP, "animations", f"{mob}.animation.json")))["animations"].items(): assert not set(a["bones"]) - bones, (n, set(a["bones"]) - bones)

if __name__ == "__main__":
    female = resources("mantis", "female", ("#5c8c2a", "#e24628")); resources("mantis_male", "male", ("#96aa40", "#2e5418"))
    behaviour("mantis", True); behaviour("mantis_male", False); head(female); lang(); check(); print("mantis made")
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
