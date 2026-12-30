#!/usr/bin/env python3
"""The anthills from their own code on made-up land: three looks, the nest cut open, a fungus garden.   python3 tools/ant_view.py OUTDIR"""
import json, os, sys, tempfile
import numpy as np
from mars_deep_view import ask, RGB
from voxel_view import shoot, glow_of
RGB.update({"grass_block": (104, 150, 62), "dirt": (134, 96, 67), "coarse_dirt": (119, 85, 59), "dirt_with_roots": (126, 90, 64), "rooted_dirt": (126, 90, 64), "podzol": (92, 63, 24), "packed_mud": (142, 106, 79), "stone": (126, 126, 126), "deepslate": (80, 80, 83), "oak_log": (109, 85, 50), "spruce_log": (58, 37, 16), "oak_leaves": (70, 120, 40), "spruce_leaves": (60, 92, 60), "acacia_leaves": (110, 130, 50), "acacia_log": (103, 97, 87), "sand": (219, 207, 163), "mycelium": (111, 99, 105), "brown_mushroom": (150, 110, 80), "red_mushroom": (200, 40, 35), "brown_mushroom_block": (149, 111, 81), "soul_soil": (76, 58, 47), "web": (228, 233, 234), "chest": (160, 110, 50), "hay_block": (166, 139, 12), "melon_block": (110, 145, 30), "pumpkin": (198, 118, 24), "honeycomb_block": (229, 148, 30), "larval_cell": (230, 220, 190), "poppy": (200, 40, 30), "dandelion": (240, 210, 40), "azure_bluet": (220, 225, 210), "bedrock": (60, 60, 60)})
SIM = '''const { World } = await import("./world_mock.mjs").catch(() => import(process.env.MOCK)), A = await import("./scripts/anthill.js"), M = await import("./scripts/mound.js"), fs = await import("node:fs");
const style = process.env.STYLE, w = new World(), S = 44, H = new Map(), rnd = ((s) => () => ((s = (s * 16807) % 2147483647) / 2147483647))(77), h = (x, z) => 63 + Math.round(2.6 * Math.sin(x / 15 + 1) + 2.2 * Math.sin(z / 12) + (Math.hypot(x, z) < 6 ? -(2.6 * Math.sin(x / 15 + 1) + 2.2 * Math.sin(z / 12)) : 0));
const top = style === "tower" ? "sand" : "grass_block", under = style === "tower" ? "sand" : "dirt"; for (let x = -S; x <= S; x++) for (let z = -S; z <= S; z++) for (let y = 56; y < 100; y++) { const g = h(x, z); w.m.set(`${x},${y},${z}`, "minecraft:" + (y > g ? "air" : y === g ? top : y > g - 4 ? under : "stone")); }
const [log, leaf, tall] = style === "needles" ? ["spruce_log", "spruce_leaves", 13] : style === "tower" ? ["acacia_log", "acacia_leaves", 6] : ["oak_log", "oak_leaves", 6];
for (let n = 0; n < (style === "needles" ? 46 : style === "tower" ? 7 : 12); n++) { const x = Math.round((rnd() - .5) * 82), z = Math.round((rnd() - .5) * 82), g = h(x, z); if (Math.hypot(x, z) < 19) continue; for (let y = 1; y <= tall; y++) w.m.set(`${x},${g + y},${z}`, "minecraft:" + log);
  for (let a = -4; a <= 4; a++) for (let b = -4; b <= 4; b++) for (let y = 2; y < tall + 3; y++) { const d = Math.hypot(a, b), r = style === "needles" ? (tall + 2 - y) * .33 * (y % 2 ? 1 : .7) : style === "tower" ? (y > tall - 1 && y < tall + 1 ? 3.6 : 0) : (y > tall - 3 ? 2.6 - Math.max(0, y - tall) : 0); if (d <= r && (a || b || y > tall)) w.m.set(`${x + a},${g + y},${z + b}`, "minecraft:" + leaf); } }
if (!M.buildMound(w, 0, h(0, 0) + 1, 0, rnd, style)) throw "no mound"; A.digNest(w, { x: 0, y: h(0, 0) + 1, z: 0 }, (r) => { if (r !== "done") throw r; }); const rec = A.recordAt("minecraft:overworld", 0, h(0, 0) + 1, 0);
const ids = ["air"], a = new Uint8Array(89 * 89 * 104); for (let x = -S; x <= S; x++) for (let z = -S; z <= S; z++) for (let y = -4; y < 100; y++) { const t = w.typeAt(x, y, z).replace(/^[a-z]+:/, ""); let n = ids.indexOf(t); if (n < 0) n = ids.push(t) - 1; a[((x + S) * 89 + z + S) * 104 + y + 4] = n; }
fs.writeFileSync(process.env.OUT, a); fs.writeFileSync(process.env.OUT + ".json", JSON.stringify({ ids, rooms: rec.rooms, mouths: rec.mouths }));'''
def nest(style):
    out = os.path.join(tempfile.mkdtemp(), "a"); ask(SIM, {"STYLE": style, "OUT": out, "MOCK": os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "QoL_BP", "tests", "world_mock.mjs")}); i = json.load(open(out + ".json")); return np.fromfile(out, np.uint8).reshape(89, 89, 104).transpose(0, 2, 1), i
def pal(ids, thin=()): return [(*RGB.get(k, (150, 100, 70)), 0 if k in ("air", "cave_air", *thin) else .5 if k in ("short_grass", "fern", "web") else 1) for k in ids]
if __name__ == "__main__":
    o = sys.argv[1]
    for s in ("craters", "tower", "needles"):
        g, i = nest(s); e = {"craters": (68, 96, 8), "tower": (66, 84, 14), "needles": (30, 82, 22)}[s]; shoot(g, pal(i["ids"]), e, (43, 67, 45), 1100, 720, 70, sun=(.5, .7, -.4), haze=600).save(f"{o}/ant_{s}.png")
        if s == "craters":
            # the nest as those who study ants show it: poured full, the earth taken away
            c = np.zeros(g.shape, np.uint8); X, Yy, Z = np.meshgrid(np.arange(89) - 44, np.arange(104) - 4, np.arange(89) - 44, indexing="ij"); kinds = ["", "tunnel", "larva", "garden", "store", "rubbish", "queen"]; hollow = (g == 0) & (Yy < 62) | (g == 0) & (Yy < 66) & (np.hypot(X, Z) < 24) & np.isin(np.roll(g, -4, 1), [n for n, t in enumerate(i["ids"]) if t in ("dirt", "grass_block", "coarse_dirt", "packed_mud", "dirt_with_roots")]); soft = np.isin(g, [n for n, t in enumerate(i["ids"]) if t in ("brown_mushroom", "red_mushroom", "moss_block", "brown_mushroom_block", "bone_block", "hay_block", "melon_block", "pumpkin", "chest", "honeycomb_block", "larval_cell", "web")]) & (Yy < 60)
            c[hollow | soft] = 1
            for r in i["rooms"]: c[(c > 0) & (np.hypot(X - r["x"], Z - r["z"]) <= max(r["a"], r["b"]) + .8) & (Yy >= r["y"]) & (Yy < r["y"] + r["h"] + 1)] = kinds.index(r["type"])
            tint = [(0, 0, 0, 0), (176, 176, 184, 1), (238, 226, 190, 1), (120, 170, 80, 1), (222, 158, 40, 1), (120, 92, 76, 1), (190, 50, 44, 1)]; shoot(c, tint, (118, 58, 128), (44, 33, 44), 1100, 1100, 44, sun=(.6, .5, .6), haze=2000, sky=np.array((28, 24, 26), np.float32), ambient=.55, direct=.6).save(f"{o}/ant_cast.png")
            lamps = {k: (1, .55, .25) for k, n in enumerate(i["ids"]) if n == "shroomlight"}
            for t in ("garden", "store", "rubbish"):
                r = next((r for r in i["rooms"] if r["type"] == t), None)
                if not r: continue
                cx, cy, cz = r["x"] + 44, r["y"] + 4, r["z"] + 44; best = max(((np.hypot(a, b), a, b) for a in range(-8, 9) for b in range(-8, 9) if (g[cx + a, cy:cy + 3, cz + b] == 0).all()), key=lambda v: v[0])
                shoot(g, pal(i["ids"]), (cx + best[1] + .5, cy + 2.4, cz + best[2] + .5), (cx - best[1] * .6 + .5, cy + 1.2, cz - best[2] * .6 + .5), 1100, 720, 86, sun=(.4, .8, .3), haze=60, sky=np.array((20, 14, 10), np.float32), ambient=.34, direct=.12, glow=glow_of(g, lamps, 4, 5, 1.6)).save(f"{o}/ant_{t}.png")
