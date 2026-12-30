#!/usr/bin/env python3
"""2.6.0: THE KIPPA, rebuilt from scratch on the LEATHER HELMET pattern (owner: "Erase all kipahs and start them over, base them on the leather helmet, and thus they can be dyed").
ONE item `qol:kippa` (the 16 colour items are gone): format 1.21.60, `minecraft:dyeable` (dye it in a crafting grid / cauldron like leather armour), wearable head slot, durability/enchantable/repairable like the leather helmet.
Look: attachable with material `entity_alphatest_change_color` (the dye tint), a GREY texture, and a render controller whose colour comes from `query.armor_color_slot(0, n)` (pattern of the community Dyeable-Armor template and Microsoft's docs).
NOT TESTED IN GAME. Guesses: slot index 0 = head; if the worn cap shows black/uncoloured, try slot 1 or ask for the Content Log. Run: python3 make_kippa.py  (deletes every old kippa file first)."""
if __name__ == "__main__": __import__("guard").old(__file__)
import json, glob, os
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); BP = H; RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
for pat in (BP + "/items/*kippa*.json", BP + "/recipes/*kippa*.json", RP + "/attachables/*kippa*.json", RP + "/textures/items/*kippa*.png", RP + "/textures/attachable/*kippa*.png", RP + "/models/entity/*kippa*", RP + "/render_controllers/*kippa*"):
    for f in glob.glob(pat): os.remove(f)

# --- item (leather helmet pattern)
wj(BP + "/items/kippa.json", {"format_version": "1.21.60", "minecraft:item": {
  "description": {"identifier": "qol:kippa", "menu_category": {"category": "equipment", "group": "minecraft:itemGroup.name.helmet"}},
  "components": {
    "minecraft:icon": {"textures": {"default": "qol_kippa", "dyed": "qol_kippa"}},
    "minecraft:max_stack_size": 1,
    "minecraft:dyeable": {"default_color": "#FFFFFF"},
    "minecraft:wearable": {"slot": "slot.armor.head", "protection": 1},
    "minecraft:enchantable": {"slot": "armor_head", "value": 15},
    "minecraft:durability": {"max_durability": 55, "damage_chance": {"min": 60, "max": 100}},
    "minecraft:repairable": {"repair_items": [{"items": ["minecraft:leather"], "repair_amount": "query.max_durability * 0.25"}]},
    "minecraft:tags": {"tags": ["minecraft:is_armor"]}}}})
# --- recipes: 5 white wool + 1 foreskin (three formats, see make_recipes.py); dye it afterwards
a = {"format_version": "1.21.60", "minecraft:recipe_shapeless": {"description": {"identifier": "qol:qol_kippa"}, "tags": ["crafting_table"],
     "ingredients": [{"item": "minecraft:white_wool"}] * 5 + [{"item": "qol:foreskin"}], "result": {"item": "qol:kippa"}}}
wj(BP + "/recipes/qol_kippa.json", a)
# --- textures: grey so the tint shows (an undyed kippa is white); the ICON has a dark outline (the old one was white on white)
def icon():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); px = im.load(); fill = {}
    for y in range(5, 12):
        hw = 6.5 * max(0, 1 - ((10.5 - y) / 5.5) ** 2) ** 0.5 if y < 11 else 6.5
        for x in range(16):
            if abs(x + 0.5 - 8) <= hw: fill[(x, y)] = 1
    for (x, y) in fill:
        shade = 245 if (y <= 6 and x < 9) else 215 if y < 10 else 175
        if y == 11: shade = 150
        px[x, y] = (shade, shade, shade, 255)
    for (x, y) in list(fill):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in fill: px[x + dx, y + dy] = (55, 55, 55, 255)
    return im
icon().save(RP + "/textures/items/qol_kippa.png")
t = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
for y in range(0, 4):
    for x in range(0, 4): d.point((x, y), fill=(238, 238, 238, 255) if (x + y) % 2 == 0 else (222, 222, 222, 255))   # top: crochet check
for x in range(4, 8): d.point((x, 0), fill=(205, 205, 205, 255) if x % 2 == 0 else (190, 190, 190, 255))             # sides
for x in range(8, 12): d.point((x, 0), fill=(150, 150, 150, 255))                                                      # underside
os.makedirs(RP + "/textures/attachable", exist_ok=True); t.save(RP + "/textures/attachable/qol_kippa.png")
# --- geometry: three stacked discs on the crown; bones `head` + `helmet` like Mojang's armour geometry so the cap follows the head
def box(o, s):
    return {"origin": o, "size": s, "uv": {"up": {"uv": [0, 0], "uv_size": [4, 4]}, "down": {"uv": [8, 0], "uv_size": [4, 1]},
            **{k: {"uv": [4, 0], "uv_size": [4, 1]} for k in ("north", "south", "east", "west")}}}
wj(RP + "/models/entity/qol_kippa.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_kippa", "texture_width": 16, "texture_height": 16,
   "visible_bounds_width": 2, "visible_bounds_height": 2, "visible_bounds_offset": [0, 1.5, 0]},
   "bones": [{"name": "head", "pivot": [0, 24, 0]}, {"name": "helmet", "parent": "head", "pivot": [0, 24, 0], "cubes": [
       box([-3.4, 31.7, -3.0], [6.8, 0.8, 6.6]), box([-2.6, 32.4, -2.3], [5.2, 0.7, 5.2]), box([-1.6, 33.0, -1.5], [3.2, 0.5, 3.2])]}]}]})
# --- attachable + render controller (dye tint)
wj(RP + "/attachables/qol_kippa.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": "qol:kippa",
   "materials": {"default": "entity_alphatest_change_color", "enchanted": "entity_alphatest_change_color_glint"},
   "textures": {"default": "textures/attachable/qol_kippa", "enchanted": "textures/misc/enchanted_actor_glint"},
   "geometry": {"default": "geometry.qol_kippa"}, "render_controllers": ["controller.render.qol_kippa"]}}})
q = lambda n: f"(query.armor_color_slot(0, 3) > 0 ? query.armor_color_slot(0, {n}) : 1.0)"   # undyed / unknown colour -> white, never black
wj(RP + "/render_controllers/qol_kippa.json", {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_kippa": {
   "arrays": {"textures": {"Array.tex": ["Texture.default", "Texture.enchanted"]}},
   "geometry": "Geometry.default", "materials": [{"*": "variable.is_enchanted ? Material.enchanted : Material.default"}],
   "textures": ["Texture.default", "Texture.enchanted"], "color": {"r": q(0), "g": q(1), "b": q(2), "a": "1.0"}}}})
# --- item texture + lang
p = RP + "/textures/item_texture.json"; it = json.load(open(p))
for k in [k for k in it["texture_data"] if "kippa" in k]: del it["texture_data"][k]
it["texture_data"]["qol_kippa"] = {"textures": "textures/items/qol_kippa"}; wj(p, it)
p = RP + "/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if "kippa" not in l.lower() or not l.startswith("item.")]
i = max(j for j, l in enumerate(L) if l.startswith("item.")); L.insert(i + 1, "item.qol:kippa=Kippa"); open(p, "w").write("\n".join(L))
print("kippa rebuilt")
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
