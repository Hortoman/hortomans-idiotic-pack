"""Design round (T10): three versions of our own Mars hunter. PREVIEW ONLY, nothing here is in the pack.
Run from QoL_BP: python3 design/mars_hunters.py -> images/mars_hunters_options.gif. Front is -z, 16 px = 1 block."""
import math, os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import ants as A
from arthropods import B, V, sheet, TOOTH
IMG = os.path.join(os.path.dirname(H), "images")
S = lambda p: math.sin(2 * math.pi * p)
K = lambda T, fn: A.keys(T, fn, 32)
def box(b, cx, y, z, w, h, d, col, **kw): return b.c([cx - w / 2, y, z], [w, h, d], col, **kw)
def out(p):   # 0 drawn in, 1 struck: snaps out, holds, reels back
    return min(1, max(0, (p - 0.12) / 0.16)) if p < 0.55 else max(0, 1 - (p - 0.55) / 0.35)

def leg(b, name, pts, widths, col, claw, toe=10):
    b.bone(name, "root", pts[0])
    for i in range(len(pts) - 1): b.seg(f"{name}_{i}", name, pts[i], pts[i + 1], widths[i], col, joint=claw if i else None)
    x, y, z = pts[-1]
    b.bone(name + "_foot", name, [x, y, z], [box(b, x + dx, 0, z - toe, 2, 3, toe + 3, claw, grain=8) for dx in (-4, 0, 4)])

def tongue(b, mouth, n, ln, col, barb):
    x, y, z = mouth
    for i in range(n): b.bone(f"tongue{i}", "head", [x, y, z], [box(b, x, y - 1, z, 3, 3, ln + 1, col)])
    b.bone("barb", "head", [x, y, z], [box(b, x, y - 3, z, 7, 7, 4, barb), box(b, x, y - 1, z - 7, 3, 3, 7, barb)]
           + [box(b, x + sx, y - 1, z + 3, 2, 2, 5, barb) for sx in (-5, 5)])
def strike(T, n, ln):
    a = {f"tongue{i}": {"position": K(T, lambda p, i=i: (0, 0, -ln * (i + 1) * out(p)))} for i in range(n)}
    a["barb"] = {"position": K(T, lambda p: (0, 0, -ln * (n + 1) * out(p)))}
    return a

def eyes(b, x, y, z, s, col): return [box(b, sx, y, z, s, s, s, col, grain=4) for sx in (-x, x)]
def teeth(b, x, y, z, n, gap, h, down=True): return [box(b, sx, y - h if down else y, z + i * gap, 1, h, 1, TOOTH, grain=8) for i in range(n) for sx in (-x, x)]

def gait(T, legs, amp, lift):
    a = {}
    for n, ph in legs.items(): a[n] = {"rotation": K(T, lambda p, ph=ph: (amp * S(p + ph), 0, 0)), "position": K(T, lambda p, ph=ph: (0, lift * max(0, math.cos(2 * math.pi * (p + ph))), 0))}
    a["neck"] = {"rotation": K(T, lambda p: (4 * S(2 * p), 0, 0))}; a["tail"] = {"rotation": K(T, lambda p: (0, 10 * S(p), 0))}
    return a

def lancer():
    b = B("lancer", 1024, 11); hide, dark, belly, eye = (64, 104, 98), (32, 52, 54), (150, 162, 138), (255, 180, 30)
    b.bone("root", None, [0, 0, 0])
    b.bone("body", "root", [0, 80, 0], [box(b, 0, 68, -18, 22, 24, 22, hide, band=7), box(b, 0, 70, 4, 18, 20, 18, hide, band=7), box(b, 0, 64, -16, 16, 5, 34, belly)]
           + [box(b, 0, 92, -14 + 7 * i, 2, 10 - i, 3, dark) for i in range(5)])
    b.bone("tail", "body", [0, 82, 22], [box(b, 0, 76, 20, 11, 11, 20, hide, band=5), box(b, 0, 74, 38, 7, 7, 22, hide, band=5), box(b, 0, 72, 58, 3, 3, 22, dark), box(b, 0, 68, 76, 1, 14, 12, dark)])
    b.bone("neck", "body", [0, 86, -16], [box(b, 0, 80, -28, 12, 14, 14, hide, band=4), box(b, 0, 90, -34, 10, 14, 12, hide, band=4), box(b, 0, 100, -38, 9, 12, 11, hide)])
    b.bone("head", "neck", [0, 108, -34], [box(b, 0, 108, -56, 16, 11, 26, hide), box(b, 0, 119, -50, 10, 4, 18, dark), box(b, 0, 122, -38, 3, 9, 14, dark)]
           + eyes(b, 8.5, 113, -46, 4, eye) + teeth(b, 6, 108, -55, 6, 3, 4))
    b.bone("jaw", "head", [0, 107, -34], [box(b, 0, 101, -54, 12, 4, 22, belly)] + teeth(b, 4.5, 105, -52, 5, 3, 3, False))
    tongue(b, (0, 106, -54), 4, 16, (196, 56, 84), (228, 214, 188))
    for n, sx in (("legL", 13), ("legR", -13)): leg(b, n, [(sx, 78, 4), (sx * 1.2, 52, -16), (sx * 1.2, 26, 10), (sx * 1.1, 3, -4)], [12, 8, 5], hide, dark, 14)
    for n, sx in (("armL", 11), ("armR", -11)): leg_bone = b.bone(n, "body", [sx, 76, -16]); b.seg(n + "_0", n, (sx, 76, -16), (sx * 1.4, 62, -20), 5, hide); b.seg(n + "_1", n, (sx * 1.4, 62, -20), (sx * 1.2, 52, -34), 3, dark, spine=TOOTH)
    walk = gait(1.0, {"legL": 0, "legR": 0.5}, 24, 6)
    att = dict(strike(1.2, 4, 16), jaw={"rotation": K(1.2, lambda p: (30 * out(p), 0, 0))}, head={"rotation": K(1.2, lambda p: (6 * out(p), 0, 0))})
    return b.done({"animation.qol_lancer.walk": {"loop": True, "animation_length": 1.0, "bones": walk}, "animation.qol_lancer.attack": {"loop": True, "animation_length": 1.2, "bones": att}}, "lancer")

def crane():
    b = B("crane", 1024, 23); hide, dark, pale, eye = (156, 58, 44), (64, 28, 30), (214, 160, 120), (255, 214, 60)
    b.bone("root", None, [0, 0, 0])
    b.bone("body", "root", [0, 90, 0], [box(b, 0, 76, -14, 22, 28, 28, hide, band=8), box(b, 0, 104, -9, 16, 6, 20, dark), box(b, 0, 70, -9, 14, 6, 18, pale)]
           + [box(b, sx, 80 + 7 * i, -12, 1, 2, 20, dark) for sx in (-11.5, 11.5) for i in range(3)])
    b.bone("tail", "body", [0, 92, 14], [box(b, 0, 86, 12, 9, 12, 14, hide), box(b, 0, 84, 24, 2, 22, 16, pale, band=4)])
    b.bone("neck", "body", [0, 106, -8], [box(b, 0, 102, -16, 7, 18, 8, hide, band=4), box(b, 0, 118, -20, 6, 14, 7, hide, band=4)])
    b.bone("head", "neck", [0, 130, -16], [box(b, 0, 130, -36, 11, 9, 24, hide), box(b, 0, 139, -28, 3, 16, 10, pale, band=3), box(b, 0, 127, -46, 4, 5, 12, dark)] + eyes(b, 6, 133, -30, 4, eye))
    b.bone("jaw", "body", [0, 80, -14], [box(b, 0, 74, -18, 16, 5, 6, dark)] + teeth(b, 5, 79, -18, 2, 2, 4, False))
    x, y, z = 0, 84, -14
    for i in range(4): b.bone(f"tongue{i}", "body", [x, y, z], [box(b, x, y - 1, z, 4, 4, 17, (200, 60, 90))])
    b.bone("barb", "body", [x, y, z], [box(b, x, y - 4, z, 10, 10, 5, (232, 220, 196))] + [box(b, sx, y - 1 + sy, z - 6, 2, 2, 7, (232, 220, 196)) for sx in (-4, 4) for sy in (-4, 4)])
    for n, sx, sz in (("legFL", 1, -1), ("legFR", -1, -1), ("legBL", 1, 1), ("legBR", -1, 1)): leg(b, n, [(sx * 10, 82, sz * 10), (sx * 27, 66, sz * 24), (sx * 23, 30, sz * 33), (sx * 25, 3, sz * 30)], [7, 5, 3], hide, dark, 8)
    walk = gait(1.4, {"legFL": 0, "legBR": 0.25, "legFR": 0.5, "legBL": 0.75}, 12, 7)
    att = dict(strike(1.2, 4, 16), body={"rotation": K(1.2, lambda p: (10 * out(p), 0, 0))})
    return b.done({"animation.qol_crane.walk": {"loop": True, "animation_length": 1.4, "bones": walk}, "animation.qol_crane.attack": {"loop": True, "animation_length": 1.2, "bones": att}}, "crane")

def angler():
    b = B("angler", 1024, 37); hide, dark, pale, lure = (150, 88, 60), (84, 46, 38), (206, 160, 118), (255, 208, 70)
    b.bone("root", None, [0, 0, 0])
    b.bone("body", "root", [0, 18, 0], [box(b, 0, 6, -22, 56, 20, 30, hide, grain=30), box(b, 0, 6, 8, 44, 17, 22, hide, grain=30), box(b, 0, 4, -20, 46, 3, 46, pale)]
           + [box(b, -18 + 12 * i, 26 - (i % 2) * 3, -14 + 9 * (i % 3), 5, 6, 5, dark) for i in range(4)] + [box(b, -12 + 8 * i, 23, 12, 3, 8, 3, dark) for i in range(4)])
    b.bone("tail", "body", [0, 14, 30], [box(b, 0, 6, 28, 24, 13, 20, hide, band=5), box(b, 0, 7, 46, 12, 9, 18, hide, band=5), box(b, 0, 4, 62, 2, 20, 16, dark)])
    b.bone("head", "body", [0, 18, -22], [box(b, 0, 16, -48, 48, 11, 28, hide, grain=30), box(b, 0, 27, -36, 30, 5, 14, dark)] + [box(b, sx, 27, -44, 10, 8, 9, dark) for sx in (-15, 15)] + eyes(b, 15, 29, -46, 5, (240, 240, 190)) + teeth(b, 22, 16, -47, 8, 3.5, 6))
    b.bone("jaw", "head", [0, 13, -20], [box(b, 0, 5, -52, 52, 7, 32, dark)] + teeth(b, 24, 12, -51, 8, 3.5, 7, False) + [box(b, -20 + 6 * i, 12, -51, 2, 5, 2, TOOTH) for i in range(8)])
    b.bone("neck", "head", [0, 30, -28], []); b.seg("stalk0", "neck", (0, 60, -36), (0, 30, -28), 2, dark); b.seg("stalk1", "neck", (0, 62, -54), (0, 60, -36), 2, dark)
    b.bone("lure", "neck", [0, 62, -54], [box(b, 0, 56, -60, 8, 8, 8, lure, grain=8)] + [box(b, sx, 50, -57, 1, 7, 1, lure) for sx in (-3, 2)])
    tongue(b, (0, 14, -44), 4, 17, (200, 60, 90), (232, 220, 196))
    for n, sx, z, l in (("finFL", 1, -12, 30), ("finFR", -1, -12, 30), ("finBL", 1, 22, 22), ("finBR", -1, 22, 22)):
        x = sx * (27 if z < 0 else 21); b.bone(n, "body", [x, 10, z], [b.c([x if sx > 0 else x - (i + 1) * l / 3, 7 - 3 * i, z - 10 + 4 * i], [l / 3 + 1, 4, 18 - 4 * i], dark if i == 2 else hide, band=4) for i in range(3)])
    walk = {n: {"rotation": K(1.2, lambda p, s=s, ph=ph: (0, s * 26 * S(p + ph), s * 8 * max(0, math.cos(2 * math.pi * (p + ph)))))} for n, s, ph in (("finFL", 1, 0), ("finFR", -1, 0.5), ("finBL", 1, 0.5), ("finBR", -1, 0))}
    walk.update(tail={"rotation": K(1.2, lambda p: (0, 14 * S(p), 0))}, neck={"rotation": K(1.2, lambda p: (6 * S(2 * p), 8 * S(p), 0))})
    att = dict(strike(1.2, 4, 17), jaw={"rotation": K(1.2, lambda p: (26 * out(p), 0, 0))}, head={"rotation": K(1.2, lambda p: (-14 * out(p), 0, 0))})
    return b.done({"animation.qol_angler.walk": {"loop": True, "animation_length": 1.2, "bones": walk}, "animation.qol_angler.attack": {"loop": True, "animation_length": 1.2, "bones": att}}, "angler")

paths = [lancer(), crane(), angler()]
sheet([V(p) for p in paths], ["A  Lancer: two-legged spear hunter", "B  Siege Crane: stilts, chest tongue", "C  Mire Angler: buried ambusher"],
      os.path.join(IMG, "mars_hunters_options.gif"), ("head", "jaw", "tongue", "barb", "lure", "stalk"), "attacking", (-54, -30))
for p in paths: os.remove(p)
