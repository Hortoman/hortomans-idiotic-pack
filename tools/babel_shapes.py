#!/usr/bin/env python3
"""T40: three shapes for a new Tower of Babel, rough masses in today's pit, for him to choose from.   python3 tools/babel_shapes.py OUT.png"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "QoL_BP")]
from voxel_view import shoot
import babel_tower as T, babel_calc as C
from babel_view import RGB
W, H, O = 260, 384, 130
IDS = ["", "rock", "dirt", "grass", "brick", "sand", "pale", "red", "blue", "gold", "moss", "water", "dark", "wood", "bone"]
PAL = [(0, 0, 0, 0), (118, 116, 112, 1), (134, 96, 67, 1), (112, 146, 74, 1), (150, 104, 78, 1), (205, 186, 138, 1), (222, 210, 170, 1), (166, 84, 52, 1), (44, 96, 156, 1), (246, 208, 62, 1), (86, 112, 46, 1), (52, 95, 190, .7), (62, 56, 52, 1), (104, 78, 48, 1), (228, 222, 205, 1)]
I = {n: k for k, n in enumerate(IDS)}
x, z = np.meshgrid(np.arange(W) - O + .5, np.arange(W) - O + .5, indexing="ij")
sq = np.maximum(abs(x), abs(z)); ro = np.hypot(x, z); an = np.arctan2(z, x)
along = np.where(abs(x) > abs(z), z, x)                      # position along a square's face
rng = np.random.default_rng(4); soft = rng.random((W, W))
def blur(a, n):
    for _ in range(n): a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a
bumps = blur(soft, 30); bumps = (bumps - bumps.min()) / np.ptp(bumps); bump2 = blur(rng.random((W, W)), 6); bump2 = (bump2 - bump2.min()) / np.ptp(bump2)
def land(natural):
    g = T.new_grid(); T.pit(g); v = np.zeros((W, H, W), np.uint8)
    look = np.zeros(256, np.uint8)
    for k, i in T.ID.items(): look[i] = {"air": 0, "water": I["water"], "stone": I["rock"], "brick": I["brick"], "lamp": I["pale"]}.get(k, I["sand"])
    v[34:226, :, 34:226] = look[g].transpose(0, 2, 1)
    lift = np.clip((sq - 96) / 26, 0, 1) * bumps * 26 if natural else 0 * sq
    for y in range(120, 160):
        top = 127 + np.round(lift); out = sq > 96
        v[:, y][out & (y < top)] = I["dirt"]; v[:, y][out & (y == top)] = I["grass"]
    if natural:                                               # the rim crumbles: bites out of the edge, soil hanging in, green on the ledges
        for y in range(70, 130):
            bite = (sq > 80 - 0) & (sq < 97) & (bump2 > .66) & (y > 128 - (bump2 - .66) * 190 - (97 - sq) * .4)
            v[:, y][bite] = 0
        for y in range(3, 129):
            green = (v[:, y] == I["sand"]) & (v[:, y + 1] == 0) & (bumps > .55) & (soft > .35); v[:, y][green] = I["moss"]
    v[:, :, :][np.broadcast_to((sq < 48)[:, None, :], v.shape)] = 0; return v
def put(v, y, mask, name): v[:, y][mask] = I[name]
def ziggurat():
    v = land(True); stages = [(1, 62, 50), (62, 112, 45), (112, 158, 41), (158, 200, 37), (200, 240, 33), (240, 276, 29), (276, 306, 25)]
    colour = ["dark", "brick", "red", "sand", "brick", "blue", "pale"]
    for n, (y0, y1, r) in enumerate(stages):
        for y in range(y0, y1):
            b = r - (y - y0) // 16; niche = (abs(along) % 8 > 5) & (abs(along) < b - 4) & (y > y0 + 3) & (y < y1 - 5)
            body = sq < np.where(niche, b - 1.5, b); put(v, y, body, colour[n])
            if (y - y0) % 9 == 0: put(v, y, body & (sq > b - 3), "wood")
        put(v, y1 - 1, sq < r - (y1 - 1 - y0) // 16 + 1, "pale"); put(v, y1, (sq < r) & (sq > r - 3) & (abs(along) % 4 < 2), colour[n]); put(v, y1, (sq < r - 3) & (soft > .5), "moss")
    for y in range(1, 306):                                  # one long flight up the middle of every face, narrowing with height
        n = next(k for k, s in enumerate(stages) if s[0] <= y < s[1]); y0, y1, r = stages[n]; w = 7 - n * .6
        put(v, y, (abs(along) < w) & (sq < min(r + 5, r + (y1 - y) * .3)), "sand"); put(v, y, (abs(along) >= w) & (abs(along) < w + 1.5) & (sq < min(r + 6, r + 1 + (y1 - y) * .3)), "pale")
    for a in (-1, 1):                                         # the summit: an open court with four horned pylons
        for b in (-1, 1):
            for y in range(306, 330): put(v, y, (abs(x - a * 19) < 4 - (y - 306) / 9) & (abs(z - b * 19) < 4 - (y - 306) / 9), "blue" if y % 6 else "gold")
    for y in range(306, 309): put(v, y, (ro < 5), "dark")
    for y in range(309, 319): put(v, y, (abs(x) < 1) & (abs(z) < 1), "wood")
    return v
def bruegel():
    v = land(True); turn = 34
    for y in range(1, 318):
        r = 49 - y * .072; phase = (an / (2 * np.pi) + .5); ramp = ((y / turn + phase) % 1) * turn       # height above the ramp winding round
        ruin = y > 235 + 70 * np.cos(an - .9) * .5 + 45 * bump2                                         # one side never finished
        arch = (np.abs(((an * r / 7) % 1) - .5) < .27) & (ramp > 3) & (ramp < 12 - 14 * np.abs(((an * r / 7) % 1) - .5)); arch2 = (np.abs(((an * r / 5) % 1) - .5) < .22) & (ramp > 16) & (ramp < 23)
        butt = np.abs(((an * r / 14) % 1) - .5) > .44
        edge = r - ramp * .13 + butt * 1.5; body = ro < edge; deep = ro < edge - 5
        put(v, y, body, "brick" if y < 60 else "sand"); put(v, y, body & ((bump2 + y / 900) % .4 < .06), "red"); v[:, y][body & ~deep & (arch | arch2)] = 0; put(v, y, deep, "dark")
        put(v, y, body & (ro > edge - 5) & (ramp < 1.2), "pale"); put(v, y, body & (ro > edge - 4) & (ramp < 2.2) & (ramp >= 1.2) & (bump2 > .62), "moss")
        v[:, y][body & ruin & (ro > 13 + 10 * bump2)] = 0
        put(v, y, (ro < r - 6) & ruin & (ro > 13 + 10 * bump2) & (((an * 12 / np.pi).round() % 3 == 0) & (np.abs(((an * 12 / np.pi) % 1) - 0) < .12)) & (y < 292), "red")
        put(v, y, (ro < r + 3) & (ro > r + 1.5) & (np.abs((an * r / 6) % 1) < .15) & (an > .2) & (an < 1.7) & (y > 215) & (y < 300), "wood")
    for y in range(284, 384): v[:, y][ro < 24] = 0
    put(v, 284, ro < 21, "pale"); put(v, 285, (ro < 21) & (ro > 19) & (bump2 > .4), "brick")
    for y in range(285, 297): put(v, y, (abs(x) < 1) & (abs(z) < 1), "wood")
    return v
def risen():                                                  # today's storeys, grouped, pierced and grown over, with a wide top
    v = land(True)
    for y in range(1, 300):
        n = y // 10; grp = n // 5; r = 48 - n * .72 - grp * .4; f = y % 10; big = n % 5 == 4
        pil = (abs(along) % 12 > 9); arch = (np.abs(abs(along) % 12 - 4.5) < 3) & (f > 1) & (f < 8 - np.abs(abs(along) % 12 - 4.5)) & (abs(along) < r - 5)
        edge = r + (pil * 1.5 if not big else 0) + (2 if f > 7 and big else 0); body = sq < edge
        put(v, y, body, ("brick" if grp == 0 else "sand") if not big else "blue"); v[:, y][body & (sq > r - 5) & arch & (not big)] = 0; put(v, y, sq < r - 5, "dark")
        if f == 9: put(v, y, (sq < edge + 1) & (sq > r - 5), "gold" if big else "pale")
        if big: v[:, y][(sq > r - 6) & (sq < edge) & (abs(along) % 12 < 7) & (f < 6) & (f > 0)] = 0
        hang = (sq >= r) & (sq < r + 1.6) & (bumps > .5) & (blur(soft, 2) > .52) & (f > 3); put(v, y, hang & (v[:, y] == 0), "moss")
    r = 26
    for y in range(300, 306): put(v, y, (sq < r + 1) & ((sq > r - 2) | (y == 300)) & ((y < 304) | (abs(along) % 6 < 3)), "blue" if y == 301 else "pale")
    for a in (-1, 1):
        for b in (-1, 1):
            for y in range(300, 326): put(v, y, (abs(x - a * 22) < 3) & (abs(z - b * 22) < 3), "sand" if y < 324 else "gold")
    for y in range(301, 313): put(v, y, (abs(x) < 1) & (abs(z) < 1), "wood")
    return v
def today():
    v = land(False); g = T.new_grid(); T.pit(g); T.north_works(g); T.tower(g); look = np.zeros(256, np.uint8)
    for k, i in T.ID.items(): look[i] = {"air": 0, "water": I["water"], "stone": I["rock"], "brick": I["rock"], "moss": I["moss"], "azalea": I["moss"], "fazalea": I["moss"], "orange": I["red"], "cyan": I["blue"], "gold": I["gold"]}.get(k, I["sand"])
    v[34:226, :, 34:226] = look[g].transpose(0, 2, 1); return v
if __name__ == "__main__":
    w, h = 560, 860; sheet = Image.new("RGB", (w * 4, h + 380 + 50), (24, 26, 34)); d = ImageDraw.Draw(sheet); font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    for k, (name, f) in enumerate([("Today", today), ("A  Ziggurat: seven stages", ziggurat), ("B  Bruegel: winding, unfinished", bruegel), ("C  Today's tower, reborn", risen)]):
        v = f(); sheet.paste(shoot(v, PAL, (O + 235, 262, O + 190), (O, 212, O), w, h, 64), (w * k, 50)); sheet.paste(shoot(v, PAL, (O + 58, 352, O + 66), (O - 4, 298, O - 6), w - 6, 374, 62), (w * k + 3, h + 53)); d.text((w * k + 14, 8), name, font=font, fill="white"); print(name, flush=True)
    sheet.save(sys.argv[1])
