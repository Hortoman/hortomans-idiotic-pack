"""The guns in the hand, second look (T52, his picks of 2026-12-31): few big boxes that remind of a big pistol, a police shotgun and a short rifle with a handle on top without copying one, and ONE part that moves on each, `slide`. -z is forward; the grip stands where it always stood, so the pose set on his screenshot holds.
Sheet of held.py plus parts: every part is a bone the attachable moves. python3 tools/guns_view.py draws them. The versions he chose from: guns3.py."""
import held
held.RAMP.update(wooden=held.hexes("3a2410", "5e3c1c", "86592c", "ad7d45", "d3a869"), stone=held.hexes("3c3c40", "5c5c62", "7e7e84", "a2a2a8", "cacace"), diamond=held.hexes("0c5a5a", "1c9a94", "3cd8cc", "9af4ea", "f0ffff"), netherite=held.hexes("1a1618", "302a2e", "4a4248", "6a6068", "a0949c"), choco=held.hexes("1e0e06", "3c1e0e", "5e3218", "84502c", "b8855a"))
# The bone everything hangs on is called `kick`, NEVER `body`: a held model takes over the pose of the player's own bones of the same name (that is how armour works), and from 2.95.0 to 2.98.0 no gun was seen in the hand
class Gun(held.Sheet):
    def __init__(s, dense=4, seed=3): super().__init__(dense, seed); s.at, s.parts, s.pivots = "kick", [], {"kick": (0, -1.5, 1.5)}
    def part(s, name, pivot=(0, 0, 0)): s.at = name; s.pivots[name] = pivot; return s
    def box(s, *a, **k): super().box(*a, **k); s.parts.append(s.at); return s
    def bones(s, root):
        cubes, W, H = s.cubes(); out = [root]
        for n, p in s.pivots.items(): out.append({"name": n, "parent": "gun" if n == "kick" else "kick", "pivot": list(p), "cubes": [c for c, q in zip(cubes, s.parts) if q == n]})
        return out, W, H
    def tube(s, x, y, z, r, l, mat, kind=None):
        """eight even sides out of four boxes; r is half the width"""
        e = r * .4142
        for a in (0, 45, 90, 135): t = .02 * (a // 45); s.box((x - r, y - e, z - t), (2 * r, 2 * e, l + 2 * t), mat, (0, 0, a) if a else None, (x, y, z), kind=kind)
        return s
    def star(s, z, w, y=0):
        s.part("flash", (0, y, z)); s.box((-.8 * w, y - .8 * w, z - 2.2 * w), (1.6 * w, 1.6 * w, 2.2 * w), "shot", kind="glow")
        for a in (0, 45, 90, 135): s.box((-2.3 * w if a % 90 == 0 else -1.5 * w, y - .22 * w, z - .9 * w), (4.6 * w if a % 90 == 0 else 3 * w, .44 * w, .55 * w), "shot", (0, 0, a) if a else None, (0, y, z), kind="glow")
        return s
def lamp(s, w, y, z, h=.6, l=1.6):
    s.part("lamp", (0, y, z + l / 2)); [s.box((x, y - h / 2, z), (.12, h, l), "shot", kind="glow") for x in (-w - .1, w - .02)]; s.part("kick")
def heat(s, w, y, z, l=4.2, h=.42):
    """one strip that fills from the back to the front"""
    [s.box((x, y - h / 2 - .12, z - l - .12), (.08, h + .24, l + .24), "black") for x in (-w - .06, w - .02)]; s.part("heat", (0, y, z)); [s.box((x, y - h / 2, z - l), (.12, h, l), "shot", kind="glow") for x in (-w - .12, w)]; s.part("kick")
def grip(s, w=1.7, tall=3.4, lean=15, deep=1.9, mat="polymer", base=True):
    t, p = (lean, 0, 0), (0, -.8, 1); s.box((-w / 2, -.7 - tall, .05), (w, tall, deep), mat, t, p, kind="hatch")
    if base: s.box((-w / 2 - .08, -.95 - tall, 0), (w + .16, .4, deep + .1), "metal", t, p)
def guard(s, z=-2, l=2.2, drop=1.7): s.box((-.22, -.9 - drop, z), (.44, .28, l), "steel"); s.box((-.22, -.9 - drop, z), (.44, drop, .28), "steel"); s.box((-.17, -2, z + l * .52), (.34, 1.1, .28), "metal", (-15, 0, 0))
def pump(s, y, z, w=2.5, h=1.9, l=3.8, ribs=3):
    s.part("slide", (0, y, z)); s.box((-w / 2, y - h / 2, z), (w, h, l), "polymer"); [s.box((-w / 2 - .1, y - h / 2 - .1, z + .45 + k * (l - .9 - .4) / (ribs - 1)), (w + .2, h + .2, .4), "steel") for k in range(ribs)]; s.part("kick")
BLADES = ("wooden", "stone", "copper", "iron", "golden", "diamond", "netherite")
def strap(s, y, z):
    """two bands and a steel shoe that hold the handle of a chainsword. The sword itself is its own model, the very one he holds in the hand (make_lasers.py, `chain_on`)"""
    s.part("strap", (0, y, z)); s.box((-.55, y - .9, z - 1.6), (1.1, 1.9, .6), "steel"); s.box((-.55, y - .9, z + .1), (1.1, 1.9, .6), "steel"); s.box((-.75, y - 1, z - 1.7), (1.5, .4, 2.5), "metal"); return s.part("kick")
def bayonet(s, y, z, k=1):
    """one blade for each thing a sword is made of, all in the same place; the attachable shows the one that is in the off hand (v.b). z: where it leaves the gun, y: under the barrel"""
    for n in BLADES:
        s.part("blade_" + n, (0, y, z)); m = "gold" if n == "golden" else n
        s.box((-.2 * k, y - .75 * k, z - 8 * k), (.4 * k, 1.5 * k, 8.8 * k), m); s.box((-.17 * k, y - .53 * k, z - 8.53 * k), (.34 * k, 1.06 * k, 1.06 * k), m, (45, 0, 0), (0, y, z - 8 * k)); s.box((-.55 * k, y - 1 * k, z + .6 * k), (1.1 * k, 2 * k, .7 * k), "steel")
    return s.part("kick")
# where a chainsword goes on each gun: position, turn (added to the quarter turn it has at rest) and size of the bone `blade`, for the middle of its handle
CHAIN = {"gun": ((0, -.6, -9.5), (0, 0, 0), .62), "shotgun": ((0, -.45, -13), (0, 0, 0), .72), "rifle": ((0, -.1, -13), (0, 0, 0), .72), "nailgun": ((0, -.75, -12), (0, 0, 0), .72), "hose": ((0, -.45, -12.2), (0, 0, 0), .72), "postal": ((0, 2.55, -23.2), (0, 90, -104), .62), "postal_rifle": ((0, 2.55, -23.2), (0, 90, -104), .62)}
def in_teeth(s, z, y=.95):
    """the cat's way: the handle between its teeth, the blade out to one side, a little down so that it stays clear of the crosshair"""
    for n in BLADES:
        s.part("blade_" + n, (0, y, z)); m = "gold" if n == "golden" else n; t, p = (0, 0, -17), (0, y, z)
        s.box((-1.7, y - .3, z - .3), (4.1, .6, .6), "leather", t, p, kind="wrap"); s.box((2.3, y - .45, z - .45), (.5, .9, .9), "metal", t, p); s.box((-2.2, y - 1, z - .5), (.6, 2, 1), "steel", t, p)
        s.box((-8, y - .7, z - .2), (5.9, 1.4, .4), m, t, p); s.box((-9, y - .7, z - .17), (1.1, .75, .34), m, t, p); s.box((-8.5, y - .1, z - .17), (.6, .5, .34), m, t, p)
    return s.part("kick")
def handgun():
    """a slab: A of guns3.py as fat as its B. The long top slides, the short front with the muzzle stands still"""
    s = Gun(5); b = s.box; b((-1.05, -1, -6.4), (2.1, 1.1, 8.2), "steel"); b((-1.25, .1, -7), (2.5, 1.5, 1.9), "metal"); b((-.85, 1.55, -7), (1.7, .5, 1.9), "metal"); b((-.85, .2, -5.2), (1.7, 1.2, 6.6), "polymer"); b((-.6, .25, -7.12), (1.2, 1.2, .2), "black"); b((-.38, .47, -7.2), (.76, .76, .15), "shot", kind="glow"); b((-.15, 2, -6.7), (.3, .35, .45), "steel")
    grip(s, 1.95, 3.5, 16, 2.3); guard(s); b((-.28, .6, 2), (.56, 1.05, .5), "steel", (-20, 0, 0))
    s.part("slide", (0, 1, 0)); b((-1.32, .08, -5.1), (2.64, 1.65, 7.2), "metal"); b((-.9, 1.7, -5.1), (1.8, .42, 7.2), "steel"); b((-1.38, .3, .5), (2.76, 1.2, 1.1), "polymer", kind="hatch")
    bayonet(s, -1.6, -6.2, .85); strap(s, -1.75, -6.2); lamp(s, 1.07, -.45, -4.7, .55, 2.1); return s.star(-7.2, 1, .85)
def shotgun(cat=False):
    """C of guns3.py: a square shield round the barrel with light behind its holes. The pump slides"""
    s = Gun(4); b = s.box; b((-1.15, -.95, -3), (2.3, 2.5, 5.2), "steel"); b((-1.25, .55, -10.6), (2.5, 1.15, 8), "metal"); b((-.95, .2, -10.9), (1.9, 1.5, .5), "steel"); b((-.6, .55, -11), (1.2, .8, .2), "shot", kind="glow"); s.tube(0, -.55, -10, .6, 7.2, "steel")
    [b((x, .85, -9.6 + k * 1.9), (.1, .5, 1.2), "shot", kind="glow") for x in (-1.32, 1.22) for k in range(3)]; grip(s, 1.8, 3.3, 20); guard(s); b((-.35, .2, 2.2), (.7, .7, 3), "steel"); b((-.8, -1.5, 5), (1.6, 3, .6), "polymer"); pump(s, -.6, -8.8, 2.4, 1.8)
    if cat: in_teeth(s, -22.15); s.part("cat", (0, -4, -12)); held.the_cat(s)
    else: strap(bayonet(s, -1.6, -9.6), -1.75, -9.4)
    lamp(s, 1.17, .5, -2.2, .7, 2); return s.star(-11.1, 1.3, .95) if not cat else s.star(-21.9, 1.5, 1.2)
def rifle(cat=False):
    """B of guns3.py with the barrel of C, and the magazine in front of the grip, towards the muzzle (his word, twice, 2026-12-31). The metal collar at the root of the barrel slides: it stands where the eye is"""
    s = Gun(4); b = s.box; b((-1.25, -1.15, -4.4), (2.5, 2.3, 10.4), "steel"); b((-1.32, -1.9, 5.6), (2.64, 3.3, .5), "metal"); b((-1.2, -1.85, 3), (2.4, .9, 2.8), "polymer"); s.tube(0, 0, -10.6, .55, 6.4, "steel"); b((-.65, -.65, -11), (1.3, 1.3, .8), "metal"); b((-.3, -.3, -11.12), (.6, .6, .2), "shot", kind="glow")
    b((-.7, 2, -4), (1.4, .75, 7.6), "polymer"); b((-.7, 1.1, -4), (1.4, 1, 1.2), "polymer"); b((-.7, 1.1, 2.4), (1.4, 1, 1.2), "polymer"); t, q = (-10, 0, 0), (0, -1, -3.2); b((-.8, -4.4, -4.25), (1.6, 3.5, 2), "cell", t, q); b((-.88, -4.7, -4.33), (1.76, .4, 2.16), "metal", t, q)
    grip(s, 1.8, 3, 12, 2, base=False); guard(s, -2.1, 2.3); s.part("slide", (0, 0, -6)); b((-.85, -.85, -7.4), (1.7, 1.7, 3.2), "metal"); s.part("kick"); heat(s, 1.25, .5, .6, 4.6)
    if cat: in_teeth(s, -22.15); s.part("cat", (0, -4, -12)); held.the_cat(s)
    else: strap(bayonet(s, -1.25, -9.6), -1.4, -9.4)
    lamp(s, 1.27, -.45, -4.1, .6, 2.2); return s.star(-11.2, 1) if not cat else s.star(-21.9, 1.05, 1.2)
def nailgun():
    """nailgun and railgun in one: two rails with the nail between them, light that fills the gap while it charges, a slanted strip of nails. The square nose slides"""
    s = Gun(4); b = s.box; b((-1.2, -1.15, -3.4), (2.4, 2.75, 6), "steel"); b((-1.3, -1.25, 2.4), (2.6, 2.95, .5), "metal"); b((-.75, 1.6, -2.6), (1.5, .7, 4.6), "polymer")
    b((-.95, .85, -11), (1.9, .75, 7.8), "metal"); b((-.95, -1.15, -11), (1.9, .75, 7.8), "metal"); b((-.6, -.5, -10.4), (1.2, 1.4, 7.2), "black"); b((-.2, .02, -11.7), (.4, .4, 1.6), "iron"); [b((-1.05, -1.25, z), (2.1, 2.95, .5), "steel") for z in (-7.9, -5.4)]
    t, q = (-24, 0, 0), (0, -1, -4); b((-.55, -5, -5.1), (1.1, 4.2, 1.8), "cell", t, q); b((-.65, -5.3, -5.2), (1.3, .4, 2), "metal", t, q)
    grip(s, 1.8, 3.2, 14, 2.1); guard(s, -2.1, 2.3); s.part("slide", (0, 0, -9)); b((-1.2, -1.4, -10.3), (2.4, 3.25, 1.1), "steel"); s.part("kick")
    s.part("coil", (0, .2, -3.4)); [b((x, -.12, -10.4), (.14, .64, 7), "shot", kind="glow") for x in (-.68, .54)]; s.part("kick")
    strap(bayonet(s, -1.9, -8.6), -2.05, -8.4); lamp(s, 1.22, .3, -2.8, .7, 2.2); return s.star(-11.4, 1.1, .2)
def hose():
    """a keg of the stuff on top, a fat nozzle, a bent pipe between them. The collar on the nozzle slides"""
    s = Gun(4); b = s.box; b((-1.1, -1.1, -3.6), (2.2, 2.1, 6.4), "steel"); s.tube(0, 2.05, -3.4, 1.3, 5.8, "choco"); [s.tube(0, 2.05, z, 1.42, .5, "metal") for z in (-2.9, 1.3)]; b((-.45, 3.2, -1.6), (.9, .6, 1.6), "metal")
    b((-.5, .9, -5.1), (1, 1, 2.2), "polymer", (35, 0, 0), (0, 1.5, -4)); s.tube(0, 0, -9.6, .85, 6.2, "steel"); s.tube(0, 0, -11, 1.2, 1.6, "metal"); b((-.65, -.65, -11.12), (1.3, 1.3, .2), "choco"); [b((x, y, -11), (w, h, .9), "choco") for x, y, w, h in ((-.5, -1.75, .35, .8), (.2, -2.1, .4, 1.2))]
    grip(s, 1.8, 3.1, 14, 2.1); guard(s, -2.1, 2.3); s.part("slide", (0, 0, -7)); b((-1.05, -1.05, -7.6), (2.1, 2.1, 2.2), "metal"); s.part("kick"); heat(s, 1.1, -.1, 1.4, 4.4)
    strap(bayonet(s, -1.6, -8.8), -1.75, -8.6); lamp(s, 1.12, -.85, -3, .4, 2); return s.star(-11.2, .8)
SLIDE = {"gun": 2, "shotgun": 2.6, "rifle": 1.8, "nailgun": 1.6, "hose": 1.4}          # how far the one moving part goes
KINDS = {"gun": handgun, "shotgun": shotgun, "postal": lambda: shotgun(True), "rifle": rifle, "postal_rifle": lambda: rifle(True), "nailgun": nailgun, "hose": hose}
