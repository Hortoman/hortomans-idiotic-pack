#!/usr/bin/env python3
"""2.19.0 MARS MINERALS (docs/MARS.md): coltan ore (plain terracotta), raw coltan, the tantalum ingot, iron / gold / redstone ore in the four other terracottas. Run: python3 make_ores.py"""
import json, os, random
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
def rj(p): return json.load(open(p))
def png(p, im): os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p)
def recipe3(name, body):
    for suffix, fv, extra in (("", "1.21.60", {"unlock": {"context": "AlwaysUnlocked"}}), ("_b", "1.20.10", {"unlock": {"context": "AlwaysUnlocked"}}), ("_c", "1.12", {"priority": 0})):
        wj(f"{H}/recipes/qol_{name}{suffix}.json", {"format_version": fv, "minecraft:recipe_furnace": {"description": {"identifier": f"qol:qol_{name}{suffix}"}, "tags": ["furnace", "blast_furnace"], **body, **extra}})
# 2.20.0 (owner): ONE ore per colour: red = iron, cream (white terracotta) = gold, dark (brown) = redstone, plain = coltan. Vanilla-style flecks, drawn here (not Mojang's files).
CLAY = {"plain": ((152, 94, 68), "#98503c"), "red": ((143, 61, 47), "#8f3d2f"), "white": ((210, 178, 161), "#d2b2a1"), "brown": ((77, 51, 36), "#4d3324")}
rnd = random.Random(19)
def noise(base, n=3): d = rnd.randint(-n, n); return tuple(max(0, min(255, c + d)) for c in base) + (255,)
# h highlight, o mineral, s shaded side
MASK = {
 "iron": ["................", "..........hh....", "...hho....oos...", "..oooss.........", "...ss...........", "................", "......hho.......", ".....ooooss..hh.",
          "......sss....oos", ".hh.............", ".oos.......hh...", "..........oooss.", "....hho....ss...", "...oooss........", "....ss..........", "................"],
 "gold": ["................", "...hh.......h...", "..hooo.....hoo..", "..oos.......os..", "..........h.....", "......hh........", ".....hoooo......", "......oos....hh.",
          "..h.........hooo", ".hoo.........oss", "..os....h.......", ".......hoo......", "..........hh....", "....hh...hooos..", "...hoos...oss...", "................"],
 "redstone": ["................", "..ho......hoo...", "..os..h....os...", ".....hos........", ".h....s....h....", ".os.......hoo...", "......hh...s....", ".....hoos.....h.",
          "..h...s......ho.", ".hoo......h..s..", "..os.....hos....", "..........s.....", "...h..hoo....h..", "..hos..os...hos.", "...s.........s..", "................"],
 "coltan": ["................", ".......hho......", "..hh..ooooss....", ".hoos..sss......", "..os.........hh.", "............hoos", "....h........oss", "...hoo..hh......",
          "...oss.hooo.....", "........oos.....", ".hh.........h...", "hooos......hoo..", ".oss....hh..os..", ".......hoos.....", "........ss......", "................"]}
COL = {"iron": ((226, 192, 170), (196, 155, 126), (137, 103, 82)), "gold": ((255, 253, 170), (250, 210, 55), (178, 128, 22)),
       "redstone": ((255, 90, 90), (215, 12, 12), (122, 0, 0)), "coltan": ((168, 190, 232), (72, 86, 128), (32, 36, 56))}
def ore_png(path, base, kind):
    im = Image.new("RGBA", (16, 16)); m = MASK[kind]; hi, mid, lo = COL[kind]
    for y in range(16):
        for x in range(16):
            ch = m[y][x]
            if ch == ".":   # terracotta, with the soft shadow vanilla ores put under the mineral
                under = y > 0 and m[y - 1][x] != "."
                im.putpixel((x, y), noise(tuple(int(c * 0.78) for c in base) if under else base))
            else: im.putpixel((x, y), noise({"h": hi, "o": mid, "s": lo}[ch], 4))
    png(path, im)
ORES = {"red": ("iron", "Iron", "minecraft:raw_iron", 1, 1, "minecraft:iron_ingot"), "white": ("gold", "Gold", "minecraft:raw_gold", 1, 1, "minecraft:gold_ingot"),
        "brown": ("redstone", "Redstone", "minecraft:redstone", 4, 5, "minecraft:redstone")}
names, terrain, items = {}, {}, {}
# 2.41.0: tagged as pickaxe blocks, so better pickaxes and Efficiency mine them faster; hardness 3 as vanilla ores
TIER = {"iron": "stone", "coltan": "stone", "gold": "iron", "redstone": "iron"}
def block(ident, clay, kind, drop, lo, hi, title):
    fn = [{"function": "set_count", "count": {"min": lo, "max": hi}}] if hi > 1 else []
    wj(f"{H}/loot_tables/blocks/qol_{ident}.json", {"pools": [{"rolls": 1, "entries": [{"type": "item", "name": drop, "weight": 1, **({"functions": fn} if fn else {})}]}]})
    wj(f"{H}/blocks/{ident}.json", {"format_version": "1.26.20", "minecraft:block": {"description": {"identifier": "qol:" + ident, "menu_category": {"category": "nature"}},
        "components": {"minecraft:geometry": "minecraft:geometry.full_block", "minecraft:material_instances": {"*": {"texture": "qol_" + ident, "render_method": "opaque"}},
                       "minecraft:loot": f"loot_tables/blocks/qol_{ident}.json", "minecraft:destructible_by_mining": {"seconds_to_destroy": 3.0},
                       "minecraft:tags": ["minecraft:is_pickaxe_item_destructible", f"minecraft:{TIER[kind]}_tier_destructible"],
                       "minecraft:destructible_by_explosion": {"explosion_resistance": 6}, "minecraft:map_color": CLAY[clay][1]}}})
    ore_png(f"{RP}/textures/blocks/qol_{ident}.png", CLAY[clay][0], kind)
    terrain["qol_" + ident] = {"textures": "textures/blocks/qol_" + ident}
    names[f"tile.qol:{ident}.name"] = title
block("coltan_ore", "plain", "coltan", "qol:raw_coltan", 1, 1, "Coltan Ore")
recipe3("tantalum", {"input": "qol:coltan_ore", "output": "qol:tantalum"})
recipe3("tantalum_raw", {"input": "qol:raw_coltan", "output": "qol:tantalum"})
COLOUR = {"red": "Red", "white": "White", "brown": "Brown"}
for clay, (ore, title, drop, lo, hi, smelted) in ORES.items():
    ident = f"{clay}_terracotta_{ore}_ore"
    block(ident, clay, ore, drop, lo, hi, f"{COLOUR[clay]} Terracotta {title} Ore")
    recipe3(f"smelt_{ident}", {"input": "qol:" + ident, "output": smelted})
def item(ident, title):
    wj(f"{H}/items/{ident}.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:" + ident, "menu_category": {"category": "items"}},
        "components": {"minecraft:icon": {"textures": {"default": "qol_" + ident}}}}})
    items["qol_" + ident] = {"textures": "textures/items/qol_" + ident}; names["item.qol:" + ident] = title
def sprite(path, rows, pal):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".": im.putpixel((x, y), pal[ch] + (255,))
    png(path, im)
PAL = {"k": (34, 44, 74), "d": (70, 92, 140), "m": (110, 140, 196), "l": (160, 192, 240), "w": (220, 236, 255)}
item("tantalum", "Tantalum")   # an ingot, the vanilla way up, bluer
def ingot(path):   # the vanilla bar seen from the same angle: top face, front end, long side
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = {k: v + (255,) for k, v in PAL.items()}
    d.polygon([(1, 8), (9, 4), (14, 6), (6, 10)], fill=c["l"], outline=c["k"])
    d.polygon([(1, 8), (6, 10), (6, 13), (1, 11)], fill=c["m"], outline=c["k"])
    d.polygon([(6, 10), (14, 6), (14, 9), (6, 13)], fill=c["d"], outline=c["k"])
    d.line([(3, 8), (9, 5)], fill=c["w"]); d.line([(9, 5), (11, 6)], fill=c["w"])
    png(path, im)
ingot(f"{RP}/textures/items/qol_tantalum.png")
item("raw_coltan", "Raw Coltan")
sprite(f"{RP}/textures/items/qol_raw_coltan.png", [
    "................", "................", "......kkk.......", ".....kmllk......",
    "...kkkmmlkkk....", "..kwlkdmmkllk...", ".kwllmkddklmmk..", ".klmmmdkkmmmdk..",
    ".kdmmddkwllmdk..", "..kddkkwllmddk..", "...kkklmmmddk...", ".....kdmmddk....",
    "......kkkkk.....", "................", "................", "................"], PAL)
for f, add in ((RP + "/textures/terrain_texture.json", terrain), (RP + "/textures/item_texture.json", items)):
    t = rj(f); t["texture_data"].update(add); wj(f, t)
p = RP + "/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")
print("ores made:", len(terrain))
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
