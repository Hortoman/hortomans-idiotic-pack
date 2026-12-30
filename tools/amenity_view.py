#!/usr/bin/env python3
"""The amenities of the island from close by, from the real fills in half blocks.   python3 tools/amenity_view.py OUTDIR [view ...]"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from zoo_common import dump, color
from zoo_island_view import halves, THIN
from voxel_view import shoot
import safari_view                                             # its block colours
VIEWS = {"stadium": ((30, 60, 26, 86), (22, 96, 22), (80, 64, 60), 62), "stands": ((36, 60, 32, 82), (78, 68.7, 44), (78, 66, 60), 86), "start": ((30, 60, 26, 60), (64, 69, 37), (48, 68, 36), 80),
         "ruins": ((36, 60, 82, 126), (30, 88, 84), (66, 68, 108), 70), "house": ((38, 60, -70, -26), (76, 80, -16), (80, 68, -50), 74), "hall": ((38, 60, -70, -26), (79, 66.7, -51.6), (76, 66.4, -62), 92), "crags": ((40, 60, -92, -60), (74, 68, -62), (62, 67, -80), 78)}
def view(ops, name):
    (x0, y0, z0, z1), eye, look, fov = VIEWS[name]; g, names = halves([o for o in ops if o[6] != "barrier"], x0, 130, y0, 104, z0, z1)[:2]
    P = [(0, 0, 0, 0)] + [(*color(n), .15 if n == "glass" else .55 if n in THIN else .7 if n == "water" else 1) for n in names[1:]]; q = lambda v: tuple((a - o) * 2 for a, o in zip(v, (x0, y0, z0)))
    return shoot(g, P, q(eye), q(look), 1000, 640, fov, sun=(-.5, .75, .42), haze=3000, steps=900)
if __name__ == "__main__":
    ops = dump()["ops"]
    for n in sys.argv[2:] or VIEWS: view(ops, n).save(f"{sys.argv[1]}/amenity_{n}.png"); print(n)
