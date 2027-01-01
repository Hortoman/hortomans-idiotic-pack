#!/usr/bin/env python3
"""Tantalum gear (T64; his order, 2027-01-01, 21:41): the Martian exo armour, sword, axe, the recipe that doubles an upgrade. Script: scripts/exo.js.   python3 make_exo.py [LOOK.png]
Armour pictures: twice as fine as the game's own (128 x 64), on the game's own armour shapes. Plates of dark iron over a tantalum frame, Mars red on shoulders, knees and brow, one lit line that runs through the whole suit."""
import json, os, sys
import numpy as np
from PIL import Image
import make_icons as MI
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(H, "..", "QoL_RP"); N = 2
wj = lambda p, d: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, "w").write(json.dumps(d, indent=2)))
C = dict(frame=((28, 39, 72), (59, 80, 136), (100, 131, 189), (154, 184, 230)), plate=((18, 19, 25), (40, 42, 52), (62, 66, 80), (96, 102, 120)), mars=((62, 20, 12), (122, 42, 24), (176, 70, 38), (222, 116, 70)), lit=((120, 52, 8), (216, 120, 24), (255, 186, 70), (255, 236, 170)), black=((8, 8, 11), (14, 15, 20), (22, 24, 31), (34, 36, 46)))
R = np.random.default_rng(64)
class Sheet:
    def __init__(s): s.a = np.zeros((32 * N, 64 * N, 4), np.uint8)
    def px(s, x0, y0, x1, y1, mat, t=2, grain=.0):
        """a field in fine pixels, lit from the upper left"""
        for y in range(y0, y1):
            for x in range(x0, x1):
                k = t; k = min(3, k + 1) if (y == y0 or x == x0) and mat != "lit" else max(0, k - 1) if (y == y1 - 1 or x == x1 - 1) and mat != "lit" else k; c = np.array(C[mat][k], float) * (1 + R.normal(0, grain)); s.a[y, x] = (*np.clip(c, 0, 255).astype(int), 255)
        return s
def box(u, v, w, h, d):
    """the six faces of a box where the game looks for them, in fine pixels: name -> (x, y, w, h)"""
    q = dict(top=(u + d, v, w, d), bottom=(u + d + w, v, w, d), right=(u, v + d, d, h), front=(u + d, v + d, w, h), left=(u + d + w, v + d, d, h), back=(u + 2 * d + w, v + d, w, h)); return {k: tuple(N * i for i in r) for k, r in q.items()}
def helmet(S):
    b = box(0, 0, 8, 8, 8)
    for k, (x, y, w, h) in b.items():
        if k == "bottom": continue
        S.px(x, y, x + w, y + h, "plate", 2, .04)
        if k == "top": S.px(x + 6, y, x + 10, y + h, "mars", 2, .05).px(x + 7, y + 2, x + 9, y + h - 2, "frame", 2)
        if k == "front": S.px(x, y, x + w, y + 4, "mars", 2, .05).px(x + 6, y, x + 10, y + 5, "frame", 2).px(x + 1, y + 5, x + 15, y + 9, "black", 1).px(x + 2, y + 6, x + 14, y + 7, "lit", 2).px(x + 3, y + 7, x + 13, y + 8, "lit", 1).px(x + 3, y + 10, x + 13, y + 16, "frame", 1, .04).px(x + 5, y + 11, x + 6, y + 15, "black", 0).px(x + 7, y + 11, x + 9, y + 15, "black", 0).px(x + 10, y + 11, x + 11, y + 15, "black", 0)
        if k in ("left", "right"): S.px(x + 5, y + 6, x + 11, y + 12, "frame", 2).px(x + 7, y + 8, x + 9, y + 10, "lit", 2).px(x, y + 2, x + w, y + 4, "black", 0)
        if k == "back": S.px(x + 6, y, x + 10, y + h, "frame", 2).px(x + 7, y + 4, x + 9, y + 12, "lit", 1).px(x + 1, y + 9, x + 5, y + 11, "black", 0).px(x + 11, y + 9, x + 15, y + 11, "black", 0)
def chest(S):
    for k, (x, y, w, h) in box(16, 16, 8, 12, 4).items():
        if k == "bottom": continue
        S.px(x, y, x + w, y + h, "plate", 1, .05)
        if k == "front": S.px(x, y + 1, x + 7, y + 10, "plate", 2, .04).px(x + 9, y + 1, x + 16, y + 10, "plate", 2, .04).px(x + 6, y, x + 10, y + 12, "frame", 2).px(x + 7, y + 4, x + 9, y + 7, "lit", 2).px(x + 1, y + 8, x + 6, y + 9, "mars", 2).px(x + 10, y + 8, x + 15, y + 9, "mars", 2); [S.px(x + 2, y + q, x + 14, y + q + 2, "black" if i % 2 else "frame", 1) for i, q in enumerate((13, 15, 17, 19))]; S.px(x + 7, y + 12, x + 9, y + 22, "frame", 3)
        if k == "back": S.px(x + 2, y + 1, x + 14, y + 14, "plate", 2, .04).px(x + 6, y, x + 10, y + h, "frame", 2); [S.px(x + 7, y + q, x + 9, y + q + 2, "lit", 1 + (q % 4 == 2)) for q in range(2, 22, 4)]; S.px(x + 2, y + 3, x + 5, y + 11, "mars", 1).px(x + 11, y + 3, x + 14, y + 11, "mars", 1)
        if k in ("left", "right"): [S.px(x + 1, y + q, x + 7, y + q + 2, "frame", 1) for q in (8, 12, 16)]
    for k, (x, y, w, h) in box(40, 16, 4, 12, 4).items():
        if k == "top": S.px(x, y, x + w, y + h, "mars", 2, .05); continue
        if k == "bottom": continue
        S.px(x, y, x + w, y + 8, "mars", 2, .05).px(x, y + 7, x + w, y + 9, "black", 0).px(x + 2, y + 9, x + 6, y + 14, "frame", 2).px(x + 3, y + 10, x + 4, y + 13, "lit", 1).px(x, y + 14, x + w, y + 22, "plate", 2, .04).px(x, y + 18, x + w, y + 19, "frame", 2)
def boots(S):
    for k, (x, y, w, h) in box(0, 16, 4, 12, 4).items():
        if k == "top": continue
        if k == "bottom": S.px(x, y, x + w, y + h, "black", 1); continue
        S.px(x, y + 14, x + w, y + 24, "plate", 2, .04).px(x, y + 14, x + w, y + 16, "mars", 2, .05).px(x, y + 21, x + w, y + 24, "black", 1)
        if k == "front": S.px(x + 2, y + 16, x + 6, y + 21, "frame", 2).px(x + 3, y + 17, x + 5, y + 18, "lit", 2)
        if k == "back": S.px(x + 3, y + 15, x + 5, y + 22, "frame", 2)
def legs(S):
    for k, (x, y, w, h) in box(16, 16, 8, 12, 4).items():
        if k in ("top", "bottom"): continue
        S.px(x, y + 15, x + w, y + 24, "plate", 1, .05).px(x, y + 15, x + w, y + 18, "frame", 1)
        if k == "front": S.px(x + 6, y + 15, x + 10, y + 19, "mars", 2).px(x + 7, y + 16, x + 9, y + 18, "lit", 1)
    for k, (x, y, w, h) in box(0, 16, 4, 12, 4).items():
        if k in ("top", "bottom"): continue
        S.px(x, y, x + w, y + 19, "plate", 1, .05)
        if k == "front": S.px(x + 1, y + 1, x + 7, y + 9, "plate", 2, .04).px(x + 1, y + 10, x + 7, y + 15, "mars", 2, .05).px(x + 3, y + 11, x + 5, y + 13, "frame", 3)
        if k in ("left", "right"): S.px(x + 3, y, x + 5, y + 19, "frame", 2).px(x + 3, y + 10, x + 5, y + 13, "lit", 1)
        if k == "back": [S.px(x + 1, y + q, x + 7, y + q + 2, "frame", 1) for q in (3, 7, 11, 15)]
ROWS = {}
def icons():
    L = MI.line; I = MI.Icon; out = {}
    i = I(); i.poly([(3, 3.6), (5.4, 1.6), (10.6, 1.6), (13, 3.6), (13.4, 12.6), (10.6, 14.4), (5.4, 14.4), (2.6, 12.6)], "gun", bulge=3); i.px("red", 1, *L(4, 3, 6, 2), *L(9, 2, 11, 3)).px("coltan", 3, (7, 2), (8, 2), (7, 3), (8, 3)).px("black", 0, *L(3, 6, 12, 6), *L(3, 8, 12, 8)).px("amber", 3, *L(4, 7, 11, 7)).px("coltan", 2, (6, 10), (9, 10), (6, 12), (9, 12), (6, 11), (9, 11)).px("black", 0, (7, 10), (8, 10), (7, 11), (8, 11), (7, 12), (8, 12)); out["martian_exo_helmet"] = i
    i = I(); i.poly([(1, 2.6), (5, 1.2), (6.4, 3), (9.6, 3), (11, 1.2), (15, 2.6), (15, 7), (12.4, 7.6), (12.4, 14.6), (3.6, 14.6), (3.6, 7.6), (1, 7)], "gun", bulge=3); i.px("red", 1, (2, 3), (3, 3), (2, 4), (3, 4), (4, 3), (13, 3), (12, 3), (13, 4), (12, 4), (11, 3)).px("coltan", 3, *L(7, 4, 7, 13)).px("coltan", 2, *L(8, 4, 8, 13)).px("amber", 3, (7, 6), (8, 6), (7, 7), (8, 7)).px("black", 0, *L(5, 10, 6, 10), *L(9, 10, 10, 10), *L(5, 12, 6, 12), *L(9, 12, 10, 12)); out["martian_exo_chestplate"] = i
    i = I(); i.poly([(3, 1.2), (13, 1.2), (13.6, 14.8), (9.2, 14.8), (8, 6.4), (6.8, 14.8), (2.4, 14.8)], "gun", bulge=3); i.px("coltan", 2, *L(4, 2, 11, 2)).px("amber", 3, (7, 2), (8, 2)).px("red", 1, (4, 8), (5, 8), (4, 9), (5, 9), (10, 8), (11, 8), (10, 9), (11, 9)).px("coltan", 3, (4, 11), (4, 12), (11, 11), (11, 12)); out["martian_exo_leggings"] = i
    i = I(); i.poly([(2, 3), (6.4, 3), (6.4, 13), (1, 13), (1, 9.6)], "gun", bulge=2.4); i.poly([(9.6, 3), (14, 3), (15, 9.6), (15, 13), (9.6, 13)], "gun", bulge=2.4); i.px("red", 1, *L(3, 4, 5, 4), *L(10, 4, 12, 4)).px("amber", 3, (3, 7), (12, 7)).px("coltan", 2, (3, 8), (3, 9), (12, 8), (12, 9)).px("black", 0, *L(1, 12, 5, 12), *L(10, 12, 14, 12)); out["martian_exo_boots"] = i
    i = I(); i.poly([(12.2, 1), (15, 1), (15, 3.8), (6.6, 12.2), (3.8, 9.4)], "coltan", bulge=3); i.px("black", 1, *L(13, 3, 6, 10)).px("amber", 2, (11, 5), (8, 8)); i.tube([(2.6, 7.6), (8.4, 13.4)], 2.2, "gun"); i.tube([(4.8, 11.2), (1.8, 14.2)], 2.2, "leather"); i.ball(1.9, 14.1, 1.3, "red"); out["tantalum_sword"] = i
    i = I(); i.tube([(11.4, 4.6), (2.4, 13.6)], 2.1, "leather"); i.poly([(6.4, 1.2), (11, 1), (14.8, 4.8), (15, 9.6), (12.4, 11.2), (10.6, 7.4), (8.2, 5.2), (5, 3.8)], "coltan", bulge=3); i.px("black", 1, (10, 4), (11, 4), (11, 5), (12, 5), (12, 6)).px("amber", 2, (11, 4)); i.px("red", 1, (3, 12), (2, 13)); out["tantalum_axe"] = i
    return out
GUARD = dict(helmet=("head", 3, 407, "helmet", "helmet_layer_visible"), chestplate=("chest", 8, 592, "chest", "chest_layer_visible"), leggings=("legs", 6, 555, "leggings", "leg_layer_visible"), boots=("feet", 3, 481, "boots", "boot_layer_visible")); ENCH = dict(helmet="armor_head", chestplate="armor_torso", leggings="armor_legs", boots="armor_feet")
REPAIR = {"repair_items": [{"items": ["qol:tantalum"], "repair_amount": "query.max_durability * 0.25"}]}
def item(n, group, comp, cat="equipment"): wj(f"{H}/items/{n}.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": f"qol:{n}", "menu_category": {"category": cat, "group": f"minecraft:itemGroup.name.{group}"}}, "components": {"minecraft:icon": {"textures": {"default": f"qol_{n}"}}, "minecraft:max_stack_size": 1, **comp}}})
def main():
    names = {}
    for p, (slot, guard, last, _, var) in GUARD.items():
        n = f"martian_exo_{p}"; names[n] = "Martian Exo " + p.capitalize(); item(n, p, {"minecraft:wearable": {"slot": f"slot.armor.{slot}", "protection": guard}, "minecraft:enchantable": {"slot": ENCH[p], "value": 15}, "minecraft:durability": {"max_durability": last, "damage_chance": {"min": 60, "max": 100}}, "minecraft:repairable": REPAIR, "minecraft:tags": {"tags": ["minecraft:is_armor", "minecraft:trimmable_armors"]}})
        wj(f"{RP}/attachables/qol_{n}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"qol:{n}", "materials": {"default": "armor", "enchanted": "armor_enchanted"}, "textures": {"default": f"textures/attachable/qol_martian_exo_{2 if p == 'leggings' else 1}", "enchanted": "textures/misc/enchanted_actor_glint"}, "geometry": {"default": f"geometry.humanoid.armor.{p}"}, "scripts": {"parent_setup": f"variable.{var} = 0.0;"}, "render_controllers": ["controller.render.armor"]}}})
    dig = lambda s, tags: {"query": "query.any_tag(" + ", ".join(f"'{t}'" for t in tags) + ")", "speed": s}
    names["tantalum_sword"] = "Tantalum Sword"; item("tantalum_sword", "sword", {"minecraft:hand_equipped": True, "minecraft:damage": 10, "minecraft:durability": {"max_durability": 2031}, "minecraft:enchantable": {"slot": "sword", "value": 15}, "minecraft:repairable": REPAIR, "minecraft:can_destroy_in_creative": False, "minecraft:digger": {"use_efficiency": True, "destroy_speeds": [{"block": "minecraft:web", "speed": 15}, {"block": "minecraft:bamboo", "speed": 10}]}, "minecraft:tags": {"tags": ["minecraft:is_sword", "minecraft:netherite_tier"]}})
    names["tantalum_axe"] = "Tantalum Axe"; item("tantalum_axe", "axe", {"minecraft:hand_equipped": True, "minecraft:damage": 9, "minecraft:durability": {"max_durability": 2031}, "minecraft:enchantable": {"slot": "axe", "value": 15}, "minecraft:repairable": REPAIR, "minecraft:digger": {"use_efficiency": True, "destroy_speeds": [{"block": {"tags": dig(9, ["wood", "log", "pumpkin", "plant", "minecraft:is_axe_item_destructible"])["query"]}, "speed": 9}]}, "minecraft:tags": {"tags": ["minecraft:is_axe", "minecraft:is_tool", "minecraft:netherite_tier"]}})
    a, b = Sheet(), Sheet(); helmet(a); chest(a); boots(a); legs(b); [Image.fromarray(s.a).save(f"{RP}/textures/attachable/qol_martian_exo_{k}.png") for k, s in ((1, a), (2, b))]
    for n, i in icons().items(): Image.fromarray(i.a).save(f"{RP}/textures/items/qol_{n}.png")
    t = json.load(open(f"{RP}/textures/item_texture.json"))
    for n in names: t["texture_data"][f"qol_{n}"] = {"textures": f"textures/items/qol_{n}"}
    wj(f"{RP}/textures/item_texture.json", t)
    L = open(f"{RP}/texts/en_US.lang", encoding="utf-8").read().splitlines(); L = [l for l in L if l.split("=")[0] not in {f"item.qol:{n}" for n in names}] + [f"item.qol:{n}={v}" for n, v in names.items()]; open(f"{RP}/texts/en_US.lang", "w", encoding="utf-8").write("\n".join(L) + "\n")
    wj(f"{H}/recipes/qol_tantalum_upgrade_twice.json", {"format_version": "1.21.60", "minecraft:recipe_shaped": {"description": {"identifier": "qol:tantalum_upgrade_twice"}, "tags": ["crafting_table"], "pattern": ["TUT", "TIT", "TTT"], "key": {"T": {"item": "qol:tantalum"}, "U": {"item": "qol:tantalum_upgrade"}, "I": {"item": "minecraft:iron_block"}}, "result": {"item": "qol:tantalum_upgrade", "count": 2}, "unlock": [{"item": "qol:tantalum_upgrade"}]}})          # as the game does it with its own templates
    if len(sys.argv) > 1: look(a, b, sys.argv[1])
def look(a, b, path):
    """front and back of a man in it, put together from the faces"""
    K = 10; im = Image.new("RGBA", (2 * 40 * K, 36 * 2 * K), (139, 139, 139, 255))
    for j, f in enumerate(("front", "back")):
        ox = 4 + 40 * j
        def put(S, face, x, y, flip=False): X, Y, w, h = face; p = Image.fromarray(S.a[Y:Y + h, X:X + w]); p = p.transpose(0) if flip else p; p = p.resize((w * K, h * K), 0); im.alpha_composite(p, ((ox + x) * K, y * K))
        hd, bd, ar, lg = box(0, 0, 8, 8, 8), box(16, 16, 8, 12, 4), box(40, 16, 4, 12, 4), box(0, 16, 4, 12, 4)
        put(b, lg[f], 8, 42); put(b, lg[f], 16, 42, True); put(b, bd[f], 8, 18); put(a, lg[f], 8, 42); put(a, lg[f], 16, 42, True); put(a, bd[f], 8, 18); put(a, ar[f], 0, 18); put(a, ar[f], 24, 18, True); put(a, hd[f], 8, 2)
    ic = icons(); o = Image.new("RGBA", (im.width, im.height + 200), (139, 139, 139, 255)); o.paste(im, (0, 0)); [o.alpha_composite(Image.fromarray(i.a).resize((128, 128), 0), (4 + 133 * k, im.height + 30)) for k, i in enumerate(ic.values())]; o.convert("RGB").save(path)
if __name__ == "__main__": main()
