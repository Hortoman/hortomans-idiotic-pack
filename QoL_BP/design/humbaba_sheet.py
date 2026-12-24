#!/usr/bin/env python3
"""Mob design round 1 (docs/MOB_DESIGN.md): three tentative Humbabas as box models, drawn to ../../images/humbaba_round1.png.
Units are model pixels (16 = 1 block), y up, the front faces -z. A box = (size, centre, (rx, ry, rz) degrees, material)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "images", "humbaba_round1.png")
PAL = {"dark": [(45, 34, 50), (58, 44, 64), (36, 27, 40)], "bone": [(170, 150, 122), (190, 170, 140), (150, 130, 105)], "blood": [(92, 22, 32), (112, 28, 38), (74, 16, 26)],
       "horn": [(150, 138, 122), (175, 162, 144), (125, 113, 100)], "eye": [(255, 214, 70)], "eyec": [(255, 245, 170)], "moss": [(64, 104, 48), (80, 124, 56), (50, 86, 40)],
       "bark": [(86, 62, 40), (104, 76, 48), (68, 48, 32)], "leaf": [(34, 82, 52), (46, 102, 62), (26, 66, 44)], "clay": [(176, 112, 76), (194, 128, 88), (156, 96, 66)],
       "claydk": [(96, 52, 38)], "claw": [(214, 204, 180), (190, 178, 152)], "glow": [(255, 196, 90), (255, 226, 140)], "tooth": [(235, 228, 205)], "gum": [(60, 12, 18)]}
FLAY = {"dark": "blood", "moss": "blood", "bark": "bone", "leaf": "blood", "clay": "blood", "claydk": "gum"}
rng = random.Random(7)

def coil(u, v, w, h, base, line):
    """The entrail face: one line wound inward, like the Babylonian clay masks."""
    d = min(u, v, w - 1 - u, h - 1 - v)
    groove = d % 3 == 2 and not (abs(u - w // 2) <= 1 and v < h // 2)
    return line if groove else base

def R(rx, ry, rz):
    a, b, c = map(math.radians, (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X

def quads(boxes, flayed):
    out = []
    for size, centre, rot, mat in boxes:
        M, c, s = R(*rot), np.array(centre, float), np.array(size, float)
        for axis in range(3):
            for side in (-1, 1):
                n = np.zeros(3); n[axis] = side
                a, b = [k for k in range(3) if k != axis]
                if axis == 0: a, b = 2, 1
                na, nb = max(1, int(round(s[a]))), max(1, int(round(s[b])))
                for i in range(na):
                    for j in range(nb):
                        m = mat
                        if flayed and m in FLAY:
                            m = FLAY[m]
                            if m == "blood" and (i + (j // 5)) % 4 == 0: m = "bone" if rng.random() < .45 else "blood"
                        if m.startswith("coil:"):
                            _, k1, k2 = m.split(":")
                            if flayed: k1, k2 = FLAY.get(k1, k1), FLAY.get(k2, k2)
                            col = rng.choice(PAL[coil(i, j, na, nb, k1, k2)])
                        else: col = rng.choice(PAL[m])
                        pts = []
                        for da, db in ((0, 0), (1, 0), (1, 1), (0, 1)):
                            p = np.zeros(3); p[axis] = side * s[axis] / 2
                            p[a] = -s[a] / 2 + s[a] * (i + da) / na; p[b] = -s[b] / 2 + s[b] * (j + db) / nb
                            pts.append(M @ p + c)
                        out.append((pts, M @ n, col, m in ("eye", "eyec", "glow")))
    return out

def render(boxes, yaw, W, H, S, flayed=False):
    im = Image.new("RGB", (W, H), (20, 16, 20)); d = ImageDraw.Draw(im)
    d.ellipse([W / 2 - 24 * S, H - 9 * S, W / 2 + 24 * S, H - 3 * S], fill=(34, 28, 32))
    V = R(12, 0, 0) @ R(0, yaw, 0)   # turn the mob, look slightly down
    light = np.array([-0.35, 0.75, -0.55]); light /= np.linalg.norm(light)
    faces = []
    for pts, n, col, lit in quads(boxes, flayed):
        vn = V @ n
        if vn[2] > 0.001: continue
        q = [V @ p for p in pts]
        sh = 1.0 if lit else 0.55 + 0.6 * max(0, float(vn @ light))
        faces.append((sum(p[2] for p in q) / 4, [(W / 2 - p[0] * S if False else W / 2 + p[0] * S, H - 6 * S - p[1] * S) for p in q], tuple(min(255, int(k * sh)) for k in col)))
    for _, poly, col in sorted(faces, key=lambda f: -f[0]): d.polygon(poly, fill=col, outline=col)
    return im

def B(sx, sy, sz, x, y, z, mat, rx=0, ry=0, rz=0): return ((sx, sy, sz), (x, y, z), (rx, ry, rz), mat)
def pair(f):   # mirrored left and right
    out = []
    for s in (-1, 1): out += f(s)
    return out

def eyes(y, z, dx=3.2, w=2.4): return pair(lambda s: [B(w, 2, .6, s * dx, y, z, "eye"), B(1, 1, .7, s * dx, y, z - .1, "eyec")])

def version_a():   # his sheet: dark, horned, bone armour, yellow eyes
    b = [B(8, 9, 6, 0, 34, 0, "dark"), B(16, 13, 8, 0, 44.5, 0, "dark", rx=8), B(3, 13, 1, 0, 43, -4.6, "bone", rx=8), B(9, 3, 7, 0, 30, 0, "bone")]
    for k, y in enumerate((49, 45.5, 42)): b += [B(13 - 2 * k, 1.8, 1.4, 0, y, -4.9 + k * .45, "bone", rx=8)]
    b += [B(11, 12, 10, 0, 57, -3, "dark"), B(8, 2, 9, 0, 64, -3, "dark")] + eyes(58.5, -8.2)
    b += pair(lambda s: [B(2.2, 7, 2.2, s * 2.6, 49.5, -8, "dark", rz=s * 4)]) + [B(2, 8, 2, 0, 49, -7.6, "dark")]
    b += pair(lambda s: [B(7, 3.5, 3.5, s * 8.5, 61, -3, "horn", rz=s * 14), B(3.5, 9, 3.5, s * 12.5, 66.5, -3, "horn", rz=-s * 4), B(2, 4, 2, s * 12.8, 72.5, -3, "claw")])
    b += pair(lambda s: [B(7, 8, 8, s * 11.5, 49, 0, "bone", rz=s * 10), B(5.5, 8, 6, s * 13, 42, 0, "blood", rz=s * 7), B(5, 15, 5, s * 14.4, 31, -1, "dark", rz=s * 5), B(6, 3, 6, s * 14.6, 29, -1, "bone", rz=s * 5),
                         B(6.5, 7, 6.5, s * 15.4, 20.5, -2, "dark")] + [B(1.2, 4, 1.2, s * 15.4 + dx, 16, -4.6, "claw", rx=18) for dx in (-2, 0, 2)])
    b += pair(lambda s: [B(5.5, 6, 6, s * 4, 27, 0, "bone", rz=s * 4), B(5, 10, 5, s * 4.8, 20, 0, "blood", rz=s * 4), B(4.6, 12, 4.6, s * 5.6, 9.5, 0, "dark"), B(5.4, 3, 5.4, s * 5.6, 12, 0, "bone"), B(7, 4, 9, s * 6, 2, -1, "dark")])
    return b

def version_b():   # the cedar giant: big, green, hunched; the head is two tilted cubes turning against each other
    b = [B(14, 10, 11, 0, 26, 1, "moss"), B(27, 18, 16, 0, 40, -1, "moss", rx=20), B(20, 8, 12, 0, 49, 4, "bark", rx=20)]
    b += [B(11, 11, 11, 0, 53, -12, "coil:clay:claydk", ry=45), B(11, 11, 11, 0, 53, -12, "coil:moss:bark", rx=40, rz=45)] + eyes(54.5, -20.4, 3)
    b += pair(lambda s: [B(5, 14, 5, s * 8, 57, 5, "bark", rz=-s * 22), B(10, 5, 9, s * 11, 65, 5, "leaf"), B(7, 4, 7, s * 11.5, 69.5, 5, "leaf", ry=45), B(4, 3, 4, s * 12, 72.5, 5, "leaf")])
    b += pair(lambda s: [B(10, 10, 11, s * 17, 45, -2, "bark", rz=s * 14), B(7.5, 18, 8, s * 19.5, 32, -4, "moss", rz=s * 6, rx=8), B(10, 17, 11, s * 21, 15, -8, "bark", rx=16),
                         B(11.5, 8, 13, s * 21.5, 5, -11, "moss")] + [B(2.2, 6, 2.2, s * 21.5 + dx, 4.2, -18, "claw", rx=35) for dx in (-3.5, 0, 3.5)])
    b += pair(lambda s: [B(9, 14, 10, s * 7, 18, 3, "moss", rx=-24), B(7.5, 13, 8, s * 7.5, 7, 2, "bark", rx=14), B(10, 4, 13, s * 8, 2, -1, "moss")])
    return b

def version_c():   # the mask: a wide grinning entrail face on a thin body, seven radiances behind him
    b = [B(7, 12, 5, 0, 33, 0, "dark"), B(12, 14, 7, 0, 45, 0, "clay"), B(10, 3, 6, 0, 26, 0, "blood")]
    for y in (48.5, 45, 41.5): b += [B(13, 1.4, 1.2, 0, y, -4, "bone")]
    b += [B(22, 20, 7, 0, 62, -3, "coil:clay:claydk"), B(14, 4, 7.4, 0, 73.5, -3, "coil:clay:claydk")] + eyes(65, -6.8, 5, 3.6)
    b += [B(13, 4.6, .8, 0, 56, -6.6, "gum")] + [B(1.5, 2, .6, x, 57.3, -7.1, "tooth") for x in (-5, -2.5, 0, 2.5, 5)] + [B(1.5, 1.6, .6, x, 54.8, -7.1, "tooth") for x in (-3.8, -1.2, 1.2, 3.8)]
    b += pair(lambda s: [B(4, 8, 4, s * 12.5, 57, -2, "coil:clay:claydk", rz=s * 12), B(4.5, 14, 4.5, s * 10, 44, 0, "clay", rz=s * 14), B(4, 18, 4, s * 13.5, 29, -1, "dark", rz=s * 5),
                         B(9, 7, 9, s * 15, 18, -3, "bone")] + [B(1.6, 6, 1.6, s * 15 + dx, 13, -7, "claw", rx=25) for dx in (-3, 0, 3)])
    b += pair(lambda s: [B(5, 15, 5.5, s * 4, 19, 1, "blood", rx=-20), B(3.8, 13, 4, s * 4.4, 8, 3, "dark", rx=22), B(6, 3, 10, s * 4.6, 1.5, -2, "claw")])
    for k in range(7):
        a = math.radians(180 - k * 30); x, y = 29 * math.cos(a), 50 + 29 * math.sin(a)
        b += [B(3.4, 9, 3.4, x, y, 8, "glow", rz=math.degrees(a) - 90), B(5, 1.6, 5, x, y, 8, "leaf", rz=math.degrees(a) - 90)]
    return b

VERSIONS = [("A  THE SHEET: dark, horned, bone armour", version_a), ("B  THE CEDAR GIANT: green, two turning head cubes", version_b), ("C  THE MASK: entrail face, seven radiances", version_c)]
if __name__ == "__main__":
    W, H, S = 430, 560, 6
    cols = [("front", 0, False), ("turned", 35, False), ("side", 90, False), ("flayed (phase 2)", 25, True)]
    sheet = Image.new("RGB", (W * 4, (H + 34) * 3), (20, 16, 20)); d = ImageDraw.Draw(sheet)
    try: font = ImageFont.load_default(22); small = ImageFont.load_default(17)
    except TypeError: font = small = ImageFont.load_default()
    for r, (title, f) in enumerate(VERSIONS):
        boxes, y = f(), r * (H + 34)
        d.text((14, y + 6), title, fill=(240, 225, 190), font=font)
        for c, (label, yaw, flayed) in enumerate(cols):
            rng.seed(7); sheet.paste(render(boxes, yaw, W, H, S, flayed), (c * W, y + 34))
            d.text((c * W + 14, y + 40), label, fill=(150, 140, 135), font=small)
        top = max(p[1] for pts, *_ in quads(boxes, False) for p in pts)
        print(title[0], "boxes", len(boxes), "height", round(top / 16, 1), "blocks")
    sheet.save(OUT)
