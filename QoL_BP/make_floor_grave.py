#!/usr/bin/env python3
"""The small dead animal of the grave (scripts/floor_grave.js): one block, `qol:floor_carcass`. Run from QoL_BP, after make_floor.py and before make_zoo.py.
qol:deep is how far it has sunk (0 to 3), qol:turn which way it lies. `make_floor_grave.py curled` writes the outline that was turned down, to compare."""
import json, os, random, sys
from PIL import Image
from make_floor import H, RP, posts
BLOCK, DEEP, SINK = "qol:floor_carcass", 4, (0, 1, 2, 3)                # pixels under the ground at each step
# where each skin lies in the picture of 32 x 32: x, y, side
SKIN = {"back": (0, 0, 16), "belly": (16, 0, 8), "leg": (24, 0, 8), "soil": (0, 16, 16), "leaf": (16, 16, 4), "leaf2": (20, 16, 4), "dark": (24, 8, 8)}

def paint(path):
    r = random.Random("carcass"); im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    def fill(skin, colours, holes=0.0):
        x0, y0, n = SKIN[skin]
        for x in range(n):
            for y in range(n):
                if r.random() >= holes: im.putpixel((x0 + x, y0 + y), (*r.choice(colours), 255))
    fill("back", [(150, 122, 94), (138, 110, 83), (161, 134, 106), (128, 101, 76)])
    for _ in range(26):                                                 # short strokes of hair, all one way
        x, y = r.randrange(0, 13), r.randrange(16); c = r.choice([(108, 84, 62), (174, 148, 120)])
        for k in range(3): im.putpixel((x + k, y), (*c, 255))
    fill("belly", [(190, 170, 142), (179, 158, 130), (200, 182, 156)]); fill("leg", [(104, 80, 60), (92, 70, 52), (116, 90, 68)]); fill("dark", [(70, 54, 42), (60, 46, 36)])
    fill("soil", [(46, 33, 24), (58, 42, 30), (36, 26, 20), (72, 53, 38)])
    for k, c in (("leaf", [(168, 112, 60), (146, 94, 48)]), ("leaf2", [(120, 76, 40), (150, 98, 50)])):
        fill(k, c); x0, y0, n = SKIN[k]
        for x, y in ((0, 0), (3, 0), (0, 3)): im.putpixel((x0 + x, y0 + y), (0, 0, 0, 0))
    im.save(path)

def cube(x, y, z, w, h, d, skin, up=None, turn=None, at=None):
    """x y z is the low corner. up: another skin for the upper side."""
    def side(name, a, b):
        x0, y0, n = SKIN[name]; a, b = min(max(a, 1), n), min(max(b, 1), n); return {"uv": [x0 + int(abs(x * 3 + z * 5) % (n - int(a) + 1)), y0 + int(abs(z * 3 + y) % (n - int(b) + 1))], "uv_size": [a, b]}
    c = {"origin": [x, y, z], "size": [w, h, d], "uv": {"north": side(skin, w, h), "south": side(skin, w, h), "east": side(skin, d, h), "west": side(skin, d, h), "up": side(up or skin, w, d)}}
    if turn: c["pivot"] = at or [x + w / 2, y, z + d / 2]; c["rotation"] = turn
    return c

def stretched():
    """On its side: a long flank, the head thrown back, four thin legs stiff to one side. No animal in particular."""
    return [cube(-4, 0, -3, 4, 3.5, 4, "back"), cube(0, 0, -3, 3.5, 3, 4, "back"), cube(-3, 0, 1, 6, 2, 1, "belly"), cube(-3.5, 3.5, -2.5, 2.5, 0.5, 3, "back"),
            cube(3, 0, -4, 3, 2.5, 3, "back", turn=[0, 28, 0], at=[3, 0, -2]), cube(6, 0, -3.5, 1.5, 1.5, 2, "belly", turn=[0, 28, 0], at=[3, 0, -2]), cube(3, 0, -5.5, 1, 1.5, 2.5, "leg", turn=[0, 40, 0], at=[4, 0, -4]),
            cube(-3.6, 0, 1.5, 1, 1, 5, "leg", turn=[0, -14, 0], at=[-3, 0, 1.5]), cube(-2, 0.8, 1.5, 1, 1, 4.5, "leg", turn=[0, 10, 0], at=[-1.5, 0, 1.5]),
            cube(1, 0, 1.5, 1, 1, 4, "leg", turn=[0, -6, 0], at=[1.5, 0, 1.5]), cube(2.4, 0.8, 1.2, 1, 1, 4, "leg", turn=[0, 20, 0], at=[2.5, 0, 1.5]),
            cube(-6.5, 0, -1.5, 3, 1, 1.5, "back", turn=[0, 18, 0], at=[-4, 0, -1])]
def curled():
    """Rolled up, nose to tail."""
    return [cube(-4, 0, -3, 7, 3.5, 6, "back"), cube(-3, 3.5, -2, 5, 0.5, 4, "back"), cube(1.5, 0, 1, 3, 2.5, 3.5, "back"), cube(-0.5, 0, 3, 2.5, 1.5, 1.5, "belly"), cube(-4.5, 0, 2, 4, 1.5, 2, "leg"), cube(-5, 0, -1, 1.5, 1.5, 4, "leg")]

def sunk(cubes, down):
    """The same body, lower: what would be under the ground is cut away. All its turns are about the upright, so a cut stays flat."""
    out = []
    for c in cubes:
        (x, y, z), (w, h, d) = c["origin"], c["size"]; top = y + h - down
        if top <= 0: continue
        low = max(0, y - down); n = json.loads(json.dumps(c)); n["origin"] = [x, low, z]; n["size"] = [w, top - low, d]
        for f in ("north", "south", "east", "west"): n["uv"][f]["uv_size"][1] = max(0.5, min(n["uv"][f]["uv_size"][1], top - low))
        out.append(n)
    return out
def rim(deep):
    """Turned crumbs at its side, and from half sunk the leaves that stand up round it."""
    r = random.Random(5); out = []
    for k in range((0, 5, 9, 11)[deep]):
        x, z = [(-6, -2), (5, 2), (0, -5), (-2, 5), (6, -2), (-6, 3), (3, 5), (-4, -5), (5, -5), (-7, 0), (2, -6)][k]; out.append(cube(x, 0, z, 1 + r.randrange(2), 0.5 + 0.5 * (k % 2), 1 + r.randrange(2), "soil"))
    if deep >= 2:
        for k, (x, z, turn) in enumerate([(-7, -7, 45), (-2, -8, 0), (4, -7, -45), (5.5, -1.5, -90), (4, 4, -135), (-1.5, 5, 180), (-7, 4, 135), (-8, -2, 90)]):
            n = "leaf2" if k % 2 else "leaf"; x0, y0, s = SKIN[n]; face = {"uv": [x0, y0], "uv_size": [s, s]}
            out.append({"origin": [x, 0, z + 1.5], "size": [3.5, 3.5, 0], "pivot": [x + 1.75, 0, z + 1.5], "rotation": [-38 - 7 * (k % 3), turn, 0], "uv": {"north": face, "south": face}})
    return out

def main(shape=stretched):
    paint(f"{RP}/textures/blocks/qol_floor_carcass.png")
    for k, down in enumerate(SINK):
        posts.wj(f"{RP}/models/blocks/qol_floor_carcass_{k}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.qol_floor_carcass_{k}", "texture_width": 32, "texture_height": 32},
            "bones": [{"name": "root", "pivot": [0, 0, 0], "cubes": sunk(shape(), down) + rim(k)}]}]})
    perms = [{"condition": f"q.block_state('qol:deep') == {k}", "components": {"minecraft:geometry": f"geometry.qol_floor_carcass_{k}"}} for k in range(1, DEEP)]
    perms += [{"condition": f"q.block_state('qol:turn') == {k}", "components": {"minecraft:transformation": {"rotation": [0, 90 * k, 0]}}} for k in range(1, 4)]
    earth = [f"minecraft:{n}" for n in ("grass_block", "podzol", "dirt", "coarse_dirt", "mycelium", "moss_block")]            # the same as EARTH in scripts/floor_grave.js
    posts.wj(f"{H}/blocks/floor_carcass.json", {"format_version": "1.21.100", "minecraft:block": {
        "description": {"identifier": BLOCK, "states": {"qol:deep": list(range(DEEP)), "qol:turn": [0, 1, 2, 3]}},
        "components": {"minecraft:geometry": "geometry.qol_floor_carcass_0", "minecraft:material_instances": {"*": {"texture": "qol_floor_carcass", "render_method": "alpha_test", "ambient_occlusion": False}},
                       "minecraft:collision_box": False, "minecraft:selection_box": {"origin": [-7, 0, -6], "size": [14, 3, 12]}, "minecraft:light_dampening": 0, "minecraft:destructible_by_mining": {"seconds_to_destroy": 0.2},
                       "minecraft:placement_filter": {"conditions": [{"allowed_faces": ["up"], "block_filter": earth}]},
                       "minecraft:replaceable": {}, "minecraft:loot": "loot_tables/entities/empty.json", "minecraft:map_color": "#8a6e53"},
        "permutations": perms}})
    p = f"{RP}/textures/terrain_texture.json"; atlas = posts.load(p); atlas["texture_data"]["qol_floor_carcass"] = {"textures": "textures/blocks/qol_floor_carcass"}; posts.wj(p, atlas)
    p = f"{RP}/texts/en_US.lang"; key = f"tile.{BLOCK}.name"; rows = [l for l in open(p, encoding="utf-8").read().split("\n") if l.split("=")[0] != key and l.strip()]
    with open(p, "w", encoding="utf-8") as f: f.write("\n".join(rows + [f"{key}=Small Dead Animal"]) + "\n")
    print("grave made:", len(shape()), "boxes in the body")

if __name__ == "__main__": main(curled if sys.argv[1:] == ["curled"] else stretched)
