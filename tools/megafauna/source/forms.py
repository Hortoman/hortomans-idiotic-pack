"""Other forms for the first animals: the accepted beast, with parts changed on the same bones, so every film and ride still fits.
Only forms with something real behind them (a painting, a debate, an old drawing) and one joke. No fantasy, and nothing the bones deny.
uv run -q --with pillow --with numpy python forms.py [sheet ...]"""
import sys
from kit import *
import colours as C
FORMS = {"thylacoleo": ("hunter", "rock painting", "drop bear"), "megatherium": ("giant", "bare skin", "borrowed coat"), "palorchestes": ("digger", "old book")}
class Add:
    """puts boxes on a bone, or a turned box beside it (a name with _: the export writes it inside its parent)"""
    def __init__(s, m, seed=1): s.m, s.g, s.i = m, np.random.default_rng(seed), 0; m.cords = []
    def on(s, bone, *cs): s.m.b[bone][2].extend(cs)
    def swap(s, bone, *cs): s.m.b[bone][2][:] = list(cs)
    def turned(s, bone, piv, cs, rest): s.i += 1; s.m.bone(f"_a{s.i}", bone, piv, cs, rest)
    def lock(s, bone, x, y, z, l, w=3.2, d=2, ramp_=None, t=(.7, .25), lean=0, out=0, axis=0):
        """one lock of hair hanging from (x, y, z): lighter or darker towards the tip, in two steps"""
        f = lambda a, b, c: ramp(ramp_, t[0] + (t[1] - t[0]) * np.clip((y - b) / l, 0, 1) + (noise(a, np.floor(b / 4), c) - .5) * .3); dx, dz = (d, w) if axis == 0 else (w, d)
        cs = [bar(x - dx / 2, x + dx / 2, y - l * .72, y, z - dz / 2, z + dz / 2, f), bar(x - dx * .35, x + dx * .35, y - l, y - l * .7, z - dz * .32, z + dz * .32, f)]
        s.on(bone, *cs) if not lean and not out else s.turned(bone, (x, y, z), cs, (lean, 0, out))
    def cord(s, bone, side, x, y, z, l, ramp_, t=(.3, .92)):
        """a matted cord in three pieces that hang from one another, so that it can swing like a rope"""
        x *= side; y0 = y; par = bone; j = len(s.m.cords); names = []; lit = s.g.uniform(-.12, .1); turn_ = s.g.uniform(0, 4)
        def f(X, Y, Z_): return ramp(ramp_, np.clip(t[0] + lit + (t[1] - t[0]) * np.clip((y0 - Y) / l, 0, 1) + (noise(X, np.floor(Y / 3), Z_) - .5) * .16 - .2 * (np.mod(Y + (Z_ - z) * .9 + (X - x) * .9 + turn_, 4) < 1.2), 0, .99))
        for i, (q, w) in enumerate(((.38, 3.4), (.34, 3), (.28, 2.2))):
            n = f"cord{j}{'abc'[i]}"; h = l * q; s.m.bone(n, par, (x, y, z), [bar(x - w * .42, x + w * .42, y - h - .5, y, z - w / 2, z + w / 2, f)], (0, 0, side * (3, -1, -1)[i])); names.append(n); par = n; y -= h
        s.m.cords.append((names, bone, side, z))
def hang(m, P, u=0, swing_=9, lean=0, out=0, beat=2, gust=0):
    """every cord hangs straight down whatever its bone does, and swings, each piece a little later than the one above. Only sines: the game can do the same"""
    P = dict(P); seen = {}
    for j, (names, bone, side, z) in enumerate(m.cords):
        if bone not in seen: d = m.xf(bone, P)[0].T @ A(0, -1, 0); seen[bone] = math.degrees(math.atan2(-d[2], -d[1])), math.degrees(math.atan2(d[0], -d[1]))
        a, b = seen[bone]; ph = z * .012 + j * .37 % .16
        for i, n in enumerate(names):
            w = (.7, .8, 1)[i]; s_ = math.sin(2 * math.pi * (beat * u - ph - .13 * i)); c_ = math.sin(2 * math.pi * (beat * u - ph - .13 * i + .25)); P[n] = r((a if i == 0 else 0) + w * (swing_ * s_ + lean * (1, .5, .3)[i]), 0, (side * max(-2, side * b) if i == 0 else 0) + side * w * (swing_ * .3 * (1 + c_) + out * (1, .25, .1)[i]) + gust * w * s_)
    return P
def thylacoleo(m, form, K):
    a = Add(m, 7); BK, PL = K.BACK, K.PALE; inner = of(hexs("5a3a36", "744c46", "8d625a"), 0, .9)
    if form == "drop bear":
        rim = lambda x, y, z: ramp(PL, .5 + .5 * hair(x, y, z, 1, 2))
        for k, n in SIDES: a.swap("ear" + n, bar(*mir(k, 3.6, 10.4), 36.6, 42.4, -35.2, -32.8, K.face), bar(*mir(k, 4.8, 9.2), 42.4, 43.6, -35, -33, K.face), bar(*mir(k, 10.4, 11.4), 37.8, 41.4, -35, -33, rim), bar(*mir(k, 5, 9.2), 37.4, 41.6, -35.6, -35.2, inner), bar(*mir(k, 4.4, 9.8), 36.4, 38, -35.9, -35.5, rim), bar(*mir(k, 9, 10.2), 38, 41, -35.8, -35.4, rim))
        a.on("chest", cube(0, 13.4, 24, -27, -24, 11, rim), cube(0, 12.6, 16, -24, -4, 11, rim))
        for i, (e, w) in enumerate(((1.6, 9), (1.6, 7.6), (1.2, 6), (.8, 5))): y, z = m.b[f"tail{i}"][1][1:]; a.on(f"tail{i}", cube(0, y - w / 2 - e, y + w / 2 - .6, z + .4, z + 7, w - 1.6, K.tailc), cube(0, y - w / 2 + 1.4, y + w / 2 - 1.4, z + .4, z + 7, w + 1.2 + e, K.tailc))
        for k, n in SIDES: a.on("F" + n, *[bar(*mir(k, 8.5 - 2.6 + j * 2, 8.5 - 1 + j * 2), 13 - j % 2, 19, -11.9, -9.6, K.limb) for j in range(3)]); a.on("H" + n, *[bar(*mir(k, 6.4 + j * 2, 8 + j * 2), 15.4 + j % 2, 24, 22, 24.4, K.limb) for j in range(3)])
    if form == "rock painting":
        for k, n in SIDES: a.swap("ear" + n, bar(*mir(k, 3.6, 9), 36.8, 39.6, -35, -33, K.face), bar(*mir(k, 4.4, 8.6), 39.6, 41.2, -35, -33, K.face), bar(*mir(k, 5.4, 8), 41.2, 42.4, -35, -33, K.face), bar(*mir(k, 6.3, 7.5), 42.4, 43.2, -34.8, -33.2, of(BK, .1, .4)), bar(*mir(k, 5, 7.9), 37.4, 40.6, -35.4, -35, inner))
        z = m.b["tail4"][1][2]; y = m.b["tail4"][1][1]; a.on("tail4", cube(0, y - 2.5, y + 2.5, z + 1, z + 9, 5, of(BK, .04, .34)), cube(0, y - 3, y + 2, z + 3, z + 8, 4, of(BK, 0, .26)), cube(0, y - 1.7, y + 1.5, z + 9, z + 13, 3.2, of(BK, 0, .24)))
def koala(K):
    """plain woolly coat, pale below, a few pale flecks on the rump: the coat of its nearest living relative"""
    BK, PL = K.BACK, K.PALE; wool = lambda x, y, z: hair(x, y, z, 1, 3) * .6 + noise(x, y, z, 2) * .4
    def coat(x, y, z):
        h = wool(x, y, z); c = ramp(BK, .44 + (y - 26) / 60 + (h - .5) * .34); c = put(c, (z > 13) & (y > 22) & (noise(x, y, z, 2) > .87), ramp(PL, .2 + h * .4)); return put(c, y < 20.4 + h * 2.6, ramp(PL, .35 + h * .6))
    def limb(x, y, z): h = wool(x, y, z); return put(ramp(BK, .42 + (y - 16) / 60 + (h - .5) * .32), y < 9 + h * 4, ramp(K.GLOVE, .5 + h * .4))
    def tailc(x, y, z): h = wool(x, y, z); return ramp(BK, .4 + (y - 32) / 40 + (h - .5) * .36)
    def face(x, y, z):
        h = hair(x, y, z, 2, 3); q = np.abs(x); c = ramp(BK, .56 + (y - 34) / 40 + (h - .5) * .26); c = put(c, (y < 32.4 + h * 1.6) & (z > -40.5), ramp(PL, .45 + h * .5)); c = put(c, (q > 4) & (np.abs(y - 35) < 2) & (z < -37), ramp(BK, .06 + h * .26)); return put(c, (y < 34) & (z < -35.4) & (q < 7.4), ramp(BK, .04 + h * .2))
    K.coat, K.limb, K.tailc, K.face = coat, limb, tailc, face
def striped(K):
    """the painting: short bold bands on the upper third, from the shoulder to the root of the tail, on a plain coat"""
    BK, PL = K.BACK, K.PALE; plain = lambda x, y, z: ramp(BK, .56 + (y - 26) / 48 + (hair(x, y, z) - .5) * .16 + (noise(x, y, z) - .5) * .08); limb0 = K.limb
    def coat(x, y, z):
        h = hair(x, y, z); zz = z + (np.abs(x) + 38 - y) * .3; k = np.floor(zz / 7); w = np.clip((y - 24 - 3 * noise(k, k * 0 + 3, k * 0)) / 2.4, 0, 3.4); d = np.mod(zz, 7); on = (z > -21) & (d < w); edge = (z > -21) & (w > 1) & ((d > 6.2) | ((d >= w) & (d < w + .8)))
        c = put(plain(x, y, z), edge, ramp(BK, .8 + h * .19)); c = put(c, on, ramp(BK, .02 + h * .2)); return put(c, y < 19.6 + h * 2, ramp(PL, .45 + h * .5))
    def tailc(x, y, z): h = hair(x, y, z); return put(ramp(BK, .46 + (y - 32) / 34 + (h - .5) * .24), (z < 38) & (np.mod(z, 6.4) < 2.8) & (y > 32), ramp(BK, .02 + h * .2))
    def limb(x, y, z): c = limb0(x, y, z); c = put(c, y > 16, plain(x, y, z)); w = np.clip((y - 25) / 2.4, 0, 2.6); return put(c, np.mod(z + (38 - y) * .3, 7) < w, ramp(BK, .02 + hair(x, y, z, 1) * .2))
    K.coat, K.tailc, K.limb = coat, tailc, limb
def megatherium(m, form, K):
    if form == "bare skin": return bristles(m, K)
    if form != "borrowed coat": return
    a = Add(m, 11); SD, DK, PL = K.SAND, K.DARK, K.PALE; g = a.g.uniform; side = [(z, "chest" if z < 4 else "body", (22.6 if z < -29 else 25.2) if z < 4 else (29 if z < 38 else 25)) for z in np.arange(-56, 47, 4.4)]
    if form:
        for k in (-1, 1):
            for z, b, w in side:
                a.lock(b, k * (w + g(0, .6)), 57 + g(-3, 3), z, g(24, 31), 4.4, 2.2, SD, (.34, .8) if g() < .5 else (.2, .55)); a.cord(b, k, w + 1.6 + g(0, .8), 60 + g(-4, 4), z + 1.6, g(32, 41), SD); a.lock(b, k * (w - 1.8 + g(0, .8)), 71 + g(-2, 2), z + 2.2, g(17, 24), 4.4, 2.6, SD, (.5, .95) if g() < .5 else (.3, .7))
        for x in np.arange(-6.6, 7, 2.2): a.lock("head", x, 70.4 - abs(x) * .3, -94.4 - (abs(x) < 5) * 1.2, 9.6 + g(-1.6, 1.6), 2.2, 1.6, PL, (.3, .95), axis=1)
        for k in (-1, 1): [a.lock("head", k * (10.8 + g(0, .5)), 70 - abs(z + 88) * .2, z, g(8, 11), 2.6, 1.6, PL, (.35, .98)) for z in (-93, -90.6, -88.2, -85.8)]
        for k, n in SIDES:
            for z in np.arange(-61, -41, 3.2): a.lock("F" + n, k * (31.6 + g(0, 1)), 62 + g(-4, 4), z, g(22, 30), 4, 2, SD, (.36, .86) if g() < .6 else (.2, .6))
            for z in np.arange(-60, -41, 4.6): a.cord("F" + n, k, 33.4 + g(0, 1), 64 + g(-4, 4), z, g(31, 40), SD)
            for z in np.arange(17, 45, 3.4): a.lock("H" + n, k * (31.8 + g(0, 1)), 60 + g(-4, 4), z, g(22, 30), 4, 2, SD, (.36, .86) if g() < .6 else (.2, .6))
            for z in np.arange(18, 45, 4.8): a.cord("H" + n, k, 33.6 + g(0, 1), 62 + g(-4, 4), z, g(31, 40), SD)
        for k in (-1, 1): [a.lock("head", k * 9.6, 67, z, g(11, 17), 3, 1.8, PL, (.25, .8)) for z in (-90, -86.6, -83)]; [a.lock("neck", k * 13.4, 66 + g(-2, 2), z, g(16, 24), 4, 2.2, SD, (.7, .95)) for z in (-80, -76, -72, -67, -62)]; [a.cord("neck", k, 14.6, 66 + g(-2, 2), z, g(24, 31), SD, (.55, .98)) for z in (-78, -73.6, -69, -64)]
        for x in (-4, -1.4, 1.4, 4): a.lock("jaw", x, 44, -99 + abs(x), 12 - abs(x), 2.8, 2, PL, (.4, .9), axis=1)
        for i in range(4): py, pz = m.b[f"tail{i}"][1][1:]; [a.lock(f"tail{i}", k * (11 - i * 2.2), py + 2, pz + d, g(12, 17) - i, 4, 2, SD, (.3, .8)) for k in (-1, 1) for d in (3, 8, 13)]
        for k, n in SIDES: [a.lock("F" + n + "2", k * 23 + dx, 27, -60.6, g(16, 20), 3.4, 1.8, DK, (.4, .95), axis=1) for dx in (-6, -2, 2, 6)]; [a.lock("H" + n + "2", k * 30.8, 26, z, g(15, 19), 4, 1.8, DK, (.4, .9)) for z in (22, 27, 32, 37)]
def palorchestes(m, form, K):
    a = Add(m, 4)
    if form != "old book": return
    for n in ("tipL", "tipR"): a.swap(n)
    a.swap("lip", cube(0, 21.6, 30.4, -78, -71.6, 9.4, K.nose), cube(0, 30.4, 31.6, -77, -71.6, 6.4, K.nose)); a.on("head", cube(0, 29.6, 33, -72, -58, 7.6, K.face)); par, y, z = "lip", 26, -77
    for i, (l, w, b) in enumerate(((6, 8.4, -26), (6, 7.6, -26), (5.6, 6.8, -20), (5, 6, 6), (4, 5.6, 22))):
        f = lambda X, Y, Z_, z=z: ramp(K.BUFF if False else hexs("6e5444", "8a6c58", "a5866e", "bd9f86"), .3 + .3 * noise(X, Y, Z_, 2) + np.where(np.mod(np.floor(Z_), 2) == 0, -.2, .15)); m.bone(f"trunk{i}", par, (0, y, z), [cube(0, y - w / 2, y + w / 2, z - l, z + 1, w * .8, f), cube(0, y - w * .36, y + w * .36, z - l, z + 1, w, f)] + (both(.6, 2, y - 1, y + 1, z - l - .1, z - l + .4, solid(26, 14, 14)) if i == 4 else []), (b, 0, 0)); par = f"trunk{i}"; z -= l
def bare(K):
    """no coat: thick folded hide, dusty above, darker in the creases"""
    S = K.SAND; g = S.mean(1, keepdims=True); HIDE = S if K.__name__.endswith("_4") else np.clip((g * .74 + S * .26) * A(1.03, .98, .94), 0, 255)
    def hide(lo, hi, n, up=.3):
        def f(x, y, z):
            a = y + 1.8 * np.sin(z / 6) + 1.3 * np.sin(x / 5 + 1); b = z + 1.6 * np.sin(y / 5) + (noise(np.floor(y / 6), y * 0, x * 0) * 5); q = (np.mod(np.floor(a), n) == 0) & (noise(np.floor(z / 7), np.floor(a / n), x * 0) > .22); v = (np.mod(np.floor(b), 13) == 0) & (noise(np.floor(y / 5), np.floor(b / 13), x * 0) > .45)
            return ramp(HIDE, lo + (hi - lo) * np.clip((y - 20) / 62, 0, 1) + (noise(x, y, z, 3) - .5) * .1 + (noise(x, y, z) - .5) * .06 - .17 * q - .11 * v)
        return f
    K.coat = hide(.3, .8, 8); K.limb = hide(.3, .66, 6); K.neck = hide(.34, .78, 5)
def bristles(m, K):
    """a thin crest from the nape to the tail, and folds where the hide has to stretch"""
    a = Add(m, 5); g = a.g.uniform; DK = K.DARK; tuft = lambda lo, hi: (lambda x, y, z: ramp(DK, lo + (hi - lo) * hair(x, y, z, 1, 2)))
    def stand_(bone, y, zs, h, sp):
        for z in zs:
            for x in sp: l = h * g(.55, 1.2); a.turned(bone, (x, y, z), [bar(x - .8, x + .8, y - 1, y + l, z - 1.3, z + 1.3, tuft(.2, .95))], (g(28, 48), 0, g(-10, 10)))
    stand_("neck", 71, np.arange(-82, -58, 3.4), 5, (-2, .4, 2.4)); stand_("chest", 76.6, np.arange(-60, -30, 3.4), 5.4, (-2.6, 0, 2.6)); stand_("chest", 78.6, np.arange(-30, 4, 3.6), 4.6, (-2.6, 0, 2.6)); stand_("body", 79.8, np.arange(4, 40, 3.8), 3.4, (-2.2, .6))
    hide = K.coat
    for z, w, lo, hi in ((-78, 25, 45.6, 68), (-71.4, 27.4, 43.6, 69), (-64.6, 31, 42.4, 70)): a.on("neck", cube(0, lo, hi, z - 1.3, z + 1.3, w, K.neck), cube(0, lo - 1.4, lo + 2, z - 1, z + 1, w * .62, K.neck))
    for k in (-1, 1): a.on("chest", bar(*mir(k, 22, 27), 39, 60, -36, -32.6, hide), bar(*mir(k, 22, 27.4), 37.6, 56, -30, -27, hide)); a.on("body", bar(*mir(k, 25, 30), 37, 60, 7, 10.4, hide), bar(*mir(k, 25, 30.4), 36, 55, 13, 16, hide))
    a.on("chest", cube(0, 33.4, 37, -24, 4, 30, hide)); a.on("body", cube(0, 33.6, 37, 2, 14, 32, hide))
DRESS = {"bare skin": bare, "drop bear": koala, "rock painting": striped}
def form(name, which, coat=0):
    """name, one of FORMS[name], coat 0 to 4"""
    K = C.dye(name, coat)
    if which in DRESS: DRESS[which](K)
    m = K.beast()
    if which != FORMS[name][0]: globals()[name](m, which, K); m.name = f"{name}_{which.replace(' ', '_')}"
    return m, K
W, H = 360, 270
def cell(im, t): ImageDraw.Draw(im).text((10, 8), t, font=F(17), fill=(40, 46, 50)); return im
def same(items, sc, cy, h=H, dx=0, yaw=128, pitch=8, w=W): return shot(items, yaw, pitch, sc, w / 2 + dx, cy, w, h, sky=WALL)
SC = dict(thylacoleo=(3.1, 174, 210, -4), megatherium=(1.62, 184, 220, 6), diprotodon=(2.25, 178, 210, 16), whollydooleya=(2.8, 184, 210), palorchestes=(2.05, 178, 210))
def rows(names, path):
    ims = []
    for n in names:
        for f in FORMS[n]:
            for i in range(5): m, K = form(n, f, i); ims.append(cell(same(ground(m, hang(m, C.pose(K), .1, 5) if getattr(m, "cords", None) else C.pose(K)), *SC[n]), f if i == 0 else C.COATS[n][i][0]))
            print(n, f, sum(len(c) for _, _, c in m.b.values()), "boxes", flush=True)
    sheet(ims, 5, path)
if __name__ == "__main__":
    for n in sys.argv[1:] or FORMS: rows([n], f"{OUT}/forms_{n}.png")
