#!/usr/bin/env python3
"""Draws images/zoo_map.png: the zoo from above, read from the same fill list the game builds (zoo_land.js), so it is the plan, not a screenshot.
Glass roofs and the upper dome are cut away. Run after any change to the zoo."""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP = os.path.join(ROOT, "QoL_BP")
DUMP = os.path.join(BP, "tests", "zz_zoo_dump.mjs")
open(DUMP, "w").write('const Z = await import("./scripts/zoo.js"), L = await import("./scripts/zoo_land.js"); const p = Z.plan(); console.log("@@" + JSON.stringify({ p, ops: Z.design(p), land: L.land(p) }));\n')
try:
    out = subprocess.run(["sh", "tests/run_tests.sh", "zz_zoo_dump.mjs"], cwd=BP, capture_output=True, text=True, check=True).stdout
finally:
    os.remove(DUMP)
d = json.loads(next(l for l in out.splitlines() if l.startswith("@@"))[2:])
p, ops, F = d["p"], d["ops"], 64

COLORS = {"grass_block": (96, 152, 62), "moss_block": (78, 122, 48), "podzol": (110, 80, 45), "rooted_dirt": (135, 100, 72), "coarse_dirt": (132, 98, 66), "mud": (64, 58, 62),
  "sand": (219, 205, 150), "red_sand": (188, 102, 40), "gravel": (135, 132, 130), "stone": (128, 128, 128), "tuff": (105, 108, 100), "red_sandstone": (176, 90, 36),
  "water": (56, 110, 210), "glass": (190, 232, 245), "quartz_block": (236, 232, 224), "smooth_quartz": (240, 236, 228), "smooth_stone": (165, 165, 165), "sea_lantern": (200, 235, 225),
  "grass_path": (170, 140, 80), "brown_terracotta": (120, 80, 55), "black_concrete": (20, 20, 20), "white_concrete": (235, 235, 235), "hay_block": (210, 175, 40),
  "oak_planks": (170, 135, 80), "dark_oak_planks": (75, 50, 28), "red_terracotta": (150, 60, 45), "orange_terracotta": (175, 90, 40), "blue_terracotta": (72, 82, 140),
  "smooth_sandstone": (215, 200, 150), "cobblestone": (112, 112, 112), "stone_bricks": (122, 122, 122), "prismarine": (90, 160, 145), "cactus": (45, 120, 40),
  "spruce_planks": (105, 78, 46), "mossy_stone_bricks": (105, 120, 90), "packed_mud": (140, 108, 78), "sandstone": (205, 190, 135), "mud_bricks": (125, 100, 78),
  "deepslate_bricks": (68, 68, 74), "smooth_red_sandstone": (170, 86, 34), "stripped_oak_log": (180, 145, 90), "light_blue_concrete": (80, 165, 215), "lime_concrete": (105, 170, 45),
  "yellow_concrete": (232, 180, 40), "orange_concrete": (220, 105, 20), "green_concrete": (75, 92, 38), "blue_concrete": (48, 52, 140), "gray_concrete": (60, 63, 68),
  "brown_concrete": (96, 60, 34), "hay": (210, 175, 40)}
def color(t):
    t = t.split(" ")[0]
    if t in COLORS: return COLORS[t]
    for key, c in (("leaves", (50, 105, 35)), ("log", (100, 76, 45)), ("_post", (200, 40, 40)), ("sign", (120, 90, 50)), ("button", (90, 90, 90)), ("chest", (160, 110, 40)), ("table", (150, 105, 60))):
        if key in t: return c
    return (150, 140, 130)

def under(x, z):  # inside the hub dome or a museum wing: cut the roof off
    if x * x + z * z <= 23 * 23: return True
    return (abs(z) <= 20 and 14 <= abs(x) <= p["ends"]["east" if x > 0 else "west"] + 18) or (abs(x) <= 20 and 14 <= abs(z) <= p["ends"]["south" if z > 0 else "north"] + 18)

xs = [v for r in d["land"] for v in (r["x0"], r["x1"])]; zs = [v for r in d["land"] for v in (r["z0"], r["z1"])]
for e in p["ends"].items():
    far = e[1] + 26
    if e[0] == "east": xs.append(far)
    if e[0] == "west": xs.append(-far)
x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
x1 = min(x1, max(128, p["ends"]["east"] + 24)); x0 = max(x0, -max(128, p["ends"]["west"] + 24))
S, W, H = 6, x1 - x0 + 1, z1 - z0 + 1
top = {}
for a, b, c, e, f, g, t in ops:
    name = t.split(" ")[0]
    for x in range(max(a, x0), min(e, x1) + 1):
        for z in range(max(c, z0), min(g, z1) + 1):
            cut = F + 3 if under(x, z) else 999
            if b > cut or b < 0: continue
            y = min(f, cut)
            if y < F: continue
            col = top.setdefault((x, z), {})
            for yy in range(max(b, F), y + 1):
                if name == "air": col.pop(yy, None)
                else: col[yy] = name
img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = img.load()
for r in d["land"]:
    for x in range(max(r["x0"], x0), min(r["x1"], x1) + 1):
        for z in range(max(r["z0"], z0), min(r["z1"], z1) + 1): px[x - x0, z - z0] = (44, 66, 40)
for (x, z), col in top.items():
    if col:
        y = max(col); k = 1 + min(y - F, 16) * 0.018
        px[x - x0, z - z0] = tuple(min(255, int(v * k)) for v in color(col[y]))
    else: px[x - x0, z - z0] = (44, 66, 40)
img = img.resize((W * S, H * S), Image.NEAREST)

def font(n, bold=True):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf", n)
dr = ImageDraw.Draw(img)
def tag(x, z, text, n=22):
    dr.text(((x - x0) * S, (z - z0) * S), text, font=font(n), anchor="mm", fill="white", stroke_width=3, stroke_fill="black")
up = [e for e in p["exhibits"] if e["wing"] != "basement"]
down = [e for e in p["exhibits"] if e["wing"] == "basement"]
wings = [("east", "EAST: large"), ("north", "NORTH: medium"), ("south", "SOUTH: medium"), ("west", "WEST: small")]
num = 0; legend = []
for w, label in wings:
    rows = []
    for e in sorted((e for e in up if e["wing"] == w), key=lambda e: (e["u0"], e["side"])):
        num += 1; rows.append(f"{num}  {e['title']}")
        tag((e["x0"] + e["x1"]) / 2, (e["z0"] + e["z1"]) / 2, str(num), 24)
    legend.append((label, rows))
rows = []
for e in down: num += 1; rows.append(f"{num}  {e['title']}")
legend.append(("BASEMENT (under the hub)", rows))
for x, z, t in [(0, -10, "HUB"), (78, 72, "race track"), (78, 56, "arena"), (81, -54, "residence"), (83, -102, "cliffs and falls"), (-78, -88, "forest and trail"),
                (-77, 66, "deep pond"), (66, 108, "platforms")]:
    tag(x, z, t)

# the four endless lands round the island (their ground is copied or generated in game, so only their place and kind are shown)
M = 150
big = Image.new("RGB", (img.width + 2 * M, img.height + 2 * M))
b = ImageDraw.Draw(big); hw, hh = big.width // 2, big.height // 2
cx, cz = M + (0 - x0) * S, M + (0 - z0) * S
for box, col, text, at, anchor in [((0, 0, cx, cz), (58, 104, 52), "NORTH-WEST: OVERWORLD, endless", (M, M // 2), "lm"),
        ((cx, 0, big.width, cz), (168, 82, 44), "NORTH-EAST: MARS, endless", (big.width - M, M // 2), "rm"),
        ((0, cz, cx, big.height), (110, 40, 40), "SOUTH-WEST: NETHER, endless", (M, big.height - M // 2), "lm"),
        ((cx, cz, big.width, big.height), (176, 172, 122), "SOUTH-EAST: THE END, endless", (big.width - M, big.height - M // 2), "rm")]:
    b.rectangle(box, fill=col); b.text(at, text, font=font(36), anchor=anchor, fill="white", stroke_width=3, stroke_fill="black")
big.paste(img, (M, M), img); img = big

# the basement's own plan, one level down
low = {}
for a, bb, c, e, f, g, t in ops:
    if f < F - 12 or bb > F - 6: continue
    name = t.split(" ")[0]
    for x in range(max(a, -36), min(e, 36) + 1):
        for z in range(max(c, -8), min(g, 32) + 1):
            col = low.setdefault((x, z), {})
            for yy in range(max(bb, F - 12), min(f, F - 6) + 1):
                if name == "air": col.pop(yy, None)
                else: col[yy] = name
cell = Image.new("RGB", (73, 41), (24, 26, 34))
for (x, z), col in low.items():
    if col: cell.putpixel((x + 36, z + 8), color(col[max(col)]))
cell = cell.resize((73 * 7, 41 * 7), Image.NEAREST)
cd = ImageDraw.Draw(cell)
for n, e in enumerate(down, len(up) + 1):
    cd.text((((e["x0"] + e["x1"]) / 2 + 36) * 7, ((e["z0"] + e["z1"]) / 2 + 8) * 7), str(n), font=font(24), anchor="mm", fill="white", stroke_width=3, stroke_fill="black")

# the legend
PW = 520
sheet = Image.new("RGB", (img.width + PW, max(img.height + 80, 2200)), (24, 26, 34)); s = ImageDraw.Draw(sheet)
s.text((20, 40), "Hortomans zoo, from the build plan (north is up, roofs cut away)", font=font(34), anchor="lm", fill="white")
sheet.paste(img, (0, 80))
y = 100; left = img.width + 20
for label, rows in legend:
    s.text((left, y), label, font=font(24), fill=(255, 210, 90)); y += 34
    for r in rows: s.text((left, y), r, font=font(20, False), fill="white"); y += 26
    y += 12
s.text((left, y + 8), "Basement floor plan", font=font(24), fill=(255, 210, 90))
sheet.paste(cell, (left - 5, y + 44)); y += 44 + cell.height + 20
sheet = sheet.crop((0, 0, sheet.width, max(img.height + 80, y)))
sheet.save(os.path.join(ROOT, "images", "zoo_map.png"), optimize=True)
print(sheet.size, len(up), "exhibits up,", len(down), "below")
