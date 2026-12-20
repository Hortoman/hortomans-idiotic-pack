#!/usr/bin/env python3
"""Draws QoL_RP/textures/ui/qol_banner_chicken_jockey.png (512x128): the event banner. Original art (a tiny pixel chicken + text)."""
import os
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__))
W, H = 512, 128
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((4, 14, W - 4, H - 14), 14, fill=(20, 12, 8, 215), outline=(255, 190, 40, 255), width=4)
# 12x12 pixel chicken: W white, R red, Y yellow, K eye, . empty
CH = ["....RR......", "...RRWW.....", "..WWWKWW....", "..WWWWWYY...", "..WWWWWW....", ".WWWWWWWW...", "WWWWWWWWWW..", "WWWWWWWWWW..", ".WWWWWWWW...", "...WWWWW....", "....Y..Y....", "...YY.YY...."]
COL = {"W": (250, 250, 250, 255), "R": (220, 30, 30, 255), "Y": (255, 190, 40, 255), "K": (10, 10, 10, 255)}
S = 5
def chicken(x0, y0, flip=False):
    for r, row in enumerate(CH):
        for c, ch in enumerate(row):
            if ch in COL:
                cc = (len(row) - 1 - c) if flip else c
                d.rectangle((x0 + cc * S, y0 + r * S, x0 + cc * S + S - 1, y0 + r * S + S - 1), fill=COL[ch])
chicken(18, 34); chicken(W - 18 - 12 * S, 34, True)
font = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", 40)
text = "CHICKEN JOCKEY"
bb = d.textbbox((0, 0), text, font=font)
x, y = (W - (bb[2] - bb[0])) // 2 - bb[0], (H - (bb[3] - bb[1])) // 2 - bb[1]
for ox, oy in [(-3, 0), (3, 0), (0, -3), (0, 3), (3, 3), (-3, -3), (3, -3), (-3, 3)]:
    d.text((x + ox, y + oy), text, font=font, fill=(60, 20, 0, 255))
d.text((x, y), text, font=font, fill=(255, 215, 60, 255))
im.save(os.path.join(here, "..", "QoL_RP", "textures", "ui", "qol_banner_chicken_jockey.png"))
print("banner written")
