#!/usr/bin/env python3
"""2.45.0 Mars surface fauna, step 1 (T10.8): the Harpooner (hunter, 8 blocks) and the Sailrunner (its prey, 3 blocks). Our own designs.
Run from QoL_BP: python3 make_marsfauna.py, then make_growth.py and make_zoo.py"""
import base64, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
from arthropods import B
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
def box(b, cx, y, cz, w, h, d, col, **kw): return b.c([cx - w / 2, y, cz - d / 2], [w, h, d], col, **kw)

def leg(b, n, x, hip, z, w, col, dark, bend):
    knee = hip * 0.52
    b.bone("leg" + n, "body", [x, hip, z], [box(b, x, knee, z + bend / 2, w, hip - knee + 3, w + 1, col)])
    b.bone("shin" + n, "leg" + n, [x, knee, z + bend], [box(b, x, 2, z + bend, w - 2, knee - 1, w - 2, dark), box(b, x, 0, z + bend - 2, w + 2, 3, w + 6, dark)])

def harpooner():
    b = B("harpooner", 1024, 911); hide, dark, glow, belly = (66, 40, 46), (34, 22, 28), (255, 176, 40), (132, 84, 74)
    b.bone("root", None, [0, 0, 0])
    b.bone("body", "root", [0, 72, 0], [box(b, 0, 66, 2, 26, 24, 40, hide, band=6), box(b, 0, 62, 0, 18, 5, 30, belly), box(b, 0, 90, 8, 8, 6, 22, dark)]
           + [box(b, sx, 74 + 4 * (i % 2), -10 + i * 9, 1, 3, 3, glow, grain=4) for sx in (-13.5, 13.5) for i in range(4)])
    for n, x, z, bend in (("L", 15, -8, 6), ("R", -15, -8, 6), ("B", 0, 22, -8)): leg(b, n, x, 72, z, 9, hide, dark, bend)
    b.bone("neck", "body", [0, 86, -16], [box(b, 0, 82, -20, 12, 34, 12, hide, band=5)])
    b.bone("head", "neck", [0, 114, -20], [box(b, 0, 112, -26, 16, 14, 24, hide), box(b, 0, 108, -34, 8, 6, 18, dark), box(b, 0, 126, -20, 3, 8, 10, dark)]
           + [box(b, sx, 118 + dy, -30, 2, 3, 3, glow, grain=4) for sx in (-8, 8) for dy in (0, 5)])
    b.bone("tongue", "head", [0, 111, -40], [box(b, 0, 110, -68, 2, 2, 56, (190, 60, 80)), box(b, 0, 109, -98, 6, 4, 6, (222, 210, 190))])
    return b

def sailrunner():
    b = B("sailrunner", 512, 417); hide, dark, sail, belly = (196, 138, 78), (104, 66, 44), (214, 74, 56), (226, 196, 150)
    b.bone("root", None, [0, 0, 0])
    b.bone("body", "root", [0, 28, 0], [box(b, 0, 25, 0, 11, 11, 24, hide, band=4), box(b, 0, 23, 0, 8, 3, 18, belly)])
    b.bone("sail", "body", [0, 36, 0], [box(b, 0, 36, z, 1, h, 4, sail) for z, h in ((-8, 7), (-4, 11), (0, 14), (4, 11), (8, 6))])
    for n, x, z, bend in (("FL", 6, -9, 3), ("FR", -6, -9, 3), ("BL", 6, 9, -4), ("BR", -6, 9, -4)): leg(b, n, x, 28, z, 4, hide, dark, bend)
    b.bone("neck", "body", [0, 33, -11], [box(b, 0, 31, -13, 5, 13, 6, hide)])
    b.bone("head", "neck", [0, 43, -13], [box(b, 0, 41, -16, 7, 7, 11, hide), box(b, 0, 40, -23, 3, 3, 6, dark)]
           + [box(b, sx, 44, -18, 1, 3, 3, (20, 16, 14), grain=3) for sx in (-4, 4)] + [box(b, sx, 47, -13, 2, 8, 1, dark) for sx in (-2.5, 2.5)])
    return b

def swing(amp, phase):   # a looping swing that follows the distance walked
    return {"rotation": [f"math.cos(query.anim_time * 360.0 + {phase}) * {amp}", 0, 0]}
def walk(phases, amp, stride):
    bones = {}
    for n, p in phases.items():
        bones["leg" + n] = swing(amp, p); bones["shin" + n] = swing(amp * 0.6, p + 90)
    bones["neck"] = swing(3, 0)
    return {"loop": True, "anim_time_update": f"query.modified_distance_moved * {stride}", "bones": bones}

# name, model, title, egg, box, health, damage, speed, bounds, walk
MOBS = [
    ("harpooner", harpooner, "Harpooner", ("#422830", "#ffb028"), (2.4, 7.5), 120, 9, 0.3, (16, 11), walk({"L": 0, "R": 240, "B": 120}, 22, 0.12)),
    ("sailrunner", sailrunner, "Sailrunner", ("#c48a4e", "#d64a38"), (1.1, 2.6), 24, 0, 0.36, (5, 5), walk({"FL": 0, "BR": 0, "FR": 180, "BL": 180}, 34, 0.3)),
]

def resources(mob, fn, egg, bounds, gait):
    p = fn().done({}, mob); s = json.load(open(p)); os.remove(p)
    geo = s["files"]["geometry"]
    geo["minecraft:geometry"][0]["description"].update(identifier=f"geometry.qol_{mob}", visible_bounds_width=bounds[0], visible_bounds_height=bounds[1], visible_bounds_offset=[0, bounds[1] / 2, 0])
    wj(os.path.join(RP, "models", "entity", f"{mob}.geo.json"), geo)
    open(os.path.join(RP, "textures", "entity", f"qol_{mob}.png"), "wb").write(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))
    anims, animate = {"walk": gait}, ["walk"]
    if mob == "harpooner":   # the tongue is drawn in until it strikes
        anims["tongue"] = {"loop": True, "bones": {"tongue": {"scale": [0.01, 0.01, 0.01]}}}
        anims["attack"] = {"loop": True, "anim_time_update": "variable.attack_time", "animation_length": 1.0, "bones": {
            "tongue": {"scale": {"0.0": [1, 1, 0.1], "0.3": [1, 1, 1], "0.6": [1, 1, 1], "1.0": [1, 1, 0.1]}},
            "neck": {"rotation": {"0.0": [0, 0, 0], "0.3": [35, 0, 0], "0.6": [35, 0, 0], "1.0": [0, 0, 0]}}}}
        animate += [{"tongue": "variable.attack_time <= 0.0"}, {"attack": "variable.attack_time > 0.0"}]
    wj(os.path.join(RP, "animations", f"{mob}.animation.json"), {"format_version": "1.8.0", "animations": {f"animation.qol_{mob}.{n}": a for n, a in anims.items()}})
    wj(os.path.join(RP, "entity", f"{mob}.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {
        "identifier": f"qol:{mob}", "materials": {"default": "entity_alphatest"}, "textures": {"default": f"textures/entity/qol_{mob}"},
        "geometry": {"default": f"geometry.qol_{mob}"}, "animations": {n: f"animation.qol_{mob}.{n}" for n in anims}, "scripts": {"animate": animate},
        "render_controllers": ["controller.render.default"], "spawn_egg": {"base_color": egg[0], "overlay_color": egg[1]}}}})

def behaviour(mob, size, hp, dmg, speed):
    c = {"minecraft:type_family": {"family": [f"qol_{mob}", "mob"]}, "minecraft:health": {"value": hp, "max": hp},
         "minecraft:collision_box": {"width": size[0], "height": size[1]}, "minecraft:scale": {"value": 1.0}, "minecraft:physics": {},
         "minecraft:movement": {"value": speed}, "minecraft:movement.basic": {}, "minecraft:jump.static": {},
         "minecraft:navigation.walk": {"avoid_water": True, "avoid_damage_blocks": True},
         "minecraft:variable_max_auto_step": {"base_value": 1.5625, "controlled_value": 1.5625, "jump_prevented_value": 0.5625},
         "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0}, "minecraft:damage_sensor": {"triggers": {"cause": "fall", "deals_damage": False}},
         "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True}, "minecraft:nameable": {}, "minecraft:despawn": {"despawn_from_distance": {}},
         "minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.7, "xz_dist": 20},
         "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 16}, "minecraft:behavior.random_look_around": {"priority": 9}}
    fam = lambda v: {"test": "is_family", "subject": "other", "value": v}
    if dmg:
        c.update({"minecraft:attack": {"damage": dmg}, "minecraft:knockback_resistance": {"value": 0.8},
                  "minecraft:behavior.melee_box_attack": {"priority": 3, "speed_multiplier": 1.35, "track_target": True},
                  "minecraft:behavior.hurt_by_target": {"priority": 1},
                  "minecraft:behavior.nearest_attackable_target": {"priority": 4, "within_radius": 32, "must_see": True, "attack_interval": 40,
                      "entity_types": [{"max_dist": 32, "filters": fam("qol_sailrunner")}, {"max_dist": 16, "filters": fam("player")}]}})
    else:
        c.update({"minecraft:behavior.panic": {"priority": 1, "speed_multiplier": 1.4},
                  "minecraft:behavior.avoid_mob_type": {"priority": 2, "entity_types": [{"filters": fam("qol_harpooner"), "max_dist": 24, "walk_speed_multiplier": 1.2, "sprint_speed_multiplier": 1.4}]}})
    wj(os.path.join(H, "entities", f"{mob}.json"), {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": f"qol:{mob}", "is_spawnable": True, "is_summonable": True, "is_experimental": False}, "components": c}})

def lang():
    names = {}
    for m in MOBS: names.update({f"entity.qol:{m[0]}.name": m[2], f"item.spawn_egg.entity.qol:{m[0]}.name": m[2] + " Spawn Egg"})
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

if __name__ == "__main__":
    for mob, fn, title, egg, size, hp, dmg, speed, bounds, gait in MOBS:
        resources(mob, fn, egg, bounds, gait); behaviour(mob, size, hp, dmg, speed)
    lang(); print("mars fauna made")
