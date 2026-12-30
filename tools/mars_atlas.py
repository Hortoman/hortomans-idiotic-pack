#!/usr/bin/env python3
"""The maps of all Mars, asked from the game's own code (marsgeo, towns, caves, tubes, forests).   python3 tools/mars_atlas.py OUTDIR
mars_satellite.jpg as seen from orbit | mars_biomes.png what each part is | mars_under.jpg the underworld with its roof off, and what grows there. The temple has its own: tools/mars_map.py"""
import json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); BP = os.path.join(HERE, "..", "QoL_BP")
F = lambda n, b=True: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), n)
SIM = '''const fs = await import("node:fs"), G = await import("./scripts/marsgeo.js"), T = await import("./scripts/mars_towns.js");
const src = fs.readFileSync("./scripts/mars_caves.js", "utf8").replace("function spheres", "export function spheres"), V = await import("data:text/javascript," + encodeURIComponent(src));
const out = process.env.ATLAS, surf = ["?"], num = (t) => { let i = surf.indexOf(t); return i < 0 ? surf.push(t) - 1 : i; };
const h = (x, z) => G.heightIn(((x % G.W) + G.W) % G.W, Math.max(0.5, Math.min(G.HZ - 0.5, z)));
function sheet(name, x0, z0, w, d, step) {
  const H = new Uint16Array(w * d), S = new Uint8Array(w * d), R = new Uint8Array(w * d);
  for (let j = 0; j < d; j++) for (let i = 0; i < w; i++) H[j * w + i] = h(x0 + i * step + 0.5, z0 + j * step + 0.5);
  for (let j = 0; j < d; j++) for (let i = 0; i < w; i++) {
    const x = ((x0 + i * step + 0.5) % G.W + G.W) % G.W, z = z0 + j * step + 0.5, a = H[j * w + i], s = Math.max(Math.abs((H[j * w + Math.min(w - 1, i + 1)]) - a), Math.abs(H[Math.min(d - 1, j + 1) * w + i] - a)) / step;
    const g = G.ground(x, z, s), red = g.surf && g.rock !== "ice" && s < 3 ? G.redZone(Math.floor(x), Math.floor(z)) : 0; S[j * w + i] = num(g.surf || G.strata(g.rock, x, a, z)); R[j * w + i] = red;
  }
  fs.writeFileSync(`${out}/${name}.h`, Buffer.from(H.buffer)); fs.writeFileSync(`${out}/${name}.s`, S); fs.writeFileSync(`${out}/${name}.r`, R);
}
const FK = ["", "bad", "broken", "dune", "dry", "slide"], FF = new Uint8Array(2048 * 1024); for (let j = 0; j < 1024; j++) for (let i = 0; i < 2048; i++) FF[j * 2048 + i] = FK.indexOf(G.forms.kindAt(i * 4 + 2, j * 4 + 2).kind); fs.writeFileSync(out + "/forms.d", FF);
const L = { x: Math.floor(G.LANDING.mx), z: Math.floor(G.LANDING.mz) };
sheet("all", 0, 0, 2048, 1024, 4); sheet("orbit", 0, 0, 4096, 2048, 2);
// the land's kind, by the same questions ground() asks
const B = new Uint8Array(2048 * 1024), FN = { bad: 1, broken: 2, dune: 3, dry: 4, slide: 5 };
for (let j = 0; j < 1024; j++) for (let i = 0; i < 2048; i++) { const x = i * 4 + 2, z = j * 4 + 2, g = G.ground(x, z, 0), [lat, lon] = G.latLonOf(x, z), e = G.elevation(lat, lon), f = G.forms.kindAt(x, z), r = G.redZone(x, z);
  B[j * 2048 + i] = g.rock === "ice" ? 0 : r === 2 ? 6 : f.kind && f.w > 0.3 ? FN[f.kind] : r === 1 ? 7 : g.rock === "canyon" ? 8 : g.rock === "basalt" ? (e > 5000 ? 9 : 10) : e < -1500 ? 11 : e > 6000 ? 12 : 13; } fs.writeFileSync(out + "/biome.d", B);
const hh = (x, z) => G.heightIn((x + G.W) % G.W, Math.max(0.5, Math.min(G.HZ - 0.5, z))), tubes = [], caves = [], doors = [];
const kept = (x, z) => Math.hypot(x - L.x, z - L.z - 95) < 160 || (Math.abs(x - L.x) < 136 && z - L.z > 200 && z - L.z < 536);
for (let cx = 0; cx < 32; cx++) for (let cz = 0; cz < 16; cz++) { const t = G.tubeAt(cx, cz); if (t) tubes.push({ p: t.pts.filter((_, i) => i % 3 === 0).map((p) => [Math.round(cx * 256 + p[0]), Math.round(cz * 256 + p[2])]) }); }
// the underworld: its floor, what lies on it, and every tree where grow() in mars_deep.js puts it
const D = new Uint8Array(2048 * 1024), E = new Uint8Array(2048 * 1024), trees = [], hs = (a, b, n) => { let h = Math.imul(a * 374761393 ^ b * 668265263 ^ n * 1274126177, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return (h >>> 0) / 4294967296; };
for (let j = 0; j < 1024; j++) for (let i = 0; i < 2048; i++) { const x = i * 4 + 2, z = j * 4 + 2, c = G.deep.at(x, z), k = j * 2048 + i; if (!c) continue; E[k] = c.floor; D[k] = (c.lake ? 1 : c.red ? 2 : hs(x >> 2, z >> 2, 4) < 0.07 ? 3 : 4) + (c.open ? 8 : 0); }
for (let cx = 0; cx < 1024; cx++) for (let cz = 0; cz < 512; cz++) { const R = (n) => hs(cx * 8, cz, 70 + n); if (R(0) > 0.5) continue; const x = cx * 8 + 1 + Math.floor(R(1) * 6), z = cz * 8 + 1 + Math.floor(R(2) * 6), c = G.deep.at(x, z); if (!c || c.lake || c.room < 11) continue; const t = Math.min(6 + Math.floor(R(3) ** 1.6 * 17), c.room - 4); trees.push(x, z, t, c.red ? 1 : 0); }
fs.writeFileSync(out + "/deep.d", D); fs.writeFileSync(out + "/deep.e", E); fs.writeFileSync(out + "/trees.d", Buffer.from(new Uint16Array(trees).buffer));
for (let cx = 0; cx < 128; cx++) for (let cz = 0; cz < 64; cz++) for (const [x, y, z, r, opens] of V.spheres(cx, cz, 128, hh)) {
  const X = cx * 64 + x, Z = cz * 64 + z; if (Z < 0 || Z >= G.HZ || kept(X, Z)) continue; const top = hh(X, Z); if (y - r > top) continue;
  caves.push(Math.round(X), Math.round(Z), Math.round(y), Math.round(r * 2)); if (opens && y + r >= top - 1) doors.push([Math.round(X), Math.round(Z)]); }
fs.writeFileSync(out + "/i.json", JSON.stringify({ surf, L, X0: G.X0, Z0: G.Z0, W: G.W, HZ: G.HZ, towns: T.allTowns().map((t) => [t.mx, t.mz, t.variant]), tubes, caves, doors }));'''
COL = {"red_sand": (198, 116, 52), "red_sandstone": (186, 99, 29), "smooth_red_sandstone": (200, 128, 74), "granite": (160, 112, 92), "orange_terracotta": (176, 96, 48), "hardened_clay": (158, 100, 72), "brown_terracotta": (92, 66, 50), "red_terracotta": (150, 68, 50), "white_terracotta": (214, 184, 166), "tuff": (108, 109, 100), "gravel": (131, 127, 126), "basalt": (72, 71, 76), "smooth_basalt": (76, 76, 82), "blackstone": (50, 44, 50), "snow": (244, 248, 250), "packed_ice": (170, 200, 240), "smooth_sandstone": (226, 208, 160)}
KINDS = {"plain": ((255, 224, 90), "on the plains"), "cliff": ((255, 140, 50), "on cliffs"), "mountain": ((200, 170, 255), "on high ground"), "polar": ((90, 200, 255), "in the polar lands")}
def place(lat, lon): return ((lon - 100) % 360) / 360 * 8192, (90 - lat) / 180 * 4096
NAMES = [("OLYMPUS MONS", 18.65, 226.2, -66), ("Ascraeus Mons", 11.9, 255.5, -44), ("Pavonis Mons", 1.5, 247, -40), ("Arsia Mons", -8.4, 239.9, 52), ("Elysium Mons", 25, 147, -44), ("VALLES MARINERIS", -15.5, 297, 26), ("HELLAS BASIN", -42, 70, 0), ("Argyre basin", -50, 317, 0), ("Syrtis (dark basalt)", 10, 68, 0), ("Acidalium (dark basalt)", 45, 330, 0), ("Cimmerium (dark basalt)", -30, 150, 0), ("NORTHERN PLAINS", 52, 200, 0), ("Utopia", 47, 118, 0), ("SOUTHERN HIGHLANDS", -52, 215, 0), ("Erythraeum (dark basalt)", -22, 350, 0)]
def load(d, n, w, h): return (np.fromfile(f"{d}/{n}.h", np.uint16).reshape(h, w).astype(float), np.fromfile(f"{d}/{n}.s", np.uint8).reshape(h, w), np.fromfile(f"{d}/{n}.r", np.uint8).reshape(h, w))
def paint(H, S, R, names, step, strong=1.0):
    c = np.array([COL.get(n, (150, 90, 60)) for n in names], float)[S]; c[R == 1] = c[R == 1] * .55 + np.array((190, 40, 50)) * .45; c[R == 2] = (128, 14, 30)
    ice = np.isin(S, [i for i, n in enumerate(names) if n in ("snow", "packed_ice")]); tone = np.clip((H - 96) / 130, -.75, 1)[..., None]; c = np.where(ice[..., None], c, np.where(tone > 0, c + (np.array((255, 226, 190)) - c) * tone * .55, c * (1 + tone * .55)))
    gz, gx = np.gradient(H / step * strong); n = 1 / np.sqrt(gx ** 2 + gz ** 2 + 1); light = np.clip((gx * .6 + gz * .6 + .62) * n, 0, 1.4) / .62; return np.clip(c * (.42 + .58 * np.clip(light, .1, 1.7))[..., None], 0, 255).astype(np.uint8)
def word(d, x, y, t, size, fill=(255, 255, 255), a="mm"): d.text((x, y), t, font=F(size), fill=fill, stroke_width=3, stroke_fill=(20, 8, 4), anchor=a)
def frame(img, title, sub, legend, i, x0, z0, scale, grid, rows=1):
    """scale: pixels per block"""
    M, TOP = 70, 120; w, h = img.size; im = Image.new("RGB", (w + 2 * M, h + TOP + 60 + 46 * rows + 20), (24, 16, 14)); im.paste(img, (M, TOP)); d = ImageDraw.Draw(im); d.text((M, 18), title, font=F(44), fill=(255, 226, 190)); d.text((M, 74), sub, font=F(24, False), fill=(214, 190, 168))
    gx = math.ceil((x0 + i["X0"]) / grid) * grid
    while (gx - i["X0"] - x0) * scale <= w: x = M + (gx - i["X0"] - x0) * scale; d.line([(x, TOP + h), (x, TOP + h + 10)], fill=(214, 190, 168), width=2); d.text((x, TOP + h + 14), f"x {gx}", font=F(18, False), fill=(214, 190, 168), anchor="ma"); gx += grid
    gz = math.ceil((z0 + i["Z0"]) / grid) * grid
    while (gz - i["Z0"] - z0) * scale <= h: y = TOP + (gz - i["Z0"] - z0) * scale; d.line([(M - 10, y), (M, y)], fill=(214, 190, 168), width=2); d.text((M - 12, y), f"z\n{gz}", font=F(17, False), fill=(214, 190, 168), anchor="rm", align="right"); gz += grid
    x, y = M, TOP + h + 60 + 18
    for col, shape, text in legend:
        wide = 46 + d.textlength(text, font=F(23, False)) + 30
        if x + wide > w + M: x, y = M, y + 46
        mark(d, x + 16, y, col, shape); d.text((x + 40, y), text, font=F(23, False), fill=(240, 226, 210), anchor="lm"); x += wide
    return im
def mark(d, x, y, col, shape="o", r=7):
    e = (20, 8, 4)
    if shape == "o": d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=e, width=2)
    elif shape == "s": d.rectangle((x - r - 2, y - r, x + r + 2, y + r), fill=col, outline=e, width=2)
    elif shape == "p": d.polygon([(x, y - 17), (x + 17, y + 11), (x - 17, y + 11)], fill=col, outline=(255, 210, 60), width=3)
    elif shape == "-": d.line([(x - 14, y), (x + 14, y)], fill=e, width=9); d.line([(x - 14, y), (x + 14, y)], fill=col, width=5)
    elif shape == "x": [d.line([(x - r, y - s * r), (x + r, y + s * r)], fill=e, width=7) for s in (1, -1)]; [d.line([(x - r, y - s * r), (x + r, y + s * r)], fill=col, width=3) for s in (1, -1)]
def cast(H, step, sun=(-1, -1), slope=.42, far=60):
    """1 where the low sun (north-west) is hidden behind higher ground"""
    s = np.zeros(H.shape, np.float32)
    for k in range(1, far): up = np.roll(H, (-sun[1] * k, -sun[0] * k), (0, 1)); up[:k] = 0; s = np.maximum(s, up - H - k * step * 1.41 * slope)       # round the world, but not over the pole
    return np.clip(s / 5, 0, 1)
def temple_from_above():
    """top block and height of everything built at the landing, x by z"""
    sys.path[:0] = [BP]; import mars_tomb as T; from tomb_view import RGB
    T.master(); full = np.where(T.grid > 0, T.grid, T.ground); names = [n.split("{")[0].replace("_slab", "").replace("_stairs", "") for n in T.names]
    hy = T.NY - 1 - (full > 1)[:, :, ::-1].argmax(2); tid = np.take_along_axis(full, hy[..., None], 2)[..., 0]; old = np.take_along_axis(T.ground, np.asarray(T.heights, int)[..., None], 2)[..., 0]
    return T, np.array([RGB.get(n, (150, 100, 70)) for n in names], float)[tid], hy, T.grid.any(2) & ((hy != T.heights) | (tid != old))
def satellite(d, i, out):
    H, S, R = load(d, "orbit", 4096, 2048); names = i["surf"]; c = np.array([COL.get(n, (150, 90, 60)) for n in names], np.float32)[S]
    grey = c.mean(-1, keepdims=True); c = grey + (c - grey) * .82; c[R == 1] = c[R == 1] * .62 + np.array((150, 34, 38)) * .38; c[R == 2] = (104, 16, 28)
    T, col, hy, made = temple_from_above(); L = i["L"]
    for a in range(0, T.NX, 2):
        for b in range(0, T.NZ, 2):
            if made[a:a + 2, b:b + 2].sum() > 1: u, v = (L["x"] - T.XA + a) // 2, (L["z"] - T.ZA + b) // 2; c[v, u] = col[a:a + 2, b:b + 2].reshape(-1, 3).mean(0); H[v, u] = hy[a:a + 2, b:b + 2].mean()
    ice = np.isin(S, [k for k, n in enumerate(names) if n in ("snow", "packed_ice")])[..., None]; tone = np.clip((H - 96) / 150, -.7, 1)[..., None]
    c = np.where(ice, c * (.97, .985, 1), np.where(tone > 0, c + (np.array((238, 190, 150)) - c) * tone * .5, c * (1 + tone * .5)))
    gz, gx = np.gradient(H / 2 * 1.5); lit = np.clip((gx * .55 + gz * .55 + .75) / np.sqrt(gx ** 2 + gz ** 2 + 1) / .75, .12, 1.6); lit = np.clip(lit, 0, 1) + np.clip(lit - 1, 0, 1) * .5
    lit = (.34 + .66 * lit) * (1 - .5 * cast(H, 2)); c = np.clip(c * lit[..., None], 0, 255).astype(np.uint8); img = Image.fromarray(c); g = ImageDraw.Draw(img)
    for x, z, k in i["towns"]:
        x, z = x / 2, z / 2
        for a, b, r in ((0, 0, 3), (-7, 3, 2.2), (6, 5, 2.4), (2, -7, 2), (-5, -6, 2.2), (9, -3, 2)): g.ellipse((x + a - r + 1, z + b - r + 1, x + a + r + 1, z + b + r + 1), fill=(60, 30, 18)); g.ellipse((x + a - r, z + b - r, x + a + r, z + b + r), fill=(238, 226, 206))
    img = img.resize((2560, 1280), Image.LANCZOS); g = ImageDraw.Draw(img); s = 2560 / 8192
    for n, la, lo, dx, dy in (("OLYMPUS MONS", 18.65, 226.2, 0, -62), ("VALLES MARINERIS", -7, 283, 0, -46), ("HELLAS", -42, 70, 0, 0), ("ELYSIUM MONS", 25, 147, 0, -52), ("SYRTIS", 10, 68, 0, 0), ("ACIDALIUM", 45, 330, 0, 0), ("CIMMERIUM", -30, 150, 0, 0), ("ARGYRE", -50, 317, 0, 0)):
        x, z = place(la, lo); g.text((x * s + dx, z * s + dy), n, font=F(24, False), fill=(255, 244, 230), stroke_width=2, stroke_fill=(40, 16, 8), anchor="mm")
    x, z = L["x"] * s, (L["z"] + 95) * s; g.ellipse((x - 44, z - 44, x + 44, z + 44), outline=(255, 255, 255), width=3); g.line((x + 31, z + 31, x + 62, z + 62), fill=(255, 255, 255), width=3); g.text((x + 68, z + 64), "YOU LAND HERE", font=F(26), fill=(255, 255, 255), stroke_width=3, stroke_fill=(40, 16, 8), anchor="lm")
    im = Image.new("RGB", (2560, 1280 + 330)); im.paste(img, (0, 0)); im.paste((14, 10, 10), (0, 1280, 2560, 1610)); im = close_ups(im, c, L, i); im.save(out + "/mars_satellite.jpg", quality=90)
def close_ups(im, c, L, i):
    """four windows below the globe, two pixels a cell"""
    g = ImageDraw.Draw(im); P = lambda la, lo: tuple(int(v / 2) for v in place(la, lo))
    for k, (n, (x, z)) in enumerate((("The landing and the temple", (L["x"] // 2, (L["z"] + 95) // 2)), ("Olympus Mons", P(18.65, 226.2)), ("Red forest, Acidalium", P(47, 331)), ("Broken land, Aram", P(0, 338)))):
        w, h = 158, 72; z = max(h, min(2047 - h, z)); x = max(w, min(4095 - w, x)); p = Image.fromarray(c[z - h:z + h, x - w:x + w]).resize((616, 281), Image.LANCZOS); X = 16 + k * 636; im.paste(p, (X, 1296)); g.text((X + 14, 1296 + 262), n, font=F(24), fill=(255, 255, 255), stroke_width=3, stroke_fill=(30, 12, 6), anchor="ls")
    return im
BIOMES = [("Polar ice", (236, 244, 250)), ("Badlands", (226, 74, 52)), ("Broken land", (150, 92, 190)), ("Dunes", (250, 214, 96)), ("Dry river country", (78, 170, 214)), ("Landslides", (255, 150, 196)), ("Red forest", (124, 10, 34)), ("Red weed", (196, 92, 98)), ("Canyon floor", (112, 58, 34)), ("Volcano", (44, 40, 46)), ("Dark basalt", (104, 100, 104)), ("Lowlands", (206, 150, 96)), ("High dust plains", (246, 200, 158)), ("Old highlands", (212, 120, 62))]
def biomes(d, i, out, H):
    B = np.fromfile(d + "/biome.d", np.uint8).reshape(1024, 2048); c = np.array([b[1] for b in BIOMES], float)[B]; gz, gx = np.gradient(H / 4 * 2.2); lit = np.clip((gx * .6 + gz * .6 + 1) / np.sqrt(gx ** 2 + gz ** 2 + 1), .45, 1.25)
    img = Image.fromarray(np.clip(c * (.55 + .45 * lit)[..., None], 0, 255).astype(np.uint8)); g = ImageDraw.Draw(img); q = lambda x, z: (x / 4, z / 4)
    for x, z, k in i["towns"]: mark(g, *q(x, z), (255, 255, 255), "o", 5)
    for n, la, lo, dy in NAMES: x, z = place(la, lo); word(g, x / 4, z / 4 + dy, n.replace(" (dark basalt)", ""), 25 if n.isupper() else 20)
    L = i["L"]; x, z = q(L["x"], L["z"]); mark(g, x, z + 30, (30, 26, 32), "p"); word(g, x + 24, z + 34, "LANDING, TEMPLE, HELL", 21, (255, 214, 60), "lm")
    share = [(B == k).mean() * 100 for k in range(len(BIOMES))]; order = sorted(range(len(BIOMES)), key=lambda k: -share[k]); leg = [(BIOMES[k][1], "s", f"{BIOMES[k][0]} {share[k]:.0f}%" if share[k] >= 1 else f"{BIOMES[k][0]} under 1%") for k in order] + [((255, 255, 255), "o", f"{len(i['towns'])} alien towns")]
    frame(img, "MARS, THE BIOMES", "8192 x 4096 blocks. North is up; the left and right edges are the same place. The green underworld lies below about half of it.", leg, i, 0, 0, .25, 1024, 3).quantize(250, dither=0).save(out + "/mars_biomes.png", optimize=True)
    print({BIOMES[k][0]: round(share[k], 1) for k in order})
GROWS = {1: (38, 92, 150), 2: (112, 24, 30), 3: (74, 62, 56), 4: (74, 118, 44)}      # lake, red ground, mud, moss
def under(d, i, out, H, caves):
    """Mars with its crust taken off: rock, the floor of the underworld in relief, every tree, the tubes that lead down"""
    D, E = (np.fromfile(d + "/deep." + k, np.uint8).reshape(1024, 2048) for k in "de"); kind, sky = D & 7, D >= 8; L = i["L"]; s = 2560 / 8192
    rock = np.array(Image.fromarray(paint(H, np.zeros_like(kind), np.zeros_like(kind), ["granite"], 4, 2.2)).convert("L"), float); c = np.stack([rock * .2 + 20, rock * .17 + 15, rock * .17 + 17], -1)
    for k, v in GROWS.items(): c[kind == k] = v
    floor = np.where(kind > 0, E, 40).astype(float); gz, gx = np.gradient(floor); lit = np.clip(1 + (gx + gz) * .1, .5, 1.45); deep = kind > 0; c[deep] *= lit[deep][:, None]
    edge = np.zeros_like(deep)                                                       # the walls throw a shadow on the floor
    for a, b in ((1, 1), (2, 2), (3, 3)): edge |= deep & ~np.roll(deep, (a, b), (0, 1))
    c[edge & ~sky] *= .62; c[sky] = c[sky] * 1.12 + np.array((46, 38, 12))
    a, b = np.clip(caves[:, 0] // 4, 0, 2047), np.clip(caves[:, 1] // 4, 0, 1023); m = ~deep[b, a]; c[b[m], a[m]] = c[b[m], a[m]] * .5 + np.array((120, 92, 66)) * .5
    img = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((5120, 2560), Image.BICUBIC); g = ImageDraw.Draw(img); T = np.fromfile(d + "/trees.d", np.uint16).reshape(-1, 4); z2 = 5120 / 8192
    for x, z, t, red in T[np.argsort(T[:, 2])]:
        r = (4 if t > 13 else 3 if t > 8 else 2) * z2 + .4; u, v = x * z2, z * z2; g.ellipse((u - r + 1.4, v - r + 1.4, u + r + 1.4, v + r + 1.4), fill=(10, 16, 10)); g.ellipse((u - r, v - r, u + r, v + r), fill=((206, 52, 40) if t > 8 else (166, 34, 32)) if red else (150, 214, 96) if t > 13 else (112, 176, 72) if t > 8 else (92, 146, 62))
    img = img.resize((2560, 1280), Image.LANCZOS); g = ImageDraw.Draw(img); q = lambda x, z: (x * s, z * s)
    for t in i["tubes"]: g.line([q(*p) for p in t["p"]], fill=(8, 7, 9), width=9); g.line([q(*p) for p in t["p"]], fill=(206, 200, 214), width=4); mark(g, *q(*t["p"][0]), (255, 214, 60), "o", 6)
    g.rectangle((*q(L["x"] - 124, L["z"] + 212), *q(L["x"] + 120, L["z"] + 526)), fill=(170, 20, 16), outline=(255, 210, 60), width=2); word(g, (L["x"] + 150) * s, (L["z"] + 370) * s, "HELL", 25, (255, 110, 80), "lm")
    # four windows made of the real blocks, the roof taken off
    from mars_deep_view import ask, world, RGB
    wins = windows(kind, sky, E, T); W, HH = 400 * 3, 176 * 3; sheet = Image.new("RGB", (2560, 1280 + 130 + 2 * (HH + 74) + 330), (18, 13, 13)); sheet.paste(img, (0, 130)); g = ImageDraw.Draw(sheet); g.text((40, 20), "MARS WITH THE CRUST TAKEN OFF", font=F(46), fill=(255, 226, 190)); area = deep.mean() * 100
    g.text((40, 80), f"The underworld lies under {area:.0f}% of the planet, floors at about y 14 to 38, water at y 22. {len(T):,} trees grow in it. Same outline as the maps of the surface, north is up.".replace(",0", ",0"), font=F(25, False), fill=(214, 190, 168))
    for k, (name, x, z) in enumerate(wins):
        p = topless(*world(x - 200, z - 88, 400, 176, 176), RGB, sky).resize((W, HH), 0); X, Y = 40 + (k % 2) * (W + 80), 1280 + 130 + 24 + (k // 2) * (HH + 74); sheet.paste(p, (X, Y)); g.text((X, Y + HH + 6), name, font=F(28), fill=(255, 236, 206)); g.text((X + W, Y + HH + 10), f"x {x + i['X0']}  z {z + i['Z0']}", font=F(23, False), fill=(200, 176, 156), anchor="ra")
        u, v = q(x, z); w = 200 * s; h = 88 * s; g.rectangle((u - w, v - h + 130, u + w, v + h + 130), outline=(255, 255, 255), width=3); g.text((u - w, v - h + 126), "ABCD"[k], font=F(30), fill=(255, 255, 255), stroke_width=3, stroke_fill=(20, 8, 4), anchor="lb"); g.text((X + 14, Y + 12), "ABCD"[k], font=F(44), fill=(255, 255, 255), stroke_width=4, stroke_fill=(20, 8, 4))
    y = 1280 + 130 + 2 * (HH + 74) + 40; n = T[T[:, 3] == 0]
    leg = [((74, 118, 44), "s", "moss, with grass, ferns, azaleas"), ((150, 214, 96), "o", f"giant green trees, 14 to 22 high ({(n[:, 2] > 13).sum():,})"), ((112, 176, 72), "o", f"green trees, 9 to 13 ({((n[:, 2] > 8) & (n[:, 2] < 14)).sum():,})"), ((92, 146, 62), "o", f"young green trees ({(n[:, 2] < 9).sum():,})"), ((38, 92, 150), "s", "lakes with water lilies"), ((74, 62, 56), "s", "mud"), ((112, 24, 30), "s", "red ground with crimson roots"), ((206, 52, 40), "o", f"red trees ({(T[:, 3] == 1).sum():,})"), ((156, 156, 58), "s", "paler: open to the sky"), ((206, 200, 214), "-", f"{len(i['tubes'])} dead lava tubes"), ((255, 214, 60), "o", "way into a tube"), ((120, 92, 66), "-", "dry caves"), ((170, 20, 16), "s", "hell")]; x = 40
    for col, shape, text in leg:
        wide = 46 + g.textlength(text, font=F(26, False)) + 44
        if x + wide > 2540: x, y = 40, y + 52
        mark(g, x + 16, y, col, shape, 9); g.text((x + 40, y), text, font=F(26, False), fill=(240, 226, 210), anchor="lm"); x += wide
    g.text((40, y + 44), "Too small for the map: glow berries hang from the roof on vines, lamps glow in it and under the water, spore blossoms.", font=F(25, False), fill=(214, 190, 168)); sheet.crop((0, 0, 2560, y + 90)).save(out + "/mars_under.jpg", quality=88); print("trees", len(T), "windows", wins)
def windows(kind, sky, E, T):
    """the places that show most: giant trees, lakes, red against green, a hollow"""
    box = lambda m: (lambda c: c[44:, 100:] - c[:-44, 100:] - c[44:, :-100] + c[:-44, :-100])(np.pad(m.astype(float), ((1, 0), (1, 0))).cumsum(0).cumsum(1)); giant = np.zeros(kind.shape); b = T[(T[:, 2] > 13) & (T[:, 3] == 0)]; np.add.at(giant, (b[:, 1] // 4, b[:, 0] // 4), 1); red = np.zeros(kind.shape); r = T[T[:, 3] == 1]; np.add.at(red, (r[:, 1] // 4, r[:, 0] // 4), 1); green = np.zeros(kind.shape); r = T[T[:, 3] == 0]; np.add.at(green, (r[:, 1] // 4, r[:, 0] // 4), 1)
    out = []; land = box(kind > 0)
    for n, score in (("Hall of the giant trees", box(giant) * (box(sky) < 1)), ("Lakes", np.minimum(box(kind == 1), 1700) * (box(sky) < 1) + box(green) * 6), ("Red forest against green", np.minimum(box(red), box(green)) + land * .01), ("A hollow, its roof fallen in", np.minimum(box(sky), 1500) * .1 + np.minimum(box(green), 40) + np.minimum(box((kind > 0) & ~sky), 1200) * .06)):
        score[:60] = 0; score[-60:] = 0
        for _, x, z in out: score[max(0, z // 4 - 22 - 60):z // 4 - 22 + 60, max(0, x // 4 - 50 - 120):x // 4 - 50 + 120] = 0
        a, b = np.unravel_index(score.argmax(), score.shape); out.append((n, int(b + 50) * 4, int(a + 22) * 4))
    return out
def topless(g, ids, at, RGB, sky):
    """the blocks from above, everything over the roof of the underworld taken off"""
    col = np.array([RGB.get(k, RGB.get(k.replace("qol:", "").split("_terracotta")[0] + "_terracotta", (150, 100, 70))) for k in ids], float); airy = np.array([k in ("air", "cave_air", "water") or "vines" in k or k == "spore_blossom" for k in ids])
    nx, ny, nz = g.shape; pic = np.zeros((nx, nz, 3)); top = np.zeros((nx, nz)); a = airy[g]
    for x in range(nx):
        for z in range(nz):
            c = a[x, :, z]; y = 10
            while y < 40 and not (c[y] and c[y + 1] and c[y + 2]): y += 1                      # the floor of the underworld, if there is one here
            if y >= 40 and sky[min(1023, (at[1] + z) // 4), (at[0] + x) // 4 % 2048]: k = int(np.nonzero(~c)[0].max()); pic[x, z] = col[g[x, k, z]]; top[x, z] = min(k, 50); continue      # the slope that leads up out of a hollow
            if y >= 40: pic[x, z] = (44, 36, 38); top[x, z] = 46; continue
            run = y
            while run < ny - 1 and c[run]: run += 1
            k = run - 1                                                                      # up to the crown or the roof; a crown is taken, the roof is not
            leafy = ids[g[x, run, z]].startswith(("azalea_leaves", "warped_stem", "crimson_stem", "shroomlight")) or (ids[g[x, run, z]] == "nether_wart_block" and run < ny - 4 and a[x, run + 1:run + 5, z].any()) or (ids[g[x, run, z]] == "verdant_froglight" and a[x, run + 1:run + 4, z].any())
            if leafy:
                while run < ny - 1 and not c[run]: run += 1
                k = run - 1
            else:
                k = y - 1
                if ids[g[x, y, z]] == "water":
                    while ids[g[x, k + 1, z]] == "water": k += 1
            pic[x, z] = col[g[x, k, z]]; top[x, z] = k
            if ids[g[x, k, z]] == "water": pic[x, z] = pic[x, z] * .75 + np.array((30, 90, 130)) * .25
    gx, gz = np.gradient(top); lit = np.clip(1 + (gx + gz) * .09, .5, 1.35); return Image.fromarray(np.clip(pic * lit[..., None], 0, 255).astype(np.uint8).transpose(1, 0, 2))
def main(out):
    d = tempfile.mkdtemp(); p = os.path.join(BP, "tests", "zz_atlas.mjs"); open(p, "w").write(SIM)
    try: subprocess.run(["sh", "tests/run_tests.sh", "zz_atlas.mjs"], cwd=BP, check=True, env={**os.environ, "ATLAS": d})
    finally: os.remove(p)
    i = json.load(open(d + "/i.json")); L = i["L"]; lx, lz = L["x"], L["z"]; caves = np.array(i["caves"]).reshape(-1, 4); H, S, R = load(d, "all", 2048, 1024)
    satellite(d, i, out); biomes(d, i, out, H); q = lambda x, z: (x / 4, z / 4)
    under(d, i, out, H, caves)
    print("towns", len(i["towns"]), "tubes", len(i["tubes"]), "caves", len(caves))
if __name__ == "__main__": sys.path.insert(0, HERE); main(sys.argv[1])
