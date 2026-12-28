"""Giant echidna, three looks to choose from: one body, three kinds of spines, and pieces that show or hide. 2 units per px. Preview only.
A band of spines is a real bone (it lifts, and it can be hidden); one spine is a turned box (name starts with _).
uv run -q --with pillow --with numpy python echidna_v1.py <function>[:argument] ..."""
import sys
from kit import *
from pangolin_v2 import SIZE, Beast, P, interp, at, grass, person, GRASS, WALL, blend, stats
FORMS = {
 "needles": dict(rows=2, across=11, l=12.5, th=1.15, seg=((1, 1),), tilt=30),
 "thorns": dict(rows=1, across=7, l=16, th=3.1, seg=((.34, 1), (.3, .68), (.36, .34)), tilt=38),
 "crest": dict(rows=2, across=9, l=4.6, th=1, seg=((1, 1),), tilt=15, crown=dict(l=20, th=2, seg=((.6, 1), (.4, .5)), tilt=50))}
COAT = dict(R=P("1f1510", "33231a", "4a3325", "644632", "7e5b41"), S=P("3a2a1c", "a88c5c", "e0cb98", "f2e6c2", "efe0b6"), tip=P("1c1512", "2c211b"), face=P("5a4c46", "74645b", "8d7b70", "a5938a"), skin=P("8a6a5c", "a58272", "bb9988"))
TOP = [(-14, 15), (-9, 19), (0, 23), (7, 24), (13, 22), (18, 17.5), (21, 13)]; BOT = [(-14, 8), (-7, 6.4), (13, 6.2), (21, 9)]; WID = [(-14, 9.5), (-8, 14), (3, 17.4), (11, 17), (17, 13.5), (21, 9)]
BANDS = (-11.5, -6.5, -1, 5, 11, 16.5); PARTS = (("L", -72), ("T", 0), ("R", 72)); SPAN = 212
def own(z): return "hips" if z > 8 else "mid" if z > -3 else "chest"

def spine_paint(C, l, z0):
    def f(x, y, z): u = (z - z0) / l; n = noise(x, y, z); return put(ramp(C["S"], np.clip(u * 1.9, 0, .99) * .9 + .1 * n), u > .8, ramp(C["tip"], n))
    return f
def spine(m, par, p, th, l, w, seg, tilt, C):
    x, y, z = p; m.n_ += 1; f = spine_paint(C, l, z - .8); a = z - .8; cs = []
    for part, k in seg: cs.append(cube(x, y - w * k / 2, y + w * k / 2, a, a + l * part, w * k, f)); a += l * part
    m.bone(f"_s{m.n_}", par, p, cs, (-tilt, 0, th))

def beast(form="needles", C=COAT, pieces=()):
    """`pieces`: bald (a patch without spines, scarred skin), broken (a row snapped short), nape (a crest on the neck), tuft (a brush on the rump)"""
    F = FORMS[form]; m = Beast("echidna"); rng = np.random.default_rng(5); R = C["R"]
    def body(x, y, z):
        h = hair(x, y, z, 2, 5); c = ramp(R, .26 + .45 * (y - 5) / 20 + (h - .5) * .34 + (noise(x, y, z) - .5) * .12)
        return put(c, (np.hypot((y - 17) / 3.4, (z - 6) / 4.6) < 1 + .3 * noise(x, y, z)) & (x < -5), ramp(C["skin"], .2 + .7 * noise(x, y, z))) if "bald" in pieces else c
    m.bone("hips", None, (0, 13, 14), []); m.bone("mid", "hips", (0, 13, 8), []); m.bone("chest", "mid", (0, 13, -3), [])
    for z0, z1 in ((-14, -10.5), (-10.5, -7), (-7, -3), (-3, 2.5), (2.5, 8), (8, 13), (13, 17), (17, 20.4)):
        z = (z0 + z1) / 2; w = interp(z, WID); m.b[own(z)][2].extend(slab(z0 - .3, z1 + .3, w, interp(z, BOT), interp(z, TOP), body, w / 17.4))
    for i, z in enumerate(np.arange(-8, 15, 3.8)):   # belly fringe
        for k in (-1, 1): m.b[own(z)][2].append(cube(k * interp(z, WID) * .3, interp(z, BOT) - 1.4 - (i % 2) * .7, interp(z, BOT) + 1, z, z + 3, 1.6, of(R, .1, .5)))
    def ring(z, th): t, b, w = interp(z, TOP), interp(z, BOT), interp(z, WID); cy = b + (t - b) * .52; q = math.radians(th); s = 1 / (abs(math.sin(q)) ** 2.5 + abs(math.cos(q)) ** 2.5) ** .4; return A(-w / 2 * math.sin(q) * s, cy + (t - cy) * math.cos(q) * s, z)
    for j, zb in enumerate(BANDS):
        for n, t0 in PARTS: m.bone(f"band{j}{n}", own(zb), ring(zb, t0), [], (0, 0, t0))
        for q in range(F["rows"]):
            z = zb + (q - (F["rows"] - 1) / 2) * 2.7; slope = math.degrees(math.atan2(interp(z + 2, TOP) - interp(z - 2, TOP), 4)); narrow = interp(z, WID) / 17.4; c = max(4, round(F["across"] * (.45 + .55 * narrow))); c -= (j * F["rows"] + q) % 2
            for i in range(c):
                th = (i - (c - 1) / 2) * SPAN / (F["across"] * (.5 + .5 * narrow)); G = {**F, **F["crown"]} if "crown" in F and abs(th) < 14 else F
                if abs(th) > 112 or ("bald" in pieces and th > 38 and th < 100 and 0 < z < 13): continue
                n, t0 = PARTS[0 if th < -36 else 2 if th > 36 else 1]; piv = m.b[f"band{j}{n}"][1]; w0 = ring(z, th) + A(0, 0, rng.uniform(-.7, .7)); loc = piv + rot(0, 0, -t0) @ (w0 - piv)
                l = G["l"] * rng.uniform(.86, 1.12) * (.62 + .38 * narrow) * (1 - .3 * max(0, abs(th) - 60) / 50) * (.72 if j == 0 else 1); sn = "broken" in pieces and j in (2, 3, 4) and th > 22
                spine(m, f"band{j}{n}", loc, th - t0 + rng.uniform(-5, 5), l * (rng.uniform(.22, .36) if sn else 1), G["th"] * (1.5 if sn else .8 if j == 0 else 1), ((1, 1),) if sn else G["seg"], np.clip(G["tilt"] + slope * (.55 if slope > 0 else .8), 4, 62) + rng.uniform(-5, 6), {**C, "tip": C["S"][2:]} if sn else C)
    G = F.get("crown", F)
    if "nape" in pieces:
        m.bone("piece_nape", "chest", (0, 17, -10), [])
        for i in range(7): spine(m, "piece_nape", (((i % 3) - 1) * 1.7, 15.6 + i * .8, -14 + i * 1.3), ((i % 3) - 1) * -11, G["l"] * 1.25, G["th"], G["seg"], 62, C)
    if "tuft" in pieces:
        m.bone("piece_tuft", "hips", (0, 14, 20), [])
        for i in range(8): spine(m, "piece_tuft", (((i % 4) - 1.5) * 1.5, 13 + (i // 4) * 2, 19.6), ((i % 4) - 1.5) * -16, G["l"] * 1.15, G["th"], G["seg"], 14 + (i // 4) * 20, {**C, "S": P("8c8478", "d8d2c4", "ece8dc", "f8f5ec"), "tip": P("f8f5ec", "ffffff")})
    # head: bare beak, a little bent, wet tip
    FC = C["face"]; face = lambda x, y, z: ramp(FC, .25 + .5 * noise(x, y, z, 2) + .2 * (noise(x, y, z) - .5)); hd = lambda x, y, z: put(body(x, y + 3, z), z < -17.6 + 1.5 * noise(x, y, z), face(x, y, z))
    tipc = lambda x, y, z: ramp(P("3c2f2d", "53423f", "6b5651"), noise(x, y, z))
    m.bone("head", "chest", (0, 11.5, -13), [cube(0, 7.6, 15, -17, -12.5, 8.4, hd), cube(0, 15, 16.2, -16.4, -12.5, 5.6, hd), cube(0, 8, 13.8, -19.4, -17, 6.4, hd), cube(0, 8.2, 12.4, -21.4, -19.4, 4.6, face)]
        + both(2.7, 3.36, 10.9, 12.7, -18.9, -17.3, of(FC, .75, 1)) + both(3, 3.5, 11.1, 12.4, -18.7, -17.5, solid(16, 11, 10)) + both(3.2, 3.6, 11.9, 12.3, -18.5, -18.1, solid(255, 252, 240)) + both(4, 4.4, 9.6, 12.8, -15, -14, solid(24, 16, 13)), (-14, 0, 0))
    m.bone("beak0", "head", (0, 10.2, -21), [cube(0, 8.6, 11.6, -25, -20.8, 3.2, face)], (-5, 0, 0)); m.bone("beak1", "beak0", (0, 10, -25), [cube(0, 8.8, 11, -28.6, -24.6, 2.5, face)], (-7, 0, 0)); m.bone("beak2", "beak1", (0, 9.9, -28.6), [cube(0, 9, 10.7, -31.6, -28.3, 2, tipc)] + both(.3, .8, 10.1, 10.6, -31.8, -31.4, solid(10, 7, 7)), (-7, 0, 0))
    for i in range(5): spine(m, "head", ((i - 2) * 1.6, 15.8 - abs(i - 2) * .7, -13.6), (i - 2) * -17, min(F["l"], 9) * .62, F["th"] * .7, ((1, 1),), 34, C)
    par, z = "beak2", -31
    for i in range(4): m.bone(f"tongue{i}", par, (0, 9.7, z), [cube(0, 9.4, 10, z - 3.2, z + .2, 1 - i * .12, of(TONGUE, .1, 1))]); par = f"tongue{i}"; z -= 3
    claw = lambda x, y, z: ramp(HORN, .1 + .5 * noise(x, y, z) + .3 * (np.mod(z, 2) > 1)); leg = lambda x, y, z: ramp(R, .3 + .4 * y / 12 + (hair(x, y, z, 1, 4) - .5) * .3); sole = of(P("3a2c26", "4c3a32", "5e493f"))
    for k, sd in SIDES:
        x = 6.6 * k; m.bone("F" + sd, "chest", (x, 12, -7), [cube(x, 5.4, 13, -10, -4, 5.6, leg)]); m.bone("F" + sd + "2", "F" + sd, (x, 6, -7), [cube(x, 1.6, 6.6, -9.6, -4.4, 5, leg)])
        m.bone("F" + sd + "3", "F" + sd + "2", (x, 1.8, -7), [cube(x, 0, 2.4, -11, -4.6, 6, sole)] + [b for d, l in ((-2.4, 2.6), (-1.2, 3.6), (0, 4), (1.2, 3.6), (2.4, 2.6)) for b in (cube(x + k * d, .5, 1.7, -11 - l, -10.4, .95, claw),)], (0, k * 14, 0))
        x = 6.2 * k; m.bone("H" + sd, "hips", (x, 12, 12), [cube(x, 5, 13, 8.2, 16, 6.4, leg)]); m.bone("H" + sd + "2", "H" + sd, (x + k, 5.6, 12.4), [cube(x + k, 1.4, 6.2, 10, 15, 4.8, leg)])
        m.bone("H" + sd + "3", "H" + sd + "2", (x + k, 1.6, 12.4), [cube(x + k, 0, 2.2, 8.4, 14.6, 4.6, sole)] + [cube(x + k + k * d, .4, 1.6, 8.4 - l, 9, w, claw) for d, l, w in ((-1.6, 3, 1), (-.4, 5.4, 1.15), (.9, 3.6, 1), (2, 2, .9))], (0, -k * 145, 0))
    return m
IN = {f"tongue{i}": ((0, 0, 0), (0, 0, 3 if i else 3.6)) for i in range(4)}
def lift(a, side=1.0, back=0, up=0):
    """raises the spines; `up` also turns those of the flanks towards the sky, or they would lie along the ground when it sinks"""
    return {f"band{j}{n}": r(-a * (1 if n == "T" else side) - back * max(0, j - 3), 0, up * {"L": 1, "T": 0, "R": -1}[n]) for j in range(6) for n, _ in PARTS}
STAND = {"hips": ((0, 0, 0), (0, 0, 0)), **IN}
WALK = {**IN, "hips": r(0, 3, 4), "chest": r(0, -5, 0), "head": r(4, -6, -3), "FL": r(-16), "FL2": r(10), "FR": r(20), "FR2": r(-14), "HL": r(-12), "HL2": r(8), "HR": r(18), "HR2": r(-10)}
UP = {"hips": r(56), "mid": r(8), "chest": r(4), "head": r(-46), "HL": r(-56, 0, 6), "HR": r(-56, 0, -6), "FL": r(4, 0, 4), "FR": r(-16, 0, -4), "FL2": r(6), "FR2": r(8), "FL3": r(-14), "FR3": r(4), "beak0": r(6), **{f"tongue{i}": ((0, 0, 0), (0, 0, 1.6)) for i in range(4)}, **lift(6)}
SUNK = {**IN, **lift(44, .85, 20, 42), "head": r(-30)}

# pictures ------------------------------------------------------------------
SKYB = (168, 200, 222)
def sunk(m, deep=20.5): return D.items(m, SUNK, at=(0, -deep, 0))
def earth(seed=2, rx=15, rz=22):
    g = np.random.default_rng(seed); o = []
    for i in range(30): a = 2 * math.pi * i / 30 + g.uniform(-.1, .1); s = g.uniform(2, 4.6); o.append((rot(0, g.uniform(0, 90), 0), A(rx * math.sin(a) * g.uniform(.92, 1.1), 0, 3 + rz * math.cos(a) * g.uniform(.92, 1.1)), [cube(0, -1, s * .55, -s / 2, s / 2, s, dirt)]))
    return o
def trunk(z=-17.5):
    holes = [cube(x, y, y + 1.6, z - .15, z + .3, 1.6, solid(30, 20, 14)) for x, y in ((-5, 41), (4, 47), (1, 54), (-3, 60), (6, 36), (-6, 52))]; cuts = [cube(x, y, y + 7, z - .12, z + .22, .7, of(hexs("a07a50", "b88f62"))) for x in (-7, -5.6, -4.2, 4.4, 5.8, 7.2) for y in (28 + abs(x),)]
    return [(I, A(0, 0, 0), [cube(0, -1, 92, z - 17, z, 20, bark)] + holes + cuts)]
def beside(sx, deep, yaw): v = rot(0, -yaw, 0) @ A(sx, 0, deep); return v[0], v[2]
def tag(im, *lines):
    d = ImageDraw.Draw(im); y = 8
    for t, s in lines: d.text((12, y), t, font=D.F(s) if hasattr(D, "F") else F(s), fill=(30, 36, 40)); y += s + 5
    return im
NOTE = {"needles": "A  Needles: many, long, thin", "thorns": "B  Thorns: few, thick, pointed", "crest": "C  Crest: a ridge of blades"}
def col(form):
    """one look, top to bottom: beside a player, against a trunk, gone into the ground, and what 20 blocks away leaves of it"""
    m = beast(form); W = 480; o = Image.new("RGB", (W, 1130)); Q = dict(sky=SKYB)
    o.paste(tag(shot(grass(128) + ground(m, WALK) + person(*beside(42, -6, 128), 150), 128, 9, 4.15, 186, 312, W, 340, **Q), (NOTE[form], 21)), (0, 0))
    o.paste(shot(grass(-66) + trunk() + ground(m, UP), -66, 8, 5.6, 205, 335, W, 370, **Q), (0, 340))
    o.paste(shot(grass(128) + earth() + sunk(m), 128, 17, 7.4, 236, 190, W, 270, **Q), (0, 710))
    far = shot(grass(128) + at(ground(m, WALK), *beside(-40, 0, 128)) + at(earth() + sunk(m), *beside(42, 0, 128)), 128, 5, 1.206 * SIZE, 120, 61, 240, 75, ss=3, **Q); o.paste(far.resize((480, 150), Image.NEAREST), (0, 980)); tag_ = ImageDraw.Draw(o); tag_.text((12, 1108), "20 blocks away, 1080p screen, x2", font=F(14), fill=(30, 36, 40))
    o.save(f"{OUT}/echidna_col_{form}.png"); m.name = form; print(stats(m), "| skeleton of bands:", sum(n.startswith("band") for n in m.b))
def pieces():
    ims = []
    for t, p in (("plain", ()), ("bald patch", ("bald",)), ("broken row", ("broken",)), ("nape", ("nape",)), ("white tuft", ("tuft",))): ims.append(tag(shot(ground(beast("needles", pieces=p), STAND), 118 if p != ("bald",) else 118, 14, 4.6, 136, 158, 288, 200, sky=WALL), (t, 17)))
    sheet(ims, 5, f"{OUT}/echidna_pieces.png")
def one_sheet():
    f = [f"{OUT}/echidna_col_{x}.png" for x in FORMS]; p = f"{OUT}/echidna_pieces.png"; o = Image.new("RGB", (1440, 1364), "white")
    for i, x in enumerate(f): o.paste(Image.open(x), (i * 480, 0))
    o.paste(Image.open(p), (0, 1164)); d = ImageDraw.Draw(o); d.text((12, 1138), "Ideas for pieces, shown on A: small parts to show or hide. They would go with any of the three.", font=F(17), fill=(30, 36, 40)); o.save(f"{OUT}/echidna_looks.png", optimize=True)
def clean(): [os.remove(x) for x in [f"{OUT}/echidna_col_{x}.png" for x in FORMS] + [f"{OUT}/echidna_pieces.png"]]
if __name__ == "__main__":
    for a in sys.argv[1:]: n, _, v = a.partition(":"); globals()[n](*([v] if v else []))
