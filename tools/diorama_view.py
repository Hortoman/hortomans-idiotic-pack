#!/usr/bin/env python3
"""The museum's dioramas as a visitor sees them: the real fills in half blocks, the stills from the pack's own models, skins, poses and motion.
python3 tools/diorama_view.py OUTDIR [title ...]       a picture of each scene
python3 tools/diorama_view.py --measure [title ...]    how well each animal stands out: its share of the picture, and how far its colours are from what is behind it (CIELAB; under 20 is hard to tell apart)
python3 tools/diorama_view.py --portrait MOB NAME       the head end of a boss that has only a statue, for the lists: textures/ui/tome/NAME.png"""
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from zoo_common import dump, color, COLORS
from zoo_island_view import halves, THIN
from voxel_view import shoot, march
import mob_raster
from mob_raster import faces, put, camera, client, RP, ROOT
mob_raster.ADDED = True                                         # as the game does it: a move is added to the turn a bone has at rest
import safari_view                                              # its block colours
COLORS.update({"short_dry_grass": (200, 176, 110), "tall_dry_grass": (196, 168, 100), "tall_grass": (110, 156, 70), "seagrass": (60, 150, 70), "kelp": (70, 130, 50), "large_fern": (88, 134, 60), "pink_terracotta": (161, 78, 78), "magenta_terracotta": (149, 88, 108), "yellow_terracotta": (186, 133, 35), "black_concrete": (12, 14, 20), "gray_concrete": (62, 66, 74), "light_gray_concrete": (150, 152, 152), "mangrove_leaves": (92, 130, 40), "acacia_log": (104, 98, 88), "bamboo_block": (128, 150, 60), "iron_block": (220, 220, 220), "iron_trapdoor": (200, 200, 200), "stripped_spruce_log": (116, 90, 54)})
EYE = 1.62                                                       # a player's eye over the floor he stands on
def motion(n):
    return json.load(open(f"{RP}/animations/{n}.animation.json"))["animations"]
def still(m, pose=None):
    """faces and size of a figure; pose = {bone: channels} in place of its frozen one"""
    n = m["id"].split(":")[1]; s = m["still"]; e = json.load(open(f"{ROOT}/QoL_BP/entities/{n}.json"))["minecraft:entity"]; pose = pose or list(motion(n).values())[s["pose"]]["bones"]; k = e["components"].get("minecraft:scale", {"value": 1})["value"]
    if s.get("age"): k = e["component_groups"]["qol:" + s["age"]]["minecraft:scale"]["value"]
    return faces(n, s["coat"], pose), k * float(str(client(n).get("scripts", {}).get("scale", 1)).split(":")[-1])
def moment(m, t, act=None):
    """the bones of a figure as the game adds them up: its pose and the motion over it at second t, or its act number `act` (1, 2, 3) at second t"""
    n = m["id"].split(":")[1]; c = client(n)["animations"]; A = motion(n); mob_raster.bake(n[6:], []); clip = lambda k: A.get(c[k]) or mob_raster.ANIM[c[k]]; pose = list(A)[m["still"]["pose"]]; out = {}
    if act: on = [(clip(f"act{act}"), t)]
    else:
        st = json.load(open(f"{RP}/animation_controllers/{n}.animation_controllers.json"))["animation_controllers"][c["scene"]]["states"]["rest"]["animations"]
        on = [(A[pose], 0)] + [(clip(k), t) for q in st for k, w in q.items() if k[:4] in ("live", "work") and f"== {m['still']['pose']}" in w]
    for a, t in on:
        L = a.get("animation_length"); t = t if not L else t % L if a.get("loop") is True else min(t, L)
        for b, chs in a.get("bones", {}).items():
            o = out.setdefault(b, {"rotation": np.zeros(3), "position": np.zeros(3), "scale": np.ones(3)})
            for ch in o:
                if ch in chs: o[ch] = o[ch] + mob_raster.number(chs[ch], t, (1, 1, 1) if ch == "scale" else (0, 0, 0)) - (ch == "scale")
    return out
def acts(m):
    """how long each act of a figure lasts"""
    n = m["id"].split(":")[1]; txt = open(f"{ROOT}/QoL_BP/scripts/zoo_stills.js").read(); i = txt.index(f'"{n[6:]}": {{'); return json.loads(txt[i:txt.index("}", i) + 1].split(": ", 1)[1])["show"]
def corners(m, fs, sc):
    """every corner of a figure in the world"""
    a = np.radians(m["still"]["yaw"]); Q = np.concatenate([p for p, _ in fs]) * (-1, 1, -1) / 16 * sc
    return np.stack([np.cos(a) * Q[:, 0] - np.sin(a) * Q[:, 2] + m["spot"]["x"], Q[:, 1] + m["y"], np.sin(a) * Q[:, 0] + np.cos(a) * Q[:, 2] + m["spot"]["z"]], 1)
def museum():
    """the museum island: its blocks and its rooms, in the order one meets them"""
    return dump(False, ["museum"])["isles"][0]
def stand(e):
    """where a visitor stands before a room, and where he comes from"""
    return np.array((e["view"]["x"], e["view"]["z"])), np.array((e["X"] + .5, e["front"] - 12.) if e["end"] else (e["X"] + .5, e["u0"] - 1.))
def sticks(e, m, X):
    """how far a figure reaches into the west, east, north and south wall, the ceiling and the floor"""
    top = e["y"] + e["high"] + 1
    return [max(0, e["x0"] + 1 - X[:, 0].min()), max(0, X[:, 0].max() - e["x1"]), max(0, e["z0"] + 1 - X[:, 2].min()), max(0, X[:, 2].max() - e["z1"]), max(0, X[:, 1].max() - top), max(0, m["y"] - .6 - X[:, 1].min())]
UNKNOWN = set()
def room(d, e, w=1100, h=620):
    """the room without its animals, from where a visitor stands: picture, distances, camera"""
    x0, x1, z0, z1, y = e["x0"], e["x1"], e["z0"], e["z1"], e["y"]; lo = (x0 - 9, y - 1, z0 - 9); hi = (x1 + 10, y + max(8, e["high"] + 1), z1 + 10); g, names = halves(d["ops"], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    UNKNOWN.update(n.split(" ")[0] for n in names[1:] if color(n) == (150, 140, 130))
    st, _ = stand(e); main = np.mean([[m["spot"]["x"], m["spot"]["z"]] for m in e["members"][:1]] * 2 + [[(x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2]], 0); eye = np.array((st[0], y + 1 + EYE, st[1])); far = np.hypot(*(main - st)); look = np.array((main[0], y + 1.4 + min(e["high"], 9) * .2, main[1]))
    fov = float(np.clip(np.degrees(2 * np.arctan((e["u1"] - e["u0"]) * .5 / max(far - 2, 5))), 62, 88))
    P = [(0, 0, 0, 0)] + [(*color(n), .1 if n == "glass" else 0 if n in ("stone_button", "wall_sign", "deepslate_tile_wall") or n.startswith("light_block") else .7 if n == "water" else 1) for n in names[1:]]; q = lambda v: (np.array(v) - lo) * 2
    im = np.asarray(shoot(g, P, q(eye), q(look), w, h, fov, sun=(.25, .9, .2), haze=2000, ambient=.66, direct=.42), float).copy(); cam = camera(eye, look, fov); _, f, r, u, k = cam
    px, py = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); D = (f + r * (px * k)[..., None] + u * (py * k * h / w)[..., None]).reshape(-1, 3); D /= np.linalg.norm(D, axis=1)[:, None]; D[abs(D) < 1e-9] = 1e-9; solid = np.array([p[3] >= 1 for p in P] + [False] * (256 - len(P))); hit, t, _, _ = march(g, np.tile(q(eye), (len(D), 1)), D, 500, solid)
    return im, np.where(hit, t / 2, 1e9).reshape(h, w), cam
def fill(im, depth, cam, e, poses=None):
    """the animals into the picture; returns which figure each dot belongs to (0 = none)"""
    who = np.zeros(depth.shape, int)
    for i, m in enumerate(e["members"]):
        fs, sc = still(m, poses and poses.get(i)); over = sticks(e, m, corners(m, fs, sc)); was = depth.copy()
        if max(over) > .15 and not poses: print("   ", e["title"], m["id"], "sticks out: west east north south top floor", [round(float(v), 1) for v in over])
        put(im, depth, fs, np.array([m["spot"]["x"], m["y"], m["spot"]["z"]]), m["still"]["yaw"], sc, cam); who[depth < was] = i + 1
    return who
def view(d, e, w=1100 // (2 if "SMALL" in os.environ else 1), h=620 // (2 if "SMALL" in os.environ else 1)):
    im, depth, cam = room(d, e, w, h); fill(im, depth, cam, e); return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
def lab(c):
    c = np.clip(c, 0, 255) / 255.; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92) @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / (.9505, 1, 1.089); f = np.where(c > .008856, np.cbrt(c), 7.787 * c + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def measure(d, e, w=550, h=310):
    """[(who, share of the picture in %, colour distance to what is round it, the part of it that is darker or lighter)]"""
    im, depth, cam = room(d, e, w, h); empty = depth.copy(); who = fill(im, depth, cam, e); L = lab(im); out = []
    for i, m in enumerate(e["members"]):
        on = who == i + 1
        if on.sum() < 12: out.append((m, 100 * on.mean(), 0., 0.)); continue
        alone = im * 0; da = np.full((h, w), 1e9); put(alone, da, *(lambda f: (f[0], np.array([m["spot"]["x"], m["y"], m["spot"]["z"]]), m["still"]["yaw"], f[1]))(still(m)), cam); whole = da < 1e8
        r = max(4, int(np.sqrt(on.sum()) * .22)); near = on.copy()
        for _ in range(r): near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
        ring = near & ~on; a, b = L[on].mean(0), L[ring].mean(0); out.append((m, 100 * on.mean(), float(np.linalg.norm(a - b)), float(on.sum() / max(1, whole.sum()))))
    return out
def portrait(d, mob, name):
    m = next(m for e in d["rooms"] for m in e["members"] if m["id"] == "qol:still_" + mob); fs, sc = still(m); im = np.zeros((384, 384, 3)); z = np.full((384, 384), 1e9)
    top = max(float(p[:, 1].max()) for p, _ in fs) / 16 * sc; put(im, z, fs, np.zeros(3), -28, sc, camera(np.array([0, top * .8, top * 1.7]), (0, top * .62, 0), 36))
    Image.fromarray(np.dstack([np.clip(im, 0, 255), 255 * (z < 1e8)]).astype(np.uint8), "RGBA").resize((96, 96), Image.LANCZOS).quantize(64).save(f"{RP}/textures/ui/tome/{name}.png", optimize=True)
if __name__ == "__main__":
    if sys.argv[1] == "--portrait": portrait(museum(), *sys.argv[2:4]); sys.exit()
    ask = sys.argv[1] == "--measure"; d = museum()
    for e in d["rooms"]:
        if sys.argv[2:] and e["title"] not in sys.argv[2:]: continue
        if ask:
            for i, (m, size, far, free) in enumerate(measure(d, e)): print(json.dumps([e["title"], e["floor"], i, m["id"].split("still_")[1], m["still"].get("age") or "adult", round(size, 2), round(far, 1), round(free, 2)]), flush=True)
        else: view(d, e).save(f"{sys.argv[1]}/diorama_{e['title'].replace(' ', '_')}.png"); print(e["title"], e["wing"], e["side"], flush=True)
    if UNKNOWN: print("no colour of their own:", *sorted(UNKNOWN))
