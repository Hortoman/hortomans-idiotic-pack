"""Whollydooleya: its own animal, not a devil. Crest, red ears, blade teeth, war wounds. Modelled at 3 units per px. Preview only."""
import math, sys
from kit import *
RUST = hexs("2a1310", "431d15", "5e2a1c", "7a3a24", "954b2e", "ae613c"); COAL = hexs("120d0e", "1d1516", "2a1f1f", "3a2b29"); CREAM = hexs("9a8064", "c2a883", "dcc7a2", "efe0c2")
EAR = hexs("7c2822", "a33a30", "c25145"); RAW = hexs("8a4a44", "a86058", "c27a70"); base = fur(RUST, 14, 36, amp=.24)
ASH = hexs("2b2221", "3d302e", "50403c", "64514b", "78635a"); DUSK = hexs("85604a", "9c7558", "ae8868")
def coat(x, y, z):
    h = hair(x, y, z); zz = z + np.abs(x) * .35 + 2.5 * noise(np.floor(y / 3), y * 0, y * 0); c = base(x, y, z)
    # Let the rust fade into charcoal under the rump bands.
    c = put(c, z > 9 + (y - 24) * .32 + h * 4, ramp(hexs("241619", "372224", "50302b", "69382b"), .28 + h * .6))
    c = put(c, (z > 6) & (np.mod(zz, 6.4) < 2.3) & (y > 24 - (z - 6) * .35 + 2 * h), ramp(CREAM, .25 + h * .6)); c = put(c, (z < 6) & (np.mod(zz + 2.6, 7.4) < 2.1 - h * .5) & (y > 23 + 4 * h), ramp(DUSK, h)); c = put(c, (y < 18.5 + h * 2) | ((np.abs(x) < 2.2) & (y > 32)), ramp(COAL, .2 + h * .7)); return put(c, (z < -14) & (y < 23 + h * 3) & (np.abs(x) < 6), ramp(COAL, .3 + h * .4))
def limb(x, y, z): h = hair(x, y, z, 1); return put(base(x, y + 4, z), y < 15 + h * 5, ramp(COAL, .15 + h * .75))
def face(x, y, z):
    h = hair(x, y, z, 2, 5); a = np.abs(x); c = ramp(RUST, .56 + (y - 29) / 30 + (h - .5) * .12); return put(c, (z < -37) | ((a < 2) & (y > 33)) | (y < 27.6), ramp(ASH, np.clip(.08 + (y - 26) / 11 + (z < -38) * .16 - (a > 5.5) * .2 + (h - .5) * .24, 0, .9)))
def jawc(x, y, z): h = hair(x, y, z, 2, 5); return ramp(ASH, .54 + (y - 20) / 18 - (np.abs(x) > 6) * .16 + (h - .5) * .3)
def lipc(x, y, z): h = noise(x, y, z); return put(ramp(COAL, .3 + h * .6), y < 25, ramp(SKIN, .4 + h * .6))
raw = of(RAW, 0, .99); coal = of(COAL)
def beast(ear=("notch", "torn"), blind=True, split=True, scars=True, stump=False):
    m = M("whollydooleya", 3); m.bone("body", None, (0, 24, 10), slab(4, 13, 15, 15, 33.5, coat, .9) + slab(13, 21, 14, 14.5, 33, coat, .9) + slab(21, 25, 10.5, 18, 31, coat, .7) + ([bar(7.4, 7.8, y0, y1, z, z + 1.2, raw) for z, y0, y1 in ((7, 21, 29), (9.8, 19.6, 28.4), (12.6, 20.4, 27))] if scars else []))
    m.bone("chest", "body", (0, 24, 4), slab(-20, -13, 15, 15, 35, coat) + slab(-13, -4, 17, 13.5, 36, coat) + slab(-4, 5, 16, 14.5, 35, coat)); par = "chest"
    for i, (z, h) in enumerate(((-19, 4), (-15.5, 5.4), (-12, 6.2), (-8.5, 6), (-5, 5.2), (-1.5, 4.4), (2, 3.4))): m.bone(f"crest{i}", "chest", (0, 34.5, z), [cube(0, 34, 34.5 + h * .7, z - 1.4, z + 1.8, 3, coal), cube(0, 34.5 + h * .7, 35 + h, z - .8, z + 1.2, 1.6, of(CREAM, .2, .9) if i % 2 == 0 else coal)] + both(1.4, 2.6, 34, 34.5 + h * .45, z - .6, z + 1.4, coal), (22, 0, 0))
    m.bone("neck", "chest", (0, 26, -18), slab(-28, -18, 14.5, 18, 35.5, coat, .8)); [m.bone(f"crest{7 + i}", "neck", (0, 34.5, z), [cube(0, 34.5, 37.5, z - 1.2, z + 1.6, 2.6, coal), cube(0, 37.5, 39.4, z - .6, z + 1, 1.4, coal)], (16, 0, 0)) for i, z in enumerate((-26, -22.5))]
    H = [cube(0, 26, 34.4, -38, -27, 13.6, face), cube(0, 34.4, 36, -37, -27, 9.6, face), cube(0, 36, 37, -36, -26, 4, face), cube(0, 23, 31.4, -36.4, -28, 18, face), cube(0, 31.4, 33, -36, -28, 16, face), cube(0, 26.4, 31.6, -46, -38, 9.4, face), cube(0, 31.6, 33, -44.6, -38, 7, face), cube(0, 33, 34.2, -41, -38, 5, face), cube(0, 30.4, 33, -47.6, -46, 5.4, of(SKIN, .4, 1)), cube(0, 33, 33.8, -47, -44.6, 4, of(SKIN, .5, 1)), *([bar(-2.9, -.8, 32, 33.3, -47.8, -45.6, raw), bar(-3.6, -2.4, 31, 34, -44, -41, raw)] if scars else []), cube(0, 28, 30, -47.2, -46, 3, of(SKIN, .3, .9)), cube(0, 25.4, 26.4, -45.6, -32, 7.6, of(MOUTH)), cube(0, 20.6, 27, -32, -30.6, 8, of(MOUTH, 0, .4))]
    H += both(1.7, 2.8, 31, 32, -47.9, -46.6, solid(10, 6, 6)) + both(8.4, 10, 24, 28, -33, -29, face) + both(3.8, 7.8, 33.4, 35, -39.4, -34, coal)
    for k in (-1, 1):
        bl = blind and k < 0; H += [bar(*mir(k, 4.3, 7), 30.2, 33.5, -38.6, -35, of(SKIN, 0, .3)), bar(*mir(k, 4.7, 7.2), 30.8, 33, -39, -36.6, solid(226, 222, 206) if bl else solid(214, 200, 70))] + ([bar(*mir(k, 5, 6), y0, y1, -39.3, -38, raw) for y0, y1 in ((33, 35.4), (28, 30.6))] if bl else [bar(*mir(k, 5.4, 6.4), 31, 33, -39.2, -38.9, solid(12, 8, 8)), bar(*mir(k, 5.9, 6.4), 32.3, 32.9, -39.3, -39.1, solid(255, 252, 240))])
    T = both(.15, 1, 24.6, 26.6, -45.8, -44.8, ivory(24, 27)) + both(1.2, 2, 24.8, 26.6, -45.6, -44.6, ivory(24, 27)) + both(2.8, 4.4, 23.6, 26.8, -44.2, -42.2, ivory(20, 27)) + both(3, 4, 20.8, 23.6, -44, -42.6, ivory(19, 25))
    for i in range(3): z = -41 + i * 3.1; T += both(3.4, 4.5, 24.6, 26.6, z, z + 2.9, ivory(23, 27)) + both(3.4, 4.4, 22.8 + i * .2, 24.6, z + .8, z + 2, ivory(22, 26))
    SK = [cube(0, 26.6, 33.4, -37.6, -27.6, 9.6, bonec), cube(0, 33.4, 35, -36, -27.4, 5.6, bonec), cube(0, 35, 37.2, -35.4, -26.4, 1.8, bonec), cube(0, 26.6, 31, -45.4, -37.6, 8.2, bonec), cube(0, 31, 32.4, -44, -37.6, 5.6, bonec), cube(0, 28.6, 31.6, -45.7, -45.3, 4, HOLE)] + both(4.4, 8.6, 27, 29.4, -36.2, -34.8, bonec) + both(7.2, 8.7, 26.6, 29.2, -34.8, -29.2, bonec) + both(4.4, 8, 27, 29.6, -29.6, -28.4, bonec) + both(4.4, 5.4, 30, 33, -38, -35, HOLE) + both(4.4, 5.9, 32.6, 33.4, -38, -35.6, bonec)
    m.bone("head", "neck", (0, 28, -27), H, skull=SK, teeth=T)
    for k, n in SIDES:
        full = not (split and k > 0); m.bone("lip" + n, "head", (k * 4.6, 27.4, -40), [bar(*mir(k, 4.4, 5.6), 23.4, 27.6, -45.4, -33, lipc)] if full else [bar(*mir(k, 4.4, 5.5), 25.6, 27.6, -45.4, -44, raw), bar(*mir(k, 4.4, 5.6), 25, 27.8, -39.6, -33, lipc), bar(*mir(k, 4.4, 5.4), 26.2, 27.8, -44, -39.6, raw)])
        kind = ear[0 if k > 0 else 1]; ec = [bar(*mir(k, 4, 11), 33, 38, -31, -29.6, of(EAR, 0, .6)), bar(*mir(k, 5, 10), 34, 38, -31.4, -31, of(EAR, .4, 1))]
        ec += {"whole": [bar(*mir(k, 4, 11), 38, 41, -31, -29.6, of(EAR, 0, .6)), bar(*mir(k, 5, 10), 41, 42.4, -31, -29.6, of(EAR, 0, .6)), bar(*mir(k, 5, 10), 38, 41, -31.4, -31, of(EAR, .4, 1))], "notch": [bar(*mir(k, 4, 7), 38, 42, -31, -29.6, of(EAR, 0, .6)), bar(*mir(k, 9, 11), 38, 41, -31, -29.6, of(EAR, 0, .6))], "torn": [bar(*mir(k, 4, 6), 38, 39.6, -31, -29.6, raw)]}[kind]
        m.bone("ear" + n, "head", (k * 7, 34, -30), ec, (0, k * -16, k * -20))
    J = [cube(0, 20.8, 24.4, -44, -32, 8.4, jawc), cube(0, 19.8, 21, -42, -31, 6.4, jawc), cube(0, 20, 27, -33.6, -27, 16.4, jawc), cube(0, 24.2, 24.8, -43.4, -33, 5.4, of(MOUTH))]; JT = both(.2, .9, 24, 25.8, -44.4, -43.6, ivory(23, 26)) + both(1.9, 3.3, 23.6, 28, -44.6, -43, ivory(23, 28))
    for i in range(3): z = -41.4 + i * 3.1; JT += both(2.1, 3.1, 24, 25.4, z, z + 2.9, ivory(23, 27)) + both(2.1, 3.1, 25.4, 27.2 - i * .2, z + .6, z + 1.9, ivory(23, 27.4))
    m.bone("jaw", "head", (0, 27, -29), J, skull=both(1, 4.1, 21, 24, -43.6, -32.6, bonec) + both(3.9, 7, 20.6, 27.6, -34.2, -27.6, bonec) + both(4.2, 6.4, 27.6, 29.6, -34, -31.8, bonec) + [cube(0, 21, 23.6, -43.6, -41, 5, bonec)], teeth=JT); m.bone("cheek", "head", (0, 27, -29), [cube(0, 21.6, 26.4, -35.4, -29.4, 7.8, of(MOUTH, 0, .7))]); m.bone("tongue", "jaw", (0, 24.6, -34), [cube(0, 24.8, 25.8, -42, -33.6, 3.8, of(TONGUE)), cube(0, 24.8, 25.6, -43.2, -42, 2.6, of(TONGUE, .4, 1))])
    y, z, par = 28, 23.6, "body"
    for i, (w, l, a) in enumerate(((8, 6, 14), (8.4, 6, -6), (7.4, 6, -4), (5.4, 5, -4), (3.4, 4, -4))):
        if stump and i > 0: break
        c = [cube(0, y - w / 2, y + w / 2, z - .6, z + l, w * .8, coat), cube(0, y - w * .4, y + w * .4, z - .6, z + l, w, coat)] + ([cube(0, y + w / 2, y + w / 2 + 1.6, z + j, z + j + 1.4, 1.6, coal) for j in (.4, 3.2)] if not stump else [cube(0, y - w * .3, y + w * .3, z + l, z + l + .6, w * .6, raw)])
        m.bone(f"tail{i}", par, (0, y, z), c, (a, 0, 0)); par = f"tail{i}"; z += l
    for k, n in SIDES:
        x = k * 6.8; m.bone("F" + n, "chest", (x, 25, -13), [cube(x, 13.4, 25, -17, -9, 6.4, limb), cube(x, 18, 29, -18, -8.6, 5.6, limb)], (-14, 0, 0)); m.bone("F" + n + "2", "F" + n, (x, 14.4, -13), [cube(x, 3, 15, -15.8, -10.4, 5, limb), cube(x, 8, 14, -16.4, -9.6, 4.6, limb)], (20, 0, 0)); m.bone("F" + n + "3", "F" + n + "2", (x, 3.6, -13), [cube(x, .8, 4, -17.4, -10, 6.4, coal), *pads(x, k, .05, [(-2.6, 2.6, -15.4, -12.6), (-1.9, 1.9, -16.2, -15.4), (-1.7, 1.7, -12.6, -11.2), (-3, -2, -18.2, -16.8), (-1.75, -.75, -19.2, -17.4), (-.5, .5, -19.6, -17.8), (.75, 1.75, -19.2, -17.4), (2, 3, -18.2, -16.8)], .75)] + toes(x, k, [(d, l, 1.1, 2.8) for d, l in ((-2.5, 1.4), (-1.25, 2.2), (0, 2.6), (1.25, 2.2), (2.5, 1.4))], -17.2, COAL), (-6, 0, 0))
        x = k * 6; m.bone("H" + n, "body", (x, 24, 16), [cube(x + k * .6, 13, 28, 10.6, 21, 6.4, limb), cube(x + k * .8, 16, 25, 9.8, 22, 5.6, limb)], (26, 0, 0)); m.bone("H" + n + "2", "H" + n, (x, 13.6, 15), [cube(x, 2.6, 14.4, 12.6, 18, 4.8, limb), cube(x, 8, 13.6, 12, 19, 4.4, limb)], (-54, 0, 0)); m.bone("H" + n + "3", "H" + n + "2", (x, 3, 15.4), [cube(x, .8, 3.6, 7.6, 18, 5.4, coal), *pads(x, k, .05, [(-2.3, 2.3, 8.8, 12), (-1.7, 1.7, 12, 13), (-2.4, -1.4, 5.8, 7.8), (-1.1, -.1, 5.4, 7.4), (.2, 1.2, 5.4, 7.4), (1.5, 2.5, 5.8, 7.8)], .75)] + toes(x, k, [(d, 2.2, 1.1, 2.6) for d in (-1.9, -.6, .7, 2)], 7.8, COAL), (28, 0, 0))
    return m
WALK = {"neck": r(-6), "head": r(4), "lipL": r(0, 0, 16), "lipR": r(0, 0, -16), "FL": r(-16), "FR": r(14), "FL2": r(8), "FR2": r(-6), "FL3": r(8), "FR3": r(-8), "HL": r(12), "HR": r(-14), "HL3": r(-12), "HR3": r(14), "HR2": r(0)}
SCREAM = {**WALK, **{f"crest{i}": r(-26 - (i % 3) * 5) for i in range(9)}, "chest": r(5), "neck": r(10), "head": r(20), "jaw": r(-74), "cheek": r(-37), "tongue": r(12), "lipL": r(0, 0, 46), "lipR": r(0, 0, -46), "earL": r(0, 0, 10), "earR": r(0, 0, -10), "tail0": r(-16), "tail1": r(-10), "FL": r(-6), "FR": r(8)}
SKULLPOSE = {"jaw": r(-38), "cheek": r(-19), "lipL": r(0, 0, 40), "lipR": r(0, 0, -40)}
