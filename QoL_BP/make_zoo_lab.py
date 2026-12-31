#!/usr/bin/env python3
"""The zoo's performance hall (scripts/zoo_lab.js): the post's block and `qol:lab_board`, one row of the board that counts the frames of whoever looks at it.
Scripts cannot read the frame rate, but the client works out an entity's variables on every frame it draws: the row adds up query.delta_time while the script
names a column (qol:go 1 to 4: average, 5 to 8: longest frame), keeps the answers after (9) or shows the rate live (10); 0 clears the row. So each player reads the figures of their own device.
The figures are milliseconds a frame, in tenths: whole frames a second hide a third of a body, and two costs only add up in time. Run from QoL_BP."""
import json, os, random
from PIL import Image, ImageDraw
import make_t34 as posts
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f: json.dump(d, f, indent=1)

# qol:row picks the painted name; scripts/zoo_lab.js uses the same order (LABELS there, checked by tests/lab_test.mjs)
LABELS = ["NOW FPS", "MORE FACES", "MORE BOXES", "MORE BONES", "BONES STILL", "HOLES", "SOLID SKIN", "HEAVY CLIPS", "0 10 20 40", "FAR BODY", "BARE THINGS", "GROUPS", "BUSHES", "MAP ON", "ARRIVAL",
          "YOUR ANIMAL", "MS A FRAME", "THIS MANY"]
HEADS = {"MS A FRAME": ["OLD", "NEW", "NEW", "OLD"], "THIS MANY": ["5", "10", "20", "40"]}      # what stands over the four columns
TEXEL, TW, TH = .66, 160, 32                                # of a painted name, in 1/16 block; the texture
COLUMNS, FIRST, STEP = 4, 46, 14
W = FIRST + STEP * COLUMNS                                 # a row's width in 1/16 block

# ---- seven-segment digits: which digits light each bar
LIT = {"a": "02356789", "b": "01234789", "c": "013456789", "d": "0235689", "e": "0268", "f": "045689", "g": "2345689"}
BIG = 0.8
BAR = {k: tuple(v * BIG for v in b) for k, b in {"a": (0, 6, 3.6, 0.9), "g": (0, 3.05, 3.6, 0.9), "d": (0, 0.1, 3.6, 0.9), "f": (0, 3.6, 0.9, 3.2), "b": (2.7, 3.6, 0.9, 3.2), "e": (0, 0.3, 0.9, 3.2), "c": (2.7, 0.3, 0.9, 3.2)}.items()}
PLACES = [(f"c{k + 1}{d}", FIRST + STEP * k + x) for k in range(COLUMNS) for d, x in (("h", 1), ("t", 4.4), ("o", 9))]      # hundreds, tens, ones of each column; the point goes before the last
POINT = 7.65
PATCH = {k: [1 + 4 * (k in (2, 3)), 25] for k in range(1, COLUMNS + 1)}                       # the two columns in the middle, where something is changed, have another colour

def flat(x, y, w, h, uv, size, z=-0.6):
    """A flat piece on the front (-z); x counts from the reader's left. No copy for the back: this material draws both sides, so it would shine through."""
    return [{"origin": [round(x - W / 2, 3), y, z], "size": [w, h, 0], "uv": {"north": {"uv": uv, "uv_size": size}}}]

def geometry():
    """Each row brings its own black ground, so that the board can be read wherever it hangs."""
    bones = [{"name": "text", "pivot": [0, 0, 0], "cubes": flat(0, 0, W, 7.92, [13, 25], [2, 2], -0.3) + flat(0, 0.8, round(68 * TEXEL, 3), round(8 * TEXEL, 3), [0, 0], [68, 8]) + flat(FIRST, 0.8, W - FIRST, round(8 * TEXEL, 3), [0, 9], [round((W - FIRST) / TEXEL, 3), 8])}]
    for name, x in PLACES:
        for bar, (bx, by, bw, bh) in BAR.items():
            bones.append({"name": f"{name}{bar}", "parent": "text", "pivot": [0, 0, 0], "cubes": flat(x + bx, round(by + 0.3, 3), round(bw, 3), round(bh, 3), PATCH[int(name[1])], [2, 2])})
    for k in range(1, COLUMNS + 1): bones.append({"name": f"c{k}p", "parent": "text", "pivot": [0, 0, 0], "cubes": flat(FIRST + STEP * (k - 1) + POINT, 0.4, 0.9, 0.9, PATCH[k], [2, 2])})
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_lab_board", "texture_width": TW, "texture_height": TH,
        "visible_bounds_width": 8, "visible_bounds_height": 2, "visible_bounds_offset": [0, 0.3, 0]}, "bones": bones}]}

def shown(name, bar):
    v = f"v.lab_{name}"
    return f"{v} < 10 && " + " && ".join(f"{v} != {d}" for d in "0123456789" if d not in LIT[bar])

COL = range(1, COLUMNS + 1)
STAY, LIVE, ENOUGH = 9, 10, 3                               # qol:go; seconds before a figure is written: a cell that stays dark was not measured
# A state can be over before the client hears of it, so nothing waits for one: the count starts anew at any change, and a column is written while it is measured.
FRAME = ["v.lab_go = q.property('qol:go');", "v.lab_d = q.delta_time > 0 && q.delta_time < 2 ? q.delta_time : 0;",
         "v.lab_n = v.lab_go == v.lab_was ? v.lab_n + (v.lab_d > 0 ? 1 : 0) : 0;", "v.lab_t = v.lab_go == v.lab_was ? v.lab_t + v.lab_d : 0;", "v.lab_top = v.lab_go == v.lab_was ? math.max(v.lab_top, v.lab_d) : 0;", "v.lab_was = v.lab_go;",
         "v.lab_ease = v.lab_ease + (v.lab_d > 0 ? (v.lab_d - v.lab_ease) * 0.04 : 0);",
         "v.lab_ms = v.lab_go > 4 ? v.lab_top * 1000 : v.lab_t * 1000 / math.max(v.lab_n, 1);"]
for k in COL:
    FRAME += [f"v.lab_c{k} = v.lab_go == 0 ? -1 : (v.lab_t > {ENOUGH} && (v.lab_go == {k} || v.lab_go == {k + 4}) ? v.lab_ms : {f'(v.lab_go == {LIVE} ? 1 / math.max(v.lab_ease, 0.001) : v.lab_c{k})' if k == 1 else f'v.lab_c{k}'});",
              f"v.lab_c{k}p = v.lab_c{k} >= 0 && v.lab_c{k} < 99.95 ? 1 : 0;",
              f"v.lab_x = v.lab_c{k} < 0 ? -1 : (v.lab_c{k}p == 1 ? math.round(v.lab_c{k} * 10) : math.min(999, math.round(v.lab_c{k})));",                                # 23.4 is written as 234 and a point; from 100 on there is no point
              f"v.lab_c{k}h = v.lab_x < 100 ? 10 : math.floor(v.lab_x / 100);", f"v.lab_c{k}t = v.lab_x < 10 ? 10 : math.mod(math.floor(v.lab_x / 10), 10);", f"v.lab_c{k}o = v.lab_x < 0 ? 10 : math.mod(v.lab_x, 10);"]
START = ["v.lab_n = 0;", "v.lab_t = 0;", "v.lab_top = 0;", "v.lab_was = 0;", "v.lab_ease = 0.0166;", "v.lab_go = 0;", "v.lab_ms = 0;", "v.lab_x = -1;"] + [f"v.lab_c{k} = -1;" for k in COL] + [f"v.lab_c{k}p = 0;" for k in COL] + [f"v.lab_{name} = 10;" for name, _ in PLACES]

def board():
    prop = lambda top: {"type": "int", "range": [0, top], "default": 0, "client_sync": True}
    wj(f"{H}/entities/lab_board.json", {"format_version": "1.21.0", "minecraft:entity": {
        "description": {"identifier": "qol:lab_board", "is_spawnable": False, "is_summonable": True, "is_experimental": False, "properties": {"qol:row": prop(len(LABELS) - 1), "qol:go": prop(LIVE)}},
        "components": {"minecraft:type_family": {"family": ["qol_board"]}, "minecraft:collision_box": {"width": 0.01, "height": 0.01}, "minecraft:physics": {"has_gravity": False, "has_collision": False},
            "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": False}]}, "minecraft:persistent": {}}}})
    wj(f"{RP}/models/entity/qol_lab_board.geo.json", geometry())
    wj(f"{RP}/render_controllers/qol_lab_board.json", {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_lab_board": {
        "arrays": {"textures": {"Array.names": [f"Texture.t{i}" for i in range(len(LABELS))]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}],
        "textures": ["Array.names[q.property('qol:row')]"], "part_visibility": [{"*": True}, *[{f"{n}{b}": shown(n, b)} for n, _ in PLACES for b in BAR], *[{f"c{k}p": f"v.lab_c{k}p > 0"} for k in COL]], "ignore_lighting": True}}})
    wj(f"{RP}/entity/lab_board.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:lab_board",
        "materials": {"default": "entity_alphatest"}, "textures": {f"t{i}": f"textures/entity/lab_board/{i}" for i in range(len(LABELS))}, "geometry": {"default": "geometry.qol_lab_board"},
        "scripts": {"initialize": START, "pre_animation": FRAME}, "render_controllers": ["controller.render.qol_lab_board"]}}})
    os.makedirs(f"{RP}/textures/entity/lab_board", exist_ok=True)
    for old in os.listdir(f"{RP}/textures/entity/lab_board"): os.remove(f"{RP}/textures/entity/lab_board/{old}")
    for i, name in enumerate(LABELS): paint(name).save(f"{RP}/textures/entity/lab_board/{i}.png")

FONT = {"A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110", "C": "01111 10000 10000 10000 10000 10000 01111",
        "D": "11110 10001 10001 10001 10001 10001 11110", "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
        "G": "01111 10000 10000 10011 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001", "I": "01110 00100 00100 00100 00100 00100 01110",
        "K": "10001 10010 10100 11000 10100 10010 10001", "V": "10001 10001 10001 10001 10001 01010 00100", "L": "10000 10000 10000 10000 10000 10000 11111", "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
        "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001",
        "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100", "U": "10001 10001 10001 10001 10001 10001 01110",
        "W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 10001 01010 00100 01010 10001 10001", "Y": "10001 10001 01010 00100 00100 00100 00100",
        "Z": "11111 00001 00010 00100 01000 10000 11111", "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
        "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110", "4": "10010 10010 10010 11111 00010 00010 00010",
        "5": "11111 10000 11110 00001 00001 10001 01110", "7": "11111 00001 00010 00100 00100 00100 00100", "8": "01110 10001 10001 01110 10001 10001 01110"}
def write(im, x, y, text, rgb):
    for n, letter in enumerate(text):
        for py, line in enumerate(FONT.get(letter, "").split()):
            for px, bit in enumerate(line):
                if bit == "1": im.putpixel((x + n * 6 + px, y + py), rgb + (255,))

AMBER, BLUE, GREY = (255, 196, 48), (120, 230, 255), (200, 204, 212)
def paint(name):
    im = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    write(im, 0, 0, name, BLUE if name == "NOW FPS" else GREY if name in HEADS else (255, 255, 255))
    for k, n in enumerate(HEADS.get(name, [])): write(im, round((STEP * k + 6.5) / TEXEL) - 3 * len(n), 9, n, BLUE if k in (1, 2) else AMBER)
    d = ImageDraw.Draw(im)
    for x, y, c in ((*PATCH[1], AMBER), (*PATCH[2], BLUE), (13, 25, (10, 10, 12))): d.rectangle([x - 1, y - 1, x + 2, y + 2], fill=c + (255,))
    return im

def gauge():
    """The post: a round dial on a stand, its needle in the red."""
    cube = posts.cube
    c = [cube(-5, 0, -3, 10, 1, 6, "dark"), cube(-1, 1, -1, 2, 3, 2, "steel")]
    for y, half in ((4, 4), (5, 6), (7, 7), (9, 7), (11, 6), (13, 4)):
        c.append(cube(-half, y, -2, half * 2, 1 if y in (4, 13) else 2, 4, "dark"))
    c += [cube(-5, 6, -2.3, 10, 6, 0.3, "white"), cube(-4, 12, -2.3, 8, 1, 0.3, "white")]
    c += [cube(x, y, -2.5, 1.4, 1.4, 0.2, k) for x, y, k in ((-4.6, 7, "green"), (-3.8, 9.6, "green"), (-1.6, 11.2, "gold"), (0.8, 11.2, "gold"), (2.6, 9.6, "red"), (3.4, 7, "red"))]
    return c + [cube(0, 7, -2.7, 1, 1, 0.2, "dark"), cube(0.7, 7.8, -2.7, 1, 1, 0.2, "red"), cube(1.5, 8.6, -2.7, 1, 1, 0.2, "red"), cube(-0.7, 6.3, -2.8, 1.4, 1.4, 0.3, "dark")]

def bush():
    """The cheapest plant there is, two crossed plates, for the row that asks what blocks cost: only the test places it."""
    plate = lambda turn: {"origin": [-8, 0, 0], "size": [16, 16, 0], "pivot": [0, 0, 0], "rotation": [0, turn, 0], "uv": {f: {"uv": [0, 0], "uv_size": [16, 16]} for f in ("north", "south")}}
    posts.wj(f"{RP}/models/blocks/qol_lab_bush.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_lab_bush", "texture_width": 16, "texture_height": 16}, "bones": [{"name": "root", "pivot": [0, 0, 0], "cubes": [plate(45), plate(-45)]}]}]})
    r = random.Random(5); im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for _ in range(9):
        x, lean = r.uniform(5, 11), r.uniform(-.45, .45)
        for y in range(r.randint(8, 15)):
            for q in ({0, r.choice((-1, 1))} if y % 3 else {0}): im.putpixel((int(max(0, min(15, x + lean * y + q))), 15 - y), (r.randint(70, 104), r.randint(108, 146), r.randint(48, 66), 255))
    im.save(f"{RP}/textures/blocks/qol_lab_bush.png")
    posts.wj(f"{H}/blocks/lab_bush.json", {"format_version": "1.21.100", "minecraft:block": {"description": {"identifier": "qol:lab_bush"}, "components": {"minecraft:geometry": "geometry.qol_lab_bush", "minecraft:material_instances": {"*": {"texture": "qol_lab_bush", "render_method": "alpha_test"}},
        "minecraft:collision_box": False, "minecraft:light_dampening": 0, "minecraft:random_offset": {k: {"range": {"min": -4, "max": 4}, "steps": 9} for k in "xz"}, "minecraft:map_color": "#5a7a3a"}}})
    p = f"{RP}/textures/terrain_texture.json"; atlas = posts.load(p); atlas["texture_data"]["qol_lab_bush"] = {"textures": "textures/blocks/qol_lab_bush"}; posts.wj(p, atlas)

def main():
    board(); posts.block("qol_lab_post", gauge(), "#2c2e36")
    bush(); names = {"tile.qol:lab_post.name": "Performance Post", "tile.qol:lab_bush.name": "Test Bush", "entity.qol:lab_board.name": "Performance Board"}
    p = f"{RP}/texts/en_US.lang"; rows = [l for l in open(p, encoding="utf-8").read().split("\n") if l.split("=")[0] not in names and l.strip()]
    with open(p, "w", encoding="utf-8") as f: f.write("\n".join(rows + [f"{k}={v}" for k, v in names.items()]) + "\n")
    print("lab made:", len(LABELS), "names,", len(PLACES) * len(BAR), "bars a row")

if __name__ == "__main__":
    main()
