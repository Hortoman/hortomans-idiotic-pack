"""Giant pangolin, chosen look (armour). Three axes that cross: FORM (plates and hump), COAT (paint and pattern), size. Plus skull, young, ball and the way it closes.
2 units per px. Preview only.   uv run -q --with pillow --with numpy python pangolin_v2.py <function>[:argument] ..."""
import json, sys
from kit import *
EARTHY = hexs("4c3826", "604832", "755a40")
FORMS = {
 "armour": dict(w=6.8, l=10, step=6.4, tilt=13, across=7, tip=(.62, 2.2), hump=30, th=1.3, bristle=0),
 "cone": dict(w=4.9, l=11, step=6.2, tilt=24, across=9, tip=(.46, 3.4), hump=28.5, th=1.1, bristle=1),
 "polished": dict(w=6.6, l=8.4, step=6.4, tilt=6, across=7, tip=(.76, 1.2), hump=31.5, th=1, bristle=0)}
P = lambda *h: hexs(*h)
WHITE = (P("8c8478", "b8b0a2", "d8d2c4", "ece8dc", "f8f5ec"), P("fffdf6", "ffffff"))
def plain(c, w, j, n, th, s): return c["R"], c["E"]
def white_tail(c, w, j, n, th, s): return WHITE if w == "tail" and j in (2, 3, 4) else (c["R"], c["E"])
def bands(c, w, j, n, th, s): return (c["R2"], c["E2"]) if (w == "body" and j % 3 == 1) or (w == "tail" and j % 2 == 1) else (c["R"], c["E"])
def flecks(c, w, j, n, th, s): return (c["R2"], c["E2"]) if w in ("body", "tail") and (s * 7919 % 101) < 24 else (c["R"], c["E"])
def play(c, w, j, n, th, s): k = (s * 37 + j * 3) % 5; return hexs(*c["set"][k].split()), c["E"]
COATS = {
 "amber": dict(R=P("3a1f0e", "5c3416", "8a5220", "b4742e", "cf9446"), E=P("d8b070", "ecd09a"), face=P("a87a62", "c4967c", "d9b096", "e8c6ae"), under=P("9c7c62", "b89a7e", "cdb296"), mask=0, pat=plain),
 "white tail": dict(R=P("2a0f0c", "4a1a14", "6e2a1e", "8c3c2a", "a65238"), E=P("c07a56", "dc9c74"), face=P("6a6668", "85807f", "9e9896", "b6b0aa"), under=P("8c7c74", "a89890", "c0b2a8"), mask=0, pat=white_tail),
 "moss": dict(R=P("17130d", "2a2a18", "424527", "5c6034", "767a44"), E=P("a89a58", "d0c07c"), R2=P("4a4424", "7a6f3a", "a3954f", "c2b468", "d8cc86"), E2=P("e4d89a", "f2eabc"), face=P("5c5146", "786a5a", "94846e", "aa9a82"), under=P("6a5c4a", "85755e", "9c8b72"), mask=1, pat=flecks),
 "ash": dict(R=P("16181c", "2a2e34", "40464e", "5a626a", "767e84"), E=P("8e969a", "b4babc"), R2=P("6a665e", "908a7e", "b2ab9c", "cdc6b6", "e0dacb"), E2=P("f0ebde", "fbf8f0"), face=P("3a3436", "4e4748", "645b5a", "7c716e"), under=P("6e6864", "8a837c", "a39b92"), mask=0, pat=bands),
 "opal": dict(R=P("1b2350", "24608c", "2fa39c", "7fd6b0", "e6c8ea"), E=P("c8f0e4", "f8e6fa"), set=["1b2350 1f3f74 24608c 2f86a0 4fb0b0", "123c60 1f7a8c 2fa39c 5fc8a8 9ae4c0", "2a2a6a 4a4a98 7a6cc0 a896d8 d4c0ee", "1b4a70 2f86a0 7fd6b0 b8ecd0 f0fae8", "4a2a6a 8c5aa0 c08cc8 e6c8ea fbeefc"], face=P("8a94b0", "a8b4c8", "c4d0dc", "dfe8ee"), under=P("7c8cac", "9cb0c4", "bcd0d8"), mask=0, pat=play)}
def interp(z, pts): return float(np.interp(z, [p[0] for p in pts], [p[1] for p in pts]))
def scale_paint(RE, z0, l, seed, cx, w, rim=.86, split=False, lo=.1):
    """one plate: dark root, body colour, pale worn edge. `split`: two plates painted on one box"""
    R, E = RE; sh = (math.sin(seed * 12.9898) * 43758.5) % 1
    def f(x, y, z):
        u = (z - z0) / l; q = np.abs(x - cx) / (w / 2); e = u if split is not False else np.maximum(u, q ** 4 * (u > .3)); n = noise(x + seed, y, z); c = ramp(R, lo + (.72 - lo) * u + (sh - .5) * .2 + (n - .5) * .12); c = put(c, e > rim, ramp(E, .25 + .7 * n))
        return put(c, (np.abs(x - cx) < .5) & (u < .95), ramp(R, .16 + .2 * n)) if split else c
    return f

class Beast(M):
    n_ = 0
    def plate(s, par, p, th, w, l, tilt, RE, F, k=1.0, tipped=True, lo=.1):
        """one plate: hinged at its front edge, turned round the body by `th`, free edge lifted by `tilt`. In the game: a turned box, not a bone"""
        x, y, z = p; h = F["th"] * k; a, b = F["tip"]; b = b * k; s.n_ += 1; f = scale_paint(RE, z, l + b, s.n_, x, w, lo=lo)
        cs = [cube(x, y - h, y, z - .6, z + l, w, f), cube(x, y - h * .9, y - .08, z + l, z + l + b, w * a, f)] if tipped else [cube(x, y - h, y, z - .6, z + l + b * .6, w * .96, scale_paint(RE, z, l + b * .6, s.n_, x, w * .96, lo=lo))]
        s.bone(f"_s{s.n_}", par, p, cs, (-tilt, 0, th))
    def scaled(s, root, k, about):
        """make a part bigger or smaller, paint included"""
        ok = s.under(root); a = A(*about)
        for n, (par, piv, cs) in list(s.b.items()):
            if not ok(n): continue
            def re(c): f = c[2]; return [a + (c[0] - a) * k, c[1] * k, (lambda x, y, z, f=f: f(a[0] + (x - a[0]) / k, a[1] + (y - a[1]) / k, a[2] + (z - a[2]) / k)), {}]
            s.b[n] = (par, a + (piv - a) * k, [re(c) for c in cs])
            for d in (s.bones, s.teeth):
                if n in d: d[n] = [re(c) for c in d[n]]
        return s

def beast(form="armour", coat="amber", young=False):
    F, C = dict(FORMS[form]), COATS[coat]
    if young: F.update(across=5, step=8.6, w=8.2, l=10.4, tilt=max(3, F["tilt"] * .3), tip=(F["tip"][0], F["tip"][1] * .6), hump=F["hump"] - 3, bristle=0)
    m = Beast("pangolin"); H = F["hump"]; rng = np.random.default_rng(3); R = C["R"]; soft = lambda RE: tuple(q + (A(236, 220, 200) - q) * .3 for q in RE) if young else RE; pat = lambda w, j, n=0, th=0: soft(C["pat"](C, w, j, n, th, m.n_ + 1))
    top = [(-34, 18.5), (-26, 21.5), (-16, 26), (-4, H), (6, H - .8), (16, 25.5), (24, 21.5)]; bot = [(-34, 10), (-24, 9.6), (-8, 11.5), (8, 11.5), (24, 12.5)]; wid = [(-34, 9), (-26, 12), (-14, 15), (0, 16.4), (12, 16), (24, 12.5)]
    skin = of(C["under"], .1, .95); dark = of(R, 0, .4); ring = lambda z: (interp(z, top), interp(z, bot), interp(z, wid))
    m.bone("hips", None, (0, 20, 14), []); m.bone("mid", "hips", (0, 18, 6), []); m.bone("chest", "mid", (0, 17, -10), []); m.bone("neck", "chest", (0, 14.5, -27), [])
    own = lambda z: "hips" if z > 5 else "mid" if z > -10 else "chest" if z > -27 else "neck"
    for z0, z1 in ((-33, -27), (-27, -18), (-18, -10), (-10, -2), (-2, 5.5), (5.5, 14), (14, 23)):
        t, b, w = ring((z0 + z1) / 2); m.b[own((z0 + z1) / 2)][2].extend([cube(0, b + .8, t - 5, z0 - .5, z1 + .5, w - 1.6, dark), cube(0, t - 5, t - 1.4, z0 - .5, z1 + .5, w - 6, dark), cube(0, b, b + 3.4, z0 - .4 - (z0 == -10) * .3, z1 + .4, w * .62, skin)])
    for j, z in enumerate(np.arange(-31, 23, F["step"])):
        t, b, w = ring(z); cy = (t + b) / 2 + 1; a, h = w / 2, t - cy; g = .72 + .28 * min(1, (z + 34) / 16); n = F["across"] + (0 if j % 2 else -1)
        for i in range(n):
            th = (i - (n - 1) / 2) * 218 / F["across"]; q = math.radians(th); m.plate(own(z), (-a * math.sin(q), cy + h * math.cos(q), z), math.degrees(math.atan2(math.sin(q) * h, math.cos(q) * a)), F["w"] * g, F["l"] * g, F["tilt"] + rng.uniform(-2, 3), pat("body", j, i, th), F)
    par, z, y = "hips", 22.5, 18
    for i, (w, d, l, a) in enumerate(((13, 9.6, 9, 14), (12.4, 8, 8.5, 6), (11, 6.6, 8, 0), (9, 5.4, 7.5, -6), (7, 4.2, 7, -8), (4.8, 3, 6, -8))):
        n = f"tail{i}"; m.bone(n, par, (0, y, z), [cube(0, y - d * .45, y + d * .4, z - 1.6, z + l + .4, w * .84, dark), cube(0, y - d * .52, y - d * .3, z - 1, z + l, w * .66, skin)], (a, 0, 0)); par = n; k = .62 + .38 * w / 13; nn = (5 if i < 4 else 3) + (i < 4 and form == "cone") * (i % 2)
        for q_ in range(nn): th = (q_ - (nn - 1) / 2) * 204 / nn; q = math.radians(th); m.plate(n, (-w * .46 * math.sin(q), y + d * .46 * math.cos(q), z + .4), math.degrees(math.atan2(math.sin(q) * d, math.cos(q) * w)), min(w * .56, 7.4 * k) if nn < 6 else 6.2 * k, l * 1.02, F["tilt"] * .8, pat("tail", i, q_, th), F, k, tipped=form == "cone")
        z += l
    m.plate(par, (0, y + .8, z - 1.4), 0, 3.6, 3.2, 4, pat("tail", 5), F, .8, False)
    FC = C["face"]
    def face(x, y, z):
        h = noise(x, y, z, 1.5); c = ramp(FC, .3 + (y - 10) / 14 + (h - .5) * .3)
        if C["mask"]: c = put(c, (np.abs(y - 15.4 + (z + 38) * .12) < 1.7) & (z < -34) & (z > -43), ramp(P("16130f", "2a241c"), h))
        return put(c, z < -48.6 + h * .5, ramp(P("241a1a", "3a2a29", "4e3a37"), h))
    hd = [cube(0, 10.4, 17.4, -37, -31, 8.6, face), cube(0, 17, 18.4, -36, -31, 6.4, face), cube(0, 10.8, 16.4, -41, -37, 7, face), cube(0, 10.8, 14.8, -44.4, -41, 5.2, face), cube(0, 10.7, 13.6, -47.4, -44.4, 3.7, face), cube(0, 10.7, 12.8, -49.6, -47.4, 2.5, face), cube(0, 10.5, 11, -46, -42, 2.2, of(MOUTH, 0, .5))] + both(.4, 1, 11.6, 12.3, -49.8, -49.4, solid(12, 8, 8))
    hd += both(3.2, 4, 13.8, 16.1, -39.8, -37.2, of(FC, .8, 1)) + both(3.5, 4.12, 14.1, 15.7, -39.4, -37.6, solid(18, 12, 10)) + both(3.7, 4.2, 15, 15.5, -39.2, -38.7, solid(255, 252, 240)) + both(3.9, 4.9, 12.6, 16, -34.6, -33.4, of(FC, .3, .8))
    # borrowed from the Sunda pangolin: a smooth cone, no teeth, cheek arch left open, a jaw like two splints
    sk = [cube(0, 11.8, 16.8, -36.6, -31.6, 7.4, bonec), cube(0, 16.8, 17.8, -35.6, -31.8, 5, bonec), cube(0, 12.2, 15.6, -40.6, -36.6, 5.8, bonec), cube(0, 12, 14.2, -44.2, -40.6, 4.2, bonec), cube(0, 11.9, 13.1, -47.2, -44.2, 3, bonec), cube(0, 12, 12.9, -47.5, -47.1, 1.8, HOLE)] + both(2.3, 3.05, 13.2, 15.2, -39.8, -37.4, HOLE) + both(2.9, 3.6, 12.2, 13, -38.4, -36.4, bonec) + both(1, 1.7, 10.9, 11.7, -46.6, -35.4, bonec)
    m.bone("head", "neck", (0, 14, -31), hd, (-6, 0, 0), skull=sk)
    for z, n, yy in ((-38.4, 3, 16.6), (-35.6, 3, 18.6)):
        for i in range(n): th = (i - 1) * 46; m.plate("head", (-3.1 * math.sin(math.radians(th)), yy - 2 + 2.1 * math.cos(math.radians(th)), z), th, 3.6, 4.4, F["tilt"] * .7, pat("head", 0), F, .8, False, .45)
    par, z = "head", -47
    for i, w in enumerate((1.5, 1.4, 1.3, 1.2, 1.1, 1)): m.bone(f"tongue{i}", par, (0, 11.2, z), [cube(0, 10.95, 11.6, z - 4.4, z + .3, w, of(TONGUE, .1, 1))]); par = f"tongue{i}"; z -= 4.2
    claw = lambda x, y, z: ramp(HORN, .15 + .5 * noise(x, y, z) + .25 * (np.mod(y, 2) > 1)); pad = of(EARTHY); lean = 7 + F["tilt"] * .5
    for k, sd in SIDES:
        for e, bn, x, yt, zc, wd, w2 in (("F", "chest", 7, 16, -18, 7.4, 6.4), ("H", "hips", 7, 18, 15, 9, 7.2)):
            x *= k; m.bone(e + sd, bn, (x, yt, zc), [cube(x, 7.4, yt + 2.5, zc - wd / 2, zc + wd / 2, 6.4, dark)]); m.bone(e + sd + "2", e + sd, (x, 8.4, zc), [cube(x, 2.4, 9.4, zc - w2 / 2, zc + w2 / 2, 5.8, dark)])
            for bone, ys, sz in ((e + sd, (yt + 1.5, yt - 3.5), wd), (e + sd + "2", (8.8, 5.6), w2)):
                for yy in ys:   # skirts of plates: outside, front, back; the free edge points down
                    lo = yy - 4.7; RE = pat("leg", 0); s0 = m.n_ + 1; m.n_ += 3
                    m.bone(f"_b{s0}", bone, (x + k * 3.2, yy, zc), [bar(*mir(k, abs(x) + 2.8, abs(x) + 4.1), lo, yy, zc - sz * .54, zc + sz * .54, lambda X, Y, ZZ, y0=yy, c=zc, q=s0, RE=RE, w=sz * 1.08: scale_paint(RE, 0, 4.7, q, c, w, .8, True, .2)(ZZ, X, y0 - Y))], (0, 0, k * lean))
                    for g in (-1, 1): zz = zc + g * sz / 2; m.bone(f"_b{s0 + (1 if g < 0 else 2)}", bone, (x, yy, zz), [bar(x - 3.1, x + 3.1, lo, yy, *sorted((zz - g * .4, zz + g * .9)), lambda X, Y, ZZ, y0=yy, c=x, q=s0 + g, RE=RE: scale_paint(RE, 0, 4.7, q, c, 6.2, .8, True, .2)(X, ZZ, y0 - Y))], (-g * lean, 0, 0))
            if e == "F":   # folded hand: it lands on its outer edge, claws under the palm
                m.bone("F" + sd + "3", "F" + sd + "2", (x, 3, zc), [cube(x, 1.7, 5, zc - 4.4, zc + 2.4, 6, pad), cube(x + k * 1.9, 0, 2.4, zc - 3.8, zc + 2.6, 2.8, pad)], (0, k * 24, 0))
                for i, (d, l) in enumerate(((-1.9, .8), (0, 1.12), (1.9, .85))): hook(m, f"C{sd}{i}", "F" + sd + "3", (x + k * d, 1.5, zc - 4.6), [(2.6 * l, 2.6, 1.7), (2.6 * l, 2.2, 1.3), (2.2 * l, 1.5, .9)], -4, (-168, 0, 0), claw)
            else:
                m.bone("H" + sd + "3", "H" + sd + "2", (x, 3, zc), [cube(x, .7, 3.4, zc - 5, zc + 3.4, 6.2, pad), cube(x + k * 1.3, 0, 1, zc - 4.4, zc + 3, 3.6, pad)], (0, k * 14, 0))
                for i, (d, l) in enumerate(((-2, .8), (0, 1), (2, .8))): hook(m, f"T{sd}{i}", "H" + sd + "3", (x + k * d, 2.2, zc - 4.8), [(1.8 * l, 2.2, 1.5), (1.8 * l, 1.6, 1.1)], 10, (-34, 0, 0), claw)
    if F["bristle"]:
        for i in range(16): z = -24 + i * 2.7; t, b, w = ring(z); m.b[own(z)][2].append(cube((-1) ** i * w * .4, b - 2.2 + rng.uniform(-1, 1), b + 1, z, z + .8, .8, of(C["under"], .6, 1)))
    if young:
        m.scaled("head", 1.45, (0, 14, -31)); m.scaled("tail0", .8, (0, 18, 22.5)); [m.scaled(e + sd + "3", 1.2, (k * 7, 0, z)) for k, sd in SIDES for e, z in (("F", -18), ("H", 15))]; m.scaled("hips", .5, (0, 0, 0)); m.name = "pangolin_young"
    return m
IN = {f"tongue{i}": ((0, 0, 0), (0, 0, 4.2 if i else 4.6)) for i in range(6)}
WALK = {"head": r(8), "neck": r(6), "FL": r(-20), "FL2": r(14), "FR": r(18), "FR2": r(-8), "HL": r(20), "HL2": r(-10), "HR": r(-18), "HR2": r(12), "tail1": r(0, 4), "tail2": r(0, 6), "tail3": r(0, 6), **IN}
UP = {"hips": r(48), "mid": r(12), "chest": r(4), "neck": r(-28), "head": r(-30), "HL": r(-48), "HR": r(-48), "tail0": r(-34), "tail1": r(-10), "tail2": r(-8), "FL": r(-40, 0, -8), "FR": r(-40, 0, 8), "FL2": r(40, 0, -34), "FR2": r(40, 0, 34), "FL3": r(-34, -24, 26), "FR3": r(-34, 24, -26), **{f"C{s}{i}{j}": r(186 if j == 0 else 18) for s in "LR" for i in range(3) for j in range(3)}, **IN}
EAT = {**WALK, "neck": r(2), "head": r(-2), **{f"tongue{i}": r(-6 if i < 3 else 8) for i in range(6)}}
CURL = {**{n: r(-v) for n, v in zip(("mid", "chest", "neck", "head"), (60, 68, 64, 56))}, **{f"tail{i}": r(v) for i, v in enumerate((80, 58, 44, 34, 24, 16))}, **{k + s: r(v) for k, v in dict(F=-30, F2=100, H=30, H2=-100).items() for s in "LR"}, **IN}   # the legs shut the gap
SKULLPOSE = {**IN}
def blend(a, b, u): return {n: tuple(tuple(p + (q - p) * u for p, q in zip(s, t)) for s, t in zip(a.get(n, (Z, Z)), b.get(n, (Z, Z)))) for n in {**a, **b}}

def ball(form="armour", coat="amber", R=22.5):
    """closed. Hollow in the game: a crouching player fits. It turns about x"""
    F, C = FORMS[form], COATS[coat]; m = Beast("pangolin_ball"); m.bone("ball", None, Z, []); q = 1.7; core = of(C["R"], 0, .35); n = round(2 * math.pi * R / (F["step"] * q)); n += n % 2
    m.b["ball"][2].extend([cube(0, -R * .3, R * .3, -R * .86, R * .86, R * 1.2, core), cube(0, -R * .86, R * .86, -R * .3, R * .3, R * 1.2, core), cube(0, -R * .62, R * .62, -R * .62, R * .62, R * 1.5, core), cube(0, -R * .34, R * .34, -R * .34, R * .34, R * 1.84, core)])
    for j in range(n):
        m.bone(f"ring{j}", "ball", Z, [], (-360 / n * j, 0, 0)); c = F["across"] - (j % 2)
        for i in range(c):
            th = (i - (c - 1) / 2) * 168 / F["across"]; t = math.radians(th); tail = abs(th) < 32 and 2 <= j <= n // 2; RE = C["pat"](C, "tail" if tail else "body", (2 + (j // 2) % 3) if tail and coat == "white tail" else j, i, th, m.n_ + 1); side = abs(th) > 60
            m.plate(f"ring{j}", (-R * math.sin(t), R * math.cos(t), -F["l"] * q * .4), th, F["w"] * q * (1.2 if form != "polished" else 1.1) * (.6 if side else 1), F["l"] * q * max(.4, math.cos(t)), max(F["tilt"] * .75, 9), RE, F, 1.5, not side)
    claw = of(HORN, .3, 1)
    for k, sd in SIDES:
        for a, l in ((35, 5), (100, 4)): m.bone(f"foot{sd}{a}", "ball", Z, [bar(*mir(k, R * .8, R * 1.02), 0, 2 + l, -3.4, 3.4, of(EARTHY)), *[bar(*mir(k, R * .84, R * 1.05), 2 + l, 6.4 + l, z - .8, z + .8, claw) for z in (-2.3, 0, 2.3)]], (a * k, 0, 0))
    return m
def stats(m): return f"{m.name}: {sum(len(c) for _, _, c in m.b.values())} boxes, {sum(not n.startswith('_') for n in m.b)} bones, {sum(n.startswith('_') for n in m.b)} plates"

# pictures ------------------------------------------------------------------
SIZE = 1.2   # asked for on 2026-12-28: everything 1.2 bigger in the game, by its client scale; in the pictures the player shrinks instead
GRASS = of(hexs("5f7a3c", "6c8a44", "7a994e", "88a758"), 0, .99, 2); FIELD = dict(hz=120, soil=(122, 153, 78))
def at(it, x=0, z=0, yaw=0, y=0, k=1): Q = rot(0, yaw, 0) * k; return [(Q @ R, Q @ t + A(x, y, z), c) for R, t, c in it]
def person(x, z, yaw=0): import family as Fm; return at(ground(Fm.person(), {}), x, z, yaw, k=2 / SIZE)
def grass(yaw, far=130, w=900):
    """a lawn whose far edge is level on screen"""
    return at([(I, A(0, 0, 0), [cube(0, -8, 0, -far, 500, w, GRASS)])], yaw=-yaw)
def closed(m, a, y=24.5): return D.items(m, {"ball": r(-a)}, at=(0, y, 0))
def on_tail(ma, P, k=.5):
    """where the young one sits: across the root of the tail"""
    R, t = ma.xf("tail0", P); return R, R @ (ma.b["tail0"][1] + A(0, 7, 9)) + t
def hero():
    m, y = beast(), beast(young=True); w = beast(coat="white tail"); P = {**WALK, "tail0": r(6)}; it = ground(m, P); dy = it[0][1] - D.items(m, P)[0][1]; R, t = on_tail(m, P); hang = {**IN, "head": r(10), **{e + s: r(-24 if e == "F" else 24, 0, (34 if s == "R" else -34)) for e in "FH" for s in "LR"}}; yo = [(R @ q, R @ (p - A(0, 5, 0)) + t + dy, c) for q, p, c in ground(y, hang)]
    s = grass(150) + at(it + yo, 98, 0, 124) + person(16, -20, 12) + at(ground(w, UP), -18, 0, -62) + at(closed(ball(), 30), -140, -10, 60)
    shot(s, 150, 12, 3.4, 474, 330, 960, 400, sky=(168, 200, 222)).save(f"{OUT}/pangolin_hero.png")
def cell(im, txt):
    d = ImageDraw.Draw(im); d.text((10, 8), txt, font=F(18), fill=(40, 46, 50)); return im
def grid(part="0"):
    """forms down, coats across"""
    f = list(FORMS)[int(part)]; o = [cell(framed(ground(beast(f, c), WALK), 124, 9, 288, 170, sky=WALL), f"{f} / {c}" if c == "amber" else c) for c in COATS]; sheet(o, 5, f"{OUT}/pangolin_grid{part}.png")
def parts():
    m = beast(); hd = m.under("head"); a = framed(D.items(m, IN, hd), 122, 5, 300, 240, pad=.1, sky=(58, 54, 52)); from skulls import framed_like
    s = framed_like(D.items(m, IN, hd), m.skull(IN), 122, 5, 300, 240, pad=.1); q = [m.sole(x, 177, 240, 1.2) for x in ("FL3", "HL3")]; o = Image.new("RGB", (1440, 240), (198, 208, 212)); x = 0
    for i in (a, s, q[0], q[1]): o.paste(i, (x, 0)); x += i.width + 3
    k = [(.85, 3, "white tail"), (1, 2, "moss"), (1.2, 4, "ash")]; it = []; X = 66
    for size, _, c in k: it += at(ground(beast(coat=c), WALK), X, 0, 0, k=size); X -= 62
    y = beast(young=True); it += at(ground(y, WALK), 104, -10); it += person(-104, 0)
    o.paste(shot(it, 160, 7, 1.85, 250, 205, 1440 - x, 240, sky=WALL), (x, 0)); o.save(f"{OUT}/pangolin_parts.png"); print("skull inside the head %.3f" % m.fits()[0])
def close_film(W=480, H=270):
    """walks, closes, swells into the hollow ball, rolls, hops"""
    m, b = beast(coat="white tail"), ball(coat="white tail"); fr = []; ms = []; Q = dict(sky=(168, 200, 222), ss=1); G = grass(118); W2 = blend(WALK, {**WALK, "FL": r(18), "FL2": r(-8), "FR": r(-20), "FR2": r(14), "HL": r(-18), "HL2": r(12), "HR": r(20), "HR2": r(-10), "tail1": r(0, -4), "tail2": r(0, -6), "tail3": r(0, -6)}, 1); run = 0
    tuft = lambda z: [(I, A(x, 0, (zz + z) % 300 - 150), [cube(0, 0, h, -1, 1, 2, GRASS), cube(3, 0, h * .7, 1, 3, 2, GRASS)]) for x, zz, h in ((-34, 0, 5), (-46, 90, 6), (40, 150, 4), (52, 40, 6), (-60, 200, 5), (36, 250, 4))]
    S = lambda it: fr.append(shot(G + tuft(run) + it, 118, 9, 2.15, W / 2, 216, W, H, **Q))
    for i in range(12): run += 1.6; S(ground(m, blend(WALK, W2, .5 - .5 * math.cos(math.pi * i / 6)))); ms.append(60)
    for i in range(1, 9): S(ground(m, blend(WALK, CURL, ease(0, 1, i / 8)))); ms.append(45)
    for k in (.86, .96, 1.05, 1): S([(R * k, t * k, c) for R, t, c in closed(b, 0)]); ms.append(45)
    N = 40
    for i in range(N):
        u = i / N; sp = ease(0, .35, u) * 9.6; run += sp; a = sum(ease(0, .35, j / N) * 9.6 for j in range(i + 1)) / 24.5 * 57.3; h = max(0, 1 - ((u - .66) / .17) ** 2) * 40; s = 1 - .1 * max(0, 1 - abs(u - .86) / .04); X = np.diag([1 + (1 - s) * .5, s, 1 + (1 - s) * .5]); S([(X @ R, X @ (t - A(0, 24.5, 0)) + A(0, 24.5 * s + h, 0), c) for R, t, c in closed(b, a)]); ms.append(40)
    fr[0].save(f"{OUT}/pangolin_close.webp", save_all=True, append_images=fr[1:], duration=ms, loop=0, quality=72, method=4)
def one_sheet():
    """joins hero, parts and the three grids into pangolin_sheet.png and drops the pieces"""
    f = [f"{OUT}/pangolin_{x}.png" for x in ("hero", "parts", "grid0", "grid1", "grid2")]; i = [Image.open(x).convert("RGB") for x in f]; i[0] = i[0].resize((1440, 600), Image.LANCZOS); o = Image.new("RGB", (1440, sum(x.height for x in i))); y = 0
    for x in i: o.paste(x, (0, y)); y += x.height
    o.save(f"{OUT}/pangolin_sheet.png", optimize=True); [os.remove(x) for x in f]
if __name__ == "__main__":
    for a in sys.argv[1:]: n, _, v = a.partition(":"); globals()[n](*([v] if v else []))
