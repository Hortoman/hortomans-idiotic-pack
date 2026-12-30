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
    """2.27.0: his pick, design/arthropods.py queen 2 (his model standing on six legs), no crown"""
    import arthropods as R
    s = json.load(open(R.queen("2", R.QUEENS["2"])))
    geo = s["files"]["geometry"]; d = geo["minecraft:geometry"][0]["description"]
    d.update(identifier="geometry.qol_ant_queen", visible_bounds_width=8, visible_bounds_height=6, visible_bounds_offset=[0, 2, 0]); s["name"] = "ant_queen"
    a = {k.split(".")[-1]: v for k, v in s["files"]["animation"]["animations"].items()}
    idle = dict(a["walk"], bones={k: v for k, v in a["walk"]["bones"].items() if not k.startswith("leg")})   # standing: legs planted
    legs = {f"leg{i}": {"rotation": [0, f"math.sin(query.modified_distance_moved * 110 + {0 if i in (0, 3, 4) else 180}) * 14", 0]} for i in range(6)}
    anims = {"format_version": "1.8.0", "animations": {"animation.qol_ant_queen.idle": idle, "animation.qol_ant_queen.attack": a["attack"], "animation.qol_ant_queen.walk": {"loop": True, "bones": legs}}}
    s["files"].update(animation=anims); s["stats"] = dict(health=150, damage=7, speed=0.12, move="walk")
    wj(os.path.join(H, "mobspecs", "ant_queen.mobspec.json"), s)
    wj(os.path.join(RP, "models", "entity", "ant_queen.geo.json"), geo); wj(os.path.join(RP, "animations", "ant_queen.animation.json"), anims)
    png(os.path.join(RP, "textures", "entity", "qol_ant_queen.png"), s["texture"]["png"])
    p = os.path.join(RP, "entity", "ant_queen.entity.json"); d = json.load(open(p)); e = d["minecraft:client_entity"]["description"]
    e["animations"] = {"idle": "animation.qol_ant_queen.idle", "walk": "animation.qol_ant_queen.walk", "attack": "animation.qol_ant_queen.attack"}; e["scripts"] = {"animate": ["idle", "walk", {"attack": "query.property('qol:strike')"}]}; wj(p, d)
    p = os.path.join(H, "entities", "ant_queen.json"); d = json.load(open(p)); ent = d["minecraft:entity"]
    ent["description"]["properties"] = {"qol:strike": {"type": "bool", "default": False, "client_sync": True}}
    ent["components"]["minecraft:boss"] = {"name": "Ant Queen", "hud_range": 16, "should_darken_sky": False}
    ent["components"]["minecraft:collision_box"] = {"width": 2.6, "height": 3.0}
    ent["components"].update({"minecraft:movement": {"value": 0.12}, "minecraft:navigation.walk": {"avoid_damage_blocks": True, "avoid_water": True},
        "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 1.0, "xz_dist": 6, "y_dist": 2, "interval": 60}, "minecraft:home": {"restriction_radius": 8}}); wj(p, d)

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
    # the three ants of today come from tools/small/source/ants_game.py; workers() and queen() would write the old bodies over them
    if "--old" in sys.argv: workers(); queen()
    egg(); print("ants made")
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
