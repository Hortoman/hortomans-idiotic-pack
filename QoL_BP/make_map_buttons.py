#!/usr/bin/env python3
"""The signs of the map's own buttons (hud_gen.py draws the buttons, hud_buttons.js presses them): back to me, zoom with its five steps, hide,
and what lies under the compass at rest and under a finger.

  uv run -q --with pillow python make_map_buttons.py        (from QoL_BP)
"""
import os

from PIL import Image

from make_ui_lab_assets import OUT_DIR, SIGN_COLOURS, sign

ME = (
    "......###......",
    "......#w#......",
    "....###w###....",
    "...#wwwwwww#...",
    "..#ww#####ww#..",
    "..#w#.....#w#..",
    "###w#.rrr.#w###",
    "#www#.rrr.#www#",
    "###w#.rrr.#w###",
    "..#w#.....#w#..",
    "..#ww#####ww#..",
    "...#wwwwwww#...",
    "....###w###....",
    "......#w#......",
    "......###......",
)
LENS = (
    "...#####.......",
    "..#wwwww#......",
    ".#wbbbbbw#.....",
    "#wbwwbbbbw#....",
    "#wbwbbbbbw#....",
    "#wbbbbbbbw#....",
    "#wbbbbbbbw#....",
    "#wbbbbbbbw##...",
    ".#wbbbbbwgg#...",
    "..#wwwww#ggg#..",
    "...#####.#ggg#.",
    "..........#ggg#",
    "...........###.",
)
# The two small signs on the corners of the minimap, without a plate: four points to three units of the screen.
RIM_LENS = (
    "....######....",
    "...#wwwwww#...",
    "..#wwbbbbww#..",
    ".#wwbwwbbbww#.",
    ".#wbbwbbbbbw#.",
    ".#wbbbbbbbbw#.",
    ".#wbbbbbbbbw#.",
    ".#wwbbbbbbww#.",
    "..#wwbbbbww#..",
    "...#wwwwwwgg#.",
    "....######ggg#",
    "..........#gg#",
    "...........##.",
)
RIM_HIDE = (
    "............###.",
    "...........#rr#.",
    "....#######rr#..",
    "..##wwwwwwrr#...",
    ".#wwww###rrw##..",
    "#wwww#b#rr#www#.",
    "#wwww##rr##www#.",
    ".#wwwwrr##www#..",
    "..##wrrwwww##...",
    "...#rr#####.....",
    "..#rr#..........",
    "..###...........",
)


def drawn(rows, width=None) -> Image.Image:
    img = Image.new("RGBA", (width or len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                img.putpixel(((img.width - len(row)) // 2 + x, y), SIGN_COLOURS[c])
    return img


def rim_zoom(level: int, levels: int = 5) -> Image.Image:
    """The lens over its five steps, lit as far as the map looks."""
    lens = drawn(RIM_LENS, 21)
    img = Image.new("RGBA", (21, 18), (0, 0, 0, 0))
    img.alpha_composite(lens)
    img.paste(SIGN_COLOURS["#"], (0, 14, 21, 18))
    for i in range(levels):
        img.paste(SIGN_COLOURS["g"] if i < level else (122, 120, 116, 255), (1 + 4 * i, 15, 4 + 4 * i, 17))
    return img


def soft(s: int = 60, r: float = 20, edge: float = 6, strength: int = 80) -> Image.Image:
    """The shadow under the compass: all that is left of its plate."""
    img, c = Image.new("RGBA", (s, s), (0, 0, 0, 0)), (s - 1) / 2
    for y in range(s):
        for x in range(s):
            far = ((x - c) ** 2 + (y - c - 1) ** 2) ** 0.5
            img.putpixel((x, y), (12, 12, 16, round(strength * max(0, min(1, (r + edge - far) / edge)))))
    return img


def glow(s: int = 60) -> Image.Image:
    """Under a finger: a pale disc with a light rim, so that he sees the tap arrive."""
    img, c = Image.new("RGBA", (s, s), (0, 0, 0, 0)), (s - 1) / 2
    for y in range(s):
        for x in range(s):
            far = ((x - c) ** 2 + (y - c) ** 2) ** 0.5
            a = 90 if far < 25 else 220 if far < 27.5 else max(0, 220 - 90 * (far - 27.5))
            img.putpixel((x, y), (255, 240, 190, round(a)))
    return img


def zoom(level: int, levels: int = 5) -> Image.Image:
    """A magnifying glass over as many lit steps as the map looks far: one is Close, all five are Far."""
    img = Image.new("RGBA", (26, 26), (0, 0, 0, 0))
    lens = sign(26, LENS, SIGN_COLOURS)
    img.alpha_composite(lens.crop((0, 4, 26, 26)))
    for i in range(levels):
        for y in range(18, 22):
            for x in range(4):
                edge = y in (18, 21) or x in (0, 3)
                img.putpixel((3 + 4 * i + x, y), SIGN_COLOURS["#"] if edge else (SIGN_COLOURS["g"] if i < level else (122, 120, 116, 255)))
    return img


def main():
    save = lambda name, img: img.save(os.path.join(OUT_DIR, f"{name}.png"), "PNG")
    save("qol_sign_me", sign(18, ME, SIGN_COLOURS))
    save("qol_rim_hide", drawn(RIM_HIDE))
    save("qol_btn_soft", soft())
    save("qol_btn_glow", glow())
    for n in range(1, 6):
        save(f"qol_sign_far_{n}", zoom(n))
        save(f"qol_rim_zoom_{n}", rim_zoom(n))


if __name__ == "__main__":
    main()
