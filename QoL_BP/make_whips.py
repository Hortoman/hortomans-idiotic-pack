#!/usr/bin/env python3
"""2.29.0 WHIP SPIDER (amblypygid) and WHIP SCORPION (uropygid), docs/ARTHROPODS.md: the A bodies from design/arthropods3.py, each ONE body in three
colours, random like vanilla variants. Run from QoL_BP: python3 make_whips.py"""
if __name__ == "__main__": __import__("guard").old(__file__)
import base64, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import arthropods3 as D
import arthropods2 as R
from PIL import Image, ImageDraw
def whole(clip):
    """a tail that takes two steps to come back: the clip lasts as long as it does, and the legs go round again. Cut at one step, the tail jumped"""
    L = clip["animation_length"]; ends = [max(map(float, ch)) for chs in clip["bones"].values() for ch in chs.values() if isinstance(ch, dict)]; n = round(max(ends) / L)
    if n < 2: return clip
    again = lambda ch: ch if not isinstance(ch, dict) or max(map(float, ch)) > L + 1e-3 else {f"{float(t) + i * L:.3f}": v for i in range(n) for t, v in ch.items() if i == 0 or float(t) > 0}
    return dict(clip, animation_length=round(n * L, 3), bones={b: {k: again(ch) for k, ch in chs.items()} for b, chs in clip["bones"].items()})
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)

# colours of the three design options, poured over the A body
COLOURS = {"amblypygid": [("umber", D.AMB["a"]), ("night", D.AMB["b"]), ("sand", D.AMB["c"])],
           "uropygid": [("black", D.URO["a"]), ("rust", D.URO["b"]), ("moss", D.URO["c"])]}
SPEC = {
 "amblypygid": dict(name="Whip Spider", design=D.amblypygid, shape=D.AMB["a"], keys=("body", "joint", "palp", "band"), ability=(), hp=36, damage=4, speed=0.3,
                    box=(1.4, 1.0), seat=0.95, armour=None, egg=("#4e3624", "#96462a")),
 "uropygid": dict(name="Whip Scorpion", design=D.uropygid, shape=D.URO["a"], keys=("body", "plate", "joint", "palp"), ability=("ring1",), hp=60, damage=9, speed=0.22,
                  box=(1.6, 1.1), seat=1.25, armour=0.75, egg=("#241c1e", "#80241e")),
}
def variants(mob):
    """[(colour name, mobspec)] -- the last one built is the A colours, so design/arthropods/<mob>_a keeps what the design shows"""
    S = SPEC[mob]; out = []
    for nm, col in reversed(COLOURS[mob]):
        L = dict(S["shape"], **{k: col[k] for k in S["keys"]})
        out.append((nm, json.load(open(S["design"]("a", L)))))
    return out[::-1]

def resources(mob):
    S = SPEC[mob]; geos, anims, names = [], None, []
    for nm, s in variants(mob):
        geo = s["files"]["geometry"]; d = geo["minecraft:geometry"][0]["description"]
        d.update(identifier=f"geometry.qol_{mob}", visible_bounds_width=9, visible_bounds_height=5, visible_bounds_offset=[0, 2, 0])
        g = geo["minecraft:geometry"][0]; g["bones"] = [b for b in g["bones"] if b["name"] != "spray"]   # the design's glob: particles do it now
        a_ = s["files"]["animation"]["animations"]
        for v in a_.values(): v["bones"].pop("spray", None)
        geos.append(geo); names.append(nm); wj(os.path.join(H, "mobspecs", f"{mob}_{nm}.mobspec.json"), s)
        open(os.path.join(RP, "textures", "entity", f"qol_{mob}_{nm}.png"), "wb").write(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))
        if anims is None:
            a = {n.split(".")[-1]: v for n, v in s["files"]["animation"]["animations"].items()}
            own = S["ability"]; arms = {b: v for b, v in a["attack"]["bones"].items() if b not in own}
            anims = {f"animation.qol_{mob}.walk": whole(a["walk"]), f"animation.qol_{mob}.attack": dict(a["attack"], bones=arms)}
            if own: anims[f"animation.qol_{mob}.spray"] = dict(a["attack"], animation_length=0.8, bones={b: {ch: {f"{float(t) * 0.8 / a['attack']['animation_length']:.3f}": v for t, v in k.items()}
                                                                                            for ch, k in a["attack"]["bones"][b].items()} for b in own})
    assert all(g == geos[0] for g in geos), "the three colours must share one model: " + mob
    wj(os.path.join(RP, "models", "entity", f"{mob}.geo.json"), geos[0])
    wj(os.path.join(RP, "animations", f"{mob}.animation.json"), {"format_version": "1.8.0", "animations": anims})
    wj(os.path.join(RP, "render_controllers", f"qol_{mob}.render_controllers.json"), {"format_version": "1.8.0", "render_controllers": {f"controller.render.qol_{mob}": {
        "arrays": {"textures": {"Array.skins": [f"Texture.{k}" for k in names]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.skins[query.variant]"]}}})
    anim = {n: f"animation.qol_{mob}.{n}" for n in ("walk", "attack", "spray") if f"animation.qol_{mob}.{n}" in anims}
    animate = [{"walk": "query.modified_move_speed > 0.01"}, {"attack": "query.property('qol:strike') || variable.attack_time > 0.0"}]
    if "spray" in anim: animate.append({"spray": "query.property('qol:sting')"})
    wj(os.path.join(RP, "entity", f"{mob}.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {
        "identifier": f"qol:{mob}", "materials": {"default": "entity_alphatest"}, "textures": {k: f"textures/entity/qol_{mob}_{k}" for k in names},
        "geometry": {"default": f"geometry.qol_{mob}"}, "animations": anim, "scripts": {"animate": animate},
        "render_controllers": [f"controller.render.qol_{mob}"], "spawn_egg": {"base_color": S["egg"][0], "overlay_color": S["egg"][1]}}}})

def behaviour(mob):
    S = SPEC[mob]; climbs = mob == "amblypygid"
    family = lambda *f: {"family": [f"qol_{mob}", "qol_mount", "arthropod", *f]}
    hunt = {"minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "within_radius": 14, "reselect_targets": True,
            "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 14}]}}
    components = {
        "minecraft:health": {"value": S["hp"], "max": S["hp"]}, "minecraft:collision_box": {"width": S["box"][0], "height": S["box"][1]}, "minecraft:movement": {"value": S["speed"]},
        "minecraft:nameable": {}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True, "breathes_water": False},
        "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": True}, "minecraft:jump.static": {}, "minecraft:movement.basic": {"max_turn": 90},
        "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 0.5625},
        "minecraft:conditional_bandwidth_optimization": {}, "minecraft:loot": {"table": "loot_tables/entities/empty.json"}, "minecraft:attack": {"damage": S["damage"]},
        "minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.25, "track_target": True, "cooldown_time": 1.5},
        "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 10, "probability": 0.02}, "minecraft:behavior.random_look_around": {"priority": 9}}
    if climbs:   # walks up walls like a spider (wild); ridden climbing is scripts/mounts.js. No fall damage.
        components.update({"minecraft:navigation.climb": {"can_path_over_water": False, "avoid_damage_blocks": True}, "minecraft:can_climb": {},
                           "minecraft:damage_sensor": {"triggers": {"cause": "fall", "deals_damage": False}}})
    else:
        components.update({"minecraft:navigation.walk": {"can_path_over_water": False, "avoid_damage_blocks": True}, "minecraft:knockback_resistance": {"value": 0.6},
                           "minecraft:damage_sensor": {"triggers": {"cause": "entity_attack", "damage_multiplier": S["armour"]}}})
    groups = {
        "qol:wild": {"minecraft:type_family": family("monster"), "minecraft:despawn": {"despawn_from_distance": {}},
                     "minecraft:tameable": {"probability": 1.0, "tame_items": []},                  # tamed by script (mounts.js)
                     "minecraft:behavior.hurt_by_target": {"priority": 1}, "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.7}},
        "qol:hunt": hunt,
        "qol:tamed": {"minecraft:type_family": family("mob"), "minecraft:is_tamed": {}, "minecraft:persistent": {},
                      "minecraft:rideable": {"seat_count": 1, "crouching_skip_interact": True, "family_types": ["player"], "interact_text": "action.interact.ride.horse",
                                             "seats": [{"position": [0, S["seat"], 0.15]}]},
                      "minecraft:input_ground_controlled": {}, "minecraft:behavior.player_ride_tamed": {}},
        "qol:follow": {"minecraft:movement": {"value": S["speed"]}, "minecraft:behavior.follow_owner": {"priority": 4, "speed_multiplier": 1.2, "start_distance": 8, "stop_distance": 3, "can_teleport": True},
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
    wj(os.path.join(H, "entities", f"{mob}.json"), {"format_version": "1.21.0", "minecraft:entity": {"description": {
        "identifier": f"qol:{mob}", "is_spawnable": True, "is_summonable": True, "is_experimental": False,
        "properties": {"qol:strike": flag, "qol:sting": flag, "qol:waiting": flag}},
        "components": components, "component_groups": groups, "events": events}})

def venom():   # the poison spray: purple-green potion droplets
    sp = Image.new("RGBA", (8, 8), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
    d.ellipse([0, 0, 7, 7], fill=(78, 110, 30, 255)); d.ellipse([1, 1, 5, 5], fill=(135, 163, 99, 255)); d.rectangle([2, 2, 3, 3], fill=(208, 236, 160, 255))
    sp.save(os.path.join(RP, "textures", "particle", "qol_venom.png"))
    p = json.load(open(os.path.join(RP, "particles", "qol_spit.json"))); e = p["particle_effect"]
    e["description"] = {"identifier": "qol:venom", "basic_render_parameters": {"material": "particles_alpha", "texture": "textures/particle/qol_venom"}}
    e["components"]["minecraft:emitter_rate_instant"]["num_particles"] = 8; e["components"]["minecraft:emitter_shape_sphere"]["radius"] = 0.25
    wj(os.path.join(RP, "particles", "qol_venom.json"), p)

def lang():
    names = {}
    for mob, S in SPEC.items(): names[f"entity.qol:{mob}.name"] = S["name"]; names[f"item.spawn_egg.entity.qol:{mob}.name"] = S["name"] + " Spawn Egg"
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

def picture():
    img = os.path.join(os.path.dirname(H), "images")
    for mob in SPEC:
        ms = [R.V(os.path.join(H, "mobspecs", f"{mob}_{nm}.mobspec.json")) for nm, _ in COLOURS[mob]]
        R.sheet(ms, [f"{SPEC[mob]['name']}: {nm}" for nm, _ in COLOURS[mob]], os.path.join(img, f"{mob}s.gif"), ("body0", "jaw", "upper", "forearm", "barbs", "hand", "fixed", "mov"),
                "grabbing" if mob == "amblypygid" else "grabbing + spraying", (-62, -10), still=30, yaw=48, cview=(34, 30))

if __name__ == "__main__":
    for mob in SPEC: resources(mob); behaviour(mob)
    venom(); lang(); picture(); print("whips made")
