#!/usr/bin/env python3
"""Deterministic RGBA PNG + 9-slice JSON asset generator for UI Lab v1 chrome and 23 menu icons.

Generates ONLY its own assets under ../QoL_RP/textures/ui/ and never touches existing
artisan bezels, compass dials, arrows, hand-made menu icons, or archived v2.57 UI assets.

Run with Pillow:
  uv run -q --with pillow python QoL_BP/make_ui_lab_assets.py [--icons-only]
"""
if __name__ == "__main__": __import__("guard").old(__file__)
import json
import math
import os
import sys
from PIL import Image, ImageDraw

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "QoL_RP", "textures", "ui")


def save_nineslice(name: str, img: Image.Image, nineslice: int):
    png_path = os.path.join(OUT_DIR, f"{name}.png")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    img.save(png_path, "PNG")
    desc = {
        "nineslice_size": nineslice,
        "base_size": [img.width, img.height],
    }
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(desc, f, indent=2)
        f.write("\n")


def make_dialog_bg() -> Image.Image:
    """32x32 dark obsidian glass with chamfered forged-brass border."""
    s = 32
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Chamfered outer dark outline
    d.polygon([(2, 0), (s - 3, 0), (s - 1, 2), (s - 1, s - 3), (s - 3, s - 1), (2, s - 1), (0, s - 3), (0, 2)],
              fill=(10, 13, 19, 250))
    # Forged brass border
    d.polygon([(2, 1), (s - 3, 1), (s - 2, 2), (s - 2, s - 3), (s - 3, s - 2), (2, s - 2), (1, s - 3), (1, 2)],
              fill=(156, 120, 60, 255))
    # Top highlight & bottom shadow bevel on brass rim
    d.line([(3, 1), (s - 4, 1)], fill=(214, 174, 96, 255))
    d.line([(3, s - 2), (s - 4, s - 2)], fill=(96, 72, 34, 255))
    # Inner dark recess
    d.rectangle([3, 3, s - 4, s - 4], fill=(16, 21, 31, 240), outline=(28, 36, 52, 255))
    # Corner rivets
    for rx, ry in ((2, 2), (s - 3, 2), (2, s - 3), (s - 3, s - 3)):
        img.putpixel((rx, ry), (230, 196, 120, 255))
    return img


def make_pill_bg() -> Image.Image:
    """24x24 dark translucent slate with crisp slate-cyan rim (Jade-style pill)."""
    s = 24
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=4, fill=(13, 18, 27, 222), outline=(56, 189, 248, 145), width=1)
    d.line([(4, 1), (s - 5, 1)], fill=(125, 211, 252, 110))
    return img


def make_glow_card(border_rgb, fill_rgb, fill_alpha=28, border_alpha=215) -> Image.Image:
    """24x24 semantic 9-slice overlay card (ON / [World] / Danger)."""
    s = 24
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        [0, 0, s - 1, s - 1],
        radius=3,
        fill=(*fill_rgb, fill_alpha),
        outline=(*border_rgb, border_alpha),
        width=1,
    )
    # Soft inner 1px halo
    d.rounded_rectangle([1, 1, s - 2, s - 2], radius=2, outline=(*border_rgb, 68), width=1)
    return img


def make_tab_active() -> Image.Image:
    """24x24 active slate-blue tab with vivid 2px bottom cyan-gold underline."""
    s = 24
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=3, fill=(32, 48, 72, 238), outline=(72, 108, 148, 220), width=1)
    d.line([(2, 1), (s - 3, 1)], fill=(125, 185, 245, 120))
    d.line([(2, s - 2), (s - 3, s - 2)], fill=(56, 189, 248, 255))
    d.line([(3, s - 3), (s - 4, s - 3)], fill=(214, 174, 96, 220))
    return img


def make_dock_btn() -> Image.Image:
    """24x24 dark steel-blue bottom arcade dock button with top highlight."""
    s = 24
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=3, fill=(22, 31, 46, 242), outline=(88, 114, 146, 235), width=1)
    d.line([(2, 1), (s - 3, 1)], fill=(148, 182, 218, 170))
    d.line([(2, s - 2), (s - 3, s - 2)], fill=(12, 16, 24, 245))
    return img


def make_crosshair() -> Image.Image:
    """28x28 crisp white reticle with 1px dark outline and 4x4 open center hole."""
    s = 28
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink = (10, 12, 19, 255)
    white = (255, 255, 255, 255)
    # Dark 1px outline around each arm, keeping pixels 12..15 open at the center
    d.rectangle([12, 3, 15, 11], fill=ink)
    d.rectangle([12, 16, 15, 24], fill=ink)
    d.rectangle([3, 12, 11, 15], fill=ink)
    d.rectangle([16, 12, 24, 15], fill=ink)
    # 2px white core arms
    d.rectangle([13, 4, 14, 10], fill=white)
    d.rectangle([13, 17, 14, 23], fill=white)
    d.rectangle([4, 13, 10, 14], fill=white)
    d.rectangle([17, 13, 23, 14], fill=white)
    return img


# ---------------------------------------------------------------- buttons of the HUD, one texture pixel a HUD unit like Android's own
BTN_INK, BTN_FACE, BTN_LIP = (17, 16, 16, 255), (121, 119, 116, 236), (72, 70, 69, 245)


def make_btn_plate(s: int, pressed: bool = False, hole: float = 0.0) -> Image.Image:
    """The bevel of Android's top buttons: cut corners, dark rim, a lip below that goes in when pressed. hole = radius left open."""
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([1, 0, s - 2, s - 1], fill=BTN_INK)
    d.rectangle([0, 1, s - 1, s - 2], fill=BTN_INK)
    d.rectangle([1, 1, s - 2, s - 2], fill=(150, 148, 144, 240) if pressed else BTN_FACE)
    if pressed:
        d.line([(1, 1), (s - 2, 1)], fill=BTN_LIP)
    else:
        d.rectangle([1, s - 3, s - 2, s - 2], fill=BTN_LIP)
    for x in (1, s - 2):
        for y in (1, s - 2):
            d.point((x, y), fill=BTN_INK)
    if hole:
        c = (s - 1) / 2
        for y in range(s):
            for x in range(s):
                if (x - c) ** 2 + (y - c) ** 2 < hole ** 2:
                    img.putpixel((x, y), (255, 255, 255, 60) if pressed else (0, 0, 0, 0))
    return img


def sign(s: int, rows, colours) -> Image.Image:
    """Pixel art from text, centred on a plate whose lip takes the two rows below."""
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ox, oy = (s - len(rows[0])) // 2, (s - 2 - len(rows)) // 2 + 1
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((ox + x, oy + y), colours[ch])
    return img


SIGN_COLOURS = {"#": BTN_INK, "g": (244, 190, 72, 255), "w": (236, 232, 222, 255), "r": (214, 54, 48, 255), "b": (72, 120, 176, 255), "n": (96, 148, 82, 255)}
# the abilities of the guns (T52), 18 wide on a plate of 28. "g" is gold when it is ready and as dark as the rest while it is not
SIGN_LANCE = (
    ".............####.",
    "...........##gg##.",
    ".........##ggg##..",
    ".......##ggg##....",
    ".....##ggg##......",
    "...##ggg##........",
    ".##ggg##..........",
    ".#gg##............",
    ".####.............",
)
SIGN_BOTH = (
    "..#####....#####..",
    ".#ggggg#..#ggggg#.",
    "#gg###gg##gg###gg#",
    "#g#...#g##g#...#g#",
    "#g#...#g##g#...#g#",
    "#g#...#g##g#...#g#",
    "#gg###gg##gg###gg#",
    ".#ggggg#..#ggggg#.",
    "..#####....#####..",
)
SIGN_VENT = (
    "...##....##....##.",
    "..#g#...#g#...#g#.",
    ".#g#...#g#...#g#..",
    ".#g#...#g#...#g#..",
    "..#g#...#g#...#g#.",
    "...#g#...#g#...#g#",
    "...#g#...#g#...#g#",
    "..#g#...#g#...#g#.",
    ".#g#...#g#...#g#..",
    ".##....##....##...",
)
SIGN_FETCH = (
    ".##..........##...",
    ".#g#........#g#...",
    ".#gg########gg#...",
    ".#gggggggggggg#...",
    ".#gg##gggg##gg#...",
    ".#gg##gggg##gg#...",
    ".#ggggg##ggggg#...",
    ".#gg#gggggg#gg#...",
    "..#gg######gg#....",
    "...##########.....",
)
SIGN_ZOOM = (
    "......##......##..",
    "####..#g#....#g#..",
    "......#gg####gg#..",
    ".####.#gggggggg#..",
    "......#g##gg##g#..",
    "####..#gggggggg#..",
    "......#ggg##ggg#..",
    ".####..#gggggg#...",
    "........######....",
)
SIGN_NAIL = (
    "..##..............",
    ".#gg##########....",
    ".#gggggggggggg##..",
    ".#gg##########....",
    "..##..............",
    "..##..............",
    ".#gg##########....",
    ".#gggggggggggg##..",
    ".#gg##########....",
    "..##..............",
)
SIGN_FLUSH = (
    "........##........",
    ".......#gg#.......",
    "......#gggg#......",
    ".....#gg##gg#.....",
    "....#gggggggg#....",
    "...#gggg##gggg#...",
    "..#gggggggggggg#..",
    "..#gggggggggggg#..",
    "...############...",
)
SIGN_WHEEL = (
    "....####....",
    "....####....",
    ".##......##.",
    "####....####",
    ".##..gg..##.",
    ".....gg.....",
    ".....gg.....",
    ".##..gg..##.",
    "####....####",
    ".##......##.",
    "....####....",
    "....####....",
)
SIGN_MOUNT = (
    "...##..##...",
    "...##..##...",
    "##.##..##.##",
    "##........##",
    "##..####..##",
    "...######...",
    "..########..",
    "..########..",
    "..###..###..",
)
SIGN_ZOO = (
    "...######...",
    "..##gggg##..",
    ".##......##.",
    ".#..#..#..#.",
    ".#..#..#..#.",
    ".##########.",
    ".#..#..#..#.",
    ".#..#..#..#.",
    ".##########.",
    ".#..#..#..#.",
    ".#..#..#..#.",
)
SIGN_MAP = (
    "####............",
    "#ww####...####..",
    "#wwwww#####nn###",
    "#wnnww#wwwwnnnw#",
    "#wnnww#wwwwwnnw#",
    "#wwnww#wwrwwwww#",
    "#wwwww#wrrrwwbb#",
    "#bwwww#wwrwwbbb#",
    "#bbwww#wwwwwwbb#",
    "#bbbww#wnnwwwww#",
    "#bbwww#wnnnwwww#",
    "###www#wwnww####",
    "..#####wwww##...",
    "......######....",
)


# ---------------------------------------------------------------- 32x32 menu icons (textures/ui/menu)
INK = (10, 12, 19)
STEEL = ((226, 232, 240), (158, 168, 182), (92, 101, 118))
GOLD = ((255, 232, 140), (242, 184, 62), (166, 108, 32))
RED = ((255, 138, 124), (222, 50, 54), (138, 24, 38))
GREEN = ((152, 240, 140), (58, 190, 84), (24, 116, 58))
CYAN = ((204, 247, 255), (72, 206, 242), (30, 118, 172))
BLUE = ((150, 200, 255), (58, 130, 232), (30, 72, 158))
WOOD = ((206, 148, 88), (156, 102, 54), (98, 62, 34))
PAPER = ((252, 244, 222), (230, 212, 174), (174, 150, 110))
PINK = ((255, 180, 246), (232, 72, 200), (142, 30, 132))
WHITE = (250, 252, 255)


def icon_tile() -> Image.Image:
    """The slate badge with a chamfered bronze frame that the other menu icons use, at half their size."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, col in enumerate(((24, 19, 41), (166, 151, 133), (78, 77, 82), (27, 32, 46), (38, 46, 65))):
        c = 3 if i < 4 else 2
        a, b = i, 31 - i
        d.polygon([(a + c, a), (b - c, a), (b, a + c), (b, b - c), (b - c, b), (a + c, b), (a, b - c), (a, a + c)], fill=(*col, 255))
    return img


def sprite(img: Image.Image, paint):
    """Paint one shape on its own layer, then lay it on the tile with a 1px ink outline."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    paint(ImageDraw.Draw(layer))
    solid = layer.getchannel("A")
    rim = Image.new("L", img.size, 0)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        rim.paste(255, (dx, dy), solid)
    img.paste((*INK, 255), (0, 0), rim)
    img.alpha_composite(layer)


def disc(d, x, y, r, fill):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def dots(d, fill, *points):
    d.point(list(points), fill=fill)


def ic_map_markers(img):
    def pin(d):
        d.polygon([(5, 13), (17, 13), (11, 26)], fill=RED[1])
        disc(d, 11, 11, 6, RED[1])
        d.arc([5, 5, 17, 17], 170, 290, fill=RED[0], width=1)
        d.line([(16, 15), (12, 24)], fill=RED[2])
        disc(d, 11, 11, 2, WHITE)
    def radar(d):
        d.ellipse([16, 15, 26, 25], fill=GREEN[2], outline=GREEN[0])
        d.polygon([(21, 17), (24, 20), (21, 23), (18, 20)], fill=CYAN[1])
        d.line([(19, 19), (21, 17)], fill=CYAN[0])
        dots(d, WHITE, (21, 19), (20, 20))
    sprite(img, pin); sprite(img, radar)


def ic_map_side(img):
    tops = [6] * 6 + [9] * 4 + [13] * 5 + [17] * 7
    def cut(d):
        for n, top in enumerate(tops):
            x = 5 + n
            d.line([(x, top), (x, 26)], fill=STEEL[2])
            d.line([(x, top), (x, top + 4)], fill=WOOD[1])
            d.line([(x, top), (x, top + 1)], fill=GREEN[1])
            dots(d, GREEN[0], (x, top))
        d.line([(5, 26), (26, 26)], fill=(58, 64, 80))
        d.ellipse([7, 17, 15, 23], fill=(20, 22, 34))
        d.rectangle([8, 22, 14, 23], fill=GOLD[1])
        d.line([(9, 22), (12, 22)], fill=GOLD[0])
        for x, y in ((6, 13), (18, 21), (23, 24)):
            d.rectangle([x, y, x + 1, y + 1], fill=CYAN[1]); dots(d, CYAN[0], (x, y))
        for x, y in ((11, 15), (17, 25), (21, 23)):
            dots(d, STEEL[1], (x, y), (x + 1, y))
    sprite(img, cut)


def ic_presets(img):
    for (x, y), col in (((12, 5), RED), ((9, 10), GOLD), ((5, 15), BLUE)):
        def card(d, x=x, y=y, col=col):
            d.rectangle([x, y, x + 14, y + 11], fill=col[1])
            d.line([(x, y), (x + 14, y)], fill=col[0])
            d.line([(x, y + 11), (x + 14, y + 11)], fill=col[2])
        sprite(img, card)
    d = ImageDraw.Draw(img)
    d.rectangle([7, 18, 10, 22], fill=WHITE)
    d.line([(12, 19), (17, 19)], fill=BLUE[0]); d.line([(12, 22), (16, 22)], fill=BLUE[0])


def ic_controls(img):
    def pad(d):
        d.rectangle([9, 9, 13, 23], fill=STEEL[1]); d.rectangle([4, 14, 18, 18], fill=STEEL[1])
        d.line([(9, 9), (13, 9)], fill=STEEL[0]); d.line([(4, 14), (8, 14)], fill=STEEL[0]); d.line([(14, 14), (18, 14)], fill=STEEL[0])
        d.line([(9, 23), (13, 23)], fill=STEEL[2]); d.line([(4, 18), (8, 18)], fill=STEEL[2]); d.line([(14, 18), (18, 18)], fill=STEEL[2])
        disc(d, 11, 16, 1, INK)
    sprite(img, pad)
    for x, y, col in ((23, 10, RED), (23, 21, GREEN)):
        def button(d, x=x, y=y, col=col):
            disc(d, x, y, 3, col[1]); d.arc([x - 3, y - 3, x + 3, y + 3], 20, 160, fill=col[2]); dots(d, WHITE, (x - 1, y - 2), (x - 2, y - 1))
        sprite(img, button)


def ic_shortcuts(img):
    def cap(d):
        d.rounded_rectangle([5, 5, 26, 26], radius=3, fill=STEEL[2])
        d.rounded_rectangle([7, 5, 24, 22], radius=2, fill=STEEL[1])
        d.line([(9, 5), (22, 5)], fill=STEEL[0])
        d.rectangle([9, 8, 22, 20], fill=(44, 54, 78))
    sprite(img, cap)
    sprite(img, lambda d: d.polygon([(17, 6), (10, 15), (15, 15), (13, 22), (21, 12), (16, 12), (19, 6)], fill=GOLD[1]))
    d = ImageDraw.Draw(img)
    d.line([(17, 7), (12, 13)], fill=GOLD[0])


def ic_preset_full(img):
    pts = []
    for k in range(10):
        r = 12 if k % 2 == 0 else 5.4
        a = math.radians(k * 36 - 90)
        pts.append((round(15.5 + math.cos(a) * r), round(16.5 + math.sin(a) * r)))
    def star(d):
        d.polygon(pts, fill=GOLD[1])
        for k in range(0, 10, 2):   # facets: each arm is lit on its left half
            d.polygon([(15, 16), pts[k], pts[(k + 1) % 10]], fill=GOLD[2] if k in (2, 4) else GOLD[1])
            d.polygon([(15, 16), pts[k], pts[k - 1]], fill=GOLD[0] if k in (0, 8, 6) else GOLD[1])
    sprite(img, star)


def ic_preset_explorer(img):
    def leaf(d):
        d.polygon([(25, 5), (15, 6), (8, 11), (5, 19), (8, 23), (12, 25), (19, 23), (24, 16)], fill=GREEN[1])
        d.polygon([(25, 5), (24, 16), (19, 23), (12, 25), (8, 23)], fill=GREEN[2])
        d.line([(5, 26), (24, 6)], fill=GREEN[0])
        d.line([(11, 13), (11, 19)], fill=GREEN[0]); d.line([(13, 18), (19, 19)], fill=GREEN[1])
    sprite(img, leaf)
    sprite(img, lambda d: (d.polygon([(8, 7), (18, 14), (14, 18)], fill=RED[1]), d.polygon([(24, 25), (18, 14), (14, 18)], fill=STEEL[0]),
                           d.line([(8, 7), (16, 15)], fill=RED[0]), disc(d, 16, 16, 1, GOLD[0])))


def sparkle(d, x, y, r, w, col):
    d.polygon([(x, y - r), (x + w, y - w), (x + r, y), (x + w, y + w), (x, y + r), (x - w, y + w), (x - r, y), (x - w, y - w)], fill=col[1])
    d.polygon([(x, y - r), (x, y), (x - r, y), (x - w, y - w)], fill=col[0])


def ic_preset_clean(img):
    def big(d):
        sparkle(d, 14, 17, 9, 3, CYAN)
        d.rectangle([13, 16, 15, 18], fill=WHITE)
    sprite(img, big)
    sprite(img, lambda d: (d.line([(23, 5), (23, 11)], fill=CYAN[0]), d.line([(20, 8), (26, 8)], fill=CYAN[0]), dots(d, WHITE, (23, 8))))


def ic_preset_minimal(img):
    sprite(img, lambda d: d.rounded_rectangle([6, 6, 25, 25], radius=2, outline=STEEL[0], width=2))
    sprite(img, lambda d: (disc(d, 20, 11, 2, CYAN[1]), dots(d, WHITE, (19, 10))))


def ic_corner(img, right, low):
    """a phone with the map in one of its corners"""
    sprite(img, lambda d: d.rounded_rectangle([4, 8, 27, 23], radius=2, outline=STEEL[0], width=2))
    x, y = (21 if right else 10), (18 if low else 13)
    sprite(img, lambda d: (disc(d, x, y, 4, CYAN[1]), d.rectangle([x - 1, y - 1, x, y], fill=WHITE)))


def ic_corner_tl(img): ic_corner(img, False, False)
def ic_corner_tr(img): ic_corner(img, True, False)
def ic_corner_bl(img): ic_corner(img, False, True)
def ic_corner_br(img): ic_corner(img, True, True)


def ic_reset(img):
    def turn(d):
        d.arc([6, 7, 25, 26], 235, 170, fill=RED[1], width=4)
        d.arc([6, 7, 25, 26], 255, 350, fill=RED[0], width=1)
        d.polygon([(6, 6), (6, 15), (15, 15)], fill=RED[1])
        d.line([(6, 7), (6, 15)], fill=RED[0])
    sprite(img, turn)


def ic_calendar(img):
    def sheet(d):
        d.rectangle([5, 8, 26, 26], fill=PAPER[0])
        d.rectangle([5, 7, 26, 12], fill=RED[1]); d.line([(5, 7), (26, 7)], fill=RED[0]); d.line([(5, 12), (26, 12)], fill=RED[2])
        d.line([(5, 26), (26, 26)], fill=PAPER[2])
        for y in (15, 19, 23):
            for x in (7, 12, 17, 22):
                d.rectangle([x, y, x + 1, y + 1], fill=PAPER[2])
        d.rectangle([16, 18, 19, 21], fill=GREEN[1])
    sprite(img, sheet)
    for x in (10, 20):
        sprite(img, lambda d, x=x: d.rectangle([x, 5, x + 1, 9], fill=STEEL[0]))


def ic_night_vision(img):
    def eye(d):
        d.polygon([(4, 16), (9, 10), (13, 8), (18, 8), (22, 10), (27, 16), (22, 22), (18, 24), (13, 24), (9, 22)], fill=GOLD[1])
        d.line([(9, 10), (13, 8), (18, 8), (22, 10)], fill=GOLD[0]); d.line([(9, 22), (13, 24), (18, 24), (22, 22)], fill=GOLD[2])
        disc(d, 15.5, 16, 6.5, (28, 34, 70))
        disc(d, 15.5, 16, 4.5, GOLD[0]); disc(d, 18, 14.5, 4, (28, 34, 70))
        dots(d, WHITE, (19, 13), (20, 18))
    sprite(img, eye)


def ic_durability(img):
    def shield(d):
        d.polygon([(5, 7), (13, 5), (21, 7), (21, 16), (18, 22), (13, 26), (8, 22), (5, 16)], fill=STEEL[1])
        d.polygon([(13, 5), (21, 7), (21, 16), (18, 22), (13, 26)], fill=STEEL[2])
        d.line([(5, 7), (13, 5)], fill=STEEL[0]); d.line([(5, 7), (5, 16)], fill=STEEL[0])
    sprite(img, shield)
    d = ImageDraw.Draw(img)
    d.line([(16, 6), (13, 11), (16, 14), (11, 18), (14, 21), (12, 25)], fill=INK)
    d.line([(15, 6), (12, 11), (15, 14), (10, 18), (13, 21)], fill=INK)
    sprite(img, lambda d: (sparkle(d, 22, 20, 5, 1, GOLD), dots(d, WHITE, (22, 20))))


def ic_ecosystem(img):
    def globe(d):
        disc(d, 15.5, 18.5, 8, BLUE[1])
        d.polygon([(8, 16), (11, 12), (16, 12), (17, 15), (13, 18), (13, 21), (10, 21)], fill=GREEN[1])
        d.polygon([(18, 18), (23, 17), (22, 22), (18, 25), (16, 22)], fill=GREEN[1])
        d.arc([8, 11, 23, 26], 180, 270, fill=BLUE[0]); d.arc([8, 11, 23, 26], 10, 100, fill=BLUE[2])
        d.line([(10, 14), (13, 12)], fill=GREEN[0])
    sprite(img, globe)
    sprite(img, lambda d: (d.rectangle([15, 7, 16, 11], fill=GREEN[1]), d.polygon([(14, 9), (8, 7), (9, 4), (13, 5)], fill=GREEN[0]),
                           d.polygon([(17, 9), (23, 7), (22, 4), (18, 5)], fill=GREEN[1])))


def ic_zoo_grounds(img):
    def grass(d):
        d.rectangle([4, 21, 27, 26], fill=GREEN[1]); d.line([(4, 21), (27, 21)], fill=GREEN[0]); d.line([(4, 26), (27, 26)], fill=GREEN[2])
    def rails(d):
        for y in (11, 17):
            d.rectangle([4, y, 27, y + 1], fill=WOOD[1]); d.line([(4, y), (27, y)], fill=WOOD[0])
    sprite(img, grass); sprite(img, rails)
    for x in (6, 14, 22):
        def post(d, x=x):
            d.polygon([(x, 8), (x + 1, 6), (x + 2, 6), (x + 3, 8), (x + 3, 23), (x, 23)], fill=WOOD[1])
            d.line([(x, 8), (x, 23)], fill=WOOD[0]); d.line([(x + 3, 9), (x + 3, 23)], fill=WOOD[2])
        sprite(img, post)
    sprite(img, lambda d: (d.ellipse([10, 21, 23, 26], fill=BLUE[1]), d.line([(13, 23), (17, 23)], fill=BLUE[0])))


def ic_zoo_rebuild(img):
    def ring(d):
        for a, b in ((195, 320), (15, 140)):
            d.arc([5, 5, 26, 26], a, b, fill=GREEN[1], width=2)
        d.polygon([(26, 7), (26, 13), (20, 13)], fill=GREEN[0]); d.polygon([(5, 24), (5, 18), (11, 18)], fill=GREEN[0])
    sprite(img, ring)
    sprite(img, lambda d: (d.line([(11, 22), (17, 14)], fill=WOOD[1], width=3), d.line([(10, 21), (15, 14)], fill=WOOD[0])))
    sprite(img, lambda d: (d.polygon([(12, 10), (15, 7), (23, 14), (20, 17)], fill=GOLD[1]), d.line([(13, 9), (15, 7), (22, 13)], fill=GOLD[0]),
                           d.line([(13, 11), (20, 17)], fill=GOLD[2])))


def ic_density(img):
    lime = ((222, 244, 120), (164, 206, 58), (98, 132, 34))
    for x, top, col in ((5, 19, GREEN), (13, 12, lime), (21, 5, GOLD)):
        def bar(d, x=x, top=top, col=col):
            d.rectangle([x, top, x + 5, 26], fill=col[1]); d.line([(x, top), (x + 5, top)], fill=col[0]); d.line([(x, top), (x, 26)], fill=col[0])
            d.line([(x + 5, top + 1), (x + 5, 26)], fill=col[2])
        sprite(img, bar)


def ic_spawn_roll(img):
    def die(d):
        d.polygon([(15, 4), (26, 9), (15, 15), (5, 9)], fill=RED[0])
        d.polygon([(5, 9), (15, 15), (15, 27), (5, 21)], fill=RED[1])
        d.polygon([(26, 9), (15, 15), (15, 27), (26, 21)], fill=RED[2])
    sprite(img, die)
    d = ImageDraw.Draw(img)
    d.rectangle([14, 8, 17, 10], fill=WHITE)
    for x, y in ((7, 13), (11, 21)):
        d.rectangle([x, y, x + 1, y + 2], fill=WHITE)
    for x, y in ((18, 16), (23, 13), (18, 22), (23, 19)):
        d.rectangle([x, y, x + 1, y + 1], fill=WHITE)


def ic_clear_wild(img):
    sprite(img, lambda d: (d.line([(25, 6), (15, 15)], fill=WOOD[1], width=3), d.line([(24, 5), (14, 14)], fill=WOOD[0])))
    def brush(d):
        d.polygon([(12, 12), (18, 18), (14, 26), (4, 18)], fill=GOLD[1])
        d.polygon([(12, 12), (18, 18), (16, 20), (10, 14)], fill=RED[1])
        for a, b in (((9, 16), (5, 19)), ((11, 18), (8, 22)), ((14, 20), (12, 25))):
            d.line([a, b], fill=GOLD[2])
        d.line([(9, 14), (4, 18)], fill=GOLD[0])
    sprite(img, brush)
    sprite(img, lambda d: (d.line([(20, 20), (26, 26)], fill=RED[1], width=2), d.line([(26, 20), (20, 26)], fill=RED[1], width=2),
                           dots(d, RED[0], (20, 20), (26, 20), (21, 21))))


def ic_lasers(img):
    for y0, y1, col in ((13, 6, CYAN), (16, 16, RED), (19, 26, CYAN)):
        def beam(d, y0=y0, y1=y1, col=col):
            d.line([(11, y0), (26, y1)], fill=col[1], width=3); d.line([(11, y0), (26, y1)], fill=WHITE)
        sprite(img, beam)
    def gun(d):
        d.rectangle([5, 10, 11, 22], fill=STEEL[1]); d.line([(5, 10), (11, 10)], fill=STEEL[0]); d.line([(5, 10), (5, 22)], fill=STEEL[0])
        d.line([(6, 22), (11, 22)], fill=STEEL[2]); d.rectangle([12, 12, 13, 20], fill=STEEL[2])
        d.rectangle([7, 14, 9, 18], fill=GOLD[1]); dots(d, GOLD[0], (7, 14), (8, 14))
    sprite(img, gun)


def ic_drain(img):
    def drop(d):
        d.polygon([(15, 4), (16, 4), (22, 13), (9, 13)], fill=BLUE[1]); disc(d, 15.5, 16, 7.5, BLUE[1])
        d.arc([8, 9, 23, 24], 20, 110, fill=BLUE[2], width=2)
        d.line([(14, 7), (10, 13), (9, 16)], fill=BLUE[0]); d.line([(15, 6), (11, 12)], fill=BLUE[0])
    sprite(img, drop)
    sprite(img, lambda d: (d.rectangle([14, 13, 17, 21], fill=WHITE), d.polygon([(10, 21), (21, 21), (16, 27), (15, 27)], fill=WHITE)))


def ic_weapons(img):
    def sword(d):
        d.polygon([(5, 5), (8, 5), (21, 18), (18, 21), (5, 8)], fill=STEEL[1]); d.line([(6, 5), (20, 19)], fill=STEEL[0])
        d.line([(15, 24), (24, 15)], fill=GOLD[1], width=2); d.line([(22, 22), (25, 25)], fill=WOOD[1], width=3)
    def chain(d):
        d.polygon([(21, 5), (26, 5), (26, 10), (14, 22), (9, 17)], fill=RED[1]); d.line([(25, 6), (12, 19)], fill=RED[2], width=2)
        for k in range(0, 12, 2):   # saw teeth along both edges
            dots(d, WHITE, (21 - k, 5 + k), (26 - k, 10 + k))
        d.line([(7, 15), (16, 24)], fill=STEEL[2], width=2); d.line([(9, 22), (6, 25)], fill=WOOD[1], width=3)
    sprite(img, sword); sprite(img, chain)


def ic_potion(img):
    def glass(d):
        d.polygon([(13, 7), (18, 7), (18, 13), (26, 24), (25, 26), (6, 26), (5, 24), (13, 13)], fill=(150, 176, 206))
        d.polygon([(14, 8), (17, 8), (17, 13), (20, 17), (11, 17), (14, 13)], fill=(52, 64, 92))
        d.polygon([(11, 17), (20, 17), (25, 24), (24, 25), (7, 25), (6, 24)], fill=PINK[1])
        d.line([(11, 17), (20, 17)], fill=PINK[0]); d.line([(8, 25), (24, 25)], fill=PINK[2])
        d.line([(10, 20), (8, 23)], fill=PINK[0])
        d.rectangle([16, 20, 17, 21], fill=PINK[0]); dots(d, WHITE, (20, 23), (13, 22), (15, 15))
        d.rectangle([12, 6, 19, 7], fill=STEEL[0])
    sprite(img, glass)


def ic_legend(img):
    def rows(d):
        for y, col in ((6, (214, 196, 158)), (12, (58, 130, 232)), (18, (246, 104, 34)), (24, (72, 206, 242))):
            d.rectangle([6, y - 1, 10, y + 2], fill=INK)
            d.rectangle([7, y, 9, y + 1], fill=col)
            d.line([(13, y), (24, y)], fill=WHITE)
    sprite(img, rows)


def ic_zoom(img):
    def handle(d):
        d.line([(18, 18), (25, 25)], fill=WOOD[1], width=3)
        d.line([(17, 17), (19, 19)], fill=GOLD[1], width=3)
        d.line([(23, 24), (25, 26)], fill=WOOD[2], width=1)
    def lens(d):
        d.ellipse([6, 6, 20, 20], fill=STEEL[1])
        d.arc([6, 6, 20, 20], 190, 320, fill=STEEL[0], width=1)
        d.arc([6, 6, 20, 20], 20, 140, fill=STEEL[2], width=1)
        d.ellipse([8, 8, 18, 18], fill=CYAN[1])
        d.arc([8, 8, 18, 18], 180, 300, fill=CYAN[0], width=1)
        d.arc([8, 8, 18, 18], 10, 120, fill=CYAN[2], width=1)
        dots(d, WHITE, (10, 10), (11, 10), (10, 11))
    sprite(img, handle); sprite(img, lens)


MENU_ICONS = (
    "map_markers", "map_side", "presets", "controls", "shortcuts", "preset_full", "preset_explorer", "preset_clean",
    "preset_minimal", "reset", "calendar", "night_vision", "durability", "ecosystem", "zoo_grounds", "zoo_rebuild",
    "density", "spawn_roll", "clear_wild", "lasers", "drain", "weapons", "potion", "zoom", "legend",
    "corner_tl", "corner_tr", "corner_bl", "corner_br",
)


def make_menu_icons():
    menu_dir = os.path.join(OUT_DIR, "menu")
    os.makedirs(menu_dir, exist_ok=True)
    for name in MENU_ICONS:
        img = icon_tile()
        globals()[f"ic_{name}"](img)
        img.save(os.path.join(menu_dir, f"{name}.png"), "PNG")
    print("generated", len(MENU_ICONS), "menu icons in", menu_dir)


def make_hud_buttons():
    save = lambda name, img: img.save(os.path.join(OUT_DIR, f"{name}.png"), "PNG")
    for tail, pressed in (("", False), ("_pressed", True)):
        save(f"qol_btn_top{tail}", make_btn_plate(18, pressed))
        save(f"qol_btn_gun{tail}", make_btn_plate(28, pressed))
        save(f"qol_btn_ring{tail}", make_btn_plate(26, pressed, 11.2))
    for name, s, rows in (("wheel", 18, SIGN_WHEEL), ("mount", 18, SIGN_MOUNT), ("zoo", 18, SIGN_ZOO), ("map", 26, SIGN_MAP)):
        save(f"qol_sign_{name}", sign(s, rows, SIGN_COLOURS))
    for name, rows in (("lance", SIGN_LANCE), ("both", SIGN_BOTH), ("vent", SIGN_VENT), ("fetch", SIGN_FETCH), ("zoom", SIGN_ZOOM), ("nail", SIGN_NAIL), ("flush", SIGN_FLUSH)):
        save(f"qol_sign_{name}", sign(28, rows, SIGN_COLOURS))
        save(f"qol_sign_{name}_off", sign(28, rows, {**SIGN_COLOURS, "g": (96, 94, 92, 255)}))


def make_chrome():
    os.makedirs(OUT_DIR, exist_ok=True)
    save_nineslice("qol_dialog_bg", make_dialog_bg(), 8)
    save_nineslice("qol_pill_bg", make_pill_bg(), 4)
    save_nineslice("qol_card_on", make_glow_card((34, 197, 94), (34, 197, 94), 28, 210), 6)
    save_nineslice("qol_card_world", make_glow_card((245, 158, 11), (245, 158, 11), 26, 210), 6)
    save_nineslice("qol_card_danger", make_glow_card((239, 68, 68), (239, 68, 68), 26, 210), 6)
    save_nineslice("qol_tab_active", make_tab_active(), 6)
    save_nineslice("qol_dock_btn", make_dock_btn(), 6)
    make_hud_buttons()
    make_crosshair().save(os.path.join(OUT_DIR, "qol_map_crosshair.png"), "PNG")
    print("generated 8 UI Lab textures in", OUT_DIR)


def main():
    if "--buttons-only" in sys.argv[1:]:
        make_hud_buttons()
        return
    if "--icons-only" not in sys.argv[1:]:
        make_chrome()
    make_menu_icons()


if __name__ == "__main__":
    main()
