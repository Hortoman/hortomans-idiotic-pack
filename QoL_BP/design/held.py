"""What is held in the hand: boxes with every face painted, instead of one flat colour a box. Used by make_lasers.py and make_chainsword.py.
    sheet = Sheet(4)                         4 texels a unit
    sheet.box(origin, size, "steel", turn=(rx, ry, rz), pivot=...)     adds a box and paints its six faces
    sheet.geometry(...), sheet.image(palette) -> cubes for the file, picture. One geometry, as many palettes as there are metals"""
import math
import numpy as np
from PIL import Image
FACES = ("north", "south", "east", "west", "up", "down"); LIGHT = {"up": 1.18, "north": 1.0, "south": .92, "east": .98, "west": .98, "down": .66}
hexes = lambda *h: np.array([[int(x[i:i + 2], 16) for i in (0, 2, 4)] for x in h], float)
RAMP = dict(iris=hexes("5a3a02", "a86e06", "e0a80c", "ffd81e", "fffbd0"), steel=hexes("1c1e28", "343748", "4c5064", "6d728a", "9da2b8"), polymer=hexes("0c0c12", "1a1a22", "282832", "3a3a48", "585868"), iron=hexes("4a4d58", "7d818e", "a9adb8", "d3d7de", "ffffff"), copper=hexes("5e2814", "9a4a2c", "cf7349", "ee9a6e", "ffd0ac"), gold=hexes("6e3d0a", "ad6a12", "e0a01f", "f8d24a", "fff6b8"),
            lime=hexes("0c5a20", "1fb040", "46f060", "b4ffb8", "ffffff"), blue=hexes("0c3080", "2468d8", "4a9cff", "b0dcff", "ffffff"), red=hexes("6a0c0c", "c42020", "ff4438", "ffb0a0", "ffffff"), cell=hexes("1c2748", "3b5088", "6483bd", "9ab8e6", "e8f2ff"), bronze=hexes("4a2410", "87481c", "b8712f", "daa05a", "ffdca0"), edge=hexes("a88054", "dcb884", "f6dfb4", "fff4dc", "ffffff"),
            leather=hexes("2c120a", "4e2314", "743a22", "965436", "b87650"), fur=hexes("7a3e10", "b8681f", "dc8a38", "f0a858", "ffd090"), stripe=hexes("4a2208", "7a3e10", "94501a", "ac6426", "c47c3a"), energy=hexes("2b0f5c", "5a2bb0", "8b52e6", "c39cff", "f3eaff"), ball=hexes("6a4a4c", "a88e88", "d6c8bc", "eee4da", "ffffff"), lid=hexes("3c1210", "6a2420", "96423a", "ba6a5a", "dc9a84"), chain=hexes("22222c", "3c3c4a", "5a5a6a", "82828f", "b0b0bc"),
            black=hexes("050507", "0c0c10", "141418", "202028", "e8e8f0"), pink=hexes("a04858", "d87888", "f09aa6", "ffc0c8", "ffe0e4"), white=hexes("a89c8c", "d8cfc0", "f0eadc", "fbf8f0", "ffffff"))
def tone(ramp, v): v = np.clip(v, 0, 4); i = np.minimum(3, v.astype(int)); f = (v - i)[..., None]; return ramp[i] * (1 - f) + ramp[i + 1] * f
GLOWS = 130          # entity_emissive_alpha: the less alpha, the more a pixel shines by itself; half is still safely drawn by every material
class Sheet:
    def __init__(s, dense=4, seed=1): s.k, s.c, s.f, s.seed = dense, [], [], seed
    def box(s, o, size, mat, turn=None, pivot=None, grow=0, kind=None):
        """kind: how it is painted: plain, hatch (grip), vents, rings (a barrel), glow, wrap (leather), rivets, carved (bronze), stripes, face"""
        q = {"origin": [round(float(x), 3) for x in o], "size": [round(float(x), 3) for x in size]}
        if grow: q["inflate"] = grow
        if turn and any(turn): q["pivot"], q["rotation"] = [round(float(x), 3) for x in (pivot if pivot is not None else [a + b / 2 for a, b in zip(o, size)])], [round(float(x), 2) for x in turn]
        s.c.append(q); w, h, d = size
        for f, a, b in (("north", w, h), ("south", w, h), ("east", d, h), ("west", d, h), ("up", w, d), ("down", w, d)): s.f.append((len(s.c) - 1, f, max(1, round(a * s.k)), max(1, round(b * s.k)), mat, kind or "plain"))
        return s
    def lay(s):
        """shelves, tall ones first; the width that wastes least, the height in steps of 16"""
        best = None
        for W in (32, 64, 128, 256):
            if max(f[2] for f in s.f) > W: continue
            x = y = row = 0; at = {}
            for n in sorted(range(len(s.f)), key=lambda n: (-s.f[n][3], -s.f[n][2])):
                a, b = s.f[n][2:4]
                if x + a > W: x, y, row = 0, y + row, 0
                at[n] = (x, y); x += a; row = max(row, b)
            H = math.ceil((y + row) / 16) * 16
            if H <= 2 * W and (best is None or W * H < best[0] * best[1]): best = (W, H, at)
        return best
    def eye(s, f, w, h, wide, rnd):
        """Humbaba's eye in the hilt; it looks out of both flat sides. wide 1: shut, 2: half open, 3: open, 4: wide open and burning"""
        yy, xx = np.mgrid[0:h, 0:w].astype(float); u, v = (xx + .5) / w * 2 - 1, (yy + .5) / h * 2 - 1; lid = tone(RAMP["lid"], 2.1 - .5 * v + rnd.normal(0, .2, (h, w)) - .9 * ((yy + (xx % 3 == 0)) % 4 == 0)); s.lit = np.zeros((h, w), bool)
        if f not in ("up", "down"): return lid if wide < 4 else np.where((rnd.random((h, w)) < .3)[..., None], tone(RAMP["energy"], np.full((h, w), 3.)), lid)
        gap = {1: 0, 2: .5, 3: .85, 4: 1.2}[wide] * np.sqrt(np.clip(1.05 - u * u, 0, 1)); r = np.hypot(u, v); iris = {1: 0, 2: .55, 3: .62, 4: .8}[wide]; c = tone(RAMP["ball"], 2.9 - 1.4 * r + rnd.normal(0, .12, (h, w))); vein = rnd.random((h, w)) < .16; c = np.where((vein & (r > iris))[..., None], (178, 44, 44), c)
        inside = r < iris; c = np.where(inside[..., None], tone(RAMP["iris"], np.clip(3.4 - 2.6 * r / max(iris, .1), .6, 4)), c); slit = (np.abs(u) < .5 / w * 2.2) & (np.abs(v) < iris * .85); c = np.where(slit[..., None], (10, 4, 16), c); s.lit = inside & ~slit & (np.abs(v) < gap)
        if wide == 1: return np.where((np.abs(v - .1 * np.cos(u * 3)) < 1.3 / h)[..., None], RAMP["lid"][0], lid)
        return np.where((np.abs(v) < gap)[..., None], c, lid)
    def cubes(s):
        W, H, at = s.lay(); out = [dict(c, uv={}) for c in s.c]
        for n, (i, f, a, b, _, _) in enumerate(s.f): out[i]["uv"][f] = {"uv": list(at[n]), "uv_size": [a, b]}
        return out, W, H
    def image(s, swap=None):
        """swap: {"metal": "gold", "shot": "red"}: names that stand for a material of this one"""
        W, H, at = s.lay(); im = np.zeros((H, W, 4), np.uint8); swap = swap or {}
        for n, (i, f, a, b, mat, kind) in enumerate(s.f): x, y = at[n]; im[y:y + b, x:x + a, :3] = np.clip(s.face(f, a, b, RAMP[swap.get(mat, mat)], kind, np.random.default_rng(s.seed * 991 + n)), 0, 255); im[y:y + b, x:x + a, 3] = np.where(s.lit, GLOWS, 255) if s.lit is not None else GLOWS if mat == "energy" else 255
        return Image.fromarray(im)
    lit = None
    def face(s, f, w, h, ramp, kind, rnd):
        s.lit = None
        if kind.startswith("eye"): return s.eye(f, w, h, int(kind[3:]), rnd)
        if kind.startswith("crack"):                                                            # the bronze, and through its cracks what is inside
            c = s.face(f, w, h, ramp, "carved", rnd); lit = np.zeros((h, w), bool); dark = np.zeros((h, w), bool)
            for _ in range(int(kind[5:]) * max(1, w * h // 60) if min(w, h) > 1 else 0):
                x, y = rnd.integers(w), rnd.integers(h); dx, dy = rnd.choice([(1, 0), (0, 1), (1, 1), (1, -1)])
                for _ in range(int(rnd.integers(3, 9))):
                    if 0 <= x < w and 0 <= y < h: lit[y, x] = True; dark[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = True
                    x, y = x + dx * (rnd.random() < .8), y + dy * (rnd.random() < .8) + int(rnd.integers(-1, 2)) * (rnd.random() < .4)
            c = np.where(dark[..., None], c * .55, c); c = np.where(lit[..., None], tone(RAMP["energy"], 2.6 + 1.3 * rnd.random((h, w))), c); s.lit = lit; return c
        if kind == "energy":
            yy, xx = np.mgrid[0:h, 0:w].astype(float); a, b = rnd.random(2) * 6; q = np.sin(xx * .55 + a + 1.6 * np.sin(yy * .5 + b)) + np.sin(yy * .8 + b + 1.3 * np.sin(xx * .4 + a)); return tone(ramp, 1.75 + .5 * q + 1.5 * np.exp(-((np.abs(q) - .1) / .22) ** 2) * (rnd.random((h, w)) < .75) + rnd.normal(0, .12, (h, w)))
        yy, xx = np.mgrid[0:h, 0:w].astype(float); u, v = (xx + .5) / w, (yy + .5) / h; g = 2.05 + (.55 * (.5 - v) if f != "up" else .15) + rnd.normal(0, .1, (h, w))
        side = f in ("east", "west"); small = min(w, h) < 3
        if kind == "glow": g = 1.6 + 1.55 * np.exp(-((v - .42) / .26) ** 2) + .25 * np.sin(xx * 1.9) if not small else np.full((h, w), 3.0); return tone(ramp, g)
        if kind == "hatch": g = g - .5 + .9 * (((xx + yy) % 3 == 0) | ((xx - yy) % 3 == 0)) - .3
        if kind == "vents" and side: g = np.where((xx % 4 < 2) & (v > .3) & (v < .75), .2, g + .25 * (xx % 4 == 2))
        if kind == "rings": g = (g + .5 * (v < .3) - .5 * (v > .7)) if side or f in ("up", "down") else g; g = g - .9 * ((xx if side else yy) % 6 == 5)
        if kind == "bore": r = np.hypot(u - .5, v - .5); return tone(ramp, np.where(r < .28, 3.9, np.where(r < .42, 1.2, 2.6)))
        if kind == "wrap": g = g - .2 + 1.0 * (((xx if side else yy) + yy * (.5 if side else 0) + xx * (0 if side else .5)) % 4 < 1) - 1.1 * (((xx if side else yy) + yy * (.5 if side else 0) + xx * (0 if side else .5)) % 4 >= 3)
        if kind == "carved" and f in ("up", "down"): m = np.abs(u - .5); g = g - .25 + .95 * (m < .12) - .8 * ((m >= .12) & (m < .24)) + .5 * ((xx * 3 + yy * 5) % 7 == 0)
        if kind == "stripes": g = g + .15 * rnd.normal(0, 1, (h, w)) - 1.5 * (((xx if side else yy) + np.sin(yy if side else xx) * .7) % 7 < 1.6)
        if kind == "rivets" and not small:
            for x, y in ((1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)): g[y, x] = 3.8
        if kind not in ("stripes", "face") and min(w, h) > 2: g[0] += .95; g[:, 0] += .35; g[-1] -= .95; g[:, -1] -= .45                                # an edge that catches the light, an edge that does not
        if kind == "face" and f == "north":                                                      # the cat, who did not ask for this
            c = tone(ramp, g); P = lambda X, Y, col: c.__setitem__((min(h - 1, round(Y * (h - 1))), min(w - 1, round(X * (w - 1)))), RAMP[col[0]][col[1]])
            for X in (.2, .3, .7, .8): P(X, .38, ("lime", 2)); P(X, .46, ("lime", 1))
            for X in (.25, .75): P(X, .38, ("black", 0)); P(X, .46, ("black", 0))
            for X in (.42, .5, .58): P(X, .62, ("pink", 2))
            for X in (.3, .4, .5, .6, .7): P(X, .75, ("white", 3)); P(X, .84, ("white", 2))
            for X in (.45, .55): P(X, .75, ("black", 1))
            for X, Y in ((.36, .05), (.5, .05), (.64, .05), (.36, .14), (.64, .14), (.05, .5), (.95, .5), (.05, .66), (.95, .66)): P(X, Y, ("stripe", 1))
            return c
        return tone(ramp, g)
# ---- the guns: -z is forward. Same outline, muzzle and grip as before 2.87.0: the hand poses and the beam were set on his screenshots
def handgun():
    s = Sheet(5); b = s.box
    b((-1, -1, -1.4), (2, 2, 3.4), "steel", kind="rivets"); b((-.8, -.85, -5), (1.6, 1.7, 3.7), "steel", kind="vents"); b((-.85, .75, -1), (1.7, .5, 2.8), "steel")                                              # body, shroud, rail
    b((-.4, .8, -4.75), (.8, .75, 6.1), "shot", kind="glow"); [b((-.65, .7, z), (1.3, 1.05, .4), "metal") for z in (-4.9, -2.4, 1.2)]                                                               # the tube of light and what holds it
    [b((-1.12, -1.05, z), (2.24, 2.1, .5), "metal") for z in (-4.7, -1.7)]; b((-.75, -.8, 2), (1.5, 1.5, .4), "metal")
    b((-.7, -.75, -5.6), (1.4, 1.4, .6), "metal", kind="bore"); b((-.35, -.4, -6), (.7, .7, .5), "shot", kind="glow")                                                                             # muzzle at -6
    b((-.15, 1.75, -4.8), (.3, .35, .3), "metal"); [b((x, 1.75, 1.25), (.25, .3, .3), "metal") for x in (-.5, .25)]
    b((-.9, -4, .1), (1.8, 3.3, 1.8), "polymer", (14, 0, 0), (0, -.9, 1), kind="hatch"); b((-1, -4.35, .02), (2, .45, 1.96), "metal", (14, 0, 0), (0, -.9, 1)); b((-.45, -3.6, -.05), (.9, .9, .2), "shot", (14, 0, 0), (0, -.9, 1), kind="glow")
    b((-.25, -2.5, -1.7), (.5, .25, 2), "steel"); b((-.25, -2.4, -1.75), (.5, 1.5, .25), "steel"); b((-.2, -2.05, -.75), (.4, 1.15, .25), "metal", (-18, 0, 0)); return s
def shotgun(cat=False):
    s = Sheet(4); b = s.box; b((-1.25, -1, -4), (2.5, 2.2, 6), "steel", kind="rivets"); b((-1.38, -1.12, -4.4), (2.76, 2.5, .7), "metal"); b((-1.32, -1.06, 1.4), (2.64, 2.34, .4), "metal")
    for x in (-1.15, .05): b((x, -.2, -11), (1.1, 1.1, 7), "steel", kind="rings"); b((x - .06, -.26, -11.2), (1.22, 1.22, .5), "metal", kind="bore"); b((x + .25, .1, -11.3), (.6, .6, .3), "shot", kind="glow")                 # muzzles at -11.3
    b((-.15, .75, -10.9), (.3, .2, 6.9), "metal"); b((-.12, .95, -10.9), (.24, .4, .3), "shot", kind="glow"); b((-1.32, -.36, -7.5), (2.64, 1.36, .4), "metal")
    b((-1.05, -1.5, -9), (2.1, 1.35, 4), "polymer", kind="vents"); b((-.35, -.75, -10.6), (.7, .6, 6.6), "metal")                                                                                  # the pump and its rod
    b((-.5, 1.2, -3.8), (1, .75, 5.2), "shot", kind="glow"); [b((-.8, 1.1, z), (1.6, 1.05, .45), "metal") for z in (-3.9, -1.4, 1)]
    for z in (-2.9, -1.7, -.5): b((1.2, -.55, z), (.5, 1.3, .8), "cell"); b((1.18, -.75, z - .06), (.56, .4, .92), "metal")                                                                    # four nuggets a shot: here they are, three at hand
    b((-.95, -3.7, -.1), (1.9, 3, 1.9), "polymer", (16, 0, 0), (0, -.8, 1), kind="hatch"); b((-1.02, -3.95, -.17), (2.04, .4, 2.04), "metal", (16, 0, 0), (0, -.8, 1)); b((-.25, -2.5, -2), (.5, .25, 2.1), "steel"); b((-.25, -2.4, -2.05), (.5, 1.5, .25), "steel"); b((-.2, -2.1, -.95), (.4, 1.2, .25), "metal", (-18, 0, 0))
    b((-.75, -1.7, 1.8), (1.5, 2.2, 3), "polymer", (8, 0, 0), (0, 0, 2), kind="hatch"); b((-.85, -1.95, 4.6), (1.7, 2.6, .5), "metal", (8, 0, 0), (0, 0, 2))
    if cat: the_cat(s)
    return s
def rifle(cat=False):
    s = Sheet(4); b = s.box; b((-1.15, -1, -4.6), (2.3, 2.3, 6.8), "steel", kind="rivets"); b((-1.25, -1.1, -4.9), (2.5, 2.5, .5), "metal"); b((-1.2, -1.05, 1.9), (2.4, 2.4, .4), "metal")
    b((-.9, -.75, -9.4), (1.8, 1.8, 4.6), "steel", kind="vents"); [b((-1.02, -.87, z), (2.04, 2.04, .4), "metal") for z in (-9.5, -7.2)]; b((-.45, -.35, -12.2), (.9, .9, 2.9), "steel", kind="rings")                  # shroud, barrel
    b((-.65, -.55, -12.7), (1.3, 1.3, .9), "metal", kind="bore"); b((-.3, -.2, -13), (.6, .6, .4), "shot", kind="glow")                                                                                       # muzzle at -13
    b((-.35, 1, -9.2), (.7, .6, 4.4), "shot", kind="glow"); b((-.55, 1.3, -4.4), (1.1, .4, 6), "steel"); [b((-.7, 1.65, z), (1.4, .22, .35), "metal") for z in (-4, -3.2, -2.4, 0, .8)]
    b((-.6, 1.7, -2), (1.2, 1.25, 2), "polymer"); b((-.42, 1.88, -2.12), (.84, .85, .3), "shot", kind="glow"); b((-.42, 1.88, -.12), (.84, .85, .2), "black")                                                 # the sight
    b((-.65, -4.3, -3.6), (1.3, 3.5, 1.7), "cell", (-12, 0, 0), (0, -1, -2.8), kind="rivets"); b((-.72, -4.6, -3.7), (1.44, .45, 1.9), "metal", (-12, 0, 0), (0, -1, -2.8)); [b((-.7, y, -3.2), (1.4, .35, .9), "shot", (-12, 0, 0), (0, -1, -2.8), kind="glow") for y in (-3.6, -2.7, -1.8)]    # nuggets seen through the magazine
    b((-.55, -2.5, -8.2), (1.1, 1.9, 1.1), "polymer", (-10, 0, 0), (0, -.8, -7.6), kind="hatch")
    b((-.9, -3.7, -.1), (1.8, 3, 1.8), "polymer", (16, 0, 0), (0, -.8, 1), kind="hatch"); b((-.97, -3.95, -.17), (1.94, .4, 1.94), "metal", (16, 0, 0), (0, -.8, 1)); b((-.25, -2.5, -1.7), (.5, .25, 1.8), "steel"); b((-.2, -2.1, -.85), (.4, 1.2, .25), "metal", (-18, 0, 0))
    b((-.4, .2, 2.2), (.8, .8, 3), "steel"); b((-.35, -1.2, 2.2), (.7, .5, 3), "steel", (14, 0, 0), (0, -.9, 2.2)); b((-.8, -2, 5), (1.6, 3.3, .9), "polymer", kind="hatch"); b((-.86, -2.1, 5.8), (1.72, 3.5, .35), "metal")                                   # an open stock
    if cat: the_cat(s, -1.6)
    return s
FLASH = {"gun": -6, "shotgun": -11.3, "postal": -21.9, "rifle": -13, "postal_rifle": -23.5}
def flash(s, kind):
    """a star of light in front of the muzzle; its own bone, seen for a moment at each shot. Returns the number of the first of its boxes"""
    n, z, w = len(s.c), FLASH[kind], 1.5 if "shotgun" in kind or kind == "postal" else 1; y = 1.2 if "postal" in kind else 0; s.box((-.7 * w, y - .7 * w, z - 1.6 * w), (1.4 * w, 1.4 * w, 1.6 * w), "shot", kind="glow")
    for a in (0, 45): s.box((-1.7 * w, y - .2 * w, z - .8 * w), (3.4 * w, .4 * w, .5 * w), "shot", (0, 0, a), kind="glow"); s.box((-.2 * w, y - 1.7 * w, z - .8 * w), (.4 * w, 3.4 * w, .5 * w), "shot", (0, 0, a), kind="glow")
    return n
def the_cat(s, dz=0):
    b = lambda o, *a, **k: s.box((o[0], o[1], o[2] + dz), *a, **k); b((-2, -1.5, -18), (4, 4, 7), "fur", kind="stripes"); b((-1.5, -1.6, -17.6), (3, .3, 6), "white"); b((-1.75, 0, -21.5), (3.5, 3.5, 3.5), "fur", kind="face"); b((-.8, .35, -21.9), (1.6, .9, .5), "white"); b((-.3, 1.05, -22), (.6, .35, .3), "pink")
    for x in (-1.75, .75): b((x, 3.4, -20.5), (1, 1.3, .8), "stripe"); b((x + .25, 3.4, -20.58), (.5, .8, .2), "pink")
    for x in (-2, .8): b((x, -4, -18), (1.2, 2.6, 1.2), "fur"); b((x - .05, -4.3, -18.2), (1.3, .5, 1.5), "white")
    for x in (-2.2, 1): b((x, -3.2, -13), (1.2, 2.4, 1.6), "stripe"); b((x - .05, -3.5, -13.3), (1.3, .5, 1.9), "white")
    b((-.5, 2.5, -12.2), (1, 4, 1), "stripe", kind="stripes"); b((-.45, 6.3, -12.4), (.9, 1.3, .9), "white")
# ---- the sword: the point is at -z, the chain at +z, y is the flat of the blade. Look A, the khopesh, with the chain's teeth along its edge
def ring(s, z, flat, y=4, long=2.6, wide=1.7, t=.5, drop=0):
    """one open link of a chain, lying or standing"""
    for a in (-wide / 2, wide / 2 - t): s.box((a, y - t / 2 - drop, z) if flat else (-t / 2, y + a - drop, z), (t, t, long), "iron")
    for q in (z, z + long - t): s.box((-wide / 2 + t, y - t / 2 - drop, q) if flat else (-t / 2, y - wide / 2 + t - drop, q), (wide - 2 * t, t, t) if flat else (t, wide - 2 * t, t), "iron")
def chain():
    """what is left in the hand while the sword is away: the chain, taut towards the sword, its end hanging out of the fist"""
    s = Sheet(4)
    for k in range(9): ring(s, 11.2 - k * 1.95, k % 2 == 0)
    for k in range(4):                                                                               # the loose end
        y = 2.6 - k * 1.95; n = len(s.c); ring(s, 0, k % 2 == 0, 0)
        for q in s.c[n:]: (x, a, z), (w, h, d) = q["origin"], q["size"]; q["origin"], q["size"] = [x, round(y - z - d + 1.3, 3), round(a + 12.4, 3)], [w, d, h]
        s.f = s.f[:n * 6]
        for i in range(n, len(s.c)): w, h, d = s.c[i]["size"]; [s.f.append((i, f, max(1, round(a * 4)), max(1, round(b * 4)), "iron", "plain")) for f, a, b in (("north", w, h), ("south", w, h), ("east", d, h), ("west", d, h), ("up", w, d), ("down", w, d))]
    return s
def sword(dense=4, stage=0):
    """stage 0: Gilgamesh's. 1 to 3: with the eye, whole, cracked, falling apart. 4: Humbaba's, a blade of light. The outline is the same in all"""
    s = Sheet(dense, 1 + stage); rnd = np.random.default_rng(47); b = s.box; y = 4
    b((-.95, y - .95, 5.4), (1.9, 1.9, 7.6), "leather", kind="wrap"); [b((-1.1, y - 1.1, z), (2.2, 2.2, .5), "gold") for z in (5.2, 9, 12.7)]
    b((-2.6, y - 1.15, 3.7), (5.2, 2.3, 1.6), "gold", kind="rivets"); [b((x, y - .95, 3.1), (1.2, 1.9, 1.5), "gold", (0, t, 0)) for x, t in ((-3.4, 28), (2.2, -28))];
    if stage: b((-1.3, y - 1.5, 3.2), (2.6, 3, 2.6), "lid", kind=f"eye{stage}")
    else: b((-.6, y - 1.35, 3.95), (1.2, 2.7, 1.1), "red", kind="glow")
    b((-1.4, y - 1.3, 13.1), (2.8, 2.6, 2.4), "gold", kind="rivets"); b((-.7, y - .5, 15.4), (1.4, 1, .6), "iron")
    for k, z in enumerate((15.9, 17.7)): b((-.9 if k % 2 == 0 else -.35, y - (.35 if k % 2 == 0 else .9), z), (1.8, .7, 2) if k % 2 == 0 else (.7, 1.8, 2), "chain" if stage == 4 else "iron")
    P = np.array([(0, 4), (0, 1), (.1, -2), (1, -5), (2.9, -8), (4.5, -11), (5.1, -14), (4.6, -17), (3, -19.6), (1.2, -21)], float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = 15; Q = np.array([[np.interp(u, L, P[:, k]) for k in (0, 1)] for u in np.linspace(0, L[-1], n + 1)])
    for k in range(n):
        a, c = Q[k], Q[k + 1]; m, d = (a + c) / 2, c - a; l = np.hypot(*d); yaw = math.degrees(math.atan2(-d[0], -d[1])); u = k / (n - 1); w = 1.9 + 1.7 * math.sin(math.pi * min(1, max(0, (u - .18) / .82)) ** .9) - .9 * max(0, u - .8) / .2; t = 1.25 - .35 * u + .03 * (k % 2); r = (0, yaw, 0)
        piv = (m[0], y, m[1])
        if stage == 4:                                                                             # nothing but what was inside: a little broader, thin at its edge
            ww, tt = w * 1.1, t * (.85 + .12 * (k % 2)) * (1 if k < n - 2 else .7); b((m[0] - ww / 2, y - tt / 2, m[1] - l * .62), (ww, tt, l * 1.24), "energy", r, piv, kind="energy")
            if k > 2: b((m[0] + ww / 2 - .1, y - tt * .22, m[1] - l * .62), (.8, tt * .44, l * 1.24), "energy", r, piv, kind="energy")
            if k > 2 and k % 2: b((m[0] + ww / 2 + .3, y - .16, m[1] - .55), (.9, .32, 1.1), "energy", (0, yaw - 32, 0), (m[0] + ww / 2 + .3, y, m[1]), kind="energy")
            continue
        if stage > 1: b((m[0] - w * .4, y - t * .34, m[1] - l * .62), (w * .8, t * .68, l * 1.24), "energy", r, piv, kind="energy")                                               # it was in there all the time
        if stage == 3 and k > 1:                                                                    # two or three splinters in place of a piece of blade, drifting off the light
            cut = rnd.uniform(.35, .65); [b((m[0] - w / 2 + a0 * w + sh, y - t / 2 + up, m[1] - l * .5), ((a1 - a0) * w - .45, t, l * rnd.uniform(.62, .92)), "bronze", (0, yaw + tw, tw * .5), piv, kind="crack0" if (k + (a0 > 0)) % 3 else "crack1") for a0, a1, sh, up, tw in ((0, cut, -.22 * rnd.random(), rnd.uniform(-.16, .16), rnd.uniform(-9, 9)), (cut, 1, .25 * rnd.random(), rnd.uniform(-.16, .16), rnd.uniform(-9, 9))) if rnd.random() < .8]
        else: gap = .74 if stage == 2 and k in (4, 7, 9, 12) else 1.24; b((m[0] - w / 2, y - t / 2, m[1] - l * gap / 2), (w, t, l * gap), "bronze", r, piv, kind={2: "crack1", 3: "crack2"}.get(stage, "carved") if k else "carved")
        if stage == 3 and k > 2 and rnd.random() < .45: continue                                    # and half of its edge is gone
        if k > 2:
            b((m[0] + w / 2 - .15, y - .28, m[1] - l * .62), (.85, .56, l * 1.24), "edge", r, piv)                                                                            # the sharp side is the outer one
            if k % 2: b((m[0] + w / 2 + .3, y - .2, m[1] - .55), (.95, .4, 1.1), "edge", (0, yaw - 32, 0), (m[0] + w / 2 + .3, y, m[1]))                                            # a tooth of the chain
        if 2 < k < n - 2 and k % 3 == 0: b((m[0] - .3, y - t / 2 - .07, m[1] - .3), (.6, t + .14, .6), "gold", (0, yaw + 45, 0), piv)
    return s

GRIP, REST = (0, 4, 9.2), (0, -1.6, 1)            # the middle of the sword's handle, and where the handle of the guns lies in the hand
def in_hand(cubes, k=.55):
    """the sword at the size of the hand, its handle where the guns have theirs"""
    f = lambda p: [round((a - g) * k + r, 3) for a, g, r in zip(p, GRIP, REST)]; return [dict(c, origin=f(c["origin"]), size=[round(x * k, 3) for x in c["size"]], **({"pivot": f(c["pivot"])} if "pivot" in c else {})) for c in cubes]
