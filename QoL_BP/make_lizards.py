#!/usr/bin/env python3
"""2.24.0 LIZARDS (docs/LIZARDS.md), from design/lizard.py: KOMODO DRAGON = look A without the frill (poison bite), SPITTER = look B (frill, poison spit).
Joint angles and the folded frill are the geometry's own bone rotations; the animations only add movement. Run from QoL_BP: python3 make_lizards.py (also draws images/lizards.gif)."""
import base64, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import lizard as Z
from pose import flip
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)

FOLD = 68
def build(name):
    if name == "komodo":
        look = dict(Z.LOOKS["a"]); m, rest = Z.build("a", look, frill=False, name=name)
    else:
        look = Z.LOOKS["b"]; m, rest = Z.build("b", name=name)
    raw = Z.anims("a" if name == "komodo" else "b", m, {}, look)        # movement only (no rest angles), already in game convention
    a = {k.split(".")[-1]: v for k, v in raw.items()}
    slats = [b["name"] for b in m.bones if b["name"].startswith("slat")]
    for s in slats:   # shut is the resting shape
        x, y, z = rest[s]; rest[s] = (x - FOLD, y, z); a["idle"]["bones"].pop(s, None); a["move"]["bones"].pop(s, None)
    tilt = -look["up"]
    T = 1.2
    angry = {s: {"rotation": Z.keys(T, lambda p: (FOLD + 3 * Z.S_(p * 4), 0, 0))} for s in slats}
    angry.update({"jaw": {"rotation": Z.keys(T, lambda p: (30 + 6 * Z.S_(p), 0, 0))}, "head": {"rotation": Z.keys(T, lambda p: (6, -5 * Z.S_(2 * p), 0))}, "torso": {"rotation": [-7, 0, 0]}})
    anims = {f"animation.qol_{name}.{k}": v for k, v in (("idle", a["idle"]), ("move", a["move"]), ("angry", {"loop": True, "animation_length": T, "bones": angry}))}
    geo = m.geometry()
    for b in geo["minecraft:geometry"][0]["bones"]:
        if b["name"] in rest and any(rest[b["name"]]): b["rotation"] = flip(list(rest[b["name"]]))
    return m, geo, anims

# name: title, health, render scale, box, speed, egg, biomes
LIZARDS = {"komodo": ("Komodo Dragon", 60, 1.0, (1.3, 1.0), 0.25, ("#6c6442", "#3e3824")), "spitter": ("Spitter", 30, 0.85, (1.0, 1.3), 0.28, ("#b27e46", "#e87a22"))}

def client(name, scale, egg):
    return {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{name}", "materials": {"default": "entity_alphatest"},
        "textures": {"default": f"textures/entity/qol_{name}"}, "geometry": {"default": f"geometry.qol_{name}"},
        "animations": {k: f"animation.qol_{name}.{k}" for k in ("idle", "move", "angry")},
        "scripts": {"animate": [{"idle": "query.modified_move_speed <= 0.01"}, {"move": "query.modified_move_speed > 0.01"}, {"angry": "query.has_target"}], "scale": str(scale)},
        "render_controllers": ["controller.render.default"], "spawn_egg": {"base_color": egg[0], "overlay_color": egg[1]}}}}

def behaviour(name, health, box, speed):
    c = {"minecraft:type_family": {"family": ["qol_lizard", f"qol_{name}", "monster"]}, "minecraft:health": {"value": health, "max": health},
         "minecraft:collision_box": {"width": box[0], "height": box[1]}, "minecraft:movement": {"value": speed}, "minecraft:nameable": {},
         "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True, "breathes_water": False},
         "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True}, "minecraft:jump.static": {}, "minecraft:movement.basic": {},
         "minecraft:navigation.walk": {"can_path_over_water": False, "avoid_damage_blocks": True}, "minecraft:conditional_bandwidth_optimization": {},
         "minecraft:despawn": {"despawn_from_distance": {}}, "minecraft:loot": {"table": "loot_tables/entities/empty.json"},
         "minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.hurt_by_target": {"priority": 1},
         "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "within_radius": 16, "reselect_targets": True,
             "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 16}]},
         "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.6}, "minecraft:behavior.look_at_player": {"priority": 7, "look_distance": 10, "probability": 0.02},
         "minecraft:behavior.random_look_around": {"priority": 8}}
    if name == "komodo":   # a bite that poisons, like a cave spider's
        c.update({"minecraft:attack": {"damage": 5, "effect_name": "poison", "effect_duration": 10}, "minecraft:knockback_resistance": {"value": 0.6},
                  "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.2, "track_target": True}})
    else:                  # keeps its distance and spits
        c.update({"minecraft:shooter": {"def": "qol:poison_spit"},
                  "minecraft:behavior.ranged_attack": {"priority": 3, "speed_multiplier": 1.0, "attack_interval_min": 2.0, "attack_interval_max": 3.0, "attack_radius": 12}})
    return {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": f"qol:{name}", "is_spawnable": True, "is_summonable": True, "is_experimental": False}, "components": c}}

def spit():
    wj(os.path.join(H, "entities", "poison_spit.json"), {"format_version": "1.21.0", "minecraft:entity": {
        "description": {"identifier": "qol:poison_spit", "is_spawnable": False, "is_summonable": True, "is_experimental": False},
        "component_groups": {"qol:despawn": {"minecraft:instant_despawn": {}}},
        "components": {"minecraft:type_family": {"family": ["qol_spit"]}, "minecraft:collision_box": {"width": 0.25, "height": 0.25}, "minecraft:physics": {},
            "minecraft:projectile": {"on_hit": {"impact_damage": {"damage": 2, "knockback": False, "destroy_on_hit": True},
                    "mob_effect": {"effect": "poison", "durationeasy": 5, "durationnormal": 6, "durationhard": 8, "amplifier": 0}, "remove_on_hit": {}},
                "power": 1.3, "gravity": 0.03, "uncertainty_base": 4.0, "uncertainty_multiplier": 1.0, "anchor": 1, "offset": [0, -0.1, 0], "hit_sound": "mob.slime.small"},
            "minecraft:timer": {"looping": False, "time": 3.0, "time_down_event": {"event": "qol:despawn"}}},
        "events": {"qol:despawn": {"add": {"component_groups": ["qol:despawn"]}}}}})
    uv = {f: {"uv": [0, 0], "uv_size": [4, 4]} for f in ("north", "south", "east", "west", "up", "down")}
    wj(os.path.join(RP, "models", "entity", "poison_spit.geo.json"), {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_poison_spit", "texture_width": 16, "texture_height": 16,
        "visible_bounds_width": 1, "visible_bounds_height": 1, "visible_bounds_offset": [0, 0, 0]}, "bones": [{"name": "blob", "pivot": [0, 2, 0], "cubes": [{"origin": [-2, 0, -2], "size": [4, 4, 4], "uv": uv}, {"origin": [-1, 1, 2], "size": [2, 2, 3], "uv": uv}]}]}]})
    im = Image.new("RGBA", (16, 16), (110, 190, 40, 255)); im.putpixel((1, 1), (210, 250, 110, 255)); im.putpixel((2, 2), (60, 120, 24, 255)); im.save(os.path.join(RP, "textures", "entity", "qol_poison_spit.png"))
    wj(os.path.join(RP, "entity", "poison_spit.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:poison_spit", "materials": {"default": "entity_alphatest"},
        "textures": {"default": "textures/entity/qol_poison_spit"}, "geometry": {"default": "geometry.qol_poison_spit"}, "render_controllers": ["controller.render.default"]}}})

class Posed(Z.Lizard):
    """draws exactly what the pack says: geometry rotation + every listed animation added up"""
    def __init__(self, path, anims):
        super().__init__(path); b = self.bones
        self.sets = {}
        for label, names in (("idle", ("idle",)), ("move", ("move",)), ("angry", ("idle", "angry"))):
            bones = {}; length = max(anims[n]["animation_length"] for n in names)
            for bn in b:
                rot, pos = [], []
                for n in names:
                    tr = anims[n]["bones"].get(bn, {}); rot.append((tr.get("rotation"), anims[n]["animation_length"])); pos.append((tr.get("position"), anims[n]["animation_length"]))
                rest = b[bn].get("rotation", [0, 0, 0])
                ts = [length * i / 48 for i in range(49)]
                bones[bn] = {"rotation": {f"{t:.3f}": list(np.array(rest, float) + sum(Z.at(r, t, ln) for r, ln in rot)) for t in ts},
                             "position": {f"{t:.3f}": list(sum(Z.at(p, t, ln) for p, ln in pos)) for t in ts}}
            self.sets[label] = {"animation_length": length, "bones": bones}
        self.anims = self.sets

def main():
    names = {}; posed = {}
    for name, (title, health, scale, box, speed, egg) in LIZARDS.items():
        m, geo, anims = build(name)
        s = m.spec({}, 1.0, dict(health=health, damage=5 if name == "komodo" else 2, speed=speed, move="walk"))
        s["files"].update({"geometry": geo, "animation": {"format_version": "1.8.0", "animations": anims}, "client_entity": client(name, scale, egg)})
        p = os.path.join(H, "mobspecs", f"{name}.mobspec.json"); json.dump(s, open(p, "w"))
        wj(os.path.join(RP, "models", "entity", f"{name}.geo.json"), geo); wj(os.path.join(RP, "animations", f"{name}.animation.json"), s["files"]["animation"])
        wj(os.path.join(RP, "entity", f"{name}.entity.json"), s["files"]["client_entity"])
        open(os.path.join(RP, "textures", "entity", f"qol_{name}.png"), "wb").write(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))
        wj(os.path.join(H, "entities", f"{name}.json"), behaviour(name, health, box, speed))
        names[f"entity.qol:{name}.name"] = title; names[f"item.spawn_egg.entity.qol:{name}.name"] = f"{title} Spawn Egg"
        posed[name] = (title, scale, Posed(p, {k.split(".")[-1]: v for k, v in anims.items()}))
    spit()
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")
    # the picture of what is in the pack
    W, Hh = 500, 380; font = ImageFont.load_default(size=18); frames, durs = [], []
    for label, text, dt, n in (("idle", "RESTING", 0.13, 24), ("move", "MOVING", 0.06, 34), ("angry", "ATTACKING", 0.08, 30)):
        for i in range(n):
            im = Image.new("RGB", (W * 2, Hh + 40), (24, 20, 24)); d = ImageDraw.Draw(im)
            for j, (nm, (title, scale, mod)) in enumerate(posed.items()):
                cell = mod.show(label, i * dt, W, Hh, 5.6 * scale, 48); ImageDraw.Draw(cell).text((8, 6), text, fill=(60, 20, 20), font=font)
                im.paste(cell, (j * W, 40)); d.text((j * W + 10, 10), title, fill=(240, 240, 240), font=font)
            frames.append(im); durs.append(int(dt * 1000))
    pal = Image.new("RGB", (W * 2, (Hh + 40) * 3))
    for j, i in enumerate((3, 40, 75)): pal.paste(frames[i], (0, j * (Hh + 40)))
    pal.save("/tmp/lizards_sheet.png"); pal = pal.quantize(colors=200)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(os.path.join(H, "..", "images", "lizards.gif"), save_all=True, append_images=q[1:], duration=durs, loop=0)
    print("lizards made")
if __name__ == "__main__": main()
