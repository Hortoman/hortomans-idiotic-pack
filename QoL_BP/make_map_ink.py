#!/usr/bin/env python3
"""The letters of the sharp map: every drawing that map_ink.js can ask for, laid on the font pages from glyph_E4.png on, and scripts/map_ink_data.js, which says where each one lies.

  uv run -q --with pillow --with numpy python make_map_ink.py        (from QoL_BP)

A letter is 8 wide and 9 high in a box of 16 x 16: the game shows the upper nine rows, and two copies of the text half a point apart close the seams (hud_gen.py).
Nothing here knows a block. A block has the colour the game's own map gives it, the nearest of 64 inks stands for it, and map_ink.js says how it meets its neighbours.
A block of another pack comes out right for the same reason.
"""
import json
import math
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "QoL_RP", "font")
FIRST, W, H = 0xE400, 8, 9

# The 133 colours of the game's map, drawn together where nobody sees the difference. The last three are ours: a path, a field and lava, which the game paints like dirt and red wool.
INKS = """000000 007c00 00d93a 14b485 167e86 191919 2c2e36 305e1a 334cb2 33a6c2 345334 392923 3a8e8c 4040ff 455a2e 4a5a78 4c3e5c 4c4c4c 4c7f99 562c3e 577de5 5cdbd5
646464 664c33 667f33 6699d8 677535 700200 707070 79bf5a 7fa796 7fcc19 828282 876b62 8f7748 943f61 976d4d 993333 995acd 999999 9f5224 a04d4e a0a0ff a4a8b8 a7a7a7 b24cd8
b6db61 ba8785 bfb755 c74ebd cf7dfc d1b1a1 d87f33 e5e533 f09ee3 f27fa5 f7e9a3 fac754 ff0000 fffcf5 ffffff b8965a 6b4a2e ff6a10""".split()
# How a block meets the one to the north and the one to the west: 1 a lit rim, 5 a dark line and a lit rim, 2 a short shadow, 33 all in the shadow, 40 only the corner.
EDGES = [(0, 0)] + [(n, w) for n in (0, 1, 2, 5) for w in (0, 1, 2, 5) if n + w and {n, w} not in ({5, 1}, {5, 2})] + [(3, 3), (4, 0)]
PLAIN = [(s, 0, 0) for s in range(-3, 4)] + [(0, 0, 1)] + [(s, e, 0) for e in range(1, len(EDGES)) for s in (-1, 0, 1)]      # (light, edge, grain)
# The mark of what a block is made of, for the inks that such blocks have: planks, bricks, furrows, a wood.
HINTED = {
    "p": "007c00 167e86 3a8e8c 664c33 6b4a2e 707070 876b62 8f7748 943f61 976d4d 993333 999999 a4a8b8 d1b1a1 d87f33 e5e533 f7e9a3 fffcf5".split(),
    "b": "191919 392923 4c7f99 5cdbd5 646464 700200 707070 876b62 993333 9f5224 a0a0ff d1b1a1 e5e533 f7e9a3 fffcf5 ffffff".split(),
    "r": "007c00 6b4a2e e5e533".split(),
}
LEAVES = "007c00 305e1a 345334 455a2e 993333 a7a7a7 d87f33 e5e533 f27fa5 667f33 79bf5a".split()
LEAF = [(s, 0, v) for v in (0, 1) for s in range(-3, 4)] + [(s, e, 0) for e in range(1, len(EDGES)) if 5 not in EDGES[e] for s in (-1, 0, 1)]
RAILS = "707070 976d4d 79bf5a ffffff f7e9a3 d87f33".split()
FRONTS = "pbl"
WATER = [(98, 178, 236), (70, 148, 226), (52, 120, 208), (40, 96, 182), (30, 74, 150)]
SHADE = {-3: (.53, .545, .66), -2: (.66, .67, .75), -1: (.86, .865, .9), 0: (1, 1, 1), 1: (1.1, 1.1, 1.08), 2: (1.22, 1.21, 1.16), 3: (1.34, 1.31, 1.23)}


def ink(hexa):
    """Below full white, so that snow, sand and quartz still have a lit side."""
    c = np.array([int(hexa[i:i + 2], 16) for i in (0, 2, 4)], float)
    return c * min(1, (198 + 24 * min(1, max(0, c.min() - 60) / 100)) / max(1, c.max()))
def times(c, k): return np.clip(np.asarray(c, float) * k, 0, 255)
def lit(c, k): return np.clip(c + (255 - c) * k, 0, 255)
def shaded(c, s):
    """A step of light. What a bright colour cannot give by growing it gives by paling."""
    if s <= 0: return times(c, SHADE[s])
    want, can = np.array(SHADE[s]), 250 / max(1, c.max()); grow = np.minimum(want, can)
    return lit(c * grow, 1.1 * max(0, want[0] - grow[0]))


YY, XX = np.mgrid[0:H, 0:W]
def edged(a, base, edge):
    n, w = EDGES[edge]
    for q, d in ((n, YY), (w, XX)):
        if q == 1: a[d < 1] = lit(base, .42)
        if q == 5: a[d == 1] = lit(base, .42)
    for q, d in ((n, YY), (w, XX)):
        if q == 5: a[d < 1] = times(base, .42)
    m = np.zeros((H, W), bool)
    for q, d in ((n, YY), (w, XX)):
        if q == 2: m |= d < 4
        if q == 3: m |= d < 9
    if n == 4: m |= (YY < 4) & (XX < 4)
    a[m] = a[m] * (.55, .56, .67)
    return a
def land(hexa, light, edge, grain=0, hint="-"):
    base = shaded(ink(hexa), light); a = np.zeros((H, W, 3)) + base; soft = .9 if base.mean() > 60 else 1.16
    if hint == "l":                    # one quiet bough a block, staggered from column to column
        for y in range(H):
            for x in range(W):
                yy = (y + (4 if grain else 0)) % H; d = math.hypot(x - 3.5, (yy - 3.5) * .95)
                a[y, x] = times(base, .88) if d > 4.3 or yy == 8 else lit(base, .07) if x + yy <= 4 and d < 3.9 else base
    elif hint == "p": a[2::3] = times(base, soft)
    elif hint == "b": a[4] = times(base, soft); a[:4, 3] = times(base, soft); a[5:, 7] = times(base, soft)
    elif hint == "r": a[1::3] = times(base, .84)
    elif hint == "x": a[1::3, 1:7] = (112, 82, 52); a[:, 1] = a[:, 6] = (196, 200, 208)
    elif grain: a[4, 2:4] = a[3, 4] = times(base, .93)
    return edged(a, base, edge)
def front(hexa, part, hint="-"):
    """What stands up, seen from the south: in the shade, the eave's shadow on top, the foot dark. part: 1 top, 2 middle, 3 foot, 4 all of it."""
    base = times(ink(hexa), (.84, .835, .87)); a = np.zeros((H, W, 3)) + base
    if hint == "l": a[2:4, 1:3] = lit(base, .12); a[5:7, 5:7] = lit(base, .1)
    elif hint == "p": a[:, 3] = a[:, 7] = times(base, .88)
    elif hint == "b": a[4] = times(base, .88); a[:4, 3] = a[5:, 7] = times(base, .88)
    elif hint == "w": a[2:8, 1:7] = (58, 78, 104); a[3:7, 2:6] = (150, 196, 222); a[3:5, 2:4] = (206, 232, 244)
    if part in (1, 4): a[0] = times(a[0], .55); a[1] = times(a[1], .84)
    if part in (3, 4): a[8] = times(a[8], .82)
    return a
def water(depth, shore, edge):
    base = np.array(WATER[depth], float); a = np.zeros((H, W, 3)) + base
    for bit, m in zip((8, 4, 2, 1), (YY < 1, XX < 1, YY > H - 2, XX > W - 2)):
        if shore & bit: a[m] = lit(base, .34)
    return edged(a, base, edge)


# The small marks: 8 x 9 points, all of it seen. A letter takes the place of the land under it, so each has a dark ground of its own.
COLOURS = {".": "15171d", "k": "15171d", "w": "ffffff", "W": "c9ced6", "g": "8b929e", "r": "ff4a3d", "R": "b3242c", "o": "ff9a2e", "y": "ffd94a", "Y": "c98f1e", "e": "4fd04a", "E": "237a34",
           "c": "6ff0f5", "b": "3f9cff", "B": "2257b8", "p": "d68bff", "P": "8a3fd6", "n": "c98f55", "N": "84562f", "s": "f0b78d", "m": "ff6be0"}
MARKS = {
    "hostile": "........|...rr...|..rrrr..|.rrrrrr.|.rrrrrr.|..rrrr..|...rr...|........|........",
    "creeper": "........|.eeeeee.|.ekeeke.|.ekeeke.|.eekkee.|.ekkkke.|.ekeeke.|.eeeeee.|........",
    "skeleton": "........|.wwwwww.|.wwwwww.|.wkwwkw.|.wkwwkw.|.wwkkww.|..wwww..|..wkkw..|........",
    "arthropod": "........|.R....R.|..RRRR..|.RrRRrR.|..RRRR..|.RRRRRR.|..RRRR..|.R....R.|........",
    "boss": "...oo...|..oyyo..|.oyrryo.|oyrrrryo|oyrrrryo|.oyrryo.|..oyyo..|...oo...|........",
    "pack_fauna": "........|..pppp..|.pppppp.|.ppyypp.|.ppyypp.|.pppppp.|..pppp..|........|........",
    "passive": "........|........|..yyyy..|.yyyyyy.|.yyyyyy.|.yyyyyy.|..yyyy..|........|........",
    "villager": "........|..ssss..|.ssssss.|.skssks.|.ssNNss.|.ssNNss.|..sNNs..|..ssss..|........",
    "aquatic": "........|........|c..ccc..|cc.cckc.|cccccccc|cc.cccc.|c..ccc..|........|........",
    "player": "...ww...|..wbbw..|.wbbbbw.|wbbbbbbw|wbbbbbbw|.wbbbbw.|..wbbw..|...ww...|........",
    "neutral": "........|........|..oooo..|.oooooo.|.oooooo.|.oooooo.|..oooo..|........|........",
    "wp": "...ww...|..wccw..|.wccccw.|wccyyccw|wccyyccw|.wccccw.|..wccw..|...ww...|........",
    "spawn": "........|.rrrrrr.|rwwrrrrr|wwwwrrrr|NNNNNNNN|N......N|N......N|........|........",
    "death": "........|.wwwwww.|wwwwwwww|wkkwwkkw|wkkwwkkw|wwwkkwww|.wwwwww.|.wkwwkw.|........",
    "cross": "...ww...|...ww...|...ww...|wwwwwwww|wwwwwwww|...ww...|...ww...|...ww...|........",
    "aim": "........|........|..wwww..|.wwwwww.|.wwwwww.|.wwwwww.|..wwww..|........|........",
    "player_edge": "........|...ww...|..wbbw..|.wbbbbw.|.wbbbbw.|..wbbw..|...ww...|........|........",
    "threat_edge": "........|........|...rr...|..rrrr..|..rrrr..|...rr...|........|........|........",
    "arm": "wwwwwwww|wwwwwwww|wwwwwwww|wwwwwwww|wwwwwwww|wwwwwwww|wwwwwwww|wwwwwwww|wwwwwwww",
}
# Two by two for the big ones: 16 x 18 points.
BIG = {
    "boss2": "..y..........y..|..yy...yy...yy..|..yoy.yooy.yoy..|..yooyooooyooy..|..yooooooooooy..|.ORRRRRRRRRRRRO.|.RrrrrrrrrrrrrR.|.RrwwrrrrrrwwrR.|.RrwkwrrrrwkwrR.|.RrwkwrrrrwkwrR.|.RrrwwrrrrwwrrR.|.RrrrrrrrrrrrrR.|.RrwkwkwkwkwwrR.|.RrkwkwkwkwkkrR.|..RrrrrrrrrrrR..|...RRRRRRRRRR...|................|................",
    "mega2": "................|.....EEEEEE.....|...EEeeeeeeEE...|..EeeeeeeeeeeE..|.EeeeeeeeeeeeeE.|.EeyyeeeeeeyyeE.|.EeykeeeeeekyeE.|.EeeeeeeeeeeeeE.|.EeeekeeeekeeeE.|.EeeeeeeeeeeeeE.|..EwkwkwkwkwwE..|..EkwkwkwkwkkE..|..EeeeeeeeeeeE..|...EEeeeeeeEE...|.....EEEEEE.....|................|................|................",
}


def rows(text): return np.array([[[int(COLOURS[p if p != "O" else "R"][i:i + 2], 16) for i in (0, 2, 4)] for p in row] for row in text.split("|")], float)


def main():
    letters, where = [], {}
    def lay(name, drawings): where[name] = len(letters); letters.extend(drawings)
    assert len(INKS) == 64 and len(set(INKS)) == 64, len(INKS)
    strays = {c for k in (*HINTED.values(), LEAVES, RAILS) for c in k if c not in INKS}
    if strays: print("not an ink, left out:", sorted(strays))
    lay("plain", [land(c, *p[:2], p[2]) for c in INKS for p in PLAIN])
    hints = {}
    for h, inks in HINTED.items():
        hints[h] = [-1] * 64
        for c in inks:
            if c in INKS: hints[h][INKS.index(c)] = len(letters); letters += [land(c, s, 0, 0, h) for s in range(-3, 4)]
    hints["x"] = [-1] * 64
    for c in RAILS: hints["x"][INKS.index(c)] = len(letters); letters += [land(c, s, 0, 0, "x") for s in (-1, 0, 1)]
    near = lambda c: INKS.index(min(RAILS, key=lambda r: sum((int(c[i:i + 2], 16) - int(r[i:i + 2], 16)) ** 2 for i in (0, 2, 4))))
    hints["x"] = [hints["x"][near(c)] for c in INKS]                       # a railway must be seen on any ground: where it has no letters of its own, those of the ground most like it
    hints["l"] = [-1] * 64
    for c in LEAVES: hints["l"][INKS.index(c)] = len(letters); letters += [land(c, s, e, v, "l") for s, e, v in LEAF]
    lay("front", [front(c, p) for c in INKS for p in (1, 2, 3, 4)])
    fronts = {}
    for h in FRONTS:
        fronts[h] = [-1] * 64
        for c in HINTED.get(h, LEAVES):
            if c in INKS: fronts[h][INKS.index(c)] = len(letters); letters += [front(c, p, h) for p in (1, 2, 3, 4)]
    fronts["w"] = [-1] * 64
    for c in INKS: fronts["w"][INKS.index(c)] = len(letters); letters += [front(c, p, "w") for p in (1, 2, 3, 4)]
    shadows = [0, EDGES.index((2, 0)), EDGES.index((0, 2)), EDGES.index((2, 2)), EDGES.index((3, 3)), EDGES.index((4, 0))]
    lay("water", [water(d, b, e) for d in range(5) for b in range(16) for e in shadows])
    marks = {}
    for k, text in MARKS.items(): a = rows(text); assert a.shape == (H, W, 3), (k, a.shape); marks[k] = len(letters); letters.append(a)
    for k, text in BIG.items():
        a = rows(text); assert a.shape == (2 * H, 2 * W, 3), (k, a.shape)
        for q, y, x in (("tl", 0, 0), ("tr", 0, W), ("bl", H, 0), ("br", H, W)): marks[f"{k}_{q}"] = len(letters); letters.append(a[y:y + H, x:x + W])
    marks["unknown"] = len(letters); letters.append(np.zeros((H, W, 3)) + (18, 20, 26))
    pages = math.ceil(len(letters) / 256); assert FIRST + pages * 256 <= 0xF900, "the free letters end at U+F8FF"
    size = 0
    for p in range(pages):
        im = np.zeros((256, 256, 4), "uint8")
        for i, a in enumerate(letters[p * 256:p * 256 + 256]): y, x = i // 16 * 16, i % 16 * 16; im[y:y + H, x:x + W, :3] = a.clip(0, 255); im[y:y + H, x:x + W, 3] = 255
        out = os.path.join(FONT, f"glyph_{(FIRST >> 8) + p:02X}.png"); Image.fromarray(im, "RGBA").save(out, optimize=True); size += os.path.getsize(out)
    code = lambda table: {k: [v if v < 0 else FIRST + v for v in t] for k, t in table.items()}
    js = ["// Made by make_map_ink.py: do not edit by hand. Where each letter of the sharp map lies (QoL_RP/font/glyph_E4.png and the pages after it).",
          f"export const INKS = {json.dumps(INKS)};",
          f"export const EDGES = {json.dumps(EDGES, separators=(',', ':'))};",
          f"export const PLAIN = {FIRST + where['plain']}, PLAIN_STEP = {len(PLAIN)}, FRONT = {FIRST + where['front']}, WATER = {FIRST + where['water']};",
          f"export const HINTS = {json.dumps(code(hints), separators=(',', ':'))};",
          f"export const FRONTS = {json.dumps(code(fronts), separators=(',', ':'))};",
          f"export const LEAF_EDGES = {json.dumps([e for e in range(1, len(EDGES)) if 5 not in EDGES[e]])};",
          f"export const MARKS = {json.dumps({k: chr(FIRST + v) for k, v in marks.items()}, separators=(',', ':'))};",
          f"export const PAGES = {pages}, LETTERS = {len(letters)};"]
    open(os.path.join(HERE, "scripts", "map_ink_data.js"), "w").write("\n".join(js) + "\n")
    print(len(letters), "letters on", pages, "pages,", round(size / 1024), "KB")


if __name__ == "__main__":
    main()
