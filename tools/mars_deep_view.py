#!/usr/bin/env python3
"""Lava tubes, the green underworld and the hollows of the lowlands, from the blocks the game lays.   python3 tools/mars_deep_view.py OUTDIR [view ...]"""
import json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BP = os.path.join(HERE, "..", "QoL_BP"); sys.path[:0] = [HERE, BP]
from voxel_view import shoot, glow_of
from tomb_view import RGB
RGB.update({"moss_block": (89, 109, 45), "moss_carpet": (89, 109, 45), "azalea_leaves": (90, 114, 44), "azalea_leaves_flowered": (150, 110, 130), "warped_stem": (58, 142, 140), "crimson_stem": (92, 25, 29), "crimson_nylium": (130, 31, 31), "crimson_roots": (150, 20, 40), "verdant_froglight": (190, 240, 180), "short_grass": (110, 140, 60), "fern": (96, 128, 60), "azalea": (110, 135, 60), "flowering_azalea": (150, 120, 130), "water": (48, 88, 150), "clay": (160, 166, 178), "mud": (60, 57, 60), "waterlily": (40, 100, 30), "cave_vines": (90, 120, 40), "cave_vines_head_with_berries": (240, 170, 70), "cave_vines_body_with_berries": (220, 160, 70), "weeping_vines": (140, 10, 10), "spore_blossom": (220, 100, 170), "crimson_fungus": (160, 40, 30), "glass": (190, 220, 225)})
SIM = '''const G = await import("./scripts/marsgeo.js"), T = await import("./scripts/mars_towns.js"), fs = await import("node:fs"), [mx, mz, NX, NZ, NY] = process.env.AT.split(",").map(Number), x0 = Math.floor((G.X0 + mx) / 16) * 16, z0 = Math.floor((G.Z0 + mz) / 16) * 16, ids = ["air"], a = new Uint8Array(NX * NZ * NY);
for (let cx = x0 >> 4; cx < (x0 + NX) >> 4; cx++) for (let cz = z0 >> 4; cz < (z0 + NZ) >> 4; cz++) for (const [x1, y1, z1, x2, y2, z2, t] of G.chunkBoxes(cx, cz, (p, q) => T.boxesFor(p, q)).boxes) { const b = t.split(" ")[0]; let n = ids.indexOf(b); if (n < 0) n = ids.push(b) - 1; for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) for (let y = y1; y <= Math.min(NY - 1, y2); y++) a[((x - x0) * NZ + z - z0) * NY + y] = n; }
fs.writeFileSync(process.env.OUT, a); fs.writeFileSync(process.env.OUT + ".json", JSON.stringify({ ids, at: [x0 - G.X0, z0 - G.Z0] }));'''
def ask(sim, env):
    p = os.path.join(BP, "tests", f"zz_view{os.getpid()}.mjs"); open(p, "w").write(sim)
    try:
        r = subprocess.run(["sh", "tests/run_tests.sh", os.path.basename(p)], cwd=BP, check=True, capture_output=True, text=True, env={**os.environ, **env}); return r.stdout
    except subprocess.CalledProcessError as e: raise SystemExit(e.stdout[-600:] + e.stderr[-900:])
    finally: os.remove(p)
def world(mx, mz, nx, nz, ny=176):
    out = os.path.join(tempfile.mkdtemp(), "w"); ask(SIM, {"AT": f"{mx},{mz},{nx},{nz},{ny}", "OUT": out}); i = json.load(open(out + ".json")); return np.fromfile(out, np.uint8).reshape(nx, nz, ny).transpose(0, 2, 1), i["ids"], i["at"]
PLACES = '''const G = await import("./scripts/marsgeo.js"); let b = [1e9], hole = [0], wide = [0];
for (let a = 0; a < 32; a++) for (let c = 0; c < 16; c++) { const q = G.tubeAt(a, c); if (!q || q.light < 0) continue; const X = a * 256, Z = c * 256, d = Math.hypot(X + q.pts[0][0] - G.LANDING.mx, Z + q.pts[0][2] - G.LANDING.mz); if (d < b[0]) b = [d, q.pts.map((p) => [X + p[0], p[1], Z + p[2], p[3]]), q.light]; }
for (let x = 40; x < 8100; x += 40) for (let z = 500; z < 3900; z += 40) { let n = 0, w = 0; for (let i = -40; i <= 40; i += 10) for (let k = -40; k <= 40; k += 10) { const c = G.deep.at(x + i, z + k); if (c) { if (c.open) n++; w += c.room * (c.lake ? 1.25 : 1) * (c.open ? 0 : 1); } } if (n > hole[0] && n < 40) hole = [n, x, z]; if (w > wide[0]) wide = [w, x, z]; }
console.log(JSON.stringify({ tube: b, hole, wide }));'''
def shot(g, ids, e, l, out, dark, **kw):
    pal = [(*RGB.get(k, RGB.get(k.replace("qol:", "").split("_terracotta")[0] + "_terracotta", (150, 100, 70))), 0 if k in ("air", "short_grass", "fern", "crimson_roots") and i == 0 else .45 if k in ("short_grass", "fern", "crimson_roots", "cave_vines", "weeping_vines", "water") else 1) for i, k in enumerate(ids)]
    lamps = {i: c for k, c in (("verdant_froglight", (.5, .9, .45)), ("shroomlight", (1, .5, .2)), ("cave_vines_head_with_berries", (.5, .32, .1)), ("cave_vines_body_with_berries", (.4, .26, .08))) for i, n in enumerate(ids) if n == k}
    shoot(g, pal, [v + .5 for v in e], [v + .5 for v in l], 1100, 720, 82, **({**dict(ambient=.36, direct=.75, sun=(.35, .85, -.3), sky=np.array((30, 40, 34), np.float32), haze=210, glow=glow_of(g, lamps, 4, 8, .75) if lamps else None), **kw} if dark else dict(sun=(.5, .7, -.4), sky=np.array((224, 165, 115), np.float32), haze=420, **kw))).save(out)
def free(g, x, y, z, up=2):
    x, y, z = int(np.clip(x, 1, g.shape[0] - 2)), int(y), int(np.clip(z, 1, g.shape[2] - 2))
    while y < g.shape[1] - 4 and g[x, y:y + up, z].any(): y += 1
    return x, y, z
if __name__ == "__main__":
    out, want = sys.argv[1], sys.argv[2:]; P = json.loads(ask(PLACES, {}).strip().splitlines()[-1]); _, pts, light = P["tube"]; print("tube from", [round(v) for v in pts[0]], "to", [round(v) for v in pts[-1]], "hole", P["hole"], "wide", P["wide"]); f = lambda n: not want or n in want
    xs, zs = [p[0] for p in pts], [p[2] for p in pts]; g, ids, (ax, az) = world(min(xs) - 60, min(zs) - 60, int((max(xs) - min(xs) + 150) // 16 * 16), int((max(zs) - min(zs) + 150) // 16 * 16)); at = lambda i, d=0: (pts[i][0] - ax, pts[i][1] + d, pts[i][2] - az)
    a, b = np.array(at(0)), np.array(at(14)); back = a - (b - a) / np.linalg.norm(b - a) * 22
    if f("mouth"): shot(g, ids, free(g, back[0], back[1] + 12, back[2]), at(16, 2), f"{out}/deep_mouth.png", False)
    k = light - 16
    if f("tube"): shot(g, ids, free(g, *at(k, 4)), at(light + 6, 6), f"{out}/deep_tube.png", True, ambient=.45)
    if f("end"):
        n = next(i for i in range(len(pts) - 1, 0, -1) if g[int(at(i)[0]), int(pts[i][1]) + 9:int(pts[i][1]) + 11, int(at(i)[2])].any() or i < 40); shot(g, ids, free(g, *at(n, 3)), at(min(n + 24, len(pts) - 1), 3), f"{out}/deep_end.png", True)
    _, x, z = P["wide"]; g, ids, (ax, az) = world(x - 110, z - 110, 224, 224, 112)
    if f("deep"):
        ok = (g[:, 1:-2] == 0) & (g[:, 2:-1] == 0) & (g[:, :-3] != 0); best = (0,)
        for px, py, pz in np.argwhere(ok[40:180:9, 24:52, 20:90:9])[::3]:
            px, py, pz = px * 9 + 40, py + 24 + 6, pz * 9 + 20
            if g[px, py, pz]: continue
            n = 0
            for t in np.linspace(-.6, .6, 9):
                q = 0
                while q < 120:
                    u, v = int(px + q * np.sin(t)), int(pz + q * np.cos(t))
                    if not (0 <= u < 224 and 0 <= v < 224) or g[u, py, v]: break
                    q += 1
                n += min(q, 90)
            if n > best[0]: best = (n, px, py, pz)
        _, px, py, pz = best; shot(g, ids, (px, py, pz), (px, py - 3, pz + 40), f"{out}/deep_deep.png", True); print("deep view", best)
    _, x, z = P["hole"]; g, ids, (ax, az) = world(x - 110, z - 110, 224, 224, 112)
    if f("hollow"): shot(g, ids, free(g, x - ax - 62, 78, z - az - 66), (x - ax, 40, z - az), f"{out}/deep_hollow.png", False)
    if f("inside"): shot(g, ids, free(g, x - ax, 28, z - az, 5), (x - ax + 30, 36, z - az + 40), f"{out}/deep_inside.png", True, ambient=.5, sky=np.array((200, 150, 105), np.float32), haze=300)
