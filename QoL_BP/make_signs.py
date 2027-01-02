#!/usr/bin/env python3
"""The stickers that lie on the map: small pixel drawings with a dark line, a pale edge and a light shadow. Writes the pictures
(QoL_RP/textures/ui/signs/s<number>.png) and the list of their numbers (scripts/sign_data.js). hud_gen.py lays them, map_signs.js says where.

  uv run -q --with pillow python make_signs.py        (from QoL_BP)

A drawing is 16 x 16 at most and has no outline of its own: line, edge and shadow are added here, the same for all. Told apart by outline first.
Each comes plain; those that can lead also with a golden edge; all but "you" also as a pile, for several in one place.
"""
import json
import math
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "QoL_RP", "textures", "ui", "signs")
SIZE, SCALE = 24, 2          # points of a drawing with its edges, and how many points of the file each takes

COLOURS = {
    "k": "#1d1a22", "w": "#ffffff", "W": "#d3d8de", "g": "#9aa1ab", "G": "#646b76",
    "r": "#e8413c", "R": "#a5242e", "K": "#ff9a8c", "o": "#ff8b2b", "O": "#c75a17", "y": "#ffd84a", "Y": "#d99a1e",
    "l": "#9be25a", "e": "#4fb543", "E": "#2c7a38", "c": "#8fe9f2", "b": "#4aa8f0", "B": "#2a67c4", "D": "#1c3f86",
    "p": "#c77bff", "P": "#7c35c9", "X": "#2c2146", "n": "#c98f55", "N": "#8d5a32", "M": "#573520", "s": "#f0b78d", "S": "#c9855c",
}
LINE, EDGE, GOLD = (29, 26, 34, 255), (255, 250, 236, 255), (255, 200, 40, 255)
SHADOW = (0, 0, 0, 96)

# Waypoints: the pictures a player can choose from, in the order of the page.
WAYPOINTS = {
"pin": """
.....rrrrrr.....
...rrKKrrrrRR...
...rKrrrrrrrR...
..rKrrwwwwrrrR..
..rKrwwwwwwrrR..
..rrrwwwwwwrrR..
..rrrwwwwwwrrR..
..rrrrwwwwrrRR..
...rrrrrrrrrR...
...rrrrrrrrRR...
....rrrrrrRR....
.....rrrrRR.....
......rrRR......
......rrRR......
.......rR.......
.......rR.......""",
"house": """
.......rr.......
......rKrR......
.....rKrrrR.GG..
....rKrrrrrRGG..
...rKrrrrrrrRG..
..rKrrrrrrrrrR..
.rKrrrrrrrrrrrR.
rRRRRRRRRRRRRRRR
..WwwwwwwwwwwW..
..WwwwwwwwbbwW..
..WwNNNwwwbbwW..
..WwNnNwwwwwwW..
..WwNnNwwwwwwW..
..WwNnNwwwwwwW..
..WwNnNwwwwwwW..
..GGGGGGGGGGGG..""",
"chest": """
..oooooooooooo..
.onnnnnnnnnnnnN.
.onnnnnnnnnnnnN.
.onnnnnnnnnnnnN.
.onnnnnnnnnnnnN.
.MMMMMMwwMMMMMM.
.oooooowWooooNN.
.onnnnnWgnnnnnN.
.onnnnnggnnnnnN.
.onnnnnnnnnnnnN.
.onnnnnnnnnnnnN.
.onnnnnnnnnnnnN.
.NNNNNNNNNNNNNN.""",
"mine": """
...ccccccc......
..cbbbbbbbbB....
..BBBBBBbbbbBN..
.........BbbnN..
.........nnbbB..
........nNNBbbB.
.......nNN.BbbB.
......nNN...BbB.
.....nNN....BbB.
....nNN.....BbB.
...nNN......BbB.
..nNN.......BB..
.nNN............
.NN.............""",
"sword": """
.............ccc
............cwwB
...........cwwbB
..........cwwbB.
.........cwwbB..
........cwwbB...
.......cwwbB....
.yY...cwwbB.....
.yyY.cwwbB......
..yyYwwbB.......
...yyYbB........
....yyY.........
...nNyyY........
..nNM.yyY.......
.nNM...YY.......
.NM.............""",
"star": """
.......yy.......
.......yy.......
......ywyY......
......ywyY......
.....ywwyyY.....
yyyyyywwyyYYYYYY
.yywwwwwyyyyyYY.
..yywwwyyyyyYY..
...yywyyyyyYY...
....yyyyyyYY....
...yyyyyyyyYY...
...yyyyYYyyyY...
..yyyyY..YyyYY..
..yyY......YYY..
.yY..........YY.""",
"heart": """
..rrrr....rrrr..
.rKKKrr..rrrrrR.
rKwwKrrrrrrrrrrR
rKwKrrrrrrrrrrRR
rKKrrrrrrrrrrrRR
rrrrrrrrrrrrrrRR
.rrrrrrrrrrrrRR.
..rrrrrrrrrrRR..
...rrrrrrrrRR...
....rrrrrrRR....
.....rrrrRR.....
......rrRR......
.......RR.......""",
"tree": """
.....lllee......
...lleeeeeeE....
..lleeeeeeeeEE..
.lleeEeeeeEeeEE.
.leeeeeeeeeeeEE.
.leeeeeEeeeeeEE.
.eeEeeeeeeEeEEE.
.eeeeeeeeeeeEEE.
..EeeeEeeEEEEE..
...EEEEMMEEEE...
......nNM.......
......nNM.......
......nNM.......
.....nnNMM......
....nnNNNMM.....""",
"farm": """
...y....y....y..
..yyY..yyY..yyY.
..yYY..yYY..yYY.
..yyY..yyY..yyY.
..yYY..yYY..yYY.
..yyY..yyY..yyY.
...Y....Y....Y..
...e....e....e..
..ee...ee...ee..
...eE...eE...eE.
...e....e....e..
nnnnnnnnnnnnnnnN
NnNnNnNnNnNnNnNN
MMMMMMMMMMMMMMMM""",
"boat": """
.......Mw.......
.......Mww......
.......Mwww.....
.......Mwwww....
.......Mwwwww...
.......MwwwwwW..
.......MwwwWWWW.
.......MWWWWWWW.
.......M........
ooooooooooooooo.
.onnnnnnnnnnnN..
..nnnnnnnnnNN...
...NNNNNNNNN....
bbcbbbcbbbcbbbcb
.BBB.BBB.BBB.BB.""",
"fire": """
........r.......
.......rr.......
......rrr...r...
.....rrorr.rr...
....rroorrrrr...
...rroooorroor..
...rooyooooorr..
..rrooyyoyoorr..
..rooyyyyyyoor..
..rooyywwyyoor..
..rrooywwyoorr..
...rrooyyoorr...
.nN..rrrrrr..nN.
..nnNN....NNNN..
....nnNNNNNN....
..nnNN....NNNN..""",
"flag": """
...nN...........
...nbbbb........
...nbccbbbbbbb..
...nbcbbbbbbbbB.
...nbbbbbbbbbB..
...nbbbbbbbbB...
...nbbbbbbbbbB..
...nBBBBbbbbbbB.
...nN..BBBBBBB..
...nN...........
...nN...........
...nN...........
...nN...........
...nN...........
..nnNN..........
.nnNNNM.........""",
}
# What the map knows by itself.
OWN = {
"home": """
.M..............
.M..............
.M..............
.M.wwwwW........
.MwwwwwWrrrrr...
.MwwwwwWrrrrrrr.
.MwwwwWWrrrrrrrM
.MWWWWWrrrrrrrrM
.Mrrrrrrrrrrrr RM
.MRRRRRRRRRRRRRM
.MNNNNNNNNNNNNNM
.MM..........MMM
.MM...........MM""",
"death": """
....wwwwwwww....
...wwwwwwwwwWg..
..wwwwwwwwwwWWg.
..wwkkkwwkkkwWg.
..wwkkkwwkkkwWg.
..wwkkwwwwkkwWg.
..wwwwwkkwwwwWg.
..WwwwwkkwwwwWg.
...Wwwwwwwwwgg..
....wkwkwkwWg...
....wkwkwkwWg...
....WWWWWWWgg...""",
"portal": """
XXXXXXXXXXXX
XGXXXXXXXXGX
XXPPPPPPPPXX
XXPpppppPPXX
XXpppPPppPXX
XXppPPPPppXX
XXppPppPppXX
XXppPppPPPXX
XXPppPPPPpXX
XXPPpppppPXX
XXPPPpppPPXX
XXpPPPPPPpXX
XXpppPPpppXX
XXXXXXXXXXXX
XGXXXXXXXXGX
XXXXXXXXXXXX""",
"gate": """
.....EEEEEE.....
...EEeeeeeeEE...
..EeelllllleeE..
.EellllkklllleE.
.EelllkkkkllleE.
EellllkwkkllllEE
EellllkkkkllllEE
EellllkkkkllllEE
EeelllkkkklllEEE
.EelllkkkkllEEE.
.EeellllkllEEEE.
..EeeellllEEEE..
...EEEEEEEEEE...
.....EEEEEE.....""",
"tower": """
.......yy.......
.......nN.......
......nnNN......
......nkkN......
.....nnnNNN.....
....MMMMMMMM....
....nnnnNNNN....
....nkknnkkN....
...MMMMMMMMMM...
...nnnnnnNNNN...
...nkknkknkkN...
..MMMMMMMMMMMM..
..nnnnnnnnNNNN..
..nnnnkkkknNNN..
..nnnnkkkknNNN..
.MMMMMMMMMMMMMM.""",
"cenote": """
....lleeeeee....
..lleGGGGGGeEE..
.leGGBBBBBBGGEE.
.eGGBBBBBBBBGGE.
leGBBbbbbbbBBGEE
eGGBbbcccbbbBGGE
eGGBbbbbbbbbBGGE
eGGBbbbbbccbBGGE
eGGBBbbbbbbBBGGE
.eGGBBBBBBBBGGE.
.EEGGGBBBBGGGEE.
..EEEGGGGGGEEE..
....EEEEEEEE....""",
"nest": """
.......nn.......
......nkkN......
......nnNN......
.....nnnnNN.....
....nnnnnNNN....
....nnnnnnNN....
...nnnkkkkNNN...
...nnkkkkkkNN...
..nnnkkkkkkNNN..
..nnnkkkkkkNNNN.
.nnnnnkkkknNNNN.
nnnnnnnnnnnNNNNN
MMMMMMMMMMMMMMMM""",
"boss": """
yY............yY
yYY..........yYY
.yYY.rrrrrr.yYY.
.yyYrrrrrrrryYY.
..yrrrrrrrrrrY..
..rrrrrrrrrrrR..
..rkkkrrrrkkkR..
..rkwwkrrkwwkR..
..rrkkkrrkkkrR..
..rrrrrkkrrrRR..
...rrrrrrrrRR...
...rwkwkwkwkR...
...RwkwkwkwkR...
....RRRRRRRR....""",
"player": """
....NNNNNNNN....
...NNNNNNNNNN...
...NNNNNNNNNM...
...NNssssssNM...
...NssssssssM...
...sswBssBwsS...
...sswBssBwsS...
...ssssSSsssS...
...sssMMMMssS...
....ssssssSS....
......ssSS......
...bbbbbbbbbB...
..bbbbbbbbbbBB..
.bbbbbbbbbbbbBB.
.bbBbbbbbbbbBBB.""",
"pet": """
....nn....nn....
...nnnN..nnnN...
...nnnN..nnnN...
nn.nnNN..nnNN.nn
nnN.NN....NN.nnN
nnnN........nnnN
nnNN..nnnn..nnNN
.NN..nnnnnn..NN.
....nnnnnnnN....
...nnnnnnnnnN...
..nnnnnnnnnnnN..
..nnnnnnnnnnnN..
..nnnnNNNNnnNN..
...NNN....NNN...""",
"goal": """
......nN........
.yyyyyyyyyyyy...
.yYYYYYYYYYYYy..
.yYkkYkYkYkkYYy.
.yYYYYYYYYYYYYYy
.yYkYkkYkkYkYYy.
.yYYYYYYYYYYYy..
.yyyyyyyyyyyy...
......nN........
......nN........
......nN........
......nN........
....eenNee......
...eeeeeeeeE....""",
"you": """
.......rr.......
......rrrr......
......rKrR......
.....rKrrrR.....
.....rKrrrR.....
....rKrrrrrR....
....rKrrrrrR....
...rKrrrrrrrR...
...rKrrrrrrrR...
..rKrrrrrrrrrR..
..rrrrRRRRrrrR..
.rrrRR....RRrrR.
.rRR........RRR.
.R............R.""",
}

# Creatures with a picture of their own, shown wherever a boss or a tame animal has a sign. To add one: its name, the identifiers it stands for (without
# "minecraft:", a pack's own with its prefix), and a drawing; then run this file. Whoever has none shows the picture of its kind: "boss" or "pet" above.
CREATURES = {
"horse": ("horse donkey mule skeleton_horse zombie_horse", """
......n..n......
.....nn.nnN.....
....MnnnnnN.....
...MMnnnnnnN....
...Mnnwknnnnn...
..MMnnkknnnnnn..
..MMnnnnnnnnnnN.
..MnnnnnnnnnkNN.
.MMnnnnnNNnnnNN.
.MMnnnnnN.NNNN..
.Mnnnnnnn.......
.Mnnnnnnnn......
MMnnnnnnnnn.....
MrrrrrrrrrrR....
MRRRRRyyRRRRR..."""),
"dog": ("wolf", """
.gg..........gG.
.gWg........gWG.
.gKWg......gWKG.
.gKWggggggggWKG.
.gWggggggggggWG.
..ggkkggggkkgG..
..ggkwggggwkgG..
..gggWwwwwWggG..
...gwwwkkwwwG...
...gwwkkkkwwG...
....wwwkkwwW....
....WwwwwwwW....
.....WWWWWW.....
...rrrrrrrrrR...
...RRRRyyRRRR..."""),
"cat": ("cat ocelot", """
.oo..........oO.
.oKo........oKO.
.oKKo......oKKO.
.oKooooOOooooKO.
.oooooOooOoooOO.
.oooooooooooooO.
.olkloooooolklO.
.olkloooooolklO.
.ooooowwwwooooO.
.wWoowwKKwwooWw.
..oowwwkkwwwoO..
..OoowwwwwwoOO..
...OOooooooOO..."""),
"parrot": ("parrot", """
.....rrrrr......
...rrKrrrrr.....
..rrKrrrrrrR....
..rrwwwwrrrrR...
.YYwwkkwrrrrR...
YyyYwkkwrrrrrR..
YyyYwwwwrrrrrR..
YY.YrrrrrrrrrR..
.Y.rrrrrrrryyR..
...rrrrrrryybbB.
...rrrrrrybbbbB.
....rrrryybbbBB.
....RrrrybbbBBD.
.....RRrbbbBBD..
......RRbbBBD..."""),
"warden": ("warden", """
.cB..........Bc.
ccbB........Bbcc
cbcB........Bcbc
.cbBDDDDDDDDBbc.
..cBDDDDDDDDBc..
...DDDDDDDDDD...
...DXXXXXXXXD...
...DXXXXXXXXD...
...DDDDDDDDDD...
...DwWwWwWwWD...
...DkkkkkkkkD...
...DWwWwWwWwD...
...DDDDDDDDDD...
....DDDDDDDD...."""),
"wither": ("wither", """
....XXXXXXXX....
....XGGGGGGX....
XXX.XGGGGGGX.XXX
XGX.XwwGGwwX.XGX
wXw.XwwGGwwX.wXw
XXX.XGGGGGGX.XXX
.X..XGGXXGGX..X.
.XXXXwXwwXwXXXX.
...XXXXXXXXXX...
.......XX.......
....WXXXXXXW....
.......XX.......
.....WXXXXW.....
.......XX......."""),
"dragon": ("ender_dragon", """
.gg..........gg.
..gG........Gg..
..XGXXXXXXXXGX..
..XXXXXXXXXXXX..
..XXGXXXXXXGXX..
..XppXXXXXXppX..
..XPpXXXXXXpPX..
..XXXXXXXXXXXX..
...XXGGGGGGXX...
...XGkGGGGkGX...
...XGGGGGGGGX...
...XwkwkwkwkX...
....kkkkkkkk....
....XXXXXXXX...."""),
}

# Only for the page Map Signs: the small marks of animals and monsters, what waits at the rim, and the old signs made of map points.
PAGE = {
"marks": """
..eeeeeeeeeeee..
.elleeleeeleeeE.
.eleeeeeleeeeeE.
.eekkkeeeekkkeE.
.eekkkeleekkkeE.
.lekkkeeeekkkeE.
.eeeeekkkkeeeeE.
.eeleekkkkeeleE.
.eeekkkkkkkkeeE.
.eeekkkkkkkkeeE.
.eeekkkkkkkkelE.
.elekkeeeekkeeE.
.eeeeeeeleeeeeE.
.eeEEEEEEEEEEEE.""",
"rim": """
.....wwwwww.....
...wwlleellww...
..wlleeeeeellw..
.wleeeeeeeeerrr.
.wleeeeeeeerKrrR
wleeeeeeeeerrrrR
wleeeeeeeeerrrrR
wleeeeeeeeeeRRRw
wleeeeeeeeeeeeew
.bbbeeeeeeeeeew.
bcbbbeeeeeeeeew.
bbbbBeeeeeeeew..
bbbbBeeeeeeww...
.BBBwwwwwwww....""",
"points": """
......wwww......
......wwww......
......WWWW......
......wwww......
......wwww......
.wwwwwrrrrwwwww.
.wwwwwrrrrwwwww.
.wwwwwrrrrwwwww.
.WWWWWrrrrWWWWW.
......wwww......
......wwww......
......WWWW......
......wwww......
......wwww......""",
}
OFF = ["pin", "home", "death", "portal", "tower", "nest", "player", "boss", "pet"]      # as they stand on the page while they are off
LEAD = [*WAYPOINTS, "home", "death", "goal"]
SMALL = {"player_far": "bbbbbb", "boss_far": "rrrrrr"}


def rgb(c):
    h = COLOURS[c]
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def read(art):
    rows = [r.replace(" ", "") for r in art.strip("\n").split("\n")]
    assert len(rows) <= 16 and max(map(len, rows)) <= 16, rows
    w = max(map(len, rows))
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    x0, y0 = (SIZE - w) // 2, (SIZE - 1 - len(rows)) // 2
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != ".":
                im.putpixel((x0 + x, y0 + y), rgb(c))
    return im


def grow(im, colour, corners):
    """A line of `colour` round everything that is there."""
    out, src = im.copy(), im.load()
    near = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if corners else [])
    for y in range(im.height):
        for x in range(im.width):
            if src[x, y][3] == 0 and any(0 <= x + a < im.width and 0 <= y + b < im.height and src[x + a, y + b][3] for a, b in near):
                out.putpixel((x, y), colour)
    return out


def sticker(art, edge=EDGE):
    return grow(grow(art, LINE, False), edge, True)


def shaded(im):
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", im.size, SHADOW), (1, 1), im.getchannel("A"))
    out.alpha_composite(im)
    return out


BADGE = (
    ".kkkkkk.",
    "kyywwyyk",
    "kyywwyyk",
    "kwwwwwwk",
    "kwwwwwwk",
    "kyywwyyk",
    "kyywwyyk",
    ".kkkkkk.",
)


def pile(im):
    """A plus in the upper right corner: there are several."""
    out = im.copy()
    for y, r in enumerate(BADGE):
        for x, c in enumerate(r):
            if c != ".":
                out.putpixel((SIZE - len(r) + x, y), rgb({"y": "B"}.get(c, c)))
    return out


def pointer(k):
    """A golden arrowhead for one of sixteen directions, 0 north, clockwise, drawn large and brought down."""
    n, a, big = 8, k * math.pi / 8, Image.new("L", (SIZE * 8, SIZE * 8), 0)
    from PIL import ImageDraw
    pts = [(0, -9.4), (4.7, 4.6), (0, 2.6), (-4.7, 4.6)]
    ImageDraw.Draw(big).polygon([((x * math.cos(a) - y * math.sin(a) + SIZE / 2) * n, (x * math.sin(a) + y * math.cos(a) + SIZE / 2) * n) for x, y in pts], fill=255)
    mask = big.resize((SIZE, SIZE), Image.BOX).point(lambda v: 255 if v >= 96 else 0)
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    im.paste(Image.new("RGBA", im.size, GOLD), (0, 0), mask)
    return sticker(im)


def faded(im):
    """Grey and half clear: switched off."""
    l = im.convert("L").point(lambda v: v * 6 // 10 + 20)
    return Image.merge("RGBA", (l, l, l, im.getchannel("A").point(lambda v: v * 6 // 10)))


def dot(row):
    n = len(row)
    return read("\n".join([f".{row[:n - 2]}.", *[row] * (n - 2), f".{row[:n - 2]}."]))


def main():
    os.makedirs(OUT, exist_ok=True)
    made, codes = [Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))], {"lead": {}, "one": {}, "pile": {}}

    def add(im):
        made.append(im)
        return 99 + len(made)

    art = {k: read(a) for k, a in {**WAYPOINTS, **OWN, **{k: a for k, (_, a) in CREATURES.items()}}.items()}
    for k, a in art.items():
        codes["one"][k] = add(shaded(sticker(a)))
        if k in LEAD:
            codes["lead"][k] = add(shaded(sticker(a, GOLD)))
        if k not in ("you", "goal"):
            codes["pile"][k] = add(shaded(pile(sticker(a))))
    for k, row in SMALL.items():
        codes["one"][k] = add(shaded(sticker(dot(row))))
    codes["pointer"] = add(shaded(pointer(0)))
    for i in range(1, 16):
        add(shaded(pointer(i)))
    assert len(made) <= 900, len(made)
    for old in os.listdir(OUT):
        os.remove(os.path.join(OUT, old))
    for i, im in enumerate(made):
        im.resize((SIZE * SCALE,) * 2, Image.NEAREST).save(os.path.join(OUT, f"s{100 + i}.png"), optimize=True)
    for k, a in {**art, **{k: read(a) for k, a in PAGE.items()}}.items():
        im = shaded(sticker(a))
        for name, one in ((k, im if k in PAGE else None), (f"{k}_off", faded(im) if k in PAGE or k in OFF else None)):
            if one:
                one.resize((SIZE * SCALE,) * 2, Image.NEAREST).save(os.path.join(OUT, f"{name}.png"), optimize=True)
    with open(os.path.join(ROOT, "QoL_BP", "scripts", "sign_data.js"), "w", encoding="utf-8") as f:
        f.write("// Written by make_signs.py, never by hand: the number of each sticker in textures/ui/signs. lead: golden edge, the sign that leads. pile: several in one place.\n")
        f.write(f"export const NONE = 100, POINTER = {codes.pop('pointer')};   // POINTER: north, then fifteen more clockwise\n")
        for name, table in (("ONE", codes["one"]), ("LEAD", codes["lead"]), ("PILE", codes["pile"])):
            f.write(f"export const {name} = {json.dumps(table)};\n")
        f.write(f"export const CREATURES = {json.dumps({i if ':' in i else 'minecraft:' + i: k for k, (ids, _) in CREATURES.items() for i in ids.split()})};   // identifier -> the picture in ONE and PILE\n")
        f.write(f"export const PICTURES = {json.dumps(list(WAYPOINTS))};   // what a waypoint can look like\n")
    print(len(made), "pictures")


if __name__ == "__main__":
    main()
