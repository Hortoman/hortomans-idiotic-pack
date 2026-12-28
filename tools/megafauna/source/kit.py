"""Shared by every detailed beast: paint, bones, skull under the head, footprint from the sole, camera. Preview only.
Front is -z. A beast is modelled at `den` units per pixel and shrunk in the game with the client scale 1/den."""
import math, os
import numpy as np
from PIL import Image, ImageDraw
import diprotodon_v2 as D
from diprotodon_v2 import A, cube, noise, rot, panel, F, OUT
Z = (0, 0, 0); r = lambda x=0, y=0, z=0: ((x, y, z), Z); I = np.eye(3); SIDES = ((-1, "R"), (1, "L"))

def hexs(*h): return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in h], float)
def ramp(cols, t): return cols[np.clip((np.asarray(t) * len(cols)).astype(int), 0, len(cols) - 1)]
def put(c, where, col): return np.where(where[..., None], col, c)
IVORY = hexs("b49a68", "dcc896", "f0e4c0", "faf3de", "fffdf4"); HORN = hexs("5d4c38", "8a7352", "b49a70", "d6c193", "eee0bb")
MOUTH = hexs("4a1218", "661a20", "85262b", "a33a3c"); TONGUE = hexs("a84a52", "c2636a", "d67d82"); SKIN = hexs("1a1516", "262021", "352c2d", "463b3b"); SOLE = hexs("5a3a36", "6b4640")
BONEC = hexs("8f7d5c", "b5a27c", "cfbf98", "e2d5b3", "efe6cc")
def hair(x, y, z, ax=2, n=4):
    q = [x, y, z]; o = [q[i] for i in range(3) if i != ax]; j = noise(o[0], o[1], o[0] * 0 + 7); s = list(q); s[ax] = np.floor(q[ax] / n + j * 3); return noise(*s)
def fur(R, y0, y1, ax=2, amp=.2, lo=.14, hi=.78, n=4):
    """base coat: darker low, lighter high, hair along one axis"""
    return lambda x, y, z: ramp(R, lo + (hi - lo) * (y - y0) / (y1 - y0) + (hair(x, y, z, ax, n) - .5) * amp + (noise(x, y, z) - .5) * .1)
def of(R, lo=.2, hi=.9, k=1): return lambda x, y, z: ramp(R, lo + (hi - lo) * noise(x, y, z, k))
def ivory(y0, y1): return lambda x, y, z: ramp(IVORY, np.clip((y - y0) / (y1 - y0), 0, .99) * .8 + .2 * noise(x, y, z))
def solid(*c): return lambda x, y, z: np.broadcast_to(A(*c), x.shape + (3,)).copy()
def bonec(x, y, z): return put(ramp(BONEC, .45 + .4 * noise(x, y, z, 2) + .16 * (noise(x, y, z) - .5)), noise(x, y, z) > .95, ramp(BONEC, .05 + 0 * x))
HOLE = solid(34, 24, 20)

def faces(c):
    a, s, f, cache = c
    if not cache:
        for ax in range(3):
            i, j = [k for k in range(3) if k != ax]; ni, nj = max(1, round(s[i])), max(1, round(s[j])); U, V = np.meshgrid((np.arange(ni) + .5) / ni, (np.arange(nj) + .5) / nj, indexing="ij")
            for sg in (0, 1):
                p = [None] * 3; p[ax] = np.full(U.shape, a[ax] + s[ax] * sg + (-.01 if sg else .01)); p[i] = a[i] + U * s[i]; p[j] = a[j] + V * s[j]; t = np.asarray(f(*p), float).copy()
                if ni > 5: t[0] *= .9; t[-1] *= .9
                if nj > 5: t[:, 0] *= .9; t[:, -1] *= .94
                cache[ax, sg] = (i, j, ni, nj, t)
    return cache
D.faces = faces
def bar(x0, x1, y0, y1, z0, z1, f): return [A(x0, y0, z0), A(x1 - x0, y1 - y0, z1 - z0), f, {}]
def mir(k, x0, x1): return (x0, x1) if k > 0 else (-x1, -x0)
def both(x0, x1, y0, y1, z0, z1, f): return [bar(*mir(k, x0, x1), y0, y1, z0, z1, f) for k in (-1, 1)]
def slab(z0, z1, w, lo, hi, f, c=1.0):
    """a slice of a round body: four boxes, `c` = how much the corners are cut"""
    a, b = 4 * c, 5 * c; return [cube(0, lo + a, hi - b, z0, z1, w, f), cube(0, hi - b, hi - 2 * c, z0, z1, w - 3 * c, f), cube(0, hi - 2 * c, hi, z0, z1, w - 8 * c, f), cube(0, lo, lo + a, z0, z1, w - 5 * c, f)]

class M(D.M):
    def __init__(s, name, den=2): super().__init__(); s.name, s.den, s.rest, s.bones, s.teeth = name, den, {}, {}, {}
    def bone(s, n, par, piv, cubes, rest=Z, skull=(), teeth=()):
        """`skull` lies under the flesh; `teeth` are the same boxes in the head and in the bare skull"""
        super().bone(n, par, piv, list(cubes) + list(teeth)); s.rest[n] = rest
        if skull or teeth: s.bones[n] = list(skull); s.teeth[n] = list(teeth)
    def xf(s, n, P):
        R, t = np.eye(3), np.zeros(3)
        while n: par, p, _ = s.b[n]; q, m = P.get(n, (Z, Z)); Q = rot(*(q[i] + s.rest[n][i] for i in range(3))); t = Q @ (t - p) + p + A(*m); R = Q @ R; n = par
        return R, t
    def skull(s, P): return [(*s.xf(n, P), s.bones[n] + s.teeth[n]) for n in s.bones]
    def under(s, *roots):
        def ok(n):
            while n: 
                if n in roots: return True
                n = s.b[n][0]
            return False
        return ok
    def fits(s):
        """share of the skull that is really inside the head, at rest"""
        fl = [(R.T, t, c[0], c[0] + c[1]) for R, t, cs in D.items(s, {}) for c in cs]; inn = tot = 0; out = []
        for n, cs in s.bones.items():
            R, t = s.xf(n, {})
            for c in cs:
                g = np.stack(np.meshgrid(*[np.linspace(c[0][i] + .1, c[0][i] + c[1][i] - .1, max(2, round(c[1][i]))) for i in range(3)], indexing="ij"), -1).reshape(-1, 3) @ R.T + t; ok = np.zeros(len(g), bool)
                for Ri, ti, a, b in fl: q = (g - ti) @ Ri.T; ok |= ((q > a - .06) & (q < b + .06)).all(1)
                inn += ok.sum(); tot += len(g)
                if ok.mean() < .97: out.append((n, [round(float(v), 1) for v in (*c[0], *(c[0] + c[1]))], round(float(ok.mean()), 2)))
        return inn / max(tot, 1), out
    def stats(s):
        cs = [c for _, _, c in s.b.values()]; n = sum(map(len, cs)); area = sum(2 * (math.ceil(a) * math.ceil(b) + math.ceil(a) * math.ceil(d) + math.ceil(b) * math.ceil(d)) for q in cs for a, b, d in (c[1] for c in q)); return f"{s.name}: {n} cubes, {len(s.b)} bones, {area} texels, skull {sum(len(v) for v in s.bones.values())} + {sum(len(v) for v in s.teeth.values())} teeth"
    def sole(s, bone, W=300, H=225, deep=.7):
        """the footprint: every box of this foot that touches the ground, pressed with round edges, in one patch of soil. The bar is half a block"""
        ok = s.under(bone); R0, t0 = s.xf(bone, {}); low = min((R0 @ c[0] + t0)[1] for c in s.b[bone][2]); S = []
        for n, (_, _, cs) in s.b.items():
            if not ok(n): continue
            R, t = s.xf(n, {})
            if R[1, 1] < .95: continue
            for c in cs:
                p = np.array([R @ (c[0] + A(i * c[1][0], 0, j * c[1][2])) + t for i, j in ((0, 0), (1, 0), (0, 1))]); y = p[:, 1].min()
                if y < low + deep and c[1][2] > .5: S.append((p[0][[0, 2]], (p[1] - p[0])[[0, 2]], (p[2] - p[0])[[0, 2]], 1 - (y - low) / deep * .6))
        q = np.array([o + a * i + b * j for o, a, b, _ in S for i in (0, 1) for j in (0, 1)]); lo, hi = q.min(0), q.max(0); px = 3; w, h = W // px, H // px; k = min(w * .8 / (hi[0] - lo[0]), h * .8 / (hi[1] - lo[1]), 3.8); c0 = (lo + hi) / 2
        xx, yy = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5); X, Y = (xx - w / 2) / k + c0[0], (yy - h / 2) / k + c0[1]; d = np.zeros((h, w))
        for o, a, b, v in S:
            if np.hypot(*a) > 4: e_ = min(.32, 1.3 / np.hypot(*b)); o, b = o - b * e_, b * (1 + 2 * e_)
            D_ = a[0] * b[1] - a[1] * b[0]; u = ((X - o[0]) * b[1] - (Y - o[1]) * b[0]) / D_ * 2 - 1; e = ((Y - o[1]) * a[0] - (X - o[0]) * a[1]) / D_ * 2 - 1; d = np.maximum(d, v * np.clip((1 - np.abs(u) ** 2.6 - np.abs(e) ** 2.6) * 5, 0, 1))
        for _ in range(2): p = np.pad(d, 1); d = np.maximum(d * .5, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * d) / 6)
        p = np.pad(d > .12, 2); rim = np.zeros_like(d, bool)
        for i in range(-2, 3):
            for j in range(-2, 3): rim |= p[2 + i:h + 2 + i, 2 + j:w + 2 + j] if i * i + j * j < 6 else False
        g = noise(xx, yy, yy * 0, 1) * .5 + noise(xx, yy, yy * 0, 3) * .3 + noise(xx, yy, yy * 0, 7) * .2; im = ramp(hexs("745a41", "7d6248", "866a4f", "8f7256"), g); sl = np.gradient(d, axis=0) + np.gradient(d, axis=1)
        im = im * np.where(rim & (d < .12), 1.16, 1)[..., None] * (1 - .56 * np.floor(d * 5 + .5) / 5)[..., None] * (1 - np.clip(sl, -.35, .35) * .8)[..., None]; bl = int(16 * s.den / 2 * k); im[h - 5:h - 3, 4:4 + bl] = (238, 226, 200)
        return Image.fromarray(np.clip(im, 0, 255).astype("uint8")).resize((w * px, h * px), Image.NEAREST)

def ground(m, P, at=Z, k=None):
    k = 1 if k is None else k; it = [(R * k, t * k, c) for R, t, c in D.items(m, P)]; lo = min((R @ (c[0] + c[1] * A(i, j, l)) + t)[1] for R, t, cs in it for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1))
    return [(R, t + A(at[0], at[1] - lo, at[2]), c) for R, t, c in it]
SKY, SOIL, WALL = (182, 200, 208), (142, 150, 108), (198, 208, 212)
def shot(items, yaw, pitch, sc, cx, cy, W, H, hz=None, sky=SKY, soil=SOIL, ss=2):
    im, zb = panel(W * ss, H * ss, sky, soil if hz else None, (hz or 0) * ss); D.draw(im, zb, items, cx * ss, cy * ss, sc * ss, yaw, pitch); return Image.fromarray(im.astype("uint8")).resize((W, H), Image.LANCZOS)
def framed(items, yaw, pitch, W, H, pad=.06, **kw):
    """like shot, but finds scale and place by itself"""
    V = rot(pitch, 0, 0) @ rot(0, yaw, 0); p = np.array([V @ (R @ (c[0] + c[1] * A(i, j, l)) + t) for R, t, cs in items for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1)])[:, :2]; lo, hi = p.min(0), p.max(0); s = min(W * (1 - 2 * pad) / (hi[0] - lo[0]), H * (1 - 2 * pad) / (hi[1] - lo[1])); c = (lo + hi) / 2
    return shot(items, yaw, pitch, s, W / 2 - c[0] * s, H / 2 + c[1] * s, W, H, **kw)
def sheet(ims, cols, path):
    w, h = max(i.width for i in ims), max(i.height for i in ims); o = Image.new("RGB", (w * cols, h * -(-len(ims) // cols)), "white"); [o.paste(i, (j % cols * w, j // cols * h)) for j, i in enumerate(ims)]; o.save(path)
def ease(a, b, u): q = min(1, max(0, (u - a) / (b - a))); return q * q * (3 - 2 * q)
def gif(fr, name, ms): fr[0].save(f"{OUT}/{name}.webp", save_all=True, append_images=fr[1:], duration=ms, loop=0, quality=80, method=4)
bark = lambda x, y, z: ramp(hexs("3f2f20", "55402b", "6b5237", "7e6344"), .5 + .5 * (hair(x, y, z, 1, 7) - .5) + .2 * (noise(x, y, z) - .5)); leafc = of(hexs("3f5f2c", "4c7234", "5b853e", "6d984a"), 0, .99, 2); dirt = of(hexs("5d4632", "6b523b", "7a5f45"), 0, .99, 2)
def eye(x0, x1, y0, y1, zf, dep, iris, pup, glint=True):
    """a small eye on the front corner of the head, both sides"""
    m = (x0 + x1) / 2; w = max(.5, (x1 - x0) * .27); return both(x0 - .4, x1 - .3, y0 - .4, y1 + .4, zf + .3, zf + dep, of(SKIN, 0, .3)) + both(x0, x1, y0, y1, zf, zf + dep * .5, solid(*iris)) + both(m - w, m + w, y0 + .2, y1, zf - .15, zf + .1, solid(*pup)) + (both(m + w * .1, m + w, y1 - .8, y1 - .1, zf - .25, zf, solid(255, 252, 240)) if glint else [])
def pads(x, k, y, spec, h=.9):
    """what the animal steps on: (outwards from, to, z from, to)"""
    return [bar(*sorted((x + k * a, x + k * b)), y, y + h, z0, z1, of(SOLE, 0, .99)) for a, b, z0, z1 in spec]
def toes(x, k, spec, zf, R, claw=of(HORN, .3, 1), y=0, h=3):
    """toes along -z: (dx, length, width, claw length). dx counts outwards"""
    o = []
    for dx, l, w, c in spec:
        e = zf - l; o += [cube(x + k * dx, y + .5, y + h, e, zf + .6, w, of(R, .3, 1)), cube(x + k * dx, y + .4, y + h * .72, e - c * .6, e, w * .55, claw), cube(x + k * dx, y, y + h * .4, e - c, e - c * .5, w * .4, claw)]
    return o
def hook(m, n, par, piv, segs, bend, rest, f):
    """a curved claw: segments (length, height, width) along -z, each bent a bit more"""
    x, y, z = piv
    for i, (l, h, w) in enumerate(segs):
        m.bone(f"{n}{i}", par, (x, y, z), [cube(x, y - h / 2, y + h / 2, z - l, z + .8, w, f[i] if isinstance(f, list) else f)], rest if i == 0 else (bend, 0, 0)); par = f"{n}{i}"; z -= l
