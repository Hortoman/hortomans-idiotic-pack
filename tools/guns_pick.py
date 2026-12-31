"""The three versions of each gun he picks from (QoL_BP/design/guns3.py). python3 tools/guns_pick.py OUTDIR"""
import os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "QoL_BP", "design")]
import guns_view as G, guns3, mob_raster as M
def faces(gun, v, metal, shot=False):
    s, mz = guns3.GUNS[gun](v); bones, W, Hh = s.bones({"name": "gun", "pivot": [0, 0, 0]}); s.image({"metal": metal, "shot": G.MET[metal]}).save("/tmp/g3.png"); M.GEO.clear()
    M.GEO["h"] = {"description": {"texture_width": W, "texture_height": Hh}, "bones": [b for b in bones if shot or b["name"] != "flash"]}; M.client = lambda m: {"geometry": {"default": "h"}, "textures": {"default": os.path.relpath("/tmp/g3", M.RP)}}
    pose = {"slide": {"position": [0, 0, guns3.BACK[gun]]}, "kick": {"position": [0, .2, 1], "rotation": [-7, 0, 0]}} if shot else {}; return M.faces("h", 0, pose), mz, len(s.c)
def first(fs, mz, gun, w=400, h=320):
    f, right, down = {"pistol": (1, .75, .12), "shotgun": (1.15, .62, .1), "rifle": (1.1, .6, .1)}[gun]; u = 16 / 1.4; eye = np.array([-right * u, down * u + .6, mz + f * u + 5]) / 16; img = np.zeros((h, w, 3)); yy = np.linspace(0, 1, h)[:, None]; img[:] = np.where(yy < .52, 1, 0)[..., None] * (142, 182, 236) + np.where(yy >= .52, 1, 0)[..., None] * (104, 148, 78)
    M.put(img, np.full((h, w), 1e9), [(p * (-1, 1, -1), t) for p, t in G.sliced(fs)], np.zeros(3), 0, 1, M.camera(eye, eye + (0, 0, -1.), 84)); a, c = h // 2, w // 2; img[a - 6:a + 7, c - 1:c + 1] = 240; img[a - 1:a + 1, c - 6:c + 7] = 240; return np.clip(img, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for gun, metals in (("pistol", ["iron"] * 3), ("shotgun", ["copper"] * 3), ("rifle", ["gold"] * 3)):
        side, hand = [], []
        for v, m in zip("ABC", metals): fs, mz, n = faces(gun, v, m); side.append((v, G.view(fs, (1, .3, .42), 400, 320))); fs, mz, _ = faces(gun, v, m, True); hand.append((f"{v}, at the shot", first(fs, mz, gun))); print(gun, v, n, "boxes")
        G.page(side + hand, 3, f"{o}/pick-{gun}.png")
