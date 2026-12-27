#!/usr/bin/env python3
"""T9.2 (2026-12-27): three natural anthills as blocks, one block = one cube. PREVIEW ONLY. Run from QoL_BP: python3 design/anthills.py"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont
IMG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "images")
C = {"grass": (106, 150, 62), "dirt": (134, 96, 66), "coarse": (112, 82, 56), "packed": (168, 134, 90), "mud": (70, 58, 56), "sand": (206, 184, 130), "gravel": (136, 128, 124),
     "podzol": (92, 64, 34), "litter": (148, 92, 40), "litter2": (120, 72, 32), "log": (84, 62, 40), "hole": (18, 12, 10), "leaf": (64, 110, 44), "skin": (210, 160, 120), "shirt": (36, 150, 150), "legs": (48, 56, 120), "cobble": (150, 146, 140)}
R = 9

def ground(rnd):
    return {(x, -1, z): "grass" for x in range(-R, R + 1) for z in range(-R, R + 1)}
def dome(w, cx, cz, r, h, mats, rnd, power=2.0):
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            d = math.hypot(x - cx, z - cz) / r
            if d > 1: continue
            top = int(round(h * (1 - d ** power) + rnd.random() * 0.6))
            for y in range(top + 1): w[(x, y, z)] = rnd.choice(mats)
def mouth(w, cx, cz, wide, tall, deep=4):
    """a tunnel mouth facing the viewer (+z), big enough for a soldier"""
    zmax = max((z for (x, y, z) in w if x == cx and y == tall), default=cz) + 1
    for z in range(zmax + 1, R + 1):
        for x in range(cx, cx + wide):
            for y in range(tall): w.pop((x, y, z), None)
    for i in range(deep):
        for x in range(cx, cx + wide):
            for y in range(tall): w.pop((x, y, zmax - i), None)
    for x in range(cx, cx + wide):
        for y in range(tall): w[(x, y, zmax - deep)] = "hole"
        w[(x, -1, zmax - deep + 1)] = "coarse"

def fire(rnd):   # a low lumpy dome of turned earth, small breathing holes, no grass near it
    w = ground(rnd)
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            if math.hypot(x, z) < 7.5 + rnd.random(): w[(x, -1, z)] = rnd.choice(["coarse", "dirt"])
    dome(w, 0, 0, 6.2, 4, ["dirt", "dirt", "coarse", "packed"], rnd)
    for cx, cz, h in ((-3, -1, 4), (2, -3, 4), (3, 1, 3)): dome(w, cx, cz, 2.2, h, ["dirt", "packed"], rnd)
    for _ in range(7):
        x, z = rnd.randint(-4, 4), rnd.randint(-4, 2); y = max((y for (a, y, b) in w if a == x and b == z), default=-1)
        if y >= 1: w[(x, y, z)] = "hole"
    mouth(w, -1, 0, 2, 2); return w
def leafcutter(rnd):   # a wide field of craters, each a ring of thrown-out soil round a shaft, with a worn trail and cut leaves
    w = ground(rnd)
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            if math.hypot(x, z) < 8.5 + rnd.random(): w[(x, -1, z)] = rnd.choice(["coarse", "dirt", "packed"])
    for cx, cz in ((-4, -4), (4, -5), (-6, 2), (5, 1)):
        for x in range(-R, R + 1):
            for z in range(-R, R + 1):
                d = math.hypot(x - cx, z - cz)
                if 1.0 < d <= 2.6:
                    for y in range(2 if d < 2 else 1): w[(x, y, z)] = rnd.choice(["packed", "packed", "dirt"])
                elif d <= 1.0: w[(x, -1, z)] = "hole"
    dome(w, 0, -1, 3.6, 3, ["packed", "dirt"], rnd)
    mouth(w, -1, -1, 2, 2, 3)
    for z in range(3, R + 1):
        for x in (-1, 0): w[(x, -1, z)] = "packed"
        if rnd.random() < 0.6: w[(rnd.choice((-1, 0)), 0, z)] = "leaf"
    return w
def wood(rnd):   # a tall thatch of needles and twigs built against a stump
    w = ground(rnd)
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            if math.hypot(x, z) < 7 + 2 * rnd.random(): w[(x, -1, z)] = "podzol"
    dome(w, 0, -1, 5.6, 7, ["litter", "litter", "litter2", "podzol"], rnd, 1.25)
    for y in range(10):
        for x in (0, 1):
            for z in (-3, -2): w[(x, y, z)] = "log"
    for _ in range(14):
        x, z = rnd.randint(-5, 5), rnd.randint(-5, 4); y = max((y for (a, y, b) in w if a == x and b == z), default=-1)
        w[(x, y + 1, z)] = "log" if rnd.random() < 0.4 else "litter2"
    mouth(w, -1, -1, 2, 2); return w

def draw(w, title, S=17):
    w = dict(w)
    for y, m in ((0, "legs"), (1, "shirt"), (2, "skin")): w[(7, y, 6)] = m   # a player, about 2 blocks
    W, H = 40 * S, 30 * S; im = Image.new("RGB", (W, H), (152, 188, 212)); d = ImageDraw.Draw(im)
    cs, sn = math.cos(math.radians(28)), math.sin(math.radians(28))
    def P(x, y, z):
        u = x * cs - z * sn; v = x * sn + z * cs
        return (W / 2 + u * S * 1.35, H * 0.52 + v * S * 0.75 - y * S * 1.2)
    for (x, y, z) in sorted(w, key=lambda p: (p[0] * sn + p[2] * cs, p[1])):
        col = C[w[(x, y, z)]]; r = random.Random(x * 977 + y * 131 + z * 17).uniform(0.9, 1.08)
        for face, nb, k in (([(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)], (0, 1, 0), 1.12), ([(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], (0, 0, 1), 0.9), ([(1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0)], (1, 0, 0), 0.7)):
            if (x + nb[0], y + nb[1], z + nb[2]) in w: continue
            d.polygon([P(x + a, y + b, z + c) for a, b, c in face], fill=tuple(min(255, int(v * k * r)) for v in col), outline=tuple(int(v * k * 0.8) for v in col))
    d.rectangle([0, 0, W, 34], fill=(24, 20, 24)); d.text((10, 6), title, fill=(240, 240, 240), font=ImageFont.load_default(size=22))
    return im

if __name__ == "__main__":
    ims = [draw(f(random.Random(s)), t) for f, s, t in ((fire, 3, "1  Fire ant mound: lumpy turned earth"), (leafcutter, 5, "2  Leafcutter field: craters and a trail"), (wood, 8, "3  Wood ant thatch: needles on a stump"))]
    out = Image.new("RGB", (ims[0].width, sum(i.height for i in ims) + 12), (24, 20, 24)); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height + 6
    out.save(os.path.join(IMG, "anthill_options.png")); print("made")
