#!/usr/bin/env python3
"""Every pose of make_stills.py on one sheet, to judge them quickly.   python3 tools/pose_sheet.py OUT.png [mob ...]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "QoL_BP")]
from mob_raster import bake, faces, put, camera
from make_stills import STILLS
cells = []
for mob, poses in STILLS.items():
    if sys.argv[2:] and not any(mob.startswith(a) for a in sys.argv[2:]): continue
    for name, (parts, extra) in poses.items():
        try: fs = faces(mob, 0, bake(mob, parts, extra))
        except Exception as e: print(mob, name, "no picture:", repr(e)[:80]); continue
        Q = np.concatenate([p for p, _ in fs]) * (-1, 1, -1) / 16; lo, hi = Q.min(0), Q.max(0); mid = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2; img = np.full((190, 250, 3), 205.); depth = np.full((190, 250), 1e9)
        eye = mid + np.array((.75, .42, 1)) / np.linalg.norm((.75, .42, 1)) * r * 3.4; put(img, depth, fs, np.zeros(3), 0, 1, camera(eye, mid, 42)); im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.text((4, 2), f"{mob} {name}", fill="black"); d.text((4, 176), f"low {lo[1]:.2f} high {hi[1]:.2f} long {hi[2] - lo[2]:.1f} wide {hi[0] - lo[0]:.1f}", fill=(90, 30, 30)); cells.append(im)
n = 7; sheet = Image.new("RGB", (n * 250, (len(cells) + n - 1) // n * 190), "white")
for i, c in enumerate(cells): sheet.paste(c, (i % n * 250, i // n * 190))
sheet.save(sys.argv[1]); print(len(cells), "poses")
