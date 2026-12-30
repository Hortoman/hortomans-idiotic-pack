#!/usr/bin/env python3
"""The Tomb of the Iron Pharaoh on Mars, in the canyon wall it is built into: the ground and the build come from the game's own scripts.   python3 tools/tomb_view.py OUTDIR [view ...]"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BP = os.path.join(HERE, "..", "QoL_BP"); sys.path[:0] = [HERE, BP]
from voxel_view import shoot
SIM = r'''
const G = await import("./scripts/marsgeo.js"), C = await import("./scripts/mars_complex.js"), fs = await import("node:fs"); const PAD = { x: Math.round(G.LANDING.x), z: Math.round(G.LANDING.z) }, groundAt = (x, z) => G.heightIn(PAD.x + x - G.X0, PAD.z + z - G.Z0), out = [];
for (let cx = (PAD.x >> 4) - 7; cx <= (PAD.x >> 4) + 7; cx++) for (let cz = (PAD.z >> 4) - 6; cz <= (PAD.z >> 4) + 11; cz++) { const q = G.chunkBoxes(cx, cz, (a, b) => C.boxesFor(a, b, PAD, groundAt)); for (const b of q.boxes ?? q ?? []) out.push(b); }
fs.writeFileSync(process.env.OUT, JSON.stringify({ PAD, DY: C.DY, out })); console.log(out.length, C.DY, PAD);
'''
def build():
    probe = os.path.join(BP, "tests", "zz_tomb.mjs"); open(probe, "w").write(SIM)
    try: r = subprocess.run(["sh", "tests/run_tests.sh", "zz_tomb.mjs"], cwd=BP, capture_output=True, text=True, env={**os.environ, "OUT": "/tmp/tomb.json"}); print(r.stdout.strip(), r.stderr[-600:])
    finally: os.remove(probe)
    return json.load(open("/tmp/tomb.json"))
RGB = {"red_sand": (190, 102, 33), "red_sandstone": (186, 99, 29), "smooth_red_sandstone": (181, 97, 31), "cut_red_sandstone": (189, 101, 31), "chiseled_red_sandstone": (183, 96, 27), "hardened_clay": (152, 94, 67), "orange_terracotta": (161, 83, 37), "red_terracotta": (143, 61, 46), "white_terracotta": (209, 178, 161), "brown_terracotta": (77, 51, 35), "yellow_terracotta": (186, 133, 35), "light_gray_terracotta": (135, 106, 97),
       "smooth_sandstone": (223, 214, 170), "cut_sandstone": (217, 206, 159), "gold_block": (246, 208, 61), "lapis_block": (30, 67, 140), "iron_block": (220, 220, 220), "iron_bars": (136, 139, 135), "verdant_froglight": (229, 244, 228), "ochre_froglight": (250, 245, 206), "soul_lantern": (110, 220, 225), "blackstone": (42, 35, 40), "basalt": (73, 72, 77), "smooth_basalt": (72, 72, 78), "clay": (160, 166, 179), "oak_planks": (162, 130, 78), "deepslate": (80, 80, 82), "stone": (125, 125, 125), "gravel": (131, 127, 126), "sea_lantern": (200, 230, 220), "blue_ice": (116, 167, 253), "packed_ice": (141, 180, 250)}
def scene():
    d = build(); W, H, D = 200, 256, 280; ox, oz = d["PAD"]["x"] - 100, d["PAD"]["z"] - 80; v = np.zeros((W, H, D), np.uint8); names = [""]; odd = {}
    for a, b, c, e, f, g, t in d["out"]:
        n = t.split(" ")[0].replace("minecraft:", ""); 
        if n == "air": i = 0
        else:
            if n not in names: names.append(n)
            i = names.index(n)
        lo = max(a - ox, 0), max(b, 0), max(c - oz, 0); v[lo[0]:max(0, e - ox + 1), lo[1]:min(H, f + 1), lo[2]:max(0, g - oz + 1)] = i
    pal = [(0, 0, 0, 0)] + [(*RGB.get(n, (170, 100, 60)), .5 if n == "iron_bars" else 1) for n in names[1:]]; print([n for n in names[1:] if n not in RGB]); return v, pal, d["DY"]
#        eye and look, from the landing pad (x east, z south), heights as written in mars_complex.js
VIEWS = {"front": ((4, 118, 108), (0, 124, 44)), "side": ((-75, 150, 92), (5, 112, 50)), "air": ((70, 230, 150), (-5, 120, 45)), "pad": ((6, 194, -16), (-6, 187, 20)), "hall": ((0, 102.6, 43), (-1, 103, 27)), "pharaoh": ((7.5, 87, 41), (-3, 84, 30))}
if __name__ == "__main__":
    out = sys.argv[1]; v, pal, dy = scene()
    for n, (e, l) in VIEWS.items():
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        shoot(v, pal, (e[0] + 100, e[1] + dy, e[2] + 80), (l[0] + 100, l[1] + dy, l[2] + 80), 900, 640, sun=(.35, .7, .6)).save(os.path.join(out, f"tomb_{n}.png")); print(n, flush=True)
