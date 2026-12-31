#!/usr/bin/env python3
"""May an alpha have its own colours without a sheet of its own? Five samples, `qol:tint_sample`, hung over the board of the performance hall when its picture is due (scripts/zoo_lab.js).
Left half: painted as it should come out. Right half: one grey sheet, coloured by the game in two zones. Where both halves look alike, that way works on that device; the files cannot tell, and scripts cannot see it.
  1  `color` in the render controller, a controller for each zone of bones       any colour, zones made of bones. Others report that the game ignores it on animals of a pack (MCPE-183985)
  2  the same field with a masked skin: how solid the paint is says how much it takes   any colour, one zone, painted dot by dot
  3  the animal's dye (`minecraft:color`) with that skin                           one of 16 colours, one zone, painted
  4  two dyes (`minecraft:color2`), red paint takes one and green paint the other   16 x 16 colours, two zones, painted
  5  `overlay_color` on some bones                                                any colour laid over the paint, zones made of bones; it flattens the paint
In a masked sheet of the game itself 0 is a hole, 2 to 4 a dot that keeps its colour and 255 one that takes the tint (sheep, tame wolf, leather horse armour). Run from QoL_BP."""
import numpy as np
from PIL import Image
from make_zoo_lab import H, RP, flat, wj, write
SIDE, HIGH, ZONE, WIDE, DOT = 64, 13, 6, 10, 2                # the sheet; a sample, a zone and a half in 1/16 block; dots to a unit
RED, YELLOW = (.69, .18, .149), (.996, .847, .239)            # the dyes 14 and 4
RUST, SLATE, MOSS, NIGHT = (1, .52, .3), (.45, .68, 1), (.45, .85, .35), (.1, .2, .75)
KEEP = 4 / 255
WAYS = 5
def zones(way, v):
    """(as painted, as the grey sheet has it) for the upper and the lower zone; v: light and dark of the paint"""
    grey = np.stack([v, v * .96, v * .9], -1); tint = lambda c: grey * c; full = lambda q, a=1.: np.dstack([q, np.full(v.shape, a)]); only = lambda k: full(np.stack([v * (i == k) for i in range(3)], -1))
    if way == 0: return (full(tint(RUST)), full(grey)), (full(tint(SLATE)), full(grey))
    if way == 1: return (full(tint(MOSS)), full(grey)), (full(grey), full(grey, KEEP))
    if way == 2: return (full(tint(RED)), full(grey)), (full(grey), full(grey, KEEP))
    if way == 3: return (full(v[..., None] * RED), only(0)), (full(v[..., None] * YELLOW), only(1))
    return (full(grey * .5 + np.array(NIGHT) * .5), full(grey)), (full(grey), full(grey))
def sheet(way):
    im = Image.new("RGBA", (SIDE, SIDE)); write(im, 0, 0, str(way + 1), (255, 255, 255)); r = np.random.default_rng(3); w, h = WIDE * DOT, ZONE * DOT; y, x = np.mgrid[:h, :w]
    v = np.where((x + y) % 7 < 2, .55, .88) + r.uniform(-.08, .08, (h, w)); a = np.array(im); a[0:4, 10:14] = (10, 10, 12, 255)
    for i, pair in enumerate(zones(way, v)):
        for k, q in enumerate(pair): a[16 + i * h:16 + (i + 1) * h, k * w:(k + 1) * w] = np.round(q.clip(0, 1) * 255)
    return Image.fromarray(a)
def geometry():
    w, h, x = WIDE * DOT, ZONE * DOT, 8 - 1; part = lambda name, c: {"name": name, "pivot": [0, 0, 0], "cubes": c}; at = lambda k, i: flat(x + 36 + k * WIDE, .5 + (1 - i) * ZONE, WIDE, ZONE, [k * w, 16 + i * h], [w, h])
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_tint_sample", "texture_width": SIDE, "texture_height": SIDE, "visible_bounds_width": 3, "visible_bounds_height": 2, "visible_bounds_offset": [0, .5, 0]},
        "bones": [part("ground", flat(36, 0, 28, HIGH, [11, 1], [2, 2], -.3) + flat(37, 3, 5, 7, [0, 0], [5, 7])), part("painted", at(0, 0) + at(0, 1)), part("upper", at(1, 0)), part("lower", at(1, 1))]}]}
def main():
    rgb = lambda c: dict(zip("rgba", (*map(str, c), "1.0"))); way = "q.property('qol:way')"; ctl, use = {}, []
    def draw(name, bones, skin="default", when=None, **more):
        ctl[f"controller.render.qol_tint_{name}"] = {"arrays": {"textures": {"Array.sheets": [f"Texture.w{i}" for i in range(WAYS)]}}, "geometry": "Geometry.default", "materials": [{"*": f"Material.{skin}"}], "textures": [f"Array.sheets[{way}]"],
            "part_visibility": [{"*": False}, *({b: True} for b in bones)], **more}
        use.append({f"controller.render.qol_tint_{name}": when} if when else f"controller.render.qol_tint_{name}")
    both = ["upper", "lower"]
    draw("plain", ["ground", "painted"]); draw("upper", ["upper"], when=f"{way} == 0", color=rgb(RUST)); draw("lower", ["lower"], when=f"{way} == 0", color=rgb(SLATE))
    draw("mask", both, "mask", f"{way} == 1", color=rgb(MOSS)); draw("dye", both, "mask", f"{way} == 2"); draw("dyes", both, "two", f"{way} == 3")
    draw("over", ["upper"], when=f"{way} == 4", overlay_color=dict(rgb(NIGHT), a="0.5")); draw("under", ["lower"], when=f"{way} == 4")
    wj(f"{RP}/render_controllers/qol_tint_sample.json", {"format_version": "1.10.0", "render_controllers": ctl}); wj(f"{RP}/models/entity/qol_tint_sample.geo.json", geometry())
    wj(f"{RP}/entity/tint_sample.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:tint_sample", "materials": {"default": "entity_alphatest", "mask": "entity_alphatest_change_color", "two": "entity_alphatest_multicolor_tint"},
        "textures": {f"w{i}": f"textures/entity/qol_tint_{i + 1}" for i in range(WAYS)}, "geometry": {"default": "geometry.qol_tint_sample"}, "render_controllers": use}}})
    for i in range(WAYS): sheet(i).save(f"{RP}/textures/entity/qol_tint_{i + 1}.png", optimize=True)
    wj(f"{H}/entities/tint_sample.json", {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": "qol:tint_sample", "is_spawnable": False, "is_summonable": True, "is_experimental": False, "properties": {"qol:way": {"type": "int", "range": [0, WAYS - 1], "default": 0, "client_sync": True}}},
        "components": {"minecraft:type_family": {"family": ["qol_board"]}, "minecraft:color": {"value": 14}, "minecraft:color2": {"value": 4}, "minecraft:collision_box": {"width": .01, "height": .01}, "minecraft:physics": {"has_gravity": False, "has_collision": False},
            "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": False}]}}}})
if __name__ == "__main__": main()
