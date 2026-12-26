#!/usr/bin/env python3
"""2.24.0 ANTS. One builder for every ant: jointed legs that reach the ground, elbowed antennae, jaws that open, painted plates.
`classic` = his own design repaired (in the pack, via make_ants.py). Run from QoL_BP: python3 design/ants.py -> three better-built variants in images/ant_variants.gif (NOT in the pack).
Angles are written in the GAME's convention (design/pose.py)."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
from make_mobs import Mob
from kangaroo_preview import Model, Rm, at

def dk(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def cube(o, s, col, ov=()): return dict(o=[round(v, 2) for v in o], s=[round(v, 2) for v in s], kw=dict(base=col), overlay=list(ov))
def plates(s, col, hi, lo, step=4):
    """painted shell plates: a bright leading edge and a dark seam every `step` pixels along the body, plus a few glints"""
    w, h, d = (math.ceil(v) for v in s); rnd = random.Random(w * 31 + h * 7 + d); out = []
    def rows(fw, fh, along_x):
        g = []
        for j in range(fh):
            r = ""
            for i in range(fw):
                a = i if along_x else j
                r += "D" if a % step == step - 1 else "L" if a % step == 0 else "L" if rnd.random() < 0.04 else "."
            g.append(r)
        return g
    pal = {"D": lo, "L": hi}
    for face, fw, fh, ax in (("top", w, d, False), ("left", d, h, True), ("right", d, h, True)): out.append(dict(face=face, rows=rows(fw, fh, ax), pal=pal))
    return out

def seg(m, rest, name, parent, p0, p1, w, col, extra=()):   # a box from joint p0 to joint p1
    v = np.array(p1, float) - np.array(p0, float); n = float(np.linalg.norm(v)); v /= n
    rest[name] = [round(-math.degrees(math.asin(max(-1, min(1, -v[2])))), 1), 0, round(-math.degrees(math.atan2(v[0], -v[1])), 1)]
    cubes = [cube([p0[0] - w / 2, p0[1] - n - w * 0.3, p0[2] - w / 2], [w, n + w * 0.6, w], col)]
    for c in extra: cubes.append(cube([p0[0] - w / 2 - 0.25, p0[1] - w * 0.5, p0[2] - w / 2 - 0.25], [w + 0.5, w, w + 0.5], c))
    m.bone(name, parent, list(p0), cubes)

CLASSIC = dict(skin=(34, 30, 32), hi=(78, 64, 58), lo=(14, 12, 14), leg=(46, 38, 38), joint=(122, 82, 48), jaw=(122, 82, 48), eye=(242, 242, 242), egg=(230, 190, 120))
def ant(name, pal, kind, style="classic", tex=128, seed=5):
    """worker (s=1) or soldier (s=2): his proportions (head, thorax, big abdomen behind)."""
    soldier = kind == "soldier"; s = 2 if soldier else 1
    P = pal; S, hi, lo = P["skin"], P["hi"], P["lo"]
    m = Mob(name, tex, tex, seed); rest = {}
    y = 8 * s   # underside of the body
    def plate(o, sz, col=S, step=4): return cube(o, sz, col, plates(sz, col, hi, lo, step))
    m.bone("body0", None, [0, y + s, 0], [plate([-2 * s, y, -3 * s], [4 * s, 4 * s, 7 * s]), cube([-1 * s, y + 0.8 * s, 3.5 * s], [2 * s, 2 * s, 2 * s], P["joint"])])   # thorax + waist
    hw = 12 if soldier else 3; hh = 5 if soldier else 3; hl = 16 if soldier else 8
    hz = -3 * s - hl
    eyes = []
    for face in ("left", "right"): eyes.append(dict(face=face, rows=["WW", "WK"] if face == "left" else ["WW", "KW"], pal={"W": P["eye"], "K": (10, 10, 10)}, dx=(2 if face == "left" else hl - 4), dy=1))
    eyes.append(dict(face="front", rows=["WW" + "." * (2 * hw - 6) + "WW", "WK" + "." * (2 * hw - 6) + "KW"], pal={"W": P["eye"], "K": (10, 10, 10)}, dx=1, dy=1))
    head = [cube([-hw, y - 0.5, hz], [2 * hw, hh * 2, hl], S, plates([2 * hw, hh * 2, hl], S, hi, lo, 5 if soldier else 4) + eyes)]
    if style == "spiky": head += [cube([x, y + hh * 2 - 0.5, hz + hl * 0.5], [s, 3 * s, s], P["jaw"]) for x in (-hw + 0.5, hw - 1.5 * s)]
    if style == "armour": head += [cube([-hw - 0.5, y + hh * 2 - 1.5, hz + 1], [2 * hw + 1, 2, hl * 0.6], hi)]
    m.bone("head", "body0", [0, y + s, -3 * s], head)
    # abdomen: three swelling rings and a sting
    z = 5 * s; rings = ((4, 5, 4), (6, 7, 5), (4, 5, 3))
    abd = []
    for i, (w, h, d) in enumerate(rings):
        abd.append(plate([-w * s / 2, y + 2 * s - h * s / 2 + 0.6 * s, z], [w * s, h * s, d * s], step=max(3, 2 * s)))
        abd.append(cube([-w * s / 2 - 0.2, y + 2 * s - h * s / 2 + 0.4 * s, z + d * s - s * 0.7], [w * s + 0.4, h * s + 0.4, s * 0.7], P["joint"] if style != "classic" else dk(P["joint"], 0.6)))
        z += d * s
    abd.append(cube([-0.5 * s, y + 1.5 * s, z], [s, s, 2.5 * s], P["jaw"]))
    if style == "spiky": abd += [cube([-0.4 * s, y + 5.6 * s, 10 * s + i * 2.5 * s], [0.8 * s, 2 * s, 0.8 * s], P["jaw"]) for i in range(3)]
    m.bone("body1", "body0", [0, y + 2 * s, 5 * s], abd); rest["body1"] = [-12 if style != "armour" else -6, 0, 0]
    # jaws: two-part hooks with teeth
    jl = 14 if soldier else 4
    for sd, nm in ((-1, "jawR"), (1, "jawL")):
        x = sd * (hw * 0.7)
        cubes = [cube([x - s, y - 0.2, hz - jl * 0.7], [2 * s, 1.4 * s, jl * 0.7 + 1], P["jaw"]),
                 cube([x - s - sd * 1.6 * s, y, hz - jl], [2 * s, s, jl * 0.36], dk(P["jaw"], 0.75))]
        cubes += [cube([x - sd * (s + 0.6 * s) - 0.3 * s, y + 0.2, hz - jl * t], [0.6 * s + 0.6, 0.8 * s, 0.8 * s], (236, 228, 206)) for t in (0.25, 0.5)]
        m.bone(nm, "head", [x, y, hz], cubes)
    # antennae: up and forward, then down
    for sd, nm in ((-1, "R"), (1, "L")):
        a = (sd * (hw * 0.5), y + hh * 2 - 1, hz + 3 * s); b = (sd * (hw * 0.5 + 3 * s), y + hh * 2 + 5 * s, hz - 1 * s); c = (sd * (hw * 0.5 + 4.5 * s), y + hh * 2 + 2 * s, hz - 7 * s)
        m.bone(f"antenna{0 if sd < 0 else 1}", "head", list(a), [])
        seg(m, rest, f"scape{nm}", f"antenna{0 if sd < 0 else 1}", a, b, 0.9 * s, P["leg"]); seg(m, rest, f"whip{nm}", f"antenna{0 if sd < 0 else 1}", b, c, 0.7 * s, P["joint"])
    # legs: hip -> knee (high) -> foot (on the ground)
    n = 0
    for zi, (hz_, kz, fz) in enumerate(((-2, -5, -10), (1, 1, 1), (3, 6, 12))):
        for sd, nm in ((-1, "R"), (1, "L")):
            hip = (sd * 2 * s, y + s, hz_ * s); knee = (sd * 8 * s, y + 5 * s, kz * s); foot = (sd * 12.5 * s, 0.6 * s, fz * s)
            m.bone(f"leg{n}", "body0", list(hip), [])
            seg(m, rest, f"femur{n}", f"leg{n}", hip, knee, 1.5 * s, P["leg"], (P["joint"],)); seg(m, rest, f"tibia{n}", f"leg{n}", knee, foot, 1.1 * s, P["leg"], (P["joint"],))
            m.bone(f"claw{n}", f"leg{n}", list(foot), [cube([foot[0] - 0.6 * s, 0, foot[2] - 1.6 * s], [1.2 * s, 0.9 * s, 2.4 * s], P["joint"])])
            n += 1
    return m, rest

def queen(name, pal, style, tex=256, seed=9):
    """the variants' queen: a huge ringed egg sac behind, a raised thorax on six legs, crown and wing stubs"""
    P = pal; S, hi, lo = P["skin"], P["hi"], P["lo"]
    m = Mob(name, tex, tex, seed); rest = {}
    def plate(o, sz, col=S, step=4): return cube(o, sz, col, plates(sz, col, hi, lo, step))
    m.bone("body0", None, [0, 14, -6], [plate([-6, 10, -12], [12, 11, 13], step=5), cube([-3, 12, 0], [6, 6, 4], P["joint"])])
    z = 3; par = "body0"
    for i, (w, h, d) in enumerate(((14, 13, 10), (19, 17, 11), (18, 16, 11), (12, 11, 9), (7, 6, 6))):
        cubes = [plate([-w / 2, max(1, 15 - h / 2 - i), z], [w, h, d], dk(S, 1.0), step=6), cube([-w / 2 - 0.3, max(1, 15 - h / 2 - i) - 0.3, z + d - 2], [w + 0.6, h + 0.6, 2], P["joint"])]
        if 0 < i < 4: cubes += [cube([sx, max(1, 15 - h / 2 - i) + 2 + k * 4, z + 2 + k * 2], [0.6, 2.4, 2.4], P["egg"]) for sx in (-w / 2 - 0.5, w / 2 - 0.1) for k in range(2)]
        if style == "spiky": cubes.append(cube([-1, max(1, 15 - h / 2 - i) + h - 0.5, z + d * 0.4], [2, 5, 2], P["jaw"]))
        m.bone(f"ring{i}", par, [0, 15 - i, z], cubes); par = f"ring{i}"; z += d
    rest.update({"ring0": [-3, 0, 0], "ring1": [-3, 0, 0]})
    chest = [plate([-4.5, 18, -16], [9, 14, 8], step=4), cube([-5.5, 28, -16.5], [11, 4, 9], hi)]
    if style == "armour": chest += [cube([sx, 28, -15], [3, 7, 7], dk(hi, 0.9)) for sx in (-8.5, 5.5)]
    m.bone("torso", "body0", [0, 19, -10], chest); rest["torso"] = [14, 0, 0]
    for sd, nm in ((-1, "R"), (1, "L")):
        m.bone(f"wing{nm}", "torso", [sd * 3, 30, -8], [cube([sd * 3 - (0 if sd > 0 else 4), 30, -8], [4, 0.6, 18], (196, 206, 214))]); rest[f"wing{nm}"] = [24, sd * 24, 0]
    eyes = [dict(face="front", rows=["WWW....WWW", "WKW....WKW", "WWW....WWW"], pal={"W": P["eye"], "K": (10, 10, 10)}, dx=0, dy=2)]
    head = [cube([-5, 32, -22], [10, 8, 9], S, plates([10, 8, 9], S, hi, lo, 4) + eyes)]
    head += [cube([x, 39.5, -19], [1.4, hh, 1.4], (236, 190, 60)) for x, hh in ((-4.5, 4), (-2.3, 6), (-0.7, 8), (0.9, 6), (3.1, 4))]
    head.append(cube([-4.8, 39.5, -19.4], [9.6, 1.6, 2], (214, 160, 40)))
    m.bone("head", "torso", [0, 33, -14], head)
    for sd, nm in ((-1, "jawR"), (1, "jawL")):
        x = sd * 3.4
        m.bone(nm, "head", [x, 33, -22], [cube([x - 1.2, 32.4, -28], [2.4, 1.8, 7], P["jaw"]), cube([x - 1.2 - sd * 2, 32.6, -29.6], [2.6, 1.4, 2.4], dk(P["jaw"], 0.75))])
        a = (sd * 3, 39, -20); b = (sd * 9, 49, -24); c = (sd * 12, 45, -33)
        seg(m, rest, f"scape{nm}", "head", a, b, 1.4, P["leg"]); seg(m, rest, f"whip{nm}", "head", b, c, 1.1, P["joint"])
        sh = (sd * 5, 27, -14); el = (sd * 12, 22, -18); ha = (sd * 8, 17, -27)
        m.bone(f"arm{nm}", "torso", list(sh), []); seg(m, rest, f"upper{nm}", f"arm{nm}", sh, el, 2.2, P["leg"], (P["joint"],)); seg(m, rest, f"fore{nm}", f"arm{nm}", el, ha, 1.8, P["leg"], (P["joint"],))
    n = 0
    for hz_, kz, fz in ((-9, -14, -20), (-3, -1, 3)):
        for sd in (-1, 1):
            hip = (sd * 5.5, 13, hz_); knee = (sd * 17, 22, kz); foot = (sd * 24, 1, fz)
            m.bone(f"leg{n}", "body0", list(hip), []); seg(m, rest, f"femur{n}", f"leg{n}", hip, knee, 3, P["leg"], (P["joint"],)); seg(m, rest, f"tibia{n}", f"leg{n}", knee, foot, 2.2, P["leg"], (P["joint"],))
            m.bone(f"claw{n}", f"leg{n}", list(foot), [cube([foot[0] - 1.2, 0, foot[2] - 3], [2.4, 1.8, 4.6], P["joint"])]); n += 1
    return m, rest

def keys(T, fn, n=16): return {f"{T * i / n:.3f}": [round(v, 2) for v in fn(i / n)] for i in range(n + 1)}
S_ = lambda p: math.sin(2 * math.pi * p)
def walk(nlegs, amp=22, T=0.8, lift=2.0, sway=True):
    """tripod gait. A leg swings about Y; it is lifted only while it moves FORWARD."""
    b = {}
    for n in range(nlegs):
        sd = -1 if n % 2 == 0 else 1; row = n // 2; ph = 0.0 if (row + (0 if sd > 0 else 1)) % 2 == 0 else 0.5
        # +Y turns a right-hand (-x) leg's foot back and a left-hand one forward, so side * sin moves every foot the same way: z = -sin
        b[f"leg{n}"] = {"rotation": keys(T, lambda p, sd=sd, ph=ph: (0, sd * amp * S_(p + ph), 0)), "position": keys(T, lambda p, ph=ph: (0, lift * max(0, math.cos(2 * math.pi * (p + ph))), 0))}
    if sway:
        b.update({"head": {"rotation": keys(T, lambda p: (2 * S_(2 * p), 4 * S_(p), 0))}, "body1": {"rotation": keys(T, lambda p: (3 * S_(2 * p), -5 * S_(p), 0))},
                  "antenna0": {"rotation": keys(T, lambda p: (10 * S_(2 * p), 8 * S_(p), 0))}, "antenna1": {"rotation": keys(T, lambda p: (-10 * S_(2 * p), 8 * S_(p), 0))}})
    return {"loop": True, "animation_length": T, "bones": b}
def bite(T=0.6):   # jaws open wide and snap (a positive Y turns the tip of the RIGHT jaw, x < 0, outward)
    o = lambda p: max(0.0, S_(p / 2))
    return {"loop": True, "animation_length": T, "bones": {"jawR": {"rotation": keys(T, lambda p: (0, 32 * o(p), 0))}, "jawL": {"rotation": keys(T, lambda p: (0, -32 * o(p), 0))},
                                                           "head": {"rotation": keys(T, lambda p: (14 * S_(p), 0, 0))}}}

def geometry(m, rest):
    geo = m.geometry()
    for b in geo["minecraft:geometry"][0]["bones"]:
        if b["name"] in rest: b["rotation"] = rest[b["name"]]
    return geo

class Ant(Model):
    def show(self, names, t, W, Hh, S, yaw, ground):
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
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); V = Rm(22, 0, 0) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); out = []
        lo_ = np.min([q[1].min(axis=0) for q in self.quads], axis=0); hi_ = np.max([q[1].max(axis=0) for q in self.quads], axis=0)
        mid = V @ np.array([0, 0, (lo_[2] + hi_[2]) / 2])
        for name, pts, n, col in self.quads:
            R, T = mat(name); nn = V @ R @ n
            if nn[2] >= 0: continue
            p = (V @ (R @ pts.T + T[:, None])).T
            light = 0.68 + 0.5 * max(0, float(nn @ np.array([0.3, 0.6, -0.74])))
            out.append((p[:, 2].mean(), [(W / 2 - (x - mid[0]) * S, Hh - ground - y * S) for x, y, _ in p], tuple(min(255, int(v * light)) for v in col)))
        im = Image.new("RGB", (W, Hh), (150, 190, 216)); d = ImageDraw.Draw(im)
        d.rectangle([0, Hh - ground - 46, W, Hh], fill=(172, 140, 96)); d.ellipse([W / 2 - 17 * S * 1.0, Hh - ground - 24, W / 2 + 17 * S, Hh - ground + 18], fill=(140, 110, 74))
        for _, poly, col in sorted(out, key=lambda q: -q[0]): d.polygon(poly, fill=col, outline=col)
        return im

def spec(m, rest, anims, stats):
    s = m.spec({}, 1.0, stats); s["files"]["geometry"] = geometry(m, rest); s["files"]["animation"] = {"format_version": "1.8.0", "animations": anims}; return s

VARIANTS = {
 "a": dict(title="A  Fire ants: red, spined, stinging", style="spiky", skin=(150, 44, 20), hi=(214, 92, 36), lo=(70, 18, 10), leg=(116, 34, 18), joint=(60, 24, 16), jaw=(46, 24, 18), eye=(24, 14, 14), egg=(255, 200, 90)),
 "b": dict(title="B  Bullet ants: black steel armour", style="armour", skin=(30, 34, 44), hi=(108, 122, 146), lo=(10, 12, 18), leg=(44, 50, 62), joint=(150, 160, 176), jaw=(170, 96, 40), eye=(255, 120, 40), egg=(120, 230, 210)),
 "c": dict(title="C  Honeypot ants: amber, glassy sacs", style="honey", skin=(122, 80, 36), hi=(196, 140, 56), lo=(62, 38, 18), leg=(92, 60, 30), joint=(232, 168, 48), jaw=(70, 40, 20), eye=(250, 246, 230), egg=(255, 214, 80)),
}
def main():
    outdir = os.path.join(H, "design", "ants"); os.makedirs(outdir, exist_ok=True); rows = []
    for k, L in VARIANTS.items():
        col = []
        for kind in ("worker", "soldier", "queen"):
            if kind == "queen": m, rest = queen(f"ant_{k}_queen", L, L["style"]); nl = 4
            else:
                pal = dict(L)
                m, rest = ant(f"ant_{k}_{kind}", pal, kind, L["style"], 128 if kind == "worker" else 256, seed=ord(k)); nl = 6
                if k == "c" and kind == "worker":   # a honeypot worker carries a swollen amber gut
                    b = next(x for x in m.bones if x["name"] == "body1")
                    extra = Mob("x", 128, 128, 1); extra.sheet = m.sheet; extra.rng = m.rng; extra.bones = [dict(b)]; extra.bones[0]["cubes"] = []
                    extra.bone("tmp", None, [0, 0, 0], [cube([-4, 6, 8], [8, 8, 7], L["egg"], plates([8, 8, 7], L["egg"], (255, 240, 170), (190, 120, 30), 3))]); b["cubes"] += extra.bones[-1]["cubes"]
            anims = {f"animation.qol_ant_{k}_{kind}.walk": walk(nl, 22 if kind != "queen" else 10, 0.8 if kind == "worker" else 1.1 if kind == "soldier" else 2.0, 2 if kind == "worker" else 4, True),
                     f"animation.qol_ant_{k}_{kind}.attack": bite(0.6 if kind != "queen" else 1.2)}
            p = os.path.join(outdir, f"ant_{k}_{kind}.mobspec.json"); json.dump(spec(m, rest, anims, dict(health=8, damage=1, speed=0.25, move="walk")), open(p, "w")); col.append(Ant(p))
        rows.append(col)
    W, Hh = 420, 300; font = ImageFont.load_default(size=17); frames, durs = [], []
    plan = [(("walk",), "WALKING", i * 0.07) for i in range(32)] + [(("walk", "attack"), "BITING", i * 0.07) for i in range(20)]
    for names, label, t in plan:
        im = Image.new("RGB", (W * 3, Hh * 3 + 40), (24, 20, 24)); d = ImageDraw.Draw(im)
        for i, (k, L) in enumerate(VARIANTS.items()):
            d.text((i * W + 10, 10), L["title"], fill=(240, 240, 240), font=font)
            for j, (kind, sc) in enumerate((("worker", 8.2), ("soldier", 4.4), ("queen", 3.6))):
                cell = rows[i][j].show(names, t, W, Hh, sc, 46, 46); ImageDraw.Draw(cell).text((8, 6), kind.upper() + ("  " + label if i == 0 else ""), fill=(50, 20, 20), font=font); im.paste(cell, (i * W, 40 + j * Hh))
        for x in (W, 2 * W): d.line([x, 0, x, im.height], fill=(24, 20, 24), width=4)
        for y_ in (40 + Hh, 40 + 2 * Hh): d.line([0, y_, im.width, y_], fill=(24, 20, 24), width=4)
        frames.append(im); durs.append(70)
    frames[5].save("/tmp/ant_variants_sheet.png"); pal = frames[5].quantize(colors=220)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(os.path.join(H, "..", "images", "ant_variants.gif"), save_all=True, append_images=q[1:], duration=durs, loop=0); print("ant variants made")
if __name__ == "__main__": main()
