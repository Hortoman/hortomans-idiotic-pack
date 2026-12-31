#!/usr/bin/env python3
"""The insect house of the zoo (scripts/zoo_bugs.js) from the path, from above, from its door and into its rooms: the real fills, the stills from the pack's own models.   python3 tools/bug_house_view.py     writes images/zoo_insect_house.webp"""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from zoo_common import dump, color
from zoo_island_view import halves, THIN
from voxel_view import shoot, march
from mob_raster import put, camera
from diorama_view import still
LO, HI = (10, 60, 120), (100, 92, 212)
VIEWS = {"path": ((47, 66.7, 136), (56.5, 69.5, 156), 80), "hall": ((56.5, 66.6, 154.5), (56.5, 66.5, 185), 84), "air": ((22, 88, 130), (60, 65, 176), 60)}
class House:
    def __init__(self):
        d = dump(); self.rooms = d["p"]["house"]; self.g, names = halves(d["ops"], LO[0], HI[0], LO[1], HI[1], LO[2], HI[2])
        self.pal = [(0, 0, 0, 0)] + [(*color(n), .2 if n == "glass" else .8 if "stained" in n else .5 if n in THIN else 1) for n in names[1:]]
        self.solid = np.array([p[3] >= .99 for p in self.pal] + [False] * (256 - len(self.pal)))
    def view(self, eye, look, fov, w=1100, h=640):
        q = lambda v: (np.array(v, float) - LO) * 2; im = np.asarray(shoot(self.g, self.pal, q(eye), q(look), w, h, fov, sun=(-.35, .8, -.55), haze=900, ambient=.62, direct=.45), float).copy(); cam = camera(eye, look, fov); _, f, r, u, k = cam
        px, py = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); D = (f + r * (px * k)[..., None] + u * (py * k * h / w)[..., None]).reshape(-1, 3); D /= np.linalg.norm(D, axis=1)[:, None]; D[abs(D) < 1e-9] = 1e-9
        hit = march(self.g, np.tile(q(eye), (len(D), 1)), D, 500, self.solid); depth = np.where(hit[0], hit[1] / 2, 1e9).reshape(h, w) * (D @ f).reshape(h, w)
        for e in self.rooms:
            for m in e["members"]: fs, sc = still(m); put(im, depth, fs, np.array([m["spot"]["x"], m["y"], m["spot"]["z"]]), m["still"]["yaw"], sc, cam)
        return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    def room(self, title, **k):
        """from the walk, through the middle of the glass"""
        e = next(r for r in self.rooms if r["title"] == title); mx, mz = (e["x0"] + e["x1"] + 1) / 2, (e["z0"] + e["z1"] + 1) / 2
        dx, dz = {2: (0, -1), 4: (-1, 0), 5: (1, 0)}[e["face"]]; fx, fz = (e["sign"]["x"] + .5 if dx else mx), (e["sign"]["z"] + .5 if dz else mz)
        return self.view((fx + dx * .9, 66.7, fz + dz * .9), (mx, 66.2, mz), 88, **k)
if __name__ == "__main__":
    H = House(); a = [H.view(*v) for v in VIEWS.values()] + [H.room(t) for t in ("The Ant Queen", "Giant Scorpions", "Praying Mantises")]
    s = Image.new("RGB", (1100 * 2, 640 * 3)); [s.paste(i, (1100 * (k % 2), 640 * (k // 2))) for k, i in enumerate(a)]; s = s.resize((1540, 1344), Image.LANCZOS)
    s.save(os.path.join(HERE, "..", "images", "zoo_insect_house.webp"), quality=86, method=6); print(s.size)
