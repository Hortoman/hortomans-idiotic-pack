#!/usr/bin/env python3
"""The maps of all Mars, asked from the game's own code (marsgeo, towns, caves, tubes, forests).   python3 tools/mars_atlas.py OUTDIR
mars_map.png the surface with its places | mars_under.png caves and lava tubes | mars_landing.png the land round the landing, bigger"""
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
sheet("all", 0, 0, 2048, 1024, 4); sheet("near", L.x - 512, L.z - 230, 1024, 800, 1);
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
def main(out):
    d = tempfile.mkdtemp(); p = os.path.join(BP, "tests", "zz_atlas.mjs"); open(p, "w").write(SIM)
    try: subprocess.run(["sh", "tests/run_tests.sh", "zz_atlas.mjs"], cwd=BP, check=True, env={**os.environ, "ATLAS": d})
    finally: os.remove(p)
    i = json.load(open(d + "/i.json")); L = i["L"]; lx, lz = L["x"], L["z"]; caves = np.array(i["caves"]).reshape(-1, 4); H, S, R = load(d, "all", 2048, 1024)
    count = {k: sum(t[2] == k for t in i["towns"]) for k in KINDS}; forest = (R == 2).mean() * 100
    img = Image.fromarray(paint(H, S, R, i["surf"], 4, 2.2)); g = ImageDraw.Draw(img); q = lambda x, z: (x / 4, z / 4)
    for x, z, k in i["towns"]: mark(g, *q(x, z), KINDS[k][0])
    for n, la, lo, dy in NAMES: x, z = place(la, lo); word(g, x / 4, z / 4 + dy, n, 25 if n.isupper() else 19)
    x, z = q(lx, lz); mark(g, x, z + 30, (30, 26, 32), "p"); word(g, x + 24, z + 34, "LANDING, TEMPLE, HELL", 21, (255, 214, 60), "lm")
    leg = [((30, 26, 32), "p", "landing, black pyramid, hell")] + [(c, "o", f"{count[k]} alien towns {t}") for k, (c, t) in KINDS.items()] + [((128, 14, 30), "s", "red forest"), ((190, 90, 60), "s", "red weed"), ((74, 72, 78), "s", "basalt"), ((244, 248, 250), "s", "ice")]
    frame(img, "MARS", "8192 x 4096 blocks. Pale is high, dark is low. North is up; the left and right edges are the same place.", leg, i, 0, 0, .25, 1024, 2).save(out + "/mars_map.png")
    ff = np.fromfile(d + "/forms.d", np.uint8).reshape(1024, 2048); pic = paint(H, S, R, i["surf"], 4, 2.2).astype(float); pic = pic.mean(-1, keepdims=True) * .55 + pic * .25; tint = {1: (255, 90, 60), 2: (190, 90, 255), 3: (255, 214, 90), 4: (90, 190, 255), 5: (255, 130, 200)}
    for k, c in tint.items(): m = ff == k; pic[m] = pic[m] * .45 + np.array(c) * .5
    img = Image.fromarray(np.clip(pic, 0, 255).astype(np.uint8)); g = ImageDraw.Draw(img)
    for t in i["towns"]: mark(g, *q(t[0], t[1]), (255, 255, 255), "o", 4)
    x, z = q(lx, lz); mark(g, x, z + 30, (30, 26, 32), "p")
    frame(img, "MARS, WHAT THE LAND IS LIKE", "Where the landforms are. Each lies where the real planet has it.", [(tint[1], "s", "badlands"), (tint[2], "s", "broken land"), (tint[3], "s", "dunes"), (tint[4], "s", "dry rivers and lakes"), (tint[5], "s", "landslides"), ((255, 255, 255), "o", "alien towns")], i, 0, 0, .25, 1024, 1).save(out + "/mars_forms.png")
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
    frame(img, "MARS, BELOW THE GROUND", "The green underworld lies under half the planet, at about y 14 to 70. Lava tubes lead down to it from the highlands.", leg, i, 0, 0, .25, 1024, 2).save(out + "/mars_under.png")
    # round the landing
    H, S, R = load(d, "near", 1024, 800); pic = paint(H, S, R, i["surf"], 1, .9); sys.path[:0] = [BP]; import mars_tomb as T; from tomb_view import RGB
    T.master(); full = np.where(T.grid > 0, T.grid, T.ground); names = [n.split("{")[0].replace("_slab", "").replace("_stairs", "") for n in T.names]
    solid = full > 1; hy = T.NY - 1 - solid[:, :, ::-1].argmax(2); tid = np.take_along_axis(full, hy[..., None], 2)[..., 0]; col = np.array([RGB.get(n, (150, 100, 70)) for n in names], float)[tid]
    x0, z0 = 512 - T.XA, 230 - T.ZA; hh = H.copy(); hh[z0:z0 + T.NZ, x0:x0 + T.NX] = hy.T; again = paint(hh, S, R, i["surf"], 1, .9).astype(float); old = np.take_along_axis(T.ground, np.asarray(T.heights, int)[..., None], 2)[..., 0]
    made = (T.grid.any(2) & ((hy != T.heights) | (tid != old))).T; pic = pic.astype(float); sub = again[z0:z0 + T.NZ, x0:x0 + T.NX]; gz, gx = np.gradient(hy.T * .9); sh = np.clip(1 + (gx + gz) * .22, .45, 1.35)[..., None]; pic[z0:z0 + T.NZ, x0:x0 + T.NX] = np.where(made[..., None], np.clip(col.transpose(1, 0, 2) * sh, 0, 255), sub)
    img = Image.fromarray(pic.astype(np.uint8)).resize((2048, 1600), 0).convert("RGBA"); lay = Image.new("RGBA", img.size); g = ImageDraw.Draw(lay); q = lambda x, z: ((x - lx + 512) * 2, (z - lz + 230) * 2)
    near = caves[(abs(caves[:, 0] - lx) < 512) & (caves[:, 1] > lz - 230) & (caves[:, 1] < lz + 570)]
    for x, z, y, r in near: u, v = q(x, z); g.ellipse((u - r, v - r, u + r, v + r), fill=(20, 14, 60, 70))
    for t in i["tubes"]:
        if any(abs(x - lx) < 560 and -280 < z - lz < 620 for x, z in t["p"]): g.line([q(*p) for p in t["p"]], fill=(250, 250, 255, 150), width=26, joint="curve")
    g.rounded_rectangle((*q(lx - 124, lz + 212), *q(lx + 120, lz + 526)), 90, fill=(170, 20, 16, 90), outline=(255, 210, 60, 255), width=4); img = Image.alpha_composite(img, lay).convert("RGB"); g = ImageDraw.Draw(img)
    for x, z, k in i["towns"]:
        if abs(x - lx) < 500 and -220 < z - lz < 560: mark(g, *q(x, z), KINDS[k][0], "o", 14); word(g, q(x, z)[0], q(x, z)[1] - 34, "alien town", 26)
    for t, x, z, s in (("ALIEN TOWN, LANDING", 0, -44, 32), ("bridge", 38, 66, 26), ("temple", 0, 134, 26), ("BLACK PYRAMID", 170, 188, 30), ("HELL, underground", 0, 370, 40), ("CANYON", -165, -4, 34)): word(g, *q(lx + x, lz + z), t, s, (255, 214, 60) if t.isupper() and "CANYON" not in t else (255, 255, 255))
    leg = [((170, 20, 16), "s", "hell, below"), ((236, 232, 240), "-", "lava tube, below"), ((40, 34, 80), "s", "caves, below"), (KINDS["cliff"][0], "o", "alien town")]
    frame(img, "ROUND THE LANDING", "1024 x 800 blocks, the middle of the canyon land. North is up.", leg, i, lx - 512, lz - 230, 2, 200).save(out + "/mars_landing.png")
    print(count, "tubes", len(i["tubes"]), "mouths", len(seen), "forest %.1f%%" % forest, "caves", len(caves))
if __name__ == "__main__": main(sys.argv[1])
