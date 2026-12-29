"""Nyarlathotep's skull: three original options, drawings only. python3 skull.py writes pictures/skulls.png. Front is -z."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; T_ = HERE.parent
sys.path[:0] = [str(T_ / "megafauna" / "source"), str(T_ / "therizinosaurus" / "archive" / "first-round" / "source")]
from kit import *
import therizinosaurus as T
from PIL import Image, ImageDraw, ImageFont
Paint, NOT = T.Paint, T.NOT
GOLD = hexs("3a2408", "6a440e", "9c6c18", "cc9a2a", "ecc24a", "fce487"); LAPIS = hexs("0a1040", "14207a", "2038a8", "3458cc")
BONE = hexs("2a1a10", "4a3220", "6e5032", "927048", "b49264", "d0b284", "e6d0a6"); BLACK = hexs("08060a", "141018", "221c28", "322a3a", "46404e", "605a68", "80788a")
INSIDE = hexs("040202", "0c0604", "160a06"); FANG = hexs("6a4a24", "9a7840", "c8a866", "e8d296", "fbf0c8")

def bone(R, lo=.66, holes=(), seed=0, gilt=False, outline=None):
    """old stained bone: blotches, hairline cracks, pits; `holes` are (x, y, half width, half height, lean) cut right through"""
    def f(x, y, z):
        t = lo + .3 * (noise(x, y, z, 4) - .5) + .16 * (noise(x, y, z, 1) - .5) - .2 * (noise(x + seed, y, z, 1) > .9)
        crack = np.abs(noise(x, y * .45, z, 3) - .5) < .014; t = t - .3 * crack
        cut = np.zeros(x.shape, bool)
        for hx, hy, a, b, lean in holes:
            u = x - hx; v = y - hy; c_, s_ = math.cos(lean), math.sin(lean); U = u * c_ + v * s_; V = -u * s_ + v * c_
            d = np.sqrt((U / a) ** 2 + (V / b) ** 2); cut |= (d < 1) & (z < -4); t = np.where((d >= 1) & (d < 1.45), t - .3 * (1.45 - d) / .45 + .12 * (V > 0), t)
        c = ramp(R, np.clip(t, 0, .99))
        if gilt: c = put(c, crack & (noise(x, y, z, 5) > .45), np.full(c.shape, (214, 166, 60), float))
        if outline: cut |= np.abs(x) > np.interp(y, *zip(*outline))
        return put(c, cut, NOT)
    return Paint(f, 3)
def tooth(x0, y0, z0, length, w, curve, R=FANG, down=True):
    """a fang from its root, thinning and curving back as it goes"""
    out = []; y = y0; z = z0; s = -1 if down else 1; n = 4
    for i in range(n):
        L = length / n; k = w * (1 - .22 * i); ya, yb = sorted((y, y + s * (L + .35)))
        out.append(bar(x0 - k / 2, x0 + k / 2, ya, yb, z - k / 2, z + k / 2, Paint(lambda X, Y, Z, i=i: ramp(R, np.clip(.22 + .2 * i + .2 * (noise(X, Y, Z) - .5) + .1 * (i / 3), 0, .99)), 3)))
        y += s * L; z += curve * (i + .5) / 2
    return out

def skull(kind):
    R = BLACK if kind == "C" else BONE; g = kind == "C"; B = lambda lo=.66, holes=(), seed=0, outline=None: bone(R, lo, holes, seed, g, outline)
    b = []; box = lambda x0, x1, y0, y1, z0, z1, f: b.append(bar(x0, x1, y0, y1, z0, z1, f))
    dark = Paint(lambda x, y, z: ramp(INSIDE, np.clip(.4 + .4 * (noise(x, y, z, 2) - .5), 0, .99)), 2)
    def eye(x, y, r=.55): box(x - r, x + r, y - r, y + r, -5.75, -5.5, solid(255, 170, 36)); box(x - r / 3, x + r / 3, y - r / 3, y + r / 3, -5.9, -5.75, solid(255, 232, 150))
    if kind == "A":     # a tall brow with five uneven sockets in an arc, two sabre fangs
        holes = [(-3.4, 8.2, 2.3, 1.9, .25), (3.4, 8.2, 2.3, 1.9, -.25), (-5.4, 12.2, 1.2, 1.5, .5), (0, 13.6, 1.4, 1.9, 0), (5.4, 12.2, 1.2, 1.5, -.5)]
        top, crown = 18.5, ((7.4, 3, 15.5), (6, 15.5, 17.5), (4, 17.5, 18.8))
    elif kind == "B":   # a hunting beast: long muzzle, two slanted eyes and one great upright socket in the forehead
        holes = [(-4, 7.4, 2.5, 1.5, .42), (4, 7.4, 2.5, 1.5, -.42), (0, 11.8, 1.3, 3.1, 0)]
        top, crown = 16, ((8, 3, 13.5), (6.4, 13.5, 15.2), (3.6, 15.2, 16.4))
    else:               # the black pharaoh: everything on one side gone wrong, a swarm of sockets
        holes = [(-3.6, 8, 2.6, 2.2, .1), (3.4, 8.6, 1.5, 1.3, 0), (5.6, 10.8, 1, 1.1, 0), (2.8, 11.6, .9, 1, 0), (5.2, 7, .8, .8, 0), (4.4, 13.2, 1.1, .9, 0), (1.6, 13.8, .7, .7, 0)]
        top, crown = 17, ((7.6, 3, 14), (6.6, 14, 16), (5, 16, 17.4))
    for i, y in enumerate(np.arange(2.8, top, 1.15)):                        # the braincase: thin slices round an egg
        u = (y - 8.6) / (top - 8.6 + .5); r = math.sqrt(max(0, 1 - u * u)); w = 8.4 * r
        if w < 1.5: continue
        box(-w, w, y, y + 1.2, -5.4 + max(0, u) ** 3 * 3, 9 * r - .5, B(.56 + .12 * max(0, u), seed=i))
    if kind == "C":                                                            # the cranium drawn out backward like a tall headdress
        for i, (w, y0, y1, z0, z1) in enumerate(((5.6, 9, 18.6, 3, 10), (4.4, 12, 20.5, 7, 13.5), (3, 14.5, 21.5, 11, 16.5))): box(-w, w, y0, y1, z0, z1, B(.55, seed=20 + i))
    box(-6.2, 6.2, 5, top - 3.4, -5.55, -5.45, dark)                           # the dark inside the sockets
    box(-9.4, 9.4, 3.6, top - .6, -7.1, -5.9, B(.74, holes, outline=((3.6, 5), (4.8, 9.2), (7, 9), (8.6, 7.2), (11, 8), (13.5, 7.4), (top - 3, 6), (top - .6, 2.2))))                  # the face with its sockets
    ys, ws = (3.6, 4.8, 7, 8.6, 11, 13.5, top - 3, top - .6), (5, 9.2, 9, 7.2, 8, 7.4, 6, 2.2)
    for y in np.arange(3.7, top - 1, .9):                                     # the sides of the face, closing the gap back to the braincase
        e = float(np.interp(y + .45, ys, ws)) - .12
        for k in (-1, 1): box(*mir(k, max(e - 1.7, 0), e), y, y + .95, -6.4, -3.2, B(.62, seed=60))
    for k in (-1, 1):
        for i in range(6): box(*mir(k, 8.2 - .1 * i, 9.6 - .1 * i), 4.6 - .12 * i, 6.2 - .12 * i, -6.2 + 1.3 * i, -4.7 + 1.3 * i, B(.7, seed=40 + i))   # cheek arch back to the ear
    for hx, hy, a, bb, lean in holes[:2]:                                     # brows that scowl: low in the middle
        k = -1 if hx < 0 else 1
        for i in range(5):
            x0 = abs(hx) - a + i * a * .5; yy = hy + bb + .1 + i * .42 - (0 if kind != "C" or k < 0 else .3)
            box(*mir(k, x0 - .2, x0 + a * .5 + .2), yy, yy + 1.25, -8 + i * .12, -6.9, B(.78 - .03 * i, seed=50 + i))
    eye(holes[0][0], holes[0][1], .7); eye(holes[1][0], holes[1][1], .7)
    if kind == "A": eye(0, 13.6, .5)
    if kind == "B": eye(0, 11.8, .6)
    if kind == "C":
        for h in holes[2:5]: eye(h[0], h[1], .32)
    nose = [(0, 3.6, 1.1, 1.7, 0)] if kind != "B" else [(-1.1, 2.6, .7, 1.2, .3), (1.1, 2.6, .7, 1.2, -.3)]
    snout = {"A": 9.6, "B": 14.5, "C": 10.6}[kind]; w = {"A": 4.6, "B": 3.8, "C": 4.3}[kind]
    box(-w, w, .6, 3.4, -snout, -5.4, B(.74, nose, 12)); box(-w * .72, w * .72, 3.4, 5.2, -snout + .5, -5.4, B(.77, nose, 12)); box(-w + .5, w - .5, 1, 4.4, -snout + 1.4, -snout + 1.5, dark)
    if kind == "B": box(-1.2, 1.2, 4.8, 6.2, -12.4, -6.6, B(.68, seed=13))
    box(-w - .2, w + .2, -.4, .8, -snout - .2, -6, B(.5, seed=14))             # gum ridge
    # upper teeth
    big = {"A": (9.6, 2.9, .55), "B": (7.6, 2.7, .85), "C": (6.8, 2.4, .3)}[kind]
    for k in (-1, 1):
        b.extend(tooth(k * (w - .8), 0, -snout + .9, *big))
        for j, z in enumerate(np.linspace(-snout + .4, -6.8, 4 if kind != "B" else 6)):
            b.extend(tooth(k * (w - .5 - (j == 0) * 2.1), 0, z + .2, 3.2 - .2 * j + (.9 if kind == "B" and j % 2 else 0), 1.25, .1))
    b.extend(tooth(-.9, -.2, -snout, 2.6, 1, .1)); b.extend(tooth(.9, -.2, -snout, 2.6, 1, .1))
    # the lower jaw, hanging open
    drop = {"A": -9, "B": -8, "C": -7}[kind]; jf = snout - 1
    hinge, angle, chin = np.array((7.8, 4.6, -.6)), np.array((6.8, drop + 2.4, -1.6)), np.array((w - .5, drop + .9, -jf))
    pts = [hinge + (angle - hinge) * t for t in np.linspace(0, 1, 7)] + [(1 - t) ** 2 * angle + 2 * t * (1 - t) * np.array((w + 1.6, drop - .4, -5.5)) + t * t * chin for t in np.linspace(.08, 1, 10)]
    for k in (-1, 1):
        for i, p in enumerate(pts):
            r = 1.15 - .012 * i; box(p[0] * k - r, p[0] * k + r, p[1] - r, p[1] + r, p[2] - r - .15, p[2] + r + .15, B(.66, seed=15 + i % 4))
        for j, z in enumerate(np.linspace(-jf + .8, -5.6, 4)):
            b.extend(tooth(k * (w - .5), drop + 1.6, z, 2.8 if j else 5.6, 1.15 if j else 1.9, .12 if j else .4, down=False))
    box(-w + .2, w - .2, drop - .2, drop + 2, -jf - 1, -jf + 1, B(.7, seed=18))
    if kind == "A":
        for x_ in (-1.6, 0, 1.6): b.extend(tooth(x_, drop + 2.2, -jf - .2, 2, .9, .1, down=False))
    if kind == "B":                                                             # low swept horns
        for k in (-1, 1):
            for i, (x0, y0, z0, s) in enumerate(((7, 11.5, 0, 3.2), (8.4, 13, 2.6, 2.6), (9.4, 14.8, 5.4, 2), (9.8, 17, 8, 1.4), (9.6, 19.4, 9.6, .9))):
                box(*mir(k, x0 - s / 2, x0 + s / 2), y0 - s / 2, y0 + s / 2 + 1, z0 - s / 2, z0 + s / 2 + 1.4, bone(BLACK, .52 + .09 * i, seed=30 + i))
    if kind == "C":                                                            # what he was buried in: a gold circlet, lapis, a rearing serpent
        gold = Paint(lambda x, y, z: ramp(GOLD, np.clip(.62 + .5 * (noise(x, y, z, 2) - .5) + .2 * (np.mod(y, 1.4) > .9), 0, .99)), 3); lapis = Paint(lambda x, y, z: ramp(LAPIS, np.clip(.6 + .5 * (noise(x, y, z, 1) - .5), 0, .99)), 3)
        box(-6.4, 6.4, 14.9, 16.3, -7.7, -6.9, gold)
        for x_ in (-4.6, -2.3, 2.3, 4.6): box(x_ - .5, x_ + .5, 15.1, 16.1, -7.95, -7.65, lapis)
        for k in (-1, 1): box(*mir(k, 6.2, 8.6), 14.7, 16.1, -7.2, .8, gold)
        for y0, y1, w, z in ((16, 18, 1.1, -7.9), (17.6, 19.8, 1.7, -8.5), (19.4, 20.8, 1.1, -8.9)): box(-w, w, y0, y1, z, z + .9, gold)
        box(-.8, .8, 19.6, 21, -10, -8.6, gold)
        for x_ in (-.55, .55): box(x_ - .28, x_ + .28, 20.2, 20.7, -10.2, -9.9, solid(190, 20, 10))
        box(-.45, .45, 16.9, 19.6, -9.2, -8.8, lapis)
    m = M("skull"); m.bone("skull", None, (0, 0, 0), b); return m

if __name__ == "__main__":
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34); rows = []
    for kind, label in (("A", "A  the crowned: five sockets, sabre fangs"), ("B", "B  the hound: three sockets, long muzzle, swept horns"), ("C", "C  the black pharaoh: a swarm on one side, drawn-back crown, gilt cracks")):
        m = skull(kind); ims = [framed(ground(m, {}), yaw, pitch, 560, 560) for yaw, pitch in ((180, 2), (142, 8), (92, 3))]
        ims = [i if hasattr(i, "width") else Image.fromarray(i) for i in ims]
        row = Image.new("RGB", (sum(i.width for i in ims), ims[0].height + 48), (20, 14, 12)); x = 0
        for i in ims: row.paste(i.convert("RGB"), (x, 48)); x += i.width
        ImageDraw.Draw(row).text((14, 6), label, font=F, fill=(240, 220, 180)); rows.append(row)
    out = Image.new("RGB", (rows[0].width, sum(r.height for r in rows))); y = 0
    for r in rows: out.paste(r, (0, y)); y += r.height
    out.save(HERE / "pictures" / "skulls.png")
