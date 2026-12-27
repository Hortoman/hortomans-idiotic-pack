#!/usr/bin/env python3
"""Design round (2026-12-27, T21 to T23): shrew, Jaekelopterus, spiny sea scorpion, three realistic colourings each. PREVIEW ONLY, nothing here is in the pack.
Run from QoL_BP: python3 design/critters.py [shrew jaekelopterus mixopterus] -> images/<name>_options.gif. Front is -z, 16 px = 1 block."""
import math, os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
from arthropods import B, TOOTH, BLACK
from beasts import box, V_, sheet, K, S_, IMG, SIDES, AIR, SEA

o = lambda p, a, b: math.sin(math.pi * min(1, max(0, (p - a) / (b - a)))) ** 2

# ------------------------------------------------------------------------------------------------ SHREW (drawn large; scaled down in the game)
SHREW = {
 "a": dict(title="1  Common shrew: brown, pale belly", body=(108, 76, 52), belly=(188, 164, 134), dark=(70, 48, 34), skin=(208, 146, 132)),
 "b": dict(title="2  Water shrew: black, white belly", body=(36, 34, 40), belly=(222, 220, 214), dark=(20, 18, 24), skin=(190, 128, 124)),
 "c": dict(title="3  White-toothed shrew: grey", body=(128, 118, 108), belly=(196, 188, 176), dark=(84, 76, 70), skin=(214, 162, 146)),
}
def shrew(k, L):
    b = B("shrew_" + k, 512, ord(k) * 77); body, belly, dark, skin = L["body"], L["belly"], L["dark"], L["skin"]; Y = 12
    b.bone("root", None, [0, 0, 0])
    b.bone("body0", "root", [0, Y, 0], [box(b, 0, Y, -7, 12, 11, 17, body), box(b, 0, Y - 5.5, -6, 10, 2, 15, belly), box(b, 0, Y + 0.5, 8, 10, 9, 5, body), box(b, 0, Y + 5.6, -5, 6, 1, 13, dark)])
    head = [box(b, 0, Y + 0.5, -15, 9, 8, 9, body), box(b, 0, Y - 0.5, -20, 6, 5, 6, body), box(b, 0, Y - 1, -25, 3, 3, 6, body), box(b, 0, Y - 1, -27.5, 2, 2, 3, skin), box(b, 0, Y - 3.5, -20, 4, 2, 11, belly)]
    for sd in (-1, 1):
        head += [b.c([sd * 4 - 1, Y + 1.5, -18], [2, 2, 2], BLACK, grain=3), b.c([sd * 4.5 - 1.5, Y + 3.5, -13], [3, 3, 1], skin)]
        head += [b.c([sd * (2 + i) - 0.5, Y - 1 - i * 0.4, -25 + i], [1, 1, 1], dark) for i in range(2)]
        head += [box(b, sd * 5, Y - 1 + dy, -25, 6, 0.5, 1, (226, 220, 206)) for dy in (-1, 1)]
    b.bone("head", "body0", [0, Y, -11], head)
    for z, nm0 in ((-6, "f"), (6, "h")):
        for sd, nm in SIDES:
            x = sd * 5.5
            b.bone("leg" + nm0 + nm, "root", [x, 7, z], [box(b, x, 4.5, z - 1.5, 3, 6, 3, body), box(b, x, 1.2, z - 3.5, 3, 2, 5, skin)])
    par = "body0"; z = 10
    for i in range(5):
        b.bone(f"tail{i}", par, [0, Y - 2, z], [box(b, 0, Y - 2, z, 3 - (i > 2), 3 - (i > 2), 6, dark if i % 2 == 0 else body)]); par = f"tail{i}"; z += 5
    T = 0.5; walk = {"body0": {"position": K(T, lambda p: (0, 1.0 * abs(S_(p)), 0))}, "head": {"rotation": K(T, lambda p: (6 * S_(2 * p), 8 * S_(p), 0))}}
    for i, (leg, ph) in enumerate((("legfR", 0), ("legfL", 0.5), ("leghR", 0.5), ("leghL", 0))):
        walk[leg] = {"rotation": K(T, lambda p, ph=ph: (30 * S_(p + ph), 0, 0)), "position": K(T, lambda p, ph=ph: (0, 2 * max(0, S_(p + ph - 0.25)), 0))}
    for i in range(5): walk[f"tail{i}"] = {"rotation": K(T, lambda p, i=i: (0, 8 * S_(p - i * 0.12), 0))}
    A = 0.8; att = {"head": {"rotation": K(A, lambda p: (-18 * o(p, 0, .5) + 30 * o(p, .4, .9), 0, 0)), "position": K(A, lambda p: (0, 0, -3 * o(p, .35, .9)))}}
    return V_(b, k, walk, T, att, A)

# ------------------------------------------------------------------------------------------------ SEA SCORPIONS
def plates(b, L, n, w0, taper, h, d, z, Y, spiny):
    par = "body0"
    for i in range(n):
        w = max(4, round(w0 * (1 - i * taper))); hh = max(3, h - i // 3)
        cubes = [box(b, 0, Y, z, w, hh, d + 1, L["body"]), box(b, 0, Y + hh / 2, z + 1, max(2, w - 6), 1, d - 1, L["dark"]), box(b, 0, Y - hh / 2, z + 1, max(2, w - 4), 1, d - 1, L["belly"])]
        cubes += [box(b, sx, Y - 1, z + d - 3, 2, 2, 4, L["dark"]) for sx in (-w / 2 - 0.5, w / 2 + 0.5)]
        if spiny: cubes.append(box(b, 0, Y + hh / 2 + 2, z + d - 2, 1, 4, 2, L["mark"]))
        b.bone(f"tail{i}", par, [0, Y, z], cubes); par = f"tail{i}"; z += d
    return par, z

def limb(b, name, parent, pts, w, col, spine=None):
    """a jointed limb as one bone: its pieces are siblings, so no turn is applied twice"""
    b.bone(name, parent, list(pts[0]))
    for i in range(len(pts) - 1): b.seg(f"{name}s{i}", name, pts[i], pts[i + 1], max(1, w - i), col, spine=spine)

def paddle_leg(b, L, sd, nm, x, y, z, big):
    b.bone("paddle" + nm, "body0", [x, y, z])
    b.seg("padarm" + nm, "paddle" + nm, (x, y, z), (x + sd * 11 * big, y - 3, z + 6), 3, L["body"])
    bx, bz = x + sd * 11 * big, z + 6; x0 = bx - (0 if sd > 0 else 1)
    cubes = [b.c([x0 + sd * i * 3 * big - (0 if sd > 0 else 2), y - 4, bz - 2 + i], [3, 1, max(3, round((10 - abs(i - 2) * 2) * big))], L["mark"] if i == 3 else L["dark"]) for i in range(5)]
    b.bone("blade" + nm, "paddle" + nm, [bx, y - 3, bz], cubes)

def swim(b, k, L, T, tails, extra):
    walk = dict(extra)
    for sd, nm in SIDES:
        walk["paddle" + nm] = {"rotation": K(T, lambda p, sd=sd: (14 * S_(p + 0.25), sd * 28 * S_(p), 0))}
    for i in range(tails): walk[f"tail{i}"] = {"rotation": K(T, lambda p, i=i: (4 * S_(p - i * 0.09), 0, 0))}
    walk["root"] = {"position": K(T, lambda p: (0, 1.5 * S_(p), 0))}
    return walk

def pal(title, body, belly, dark, mark, eye=(20, 18, 16)): return dict(title=title, body=body, belly=belly, dark=dark, mark=mark, eye=eye)
JAEK = {"a": pal("1  Estuary brown", (122, 88, 56), (178, 148, 108), (72, 50, 32), (176, 112, 58)),
        "b": pal("2  Deep-water slate", (70, 88, 100), (158, 166, 164), (36, 48, 60), (120, 150, 160)),
        "c": pal("3  Rust ambusher, black bars", (146, 70, 38), (196, 156, 110), (40, 26, 22), (206, 132, 56))}
MIXO = {"a": pal("1  Sand mottled", (170, 138, 92), (206, 184, 140), (98, 74, 48), (190, 96, 50)),
        "b": pal("2  Weed green", (92, 110, 68), (172, 176, 130), (50, 64, 40), (196, 170, 70)),
        "c": pal("3  Black and red spines", (44, 36, 36), (120, 92, 80), (22, 18, 20), (188, 40, 34), (200, 150, 30))}

def jaekelopterus(k, L):
    """the biggest one: huge toothed claws held out in front, big eyes, swimming paddles, a flat tail blade"""
    b = B("jaekelopterus_" + k, 1024, ord(k) * 191); Y = 18; body, dark = L["body"], L["dark"]
    b.bone("root", None, [0, 0, 0])
    head = [box(b, 0, Y, -20, 24, 9, 18, body), box(b, 0, Y + 4.5, -18, 16, 2, 14, dark), box(b, 0, Y - 4.5, -19, 20, 1, 16, L["belly"])]
    for sx in (-12, 7): head += [b.c([sx, Y + 1, -20], [5, 5, 9], L["eye"], grain=8), b.c([sx + (0 if sx < 0 else 4), Y + 4, -19], [1, 1, 1], (230, 230, 220), grain=2)]
    b.bone("body0", "root", [0, Y, 0], head)
    par, z = plates(b, L, 11, 22, 0.055, 8, 7, -3, Y, False)
    b.bone("fan", par, [0, Y, z], [box(b, 0, Y, z, 10, 2, 8, dark), box(b, 0, Y, z + 7, 14, 2, 8, L["mark"]), box(b, 0, Y, z + 14, 8, 2, 6, dark), box(b, 0, Y + 2, z + 2, 2, 3, 15, body)])
    for sd, nm in SIDES:   # the great chelicerae: long arm, then a toothed pincer
        root = (sd * 7, Y - 2, -19); el = (sd * 14, Y - 1, -36); wr = (sd * 11, Y - 3, -50)
        limb(b, "arm" + nm, "body0", [root, el, wr], 5, body)
        x = wr[0]
        fixed = [box(b, x, Y - 3, -68, 5, 4, 19, body), box(b, x - sd * 1, Y - 3, -73, 2, 3, 6, dark)] + [box(b, x - sd * 3.5, Y - 3, -66 + i * 3.5, 2 + 2 * (i % 2), 1, 1, TOOTH) for i in range(5)]
        b.bone("pincer" + nm, "arm" + nm, list(wr), [box(b, x, Y - 3, -54, 8, 6, 8, body)] + fixed)
        fx = x - sd * 8
        mov = [box(b, fx, Y - 3, -68, 4, 3, 18, dark), box(b, fx + sd * 1, Y - 3, -72, 2, 3, 5, dark)] + [box(b, fx + sd * 3, Y - 3, -65 + i * 3.5, 2 + 2 * ((i + 1) % 2), 1, 1, TOOTH) for i in range(5)]
        b.bone("finger" + nm, "pincer" + nm, [x - sd * 4, Y - 3, -52], [box(b, x - sd * 6, Y - 3, -54, 5, 3, 4, dark)] + mov)
        for i, z_ in enumerate((-22, -16, -10)):
            limb(b, f"leg{i}{nm}", "body0", [(sd * 9, Y - 3, z_), (sd * (19 + i * 2), Y - 4, z_ - 3 + i * 2), (sd * (23 + i * 2), 3, z_ - 1 + i * 3)], 3, dark)
        paddle_leg(b, L, sd, nm, sd * 11, Y - 2, -5, 1.25)
    T = 1.6; extra = {}
    for sd, nm in SIDES:
        extra["arm" + nm] = {"rotation": K(T, lambda p, sd=sd: (2 * S_(p), sd * 3 * S_(p), 0))}
        for i in range(3): extra[f"leg{i}{nm}"] = {"rotation": K(T, lambda p, i=i, sd=sd: (8 * S_(p + i / 3), sd * 9 * S_(p + i / 3 + 0.25), 0))}
    walk = swim(b, k, L, T, 11, extra); A = 1.4; att = {}
    for sd, nm in SIDES:   # open wide, lunge, snap shut
        att["finger" + nm] = {"rotation": K(A, lambda p, sd=sd: (0, sd * 30 * o(p, 0, .5), 0))}
        att["arm" + nm] = {"position": K(A, lambda p: (0, 0, 6 * o(p, 0, .4) - 12 * o(p, .4, .85))), "rotation": K(A, lambda p, sd=sd: (0, sd * 14 * o(p, 0, .45), 0))}
    return V_(b, k, walk, T, att, A)

def mixopterus(k, L):
    """the small spiny one: two pairs of long comb-spined catching legs, a humped back, a curved sting"""
    b = B("mixopterus_" + k, 512, ord(k) * 233); Y = 14; body, dark, mark = L["body"], L["dark"], L["mark"]
    b.bone("root", None, [0, 0, 0])
    head = [box(b, 0, Y, -13, 13, 7, 11, body), box(b, 0, Y + 3.5, -12, 8, 2, 8, dark)] + [b.c([sx, Y + 2, -14], [3, 3, 3], L["eye"]) for sx in (-6, 3)]
    head += [box(b, sx, Y - 1, -17, 2, 3, 5, mark) for sx in (-2.5, 2.5)]
    b.bone("body0", "root", [0, Y, 0], head)
    par, z = plates(b, L, 9, 14, 0.07, 7, 5, -2, Y, True)
    y = Y
    for i, (h_, rise) in enumerate(((5, 2), (7, 4), (8, 5))):
        b.bone(f"sting{i}", par, [0, y, z], [box(b, 0, y + rise / 2, z, 3, h_, 6, dark), box(b, 0, y + rise / 2 + h_ / 2 + 1, z + 2, 1, 3, 1, mark)]); par = f"sting{i}"; y += rise; z += 5
    b.bone("tip", par, [0, y, z], [box(b, 0, y + 1, z, 2, 2, 6, mark), box(b, 0, y - 1, z + 5, 1, 3, 1, mark)])
    for sd, nm in SIDES:
        for i, (z_, reach, ahead) in enumerate(((-15, 18, -34), (-11, 26, -26))):
            limb(b, f"arm{i}{nm}", "body0", [(sd * 5, Y - 2, z_), (sd * (reach * 0.65), Y + 4, z_ - 9), (sd * reach, Y - 3, ahead)], 3, body, spine=mark)
        limb(b, f"leg{nm}", "body0", [(sd * 6, Y - 3, -7), (sd * 15, Y - 2, -3), (sd * 20, 2, 1)], 2, dark)
        paddle_leg(b, L, sd, nm, sd * 6, Y - 2, -3, 0.75)
    T = 1.2; extra = {}
    for sd, nm in SIDES:
        for i in range(2): extra[f"arm{i}{nm}"] = {"rotation": K(T, lambda p, i=i, sd=sd: (5 * S_(p + i * 0.25), sd * 7 * S_(p + i * 0.25), 0))}
        extra[f"leg{nm}"] = {"rotation": K(T, lambda p, sd=sd: (10 * S_(p), sd * 12 * S_(p + 0.25), 0))}
    walk = swim(b, k, L, T, 9, extra); A = 1.2; att = {}
    for sd, nm in SIDES:
        for i in range(2): att[f"arm{i}{nm}"] = {"rotation": K(A, lambda p, sd=sd: (0, sd * (-26 * o(p, 0, .45) + 34 * o(p, .4, .8)), 0))}
    for i in range(3): att[f"sting{i}"] = {"rotation": K(A, lambda p: (26 * o(p, .45, .95), 0, 0))}
    return V_(b, k, walk, T, att, A)

# name: table, function, acting, moving, sky, yaw, pitch
JOBS = {"shrew": (SHREW, shrew, "snapping (drawn large)", "scurrying", AIR, 45, 22), "jaekelopterus": (JAEK, jaekelopterus, "grabbing", "swimming", SEA, 48, 30),
        "mixopterus": (MIXO, mixopterus, "catching + stinging", "swimming", SEA, 48, 30)}
def main():
    for job in sys.argv[1:] or list(JOBS):
        table, fn, acting, moving, sky, yaw, pitch = JOBS[job]
        sheet([fn(k, L) for k, L in table.items()], [L["title"] for L in table.values()], os.path.join(IMG, job + "_options.gif"), acting, moving, sky, yaw, pitch)
        for k in table: os.remove(os.path.join(H, "design", "arthropods", f"{job}_{k}.mobspec.json"))
if __name__ == "__main__": main()
