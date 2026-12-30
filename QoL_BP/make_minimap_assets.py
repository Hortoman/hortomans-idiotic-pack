#!/usr/bin/env python3
"""Generates Xaero-style minimap glyph atlas, bezel frames, directional arrows,
menu icons, the qol:mod_menu item/recipe/icon, and an optional preview sheet.

Run from QoL_BP (or anywhere):
    uv run -q --with pillow python QoL_BP/make_minimap_assets.py
"""
if __name__ == "__main__": __import__("guard").old(__file__)
import json
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BP = Path(__file__).resolve().parent
RP = BP.parent / "QoL_RP"
PREVIEW_OUT = Path(os.environ.get("QOL_PREVIEW_OUT", str(BP.parent / "previews" / "minimap_preview.png")))

DARK = (18, 20, 26, 255)
OUTLINE = (14, 14, 18, 255)
WHITE = (255, 255, 255, 255)
BLACK = (0, 0, 0, 255)
TRANS = (0, 0, 0, 0)


def ensure_corners(tile: Image.Image) -> Image.Image:
    """Keep (0,0) and (w-1,h-1) alpha >= 1 so Bedrock never collapses glyph width."""
    px = tile.load()
    w, h = tile.size
    for cx, cy in ((0, 0), (w - 1, h - 1)):
        r, g, b, a = px[cx, cy]
        if a == 0:
            px[cx, cy] = (0, 0, 0, 1)
    return tile


def put_tile(atlas: Image.Image, code: int, tile: Image.Image):
    idx = code - 0xE100
    col = idx % 16
    row = idx // 16
    tile = tile.resize((16, 16), Image.NEAREST) if tile.size != (16, 16) else tile
    ensure_corners(tile)
    atlas.paste(tile, (col * 16, row * 16))


def put_2x2(atlas: Image.Image, base_code: int, img32: Image.Image):
    for i, (ox, oy) in enumerate(((0, 0), (16, 0), (0, 16), (16, 16))):
        put_tile(atlas, base_code + i, img32.crop((ox, oy, ox + 16, oy + 16)))


def new_px(size=16, bg=TRANS):
    im = Image.new("RGBA", (size, size), bg)
    return im, ImageDraw.Draw(im)


def draw_mob_head_8(kind: str) -> Image.Image:
    """Draw a crisp 8x8 pixel-art face pattern on an 8x8 canvas, then upscale cleanly."""
    im, d = new_px(8, (60, 60, 60, 255))
    def r(x0, y0, x1, y1, col):
        d.rectangle([x0, y0, x1, y1], fill=col)

    if kind == "creeper":
        r(0, 0, 7, 7, (78, 178, 62, 255))
        for x, y in ((1, 0), (5, 1), (0, 4), (6, 5), (3, 7), (7, 2), (2, 6)):
            r(x, y, x, y, (108, 206, 88, 255))
        for x, y in ((0, 2), (4, 0), (7, 6), (1, 7), (5, 4)):
            r(x, y, x, y, (52, 134, 40, 255))
        r(1, 2, 2, 3, (16, 20, 16, 255))
        r(5, 2, 6, 3, (16, 20, 16, 255))
        r(3, 3, 4, 5, (16, 20, 16, 255))
        r(2, 4, 2, 6, (16, 20, 16, 255))
        r(5, 4, 5, 6, (16, 20, 16, 255))
    elif kind == "zombie":
        r(0, 0, 7, 7, (82, 130, 66, 255))
        r(0, 0, 7, 1, (54, 96, 44, 255))
        r(1, 1, 1, 2, (62, 108, 50, 255))
        r(5, 0, 6, 1, (98, 148, 78, 255))
        r(1, 4, 2, 4, (24, 30, 22, 255))
        r(5, 4, 6, 4, (24, 30, 22, 255))
        r(3, 5, 4, 5, (64, 100, 50, 255))
        r(2, 6, 5, 6, (50, 78, 40, 255))
    elif kind == "skeleton":
        r(0, 0, 7, 7, (218, 218, 210, 255))
        r(0, 0, 7, 0, (192, 192, 184, 255))
        r(1, 4, 2, 4, (36, 36, 40, 255))
        r(5, 4, 6, 4, (36, 36, 40, 255))
        r(3, 5, 4, 5, (72, 72, 78, 255))
        r(1, 6, 6, 6, (44, 44, 48, 255))
    elif kind == "spider":
        r(0, 0, 7, 7, (44, 36, 34, 255))
        r(0, 0, 7, 1, (58, 48, 44, 255))
        r(1, 4, 2, 4, (220, 32, 32, 255))
        r(5, 4, 6, 4, (220, 32, 32, 255))
        r(0, 5, 0, 5, (180, 20, 20, 255))
        r(7, 5, 7, 5, (180, 20, 20, 255))
        r(2, 6, 2, 7, (120, 96, 86, 255))
        r(5, 6, 5, 7, (120, 96, 86, 255))
    elif kind == "enderman":
        r(0, 0, 7, 7, (24, 20, 28, 255))
        r(1, 0, 3, 1, (34, 28, 40, 255))
        r(0, 4, 2, 4, (218, 92, 245, 255))
        r(1, 4, 1, 4, (255, 198, 255, 255))
        r(5, 4, 7, 4, (218, 92, 245, 255))
        r(6, 4, 6, 4, (255, 198, 255, 255))
    elif kind == "villager":
        r(0, 0, 7, 7, (188, 134, 102, 255))
        r(0, 0, 7, 1, (164, 112, 82, 255))
        r(1, 2, 6, 2, (92, 62, 44, 255))
        r(1, 3, 1, 3, WHITE); r(2, 3, 2, 3, (46, 136, 58, 255))
        r(5, 3, 5, 3, (46, 136, 58, 255)); r(6, 3, 6, 3, WHITE)
        r(3, 4, 4, 6, (156, 102, 74, 255))
        r(3, 7, 4, 7, (132, 82, 58, 255))
        r(1, 6, 2, 6, (124, 76, 54, 255))
        r(5, 6, 6, 6, (124, 76, 54, 255))
    elif kind == "iron_golem":
        r(0, 0, 7, 7, (206, 200, 190, 255))
        r(0, 0, 7, 1, (184, 178, 168, 255))
        r(1, 3, 6, 3, (128, 120, 110, 255))
        r(1, 4, 1, 4, (196, 44, 38, 255)); r(2, 4, 2, 4, (40, 24, 24, 255))
        r(5, 4, 5, 4, (40, 24, 24, 255)); r(6, 4, 6, 4, (196, 44, 38, 255))
        r(3, 4, 4, 7, (164, 156, 144, 255))
        r(5, 0, 7, 2, (116, 150, 72, 255))
    elif kind == "cow":
        r(0, 0, 7, 7, (76, 54, 40, 255))
        r(0, 0, 2, 2, (232, 226, 218, 255))
        r(6, 2, 7, 3, (232, 226, 218, 255))
        r(0, 0, 0, 1, (172, 164, 154, 255)); r(7, 0, 7, 1, (172, 164, 154, 255))
        r(1, 3, 1, 3, BLACK); r(2, 3, 2, 3, WHITE)
        r(5, 3, 5, 3, WHITE); r(6, 3, 6, 3, BLACK)
        r(1, 5, 6, 7, (196, 186, 176, 255))
        r(2, 5, 2, 6, (92, 78, 70, 255)); r(5, 5, 5, 6, (92, 78, 70, 255))
    elif kind == "sheep":
        r(0, 0, 7, 7, (238, 234, 226, 255))
        r(1, 2, 6, 6, (218, 176, 154, 255))
        r(1, 3, 1, 3, WHITE); r(2, 3, 2, 3, BLACK)
        r(5, 3, 5, 3, BLACK); r(6, 3, 6, 3, WHITE)
        r(3, 5, 4, 6, (242, 194, 184, 255))
    elif kind == "pig":
        r(0, 0, 7, 7, (242, 164, 160, 255))
        r(0, 3, 0, 3, BLACK); r(1, 3, 1, 3, WHITE)
        r(6, 3, 6, 3, WHITE); r(7, 3, 7, 3, BLACK)
        r(2, 4, 5, 6, (234, 134, 134, 255))
        r(2, 5, 2, 5, (148, 66, 66, 255)); r(5, 5, 5, 5, (148, 66, 66, 255))
    elif kind == "chicken":
        r(0, 0, 7, 7, (246, 244, 236, 255))
        r(1, 3, 1, 3, BLACK); r(6, 3, 6, 3, BLACK)
        r(2, 4, 5, 5, (238, 184, 56, 255))
        r(3, 6, 4, 7, (214, 48, 42, 255))
    elif kind == "wolf":
        r(0, 0, 7, 7, (206, 206, 200, 255))
        r(0, 0, 1, 1, (162, 160, 152, 255)); r(6, 0, 7, 1, (162, 160, 152, 255))
        r(1, 3, 1, 3, WHITE); r(2, 3, 2, 3, BLACK)
        r(5, 3, 5, 3, BLACK); r(6, 3, 6, 3, WHITE)
        r(2, 5, 5, 7, (176, 174, 168, 255))
        r(3, 5, 4, 5, BLACK)
    elif kind == "cat":
        r(0, 0, 7, 7, (226, 168, 86, 255))
        r(0, 0, 1, 1, (186, 128, 56, 255)); r(6, 0, 7, 1, (186, 128, 56, 255))
        r(1, 3, 1, 3, (48, 168, 68, 255)); r(6, 3, 6, 3, (48, 168, 68, 255))
        r(2, 5, 5, 6, (244, 212, 166, 255))
        r(3, 5, 4, 5, (224, 122, 122, 255))
    elif kind == "squid":
        r(0, 0, 7, 7, (58, 92, 124, 255))
        r(0, 0, 7, 1, (76, 118, 152, 255))
        r(1, 4, 2, 5, (206, 224, 238, 255))
        r(5, 4, 6, 5, (206, 224, 238, 255))
        r(1, 4, 1, 4, (24, 34, 48, 255))
        r(6, 4, 6, 4, (24, 34, 48, 255))
    elif kind == "fish":
        r(0, 0, 7, 7, (44, 118, 168, 255))
        r(1, 2, 5, 5, (226, 102, 74, 255))
        r(5, 2, 7, 5, (242, 148, 114, 255))
        r(0, 2, 0, 5, (198, 72, 56, 255))
        r(2, 3, 2, 3, BLACK)
        r(1, 4, 4, 4, (142, 198, 196, 255))
    elif kind == "pillager":
        r(0, 0, 7, 7, (148, 148, 144, 255))
        r(0, 0, 7, 1, (68, 62, 62, 255))
        r(1, 2, 6, 2, (48, 42, 42, 255))
        r(1, 3, 2, 3, (16, 16, 20, 255)); r(5, 3, 6, 3, (16, 16, 20, 255))
        r(3, 4, 4, 6, (124, 122, 118, 255))
    elif kind == "blaze":
        r(0, 0, 7, 7, (246, 188, 42, 255))
        r(0, 0, 7, 1, (224, 128, 28, 255))
        r(1, 4, 2, 4, WHITE); r(5, 4, 6, 4, WHITE)
        r(2, 4, 2, 4, (40, 22, 10, 255)); r(5, 4, 5, 4, (40, 22, 10, 255))
        r(2, 6, 5, 6, (186, 86, 20, 255))
    elif kind == "ant":
        r(0, 0, 7, 7, (78, 36, 24, 255))
        r(1, 2, 2, 3, (20, 12, 12, 255)); r(5, 2, 6, 3, (20, 12, 12, 255))
        r(1, 6, 2, 7, (168, 118, 62, 255)); r(5, 6, 6, 7, (168, 118, 62, 255))
    elif kind == "mantis":
        r(0, 0, 7, 7, (96, 174, 62, 255))
        r(0, 1, 2, 3, (168, 224, 78, 255)); r(5, 1, 7, 3, (168, 224, 78, 255))
        r(1, 2, 1, 2, (20, 28, 16, 255)); r(6, 2, 6, 2, (20, 28, 16, 255))
        r(3, 4, 4, 6, (72, 134, 46, 255))
    elif kind == "scorpion":
        r(0, 0, 7, 7, (158, 112, 58, 255))
        r(0, 0, 1, 2, (112, 76, 38, 255)); r(6, 0, 7, 2, (112, 76, 38, 255))
        r(2, 3, 2, 3, BLACK); r(5, 3, 5, 3, BLACK)
        r(2, 5, 5, 6, (94, 64, 34, 255))
    elif kind == "dino":
        r(0, 0, 7, 7, (84, 116, 74, 255))
        r(0, 0, 7, 2, (164, 96, 54, 255))
        r(1, 3, 2, 3, (242, 198, 48, 255)); r(5, 3, 6, 3, (242, 198, 48, 255))
        r(2, 3, 2, 3, BLACK); r(5, 3, 5, 3, BLACK)
        r(1, 5, 6, 6, (62, 84, 54, 255))
        r(2, 6, 2, 6, WHITE); r(5, 6, 5, 6, WHITE)
    elif kind == "hostile":
        r(0, 0, 7, 7, (176, 30, 34, 255))
        r(1, 1, 6, 6, (218, 46, 46, 255))
        r(2, 2, 2, 3, WHITE); r(5, 2, 5, 3, WHITE)
        r(3, 5, 4, 5, WHITE)
    elif kind == "passive":
        r(0, 0, 7, 7, (186, 152, 42, 255))
        r(1, 1, 6, 6, (238, 206, 74, 255))
        r(2, 2, 2, 2, (98, 72, 24, 255)); r(5, 2, 5, 2, (98, 72, 24, 255))
        r(2, 4, 5, 6, (98, 72, 24, 255))
    elif kind == "player":
        r(0, 0, 7, 7, (224, 174, 140, 255))
        r(0, 0, 7, 2, (36, 168, 212, 255))
        r(1, 4, 1, 4, WHITE); r(2, 4, 2, 4, (56, 78, 178, 255))
        r(5, 4, 5, 4, (56, 78, 178, 255)); r(6, 4, 6, 4, WHITE)
        r(3, 5, 4, 6, (164, 108, 86, 255))
    return im


def frame_icon_16(kind: str) -> Image.Image:
    im, d = new_px(16)
    d.rectangle([1, 1, 14, 14], fill=OUTLINE)
    face = draw_mob_head_8(kind).resize((12, 12), Image.NEAREST)
    im.paste(face, (2, 2))
    return im


def frame_icon_32(kind: str) -> Image.Image:
    im, d = new_px(32)
    d.rectangle([1, 1, 30, 30], fill=OUTLINE)
    d.rectangle([2, 2, 29, 29], fill=(48, 50, 56, 255))
    face = draw_mob_head_8(kind).resize((24, 24), Image.NEAREST)
    im.paste(face, (4, 4))
    # subtle highlight top-left bevel inside border
    d.line([(2, 2), (29, 2)], fill=(255, 255, 255, 60))
    d.line([(2, 2), (2, 29)], fill=(255, 255, 255, 60))
    return im


def build_glyph_atlas() -> Image.Image:
    atlas = Image.new("RGBA", (256, 256), TRANS)

    # E100: solid white square (tintable terrain pixel)
    t, d = new_px(16, WHITE)
    put_tile(atlas, 0xE100, t)

    # E101: transparent spacer with alpha=1 corners
    t, d = new_px(16, TRANS)
    put_tile(atlas, 0xE101, t)

    # E102: upper half white block (sonar ore above)
    t, d = new_px(16, TRANS)
    d.rectangle([0, 0, 15, 7], fill=WHITE)
    put_tile(atlas, 0xE102, t)

    # E103: lower half white block (sonar ore below)
    t, d = new_px(16, TRANS)
    d.rectangle([0, 8, 15, 15], fill=WHITE)
    put_tile(atlas, 0xE103, t)

    # E104: tintable white circle with dark outline
    t, d = new_px(16, TRANS)
    d.ellipse([2, 2, 13, 13], fill=WHITE, outline=OUTLINE, width=2)
    put_tile(atlas, 0xE104, t)

    # E105: tintable white diamond with dark outline
    t, d = new_px(16, TRANS)
    d.polygon([(7, 1), (14, 7), (7, 14), (1, 7)], fill=WHITE, outline=OUTLINE)
    put_tile(atlas, 0xE105, t)

    # E110: white crosshair with dark outline (square-mode center mark)
    t, d = new_px(16, TRANS)
    d.rectangle([6, 1, 9, 14], fill=OUTLINE)
    d.rectangle([1, 6, 14, 9], fill=OUTLINE)
    d.rectangle([7, 2, 8, 13], fill=WHITE)
    d.rectangle([2, 7, 13, 8], fill=WHITE)
    d.rectangle([6, 6, 9, 9], fill=OUTLINE)
    d.rectangle([7, 7, 8, 8], fill=(255, 255, 255, 255))
    put_tile(atlas, 0xE110, t)

    # E111: spawn/home icon (magenta bed)
    t, d = new_px(16, TRANS)
    d.rectangle([1, 4, 14, 13], fill=OUTLINE)
    d.rectangle([2, 5, 13, 11], fill=(214, 78, 224, 255))
    d.rectangle([2, 5, 5, 8], fill=WHITE)
    d.rectangle([2, 11, 13, 12], fill=(134, 82, 48, 255))
    put_tile(atlas, 0xE111, t)

    # E112: death skull icon (purple/white skull)
    t, d = new_px(16, TRANS)
    d.ellipse([2, 1, 13, 12], fill=OUTLINE)
    d.rectangle([4, 10, 11, 14], fill=OUTLINE)
    d.ellipse([3, 2, 12, 11], fill=(224, 178, 248, 255))
    d.rectangle([5, 10, 10, 13], fill=(224, 178, 248, 255))
    d.rectangle([5, 6, 6, 8], fill=(38, 16, 48, 255))
    d.rectangle([9, 6, 10, 8], fill=(38, 16, 48, 255))
    d.rectangle([7, 9, 8, 10], fill=(38, 16, 48, 255))
    d.line([(6, 12), (6, 13)], fill=(38, 16, 48, 255))
    d.line([(9, 12), (9, 13)], fill=(38, 16, 48, 255))
    put_tile(atlas, 0xE112, t)

    # E113: custom waypoint pin (gold/cyan diamond)
    t, d = new_px(16, TRANS)
    d.polygon([(7, 0), (15, 7), (7, 15), (0, 7)], fill=OUTLINE)
    d.polygon([(7, 2), (13, 7), (7, 13), (2, 7)], fill=(48, 224, 242, 255))
    d.polygon([(7, 4), (10, 7), (7, 10), (5, 7)], fill=(255, 228, 72, 255))
    put_tile(atlas, 0xE113, t)

    # E114..E117: Xaero dots mode circles
    for code, fill in (
        (0xE114, (238, 48, 48, 255)),   # hostile red
        (0xE115, (246, 220, 62, 255)),  # animal yellow
        (0xE116, (242, 244, 246, 255)), # neutral white
        (0xE117, (58, 228, 246, 255)),  # player cyan
    ):
        t, d = new_px(16, TRANS)
        d.ellipse([2, 2, 13, 13], fill=OUTLINE)
        d.ellipse([4, 4, 11, 11], fill=fill)
        d.point((5, 5), fill=WHITE)
        put_tile(atlas, code, t)

    # E118..E12B: 20 1x1 mob heads
    heads_1x1 = [
        "creeper", "zombie", "skeleton", "spider", "enderman",
        "villager", "iron_golem", "cow", "sheep", "pig",
        "chicken", "wolf", "cat", "squid", "fish",
        "pillager", "blaze", "ant", "mantis", "dino",
    ]
    for i, k in enumerate(heads_1x1):
        put_tile(atlas, 0xE118 + i, frame_icon_16(k))

    # E140..E19F: 24 2x2 mob heads (32x32 split into 4 quadrants)
    heads_2x2 = [
        "creeper", "zombie", "skeleton", "spider",
        "enderman", "villager", "iron_golem", "cow",
        "sheep", "pig", "chicken", "wolf",
        "cat", "squid", "fish", "pillager",
        "blaze", "hostile", "passive", "player",
        "ant", "mantis", "scorpion", "dino",
    ]
    for i, k in enumerate(heads_2x2):
        put_2x2(atlas, 0xE140 + i * 4, frame_icon_32(k))

    return atlas


def build_frames_and_bg():
    ui = RP / "textures" / "ui"
    ui.mkdir(parents=True, exist_ok=True)

    # Square beveled metallic frame (128x128)
    sq, d = new_px(128, TRANS)
    d.rectangle([0, 0, 127, 127], outline=(16, 18, 22, 255), width=2)
    d.rectangle([2, 2, 125, 125], outline=(112, 116, 124, 255), width=3)
    d.line([(2, 2), (125, 2)], fill=(196, 200, 206, 255), width=1)
    d.line([(2, 2), (2, 125)], fill=(196, 200, 206, 255), width=1)
    d.line([(2, 125), (125, 125)], fill=(66, 70, 78, 255), width=1)
    d.line([(125, 2), (125, 125)], fill=(66, 70, 78, 255), width=1)
    d.rectangle([5, 5, 122, 122], outline=(18, 20, 26, 255), width=2)
    sq.save(ui / "qol_map_frame_sq.png")

    # Circular beveled metallic ring (128x128, drawn at 2x then crisp)
    circ, d = new_px(128, TRANS)
    d.ellipse([0, 0, 127, 127], outline=(16, 18, 22, 255), width=3)
    d.ellipse([2, 2, 125, 125], outline=(140, 146, 154, 255), width=4)
    # subtle highlight arc (top-left) and shadow arc (bottom-right)
    d.arc([2, 2, 125, 125], start=195, end=315, fill=(214, 220, 226, 255), width=2)
    d.arc([2, 2, 125, 125], start=20, end=140, fill=(68, 72, 82, 255), width=2)
    d.ellipse([5, 5, 122, 122], outline=(18, 20, 26, 255), width=2)
    circ.save(ui / "qol_map_frame_circ.png")

    # Dark translucent backing
    bg_sq, d = new_px(128, TRANS)
    d.rectangle([4, 4, 123, 123], fill=(16, 18, 24, 185))
    bg_sq.save(ui / "qol_map_bg_sq.png")

    bg_circ, d = new_px(128, TRANS)
    d.ellipse([4, 4, 123, 123], fill=(16, 18, 24, 185))
    bg_circ.save(ui / "qol_map_bg_circ.png")

    # Pill backing for coords & contextual line
    pill, d = new_px(64, TRANS)
    pill = Image.new("RGBA", (64, 32), TRANS)
    d = ImageDraw.Draw(pill)
    d.rounded_rectangle([0, 0, 63, 31], radius=4, fill=(14, 16, 22, 185), outline=(92, 98, 110, 200), width=1)
    pill.save(ui / "qol_map_pill_bg.png")

    # Collapse / expand button icons (24x24)
    for is_closed, fname in ((False, "qol_map_btn_open.png"), (True, "qol_map_btn_closed.png")):
        im, d = new_px(24, TRANS)
        d.rounded_rectangle([1, 1, 22, 22], radius=4, fill=(22, 26, 34, 220), outline=(146, 152, 162, 255), width=2)
        d.line([(2, 2), (21, 2)], fill=(214, 220, 228, 180), width=1)
        if not is_closed:
            # Minus / collapse bar
            d.rectangle([6, 10, 17, 13], fill=(238, 242, 248, 255))
        else:
            # Compass diamond icon when collapsed
            d.ellipse([5, 5, 18, 18], outline=(228, 232, 240, 255), width=1)
            d.polygon([(11, 6), (14, 11), (11, 12), (9, 11)], fill=(228, 52, 52, 255))
            d.polygon([(11, 17), (14, 12), (11, 11), (9, 12)], fill=(232, 236, 242, 255))
        im.save(ui / fname)


def build_arrows():
    ui = RP / "textures" / "ui"
    # Base chevron pointing SOUTH (+Z, down on screen) drawn supersampled at 128x128 for clean rotation
    base = Image.new("RGBA", (128, 128), TRANS)
    bd = ImageDraw.Draw(base)
    outer = [(64, 104), (32, 32), (64, 52), (96, 32)]
    inner = [(64, 94), (42, 42), (64, 58), (86, 42)]
    hi = [(64, 94), (42, 42), (64, 58)]
    bd.polygon(outer, fill=(32, 8, 8, 255))
    bd.polygon(inner, fill=(224, 40, 40, 255))
    bd.polygon(hi, fill=(255, 85, 85, 255))

    # Bedrock yaw: 0 = South (down, 0°), 90 = West (left, +90° clockwise on screen -> PIL rotates CCW, so angle = -deg)
    for i in range(16):
        deg = i * 22.5
        rot = base.rotate(-deg, resample=Image.BICUBIC, expand=False)
        out = rot.resize((32, 32), Image.LANCZOS)
        # crisp alpha threshold for pixel-art sharpness
        px = out.load()
        for y in range(32):
            for x in range(32):
                r, g, b, a = px[x, y]
                px[x, y] = (r, g, b, 255 if a >= 110 else 0)
        out.save(ui / f"qol_map_arrow_{i:02d}.png")


def build_menu_icons():
    mdir = RP / "textures" / "ui" / "menu"
    mdir.mkdir(parents=True, exist_ok=True)

    def save_icon(name, fn):
        im, d = new_px(32, TRANS)
        d.rounded_rectangle([1, 1, 30, 30], radius=5, fill=(26, 30, 40, 240), outline=(112, 120, 136, 255), width=2)
        fn(d)
        im.save(mdir / f"{name}.png")

    def i_map(d):
        d.ellipse([7, 7, 24, 24], fill=(42, 118, 178, 255), outline=(218, 224, 232, 255), width=2)
        d.polygon([(15, 9), (18, 16), (15, 17), (13, 16)], fill=(238, 56, 56, 255))
        d.polygon([(15, 22), (18, 16), (15, 15), (13, 16)], fill=WHITE)

    def i_options(d):
        d.ellipse([8, 8, 23, 23], outline=(188, 198, 214, 255), width=4)
        for p in ((14, 5, 17, 9), (14, 22, 17, 26), (5, 14, 9, 17), (22, 14, 26, 17)):
            d.rectangle(p, fill=(188, 198, 214, 255))
        d.ellipse([13, 13, 18, 18], fill=(26, 30, 40, 255))

    def i_cheats(d):
        d.polygon([(17, 5), (9, 17), (15, 17), (13, 26), (22, 14), (16, 14)], fill=(248, 206, 56, 255), outline=OUTLINE)

    def i_zoo(d):
        d.rectangle([6, 8, 25, 24], fill=(82, 168, 72, 255), outline=(198, 226, 242, 255), width=2)
        for x in (11, 16, 21):
            d.line([(x, 8), (x, 24)], fill=(198, 226, 242, 190), width=1)
        d.rectangle([12, 15, 19, 20], fill=(168, 118, 74, 255))

    def i_diag(d):
        d.rectangle([7, 7, 24, 24], fill=(24, 34, 48, 255), outline=(72, 206, 228, 255), width=2)
        d.line([(9, 18), (12, 18), (14, 11), (17, 21), (19, 15), (22, 15)], fill=(86, 238, 158, 255), width=2)

    def i_quick(d):
        d.polygon([(18, 6), (8, 18), (15, 18), (14, 26), (24, 13), (17, 13)], fill=(68, 216, 236, 255), outline=OUTLINE)

    def i_harvest(d):
        d.line([(8, 23), (22, 9)], fill=(142, 94, 52, 255), width=3)
        d.polygon([(15, 7), (24, 7), (24, 16), (20, 12)], fill=(198, 208, 218, 255))

    def i_fill(d):
        d.polygon([(16, 6), (25, 11), (16, 16), (7, 11)], fill=(186, 124, 238, 255))
        d.polygon([(7, 11), (16, 16), (16, 26), (7, 20)], fill=(134, 82, 196, 255))
        d.polygon([(25, 11), (16, 16), (16, 26), (25, 20)], fill=(104, 58, 158, 255))

    def i_tools(d):
        d.line([(8, 23), (20, 11)], fill=(158, 108, 60, 255), width=3)
        d.rectangle([16, 7, 24, 15], fill=(92, 218, 224, 255))

    def i_inventory(d):
        d.rectangle([7, 9, 24, 24], fill=(168, 112, 54, 255), outline=(74, 46, 20, 255), width=2)
        d.line([(7, 15), (24, 15)], fill=(74, 46, 20, 255), width=2)
        d.rectangle([14, 13, 17, 18], fill=(238, 208, 72, 255))

    def i_hp(d):
        d.ellipse([7, 8, 16, 17], fill=(232, 48, 56, 255))
        d.ellipse([15, 8, 24, 17], fill=(232, 48, 56, 255))
        d.polygon([(7, 14), (24, 14), (16, 25)], fill=(232, 48, 56, 255))

    def i_events(d):
        d.polygon([(16, 6), (25, 23), (7, 23)], fill=(246, 188, 56, 255), outline=OUTLINE)
        d.rectangle([15, 12, 17, 18], fill=OUTLINE)
        d.rectangle([15, 20, 17, 22], fill=OUTLINE)

    def i_religion(d):
        d.rectangle([14, 6, 17, 25], fill=(238, 212, 92, 255))
        d.rectangle([8, 11, 23, 14], fill=(238, 212, 92, 255))

    def i_crazyst(d):
        d.ellipse([8, 8, 23, 23], fill=(204, 68, 224, 255), outline=OUTLINE)
        d.ellipse([11, 12, 14, 15], fill=WHITE); d.ellipse([18, 11, 21, 16], fill=WHITE)
        d.line([(11, 20), (16, 18), (21, 21)], fill=OUTLINE, width=2)

    def i_mobs(d):
        face = draw_mob_head_8("creeper").resize((18, 18), Image.NEAREST)
        d._image.paste(face, (7, 7))

    def i_items(d):
        d.polygon([(16, 6), (25, 16), (16, 26), (7, 16)], fill=(78, 226, 218, 255), outline=OUTLINE)
        d.polygon([(16, 9), (21, 16), (16, 16)], fill=(178, 248, 246, 255))

    def i_mars(d):
        d.ellipse([7, 7, 24, 24], fill=(206, 86, 52, 255), outline=(124, 42, 24, 255), width=2)
        d.ellipse([11, 11, 15, 14], fill=(164, 58, 34, 255))
        d.ellipse([17, 17, 21, 20], fill=(164, 58, 34, 255))

    def i_babel(d):
        d.rectangle([10, 19, 21, 25], fill=(186, 152, 102, 255))
        d.rectangle([12, 13, 19, 19], fill=(204, 170, 116, 255))
        d.rectangle([14, 7, 17, 13], fill=(224, 192, 138, 255))

    def i_waypoint(d):
        d.polygon([(16, 5), (24, 14), (16, 27), (8, 14)], fill=(52, 218, 244, 255), outline=OUTLINE)
        d.ellipse([13, 11, 19, 17], fill=(255, 226, 68, 255))

    def i_soon(d):
        d.ellipse([7, 7, 24, 24], fill=(56, 62, 74, 255), outline=(146, 156, 172, 255), width=2)
        d.line([(16, 10), (16, 16), (20, 19)], fill=(238, 240, 246, 255), width=2)

    def i_back(d):
        d.polygon([(8, 16), (17, 8), (17, 13), (24, 13), (24, 19), (17, 19), (17, 24)], fill=(214, 220, 230, 255))

    def i_probe(d):
        d.ellipse([7, 7, 24, 24], outline=(68, 224, 168, 255), width=2)
        d.ellipse([12, 12, 19, 19], outline=(68, 224, 168, 255), width=1)
        d.line([(16, 16), (22, 10)], fill=(128, 255, 198, 255), width=2)
        d.ellipse([15, 15, 17, 17], fill=WHITE)

    def i_json(d):
        d.rectangle([8, 6, 23, 25], fill=(38, 46, 62, 255), outline=(238, 198, 72, 255), width=2)
        for y in (11, 15, 19):
            d.line([(11, y), (20, y)], fill=(238, 224, 162, 255), width=2)

    def i_toggle_on(d):
        d.rounded_rectangle([5, 10, 26, 22], radius=6, fill=(48, 196, 98, 255), outline=OUTLINE, width=1)
        d.ellipse([15, 11, 25, 21], fill=WHITE)

    def i_toggle_off(d):
        d.rounded_rectangle([5, 10, 26, 22], radius=6, fill=(88, 92, 104, 255), outline=OUTLINE, width=1)
        d.ellipse([6, 11, 16, 21], fill=(212, 216, 224, 255))

    icons = {
        "map": i_map, "options": i_options, "cheats": i_cheats, "zoo": i_zoo,
        "diag": i_diag, "quick": i_quick, "harvest": i_harvest, "fill": i_fill,
        "tools": i_tools, "inventory": i_inventory, "hp": i_hp, "events": i_events,
        "religion": i_religion, "crazyst": i_crazyst, "mobs": i_mobs, "items": i_items,
        "mars": i_mars, "babel": i_babel, "waypoint": i_waypoint, "soon": i_soon,
        "back": i_back, "probe": i_probe, "json": i_json,
        "toggle_on": i_toggle_on, "toggle_off": i_toggle_off,
    }
    for name, fn in icons.items():
        save_icon(name, fn)


def build_mod_menu_item():
    # Item definition
    item_path = BP / "items" / "mod_menu.json"
    item_path.write_text(json.dumps({
        "format_version": "1.21.60",
        "minecraft:item": {
            "description": {
                "identifier": "qol:mod_menu",
                "menu_category": {"category": "equipment"},
            },
            "components": {
                "minecraft:icon": {"textures": {"default": "qol_mod_menu"}},
                "minecraft:max_stack_size": 1,
            },
        },
    }, indent=2) + "\n", encoding="utf-8")

    # Recipe definition (paper + stick)
    rec_path = BP / "recipes" / "qol_mod_menu.json"
    rec_path.write_text(json.dumps({
        "format_version": "1.21.60",
        "minecraft:recipe_shapeless": {
            "description": {"identifier": "qol:mod_menu"},
            "tags": ["crafting_table"],
            "unlock": {"context": "AlwaysUnlocked"},
            "ingredients": [
                {"item": "minecraft:paper"},
                {"item": "minecraft:stick"},
            ],
            "result": {"item": "qol:mod_menu", "count": 1},
        },
    }, indent=2) + "\n", encoding="utf-8")

    # 16x16 item icon (compact atlas/compass book)
    im, d = new_px(16, TRANS)
    d.rectangle([2, 1, 13, 14], fill=(42, 68, 108, 255), outline=(18, 26, 44, 255))
    d.rectangle([3, 12, 12, 13], fill=(232, 224, 198, 255))
    d.line([(4, 2), (4, 11)], fill=(28, 46, 76, 255))
    d.ellipse([6, 4, 11, 9], fill=(214, 220, 228, 255), outline=(28, 42, 66, 255))
    d.point((9, 5), fill=(228, 52, 52, 255))
    d.point((8, 6), fill=(228, 52, 52, 255))
    d.point((9, 7), fill=(62, 138, 212, 255))
    d.point((8, 8), fill=(62, 138, 212, 255))
    icon_dir = RP / "textures" / "items"
    icon_dir.mkdir(parents=True, exist_ok=True)
    im.save(icon_dir / "qol_mod_menu.png")

    # Register in item_texture.json
    atlas_path = RP / "textures" / "item_texture.json"
    atlas = json.loads(atlas_path.read_text(encoding="utf-8"))
    atlas["texture_data"]["qol_mod_menu"] = {"textures": "textures/items/qol_mod_menu"}
    atlas_path.write_text(json.dumps(atlas, indent=2) + "\n", encoding="utf-8")

    # Register in en_US.lang
    lang_path = RP / "texts" / "en_US.lang"
    lines = [l for l in lang_path.read_text(encoding="utf-8").splitlines() if not l.startswith("item.qol:mod_menu=")]
    lines.append("item.qol:mod_menu=Pack Menu")
    lang_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_preview(atlas: Image.Image):
    """Render a side-by-side Square + Circular Xaero-style minimap contact sheet outside the repo."""
    PREVIEW_OUT.parent.mkdir(parents=True, exist_ok=True)
    W, H = 960, 560
    canvas = Image.new("RGBA", (W, H), (104, 134, 188, 255))
    cd = ImageDraw.Draw(canvas)

    # Try system monospace font; fall back gracefully
    try:
        font_lg = ImageFont.truetype("/System/Library/Fonts/Supplemental/Courier New Bold.ttf", 26)
        font_md = ImageFont.truetype("/System/Library/Fonts/Supplemental/Courier New Bold.ttf", 17)
        font_sm = ImageFont.truetype("/System/Library/Fonts/Supplemental/Courier New Bold.ttf", 14)
    except Exception:
        font_lg = font_md = font_sm = ImageFont.load_default()

    cd.text((W // 2, 26), "HORTOMAN PACK — MINIMAP PREVIEW (GLYPH + FRAME + ARROW)", fill=WHITE, font=font_lg, anchor="mm")

    ui = RP / "textures" / "ui"
    frame_sq = Image.open(ui / "qol_map_frame_sq.png").convert("RGBA")
    frame_circ = Image.open(ui / "qol_map_frame_circ.png").convert("RGBA")
    bg_sq = Image.open(ui / "qol_map_bg_sq.png").convert("RGBA")
    bg_circ = Image.open(ui / "qol_map_bg_circ.png").convert("RGBA")
    pill = Image.open(ui / "qol_map_pill_bg.png").convert("RGBA")
    btn_open = Image.open(ui / "qol_map_btn_open.png").convert("RGBA")
    arrow_ne = Image.open(ui / "qol_map_arrow_10.png").convert("RGBA")

    def sample_glyph(code: int) -> Image.Image:
        idx = code - 0xE100
        cx, cy = (idx % 16) * 16, (idx // 16) * 16
        return atlas.crop((cx, cy, cx + 16, cy + 16))

    def fake_terrain(n: int, cell: int, circular: bool) -> Image.Image:
        img = Image.new("RGBA", (n * cell, n * cell), TRANS)
        d = ImageDraw.Draw(img)
        hc = (n - 1) / 2.0
        for r in range(n):
            for c in range(n):
                if circular and (c - hc) ** 2 + (r - hc) ** 2 > (hc + 0.35) ** 2:
                    continue
                river = abs((c - n * 0.45) - math.sin(r * 0.28) * 3.8)
                snow = (c < n * 0.24 and r < n * 0.36) or (c < n * 0.14 and r > n * 0.62)
                village = (r in range(8, 13) and c in range(15, 20)) or (r in range(14, 18) and c in range(7, 11))
                forest = ((r * 7 + c * 13) % 11 in (0, 1, 2)) and river > 2.8 and not snow
                if river < 1.3:
                    col = (46, 92, 182, 255)
                elif river < 2.2:
                    col = (68, 132, 224, 255)
                elif river < 2.9:
                    col = (218, 204, 152, 255)
                elif snow:
                    col = (232, 238, 242, 255) if (r + c) % 3 else (204, 212, 220, 255)
                elif village:
                    col = (128, 88, 52, 255)
                elif forest:
                    col = (48, 108, 44, 255) if (r ^ c) & 1 else (62, 132, 54, 255)
                else:
                    col = (94, 156, 76, 255) if ((r * 3 + c) % 5) else (76, 134, 64, 255)
                d.rectangle([c * cell, r * cell, (c + 1) * cell - 1, (r + 1) * cell - 1], fill=col)
        return img

    def draw_side(cx: int, title: str, circular: bool):
        n = 29
        cell = 11
        map_sz = n * cell
        x0 = cx - map_sz // 2
        y0 = 96

        # Background + terrain + bezel
        bg = (bg_circ if circular else bg_sq).resize((map_sz + 14, map_sz + 14), Image.NEAREST)
        canvas.alpha_composite(bg, (x0 - 7, y0 - 7))
        terr = fake_terrain(n, cell, circular)
        canvas.alpha_composite(terr, (x0, y0))

        if circular:
            # Place crisp 2x2 mob heads matching Xaero circular view
            heads = [
                (0xE140, 7, 7),   # creeper
                (0xE154, 14, 5),  # villager
                (0xE158, 12, 11), # iron golem
                (0xE15C, 13, 21), # cow
                (0xE168, 18, 22), # chicken
                (0xE148, 17, 15), # skeleton
                (0xE178, 22, 13), # fish
                (0xE190, 9, 17),  # ant
            ]
            for base, hc, hr in heads:
                for i, (ox, oy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
                    g = sample_glyph(base + i).resize((cell, cell), Image.NEAREST)
                    canvas.alpha_composite(g, (x0 + (hc + ox) * cell, y0 + (hr + oy) * cell))
            canvas.alpha_composite(sample_glyph(0xE112).resize((cell, cell), Image.NEAREST), (x0 + 8 * cell, y0 + 13 * cell))
            canvas.alpha_composite(sample_glyph(0xE113).resize((cell, cell), Image.NEAREST), (x0 + 21 * cell, y0 + 9 * cell))
        else:
            # Dots + crosshair + waypoints matching Xaero square view
            dots = [
                (0xE115, 5, 4), (0xE115, 8, 9), (0xE115, 11, 20), (0xE115, 14, 21),
                (0xE115, 18, 19), (0xE115, 22, 23), (0xE114, 6, 15), (0xE114, 21, 7),
                (0xE116, 15, 10), (0xE117, 19, 13),
            ]
            for code, dc, dr in dots:
                g = sample_glyph(code).resize((cell, cell), Image.NEAREST)
                canvas.alpha_composite(g, (x0 + dc * cell, y0 + dr * cell))
            canvas.alpha_composite(sample_glyph(0xE111).resize((cell, cell), Image.NEAREST), (x0 + 2 * cell, y0 + 26 * cell))
            canvas.alpha_composite(sample_glyph(0xE113).resize((cell, cell), Image.NEAREST), (x0 + 24 * cell, y0 + 12 * cell))
            canvas.alpha_composite(sample_glyph(0xE110).resize((cell + 4, cell + 4), Image.NEAREST), (x0 + 14 * cell - 2, y0 + 14 * cell - 2))

        fr = (frame_circ if circular else frame_sq).resize((map_sz + 18, map_sz + 18), Image.NEAREST)
        canvas.alpha_composite(fr, (x0 - 9, y0 - 9))

        # Red directional arrow on circular map
        if circular:
            ar = arrow_ne.resize((36, 36), Image.NEAREST)
            canvas.alpha_composite(ar, (cx - 18, y0 + map_sz // 2 - 18))

        # Compass labels N / S / W / E
        for ch, px, py, col in (
            ("N", cx, y0 - 7, (255, 245, 190, 255)),
            ("S", cx, y0 + map_sz + 8, WHITE),
            ("W", x0 - 9, y0 + map_sz // 2, WHITE),
            ("E", x0 + map_sz + 9, y0 + map_sz // 2, WHITE),
        ):
            cd.text((px + 1, py + 1), ch, fill=OUTLINE, font=font_md, anchor="mm")
            cd.text((px, py), ch, fill=col, font=font_md, anchor="mm")

        # Touch collapse button at top-right outer corner
        btn = btn_open.resize((26, 26), Image.NEAREST)
        canvas.alpha_composite(btn, (x0 + map_sz - 12, y0 - 16))

        # Coords + Context Pill below
        pw, ph = 290, 48
        pimg = pill.resize((pw, ph), Image.NEAREST)
        canvas.alpha_composite(pimg, (cx - pw // 2, y0 + map_sz + 24))
        cd.text((cx, y0 + map_sz + 39), "3365, 63, 2066   NE", fill=WHITE, font=font_sm, anchor="mm")
        ctx = "Surface  !2  * 42m E" if circular else "Surface  !2  Spawn 120m S"
        cd.text((cx, y0 + map_sz + 58), ctx, fill=(132, 236, 178, 255), font=font_sm, anchor="mm")

        cd.text((cx, 66), title, fill=(242, 246, 255, 255), font=font_md, anchor="mm")

    draw_side(245, "Square 29x29 · Dots + Crosshair", False)
    draw_side(715, "Circle 29x29 · Mob Heads + Red Arrow", True)

    canvas.convert("RGB").save(PREVIEW_OUT)


def main():
    font_dir = RP / "font"
    font_dir.mkdir(parents=True, exist_ok=True)
    atlas = build_glyph_atlas()
    atlas.save(font_dir / "glyph_E1.png")
    build_frames_and_bg()
    build_arrows()
    build_menu_icons()
    build_mod_menu_item()
    build_preview(atlas)
    print("Generated minimap glyph atlas, frames, arrows, menu icons, qol:mod_menu, and preview.")


if __name__ == "__main__":
    main()
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
