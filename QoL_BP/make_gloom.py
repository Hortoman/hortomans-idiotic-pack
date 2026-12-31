#!/usr/bin/env python3
"""T59: pictures and particles of the gloom (scripts/gloom.js): the edge of the screen that closes in, the dark on the skin and the clots that fly.   python3 make_gloom.py"""
import json, os
import numpy as np
from PIL import Image
RP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "QoL_RP"); W, H = 128, 72
def noise(seed, *cells):
    r = np.random.default_rng(seed); out = np.zeros((H, W))
    for k, c in enumerate(cells): out += np.array(Image.fromarray((r.random((c * 9 // 16 + 2, c)) * 255).astype(np.uint8)).resize((W, H), 3), float) / 255 / 2 ** k
    return out / out.max()
yy, xx = np.mgrid[0:H, 0:W]; u, v = (xx + .5) / W * 2 - 1, (yy + .5) / H * 2 - 1; far = (np.abs(u) ** 2.6 + np.abs(v) ** 2.6) ** (1 / 2.6); n1, n2 = noise(5, 9, 20, 44), noise(8, 14, 30)
for k, edge in enumerate((.98, .87, .77, .67)):          # each layer further in; the middle, where you aim, stays clear even at the last
    d = far + (n1 - .5) * .42 - edge; a = np.clip(d / .34, 0, 1) ** .8 * (.72 + .07 * k); vein = np.clip(1 - np.abs(n2 - .52) / .035, 0, 1) * np.clip(1 - np.abs(d - .1) / .16, 0, 1)
    im = np.zeros((H, W, 4), np.uint8); im[..., :3] = np.array((5, 2, 9)) + vein[..., None] * np.array((70, 26, 104)); im[..., 3] = np.clip(a * 255 + vein * 60, 0, 235); Image.fromarray(im).save(f"{RP}/textures/ui/qol_gloom_{k + 1}.png", optimize=True)
def effect(name, tex, **c): json.dump({"format_version": "1.10.0", "particle_effect": {"description": {"identifier": "qol:" + name, "basic_render_parameters": {"material": "particles_alpha", "texture": "textures/particle/" + tex}}, "components": {"minecraft:" + k: v for k, v in c.items()}}}, open(f"{RP}/particles/qol_{name}.json", "w"), indent=2)
full = lambda s: {"size": [s, s], "facing_camera_mode": "rotate_xyz", "uv": {"texture_width": 8, "texture_height": 8, "uv": [0, 0], "uv_size": [8, 8]}}; age = "variable.particle_age/variable.particle_lifetime"
effect("dark_clot", "qol_gore", emitter_rate_instant={"num_particles": 6}, emitter_lifetime_once={"active_time": .05}, emitter_shape_sphere={"radius": .16, "direction": "outwards"}, particle_initial_speed="0.5*variable.particle_random_2", particle_lifetime_expression={"max_lifetime": "0.3+0.35*variable.particle_random_3"}, particle_motion_dynamic={"linear_acceleration": [0, .8, 0]},
    particle_appearance_billboard=full(f"0.30*(0.6+0.8*variable.particle_random_1)*(1-{age})"), particle_appearance_tinting={"color": ["variable.particle_random_4 > 0.86 ? 0.42 : 0.035", "variable.particle_random_4 > 0.86 ? 0.14 : 0.015", "variable.particle_random_4 > 0.86 ? 0.66 : 0.06", 1]})
c = json.load(open(f"{RP}/particles/qol_coat_blob.json")); c["particle_effect"]["description"]["identifier"] = "qol:coat_dark"; c["particle_effect"]["components"]["minecraft:particle_appearance_tinting"] = {"color": [.12, .06, .22, 1]}; json.dump(c, open(f"{RP}/particles/qol_coat_dark.json", "w"), indent=2)
print("gloom made")
