#!/usr/bin/env python3
"""2.4.0: builds the three ALIENS and the TREE LURKER as Mob Forge `mobspec1` files (mobspecs/*.mobspec.json, openable and editable in Mob Forge) and paints their
textures from code (pixel art made from the owner's pictures). `python3 make_mobs.py` writes the specs; then `python3 mob_import.py mobspecs/<name>.mobspec.json ...`
turns them into pack files (profiles in mob_import.py).  Units are model pixels (16 = 1 block), Bedrock axes: y up, the front of a mob is -z, feet at y 0.
Rotations are AVOIDED on purpose (the sign of Bedrock bone rotation was never verified in game): arms are built straight, the lurker's splayed arms are staircases."""
import json, base64, io, math, random, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ texture painting
def clamp(v): return max(0, min(255, int(v)))
def shade(c, k): return tuple(clamp(x * k) for x in c)
def mix(a, b, t): return tuple(clamp(a[i] * (1 - t) + b[i] * t) for i in range(3))

class Sheet:
    def __init__(self, w, h): self.w, self.h = w, h; self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); self.px = self.im.load(); self.cur = [0, 0]; self.rowh = 0
    def alloc(self, tw, th):
        if self.cur[0] + tw > self.w: self.cur = [0, self.cur[1] + self.rowh]; self.rowh = 0
        x, y = self.cur; self.cur[0] += tw; self.rowh = max(self.rowh, th)
        assert y + th <= self.h, "texture sheet too small"
        return x, y
    def put(self, x, y, c): 
        if 0 <= x < self.w and 0 <= y < self.h: self.px[x, y] = tuple(c) if len(c) == 4 else tuple(c) + (255,)   # 4 = see-through texels (mantis wings)

def faces(u, v, w, h, d):
    """box-UV layout rectangles (x, y, w, h) of the six faces; `front` is the -z face (north)"""
    return {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h), "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}
FACE_LIGHT = {"top": 1.0, "front": 0.93, "back": 0.86, "right": 0.82, "left": 0.9, "bottom": 0.66}

def paint_cube(sh, rng, u, v, w, h, d, style, **kw):
    F = faces(u, v, w, h, d)
    for fname, (fx, fy, fw, fh) in F.items():
        for j in range(fh):
            for i in range(fw):
                sh.put(fx + i, fy + j, pix(style, rng, fname, i, j, fw, fh, **kw))
    return F

def pix(style, rng, face, i, j, fw, fh, **kw):
    k = FACE_LIGHT[face]
    if style == "skin":      # pale alien skin, a little noise and a soft low-poly gradient
        base = kw.get("base", (240, 236, 234)); n = rng.uniform(-7, 7)
        g = 1.0 - 0.07 * (j / max(1, fh - 1))
        return shade(tuple(x + n for x in base), k * g)
    if style == "metal":
        base = kw.get("base", (58, 58, 64)); n = rng.uniform(-6, 6)
        return shade(tuple(x + n for x in base), k * (1.15 if j == 0 else 1.0))
    if style in ("bark", "ring"):
        return bark_pixel(rng, face, i, j, fw, fh, style == "ring", kw)
    raise ValueError(style)

BARK = [(46, 33, 20), (62, 45, 27), (80, 58, 36), (98, 72, 45)]
MOSS = [(58, 82, 32), (76, 104, 40), (92, 124, 48)]
_streak = {}
def bark_pixel(rng, face, i, j, fw, fh, ring, kw):
    seed = kw["seed"]
    if ring and face in ("front", "back"):      # the cut end of a log: concentric squares
        r = min(i, j, fw - 1 - i, fh - 1 - j); cols = [(88, 64, 38), (150, 118, 76), (118, 88, 54), (168, 136, 92), (124, 94, 58), (176, 146, 100)]
        c = cols[min(r // max(1, fw // 12), len(cols) - 1)] if r >= 1 else (62, 44, 26)
        return shade(c, 0.95 + rng.uniform(-0.04, 0.04))
    # vertical streaks: one value per column per face (stable), plus noise
    key = (seed, face, i)
    if key not in _streak: _streak[key] = random.Random(hash(key) & 0xffffff).choice([0, 0, 1, 1, 2, 2, 3])
    c = BARK[max(0, min(3, _streak[key] + (1 if rng.random() < 0.15 else 0) - (1 if rng.random() < 0.15 else 0)))]
    if kw.get("moss", 0) and rng.random() < kw["moss"] * (1.0 + (0.8 if (i // 3 + j // 5) % 5 == 0 else -0.5)):
        c = MOSS[rng.randrange(3)]
    return shade(c, k_face(face))
def k_face(face): return 0.55 + 0.45 * FACE_LIGHT[face]

# ------------------------------------------------------------------ model building
class Mob:
    def __init__(self, name, tw, th, seed):
        self.name, self.tw, self.th, self.rng, self.seed = name, tw, th, random.Random(seed), seed
        self.bones = []; self.sheet = Sheet(tw, th); self.overlays = []
    def bone(self, name, parent, pivot, cubes, walk="none", atk="none"):
        b = dict(id=len(self.bones), name=name, parent=None if parent is None else next(x["id"] for x in self.bones if x["name"] == parent),
                 pivot=pivot, rot=[0, 0, 0], cubes=[], walk=walk, atk=atk)
        for c in cubes:
            o, s = c["o"], c["s"]; w, h, d = (math.ceil(x) for x in s)
            u, v = self.sheet.alloc(2 * (w + d), h + d)
            F = paint_cube(self.sheet, self.rng, u, v, w, h, d, c.get("style", "skin"), seed=self.seed + len(self.bones) * 7 + len(b["cubes"]), **c.get("kw", {}))
            b["cubes"].append(dict(o=o, s=s, uv=[u, v], inf=c.get("inf", 0), m=False))
            for ov in c.get("overlay", []): self.overlay(F, ov)
        self.bones.append(b); return b
    def overlay(self, F, ov):
        face, rows, pal = ov["face"], ov["rows"], ov["pal"]
        fx, fy, fw, fh = F[face]
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in pal: self.sheet.put(fx + ov.get("dx", 0) + i, fy + ov.get("dy", 0) + j, pal[ch])
    # -------- files
    def geometry(self):
        bones = []
        for b in self.bones:
            g = {"name": b["name"], "pivot": b["pivot"], "cubes": [dict(origin=c["o"], size=c["s"], uv=c["uv"]) for c in b["cubes"]]}
            if b["parent"] is not None: g["parent"] = next(x["name"] for x in self.bones if x["id"] == b["parent"])
            bones.append(g)
        return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.qol_{self.name}", "texture_width": self.tw, "texture_height": self.th,
                "visible_bounds_width": 6, "visible_bounds_height": 7, "visible_bounds_offset": [0, 2, 0]}, "bones": bones}]}
    def animation(self, walk, length=1.0):
        # swing and bob write one turn from 0 to 1: stretched to the length of the clip, or the game cuts the step short and it jumps
        at = lambda t: (lambda x: x + "0" if x.endswith(".") else x)(f"{float(t) * length:.4f}".rstrip("0"))
        walk = {b: {k: {at(t): v for t, v in ch.items()} for k, ch in chs.items()} for b, chs in walk.items()}
        return {"format_version": "1.8.0", "animations": {f"animation.qol_{self.name}.walk": {"loop": True, "animation_length": length, "bones": walk}}}
    def client_entity(self):
        n = self.name
        return {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{n}", "materials": {"default": "entity_alphatest"},
                "textures": {"default": f"textures/entity/qol_{n}"}, "geometry": {"default": f"geometry.qol_{n}"}, "animations": {"walk": f"animation.qol_{n}.walk"},
                "scripts": {"animate": [{"walk": "query.modified_move_speed > 0.01"}]}, "render_controllers": ["controller.render.default"]}}}
    def spec(self, walk, length, stats):
        buf = io.BytesIO(); self.sheet.im.save(buf, "PNG")
        return {"format": "mobspec1", "name": self.name, "stats": stats, "texture": {"width": self.tw, "height": self.th, "png": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()},
                "files": {"geometry": self.geometry(), "animation": self.animation(walk, length), "client_entity": self.client_entity()},
                "model": {"bones": [dict(b) for b in self.bones]}}

def swing(deg, phase=1, n=8, length=1.0, axis=0):
    """rotation keyframes of a swinging limb, every 1/8 of the cycle"""
    kf = {}
    for i in range(n + 1):
        t = i / n; a = round(deg * phase * math.sin(2 * math.pi * t), 3); r = [0, 0, 0]; r[axis] = a
        kf[f"{t:.3f}".rstrip("0").rstrip(".") if 0 < t < 1 else f"{t:.1f}"] = r
    return {"rotation": kf}
def bob(h, n=8):
    kf = {}
    for i in range(n + 1):
        t = i / n; kf[f"{t:.3f}".rstrip("0").rstrip(".") if 0 < t < 1 else f"{t:.1f}"] = [0, round(abs(math.sin(2 * math.pi * t)) * h, 3), 0]
    return {"position": kf}

EYE = (100, 46, 54); EYE_HI = (122, 66, 66); EYE_DK = (52, 26, 30)
def mirror_rows(rows): return [r[::-1] for r in rows]
def pair(rows_left, gap_pad):
    """left eye rows + its mirror as one face row set; `gap_pad` columns of skin between"""
    return [l + "." * gap_pad + m for l, m in zip(rows_left, mirror_rows(rows_left))]

# ------------------------------------------------------------------ the three aliens (proportions measured from the owner's picture, 1 unit = head width / 10)
SKIN = (228, 224, 222)
def eyes(half_rows):
    """a 10-wide face overlay: the left half drawn, the right half is its mirror; '#' dark maroon, 'h' lighter highlight"""
    rows = [r + r[::-1] for r in half_rows]
    return dict(face="front", rows=rows, pal={"#": EYE, "h": EYE_HI})
EYE_L = [".....", ".##..", ".###.", ".###.", "..##.", "..#..", ".....", "....."]      # 3 x 5 slanted oval, top OUTWARD ("\ /"), 1 px margin, 2 px gap

def gun_arm_and_pistol(m):
    m.bone("armR", "torso", [-4, 10, 0], [dict(o=[-6.5, 7, -7], s=[3, 3, 7]), dict(o=[-6.25, 7.25, -8.5], s=[2.5, 2.5, 1.5])])   # arm + hand around the grip                      # the gun arm: held straight forward (never swings)
    m.bone("gun", "armR", [-5, 8, -7], [dict(o=[-6, 8, -13], s=[2, 2, 7], style="metal", kw=dict(base=(46, 46, 52))),            # slide
                                         dict(o=[-6, 6, -8], s=[2, 3, 2], style="metal", kw=dict(base=(34, 34, 40))),                # grip
                                         dict(o=[-5.5, 10, -13], s=[1, 1, 7], style="metal", kw=dict(base=(96, 96, 108))),          # top highlight
                                         dict(o=[-5.5, 8.5, -14], s=[1, 1, 1], style="metal", kw=dict(base=(16, 16, 18)))])         # muzzle

def alien_gun():
    m = Mob("alien_gun", 64, 64, 11)
    m.bone("torso", None, [0, 4, 0], [dict(o=[-3.5, 4, -2.5], s=[7, 4, 5]), dict(o=[-3, 8, -2.25], s=[6, 2, 4.5]), dict(o=[-2.5, 3.5, -2], s=[5, 0.5, 4])], walk="bob")   # belly, shoulders tapered, hip
    eyes6 = [".....", ".##..", ".###.", ".###.", "..##.", "..#.."]
    m.bone("head", "torso", [0, 10, 0], [dict(o=[-5, 10, -4], s=[10, 6, 8], overlay=[eyes(eyes6)]), dict(o=[-4.5, 16, -3.5], s=[9, 1, 7]), dict(o=[-3.5, 17, -3], s=[7, 0.5, 6])], walk="head")   # a softly bevelled skull
    m.bone("legR", "torso", [-2, 4, 0], [dict(o=[-3.5, 1, -1.5], s=[3, 3, 3]), dict(o=[-3.5, 0, -2.5], s=[3, 1, 4])], walk="legA")      # leg + foot
    m.bone("legL", "torso", [2, 4, 0], [dict(o=[0.5, 1, -1.5], s=[3, 3, 3]), dict(o=[0.5, 0, -2.5], s=[3, 1, 4])], walk="legB")
    m.bone("armL", "torso", [4.5, 9, 0], [dict(o=[3.5, 4.5, -1.5], s=[3, 5, 3]), dict(o=[3.75, 3.5, -1.25], s=[2.5, 1, 2.5])], walk="armA")   # arm + hand
    gun_arm_and_pistol(m)
    walk = {"legR": swing(35, 1), "legL": swing(35, -1), "armL": swing(25, -1), "torso": bob(0.4)}
    return m.spec(walk, 0.8, dict(health=10, damage=2, speed=0.25, kh=2, kv=0.3, move="walk"))

def alien_dome():
    """middle one: a tall rounded skull (stepped), huge slanted eyes low on the face, a very thin body, thin tentacle-like arms and legs"""
    m = Mob("alien_dome", 64, 64, 12)
    m.bone("torso", None, [0, 7, 0], [dict(o=[-2, 7, -1.5], s=[4, 4, 3])], walk="bob")
    head = [dict(o=[-5, 11, -4], s=[10, 5, 8], overlay=[eyes([".....", ".##..", ".###.", ".###.", "..##.", "..#.."])]),
            dict(o=[-4, 16, -3.5], s=[8, 2, 7]), dict(o=[-3, 18, -3], s=[6, 1, 6]), dict(o=[-2, 19, -2], s=[4, 1, 4]),
            dict(o=[-3.5, 10, -3], s=[7, 1, 6])]                                                  # the chin, narrower than the skull
    m.bone("head", "torso", [0, 11, 0], head, walk="head")
    m.bone("legR", "torso", [-1.2, 7, 0], [dict(o=[-2.5, 0, -1], s=[2, 7, 2])], walk="legA")
    m.bone("legL", "torso", [1.2, 7, 0], [dict(o=[0.5, 0, -1], s=[2, 7, 2])], walk="legB")
    arm = lambda sd: [dict(o=[sd * 2.5 + (-1 if sd < 0 else 0), 6, -1], s=[1.5, 5, 1.5]), dict(o=[sd * 3.5 + (-1.5 if sd < 0 else 0), 1.5, -1], s=[1.5, 4.5, 1.5])]
    m.bone("armR", "torso", [-2.5, 10.5, 0], arm(-1), walk="armA")
    m.bone("armL", "torso", [2.5, 10.5, 0], arm(1), walk="armB")
    walk = {"legR": swing(30, 1), "legL": swing(30, -1), "armR": swing(22, -1), "armL": swing(22, 1), "torso": bob(0.3)}
    return m.spec(walk, 0.9, dict(health=10, damage=2, speed=0.22, kh=2, kv=0.3, move="walk"))

def alien_cat():
    """right one: a wide flat head whose two big ears carry the dark slanted ovals, a thin body on long legs, a curling tail"""
    m = Mob("alien_cat", 64, 64, 13)
    earl = dict(face="front", rows=["##..", "###.", ".##.", ".###", "..#."], pal={"#": EYE})
    earr = dict(face="front", rows=["..##", ".###", ".##.", "###.", ".#.."], pal={"#": EYE})
    m.bone("torso", None, [0, 8, 0], [dict(o=[-2.5, 8, -1.5], s=[5, 3, 3]), dict(o=[-2, 11, -1.25], s=[4, 2, 2.5]), dict(o=[-1.5, 7.5, -1], s=[3, 0.5, 2])], walk="bob")   # hip, chest, belly
    m.bone("head", "torso", [0, 13, 0], [dict(o=[-5, 13, -2.5], s=[10, 5, 5]), dict(o=[-5, 18, -0.5], s=[4, 5, 1], overlay=[earl]), dict(o=[1, 18, -0.5], s=[4, 5, 1], overlay=[earr]), dict(o=[-5, 18, 0.5], s=[4, 4, 1]), dict(o=[1, 18, 0.5], s=[4, 4, 1]), dict(o=[-1.5, 15, -3], s=[3, 2, 0.5])], walk="head")
    m.bone("legR", "torso", [-1.2, 8, 0], [dict(o=[-2.5, 1, -1], s=[2, 7, 2]), dict(o=[-2.5, 0, -2], s=[2, 1, 3])], walk="legA")     # leg + paw
    m.bone("legL", "torso", [1.2, 8, 0], [dict(o=[0.5, 1, -1], s=[2, 7, 2]), dict(o=[0.5, 0, -2], s=[2, 1, 3])], walk="legB")
    m.bone("armR", "torso", [-3, 12.5, 0], [dict(o=[-4.5, 6, -1], s=[2, 7, 2])], walk="armA")
    m.bone("armL", "torso", [3, 12.5, 0], [dict(o=[2.5, 6, -1], s=[2, 7, 2])], walk="armB")
    m.bone("tail", "torso", [0, 9, 1.5], [dict(o=[-0.5, 8, 1.5], s=[1, 1, 3]), dict(o=[-0.5, 8.5, 4.5], s=[1, 1, 3]), dict(o=[-0.5, 9.5, 7.5], s=[1, 2, 2]), dict(o=[-0.5, 11.5, 8], s=[1, 3, 1])], walk="tail")
    walk = {"legR": swing(30, 1), "legL": swing(30, -1), "armR": swing(20, -1), "armL": swing(20, 1), "torso": bob(0.3), "tail": swing(12, 1, axis=1)}
    return m.spec(walk, 0.9, dict(health=10, damage=2, speed=0.24, kh=2, kv=0.3, move="walk"))

# ------------------------------------------------------------------ the tree lurker (5 blocks = 80 px)
def tree_lurker():
    """headless dark-oak giant: a flat-topped torso, two stilt legs and two long arms that lean outward and end in log-block fists.
    The lean is a staircase of 16 bark segments (no bone rotation: its sign was never verified in game)."""
    m = Mob("tree_lurker", 256, 128, 21)
    bark = dict(style="bark", kw=dict(moss=0.06))
    m.bone("torso", None, [0, 46, 0], [dict(o=[-6, 46, -4], s=[12, 34, 8], **bark), dict(o=[-2, 60, -6], s=[4, 5, 2], **bark), dict(o=[3, 52, 4], s=[3, 6, 2], **bark), dict(o=[-6.5, 70, -1], s=[1, 6, 3], **bark)], walk="bob")   # trunk + three knots
    m.bone("legR", "torso", [-3.5, 46, 0], [dict(o=[-6, 5, -2.5], s=[5, 41, 5], **bark), dict(o=[-7, 0, -3.5], s=[7, 5, 7], **bark), dict(o=[-6.5, 20, -3.5], s=[3, 4, 2], **bark)], walk="legA")      # leg + root flare + a knot
    m.bone("legL", "torso", [3.5, 46, 0], [dict(o=[1, 5, -2.5], s=[5, 41, 5], **bark), dict(o=[0, 0, -3.5], s=[7, 5, 7], **bark), dict(o=[3.5, 30, 2.5], s=[3, 4, 2], **bark)], walk="legB")
    for side, nm, role in ((-1, "armR", "armA"), (1, "armL", "armB")):
        cubes, y, cx = [], 80, 8.0
        for k in range(16):
            cubes.append(dict(o=[side * cx - 2, y - 4, -2], s=[4, 4, 4], **bark)); y -= 4; cx += 18 / 16
        cubes.append(dict(o=[side * 26 - 8, 0, -8], s=[16, 16, 16], style="ring", kw=dict(moss=0.03)))        # the log-end fist, standing on the ground
        m.bone(nm, "torso", [side * 8, 78, 0], cubes, walk=role)
    walk = {"legR": swing(22, 1), "legL": swing(22, -1), "armR": swing(10, -1), "armL": swing(10, 1), "torso": bob(0.5)}
    return m.spec(walk, 1.4, dict(health=60, damage=0, speed=0.18, kh=0, kv=0, move="walk"))

ALL = (alien_gun, alien_dome, alien_cat, tree_lurker)
if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "mobspecs"), exist_ok=True)
    for fn in ALL:
        s = fn(); json.dump(s, open(os.path.join(HERE, "mobspecs", s["name"] + ".mobspec.json"), "w")); print("wrote", s["name"])
