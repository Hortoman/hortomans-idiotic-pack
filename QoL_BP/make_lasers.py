#!/usr/bin/env python3
"""2.17.0: LASER GUNS, COLTAN, TANTALUM, THE RETURN PAD (docs/LASER_GUNS.md). Items, recipes, the two blocks, shot entities, hand models, icons. Run: python3 make_lasers.py"""
import json, os, random
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
def rj(p): return json.load(open(p))
def png(p, im): os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p)
# item id -> (name, shot colour, damage in half hearts, metal for the recipe)
GUNS = {"laser_blaster": ("Alien Blaster", "red", 1, None), "laser_gun_iron": ("Iron Laser Gun", "green", 2, "minecraft:iron_ingot"),
        "laser_gun_copper": ("Copper Laser Gun", "blue", 4, "minecraft:copper_ingot"), "laser_gun_gold": ("Gold Laser Gun", "red", 3, "minecraft:gold_ingot")}
SHOT = {"laser_blaster": "shot_blaster", "laser_gun_iron": "shot_iron", "laser_gun_copper": "shot_copper", "laser_gun_gold": "shot_gold"}
RGB = {"red": (230, 40, 40), "green": (60, 220, 80), "blue": (60, 140, 255)}
def recipe3(name, body, kind, extra_c=None):
    for suffix, fv, extra in (("", "1.21.60", {"unlock": [{"context": "AlwaysUnlocked"}]}), ("_b", "1.20.10", {"unlock": [{"context": "AlwaysUnlocked"}]}), ("_c", "1.12", {"priority": 0})):
        wj(f"{H}/recipes/qol_{name}{suffix}.json", {"format_version": fv, kind: {"description": {"identifier": f"qol:qol_{name}{suffix}"}, **body, **extra}})
# ---- items and recipes
def item(ident, icon, comps=None, category="equipment"):
    wj(f"{H}/items/{ident}.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:" + ident, "menu_category": {"category": category}},
        "components": {"minecraft:icon": {"textures": {"default": "qol_" + ident}}, **(comps or {})}}})
for g, (name, colour, dmg, metal) in GUNS.items():
    item(g, g, {"minecraft:max_stack_size": 1, "minecraft:hand_equipped": True, "minecraft:cooldown": {"category": "qol_laser_gun", "duration": 0.5}})
    if metal:
        recipe3(g, {"tags": ["crafting_table"], "pattern": ["MMM", "RT "], "key": {"M": {"item": metal}, "R": {"item": "minecraft:redstone"}, "T": {"item": "qol:tantalum"}}, "result": {"item": "qol:" + g}}, "minecraft:recipe_shaped")
item("tantalum", "tantalum", category="items")
recipe3("return_pad", {"tags": ["crafting_table"], "pattern": ["TTT", "TRT", "TTT"], "key": {"T": {"item": "qol:tantalum"}, "R": {"item": "minecraft:redstone"}}, "result": {"item": "qol:return_pad"}}, "minecraft:recipe_shaped")
recipe3("tantalum", {"tags": ["furnace", "blast_furnace"], "input": "qol:coltan_ore", "output": "qol:tantalum"}, "minecraft:recipe_furnace")
# ---- blocks
def block(ident, hard, colour):
    wj(f"{H}/blocks/{ident}.json", {"format_version": "1.21.60", "minecraft:block": {"description": {"identifier": "qol:" + ident, "menu_category": {"category": "construction"}},
        "components": {"minecraft:geometry": "minecraft:geometry.full_block", "minecraft:material_instances": {"*": {"texture": "qol_" + ident, "render_method": "opaque"}},
                       "minecraft:destructible_by_mining": {"seconds_to_destroy": hard}, "minecraft:destructible_by_explosion": {"explosion_resistance": 20}, "minecraft:map_color": colour}}})
block("coltan_ore", 2.0, "#6b4a3a"); block("return_pad", 1.5, "#4a5a78")
rnd = random.Random(7)
def noise(base, n=10): return tuple(max(0, min(255, c + rnd.randint(-n, n))) for c in base) + (255,)
ore = Image.new("RGBA", (16, 16))
for x in range(16):
    for y in range(16): ore.putpixel((x, y), noise((150, 82, 58)))
for cx, cy in ((3, 3), (11, 2), (7, 8), (13, 11), (3, 12), (9, 14)):
    for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0), (1, 1)):
        ore.putpixel(((cx + dx) % 16, (cy + dy) % 16), noise((44, 40, 48), 6))
    ore.putpixel((cx, cy), (170, 170, 196, 255))
png(RP + "/textures/blocks/qol_coltan_ore.png", ore)
pad = Image.new("RGBA", (16, 16))
for x in range(16):
    for y in range(16):
        r = max(abs(x - 7.5), abs(y - 7.5))
        pad.putpixel((x, y), noise((88, 104, 140), 5) if r > 6 else noise((40, 46, 66), 4) if r > 4 else (150, 230, 255, 255) if r > 3 or r < 1 else noise((60, 72, 100), 4))
png(RP + "/textures/blocks/qol_return_pad.png", pad)
ing = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
for y in range(5, 12):
    for x in range(2 + (11 - y) // 2, 14 - (y - 5) // 3):
        ing.putpixel((x, y), (196, 204, 226, 255) if y < 7 else (92, 98, 122, 255) if y > 9 else (138, 146, 172, 255))
png(RP + "/textures/items/qol_tantalum.png", ing)
# ---- the gun: the same parts as the gun in the alien's hand (body, grip, rail, muzzle), the rail and muzzle in the shot's colour
PARTS = [((-1, -1, -5), (2, 2, 7), 0), ((-1, -3, 0), (2, 3, 2), 1), ((-.5, 1, -5), (1, 1, 7), 2), ((-.5, -.5, -6), (1, 1, 1), 2)]   # origin, size, swatch
def swatches(colour): return [(58, 58, 68, 255), (32, 30, 36, 255), RGB[colour] + (255,)]
FACES = ("north", "south", "east", "west", "up", "down")
cubes = [{"origin": list(o), "size": list(s), "uv": {f: {"uv": [k * 2 + .5, .5], "uv_size": [1, 1]} for f in FACES}} for o, s, k in PARTS]
wj(RP + "/models/entity/qol_laser_gun.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_laser_gun", "texture_width": 8, "texture_height": 2,
   "visible_bounds_width": 2, "visible_bounds_height": 2, "visible_bounds_offset": [0, 1, 0]},
   "bones": [{"name": "gun", "pivot": [0, 0, 0], "binding": "q.item_slot_to_bone_name(context.item_slot)", "cubes": cubes}]}]})
wj(RP + "/animations/qol_laser_gun.animation.json", {"format_version": "1.8.0", "animations": {
    "animation.qol_laser_gun.first": {"loop": True, "bones": {"gun": {"rotation": [90, 60, -40], "position": [4, 10, 4], "scale": 1.4}}},
    "animation.qol_laser_gun.third": {"loop": True, "bones": {"gun": {"rotation": [90, 0, 0], "position": [0, 13, -3]}}}}})
wj(RP + "/render_controllers/qol_laser_gun.json", {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_laser_gun": {
   "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}}})
for g, (name, colour, dmg, metal) in GUNS.items():
    tex = Image.new("RGBA", (8, 2), (0, 0, 0, 0))
    for k, c in enumerate(swatches(colour)): tex.paste(c, (k * 2, 0, k * 2 + 2, 2))
    png(f"{RP}/textures/attachable/qol_{g}.png", tex)
    wj(f"{RP}/attachables/qol_{g}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": "qol:" + g,
       "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/attachable/qol_" + g}, "geometry": {"default": "geometry.qol_laser_gun"},
       "animations": {"first": "animation.qol_laser_gun.first", "third": "animation.qol_laser_gun.third"},
       "scripts": {"animate": [{"first": "context.is_first_person == 1.0"}, {"third": "context.is_first_person == 0.0"}]},
       "render_controllers": ["controller.render.qol_laser_gun"]}}})
    icon = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); body, grip, lit = swatches(colour)
    def rect(x0, y0, x1, y1, c): icon.paste(c, (x0, y0, x1 + 1, y1 + 1))
    rect(3, 5, 13, 8, body); rect(9, 9, 11, 13, grip); rect(3, 4, 13, 4, lit); rect(1, 6, 2, 7, lit); rect(4, 7, 8, 7, grip)
    if metal: rect(12, 6, 12, 7, {"laser_gun_iron": (214, 214, 214, 255), "laser_gun_copper": (210, 120, 80, 255), "laser_gun_gold": (250, 210, 70, 255)}[g])
    png(f"{RP}/textures/items/qol_{g}.png", icon)
    # the shot: the aliens' laser of that colour with its own id and damage
    s = SHOT[g]; e = rj(f"{H}/entities/laser_{colour}.json"); e["minecraft:entity"]["description"]["identifier"] = "qol:" + s
    e["minecraft:entity"]["components"]["minecraft:projectile"]["on_hit"]["impact_damage"]["damage"] = dmg; wj(f"{H}/entities/{s}.json", e)
    c = rj(f"{RP}/entity/laser_{colour}.entity.json"); c["minecraft:client_entity"]["description"]["identifier"] = "qol:" + s; wj(f"{RP}/entity/{s}.entity.json", c)
# the gun alien drops his blaster one death in four
wj(H + "/loot_tables/entities/alien_gun.json", {"pools": [{"rolls": 1, "conditions": [{"condition": "random_chance", "chance": 0.25}], "entries": [{"type": "item", "name": "qol:laser_blaster", "weight": 1}]}]})
# ---- textures and names
p = RP + "/textures/terrain_texture.json"; t = rj(p)
for b in ("coltan_ore", "return_pad"): t["texture_data"]["qol_" + b] = {"textures": "textures/blocks/qol_" + b}
wj(p, t)
p = RP + "/textures/item_texture.json"; t = rj(p)
for i in list(GUNS) + ["tantalum"]: t["texture_data"]["qol_" + i] = {"textures": "textures/items/qol_" + i}
wj(p, t)
names = {**{f"item.qol:{g}": v[0] for g, v in GUNS.items()}, "item.qol:tantalum": "Tantalum", "tile.qol:coltan_ore.name": "Coltan Ore", "tile.qol:return_pad.name": "Tantalum Return Pad"}
p = RP + "/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")
print("lasers made")
