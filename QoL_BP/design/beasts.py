#!/usr/bin/env python3
"""Design round (2026-12-27): the five new beasts (T14 to T17), three versions each: 1 sensible, 2 strange, 3 frightening. PREVIEW ONLY, nothing here is in the pack.
Run from QoL_BP: python3 design/beasts.py [mosasaur elasmosaur hatzegopteryx sharovipteryx microraptor] -> images/<name>_options.gif
Front is -z, 16 px = 1 block. Rotations follow design/pose.py (+x pitches the front down)."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import ants as A
from arthropods import B, V, man, bounds, TOOTH, BLACK
IMG = os.path.join(os.path.dirname(H), "images")
S_ = A.S_; K = lambda T, fn: A.keys(T, fn, 32)
SIDES = ((-1, "R"), (1, "L"))
def lift(sd, a, yaw=0, pitch=0): return (pitch, sd * yaw, -sd * a)   # +a raises the tip of a part that sticks out on side sd; +yaw sweeps it forward
def box(b, cx, y, z, w, h, d, col, **kw): return b.c([cx - w / 2, y - h / 2, z], [w, h, d], col, **kw)

def chain(b, name, parent, specs, z, y, step, col, belly, extra=None, **kw):
    """a chain of segments going along +z (step 1) or -z (step -1). specs: (w, h, d[, rise]). Returns the last bone and where it ends"""
    par = parent
    for i, sp in enumerate(specs):
        w, h, d = sp[:3]; rise = sp[3] if len(sp) > 3 else 0
        zz = z if step > 0 else z - d
        cubes = [box(b, 0, y, zz - 0.5, w, h, d + 1, col, **kw), box(b, 0, y - h / 2, zz, max(1, w - 2), 2, d, belly)]
        if extra: cubes += extra(i, w, h, d, y, zz)
        b.bone(f"{name}{i}", par, [0, y, z], cubes); par = f"{name}{i}"; z += step * d; y += rise
    return par, z, y

def paddle(b, name, parent, sd, x, y, z, span, chord, col, edge, sweep=2.6, rest=(0, 0, 0)):
    """a tapering flipper made of plates stepping outwards and backwards"""
    cubes = []; n = 4; w = max(2, round(span / n))
    for i in range(n):
        c = max(2, round(chord * (1 - 0.18 * i))); zz = z - chord / 2 + i * sweep
        x0 = x + i * w if sd > 0 else x - (i + 1) * w
        cubes += [b.c([x0, y - 1 + i * 0.1, zz], [w, 2 if i < 2 else 1, c], col, grain=12), b.c([x0, y - 0.8, zz - 1], [w, 2 if i < 2 else 1, 1], edge)]
    b.bone(name, parent, [x, y, z], cubes, list(rest))

def eyes(b, x, y, z, s, col, glint=True):
    out = []
    for sd in (-1, 1):
        x0 = x if sd > 0 else -x - s
        out.append(b.c([x0, y, z], [s, s, s], col, grain=4))
        if glint: out.append(b.c([x0 + (s - 0.6 if sd > 0 else -0.4), y + s - 1.2, z - 0.4], [1, 1, 1], (245, 245, 245), grain=2))
    return out

def teeth(b, x, y, z0, n, gap, ln, down=True):
    return [b.c([sx, y - ln if down else y, z0 + i * gap], [1, ln, 1], TOOTH, grain=8) for i in range(n) for sx in (-x, x - 1)]

# ------------------------------------------------------------------------------------------------ MOSASAUR
MOSA = {
 "a": dict(title="1  The real animal: slate back, pale belly", body=(70, 92, 112), belly=(206, 206, 190), dark=(34, 48, 66), mark=(120, 140, 156), eye=(30, 24, 20), kind="real"),
 "b": dict(title="2  Ribbon leviathan: long, veiled, flowing", body=(30, 130, 128), belly=(222, 232, 214), dark=(16, 66, 84), mark=(244, 150, 190), eye=(250, 200, 60), kind="veil"),
 "c": dict(title="3  The Trench Maw: black, scarred, huge jaws", body=(30, 30, 38), belly=(96, 84, 88), dark=(12, 10, 16), mark=(170, 30, 30), eye=(230, 30, 24), kind="maw"),
}
def mosasaur(k, L):
    b = B("mosasaur_" + k, 1024, ord(k) * 131); body, belly, dark, mark = L["body"], L["belly"], L["dark"], L["mark"]; veil = L["kind"] == "veil"; maw = L["kind"] == "maw"
    Y = 40; J = 1.35 if maw else 1.0
    b.bone("root", None, [0, Y, 0])
    b.bone("body0", "root", [0, Y, 0], [box(b, 0, Y, -14, 24, 20, 28, body, band=7), box(b, 0, Y - 10, -13, 20, 3, 26, belly), box(b, 0, Y + 10, -10, 14, 3, 20, dark)])
    b.bone("neck", "body0", [0, Y, -14], [box(b, 0, Y, -25, 19, 16, 12, body), box(b, 0, Y - 8, -25, 15, 2, 12, belly)])
    w = round(16 * J); up = [box(b, 0, Y + 3, -40, w, 9, 16, body), box(b, 0, Y + 2, -54, w - 6, 6, 15, body), box(b, 0, Y + 2, -60, w - 9, 4, 7, body), box(b, 0, Y + 8, -38, w - 4, 3, 12, dark)]
    up += eyes(b, w / 2 - 2, Y + 4, -37, 4, L["eye"]) + teeth(b, (w - 6) / 2, Y - 1, -58, 7 if maw else 6, 3, 5 if maw else 3)
    if maw: up += [box(b, sx, Y + 9, -40 + i * 5, 2, 7 - i, 3, dark) for sx in (-7, 7) for i in range(3)] + [box(b, sx, Y + 5, -52, 1, 1, 12, mark) for sx in (-6, 4)]
    b.bone("head", "neck", [0, Y, -25], up)
    low = [box(b, 0, Y - 4, -40, w - 2, 4, 15, belly), box(b, 0, Y - 4, -55, w - 7, 3, 16, belly), box(b, 0, Y - 2, -52, w - 9, 1, 24, (130, 40, 48))]
    low += teeth(b, (w - 8) / 2, Y - 2.5, -54, 6, 3, 4 if maw else 2, down=False)
    b.bone("jaw", "head", [0, Y - 2, -27], low, [7 if maw else 3, 0, 0])
    if veil:   # two long whiskers and a crown of fins that trail in the water
        for sd, nm in SIDES:
            x = sd * 6; pts = [(x, Y - 1, -55), (x + sd * 12, Y - 8, -46), (x + sd * 17, Y - 12, -30), (x + sd * 18, Y - 8, -12)]; par = "head"
            for i in range(3): b.seg(f"whisk{i}{nm}", par, pts[i], pts[i + 1], 1, mark); par = f"whisk{i}{nm}"
            b.bone("crown" + nm, "head", [sd * 7, Y + 7, -30], [b.c([sd * 7 + (0 if sd > 0 else -1) + sd * i * 1.5, Y + 7 + i, -30 + i * 4], [1, 10 - i, 3], mark) for i in range(4)], [-20, 0, sd * 8])
    n = 13 if veil else 10
    def fins(i, w_, h, d, y, z):
        if veil: hh = round(10 + 5 * math.sin(i * 0.7)); return [box(b, 0, y + h / 2 + hh / 2 - 1, z, 1, hh, d, mark, grain=8), box(b, 0, y + h / 2 + hh - 1, z, 1, 2, d, L["eye"]), box(b, 0, y - h / 2 - hh / 4, z, 1, hh // 2, d, mark)]
        if maw: return [box(b, 0, y + h / 2 + 2, z + 2, 2, max(2, 7 - i // 2), 3, mark if i % 2 else dark)]
        return [box(b, 0, y + h / 2, z + 1, max(1, w_ - 8), 2, d - 2, dark)] if i < 6 else []
    specs = []
    for i in range(n):
        f = 1 - i / n * 0.82; specs.append((max(3, round(22 * f * (0.8 if veil else 1))), max(4, round(18 * f)), 11))
    end, z, y = chain(b, "tail", "body0", specs, 14, Y, 1, body, belly, fins, band=7)
    # the tail fin: a long lower lobe holding the spine and a smaller upper one, like a shark upside down
    size = 1.5 if veil else 1.0
    fan = [box(b, 0, y - 2 - i * 3 * size, z - 2 + i * 4 * size, 2, round((8 - i) * size), round(7 * size), dark if i < 3 else mark) for i in range(4)]
    fan += [box(b, 0, y + 2 + i * 4 * size, z - 4 + i * 3 * size, 1, round((7 - i) * size), round(6 * size), mark if veil or i > 2 else dark) for i in range(3 if not veil else 5)]
    b.bone("fluke", end, [0, y, z], fan)
    for sd, nm in SIDES:
        paddle(b, "flipF" + nm, "body0", sd, sd * 11, Y - 7, -8, 26 if not veil else 34, 11, body if not veil else mark, dark, 3.2, lift(sd, -18, -12))
        paddle(b, "flipB" + nm, "body0", sd, sd * 10, Y - 7, 11, 18 if not veil else 28, 8, body if not veil else mark, dark, 2.6, lift(sd, -22, -18))
    def swim(T, amp, lag):
        bones = {f"tail{i}": {"rotation": K(T, lambda p, i=i: ((amp * 0.5 * S_(p - i * lag + 0.25) if veil else 0), amp * (0.25 + i / n) * S_(p - i * lag), 0))} for i in range(n)}
        bones["fluke"] = {"rotation": K(T, lambda p: (0, amp * 2.0 * S_(p - n * lag), 0))}
        bones["body0"] = {"rotation": K(T, lambda p: (0, -amp * 0.5 * S_(p + 0.1), 0))}; bones["head"] = {"rotation": K(T, lambda p: (0, amp * 0.45 * S_(p + 0.2), 0))}
        for sd, nm in SIDES:
            bones["flipF" + nm] = {"rotation": K(T, lambda p, sd=sd: lift(sd, 12 * S_(p), 5 * S_(p + 0.25)))}
            bones["flipB" + nm] = {"rotation": K(T, lambda p, sd=sd: lift(sd, 10 * S_(p - 0.3), 4 * S_(p)))}
            if veil:
                for i in range(3): bones[f"whisk{i}{nm}"] = {"rotation": K(T, lambda p, i=i, sd=sd: (8 * S_(p - i * 0.2), sd * 10 * S_(p - i * 0.2 - 0.1), 0))}
        return bones
    o = lambda p: math.sin(math.pi * p) ** 2
    att = {"jaw": {"rotation": K(1.0, lambda p: ((58 if maw else 40) * o(p), 0, 0))}, "head": {"rotation": K(1.0, lambda p: (-22 * o(p), 0, 0))}, "root": {"position": K(1.0, lambda p: (0, 0, -14 * o(p)))}}
    T = 2.4 if veil else 1.8
    return V_(b, k, swim(T, 9 if veil else 8, 0.085), T, att, 1.0)

# ------------------------------------------------------------------------------------------------ ELASMOSAUR
ELAS = {
 "a": dict(title="1  The real animal: sea-green, stiff long neck", body=(84, 112, 92), belly=(202, 204, 172), dark=(44, 64, 54), mark=(150, 160, 110), eye=(24, 20, 16), kind="real"),
 "b": dict(title="2  Reef garden: a living island on its back", body=(58, 96, 150), belly=(210, 214, 222), dark=(30, 50, 92), mark=(242, 120, 96), eye=(240, 210, 90), kind="reef"),
 "c": dict(title="3  The Drowned: pale, needle teeth, ribs showing", body=(150, 156, 148), belly=(196, 188, 176), dark=(62, 58, 62), mark=(110, 30, 40), eye=(240, 240, 220), kind="dead"),
}
def elasmosaur(k, L):
    b = B("elasmosaur_" + k, 1024, ord(k) * 173); body, belly, dark, mark = L["body"], L["belly"], L["dark"], L["mark"]; kind = L["kind"]; Y = 34
    b.bone("root", None, [0, Y, 0])
    cubes = [box(b, 0, Y, -22, 34, 20, 44, body, band=9), box(b, 0, Y - 10, -20, 28, 4, 40, belly), box(b, 0, Y + 10, -16, 24, 4, 32, dark)]
    if kind == "reef":
        rnd = random.Random(7)
        for i in range(16):
            x, z, h = rnd.randint(-10, 9), rnd.randint(-15, 13), rnd.randint(4, 11)
            col = rnd.choice([mark, (240, 190, 70), (150, 90, 200), (90, 170, 80)])
            cubes += [box(b, x, Y + 12 + h / 2, z, 2, h, 2, col), box(b, x + rnd.choice((-2, 2)), Y + 12 + h - 2, z, 3, 2, 2, col)]
    if kind == "dead":
        cubes += [box(b, sx, Y - 1, z, 1, 16, 2, belly) for sx in (-17.2, 17.2) for z in range(-16, 18, 6)] + [box(b, 0, Y + 14, z, 2, 5, 3, dark) for z in range(-14, 16, 6)]
    b.bone("body0", "root", [0, Y, 0], cubes)
    n = 14
    def ridge(i, w, h, d, y, z):
        if kind == "dead": return [box(b, 0, y + h / 2 + 1, z + 1, 1, 3, 2, dark)]
        if kind == "reef" and i < 5: return [box(b, 0, y + h / 2 + 2, z + 2, 2, 4 - i // 2, 2, mark)]
        return []
    specs = [(max(5, round(15 - i * 0.8)), max(5, round(14 - i * 0.75)), 7, 1.9 if i < 9 else 0.4) for i in range(n)]
    end, z, y = chain(b, "neck", "body0", specs, -20, Y + 1, -1, body, belly, ridge, band=7)
    head = [box(b, 0, y + 1, z - 12, 9, 6, 13, body), box(b, 0, y, z - 19, 6, 4, 8, body), box(b, 0, y + 4, z - 9, 6, 2, 7, dark)] + eyes(b, 3, y + 1, z - 10, 3, L["eye"]) + teeth(b, 3.5, y - 2, z - 18, 6, 2.5, 4 if kind == "dead" else 3)
    b.bone("head", end, [0, y, z], head)
    b.bone("jaw", "head", [0, y - 2, z - 2], [box(b, 0, y - 3, z - 18, 6, 2, 17, belly)] + teeth(b, 2.5, y - 2, z - 17, 5, 3, 3 if kind == "dead" else 2, down=False), [6, 0, 0])
    tail = [(max(3, 18 - i * 3), max(3, 13 - i * 2), 9) for i in range(6)]
    tend, tz, ty = chain(b, "tail", "body0", tail, 22, Y, 1, body, belly)
    b.bone("fluke", tend, [0, ty, tz], [box(b, 0, ty, tz - 4, 1, 12, 9, dark), box(b, 0, ty, tz + 4, 1, 6, 6, mark)])
    for sd, nm in SIDES:   # four wings of nearly the same size: the plesiosaur
        paddle(b, "flipF" + nm, "body0", sd, sd * 16, Y - 6, -13, 40, 14, body, dark, 4.0, lift(sd, -8, -8))
        paddle(b, "flipB" + nm, "body0", sd, sd * 15, Y - 6, 15, 36, 13, body, dark, 3.6, lift(sd, -8, -14))
    T = 2.2
    bones = {}
    for sd, nm in SIDES:
        # underwater flight: up and down, the blade twisting a quarter turn ahead of the stroke, hind pair a quarter cycle behind (Muscutt 2017)
        for tag, lag, amp in (("flipF", 0.0, 36), ("flipB", 0.25, 32)):
            bones[tag + nm] = {"rotation": K(T, lambda p, sd=sd, lag=lag, amp=amp: lift(sd, amp * S_(p - lag), 6 * S_(p - lag), 24 * S_(p - lag + 0.25)))}
    bones["body0"] = {"position": K(T, lambda p: (0, 2.2 * S_(2 * p + 0.3), 0)), "rotation": K(T, lambda p: (2.5 * S_(2 * p), 0, 0))}
    for i in range(n): bones[f"neck{i}"] = {"rotation": K(T, lambda p, i=i: (0.8 * S_(2 * p - i * 0.05), 1.3 * S_(p - i * 0.04), 0))}
    for i in range(6): bones[f"tail{i}"] = {"rotation": K(T, lambda p, i=i: (2.5 * S_(2 * p - i * 0.1), 0, 0))}
    # the strike: the neck sweeps to one side and the head snaps (a stiff neck moves as a whole, it does not coil like a swan)
    o = lambda p: math.sin(math.pi * p) ** 2
    att = {f"neck{i}": {"rotation": K(1.1, lambda p: (3.5 * o(p), 7 * o(p), 0))} for i in range(n)}
    att["jaw"] = {"rotation": K(1.1, lambda p: (45 * o(min(1, p * 1.3)), 0, 0))}
    return V_(b, k, bones, T, att, 1.1)

# ------------------------------------------------------------------------------------------------ HATZEGOPTERYX
HATZ = {
 "a": dict(title="1  The real animal: sandy fur, red crest", body=(182, 154, 112), belly=(222, 206, 170), dark=(92, 68, 48), wing=(146, 112, 84), beak=(216, 170, 96), crest=(190, 70, 44), eye=(30, 20, 14), kind="real"),
 "b": dict(title="2  Sky caravan: huge painted sail, two chests", body=(232, 226, 214), belly=(248, 244, 232), dark=(34, 46, 96), wing=(52, 90, 170), beak=(242, 176, 40), crest=(226, 66, 120), eye=(20, 20, 30), kind="caravan"),
 "c": dict(title="3  Bone stork: bald red head, hooked beak", body=(46, 38, 40), belly=(86, 70, 66), dark=(16, 12, 14), wing=(64, 30, 32), beak=(216, 208, 184), crest=(150, 24, 24), eye=(250, 190, 20), kind="reaper"),
}
def hatzegopteryx(k, L):
    b = B("hatz_" + k, 1024, ord(k) * 211); body, belly, dark, wing, beak, crest = (L[x] for x in ("body", "belly", "dark", "wing", "beak", "crest")); kind = L["kind"]; Y = 42
    b.bone("root", None, [0, 0, 0])
    b.bone("body0", "root", [0, Y, 0], [box(b, 0, Y, -13, 20, 17, 26, body), box(b, 0, Y - 9, -10, 16, 3, 20, belly), box(b, 0, Y + 8, -8, 14, 3, 16, dark), box(b, 0, Y - 1, 13, 10, 9, 8, body)])
    cargo = []
    for sd in (-1, 1):
        x = sd * 14
        cargo += [box(b, x, Y + 2, -4, 9, 10, 14, (150, 100, 44), grain=8), box(b, x, Y + 7.5, -4.2, 10, 2, 15, (104, 66, 30)), box(b, x + sd * 4.8, Y + 4, 1, 1, 4, 3, (200, 200, 206))]
    if kind == "caravan": cargo += [box(b, 0, Y + 11, -5, 12, 3, 12, crest), box(b, 0, Y + 13, -5, 8, 1, 10, beak)]
    b.bone("cargo", "body0", [0, Y, 0], cargo)
    specs = [(11 - i, 12 - i, 9, 4.6) for i in range(3)]
    end, z, y = chain(b, "neck", "body0", specs, -12, Y + 5, -1, body, belly)
    head = [box(b, 0, y, z - 14, 14, 13, 16, body), box(b, 0, y + 1, z - 34, 10, 8, 21, beak), box(b, 0, y, z - 50, 6, 5, 17, beak), box(b, 0, y - 1, z - 56, 3, 3, 7, dark)] + eyes(b, 6, y + 1, z - 12, 3, L["eye"])
    if kind == "real": head += [box(b, 0, y + 9 + i, z - 26 + i * 6, 2, 6 + i, 7, crest) for i in range(3)]
    if kind == "caravan": head += [box(b, 0, y + 10 + h / 2, z - 36 + i * 5, 2, h, 6, (crest, beak, wing, (64, 180, 160), crest, beak, wing)[i]) for i, h in enumerate((5, 9, 14, 20, 23, 17, 9))]
    if kind == "reaper":
        head += [box(b, 0, y + 7.5, z - 12, 12, 2, 12, crest), box(b, 0, y - 4, z - 58, 4, 9, 4, beak)] + [box(b, sx, y + 9, z - 3 + i * 3, 1, 9 - i * 2, 2, dark) for sx in (-4, 0, 4) for i in range(3)]
        head += [box(b, 0, y - 1, z - 46 + i * 5, 7, 1, 2, dark) for i in range(5)]
    b.bone("head", end, [0, y, z], head, [14, 0, 0])
    b.bone("jaw", "head", [0, y - 5, z - 8], [box(b, 0, y - 7, z - 33, 8, 4, 25, beak), box(b, 0, y - 6.5, z - 50, 4, 3, 18, beak), box(b, 0, y - 10, z - 22, 6, 3, 14, crest)])
    # wing-arms: it walks on its knuckles with the long finger folded back up beside the body
    for sd, nm in SIDES:
        sh = (sd * 10, Y + 3, -9); el = (sd * 18, Y - 17, -3); wr = (sd * 19, 5, -15); tip = (sd * 17, Y + 14, 20); tip2 = (sd * 15, Y + 6, 34)
        b.bone("arm" + nm, "body0", list(sh)); b.seg("upper" + nm, "arm" + nm, sh, el, 6, body); b.seg("lower" + nm, "arm" + nm, el, wr, 4, body)
        b.seg("hand" + nm, "arm" + nm, wr, (sd * 20, 1, -20), 3, dark)
        b.seg("finger" + nm, "arm" + nm, wr, tip, 3, dark); b.seg("finger2" + nm, "arm" + nm, tip, tip2, 2, dark)
        fold = [box(b, sd * 17, Y - 14 + i * 6, -8 + i * 6, 1, 14 - i, 9, wing, grain=10) for i in range(5)]
        b.bone("fold" + nm, "arm" + nm, [sd * 17, Y, 0], fold)
        hip = (sd * 7, Y - 6, 11); kn = (sd * 9, 20, 5); ft = (sd * 9, 2, 14)
        b.bone("leg" + nm, "body0", list(hip)); b.seg("thigh" + nm, "leg" + nm, hip, kn, 5, body); b.seg("shin" + nm, "leg" + nm, kn, ft, 3, dark)
        b.bone("foot" + nm, "leg" + nm, list(ft), [box(b, sd * 9, 1, 9, 5, 2, 9, dark)])
        # the open wing, hidden inside the body until it leaves the ground
        cub = []; span = [(0, 17, 30), (17, 34, 26), (34, 51, 20), (51, 66, 13), (66, 78, 7)]
        for i, (x0, x1, ch) in enumerate(span):
            xa = sd * 10 + (x0 if sd > 0 else -x1); zz = -10 + i * 2.2
            cub += [b.c([xa, Y + 2, zz], [x1 - x0, 2, 3], dark), b.c([xa, Y + 2.5, zz + 3], [x1 - x0, 1, ch], wing, grain=10)]
            if kind == "caravan" and i in (1, 2): cub += [b.c([xa + 5, Y + 2.8, zz + 8], [7, 1, 8], crest), b.c([xa + 7, Y + 3, zz + 10], [3, 1, 3], beak)]
            if kind == "reaper" and i > 0: cub += [b.c([xa + 3, Y + 2.8, zz + ch - 2], [2, 1, 9], dark), b.c([xa + 10, Y + 2.8, zz + ch - 3], [2, 1, 7], dark)]
        b.bone("open" + nm, "root", [sd * 10, Y + 3, -6], cub)
    hide = lambda nm: {"scale": 0}
    walk = {"neck0": {"rotation": K(1.4, lambda p: (3 * S_(2 * p), 4 * S_(p), 0))}, "head": {"rotation": K(1.4, lambda p: (-3 * S_(2 * p), 8 * S_(p + 0.1), 0))}, "body0": {"position": K(1.4, lambda p: (0, 1.2 * abs(S_(p)), 0))}}
    for sd, nm in SIDES:
        ph = 0 if sd > 0 else 0.5
        walk["arm" + nm] = {"rotation": K(1.4, lambda p, ph=ph: (16 * S_(p + ph), 0, 0))}
        walk["leg" + nm] = {"rotation": K(1.4, lambda p, ph=ph: (-18 * S_(p + ph), 0, 0))}
    return b, walk

def launch(k, L):
    """the quad launch: crouch, vault over the wing-arms with legs trailing, open the wings at the top, two great beats"""
    b, walk = hatzegopteryx(k, L); T = 3.2
    def curve(p, pts):
        for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
            if t0 <= p <= t1: return v0 + (v1 - v0) * (p - t0) / (t1 - t0 or 1)
        return pts[-1][1]
    C = lambda pts, f: A.keys(T, lambda p: f(curve(p, pts)), 64)
    att = {"root": {"position": C([(0, 0), (.14, -9), (.2, -9), (.34, 16), (.5, 24), (.62, 32), (.76, 30), (.9, 40), (1, 40)], lambda v: (0, v, 0))},
           "body0": {"rotation": C([(0, 0), (.14, 14), (.2, 14), (.32, -24), (.55, -6), (1, 0)], lambda v: (v, 0, 0))},
           "neck0": {"rotation": C([(0, 0), (.14, -12), (.34, 26), (1, 30)], lambda v: (v, 0, 0))}}
    for sd, nm in SIDES:
        att["arm" + nm] = {"rotation": C([(0, 0), (.14, -30), (.2, -30), (.3, 34), (.4, 20), (.5, 0), (1, 0)], lambda v: (v, 0, 0)), "scale": A.keys(T, lambda p: (1, 1, 1) if p < 0.4 else (0.01, 0.01, 0.01), 64)}
        att["leg" + nm] = {"rotation": C([(0, 0), (.14, -20), (.2, -20), (.36, 55), (.6, 75), (1, 75)], lambda v: (v, 0, 0))}
        att["open" + nm] = {"scale": A.keys(T, lambda p: (1, 1, 1) if p >= 0.4 else (0.01, 0.01, 0.01), 64),
                            "rotation": C([(0, 70), (.4, 70), (.5, 48), (.62, -30), (.76, 44), (.9, -28), (1, 20)], lambda v, sd=sd: lift(sd, v))}
    return b, walk, att, T
def hatz_model(k, L):
    b, walk, att, T = launch(k, L)
    for sd, nm in SIDES: walk["open" + nm] = {"scale": {"0.0": [0.01, 0.01, 0.01]}}
    return V_(b, k, walk, 1.4, att, T, alone=True)

# ------------------------------------------------------------------------------------------------ SHAROVIPTERYX (the sail is on the HIND legs)
SHAR = {
 "a": dict(title="1  The real animal: bark green", body=(104, 122, 70), belly=(194, 184, 130), dark=(60, 66, 38), memb=(170, 140, 90), mark=(120, 90, 50), eye=(24, 18, 10), kind="real"),
 "b": dict(title="2  Stained glass: every one a kite", body=(36, 150, 160), belly=(232, 230, 180), dark=(20, 60, 100), memb=(244, 130, 50), mark=(250, 210, 60), eye=(20, 10, 30), kind="glass"),
 "c": dict(title="3  Corpse kite: black, skull-faced", body=(34, 30, 34), belly=(90, 80, 80), dark=(12, 10, 12), memb=(120, 26, 30), mark=(226, 218, 196), eye=(240, 40, 20), kind="skull"),
}
def sharovipteryx(k, L):
    b = B("shar_" + k, 512, ord(k) * 251); body, belly, dark, memb, mark = (L[x] for x in ("body", "belly", "dark", "memb", "mark")); Y = 6
    b.bone("root", None, [0, Y, 0])
    cubes = [box(b, 0, Y, -5, 5, 4, 11, body, band=4), box(b, 0, Y - 2, -4, 4, 1, 9, belly)]
    b.bone("body0", "root", [0, Y, 0], cubes)
    head = [box(b, 0, Y + 1, -11, 5, 4, 6, mark if L["kind"] == "skull" else body), box(b, 0, Y, -14, 3, 2, 4, mark if L["kind"] == "skull" else dark)] + eyes(b, 2, Y + 1, -10, 2, L["eye"])
    if L["kind"] in ("glass", "pride"): head += [box(b, 0, Y + 4 + i, -10 + i * 2, 1, 3, 2, mark) for i in range(3)]
    if L["kind"] == "skull": head += teeth(b, 2, Y - 0.5, -13, 3, 1.5, 2)
    b.bone("head", "body0", [0, Y + 1, -5], head)
    end, z, y = chain(b, "tail", "body0", [(3, 3, 6), (2, 2, 7), (2, 2, 7), (1, 1, 8), (1, 1, 8)], 6, Y, 1, body, belly)
    for sd, nm in SIDES:
        # small arms with a little flap, long hind legs carrying the big triangle
        sh = (sd * 2, Y, -3)
        b.bone("arm" + nm, "body0", list(sh))
        b.seg("upper" + nm, "arm" + nm, sh, (sd * 7, Y, -5), 1, dark)
        b.bone("flap" + nm, "arm" + nm, list(sh), [box(b, sd * (3 + i * 1.5), Y - 0.5, -4 + i * 0.3, 2, 1, 4 - i, memb) for i in range(3)])
        hip = (sd * 2, Y, 4)
        b.bone("leg" + nm, "body0", list(hip))
        kn = (sd * 13, Y, 3); ft = (sd * 20, Y, 17)
        b.seg("thigh" + nm, "leg" + nm, hip, kn, 2, body); b.seg("shin" + nm, "leg" + nm, kn, ft, 1, dark)
        sail = []
        for i in range(17):
            x0 = sd * (2 + i) - (0 if sd > 0 else 1)
            front = 4 - i * 0.2 if i <= 11 else 1.8 + (i - 11) * 2.4; back = 14 + i * 0.25
            col = memb
            if L["kind"] == "glass": col = (memb, mark, (210, 60, 130), (90, 90, 210))[(i // 3) % 4]
            if L["kind"] == "pride": col = ((228, 3, 3), (255, 140, 0), (255, 237, 0), (0, 128, 38), (0, 77, 255), (117, 7, 135))[min(5, i * 6 // 17)]
            d = max(1, round(back - front))
            if L["kind"] == "skull" and i % 4 == 3: d = max(1, d - 5)
            sail += [b.c([x0, Y - 0.6 + (i % 2) * 0.05, front], [1, 1, d], col, grain=10), b.c([x0, Y - 0.4, front + d - 1], [1, 1, 1], dark)]
        b.bone("sail" + nm, "leg" + nm, list(hip), sail)
    T = 1.6; glide = {}
    for sd, nm in SIDES:
        glide["leg" + nm] = {"rotation": K(T, lambda p, sd=sd: lift(sd, 4 * S_(p), 2 * S_(p + 0.25)))}
        glide["arm" + nm] = {"rotation": K(T, lambda p, sd=sd: lift(sd, 3 * S_(p + 0.3)))}
    for i in range(5): glide[f"tail{i}"] = {"rotation": K(T, lambda p, i=i: (3 * S_(p - i * 0.12), 4 * S_(p - i * 0.12), 0))}
    glide["root"] = {"position": K(T, lambda p: (0, 14 + 1.5 * S_(p), 0))}
    return V_(b, k, glide, T, perch(), 3.0, alone=True, climb=True)

def perch():
    """clings flat and upright against a block, sails folded, looks about, then turns its head to the next one"""
    T = 3.0; att = {"root": {"rotation": {"0.0": [-90, 0, 0]}, "position": {"0.0": [0, 14, 0]}}, "head": {"rotation": K(T, lambda p: (18, 45 * S_(p), 0))}}
    for sd, nm in SIDES:
        att["leg" + nm] = {"rotation": {"0.0": list(lift(sd, 0, -38))}}
        att["sail" + nm] = {"scale": {"0.0": [0.45, 1, 1]}}
    return att

# his pick is 1; the stained glass one comes back in rainbow colours as a rare variant (2026-12-27)
SHAR_RARE = {"a": dict(SHAR["a"], title="The common one (your pick)"), "p": dict(SHAR["b"], title="Rare: rainbow stained glass", kind="pride")}

# ------------------------------------------------------------------------------------------------ MICRORAPTOR (four wings)
MICRO = {
 "a": dict(title="1  The real animal: glossy blue-black", body=(34, 38, 58), belly=(52, 58, 82), dark=(14, 14, 24), feath=(40, 56, 100), tip=(96, 130, 180), beak=(70, 64, 60), eye=(220, 150, 30), kind="real"),
 "b": dict(title="2  Parrot raptor: red, gold and blue", body=(206, 46, 36), belly=(244, 190, 50), dark=(110, 20, 24), feath=(36, 150, 80), tip=(36, 90, 210), beak=(236, 214, 150), eye=(20, 14, 10), kind="parrot"),
 "c": dict(title="3  Grave sickle: bone mask, huge claws", body=(58, 50, 48), belly=(110, 98, 90), dark=(20, 16, 16), feath=(34, 28, 30), tip=(150, 24, 26), beak=(228, 220, 198), eye=(250, 40, 20), kind="grave"),
}
def microraptor(k, L):
    b = B("micro_" + k, 512, ord(k) * 307); body, belly, dark, feath, tip, beak = (L[x] for x in ("body", "belly", "dark", "feath", "tip", "beak")); kind = L["kind"]; Y = 12
    b.bone("root", None, [0, Y, 0])
    b.bone("body0", "root", [0, Y, 0], [box(b, 0, Y, -5, 6, 6, 11, body), box(b, 0, Y - 3, -4, 4, 1, 9, belly)])
    b.bone("neck", "body0", [0, Y + 1, -4], [box(b, 0, Y + 3, -8, 3, 6, 4, body)])
    head = [box(b, 0, Y + 7, -12, 5, 5, 7, body), box(b, 0, Y + 6, -16, 3, 3, 5, beak)] + eyes(b, 2, Y + 7, -11, 2, L["eye"])
    if kind == "parrot": head += [box(b, 0, Y + 10 + i, -9 + i * 2, 1, 4, 2, (beak, tip, belly)[i]) for i in range(3)]
    if kind == "grave": head += [box(b, 0, Y + 9, -13, 6, 2, 6, beak)] + teeth(b, 1.8, Y + 5, -16, 3, 1.5, 2) + [box(b, sx, Y + 11, -8, 1, 4, 3, dark) for sx in (-2, 2)]
    b.bone("head", "neck", [0, Y + 5, -7], head)
    end, z, y = chain(b, "tail", "body0", [(3, 3, 7), (2, 2, 8), (1, 1, 9)], 6, Y, 1, body, belly)
    b.bone("fan", end, [0, y, z], [box(b, 0, y, z - 6 + i * 4, 9 - i * 2 if i else 6, 1, 5, feath if i < 2 else tip) for i in range(3)])
    def wing(name, parent, sd, x, y, z, ln, chord):
        cub = []
        for i in range(ln // 2):
            x0 = x + sd * i * 2 - (2 if sd < 0 else 0); c = max(3, round(chord * math.sin(math.pi * (0.25 + 0.6 * i / (ln / 2)))))
            cub += [b.c([x0, y - 0.5 + (i % 2) * 0.1, z - 1 + i * 0.5], [2, 1, 2], body), b.c([x0, y - 0.4 + (i % 2) * 0.1, z + 1 + i * 0.5], [2, 1, c], feath, grain=8), b.c([x0, y - 0.3, z + 1 + c + i * 0.5], [1, 1, 3], tip)]
        b.bone(name, parent, [x, y, z], cub)
    for sd, nm in SIDES:
        wing("wing" + nm, "body0", sd, sd * 3, Y + 1, -3, 22, 10)
        hip = (sd * 3, Y - 2, 3); b.bone("leg" + nm, "body0", list(hip))
        wing("hind" + nm, "leg" + nm, sd, sd * 3, Y - 4, 4, 14, 8)
        b.seg("thigh" + nm, "leg" + nm, hip, (sd * 5, Y - 5, 1), 2, body); b.seg("shin" + nm, "leg" + nm, (sd * 5, Y - 5, 1), (sd * 4, 1, 4), 1, dark)
        claw = 4 if kind == "grave" else 2
        b.bone("foot" + nm, "leg" + nm, [sd * 4, 1, 4], [box(b, sd * 4, 0.5, 1, 2, 1, 4, dark), box(b, sd * 3, 1 + claw / 2, 1, 1, claw, 1, TOOTH), box(b, sd * 3, 1 + claw, -1, 1, 1, 2, TOOTH)])
    T = 1.6; glide = {"root": {"position": K(T, lambda p: (0, 12 + 1.5 * S_(p), 0))}}
    for sd, nm in SIDES:
        glide["wing" + nm] = {"rotation": K(T, lambda p, sd=sd: lift(sd, 5 + 4 * S_(p), 2 * S_(p + 0.25)))}
        glide["hind" + nm] = {"rotation": K(T, lambda p, sd=sd: lift(sd, -10 + 4 * S_(p - 0.2)))}
        glide["leg" + nm] = {"rotation": {"0.0": [22, 0, 0]}}
    for i in range(3): glide[f"tail{i}"] = {"rotation": K(T, lambda p, i=i: (3 * S_(p - i * 0.15), 3 * S_(p - i * 0.15), 0))}
    P = 3.0; att = {"root": {"rotation": {"0.0": [-72, 0, 0]}, "position": {"0.0": [0, 8, 0]}}, "head": {"rotation": K(P, lambda p: (52, 40 * S_(p), 0))}, "neck": {"rotation": {"0.0": [18, 0, 0]}}}
    for sd, nm in SIDES:
        att["wing" + nm] = {"rotation": {"0.0": list(lift(sd, -6, -82))}, "scale": {"0.0": [0.75, 1, 1]}}
        att["hind" + nm] = {"rotation": {"0.0": list(lift(sd, 0, -70))}, "scale": {"0.0": [0.6, 1, 1]}}
        att["leg" + nm] = {"rotation": {"0.0": [30, 0, 0]}}
    return V_(b, k, glide, T, att, P, alone=True, climb=True)

# ------------------------------------------------------------------------------------------------ preview
class W(V):
    """V plus a per-bone "scale" track (only used by these previews, e.g. to show the Hatzegopteryx wing opening)"""
    def pose(self, names, t, yaw, pitch, only=None):
        M = {}
        def mat(name):
            if name not in M:
                b = self.bones[name]; rot = np.array(b.get("rotation", [0, 0, 0]), float); pos = np.zeros(3); sc = np.ones(3)
                for n in names:
                    a = self.anims[n]; tr = a["bones"].get(name, {}); rot = rot + at_(tr.get("rotation"), t, a["animation_length"]); pos = pos + at_(tr.get("position"), t, a["animation_length"])
                    if "scale" in tr: sc = sc * at_(tr["scale"], t, a["animation_length"])
                R = Rm(*rot) @ np.diag(sc); pv = np.array(b["pivot"], float); T = pv - R @ pv + pos
                if "parent" in b: PR, PT = mat(b["parent"]); R, T = PR @ R, PR @ T + PT
                M[name] = (R, T)
            return M[name]
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); Vm = Rm(pitch, 0, 0) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); out = []
        for name, pts, n, col in self.quads:
            R, T = mat(name); nn = Vm @ R @ n
            if nn[2] >= 0 or abs(np.linalg.det(R)) < 0.01: continue
            nn = nn / (np.linalg.norm(nn) or 1)
            p = (Vm @ (R @ pts.T + T[:, None])).T
            light = 0.62 + 0.55 * max(0, float(nn @ np.array([0.35, 0.65, -0.67])))
            out.append((p[:, 2].mean(), p[:, :2], tuple(min(255, int(v * light)) for v in col)))
        return out, Vm
from kangaroo_preview import Rm, at as at_

def V_(b, k, move, T, act, T2, alone=False, climb=False):
    """alone: the second animation replaces the first instead of adding to it"""
    pre = "animation.qol_" + b.m.name + "."
    b.done({pre + "walk": {"loop": True, "animation_length": T, "bones": move}, pre + "attack": {"loop": True, "animation_length": T2, "bones": act}}, b.m.name)
    m = W(os.path.join(H, "design", "arthropods", b.m.name + ".mobspec.json")); m.alone, m.T, m.T2, m.climb = alone, T, T2, climb
    return m

def sheet(models, table, out, acting, moving, sky, yaw, pitch, side=(90, 8)):
    """one row per version: three-quarter view on the left, side view on the right, a player for scale"""
    CW, CH = (560, 340) if not models[0].climb else (420, 340)
    font = ImageFont.load_default(size=20); frames = []
    N1, N2 = 30, 36; dt = 0.08
    plan = [(False, i) for i in range(N1)] + [(True, i) for i in range(N2)]
    def polys(m, acted, i, y, p):
        names = (["attack"] if m.alone else ["walk", "attack"]) if acted else ["walk"]
        t = (i / N2 * m.T2) if acted else (i / N1 * m.T)
        got, Vm = m.pose(names, t, y, p)
        fig = man(Vm, 0, 0); lo, hi = bounds(got); flo, fhi = bounds(fig)
        return got, fig, Vm
    fits = {}
    for phase in (False, True):
     fits[phase] = []
     for m in models:
        row = []
        for y, p in ((yaw, pitch), side):
            lo = np.array((1e9, 1e9)); hi = -lo; mlo = np.array((1e9, 1e9)); mhi = -mlo
            for acted, i in [q for q in plan if q[0] == phase][::2]:
                got, fig, _ = polys(m, acted, i, y, p)
                a, c = bounds(got); lo = np.minimum(lo, a); hi = np.maximum(hi, c)
            a, c = bounds(fig); w = c[0] - a[0]
            S = min((CW - 40 - (w + 6) * 1.0) / (hi[0] - lo[0] + w), (CH - 60) / (hi[1] - min(lo[1], 0)))
            row.append((S, lo, hi, a, c))
        fits[phase].append(row)
    for acted, i in plan:
        im = Image.new("RGB", (CW * 2, (CH + 34) * len(models)), (24, 20, 24)); d = ImageDraw.Draw(im)
        for r, m in enumerate(models):
            oy = r * (CH + 34); d.text((10, oy + 6), table[r], fill=(240, 240, 240), font=font)
            for c, (y, p) in enumerate(((yaw, pitch), side)):
                got, fig, Vm = polys(m, acted, i, y, p); S, lo, hi, a, e = fits[acted][r][c]
                cell = Image.new("RGB", (CW, CH), sky); dc = ImageDraw.Draw(cell); floor = min(lo[1], 0)
                sea = sky[2] > 100 and sky[0] < 80
                if not sea: dc.rectangle([0, CH - 20 + floor * S, CW, CH], fill=(132, 150, 92))
                X = lambda x: 20 + (hi[0] - x) * S
                Yy = lambda yy: CH - 20 - (yy - floor) * S
                shift = (a[0] - lo[0]) - (e[0] - a[0]) - 4   # the player stands clear of the animal, on the right
                if m.climb and acted:   # the block it clings to
                    dc.rectangle([CW * 0.30, 30, CW * 0.52, CH - 20 + floor * S], fill=(116, 86, 58))
                for _, q, col in sorted(got, key=lambda z: -z[0]): dc.polygon([(X(x), Yy(v)) for x, v in q], fill=col, outline=col)
                for _, q, col in sorted(fig, key=lambda z: -z[0]): dc.polygon([(CW - 20 - (e[0] - x) * S if False else CW - 16 - (x - a[0]) * S, Yy(v)) for x, v in q], fill=col, outline=col)
                dc.text((8, 6), acting if acted else moving, fill=(245, 245, 245) if sea else (30, 20, 20), font=font)
                im.paste(cell, (c * CW, oy + 34))
        frames.append(im)
    still = frames[N1 + N2 // 2]; still.save(out.replace(".gif", "_still.png"))
    strip = Image.new("RGB", (still.width, still.height * 2)); strip.paste(frames[5], (0, 0)); strip.paste(still, (0, still.height))
    pal = strip.quantize(colors=240)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(out, save_all=True, append_images=q[1:], duration=80, loop=0); print("made", out)

SEA, AIR = (36, 92, 140), (152, 188, 212)
JOBS = {
 "mosasaur": (MOSA, mosasaur, "lunge and bite", "swimming", SEA, 48, 16),
 "elasmosaur": (ELAS, elasmosaur, "neck strike", "swimming", SEA, 48, 16),
 "hatzegopteryx": (HATZ, hatz_model, "launch", "walking", AIR, 50, 12),
 "sharovipteryx": (SHAR, sharovipteryx, "perched", "gliding", AIR, 40, 42),
 "sharovipteryx_rare": (SHAR_RARE, sharovipteryx, "perched", "gliding", AIR, 40, 42),
 "microraptor": (MICRO, microraptor, "perched", "gliding", AIR, 40, 36),
}
def main():
    for job in sys.argv[1:] or list(JOBS):
        table, fn, acting, moving, sky, yaw, pitch = JOBS[job]
        sheet([fn(k, L) for k, L in table.items()], [L["title"] for L in table.values()], os.path.join(IMG, job + "_options.gif"), acting, moving, sky, yaw, pitch)
if __name__ == "__main__": main()
