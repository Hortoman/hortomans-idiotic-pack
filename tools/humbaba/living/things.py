"""What the fight with Humbaba leaves and throws up: the eye, the three later shapes of the chainsword, their recipes, icons, words, and the particles.  Run: python3 things.py"""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[3]; BP, RP = ROOT / "QoL_BP", ROOT / "QoL_RP"
def wj(p, d): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d, indent=2) + "\n")
def item(id_, icon, extra, cat): wj(BP / f"items/{id_}.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": f"qol:{id_}", "menu_category": {"category": cat}}, "components": {"minecraft:icon": {"textures": {"default": icon}}, "minecraft:max_stack_size": 1, **extra}}})
def recipe(name, what, gives):
    for s, fv, extra in (("", "1.21.60", {"unlock": {"context": "AlwaysUnlocked"}}), ("_b", "1.20.10", {"unlock": {"context": "AlwaysUnlocked"}}), ("_c", "1.12", {"priority": 0})):
        wj(BP / f"recipes/{name}{s}.json", {"format_version": fv, "minecraft:recipe_shapeless": {"description": {"identifier": f"qol:{name}{s}"}, "tags": ["crafting_table"], "ingredients": [{"item": q} for q in what], "result": {"item": gives}, **extra}})
def eye():
    """a torn-out eye seen from a little above: grey-white ball, veins, violet iris, a slit, and the nerve still on it"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); r = random.Random(4)
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 6.6, y - 6.8)
            if d < 5.7: s = 1 - .055 * max(0, (x - 6) + (y - 6)) - (.22 if d > 4.8 else 0); n = r.uniform(-8, 8); im.putpixel((x, y), (int(214 * s + n), int(200 * s + n), int(188 * s + n), 255))
            q = math.hypot(x - 5.8, y - 6.2)
            if q < 3: im.putpixel((x, y), ((66, 18, 104, 255) if q > 2.2 else (134, 52, 196, 255) if y < 7 else (182, 96, 236, 255)))
    for x, y in ((5, 5), (6, 5), (5, 6), (6, 6), (5, 7), (6, 7), (5, 8)): im.putpixel((x, y), (14, 6, 20, 255))
    im.putpixel((4, 4), (246, 236, 255, 255))
    for x, y in ((9, 3), (10, 4), (11, 5), (2, 9), (3, 10), (5, 11), (6, 12), (10, 8), (11, 7)): im.putpixel((x, y), (168, 40, 38, 255))
    for x, y, c in ((11, 11, 0), (12, 11, 1), (12, 12, 0), (13, 12, 1), (13, 13, 0), (12, 14, 0), (14, 13, 1), (14, 14, 0)): im.putpixel((x, y), ((120, 24, 26, 255), (176, 62, 54, 255))[c])
    return im
def sword(k):
    """k 1: a violet seam here and there; k 2: it is out"""
    im = Image.open(RP / "textures/items/qol_chainsword.png").convert("RGBA"); a = im.copy(); r = random.Random(9); px = [(x, y) for y in range(16) for x in range(16) if a.getpixel((x, y))[3] and y < 10]
    for x, y in (r.sample(px, 7) if k == 1 else px):
        c = a.getpixel((x, y)); v = sum(c[:3]) / 3 / 150; im.putpixel((x, y), (int(min(255, 150 * v)), int(min(255, 60 * v)), int(min(255, 215 * v)), 255))
    if k == 2:
        for x, y in px:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if 0 <= q[0] < 16 and 0 <= q[1] < 16 and not a.getpixel(q)[3] and r.random() < .55: im.putpixel(q, (206, 130, 255, 190))
        for q in r.sample(px, 6): im.putpixel(q, (240, 214, 255, 255))
    im.putpixel((4, 11), (190, 104, 240, 255)); return im
def dot(name, cols, seed, ragged=.25):
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0)); r = random.Random(seed)
    for y in range(8):
        for x in range(8):
            if math.hypot(x - 3.5, y - 3.5) < 3.4 - r.random() * ragged * 8: im.putpixel((x, y), (*r.choice(cols), 255))
    im.save(RP / f"textures/particle/{name}.png")
def part(id_, tex, n, shape, speed, life, pull, size, drag=0, material="particles_alpha", grow=None):
    s = f"{size}*(0.6+0.8*variable.particle_random_1)" + (f"*({grow})" if grow else "")
    wj(RP / f"particles/qol_{id_}.json", {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": f"qol:{id_}", "basic_render_parameters": {"material": material, "texture": f"textures/particle/{tex}"}}, "components": {
        "minecraft:emitter_rate_instant": {"num_particles": n}, "minecraft:emitter_lifetime_once": {"active_time": .05}, **shape, "minecraft:particle_initial_speed": speed, "minecraft:particle_lifetime_expression": {"max_lifetime": life},
        "minecraft:particle_motion_dynamic": {"linear_acceleration": pull, "linear_drag_coefficient": drag}, "minecraft:particle_motion_collision": {"collision_drag": 6, "coefficient_of_restitution": .1, "collision_radius": .05},
        "minecraft:particle_appearance_billboard": {"size": [s, s], "facing_camera_mode": "rotate_xyz", "uv": {"texture_width": 8, "texture_height": 8, "uv": [0, 0], "uv_size": [8, 8]}}, "minecraft:particle_appearance_lighting": {}}}})
def main():
    ball = lambda r: {"minecraft:emitter_shape_sphere": {"radius": r, "direction": "outwards"}}; ring = {"minecraft:emitter_shape_disc": {"radius": .5, "direction": [ "variable.particle_random_2-0.5", .35, "variable.particle_random_3-0.5"]}}
    dot("qol_gore", [(112, 14, 14), (142, 26, 20), (82, 8, 12), (160, 52, 40)], 1); dot("qol_dust", [(118, 108, 96), (142, 132, 118), (92, 84, 76)], 2, .35); dot("qol_violet", [(168, 84, 232), (214, 150, 255), (110, 40, 176)], 3)
    part("gore", "qol_gore", 12, ball(.25), "2+3*variable.particle_random_2", "0.5+0.6*variable.particle_random_3", [0, -13, 0], .07); part("dust_ring", "qol_dust", 9, ring, "1.5+2*variable.particle_random_4", "0.5+0.5*variable.particle_random_3", [0, -2, 0], .16, 2.2, grow="1+variable.particle_age/variable.particle_lifetime")
    dot("qol_muck", [(74, 46, 18), (98, 64, 26), (52, 30, 12), (128, 96, 40)], 5, .3)          # what bodies 1 and 2 sling
    part("muck", "qol_muck", 4, ball(.16), .5, "0.25+0.3*variable.particle_random_3", [0, -9, 0], .15); part("muck_splat", "qol_muck", 16, ball(.2), "2.2+3*variable.particle_random_2", "0.7+0.9*variable.particle_random_3", [0, -12, 0], .11)
    part("violet", "qol_violet", 7, ball(.3), .8, "0.3+0.4*variable.particle_random_3", [0, 1.2, 0], .06, 1)
    dot("qol_eye_shard", [(255, 214, 40), (255, 240, 130), (240, 232, 200), (170, 30, 24)], 6, .5); dot("qol_hilt_shard", [(214, 164, 54), (250, 214, 110), (140, 96, 30), (96, 70, 44)], 7, .5)          # what the last bolt breaks
    for k in ("eye", "hilt"): part(f"{k}_shards", f"qol_{k}_shard", 22, ball(.15), "3+4*variable.particle_random_2", "0.6+0.7*variable.particle_random_3", [0, -14, 0], .09)
    dot("qol_bone_dust", [(226, 218, 196), (198, 188, 164), (244, 240, 226), (158, 146, 124)], 8, .5); part("bone_dust", "qol_bone_dust", 9, ball(.3), "0.4+0.7*variable.particle_random_2", "0.9+0.9*variable.particle_random_3", [.4, -3.2, 0], .07, .6)          # what he becomes
    return   # the eye and the sword with it are in the pack since 2.88.0, drawn better: QoL_BP/make_chainsword.py, make_icons.py, design/held.py
    eye().save(RP / "textures/items/humbaba_eye.png"); sword(1).save(RP / "textures/items/chainsword_glimmer.png"); sword(2).save(RP / "textures/items/chainsword_awake.png")
    p = RP / "textures/item_texture.json"; t = json.loads(p.read_text())
    for k in ("humbaba_eye", "chainsword_glimmer", "chainsword_awake"): t["texture_data"][k] = {"textures": f"textures/items/{k}"}
    p.write_text(json.dumps(t, indent=2))
    hand = lambda n: {"minecraft:hand_equipped": True, "minecraft:damage": n}
    item("humbaba_eye", "humbaba_eye", {}, "items"); item("chainsword_eyed", "qol_chainsword", hand(10), "equipment"); item("chainsword_glimmer", "chainsword_glimmer", hand(10), "equipment"); item("chainsword_awake", "chainsword_awake", {**hand(15), "minecraft:glint": True}, "equipment")
    recipe("chainsword_eyed", ["qol:gilgamesh_chainsword", "qol:humbaba_eye"], "qol:chainsword_eyed")
    names = {"item.qol:humbaba_eye": "Eye of Humbaba", "item.qol:chainsword_eyed": "Gilgamesh's Chainsword", "item.qol:chainsword_glimmer": "Gilgamesh's Chainsword", "item.qol:chainsword_awake": "Gilgamesh's Chainsword, Awake"}
    p = RP / "texts/en_US.lang"; L = [l for l in p.read_text(encoding="utf-8").split("\n") if l.split("=")[0] not in names]; i = max(j for j, l in enumerate(L) if l.startswith("item.")); L[i + 1:i + 1] = [f"{k}={v}" for k, v in names.items()]; p.write_text("\n".join(L), encoding="utf-8")
    S = Image.new("RGBA", (16 * 5, 16), (70, 70, 76, 255))
    for i, k in enumerate(("humbaba_eye", "qol_chainsword", "chainsword_glimmer", "chainsword_awake", "qol_broken_hilt")): q = Image.open(RP / f"textures/items/{k}.png").convert("RGBA"); S.paste(q, (16 * i, 0), q)
    S.resize((80 * 12, 16 * 12), 0).save("/tmp/things.png")
if __name__ == "__main__": main()
