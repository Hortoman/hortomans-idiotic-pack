#!/usr/bin/env python3
"""The light of the museum and of the zoo's dark places, before and after the lamps of zoo_lamps.js: scenes as a visitor sees them by day and by night, and plans by night with the level of every place one walks. Worked out from the lists of blocks (tests/light_map.mjs), drawn, no screenshots.
How bright a level is: l / (4 - 3l), l = level / 15, the curve known for the game's light; not measured on a phone.
python3 tools/light_view.py OUT.png      numpy, pillow, scipy; three at a time, about a minute"""
import json, os, struct, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import diorama_view as V
from museum_sheet import font
from zoo_common import BP
from zoo_island_view import halves
from voxel_view import march, shoot
PROBE = '''import { writeFileSync } from "node:fs"; import { World } from "./world_mock.mjs"; import { lay, lightOf, takes } from "./light_map.mjs";
const Z = await import("./scripts/zoo.js"), I = await import("./scripts/zoo_isles.js"), LD = await import("./scripts/zoo_land.js"), N = await import("./scripts/zoo_island.js"), L = await import("./scripts/zoo_lamps.js"), M = await import("./scripts/zoo_museum.js");
const nature = () => { const p = Z.plan(), ops = []; for (const t of Z.tiles(LD.land(p))) for (const o of N.country(p, t)) { const q = o && Z.clip(o, t); if (q) ops.push(q); } for (const o of Z.design(p)) ops.push(o); return ops; };
const key = process.env.KEY, ops = key === "zoo" ? nature() : I.isle(key).ops(), out = process.env.OUT;
for (const [name, l] of [["before", []], ["after", L.lampsOf(key)]]) { const g = lay([...ops, ...l]), light = lightOf(g), shut = g.names.map((n) => takes(n) === 15);
  for (const [when, less] of [["night", 11], ["day", 0]]) { const level = new Uint8Array(g.cells.length); for (let i = 0; i < level.length; i++) level[i] = Math.max(light.lamps[i], light.sky[i] - less) | (shut[g.cells[i]] ? 128 : 0); writeFileSync(`${out}/${key}_${name}_${when}.bin`, level); }
  const cells = []; for (const [a, b, c, d, e, f, what] of l) for (let x = a; x <= d; x++) for (let y = b; y <= e; y++) for (let z = c; z <= f; z++) { const t = g.names[g.cells[g.at(x, y, z)]]; if (t === what.split(" ")[0]) cells.push([x, y, z, x, y, z, what.replace(/ (keep|replace \\S+)$/, "")]); }
  writeFileSync(`${out}/${key}_${name}.json`, JSON.stringify({ at: [g.x0, g.y0, g.z0], size: [g.H, g.D, g.W], lamps: cells, ops: key === "zoo" ? ops.filter((o) => o[3] >= -70 && o[0] <= -18 && o[5] >= 6 && o[2] <= 20) : ops, rooms: key === "museum" ? M.museumPlan().rooms : [] })); }'''
def work(key, out):
    name = f"zz_light_{key}{os.getpid()}.mjs"; probe = os.path.join(BP, "tests", name); open(probe, "w").write(PROBE)
    try: subprocess.run(["sh", "tests/run_tests.sh", name], cwd=BP, check=True, capture_output=True, env={**os.environ, "KEY": key, "OUT": out})
    finally: os.remove(probe)
def load(out, key, name, when="night"):
    d = json.load(open(f"{out}/{key}_{name}.json")); d["level"] = np.fromfile(f"{out}/{key}_{name}_{when}.bin", np.uint8).reshape(d["size"]); d["open"] = .05 if when == "night" else 1; return d
def bright(v): l = np.clip(v, 0, 15) / 15; return .03 + .97 * l / (4 - 3 * l)
def levels(d, P):
    """the level at points of the world, shaded between the open cells round each as the game does it"""
    L, at = d["level"], np.array(d["at"]); q = P - at - .5; b = np.floor(q).astype(int); f = q - b; s = w = 0
    for i in range(8):
        o = np.array((i & 1, i >> 1 & 1, i >> 2)); c = np.clip(b + o, 0, np.array((L.shape[2], L.shape[0], L.shape[1])) - 1); v = L[c[:, 1], c[:, 2], c[:, 0]]; k = np.where(o, f, 1 - f).prod(1) * (v < 128); s = s + k * (v & 15); w = w + k
    return s / np.maximum(w, 1e-6)
def shade(im, depth, cam, d, who=None, members=()):
    h, w = depth.shape; eye, f, r, u, k = cam; px, py = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); D = f + r * (px * k)[..., None] + u * (py * k * h / w)[..., None]; D /= np.linalg.norm(D, axis=2)[..., None]
    t = np.minimum(depth, 300)[..., None]; m = bright(levels(d, (eye + D * (t - .35)).reshape(-1, 3))).reshape(h, w); m[depth > 1e8] = d["open"]
    for i, e in enumerate(members): m[who == i + 1] = bright(levels(d, np.array([[e["spot"]["x"], np.floor(e["y"] + .0005) + .5, e["spot"]["z"]]])))[0]
    return Image.fromarray(np.clip(im * m[..., None] * 1.12, 0, 255).astype(np.uint8))
W, H = 530, 320
def scene(job):
    out, name, when, title = job; d = load(out, "museum", name, when); d["ops"] += d["lamps"]; e = next(e for e in d["rooms"] if e["title"] == title); im, depth, cam = V.room(d, e, W, H); who = V.fill(im, depth, cam, e); return shade(im, depth, cam, d, who, e["members"])
def free(job):
    """any view without animals: key, eye, look, box"""
    out, name, when, key, eye, look, lo, hi, fov = job; d = load(out, key, name, when); g, names = halves(d["ops"] + d["lamps"], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    P = [(0, 0, 0, 0)] + [(*V.color(n), .1 if n.endswith("glass") else 0 if n.startswith("light_block") or n in ("barrier", "wall_sign") else .7 if n == "water" else 1) for n in names[1:]]; q = lambda v: (np.array(v) - lo) * 2
    im = np.asarray(shoot(g, P, q(eye), q(look), W, H, fov, sun=(.25, .9, .2), haze=2000, ambient=.66, direct=.42), float).copy(); cam = V.camera(np.array(eye, float), np.array(look, float), fov); c, f, r, u, k = cam
    px, py = np.meshgrid((np.arange(W) + .5) / W * 2 - 1, 1 - (np.arange(H) + .5) / H * 2); D = (f + r * (px * k)[..., None] + u * (py * k * H / W)[..., None]).reshape(-1, 3); D /= np.linalg.norm(D, axis=1)[:, None]; D[abs(D) < 1e-9] = 1e-9
    hit, t, _, _ = march(g, np.tile(q(eye).astype(float), (len(D), 1)), D, 900, np.array([p[3] >= 1 for p in P] + [False] * (256 - len(P)))); return shade(im, np.where(hit, t / 2, 1e9).reshape(H, W), cam, d)
RAMP = [(8, 8, 20), (28, 20, 60), (60, 24, 96), (104, 30, 110), (150, 40, 96), (192, 58, 74), (224, 88, 48), (242, 128, 36), (250, 172, 50), (252, 214, 96), (255, 246, 190)]
def tone(v): v = max(0, min(15, v)) / 15 * 10; i = min(9, int(v)); return tuple(int(a + (b - a) * (v - i)) for a, b in zip(RAMP[i], RAMP[i + 1]))
def plan(d, x0, x1, z0, z1, ys, size, figures=True):
    """from above: the level at the feet of whoever stands there. ys: the height of the feet, from the top down the first open cell on firm ground counts"""
    L, (ax, ay, az) = d["level"], d["at"]; said = []; im = Image.new("RGB", ((x1 - x0 + 1) * size, (z1 - z0 + 1) * size), (64, 68, 80)); s = ImageDraw.Draw(im)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in ys:
                if L[y - ay, z - az, x - ax] < 128 and L[y - 1 - ay, z - az, x - ax] >= 128: a, b = (x - x0) * size, (z - z0) * size; s.rectangle((a, b, a + size - 1, b + size - 1), fill=tone(int(L[y - ay, z - az, x - ax]))); break
    if figures:
        for e in d["rooms"]:
            for m in e["members"]:
                x, z = m["spot"]["x"], m["spot"]["z"]
                if x0 <= x <= x1 and z0 <= z <= z1 and abs(m["y"] - ys[-1]) < 8:
                    v = L[int(np.floor(m["y"] + .0005)) - ay, int(np.floor(z)) - az, int(np.floor(x)) - ax]; v = 0 if v >= 128 else int(v); a, b = (x - x0) * size, (z - z0) * size; s.ellipse((a - 3, b - 3, a + 3, b + 3), fill=(40, 220, 255), outline=(0, 0, 0))
                    if any(abs(a - p) < 26 and abs(b - q) < 15 for p, q in said): continue      # no number on another
                    said.append((a, b)); s.text((a + 5, b), str(v), font=font(15), anchor="lm", fill="white", stroke_width=2, stroke_fill="black")
    return im
if __name__ == "__main__":
    import tempfile
    with tempfile.TemporaryDirectory() as out, ProcessPoolExecutor(3) as pool:
        list(pool.map(work, ("museum", "zoo"), (out, out))); two = ("before", "after")
        titles = ["Megatherium", "Mantis", "Idiot", "Pale Hydra"]; days = ["Megatherium", "Mantis"]; jobs = {(t, n, h): pool.submit(scene, (out, n, h, t)) for h, l in (("night", titles), ("day", days)) for t in l for n in two}
        S = [("the walk of the museum hall", "museum", (0.5, 66.6, 45), (0.5, 67, 90), (-25, 62, 30), (25, 92, 133), 78), ("the stair down to the living animals", "zoo", (-30.5, 60.6, 13.5), (-52, 38, 13.5), (-70, 20, 6), (-18, 74, 20), 78), ("where you arrive", "museum", (0.5, 66.6, -3), (0.5, 72, 30), (-60, 60, -12), (60, 90, 60), 84)]
        for t, key, eye, look, lo, hi, fov in S:
            for h in ("night", "day"):
                if h == "night" or "hall" in t or "stair" in t:
                    for n in two: jobs[t, n, h] = pool.submit(free, (out, n, h, key, eye, look, lo, hi, fov))
        pics = {k: j.result() for k, j in jobs.items()}; M = {n: load(out, "museum", n) for n in two}
        plans = [("MUSEUM HALL", lambda d: plan(d, -24, 24, 29, 132, [65], 7)), ("INSECT HOUSE", lambda d: plan(d, 38, 86, 29, 94, [66, 65], 7)), ("GODS AND MONSTERS, upstairs", lambda d: plan(d, -82, -42, 27, 74, [66, 65], 8)), ("THE GODS' CAVERN, downstairs", lambda d: plan(d, -96, -28, 83, 141, [49, 48, 47], 6))]
        hall, stair = S[0][0], S[1][0]; rows = [("h", "THE LIGHT, BEFORE AND AFTER"), ("t", "Drawn from the plans, not captured. Left before, right after.")]
        for h, head, l in (("day", "BY DAY", [hall, *days, stair]), ("night", "BY NIGHT", [hall, *titles, stair, S[2][0]])):
            rows += [("h", head)]
            for t in l: rows += [("s", t[0].upper() + t[1:] + (": no lamp at all before" if t == stair else "")), ("p", [pics[t, n, h] for n in two])]
        rows += [("h", "LEVEL AT YOUR FEET BY NIGHT, 0 TO 15"), ("t", "Blue dots: animals, with the level each one gets."), ("r", None)]
        for t, f in plans: rows += [("s", t), ("p", [f(M[n]) for n in two])]
    X = 2 * W + 20; tall = {"h": 62, "t": 38, "s": 46, "r": 56}; sheet = Image.new("RGB", (X, sum(tall.get(k) or max(i.height for i in v) + 8 for k, v in rows) + 10), (24, 26, 34)); s = ImageDraw.Draw(sheet); y = 6
    for k, v in rows:
        if k == "p":
            for n, im in enumerate(v): sheet.paste(im, (6 + n * (W + 8) + max(0, (W - im.width) // 2), y))
            y += max(i.height for i in v) + 8; continue
        if k == "r":
            for i in range(16): s.rectangle((20 + i * 64, y + 4, 82 + i * 64, y + 46), fill=tone(i)); s.text((51 + i * 64, y + 25), str(i), font=font(24), anchor="mm", fill="white", stroke_width=3, stroke_fill="black")
        else: s.text((12, y + tall[k] // 2), v, font=font({"h": 40, "t": 24, "s": 28}[k]), anchor="lm", fill={"h": (255, 214, 70), "t": (190, 196, 210), "s": (255, 255, 255)}[k])
        y += tall[k]
    sheet.save(sys.argv[1], optimize=True); print(sheet.size)
