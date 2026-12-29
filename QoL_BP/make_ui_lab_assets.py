#!/usr/bin/env python3
"""Deterministic RGBA PNG + 9-slice JSON asset generator for UI Lab v1 chrome.

Generates ONLY new UI chrome assets under ../QoL_RP/textures/ui/ and never touches
existing artisan bezels, compass dials, arrows, or archived v2.57 UI assets.

Run with Pillow:
  uv run -q --with pillow python QoL_BP/make_ui_lab_assets.py
"""
import json
import math
import os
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


def make_wheel_bg() -> Image.Image:
    """192x192 translucent obsidian radial disc with concentric brass rings & 6 hex ticks."""
    s = 192
    c = s / 2.0
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Outer obsidian disc
    d.ellipse([6, 6, s - 7, s - 7], fill=(11, 15, 23, 168), outline=(156, 120, 60, 220), width=2)
    # Secondary inner ring
    d.ellipse([12, 12, s - 13, s - 13], outline=(56, 189, 248, 70), width=1)
    # Inner hub ring
    d.ellipse([54, 54, s - 55, s - 55], fill=(14, 19, 28, 185), outline=(156, 120, 60, 195), width=2)
    # 6 hex sector ticks at 0, 60, 120, 180, 240, 300 degrees (slot 0 top)
    for k in range(6):
        ang = math.radians(k * 60 - 90)
        x0, y0 = c + math.cos(ang) * 44, c + math.sin(ang) * 44
        x1, y1 = c + math.cos(ang) * 86, c + math.sin(ang) * 86
        d.line([(x0, y0), (x1, y1)], fill=(214, 174, 96, 105), width=2)
    return img


def make_hud_btn(pressed: bool = False) -> Image.Image:
    """24x24 top-bar Pack Hub / Quick Wheel icon matching vanilla Android top-center buttons."""
    s = 24
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bg = (14, 20, 30, 235) if pressed else (22, 28, 39, 225)
    rim = (108, 86, 46, 255) if pressed else (168, 132, 68, 255)
    hi = (66, 80, 102, 200) if pressed else (224, 190, 114, 255)
    sh = (22, 28, 39, 240) if pressed else (10, 12, 16, 245)
    d.rectangle([0, 0, s - 1, s - 1], fill=(10, 12, 16, 245))
    d.rectangle([1, 1, s - 2, s - 2], fill=rim)
    d.line([(1, 1), (s - 2, 1)], fill=hi)
    d.line([(1, s - 2), (s - 2, s - 2)], fill=sh)
    d.rectangle([3, 3, s - 4, s - 4], fill=bg)
    # 4-point cyan compass star (shifted down 1px when pressed)
    cy = 12 if not pressed else 13
    cx = 12
    star = [
        (cx, cy - 6), (cx + 2, cy - 2),
        (cx + 6, cy), (cx + 2, cy + 2),
        (cx, cy + 6), (cx - 2, cy + 2),
        (cx - 6, cy), (cx - 2, cy - 2),
    ]
    d.polygon(star, fill=(56, 189, 248, 255), outline=(224, 242, 254, 255))
    # Bright brass center jewel
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=(245, 202, 102, 255))
    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    save_nineslice("qol_dialog_bg", make_dialog_bg(), 8)
    save_nineslice("qol_pill_bg", make_pill_bg(), 6)
    save_nineslice("qol_card_on", make_glow_card((34, 197, 94), (34, 197, 94), 28, 210), 6)
    save_nineslice("qol_card_world", make_glow_card((245, 158, 11), (245, 158, 11), 26, 210), 6)
    save_nineslice("qol_card_danger", make_glow_card((239, 68, 68), (239, 68, 68), 26, 210), 6)
    save_nineslice("qol_tab_active", make_tab_active(), 6)
    save_nineslice("qol_dock_btn", make_dock_btn(), 6)
    make_wheel_bg().save(os.path.join(OUT_DIR, "qol_wheel_bg.png"), "PNG")
    make_hud_btn(False).save(os.path.join(OUT_DIR, "qol_hud_btn.png"), "PNG")
    make_hud_btn(True).save(os.path.join(OUT_DIR, "qol_hud_btn_pressed.png"), "PNG")
    print("generated 10 UI Lab textures in", OUT_DIR)


if __name__ == "__main__":
    main()
