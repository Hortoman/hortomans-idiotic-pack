#!/usr/bin/env python3
"""T26: the two mount whistles (copper and gold): item, recipe, icon, name. Run from QoL_BP: python3 make_whistle.py"""
import json, os
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): json.dump(d, open(p, "w"), indent=2)
atlas = json.load(open(f"{RP}/textures/item_texture.json")); names = {}
for metal, mid, light, dark, title in (("copper", (196, 110, 74), (238, 160, 116), (116, 58, 40), "Copper Bone Whistle"), ("gold", (242, 201, 56), (255, 240, 150), (160, 114, 20), "Gold Bone Whistle")):
    i = f"{metal}_whistle"
    wj(f"{H}/items/{i}.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:" + i, "menu_category": {"category": "equipment"}},
        "components": {"minecraft:icon": {"textures": {"default": "qol_" + i}}, "minecraft:max_stack_size": 1}}})
    wj(f"{H}/recipes/qol_{i}.json", {"format_version": "1.21.60", "minecraft:recipe_shapeless": {"description": {"identifier": "qol:" + i}, "tags": ["crafting_table"],
        "unlock": {"context": "AlwaysUnlocked"}, "ingredients": [{"item": "minecraft:bone"}, {"item": f"minecraft:{metal}_nugget"}], "result": {"item": "qol:" + i, "count": 1}}})
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bone, shade, line = (232, 226, 204, 255), (186, 176, 148, 255), (86, 78, 62, 255)
    d.polygon([(2, 11), (10, 3), (13, 6), (5, 14)], fill=bone, outline=line); d.line([(5, 12), (11, 6)], fill=shade)
    d.polygon([(6, 6), (8, 4), (12, 8), (10, 10)], fill=mid + (255,), outline=dark + (255,)); d.point((8, 6), fill=light + (255,))
    d.point((4, 11), fill=line)
    im.save(f"{RP}/textures/items/qol_{i}.png")
    atlas["texture_data"]["qol_" + i] = {"textures": "textures/items/qol_" + i}; names["item.qol:" + i] = title
wj(f"{RP}/textures/item_texture.json", atlas)
p = f"{RP}/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")
print("whistles made")
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
