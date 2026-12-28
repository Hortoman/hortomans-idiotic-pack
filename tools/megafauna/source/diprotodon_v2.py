"""Diprotodon, second look: rounder body, two-tone coat, long nose-lip, rump of four plates. Preview only.
uv run --with pillow --with numpy python diprotodon_v2.py [look|plug]   Front is -z, 16 px = 1 block."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.dirname(os.path.abspath(__file__))
A = lambda *v: np.array(v, float)
OCHRE, BROWN, DARK, GREY = A(170, 134, 90), A(120, 95, 72), A(72, 68, 72), A(128, 126, 126)
BARE, LIPC, SOLE, CLAW, EYE = A(56, 51, 54), A(142, 124, 118), A(168, 136, 116), A(206, 194, 168), A(16, 12, 12)
PLATE, SEAM = A(132, 114, 98), A(82, 70, 62)
S = lambda d: math.sin(math.radians(d)); C = lambda d: math.cos(math.radians(d))

def rot(rx, ry, rz):
    X = A([1, 0, 0], [0, C(rx), -S(rx)], [0, S(rx), C(rx)]); Y = A([C(ry), 0, S(ry)], [0, 1, 0], [-S(ry), 0, C(ry)]); Z = A([C(rz), -S(rz), 0], [S(rz), C(rz), 0], [0, 0, 1])
    return Z @ Y @ X

def noise(x, y, z, k=1.0):
    q = np.floor(np.stack([x, y, z]) / k); return np.modf(np.abs(np.sin(q[0] * 12.99 + q[1] * 78.23 + q[2] * 37.72) * 43758.5))[0]
def mix(a, b, t): t = np.clip(t, 0, 1)[..., None]; return a * (1 - t) + b * t
def steps(t, n=5): return np.round(np.clip(t, 0, 1) * n) / n

def coat(x, y, z):
    n = noise(x, y, z) * .28 + noise(x, y, z, 3) * .34 - .3
    warm = (y - 14) / 11 + n + .22 * np.sin(z * .42 + 1.2); belly = (13.5 - y) / 5 + n * .6
    return mix(mix(mix(DARK, BROWN, steps(warm * 1.7)), OCHRE, steps(warm * 1.5 - .75)), GREY, steps(belly) * .75)
def legs(x, y, z): return mix(DARK, coat(x, y + 5, z), steps((y - 7) / 7 + noise(x, y, z) * .3))
def face(x, y, z):
    n = noise(x, y, z) * .3 - .15; back = (z + 35) / 9 + n; return mix(DARK, mix(BROWN, OCHRE, steps((y - 18) / 6 + n)), steps(back))
def lip(x, y, z):
    c = mix(LIPC, BARE, steps((y - 9) / 9 + noise(x, y, z) * .2)); return c * np.where(np.floor(y) % 2 == 0, .8, 1.06)[..., None]
def nose(x, y, z): return BARE * (.9 + .3 * noise(x, y, z))[..., None]
def plate(x, y, z): return mix(PLATE, SEAM, (noise(x, y, z) > .86) * .7 + .25 * noise(x, y, z, 2))
def flat(col, v=.14): return lambda x, y, z: np.asarray(col) * (1 - v / 2 + v * noise(x, y, z))[..., None]

class M:
    def __init__(s): s.b = {}
    def bone(s, n, par, piv, cubes): s.b[n] = (par, A(*piv), cubes)
    def xf(s, n, P):
        R, t = np.eye(3), np.zeros(3)
        while n: par, p, _ = s.b[n]; r, m = P.get(n, ((0, 0, 0), (0, 0, 0))); Q = rot(*r); t = Q @ (t - p) + p + A(*m); R = Q @ R; n = par
        return R, t
def cube(cx, y0, y1, z0, z1, w, f): return [A(cx - w / 2, y0, z0), A(w, y1 - y0, z1 - z0), f, {}]
def faces(c):
    a, s, f, cache = c
    if not cache:
        for ax in range(3):
            i, j = [k for k in range(3) if k != ax]; ni, nj = max(1, round(s[i])), max(1, round(s[j])); U, V = np.meshgrid((np.arange(ni) + .5) / ni, (np.arange(nj) + .5) / nj, indexing="ij")
            for sg in (0, 1): p = [None] * 3; p[ax] = np.full(U.shape, a[ax] + s[ax] * sg + (.01 if sg else -.01)); p[i] = a[i] + U * s[i]; p[j] = a[j] + V * s[j]; cache[ax, sg] = (i, j, ni, nj, f(*p))
    return cache

def beast():
    m = M(); sl = [(-17, -13, 15, 12, 25), (-13, -8, 17.6, 10.5, 27), (-8, -2, 19.4, 9, 28.2), (-2, 4, 20.6, 8.2, 28.7), (4, 9, 21.4, 8.4, 28.2), (9, 13, 21, 9.6, 26.6), (13, 15.4, 19.4, 10.8, 25), (15.4, 16.6, 17.4, 11.4, 24.2)]; B = []
    for z0, z1, w, lo, hi in sl: B += [cube(0, lo + 2.6, hi - 3.4, z0, z1, w, coat), cube(0, hi - 3.4, hi - 1.4, z0, z1, w - 2.6, coat), cube(0, hi - 1.4, hi, z0, z1, w - 7, coat), cube(0, lo, lo + 2.6, z0, z1, w - 3.6, coat)]
    m.bone("body", None, (0, 18, 0), B)
    m.bone("rump", "body", (0, 18, 14), [cube(s * 4.2, y0, y1, 15.6, d, 7.6, plate) for s in (-1, 1) for y0, y1, d in ((18, 23, 17.8), (12.4, 17.4, 18.4))] + [cube(s * 4, y0, y1, 15.6, d, 5.4, plate) for s in (-1, 1) for y0, y1, d in ((18.8, 22.2, 18.4), (13.2, 16.6, 19))])
    m.bone("tail", "rump", (0, 22, 18), [cube(0, 15.5, 22.5, 18.2, 19.8, 1.8, flat(BROWN))]); m.bone("tail2", "tail", (0, 15.5, 19), [cube(0, 10.5, 15.6, 18.4, 19.6, 1.3, flat(DARK))])
    m.bone("neck", "body", (0, 20, -14), [cube(0, 14, 24.6, -23, -14, 13.4, coat), cube(0, 24.6, 25.8, -22, -14, 9, coat), cube(0, 12.6, 14, -21, -14, 10, flat(GREY))])
    m.bone("head", "neck", (0, 20, -22), [cube(0, 16.4, 24.6, -30, -21.5, 10.6, face), cube(0, 24.6, 26.4, -29, -21.5, 7.6, face), cube(0, 17, 23.6, -35.5, -30, 8, face), cube(0, 23.6, 24.6, -34, -30, 5.6, face)]
           + [cube(s * 4.5, 23, 24.6, -31, -27.6, 2.6, face) for s in (-1, 1)] + [cube(s * 5.1, 21, 23, -30.4, -28.4, 1, flat(A(196, 160, 116))) for s in (-1, 1)] + [cube(s * 5.4, 21.4, 22.6, -30, -28.8, .9, flat(EYE)) for s in (-1, 1)])
    for s, n in ((-1, "R"), (1, "L")): m.bone("ear" + n, "head", (s * 4.4, 25, -23), [cube(s * 4.8, 24.4, 27.6, -23.7, -22.3, 3, face), cube(s * 5, 27.6, 29.4, -23.6, -22.4, 1.6, flat(DARK))])
    m.bone("jaw", "head", (0, 17, -24), [cube(0, 13.8, 16.6, -34, -24, 6.8, face)])
    m.bone("nose", "head", (0, 21, -35), [cube(0, 18.4, 24, -39, -34.6, 8, nose), cube(0, 24, 25, -38, -34, 5.8, nose), cube(0, 19.4, 23.4, -39.8, -39, 6.2, nose)] + [cube(s * 1.8, 19.8, 21.8, -40, -39.7, 1.5, flat(EYE)) for s in (-1, 1)])
    m.bone("lip1", "nose", (0, 19, -36.5), [cube(0, 14, 19, -39.4, -34, 7.4, lip)]); m.bone("lip2", "lip1", (0, 14.2, -36.8), [cube(0, 10.6, 14.4, -39.2, -34.4, 6.6, lip)])
    for s, n in ((-1, "R"), (1, "L")): m.bone("tip" + n, "lip2", (s * 1.5, 10.8, -36.8), [cube(s * 1.6, 7.8, 11, -39, -34.8, 3, lip)])
    for s, n in ((-1, "R"), (1, "L")):
        for e, z, top, th in (("F", -11, 17, 7.4), ("H", 10, 18, 9.4)):
            x = s * 5.8; m.bone(e + n, "body", (x, top, z), [cube(x, 9, top + 3, z - th / 2, z + th / 2, 7.4, legs), cube(x + s * .6, 10.5, top + 1, z - th / 2 + 1, z + th / 2 - 1, 7.4, legs)])
            m.bone(e + n + "2", e + n, (x, 9.5, z), [cube(x, 1.6, 10, z - 3.2, z + 3.2, 6, legs)])
            f = [cube(x, .5, 2.6, z - 4.2, z + 3.4, 6, flat(DARK)), cube(x, 0, .5, z - 3.8, z + 3, 5.2, flat(SOLE))]
            for d in (-2.3, -.8, .8, 2.3): f += [cube(x + d, .1, 1.7, z - 5.2, z - 4.2, 1.2, flat(DARK)), cube(x + d, .4, 1.1, z - 6.6, z - 5.2, .8, flat(CLAW))]
            m.bone(e + n + "3", e + n + "2", (x, 2, z), f)
    return m

def sway(P, u, k=1):
    s = lambda f, p=0: math.sin(2 * math.pi * (f * u + p)); z = (0, 0, 0)
    P["nose"] = ((2.5 * s(2), 3 * s(1, .1), 0), z); P["lip1"] = ((-4 - 7 * k * s(2, -.08), 0, 5 * k * s(1, -.05)), z); P["lip2"] = ((-3 - 10 * k * s(2, -.2), 0, 7 * k * s(1, -.16)), z)
    for n, g in (("R", 1), ("L", -1)): P["tip" + n] = ((-3 - 14 * k * s(2, -.3 + .06 * g), 0, g * 4 + 8 * k * s(1, -.26)), z); P["ear" + n] = ((6 * s(1, .2 * g), 0, g * (20 + 5 * max(0, s(3, .1)))), z)
def walk(u):
    P, z = {}, (0, 0, 0); s = lambda f, p=0: math.sin(2 * math.pi * (f * u + p))
    for n, off in (("HL", 0), ("FL", .25), ("HR", .5), ("FR", .75)):
        v = (u - off) % 1; h = 8.4; L = 17.5
        if v < .7: d, up = h - 24 * v, 0
        else: q = (v - .7) / .3; d, up = -h + 2 * h * q * q * (3 - 2 * q), math.sin(math.pi * q)
        a = math.degrees(math.asin(d / L)); g = -1 if n[0] == "H" else 1
        P[n] = ((a + 9 * up, 0, 0), (0, -L * (1 - C(a)) * (1 - up), 0)); P[n + "2"] = ((g * 32 * up, 0, 0), z); P[n + "3"] = ((-a * .85, 0, 0), z)
    P["body"] = ((0, 0, 1.6 * s(1)), (0, .35 * s(2), 0)); P["neck"] = ((-4 + 2 * s(2, .1), 0, 0), z); P["head"] = ((3 + 1.5 * s(2, .2), 3 * s(1), 0), z); P["rump"] = ((0, 2.5 * s(1, .1), 0), (.35 * s(1), 0, 0)); P["tail"] = ((6, 0, 9 * s(1)), z); P["tail2"] = ((4, 0, 12 * s(1, -.12)), z)
    sway(P, u); return P
def sit(u):
    z = (0, 0, 0); s = lambda f, p=0: math.sin(2 * math.pi * (f * u + p)); P = {"body": ((56 + .8 * s(1), 0, 0), (0, -2.2, 6)), "neck": ((-24, 0, 0), z), "head": ((-30 + 1.5 * s(1), 9 * s(1), 5 * s(1, .2)), z)}
    for n, g in (("L", 1), ("R", -1)): P["H" + n] = ((30, 0, 0), (g * 4.5, 0, 0)); P["H" + n + "2"] = ((-4, 0, g * 14), z); P["H" + n + "3"] = ((0, g * -18, 8 * s(1, .2 * g)), z); P["F" + n] = ((-42, 0, g * 20), (g * 2, 0, 0)); P["F" + n + "2"] = ((12, 0, -g * 12), z); P["F" + n + "3"] = ((-24, 0, 0), z)
    sway(P, u, .7); return P

def draw(im, zb, items, cx, cy, sc, yaw, pitch):
    V = rot(pitch, 0, 0) @ rot(0, yaw, 0); L = A(-.4, .8, .5); L /= np.linalg.norm(L); H, W = zb.shape
    for R, t, cubes in items:
        Q = V @ R; T = V @ t
        for c in cubes:
            for (ax, sg), (i, j, ni, nj, tex) in faces(c).items():
                n = Q[:, ax] / np.linalg.norm(Q[:, ax]) * (1 if sg else -1)
                if n[2] <= .02: continue
                o = c[0].copy(); o[ax] += c[1][ax] * sg; O = Q @ o + T; a = Q[:, i] * c[1][i] * sc; b = Q[:, j] * c[1][j] * sc; ox, oy = cx + O[0] * sc, cy - O[1] * sc
                a2, b2 = (a[0], -a[1]), (b[0], -b[1]); xs = [ox, ox + a2[0], ox + b2[0], ox + a2[0] + b2[0]]; ys = [oy, oy + a2[1], oy + b2[1], oy + a2[1] + b2[1]]
                x0, x1, y0, y1 = max(0, int(min(xs))), min(W, int(max(xs)) + 2), max(0, int(min(ys))), min(H, int(max(ys)) + 2); D = a2[0] * b2[1] - a2[1] * b2[0]
                if x0 >= x1 or y0 >= y1 or abs(D) < 1e-6: continue
                X, Y = np.meshgrid(np.arange(x0, x1) + .5 - ox, np.arange(y0, y1) + .5 - oy); u = (X * b2[1] - Y * b2[0]) / D; v = (Y * a2[0] - X * a2[1]) / D
                d = O[2] * sc + u * a[2] + v * b[2]; k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1) & (d > zb[y0:y1, x0:x1])
                if not k.any(): continue
                zb[y0:y1, x0:x1][k] = d[k]; l = .6 + .46 * max(0, float(n @ L)); im[y0:y1, x0:x1][k] = np.clip(tex[(u[k] * ni).astype(int), (v[k] * nj).astype(int)] * l, 0, 255)
def items(m, P, only=None, at=(0, 0, 0)):
    r = []
    for n, (_, _, c) in m.b.items():
        if only is None or only(n): R, t = m.xf(n, P); r.append((R, t + A(*at), c))
    return r
def panel(w, h, sky, ground=None, y=0):
    im = np.empty((h, w, 3)); im[:] = sky
    if ground is not None: im[y:] = ground
    return im, np.full((h, w), -1e9)
F = lambda s: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", s)
def save(fr, name, ms=50): 
    fr[len(fr) // 4].save(f"{OUT}/{name}.png"); q = [f.quantize(200) for f in fr]; q[0].save(f"{OUT}/{name}.gif", save_all=True, append_images=q[1:], duration=ms, loop=0)

def look():
    m = beast(); fr = []; hd = lambda n: n in ("neck", "head", "jaw", "nose") or n[:3] in ("ear", "lip", "tip"); N = 24
    for f in range(N):
        u = f / N; a, za = panel(620, 520, (176, 196, 206), (150, 158, 104), 400); draw(a, za, items(m, walk(u)), 365, 455, 9.6, 124, 9)
        b, zb = panel(420, 520, (205, 214, 216)); draw(b, zb, items(m, walk(u), hd), 395, 545, 14.5, 146, 5)
        c, zc = panel(460, 520, (190, 200, 196), (166, 160, 128), 400); draw(c, zc, items(m, sit(u)), 215, 440, 9.6, 160, 7)
        im = Image.fromarray(np.concatenate([a, b, c], 1).astype("uint8")); d = ImageDraw.Draw(im)
        for x, t in ((14, "Walking"), (634, "Face"), (1054, "Sitting")): d.text((x, 12), t, font=F(22), fill=(30, 34, 38))
        fr.append(im)
    save(fr, "diprotodon_v2")

def plug():
    m = beast(); st = lambda c: (lambda x, y, z: A(*c) * (.8 + .3 * noise(x, y, z, 2) - .22 * ((np.floor(y) % 16 < 1) | (np.floor(x + 800) % 16 < 1)))[..., None]); rock, dirt = st((132, 130, 128)), flat((126, 146, 82), .2)
    wall = [cube(-32, 0, 48, -16, 6, 32, rock), cube(32, 0, 48, -16, 6, 32, rock), cube(0, 32, 48, -16, 6, 32, rock)]; floor = [cube(0, -3, 0, -16, 64, 96, dirt)]; dark = [cube(0, 0, 32, -46, -45, 32, flat((26, 24, 24)))]
    g, sh, tr = flat((92, 138, 78)), flat((52, 128, 132)), flat((66, 62, 128)); z = M(); z.bone("b", None, (0, 0, 0), [cube(0, 12, 24, -2, 2, 8, sh), cube(-2, 0, 12, -2, 2, 4, tr), cube(2, 0, 12, -2, 2, 4, tr)]); z.bone("h", "b", (0, 24, 0), [cube(0, 24, 32, -4, 4, 8, g), cube(-2, 27, 29, -4.3, -4, 2, flat(EYE)), cube(2, 27, 29, -4.3, -4, 2, flat(EYE))]); z.bone("a", "b", (0, 22, 0), [cube(-6, 12, 24, -2, 2, 4, g), cube(6, 12, 24, -2, 2, 4, g)])
    fr = []; N = 36
    for f in range(N):
        u = f / N; P = walk(0); 
        for k in list(P):
            if k[0] in "FH" and k[1] in "LR": P[k] = ((0, 0, 0), (0, 0, 0))
        brace = min(1, u / .3); hit = max(0, 1 - abs(u - .5) / .07); back = 5.5 * hit - 1.6 * max(0, 1 - abs(u - .4) / .08); shake = .5 * math.sin(u * 60) * (.25 < u < .42)
        P["body"] = ((5 * brace, 0, shake * 2), (shake, -1.2 * brace, back)); P["rump"] = ((0, 0, 0), (0, 0, 1.2 * hit)); P["tail"] = ((70 * hit + 8, 0, 14 * math.sin(u * 12.6)), (0, 0, 0))
        for n in ("HL", "HR", "FL", "FR"): P[n] = ((-back * 3, 0, 0), (0, 1.2 * brace, 0))
        if u < .5: zz, zy, rx = 53 - 23 * min(1, u / .28), 0, 0
        else: q = (u - .5) / .5; zz, zy, rx = 30 + 26 * min(1, q * 1.7), 60 * q * max(0, .62 - q) * 2, 80 * min(1, q * 2.2)
        im, zb = panel(900, 560, (176, 196, 206)); it = [(np.eye(3), np.zeros(3), wall + floor + dark)] + items(m, P, at=(0, 0, -5))
        step = 26 * math.sin(u * 44) if u < .28 else 0; it += items(z, {"b": ((rx, 0, 0), (0, 0, 0)), "a": ((-(-90 + 14 * math.sin(u * 50)), 0, 0), (0, 0, 0))}, at=(1, zy, zz))
        draw(im, zb, it, 330, 450, 8.6, 42, 16); im = Image.fromarray(im.astype("uint8")); d = ImageDraw.Draw(im); d.text((14, 12), "The plug", font=F(22), fill=(30, 34, 38)); fr.append(im)
    save(fr, "diprotodon_plug", 55)
def grounded(m, P, at=(0, 0, 0), k=1.0, head=1.0):
    HD = {"head", "jaw", "nose", "lip1", "lip2", "tipR", "tipL", "earR", "earL"}; Rh, th = m.xf("head", P); piv = Rh @ m.b["head"][1] + th; r = []
    for n, (_, _, c) in m.b.items():
        R, t = m.xf(n, P); h = head if n in HD else 1; r.append((R * h * k, ((t - piv) * h + piv) * k, c))
    lo = min((R @ (c[0] + c[1] * A(i, j, l)) + t)[1] for R, t, cs in r for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1))
    return [(R, t + A(at[0], at[1] - lo, at[2]), c) for R, t, c in r]

def soul():
    m = beast(); fr = []; N = 40; z = (0, 0, 0); ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, t)))
    mud = [cube(0, -1.5, .4, -26, 26, 44, flat((104, 80, 62), .3)), cube(0, -1.5, .3, -20, 20, 56, flat((104, 80, 62), .3))]
    bark = lambda x, y, zz: A(112, 86, 56) * (.72 + .4 * noise(x * 3, y / 5, zz * 3))[..., None]; tree = [cube(0, 0, 60, 19.5, 35.5, 16, bark)]; leaf = [cube(0, 0, .6, 0, 2, 2, flat((92, 132, 62)))]; drop = [cube(0, 0, .9, 0, .9, .9, flat((214, 226, 230)))]
    hd = lambda n: n in ("neck", "head", "jaw", "nose") or n[:3] in ("ear", "lip", "tip"); I = np.eye(3)
    for f in range(N):
        u = f / N; w = 2 * math.pi * u; s = math.sin
        a, za = panel(500, 400, (176, 196, 206), (150, 158, 104), 190); P = {"body": ((0, 0, 180 + 17 * s(2 * w)), z), "neck": ((14, 8 * s(2 * w), 0), z), "head": ((16, 10 * s(2 * w + .5), 0), z)}; sway(P, u, 1.2)
        for i, n in enumerate(("FL", "FR", "HL", "HR")): P[n] = ((14 * s(3 * w + i * 1.7) + (-18 if n[0] == "F" else 18), 0, 7 * s(2 * w + i)), z); P[n + "2"] = (((58 if n[0] == "F" else -46) + 16 * s(3 * w + i * 1.7 + .8), 0, 0), z); P[n + "3"] = ((-24, 0, 0), z)
        draw(a, za, [(I, A(0, 0, 0), mud)] + grounded(m, P), 292, 318, 7, 128, 20)
        b, zb = panel(500, 400, (176, 196, 206), (150, 158, 104), 250); q = ease((u - .14) / .46); tuck = ease(u / .14) * (1 - ease((u - .56) / .1)); dz = ease((u - .6) / .12)
        base = walk(.1) if u < .14 else sit(u); P = {}
        for n in m.b:
            r0, m0 = walk(.1).get(n, (z, z)); r1, m1 = sit(u).get(n, (z, z)); P[n] = (tuple(x * (1 - dz) + y * dz for x, y in zip(r0, r1)), tuple(x * (1 - dz) + y * dz for x, y in zip(m0, m1)))
        fold = lambda n, x: P.__setitem__(n, ((P[n][0][0] * (1 - tuck) + x * tuck,) + P[n][0][1:], P[n][1])); [fold(n, v) for n, v in (("neck", -42), ("head", -40), ("FL", 50), ("FR", 50), ("FL2", 60), ("FR2", 60), ("HL", 62), ("HR", 62), ("HL2", -70), ("HR2", -70))]
        P["body"] = ((P["body"][0][0] - 360 * q, 0, 0), P["body"][1]); 
        if dz > .5: P["head"] = ((P["head"][0][0], 16 * s(3 * w), 16 * math.cos(3 * w)), z)
        draw(b, zb, grounded(m, P, (0, 0, 14 - 24 * q), .55, 1.25), 262, 330, 9, 118, 9)
        c, zc = panel(500, 400, (205, 214, 216)); up = ease(u / .42) * (1 - ease((u - .46) / .05)); sn = max(0, 1 - abs(u - .53) / .07); P = {"neck": ((14 * up - 16 * sn, 0, 0), z), "head": ((20 * up - 22 * sn, 0, 3 * s(30 * u) * up), z)}; sway(P, u, .6); ring = math.exp(-max(0, u - .55) * 7) * s((u - .55) * 70) * (u > .55)
        P["lip1"] = ((-6 * up + 34 * sn + 14 * ring, 0, 0), z); P["lip2"] = ((-10 * up + 40 * sn + 20 * ring, 0, 0), z)
        for n, g in (("R", 1), ("L", -1)): P["tip" + n] = ((34 * sn + 26 * ring, 0, g * (4 + 18 * sn)), z); P["ear" + n] = ((0, 0, g * (22 + 34 * sn)), z)
        it = items(m, P, hd); rng = np.random.default_rng(4); v = u - .5
        if 0 < v < .3: it += [(I, A(x * 26 * v, 20 + y * 20 * v - 90 * v * v, -41 - zz * 70 * v), drop) for x, y, zz in rng.uniform((-1, -.6, .3), (1, 1.2, 1), (26, 3))]
        draw(c, zc, it, 405, 405, 9.6, 132, 6)
        d, zd = panel(500, 400, (176, 196, 206), (150, 158, 104), 270); P = walk(0)
        for n in ("FL", "FR", "HL", "HR"): P[n] = ((0, 0, 0), z); P[n + "2"] = P[n + "3"] = (z, z)
        rb = s(4 * w); P["body"] = ((4 + 2 * rb, 0, 3 * math.cos(4 * w)), (1.8 * math.cos(4 * w), 0, .6)); P["rump"] = ((0, 7 * math.cos(4 * w), 0), z); P["neck"] = ((13, 0, 0), z); P["head"] = ((17, 0, 7 * math.cos(4 * w)), z); sway(P, u, 1.3)
        for n in ("HL", "HR"): P[n] = ((0, 0, -3 * math.cos(4 * w)), z)
        it = [(I, z, tree)] + grounded(m, P); rng = np.random.default_rng(9); it += [(rot(0, 90 * a0, 25), A(x, 58 - ((u + a0) % 1) * 58, 14 - 26 * zz), leaf) for x, zz, a0 in rng.uniform((-14, 0, 0), (14, 1, 1), (9, 3))]
        draw(d, zd, it, 292, 352, 7.2, 112, 10)
        im = Image.fromarray(np.concatenate([np.concatenate([a, b], 1), np.concatenate([c, d], 1)]).astype("uint8")); t = ImageDraw.Draw(im)
        for (x, y), k in zip(((12, 10), (512, 10), (12, 410), (512, 410)), ("Mud bath", "Calf: somersault, then dizzy", "The sneeze", "Rump scratch")): t.text((x, y), k, font=F(21), fill=(30, 34, 38))
        t.line((500, 0, 500, 800), fill="white", width=3); t.line((0, 400, 1000, 400), fill="white", width=3); fr.append(im)
    save(fr, "diprotodon_soul", 60)
if __name__ == "__main__":
    a = sys.argv[1:] or ["look", "plug"]; [globals()[k]() for k in a]
