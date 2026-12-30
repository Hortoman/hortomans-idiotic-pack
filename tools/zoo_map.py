#!/usr/bin/env python3
"""Draws images/zoo_map.png: the zoo from above, read from the same fill list the game builds (zoo_land.js), so it is the plan, not a screenshot.
Glass roofs and the upper dome are cut away. Run after any change to the zoo."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from zoo_common import dump, color
d = dump()
p, ops, F = d["p"], d["ops"], 64
UP = F + 10

def font(n, bold=True):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf", n)
def plan_of(x0, x1, z0, z1, cut, bottom, S, base, inside=lambda x, z: True):
    """The blocks seen from above, everything higher than `cut` taken off where inside(x, z)."""
    top = {}
    for a, b, c, e, f, g, t in ops:
        name = t.split(" ")[0]
        if name.startswith("light_block"): name = "air"
        for x in range(max(a, x0), min(e, x1) + 1):
            for z in range(max(c, z0), min(g, z1) + 1):
                hi = cut if inside(x, z) else 999
                y = min(f, hi)
                if y < bottom or b > hi: continue
                col = top.setdefault((x, z), {})
                for yy in range(max(b, bottom), y + 1):
                    if name == "air": col.pop(yy, None)
                    else: col[yy] = name
    img = Image.new("RGB", (x1 - x0 + 1, z1 - z0 + 1), base)
    for (x, z), col in top.items():
        if col:
            y = max(col); k = max(0.6, 1 + min(y - F, 16) * 0.018 - (0.25 if y < cut - 9 and cut == UP + 2 and inside(x, z) else 0))
            img.putpixel((x - x0, z - z0), tuple(min(255, int(v * k)) for v in color(col[y])))
    return img.resize((img.width * S, img.height * S), Image.NEAREST)

ends = p["ends"]
def under(x, z):  # the museum and the performance hall: cut the roof off
    if 97 <= x <= 123 and 85 <= z <= 121: return True
    if max(abs(x), abs(z)) <= 21: return True
    return (abs(z) <= 21 and 14 <= abs(x) <= ends["east" if x > 0 else "west"] + 2) or (abs(x) <= 21 and 14 <= abs(z) <= ends["south" if z > 0 else "north"] + 2)

X = max(224, ends["east"] + 24, ends["west"] + 24); Z = max(224, ends["north"] + 24, ends["south"] + 24)
up = [e for e in p["exhibits"] if e["wing"] != "basement"]; down = [e for e in p["exhibits"] if e["wing"] == "basement"]
order = sorted(up, key=lambda e: (["east", "north", "south", "west"].index(e["wing"]), e["floor"], e["u0"], e["side"])) + down
num = {e["title"]: i + 1 for i, e in enumerate(order)}
def numbers(img, floor, x0, z0, S, size):
    dr = ImageDraw.Draw(img)
    for e in up:
        if e["floor"] == floor:
            dr.text((((e["x0"] + e["x1"]) / 2 - x0) * S, ((e["z0"] + e["z1"]) / 2 - z0) * S), str(num[e["title"]]), font=font(size), anchor="mm", fill="white", stroke_width=3, stroke_fill="black")

S = 4
ground = plan_of(-X, X, -Z, Z, F + 7, F, S, (44, 66, 40), under)
numbers(ground, 0, -X, -Z, S, 20)
dr = ImageDraw.Draw(ground)
for x, z, t in [(0, -9, "HUB"), (78, 72, "race track"), (78, 56, "arena"), (81, -54, "residence"), (83, -102, "cliffs and falls"), (88, -160, "mountain, road tunnel below"), (-84, -76, "woods and trail"), (-84, 80, "lake"), (66, 108, "platforms"), (110, 110, "hall"), (140, 20, "road"), (0, -170, "avenue"), (0, 170, "avenue"), (180, 0, "avenue"), (-180, 0, "avenue")] + [(g["x"], g["z"], "gate") for g in d["gates"]] + [((q["x0"] + q["x1"]) / 2, (q["z0"] + q["z1"]) / 2, f"plot {q['n']}\n{q.get('use') or 'free'}") for q in d["plots"]]:
    dr.multiline_text(((x + X) * S, (z + Z) * S), t, font=font(22), anchor="mm", align="center", fill="white", stroke_width=3, stroke_fill="black")
# what lies below, as dashed outlines
def dashed(pts, col, wide=4, step=14):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        n = max(1, int(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5 // step))
        for i in range(0, n, 2): dr.line([(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n), (x1 + (x2 - x1) * (i + 1) / n, y1 + (y2 - y1) * (i + 1) / n)], fill=col, width=wide)
q = lambda *p: [((x + X) * S, (z + Z) * S) for x, z in p]
dashed(q((-100, -40), (98, -40), (98, 66), (-100, 66), (-100, -40)), (255, 150, 60)); dashed(q((-141, -60), (-115, -60), (-115, 60), (-141, 60), (-141, -60)), (90, 240, 230)); dashed(q((-128, 60), (-126, 67), (-107, 70)), (90, 240, 230)); dashed(q((-128, -60), (-128, -84)), (90, 240, 230))
for x, z, t, c in [(-1, 47, "below: safari", (255, 190, 120)), (-128, 24, "below:\nsewer", (170, 250, 245))]: dr.multiline_text(((x + X) * S, (z + Z) * S), t, font=font(20), anchor="mm", align="center", fill=c, stroke_width=3, stroke_fill="black")
# the four endless lands round the island (made in game, so only their place and kind are shown)
M = 90
sheet_w = ground.width + 2 * M
big = Image.new("RGB", (sheet_w, ground.height + 2 * M))
b = ImageDraw.Draw(big); cx, cz = M + X * S, M + Z * S
for box, col, text, at, anchor in [((0, 0, cx, cz), (58, 104, 52), "NORTH-WEST: OVERWORLD", (M, M // 2), "lm"), ((cx, 0, big.width, cz), (168, 82, 44), "NORTH-EAST: MARS", (big.width - M, M // 2), "rm"),
        ((0, cz, cx, big.height), (110, 40, 40), "SOUTH-WEST: NETHER", (M, big.height - M // 2), "lm"), ((cx, cz, big.width, big.height), (176, 172, 122), "SOUTH-EAST: THE END", (big.width - M, big.height - M // 2), "rm")]:
    b.rectangle(box, fill=col); b.text(at, text, font=font(36), anchor=anchor, fill="white", stroke_width=3, stroke_fill="black")
big.paste(ground, (M, M))

# upstairs, closer
R = max(ends.values()) + 4
upper = plan_of(-R, R, -R, R, UP + 2, F, 8, (44, 66, 40), under)
numbers(upper, 1, -R, -R, 8, 30)
# the basement
low = plan_of(-36, max([36] + [e["x1"] + 3 for e in down]), -8, 32, F - 6, F - 12, 7, (24, 26, 34))
cd = ImageDraw.Draw(low)
for e in down:
    cd.text((((e["x0"] + e["x1"]) / 2 + 36) * 7, ((e["z0"] + e["z1"]) / 2 + 8) * 7), str(num[e["title"]]), font=font(24), anchor="mm", fill="white", stroke_width=3, stroke_fill="black")

# the safari, level 0, its roof off
wild = plan_of(-99, 97, -40, 66, 29, 23, 7, (24, 26, 34))
wd = ImageDraw.Draw(wild)
for r in p["safari"]:
    wd.text((((r["x0"] + r["x1"]) / 2 + 99) * 7, ((r["z0"] + r["z1"]) / 2 + 40) * 7), f"{r['n'] + 1}  {r['title'].replace(chr(10), ' ') if r['members'] else 'empty'}", font=font(30), anchor="mm", fill="white", stroke_width=3, stroke_fill="black")

W = big.width
cols, per = 4, (len(order) + 3) // 4
list_h = per * 36 + 60
height = 80 + big.height + 80 + upper.height + list_h + 80 + low.height + 80 + wild.height + 30
sheet = Image.new("RGB", (W, height), (24, 26, 34)); s = ImageDraw.Draw(sheet)
y = 0
def title(t):
    global y
    s.text((20, y + 40), t, font=font(40), anchor="lm", fill="white"); y += 80
title("Hortomans zoo: ground floor (from the build plan, north is up)"); sheet.paste(big, (0, y)); y += big.height
title("Museum, upper floor (walkways, bridges, gallery round the hub)"); sheet.paste(upper, ((W - upper.width) // 2, y)); y += upper.height
title("Exhibits")
for i, e in enumerate(order):
    s.text((30 + (i // per) * (W // cols), y + (i % per) * 36), f"{num[e['title']]}  {e['title']}", font=font(28, False), fill="white")
y += list_h
title("Basement, under the hub"); sheet.paste(low, (30, y)); y += low.height
title("Safari, deep under the basement (8 rooms, the next 8 go a level lower)"); sheet.paste(wild, ((W - wild.width) // 2, y))
sheet.save(os.path.join(ROOT, "images", "zoo_map.png"), optimize=True)
print(sheet.size, len(up), "exhibits up,", len(down), "below")
