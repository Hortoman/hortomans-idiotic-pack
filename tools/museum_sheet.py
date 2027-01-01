#!/usr/bin/env python3
"""Draws images/zoo_museum.jpg: the museum island from the air and from where one arrives, then every scene as its visitor sees it, house by house, with the names on the plates. The real blocks, models and poses (diorama_view.py, isle_view.py), not screenshots.
python3 tools/museum_sheet.py [OUT.jpg]      three at a time, about a minute"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ["SMALL"] = "1"
import diorama_view as V, isle_view as I
W, H, GAP, BAR = 720, 406, 10, 44
HOUSES = [("hall", "MUSEUM HALL"), ("insects", "INSECT HOUSE"), ("gods", "GODS AND MONSTERS")]
def some(titles):
    d = V.museum(); return {e["title"]: V.view(d, e).resize((W, H), Image.LANCZOS) for e in d["rooms"] if e["title"] in titles}
def outside(_):
    i = I.island("museum"); sc = I.scene(i); v = I.views(i); return {k: I.view(sc, v[k], W, H) for k in ("air", "arrive")}
def font(n):
    return next(ImageFont.truetype(f, n) for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Verdana Bold.ttf") if os.path.exists(f))
if __name__ == "__main__":
    rooms = V.museum()["rooms"]; names = [e["title"] for e in rooms]
    with ProcessPoolExecutor(3) as pool:
        out = pool.submit(outside, 0); jobs = [pool.submit(some, names[k::3]) for k in range(3)]; pics = {k: im for j in (out, *jobs) for k, im in j.result().items()}
    parts = [("THE MUSEUM ISLAND", [("from the air", pics["air"]), ("where you arrive", pics["arrive"])])] + [(t, [(e["title"], pics[e["title"]]) for e in rooms if e["house"] == k]) for k, t in HOUSES]
    sheet = Image.new("RGB", (2 * W + 3 * GAP, sum(70 + (len(l) + 1) // 2 * (H + BAR + GAP) for _, l in parts) + GAP), (24, 26, 34)); s = ImageDraw.Draw(sheet); y = 0
    for t, l in parts:
        s.text((GAP * 2, y + 38), t, font=font(38), anchor="lm", fill=(255, 214, 70)); y += 70
        for n, (name, im) in enumerate(l):
            x = GAP + n % 2 * (W + GAP); sheet.paste(im, (x, y)); s.text((x + 8, y + H + BAR // 2), name, font=font(28), anchor="lm", fill="white")
            if n % 2 or n == len(l) - 1: y += H + BAR + GAP
    sheet.save(sys.argv[1] if sys.argv[1:] else os.path.join(HERE, "../images/zoo_museum.jpg"), quality=82, optimize=True); print(sheet.size, len(names), "scenes")
