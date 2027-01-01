#!/usr/bin/env python3
"""The museum's dioramas as a visitor sees them: the real fills in half blocks, the stills from the pack's own models, skins and frozen poses.   python3 tools/diorama_view.py OUTDIR [title ...]"""
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from zoo_common import dump, color, COLORS
from zoo_island_view import halves, THIN
from voxel_view import shoot, march
from mob_raster import faces, put, camera, client, RP, ROOT
import safari_view                                              # its block colours
COLORS.update({"short_dry_grass": (200, 176, 110), "tall_dry_grass": (196, 168, 100), "tall_grass": (110, 156, 70), "seagrass": (60, 150, 70), "kelp": (70, 130, 50), "large_fern": (88, 134, 60), "pink_terracotta": (161, 78, 78), "magenta_terracotta": (149, 88, 108), "yellow_terracotta": (186, 133, 35), "black_concrete": (12, 14, 20), "gray_concrete": (62, 66, 74), "light_gray_concrete": (150, 152, 152), "mangrove_leaves": (92, 130, 40), "acacia_log": (104, 98, 88), "bamboo_block": (128, 150, 60), "iron_block": (220, 220, 220), "iron_trapdoor": (200, 200, 200), "stripped_spruce_log": (116, 90, 54)})
ANIM, SCALE = {}, {"young": 0, "teen": 1, "adult": 2}
def still(m):
    n = m["id"].split(":")[1]; s = m["still"]; a = json.load(open(f"{RP}/animations/{n}.animation.json"))["animations"]; e = json.load(open(f"{ROOT}/QoL_BP/entities/{n}.json"))["minecraft:entity"]; pose = list(a.values())[s["pose"]]["bones"]; k = e["components"].get("minecraft:scale", {"value": 1})["value"]
    if s.get("age"): k = e["component_groups"]["qol:" + s["age"]]["minecraft:scale"]["value"]
    return faces(n, s["coat"], pose), k * float(str(client(n).get("scripts", {}).get("scale", 1)).split(":")[-1])
def view(d, e, w=1100, h=620):
    """from the walkway, a little to the side"""
    x0, x1, z0, z1, y = e["x0"], e["x1"], e["z0"], e["z1"], e["y"]; hall = 0 if abs(z0 + z1) > abs(x0 + x1) * 0 and e["wing"] in ("east", "west") else 1; lo = (x0 - 9, y - 1, z0 - 9); hi = (x1 + 10, y + (10 if e["floor"] == 0 else 8), z1 + 10); g, names = halves(d["ops"], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    s = np.array(e["sign"]["x"] + .5), np.array(e["sign"]["z"] + .5); mid = np.array([(x0 + x1 + 1) / 2, y + 1, (z0 + z1 + 1) / 2]); out = np.array([s[0] - mid[0], 0, s[1] - mid[2]]); out = out / np.linalg.norm(out); front = np.array([s[0], y + 1, s[1]]); eye = front + out * (4.4 if e["floor"] == 0 else 2.2) + (0, 2.0, 0); look = mid + (0, 2.6 if e["floor"] == 0 else 2.0, 0)
    wet = "water" in names and g[tuple(int(c) for c in (mid + (0, 2, 0) - lo) * 2)] == names.index("water")          # the camera blends one clear thing: through a sea's glass one sees the water
    P = [(0, 0, 0, 0)] + [(*color(n), (0 if wet else .1) if n == "glass" else 0 if n in ("stone_button", "wall_sign", "deepslate_tile_wall", "smooth_quartz") else .7 if n == "water" else 1) for n in names[1:]]; q = lambda v: (np.array(v) - lo) * 2; fov = 92
    im = np.asarray(shoot(g, P, q(eye), q(look), w, h, fov, sun=(.25, .9, .2), haze=2000, ambient=.66, direct=.42), float).copy(); cam = camera(eye, look, fov); _, f, r, u, k = cam
    px, py = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); D = (f + r * (px * k)[..., None] + u * (py * k * h / w)[..., None]).reshape(-1, 3); D /= np.linalg.norm(D, axis=1)[:, None]; D[abs(D) < 1e-9] = 1e-9; solid = np.array([p[3] >= 1 for p in P] + [False] * (256 - len(P))); hit, t, _, _ = march(g, np.tile(q(eye), (len(D), 1)), D, 500, solid); depth = np.where(hit, t / 2, 1e9).reshape(h, w)
    for m in e["members"]:
        fs, sc = still(m); a = np.radians(m["still"]["yaw"]); Q = np.concatenate([p for p, _ in fs]) * (-1, 1, -1) / 16 * sc; X = np.stack([np.cos(a) * Q[:, 0] - np.sin(a) * Q[:, 2] + m["spot"]["x"], Q[:, 1] + m["y"], np.sin(a) * Q[:, 0] + np.cos(a) * Q[:, 2] + m["spot"]["z"]], 1); top = e["y"] + (10 if e["floor"] == 0 else 7); over = [max(0, x0 + 1 - X[:, 0].min()), max(0, X[:, 0].max() - x1), max(0, z0 + 1 - X[:, 2].min()), max(0, X[:, 2].max() - z1), max(0, X[:, 1].max() - top), max(0, m["y"] - .6 - X[:, 1].min())]
        if max(over) > .15: print("   ", e["title"], m["id"], "sticks out: west east north south top floor", [round(float(v), 1) for v in over])
    for m in e["members"]: fs, sc = still(m); put(im, depth, fs, np.array([m["spot"]["x"], m["y"], m["spot"]["z"]]), m["still"]["yaw"], sc, cam)
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
if __name__ == "__main__":
    d = dump()
    for e in d["p"]["exhibits"]:
        if e.get("still") and (not sys.argv[2:] or e["title"] in sys.argv[2:]): view(d, e).save(f"{sys.argv[1]}/diorama_{e['title'].replace(' ', '_')}.png"); print(e["title"], e["wing"], e["side"])
