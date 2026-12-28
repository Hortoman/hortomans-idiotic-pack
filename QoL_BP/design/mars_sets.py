"""Preview only (T10): three sets of our own Mars hunter, runner and glider. Nothing here is in the pack.
Run from the repository root: python3 QoL_BP/design/mars_sets.py -> images/mars_sets.png"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def bx(x, y, z, w, h, d, c):   # a box by its centre
    return [(np.array([x + i * w / 2, y + j * h / 2, z + k * d / 2]) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)), c]
def bar(a, b, t, c):   # a square beam from a to b
    a, b = np.array(a, float), np.array(b, float); v = b - a; u = v / np.linalg.norm(v)
    s = np.cross(u, [1, 0, 0] if abs(u[0]) < .9 else [0, 0, 1]); s /= np.linalg.norm(s); q = np.cross(u, s)
    return [(p + s * i * t / 2 + q * j * t / 2 for p in (a, b) for i in (-1, 1) for j in (-1, 1)), c]
def plate(pts, c): return [iter([np.array(p, float) for p in pts]), c, "flat"]
EYE, TONGUE, BONE = (255, 190, 50), (205, 60, 85), (225, 212, 190)
def both(f): return [f(-1), f(1)]

def lancer():
    c, d = (80, 100, 96), (40, 54, 56)
    m = [bx(0, 62, 4, 22, 24, 44, c), bar((0, 66, -14), (0, 104, -28), 11, c), bx(0, 108, -34, 17, 13, 22, c), bar((0, 66, 26), (0, 50, 66), 7, d),
         bar((0, 104, -44), (0, 70, -92), 3, TONGUE), bx(0, 68, -96, 9, 7, 10, BONE)]
    for s in (-1, 1): m += [bar((s * 12, 56, 6), (s * 17, 30, 20), 10, c), bar((s * 17, 30, 20), (s * 15, 0, -2), 6, d), bx(s * 15, 1, -8, 12, 4, 18, d), bx(s * 9, 112, -36, 2, 4, 5, EYE)]
    return m
def bellows():
    c, g, d = (190, 150, 96), (232, 196, 150), (100, 70, 48)
    m = [bx(0, 30, 0, 12, 10, 26, c), bar((0, 33, -12), (0, 46, -20), 5, c), bx(0, 48, -23, 7, 7, 11, c)]
    for s in (-1, 1): m += [bx(s * 10, 33, -2, 9, 13, 14, g), bar((s * 5, 28, 8), (s * 7, 16, 17), 5, d), bar((s * 7, 16, 17), (s * 7, 0, 5), 3, d), bar((s * 4, 27, -9), (s * 6, 0, -13), 3, d), bx(s * 4, 50, -25, 1, 3, 3, (20, 16, 14))]
    return m
def kitesnapper():
    c, f, d = (112, 86, 130), (176, 140, 180), (60, 44, 76)
    m = [bx(0, 34, 0, 9, 8, 22, c), bx(0, 37, -16, 10, 9, 11, c), bar((0, 34, 10), (0, 44, 28), 4, d), bar((0, 44, 28), (0, 56, 36), 4, d), bx(0, 58, 40, 7, 6, 10, c), bx(0, 54, 45, 5, 2, 8, BONE), bx(3, 60, 42, 2, 2, 2, EYE)]
    for s in (-1, 1): m += [plate([(s * 4, 35, -9), (s * 34, 36, -14), (s * 28, 34, 10), (s * 4, 33, 10)], f), bar((s * 4, 35, -8), (s * 34, 36, -14), 3, d), bar((s * 4, 33, 8), (s * 28, 34, 10), 3, d), bx(s * 4, 39, -20, 2, 3, 3, EYE)]
    return m
def crane():
    c, d = (150, 60, 46), (60, 30, 30)
    m = [bx(0, 84, 0, 20, 30, 26, c), bar((0, 98, -8), (0, 122, -14), 8, c), bx(0, 126, -20, 11, 10, 20, c), bar((0, 80, -13), (0, 44, -74), 4, TONGUE), bx(0, 42, -78, 9, 9, 9, BONE), bx(0, 80, -14, 11, 11, 3, d)]
    for s in (-1, 1): m += [bar((s * 9, 74, -8), (s * 24, 0, -30), 5, d), bar((s * 9, 74, 8), (s * 24, 0, 30), 5, d), bx(s * 6, 129, -24, 2, 3, 4, EYE)]
    return m
def twinjaw():
    c, d = (176, 118, 72), (84, 52, 38)
    m = [bx(0, 32, 0, 11, 12, 28, c)]
    for e, h in ((-1, 52), (1, 46)):
        m += [bar((0, 34, e * 13), (0, h, e * 22), 5, c), bx(0, h + 2, e * 26, 7, 7, 10, c), bx(0, h - 2, e * 31, 5, 2, 8, BONE), bx(3.6, h + 4, e * 27, 1, 3, 3, EYE)]
        for s in (-1, 1): m += [bar((s * 5, 29, e * 9), (s * 7, 0, e * 14), 4, d)]
    return m
def scythekite():
    c, f, d = (66, 110, 130), (130, 184, 190), (32, 54, 70)
    m = [bx(0, 34, 0, 10, 10, 24, c), bx(0, 40, -17, 9, 9, 12, c), bar((0, 34, 12), (0, 30, 38), 3, d), bx(0, 30, 41, 14, 2, 8, f)]
    for s in (-1, 1): m += [plate([(s * 5, 37, -8), (s * 22, 52, -6), (s * 46, 46, 6), (s * 30, 40, 8), (s * 5, 35, 6)], f), bar((s * 5, 37, -8), (s * 22, 52, -6), 4, d), bar((s * 22, 52, -6), (s * 46, 46, 6), 3, d),
                           bar((s * 5, 30, -10), (s * 10, 14, -16), 3, d), bar((s * 10, 14, -16), (s * 10, 20, -30), 2, BONE), bar((s * 4, 30, 8), (s * 7, 8, 12), 3, d), bx(s * 4, 42, -21, 2, 3, 3, EYE)]
    return m
def angler():
    c, d = (140, 84, 62), (86, 50, 42)
    m = [bx(0, 16, 0, 52, 22, 56, c), bx(0, 24, -38, 40, 12, 26, c), bx(0, 9, -40, 42, 6, 30, d), bar((0, 30, -20), (0, 58, -44), 3, d), bx(0, 60, -46, 8, 8, 8, EYE), bar((0, 13, -50), (0, 10, -92), 5, TONGUE), bx(0, 26, 40, 24, 12, 26, d)]
    for s in (-1, 1): m += [plate([(s * 24, 12, -14), (s * 52, 2, -26), (s * 56, 2, -4), (s * 26, 10, 6)], d), plate([(s * 24, 12, 14), (s * 44, 2, 30), (s * 26, 6, 34)], d), bx(s * 14, 33, -42, 5, 6, 6, BONE)]
    return m
def drumhopper():
    c, d = (196, 164, 110), (110, 82, 56)
    m = [bx(0, 40, 0, 16, 18, 20, c), bar((0, 34, 2), (0, 20, 18), 10, c), bar((0, 20, 18), (0, 3, -2), 5, d), bx(0, 2, -5, 14, 4, 20, d), bar((0, 46, -8), (0, 56, -18), 6, c), bx(0, 58, -21, 9, 8, 10, c), bar((0, 42, 10), (0, 52, 38), 3, d), bx(0, 53, 41, 9, 9, 9, d)]
    for s in (-1, 1): m += [bx(s * 9, 41, -1, 2, 12, 12, (222, 100, 70)), bx(s * 5, 60, -23, 1, 3, 3, (20, 16, 14))]
    return m
def lanternsail():
    c, f, l = (50, 50, 88), (112, 108, 176), (150, 255, 210)
    m = [bx(0, 32, 0, 8, 8, 30, c), bx(0, 33, -20, 9, 8, 11, c), plate([(0, 36, -8), (0, 62, 4), (0, 36, 16)], f), bar((0, 36, -8), (0, 62, 4), 3, c), bx(0, 64, 4, 5, 5, 5, l), bar((0, 32, 14), (0, 30, 40), 2, c), bx(0, 30, 42, 5, 5, 5, l)]
    for s in (-1, 1): m += [plate([(s * 4, 32, -12), (s * 30, 24, 4), (s * 4, 30, 12)], f), bar((s * 4, 32, -12), (s * 30, 24, 4), 3, c), bx(s * 30, 24, 4, 4, 4, 4, l), bar((s * 3, 28, -10), (s * 6, 14, -18), 2, c), bx(s * 4, 35, -24, 2, 3, 3, EYE)]
    return m

SETS = [("A  Tether", [(lancer, "Lancer: tongue reels you in"), (bellows, "Bellows: bounds on gas sacs"), (kitesnapper, "Kitesnapper: glides, tail head")]),
        ("B  Siege", [(crane, "Siege Crane: chest tongue"), (twinjaw, "Twinjaw: rear lookout head"), (scythekite, "Scythe Kite: wing flippers, hooks")]),
        ("C  Ambush", [(angler, "Mire Angler: buried, flippers, tongue"), (drumhopper, "Drumhopper: one spring leg"), (lanternsail, "Lantern Sail: glides in packs")])]
a, b = math.radians(58), math.radians(14)
V = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]) @ np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
FACES = ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))
W, HH = 420, 400
out = Image.new("RGB", (W, (HH * 3 + 40) * 3), (196, 130, 96)); d = ImageDraw.Draw(out)
big, small = ImageFont.load_default(size=28), ImageFont.load_default(size=20)
y0 = 0
for title, mobs in SETS:
    d.rectangle([0, y0, W, y0 + 40], fill=(30, 20, 24)); d.text((12, y0 + 6), title, fill=(255, 235, 200), font=big); y0 += 40
    for fn, label in mobs:
        polys = []
        for item in fn():
            pts = [V @ p for p in item[0]]; col = item[1]
            if len(item) > 2: polys.append((np.mean([p[2] for p in pts]), [p[:2] for p in pts], col)); continue
            mid = np.mean(pts, axis=0)
            for f in FACES:
                q = [pts[i] for i in f]; n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n) or 1
                if n @ (np.mean(q, axis=0) - mid) < 0: n = -n
                if n[2] < 0:
                    light = .62 + .5 * max(0, float(n @ np.array([-.3, .75, -.6])))
                    polys.append((np.mean([p[2] for p in q]), [p[:2] for p in q], tuple(min(255, int(v * light)) for v in col)))
        xy = np.concatenate([np.array(p) for _, p, _ in polys]); lo, hi = xy.min(0), xy.max(0)
        S = min((W - 30) / (hi[0] - lo[0]), (HH - 60) / (hi[1] - lo[1])); mx = (lo[0] + hi[0]) / 2
        for _, p, col in sorted(polys, key=lambda t: -t[0]):
            d.polygon([(W / 2 + (x - mx) * S, y0 + HH - 15 - (y - lo[1]) * S) for x, y in p], fill=col)
        d.text((12, y0 + 8), label, fill=(30, 15, 15), font=small); y0 += HH
out.save("images/mars_sets.png")
