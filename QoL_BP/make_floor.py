#!/usr/bin/env python3
"""The marks on the floor of the woods (scripts/floor.js): one block, `qol:floor_sign`, one flat plate, a picture for each mark. Run from QoL_BP, then make_zoo.py.
qol:mark is what one sees, qol:side where the plate hangs: lying on the ground, or against the block to the north, south, west or east."""
import os, random
from PIL import Image
import make_t34 as posts
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
MARKS = ["pellets", "soil", "cone", "horn", "ash", "holes", "open_cone"]          # the same names in scripts/floor.js
TURN = {"north": 0, "west": 90, "south": 180, "east": -90}

def blob(im, r, cx, cy, rad, colours, thin=0.0):
    for x in range(16):
        for y in range(16):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** .5 / rad
            if d < 1 and r.random() > thin * d: im.putpixel((x, y), (*r.choice(colours), 255))
def burnt(im, r):                                                    # black from edge to edge, so that many make one clearing; a few grains still warm
    for x in range(16):
        for y in range(16):
            if r.random() < .93: im.putpixel((x, y), (*r.choice([(30, 28, 29), (38, 36, 37), (24, 22, 23), (46, 43, 43), (72, 69, 68)]), 255))
    for _ in range(4): im.putpixel((r.randrange(16), r.randrange(16)), (134, 56, 24, 255))
def paint(mark):
    r = random.Random(mark); im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    if mark == "pellets":                                             # pale grains, thick in the middle, a few rolled away
        pale = [(226, 204, 158), (207, 180, 130), (240, 224, 186), (178, 148, 100)]
        blob(im, r, 7.5, 6.5, 4.6, pale, .45); blob(im, r, 11, 10, 2.4, pale, .5)
        for _ in range(16): im.putpixel((r.randrange(1, 15), r.randrange(2, 15)), (*r.choice(pale), 255))
    if mark == "soil":
        blob(im, r, 7.5, 7.5, 6.8, [(46, 33, 24), (58, 42, 30), (36, 26, 20), (72, 53, 38)], .55)
        for _ in range(9): im.putpixel((r.randrange(1, 15), r.randrange(1, 15)), (58, 42, 30, 255))
    if mark == "cone":
        for x in range(4, 12):
            for y in range(5, 11):
                if ((x - 7.5) / 4.2) ** 2 + ((y - 7.5) / 2.9) ** 2 < 1: im.putpixel((x, y), (*((86, 56, 32) if (x + y) % 3 else (142, 98, 58)), 255))
    if mark == "open_cone":                                           # opened by the fire, on burnt ground
        burnt(im, r)
        for cx, cy in ((4.5, 4.5), (11, 8), (5.5, 12)):
            for x in range(16):
                for y in range(16):
                    if ((x - cx) / 3) ** 2 + ((y - cy) / 2.2) ** 2 < 1: im.putpixel((x, y), (*((112, 74, 42) if (x + y) % 3 else (184, 132, 80)), 255))
    if mark == "horn":
        for k, (x, y) in enumerate([(3, 11), (4, 10), (5, 9), (6, 8), (7, 7), (8, 7), (9, 6), (10, 6), (11, 5)]):
            for d in range(3 if k < 4 else 2): im.putpixel((x, y + d), ((38, 22, 18, 255), (92, 52, 34, 255), (60, 34, 24, 255))[d])
        blob(im, r, 11, 12, 2.4, [(74, 36, 24), (98, 50, 30)])
    if mark == "ash": burnt(im, r)
    if mark == "holes":                                               # round black holes with a pale rim, in a loose row
        for cx, cy in ((3, 6), (8, 9), (12, 5)):
            for x in range(cx - 2, cx + 3):
                for y in range(cy - 2, cy + 3):
                    d = (x - cx) ** 2 + (y - cy) ** 2
                    if d <= 2: im.putpixel((x, y), (14, 9, 7, 255))
                    elif d <= 5: im.putpixel((x, y), (190, 156, 106, 255))
            if cy < 12: im.putpixel((cx, cy + 3), (214, 188, 140, 255))      # grains falling out
    im.save(f"{RP}/textures/blocks/qol_floor_{mark}.png")

def plate(name, origin, size, faces):
    posts.wj(f"{RP}/models/blocks/qol_floor_{name}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.qol_floor_{name}", "texture_width": 16, "texture_height": 16},
        "bones": [{"name": "root", "pivot": [0, 0, 0], "cubes": [{"origin": origin, "size": size, "uv": {f: {"uv": [0, 0], "uv_size": [16, 16]} for f in faces}}]}]}]})

def main():
    for m in MARKS: paint(m)
    plate("lying", [-8, 0.25, -8], [16, 0, 16], ("up", "down")); plate("hung", [-8, 0, -7.75], [16, 16, 0], ("north", "south"))
    skin = lambda m: {"*": {"texture": f"qol_floor_{m}", "render_method": "alpha_test"}}
    perms = [{"condition": f"q.block_state('qol:mark') == '{m}'", "components": {"minecraft:material_instances": skin(m)}} for m in MARKS]
    perms += [{"condition": f"q.block_state('qol:side') == '{s}'", "components": {"minecraft:geometry": "geometry.qol_floor_hung", "minecraft:transformation": {"rotation": [0, t, 0]},
               "minecraft:selection_box": {"origin": [-8, 0, -8], "size": [16, 16, 1]}}} for s, t in TURN.items()]
    posts.wj(f"{H}/blocks/floor_sign.json", {"format_version": "1.21.100", "minecraft:block": {
        "description": {"identifier": "qol:floor_sign", "states": {"qol:mark": MARKS, "qol:side": ["ground", *TURN]}},
        "components": {"minecraft:geometry": "geometry.qol_floor_lying", "minecraft:material_instances": skin("pellets"), "minecraft:collision_box": False, "minecraft:selection_box": {"origin": [-8, 0, -8], "size": [16, 1, 16]},
                       "minecraft:light_dampening": 0, "minecraft:destructible_by_mining": {"seconds_to_destroy": 0}, "minecraft:replaceable": {}, "minecraft:loot": "loot_tables/entities/empty.json", "minecraft:map_color": "#6b5138"},
        "permutations": perms}})
    p = f"{RP}/textures/terrain_texture.json"; atlas = posts.load(p)
    for m in MARKS: atlas["texture_data"][f"qol_floor_{m}"] = {"textures": f"textures/blocks/qol_floor_{m}"}
    posts.wj(p, atlas)
    p = f"{RP}/texts/en_US.lang"; key = "tile.qol:floor_sign.name"; rows = [l for l in open(p, encoding="utf-8").read().split("\n") if l.split("=")[0] != key and l.strip()]
    with open(p, "w", encoding="utf-8") as f: f.write("\n".join(rows + [f"{key}=Mark on the Floor"]) + "\n")
    print("floor made:", len(MARKS), "marks")

if __name__ == "__main__": main()
