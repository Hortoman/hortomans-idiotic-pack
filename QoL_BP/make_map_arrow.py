#!/usr/bin/env python3
"""The arrow of the player in the middle of the map: sixteen headings, 00 south (a yaw of 0) and then clockwise (QoL_RP/textures/ui/qol_map_arrow_<heading>.png).

  uv run -q --with pillow --with numpy python make_map_arrow.py        (from QoL_BP)

White and blue, the one pair of colours no land, mark or sticker has; a dark line and a pale rim keep it apart from snow and from the night sea alike.
Each heading is drawn point by point, never turned as a picture: 28 points on 14 units are two whole pixels a point on a phone at interface scale 4.
"""
import math
import os

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "QoL_RP", "textures", "ui")
POINTS = 28
LEFT, RIGHT, LINE, RIM = (255, 255, 255), (64, 158, 246), (14, 18, 30), (236, 244, 255)


def arrow(heading):
    a, c = (heading + 8) * math.pi / 8, (POINTS - 1) / 2
    im = np.zeros((POINTS, POINTS, 4), "uint8")
    side = np.zeros((POINTS, POINTS), int)
    for y in range(POINTS):
        for x in range(POINTS):
            u, v = (x - c) * math.cos(a) + (y - c) * math.sin(a), -(x - c) * math.sin(a) + (y - c) * math.cos(a)
            if v >= -10.4 and abs(u) <= (v + 10.8) * 0.43 and v <= 8.6 - (1 - min(1, abs(u) / 8.3)) * 5:
                side[y, x] = -1 if u < 0 else 1
    grow = lambda m: m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    line = grow(side != 0)
    im[grow(line)] = (*RIM, 255)
    im[line] = (*LINE, 255)
    im[side < 0] = (*LEFT, 255)
    im[side > 0] = (*RIGHT, 255)
    return Image.fromarray(im, "RGBA")


if __name__ == "__main__":
    for k in range(16):
        arrow(k).save(os.path.join(OUT, f"qol_map_arrow_{k:02d}.png"), optimize=True)
