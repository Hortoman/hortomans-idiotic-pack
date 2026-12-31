#!/usr/bin/env python3
"""2.17.0: LASER GUNS AND THE RETURN PAD (minerals: make_ores.py) (docs/LASER_GUNS.md). Items, recipes, the two block, hand models, icons. Run: python3 make_lasers.py"""
import json, os, random, sys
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
    GUNS[f"laser_rifle_{m}"] = (f"{n} Laser Assault Rifle", colour, "rifle", m)
    GUNS[f"postal_rifle_{m}"] = ("Is this still a postal reference?", colour, "postal_rifle", m)
PATTERN = {"gun": ["MMM", "RT "], "shotgun": ["MMM", "MRT"], "rifle": ["MMM", "TRT", "M  "]}
RGB = {"red": (230, 40, 40), "green": (60, 220, 80), "blue": (60, 140, 255)}
def recipe3(name, body, kind, extra_c=None):
    for suffix, fv, extra in (("", "1.21.60", {"unlock": {"context": "AlwaysUnlocked"}}), ("_b", "1.20.10", {"unlock": {"context": "AlwaysUnlocked"}}), ("_c", "1.12", {"priority": 0})):
        wj(f"{H}/recipes/qol_{name}{suffix}.json", {"format_version": fv, kind: {"description": {"identifier": f"qol:qol_{name}{suffix}"}, **body, **extra}})
# ---- items and recipes
def item(ident, icon, comps=None, category="equipment"):
    wj(f"{H}/items/{ident}.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:" + ident, "menu_category": {"category": category}},
        "components": {"minecraft:icon": {"textures": {"default": "qol_" + ident}}, **(comps or {})}}})
# damage of one bullet or pellet, and pellets: the same numbers as scripts/lasergun.js (guns_test compares them)
DAMAGE = {"gun": {"iron": 5, "gold": 6, "copper": 7}, "rifle": {"iron": 4, "gold": 5, "copper": 6}}; PELLET, PELLETS = 3, {"iron": 7, "gold": 8, "copper": 10}
def says(name, kind, m):
    """the blue line of a sword, but for each bullet: the real one (minecraft:damage) would also make the gun a club"""
    k = kind.replace("postal_", ""); return f"{name}\n\n\u00a7r\u00a79" + (f"+{DAMAGE[k][m]} Attack Damage per bullet\n\u00a7r\u00a77Bursts of 2" if k in DAMAGE else f"+{PELLET} Attack Damage per pellet\n\u00a7r\u00a77{PELLETS[m]} pellets, bursts of 2") + "\u00a7r"
for g, (name, colour, kind, m) in GUNS.items():
    item(g, g, {"minecraft:display_name": {"value": says(name, kind, m)}, "minecraft:max_stack_size": 1, "minecraft:hand_equipped": True, "minecraft:use_modifiers": {"use_duration": 3600.0, "movement_modifier": 1.0}}, "equipment" if kind in PATTERN else "none")
    M = {"item": METALS[m][2]}; key = {"M": M, "R": {"item": "minecraft:redstone"}, "T": {"item": "qol:tantalum"}}
    if kind in PATTERN:
        recipe3(g, {"tags": ["crafting_table"], "pattern": PATTERN[kind], "key": key, "result": {"item": "qol:" + g}}, "minecraft:recipe_shaped")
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
# ---- the guns: models and paint in design/held.py (2.87.0); one geometry a kind, one paint a metal
sys.path.insert(0, os.path.join(H, "design")); import held
SHEETS = {"gun": held.handgun(), "shotgun": held.shotgun(), "postal": held.shotgun(True), "rifle": held.rifle(), "postal_rifle": held.rifle(True), "cat": held.Sheet(4)}; held.the_cat(SHEETS["cat"], 16)
GLOW = {"red": "red", "green": "lime", "blue": "blue"}
LIT = {k: held.flash(SHEETS[k], k) for k in ("gun", "shotgun", "postal", "rifle", "postal_rifle")}
def geo(ident, sheet, bone, lit=None):
    cubes, W, Hh = sheet.cubes(); body = [{**bone, "cubes": cubes}] if lit is None else [bone, {"name": "kick", "parent": "gun", "pivot": [0, -1.5, 1.5], "cubes": cubes[:lit]}, {"name": "flash", "parent": "kick", "pivot": [0, 0, held.FLASH[kind]], "cubes": cubes[lit:]}]
    wj(f"{RP}/models/entity/{ident[9:]}.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [{"description": {"identifier": ident, "texture_width": W, "texture_height": Hh,
        "visible_bounds_width": 4, "visible_bounds_height": 3, "visible_bounds_offset": [0, 1, 0]}, "bones": body}]})
for kind in LIT: geo("geometry.qol_laser_gun" if kind == "gun" else f"geometry.qol_laser_{kind}", SHEETS[kind], {"name": "gun", "pivot": [0, 0, 0], "binding": "q.item_slot_to_bone_name(context.item_slot)"}, LIT[kind])
geo("geometry.qol_cat_shot", SHEETS["cat"], {"name": "cat", "pivot": [0, 0, 0]})
wj(RP + "/animations/qol_laser_gun.animation.json", {"format_version": "1.8.0", "animations": {
    "animation.qol_laser_gun.first": {"loop": True, "bones": {"gun": {"rotation": [90, 60, -40], "position": [4, 10, 4], "scale": 1.4}}},
    "animation.qol_laser_gun.third": {"loop": True, "bones": {"gun": {"rotation": [90, 0, 0], "position": [0, 13, -3]}}},
    # 2.87.0: v.k is 1 at a shot and falls to 0; v.rest is 1 while the rifle cools. Only while the button is held, so a gun at rest is exactly where he approved it
    "animation.qol_laser_gun.shot": {"loop": True, "bones": {"kick": {"position": [0, "v.k * v.push * 0.15", "v.k * v.push"], "rotation": ["-v.k * v.climb + v.rest * 14", 0, "v.rest * 6"]}, "flash": {"scale": "v.k > 0.55 ? 1 : 0", "rotation": [0, 0, "v.shot * 70"]}}}}})
GAP = 2
def kick(kind):
    """the same rhythm as scripts/lasergun.js: [ticks from burst to burst, how far back, how many degrees up, bursts until too hot, ticks to cool]; the second round comes GAP ticks after the first"""
    wait, push, climb, shots, cool = {"gun": (12, .9, 7, 0, 0), "shotgun": (34, 2.2, 16, 0, 0), "postal": (34, 2.2, 16, 0, 0), "rifle": (7, .6, 1.9, 15, 40), "postal_rifle": (7, .6, 1.9, 23, 40)}[kind]; last = min(wait - GAP, 6)
    held_for = "q.main_hand_item_max_duration - (q.main_hand_item_use_duration - q.frame_alpha + 1.0)"          # ticks the button is down: Mojang's own bow
    out = [f"v.on = q.main_hand_item_use_duration > 0.0;", f"v.t = v.on ? math.max(0.0, {held_for}) : 0.0;"]
    if shots: out += [f"v.t = math.mod(v.t, {wait * (shots - 1) + cool}.0);", f"v.rest = v.t > {wait * (shots - 1) + 1}.0 ? 1.0 : 0.0;"]
    else: out += ["v.rest = 0.0;"]
    return out + [f"v.shot = math.floor(v.t / {wait}.0);", f"v.u = math.mod(v.t, {wait}.0);", f"v.k = (v.on && !v.rest) ? (v.u < {GAP}.0 ? 1.0 - v.u / {GAP + 1}.0 : math.max(0.0, 1.0 - (v.u - {GAP}.0) / {last}.0)) : 0.0;", "v.k = v.k * v.k;", f"v.push = {push};", f"v.climb = {climb};"]
wj(RP + "/render_controllers/qol_laser_gun.json", {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_laser_gun": {
   "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}}})
for g, (name, colour, kind, m) in GUNS.items():
    png(f"{RP}/textures/attachable/qol_{g}.png", SHEETS[kind].image({"metal": m, "shot": GLOW[colour]}))
    wj(f"{RP}/attachables/qol_{g}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": "qol:" + g,
       "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/attachable/qol_" + g}, "geometry": {"default": "geometry.qol_laser_gun" if kind == "gun" else f"geometry.qol_laser_{kind}"},
       "animations": {"first": "animation.qol_laser_gun.first", "third": "animation.qol_laser_gun.third", "shot": "animation.qol_laser_gun.shot"},
       "scripts": {"pre_animation": kick(kind), "animate": ["shot", {"first": "context.is_first_person == 1.0"}, {"third": "context.is_first_person == 0.0"}]},
       "render_controllers": ["controller.render.qol_laser_gun"]}}})
# the cat that flies with a postal shot: a picture only, no health
png(RP + "/textures/entity/qol_cat_shot.png", SHEETS["cat"].image())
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
p = RP + "/texts/en_US.lang"; L = open(p).read().rstrip("\n").split("\n"); had = {l.split("=")[0]: j for j, l in enumerate(L)}
for k, v in names.items():
    if k in had: L[had[k]] = f"{k}={v}"
    else: L.append(f"{k}={v}")
open(p, "w").write("\n".join(L) + "\n")
print("lasers made")
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
