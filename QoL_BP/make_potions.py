#!/usr/bin/env python3
"""2.20.0: the Foreskin potion drawn like a vanilla bottle with a foreskin round its rim, and its splash version. Run: python3 make_potions.py"""
import json, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
def rj(p): return json.load(open(p))
# k outline, w glass shine, g glass, l/m/d liquid, c cork, C cork dark, f/F/s foreskin
PAL = {"k": (38, 38, 48), "w": (255, 255, 255), "g": (196, 214, 226), "l": (255, 130, 170), "m": (226, 62, 120), "d": (158, 30, 82), "c": (168, 122, 76), "C": (108, 76, 46), "f": (240, 190, 160), "F": (214, 148, 122), "s": (160, 96, 80)}
DRINK = ["................", "......cccc......", "......CccC......", "....sffffffs....", "....FfssssfF....", "....sF.kk.Fs....", "......kggk......", ".....kgwggk.....",
         "....kgwllllk....", "...kgwlmmmmmk...", "...kglmmmmmmk...", "...kgmmmmmmdk...", "...kgmmmmmddk...", "....kmmmdddk....", ".....kkkkkk.....", "................"]
SPLASH = ["................", ".......cc.......", "......cCCc......", "....sffffffs....", "....FfssssfF....", "...ksF.gg.Fsk...", "..kgg.kggk.ggk..", "..kgkkgwggkkgk..",
          "...kkgwllllkk...", "...kgwlmmmmmk...", "..kgwlmmmmmmmk..", "..kglmmmmmmmdk..", "..kgmmmmmmmddk..", "...kmmmmmdddk...", "....kkkkkkkk....", "................"]
for name, art in (("regen_potion", DRINK), ("splash_regen_potion", SPLASH)):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(art):
        assert len(row) == 16, (name, y)
        for x, ch in enumerate(row):
            if ch != ".": im.putpixel((x, y), PAL[ch] + (255,))
    im.save(f"{RP}/textures/items/qol_{name}.png")
wj(H + "/items/splash_regen_potion.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:splash_regen_potion", "menu_category": {"category": "items"}}, "components": {
    "minecraft:icon": {"textures": {"default": "qol_splash_regen_potion"}}, "minecraft:max_stack_size": 16,
    "minecraft:throwable": {"do_swing_animation": True, "launch_power_scale": 1.0}, "minecraft:projectile": {"projectile_entity": "qol:splash_regen"}}}})
wj(H + "/entities/splash_regen.json", {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": "qol:splash_regen", "is_spawnable": False, "is_summonable": True, "is_experimental": False},
    "component_groups": {"qol:despawn": {"minecraft:instant_despawn": {}}},
    "components": {"minecraft:type_family": {"family": ["qol_thrown", "inanimate"]}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": False}]}, "minecraft:collision_box": {"width": 0.25, "height": 0.25}, "minecraft:projectile": {"on_hit": {"stick_in_ground": {}}, "power": 0.6, "gravity": 0.05, "angle_offset": -20.0},
        "minecraft:physics": {}, "minecraft:timer": {"looping": False, "time": 8.0, "time_down_event": {"event": "qol:despawn"}}},
    "events": {"qol:despawn": {"add": {"component_groups": ["qol:despawn"]}}}}})
wj(RP + "/entity/splash_regen.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:splash_regen", "materials": {"default": "snowball"},
    "textures": {"default": "textures/items/qol_splash_regen_potion"}, "geometry": {"default": "geometry.item_sprite"}, "render_controllers": ["controller.render.item_sprite"],
    "animations": {"flying": "animation.actor.billboard"}, "scripts": {"animate": ["flying"]}}}})
for suffix, fv, extra in (("", "1.21.60", {"unlock": {"context": "AlwaysUnlocked"}}), ("_b", "1.20.10", {"unlock": {"context": "AlwaysUnlocked"}}), ("_c", "1.12", {"priority": 0})):
    wj(f"{H}/recipes/qol_splash_regen{suffix}.json", {"format_version": fv, "minecraft:recipe_shapeless": {"description": {"identifier": f"qol:qol_splash_regen{suffix}"}, "tags": ["crafting_table"],
        "ingredients": [{"item": "qol:regen_potion"}, {"item": "minecraft:gunpowder"}], "result": {"item": "qol:splash_regen_potion", "count": 1}, **extra}})
p = RP + "/textures/item_texture.json"; t = rj(p); t["texture_data"]["qol_splash_regen_potion"] = {"textures": "textures/items/qol_splash_regen_potion"}; wj(p, t)
names = {"item.qol:splash_regen_potion": "Splash Foreskin Regeneration Potion", "entity.qol:splash_regen.name": "Splash Potion"}
p = RP + "/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")
print("potions made")
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
