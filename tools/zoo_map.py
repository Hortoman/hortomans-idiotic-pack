#!/usr/bin/env python3
"""Draws images/zoo_map.png: the whole zoo dimension, its lands, the island, every floor and what lies below, read from the same fill list the game builds (zoo_land.js), so it is the plan, not a screenshot.
Glass roofs and the upper dome are cut away. Run after any change to the zoo."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import math, random
from zoo_common import dump, lands, color
d = dump()
p, ops, F = d["p"], d["ops"], 64
UP = F + 10

def font(n, bold=True):
    for f in (f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf", f"/System/Library/Fonts/Supplemental/Verdana{' Bold' if bold else ''}.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, n)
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

ends = p["ends"]; HOUSES = [(37, 75), (-128, -90)]      # insects; gods and monsters
def under(x, z):  # the museum and the performance hall: cut the roof off
    if 97 <= x <= 123 and 85 <= z <= 121: return True
    if any(a <= x <= b and 153 <= z <= 190 for a, b in HOUSES): return True
    if max(abs(x), abs(z)) <= 21: return True
    return (abs(z) <= 21 and 14 <= abs(x) <= ends["east" if x > 0 else "west"] + 2) or (abs(x) <= 21 and 14 <= abs(z) <= ends["south" if z > 0 else "north"] + 2)

X = max(224, ends["east"] + 24, ends["west"] + 24); Z = max(224, ends["north"] + 24, ends["south"] + 24)
up = [e for e in p["exhibits"] if e["wing"] != "basement"]; down = [e for e in p["exhibits"] if e["wing"] == "basement"]
order = sorted(up, key=lambda e: (["east", "north", "south", "west"].index(e["wing"]), e["floor"], e["u0"], e["side"])) + down + p["house"] + p["temple"]
num = {e["title"]: i + 1 for i, e in enumerate(order)}
GOLD = (255, 214, 70)
hue = lambda e: GOLD if e.get("still") else "white"     # a diorama; white would be living animals behind glass
def numbers(img, floor, x0, z0, S, size, among=up):
    dr = ImageDraw.Draw(img)
    for e in among:
        if e.get("level", e["floor"]) == floor:
            dr.text((((e["x0"] + e["x1"]) / 2 - x0) * S, ((e["z0"] + e["z1"]) / 2 - z0) * S), str(num[e["title"]]), font=font(size), anchor="mm", fill=hue(e), stroke_width=3, stroke_fill="black")

S = 4
ground = plan_of(-X, X, -Z, Z, F + 7, F, S, (44, 66, 40), under)
numbers(ground, 0, -X, -Z, S, 20)
dr = ImageDraw.Draw(ground)
for x, z, t in [(0, -9, "HUB"), (82, 80, "race track, stands outside"), (82, 60, "arena"), (81, -54, "residence"), (83, -102, "cliffs and falls"), (88, -160, "mountain, road tunnel below"), (-84, -76, "woods and trail"), (-84, 80, "lake"), (66, 98, "ruins to jump"), (110, 110, "hall"), (140, 20, "road"), (0, -170, "avenue"), (0, 170, "avenue"), (180, 0, "avenue"), (-180, 0, "avenue")] + [(g["x"], g["z"], "gate") for g in d["gates"]] + [((q["x0"] + q["x1"]) / 2, (q["z0"] + q["z1"]) / 2, f"plot {q['n']}\n{q.get('use') or 'free'}") for q in d["plots"]]:
    dr.multiline_text(((x + X) * S, (z + Z) * S), t, font=font(22), anchor="mm", align="center", fill="white", stroke_width=3, stroke_fill="black")
# what lies below, as dashed outlines
def dashed(pts, col, wide=4, step=14):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        n = max(1, int(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5 // step))
        for i in range(0, n, 2): dr.line([(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n), (x1 + (x2 - x1) * (i + 1) / n, y1 + (y2 - y1) * (i + 1) / n)], fill=col, width=wide)
q = lambda *p: [((x + X) * S, (z + Z) * S) for x, z in p]
dashed(q((-100, -40), (98, -40), (98, 66), (-100, 66), (-100, -40)), (255, 150, 60)); dashed(q((-141, -60), (-115, -60), (-115, 60), (-141, 60), (-141, -60)), (90, 240, 230)); dashed(q((-128, 60), (-126, 67), (-107, 70)), (90, 240, 230)); dashed(q((-128, -60), (-128, -84)), (90, 240, 230))
for x, z, t, c in [(-62, -34, "below: safari", (255, 190, 120)), (-128, 24, "below:\nsewer", (170, 250, 245))]: dr.multiline_text(((x + X) * S, (z + Z) * S), t, font=font(20), anchor="mm", align="center", fill=c, stroke_width=3, stroke_fill="black")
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
    cd.text((((e["x0"] + e["x1"]) / 2 + 36) * 7, ((e["z0"] + e["z1"]) / 2 + 8) * 7), str(num[e["title"]]), font=font(24), anchor="mm", fill=hue(e), stroke_width=3, stroke_fill="black")

# the two other houses: the ground floor of each, and below it the cellar and the cavern
def storey(rooms, level, box, cut, bottom): im = plan_of(*box, cut, bottom, 12, (24, 26, 34)); numbers(im, level, box[0], box[2], 12, 30, rooms); return im
def pair(*ims):
    out = Image.new("RGB", (sum(i.width for i in ims) + 40, max(i.height for i in ims)), (24, 26, 34)); x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.width + 40
    return out
bugs = pair(*[storey(p["house"], *v) for v in ((0, (35, 77, 150, 192), F + 7, F), (-1, (35, 77, 150, 192), F - 3, F - 9))])
gods = pair(*[storey(p["temple"], *v) for v in ((0, (-130, -88, 150, 192), F + 6, F), (-1, (-136, -82, 180, 226), F - 4, F - 16))])

# the sewer, turned so that north is left: everything above the banks taken off
SX, SZ = (-150, -104), (-92, 80)
pipe = plan_of(*SX, *SZ, 44, 26, 1, (24, 26, 34)).transpose(Image.TRANSPOSE).resize(((SZ[1] - SZ[0] + 1) * 7, (SX[1] - SX[0] + 1) * 7), Image.NEAREST)
pd = ImageDraw.Draw(pipe)
for x, z, t in [(-114, -78, "sinkhole\nof the river"), (-128, -38, "round hall\nlight shaft"), (-128, 14, "the great tunnel"), (-140, 68, "cave in\nthe lake")]:
    pd.multiline_text(((z - SZ[0]) * 7, (x - SX[0]) * 7), t, font=font(24), anchor="mm", align="center", fill="white", stroke_width=3, stroke_fill="black")

# the safari, level 0, its roof off
wild = plan_of(-99, 97, -40, 66, 29, 23, 9, (24, 26, 34))
wd = ImageDraw.Draw(wild)
for r in p["safari"]:
    names = list(dict.fromkeys(m["name"].replace("New ", "") for m in r["members"])); lines, row = [], ""
    for n in names:
        if row and len(row) + len(n) > 26: lines.append(row + ","); row = n
        else: row = f"{row}, {n}" if row else n
    at = ((r["x0"] + r["x1"] + 1) / 2 + 99) * 9, ((r["z0"] + r["z1"] + 1) / 2 + 40) * 9
    wd.text((at[0], at[1] - 26), f"{r['n'] + 1}  {r['title'].replace(chr(10), ' ') if names else r['title'].split(chr(167))[0].replace(chr(10), ' ').strip() if r.get('key') else 'free'}", font=font(28), anchor="mm", fill="white", stroke_width=3, stroke_fill="black")
    if not names and r.get("key"): wd.text((at[0], at[1] + 12), "scenery kept, no animals yet", font=font(20), anchor="mm", fill=(190, 190, 190), stroke_width=3, stroke_fill="black")
    if names: wd.multiline_text((at[0], at[1] + 2), "\n".join(lines + [row]), font=font(20), anchor="ma", align="center", fill=(255, 226, 170), stroke_width=3, stroke_fill="black")

# ---- the whole dimension: island in the middle, a land in each quarter. Mars and the Nether's shape are what the script makes; the others are copies of his own world
R, ST = 656, 2
far, N = lands(R, ST), 2 * R // ST
world = Image.new("RGB", (N, N)); w = world.load(); H = N // 2; rnd = random.Random(4)
def soft(size, seed):
    g = random.Random(seed); im = Image.new("L", (H // size + 2, H // size + 2)); im.putdata([g.randrange(256) for _ in range(im.width * im.height)]); return im.resize((H, H), Image.BICUBIC).load()
big1, big2, fine = soft(40, 1), soft(14, 2), soft(5, 3)
def lit(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
for j in range(H):
    for i in range(H):
        h, t = far["mars"][j * H + i]; e = far["mars"][j * H + max(0, i - 1)][0]; n = far["mars"][max(0, j - 1) * H + i][0]
        w[H + i, j] = lit(color(t), (0.62 + max(0, min(1, (h + 60) / 130)) * 0.45) * (1 + max(-0.35, min(0.35, (h - e + h - n) * 0.05))))
        h, kind = far["nether"][j * H + i]; e = far["nether"][j * H + max(0, i - 1)][0]
        w[i, H + j] = (222, 96, 24) if h < -33 else lit((60, 50, 56) if kind == 2 else (104, 42, 42) if kind else ((112, 46, 46) if fine[i, j] > 110 else (134, 34, 38)), 0.62 + (h + 33) / 90 * 0.5 + max(-0.2, min(0.2, (h - e) * 0.04)))
        v = big1[i, j] * 0.6 + big2[i, j] * 0.4; w[i, j] = lit((62, 104, 190) if v < 78 else (208, 194, 140) if v < 88 else (88, 138, 62) if v < 150 else (52, 96, 44), 0.86 + fine[i, j] / 900)   # an example only
        dx, dz = i * ST - 256, j * ST - 256; r = math.hypot(dx, dz); v = big2[i, j] / 255 * 0.6 + fine[i, j] / 255 * 0.4
        w[H + i, H + j] = lit((222, 224, 164), 0.8 + v * 0.25) if r < 95 + 55 * v else (16, 12, 24)
S1 = 3; world = world.resize((N * S1, N * S1), Image.NEAREST); wx = lambda x: (x + R) / ST * S1
isle = ground.crop(((X - 224) * S, (Z - 224) * S, (X + 224) * S, (Z + 224) * S)); world.paste(isle.resize((int(448 / ST * S1),) * 2, Image.LANCZOS), (int(wx(-224)),) * 2)
o = ImageDraw.Draw(world)
for k in range(10): a = math.radians(-180 + 36 * k); px, pz = wx(256 + 42 * math.cos(a)), wx(256 + 42 * math.sin(a)); o.ellipse((px - 6, pz - 6, px + 6, pz + 6), fill=(40, 26, 60), outline=(210, 120, 230), width=2)
o.rectangle((wx(-224), wx(-224), wx(224), wx(224)), outline="white", width=3)
def tag(x, z, t, size=26, fill="white"): o.multiline_text((wx(x), wx(z)), t, font=font(size), anchor="mm", align="center", fill=fill, stroke_width=4, stroke_fill="black")
tag(-440, -440, "NORTH-WEST: OVERWORLD", 34); tag(-440, -405, "copied from your own world; this drawing is an example", 20)
tag(440, -440, "NORTH-EAST: MARS", 34); tag(440, -405, "real shape: the rim of the great canyon", 20)
tag(-440, 440, "SOUTH-WEST: NETHER", 34); tag(-440, 475, "roof peeled off, real shape of the cut; lava sea at y -33", 20)
tag(440, 440, "SOUTH-EAST: THE END", 34); tag(440, 475, "copied from your End: main island, pillars, then void", 20)
for tx, tz, t in [(544, -16, "alien town")]: o.rectangle((wx(tx - 14), wx(tz - 14), wx(tx + 14), wx(tz + 14)), outline=(150, 255, 170), width=4); tag(tx, tz - 34, t, 22, (190, 255, 200))
tag(0, -238, "island, 448 x 448", 24); tag(0, 640, "All four lands go on as you walk: made 96 blocks ahead, 256 while you stand still", 24)

# ---- cut open from west to east, seen from the south
CZ, CX, Y0, Y1 = 6, 329, -64, 108
cut = Image.new("RGB", (2 * CX, Y1 - Y0 + 1), (150, 196, 232)); c = cut.load()
for a, b, z0, e, f, z1, t in ops:
    if not z0 <= CZ <= z1: continue
    n = t.split(" ")[0]; col = None if n.startswith("light_block") or n == "air" else color(n)
    for x in range(max(a, -CX), min(e, CX - 1) + 1):
        for y in range(max(b, Y0), min(f, Y1) + 1): c[x + CX, Y1 - y] = col or ((150, 196, 232) if y > F else (30, 28, 36))
for x in range(-CX, CX):
    if -224 <= x < 224: continue
    i = (x + R) // ST; h = far["nether"][(CZ // ST) * H + i][0] if x < 0 else None
    for y in range(Y0, Y1 + 1):
        if x < 0: c[x + CX, Y1 - y] = (56, 56, 60) if y < -60 else (112, 46, 46) if y <= h else (222, 96, 24) if y <= -33 else (150, 196, 232)
        elif y <= F: c[x + CX, Y1 - y] = (16, 12, 24)
cut = cut.resize((cut.width * 3, cut.height * 3), Image.NEAREST); v = ImageDraw.Draw(cut)
for x, y, t in [(-278, 84, "Nether"), (278, 84, "The End, void\n(its island begins\nfarther south)"), (0, 100, "hub"), (-56, 97, "museum, west wing"), (56, 97, "museum, east wing"), (-128, 60, "sewer"), (0, 57, "basement"), (0, 34, "safari, level 1"), (0, -14, "solid rock: three more safari levels fit here"), (-190, -14, "solid"), (190, -14, "solid"), (0, -58, "one bedrock for all lands, y -64"), (-300, 68, "y 64")]:
    v.multiline_text(((x + CX) * 3, (Y1 - y) * 3), t, font=font(20), anchor="mm", align="center", fill="white", stroke_width=3, stroke_fill="black")

W = big.width
cols, per = 4, (len(order) + 3) // 4
list_h = per * 36 + 60
parts = [("The zoo dimension from above (north is up)", world), ("Cut open from west to east", cut), ("The island, ground floor", big), ("Museum, upper floor", upper), ("Rooms: every one a diorama, one per species, in one of the three houses", None),
         ("Basement, under the hub", low), ("Insect house: ground floor, and the cellar", bugs), ("House of gods and monsters: inside the ziggurat, and the cavern under it", gods),
         ("Sewer, west of the safari (north is left)", pipe), ("Safari, deep under the basement: the Outback lives, the rest waits (level 1 of 4)", wild)]
height = sum(80 + (im.height if im else list_h) for _, im in parts) + 30
sheet = Image.new("RGB", (W, height), (24, 26, 34)); s = ImageDraw.Draw(sheet); y = 0
for t, im in parts:
    s.text((20, y + 40), t, font=font(40), anchor="lm", fill="white"); y += 80
    if im: sheet.paste(im, ((W - im.width) // 2, y)); y += im.height; continue
    for i, e in enumerate(order): s.text((30 + (i // per) * (W // cols), y + (i % per) * 36), f"{num[e['title']]}  {e['title'].removeprefix('New ')}", font=font(28, False), fill=hue(e))
    y += list_h
sheet.save(os.path.join(ROOT, "images", "zoo_map.png"), optimize=True)
print(sheet.size, len(up), "exhibits up,", len(down), "below")
