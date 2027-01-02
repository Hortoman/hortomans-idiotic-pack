#!/usr/bin/env python3
"""Every item icon of the pack, drawn in one hand (his order, 2026-12-30): 16 x 16, light from the upper left, each thing outlined in the dark of its own colour, five tones a material.
    python3 make_icons.py [SHEET.png]      writes QoL_RP/textures/items; with a name, also a sheet to look at them
A shape is a mask made of polygons, circles and thick lines in pixels; `solid` rounds and lights it. The other generators (make_lasers.py, make_chainsword.py...) call this at their end, so they never bring an old icon back."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, binary_erosion
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "QoL_RP", "textures", "items"); N, K = 16, 16
ramp = lambda *h: [tuple(int(x[i:i + 2], 16) for i in (0, 2, 4)) for x in h]                       # outline, dark, middle, light, shine
R = dict(iris=ramp("4a2c02", "8a5a04", "e0a80c", "ffd81e", "fffbd0"), violet=ramp("2b0f5c", "5a2bb0", "8b52e6", "c39cff", "f3eaff"), ball=ramp("4a2c34", "a88e88", "d6c8bc", "eee4da", "ffffff"), gold=ramp("5e3208", "a8620f", "e0a01f", "f8d24a", "fff6b8"), bronze=ramp("43200c", "87481c", "bd7631", "e0a35a", "ffdda0"), iron=ramp("2b2d36", "6a6d7a", "a3a7b3", "d5d9e0", "ffffff"), copper=ramp("4a1c0e", "9a4a2c", "cf7349", "f09c70", "ffd0ac"),
         leather=ramp("2c120a", "5a2a18", "834428", "a9623c", "d08a5a"), wood=ramp("2e1a0a", "5c3a1a", "86592c", "ad7d45", "d3a869"), bone=ramp("4d4430", "a89b78", "d9cfae", "f2ebd2", "ffffff"), gun=ramp("0f1016", "343748", "565b70", "7d8299", "b0b5c8"), rubber=ramp("08080c", "17171e", "26262f", "383844", "55556a"),
         flesh=ramp("6e2a2c", "b45a55", "e08f82", "f7b9a8", "ffe3d6"), bat=ramp("0b0812", "1d1628", "33284a", "4d3f6b", "74639a"), green=ramp("17300c", "3a6a1a", "5f9a2a", "8fc83f", "ccf07a"), navy=ramp("0b1430", "1c3166", "2d4f98", "4c78cc", "8db4f2"), coltan=ramp("1c2748", "3b5088", "6483bd", "9ab8e6", "e2efff"),
         wine=ramp("4a0a22", "93183f", "d42f63", "f7648e", "ffc0d0"), glass=ramp("26303c", "7f97a8", "b9d0dc", "e3f1f6", "ffffff"), amber=ramp("5c2a06", "c06a0c", "f0a01c", "ffcb4a", "fff0b0"), cloth=ramp("3c3f4a", "9ea3b2", "cdd1dc", "eef0f5", "ffffff"), cat=ramp("4a2208", "a85a1c", "dc8a38", "f5ad5c", "ffdba0"), cork=ramp("3a2412", "7d5530", "a97a48", "cfa26a", "ecca98"), egg=ramp("6b5232", "c2a878", "e6d6ab", "f7eecf", "ffffff"),
         red=ramp("4a0a0a", "a01818", "e63030", "ff7060", "ffd8d0"), blue=ramp("0a2058", "1c50b8", "3c8cff", "8cc4ff", "e4f4ff"), lime=ramp("0c4018", "1c9034", "3cdc50", "90ff98", "e8ffe8"), tome=ramp("220a06", "4a1c10", "70301c", "94482c", "c07048"), black=ramp("050507", "101015", "1e1e26", "34343f", "5a5a6a"))
class Icon:
    def __init__(s): s.a = np.zeros((N, N, 4), np.uint8)
    def mask(s, draw):
        im = Image.new("L", (N * K, N * K)); draw(ImageDraw.Draw(im)); return np.asarray(im, float).reshape(N, K, N, K).mean((1, 3)) > 127
    def solid(s, m, mat, bulge=2.2, line=True, flat=0.0, seed=None):
        """lights a mask as something round: the tone comes from how its surface leans, the rim from its outline"""
        r = R[mat]; pad = np.pad(m, 1); d = np.minimum(distance_transform_edt(pad), bulge); h = np.sqrt(np.maximum(0, bulge ** 2 - (bulge - d) ** 2)); gy, gx = np.gradient(h); l = (.62 * -(-gx) + .78 * gy)[1:-1, 1:-1] * (1 - flat); yy, xx = np.mgrid[0:N, 0:N]
        if m.any(): c = np.argwhere(m); l = l + .22 * (1 - ((yy - c[:, 0].min()) + (xx - c[:, 1].min())) / max(1, np.ptp(c[:, 0]) + np.ptp(c[:, 1])) * 2)
        if seed is not None: l = l + np.random.default_rng(seed).normal(0, .16, l.shape)
        t = np.digitize(l, (-.3, .16, .62)) + 1; rim = m & ~binary_erosion(pad)[1:-1, 1:-1] if line else np.zeros_like(m)
        for y, x in np.argwhere(m): s.a[y, x] = (*r[0 if rim[y, x] else t[y, x]], 255)
        return s
    def poly(s, pts, mat, **k): return s.solid(s.mask(lambda d: d.polygon([(x * K, y * K) for x, y in pts], fill=255)), mat, **k)
    def ball(s, x, y, rx, mat, ry=None, **k): ry = ry or rx; return s.solid(s.mask(lambda d: d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=255)), mat, **k)
    def tube(s, pts, w, mat, w2=None, **k):
        """a thick line, thinner at its end if w2 says so"""
        def f(d):
            P = np.array(pts, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
            for u in np.linspace(0, L[-1], 90): x, y = np.interp(u, L, P[:, 0]), np.interp(u, L, P[:, 1]); q = (w + ((w2 if w2 is not None else w) - w) * u / L[-1]) / 2; d.ellipse([(x - q) * K, (y - q) * K, (x + q) * K, (y + q) * K], fill=255)
        return s.solid(s.mask(f), mat, **k)
    def px(s, mat, tone, *pts):
        for x, y in pts: s.a[y, x] = (*(R[mat][tone] if isinstance(mat, str) else mat), 255)
        return s
    def rows(s, x0, y0, art, key):
        for y, row in enumerate(art):
            for x, c in enumerate(row):
                if c in key: q = key[c]; s.a[y0 + y, x0 + x] = (*(R[q[0]][q[1]]), 255) if q else (0, 0, 0, 0)
        return s
    def clear(s, *pts):
        for x, y in pts: s.a[y, x] = 0
        return s
line = lambda x0, y0, x1, y1: [(round(x0 + (x1 - x0) * i / max(abs(x1 - x0), abs(y1 - y0))), round(y0 + (y1 - y0) * i / max(abs(x1 - x0), abs(y1 - y0)))) for i in range(max(abs(x1 - x0), abs(y1 - y0)) + 1)]
# ---- weapons
def grip(i):
    """the king's handle: pommel, leather, gold"""
    i.tube([(3.4, 12.6), (6.4, 9.6)], 2.9, "leather"); i.px("leather", 1, (4, 11), (5, 12)).px("leather", 4, (4, 10)); i.ball(2.3, 13.7, 1.5, "gold"); return i
def chainsword():
    i = Icon(); i.tube([(7, 9), (9.4, 7.2), (12, 7.4), (14, 5.6), (13.9, 3), (11.6, 1.5)], 3.5, "bronze", 2.6); i.px("bronze", 4, (14, 5), (14, 4), (14, 3), (13, 2), (12, 1)).px("bronze", 3, (12, 8), (13, 7), (14, 6), (11, 8)).px("bronze", 1, (10, 7), (11, 6), (12, 5), (12, 4), (11, 3)); grip(i)
    i.tube([(4.9, 7.3), (8.7, 11.1)], 2.2, "gold"); i.px("iron", 3, (0, 15), (1, 14)).px("iron", 1, (0, 14)); return i
def eyed(stage):
    """1: the eye in the hilt, shut; 2: it opens, cracks; 3: the blade in pieces; 4: Humbaba's, all light"""
    path = [(7, 9), (9.4, 7.2), (12, 7.4), (14, 5.6), (13.9, 3), (11.6, 1.5)]
    if stage < 4: i = chainsword()
    else:
        i = Icon(); i.tube(path, 3.7, "violet", 2.6, bulge=1.4); i.px("violet", 4, (14, 5), (14, 4), (14, 3), (13, 2), (12, 1), (10, 7), (12, 7)).px("violet", 1, (11, 6), (12, 5), (12, 4)); grip(i); i.tube([(4.9, 7.3), (8.7, 11.1)], 2.2, "gold"); i.px("gun", 3, (0, 15), (1, 14)).px("gun", 1, (0, 14))
    if stage == 2: i.px("violet", 3, (10, 8), (11, 7), (13, 6), (13, 5), (14, 3), (12, 2)).px("violet", 1, (10, 7), (12, 6), (13, 3))
    if stage == 3:
        i.px("violet", 3, (9, 8), (10, 8), (10, 7), (12, 7), (12, 6), (13, 6), (13, 4), (13, 3), (12, 2), (12, 1)).px("violet", 4, (11, 7), (13, 5)).px("violet", 1, (9, 6), (11, 9), (14, 6), (14, 2))
        for x, y in ((15, 4), (15, 5), (11, 0)): i.a[y, x] = 0
        i.px("bronze", 2, (15, 7), (9, 4), (15, 1))
    x, y = 6, 9; i.px("ball", 0, (x, y - 1), (x + 1, y - 1), (x - 1, y), (x - 1, y + 1), (x + 2, y), (x + 2, y + 1), (x, y + 2), (x + 1, y + 2))
    if stage == 1: i.px("flesh", 1, (x, y), (x + 1, y)).px("flesh", 0, (x, y + 1), (x + 1, y + 1))
    else: i.px("ball", 4, (x, y), (x + 1, y + 1)).px("iris", 2 if stage == 2 else 3, (x + 1, y), (x, y + 1))
    return i
def eye():
    """torn out, seen a little from above: the ball, its veins, his golden iris with a slit, as it opens on the post and falls at the end, the nerve still on it"""
    i = Icon(); i.tube([(10, 10), (12.4, 11.6), (13, 13.4), (15, 14.6)], 2.4, "flesh", 1.2); i.px("wine", 1, (12, 12), (13, 14)); i.ball(6.9, 7, 6.2, "ball", bulge=2.6); i.ball(5.8, 7.2, 3.1, "iris", line=False); i.px("iris", 0, (3, 5), (3, 9), (8, 5), (8, 9), (5, 4), (6, 4), (5, 10), (6, 10)).px("black", 0, (5, 5), (5, 6), (5, 7), (5, 8), (5, 9), (6, 6), (6, 7), (6, 8)).px("ball", 4, (4, 5), (4, 4))
    i.px("red", 1, (10, 3), (10, 4), (11, 5), (9, 11), (8, 12), (11, 8), (11, 9), (3, 11), (4, 12)).px("red", 2, (11, 4), (10, 9), (5, 12)); return i
def chain_out():
    """only the chain: the sword is away, handle and all. Open rings and rings seen from the side, by turns"""
    i = Icon(); ring = [(2, 0, 4), (3, 0, 4), (4, 0, 3), (1, 1, 4), (4, 1, 2), (0, 2, 4), (4, 2, 2), (0, 3, 3), (3, 3, 1), (0, 4, 2), (1, 4, 1), (2, 4, 1)]
    for x, y in ((11, 0), (6, 5), (1, 10)): i.px("iron", 0, *[(x + a + 1, y + b + 1) for a, b, _ in ring if x + a < 15 and y + b < 15 and (a >= 3 or b >= 3)])
    for x, y in ((11, 0), (6, 5), (1, 10)): [i.px("iron", t, (x + a, y + b)) for a, b, t in ring]
    for x, y in ((12, 3), (7, 8)): i.px("iron", 0, (x + 1, y), (x, y + 1), (x - 1, y + 2), (x - 2, y + 3)).px("iron", 3, (x, y), (x - 1, y + 1), (x - 2, y + 2), (x - 3, y + 3))
    return i
def grip2(i): i.tube([(4.9, 7.3), (8.7, 11.1)], 2.2, "gold"); return i
def broken_hilt():
    i = Icon(); i.poly([(6.4, 7.4), (10, 3.6), (10.6, 5), (12.4, 2.6), (12.2, 5.2), (13.6, 5.2), (9, 9.8)], "bronze"); i.px("bronze", 4, (9, 5), (8, 6)).px("iron", 3, (14, 2), (12, 1)).px("bronze", 2, (15, 4)); grip(i); i.tube([(4.4, 6.8), (9.2, 11.6)], 2.6, "gold"); return i
SHOT = {"iron": "lime", "copper": "blue", "gold": "red"}
def gun(m):
    i = Icon(); c = SHOT[m]; i.poly([(9, 8), (12.4, 8), (13.6, 14.2), (10.2, 14.2)], "rubber"); i.px("rubber", 3, (10, 10), (11, 11), (11, 12)).px(m, 2, (11, 13), (12, 13)); i.px("gun", 1, (8, 9), (7, 10), (8, 11), (9, 11)).px(m, 3, (8, 10)); i.poly([(3, 4.6), (14.2, 4.6), (15, 6), (15, 8.6), (3, 8.6)], "gun", bulge=1.6)
    i.px(c, 4, *line(5, 4, 11, 4)).px(c, 2, (4, 4), (12, 4)).px(c, 3, (6, 4), (9, 4)).px("gun", 0, *line(5, 3, 12, 3)).px(m, 3, (4, 5), (8, 5), (13, 5)).px(m, 2, (4, 6), (8, 6), (13, 6)).px(m, 1, (4, 7), (8, 7), (13, 7)).px("rubber", 0, (6, 7), (10, 7), (11, 7)); i.px(m, 1, (2, 5), (2, 7)).px(m, 3, (2, 6)).px(c, 3, (1, 6)).px(c, 4, (0, 6)); return i
def shotgun(m, x0=0):
    art = ["................", "................", ".........oggo...", "oooooooooGhhGoo.", "MlMlllMllollmmoo", "GmMmmmMmmoNmNmmb", "oooooooooonmnmbbo"[:16], "MlMbBbMlloommdbBb", "GdMbbbMddoodddbbM"[:16], "oooBbBbooo.TbBooM"[:16], "...oooo...T.obBooo"[:16], "..........TToBbo..", "............obBo..", "............oMMo.."]; c = SHOT[m]
    key = {"o": ("gun", 0), "d": ("gun", 1), "m": ("gun", 2), "l": ("gun", 4), "g": (c, 2), "G": (c, 3), "h": (c, 4), "M": (m, 3), "b": ("rubber", 1), "B": ("rubber", 4), "N": ("coltan", 4), "n": ("coltan", 2), "T": (m, 1)}
    i = Icon(); i.rows(0, 1, [("." * x0 + q[x0:]) if x0 else q for q in (a[:16] for a in art)], key); return i
def rifle(m, x0=0):
    art = ["................", "................", "................", ".......bbb......", ".......bGb......", "...oggoooooo....", "oooohhollllooobb", "GMldbdMmmmmmMddb", "ooomdmMdddddMobB", "...oobooonTobobB", "....b.onno.oBo.b", "......oNno.obo..", ".....oGno...oMo.", ".....oMo........"]; c = SHOT[m]
    key = {"o": ("gun", 0), "d": ("gun", 1), "m": ("gun", 2), "l": ("gun", 4), "g": (c, 2), "G": (c, 3), "h": (c, 4), "M": (m, 3), "b": ("rubber", 1), "B": ("rubber", 4), "N": ("coltan", 4), "n": ("coltan", 2), "T": (m, 1)}
    i = Icon(); i.rows(0, 1, [("." * x0 + a[x0:]) if x0 else a for a in art], key); return i
def nailgun(m):
    """two rails, the nail between them, a slanted strip of nails"""
    art = ["................", ".......bbbbbbb..", "MMMMMMMobBBBBbo.", "ollolloommmmmmoM", "hGgGgGgomllllmoM", "oddoddooddddddoM", "MMMMMMMoooooooo.", "...ono.o.oobBoo.", "...oNno...obbo..", "....onNo..obBo..", "....oNno..obbo..", ".....oMo..oMMo.."]; c = SHOT[m]
    key = {"o": ("gun", 0), "d": ("gun", 1), "m": ("gun", 2), "l": ("gun", 4), "g": (c, 2), "G": (c, 3), "h": (c, 4), "M": (m, 3), "b": ("rubber", 1), "B": ("rubber", 4), "N": ("coltan", 4), "n": ("coltan", 2)}; return Icon().rows(0, 2, art, key)
def hose(m):
    """the keg on top, the fat nozzle, a drip"""
    i = Icon(); i.poly([(6, 2), (14, 2), (15, 4.5), (14, 7), (6, 7), (5, 4.5)], "tome", bulge=2.4); i.px(m, 3, (7, 2), (7, 3), (7, 4), (12, 2), (12, 3), (12, 4)).px(m, 1, (7, 5), (7, 6), (12, 5), (12, 6)); i.poly([(5, 7), (15, 7), (15, 10), (5, 10)], "gun", bulge=1.5); i.poly([(1, 7.2), (6, 7.2), (6, 9.8), (1, 9.8)], "gun", bulge=1.3); i.poly([(0, 6), (3, 6), (3, 11), (0, 11)], m, bulge=1.6); i.px("tome", 2, (0, 8), (0, 9)).px("tome", 3, (1, 11)).px("tome", 2, (1, 12)).px("tome", 1, (1, 13)); i.poly([(10, 10), (13.4, 10), (14.4, 15), (11, 15)], "rubber"); i.px("gun", 1, (8, 10), (8, 11), (9, 11)); return i
def poop(): i = Icon(); i.ball(8, 12.2, 6, "tome", 2.9, bulge=3); i.ball(8, 8.8, 4.3, "tome", 2.5, bulge=2.6); i.ball(8.2, 5.8, 2.6, "tome", 2, bulge=2); i.tube([(8.4, 4.6), (9.2, 2.8), (8, 2)], 1.6, "tome", 1); i.px("tome", 4, (5, 11), (6, 8), (7, 5)); return i
def poop_bomb():
    i = Icon(); i.ball(7.4, 9.4, 6, "tome", bulge=4); i.tube([(11, 5), (12.6, 3.2), (14, 3.4)], 1.3, "cork"); i.px("amber", 3, (14, 2), (15, 3)).px("amber", 4, (14, 3)).px("red", 3, (15, 2)); i.px("green", 3, (4, 8), (10, 10), (7, 13)).px("green", 2, (5, 8), (11, 10), (8, 13)).px("tome", 4, (5, 5), (4, 6)); return i
def postal(m, body=None):
    i = (body or shotgun)(m, 5); f = Icon(); f.tube([(7, 5), (8.6, 2.6), (7.8, 1)], 1.5, "cat", line=False); f.poly([(4.4, 5), (8, 4.6), (8, 9.8), (4.4, 9.8)], "cat"); f.px("cat", 0, (4, 11), (7, 11)).px("cat", 2, (4, 10), (7, 10)).px("cat", 1, (6, 5), (6, 6), (6, 7), (7, 8)); f.ball(2.9, 5.6, 2.9, "cat", 2.7); f.px("cat", 2, (0, 2), (1, 2), (5, 2)).px("cat", 0, (0, 1), (5, 1), (4, 2)).px("lime", 3, (1, 5), (3, 5)).px("black", 0, (1, 6), (3, 6)).px("wine", 3, (2, 7)).px("cat", 1, (2, 3), (2, 4)).px("cloth", 4, (1, 7), (3, 7))
    j = Icon(); j.a = i.a.copy(); w = f.a[..., 3] > 0; j.a[w] = f.a[w]; return j
# ---- faith and flesh
def communion():
    i = Icon(); i.ball(8, 8, 6.9, "egg", bulge=2.4); i.px("egg", 1, *line(8, 4, 8, 12), *line(5, 7, 11, 7)).px("wood", 2, *line(7, 4, 7, 12), *line(5, 6, 11, 6)).px("wood", 1, (7, 4), (7, 12), (5, 6), (11, 6)); i.px("egg", 1, (4, 10), (10, 11), (11, 4), (4, 4)); return i
def foreskin():
    i = Icon(); i.ball(8, 9.6, 6.4, "flesh", 4.6, bulge=3); i.ball(8, 6.6, 5.4, "flesh", 3.6, bulge=2.4); i.ball(8, 6.3, 3, "wine", 1.7, line=False); i.px("flesh", 0, *line(6, 5, 9, 5)).px("flesh", 1, (5, 6), (10, 6)).px("wine", 1, *line(6, 6, 9, 6)).px("flesh", 1, (4, 11), (6, 12), (9, 12), (11, 11)); return i
def necklace():
    i = Icon(); i.px("leather", 2, (2, 1), (2, 2), (3, 3), (3, 4), (4, 5), (4, 6), (5, 7), (13, 1), (13, 2), (12, 3), (12, 4), (11, 5), (11, 6), (10, 7)).px("leather", 0, (1, 1), (1, 2), (2, 3), (2, 4), (3, 5), (3, 6), (14, 1), (14, 2), (13, 3), (13, 4), (12, 5), (12, 6)).px("bone", 3, (3, 5), (12, 5)).px("bone", 1, (4, 7), (11, 7)); i.ball(8, 11.2, 4.6, "flesh", 4.2, bulge=2.4); i.ball(8, 9.6, 2, "wine", 1.1, line=False); i.px("flesh", 0, (7, 8), (8, 8)).px("gold", 3, (7, 7), (8, 7)).px("gold", 1, (6, 7), (9, 7)); return i
def phoenix_down():
    """one small black feather, the down at its root still glowing"""
    i = Icon(); i.poly([(13.6, 1), (14.6, 3.2), (12.4, 8.2), (8.2, 12), (5.4, 11.6), (5, 8.6), (8, 4.4)], "black", bulge=2.6); i.px("black", 3, *line(12, 3, 6, 10)).px("navy", 3, (9, 5), (8, 6), (11, 7), (9, 9)).px("black", 0, (12, 6), (10, 9), (7, 6)); i.ball(4.4, 11.6, 2.5, "amber", bulge=2); i.px("amber", 4, (4, 11), (3, 12), (5, 10), (6, 11)).px("gold", 4, (2, 10), (6, 13), (1, 13)).px("bone", 3, (3, 13), (2, 14), (1, 15)); return i
def tantalum_upgrade():
    """a slab of dark slate with a plate of tantalum let into it, and in the plate the print of a feather"""
    i = Icon(); i.poly([(2, 2.4), (5, 1), (11, 1), (14, 2.4), (14, 13), (11.4, 15), (4.6, 15), (2, 13)], "iron", bulge=1.6); i.a[..., :3] = (i.a[..., :3] * .42 + np.array((8, 10, 16))).astype(i.a.dtype) * (i.a[..., 3:] > 0); i.poly([(8, 2.6), (12.2, 8), (8, 13.6), (3.8, 8)], "coltan", bulge=2); i.px("black", 0, *line(5, 11, 10, 5), (7, 7), (8, 6), (9, 5), (10, 6), (9, 7), (8, 8), (9, 8), (7, 10), (8, 9)).px("coltan", 4, (6, 10), (7, 9), (8, 7)); i.px("coltan", 4, (3, 4), (12, 4), (3, 12), (12, 12)); return i
def kippa():
    i = Icon(); i.poly([(1, 11.6), (1.8, 7.6), (4.6, 4.4), (8, 3.4), (11.4, 4.4), (14.2, 7.6), (15, 11.6)], "cloth", bulge=4); i.px("cloth", 1, *line(8, 4, 8, 8), (5, 5), (5, 6), (4, 7), (4, 8), (11, 5), (11, 6), (12, 7), (12, 8)); i.poly([(.6, 9.6), (15.4, 9.6), (15.4, 12.6), (.6, 12.6)], "navy", bulge=1.4); i.px("cloth", 4, *[(x, 10 + (x // 1) % 2) for x in range(2, 14)]); return i
def dark_pact():
    i = Icon()
    for f in (1, -1): X = (lambda x: x) if f == 1 else (lambda x: 16 - x); i.poly([(X(6), 5.6), (X(3.4), 2), (X(.4), 1), (X(.8), 5), (X(0.2), 9.4), (X(2.6), 7.6), (X(3.6), 10), (X(6), 8)], "bat")
    i.poly([(4.6, 3.6), (11.4, 3.6), (11.6, 9), (8, 14.8), (4.4, 9)], "flesh", bulge=3); i.px("red", 2, (6, 6), (9, 6)).px("red", 3, (6, 5), (9, 5)).px("flesh", 0, (5, 4), (10, 4), (7, 9), (8, 9), (6, 8), (9, 8)).px("bat", 0, (4, 2), (5, 3), (11, 2), (10, 3)).px("bat", 3, (4, 3), (11, 3)).px("red", 1, (7, 14), (8, 15)); return i
def dead_bat():
    i = Icon()
    for f in (1, -1): X = (lambda x: x) if f == 1 else (lambda x: 16 - x); i.poly([(X(6.4), 6), (X(3), 3.2), (X(.4), 5), (X(.6), 12.4), (X(2.4), 10.4), (X(3.4), 13.4), (X(5), 10.8), (X(6.6), 12)], "bat", bulge=1.6); i.px("bat", 0, *[(int(X(3)) - (f < 0), y) for y in (5, 6, 7, 8, 9, 10)])
    i.ball(8, 9.6, 2.9, "bat", 4.2, bulge=2.6); i.ball(8, 5, 3.1, "bat", 2.9, bulge=2.4); i.px("bat", 2, (5, 1), (5, 2), (10, 1), (10, 2)).px("bat", 0, (4, 1), (11, 1), (6, 2), (9, 2)).px("red", 3, (6, 4), (9, 4)).px("red", 1, (6, 5), (9, 5)).px("bone", 4, (7, 7), (8, 7)).px("wine", 2, (8, 8), (8, 9)).px("bat", 3, (7, 10), (7, 12)); return i
# ---- bottles, books, tools
def bottle(splash):
    i = Icon(); i.ball(8, 10.6, 5.2, "glass", 4.9, bulge=1.8); i.ball(8, 11, 4.1, "wine", 3.7, line=False, bulge=3); i.px("wine", 4, (5, 9), (6, 8)).px("glass", 4, (4, 8), (4, 9)).px("wine", 3, (10, 13), (9, 10), (7, 12)).px("wine", 1, *line(6, 8, 10, 8)); i.poly([(6, 2.6), (10, 2.6), (10, 7), (6, 7)], "glass", bulge=1.2); i.px("flesh", 0, *line(4, 3, 11, 3), *line(4, 6, 11, 6), (3, 4), (3, 5), (12, 4), (12, 5)).px("flesh", 3, *line(4, 4, 11, 4)).px("flesh", 2, *line(4, 5, 11, 5)).px("flesh", 4, (5, 4), (6, 4)).px("flesh", 1, (10, 5), (11, 5), (11, 4), (7, 5)); i.poly([(6, 0), (10, 0), (10, 3), (6, 3)], "cork", bulge=1.2)
    if splash: i.px("glass", 0, (2, 6), (3, 7), (13, 6), (12, 7)).px("glass", 3, (3, 6), (12, 6)).px("wine", 3, (1, 4), (14, 3), (14, 9)).px("wine", 2, (1, 8), (15, 6)); 
    return i
def pheromone():
    i = Icon(); i.poly([(5, 4.6), (11, 4.6), (11.8, 6), (11.8, 15), (4.2, 15), (4.2, 6)], "glass", bulge=1.6); i.poly([(5.2, 7.2), (10.8, 7.2), (10.8, 14), (5.2, 14)], "amber", line=False, bulge=3); i.px("amber", 4, (5, 7), (6, 7), (7, 9), (9, 11), (6, 12)).px("amber", 1, (10, 13), (9, 13), (8, 13)).px("tome", 1, (8, 10), (7, 11), (8, 11), (8, 12)).px("glass", 4, (5, 8), (5, 9)); i.poly([(5, 1.6), (11, 1.6), (10.4, 5), (5.6, 5)], "cork", bulge=1.4); i.px("amber", 3, (13, 3), (2, 6)).px("amber", 2, (14, 5), (3, 3)); return i
def book(mat, emblem):
    i = Icon(); i.poly([(2, 1), (13.4, 1), (14, 2), (14, 15), (2, 15)], mat, bulge=1.4); i.px("bone", 2, *line(4, 13, 13, 13)).px("bone", 3, *line(4, 12, 13, 12)).px("bone", 1, *[(x, 13) for x in (5, 8, 11)]).px(mat, 0, *line(3, 11, 13, 11), *line(3, 14, 13, 14)).px(mat, 1, *line(4, 2, 4, 10)).px(mat, 3, *line(3, 2, 3, 13)); i.px("gold", 2, (5, 2), (13, 2), (5, 10), (13, 10)).px("gold", 3, (12, 2), (6, 2), (12, 10), (6, 10)); emblem(i); return i
def tome(): return book("tome", lambda i: i.px("gold", 3, (7, 5), (8, 4), (10, 4), (11, 5), (8, 7), (9, 6), (10, 7), (9, 7), (8, 8), (9, 8), (10, 8)).px("gold", 1, (8, 5), (10, 5), (7, 6), (11, 6), (7, 8), (11, 8), (9, 9)).px("gold", 4, (9, 7)))          # a paw
def menu(): return book("navy", lambda i: (i.ball(9.5, 6.5, 3.4, "gold", bulge=1.4), i.ball(9.5, 6.5, 2.3, "cloth", line=False, flat=.6), i.px("red", 2, (9, 5), (10, 4), (9, 4)).px("red", 1, (9, 6)).px("navy", 2, (9, 7), (9, 8), (10, 8)).px("navy", 0, (10, 7), (10, 6))))         # a compass
def radio():
    i = Icon(); i.px("iron", 3, *line(12, 0, 12, 4)).px("iron", 1, *line(13, 1, 13, 4)).px("red", 2, (12, 0)); i.tube([(3.4, 5), (3.4, 2.6), (10, 2.6), (10, 5)], 1.2, "iron", line=False, flat=.5); i.poly([(1, 4), (15, 4), (15, 15), (1, 15)], "leather", bulge=1.6); i.poly([(2.2, 5), (13.8, 5), (13.8, 8), (2.2, 8)], "lime", line=False, bulge=1.2); i.px("lime", 0, *line(3, 5, 12, 5)).px("red", 2, (8, 6), (8, 7)).px("lime", 4, (3, 6), (5, 6), (11, 6)); i.ball(5.6, 11.4, 3.1, "black", bulge=1.4); i.px("iron", 2, (4, 10), (6, 10), (5, 11), (7, 11), (4, 12), (6, 12)); i.ball(11.6, 11.4, 1.8, "gold", bulge=1.6); return i
def whistle(m):
    i = Icon(); i.tube([(2.8, 13.2), (11.6, 4.4)], 4.6, "bone"); i.tube([(8.2, 7.8), (10.2, 5.8)], 5.2, m, bulge=2.4); i.poly([(11, 2), (14.2, 5.2), (15.4, 3.4), (12.8, .8)], "bone"); i.px("bone", 0, (5, 9), (6, 9), (5, 10)).px("black", 0, (6, 10)).px("leather", 2, (1, 11), (0, 10), (0, 9), (1, 8)).px("leather", 3, (2, 7)).px("bone", 1, (3, 13), (4, 12)); return i
def reins():
    i = Icon(); i.tube([(2.4, 15), (2.6, 9), (5, 5.4), (8, 4.4), (11, 5.4), (13.4, 9), (13.6, 15)], 2.6, "leather"); i.tube([(3.6, 9.4), (12.4, 9.4)], 2.4, "leather"); i.tube([(5, 5.4), (8, 1.6), (11, 5.4)], 2, "leather"); i.ball(3, 9.4, 2, "gold"); i.ball(13, 9.4, 2, "gold"); i.clear((3, 9), (12, 9)) if False else i.px("leather", 0, (2, 9), (13, 9)); i.px("iron", 3, (7, 9), (8, 9)).px("iron", 1, (6, 9), (9, 9)).px("leather", 4, (2, 12), (13, 12), (6, 4)); return i
def glasses():
    i = Icon(); i.px("black", 1, *line(2, 3, 2, 5), *line(13, 3, 13, 5), (3, 2), (12, 2)).px("black", 3, (2, 3), (13, 3))
    for x in (.4, 8.6): i.poly([(x, 5), (x + 7, 5), (x + 7, 12), (x, 12)], "black", bulge=1.2); i.poly([(x + 1.3, 6.4), (x + 5.8, 6.4), (x + 5.8, 10.6), (x + 1.3, 10.6)], "glass", line=False, flat=.8); X = int(x + 1.6); i.px("glass", 4, (X + 1, 7), (X, 8), (X + 2, 7), (X + 1, 8), (X, 9)).px("coltan", 3, (X + 3, 9), (X + 3, 10), (X + 2, 10), (X + 3, 8))
    i.poly([(6, 6), (10, 6), (10, 9), (6, 9)], "cloth", bulge=1.2); i.px("cloth", 1, (7, 8), (8, 7)); return i                     # held together with tape: he asked for nerd idiots
def mantis():
    i = Icon(); i.px("green", 1, (4, 0), (5, 1), (5, 2), (6, 3), (11, 0), (10, 1), (10, 2), (9, 3)).px("green", 3, (4, 1), (11, 1)); i.poly([(2.6, 4), (13.4, 4), (11, 11), (9.2, 14), (6.8, 14), (5, 11)], "green", bulge=3); i.ball(2.9, 5.2, 2.7, "lime", 3.2, bulge=2.6); i.ball(13.1, 5.2, 2.7, "lime", 3.2, bulge=2.6); i.px("black", 0, (3, 6), (12, 6)).px("amber", 3, (7, 5), (8, 5), (7, 4)).px("green", 0, (6, 11), (9, 11), (7, 13), (8, 13)).px("tome", 0, (6, 14), (9, 14), (6, 15), (9, 15)).px("tome", 2, (7, 14), (8, 14)); return i
# ---- stones and small life
def raw_coltan():
    i = Icon(); i.poly([(4, 2.6), (8, 1.4), (12, 3), (13, 7), (8, 8.6), (3.4, 7)], "coltan", bulge=2.6, seed=3); i.poly([(1, 7), (5, 5.8), (8.6, 8.4), (8, 13), (4, 14.4), (1, 12)], "coltan", bulge=2.6, seed=5); i.poly([(8, 7), (12, 5.8), (15, 8.4), (14.6, 12.4), (11, 14.4), (7.6, 12.6)], "coltan", bulge=2.6, seed=8); i.px("tome", 1, (5, 4), (10, 5), (3, 11), (12, 11), (6, 9)).px("tome", 3, (4, 11), (11, 4)).px("coltan", 4, (3, 8), (10, 8), (7, 3)); return i
def tantalum(): i = Icon(); i.poly([(5, 4.4), (11.4, 2.4), (15.4, 5.6), (9, 8)], "coltan", bulge=9, line=True); i.rows(0, 3, ["..........ooo...", ".......oollllo..", "....ooollhhlllo.", ".oolllhhhllllloo", "ohhllllllllloomo", "olhhlllllloommdo", "olmhlllloommmddo", "olmmhloommmmddo.", "odmmmommmmddoo..", ".oddmommddoo....", "...oodddoo......", ".....ooo........"], {c: ("coltan", k) for c, k in zip("odmlh", range(5))}); return i
def nugget(): return Icon().rows(3, 4, ["...ooo....", "..olhlo...", ".olhhlmoo.", "olhllmmdlo", "ollmmmddmo", "olmmdddddo", ".ommddddo.", "..oooooo.."], {c: ("coltan", k) for c, k in zip("odmlh", range(5))})
def ant_egg(): i = Icon(); i.ball(8.2, 5, 3.5, "egg", 4.2, bulge=3); i.ball(4.4, 10.4, 3.7, "egg", 4.1, bulge=3); i.ball(11.6, 10.6, 3.8, "egg", 4.2, bulge=3); i.px("egg", 4, (7, 3), (3, 8), (10, 8), (10, 9)).px("tome", 3, (12, 12), (5, 12)); return i
def larva():
    i = Icon()
    for x, y, r in ((13, 11.2, 2.1), (11.4, 9, 2.7), (8.8, 7.8, 3.1), (6, 8.2, 3), (3.9, 10.2, 2.6)): i.ball(x, y, r, "egg", bulge=2.6)
    i.ball(2.8, 12.4, 2, "tome"); i.px("amber", 3, (2, 12)).px("tome", 2, (5, 12), (7, 12), (9, 12)).px("egg", 4, (8, 6), (5, 7), (11, 8)); return i
def painting():
    """his painting stays as it is; only the frame is new"""
    old = Image.open(os.path.join(HERE, "banners_src", "..", "design", "foreskin_painting_16.png")) if os.path.exists(os.path.join(HERE, "design", "foreskin_painting_16.png")) else Image.open(os.path.join(OUT, "qol_foreskin_painting.png")); a = np.asarray(old.convert("RGBA")); i = Icon(); i.poly([(0, 1), (16, 1), (16, 15), (0, 15)], "gold", bulge=2); i.a[3:13, 2:14] = a[3:13, 2:14]; i.px("gold", 0, *line(2, 3, 13, 3), *line(2, 3, 2, 12)).px("gold", 4, (0, 1), (1, 2), (15, 14), (8, 1), (7, 2)).px("gold", 1, *line(2, 13, 13, 13), *line(14, 3, 14, 12)); return i
ICONS = {"chainsword": chainsword, "chainsword_out": chain_out, "humbaba_eye": eye, "chainsword_eyed": lambda: eyed(1), "chainsword_glimmer": lambda: eyed(2), "chainsword_breaking": lambda: eyed(3), "chainsword_awake": lambda: eyed(4), "broken_hilt": broken_hilt, "communion": communion, "foreskin": foreskin, "kippa": kippa, "dark_pact": dark_pact, "dead_bat": dead_bat, "regen_potion": lambda: bottle(False), "splash_regen_potion": lambda: bottle(True), "pheromone": pheromone, "tome": tome, "mod_menu": menu, "portable_radio": radio,
         "copper_whistle": lambda: whistle("copper"), "gold_whistle": lambda: whistle("gold"), "reins": reins, "glasses": glasses, "mantis_head": mantis, "raw_coltan": raw_coltan, "tantalum": tantalum, "tantalum_upgrade": tantalum_upgrade, "tantalum_nugget": nugget, "ant_egg": ant_egg, "larva": larva, "foreskin_painting": painting, "foreskin_necklace": necklace, "phoenix_down": phoenix_down, "poop": poop, "poop_bomb": poop_bomb,
         **{f"{k}_{m}": (lambda f=f, m=m: f(m)) for k, f in (("laser_gun", gun), ("laser_shotgun", shotgun), ("postal_shotgun", postal), ("laser_rifle", rifle), ("nailgun", nailgun), ("chocolate_hose", hose), ("postal_rifle", lambda m: postal(m, rifle))) for m in SHOT}}
def main(sheet=None):
    new = {n: Image.fromarray(f().a) for n, f in ICONS.items()}
    for n, im in new.items(): im.save(os.path.join(OUT, f"qol_{n}.png"))
    if sheet:
        new["boogie_bomb"] = Image.open(os.path.join(OUT, "qol_boogie_bomb.png")); W = 9; S = Image.new("RGB", (W * 170, (len(new) + W - 1) // W * 178), (139, 139, 139)); d = ImageDraw.Draw(S)
        for k, (n, im) in enumerate(new.items()): x, y = k % W * 170, k // W * 178; b = im.resize((128, 128), 0); S.paste(b, (x + 4, y + 4), b); b = im.resize((32, 32), 0); S.paste(b, (x + 134, y + 100), b); d.text((x + 4, y + 136), n, fill="black")
        S.save(sheet)
    return len(new)
if __name__ == "__main__": print(main(sys.argv[1] if len(sys.argv) > 1 else None), "icons")
