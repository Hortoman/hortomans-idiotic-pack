#!/usr/bin/env python3
"""2.28.0: the REINS (appear in your hand while riding; use = the mount's ability, scripts/mounts.js) and the spitter's spit particle. Run from QoL_BP."""
import json, os
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)

wj(os.path.join(H, "items", "reins.json"), {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:reins", "menu_category": {"category": "none"}},
    "components": {"minecraft:icon": "qol_reins", "minecraft:max_stack_size": 1, "minecraft:display_name": {"value": "Reins"}}}})
im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse([2, 1, 13, 10], outline=(122, 74, 38, 255), width=2); d.line([(4, 9), (3, 15)], fill=(96, 56, 28, 255), width=2); d.line([(11, 9), (12, 15)], fill=(96, 56, 28, 255), width=2)
for x, y in ((7, 1), (2, 5), (13, 5)): d.rectangle([x, y, x + 1, y + 1], fill=(214, 184, 90, 255))
os.makedirs(os.path.join(RP, "textures", "items"), exist_ok=True); im.save(os.path.join(RP, "textures", "items", "qol_reins.png"))
p = os.path.join(RP, "textures", "item_texture.json"); t = json.load(open(p)); t["texture_data"]["qol_reins"] = {"textures": "textures/items/qol_reins"}; wj(p, t)

sp = Image.new("RGBA", (8, 8), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
d.ellipse([0, 0, 7, 7], fill=(92, 168, 30, 255)); d.ellipse([1, 1, 5, 5], fill=(150, 214, 52, 255)); d.rectangle([2, 2, 3, 3], fill=(226, 255, 130, 255))
os.makedirs(os.path.join(RP, "textures", "particle"), exist_ok=True); sp.save(os.path.join(RP, "textures", "particle", "qol_spit.png"))
wj(os.path.join(RP, "particles", "qol_spit.json"), {"format_version": "1.10.0", "particle_effect": {
    "description": {"identifier": "qol:spit", "basic_render_parameters": {"material": "particles_alpha", "texture": "textures/particle/qol_spit"}},
    "components": {"minecraft:emitter_rate_instant": {"num_particles": 5}, "minecraft:emitter_lifetime_once": {"active_time": 0.05},
        "minecraft:emitter_shape_sphere": {"radius": 0.18, "direction": "outwards"}, "minecraft:particle_initial_speed": 0.5,
        "minecraft:particle_lifetime_expression": {"max_lifetime": 0.3}, "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, -3, 0]},
        "minecraft:particle_appearance_billboard": {"size": [0.16, 0.16], "facing_camera_mode": "rotate_xyz", "uv": {"texture_width": 8, "texture_height": 8, "uv": [0, 0], "uv_size": [8, 8]}}}}})
print("reins and spit particle made")
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
