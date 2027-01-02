#!/usr/bin/env python3
"""Tantalum gear (T64; his order, 2027-01-01, 21:41): the Martian exo armour, sword, axe, the recipe that doubles an upgrade. Script: scripts/exo.js.   python3 make_exo.py [LOOK.png]
Armour pictures: four times as fine as the game's own (256 x 128), on the game's own armour shapes: the rusted plates, teeth and chain of War Engine Ares."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
import make_icons as MI
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(H, "..", "QoL_RP"); N = 4
wj = lambda p, d: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, "w").write(json.dumps(d, indent=2)))
# THE PAINT (his order, 2027-01-02, 05:10: reminiscent of the armour of Ares): grey steel plates that lie over each other like his, bare bright edges, rust that eats in from the rims and runs down, brass teeth, chain, black gaps between.
STEEL = np.array([(20, 21, 25), (38, 40, 46), (60, 63, 70), (86, 90, 98), (122, 127, 135), (176, 181, 188)], float); RUST = np.array([(36, 18, 11), (70, 33, 17), (112, 54, 24), (152, 82, 38)], float); BRASS = np.array([(58, 40, 22), (112, 82, 44), (168, 132, 76), (214, 184, 126)], float)
R = np.random.default_rng(64)
def noise(h, w, cells):
    """soft spots, 0..1"""
    o = np.zeros((h, w)); k = 1.0
    for c in cells: g = (R.random((h // c + 3, w // c + 3)) * 255).astype(np.uint8); o += k * np.asarray(Image.fromarray(g).resize(((w // c + 3) * c, (h // c + 3) * c), 2), float)[:h, :w] / 255; k *= .6
    return (o - o.min()) / (o.max() - o.min())
ramp = lambda P, t: P[np.clip(np.round(t), 0, len(P) - 1).astype(int)]
class Sheet:
    def __init__(s, W=128, H=128): s.W, s.H = W, H; s.a = np.zeros((H * N, W * N, 4), np.uint8); s.n = noise(H * N, W * N, (9, 4, 2)); s.f = R.random((H * N, W * N)); s.at = [64, 0, 0, 64]          # the left upper corner is the game's own sheet; the raised plates lie beside and below it
    def mask(s, face, pts): x, y, w, h = face; im = Image.new("L", (s.W * N, s.H * N), 0); ImageDraw.Draw(im).polygon([(x + px * (w - 1), y + py * (h - 1)) for px, py in pts], fill=1); m = np.asarray(im).astype(bool).copy(); o = np.zeros_like(m); o[y:y + h, x:x + w] = m[y:y + h, x:x + w]; return o
    def put(s, m, col): s.a[m, :3] = np.clip(col[m], 0, 255); s.a[m, 3] = 255
    def gap(s, face): x, y, w, h = face; m = np.zeros(s.n.shape, bool); m[y:y + h, x:x + w] = True; s.put(m, np.repeat((12 + 10 * s.n)[..., None], 3, 2) * (1.15, 1, .95))
    def plate(s, face, pts, tone=2.4, rust=.5, pal=None, rivets=()):
        """one plate. pts in parts of the face (0..1). Light from the upper left: its upper rims shine, its lower rims are dark and throw a shadow"""
        m = s.mask(face, pts); x, y, w, h = face; sh = np.zeros_like(m); sh[1:, 1:] = m[:-1, :-1]; sh[2:] |= m[:-2]; fm = np.zeros_like(m); fm[y:y + h, x:x + w] = True; sh &= fm & ~m; s.a[sh, :3] = s.a[sh, :3] * .45
        up = m & ~np.roll(m, 1, 0) | m & ~np.roll(m, 1, 1); low = (m & ~np.roll(m, -1, 0) | m & ~np.roll(m, -1, 1)) & ~up
        yy = np.mgrid[0:m.shape[0], 0:m.shape[1]][0]; ys = yy[m]; t = tone + .9 * (1 - (yy - ys.min()) / max(1, np.ptp(ys))) - .45 + (s.n - .5) * 1.3 + (s.f - .5) * .5
        if pal is not None: t = t * .8; t[up] += 1; t[low] -= 1; s.put(m, ramp(pal, t)); return s
        t[up] += 1.5; t[low] -= 1.3; col = ramp(STEEL, t)
        d = np.zeros(m.shape); e = m.copy()
        for k in range(4): e = e & np.roll(e, 1, 0) & np.roll(e, -1, 0) & np.roll(e, 1, 1) & np.roll(e, -1, 1); d += e
        eat = s.n + (1 - d / 4) * .3 + (s.f - .5) * .1; r = eat > 1.2 - rust * .75; q = np.clip((eat - (1.2 - rust * .75)) * 7 + s.f * 1.6, 0, 3); rc = ramp(RUST, 2.6 - q * .8 + up * 1.4 - low * 1.5); col[r] = rc[r]; s.put(m, col)
        for px, py in rivets: cx, cy = int(x + px * (w - 1)), int(y + py * (h - 1)); s.a[cy, cx, :3] = STEEL[5]; s.a[min(cy + 1, s.H * N - 1), cx, :3] = STEEL[0]
        return s
    def room(s, w, h):
        """a free field of the sheet, in units"""
        w, h = max(1, int(np.ceil(w * N - .01))) / N, max(1, int(np.ceil(h * N - .01))) / N
        while True:
            x, y, tall, left = s.at; right = s.W
            if x + w <= right and (y >= 32 or x >= 64): s.at = [x + w, y, max(tall, h), left]; assert y + h <= s.H, "the sheet is full"; return x, y, w, h
            y += tall; s.at = [64 if y < 32 else 0, y, 0, left]
    def trim(s):
        """nothing empty is loaded (sheets_test)"""
        full = np.nonzero(s.a[..., 3].any(1))[0].max() + 1; s.H = int(np.ceil(full / N)); s.a = s.a[:s.H * N]
    def chain(s, face, p0, p1, n):
        x, y, w, h = face
        for i in range(n):
            cx, cy = (int(round(o + (p0[k] + (p1[k] - p0[k]) * i / (n - 1)) * (l - 1))) for k, (o, l) in enumerate(((x, w), (y, h))))
            for dx, dy, c in ((0, 0, 0), (1, 1, 0), (-1, 0, 4), (0, -1, 5), (1, 0, 2), (0, 1, 2)) if i % 2 == 0 else ((0, 0, 3), (1, 1, 0), (-1, -1, 4)):
                if x <= cx + dx < x + w and y <= cy + dy < y + h: s.a[cy + dy, cx + dx, :3] = STEEL[c] if s.n[cy, cx] < .55 else RUST[min(3, c // 2 + 1)]
        return s
def box(u, v, w, h, d):
    """the six faces of a box where the game looks for them, in fine pixels: name -> (x, y, w, h)"""
    q = dict(top=(u + d, v, w, d), bottom=(u + d + w, v, w, d), right=(u, v + d, d, h), front=(u + d, v + d, w, h), left=(u + d + w, v + d, d, h), back=(u + 2 * d + w, v + d, w, h)); return {k: tuple(N * i for i in r) for k, r in q.items()}
mir = lambda P: [(1 - x, y) for x, y in P]
ALL = [(0, 0), (1, 0), (1, 1), (0, 1)]
def helmet(S):
    """under the raised plates: dark, and his eyes in the slit"""
    for k, f in box(0, 0, 8, 8, 8).items():
        S.gap(f)
        if k != "bottom": S.plate(f, ALL, 1.6, .6)
        if k == "front":
            m = S.mask(f, [(.04, .2), (.96, .2), (.96, .5), (.04, .5)]); S.a[m, :3] = (11, 10, 11)
            for x0, x1, up in ((.14, .42, 1), (.58, .86, 0)): m = S.mask(f, [(x0, .28 if up else .36), (x1, .36 if up else .28), (x1, .44 if up else .38), (x0, .38 if up else .44)]); S.a[m, :3] = (214, 50, 26)
def mouth(S, strip, h):
    """the shark's mouth painted on the noses of war planes (his word, 2027-01-02, 05:20), round the front and along both cheeks; very muted, only hinted at, in the dull browns of Ares' own teeth (05:43). strip: [(face, s0, s1)]: what part of the way round, in units from the middle, each face shows from left to right"""
    L = 10.6
    for (x, y, w, hh), s0, s1 in strip:
        for j in range(hh):
            for i in range(w):
                q = s0 + (s1 - s0) * (i + .5) / w; u = h * (1 - (j + .5) / hh); a = abs(q) / L
                if a >= 1.06: continue
                mid = 1.95 + 1.75 * a ** 2.3; half = 1.62 * max(0, 1 - a * a) ** .62; d = abs(u - mid) - half; Y, X = y + j, x + i
                if d > .3 or (S.n[Y, X] > .74 and S.f[Y, X] > .2): continue          # the paint is chipped: steel and rust show
                if d > 0: c = (33, 28, 27)
                else:
                    tw = 1.75; up = u > mid; p = ((q + (0 if up else tw / 2)) / tw) % 1; deep = 1.7 * (half / 1.62) ** .8 * (1 - abs(2 * p - 1)) * .95; c = (104, 92, 76) if -d < deep else (24, 19, 18)
                    if c[0] > 100 and (-d > deep - .26 or S.n[Y, X] > .6): c = (78, 62, 48)
                S.a[Y, X, :3] = [v * (.86 + .22 * S.f[Y, X]) for v in c]
def chest(S):
    for k, f in box(16, 16, 8, 12, 4).items():
        if k == "bottom": continue
        S.gap(f)
        if k == "top": S.plate(f, ALL, 2.6, .6)
        if k == "front":
            for i, y in enumerate((.82, .7, .58)): S.plate(f, [(.06, y), (.94, y), (.9, y + .14), (.5, y + .19), (.1, y + .14)], 1.9 + .3 * i, .75 - .1 * i)
            for g in (lambda P: P, mir): S.plate(f, g([(0, .3), (.3, .42), (.24, .62), (0, .56)]), 2.1, .75).plate(f, g([(0, .02), (.49, .06), (.49, .5), (.3, .56), (0, .36)]), 3, .5, rivets=(g([(.1, .08)])[0], g([(.38, .44)])[0]))
            S.plate(f, [(.42, .02), (.58, .02), (.56, .5), (.5, .6), (.44, .5)], 3.7, .3).chain(f, (.04, .1), (.94, .56), 13)
        if k == "back":
            for i, y in enumerate((.76, .58, .4, .22, .04)): S.plate(f, [(.04, y), (.96, y), (.92, y + .2), (.5, y + .27), (.08, y + .2)], 2 + .2 * i, .75 - .07 * i)
            for i in range(5): S.plate(f, [(.42, .07 + .18 * i), (.58, .07 + .18 * i), (.5, .24 + .18 * i)], 3.8, .25)
        if k in ("left", "right"): [S.plate(f, [(0, y), (1, y), (1, y + .2), (0, y + .2)], 1.8 + .2 * i, .75) for i, y in enumerate((.8, .62, .44, .26))]
    for k, f in box(40, 16, 4, 12, 4).items():
        if k == "bottom": continue
        S.gap(f)
        if k == "top": S.plate(f, ALL, 3, .5, rivets=((.2, .2), (.8, .8))); continue
        S.plate(f, [(.14, .4), (.86, .4), (.86, .56), (.14, .56)], 1.6, .5)          # the piston under the plates
        S.plate(f, [(.06, .62), (.94, .56), (1, .88), (.5, .97), (0, .88)], 2.6, .55, rivets=((.5, .68),))
        for i, y in enumerate((.26, .13, 0)): S.plate(f, [(0, y), (1, y), (1, y + .16), (.5, y + .22), (0, y + .16)], 2.2 + .45 * i, .75 - .15 * i)
def boots(S):
    for k, f in box(0, 16, 4, 12, 4).items():
        if k == "top": continue
        if k == "bottom": S.gap(f); continue
        x, y, w, h = f; f = (x, y + 7 * N, w, h - 7 * N); S.gap(f); S.plate(f, [(0, .55), (1, .55), (1, 1), (0, 1)], 2, .75).plate(f, [(0, .28), (1, .28), (1, .6), (.5, .74), (0, .6)], 2.5, .55).plate(f, [(0, 0), (1, 0), (1, .28), (.5, .42), (0, .28)], 3.1, .45, rivets=((.18, .1), (.82, .1)))
        if k == "front": S          # his claws
def legs(S):
    for k, f in box(16, 16, 8, 12, 4).items():
        if k in ("top", "bottom"): continue
        x, y, w, h = f; f = (x, y + 7 * N, w, h - 7 * N); S.gap(f); S.plate(f, [(0, .3), (1, .3), (1, 1), (0, 1)], 2, .7).plate(f, [(0, 0), (1, 0), (1, .36), (0, .36)], 2.8, .5)
        if k == "front": S.chain(f, (.03, .5), (.97, .5), 13).plate(f, [(.38, .1), (.62, .1), (.56, .85), (.5, 1), (.44, .85)], 3.5, .35)
    for k, f in box(0, 16, 4, 12, 4).items():
        if k in ("top", "bottom"): continue
        S.gap(f); x, y, w, h = f; f = (x, y, w, h * 10 // 12)
        for i, y0 in enumerate((.72, .5)): S.plate(f, [(.06, y0), (.94, y0), (1, y0 + .22), (.5, y0 + .3), (0, y0 + .22)], 2 + .2 * i, .75)
        S.plate(f, [(0, 0), (1, 0), (1, .36), (.5, .48), (0, .36)], 2.7, .5, rivets=((.2, .08), (.8, .08)))
        if k == "front": S.plate(f, [(.2, .44), (.5, .38), (.8, .44), (.84, .58), (.5, .7), (.16, .58)], 3.5, .35)
# ---- THE RAISED PLATES (his word, 2027-01-02, 05:21: "a bit of volume ... the berserk armor plating effect"): narrow plates that overlap like the tail of a lobster, each one's lower rim standing off the next. Real boxes on the bones of the man
FACES = ("north", "south", "east", "west", "up", "down")
class Piece:
    def __init__(s, sheet): s.S, s.b = sheet, {}
    def base(s, bone, u, v, o, size, inflate, mirror=False):
        """the game's own armour box, drawn from its own place on the sheet"""
        q = {k: [i / N for i in r] for k, r in box(u, v, *size).items()}; uv = {}
        for f, k in zip(FACES, ("front", "back", "right", "left", "top", "bottom")):
            if mirror and k in ("right", "left"): k = {"right": "left", "left": "right"}[k]
            x, y, w, h = q[k]; uv[f] = {"uv": [x + w, y], "uv_size": [-w, h]} if mirror else {"uv": [x, y], "uv_size": [w, h]}
        s.b.setdefault(bone, []).append({"origin": o, "size": list(size), "inflate": inflate, "uv": uv})
    def add(s, bone, o, size, rot=(0, 0, 0), pivot=None, tone=2.7, rust=.45, rivets=True, paint=None, both=True, skip=()):
        """one plate; both: the same on the other side. rot x: minus lifts the lower rim forward, plus backward; z on the right side: plus lifts it outward"""
        w, h, d = size; uv = {}
        for f, (a, b) in zip(FACES, ((w, h), (w, h), (d, h), (d, h), (w, d), (w, d))):
            if f in skip: continue
            x, y, rw, rh = s.S.room(a, b); q = tuple(int(round(i * N)) for i in (x, y, rw, rh)); s.S.gap(q); big = min(a, b) >= 1.6
            s.S.plate(q, ALL, tone - .25 + {"up": .7, "down": -1.2}.get(f, 0), rust * (1 if big else .7), rivets=((.12, .2), (.88, .2)) if rivets and big and f in ("north", "south", "east", "west") and a > 2.4 else ()); uv[f] = {"uv": [x, y], "uv_size": [rw, rh]}
        if paint: paint(s.S, {f: tuple(int(round(i * N)) for i in (*q["uv"], *q["uv_size"])) for f, q in uv.items()})
        c = {"origin": list(o), "size": list(size), "uv": uv}
        if any(rot): c["rotation"] = list(rot); c["pivot"] = list(pivot or [o[0] + w / 2, o[1] + h, o[2] + d / 2])
        s.b.setdefault(bone, []).append(c)
        if both and (abs(o[0] + w / 2) > .01 or rot[1] or rot[2]):
            keep = s.b; o2 = [-(o[0] + w), o[1], o[2]]; p2 = [-c["pivot"][0], *c["pivot"][1:]] if any(rot) else None; s.add({"rightArm": "leftArm", "rightLeg": "leftLeg"}.get(bone, bone), o2, size, (rot[0], -rot[1], -rot[2]), p2, tone, rust, rivets, paint, False, tuple({"east": "west", "west": "east"}.get(k, k) for k in skip))
        return s
    def write(s, name):
        PIV = dict(head=[0, 24, 0], body=[0, 24, 0], rightArm=[-5, 22, 0], leftArm=[5, 22, 0], rightLeg=[-1.9, 12, 0], leftLeg=[1.9, 12, 0]); r = lambda v: [round(float(i), 3) for i in v]; n = 0
        for L in s.b.values():
            for c in L:
                n += 1
                for k in ("origin", "size", "rotation", "pivot"):
                    if k in c: c[k] = r(c[k])
        wj(f"{RP}/models/entity/qol_martian_exo_{name}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.qol_martian_exo_{name}", "texture_width": s.S.W, "texture_height": s.S.H, "visible_bounds_width": 3, "visible_bounds_height": 3, "visible_bounds_offset": [0, 1, 0]}, "bones": [{"name": b, "pivot": PIV[b], "cubes": L} for b, L in s.b.items()]}]}); return n
def volume(a, b):
    out = {}; P = out["helmet"] = Piece(a); P.base("head", 0, 0, [-4, 24, -4], (8, 8, 8), .6)
    def snout(S, f): side = lambda q, lo, hi: (q, lo, hi); mouth(S, [side(f["north"], -4.9, 4.9), side(f["east"], -12.9, -4.9), side(f["west"], 4.9, 12.9)], 4.7)
    P.add("head", [-4.9, 23.5, -5.9], (9.8, 4.7, 8), tone=2.9, rust=.25, rivets=False, paint=snout, both=False, skip=("south",))
    P.add("head", [-4.9, 30.1, -5.6], (4.9, 2.4, 1.2), (-12, 14, -9), [0, 32, -5], 3.2)                     # two brows that frown, and the ridge between them
    P.add("head", [-.7, 28.4, -6.4], (1.4, 4.6, 1.2), (-10, 0, 0), [0, 33, -5.4], 3.9, .25, False).add("head", [-.8, 32.5, -5.2], (1.6, .9, 9.6), tone=3.7, rust=.3)
    P.add("head", [-4.9, 32, -4.6], (4.1, .9, 4.6), (0, 0, 7), [-.8, 32.6, 0], 3).add("head", [-4.8, 32, 0], (4, .9, 4.8), (-6, 0, 7), [-.8, 32.7, 0], 2.7)          # the skull
    for y, t, r in ((29.3, 3, 9), (26.9, 2.7, 13), (24.4, 2.4, 19)): P.add("head", [-4.7, y, 4.3], (9.4, 3, .9), (r, 0, 0), [0, y + 3, 4.6], t, .55)                                     # the nape
    for y, l, r in ((29.9, 6.6, 5), (28.4, 5.6, 0)): P.add("head", [-5.5, y, -1.6], (.9, 1.7, l), (r, -4, 0), [-5, y + .8, -1.6], 3.1, .4, False)                                      # swept back along the temples
    P = out["chestplate"] = Piece(a); P.base("body", 16, 16, [-4, 12, -2], (8, 12, 4), .75); P.base("rightArm", 40, 16, [-8, 12, -2], (4, 12, 4), .6); P.base("leftArm", 40, 16, [4, 12, -2], (4, 12, 4), .6, True)
    for y, w, r, t in ((12, 7.4, -13, 2.3), (13.8, 8, -11, 2.5), (15.6, 8.6, -9, 2.7)): P.add("body", [-w / 2, y, -3.5], (w / 2, 2.5, .9), (r, 8, 5), [0, y + 2.5, -3.2], t, .6, False)          # the belly
    P.add("body", [-4.7, 17.4, -3.9], (4.7, 6, 1.1), (-7, 13, 4), [0, 23.4, -3.4], 3, .4).add("body", [-.6, 17.2, -4.7], (1.2, 6.4, 1), (-5, 0, 0), [0, 23.6, -4.4], 3.9, .25, False)        # the breast and its keel
    P.add("body", [-3.6, 23.2, -3.5], (3.6, 1.5, .8), (10, 12, 8), [0, 23.2, -3.4], 2.7, .5, False)                                                                                         # the collar
    for i, y in enumerate((12, 14.3, 16.6, 18.9, 21.2)): P.add("body", [-4.5, y, 2.7], (9, 2.9, .9), (11, 0, 0), [0, y + 2.9, 2.9], 2.2 + .2 * i, .6, False).add("body", [-.5, y + 1, 3.4], (1, 1.9, 1.5), (28, 0, 0), [0, y + 2.9, 3.4], 3.8, .3, False)          # the back and its spine
    for i, (y, w, o, r) in enumerate(((16.2, 4.8, -9, 20), (18.3, 5.3, -9.6, 17), (20.4, 5.8, -10, 13))): P.add("rightArm", [o, y, -3.1 - .15 * i], (1, 3.1, 6.2 + .3 * i), (0, 0, r), [o + .5, y + 3.1, 0], 2.3 + .3 * i, .6)          # three plates down the shoulder, each over the next
    P.add("rightArm", [-9.9, 23.2, -3.5], (5.9, 1, 7), (0, 0, -9), [-4, 24, 0], 3.3, .35).add("rightArm", [-8.7, 20, -3.6], (4.5, 4, .9), (-10, 0, 0), None, 2.9, .5).add("rightArm", [-8.7, 20, 2.7], (4.5, 4, .9), (10, 0, 0), None, 2.7, .6)
    P.add("rightArm", [-11.2, 23.5, -.7], (2.6, 1, 1.4), (0, 0, 24), [-9, 24, 0], 3.9, .2, False)                                                                                          # a short spur
    for y, r, t in ((11.6, 15, 2.6), (13.6, 11, 2.9)): P.add("rightArm", [-9.3, y, -2.7], (.9, 2.7, 5.4), (0, 0, r), [-8.9, y + 2.7, 0], t, .5, False).add("rightArm", [-8.4, y, -3.3], (4.6, 2.7, .8), (-r, 0, 0), None, t, .5, False)          # the forearm
    P = out["boots"] = Piece(a); P.base("rightLeg", 0, 16, [-3.9, 0, -2], (4, 12, 4), .75); P.base("leftLeg", 0, 16, [-.1, 0, -2], (4, 12, 4), .75, True)
    for i, y in enumerate((.9, 2.4, 3.9)): P.add("rightLeg", [-4.3 + .1 * i, y, -3.5], (4.1, 2.3, .9), (-15, 0, 0), None, 2.4 + .3 * i, .55, i == 2)
    for i, (z, h) in enumerate(((-5.2, 1.1), (-4.3, 1.5), (-3.3, 1.9))): P.add("rightLeg", [-4.3, 0, z], (4.1, h, 1.5), (0, 0, 0), None, 2.3 + .3 * i, .6, False)                          # the toes, in three plates
    P.add("rightLeg", [-5.3, 1.6, -2.3], (.8, 3.6, 4.6), (0, 0, 10), None, 2.6, .5).add("rightLeg", [-4.2, 1.2, 2.5], (4, 4, .8), (10, 0, 0), None, 2.4, .6)
    P = out["leggings"] = Piece(b); P.base("body", 16, 16, [-4, 12, -2], (8, 12, 4), .45); P.base("rightLeg", 0, 16, [-3.9, 0, -2], (4, 12, 4), .45); P.base("leftLeg", 0, 16, [-.1, 0, -2], (4, 12, 4), .45, True)
    for y, r, t in ((7.4, 17, 2.4), (9.5, 13, 2.8)): P.add("rightLeg", [-4.2, y, -3.1], (4, 2.9, .8), (-r, 0, 0), None, t, .5, False).add("rightLeg", [-5.1, y, -2.5], (.8, 2.9, 5), (0, 0, r), None, t, .55, False).add("rightLeg", [-4.2, y, 2.3], (4, 2.9, .8), (r, 0, 0), None, t - .2, .6, False)          # the skirt
    P.add("rightLeg", [-3.7, 5, -3.5], (3.2, 2.5, 1.3), (-8, 0, 0), None, 3.5, .3).add("rightLeg", [-2.6, 4.2, -3.7], (1, 2.6, 1), (-16, 0, 0), None, 3.9, .2, False)                                                    # the knee
    return out
def icons():
    L = MI.line; I = MI.Icon; out = {}
    def worn(rows):
        """16 x 16 by hand: 1-5 steel from dark to bright, a-c rust from dark to light, t u brass, # outline, r his eyes"""
        K = {**{str(k + 1): STEEL[k] for k in range(6)}, **{c: RUST[k + 1] for k, c in enumerate("abc")}, "t": BRASS[2], "u": BRASS[3], "L": (52, 50, 53), "W": (112, 99, 81), "o": (28, 22, 21), "#": (13, 12, 14), "0": (9, 8, 9), "r": (206, 52, 28)}; assert len(rows) == 16 and all(len(r) == 16 for r in rows), [len(r) for r in rows]
        q = I(); q.a = np.array([[(*K[c], 255) if c != "." else (0, 0, 0, 0) for c in r] for r in rows], np.uint8); return q
    out["martian_exo_helmet"] = worn(["................", "....########....", "..##44566543##..", ".#554b36653b44#.", ".#44336556343a#.", ".#33#45566543##.", ".#2#rr0550rr0#2#", ".#a#00rr0rr00#a#"[:16], ".#L#L##LL##L#L#."[:16], "#LWLWLLWWLLWLWL#", "#LWWoWWWWWWoWWL#", "#L0W0oW00Wo0W0L#", "#LLoW0oWWo0WoLL#", ".#LLWWoWWoWWLL#.", "..##LLLLLLLL##..", "....########...."])
    out["martian_exo_chestplate"] = worn(["................", ".####......####.", "#56b4#....#4b65#", "#3444##56##4443#", "##22#556655#22##", "#45b#446644#b54#", "#333#b36633#33a#", "##22#336533#22##", "#45a#a3553a#a54#", "#33#########333#", "####55b55b55####", "...#33a2333a#...", "...#4455b444#...", "...#a33223b3#...", "....#445544#....", ".....######....."])
    out["martian_exo_leggings"] = worn(["................", "..############..", "..#5b55665b55#..", "..############..", ".#554b4##4b455#.", ".#33a33##33a33#.", ".######..######.", ".#4b444##444b4#.", ".#3322a##a2233#.", ".######..######.", "..#4664##4664#..", "..#3553##3553#..", "..#b44a##a44b#..", "..#3233##3323#..", "..#a22b##b22a#..", "..######.#####.."])
    out["martian_exo_boots"] = worn(["................", "................", "..#####..#####..", "..#5b4#..#4b5#..", "..#3b3#..#3c3#..", "..#a22#..#22a#..", "..#554#..#455#..", "..#4b3#..#3b4#..", "..#3a2#..#2a3#..", ".#55b4#..#4b55#.", "#55bb3#..#3bb55#", "#4b332#..#233b4#", "#54b55#..#55b45#", "#3a232#..#232a3#", "#######..#######", "................"])
    i = I(); i.poly([(12.2, 1), (15, 1), (15, 3.8), (6.6, 12.2), (3.8, 9.4)], "coltan", bulge=3); i.px("black", 1, *L(13, 3, 6, 10)).px("amber", 2, (11, 5), (8, 8)); i.tube([(2.6, 7.6), (8.4, 13.4)], 2.2, "gun"); i.tube([(4.8, 11.2), (1.8, 14.2)], 2.2, "leather"); i.ball(1.9, 14.1, 1.3, "red"); out["tantalum_sword"] = i
    i = I(); i.tube([(11.4, 4.6), (2.4, 13.6)], 2.1, "leather"); i.poly([(6.4, 1.2), (11, 1), (14.8, 4.8), (15, 9.6), (12.4, 11.2), (10.6, 7.4), (8.2, 5.2), (5, 3.8)], "coltan", bulge=3); i.px("black", 1, (10, 4), (11, 4), (11, 5), (12, 5), (12, 6)).px("amber", 2, (11, 4)); i.px("red", 1, (3, 12), (2, 13)); out["tantalum_axe"] = i
    return out
GUARD = dict(helmet=("head", 3, 407, "helmet", "helmet_layer_visible"), chestplate=("chest", 8, 592, "chest", "chest_layer_visible"), leggings=("legs", 6, 555, "leggings", "leg_layer_visible"), boots=("feet", 3, 481, "boots", "boot_layer_visible")); ENCH = dict(helmet="armor_head", chestplate="armor_torso", leggings="armor_legs", boots="armor_feet")
REPAIR = {"repair_items": [{"items": ["qol:tantalum"], "repair_amount": "query.max_durability * 0.25"}]}
def item(n, group, comp, cat="equipment"): wj(f"{H}/items/{n}.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": f"qol:{n}", "menu_category": {"category": cat, "group": f"minecraft:itemGroup.name.{group}"}}, "components": {"minecraft:icon": {"textures": {"default": f"qol_{n}"}}, "minecraft:max_stack_size": 1, **comp}}})
def main():
    names = {}
    for p, (slot, guard, last, _, var) in GUARD.items():
        n = f"martian_exo_{p}"; names[n] = "Martian Exo " + p.capitalize(); item(n, p, {"minecraft:wearable": {"slot": f"slot.armor.{slot}", "protection": guard}, "minecraft:enchantable": {"slot": ENCH[p], "value": 15}, "minecraft:durability": {"max_durability": last, "damage_chance": {"min": 60, "max": 100}}, "minecraft:repairable": REPAIR, "minecraft:tags": {"tags": ["minecraft:is_armor", "minecraft:trimmable_armors"]}})
        wj(f"{RP}/attachables/qol_{n}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"qol:{n}", "materials": {"default": "armor", "enchanted": "armor_enchanted"}, "textures": {"default": f"textures/attachable/qol_martian_exo_{2 if p == 'leggings' else 1}", "enchanted": "textures/misc/enchanted_actor_glint"}, "geometry": {"default": f"geometry.qol_{n}"}, "scripts": {"parent_setup": f"variable.{var} = 0.0;"}, "render_controllers": ["controller.render.armor"]}}})
    dig = lambda s, tags: {"query": "query.any_tag(" + ", ".join(f"'{t}'" for t in tags) + ")", "speed": s}
    names["tantalum_sword"] = "Tantalum Sword"; item("tantalum_sword", "sword", {"minecraft:hand_equipped": True, "minecraft:damage": 10, "minecraft:durability": {"max_durability": 2031}, "minecraft:enchantable": {"slot": "sword", "value": 15}, "minecraft:repairable": REPAIR, "minecraft:can_destroy_in_creative": False, "minecraft:digger": {"use_efficiency": True, "destroy_speeds": [{"block": "minecraft:web", "speed": 15}, {"block": "minecraft:bamboo", "speed": 10}]}, "minecraft:tags": {"tags": ["minecraft:is_sword", "minecraft:netherite_tier"]}})
    names["tantalum_axe"] = "Tantalum Axe"; item("tantalum_axe", "axe", {"minecraft:hand_equipped": True, "minecraft:damage": 9, "minecraft:durability": {"max_durability": 2031}, "minecraft:enchantable": {"slot": "axe", "value": 15}, "minecraft:repairable": REPAIR, "minecraft:digger": {"use_efficiency": True, "destroy_speeds": [{"block": {"tags": dig(9, ["wood", "log", "pumpkin", "plant", "minecraft:is_axe_item_destructible"])["query"]}, "speed": 9}]}, "minecraft:tags": {"tags": ["minecraft:is_axe", "minecraft:is_tool", "minecraft:netherite_tier"]}})
    a, b = Sheet(), Sheet(128, 64); helmet(a); chest(a); boots(a); legs(b); V = volume(a, b); [S.trim() for S in (a, b)]; print({k: P.write(k) for k, P in V.items()}, "boxes"); [Image.fromarray(s.a).save(f"{RP}/textures/attachable/qol_martian_exo_{k}.png") for k, s in ((1, a), (2, b))]
    for n, i in icons().items(): Image.fromarray(i.a).save(f"{RP}/textures/items/qol_{n}.png")
    t = json.load(open(f"{RP}/textures/item_texture.json"))
    for n in names: t["texture_data"][f"qol_{n}"] = {"textures": f"textures/items/qol_{n}"}
    wj(f"{RP}/textures/item_texture.json", t)
    L = open(f"{RP}/texts/en_US.lang", encoding="utf-8").read().splitlines(); L = [l for l in L if l.split("=")[0] not in {f"item.qol:{n}" for n in names}] + [f"item.qol:{n}={v}" for n, v in names.items()]; open(f"{RP}/texts/en_US.lang", "w", encoding="utf-8").write("\n".join(L) + "\n")
    wj(f"{H}/recipes/qol_tantalum_upgrade_twice.json", {"format_version": "1.21.60", "minecraft:recipe_shaped": {"description": {"identifier": "qol:tantalum_upgrade_twice"}, "tags": ["crafting_table"], "pattern": ["TUT", "TIT", "TTT"], "key": {"T": {"item": "qol:tantalum"}, "U": {"item": "qol:tantalum_upgrade"}, "I": {"item": "minecraft:iron_block"}}, "result": {"item": "qol:tantalum_upgrade", "count": 2}, "unlock": {"context": "AlwaysUnlocked"}}})          # as the game does it with its own templates
    if len(sys.argv) > 1: look(a, b, sys.argv[1])
def look(a, b, path):
    """front and back of a man in it, put together from the faces"""
    K = 5; im = Image.new("RGBA", (2 * 80 * K, 36 * 4 * K), (139, 139, 139, 255))
    for j, f in enumerate(("front", "back")):
        ox = 8 + 80 * j
        def put(S, face, x, y, flip=False): X, Y, w, h = face; p = Image.fromarray(S.a[Y:Y + h, X:X + w]); p = p.transpose(0) if flip else p; p = p.resize((w * K, h * K), 0); im.alpha_composite(p, ((ox + x) * K, y * K))
        hd, bd, ar, lg = box(0, 0, 8, 8, 8), box(16, 16, 8, 12, 4), box(40, 16, 4, 12, 4), box(0, 16, 4, 12, 4)
        put(b, lg[f], 16, 84); put(b, lg[f], 32, 84, True); put(b, bd[f], 16, 36); put(a, lg[f], 16, 84); put(a, lg[f], 32, 84, True); put(a, bd[f], 16, 36); put(a, ar[f], 0, 36); put(a, ar[f], 48, 36, True); put(a, hd[f], 16, 4)
    ic = icons(); o = Image.new("RGBA", (im.width, im.height + 200), (139, 139, 139, 255)); o.paste(im, (0, 0)); [o.alpha_composite(Image.fromarray(i.a).resize((128, 128), 0), (4 + 133 * k, im.height + 30)) for k, i in enumerate(ic.values())]; o.convert("RGB").save(path)
if __name__ == "__main__": main()
