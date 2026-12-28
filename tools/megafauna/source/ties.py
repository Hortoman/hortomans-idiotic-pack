"""Films of what ties them together: the six cycles, between two species, within one, and beside you. Each has its caption under the picture.
uv run -q --with pillow --with numpy python ties.py [name ...]     -s: only a contact sheet of moments, quick
Here the camera looks along z: x goes to the right of the screen, z towards you, and `face` is where the animal looks (LEFT, RIGHT, or degrees)."""
import sys
from films import *
W, H, STRIP = 480, 262, 30
LEFT, RIGHT, AWAY, NEAR = 128, 232, 0, 180
head_ = lambda a: rot(0, a, 0) @ A(0, 0, -1)
# scene -----------------------------------------------------------------------
def scene(it, sc=2, cy=190, pitch=12, hz=80, cx=240, sky=SKY, ss=2, lawn=(), soil=MEADOW):
    V = rot(pitch, 0, 0); far = lambda t: cy - (V @ t)[1] * sc; it = [q for q in lawn if far(q[1]) > hz + 7 * sc * (q[2][0][1][1] > 1)] + it
    return shot(it, 0, pitch, sc, cx, cy, W, H, hz=hz, sky=sky, soil=soil, ss=ss)
def caption(im, k, n, text):
    o = Image.new("RGB", (W, H + STRIP), (32, 53, 46)); o.paste(im, (0, 0)); d = ImageDraw.Draw(o); x = 14
    if n > 1:
        for j in range(n): d.ellipse((x - 4, H + 11, x + 4, H + 19), fill=(236, 188, 92) if j == k else (92, 112, 102)); x += 14
        x += 2
    d.text((x, H + 7), text, font=F(15), fill=(248, 246, 237)); return o
QUICK = False
def tell(name, *parts, ms=90, q=46, **cam):
    """parts: (caption, frames, fn(u, i) -> items or (items, camera)); each part melts into the next"""
    fr = []; n = len(parts); marks = []
    for k, (text, N, fn) in enumerate(parts):
        got = []
        for i in (range(N) if not QUICK else sorted({0, N // 3, 2 * N // 3, N - 1})):
            o = fn(i / N, i); it, c = o if isinstance(o, tuple) else (o, {}); got.append(caption(scene(it, **{**cam, **c, "ss": 1 if QUICK else 2}), k, n, text))
        if not QUICK and n > 1 and fr: a, b = fr[-1], got[0]; fr += [Image.blend(a, b, .35), Image.blend(a, b, .7)]
        fr += got
    os.makedirs(f"{OUT}/films", exist_ok=True)
    if QUICK: sheet(fr, 4, f"{OUT}/films/_{name}.png"); return
    if n > 1: fr += [Image.blend(fr[-1], fr[0], .35), Image.blend(fr[-1], fr[0], .7)]
    fr[0].save(f"{OUT}/films/{name}.webp", save_all=True, append_images=fr[1:], duration=ms, loop=0, quality=q, method=6); print(name, len(fr), "frames", os.path.getsize(f"{OUT}/films/{name}.webp") // 1000, "KB", flush=True)
B_ = {}
def B(n, tag="", **k):
    if (n, tag) not in B_: B_[n, tag] = beast(n, **k)
    return B_[n, tag]
def put_(n, P=None, x=0, z=0, face=LEFT, y=0, size=1, m=None, extra=(), sh=True):
    m = m or B(n); w, l = SHADE[n]; return (shade(x, z, w * size, l * size, face) if sh and y < 3 else []) + world(n, m, P or base(n), extra, x=x, z=z, yaw=face, y=y, size=size)
def go(n, d, x=0, z=0, face=LEFT, size=1, k=1.0, m=None, over=None, ph=0, extra=None, **kw):
    """walks: it has come d pixels from (x, z), and its feet do not slide"""
    m = m or B(n); h = head_(face); P = step(n, m, d / (pace(n, k) * size) + ph, k, over=over, **kw); return put_(n, P, x + h[0] * d, z + h[2] * d, face, 0, size, m, extra(m, P) if extra else ())
def low(n, P, x=0, z=0, face=LEFT, y=0, size=1, m=None, sh=True):
    """whatever part is lowest touches the ground"""
    w, l = SHADE[n]; return (shade(x, z, w * size, l * size, face) if sh and y < 3 else []) + at(ground(m or B(n), P), x, z, face, y, SCALE[n] * size)
REST = {**{L: r(78, 0, s * 7) for L, s in (("FL", 1), ("FR", -1), ("HL", 1), ("HR", -1))}, "neck": r(-4), "head": r(-2)}
EAT = lambda i, d=0: {"neck": r(-17 - d), "head": r(-15 + 3 * math.sin(i * .8)), "jaw": r(-5 - 5 * math.sin(i * .8))}
LIE = {**base("thylacoleo"), "neck": r(-8), "head": r(-14), "FL": r(34), "FR": r(34), "FL2": r(-62), "FR2": r(-62), "FL3": r(28), "FR3": r(28), "HL": r(-22), "HR": r(-22), "HL2": r(38), "HR2": r(38), "HL3": r(-16), "HR3": r(-16), **{f"tail{j}": r(-16) for j in range(5)}}
b_ = base("megatherium"); UP = {**ME.UP, "FL": r(96, 4, 0), "FR": r(20)}; HIT = {**UP, "FL": r(34, -6, 0), "FL3": r(-10), "head": r(-10)}
SCREAM = {k: v for k, v in WD.SCREAM.items() if k[0] not in "FH"}
def pack(j): return [B("whollydooleya"), B("whollydooleya", "b", ear=("whole", "notch"), blind=False, split=False, scars=False), B("whollydooleya", "c", ear=("torn", "whole"), blind=False, split=True, scars=True, stump=True)][j]
def up_cat(y, x, z, u, slip=0): m = B("thylacoleo"); P = step("thylacoleo", m, u, 1, over={**base("thylacoleo"), "neck": r(10), "head": r(6)}); S = rot(90, 0, 0); return [(S @ R, S @ t + A(x, y, z), c) for R, t, c in world("thylacoleo", m, P)]
# things ----------------------------------------------------------------------
PALEW = lambda x, y, z: ramp(hexs("b08a58", "c8a470", "d8b886", "e4ca9c"), .5 + .5 * (hair(x, y, z, 1, 7) - .5) + .2 * (noise(x, y, z) - .5)); GRASS = of(hexs("5f7a3c", "6c8a44", "7a994e", "88a758"), 0, .99, 2); EARTH = of(hexs("5d4632", "6b523b", "7a5f45", "86694c"), 0, .99, 3); DARK = of(hexs("2a1f16", "34271c"), 0, .99, 3); PATH = of(hexs("9a7a48", "a88752", "b4935c"), 0, .99, 2); BLACK = of(hexs("2b231d", "372d25", "43372d"), 0, .99, 2)
COMB = lambda x, y, z: ramp(hexs("b8741c", "d8921c", "ecac2c", "f6c648"), .2 + .5 * noise(x, y, z, 1) + .3 * (np.mod(np.floor(y / 2), 2) == 0)); DUNG = of(hexs("3c2c1c", "4c3a26", "5c4830"), 0, .99, 2); WATER = of(hexs("3f76a8", "4a86b8", "5a96c6"), 0, .99, 4); RED = of(hexs("a8281e", "c83a2a", "e0604a"), 0, .99); MEAT = of(hexs("8c2a26", "a83a32", "c4584c"), 0, .99); SCALE_ = of(hexs("8a5520", "b0742c", "d29a48", "e8bf72"), 0, .99); FUNGUS = of(hexs("c9c2ae", "ddd6c4", "eeeadd"), 0, .99, 2)
def thing(x, z, *cs, y=0, k=1, yaw=0): return at([(I, A(*Z), list(cs))], x, z, yaw, y, k)
def tree(x, z, h=110, w=17, bare=None, crown=1.0, lift=0):
    a, b = bare or (0, 0); cs = [cube(0, 0, a, -w / 2, w / 2, w, bark)] * (a > .5) + [cube(0, a, b, -w / 2 + .6, w / 2 - .6, w - 1.2, PALEW)] * (b - a > .5) + [cube(0, b, h, -w / 2, w / 2, w, bark)]
    return thing(x, z, *cs) + ([(I, A(x + lift, 0, z), [cube(0, h - 14, h + 16, -30 * crown, 30 * crown, 66 * crown, leafc), cube(0, h + 14, h + 34, -20 * crown, 20 * crown, 44 * crown, leafc)])] if crown else [])
def nest(x, z, y, full=1.0): return thing(x, z, cube(0, 0, 14, -7, 7, 14, of(hexs("a8803c", "bc944c", "d0aa60"), 0, .99, 2)), *[cube(a, b, b + 2, 6.8, 7.2, 3, solid(50, 30, 14)) for a, b in ((-3, 3), (3, 8))], *([cube(a, -l * full, 0, 4, 6, 2, of(hexs("e8a020", "f6bc3c"), 0, .99)) for a, l in ((-4, 5), (1, 8), (5, 4))] if full > .1 else []), y=y)
def bees(x, y, z, i, n=6, rad=15): return [(I, A(x + rad * math.sin(i * .22 + j * 2.1) * (.6 + .1 * j), y + 5 * math.sin(i * .5 + j * 1.7), z + rad * .7 * math.cos(i * .22 + j * 2.1)), [cube(0, 0, 1.8, -1, 1, 2.8, solid(238, 186, 40)), cube(.2, 0, 1.85, -1.05, 1.05, .8, solid(46, 32, 20))]) for j in range(n)]
def comb(x, z, y=0, k=1): return thing(x, z, cube(0, 0, 4.4, -2.6, 2.6, 6, COMB), y=y, k=k)
def dung(x, z, k=1): return thing(x, z, cube(0, 0, 6, -3, 3, 6, DUNG), k=k, yaw=20)
def flower(x, z, k=1, c=0): return thing(x, z, cube(0, 0, 7, -.5, .5, 1, BLADE), cube(0, 7, 9.4, -2, 2, 4, of(hexs(*(("d8c040", "f0dc60"), ("c86aa8", "e494c8"), ("e8e4f0", "ffffff"), ("c83a2a", "e0604a"))[c % 4]), 0, .99)), cube(0, 9.2, 10, -.8, .8, 1.6, solid(232, 170, 40)), k=max(k, .01)) if k > .03 else []
def sprout(x, z, k=1): return thing(x, z, cube(0, 0, 8, -.9, .9, 1.8, bark), cube(0, 6, 14, -4.5, 4.5, 9, leafc), cube(0, 14, 17, -2.6, 2.6, 5.2, leafc), k=max(k, .01)) if k > .03 else []
def tuft(x, z, k=1): return thing(x, z, *[cube(a, 0, h, b - .6, b + .6, 1.5, BLADE) for a, b, h in ((0, 0, 10), (2.6, 1.3, 7), (-2.4, -1, 6), (1, -2, 8))], k=max(k, .01)) if k > .03 else []
def cane(x, z, k=1): return thing(x, z, *[cube(a, 0, h * k, b - .8, b + .8, 1.8, of(hexs("6f9a4a", "8ab45c", "a4cc74"), 0, .99, 2)) for a, b, h in ((0, 0, 30), (4, 2, 24), (-4, 1, 27), (1, -4, 20))]) if k > .03 else []
def bone(x, z, yaw=0, k=1, y=0): return thing(x, z, cube(0, .4, 2.8, -1.1, 1.1, 9, bonec), *[cube(a, 0, 3.4, b - 1.1, b + 1.1, 2.4, bonec) for a in (-5, 5) for b in (-1.2, 1.2)], yaw=yaw, k=k, y=y)
def meat(x, z, k=1, y=0): return thing(x, z, cube(0, 0, 5, -4, 4, 9, MEAT), cube(6, 1.4, 3.4, -1, 1, 5, bonec), cube(0, 5, 5.8, -3, 3, 6, solid(224, 160, 146)), k=max(k, .01), yaw=25, y=y)
def scale_(x, z, y=0, k=1): return thing(x, z, cube(0, 0, 1.3, -4, 4, 6.4, SCALE_), cube(0, .2, 1.1, 4, 5.6, 4, SCALE_), y=y, k=k, yaw=35)
def ant(x, z, i, face=LEFT, leaf=None, y=0, k=1): c = solid(112, 44, 26); return at([(I, A(*Z), [cube(0, 1, 3.2, -1.2, 1.2, 1.8, c), cube(0, 1, 3.6, 1.2, 4, 2.4, c), cube(0, 1.1, 3.4, -3.4, -1.2, 2.2, c)] + [cube(sg * 2, 0, 1.4, a + .7 * math.sin(i * 1.4 + a * 2), a + .6 + .7 * math.sin(i * 1.4 + a * 2), 2.4, c) for sg in (-1, 1) for a in (-1.4, 0, 1.4)] + ([cube(0, 3.4, 8, -2.6, 2.2, .8, leaf)] if leaf else []))], x, z, face, y, k)
def line(p, q, n, i, v=.55, leaf=None, back=False):
    """ants in a file from p to q, for ever"""
    p, q = A(p[0], 0, p[1]), A(q[0], 0, q[1]); d = q - p; L = np.linalg.norm(d); face = math.degrees(math.atan2(-d[0], -d[2])) + (180 if back else 0); return [w for j in range(n) for s in [((j / n + v * i / L) % 1)] for w in ant(*(p + d * (1 - s if back else s))[[0, 2]], i + j, face, leaf)]
def mound(x, z, k=1.0, open_=0):
    cs = []; n = 6 - round(2 * open_)
    for j in range(n): w = 54 - j * 8.4; cs.append(cube(0, j * 6, j * 6 + 6, -w * .42, w * .42, w, EARTH))
    if open_ > .4: cs += [cube(0, n * 6, n * 6 + 1, -7.4, 7.4, 18, DARK), *[cube(a, n * 6, n * 6 + h, b - 2, b + 2, 4.4, FUNGUS) for a, b, h in ((-5, 2, 4), (0, -2, 6), (5, 3, 5), (1, 5, 3))]]
    else: cs.append(cube(0, n * 6 - 1, n * 6 + .3, -2, 2, 5, DARK))
    return thing(x, z, *cs, k=k)
def hill(x=0, z=-20, w=250, h=54, mouth=(42, 40), fill=0, deep=70):
    """a hillside with a burrow that opens towards you; fill: how much earth is left in it"""
    a, b = mouth[0] / 2, mouth[1]; o = [bar(-w / 2, -a, 0, h, -deep, 0, EARTH), bar(a, w / 2, 0, h, -deep, 0, EARTH), bar(-a, a, b, h, -deep, 0, EARTH), bar(-a, a, 0, b, -deep, -deep + 4, DARK), bar(-w / 2 - .5, w / 2 + .5, h, h + 5, -deep, .8, GRASS), bar(-a, a, 0, .2, -deep, 0, DARK), bar(-a, -a + .4, 0, b, -deep, -1, DARK), bar(a - .4, a, 0, b, -deep, -1, DARK), bar(-w / 2 + 40, w / 2 - 60, h + 5, h + 14, -deep, -22, EARTH), bar(-w / 2 + 40, w / 2 - 60, h + 14, h + 18, -deep, -21, GRASS)]
    if fill > .02: o.append(bar(-a, a, 0, b, -deep, -deep * (1 - fill), EARTH))
    return thing(x, z, *o)
def tiles(pts, k=16): return [(I, A(x, 0, z), [cube(0, .02, .25, -k / 2, k / 2, k, PATH)]) for x, z in pts]
def pool(x, z, w=70, d=44): return thing(x, z, cube(0, 0, .15, -d / 2 - 5, d / 2 + 5, w + 12, of(hexs("5a4430", "6a5038"), 0, .99, 3)), cube(0, .1, .3, -d / 2, d / 2, w, WATER))
def heart(x, y, z, k=1.5): c = solid(222, 62, 74); return [(I, A(x, y, z), [cube(a * k, b * k, (b + 1) * k, 0, 1, k * n, c) for b, a, n in ((0, 0, 1), (1, 0, 3), (2, 0, 5), (3, 0, 5), (4, -1.5, 2), (4, 1.5, 2))])]
def grow(i, a, n=8): return ease(a, a + n, i) * (1 + .12 * math.sin(max(0, i - a) * .5) * (1 - ease(a + n, a + 2 * n, i)))
def grass(seed=1, n=46, x=(-125, 125), z=(-150, 70), avoid=()):
    g = np.random.default_rng(seed); o = []
    for i in range(n):
        a, b = g.uniform(*x), g.uniform(*z); h = g.uniform(2.5, 6); s = g.uniform(6, 16)
        if any(p <= a <= q and s_ <= b <= t for p, q, s_, t in avoid): continue
        o.append((I, A(a, 0, b), [cube(e, 0, h * q, f - .7, f + .7, 1.5, BLADE) for e, f, q in ((0, 0, 1), (2.4, 1.3, .65), (-2.2, -.9, .55))]) if i % 3 else (I, A(a, 0, b), [cube(0, -.4, .05, -s * .4, s * .4, s, DARKER)]))
    return o
def rings(x, y, z, i, side=-1, n=3, every=7, r0=12, v=4.2):
    """a scream, seen from the camera: arcs that leave the mouth"""
    o = []
    for j in range(n):
        u = (i - j * every) % (n * every); R = r0 + v * u
        if i >= j * every: o += [(rot(0, 0, math.degrees(a)), A(x + side * R * math.cos(a), y + R * math.sin(a) * .8, z), [cube(0, -R * .055, R * .055, 0, .6, 1.5, solid(250, 246, 226))]) for a in np.linspace(-.7, .7, 13)]
    return o
L_, R_ = 104, 256      # nearly side on: for walking along a path
FR_ = 22
# the six cycles ----------------------------------------------------------------
def honey():
    lawn = grass(1, avoid=[(-60, 60, -20, 40)]); T = (-62, -4); own = lambda crown=1: tree(*T, 128, 18, crown=crown)
    def a(u, i):
        P = key(i, (2, b_), (9, UP), (12, {**UP, "FL": r(110, 4, 0)}), (15, HIT)); f = i >= 15; it = own() + (nest(-50, 8, 84) if not f else nest(-50, 8, 84, 0)) + bees(-46, 92, 14, i, 7, 14 + 1.2 * max(0, i - 14)) + shade(2, -46, 36, 84, LEFT) + planted("megatherium", B("megatherium"), P, x=0, z=-44, yaw=LEFT)
        return it + [q for j, (x, z) in enumerate(((-40, 24), (-26, 30), (-12, 22), (-30, 40))) if i >= 15 for q in comb(x, z, max(0, 84 - 3.2 * (i - 15 - j * .7) ** 2) if i - 15 > j * .7 else 84)]
    def b(u, i):
        d = min(i, 11) * 4.6; left = [ease(12 + j * 2, 14 + j * 2, i) for j in range(4)]; it = own() + bees(-46, 92, 14, i, 5, 22)
        it += [q for j, (x, z) in enumerate(((-40, 24), (-26, 30), (-12, 22), (-30, 40))) if left[j] < .95 for q in comb(x, z, k=1 - left[j])]
        return it + (go("diprotodon", d, 60, -8, 112) if i < 11 else low("diprotodon", {**base("diprotodon"), **EAT(i)}, 60 - 50.6 * .93, -8 + 50.6 * .37, 112)) + (go("diprotodon", d * .8, 82, 34, 104, .5) if i < 11 else low("diprotodon", {**base("diprotodon"), **EAT(i + 3)}, 82 - 50.6 * .8 * .97, 34 + 40 * .24, 104, size=.5))
    def c(u, i): return own() + bees(-46, 92, 14, i, 4, 22) + go("diprotodon", i * 3.6, -4, 6, R_) + go("diprotodon", i * 3.4, -14, 44, R_, .5) + [q for j, (x, z) in enumerate(((-24, 18), (2, 26), (28, 20))) if i > 2 + j * 6 for q in dung(x, z, min(1, (i - 2 - j * 6) / 2))]
    def d(u, i): return own() + sum([(dung(x, z, 1 - grow(i, 2 + j * 2)) if i < 8 + 2 * j else []) + flower(x - 6, z + 3, grow(i, 3 + j * 2), j) + flower(x + 7, z + 5, grow(i, 5 + j * 2), j + 1) + sprout(x, z, 1.5 * grow(i, 4 + j * 2)) for j, (x, z) in enumerate(((-24, 18), (2, 26), (28, 20)))], []) + (nest(-50, 8, 84, grow(i, 12)) if i > 9 else []) + bees(-46 + 40 * (1 - u), 92 - 60 * (1 - u), 14, i, 7, 16)
    tell("cycle_honey", ("Bees fill a nest. The giant stands up and empties it", FR_, a), ("Combs fall, and the herd comes for them", 24, b), ("What goes in comes out: dung cubes", FR_, c), ("Each cube: flowers and a sapling. The bees come back", FR_, d), sc=1.9, cy=196, hz=96, pitch=11, cx=236, lawn=lawn)
def burrow():
    lawn = [q for q in grass(2, avoid=[(-125, 125, -150, 6)])]; m = B("palorchestes"); bs = [(-30, 12, 20), (-22, 24, 80), (28, 20, -30), (36, 10, 40), (22, 32, 10)]
    def a(u, i):
        P = step("palorchestes", m, i / 20, .5); q = (i / 11) % 1; c = ease(0, .45, q) * (1 - ease(.5, .75, q)); P.update({"FL": r(60 * c, 10 * c, 0), "FR": r(60 * (1 - c) * (i > 3), -10 * c, 0), "neck": r(-6), "head": r(-4)}); return hill(fill=1 - .9 * u) + put_("palorchestes", P, 6, 22 - 26 * u, 24) + sum([burst((x, 12, -14 - 20 * u), ((i + o) % 10) * .06, 8, o + i // 10, dirt, 3.4, 34, 34) for x, o in ((-8, 0), (12, 5))], [])
    def b(u, i): return hill() + go("palorchestes", i * 3.8, -6, 26, L_)
    def c(u, i):
        d = min(i, 13) * 4.2; w = i >= 13; it = hill() + (go("whollydooleya", d, 62, 26, 92, m=pack(0)) if not w else put_("whollydooleya", {**base("whollydooleya"), "head": r(4 + 3 * math.sin(i * .9)), "jaw": r(-20 - 14 * math.sin(i * .9))}, 7.5, 28, 128, m=pack(0))) + go("whollydooleya", min(i, 17) * 3.4, 74, 12, 78, m=pack(1)) + put_("whollydooleya", {**base("whollydooleya"), "head": r(6, 10 * math.sin(i * .3))}, 0, -34, 170, m=pack(2)) * (i > 6)
        return it + [q for j, (x, z, y) in enumerate(bs) if i > 6 + j * 3 for q in bone(x, z, y)]
    def d(u, i): return hill() + put_("whollydooleya", {**base("whollydooleya"), "neck": r(-14), "head": r(-10), "jaw": r(-16 - 16 * math.sin(i * 1.3)), "cheek": r(-8 - 8 * math.sin(i * 1.3))}, 8, 28, 128, m=pack(0)) + put_("whollydooleya", {**base("whollydooleya"), "head": r(6, 10 * math.sin(i * .3))}, 0, -34, 170, m=pack(2)) + [q for j, (x, z, y) in enumerate(bs) if i < 6 + 2 * j for q in bone(x, z, y, 1 - ease(4 + 2 * j, 6 + 2 * j, i))] + sum([(flower if j % 3 else tuft)(x, z, 1.15 * grow(i, 5 + j * .8), *([j] if j % 3 else [])) for j, (x, z) in enumerate(((-34, 14), (-26, 26), (30, 22), (40, 10), (24, 36), (-44, 24), (-16, 36), (48, 26), (-54, 12), (58, 14), (-6, 44), (36, 40)))], [])
    tell("cycle_burrow", ("A Palorchestes digs for roots and sleeps inside", FR_, a), ("It moves on. The burrow stays, empty", FR_, b), ("Whollydooleyas move in. Bones pile up at the door", 24, c), ("Crushed bones are bone meal. The greenest door around", FR_, d), sc=2.5, cy=206, hz=70, pitch=13, lawn=lawn)
def trail():
    path = [(x, 14 + 5 * round(math.sin(x / 40))) for x in range(-56, 140, 15)]; lawn = grass(3, 60, avoid=[(-130, 130, -4, 34), (-110, -40, -20, 50)]); W_ = pool(-84, 14, 60, 60); wood = tree(56, -26, 110, 17) + thing(56, -20, bar(-64, 0, 50, 57, -4, 4, bark)); far = wood + W_
    drink = lambda i, x=-36, z=14, s=1: low("diprotodon", {**base("diprotodon"), **EAT(i)}, x, z, 96, size=s)
    def a(u, i): d = i * 6; n = [p for p in path if p[0] > 112 - d]; return far + tiles(n if len(n) else []) + go("diprotodon", d, 104, 12, 92, k=1.3) + go("diprotodon", d, 170, 14, 92, k=1.3, ph=.4) + go("diprotodon", d, 212, 20, 92, .5, k=1.6)
    def b(u, i): d = i * 3.6; return far + tiles(path) + go("palorchestes", d, 74, 10, 92) + folk(YOU, run(i / 11, .8), 126 - d, 18, 92) + go("whollydooleya", d * .8, 26, 20, 92, m=pack(0))
    def c(u, i): return far + tiles(path) + low("thylacoleo", key(i, (0, LIE), (10, {**LIE, "head": r(-26), "neck": r(-20)}), (20, LIE)), 22, -20, 104, 57, sh=False) + folk(YOU, run(i / 11, .8), 96 - i * 3.2, 18, 92) + sum([[(rot(0, i * 20, 20), A(16 + 6 * j + 3 * math.sin(i * .4 + j), 68 - (i - 5 * j) * 3.4, -10), [cube(0, 0, .6, -1.6, 1.6, 3.2, leafc)])] for j in range(4) if 0 < i - 5 * j < 20], [])
    def d(u, i): return far + tiles(path) + drink(i) + bone(52, 12, 30) + bone(64, 20, 80) + sum([dung(x, z, max(.01, 1 - grow(i, 4 + j * 3))) if i < 8 + 3 * j else [] for j, (x, z) in enumerate(((-46, 44), (-60, 52), (-34, 38)))], []) + sum([cane(x, z, grow(i, 4 + j * 2.4)) for j, (x, z) in enumerate(((-60, 52), (-46, 47), (-112, -18), (-76, -22), (-94, -24), (-34, 40)))], []) + flower(-26, 42, grow(i, 10), 1) + flower(-40, 52, grow(i, 12), 0)
    tell("cycle_trail", ("A herd walks to drink, always the same way", FR_, a), ("Its path is there now, and everybody uses it", FR_, b), ("So the Thylacoleo waits above it. Look up", FR_, c), ("Cubes by the water: cane and flowers", FR_, d), sc=1.86, cy=190, hz=70, pitch=22, cx=236, lawn=lawn)
def bark_():
    lawn = grass(4, avoid=[(-60, 60, -20, 40)]); X, Z0 = -14, -6; M_ = B("megatherium")
    def a(u, i): hits = (7, 13, 19); n = sum(i >= h for h in hits); q = min((i - h) % 6 for h in hits) if i >= 1 else 0; P = key((i + 5) % 6, (0, {**UP, "FL": r(108, 4, 0), "FR": r(96, -4, 0)}), (2, {**UP, "FL": r(34, -6, 0), "FR": r(34, 6, 0), "FL3": r(-10), "FR3": r(-10)}), (5, {**UP, "FL": r(108, 4, 0), "FR": r(96, -4, 0)})); return tree(X, Z0, 128, 18, (88 - 26 * n, 88) if n else None) + shade(38, -46, 36, 84, LEFT) + planted("megatherium", M_, P, x=36, z=-44, yaw=LEFT) + burst((X + 6, 80 - 18 * n, 12), ((i - 7) % 6) * .06, 9, n, bark, 3.4, 26, 14) * (i >= 7)
    def b(u, i): y = val(i, (0, 6), (7, 34), (9, 33), (15, 4), (18, 3)); s = i > 8; return tree(X, Z0, 128, 18, (10, 88)) + up_cat(y + 20 + (1.4 * math.sin(i * 2.4) if s else 0), X, Z0 + 10, i / 8 if not s else i / 3) + burst((X, y + 40, Z0 + 12), ((i - 8) % 5) * .07, 5, i // 5, PALEW, 2, 18, 6) * (8 < i < 16)
    def c(u, i): g = lambda f: {**REST, "head": r(-2 + 3 * math.sin(i * .3 + f))}; return tree(X, Z0, 128, 18, (10, 88)) + low("diprotodon", g(0), 34, 4, 118) + low("diprotodon", g(2), -62, 8, 236) + low("diprotodon", g(4), 0, 36, 128, size=.5) + sum([dung(x, z, ease(6 + j * 4, 8 + j * 4, i)) for j, (x, z) in enumerate(((66, 30), (-92, 34)))], [])
    def d(u, i): k = grow(i, 3, 10); return tree(X, Z0, 128, 18, (10, 88)) + (tree(68, 6, 110 * max(k, .1), 4 + 13 * k, crown=max(.25, k)) if i > 2 else dung(68, 10)) + (dung(-92, 34) if i < 5 else sprout(-92, 34, 1.7 * grow(i, 5))) + (up_cat(val(i, (13, 8), (21, 52)) + 20, 68, 17, i / 8) if i > 12 else [])
    tell("cycle_bark", ("The giant sharpens its claws and strips a trunk", FR_, a), ("Bare wood: the Thylacoleo cannot climb it", FR_, b), ("So the herd rests here, where no cat can wait", FR_, c), ("Their cubes grow new trees, with bark again", FR_, d), sc=1.9, cy=200, hz=100, pitch=11, lawn=lawn)
def fungus():
    lawn = grass(5, avoid=[(-50, 50, -34, 30)]); LF = leafc; m = B("palorchestes"); bush = lambda k=1: sprout(-92, 6, 2.2 * k) + sprout(-74, -26, 1.8 * k)
    up = {**base("palorchestes"), "body": r(14), "neck": r(-8), "FL": r(80, -8, 0), "FR": r(80, 8, 0), "FL3": r(20), "FR3": r(20), "HL": r(-14), "HR": r(-14)}; dn = {**up, "body": r(5), "HL": r(-5), "HR": r(-5), "FL": r(30, 8, 0), "FR": r(30, -8, 0), "FL3": r(-16), "FR3": r(-16)}
    spots = ((-28, 16), (-10, 24), (12, 20), (30, 12), (-34, -6), (36, -8), (0, 34), (22, 32), (-20, 34))
    def a(u, i): return bush() + mound(0, -4) + line((-84, 14), (-20, 12), 7, i, leaf=LF) + line((-78, 22), (-18, 16), 4, i, back=True)
    def b(u, i): P = key(i % 11, (0, up), (3, up), (6, dn), (8, dn), (10, up)); o = ease(6, 15, i); return bush() + mound(0, -4, open_=o) + planted("palorchestes", m, P, x=46, z=-22, yaw=118) + burst((8, 30, 4), ((i - 6) % 11) * .06, 12, i // 11, EARTH, 3.6, 36, 30) * (i >= 6) + [q for j in range(6) if i > 8 for q in ant(-18 + 9 * j + 3 * math.sin(i * .5 + j), 24 + 4 * math.cos(i * .4 + 2 * j), i, 60 * j)]
    def c(u, i): return bush(.7) + thing(0, 0, cube(0, 0, .3, -26, 34, 84, BLACK), cube(0, 0, .28, -34, 40, 60, BLACK)) + mound(0, -4, .55 + .1 * u) + sum([(flower(x, z, 1.3 * grow(i, 2 + j), j) if j % 2 else tuft(x, z, 1.4 * grow(i, 2 + j))) for j, (x, z) in enumerate(spots)], [])
    def d(u, i): return bush(.7 + .3 * u) + thing(0, 0, cube(0, 0, .3, -26, 34, 84, BLACK), cube(0, 0, .28, -34, 40, 60, BLACK)) + mound(0, -4, .65 + .35 * u) + sum([(flower(x, z, 1.3, j) if j % 2 else tuft(x, z, 1.4)) for j, (x, z) in enumerate(spots) if x < 12], []) + low("diprotodon", {**base("diprotodon"), **EAT(i)}, 62, 2, 112) + dung(92, 12) + line((86, 26), (22, 14), 6, i, leaf=DUNG)
    tell("cycle_fungus", ("Ants carry leaves down and farm a fungus with them", FR_, a), ("The Palorchestes opens the mound: it wants the garden", FR_, b), ("Where it stood, black earth, and everything grows", FR_, c), ("The herd grazes, ants take its cubes, the mound is back", FR_, d), sc=2.3, cy=182, hz=62, pitch=18, lawn=lawn)
def ants():
    lawn = grass(6, avoid=[(-60, 40, -34, 34)]); m = B("pangolin"); bp = {**base("pangolin"), "neck": r(-4), "head": r(-10)}; plants = ((-92, 8, 2.2), (-74, -28, 1.9), (-104, -34, 2)); tw = lambda x, z, k, f: thing(x, z, cube(0, 0, 8, -.9, .9, 1.8, bark), *([cube(0, 6, 6 + 8 * f, -4.5 * f, 4.5 * f, 9 * f, leafc), cube(0, 5 + 9 * f, 5 + 12 * f, -2.6 * f, 2.6 * f, 5.2 * f, leafc)] if f > .12 else [cube(1.6, 5, 6, -.4, .4, 3, bark)]), k=k)
    def a(u, i): return sum([tw(x, z, k, 1 - .85 * u) for x, z, k in plants], []) + mound(-8, -8, .7 + .4 * u) + line((-80, 14), (-28, 12), 8, i, leaf=leafc) + line((-78, 24), (-26, 18), 6, i, back=True)
    def b(u, i):
        q = (i % 8) / 8; o = max(0, math.sin(2 * math.pi * q)) if i > 7 else 0; d = min(i, 7) * 4; it = go("pangolin", d, 74, -4, 100) if i < 7 else None
        if it is None:
            P = blend(base("pangolin"), bp, ease(7, 10, i)); h = head_(100); x, z = 74 + h[0] * 28, -4 + h[2] * 28; R, t = m.xf("tongue0", P); c = R @ (m.b["tongue0"][1] + A(0, 0, -3)) + t - A(0, FLOOR.get("pangolin", 0), 0); it = put_("pangolin", P, x, z, 100); tip = rot(0, 100, 0) @ (c * .6) + A(x, 0, z); goal = A(-2, 25, -2); dv = (goal - tip) * o; n = np.linalg.norm(dv)
            if n > 1: a = math.degrees(math.asin(dv[1] / n)); yw = math.degrees(math.atan2(-dv[0], -dv[2])); it += [(rot(0, yw, 0) @ rot(a, 0, 0), tip, [cube(0, -.7, .7, -n, 0, 1.6, of(TONGUE, .2, .9))])]
        return sum([tw(x, z, k, .15) for x, z, k in plants], []) + mound(-8, -8, 1.1) + it + line((-80, 14), (-28, 12), round(8 - 6 * u), i)
    def c(u, i): return sum([tw(x, z, k, .15 + .5 * u) for x, z, k in plants], []) + mound(-8, -8, 1.1) + go("pangolin", 6 + i * 3.4, 50, 6, R_) + scale_(-6, 13, 9.5, 1.5) + line((-80, 14), (-28, 12), 2, i, leaf=leafc)
    def d(u, i): return sum([tw(x, z, k, .65 + .35 * u) for x, z, k in plants], []) + mound(-8, -8, 1.1) + scale_(-6, 13, 9.5, 1.5) + sum([flower(x, z, 1.3 * grow(i, 1 + j * 1.6), j) for j, (x, z) in enumerate(((30, 4), (40, 14), (24, 20), (-40, 24), (50, 0), (-52, 34), (10, 32)))], []) + line((-80, 14), (-28, 12), 3 + round(3 * u), i, leaf=leafc) + folk(YOU, {"aR": r(70), "head": r(-14)}, 14, 40, 20)
    tell("cycle_ants", ("The colony strips every leaf, and grows", FR_, a), ("The giant pangolin comes to feed: fewer ants", 26, b), ("One minute, and on to the next. It leaves a scale", FR_, c), ("The bushes recover. The scale says: it was here today", FR_, d), sc=2.3, cy=182, hz=62, pitch=16, lawn=lawn)
CYCLES = dict(cycle_honey=honey, cycle_burrow=burrow, cycle_trail=trail, cycle_bark=bark_, cycle_fungus=fungus, cycle_ants=ants)

# between two of them ---------------------------------------------------------------
CREST = {f"crest{i}": v for i, v in ((i, WD.SCREAM[f"crest{i}"]) for i in range(9))}
def shout(i, on=1.0, j=0): P = blend(base("whollydooleya"), SCREAM, on); P["head"] = r(4 + 16 * on, 5 * on * math.sin(i * 2.4 + j), 0); return P
def calm(i, j=0): return {**base("whollydooleya"), "head": r(4 + 2 * math.sin(i * .5 + j), 9 * math.sin(i * .3 + j))}
def leaves(x, y, z, i, n=4, floor=0): return [w for j in range(n) if 0 < i - 5 * j < 22 for w in [(rot(0, i * 20, 20), A(x + 7 * j + 3 * math.sin(i * .4 + j), max(floor, y - (i - 5 * j) * 3.4), z), [cube(0, 0, .6, -1.6, 1.6, 3.2, leafc)])]]
def herd():
    N = 34; v = pace("megatherium") / N; L = v * N * 2; g = np.random.default_rng(4); bits = [(g.uniform(-14, 40), g.uniform(0, L)) for _ in range(9)]
    def a(u, i):
        s = v * i; w = lambda n, ph, x, z, k=1: put_(n, step(n, B(n), s / (pace(n) * k) if n == "megatherium" else round(L / (pace(n) * k)) * i / (2 * N) + ph), x, z, 92, 0, k)
        lawn_ = [(R, t + A(((s + q) % L) + p * L - 1.5 * L, 0, 0), c) for R, t, c, q in TUFTS(L) for p in range(4)]
        fall = [q for j, (z, x0) in enumerate(bits) for p in range(3) for X in [((x0 + s) % L) + p * L - 1.5 * L] if -26 < X < 60 for q in thing(X, z, cube(0, 0, 3, -2.4, 2.4, 6, leafc), yaw=30 * j)]
        return lawn_ + fall + w("megatherium", 0, -48, -14) + w("diprotodon", .2, 36, -22) + w("diprotodon", .7, 58, 22) + w("diprotodon", .4, 104, -4) + w("diprotodon", .1, 16, 32, .5)
    tell("tie_herd", ("One herd, one giant: it eats what the giant drops", N * 2, a), ms=60, sc=2.05, cy=190, hz=84, pitch=13)
def TUFTS(L):
    g = np.random.default_rng(9); return [(I, A(0, 0, z), [cube(a, 0, h * q, b - .7, b + .7, 1.5, BLADE) for a, b, q in ((0, 0, 1), (2.4, 1.3, .65), (-2.2, -.9, .55))] if j % 3 else [cube(0, -.4, .05, -4, 4, 11, DARKER)], g.uniform(0, L)) for j in range(16) for z, h in [(g.uniform(-92, 60), g.uniform(2.5, 6))]]
def feud():
    bend = lambda x, k=1.0: 26 + k * 44 * math.exp(-((x - 4) / 34) ** 2); T = (4, 2); lawn = grass(11, 70, z=(-120, 110), avoid=[(-140, 140, 10, 84), (-30, 40, -26, 26)]); wood = lambda: tree(*T, 74, 15, crown=0) + thing(*T, bar(-46, 0, 56, 63, -3, 3, bark), bar(-14, 26, 74, 92, -20, 20, leafc))
    old = [(x, bend(x, 0)) for x in range(-130, 131, 13)]; new = [(x, bend(x)) for x in np.concatenate([np.arange(-130, -52, 13), np.arange(-52, 60, 7), np.arange(62, 131, 13)])]
    def on(n, d, x0, k, size=1): x = x0 - d; dx = 1.0; a = math.degrees(math.atan2(dx, -(bend(x - 1, k) - bend(x, k)))) ; return put_(n, step(n, B(n), d * 1.08 / (pace(n) * size)), x, bend(x, k), a, 0, size)
    def a(u, i):
        t = max(0, i - 8) / 5; y = 62 * (1 - min(1, t) ** 1.7); calf = (-16, 30); hit = i >= 13; m = B("thylacoleo"); P = key(i, (0, LIE), (8, LIE), (11, {**base("thylacoleo"), "body": r(-40), "FL": r(78), "FR": r(78), "jaw": r(-46), "HL": r(-46), "HR": r(-46)}), (15, base("thylacoleo")))
        cat = low("thylacoleo", P, -26 + 8 * min(1, t), 4 + 34 * min(1, t), 150, y, sh=hit) if i < 16 else go("thylacoleo", (i - 16) * 5, -18, 38, 330, k=1.3)
        c = low("diprotodon", REST if hit and i < 17 else base("diprotodon"), -16 - (0 if not hit else 14 * ease(13, 16, i)), 34 + 26 * ease(13, 16, i), 92, size=.5); mum = key(i, (0, {"a": r(0, 92)}), (13, {"a": r(0, 92)}), (18, {"a": r(0, 74)}))["a"][0][1]
        return tiles(old) + wood() + cat + c + go("diprotodon", max(0, i - 13) * 1.6, 62, 32, mum, over={"neck": r(-12), "head": r(-4)} if hit else None)
    def b(u, i): return tiles(old) + wood() + low("thylacoleo", {**LIE, "head": r(-26, 6 * math.sin(i * .5)), "neck": r(-22)}, -26, 4, 128, 62, sh=False) + put_("diprotodon", {**base("diprotodon"), "neck": r(12), "head": r(16 + 4 * math.sin(i * .6))}, 4, 50, 40) + put_("diprotodon", {**base("diprotodon"), "neck": r(-2)}, 58, 54, 92, size=.5)
    def c(u, i): d = i * 3.4; return tiles(new) + wood() + low("thylacoleo", LIE, -26, 4, 128, 62, sh=False) + on("diprotodon", d, 56, 1) + on("diprotodon", d, 104, 1) + on("diprotodon", d, 140, 1, .5)
    def e(u, i): return tiles(new) + wood() + low("thylacoleo", LIE, -26, 4, 128, 62, sh=False) + folk(YOU, {"head": r(24 * ease(4, 9, i), 0, 0), "aR": r(150 * ease(6, 11, i))}, 60, 52, 60) + leaves(-34, 58, 10, i, 3)
    tell("tie_feud", ("The cat drops on a calf, and fails", 24, a), ("Up the tree again. The mother waits below", 18, b), ("From then on the herd goes round that tree", 26, c), ("So a bend in a path tells you where a cat is", 18, e), sc=2.0, cy=138, hz=1, pitch=36, lawn=lawn)
def landlord():
    lawn = grass(12, avoid=[(-125, 125, -150, 6)]); bs = [(-34, 10, 20), (30, 14, -30), (40, 6, 40)]; bones_ = [q for x, z, y in bs for q in bone(x, z, y)]
    def a(u, i): return hill() + bones_ + go("palorchestes", i * 4.2, 74, 24, L_) + put_("whollydooleya", calm(i), 6, -10, 200, m=pack(0)) + put_("whollydooleya", calm(i, 2), -8, -28, 170, m=pack(2))
    def b(u, i): on = ease(6, 10, i); y = 59; cat = low("thylacoleo", {**LIE, "head": r(-26), "neck": r(-20)}, 40 - .8 * min(i, 6), -32, 128, y, sh=False) if i < 14 else at(world("thylacoleo", B("thylacoleo"), step("thylacoleo", B("thylacoleo"), (i - 14) / 7, 1.4)), 36 + 6.4 * (i - 14), -32, 270, y); return hill() + bones_ + cat + put_("whollydooleya", {**shout(i, on), "neck": r(16 * on)}, 6, 22, 235, m=pack(0)) + put_("whollydooleya", {**shout(i, on, 1), "neck": r(16 * on)}, -20, 14, 240, m=pack(2)) + (rings(16, 26, 26, i - 8, 1, 2, 7, 8, 4) if 8 < i < 20 else [])
    tell("tie_landlord", ("Whollydooleyas never touch the one who dug their den", 24, a), ("But a cat above the door gets screamed off the hill", 26, b), sc=2.4, cy=214, hz=82, pitch=13, lawn=lawn)
def lookup():
    lawn = grass(13, avoid=[(0, 60, -20, 20)]); T = (34, -8); wood = tree(*T, 150, 18) + thing(34, 0, bar(-62, 0, 92, 100, -4, 4, bark)); kill = thing(-4, 0, cube(0, 0, 5, -3, 3, 12, MEAT), cube(-8, 1, 3.4, -1, 1, 5, bonec), y=100)
    def a(u, i): w = 86 * ease(20, 38, i); return wood + line((-120, 26), (6, 4), 12, i) + line((-114, 34), (10, 8), 8, i, leaf=MEAT, back=True) + bone(4, 8, 20) + bone(20, 14, -30) + meat(8, 14, .5) + low("thylacoleo", {**LIE, "neck": r(-14), "head": r(-20 + 4 * math.sin(i * .8)), "jaw": r(-8 - 8 * math.sin(i * .8))}, 8, 0, 100, 100, sh=False) + kill + folk(YOU, {**(run(i / 10, .8) if i < 14 else {}), "head": r(30 * ease(18, 26, i))}, -70 + 2.4 * min(i, 14), 30, 262), dict(cy=196 + 1.9 * w, hz=round(min(260, 84 + 1.9 * w)))
    tell("tie_lookup", ("A line of ants that ends at a tree means: look up", 50, a), sc=2.0, pitch=12, lawn=lawn)
def ballcat():
    lawn = grass(14, avoid=[(-30, 30, -20, 20)]); b = PG.ball(); cat = B("thylacoleo"); ball_ = at(PG.closed(b, 0), 0, 0, 118, 0, .6); m = B("pangolin")
    def a(u, i):
        c = ease(5, 10, i); y = val(i, (0, 130), (6, 100), (11, 29), (30, 29)); P = key(i, (0, {**base("thylacoleo"), "body": r(-40), "FL": r(78), "FR": r(78), "jaw": r(-46)}), (11, base("thylacoleo")), (13, {**base("thylacoleo"), "neck": r(-20), "head": r(-20), "jaw": r(-40)}), (15, {**base("thylacoleo"), "neck": r(-24), "head": r(-20), "jaw": r(-6)}), (17, {**base("thylacoleo"), "neck": r(-20), "head": r(-20), "jaw": r(-40)}), (19, {**base("thylacoleo"), "neck": r(-24), "head": r(-20), "jaw": r(-6)}))
        pang = go("pangolin", i * 2.4, 12, -4, 118) if i < 5 else low("pangolin", blend(base("pangolin"), PG.CURL, c), 2, 0, 118) if i < 10 else shade(0, 0, 24, 26) + ball_
        return pang + low("thylacoleo", P, 2, -2, 128, y, sh=False)
    def d(u, i): return shade(0, 0, 24, 26) + ball_ + low("thylacoleo", {**REST_CAT, "head": r(-4, 26 * math.sin(i * .28)), **{f"tail{j}": r(-22 - 3 * j, 8 * math.sin(i * .5 - j * .6)) for j in range(5)}}, 2, -2, 128, 28, sh=False) + folk(YOU, {"aR": r(70 * ease(5, 9, i)), "head": r(4)}, -66, 26, 250) + low("diprotodon", {**base("diprotodon"), "neck": r(4)}, 86, -34, 112)
    tell("tie_ballcat", ("A cat drops on a pangolin. It closes", 24, a), ("The cat sits on top and waits. Now everybody sees it", 26, d), sc=2.7, cy=200, hz=84, pitch=12, lawn=lawn)
REST_CAT = {**base("thylacoleo"), "body": r(16), "FL": r(-14), "FR": r(-14), "HL": r(44, 0, 6), "HR": r(44, 0, -6), "HL2": r(-10), "HR2": r(-10), "neck": r(-4), "head": r(-8)}
def shaken():
    lawn = grass(15, avoid=[(-60, 60, -20, 40)]); X, Z0 = -14, -6; M_ = B("megatherium"); top = 104
    def a(u, i):
        hits = (8, 14); P = key((i + 4) % 6, (0, {**UP, "FL": r(108, 4, 0), "FR": r(96, -4, 0)}), (2, {**UP, "FL": r(34, -6, 0), "FR": r(34, 6, 0)}), (5, {**UP, "FL": r(108, 4, 0), "FR": r(96, -4, 0)})) if i < 19 else key(i, (19, UP), (22, {**UP, "neck": r(-26), "head": r(-34)})); sh = 2 * math.sin(i * 2.2) if any(0 <= i - h < 5 for h in hits) else 0; q = max(0, i - 15); y = max(0, top - 2.6 * q * q); f = q > 0 and y > 0
        cat = low("thylacoleo", LIE if not f else {**base("thylacoleo"), "body": r(-20 + 30 * math.sin(i)), **{l: r(40 * math.sin(i * 1.7 + j), 0, 0) for j, l in enumerate(("FL", "FR", "HL", "HR"))}, "jaw": r(-40)}, -44, 10, 128, y, sh=False) if y > 0 or q < 1 else go("thylacoleo", max(0, i - 23) * 9, -44, 14, 96, k=1.6)
        return tree(X, Z0, 128, 18, (64, 88) if i > 13 else (76, 88) if i > 7 else None, crown=0) + thing(X, Z0 + 14, bar(-44, 0, top - 8, top, -4, 4, bark)) + [(I, A(X + sh, 0, Z0), [cube(0, 122, 150, -30, 10, 70, leafc)])] + shade(38, -46, 36, 84, LEFT) + planted("megatherium", M_, P, x=36, z=-44, yaw=LEFT) + cat + leaves(-40, 118, 12, i - 7, 5) + burst((-44, 2, 14), (i - 22) * .06, 10, 3, dirt, 2.6, 36, 30)
    tell("tie_shaken", ("The giant picks the trunk where a cat hides. Down it comes", 34, a), sc=1.72, cy=214, hz=120, pitch=10, cx=250, lawn=lawn)
def circle():
    lawn = grass(16, 70, z=(-110, 110), avoid=[(-60, 60, -50, 50)]); spots = [(0, -36, 0), (40, -6, 285), (26, 34, 225), (-26, 34, 135), (-40, -6, 75)]
    def a(u, i):
        k = ease(7, 17, i); it = []
        for j, (x, z, f) in enumerate(spots): X, Z1 = x * (1.75 - .75 * k), z * (1.6 - .6 * k); f0 = (100, 80, 110, 95, 120)[j]; it += put_("diprotodon", step("diprotodon", B("diprotodon"), i / 9 + j * .2) if 7 < i < 17 else {**base("diprotodon"), **(EAT(i, 0) if i <= 7 else {"head": r(4)})}, X, Z1, f0 + (((f - f0 + 180) % 360) - 180) * k)
        for j, (x, z) in enumerate(((-6, -4), (9, 6))): it += put_("diprotodon", None, x * (4 - 3 * k), z * (5 - 4 * k), 100 + 60 * j, 0, .42)
        return it + put_("whollydooleya", shout(i, ease(2, 6, i)), 106, 64, 118, m=pack(0)) + (rings(98, 16, 66, i - 5, -1, 2, 7, 8, 5) if 5 < i < 28 else [])
    tell("tie_circle", ("At a scream the herd closes round its calves", 34, a), sc=1.75, cy=128, hz=1, pitch=36, lawn=lawn)
BETWEEN = dict(tie_herd=herd, tie_feud=feud, tie_landlord=landlord, tie_lookup=lookup, tie_ballcat=ballcat, tie_shaken=shaken, tie_circle=circle)

# with its own kind ---------------------------------------------------------------
def rumps():
    lawn = grass(21, avoid=[(-60, 60, -20, 30)]); n = "diprotodon"
    def a(u, i):
        c = ease(3, 12, i); push = 2.2 * math.sin(i * .9) * (12 < i < 30) + 15 * ease(30, 40, i); gap = 64 - 35 * c; st = lambda k: {**DI.sway({}, i / 16, 1.4), "neck": r(-10), "head": r(-6 + 3 * math.sin(i * .9 + k)), "FL": r(-10), "FR": r(-14), "HL": r(12), "HR": r(16)}
        A_ = put_(n, step(n, B(n), -i / 11, .8) if i < 12 else st(0), -gap - push * (i >= 30), 0, 96); C = put_(n, step(n, B(n), -i / 11 + .3, .8) if i < 12 else step(n, B(n), (i - 30) / 10, .8) if i > 30 else st(2), gap + max(0, i - 30) * 4 - push * (i < 30), 4, 264, size=.92)
        A_ = put_(n, step(n, B(n), -i / 11, .8) if i < 12 else st(0), -gap + (push if i < 30 else 0), 0, 96)
        return A_ + C + (burst((0, 12, 8), ((i - 12) % 6) * .06, 6, i // 6, dirt, 2.2, 24, 20) if 12 < i < 30 else [])
    tell("kin_diprotodon", ("Two big males: rump against rump, until one gives way", 46, a), sc=2.2, cy=188, hz=88, pitch=12, lawn=lawn)
def heights():
    lawn = grass(22, avoid=[(-60, 60, -20, 40)]); X, Z0 = 0, -6; m = B("megatherium"); raise_ = {**UP, "FL": r(108, 4, 0), "FR": r(96, -4, 0)}; pull = {**UP, "FL": r(34, -6, 0), "FR": r(34, 6, 0), "FL3": r(-10), "FR3": r(-10)}
    cyc = lambda i: key(i % 7, (0, raise_), (3, pull), (6, raise_)); who = lambda P, side, size=1: (lambda f, x, z: shade(x + 1, z, 36 * size, 84 * size, f) + [(R * size, (t - A(x, 0, z)) * size + A(x, 0, z), c) for R, t, c in planted("megatherium", m, P, x=x, z=z, yaw=f)])
    left = lambda P, size=.86: who(P, -1, size)(232, -42, -38); right = lambda P, size=1: who(P, 1, size)(LEFT, 52, -46)
    def trunk(lo, hi): return tree(X, Z0, 134, 20, None if hi <= 0 else (36, hi), crown=0) + thing(X, Z0, cube(0, 126, 150, -30, 30, 66, leafc))
    def a(u, i): return trunk(0, 74 if i > 9 else 0) + left(key(i, (0, b_), (7, raise_)) if i < 7 else cyc(i - 7)) + burst((X, 66, 12), ((i - 9) % 7) * .06, 8, i // 7, bark, 3, 24, 12) * (i > 8)
    def b(u, i): return trunk(0, 74 if i < 15 else 92) + right(key(i, (0, b_), (10, raise_)) if i < 12 else cyc(i - 12)) + burst((X, 84, 12), ((i - 15) % 7) * .06, 8, i // 7, bark, 3, 24, 12) * (i > 14)
    def c(u, i): P = lambda f: {**UP, "FL": r(60 + 8 * math.sin(i * .4 + f), 4, 0), "FR": r(20), "head": r(-26 + 5 * math.sin(i * .4 + f))}; return trunk(0, 92) + left(P(0)) + right(P(2)) + heart(2, 100 + .7 * i, 26, 2.4 * ease(3, 7, i) + .01)
    tell("kin_megatherium", ("It strips a trunk as high as it can reach", 22, a), ("The next one measures itself: higher, it stays", 26, b), ("Two heights on one trunk are a pair", 20, c), sc=1.62, cy=216, hz=128, pitch=10, lawn=lawn)
def gift():
    lawn = grass(23, avoid=[(-60, 80, -20, 40)]); T = (52, -14); wood = tree(*T, 124, 17, crown=0) + thing(T[0], T[1] + 6, bar(-62, 0, 62, 69, -4, 4, bark), bar(-20, 46, 96, 120, -26, 26, leafc)); up = lambda P, x=12: low("thylacoleo", P, x, -4, 118, 69, sh=False); m = B("thylacoleo")
    def a(u, i):
        d = min(i, 11) * 4.4; k = i >= 13; h = head_(262); x, z = -86 + h[0] * d, 22 + h[2] * d; P = {**base("thylacoleo"), "neck": r(-20 * ease(10, 13, i) * (1 - ease(15, 19, i))), "head": r(-10 * ease(10, 13, i) * (1 - ease(15, 19, i)))}
        return wood + up(LIE) + (go("thylacoleo", d, -86, 22, 262) if i < 11 else put_("thylacoleo", P, x, z, 262) if i < 18 else go("thylacoleo", (i - 18) * 4.4, x, z, 100)) + (meat(x + 23, z + 1, 1, 9) if not k else meat(x + 23, z + 1))
    def b(u, i): return wood + (up({**LIE, "head": r(-26)}) if i < 6 else []) + meat(-15, 21, 1 - ease(12, 18, i)) + (low("thylacoleo", {**base("thylacoleo"), "body": r(-34), "FL": r(60), "FR": r(60)}, 10, 6, 100, 69 - 1.8 * (i - 6) ** 2, sh=False) if 6 <= i < 12 else low("thylacoleo", {**base("thylacoleo"), "neck": r(-22), "head": r(-16 + 5 * math.sin(i * 1.2)), "jaw": r(-10 - 8 * math.sin(i * 1.2))}, 10, 20, 92) if i >= 12 else [])
    def c(u, i): return wood + up({**LIE, "head": r(-6, 10 * math.sin(i * .3))}, 22) + bone(-15, 21, 20) + put_("thylacoleo", {**base("thylacoleo"), "neck": r(8), "head": r(14 + 3 * math.sin(i * .5))}, -22, 26, 250) + heart(-34, 72 + .5 * i, 24, 1.8 * ease(3, 7, i) + .01)
    tell("kin_thylacoleo", ("One leaves its kill under another's perch", 28, a), ("Eaten by morning...", 24, b), ("...and they are a pair", 18, c), sc=2.05, cy=202, hz=96, pitch=12, lawn=lawn)
def ugliest():
    lawn = grass(24, avoid=[(-40, 40, -20, 30)]); boss = pack(2)
    def a(u, i): e = lambda j: {**base("whollydooleya"), "neck": r(-20), "head": r(-16 + 6 * math.sin(i * 1.3 + j)), "jaw": r(-14 - 14 * math.sin(i * 1.3 + j)), "cheek": r(-7 - 7 * math.sin(i * 1.3 + j))}; return meat(-3, 5, 1.2) + put_("whollydooleya", e(0), 14, 0, 100, m=boss) + put_("whollydooleya", {**calm(i, 1), "jaw": r(-8)}, -40, -12, 250, m=pack(1)) + put_("whollydooleya", {**calm(i, 3), "jaw": r(-8)}, -34, 24, 290, m=pack(0))
    def b(u, i): f = lambda j: {**shout(i, 1, j), "body": r(6 + 8 * math.sin(i * .9 + j)), "FL": r(24 * math.sin(i * 1.1 + j)), "FR": r(24 * math.cos(i * 1.1 + j))}; d = 3 * math.sin(i * .9); return meat(-3, 5, .6) + low("whollydooleya", f(0), 15 + d, 8, 100, m=boss) + low("whollydooleya", f(2), -16 + d, 12, 262, m=pack(1)) + put_("whollydooleya", shout(i, .6, 2), -52, -14, 256, m=pack(0)) + rings(0, 16, 26, i, 1, 1, 9, 8, 3) + rings(0, 16, 26, i + 4, -1, 1, 9, 8, 3) + burst((0, 1, 12), (i % 7) * .06, 6, i // 7, dirt, 1.5, 22, 18)
    tell("kin_whollydooleya", ("The ugliest one eats first, and leads the charge", 22, a), ("When it falls, a brawl decides who is next", 26, b), ms=80, sc=4.3, cy=182, hz=52, pitch=15, lawn=lawn)
def meet():
    n = "palorchestes"; m = B(n); F_ = of(hexs("4d3724", "5d4430", "6d5139", "7d5f44"), 0, .99, 4); dim = lambda f: (lambda x, y, z: f(x, y, z) * .5); young = .55
    def soil(a, b): return thing(0, 0, bar(-140, 140, -24, 0, -30, 26, F_), bar(-140, 140, 48, 64, -30, 26, F_), bar(-140, 140, 64, 68, -30, 26.4, GRASS), bar(-140, 140, 0, 48, -31, -29, dim(F_)), *([bar(a, b, 0, 48, -29, 25, F_)] if b - a > 1 else []))
    dig = lambda i, ph: {**step(n, m, i / 20 + ph, .5), **{k: v for S_, q in (("L", 0), ("R", .5)) for p in [((i / 11 + ph + q) % 1)] for c in [ease(0, .45, p) * (1 - ease(.5, .75, p))] for k, v in {"F" + S_: r(62 * c, (10 if S_ == "L" else -10) * c, 0), "F" + S_ + "2": r(12 * c)}.items()}, "neck": r(0)}
    def a(u, i): d = 20 * u; return soil(-20 + d, 20 - d) + put_(n, dig(i, 0), -66 + d * 1.1, 0, 262, sh=False) + put_(n, dig(i, .4), 66 - d * 1.1, 0, 98, sh=False) + burst((-24 + d, 16, 16), (i % 9) * .06, 7, i // 9, dirt, 3, 26, 26) + burst((24 - d, 16, 16), ((i + 4) % 9) * .06, 7, i // 9 + 20, dirt, 3, 26, 26)
    def b(u, i): q = {**base(n), "neck": r(-2), "head": r(-2 + 4 * math.sin(i * .5))}; return soil(0, 0) + put_(n, q, -52, -4, 262, sh=False) + put_(n, {**q, "head": r(-2 - 4 * math.sin(i * .5))}, 52, -4, 98, sh=False) + (put_(n, {**base(n), "head": r(6 * math.sin(i * .7))}, 2, 14, 118, 0, young, sh=False) if i > 8 else []) + heart(0, 52 + .1 * i, 26.6, 1.7 * ease(2, 6, i) + .01)
    tell("kin_palorchestes", ("Two of them dig their hills towards one another", 28, a), ("A burrow with two mouths is a pair, and a tunnel for you", 24, b), sc=1.95, cy=186, hz=40, pitch=8, soil=(120, 150, 78))
def ontail():
    lawn = grass(25, avoid=[(-60, 60, -20, 30)]); m = B("pangolin"); kid = B("pangolin", "young", coat="white tail", young=True)
    def a(u, i): return mound(-34, -10) + scale_(-32, 13, 10, 1.4) + go("pangolin", i * 3, 40, 6, R_, over={**base("pangolin")})
    def b(u, i): return mound(-34, -10) + scale_(-32, 13, 10, 1.4) + (scale_(-14, 18, .5, 1.4) if i > 9 else []) + go("pangolin", i * 3 - 8, 62, 10, 100) * (i < 40)
    def c(u, i):
        P = step("pangolin", m, i / 22); R, t = PG.on_tail(m, P); hang = {**PG.IN, "head": r(10 + 5 * math.sin(i * .5)), **{e + q: r(-24 if e == "F" else 24, 0, (34 if q == "R" else -34)) for e in "FH" for q in "RL"}}; young = [(R @ R_, R @ t_ + t, k) for R_, t_, k in D.items(kid, hang)]
        d = i * pace("pangolin") / 22; return mound(-96, -30) + put_("pangolin", P, 62 - d, 6, 90, extra=young)
    tell("kin_pangolin", ("A shed scale on a mound: one was here today", 20, a), ("Two scales: a pair", 22, b), ("And then the young one rides on its tail", 34, c), sc=2.5, cy=186, hz=66, pitch=14, lawn=lawn)
def train():
    ms = [B("echidna"), B("echidna", "b", coat="magpie"), B("echidna", "c", coat="ember"), B("echidna", "d", coat="lichen")]; n = "echidna"; N = 24; v = pace(n) / N; L = v * N * 3; tf = TUFTS(L)
    def a(u, i):
        s = v * i; lawn_ = [(R, t * A(0, 1, 1) + A(((s + q) % L) + p * L - 5.5 * L, 0, 0), c) for R, t, c, q in tf[:9] for p in range(12)]
        return lawn_ + sum([put_(n, step(n, m, i / N + j * .3), x, 4 * math.sin(j * 2), 92, 0, 1.0 if j == 0 else .9, m=m) for j, (m, x) in enumerate(zip(ms, (-58, -18, 21, 59)))], [])
    tell("kin_echidna", ("The train: the males follow one female, nose to tail", N * 3, a), ms=60, sc=3.1, cy=178, hz=70, pitch=13)
KIN = dict(kin_diprotodon=rumps, kin_megatherium=heights, kin_thylacoleo=gift, kin_whollydooleya=ugliest, kin_palorchestes=meet, kin_pangolin=ontail, kin_echidna=train)
# beside you -------------------------------------------------------------------------
def raid():
    lawn = grass(31, avoid=[(-60, 60, -34, 34)]); m = B("palorchestes"); g = B("pangolin"); up = {**base("palorchestes"), "body": r(14), "neck": r(-8), "FL": r(80, -8, 0), "FR": r(80, 8, 0), "FL3": r(20), "FR3": r(20), "HL": r(-14), "HR": r(-14)}; dn = {**up, "body": r(5), "HL": r(-5), "HR": r(-5), "FL": r(30, 8, 0), "FR": r(30, -8, 0), "FL3": r(-16), "FR3": r(-16)}
    def lick(i, face, x, z, goal, k):
        P = {**base("pangolin"), "neck": r(2), "head": r(-4)}; R, t = g.xf("tongue0", P); FLOOR.get("pangolin") or world("pangolin", g, base("pangolin")); c = R @ (g.b["tongue0"][1] + A(0, 0, -3)) + t - A(0, FLOOR["pangolin"], 0); tip = rot(0, face, 0) @ (c * .6) + A(x, 0, z); dv = (A(*goal) - tip) * k; n = np.linalg.norm(dv); it = put_("pangolin", P, x, z, face)
        if n > 1: it += [(rot(0, math.degrees(math.atan2(-dv[0], -dv[2])), 0) @ rot(math.degrees(math.asin(dv[1] / n)), 0, 0), tip, [cube(0, -.7, .7, -n, 0, 1.6, of(TONGUE, .2, .9))])]
        return it
    def a(u, i):
        P = key(i % 12, (0, up), (3, up), (6, dn), (9, dn), (12, up)); o = ease(6, 16, i); q = max(0, math.sin(i * .7)); j = i // 9
        out = [w for k in range(8) if i > 8 for w in ant(-38 + 9 * k + 3 * math.sin(i * .5 + k), 22 + 5 * math.cos(i * .4 + 2 * k), i, 60 * k)]
        return mound(4, -6, open_=o) + planted("palorchestes", m, P, x=52, z=-24, yaw=118) + lick(i, 252, -78, 14, (-30 + 9 * (j % 4), 3, 22), q if i > 10 else 0) + out + folk(YOU, {"aR": r(20 + 60 * ease(2, 6, i)), "head": r(-6)}, 44, 40, 60)
    tell("you_raid", ("One opens the ants' nest, the other eats what comes out", 44, a), sc=2.3, cy=184, hz=62, pitch=17, lawn=lawn)
def convoy():
    n = "palorchestes"; m = B(n); d_ = B("diprotodon"); N, C = 20, 4; v = pace(n, .9) / N; L = v * N * C; F_ = lambda s, k=1: (lambda x, y, z: ramp(hexs("4d3724", "5d4430", "6d5139", "7d5f44"), .1 + .5 * noise(np.floor(np.mod(x - s, L) / 4), np.floor(y / 4), np.floor(z / 4)) + .3 * noise(np.floor(np.mod(x - s, L)), y, z)) * k)
    def a(u, i):
        s = v * i; P = step(n, m, i / N, .9)
        for S_, ph in (("L", 0), ("R", .5)): q = (i / N + ph) % 1; c = ease(0, .45, q) * (1 - ease(.5, .72, q)); P["F" + S_] = r(-4 + 66 * c, (10 if S_ == "L" else -10) * c, 0); P["F" + S_ + "2"] = r(14 * c)
        earth_ = thing(0, 0, bar(-140, 140, -24, 0, -30, 26, F_(s)), bar(-140, 140, 52, 66, -30, 26, F_(s)), bar(-140, 140, 66, 70, -30, 26.4, GRASS), bar(-140, 140, 0, 52, -31, -29, F_(s, .5)), bar(-140, -104, 0, 52, -29, 25, F_(s)))
        rub = [w for j in range(4) for X in [((j * L / 4 + s) % L) - 14] if X < 24 for w in thing(X, 14, cube(0, 0, 5, -2.5, 2.5, 5, EARTH), yaw=40 * j)]; chest = [cube(k * 21, 34, 50, -8, 10, 9, of(hexs("7a5424", "9a6c30", "b4823e"), 0, .99, 2)) for k in (-1, 1)]; Q = step("diprotodon", d_, round(v * N * C / pace("diprotodon")) * i / (N * C)); R, t = d_.xf("body", Q)
        return earth_ + rub + put_(n, P, -62, 0, 92, sh=False, extra=rider(n, m, P, "body", (0, 50, -6), {**SIT, "body": r(-24), "head": r(16)}, .5)) + put_("diprotodon", Q, 52, 0, 92, sh=False, extra=[(R, t, chest)]) + burst((-104, 18, 14), (i % 10) * .05, 9, i // 10, dirt, 3.4, 30, 30)
    tell("you_convoy", ("One digs the tunnel, the other collects what comes out", N * C, a), ms=60, sc=1.95, cy=188, hz=44, pitch=8, soil=(120, 150, 78))
def doorstep():
    lawn = [q for q in grass(33, z=(20, 80)) if 1]; F_ = STONE(0, 1, 0); wall = [(I, A(0, 0, -30), [bar(-125, -15, 0, 62, 0, 20, F_), bar(15, 125, 0, 62, 0, 20, F_), bar(-15, 15, 34, 62, 0, 20, F_), bar(-40, 40, 0, 62, -50, -48, DARK), bar(-40, 40, 0, .3, -48, 0, DARK), bar(-130, 130, 62, 66, -40, 22, of(hexs("5a4028", "6b4d30", "7c5c3a"), 0, .99, 3))])]; d = B("diprotodon"); e = B("echidna")
    def a(u, i):
        it = wall + put_("diprotodon", {**DI.sway({"neck": r(-4), "head": r(3)}, i / 44, 1)}, 0, -32, 0, sh=False) + at(EC.free(e, EC.SUNK), 0, 22, 100, k=.6) + thing(0, 22, cube(0, 0, .3, -14, 14, 30, EARTH))
        for j, (x0, h) in enumerate(((-7, 12), (7, 26))):
            z = 74 - 2.2 * min(i, h + 6) - .3 * max(0, i - h - 6); hurt = any(0 <= i - q < 4 for q in range(h + 6, 60, 7)); dead = i > h + 20; it += folk(HURT if hurt else ZOMBIE, shamble(i / (12 if i < h + 6 else 30)), x0 * 1.6, max(z, 24), 0, 3 * hurt + 3, (5 * math.sin(i * 1.9) * hurt, 0, 0)) if not dead else folk(ZOMBIE, {"aL": r(160, 0, -30), "aR": r(160, 0, 30)}, x0 * 2.2, 34, 180, val(i - h - 20, (0, 4), (6, -10)), (90 * ease(0, 6, i - h - 20), 0, 0)) if i < h + 32 else []
        return it
    tell("you_doorstep", ("One plugs the door, the other makes the doorstep prick", 62, a), ms=80, sc=3.0, cy=176, hz=20, pitch=20, lawn=lawn)
def ambush():
    lawn = grass(34, avoid=[(-60, 60, -20, 40)]); T = (-34, -8); wood = tree(*T, 124, 17, crown=0) + thing(T[0], T[1] + 6, bar(0, 60, 68, 75, -4, 4, bark), bar(-46, 22, 100, 124, -26, 26, leafc))
    def a(u, i):
        t = max(0, i - 24) / 8; m = B("thylacoleo"); y = 75 * (1 - min(1, t) ** 1.7); land = i >= 32; dive = {**base("thylacoleo"), "body": r(-46), "neck": r(20), "head": r(16), "jaw": r(-46), "FL": r(78, 0, -8), "FR": r(78, 0, 8), "HL": r(-46), "HR": r(-46)}; pin = {**base("thylacoleo"), "neck": r(-20 - 12 * (i % 6 < 3)), "head": r(-12), "jaw": r(-6 - 24 * (i % 6 >= 3))}
        P = key(i, (16, LIE), (22, {**LIE, "head": r(-26), "neck": r(-20)}), (27, dive), (33, pin)) if i < 33 else pin; on = ease(6, 10, i) * (1 - ease(30, 36, i)); st = i > 9
        z_ = folk(ZOMBIE, {"aL": r(150, 0, 30), "aR": r(150, 0, -30), "head": r(-14)} if st else shamble(i / 12), -8 - 2 * max(0, 9 - i) + (0 if not st else .7 * math.sin(i * 2.4)), 18, 268, 0, (0, 0, 5 * math.sin(i * 2.4)) if st else None) if not land else folk(HURT if i < 36 else ZOMBIE, {"aL": r(160, 0, -30), "aR": r(160, 0, 30)}, -8, 18, 90, -9, (-90, 0, 0))
        return wood + low("thylacoleo", P, 4 - 6 * min(1, t), -2 + 20 * min(1, t), 128 if not land else 118, y if not land else 4, sh=land) + z_ + put_("whollydooleya", shout(i, on), 66, 22, 100, m=pack(0)) + put_("whollydooleya", shout(i, on, 2), 82, 4, 100, m=pack(1)) + (rings(56, 16, 26, i - 9, -1, 3, 6, 6, 3.6) if 9 < i < 30 else []) + folk(YOU, {"aR": r(80 * ease(3, 7, i))}, 98, 34, 100)
    tell("you_ambush", ("The scream stops them. Then the cat drops", 48, a), ms=80, sc=2.1, cy=204, hz=96, pitch=12, lawn=lawn)
YOU_ = dict(you_convoy=convoy, you_raid=raid, you_doorstep=doorstep, you_ambush=ambush)
FILMS = {**CYCLES, **BETWEEN, **KIN, **YOU_}
if __name__ == "__main__":
    QUICK = "-s" in sys.argv; [FILMS[n]() for n in [a for a in sys.argv[1:] if a[0] != "-"] or FILMS]
