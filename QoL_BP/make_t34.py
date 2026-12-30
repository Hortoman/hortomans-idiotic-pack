#!/usr/bin/env python3
"""T34: the stopwatch (race post) and boxing bell (arena post) models, the radio block and portable radio with their recipes. Run from QoL_BP."""
import json, os
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def load(p):
    with open(p) as f: return json.load(f)
def wj(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f: json.dump(d, f, indent=2)
PALETTE = {"steel": (188, 196, 206), "dark": (44, 46, 54), "white": (244, 244, 236), "red": (200, 44, 36), "gold": (232, 184, 56), "brass": (150, 108, 30), "wood": (124, 80, 44), "green": (70, 190, 110)}
NAMES = list(PALETTE)
def cube(x, y, z, w, h, d, colour):
    i = NAMES.index(colour); uv = {"uv": [(i % 4) * 4 + 1, (i // 4) * 4 + 1], "uv_size": [2, 2]}
    return {"origin": [x, y, z], "size": [w, h, d], "uv": {f: uv for f in ("north", "south", "east", "west", "up", "down")}}

def stopwatch():
    c = [cube(-5, 0, -3, 10, 1, 6, "dark"), cube(-1, 1, -1, 2, 2, 2, "steel")]
    for y, half in ((3, 3), (4, 5), (5, 6), (7, 6), (9, 6), (11, 5), (12, 3)):
        h = 2 if y in (5, 7, 9) else 1
        c.append(cube(-half, y, -2, half * 2, h, 4, "steel"))
    for z in (-2.3, 2.1):
        c += [cube(-3, 4, z, 6, 8, 0.2, "white"), cube(-4, 5, z, 8, 6, 0.2, "white")]
    for z in (-2.5, 2.3):
        c += [cube(-0.5, 8, z, 1, 3, 0.2, "dark"), cube(-0.5, 7.5, z, 3, 1, 0.2, "red")]
    return c + [cube(-1, 13, -1, 2, 1, 2, "steel"), cube(-2, 14, -1.5, 4, 2, 3, "red"), cube(5, 11, -1, 2, 2, 2, "dark")]

def bell():
    c = [cube(-7, 0, -4, 14, 2, 8, "wood"), cube(-6, 2, 1, 12, 13, 2, "wood")]
    c += [cube(-5, 5, -1, 10, 2, 2, "brass"), cube(-4, 7, -2, 8, 3, 3, "gold"), cube(-3, 10, -2, 6, 2, 3, "gold"), cube(-2, 12, -1.5, 4, 1, 2.5, "gold"),
          cube(-1, 8, -2.6, 2, 2, 0.6, "brass"), cube(-4, 7, -2.2, 1, 3, 0.2, "white")]
    return c + [cube(5, 8, -2, 1, 7, 1, "dark"), cube(4, 7, -3, 3, 2, 2, "red"), cube(-0.5, 4, -0.5, 1, 1, 1.5, "dark")]

def radio():
    c = [cube(-7, 0, -4, 14, 10, 8, "wood"), cube(-6, 2, -4.3, 6, 6, 0.3, "dark"), cube(1, 6, -4.3, 5, 2, 0.3, "white"), cube(3, 6, -4.5, 0.6, 2, 0.2, "red")]
    c += [cube(-5, y, -4.5, 4, 0.6, 0.2, "steel") for y in (3, 4.6, 6.2)]
    return c + [cube(1.5, 2, -4.6, 1.6, 2, 0.6, "gold"), cube(4, 2, -4.6, 1.6, 2, 0.6, "gold"), cube(4.5, 10, 0, 0.6, 6, 0.6, "steel"), cube(-5, 10, -1, 6, 1, 2, "dark")]

def block(name, cubes, colour):
    wj(f"{RP}/models/blocks/{name}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.{name}", "texture_width": 16, "texture_height": 16},
        "bones": [{"name": "root", "pivot": [0, 0, 0], "cubes": cubes}]}]})
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, n in enumerate(NAMES): d.rectangle([(i % 4) * 4, (i // 4) * 4, (i % 4) * 4 + 3, (i // 4) * 4 + 3], fill=PALETTE[n] + (255,))
    im.save(f"{RP}/textures/blocks/{name}.png")
    short = name[4:]
    wj(f"{H}/blocks/{short}.json", {"format_version": "1.21.60", "minecraft:block": {"description": {"identifier": "qol:" + short, "menu_category": {"category": "construction"}},
        "components": {"minecraft:geometry": f"geometry.{name}", "minecraft:material_instances": {"*": {"texture": name, "render_method": "alpha_test"}},
            "minecraft:destructible_by_mining": {"seconds_to_destroy": 1.5}, "minecraft:destructible_by_explosion": {"explosion_resistance": 20}, "minecraft:map_color": colour}}})
    atlas = load(f"{RP}/textures/terrain_texture.json"); atlas["texture_data"][name] = {"textures": f"textures/blocks/{name}"}; wj(f"{RP}/textures/terrain_texture.json", atlas)

def recipe(name, pattern, key):
    wj(f"{H}/recipes/qol_{name}.json", {"format_version": "1.21.60", "minecraft:recipe_shaped": {"description": {"identifier": "qol:" + name}, "tags": ["crafting_table"],
        "unlock": {"context": "AlwaysUnlocked"}, "pattern": pattern, "key": {k: {"item": v} for k, v in key.items()}, "result": {"item": "qol:" + name, "count": 1}}})

def main():
    block("qol_race_post", stopwatch(), "#bcc4ce"); block("qol_arena_post", bell(), "#e8b838"); block("qol_radio", radio(), "#7c502c")
    recipe("radio", ["PPP", "PTP", "PRP"], {"P": "minecraft:oak_planks", "T": "qol:tantalum", "R": "minecraft:redstone"})
    recipe("portable_radio", [" I ", "ITI", " R "], {"I": "minecraft:iron_ingot", "T": "qol:tantalum", "R": "minecraft:redstone"})
    wj(f"{H}/items/portable_radio.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:portable_radio", "menu_category": {"category": "equipment"}},
        "components": {"minecraft:icon": {"textures": {"default": "qol_portable_radio"}}, "minecraft:max_stack_size": 1, "minecraft:allow_off_hand": True}}})
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(11, 1), (11, 5)], fill=(188, 196, 206, 255)); d.rectangle([4, 5, 12, 14], fill=(44, 46, 54, 255), outline=(20, 20, 24, 255))
    d.rectangle([5, 6, 11, 8], fill=(70, 190, 110, 255)); d.ellipse([6, 10, 10, 13], fill=(188, 196, 206, 255))
    im.save(f"{RP}/textures/items/qol_portable_radio.png")
    atlas = load(f"{RP}/textures/item_texture.json"); atlas["texture_data"]["qol_portable_radio"] = {"textures": "textures/items/qol_portable_radio"}; wj(f"{RP}/textures/item_texture.json", atlas)
    names = {"tile.qol:radio.name": "Radio", "item.qol:portable_radio": "Portable Radio"}
    p = f"{RP}/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

if __name__ == "__main__":
    main()
    __import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
