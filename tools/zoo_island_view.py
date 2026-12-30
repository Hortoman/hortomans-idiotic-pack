#!/usr/bin/env python3
"""The zoo's island as blocks: from the air, from above, and from eye height.   python3 tools/zoo_island_view.py OUTDIR [name ...]"""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from zoo_common import dump, color, COLORS
from voxel_view import shoot
COLORS.update({"andesite": (136, 136, 137), "snow": (244, 248, 250), "clay": (160, 166, 179), "netherrack": (104, 42, 40), "crimson_nylium": (138, 30, 30), "blackstone": (46, 40, 46), "soul_soil": (76, 58, 46), "end_stone": (220, 222, 158), "obsidian": (24, 16, 36), "purpur_block": (170, 126, 170), "purpur_pillar": (174, 130, 174), "end_bricks": (218, 224, 162), "cherry_leaves": (232, 170, 200), "cherry_log": (56, 34, 44), "birch_leaves": (110, 146, 72), "spruce_leaves": (52, 86, 56), "oak_leaves": (66, 116, 40), "birch_log": (214, 210, 200), "nether_wart_block": (116, 8, 10), "warped_wart_block": (24, 122, 124), "crimson_stem": (100, 30, 60), "warped_stem": (50, 100, 100), "mossy_cobblestone": (100, 116, 84), "polished_blackstone_bricks": (50, 44, 52), "chiseled_red_sandstone": (180, 96, 34), "short_grass": (110, 160, 70), "fern": (92, 142, 62), "poppy": (200, 40, 30), "dandelion": (240, 210, 40), "azure_bluet": (220, 226, 216), "cornflower": (70, 100, 200), "oxeye_daisy": (230, 230, 220), "waterlily": (50, 120, 40), "spruce_fence": (105, 78, 46), "end_rod": (240, 230, 220), "crimson_roots": (150, 20, 40), "crimson_fungus": (190, 40, 30), "grass_path": (158, 132, 74), "gravel": (134, 128, 126), "cobblestone_wall": (112, 112, 112), "spruce_log": (62, 42, 24)})
THIN = {"short_grass", "fern", "deadbush", "waterlily", "poppy", "dandelion", "azure_bluet", "cornflower", "oxeye_daisy", "crimson_roots", "crimson_fungus", "iron_chain", "iron_bars", "spruce_fence", "lantern", "ladder", "wall_sign", "stone_button"}
Y0, Y1 = 48, 128
def grid_of(d):
    H = max(-r["x0"] for r in d["land"][:1]); g = np.zeros((2 * H, Y1 - Y0, 2 * H), np.uint8); names = [""]
    for a, b, c, e, f, h, t in d["ops"]:
        n = t.split(" ")[0]
        if f < Y0 or b >= Y1: continue
        if n == "air" or n.startswith("light_block") or n == "barrier": v = 0
        else:
            if n not in names: names.append(n)
            v = names.index(n)
        g[max(0, a + H):e + H + 1, max(0, b - Y0):f - Y0 + 1, max(0, c + H):h + H + 1] = v
    return g, names, H
def palette(names): return [(0, 0, 0, 0)] + [(*color(n), .45 if n in THIN or n == "glass" else .7 if n == "water" or "stained" in n else 1) for n in names[1:]]
def above(g, names, S=3):
    pal = np.array([color(n) if n else (0, 0, 0) for n in names], float); solid = g > 0; top = g.shape[1] - 1 - solid[:, ::-1].argmax(1); t = np.take_along_axis(g, top[:, None, :], 1)[:, 0]
    c = pal[t]; gx, gz = np.gradient(top.astype(float)); lit = np.clip(1 + (gx + gz) * .1, .55, 1.35) * (.9 + .012 * np.clip(top - 16, -8, 40)); return Image.fromarray(np.clip(c * lit[..., None], 0, 255).astype(np.uint8).transpose(1, 0, 2)).resize((g.shape[0] * S, g.shape[2] * S), 0)
VIEWS = {"air_sw": ((-300, 190, 330), (0, 60, 0), 62), "air_ne": ((290, 180, -310), (0, 62, 10), 62), "mountain": ((30, 72, -60), (88, 96, -150), 78), "lake": ((-34, 69, 82), (-96, 66, 88), 84), "road": ((141, 66.6, 46), (138, 66, 110), 84), "avenue": ((112, 66, 1), (200, 68, 0), 80), "gate_mars": ((176, 67, -176), (200, 70, -200), 80), "gate_nether": ((-172, 67, 172), (-196, 70, 197), 80), "gate_end": ((172, 67, 172), (196, 70, 197), 80), "woods": ((-70, 67, -110), (-110, 68, -140), 84), "tunnel": ((22, 67, -139), (70, 67, -140), 80)}
if __name__ == "__main__":
    out = sys.argv[1]; d = dump(); g, names, H = grid_of(d); P = palette(names); above(g, names).save(f"{out}/island_above.png")
    for n in sys.argv[2:] or VIEWS:
        e, l, fov = VIEWS[n]; q = lambda v: (v[0] + H, v[1] - Y0, v[2] + H); shoot(g, P, q(e), q(l), 1100, 720, fov, sun=(-.5, .75, .42), haze=1500 if n.startswith("air") else 700, steps=1500).save(f"{out}/island_{n}.png"); print(n)
