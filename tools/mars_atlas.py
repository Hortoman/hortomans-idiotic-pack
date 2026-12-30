#!/usr/bin/env python3
"""The maps of all Mars, asked from the game's own code (marsgeo, towns, caves, tubes, forests).   python3 tools/mars_atlas.py OUTDIR
mars_satellite.jpg as seen from orbit | mars_biomes.png what each part is | mars_under.png caves and lava tubes. The temple has its own: tools/mars_map.py"""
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
const D = new Uint8Array(2048 * 1024); for (let j = 0; j < 1024; j++) for (let i = 0; i < 2048; i++) { const c = G.deep.at(i * 4 + 2, j * 4 + 2); D[j * 2048 + i] = c ? (c.open ? 4 : c.lake ? 3 : c.red ? 2 : 1) : 0; } fs.writeFileSync(out + "/deep.d", D);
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
def main(out):
    d = tempfile.mkdtemp(); p = os.path.join(BP, "tests", "zz_atlas.mjs"); open(p, "w").write(SIM)
    try: subprocess.run(["sh", "tests/run_tests.sh", "zz_atlas.mjs"], cwd=BP, check=True, env={**os.environ, "ATLAS": d})
    finally: os.remove(p)
    i = json.load(open(d + "/i.json")); L = i["L"]; lx, lz = L["x"], L["z"]; caves = np.array(i["caves"]).reshape(-1, 4); H, S, R = load(d, "all", 2048, 1024)
    satellite(d, i, out); biomes(d, i, out, H); q = lambda x, z: (x / 4, z / 4)
    # below the ground
    base = np.array(Image.fromarray(paint(H, S, R, i["surf"], 4, 2.2)).convert("L"), float); img = np.stack([base * .22 + 16, base * .19 + 13, base * .2 + 18], -1); deep = np.zeros((1024, 2048)); tall = np.zeros((1024, 2048)); a, b = np.clip(caves[:, 0] // 4, 0, 2047), np.clip(caves[:, 1] // 4, 0, 1023)
    top = H[b, a]; t = np.clip((top - caves[:, 2]) / 90, 0, 1); img[b, a] = np.stack([255 - 175 * t, 190 - 100 * t, 90 + 130 * t], -1)
    dd = np.fromfile(d + "/deep.d", np.uint8).reshape(1024, 2048); lum = (.62 + base / 420)[..., None]
    for k, c in ((1, (58, 128, 52)), (2, (142, 26, 36)), (3, (44, 104, 170)), (4, (255, 176, 96))): img[dd == k] = (np.array(c) * lum)[dd == k]
    img = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); g = ImageDraw.Draw(img)
    for t in i["tubes"]: g.line([q(*p) for p in t["p"]], fill=(12, 10, 14), width=9); g.line([q(*p) for p in t["p"]], fill=(236, 232, 240), width=4); mark(g, *q(*t["p"][0]), (255, 214, 60), "o", 6)
    seen = []
    for x, z in i["doors"]:
        if all(abs(x - u) + abs(z - v) > 60 for u, v in seen): seen.append((x, z))
    for x, z in seen: mark(g, *q(x, z), (255, 255, 255), "x", 5)
    g.rectangle((*q(lx - 124, lz + 212), *q(lx + 120, lz + 526)), fill=(170, 20, 16), outline=(255, 210, 60), width=2); word(g, lx / 4 + 40, lz / 4 + 92, "HELL", 25, (255, 110, 80), "lm")
    leg = [((58, 128, 52), "s", "green underworld"), ((44, 104, 170), "s", "its lakes"), ((142, 26, 36), "s", "red forest below"), ((255, 176, 96), "s", "hollow: open to the sky"), ((236, 232, 240), "-", f"{len(i['tubes'])} dead lava tubes"), ((255, 214, 60), "o", "way into a tube"), ((255, 190, 90), "s", "cave near the surface"), ((80, 90, 220), "s", "deep cave"), ((255, 255, 255), "x", f"{len(seen)} cave mouths in open ground"), ((170, 20, 16), "s", "hell")]
    frame(img, "MARS, BELOW THE GROUND", "The green underworld lies under half the planet, at about y 14 to 70. Lava tubes lead down to it from the highlands.", leg, i, 0, 0, .25, 1024, 2).quantize(250, dither=0).save(out + "/mars_under.png", optimize=True)
    print("towns", len(i["towns"]), "tubes", len(i["tubes"]), "mouths", len(seen), "caves", len(caves))
if __name__ == "__main__": main(sys.argv[1])
