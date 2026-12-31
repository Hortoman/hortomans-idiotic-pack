#!/usr/bin/env python3
"""T56: pictures and particles of what sticks to bodies (scripts/coat.js) and of the splashes on the screen (hud_gen.py).   python3 make_coat.py"""
import json, os
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP"); rng = np.random.default_rng(56)
def splash(n, runs=0, seed=0):
    """a blot in n x n pixels: a middle, arms, drops round it; runs: drips that go down"""
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:n, 0:n] + .5; m = np.zeros((n, n), bool); c = n / 2
    def dot(x, y, k): m[np.hypot(xx - x, yy - y) < k] = True
    dot(c, c * .9, n * .24)
    for i in range(7): a = i * .9 + r.random() * .5; l = n * (.24 + .16 * r.random()); dot(c + np.cos(a) * l * .7, c * .9 + np.sin(a) * l * .7, n * .11); dot(c + np.cos(a) * l * 1.15, c * .9 + np.sin(a) * l * 1.15, n * (.04 + .04 * r.random()))
    for i in range(runs): x = c + (i - (runs - 1) / 2) * n * .2; l = n * (.62 + .3 * r.random()); m[(abs(xx - x) < n * .035) & (yy > c) & (yy < l)] = True; dot(x, l, n * .055)
    up, dn = np.roll(m, 1, 0), np.roll(m, -1, 0); a = np.zeros((n, n, 4), np.uint8); tone = np.where(m & ~up, 2, np.where(m & ~dn, 0, 1)); col = np.array([(52, 28, 13), (88, 51, 25), (132, 82, 44)]); a[..., :3] = col[tone] + r.integers(-6, 7, (n, n, 1)); a[..., 3] = m * 255; return a
for k in range(4): Image.fromarray(splash(24, 1 + k % 3, 10 + k)).save(f"{RP}/textures/ui/qol_splat_{k}.png")
sheet = np.zeros((32, 32, 4), np.uint8)
for k in range(4): sheet[0:8, k * 8:k * 8 + 8] = np.array(Image.fromarray(splash(16, 0, 30 + k)).resize((8, 8), 0))
yy, xx = np.mgrid[0:8, 0:8] - 3.5; r = np.hypot(xx, yy)
for k in range(4): g = sheet[8:16, k * 8:k * 8 + 8]; g[..., :3] = np.where((r < 1.6)[..., None], (255, 236, 130), np.where((r < 2.7)[..., None], (255, 150, 30), (206, 58, 10))); g[..., 3] = (r < 3.3 + .4 * np.sin(np.arctan2(yy, xx) * 3 + k)) * 255
d = sheet[16:24, 0:8]; d[1:6, 3:5] = 255; d[4:7, 2:6] = 255; d[..., 3] = (d[..., 0] > 0) * 255                      # a drop, white: the script gives the colour
Image.fromarray(sheet).save(RP + "/textures/particle/qol_coat.png")
def effect(name, tex, **c): json.dump({"format_version": "1.10.0", "particle_effect": {"description": {"identifier": "qol:" + name, "basic_render_parameters": {"material": "particles_alpha", "texture": "textures/particle/" + tex}}, "components": {"minecraft:" + k: v for k, v in c.items()}}}, open(f"{RP}/particles/qol_{name}.json", "w"), indent=2)
once = dict(emitter_rate_instant={"num_particles": 1}, emitter_lifetime_once={"active_time": .05}); fly = dict(emitter_shape_point={"direction": ["variable.vx", "variable.vy", "variable.vz + 0.0001"]}, particle_initial_speed="math.sqrt(variable.vx * variable.vx + variable.vy * variable.vy + variable.vz * variable.vz)")          # the direction is made one long by the game, so the speed is given apart
uv = lambda u, v: {"texture_width": 32, "texture_height": 32, "uv": [u, v], "uv_size": [8, 8]}
for name, row, light in (("coat_blob", 0, True), ("coat_glow", 8, False)): effect(name, "qol_coat", **once, **fly, particle_lifetime_expression={"max_lifetime": .2}, particle_motion_dynamic={}, particle_appearance_billboard={"size": ["variable.big", "variable.big"], "facing_camera_mode": "rotate_xyz", "uv": uv("8.0 * variable.pick", row)}, **({"particle_appearance_lighting": {}} if light else {}))
effect("coat_drip", "qol_coat", **once, **fly, particle_lifetime_expression={"max_lifetime": "0.5 + 0.4 * variable.particle_random_1"}, particle_motion_dynamic={"linear_acceleration": [0, -9, 0], "linear_drag_coefficient": 1}, particle_motion_collision={"collision_drag": 10, "coefficient_of_restitution": 0, "collision_radius": .03}, particle_appearance_billboard={"size": [.045, .045], "facing_camera_mode": "rotate_xyz", "uv": uv(0, 16)}, particle_appearance_tinting={"color": ["variable.r", "variable.g", "variable.b", 1]})
effect("puke", "qol_muck", emitter_rate_instant={"num_particles": 9}, emitter_lifetime_once={"active_time": .05}, emitter_shape_sphere={"radius": .1, "direction": "outwards"}, particle_initial_speed="0.6 + variable.particle_random_2", particle_lifetime_expression={"max_lifetime": "0.6 + 0.6 * variable.particle_random_3"}, particle_motion_dynamic={"linear_acceleration": [0, -10, 0]}, particle_motion_collision={"collision_drag": 8, "coefficient_of_restitution": .1, "collision_radius": .04}, particle_appearance_billboard={"size": ["0.05 + 0.05 * variable.particle_random_1"] * 2, "facing_camera_mode": "rotate_xyz", "uv": {"texture_width": 8, "texture_height": 8, "uv": [0, 0], "uv_size": [8, 8]}}, particle_appearance_tinting={"color": [1, .95, .35, 1]})
print("coats made")
