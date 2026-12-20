#!/usr/bin/env python3
"""Builds QoL_RP/textures/ui/qol_faces_01..10.png: ONE picture per idiot level with the faces laid out like die pips
(levels 1-9 on a 3x3 grid, level 10 on a 4x3 ring). hud_gen.py shows one of them per level, so the pack never has to draw n separate faces."""
import os
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
src = Image.open(os.path.join(here, "..", "QoL_RP", "textures", "ui", "qol_idiot.png")).convert("RGBA")
CELL, FACE = 88, 80
W, H = 4 * CELL, 3 * CELL
GRID = {i: (r, c) for i, (r, c) in enumerate((r, c) for r in range(3) for c in range(3))}
PIPS = {1: [4], 2: [0, 8], 3: [0, 4, 8], 4: [0, 2, 6, 8], 5: [0, 2, 4, 6, 8], 6: [0, 2, 3, 5, 6, 8], 7: [0, 2, 3, 4, 5, 6, 8], 8: [0, 1, 2, 3, 5, 6, 7, 8], 9: list(range(9))}
RING = [(r, c) for r in range(3) for c in range(4) if r in (0, 2) or c in (0, 3)]
face = src.resize((FACE, FACE), Image.LANCZOS)
for lv in range(1, 11):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if lv == 10:
        cells = [(c * CELL, r * CELL) for r, c in RING]
    else:  # the 3x3 grid sits in the middle of the 4-column canvas
        off = (W - 3 * CELL) // 2
        cells = [(off + GRID[i][1] * CELL, GRID[i][0] * CELL) for i in PIPS[lv]]
    for x, y in cells:
        im.alpha_composite(face, (x + (CELL - FACE) // 2, y + (CELL - FACE) // 2))
    im.save(os.path.join(here, "..", "QoL_RP", "textures", "ui", f"qol_faces_{lv:02d}.png"))
print("wrote 10 pictures")
