#!/usr/bin/env python3
"""The map as it stands on a phone, drawn with the game's own map letters: one row for each place and size, one column for each zoom, engine and kind of letters.

  OUT=/tmp/lands.json sh tests/run_tests.sh map_lands.mjs        (from QoL_BP)
  uv run --with pillow --with numpy python tools/map_look.py /tmp/lands.json out.png [full|mini] [place,place] [zoom,zoom]
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RP = os.environ.get("QOL_RP") or f"{ROOT}/QoL_RP"
UI = f"{RP}/textures/ui"


def font(size):
    for path in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


GUI = 4                              # points of the screen for one unit, as on the phone of 2244 x 1008 the model was fitted to
PAGES = {}
# How hud_gen.py lays the letters: scale, how far the second copy is moved, width of a letter in points of its page. older small, older full, sharp.
OLDER, OLDER_FULL, SHARP = (0.206, 0.19, 10), (0.224, 0.25, 10), (0.25, 0.25, 8)


def letter(code):
    page = code >> 8
    if page not in PAGES:
        PAGES[page] = np.asarray(Image.open(f"{RP}/font/glyph_{page:02X}.png").convert("RGBA"))
    y, x = (code >> 4 & 15) * 16, (code & 15) * 16
    return PAGES[page][y:y + 16, x:x + 16]


def grid(rows, cols, scale, dx, wide):
    """The label as the game draws it: every letter 16 points high on a line of 9, so that the next row covers its lower part; rows centred; then all of it once more, a little to the right, which closes the gaps."""
    k = scale * GUI
    across, down = (wide + 1) * k, 9 * k
    out = np.zeros((round(len(rows) * down), round(cols * across), 4), "uint8")
    for copy in (0, dx * GUI):
        for r, row in enumerate(rows):
            x0 = (cols - len(row)) * across / 2 + copy
            ys = np.arange(round(r * down), min(len(out), round(r * down + 16 * k)))
            v = ((ys + .5 - r * down) / k).astype(int).clip(0, 15)
            for c, code in enumerate(row):
                if not 0xE200 <= code <= 0xF8FF:
                    continue
                at = x0 + c * across
                xs = np.arange(max(0, round(at)), min(out.shape[1], int(np.ceil(at + wide * k))))
                u = ((xs + .5 - at) / k).astype(int).clip(0, wide - 1)
                g = letter(code)[np.ix_(v, u)]
                here = out[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] if len(xs) else None
                if here is not None:
                    here[g[:, :, 3] > 0] = g[g[:, :, 3] > 0]
    return Image.fromarray(out, "RGBA")


def panel(p):
    """One map as it lies on the screen: ground, land, frame, stickers, arrow."""
    full, sharp = p["giant"], p.get("sharp")
    w, h = (216 * GUI, 140 * GUI) if full else (76 * GUI, 76 * GUI)
    ui = lambda name, size: Image.open(f"{UI}/{name}.png").convert("RGBA").resize(size, Image.LANCZOS)
    im = ui("qol_map_bg_" + ("huge" if full else "circ"), (w, h))
    g = grid(p["rows"], p.get("cols") or (81 if full else 37), *(SHARP if sharp else OLDER_FULL if full else OLDER))
    inner, m = Image.new("RGBA", (w, h), (0, 0, 0, 0)), 4 * GUI
    inner.paste(g, ((w - g.width) // 2, (h - g.height) // 2))
    im.alpha_composite(inner.crop((m, m, w - m, h - m)), (m, m))
    im.alpha_composite(ui("qol_map_frame_" + ("huge" if full else "circ") + "_white", (w, h)))
    for pic, x, y, _ in sorted(p.get("signs") or [], key=lambda s: s[3]):
        a = ui(f"signs/s{pic}", (16 * GUI,) * 2)
        im.alpha_composite(a, (max(0, round(w / 2 + x * GUI - a.width / 2)), max(0, round(h / 2 + y * GUI - a.height / 2))))
    a = ui("qol_map_arrow_09", (14 * GUI,) * 2)
    im.alpha_composite(a, ((w - a.width) // 2, (h - a.height) // 2))
    return im


def sheet(data, out, which="full", places=None, zooms=None):
    picked = [p for p in data if p["giant"] == (which == "full") and (not places or p["place"] in places) and (not zooms or p["zoom"] in zooms)]
    order = []
    for p in picked:
        if p["place"] not in order:
            order.append(p["place"])
    heads = []
    for p in picked:
        k = (p["zoom"], p["engine"], bool(p.get("sharp")))
        if k not in heads:
            heads.append(k)
    ORDER = {"rei2d": 0, "relief": 1, "hd": 2}
    LABELS = {"rei2d": "Rei 2D", "relief": "2.5D", "hd": "2.5D HD"}
    heads.sort(key=lambda k: (k[0], ORDER.get(k[1], 1), k[2]))
    ims = {(p["place"], p["zoom"], p["engine"], bool(p.get("sharp"))): (panel(p), p) for p in picked}
    W, H = next(iter(ims.values()))[0].size
    S = Image.new("RGB", (len(heads) * (W + 16) + 16, len(order) * (H + 44) + 16), (27, 32, 40))
    d = ImageDraw.Draw(S)
    for j, place in enumerate(order):
        for i, k in enumerate(heads):
            if (place, *k) not in ims:
                continue
            im, p = ims[(place, *k)]
            x, y = 16 + i * (W + 16), 16 + j * (H + 44)
            across = (p.get("cols") or (81 if p["giant"] else 37)) * p["stride"]
            label = LABELS.get(p["engine"], p["engine"])
            if p["engine"] == "hd" and p.get("tilted") is False:
                label = "2.5D HD (2D)"
            d.text((x, y), f"{place}: {p['name']}, {across}b  {label}", fill=(235, 238, 242), font=font(18 if W > 400 else 13))
            S.paste(im, (x, y + 26), im)
    S.save(out)
    print(out, S.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    sheet(json.load(open(a[0])), a[1], a[2] if len(a) > 2 else "full", a[3].split(",") if len(a) > 3 else None, [int(z) for z in a[4].split(",")] if len(a) > 4 else None)
