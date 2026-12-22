#!/usr/bin/env python3
"""2.8.0: WAR OF THE WORLDS assets (owner 2026-12-22: "I want this png to float and have a beam under it like the one from a beacon").
Source picture -> texture: `python3 ../../tools/img2mob/img2sprite.py picture.png ../QoL_RP/textures/entity/qol_ufo.png` (removes the baked-in checkerboard, crops). Then run THIS from QoL_BP:  python3 make_ufo.py
Writes: `qol:ufo` = the picture as ONE flat double-sided plane (scripts/ufo.js turns it to face the nearest player, like the idiots), `qol:ufo_beam` = two nested translucent boxes (outer wide + faint, inner thin + bright)
that run from the ground up to the underside of the saucer, geometry/client entities in the RP, behaviour entities here. Heights MUST match scripts/ufo.js (ALT, BEAM_TOP; the test checks it).
The beam uses `entity_alphatest` like the saucer (2.8.1; the blended material of 2.8.0 did not show up)."""
import json, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
ALT, BEAM_TOP, WIDTH, R_OUT, R_IN = 24, 3.2, 10.0, 1.25, 0.3   # saucer height above the ground; beam top below the saucer centre; saucer width, beam radii (blocks)
BEAM_MATERIAL = "entity_alphatest"
tex = os.path.join(RP, "textures", "entity", "qol_ufo.png"); w, h = Image.open(tex).size
pw = WIDTH * 16; ph = pw * h / w   # plane size in model px
face = {"uv": [0, 0], "uv_size": [w, h]}
wj(os.path.join(RP, "models", "entity", "qol_ufo.geo.json"), {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_ufo", "texture_width": w, "texture_height": h,
    "visible_bounds_width": WIDTH * 2, "visible_bounds_height": WIDTH * 2, "visible_bounds_offset": [0, 0, 0]},
    "bones": [{"name": "body", "pivot": [0, 0, 0], "cubes": [{"origin": [-pw / 2, -ph / 2, -0.4], "size": [pw, ph, 0.8], "uv": {"north": face, "south": face}}]}]}]})   # centred on the entity position
# beam texture 32x16: left half = outer shell, right half = inner core. 2.8.1: the 2.8.0 beam (alpha BLENDING, material entity_alpha) was INVISIBLE in the owner's test; alpha-TEST is the material the saucer itself
# renders with, so the "see-through" look is now faked with stripes: pixels are fully on or fully off.
bt = Image.new("RGBA", (32, 16))
for x in range(16):
    if x % 3 == 0: bt.paste((110, 255, 150, 255), (x, 0, x + 1, 16))                       # shell: thin vertical rays, two thirds empty
    t = 1 - abs((x + 0.5) / 8 - 1)
    bt.paste((int(190 + 65 * t), 255, int(210 + 45 * t), 255), (16 + x, 0, 17 + x, 16))     # core: solid, whiter in the middle
bt.save(os.path.join(RP, "textures", "entity", "qol_ufo_beam.png"))
bh = (ALT - BEAM_TOP) * 16
def box(r, u): s = r * 32; f = {"uv": [u, 0], "uv_size": [16, 16]}; return {"origin": [-r * 16, 0, -r * 16], "size": [s, bh, s], "uv": {"north": f, "south": f, "east": f, "west": f}}
wj(os.path.join(RP, "models", "entity", "qol_ufo_beam.geo.json"), {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_ufo_beam", "texture_width": 32, "texture_height": 16,
    "visible_bounds_width": 8, "visible_bounds_height": ALT * 2, "visible_bounds_offset": [0, ALT / 2, 0]}, "bones": [{"name": "body", "pivot": [0, 0, 0], "cubes": [box(R_OUT, 0), box(R_IN, 16)]}]}]})
def client(ident, mat, tex_, geo): wj(os.path.join(RP, "entity", ident + ".entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:" + ident, "materials": {"default": mat},
    "textures": {"default": tex_}, "geometry": {"default": geo}, "render_controllers": ["controller.render.default"]}}})
client("ufo", "entity_alphatest", "textures/entity/qol_ufo", "geometry.qol_ufo")
client("ufo_beam", BEAM_MATERIAL, "textures/entity/qol_ufo_beam", "geometry.qol_ufo_beam")
def behaviour(ident, fam, box_):
    wj(os.path.join(H, "entities", ident + ".json"), {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": "qol:" + ident, "is_spawnable": False, "is_summonable": True, "is_experimental": False},
        "components": {"minecraft:type_family": {"family": [fam]}, "minecraft:health": {"value": 20, "max": 20}, "minecraft:collision_box": {"width": box_, "height": box_},
                       "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:knockback_resistance": {"value": 1.0},
                       "minecraft:persistent": {}, "minecraft:fire_immune": {},
                       "minecraft:damage_sensor": {"triggers": [{"on_damage": {"filters": {"test": "is_family", "subject": "other", "operator": "!=", "value": "never"}}, "deals_damage": False}]},
                       "minecraft:conditional_bandwidth_optimization": {}}}})   # invulnerable, never moves by itself (the script places it)
behaviour("ufo", "qol_ufo", 0.5); behaviour("ufo_beam", "qol_ufo_beam", 0.1)
print("ufo plane %.0fx%.0f px, beam %.0f px tall" % (pw, ph, bh))
