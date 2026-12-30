#!/usr/bin/env python3
"""Pictures of the Tower of Babel from the generator's own blocks, on a plain ground.   python3 tools/babel_view.py OUTDIR"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "QoL_BP")]
from voxel_view import shoot
import babel_tower as T
RGB = {"stone": (125, 125, 125), "cut": (216, 203, 155), "smooth": (223, 214, 170), "sand": (216, 203, 155), "brick": (122, 122, 122), "orange": (162, 84, 38), "cyan": (60, 145, 150), "gold": (246, 208, 62), "moss": (89, 110, 45),
       "lamp": (200, 230, 220), "azalea": (90, 115, 45), "fazalea": (130, 110, 90), "mossy": (105, 120, 95), "cracked": (115, 115, 115), "cobble": (120, 120, 120), "deep": (70, 70, 72), "web": (230, 230, 230), "carpet": (160, 40, 35), "shelf": (110, 85, 50), "lapis": (30, 67, 140), "water": (52, 95, 190)}
def scene():
    g = T.master(); W = 260; pad = (W - 192) // 2                    # room for the land round it
    v = np.zeros((W, 384, W), np.uint8); v[pad:pad + 192, :, pad:pad + 192] = np.where(g == T.AIRID, 0, g).transpose(0, 2, 1)
    n = len(T.KEYS); pal = [(0, 0, 0, 0)] + [(*RGB.get(k, RGB["cut"]), 0.7 if k == "water" else 1) if k != "air" else (0, 0, 0, 0) for k in T.KEYS] + [(104, 148, 70, 1), (134, 96, 67, 1)]
    out = np.ones((W, W), bool); out[pad:pad + 192, pad:pad + 192] = False
    v[:, 124:127, :][np.broadcast_to(out[:, None, :], (W, 3, W))] = n + 2; v[:, 127, :][out] = n + 1
    return v, pal, W / 2
if __name__ == "__main__":
    out = sys.argv[1]; v, pal, c = scene()
    for name, eye, look in [("far", (c + 250, 175, c + 190), (c, 215, c)), ("rim", (c + 97, 133, c + 40), (c - 5, 70, c - 20)), ("floor", (c + 54, 4, c + 30), (c + 30, 30, c - 20)), ("terrace", (c + 46, 134, c + 44), (c + 10, 160, c - 20)), ("hall", (c + 30, 14, c + 22), (c - 25, 13, c - 10)), ("top", (c + 22, 392, c + 26), (c, 376, c))]:
        shoot(v, pal, eye, look).save(os.path.join(out, f"babel_{name}.png")); print(name, flush=True)
