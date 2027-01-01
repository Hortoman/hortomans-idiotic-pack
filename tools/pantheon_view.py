#!/usr/bin/env python3
"""The Pantheon without the game: every figure drawn from the pack's own model, sheet and pose, in front of somebody on its walk.
python3 tools/pantheon_view.py OUT.png [archive | active] [word ...]     one picture, a cell for each body (its feet on the line of the floor). word: only bodies with it in their name
python3 tools/pantheon_view.py --side OUT.png [...]                      the same from the side, to see the feet"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "QoL_BP"))
import make_pantheon as M
from mob_raster import put, camera, client
DATA = os.path.join(HERE, "..", "QoL_BP/scripts/pantheon_data.js")
def rows(): t = open(DATA, encoding="utf-8").read(); return json.loads(t[t.index("[\n"):t.rindex("]") + 1])
HOW = {b: (mob, kind, r) for b, mob, kind, r, *_ in M.bodies()}
def font(n):
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default()
def cell(r, w, h, yaw=0, ground=(226, 224, 216), sky=(178, 198, 214)):
    """one body, seen by somebody who stands right before it; the floor is a plane at its feet"""
    mob, kind, row = HOW[r["id"]]; geo = list(client(mob)["geometry"]); pose = M.rest_of(mob, geo[kind] if len(geo) > kind else "", row, kind); fs = M.parts(mob, kind, pose); k = M.size_of(mob); x0, z0, x1, z1 = r["box"]; tall = r["high"]
    wide = max(x1 - x0, 1e-3) if not yaw else z1 - z0; front = z1 if not yaw else (x1 - x0) / 2; far = max(wide / .8, tall * w / h / .74) / (2 * np.tan(np.radians(21))) + front; eye = np.array([(x0 + x1) / 2 if not yaw else (z0 + z1) / 2 * (1 if yaw > 0 else -1), tall * .62 + .12 * far, far]); at = np.array([eye[0], tall * .47, 0.0])
    cam = camera(eye, at, 42); _, f, rr, u, t = cam; img = np.zeros((h, w, 3)); img[:] = sky; dep = np.full((h, w), 1e9); px, py = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); D = f + rr * (px * t)[..., None] + u * (py * t * h / w)[..., None]; s = -eye[1] / np.where(D[..., 1] < 0, D[..., 1], -1e-9); on = D[..., 1] < 0
    gx, gz = eye[0] + D[..., 0] * s, eye[2] + D[..., 2] * s; check = (np.floor(gx) + np.floor(gz)) % 2; img[on] = (np.array(ground) * (1 - .05 * check[..., None]))[on]
    inside = on & (gx > min(x0, x1) - .1) & (gx < x1 + .1) & (gz > z0) & (gz < z1) if not yaw else on & False; img[inside] *= .9
    put(img, dep, fs, np.array([0, r["lift"], 0.0]), yaw, k, cam, sun=(.3, .8, .6), light=.7); return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
def sheet(of, w=250, h=230, cols=8, yaw=0):
    n = -(-len(of) // cols); im = Image.new("RGB", (cols * w, n * (h + 22)), (30, 30, 34)); d = ImageDraw.Draw(im); F = font(14)
    for i, r in enumerate(of): x, y = i % cols * w, i // cols * (h + 22); im.paste(cell(r, w - 4, h, yaw), (x, y)); d.text((x + 4, y + h + 2), r["id"][-30:], (255, 255, 255), font=F)
    return im
if __name__ == "__main__":
    a = sys.argv[1:]; side = "--side" in a; a = [x for x in a if x != "--side"]; of = rows()
    if len(a) > 1: of = [r for r in of if any(w == r["show"] or w in r["id"] for w in a[1:])]
    sheet(of, yaw=90 if side else 0).save(a[0]); print(len(of), "bodies")
