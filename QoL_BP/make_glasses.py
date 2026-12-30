#!/usr/bin/env python3
"""2.14.0: THE GLASSES (`qol:glasses`), the atheist's kippa: 2 sticks + 2 glass, head slot, attachable (two frames, a bridge, two arms). Run: python3 make_glasses.py"""
import json, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
wj(H + "/items/glasses.json", {"format_version": "1.21.60", "minecraft:item": {
  "description": {"identifier": "qol:glasses", "menu_category": {"category": "equipment", "group": "minecraft:itemGroup.name.helmet"}},
  "components": {"minecraft:icon": {"textures": {"default": "qol_glasses"}}, "minecraft:max_stack_size": 1,
                 "minecraft:wearable": {"slot": "slot.armor.head", "protection": 0}}}})
for suffix, fv, extra in (("", "1.21.60", {"unlock": {"context": "AlwaysUnlocked"}}), ("_b", "1.20.10", {"unlock": {"context": "AlwaysUnlocked"}}), ("_c", "1.12", {"priority": 0})):
    wj(H + f"/recipes/qol_glasses{suffix}.json", {"format_version": fv, "minecraft:recipe_shaped": {
        "description": {"identifier": "qol:qol_glasses" + suffix}, "tags": ["crafting_table"], "pattern": ["S S", "G G"],
        "key": {"S": {"item": "minecraft:stick"}, "G": {"item": "minecraft:glass"}}, "result": {"item": "qol:glasses"}, **extra}})
# icon
art = ["................", "................", "................", "................", "..A..........A..", "...A........A...", "...FFFF..FFFF...", "..FllllFFllllF..",
       "..FlgllF.FlgllF.", "..FllllF.FllllF.", "...FFFF...FFFF..", "................", "................", "................", "................", "................"]
col = {"A": (60, 45, 35, 255), "F": (30, 30, 35, 255), "l": (170, 215, 235, 190), "g": (255, 255, 255, 230)}
im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
for y, row in enumerate(art):
    for x, ch in enumerate(row[:16]):
        if ch in col: im.putpixel((x, y), col[ch])
im.save(RP + "/textures/items/qol_glasses.png")
t = Image.new("RGBA", (8, 8), (30, 30, 35, 255)); os.makedirs(RP + "/textures/attachable", exist_ok=True); t.save(RP + "/textures/attachable/qol_glasses.png")
def box(o, s): return {"origin": o, "size": s, "uv": {k: {"uv": [0, 0], "uv_size": [1, 1]} for k in ("north", "south", "east", "west", "up", "down")}}
cubes = []
for x in (-3.5, 0.5):   # two square frames in front of the eyes (the face is at z = -4)
    cubes += [box([x, 29, -4.4], [3, 0.4, 0.4]), box([x, 27, -4.4], [3, 0.4, 0.4]), box([x, 27.4, -4.4], [0.4, 1.6, 0.4]), box([x + 2.6, 27.4, -4.4], [0.4, 1.6, 0.4])]
cubes += [box([-0.5, 28.6, -4.4], [1, 0.4, 0.4])] + [box([x, 28.6, -4.4], [0.4, 0.4, 4.6]) for x in (-4.4, 4.0)] + [box([x, 28.6, -4.4], [0.9, 0.4, 0.4]) for x in (-4.4, 3.5)]
wj(RP + "/models/entity/qol_glasses.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_glasses", "texture_width": 8, "texture_height": 8,
   "visible_bounds_width": 2, "visible_bounds_height": 2, "visible_bounds_offset": [0, 1.5, 0]},
   "bones": [{"name": "head", "pivot": [0, 24, 0]}, {"name": "helmet", "parent": "head", "pivot": [0, 24, 0], "cubes": cubes}]}]})
wj(RP + "/attachables/qol_glasses.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": "qol:glasses",
   "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/attachable/qol_glasses"}, "geometry": {"default": "geometry.qol_glasses"},
   "render_controllers": ["controller.render.qol_glasses"]}}})
wj(RP + "/render_controllers/qol_glasses.json", {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_glasses": {
   "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}}})
p = RP + "/textures/item_texture.json"; it = json.load(open(p)); it["texture_data"]["qol_glasses"] = {"textures": "textures/items/qol_glasses"}; wj(p, it)
p = RP + "/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if not l.startswith("item.qol:glasses=")]
i = max(j for j, l in enumerate(L) if l.startswith("item.")); L.insert(i + 1, "item.qol:glasses=Glasses"); open(p, "w").write("\n".join(L))
print("glasses made")
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
