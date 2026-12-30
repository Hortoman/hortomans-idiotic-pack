#!/usr/bin/env python3
"""Generates the ant item icons, the larval cell texture + model and the BP block / item definitions (pixel art drawn in code).
Run from QoL_BP: python3 make_ant_assets.py"""
if __name__ == "__main__": __import__("guard").old(__file__)
import json, os, random
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(HERE, "..", "QoL_RP")
def save(img, *parts): p = os.path.join(*parts); os.makedirs(os.path.dirname(p), exist_ok=True); img.save(p)
def dump(o, *parts): p = os.path.join(*parts); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w"), indent=2)

# ---- icons (16x16)
def icon_larva():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); px = im.load()
    for x in range(3, 13):                                  # a pale curled grub, 4 segments, dark mouth
        for y in range(6, 11):
            if (x - 8) ** 2 / 28 + (y - 8) ** 2 / 7 <= 1: px[x, y] = (238, 232, 214, 255) if (x // 2) % 2 else (222, 214, 192, 255)
    for x, y in ((3, 8), (3, 9), (4, 7)): px[x, y] = (110, 80, 50, 255)
    for x, y in ((11, 7), (11, 8)): px[x, y] = (60, 50, 40, 255)
    return im
def icon_pheromone():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); px = im.load()
    for x in range(5, 11):                                  # a small vial with a glowing amber liquid
        for y in range(5, 14):
            if x in (5, 10) or y in (5, 13): px[x, y] = (200, 200, 210, 255)
            else: px[x, y] = (240, 170, 40, 255) if y > 7 else (255, 215, 110, 255)
    for x in (6, 7, 8, 9): px[x, 4] = (130, 90, 50, 255); px[x, 3] = (110, 75, 40, 255)
    px[7, 9] = (255, 240, 170, 255); px[8, 10] = (255, 240, 170, 255)
    return im
save(icon_larva(), RP, "textures", "items", "qol_larva.png"); save(icon_pheromone(), RP, "textures", "items", "qol_pheromone.png")
save(icon_larva(), RP, "textures", "items", "qol_larval_cell.png") if False else None
dump({"resource_pack_name": "hortomans", "texture_name": "atlas.items", "texture_data": {
    "qol_larva": {"textures": "textures/items/qol_larva"}, "qol_pheromone": {"textures": "textures/items/qol_pheromone"}}}, RP, "textures", "item_texture.json")

# ---- the larval cell texture (32x32): pod region at uv [0,0] (box 6x4x6 needs 24x10), larva region at uv [0,12] (box 3x2x3 needs 12x5)
random.seed(7); T = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); tp = T.load()
for x in range(24):
    for y in range(10):
        b = random.randint(-14, 14); tp[x, y] = (96 + b, 62 + b, 36 + b, 255)
for x in range(6, 12):                                       # the top face of the pod (u 6..12, v 0..6): a dark opening
    for y in range(0, 6):
        d = (x - 8.5) ** 2 + (y - 2.5) ** 2
        tp[x, y] = (38, 22, 12, 255) if d < 4.2 else (70, 44, 24, 255)
for x in range(12):
    for y in range(12, 17):
        b = random.randint(-8, 8); tp[x, y] = (246 + min(0, b), 242 + min(0, b), 228 + min(0, b), 255)
save(T, RP, "textures", "blocks", "qol_larval_cell.png")
tt = os.path.join(RP, "textures", "terrain_texture.json"); t = json.load(open(tt)); t["texture_data"]["qol_larval_cell"] = {"textures": "textures/blocks/qol_larval_cell"}; json.dump(t, open(tt, "w"), indent=2)

# ---- block model: four pods (visible by `qol:holes`) and four white larvae (visible by `qol:larvae`)
pods = [(-5, -5), (1, -4), (-4, 1), (2, 2)]      # lower-left corner (x, z) of each pod, in 1/16 blocks, relative to the block centre
bones = [{"name": "root", "pivot": [0, 0, 0]}]
for i, (x, z) in enumerate(pods, 1):
    bones.append({"name": f"cell{i}", "parent": "root", "pivot": [x + 3, 0, z + 3], "cubes": [{"origin": [x, 0, z], "size": [6, 4, 6], "uv": [0, 0]}]})
    bones.append({"name": f"larva{i}", "parent": "root", "pivot": [x + 3, 4, z + 3], "cubes": [{"origin": [x + 1.5, 3, z + 1.5], "size": [3, 2, 3], "uv": [0, 12]}]})
dump({"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_larval_cell", "texture_width": 32, "texture_height": 32}, "bones": bones}]},
     RP, "models", "blocks", "larval_cell.geo.json")

DIRT = ["minecraft:dirt", "minecraft:grass_block", "minecraft:podzol", "minecraft:coarse_dirt", "minecraft:rooted_dirt", "minecraft:mycelium", "minecraft:moss_block", "minecraft:mud"]
vis = {}
for i in range(1, 5):
    vis[f"cell{i}"] = f"q.block_state('qol:holes') >= {i}"
    vis[f"larva{i}"] = f"q.block_state('qol:larvae') >= {i}"
dump({"format_version": "1.21.60", "minecraft:block": {
    "description": {"identifier": "qol:larval_cell", "menu_category": {"category": "nature"}, "states": {"qol:holes": [1, 2, 3, 4], "qol:larvae": [0, 1, 2, 3, 4]}},
    "components": {
        "minecraft:geometry": {"identifier": "geometry.qol_larval_cell", "bone_visibility": vis},
        "minecraft:material_instances": {"*": {"texture": "qol_larval_cell", "render_method": "alpha_test"}},
        "minecraft:collision_box": {"origin": [-5, 0, -5], "size": [10, 4, 10]},
        "minecraft:selection_box": {"origin": [-6, 0, -6], "size": [12, 6, 12]},
        "minecraft:placement_filter": {"conditions": [{"allowed_faces": ["up"], "block_filter": DIRT}]},
        "minecraft:destructible_by_mining": {"seconds_to_destroy": 0.3},
        "minecraft:destructible_by_explosion": {"explosion_resistance": 0},
        "minecraft:light_dampening": 0,
        "minecraft:map_color": "#5f3e24",
        "minecraft:loot": "loot_tables/blocks/larval_cell.json"}}}, HERE, "blocks", "larval_cell.json")
dump({"pools": []}, HERE, "loot_tables", "blocks", "larval_cell.json")      # drops are handled by script (one cell per hole, one larva per held larva)

# ---- items
dump({"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:larva", "menu_category": {"category": "items"}},
    "components": {"minecraft:icon": {"textures": {"default": "qol_larva"}}, "minecraft:max_stack_size": 16, "minecraft:entity_placer": {"entity": "qol:ant_larva"}}}}, HERE, "items", "larva.json")
dump({"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:pheromone", "menu_category": {"category": "items"}},
    "components": {"minecraft:icon": {"textures": {"default": "qol_pheromone"}}, "minecraft:max_stack_size": 16,
                   "minecraft:food": {"nutrition": 0, "saturation_modifier": 0, "can_always_eat": True},
                   "minecraft:use_modifiers": {"use_duration": 1.6, "movement_modifier": 0.9}}}}, HERE, "items", "pheromone.json")
lang = os.path.join(RP, "texts", "en_US.lang"); s = open(lang).read()
for line in ("tile.qol:larval_cell.name=Larval Cell", "item.qol:larva=Ant Larva", "item.qol:pheromone=Ant Pheromone", "entity.qol:worker_ant.name=Worker Ant", "entity.qol:soldier_ant.name=Soldier Ant", "entity.qol:ant_larva.name=Ant Larva"):
    if line.split("=")[0] not in s: s = s.rstrip("\n") + "\n" + line + "\n"
open(lang, "w").write(s)
print("ant assets written")
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
