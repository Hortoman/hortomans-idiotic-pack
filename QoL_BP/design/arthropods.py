#!/usr/bin/env python3
"""Design round (2026-12-26): three queens rebuilt from HIS model and three giant solifuges. Preview only, nothing here is in the pack.
Run from QoL_BP: python3 design/arthropods.py -> images/queen_options.gif, images/solifuge_options.gif, design/arthropods/*.mobspec.json"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import ants as A
from make_mobs import Mob, faces
from kangaroo_preview import Rm, at

def skin(s, col, seed, band=0, grain=18):
    """mottled, shaded chitin: speckle, dark edges, pale pores, optional dark bands running across the body"""
    w, h, d = (max(1, math.ceil(v)) for v in s); rnd = random.Random(seed); out = []
    for face, fw, fh, lift in (("top", w, d, 1.08), ("front", w, h, 1.0), ("back", w, h, 0.86), ("left", d, h, 0.94), ("right", d, h, 0.94), ("bottom", w, d, 0.66)):
        pal, rows = {}, []
        for j in range(fh):
            row = ""
            for i in range(fw):
                k = lift * (1 + rnd.randint(-grain, grain) / 100)
                if (i in (0, fw - 1) and fw > 2) or (j in (0, fh - 1) and fh > 2): k *= 0.72
                if band and ((j if face in ("top", "bottom") else i) % band) >= band - 2: k *= 0.55
                if rnd.random() < 0.035: k *= 1.45
                q = max(0, min(25, int(k * 14))); ch = chr(65 + q); pal[ch] = A.dk(col, q / 14); row += ch
            rows.append(row)
        out.append(dict(face=face, rows=rows, pal=pal))
    return out

class B:
    def __init__(self, name, tex, seed): self.m = Mob(name, tex, tex, seed); self.rest = {}; self.n = seed
    def c(self, o, s, col, band=0, grain=18):
        self.n += 1; return A.cube(o, s, col, skin(s, col, self.n, band, grain))
    def bone(self, name, parent, pivot, cubes=(), rot=None):
        self.m.bone(name, parent, [round(v, 2) for v in pivot], list(cubes))
        if rot: self.rest[name] = rot
    def grow(self, name, K, about):   # repaint a bone's cubes K times bigger about a point
        x = next(v for v in self.m.bones if v["name"] == name); x["pivot"] = [round(about[i] + (x["pivot"][i] - about[i]) * K, 2) for i in range(3)]
        for c in x["cubes"]:
            o = [about[i] + (c["o"][i] - about[i]) * K for i in range(3)]; sz = [max(1, round(v * K)) for v in c["s"]]
            w, h, d = sz; u, v = self.m.sheet.alloc(2 * (w + d), h + d)
            F = faces(u, v, w, h, d)
            tone = self.tone(c)
            c["o"], c["s"], c["uv"] = [round(a, 2) for a in o], sz, [u, v]
            for ov in skin(sz, tone, self.n): self.m.overlay(F, ov)
            self.n += 1
    def tone(self, c):   # the average colour of a painted cube
        w, h, d = (max(1, math.ceil(v)) for v in c["s"]); u, v = c["uv"]; px = self.m.sheet.im.crop((u + d, v + d, u + d + w, v + d + h)).convert("RGB")
        data = [px.getpixel((i, j)) for i in range(px.width) for j in range(px.height)]; return tuple(int(sum(p[i] for p in data) / len(data)) for i in range(3))
    def seg(self, name, parent, p0, p1, w, col, joint=None, hair=None, spine=None):
        v = np.array(p1, float) - np.array(p0, float); n = float(np.linalg.norm(v)); v /= n
        rot = [round(-math.degrees(math.asin(max(-1, min(1, -v[2])))), 1), 0, round(-math.degrees(math.atan2(v[0], -v[1])), 1)]
        x, y, z = p0; ln = max(1, round(n))
        cubes = [self.c([x - w / 2, y - ln - w * 0.2, z - w / 2], [w, ln + round(w * 0.4), w], col, grain=22)]
        if joint: cubes.append(self.c([x - w / 2 - 0.5, y - w * 0.5, z - w / 2 - 0.5], [w + 1, w, w + 1], joint))
        for k in range(2, ln - 1, 3):
            if hair: cubes += [self.c([x + (w / 2 if (k // 3) % 2 else -w / 2 - 3), y - k, z - 0.5], [3, 1, 1], hair), self.c([x - 0.5, y - k - 1, z + w / 2], [1, 1, 2], hair)]
            if spine: cubes.append(self.c([x - 0.5, y - k, z - w / 2 - 2], [1, 1, 2], spine))
        self.bone(name, parent, p0, cubes, rot)
    def done(self, anims, fname):
        geo = A.geometry(self.m, self.rest)
        for b in self.m.bones:
            for c in b["cubes"]:
                w, h, d = (math.ceil(v) for v in c["s"]); assert c["uv"][0] + 2 * (w + d) <= self.m.tw and c["uv"][1] + h + d <= self.m.th, "texture too small: " + fname
        s = self.m.spec({}, 1.0, dict(health=60, damage=8, speed=0.3, move="walk")); s["files"]["geometry"] = geo; s["files"]["animation"] = {"format_version": "1.8.0", "animations": anims}
        p = os.path.join(H, "design", "arthropods", fname + ".mobspec.json"); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(s, open(p, "w")); return p

TOOTH, BLACK = (236, 222, 184), (24, 16, 14)
# ------------------------------------------------------------------------------------------------ SOLIFUGE
SOLI = {
 "a": dict(title="A  Camel spider: sand, rust head", body=(178, 134, 78), head=(188, 108, 48), leg=(170, 122, 70), joint=(96, 58, 32), jaw=(150, 68, 28), hair=(232, 208, 158), belly=(196, 160, 106), J=1.0, stance=0, gut=1.0),
 "b": dict(title="B  Night stalker: black, huge red jaws", body=(52, 40, 34), head=(70, 36, 26), leg=(62, 44, 34), joint=(150, 66, 30), jaw=(130, 30, 18), hair=(150, 112, 72), belly=(70, 52, 40), J=1.28, stance=-2, gut=1.18),
 "c": dict(title="C  Bone runner: pale, long-legged", body=(216, 200, 166), head=(208, 166, 112), leg=(204, 180, 138), joint=(120, 76, 46), jaw=(186, 92, 34), hair=(248, 240, 216), belly=(226, 214, 186), J=1.12, stance=5, gut=0.85),
}
def solifuge(k, L, shape_seed=None):
    b = B("solifuge_" + k, 512, ord(shape_seed or k) * 101); J = L["J"]; up = L["stance"]; y = 14 + up
    b.bone("body0", None, [0, y + 4, 0], [b.c([-7, y - 2, -6], [14, 10, 13], L["body"]), b.c([-5, y + 8, -4], [10, 2, 9], L["body"])])
    head = [b.c([-9, y - 1, -18], [18, 11, 12], L["head"]), b.c([-7, y + 10, -17], [14, 2, 10], L["head"]), b.c([-4, y + 12, -18], [8, 2, 4], A.dk(L["head"], 0.6))]
    for sx in (-5, 1): head += [b.c([sx, y + 12, -21], [4, 4, 3], BLACK, grain=2), A.cube([sx + 2, y + 14, -21.4], [1, 1, 1], (255, 255, 255))]
    head += [b.c([sx, y + 11, z], [1, 4, 1], L["hair"]) for sx, z in ((-8.5, -14), (-8, -8), (7.5, -13), (7, -7))]
    head += [b.c([-6, y - 3, -19], [12, 3, 4], (120, 24, 24))]   # wet mouth behind the jaws
    b.bone("head", "body0", [0, y + 4, -6], head)
    # ---- chelicerae: two swollen bulbs side by side, each a vertical vice: fixed upper fang + movable lower fang, both toothed
    w, h, d = round(8 * J), round(11 * J), round(11 * J)
    for sd, nm in ((-1, "R"), (1, "L")):
        cx = sd * (w / 2 + 2); z0 = -18 - d; y0 = y - 1; dark = A.dk(L["jaw"], 0.62)
        bulb = [b.c([cx - w / 2, y0 + 1, z0 + 1], [w, h - 2, d], L["jaw"]), b.c([cx - w / 2 + 1, y0, z0], [w - 2, h, d - 1], L["jaw"]), b.c([cx - w / 2 - 1, y0 + 2, z0 + 3], [w + 2, h - 5, d - 5], L["jaw"]),
                b.c([cx - w / 2 + 2, y0 + h, z0 + 2], [w - 4, 2, d - 3], A.dk(L["jaw"], 1.15)), b.c([cx - 0.5, y0 + h + 1.5, z0 + 2], [1, 1, d - 4], dark)]
        bulb += [b.c([cx + hx, y0 + h + 1, z0 + hz], [1, 4, 1], L["hair"]) for hx, hz in ((-2.5, 3), (2, 6), (-1.5, 9))]
        bulb += [b.c([cx + w / 2 + 1 if sd > 0 else cx - w / 2 - 4, y0 + hy, z0 + hz], [3, 1, 1], L["hair"]) for hy, hz in ((3, 4), (6, 7), (4, 9))]
        b.bone("jaw" + nm, "head", [cx, y + 4, -18], bulb, [0, -sd * 7, 0])
        fw = max(3, round(4 * J)); a, c = round(6 * J), round(5 * J)
        for up_, tag, open_, bend in ((1, "U", -17, 19), (-1, "L", 25, -22)):   # upper (fixed) finger and lower (moving) finger, each a hook of three joints
            base = y0 + h - 4 if up_ > 0 else y0 + 2
            root = [cx, base, z0 + 1]
            t1 = [b.c([cx - fw / 2, base - 2, z0 - a], [fw, 5, a + 2], L["jaw"])]
            t1 += [b.c([cx - 0.5, base - up_ * 2 - (3 if up_ > 0 else 0) if i % 2 == 0 else base - up_ * 2 - (2 if up_ > 0 else 0), z0 - 1.5 - i * 2.4], [1, 3 if i % 2 == 0 else 2, 1], TOOTH, grain=8) if up_ > 0 else
                   b.c([cx - 0.5, base + 3, z0 - 2.7 - i * 2.4], [1, 3 if i % 2 == 0 else 2, 1], TOOTH, grain=8) for i in range(int((a - 1) // 2.4) + 1)]
            b.bone("fang" + tag + nm, "jaw" + nm, root, t1, [open_, 0, 0])
            z1 = z0 - a
            t2 = [b.c([cx - fw / 2 + 0.5, base - 1.5, z1 - c], [fw - 1, 4, c + 1], dark), b.c([cx - 0.5, base - up_ * 1.5 - (3 if up_ > 0 else -1), z1 - 2.5], [1, 3, 1], TOOTH, grain=8),
                  b.c([cx - 0.5, base - up_ * 1.5 - (2 if up_ > 0 else -1), z1 - 4.8], [1, 2, 1], TOOTH, grain=8)]
            b.bone("hook" + tag + nm, "fang" + tag + nm, [cx, base + 0.5, z1], t2, [bend, 0, 0])
            z2 = z1 - c
            b.bone("tip" + tag + nm, "hook" + tag + nm, [cx, base + 0.5, z2], [b.c([cx - 1, base - 0.5, z2 - 4], [2, 2, 5], BLACK, grain=6)], [bend * 1.3, 0, 0])
    # ---- pedipalps: the "fifth pair of legs", held out in front with sticky pads
    for sd, nm in ((-1, "R"), (1, "L")):
        a = (sd * 9, y + 2, -12); e = (sd * 18, y + 11 + up * 0.3, -24); f = (sd * 17, 6, -40)
        b.bone("palp" + nm, "body0", a)
        b.seg("palpA" + nm, "palp" + nm, a, e, 3, L["leg"], L["joint"], L["hair"]); b.seg("palpB" + nm, "palp" + nm, e, f, 3, L["leg"], L["joint"], L["hair"])
        b.bone("pad" + nm, "palp" + nm, f, [b.c([f[0] - 2, f[1] - 2, f[2] - 3], [4, 4, 4], L["joint"])])
    # ---- eight legs: knees above the back, the rear pair longest
    n = 0
    for hz, kx, kz, ax, az, fx, fz, ky in ((-4, 17, -13, 22, -18, 24, -24, 26), (-1, 20, -3, 27, -3, 30, -4, 27), (2, 20, 8, 27, 12, 30, 16, 27), (5, 18, 20, 25, 31, 28, 40, 30)):
        for sd in (-1, 1):
            hip = (sd * 7, y + 1, hz); knee = (sd * (kx + up * 0.3), ky + up, kz); ank = (sd * (ax + up * 0.4), 7, az); foot = (sd * (fx + up * 0.5), 1, fz)
            b.bone(f"leg{n}", "body0", hip)
            b.seg(f"femur{n}", f"leg{n}", hip, knee, 4, L["leg"], L["joint"], L["hair"]); b.seg(f"tibia{n}", f"leg{n}", knee, ank, 3, L["leg"], L["joint"], L["hair"]); b.seg(f"tarsus{n}", f"leg{n}", ank, foot, 2, L["joint"])
            n += 1
    # ---- abdomen: soft, hairy, banded
    z = 7; par = "body0"
    for i, (w_, h_, d_) in enumerate(((12, 9, 6), (17, 13, 9), (18, 14, 9), (14, 11, 7), (8, 7, 5))):
        g = L["gut"]; w_, h_ = round(w_ * g), round(h_ * g); yc = y + 4 - i * 0.6
        cubes = [b.c([-w_ / 2, yc - h_ / 2, z], [w_, h_, d_], L["belly"]), b.c([-w_ / 2 + 2, yc + h_ / 2 - 0.5, z + 0.5], [w_ - 4, 1, d_ - 1], A.dk(L["body"], 0.62))]
        rnd = random.Random(i * 7 + ord(shape_seed or k))
        cubes += [b.c([rnd.uniform(-w_ / 2, w_ / 2 - 1), yc + h_ / 2, z + rnd.uniform(0, d_ - 1)], [1, rnd.choice((2, 3, 4)), 1], L["hair"]) for _ in range(5)]
        cubes += [b.c([sx, yc + rnd.uniform(-h_ / 3, h_ / 3), z + rnd.uniform(0, d_ - 1)], [3, 1, 1], L["hair"]) for sx in (-w_ / 2 - 3, w_ / 2) for _ in range(2)]
        b.bone(f"ring{i}", par, [0, yc, z], cubes, [-3, 0, 0] if i else [4, 0, 0]); par = f"ring{i}"; z += d_
    walk = A.walk(8, 20, 0.45, 4, False)
    walk["bones"].update({"ring0": {"rotation": A.keys(0.45, lambda p: (3 * A.S_(2 * p), 0, 0))}, "head": {"rotation": A.keys(0.45, lambda p: (2 * A.S_(2 * p), 0, 0))}})
    T = 1.0; o = lambda p: abs(math.sin(math.pi * p))    # chewing attack: the two vices take turns, one closes every half second (= one bite)
    att = {}
    for nm, ph in (("R", 0.0), ("L", 0.5)):
        att["fangU" + nm] = {"rotation": A.keys(T, lambda p, ph=ph: (-24 * o(p + ph) + 8 * (1 - o(p + ph)), 0, 0))}
        att["fangL" + nm] = {"rotation": A.keys(T, lambda p, ph=ph: (26 * o(p + ph) - 16 * (1 - o(p + ph)), 0, 0))}
        att["jaw" + nm] = {"position": A.keys(T, lambda p, ph=ph: (0, 0, -3 * o(p + ph)))}
    att["head"] = {"rotation": A.keys(T, lambda p: (7 * A.S_(p), 0, 0))}
    return b.done({f"animation.qol_solifuge_{k}.walk": walk, f"animation.qol_solifuge_{k}.attack": {"loop": True, "animation_length": T, "bones": att}}, "solifuge_" + k)

# ------------------------------------------------------------------------------------------------ QUEEN (his model is the skeleton of all three)
FIRE = A.VARIANTS["a"]
QUEENS = {"1": dict(title="1  Your model, fire-ant skin", legs=False, gut=1.0), "2": dict(title="2  Your model standing on six legs", legs=True, gut=1.0), "3": dict(title="3  Your model, bloated with eggs", legs=False, gut=1.38)}
def queen(k, L):
    g = json.load(open(os.path.join(H, "design", "ants", "queen_original.geo.json")))["minecraft:geometry"][0]
    b = B("queen_" + k, 512, int(k) * 211); P = FIRE; S, hi, J, leg = P["skin"], P["hi"], P["joint"], P["leg"]; up = 9 if L["legs"] else 0
    for bn in g["bones"]:
        n = bn["name"]; cubes = []; piv = [bn["pivot"][0], bn["pivot"][1] + up, bn["pivot"][2]]
        rear = n.startswith("body"); gut = L["gut"] if n.startswith("body_segment") else 1.0
        for c in bn.get("cubes", []):
            o = [c["origin"][0], c["origin"][1] + up, c["origin"][2]]; s = list(c["size"])
            if gut > 1: nw, nh = round(s[0] * gut), round(s[1] * gut * 0.95); o[0] = -nw / 2; s[0], s[1] = nw, nh
            col = J if n == "jaw" else (leg if n.startswith("arm") else S)
            cubes.append(b.c(o, s, col, band=7 if rear and s[2] > 9 else 0))
            if rear and s[2] >= 10:   # round the plates off: a wider waist and a domed back over his box
                cubes.append(b.c([o[0] - 2, o[1] + 2, o[2] + 1.5], [s[0] + 4, s[1] - 5, s[2] - 4], col, band=7))
                cubes.append(b.c([o[0] + 1, o[1] + s[1] - 1, o[2] + 1.5], [s[0] - 2, 2, s[2] - 4], col))
            if rear and s[2] >= 10:
                cubes.append(b.c([o[0] - 0.5, o[1] + 0.5, o[2] + s[2] - 2], [s[0] + 1, s[1], 2], J))
                cubes.append(b.c([o[0] + 3, o[1] + s[1] + 0.5, o[2] + 2], [s[0] - 6, 1, s[2] - 6], hi))
                if L["gut"] > 1:                                                                  # egg clusters bursting through the flanks
                    rnd = random.Random(int(s[2] * s[0]))
                    for sx in (o[0] - 3.5, o[0] + s[0] + 0.5):
                        cubes += [b.c([sx, o[1] + rnd.uniform(1, s[1] - 5), o[2] + rnd.uniform(0, s[2] - 4)], [3, 3, 3], (255, rnd.randint(188, 222), 96), grain=10) for _ in range(4)]
                else: cubes += [b.c([x, o[1] + s[1] + 1, o[2] + z], [1, 3, 2], J) for x in (-3, 2) for z in (2, 7)]
            if n.startswith("arm_lower"):                                                          # hooked hands and a row of spurs
                cubes += [b.c([o[0] - 0.5, o[1] - 3, o[2] - 3], [3, 4, 5], J), b.c([o[0], o[1] - 4, o[2] - 6], [2, 2, 4], BLACK)]
                cubes += [b.c([o[0] + 0.5, o[1] + i, o[2] - 2], [1, 1, 2], BLACK) for i in (3, 6, 9)]
            elif n.startswith("arm"): cubes.append(b.c([o[0] - 0.5, o[1] + s[1] - 3, o[2] - 0.5], [s[0] + 1, 3, s[2] + 1], J))
            if n == "torso" and s[1] <= 4: cubes += [b.c([sx, o[1] + s[1], o[2] + 1], [2, 4, 2], J) for sx in (o[0], o[0] + s[0] - 2)]
            if n == "head":
                for ex in (o[0] - 1, o[0] + s[0] - 2): cubes += [b.c([ex, o[1] + 1.5, o[2] - 0.5], [3, 3, 4], BLACK, grain=4), A.cube([ex + 1, o[1] + 3, o[2] - 0.8], [1, 1, 1], (255, 170, 60))]
                cubes += [b.c([x, o[1] - 0.5, o[2] - 0.5], [1, 2, 1], TOOTH, grain=6) for x in (-3, -1, 1, 2.5)]
            if n == "jaw": cubes += [b.c([x, o[1] + s[1] - 0.5, o[2] - 0.3], [1, 2 if i % 2 else 3, 1], TOOTH, grain=6) for i, x in enumerate((-3.5, -2, 1, 2.5))]
        r = bn.get("rotation")
        b.bone(n, bn.get("parent"), piv, cubes, [r[0], r[1], -r[2]] if r else None)
        if n == "head": b.rest["head"] = [-34, 0, 0]   # lift her face so it looks at you, not at the floor
    hy = 37.5 + up
    for sd, nm in ((-1, "R"), (1, "L")):   # side mandibles: long serrated sickles that close in front of her mouth
        x = sd * 5
        b.bone("mand" + nm, "head", [x, hy, -24], [b.c([x - 1.5, hy - 2, -31], [3, 3, 8], J), b.c([x - 1 - sd * 2, hy - 1.5, -35], [2, 2, 5], A.dk(J, 0.7)), b.c([x - 0.5 - sd * 4.5, hy - 1.5, -36], [3, 2, 2], BLACK)]
               + [b.c([x - sd * 2.5 - 0.5, hy - 1.5, z], [1, 1, 1], TOOTH) for z in (-30, -27.5)], [0, -sd * 8, 0])
        a0 = (sd * 3, hy + 5, -25); a1 = (sd * 11, hy + 15, -30); a2 = (sd * 14, hy + 9, -42)
        b.bone("antenna" + nm, "head", a0); b.seg("scape" + nm, "antenna" + nm, a0, a1, 1, leg); b.seg("whip" + nm, "antenna" + nm, a1, a2, 1, J)
    head_at = next(x for x in b.m.bones if x["name"] == "head")["pivot"]
    for part in ("head", "jaw", "mandR", "mandL"): b.grow(part, 1.35, head_at)
    last = "body_segment4"; b.bone("sting", last, [0, 4 + up, 28], [b.c([-2, 2 + up, 27], [4, 4, 4], J), b.c([-1, 3 + up, 31], [2, 2, 5], BLACK)])
    if L["legs"]:
        n = 0
        for hz, kz, fz in ((-18, -24, -30), (-4, -2, 0), (8, 16, 24)):
            for sd in (-1, 1):
                hip = (sd * 6, 7 + up, hz); knee = (sd * 19, 21 + up, kz); ank = (sd * 24, 8, fz); foot = (sd * 26, 1, fz - 1)
                b.bone(f"leg{n}", "body", hip); b.seg(f"femur{n}", f"leg{n}", hip, knee, 4, leg, J, spine=BLACK); b.seg(f"tibia{n}", f"leg{n}", knee, ank, 3, leg, J, spine=BLACK); b.seg(f"tarsus{n}", f"leg{n}", ank, foot, 2, J); n += 1
    T = 2.6; walk = A.walk(6, 14, T, 3, False) if L["legs"] else {"loop": True, "animation_length": T, "bones": {}}
    walk["bones"].update({"body_segment2": {"position": A.keys(T, lambda p: (0, 0.3 * A.S_(p), 0))}, "body_segment3": {"position": A.keys(T, lambda p: (0, 0.6 * A.S_(p - 0.15), 0))},
                          "body_segment4": {"rotation": A.keys(T, lambda p: (6 * A.S_(p - 0.3), 6 * A.S_(p), 0))}, "head": {"rotation": A.keys(T, lambda p: (3 * A.S_(2 * p), 14 * A.S_(p), 0))},
                          "arm_l": {"rotation": A.keys(T, lambda p: (8 * A.S_(p), 0, 0))}, "arm_r": {"rotation": A.keys(T, lambda p: (-8 * A.S_(p), 0, 0))},
                          "mandR": {"rotation": A.keys(T, lambda p: (0, 8 * max(0, A.S_(3 * p)), 0))}, "mandL": {"rotation": A.keys(T, lambda p: (0, -8 * max(0, A.S_(3 * p)), 0))}})
    T2 = 0.9; o = lambda p: math.sin(math.pi * p)
    att = {"torso": {"rotation": A.keys(T2, lambda p: (8 * o(p), 0, 0))}, "arm_l": {"rotation": A.keys(T2, lambda p: (-95 * o(p), 0, 0))}, "arm_r": {"rotation": A.keys(T2, lambda p: (-95 * o(p), 0, 0))},
           "jaw": {"rotation": A.keys(T2, lambda p: (34 * o(p), 0, 0))}, "mandR": {"rotation": A.keys(T2, lambda p: (0, 34 * o(p), 0))}, "mandL": {"rotation": A.keys(T2, lambda p: (0, -34 * o(p), 0))}}
    return b.done({f"animation.qol_queen_{k}.walk": walk, f"animation.qol_queen_{k}.attack": {"loop": True, "animation_length": T2, "bones": att}}, "queen_" + k)

# ------------------------------------------------------------------------------------------------ preview
class V(A.Ant):
    def pose(self, names, t, yaw, pitch, only=None):
        M = {}
        def mat(name):
            if name not in M:
                b = self.bones[name]; rot = np.array(b.get("rotation", [0, 0, 0]), float); pos = np.zeros(3)
                for n in names:
                    a = self.anims[n]; tr = a["bones"].get(name, {}); rot = rot + at(tr.get("rotation"), t, a["animation_length"]); pos = pos + at(tr.get("position"), t, a["animation_length"])
                R = Rm(*rot); pv = np.array(b["pivot"], float); T = pv - R @ pv + pos
                if "parent" in b: PR, PT = mat(b["parent"]); R, T = PR @ R, PR @ T + PT
                M[name] = (R, T)
            return M[name]
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); Vm = Rm(pitch, 0, 0) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); out = []
        for name, pts, n, col in self.quads:
            if only and not name.startswith(only): continue
            R, T = mat(name); nn = Vm @ R @ n
            if nn[2] >= 0: continue
            p = (Vm @ (R @ pts.T + T[:, None])).T
            light = 0.62 + 0.55 * max(0, float(nn @ np.array([0.35, 0.65, -0.67])))
            out.append((p[:, 2].mean(), p[:, :2], tuple(min(255, int(v * light)) for v in col)))
        return out, Vm
def man(Vm, x, z):   # a player-sized figure (1.8 blocks) for scale
    out = []
    for o, s, col in (((-4, 0, -2), (4, 12, 4), (52, 58, 130)), ((0, 0, -2), (4, 12, 4), (52, 58, 130)), ((-4, 12, -2), (8, 12, 4), (30, 150, 150)), ((-8, 12, -2), (4, 12, 4), (196, 146, 110)), ((4, 12, -2), (4, 12, 4), (196, 146, 110)), ((-4, 24, -4), (8, 8, 8), (196, 146, 110))):
        o = np.array(o, float) + (x, 0, z); sx, sy, sz = s
        for p0, du, dv, n in (((sx, sy, 0), (-sx, 0, 0), (0, -sy, 0), (0, 0, -1)), ((0, sy, sz), (sx, 0, 0), (0, -sy, 0), (0, 0, 1)), ((sx, sy, sz), (0, 0, -sz), (0, -sy, 0), (1, 0, 0)), ((0, sy, 0), (0, 0, sz), (0, -sy, 0), (-1, 0, 0)), ((sx, sy, sz), (-sx, 0, 0), (0, 0, -sz), (0, 1, 0))):
            nn = Vm @ np.array(n, float)
            if nn[2] >= 0: continue
            q = o + p0; p = (Vm @ np.array([q, q + du, q + np.add(du, dv), q + dv]).T).T
            light = 0.62 + 0.55 * max(0, float(nn @ np.array([0.35, 0.65, -0.67]))); out.append((p[:, 2].mean(), p[:, :2], tuple(min(255, int(v * light)) for v in col)))
    return out
def bounds(polys):
    a = np.concatenate([p for _, p, _ in polys]); return a.min(axis=0), a.max(axis=0)
def paint(polys, W, Hh, S, mid, floor):
    im = Image.new("RGB", (W, Hh), (152, 188, 212)); d = ImageDraw.Draw(im); d.rectangle([0, Hh * 0.55, W, Hh], fill=(176, 146, 100))
    for _, p, col in sorted(polys, key=lambda q: -q[0]): d.polygon([(W / 2 - (x - mid) * S, Hh - 30 - (y - floor) * S) for x, y in p], fill=col, outline=col)
    return im
def sheet(models, titles, out, head_parts, attack_label, manpos, extra=(), still=26, yaw=48, cview=(30, 14), shots=()):
    W, Hh, Hc = 560, 430, 470; font = ImageFont.load_default(size=19)
    def fit(polys_list, w, h):
        lo = np.min([bounds(p)[0] for p in polys_list], axis=0); hi = np.max([bounds(p)[1] for p in polys_list], axis=0)
        return min((w - 30) / (hi[0] - lo[0]), (h - 74) / (hi[1] - lo[1])), (lo[0] + hi[0]) / 2, lo[1]
    def full(m, names, t):
        polys, Vm = m.pose(names, t, yaw, 20); return polys + man(Vm, *manpos)
    def close(m, names, t): return m.pose(names, t, cview[0], cview[1], head_parts)[0]
    fits = [fit([full(m, ["walk"], 0) for m in models], W, Hh)] * 3
    cfit = fit([close(m, ["attack"], t) for m in models for t in (0.0, 0.3, 0.45, 0.6)], W, Hc - 40)
    frames = []
    plan = [(["walk"], "walking", i * 0.06) for i in range(20)] + [(["walk", "attack"], attack_label, i * 0.06) for i in range(24)]
    for names, label, n in extra: plan += [(names, label, i * 0.05) for i in range(n)]
    for names, label, t in plan:
        im = Image.new("RGB", (W * 3, Hh + Hc + 40), (24, 20, 24)); d = ImageDraw.Draw(im)
        for i, m in enumerate(models):
            S, mid, floor = fits[i]; top = paint(full(m, names, t), W, Hh, S, mid, floor); ImageDraw.Draw(top).text((10, 8), label, fill=(30, 20, 20), font=font)
            S2, mid2, floor2 = cfit; bot = paint(close(m, names, t), W, Hc, S2, mid2, floor2); ImageDraw.Draw(bot).text((10, 8), "close up", fill=(30, 20, 20), font=font)
            im.paste(top, (i * W, 40)); im.paste(bot, (i * W, 40 + Hh)); d.text((i * W + 10, 10), titles[i], fill=(240, 240, 240), font=font)
        for x in (W, 2 * W): d.line([x, 0, x, im.height], fill=(24, 20, 24), width=4)
        d.line([0, 40 + Hh, im.width, 40 + Hh], fill=(24, 20, 24), width=4); frames.append(im)
    frames[still].save(out.replace(".gif", "_still.png")); pal = frames[still].quantize(colors=240)
    for i, path in shots: frames[i].save(path)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(out, save_all=True, append_images=q[1:], duration=70, loop=0); print("made", out)
def main():
    img = os.path.join(os.path.dirname(H), "images"); os.makedirs(img, exist_ok=True)
    s = [V(solifuge(k, L)) for k, L in SOLI.items()]
    sheet(s, [L["title"] for L in SOLI.values()], os.path.join(img, "solifuge_options.gif"), ("head", "jaw", "fang", "hook", "tip"), "chewing", (-48, -18))
    q = [V(queen(k, L)) for k, L in QUEENS.items()]
    sheet(q, [L["title"] for L in QUEENS.values()], os.path.join(img, "queen_options.gif"), ("head", "jaw", "mand", "antenna", "scape", "whip"), "attacking", (-44, -24))
if __name__ == "__main__": main()
