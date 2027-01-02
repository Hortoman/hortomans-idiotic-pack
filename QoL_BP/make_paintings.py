#!/usr/bin/env python3
"""FORESKIN PAINTING + FORESKIN NECKLACE generator.
PAINTING: Bedrock gives an add-on no way to add NEW vanilla painting variants, so this is a custom ENTITY `qol:foreskin_painting` with 7 variants. scripts/paintings.js places it on a wall. Per variant: geometry
`geometry.qol_painting_N` (a flat double-sided plane, longest side 4 blocks) and texture `textures/entity/qol_painting_N.png`. The render controller picks both by `query.variant`.
Six pictures are ORIGINAL pixel art drawn by this script; variant 2 (the pig) is one the owner allows. 2.21.0 removed the others at his request: they must never come back.
NECKLACE: item only (the effect is scripts/necklace.js).
Run from QoL_BP:  python3 make_paintings.py"""
if __name__ == "__main__": __import__("guard").old(__file__)
import json, math, os
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
N = 7; TEX = os.path.join(RP, "textures", "entity"); os.makedirs(TEX, exist_ok=True)
SIDE = 4.0   # longest side of the painting in blocks
KEEP = {2}   # variant 2 is the pig: its texture file is kept, never redrawn
SKIN, SHADE, LIGHT, LINE = (236, 184, 150), (196, 134, 108), (250, 214, 188), (108, 62, 46)

def ring(d, cx, cy, rx, ry):   # the subject: a foreskin, a soft pink ring seen from a little above
    t = max(2, ry // 2)
    d.ellipse([cx - rx, cy - ry + t, cx + rx, cy + ry + t], fill=SHADE, outline=LINE)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=SKIN, outline=LINE)
    d.arc([cx - rx + 2, cy - ry + 1, cx + rx - 2, cy + ry - 1], 190, 300, fill=LIGHT)
    d.ellipse([cx - rx // 2, cy - ry // 2, cx + rx // 2, cy + ry // 2], fill=SHADE, outline=LINE)

def picture(i):
    w, h = {0: (64, 48), 1: (48, 64), 3: (64, 32), 4: (48, 48), 5: (32, 64), 6: (64, 48)}[i]
    bg = {0: (52, 34, 40), 1: (20, 22, 52), 3: (196, 120, 80), 4: (110, 170, 225), 5: (90, 24, 30), 6: (40, 120, 140)}[i]
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    if i == 0:   # still life on a plate
        d.rectangle([0, 30, w, h], fill=(120, 80, 46)); d.ellipse([12, 24, 52, 42], fill=(220, 220, 214), outline=(120, 120, 116)); ring(d, 32, 30, 12, 6)
    elif i == 1:   # moonlit
        for x, y in [(6, 8), (14, 20), (40, 6), (30, 14), (8, 36), (42, 30), (20, 4)]: d.point((x, y), fill=(230, 230, 255))
        d.ellipse([30, 8, 42, 20], fill=(240, 238, 200)); d.rectangle([0, 50, w, h], fill=(16, 34, 30)); ring(d, 23, 40, 14, 8)
    elif i == 3:   # landscape on Mars
        d.polygon([(0, 22), (14, 10), (26, 20), (44, 6), (64, 18), (64, 32), (0, 32)], fill=(150, 70, 44)); d.rectangle([0, 24, w, h], fill=(120, 52, 34))
        d.ellipse([50, 3, 56, 9], fill=(250, 230, 200)); ring(d, 24, 21, 10, 5)
    elif i == 4:   # ascending
        for x, y in [(8, 10), (36, 34), (10, 36)]:
            for dx, dy, r in [(0, 0, 4), (5, -2, 5), (10, 0, 4)]: d.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=(246, 248, 252))
        d.ellipse([16, 6, 32, 12], outline=(250, 214, 80), width=2); ring(d, 24, 21, 11, 7)
    elif i == 5:   # formal portrait
        d.rectangle([3, 3, w - 4, h - 4], outline=(200, 160, 70)); d.polygon([(4, 60), (10, 40), (22, 40), (28, 60)], fill=(30, 30, 36))
        d.polygon([(13, 40), (19, 40), (16, 48)], fill=(230, 230, 230)); ring(d, 16, 27, 10, 8)
        for x in (12, 20): d.point((x, 33), fill=(20, 12, 10))
    else:   # at sea
        for y in range(28, h, 5):
            for x in range(-4, w, 10): d.arc([x + (y % 10), y, x + 10 + (y % 10), y + 6], 180, 360, fill=(170, 220, 230))
        d.polygon([(32, 2), (32, 26), (48, 26)], fill=(238, 232, 214)); ring(d, 30, 30, 14, 7)
    return im.resize((w * 4, h * 4), Image.NEAREST)

for i in range(N):
    if i not in KEEP: picture(i).save(os.path.join(TEX, f"qol_painting_{i}.png"), optimize=True)

sizes = []
for i in range(N):
    w, h = Image.open(os.path.join(TEX, f"qol_painting_{i}.png")).size; sizes.append((w, h))
    bw, bh = (SIDE, SIDE * h / w) if w >= h else (SIDE * w / h, SIDE)   # painting size in blocks
    pw, ph = bw * 16, bh * 16
    face = {"uv": [0, 0], "uv_size": [w, h]}
    wj(os.path.join(RP, "models", "entity", f"qol_painting_{i}.geo.json"), {"format_version": "1.12.0", "minecraft:geometry": [{"description": {
        "identifier": f"geometry.qol_painting_{i}", "texture_width": w, "texture_height": h, "visible_bounds_width": max(bw, bh) * 2, "visible_bounds_height": max(bw, bh) * 2, "visible_bounds_offset": [0, 0.5, 0]},
        "bones": [{"name": "body", "pivot": [0, 0, 0], "cubes": [{"origin": [-pw / 2, 8 - ph / 2, -0.4], "size": [pw, ph, 0.8], "uv": {"north": face, "south": face}}]}]}]})   # centred 8 px above the feet = middle of the 1-block hitbox

wj(os.path.join(RP, "entity", "foreskin_painting.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:foreskin_painting",
    "materials": {"default": "entity_alphatest"}, "textures": {f"v{i}": f"textures/entity/qol_painting_{i}" for i in range(N)}, "geometry": {f"v{i}": f"geometry.qol_painting_{i}" for i in range(N)},
    "render_controllers": ["controller.render.qol_painting"]}}})
wj(os.path.join(RP, "render_controllers", "qol_painting.render_controllers.json"), {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_painting": {
    "arrays": {"geometries": {"Array.geo": [f"Geometry.v{i}" for i in range(N)]}, "textures": {"Array.tex": [f"Texture.v{i}" for i in range(N)]}},
    "geometry": "Array.geo[query.variant]", "materials": [{"*": "Material.default"}], "textures": ["Array.tex[query.variant]"]}}})

groups = {f"qol:v{i}": {"minecraft:variant": {"value": i}} for i in range(N)}
wj(os.path.join(H, "entities", "foreskin_painting.json"), {"format_version": "1.21.0", "minecraft:entity": {
    "description": {"identifier": "qol:foreskin_painting", "is_spawnable": False, "is_summonable": True, "is_experimental": False},
    "component_groups": groups,
    "components": {"minecraft:type_family": {"family": ["qol_painting"]}, "minecraft:health": {"value": 1, "max": 1}, "minecraft:collision_box": {"width": 1.0, "height": 1.0},
                   "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:knockback_resistance": {"value": 1.0}, "minecraft:nameable": {},
                   "minecraft:damage_sensor": {"triggers": [{"on_damage": {"filters": {"test": "is_family", "subject": "other", "operator": "!=", "value": "player"}}, "deals_damage": False}]},
                   "minecraft:loot": {"table": "loot_tables/entities/foreskin_painting.json"}, "minecraft:conditional_bandwidth_optimization": {}},
    # `minecraft:entity_spawned` fires for every spawn (entity_placer item, /summon, egg): ONE of the 7 pictures is picked here by the game, no script needed
    "events": {"minecraft:entity_spawned": {"randomize": [{"weight": 1, "add": {"component_groups": [f"qol:v{i}"]}} for i in range(N)]}, **{f"qol:v{i}": {"add": {"component_groups": [f"qol:v{i}"]}} for i in range(N)}}}})
wj(os.path.join(H, "loot_tables", "entities", "foreskin_painting.json"), {"pools": [{"rolls": 1, "entries": [{"type": "item", "name": "qol:foreskin_painting", "weight": 1}]}]})

# ---- items
def item(ident, icon, extra=None):
    comp = {"minecraft:icon": {"textures": {"default": icon}}, "minecraft:max_stack_size": 1}; comp.update(extra or {})
    return {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": ident, "menu_category": {"category": "items"}}, "components": comp}}
# 2.7.0: the game places the entity itself (`minecraft:entity_placer`, format >= 1.20.10); scripts/paintings.js only snaps it to the wall. (2.6.0 used `afterEvents.itemUseOn` and did not trigger in game.)
wj(os.path.join(H, "items", "foreskin_painting.json"), item("qol:foreskin_painting", "qol_foreskin_painting", {"minecraft:max_stack_size": 16, "minecraft:entity_placer": {"entity": "qol:foreskin_painting"}}))
def recipe(rid, ingredients, result):
    wj(os.path.join(H, "recipes", rid + ".json"), {"format_version": "1.21.60", "minecraft:recipe_shapeless": {"description": {"identifier": "qol:" + rid}, "tags": ["crafting_table"], "ingredients": ingredients, "result": {"item": result}}})
recipe("qol_foreskin_painting", [{"item": "minecraft:stick"}] * 8 + [{"item": "qol:foreskin"}], "qol:foreskin_painting")   # vanilla painting: 8 sticks around 1 wool; shapeless here
# The NECKLACE is an item of its own again (his order, 2027-01-01, 20:04: totem, necklace and Phoenix Down "as separate items, not a reskin"). From 2.7.0 to here it was the vanilla totem repainted, for no script could stop a deadly blow then;
# since @minecraft/server 2.6.0 one can: scripts/relics.js. The totem looks and is called as the game has it. Necklaces made before this are totems now.
RELIC = {"minecraft:allow_off_hand": True, "minecraft:max_stack_size": 1, "minecraft:glint": False}
wj(os.path.join(H, "items", "foreskin_necklace.json"), item("qol:foreskin_necklace", "qol_foreskin_necklace", RELIC)); wj(os.path.join(H, "items", "phoenix_down.json"), item("qol:phoenix_down", "qol_phoenix_down", {**RELIC, "minecraft:glint": True})); wj(os.path.join(H, "items", "tantalum_upgrade.json"), item("qol:tantalum_upgrade", "qol_tantalum_upgrade", {"minecraft:max_stack_size": 64, "minecraft:tags": {"tags": ["minecraft:transform_templates"]}}))          # the second thing the Black Phoenix lets fall; its smithing recipes: not made yet
recipe("qol_foreskin_necklace", [{"item": "qol:foreskin"}] * 5 + [{"item": "minecraft:string"}], "qol:foreskin_necklace")
# ---- icons (16x16)
os.makedirs(os.path.join(RP, "textures", "items"), exist_ok=True)
ic = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(ic)
d.rectangle([1, 2, 14, 13], fill=(94, 58, 28, 255), outline=(40, 24, 10, 255))
ic.paste(Image.open(os.path.join(TEX, "qol_painting_2.png")).convert("RGB").resize((10, 8), Image.LANCZOS), (3, 4))
ic.save(os.path.join(RP, "textures", "items", "qol_foreskin_painting.png"))
nk = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(nk)
for x, y in [(3, 3), (4, 5), (5, 7), (7, 8), (8, 8), (10, 8), (11, 7), (12, 5), (13, 3)]: d.point((x, y), fill=(120, 90, 50, 255))   # the string
for x, y in [(5, 9), (7, 10), (8, 10), (10, 10), (11, 9)]: d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(236, 184, 150, 255), outline=(120, 70, 50, 255))   # five foreskins on it
if os.path.exists(os.path.join(RP, "textures", "items", "totem.png")): os.remove(os.path.join(RP, "textures", "items", "totem.png"))
tp = os.path.join(RP, "textures", "item_texture.json"); t = json.load(open(tp))
t["texture_data"].pop("totem", None)
for k in ("qol_foreskin_painting", "qol_foreskin_necklace", "qol_phoenix_down", "qol_tantalum_upgrade"): t["texture_data"][k] = {"textures": f"textures/items/{k}"}
json.dump(t, open(tp, "w"), indent=2)
lp = os.path.join(RP, "texts", "en_US.lang"); L = open(lp).read().splitlines()
L = [l for l in L if not l.startswith(("item.qol:foreskin_painting", "item.qol:foreskin_necklace", "item.qol:phoenix_down", "item.qol:tantalum_upgrade", "entity.qol:foreskin_painting", "item.totem"))]
L += ["item.qol:foreskin_painting=Foreskin Painting", "item.qol:foreskin_necklace=Foreskin Necklace", "item.qol:phoenix_down=Phoenix Down", "item.qol:tantalum_upgrade=Tantalum Upgrade", "entity.qol:foreskin_painting.name=Foreskin Painting"]
open(lp, "w").write("\n".join(L) + "\n")
print("painting sizes px", sizes)
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
