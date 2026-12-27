#!/usr/bin/env python3
"""Design round (2026-12-27): the scary clawed mobs (T18 to T20), three realistic versions each. PREVIEW ONLY, nothing here is in the pack.
Run from QoL_BP: python3 design/claws.py [chupacabra gigantoraptor ...] -> images/<name>_options.gif. Front is -z, 16 px = 1 block = 1 metre."""
import math, os, sys
import numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
from arthropods import B, TOOTH, BLACK
from beasts import box, chain, teeth, eyes, lift, V_, sheet, K, S_, AIR, IMG, SIDES

o = lambda p, a, b: math.sin(math.pi * min(1, max(0, (p - a) / (b - a)))) ** 2

def claw(b, name, parent, p, direction, ln, w, col):
    """a curved claw: two pieces, the tip hooking down"""
    d = np.array(direction, float); d /= np.linalg.norm(d); p = np.array(p, float)
    mid = p + d * ln * 0.6; tip = mid + (d * 0.3 + np.array((0, -0.8, 0))) * ln * 0.5
    b.seg(name + "a", parent, tuple(p), tuple(mid), w, col); b.seg(name + "b", name + "a", tuple(mid), tuple(tip), max(1, w - 1), col)

# ------------------------------------------------------------------------------------------------ the theropod body plan
def theropod(name, k, L, S):
    b = B(f"{name}_{k}", 1024, sum(map(ord, name)) * 7 + ord(k)); body, belly, acc, dark = L["body"], L["belly"], L["acc"], L["dark"]
    hip, bw, bh, bl = S["hip"], S["bw"], S["bh"], S["bl"]; band = L.get("band", 0); fz = S.get("feather", False)
    b.bone("root", None, [0, 0, 0])
    front = -bl * 0.62
    cubes = [box(b, 0, hip, front, bw, bh, bl, body, band=band), box(b, 0, hip - bh / 2, front + 2, bw - 4, 4, bl - 4, belly), box(b, 0, hip + bh / 2, front + 4, bw - 6, 3, bl - 8, dark)]
    if S.get("belly"): cubes.append(box(b, 0, hip - bh * 0.45, front + bl * 0.2, bw + 3, bh * 0.55, bl * 0.6, belly))
    if S.get("hump"):
        for i, hh in enumerate((5, 10, 15, 16, 11, 5)): cubes.append(box(b, 0, hip + bh / 2 + hh / 2, front + 4 + i * (bl - 8) / 6, 4, hh, (bl - 8) / 6 + 1, acc if hh > 12 else body))
    if fz: cubes += [box(b, sx, hip - 2 - (i % 3) * 3, front + 3 + i * 4, 2, 7, 3, dark if i % 2 else body) for sx in (-bw / 2 - 1, bw / 2 + 1) for i in range(int(bl - 6) // 4)]
    b.bone("body0", "root", [0, hip, 0], cubes, [S.get("tilt", 0), 0, 0])
    # neck and head
    par, z, y = chain(b, "neck", "body0", S["neck"], front + 3, hip + bh * 0.2, -1, body, belly, (lambda i, w, h, d, yy, zz: [box(b, 0, yy + h / 2 + 1, zz + 1, 2, 3, max(2, d - 3), dark)]) if fz else None, band=band)
    S["head"](b, par, z, y, L)
    # tail
    tpar, tz, ty = chain(b, "tail", "body0", S["tail"], front + bl - 2, hip + 1, 1, body, belly, None, band=band)
    if S.get("fan"):
        b.bone("fan", tpar, [0, ty, tz], [box(b, sd * (i * 2.5 + 1), ty + 0.3 * i, tz - 8 + i * 2, 3, 1, 22 - i * 3, acc if i % 2 else dark) for sd in (-1, 1) for i in range(4)])
    # arms: long, held forward, ending in the claws
    up, low, aw = S["arm"]
    for sd, nm in SIDES:
        sh = (sd * (bw / 2 - 1), hip - bh * 0.1, front + 7); el = (sd * (bw / 2 + 5), sh[1] - up, sh[2] + up * 0.25); wr = (sd * (bw / 2 + 4), el[1] - low * 0.35, el[2] - low * 0.92)
        b.bone("arm" + nm, "body0", list(sh)); b.seg("upper" + nm, "arm" + nm, sh, el, aw, body)
        b.bone("fore" + nm, "arm" + nm, list(el)); b.seg("lower" + nm, "fore" + nm, el, wr, max(2, aw - 2), body)
        if S.get("wingfeathers"):
            b.bone("quill" + nm, "fore" + nm, list(el), [box(b, sd * (bw / 2 + 5), el[1] - i * low * 0.06 - 6 - (6 - i) * 0.6, el[2] - (i + 1) * low * 0.14, 1, 15 - i, 4, acc if i % 2 else dark) for i in range(6)])
        hand = (wr[0], wr[1] - 3, wr[2] - 4); b.seg("palm" + nm, "fore" + nm, wr, hand, max(3, aw - 1), dark)
        lens = S["claws"]
        for i, ln in enumerate(lens):
            off = (i - (len(lens) - 1) / 2) * S.get("spread", 3)
            claw(b, f"claw{i}{nm}", "fore" + nm, (hand[0] + sd * off, hand[1], hand[2]), (sd * off * 0.06, -0.55, -1), ln, S.get("claww", 2), L["claw"])
    # legs: thigh forward, shin back, long foot, three clawed toes
    for sd, nm in SIDES:
        h = (sd * (bw / 2 - 1), hip - 2, 4); kn = (sd * (bw / 2 + 2), hip * 0.56, -hip * 0.16); an = (sd * (bw / 2 + 2), hip * 0.24, hip * 0.18); ft = (sd * (bw / 2 + 2), 2.5, hip * 0.02)
        lw = S["leg"]
        b.bone("leg" + nm, "root", list(h)); b.seg("thigh" + nm, "leg" + nm, h, kn, lw + 3, body)
        b.bone("shin" + nm, "leg" + nm, list(kn)); b.seg("tib" + nm, "shin" + nm, kn, an, lw, body); b.seg("meta" + nm, "shin" + nm, an, ft, max(2, lw - 2), dark)
        toes = []
        for t in (-1, 0, 1):
            x = ft[0] + t * (lw * 0.7)
            toes += [box(b, x, 1.5, ft[2] - 10, 2, 3, 11, dark), box(b, x, 1.2, ft[2] - 14 if t == 0 else ft[2] - 13, 1, 2, 4, L["claw"])]
        b.bone("foot" + nm, "shin" + nm, list(ft), toes)
    T = 1.6; walk = {"body0": {"position": K(T, lambda p: (0, 1.4 * abs(S_(p)), 0))}}
    for sd, nm in SIDES:
        ph = 0 if sd > 0 else 0.5
        walk["leg" + nm] = {"rotation": K(T, lambda p, ph=ph: (20 * S_(p + ph), 0, 0))}
        walk["shin" + nm] = {"rotation": K(T, lambda p, ph=ph: (14 * max(0, S_(p + ph + 0.25)), 0, 0))}
        walk["arm" + nm] = {"rotation": K(T, lambda p, ph=ph: (5 * S_(p + ph), 0, 0))}
    for i in range(len(S["neck"])): walk[f"neck{i}"] = {"rotation": K(T, lambda p, i=i: (1.5 * S_(2 * p - i * 0.1), 1.5 * S_(p - i * 0.08), 0))}
    for i in range(len(S["tail"])): walk[f"tail{i}"] = {"rotation": K(T, lambda p, i=i: (0, 4 * S_(p - i * 0.1), 0))}
    # the threat: rear up, arms wide, mouth open, then both claws rake down
    A = 2.0; rear = lambda p: o(p, 0.0, 0.75); slash = lambda p: o(p, 0.55, 1.0)
    att = {"body0": {"rotation": K(A, lambda p: (-18 * rear(p) + 12 * slash(p), 0, 0))}, "jaw": {"rotation": K(A, lambda p: (36 * o(p, 0.05, 0.95), 0, 0))}}
    for sd, nm in SIDES:
        att["arm" + nm] = {"rotation": K(A, lambda p, sd=sd: (-70 * rear(p) + 30 * slash(p), 0, -sd * 45 * rear(p)))}
        att["fore" + nm] = {"rotation": K(A, lambda p: (-35 * rear(p) + 25 * slash(p), 0, 0))}
    return V_(b, k, walk, T, att, A)

# ------------------------------------------------------------------------------------------------ heads
def jaw(b, y, z, w, ln, col, n=0, tooth=2):
    b.bone("jaw", "head", [0, y - 2, z - 2], [box(b, 0, y - 4, z - ln, w, 3, ln - 1, col), box(b, 0, y - 2.3, z - ln + 1, max(1, w - 2), 1, ln - 4, (130, 40, 48))] + (teeth(b, w / 2, y - 2.5, z - ln + 1, n, (ln - 8) / max(1, n), tooth, down=False) if n else []), [5, 0, 0])

def head_giganto(b, par, z, y, L):   # oviraptorid: short deep toothless beak, a rounded crest
    c = [box(b, 0, y + 2, z - 12, 11, 10, 13, L["body"]), box(b, 0, y + 1, z - 19, 7, 7, 8, L["beak"]), box(b, 0, y - 1, z - 22, 5, 5, 4, L["beak"])]
    c += [box(b, 0, y + 9 + h / 2 - 2, z - 16 + i * 3, 2, h, 4, L["acc"]) for i, h in enumerate((4, 7, 8, 6))] + eyes(b, 4, y + 3, z - 11, 3, L["eye"])
    b.bone("head", par, [0, y, z], c); jaw(b, y, z, 6, 18, L["beak"])

def head_theri(b, par, z, y, L):   # small head, leaf-cropping beak
    c = [box(b, 0, y + 1, z - 9, 8, 7, 10, L["body"]), box(b, 0, y, z - 15, 5, 5, 7, L["body"]), box(b, 0, y - 0.5, z - 18, 4, 4, 4, L["beak"]), box(b, 0, y + 6, z - 7, 3, 3, 7, L["acc"])]
    b.bone("head", par, [0, y, z], c + eyes(b, 3, y + 1.5, z - 9, 3, L["eye"])); jaw(b, y, z, 4, 15, L["beak"])

def head_deino(b, par, z, y, L):   # very long skull with a broad duck bill and a deep lower jaw
    c = [box(b, 0, y + 1, z - 11, 9, 9, 12, L["body"]), box(b, 0, y, z - 30, 6, 5, 20, L["body"]), box(b, 0, y - 1, z - 39, 11, 4, 10, L["beak"])]
    b.bone("head", par, [0, y, z], c + eyes(b, 3.5, y + 3, z - 9, 3, L["eye"])); jaw(b, y, z, 8, 37, L["beak"])

def head_maip(b, par, z, y, L):   # long, low megaraptorid snout full of small teeth
    c = [box(b, 0, y + 2, z - 12, 11, 10, 13, L["body"]), box(b, 0, y + 1, z - 33, 7, 6, 22, L["body"]), box(b, 0, y + 7, z - 11, 9, 2, 9, L["dark"])]
    c += [box(b, sx, y + 7, z - 10, 2, 3, 4, L["acc"]) for sx in (-4, 4)] + eyes(b, 4, y + 3, z - 10, 3, L["eye"]) + teeth(b, 3.5, y - 2, z - 32, 9, 2.3, 3)
    b.bone("head", par, [0, y, z], c); jaw(b, y, z, 6, 32, L["belly"], 9)

def head_bary(b, par, z, y, L):   # crocodile snout: narrow, hooked rosette at the tip, small crest
    c = [box(b, 0, y + 2, z - 12, 10, 9, 13, L["body"]), box(b, 0, y + 1, z - 34, 4, 5, 23, L["body"]), box(b, 0, y + 0.5, z - 42, 7, 6, 9, L["body"]), box(b, 0, y + 7, z - 24, 2, 4, 8, L["acc"])]
    c += eyes(b, 3.5, y + 3, z - 10, 3, L["eye"]) + teeth(b, 2, y - 1.5, z - 33, 9, 2.4, 3) + teeth(b, 3.5, y - 2.5, z - 42, 3, 2.6, 5)
    b.bone("head", par, [0, y, z], c); jaw(b, y, z, 4, 40, L["belly"], 12)

def head_sauro(b, par, z, y, L):   # big allosaur: deep skull, horns over the eyes, blade teeth
    c = [box(b, 0, y + 2, z - 14, 14, 14, 15, L["body"]), box(b, 0, y + 1, z - 31, 10, 11, 18, L["body"]), box(b, 0, y + 7, z - 30, 4, 2, 17, L["dark"])]
    c += [box(b, sx, y + 9, z - 16, 3, 7, 5, L["acc"]) for sx in (-6, 6)] + eyes(b, 5.5, y + 4, z - 13, 3, L["eye"]) + teeth(b, 5, y - 4.5, z - 30, 7, 3, 5)
    b.bone("head", par, [0, y, z], c); jaw(b, y - 3, z, 9, 30, L["belly"], 7, 3)

# ------------------------------------------------------------------------------------------------ species
def seq(*sp): return list(sp)
def tailseq(n, w, h, d, k=0.82): return [(max(3, round(w * (1 - i / n * k))), max(3, round(h * (1 - i / n * k))), d) for i in range(n)]
SHAPES = {
 "gigantoraptor": dict(hip=54, bw=22, bh=24, bl=42, tilt=-8, neck=seq((11, 13, 9, 7), (9, 11, 9, 7), (8, 9, 9, 6), (7, 8, 9, 3)), tail=tailseq(6, 15, 16, 11), fan=True,
                       arm=(20, 22, 6), claws=(9, 10, 8), leg=6, head=head_giganto, feather=True, wingfeathers=True),
 "therizinosaurus": dict(hip=52, bw=30, bh=32, bl=40, tilt=-28, belly=True, neck=seq((11, 13, 10, 3), (9, 11, 10, 3), (7, 9, 10, 3), (6, 7, 10, 1), (5, 6, 9, 0)), tail=tailseq(5, 17, 17, 10),
                         arm=(30, 26, 9), claws=(36, 33, 28), claww=3, spread=5, leg=9, head=head_theri, feather=True),
 "deinocheirus": dict(hip=62, bw=28, bh=30, bl=52, tilt=-6, belly=True, hump=True, neck=seq((13, 16, 10, 6), (11, 13, 10, 6), (9, 11, 10, 3), (8, 9, 10, 0)), tail=tailseq(7, 18, 18, 12), fan=True,
                      arm=(34, 34, 8), claws=(15, 16, 14), claww=3, spread=4, leg=9, head=head_deino, feather=True),
 "maip": dict(hip=50, bw=19, bh=21, bl=46, tilt=-3, neck=seq((11, 13, 9, 4), (10, 12, 9, 4), (9, 11, 9, 2)), tail=tailseq(8, 15, 17, 13),
              arm=(24, 22, 8), claws=(26, 23, 9), claww=3, spread=4, leg=7, head=head_maip, feather=True),
 "baryonyx": dict(hip=42, bw=18, bh=20, bl=46, tilt=2, neck=seq((11, 13, 9, 4), (9, 11, 9, 4), (8, 10, 9, 2)), tail=tailseq(8, 14, 16, 12),
                  arm=(19, 19, 8), claws=(24, 10, 9), claww=3, spread=4, leg=6, head=head_bary),
 "saurophaganax": dict(hip=56, bw=23, bh=27, bl=52, tilt=-2, neck=seq((15, 18, 9, 5), (13, 16, 9, 5), (12, 15, 8, 2)), tail=tailseq(8, 19, 22, 13),
                       arm=(18, 17, 8), claws=(15, 14, 11), claww=3, spread=3, leg=9, head=head_sauro),
}
def pal(title, body, belly, acc, dark, claw, eye=(200, 120, 20), beak=(150, 134, 100), band=0): return dict(title=title, body=body, belly=belly, acc=acc, dark=dark, claw=claw, eye=eye, beak=beak, band=band)
BONE, HORN, INK = (214, 198, 160), (86, 66, 48), (30, 24, 22)
LOOKS = {
 "gigantoraptor": {"a": pal("1  Black and white, red crest", (44, 40, 44), (196, 188, 176), (188, 40, 30), (18, 16, 20), INK, band=11),
                   "b": pal("2  Rust brown, barred", (146, 84, 44), (204, 168, 122), (226, 196, 150), (78, 44, 24), HORN, band=7),
                   "c": pal("3  Ash grey, blue crest", (112, 118, 122), (178, 180, 176), (44, 92, 150), (52, 56, 62), INK)},
 "therizinosaurus": {"a": pal("1  Dark brown, pale claws", (86, 62, 44), (142, 116, 86), (168, 68, 40), (42, 30, 22), BONE, (230, 150, 20)),
                     "b": pal("2  Grey shag, black claws", (104, 102, 96), (164, 158, 142), (60, 56, 54), (44, 42, 40), INK, (210, 40, 24), band=9),
                     "c": pal("3  Forest moss, horn claws", (74, 88, 52), (150, 148, 104), (190, 150, 50), (34, 42, 26), HORN, (230, 170, 30))},
 "deinocheirus": {"a": pal("1  Swamp brown, red hump", (118, 92, 62), (182, 160, 122), (170, 60, 40), (62, 46, 32), HORN),
                  "b": pal("2  Dusk grey, striped", (88, 92, 100), (170, 166, 156), (214, 150, 50), (38, 40, 48), INK, band=9),
                  "c": pal("3  Black river giant", (40, 38, 36), (118, 106, 88), (200, 188, 160), (16, 14, 14), BONE, (210, 40, 24))},
 "maip": {"a": pal("1  Charcoal, pale face stripes", (58, 56, 60), (170, 160, 146), (196, 60, 40), (26, 24, 28), INK, (240, 180, 20)),
          "b": pal("2  Patagonian snow-shadow", (164, 168, 170), (222, 220, 212), (60, 66, 80), (78, 82, 92), INK, (90, 170, 220), band=11),
          "c": pal("3  Night hunter, rust bars", (50, 34, 30), (130, 92, 66), (150, 70, 34), (20, 14, 12), BONE, (220, 40, 20), band=7)},
 "baryonyx": {"a": pal("1  River green", (80, 100, 70), (184, 178, 132), (200, 90, 40), (40, 52, 36), HORN, band=9),
              "b": pal("2  Mud brown, croc back", (112, 90, 60), (188, 170, 130), (150, 50, 40), (56, 44, 30), INK, band=6),
              "c": pal("3  Heron blue-grey", (76, 98, 118), (196, 200, 196), (222, 140, 40), (34, 46, 62), INK)},
 "saurophaganax": {"a": pal("1  Dust orange, dark bars", (168, 112, 60), (212, 180, 130), (176, 40, 30), (80, 48, 28), HORN, band=10),
                   "b": pal("2  Dark olive, red horns", (76, 72, 46), (156, 142, 100), (196, 36, 26), (34, 32, 22), INK),
                   "c": pal("3  Scarred slate", (78, 72, 76), (148, 134, 128), (140, 30, 34), (34, 30, 34), BONE, (230, 40, 20), band=13)},
}

# ------------------------------------------------------------------------------------------------ CHUPACABRA (after the pictures he sent)
CHUPA = {
 "a": dict(title="1  Blue skin, brown wings", body=(56, 162, 184), dark=(28, 98, 122), memb=(108, 70, 50), bone=(62, 40, 30), spine=(150, 44, 30), claw=(70, 52, 24), fang=(236, 180, 44)),
 "b": dict(title="2  Night blue, black wings", body=(44, 92, 138), dark=(22, 48, 82), memb=(34, 34, 46), bone=(14, 14, 20), spine=(30, 50, 84), claw=(16, 14, 16), fang=(232, 222, 186)),
 "c": dict(title="3  Mangy grey, torn wings", body=(126, 132, 130), dark=(70, 74, 76), memb=(88, 62, 58), bone=(48, 36, 34), spine=(60, 30, 28), claw=(30, 24, 20), fang=(214, 186, 110)),
}
def chupacabra(k, L):
    b = B("chupacabra_" + k, 512, ord(k) * 409); body, dark, memb, bone, spine = (L[x] for x in ("body", "dark", "memb", "bone", "spine")); torn = k == "c"; hip = 18
    b.bone("root", None, [0, 0, 0])
    cubes = [box(b, 0, hip + 1, -3, 9, 9, 8, body), box(b, 0, hip + 3, -12, 14, 12, 10, body), box(b, 0, hip - 2, -11, 8, 3, 9, dark)]
    cubes += [box(b, 0, hip + 10 + h / 2 - 1, -10 + i * 3.2, 1, h, 2, spine) for i, h in enumerate((5, 6, 5, 3))]
    cubes += [box(b, sx, hip + 3 + dy, -12.4, 1, 1, 8, dark) for sx in (-7.3, 7.3) for dy in (-3, 0, 3)]
    b.bone("body0", "root", [0, hip, 0], cubes, [-30, 0, 0])
    # head pushed forward, big red eyes high on the sides, fangs hanging outside the mouth
    hy, hz = hip + 7, -12
    head = [box(b, 0, hy, hz - 9, 11, 9, 10, body), box(b, 0, hy - 2, hz - 14, 7, 5, 6, body), box(b, 0, hy + 5, hz - 8, 7, 2, 7, dark)]
    for sd in (-1, 1):
        head += [b.c([sd * 6 - 2.5, hy - 0.5, hz - 9.5], [5, 5, 5], (196, 20, 20), grain=5), b.c([sd * 6.5 - 0.5, hy + 2.5, hz - 10], [1, 1, 1], (255, 190, 170), grain=2)]
    head += [box(b, sx, hy - 7 - (1 if abs(sx) < 2 else 0), hz - 14.5 + abs(sx) * 0.3, 1, 7 if abs(sx) < 3 else 5, 2, L["fang"]) for sx in (-2.8, -1, 1, 2.8)]
    head += [box(b, 0, hy + 6 + h / 2, hz - 9 + i * 3, 1, h, 2, spine) for i, h in enumerate((7, 6, 4))] + [box(b, 0, hy - 4, hz - 13, 5, 1, 7, (90, 16, 20))]
    b.bone("head", "body0", [0, hy, hz], head, [22, 0, 0])
    b.bone("jaw", "head", [0, hy - 4, hz - 6], [box(b, 0, hy - 6, hz - 13, 6, 2, 8, dark), box(b, 0, hy - 8, hz - 16, 2, 1, 8, (190, 30, 40))], [14, 0, 0])
    for sd, nm in SIDES:
        sh = (sd * 7, hip + 5, -9); el = (sd * 16, hip - 1, -7); wr = (sd * 15, hip - 8, -18)
        b.bone("arm" + nm, "body0", list(sh)); b.seg("upper" + nm, "arm" + nm, sh, el, 4, body)
        b.bone("fore" + nm, "arm" + nm, list(el)); b.seg("lower" + nm, "fore" + nm, el, wr, 3, body); b.seg("palm" + nm, "fore" + nm, wr, (wr[0], wr[1] - 2, wr[2] - 3), 5, body)
        for i in range(3): claw(b, f"claw{i}{nm}", "fore" + nm, (wr[0] + sd * (i - 1) * 2.6, wr[1] - 2, wr[2] - 3), (sd * (i - 1) * 0.3, -0.5, -1), 9, 2, L["claw"])
        h = (sd * 4, hip - 1, 0); kn = (sd * 8, hip - 4, -8); an = (sd * 8, 7, 5); ft = (sd * 8, 1.5, 0)
        b.bone("leg" + nm, "root", list(h)); b.seg("thigh" + nm, "leg" + nm, h, kn, 5, body)
        b.bone("shin" + nm, "leg" + nm, list(kn)); b.seg("tib" + nm, "shin" + nm, kn, an, 3, body); b.seg("meta" + nm, "shin" + nm, an, ft, 2, dark)
        b.bone("foot" + nm, "shin" + nm, list(ft), [box(b, ft[0] + t * 2.5, 1, ft[2] - 6, 1, 2, 7, dark) for t in (-1, 0, 1)] + [box(b, ft[0] + t * 2.5, 0.8, ft[2] - 9, 1, 1, 3, L["claw"]) for t in (-1, 0, 1)])
        # bat wing: arm bone along the top, finger bones hanging from it, membrane between with a scalloped edge
        root = (sd * 5, hip + 9, -6); wcub = []
        for i in range(26):
            x = root[0] + sd * i; top = root[1] + round(9 * math.sin(math.pi * min(1, i / 36) * 1.1)) + i * 0.15
            depth = round((20 - i * 0.35) * (0.65 + 0.35 * abs(math.sin(math.pi * i / 8.5))))
            if torn and i % 7 in (3, 4): depth = round(depth * 0.55)
            x0 = x if sd > 0 else x - 1
            wcub += [b.c([x0, top - 1, root[2]], [1, 2, 2], bone), b.c([x0, top - 1 - depth, root[2] + 0.6], [1, max(1, depth), 1], memb, grain=8)]
            if i % 8 == 0: wcub.append(b.c([x0, top - 2 - depth, root[2]], [1, depth + 1, 1], bone))
        wcub.append(b.c([root[0] + sd * 25 - (0 if sd > 0 else 1), root[1] + 11, root[2] - 1], [1, 4, 1], L["claw"]))
        b.bone("wing" + nm, "body0", list(root), wcub, list(lift(sd, 4, -22)))
    par = "body0"; z = 4
    for i, (w, d) in enumerate(((5, 6), (4, 6), (3, 6), (2, 6))):
        b.bone(f"tail{i}", par, [0, hip, z], [box(b, 0, hip, z, w, w, d + 1, body), box(b, 0, hip + w / 2 + 1, z + 2, 1, 3, 2, spine)]); par = f"tail{i}"; z += d
    T = 1.0; walk = {"body0": {"position": K(T, lambda p: (0, 2.2 * abs(S_(p)), 0))}, "head": {"rotation": K(T, lambda p: (3 * S_(2 * p), 10 * S_(p), 0))}}
    for sd, nm in SIDES:
        ph = 0 if sd > 0 else 0.5
        walk["leg" + nm] = {"rotation": K(T, lambda p, ph=ph: (28 * S_(p + ph), 0, 0))}
        walk["shin" + nm] = {"rotation": K(T, lambda p, ph=ph: (20 * max(0, S_(p + ph + 0.25)), 0, 0))}
        walk["arm" + nm] = {"rotation": K(T, lambda p, ph=ph: (12 * S_(p + ph + 0.5), 0, 0))}
        walk["wing" + nm] = {"rotation": K(T, lambda p, sd=sd: lift(sd, 4 * S_(2 * p)))}
    for i in range(4): walk[f"tail{i}"] = {"rotation": K(T, lambda p, i=i: (4 * S_(p - i * 0.15), 9 * S_(p - i * 0.15), 0))}
    A = 1.6; up = lambda p: o(p, 0.0, 0.85)
    att = {"root": {"position": K(A, lambda p: (0, 14 * o(p, 0.25, 0.85), -12 * o(p, 0.25, 0.95)))}, "jaw": {"rotation": K(A, lambda p: (34 * up(p), 0, 0))}, "head": {"rotation": K(A, lambda p: (-14 * up(p), 0, 0))}}
    for sd, nm in SIDES:
        att["arm" + nm] = {"rotation": K(A, lambda p, sd=sd: (-75 * o(p, .1, .7) + 20 * o(p, .65, 1), 0, -sd * 30 * o(p, .1, .7)))}
        att["wing" + nm] = {"rotation": K(A, lambda p, sd=sd: lift(sd, 26 * up(p) * math.cos(4 * math.pi * p), 22 * up(p)))}
    return V_(b, k, walk, T, att, A)

# ------------------------------------------------------------------------------------------------
def main():
    for job in sys.argv[1:] or ["chupacabra", *SHAPES]:
        if job == "chupacabra": table, make = CHUPA, chupacabra
        else: table, make = LOOKS[job], lambda k, L, job=job: theropod(job, k, L, SHAPES[job])
        sheet([make(k, L) for k, L in table.items()], [L["title"] for L in table.values()], os.path.join(IMG, job + "_options.gif"), "attacking", "walking", AIR, 48, 10)
if __name__ == "__main__": main()
