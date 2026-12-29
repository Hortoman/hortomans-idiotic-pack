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

# 4 cartographic elevation shades with warm-sun / cool-shadow shifts & edge bevels
SHADE_CFG = (
    (1.22, (10, 7, -3),  "sun"),     # 0: sunlit rise / ridge (+22% warm + 1px bright top-left bevel)
    (1.00, (0, 0, 0),    "flat"),    # 1: flat plateau
    (0.80, (-8, -4, 6),  "shade"),   # 2: gentle cool shadow
    (0.62, (-12, -8, 10), "cliff"),  # 3: steep cliff drop (-38% cool + 2px dark top/left contour)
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
            if mode == "sun" and (y == 0 or x == 0):
                r, g, b = clamp_rgb(r + 28, g + 26, b + 16)
            elif mode == "cliff" and (y <= 1 or x == 0):
                r, g, b = clamp_rgb(r * 0.55, g * 0.58, b * 0.66)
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


def make_sonar_tiles():
    base = {}
    base["wall_deep"] = make_material_tile((46, 50, 58), 6, "brick", 701)

    # wall_edge: bright cyan-rimmed cave outline so corridors pop like Terraria
    im = make_material_tile((82, 142, 166), 10, "noise", 702)
    px = im.load()
    for y in range(GH):
        for x in range(GW):
            if y in (0, 15) or x in (0, 9):
                px[x, y] = (176, 212, 232, 255)
    base["wall_edge"] = im

    base["open_level"] = make_material_tile((22, 28, 42), 4, "smooth", 703)
    base["open_step"] = make_material_tile((14, 18, 30), 3, "smooth", 704)

    im = make_material_tile((7, 7, 11), 2, "smooth", 705)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, GW - 1, 0], fill=(42, 16, 20, 255))
    d.rectangle([0, GH - 1, GW - 1, GH - 1], fill=(42, 16, 20, 255))
    base["void_drop"] = im

    # lava: volcanic glow with molten yellow core
    im = make_material_tile((248, 88, 20), 22, "wave", 706)
    d = ImageDraw.Draw(im)
    d.rectangle([2, 5, 7, 10], fill=(255, 204, 52, 255))
    d.point((4, 7), fill=(255, 246, 178, 255))
    base["lava"] = im

    base["unknown"] = make_material_tile((34, 36, 44), 6, "noise", 707)

    # poi_chest: gleaming golden Terraria treasure chest
    im, d = new_cell()
    d.rectangle([0, 0, GW - 1, GH - 1], fill=(22, 28, 42, 255))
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
    d.rectangle([0, 0, GW - 1, GH - 1], fill=(22, 28, 42, 255))
    d.rectangle([1, 2, 8, 13], fill=OUTLINE)
    d.rectangle([2, 3, 7, 12], fill=(238, 44, 52, 255))
    d.rectangle([2, 6, 7, 8], fill=WHITE)
    d.rectangle([3, 6, 4, 8], fill=(32, 16, 18, 255))
    base["player_head"] = im

    im, d = new_cell()
    d.rectangle([0, 0, GW - 1, GH - 1], fill=(22, 28, 42, 255))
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

    # 2. 8-step Overworld Water Depth Ramp (0xE2A8..0xE2AF)
    ow_water_rgbs = [
        (112, 216, 248),
        (88, 188, 240),
        (68, 158, 228),
        (52, 130, 212),
        (40, 104, 192),
        (30, 82, 170),
        (22, 62, 142),
        (14, 42, 114),
    ]
    water_tiles = []
    for i, rgb in enumerate(ow_water_rgbs):
        put_tile(atlas, cur, make_material_tile(rgb, 10, "wave", 810 + i))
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
    # Stable append-only allocation. Each material family gets a lit upper
    # course and a darker footing; a quiet half-rim seals diagonal cave corners.
    faces = {}
    for family, rgb, pattern in (
        ("rock", (100, 102, 117), "brick"), ("earth", (131, 84, 47), "noise"),
        ("timber", (196, 132, 72), "plank"), ("brick", (153, 72, 50), "brick"),
        ("pale", (193, 174, 135), "noise"), ("canopy", (37, 79, 45), "leaf"),
    ):
        faces[family] = [cur, cur + 1]
        for course in range(2):
            color = tint_rgb(rgb, 1.0 if not course else 0.72)
            tile = make_material_tile(color, 18, pattern, cur)
            d = ImageDraw.Draw(tile)
            d.line((0, 0, 9, 0), fill=(*tint_rgb(color, 1.2), 255))
            d.line((0, 14, 9, 14), fill=(*tint_rgb(color, 0.6), 255), width=2)
            if family == "timber":
                d.rectangle((0, 0, 1, 15), fill=(84, 47, 33, 255))
                d.rectangle((4, 4, 7, 9), fill=(69, 42, 30, 255))
                d.rectangle((5, 5, 6, 8), fill=(252, 205, 103, 255))
            put_tile(atlas, cur, tile)
            cur += 1
    sonar["wall_corner"] = cur
    put_tile(atlas, cur, make_material_tile((59, 90, 106), 8, "noise", 711))
    cur += 1
    assert cur == 0xE2FB and cur <= 0xE300, f"Unexpected next slot: {hex(cur)}"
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


def build_frames_and_arrows():
    ui = RP / "textures" / "ui"
    ui.mkdir(parents=True, exist_ok=True)

    # Thin metallic circular ring (128x128, drawn at 2x then downsampled cleanly; r=55..63)
    circ2 = Image.new("RGBA", (256, 256), TRANS)
    cd = ImageDraw.Draw(circ2)
    cd.ellipse([2, 2, 253, 253], outline=(16, 18, 22, 255), width=6)
    cd.ellipse([6, 6, 249, 249], outline=(126, 134, 146, 255), width=8)
    cd.arc([6, 6, 249, 249], start=200, end=325, fill=(224, 232, 242, 255), width=4)
    cd.arc([6, 6, 249, 249], start=20, end=145, fill=(58, 64, 74, 255), width=4)
    cd.ellipse([14, 14, 241, 241], outline=(14, 16, 20, 255), width=4)
    circ2.resize((128, 128), Image.LANCZOS).save(ui / "qol_map_frame_circ.png")

    # Crisp 4px beveled square metallic frame (128x128)
    sq = Image.new("RGBA", (128, 128), TRANS)
    sd = ImageDraw.Draw(sq)
    sd.rectangle([0, 0, 127, 127], outline=(14, 16, 20, 255), width=2)
    sd.rectangle([1, 1, 126, 126], outline=(128, 136, 148, 255), width=3)
    sd.line([(1, 1), (126, 1)], fill=(224, 230, 238, 255), width=1)
    sd.line([(1, 1), (1, 126)], fill=(224, 230, 238, 255), width=1)
    sd.line([(1, 126), (126, 126)], fill=(58, 64, 72, 255), width=1)
    sd.line([(126, 1), (126, 126)], fill=(58, 64, 72, 255), width=1)
    sd.rectangle([4, 4, 123, 123], outline=(14, 16, 20, 255), width=1)
    sq.save(ui / "qol_map_frame_sq.png")

    # Dark translucent backings
    bg_circ = Image.new("RGBA", (128, 128), TRANS)
    ImageDraw.Draw(bg_circ).ellipse([8, 8, 119, 119], fill=(12, 16, 22, 210))
    bg_circ.save(ui / "qol_map_bg_circ.png")

    bg_sq = Image.new("RGBA", (128, 128), TRANS)
    ImageDraw.Draw(bg_sq).rectangle([4, 4, 123, 123], fill=(12, 16, 22, 210))
    bg_sq.save(ui / "qol_map_bg_sq.png")

    # Bolder white-outlined crimson player arrow (32x32, 16 rotations)
    base = Image.new("RGBA", (128, 128), TRANS)
    bd = ImageDraw.Draw(base)
    bd.polygon([(64, 112), (24, 22), (64, 48), (104, 22)], fill=(255, 255, 255, 255))
    bd.polygon([(64, 102), (34, 32), (64, 54), (94, 32)], fill=(24, 6, 8, 255))
    bd.polygon([(64, 92), (42, 42), (64, 60), (86, 42)], fill=(228, 32, 36, 255))
    bd.polygon([(64, 92), (42, 42), (64, 60)], fill=(255, 92, 92, 255))

    for i in range(16):
        rot = base.rotate(-(i * 22.5), resample=Image.BICUBIC, expand=False)
        out = rot.resize((32, 32), Image.LANCZOS)
        px = out.load()
        for y in range(32):
            for x in range(32):
                r, g, b, a = px[x, y]
                px[x, y] = (r, g, b, 255 if a >= 96 else 0)
        out.save(ui / f"qol_map_arrow_{i:02d}.png")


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
            if math.hypot(c - hc, r - hc) > hc + .25:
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
    cd.text((48, 1128), "glyph_E2.png    /    251 of 256 tiles", fill=WHITE, font=font(18, True), anchor="lm")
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
    if "--rebuild-procedural-frames" in sys.argv:
        build_frames_and_arrows()
    build_preview(*out[:1], *out[1:])
    build_zoom_fullmap_preview(out[0], out[3])
    print(f"Generated glyph_E2.png ({len(MATERIALS)} materials x 4 shades + 8 water + 10 radar + 2x2 boss/mega + Terraria scanner + 7x3 ores + 12 faces + corner; 251/256 slots), map_atlas.js & previews.")


if __name__ == "__main__":
    main()
