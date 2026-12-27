#!/usr/bin/env python3
"""Design round (2026-12-26): DEAD ASTRONAUTS for Mars. The mob inside is the vanilla husk / parched; only the broken suit is ours. PREVIEW ONLY.
The faces and bones drawn inside the suits are stand-ins (in game the real vanilla mob shows). Run from QoL_BP: python3 design/mars_undead.py"""
import math, os, random, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import ants as A
from arthropods import B, V, sheet, BLACK
IMG = os.path.join(os.path.dirname(H), "images"); K_ = A.keys; S_ = A.S_
RUST = (156, 62, 34); WHITE = (208, 206, 198); ORANGE = (212, 110, 40); GREY = (128, 130, 136); GLASS = (130, 180, 204)
HUSK = (148, 126, 82); HUSK_D = (92, 74, 48); BONE = (196, 178, 132)

def painted(o, s, col, stain=0.0, holes=0.0, seed=0, faces_only=None, stripe=None):
    """a suit panel: grime, regolith stain rising from the lower edge, ragged holes (see-through) showing what is inside"""
    w, h, d = (max(1, math.ceil(v)) for v in s); rnd = random.Random(seed); out = []
    for face, fw, fh in (("top", w, d), ("front", w, h), ("back", w, h), ("left", d, h), ("right", d, h), ("bottom", w, d)):
        pal = {" ": (0, 0, 0, 0)}; cut = set()
        if holes and fw > 2 and fh > 2 and face in ("front", "back", "left", "right"):
            for _ in range(int(holes * fw * fh / 14) + (1 if rnd.random() < holes else 0)):
                x, y = rnd.randrange(fw), rnd.randrange(fh)
                for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0), (1, 1), (0, -1))[:rnd.randint(2, 6)]: cut.add((x + dx, y + dy))
        rows = []
        for j in range(fh):
            row = ""
            for i in range(fw):
                if (i, j) in cut: row += " "; continue
                c = stripe[1] if stripe and face != "top" and j in stripe[0] else col
                low = j / max(1, fh - 1) if face not in ("top", "bottom") else 0.4
                red = stain * (0.35 + low) + (rnd.random() - 0.5) * stain
                t = max(0.0, min(1.0, red)); c = tuple(int(c[n] * (1 - t) + RUST[n] * t) for n in range(3))
                k = 1 + rnd.randint(-9, 9) / 100
                if (i in (0, fw - 1) and fw > 2) or (j in (0, fh - 1) and fh > 2): k *= 0.8
                if any((i + dx, j + dy) in cut for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): k *= 0.55      # torn edge
                c = tuple(max(0, min(255, int(v * k))) for v in c); ch = chr(0x100 + len(pal)); pal[ch] = c; row += ch
            rows.append(row)
        out.append(dict(face=face, rows=rows, pal=pal))
    return A.cube(o, s, col, out)

SUITS = {
 "a": dict(title="A  Old white suit, visor smashed", main=WHITE, trim=ORANGE, visor="smashed", pack=GREY),
 "b": dict(title="B  Orange pressure suit, cracked dome", main=ORANGE, trim=(60, 60, 68), visor="cracked", pack=(74, 76, 84)),
 "c": dict(title="C  Heavy hard suit, faceplate torn off", main=(150, 152, 156), trim=(176, 150, 60), visor="open", pack=(90, 70, 50)),
}
def undead(k, L, kind, suit_only=False):
    sk = kind == "parched"; b = B(f"mars_{kind}_{k}", 512, ord(k) * 97 + sk)
    main, trim = L["main"], L["trim"]; stain = 0.55 if sk else 0.14; holes = 0.85 if sk else 0.3
    if sk: main = tuple(int(m * 0.86) for m in main)
    n = [ord(k) * 31 + sk * 977]
    def p(o, s, col, **kw):
        n[0] += 1; kw.setdefault("stain", stain); return painted(o, s, col, seed=n[0], **kw)
    def inner(o, s, col):   # the stand-in body: left out of the pack model, where the real vanilla mob shows
        if suit_only and col in (HUSK, HUSK_D, BONE, BLACK, (60, 40, 30), (26, 18, 14), (70, 50, 34)): return None
        return b.c(o, s, col, grain=14)
    limb = 2 if sk else 4
    # legs
    for sd, nm, x in ((-1, "R", -2.0), (1, "L", 2.0)):
        cubes = [inner([x - limb / 2, 0, -limb / 2], [limb, 12, limb], BONE if sk else HUSK_D)]
        cubes += [p([x - 2.4, 0, -2.4], [4.8, 3, 5.6], trim, holes=0), p([x - 2.3, 3, -2.3], [4.6, 9, 4.6], main, holes=holes * (1.4 if sk and sd > 0 else 1)), p([x - 2.6, 5.5, -2.9], [5.2, 2, 1], trim)]
        b.bone("leg" + nm, None, [x, 12, 0], [c for c in cubes if c])
    # body
    body = [inner([-4, 12, -2], [8, 12, 4], (60, 40, 30) if sk else HUSK)]
    if sk: body = [inner([-0.5, 12, 0], [1, 12, 1], BONE)] + [inner([-3.5, y, -1.5], [7, 1, 3], BONE) for y in (15, 17.5, 20, 22.5)]
    body += [p([-4.6, 12, -2.6], [9.2, 12.4, 5.2], main, holes=holes, stripe=((5,), trim)), p([-4.8, 12, -2.8], [9.6, 1.6, 5.6], trim, holes=0),
             p([-2.5, 17, -3.6], [5, 4, 1], GREY, holes=0), inner([-1.6, 19.4, -3.9], [1, 1, 1], (210, 40, 30)), inner([0.4, 19.4, -3.9], [1, 1, 1], (60, 60, 60)),
             p([-5.2, 23, -3.4], [10.4, 1.8, 6.8], GREY, holes=0)]   # neck ring
    if not (sk and k == "a"): body += [p([-4, 14, 2.6], [8, 10, 3.6], L["pack"], holes=0.25 if sk else 0), inner([-2, 24, 3.5], [1, 3, 1], (40, 40, 44)), inner([1, 24, 3.5], [1, 2 if sk else 4, 1], (40, 40, 44))]
    b.bone("body", None, [0, 12, 0], [c for c in body if c])
    # arms, held out like the vanilla undead
    for sd, nm in ((-1, "R"), (1, "L")):
        x = sd * 6.4; w = limb
        arm = [inner([x - w / 2, 12, -w / 2], [w, 11, w], BONE if sk else HUSK)]
        lost = sk and sd > 0        # the old one has lost a whole sleeve below the elbow
        arm += [p([x - 2.4, 18, -2.4], [4.8, 6.4, 4.8], main, holes=holes * 0.6, stripe=((1, 2), trim))]
        if not lost: arm += [p([x - 2.2, 13.5, -2.2], [4.4, 4.5, 4.4], main, holes=holes), p([x - 2.5, 13, -2.5], [5, 1.4, 5], GREY, holes=0), p([x - 1.9, 11, -1.9], [3.8, 2.4, 3.8], trim, holes=0.3 if sk else 0)]
        else: arm += [inner([x - 1.5, 10.8, -1.5], [3, 1.4, 2], BONE)]
        b.bone("arm" + nm, None, [x, 22, 0], [c for c in arm if c], None if suit_only else [-82, 0, sd * 3])
    # head + helmet
    head = []
    if sk: head += [inner([-3.5, 25, -3.5], [7, 7, 7], BONE), inner([-2.6, 28, -3.8], [2, 1.6, 1], BLACK), inner([0.6, 28, -3.8], [2, 1.6, 1], BLACK), inner([-0.5, 26.8, -3.8], [1, 1, 1], HUSK_D), inner([-2.2, 25.2, -3.8], [4.4, 1, 1], (70, 50, 34))]
    else: head += [inner([-4, 24.5, -4], [8, 8, 8], HUSK), inner([-3, 28.4, -4.3], [2.2, 1.2, 1], (26, 18, 14)), inner([0.8, 28.4, -4.3], [2.2, 1.2, 1], (26, 18, 14)), inner([-2.4, 26, -4.3], [4.8, 1.2, 1], HUSK_D), inner([-4.1, 31, -4.1], [8.2, 1.6, 8.2], HUSK_D)]
    Hh = holes * 0.45
    head += [p([-5.6, 24, 4.4], [11.2, 10, 1.2], main, holes=Hh), p([-5.6, 24, -5], [1.2, 10, 9.6], main, holes=Hh), p([4.4, 24, -5], [1.2, 10, 9.6], main, holes=Hh),
             p([-5.6, 33.4, -5], [11.2, 1.2, 10.6], main, holes=0)]
    if k == "b": head += [p([-4.2, 34.6, -3.6], [8.4, 1.2, 7.6], main, holes=0)]
    head += [p([-5.6, 24, -5.6], [11.2, 1.6, 1], GREY, holes=0), p([-5.6, 32.2, -5.6], [11.2, 1.6, 1], trim, holes=0), p([-5.6, 25.6, -5.6], [1.2, 6.6, 1], GREY, holes=0), p([4.4, 25.6, -5.6], [1.2, 6.6, 1], GREY, holes=0)]
    rnd = random.Random(ord(k) + sk)
    def shard(x, y, w, h): head.append(b.c([x, y, -5.4], [w, h, 1], GLASS, grain=20))
    if L["visor"] == "smashed":
        for x, w, hs in ((-4.4, 1.4, 4), (-3, 1.2, 2), (-1.8, 1, 1), (2.4, 1, 1), (3.2, 1.2, 3)): shard(x, 32.2 - hs, w, hs)
        for x, w, hs in ((-4.4, 2, 2), (-2.4, 1, 1), (1.4, 1.4, 1), (2.8, 1.6, 3)): shard(x, 25.6, w, hs)
    elif L["visor"] == "cracked":
        for i in range(9): shard(-4.4 + i * 0.45, 25.6 + i * 0.55, 1, 1)       # a diagonal band of glass still hanging
        for x, y, w, h in ((-4.4, 28, 1.6, 4.2), (-2.8, 30.4, 2.4, 1.8), (2.6, 25.6, 1.8, 3.4), (1.2, 25.6, 1.4, 1.6)): shard(x, y, w, h)
    else:
        head += [b.c([x, 33, -6.2], [1, 2, 1], (60, 50, 40)) for x in (-5, -2, 3)] + [b.c([-6.4, 26, -5.8], [1, 5, 1], (60, 50, 40))]   # bent hinge stumps, a hose
        head += [b.c([4.8 + i * 0.4, 25 - i * 1.3, -5 + i * 0.3], [1, 2, 1], (40, 40, 44)) for i in range(5)]
    b.bone("head", None, [0, 24, 0], [c for c in head if c], None if suit_only else [8 if sk else 3, 0, 5 if sk else -3])
    T = 1.4
    walk = {"loop": True, "animation_length": T, "bones": {"legR": {"rotation": K_(T, lambda q: (28 * S_(q), 0, 0))}, "legL": {"rotation": K_(T, lambda q: (-28 * S_(q), 0, 0))},
            "armR": {"rotation": K_(T, lambda q: (4 * S_(2 * q), 0, 0))}, "armL": {"rotation": K_(T, lambda q: (-4 * S_(2 * q), 0, 0))}, "head": {"rotation": K_(T, lambda q: (0, 9 * S_(q), 0))}}}
    att = {"armR": {"rotation": K_(0.8, lambda q: (-34 * math.sin(math.pi * q), 0, 0))}, "armL": {"rotation": K_(0.8, lambda q: (-34 * math.sin(math.pi * q), 0, 0))}}
    pre = f"animation.qol_mars_{kind}_{k}."
    return b.done({pre + "walk": walk, pre + "attack": {"loop": True, "animation_length": 0.8, "bones": att}}, f"mars_{kind}_{k}")

if __name__ == "__main__":
    for kind, out, label in (("husk", "mars_husk", "shambling"), ("parched", "mars_parched", "shambling")):
        sheet([V(undead(k, L, kind)) for k, L in SUITS.items()], [L["title"] for L in SUITS.values()], os.path.join(IMG, out + "_options.gif"), ("head",), label, (-34, 0), yaw=30, cview=(18, 6), still=4)
