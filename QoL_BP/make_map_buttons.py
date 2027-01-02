#!/usr/bin/env python3
"""The signs of the map's own buttons (hud_gen.py draws the buttons, hud_buttons.js presses them): back to me, zoom with its five steps, hide.

  uv run -q --with pillow python make_map_buttons.py        (from QoL_BP)
"""
import os

from PIL import Image

from make_ui_lab_assets import OUT_DIR, SIGN_COLOURS, make_btn_plate, sign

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
HIDE = (
    "..............##.",
    ".............#rr#",
    "....#######.#rr#.",
    "..##wwwwwww#rr#..",
    ".#wwww###w#rr#w#.",
    "#wwww#bbb#rr#www#",
    "#www#bb##rr#wwww#",
    "#wwww#b#rr#wwwww#",
    ".#wwww#rr#wwwww#.",
    "..###rr#wwwww##..",
    "..#rr########....",
    ".#rr#............",
    "#rr#.............",
    ".##..............",
)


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
    save("qol_sign_hide", sign(26, HIDE, SIGN_COLOURS))
    for n in range(1, 6):
        save(f"qol_sign_far_{n}", zoom(n))
    for tail, pressed in (("", False), ("_pressed", True)):
        save(f"qol_btn_mini{tail}", make_btn_plate(26, pressed))


if __name__ == "__main__":
    main()
