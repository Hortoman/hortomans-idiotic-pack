"""The guns of the overhaul (T52): fat, few big shapes, one thing that moves on each. -z is forward. The grip stands where the old one stood, so the pose set on his screenshot still holds.
Sheet of held.py plus parts: every part is a bone the attachable moves. python3 tools/guns_view.py draws them, still and in the middle of a shot."""
import held
held.RAMP.update(wooden=held.hexes("3a2410", "5e3c1c", "86592c", "ad7d45", "d3a869"), stone=held.hexes("3c3c40", "5c5c62", "7e7e84", "a2a2a8", "cacace"), diamond=held.hexes("0c5a5a", "1c9a94", "3cd8cc", "9af4ea", "f0ffff"), netherite=held.hexes("1a1618", "302a2e", "4a4248", "6a6068", "a0949c"))
class Gun(held.Sheet):
    def __init__(s, dense=4, seed=3): super().__init__(dense, seed); s.at, s.parts, s.pivots = "body", [], {"body": (0, -1.5, 1.5)}
    def part(s, name, pivot=(0, 0, 0)): s.at = name; s.pivots[name] = pivot; return s
    def box(s, *a, **k): super().box(*a, **k); s.parts.append(s.at); return s
    def bones(s, root):
        cubes, W, H = s.cubes(); out = [root]
        for n, p in s.pivots.items(): out.append({"name": n, "parent": "gun" if n == "body" else "body", "pivot": list(p), "cubes": [c for c, q in zip(cubes, s.parts) if q == n]})
        return out, W, H
    def image(s, swap=None):
        """what glows is drawn a little see-through: the glowing material reads that as light of its own, the plain one still draws it whole"""
        import numpy as np; from PIL import Image
        a = np.array(super().image(swap)); _, _, at = s.lay()
        for n, (i, f, w, h, mat, kind) in enumerate(s.f):
            if kind == "glow": x, y = at[n]; a[y:y + h, x:x + w, 3] = held.GLOWS
        return Image.fromarray(a)
    def tube(s, x, y, z, r, l, mat, kind=None):
        """eight even sides out of four boxes; r is half the width"""
        e = r * .4142
        for a in (0, 45, 90, 135): t = .02 * (a // 45); s.box((x - r, y - e, z - t), (2 * r, 2 * e, l + 2 * t), mat, (0, 0, a) if a else None, (x, y, z), kind=kind)
        return s
    def star(s, z, w, y=0):
        s.part("flash", (0, y, z)); s.box((-.8 * w, y - .8 * w, z - 2.2 * w), (1.6 * w, 1.6 * w, 2.2 * w), "shot", kind="glow")
        for a in (0, 45, 90, 135): s.box((-2.3 * w if a % 90 == 0 else -1.5 * w, y - .22 * w, z - .9 * w), (4.6 * w if a % 90 == 0 else 3 * w, .44 * w, .55 * w), "shot", (0, 0, a) if a else None, (0, y, z), kind="glow")
        return s
def grip(s, w=1.9, z=0):
    b = s.box; t = (15, 0, 0); p = (0, -.8, 1); b((-w / 2, -4, .05 + z), (w, 3.4, 2), "polymer", t, p, kind="hatch"); b((-w / 2 - .12, -4.4, -.05 + z), (w + .24, .55, 2.2), "metal", t, p)
    b((-.28, -2.75, -2), (.56, .3, 2.3), "steel"); b((-.28, -2.7, -2.1), (.56, 1.8, .3), "steel"); b((-.2, -2.2, -.95), (.4, 1.3, .3), "metal", (-18, 0, 0))
def lamp(s, w, y, z, h=.95, l=1.5):
    """the light that says the ability is ready. On both flanks, near the front: in first person you see one side and the top, never the back (drawn and seen, 2026-12-31). w: half the width of the gun there"""
    s.part("body"); [s.box((x, y - h / 2 - .2, z - .2), (.14, h + .4, l + .4), "black") for x in (-w - .12, w - .02)]
    s.part("lamp", (0, y, z + l / 2)); [s.box((x, y - h / 2, z), (.16, h, l), "shot", kind="glow") for x in (-w - .24, w + .08)]; s.part("body")
BLADES = ("wooden", "stone", "copper", "iron", "golden", "diamond", "netherite")
def strap(s, y, z):
    """two bands and a steel shoe that hold the handle of a chainsword. The sword itself is its own model, the very one he holds in the hand (make_lasers.py, `chain_on`)"""
    s.part("strap", (0, y, z)); s.box((-.55, y - .9, z - 1.6), (1.1, 1.9, .6), "steel"); s.box((-.55, y - .9, z + .1), (1.1, 1.9, .6), "steel"); s.box((-.75, y - 1, z - 1.7), (1.5, .4, 2.5), "metal"); return s.part("body")
def bayonet(s, y, z, k=1):
    """one blade for each thing a sword is made of, all in the same place; the attachable shows the one that is in the off hand (v.b). z: where it leaves the gun, y: under the barrel"""
    for n in BLADES:
        s.part("blade_" + n, (0, y, z)); m = "gold" if n == "golden" else n
        s.box((-.2 * k, y - .75 * k, z - 8 * k), (.4 * k, 1.5 * k, 8.8 * k), m); s.box((-.17 * k, y - .53 * k, z - 8.53 * k), (.34 * k, 1.06 * k, 1.06 * k), m, (45, 0, 0), (0, y, z - 8 * k)); s.box((-.55 * k, y - 1 * k, z + .6 * k), (1.1 * k, 2 * k, .7 * k), "steel")
    return s.part("body")
# where a chainsword goes on each gun: position, turn (added to the quarter turn it has at rest) and size of the bone `blade`, for the middle of its handle
CHAIN = {"gun": ((0, -.75, -9.5), (0, 0, 0), .62), "shotgun": ((0, -.2, -14), (0, 0, 0), .72), "rifle": ((0, 0, -15), (0, 0, 0), .72), "postal": ((0, 2.55, -23.2), (0, 90, -104), .62), "postal_rifle": ((0, 2.55, -24.8), (0, 90, -104), .62)}
def in_teeth(s, z, y=.95):
    """the cat's way: the handle between its teeth, the blade out to one side, a little down so that it stays clear of the crosshair"""
    for n in BLADES:
        s.part("blade_" + n, (0, y, z)); m = "gold" if n == "golden" else n; t, p = (0, 0, -17), (0, y, z)
        s.box((-1.7, y - .3, z - .3), (4.1, .6, .6), "leather", t, p, kind="wrap"); s.box((2.3, y - .45, z - .45), (.5, .9, .9), "metal", t, p); s.box((-2.2, y - 1, z - .5), (.6, 2, 1), "steel", t, p)
        s.box((-8, y - .7, z - .2), (5.9, 1.4, .4), m, t, p); s.box((-9, y - .7, z - .17), (1.1, .75, .34), m, t, p); s.box((-8.5, y - .1, z - .17), (.6, .5, .34), m, t, p)
    return s.part("body")
def handgun():
    s = Gun(5); b = s.box; b((-1.3, -1.15, -2.2), (2.6, 2.3, 4.3), "steel", kind="rivets"); b((-1.45, -1.3, -2.5), (2.9, 2.6, .6), "metal"); b((-1.4, -1.25, 1.7), (2.8, 2.5, .45), "metal")
    s.tube(0, -.1, -6.4, 1.05, 4.2, "steel"); [s.tube(0, -.1, z, 1.3, .5, "metal") for z in (-5.7, -4.2)]; s.tube(0, -.1, -7.2, 1.35, .9, "metal", "bore"); b((-.55, -.65, -7.35), (1.1, 1.1, .3), "shot", kind="glow")
    b((-.45, -1.9, -5.9), (.9, .8, 3.5), "polymer", kind="vents"); grip(s)
    s.part("slide", (0, 1.4, 0)); b((-1, 1.05, -5.9), (2, 1.05, 7.7), "metal", kind="rivets"); b((-.55, 1.75, -5.2), (1.1, .6, 4.6), "shot", kind="glow"); [b((-1.1, 1, z), (2.2, 1.3, .35), "steel") for z in (-5.3, -3.2, -.8)]; [b((-1.08, 1.15, z), (2.16, .85, .22), "polymer") for z in (.35, .85, 1.35)]
    bayonet(s, -1.75, -6.2, .85); strap(s, -1.9, -6.2); lamp(s, 1.3, .1, -1.6); return s.star(-7.4, 1)
def shotgun(cat=False):
    s = Gun(4); b = s.box; b((-1.75, -1.2, -3.4), (3.5, 2.7, 5.6), "steel", kind="rivets"); b((-1.9, -1.35, -3.9), (3.8, 3, .8), "metal"); b((-1.85, -1.3, 1.8), (3.7, 2.9, .5), "metal")
    for x in (-.95, .95): s.tube(x, .35, -10.6, .9, 7, "steel", "rings"); s.tube(x, .35, -11.2, 1.08, .8, "metal", "bore"); b((x - .5, -.15, -11.35), (1, 1, .3), "shot", kind="glow")
    b((-.3, 1.15, -10.8), (.6, .4, 7.2), "metal"); b((-.2, 1.5, -10.7), (.4, .5, .4), "shot", kind="glow"); [b((-1.95, -.6, z), (3.9, 1.95, .45), "metal") for z in (-8.9, -6)]
    b((-.9, 1.4, -3), (1.8, .75, 4.4), "shot", kind="glow"); [b((-1.1, 1.3, z), (2.2, 1.05, .5), "metal") for z in (-3.1, -1, 1)]
    for x in (-2.35, 1.6):
        for z in (-.6, .6): b((x, -.7, z), (.75, 1.6, 1), "cell"); b((x - .04, -.95, z - .07), (.83, .5, 1.14), "metal")
    grip(s, 2, .1); b((-.95, -1.9, 2), (1.9, 2.6, 3.2), "polymer", (8, 0, 0), (0, 0, 2), kind="hatch"); b((-1.1, -2.2, 5), (2.2, 3.1, .6), "metal", (8, 0, 0), (0, 0, 2))
    s.part("pump", (0, -1, -7)); b((-1.5, -2.1, -9.4), (3, 1.75, 4.2), "polymer", kind="vents"); [b((-1.62, -2.2, z), (3.24, 1.95, .4), "metal") for z in (-9.5, -5.5)]
    (strap(bayonet(s, -1.35, -10.6), -1.4, -10.4) if not cat else in_teeth(s, -22.15)); lamp(s, 1.75, .2, -2.9, 1.1, 1.7)
    if cat: s.part("cat", (0, -4, -12)); held.the_cat(s)
    return s.star(-11.3 if not cat else -21.9, 1.5, .35 if not cat else 1.2)
def rifle(cat=False):
    s = Gun(4); b = s.box; b((-1.45, -1.2, -4.4), (2.9, 2.7, 6.6), "steel", kind="rivets"); b((-1.6, -1.35, -4.9), (3.2, 3, .7), "metal"); b((-1.55, -1.3, 1.8), (3.1, 2.9, .5), "metal")
    s.tube(0, .1, -12.6, .55, 8, "steel", "rings"); s.tube(0, .1, -13, .85, .9, "metal", "bore"); b((-.35, -.25, -13.1), (.7, .7, .3), "shot", kind="glow")
    [b((x, -1, -9.6), (.45, 2.2, 5), "polymer", kind="vents") for x in (-1.5, 1.05)]; b((-1.5, -1.35, -9.6), (3, .5, 5), "polymer", kind="vents"); b((-1.62, -1.5, -9.9), (3.24, 2.85, .5), "metal")
    b((-.9, -4.6, -4.1), (1.8, 3.6, 2.3), "cell", (-10, 0, 0), (0, -1, -3), kind="rivets"); b((-1.02, -5, -4.25), (2.04, .55, 2.6), "metal", (-10, 0, 0), (0, -1, -3)); [b((-.96, y, -3.6), (1.92, .4, 1.3), "shot", (-10, 0, 0), (0, -1, -3), kind="glow") for y in (-3.9, -2.9, -1.9)]
    b((-.65, -3, -8.6), (1.3, 1.8, 1.3), "polymer", (-10, 0, 0), (0, -.8, -8), kind="hatch"); grip(s)
    b((-.5, .1, 2.2), (1, 1, 3.2), "steel"); b((-1, -2.2, 5), (2, 3.7, 1), "polymer", kind="hatch"); b((-1.1, -2.35, 5.9), (2.2, 4, .4), "metal")
    b((-.95, 1.45, -4.2), (1.9, .5, 6), "steel"); [b((x, -.75, -4.1), (.12, 1.75, 3.5), "black") for x in (-1.55, 1.43)]                              # the plate of the gauge
    s.part("rotor", (0, .1, -7)); [b((-.32, -1.05, z), (.64, 2.3, .6), "metal", (0, 0, a), (0, .1, -7)) for z in (-9, -7.4, -5.8) for a in (0, 60, 120)]
    s.part("hot", (0, .1, -7)); s.tube(0, .1, -9.4, .82, 4.6, "shot", "glow")                                                                        # grows out of the barrel as it heats
    s.part("flaps", (0, 1.9, -4)); b((-1.25, 1.55, -9.5), (2.5, .5, 5), "metal", kind="vents")
    for i in range(6): s.part(f"h{i + 1}", (0, -.6, 0)); [b((x, -.6, -1.15 - i * .56), (.16, .55 + i * .16, .4), "shot" if i < 4 else "white", kind="glow") for x in (-1.68, 1.52)]
    (strap(bayonet(s, -1.15, -11.6), -1.2, -11.4) if not cat else in_teeth(s, -23.75)); lamp(s, 1.45, .1, -.35, .9, 1.3)
    if cat: s.part("cat", (0, -4, -13.6)); held.the_cat(s, -1.6)
    return s.star(-13.1 if not cat else -23.5, 1.05, .1 if not cat else 1.2)
GLOWING = ["lamp", "hot", "flash", "h1", "h2", "h3", "h4", "h5", "h6"]
KINDS = {"gun": handgun, "shotgun": shotgun, "postal": lambda: shotgun(True), "rifle": rifle, "postal_rifle": lambda: rifle(True)}
