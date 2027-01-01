#!/usr/bin/env python3
"""The amenities of the main island and of Games from close by, from the real fills in half blocks.   python3 tools/amenity_view.py OUTDIR [view ...], or: sheet"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from zoo_common import dump, color
from zoo_island_view import halves, THIN
from voxel_view import shoot
import safari_view                                             # its block colours
VIEWS = {"stadium": ((30, 60, 26, 86), (22, 96, 22), (80, 64, 60), 62), "stands": ((28, 60, 26, 86), (47, 69.5, 58), (78, 66, 33), 84), "start": ((30, 60, 26, 60), (64, 69, 37), (48, 68, 36), 80),
         "ruins": ((50, 60, 115, 159), (44, 88, 117), (80, 68, 141), 70), "house": ((38, 60, -70, -26), (76, 80, -16), (80, 68, -50), 74), "hall": ((38, 60, -70, -26), (79, 66.7, -51.6), (76, 66.4, -62), 92), "crags": ((40, 60, -92, -60), (74, 68, -62), (62, 67, -80), 78)}
def view(ops, name):
    (x0, y0, z0, z1), eye, look, fov = VIEWS[name]; g, names = halves([o for o in ops if o[6] != "barrier"], x0, 150, y0, 104, z0, z1)[:2]
    P = [(0, 0, 0, 0)] + [(*color(n), .15 if n == "glass" else .55 if n in THIN else .7 if n == "water" else 1) for n in names[1:]]; q = lambda v: tuple((a - o) * 2 for a, o in zip(v, (x0, y0, z0)))
    return shoot(g, P, q(eye), q(look), 1000, 640, fov, sun=(-.5, .75, .42), haze=3000, steps=900)
if __name__ == "__main__":
    d = dump(); games = next(i for i in d["isles"] if i["key"] == "games")["ops"]; of = lambda n: games if n in ("stadium", "stands", "start", "ruins") else d["ops"]
    if sys.argv[1] == "sheet":                                 # the picture of FEATURES.md
        from PIL import Image
        q = Image.new("RGB", (1600, 1024)); [q.paste(view(of(n), n).resize((800, 512)), (i % 2 * 800, i // 2 * 512)) for i, n in enumerate(("stadium", "stands", "house", "ruins"))]; q.save(os.path.join(HERE, "../images/zoo_amenities.jpg"), quality=88); sys.exit()
    for n in sys.argv[2:] or VIEWS: view(of(n), n).save(f"{sys.argv[1]}/amenity_{n}.png"); print(n)
