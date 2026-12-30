"""Pictures of what is held in the hand (QoL_BP/design/held.py). python3 tools/held_view.py  -> images/guns.png, images/chainsword_held.png, images/item_icons.png"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path[:0] = [H, os.path.join(R, "QoL_BP", "design"), os.path.join(R, "QoL_BP")]
import held, mob_raster as M
BG = (150, 156, 168)
def faces(sheet, swap, tmp="/tmp/held_view"):
    c, W, Hh = sheet.cubes(); sheet.image(swap).save(tmp + ".png"); M.GEO.clear(); M.GEO["h"] = {"description": {"texture_width": W, "texture_height": Hh}, "bones": [{"name": "b", "pivot": [0, 0, 0], "cubes": c}]}
    M.client = lambda m: {"geometry": {"default": "h"}, "textures": {"default": os.path.relpath(tmp, M.RP)}}; return M.faces("h", 0, {})
def view(fs, eye, w=640, h=330, pad=1.25):
    P = np.concatenate([p for p, _ in fs]) * (-1, 1, -1) / 16; lo, hi = P.min(0), P.max(0); mid = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2 * pad; e = np.array(eye, float); e /= np.linalg.norm(e); img = np.full((h, w, 3), BG, float); d = np.full((h, w), 1e9)
    M.put(img, d, fs, np.zeros(3), 0, 1, M.camera(mid + e * r * 5, mid, 23)); return np.clip(img, 0, 255).astype(np.uint8)[:, ::-1]
def sheet(rows, out):
    f = ImageFont.load_default(18); im = []
    for row in rows:
        c = []
        for name, s, swap, eye in row: q = Image.fromarray(view(faces(s, swap), eye)); ImageDraw.Draw(q).text((12, 8), name, fill="black", font=f); c.append(np.array(q))
        im.append(np.concatenate(c, 1))
    Image.fromarray(np.concatenate(im)).save(out); print(out)
if __name__ == "__main__":
    I, C, G = dict(metal="iron", shot="lime"), dict(metal="copper", shot="blue"), dict(metal="gold", shot="red"); a, b = (1, .35, .55), (-1, .4, .9)
    sheet([[("Handgun", held.handgun(), I, a), ("Shotgun", held.shotgun(), C, a)], [("Assault rifle", held.rifle(), C, a), ("Assault rifle", held.rifle(), G, b)], [("Is this a postal reference?", held.shotgun(True), G, a), ("Is this still a postal reference?", held.rifle(True), I, b)]], R + "/images/guns.png")
    sheet([[("Gilgamesh's Chainsword", held.sword(), {}, (1, .9, .1)), ("while it is away: the chain", held.chain(), {}, a)]], R + "/images/chainsword_held.png")
    top, low = (.35, 1, -.12), (1, .5, .5)
    sheet([[(n, held.sword(stage=k), {}, top), ("", held.sword(stage=k), {}, low)] for k, n in ((1, "1: the eye is shut"), (2, "2: it opens, the blade cracks"), (3, "3: falling apart"), (4, "Humbaba's Cursed Chainsword"))], R + "/images/chainsword_eye.png")
    import make_icons; print(make_icons.main(R + "/images/item_icons.png"), "icons")
