"""Diprotodon: the look he accepted (big nose, long lip, four plates) at 2 units per px, with its skull inside. Preview only."""
import math, sys
from kit import *
OCH = hexs("1e1d26", "2f2c36", "463d3f", "66513f", "8a6c48", "a98658", "c4a06c", "d6b684"); GREY = hexs("5a5859", "757273", "8d8a88", "a5a19c"); DUST = hexs("7a6650", "927c62", "a99275")
BARE = hexs("1d191c", "2b2529", "3a3236", "4b4145"); LIP = hexs("5e4844", "7c625b", "98796f", "b29186"); PLATE = hexs("5c4c40", "7a6655", "96806b", "b09a83", "c6b299"); SEAM = hexs("2f2722", "42362f")
def two(x, y, z, top, ax=2):
    h = hair(x, y, z, ax, 5); b = noise(x, y, z, 5) * .5 + noise(x, y, z, 2) * .3 + h * .3 - .55; return top + b * .34, h
def coat(x, y, z):
    t, h = two(x, y, z, .16 + (y - 24) / 44 + .06 * np.sin(z * .2)); c = ramp(OCH, np.clip(t, .06, .97)); c = put(c, (np.abs(x) < 3) & (y > 50), ramp(OCH, .36 + h * .2)); return put(c, y < 21 + h * 4, ramp(GREY, .1 + h * .8))
def limb(x, y, z): t, h = two(x, y, z, .1 + (y - 18) / 36, 1); return put(ramp(OCH, np.clip(t, .04, .9)), y < 6 + h * 6, ramp(DUST, h))
def face(x, y, z):
    t, h = two(x, y, z, .42 + (y - 36) / 40 + (z + 62) / 44); c = ramp(OCH, np.clip(t, .05, .95)); return put(c, (np.abs(x) > 7.6) & (((y - 45) / 3.4) ** 2 + ((z + 60) / 4) ** 2 < 1), ramp(OCH, .85 + h * .14))
def nose(x, y, z): h = noise(x, y, z); return ramp(BARE, .25 + h * .4 + (y - 40) / 26)
def lip(x, y, z): return ramp(LIP, .3 + (24 - y) / 60 + noise(x, y, z) * .14 + (hair(x, y, z, 0, 5) - .5) * .14 + np.where(np.mod(np.floor(y + .2 * np.abs(x)), 3) == 0, -.3, .16))
def plate(x, y, z): n = noise(x, y, z, 3); return put(ramp(PLATE, .42 + .28 * n + .16 * noise(x, y, z)), (noise(np.floor(x), np.floor(y / 5), z * 0) > .93) | (np.mod(np.floor(y + 2.2 * np.sin(x * .7)), 9) == 0) & (noise(x, y, z) > .3), ramp(SEAM, .3 + noise(x, y, z) * .7))
def beast():
    m = M("diprotodon"); px = [(-17, -13, 15, 12, 25), (-13, -8, 17.6, 10.5, 27), (-8, -2, 19.4, 9, 28.2), (-2, 4, 20.6, 8.2, 28.7), (4, 9, 21.4, 8.4, 28.2), (9, 13, 21, 9.6, 26.6), (13, 15.4, 19.4, 10.8, 25), (15.4, 16.6, 17.4, 11.4, 24.2)]
    zc = [(a + b) for a, b, *_ in px]; B = []; ed = list(np.linspace(-34, 33.2, 15))
    for a, b in zip(ed, ed[1:]): q = (a + b) / 2; w, lo, hi = [2 * float(np.interp(q, zc, [p[i] for p in px])) for i in (2, 3, 4)]; B += slab(a, b, w, lo, hi, coat, 1.7)
    m.bone("body", None, (0, 36, 0), B); pl = []
    for k in (-1, 1):
        for y0, y1, d in ((35.6, 46.4, 35.4), (24, 34.6, 36.8)): pl += [cube(k * 8.4, y0, y1, 31.2, d, 15.4, plate), cube(k * 8.2, y0 + 1.4, y1 - 1.4, 31.2, d + 1.2, 12, plate), cube(k * 8, y0 + 3, y1 - 3, 31.2, d + 2, 7.6, plate), cube(k * 13.4, y0 + 2, y1 - 4, 31.2, d + .7, 3, of(SEAM, 0, .99))]
    m.bone("rump", "body", (0, 36, 28), pl); m.bone("tail", "rump", (0, 44, 36), [cube(0, 31, 45, 36.6, 39.6, 3.4, of(OCH, .3, .6))]); m.bone("tail2", "tail", (0, 31, 38), [cube(0, 21.6, 31.4, 37, 39.2, 2.6, of(OCH, .1, .4)), cube(0, 18.6, 22, 36.6, 39.6, 3.4, of(OCH, 0, .25))])
    m.bone("neck", "body", (0, 40, -28), slab(-46, -28, 27, 25, 51.6, coat, 1.4))
    H = [cube(0, 33, 49, -59, -43, 21, face), cube(0, 49, 51.4, -58, -43, 16, face), cube(0, 51.4, 52.8, -56, -43, 10, face), cube(0, 33.4, 42, -57, -45, 23.6, face), cube(0, 34, 47, -71, -59, 16.4, face), cube(0, 47, 49, -70, -59, 12, face), cube(0, 33, 34, -70, -50, 10, of(MOUTH))] + both(7.4, 11, 46, 48.6, -62.4, -55, face)
    for k in (-1, 1): H += [bar(*mir(k, 8.4, 10.6), 43.2, 46.2, -60.8, -56.8, of(BARE, .1, .6)), bar(*mir(k, 8.8, 10.9), 43.7, 45.7, -60.4, -57.6, solid(18, 13, 12)), bar(*mir(k, 10.2, 11), 44.8, 45.5, -60.2, -59.4, solid(255, 252, 240))]
    T = both(.5, 2.9, 29.4, 34, -71, -67.6, ivory(26, 35)) + both(.6, 2.6, 27, 29.4, -70.6, -68, ivory(25, 31)) + both(3.2, 4.8, 31, 34, -70, -67.4, ivory(28, 35)) + sum([both(4.6, 7.4, 31, 33.6, z, z + 3.2, ivory(29, 35)) + both(5.2, 7.4, 30.4, 31, z + .4, z + 1.2, ivory(29, 34)) + both(5.2, 7.4, 30.4, 31, z + 2, z + 2.8, ivory(29, 34)) for z in (-62, -58.4, -54.8, -51.2)], [])
    SK = [cube(0, 34, 48.6, -58.6, -44, 17.6, bonec), cube(0, 48.6, 51, -57, -44.4, 12.4, bonec), cube(0, 51, 52.4, -55, -45, 7, bonec), cube(0, 33.8, 42, -70.6, -58.6, 14, bonec), cube(0, 42, 46.4, -65, -58.6, 11.6, bonec), cube(0, 46.4, 48.4, -68, -58.6, 9, bonec), cube(0, 45, 47, -70, -67.6, 6, bonec), cube(0, 38.6, 46.2, -65.4, -64.8, 9.6, HOLE), cube(0, 41.8, 42.2, -69.6, -65, 9, HOLE), cube(0, 41.6, 46.4, -69, -64.6, 1.6, bonec)] + both(7.4, 11, 35, 39.4, -58, -55.6, bonec) + both(9.4, 11.4, 34.6, 39, -55.6, -46.6, bonec) + both(8, 11, 35, 39, -47.4, -45.6, bonec) + both(8, 8.9, 42.4, 46.4, -60, -56, HOLE) + both(7.6, 9.4, 46.4, 48, -60.4, -55.4, bonec)
    m.bone("head", "neck", (0, 40, -44), H, skull=SK, teeth=T)
    for k, n in SIDES: m.bone("ear" + n, "head", (k * 8.8, 50, -47), [bar(*mir(k, 6.6, 12.6), 48.8, 55, -48.4, -45.6, face), bar(*mir(k, 7.8, 11.8), 55, 58, -48.2, -45.8, of(OCH, .05, .3)), bar(*mir(k, 8.8, 10.8), 58, 60, -48, -46, of(OCH, 0, .2)), bar(*mir(k, 7.6, 11.4), 50, 56, -48.9, -48.3, of(LIP, 0, .8))])
    J = [cube(0, 27, 32.6, -67, -47, 14, face), cube(0, 25.4, 27.4, -63, -49, 10.6, face), cube(0, 26, 36, -56, -45, 20.6, face), cube(0, 32.4, 33, -66, -48, 8, of(MOUTH))]
    m.bone("jaw", "head", (0, 36, -48), J, skull=both(1, 6.4, 26.4, 32, -66.4, -50, bonec) + [cube(0, 26, 30.4, -67, -58, 8, bonec)] + both(6, 9.8, 26.6, 35.8, -55.6, -45.6, bonec), teeth=both(.3, 2.8, 28.6, 31.4, -73, -65, ivory(25, 33)) + sum([both(3.4, 6, 32, 33.8, z, z + 3.2, ivory(29, 35)) for z in (-61, -57.4, -53.8)], []))
    m.bone("nose", "head", (0, 42, -69), [cube(0, 37, 48.6, -78, -69, 17.4, nose), cube(0, 48.6, 50.4, -76.6, -68, 13, nose), cube(0, 50.4, 51.4, -74.6, -68, 8, nose), cube(0, 38.6, 47.4, -79.6, -78, 14, nose), cube(0, 40, 47, -80.2, -79.6, 2, nose)] + both(2, 5.6, 40.6, 45, -79.9, -79.4, solid(10, 7, 8)) + both(5.6, 6.6, 40, 46, -80.3, -79.4, nose) + both(2, 6, 45, 46.2, -80.3, -79.4, nose) + both(8.4, 9.4, 39.6, 45, -76, -71, nose))
    m.bone("lip1", "nose", (0, 38, -73.4), [cube(0, 28.4, 38, -78.6, -69.4, 15.4, lip), cube(0, 29, 37, -79.2, -70, 11, lip)]); m.bone("lip2", "lip1", (0, 28.6, -73.8), [cube(0, 24.2, 29, -78.2, -70, 13.6, lip), cube(0, 25, 28.6, -78.8, -70.4, 9.6, lip)])
    for k, n in SIDES: m.bone("tip" + n, "lip2", (k * 3.2, 24.8, -73.8), [bar(*mir(k, .4, 6.4), 20, 25.4, -77.8, -70.4, lip), bar(*mir(k, .9, 5.8), 17.6, 20, -77.2, -71, lip)])
    for k, n in SIDES:
        for e, z, top, th in (("F", -22, 34, 14.8), ("H", 20, 36, 18.8)):
            x = k * 11.6; c = cube; m.bone(e + n, "body", (x, top, z), [c(x, 18, top + 6, z - th / 2, z + th / 2, 14.4, limb), c(x + k * 1.4, 21, top + 2, z - th / 2 + 2, z + th / 2 - 2, 14.4, limb), c(x, 20, top, z - th / 2 - 1.2, z + th / 2 + 1.2, 11, limb)])
            m.bone(e + n + "2", e + n, (x, 19, z), [c(x, 3, 20, z - 6.4, z + 6.4, 12, limb), c(x, 8, 18, z - 7.2, z + 7.2, 9.4, limb), c(x + k * .8, 9, 17, z - 5, z + 5, 12.4, limb)])
            fo = [c(x, 1.4, 5.4, z - 8, z + 7, 12.4, of(BARE, .2, .9)), *pads(x, k, .2, [(-5.6, 5.6, z - 4.6, z + 2.6), (-4.6, 4.6, z - 6.6, z - 4.6), (-3.2, 3.2, z - 7.8, z - 6.6), (-4.8, 4.8, z + 2.6, z + 4.6), (-3.2, 3.2, z + 4.6, z + 6)] + ([(-1.8, 3.8, z + 7, z + 9.4), (-.8, 2.8, z + 9.4, z + 10.4)] if e == "F" else []), 1.2)] + ([c(x + k * 1, 1.4, 5, z + 6.4, z + 10.4, 7, of(BARE, .3, .9))] if e == "F" else [])
            m.bone(e + n + "3", e + n + "2", (x, 4, z), fo + toes(x, k, [(d, 1.6, 2.2, 3) for d in (-4.6, -1.6, 1.6, 4.6)], z - 7.6, BARE, y=.75, h=3), (0, k * 6, 0))
    return m
def sway(P, u, k=1):
    s = lambda f, p=0: math.sin(2 * math.pi * (f * u + p)); P["nose"] = r(2.5 * s(2), 3 * s(1, .1)); P["lip1"] = r(-4 - 7 * k * s(2, -.08), 0, 5 * k * s(1, -.05)); P["lip2"] = r(-3 - 10 * k * s(2, -.2), 0, 7 * k * s(1, -.16))
    for n, g in (("R", 1), ("L", -1)): P["tip" + n] = r(-3 - 14 * k * s(2, -.3 + .06 * g), 0, g * 4 + 8 * k * s(1, -.26)); P["ear" + n] = r(6 * s(1, .2 * g), 0, g * (20 + 5 * max(0, s(3, .1))))
    return P
WALK = sway({"neck": r(-4), "head": r(3), "FL": r(12), "FR": r(-11), "HL": r(-10), "HR": r(9), "FL3": r(-10), "FR3": r(9), "HL3": r(8), "HR3": r(-8), "FL2": r(-2), "HL2": r(2)}, .1)
ACT = {**WALK, "neck": r(8), "head": r(12), "nose": r(16), "lip1": r(40), "lip2": r(34), "tipL": r(30, 0, -10), "tipR": r(30, 0, 10), "jaw": r(-16)}
SKULLPOSE = {"jaw": r(-14), "nose": r(8), "lip1": r(10), "lip2": r(6), "earL": r(0, 0, -20), "earR": r(0, 0, 20)}
