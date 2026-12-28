"""Draws a scan of the test server: every block really is where the game put it. Only the camera and the flat colours are ours.
docker logs redwood-probe 2>&1 | uv run --with pillow --with numpy python draw.py <out.png> [view 0-3] [person]"""
import re, sys
import numpy as np
from PIL import Image, ImageDraw
rows, pal, start = {}, [], 0
for l in sys.stdin:
    m = re.search(r"RWP (.*)", l)
    if not m: continue
    t = m[1].split()
    if t[0] == "loaded": rows, pal = {}, []
    elif t[0] == "c": rows[int(t[1]), int(t[2])] = (int(t[3]), t[4])
    elif t[0] == "palette": pal = t[1:]
N = max(k[0] for k in rows) + 1; H = 150; Y0 = 50; V = np.zeros((N, H, N), int); air = pal.index("air") if "air" in pal else -1
for (x, z), (top, s) in rows.items():
    y = top
    for r in s.split(","):
        i, _, n = r.partition("*"); n = int(n or 1); a = y - n + 1
        if int(i) != air: V[x, max(0, a - Y0):max(0, y + 1 - Y0), z] = int(i) + 1
        y -= n
v = int(sys.argv[2]) if len(sys.argv) > 2 else 0; V = np.rot90(V, v, (0, 2)).copy()
COL = dict(mangrove_wood="7a4a38", mangrove_log="8a5440", dark_oak_wood="2c1f18", spruce_leaves="3f6236", oak_leaves="6b8f3f", oak_log="75603a", spruce_log="4c3822", grass_block="5f7f3a", podzol="6a4a2a", dirt="79553a", coarse_dirt="6b4d36", stone="7d7d7d", water="3f6f8a", mud="3d3a40", moss_block="5a7030", moss_carpet="5a7030", packed_mud="8f6b52", fern="55803a", large_fern="4c7534", short_grass="66893f", tall_grass="66893f", sand="d8cc9a", gravel="837f7c", black_concrete_powder="1c1c20", snow_layer="f0f4f4", bee_nest="d09a3a", clay="9ea4b0", mossy_cobblestone="6a7a5a", sweet_berry_bush="4c6a3a")
PLANT = {"fern", "large_fern", "short_grass", "tall_grass", "sweet_berry_bush", "brown_mushroom", "red_mushroom", "deadbush"}
solid = V > 0; plant = np.isin(V, [i + 1 for i, p in enumerate(pal) if p in PLANT]); full = solid & ~plant
up = np.zeros_like(full); up[:, :-1] = full[:, 1:]; ex = np.zeros_like(full); ex[:-1] = full[1:]; ez = np.zeros_like(full); ez[:, :, :-1] = full[:, :, 1:]
V[:, :12] = 0; see = solid & ~(up & ex & ez); T = 12; h = T // 2; g = np.random.default_rng(1); W = N * T * 2 // 2 + 40
solid[:, :12] = False; full[:, :12] = False; see &= solid; ys = np.where(solid.any((0, 2)))[0]; hi = ys.max(); im = Image.new("RGB", (N * T + 40, N * h + (hi + 2) * h + 60 - 0), (182, 200, 204)); d = ImageDraw.Draw(im); ox, oy = N * h + 20, (hi + 2) * h + 20
P = np.argwhere(see); lo = np.min([solid[x].argmax(0).min() for x in range(N)]); P = P[np.argsort(P.sum(1), kind="stable")]; far = 2 * N
sh = lambda c, k, f: tuple(int((a * k) * (1 - f) + b * f) for a, b in zip(c, (180, 198, 196)))
P4 = lambda p, fill: d.polygon(p, fill=fill, outline=fill)
for x, y, z in P:
    n = pal[V[x, y, z] - 1]; c = COL.get(n, "888070"); c = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)); j = g.uniform(.9, 1.1); f = .34 * (1 - (x + z) / far); X, Y = ox + (x - z) * h, oy + (x + z) * h // 2 - y * h
    if n in PLANT: [d.line((X + k, Y + 3, X + k + s, Y - h + 1), fill=sh(c, j, f), width=1) for k, s in ((-2, -2), (0, 0), (2, 2))]; continue
    if not up[x, y, z]: P4([(X, Y - h), (X + h, Y - h // 2), (X, Y), (X - h, Y - h // 2)], fill=sh(c, 1.12 * j, f))
    if not ez[x, y, z]: P4([(X - h, Y - h // 2), (X, Y), (X, Y + h), (X - h, Y + h // 2)], fill=sh(c, .82 * j, f))
    if not ex[x, y, z]: P4([(X + h, Y - h // 2), (X, Y), (X, Y + h), (X + h, Y + h // 2)], fill=sh(c, .64 * j, f))
im.save(sys.argv[1], optimize=True)
cnt = {p: int((V == i + 1).sum()) for i, p in enumerate(pal)}; tr = V[:, :, :]; print("size", im.size, "| red wood", cnt.get("mangrove_wood", 0), "leaves", cnt.get("spruce_leaves", 0), "vanilla spruce", cnt.get("spruce_log", 0), "| top of the wood y", int(hi + Y0), "ground y", int(np.median([rows[k][0] for k in rows])))
