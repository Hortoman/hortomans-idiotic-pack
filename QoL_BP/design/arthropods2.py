#!/usr/bin/env python3
"""Design round 2 (2026-12-26): giant black scorpion and giant mantis (female + male). Preview only, nothing here is in the pack.
Run from QoL_BP: python3 design/arthropods2.py -> images/scorpion_options.gif, images/mantis_options.gif, design/arthropods/*.mobspec.json"""
import math, os, random, sys
import numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import ants as A
from arthropods import B, V, sheet, TOOTH, BLACK

# ------------------------------------------------------------------------------------------------ SCORPION
SCORP = {
 "a": dict(title="A  Emperor: blue-black, huge crushing hands", body=(34, 36, 48), plate=(52, 58, 80), joint=(96, 44, 36), leg=(40, 40, 52), edge=(130, 140, 168), sting=(190, 70, 30), hand=1.3, tail=1.0, spikes=False, long=1.0),
 "b": dict(title="B  Fat-tail: coal black, monster tail", body=(30, 26, 26), plate=(48, 40, 38), joint=(150, 100, 40), leg=(46, 36, 32), edge=(140, 112, 88), sting=(228, 150, 30), hand=1.0, tail=1.45, spikes=False, long=1.0),
 "c": dict(title="C  Obsidian: spiked armour, long serrated shears", body=(28, 20, 40), plate=(48, 32, 68), joint=(130, 24, 40), leg=(36, 26, 50), edge=(150, 110, 200), sting=(210, 30, 50), hand=1.1, tail=1.15, spikes=True, long=1.45),
}
# 2.28.0: he picked C; three colours of the same body (identical geometry, so the mob needs one model and three textures)
SCORP_C = {
 "obsidian": dict(SCORP["c"], title="Obsidian: purple and crimson"),
 "blood": dict(SCORP["c"], title="Blood: black and red", body=(32, 18, 18), plate=(70, 24, 22), joint=(178, 36, 22), leg=(44, 24, 22), edge=(236, 90, 50), sting=(255, 150, 20)),
 "bone": dict(SCORP["c"], title="Bone: pale ash and black", body=(170, 156, 130), plate=(206, 192, 160), joint=(58, 44, 40), leg=(150, 134, 108), edge=(244, 236, 208), sting=(40, 30, 34)),
}
def scorpion(k, L, seed=ord("c") * 307):
    b = B("scorpion_" + k, 512, seed); G, T_, lg = L["hand"], L["tail"], L["long"]; body, plate, joint, edge = L["body"], L["plate"], L["joint"], L["edge"]
    def rr(v): return max(1, round(v))
    y = 11
    core = [b.c([-9, y - 3, -14], [18, 9, 16], body), b.c([-11, y - 1, -12], [22, 5, 13], body), b.c([-8, y + 6, -13], [16, 2, 14], plate), b.c([-0.5, y + 8, -11], [1, 1, 11], edge)]
    for i, (w, d) in enumerate(((20, 6), (22, 6), (21, 6), (18, 6), (14, 5))):
        z = 2 + i * 5.5; core += [b.c([-w / 2, y - 2, z], [w, 8, d], body), b.c([-w / 2 + 1.5, y + 6, z + 0.5], [w - 3, 2, d - 1], plate), b.c([-w / 2 + 2, y + 8, z + d - 2], [w - 4, 1, 1], edge)]
        if L["spikes"]: core += [b.c([sx, y + 7, z + 2], [2, 4, 2], edge) for sx in (-6, 4)]
    b.bone("body0", None, [0, y, 0], core)
    head = [b.c([-9, y - 2, -20], [18, 8, 7], plate), b.c([-7, y + 6, -19], [14, 2, 6], body)]
    for sx in (-3, 1): head.append(b.c([sx, y + 8, -18], [2, 2, 2], (190, 24, 20), grain=4))
    for sx in (-8.5, -6.5, 4.5, 6.5): head.append(b.c([sx, y + 5, -20.6], [2, 2, 1], (190, 24, 20), grain=4))
    b.bone("head", "body0", [0, y + 2, -13], head)
    for sd, nm in ((-1, "R"), (1, "L")):   # mouth pincers (chelicerae)
        x = sd * 3; b.bone("jaw" + nm, "head", [x, y, -20], [b.c([x - 2, y - 2, -25], [4, 4, 6], joint), b.c([x - 1.5, y - 2, -28], [1, 3, 3], BLACK), b.c([x + 0.5, y - 2, -28], [1, 3, 3], BLACK), b.c([x - 0.5, y - 3, -26], [1, 1, 3], TOOTH)])
    # ---- the pincers: two arm segments, a swollen hand, a fixed finger and a moving finger with teeth
    for sd, nm in ((-1, "R"), (1, "L")):
        a = (sd * 9, y + 1, -15); e = (sd * 25, y + 8, -18); wr = (sd * 23, y + 2, -32)
        b.bone("claw" + nm, "body0", a)
        b.seg("claw_a" + nm, "claw" + nm, a, e, 6, body, joint); b.seg("claw_b" + nm, "claw" + nm, e, wr, 7, plate, joint)
        hw, hh, hd = rr(12 * G), rr(9 * G), rr(14 * G * (0.85 if lg > 1.2 else 1)); x, hy, z = wr; z0 = z - hd
        hand = [b.c([x - hw / 2, hy - hh / 2, z0], [hw, hh, hd], plate), b.c([x - hw / 2 - 1.5, hy - hh / 2 + 1.5, z0 + 2], [hw + 3, hh - 3, hd - 4], plate),
                b.c([x - hw / 2 + 1.5, hy + hh / 2, z0 + 1], [hw - 3, 2, hd - 3], body), b.c([x - 0.5, hy + hh / 2 + 2, z0 + 2], [1, 1, hd - 5], edge),
                b.c([x - hw / 2 + 1.5, hy - hh / 2 - 1, z0 + 2], [hw - 3, 1, hd - 4], body)]
        hand += [b.c([x + sd * (hw / 2 + 1), hy + hh / 2 - 2, z0 + 3 + i * 3], [1, 2, 1], edge) for i in range(rr((hd - 5) / 3))]
        b.bone("hand" + nm, "claw" + nm, wr, hand)
        fl = rr(13 * G * lg)
        for tag, side, open_ in (("fixed", sd, 0), ("finger", -sd, 1)):   # fixed = outer, moving = inner
            fx = x + side * (hw / 2 - 2.2); n1 = rr(fl * 0.55); n2 = fl - n1
            root = [fx, hy, z0 + 1]
            seg1 = [b.c([fx - 2.5, hy - 2.5, z0 - n1], [5, 5, n1 + 2], plate)]
            seg1 += [b.c([fx - side * 3 - 0.5, hy - 1 + (i % 2), z0 - 1.5 - i * 2.2], [1, 1 + (i % 2), 1 + (i % 2)], TOOTH, grain=8) for i in range(rr((n1 - 1) / 2.2))]
            b.bone(tag + nm, "hand" + nm, root, seg1, [0, (sd * 16 if open_ else -sd * 4), 0])
            z1 = z0 - n1
            seg2 = [b.c([fx - 2, hy - 2, z1 - n2], [4, 4, n2 + 1], body), b.c([fx - side * 2.5 - 0.5, hy - 2, z1 - n2 - 3], [2, 3, 5], BLACK)]
            seg2 += [b.c([fx - side * 2.5 - 0.5, hy - 1, z1 - 1.5 - i * 2.2], [1, 1, 1], TOOTH, grain=8) for i in range(rr((n2 - 1) / 2.2))]
            b.bone(tag + "_tip" + nm, tag + nm, [fx, hy, z1], seg2, [0, side * -18, 0])
    # ---- eight legs
    n = 0
    for hz, kx, kz, fx, fz in ((-10, 22, -15, 28, -20), (-4, 25, -5, 33, -5), (3, 25, 7, 33, 11), (9, 23, 20, 29, 30)):
        for sd in (-1, 1):
            hip = (sd * 9, y, hz); knee = (sd * kx, y + 12, kz); ank = (sd * (fx - 1), 6, fz); foot = (sd * fx, 1, fz)
            b.bone(f"leg{n}", "body0", hip); b.seg(f"femur{n}", f"leg{n}", hip, knee, 5, L["leg"], joint, spine=edge if L["spikes"] else None); b.seg(f"tibia{n}", f"leg{n}", knee, ank, 4, L["leg"], joint); b.seg(f"tarsus{n}", f"leg{n}", ank, foot, 3, BLACK); n += 1
    # ---- the tail: five segments arching over the back, a swollen poison bulb and a hooked sting
    z = 29; par = "body0"; yy = y + 2; bend = (38, 30, 30, 32, 34)
    for i in range(5):
        w = rr((10 - i * 0.7) * T_); d = rr(10 * (1 + (T_ - 1) * 0.35))
        cubes = [b.c([-w / 2, yy - w / 2, z], [w, w, d + 1], body), b.c([-w / 2 - 0.5, yy - w / 2 - 0.5, z + d - 2], [w + 1, w + 1, 2], joint),
                 b.c([-w / 2 + 1, yy + w / 2, z + 1], [1, 1, d - 2], edge), b.c([w / 2 - 2, yy + w / 2, z + 1], [1, 1, d - 2], edge)]
        if L["spikes"]: cubes += [b.c([-0.5, yy + w / 2, z + 2 + k_ * 4], [1, 3, 2], edge) for k_ in range(2)]
        b.bone(f"tail{i}", par, [0, yy, z], cubes, [bend[i], 0, 0]); par = f"tail{i}"; z += d
    w = rr(9 * T_)
    bulb = [b.c([-w / 2, yy - w / 2, z], [w, w, w], L["sting"], grain=10), b.c([-w / 2 + 1, yy - w / 2 - 1, z + 1], [w - 2, w + 2, w - 2], L["sting"], grain=10)]
    b.bone("bulb", par, [0, yy, z], bulb, [20, 0, 0])
    b.bone("sting", "bulb", [0, yy, z + w], [b.c([-1.5, yy - 1.5, z + w - 1], [3, 3, 5], BLACK)], [-28, 0, 0])
    b.bone("sting_tip", "sting", [0, yy, z + w + 4], [b.c([-1, yy - 1, z + w + 3], [2, 2, 5], BLACK)], [-30, 0, 0])
    t = 1.0; walk = A.walk(8, 15, t, 3, False)
    walk["bones"].update({"tail2": {"rotation": A.keys(t, lambda p: (3 * A.S_(p), 3 * A.S_(p), 0))}})
    T2 = 1.4; o = lambda p, a0, a1: math.sin(math.pi * min(1, max(0, (p - a0) / (a1 - a0))))
    att = {}
    for sd, nm in ((-1, "R"), (1, "L")):   # pincers open, lunge in and crush; then the tail whips over
        att["finger" + nm] = {"rotation": A.keys(T2, lambda p, sd=sd: (0, sd * 30 * o(p, 0, .32) - sd * 16 * o(p, .28, .6), 0), 28)}
        att["claw" + nm] = {"position": A.keys(T2, lambda p, sd=sd: (-sd * 5 * o(p, .2, .65), 0, -7 * o(p, .2, .65)), 28)}
    for i, amp in enumerate((8, 10, 12, 14, 14)): att[f"tail{i}"] = {"rotation": A.keys(T2, lambda p, amp=amp: (amp * o(p, .55, .95), 0, 0), 28)}
    att["bulb"] = {"rotation": A.keys(T2, lambda p: (25 * o(p, .55, .95), 0, 0), 28)}
    return b.done({f"animation.qol_scorpion_{k}.walk": walk, f"animation.qol_scorpion_{k}.attack": {"loop": True, "animation_length": T2, "bones": att}}, "scorpion_" + k)

# ------------------------------------------------------------------------------------------------ MANTIS
MANT = {
 "a": dict(title="A  Green hunter", body=(92, 140, 42), belly=(150, 170, 64), dark=(46, 84, 24), eye=(196, 208, 70), mark=(226, 70, 40), vein=(48, 92, 24), memb=(146, 188, 74), crest=False, frill=False),
 "b": dict(title="B  Dead leaf: ragged, horned", body=(120, 88, 52), belly=(160, 124, 74), dark=(70, 46, 26), eye=(150, 40, 26), mark=(214, 160, 60), vein=(62, 40, 20), memb=(168, 122, 62), crest=True, frill=True),
 "c": dict(title="C  Devil's flower: bone, red and black", body=(214, 204, 176), belly=(186, 62, 52), dark=(52, 24, 30), eye=(176, 22, 34), mark=(206, 30, 46), vein=(70, 18, 30), memb=(226, 214, 190), crest=True, frill=False),
}
def wing(b, s, col, vein, mark, ragged, seed):
    """a flat veined membrane: see-through pin holes and a torn edge (alpha test), one painted eye-spot"""
    w, h, d = s; rnd = random.Random(seed); rows = []
    for j in range(d):
        r = ""
        for i in range(w):
            tip = j / max(1, d - 1); edge = i in (0, w - 1)
            if (ragged and tip > 0.55 and (edge or rnd.random() < 0.14)) or (tip > 0.85 and (i < w * 0.25 or i > w * 0.75)): r += " "
            elif (i - w // 2) ** 2 + (j - int(d * 0.62)) ** 2 <= 5: r += "M" if (i - w // 2) ** 2 + (j - int(d * 0.62)) ** 2 > 1 else "K"
            elif i == w // 2 or edge or (i + j // 2) % 4 == 0 or j % 9 == 0: r += "V"
            else: r += "m" if rnd.random() < 0.5 else "n"
        rows.append(r)
    pal = {" ": (0, 0, 0, 0), "V": vein, "m": col, "n": A.dk(col, 1.18), "M": mark, "K": (16, 12, 12)}
    blank = ["".join(" " for _ in range(n)) for n in (w,)] * h
    side = [" " * d] * h
    return [dict(face="top", rows=rows, pal=pal), dict(face="bottom", rows=rows, pal=pal), dict(face="front", rows=blank, pal=pal), dict(face="back", rows=blank, pal=pal), dict(face="left", rows=side, pal=pal), dict(face="right", rows=side, pal=pal)]

def mantis(k, L, sex, head_fn=None):
    fem = sex == "female"; K = 1.0 if fem else 0.68; thin = 1.0 if fem else 0.72
    b = B(f"mantis_{k}_{sex}", 512, ord(k[0]) * 419 + fem); body, belly, dark, mark = L["body"], L["belly"], L["dark"], L["mark"]
    def q(*v): return [round(a * K, 2) for a in v]
    def sz(*v): return [max(1, round(a * K)) for a in v]
    def cu(o, s, col, **kw): return b.c(q(*o), sz(*s), col, **kw)
    b.bone("root", None, [0, 0, 0])
    b.bone("body0", "root", q(0, 20, 0), [cu((-5, 17, -5), (10, 8, 11), body), cu((-3.5, 25, -4), (7, 2, 9), dark)])
    # abdomen: heavy and swollen in the female, rising at the tip
    z = 6; par = "body0"
    for i, (w, h, d) in enumerate(((11, 8, 9), (16, 11, 9), (17, 12, 9), (13, 9, 8), (7, 6, 7))):
        w, h = round(w * thin), round(h * thin); yc = 20 - i * 0.4
        b.bone(f"ring{i}", par, q(0, yc, z), [cu((-w / 2, yc - h / 2, z), (w, h, d + 1), body, band=6), cu((-w / 2 + 1, yc - h / 2 - 1.5, z + 1), (w - 2, 2, d - 1), belly, band=4)]
               + [cu((sx, yc - 1, z + 2), (1, 2, d - 4), dark) for sx in (-w / 2 - 0.6, w / 2 - 0.4)], [3 if i else 2, 0, 0]); par = f"ring{i}"; z += d
    # the long neck (prothorax) rearing up, with a flange and saw edges
    p0, p1 = (0, 23, -3), (0, 47, -16)
    neck = []
    for i in range(9):
        t = i / 8; yy, zz = p0[1] + (p1[1] - p0[1]) * t, p0[2] + (p1[2] - p0[2]) * t; w = 7 if i in (4, 5) and L["frill"] else 5 if i < 7 else 4
        neck.append(cu((-w / 2, yy - 2.5, zz - 2), (w, 5, 4), body))
        neck += [cu((sx, yy - 1, zz - 1), (1, 1, 2), dark) for sx in (-w / 2 - 1, w / 2)]
        if L["frill"] and i in (3, 4, 5): neck += [cu((sx, yy - 1.5, zz - 1.5), (4, 1, 3), L["belly"]) for sx in (-w / 2 - 4, w / 2)]
    b.bone("neck", "body0", q(*p0), neck)
    if head_fn: head_fn(b, L, K, cu, q)
    else:
        # head: an inverted triangle, bulging eyes at the corners, jaws below
        hy, hz = 48, -20
        head = [cu((-7, hy, hz), (14, 4, 6), body), cu((-5, hy - 2.5, hz), (10, 3, 6), body), cu((-3, hy - 5, hz), (6, 3, 5), body), cu((-1.5, hy + 4, hz + 1), (3, 2, 4), dark)]
        for sx in (-10.5, 5.5): head += [cu((sx, hy - 0.5, hz - 1.5), (5, 6, 6), L["eye"], grain=8), cu((sx + 2, hy + 1.5, hz - 2), (2, 2, 1), BLACK, grain=4)]
        head += [cu((x, hy + 4.2, hz - 0.4), (1, 1, 1), mark) for x in (-2, 0, 1)]
        if L["crest"]: head += [cu((-1, hy + 6, hz + 2), (2, 5, 2), body), cu((-0.5, hy + 11, hz + 2), (1, 4, 1), dark)]
        b.bone("head", "neck", q(0, hy, hz + 5), head, [8, 0, 0])
        for sd, nm in ((-1, "R"), (1, "L")):
            x = sd * 2
            b.bone("jaw" + nm, "head", q(x, hy - 4, hz), [cu((x - 1.5, hy - 8, hz - 2), (3, 4, 3), dark), cu((x - 0.5 - sd, hy - 10, hz - 2), (2, 3, 2), BLACK), cu((x - 0.5, hy - 7, hz - 3), (1, 2, 1), TOOTH)])
            a0 = (sd * 2 * K, (hy + 5) * K, (hz + 1) * K); a1 = (sd * 8 * K, (hy + 19) * K, (hz - 6) * K); a2 = (sd * 12 * K, (hy + 20) * K, (hz - 18) * K)
            b.bone("antenna" + nm, "head", a0); b.seg("scape" + nm, "antenna" + nm, a0, a1, 1, dark); b.seg("whip" + nm, "antenna" + nm, a1, a2, 1, dark)
    # ---- raptorial forelimbs: long hip, a thick spined thigh and a folding saw-blade shin ending in a hook
    for sd, nm in ((-1, "R"), (1, "L")):
        hip = np.array((sd * 4, 37, -11)) * K; low = np.array((sd * 8, 24, -20)) * K; wrist = np.array((sd * 8, 37, -34)) * K
        b.bone("arm" + nm, "neck", [float(v) for v in hip])
        b.seg("coxa" + nm, "arm" + nm, tuple(hip), tuple(low), max(2, round(4 * K)), body, dark)
        v = wrist - low; n = np.linalg.norm(v); u = v / n; up = np.array((0, u[2], -u[1])); up /= np.linalg.norm(up); up *= 1 if up[1] > 0 else -1
        b.bone("femur" + nm, "arm" + nm, [float(a) for a in low])
        b.seg("thigh" + nm, "femur" + nm, tuple(low), tuple(wrist), max(3, round(5 * K)), body, dark)
        spikes = []
        for i in range(6):
            c = low + u * n * (0.2 + i * 0.13) + up * 4.2 * K; ln = (4 if i % 2 == 0 else 2) * K
            spikes.append(b.c([c[0] - 0.5, c[1] - 0.5, c[2] - 0.5], [1, max(1, round(ln)), 1], TOOTH, grain=8))
        b.bone("spikes" + nm, "femur" + nm, [float(a) for a in low], spikes)
        end = low + u * n * 0.12 + up * 7 * K
        b.bone("claw" + nm, "femur" + nm, [float(a) for a in wrist])
        b.seg("shin" + nm, "claw" + nm, tuple(wrist), tuple(end), max(2, round(3 * K)), belly, mark)
        v2 = end - wrist; saw = [b.c([float(c) - 0.5 for c in wrist + v2 * (0.2 + i * 0.12) - up * 2.4 * K], [1, max(1, round(2 * K)), 1], BLACK) for i in range(6)]
        b.bone("saw" + nm, "claw" + nm, [float(a) for a in wrist], saw)
        hook = wrist + np.array((0, -3, -6)) * K
        b.seg("hook" + nm, "claw" + nm, tuple(wrist), tuple(hook), max(1, round(2 * K)), BLACK)
    # ---- four walking legs
    n = 0
    for hz_, kx, kz, fx, fz in ((-2, 17, -9, 22, -15), (4, 18, 14, 24, 24)):
        for sd in (-1, 1):
            hip = q(sd * 4, 18, hz_); knee = q(sd * kx, 28, kz); foot = q(sd * fx, 1.2, fz)
            b.bone(f"leg{n}", "body0", hip); b.seg(f"thighw{n}", f"leg{n}", hip, knee, max(1, round(3 * K)), body, dark); b.seg(f"shinw{n}", f"leg{n}", knee, foot, max(1, round(2 * K)), body, dark); n += 1
    # ---- wings: leathery fore pair on top, a wide fan pair beneath; folded along the back at rest
    ln = 40 if fem else 48
    for sd, nm in ((-1, "R"), (1, "L")):
        for tag, w, l_, col, yy in (("fore", 7, ln, body, 27.6), ("hind", 11 if fem else 12, ln - 5, L["memb"], 27.0)):
            s = [max(2, round(w * K)), 1, max(4, round(l_ * K))]
            x0 = sd * 0.5 * K if sd > 0 else -s[0] - 0.5 * K
            cube = A.cube([x0, yy * K + (0.15 if sd > 0 else 0), -2 * K], s, col, wing(b, s, col, L["vein"], mark, L["frill"], ord(k[0]) + len(tag) + sd))
            b.bone(tag + nm, "body0", q(sd * 2, 27, -1), [cube], [-3, sd * (1 if tag == "fore" else -2), 0])
    w_ = 1.2; walk = A.walk(4, 16, w_, 3 * K, False)
    walk["bones"].update({"neck": {"rotation": A.keys(w_, lambda p: (2 * A.S_(p), 3 * A.S_(p), 0))}, "head": {"rotation": A.keys(w_, lambda p: (0, 16 * A.S_(p), 0))}})
    T = 1.0; o = lambda p, a0, a1: math.sin(math.pi * min(1, max(0, (p - a0) / (a1 - a0))))
    att = {"neck": {"rotation": A.keys(T, lambda p: (20 * o(p, .2, .8), 0, 0), 24)}, "root": {"position": A.keys(T, lambda p: (0, 0, -5 * K * o(p, .2, .8)), 24)}}
    for sd, nm in ((-1, "R"), (1, "L")):
        att["arm" + nm] = {"rotation": A.keys(T, lambda p, sd=sd: (-55 * o(p, .15, .7), -sd * 14 * o(p, .15, .7), 0), 24)}
        att["claw" + nm] = {"rotation": A.keys(T, lambda p: (-85 * o(p, .05, .45), 0, 0), 24)}
        att["jaw" + nm] = {"rotation": A.keys(T, lambda p, sd=sd: (0, 0, sd * 22 * o(p, .3, .9)), 24)}
    J = 1.2; air = lambda p: (A.S_(p / 2) if p < 0.5 else math.sin(math.pi * (p - 0.5) * 2)) if True else 0
    jump = {"root": {"position": A.keys(J, lambda p: (0, 22 * K * abs(air(p)) + (8 * K if 0.45 < p < 0.55 else 0), 0), 48)}}   # two hops: the second starts in the air
    for sd, nm in ((-1, "R"), (1, "L")):   # wings swing out from the back and beat
        for tag, spread, lift, lag in (("fore", 68, 30, 0.0), ("hind", 46, 44, 0.12)):
            jump[tag + nm] = {"rotation": A.keys(J, lambda p, sd=sd, spread=spread, lift=lift, lag=lag: (12, sd * spread, sd * (14 + lift * math.sin(2 * math.pi * (p * 6 + lag)))), 72)}
    pre = f"animation.qol_mantis_{k}_{sex}."
    return b.done({pre + "walk": walk, pre + "attack": {"loop": True, "animation_length": T, "bones": att}, pre + "jump": {"loop": True, "animation_length": J, "bones": jump}}, f"mantis_{k}_{sex}")

class Pair:
    """a female with her male standing beside her"""
    def __init__(self, f, m, off): self.f, self.m, self.off = f, m, np.array(off, float)
    def pose(self, names, t, yaw, pitch, only=None):
        a, Vm = self.f.pose(names, t, yaw, pitch, only)
        if only: return a, Vm
        sh = Vm @ self.off; bb, _ = self.m.pose(names, t, yaw, pitch)
        return a + [(d + sh[2], p + sh[:2], c) for d, p, c in bb], Vm
def main():
    img = os.path.join(os.path.dirname(H), "images")
    which = sys.argv[1:] or ["scorpion", "mantis"]
    if "scorpion" in which:
        s = [V(scorpion(k, L)) for k, L in SCORP.items()]
        sheet(s, [L["title"] for L in SCORP.values()], os.path.join(img, "scorpion_options.gif"), ("hand", "fixed", "finger", "head", "jaw"), "crushing + stinging", (-58, -10), still=40, cview=(26, 40))
    if "mantis" in which:
        m = [Pair(V(mantis(k, L, "female")), V(mantis(k, L, "male")), (44, 0, 46)) for k, L in MANT.items()]
        sheet(m, [L["title"] + "   (female, male)" for L in MANT.values()], os.path.join(img, "mantis_options.gif"), ("head", "jaw", "coxa", "thigh", "spikes", "shin", "saw", "hook"), "striking", (-42, -16),
              extra=[(["jump"], "double jump", 48)], still=8, yaw=66, cview=(62, 6), shots=[(50, "/tmp/mantis_jump.png")])
if __name__ == "__main__": main()
