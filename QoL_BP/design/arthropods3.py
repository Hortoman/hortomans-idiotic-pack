#!/usr/bin/env python3
"""Design round 3 (2026-12-26 17:38): new mantis heads, amblypygid, uropygid, slab trilobite, anomalocaris. PREVIEW ONLY, nothing here is in the pack.
Run from QoL_BP: python3 design/arthropods3.py [mantis_heads amblypygid uropygid trilobite anomalocaris] -> images/*.gif"""
import math, os, random, sys
import numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import ants as A
from arthropods import B, V, sheet, TOOTH, BLACK
from arthropods2 import mantis, MANT
IMG = os.path.join(os.path.dirname(H), "images")
K_ = A.keys; S_ = A.S_

# ------------------------------------------------------------------------------------------------ MANTIS HEADS
HY, HZ = 48, -20
def jaws(b, q, cu, L, pieces):
    for sd, nm in ((-1, "R"), (1, "L")):
        b.bone("jaw" + nm, "head", q(sd * 2, HY - 4, HZ), pieces(sd))
def feelers(b, K, L, sd, up, out, barbs=False):
    a0 = (sd * 2 * K, (HY + 5) * K, (HZ + 1) * K); a1 = (sd * out * K, (HY + up) * K, (HZ - 5) * K); a2 = (sd * (out + 5) * K, (HY + up + 2) * K, (HZ - 18) * K)
    b.bone("antenna" + sd_nm(sd), "head", a0); b.seg("scape" + sd_nm(sd), "antenna" + sd_nm(sd), a0, a1, 1, L["dark"], hair=L["belly"] if barbs else None); b.seg("whip" + sd_nm(sd), "antenna" + sd_nm(sd), a1, a2, 1, L["dark"], hair=L["belly"] if barbs else None)
sd_nm = lambda sd: "R" if sd < 0 else "L"

def head_true(b, L, K, cu, q):
    """the real animal: a wide flat triangle that can look over its shoulder, domed eyes at the two top corners"""
    body, dark = L["body"], L["dark"]; head = []
    for i, (w, h) in enumerate(((14, 2), (13, 2), (11, 2), (8, 2), (6, 2), (4, 2))):
        head.append(cu((-w / 2, HY + 3 - i * 2, HZ - i * 0.5), (w, h, 4), A.dk(body, 1.06 - i * 0.04)))
    head += [cu((-0.5, HY - 2, HZ - 3.5), (1, 8, 1), dark), cu((-4, HY + 5, HZ + 0.5), (8, 1, 3), dark)]
    for sx, s in ((-13, -1), (7, 1)):
        head += [cu((sx, HY + 0.5, HZ - 1), (6, 6, 5), L["eye"], grain=6), cu((sx + 1, HY + 1.5, HZ - 2), (4, 4, 1), L["eye"], grain=6), cu((sx + 1, HY + 6.5, HZ), (4, 1, 3), L["eye"], grain=6),
                 cu((sx - 1 if s < 0 else sx + 6, HY + 1.5, HZ), (1, 4, 3), L["eye"], grain=6), cu((sx + 2.5, HY + 2.5, HZ - 2.4), (1, 2, 1), BLACK, grain=3)]
    head += [cu((x, y, HZ - 0.6), (1, 1, 1), L["mark"]) for x, y in ((-2, 4 + HY), (1, 4 + HY), (-0.5, 5.6 + HY))]
    b.bone("head", "neck", q(0, HY, HZ + 5), head, [10, 0, 0])
    jaws(b, q, cu, L, lambda sd: [cu((sd * 1.2 - 1, HY - 10, HZ - 3), (2, 3, 2), dark), cu((sd * 0.8 - 0.5, HY - 11, HZ - 3), (1, 2, 1), BLACK), cu((sd * 3.5 - 0.5, HY - 10, HZ - 4), (1, 5, 1), body), cu((sd * 4.5 - 0.5, HY - 11, HZ - 5), (1, 2, 1), dark)])
    for sd in (-1, 1): feelers(b, K, L, sd, 22, 9)

def head_horned(b, L, K, cu, q):
    """devil mantis: a tall ridged cone on the crown, eyes drawn out into points, feathered antennae, a narrow skull face"""
    body, dark, mark = L["body"], L["dark"], L["mark"]
    head = [cu((-4, HY - 1, HZ), (8, 6, 5), body), cu((-2.5, HY - 6, HZ - 1), (5, 5, 4), A.dk(body, 0.85)), cu((-0.5, HY - 5, HZ - 2), (1, 9, 1), mark)]
    for i, (w, h) in enumerate(((7, 4), (6, 4), (4, 4), (3, 4), (1, 5))):
        head.append(cu((-w / 2, HY + 5 + i * 3.4, HZ + 1 + i * 0.7), (w, h, max(1, 4 - i)), (body if i % 2 == 0 else mark) if i < 4 else dark))
        head += [cu((s * (w / 2 + 0.2) - 0.5, HY + 7 + i * 3.4, HZ + 1.5 + i * 0.7), (1, 1, 2), dark) for s in (-1, 1)] if i < 4 else []
    for s in (-1, 1):
        x = s * 6.5
        head += [cu((x - 2.5, HY, HZ - 1), (5, 5, 4), L["eye"], grain=6), cu((x - 1.5 + s * 2.5, HY + 3, HZ - 0.5), (3, 4, 3), L["eye"], grain=6), cu((x - 0.5 + s * 4.5, HY + 6.5, HZ), (1, 3, 2), dark),
                 cu((x - 0.5, HY + 2, HZ - 1.6), (1, 2, 1), BLACK, grain=3), cu((x - 2.5 - s, HY + 5, HZ - 1.5), (5, 1, 2), dark)]
    b.bone("head", "neck", q(0, HY, HZ + 5), head, [12, 0, 0])
    jaws(b, q, cu, L, lambda sd: [cu((sd * 1.5 - 1, HY - 10, HZ - 2), (2, 4, 2), dark), cu((sd * 0.6 - 0.5, HY - 12, HZ - 2), (1, 3, 1), BLACK), cu((sd * 4 - 0.5, HY - 9, HZ - 3), (1, 6, 1), dark)])
    for sd in (-1, 1): feelers(b, K, L, sd, 13, 17, barbs=True)

def head_maw(b, L, K, cu, q):
    """the horror: long eyes swept back, and a face that splits open on a red toothed mouth between two pliers"""
    body, dark = L["body"], L["dark"]; red = (150, 22, 26)
    head = [cu((-5, HY + 2, HZ - 1), (10, 3, 8), body), cu((-3.5, HY + 5, HZ + 2), (7, 2, 6), dark), cu((-4, HY - 4, HZ + 2), (8, 6, 4), red), cu((-6, HY - 4, HZ + 1), (2, 6, 5), body), cu((4, HY - 4, HZ + 1), (2, 6, 5), body),
            cu((-1, HY + 3, HZ - 3), (2, 2, 2), dark)]
    head += [cu((x, HY + 0.5, HZ - 0.5), (1, 2 if i % 2 else 3, 1), TOOTH, grain=6) for i, x in enumerate((-4, -2.3, -0.5, 1.3, 3))]
    for s in (-1, 1):
        for i in range(5):
            head.append(cu((s * (5.5 + i * 1.5) - 2, HY + 1 + i * 1.4, HZ - 1 + i * 2.2), (4, 4 - i // 2, 3), L["eye"] if i < 4 else dark, grain=6))
        head.append(cu((s * 6.5 - 0.5, HY + 2.5, HZ - 1.6), (1, 2, 1), BLACK, grain=3))
    b.bone("head", "neck", q(0, HY, HZ + 5), head, [6, 0, 0])
    def plier(sd):
        return [cu((sd * 5 - 1.5, HY - 8, HZ - 1), (3, 6, 3), dark), cu((sd * 4.5 - 1, HY - 12, HZ - 3), (2, 5, 2), dark), cu((sd * 2.5 - 1, HY - 13, HZ - 4), (2, 2, 2), BLACK), cu((sd * 0.8 - 0.5, HY - 13, HZ - 4), (1, 2, 1), BLACK)] \
             + [cu((sd * 3 - 0.5, HY - 7 - i * 2, HZ - 2 - i * 0.6), (1, 1, 1), TOOTH, grain=6) for i in range(3)]
    jaws(b, q, cu, L, plier)
    for sd in (-1, 1): feelers(b, K, L, sd, 14, 14)

HEADS = [("h1", "1  True mantis: wide triangle, dome eyes", head_true), ("h2", "2  Horned devil: tall cone, pointed eyes", head_horned), ("h3", "3  Maw: swept eyes, split toothed face", head_maw)]
def mantis_heads():
    m = [V(mantis("a" + k, MANT["a"], "female", head_fn=fn)) for k, _, fn in HEADS]
    sheet(m, [t for _, t, _ in HEADS], os.path.join(IMG, "mantis_heads.gif"), ("head", "jaw"), "striking", (-42, -16), still=8, yaw=40, cview=(16, 10))

# ------------------------------------------------------------------------------------------------ WHIP SPIDERS and WHIP SCORPIONS
def legs(b, rows, col, joint, w, spine=None, parent="body0", start=0):
    """rows of (hip z, knee x, knee y, knee z, foot x, foot z): a mirrored pair each"""
    n = start
    for hz, kx, ky, kz, fx, fz in rows:
        for sd in (-1, 1):
            hip = (sd * 7, 9, hz); knee = (sd * kx, ky, kz); ank = (sd * (kx + fx) / 2, ky * 0.3, (kz + fz) / 2); foot = (sd * fx, 1, fz)
            b.bone(f"leg{n}", parent, hip); b.seg(f"femur{n}", f"leg{n}", hip, knee, w, col, joint, spine=spine); b.seg(f"tibia{n}", f"leg{n}", knee, ank, max(2, w - 1), col, joint, spine=spine); b.seg(f"tarsus{n}", f"leg{n}", ank, foot, max(1, w - 2), joint)
            n += 1
def feeler_leg(b, col, joint, sd, pts):
    nm = sd_nm(sd); b.bone("feel" + nm, "body0", pts[0])
    for i in range(len(pts) - 1): b.seg(f"feel{i}{nm}", "feel" + nm, pts[i], pts[i + 1], 2 if i == 0 else 1, col, joint if i < 2 else None)
def spines(b, p0, p1, n, length, col, direction):
    out = []; p0, p1, d = np.array(p0, float), np.array(p1, float), np.array(direction, float); d /= np.linalg.norm(d)
    for i in range(n):
        c = p0 + (p1 - p0) * ((i + 0.6) / (n + 0.3)); ln = length * (1 if i % 2 == 0 else 0.55)
        for j in range(int(ln)): p = c + d * (j + 1); out.append(b.c([p[0] - 0.5, p[1] - 0.5, p[2] - 0.5], [1, 1, 1], col, grain=6))
    return out

AMB = {
 "a": dict(title="A  Long-armed cave hunter", body=(78, 54, 36), joint=(150, 70, 34), palp=(96, 58, 36), reach=1.35, pw=4, spine=8, band=(188, 140, 80)),
 "b": dict(title="B  Crusher: short thick spiked arms", body=(46, 38, 34), joint=(128, 34, 26), palp=(70, 30, 24), reach=0.9, pw=7, spine=7, band=(170, 60, 40)),
 "c": dict(title="C  Spine basket: arms that shut like a cage", body=(150, 124, 92), joint=(92, 56, 34), palp=(132, 98, 66), reach=1.1, pw=4, spine=13, band=(224, 200, 156)),
}
def amblypygid(k, L):
    b = B("amblypygid_" + k, 512, ord(k) * 331); body, joint, R = L["body"], L["joint"], L["reach"]
    shell = [b.c([-9, 8, -10], [18, 6, 17], body), b.c([-11, 9, -6], [22, 4, 9], body), b.c([-6, 14, -8], [12, 1, 12], A.dk(body, 0.65)), b.c([-7, 6, -12], [14, 4, 4], A.dk(body, 0.8))]
    shell += [b.c([x, 13.5, -11.4], [2, 2, 2], BLACK, grain=4) for x in (-2.5, 0.5)] + [A.cube([x, 12, -10.4], [1, 1, 1], (220, 40, 30)) for x in (-8, -6.6, 5.6, 7)]
    b.bone("body0", None, [0, 11, 0], shell)
    z, par = 7, "body0"
    for i, (w, h, d) in enumerate(((11, 5, 5), (15, 7, 7), (14, 6, 6), (9, 4, 5))):
        b.bone(f"ring{i}", par, [0, 11, z], [b.c([-w / 2, 11 - h / 2, z], [w, h, d + 1], body), b.c([-w / 2 + 1, 11 + h / 2 - 0.4, z + 1], [w - 2, 1, d - 2], L["band"])], [2, 0, 0]); par = f"ring{i}"; z += d
    for sd in (-1, 1):
        nm = sd_nm(sd); x = sd * 3
        b.bone("jaw" + nm, "body0", [x, 9, -12], [b.c([x - 2, 6, -16], [4, 5, 5], joint), b.c([x - 0.5, 2, -16], [1, 5, 2], BLACK)])
        a = (sd * 7, 10, -10); e = (sd * (20 * R), 17, -10 - 12 * R); w_ = (sd * (13 * R), 14, -14 - 26 * R); tip = (sd * 2, 8, -14 - 28 * R)
        b.bone("arm" + nm, "body0", a); b.seg("upper" + nm, "arm" + nm, a, e, L["pw"], L["palp"], joint)
        b.bone("fore" + nm, "arm" + nm, e); b.seg("forearm" + nm, "fore" + nm, e, w_, L["pw"], L["palp"], joint)
        b.bone("barbs" + nm, "fore" + nm, e, spines(b, e, w_, 6, L["spine"], TOOTH, (-sd, -0.25, -0.2)) + spines(b, a, e, 3, L["spine"] * 0.6, TOOTH, (-sd, 0.1, -1)))
        b.bone("claw" + nm, "fore" + nm, w_); b.seg("hand" + nm, "claw" + nm, w_, tip, max(3, L["pw"] - 1), joint)
        b.bone("fing" + nm, "claw" + nm, tip, spines(b, w_, tip, 3, L["spine"] * 0.7, TOOTH, (0, -1, -0.3)) + [b.c([tip[0] - 1, tip[1] - 4, tip[2] - 1], [2, 5, 2], BLACK)])
        feeler_leg(b, body, L["band"], sd, [(sd * 9, 10, -5), (sd * 30, 27, -26), (sd * 46, 12, -50), (sd * 54, 2, -70)])
    legs(b, ((-2, 30, 24, -18, 44, -30), (2, 34, 25, 4, 52, 6), (6, 30, 24, 24, 42, 44)), body, joint, 4, spine=A.dk(body, 0.5))
    walk = A.walk(6, 14, 0.8, 3, False); walk["bones"].update({"feelR": {"rotation": K_(0.8, lambda p: (6 * S_(p), 10 * S_(p), 0))}, "feelL": {"rotation": K_(0.8, lambda p: (-6 * S_(p), 10 * S_(p + 0.3), 0))}})
    T = 1.2; o = lambda p: math.sin(math.pi * min(1, p * 1.3))
    att = {}
    for sd in (-1, 1):
        nm = sd_nm(sd)
        att["arm" + nm] = {"rotation": K_(T, lambda p, sd=sd: (0, -sd * 30 * o(p), 0), 24)}
        att["fore" + nm] = {"rotation": K_(T, lambda p, sd=sd: (0, sd * 26 * o(p), 0), 24)}
        att["jaw" + nm] = {"rotation": K_(T, lambda p: (24 * o(p), 0, 0), 24)}
    pre = f"animation.qol_amb_{k}."
    return b.done({pre + "walk": walk, pre + "attack": {"loop": True, "animation_length": T, "bones": att}}, "amblypygid_" + k)

URO = {
 "a": dict(title="A  Black vinegaroon", body=(36, 28, 30), plate=(60, 40, 42), joint=(128, 36, 30), palp=(52, 30, 30), horn=False, claw=1.0, lift=0),
 "b": dict(title="B  Horned brute: huge crab claws", body=(62, 30, 22), plate=(104, 46, 26), joint=(178, 92, 34), palp=(116, 44, 24), horn=True, claw=1.45, lift=0),
 "c": dict(title="C  Spitter-tail: raised acid rear", body=(30, 38, 32), plate=(46, 64, 42), joint=(120, 164, 40), palp=(44, 52, 36), horn=False, claw=1.1, lift=1),
}
ACID = (150, 222, 46)
def uropygid(k, L):
    b = B("uropygid_" + k, 512, ord(k) * 613); body, plate, joint, C = L["body"], L["plate"], L["joint"], L["claw"]
    shell = [b.c([-8, 8, -14], [16, 9, 18], body), b.c([-6, 17, -12], [12, 2, 14], plate), b.c([-7, 9, -17], [14, 6, 3], plate)]
    shell += [b.c([x, 18.5, -11], [2, 2, 2], BLACK, grain=4) for x in (-2.5, 0.5)] + [b.c([x, 14, -15], [1, 2, 2], (210, 40, 30)) for x in (-9, 8)]
    if L["horn"]: shell += [b.c([x, 17, -15], [2, 7, 2], plate) for x in (-6, 4)] + [b.c([x, 23, -17], [2, 2, 4], BLACK) for x in (-6, 4)]
    b.bone("body0", None, [0, 12, 0], shell)
    z, par = 4, "body0"
    for i, (w, h, d) in enumerate(((14, 8, 6), (17, 10, 6), (18, 10, 6), (16, 9, 6), (12, 8, 5), (7, 6, 4))):
        rise = -14 if (L["lift"] and i >= 2) else 1
        b.bone(f"ring{i}", par, [0, 12, z], [b.c([-w / 2, 12 - h / 2, z], [w, h, d + 1], body), b.c([-w / 2 + 1, 12 + h / 2 - 0.5, z + 0.5], [w - 2, 2, d - 0], plate)] + [b.c([sx, 12, z + 2], [1, 2, 2], joint) for sx in (-w / 2 - 0.7, w / 2 - 0.3)], [-rise if rise < 0 else 1, 0, 0])
        par = f"ring{i}"; z += d
    b.bone("tail0", par, [0, 12, z], [b.c([-2, 10, z], [4, 4, 4], joint)])
    t = "tail0"
    for i in range(1, 9):
        zz = z + 4 + (i - 1) * 5
        b.bone(f"tail{i}", t, [0, 12, zz], [b.c([-0.5, 11.5, zz], [1, 1, 6], A.dk(joint, 0.8)), b.c([-1, 11, zz + 4], [2, 2, 1], plate)], [5 if L["lift"] else 8 if i < 4 else -3, 0, 0]); t = f"tail{i}"
    rnd = random.Random(ord(k))
    b.bone("spray", "body0", [0, 12, 8], [b.c([rnd.uniform(-2.5, 0.5), 10 + rnd.uniform(0, 3), 5 + rnd.uniform(0, 6)], [2, 2, 2], A.dk(ACID, rnd.uniform(0.8, 1.15)), grain=10) for _ in range(12)])
    for sd in (-1, 1):
        nm = sd_nm(sd); x = sd * 3.5
        b.bone("jaw" + nm, "body0", [x, 10, -16], [b.c([x - 2, 6, -20], [4, 6, 5], plate), b.c([x - 0.5, 3, -20], [1, 4, 2], BLACK)])
        a = (sd * 8, 11, -12); e = (sd * (19 + 3 * C), 16, -20); w_ = (sd * (15 + 3 * C), 12, -32)
        b.bone("arm" + nm, "body0", a); b.seg("upper" + nm, "arm" + nm, a, e, round(5 * C), L["palp"], joint); b.seg("forearm" + nm, "arm" + nm, e, w_, round(6 * C), L["palp"], joint)
        b.bone("barbs" + nm, "arm" + nm, e, spines(b, a, e, 3, 6, TOOTH, (-sd, 0.3, -0.6)) + spines(b, e, w_, 3, 6, TOOTH, (-sd, 0, -0.3)))
        cx, cy, cz = w_; hw, hh = round(8 * C), round(8 * C)
        b.bone("hand" + nm, "arm" + nm, list(w_), [b.c([cx - hw / 2, cy - hh / 2, cz - 9 * C], [hw, hh, 9 * C], L["palp"]), b.c([cx - hw / 2 + 1, cy + hh / 2 - 0.5, cz - 8 * C], [hw - 2, 2, 7 * C], plate)])
        for tag, off, col in (("fixed", sd * hw * 0.28, L["palp"]), ("mov", -sd * hw * 0.28, joint)):
            fx = cx + off; z0 = cz - 9 * C
            cubes = [b.c([fx - 1.5, cy - 2, z0 - 8 * C], [3, 4, 8 * C + 1], col), b.c([fx - 1, cy - 1.5, z0 - 13 * C], [2, 3, 5 * C + 1], BLACK)] + [b.c([fx - (1 if off > 0 else -0.2) * 2.0, cy - 0.5, z0 - 2 - i * 3], [1, 1, 1], TOOTH, grain=6) for i in range(int(3 * C))]
            b.bone(tag + nm, "hand" + nm, [fx, cy, z0], cubes, [0, -(1 if off > 0 else -1) * 8, 0])
        feeler_leg(b, body, joint, sd, [(sd * 7, 9, -8), (sd * 24, 22, -22), (sd * 32, 9, -40), (sd * 34, 1, -54)])
    legs(b, ((-3, 21, 19, -10, 27, -16), (1, 23, 20, 7, 30, 14), (4, 22, 20, 21, 28, 34)), body, joint, 4, spine=A.dk(body, 0.5))
    walk = A.walk(6, 16, 0.8, 3, False)
    walk["bones"].update({"tail2": {"rotation": K_(1.6, lambda p: (0, 8 * S_(p), 0))}, "tail5": {"rotation": K_(1.6, lambda p: (0, 10 * S_(p - 0.2), 0))}})
    T = 1.4; o = lambda p: math.sin(math.pi * min(1, p * 1.4))
    att = {"spray": {"position": K_(T, lambda p: (0, 34 * math.sin(math.pi * (p - 0.4) / 0.6), -95 * (p - 0.4) / 0.6) if p > 0.4 else (0, 0, 0), 28)}, "ring1": {"rotation": K_(T, lambda p: (6 * o(p), 0, 0), 28)}}
    for sd in (-1, 1):
        nm = sd_nm(sd)
        att["arm" + nm] = {"rotation": K_(T, lambda p, sd=sd: (0, -sd * 26 * o(p), 0), 28)}
        att["mov" + nm] = {"rotation": K_(T, lambda p, sd=sd: (0, sd * 28 * (o(p * 2) if p < 0.5 else 0), 0), 28)}
        att["jaw" + nm] = {"rotation": K_(T, lambda p: (22 * o(p), 0, 0), 28)}
    pre = f"animation.qol_uro_{k}."
    return b.done({pre + "walk": walk, pre + "attack": {"loop": True, "animation_length": T, "bones": att}}, "uropygid_" + k)

# ------------------------------------------------------------------------------------------------ TRILOBITE: one flat slab, everything painted, a few spines
TRI = {
 "a": dict(title="A  Long cheek spines", base=(128, 98, 64), ridge=(196, 164, 108), groove=(60, 42, 28), eye=(30, 110, 100), kind="cheek"),
 "b": dict(title="B  Trident nose, thorny rim", base=(74, 72, 84), ridge=(150, 140, 160), groove=(32, 30, 42), eye=(224, 150, 30), kind="trident"),
 "c": dict(title="C  Curled horns, rows of back spines", base=(140, 62, 40), ridge=(222, 138, 78), groove=(62, 22, 16), eye=(240, 214, 120), kind="horns"),
}
TW, TL = 32, 44
def half_width(j):
    if j < 13: return max(3.0, 15.8 * math.sqrt(max(0, 1 - ((13 - j) / 13.6) ** 2)))        # head shield
    if j < 34: return 15.8 - (j - 13) * 0.22                                                  # thorax
    return max(2.0, 11.2 * math.sqrt(max(0, 1 - ((j - 34) / 10.5) ** 2)))                     # tail shield
def shell_rows(L, seed):
    rnd = random.Random(seed); pal = {" ": (0, 0, 0, 0)}; rows = []
    for j in range(TL):
        row = ""; hw = half_width(j)
        for i in range(TW):
            x = i - TW / 2 + 0.5; ax = abs(x)
            if ax > hw: row += " "; continue
            k, col = 1.0, L["base"]; axis = 5.6 if j < 34 else 4.2 * (1 - (j - 34) / 14)
            if ax > hw - 1.3: col = L["ridge"]                                                 # raised margin
            elif j < 13:                                                                       # cephalon: glabella, furrows, eyes, pustules
                if ax < 5.5 and j > 2:
                    col = L["ridge"] if ax < 4.3 else L["groove"]
                    if j in (6, 9) and ax > 1: col = L["groove"]
                elif (ax - 9) ** 2 / 9 + (j - 8.5) ** 2 / 14 < 1: col = L["eye"]; k = 0.7 + 0.5 * ((i + j) % 2)
                elif (ax - 9) ** 2 / 17 + (j - 8.5) ** 2 / 24 < 1: col = L["groove"]
                elif rnd.random() < 0.09: col = L["ridge"]
            elif j < 34:                                                                       # thorax: segments every 3 texels
                m = (j - 13) % 3
                if ax < axis: col = L["groove"] if m == 0 else L["ridge"] if m == 1 and ax < 1.2 else L["base"]; k = 1.12 if m == 1 else 1.0
                elif ax < axis + 1.2: col = L["groove"]
                else:
                    m2 = (j - 13 - int((ax - axis) / 4)) % 3
                    col = L["groove"] if m2 == 0 else L["ridge"] if m2 == 1 else L["base"]
            else:                                                                              # pygidium: fused ribs
                if ax < axis: col = L["groove"] if (j - 34) % 3 == 0 else L["ridge"]
                elif int((j - 34) * 0.9 - (ax) * 0.45) % 3 == 0: col = L["groove"]
            k *= 1 + rnd.randint(-13, 13) / 100 - 0.16 * (ax / 16) ** 2
            q = max(0, min(25, int(k * 14))); ch = chr(65 + q) if col == L["base"] else chr(97 + q) if col == L["ridge"] else chr(0x3b1 + q) if col == L["groove"] else chr(0x430 + q)
            pal[ch] = A.dk(col, q / 14); row += ch
        rows.append(row)
    return rows, pal
def trilobite(k, L):
    b = B("trilobite_" + k, 512, ord(k) * 77); rows, pal = shell_rows(L, ord(k)); Z = -TL // 2
    rows = rows[::-1]                                                                        # row 0 of a top face is the BACK edge
    none = {" ": (0, 0, 0, 0)}
    under = {c: (A.dk(v[:3], 0.55) if len(v) == 3 else v) for c, v in pal.items()}
    faces_ = [dict(face="top", rows=rows, pal=pal), dict(face="bottom", rows=rows[::-1], pal=under)] + [dict(face=f, rows=[" " * n], pal=none) for f, n in (("left", TL), ("right", TL), ("front", TW), ("back", TW))]
    slab = A.cube([-TW / 2, 6, Z], [TW, 1, TL], L["base"], faces_)
    slab = [slab] + [b.c([-w / 2, 3, Z + z0], [w, 3, d], A.dk(L["base"], 0.6)) for w, z0, d in ((22, 4, 8), (28, 12, 21), (18, 33, 7))]
    extra = []
    for sd in (-1, 1):
        extra += [b.c([sd * 9 - 2.5, 9, Z + 6], [5, 2, 5], L["groove"]), b.c([sd * 9 - 2, 11, Z + 6.5], [4, 3, 4], L["eye"], grain=14)]   # raised compound eyes
    extra += [b.c([-4, 9, Z + 4], [8, 2, 8], L["base"]), b.c([-2.5, 11, Z + 5], [5, 1, 6], L["ridge"])]                                # domed glabella
    spike = lambda x, y, z, s, c=None: b.c([x, y, z], s, c or L["ridge"], grain=12)
    for i in range(7):                                                                                                                  # a spine off the tip of every segment
        j = 14 + i * 3; hw = half_width(j)
        for sd in (-1, 1): extra += [spike(sd * hw - (3 if sd < 0 else 0), 6, Z + j, [3, 1, 1]), spike(sd * (hw + 3) - (2 if sd < 0 else 0), 6, Z + j + 1, [2, 1, 2], L["base"])]
    if L["kind"] == "cheek":
        for sd in (-1, 1): extra += [spike(sd * 14 - 1.5, 4, Z + 11, [3, 3, 8]), spike(sd * 15 - 1, 4, Z + 19, [2, 2, 10]), spike(sd * 15.5 - 0.5, 4, Z + 29, [1, 1, 10], L["base"])]
        extra += [spike(-0.5, 9, Z + 16 + i * 4, [1, 3, 2]) for i in range(5)]
    if L["kind"] == "trident":
        extra += [spike(-1.5, 6, Z - 9, [3, 2, 10]), spike(-7, 6, Z - 14, [14, 2, 2], L["base"])]
        for x in (-7, -1, 5): extra += [spike(x, 6, Z - 21, [2, 2, 7]), spike(x + 0.5, 6, Z - 23, [1, 1, 2], L["groove"])]
        for sd in (-1, 1): extra += [spike(sd * 14 - 1, 4, Z + 11, [2, 2, 14]), spike(sd * 9 - 0.5, 14, Z + 7, [1, 4, 1])]
    if L["kind"] == "horns":
        for sd in (-1, 1):
            extra += [spike(sd * 5 - 1.5, 9, Z + 12, [3, 7, 3]), spike(sd * 7 - 1.5, 15, Z + 14, [3, 3, 5]), spike(sd * 10 - 1.5, 13, Z + 18, [3, 3, 4]), spike(sd * 11 - 1, 9, Z + 19, [2, 5, 2], L["groove"])]
            extra += [spike(sd * 10 - 0.5, 9, Z + 16 + i * 4, [1, 4 - i // 2, 2]) for i in range(5)]
        extra += [spike(-0.5, 9, Z + 18 + i * 4, [1, 6 - i, 2]) for i in range(5)]
    for sd in (-1, 1): extra += [spike(sd * 4 - 0.5, 4, Z + TL - 4, [1, 1, 9], L["base"]), spike(sd * 8 - 0.5, 4, Z + TL - 9, [1, 1, 8], L["base"])]
    b.bone("body0", None, [0, 6, 0], slab + extra)
    for sd in (-1, 1):
        nm = sd_nm(sd)
        a0 = (sd * 5, 5, Z + 2); a1 = (sd * 12, 6, Z - 9); a2 = (sd * 17, 3, Z - 20)
        b.bone("antenna" + nm, "body0", a0); b.seg("scape" + nm, "antenna" + nm, a0, a1, 1, L["ridge"]); b.seg("whip" + nm, "antenna" + nm, a1, a2, 1, L["ridge"])
        for i in range(6):
            zz = Z + 10 + i * 5; b.bone(f"leg{'R' if sd < 0 else 'L'}{i}", "body0", [sd * 11, 4, zz], [b.c([sd * 11 - (6 if sd < 0 else 0), 2, zz], [6, 2, 2], L["groove"]), b.c([sd * 17 - (1 if sd < 0 else 1), 0, zz], [2, 3, 2], L["base"])])
    walk = {"loop": True, "animation_length": 0.9, "bones": {}}
    for i in range(6):
        for nm, ph, sd in (("R", 0.0, -1), ("L", 0.5, 1)):
            walk["bones"][f"leg{nm}{i}"] = {"rotation": K_(0.9, lambda p, i=i, ph=ph, sd=sd: (0, 24 * S_(p + i / 6 + ph), sd * 10 * max(0, S_(p + i / 6 + ph + 0.25))))}
    for nm, ph in (("R", 0.0), ("L", 0.4)): walk["bones"]["antenna" + nm] = {"rotation": K_(0.9, lambda p, ph=ph: (6 * S_(p + ph), 14 * S_(p + ph), 0))}
    att = {"body0": {"rotation": K_(1.2, lambda p: (-10 * math.sin(math.pi * p), 0, 0))}}
    pre = f"animation.qol_tri_{k}."
    return b.done({pre + "walk": walk, pre + "attack": {"loop": True, "animation_length": 1.2, "bones": att}}, "trilobite_" + k)

# ------------------------------------------------------------------------------------------------ ANOMALOCARIS
ANO = {
 "a": dict(title="A  Burning hunter", body=(176, 76, 40), belly=(228, 180, 128), fin=(214, 112, 52), edge=(110, 30, 24), eye=(34, 30, 40), crest=False, glow=None, segs=7),
 "b": dict(title="B  Armoured, crested", body=(62, 92, 92), belly=(184, 188, 160), fin=(96, 140, 128), edge=(28, 50, 56), eye=(214, 130, 24), crest=True, glow=None, segs=6),
 "c": dict(title="C  Abyssal: long, dark, lights", body=(40, 30, 62), belly=(92, 70, 112), fin=(78, 52, 118), edge=(20, 14, 34), eye=(176, 20, 40), crest=False, glow=(96, 244, 226), segs=9),
}
def fin(b, L, sd, x, y, z, span, depth):
    """a broad swept flap: three overlapping plates, dark along the leading edge and tip"""
    out = []; w = max(2, round(span / 3))
    for i, (d, sw) in enumerate(((depth + 4, 0), (depth + 2, 2.0), (depth - 1, 5.0))):
        wx = x + sd * i * w - (w if sd < 0 else 0)
        out += [b.c([wx, y - 0.5 + i * 0.05, z + sw], [w, 1, max(2, d)], L["fin"], grain=10), b.c([wx, y - 0.3, z + sw - 1], [w, 1, 1], L["edge"])]
    out.append(b.c([x + sd * 3 * w - (2 if sd < 0 else 0), y - 0.4, z + 7], [2, 1, max(2, depth - 4)], L["edge"]))
    return out
def anomalocaris(k, L):
    b = B("anomalocaris_" + k, 512, ord(k) * 911); body, belly = L["body"], L["belly"]; Y = 30
    head = [b.c([-9, Y - 5, -22], [18, 10, 15], body), b.c([-7, Y + 5, -20], [14, 2, 11], A.dk(body, 0.7)), b.c([-7, Y - 7, -20], [14, 2, 12], belly), b.c([-5, Y - 4, -25], [10, 7, 3], body)]
    head += [b.c([-4, Y - 9, -18], [8, 2, 8], (110, 30, 30))] + [b.c([x, Y - 11, z], [1, 3, 1], TOOTH, grain=8) for x, z in ((-4, -15), (3, -15), (-2.5, -17.5), (1.5, -17.5), (-2.5, -12), (1.5, -12), (-0.5, -18.5), (-0.5, -11))]   # ring mouth
    for sd in (-1, 1):
        head += [b.c([sd * 9 - (4 if sd < 0 else 0), Y + 2, -18], [4, 3, 3], body), b.c([sd * 15 - 4, Y + 1, -21], [8, 8, 8], L["eye"], grain=6), b.c([sd * 17 - 1, Y + 6, -21.6], [2, 2, 1], (240, 240, 240), grain=3)]
    if L["crest"]: head += [b.c([-1, Y + 7, -20 + i * 3], [2, 5 - i, 2], L["edge"]) for i in range(4)] + [b.c([sx, Y + 3, -24], [3, 3, 4], A.dk(body, 0.6)) for sx in (-8, 5)]
    b.bone("body0", None, [0, Y, -7], head)
    for sd in (-1, 1):
        nm = sd_nm(sd); x = sd * 4; piv = (x, Y - 2, -23)
        par = f"claw{nm}"; b.bone(par, "body0", list(piv))   # one bone, its pieces side by side: chained pieces were turned twice and came apart
        pts = [piv, (x * 1.2, Y - 1, -31), (x * 1.3, Y - 4, -38), (x * 1.3, Y - 10, -42), (x * 1.2, Y - 15, -41), (x, Y - 18, -37)]
        for i in range(5):
            name = f"claw{i}{nm}"; w = 5 - i if i < 3 else 2
            b.seg(name, par, pts[i], pts[i + 1], w, A.dk(body, 1.1 if i % 2 == 0 else 0.85), L["edge"])
            mid = [(pts[i][t] + pts[i + 1][t]) / 2 for t in range(3)]
            b.bone(f"barb{i}{nm}", par, list(pts[i]), spines(b, mid, (mid[0], mid[1] - 1, mid[2] + 1), 1, 5, TOOTH, (0, -0.4 if i > 1 else -1, 1)) + spines(b, mid, (mid[0], mid[1] - 2, mid[2]), 1, 4, TOOTH, (-sd, -0.4, 0.4)))
    z, par = -7, "body0"; n = L["segs"]
    for i in range(n):
        f = 1 - (i / n) ** 1.6 * 0.72; w, h, d = round(17 * f), round(11 * f), 8
        cubes = [b.c([-w / 2, Y - h / 2, z], [w, h, d + 1], body), b.c([-w / 2 + 1, Y - h / 2 - 1, z + 0.5], [w - 2, 1, d], belly), b.c([-w / 2 + 2, Y + h / 2 - 0.3, z + 1], [w - 4, 1, d - 1], A.dk(body, 0.68))]
        if L["crest"]: cubes += [b.c([-1, Y + h / 2, z + 2], [2, max(1, 4 - i // 2), 4], L["edge"])]
        if L["glow"]: cubes += [b.c([sx, Y - 0.5, z + 2.5], [1, 2, 2], L["glow"], grain=4) for sx in (-w / 2 - 0.7, w / 2 - 0.3)]
        b.bone(f"ring{i}", par, [0, Y, z], cubes); par = f"ring{i}"
        for sd in (-1, 1):
            nm = sd_nm(sd)
            b.bone(f"finlow{i}{nm}", f"ring{i}", [sd * w / 2, Y - h / 4, z + 1], fin(b, L, sd, sd * w / 2, Y - h / 4, z + 1, 21 * f, 6), [0, 0, -sd * 14])   # big side pair
            b.bone(f"finup{i}{nm}", f"ring{i}", [sd * w / 3, Y + h / 2, z + 3], fin(b, L, sd, sd * w / 3, Y + h / 2, z + 3, 11 * f, 5), [0, 0, sd * 34])      # small upper pair
        z += d
    fan = []
    for sd in (-1, 1):
        for j, (ang, ln) in enumerate(((10, 16), (30, 14), (52, 11))):
            fan += [b.c([sd * (1 + i * math.tan(math.radians(ang)) * 3) - 1.5, Y + 0.5 * j - 0.5, z + i * 3], [3, 1, 4], L["fin"] if i * 3 < ln - 4 else L["edge"]) for i in range(ln // 3 + 1)]
    b.bone("tailfan", par, [0, Y, z], fan)
    def swim(T, amp, finamp, lag):
        bones = {f"ring{i}": {"rotation": K_(T, lambda p, i=i: (amp * (0.4 + i / n) * S_(p - i * 0.11), 0, 0), 32)} for i in range(n)}
        for i in range(n):
            for sd in (-1, 1):
                bones[f"finlow{i}{sd_nm(sd)}"] = {"rotation": K_(T, lambda p, i=i, sd=sd: (0, 0, sd * finamp * S_(p - i * lag)), 32)}
                bones[f"finup{i}{sd_nm(sd)}"] = {"rotation": K_(T, lambda p, i=i, sd=sd: (0, 0, sd * finamp * 0.6 * S_(p - i * lag - 0.25)), 32)}
        bones["tailfan"] = {"rotation": K_(T, lambda p: (amp * 1.8 * S_(p - n * 0.11), 0, 0), 32)}
        return bones
    walk = {"loop": True, "animation_length": 1.2, "bones": swim(1.2, 6, 24, 0.1)}
    walk["bones"]["body0"] = {"position": K_(1.2, lambda p: (0, 1.2 * S_(p), 0))}
    boost = {"loop": True, "animation_length": 0.7, "bones": swim(0.7, 11, 52, 0.04)}
    base = f"animation.qol_ano_{k}."
    # the preview adds "walk" and "attack" together, so the boost only holds what is on top of the swim
    for name in list(boost["bones"]): pass
    for sd in (-1, 1):
        nm = sd_nm(sd)
        boost["bones"][f"claw{nm}"] = {"rotation": K_(0.7, lambda p: (38 * math.sin(math.pi * p), 0, 0))}
    return b.done({base + "walk": walk, base + "attack": boost}, "anomalocaris_" + k)

def arthro(name, table, fn, heads, label, manpos, **kw):
    sheet([V(fn(k, L)) for k, L in table.items()], [L["title"] for L in table.values()], os.path.join(IMG, name + ".gif"), heads, label, manpos, **kw)
JOBS = {
 "mantis_heads": mantis_heads,
 "amblypygid": lambda: arthro("amblypygid_options", AMB, amblypygid, ("arm", "upper", "fore", "barbs", "claw", "hand", "fing", "jaw"), "grabbing", (-66, -10), yaw=34, cview=(20, 48), still=30),
 "uropygid": lambda: arthro("uropygid_options", URO, uropygid, ("arm", "upper", "forearm", "barbs", "hand", "fixed", "mov", "jaw"), "crushing + poison shot", (-52, -30), yaw=58, cview=(18, 44), still=36),
 "trilobite": lambda: arthro("trilobite_options", TRI, trilobite, ("body",), "rearing", (-34, -6), yaw=40, cview=(0, 68), still=4),
 "anomalocaris": lambda: arthro("anomalocaris_options", ANO, anomalocaris, ("body0", "claw", "barb"), "boost", (-50, -20), yaw=52, cview=(68, 2), still=10),
}
if __name__ == "__main__":
    for job in sys.argv[1:] or list(JOBS): JOBS[job]()
