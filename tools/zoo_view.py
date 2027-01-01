#!/usr/bin/env python3
"""Renders the museum from eye height, from the same fill list the game builds, in half-block voxels (so stairs and slabs show their shape).
Flat colours, no textures: it is a check of shape and layout, not a screenshot.   python3 tools/zoo_view.py OUTDIR          the museum
                                             python3 tools/zoo_view.py OUTDIR safari   the rooms under it
                                             python3 tools/zoo_view.py OUTDIR lab      the test hall (on the Tests island), without its board's figures"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from zoo_common import dump, color

SAFARI = "safari" in sys.argv[2:]; LAB = "lab" in sys.argv[2:]; d = dump(); F = 64
ops = next(i for i in d["isles"] if i["key"] == "tests")["ops"] if LAB else d["ops"]
X0, X1, Y0, Y1, Z0, Z1 = (-70, 20, 20, 48, -45, 20) if SAFARI else (80, 128, F - 2, F + 16, 76, 126) if LAB else (-110, 110, F - 10, F + 34, -110, 110)
nx, ny, nz = (X1 - X0) * 2, (Y1 - Y0) * 2, (Z1 - Z0) * 2
grid = np.zeros((nx, ny, nz), np.uint8); names = [""]
def index(n):
    if n not in names: names.append(n)
    return names.index(n)
SIDE = {0: (1, None), 1: (0, None), 2: (None, 1), 3: (None, 0)}   # a stair's tall half: east, west, south, north
for a, b, c, e, f, g, t in ops:
    n = t.split(" ")[0]
    if n == "barrier": continue                       # nobody sees it
    lo = [max(a, X0), max(b, Y0), max(c, Z0)]; hi = [min(e, X1 - 1), min(f, Y1 - 1), min(g, Z1 - 1)]
    if any(l > h for l, h in zip(lo, hi)): continue
    s = (slice((lo[0] - X0) * 2, (hi[0] - X0 + 1) * 2), slice((lo[1] - Y0) * 2, (hi[1] - Y0 + 1) * 2), slice((lo[2] - Z0) * 2, (hi[2] - Z0 + 1) * 2))
    if n == "air" or n.startswith("light_block"): grid[s] = 0; continue
    cell = np.ones((2, 2, 2), bool)
    if n.endswith("_slab"): cell[:, 0 if '"top"' in t else 1, :] = False
    elif n.endswith("_stairs"):
        way = int(t.split('"weirdo_direction"=')[1][0]); up = "upside_down_bit\"=true" in t
        cell[:] = False; cell[:, 1 if up else 0, :] = True
        xs, zs = SIDE[way]
        cell[xs if xs is not None else slice(None), 0 if up else 1, zs if zs is not None else slice(None)] = True
    elif n in ("iron_chain", "deadbush", "dark_oak_fence", "fence_gate", "deepslate_tile_wall", "lantern", "stone_button", "wall_sign"): cell[:] = False; cell[0, :1 if n in ("lantern", "stone_button") else 2, 0] = True
    block = np.where(cell, index(n), 0).astype(np.uint8)
    grid[s] = np.tile(block, (hi[0] - lo[0] + 1, hi[1] - lo[1] + 1, hi[2] - lo[2] + 1))
pal = np.array([(0, 0, 0)] + [color(n) for n in names[1:]], np.float32)
alpha = np.array([0.0] + [0.12 if n == "glass" else 0.55 if ("stained_glass" in n or n == "water") else 0.4 if n == "iron_bars" else 1.0 for n in names[1:]], np.float32)
SHADE = np.array([0.78, 1.0, 0.62], np.float32)       # by the face that was hit: x, y (floors and ceilings), z

def view(eye, look, w=900, h=600, fov=84):
    o = (np.array(eye, float) - (X0, Y0, Z0)) * 2
    fwd = np.array(look, float) - eye; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, (0, 1, 0)); right /= np.linalg.norm(right); upv = np.cross(right, fwd)
    k = np.tan(np.radians(fov / 2))
    px = (np.arange(w) + 0.5) / w * 2 - 1; py = 1 - (np.arange(h) + 0.5) / h * 2
    dirs = (fwd + right * (px[None, :, None] * k) + upv * (py[:, None, None] * k * h / w)).reshape(-1, 3)
    dirs /= np.linalg.norm(dirs, axis=1)[:, None]; dirs[np.abs(dirs) < 1e-9] = 1e-9
    n = len(dirs); cell = np.floor(np.tile(o, (n, 1))).astype(np.int32); step = np.sign(dirs).astype(np.int32)
    tdelta = np.abs(1 / dirs); tmax = ((cell + (step > 0)) - o) / dirs
    col = np.zeros((n, 3), np.float32); left = np.ones(n, np.float32); live = np.arange(n); prev = np.zeros(n, np.uint8)
    size = np.array([nx, ny, nz])
    for _ in range(520):
        if not len(live): break
        axis = np.argmin(tmax[live], axis=1); t = tmax[live, axis]
        cell[live, axis] += step[live, axis]; tmax[live, axis] += tdelta[live, axis]
        ok = np.all((cell[live] >= 0) & (cell[live] < size), axis=1)
        live, axis, t = live[ok], axis[ok], t[ok]
        v = grid[cell[live, 0], cell[live, 1], cell[live, 2]]
        hit = (v > 0) & ~((alpha[v] < 1) & (v == prev[live]))            # a pane of glass counts once
        prev[live] = v
        i = live[hit]; vv = v[hit]
        fog = np.clip(1 - t[hit] / 420, 0.45, 1)
        # a faint line between blocks, so that the building reads as blocks
        p = o + dirs[i] * t[hit][:, None]; fr = np.abs(p / 2 - np.round(p / 2)); fr[np.arange(len(i)), axis[hit]] = 1
        edge = np.where((fr.min(axis=1) < 0.035) & (alpha[vv] == 1), 0.82, 1.0)
        a = alpha[vv]
        col[i] += (left[i] * a * SHADE[axis[hit]] * fog * edge)[:, None] * pal[vv]
        left[i] *= 1 - a
        live = live[left[live] > 0.03]
    col += left[:, None] * np.array((150, 190, 235), np.float32)          # sky
    return Image.fromarray(np.clip(col.reshape(h, w, 3), 0, 255).astype(np.uint8))

out = sys.argv[1] if len(sys.argv) > 1 else "."
E = d["p"]["ends"]
VIEWS = [("safari_door", (-25.5, 26.6, 8.0), (-25, 26, -20)), ("safari_lookout", (-41.5, 30.6, 5.5), (-18, 25, -26)), ("safari_back", (-6, 33, -36), (-34, 25, -8))] if SAFARI else [("lab_spot", (110.5, F + 2.6, 88.5), (110.5, F + 3.7, 99)), ("lab_door", (104, F + 5, 77.5), (110.5, F + 3, 88))] if LAB else [("hall", (15.5, F + 2.6, 0.5), (60, F + 7, 0.5)), ("gallery", (-13.5, F + 12.6, -9.5), (6, F + 17, 4)),
                        ("upstairs", (26, F + 12.6, 4.6), (60, F + 7, -5)), ("outside", (100, F + 33, -70), (28, F + 8, 6))]
for name, eye, look in VIEWS:
    view(eye, look).save(os.path.join(out, f"{name}.png" if SAFARI or LAB else f"museum_{name}.png")); print(name)
