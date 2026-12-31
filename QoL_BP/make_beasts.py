#!/usr/bin/env python3
"""2.30.0 THE NEW BEASTS, step 1 (T14 to T17): his look 1 of each, as wild creatures.
2.31.0: mosasaur, elasmosaur and Hatzegopteryx are tamed with thrown food and ridden (controls in scripts/mounts.js).
The models come from design/beasts.py. Run from QoL_BP: python3 make_beasts.py"""
if __name__ == "__main__": __import__("guard").old(__file__)
import base64, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import beasts as D
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
BOTH = ((-1, "R"), (1, "L"))
RARE = 1   # in 20: the rainbow glider

def spec(name, fn, k, table):
    fn(k, table[k])
    p = os.path.join(H, "design", "arthropods", f"{name}_{k}.mobspec.json"); s = json.load(open(p)); os.remove(p)
    a = s["files"]["animation"]["animations"]
    return s, a[f"animation.qol_{name}_{k}.walk"], a[f"animation.qol_{name}_{k}.attack"]

def loop(bones, length=None):
    return dict({"loop": True, "bones": bones}, **({"animation_length": length} if length else {}))

def ground_air(mob, walk, att, T):
    """-> (animations, what plays when) for one of the five"""
    wb = walk["bones"]
    if mob in ("mosasaur", "elasmosaur"):
        return {"swim": walk, "attack": att}, ["swim"]
    if mob == "hatzegopteryx":
        hide = {"open" + n: {"scale": [0.01, 0.01, 0.01]} for _, n in BOTH}
        step = {k: v for k, v in wb.items() if not k.startswith("open")}
        air = {}
        for sd, n in BOTH:
            air["arm" + n] = {"scale": [0.01, 0.01, 0.01]}; air["leg" + n] = {"rotation": [70, 0, 0]}
            air["open" + n] = {"rotation": D.K(1.6, lambda p, sd=sd: D.lift(sd, 6 + 30 * math.sin(2 * math.pi * p)))}
        anims = {"fold": loop(hide), "walk": loop(step, walk["animation_length"]), "air": loop(air, 1.6)}
        return anims, [{"fold": "query.is_on_ground"}, {"walk": "query.is_on_ground && query.modified_move_speed > 0.01"}, {"air": "!query.is_on_ground"}]
    air = {k: v for k, v in wb.items() if k != "root"}
    ground, step = {}, {}
    for sd, n in BOTH:
        ph = 0 if sd > 0 else math.pi
        step["leg" + n] = {"rotation": D.K(0.5, lambda p, ph=ph: (18 * math.sin(2 * math.pi * p + ph), 0, 0))}
        if mob == "sharovipteryx":
            ground["leg" + n] = {"rotation": list(D.lift(sd, 0, -38))}; ground["sail" + n] = {"scale": [0.45, 1, 1]}
        else:
            ground["wing" + n] = {"rotation": list(D.lift(sd, -6, -82)), "scale": [0.75, 1, 1]}
            ground["hind" + n] = {"rotation": list(D.lift(sd, 0, -70)), "scale": [0.6, 1, 1]}
    # clinging to a wall: body upright, nose up, belly to the wall, pushed forward onto it
    cling = {"root": {"rotation": [-85, 0, 0], "position": [0, 0, -10 if mob == "sharovipteryx" else -11]}}
    still, flying = "(query.is_on_ground || query.property('qol:cling'))", "!query.property('qol:cling') && (query.property('qol:glide') || !query.is_on_ground)"
    return ({"ground": loop(ground), "walk": loop(step, 0.5), "air": loop(air, T), "cling": loop(cling)},
            [{"ground": still + " && !query.property('qol:glide')"}, {"walk": "query.is_on_ground && query.modified_move_speed > 0.01"}, {"air": flying}, {"cling": "query.property('qol:cling')"}])

# name, design function, table, model name, title, egg colours, scale, box (before scale), health, damage, visible bounds
MOBS = [
    ("mosasaur", D.mosasaur, D.MOSA, "mosasaur", "Mosasaur", ("#465c70", "#cecebe"), 1.0, (2.4, 1.6), 80, 10, (22, 8)),
    ("elasmosaur", D.elasmosaur, D.ELAS, "elasmosaur", "Elasmosaur", ("#54705c", "#caccac"), 1.0, (2.6, 1.8), 60, 6, (20, 10)),
    ("hatzegopteryx", D.hatz_model, D.HATZ, "hatz", "Hatzegopteryx", ("#b69a70", "#be462c"), 1.0, (1.8, 3.6), 50, 7, (14, 8)),
    ("sharovipteryx", D.sharovipteryx, D.SHAR, "shar", "Sharovipteryx", ("#687a46", "#aa8c5a"), 0.45, (1.1, 0.7), 6, 0, (5, 3)),
    ("microraptor", D.microraptor, D.MICRO, "micro", "Microraptor", ("#22263a", "#6082b4"), 0.4, (1.5, 1.6), 10, 2, (6, 5)),
]

def resources(mob, fn, table, model, egg, bounds):
    s, walk, att = spec(model, fn, "a", table)
    looks = [("", s)]
    if mob == "sharovipteryx": looks.append(("_rare", spec(model, fn, "p", D.SHAR_RARE)[0]))
    for suffix, sp in looks:
        geo = sp["files"]["geometry"]
        geo["minecraft:geometry"][0]["description"].update(identifier=f"geometry.qol_{mob}{suffix}", visible_bounds_width=bounds[0], visible_bounds_height=bounds[1], visible_bounds_offset=[0, bounds[1] / 2, 0])
        wj(os.path.join(RP, "models", "entity", f"{mob}{suffix}.geo.json"), geo)
        open(os.path.join(RP, "textures", "entity", f"qol_{mob}{suffix}.png"), "wb").write(base64.b64decode(sp["texture"]["png"].split(",", 1)[1]))
    anims, animate = ground_air(mob, walk, att, walk["animation_length"])
    if mob in ("mosasaur", "elasmosaur"):   # the bite follows the game's swing
        anims["attack"] = dict(att, anim_time_update=f"variable.attack_time * {att['animation_length']}")
        animate = animate + [{"attack": "variable.attack_time > 0.0"}]
    wj(os.path.join(RP, "animations", f"{mob}.animation.json"), {"format_version": "1.8.0", "animations": {f"animation.qol_{mob}.{n}": a for n, a in anims.items()}})
    desc = {"identifier": f"qol:{mob}", "materials": {"default": "entity_alphatest"},
            "textures": {"default": f"textures/entity/qol_{mob}"}, "geometry": {"default": f"geometry.qol_{mob}"},
            "animations": {n: f"animation.qol_{mob}.{n}" for n in anims}, "scripts": {"animate": animate},
            "render_controllers": ["controller.render.default"], "spawn_egg": {"base_color": egg[0], "overlay_color": egg[1]}}
    if len(looks) > 1:
        desc["textures"]["rare"] = f"textures/entity/qol_{mob}_rare"; desc["geometry"]["rare"] = f"geometry.qol_{mob}_rare"
        rc = f"controller.render.qol_{mob}"; desc["render_controllers"] = [rc]
        wj(os.path.join(RP, "render_controllers", f"qol_{mob}.render_controllers.json"), {"format_version": "1.8.0", "render_controllers": {rc: {
            "arrays": {"textures": {"Array.skins": ["Texture.default", "Texture.rare"]}, "geometries": {"Array.shapes": ["Geometry.default", "Geometry.rare"]}},
            "geometry": "Array.shapes[query.variant]", "materials": [{"*": "Material.default"}], "textures": ["Array.skins[query.variant]"]}}})
    wj(os.path.join(RP, "entity", f"{mob}.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": desc}})

def behaviour(mob, scale, box, hp, dmg):
    fam = {"mosasaur": ["aquatic"], "elasmosaur": ["aquatic"], "hatzegopteryx": [], "sharovipteryx": ["lightweight"], "microraptor": ["lightweight"]}[mob]
    c = {"minecraft:type_family": {"family": [f"qol_{mob}", "mob"] + fam}, "minecraft:health": {"value": hp, "max": hp},
         "minecraft:collision_box": {"width": box[0], "height": box[1]}, "minecraft:scale": {"value": scale}, "minecraft:physics": {},
         "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True}, "minecraft:nameable": {},
         "minecraft:despawn": {"despawn_from_distance": {}}, "minecraft:conditional_bandwidth_optimization": {},
         "minecraft:behavior.random_look_around": {"priority": 9}}
    def fights(prey=None):
        c.update({"minecraft:attack": {"damage": dmg}, "minecraft:behavior.melee_box_attack": {"priority": 3, "speed_multiplier": 1.3, "track_target": True},
                  "minecraft:behavior.hurt_by_target": {"priority": 1}})
        if prey:
            c["minecraft:behavior.nearest_attackable_target"] = {"priority": 4, "within_radius": 16, "must_see": True, "attack_interval": {"min": 2, "max": 2} if mob in SEATS else {"range_min": 2, "range_max": 2},
                "entity_types": [{"max_dist": 16, "filters": {"any_of": [{"test": "is_family", "subject": "other", "value": v} for v in prey]}}]}
    if mob in ("mosasaur", "elasmosaur"):
        v = 0.14 if mob == "mosasaur" else 0.11
        c.update({"minecraft:movement": {"value": v}, "minecraft:underwater_movement": {"value": v}, "minecraft:movement.sway": {"sway_amplitude": 0.0},
                  "minecraft:navigation.generic": {"is_amphibious": False, "can_path_over_water": False, "can_swim": True, "can_walk": False, "can_sink": False},
                  "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True, "breathes_water": True},
                  "minecraft:knockback_resistance": {"value": 0.8},
                  "minecraft:behavior.random_swim": {"priority": 6, "interval": 0, "xz_dist": 24, "y_dist": 6}})
        fights(["squid", "fish", "drowned"] if mob == "mosasaur" else ["fish"])
    elif mob == "hatzegopteryx":
        c.update({"minecraft:movement": {"value": 0.22}, "minecraft:movement.basic": {}, "minecraft:jump.static": {},
                  "minecraft:navigation.walk": {"can_path_over_water": False, "avoid_damage_blocks": True, "avoid_water": True},
                  "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 0.5625},
                  "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0}, "minecraft:knockback_resistance": {"value": 0.6},
                  "minecraft:damage_sensor": {"triggers": {"cause": "fall", "deals_damage": False}},
                  "minecraft:behavior.float": {"priority": 0},
                  "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.8, "xz_dist": 16, "y_dist": 5},
                  "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 12}})
        fights()
    else:   # the small ones run on the ground; gliding, clinging and climbing are scripts/gliders.js. No powered flight.
        c.update({"minecraft:movement": {"value": 0.3}, "minecraft:movement.basic": {}, "minecraft:jump.static": {},
                  "minecraft:navigation.walk": {"avoid_water": True, "avoid_damage_blocks": True},
                  "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0},
                  "minecraft:damage_sensor": {"triggers": {"cause": "fall", "deals_damage": False}},
                  "minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.panic": {"priority": 1, "speed_multiplier": 1.4},
                  "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.9},
                  "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 8}})
        if dmg:
            del c["minecraft:behavior.panic"]; fights(["qol_sharovipteryx", "silverfish"])
    ent = {"description": {"identifier": f"qol:{mob}", "is_spawnable": True, "is_summonable": True, "is_experimental": False}, "components": c}
    if mob in ("sharovipteryx", "microraptor"):
        ent["description"]["properties"] = {n: {"type": "bool", "default": False, "client_sync": True} for n in ("qol:glide", "qol:cling")}
    if mob == "sharovipteryx":
        ent["component_groups"] = {"qol:common": {"minecraft:variant": {"value": 0}}, "qol:rare": {"minecraft:variant": {"value": 1}}}
        ent["events"] = {"minecraft:entity_spawned": {"randomize": [{"weight": 20 - RARE, "add": {"component_groups": ["qol:common"]}}, {"weight": RARE, "add": {"component_groups": ["qol:rare"]}}]}}
    if mob in SEATS: mount(mob, ent)
    wj(os.path.join(H, "entities", f"{mob}.json"), {"format_version": "1.26.0" if mob in SEATS else "1.21.0", "minecraft:entity": ent})

SEATS = {"mosasaur": [0, 1.45, 0.2], "elasmosaur": [0, 1.75, 0.2], "hatzegopteryx": [0, 2.4, 0.3]}   # my choice; not seen in the game
def mount(mob, ent):
    """wild -> tamed (by script), then ride / wait / follow. The water two steer and dash like the game's nautilus, Hatz flies like the happy ghast."""
    c = ent["components"]; water = mob != "hatzegopteryx"
    g = ent["component_groups"] = {}
    g["qol:wild"] = {"minecraft:despawn": c.pop("minecraft:despawn"), "minecraft:tameable": {"probability": 1.0, "tame_items": []}}
    g["qol:hunt"] = {k: c.pop(k) for k in list(c) if k == "minecraft:behavior.nearest_attackable_target"} or {"minecraft:behavior.hurt_by_target": c.pop("minecraft:behavior.hurt_by_target")}
    speed = {k: c.pop(k) for k in list(c) if k in ("minecraft:movement", "minecraft:underwater_movement")}
    c["minecraft:type_family"]["family"].append("qol_mount")
    g["qol:tamed"] = {"minecraft:is_tamed": {}, "minecraft:persistent": {}, "minecraft:behavior.player_ride_tamed": {"priority": 0},
                      "minecraft:rideable": {"seat_count": 1, "crouching_skip_interact": True, "family_types": ["player"], "interact_text": "action.interact.ride.horse",
                                             "seats": [dict({"position": SEATS[mob]}, **({"third_person_camera_radius": 8.0, "camera_relax_distance_smoothing": 6.0} if mob in ("mosasaur", "elasmosaur", "hatzegopteryx") else {}))]}}
    g["qol:follow"] = dict(speed, **{"minecraft:behavior.follow_owner": {"priority": 4, "speed_multiplier": 1.2, "start_distance": 10, "stop_distance": 5, "can_teleport": True},
                                     "minecraft:behavior.owner_hurt_by_target": {"priority": 1}, "minecraft:behavior.owner_hurt_target": {"priority": 2}})
    g["qol:waiting"] = {k: {"value": 0.0} for k in speed}
    if water:
        g["qol:tamed"].update({"minecraft:free_camera_controlled": {"strafe_speed_modifier": 0.7, "backwards_movement_modifier": 0.5},
                               "minecraft:dash_action": {"cooldown_time": 2, "horizontal_momentum": 154.0, "vertical_momentum": 0.1, "can_dash_underwater": True, "direction": "passenger"},
                               "minecraft:underwater_mount_breathing": {}})
    else:
        walk = {k: c.pop(k) for k in ("minecraft:physics", "minecraft:movement.basic")}
        g["qol:ground"] = dict(walk, **{"minecraft:input_ground_controlled": {}})
        g["qol:air"] = {"minecraft:physics": {"has_gravity": False}, "minecraft:movement.hover": {}, "minecraft:flying_speed": {"value": 0.2}, "minecraft:can_fly": {},
                        "minecraft:free_camera_controlled": {"strafe_speed_modifier": 1.0, "backwards_movement_modifier": 0.5},
                        "minecraft:vertical_movement_action": {"vertical_velocity": 0.5}}
        g["qol:tamed"]["minecraft:inventory"] = {"inventory_size": 54, "container_type": "container", "additional_slots_per_strength": 0, "can_be_siphoned_from": False, "private": False, "restrict_to_owner": True}
        g["qol:tamed"]["minecraft:rideable"].update(on_rider_enter_event="qol:mounted", on_rider_exit_event="qol:dismounted")
    spawned = ["qol:wild", "qol:hunt"] + ([] if water else ["qol:ground"])
    ent["events"] = {"minecraft:entity_spawned": {"add": {"component_groups": spawned}},
                     "qol:calm": {"remove": {"component_groups": ["qol:hunt"]}}, "qol:hunt": {"add": {"component_groups": ["qol:hunt"]}},
                     "qol:tamed": {"sequence": [{"remove": {"component_groups": ["qol:wild", "qol:hunt"]}}, {"add": {"component_groups": ["qol:tamed", "qol:follow"]}}]},
                     "qol:wait": {"sequence": [{"remove": {"component_groups": ["qol:follow"]}}, {"add": {"component_groups": ["qol:waiting"]}}]},
                     "qol:follow": {"sequence": [{"remove": {"component_groups": ["qol:waiting"]}}, {"add": {"component_groups": ["qol:follow"]}}]}}
    if not water:
        for name, off, on in (("qol:mounted", "qol:ground", "qol:air"), ("qol:dismounted", "qol:air", "qol:ground")):
            ent["events"][name] = {"sequence": [{"remove": {"component_groups": [off]}}, {"add": {"component_groups": [on]}}]}
    ent["description"]["properties"] = {n: {"type": "bool", "default": False, "client_sync": True} for n in ("qol:strike", "qol:sting", "qol:waiting")}

def spawns():
    def rule(mob, pop, tags, weight, herd, extra):
        cond = [dict(extra, **{"minecraft:weight": {"default": weight}, "minecraft:herd": {"min_size": herd[0], "max_size": herd[1]},
                               "minecraft:biome_filter": {"test": "has_biome_tag", "operator": "==", "value": t}}) for t in tags]
        wj(os.path.join(H, "spawn_rules", f"{mob}.json"), {"format_version": "1.8.0", "minecraft:spawn_rules": {"description": {"identifier": f"qol:{mob}", "population_control": pop}, "conditions": cond}})
    sea = {"minecraft:spawns_underwater": {}, "minecraft:height_filter": {"min": 0, "max": 56}, "minecraft:density_limit": {"underwater": 1}}
    rule("mosasaur", "water_animal", ["ocean"], 1, (1, 1), sea)
    rule("elasmosaur", "water_animal", ["ocean"], 2, (1, 2), sea)
    day = {"minecraft:spawns_on_surface": {}, "minecraft:brightness_filter": {"min": 7, "max": 15, "adjust_for_weather": False}}
    rule("hatzegopteryx", "animal", ["savanna", "plains"], 2, (1, 2), dict(day, **{"minecraft:density_limit": {"surface": 2}}))
    rule("sharovipteryx", "animal", ["forest"], 5, (1, 3), dict(day, **{"minecraft:density_limit": {"surface": 4}}))
    rule("microraptor", "animal", ["jungle", "forest"], 4, (2, 4), dict(day, **{"minecraft:density_limit": {"surface": 4}}))

def lang():
    names = {}
    for m in MOBS: names.update({f"entity.qol:{m[0]}.name": m[4], f"item.spawn_egg.entity.qol:{m[0]}.name": m[4] + " Spawn Egg"})
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

def check():
    """every animated bone exists in its model"""
    for m in MOBS:
        mob = m[0]; geo = json.load(open(os.path.join(RP, "models", "entity", f"{mob}.geo.json")))
        bones = {b["name"] for b in geo["minecraft:geometry"][0]["bones"]}
        for n, a in json.load(open(os.path.join(RP, "animations", f"{mob}.animation.json")))["animations"].items():
            missing = set(a["bones"]) - bones
            assert not missing, (n, missing)

if __name__ == "__main__":
    for name, fn, table, model, title, egg, scale, box, hp, dmg, bounds in MOBS:
        resources(name, fn, table, model, egg, bounds); behaviour(name, scale, box, hp, dmg)
    spawns(); lang(); check(); print("beasts made")
