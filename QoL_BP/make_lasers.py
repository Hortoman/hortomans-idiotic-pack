#!/usr/bin/env python3
"""2.17.0: LASER GUNS AND THE RETURN PAD (minerals: make_ores.py) (docs/LASER_GUNS.md). Items, recipes, the two block, hand models, icons. Run: python3 make_lasers.py"""
import json, os, random
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
def rj(p): return json.load(open(p))
def png(p, im): os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p)
# item id -> (name, shot colour, kind, metal for the recipe). 2.22.0: shotguns, postal shotguns, the Alien Blaster retired (scripts/lasergun.js swaps old ones for the iron gun)
METALS = {"iron": ("Iron", "green", "minecraft:iron_ingot", (214, 214, 214)), "copper": ("Copper", "blue", "minecraft:copper_ingot", (210, 120, 80)), "gold": ("Gold", "red", "minecraft:gold_ingot", (250, 210, 70))}
GUNS = {}
for m, (n, colour, ingot, tint) in METALS.items():
    GUNS[f"laser_gun_{m}"] = (f"{n} Laser Gun", colour, "gun", m)
    GUNS[f"laser_shotgun_{m}"] = (f"{n} Laser Shotgun", colour, "shotgun", m)
    GUNS[f"postal_shotgun_{m}"] = ("Is this a postal reference?", colour, "postal", m)
RGB = {"red": (230, 40, 40), "green": (60, 220, 80), "blue": (60, 140, 255)}
def recipe3(name, body, kind, extra_c=None):
    for suffix, fv, extra in (("", "1.21.60", {"unlock": [{"context": "AlwaysUnlocked"}]}), ("_b", "1.20.10", {"unlock": [{"context": "AlwaysUnlocked"}]}), ("_c", "1.12", {"priority": 0})):
        wj(f"{H}/recipes/qol_{name}{suffix}.json", {"format_version": fv, kind: {"description": {"identifier": f"qol:qol_{name}{suffix}"}, **body, **extra}})
# ---- items and recipes
def item(ident, icon, comps=None, category="equipment"):
    wj(f"{H}/items/{ident}.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:" + ident, "menu_category": {"category": category}},
        "components": {"minecraft:icon": {"textures": {"default": "qol_" + ident}}, **(comps or {})}}})
for g, (name, colour, kind, m) in GUNS.items():
    item(g, g, {"minecraft:max_stack_size": 1, "minecraft:hand_equipped": True, "minecraft:use_modifiers": {"use_duration": 3600.0, "movement_modifier": 1.0}}, "equipment" if kind != "postal" else "none")
    M = {"item": METALS[m][2]}; key = {"M": M, "R": {"item": "minecraft:redstone"}, "T": {"item": "qol:tantalum"}}
    if kind != "postal":
        recipe3(g, {"tags": ["crafting_table"], "pattern": ["MMM", "RT "] if kind == "gun" else ["MMM", "MRT"], "key": key, "result": {"item": "qol:" + g}}, "minecraft:recipe_shaped")
item("laser_blaster", "laser_gun_iron", {"minecraft:max_stack_size": 1}, "none")   # only so an old one is not deleted before the script swaps it
item("tantalum_nugget", "tantalum_nugget", category="items")
recipe3("tantalum_nugget", {"tags": ["crafting_table"], "ingredients": [{"item": "qol:tantalum"}], "result": {"item": "qol:tantalum_nugget", "count": 9}}, "minecraft:recipe_shapeless")
recipe3("tantalum_from_nuggets", {"tags": ["crafting_table"], "pattern": ["NNN", "NNN", "NNN"], "key": {"N": {"item": "qol:tantalum_nugget"}}, "result": {"item": "qol:tantalum"}}, "minecraft:recipe_shaped")
item("tantalum", "tantalum", category="items")
recipe3("return_pad", {"tags": ["crafting_table"], "pattern": ["TTT", "TRT", "TTT"], "key": {"T": {"item": "qol:tantalum"}, "R": {"item": "minecraft:redstone"}}, "result": {"item": "qol:return_pad"}}, "minecraft:recipe_shaped")
# ---- blocks
def block(ident, hard, colour):
    wj(f"{H}/blocks/{ident}.json", {"format_version": "1.21.60", "minecraft:block": {"description": {"identifier": "qol:" + ident, "menu_category": {"category": "construction"}},
        "components": {"minecraft:geometry": "minecraft:geometry.full_block", "minecraft:material_instances": {"*": {"texture": "qol_" + ident, "render_method": "opaque"}},
                       "minecraft:destructible_by_mining": {"seconds_to_destroy": hard}, "minecraft:destructible_by_explosion": {"explosion_resistance": 20}, "minecraft:map_color": colour}}})
block("return_pad", 1.5, "#4a5a78")
rnd = random.Random(7)
def noise(base, n=10): return tuple(max(0, min(255, c + rnd.randint(-n, n))) for c in base) + (255,)
pad = Image.new("RGBA", (16, 16))
for x in range(16):
    for y in range(16):
        r = max(abs(x - 7.5), abs(y - 7.5))
        pad.putpixel((x, y), noise((88, 104, 140), 5) if r > 6 else noise((40, 46, 66), 4) if r > 4 else (150, 230, 255, 255) if r > 3 or r < 1 else noise((60, 72, 100), 4))
png(RP + "/textures/blocks/qol_return_pad.png", pad)
# ---- the guns: boxes (origin, size, swatch); -z is forward. Swatches: 0 body, 1 grip, 2 shot colour, 3 metal, 4 cat fur, 5 cat stripe, 6 cat nose, 7 black
PARTS = {"gun": [((-1, -1, -5), (2, 2, 7), 0), ((-1, -3, 0), (2, 3, 2), 1), ((-.5, 1, -5), (1, 1, 7), 2), ((-.5, -.5, -6), (1, 1, 1), 2), ((-1.1, -.9, -4.4), (2.2, 1.8, .8), 3)],
         "shotgun": [((-1.25, -1, -4), (2.5, 2.2, 6), 0), ((-1.15, -.2, -11), (1.1, 1.1, 7), 0), ((.05, -.2, -11), (1.1, 1.1, 7), 0), ((-1, -1.5, -9), (2, 1.3, 4), 1), ((-1, -3.4, 0), (2, 2.6, 2), 1),
                     ((-.75, -2, 2), (1.5, 2.4, 3), 1), ((-.5, 1.2, -4), (1, .8, 6), 2), ((-.9, .1, -11.3), (.6, .6, .5), 2), ((.3, .1, -11.3), (.6, .6, .5), 2), ((-1.35, -1.1, -4.4), (2.7, 2.4, .8), 3)]}
# the cat, rear against the muzzle (z = -11), head forward
CAT = [((-2, -1.5, -18), (4, 4, 7), 4), ((-2.05, -1.55, -16.5), (4.1, 4.1, 1), 5), ((-2.05, -1.55, -14), (4.1, 4.1, 1), 5), ((-1.75, 0, -21.5), (3.5, 3.5, 3.5), 4), ((-1.75, 3.5, -20.5), (1, 1.2, 1), 5), ((.75, 3.5, -20.5), (1, 1.2, 1), 5),
       ((-1.2, 1.7, -21.6), (.7, .7, .2), 7), ((.5, 1.7, -21.6), (.7, .7, .2), 7), ((-.4, .8, -21.7), (.8, .5, .3), 6), ((-2, -4, -18), (1.2, 2.5, 1.2), 4), ((.8, -4, -18), (1.2, 2.5, 1.2), 4),
       ((-2.2, -3.2, -13), (1.2, 2, 1.4), 5), ((1, -3.2, -13), (1.2, 2, 1.4), 5), ((-.5, 2.5, -12.2), (1, 4, 1), 5)]
PARTS["postal"] = PARTS["shotgun"] + CAT
def swatches(colour, m): return [(58, 58, 68, 255), (32, 30, 36, 255), RGB[colour] + (255,), METALS[m][3] + (255,), (222, 140, 60, 255), (160, 90, 36, 255), (240, 150, 160, 255), (20, 16, 16, 255)]
FACES = ("north", "south", "east", "west", "up", "down")
def cubes_of(parts, dz=0): return [{"origin": [o[0], o[1], o[2] + dz], "size": list(s), "uv": {f: {"uv": [k * 2 + .5, .5], "uv_size": [1, 1]} for f in FACES}} for o, s, k in parts]
def geo(ident, bone):
    wj(f"{RP}/models/entity/{ident[9:]}.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [{"description": {"identifier": ident, "texture_width": 16, "texture_height": 2,
        "visible_bounds_width": 4, "visible_bounds_height": 3, "visible_bounds_offset": [0, 1, 0]}, "bones": [bone]}]})
for kind, parts in PARTS.items():
    ident = "geometry.qol_laser_gun" if kind == "gun" else f"geometry.qol_laser_{kind}"
    geo(ident, {"name": "gun", "pivot": [0, 0, 0], "binding": "q.item_slot_to_bone_name(context.item_slot)", "cubes": cubes_of(parts)})
geo("geometry.qol_cat_shot", {"name": "cat", "pivot": [0, 0, 0], "cubes": cubes_of(CAT, 16)})
wj(RP + "/animations/qol_laser_gun.animation.json", {"format_version": "1.8.0", "animations": {
    "animation.qol_laser_gun.first": {"loop": True, "bones": {"gun": {"rotation": [90, 60, -40], "position": [4, 10, 4], "scale": 1.4}}},
    "animation.qol_laser_gun.third": {"loop": True, "bones": {"gun": {"rotation": [90, 0, 0], "position": [0, 13, -3]}}}}})
wj(RP + "/render_controllers/qol_laser_gun.json", {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_laser_gun": {
   "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}}})
def strip(colour, m):
    tex = Image.new("RGBA", (16, 2), (0, 0, 0, 0))
    for k, c in enumerate(swatches(colour, m)): tex.paste(c, (k * 2, 0, k * 2 + 2, 2))
    return tex
for g, (name, colour, kind, m) in GUNS.items():
    png(f"{RP}/textures/attachable/qol_{g}.png", strip(colour, m))
    wj(f"{RP}/attachables/qol_{g}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": "qol:" + g,
       "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/attachable/qol_" + g}, "geometry": {"default": "geometry.qol_laser_gun" if kind == "gun" else f"geometry.qol_laser_{kind}"},
       "animations": {"first": "animation.qol_laser_gun.first", "third": "animation.qol_laser_gun.third"},
       "scripts": {"animate": [{"first": "context.is_first_person == 1.0"}, {"third": "context.is_first_person == 0.0"}]},
       "render_controllers": ["controller.render.qol_laser_gun"]}}})
    icon = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); body, grip, lit, metal = swatches(colour, m)[:4]
    def rect(x0, y0, x1, y1, c): icon.paste(c, (x0, y0, x1 + 1, y1 + 1))
    if kind == "gun":
        rect(3, 5, 13, 8, body); rect(9, 9, 11, 13, grip); rect(3, 4, 13, 4, lit); rect(1, 6, 2, 7, lit); rect(4, 7, 8, 7, grip); rect(12, 6, 12, 7, metal)
    else:
        x0 = 6 if kind == "postal" else 1
        rect(x0, 5, 12, 6, body); rect(x0, 8, 12, 8, body); rect(x0 + 1, 9, x0 + 4, 10, grip); rect(8, 5, 12, 9, body); rect(12, 8, 15, 11, grip); rect(9, 10, 10, 13, grip); rect(8, 4, 12, 4, lit); rect(10, 6, 10, 7, metal); rect(x0, 7, x0, 7, lit)
        if kind == "postal":
            fur, stripe = swatches(colour, m)[4:6]
            rect(2, 5, 6, 9, fur); rect(4, 5, 4, 9, stripe); rect(1, 3, 4, 6, fur); rect(1, 2, 1, 2, stripe); rect(4, 2, 4, 2, stripe); rect(2, 4, 2, 4, (20, 16, 16, 255)); rect(2, 10, 2, 11, fur); rect(5, 10, 5, 11, stripe); rect(6, 2, 6, 4, stripe)
    png(f"{RP}/textures/items/qol_{g}.png", icon)
ng = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
for x, y, c in [(7,5,2),(8,5,2),(6,6,2),(7,6,1),(8,6,1),(9,6,2),(5,7,1),(6,7,1),(7,7,1),(8,7,0),(9,7,0),(10,7,0),(5,8,0),(6,8,1),(7,8,0),(8,8,0),(9,8,0),(10,8,0),(6,9,0),(7,9,0),(8,9,0),(9,9,0),(7,10,0),(8,10,0)]:
    ng.putpixel((x, y), [(62, 80, 122, 255), (120, 146, 196, 255), (196, 214, 244, 255)][c])
png(RP + "/textures/items/qol_tantalum_nugget.png", ng)
# the cat that flies with a postal shot: a picture only, no health
png(RP + "/textures/entity/qol_cat_shot.png", strip("red", "iron"))
wj(H + "/entities/cat_shot.json", {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": "qol:cat_shot", "is_spawnable": False, "is_summonable": True, "is_experimental": False},
    "component_groups": {"qol:despawn": {"minecraft:instant_despawn": {}}},
    "components": {"minecraft:type_family": {"family": ["qol_thrown", "inanimate"]}, "minecraft:collision_box": {"width": 0.01, "height": 0.01}, "minecraft:physics": {"has_gravity": False, "has_collision": False},
        "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False},
        "minecraft:timer": {"looping": False, "time": 3.0, "time_down_event": {"event": "qol:despawn"}}},
    "events": {"qol:despawn": {"add": {"component_groups": ["qol:despawn"]}}}}})
wj(RP + "/entity/cat_shot.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:cat_shot",
    "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/entity/qol_cat_shot"}, "geometry": {"default": "geometry.qol_cat_shot"}, "render_controllers": ["controller.render.qol_laser_gun"]}}})
# the gun alien drops his blaster one death in four
wj(H + "/loot_tables/entities/alien_gun.json", {"pools": [{"rolls": 1, "conditions": [{"condition": "random_chance", "chance": 0.25}], "entries": [{"type": "item", "name": "qol:laser_gun_iron", "weight": 1}]}]})
# ---- textures and names
p = RP + "/textures/terrain_texture.json"; t = rj(p)
for b in ("return_pad",): t["texture_data"]["qol_" + b] = {"textures": "textures/blocks/qol_" + b}
wj(p, t)
p = RP + "/textures/item_texture.json"; t = rj(p)
t["texture_data"].pop("qol_laser_blaster", None)
for i in list(GUNS) + ["tantalum_nugget"]: t["texture_data"]["qol_" + i] = {"textures": "textures/items/qol_" + i}
t["texture_data"]["qol_laser_blaster"] = {"textures": "textures/items/qol_laser_gun_iron"}   # the retired blaster until it is swapped
wj(p, t)
names = {**{f"item.qol:{g}": v[0] for g, v in GUNS.items()}, "tile.qol:return_pad.name": "Martian Beacon", "item.qol:laser_blaster": "Alien Blaster (old)", "item.qol:tantalum_nugget": "Tantalum Nugget", "entity.qol:cat_shot.name": "Cat"}
p = RP + "/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")
print("lasers made")
