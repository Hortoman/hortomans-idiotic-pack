#!/usr/bin/env python3
"""One sheet with all of Mars (his order, 2027-01-01, 20:04: "a complete map of mars with everything, trails, biomes including underworld"): the surface above, the underworld below, same place under same place.
    python3 tools/mars_everything.py OUT.jpg [DIR of an earlier run]       asked from the game's own code; run it again when towns, trails, caves or forests change"""
import json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw
import mars_atlas as A
from mars_atlas import F, GROWS, BP, mark, place, load, paint, cast
S = 3584 / 8192; W, HH = 3584, 1792; M, TOP, GAP = 90, 190, 150
# calmer than the map of the biomes: the trails must be seen on them
SOFT = {"Polar ice": (226, 236, 244), "Badlands": (196, 92, 66), "Broken land": (136, 92, 150), "Dunes": (222, 184, 104), "Dry river country": (104, 150, 168), "Landslides": (214, 140, 150), "Red forest": (112, 14, 34), "Red weed": (168, 72, 74), "Canyon floor": (104, 60, 40), "Volcano": (62, 56, 62)}
REST = [(126, 104, 92), (186, 128, 84), (226, 176, 132), (190, 112, 66), (170, 110, 80), (150, 100, 76)]
ASK = '''const fs = await import("node:fs"), R = await import("./scripts/mars_trails.js"), P = await import("./scripts/mars_posts_data.js"), C = await import("./scripts/mars_factory_data.js"), S = await import("./scripts/mars_spots.js"), G = await import("./scripts/marsgeo.js");
const tubes = []; for (let a = 0; a < 32; a++) for (let b = 0; b < 16; b++) { const t = G.tubeAt(a, b); if (t) tubes.push({ light: t.light, p: t.pts.map((p) => [a * 256 + p[0], b * 256 + p[2], p[1], p[3]]) }); }
fs.writeFileSync(process.env.ATLAS, JSON.stringify({ trails: R.trails, posts: P.POSTS, signs: P.SIGNS, factory: S.FACTORY, tubes }));'''
def run(sim, out):
    p = os.path.join(BP, "tests", f"zz_all{os.getpid()}.mjs"); open(p, "w").write(sim)
    try: subprocess.run(["sh", "tests/run_tests.sh", os.path.basename(p)], cwd=BP, check=True, env={**os.environ, "ATLAS": out})
    finally: os.remove(p)
def text(d, x, y, t, size, fill=(255, 255, 255), a="mm", bold=True): d.text((x, y), t, font=F(size, bold), fill=fill, stroke_width=4, stroke_fill=(20, 8, 4), anchor=a)
def icon(d, x, y, kind, r=9):
    e = (18, 9, 6)
    if kind == "town": d.ellipse((x - r - 2, y - r - 2, x + r + 2, y + r + 2), fill=e); d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 246, 236)); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(70, 190, 90))
    elif kind == "camp": d.polygon([(x, y - r - 5), (x + r + 5, y + r), (x - r - 5, y + r)], fill=(255, 140, 30), outline=e, width=3); d.line([(x, y - r + 2), (x, y + r - 1)], fill=(255, 255, 255), width=4)
    elif kind == "hut": d.rectangle((x - r, y - 3, x + r, y + r), fill=(140, 92, 48), outline=e, width=2); d.polygon([(x - r - 5, y - 2), (x, y - r - 5), (x + r + 5, y - 2)], fill=(206, 84, 44), outline=e, width=2)
    elif kind == "sign": d.line([(x, y - 2), (x, y + 9)], fill=e, width=5); d.rectangle((x - 9, y - 9, x + 9, y + 2), fill=(60, 190, 176), outline=e, width=2)
    elif kind in ("tube", "hollow", "worm"): c = {"tube": (196, 150, 255), "hollow": (120, 232, 120), "worm": (255, 236, 120)}[kind]; d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=c, outline=e, width=3); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=e)
    elif kind == "star": d.polygon([(x + (20 if k % 2 == 0 else 8) * math.sin(k * math.pi / 5), y - (20 if k % 2 == 0 else 8) * math.cos(k * math.pi / 5)) for k in range(10)], fill=(255, 62, 48), outline=(255, 240, 220), width=3)
def road(d, V, w, z):
    col, n = {5: ((255, 240, 110), 7), 4: ((255, 218, 80), 6), 3: ((246, 190, 60), 4.6), 2: ((190, 255, 190), 3.4), 1: ((170, 232, 176), 2.6)}[w]; d.line(V, fill=(40, 18, 10), width=round((n + 4) * z), joint="curve"); return col, n
def main(out, d=None):
    if not d: d = tempfile.mkdtemp(); run(A.SIM, d); run(ASK, d + "/all.json"); print(d)
    i, a = json.load(open(d + "/i.json")), json.load(open(d + "/all.json")); doors = json.load(open(os.path.join(BP, "..", "tools", "mars", "entrances.json"))); main_ = max({q[4] for q in doors}, key=[q[4] for q in doors].count); L = i["L"]
    once = []; [once.append(q) for q in sorted((q for q in doors if q[4] == main_), key=lambda q: -q[3]) if all(math.hypot((q[0] - o[0] + 4096) % 8192 - 4096, q[1] - o[1]) > 48 for o in once)]
    H = load(d, "orbit", 4096, 2048)[0]; B = np.fromfile(d + "/biome.d", np.uint8).reshape(1024, 2048); rest = iter(REST); C = [SOFT.get(n) or next(rest) for n, _ in A.BIOMES]; BIG = B.repeat(2, 0).repeat(2, 1)
    gz, gx = np.gradient(H / 2 * 1.6); lit = np.clip((gx * .55 + gz * .55 + .8) / np.sqrt(gx ** 2 + gz ** 2 + 1) / .8, .15, 1.45); lit = (.30 + .62 * lit) * (1 - .38 * cast(H, 2)); up = np.clip((H - 96) / 190, -.5, 1)[..., None]; c = np.array(C, float)[BIG]; c = np.where(up > 0, c + (np.array((255, 236, 214)) - c) * up * .4, c * (1 + up * .45))
    top = Image.fromarray(np.clip(c * lit[..., None], 0, 255).astype(np.uint8)).resize((W, HH), Image.LANCZOS); g = ImageDraw.Draw(top); q = lambda x, z: (x * S, z * S)
    for under in (True, False):
        for t in sorted(a["trails"], key=lambda t: t["w"]):
            for m in (0, 8192, -8192):
                V = [q(p[0] + m, p[1]) for p in t["p"]]
                if max(v[0] for v in V) < -5 or min(v[0] for v in V) > W + 5: continue
                if under: road(g, V, t["w"], 1)
                else: col, n = road(ImageDraw.Draw(Image.new("RGB", (1, 1))), V, t["w"], 1); g.line(V, fill=col, width=round(n), joint="curve")
    for o in once: icon(g, *q(o[0], o[1]), o[5])
    for s in a["signs"]: pass
    spots = []; [spots.append(s) for s in a["signs"] if all(abs(s[0] - o[0]) + abs(s[1] - o[1]) > 40 for o in spots)]; [icon(g, *q(s[0], s[1]), "sign") for s in spots]
    for x, z, k in i["towns"]: icon(g, *q(x, z), "town")
    for p in a["posts"]: x, y = q(p[1], p[2]); icon(g, x, y - 16, "hut" if p[0] else "camp")
    for n, la, lo, dy in (("ASCRAEUS MONS", 11.9, 255.5, -62), ("PAVONIS MONS", 1.5, 247, -56), ("ARSIA MONS", -8.4, 239.9, 74), ("ELYSIUM MONS", 25, 147, -70), ("VALLES MARINERIS", -15.2, 302, 30), ("SYRTIS", 10, 68, 0), ("ACIDALIUM", 45, 330, 0), ("CIMMERIUM", -30, 150, 0), ("UTOPIA", 46, 112, 0), ("THARSIS", 4, 262, 0), ("NORTH POLE", 84, 280, 0), ("SOUTH POLE", -84, 280, 0)): x, z = place(la, lo); text(g, x * S, z * S + dy, n, 27, (255, 236, 214))
    f = a["factory"]
    for n, x, z, dx, dy, an in (("LANDING, TEMPLE, HELL BELOW", L["x"], L["z"] + 90, 30, -6, "lm"), ("FACTORY OF ARES", f["mx"] + f["w"] / 2, f["mz"] + f["h"] / 2, 30, 4, "lm"), ("OLYMPUS MONS", *place(17.2, 226.2)[:2], 34, -44, "lm"), ("HELLAS", *place(-42, 70), 0, -40, "mm"), ("ARGYRE", 4938, 3130, 0, 0, "mm"), ("canyon floor", *place(-10.5, 287), 0, 36, "mm")):
        u, v = q(x, z); icon(g, u, v, "star") if n != "ARGYRE" else None; text(g, u + dx, v + dy, n, 32 if n.isupper() else 25, (255, 214, 90) if n not in ("ARGYRE",) else (255, 236, 214), an)
    # ---- below
    D, E = (np.fromfile(d + "/deep." + k, np.uint8).reshape(1024, 2048) for k in "de"); kind, sky = D & 7, D >= 8; rock = np.array(Image.fromarray(paint(H[::2, ::2], np.zeros_like(kind), np.zeros_like(kind), ["granite"], 4, 2.2)).convert("L"), float); c = np.stack([rock * .24 + 24, rock * .2 + 18, rock * .2 + 20], -1)
    for k, v in GROWS.items(): c[kind == k] = v
    gz, gx = np.gradient(np.where(kind > 0, E, 40).astype(float)); deep = kind > 0; c[deep] *= np.clip(1 + (gx + gz) * .1, .5, 1.45)[deep][:, None]; edge = np.zeros_like(deep)
    for k in (1, 2, 3): edge |= deep & ~np.roll(deep, (k, k), (0, 1))
    c[edge & ~sky] *= .62; c[sky] = c[sky] * 1.15 + np.array((62, 52, 16)); cave = np.array(i["caves"]).reshape(-1, 4); u, v = np.clip(cave[:, 0] // 4, 0, 2047), np.clip(cave[:, 1] // 4, 0, 1023); m = ~deep[v, u]; c[v[m], u[m]] = c[v[m], u[m]] * .45 + np.array((134, 104, 74)) * .55
    low = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((2 * W, 2 * HH), Image.BICUBIC); g = ImageDraw.Draw(low); T = np.fromfile(d + "/trees.d", np.uint16).reshape(-1, 4)
    for x, z, t, red in T[np.argsort(T[:, 2])]:
        r = (4 if t > 13 else 3 if t > 8 else 2) * 2 * S + .3; u, v = x * 2 * S, z * 2 * S; g.ellipse((u - r, v - r, u + r, v + r), fill=(196, 50, 40) if red else (150, 214, 96) if t > 13 else (112, 176, 72) if t > 8 else (92, 146, 62))
    low = low.resize((W, HH), Image.LANCZOS); g = ImageDraw.Draw(low)
    for t in a["tubes"]: V = [q(*p[:2]) for p in t["p"][::3] + t["p"][-1:]]; g.line(V, fill=(8, 7, 9), width=12, joint="curve"); g.line(V, fill=(206, 192, 226), width=6, joint="curve")
    for o in once: icon(g, *q(o[0], o[1]), o[5])
    g.rectangle((*q(L["x"] - 124, L["z"] + 212), *q(L["x"] + 120, L["z"] + 526)), fill=(170, 20, 16), outline=(255, 210, 60), width=4); text(g, (L["x"] + 150) * S, (L["z"] + 370) * S, "HELL", 34, (255, 120, 90), "lm")
    x, z = f["mx"] + f["w"] / 2, f["mz"] + f["h"] / 2; u, v = q(x, z); g.ellipse((u - 20, v - 20, u + 20, v + 20), fill=(255, 130, 30), outline=(255, 236, 190), width=4); text(g, u + 32, v, "ARES, IN HIS PIT", 30, (255, 190, 100), "lm")
    # ---- the sheet
    im = Image.new("RGB", (W + 2 * M, TOP + 2 * HH + GAP + 560), (24, 16, 14)); g = ImageDraw.Draw(im); g.text((M, 26), "MARS, ALL OF IT", font=F(78), fill=(255, 226, 190)); g.text((M, 126), "8192 x 4096 blocks. North is up; the left and right edges are the same place. Above: the surface. Below: what lies under it, at the same scale.", font=F(36, False), fill=(214, 190, 168))
    im.paste(top, (M, TOP)); im.paste(low, (M, TOP + HH + GAP)); g.text((M, TOP + HH + 34), "THE UNDERWORLD, WITH THE CRUST TAKEN OFF", font=F(50), fill=(190, 236, 150)); g.text((M, TOP + HH + 96), f"It lies under {deep.mean() * 100:.0f}% of the planet, water at y 22; {len(T):,} trees grow in it. Brown threads: closed worm caves.", font=F(34, False), fill=(214, 190, 168))
    for y0 in (TOP, TOP + HH + GAP):
        for k in range(8): x = M + (k * 1024) * S; g.line([(x, y0 + HH), (x, y0 + HH + 10)], fill=(214, 190, 168), width=3); g.text((x, y0 + HH + 12), f"x {i['X0'] + k * 1024}", font=F(20, False), fill=(190, 166, 146), anchor="ma") if y0 > TOP else None
        for k in range(4): y = y0 + k * 1024 * S; g.line([(M - 10, y), (M, y)], fill=(214, 190, 168), width=3); g.text((M - 12, y), f"z\n{i['Z0'] + k * 1024}", font=F(18, False), fill=(190, 166, 146), anchor="rm", align="right")
    share = [(B == k).mean() * 100 for k in range(len(A.BIOMES))]; n = {k: sum(o[5] == k for o in once) for k in ("tube", "hollow", "worm")}; total = lambda lo, hi: sum(math.hypot(b[0] - a_[0], b[1] - a_[1]) for t in a["trails"] if lo <= t["w"] <= hi for a_, b in zip(t["p"], t["p"][1:])) / 1000
    leg = [("town", f"{len(i['towns'])} alien towns"), ("-", (255, 226, 90), f"roads, lit: {total(3, 5):.0f},000 blocks"), ("-", (180, 245, 184), f"footpaths to caves: {total(1, 2):.0f},000"), ("sign", f"crossroads with signs ({len(spots)})"), ("camp", f"camps ({sum(p[0] == 0 for p in a['posts'])})"), ("hut", f"miners' huts ({sum(p[0] == 1 for p in a['posts'])})"), ("tube", f"way down: lava tube ({n['tube']})"), ("hollow", f"way down: fallen-in hollow ({n['hollow']})"), ("worm", f"way down: worm cave ({n['worm']})"), None]
    leg += [("s", C[k], f"{A.BIOMES[k][0]} {share[k]:.0f}%" if share[k] >= 1 else f"{A.BIOMES[k][0]} under 1%") for k in sorted(range(len(C)), key=lambda k: -share[k])] + [None] + [("s", GROWS[4], "moss and green woods"), ("s", GROWS[2], "red forest below"), ("s", GROWS[1], "lakes"), ("s", GROWS[3], "mud"), ("s", (136, 170, 60), "open to the sky"), ("-", (206, 192, 226), "lava tubes")]
    x, y = M, TOP + 2 * HH + GAP + 84
    for v in leg:
        if v is None: x, y = M, y + 76; continue
        t = v[-1]; wide = 54 + g.textlength(t, font=F(31, False)) + 44
        if x + wide > W + M: x, y = M, y + 58
        icon(g, x + 20, y, v[0]) if len(v) == 2 else mark(g, x + 20, y, v[1], v[0], 11); g.text((x + 48, y), t, font=F(31, False), fill=(240, 226, 210), anchor="lm"); x += wide
    im.crop((0, 0, im.width, y + 56)).save(out, quality=86, optimize=True, progressive=True); print(im.width, y + 56, os.path.getsize(out) // 1024, "kB")
if __name__ == "__main__": main(*sys.argv[1:3])
