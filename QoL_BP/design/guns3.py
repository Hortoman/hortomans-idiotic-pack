"""T52, fourth round (his order, 2026-12-31, 12:32): simpler guns that remind of a bullpup rifle with a carrying handle, a police shotgun and a big heavy pistol, without copying one. Three versions of each, he picks.
Rules: few big boxes, one part that moves (`slide`), a light for the ability, on the rifle one strip for the heat. The colours he likes stay: dark steel, metal trim, one glow. Not in the pack yet.
python3 tools/guns_pick.py OUTDIR draws them."""
from guns2 import Gun
def lamp(s, w, y, z, h=.6, l=1.6):
    s.part("lamp", (0, y, z + l / 2)); [s.box((x, y - h / 2, z), (.12, h, l), "shot", kind="glow") for x in (-w - .1, w - .02)]; s.part("body")
def heat(s, w, y, z, l=4.2, h=.42):
    """one strip that fills from the back to the front"""
    [s.box((x, y - h / 2 - .12, z - l - .12), (.08, h + .24, l + .24), "black") for x in (-w - .06, w - .02)]; s.part("heat", (0, y, z)); [s.box((x, y - h / 2, z - l), (.12, h, l), "shot", kind="glow") for x in (-w - .12, w)]; s.part("body")
def grip(s, w=1.7, tall=3.4, lean=15, deep=1.9, mat="polymer", base=True):
    t, p = (lean, 0, 0), (0, -.8, 1); s.box((-w / 2, -.7 - tall, .05), (w, tall, deep), mat, t, p, kind="hatch")
    if base: s.box((-w / 2 - .08, -.95 - tall, 0), (w + .16, .4, deep + .1), "metal", t, p)
def guard(s, z=-2, l=2.2, drop=1.7): s.box((-.22, -.9 - drop, z), (.44, .28, l), "steel"); s.box((-.22, -.9 - drop, z), (.44, drop, .28), "steel"); s.box((-.17, -2, z + l * .52), (.34, 1.1, .28), "metal", (-15, 0, 0))
# ---- the heavy pistol: a slab of a barrel, a big raked grip
def pistol(v):
    s = Gun(5); b = s.box
    if v == "A":                                                                       # the barrel stands still, only the back half slides
        b((-.9, -.95, -6.4), (1.8, 1, 8), "steel"); b((-1.05, 0, -7), (2.1, 1.25, 1.9), "metal"); b((-.65, 1.2, -7), (1.3, .5, 1.9), "metal"); b((-.7, .15, -5.2), (1.4, 1, 6.6), "polymer"); b((-.5, .2, -7.12), (1, 1, .2), "black"); b((-.3, .4, -7.2), (.6, .6, .15), "shot", kind="glow"); b((-.12, 1.7, -6.7), (.24, .35, .4), "steel")
        grip(s, 1.8, 3.6, 17, 2.1); guard(s); b((-.25, .5, 1.9), (.5, 1, .5), "steel", (-20, 0, 0))
        s.part("slide", (0, 1, 0)); b((-1.12, -.02, -5.1), (2.24, 1.4, 7), "metal"); b((-.7, 1.35, -5.1), (1.4, .42, 7), "steel"); b((-1.18, .1, .6), (2.36, 1, .9), "polymer", kind="hatch"); lamp(s, .92, -.45, -4.6, .5, 2); return s.star(-7.2, .9, .7), -7.2
    if v == "B":                                                                       # one fat block, all of it slides
        b((-.95, -1, -5.4), (1.9, 1.1, 7.2), "polymer"); b((-.75, .15, -6.3), (1.5, 1.5, .8), "steel"); b((-.45, .45, -6.42), (.9, .9, .2), "shot", kind="glow"); grip(s, 1.9, 3.3, 14, 2.3); guard(s)
        s.part("slide", (0, 1, 0)); b((-1.25, .05, -5.9), (2.5, 1.95, 7.9), "metal"); b((-.85, 1.95, -5.9), (1.7, .3, 7.9), "steel"); b((-1.31, .3, -.2), (2.62, 1.4, 1.5), "steel", kind="vents"); lamp(s, .97, -.45, -4.2, .5, 2); return s.star(-6.5, .9, .9), -6.5
    b((-.85, -.95, -4.6), (1.7, 1, 6.2), "steel"); b((-.6, .1, -8.2), (1.2, 1.2, 6.6), "steel"); b((-.85, -.05, -8.6), (1.7, 1.55, 1), "metal"); b((-.35, .35, -8.72), (.7, .7, .2), "shot", kind="glow")                  # C: long and lean, the light runs along the barrel
    b((-.3, 1.25, -7.6), (.6, .3, 2.6), "shot", kind="glow"); b((-.25, 1.6, -5), (.5, .2, 6.6), "steel"); grip(s, 1.6, 3.7, 19, 1.9); guard(s)
    s.part("slide", (0, 1, 0)); b((-1, 0, -5.2), (2, 1.65, 7.1), "metal"); b((-1.06, .25, .7), (2.12, 1.1, .8), "steel", kind="vents"); lamp(s, .87, -.45, -3.9, .5, 1.8); return s.star(-8.8, .85, .7), -8.8
# ---- the police shotgun: a box, two pipes one over the other, a ribbed pump
def pump(s, y, z, w=2.5, h=1.9, l=3.8, ribs=3):
    s.part("slide", (0, y, z)); s.box((-w / 2, y - h / 2, z), (w, h, l), "polymer"); [s.box((-w / 2 - .1, y - h / 2 - .1, z + .45 + k * (l - .9 - .4) / (ribs - 1)), (w + .2, h + .2, .4), "steel") for k in range(ribs)]; s.part("body")
def shotgun(v):
    s = Gun(4); b = s.box
    if v == "A":                                                                       # the wire stock folded over the top
        b((-1.25, -1.05, -3.2), (2.5, 2.7, 5.8), "steel"); b((-1.32, -1.1, -3.5), (2.64, 2.8, .4), "metal"); s.tube(0, .85, -11.2, .72, 8, "steel"); s.tube(0, -.6, -10.2, .58, 7, "steel"); b((-.85, .1, -11.5), (1.7, 1.5, .7), "metal"); b((-.4, .45, -11.62), (.8, .8, .2), "shot", kind="glow"); b((-.72, 1.45, -9.8), (1.44, .3, 6.2), "polymer", kind="vents")
        b((-.55, 1.95, -6.4), (1.1, .28, 8.6), "metal"); b((-.8, 1.1, 2.2), (1.6, 1.15, .4), "metal"); b((-.85, .9, -6.9), (1.7, 1.3, .5), "polymer"); grip(s, 1.8, 3.2, 20); guard(s); pump(s, -.55, -9.2); lamp(s, 1.27, .5, -2.3, .7, 2); return s.star(-11.7, 1.3, .85), -11.7
    if v == "B":                                                                       # short stock, everything fat
        b((-1.45, -1.15, -2.8), (2.9, 2.9, 5), "steel"); b((-1.52, -1.2, 1.9), (3.04, 3, .4), "metal"); s.tube(0, .8, -9.6, .95, 7, "steel"); s.tube(0, .8, -10, 1.1, .7, "metal"); b((-.5, .3, -10.1), (1, 1, .2), "shot", kind="glow"); s.tube(0, -.75, -9, .6, 6.4, "steel")
        grip(s, 1.9, 3.1, 16, 2); guard(s); b((-1, -1.6, 2.3), (2, 2.6, 3), "polymer"); b((-1.1, -1.75, 5.2), (2.2, 2.9, .4), "metal"); pump(s, -.7, -8.3, 3, 2.1, 4.2); lamp(s, 1.47, .5, -2, .8, 2.2); return s.star(-10.2, 1.4, .8), -10.2
    b((-1.15, -.95, -3), (2.3, 2.5, 5.2), "steel"); b((-1.25, .55, -10.6), (2.5, 1.15, 8), "metal"); b((-.95, .2, -10.9), (1.9, 1.5, .5), "steel"); b((-.6, .55, -11), (1.2, .8, .2), "shot", kind="glow"); s.tube(0, -.55, -10, .6, 7.2, "steel")            # C: a square shield round the barrel with light behind its holes
    [b((x, .85, -9.6 + k * 1.9), (.1, .5, 1.2), "shot", kind="glow") for x in (-1.32, 1.22) for k in range(3)]; grip(s, 1.8, 3.3, 20); guard(s); b((-.35, .2, 2.2), (.7, .7, 3), "steel"); b((-.8, -1.5, 5), (1.6, 3, .6), "polymer"); pump(s, -.6, -8.8, 2.4, 1.8); lamp(s, 1.17, .5, -2.2, .7, 2); return s.star(-11.1, 1.3, .95), -11.1
# ---- the short rifle: grip in the middle, magazine behind it, a handle along the top
def rifle(v):
    s = Gun(4); b = s.box
    if v == "A":                                                                       # the long straight handle
        b((-1.05, -1, -4.6), (2.1, 2, 11.6), "polymer"); b((-1.1, -1.7, 3.6), (2.2, 2.9, 3.6), "polymer"); b((-1.16, -1.8, 7), (2.32, 3.1, .45), "metal"); b((-.9, -.95, -7.2), (1.8, 1.6, 2.7), "steel"); s.tube(0, 0, -9.8, .42, 2.7, "steel"); b((-.6, -.6, -10.2), (1.2, 1.2, .9), "metal"); b((-.28, -.28, -10.32), (.56, .56, .2), "shot", kind="glow")
        b((-.45, 2.6, -5.4), (.9, .5, 9.6), "steel"); b((-.45, .9, -5.6), (.9, 2, .9), "steel", (-14, 0, 0), (0, 1, -5)); b((-.45, .9, 3.2), (.9, 2.1, .9), "steel", (16, 0, 0), (0, 1, 3.6)); b((-.7, -4.2, 3.9), (1.4, 2.8, 1.9), "cell", (-8, 0, 0), (0, -1.6, 4.8)); b((-.76, -4.5, 3.95), (1.52, .4, 1.95), "metal", (-8, 0, 0), (0, -1.6, 4.8))
        grip(s, 1.6, 3.1, 14, 1.8, base=False); guard(s, -2.3, 2.5); s.part("slide", (0, 1, -6)); b((-1, .55, -7.3), (2, .75, 2), "metal"); s.part("body"); heat(s, 1.05, .25, .8); lamp(s, 1.07, .25, 1.4, .55, 1.6); return s.star(-10.4, 1), -10.4
    if v == "B":                                                                       # a stubby one, the handle low and closed
        b((-1.25, -1.15, -4.4), (2.5, 2.3, 10.8), "steel"); b((-1.32, -1.9, 6), (2.64, 3.3, .5), "metal"); b((-1.2, -1.85, 3.4), (2.4, .9, 2.8), "steel"); s.tube(0, 0, -7.4, .75, 3.2, "steel"); s.tube(0, 0, -7.9, .95, .8, "metal"); b((-.4, -.4, -8), (.8, .8, .2), "shot", kind="glow")
        b((-.7, 2, -4), (1.4, .75, 7.6), "polymer"); b((-.7, 1.1, -4), (1.4, 1, 1.2), "polymer"); b((-.7, 1.1, 2.4), (1.4, 1, 1.2), "polymer"); b((-.8, -4.1, 3.6), (1.6, 2.5, 2.1), "cell"); b((-.88, -4.4, 3.52), (1.76, .4, 2.26), "metal"); b((-1, -1.9, -4.2), (2, .9, 2), "polymer", kind="hatch")
        grip(s, 1.8, 3, 12, 2, base=False); guard(s, -2.1, 2.3); s.part("slide", (0, 1.4, -1)); b((-.55, 1.12, -2.6), (1.1, .75, 2.1), "metal"); s.part("body"); heat(s, 1.25, .3, .6, 4); lamp(s, 1.27, .3, 1.3, .6, 1.7); return s.star(-8.1, 1.05), -8.1
    b((-.95, -.9, -5), (1.9, 1.9, 11.4), "steel"); b((-1, -1.7, 4.4), (2, 2.8, 2.3), "polymer"); b((-1.05, -1.8, 6.6), (2.1, 3, .4), "metal"); s.tube(0, 0, -10.6, .5, 5.8, "steel"); b((-.72, -.72, -7.4), (1.44, 1.44, 2.35), "metal"); b((-.65, -.65, -11), (1.3, 1.3, .8), "metal"); b((-.3, -.3, -11.12), (.6, .6, .2), "shot", kind="glow")                      # C: lean, the handle an arch with the light under it
    b((-.4, 2.5, -4.6), (.8, .45, 5.6), "metal"); b((-.4, .8, -6), (.8, 2.4, .7), "metal", (-38, 0, 0), (0, 1, -5.6)); b((-.4, .8, 2.2), (.8, 2.4, .7), "metal", (38, 0, 0), (0, 1, 2.6)); b((-.2, 2.25, -4.3), (.4, .25, 5), "shot", kind="glow"); b((-.65, -4.3, 3.2), (1.3, 3.2, 1.6), "cell", (-14, 0, 0), (0, -1.2, 4)); grip(s, 1.5, 3.2, 17, 1.7, base=False); guard(s, -2.2, 2.4)
    s.part("slide", (0, 1, -7)); b((-.8, .5, -9.6), (1.6, .75, 2), "steel"); s.part("body"); heat(s, .95, .2, .8); lamp(s, .97, .2, 1.4, .5, 1.6); return s.star(-11.2, .95), -11.2
GUNS = {"pistol": pistol, "shotgun": shotgun, "rifle": rifle}
BACK = {"pistol": 2, "shotgun": 2.6, "rifle": 2}          # how far the one moving part goes
