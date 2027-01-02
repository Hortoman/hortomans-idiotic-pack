#!/usr/bin/env python3
"""2.15.0: GILGAMESH'S CHAINSWORD. Items, recipes, the thrown-sword entity (BP + RP), the chain particle, and three looks (docs/MOB_DESIGN.md).
LOOK picks which one is in the pack. tools/held_view.py draws it.  Run: python3 make_chainsword.py"""
import json, os, random, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, os.path.join(H, "design"))
import held
import humbaba_sheet as D   # the box renderer of the design sheets
LOOK = "A"
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
MATS = ["nether", "edge", "gold", "bronze", "wrap", "tooth", "iron"]
D.PAL.update({"nether": [(62, 54, 58), (74, 64, 70), (52, 44, 48)], "edge": [(150, 140, 150), (176, 166, 178)], "gold": [(226, 176, 60), (248, 208, 90), (190, 140, 40)],
              "bronze": [(172, 112, 58), (196, 134, 72), (146, 92, 46)], "wrap": [(92, 40, 30), (112, 52, 38)], "iron": [(132, 134, 142), (158, 160, 168), (104, 106, 114)]})
B = D.B
# the point is at -z (forward), the chain ring at +z; y is the blade's flat
def look_a():   # the Mesopotamian sickle sword: a straight neck, then a hooked bronze blade
    c = [B(2, 2, 8, 0, 4, 9, "wrap"), B(5, 2.4, 1.6, 0, 4, 4.6, "gold"), B(2, 1.4, 7, 0, 4, .5, "bronze")]
    for x, z, a in ((1.2, -4.5, 22), (3.8, -9, 40), (5, -14, -4), (3.4, -18.5, -38)):
        c += [B(3.2, 1.2, 6, x, 4, z, "bronze", ry=a), B(1, 1.3, 5.4, x + 1.7, 4, z, "edge", ry=a)]
    return c + [B(3, 2.6, 3, 0, 4, 14.5, "gold"), B(1.2, 1, 3, 0, 4, 17, "iron")]
def look_b():   # the great blade of the epic: broad dark netherite, heavy gold guard
    c = [B(2.2, 2.2, 7, 0, 4, 10, "wrap"), B(12, 2.8, 2.4, 0, 4, 5.4, "gold"), B(2.6, 3, 2.6, -6.4, 4, 4.4, "gold"), B(2.6, 3, 2.6, 6.4, 4, 4.4, "gold")]
    c += [B(6.4, 1.4, 18, 0, 4, -4.8, "nether"), B(1.2, 1, 18, -3.8, 4, -4.8, "edge"), B(1.2, 1, 18, 3.8, 4, -4.8, "edge"), B(1.4, 1.8, 16, 0, 4, -3.8, "gold")]
    c += [B(4.4, 1.3, 3.4, 0, 4, -15.4, "nether"), B(2.2, 1.2, 2.4, 0, 4, -18, "edge")]
    return c + [B(3.4, 2.8, 3, 0, 4, 14.6, "gold"), B(1.2, 1, 3, 0, 4, 17, "iron")]
def look_c():   # the literal chain-sword: teeth running round a thick bar
    c = [B(2.4, 2.4, 8, 0, 4, 10, "wrap"), B(8, 4.4, 5, 0, 4, 4, "iron"), B(4, 4.8, 1.4, 0, 4, 4, "gold"), B(5, 2, 20, 0, 4, -8, "nether"), B(1.2, 2.2, 17, 0, 4, -7.5, "bronze")]
    for k in range(7):
        z = .5 - k * 2.8
        c += [B(2, 1.2, 1.4, -3.3, 4, z, "tooth", ry=28), B(2, 1.2, 1.4, 3.3, 4, z - 1.2, "tooth", ry=-28)]
    return c + [B(2.4, 1.2, 2, 0, 4, -18.8, "tooth"), B(3, 2.8, 2.6, 0, 4, 14.6, "iron")]
LOOKS = {"A": ("A  THE SICKLE SWORD: what a Mesopotamian king carried", look_a), "B": ("B  THE GREAT BLADE: the epic's giant sword, gold guard", look_b),
         "C": ("C  THE TOOTHED BLADE: a literal chain-sword", look_c)}

def geometry(boxes):
    """Boxes -> Bedrock geometry; each material is an 8 x 8 swatch of a 64 x 8 sheet. A yawed box becomes a rotated cube."""
    cubes = []
    for (sx, sy, sz), (x, y, z), (rx, ry, rz), mat in boxes:
        u = MATS.index(mat) * 8
        cube = {"origin": [round(x - sx / 2, 3), round(y - sy / 2, 3), round(z - sz / 2, 3)], "size": [sx, sy, sz],
                "uv": {f: {"uv": [u, 0], "uv_size": [min(8, max(1, round(a))), min(8, max(1, round(b)))]} for f, a, b in
                       (("north", sx, sy), ("south", sx, sy), ("east", sz, sy), ("west", sz, sy), ("up", sx, sz), ("down", sx, sz))}}
        if ry: cube.update({"pivot": [x, y, z], "rotation": [0, -ry, 0]})
        cubes.append(cube)
    return cubes

def icon(look):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = {k: tuple(D.PAL[k][0]) + (255,) for k in MATS}
    d.line([(2, 13), (5, 10)], fill=col["wrap"], width=2); d.point([(1, 14)], fill=col["gold"])
    if look == "A":
        d.line([(5, 10), (8, 7)], fill=col["bronze"], width=1); d.line([(8, 7), (12, 7), (14, 4), (13, 1), (10, 1)], fill=col["bronze"], width=2); d.line([(4, 9), (6, 11)], fill=col["gold"])
    else:
        d.line([(6, 9), (13, 2)], fill=col["nether"], width=3); d.line([(3, 8), (7, 12)], fill=col["gold"] if look == "B" else col["iron"], width=2)
        if look == "B": d.line([(7, 8), (12, 3)], fill=col["gold"]); d.line([(8, 9), (14, 3)], fill=col["edge"]); d.point([(14, 1)], fill=col["edge"])
        else:
            for k in range(4): d.point([(5 + k * 2, 7 - k * 2), (9 + k * 2, 9 - k * 2)], fill=col["tooth"])
    return im

def hilt_icon():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(3, 12), (7, 8)], fill=(112, 52, 38, 255), width=2); d.line([(5, 5), (11, 11)], fill=(226, 176, 60, 255), width=2)
    d.line([(9, 6), (11, 4)], fill=(74, 64, 70, 255), width=3); d.point([(11, 2), (12, 4), (13, 3)], fill=(150, 140, 150, 255)); d.point([(2, 13)], fill=(248, 208, 90, 255))
    return im

def sheet(path):
    W, Hh, S = 520, 250, 9
    out = Image.new("RGB", (W * 2 + 120, (Hh + 30) * 3), (20, 16, 20)); d = ImageDraw.Draw(out)
    try: font = ImageFont.load_default(20)
    except TypeError: font = ImageFont.load_default()
    for r, (k, (title, f)) in enumerate(LOOKS.items()):
        y = r * (Hh + 30); d.text((12, y + 4), title + ("" if k == LOOK else ""), fill=(240, 225, 190), font=font)
        for c, (yaw, pitch) in enumerate(((90, 0), (55, 0))):
            D.rng.seed(3); out.paste(D.render([(s, (p[0], p[1] + 8, p[2]), rot, m) for s, p, rot, m in f()], yaw, W, Hh, S), (c * W, y + 30))
        big = icon(k).resize((112, 112), Image.NEAREST); out.paste(big, (W * 2, y + 90), big)
    out.save(path)

def main():
    # items
    base = lambda ident, ic, extra, cat="equipment": {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": ident, "menu_category": {"category": cat}},
            "components": {"minecraft:icon": {"textures": {"default": ic}}, "minecraft:max_stack_size": 1, **extra}}}
    wj(H + "/items/gilgamesh_chainsword.json", base("qol:gilgamesh_chainsword", "qol_chainsword", {"minecraft:hand_equipped": True, "minecraft:damage": 10, "minecraft:enchantable": {"slot": "all", "value": 15}}))
    wj(H + "/items/chainsword_out.json", base("qol:chainsword_out", "qol_chainsword_out", {"minecraft:hand_equipped": True, "minecraft:damage": 1, "minecraft:enchantable": {"slot": "all", "value": 15}}))
    wj(H + "/items/broken_hilt.json", base("qol:broken_hilt", "qol_broken_hilt", {}, "items"))
    for suffix, fv, chain, extra in (("", "1.21.60", "minecraft:iron_chain", {"unlock": {"context": "AlwaysUnlocked"}}), ("_b", "1.20.10", "minecraft:chain", {"unlock": {"context": "AlwaysUnlocked"}}), ("_c", "1.12", "minecraft:chain", {"priority": 0})):
        wj(H + f"/recipes/qol_chainsword{suffix}.json", {"format_version": fv, "minecraft:recipe_shapeless": {"description": {"identifier": "qol:qol_chainsword" + suffix}, "tags": ["crafting_table"],
           "ingredients": [{"item": "qol:broken_hilt"}, {"item": chain}, {"item": "minecraft:netherite_ingot"}], "result": {"item": "qol:gilgamesh_chainsword"}, **extra}})
    # the thrown sword: a script moves it (scripts/chainsword.js), so no physics, no damage to it
    wj(H + "/entities/chainsword_thrown.json", {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": "qol:chainsword_thrown", "is_spawnable": False, "is_summonable": True, "is_experimental": False},
       "components": {"minecraft:type_family": {"family": ["qol_weapon", "inanimate"]}, "minecraft:collision_box": {"width": 0.1, "height": 0.1},
                      "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": False}]}, "minecraft:physics": {"has_gravity": False, "has_collision": False},
                      "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}}}})
    wj(RP + "/entity/chainsword_thrown.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:chainsword_thrown",
       "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/entity/qol_chainsword"}, "geometry": {"default": "geometry.qol_chainsword"},
       "animations": {"point": "animation.qol_chainsword.point"}, "scripts": {"animate": ["point"]}, "render_controllers": ["controller.render.default"]}}})
    wj(RP + "/animations/qol_chainsword.animation.json", {"format_version": "1.8.0", "animations": {"animation.qol_chainsword.point": {"loop": True, "bones": {"body": {"rotation": ["-query.target_x_rotation", "-query.target_y_rotation", 0.0]}}}}})
    # 2.87.0: painted boxes (design/held.py). One sword for the throw and, smaller, for the hand; when it is thrown it goes with its handle, and the hand keeps only the chain (his word, 2026-12-30)
    # 2.88.0: five of them (T47): Gilgamesh's; with Humbaba's eye, whole, cracked and falling apart; Humbaba's own, all light. The violet shines in the dark (entity_emissive_alpha)
    desc = lambda n, w, h: {"identifier": "geometry." + n, "texture_width": w, "texture_height": h, "visible_bounds_width": 4, "visible_bounds_height": 3, "visible_bounds_offset": [0, 0.5, 0]}
    first, third = "context.is_first_person == 1.0", "context.is_first_person == 0.0"; P = list(held.REST); bind = {"name": "gun", "pivot": [0, 0, 0], "binding": "q.item_slot_to_bone_name(context.item_slot)"}
    # T52: under the barrel of a gun it is drawn by the gun; in the left hand it is then not drawn a second time
    UNDER = "context.item_slot == 'off_hand' && q.is_item_name_any('slot.weapon.mainhand', 0, " + ", ".join(f"'qol:{k}_{m}'" for k in ("laser_gun", "laser_shotgun", "laser_rifle", "postal_shotgun", "postal_rifle", "nailgun", "chocolate_hose") for m in ("iron", "copper", "gold")) + ")"
    # in the hand: `gun` is held exactly like the laser guns, which he saw and approved; `tilt` raises the blade from there; `blade` turns its edge down
    def in_hand(item, n, sheet, pic, raised, material="entity_alphatest"):
        cu, w, h = sheet.cubes(); wj(f"{RP}/models/entity/{n}.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [{"description": desc(n, w, h), "bones": [bind, {"name": "tilt", "parent": "gun", "pivot": P}, {"name": "blade", "parent": "tilt", "pivot": P, **({"rotation": [0, 0, 90]} if raised else {}), "cubes": held.in_hand(cu)}]}]})
        wj(f"{RP}/attachables/qol_{item}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": "qol:" + item, "materials": {"default": material}, "textures": {"default": pic}, "geometry": {"default": "geometry." + n},
            "animations": {"first": "animation.qol_laser_gun.first", "third": "animation.qol_laser_gun.third", **({"lift_first": "animation.qol_held_sword.first", "lift_third": "animation.qol_held_sword.third", "under": "animation.qol_held_sword.under"} if raised else {})},
            "scripts": {"animate": [{"first": first}, {"third": third}] + ([{"lift_first": first}, {"lift_third": third}, {"under": UNDER}] if raised else [])}, "render_controllers": ["controller.render.qol_laser_gun"]}}})
    wj(RP + "/animations/qol_held_sword.animation.json", {"format_version": "1.8.0", "animations": {"animation.qol_held_sword.first": {"loop": True, "bones": {"tilt": {"rotation": [-52, -12, 0], "scale": 0.8}}}, "animation.qol_held_sword.under": {"loop": True, "bones": {"tilt": {"scale": 0.0}}}, "animation.qol_held_sword.third": {"loop": True, "bones": {"tilt": {"rotation": [-38, 0, 0]}}}}})
    geos = []
    for stage, (item, tail) in enumerate((("gilgamesh_chainsword", ""), ("chainsword_eyed", "_eyed"), ("chainsword_glimmer", "_glimmer"), ("chainsword_breaking", "_breaking"), ("chainsword_awake", "_awake"))):
        sh = held.sword(stage=stage); cu, w, h = sh.cubes(); pic = "textures/entity/qol_chainsword" + tail; sh.image().save(f"{RP}/{pic}.png"); geos.append({"description": desc("qol_chainsword" + tail, w, h), "bones": [{"name": "body", "pivot": [0, 4, 0], "cubes": cu}]})
        in_hand(item, f"qol_chainsword{tail}_held", sh, pic, True, "entity_emissive_alpha" if stage else "entity_alphatest")
    wj(RP + "/models/entity/qol_chainsword.geo.json", {"format_version": "1.12.0", "minecraft:geometry": geos})
    sh = held.chain(); sh.image().save(RP + "/textures/attachable/qol_chainsword_out.png"); in_hand("chainsword_out", "qol_chainsword_out_held", sh, "textures/attachable/qol_chainsword_out", False)
    # the thrown one shows which sword it is
    names = ["plain", "eyed", "glimmer", "breaking", "awake"]; tails = [""] + ["_" + n for n in names[1:]]; pick = lambda a: f"Array.{a}[q.property('qol:blade')]"
    p = H + "/entities/chainsword_thrown.json"; e = json.load(open(p)); e["minecraft:entity"]["description"]["properties"] = {"qol:blade": {"type": "int", "range": [0, 4], "default": 0, "client_sync": True}}; wj(p, e)
    p = RP + "/entity/chainsword_thrown.entity.json"; e = json.load(open(p)); d = e["minecraft:client_entity"]["description"]; d["materials"] = {"default": "entity_alphatest", "lit": "entity_emissive_alpha"}; d["textures"] = {("default" if not t else n): "textures/entity/qol_chainsword" + t for n, t in zip(names, tails)}
    d["geometry"] = {("default" if not t else n): "geometry.qol_chainsword" + t for n, t in zip(names, tails)}; d["render_controllers"] = ["controller.render.qol_chainsword"]; wj(p, e); keys = ["default"] + names[1:]
    wj(RP + "/render_controllers/qol_chainsword.json", {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_chainsword": {"arrays": {"geometries": {"Array.geos": ["Geometry." + k for k in keys]}, "textures": {"Array.skins": ["Texture." + k for k in keys]}, "materials": {"Array.mats": ["Material.default"] + ["Material.lit"] * 4}},
        "geometry": pick("geos"), "materials": [{"*": pick("mats")}], "textures": [pick("skins")]}}})
    # the items: Humbaba's eye, and the sword it goes into. 2031 blows, as netherite; the bar has a little more, so that the game never breaks it before scripts/chainsword.js turns it
    def item(i, comps, cat="equipment"): wj(f"{H}/items/{i}.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:" + i, "menu_category": {"category": cat}}, "components": {"minecraft:icon": {"textures": {"default": "qol_" + i}}, "minecraft:max_stack_size": 1, **comps}}})
    item("humbaba_eye", {}, "items"); worn = {"minecraft:hand_equipped": True, "minecraft:damage": 10, "minecraft:enchantable": {"slot": "all", "value": 15}, "minecraft:durability": {"max_durability": 2060}}
    item("chainsword_eyed", worn); item("chainsword_glimmer", worn, "none"); item("chainsword_breaking", worn, "none"); item("chainsword_awake", {"minecraft:hand_equipped": True, "minecraft:damage": 15, "minecraft:enchantable": {"slot": "all", "value": 15}}, "none")
    for x, fv, extra in (("", "1.21.60", {"unlock": {"context": "AlwaysUnlocked"}}), ("_b", "1.20.10", {"unlock": {"context": "AlwaysUnlocked"}}), ("_c", "1.12", {"priority": 0})): wj(f"{H}/recipes/chainsword_eyed{x}.json", {"format_version": fv, "minecraft:recipe_shapeless": {"description": {"identifier": f"qol:chainsword_eyed{x}"}, "tags": ["crafting_table"], "ingredients": [{"item": "qol:gilgamesh_chainsword"}, {"item": "qol:humbaba_eye"}], "result": {"item": "qol:chainsword_eyed"}, **extra}})
    link = Image.new("RGBA", (8, 8), (0, 0, 0, 0)); d = ImageDraw.Draw(link); d.ellipse([1, 1, 6, 6], outline=(150, 152, 162, 255), width=2); os.makedirs(RP + "/textures/particle", exist_ok=True); link.save(RP + "/textures/particle/qol_chain.png")
    wj(RP + "/particles/qol_chain_link.json", {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": "qol:chain_link",
       "basic_render_parameters": {"material": "particles_alpha", "texture": "textures/particle/qol_chain"}},
       "components": {"minecraft:emitter_rate_instant": {"num_particles": 1}, "minecraft:emitter_lifetime_once": {"active_time": 0}, "minecraft:emitter_shape_point": {},
                      "minecraft:particle_lifetime_expression": {"max_lifetime": 0.12},
                      "minecraft:particle_appearance_billboard": {"size": [0.14, 0.14], "facing_camera_mode": "lookat_xyz", "uv": {"texture_width": 8, "texture_height": 8, "uv": [0, 0], "uv_size": [8, 8]}}}}})
    p = RP + "/textures/item_texture.json"; it = json.load(open(p))
    it["texture_data"].update({"qol_chainsword": {"textures": "textures/items/qol_chainsword"}, **{"qol_" + k: {"textures": "textures/items/qol_" + k} for k in ("chainsword_out", "broken_hilt", "humbaba_eye", "chainsword_eyed", "chainsword_glimmer", "chainsword_breaking", "chainsword_awake")}})
    wj(p, it)
    names = {"item.qol:gilgamesh_chainsword": "Gilgamesh's Chainsword", "item.qol:chainsword_out": "Gilgamesh's Chain", "item.qol:broken_hilt": "Broken Hilt", "entity.qol:chainsword_thrown.name": "Gilgamesh's Blade", "item.qol:humbaba_eye": "Eye of Humbaba", **{f"item.qol:chainsword_{k}": "Gilgamesh's Chainsword" for k in ("eyed", "glimmer", "breaking")}, "item.qol:chainsword_awake": "Humbaba's Cursed Chainsword"}
    p = RP + "/texts/en_US.lang"; L = open(p).read().rstrip("\n").split("\n"); had = {l.split("=")[0]: j for j, l in enumerate(L)}
    for k, v in names.items():
        if k in had: L[had[k]] = f"{k}={v}"
        else: L.append(f"{k}={v}")
    open(p, "w").write("\n".join(L) + "\n")
    print("chainsword made, look", LOOK)
if __name__ == "__main__": main()
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
