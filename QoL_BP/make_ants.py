#!/usr/bin/env python3
"""2.24.0: HIS ants repaired (in the pack). Worker and soldier keep his proportions but get jointed legs that reach the ground, a texture big enough for the model
(the old one was not: legs and antennae had nothing painted on them), jaws that open. The queen keeps his exact shapes with painted plates, eyes, teeth, egg sacs.
Also writes the ant egg block. Run from QoL_BP: python3 make_ants.py"""
import base64, json, math, os, random, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import ants as A
from make_mobs import Mob
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
def png(p, data): open(p, "wb").write(base64.b64decode(data.split(",", 1)[1]))

def put(name, m, rest, anims):
    s = m.spec({}, 1.0, dict(health=8, damage=1, speed=0.25, move="walk"))
    s["files"]["geometry"] = A.geometry(m, rest); s["files"]["animation"] = {"format_version": "1.8.0", "animations": anims}
    wj(os.path.join(H, "mobspecs", f"{name}.mobspec.json"), s)
    wj(os.path.join(RP, "models", "entity", f"{name}.geo.json"), s["files"]["geometry"]); wj(os.path.join(RP, "animations", f"{name}.animation.json"), s["files"]["animation"])
    png(os.path.join(RP, "textures", "entity", f"qol_{name}.png"), s["texture"]["png"])
    return s

def workers():
    for kind, name, tex, T in (("worker", "worker_ant", 128, 0.6), ("soldier", "soldier_ant", 256, 0.9)):
        m, rest = A.ant(name, A.VARIANTS["a"], kind, "spiky", tex, seed=ord("a"))   # 2.26.0: he picked A, the red fire ants
        put(name, m, rest, {f"animation.qol_{name}.walk": A.walk(6, 24, T, 2 if kind == "worker" else 4), f"animation.qol_{name}.attack": A.bite(0.6)})

def queen():
    g = json.load(open(os.path.join(H, "design", "ants", "queen_original.geo.json")))["minecraft:geometry"][0]
    P = A.CLASSIC; S, hi, lo, J = P["skin"], P["hi"], P["lo"], P["joint"]
    m = Mob("ant_queen", 256, 256, 41); rest = {}
    for b in g["bones"]:
        cubes, extra = [], []
        for c in b.get("cubes", []):
            o, s = c["origin"], c["size"]; n = b["name"]
            col = J if n == "jaw" else S
            cubes.append(A.cube(o, s, col, A.plates(s, col, hi if n != "jaw" else (170, 120, 76), lo, 5 if max(s) > 10 else 4)))
            if n.startswith("body"):
                extra.append(A.cube([o[0] - 0.3, o[1] - 0.3, o[2] + s[2] - 1.5], [s[0] + 0.6, s[1] + 0.6, 1.5], J))           # amber ring between segments
                for sx in (o[0] - 0.45, o[0] + s[0] - 0.15):                                                               # egg sacs glowing through the sides
                    extra += [A.cube([sx, o[1] + 2 + (i % 2) * 2.5, o[2] + 2 + i * 3.6], [0.6, 2.6, 2.6], P["egg"]) for i in range(int((s[2] - 3) // 3.6))]
            if n.startswith("arm"): extra.append(A.cube([o[0] - 0.25, o[1] - 0.25, o[2] - 0.25], [s[0] + 0.5, 2, s[2] + 0.5], J))
            if n == "head":
                for ex in (o[0] - 0.3, o[0] + s[0] - 2.2): extra.append(A.cube([ex, o[1] + 1.6, o[2] - 0.3], [2.5, 2.5, 2.5], P["eye"]))
                for ex in (o[0] + 0.3, o[0] + s[0] - 1.5): extra.append(A.cube([ex, o[1] + 2.2, o[2] - 0.55], [1.2, 1.2, 0.3], (10, 8, 8)))
                extra += [A.cube([x, o[1] + s[1], o[2] + 2], [1.2, h, 1.2], (214, 164, 44)) for x, h in ((-3.4, 3), (-1.8, 4.5), (-0.6, 6), (0.6, 4.5), (2.2, 3))]
            if n == "jaw": extra += [A.cube([x, o[1] + s[1] - 0.2, o[2] - 0.2], [1, 1.2, 1], (236, 228, 206)) for x in (-3.5, -1.8, 0.8, 2.5)]
        m.bone(b["name"], b.get("parent"), b["pivot"], cubes + extra)
        r = b.get("rotation")
        if r: rest[b["name"]] = [r[0], r[1], -r[2]]     # he posed her in Mob Forge, which turns Z the other way from the game: this is what he saw
    k = A.keys; sn = A.S_; T = 3.0
    idle = {"body_segment2": {"position": k(T, lambda p: (0, 0.3 * sn(p), 0))}, "body_segment3": {"position": k(T, lambda p: (0, 0.5 * sn(p - 0.15), 0))},
            "body_segment4": {"rotation": k(T, lambda p: (6 * sn(p - 0.3), 5 * sn(p / 1), 0))}, "torso": {"rotation": k(T, lambda p: (2 * sn(p), 0, 0))},
            "head": {"rotation": k(T, lambda p: (3 * sn(2 * p), 18 * sn(p), 0))}, "jaw": {"rotation": k(T, lambda p: (7 * max(0, sn(3 * p)), 0, 0))},
            "arm_l": {"rotation": k(T, lambda p: (7 * sn(p), 0, 0))}, "arm_r": {"rotation": k(T, lambda p: (-7 * sn(p), 0, 0))}}
    T2 = 0.9; o = lambda p: math.sin(math.pi * p)
    attack = {"torso": {"rotation": k(T2, lambda p: (24 * o(p), 0, 0))}, "arm_l": {"rotation": k(T2, lambda p: (-95 * o(p), 0, 0))}, "arm_r": {"rotation": k(T2, lambda p: (-95 * o(p), 0, 0))},
              "jaw": {"rotation": k(T2, lambda p: (32 * o(p), 0, 0))}, "head": {"rotation": k(T2, lambda p: (-10 * o(p), 0, 0))}}
    put("ant_queen", m, rest, {"animation.qol_ant_queen.idle": {"loop": True, "animation_length": 3.0, "bones": idle}, "animation.qol_ant_queen.attack": {"loop": True, "animation_length": T2, "bones": attack}})
    p = os.path.join(RP, "entity", "ant_queen.entity.json"); d = json.load(open(p)); e = d["minecraft:client_entity"]["description"]
    e["animations"] = {"idle": "animation.qol_ant_queen.idle", "attack": "animation.qol_ant_queen.attack"}; e["scripts"] = {"animate": ["idle", {"attack": "query.property('qol:strike')"}]}; wj(p, d)
    p = os.path.join(H, "entities", "ant_queen.json"); d = json.load(open(p)); ent = d["minecraft:entity"]
    ent["description"]["properties"] = {"qol:strike": {"type": "bool", "default": False, "client_sync": True}}
    ent["components"]["minecraft:boss"] = {"name": "Ant Queen", "hud_range": 16, "should_darken_sky": False}; wj(p, d)

def egg():
    random.seed(11); T = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for x in range(32):
        for y in range(32):
            b = random.randint(-10, 10); T.putpixel((x, y), (236 + b // 2, 222 + b, 180 + b, 255) if random.random() > 0.06 else (176, 140, 86, 255))
    T.save(os.path.join(RP, "textures", "blocks", "qol_ant_egg.png"))
    icon = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for cx, cy in ((5, 10), (10, 11), (8, 6)):
        for x in range(16):
            for y in range(16):
                d = ((x - cx) / 3.0) ** 2 + ((y - cy) / 3.6) ** 2
                if d <= 1: icon.putpixel((x, y), (150, 120, 76, 255) if d > 0.68 else (240, 228, 190, 255))
        icon.putpixel((cx - 1, cy - 1), (255, 252, 236, 255))
    icon.save(os.path.join(RP, "textures", "items", "qol_ant_egg.png"))
    faces = {f: {"uv": [0, 0], "uv_size": [4, 4]} for f in ("north", "south", "east", "west", "up", "down")}
    bones = [{"name": "root", "pivot": [0, 0, 0]}]
    for i, (x, z) in enumerate(((-5, -4), (0, -5), (-3, 1), (2, 0)), 1):
        bones.append({"name": f"egg{i}", "parent": "root", "pivot": [x + 2, 0, z + 2], "cubes": [{"origin": [x, 0, z + 0.5], "size": [4, 5, 3], "uv": faces}, {"origin": [x + 0.5, 0, z], "size": [3, 5, 4], "uv": faces}, {"origin": [x + 0.8, 5, z + 0.8], "size": [2.4, 1.2, 2.4], "uv": faces}]})
    wj(os.path.join(RP, "models", "blocks", "ant_egg.geo.json"), {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_ant_egg", "texture_width": 32, "texture_height": 32}, "bones": bones}]})
    p = os.path.join(RP, "textures", "terrain_texture.json"); t = json.load(open(p)); t["texture_data"]["qol_ant_egg"] = {"textures": "textures/blocks/qol_ant_egg"}; wj(p, t)
    p = os.path.join(RP, "textures", "item_texture.json"); t = json.load(open(p)); t["texture_data"]["qol_ant_egg"] = {"textures": "textures/items/qol_ant_egg"}; wj(p, t)
    cell = json.load(open(os.path.join(H, "blocks", "larval_cell.json")))["minecraft:block"]["components"]
    wj(os.path.join(H, "blocks", "ant_egg.json"), {"format_version": "1.21.60", "minecraft:block": {
        "description": {"identifier": "qol:ant_egg", "menu_category": {"category": "nature"}, "states": {"qol:eggs": [1, 2, 3, 4]}},
        "components": {"minecraft:geometry": {"identifier": "geometry.qol_ant_egg", "bone_visibility": {f"egg{i}": f"q.block_state('qol:eggs') >= {i}" for i in range(1, 5)}},
            "minecraft:material_instances": {"*": {"texture": "qol_ant_egg", "render_method": "alpha_test"}}, "minecraft:collision_box": {"origin": [-5, 0, -5], "size": [10, 4, 10]},
            "minecraft:selection_box": {"origin": [-6, 0, -6], "size": [12, 7, 12]}, "minecraft:destructible_by_mining": {"seconds_to_destroy": 0.3}, "minecraft:light_dampening": 0,
            "minecraft:item_visual": {"geometry": "geometry.qol_ant_egg", "material_instances": {"*": {"texture": "qol_ant_egg", "render_method": "alpha_test"}}},
            "minecraft:loot": "loot_tables/blocks/larval_cell.json"}}})
    for name in ("blocks.json",):
        p = os.path.join(RP, name)
        if os.path.exists(p):
            d = json.load(open(p))
            if "qol:larval_cell" in d: d["qol:ant_egg"] = dict(d["qol:larval_cell"]); wj(p, d)
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.strip() and not l.startswith("tile.qol:ant_egg.")]
    open(p, "w").write("\n".join(L + ["tile.qol:ant_egg.name=Ant Egg"]) + "\n")

if __name__ == "__main__":
    workers(); queen(); egg(); print("ants made")
