"""Paint and shapes for a new model. A material knows the box it is on, so it shades itself: lighter above, seams at the joints, a pale tip where a horn ends.
    shell(R) insects and scorpions · scales(R) · fur(R) · feathers(R) · horn(R) claws, spikes, beaks · wing(R, vein) · eye(R) · plain(R)
R is a row of tones from dark to light: tones("5c8c2a") makes one out of a single colour. A material can be mixed with your own: any f(x, y, z) -> colours works too.
    box(x, y0, y1, z0, z1, width, material) · drum(...) a round slice of body · limb(...) a tapering leg, neck, horn or tail"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "megafauna" / "source"))
from kit import *
import kit
# drawing with holes, and patterns ----------------------------------------------------------------------------------------
class Paint:
    """a paint with its own density: `res` texels for each unit"""
    def __init__(s, f, res): s.f, s.res = f, res
    def __call__(s, *p): return s.f(*p)
def faces(c):
    a, s, f, cache = c; q = getattr(f, "res", 1)
    if not cache:
        for ax in range(3):
            i, j = [k for k in range(3) if k != ax]; ni, nj = max(1, round(s[i] * q)), max(1, round(s[j] * q)); U, W = np.meshgrid((np.arange(ni) + .5) / ni, (np.arange(nj) + .5) / nj, indexing="ij")
            for sg in (0, 1):
                p = [None] * 3; p[ax] = np.full(U.shape, a[ax] + s[ax] * sg + (-.01 if sg else .01)); p[i] = a[i] + U * s[i]; p[j] = a[j] + W * s[j]; cache[ax, sg] = (i, j, ni, nj, np.asarray(f(*p), float).copy())
    return cache
def draw(im, zb, items, cx, cy, sc, yaw, pitch):
    """as the shared one, and texels without colour are holes"""
    V = rot(pitch, 0, 0) @ rot(0, yaw, 0); L = A(-.4, .8, .5); L /= np.linalg.norm(L); H, W = zb.shape
    for R, t, cubes in items:
        Q = V @ R; T = V @ t
        for c in cubes:
            for (ax, sg), (i, j, ni, nj, tex) in D.faces(c).items():
                n = Q[:, ax] / np.linalg.norm(Q[:, ax]) * (1 if sg else -1)
                if n[2] <= .02: continue
                o = c[0].copy(); o[ax] += c[1][ax] * sg; O = Q @ o + T; a = Q[:, i] * c[1][i] * sc; b = Q[:, j] * c[1][j] * sc; ox, oy = cx + O[0] * sc, cy - O[1] * sc
                a2, b2 = (a[0], -a[1]), (b[0], -b[1]); xs = [ox, ox + a2[0], ox + b2[0], ox + a2[0] + b2[0]]; ys = [oy, oy + a2[1], oy + b2[1], oy + a2[1] + b2[1]]
                x0, x1, y0, y1 = max(0, int(min(xs))), min(W, int(max(xs)) + 2), max(0, int(min(ys))), min(H, int(max(ys)) + 2); E = a2[0] * b2[1] - a2[1] * b2[0]
                if x0 >= x1 or y0 >= y1 or abs(E) < 1e-6: continue
                X, Y = np.meshgrid(np.arange(x0, x1) + .5 - ox, np.arange(y0, y1) + .5 - oy); u = (X * b2[1] - Y * b2[0]) / E; v = (Y * a2[0] - X * a2[1]) / E
                d = O[2] * sc + u * a[2] + v * b[2]; k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1) & (d > zb[y0:y1, x0:x1])
                if not k.any(): continue
                col = tex[(u[k] * ni).astype(int), (v[k] * nj).astype(int)]; ok = ~np.isnan(col[:, 0]); k[k] = ok
                zb[y0:y1, x0:x1][k] = d[k]; l = .6 + .46 * max(0, float(n @ L)); im[y0:y1, x0:x1][k] = np.clip(col[ok] * l, 0, 255)
D.faces = kit.faces = faces
D.draw = draw
NOT = np.array([np.nan] * 3)
def flat_ax(*p): return next((i for i, q in enumerate(p) if np.ptp(q) < 1e-6 and q.size > 1), 0)
def lay(x, y, z, slope=.7):
    """across and along, for things that lie from head to tail and from back to belly"""
    ax = flat_ax(x, y, z); s, c = math.sin(slope), math.cos(slope)
    return (z * c + y * s, z * s - y * c) if ax == 0 else (x, z + 0 * x) if ax == 1 else (x, -y)
def cells(u, v, W, L, point=.5, sharp=1.6):
    """which feather a texel belongs to: row, column, across -1..1, along 0..1 (over 1: the bare root of the next one), how near the edge"""
    row = np.floor(v / L); q = v / L - row; off = lambda r_: np.mod(r_, 2) * W / 2; a = np.mod((u + off(row)) / W, 1) * 2 - 1; lim = 1 - point * np.abs(a) ** sharp; un = q > lim; r2 = np.where(un, row + 1, row); a2 = np.mod((u + off(r2)) / W, 1) * 2 - 1; q2 = np.where(un, q - 1, q)
    return r2, np.floor((u + off(r2)) / W), a2, q2, np.where(un, -1.0, (lim - q)), un
def plumage(R, tone, W=7, L=9, slope=.7, amp=.09, rim=1.24, seed=0, point=.5, res=1, extra=None):
    """overlapping feathers: each has its own tone, a pale shaft, barbs, a light edge, and throws a shadow on the next"""
    def f(x, y, z):
        u, v = lay(x, y, z, slope); v = v ; r_, c_, a, q, e, un = cells(u, v, W, L, point); h = noise(r_, c_, 0 * r_ + seed)
        t = tone(x, y, z) + (h - .5) * amp + .1 * np.clip(q, 0, 1) + (noise(x, y, z) - .5) * .03; c = ramp(R, np.clip(t, 0, .99)); k = np.ones(x.shape)
        k = np.where((np.abs(a) < 1.1 / W) & (q > .15) & (q < .75), 1.09, k); k = np.where(np.mod(np.floor(np.abs(a) * W / 2 + q * L), 3) == 0, k * .965, k); k = np.where(~un & (e < 1.5 / L), k * rim, k); k = np.where(un & (q > -.24), k * .7, k); k = np.where(q < .16, k * .84, k); c = np.clip(c * k[..., None], 0, 255)
        return extra(x, y, z, c, h, q, un) if extra else c
    return Paint(f, res)
def plate(R, tone, x0, y1, l, w, ax=0, W=7, L=9, tip=None, seed=0, res=1, rim=1.3, dim=.58):
    """a hanging plate of feathers with a scalloped lower edge. ax: 0 hangs at a side (across = z), 2 hangs in front (across = x); x0: middle across; y1: top"""
    n = max(1, round(l / L)); L = l / n
    def f(x, y, z):
        u = (z if ax == 0 else x) - x0 + w / 2 + (W / 2 if n % 2 == 0 else 0); v = y1 - y; r_, c_, a, q, e, un = cells(u, v, W, L, .62, 1.7); h = noise(r_, c_, 0 * r_ + seed); t = tone(x, y, z) + (h - .5) * .1 + .16 * np.clip(q, 0, 1); c = ramp(R, np.clip(t, 0, .99)); k = np.ones(x.shape)
        k = np.where((np.abs(a) < 1.1 / W) & (q > .15) & (q < .8), 1.1, k); k = np.where(np.mod(np.floor(np.abs(a) * W / 2 + q * L), 3) == 0, k * .965, k); k = np.where(~un & (e < 1.5 / L), k * rim, k); k = np.where(un & (q > -.24), k * dim, k)
        if tip is not None: g = (np.clip((q - .1) / .8, 0, 1) * .8 * (r_ == n - 1) * (.5 + h))[..., None]; g = np.clip(g, 0, .85); c = c * (1 - g) + ramp(tip, .25 + .6 * h) * g
        c = np.clip(c * k[..., None], 0, 255); return put(c, r_ >= n, NOT)
    return Paint(f, res)
def quill(R, tip, y0, l, x0, w, ax=0, along=1, bands=((.55, .63),), root=None, seed=0, res=1, notch=True):
    """one long feather, whole: shaft, barbs, bands, a dark end with a pale edge, and a rounded, slightly torn outline. along: 1 hangs from y0, 2 goes back from z0 = y0"""
    def f(x, y, z):
        v = ((y0 - y) if along == 1 else (z - y0)) / l; a = ((z if ax == 0 else x) - x0) / (w / 2); h = noise(np.floor(v * l), np.sign(a), 0 * a + seed); lim = np.where(v > .8, np.sqrt(np.clip(1 - ((v - .8) / .2) ** 2, 0, 1)), 1.0) * np.where(v < .12, .55 + 3.6 * v, 1)
        c = ramp(R, np.clip(.22 + .5 * v + (h - .5) * .16 - .12 * np.abs(a), 0, .99))
        if root is not None: c = put(c, v < .2 + .07 * h, ramp(root, .4 + .3 * h))
        for a0, a1 in bands: c = put(c, (v > a0 + .03 * np.abs(a)) & (v < a1 + .03 * np.abs(a)), ramp(tip, .3 + .5 * h))
        c = put(c, v > .8 - .06 * np.abs(a), ramp(tip, .15 + .5 * h)); k = np.where(np.mod(np.floor(v * l + np.abs(a) * w / 2), 3) == 0, .92, 1.0); k = np.where(np.abs(a) > lim - 2.2 / w, k * 1.14, k); c = put(c, np.abs(a) < 1.1 / w, ramp(R, .97 + 0 * a) * .95); c = np.clip(c * k[..., None], 0, 255)
        torn = notch & (np.abs(a) > .45) & (noise(np.floor(v * l / 2), np.sign(a), 0 * a + seed + 3) > .93) & (v > .3); return put(c, (np.abs(a) > lim) | torn, NOT)
    return Paint(f, res)
def hide(R, tone, W=4.2, L=3.6, slope=.35, amp=.16, big=.28, res=1, seed=0, seam=.74, extra=None):
    """scales: small ones in rows with dark seams, here and there a large round one; light catches the upper edge"""
    def f(x, y, z):
        u, v = lay(x, y, z, slope); row = np.floor(v / L); uu = u + np.mod(row, 2) * W / 2; col = np.floor(uu / W); a = np.mod(uu / W, 1) * 2 - 1; b = np.mod(v / L, 1) * 2 - 1; h = noise(row, col, 0 * row + seed); d = np.abs(a) ** 2.4 + np.abs(b) ** 2.4; t = tone(x, y, z) + (h - .5) * amp; k = np.where(d > 1.05, seam, np.where((b < -.25) & (d < .8), 1.1, 1.0))
        G = 11; gu, gv = np.floor(u / G), np.floor(v / G); hh = noise(gu, gv, 0 * gu + seed + 5); cu, cv = (gu + .3 + .4 * noise(gu, gv, 0 * gu + 1)) * G, (gv + .3 + .4 * noise(gu, gv, 0 * gu + 2)) * G; dd = np.hypot(u - cu, v - cv); rr = 2.1 + 1.5 * noise(gu, gv, 0 * gu + 3); on = hh < big
        k = np.where(on & (dd < rr), np.where(v < cv - .3 * rr, 1.2, 1.04), np.where(on & (dd < rr + .9), .7, k)); t = np.where(on & (dd < rr), tone(x, y, z) + .08, t); c = np.clip(ramp(R, np.clip(t, 0, .99)) * k[..., None], 0, 255)
        return extra(x, y, z, c, h, k) if extra else c
    return Paint(f, res)
def horn(R, i, n, seed=0, res=1.5, worn=.75):
    """claw: dark root, growth lines along it, one lit ridge, a worn pale point"""
    def f(x, y, z):
        q = (i + .5) / n; h = noise(np.floor(y * 1.6), np.floor(x * 1.6), 0 * x + seed); c = ramp(R, np.clip(.16 + .54 * q ** 1.5 + .34 * (h - .5) + .1 * (noise(x, y, z) - .5), 0, .99)); k = np.where(noise(np.floor(z * 1.2), 0 * x, 0 * x + seed + i) > .82, .8, 1.0); return np.clip(put(c, (q > worn) & (h > .35), ramp(R, .97 + 0 * x)) * k[..., None], 0, 255)
    return Paint(f, res)
# colours -------------------------------------------------------------------------------------------------------------------
def tones(c, n=8, lo=.5, hi=1.42):
    """dark to light out of one colour; the dark end a little cooler, the light end a little warmer. Near black gets some light, or nothing of its shape is seen"""
    c = hexs(c)[0] if isinstance(c, str) else A(*c).astype(float); t = np.linspace(0, 1, n)[:, None]; k = lo + (hi - lo) * t; return np.clip(c * k + (t - .45) * A(16, 9, -12) + 34 * t * max(0, 1 - c.mean() / 90), 0, 255)
def dim(R, k=.7): return np.clip(np.asarray(R, float) * k, 0, 255)
def mixed(R, Q, k=.5): return np.asarray(R, float) * (1 - k) + np.asarray(Q, float) * k
class Look(dict):
    """K.main is the row of tones of that colour"""
    def __getattr__(s, k):
        if k not in s: raise AttributeError(f"no colour '{k}' in this look; there are: {', '.join(s)}")
        return tones(s[k]) if isinstance(s[k], str) else s[k]
# materials ---------------------------------------------------------------------------------------------------------------
class Mat:
    """f(p, q, s): p where the texel is, q the same from 0 to 1 inside its box, s the box: size, long axis, whether the far end is the high one"""
    def __init__(s, f, res=2): s.f, s.res = f, res
    def bind(s, lo, size, pivot):
        ax = int(np.argmax(size)); far = lo[ax] + size[ax] / 2 >= pivot[ax]; S = dict(size=size, ax=ax, far=far, piv=pivot)
        def g(x, y, z): p = (x, y, z); q = [np.clip((p[i] - lo[i]) / size[i], 0, 1) for i in range(3)]; return s.f(p, q, S)
        return Paint(g, s.res)
def run(m, a, k):
    """one piece of a chain: the material goes on from where the last piece ended"""
    return Mat(lambda p, q, s: m.f(p, [q[0], 1 - a - k * (1 - q[1]), q[2]], {**s, "ax": 1, "far": False, "size": s["size"] * A(1, 1 / k, 1)}), m.res) if isinstance(m, Mat) else m
def along(q, s): a = q[s["ax"]]; return a if s["far"] else 1 - a
def plain(R, lo=.2, hi=.75, res=2): return Mat(lambda p, q, s: ramp(R, np.clip(lo + (hi - lo) * q[1] + .14 * (noise(*p, .5) - .5), 0, .99)), res)
def shell(R, under=None, spots=None, bands=0, gloss=1.0, res=2):
    """horny skin of an insect: dark seam at both ends, a line of light near the top. under: tones below; spots: tones of the freckles; bands: how many dark rings"""
    def f(p, q, s):
        a = along(q, s); L = s["size"][s["ax"]]; u = [i for i in (0, 2) if i != s["ax"]][0]; h = noise(*p, 2); t = .16 + .5 * q[1] + .14 * (h - .5) + .1 * (noise(*p, .5) - .5); c = ramp(R, np.clip(t, 0, .99))
        if under is not None: c = put(c, q[1] < .2 + .1 * h, ramp(under, np.clip(.3 + .4 * h, 0, .99)))
        if spots is not None: c = put(c, (noise(*p, 1.5) > .93) & (q[1] > .3), ramp(spots, np.clip(.3 + .5 * h, 0, .99)))
        k = np.ones(h.shape); k = np.where((q[1] > .74) & (q[1] < .9) | (q[1] > .98) & (np.abs(q[u] - .5) < .16), 1 + .2 * gloss, k); k = np.where(a * L < min(.9, L * .16), .62, k); k = np.where((1 - a) * L < min(.6, L * .1), .8, k)
        if bands: k = np.where(np.mod(a * bands, 1) < .16, k * .7, k)
        return np.clip(c * k[..., None], 0, 255)
    return Mat(f, res)
def fur(R, under=None, back=None, n=4, res=1.5):
    def f(p, q, s):
        h = hair(p[0] * 1.5, p[1] * 1.5, p[2] * 1.5, 2 if s["ax"] == 2 else 1, n); c = ramp(R, np.clip(.16 + .55 * q[1] + .24 * (h - .5) + .1 * (noise(*p) - .5), 0, .99))
        if under is not None: c = put(c, q[1] < .16 + .16 * h, ramp(under, np.clip(.3 + .5 * h, 0, .99)))
        if back is not None: c = put(c, q[1] > .86 - .1 * h, ramp(back, np.clip(.2 + .5 * h, 0, .99)))
        return c
    return Mat(f, res)
def feathers(R, W=4, L=5, lo=.2, hi=.8, res=2, **k): return Mat(lambda p, q, s: plumage(R, lambda *_: lo + (hi - lo) * q[1], W, L, **k)(*p), res)
def scales(R, W=3, L=2.6, lo=.2, hi=.8, big=.2, res=2, **k): return Mat(lambda p, q, s: hide(R, lambda *_: lo + (hi - lo) * q[1], W, L, big=big, **k)(*p), res)
def horn(R, tip=None, rings=0, res=2):
    """dark at the root, pale at the far end from the joint"""
    def f(p, q, s):
        a = along(q, s); h = noise(*p, .5); c = ramp(R, np.clip(.08 + .8 * a + .22 * (h - .5) + .1 * (q[1] - .5), 0, .99))
        if tip is not None: c = put(c, a > .8 + .1 * (h - .5), ramp(tip, np.clip(.4 + .5 * h, 0, .99)))
        return np.clip(c * np.where((rings > 0) & (np.mod(a * max(rings, 1), 1) < .2), .74, 1)[..., None], 0, 255)
    return Mat(f, res)
def wing(R, vein, spot=None, torn=.0, pointed=.5, res=2):
    """a thin box becomes a leaf-shaped, veined skin; what lies outside the leaf is a hole. The eye-spot is optional"""
    def f(p, q, s):
        a = along(q, s); u = [i for i in range(3) if i not in (s["ax"], int(np.argmin(s["size"])))][0]; b = q[u] * 2 - 1; W, L = s["size"][u], s["size"][s["ax"]]; lim = np.where(a < .55, .62 + .7 * a, np.sqrt(np.clip(1 - ((a - .55) / .46) ** (2 + 2 * (1 - pointed)), 0, 1))); lim = np.clip(lim, 0, 1); h = noise(*p, .5)
        v = np.abs(np.mod(b / np.maximum(lim, .1) * 2.2 + .5, 1) - .5) < .5 / W * 1.5; v |= (np.mod(a * L + np.abs(b) * 5 * (np.floor(b * 2.2) % 2), 6.5) < .5) & (np.abs(b) > .3); v |= np.abs(b) > lim - 1.1 / W; c = put(ramp(R, np.clip(.3 + .4 * a + .24 * (h - .5), 0, .99)), v, ramp(vein, np.clip(.3 + .4 * h, 0, .99)))
        if spot is not None: d = np.hypot(b * W / 2, (a - .68) * L) / (W * .3); c = put(put(put(c, d < 1, ramp(spot, .55 + 0 * d)), d < .72, ramp(spot, .1 + 0 * d) * .4), (d < .3), ramp(spot, .95 + 0 * d))
        return put(c, (np.abs(b) > lim) | ((torn > 0) & (a > .5) & (np.abs(b) > lim * (1 - torn * noise(p[0] * 0, p[1] * 0, p[2], .4)))), NOT)
    return Mat(f, res)
def eye(R, pupil=(14, 10, 12), size=.3, facets=True, res=3):
    def f(p, q, s):
        """a many-faceted eye: darker below, with fine bands; the pupil looks out of every side"""
        i = flat_ax(*p); u, w = [k for k in range(3) if k != i]; sx, sy = s["size"][u], s["size"][w]; m = min(sx, sy); d = np.hypot((q[u] - .5) * sx, (q[w] - .5) * sy) / m; c = ramp(R, np.clip(.2 + .65 * q[1] + (.16 * (noise(*p, .67) - .5) - .16 * (np.mod(q[1] * 6 + .5 * q[2], 1) < .3) if facets else 0), 0, .99)); c = put(c, (d < size) & (i != 1), A(*pupil)); v = 1 if 1 in (u, w) else w; o = u if v == w else w
        return put(c, (i != 1) & (np.hypot((q[o] - .36) * s["size"][o], (q[v] - .7) * s["size"][v]) < .13 * m), A(255, 252, 240))
    return Mat(f, res)
# shapes ------------------------------------------------------------------------------------------------------------------
def box(x, y0, y1, z0, z1, w, mat): return cube(x, y0, y1, z0, z1, w, mat)
def flat(c):
    """boxes may come one by one or in lists of lists"""
    return [q for d in c for q in flat(d)] if isinstance(c[0], list) else [c]
def pair(*boxes):
    """each box and its mirror image, one after the other"""
    return [q for c in boxes for d in flat(c) for q in (d, [np.array([-d[0][0] - d[1][0], *d[0][1:]], float), np.asarray(d[1], float), d[2], {k: (np.array([-v[0][0] - v[1][0], *v[0][1:]]), v[1]) for k, v in (d[3] or {}).items()}])]
def whole(cubes):
    """the paint takes several boxes as one thing: one shine, one belly, seams only at the two ends"""
    lo = np.min([c[0] for c in cubes], 0); W = (lo, np.max([np.asarray(c[0]) + c[1] for c in cubes], 0) - lo); return [[*c[:3], {"whole": W}] for c in cubes]
def drum(z0, z1, y, w, h, mat, x=0, soft=.17):
    """a round slice of body lying along z: three crossed boxes"""
    b = lambda kw, kh, e: cube(x, y - h * kh / 2, y + h * kh / 2, z0 + e, z1 - e, w * kw, mat); return whole([b(1, 1 - 2.4 * soft, .0), b(1 - 2.4 * soft, 1, .02), b(1 - soft, 1 - soft, .04)])
def ball(x, y, z, w, h, d, mat, soft=.2):
    """an eye, a joint, a skull: round on every side"""
    k = 1 - 2 * soft; b = lambda a, e, i: cube(x, y - h * e / 2, y + h * e / 2, z - d * i / 2, z + d * i / 2, w * a, mat); return whole([b(1, k, k), b(k, 1, k), b(k, k, 1), b(1 - soft, 1 - soft, 1 - soft)])
def limb(axis, at, a, b, w0, w1, mat, n=3, flat=1.0, over=.4):
    """n boxes from a to b along 'x', 'y' or 'z', width going from w0 to w1. at: the two other coordinates, in the order x, y, z. flat: second width against the first"""
    i = "xyz".index(axis); j, k = [q for q in range(3) if q != i]; o = []; e = np.linspace(a, b, n + 1); sg = 1 if b > a else -1
    for t in range(n):
        w = w0 + (w1 - w0) * (t + .5) / n; lo, hi = sorted((e[t] - sg * over * (t > 0), e[t + 1])); p, s = [0.] * 3, [0.] * 3; p[i], s[i] = lo, hi - lo; p[j], s[j] = at[0] - w / 2, w; p[k], s[k] = at[1] - w * flat / 2, w * flat; o.append([np.array(p), np.array(s), mat, {}])
    return whole(o)
