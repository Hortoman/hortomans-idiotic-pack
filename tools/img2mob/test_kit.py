#!/usr/bin/env python3
"""img2mob tests (run: python3 tools/img2mob/test_kit.py). They pin the ORIENTATION conventions (the thing most likely to go silently wrong), the box decomposition and the end-to-end accuracy."""
import os, sys, json, base64, io, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image
from render import render_spec, BG
from boxes import decompose, decompose_symmetric, symmetrise, voxels_of
from pipeline import build
import selftest

fails = 0
def ok(c, m):
    global fails
    print("ok  " if c else "FAIL", m); fails += 0 if c else 1

def paint_cube(t, faces, u, v, w, h, d):
    lay = {"up": (u + d, v, w, d), "down": (u + d + w, v, w, d), "east": (u, v + d, d, h), "north": (u + d, v + d, w, h), "west": (u + d + w, v + d, d, h), "south": (u + 2 * d + w, v + d, w, h)}
    for k, (x, y, fw, fh) in lay.items(): t[y:y + fh, x:x + fw] = (*faces[k], 255)

def sheet_spec(faces, cubes=None):   # default: one 4x4x4 box at the origin, each face a flat colour
    t = np.zeros((64, 64, 4), np.uint8); cubes = cubes or [{"o": [-2, 0, -2], "s": [4, 4, 4], "uv": [0, 0]}]
    for c in cubes: paint_cube(t, faces, *c["uv"], *[int(x) for x in c["s"]])
    buf = io.BytesIO(); Image.fromarray(t, "RGBA").save(buf, "PNG")
    return {"format": "mobspec1", "name": "t", "texture": {"width": 64, "height": 64, "png": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()},
            "model": {"bones": [{"name": "b", "cubes": cubes}]}}

# 1. renderer conventions: which texture face shows from which camera
C = {"north": (250, 0, 0), "south": (0, 250, 0), "east": (0, 0, 250), "west": (250, 250, 0), "up": (250, 0, 250), "down": (0, 250, 250)}
sp = sheet_spec(C)
def centre(yaw, pitch): im = render_spec(sp, yaw, pitch, 120); return tuple(int(x) for x in im[60, 60])
def near(a, b): return all(abs(x - y) < 40 for x, y in zip(a, b))
ok(near(centre(0, 0), tuple(int(c * .93) for c in C["north"])), "camera in front (yaw 0) sees the NORTH (-z) face")
ok(near(centre(90, 0), tuple(int(c * .8) for c in C["east"])), "camera at +x (yaw 90) sees the EAST (+x) face")
ok(near(centre(180, 0), tuple(int(c * .84) for c in C["south"])), "yaw 180 sees the SOUTH face")
ok(near(centre(-90, 0), tuple(int(c * .8) for c in C["west"])), "yaw -90 sees the WEST face")
ok(near(centre(0, 90), tuple(int(c * 1.0) for c in C["up"])), "pitch 90 sees the UP face")

# 2. a deliberately lopsided model must come back with the same handedness: nose at the FRONT (-z) and a flag on the +x side
def lop_spec():
    cubes = [{"o": [-4, 0, -3], "s": [8, 8, 6], "uv": [0, 0]}, {"o": [-1, 3, -5], "s": [2, 2, 2], "uv": [0, 16]}, {"o": [4, 4, -1], "s": [3, 3, 2], "uv": [30, 0]}]
    return sheet_spec(C, cubes)
lop = lop_spec(); tmp = tempfile.mkdtemp()
def shot(yaw, pitch, n):
    im = render_spec(lop, yaw, pitch, 500, bg=(1, 254, 3)); m = ~np.all(im == np.array((1, 254, 3)), axis=2)
    cv2.imwrite(f"{tmp}/{n}.png", np.dstack([im[:, :, ::-1], (m * 255).astype(np.uint8)]))
shot(0, 0, "f"); shot(90, 0, "s"); shot(0, 90, "t")
rb, rep = build("lop_rb", f"{tmp}/f.png", f"{tmp}/s.png", f"{tmp}/t.png", height=8, max_boxes=12, out=None)
bs = [(np.array(c["o"]), np.array(c["s"])) for b in rb["model"]["bones"] for c in b["cubes"]]
zmin = min(o[2] for o, s in bs); xmax0 = max(o[0] + s[0] for o, s in bs)
nose = [(o, s) for o, s in bs if abs(o[2] - zmin) < 1e-6 and 2.5 <= o[1] <= 3.5]; flag = [(o, s) for o, s in bs if abs(o[0] + s[0] - xmax0) < 1e-6 and 3.5 <= o[1] <= 4.5]
ok(bool(nose) and bool(flag), "rebuilt lopsided model: the nose is at the FRONT (-z, y 3) and the flag at +x (y 4) (handedness kept)")
xmax = max(o[0] + s[0] for o, s in bs); xmin = min(o[0] for o, s in bs)
ok(abs((xmax - xmin) - 11) < 0.6 and all(o[1] >= 3.5 for o, s in bs if abs(o[0] + s[0] - xmax) < 1e-6), "the +x end is the flag (high up), the body is on the -x side of it (model is 11 wide, centred on its bounding box)")
ok(rep["iou"]["front"] > 0.95 and rep["iou"]["side"] > 0.95 and rep["iou"]["top"] > 0.95, f"silhouette IoU {rep['iou']}")

# 3. decomposition: disjoint, covers everything when the budget is big
rs = np.random.RandomState(1); V = np.zeros((14, 12, 10), bool)
for _ in range(6):
    a = rs.randint(0, [8, 6, 5]); b = a + rs.randint(2, [6, 6, 5]); V[a[0]:b[0], a[1]:b[1], a[2]:b[2]] = True
bx, un = decompose(V, 50, min_vol=1, coverage=1.0); cnt = np.zeros(V.shape, int)
for (x0, y0, z0, x1, y1, z1) in bx: cnt[y0:y1 + 1, x0:x1 + 1, z0:z1 + 1] += 1
ok((cnt == V).all() and un == 0, f"{len(bx)} disjoint boxes cover the voxels exactly")
# 4. symmetric decomposition is symmetric
Vs = symmetrise(V, "or"); b2, _ = decompose_symmetric(Vs, max_boxes=30, min_vol=1, coverage=1.0); mir = {(Vs.shape[1] - 1 - x1, y0, z0, Vs.shape[1] - 1 - x0, y1, z1) for (x0, y0, z0, x1, y1, z1) in b2}
ok(mir == set(b2) and (voxels_of(b2, V.shape) == Vs).all(), "symmetric decomposition: mirror image of the box set is the box set, and it covers the symmetrised voxels")
# 5. accuracy on the add-on's own models
ok(selftest.run(boxes=40, quiet=True) == 0, "selftest: mean 3D IoU >= 0.80 with three views")
print(f"\n{'ALL PASSED' if not fails else str(fails) + ' FAILED'}"); sys.exit(1 if fails else 0)
