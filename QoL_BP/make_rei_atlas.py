#!/usr/bin/env python3
"""Generates the true-color Rei + Terraria Scanner glyph atlas (QoL_RP/font/glyph_E2.png),
QoL_BP/scripts/map_atlas.js, clean metallic bezels, bolder outlined arrows, and a
4-panel preview contact sheet (honors QOL_PREVIEW_OUT to write outside the repo).

Every glyph in glyph_E2.png is drawn strictly in columns x=0..9 (10x16) with columns
10..15 strictly alpha=0 and (0,0)/(9,15) alpha=255 so Bedrock auto-crops the glyph
width consistently. Verify the resulting pitch on device.

Usage:
    uv run -q --with pillow python QoL_BP/make_rei_atlas.py
"""
if __name__ == "__main__": __import__("guard").old(__file__)
import json
import subprocess
import sys
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BP = Path(__file__).resolve().parent
RP = BP.parent / "QoL_RP"
PREVIEW_OUT = Path(os.environ.get("QOL_PREVIEW_OUT", str(BP.parent / "previews" / "rei_minimap_preview.png")))

GW, GH = 10, 16  # active glyph bounding box inside each 16x16 cell
TRANS = (0, 0, 0, 0)
OUTLINE = (14, 16, 20, 255)
WHITE = (255, 255, 255, 255)

# 42 real Bedrock terrain materials -> (base_rgb, grain_delta, pattern)
# Patterns: "noise", "leaf", "plank", "brick", "pebble", "wave", "smooth", "metal"
MATERIALS = [
    ("grass",             (112, 182, 68),  12, "noise"),
    ("podzol",            (114, 78, 46),   14, "pebble"),
    ("mycelium",          (124, 102, 122), 12, "noise"),
    ("moss",              (88, 146, 52),   16, "noise"),
    ("leaves_oak",        (42, 104, 34),   20, "leaf"),
    ("leaves_birch",      (94, 142, 52),   18, "leaf"),
    ("leaves_spruce",     (32, 74, 52),    16, "leaf"),
    ("leaves_acacia",     (112, 126, 46),  18, "leaf"),
    ("leaves_jungle",     (34, 124, 34),   20, "leaf"),
    ("leaves_cherry",     (236, 152, 188), 20, "leaf"),
    ("dirt",              (138, 94, 58),   14, "noise"),
    ("farmland",          (88, 56, 34),    14, "plank"),
    ("path",              (184, 154, 96),  12, "noise"),
    ("mud",               (68, 62, 66),    10, "noise"),
    ("clay",              (156, 168, 184), 10, "smooth"),
    ("sand",              (232, 214, 156), 12, "noise"),
    ("red_sand",          (198, 104, 42),  14, "noise"),
    ("gravel",            (130, 126, 124), 22, "pebble"),
    ("stone",             (126, 130, 136), 14, "noise"),
    ("cobble",            (116, 118, 124), 24, "brick"),
    ("deepslate",         (68, 72, 82),    18, "brick"),
    ("granite",           (158, 108, 92),  16, "pebble"),
    ("diorite",           (204, 204, 208), 18, "pebble"),
    ("terracotta",        (158, 94, 66),   10, "smooth"),
    ("red_terracotta",    (148, 58, 42),   10, "smooth"),
    ("orange_terracotta", (188, 88, 40),   10, "smooth"),
    ("white_terracotta",  (214, 186, 168), 10, "smooth"),
    ("brown_terracotta",  (84, 52, 38),    10, "smooth"),
    ("wood_oak",          (166, 124, 68),  16, "plank"),
    ("wood_dark",         (84, 54, 34),    14, "plank"),
    ("wood_birch",        (206, 186, 130), 14, "plank"),
    ("wood_crimson",      (124, 46, 74),   16, "plank"),
    ("wood_warped",       (44, 128, 122),  16, "plank"),
    ("snow",              (244, 250, 255), 7,  "smooth"),
    ("ice",               (142, 204, 246), 12, "smooth"),
    ("lava",              (248, 88, 20),   28, "wave"),
    ("netherrack",        (122, 44, 44),   20, "pebble"),
    ("end_stone",         (224, 222, 162), 14, "pebble"),
    ("obsidian",          (34, 24, 56),    16, "pebble"),
    ("roof_red",          (176, 56, 48),   18, "plank"),
    ("roof_blue",         (58, 92, 152),   18, "plank"),
    ("metal",             (188, 196, 208), 16, "metal"),
]
assert len(MATERIALS) == 42, f"Expected 42 materials, got {len(MATERIALS)}"

# 4 cartographic elevation shades with warm-sun / cool-shadow shifts (zero harsh 1px tile-grid borders on sun!)
SHADE_CFG = (
    (1.24, (12, 8, -4),   "sun"),    # 0: sunlit rise / ridge (+24% warm, smooth organic surface)
    (1.00, (0, 0, 0),     "flat"),   # 1: flat plateau
    (0.80, (-8, -4, 6),   "shade"),  # 2: gentle cool shadow
    (0.62, (-12, -8, 10), "cliff"),  # 3: steep cliff drop (-38% cool + subtle top contour only)
)


def clamp_rgb(r, g, b):
    return (max(0, min(255, int(round(r)))),
            max(0, min(255, int(round(g)))),
            max(0, min(255, int(round(b)))))


def tint_rgb(rgb, factor, shift=(0, 0, 0)):
    return clamp_rgb(rgb[0] * factor + shift[0],
                     rgb[1] * factor + shift[1],
                     rgb[2] * factor + shift[2])


def ensure_10x16_bounds(tile: Image.Image) -> Image.Image:
    """Ensure cols 10..15 stay strictly alpha=0 and (0,0)/(9,15) have alpha=255."""
    px = tile.load()
    for y in range(16):
        for x in range(GW, 16):
            px[x, y] = TRANS
    for cx, cy in ((0, 0), (GW - 1, GH - 1)):
        r, g, b, a = px[cx, cy]
        if a < 255:
            px[cx, cy] = OUTLINE
    return tile


def put_tile(atlas: Image.Image, code: int, tile: Image.Image):
    assert 0xE200 <= code <= 0xE2FF, f"Code out of E2 range: {hex(code)}"
    idx = code - 0xE200
    col = idx % 16
    row = idx // 16
    atlas.paste(ensure_10x16_bounds(tile), (col * 16, row * 16))


def _hash(x, y, seed):
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFF) / 255.0


def make_material_tile(rgb, delta, pattern, seed, mode="flat") -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANS)
    px = im.load()
    for y in range(GH):
        for x in range(GW):
            h = _hash(x, y, seed)
            if pattern == "noise":
                d = (h - 0.5) * 2.0 * delta
            elif pattern == "leaf":
                d = -delta * 1.05 if ((x + y * 2) % 5 == 0 or h < 0.28) else (delta * 0.72 if h > 0.72 else 0)
            elif pattern == "plank":
                seam = y in (3, 7, 11, 15)
                d = -delta * 1.25 if seam else (h - 0.5) * delta
            elif pattern == "brick":
                mortar = y in (0, 8) or (y < 8 and x in (0, 5)) or (y >= 8 and x in (2, 7))
                d = -delta * 1.1 if mortar else (h - 0.45) * delta
            elif pattern == "pebble":
                d = -delta if h < 0.24 else (delta * 0.9 if h > 0.76 else (h - 0.5) * delta * 0.5)
            elif pattern == "wave":
                w = math.sin((x * 0.85) + (y * 0.55) + seed * 0.7)
                d = w * delta * 0.75 + (h - 0.5) * delta * 0.35
            elif pattern == "metal":
                d = delta * 0.8 if (x + y) in (3, 4, 12, 13) else (-delta * 0.7 if (x in (0, 9) or y in (0, 15)) else (h - 0.5) * delta * 0.3)
            else:  # smooth
                d = (h - 0.5) * delta
            r, g, b = clamp_rgb(rgb[0] + d, rgb[1] + d, rgb[2] + d)
            if mode == "cliff" and y <= 1:
                r, g, b = clamp_rgb(r * 0.56, g * 0.60, b * 0.68)
            px[x, y] = (r, g, b, 255)
    return im


def new_cell():
    im = Image.new("RGBA", (16, 16), TRANS)
    return im, ImageDraw.Draw(im)


def make_2x2_from_big(draw_fn):
    """Draw on a 20x32 canvas and split into TL, TR, BL, BR 10x16 tiles."""
    big = Image.new("RGBA", (GW * 2, GH * 2), TRANS)
    draw_fn(ImageDraw.Draw(big))
    parts = []
    for ox, oy in ((0, 0), (GW, 0), (0, GH), (GW, GH)):
        cell = Image.new("RGBA", (16, 16), TRANS)
        cell.paste(big.crop((ox, oy, ox + GW, oy + GH)), (0, 0))
        parts.append(cell)
    return parts


def make_radar_tiles():
    tiles = {}

    # hostile: crimson diamond/skull with glaring eyes
    im, d = new_cell()
    d.polygon([(4, 1), (9, 7), (4, 14), (0, 7)], fill=OUTLINE)
    d.polygon([(4, 3), (8, 7), (4, 12), (1, 7)], fill=(236, 38, 46, 255))
    d.point((3, 6), fill=(255, 240, 220, 255))
    d.point((6, 6), fill=(255, 240, 220, 255))
    tiles["hostile"] = im

    # creeper: iconic lime-green face
    im, d = new_cell()
    d.rectangle([0, 2, 9, 13], fill=OUTLINE)
    d.rectangle([1, 3, 8, 12], fill=(78, 198, 62, 255))
    d.rectangle([2, 5, 3, 7], fill=(16, 22, 16, 255))
    d.rectangle([6, 5, 7, 7], fill=(16, 22, 16, 255))
    d.rectangle([4, 7, 5, 10], fill=(16, 22, 16, 255))
    d.rectangle([3, 9, 3, 11], fill=(16, 22, 16, 255))
    d.rectangle([6, 9, 6, 11], fill=(16, 22, 16, 255))
    tiles["creeper"] = im

    # skeleton: bone-white skull
    im, d = new_cell()
    d.rectangle([0, 2, 9, 13], fill=OUTLINE)
    d.rectangle([1, 3, 8, 11], fill=(232, 232, 224, 255))
    d.rectangle([2, 6, 3, 8], fill=(28, 28, 34, 255))
    d.rectangle([6, 6, 7, 8], fill=(28, 28, 34, 255))
    d.rectangle([3, 10, 6, 11], fill=(64, 64, 72, 255))
    tiles["skeleton"] = im

    # arthropod: dark chitin body + vivid red eyes
    im, d = new_cell()
    d.rectangle([0, 3, 9, 12], fill=OUTLINE)
    d.rectangle([1, 4, 8, 11], fill=(54, 40, 38, 255))
    d.rectangle([2, 6, 3, 8], fill=(246, 36, 36, 255))
    d.rectangle([6, 6, 7, 8], fill=(246, 36, 36, 255))
    d.point((1, 8), fill=(198, 26, 26, 255))
    d.point((8, 8), fill=(198, 26, 26, 255))
    d.rectangle([3, 10, 6, 11], fill=(122, 96, 82, 255))
    tiles["arthropod"] = im

    # boss (1x1): gold-rimmed crimson diamond
    im, d = new_cell()
    d.polygon([(4, 0), (9, 7), (4, 15), (0, 7)], fill=(252, 206, 52, 255))
    d.polygon([(4, 3), (7, 7), (4, 12), (2, 7)], fill=(214, 28, 38, 255))
    d.point((4, 6), fill=(255, 248, 192, 255))
    tiles["boss"] = im

    # pack_fauna (1x1): vivid violet/amber crest for custom pack wildlife
    im, d = new_cell()
    d.polygon([(4, 1), (9, 6), (8, 13), (1, 13), (0, 6)], fill=OUTLINE)
    d.polygon([(4, 3), (8, 6), (7, 12), (2, 12), (1, 6)], fill=(194, 82, 242, 255))
    d.rectangle([3, 7, 6, 10], fill=(252, 204, 64, 255))
    tiles["pack_fauna"] = im

    # passive: warm yellow dot with crisp outline
    im, d = new_cell()
    d.ellipse([0, 3, 9, 12], fill=OUTLINE)
    d.ellipse([1, 4, 8, 11], fill=(248, 222, 68, 255))
    d.rectangle([2, 5, 3, 6], fill=WHITE)
    tiles["passive"] = im

    # villager: emerald NPC badge
    im, d = new_cell()
    d.rectangle([1, 2, 8, 13], fill=OUTLINE)
    d.rectangle([2, 3, 7, 12], fill=(64, 212, 98, 255))
    d.rectangle([3, 4, 6, 7], fill=(208, 152, 112, 255))
    d.point((4, 6), fill=(36, 98, 42, 255))
    tiles["villager"] = im

    # aquatic: teal fin/fish dot
    im, d = new_cell()
    d.ellipse([1, 4, 9, 11], fill=OUTLINE)
    d.ellipse([2, 5, 8, 10], fill=(56, 212, 224, 255))
    d.polygon([(0, 4), (2, 7), (0, 11)], fill=(36, 168, 192, 255))
    d.point((6, 6), fill=WHITE)
    tiles["aquatic"] = im

    # player: bright cyan-white diamond
    im, d = new_cell()
    d.polygon([(4, 1), (9, 7), (4, 14), (0, 7)], fill=OUTLINE)
    d.polygon([(4, 3), (8, 7), (4, 12), (1, 7)], fill=(58, 232, 252, 255))
    d.point((4, 7), fill=WHITE)
    tiles["player"] = im

    # neutral: clean silver dot
    im, d = new_cell()
    d.ellipse([0, 3, 9, 12], fill=OUTLINE)
    d.ellipse([1, 4, 8, 11], fill=(218, 224, 234, 255))
    d.point((3, 5), fill=WHITE)
    tiles["neutral"] = im

    # player_edge: vivid electric-cyan rim chevron/diamond with white core (off-screen players)
    im, d = new_cell()
    d.polygon([(4, 0), (9, 7), (4, 15), (0, 7)], fill=OUTLINE)
    d.polygon([(4, 2), (8, 7), (4, 13), (1, 7)], fill=WHITE)
    d.polygon([(4, 4), (7, 7), (4, 11), (2, 7)], fill=(28, 224, 255, 255))
    d.point((4, 7), fill=WHITE)
    tiles["player_edge"] = im

    # threat_edge: vivid crimson-orange warning beacon with white core (off-screen bosses / threats)
    im, d = new_cell()
    d.polygon([(4, 0), (9, 7), (4, 15), (0, 7)], fill=OUTLINE)
    d.polygon([(4, 2), (8, 7), (4, 13), (1, 7)], fill=(255, 198, 56, 255))
    d.polygon([(4, 4), (7, 7), (4, 11), (2, 7)], fill=(238, 34, 42, 255))
    d.rectangle([4, 5, 4, 8], fill=WHITE)
    d.point((4, 10), fill=WHITE)
    tiles["threat_edge"] = im

    # 2x2 boss crest (crowned crimson/gold)
    def draw_boss2(d):
        d.polygon([(2, 8), (5, 2), (10, 7), (14, 2), (17, 8)], fill=(252, 206, 52, 255))
        d.rounded_rectangle([1, 7, 18, 29], radius=5, fill=(24, 8, 12, 255), outline=(252, 204, 56, 255), width=2)
        d.rounded_rectangle([4, 10, 15, 26], radius=3, fill=(218, 32, 42, 255))
        d.rectangle([5, 14, 8, 18], fill=(255, 240, 104, 255))
        d.rectangle([11, 14, 14, 18], fill=(255, 240, 104, 255))
        d.rectangle([7, 21, 12, 24], fill=(28, 8, 12, 255))
        d.rectangle([8, 21, 9, 23], fill=WHITE)
        d.rectangle([10, 21, 11, 23], fill=WHITE)

    # 2x2 megafauna crest (amber/emerald tusked shield)
    def draw_mega2(d):
        d.rounded_rectangle([1, 4, 18, 28], radius=6, fill=(20, 28, 20, 255), outline=(244, 188, 62, 255), width=2)
        d.rounded_rectangle([4, 7, 15, 25], radius=4, fill=(48, 146, 78, 255))
        d.polygon([(3, 22), (6, 15), (7, 22)], fill=(248, 238, 204, 255))
        d.polygon([(16, 22), (13, 15), (12, 22)], fill=(248, 238, 204, 255))
        d.rectangle([6, 12, 8, 15], fill=(255, 238, 144, 255))
        d.rectangle([11, 12, 13, 15], fill=(255, 238, 144, 255))
        d.rectangle([8, 16, 11, 19], fill=(28, 52, 34, 255))

    boss_parts = make_2x2_from_big(draw_boss2)
    mega_parts = make_2x2_from_big(draw_mega2)
    for k, img in zip(("boss2_tl", "boss2_tr", "boss2_bl", "boss2_br"), boss_parts):
        tiles[k] = img
    for k, img in zip(("mega2_tl", "mega2_tr", "mega2_bl", "mega2_br"), mega_parts):
        tiles[k] = img
    return tiles


def make_marker_tiles():
    out = {}
    im, d = new_cell()
    d.polygon([(4, 1), (9, 7), (4, 14), (0, 7)], fill=OUTLINE)
    d.polygon([(4, 3), (8, 7), (4, 12), (1, 7)], fill=(46, 226, 250, 255))
    d.polygon([(4, 5), (6, 7), (4, 10), (3, 7)], fill=(255, 228, 68, 255))
    out["wp"] = im

    im, d = new_cell()
    d.rectangle([0, 4, 9, 12], fill=OUTLINE)
    d.rectangle([1, 5, 8, 10], fill=(218, 70, 232, 255))
    d.rectangle([1, 5, 3, 8], fill=WHITE)
    d.rectangle([1, 10, 8, 11], fill=(138, 86, 52, 255))
    out["spawn"] = im

    im, d = new_cell()
    d.ellipse([0, 2, 9, 11], fill=OUTLINE)
    d.rectangle([2, 9, 7, 13], fill=OUTLINE)
    d.ellipse([1, 3, 8, 10], fill=(232, 190, 252, 255))
    d.rectangle([3, 9, 6, 12], fill=(232, 190, 252, 255))
    d.rectangle([2, 6, 3, 8], fill=(42, 18, 56, 255))
    d.rectangle([6, 6, 7, 8], fill=(42, 18, 56, 255))
    d.point((4, 10), fill=(42, 18, 56, 255))
    out["death"] = im

    im, d = new_cell()
    d.rectangle([4, 1, 5, 14], fill=OUTLINE)
    d.rectangle([0, 7, 9, 8], fill=OUTLINE)
    d.rectangle([4, 2, 5, 13], fill=WHITE)
    d.rectangle([1, 7, 8, 8], fill=WHITE)
    out["cross"] = im

    im, d = new_cell()
    d.ellipse([1, 4, 8, 11], fill=OUTLINE)
    d.ellipse([2, 5, 7, 10], fill=WHITE)
    out["aim"] = im
    return out


FLOOR_RGB = (178, 154, 118)


def make_sonar_tiles():
    base = {}
    # The scanner reads like a drawn map: light is where you can walk, dark is rock, a pale line is the wall between them.
    base["wall_deep"] = make_material_tile((30, 32, 40), 4, "brick", 701)
    base["wall_edge"] = make_material_tile((74, 80, 96), 8, "brick", 702)

    base["open_level"] = make_material_tile(FLOOR_RGB, 7, "smooth", 703)
    # open_step: the same floor with two treads, one block up or down
    im = make_material_tile((132, 112, 84), 7, "smooth", 704)
    d = ImageDraw.Draw(im)
    for y in (4, 11):
        d.rectangle([0, y, GW - 1, y], fill=(96, 80, 58, 255))
        d.rectangle([0, y + 1, GW - 1, y + 1], fill=(158, 136, 104, 255))
    base["open_step"] = im

    # void_drop: a black hole with a red cross-hatch, never to be taken for floor or rock
    im = make_material_tile((10, 8, 12), 2, "smooth", 705)
    d = ImageDraw.Draw(im)
    for k in range(-GH, GW, 8):
        d.line([(k, GH - 1), (k + GH - 1, 0)], fill=(150, 34, 40, 255))
    base["void_drop"] = im

    # lava: volcanic glow with molten yellow core
    im = make_material_tile((248, 88, 20), 22, "wave", 706)
    d = ImageDraw.Draw(im)
    d.rectangle([2, 5, 7, 10], fill=(255, 204, 52, 255))
    d.point((4, 7), fill=(255, 246, 178, 255))
    base["lava"] = im

    base["unknown"] = make_material_tile((16, 17, 22), 2, "smooth", 707)

    # poi_chest: gleaming golden Terraria treasure chest
    im, d = new_cell()
    d.rectangle([0, 0, GW - 1, GH - 1], fill=(*FLOOR_RGB, 255))
    d.rectangle([0, 2, 9, 13], fill=(56, 32, 12, 255))
    d.rectangle([1, 3, 8, 12], fill=(242, 184, 36, 255))
    d.rectangle([1, 3, 8, 5], fill=(255, 232, 112, 255))
    d.rectangle([1, 7, 8, 8], fill=(92, 54, 18, 255))
    d.rectangle([4, 6, 5, 9], fill=WHITE)
    base["poi_chest"] = im

    # poi_spawner: vivid magenta/purple dungeon cage
    im, d = new_cell()
    d.rectangle([0, 0, GW - 1, GH - 1], fill=(28, 14, 36, 255))
    d.rectangle([0, 2, 9, 13], outline=(232, 74, 252, 255), width=2)
    d.line([(4, 2), (4, 13)], fill=(192, 52, 212, 255))
    d.line([(0, 7), (9, 7)], fill=(192, 52, 212, 255))
    d.rectangle([3, 6, 6, 9], fill=(255, 168, 255, 255))
    base["poi_spawner"] = im

    # poi_portal: glowing violet/obsidian portal frame
    im, d = new_cell()
    d.rectangle([0, 0, GW - 1, GH - 1], fill=(16, 10, 24, 255))
    d.rectangle([1, 1, 8, 14], outline=(182, 92, 255, 255), width=2)
    d.rectangle([3, 3, 6, 12], fill=(124, 42, 214, 255))
    d.rectangle([4, 5, 5, 10], fill=(238, 194, 255, 255))
    base["poi_portal"] = im

    # side-slice player & sky tiles
    im, d = new_cell()
    d.rectangle([0, 0, GW - 1, GH - 1], fill=(*FLOOR_RGB, 255))
    d.rectangle([1, 2, 8, 13], fill=OUTLINE)
    d.rectangle([2, 3, 7, 12], fill=(238, 44, 52, 255))
    d.rectangle([2, 6, 7, 8], fill=WHITE)
    d.rectangle([3, 6, 4, 8], fill=(32, 16, 18, 255))
    base["player_head"] = im

    im, d = new_cell()
    d.rectangle([0, 0, GW - 1, GH - 1], fill=(*FLOOR_RGB, 255))
    d.rectangle([1, 1, 8, 14], fill=OUTLINE)
    d.rectangle([2, 2, 7, 13], fill=(212, 32, 42, 255))
    d.rectangle([3, 4, 6, 9], fill=(255, 104, 96, 255))
    base["player_body"] = im

    base["sky"] = make_material_tile((58, 108, 158), 4, "smooth", 709)
    return base


def make_ore_tile(rgb, shape_idx):
    """shape_idx: 0=level full gem, 1=upper half (above), 2=lower half (below)."""
    im, d = new_cell()
    y0, y1 = (0, 15) if shape_idx == 0 else (0, 7) if shape_idx == 1 else (8, 15)
    # Subtle dark rock backing behind off-level half so shape reads clearly
    d.rectangle([0, 0, GW - 1, GH - 1], fill=(24, 28, 38, 255))
    d.rectangle([0, y0, GW - 1, y1], fill=(*tint_rgb(rgb, 0.55), 255))
    d.rectangle([1, y0 + 1, GW - 2, y1 - 1], fill=(*rgb, 255))
    # Bright crystalline gleam
    d.point((2, y0 + 2), fill=WHITE)
    d.point((3, y0 + 2), fill=(*tint_rgb(rgb, 1.3), 255))
    d.point((GW - 3, max(y0 + 1, y1 - 2)), fill=(*tint_rgb(rgb, 1.2), 255))
    if shape_idx == 0:
        d.rectangle([4, 6, 5, 8], fill=WHITE)
    return im


def build_atlas_and_js():
    atlas = Image.new("RGBA", (256, 256), TRANS)
    mat_base = {}
    cur = 0xE200

    # 1. 42 terrain materials x 4 elevation shades (0xE200..0xE2A7)
    for i, (name, rgb, delta, pattern) in enumerate(MATERIALS):
        mat_base[name] = cur
        for s_idx, (factor, shift, mode) in enumerate(SHADE_CFG):
            shaded = tint_rgb(rgb, factor, shift)
            put_tile(atlas, cur, make_material_tile(shaded, delta, pattern, seed=i * 17 + s_idx * 5, mode=mode))
            cur += 1
    assert cur == 0xE2A8, f"Expected 0xE2A8 after terrain, got {hex(cur)}"

    # 2. 8-step Overworld Water Depth Ramp (0xE2A8..0xE2AF) — crisp shallow turquoise foam -> abyssal sapphire
    ow_water_rgbs = [
        (124, 228, 248),
        (92, 196, 242),
        (68, 162, 232),
        (50, 132, 214),
        (38, 104, 192),
        (28, 80, 168),
        (20, 58, 140),
        (14, 40, 112),
    ]
    water_tiles = []
    for i, rgb in enumerate(ow_water_rgbs):
        wt = make_material_tile(rgb, 10 if i > 0 else 8, "wave", 810 + i)
        if i == 0:
            wd = ImageDraw.Draw(wt)
            for fx, fy in ((1, 2), (2, 2), (6, 9), (7, 9), (4, 13)):
                wd.point((fx, fy), fill=(214, 248, 255, 255))
        put_tile(atlas, cur, wt)
        water_tiles.append(cur)
        cur += 1
    assert cur == 0xE2B0

    # 3. 10 1x1 Mob Archetypes (0xE2B0..0xE2B9) + 2x2 Boss & Megafauna (0xE2BA..0xE2C1)
    r_tiles = make_radar_tiles()
    radar = {}
    for k in ("hostile", "creeper", "skeleton", "arthropod", "boss", "pack_fauna",
              "passive", "villager", "aquatic", "player",
              "boss2_tl", "boss2_tr", "boss2_bl", "boss2_br",
              "mega2_tl", "mega2_tr", "mega2_bl", "mega2_br"):
        put_tile(atlas, cur, r_tiles[k])
        radar[k] = cur
        cur += 1
    assert cur == 0xE2C2

    # 4. 5 Navigation Markers (0xE2C2..0xE2C6)
    m_tiles = make_marker_tiles()
    for k in ("wp", "spawn", "death", "cross", "aim"):
        put_tile(atlas, cur, m_tiles[k])
        radar[k] = cur
        cur += 1
    assert cur == 0xE2C7

    # 5. 10 Scanner base & POI tiles (0xE2C7..0xE2D0)
    s_tiles = make_sonar_tiles()
    sonar = {}
    for k in ("wall_deep", "wall_edge", "open_level", "open_step", "void_drop",
              "lava", "unknown", "poi_chest", "poi_spawner", "poi_portal"):
        put_tile(atlas, cur, s_tiles[k])
        sonar[k] = cur
        cur += 1
    assert cur == 0xE2D1

    # 6. 4 Scanner water tiles (0xE2D1..0xE2D4)
    sonar_water = []
    for i, rgb in enumerate([(92, 198, 244), (60, 148, 222), (38, 102, 188), (22, 58, 132)]):
        put_tile(atlas, cur, make_material_tile(rgb, 12, "wave", 720 + i))
        sonar_water.append(cur)
        cur += 1
    assert cur == 0xE2D5

    # 7. 7 Spelunker ore classes x 3 height shapes (0xE2D5..0xE2E9)
    ore_rgbs = [
        (68, 244, 250),   # 0 diamond
        (228, 108, 248),  # 1 ancient_debris
        (52, 240, 108),   # 2 emerald
        (252, 212, 48),   # 3 gold
        (234, 158, 108),  # 4 iron / copper
        (244, 64, 78),    # 5 redstone
        (196, 214, 242),  # 6 common (lapis / coal / quartz)
    ]
    sonar_ores = []
    for rgb in ore_rgbs:
        row = []
        for s_idx in range(3):
            put_tile(atlas, cur, make_ore_tile(rgb, s_idx))
            row.append(cur)
            cur += 1
        sonar_ores.append(row)
    assert cur == 0xE2EA

    # 8. 3 Side-slice tiles (0xE2EA..0xE2EC) + distinct neutral radar dot (0xE2ED)
    for k in ("player_head", "player_body", "sky"):
        put_tile(atlas, cur, s_tiles[k])
        sonar[k] = cur
        cur += 1
    put_tile(atlas, cur, r_tiles["neutral"])
    radar["neutral"] = cur
    cur += 1
    # Stable append-only allocation. Each material family gets rich distinct pixel craft:
    # grass overhangs on earth, dappled foliage on canopy, masonry strata on rock/brick/pale, warm cottage windows on timber.
    faces = {}
    for family, rgb, pattern in (
        ("rock", (102, 106, 120), "brick"), ("earth", (134, 88, 50), "noise"),
        ("timber", (196, 134, 72), "plank"), ("brick", (158, 76, 52), "brick"),
        ("pale", (202, 182, 142), "noise"), ("canopy", (38, 86, 46), "leaf"),
    ):
        faces[family] = [cur, cur + 1]
        for course in range(2):
            color = tint_rgb(rgb, 1.0 if not course else 0.72)
            tile = make_material_tile(color, 16, pattern, cur)
            d = ImageDraw.Draw(tile)
            if family == "earth":
                if course == 0:
                    # Lush grassy overhang lip dripping onto warm stratified soil
                    d.rectangle((0, 0, 9, 2), fill=(92, 168, 56, 255))
                    for gx in (1, 2, 5, 6, 8):
                        d.point((gx, 3), fill=(72, 138, 44, 255))
                    d.line((0, 4, 9, 4), fill=(74, 48, 28, 255))
                    d.line((0, 9, 9, 9), fill=(104, 68, 38, 255))
                else:
                    d.line((0, 0, 9, 0), fill=(96, 62, 34, 255))
                    d.line((0, 14, 9, 15), fill=(58, 36, 20, 255))
            elif family == "canopy":
                for bx, by in ((1, 2), (6, 4), (2, 9), (7, 11)):
                    d.rectangle((bx, by, bx + 1, by + 1), fill=(*tint_rgb(color, 1.32 if not course else 1.12), 255))
                for bx, by in ((4, 6), (0, 13), (8, 13)):
                    d.rectangle((bx, by, bx + 1, by + 1), fill=(*tint_rgb(color, 0.58), 255))
            elif family == "pale":
                d.line((0, 0, 9, 0), fill=(*tint_rgb(color, 1.18), 255))
                d.line((0, 5, 9, 5), fill=(*tint_rgb(color, 0.86), 255))
                d.line((0, 10, 9, 10), fill=(*tint_rgb(color, 0.78), 255))
                d.line((0, 14, 9, 15), fill=(*tint_rgb(color, 0.62), 255))
            elif family == "brick":
                d.line((0, 0, 9, 0), fill=(*tint_rgb(color, 1.16), 255))
                d.line((0, 6, 9, 6), fill=(196, 112, 68, 255) if not course else (128, 62, 42, 255))
                d.line((0, 12, 9, 12), fill=(116, 48, 36, 255))
                d.line((0, 14, 9, 15), fill=(*tint_rgb(color, 0.58), 255))
            elif family == "timber":
                d.line((0, 0, 9, 0), fill=(*tint_rgb(color, 1.2), 255))
                d.rectangle((0, 0, 1, 15), fill=(84, 47, 33, 255))
                d.rectangle((8, 0, 9, 15), fill=(84, 47, 33, 255))
                if course == 0:
                    d.rectangle((3, 4, 6, 9), fill=(69, 42, 30, 255))
                    d.rectangle((4, 5, 5, 8), fill=(252, 208, 106, 255))
                else:
                    d.line((0, 14, 9, 15), fill=(62, 34, 22, 255))
            else:  # rock
                d.line((0, 0, 9, 0), fill=(*tint_rgb(color, 1.22), 255))
                d.line((0, 7, 9, 7), fill=(*tint_rgb(color, 0.72), 255))
                d.line((0, 14, 9, 15), fill=(*tint_rgb(color, 0.56), 255))
            put_tile(atlas, cur, tile)
            cur += 1
    sonar["wall_corner"] = cur
    put_tile(atlas, cur, make_material_tile((50, 54, 66), 6, "brick", 711))
    cur += 1
    for ek in ("player_edge", "threat_edge"):
        put_tile(atlas, cur, r_tiles[ek])
        radar[ek] = cur
        cur += 1

    # 9. Final 3 Diorama 2.5D vertical facade tiles (0xE2FD..0xE2FF)
    diorama = {}
    # 0xE2FD: Waterfall vertical cascade
    wf = Image.new("RGBA", (16, 16), TRANS)
    wpx = wf.load()
    for y in range(GH):
        for x in range(GW):
            streak = 1.0 if x in (1, 2, 5, 8) else (0.55 if x in (3, 6) else 0.0)
            wave = math.sin(y * 0.85 + x * 1.3) * 0.5 + 0.5
            if y <= 1:
                r, g, b = (198, 244, 255) if (x + y) % 2 == 0 else (120, 220, 248)
            elif y >= 13:
                r, g, b = (228, 250, 255) if (x + y) % 2 == 0 else (142, 228, 250)
            elif streak > 0.8 and wave > 0.35:
                r, g, b = (212, 246, 255)
            elif streak > 0.4:
                r, g, b = (78, 186, 238)
            else:
                h = _hash(x, y, 951)
                r, g, b = clamp_rgb(38 + h * 26, 128 + h * 42, 208 + h * 24)
            wpx[x, y] = (r, g, b, 255)
    put_tile(atlas, cur, wf)
    diorama["waterfall"] = cur
    cur += 1

    # 0xE2FE: Lavafall vertical molten cascade
    lf = Image.new("RGBA", (16, 16), TRANS)
    lpx = lf.load()
    for y in range(GH):
        for x in range(GW):
            wave = math.sin(y * 0.7 + x * 1.1) * 0.5 + 0.5
            if x in (3, 4, 5) and wave > 0.25:
                r, g, b = (255, 224, 82) if (x == 4 and wave > 0.55) else (252, 148, 28)
            elif x in (1, 7, 8) and wave > 0.45:
                r, g, b = (242, 92, 22)
            else:
                h = _hash(x, y, 952)
                r, g, b = clamp_rgb(156 + h * 48, 36 + h * 28, 14 + h * 12)
            if y >= 14:
                r, g, b = clamp_rgb(r * 1.15, g * 1.2 + 24, b + 8)
            lpx[x, y] = (r, g, b, 255)
    put_tile(atlas, cur, lf)
    diorama["lavafall"] = cur
    cur += 1

    # 0xE2FF: Neutral canopy-shadow overhang + vertical bark trunk + shaded undergrowth
    tr = Image.new("RGBA", (16, 16), TRANS)
    tpx = tr.load()
    for y in range(GH):
        for x in range(GW):
            h = _hash(x, y, 953)
            if y <= 3 or (y == 4 and x in (0, 1, 2, 7, 8, 9)) or (y == 5 and x in (0, 9)):
                r, g, b = clamp_rgb(28 + h * 14, 38 + h * 18, 34 + h * 14)
            elif 3 <= x <= 6:
                bark = (126, 86, 50) if x == 4 else ((102, 66, 36) if x == 5 else (74, 46, 26))
                r, g, b = clamp_rgb(bark[0] + (h - 0.5) * 18, bark[1] + (h - 0.5) * 14, bark[2] + (h - 0.5) * 10)
                if y == 4:
                    r, g, b = clamp_rgb(r * 0.72, g * 0.72, b * 0.72)
                elif y >= 14:
                    r, g, b = clamp_rgb(r * 0.62, g * 0.62, b * 0.62)
            else:
                r, g, b = clamp_rgb(30 + h * 12, 46 + h * 16, 28 + h * 10)
            tpx[x, y] = (r, g, b, 255)
    put_tile(atlas, cur, tr)
    diorama["trunk"] = cur
    cur += 1

    assert cur == 0xE300, f"Expected full 256-slot atlas (0xE300), got {hex(cur)}"
    assert all(atlas.getpixel((x, y))[3] == 0 for x in range(256) for y in range(256) if x % 16 >= 10)

    # Save glyph_E2.png
    font_dir = RP / "font"
    font_dir.mkdir(parents=True, exist_ok=True)
    atlas.save(font_dir / "glyph_E2.png")

    # Emit QoL_BP/scripts/map_atlas.js
    js_lines = [
        "// Auto-generated by QoL_BP/make_rei_atlas.py — do not edit by hand.",
        "// True-color 10x16 tiles in QoL_RP/font/glyph_E2.png (U+E200..U+E2FF).",
        "",
        "export const MAT_BASE = {",
        *[f"  {k}: 0x{v:04X}," for k, v in mat_base.items()],
        "};",
        "",
        "export function tileFor(mat, shade = 1) {",
        "  const base = MAT_BASE[mat] ?? MAT_BASE.stone;",
        "  const s = shade < 0 ? 0 : shade > 3 ? 3 : shade | 0;",
        "  return String.fromCharCode(base + s);",
        "}",
        "",
        "export const WATER_TILES = [" + ", ".join(f'"\\u{c:04X}"' for c in water_tiles) + "];",
        "",
        "export const FACES = {",
        *[f'  {k}: ["\\u{a:04X}", "\\u{b:04X}"],' for k, (a, b) in faces.items()],
        "};",
        "",
        "export const DIORAMA = {",
        *[f'  {k}: "\\u{v:04X}",' for k, v in diorama.items()],
        "};",
        "",
        "export const RADAR = {",
        *[f'  {k}: "\\u{v:04X}",' for k, v in radar.items()],
        "};",
        "",
        "export const SONAR = {",
        f'  solid: "\\u{sonar["wall_deep"]:04X}",',
        f'  void: "\\u{sonar["void_drop"]:04X}",',
        *[f'  {k}: "\\u{v:04X}",' for k, v in sonar.items()],
        "  water: [" + ", ".join(f'"\\u{c:04X}"' for c in sonar_water) + "],",
        "  ore: [",
        *[f'    [{", ".join(f"\"\\u{c:04X}\"" for c in row)}],' for row in sonar_ores],
        "  ],",
        "};",
        "",
    ]
    (BP / "scripts" / "map_atlas.js").write_text("\n".join(js_lines), encoding="utf-8")
    return atlas, mat_base, water_tiles, radar, sonar, sonar_ores, sonar_water


def _hex_points(cx, cy, r):
    return [(cx + r * math.cos(math.radians(60 * k)), cy + r * math.sin(math.radians(60 * k))) for k in range(6)]


def _in_hex(x, y, cx, cy, r):
    dx, dy = abs(x - cx), abs(y - cy)
    return dy <= r * 0.8660254 and (dx + dy / 1.7320508) <= r


def build_frames_and_arrows():
    """Generate exact-geometry frames aligned to inner opening ratio 68/76=0.895
    across 3 shapes (circ, hex, sq) + huge (256x166) and 3 styles (white, brass, cyan),
    matching translucent dark backdrops, and crisp 16-direction white-outlined crimson arrows.
    """
    ui = RP / "textures" / "ui"
    ui.mkdir(parents=True, exist_ok=True)
    S2 = 256  # 2x supersample for 128x128 square/circ/hex frames
    CX2 = CY2 = 127.5
    R_IN2 = 114.0  # 57/64 = 0.890625 ~ exact 68/76 opening!
    R_OUT2 = 125.0

    # --- 1. Backdrops (strictly clipped inside the inner opening so zero bleed in Borderless mode)
    bg_circ = Image.new("RGBA", (S2, S2), TRANS)
    ImageDraw.Draw(bg_circ).ellipse([CX2 - R_IN2, CY2 - R_IN2, CX2 + R_IN2, CY2 + R_IN2], fill=(12, 16, 22, 178))
    bg_circ.resize((128, 128), Image.LANCZOS).save(ui / "qol_map_bg_circ.png")

    bg_hex = Image.new("RGBA", (S2, S2), TRANS)
    ImageDraw.Draw(bg_hex).polygon(_hex_points(CX2, CY2, R_IN2), fill=(12, 16, 22, 178))
    bg_hex.resize((128, 128), Image.LANCZOS).save(ui / "qol_map_bg_hex.png")

    bg_sq = Image.new("RGBA", (128, 128), TRANS)
    ImageDraw.Draw(bg_sq).rectangle([7, 7, 120, 120], fill=(12, 16, 22, 178))
    bg_sq.save(ui / "qol_map_bg_sq.png")

    bg_huge = Image.new("RGBA", (256, 166), TRANS)
    ImageDraw.Draw(bg_huge).rectangle([9, 9, 246, 156], fill=(12, 16, 22, 185))
    bg_huge.save(ui / "qol_map_bg_huge.png")

    # --- 2. Style 0: Clean White HUD (minimal non-textured 2px white line + 1px dark outer shadow)
    def save_white():
        c = Image.new("RGBA", (S2, S2), TRANS)
        d = ImageDraw.Draw(c)
        d.ellipse([CX2 - R_IN2 - 6, CY2 - R_IN2 - 6, CX2 + R_IN2 + 6, CY2 + R_IN2 + 6], outline=(14, 18, 24, 215), width=6)
        d.ellipse([CX2 - R_IN2 - 3, CY2 - R_IN2 - 3, CX2 + R_IN2 + 3, CY2 + R_IN2 + 3], outline=(248, 250, 252, 255), width=4)
        c.resize((128, 128), Image.LANCZOS).save(ui / "qol_map_frame_circ_white.png")

        h = Image.new("RGBA", (S2, S2), TRANS)
        hd = ImageDraw.Draw(h)
        hd.polygon(_hex_points(CX2, CY2, R_IN2 + 6), outline=(14, 18, 24, 215), width=6)
        hd.polygon(_hex_points(CX2, CY2, R_IN2 + 2.5), outline=(248, 250, 252, 255), width=4)
        h.resize((128, 128), Image.LANCZOS).save(ui / "qol_map_frame_hex_white.png")

        s = Image.new("RGBA", (128, 128), TRANS)
        sd = ImageDraw.Draw(s)
        sd.rectangle([4, 4, 123, 123], outline=(14, 18, 24, 215), width=2)
        sd.rectangle([5, 5, 122, 122], outline=(248, 250, 252, 255), width=2)
        s.save(ui / "qol_map_frame_sq_white.png")

        hg = Image.new("RGBA", (256, 166), TRANS)
        hgd = ImageDraw.Draw(hg)
        hgd.rectangle([6, 6, 249, 159], outline=(14, 18, 24, 215), width=2)
        hgd.rectangle([7, 7, 248, 158], outline=(248, 250, 252, 255), width=2)
        hg.save(ui / "qol_map_frame_huge_white.png")

    # --- 3. Style 1: Forged Iron & Brass (cohesive brushed metallic bezels + rivets + lugs)
    def brass_tone(x, y, cx, cy, base_iron=(92, 98, 110), gold=(206, 164, 86)):
        ang = math.atan2(y - cy, x - cx)
        # Warm lit upper-left, cool slate lower-right
        lit = 0.5 - 0.5 * math.cos(ang + 2.35)
        n = (_hash(int(x), int(y), 919) - 0.5) * 18
        mix = 0.15 + 0.55 * lit
        r = base_iron[0] * (1 - mix) + gold[0] * mix + n
        g = base_iron[1] * (1 - mix) + gold[1] * mix + n
        b = base_iron[2] * (1 - mix) + gold[2] * mix + n
        return (*clamp_rgb(r, g, b), 255)

    def draw_rivet(d, x, y, rad=4):
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(38, 34, 30, 255))
        d.ellipse([x - rad + 1, y - rad + 1, x + rad - 1, y + rad - 1], fill=(224, 188, 108, 255))
        d.point((x - 1, y - 1), fill=(255, 246, 206, 255))

    def save_brass():
        c = Image.new("RGBA", (S2, S2), TRANS)
        px = c.load()
        for y in range(S2):
            for x in range(S2):
                dist = math.hypot(x - CX2, y - CY2)
                if R_IN2 <= dist <= R_OUT2:
                    if dist < R_IN2 + 2.5 or dist > R_OUT2 - 2.5:
                        px[x, y] = (18, 20, 26, 255)
                    else:
                        px[x, y] = brass_tone(x, y, CX2, CY2)
        cd = ImageDraw.Draw(c)
        for lx, ly in ((CX2, 8), (CX2, S2 - 8), (8, CY2), (S2 - 8, CY2)):
            cd.rounded_rectangle([lx - 10, ly - 8, lx + 10, ly + 8], radius=3, fill=(84, 86, 98, 255), outline=(18, 20, 26, 255), width=2)
        for deg in (45, 135, 225, 315):
            rad = math.radians(deg)
            draw_rivet(cd, int(CX2 + math.cos(rad) * 119.5), int(CY2 + math.sin(rad) * 119.5), 4)
        c128 = c.resize((128, 128), Image.LANCZOS)
        c128.save(ui / "qol_map_frame_circ_brass.png")
        c128.save(ui / "qol_map_frame_circ.png")

        h = Image.new("RGBA", (S2, S2), TRANS)
        hpx = h.load()
        for y in range(S2):
            for x in range(S2):
                in_out = _in_hex(x, y, CX2, CY2, R_OUT2)
                in_in = _in_hex(x, y, CX2, CY2, R_IN2)
                if in_out and not in_in:
                    on_edge = not _in_hex(x, y, CX2, CY2, R_OUT2 - 2.5) or _in_hex(x, y, CX2, CY2, R_IN2 + 2.5)
                    hpx[x, y] = (18, 20, 26, 255) if on_edge else brass_tone(x, y, CX2, CY2)
        hd = ImageDraw.Draw(h)
        for vx, vy in _hex_points(CX2, CY2, 119.5):
            draw_rivet(hd, int(vx), int(vy), 4)
        h.resize((128, 128), Image.LANCZOS).save(ui / "qol_map_frame_hex_brass.png")

        s = Image.new("RGBA", (128, 128), TRANS)
        spx = s.load()
        for y in range(128):
            for x in range(128):
                inside_out = 1 <= x <= 126 and 1 <= y <= 126
                inside_in = 7 <= x <= 120 and 7 <= y <= 120
                if inside_out and not inside_in:
                    edge = x in (1, 6, 121, 126) or y in (1, 6, 121, 126)
                    spx[x, y] = (18, 20, 26, 255) if edge else brass_tone(x, y, 63.5, 63.5)
        sd = ImageDraw.Draw(s)
        for rx, ry in ((4, 4), (123, 4), (4, 123), (123, 123)):
            draw_rivet(sd, rx, ry, 1)
        s.save(ui / "qol_map_frame_sq_brass.png")
        s.save(ui / "qol_map_frame_sq.png")

        hg = Image.new("RGBA", (256, 166), TRANS)
        hgpx = hg.load()
        for y in range(166):
            for x in range(256):
                inside_out = 2 <= x <= 253 and 2 <= y <= 163
                inside_in = 9 <= x <= 246 and 9 <= y <= 156
                if inside_out and not inside_in:
                    edge = x in (2, 8, 247, 253) or y in (2, 8, 157, 163)
                    hgpx[x, y] = (18, 20, 26, 255) if edge else brass_tone(x, y, 127.5, 82.5)
        hgd = ImageDraw.Draw(hg)
        for rx, ry in ((5, 5), (250, 5), (5, 160), (250, 160), (127, 5), (127, 160)):
            draw_rivet(hgd, rx, ry, 2)
        hg.save(ui / "qol_map_frame_huge_brass.png")
        hg.save(ui / "qol_map_frame_huge.png")

    # --- 4. Style 2: Tactical Slate & Glowing Cyan
    def save_cyan():
        SLATE = (22, 30, 44, 245)
        DARK = (10, 14, 22, 255)
        RIM = (42, 118, 148, 255)
        CYAN = (56, 232, 255, 255)

        c = Image.new("RGBA", (S2, S2), TRANS)
        d = ImageDraw.Draw(c)
        d.ellipse([CX2 - R_OUT2 + 2, CY2 - R_OUT2 + 2, CX2 + R_OUT2 - 2, CY2 + R_OUT2 - 2], outline=SLATE, width=10)
        d.ellipse([CX2 - R_OUT2 + 2, CY2 - R_OUT2 + 2, CX2 + R_OUT2 - 2, CY2 + R_OUT2 - 2], outline=DARK, width=2)
        d.ellipse([CX2 - R_IN2 - 2, CY2 - R_IN2 - 2, CX2 + R_IN2 + 2, CY2 + R_IN2 + 2], outline=RIM, width=3)
        for st in (25, 115, 205, 295):
            d.arc([CX2 - R_OUT2 + 4, CY2 - R_OUT2 + 4, CX2 + R_OUT2 - 4, CY2 + R_OUT2 - 4], start=st, end=st + 40, fill=CYAN, width=5)
        c.resize((128, 128), Image.LANCZOS).save(ui / "qol_map_frame_circ_cyan.png")

        h = Image.new("RGBA", (S2, S2), TRANS)
        hd = ImageDraw.Draw(h)
        hd.polygon(_hex_points(CX2, CY2, R_OUT2 - 2), outline=SLATE, width=10)
        hd.polygon(_hex_points(CX2, CY2, R_IN2 + 1), outline=RIM, width=3)
        pts = _hex_points(CX2, CY2, R_OUT2 - 4)
        for k, (vx, vy) in enumerate(pts):
            nx, ny = pts[(k + 1) % 6]
            px_, py_ = pts[(k - 1) % 6]
            hd.line([(vx, vy), (vx + (nx - vx) * 0.2, vy + (ny - vy) * 0.2)], fill=CYAN, width=5)
            hd.line([(vx, vy), (vx + (px_ - vx) * 0.2, vy + (py_ - vy) * 0.2)], fill=CYAN, width=5)
        h.resize((128, 128), Image.LANCZOS).save(ui / "qol_map_frame_hex_cyan.png")

        s = Image.new("RGBA", (128, 128), TRANS)
        sd = ImageDraw.Draw(s)
        sd.rectangle([3, 3, 124, 124], outline=SLATE, width=4)
        sd.rectangle([2, 2, 125, 125], outline=DARK, width=1)
        sd.rectangle([6, 6, 121, 121], outline=RIM, width=1)
        for cx0, cy0, dx, dy in ((3, 3, 18, 18), (124, 3, -18, 18), (3, 124, 18, -18), (124, 124, -18, -18)):
            sd.line([(cx0, cy0), (cx0 + dx, cy0)], fill=CYAN, width=3)
            sd.line([(cx0, cy0), (cx0, cy0 + dy)], fill=CYAN, width=3)
        s.save(ui / "qol_map_frame_sq_cyan.png")

        hg = Image.new("RGBA", (256, 166), TRANS)
        hgd = ImageDraw.Draw(hg)
        hgd.rectangle([4, 4, 251, 161], outline=SLATE, width=5)
        hgd.rectangle([3, 3, 252, 162], outline=DARK, width=1)
        hgd.rectangle([8, 8, 247, 157], outline=RIM, width=1)
        for cx0, cy0, dx, dy in ((4, 4, 26, 22), (251, 4, -26, 22), (4, 161, 26, -22), (251, 161, -26, -22)):
            hgd.line([(cx0, cy0), (cx0 + dx, cy0)], fill=CYAN, width=3)
            hgd.line([(cx0, cy0), (cx0, cy0 + dy)], fill=CYAN, width=3)
        hg.save(ui / "qol_map_frame_huge_cyan.png")

    save_white()
    save_brass()
    save_cyan()

    # --- 5. Razor-sharp high-contrast crimson + pure-white inner outline + dark shadow 16-dir arrows
    # Convention: index 0 = South (down, yaw=0), 4 = West (left, yaw=90), 8 = North (up, yaw=180), 12 = East (right, yaw=270).
    base = Image.new("RGBA", (128, 128), TRANS)
    bd = ImageDraw.Draw(base)
    bd.polygon([(64, 114), (20, 20), (64, 46), (108, 20)], fill=(12, 14, 18, 255))
    bd.polygon([(64, 106), (28, 28), (64, 52), (100, 28)], fill=(255, 255, 255, 255))
    bd.polygon([(64, 96), (38, 38), (64, 58), (90, 38)], fill=(239, 38, 56, 255))
    bd.polygon([(64, 96), (38, 38), (64, 58)], fill=(255, 107, 116, 255))

    for i in range(16):
        rot = base.rotate(-(i * 22.5), resample=Image.BICUBIC, expand=False)
        out = rot.resize((32, 32), Image.LANCZOS)
        px = out.load()
        for y in range(32):
            for x in range(32):
                r, g, b, a = px[x, y]
                px[x, y] = (r, g, b, 255 if a >= 96 else 0)
        out.save(ui / f"qol_map_arrow_{i:02d}.png")

    # --- 6. 16-frame animated pixel-art brass pocket compass (48x48 RGBA, 2x supersampled)
    # Convention matches arrowIndex: 0=South (red tip down), 4=West (left), 8=North (up -> red N), 12=East (right).
    S_C = 96
    ccx, ccy = 48.0, 52.0
    dial = Image.new("RGBA", (S_C, S_C), TRANS)
    dd = ImageDraw.Draw(dial)
    # Top suspension ring
    dd.ellipse([38, 2, 58, 22], outline=(18, 20, 26, 255), width=6)
    dd.ellipse([40, 4, 56, 20], outline=(218, 174, 82, 255), width=3)
    dd.rectangle([42, 14, 54, 21], fill=(176, 134, 52, 255), outline=(18, 20, 26, 255), width=2)
    # Outer metallic casing & midnight-navy face
    dpx = dial.load()
    for y in range(S_C):
        for x in range(S_C):
            dist = math.hypot(x - ccx, y - ccy)
            if 33.0 <= dist <= 41.5:
                if dist < 35.0 or dist > 39.8:
                    dpx[x, y] = (18, 20, 26, 255)
                else:
                    dpx[x, y] = brass_tone(x, y, ccx, ccy, base_iron=(128, 96, 48), gold=(240, 200, 102))
            elif dist < 33.0:
                dpx[x, y] = (16, 24, 38, 255)
    # Inner faint compass ring + glass highlight arc
    dd.ellipse([ccx - 28, ccy - 28, ccx + 28, ccy + 28], outline=(36, 52, 74, 255), width=2)
    dd.arc([ccx - 29, ccy - 29, ccx + 29, ccy + 29], start=205, end=255, fill=(104, 152, 198, 140), width=3)
    # Minor 45° ticks
    for deg in (45, 135, 225, 315):
        rad = math.radians(deg)
        dd.line([
            (ccx + math.cos(rad) * 24, ccy + math.sin(rad) * 24),
            (ccx + math.cos(rad) * 29, ccy + math.sin(rad) * 29),
        ], fill=(138, 152, 174, 255), width=2)
    # Cardinal ticks: vivid crimson N at top (12 o'clock), warm gold E/S/W
    dd.rectangle([45, 21, 51, 29], fill=(242, 48, 64, 255), outline=(18, 10, 12, 255), width=1)
    dd.rectangle([46, 75, 50, 81], fill=(224, 192, 104, 255))
    dd.rectangle([19, 50, 25, 54], fill=(224, 192, 104, 255))
    dd.rectangle([71, 50, 77, 54], fill=(224, 192, 104, 255))

    # Needle drawn on square canvas centered at (ccx, ccy), red tip pointing SOUTH (down) for i=0
    needle_base = Image.new("RGBA", (S_C, S_C), TRANS)
    nd = ImageDraw.Draw(needle_base)
    # Outer obsidian outline
    nd.polygon([(ccx, ccy + 26), (ccx - 8, ccy), (ccx, ccy - 24), (ccx + 8, ccy)], fill=(12, 14, 20, 255))
    # Vivid crimson South-pointing tip (rotates clockwise with -(i * 22.5))
    nd.polygon([(ccx, ccy + 22), (ccx - 5.5, ccy), (ccx + 5.5, ccy)], fill=(242, 44, 61, 255))
    nd.polygon([(ccx, ccy + 22), (ccx - 5.5, ccy), (ccx, ccy)], fill=(255, 110, 118, 255))
    # Cool silver-white opposite tail
    nd.polygon([(ccx, ccy - 20), (ccx - 5.5, ccy), (ccx + 5.5, ccy)], fill=(216, 228, 242, 255))
    nd.polygon([(ccx, ccy - 20), (ccx - 5.5, ccy), (ccx, ccy)], fill=(246, 250, 255, 255))

    for i in range(16):
        frame = dial.copy()
        nrot = needle_base.rotate(-(i * 22.5), resample=Image.BICUBIC, center=(ccx, ccy))
        frame.alpha_composite(nrot)
        fd = ImageDraw.Draw(frame)
        # Golden center rivet pin
        fd.ellipse([ccx - 4, ccy - 4, ccx + 4, ccy + 4], fill=(18, 20, 26, 255))
        fd.ellipse([ccx - 2.5, ccy - 2.5, ccx + 2.5, ccy + 2.5], fill=(248, 214, 112, 255))
        out = frame.resize((48, 48), Image.LANCZOS)
        opx = out.load()
        for y in range(48):
            for x in range(48):
                r, g, b, a = opx[x, y]
                opx[x, y] = (r, g, b, 255 if a >= 100 else 0)
        out.save(ui / f"qol_compass_{i:02d}.png")


def build_preview(atlas, mat_base, water_tiles, radar, sonar, sonar_ores, sonar_water):
    PREVIEW_OUT.parent.mkdir(parents=True, exist_ok=True)
    W, H = 1080, 1272
    canvas = Image.new("RGBA", (W, H), (12, 19, 28, 255))
    cd = ImageDraw.Draw(canvas)
    def font(size, bold=False):
        for path in ("/System/Library/Fonts/Supplemental/Arial" + (" Bold" if bold else "") + ".ttf",
                     "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
        return ImageFont.load_default(size=size)

    ice, dim, gold = (115, 225, 228), (164, 186, 208), (248, 191, 102)
    cd.text((48, 37), "Field atlas", fill=WHITE, font=font(32, True), anchor="lm")
    cd.text((1032, 38), "MINIMAP    /    2.58.0     +     SIMULATED HUD", fill=dim, font=font(15, True), anchor="rm")
    cd.line((48, 72, 1032, 72), fill=(56, 76, 96))

    ui = RP / "textures" / "ui"
    frame_sq = Image.open(ui / "qol_map_frame_sq.png").convert("RGBA")
    frame_circ = Image.open(ui / "qol_map_frame_circ.png").convert("RGBA")
    bg_sq = Image.open(ui / "qol_map_bg_sq.png").convert("RGBA")
    bg_circ = Image.open(ui / "qol_map_bg_circ.png").convert("RGBA")
    arrow_ne = Image.open(ui / "qol_map_arrow_10.png").convert("RGBA")

    def sample(code: int) -> Image.Image:
        idx = code - 0xE200
        cx, cy = (idx % 16) * 16, (idx // 16) * 16
        return atlas.crop((cx, cy, cx + GW, cy + GH))

    def paint_grid(grid, cell):
        n_r = len(grid)
        n_c = len(grid[0])
        img = Image.new("RGBA", (n_c * cell, n_r * cell), TRANS)
        for r in range(n_r):
            for c in range(n_c):
                code = grid[r][c]
                if code is not None:
                    img.alpha_composite(sample(code).resize((cell, cell), Image.NEAREST), (c * cell, r * cell))
        return img

    n, cell = 37, 10
    sz = n * cell
    hc = n // 2

    def panel(index, title, caption, grid, circle=False, arrow=True):
        cx = (282, 798)[index % 2]
        cy = 326 + 510 * (index // 2)
        tint = ice if index % 2 == 0 else gold
        cd.text((cx, cy - 221), title, fill=WHITE, font=font(21, True), anchor="mm")
        cd.text((cx, cy + 218), caption, fill=tint, font=font(16, True), anchor="mm")
        bg, rim = (bg_circ, frame_circ) if circle else (bg_sq, frame_sq)
        size = sz + 30
        xy = (cx - size // 2, cy - size // 2)
        canvas.alpha_composite(bg.resize((size, size), Image.NEAREST), xy)
        canvas.alpha_composite(paint_grid(grid, cell), (cx - sz // 2, cy - sz // 2))
        canvas.alpha_composite(rim.resize((size, size), Image.NEAREST), xy)
        if arrow:
            canvas.alpha_composite(arrow_ne.resize((56, 56), Image.NEAREST), (cx - 28, cy - 28))

    # Feed the synthetic height field to the game's actual painter, not a second
    # approximation of the projection. No Bedrock server or resource downloads.
    def landscape(zoom):
        samples = []
        for r in range(n):
            line = []
            for c in range(n):
                river = abs(c - (11 + 3.2 * math.sin(r * .27) if zoom == 1 else 17 + 7 * math.sin(r * .18)))
                height = round(1.7 * math.sin(c * .28) + 1.4 * math.cos(r * .24))
                mat = "grass"
                if c < 10 and r < 15:
                    height += 6 if r < 12 else 3
                    mat = "snow" if r < 10 else "stone"
                if c > 24 and r > 20:
                    height += 6 if c > 27 else 3
                    mat = "orange_terracotta" if r < 26 else "red_terracotta"
                if c > 14 and r < 17:
                    height = 2 if r > 13 else 4
                if zoom == 4 and c > 21 and r < 19:
                    mat = "sand" if c < 28 else "red_sand"
                if zoom == 4 and 3 < c < 15 and 15 < r < 33:
                    mat = "leaves_oak" if (r + c) % 4 else "leaves_spruce"
                    height += 4
                wet = river < 3.8
                if wet or river < 4.7:
                    height, mat = (-3 if wet else -1), "sand"
                if zoom == 1:
                    if 15 <= c <= 25 and r in (16, 17) or c in (21, 22) and 12 <= r < 23:
                        mat = "path"
                    if 17 <= c <= 25 and 8 <= r <= 13:
                        height, mat = 10 - abs(10 - r), "roof_red"
                    if 6 <= c <= 17 and r in (21, 22):
                        wet, height, mat = False, 1, "wood_oak"
                    for tx, tz, tree in ((28, 13, "cherry"), (31, 16, "cherry"), (22, 27, "oak"),
                                         (19, 29, "oak"), (6, 17, "spruce"), (8, 20, "spruce")):
                        d = math.hypot(c - tx, r - tz)
                        if d < 2.4:
                            wet, mat, height = False, "leaves_" + tree, 7 - int(1.5 * d)
                line.append(dict(y=height, mat=mat, water=wet, depth=max(1, min(8, int((4 - river) * 2.3)))))
            samples.append(line)
        program = f"""import {{ paintRelief }} from './scripts/map_relief.js';
import {{ readFileSync }} from 'node:fs';
const result = paintRelief(JSON.parse(readFileSync(0, 'utf8')), {zoom}, {str(zoom == 1).lower()});
console.log(JSON.stringify(result.grid.map(row => row.map(cell => cell[1].charCodeAt(0)))));"""
        return json.loads(subprocess.check_output(["node", "--input-type=module", "-e", program],
                                                  cwd=BP, input=json.dumps(samples), text=True))

    g1 = landscape(1)
    for name, c, r in (("creeper", 8, 18), ("skeleton", 9, 25), ("arthropod", 27, 27),
                       ("villager", 22, 15), ("passive", 15, 29), ("pack_fauna", 26, 18),
                       ("wp", 29, 19), ("spawn", 6, 22), ("aquatic", 14, 27)):
        g1[r][c] = radar[name]
    for r in range(n):
        for c in range(n):
            if math.hypot(c - hc, r - hc) > hc - 0.15:
                g1[r][c] = None
    panel(0, "01    Oblique surface   /   1x", "2.5D    ·    Village terraces and riverbed", g1, True)
    panel(1, "02    Top-down surface   /   4x", "2D    ·    Wide terrain and cast shadows", landscape(4))

    # --- Panel 3: Square Terraria Underground Scanner (cave outline + Spelunker ores + POIs)
    open_mask = [[False] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            tunnel = abs((r - 18) - math.sin(c * 0.24) * 5.0) < 2.2
            room = (c - 11) ** 2 + (r - 10) ** 2 < 26
            room2 = (c - 27) ** 2 + (r - 26) ** 2 < 22
            pit = (c - 26) ** 2 + (r - 10) ** 2 < 14
            open_mask[r][c] = tunnel or room or room2 or pit
    g2 = [[sonar["wall_deep"]] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            if open_mask[r][c]:
                if (c - 26) ** 2 + (r - 10) ** 2 < 14:
                    g2[r][c] = sonar["void_drop"]
                elif (c - 11) ** 2 + (r - 10) ** 2 < 9:
                    g2[r][c] = sonar["lava"]
                elif (c - 27) ** 2 + (r - 26) ** 2 < 9:
                    g2[r][c] = sonar_water[1]
                elif ((r + c) % 7 == 0):
                    g2[r][c] = sonar["open_step"]
                else:
                    g2[r][c] = sonar["open_level"]
            else:
                adj = any(0 <= r + dr < n and 0 <= c + dc < n and open_mask[r + dr][c + dc]
                          for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                if adj:
                    g2[r][c] = sonar["wall_edge"]
    def corners(grid, carved):
        for r in range(n):
            for c in range(n):
                if grid[r][c] != sonar["wall_deep"]:
                    continue
                if any(0 <= r + dr < n and 0 <= c + dc < n and carved[r + dr][c + dc]
                       for dr in (-1, 1) for dc in (-1, 1)):
                    grid[r][c] = sonar["wall_corner"]

    corners(g2, open_mask)
    # glowing ores + POIs
    for cls, sh, oc, orow in ((0, 0, 20, 12), (0, 1, 22, 13), (1, 0, 7, 26), (2, 0, 15, 29),
                              (3, 2, 16, 15), (4, 0, 5, 16), (5, 0, 30, 18), (6, 0, 32, 8)):
        g2[orow][oc] = sonar_ores[cls][sh]
    g2[10][7] = sonar["poi_chest"]
    g2[26][30] = sonar["poi_spawner"]
    g2[22][8] = sonar["poi_portal"]
    g2[18][18] = sonar["open_level"]

    panel(2, "03    Underground Scanner", "Metal Detector    /    Portal    11m SW", g2)

    # --- Panel 4: Terraria Crouch Side Slice
    g3 = [[sonar["sky"]] * n for _ in range(n)]
    surf = [int(10 + math.sin(c * 0.22) * 2.5) for c in range(n)]
    cave_open = [[False] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            if r > surf[c] + 5:
                cav = abs((r - 24) - math.sin(c * 0.25) * 2.6) < 2.2 or ((c - 18) ** 2 + (r - 18) ** 2 < 10)
                cave_open[r][c] = cav
    for r in range(n):
        for c in range(n):
            if r < surf[c]:
                g3[r][c] = sonar["sky"]
                if c in (7, 8, 9, 27, 28, 29) and r in (surf[c] - 4, surf[c] - 3):
                    g3[r][c] = mat_base["leaves_oak"] + (0 if r == surf[c] - 4 else 2)
                if c in (8, 28) and r in (surf[c] - 2, surf[c] - 1):
                    g3[r][c] = mat_base["wood_oak"] + 1
            elif r == surf[c]:
                g3[r][c] = mat_base["grass"] + (0 if c > 0 and surf[c] < surf[c - 1] else 1)
            elif r <= surf[c] + 3:
                g3[r][c] = mat_base["dirt"] + 1
            elif cave_open[r][c]:
                g3[r][c] = sonar["lava"] if r >= 25 and c > 24 else sonar["open_level"]
            else:
                adj = any(0 <= r + dr < n and 0 <= c + dc < n and cave_open[r + dr][c + dc]
                          for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                g3[r][c] = sonar["wall_edge"] if adj else sonar["wall_deep"]
    corners(g3, cave_open)
    g3[30][12] = sonar_ores[0][0]
    g3[22][24] = sonar_ores[3][0]
    g3[19][5] = sonar_ores[4][0]
    g3[30][30] = sonar_ores[1][0]
    g3[24][10] = sonar["poi_chest"]
    g3[17][18] = sonar["player_head"]
    g3[18][18] = sonar["player_body"]

    panel(3, "04    Crouch side slice", "Forward  <    ·    Y 42    ·    >  Back", g3, arrow=False)

    cd.line((48, 1096, 1032, 1096), fill=(56, 76, 96))
    cd.text((48, 1128), "glyph_E2.png    /    256 of 256 tiles", fill=WHITE, font=font(18, True), anchor="lm")
    cd.text((1032, 1128), "10 × 16 INK    ·    6 CLEAR COLUMNS", fill=dim, font=font(14, True), anchor="rm")
    for i in range(256):
        x, y = 60 + (i % 64) * 15, 1158 + (i // 64) * 20
        canvas.alpha_composite(sample(0xE200 + i).resize((14, 18), Image.NEAREST), (x, y))
    canvas.save(PREVIEW_OUT)


def build_zoom_fullmap_preview(atlas, radar):
    out_env = os.environ.get("QOL_ZOOM_PREVIEW_OUT")
    if not out_env:
        return
    out_path = Path(out_env)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    W, H = 1280, 940
    canvas = Image.new("RGBA", (W, H), (12, 19, 28, 255))
    cd = ImageDraw.Draw(canvas)

    def font(size, bold=False):
        for path in ("/System/Library/Fonts/Supplemental/Arial" + (" Bold" if bold else "") + ".ttf",
                     "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
        return ImageFont.load_default(size=size)

    ice, dim, gold = (115, 225, 228), (164, 186, 208), (248, 191, 102)
    cd.text((40, 34), "Zoom & Fullmap Matrix", fill=WHITE, font=font(30, True), anchor="lm")
    cd.text((1240, 34), "2.5D AT 1x–2x   /   2D + SHADOWS AT 3x–4x   /   SIMULATED", fill=dim, font=font(14, True), anchor="rm")
    cd.line((40, 62, 1240, 62), fill=(56, 76, 96))

    ui = RP / "textures" / "ui"
    frame_circ = Image.open(ui / "qol_map_frame_circ.png").convert("RGBA")
    bg_circ = Image.open(ui / "qol_map_bg_circ.png").convert("RGBA")
    frame_huge = Image.open(ui / "qol_map_frame_huge.png").convert("RGBA")
    bg_huge = Image.open(ui / "qol_map_bg_huge.png").convert("RGBA")
    arrow_ne = Image.open(ui / "qol_map_arrow_10.png").convert("RGBA")

    def sample(code: int) -> Image.Image:
        idx = code - 0xE200
        cx, cy = (idx % 16) * 16, (idx // 16) * 16
        return atlas.crop((cx, cy, cx + GW, cy + GH))

    def paint_grid(grid, cell):
        nr, nc = len(grid), len(grid[0])
        img = Image.new("RGBA", (nc * cell, nr * cell), TRANS)
        for r in range(nr):
            for c in range(nc):
                code = grid[r][c]
                if code is not None:
                    img.alpha_composite(sample(code).resize((cell, cell), Image.NEAREST), (c * cell, r * cell))
        return img

    # Single shared continuous synthetic world scene queried at any stride
    def world_sample(wx, wz):
        river = abs(wx - (8 * math.sin(wz * 0.06) - 6))
        height = round(2.2 * math.sin(wx * 0.08) + 2.0 * math.cos(wz * 0.07))
        mat = "grass"
        # Snowy alpine ridge (NW)
        if wx < -18 and wz < -12:
            height += 11 if (wx < -30 and wz < -24) else 6
            mat = "snow" if height >= 7 else "stone"
        # Mesa canyon plateau (SE)
        if wx > 20 and wz > 12:
            height += 9 if (wx > 34 and wz > 22) else 5
            mat = "orange_terracotta" if (wz // 6) % 2 == 0 else "red_terracotta"
        # Desert dune pocket (NE far)
        if wx > 28 and wz < -16:
            mat = "sand" if wx < 56 else "red_sand"
            height += 3 if wx > 44 else 0
        # Spruce/Oak woods (SW)
        if wx < -16 and wz > 12:
            mat = "leaves_spruce" if (wx + wz) % 3 == 0 else "leaves_oak"
            height += 4
        # Continuous meandering river
        wet = river < 4.5
        if wet or river < 6.0:
            height, mat = (-4 if wet else -1), "sand"
        # Village center terrace (near 0,0 so visible across every zoom)
        if 4 <= wx <= 20 and -10 <= wz <= -2:
            height, mat = 10 - abs(-6 - wz), "roof_red"
        if 2 <= wx <= 18 and -1 <= wz <= 2:
            height, mat = 2, "path"
        if -1 <= wx <= 1 and -14 <= wz <= 14:
            height, mat = 2, "path"
        # Wooden bridge crossing river
        if -14 <= wx <= 2 and 4 <= wz <= 7:
            wet, height, mat = False, 1, "wood_oak"
        # Cherry blossom grove just east of village
        for tx, tz in ((24, -4), (29, -8), (22, 4)):
            d = math.hypot(wx - tx, wz - tz)
            if d < 3.6:
                wet, mat, height = False, "leaves_cherry", 8 - int(d)
        # Tall oak & birch landmark trees
        for tx, tz, kind in ((-10, -8, "leaves_oak"), (-6, 14, "leaves_birch")):
            d = math.hypot(wx - tx, wz - tz)
            if d < 3.2:
                wet, mat, height = False, kind, 7 - int(d)
        return dict(y=height, mat=mat, water=wet, depth=max(1, min(8, int((4.6 - river) * 1.9))))

    def render_view(cols, rows, zoom, raised):
        hc, hr = cols // 2, rows // 2
        samples = [[world_sample((c - hc) * zoom, (r - hr) * zoom) for c in range(cols)] for r in range(rows)]
        program = f"""import {{ paintRelief }} from './scripts/map_relief.js';
import {{ readFileSync }} from 'node:fs';
const result = paintRelief(JSON.parse(readFileSync(0, 'utf8')), {zoom}, {str(raised).lower()});
console.log(JSON.stringify(result.grid.map(row => row.map(cell => cell[1].charCodeAt(0)))));"""
        return json.loads(subprocess.check_output(["node", "--input-type=module", "-e", program],
                                                  cwd=BP, input=json.dumps(samples), text=True))

    # Row 1: 4 circular 37x37 zooms (1x, 2x, 3x, 4x)
    cell_m = 6
    sz_m = 37 * cell_m
    for idx, (z, raised, label, sub) in enumerate((
        (1, True,  "1x  ·  2.5D Oblique", "37×37 blocks"),
        (2, True,  "2x  ·  2.5D Tuned",   "74×74 blocks (step=3)"),
        (3, False, "3x  ·  2D Shadows",   "111×111 blocks"),
        (4, False, "4x  ·  2D Regional",  "148×148 blocks"),
    )):
        cx = 165 + idx * 316
        cy = 230
        g = render_view(37, 37, z, raised)
        hc = 18
        for r in range(37):
            for c in range(37):
                if math.hypot(c - hc, r - hc) > hc + 0.25:
                    g[r][c] = None
        frame_sz = sz_m + 30
        xy = (cx - frame_sz // 2, cy - frame_sz // 2)
        canvas.alpha_composite(bg_circ.resize((frame_sz, frame_sz), Image.NEAREST), xy)
        canvas.alpha_composite(paint_grid(g, cell_m), (cx - sz_m // 2, cy - sz_m // 2))
        canvas.alpha_composite(frame_circ.resize((frame_sz, frame_sz), Image.NEAREST), xy)
        canvas.alpha_composite(arrow_ne.resize((36, 36), Image.NEAREST), (cx - 18, cy - 18))
        cd.text((cx, 92), label, fill=WHITE, font=font(17, True), anchor="mm")
        cd.text((cx, 372), sub, fill=ice if raised else gold, font=font(13, True), anchor="mm")

    cd.line((40, 412, 1240, 412), fill=(56, 76, 96))

    # Row 2: Two Fullmap 81x51 views (1x 2.5D and 4x 2D) with dedicated 3:2 ornate brass frame
    cell_h = 6
    gw_h, gh_h = 81 * cell_h, 51 * cell_h
    fw_h, fh_h = gw_h + 44, gh_h + 44
    for idx, (z, raised, label, bar_txt) in enumerate((
        (1, True,  "Fullmap 81×51  ·  1x  2.5D", "0, 64, 0  NE  ·  Surface 2.5D  ·  81×51 blocks"),
        (4, False, "Fullmap 81×51  ·  4x  2D Regional", "0, 64, 0  NE  4x  ·  Surface 2D  ·  324×204 blocks"),
    )):
        cx = 330 + idx * 620
        cy = 636
        g = render_view(81, 51, z, raised)
        xy = (cx - fw_h // 2, cy - fh_h // 2)
        canvas.alpha_composite(bg_huge.resize((fw_h, fh_h), Image.NEAREST), xy)
        canvas.alpha_composite(paint_grid(g, cell_h), (cx - gw_h // 2, cy - gh_h // 2))
        canvas.alpha_composite(frame_huge.resize((fw_h, fh_h), Image.NEAREST), xy)
        canvas.alpha_composite(arrow_ne.resize((44, 44), Image.NEAREST), (cx - 22, cy - 22))
        cd.text((cx, 440), label, fill=WHITE, font=font(19, True), anchor="mm")
        cd.text((cx, 846), bar_txt, fill=ice if raised else gold, font=font(14, True), anchor="mm")

    cd.text((W // 2, 902), "Rendered directly through QoL_BP/scripts/map_relief.js + Nano Banana bezels & ruby compass arrow", fill=dim, font=font(13), anchor="mm")
    canvas.convert("RGB").save(out_path)


def main():
    out = build_atlas_and_js()
    if "--skip-frames" not in sys.argv:
        build_frames_and_arrows()
    build_preview(*out[:1], *out[1:])
    build_zoom_fullmap_preview(out[0], out[3])
    print(f"Generated glyph_E2.png ({len(MATERIALS)} materials x 4 shades + 8 water + 10 radar + 2 edge + 2x2 boss/mega + Terraria scanner + 7x3 ores + 12 faces + corner + 3 diorama; 256/256 slots), frames (white/brass/cyan x circ/hex/sq/huge), arrows, 16 compass frames, map_atlas.js & previews.")


if __name__ == "__main__":
    main()
