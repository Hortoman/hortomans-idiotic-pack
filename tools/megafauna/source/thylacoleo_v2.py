"""Thylacoleo, second look: lion-sized, side blades, true thumbs, the skull under the head. Preview only.
uv run --with pillow --with numpy python thylacoleo_v2.py [look <file>|mouth|hand|scene]   Front is -z, 32 units = 1 block."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
import kit
from kit import *
BACK = hexs("2b2320", "3d302a", "544136", "6d5544", "866b53", "9d8166", "b4997b")
PALE = hexs("8a735c", "a89177", "c4ae90", "d9c7a8", "e8dabf")
GLOVE = hexs("1c1717", "28201f", "362b28", "463833", "57463e")
def coat(x, y, z, ax=2):
    h = hair(x, y, z, ax); side = np.clip((np.abs(x) - 5) / 6, 0, 1)
    t = .36 + (y - 20) / 55 + (h - .5) * .2 + (noise(x, y, z) - .5) * .1 + side * .1
    c = ramp(BACK, t)
    zz = z + (np.abs(x) + 38 - y) * .22; k = np.floor(zz / 5.5); lo = 25 + 7 * noise(k, k * 0 + 3, k * 0); st = (np.mod(zz, 5.5) < np.clip(.8 + (y - lo) / 5, 0, 2.6)) & (zz > -18) & (y > lo) & (noise(k, np.floor(y / 3), k * 0 + 5) > .16)
    c = np.where((st | ((np.abs(x) < 1.6) & (y > 34)))[..., None], ramp(BACK, .05 + h * .28), c)
    b = (20.6 - y) / 4 + (h - .5) * .5; return np.where((b > .35)[..., None], ramp(PALE, .75 - np.clip(b - .35, 0, 1) * .3 + (h - .5) * .5), c)
def limb(x, y, z):
    h = hair(x, y, z, 1); t = .36 + (y - 14) / 62 + (h - .5) * .2 + (noise(x, y, z) - .5) * .1; c = ramp(BACK, t); g = (15 - y) / 8 + (h - .5) * .9
    return np.where((g > .4)[..., None], ramp(GLOVE, .75 - g * .28 + h * .3), c)
def tailc(x, y, z):
    h = hair(x, y, z); d = (np.mod(z, 7) < 2.6) & (y > 32 - h * 2) | (z > 53 - 4 * h); return np.where(d[..., None], ramp(BACK, h * .3), ramp(BACK, .38 + (h - .5) * .4 + (y - 32) / 30))
def face(x, y, z):
    h = hair(x, y, z, 2, 3); a = np.abs(x); c = ramp(BACK, .48 + (y - 33) / 34 + (h - .5) * .3)
    mask = (a > 3.4) & (np.abs(y - 35 - (z + 40) * .16) < 2.4 + h) ; c = np.where(mask[..., None], ramp(BACK, .02 + h * .24), c)
    c = np.where(((a < 1.7) & (y > 34.5) & (z > -41))[..., None], ramp(BACK, .1 + h * .25), c)
    pale = ((y < 32 + h * 1.4) & (z > -40.5)) | ((np.abs(y - 38.4) < 1.1) & (a > 3) & (a < 6.4) & (z < -38)); c = np.where(pale[..., None], ramp(PALE, .4 + h * .5), c); return np.where(((y < 34) & (z < -35.4) & (a < 7.4))[..., None], ramp(BACK, .04 + h * .2), c)
def muzzle(x, y, z): h = hair(x, y, z, 2, 2); return np.where(((z < -44.5) | (y < 30.6))[..., None], ramp(BACK, .16 + h * .2), ramp(BACK, .42 + (y - 32) / 16 + h * .22))
def lipc(x, y, z): h = noise(x, y, z); return np.where((y < 27.6)[..., None], ramp(SKIN, .1 + h * .5), ramp(BACK, .2 + (y - 28) / 14 + h * .2))
def chin(x, y, z): h = hair(x, y, z, 2, 2); return np.where((y > 24.6)[..., None], ramp(SKIN, .1 + h * .5), np.where((z > -34.6)[..., None], ramp(PALE, .3 + h * .5), ramp(BACK, .3 + h * .25)))
def clawc(x, y, z): return ramp(IVORY, .25 + .5 * noise(x, y, z) + .25 * (np.mod(y, 1) > .5))

def beast():
    m = M("thylacoleo"); m.bone("body", None, (0, 30, 3), [])
    def torso(segs):
        o = []
        for z0, z1, w, lo, hi in segs: o += [cube(0, lo + 4, hi - 5, z0, z1, w, coat), cube(0, hi - 5, hi - 2, z0, z1, w - 3, coat), cube(0, hi - 2, hi, z0, z1, w - 8, coat), cube(0, lo, lo + 4, z0, z1, w - 5, coat)]
        return o
    m.bone("loins", "body", (0, 31, 3), torso([(3, 11, 16, 20, 39), (11, 19, 18, 19, 40), (19, 24, 15, 21, 38), (24, 27, 11, 24, 36)]))
    m.bone("chest", "body", (0, 31, 3), torso([(-26, -20, 15, 18, 35), (-20, -11, 20, 15, 36), (-11, -3, 19, 16, 37), (-3, 4, 17, 18, 38)]) + [cube(0, 35, 37, z, z + 3, 4, coat) for z in (-22, -17)])
    m.bone("neck", "chest", (0, 28, -23), [cube(0, 22, 33, -32, -23, 14, coat), cube(0, 33, 36, -32, -22, 10, coat), cube(0, 20, 22, -30, -23, 9, coat)])
    H = [cube(0, 29, 38, -41, -31, 13, face), cube(0, 38, 40, -40, -32, 9, face), cube(0, 29, 35, -39, -33, 17, face), cube(0, 35, 37, -39, -33, 15, face), cube(0, 40, 41, -38, -31, 4, face),
         cube(0, 30, 35, -47, -41, 10, muzzle), cube(0, 35, 36, -46, -41, 8, muzzle), cube(0, 36, 37, -43, -41, 5, face), cube(0, 29, 30, -47, -36, 7, of(MOUTH)), cube(0, 25, 30, -36, -35, 8, of(MOUTH, .0, .4)),
         cube(0, 32, 36, -49, -47, 7, of(SKIN, .3, .9)), cube(0, 36, 37, -48, -45, 5, of(SKIN, .4, .9)), cube(0, 30, 32, -48, -47, 3, of(SKIN, .1, .6))]
    H += [cube(k * 2, 33, 35, -49.3, -49, 1, solid(8, 6, 8)) for k in (-1, 1)]
    T = []
    for k in (-1, 1):
        H += [bar(*mir(k, 4.4, 7), 33.4, 36.4, -41.8, -38.4, of(SKIN, 0, .3)), bar(*mir(k, 4.8, 7.3), 33.8, 36, -42.1, -40.7, solid(226, 150, 40)), bar(*mir(k, 5.4, 6.7), 34, 36, -42.25, -42, solid(12, 8, 8)), bar(*mir(k, 6.1, 6.7), 35.2, 35.9, -42.35, -42.2, solid(255, 252, 240)), bar(*mir(k, 4, 7.8), 36, 37.6, -42.9, -37.4, of(BACK, 0, .3))]
        H += [bar(*mir(k, 7.5, 9.5), 28, 33, -35, -32, face), bar(*mir(k, 7.5, 9), 26, 28, -34, -32, face)]
        T += [bar(*mir(k, 1, 3), 27.6, 30, -48, -46, ivory(24, 30)), bar(*mir(k, .6, 2.6), 25.8, 27.6, -48.2, -46.4, ivory(24, 29)), bar(*mir(k, .3, 1.6), 24.4, 25.8, -48.2, -46.8, ivory(22, 27)), bar(*mir(k, 3.2, 4.4), 28, 30, -47, -45.6, ivory(26, 31)), bar(*mir(k, 3.4, 4.4), 28.4, 30, -45, -44, ivory(27, 31))]
        H += [bar(*mir(k, 3.6, 5.2), 28.4, 30, -44, -36, of(MOUTH, .5, 1))]
        T += [bar(*mir(k, 4, 5), 23.4, 30, -43, -41, ivory(22, 30)), bar(*mir(k, 4, 5), 24.8, 30, -41, -38, ivory(22, 30)), bar(*mir(k, 4, 5), 25.8, 30, -38, -36, ivory(22, 30))]
    SK = [cube(0, 29.6, 36.4, -40.6, -30.6, 9.4, bonec), cube(0, 36.4, 37.8, -39.6, -32, 6.4, bonec), cube(0, 37.8, 39.4, -38.4, -31.4, 2, bonec), cube(0, 30.2, 34.4, -47, -40.4, 8.4, bonec), cube(0, 34.4, 35.6, -46, -40.4, 5.6, bonec), cube(0, 32, 35, -47.3, -46.9, 4.4, HOLE)]
    SK += both(4.6, 8.3, 30, 32.6, -38.9, -37.4, bonec) + both(6.8, 8.3, 30.2, 32.8, -37.4, -33.2, bonec) + both(4.6, 7.4, 31, 33.4, -33.6, -32.2, bonec) + both(4.4, 5.6, 33, 36, -41, -38.4, HOLE) + both(4.5, 6.6, 36, 37.4, -41, -37.6, bonec) + both(5.6, 6.8, 32.6, 36.4, -38.2, -37.2, bonec)
    JK = both(1, 4.4, 22, 26, -45, -35.2, bonec) + both(4, 6.9, 22, 29.2, -36, -31, bonec) + [cube(0, 22, 25.4, -45, -42.6, 5.6, bonec)]
    JK += both(1, 3.5, 21, 22, -42.6, -33, bonec) + both(4.5, 6.3, 29.2, 30.8, -36.6, -34.4, bonec)
    m.bone("head", "neck", (0, 30, -31), H, skull=SK, teeth=T)
    for k, n in ((-1, "R"), (1, "L")):
        m.bone("lip" + n, "head", (k * 4.8, 31, -41), [bar(*mir(k, 4.5, 5.6), 26, 31.6, -46.6, -36, lipc)])
        m.bone("ear" + n, "head", (k * 6, 37, -34), [bar(*mir(k, 3.8, 8.8), 37, 41, -35, -33, face), bar(*mir(k, 4.8, 7.8), 41, 42, -35, -33, face), bar(*mir(k, 4.8, 7.8), 37.6, 40.6, -35.4, -35, of(hexs("5a3a36", "744c46", "8d625a"), 0, .9))], (0, k * -14, k * -14))
    J = [cube(0, 22, 26, -45, -34, 9, chin), cube(0, 21, 22, -43, -33, 7, chin), cube(0, 22, 29, -36, -31, 15, face), cube(0, 26, 26.6, -44.6, -36, 6, of(MOUTH))]
    JT = []
    for k in (-1, 1):
        JT += [bar(*mir(k, 3, 4), 26, 28.6, -43, -40, ivory(25, 29)), bar(*mir(k, 3, 4), 26, 29.4, -40, -37, ivory(25, 29.6))]
        J += [bar(*mir(k, 2.9, 4.5), 25.6, 26.4, -44, -36.5, of(MOUTH, .5, 1))]
    m.bone("jaw", "head", (0, 30, -33), J, skull=JK, teeth=JT); m.bone("cheek", "head", (0, 30, -33), [cube(0, 23.6, 29.4, -39, -33, 7.4, of(MOUTH, .0, .7))]); m.bone("fangs", "jaw", (0, 24.4, -44.6), [], teeth=[bar(*mir(k, .4, 2.3), 22.6, 25.2, -48, -44, ivory(20, 27)) for k in (-1, 1)] + [bar(*mir(k, .3, 1.5), 23, 24.8, -50, -48, ivory(20, 25)) for k in (-1, 1)], rest=(38, 0, 0))
    m.bone("tongue", "jaw", (0, 26.6, -36), [cube(0, 26.6, 27.6, -43, -36, 4, of(TONGUE)), cube(0, 26.6, 27.4, -44.4, -43, 2.6, of(TONGUE, .4, 1))])
    y, z, par = 33.5, 25, "loins"
    for i, (w, l, a) in enumerate(((9, 9, 26), (7.6, 8, -4), (6, 8, -14), (5, 8, -20), (4, 7, -18))):
        c = [cube(0, y - w / 2, y + w / 2, z - .8, z + l, w, tailc), cube(0, y - w / 2 + 1, y + w / 2 - 1, z - .8, z + l, w + 1.2, tailc)] + ([cube(0, y - 1.4, y + 1.4, z + l, z + l + 3, 2.6, of(BACK, 0, .3))] if i == 4 else [])
        m.bone(f"tail{i}", par, (0, y, z), c, (a, 0, 0)); par = f"tail{i}"; z += l
    for k, n in ((-1, "R"), (1, "L")):
        x = k * 8.5
        m.bone("F" + n, "chest", (x, 29, -17), [cube(x, 14, 28, -22.5, -12.5, 8, limb), cube(x, 20, 34, -23, -10, 7, limb), cube(x - k, 26, 36, -21, -11, 5, limb), cube(x, 16, 26, -24, -12, 7, limb)], (-20, 0, k * 3))
        m.bone("F" + n + "2", "F" + n, (x, 16, -17), [cube(x, 7, 17, -21.5, -12.5, 8.6, limb), cube(x, 3, 8, -21, -13.6, 7.4, limb), cube(x, 9, 15, -12.5, -11.3, 5, limb), cube(x, 13, 17.4, -13, -11, 5, limb)], (26, 0, k * -3))
        hand = [cube(x, 1, 5, -24.5, -14, 9, of(GLOVE, .3, .9)), cube(x, 5, 6, -22, -14.5, 7, of(GLOVE, .4, 1)), *pads(x, k, .1, [(-3.6, 3.6, -22.6, -19.4), (-3, 3, -23.4, -22.6), (-2.8, 3.2, -19.4, -17), (-1.6, 2.4, -17, -15.4)] + [(d - .7, d + .7, -26.4 - l * .4, -24.6 - l * .1) for d, l in ((-3.5, 3.2), (-1.2, 4.2), (1.2, 4), (3.5, 2.8))])]
        fin = []
        for d, l in ((-3.5, 3.2), (-1.2, 4.2), (1.2, 4), (3.5, 2.8)):
            f = -24.5 - l; fin += [cube(x + d, .9, 3.6, f, -24, 2, of(GLOVE, .4, 1)), cube(x + d, 1.4, 4.2, f - 1, f + 1.4, 2.2, of(SKIN, .3, .8)), cube(x + d, 1.4, 3.2, f - 2.6, f - 1, 1.2, clawc), cube(x + d, .9, 2.4, f - 3.8, f - 2.4, 1, clawc)]
        m.bone("F" + n + "3", "F" + n + "2", (x, 5, -17), hand, (-6, 0, 0)); m.bone("G" + n, "F" + n + "3", (x, 2.5, -24.2), fin)
        i = x - k * 3.6
        m.bone("T" + n, "F" + n + "3", (i, 5, -18), [cube(i, 3, 7, -23, -16.5, 4, of(GLOVE, .4, 1))], (26, k * 34, 0))
        m.bone("T" + n + "2", "T" + n, (i, 5, -22.6), [cube(i, 3, 7.4, -27, -22.6, 4.6, of(SKIN, .3, .9)), cube(i, 7.4, 8, -26.4, -23.4, 3, of(SKIN, .5, 1))], (-8, 0, 0))
        m.bone("T" + n + "3", "T" + n + "2", (i, 5.4, -26.8), [cube(i, 3.8, 7, -30, -26.6, 2.4, clawc)], (-16, 0, 0))
        m.bone("T" + n + "4", "T" + n + "3", (i, 5.8, -29.8), [cube(i, 4.4, 7, -32.4, -29.8, 1.8, clawc)], (-32, 0, 0)); m.bone("T" + n + "5", "T" + n + "4", (i, 6, -32), [cube(i, 5, 6.8, -34.4, -32.2, 1.1, ivory(3, 6.5))], (-30, 0, 0))
        x = k * 7
        m.bone("H" + n, "loins", (x + k * .6, 29, 15), [cube(x + k * 1.6, 17, 33, 8.5, 22, 7.4, limb), cube(x + k * 1.2, 13, 21, 9.5, 19, 7, limb), cube(x + k * 1.6, 20, 30, 7.4, 23.4, 6.6, limb)], (28, 0, 0))
        m.bone("H" + n + "2", "H" + n, (x + k, 15, 14), [cube(x + k, 8, 16, 10, 18, 6.6, limb), cube(x + k, 1.6, 9, 11.4, 17.2, 5.6, limb)], (-60, 0, 0))
        q = x + k; foot = [cube(q, 1, 5, 4, 18, 7, of(GLOVE, .3, .9)), cube(q, 5, 6, 10, 17, 5.6, of(GLOVE, .4, 1)), *pads(q, k, .1, [(-2.4, 2.4, 13.4, 17.2), (-1.4, 1.4, 17.2, 18), (-1.2, 2.9, 9, 13.4), (-2.6, 3.2, 5.6, 9), (-5.4, -3.5, 5.4, 8.6), (-2.5, -.1, 2.6, 4.8), (.6, 2.3, 1.2, 4), (2.7, 4.2, 2.4, 4.8)]), bar(*mir(k, abs(q) - 5.6, abs(q) - 3.2), .6, 3.6, 4.4, 9, of(SKIN, .4, 1))]
        for d, l, w in ((-1.9, 2.6, 1.3), (-.5, 2.6, 1.3), (1.4, 3.6, 2), (3.4, 2.4, 1.8)):
            e = 4 - l; foot += [cube(q + k * d, .6, 3.2, e, 4.6, w, of(GLOVE, .4, 1)), cube(q + k * d, .4, 2, e - 1.8, e, 1, clawc), cube(q + k * d, 0, 1, e - 2.8, e - 1.6, .8, clawc)]
        m.bone("H" + n + "3", "H" + n + "2", (q, 3.6, 14), foot, (32, 0, 0))
    return m

SKULLPOSE = {"jaw": r(-26), "cheek": r(-13), "lipL": r(0, 0, 40), "lipR": r(0, 0, -40)}
STAND = {"neck": r(-2), "head": r(-4), "FL": r(-10), "FR": r(9), "FL2": r(5), "FR2": r(-5), "FL3": r(5), "FR3": r(-4), "HL": r(8), "HR": r(-14), "HL2": r(0), "HR2": r(6), "HL3": r(-8), "HR3": r(8)}
GAPE = {**STAND, "neck": r(8), "head": r(18, 0, 0), "jaw": r(-58), "cheek": r(-30), "tongue": r(10), "lipL": r(0, 0, 38), "lipR": r(0, 0, -38), "earL": r(0, 0, -24), "earR": r(0, 0, 24)}
def shoot(P, yaw, pitch, sc, cx, cy, W, H, hz=None, only=None, extra=(), sky=SKY, ss=2, k=1.0):
    m = beast(); im, zb = panel(W * ss, H * ss, sky, SOIL if hz else None, (hz or 0) * ss); D.draw(im, zb, list(extra) + (ground(m, P, k=k) if only is None else D.items(m, P, only)), cx * ss, cy * ss, sc * ss, yaw, pitch)
    return Image.fromarray(im.astype("uint8")).resize((W, H), Image.LANCZOS)
HEAD = lambda n: n in ("head", "jaw", "neck", "fangs", "tongue", "cheek") or n[:3] in ("ear", "lip")
ARM = lambda n: n[0] in "FGT" and n[1] == "L"
def mouth(u):
    o = ease(.0, .28, u) * (1 - ease(.42, .52, u)); o2 = ease(.6, .72, u) * (1 - ease(.8, .88, u)) * .5; g = max(o, o2); lip = max(.55, g)
    return {"head": r(16 * g, 0, 0), "jaw": r(-58 * g), "cheek": r(-30 * g), "tongue": r(10 * g), "lipL": r(0, 0, 42 * lip), "lipR": r(0, 0, -42 * lip), "earL": r(0, 0, -24 * g), "earR": r(0, 0, 24 * g)}
def hand(g, w=0): return {"FL": r(172 + 20, 0, -6), "FL2": r(-20, 0, 3), "FL3": r(-72 - 8 * g + w), "GL": r(-84 * g), "TL": r(-22 - 40 * g, 26 - 30 * g, 0), "TL2": r(-26 * g), "TL3": r(-10 * g), "TL4": r(-6 * g)}
if __name__ == "__main__":
    a = sys.argv[1]; m = beast()
    if a == "look":
        print("cubes", sum(len(c) for _, _, c in m.b.values()), "bones", len(m.b))
        q = [shoot({**STAND, "lipL": r(0, 0, 14), "lipR": r(0, 0, -14)}, 172, 6, 15, 440, 690, 800, 560), shoot(mouth(.9), 118, 2, 16, 960, 760, 800, 560, None, HEAD), shoot(hand(0), 150, 0, 12, 520, 850, 800, 560, None, ARM), shoot(hand(1), 150, 0, 12, 520, 850, 800, 560, None, ARM)]
        o = Image.new("RGB", (1600, 1120)); [o.paste(i, (j % 2 * 800, j // 2 * 560)) for j, i in enumerate(q)]; o.save(sys.argv[2])
    if a in ("mouth", "all"):
        fr = []; N = 44; red, bone = of(hexs("6e1f20", "8a2b2a", "a83c36"), 0, .99), of(hexs("d8c9a6", "eee2c4", "fbf4de"), 0, .99); rng = np.random.default_rng(3); bits = rng.uniform((-1, .2, -1), (1, 1.4, 1), (14, 3))
        for f in range(N):
            u = f / N; P = mouth(u); im, zb = panel(1120, 840, (196, 208, 212)); cut = u > .47; q = max(0, u - .47) * N; y0 = 25.6
            def stick(x0, x1, dy=0, rz=0): return (rot(0, 0, rz), A(0, dy, 0), [bar(x0, x1, y0 - 2, y0 + 2, -42, -38, red), bar(x0 - .2, x1 + .4, y0 - 1, y0 + 1, -41, -39, bone)])
            it = D.items(m, P, HEAD); inn = 1 - ease(.0, .3, u); far = 1 if u < .28 else 0
            slide = 26 * (1 - ease(.12, .3, u))
            if u < .47: it.append(stick(3.4 + slide, 19 + slide))
            else:
                dy = -.09 * q * q
                if dy > -40: it.append(stick(5.4 + .25 * q, 19 + .25 * q, dy, -1.2 * q))
                if q < 11: it += [(I, A(5 + b[0] * q * .5 + .3 * q, y0 + b[1] * q * .9 - .1 * q * q, -40 + b[2] * q * .5), [cube(0, 0, .7, 0, .7, .7, red if j % 3 else bone)]) for j, b in enumerate(bits)]
            shake = .5 * math.sin(f * 2.6) * (.44 < u < .56)
            D.draw(im, zb, it, 1330 + 14 * shake, 1130, 27, 126, 4); fr.append(Image.fromarray(im.astype("uint8")).resize((560, 420), Image.LANCZOS))
        gif(fr, "thylacoleo_mouth", 60)
    if a in ("hand", "all"):
        fr = []; N = 40
        for f in range(N):
            u = f / N; g = ease(.12, .34, u) * (1 - ease(.72, .92, u)); im, zb = panel(1120, 840, (196, 208, 212)); P = hand(g, 3 * math.sin(2 * math.pi * u))
            D.draw(im, zb, D.items(m, P, ARM), 790, 1590, 21, 152, 2); fr.append(Image.fromarray(im.astype("uint8")).resize((560, 420), Image.LANCZOS))
        gif(fr, "thylacoleo_hand", 60)
    if a in ("scene", "all"):
        import family as Fm
        tree = [(I, A(*Z), [cube(0, -30, 70, 30, 62, 32, bark), bar(-90, 90, 44, 58, 36, 50, lambda x, y, z: bark(y, x, z)), cube(-60, 56, 92, 20, 70, 50, leafc), cube(58, 60, 96, 16, 66, 46, leafc)])]
        LEAP = {"body": r(-24), "chest": r(6), "neck": r(16), "head": r(24, 0, 0), "jaw": r(-62), "cheek": r(-32), "tongue": r(8), "lipL": r(0, 0, 42), "lipR": r(0, 0, -42), "earL": r(0, 0, -30), "earR": r(0, 0, 30), "FL": r(112, -52, 0), "FR": r(100, 50, 0), "FL2": r(6), "FR2": r(10), "FL3": r(-34), "FR3": r(-40), "GL": r(-18), "GR": r(-18), "TL": r(10, -14, 0), "TR": r(10, 14, 0), "HL": r(-34, 0, 16), "HR": r(-26, 0, -16), "HL2": r(14), "HR2": r(8), "HL3": r(-34), "HR3": r(-30), "tail0": r(-40), "tail1": r(-10)}
        im, zb = panel(1600, 1120, SKY); D.draw(im, zb, tree + [(R, t + A(0, 20, -14), c) for R, t, c in D.items(m, LEAP)], 800, 960, 12.5, 160, -14); Image.fromarray(im.astype("uint8")).resize((800, 560), Image.LANCZOS).save(f"{OUT}/thylacoleo_leap.png")
        im, zb = panel(1600, 860, SKY, SOIL, 560); sc = 17
        for it, x in ((D.grounded(Fm.thylacoleo(), {**Fm.TW}), 330), (D.grounded(Fm.person(), {}), 700), (ground(m, STAND, k=.5), 1130)): D.draw(im, zb, it, x, 760, sc, 118 if x != 700 else 160, 6)
        Image.fromarray(im.astype("uint8")).resize((800, 430), Image.LANCZOS).save(f"{OUT}/thylacoleo_before.png")
        W, H = 2400, 720; im, zb = panel(W, H, SKY, SOIL, 520); sc = 9.2
        def big(it, k): return [(R * k, t * k, c) for R, t, c in it]
        L = [(D.grounded(Fm.person(), {}), 110, 155), (big(D.grounded(Fm.whollydooleya(), Fm.WS), 1.25), 300, 128), (ground(m, STAND, k=.5), 560, 122), (big(D.grounded(Fm.palorchestes(), Fm.PW), 1.25), 1040, 122), (D.grounded(D.beast(), D.walk(0)), 1555, 120), (D.grounded(Fm.megatherium(), Fm.MW), 2070, 122)]
        for it, x, yaw in L: D.draw(im, zb, it, x, 660, sc, yaw, 6)
        img = Image.fromarray(im.astype("uint8")); d = ImageDraw.Draw(img)
        for k in range(4): d.line((16, 660 - k * 16 * sc, 36, 660 - k * 16 * sc), fill=(60, 66, 70), width=3); d.text((42, 648 - k * 16 * sc), str(k), font=F(22), fill=(60, 66, 70))
        img.resize((1200, 360), Image.LANCZOS).save(f"{OUT}/thylacoleo_sizes.png")
