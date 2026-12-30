#!/usr/bin/env python3
"""The temple of the black pharaoh on Mars in the real canyon, from its own blocks.   python3 tools/tomb_view.py OUTDIR [view ...]   (TOMB=grid.npz skips the build)"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BP = os.path.join(HERE, "..", "QoL_BP"); sys.path[:0] = [HERE, BP]
from voxel_view import shoot
RGB = {"smooth_sandstone": (223, 214, 170), "sandstone": (208, 190, 140), "cut_sandstone": (217, 206, 159), "glass": (190, 220, 225), "farmland": (90, 58, 35), "wheat": (190, 170, 70), "beetroot": (110, 120, 50), "water": (60, 90, 200), "iron_trapdoor": (200, 200, 200), "red_sand": (190, 102, 33), "red_sandstone": (186, 99, 29), "smooth_red_sandstone": (181, 97, 31), "cut_red_sandstone": (189, 101, 31), "chiseled_red_sandstone": (183, 96, 27), "hardened_clay": (152, 94, 67), "orange_terracotta": (161, 83, 37), "red_terracotta": (143, 61, 46), "white_terracotta": (209, 178, 161), "brown_terracotta": (77, 51, 35), "yellow_terracotta": (186, 133, 35), "light_gray_terracotta": (135, 106, 97), "blue_terracotta": (74, 59, 91),
       "gold_block": (246, 208, 61), "raw_gold_block": (221, 169, 46), "lapis_block": (30, 67, 140), "iron_block": (220, 220, 220), "iron_bars": (136, 139, 135), "verdant_froglight": (229, 244, 228), "ochre_froglight": (250, 245, 206), "soul_lantern": (110, 220, 225), "shroomlight": (245, 160, 80), "sea_lantern": (200, 230, 220), "blackstone": (42, 35, 40), "polished_blackstone": (53, 48, 56), "polished_blackstone_bricks": (48, 42, 49), "cracked_polished_blackstone_bricks": (44, 37, 43), "gilded_blackstone": (90, 66, 40), "obsidian": (18, 12, 28), "crying_obsidian": (50, 15, 95), "black_concrete": (10, 12, 16),
       "smooth_basalt": (72, 72, 78), "basalt": (73, 72, 77), "deepslate_tiles": (54, 54, 55), "sculk": (13, 32, 38), "nether_wart_block": (114, 3, 2), "bone_block": (229, 225, 207), "oak_planks": (162, 130, 78), "gravel": (131, 127, 126), "bedrock": (85, 85, 85), "granite": (149, 103, 86), "smooth_stone": (158, 158, 158), "polished_andesite": (132, 135, 133), "cobbled_deepslate": (77, 77, 80), "red_wool": (160, 39, 34), "iron_chain": (60, 65, 80), "observer": (98, 98, 98), "chiseled_stone_bricks": (120, 119, 120), "infested_chiseled_stone_bricks": (120, 119, 120), "web": (228, 233, 234)}
def scene():
    if os.environ.get("TOMB"): z = np.load(os.environ["TOMB"]); g, names = z["grid"], list(z["names"])
    else:
        import mars_tomb as T; T.master(); g, names = np.where(T.grid > 0, T.grid, T.ground), T.names
    base = [n.split("{")[0] for n in names]; odd = {b for b in base if b not in RGB and b not in ("", "air")}; print("plain colour:", *sorted(odd)[:60])
    pal = [(0, 0, 0, 0), (0, 0, 0, 0)] + [(*next((RGB[k] for k in (b, b.replace("_slab", ""), b.replace("_stairs", "")) if k in RGB), (150, 100, 70)), .5 if b in ("glass", "iron_bars", "iron_chain", "web") else 1) for b in base[2:]]
    return g.transpose(0, 2, 1), pal
#        eye and look: dx, y, dz from the landing pad
VIEWS = {"spawn": ((0, 146, -6), (0, 134, 60)), "air": ((-74, 215, -28), (0, 95, 105)), "town": ((40, 172, -34), (4, 140, 14)), "town_east": ((26, 156, 34), (46, 143, 6)), "balcony": ((0, 124, 33), (0, 92, 118)), "bridge": ((0, 60, 50), (0, 84, 118)), "court": ((0, 82, 79), (0, 76, 112)), "north": ((0, 66, 72), (0, 88, 40)), "high": ((60, 190, 40), (0, 95, 135)),
         "hall": ((0, 60, 123), (0, 64, 146)), "scales": ((9, 49, 175), (-2, 47, 186)), "gallery": ((-34, 44.6, 203), (-34, 62, 182)), "coffin": ((0, 90, 163), (0, 86, 204)), "hole": ((0, 86, 177.5), (0, 72, 192)), "gate": ((0, 64, 203), (0, 66, 212))}
if __name__ == "__main__":
    out = sys.argv[1]; v, pal = scene()
    for n, (e, l) in VIEWS.items():
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        shoot(v, pal, (e[0] + 80.5, e[1], e[2] + 33.5), (l[0] + 80.5, l[1], l[2] + 33.5), 900, 640, sun=(.45, .75, -.4)).save(os.path.join(out, f"tomb_{n}.png")); print(n, end=" ", flush=True)
