#!/usr/bin/env python3
"""The zoo's island as blocks: from the air, from above, and from eye height.   python3 tools/zoo_island_view.py OUTDIR [name ...]"""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from zoo_common import dump, color
from voxel_view import shoot, glow_of
THIN = {"short_grass", "fern", "deadbush", "waterlily", "poppy", "dandelion", "azure_bluet", "cornflower", "oxeye_daisy", "crimson_roots", "crimson_fungus", "iron_chain", "iron_bars", "spruce_fence", "lantern", "ladder", "wall_sign", "stone_button"}
Y0, Y1 = -64, 128
def grid_of(d):
    H = max(-r["x0"] for r in d["land"][:1]); g = np.zeros((2 * H, Y1 - Y0, 2 * H), np.uint8); names = [""]
    for a, b, c, e, f, h, t in d["ops"]:
        n = t.split(" ")[0]
        if f < Y0 or b >= Y1: continue
        if n == "air" or n.startswith("light_block") or n == "barrier": v = 0
        else:
            if n not in names: names.append(n)
            v = names.index(n)
        g[max(0, a + H):e + H + 1, max(0, b - Y0):f - Y0 + 1, max(0, c + H):h + H + 1] = v
    return g, names, H
def palette(names): return [(0, 0, 0, 0)] + [(*color(n), .45 if n in THIN or n == "glass" else .7 if n == "water" or "stained" in n else 1) for n in names[1:]]
def above(g, names, S=3):
    pal = np.array([color(n) if n else (0, 0, 0) for n in names], float); solid = g > 0; top = g.shape[1] - 1 - solid[:, ::-1].argmax(1); t = np.take_along_axis(g, top[:, None, :], 1)[:, 0]
    c = pal[t]; gx, gz = np.gradient(top.astype(float)); lit = np.clip(1 + (gx + gz) * .1, .55, 1.35) * (.9 + .012 * np.clip(top + Y0 - 64, -8, 40)); return Image.fromarray(np.clip(c * lit[..., None], 0, 255).astype(np.uint8).transpose(1, 0, 2)).resize((g.shape[0] * S, g.shape[2] * S), 0)
VIEWS = {"air_sw": ((-300, 190, 330), (0, 60, 0), 62), "air_ne": ((290, 180, -310), (0, 62, 10), 62), "mountain": ((30, 72, -60), (88, 96, -150), 78), "lake": ((-34, 69, 82), (-96, 66, 88), 84), "road": ((141, 66.6, 46), (138, 66, 110), 84), "avenue": ((112, 66, 1), (200, 68, 0), 80), "gate_mars": ((176, 67, -176), (200, 70, -200), 80), "gate_nether": ((-172, 67, 172), (-196, 70, 197), 80), "gate_end": ((172, 67, 172), (196, 70, 197), 80), "woods": ((-70, 67, -110), (-110, 68, -140), 84), "tunnel": ((22, 67, -139), (70, 67, -140), 80)}
# the sewer, by the light of its own lamps; the island cut open; Mars and the way down into the Nether from the gates, with the lands' own fills
SEWER = {"sewer_long": ((-120.5, 42.2, 57), (-129.5, 42, 20), 88), "sewer_hall": ((-118, 44.5, -23), (-131, 44, -46), 96), "sewer_bay": ((-134.5, 41.8, 14), (-118, 42.5, 26), 88), "sewer_swim": ((-127, 36.5, 49), (-128.2, 41.5, 20), 90), "sewer_cave": ((-93, 59.5, 77), (-113, 54, 69), 80)}
LAMPS = {"lantern": (1, .62, .3), "sea_lantern": (.13, .25, .27), "shroomlight": (1, .5, .2)}
THIN_TOO = {"moss_carpet", "hanging_roots", "web", "iron_bars", "iron_chain", "lantern", "lightning_rod", "grindstone", "stone_brick_wall", "spruce_fence"}
LOW = {"short_grass", "fern", "deadbush", "short_dry_grass", "poppy", "dandelion", "oxeye_daisy", "azure_bluet", "cornflower", "brown_mushroom", "red_mushroom", "seagrass"}; TALL = {"large_fern", "tall_grass", "tall_dry_grass", "kelp"}
def halves(ops, x0, x1, y0, y1, z0, z1):
    """the same blocks in half blocks, so that slabs, stairs, bars, chains and lanterns have their shape"""
    g = np.zeros(((x1 - x0) * 2, (y1 - y0) * 2, (z1 - z0) * 2), np.uint8); names = [""]; SIDE = {0: (1, None), 1: (0, None), 2: (None, 1), 3: (None, 0)}
    for a, b, c, e, f, h, t in ops:
        a, b, c, e, f, h = max(a, x0), max(b, y0), max(c, z0), min(e, x1 - 1), min(f, y1 - 1), min(h, z1 - 1)
        if a > e or b > f or c > h: continue
        n = t.split(" ")[0]; q = tuple(slice((l - o) * 2, (m - o + 1) * 2) for l, m, o in ((a, e, x0), (b, f, y0), (c, h, z0)))
        if n == "air" or n.startswith("light_block"): g[q] = 0; continue
        if n not in names: names.append(n)
        cell = np.ones((2, 2, 2), bool)
        if n.endswith("_slab"): cell[:, 0 if '"top"' in t else 1] = False
        elif n.endswith("_stairs"): way, up = int(t.split('"weirdo_direction"=')[1][0]), 'upside_down_bit"=true' in t; cell[:] = False; cell[:, 1 if up else 0] = True; xs, zs = SIDE[way]; cell[xs if xs is not None else slice(None), 0 if up else 1, zs if zs is not None else slice(None)] = True
        elif n in LOW: cell[:] = False; cell[0, 0, 0] = cell[1, 0, 1] = True
        elif n in TALL: cell[:] = False; cell[0, :, 0] = cell[1, :, 1] = True
        elif n == "moss_carpet": continue                                   # a sixteenth of a block: less than a half block can show
        elif n in ("lantern", "hanging_roots", "web"): cell[:] = False; cell[0, 1, 0] = True
        elif n in ("iron_chain", "lightning_rod", "stone_brick_wall", "spruce_fence"): cell[:] = False; cell[0, :, 0] = True
        elif n == "iron_bars": cell[:] = False; cell[0, :, 0] = True; cell[1, 1, 1] = True
        elif n == "moss_carpet": cell[:] = False
        g[q] = np.tile(np.where(cell, names.index(n), 0).astype(np.uint8), (e - a + 1, f - b + 1, h - c + 1))
    return g, names
def sewer(ops, out, n, memo={}):
    if not memo: memo["g"] = halves(ops, -156, -84, 24, 70, -96, 86)
    a, names = memo["g"]; e, l, fov = SEWER[n]; q = lambda v: ((v[0] + 156) * 2, (v[1] - 24) * 2, (v[2] + 96) * 2); wet = n in ("sewer_swim", "sewer_cave")
    P = [(*c[:3], 0 if not k else .1 if wet and names[k] == "water" else .62 if names[k] == "water" else 1) for k, c in enumerate(palette(names))]
    gl = glow_of(a, {k: LAMPS[m] for k, m in enumerate(names) if m in LAMPS}, 4, 9, 1.2 if wet else 2.6)
    shoot(a, P, q(e), q(l), 1100, 720, fov, sun=(.3, .9, .3), sky=np.array((16, 34, 48) if wet else (20, 21, 23), np.float32), haze=130 if wet else 420, ambient=.52, direct=.3, glow=gl).save(f"{out}/island_{n}.png")
def cut(g, names, H, out):
    """the west half, sliced along the sewer and along the middle of the safari's outback"""
    from PIL import Image
    pal = np.array([(20, 18, 20)] + [color(n) for n in names[1:]], float); rows = []
    for x in (-128, -26):
        s = g[x + H]; back = s.copy(); depth = np.zeros(s.shape)
        for k in range(1, 9): t = g[x + H + (k if x < -100 else -k)]; m = back == 0; back[m] = t[m]; depth[m] = k
        im = pal[back] * (1 - depth * .07)[..., None]; ys = np.arange(g.shape[1])[:, None] + Y0; empty = back == 0; im[empty] = np.where((ys > 64)[..., None], (158, 194, 232), (30, 27, 30)).repeat(g.shape[2], 1)[empty]; rows.append(Image.fromarray(np.clip(im[::-1][8:], 0, 255).astype(np.uint8)).resize((g.shape[2] * 4, (g.shape[1] - 8) * 4), 0))
    W = Image.new("RGB", (rows[0].width, rows[0].height * 2 + 16), (24, 26, 34)); W.paste(rows[0], (0, 0)); W.paste(rows[1], (0, rows[0].height + 16)); W.save(f"{out}/island_cut.png")
LANDS = """const I = await import("./scripts/zoo_island.js"), T = await import("./scripts/zoo_terrain.js"), Z = await import("./scripts/zoo.js"), fs = await import("node:fs"), p = Z.plan(), ops = [];
const [X, Zz, N, land] = JSON.parse(process.env.AT); for (let x = X; x < X + N; x += 16) for (let z = Zz; z < Zz + N; z += 16) if (x >= 224 || x < -224 || z >= 224 || z < -224) { if (land === "mars") ops.push(...T.marsFills(x, z)); else { for (let a = x; a < x + 16; a += 2) for (let b = z; b < z + 16; b += 2) { const h = T.netherTop(a, b), n = Math.sin(a / 19) + Math.cos(b / 23) + Math.sin((a + b) / 41); ops.push([a, -64, b, a + 1, -38, b + 1, "netherrack"]); if (n > 0.1) ops.push([a, -37, b, a + 1, Math.min(h, -30 + Math.round(n * 26)), b + 1, "netherrack"]); else ops.push([a, -37, b, a + 1, -33, b + 1, "lava"]); } ops.push(...T.netherFills(x, z)); } }
fs.writeFileSync(process.env.OUT, JSON.stringify(ops));"""
GATES = {"to_mars": ((40, -520, 480), "mars", (214, 84, -214), (330, 64, -420), 78), "to_nether": ((-520, 40, 480), "nether", (-212, 84, 212), (-330, -10, 330), 78)}
def gate(d, out, n):
    import json, tempfile; from mars_deep_view import ask
    (x, z, N), land, e, l, fov = GATES[n]; o = os.path.join(tempfile.mkdtemp(), "o"); ask(LANDS, {"AT": json.dumps([x, z, N, land]), "OUT": o}); g = np.zeros((N, 200, N), np.uint8); names = [""]
    from mars_deep_view import RGB
    for a, b, c, e1, f, h, t in d["ops"] + json.load(open(o)):
        t = t.split(" ")[0]
        if a > x + N or e1 < x or c > z + N or h < z or f < -64: continue
        if t in ("air", "barrier") or t.startswith("light_block"): v = 0
        else:
            if t not in names: names.append(t)
            v = names.index(t)
        g[max(0, a - x):max(0, e1 - x + 1), max(0, b + 64):max(0, f + 65), max(0, c - z):max(0, h - z + 1)] = v
    P = [(0, 0, 0, 0)] + [(*(RGB.get(k) if color(k) == (150, 140, 130) and k in RGB else (222, 92, 20) if k == "lava" else (30, 122, 116) if k == "warped_nylium" else color(k)), .45 if k in THIN else .7 if k == "water" else 1) for k in names[1:]]
    q = lambda v: (v[0] - x, v[1] + 64, v[2] - z); shoot(g, P, q(e), q(l), 1100, 720, fov, sun=(-.4, .8, .45), haze=900, steps=1500, sky=np.array((214, 150, 104) if land == "mars" else (120, 60, 54), np.float32)).save(f"{out}/island_{n}.png")
if __name__ == "__main__":
    out = sys.argv[1]; d = dump(); g, names, H = grid_of(d); P = palette(names); above(g, names).save(f"{out}/island_above.png")
    for n in sys.argv[2:] or [*VIEWS, *SEWER, "cut", *GATES]:
        if n in SEWER: sewer(d["ops"], out, n)
        elif n == "cut": cut(g, names, H, out)
        elif n in GATES: gate(d, out, n)
        else: e, l, fov = VIEWS[n]; q = lambda v: (v[0] + H, v[1] - Y0, v[2] + H); shoot(g, P, q(e), q(l), 1100, 720, fov, sun=(-.5, .75, .42), haze=1500 if n.startswith("air") else 700, steps=1500).save(f"{out}/island_{n}.png")
        print(n)
