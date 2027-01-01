#!/usr/bin/env python3
"""Draws images/zoo_tests_island.png: the zoo's Tests island from above, hall and Pantheon, read from the blocks the game lays (zoo_isles.js) and the places of the figures (pantheon.js): the plan, not a screenshot. Run after a change to either, or to the roster's bodies.
python3 tools/isle_map.py [OUT.png]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools"))
from zoo_common import dump, color
F, S = 64, 14
def font(n):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Verdana Bold.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, n)
def draw(d):
    i = next(i for i in d["isles"] if i["key"] == "tests"); [l] = i["land"]; X, Z = l["x0"], l["z0"]; w, h = l["x1"] - X + 1, l["z1"] - Z + 1; top = {}
    for a, b, c, e, f, g, t in i["ops"]:
        name = t.split(" ")[0]
        if b > F + 3 or name == "barrier" or "sign" in name or "button" in name: continue      # the hall without its roof
        for x in range(a, e + 1):
            for z in range(c, g + 1):
                if name == "air" or name.startswith("light_block"): top[x, z] = {y: n for y, n in top.get((x, z), {}).items() if not b <= y <= f}
                else: top.setdefault((x, z), {}).update({y: name for y in range(b, min(f, F + 3) + 1)})
    im = Image.new("RGB", (w, h), (24, 26, 34))
    for (x, z), col in top.items():
        if col: y = max(col); k = 1 + (y - F) * .03 - .05 * ((x + z) % 2); im.putpixel((x - X, z - Z), tuple(min(255, int(v * k)) for v in color(col[y])))
    im = im.resize((w * S, h * S), Image.NEAREST); dr = ImageDraw.Draw(im); q = lambda x, z: ((x - X) * S, (z - Z) * S); P = d["pantheon"]
    for s in P["spots"]:
        b = s["body"]; c = {"museum": (236, 170, 40), "archive": (130, 110, 150)}.get(b["show"], (70, 130, 190)); dr.rectangle([*q(s["x0"], s["z0"]), *q(s["x1"], s["z1"])], fill=c, outline=(20, 20, 24), width=2)
        up = s["yaw"] == 0; mx, mz = (s["x0"] + s["x1"]) / 2, s["z1"] if up else s["z0"]; x, z = q(mx, mz); t = 7; dr.polygon([(x - t, z), (x + t, z), (x, z + (t + 3) * (1 if up else -1))], fill=(255, 255, 255))      # the nose
    say = lambda x, z, t, n, c="white", a="mm": dr.multiline_text(q(x, z), t, font=font(n), anchor=a, align="center", fill=c, stroke_width=5, stroke_fill="black")
    seen = {}
    for k in P["kinds"]:
        t, at = k["title"], k["sign"]["z"] - (k["face"] == 2) * 4
        if t.startswith("§l") or (t, at) in seen: continue
        n = seen[t, at] = sum(1 for _, z in seen if z == at); say(k["sign"]["x"] + .5, at + 1.5 + n % 2 * 2, t, 27, (255, 226, 120), "rm")      # neighbours on two lines, so that no name runs into the next
    for p in i["places"]: say((p["x0"] + p["x1"]) / 2, p["z0"] + 3 if "Pantheon" not in p["title"] else p["z1"] - 1 if "Active" in p["title"] else p["z0"] + 1, p["title"].upper(), 46)
    a = i["arrive"]; say(a["x"], a["z"], "you\narrive", 30, (255, 110, 100)); return im
if __name__ == "__main__":
    im = draw(dump()); im.thumbnail((1600, 1600), Image.LANCZOS); im.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "images", "zoo_tests_island.png"), optimize=True); print(im.size)
