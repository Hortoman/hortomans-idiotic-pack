#!/usr/bin/env python3
"""Babel's ruined town, built by the game's own script on made-up hills, seen with the tower.   python3 tools/town_view.py OUTDIR [view ...]"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BP = os.path.join(HERE, "..", "QoL_BP"); sys.path[:0] = [HERE, BP]
from voxel_view import shoot
import babel_tower as T
SIM = r'''
const T = await import("./scripts/babel_town.js"), fs = await import("node:fs"); const s = { x: +process.env.TX, z: +process.env.TZ }, R = 240, W = 480, wrote = new Map();
const h = (x, z) => Math.round(66 + 7 * Math.sin((x - s.x) / 47 + 1) * Math.cos((z - s.z) / 39) + 5 * T.noise(x, z, 23, 77) - 2.5), key = (x, y, z) => ((x - s.x + R) * W + z - s.z + R) * 128 + y - 20, ground = [];
for (let x = -R; x < R; x++) for (let z = -R; z < R; z++) { const r = Math.max(Math.abs(x + .5), Math.abs(z + .5)) - 96, n = h(x + s.x, z + s.z); ground.push(r > 0 && r <= 15 ? Math.max(63 - r | 0, Math.min(63 + r | 0, n)) : n); }
const nat = (x, z) => ground[(x - s.x + R) * W + z - s.z + R], id = (x, y, z) => wrote.get(key(x, y, z)) ?? (y < nat(x, z) ? "dirt" : y === nat(x, z) ? "grass_block" : "air");
const SKIP = /(leaves|_log|_wood|_stem|short_grass|bush|:air|^air|deadbush)/, look = (x, z) => { let y = nat(x, z) + 14; while (id(x, y, z) === "air") y--; const roof = y; while (SKIP.test(id(x, y, z))) y--; return { y, id: "minecraft:" + id(x, y, z).split(" ")[0], roof, over: "minecraft:" + id(x, y + 1, z).split(" ")[0] }; };
const plan = T.townPlan(s); let cmds = 0, most = 0, none = 0; const order = plan.list.map((q) => q).sort((a, b) => T.noise(a.x1, a.z1, 5, 1) - T.noise(b.x1, b.z1, 5, 1));
for (const q of order) { const out = T.townElement(s, plan, q, look); if (!out.length) none++; cmds += out.length; most = Math.max(most, out.length); for (const c of out) { const m = c.match(/^fill (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (.+)$/); if (m) { for (let x = +m[1]; x <= +m[4]; x++) for (let y = +m[2]; y <= +m[5]; y++) for (let z = +m[3]; z <= +m[6]; z++) wrote.set(key(x, y, z), m[7]); } else { const [, x, y, z, b] = c.match(/^setblock (-?\d+) (-?\d+) (-?\d+) (.+)$/); wrote.set(key(+x, +y, +z), b); } } }
const names = [], out = []; for (const [k, v] of wrote) { let i = names.indexOf(v); if (i < 0) i = names.push(v) - 1; out.push(k, i); }
fs.writeFileSync(process.env.TOWN_OUT, JSON.stringify({ ground, names, out })); console.log("elements", plan.list.length, "refused", none, "commands", cmds, "most for one", most);
'''
def town(x=1008, z=-512):
    probe = os.path.join(BP, "tests", "zz_town.mjs"); res = "/tmp/town.json"; open(probe, "w").write(SIM)
    try: print(subprocess.run(["sh", "tests/run_tests.sh", "zz_town.mjs"], cwd=BP, capture_output=True, text=True, check=True, env={**os.environ, "TOWN_OUT": res, "TX": str(x), "TZ": str(z)}).stdout.strip())
    finally: os.remove(probe)
    return json.load(open(res))
MORE = {"clay": (160, 166, 179), "furnace": (110, 110, 110), "crafting_table": (130, 95, 60), "loom": (150, 125, 90), "spruce_planks": (114, 84, 48), "brown_carpet": (114, 71, 40), "mud_brick_slab": (137, 103, 79), "grass_path": (148, 121, 65), "dirt": (134, 96, 67), "stripped_spruce_log": (115, 90, 52), "campfire": (90, 70, 50), "mud": (60, 57, 60), "jungle_wood": (85, 67, 25), "mud_brick_stairs": (137, 103, 79)}
def scene():
    d = town(); W = 480; g = np.load(os.environ["BABEL"]) if os.environ.get("BABEL") else T.master(); ids = {b["name"][10:]: k for k, b in reversed(T.BL.items())}; pal = [(0, 0, 0, 0)] + [(*T.RGB[k], 0 if k == "air" else {"water": .75, "fall": .6, "web": .3}.get(k, 1)) for k in T.KEYS]; v = np.zeros((W, 384, W), np.uint8)
    top = np.array(d["ground"]).reshape(W, W) + 64; pal.append((125, 125, 125, 1)); rock = len(pal) - 1; look = []
    for n in d["names"]:
        n = n.split(" ")[0]; k = ids.get(n)
        if n == "air": look.append(0)
        elif k and n not in MORE: look.append(T.ID[k])
        else: pal.append((*MORE.get(n, (255, 0, 255)), .5 if n in ("short_grass",) else 1)); look.append(len(pal) - 1); (n in MORE) or print("no colour for", n)
    for y in range(80, 100): v[:, y] = rock
    for y in range(100, 160): v[:, y][top > y] = len(pal); v[:, y][top == y] = T.ID["grass"]
    pal.append(MORE["dirt"] + (1,)); own = g.transpose(0, 2, 1); part = v[144:336, :, 144:336]; part[own > 0] = own[own > 0]; part[own == T.AIR] = 0
    o = np.array(d["out"]).reshape(-1, 2); k = o[:, 0]; v[k // 128 // W, k % 128 + 84, k // 128 % W] = np.array(look, np.uint8)[o[:, 1]]
    return v, pal
VIEWS = {"town_air": ((205, 235, -215), (60, 120, -90)), "town_far": ((230, 160, 205), (0, 210, 0)), "town_way": ((9, 142, -188), (0, 133, -100)), "town_lane": ((118, 143, 60), (104, 130, 10)), "town_roofs": ((-150, 156, -120), (-112, 128, -70)), "town_map": ((0.5, 383, 1), (0, 120, 0))}
if __name__ == "__main__":
    out = sys.argv[1]; v, pal = scene()
    for name, (e, l) in VIEWS.items():
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        if name == "town_map":
            from PIL import Image
            w = v[:, 84:175].copy(); solid = np.array([p[3] > 0 for p in pal])[w]; t = 90 - np.argmax(solid[:, ::-1], 1); ix = np.arange(480); c = np.array([p[:3] for p in pal])[w[ix[:, None], t, ix[None]]] * (0.55 + 0.45 * np.clip((t - 20) / 45, 0, 1.2))[..., None]
            Image.fromarray(np.clip(c, 0, 255).astype(np.uint8).transpose(1, 0, 2)).resize((960, 960), Image.NEAREST).save(os.path.join(out, name + ".png"))
        else: shoot(v, pal, (e[0] + 240, e[1], e[2] + 240), (l[0] + 240, l[1], l[2] + 240), 900, 640).save(os.path.join(out, name + ".png"))
        print(name, flush=True)
