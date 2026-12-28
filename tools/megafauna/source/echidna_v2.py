"""Giant echidna, finished. Look A (needles) is the usual one; thorns and crest are its rare forms. Three axes that cross: FORM (one model each), COAT (paint only), PIECES (bones shown or hidden in one model).
2 units per px. Preview only.   uv run -q --with pillow --with numpy python echidna_v2.py <function>[:argument] ..."""
import sys
from kit import *
import echidna_v1 as V
from echidna_v1 import FORMS, TOP, BOT, WID, BANDS, PARTS, SPAN, own, spine, earth, trunk, beside, tag, SKYB
from pangolin_v2 import SIZE, Beast, P, interp, at, grass, person, WALL, blend, stats, play, cell
WHITE = P("8c8478", "d8d2c4", "ece8dc", "f8f5ec"), P("f8f5ec", "ffffff")
def plain(c, j, th, s): return c["S"], c["tip"]
def bands(c, j, th, s): return (c["S2"], c["tip2"]) if j % 2 else plain(c, j, th, s)
def stripe(c, j, th, s): return (c["S2"], c["tip2"]) if abs(th) < 17 else plain(c, j, th, s)
def flecks(c, j, th, s): return (c["S2"], c["tip2"]) if s * 7919 % 101 < 26 else plain(c, j, th, s)
def shine(c, j, th, s): return hexs(*c["set"][(s * 37 + j * 3) % 5].split()), c["tip"]
COATS = {
 "straw": dict(V.COAT, pat=plain),
 "magpie": dict(R=P("0e0d10", "19181c", "27262b", "39373d", "4d4a50"), S=P("26242a", "a09a92", "ddd8cc", "f4f0e6", "fbf8f0"), tip=P("100f12", "1d1c20"), S2=P("0f0e12", "1e1c22", "2e2b32", "403c44", "534e56"), tip2=P("5c5760", "726c76"), face=P("2a282c", "3a373b", "4d494d", "625d60"), skin=P("7a6a66", "95827c", "ab9890"), pat=bands),
 "ember": dict(R=P("2c0f0a", "481a10", "6a2a18", "8c3e22", "ab5630"), S=P("2a100a", "54200f", "8a3616", "b85220", "d07030"), tip=P("240e0a", "38160e"), S2=P("7c4a1c", "c08838", "e6bc62", "f6dc92", "fbeab4"), tip2=P("f8e6ae", "fff4d0"), face=P("6a4a40", "876154", "a47a6a", "bd9584"), skin=P("9a6a58", "b5846e", "caa08a"), pat=stripe),
 "lichen": dict(R=P("1d211c", "2f352d", "464e42", "616a5a", "7f8874"), S=P("3a3d38", "6e746a", "9aa094", "bcc1b4", "d2d6ca"), tip=P("23261f", "343830"), S2=P("4e5a26", "7e8c36", "a9b650", "c9d274", "dde49a"), tip2=P("e4eaa8", "f2f5c8"), face=P("4a4c48", "62645e", "7c7e76", "989a90"), skin=P("7c7468", "968c7e", "aca294"), pat=flecks),
 "opal": dict(R=P("1b2350", "24608c", "2fa39c", "7fd6b0", "e6c8ea"), S=P("1b2350", "24608c", "2fa39c", "7fd6b0", "e6c8ea"), tip=P("c8f0e4", "f8e6fa"), set=["1b2350 1f3f74 24608c 2f86a0 4fb0b0", "123c60 1f7a8c 2fa39c 5fc8a8 9ae4c0", "2a2a6a 4a4a98 7a6cc0 a896d8 d4c0ee", "1b4a70 2f86a0 7fd6b0 b8ecd0 f0fae8", "4a2a6a 8c5aa0 c08cc8 e6c8ea fbeefc"], face=P("8a94b0", "a8b4c8", "c4d0dc", "dfe8ee"), skin=P("7c8cac", "9cb0c4", "bcd0d8"), pat=shine)}
WORN = (2, 3, 4, 5)          # the bands of one flank whose spines can be whole, snapped or gone
PIECES = {"flank": ("whole", "broken", "bald"), "neck": ("plain", "nape"), "rump": ("plain", "tuft")}
def hides(flank="whole", neck="plain", rump="plain"):
    """bones the game hides for this individual. Every piece is in the one model"""
    return {f"side{j}" for j in WORN if flank != "whole"} | {f"stub{j}" for j in WORN if flank != "broken"} | ({"scar"} if flank != "bald" else set()) | ({"nape"} if neck != "nape" else set()) | ({"tuft"} if rump != "tuft" else set())
def wear(m, **p):
    """the same model with this individual's pieces hidden, for the pictures"""
    h = hides(**p); drop = lambda n: n in h or (n[0] == "_" and m.b[n][0] in h)
    for n in [n for n in m.b if drop(n)]: m.b[n] = (m.b[n][0], m.b[n][1], [])
    return m

def beast(form="needles", coat="straw", young=False):
    F, C = dict(FORMS[form]), COATS[coat]; R = C["R"]; m = Beast("echidna"); rng = np.random.default_rng(5)
    if young: F = dict(rows=1, across=7, l=6.4, th=1.3, seg=((1, 1),), tilt=26); C = {**C, "tip": C["S"][2:]}   # few, short, still soft: no dark points yet
    hue = lambda j, th: dict(zip(("S", "tip"), C["pat"](C, j, th, m.n_ + 1))) if not young or coat == "opal" else dict(S=C["S"], tip=C["tip"])
    def body(x, y, z):
        h = hair(x, y, z, 2, 5); return ramp(R, .26 + .45 * (y - 5) / 20 + (h - .5) * .34 + (noise(x, y, z) - .5) * .12)
    m.bone("hips", None, (0, 13, 14), []); m.bone("mid", "hips", (0, 13, 8), []); m.bone("chest", "mid", (0, 13, -3), [])
    for z0, z1 in ((-14, -10.5), (-10.5, -7), (-7, -3), (-3, 2.5), (2.5, 8), (8, 13), (13, 17), (17, 20.4)):
        z = (z0 + z1) / 2; w = interp(z, WID); m.b[own(z)][2].extend(slab(z0 - .3, z1 + .3, w, interp(z, BOT), interp(z, TOP), body, w / 17.4))
    for i, z in enumerate(np.arange(-8, 15, 3.8)):
        for k in (-1, 1): m.b[own(z)][2].append(cube(k * interp(z, WID) * .3, interp(z, BOT) - 1.4 - (i % 2) * .7, interp(z, BOT) + 1, z, z + 3, 1.6, of(R, .1, .5)))
    def ring(z, th): t, b, w = interp(z, TOP), interp(z, BOT), interp(z, WID); cy = b + (t - b) * .52; q = math.radians(th); s = 1 / (abs(math.sin(q)) ** 2.5 + abs(math.cos(q)) ** 2.5) ** .4; return A(-w / 2 * math.sin(q) * s, cy + (t - cy) * math.cos(q) * s, z)
    for j, zb in enumerate(BANDS):
        for n, t0 in PARTS: m.bone(f"band{j}{n}", own(zb), ring(zb, t0), [], (0, 0, t0))
        if j in WORN and not young: p = m.b[f"band{j}R"][1]; m.bone(f"side{j}", f"band{j}R", p, []); m.bone(f"stub{j}", f"band{j}R", p, [])
        for q in range(F["rows"]):
            z = zb + (q - (F["rows"] - 1) / 2) * 2.7; slope = math.degrees(math.atan2(interp(z + 2, TOP) - interp(z - 2, TOP), 4)); narrow = interp(z, WID) / 17.4; c = max(4, round(F["across"] * (.45 + .55 * narrow))); c -= (j * F["rows"] + q) % 2
            for i in range(c):
                th = (i - (c - 1) / 2) * SPAN / (F["across"] * (.5 + .5 * narrow)); G = {**F, **F["crown"]} if "crown" in F and abs(th) < 14 else F
                if abs(th) > 112: continue
                n, t0 = PARTS[0 if th < -36 else 2 if th > 36 else 1]; piv = m.b[f"band{j}{n}"][1]; w0 = ring(z, th) + A(0, 0, rng.uniform(-.7, .7)); loc = piv + rot(0, 0, -t0) @ (w0 - piv); piece = n == "R" and j in WORN and not young
                l = G["l"] * rng.uniform(.86, 1.12) * (.62 + .38 * narrow) * (1 - .3 * max(0, abs(th) - 60) / 50) * (.72 if j == 0 else 1); tz, tl = th - t0 + rng.uniform(-5, 5), np.clip(G["tilt"] + slope * (.55 if slope > 0 else .8), 4, 62) + rng.uniform(-5, 6); CC = {**C, **hue(j, th)}
                spine(m, f"side{j}" if piece else f"band{j}{n}", loc, tz, l, G["th"] * (.8 if j == 0 else 1), G["seg"], tl, CC)
                if piece: spine(m, f"stub{j}", loc, tz, max(2.6, l * rng.uniform(.2, .3)), G["th"] * 1.25, ((1, 1),), tl, {**CC, "tip": CC["S"][2:]})
    if not young:
        G = F.get("crown", F); x0 = ring(6, 72); sk = lambda k: of(C["skin"], *k)     # the bald side: bare skin over the fur, two old claw marks
        m.bone("scar", "mid", tuple(x0), [cube(0, x0[1] - 4.6, x0[1] + 4.4, -.5, 8.6, .8, sk((.2, .95))), cube(0, x0[1] - 6, x0[1] + 2.6, 1.4, 6.6, .7, sk((.1, .8)))] + [cube(0, x0[1] - 3.4 + d, x0[1] + 3 + d, z, z + .8, 1.1, sk((0, .15))) for z, d in ((2.2, 0), (4.6, -.8))], Z)
        m.b["scar"] = (m.b["scar"][0], m.b["scar"][1], [[c[0] + A(x0[0] - .15, 0, 0), *c[1:]] for c in m.b["scar"][2]])
        m.bone("nape", "chest", (0, 17, -10), []); m.bone("tuft", "hips", (0, 14, 20), [])
        for i in range(7): spine(m, "nape", (((i % 3) - 1) * 1.7, 15.6 + i * .8, -14 + i * 1.3), ((i % 3) - 1) * -11, G["l"] * 1.25, G["th"], G["seg"], 62, {**C, **hue(0, 0)})
        for i in range(8): spine(m, "tuft", (((i % 4) - 1.5) * 1.5, 13 + (i // 4) * 2, 19.6), ((i % 4) - 1.5) * -16, G["l"] * 1.15, G["th"], G["seg"], 14 + (i // 4) * 20, {**C, "S": WHITE[0], "tip": WHITE[1]})
    FC = C["face"]; face = lambda x, y, z: ramp(FC, .25 + .5 * noise(x, y, z, 2) + .2 * (noise(x, y, z) - .5)); hd = lambda x, y, z: put(body(x, y + 3, z), z < -17.6 + 1.5 * noise(x, y, z), face(x, y, z)); tipc = lambda x, y, z: ramp(P("3c2f2d", "53423f", "6b5651"), noise(x, y, z))
    # skull borrowed from the long-beaked echidnas: a smooth dome, a beak like a bent straw, no teeth, two splints for a jaw. The real one was never found
    m.bone("head", "chest", (0, 11.5, -13), [cube(0, 7.6, 15, -17, -12.5, 8.4, hd), cube(0, 15, 16.2, -16.4, -12.5, 5.6, hd), cube(0, 8, 13.8, -19.4, -17, 6.4, hd), cube(0, 8.2, 12.4, -21.4, -19.4, 4.6, face)]
        + both(2.7, 3.36, 10.9, 12.7, -18.9, -17.3, of(FC, .75, 1)) + both(3, 3.5, 11.1, 12.4, -18.7, -17.5, solid(16, 11, 10)) + both(3.2, 3.6, 11.9, 12.3, -18.5, -18.1, solid(255, 252, 240)) + both(4, 4.4, 9.6, 12.8, -15, -14, solid(24, 16, 13)), (-14, 0, 0),
        skull=[cube(0, 9.4, 14.4, -16.6, -12.8, 7, bonec), cube(0, 14.4, 15.4, -16, -13.2, 4.8, bonec), cube(0, 9.4, 13, -19.1, -16.6, 5, bonec), cube(0, 9.4, 11.8, -21.2, -19.1, 3.4, bonec)] + both(2, 2.62, 10.7, 12.2, -18.7, -17.2, HOLE) + both(1, 1.6, 8.3, 9, -21, -14.6, bonec))
    m.bone("beak0", "head", (0, 10.2, -21), [cube(0, 8.6, 11.6, -25, -20.8, 3.2, face)], (-5, 0, 0), skull=[cube(0, 9.4, 11.2, -24.8, -20.9, 2.4, bonec)] + both(.5, .95, 8.7, 9.1, -24.8, -20.9, bonec)); m.bone("beak1", "beak0", (0, 10, -25), [cube(0, 8.8, 11, -28.6, -24.6, 2.5, face)], (-7, 0, 0), skull=[cube(0, 9.4, 10.7, -28.4, -24.7, 1.8, bonec)] + both(.3, .7, 8.85, 9.2, -28.4, -24.7, bonec))
    m.bone("beak2", "beak1", (0, 9.9, -28.6), [cube(0, 9, 10.7, -31.6, -28.3, 2, tipc)] + both(.3, .8, 10.1, 10.6, -31.8, -31.4, solid(10, 7, 7)), (-7, 0, 0), skull=[cube(0, 9.4, 10.5, -31.4, -28.4, 1.4, bonec), cube(0, 10, 10.45, -31.5, -31, .8, HOLE)])
    for i in range(5): spine(m, "head", ((i - 2) * 1.6, 15.8 - abs(i - 2) * .7, -13.6), (i - 2) * -17, min(F["l"], 9) * .62, F["th"] * .7, ((1, 1),), 34, {**C, **hue(0, (i - 2) * 20)})
    par, z = "beak2", -31
    for i in range(4): m.bone(f"tongue{i}", par, (0, 9.7, z), [cube(0, 9.4, 10, z - 3.2, z + .2, 1 - i * .12, of(TONGUE, .1, 1))]); par = f"tongue{i}"; z -= 3
    claw = lambda x, y, z: ramp(HORN, .1 + .5 * noise(x, y, z) + .3 * (np.mod(z, 2) > 1)); leg = lambda x, y, z: ramp(R, .3 + .4 * y / 12 + (hair(x, y, z, 1, 4) - .5) * .3); sole = of(P("3a2c26", "4c3a32", "5e493f"))
    for k, sd in SIDES:
        x = 6.6 * k; m.bone("F" + sd, "chest", (x, 12, -7), [cube(x, 5.4, 13, -10, -4, 5.6, leg)]); m.bone("F" + sd + "2", "F" + sd, (x, 6, -7), [cube(x, 1.6, 6.6, -9.6, -4.4, 5, leg)])
        m.bone("F" + sd + "3", "F" + sd + "2", (x, 1.8, -7), [cube(x, 0, 2.4, -11, -4.6, 6, sole)] + [cube(x + k * d, .5, 1.7, -11 - l, -10.4, .95, claw) for d, l in ((-2.4, 2.6), (-1.2, 3.6), (0, 4), (1.2, 3.6), (2.4, 2.6))], (0, k * 14, 0))
        x = 6.2 * k; m.bone("H" + sd, "hips", (x, 12, 12), [cube(x, 5, 13, 8.2, 16, 6.4, leg)]); m.bone("H" + sd + "2", "H" + sd, (x + k, 5.6, 12.4), [cube(x + k, 1.4, 6.2, 10, 15, 4.8, leg)])
        m.bone("H" + sd + "3", "H" + sd + "2", (x + k, 1.6, 12.4), [cube(x + k, 0, 2.2, 8.4, 14.6, 4.6, sole)] + [cube(x + k + k * d, .4, 1.6, 8.4 - l, 9, w, claw) for d, l, w in ((-1.6, 3, 1), (-.4, 5.4, 1.15), (.9, 3.6, 1), (2, 2, .9))], (0, -k * 145, 0))
    if young: m.scaled("head", 1.4, (0, 11.5, -13)); [m.scaled(e + sd + "3", 1.2, (k * 6.6, 0, z)) for k, sd in SIDES for e, z in (("F", -7), ("H", 12.4))]; m.scaled("hips", .5, (0, 0, 0)); m.name = "echidna_young"
    return m
from echidna_v1 import IN, WALK, UP, STAND
def lift(a, side=1.0, back=0, up=0, young=False): return V.lift(a, side, back, up)
LEGS = lambda f, h: {**{"F" + s: r(f) for s in "LR"}, **{"H" + s: r(h) for s in "LR"}}
at_y = lambda P, y, z=0, turn=(0, 0, 0): {**P, "hips": (turn, (0, y, z))}
# sinks by itself: the drop is in the root bone, so the film carries it into the game
SUNK = at_y({**IN, **lift(44, .85, 20, 42), "head": r(-30)}, -20.5)
FLAT = at_y({**IN, **lift(40, .8, 14, 20), "head": r(-22), "FL": r(-58, 0, 0), "FR": r(-58, 0, 0), "HL": r(58), "HR": r(58), "FL2": r(-26), "FR2": r(-26), "HL2": r(24), "HR2": r(24)}, -4.2)
YOUNG_SUNK = at_y({**IN, **V.lift(30, .8, 10, 10), "head": r(-10), "HL": r(64, 0, 10), "HR": r(30, 0, -10), "HL2": r(20)}, -2.6, -1, (-58, 0, 0))
NOSE = {**SUNK, "chest": r(16), "head": r(44)}

# pictures ------------------------------------------------------------------
Q = dict(sky=SKYB)
def free(m, P, x=0, z=0, yaw=0): return at(D.items(m, P), x, z, yaw)
def hero():
    """against the trunk; walking; gone into the ground; a young one that sinks badly; a player for scale"""
    a, b, c, y = wear(beast()), wear(beast(coat="magpie"), rump="tuft"), wear(beast(coat="ember")), beast(young=True); yaw = 128
    put_ = lambda it, sx, d, t=0: at(it, *beside(sx, d, yaw), t)
    s = grass(yaw) + put_(trunk() + ground(a, UP), -72, 6, -58) + put_(ground(b, WALK), -8, 0) + put_(earth() + free(c, SUNK), 66, 10) + put_(earth(4, 7, 9) + free(y, YOUNG_SUNK), 36, -34, 20) + person(*beside(112, 26, yaw), 160)
    shot(s, yaw, 11, 3.5, 452, 322, 960, 400, **Q).save(f"{OUT}/echidna_hero.png")
def grid(part="0"):
    f = list(FORMS)[int(part)]; w = {0: {}, 1: {}, 2: {}}[int(part)]; sheet([cell(framed(ground(wear(beast(f, c), **w), WALK), 124, 9, 288, 176, sky=WALL), f"{f} / {c}" if c == "straw" else c) for c in COATS], 5, f"{OUT}/echidna_grid{part}.png")
def parts():
    from skulls import framed_like
    m = wear(beast()); hd = m.under("head"); a = framed(D.items(m, IN, hd), 118, 5, 300, 220, pad=.1, sky=(58, 54, 52)); s = framed_like(D.items(m, IN, hd), m.skull(IN), 118, 5, 300, 220, pad=.1); q = [m.sole(x, 177, 220, 1.4) for x in ("FL3", "HL3")]
    o = Image.new("RGB", (1440, 220), (198, 208, 212)); x = 0
    for i in (a, s, *q): o.paste(i, (x, 0)); x += i.width + 3
    it = [] ; X = 46
    for size, c in ((.85, "ember"), (1, "straw"), (1.2, "lichen")): it += at(ground(wear(beast(coat=c)), WALK), X, 0, 0, k=size); X -= 42
    it += at(ground(beast(young=True), WALK), 76, -6) + person(-84, 0); o.paste(shot(it, 160, 7, 2.35, 240, 178, 1440 - x, 220, sky=WALL), (x, 0)); o.save(f"{OUT}/echidna_parts.png"); print("skull inside the head", m.fits()[0], m.fits()[1])
def pieces():
    v = [("whole", {}), ("flank: broken", dict(flank="broken")), ("flank: bald", dict(flank="bald")), ("neck: nape", dict(neck="nape")), ("rump: tuft", dict(rump="tuft"))]
    sheet([cell(shot(ground(wear(beast(), **p), WALK), 126, 14, 4.6, 140, 158, 288, 196, sky=WALL), t) for t, p in v], 5, f"{OUT}/echidna_piecesrow.png")
def poses():
    m = wear(beast()); y = beast(young=True); stone = lambda yaw: at([(I, A(0, 0, 0), [cube(0, -8, 0, -130, 500, 900, of(P("6c6e70", "787a7c", "848688", "909294"), 0, .99, 4))])], yaw=-yaw); w = []
    for t, it in (("asks first: the nose out", grass(128) + earth() + free(m, NOSE)), ("on stone: flat, all up", stone(128) + free(m, FLAT)), ("sunk", grass(128) + earth() + free(m, SUNK)), ("young: the bottom stays out", grass(128) + earth(4, 7, 9) + free(y, YOUNG_SUNK))): w.append(cell(shot(it, 128, 13, 5.4 if "young" not in t else 8, 190, 176, 360, 220, **Q), t))
    sheet(w, 4, f"{OUT}/echidna_poses.png")
N = 26
def sink(i, n=N):
    """0 standing .. 1 gone: digs with a shiver, sinks level, the spines rise last"""
    u = i / n; d = ease(.12, .86, u); up = ease(.5, 1, u); w = math.sin(i * 2.1) * (1 - ease(.8, .95, u)) * ease(.02, .14, u); P = blend(STAND, SUNK, up); dig = {s + k: r((26 if s == "F" else -22) * w * (1 if k == "L" else -1), 0, 14 * d * (1 if k == "L" else -1)) for s in "FH" for k in "LR"}
    return {**P, **dig, "head": r(-30 * ease(.3, .7, u)), "hips": ((0, 0, 3.2 * w), (0, -20.5 * d, 0))}
def film(W=480, H=270):
    m = wear(beast(coat="straw")); W2 = {**WALK, "FL": r(20), "FL2": r(-14), "FR": r(-16), "FR2": r(10), "HL": r(18), "HL2": r(-10), "HR": r(-12), "HR2": r(8), "hips": r(0, -3, -4), "chest": r(0, 5, 0)}; fr, ms = [], []; G = grass(128)
    def S(it, t=60): fr.append(shot(G + it, 128, 14, 4.3, 240, 186, W, H, ss=1, **Q)); ms.append(t)
    for i in range(12): S(at(ground(m, blend(WALK, W2, .5 - .5 * math.cos(math.pi * i / 6))), 0, 22 - 22 * i / 11))
    for i in range(N + 1):
        k = ease(.1, .8, i / N); e = [(R * (.2 + .8 * k), t * A(.55 + .45 * k, 1, .55 + .45 * k) - A(0, 3 * (1 - k), 0), c) for R, t, c in earth()] if k else []; S(e + free(m, sink(i)), 55)
    for i in range(10): S(earth() + free(m, SUNK), 70)
    for i in list(range(0, 11)) + [10] * 9: S(earth() + free(m, blend(SUNK, NOSE, ease(0, 1, i / 10))), 60)
    fr[0].save(f"{OUT}/echidna_sink.webp", save_all=True, append_images=fr[1:], duration=ms, loop=0, quality=72, method=4)
def one_sheet():
    f = [f"{OUT}/echidna_{x}.png" for x in ("hero", "poses", "parts", "grid0", "grid1", "grid2", "piecesrow")]; i = [Image.open(x).convert("RGB") for x in f]; i[0] = i[0].resize((1440, 600), Image.LANCZOS); o = Image.new("RGB", (1440, sum(x.height for x in i))); y = 0
    for x in i: o.paste(x, (0, y)); y += x.height
    o.save(f"{OUT}/echidna_sheet.png", optimize=True); [os.remove(x) for x in f]
if __name__ == "__main__":
    for a in sys.argv[1:]: n, _, v = a.partition(":"); globals()[n](*([v] if v else []))
