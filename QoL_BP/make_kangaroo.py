#!/usr/bin/env python3
"""2.20.0 THE KANGAROO (docs/KANGAROO.md): Mob Forge mobspec, pouch walls, the pouch dimension, spawn rules, names, and the design sheet. Run: python3 make_kangaroo.py
then: python3 mob_import.py mobspecs/kangaroo.mobspec.json"""
if __name__ == "__main__": __import__("guard").old(__file__)
import json, os, random
from PIL import Image
from make_mobs import Mob, swing, bob
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
def rj(p): return json.load(open(p))
# THREE LOOKS (the owner picks; "red" is in the pack until then). Real box models with their own animations: design/kangaroo_preview.py draws exactly these files.
LOOKS = {"red":   dict(fur=(176, 96, 52),   belly=(230, 196, 158), dark=(70, 42, 30), title="A  Red: lean, tall ears"),
         "grey":  dict(fur=(130, 122, 114), belly=(212, 206, 196), dark=(52, 48, 46), title="B  Grey: round, joey in the pouch"),
         "boxer": dict(fur=(150, 72, 40),   belly=(216, 172, 130), dark=(48, 28, 22), title="C  Boxer: huge arms, scowl")}
def build(look):
    L = LOOKS[look]; m = Mob("kangaroo", 128, 128, 31)
    grey, boxer = look == "grey", look == "boxer"
    def c(o, s, col="fur", ov=()): return dict(o=o, s=s, kw=dict(base=L[col]), overlay=list(ov))
    def face(rows, **pal): return dict(face="front", rows=rows, pal={k: L[v] if isinstance(v, str) else v for k, v in pal.items()})
    w = 2 if grey else 0
    m.bone("torso", None, [0, 14, 3], [c([-6 - w, 9, -2], [12 + 2 * w, 11 + w, 10 + w]),                      # rump
        c([-5 - w, 17, -5 - w], [10 + 2 * w, 8, 9 + w]),                                                       # middle, leaning forward
        c([-5 - (2 if boxer else w), 23, -7], [10 + 2 * (2 if boxer else w), 8 if boxer else 7, 8]),            # chest
        c([-4, 11, -3 - w], [8, 8, 1], "belly"), c([-4, 18, -6 - w], [8, 7, 1], "belly"),
        c([-4.5, 17, -6.5 - w], [9, 1.5, 2], "dark"),                                                           # pouch lip
        c([-2.5, 29, -8], [5, 6, 5])], walk="bob")                                                              # neck
    eyes = face(["........", "KKK..KKK" if boxer else "........", ".KW..WK.", ".KK..KK."], K=(20, 12, 10), W=(240, 236, 228))
    ear = 5 if grey else 8
    m.bone("head", "torso", [0, 34, -6], [c([-4, 33, -11], [8, 7, 8], ov=[eyes]), c([-2.5, 33, -15], [5, 4, 4], "belly"), c([-1.5, 35.5, -15.5], [3, 1.5, 1], "dark")], walk="head")
    for sd, nm in ((-1, "earR"), (1, "earL")):
        x = -4 if sd < 0 else 1.5
        m.bone(nm, "head", [x + 1.25, 40, -5], [c([x, 40, -6], [2.5, ear, 1.5]), c([x + 0.5, 41, -6.2], [1.5, ear - 2, 0.5], "belly")])
    a = 6 if boxer else 3
    for sd, nm, role in ((-1, "armR", "armA"), (1, "armL", "armB")):
        x = (-5 - a - w) if sd < 0 else 5 + w
        if boxer: cubes = [c([x, 20, -7], [a, 10, 6]), c([x + 0.5, 15, -11], [a - 1, 6, 6]), c([x, 13, -14], [a, 5, 5], "dark")]     # upper arm, forearm, fist
        else: cubes = [c([x, 21, -6], [a, 8, 3]), c([x, 17, -10], [a, 5, 3]), c([x, 16, -12], [a, 2, 3], "dark")]
        m.bone(nm, "torso", [sd * 6, 28, -4], cubes, walk=role)
    for sd, nm, role in ((-1, "legR", "legA"), (1, "legL", "legB")):
        x = (-9 - w) if sd < 0 else 5 + w
        m.bone(nm, "torso", [sd * 6, 15, 3], [c([x, 7, -1], [4, 11, 9]), c([x + 0.5, 2, 3], [3, 6, 3]), c([x, 0, -9], [4, 2, 15]), c([x + 0.5, 0, -11], [3, 1, 2], "dark")], walk=role)
    m.bone("tail", "torso", [0, 13, 8], [c([-3 - w / 2, 9, 7], [6 + w, 6, 6]), c([-2.5, 6, 12], [5, 5, 6]), c([-2, 3, 17], [4, 4.5, 6]), c([-1.5, 1, 22], [3, 3.5, 7]), c([-1.5, 0, 28], [3, 2.5, 7]), c([-1.5, 0, 35], [3, 2, 2], "dark")], walk="tail")
    if grey:   # a joey peeking out of the pouch
        m.bone("joey", "torso", [0, 17, -8], [c([-2.5, 17, -11], [5, 5, 4], ov=[face([".....", ".K.K."], K=(20, 12, 10))]), c([-1.5, 17, -13], [3, 2, 2], "belly"), c([-2.5, 22, -9], [1.5, 3, 1]), c([1, 22, -9], [1.5, 3, 1])])
    return m
def wave(rows): return {k: v for k, v in rows}
def idle(look):
    """standing still: breathing, a look round, ear flicks, tail sway; the boxer shadow-boxes, the joey bobs"""
    b = {"torso": {"position": wave((("0.0", [0, 0, 0]), ("1.0", [0, 0.6, 0]), ("2.0", [0, 0, 0]), ("3.0", [0, 0.6, 0]), ("4.0", [0, 0, 0])))},
         "head": {"rotation": wave((("0.0", [0, 0, 0]), ("1.0", [0, 22, 0]), ("1.8", [0, 22, 0]), ("2.6", [6, -22, 0]), ("3.4", [0, -22, 0]), ("4.0", [0, 0, 0])))},
         "earR": {"rotation": wave((("0.0", [0, 0, 0]), ("0.5", [0, 0, 0]), ("0.65", [28, 0, 0]), ("0.8", [0, 0, 0]), ("4.0", [0, 0, 0])))},
         "earL": {"rotation": wave((("0.0", [0, 0, 0]), ("2.9", [0, 0, 0]), ("3.05", [28, 0, 0]), ("3.2", [0, 0, 0]), ("4.0", [0, 0, 0])))},
         "tail": {"rotation": wave((("0.0", [0, 0, 0]), ("1.0", [0, 7, 0]), ("3.0", [0, -7, 0]), ("4.0", [0, 0, 0])))}}
    if look == "boxer":
        for nm, t0 in (("armR", 0.0), ("armL", 0.4)):
            b[nm] = {"position": wave((("0.0", [0, 0, 0]), (f"{t0 + 2.0:.1f}", [0, 0, 0]), (f"{t0 + 2.2:.1f}", [0, 3, -7]), (f"{t0 + 2.4:.1f}", [0, 0, 0]), ("4.0", [0, 0, 0])))}
    if look == "grey": b["joey"] = {"position": wave((("0.0", [0, 0, 0]), ("1.5", [0, 0, 0]), ("2.0", [0, 2, 0]), ("3.0", [0, 2, 0]), ("3.5", [0, 0, 0]), ("4.0", [0, 0, 0])))}
    return {"loop": True, "animation_length": 4.0, "bones": b}
def sit(look):
    return {"loop": True, "bones": {"torso": {"position": [0, -5, 0]}, "legR": {"position": [0, 5, -2]}, "legL": {"position": [0, 5, -2]}, "armR": {"rotation": [-20, 0, 0]}, "armL": {"rotation": [-20, 0, 0]},
                                    "tail": {"position": [0, 4, 0]}, "head": {"position": [0, -1, 0]}}}
def spec(look="red"):
    m = build(look)
    hop = {"torso": bob(7), "legR": swing(38, 1), "legL": swing(38, 1), "armR": swing(14, -1), "armL": swing(14, -1), "tail": swing(16, -1), "earR": swing(12, -1), "earL": swing(12, -1), "head": swing(6, -1)}
    s = m.spec(hop, 0.7, dict(health=30, damage=0, speed=0.3, kh=2, kv=0.3, move="walk"))
    s["files"]["animation"]["animations"].update({"animation.qol_kangaroo.idle": idle(look), "animation.qol_kangaroo.sit": sit(look)})
    return s

def pouch_files():
    rnd = random.Random(5)
    def noise(base, n=14): k = rnd.randint(-n, n); return tuple(max(0, min(255, c + k)) for c in base) + (255,)
    wall = Image.new("RGBA", (16, 16))
    for x in range(16):
        for y in range(16): wall.putpixel((x, y), noise((88, 30, 30) if rnd.random() < 0.3 else (112, 42, 40)))
    door = wall.copy()
    for y in range(3, 14):
        half = 1 if y < 5 else 2 if y < 7 else 3
        for x in range(8 - half - 1, 8 + half + 1):
            edge = x in (8 - half - 1, 8 + half) or y == 3
            door.putpixel((x, y), (196, 128, 108, 255) if edge else (255, 236, 190, 255) if y > 6 else (240, 190, 140, 255))
    for name, im, title in (("pouch_wall", wall, "Pouch Wall"), ("pouch_exit", door, "Pouch Opening")):
        os.makedirs(RP + "/textures/blocks", exist_ok=True); im.save(f"{RP}/textures/blocks/qol_{name}.png")
        wj(f"{H}/blocks/{name}.json", {"format_version": "1.21.60", "minecraft:block": {"description": {"identifier": "qol:" + name, "menu_category": {"category": "none"}},
            "components": {"minecraft:geometry": "minecraft:geometry.full_block", "minecraft:material_instances": {"*": {"texture": "qol_" + name, "render_method": "opaque"}},
                "minecraft:destructible_by_mining": False, "minecraft:destructible_by_explosion": False, "minecraft:light_emission": 9, "minecraft:map_color": "#702a28"}}})
        p = RP + "/textures/terrain_texture.json"; t = rj(p); t["texture_data"]["qol_" + name] = {"textures": "textures/blocks/qol_" + name}; wj(p, t)
    wj(H + "/dimensions/pouch.json", {"format_version": "1.26.50", "minecraft:dimension": {"description": {"identifier": "qol:pouch"}, "components": {
        "minecraft:dimension_height": {"min_y": 0, "height_range": 128}, "minecraft:generation": {"generator_type": "void"}, "minecraft:default_biome": {"biome": "qol:pouch"}}}})
    wj(H + "/biomes/pouch.biome.json", {"format_version": "1.21.110", "minecraft:biome": {"description": {"identifier": "qol:pouch"}, "components": {
        "minecraft:climate": {"temperature": 0.8, "downfall": 0.0, "snow_accumulation": [0.0, 0.0]}, "minecraft:tags": {"tags": ["qol_pouch"]}}}})
    wj(H + "/spawn_rules/kangaroo.json", {"format_version": "1.8.0", "minecraft:spawn_rules": {"description": {"identifier": "qol:kangaroo", "population_control": "animal"}, "conditions": [
        {"minecraft:spawns_on_surface": {}, "minecraft:spawns_on_block_filter": ["minecraft:grass_block", "minecraft:sand", "minecraft:red_sand"], "minecraft:brightness_filter": {"min": 7, "max": 15, "adjust_for_weather": False},
         "minecraft:weight": {"default": 8}, "minecraft:herd": {"min_size": 1, "max_size": 3},
         "minecraft:biome_filter": {"any_of": [{"test": "has_biome_tag", "value": "savanna"}, {"test": "has_biome_tag", "value": "desert"}, {"test": "has_biome_tag", "value": "mesa"}]}}]}})
    names = {"entity.qol:kangaroo.name": "Kangaroo", "item.spawn_egg.entity.qol:kangaroo.name": "Kangaroo Spawn Egg", "tile.qol:pouch_wall.name": "Pouch Wall", "tile.qol:pouch_exit.name": "Pouch Opening"}
    p = RP + "/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

if __name__ == "__main__":
    json.dump(spec(), open(os.path.join(H, "mobspecs", "kangaroo.mobspec.json"), "w"))
    for look in ("grey", "boxer"): json.dump(spec(look), open(os.path.join(H, "design", f"kangaroo_{look}.mobspec.json"), "w"))
    pouch_files(); print("kangaroo made")
