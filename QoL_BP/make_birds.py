#!/usr/bin/env python3
"""2.23.0 CARGO BIRDS + SEAGULL (docs/CARGO_BIRDS.md): pack files from the models he picked (design/birds.py: pelican C, frigatebird C, herring gull).
Run from QoL_BP: python3 make_birds.py. Also writes mobspecs/{pelican,frigatebird,seagull}.mobspec.json (openable in Mob Forge)."""
if __name__ == "__main__": __import__("guard").old(__file__)
import base64, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import birds as B

def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
FISH = ["minecraft:cod", "minecraft:salmon", "minecraft:tropical_fish"]
# id: (model, animations, family, health, collision (w, h), render scale, cargo, egg colours, name)
BIRDS = {
    "pelican":     (lambda: B.pelican("c"), lambda: B.anims("pelican", "c"), 20, (0.9, 1.4), 0.8, True, ("#f4f2ee", "#eea8aa"), "Pelican"),
    "frigatebird": (lambda: B.frigate("c"), lambda: B.anims("frigatebird", "c"), 20, (0.8, 1.1), 0.8, True, ("#141e22", "#be0e16"), "Frigatebird"),
    "seagull":     (lambda: B.seagull("a"), lambda: B.gull_anims("a"), 10, (0.5, 0.7), 0.8, False, ("#f4f4f0", "#f6c42c"), "Seagull"),
}
# where the preview lifted the model off the ground to show it flying, the game must not: the entity itself is in the air
LIFT = {"fly": {"pelican": 15, "frigatebird": 15, "seagull": 14}, "swoop": {"seagull": 14}}

def pack_anims(name, anims):
    out = {}
    for k, a in anims.items():
        kind = k.split(".")[-1]; a = json.loads(json.dumps(a))
        lift = LIFT.get(kind, {}).get(name, 0)
        pos = a["bones"].get("root", {}).get("position")
        if lift and isinstance(pos, dict): a["bones"]["root"]["position"] = {t: [v[0], round(v[1] - lift, 2), v[2]] for t, v in pos.items()}
        out[f"animation.qol_{name}.{kind}"] = a
    return out

def client(name, scale, egg, cargo):
    gull = name == "seagull"
    air = "!query.is_on_ground" if gull else "!query.is_on_ground && !query.property('qol:waiting')"
    ground = "query.is_on_ground && query.modified_move_speed > 0.01" + ("" if gull else " && !query.property('qol:waiting')")
    animate = [{"fly": air + (" && !query.property('qol:swoop')" if gull else "")}, {"walk": ground}]
    animate.append({"swoop": "query.property('qol:swoop')"} if gull else {"wait": "query.property('qol:waiting')"})
    kinds = ("fly", "walk", "swoop") if gull else ("fly", "walk", "wait")
    return {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{name}", "materials": {"default": "entity_alphatest"},
        "textures": {"default": f"textures/entity/qol_{name}"}, "geometry": {"default": f"geometry.qol_{name}"},
        "animations": {k: f"animation.qol_{name}.{k}" for k in kinds}, "scripts": {"animate": animate, "scale": str(scale)},
        "render_controllers": [f"controller.render.qol_{name}"], "spawn_egg": {"base_color": egg[0], "overlay_color": egg[1]}}}}

def render(name):
    gull = name == "seagull"
    air = "!query.is_on_ground || query.property('qol:swoop')" if gull else "!query.is_on_ground && !query.property('qol:waiting')"
    vis = [{"*": True}]
    for bone, rule in (("wingR", air), ("wingL", air), ("tipR", air), ("tipL", air), ("foldR", f"!({air})"), ("foldL", f"!({air})")): vis.append({bone: rule})
    if not gull:
        for bone, rule in (("legR", "!query.property('qol:waiting')"), ("legL", "!query.property('qol:waiting')"), ("sack_empty", "!query.property('qol:full')"), ("sack_full", "query.property('qol:full')")): vis.append({bone: rule})
    return {"format_version": "1.10.0", "render_controllers": {f"controller.render.qol_{name}": {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"], "part_visibility": vis}}}

def flying(speed):   # the hover set copied from the devil's horse (Mojang's bee sample)
    return {"minecraft:movement": {"value": speed}, "minecraft:movement.hover": {}, "minecraft:can_fly": {}, "minecraft:flying_speed": {"value": 0.2},
            "minecraft:navigation.hover": {"can_path_over_water": True, "can_sink": False, "can_pass_doors": False, "can_path_from_air": True, "avoid_water": False, "avoid_damage_blocks": True, "avoid_sun": False},
            "minecraft:behavior.random_hover": {"priority": 6, "xz_dist": 10, "y_dist": 4, "y_offset": 0, "interval": 1, "hover_height": [1.5, 4]}}

def behaviour(name, health, box, cargo):
    c = {"minecraft:type_family": {"family": ["qol_bird", f"qol_{name}", "mob"]}, "minecraft:health": {"value": health, "max": health},
         "minecraft:collision_box": {"width": box[0], "height": box[1]}, "minecraft:nameable": {},
         "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True, "breathes_water": False},
         "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True},
         "minecraft:damage_sensor": {"triggers": {"cause": "fall", "deals_damage": False}}, "minecraft:jump.static": {},
         "minecraft:conditional_bandwidth_optimization": {}, "minecraft:loot": {"table": "loot_tables/entities/empty.json"},
         "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 8, "probability": 0.02}}
    props = {"qol:swoop": {"type": "bool", "default": False, "client_sync": True}} if not cargo else {
        "qol:waiting": {"type": "bool", "default": False, "client_sync": True}, "qol:full": {"type": "bool", "default": False, "client_sync": True}}
    add = lambda *g: {"component_groups": list(g)}
    groups = {"qol:flying": flying(0.25)}
    events = {"minecraft:entity_spawned": {"add": add("qol:flying")}}
    if cargo:
        groups["qol:wild"] = {"minecraft:tameable": {"probability": 0.5, "tame_items": FISH, "tame_event": {"event": "qol:tamed", "target": "self"}},
                              "minecraft:behavior.tempt": {"priority": 4, "speed_multiplier": 1.0, "items": FISH, "can_tempt_vertically": True}}
        groups["qol:tamed"] = {"minecraft:is_tamed": {}, "minecraft:persistent": {}, "minecraft:leashable": {},
                               "minecraft:inventory": {"container_type": "minecart_chest", "inventory_size": 27, "private": False, "restrict_to_owner": True, "can_be_siphoned_from": False}}
        groups["qol:follow"] = {"minecraft:behavior.follow_owner": {"priority": 3, "speed_multiplier": 1.3, "start_distance": 6, "stop_distance": 3, "can_teleport": True}}
        groups["qol:waiting"] = {"minecraft:movement": {"value": 0}, "minecraft:movement.basic": {}, "minecraft:navigation.walk": {"can_path_over_water": False, "avoid_damage_blocks": True}}
        events["minecraft:entity_spawned"] = {"add": add("qol:wild", "qol:flying")}
        events["qol:tamed"] = {"remove": add("qol:wild"), "add": add("qol:tamed", "qol:follow")}
        events["qol:wait"] = {"remove": add("qol:flying", "qol:follow"), "add": add("qol:waiting"), "set_property": {"qol:waiting": True}}
        events["qol:follow"] = {"remove": add("qol:waiting"), "add": add("qol:flying", "qol:follow"), "set_property": {"qol:waiting": False}}
    if not cargo:   # the beak can hold one item; it never drops it by itself (scripts/birds.js drops it if the gull is killed)
        c["minecraft:equipment"] = {"table": "loot_tables/entities/empty.json", "slot_drop_chance": [{"slot": "slot.weapon.mainhand", "drop_chance": 0.0}]}
    return {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": f"qol:{name}", "is_spawnable": True, "is_summonable": True, "is_experimental": False, "properties": props},
            "components": c, "component_groups": groups, "events": events}}

def main():
    names = {}
    for name, (model, anims, health, box, scale, cargo, egg, title) in BIRDS.items():
        m = model(); m.name = name; a = anims()
        s = m.spec({}, 1.0, dict(health=health, damage=0 if cargo else 1, speed=0.25, move="walk"))
        s["files"]["animation"] = {"format_version": "1.8.0", "animations": pack_anims(name, a)}
        if not cargo:   # held items show on a bone called rightItem under rightArm: put them at the tip of the beak, like a fox
            s["files"]["geometry"]["minecraft:geometry"][0]["bones"] += [{"name": "rightArm", "parent": "bill", "pivot": [0, 10.6, -10]}, {"name": "rightItem", "parent": "rightArm", "pivot": [0, 10.2, -10.5]}]
        s["files"]["client_entity"] = client(name, scale, egg, cargo)
        wj(os.path.join(H, "mobspecs", f"{name}.mobspec.json"), s)
        wj(os.path.join(RP, "models", "entity", f"{name}.geo.json"), s["files"]["geometry"])
        wj(os.path.join(RP, "animations", f"{name}.animation.json"), s["files"]["animation"])
        wj(os.path.join(RP, "entity", f"{name}.entity.json"), s["files"]["client_entity"])
        wj(os.path.join(RP, "render_controllers", f"qol_{name}.json"), render(name))
        os.makedirs(os.path.join(RP, "textures", "entity"), exist_ok=True)
        open(os.path.join(RP, "textures", "entity", f"qol_{name}.png"), "wb").write(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))
        wj(os.path.join(H, "entities", f"{name}.json"), behaviour(name, health, box, cargo))
        names[f"entity.qol:{name}.name"] = title; names[f"item.spawn_egg.entity.qol:{name}.name"] = f"{title} Spawn Egg"
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")
    print("birds made")
if __name__ == "__main__": main()
