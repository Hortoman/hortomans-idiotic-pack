#!/usr/bin/env python3
"""The rooms of the safari from their gates and from above, in half blocks.   python3 tools/safari_view.py OUTDIR [key ...]"""
import sys, os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from zoo_common import dump, color, COLORS
from zoo_island_view import halves, THIN, LAMPS
from voxel_view import shoot, glow_of
COLORS.update({"pearlescent_froglight": (240, 220, 235), "pink_stained_glass": (240, 150, 180), "tube_coral_block": (50, 90, 200), "fire_coral_block": (170, 40, 50), "horn_coral_block": (210, 190, 60), "bubble_coral_block": (160, 30, 160), "green_terracotta": (76, 83, 42), "cyan_terracotta": (87, 91, 91), "light_blue_terracotta": (113, 108, 138), "gray_terracotta": (58, 42, 36), "lime_terracotta": (103, 117, 53), "red_mushroom_block": (190, 40, 38), "mushroom_stem": (214, 206, 192), "dark_oak_log": (60, 46, 26), "stripped_dark_oak_log": (96, 72, 44), "oak_log": (110, 86, 52), "jungle_leaves": (56, 110, 36), "dark_oak_leaves": (58, 96, 34), "jungle_log": (86, 68, 28), "kelp": (70, 120, 40), "seagrass": (60, 130, 40), "large_fern": (92, 142, 62), "stripped_spruce_log": (116, 90, 54), "tuff": (108, 109, 102)})
VIEWS = {"gate": ((23.5, 3.4, 2), (24, 6, 30), 92), "corner": ((3.5, 15.5, 4), (30, 3, 30), 88), "side": ((41, 12.5, 6), (12, 4, 34), 88)}
VIEWS_SEA = {"gate": ((23.5, 2.6, 24), (23.5, 5, 40), 96), "corner": ((4, 15, 3), (28, 4, 34), 88), "side": ((23.5, 2.6, 34), (36, 7, 18), 96)}
def room(d, r, out):
    x0, y, f, s = r["x0"], r["y"], r["front"], r["into"]; zlo = min(f, f + s * 49); g, names = halves(d["ops"], x0 - 1, x0 + 49, y - 1, y + 22, zlo, zlo + 50); sea = r["key"] == "sea"
    P = [(0, 0, 0, 0)] + [(*color(n), .1 if n == "glass" else .045 if sea and n == "water" else .6 if n == "water" else .5 if n in THIN or n in ("kelp", "seagrass", "large_fern") else 1) for n in names[1:]]
    ids = {k: LAMPS[n] if n != "sea_lantern" else (.03, .05, .055) for k, n in enumerate(names) if n in LAMPS}; ids.update({k: (.05, .045, .05) for k, n in enumerate(names) if n == "pearlescent_froglight"}); gl = glow_of(g, ids, 4, 9, 2.0) if ids else None; tiles = []
    for n, (e, l, fov) in (VIEWS_SEA if sea else VIEWS).items():
        q = lambda v: ((v[0] + 1) * 2, (v[1] + 1) * 2, ((f + s * (v[2] + 1)) - zlo + .5) * 2); dim = r["key"] in ("night", "undergrowth")
        tiles.append(shoot(g, P, q(e), q(l), 900, 590, fov, sun=(.35, .8, .45 * -s), haze=330 if sea else 900, sky=np.array((20, 60, 110) if sea else (90, 100, 110), np.float32), ambient=.42 if dim else .62, direct=.5 if not dim else .38, glow=gl))
    W = Image.new("RGB", (2700, 590)); [W.paste(t, (900 * i, 0)) for i, t in enumerate(tiles)]; W.save(f"{out}/safari_{r['key']}.png"); print(r["key"])
if __name__ == "__main__":
    d = dump()
    for r in d["p"]["safari"]:
        if r.get("key") and r["key"] != "free" and (not sys.argv[2:] or r["key"] in sys.argv[2:]): room(d, r, sys.argv[1])
