#!/usr/bin/env python3
"""The map as it stands on a phone, drawn with the game's own map letters: one row for each place and size, one column for each zoom and engine.

  OUT=/tmp/lands.json sh tests/run_tests.sh map_lands.mjs        (from QoL_BP)
  uv run --with pillow python tools/map_look.py /tmp/lands.json out.png [full|mini] [place,place]
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ATLAS = Image.open(f"{ROOT}/QoL_RP/font/glyph_E2.png").convert("RGBA")
UI = f"{ROOT}/QoL_RP/textures/ui"


def font(size):
    for path in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def tile(code, w, h, kept={}):
    if (code, w, h) not in kept:
        i = code - 0xE200
        kept[code, w, h] = ATLAS.crop((i % 16 * 16, i // 16 * 16, i % 16 * 16 + 10, i // 16 * 16 + 16)).resize((w, h), Image.BOX)
    return kept[code, w, h]


def grid(rows, cols, w, h):
    """Every row is centred, as the game's label does it. A cell is 1.195 times as wide as high on a phone."""
    im = Image.new("RGBA", (cols * w, len(rows) * h), (0, 0, 0, 0))
    for r, row in enumerate(rows):
        x0 = (cols - len(row)) * w // 2
        for c, code in enumerate(row):
            if 0xE200 <= code <= 0xE2FF:
                im.alpha_composite(tile(code, w, h), (x0 + c * w, r * h))
    return im


def panel(p, w, h):
    cols = 81 if p["giant"] else 37
    g = grid(p["rows"], cols, w, h)
    if p["giant"]:
        size = (round(g.width * 216 / 208), round(g.height * 140 / 132))
    else:
        size = (round(g.height * 64 / 56),) * 2        # the frame's opening is 57 of its 64 points
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    x, y = (size[0] - g.width) // 2, (size[1] - g.height) // 2
    im.alpha_composite(g.crop((max(0, -x), 0, g.width - max(0, -x), g.height)), (max(0, x), y))
    frame = Image.open(f"{UI}/qol_map_frame_{'huge' if p['giant'] else 'circ'}_white.png").convert("RGBA").resize(size, Image.LANCZOS)
    im.alpha_composite(frame)
    arrow = Image.open(f"{UI}/qol_map_arrow_09.png").convert("RGBA")
    s = round(14 * size[0] / (216 if p["giant"] else 76))
    im.alpha_composite(arrow.resize((s, s), Image.LANCZOS), ((size[0] - s) // 2, (size[1] - s) // 2))
    return im


def sheet(data, out, which="full", places=None, w=None, h=None):
    picked = [p for p in data if p["giant"] == (which == "full") and (not places or p["place"] in places)]
    w, h = (w, h) if w else ((6, 5) if which == "full" else (12, 10))
    order = []
    for p in picked:
        if p["place"] not in order:
            order.append(p["place"])
    heads = []
    for p in picked:
        k = (p["zoom"], p["engine"])
        if k not in heads:
            heads.append(k)
    heads.sort(key=lambda k: (k[0], k[1] != "relief"))
    ims = {(p["place"], p["zoom"], p["engine"]): (panel(p, w, h), p) for p in picked}
    W, H = next(iter(ims.values()))[0].size
    S = Image.new("RGB", (len(heads) * (W + 16) + 16, len(order) * (H + 44) + 16), (27, 32, 40))
    d = ImageDraw.Draw(S)
    for j, place in enumerate(order):
        for i, k in enumerate(heads):
            if (place, *k) not in ims:
                continue
            im, p = ims[(place, *k)]
            x, y = 16 + i * (W + 16), 16 + j * (H + 44)
            across = (81 if p["giant"] else 37) * p["stride"]
            d.text((x, y), f"{place}: {p['name']}, {across} blocks  {'2.5D' if p['engine'] == 'relief' else 'Rei 2D'}", fill=(235, 238, 242), font=font(18))
            S.paste(im, (x, y + 26), im)
    S.save(out)
    print(out, S.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    sheet(json.load(open(a[0])), a[1], a[2] if len(a) > 2 else "full", a[3].split(",") if len(a) > 3 else None)
