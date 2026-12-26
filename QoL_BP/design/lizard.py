#!/usr/bin/env python3
"""FRILLED LIZARD round 1: three looks from his picture, as real box models with idle / move / threat animations. Nothing is in the pack. Joint angles and the frill live
in the animations (bone rotations), which the game reads the same way; the SIGN of those rotations has never been checked in game. Run from QoL_BP: python3 design/lizard.py"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
from make_mobs import Mob
from kangaroo_preview import Model, Rm, at
from pose import to_game

def c(o, s, col, ov=()): return dict(o=[round(v, 2) for v in o], s=[round(v, 2) for v in s], kw=dict(base=col), overlay=list(ov))
def dk(col, k): return tuple(max(0, min(255, int(v * k))) for v in col)
LOOKS = {
 "a": dict(title="A  Your picture: low, sprawled, huge frill", skin=(108, 100, 66), alt=(132, 124, 86), dark=(62, 56, 36), mem=(128, 66, 54), mouth=(150, 58, 56), claw=(48, 40, 34),
           R=19, thick=1.0, up=0, spikes=False),
 "b": dict(title="B  Sprinter: runs upright on two legs", skin=(178, 126, 70), alt=(208, 166, 104), dark=(96, 62, 38), mem=(232, 122, 34), mouth=(232, 190, 80), claw=(62, 40, 28),
           R=16, thick=0.85, up=38, spikes=False),
 "c": dict(title="C  Old brute: heavy, horned crest, red frill", skin=(66, 74, 54), alt=(96, 100, 72), dark=(34, 36, 28), mem=(168, 30, 30), mouth=(120, 24, 30), claw=(214, 204, 180),
           R=21, thick=1.45, up=0, spikes=True),
}

def build(k, look=None, frill=True, name=None):
    L = look or LOOKS[k]; S, A, D = L["skin"], L["alt"], L["dark"]; t = L["thick"]; up = L["up"]
    m = Mob(name or f"frilled_lizard_{k}", 512, 512, 201 + ord(k)); rest = {}
    m.bone("root", None, [0, 0, 0], [])
    def seg(name, parent, p0, p1, w, col, extra=()):   # a box from joint p0 to joint p1 (built hanging down, then turned)
        v = np.array(p1, float) - np.array(p0, float); n = float(np.linalg.norm(v)); v /= n
        rest[name] = (round(-math.degrees(math.asin(max(-1, min(1, -v[2])))), 1), 0, round(math.degrees(math.atan2(v[0], -v[1])), 1))
        cubes = [c([p0[0] - w / 2, p0[1] - n - 0.6, p0[2] - w / 2], [w, n + 1.2, w], col)]
        for dy, grow, colr in extra: cubes.append(c([p0[0] - w / 2 - grow, p0[1] - n * dy, p0[2] - w / 2 - grow], [w + 2 * grow, n * 0.3, w + 2 * grow], colr))
        m.bone(name, parent, list(p0), cubes)
    hy = 13   # height of the hips
    w = 8 * t
    torso = [c([-w / 2, hy - 3, -9], [w, 6 * t, 9], S), c([-w / 2 + 0.6, hy - 3.6, -1], [w - 1.2, 6 * t, 9], A), c([-w / 2 + 1, hy - 3, 7], [w - 2, 5 * t, 5], S), c([-w / 2 + 1, hy - 4.4, -8], [w - 2, 2, 14], A)]
    for i, z in enumerate((-8, -4, 0, 4, 8)):
        torso.append(c([-1, hy + 6 * t - 3.6 - (0.6 if i > 2 else 0), z], [2, 1.4, 2.6], D))
        if L["spikes"]: torso.append(c([-0.6, hy + 6 * t - 2.6, z + 0.6], [1.2, 3 if i < 3 else 2, 1.4], L["claw"]))
    for sd in (-1, 1): torso.append(c([sd * (w / 2) - 0.4, hy, -6], [0.8, 2.4, 11], D))
    m.bone("torso", "root", [0, hy, 6], torso)
    # neck and head
    ny, nz = hy + 2, -9
    m.bone("neck", "torso", [0, ny, nz], [c([-3 * t, ny - 2.5, nz - 5], [6 * t, 6, 6], S)])
    hz = nz - 5; y = ny + 1
    eyes = [dict(face=f, rows=["......", ".KKK..", ".KWK..", ".KKK..", "......", "......"] if f == "left" else ["......", "..KKK.", "..KWK.", "..KKK.", "......", "......"], pal={"K": (16, 12, 10), "W": (220, 214, 190)}) for f in ("left", "right")]
    head = [c([-3.5 * t, y - 1.5, hz - 6], [7 * t, 5.5, 7], S, eyes), c([-2.5 * t, y - 0.5, hz - 13], [5 * t, 3.4, 8], A), c([-1.8 * t, y + 0.2, hz - 15], [3.6 * t, 2.2, 2.4], S),
            c([-3.9 * t, y + 3.4, hz - 5], [2, 1.2, 4], D), c([3.9 * t - 2, y + 3.4, hz - 5], [2, 1.2, 4], D), c([-2 * t, y - 1.1, hz - 12], [4 * t, 0.7, 7], L["mouth"])]
    for sd in (-1, 1):
        for z in (-12.4, -10, -7.6): head.append(c([sd * 2.1 * t - 0.4, y - 1.8, hz + z], [0.8, 1.2, 0.8], (232, 226, 204)))
        if L["spikes"]: head += [c([sd * 3 * t - 0.8, y + 4, hz - 2], [1.6, 4, 1.6], L["claw"]), c([sd * 3 * t - 0.6, y + 7, hz - 0.6], [1.2, 3, 1.2], L["claw"])]
    m.bone("head", "neck", [0, y, hz], head)
    m.bone("jaw", "head", [0, y - 1.4, hz - 2], [c([-2.4 * t, y - 3, hz - 12], [4.8 * t, 1.7, 11], A), c([-1.8 * t, y - 1.4, hz - 11], [3.6 * t, 0.5, 9], L["mouth"]), c([-1.5 * t, y - 3.4, hz - 8], [3 * t, 0.8, 7], L["mem"])])
    # the frill: one bone per slat around the neck; open = spread, folded = laid back like a shut umbrella
    fy, fz = y + 0.5, hz + 0.5
    if frill: m.bone("frill", "neck", [0, fy, fz], [])
    slats = [(a, 1.0) for a in (-15, 15)] + [(a, 0.96) for a in (-45, 45)] + [(a, 0.9) for a in (-75, 75)] + [(a, 0.86) for a in (-105, 105)] + [(a, 0.82) for a in (-135, 135)] + [(a, 0.6) for a in (-164, 164)]
    for i, (ang, ln) in enumerate(slats if frill else []):
        R = L["R"] * ln; wd = R * 0.66; z = fz + (i % 2) * 0.35
        cubes = [c([-wd / 2, fy + 2.5, z], [wd, R - 4.5, 0.5], L["mem"]), c([-wd * 0.35, fy + 2.5, z + 0.5], [wd * 0.7, R - 4.5, 0.4], S),
                 c([-wd * 0.55, fy + R - 3.2, z - 0.1], [wd * 1.1, 2.2, 0.8], A), c([-0.7, fy + 1, z - 0.5], [1.4, R + 1.5, 0.9], D if i % 4 < 2 else S), c([wd * 0.3, fy + R * 0.45, z - 0.3], [0.8, R * 0.62, 0.7], D)]
        if L["spikes"]: cubes.append(c([-0.6, fy + R + 2.4, z - 0.4], [1.2, 2.4, 0.8], L["claw"]))
        m.bone(f"slat{i}", "frill", [0, fy, fz], cubes); rest[f"slat{i}"] = (-8, 0, ang)
    # legs: hip -> knee -> ankle -> three clawed toes
    def foot(name, parent, p):
        cubes = [c([p[0] - 2 * t, 0, p[2] - 2], [4 * t, 1.6, 3.6], A), c([p[0] - 0.8 * t, 0.8, p[2] - 1], [1.6 * t, p[1] - 0.6, 1.8], S)]
        for dx in (-1.9, -0.6, 0.7):
            cubes += [c([p[0] + dx * t, 0, p[2] - 5.4], [1.2 * t, 1.1, 3.6], S), c([p[0] + dx * t + 0.1, 0, p[2] - 7], [1.0 * t, 1.0, 1.8], L["claw"])]
        m.bone(name, parent, list(p), cubes)
    for sd, nm in ((-1, "R"), (1, "L")):
        # hind
        hip = (sd * w * 0.45, hy, 8); knee = (sd * (w * 0.45 + (3 if up else 6)), hy + (-3 if up else 2), 2 if up else 5); ankle = (sd * (w * 0.45 + (3 if up else 8)), 2.2, 10 if up else 10)
        m.bone(f"leg{nm}", "root", list(hip), [])
        seg(f"thigh{nm}", f"leg{nm}", hip, knee, 4.4 * t, S, ((0.6, 0.35, D),)); seg(f"shin{nm}", f"leg{nm}", knee, ankle, 3.2 * t, A, ((0.3, 0.3, S),)); foot(f"foot{nm}", f"leg{nm}", ankle)
        # front
        sh = (sd * w * 0.45, hy - 0.5, -6); elbow = (sd * (w * 0.45 + (2.5 if up else 6.5)), hy - (6 if up else 3), -4 if up else -3)
        wrist = (sd * (w * 0.45 + (1.5 if up else 8)), hy - 8 if up else 2.2, -10 if up else -9)
        m.bone(f"arm{nm}", "torso" if up else "root", list(sh), [])
        seg(f"upper{nm}", f"arm{nm}", sh, elbow, 3.4 * t, S, ((0.65, 0.35, D),)); seg(f"fore{nm}", f"arm{nm}", elbow, wrist, 2.6 * t, A)
        if up: m.bone(f"hand{nm}", f"arm{nm}", list(wrist), [c([wrist[0] - 1.4, wrist[1] - 1, wrist[2] - 2], [2.8, 1.4, 2.4], A)] + [c([wrist[0] + dx, wrist[1] - 2, wrist[2] - 3], [0.7, 1.6, 1], L["claw"]) for dx in (-1.2, -0.3, 0.6)])
        else: foot(f"hand{nm}", f"arm{nm}", wrist)
    # tail: nested segments, tapering, sags to the ground, forked tip
    parent = "torso"; z = 11; y0 = hy - 0.5
    for i, (wd, ln) in enumerate(((6, 7), (5, 7), (4.2, 7), (3.4, 7), (2.6, 7), (1.8, 7))):
        wt = wd * t; cubes = [c([-wt / 2, y0 - wt / 2, z], [wt, wt, ln + 0.6], S if i % 2 else A), c([-wt / 2 - 0.25, y0 - wt / 2 - 0.25, z], [wt + 0.5, wt + 0.5, 1.6], D), c([-0.5, y0 + wt / 2, z + 2], [1, 1, 3], D)]
        if i == 5: cubes += [c([0.2, y0 - 0.4, z + ln], [0.8, 0.8, 4], D), c([-1.4, y0 - 0.4, z + ln - 1], [0.8, 0.8, 3.4], D)]
        m.bone(f"tail{i}", parent, [0, y0, z], cubes); parent = f"tail{i}"; z += ln
    rest.update({"tail0": (6 if up else -11, 0, 0), "tail1": (9 if up else -7, 0, 0), "tail2": (8 if up else 2, 0, 0), "tail3": (7 if up else 6, 0, 0), "tail4": (6, 0, 0), "tail5": (4, 0, 0)})
    return m, rest

def keys(T, fn, n=16): return {f"{T * i / n:.3f}": [round(v, 2) for v in fn(i / n)] for i in range(n + 1)}
S_ = lambda p: math.sin(2 * math.pi * p)
def anims(k, m, rest, look=None):
    L = look or LOOKS[k]; up = L["up"]; out = {}
    def make(name, T, extra):
        bones = {}
        for b in (x["name"] for x in m.bones):
            tr = dict(extra.get(b, {})); base = rest.get(b)
            if base:
                rot = tr.get("rotation")
                if rot is None: tr["rotation"] = list(base)
                elif isinstance(rot, dict): tr["rotation"] = {t: [round(a + b_, 2) for a, b_ in zip(v, base)] for t, v in rot.items()}
                else: tr["rotation"] = [a + b_ for a, b_ in zip(rot, base)]
            if tr: bones[b] = tr
        out[f"animation.qol_frilled_lizard_{k}.{name}"] = {"loop": True, "animation_length": T, "bones": bones}
    slats = [b["name"] for b in m.bones if b["name"].startswith("slat")]
    folded = {s: {"rotation": [-68, 0, 0]} for s in slats}
    tilt = -up   # +x pitches the front down, so negative lifts the chest
    # idle: frill shut, breathing, looking round, tail tip twitching
    T = 4.0
    idle = dict(folded); idle.update({"torso": {"rotation": [tilt * 0.6, 0, 0], "position": keys(T, lambda p: (0, 0.4 * S_(2 * p), 0))}, "neck": {"rotation": [-tilt * 0.4, 0, 0]},
        "head": {"rotation": keys(T, lambda p: (3 * S_(2 * p), 26 * S_(p), 0))}, "tail3": {"rotation": keys(T, lambda p: (0, 7 * S_(p), 0))}, "tail5": {"rotation": keys(T, lambda p: (0, 14 * S_(2 * p), 0))}})
    make("idle", T, idle)
    T = 0.6 if up else 1.0
    move = dict(folded)
    for nm, ph in (("R", 0.0), ("L", 0.5)):
        amp = 38 if up else 24
        move[f"leg{nm}"] = {"rotation": keys(T, lambda p, ph=ph: (amp * S_(p + ph), 0 if up else 12 * math.cos(2 * math.pi * (p + ph)), 0)), "position": keys(T, lambda p, ph=ph: (0, 2.2 * max(0, -math.cos(2 * math.pi * (p + ph))), 0))}
        if up: move[f"arm{nm}"] = {"rotation": keys(T, lambda p, ph=ph: (-18 * S_(p + ph), 0, 0))}
        else: move[f"arm{nm}"] = {"rotation": keys(T, lambda p, ph=ph: (-24 * S_(p + ph), -12 * math.cos(2 * math.pi * (p + ph)), 0)), "position": keys(T, lambda p, ph=ph: (0, 2.2 * max(0, math.cos(2 * math.pi * (p + ph))), 0))}
    move.update({"torso": {"rotation": keys(T, lambda p: (tilt * 0.8, 0 if up else 7 * S_(p), 5 * S_(p) if up else 0)), "position": keys(T, lambda p: (0, abs(S_(p)) * (1.2 if up else 0.4), 0))},
                 "neck": {"rotation": [-tilt * 0.5, 0, 0]}, "head": {"rotation": keys(T, lambda p: (2 * S_(2 * p), 0 if up else -7 * S_(p), 0))}})
    for i in range(6): move[f"tail{i}"] = {"rotation": keys(T, lambda p, i=i: (0, (6 + i * 2) * S_(p - i * 0.13), 0))}
    make("move", T, move)
    # threat: chest up, frill snaps open, jaws wide, head shaking, tail lashing
    T = 3.0
    op = lambda p: max(0.0, min(1.0, (p - 0.08) / 0.1)) * (1 - max(0.0, min(1.0, (p - 0.86) / 0.1)))   # 0 shut .. 1 open
    threat = {s: {"rotation": keys(T, lambda p: (-68 * (1 - op(p)) + 3 * S_(p * 11) * op(p), 0, 0), 48)} for s in slats}
    threat.update({"torso": {"rotation": keys(T, lambda p: (tilt - 13 * op(p), 0, 0), 48), "position": keys(T, lambda p: (0, 2.0 * op(p), 1.2 * op(p)), 48)},
                   "neck": {"rotation": keys(T, lambda p: (-tilt * 0.6 - 8 * op(p), 0, 0), 48)}, "head": {"rotation": keys(T, lambda p: (10 * op(p), 9 * S_(p * 7) * op(p), 0), 48)},
                   "jaw": {"rotation": keys(T, lambda p: (38 * op(p) + 4 * S_(p * 13) * op(p), 0, 0), 48)},
                   "tail1": {"rotation": keys(T, lambda p: (0, 13 * S_(p * 4) * op(p), 0), 48)}, "tail3": {"rotation": keys(T, lambda p: (0, 18 * S_(p * 4 - 0.2) * op(p), 0), 48)}})
    make("threat", T, threat)
    return to_game(out)

class Lizard(Model):
    def show(self, anim, t, W, Hh, S, yaw):
        a = self.anims[anim]; length = a["animation_length"]; M = {}
        def mat(name):
            if name not in M:
                b = self.bones[name]; tr = a["bones"].get(name, {}); R = Rm(*at(tr.get("rotation"), t, length)); pv = np.array(b["pivot"], float)
                T = pv - R @ pv + at(tr.get("position"), t, length)
                if "parent" in b: PR, PT = mat(b["parent"]); R, T = PR @ R, PR @ T + PT
                M[name] = (R, T)
            return M[name]
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); V = Rm(14, 0, 0) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); out = []
        mid = V @ np.array([0, 0, 9.0])
        for name, pts, n, col in self.quads:
            R, T = mat(name); nn = V @ R @ n
            if nn[2] >= 0: continue
            p = (V @ (R @ pts.T + T[:, None])).T
            light = 0.66 + 0.34 * max(0, float(nn @ np.array([0.3, 0.6, -0.74])))
            out.append((p[:, 2].mean(), [(W / 2 - (x - mid[0]) * S, Hh - 66 - y * S) for x, y, _ in p], tuple(int(v * light) for v in col)))
        im = Image.new("RGB", (W, Hh), (132, 176, 214)); d = ImageDraw.Draw(im)
        d.rectangle([0, Hh - 120, W, Hh], fill=(104, 148, 70)); d.ellipse([W / 2 - 24 * S, Hh - 90, W / 2 + 24 * S, Hh - 42], fill=(86, 122, 58))
        for _, poly, col in sorted(out, key=lambda q: -q[0]): d.polygon(poly, fill=col, outline=col)
        return im

def main():
    models = {}
    for k in LOOKS:
        m, rest = build(k); a = anims(k, m, rest)
        s = m.spec({}, 1.0, dict(health=30, damage=3, speed=0.3, move="walk")); s["files"]["animation"]["animations"] = a
        p = os.path.join(H, "design", "lizard", f"frilled_lizard_{k}.mobspec.json"); json.dump(s, open(p, "w")); models[k] = Lizard(p)
    W, Hh, sc = 430, 350, 4.6; font = ImageFont.load_default(size=17); big = ImageFont.load_default(size=22)
    plan = [("idle", "RESTING (frill shut)", i * 0.13, 0.13) for i in range(30)] + [("move", "MOVING", i * (0.06), 0.06) for i in range(34)] + [("threat", "THREATENING", i * 0.08, 0.08) for i in range(38)]
    frames, durs = [], []
    for anim, label, t, dt in plan:
        im = Image.new("RGB", (W * 3, Hh + 44), (24, 20, 24)); d = ImageDraw.Draw(im)
        for i, k in enumerate(LOOKS):
            cell = models[k].show(anim, t, W, Hh, sc * (0.88 if k == "c" else 1.0), 36); cd = ImageDraw.Draw(cell)
            if i == 0: cd.text((8, 6), label, fill=(60, 20, 20), font=big)
            im.paste(cell, (i * W, 44)); d.text((i * W + 10, 12), LOOKS[k]["title"], fill=(240, 240, 240), font=font)
        for x in (W, 2 * W): d.line([x, 0, x, im.height], fill=(24, 20, 24), width=4)
        frames.append(im); durs.append(int(dt * 1000))
    picks = (5, 45, 80)
    pal = Image.new("RGB", (frames[0].width, frames[0].height * 3))
    for j, i in enumerate(picks): pal.paste(frames[i], (0, j * frames[0].height))
    pal.save("/tmp/lizard_sheet.png"); pal = pal.quantize(colors=220)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out = os.path.join(H, "..", "images", "frilled_lizards.gif"); q[0].save(out, save_all=True, append_images=q[1:], duration=durs, loop=0)
    print(len(frames), "frames", os.path.getsize(out) // 1024, "kB")
if __name__ == "__main__": main()
