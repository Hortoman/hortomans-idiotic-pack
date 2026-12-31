#!/usr/bin/env python3
"""The Gigatitan. Body, coats and clips come from tools/gigatitan (gigatitan_v1.py build <folder>); this puts them in the pack and writes the rest.
Its behaviour is READ from entities/mantis.json, which stays as it is: wild ways, taming, growth and arena are the mantis's, the wings are its own.
Run from QoL_BP: python3 make_gigatitan.py <folder with the built body>"""
import copy, json, os, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(H, "..", "QoL_RP"); N = "gigatitan"; COATS = ["leaf", "lichen"]
load = lambda p: json.load(open(p, encoding="utf-8"))
def dump(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(json.dumps(d, indent=1) + "\n")

def entity():
    d = load(f"{H}/entities/mantis.json"); t = json.dumps(d).replace("qol:mantis_male", "qol:gigatitan").replace('"qol:mantis"', '"qol:gigatitan"').replace("qol_mantis", "qol_gigatitan"); d = json.loads(t); e = d["minecraft:entity"]
    c, g, ev, pr = e["components"], e["component_groups"], e["events"], e["description"]["properties"]
    del pr["qol:sting"]
    for k in ("wings", "call", "watch"): pr["qol:" + k] = {"type": "bool", "default": False, "client_sync": True}
    c["minecraft:collision_box"] = {"width": 1.6, "height": 1.4}; c["minecraft:loot"] = {"table": "loot_tables/entities/qol_nothing.json"}; g["qol:adult"]["minecraft:loot"] = dict(c["minecraft:loot"])
    c["minecraft:health"] = {"value": 56, "max": 56}; g["qol:adult"]["minecraft:health"] = {"value": 56, "max": 56}; g["qol:teen"]["minecraft:health"] = {"value": 31, "max": 31}; g["qol:young"]["minecraft:health"] = {"value": 11, "max": 11}
    # two coats
    del g["qol:v2"]
    def two(o):
        if isinstance(o, dict):
            if "randomize" in o: o["randomize"] = [r for r in o["randomize"] if r.get("add", {}).get("component_groups") != ["qol:v2"]]
            for v in o.values(): two(v)
        elif isinstance(o, list): [two(v) for v in o]
    two(ev)
    # on foot the rider steers it as any mount; with the wings open the server moves it, so nothing else may
    T = g["qol:tamed"]; T["minecraft:rideable"]["seats"][0]["position"] = [0, 1.3, 0.2]
    g["qol:foot"] = {"minecraft:physics": {}, **{k: T.pop(k) for k in ("minecraft:input_ground_controlled", "minecraft:can_power_jump", "minecraft:horse.jump_strength")}}
    g["qol:air"] = {"minecraft:physics": {"has_gravity": False}}
    def foot(o):
        if isinstance(o, dict):
            a = o.get("add", {}).get("component_groups")
            if a and "qol:tamed" in a: a.append("qol:foot")
            for v in o.values(): foot(v)
        elif isinstance(o, list): [foot(v) for v in o]
    foot(ev)
    ev["qol:open"] = {"sequence": [{"remove": {"component_groups": ["qol:foot"]}}, {"add": {"component_groups": ["qol:air"]}, "set_property": {"qol:wings": True}}]}
    ev["qol:shut"] = {"sequence": [{"remove": {"component_groups": ["qol:air"]}}, {"add": {"component_groups": ["qol:foot"]}, "set_property": {"qol:wings": False}}]}
    # the client sees when it stands and stares
    for k in ("roam", "watch", "pounce", "calm", "tamed"): ev["qol:" + k]["sequence"].append({"set_property": {"qol:watch": k == "watch"}})
    dump(f"{H}/entities/{N}.json", d)

def client(src):
    A = lambda n: f"animation.qol_{N}.{n}"; clips = [k.split(".")[-1] for k in load(f"{src}/gigatitan.animation.json")["animations"]]
    MOVING = "query.modified_move_speed > 0.05"
    dump(f"{RP}/entity/{N}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{N}", "materials": {"default": "entity_alphatest", "solid": "entity"},
        "textures": {c: f"textures/entity/qol_{N}_{c}" for c in COATS}, "geometry": {"default": f"geometry.qol_{N}"},
        "animations": {**{k: A(k) for k in clips}, "move": f"controller.animation.qol_{N}.move", "act": f"controller.animation.qol_{N}.act"},
        "scripts": {"pre_animation": ["variable.step = query.modified_distance_moved;", "variable.cam = math.min_angle(query.rotation_to_camera(1) - query.body_y_rotation);"], "animate": ["move", "act", "eyes"]},
        "render_controllers": [f"controller.render.qol_{N}"], "spawn_egg": {"base_color": "#6b5130", "overlay_color": "#3b8fd0"}}}})
    air, wings = "!query.is_on_ground", "query.property('qol:wings')"
    dump(f"{RP}/animation_controllers/{N}.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": {
        f"controller.animation.qol_{N}.move": {"initial_state": "ground", "states": {
            "ground": {"animations": [{"walk": MOVING}, {"turn": f"!({MOVING}) && math.abs(query.yaw_speed) > 25.0"}, {"watch": f"!({MOVING}) && query.property('qol:watch')"}, {"stand": f"!({MOVING}) && math.abs(query.yaw_speed) <= 25.0 && !query.property('qol:watch')"}],
                       "transitions": [{"open": wings}, {"hop": f"{air} && !query.is_in_water"}], "blend_transition": .12},
            "hop": {"animations": ["hop"], "transitions": [{"open": wings}, {"ground": "query.is_on_ground || query.is_in_water"}], "blend_transition": .1},
            "open": {"animations": ["open"], "transitions": [{"land": f"!{wings}"}, {"glide": "query.all_animations_finished"}], "blend_transition": .1},
            "glide": {"animations": ["glide", "bank"], "transitions": [{"land": f"!{wings}"}], "blend_transition": .1},
            "land": {"animations": ["land"], "transitions": [{"open": wings}, {"ground": "query.all_animations_finished"}], "blend_transition": .15}}},
        f"controller.animation.qol_{N}.act": {"initial_state": "rest", "states": {
            "rest": {"transitions": [{"strike": "query.property('qol:strike') || variable.attack_time > 0.0"}, {"call": "query.property('qol:call')"}], "blend_transition": .08},
            "strike": {"animations": ["strike"], "transitions": [{"rest": "query.all_animations_finished"}], "blend_transition": .1},
            "call": {"animations": ["call"], "transitions": [{"rest": "query.all_animations_finished"}], "blend_transition": .1}}}}})
    # only the wings have a cut edge: everything else is drawn with the material that has no holes
    dump(f"{RP}/render_controllers/qol_{N}.render_controllers.json", {"format_version": "1.8.0", "render_controllers": {f"controller.render.qol_{N}": {"arrays": {"textures": {"Array.skins": [f"Texture.{c}" for c in COATS]}}, "geometry": "Geometry.default",
        "materials": [{"*": "Material.solid"}, {"wing*": "Material.default"}, {"tip*": "Material.default"}, {"hind*": "Material.default"}], "textures": ["Array.skins[query.variant]"]}}})
    g = load(f"{src}/gigatitan.geo.json"); g["minecraft:geometry"][0]["description"]["identifier"] = f"geometry.qol_{N}"
    open(f"{RP}/models/entity/{N}.geo.json", "w").write(json.dumps(g, separators=(",", ":")) + "\n"); open(f"{RP}/animations/{N}.animation.json", "w").write(json.dumps(load(f"{src}/gigatitan.animation.json"), separators=(",", ":")) + "\n")
    for c in COATS: shutil.copy(f"{src}/qol_gigatitan_{c}.png", f"{RP}/textures/entity/qol_{N}_{c}.png")

def words():
    p = f"{RP}/texts/en_US.lang"; names = {f"entity.qol:{N}.name": "Gigatitan", f"item.spawn_egg.entity.qol:{N}.name": "Gigatitan Spawn Egg"}; L = [l for l in open(p, encoding="utf-8").read().split("\n") if l.split("=")[0] not in names]
    i = next(i for i, l in enumerate(L) if l.startswith("item.qol:mantis_head=")); open(p, "w", encoding="utf-8").write("\n".join(L[:i] + [f"{k}={v}" for k, v in names.items()] + L[i:]))

if __name__ == "__main__": entity(); client(sys.argv[1]); words(); print("written")
