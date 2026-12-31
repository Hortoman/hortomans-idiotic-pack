#!/usr/bin/env python3
"""T55: THE TURDS. Three blocks (small, medium, giant), three shapes each, four ways round: models, paint, blocks, loot, recipes, names, farts. Who leaves them and when: scripts/bowels.js.   python3 make_poop.py"""
import json, os, shutil, subprocess, tempfile, wave
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
rj = lambda p: json.load(open(p))
# ---- shapes: (x, y, z, width, height, depth, [turn about y], [tone]) in sixteenths of a block; x and z are the middle, y the bottom. tone: 0 dark, 1 middle, 2 light, 3 a bit of corn
def swirl(r, h, tiers, x=0, z=0, y=0):
    """the classic: rings that get smaller, each turned a little and off the middle, and a tip that bends over"""
    out = []
    for i in range(tiers):
        k = 1 - i / tiers; w = 2 * r * (.28 + .72 * k); dx, dz = r * .1 * np.cos(i * 2.1), r * .1 * np.sin(i * 2.1)
        out += [(x + dx, y + i * h, z + dz, w, h + .3, w * .82, 22.5 * (i % 3) - 22.5, i % 2 + (i % 3 == 0)), (x + dx, y + i * h + .1, z + dz, w * .82, h, w, 22.5 * (i % 3) - 22.5, (i + 1) % 2 + 1)]
    return out + [(x + r * .12, y + tiers * h, z, r * .26, h * .8, r * .26, 22.5, 2), (x + r * .3, y + (tiers + .55) * h, z, r * .24, h * .4, r * .2, 0, 2)]
def log(x, y, z, l, w, turn=0, tone=1): return [(x, y, z, l, w, w, turn, tone), (x, y + w * .12, z, l + w * .5, w * .7, w * .7, turn, tone), (x, y + w * .3, z, l * .8, w * .85, w * .5, turn, 2)]
SHAPES = {
 "small": [[(-1.6, 0, -.8, 2.2, 1.6, 2, 0, 1), (1.2, 0, 1, 2, 1.5, 2.2, 22.5, 0), (.6, 0, -2, 1.6, 1.3, 1.6, 0, 2), (-.6, 0, 2.4, 1.7, 1.4, 1.5, -22.5, 1), (0, 1.3, 0, 1.8, 1.3, 1.8, 22.5, 2)], swirl(2.6, 1.3, 2), log(0, 0, 0, 5, 1.8, 22.5)],
 "medium": [swirl(4.8, 1.9, 4), log(0, 0, -1.6, 10, 2.8, 0, 0) + log(.6, 0, 2, 8.5, 2.6, 22.5, 1) + log(-.4, 2.5, .2, 8, 2.6, -45, 2) + [(2, 5, .8, .7, .5, .7, 0, 3)], [(0, 0, 0, 11, 1.4, 9, 0, 0), (.4, 0, 0, 9, 1.8, 11, 22.5, 1), (0, 1.2, 0, 7.5, 1.6, 7, -22.5, 1), (.5, 2.6, -.3, 4.5, 1.4, 4.2, 22.5, 2), (-2.4, 2.6, 1.6, .8, .5, .8, 0, 3), (2.6, 2.2, 2, .8, .6, .7, 0, 3)]],
 "giant": [swirl(10.5, 3.2, 5), log(0, 0, -4.6, 21, 5.6, 0, 0) + log(.5, 0, 1.2, 22, 5.8, 0, 1) + log(-.4, 0, 6.6, 18, 5, 0, 0) + log(0, 5.2, -1.8, 19, 5.4, 22.5, 1) + log(0, 5, 3.8, 16, 5, -22.5, 0) + log(.4, 9.8, .8, 14, 5, 45, 2) + [(3, 14.6, 2, 1.1, .7, 1, 0, 3), (-6, 10.2, -2, 1, .8, 1, 0, 3), (6, 5.6, 7, 1, .8, 1, 0, 3)],
           swirl(6.6, 2.7, 4, -3.4, -2.6, 0) + swirl(5, 2.3, 3, 6.2, 4, 0) + [(0, 0, 0, 22, 2.2, 17, 0, 0), (0, 0, 0, 17, 2.6, 22, 22.5, 1), (-5, 2.2, 6.5, 6, 3, 5, 22.5, 1), (6.5, 2.4, -6, 5.4, 2.8, 5, -22.5, 2), (-8, 2.4, 1.5, 1, .8, 1, 0, 3), (1.6, 2.7, 7.6, 1, .8, 1, 0, 3)]]}
NAMES = {"small": ("Small Poop", 1), "medium": ("Medium Turd", 3), "giant": ("Giant Shit", 10)}
BOX = {"small": (6, 3), "medium": (11, 8), "giant": (15, 15)}
T = 64; TONES = [(58, 32, 16), (88, 51, 25), (116, 70, 36), (222, 178, 62)]                                  # the picture: four squares of 32
def paint():
    rng = np.random.default_rng(55); a = np.zeros((T, T, 4), np.uint8); a[..., 3] = 255
    for i, c in enumerate(TONES):
        n = rng.normal(0, 1, (32, 32)); n = (n + np.roll(n, 1, 1) + np.roll(n, 1, 0)) / 1.7; v = np.clip(np.round(n), -2, 2)[..., None] * (6 if i < 3 else 10); q = np.array(c) + v
        if i < 3: q = np.where((rng.random((32, 32)) < .035)[..., None], np.array(c) * .62, q); q = np.where((rng.random((32, 32)) < .014)[..., None], (122, 116, 52), q)          # holes, and what was not digested
        a[(i // 2) * 32:(i // 2) * 32 + 32, (i % 2) * 32:(i % 2) * 32 + 32, :3] = np.clip(q, 0, 255)
    return Image.fromarray(a)
def model(size):
    rng = np.random.default_rng(7); bones = [{"name": "root", "pivot": [0, 0, 0]}]
    for i, shape in enumerate(SHAPES[size]):
        cubes = []
        for x, y, z, w, h, d, turn, tone in shape:
            uv = {}; o = [round(float(v), 2) for v in (x - w / 2, y, z - d / 2)]; s = [round(float(v), 2) for v in (w, h, d)]
            for f, a, b in (("north", w, h), ("south", w, h), ("east", d, h), ("west", d, h), ("up", w, d), ("down", w, d)):
                t = int(tone) if f != "down" and not (f == "up" and tone == 0) else max(0, int(tone) - (f == "down")); t = min(3, t) if tone == 3 else min(2, t); a, b = max(1, min(31, round(a))), max(1, min(31, round(b))); uv[f] = {"uv": [(t % 2) * 32 + int(rng.integers(0, 32 - a)), (t // 2) * 32 + int(rng.integers(0, 32 - b))], "uv_size": [a, b]}
            c = {"origin": o, "size": s, "uv": uv}
            if turn: c["pivot"], c["rotation"] = [round(float(x), 2), 0, round(float(z), 2)], [0, turn, 0]
            cubes.append(c)
        bones.append({"name": f"look{i}", "parent": "root", "pivot": [0, 0, 0], "cubes": cubes})
    return {"description": {"identifier": f"geometry.qol_poop_{size}", "texture_width": T, "texture_height": T, "visible_bounds_width": 3, "visible_bounds_height": 3, "visible_bounds_offset": [0, 1, 0]}, "bones": bones}
def block(size):
    name, n = NAMES[size]; w, h = BOX[size]; geo = f"geometry.qol_poop_{size}"; mat = {"*": {"texture": "qol_poop_block", "render_method": "alpha_test"}}; box = {"origin": [-w / 2, 0, -w / 2], "size": [w, h, w]}
    wj(f"{H}/blocks/poop_{size}.json", {"format_version": "1.21.60", "minecraft:block": {"description": {"identifier": f"qol:poop_{size}", "menu_category": {"category": "nature"}, "states": {"qol:look": [0, 1, 2], "qol:turn": [0, 1, 2, 3]}},
        "components": {"minecraft:geometry": {"identifier": geo, "bone_visibility": {f"look{i}": f"q.block_state('qol:look') == {i}" for i in range(3)}}, "minecraft:material_instances": mat,
            "minecraft:collision_box": {"origin": [-6, 0, -6], "size": [12, 9, 12]} if size == "giant" else False, "minecraft:selection_box": box, "minecraft:destructible_by_mining": {"seconds_to_destroy": {"small": .1, "medium": .3, "giant": .9}[size]}, "minecraft:destructible_by_explosion": {"explosion_resistance": 0},
            "minecraft:placement_filter": {"conditions": [{"allowed_faces": ["up"]}]}, "minecraft:light_dampening": 0, "minecraft:map_color": "#58331a", "minecraft:item_visual": {"geometry": {"identifier": geo, "bone_visibility": {"look0": size != "small", "look1": size == "small", "look2": False}}, "material_instances": mat}, "minecraft:loot": f"loot_tables/blocks/poop_{size}.json"},
        "permutations": [{"condition": f"q.block_state('qol:turn') == {i}", "components": {"minecraft:transformation": {"rotation": [0, 90 * i, 0]}}} for i in range(1, 4)]}})
    wj(f"{H}/loot_tables/blocks/poop_{size}.json", {"pools": [{"rolls": 1, "entries": [{"type": "item", "name": "qol:poop", "weight": 1, "functions": [{"function": "set_count", "count": n}]}]}]})
P = {"item": "qol:poop"}; M = {"item": "qol:poop_medium"}
CRAFT = {"poop_small": ("minecraft:recipe_shapeless", {"ingredients": [P]}), "poop_medium": ("minecraft:recipe_shapeless", {"ingredients": [P, P, P]}), "poop_giant": ("minecraft:recipe_shaped", {"pattern": [" P ", "MMM"], "key": {"P": P, "M": M}})}       # what goes in comes out: 1, 3, 10
# ---- farts: a slack string of puffs, 50 to 150 a second, each a little different; what makes it funny is that it cannot hold its note
SR = 44100
def fart(rng, secs, low, high, wet=.25):
    n = int(SR * secs); t = np.arange(n) / SR; walk = np.interp(t, np.linspace(0, secs, 14), rng.random(14)); f = low + (high - low) * (walk * .7 + .3 * (1 - t / secs) ** 2); p = np.cumsum(f) / SR; k = p % 1
    puff = np.exp(-k * 7) * np.sin(2 * np.pi * k * (2.2 + walk)); gap = np.interp(np.floor(p), np.arange(int(p[-1]) + 2), .45 + .55 * rng.random(int(p[-1]) + 2)); air = rng.standard_normal(n); F = np.fft.rfft(air); q = np.fft.rfftfreq(n, 1 / SR); F *= np.exp(-((q - 420) / 420) ** 2); air = np.fft.irfft(F, n); air /= np.abs(air).max()
    x = puff * gap + wet * air * (np.exp(-k * 3)); e = np.minimum(1, t / .012) * np.minimum(1, (secs - t) / (.12 * secs + .02)); F = np.fft.rfft(x * e); F *= 1 / (1 + (q / 1900) ** 4); x = np.tanh(2.2 * np.fft.irfft(F, n) / np.abs(x).max()); return x / np.abs(x).max() * .9
def sounds():
    rng = np.random.default_rng(1969); ff = shutil.which("ffmpeg"); S = {"fart": [fart(rng, *a) for a in ((.45, 70, 150), (.7, 55, 120), (.32, 95, 190), (.95, 50, 135, .3))], "fart_big": [fart(rng, *a) for a in ((1.7, 34, 88, .5), (2.1, 30, 105, .6))]}
    if ff:
        os.makedirs(RP + "/sounds/qol/fart", exist_ok=True)
        with tempfile.TemporaryDirectory() as D:
            for name, xs in S.items():
                for i, x in enumerate(xs):
                    f = wave.open(f"{D}/a.wav", "wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype("<i2").tobytes()); f.close(); subprocess.run([ff, "-y", "-loglevel", "error", "-i", f"{D}/a.wav", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", "3", f"{RP}/sounds/qol/fart/{name}{i}.ogg"], check=True)
    p = RP + "/sounds/sound_definitions.json"; d = rj(p)
    for name, xs in S.items(): d["sound_definitions"]["qol." + name] = {"category": "neutral", "max_distance": 24 if name == "fart" else 40, "sounds": [{"name": f"sounds/qol/fart/{name}{i}", "volume": .8 if name == "fart" else 1} for i in range(len(xs))]}
    json.dump(d, open(p, "w"), indent=2)
if __name__ == "__main__":
    paint().save(RP + "/textures/blocks/qol_poop_block.png")
    for s in SHAPES: wj(f"{RP}/models/blocks/qol_poop_{s}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [model(s)]}); block(s)
    for n, (kind, body) in CRAFT.items():
        for suf, fv, extra in (("", "1.21.60", {"unlock": {"context": "AlwaysUnlocked"}}), ("_b", "1.20.10", {"unlock": {"context": "AlwaysUnlocked"}}), ("_c", "1.12", {"priority": 0})): wj(f"{H}/recipes/qol_{n}{suf}.json", {"format_version": fv, kind: {"description": {"identifier": f"qol:qol_{n}{suf}"}, "tags": ["crafting_table"], **body, "result": {"item": "qol:" + n}, **extra}})
    p = RP + "/textures/terrain_texture.json"; t = rj(p); t["texture_data"]["qol_poop_block"] = {"textures": "textures/blocks/qol_poop_block"}; wj(p, t)
    p = RP + "/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if l.strip() and not l.startswith("tile.qol:poop_")]; open(p, "w").write("\n".join(L + [f"tile.qol:poop_{s}.name={NAMES[s][0]}" for s in SHAPES]) + "\n")
    sounds(); print("turds made")
