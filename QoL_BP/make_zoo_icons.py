"""The pictures of the zoo's menus: one for each destination of Zoo Map (the list `doors` in scripts/zoo_isles.js) and one for Zoo Map itself. Drawn here by hand, point by point, 64 x 64.
Each is told by its outline alone, because on the wheel it is no larger than a fingernail: a temple front, a beast on a stand, a beast on a chest of drawers, a tree by a path, a flag, a flask, a folded map.
Run from anywhere: uv run --with pillow python QoL_BP/make_zoo_icons.py   (writes QoL_RP/textures/ui/menu/zoo_*.png and nothing else)"""
import os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "QoL_RP", "textures", "ui", "menu")
INK, CLEAR = (9, 12, 20, 255), (0, 0, 0, 0)


def plate():
    """the iron rim and the slate ground all the keys of the pack have"""
    im = Image.new("RGBA", (64, 64), CLEAR); d = ImageDraw.Draw(im)
    cut = lambda a, c, fill: d.polygon([(a + c, a), (63 - a - c, a), (63 - a, a + c), (63 - a, 63 - a - c), (63 - a - c, 63 - a), (a + c, 63 - a), (a, 63 - a - c), (a, a + c)], fill=fill)
    cut(0, 6, INK); cut(1, 6, (128, 120, 112, 255)); cut(2, 6, (92, 86, 82, 255)); cut(4, 5, INK); cut(5, 5, (33, 42, 62, 255))
    d.line([(8, 1), (55, 1)], fill=(170, 162, 150, 255)); d.line([(8, 62), (55, 62)], fill=(62, 58, 58, 255))
    return im


def on_plate(draw):
    """what `draw` paints, with a dark line round it, on the plate"""
    fig = Image.new("RGBA", (64, 64), CLEAR); draw(ImageDraw.Draw(fig), fig)
    inside = Image.new("L", (64, 64), 0); ImageDraw.Draw(inside).polygon([(11, 6), (52, 6), (57, 11), (57, 52), (52, 57), (11, 57), (6, 52), (6, 11)], fill=255); fig.paste(CLEAR, (0, 0), inside.point(lambda v: 255 - v))
    a = fig.getchannel("A").point(lambda v: 255 if v else 0); rim = Image.new("L", (64, 64), 0)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)): rim.paste(255, (dx, dy), a)
    im = plate(); im.paste(INK, (0, 0), rim); im.alpha_composite(fig); return im


def beast(d, skin, light, dark, eye, dx=0, dy=0):
    """a hunter on two legs, seen from its left: big head, tail held out"""
    P = lambda *pts: [(x + dx, y + dy) for x, y in pts]
    d.polygon(P((51, 21), (44, 23), (38, 20), (31, 19), (24, 21), (20, 27), (23, 32), (30, 34), (37, 32), (43, 27), (51, 23)), fill=skin)      # body and tail
    d.polygon(P((24, 24), (22, 18), (24, 13), (29, 14), (31, 20)), fill=skin)                                                                 # neck
    d.polygon(P((11, 13), (14, 10), (21, 8), (27, 10), (29, 14), (26, 18), (19, 18), (12, 17)), fill=skin)                                   # head
    d.polygon(P((13, 19), (20, 19), (25, 18), (24, 21), (16, 21)), fill=dark)                                                                 # lower jaw
    for x in (13, 16, 19): d.point(P((x, 18)), fill=(244, 240, 222, 255))
    d.polygon(P((29, 30), (38, 28), (38, 34), (34, 36), (35, 41), (31, 41), (31, 36)), fill=skin); d.polygon(P((24, 31), (29, 32), (28, 36), (28, 41), (24, 41), (25, 36)), fill=dark)
    d.rectangle(P((28, 40), (35, 41)), fill=skin); d.rectangle(P((21, 40), (28, 41)), fill=dark)                                              # feet
    d.line(P((21, 27), (17, 29)), fill=dark, width=2)                                                                                         # arm
    d.line(P((15, 10), (21, 8), (26, 10)), fill=light); d.line(P((31, 19), (38, 20), (44, 23), (50, 21)), fill=light); d.line(P((24, 33), (30, 34), (36, 32)), fill=dark)
    for x, y in ((29, 23), (33, 22), (37, 23), (41, 24)): d.line(P((x, y), (x - 1, y + 3)), fill=dark)
    d.rectangle(P((20, 11), (21, 12)), fill=eye)


def museum(d, im):
    a, b, c, e = (236, 224, 196, 255), (202, 184, 148, 255), (150, 130, 100, 255), (98, 82, 66, 255)
    d.polygon([(32, 9), (54, 21), (9, 21)], fill=a); d.polygon([(32, 13), (46, 20), (17, 20)], fill=c); d.ellipse([29, 14, 34, 19], fill=(240, 190, 70, 255)); d.point((30, 15), fill=(255, 240, 170, 255))
    d.rectangle([10, 22, 53, 25], fill=b); d.line([(10, 22), (53, 22)], fill=a)
    d.rectangle([13, 26, 50, 46], fill=e); d.rectangle([28, 30, 35, 46], fill=(24, 22, 30, 255)); d.rectangle([29, 31, 34, 46], fill=(255, 196, 92, 255)); d.rectangle([31, 35, 32, 46], fill=(190, 120, 50, 255))
    for x in (12, 21, 37, 46): d.rectangle([x, 26, x + 5, 46], fill=b); d.line([(x + 1, 27), (x + 1, 45)], fill=a); d.line([(x + 5, 27), (x + 5, 45)], fill=c); d.rectangle([x, 26, x + 5, 27], fill=a); d.rectangle([x, 45, x + 5, 46], fill=a)
    for n, y in enumerate((47, 50, 53)): d.rectangle([10 - n, y, 53 + n, y + 2], fill=b); d.line([(10 - n, y), (53 + n, y)], fill=a)


def active(d, im):
    beast(d, (92, 190, 92, 255), (170, 236, 130, 255), (48, 122, 74, 255), (255, 214, 70, 255), 1, 1)
    a, b, c = (224, 196, 120, 255), (184, 146, 74, 255), (116, 86, 44, 255)
    d.rectangle([14, 43, 50, 46], fill=b); d.line([(14, 43), (50, 43)], fill=a); d.rectangle([18, 47, 46, 51], fill=c); d.rectangle([28, 48, 36, 50], fill=a); d.rectangle([14, 52, 50, 55], fill=b); d.line([(14, 52), (50, 52)], fill=a)


def archive(d, im):
    beast(d, (150, 160, 178, 255), (206, 214, 226, 255), (98, 108, 128, 255), (60, 68, 86, 255), 1, -2)
    a, b, c = (176, 124, 74, 255), (132, 86, 50, 255), (84, 52, 32, 255)
    d.rectangle([11, 40, 53, 55], fill=b); d.line([(11, 40), (53, 40)], fill=a); d.line([(11, 55), (53, 55)], fill=c)
    for x in (13, 33):
        for y in (42, 49): d.rectangle([x, y, x + 18, y + 5], fill=c); d.rectangle([x + 1, y, x + 17, y + 4], fill=a); d.rectangle([x + 6, y + 1, x + 12, y + 3], fill=(244, 232, 200, 255)); d.line([(x + 7, y + 2), (x + 11, y + 2)], fill=(120, 110, 100, 255))


def nature(d, im):
    g, l, k = (62, 148, 66, 255), (122, 204, 84, 255), (34, 96, 58, 255)
    d.pieslice([2, 38, 61, 80], 180, 360, fill=(82, 158, 70, 255)); d.rectangle([0, 56, 63, 63], fill=CLEAR); d.line([(20, 40), (32, 38), (44, 40)], fill=l)
    for y in range(40, 56): w = 1 + (y - 40) * 0.5; x = 44 - (y - 40) * 0.35 + (4 if 43 < y < 50 else 2 if y in (42, 43, 50, 51) else 0); d.line([(x - w, y), (x + w, y)], fill=(226, 192, 124, 255)); d.point((x + w, y), fill=(166, 126, 74, 255))
    d.polygon([(22, 32), (28, 32), (28, 45), (31, 48), (18, 48), (22, 45)], fill=(128, 82, 46, 255)); d.line([(23, 34), (23, 46)], fill=(176, 122, 70, 255))
    for x0, y0, x1, y1, f in ((9, 19, 28, 36, k), (23, 19, 42, 36, k), (14, 9, 36, 30, g), (10, 18, 25, 33, g), (26, 18, 40, 32, g), (16, 11, 29, 21, l), (12, 20, 19, 26, l)): d.ellipse([x0, y0, x1, y1], fill=f)
    for x, y in ((27, 25), (33, 23), (21, 28), (30, 29), (36, 28)): d.rectangle([x, y, x + 1, y], fill=k)
    for x, y in ((19, 31), (30, 20), (35, 32)): d.rectangle([x, y, x + 2, y + 2], fill=(226, 70, 62, 255)); d.point((x, y), fill=(255, 170, 150, 255))


def games(d, im):
    for i in range(6):                                            # six columns of cloth, each a little higher or lower: the wind
        x, up = 18 + i * 6, (0, -2, -3, -1, 1, 2)[i]
        for j in range(5):
            y = 13 + j * 5 + up; dark = (i + j) % 2; d.rectangle([x, y, x + 5, y + 4], fill=((40, 46, 62, 255) if dark else (244, 242, 232, 255)) if i not in (2, 5) else ((26, 30, 44, 255) if dark else (202, 200, 196, 255)))
    d.rectangle([13, 10, 17, 55], fill=(216, 160, 62, 255)); d.line([(14, 10), (14, 55)], fill=(255, 220, 130, 255)); d.line([(17, 10), (17, 55)], fill=(140, 92, 36, 255)); d.ellipse([12, 7, 18, 12], fill=(255, 206, 86, 255))
    for x, h, f in ((26, 7, (196, 204, 216, 255)), (35, 12, (250, 198, 70, 255)), (44, 5, (204, 126, 70, 255))): d.rectangle([x, 55 - h, x + 8, 55], fill=f); d.line([(x, 55 - h), (x + 8, 55 - h)], fill=(255, 246, 214, 255))      # the three steps of the winners


def hall(d, im):
    glass, edge, liquid, top = (150, 190, 214, 110), (206, 234, 246, 255), (64, 214, 190, 255), (150, 250, 220, 255)
    d.polygon([(27, 13), (36, 13), (36, 26), (51, 50), (48, 55), (15, 55), (12, 50), (27, 26)], fill=(58, 84, 112, 255))
    d.polygon([(22, 37), (41, 37), (49, 50), (47, 53), (16, 53), (14, 50)], fill=liquid); d.polygon([(41, 37), (49, 50), (47, 53), (38, 53), (43, 49)], fill=(34, 150, 150, 255)); d.line([(22, 37), (41, 37)], fill=top, width=2)
    d.line([(27, 14), (27, 26), (12, 50), (15, 55), (48, 55), (51, 50), (36, 26), (36, 14)], fill=edge, width=2); d.rectangle([24, 9, 39, 13], fill=edge); d.line([(24, 13), (39, 13)], fill=(120, 160, 186, 255))
    for x, y, r in ((22, 46, 2), (31, 43, 3), (38, 48, 1), (29, 31, 2), (34, 24, 1)): d.ellipse([x - r, y - r, x + r, y + r], fill=top); d.point((x - r + 1, y - r + 1), fill=(255, 255, 255, 255))
    for n, y in enumerate((30, 34, 38, 42, 46)): d.line([(34 + n * 2, y + 0), (37 + n * 2, y + 0)], fill=edge)


def whole(d, im):
    sea, deep, land, sand = (86, 176, 214, 255), (54, 132, 180, 255), (104, 190, 84, 255), (238, 214, 150, 255)
    for i, (x, up) in enumerate(((9, 3), (24, 0), (39, 3))):      # three folds, every second one turned away from the light
        r = 15; slope = -3 if i % 2 == 0 else 3; y = 12 + up
        d.polygon([(x, y), (x + r, y + slope), (x + r, y + 38 + slope), (x, y + 38)], fill=sand); d.polygon([(x + (2 if i == 0 else 0), y + 3), (x + r - (2 if i == 2 else 0), y + 3 + slope), (x + r - (2 if i == 2 else 0), y + 35 + slope), (x + (2 if i == 0 else 0), y + 35)], fill=deep if i % 2 else sea)
    for x, y, w, h in ((13, 18, 10, 8), (38, 17, 11, 9), (13, 36, 9, 8), (37, 35, 13, 9)): d.ellipse([x - 1, y - 1, x + w + 1, y + h + 1], fill=sand); d.ellipse([x, y, x + w, y + h], fill=land)
    for x, y in ((25, 23), (29, 24), (33, 23), (24, 39), (28, 37), (32, 38), (18, 29), (18, 33), (43, 29), (43, 32)): d.rectangle([x, y, x + 1, y + 1], fill=(250, 246, 226, 255))
    d.polygon([(43, 30), (36, 18), (37, 12), (43, 8), (49, 12), (50, 18)], fill=(224, 58, 52, 255)); d.line([(38, 17), (38, 13), (43, 9)], fill=(255, 150, 130, 255)); d.ellipse([40, 12, 46, 18], fill=(255, 244, 226, 255))


if __name__ == "__main__":
    for name, draw in {"zoo_map": whole, "zoo_museum": museum, "zoo_active": active, "zoo_archive": archive, "zoo_nature": nature, "zoo_games": games, "zoo_tests": hall}.items(): on_plate(draw).save(f"{OUT}/{name}.png", optimize=True)
