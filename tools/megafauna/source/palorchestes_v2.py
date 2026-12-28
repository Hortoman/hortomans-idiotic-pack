"""Palorchestes: pale spike of a face, tongue that grabs, knife claws on push-up arms. 2 units per px. Preview only."""
import math, sys
from kit import *
UMBER = hexs("1c1614", "2c221d", "3f3129", "544236", "6a5645", "7f6a55"); BUFF = hexs("7a5836", "936c43", "aa8152", "bf9663", "cfa976"); ROAN = hexs("3a1d12", "5c2f1a", "7d4322", "a05c2e", "bd7a40"); EARTH = hexs("4c3826", "604832", "755a40")
TON = hexs("6e2a44", "8c3a56", "a94f6a", "c46a80"); base = fur(UMBER, 18, 50, amp=.26, n=6)
def coat(x, y, z):
    h = hair(x, y, z, 1, 6); g = hair(x, y, z, 2, 6); c = base(x, y, z); c = put(c, (np.abs(x) < 3 + g * 2) & (y > 36), ramp(UMBER, .02 + g * .3)); return put(c, y < 22 + h * 5, ramp(ROAN, .12 + h * .5))
def arm(x, y, z): h = hair(x, y, z, 1, 6); c = put(ramp(ROAN, .1 + (y + 4) / 70 + h * .3), y < -1.5 + h * 4, ramp(EARTH, h)); return put(c, y > 14 + h * 9, ramp(UMBER, .3 + (y - 14) / 50 + (h - .5) * .3))
def hind(x, y, z): h = hair(x, y, z, 1, 5); return put(base(x, y + 6, z), y < 7 + h * 4, ramp(EARTH, h))
def face(x, y, z):
    h = hair(x, y, z, 2, 4); a = np.abs(x); t = (z + 50 + h * 3.4 - (y - 28) * .35); c = ramp(UMBER, .3 + (y - 22) / 26 + (h - .5) * .3); c = put(c, t < 0, ramp(BUFF, .3 + (y - 20) / 20 + (h - .5) * .2)); return put(c, (np.abs(y - 29.4 - (z + 56) * .12) < 1.3) & (z > -60) & (z < -44) & (a > 3), ramp(UMBER, .04 + h * .25))
def nose(x, y, z):
    h = noise(x, y, z)
    return put(face(x, y, z), (z < -75.5) & (y < 29.5 - .32 * np.abs(x)), ramp(hexs("372728", "50383a", "674b48", "855f54"), .24 + h * .38 + (y - 26) * .1))
def lipc(x, y, z): h = noise(x, y, z); return put(ramp(hexs("7a5a50", "946e62", "ac8576", "c29c8a"), .2 + h * .6 + (np.floor(y) % 2) * .15), y < 20.1, ramp(SKIN, .4 + h * .6))
knife = lambda x, y, z: ramp(IVORY, .1 + .55 * noise(x, y, z) + .2 * (np.mod(y, 2) > 1))
def tail(x, y, z): h = hair(x, y, z); return put(coat(x, y + 8, z), (y > 36) & (np.abs(x) < 3), ramp(UMBER, h * .3))
def beast():
    m = M("palorchestes"); m.bone("body", None, (0, 34, 4), sum([slab(z0, z1, w, lo, hi, coat, 1.2) for z0, z1, w, lo, hi in ((-36, -28, 21, 19, 38), (-28, -18, 26, 17, 40.5), (-18, -8, 29, 15.5, 42), (-8, 2, 31, 15, 44), (2, 12, 31.5, 16, 46.5), (12, 21, 29.5, 18.5, 48), (21, 28, 25, 23, 46.5), (28, 33, 18, 27, 43.5))], []))
    fr = np.random.default_rng(5); m.b["body"][2].extend(sum([both(a, a + 1.6, 12.5 + l, 19, z, z + 2.4, coat) for z, a, l in zip(range(-26, 18, 4), fr.uniform(6, 9, 11), fr.uniform(0, 3, 11))], [])); m.b["body"][2].extend(cube(0, 40 + (z + 30) * .13, 43.4 + (z + 30) * .13, z, z + 3, 3.4, of(UMBER, 0, .35)) for z in range(-32, 20, 6))
    m.bone("neck", "body", (0, 30, -34), slab(-46, -34, 17, 18, 36, coat, .9))
    H = [cube(0, 23, 33.6, -56, -44, 13.4, face), cube(0, 33.6, 35.6, -55, -44, 10, face), cube(0, 24, 31, -53.6, -46, 15.6, face), cube(0, 23, 31.6, -65, -56, 11, face), cube(0, 31.6, 33, -62, -56, 8, face), cube(0, 23, 29.6, -73, -65, 8.8, face), cube(0, 29.6, 30.8, -71, -65, 6.4, face), cube(0, 22.2, 23, -72, -48, 6.8, of(MOUTH)), cube(0, 18.4, 24, -50, -48.6, 7.6, of(MOUTH, 0, .4))]
    H += both(5.6, 6.9, 28.6, 30.6, -58.4, -56, of(SKIN, 0, .3)) + both(6, 7.1, 28.9, 30.3, -58, -56.6, solid(16, 11, 10)) + both(6.6, 7.2, 29.7, 30.2, -58.1, -57.6, solid(255, 252, 240)) + both(4.8, 7, 30.6, 31.8, -58.8, -54.6, face)
    T = both(.2, 1.7, 20.4, 23.4, -72.4, -70.6, ivory(18, 24)) + both(1.9, 3.2, 21, 23.4, -72, -70, ivory(18, 24)) + both(3.3, 4.2, 21.8, 23.4, -71, -69.4, ivory(18, 24)) + sum([both(2.4, 4.6, 20.8, 23.2, z, z + 2.8, ivory(19, 25)) + both(3, 4.6, 20.2, 20.8, z + .5, z + 1.2, ivory(19, 24)) + both(3, 4.6, 20.2, 20.8, z + 1.8, z + 2.4, ivory(19, 24)) for z in (-62.6, -59.4, -56.2, -53)], [])
    SK = [cube(0, 24, 33, -55.4, -44.6, 10, bonec), cube(0, 33, 35, -54, -45, 6.6, bonec), cube(0, 23, 28.6, -64.6, -55.4, 9, bonec), cube(0, 28.6, 31.8, -60.4, -55.4, 7, bonec), cube(0, 23, 27, -72.4, -64.6, 7.6, bonec), cube(0, 27, 28.8, -71, -64.6, 5.4, bonec), cube(0, 27.4, 31.6, -61, -60.2, 6.4, HOLE), cube(0, 28.55, 29, -65, -60.4, 5.2, HOLE)] + both(4.2, 7.6, 24.8, 28, -57.2, -54.6, bonec) + both(6.2, 7.5, 24.6, 27.4, -54.6, -47, bonec) + both(4.9, 7, 25, 27.6, -47.6, -46.2, bonec) + both(4.6, 5.5, 28, 31.6, -58.6, -55, HOLE) + both(4.7, 6, 31.6, 32.8, -59, -54.6, bonec)
    SK += both(3.2, 4.3, 28.6, 30.6, -63, -59.8, bonec) + both(2.8, 4, 28.6, 29.6, -65.2, -63, bonec) + [cube(0, 31.6, 32.6, -61.4, -58, 6, bonec)]
    m.bone("head", "neck", (0, 28, -44), H, (4, 0, 0), skull=SK, teeth=T)
    m.bone("lip", "head", (0, 27, -72.4), [cube(0, 22, 28.8, -77, -72.6, 8, nose), cube(0, 28.8, 29.8, -76, -72.6, 5.6, nose)] + both(1.4, 2.6, 26.6, 27.8, -77.3, -76.6, solid(24, 14, 14)))
    for k, n in SIDES: m.bone("tip" + n, "lip", (k * 2, 23.4, -75), [bar(*mir(k, .3, 4.1), 19.6, 23.6, -78, -73, lipc), bar(*mir(k, .6, 3.8), 18.2, 19.6, -77.4, -73.8, lipc)], (-6, 0, k * 5))
    for k, n in SIDES: m.bone("ear" + n, "head", (k * 5.4, 34, -46), [bar(*mir(k, 3.6, 7.6), 33.6, 41, -47, -45.4, face), bar(*mir(k, 4.4, 6.8), 41, 44, -47, -45.4, of(UMBER, 0, .4)), bar(*mir(k, 4.4, 6.8), 34.4, 41, -47.4, -47, of(hexs("8a6458", "a27a6a"), 0, .99))], (14, k * -18, k * -26))
    J = [cube(0, 18.4, 22, -66, -48, 7.6, face), cube(0, 18.6, 21.4, -73.4, -66, 5.4, face), cube(0, 17, 26, -54.6, -45, 13.8, face), cube(0, 21.8, 22.3, -70, -50, 4.4, of(MOUTH))]
    m.bone("jaw", "head", (0, 26, -47), J, skull=both(.9, 3.5, 18.9, 21.6, -66, -52, bonec) + [cube(0, 19, 21, -72.8, -65, 4.6, bonec)] + both(4, 6.4, 17.6, 25.6, -54, -46, bonec) + both(4.2, 5.4, 24, 26, -48.6, -45.4, bonec), teeth=both(.3, 1.9, 20.6, 21.8, -75.4, -71, ivory(18, 23)) + sum([both(1.5, 3.3, 21.4, 22.8 - .1, z, z + 2.8, ivory(19, 24)) for z in (-62, -58.8, -55.6)], []))
    par, z = "jaw", -62
    for i, w in enumerate((3.6, 3.4, 3.2, 2.9, 2.5, 2.1)): m.bone(f"tongue{i}", par, (0, 22.6, z), [cube(0, 22.2, 23.4, z - 5.6, z + .5, w, lambda x, y, zz: ramp(TON, .35 + .45 * noise(x, y, zz) + .3 * (np.abs(x) < .5)))] + ([both(.2, .9, 22.3, 23.2, z - 7, z - 5.6, of(TON, .6, 1))][0] if i == 5 else [])); par = f"tongue{i}"; z -= 5.4
    y, z, par = 35, 31, "body"
    for i, (w, l, a) in enumerate(((15, 10, 20), (12.6, 10, 2), (9.6, 9, -4), (6.6, 8, -8), (4, 6, -8))): m.bone(f"tail{i}", par, (0, y, z), [cube(0, y - w / 2, y + w / 2, z - 1, z + l, w * .8, tail), cube(0, y - w * .38, y + w * .38, z - 1, z + l, w, tail)], (a, 0, 0)); par = f"tail{i}"; z += l
    for k, n in SIDES:
        x = k * 12; m.bone("F" + n, "body", (x, 30, -27), [cube(x, 13, 33, -34, -20, 11, arm), cube(x, 15, 30, -35, -19, 9, arm), cube(x + k, 10, 16, -33, -21, 10, arm)], (0, 0, k * 46))
        m.bone("F" + n + "2", "F" + n, (x, 13, -27), [cube(x, -4, 14, -33, -21, 11.6, arm), cube(x, -6.6, 8, -32, -22, 10, arm)] + [bar(*mir(k, abs(x) + 5, abs(x) + 7), -4 + j, 12 - j, zz, zz + 2.6, arm) for j, zz in enumerate((-31, -28, -25))] + [cube(x + d, -5 + abs(d) * .5, 10, -21, -18.6, 2.4, arm) for d in (-3, 0, 3)], (0, 0, k * -58))
        w = -8; m.bone("F" + n + "3", "F" + n + "2", (x, w + 2, -27), [cube(x, w, w + 4, -35, -21, 12, of(EARTH)), cube(x, w + 4, w + 5.4, -33, -22, 9.6, of(EARTH)), *pads(x, k, w - .8, [(-5, 5, -33, -28.6), (-4.2, 4.6, -28.6, -25), (-2.6, 3.6, -25, -22.4), (-5.6, -4.2, -35.6, -33.6), (-3.2, -1.8, -36.2, -33.8), (-.7, .7, -36.4, -33.8), (1.8, 3.2, -36.2, -33.8), (4.2, 5.6, -35.6, -33.6)])], (0, 0, k * 12))
        for i, (d, l) in enumerate(((-4.9, .72), (-2.5, 1), (0, 1.12), (2.5, 1.02), (4.9, .86))): hook(m, f"C{n}{i}", "F" + n + "3", (x + k * d, w + 2.2, -34.6), [(2.6 * l, 5, 2.3), (3.4 * l, 5, 1.7), (2.8 * l, 3.6, 1.4), (1.9 * l, 1.8, 1)], -13, (12, -k * d * 3, 0), knife)
        x = k * 8.4; m.bone("H" + n, "body", (x, 36, 20), [cube(x + k, 17, 41, 11, 28, 12, hind), cube(x + k * 1.2, 20, 38, 9.6, 29.4, 10.4, hind)], (14, 0, 0)); m.bone("H" + n + "2", "H" + n, (x, 18.6, 20), [cube(x, 5, 20, 14.6, 25.6, 9.6, hind), cube(x, 2, 7, 15.4, 24.6, 9, hind)], (-24, 0, 0))
        m.bone("H" + n + "3", "H" + n + "2", (x, 4, 20), [cube(x, 1, 5, 8, 25, 9.6, of(EARTH)), *pads(x, k, .1, [(-3, 3, 19.6, 24.4), (-2, 2, 24.4, 25), (-1.4, 3.8, 14, 19.6), (-3.8, 4.4, 9.4, 14), (-4, -1.4, 7.2, 9), (-.6, 1.8, 5.8, 8.6), (2.2, 4.6, 6.2, 9)])] + toes(x, k, [(-3.4, 1.4, 1.2, 1.6), (-2, 1.6, 1.2, 1.6), (.6, 2.6, 2.6, 5), (3.4, 2.2, 2.6, 4.4)], 8.4, EARTH, knife, h=4), (10, 0, 0))
    return m
def TL(*a, out=1.0):
    """the tongue slides along the floor of the mouth; a piece only bends once it is past the chin, so it never cuts the jaw"""
    P = {}; z = -62; sh = 4 - 7.4 * out; step = 4.6 * (1 - out)
    for i, v in enumerate(a):
        d = sh if i == 0 else step; z += d + (-5.4 if i else 0); g = ease(0, 1, (-71.4 - z) / 4); v = v if isinstance(v, tuple) else (v,); P[f"tongue{i}"] = (tuple(q * g for q in (*v, 0, 0)[:3]), (0, 0, d))
    return P
WALK = {"neck": r(-8), "head": r(-6), "FL": r(0, -8), "FR": r(0, 14), "HL": r(-12), "HR": r(12), "HL3": r(12), "HR3": r(-12), **TL(0, 0, 0, 0, 0, 0, out=0), "jaw": r(-3)}
ACT = {**WALK, "neck": r(6), "head": r(14), "jaw": r(-22), "lip": r(26), "tipL": r(10, 0, 22), "tipR": r(10, 0, -22), **TL(0, 0, (-24, 26), (-34, 30), (-50, 22), (-56, 10)), "FL": r(64, -20, 6), "FL2": r(0, 0, 30), "FL3": r(-20, 0, -34), "earL": r(0, 0, -16)}
SKULLPOSE = {"jaw": r(-20), "lip": r(20), **TL(0, 0, -16, -22, -30, -40)}
