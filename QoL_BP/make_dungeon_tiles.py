#!/usr/bin/env python3
"""The dungeon map's own signs: draws QoL_RP/font/glyph_E3.png and writes scripts/dungeon_tiles.js. The page glyph_E2.png is full; a second page costs hud_screen.json nothing, since a label prints any letter.
Same cut as make_rei_atlas.py: a tile is 10 x 16 in a 16 x 16 box, the rest clear, two corners solid so that the game keeps the width.
A sign is 3 x 3 tiles, as wide as a corridor; on a phone one tile is only some six points high, too small for a shape. Each sign also has a small one for the legend.
    uv run -q --no-project --with pillow python QoL_BP/make_dungeon_tiles.py"""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw
BP = Path(__file__).resolve().parent; RP = BP.parent / "QoL_RP"; GW, GH, SS = 10, 16, 8
INK, PALE = (18, 17, 24), (250, 248, 240)
# floor of each kind of room: all of them lighter than the corridor (178, 154, 118), which is lighter than any rock
ROOMS = dict(room=(206, 188, 156), leaf=(160, 212, 132), egg=(240, 230, 204), chest=(244, 200, 104), bone=(190, 172, 170), crown=(244, 160, 150), drop=(150, 208, 236), meat=(226, 160, 120))

def pen(w, h, ground):
    im = Image.new("RGB", (w * SS, h * SS), ground); d = ImageDraw.Draw(im); X = lambda x: (x + 1) / 2 * w * SS; Y = lambda y: (y + 1) / 2 * h * SS
    class P:
        poly = staticmethod(lambda pts, c: d.polygon([(X(a), Y(b)) for a, b in pts], fill=c)); oval = staticmethod(lambda x, y, rx, ry, c: d.ellipse((X(x - rx), Y(y - ry), X(x + rx), Y(y + ry)), fill=c))
        box = staticmethod(lambda x0, y0, x1, y1, c: d.rectangle((X(x0), Y(y0), X(x1), Y(y1)), fill=c))
    return im, P
def turned(pts, a): c, s = math.cos(a), math.sin(a); return [(x * c - y * s, x * s + y * c) for x, y in pts]
ARROW = [(0, -.74), (.74, .12), (.3, .12), (.3, .74), (-.3, .74), (-.3, .12), (-.74, .12)]
def slope(up, ground, ink):
    def f(p): p.poly([(x, y if up else -y) for x, y in ARROW], ink)
    return ground, f
def air(way):                                            # chevrons, not an arrow: this carries you, you do not walk it
    def f(p):
        for k in (-.46, .04, .54) if way else (-.3, .3):
            if way: p.poly([(-.7, k + .2 * way), (0, k - .3 * way), (.7, k + .2 * way), (.7, k + .46 * way), (0, k - .04 * way), (-.7, k + .46 * way)], (120, 236, 250))
            else: p.box(-.66, k - .11, .66, k + .11, (120, 130, 140))
    return (14, 58, 74) if way else (40, 42, 48), f
def out(p):  p.poly([(-.62, .74), (-.62, -.2), (-.4, -.62), (0, -.78), (.4, -.62), (.62, -.2), (.62, .74)], PALE); p.poly([(-.34, .74), (-.34, -.12), (0, -.46), (.34, -.12), (.34, .74)], (22, 104, 56))
def shut(p): [p.box(x - .1, -.76, x + .1, .76, (255, 214, 120)) for x in (-.56, 0, .56)]; p.box(-.76, -.36, .76, -.14, (255, 214, 120)); p.box(-.76, .2, .76, .42, (255, 214, 120))
def crown(p): p.poly([(-.74, .56), (-.74, -.5), (-.34, 0), (0, -.72), (.34, 0), (.74, -.5), (.74, .56)], (255, 214, 72))
def egg(p):  p.oval(0, .06, .5, .7, PALE); p.oval(-.16, -.16, .12, .2, (214, 200, 168))
def leaf(p): p.poly([(-.7, .7), (-.62, -.1), (-.1, -.64), (.72, -.72), (.66, .06), (.1, .58), (-.4, .54)], (128, 222, 90)); p.poly([(-.74, .76), (-.6, .76), (.44, -.36), (.34, -.46)], (20, 60, 24))
def chest(p): p.box(-.74, -.5, .74, .62, (250, 186, 60)); p.box(-.74, -.08, .74, .06, INK); p.box(-.16, -.2, .16, .26, PALE)
def bone(p): p.poly(turned([(-.6, -.13), (.6, -.13), (.6, .13), (-.6, .13)], -.7), PALE); [p.oval(x, y, .24, .24, PALE) for x, y in ((.62, -.34), (.36, -.62), (-.62, .34), (-.36, .62))]
def drop(p): p.poly([(0, -.8), (.5, .1), (-.5, .1)], (120, 204, 255)); p.oval(0, .26, .53, .48, (120, 204, 255)); p.oval(-.18, .3, .12, .18, PALE)
def meat(p): p.poly(turned([(-.1, -.1), (.8, -.1), (.8, .1), (-.1, .1)], .75), PALE); p.oval(.6, .6, .2, .2, PALE); p.oval(-.2, -.2, .52, .5, (232, 104, 72)); p.oval(-.32, -.34, .16, .14, (255, 176, 140))
DARK = (30, 27, 38)
SIGNS = dict(up=slope(1, (30, 92, 176), PALE), down=slope(0, (255, 170, 70), INK), up_out=slope(1, (24, 142, 72), PALE), down_out=slope(0, (24, 142, 72), PALE), out=((24, 142, 72), out),
    air_up=air(1), air_down=air(-1), air_dead=air(0), shut=((96, 34, 34), shut), crown=(DARK, crown), egg=(DARK, egg), leaf=(DARK, leaf), chest=(DARK, chest), bone=(DARK, bone), drop=(DARK, drop), meat=(DARK, meat))
def sign(name, n):
    ground, f = SIGNS[name]; way = name.endswith("_out") or name == "out"; im, p = pen(GW * n, GH * n, (250, 248, 240) if way else INK); e = .13 if n == 3 else .2
    p.box(-1 + e, -1 + e, 1 - e, 1 - e, ground)
    class Q: poly = staticmethod(lambda pts, c: p.poly([(x * .84, y * .84) for x, y in pts], c)); oval = staticmethod(lambda x, y, a, b, c: p.oval(x * .84, y * .84, a * .84, b * .84, c)); box = staticmethod(lambda a, b, c, d, k: p.box(a * .84, b * .84, c * .84, d * .84, k))
    f(Q); return im.resize((GW * n, GH * n), Image.LANCZOS)
def me(k):                                               # the player, looking k eighths round from south by west, as the game counts a turn; the ninth from the side
    im, p = pen(GW * 3, GH * 3, (*INK,)); a = k * math.pi / 4 + math.pi; p.oval(0, 0, .97, .97, PALE); p.oval(0, 0, .84, .84, INK); p.poly(turned([(0, -.8), (.56, .56), (0, .26), (-.56, .56)], a), (244, 44, 52)) if k < 8 else (p.oval(0, -.4, .24, .24, (244, 44, 52)), p.box(-.34, -.1, .34, .62, (244, 44, 52))); return im.resize((GW * 3, GH * 3), Image.LANCZOS)
def grain(rgb, seed, d=6):
    im = Image.new("RGB", (GW, GH)); r = seed
    for i in range(GW * GH): r = (r * 1103515245 + 12345) & 0x7FFFFFFF; v = (r >> 16) % (2 * d + 1) - d; im.putpixel((i % GW, i // GW), tuple(max(0, min(255, c + v)) for c in rgb))
    return im
def fog():  im = grain((34, 33, 42), 5, 2); d = ImageDraw.Draw(im); [d.rectangle((x, y, x + 2, y + 3), fill=(148, 136, 116)) for x, y in ((1, 1), (6, 1), (1, 9), (6, 9))]; return im
def hole(): im = grain((74, 80, 96), 6); d = ImageDraw.Draw(im); d.polygon([(4, 0), (8, 4), (5, 8), (9, 12), (5, 15), (1, 11), (3, 7), (0, 3)], fill=(236, 214, 170)); return im
def block(): im = grain((112, 84, 62), 7); d = ImageDraw.Draw(im); d.line((0, 0, 9, 15), fill=(250, 240, 220), width=2); d.line((9, 0, 0, 15), fill=(250, 240, 220), width=2); return im
def pip(c, edge): im = Image.new("RGB", (GW, GH), edge); ImageDraw.Draw(im).rectangle((1, 2, 8, 13), fill=c); return im
if __name__ == "__main__":
    page = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); code = 0; T = {}
    def put(im):
        global code
        page.paste(im.convert("RGBA"), (code % 16 * 16, code // 16 * 16)); code += 1; return chr(0xE300 + code - 1)
    cut = lambda im: "".join(put(im.crop((c * GW, r * GH, c * GW + GW, r * GH + GH))) for r in range(3) for c in range(3))
    T["FLOOR"] = {k: put(grain(v, 11 + i)) for i, (k, v) in enumerate(ROOMS.items())}
    T["MARK"] = dict(fog=put(fog()), hole=put(hole()), block=put(block()), here=put(pip((255, 236, 150), PALE)), been=put(pip((150, 136, 112), INK)), dark=put(pip((44, 42, 52), (92, 88, 100))))
    T["SIGNS"] = {k: cut(sign(k, 3)) for k in SIGNS}; T["SMALL"] = {k: put(sign(k, 1)) for k in SIGNS}; T["ME"] = [cut(me(k)) for k in range(9)]
    assert code <= 256, code
    page.save(RP / "font" / "glyph_E3.png", optimize=True); esc = lambda v: json.dumps(v, ensure_ascii=True).replace("\\ue3", "\\uE3")
    js = ["// Written by QoL_BP/make_dungeon_tiles.py, do not edit by hand. The dungeon map's own tiles, QoL_RP/font/glyph_E3.png (U+E300..U+E3FF): %d of 256 used." % code,
          "// FLOOR: a room's ground, by its sign. MARK: single tiles. SIGNS: nine tiles each, row by row. SMALL: the same in one tile, for the legend. ME: the player on the big map, by eighths of a turn from south, and a ninth for the view from the side."]
    for k, v in T.items():
        js.append(f"export const {k} = [\n  " + ",\n  ".join(map(esc, v)) + ",\n];" if isinstance(v, list) else f"export const {k} = {{\n" + "".join(f"  {a}: {esc(b)},\n" for a, b in v.items()) + "};")
    (BP / "scripts" / "dungeon_tiles.js").write_text("\n".join(js) + "\n"); print(code, "tiles", (RP / "font" / "glyph_E3.png").stat().st_size, "bytes")
