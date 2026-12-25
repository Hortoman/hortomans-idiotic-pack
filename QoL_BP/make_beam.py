#!/usr/bin/env python3
"""2.19.0: qol:beam, the straight line of a hitscan laser. Direction and length are entity properties set by scripts/lasers.js. Run: python3 make_beam.py"""
import json, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
C = {"red": (255, 40, 40), "green": (60, 230, 80), "blue": (60, 140, 255)}
def prop(lo, hi, d=0.0, kind="float"): return {"type": kind, "range": [lo, hi], "default": d, "client_sync": True}
wj(H + "/entities/beam.json", {"format_version": "1.21.0", "minecraft:entity": {
    "description": {"identifier": "qol:beam", "is_spawnable": False, "is_summonable": True, "is_experimental": False,
        "properties": {"qol:yaw": prop(-180.0, 180.0), "qol:pitch": prop(-90.0, 90.0), "qol:length": prop(0.0, 64.0), "qol:colour": prop(0, 2, 0, "int")}},
    "component_groups": {"qol:despawn": {"minecraft:instant_despawn": {}}},
    "components": {"minecraft:type_family": {"family": ["qol_laser"]}, "minecraft:collision_box": {"width": 0.01, "height": 0.01},
        "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False},
        "minecraft:timer": {"looping": False, "time": 1.0, "time_down_event": {"event": "qol:despawn"}}},
    "events": {"qol:despawn": {"add": {"component_groups": ["qol:despawn"]}}}}})
# one block long, pointing forward (-z); the length scales it
wj(RP + "/models/entity/qol_beam.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{
    "description": {"identifier": "geometry.qol_beam", "texture_width": 4, "texture_height": 4, "visible_bounds_width": 128, "visible_bounds_height": 128, "visible_bounds_offset": [0, 0, 0]},
    "bones": [{"name": "yaw", "pivot": [0, 0, 0]}, {"name": "pitch", "parent": "yaw", "pivot": [0, 0, 0], "cubes": [{"origin": [-0.6, -0.6, -16], "size": [1.2, 1.2, 16],
        "uv": {f: {"uv": [1, 1], "uv_size": [2, 2]} for f in ("north", "south", "east", "west", "up", "down")}}]}]}]})
wj(RP + "/animations/qol_beam.animation.json", {"format_version": "1.8.0", "animations": {"animation.qol_beam.aim": {"loop": True, "bones": {
    "yaw": {"rotation": [0, "q.property('qol:yaw')", 0]},
    "pitch": {"rotation": ["q.property('qol:pitch')", 0, 0], "scale": [1, 1, "q.property('qol:length')"]}}}}})
wj(RP + "/render_controllers/qol_beam.json", {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_beam": {
    "arrays": {"textures": {"Array.c": ["Texture.red", "Texture.green", "Texture.blue"]}},
    "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.c[q.property('qol:colour')]"], "ignore_lighting": True}}})
wj(RP + "/entity/beam.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:beam",
    "materials": {"default": "entity_alphatest"}, "textures": {c: "textures/entity/qol_beam_" + c for c in C}, "geometry": {"default": "geometry.qol_beam"},
    "animations": {"aim": "animation.qol_beam.aim"}, "scripts": {"animate": ["aim"]}, "render_controllers": ["controller.render.qol_beam"]}}})
for c, rgb in C.items():
    Image.new("RGBA", (4, 4), rgb + (255,)).save(f"{RP}/textures/entity/qol_beam_{c}.png")
print("beam made")
