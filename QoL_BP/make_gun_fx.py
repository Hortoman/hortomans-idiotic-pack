#!/usr/bin/env python3
"""T52: PARTICLES AND SOUNDS OF THE GUNS. Everything is made here: no sound is taken from anywhere. Called by make_lasers.py. Sounds need ffmpeg; without it the old ones stay.  python3 make_gun_fx.py"""
import json, os, shutil, subprocess, tempfile, wave
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
# ---- one picture for all particles, 64 x 64: soft ray | star | burn ring | three crosses (hit, head, kill)
yy, xx = np.mgrid[0:64, 0:64].astype(float); im = np.zeros((64, 64, 4), np.uint8); im[..., :3] = 255
im[0:16, :, 3] = (255 * np.clip(1 - np.abs((yy[0:16] + .5) / 8 - 1), 0, 1) ** 1.1).astype(np.uint8)
def pix(x0, y0, rows, col=(255, 255, 255)):
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != ".": im[y0 + j, x0 + i] = (*(col if c == "#" else (255, 255, 255)), 255)
r = np.hypot(xx[16:32, 0:16] - 7.5, yy[16:32, 0:16] - 23.5); im[16:32, 0:16, 3] = np.where((r < 2.4) | (np.minimum(abs(xx[16:32, 0:16] - 7.5), abs(yy[16:32, 0:16] - 23.5)) < 1), 255, 0) * (r < 8)      # star
r = np.hypot(xx[16:32, 16:32] - 23.5, yy[16:32, 16:32] - 23.5); rnd = np.random.default_rng(5).random((16, 16)); im[16:32, 16:32, 3] = np.where(r < 3, 255, np.where((r < 6.6) & (rnd < 1.25 - r / 7), 200, 0)); im[16:32, 16:32, :3] = np.where((r < 2)[..., None], 255, 40)   # burn
def cross(x0, y0, gap, arm, col, ring=False):
    for d in range(gap, arm):
        for sx in (-1, 1):
            for sy in (-1, 1):
                for w in (0, 1): X, Y = x0 + 7 + (d if sx > 0 else -d) + (sx > 0) - 0, y0 + 7 + (d if sy > 0 else -d) + (sy > 0); X = min(x0 + 15, max(x0, X + w * -sx)); im[Y, X] = (*col, 255)
cross(0, 32, 3, 6, (255, 255, 255)); cross(16, 32, 2, 7, (255, 214, 64)); cross(32, 32, 1, 8, (255, 60, 48))
im[18:22, 34:46] = (150, 156, 172, 255); im[18, 34:46] = (214, 220, 232, 255); im[21, 34:46] = (84, 88, 104, 255); im[16:24, 32:34] = (190, 196, 210, 255)      # a nail, its head to the left
os.makedirs(RP + "/textures/particle", exist_ok=True); Image.fromarray(im).save(RP + "/textures/particle/qol_gun.png")
UV = {"ray": (0, 0, 64, 16), "star": (0, 16, 16, 16), "burn": (16, 16, 16, 16), "nail": (32, 16, 16, 8)}
uv = lambda n: {"texture_width": 64, "texture_height": 64, "uv": list(UV[n][:2]), "uv_size": list(UV[n][2:])}
OWN = ["variable.r", "variable.g", "variable.b"]; AGE = "(variable.particle_age / variable.particle_lifetime)"
def effect(name, material, **c): wj(f"{RP}/particles/qol_gun_{name}.json", {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": f"qol:gun_{name}", "basic_render_parameters": {"material": material, "texture": "textures/particle/qol_gun"}}, "components": {"minecraft:" + k: v for k, v in c.items()}}})
once = lambda n=1: dict(emitter_rate_instant={"num_particles": n}, emitter_lifetime_once={"active_time": 0.05})
still = dict(emitter_shape_point={"direction": [0, 0, 0]}, particle_initial_speed=0)
# the ray: x of the picture lies along the shot ("direction_x"). It is whole at once and gets thin: 0.16 s
effect("ray", "particles_blend", **once(), **still, particle_lifetime_expression={"max_lifetime": 0.16}, particle_appearance_billboard={"size": ["variable.half", f"variable.wide * (1.0 - {AGE}) * (1.0 - {AGE})"], "facing_camera_mode": "direction_x", "direction": {"mode": "custom_direction", "custom_direction": ["variable.dx", "variable.dy", "variable.dz"]}, "uv": uv("ray")},
       particle_appearance_tinting={"color": [f"variable.r + (1.0 - variable.r) * math.max(0.0, 1.0 - {AGE} * 3.0)", f"variable.g + (1.0 - variable.g) * math.max(0.0, 1.0 - {AGE} * 3.0)", f"variable.b + (1.0 - variable.b) * math.max(0.0, 1.0 - {AGE} * 3.0)", 1]})
effect("sparks", "particles_blend", **once("variable.n"), emitter_shape_sphere={"radius": 0.05, "direction": "outwards"}, particle_initial_speed="variable.fast * (0.4 + variable.particle_random_1)", particle_lifetime_expression={"max_lifetime": "0.15 + 0.25 * variable.particle_random_2"},
       particle_motion_dynamic={"linear_acceleration": [0, -9, 0], "linear_drag_coefficient": 2.5}, particle_appearance_billboard={"size": [f"0.07 * (1.0 - {AGE})"] * 2, "facing_camera_mode": "rotate_xyz", "uv": uv("star")}, particle_appearance_tinting={"color": OWN + [1]})
# a hit on a block: bits that fly off the face (nx ny nz) and fall, seen from 30 blocks away
effect("chip", "particles_blend", **once("variable.n"), emitter_shape_point={"direction": [f"variable.n{a} * 1.3 + variable.particle_random_{i} * 2.0 - 1.0" for i, a in enumerate("xyz", 1)]}, particle_initial_speed="2.5 + 3.5 * variable.particle_random_4", particle_lifetime_expression={"max_lifetime": "0.35 + 0.35 * variable.particle_random_2"},
       particle_motion_dynamic={"linear_acceleration": [0, -12, 0], "linear_drag_coefficient": 1.5}, particle_appearance_billboard={"size": [f"0.1 * variable.big * (1.0 - 0.7 * {AGE})"] * 2, "facing_camera_mode": "rotate_xyz", "uv": uv("star")}, particle_appearance_tinting={"color": [f"{c} + (1.0 - {c}) * math.max(0.0, 1.0 - {AGE} * 3.0)" for c in OWN] + [1]})
effect("scorch", "particles_blend", **once(), **still, particle_lifetime_expression={"max_lifetime": 6}, particle_appearance_billboard={"size": ["0.17 * variable.big"] * 2, "facing_camera_mode": "direction_z", "direction": {"mode": "custom_direction", "custom_direction": ["variable.nx", "variable.ny", "variable.nz"]}, "uv": uv("burn")},
       particle_appearance_tinting={"color": [f"variable.particle_age < 0.5 ? {c} * (1.0 - variable.particle_age) + 0.1 : 0.1" for c in OWN] + [f"math.min(1.0, (1.0 - {AGE}) * 4.0)"]})
effect("pop", "particles_blend", **once("16.0 * variable.big"), emitter_shape_sphere={"radius": 0.2, "direction": "outwards"}, particle_initial_speed="5.0 + 4.0 * variable.particle_random_1", particle_lifetime_expression={"max_lifetime": "0.25 + 0.2 * variable.particle_random_2"}, particle_initial_spin={"rotation": "variable.particle_random_3 * 360.0", "rotation_rate": 300},
       particle_motion_dynamic={"linear_acceleration": [0, 0, 0], "linear_drag_coefficient": 7}, particle_appearance_billboard={"size": [f"0.2 * variable.big * (1.0 - {AGE})"] * 2, "facing_camera_mode": "rotate_xyz", "uv": uv("star")}, particle_appearance_tinting={"color": OWN + [1]})
effect("mark", "particles_alpha", **once(), **still, particle_lifetime_expression={"max_lifetime": "0.14 + 0.08 * variable.kind"}, particle_appearance_billboard={"size": [f"variable.size * (1.0 + 0.5 * math.max(0.0, 1.0 - {AGE} * 4.0))"] * 2, "facing_camera_mode": "rotate_xyz", "uv": {"texture_width": 64, "texture_height": 64, "uv": ["16.0 * variable.kind", 32], "uv_size": [16, 16]}})
effect("nail", "particles_alpha", **once(), **still, particle_lifetime_expression={"max_lifetime": 8}, particle_appearance_billboard={"size": ["0.16 * variable.big", "0.08 * variable.big"], "facing_camera_mode": "direction_x", "direction": {"mode": "custom_direction", "custom_direction": ["variable.dx", "variable.dy", "variable.dz"]}, "uv": uv("nail")})
# ---- the sounds. A shot is three things at once: a crack (what makes you flinch), a body that falls in pitch (what tells the guns apart), a tail (the place). The guns stand apart in height: rifle high and short, handgun in the middle, shotgun low and long
SR = 44100; rng = np.random.default_rng(52)
t_ = lambda s: np.arange(int(SR * s)) / SR
def tone(s, f0, f1, how=8, shape="sine", wob=0):
    t = t_(s); f = f1 + (f0 - f1) * np.exp(-how * t / s) + wob * np.sin(2 * np.pi * 38 * t); p = 2 * np.pi * np.cumsum(f) / SR; return np.sin(p) if shape == "sine" else np.tanh(3 * np.sin(p)) if shape == "warm" else 2 * ((p / 2 / np.pi) % 1) - 1
def hiss(s, lo, hi): n = int(SR * s); F = np.fft.rfft(rng.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / SR); F *= 1 / (1 + (q / hi) ** 4) * (q / lo) ** 2 / (1 + (q / lo) ** 2); x = np.fft.irfft(F, n); return x / np.abs(x).max()
env = lambda s, a, d: np.minimum(1, t_(s) / a) * np.exp(-t_(s) / d)
def mix(*parts):
    n = max(int(SR * at) + len(x) for at, _, x in parts); o = np.zeros(n)
    for at, g, x in parts: i = int(SR * at); o[i:i + len(x)] += g * x
    o = np.tanh(1.6 * o); o[-400:] *= np.linspace(1, 0, 400); return o / np.abs(o).max() * .92
crack = lambda d=.008, hi=9000: hiss(.06, 900, hi) * env(.06, .0004, d)
def handgun(v): return mix((0, .9, crack()), (0, .8, tone(.2, 1500 * v, 170, 9, "warm") * env(.2, .001, .05)), (0, .7, tone(.18, 210, 70, 6) * env(.18, .001, .06)), (.01, .25, hiss(.3, 500, 3500) * env(.3, .004, .07)))
def rifle(v): return mix((0, .8, crack(.005, 11000)), (0, .75, tone(.12, 2300 * v, 380, 10, "warm") * env(.12, .0006, .03)), (0, .5, tone(.1, 260, 100, 6) * env(.1, .001, .035)))
def shotgun(v): return mix((0, 1, crack(.014, 7000)), (0, 1, tone(.4, 190 * v, 42, 7) * env(.4, .001, .12)), (0, .5, tone(.25, 900 * v, 90, 11, "saw") * env(.25, .001, .05)), (.005, .6, hiss(.55, 150, 2200) * env(.55, .003, .13)))
SOUNDS = {
    "handgun": ([handgun(v) for v in (1, .94, 1.07)], 1), "rifle": ([rifle(v) for v in (1, .93, 1.06, 1.12)], .85), "shotgun": ([shotgun(v) for v in (1, .93, 1.08)], 1),
    "lance": ([mix((0, .8, crack(.01)), (0, .9, tone(.7, 3200, 120, 5, "warm", 30) * env(.7, .002, .2)), (0, .8, tone(.5, 160, 45, 5) * env(.5, .001, .16)), (.02, .3, hiss(.8, 1500, 8000) * env(.8, .01, .2)))], 1),
    "both": ([mix((0, 1, crack(.02, 6000)), (.012, .9, crack(.02, 6000)), (0, 1.2, tone(.8, 150, 30, 5) * env(.8, .001, .24)), (0, .6, tone(.4, 700, 60, 9, "saw") * env(.4, .001, .09)), (.01, .8, hiss(1, 90, 1500) * env(1, .004, .26)))], 1),
    "vent": ([mix((0, .5, tone(.35, 120, 60, 4) * env(.35, .002, .12)), (0, 1, hiss(.9, 700, 7000) * env(.9, .02, .24)), (0, .25, tone(.7, 2600, 500, 3) * env(.7, .01, .25)))], 1),
    "hot": ([mix((0, .5, tone(.12, 900, 880, 1, "warm") * env(.12, .002, .08)), (.14, .5, tone(.18, 620, 600, 1, "warm") * env(.18, .002, .1)), (.05, .7, hiss(.9, 2500, 9000) * env(.9, .05, .3)))], .8),
    "ready": ([mix((0, .5, tone(.09, 880, 880) * env(.09, .002, .05)), (.07, .6, tone(.22, 1320, 1320) * env(.22, .002, .08)))], .6),
    "pump": ([mix((0, .9, hiss(.05, 700, 4000) * env(.05, .001, .012)), (0, .5, tone(.06, 240, 120) * env(.06, .001, .02)), (.13, 1, hiss(.06, 500, 3500) * env(.06, .001, .015)), (.13, .7, tone(.08, 180, 90) * env(.08, .001, .025)))], .7),
    "hit": ([mix((0, .7, tone(.05, 1900 * v, 1500, 4) * env(.05, .0006, .014)), (0, .5, hiss(.03, 2500, 9000) * env(.03, .0003, .006))) for v in (1, 1.05)], .7),
    "head": ([mix((0, .8, tone(.3, 2640, 2640) * env(.3, .0006, .07)), (0, .5, tone(.3, 3960, 3960) * env(.3, .0006, .05)), (0, .4, hiss(.03, 3000, 10000) * env(.03, .0003, .006)))], .8),
    "kill": ([mix((0, 1, tone(.16, 320, 90, 6) * env(.16, .001, .06)), (0, .5, hiss(.05, 900, 5000) * env(.05, .0005, .012)), (.05, .6, tone(.25, 990, 990) * env(.25, .002, .08)), (.05, .35, tone(.25, 1485, 1485) * env(.25, .002, .07)))], .9),
    "stab": ([mix((0, .5, hiss(.16, 1200, 8000) * env(.16, .03, .05)), (.05, .8, hiss(.07, 300, 2600) * env(.07, .001, .02)), (.05, .6, tone(.12, 200, 80) * env(.12, .001, .04)), (.05, .25, tone(.25, 3100 * v, 3000) * env(.25, .001, .06))) for v in (1, 1.08)], .8),
    "butt": ([mix((0, 1, tone(.14, 170, 60) * env(.14, .001, .045)), (0, .7, hiss(.05, 200, 2000) * env(.05, .001, .014)))], .8),
    "salvage": ([mix(*[(i * .045, .6, tone(.12, f, f) * env(.12, .001, .04)) for i, f in enumerate((1320, 1760, 2200))])], .5),
    "nail": ([mix((0, .9, crack(.006, 6000)), (0, .9, tone(.09, 420 * v, 120, 8, "warm") * env(.09, .0006, .03)), (.03, .5, hiss(.12, 1800, 9000) * env(.12, .004, .03)), (.02, .3, tone(.2, 2900 * v, 2850) * env(.2, .001, .05))) for v in (1, .93, 1.08)], .85),
    "rail": ([mix((0, 1, crack(.02, 9000)), (0, 1.1, tone(.9, 2600, 40, 9, "warm", 20) * env(.9, .001, .25)), (0, 1, tone(.7, 120, 30, 5) * env(.7, .001, .25)), (.02, .5, hiss(1.2, 300, 6000) * env(1.2, .005, .3)))], 1),
    "coil": ([mix((0, .7, tone(.3, 520, 700, 2, "warm", 14) * env(.3, .05, .16)), (0, .25, tone(.3, 1560, 2100, 2) * env(.3, .05, .12)))], .7),
    "pin": ([mix((0, 1, hiss(.05, 300, 3000) * env(.05, .0005, .012)), (0, .9, tone(.16, 190, 70) * env(.16, .001, .05)), (0, .45, tone(.35, 2400, 2380) * env(.35, .001, .09)))], .9),
    "squirt": ([mix((0, .8, hiss(.16, 180, 1500) * env(.16, .012, .05)), (0, .7, tone(.14, 260 * v, 90, 7, "warm", 60) * env(.14, .006, .04))) for v in (1, .85, 1.2)], .8)}
def song(ff):
    """his chocolate rain from the first sung word (11.55 s; before it only the bass plays), once from each second on: the game cannot start a sound in its middle (scripts/hose_song.js). Heard as loud everywhere near, so it goes with him"""
    q = json.load(open(H + "/design/gun_specs.json"))["song"]; d = RP + "/sounds/qol/gun"
    for i in range(q["parts"]): a = 11.55 + i * q["step"] / 20; subprocess.run([ff, "-y", "-loglevel", "error", "-ss", f"{a:.3f}", "-i", RP + "/sounds/qol/chocolate_rain.ogg", "-t", f"{11.55 + q['long'] / 20 - a:.3f}", "-af", "afade=t=in:d=0.03", "-ac", "1", "-ar", "32000", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", "2", f"{d}/song{i}.ogg"], check=True)
def write():
    ff = shutil.which("ffmpeg"); d = RP + "/sounds/qol/gun"
    if ff:
        os.makedirs(d, exist_ok=True)
        with tempfile.TemporaryDirectory() as T:
            for n, (xs, _) in SOUNDS.items():
                for i, x in enumerate(xs):
                    w = f"{T}/{n}{i}.wav"; f = wave.open(w, "wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype("<i2").tobytes()); f.close()
                    subprocess.run([ff, "-y", "-loglevel", "error", "-i", w, "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", "4", f"{d}/{n}{i}.ogg"], check=True)
        song(ff)
    p = RP + "/sounds/sound_definitions.json"; q = json.load(open(p)); D = q["sound_definitions"]
    for n, (xs, vol) in SOUNDS.items(): D["qol.gun." + n] = {"category": "player", "max_distance": 64 if n in ("handgun", "rifle", "shotgun", "lance", "both", "nail", "rail") else 24, "sounds": [{"name": f"sounds/qol/gun/{n}{i}", "volume": vol} for i in range(len(xs))]}
    for i in range(json.load(open(H + "/design/gun_specs.json"))["song"]["parts"]): D[f"qol.gun.song{i}"] = {"category": "player", "sounds": [{"name": f"sounds/qol/gun/song{i}", "volume": 0.8, "stream": True, "is3D": False}]}
    json.dump(q, open(p, "w"), indent=2)
write(); print("gun effects made")
