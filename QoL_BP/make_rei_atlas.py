#!/usr/bin/env python3
"""Generates the true-color Rei + Terraria Scanner glyph atlas (QoL_RP/font/glyph_E2.png),
QoL_BP/scripts/map_atlas.js, clean metallic bezels, bolder outlined arrows, and a
3-panel preview contact sheet (honors QOL_PREVIEW_OUT to write outside the repo).

Every glyph in glyph_E2.png is drawn strictly in columns x=0..9 (10x16) with columns
10..15 strictly alpha=0 and (0,0)/(9,15) alpha>=1 so Bedrock auto-crops the glyph
width to ~0.97:1 square pixels on Android.

Usage:
    uv run -q --with pillow python QoL_BP/make_rei_atlas.py
"""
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
    """Ensure cols 10..15 stay strictly alpha=0 and (0,0)/(9,15) have alpha>=1."""
    px = tile.load()
    for y in range(16):
        for x in range(GW, 16):
            px[x, y] = TRANS
    for cx, cy in ((0, 0), (GW - 1, GH - 1)):
        r, g, b, a = px[cx, cy]
        if a == 0:
            px[cx, cy] = (0, 0, 0, 1)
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
    im = make_material_tile((138, 162, 180), 10, "noise", 702)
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

    base["sky"] = make_material_tile((18, 28, 46), 3, "smooth", 709)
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
    assert cur <= 0xE2FF, f"Atlas overflow: {hex(cur)}"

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
    W, H = 1220, 620
    canvas = Image.new("RGBA", (W, H), (36, 44, 60, 255))
    cd = ImageDraw.Draw(canvas)
    try:
        font_lg = ImageFont.truetype("/System/Library/Fonts/Supplemental/Courier New Bold.ttf", 21)
        font_md = ImageFont.truetype("/System/Library/Fonts/Supplemental/Courier New Bold.ttf", 14)
        font_sm = ImageFont.truetype("/System/Library/Fonts/Supplemental/Courier New Bold.ttf", 11)
    except Exception:
        font_lg = font_md = font_sm = ImageFont.load_default()

    cd.text((W // 2, 24), "REI TOPOGRAPHIC + TERRARIA SCANNER PREVIEW  (glyph_E2.png · 10x16 TILES)", fill=WHITE, font=font_lg, anchor="mm")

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

    n, cell = 37, 8
    sz = n * cell
    y0 = 86

    # --- Panel 1: Round Overworld with topographic relief + archetypes + 2x2 boss/megafauna
    hc = (n - 1) / 2.0
    g1 = [[None] * n for _ in range(n)]
    hmap = [[0] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            ridge = 5 if (c < 13 and r < 14) else (3 if (c < 16 and r < 17) else 0)
            cliff = -4 if (c > 24 and r > 22) else 0
            hmap[r][c] = round(math.sin(c * 0.28) * 1.4 + math.cos(r * 0.24) * 1.4) + ridge + cliff
    for r in range(n):
        for c in range(n):
            if (c - hc) ** 2 + (r - hc) ** 2 > (hc - 0.35) ** 2:
                continue
            river = abs((c - 16.5) - math.sin(r * 0.23) * 4.5)
            dn = hmap[r][c] - (hmap[r - 1][c] if r > 0 else hmap[r][c])
            dw = hmap[r][c] - (hmap[r][c - 1] if c > 0 else hmap[r][c])
            slope = dn + dw
            shade = 3 if (dn <= -2 or dw <= -2 or slope <= -2) else (0 if (dn >= 2 or dw >= 2 or slope > 0) else (2 if slope < 0 else 1))
            if river < 3.0:
                code = water_tiles[min(7, int((3.0 - river) * 2.6))]
            elif river < 4.1:
                code = mat_base["sand"] + shade
            elif c < 13 and r < 13:
                code = mat_base["snow"] + shade
            elif c > 25 and r < 12:
                code = mat_base["leaves_cherry"] + shade
            elif c in range(20, 26) and r in range(15, 20):
                code = mat_base["roof_red" if r < 18 else "wood_oak"] + (0 if r == 15 else 2 if r == 19 else 1)
            elif c in range(18, 28) and r in range(20, 22):
                code = mat_base["path"] + shade
            elif c > 24 and r > 22:
                code = mat_base["red_terracotta" if r % 2 else "orange_terracotta"] + shade
            elif (r * 7 + c * 11) % 13 in (0, 1, 2):
                code = mat_base["leaves_oak" if (r + c) % 3 else "leaves_spruce"] + shade
            else:
                code = mat_base["grass"] + shade
            g1[r][c] = code
    for code, pc, pr in (
        (radar["creeper"], 9, 17), (radar["skeleton"], 11, 25), (radar["arthropod"], 27, 27),
        (radar["villager"], 22, 17), (radar["passive"], 13, 29), (radar["pack_fauna"], 26, 13),
        (radar["wp"], 29, 17), (radar["spawn"], 8, 22), (radar["aquatic"], 17, 28),
    ):
        g1[pr][pc] = code
    for i, (ox, oy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
        g1[22 + oy][20 + ox] = radar["boss2_tl"] + i
        g1[12 + oy][14 + ox] = radar["mega2_tl"] + i

    cx1 = 210
    x1 = cx1 - sz // 2
    canvas.alpha_composite(bg_circ.resize((sz + 14, sz + 14), Image.NEAREST), (x1 - 7, y0 - 7))
    canvas.alpha_composite(paint_grid(g1, cell), (x1, y0))
    canvas.alpha_composite(frame_circ.resize((sz + 18, sz + 18), Image.NEAREST), (x1 - 9, y0 - 9))
    canvas.alpha_composite(arrow_ne.resize((34, 34), Image.NEAREST), (cx1 - 17, y0 + sz // 2 - 17))
    for ch, px, py, col in (("N", cx1, y0 - 8, (255, 72, 72, 255)), ("S", cx1, y0 + sz + 8, WHITE),
                            ("W", x1 - 10, y0 + sz // 2, WHITE), ("E", x1 + sz + 10, y0 + sz // 2, WHITE)):
        cd.text((px, py), ch, fill=col, font=font_md, anchor="mm")
    cd.text((cx1, y0 - 26), "1. Round Overworld · Relief + Beasts", fill=WHITE, font=font_md, anchor="mm")
    cd.text((cx1, y0 + sz + 24), "3365, 63, 2066   NE   z2x", fill=WHITE, font=font_sm, anchor="mm")
    cd.text((cx1, y0 + sz + 40), "Surface   !3   Pin 42m E", fill=(140, 238, 178, 255), font=font_sm, anchor="mm")

    # --- Panel 2: Square Terraria Underground Scanner (cave outline + Spelunker ores + POIs)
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
    # glowing ores + POIs
    for cls, sh, oc, orow in ((0, 0, 20, 12), (0, 1, 22, 13), (1, 0, 7, 26), (2, 0, 15, 29),
                              (3, 2, 16, 15), (4, 0, 5, 16), (5, 0, 30, 18), (6, 0, 32, 8)):
        g2[orow][oc] = sonar_ores[cls][sh]
    g2[10][11] = sonar["poi_chest"]
    g2[26][27] = sonar["poi_spawner"]
    g2[19][8] = sonar["poi_portal"]
    g2[18][18] = radar["player"]

    cx2 = 610
    x2 = cx2 - sz // 2
    canvas.alpha_composite(bg_sq.resize((sz + 14, sz + 14), Image.NEAREST), (x2 - 7, y0 - 7))
    canvas.alpha_composite(paint_grid(g2, cell), (x2, y0))
    canvas.alpha_composite(frame_sq.resize((sz + 18, sz + 18), Image.NEAREST), (x2 - 9, y0 - 9))
    for ch, px, py, col in (("N", cx2, y0 - 8, (255, 72, 72, 255)), ("S", cx2, y0 + sz + 8, WHITE),
                            ("W", x2 - 10, y0 + sz // 2, WHITE), ("E", x2 + sz + 10, y0 + sz // 2, WHITE)):
        cd.text((px, py), ch, fill=col, font=font_md, anchor="mm")
    cd.text((cx2, y0 - 26), "2. Terraria Scanner · Caves + Ores", fill=WHITE, font=font_md, anchor="mm")
    cd.text((cx2, y0 + sz + 24), "124, -42, 891   NW", fill=WHITE, font=font_sm, anchor="mm")
    cd.text((cx2, y0 + sz + 40), "Scanner  !1  * Diamond 7m ^NE", fill=(86, 242, 250, 255), font=font_sm, anchor="mm")

    # --- Panel 3: Terraria Crouch Side Slice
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
    g3[30][12] = sonar_ores[0][0]
    g3[22][24] = sonar_ores[3][0]
    g3[19][5] = sonar_ores[4][0]
    g3[28][30] = sonar_ores[1][0]
    g3[24][10] = sonar["poi_chest"]
    g3[17][18] = sonar["player_head"]
    g3[18][18] = sonar["player_body"]

    cx3 = 1010
    x3 = cx3 - sz // 2
    canvas.alpha_composite(bg_sq.resize((sz + 14, sz + 14), Image.NEAREST), (x3 - 7, y0 - 7))
    canvas.alpha_composite(paint_grid(g3, cell), (x3, y0))
    canvas.alpha_composite(frame_sq.resize((sz + 18, sz + 18), Image.NEAREST), (x3 - 9, y0 - 9))
    cd.text((cx3, y0 - 26), "3. Crouch Side Slice · Cross-Section", fill=WHITE, font=font_md, anchor="mm")
    cd.text((cx3, y0 + sz + 24), "Forward <-  You  -> Back", fill=WHITE, font=font_sm, anchor="mm")
    cd.text((cx3, y0 + sz + 40), "Slice   y-42   Caves + Ores", fill=(252, 206, 98, 255), font=font_sm, anchor="mm")

    # Atlas thumbnail strip at bottom
    cd.text((W // 2, 468), "glyph_E2.png Atlas (256x256, strictly 10x16 active x=0..9 · cols 10..15 alpha=0)", fill=(224, 232, 246, 255), font=font_sm, anchor="mm")
    canvas.alpha_composite(atlas.resize((512, 128), Image.NEAREST), (W // 2 - 256, 482))
    canvas.convert("RGB").save(PREVIEW_OUT)


def main():
    out = build_atlas_and_js()
    build_frames_and_arrows()
    build_preview(*out[:1], *out[1:])
    print(f"Generated glyph_E2.png ({len(MATERIALS)} materials x 4 shades + 8 water + 10 radar + 2x2 boss/mega + Terraria scanner + 7x3 ores), map_atlas.js, frames, arrows & 3-panel preview.")


if __name__ == "__main__":
    main()
