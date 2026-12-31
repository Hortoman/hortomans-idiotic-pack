#!/usr/bin/env python3
"""The banners of the places: Tower of Babel, Mars, the cenote. In the manner of the owner's own banners (QoL_BP/banners_src): a pixel emblem with a black rim, its creatures on top, a bent title below.
Drawn on 256 x 112 and doubled, so that every pixel is a square. The creatures are the pack's own bodies (feature_pictures.mob), so a new body: run again.   python3 tools/place_banners.py [preview.png]"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import feature_pictures as F
W, T = 256, 112; OUT = os.path.join(H, "..", "QoL_RP", "textures", "ui"); FONT = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
if not os.path.exists(FONT): import glob; FONT = (glob.glob("/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/*.ttf") or glob.glob("/usr/share/fonts/**/ArchivoBlack*.ttf", recursive=True))[0]
rnd = np.random.default_rng(7); new = lambda: Image.new("RGBA", (W, T)); hard = lambda im: Image.fromarray(np.dstack([np.array(im)[..., :3], (np.array(im)[..., 3] > 110) * 255]).astype(np.uint8))
def rim(im, c=(12, 9, 12), n=2):
    """a rim round everything that is there"""
    a = im.getchannel("A"); b = a
    for _ in range(n): b = b.filter(ImageFilter.MaxFilter(3))
    q = Image.new("RGBA", im.size, (*c, 255)); q.putalpha(b); q.alpha_composite(im); return q
def body(name, w, yaw, pitch=10, clip=None, light=1.15, **k):
    """one of the pack's bodies as a small pixel figure, w pixels wide"""
    im = F.mob(name, yaw=yaw, pitch=pitch, clip=clip, size=(w * 6, w * 6), **k); im = im.crop(im.getbbox()); h = max(1, round(im.height * w / im.width)); im = im.resize((w, h), Image.BOX); a = np.array(im).astype(float); a[..., :3] = np.clip((a[..., :3] - 110) * 1.18 + 110 * light, 0, 255); return rim(hard(Image.fromarray(a.astype(np.uint8))), n=1)
def rays(im, c, col, n, r0, r1, seed=1, thin=.5):
    d = ImageDraw.Draw(im); g = np.random.default_rng(seed)
    for i in range(n): a = math.pi + math.pi * (i + .5) / n; w = math.pi / n * thin; r = r1 * g.uniform(.82, 1); d.polygon([(c[0] + math.cos(a - w) * r0, c[1] + math.sin(a - w) * r0), (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r), (c[0] + math.cos(a + w) * r0, c[1] + math.sin(a + w) * r0)], fill=(*col, 255))
def title(text, size, y, bend, top, low, deep, span=1.0):
    """each letter on the bend by itself: light from above, a dark foot, a black rim"""
    S = 6; f = ImageFont.truetype(FONT, size * S); w = [f.getlength(c) / S * span for c in text]; full = sum(w); im = new(); x = W / 2 - full / 2
    for c, l in zip(text, w):
        u = (x + l / 2 - W / 2) / (full / 2); cy = y + bend * u * u; a = -math.degrees(math.atan(2 * bend * u / (full / 2))) if c != " " else 0; box = Image.new("L", (size * S * 2, size * S * 2)); ImageDraw.Draw(box).text((size * S, size * S), c, fill=255, font=f, anchor="mm"); box = box.rotate(a, Image.BICUBIC).resize((size * 2, size * 2), Image.BOX); m = np.array(box) > 120
        yy = np.linspace(0, 1, size * 2)[:, None]; k = np.clip((yy - .3) / .4, 0, 1); q = np.zeros((size * 2, size * 2, 4), np.uint8); col = np.array(top) * (1 - k[..., None]) + np.array(low) * k[..., None]; q[..., :3] = np.round(col / 9) * 9; up = m & ~np.roll(m, 1, 0); q[up, :3] = np.clip(np.array(top) + 45, 0, 255); q[..., 3] = m * 255
        im.alpha_composite(Image.fromarray(q), (max(0, int(x + l / 2 - size)), max(0, int(cy - size)))); x += l
    foot = new(); a = im.getchannel("A"); dark = Image.new("RGBA", (W, T), (*deep, 255)); dark.putalpha(a)
    for k in (3, 2, 1): foot.alpha_composite(dark.transform((W, T), Image.AFFINE, (1, 0, 0, 0, 1, -k)))
    foot.alpha_composite(im); return rim(foot, n=2)
def rock(im, pts, cols, seed, size=4):
    """a shape filled with blocks of stone"""
    m = Image.new("L", (W, T)); ImageDraw.Draw(m).polygon(pts, fill=255); m = np.array(m) > 0; g = np.random.default_rng(seed); a = np.array(im); by, bx = np.mgrid[0:T, 0:W]; n = g.integers(0, len(cols), (T // size + 2, W // size + 2))[by // size, bx // size]; c = np.array(cols)[n].astype(float) * (1 + .05 * g.standard_normal((T, W, 1))); c[(by % size == 0) | (bx % size == 0)] *= .86; a[m, :3] = np.clip(c, 0, 255)[m]; a[m, 3] = 255; im.paste(Image.fromarray(a))
def ribbon(col, dark, y=84, bend=-7, h=30, x0=14):
    """the cloth behind the title"""
    im = new(); a = np.array(im)
    for x in range(x0, W - x0): u = (x - W / 2) / (W / 2 - x0); c = y + bend * (1 - u * u) + 3; a[int(c - h / 2):int(c + h / 2), x] = (*col, 255); a[int(c + h / 2) - 3:int(c + h / 2), x] = (*dark, 255); a[int(c - h / 2):int(c - h / 2) + 2, x] = (*np.clip(np.array(col) * 1.35, 0, 255).astype(int), 255)
    return rim(Image.fromarray(a))
def cut(im, y, bend=-7, x0=14):
    """nothing of the picture shows below the cloth"""
    a = np.array(im)
    for x in range(W): u = min(1, abs(x - W / 2) / (W / 2 - x0)); a[int(y + bend * (1 - u * u) + 8):, x] = 0
    return Image.fromarray(a)
def babel():
    im = new(); rays(im, (128, 74), (196, 120, 24), 17, 30, 104, 3, .62); rays(im, (128, 74), (255, 206, 84), 17, 26, 84, 4, .4); d = ImageDraw.Draw(im); d.ellipse((92, 30, 164, 102), fill=(255, 232, 150, 255)); im = hard(im)
    t = new(); g = np.random.default_rng(5); y = 80; L = [(104, 13, [(134, 104, 74), (122, 92, 64)]), (88, 10, [(150, 66, 48), (136, 56, 42)]), (73, 9, [(222, 198, 142), (208, 184, 128)]), (59, 8, [(226, 226, 222), (206, 208, 208)]), (46, 8, [(104, 66, 44), (90, 56, 38)]), (34, 7, [(44, 92, 178), (34, 74, 152), (60, 116, 200)]), (22, 7, [(44, 38, 50), (32, 28, 38)])]
    d = ImageDraw.Draw(t)
    for i, (w, h, c) in enumerate(L):
        x0 = 128 - w // 2; rock(t, [(x0, y - h), (x0 + w - 1, y - h), (x0 + w - 1, y), (x0, y)], c, 20 + i, 3); a = np.array(t); a[y - h, x0:x0 + w, :3] = np.clip(np.array(c[0]) * 1.35, 0, 255); a[y - h:y + 1, x0 + w * 2 // 3:x0 + w, :3] = a[y - h:y + 1, x0 + w * 2 // 3:x0 + w, :3] * .68; t = Image.fromarray(a); d = ImageDraw.Draw(t)
        for x in range(x0 + 5, x0 + w - 5, 7): d.rectangle((x, y - h + 4, x + 1, y - h + 6), fill=(26, 18, 18, 255))
        if i < 4:
            for x in g.integers(x0, x0 + w, 9): d.rectangle((int(x), y - h, int(x) + 2, y - h + int(g.integers(1, 4))), fill=((64, 118, 44) if i < 3 else (118, 96, 50), (0,))[0] + (255,))
        y -= h
    d.rectangle((117, y - 1, 138, y), fill=(236, 186, 60, 255))
    for x in (118, 135): d.rectangle((x, y - 8, x + 2, y), fill=(40, 34, 46, 255)); d.rectangle((x, y - 8, x + 2, y - 7), fill=(236, 186, 60, 255))
    for x, a, b in ((101, 48, 67), (152, 57, 80)): d.rectangle((x, a, x + 2, b), fill=(96, 176, 226, 255)); d.line((x, a, x, b), fill=(190, 232, 250, 255))          # water down the terraces
    d.rectangle((125, 68, 131, 80), fill=(22, 14, 16, 255)); im.alpha_composite(rim(t)); b = new(); d = ImageDraw.Draw(b); d.line([(128, 6), (150, -2), (143, 4), (170, -1)], fill=(0, 0, 0, 0)); P = [(164, 1), (150, 9), (156, 9), (139, 22), (145, 12), (138, 12), (152, 1)]; d.polygon(P, fill=(214, 236, 255, 255)); im.alpha_composite(rim(b, (52, 40, 120), 1))
    for x, s in ((40, 1), (216, -1)):          # burnt cedars
        c = new(); d = ImageDraw.Draw(c); d.line((x, 78, x + 2 * s, 38), fill=(66, 46, 34, 255), width=4)
        for y_, l in ((44, 12), (50, 16), (57, 13), (64, 9)): d.line((x + s, y_, x + (l if (y_ // 7) % 2 else -l), y_ - 6), fill=(66, 46, 34, 255), width=2)
        im.alpha_composite(rim(c))
    im = cut(im, 84); im.alpha_composite(ribbon((128, 74, 40), (78, 42, 24))); im.alpha_composite(title("TOWER OF BABEL", 23, 81, 9, (255, 232, 150), (226, 142, 34), (112, 54, 14), 1.03)); return im
def mars():
    im = new(); d = ImageDraw.Draw(im); pts = []; g = np.random.default_rng(9)
    for i in range(41): a = math.pi + math.pi * i / 40; r = (112 if i % 2 else 98) * g.uniform(.93, 1.02); pts.append((128 + math.cos(a) * r, 92 + math.sin(a) * r * .86))
    d.polygon(pts, fill=(38, 20, 44, 255)); d.pieslice((36, 14, 220, 176), 180, 360, fill=(214, 110, 52, 255)); d.pieslice((50, 26, 206, 170), 180, 360, fill=(240, 152, 84, 255)); d.pieslice((70, 40, 186, 160), 180, 360, fill=(252, 190, 124, 255))
    for _ in range(26): a = g.uniform(math.pi, 2 * math.pi); r = g.uniform(92, 104); d.point((128 + math.cos(a) * r, 92 + math.sin(a) * r * .84), fill=(255, 240, 220, 255))
    d.ellipse((190, 20, 204, 34), fill=(70, 134, 214, 255)); d.rectangle((194, 23, 198, 27), fill=(96, 170, 84, 255)); d.rectangle((198, 28, 202, 31), fill=(96, 170, 84, 255)); d.point((194, 21), fill=(255, 255, 255, 255))          # home, far away
    im = hard(im); rock(im, [(22, 92), (30, 70), (44, 70), (52, 58), (76, 58), (82, 70), (100, 72), (118, 78), (150, 76), (168, 66), (180, 66), (186, 54), (212, 54), (220, 68), (230, 70), (236, 92)], [(172, 78, 36), (152, 64, 32), (128, 48, 34), (190, 94, 42)], 31); a = np.array(im); im = Image.fromarray(a)
    p = new(); rock(p, [(96, 82), (128, 40), (160, 82)], [(150, 62, 44), (134, 52, 40), (166, 76, 50)], 33, 4); a = np.array(p); a[:, 129:, :3] = (a[:, 129:, :3] * .66).astype(np.uint8); p = Image.fromarray(a); d = ImageDraw.Draw(p); d.rectangle((123, 66, 133, 82), fill=(28, 14, 20, 255)); d.rectangle((126, 44, 130, 47), fill=(255, 214, 90, 255)); im.alpha_composite(rim(p))
    im = rim(im)
    for n, w, yaw, x, y in (("alien_gun", 34, 24, 70, 78), ("alien_cat", 24, -28, 188, 78)): b = body(n, w, yaw, 6, light=1.3); im.alpha_composite(b, (x - b.width // 2, max(0, y - b.height)))
    b = body("alien_dome", 27, -4, 6, light=1.3); im.alpha_composite(b, (128 - b.width // 2, max(0, 84 - b.height)))
    u = new(); d = ImageDraw.Draw(u); d.ellipse((84, 14, 124, 26), fill=(150, 158, 170, 255)); d.ellipse((84, 13, 124, 22), fill=(206, 212, 220, 255)); d.pieslice((94, 5, 114, 25), 180, 360, fill=(120, 230, 160, 255)); d.pieslice((97, 7, 105, 21), 180, 270, fill=(214, 255, 224, 255)); [d.rectangle((x, 20, x + 1, 21), fill=(255, 226, 90, 255)) for x in (89, 97, 105, 113)]; im.alpha_composite(rim(u))
    im = cut(im, 84, x0=44); im.alpha_composite(ribbon((96, 34, 30), (58, 18, 22), x0=44, h=32)); im.alpha_composite(title("MARS", 38, 83, 7, (255, 196, 96), (226, 66, 28), (104, 20, 20), 1.12)); return im
def cenote():
    im = new(); G = [(112, 112, 114), (98, 99, 103), (84, 86, 92), (122, 121, 120)]; rock(im, [(18, 92), (24, 58), (40, 30), (64, 12), (92, 3), (164, 3), (192, 12), (216, 30), (232, 58), (238, 92)], G, 41); d = ImageDraw.Draw(im)
    for x in range(58, 200, 2): h = 5 + int(3 * math.sin(x * .9)); y = int(3 + ((x - 128) / 74) ** 2 * 11); d.rectangle((x, y, x + 1, y + h // 2), fill=(86, 146, 52, 255) if x % 6 else (110, 170, 66, 255))
    d.polygon([(38, 90), (44, 62), (60, 44), (84, 36), (108, 34), (112, 0), (144, 0), (148, 34), (172, 36), (196, 44), (212, 62), (218, 90)], fill=(20, 24, 32, 255)); d.polygon([(112, 0), (144, 0), (144, 5), (112, 5)], fill=(196, 230, 250, 255))
    a = np.array(im).astype(float); yy, xx = np.mgrid[0:T, 0:W]; half = 14 + np.clip(yy - 34, 0, 60) * .42; b = (np.abs(xx - 128) < half) & (yy < 90) & (a[..., 3] > 0); k = np.where(np.abs(xx - 128) < half * .55, .74, .46)[..., None] * (1 - yy[..., None] / 230); lit = a[..., :3] * (1 - k) + np.array((255, 244, 196)) * k; a[b, :3] = lit[b]; im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    for x, w in ((56, 5), (76, 6), (184, 6), (201, 5)):          # pillars, waisted
        for y in range(40, 90): r = w * (.42 + .75 * abs((y - 64) / 26) ** 2.2); d.line((x - r, y, x + r, y), fill=(150, 116, 96, 255)); d.line((x + r * .3, y, x + r, y), fill=(104, 78, 66, 255)); d.point((x - r, y), fill=(188, 152, 128, 255))
    for x, n in ((66, 9), (92, 7), (99, 12), (158, 11), (166, 7), (192, 8)): [d.line((x - (n - i) // 4, 37 + i, x + (n - i) // 4, 37 + i), fill=(136, 104, 88, 255)) for i in range(n)]
    for x, y0, y1 in ((113, 0, 58), (142, 0, 50), (117, 0, 26), (147, 20, 40), (46, 60, 72), (210, 62, 74)):
        for y in range(y0, y1): d.rectangle((x + (y // 5) % 2, y, x + 1 + (y // 5) % 2, y), fill=(74, 132, 46, 255) if y % 3 else (108, 168, 66, 255))
    for x, y in ((62, 48), (88, 44), (170, 45), (194, 52), (83, 50)): d.rectangle((x, y, x + 1, y + 2), fill=(255, 176, 54, 255)); d.point((x, y), fill=(255, 230, 140, 255))
    d.rectangle((42, 82, 214, 92), fill=(34, 92, 118, 255)); [d.line((x, 83 + x % 3, x + 5, 83 + x % 3), fill=(98, 176, 196, 255)) for x in range(44, 210, 11)]; d.ellipse((84, 74, 172, 98), fill=(92, 124, 50, 255)); d.ellipse((92, 74, 164, 90), fill=(140, 172, 74, 255)); im = rim(im)
    b = body("hydra_1", 84, 62, 12, "a0", 1.35); im.alpha_composite(b, (128 - b.width // 2 - 2, 83 - b.height)); im = cut(im, 88, x0=28); im.alpha_composite(ribbon((30, 66, 62), (16, 40, 42), x0=28, h=30, y=88)); im.alpha_composite(title("CENOTE", 32, 87, 7, (214, 255, 214), (58, 168, 140), (14, 60, 62), 1.08)); return im
if __name__ == "__main__":
    L = [("tower_of_babel", babel()), ("mars", mars()), ("cenote", cenote())]
    for n, im in L: im.resize((W * 2, T * 2), Image.NEAREST).save(os.path.join(OUT, f"qol_banner_{n}.png"), optimize=True)
    # the same picture as the sign of its page in the menu, in the frame of the others
    M = os.path.join(OUT, "menu"); f = Image.open(os.path.join(M, "zoo.png")).convert("RGBA"); bg = f.getpixel((9, 32)); ImageDraw.Draw(f).rectangle((6, 9, 57, 57), fill=bg); art = L[2][1].crop((40, 0, 216, 74)); art = art.resize((50, round(50 * art.height / art.width * 1.45)), Image.BOX); art = hard(art); f.alpha_composite(art, (7, 32 - art.height // 2)); f.save(os.path.join(M, "cenote.png"))
    if len(sys.argv) > 1: q = Image.new("RGB", (W * 4, T * 4 * 3), (96, 130, 160)); [q.paste(im.resize((W * 4, T * 4), 0), (0, i * T * 4), im.resize((W * 4, T * 4), 0)) for i, (_, im) in enumerate(L)]; q.save(sys.argv[1])
