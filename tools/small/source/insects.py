"""The small ones: ants of four trades, termites of two kinds, dung beetle, rhinoceros beetle. One builder per body plan. Preview only.
uv run -q --with pillow --with numpy python insects.py [ants] [termites] [beetles]     (ants also draws today's model with the pack's own code)"""
import sys
from kit import *
from pangolin_v2 import at
def named(im, text): ImageDraw.Draw(im).text((10, 8), text, font=D.F(20), fill=(28, 30, 32)); return im
def shell(R, y0, y1, seed=0, gl=.5, hi=.99, seam=None):
    """polished: dark below, lighter above, one bright line where the light sits, a few hairs"""
    def f(x, y, z):
        q = (y - y0) / (y1 - y0); n = noise(x, y, z); c = ramp(R, np.clip(.12 + .5 * q + (n - .5) * .16, 0, .82)); c = put(c, (np.abs(q - .76) < .06) & (noise(x + seed, y, z, 3) > gl), ramp(R, hi + 0 * x)); c = put(c, n > .985, ramp(R, .02 + 0 * x)); return c if seam is None else put(put(c, z > seam - 1.3, ramp(R, .74 + .12 * n)), z > seam - .5, ramp(R, .04 + 0 * x))
    return f
P_ = lambda body, joint, jaw, eye=("0c0a0a", "1c1614", "4a3c34"), sac=None: dict(body=hexs(*body), joint=hexs(*joint), jaw=hexs(*jaw), eye=hexs(*eye), sac=hexs(*(sac or body)))
ANTS = {
    "fire": P_(("3a0e08", "57160b", "76200e", "962c12", "b43c18", "cc5424", "e27a3c", "f6b078"), ("2a0c08", "44140c", "601e10"), ("1c0a08", "30120c", "4c2014", "6a3420")),
    "leaf": P_(("36180c", "4e2410", "683216", "82421e", "9a5428", "b06a36", "c48650", "dcae7c"), ("2c140a", "44200e", "5e3016"), ("24100a", "3c1c10", "583018", "744426")),
    "honey": P_(("2a180c", "3e2410", "543418", "6c4622", "84592e", "9c6e3c", "b48850", "d4b07c"), ("6a4a22", "8a6430", "aa8042"), ("20120a", "34200f", "4c3218", "664626"), sac=("8a4a0c", "ac6410", "cc8218", "e4a028", "f4be44", "fcd870", "fff0b0")),
    "bullet": P_(("0e0c10", "181519", "242026", "322c33", "423a42", "564c54", "766a72", "aca0a6"), ("2a1610", "402218", "583022"), ("1c0e0a", "341a10", "50291a", "6e3c26")),
}
def seg(m, n, par, p0, p1, w0, w1, f, knob=0):
    p0, p1 = A(*p0), A(*p1); v = p1 - p0; L = float(np.linalg.norm(v)); v = v / L; x, y, z = p0; h = L * .55
    m.bone(n, par, p0, [cube(x, y - w0 / 2, y + w0 / 2, z - h, z + w0 * .3, w0, f), cube(x, y - w1 / 2, y + w1 / 2, z - L - w1 * .2, z - h, w1, f)] + ([cube(x, y - knob / 2, y + knob / 2, z - L - knob * .5, z - L + knob * .5, knob, f)] if knob else []), (math.degrees(math.asin(np.clip(v[1], -1, 1))), math.degrees(math.atan2(-v[0], -v[2])), 0))
def legs(m, par, spec, f, fj, w=2.6):
    """spec: (hip, knee, ankle, toe) on the left side, front to back; three parts and a foot"""
    for i, pts in enumerate(spec):
        for k, n in SIDES:
            q = [(k * a, b, c) for a, b, c in pts]; m.bone(f"leg{i}{n}", par, q[0], []); seg(m, f"fe{i}{n}", f"leg{i}{n}", q[0], q[1], w * 1.25, w * .9, f, w * 1.2); seg(m, f"ti{i}{n}", f"leg{i}{n}", q[1], q[2], w * .85, w * .62, f); seg(m, f"ta{i}{n}", f"leg{i}{n}", q[2], q[3], w * .5, w * .42, fj)
def ant(kind="fire", caste="worker", load=None, full=0.0):
    """caste: worker, soldier, minim, jar (honey), winged, queen"""
    K = ANTS[kind]; m = M("ant"); m.show, m.female, m.young = kind, False, False; b, J = shell(K["body"], 12, 30), of(K["joint"], .1, .9); c = cube; big = {"soldier": 1.42, "minim": 1.0}.get(caste, 1.0)
    T = [c(0, 15, 25.4, -10, -1, 9.4, b), c(0, 16.4, 26.6, -8.6, -2.4, 6.6, b), c(0, 15.4, 23.6, -1, 6, 8, b), c(0, 15.6, 22.6, 6, 12.4, 7, b), c(0, 20, 21.2, -1.4, -.6, 8.6, J)]
    if kind in ("fire", "leaf", "bullet"): T += [bar(*mir(k, 1.4, 2.8), 22, 26 if kind != "leaf" else 29, 8.6, 10.4, J) for k in (-1, 1)]
    if kind == "leaf": T += [bar(*mir(k, 2.2, 3.6), 26, 30, z, z + 1.6, J) for k in (-1, 1) for z in (-8, -3)]
    if caste == "queen": T = [c(0, 13, 28, -13, 5, 14, b), c(0, 15, 30, -11, 3, 10, b), c(0, 15, 24, 5, 12.4, 9, b), c(0, 21, 22.2, -4, -3, 14.4, J)] + [bar(*mir(k, 4.6, 7.4), 26, 28.6, z, z + 3, J) for k in (-1, 1) for z in (-7, -2)]
    m.bone("body", None, (0, 20, 2), T); two = kind in ("fire", "leaf", "bullet"); z = 12
    m.bone("waist", "body", (0, 18, 12), [c(0, 16.6, 19.4, 11.6, 21, 2.8, J), c(0, 17, 24.4, 14, 17.4, 5, b)] + ([c(0, 17, 23.4, 18.2, 21, 5.4, b)] if two else []), (4, 0, 0))
    # gaster: plates that shrink, each with a dark seam
    s = 1 + .9 * full; prof = [(9, 10, 4), (15, 15.4, 7), (16.4, 16.4, 7), (13, 13, 6), (8, 8, 4.4), (3.4, 3.4, 3)]
    if caste == "queen": prof = [(12, 12, 6)] + [(19, 19, 9)] * 4 + [(15, 15, 8), (9, 9, 6)]
    if full: prof = [(9, 10, 4)] + [(q * s, q * s, l * s) for q, l in ((11, 2.6), (15.6, 3), (18.4, 3.4), (18.4, 3.4), (15.6, 3), (11, 2.6))] + [(8, 8, 3)]
    g, z, cy_ = [], 20.6, 18.6 - (4 * full if caste != "jar" else 0)
    for i, (w, h, l) in enumerate(prof):
        f = shell(K["body"], cy_ - h / 2, cy_ + h / 2, i, .4, .9, z + l if i < len(prof) - 2 and caste != "queen" else None); jar = full and 0 < i < 7
        if jar: a = shell(K["sac"], cy_ - h / 2, cy_ + h / 2, i, .25); g += [c(0, cy_ - h / 2, cy_ + h / 2, z, z + l, w * .72, a), c(0, cy_ - h * .37, cy_ + h * .37, z, z + l, w, a), *([c(0, cy_ + h / 2 - .4, cy_ + h / 2 + .5, z + l * .1, z + l * .9, w * .4, f)] if i % 2 else [])]
        else: g += [c(0, cy_ - h / 2, cy_ + h / 2, z, z + l, w * .7, f), c(0, cy_ - h * .36, cy_ + h * .36, z, z + l, w, f)]
        if caste == "queen" and 0 < i < 5: g += [c(0, cy_ - h * .47, cy_ + h * .47, z + l, z + l + 3.4, w * .8, of(hexs("b87a50", "d29a6c", "e6ba90"), 0, .99, 2))]; z += 3.2
        z += l
    if kind in ("fire", "bullet"): g.append(c(0, cy_ - 1, cy_ + .8, z - .4, z + 4.4, 1.4, J))
    m.bone("gaster", "waist", (0, 18.4, 20.6), g, (5 if not full else 0, 0, 0))
    # head: heart-shaped, narrower at the mouth
    hb = shell(K["body"], 13, 30, 5); k_ = big; hw, hh, hl = 15 * k_, 11.6 * k_, 14 * (1 + (k_ - 1) * .8); y0 = 21 - hh / 2; h0 = -11.6 if caste != "queen" else -14
    H = [c(0, y0, y0 + hh, h0 - hl * .72, h0 - .5, hw, hb), c(0, y0 + 1, y0 + hh - 1.4, h0 - hl, h0 - hl * .7, hw * .74, hb), c(0, y0 + 1.4, y0 + hh * .6, h0 - hl - 1.4, h0 - hl, hw * .5, J)] + [c(k * hw * .27, y0 + 2, y0 + hh + 1.1, h0 - hl * .46, h0 + 2.6, hw * .4, hb) for k in (-1, 1)] + [c(0, y0 + hh * .2, y0 + hh * .94, h0 - hl * .1, h0 + .8, hw * .3, J)]
    H += both(hw / 2 - .3, hw / 2 + .8, y0 + hh * .42, y0 + hh * .42 + 3.6, h0 - hl * .62, h0 - hl * .62 + 3.4, of(K["eye"], 0, .6)) + both(hw / 2 + .7, hw / 2 + .95, y0 + hh * .42 + 2.2, y0 + hh * .42 + 3, h0 - hl * .56, h0 - hl * .56 + .9, solid(236, 226, 214))
    m.bone("head", "body", (0, 20.4, -10), H, (-9, 0, 0)); jl = {"soldier": 9.5, "minim": 4}.get(caste, 6.4)
    jw = lambda x, y, z: ramp(K["jaw"], .2 + .7 * noise(x, y, z))
    for k, n in SIDES:
        x = k * hw * .24; zz = h0 - hl - .6; m.bone("jaw" + n, "head", (x, y0 + 2.6, zz), [c(x + k * .6, y0 + 1.2, y0 + 4.4, zz - jl * .55, zz + .6, 3.2, jw), c(x - k * .6, y0 + 1.5, y0 + 4, zz - jl * .85, zz - jl * .5, 2.8, jw), c(x - k * 2.1, y0 + 1.7, y0 + 3.6, zz - jl, zz - jl * .74, 2.4, jw)] + [c(x - k * 1.8, y0 + 2.1, y0 + 3.2, zz - jl * t, zz - jl * t + .8, 1.4, of(K["joint"], .6, .99)) for t in (.3, .5)], (0, k * -14, 0))
        a = (k * hw * .2, y0 + hh * .72, h0 - hl * .92); e = (k * (hw * .5 + 5.6), y0 + hh + 6.4, h0 - hl * .8 - 2); t = (k * (hw * .5 + 8), y0 + hh - 1, h0 - hl - 15); m.bone("ant" + n, "head", a, []); seg(m, "sc" + n, "ant" + n, a, e, 1.5, 1.3, J); seg(m, "fu" + n, "ant" + n, e, t, 1.2, 1.7, J, 2)
    L = [((4, 15, -7), (13, 24, -15), (19.6, 5, -21), (22, .6, -26)), ((4, 15, 0), (15, 24.6, 1), (23.6, 5, 2), (27.6, .6, 1)), ((3.4, 15.4, 6), (14, 25, 17), (21, 5.4, 26), (24.6, .6, 31))]
    legs(m, "body", L, shell(K["body"], 4, 26, 3, .7), J, 2.7)
    if load is not None: m.bone("load", "head", (0, 24, h0 - hl), [c(0, 22, 50, h0 - hl - 6, h0 - hl + 13, 1.1, load), c(0, 26, 46, h0 - hl - 9, h0 - hl + 17, 1.1, load), c(0, 24, 49, h0 - hl + 3, h0 - hl + 4, 1.7, of(hexs("7fa04e", "98b866"), 0, .99))], (0, 0, 8))
    if caste == "winged": wings(m, "body", 26, 0, ((40, 11, 26), (27, 9, 38)))
    return m
WING = lambda x, y, z: put(ramp(hexs("b8c4c8", "ccd6d8", "e0e8e8", "f2f6f4"), .2 + .7 * noise(x, y, z, 2)), (np.mod(np.floor(z / 2) + np.floor(x / 5), 5) == 0), ramp(hexs("8a7a62", "9c8c72"), noise(x, y, z)))
def wings(m, par, y, z, spec):
    for i, (L, w, a) in enumerate(spec):
        for k, n in SIDES: m.bone(f"wing{i}{n}", par, (k * 2, y, z + i * 3), [cube(k * (2 + w * .1), y - .15 - i * .4, y + .35 - i * .4, z + i * 3, z + i * 3 + L, w, WING)], (4, k * a, 0))
PALE = hexs("a8906a", "c0a87e", "d6c096", "e6d4b0", "f2e6ca", "faf4e2", "fffcf2"); AMBER = hexs("5c3410", "7a4a1a", "9a6428", "b87e38", "d09a50", "e6bc78"); NASO = hexs("22120a", "382012", "50301c", "6a442a", "8a6040", "b48c64")
def termite(caste="worker", kind="tree"):
    """thick waist, straight beaded feelers, soft pale body. castes: worker, soldier, queen, king, winged"""
    m = M("termite"); m.show, m.female, m.young = kind, False, False; c = cube; dark = caste in ("king", "winged", "queen"); BR = hexs("24140c", "3a2214", "50321e", "684630", "866248", "ac8a6c"); body = shell(BR if dark else PALE, 6, 20, 1, .6); jo = of(BR if dark else PALE, .3, .8)
    gut = lambda x, y, z: put(body(x, y, z), (noise(x, y, z, 3) > .56) & (y > 9) & (z > 8), ramp(hexs("9a7c54", "b0946a"), noise(x, y, z)))
    m.bone("body", None, (0, 13, 0), [c(0, 9, 16.4, -8, -2.6, 9, body), c(0, 9, 16, -2.6, 2, 9.6, body), c(0, 9, 15.6, 2, 6.4, 9.6, body), c(0, 15.4, 16.9, -8.6, -3.4, 7.4, jo)])
    prof = [(11, 9.6, 5), (13, 11.6, 6), (13.6, 12, 6), (12.6, 11, 5.4), (10, 9, 4.4), (6, 5.6, 3)]
    if caste == "queen": prof = [(12, 11, 5)] + [(25, 23, 10), (33, 30, 12), (36, 33, 13), (36, 33, 13), (34, 31, 12), (28, 25, 11), (17, 15, 7)]
    z, g = 6, []
    for i, (w, h, l) in enumerate(prof):
        cy_ = 12.6 if caste != "queen" else max(h / 2 + .4, 12.6); f = gut if not dark else shell(BR, cy_ - h / 2, cy_ + h / 2, i, .5)
        if caste == "queen": fat = lambda x, y, z, h=h, c0=cy_: ramp(PALE, np.clip(.24 + .5 * (y - c0 + h / 2) / h + (noise(x, y, z, 3) - .5) * .3 + (noise(x, y, z) - .5) * .1, 0, .99)); q = [c(0, cy_ - h / 2, cy_ + h / 2, z, z + l, w * .7, fat), c(0, cy_ - h * .36, cy_ + h * .36, z, z + l, w, fat), c(0, cy_ + h / 2 - .4, cy_ + h / 2 + .9, z + l * .3, z + l * .74, w * .44, of(BR, .1, .7))]
        else: q = [c(0, cy_ - h / 2, cy_ + h / 2, z, z + l, w * .74, f), c(0, cy_ - h * .37, cy_ + h * .37, z, z + l - .4, w, f)]
        m.bone(f"ab{i}", "body" if i == 0 else f"ab{i - 1}", (0, cy_ if i else 12.6, z), q); z += l
    nose = caste == "soldier" and kind == "tree"; jawed = caste == "soldier" and kind != "tree"; R = NASO if nose else AMBER if not dark else BR; hd = shell(R, 7, 20, 4, .3)
    if nose: H = [c(0, 7, 18, -20, -8.4, 12.4, hd), c(0, 8.4, 19.2, -18, -10, 9, hd), c(0, 9, 16, -24, -20, 8, hd), c(0, 11, 15, -28, -24, 4.4, hd), c(0, 11.8, 14, -33, -28, 2.2, of(NASO, .5, .99))]
    elif jawed: H = [c(0, 7.6, 18.4, -25, -8.4, 13, hd), c(0, 9, 17, -27, -25, 10, hd)]
    else: H = [c(0, 7.4, 18, -18.4, -8.4, 12, hd), c(0, 9, 19, -17, -10, 8.4, hd), c(0, 7.6, 12.6, -20.6, -18.4, 7, of(R, .4, .9))]
    if dark: H += both(5.6, 6.7, 11.6, 15, -16, -13, solid(16, 12, 12)) + both(6.6, 6.85, 13.6, 14.4, -15.2, -14.4, solid(230, 220, 206))
    m.bone("head", "body", (0, 12.6, -8), H, (-4, 0, 0)); zf = -27 if jawed else -20
    for k, n in SIDES:
        if not nose: jl = 12 if jawed else 3.4; m.bone("jaw" + n, "head", (k * 3, 9.6, zf), [c(k * 3.4, 8.4, 11, zf - jl * .6, zf + .8, 2.6, of(NASO, .1, .7)), c(k * 2.4, 8.8, 10.6, zf - jl, zf - jl * .55, 1.9, of(NASO, 0, .5))], (0, 0, 0))
        a = (k * 4.4, 13.4, zf + 3 if not nose else -21); e = (k * 9.6, 15.4, a[2] - 8); t = (k * 12.6, 13, a[2] - 17); m.bone("ant" + n, "head", a, []); f = lambda x, y, z: put(ramp(PALE if not dark else BR, .4 + .5 * noise(x, y, z)), np.mod(np.floor(z), 2) == 0, ramp(PALE if not dark else BR, .1 + 0 * x)); seg(m, "sc" + n, "ant" + n, a, e, 1.6, 1.5, f); seg(m, "fu" + n, "ant" + n, e, t, 1.5, 1.2, f)
    legs(m, "body", [((3.6, 9.6, -5.4), (10, 13, -10), (14, 3.6, -14), (16, .5, -17)), ((3.8, 9.6, -.6), (11.4, 13, 0), (16, 3.6, .6), (18.4, .5, 0)), ((3.8, 9.6, 4), (11, 13.4, 10), (15.4, 3.8, 16), (17.4, .5, 20))], jo, jo, 2.1)
    if caste == "winged": wings(m, "body", 20, -3, ((44, 10, 9), (42, 10.4, 5)))
    if caste == "king": m.bone("stubs", "body", (0, 17, 0), both(1, 5, 16.6, 17.2, -4, 2, WING) + both(1, 4.6, 16.2, 16.8, 1, 6, WING))
    return m
SCARAB = hexs("0c1210", "141e1a", "1e2c26", "2a3c33", "3a5044", "4e6a58", "74947c", "b8d4bc"); BRONZE = hexs("140c08", "24160c", "382212", "4e301a", "684224", "845834", "a87a50", "dcb488"); RHINO = hexs("1c0a06", "30100a", "481a0e", "622614", "7e361e", "9a4a2c", "bc6e4a", "eab08c")
def beetle(kind="dung", male=True):
    """broad body, hard wing covers with grooves, spiny legs. dung: a shovel for a head; rhino: horns if male"""
    m = M("beetle"); m.show, m.female, m.young = kind, not male, False; c = cube; R = SCARAB if kind == "dung" else RHINO; s = shell(R, 6, 31, 2, .55, .8); J = of(R, .05, .5); W_ = 32 if kind == "dung" else 30
    grooved = lambda x, y, z: put(shell(R, 6, 33, 7, .55, .74)(x, y, z), np.mod(np.floor(np.abs(x)), 4) == 3, ramp(R, .12 + .2 * noise(x, y, z)))
    B = [c(0, 7, 12, -4, 24, W_ * .8, J)]
    for z0, l, w, hi in ((-3, 5, .92, 26), (2, 8, 1, 28.6), (10, 7, .96, 27), (17, 5, .8, 23), (22, 4, .56, 18)): B += [c(0, 10, hi - 5, z0, z0 + l, W_ * w, grooved), c(0, hi - 6, hi - 2, z0, z0 + l, W_ * w * .82, grooved), c(0, hi - 2.4, hi, z0, z0 + l, W_ * w * .52, grooved)]
    B += [c(0, 26, 28.9, 0, 18, .7, J)]; m.bone("body", None, (0, 14, 4), B)
    pr = [c(0, 8, 22, -15, -3.4, W_ * .9, s), c(0, 20, 25.6, -13, -3.4, W_ * .7, s), c(0, 10, 19, -18, -15, W_ * .68, s)] + ([c(0, 24.6, 27, -11, -4, W_ * .4, s)] if kind == "dung" else []); m.bone("chest", "body", (0, 14, -3), pr)
    if kind == "dung":
        H = [c(0, 8.4, 16, -25, -17, 17, s), c(0, 8, 13, -28, -25, 20, s)] + [c(x, 8.2, 11.6, -30.4, -27.6, 3, s) for x in (-7.6, -3.8, 0, 3.8, 7.6)] + both(7.6, 9, 12.4, 15, -21.6, -19, solid(14, 12, 12)); m.bone("head", "chest", (0, 13, -17), H, (-12, 0, 0))
    else:
        H = [c(0, 9, 17.4, -25, -17, 13, s), c(0, 9, 13, -28, -25, 8, s)] + both(6, 7.4, 12, 15.4, -22.4, -19.4, solid(14, 12, 12)); m.bone("head", "chest", (0, 13, -17), H, (-4, 0, 0))
        if male:
            hook(m, "horn", "head", (0, 16, -25), [(9, 4.4, 4), (9, 3.8, 3.4), (8, 3.4, 3.2)], 14, (26, 0, 0), J)
            for k, n in SIDES: m.bone("fork" + n, "horn2", (0, 16, -50), [c(k * 1.4, 14.6, 17.4, -57, -49, 2.6, J), c(k * 3.4, 14.8, 17.2, -60, -56, 2.4, J)], (10, -k * 26, 0))
            hook(m, "spike", "chest", (0, 24, -11), [(6, 3.6, 3.4), (6, 2.6, 2.4)], 10, (24, 0, 0), J)
    for k, n in SIDES: a = (k * 6, 13, -26); seg(m, "sc" + n, "head", a, (k * 12, 14, -29), 1.4, 1.4, of(BRONZE, .4, .9), 3)
    sp = [((9, 10, -11), (20, 13, -18), (22, 3.6, -27), (21, .6, -32)), ((11, 9, 3), (24, 12.6, 4), (29, 3.6, 8), (32, .6, 11)), ((10, 9, 15), (22, 12.6, 24), (26, 4, 33), (27, .6, 39))]; legs(m, "body", sp, J, J, 3.8)
    for i, pts in enumerate(sp):               # spines on the shins
        for k, n in SIDES:
            a, b = A(*pts[1]), A(*pts[2])
            for t in (.3, .55, .8): p = a + (b - a) * t; m.bone(f"sp{i}{n}{t}", f"leg{i}{n}", (k * p[0], p[1], p[2]), [c(k * (p[0] + 1.8), p[1] - .6, p[1] + .6, p[2] - .6, p[2] + .6, 3.4, J)])
    return m
def ball(R=8, col=None):
    f = col or of(hexs("3c2c1c", "4c3a26", "5c4830", "6c563a"), 0, .99, 2); o = []; n = max(3, round(R / 1.7)); h = 2 * R / n
    for j in range(n): y = -R + h * (j + .5); q = math.sqrt(max(0, R * R - y * y * .92)); o += [cube(0, y - h / 2, y + h / 2, -q, q, q * 1.42, f), cube(0, y - h / 2, y + h / 2, -q * .71, q * .71, 2 * q, f)]
    return o
def grub(i=0):
    m = M("grub"); m.show, m.female, m.young = "", False, False; f = shell(PALE, 0, 12, 1, .4); par = None; a = 0
    m.bone("head", None, (0, 6, 0), [cube(0, 2, 10, -8, -1, 8, shell(AMBER, 2, 10)), cube(0, 1.6, 4, -10, -8, 4, of(NASO))]); z = -1; par = "head"
    for j, w in enumerate((10, 12, 13, 13.6, 13.6, 14, 13, 10)): m.bone(f"s{j}", par, (0, 6, z), [cube(0, 6 - w * .46, 6 + w * .46, z, z + 4.6, w * .76, f), cube(0, 6 - w * .34, 6 + w * .34, z + .4, z + 4.2, w, f)], (-24 if j else 30, 0, 0)); par = f"s{j}"; z += 4.2
    return m
# moves ---------------------------------------------------------------------
def tripod(u, amp=20, up=2.6, P=None):
    """three feet down, three in the air; u in turns"""
    P = dict(P or {})
    for i in range(3):
        for k, n in SIDES: ph = u + (0 if (i + (k > 0)) % 2 else .5); P[f"leg{i}{n}"] = ((0, k * amp * math.sin(6.283 * ph), 0), (0, up * max(0, math.cos(6.283 * ph)), 0))
    return P
def feel(i, P=None, d=0): return {**(P or {}), "antR": r(8 * math.sin(i * .5 + d), 10 * math.sin(i * .37 + d)), "antL": r(8 * math.sin(i * .43 + 1 + d), 10 * math.sin(i * .31 + 2 + d))}
def set_(m, P=None): it = D.items(m, P or {}); lo = min((R @ (c[0] + c[1] * A(i, j, l)) + t)[1] for R, t, cs in it for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1)); return [(R, t - A(0, lo, 0), c) for R, t, c in it]
LEAF = lambda x, y, z: put(ramp(hexs("3f6a28", "4e7e32", "5f923e", "74a64e"), .1 + .8 * noise(x, y, z, 2)), np.abs(np.mod(y + z * .6, 5)) < .8, ramp(hexs("7fa04e", "98b866"), noise(x, y, z)))
# pictures ------------------------------------------------------------------
def old(kind, W, H, S, t=.35):
    """today's model, drawn by the pack's own code"""
    p = os.path.abspath(f"{OUT}/../scratch/pack/QoL_BP"); [sys.path.insert(0, q) for q in (p, p + "/design") if q not in sys.path]; sys.dont_write_bytecode = True; import ants as PA; a = PA.Ant(f"{p}/mobspecs/{kind}.mobspec.json"); return a.show(["idle" if "queen" in kind else "walk"], t, W, H, S, 46, 46)
def pic(it, W, H, yaw=128, pitch=14, k=None): return __import__("therizinosaurus_v3").scene(it, W, H, yaw, pitch, k=k, low=.86)
def ants():
    N = named; g = [N(old("worker_ant", 560, 380, 11), "worker, today"), N(pic(set_(ant("fire"), tripod(.12)), 560, 380, 226), "worker, new"), N(old("soldier_ant", 560, 380, 5.6), "soldier, today"), N(pic(set_(ant("fire", "soldier"), tripod(.12)), 560, 380, 226), "soldier, new"), N(old("ant_queen", 560, 380, 4.6), "queen, today"), N(pic(set_(ant("fire", "queen")), 560, 380, 226), "queen, new")]; sheet(g, 2, f"{OUT}/ants_before.png")
    lf = at(set_(ant("leaf", load=LEAF), tripod(.1)), 0, 0, 0); mi = at(set_(ant("leaf", "minim")), 0, -24, 0, 47, .24)
    o = [N(pic(at(set_(ant("fire"), tripod(.1)), 0, 0, 0) + at(set_(ant("fire", "soldier")), 62, 26, 14, 0, 1.25), 700, 420), "fire ants: cleaners"), N(pic(lf + mi + at(set_(ant("leaf", load=LEAF), tripod(.6)), 20, 84, 0), 700, 420, 112), "leafcutters: gardeners, and a passenger"),
         N(pic(at(set_(ant("honey"), tripod(.1)), 40, 44, 0) + at(set_(ant("honey", "jar", full=1)), -24, 0, -14), 700, 420, 112), "honey ants: one works, one is the jar"), N(pic(set_(ant("bullet"), tripod(.1)), 700, 420), "bullet ant: lives here")]; sheet(o, 2, f"{OUT}/ants_kinds.png"); print(ant("fire").stats(), "|", ant("honey", "jar", full=1).stats())
def spire(x=0, z=0, k=1, y=0):
    """compass termites: a thin wall of clay that points north and south"""
    f = lambda x, y, z: ramp(hexs("7a4a30", "8e5a3a", "a26c48", "b67e58", "c8946c"), np.clip(.2 + .5 * noise(x, y, z, 4) + .25 * (noise(x, y, z) - .3) + .2 * (np.mod(np.floor(z / 5 + noise(x, y, z, 9) * 3), 2) == 0), 0, .99)); o = []
    for j, (h, a, b, w) in enumerate(((10, -34, 34, 17), (22, -31, 31, 14), (34, -27, 28, 12), (46, -23, 22, 9.6), (56, -18, 17, 7.6), (64, -9, 13, 5.6), (70, -5, 5, 3.6))): o.append(cube(0, 0, h, a, b, w, f))
    for a, h in ((-26, 40), (-14, 60), (5, 68), (16, 52), (24, 38)): o.append(cube(0, 0, h, a - 2.4, a + 2.4, 5, f))
    return at([(I, A(*Z), o)], x, z, 0, y, k)
def treenest(x, y, z, k=1):
    f = lambda x, y, z: put(ramp(hexs("2c1c12", "3c281a", "4e3624", "624630", "7a5a40"), .1 + .8 * noise(x, y, z, 2)), noise(x, y, z, 3) > .8, ramp(hexs("1c120c"), 0 * x)); return [(I * k, A(x, y, z), ball(15, f) + [cube(4, 8, 13, -9, 9, 14, f), cube(-5, -15, -8, -8, 6, 15, f)])]
def termites():
    N = named; w = termite(); o = [N(pic(at(set_(w, tripod(.1)), 34, 26, 0) + at(set_(termite("soldier")), -26, 0, 0), 700, 420, 112), "tree termites: worker, and a soldier with a glue gun"), N(pic(at(set_(termite("soldier", "compass"), tripod(.1)), 0, 0, 0), 700, 420), "compass termites: soldier"), N(pic(at(set_(termite("queen")), 0, 0, 20) + at(set_(termite("king")), -44, -24, -30) + at(set_(w, tripod(.3)), -46, 34, -60, 0, .72) + at(set_(w), -48, 76, -100, 0, .72), 700, 420, 116), "the queen, and the king, who is just there"), N(pic(at(set_(termite("winged")), 0, 0, 0), 700, 420, 128, 22), "one evening a year: wings")]; sheet(o, 2, f"{OUT}/termites.png"); print(w.stats(), "|", termite("queen").stats())
def beetles():
    N = named; d = beetle(); a = {**tripod(.1), "body": ((-24, 0, 0), (0, 4, 0))}
    cu = [(rot(0, 24, 0), A(-54, 0, 26), [cube(0, 0, 30, -15, 15, 30, of(hexs("3c2c1c", "4c3a26", "5c4830"), 0, .99, 3))])]; bl = [(rot(30, 20, 10), A(58, 24, 40), ball(24))]
    o = [N(pic(set_(d, tripod(.1)), 700, 420), "dung beetle"), N(pic(at(set_(d), 0, 0, 40) + cu, 700, 420, 150), "it is given a cube. It wanted a ball"), N(pic(at(set_(beetle("rhino"), tripod(.1)), -10, 0, 0) + at(set_(beetle("rhino", False)), 58, 52, 20), 700, 420, 112), "rhinoceros beetle, male and female"), N(pic([(rot(0, 0, 82) @ r_, rot(0, 0, 82) @ t + A(0, 7, 0), c) for r_, t, c in set_(grub())], 700, 420, 150, 34), "its grub: everybody's favourite")]; sheet(o, 2, f"{OUT}/beetles.png"); print(d.stats(), "|", beetle("rhino").stats())
if __name__ == "__main__":
    for a in sys.argv[1:] or ["ants", "termites", "beetles"]: globals()[a]()
