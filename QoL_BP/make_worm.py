#!/usr/bin/env python3
"""T57: THE POOP WORM. The small worm of Nyarlathotep ("the turd", the seventh species of tools/nyarlathotep/living/worms.py: dung, and corn for teeth; his word, 2026-12-31: not the plain worm) comes out of a turd. Model, both skins and moves are copied from there; `sink` is its `burst` played backwards.
What it does: scripts/worm.js.   python3 make_worm.py"""
import json, os, shutil
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); RP = R + "/QoL_RP"; SRC = R + "/tools/nyarlathotep/living/models/game"
def wj(p, d, **k): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), **k)
rj = lambda p: json.load(open(p))
SCALE = .6; ACTS = ["crawl", "burst", "spring", "feast", "home", "sink", "wither"]          # the number is qol:act, the same as in worm.js
s = f"{SRC}/worm_turd/nyarlathotep_worm_turd"; g = rj(s + ".geo.json"); g["minecraft:geometry"][0]["description"].update(identifier="geometry.qol_poop_worm", visible_bounds_width=6, visible_bounds_height=6); wj(f"{RP}/models/entity/qol_poop_worm.geo.json", g, separators=(",", ":")); [shutil.copy(f"{s}{a}.png", f"{RP}/textures/entity/qol_poop_worm{a}.png") for a in ("", "_full")]
A = {k.split(".")[-1]: v for k, v in rj(s + ".animation.json")["animations"].items()}; FATS = ["fat1", "fat2", "fat3"]          # only the scale of f0..f6, played over whatever it does: a bite, a size
def back(v):
    """the same clip from its end to its beginning"""
    T = v["animation_length"]; turn = lambda ch: {f"{T - float(t):.4f}": (dict(w, pre=w.get("post", w.get("pre")), post=w.get("pre", w.get("post"))) if isinstance(w, dict) else w) for t, w in sorted(ch.items(), key=lambda q: -float(q[0]))} if isinstance(ch, dict) else ch
    return {**v, "bones": {b: {c: turn(ch) for c, ch in q.items()} for b, q in v["bones"].items()}}
A["sink"] = back(A["burst"]); A["crawl"]["anim_time_update"] = "q.anim_time + q.delta_time * 2.8"          # in the game it goes 1.6 blocks a second: the clip keeps step
wj(f"{RP}/animations/qol_poop_worm.animation.json", {"format_version": "1.8.0", "animations": {f"animation.qol_poop_worm.{k}": A[k] for k in ACTS + FATS}}, separators=(",", ":"))
go = lambda me: [{f"a{j}": f"q.property('qol:act') == {j}"} for j in range(len(ACTS)) if j != me]
wj(f"{RP}/animation_controllers/qol_poop_worm.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": {"controller.animation.qol_poop_worm.act": {"initial_state": "a0", "states": {f"a{i}": {"animations": [n], "transitions": go(i), "blend_transition": .12} for i, n in enumerate(ACTS)}}}}, indent=1)
wj(f"{RP}/entity/poop_worm.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:poop_worm", "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/entity/qol_poop_worm", "full": "textures/entity/qol_poop_worm_full"}, "geometry": {"default": "geometry.qol_poop_worm"},
    "animations": {**{k: f"animation.qol_poop_worm.{k}" for k in ACTS + FATS}, "act": "controller.animation.qol_poop_worm.act"}, "scripts": {"scale": str(SCALE), "animate": ["act"] + [{f"fat{n}": f"q.property('qol:fat') == {n}"} for n in (1, 2, 3)]}, "render_controllers": ["controller.render.qol_poop_worm"]}}}, indent=1)
wj(f"{RP}/render_controllers/qol_poop_worm.json", {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_poop_worm": {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["q.property('qol:fat') == 3 ? Texture.full : Texture.default"]}}}, indent=1)
wj(f"{H}/entities/poop_worm.json", {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": "qol:poop_worm", "is_spawnable": False, "is_summonable": True, "is_experimental": False, "properties": {"qol:act": {"type": "int", "range": [0, len(ACTS) - 1], "default": 1, "client_sync": True}, "qol:fat": {"type": "int", "range": [0, 3], "default": 0, "client_sync": True}}},
    "components": {"minecraft:type_family": {"family": ["qol_poop_worm", "monster"]}, "minecraft:health": {"value": 12, "max": 12}, "minecraft:collision_box": {"width": .7, "height": .5}, "minecraft:movement": {"value": 0}, "minecraft:knockback_resistance": {"value": .6}, "minecraft:nameable": {}, "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": True},
        "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True, "breathes_solids": True}, "minecraft:damage_sensor": {"triggers": [{"cause": "suffocation", "deals_damage": "no"}, {"cause": "fall", "deals_damage": "no"}]}, "minecraft:loot": {"table": "loot_tables/entities/poop_worm.json"}, "minecraft:conditional_bandwidth_optimization": {}}}}, indent=1)
wj(f"{H}/loot_tables/entities/poop_worm.json", {"pools": [{"rolls": 1, "entries": [{"type": "item", "name": "qol:poop", "weight": 1, "functions": [{"function": "set_count", "count": {"min": 2, "max": 4}}]}]}]}, indent=1)
p = RP + "/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if l.strip() and not l.startswith("entity.qol:poop_worm.")]; open(p, "w").write("\n".join(L + ["entity.qol:poop_worm.name=Poop Worm of Nyarlathotep"]) + "\n")
import subprocess, sys; subprocess.run([sys.executable, R + "/tools/trim_sheets.py"], check=True)          # the drawing is 256 x 256, painted in 208 rows
print("worm made")
