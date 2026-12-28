"""Therizinosaurus, king of the forest: model, five shapes, seven coats, female, young, and nine moves. A drawing, never opened in the game.
Uses the shared kit in tools/megafauna/source. Front is -z; 1 block is 32 units.
    uv run --with pillow --with numpy python therizinosaurus.py          -> ../pictures/therizinosaurus.webp
Bedrock files: bedrock.py"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "megafauna" / "source"))
from kit import *
import kit
# paint: feathers, scales, horn, and texels that are holes --------------------------------------------------------------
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
def limb(prof, f, cut=.17):
    """a round limb: slices (y0, y1, middle x, width, z0, z1), two crossed boxes each"""
    o = []
    for y0, y1, x, w, z0, z1 in prof: d = z1 - z0; o += [cube(x, y0, y1, z0, z1, w * (1 - 2 * cut), f), cube(x, y0, y1, z0 + d * cut, z1 - d * cut, w, f)]
    return o
def limbz(prof, f, cut=.17):
    """the same for a limb that lies along z: (z0, z1, middle x, width, y0, y1)"""
    o = []
    for z0, z1, x, w, y0, y1 in prof: h = y1 - y0; o += [cube(x, y0, y1, z0, z1, w * (1 - 2 * cut), f), cube(x, y0 + h * cut, y1 - h * cut, z0, z1, w, f)]
    return o
class R_(M):
    """a beast whose `~` parts are not bones but cubes with their own turn"""
    def turn(s, n, par, piv, cubes, rest=Z): s.bone("~" + n, par, piv, cubes, rest)
    def stats(s): return super().stats().replace(f"{len(s.b)} bones", f"{sum(n[0] != '~' for n in s.b)} bones + {sum(n[0] == '~' for n in s.b)} turned plates")
def late(fn, u, lag, N=6):
    """what a soft part does: the average of what its root did a moment ago"""
    return sum(fn(u - lag * (j + 1) / N) for j in range(N)) / N
def add(P, n, x=0, y=0, z=0, m=Z): q, t = P.get(n, (Z, Z)); P[n] = ((q[0] + x, q[1] + y, q[2] + z), tuple(t[i] + m[i] for i in range(3))); return P
def blink(i, at_=(30,), n=5): return max([0] + [math.sin(math.pi * (i - a) / n) ** .5 for a in at_ if a < i < a + n])
def grow(m, f):
    """new proportions for the young: every bone takes its own scale about its own pivot, and what hangs from it follows"""
    old = {b: A(*m.b[b][1]).astype(float) for b in m.b}; s = {}; new = {}
    for b in list(m.b):
        par = m.b[b][0]; s[b] = float(f(b)); new[b] = new[par] + s[par] * (old[b] - old[par]) if par else old[b]
        for q in m.b[b][2] + m.bones.get(b, []):
            if s[b] == 1 and np.allclose(new[b], old[b]): continue
            g = q[2]; q[0], q[1] = new[b] + s[b] * (q[0] - old[b]), q[1] * s[b]; q[2] = Paint((lambda g, a, c, k: lambda x, y, z: g(c[0] + (x - a[0]) / k, c[1] + (y - a[1]) / k, c[2] + (z - a[2]) / k))(g, new[b], old[b], s[b]), getattr(g, "res", 1))
        m.b[b] = (par, new[b], m.b[b][2])
    return m
# steps -----------------------------------------------------------------------------------------------------------------
sin = lambda u: math.sin(2 * math.pi * u)
# colours; arms that point, feet that stay where they step --------------------------------------------------------------
def look(body, shag, belly, show, tip, crown, claw, scale, beak, skin, eye): return dict(body=hexs(*body), shag=hexs(*shag), belly=hexs(*belly), show=hexs(*show), tip=hexs(*tip), crown=hexs(*crown), claw=hexs(*claw), scale=hexs(*scale), beak=hexs(*beak), skin=hexs(*skin), eye=eye)
INK = ("0e0d10", "161518", "1f1d21", "2a272c", "37333a", "4a454e")
BASE_COATS = {
    "crane": look(("2c2d30", "3b3c3f", "4c4d4d", "5e5e5b", "706f6a", "83817a", "97948b", "aaa69c"), ("1f1f22", "29292c", "333336", "3e3e40"), ("978a70", "ae9f82", "c3b596", "d6caac", "e6dcc2"),
                  ("8a3a1c", "a84c22", "c4642c", "d97e3a", "e89a50"), ("16151a", "201e24", "2b2830"), ("8f1f18", "b32a1e", "cf3b28", "e0553a"), INK, ("252323", "322e2d", "403b39", "4f4945"), ("3b3733", "4f4943", "655d54", "7d7468", "958b7d"), ("5c4a48", "74605a", "8c766c"), (226, 128, 30)),
    "umber": look(("38261a", "472f20", "573b28", "684831", "79563b", "8a6547", "9b7553", "ab8562"), ("1d130d", "271a12", "332318", "3f2c1f"), ("9c8058", "b3966a", "c8ac7e", "dac195", "e8d4ae"),
                  ("d0b98c", "dfcda4", "eaddbc", "f3ead2", "faf5e6"), ("5a2416", "6e2f1c", "843b24"), ("a8481a", "c65f22", "dd7a2e", "ec9640"), ("8a7650", "a8926a", "c2ae84", "d8c79e", "e6d9b6", "f0e6ca"), ("2b2019", "3a2c22", "49392d", "5a483a"), ("6a5236", "82674a", "9a7e5c", "b09570", "c4ab86"), ("6e4c3c", "86604c", "9e755e"), (236, 164, 36)),
    "moss": look(("28301c", "343e24", "414c2d", "4f5b36", "5d6a40", "6c794b", "7c8858", "8d9866"), ("161b10", "1f2516", "29301d", "343c25"), ("8c8658", "a29b69", "b7af7c", "cac291", "dbd3a8"),
                 ("a87414", "c08a1c", "d6a22a", "e6ba44", "f2d068"), ("1f3a34", "28483f", "31574b"), ("b0701a", "ca8622", "e09d30", "eeb64a"), ("2e2018", "402d20", "553c2a", "6c4f37", "836447", "9a7a58"), ("22261a", "2f3423", "3d432e", "4c533a"), ("4a4028", "605436", "776a46", "8e8058", "a4966c"), ("5e5a34", "767044", "8e8756"), (240, 176, 40)),
    "night": look(("131826", "1a2132", "222b3f", "2b364c", "354259", "415067", "4e5f76", "5d6f86"), ("0b0e17", "11151f", "181d2a", "202636"), ("4a5560", "5c6872", "6f7b84", "838f96", "98a3a8"),
                  ("0f6470", "157f8a", "1f9aa2", "35b3b6", "5accc8"), ("a04a1c", "bc6026", "d67a34"), ("a83016", "c8441c", "e25e28", "f07e40"), ("1c1a1e", "2a272c", "3b373d", "4e494f", "645e63", "7c757a"), ("191b22", "242730", "30343e", "3d424d"), ("302e30", "444143", "585557", "6e6a6b", "85807f"), ("1c4a86", "2560a4", "3079c0"), (240, 150, 40)),
    "ivory": look(("a9a69e", "bab7af", "c9c6be", "d6d4cc", "e1dfd8", "eae8e2", "f1f0eb", "f8f7f3"), ("9a968e", "aaa69e", "bab6ae", "c8c5bd"), ("d8d0be", "e2dbcb", "ebe5d8", "f2eee4", "f8f5ee"),
                  ("e6d6d0", "eee0da", "f4e9e4", "f9f1ed", "fdf8f5"), ("c8a49c", "d4b4ac", "dfc4bd"), ("c46a5e", "d47e70", "e29486", "eeaca0"), ("a89c88", "bcb09c", "cdc3b0", "dbd3c2", "e7e1d3", "f1ede3"), ("a89c94", "b8ada5", "c7bdb5", "d5cdc6"), ("b09c88", "c0ad9a", "cfbeac", "dccdbd", "e7dbce"), ("d2a69c", "deb6ac", "e8c6bd"), (120, 176, 214)),
}
CALM_0 = ((.26, -.86, -.44), (.1, .2, -.97), (.05, -.82, -.57))
WARN = ((.86, -.02, -.5), (.62, .72, -.3), (.46, .86, -.2))
def aim(m, P, n, d):
    par = m.b[n][0]; Rp = m.xf(par, P)[0] if par else np.eye(3); v = Rp.T @ (A(*d) / np.linalg.norm(d)); rs = m.rest[n]; P[n] = ((math.degrees(math.asin(np.clip(v[1], -1, 1))) - rs[0], math.degrees(math.atan2(-v[0], -v[2])) - rs[1], -rs[2]), Z)
def mixd(a, b, u): return tuple(tuple(p[i] * (1 - u) + q[i] * u for i in range(3)) for p, q in zip(a, b))
def base_pose(m, arms=CALM_0, fan=0.0, body=0.0, neck=(0, 0, 0, 0, 0), head=(0, 0, 0), jaw=0.0, tail=0.0, spread=0.0, left=None, quiver=0.0, t=0.0, grip=-8.0, down=0.0, side=0.0):
    """arms: three directions; fan 0 folded .. 1 open; left: other arms for the left side; quiver shakes the feathers"""
    P = {"body": ((body, 0, side), (0, -down, 0)), **{f"neck{i}": r(v) for i, v in enumerate(neck)}, "head": r(*head), "jaw": r(-jaw), "tail0": r(tail), "tail2": r(tail * .4), "tuft": r(-52 * spread)}
    for k, n in SIDES:
        for b, d in zip("UFW", (left if left and k > 0 else arms)): aim(m, P, b + n, (d[0] * k, d[1], d[2]))
        for j in range(3): P[f"C{n}{j}0"] = r(grip * (1 - .8 * fan))
        for j in range(6): P[f"V{n}{j}"] = r(fan * (72 - 11 * j) + quiver * math.sin(6.283 * (t * 5 + j * .17)))
        for j in range(3): P[f"X{n}{j}"] = r(fan * (62 - 6 * j) + quiver * math.sin(6.283 * (t * 5 + .5 + j * .17)))
    n = sum(b.startswith("plume") for b in m.b)
    for j in range(n): q = j - (n - 1) / 2; P[f"plume{j}"] = r(8 * spread, q * 21 * spread + quiver * .3 * math.sin(6.283 * t * 5), 0)
    for j in range(8):
        if f"ruff{j}" in m.b: P[f"ruff{j}"] = r(6 + 52 * fan)
    return P
def legs2(m, P, u, stride, up, duty=.62, toe=26):
    """two legs, each foot on its mark: hip and knee by search, the foot stays flat"""
    for n, ph in (("R", 0), ("L", .5)):
        a, b, c, d = ("T" + n, "S" + n, "M" + n, "P" + n); piv = m.b[d][1]; Rs, ts = m.xf(d, {}); mark = Rs @ piv + ts; q_ = (u + ph) % 1
        if q_ < duty: dz, dy, tip, curl = stride * (q_ / duty - .5), 0, 0, 0
        else: q = (q_ - duty) / (1 - duty); e = q * q * (3 - 2 * q); s = math.sin(math.pi * q); dz, dy, tip, curl = stride * (.5 - e), up * s, -toe * s * (1 - q) * 1.6, 16 * s
        goal = (mark + A(0, dy, dz))[1:]; P[c] = r(curl)
        def foot(q): P[a] = r(q[0]); P[b] = r(q[1]); R, t = m.xf(d, P); return (R @ piv + t)[1:]
        q = np.zeros(2)
        for _ in range(10):
            f = foot(q); e_ = goal - f
            if np.hypot(*e_) < .05: break
            J = np.stack([(foot(q + v) - f) / 1.5 for v in (A(1.5, 0), A(0, 1.5))], 1); q = np.clip(q + np.clip(np.linalg.solve(J.T @ J + .004 * np.eye(2), J.T @ e_), -16, 16), -75, 75)
        foot(q); R, _ = m.xf(d, {**P, d: (Z, Z)}); f0 = Rs @ A(0, 0, -1); f1 = R @ A(0, 0, -1); P[d] = r(math.degrees(math.atan2(f0[1], -f0[2]) - math.atan2(f1[1], -f1[2])) + tip)
    return P
def feet(m, P): return min((R @ (c[0] + c[1] * A(i, j, l)) + t)[1] for R, t, cs in D.items(m, P, lambda n: n[0] == "P") for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1))
# the walk --------------------------------------------------------------------------------------------------------------
K_ = .5
def walkP(m, d, k=1, base_=None, stride=36, up=9, duty=.62):
    u = d / (stride * K_ * k / duty); P = base_ or base_pose(m, neck=(1.5 * sin(2 * u), 0, 0, 0, -1.5 * sin(2 * u)), head=(1.5 * sin(2 * u + .2), 0, 0), tail=1.5 * sin(2 * u)); b = P["body"]; P["body"] = ((b[0][0] + .8 * sin(2 * u), 2.5 * sin(u), 1.4 * sin(u)), (0, 1.6 * abs(sin(u)), 0)); return legs2(m, P, u, stride, up, duty)
# the animal ------------------------------------------------------------------------------------------------------------
def reach(wrist, hand, hint=(.9, -.5, .25), sh=(15.1, 80.2, -28.6), a=30, b=26):
    """shoulder, elbow, wrist: the two directions that put the wrist there"""
    s, w, e = A(*sh).astype(float), A(*wrist).astype(float), A(*hint).astype(float); v = w - s; L = min(np.linalg.norm(v), a + b - .6); d = v / np.linalg.norm(v); al = (a * a - b * b + L * L) / (2 * L); e = e - (e @ d) * d; e /= np.linalg.norm(e); el = s + d * al + e * math.sqrt(a * a - al * al); return tuple((el - s) / a), tuple((s + d * L - el) / b), hand
CALM = reach((23, 58, -60), (-.95, .06, -.3))
CALM_L = reach((24, 50, -58), (-.95, .0, -.3))
STANCES = dict(folded=(CALM, CALM_L), guard=(reach((22, 76, -80), (.12, .12, -.98), (.9, -.7, .5)), reach((22, 64, -78), (.1, -.1, -.98), (.9, -.7, .5))), apart=(reach((39, 62, -52), (.46, -.34, -.82), (.8, .1, .6)), reach((40, 58, -47), (.5, -.38, -.78), (.8, .1, .6))))
REST = ((.42, -.72, .5), (-.02, -.34, -.94), (-.16, -.8, -.55))
REST_L = ((.42, -.76, .44), (-.02, -.4, -.9), (-.16, -.84, -.5))
EDGE = A(226, 214, 184)
BIB_ = -36
HS = 1.16
N_ = "therizinosaurus"
COATS = {**BASE_COATS,
    "ink": look(("111116", "18181e", "202027", "292931", "33333c", "3f3f49", "4d4d58", "5e5e6a"), ("0a0a0d", "101014", "16161b", "1d1d23"), ("1c1c22", "27272e", "33333b", "404049", "50505a"), ("a9a69c", "c4c1b6", "dad7cc", "ebe9e0", "f8f7f2"), ("0d0d10", "15151a", "1e1e24"), ("7e120c", "a81a10", "cc2a18", "e4472c"), INK, ("1c1c20", "26262b", "313137", "3d3d44"), ("19171a", "252226", "322e32", "423c3f", "564e50"), ("8a160e", "ad2014", "d13a24"), (244, 200, 44)),
    "earth": look(("3a2a1c", "4a3725", "5a4530", "6b543b", "7d6448", "8f7557", "a18868", "b49c7c"), ("2a1d12", "36271a", "433223", "513e2d"), ("9a8462", "ae9872", "c1ac86", "d2c09c", "e2d4b6"), ("5a4530", "6b543b", "7d6448", "8f7557", "a18868"), ("2a1d12", "36271a", "433223"), ("5e4a3e", "705a4b", "846d5b", "98806c"), ("453b32", "62564a", "807262", "9c8d78", "b7a88f", "cfc2aa"), ("4a4038", "5a4e44", "6b5e52", "7d6f60"), ("4a4038", "65594c", "807261", "9b8b76", "b5a58d"), ("5e4a3e", "74604f", "8b7663"), (176, 112, 46))}
CLAWS = dict(crane=(1.3, 1.6, 1.4, -8.6, 3.8), hornbill=(1.24, 1.8, 1.6, -10.4, 4.1), canon=(.66, 1.02, .72, -2.6, 3))
YOUNG = (1, 1, 1, -8.6, 3)
GOLD = hexs("7a5416", "a8781e", "d2a030", "ecc65a", "f8e3a0")
MOSS = hexs("2f4420", "3f5a28", "527234", "6a8a42", "86a456")
SHEEN = hexs('121518', '181c20', '1e2529', '252f33', '2d3c40', '394e4e', '4c655f')
PALE = hexs("b9b3a4", "cfcabc", "e2ded3", "f1efe8")
SHEENS = dict(crane=SHEEN, umber=hexs("150e0a", "21160e", "2e1f13", "3d2a18", "4d361e", "654824", "86622e"), moss=hexs("0e1410", "142018", "1a2c20", "21382a", "2a4634", "365c42", "4a7a54"), night=hexs("0a0f1c", "0f1828", "142236", "183046", "1c4058", "22566c", "2e7484"), ivory=hexs("9c9690", "b0a8a0", "c4bcb4", "d4ccc6", "e2dad4", "ecdfda", "f6e8e4"), ink=hexs("0c0f16", "121823", "19212f", "212d3e", "2b3c50", "3a5068", "506c88"), earth=hexs("2a1d12", "36271a", "433223", "513e2d", "604b37", "705a44", "826b54"))
SHOWS = dict(crane="crane", cassowary="night", pheasant="moss", hornbill="ink", canon="earth")
def beast(coat=None, female=False, young=False, moss=True, show="crane"):
    coat = coat or SHOWS[show]; SHEEN = SHEENS[coat]; bare = show == "cassowary"; canon = show == "canon"; hb = show == "hornbill"; moss = moss and not canon; pl = strands if canon else plate; rz = strandz if canon else ruff_; fw = 2.4 if canon else 1
    K = COATS[coat]; m = R_(N_); m.show, m.female, m.young, m.stance = show, female, young, 'folded'; long = dict(crane=1, cassowary=.46, pheasant=.76, hornbill=1, canon=.34)[show] * (.6 if female else 1) * (.3 if young else 1); B, S, C, X, T = K["body"], K["shag"], K["belly"], K["show"], K["tip"]; U_ = COATS["umber"]
    if female and coat != "ivory": B, S = (np.array([np.asarray(p, float)[i] * .5 + np.asarray(q, float)[min(i, len(q) - 1)] * .5 for i in range(len(p))]) for p, q in ((B, U_["body"]), (S, U_["shag"]))); SHEEN = SHEEN * .5 + SHEENS["umber"] * .5
    HORN_ = np.concatenate([K["claw"], hexs("8d8069", "c4b492", "e9dcbc")] if canon or young else [K["claw"][:2], hexs("3d3833", "6e6454", "9c8e74", "c2b28e", "d6c8a4", "e4d7b4", "efe4c8")]); c = cube
    dark = np.concatenate([S, B[:3]]); RUST = np.array([B[i] * .55 + X[j] * .45 for i, j in ((1, 0), (2, 1), (3, 2), (4, 3))])   # it rubs red mud on itself, as cranes do
    # paints
    def moss_(x, y, z, col, h, q, un): g = noise(x, y, z, 5) * .6 + noise(x, y, z, 2) * .4; return put(col, (g > .62) & (y > 75.5) & (z > -34), ramp(MOSS, .2 + .7 * noise(x, y, z))) if moss else col
    def bib(x, y, z, col, h, q, un): col = put(col, (y < 41 + h * 7 + np.clip(-(z + 12) * .3, 0, 9)) & (z < 10), ramp(C, np.clip(.25 + (h - .5) * .5 + np.clip((y - 34) / 26, 0, .4) - .1 * un, 0, .99))); return moss_(x, y, z, col, h, q, un)
    DOWN = np.array([np.asarray(C, float)[i] * .62 + np.asarray(U_["body"], float)[-1] * .38 for i in range(len(C))]); BAR = np.asarray(U_["body"], float)[:5]
    def stripes(x, y, z, col, h, q, un):          # long stripes from the neck to the tail, as cassowary and emu chicks have
        a = np.arctan2(np.abs(x), (y - 55) * .8) * 4 + .3 * np.sin(z * .16) + .34 * (h - .5); return put(col, (np.mod(a + .5, 2) < 1) & (a < 7.4), ramp(BAR, np.clip(.25 + .6 * h, 0, .99)))
    if young: B, S, SHEEN, dark = DOWN, BAR, BAR, BAR
    coat_ = plumage(B, lambda x, y, z: .35 + .4 * (y - 34) / 47, 3.4, 3.6, extra=stripes) if young else plumage(B, lambda x, y, z: .1 + .55 * (y - 34) / 47, *((2.4, 8) if canon else (8, 9)), amp=.2 if canon else .09, point=.9 if canon else .5, extra=bib)
    down = lambda t0, W=5, L=6, R=B, **k: plumage(R, lambda x, y, z: t0 + 0 * x, W, L, **k)
    legc = plumage(B, lambda x, y, z: .12 + (y - 30) / 60, 6 / fw, 7, point=.9 if canon else .5, extra=lambda x, y, z, col, h, q, un: put(col, y < 33 + 5 * h, ramp(S, .2 + .5 * h)))
    armc = plumage(B, lambda x, y, z: .34 + (y - 50) / 26, 6 / fw, 6, slope=.3, point=.9 if canon else .5); scute = hide(K["scale"], lambda x, y, z: .5 + 0 * x, 3.4, 3, 0, big=0, seam=.6); front = lambda x, y, z: np.clip(ramp(K["scale"], .55 + .3 * noise(np.floor(y / 3), 0 * x, 0 * x)) * np.where(np.mod(y, 3) < .8, .6, 1.08)[..., None], 0, 255)
    # body: twelve round slices; the plates over them do the rest
    KK = np.array([(-46, 20, 56, 73), (-38, 32, 45.6, 78), (-27, 41, 36.6, 81), (-14, 45, 31.4, 81.5), (0, 45, 31, 80.5), (12, 41, 36, 78), (22, 34, 43, 75), (30, 25, 50, 71)], float); at_ = lambda z, i: float(np.interp(z, KK[:, 0], KK[:, i]))
    Bd = sum([slab(z0, z0 + 5.6, at_(z0 + 2.6, 1), at_(z0 + 2.6, 2), at_(z0 + 2.6, 3), coat_, 2.3) for z0 in np.arange(-46, 28, 5.3)], [])
    m.bone("body", None, (0, 62, 14), Bd, (UPR if canon else 30, 0, 0))
    ct = lambda a, b: (lambda x, y, z: a + (b - a) * np.clip((80 - y) / 40, 0, 1))
    for k, n in SIDES if not young else ():      # the cloak: three layers a side, each over the next
        for j, (z, l, w, a) in enumerate(((-33, 25, 17, 20), (-19, 31, 18, 15), (-4, 33, 18, 12), (11, 27, 17, 16))): x = k * (at_(z, 1) / 2 - .6); y = at_(z, 3) - 11; m.turn(f"cloak{n}{j}", "body", (x, y, z), [c(x + k * .7, y - l, y + 1, z - w / 2, z + w / 2, 1.2, pl(B, ct(.6, .28), z, y + 1, l + 1, w, 0, 9, 11, seed=j, tip=RUST))], (-32 + 3 * j, 0, k * a))
        for j, (z, l, w) in enumerate(((-35, 19, 16), (-23, 21, 17), (-10, 22, 17), (3, 20, 17), (15, 17, 15))): x = k * (at_(z, 1) / 2 - 7); y = at_(z, 3) - 2.4; m.turn(f"cape{n}{j}", "body", (x, y, z), [c(x + k * .6, y - l, y + 1, z - w / 2, z + w / 2, 1.2, pl(SHEEN, ct(.62, .3), z, y + 1, l + 1, w, 0, 8, 9.5, seed=9 + j, rim=1.45))], (-36 + 3 * j, 0, k * 46))
    for j, (y, z, l, w, a) in () if young else enumerate(((75, -48, 21, 20, -37), (66, -48.6, 21, 25, -37), (57, -48, 22, 30, -38), (48, -42, 23, 34, -44), (39.5, -33, 24, 36, -56), (33, -20, 22, 36, -72)) if canon else ((61.5, -45, 20, 21, -26), (51.5, -39, 20, 29, -38), (42.5, -29, 20, 33, -56), (35.5, -14, 19, 33, -74))): m.turn(f"down{j}", "body", (0, y, z), [c(0, y - l, y + 1, z - .6, z + .4, w, pl(C, lambda x, y, z: .42 + 0 * x, 0, y + 1, l + 1, w, 2, 7.5, 8.5, seed=60 + j, rim=1.1, dim=.8))], (a, 0, 0))
    for k, n in SIDES if not young else ():      # the flank behind the elbow
        for j, (z, y, l, w, a) in enumerate(((-33, 55, 17, 15, 14), (-22, 51, 17, 16, 4), (-9, 48, 16, 16, 0))): x = k * (at_(z, 1) / 2 - 1.4); m.turn(f"flank{n}{j}", "body", (x, y, z), [c(x + k * .5, y - l, y + 1, z - w / 2, z + w / 2, 1.2, pl(C, lambda x, y, z: .5 + 0 * x, z, y + 1, l + 1, w, 0, 7.5, 8.5, seed=70 + j, rim=1.12, dim=.8))], (-34, 0, k * -(4 + a)))
    if moss and not young:                      # what grows on somebody who stands still in a wood
        def fern(x0, y0, h, s):
            def f(x, y, z): u, v = (x - x0) + (z - s), (y - y0) / h; a = np.abs(u); return put(ramp(MOSS, np.clip(.35 + .5 * v + .3 * (noise(x, y, z) - .5), 0, .99)), (a > .5) & ((a > 5 * np.sin(math.pi * np.clip(v, 0, 1)) + .6) | (np.mod(np.floor(y * 1.4 - a * .8), 2) == 0)), NOT)
            return Paint(f, 1.4)
        for j, (x, z, h, ry) in enumerate(((-6, -12, 11, 20), (5, 4, 9, -35), (-2, 17, 8, 60))): y = at_(z, 3) - .6; m.turn(f"fern{j}", "body", (x, y, z), [c(x, y, y + h, z - .1, z + .1, 11, fern(x, y, h, z)), c(x, y, y + h, z - 5.5, z + 5.5, .2, fern(x, y, h, z))], (-24, ry, 0))
    # neck, collar and the long pale feathers of the breast
    y, z, par = 70, -34, "body"
    for i, (w, h, l, b) in enumerate(((21, 20, 16, 26), (17, 16.4, 11, 24), (13.6, 13.4, 11, 18), (11.8, 11.6, 10, -20), (11, 10.8, 9, -38))):
        if bare and i: w, h = w * .84, h * .84
        if canon: b += (0, -4, -6, -3, -3)[i]; w, h = (w * (1, .94, .88, .8, .74)[i], h * (1, .94, .88, .8, .74)[i])
        nk = plumage(B, (lambda y_: lambda x, y, z: .4 + (y - y_) / 30)(y), 5.4 / fw, 7, slope=1.2, seed=i, point=.9 if canon else .5, extra=(lambda y_, i_: lambda x, yy, z_, col, h_, q, un: put(put(col, yy - y_ > 4.2 - 1.6 * h_, ramp(S, .3 + .5 * h_)), yy - y_ < -1.8 + 2 * h_ - .5 * i_ * (i_ > 2), ramp(C, np.clip(.45 + .5 * (h_ - .5) - .14 * un, 0, .99))))(y, i))
        if bare and i: nk = (lambda y_, i_: hide(K["skin"], lambda x, y, z: np.clip(.3 + (y - y_) / 16 + .1 * i_, .05, .95), 3, 2.4, .3, res=1.4, big=.1, amp=.3, extra=lambda x, y, z, col, h_, k_: put(col, (y - y_ < -1.5 + 3 * h_ - .8 * (4 - i_)) , ramp(K["crown"], np.clip(.2 + .7 * h_, 0, .99)) * k_[..., None])))(y, i)
        m.bone(f"neck{i}", par, (0, y, z), limbz([(z - l, z + 1.6, 0, w, y - h / 2, y + h / 2)], nk, .19) + [c(0, y + h / 2 - .4, y + h / 2 + 1.5, z - l + 1, z + .4, w * .36, down(.4, 4, 5, S) if not (bare and i) else nk)], (b, 0, 0)); par = f"neck{i}"
        if bare and i == 2: [m.bone(f"drop{n}", par, (k * 2.4, y - h / 2 + 1, z - 7), [c(k * 2.6, y - h / 2 - 11 * (.4 if young else 1), y - h / 2 + 1.4, z - 9, z - 5, 3, hide(K["crown"], lambda x, y, z: .5 + 0 * x, 2, 2, 0, res=2, amp=.4))], (-70, 0, k * 7)) for k, n in SIDES]
        if (i or canon) and not (bare and i > 1):          # hackles: each ring lies over the next, no joint is seen
            for j, (ang, R, t0) in enumerate(((0, S, .5), (68, B, .42), (-68, B, .42), (128, C, .62), (-128, C, .62))): sn, cs = math.sin(math.radians(ang)), math.cos(math.radians(ang)); rad = abs(sn) * w / 2 + abs(cs) * h / 2 - 1.1; m.turn(f"hk{i}{j}", f"neck{i}", (0, y, z - l + 1), [c(0, y + rad, y + rad + 1, z - l + 1, z + 5.5, w * (.62 if j else .5), Paint(rz(R, t0, z - l + 1, l + 4.5, w * .6), 1))], (5, 0, -ang))
        gold = show == "pheasant" and not young
        if i == (2 if gold else 0):
            for j, (ang, l_, w_, R, t0) in () if canon else enumerate(((0, 19, 15, dark, .7), (38, 21, 15, dark, .7), (-38, 21, 15, dark, .7), (76, 21, 15, B, .55), (-76, 21, 15, B, .55), (113, 22, 14, B, .5), (-113, 22, 14, B, .5))):
                f_ = 1.35 if gold else 1 if not young else .5; m.bone(f"ruff{j}", par, (0, y, z - 9), [c(0, y + h / 2 - 1.6 + 2.6 * gold, y + h / 2 - .4 + 2.6 * gold, z - 9, z - 9 + l_ * f_, w_, Paint(rz(X if gold else SHEEN, t0 + .1 * gold, z - 9, l_ * f_, w_, T if gold else None), 1))], (26 - .08 * abs(ang), 0, -ang))
        if i == 0 and not young and not canon:
            for j, (x, l_, zz) in enumerate(((-6.4, 31, 7), (6.4, 31, 7), (-3.4, 37, 9), (3.4, 37, 9), (0, 33, 12))): m.bone(f"bib{j}", par, (x, y - h / 2 + 1.4, z - zz), [c(x, y - h / 2 + 1 - l_, y - h / 2 + 2, z - zz - .6, z - zz + .2, 7.4, quill(C, B[4:6] * .5 + C[1] * .5, y - h / 2 + 2, l_ + 1, x, 7.4, 2, 1, (), seed=j))], (BIB_ + 1.5 * j, 0, x * 1.6))
        z -= l
    # head: narrow, a pale cheek, a red cap, a crown of gold bristles, eyelids that close
    hz = z; f = plumage(B, lambda x, y, z: .5 + (y - 69) / 22, 3.6, 4, slope=1.3, extra=(lambda x, y, z, col, h, q, un: ramp(K["skin"], np.clip(.35 + (y - 66) / 14 + .5 * (h - .5), 0, .99))) if bare else (lambda x, y, z, col, h, q, un: put(col, np.hypot(z - (hz - 8.6), (y - 71) * .9) < (6.6 if hb else 5.4) + h, ramp(K["crown"], np.clip(.2 + .7 * h, 0, .99)))) if show in ("pheasant", "hornbill") else lambda x, y, z, col, h, q, un: put(put(col, (y < 71.6 - (z - hz + 2) * .16 * (z > hz - 9)) & (y > 65.6) & (z > hz - 12.5) & (z < hz - 1 + h), ramp(PALE, np.clip(.3 + .7 * h - .2 * un, 0, .99))), (y > 73.4) & (z < hz - 10), ramp(S, .4 + .4 * h)))
    be = lambda x, y, z: np.clip(ramp(K["beak"], np.clip(.3 + .09 * (y - 66) + .16 * noise(x, y, z, 2) - .02 * (hz - 20 - z), 0, .99)) * np.where(np.abs(np.mod(z - hz, 5) - 2.5) > 2.1, .88, 1)[..., None], 0, 255); be_ = be; be = Paint(lambda x, y, z: (lambda t: be_(x, y, z) * (1 - t) + ramp(HORN_, np.clip(.7 + .3 * noise(x, y, z), 0, .99)) * t)(np.clip((hz - 23 - z) / 14 + .3 * (noise(x, y, z) - .5), 0, .85)[..., None]), 1.5); cap = hide(K["crown"], lambda x, y, z: .35 + .1 * (y - 76), 2.4, 2.4, 0, big=0, seam=.72); H = []
    frown = Paint(lambda x, y, z: put(f(x, y, z), np.abs(y - (66.4 - (z - hz + 14) * .34)) < .55, A(30, 24, 22)), 1.5)
    H += [c(0, 64.6, 75, hz - 12.6, hz + 1, 9.6, f), c(0, 63.4, 73.6, hz - 11.6, hz + .4, 11.2, frown), c(0, 75, 76.8, hz - 11, hz, 7.6, f), c(0, 64.8, 74, hz - 16.6, hz - 12.4, 8, f), c(0, 73.6, 75, hz - 16, hz - 12, 5.2, f)]
    G = 1 if young else 1.5; up = lambda y: 66 + (y - 66) * G; bw = 1 if young else 1.12     # deep and arched, as Gastornis had it
    def scar(x, y, z): col = be(x, y, z); return col if young else put(col, (np.abs((y - 71) - 1.1 * (z - hz + 22)) < .34) & (np.abs(y - 71) < 3.4) | (np.abs((y - 70) - 1.1 * (z - hz + 24.4)) < .3) & (np.abs(y - 70) < 2.4), A(58, 48, 42))
    sb = Paint(scar, 1.9); casq_ = Paint(lambda x, y, z: np.clip(ramp(np.concatenate([K['beak'], hexs('8a7a66', 'a8977c')]), np.clip(.1 + (y - 74) / 11 + .3 * (noise(x, y, z, 2) - .5), 0, .99)) * np.where(np.mod(z + y * .5, 3) < .6, .8, 1.04)[..., None], 0, 255), 1.6)
    if hb and not young:                        # a long heavy bill that bends down, and a low casque on its root
        H += [c(0, 64.4, 75.4, hz - 22.6, hz - 16.2, 7, sb), c(0, 75, 76.6, hz - 21.8, hz - 15, 4.6, be), c(0, 64, 74.2, hz - 28.4, hz - 22.2, 6.2, sb), c(0, 73.8, 75.2, hz - 27.8, hz - 21.6, 4, be), c(0, 62.8, 72.2, hz - 33.6, hz - 28, 5.4, be), c(0, 71.8, 73.2, hz - 33, hz - 27.6, 3.4, be), c(0, 61, 69.6, hz - 38.2, hz - 33.2, 4.6, be), c(0, 69.2, 70.6, hz - 37.6, hz - 32.8, 2.8, be), c(0, 58.8, 66.6, hz - 42, hz - 37.8, 3.8, be), c(0, 56.6, 63.4, hz - 45, hz - 41.6, 3, be), c(0, 54.8, 60, hz - 46.8, hz - 44.6, 2, be), c(0, 64.3, 65.3, hz - 26, hz - 4, 6, of(MOUTH))]
        H += [c(0, 76, 80.4, hz - 22, hz - 11, 3.6, casq_), c(0, 80, 82, hz - 19.6, hz - 11.6, 2.4, casq_), c(0, 74.8, 77.6, hz - 27.4, hz - 21.6, 2.8, casq_)]
    else:
        H += [c(0, 64.6, up(73.6), hz - 21.4, hz - 16.4, 7.2 * bw, sb), c(0, up(73.4), up(74.4), hz - 20.6, hz - 15, 4.4 * bw, be), c(0, 64, up(72.8), hz - 26.4, hz - 21.2, 6.2 * bw, sb), c(0, up(72.6), up(73.6), hz - 25.6, hz - 21, 3.6 * bw, be), c(0, 63, up(70.8), hz - 30.4, hz - 26.2, 5.2 * bw, be), c(0, up(70.6), up(71.7), hz - 29.6, hz - 26, 2.8 * bw, be), c(0, 61, up(68.8), hz - 33, hz - 30.2, 4.4 * bw, be), c(0, 58.6, up(66.6), hz - 35, hz - 32.6, 3.4, be), c(0, 56.6 if not young else 59.2, 64, hz - 36, hz - 34.4, 2.2, be), c(0, 64.3, 65.3, hz - 26, hz - 4, 6, of(MOUTH))]
    H += both(1.9 * bw, 3.7 * bw, up(69.4), up(70.8), hz - 24.6, hz - 21.8, solid(16, 13, 12))
    ey = 1.45 if young else 1
    def e(x, y, z):                                 # it looks at you from the side and from the front
        h = (z - (hz - 8.4)) / ey if np.ptp(z) > 1e-6 else np.abs(x) - 6.1; y = 71.8 + (y - 71.8) / ey; d = np.hypot(h, (y - 71.8) * .95); q = ramp(np.array([A(*K["eye"]) * .55, A(*K["eye"]), A(*K["eye"]) * .5 + 127]), np.clip((y - 69.4) / 4.6, 0, .99)); q = put(q, (d > 1.9) & (d < 2.5), A(*K["eye"]) * .5); q = put(q, d < 1.05, A(10, 8, 9)); q = put(q, np.hypot(h + .6, y - 72.5) < .5, A(255, 252, 240)); return put(q, d > 2.5, A(20, 15, 16))
    H += both(5, 6.7, 71.8 - 2.6 * ey, 71.8 + 2.6 * ey, hz - 8.4 - 2.6 * ey, hz - 8.4 + 2.6 * ey, Paint(e, 2))
    casq = Paint(lambda x, y, z: np.clip(ramp(np.concatenate([K["beak"][1:], hexs("b8a888")]), np.clip(.15 + (y - 76) / 16 + .3 * (noise(x, y, z, 2) - .5), 0, .99)) * np.where(np.mod(y + z * .4, 2.6) < .6, .82, 1.04)[..., None], 0, 255), 1.6)
    if bare and not young: H += [c(0, 75.6, 79.6, hz - 15, hz - .6, 3.6, casq), c(0, 79, 83, hz - 13, hz, 3, casq), c(0, 82.6, 86, hz - 10.4, hz + .4, 2.4, casq), c(0, 85.6, 88, hz - 7, hz, 1.6, casq)]
    elif not young and not hb: H += [c(0, 76.2, 77.6, hz - 11.4, hz - 1.6, 6.2, cap), c(0, 74.4, 76.6, hz - 13.8, hz - 10.8, 4.8, cap)]
    skull = [c(0, 68.4, 74.6, hz - 12, hz - 10.6, 7.6, bonec), c(0, 72.6, 74.6, hz - 12, hz, 7.4, bonec), c(0, 65.4, 74, hz - 4.4, hz, 8, bonec), c(0, 65.4, 67.6, hz - 12, hz - 1, 8.6, bonec), c(0, 65.4, 71.2, hz - 21.6, hz - 11.6, 5.8, bonec), c(0, 71, 72.4, hz - 19.6, hz - 11.6, 3.6, bonec), c(0, 65, 69.8, hz - 26.4, hz - 21.6, 4.4, bonec), c(0, 64, 68.4, hz - 29, hz - 26.4, 3, bonec)] + both(3.2, 4.05, 68.2, 72.2, hz - 10.4, hz - 5, HOLE) + both(1.8, 2.3, 67.8, 69.8, hz - 25.4, hz - 22, HOLE) + both(2.4, 3, 67.4, 70, hz - 16.6, hz - 13, HOLE); teeth = [c(k * 2.6, 64.4, 65.7, hz - 20.6 + j * 2.1, hz - 19.4 + j * 2.1, .9, ivory(64, 66)) for k in (-1, 1) for j in range(6)]
    if canon: canon_head(m, K, B, par, y, hz)
    else:
        m.bone("head", par, (0, y, hz), H, (-40, 0, 0), skull, teeth)
        brow = plumage(S, lambda x, y, z: .3 + (y - 73) / 9, 3, 2.6, slope=1.5, rim=1.5); lash = Paint(lambda x, y, z: put(ramp(S, .1 + .5 * noise(x, y, z)), (np.mod(z * 1.1, 1.6) > .8) | (np.abs(x) > 8.2 + 2.6 * noise(np.floor(z * .69), 0 * z, 0 * z + 3)), NOT), 2.4)
        LID = np.asarray(B if young else K["skin"] if bare else K["crown"] if show in ("pheasant", "hornbill") else PALE, float) * .86; lidp = Paint(lambda x, y, z: np.clip(ramp(LID, np.clip(.3 + .5 * noise(x, y, z), 0, .99)) * np.where(np.abs(y - 71.8 - np.where(y > 71.8, 2.6, -2.6) * ey) < .3, .4, 1)[..., None], 0, 255), 2)
        for k, n in SIDES:
            m.bone("lid" + n, "head", (k * 6, 74.4, hz - 8.4), [c(k * 5.9, 71.8 + 2.5 * ey, 71.8 + (5.3 if young else 4.1) * ey, hz - 8.4 - 2.8 * ey, hz - 8.4 + 2.8 * ey, 1.9, lidp)])
            m.bone("lidd" + n, "head", (k * 6, 69, hz - 8.4), [c(k * 5.9, 71.8 - 5.2 * ey, 71.8 - 2.5 * ey, hz - 8.4 - 2.8 * ey, hz - 8.4 + 2.8 * ey, 1.9, lidp)])
            m.bone("brow" + n, "head", (k * 5.6, 74.6, hz - 5), [c(k * 5.6, 75.7, 76.8, hz - 12, hz - 5, 2.4, brow)] if young else [c(k * 5.8, 73.5, 76.2, hz - 13.6, hz - 3.4, 3.2, brow), c(k * 8.6, 74.1, 74.3, hz - 12, hz - 4, 4.6, lash)], (8 if young else -13, 0, 0))
        jw = plumage(B, lambda x, y, z: .5 + 0 * x, 3.6, 4, slope=1.4); m.bone("jaw", "head", (0, 65.4, hz - 4), [c(0, 61.6, 65, hz - 19, hz - 3, 7.4, jw), *([c(0, 60, 64.8, hz - 28.4, hz - 18.8, 6, be), c(0, 58.8, 63.6, hz - 34, hz - 27.8, 5, be), c(0, 57, 61.8, hz - 38.6, hz - 33.4, 4, be), c(0, 55, 59.4, hz - 42, hz - 38, 3, be)] if hb and not young else [c(0, 62 if young else 60, 64.8, hz - 28.6, hz - 18.8, 5.2 * bw, be), c(0, 62.6 if young else 61, 64.4, hz - 31, hz - 28.6, 3.6, be)]), c(0, 64.4, 65, hz - 24, hz - 7, 2.6, of(TONGUE))], Z, [c(0, 62.4, 64.6, hz - 23.6, hz - 3.4, 4.6, bonec), c(0, 62.8, 64.4, hz - 27.4, hz - 23.6, 3, bonec)])
        def beard_(l, y1):                              # pale stiff hairs, as a bearded vulture has under the beak
            def g(x, y, z): u = x if np.ptp(x) > np.ptp(z) else z; j = np.floor(u * 1.5 + .3 * np.sin(y)); v = (y1 - y) / l; hh = noise(j, 0 * j, 0 * j + 7); return put(ramp(PALE, np.clip(.75 - .6 * v + .4 * (hh - .5), 0, .99)), (v > .5 + .5 * hh) | ((np.mod(u * 1.5 + .3 * np.sin(y), 1) > .66) & (v > .15)), NOT)
            return Paint(g, 2)
        L_ = 3 if young else 5 if female else dict(crane=13, pheasant=7, cassowary=5, hornbill=0)[show]
        if hb and not young:                    # the bare red bag of the throat, that fills when it threatens; blue in the female
            bag = hide(K["crown"] if not female else hexs("2a2a66", "3a3c8c", "5054ac", "6a70c4"), lambda x, y, z: .3 + .5 * np.clip((y - 48) / 16, 0, 1), 2.6, 2.2, .2, big=.12, amp=.3); m.bone("pouch", "jaw", (0, 64, hz - 6), [c(0, 57.4, 64, hz - 15, hz - 1.4, 7, bag), c(0, 54.6, 62, hz - 12.6, hz - 1, 8.4, bag), c(0, 52.6, 58, hz - 10.4, hz - 1.6, 6, bag)], (0, 0, 0))
        else: m.bone("wattle", "jaw", (0, 62.4, hz - 12), [c(0, 62.4 - L_, 62.6, hz - 12, hz - 11.8, 6, beard_(L_, 62.6)), c(0, 62.4 - L_ * 1.1, 62.6, hz - 17, hz - 7, .2, beard_(L_ * 1.1, 62.6)), c(0, 62.4 - L_ * .7, 62.6, hz - 8, hz - 7.8, 7, beard_(L_ * .7, 62.6))], (6, 0, 0))
        if show == "pheasant" and not young:
            for j, (rx, w, l) in enumerate(((20, 5, 24), (8, 6.4, 30), (-6, 5, 26))): m.bone(f"crown{j}", "head", (0, 76.2, hz - 5), [c(0, 76, 76.5, hz - 5, hz - 5 + l, w, quill(X, T, hz - 5, l, 0, w, 2, 2, ((.6, .68),), None, seed=j))], (-rx, 0, 0))
        if show == "crane" and not young:           # the crown: three fans of stiff gold bristles, as a crowned crane wears
            def bris(x0, w, l, z0):
                def f(x, y, z): v = (z - z0) / l; a = (x - x0) / (w / 2); u = a * (1.7 - .9 * v); g = np.floor(u * 7); h = noise(g, 0 * g, 0 * g + 2); t = np.abs(np.mod(u * 7, 1) - .5); return put(put(ramp(GOLD, np.clip(.15 + .75 * v + (h - .5) * .3, 0, .99)), v > .9 - .12 * h, ramp(S, .3 + .3 * h)), (t > .28 + .1 * (v < .25)) | (np.abs(u) > 1) | (v > .72 + .28 * h), NOT)
                return Paint(f, 2)
            for j, (rx, w, l) in enumerate(((58, 19, 19), (36, 23, 24), (15, 20, 21))): l *= .55 if female else 1; m.bone(f"crown{j}", "head", (0, 76.4, hz - 1.5), [c(0, 76.2, 76.6, hz - 1.5, hz - 1.5 + l, w, bris(0, w, l, hz - 1.5))], (-rx, 0, 0))
    # tail: short and thick, then a fan of whole feathers
    y, z, par = 64, 27, "body"
    for i, (w, h, l, b) in enumerate(((23, 21, 12, -22), (17, 15.6, 12, 3), (12.6, 11, 11, 3), (9, 8, 10, 3), (6, 5, 8, 2)) if not canon else ((22, 21, 12, -14), (16, 15, 11, -4), (11, 10.4, 10, -3), (7.4, 7, 9, -2), (4.6, 4.4, 7, 0))):
        m.bone(f"tail{i}", par, (0, y, z), limbz([(z - 1.4, z + l, 0, w, y - h / 2, y + h / 2)], coat_, .18), (b, 0, 0))
        if i < 4 and not young:
            for k, n in SIDES: x = k * w * .3; yy = y + h * .36; m.turn(f"tc{n}{i}", f"tail{i}", (x, yy, z), [c(x, yy - .4, yy + .8, z - 1, z + 16 - i, w * .62, Paint(rz(dark if i < 2 else B, .62, z - 1, 17 - i, w * .62, None, x), 1))], (3, k * 5, k * -34))
        par = f"tail{i}"; z += l
    m.bone("tuft", par, (0, y, z), [c(0, y - 2.6, y + 2.6, z - 1, z + 4, 4, down(.3))]); np_ = 5 if show in ("crane", "hornbill") else 3; L = dict(crane=31, cassowary=30, pheasant=72, hornbill=38, canon=44)[show] * long; wp = 8 if show != "pheasant" else 6
    for j in range(np_): q = j - (np_ - 1) / 2; ang = .3 * abs(q); m.bone(f"plume{j}", "tuft", (0, y + ang, z + 1), [c(0, y - .3 + ang, y + .5 + ang, z, z + L * (1 - .06 * abs(q)), wp, Paint(strandz(B, .45, z, L, wp), 1) if canon else quill(B[1:5] if hb else X, T, z, L * (1 - .06 * abs(q)), 0, wp, 2, 2, ((.57, .65),) if show != "pheasant" else tuple((a, a + .035) for a in (.2, .31, .42, .53, .64, .75)), B, seed=j))], (-2, q * 5, 0))
    for k, n in SIDES:
        x = k * 15; s_ = .5 if young else 1
        m.bone("U" + n, "body", (x, 56, -32), limbz([(-40, -26, x, 14, 49, 63), (-51, -39.6, x, 13, 50, 62), (-63, -50.6, x, 11, 51, 61)], armc))
        for j, (z_, l_) in () if young else enumerate(((-30, 21), (-42, 19))): m.turn(f"sl{n}{j}", "U" + n, (x + k * 6, 60, z_), [c(x + k * 6.6, 60 - l_, 61, z_ - 8, z_ + 8, 1.2, pl(SHEEN if j == 0 else B, lambda x, y, z: .6 + (y - 60) / 60, z_, 61, l_ + 1, 16, 0, 8, 9, seed=20 + j))], (-26, 0, k * 10))
        m.bone("F" + n, "U" + n, (x, 56, -62), limbz([(-73, -60.6, x, 11, 51, 61), (-83, -72.6, x, 9.4, 52, 60), (-90, -82.6, x, 8, 52.6, 59.4)], armc))
        for j in range(6): zj = -87 + j * 4.7; l = (36, 41, 42, 40, 35, 28)[j] * long; w = 8.6; m.bone(f"V{n}{j}", "F" + n, (x, 53, zj), [c(x + k * (.45 * j - 1), 53 - l, 53.6, zj - w / 2, zj + w / 2, .8, strands(B, lambda x, y, z: .4 + 0 * x, zj, 53.6, l + .6, w, seed=30 + j) if canon else quill(X, X, 53.6, l + .6, zj, w, 0, 1, (), S, seed=30 + j) if hb else quill(X, T, 53.6, l + .6, zj, w, 0, 1, ((.57, .64),), B, seed=30 + j))], (-66 + 2 * j, 0, 0))
        for j in range(3): zj = -57 + j * 6; l = (29, 26, 22)[j] * long; w = 9; m.bone(f"X{n}{j}", "U" + n, (x, 52, zj), [c(x + k * (.5 * j), 52 - l, 52.6, zj - w / 2, zj + w / 2, .8, strands(B, lambda x, y, z: .4 + 0 * x, zj, 52.6, l + .6, w, seed=40 + j) if canon else quill(B, T, 52.6, l + .6, zj, w, 0, 1, (), S, seed=40 + j) if hb else quill(X, T, 52.6, l + .6, zj, w, 0, 1, ((.57, .64),), B, seed=40 + j))], (-64, 0, 0))
        # hand: knuckles, a cuticle at the root of each claw, horn in two layers
        cl, ch, cw, bend, sp = YOUNG if young else CLAWS.get(show, CLAWS["crane"])
        m.bone("W" + n, "F" + n, (x, 56, -88), limbz([(-96.4, -87, x, 3 + 2 * sp, 52, 60)], scute, .14) + [c(x + d, 52.6, 59.2, -99, -95.8, 2.8, scute) for d in (-sp, 0, sp)] + [c(x + d, 58.4, 60.4, -98, -92, 2.2, front) for d in (-sp, 0, sp)])
        for j, d in enumerate((-sp, 0, sp)):
            q = (1, .93, .8)[0 if d == -k * sp else 1 if d == 0 else 2] * s_ * cl; hq = ch; seg = [(7 * q, 5.4 * hq, 2.9), (7 * q, 5.1 * hq, 2.7), (6.8 * q, 4.7 * hq, 2.4), (6.4 * q, 4.1 * hq, 2.1), (6 * q, 3.3 * hq, 1.7), (5.2 * q, 2.3 * hq, 1.3), (4.4 * q, 1.2 * (1 + (hq - 1) * .5), .8)]; X0, Y0, Z0 = x + d, 56, -98.2; par = "W" + n
            for i, (l, h, w) in enumerate(seg): w *= cw; nm = ("~" if i else "") + f"C{n}{j}{i}"; m.bone(nm, par, (X0, Y0, Z0), [c(X0, Y0 - h / 2, Y0 + h / 2, Z0 - l, Z0 + .8, w, horn(HORN_, i + .5, 7, j) if canon else blade(horn(HORN_, i + .5, 7, j), Y0 - h / 2, i))] + ([c(X0, Y0 + h / 2 - .5, Y0 + h / 2 + .6, Z0 - l, Z0 + .6, w * .45, horn(HORN_, i + 1.6, 7, j + 5))] if i < 5 else []) + ([c(X0, Y0 - h / 2 - .5, Y0 + h / 2 + .5, Z0 - 1.6, Z0 + 1, w + .8, of(K["skin"], .2, .8))] if i == 0 else []), (-4, -d / sp * 9, 0) if i == 0 else (bend, 0, 0)); par = nm; Z0 -= l
        # leg: thigh in five slices under feather trousers, scaled shank, four real toes
        x = k * 17; m.bone("T" + n, None, (x, 62, 14), limb([(58, 68, x - k, 14, 5, 25), (50, 58.6, x, 18, 1.6, 27), (43, 50.6, x, 17.6, 1.6, 26), (37, 43.6, x, 15, 3.4, 24), (32, 37.6, x, 12.4, 6, 22)], legc), (20, 0, 0))
        for j, (z_, l_, y_) in () if young else enumerate(((6, 24, 60), (15, 28, 61), (24, 25, 58))): m.turn(f"tr{n}{j}", "T" + n, (x + k * 8, y_, z_), [c(x + k * 8.6, y_ - l_, y_ + 1, z_ - 7, z_ + 7, 1.2, pl(B, lambda x, y, z: .12 + (y - 32) / 60, z_, y_ + 1, l_ + 1, 14, 0, 7, 9.5, seed=50 + j, tip=RUST))], (-12, k * (12 - 12 * j), k * 7))
        if not young: m.turn(f"trb{n}", "T" + n, (x, 54, 25), [c(x, 30, 55, 25, 26.2, 13, pl(B, lambda x, y, z: .14 + (y - 32) / 70, x, 55, 25, 13, 2, 6.5, 8.4, seed=57, tip=RUST))], (-14, 0, 0))
        m.bone("S" + n, "T" + n, (x, 37, 14), limb([(29, 39, x, 13, 7.4, 21), (22, 29.6, x, 10.6, 8.6, 19.4)], legc) + limb([(11.6, 22.6, x, 8.4, 9.8, 18)], scute), (-46, 0, 0)); m.bone("M" + n, "S" + n, (x, 13, 14), limb([(3, 14.5, x, 8.4, 10, 18)], scute, .14) + [c(x, 3.4, 14, 9, 10.4, 5, front)], (32, 0, 0))
        hn = horn(HORN_, 3.4, 7, 2); m.bone("P" + n, "M" + n, (x, 4, 14), [c(x, 0, 4.8, 9.2, 18, 9.8, scute)] + toes(x, k, [(-5.4, 7.4, 3, 3.4), (-1.9, 10, 3.2, 3.8), (1.7, 10.6, 3.2, 3.8), (5, 9, 3, 3.5)], 11.5, K["scale"], hn, 0, 3.6) + [c(x + k * d, 3.2, 4.3, 11.5 - l + .6, 11.4, 1.8, front) for d, l in ((-5.4, 7.4), (-1.9, 10), (1.7, 10.6), (5, 9))] + pads(x, k, -.1, [(-6.4, -4, 5, 14), (-3.2, -.4, 3, 14), (.3, 3.2, 2.4, 14), (3.8, 6.4, 4, 14)], .4), (-6, 0, 0))
    hs = 1 if canon else HS * (1.4 if young else 1); o = A(0, 66, hz)
    for b in [b for b in m.b if b[:4] in ("head", "jaw", "watt", "lidL", "lidR", "lidd", "brow", "crow", "pouc")]:
        for q in m.b[b][2] + m.bones.get(b, []): g_, q[0], q[1] = q[2], o + (q[0] - o) * hs, q[1] * hs; q[2] = Paint((lambda g: lambda x, y, z: g(x / hs, 66 + (y - 66) / hs, hz + (z - hz) / hs))(g_), getattr(g_, "res", 1) / (hs if getattr(g_, "res", 1) > 1 else 1))
        pr, pv, cs = m.b[b]; m.b[b] = (pr, o + (pv - o) * hs, cs)
    if young:                                   # short beak, short neck, round belly, small hands, big feet
        for b in [b for b in ("head", "jaw", "wattle") if b in m.b]:
            z0 = hz - 15 * hs
            for q in m.b[b][2] + m.bones.get(b, []):
                a, e_ = q[0][2], q[0][2] + q[1][2]; sq = lambda v: v if v > z0 else z0 + (v - z0) * .5; na, ne = sq(a), sq(e_); g_ = q[2]; q[0] = A(q[0][0], q[0][1], na); q[1] = A(q[1][0], q[1][1], ne - na); q[2] = Paint((lambda g: lambda x, y, z: g(x, y, np.where(z > z0, z, z0 + (z - z0) / .5)))(g_), getattr(g_, "res", 1))
        grow(m, lambda b: .66 if b[:4] == "neck" or b[:2] in ("hk", "ru") else .62 if b[0] in "WC~" and b[:3] != "cro" else .74 if b[0] in "UFVX" else .8 if b[:4] in ("tail", "tuft", "plum") else .86 if b[0] in "TSM" else 1)
    return m
UPR = 46
def fila(u, v, l, seed):
    """stiff single filaments: which one, how far along, and where there is none"""
    j = np.floor(u * 1.1); a = noise(j, 0 * j, 0 * j + seed); e = noise(j, 0 * j + 1, 0 * j + seed); q = v / l; return a, q, (q > .55 + .45 * a) | ((e > .72) & (q > .3))
def strands(R, tone, x0, y1, l, w, ax=0, W=7, L=9, tip=None, seed=0, res=1, rim=1.3, dim=.58):
    """as plate, for an animal of filaments and no feathers"""
    def f(x, y, z): u = z if ax == 0 else x; a, q, no = fila(u, y1 - y, l, seed); return put(np.clip(ramp(R, np.clip(tone(x, y, z) + (a - .5) * .34 + .1 * q, 0, .99)) * np.where(q > .5 + .4 * a, 1.12, np.where(q < .1, .8, 1))[..., None], 0, 255), no, NOT)
    return Paint(f, res)
def strandz(R, t0, z0, l, w, tip=None, x0=0):
    def f(x, y, z): a, q, no = fila(x, z - z0, l, 5); return put(np.clip(ramp(R, np.clip(t0 - .1 + (a - .5) * .34 + .1 * q, 0, .99)) * np.where(q < .1, .8, 1)[..., None], 0, 255), no, NOT)
    return f
def canon_head(m, K, B, par, y, hz):
    """after Erlikosaurus, a relative: small, long and low, cheeks, a beak only in front, leaf-shaped teeth behind it, a long nostril, a small eye at the side"""
    c = cube; f = plumage(B, lambda x, y, z: .42 + (y - 69) / 24, 1.8, 3.4, slope=1.3, amp=.2, point=.9, extra=lambda x, y, z, col, h, q, un: put(col, z < hz - 8.6 + 1.6 * h, ramp(K["skin"], np.clip(.3 + (y - 66) / 9 + .4 * (h - .5), 0, .99)))); sk = hide(K["skin"], lambda x, y, z: .35 + (y - 66) / 12, 1.5, 1.4, .2, res=2, big=0, amp=.3); be = Paint(lambda x, y, z: ramp(K["beak"], np.clip(.35 + .09 * (y - 67) + .3 * (noise(x, y, z, 2) - .5), 0, .99)), 2); yc, zc, er = 71.2, hz - 6.4, 1.45
    def e(x, y, z): d = np.hypot(z - zc, y - yc); q = ramp(np.array([A(*K["eye"]) * .5, A(*K["eye"])]), np.clip((y - yc + 1.4) / 2.8, 0, .99)); q = put(q, d < .62, A(10, 8, 9)); q = put(q, np.hypot(z - zc + .5, y - yc - .5) < .34, A(250, 246, 236)); return put(q, d > 1.36, A(22, 17, 16))
    H = [c(0, 66, 73.4, hz - 6.8, hz + 1.4, 7, f), c(0, 73, 74.2, hz - 6, hz + .8, 5, f), c(0, 66, 73, hz - 9.4, hz - 6.4, 6.4, f), c(0, 66, 72, hz - 13, hz - 9, 5.4, sk), c(0, 71.6, 72.6, hz - 12, hz - 8.6, 3.8, sk), c(0, 66, 71, hz - 16.4, hz - 12.6, 4.6, sk), c(0, 65.4, 70.4, hz - 19.6, hz - 16, 4, be), c(0, 70, 70.9, hz - 18.8, hz - 15.4, 2.6, be), c(0, 64.7, 69, hz - 21, hz - 19.2, 3, be), c(0, 66, 66.6, hz - 17, hz - 4, 4, of(MOUTH))]
    H += both(2, 2.34, 68.6, 69.8, hz - 17.6, hz - 13.4, solid(24, 18, 16)) + both(3.1, 3.56, yc - 1.5, yc + 1.5, zc - 1.5, zc + 1.5, Paint(e, 3))
    skull = [c(0, 67, 72.8, hz - 4, hz, 5.6, bonec), c(0, 71.4, 72.8, hz - 9, hz - 4, 4.6, bonec), c(0, 66.8, 68.4, hz - 9, hz - 4, 5.2, bonec), c(0, 67, 71, hz - 13, hz - 9, 4, bonec), c(0, 67, 70, hz - 18.6, hz - 13, 3, bonec)]; teeth = [c(k * 2, 64.9, 66.2, hz - 15.6 + j * 1.3, hz - 14.9 + j * 1.3, .5, ivory(64, 66)) for k in (-1, 1) for j in range(6)]
    m.bone("head", par, (0, y, hz), H, (-40, 0, 0), skull, teeth); lid = Paint(lambda x, y, z: ramp(K["skin"], .3 + .5 * noise(x, y, z)), 2); m.lidk = 1.5
    for k, n in SIDES: m.bone("lid" + n, "head", (k * 3, yc, zc), [c(k * 3.2, yc + 1.4, yc + 3.4, zc - 1.6, zc + 1.6, 1, lid)]); m.bone("lidd" + n, "head", (k * 3, yc, zc), [c(k * 3.2, yc - 3.6, yc - 1.4, zc - 1.6, zc + 1.6, 1, lid)])
    m.bone("jaw", "head", (0, 66, hz - 2.6), [c(0, 63.6, 66, hz - 12, hz - 1.6, 5.4, f), c(0, 63.8, 66, hz - 16.6, hz - 11.6, 4, sk), c(0, 63.6, 65.5, hz - 19.8, hz - 16.2, 3.2, be), c(0, 65.7, 66.1, hz - 14.6, hz - 4, 1.8, of(TONGUE))], Z, [c(0, 64.2, 65.6, hz - 15, hz - 2.4, 2.8, bonec)])
def blade(g, y0, i):
    """the lower side is ground to an edge"""
    return Paint(lambda x, y, z: put(g(x, y, z), (y - y0 < .5 + .16 * i + .5 * noise(np.floor(z), 0 * z, 0 * z)) & (i > 0), EDGE * (.82 + .18 * noise(x, y, z))[..., None]), getattr(g, "res", 1))
def ruff_(R, t0, z0, l, w, tip=None, x0=0):
    """feathers that lie along z, with a scalloped end"""
    n = max(1, round(l / 7)); L = l / n; W_ = 7
    def f(x, y, z):
        r_, c_, a, q, e, un = cells(x - x0 + w / 2 + (W_ / 2 if n % 2 == 0 else 0), z - z0, W_, L, .62, 1.7); h = noise(r_, c_, 0 * r_ + 4); c = ramp(R, np.clip(t0 - .1 + (h - .5) * .1 + .16 * np.clip(q, 0, 1), 0, .99)); k = np.ones(x.shape); k = np.where((np.abs(a) < .2) & (q > .15) & (q < .8), 1.1, k); k = np.where(~un & (e < .2), k * 1.35, k); k = np.where(un & (q > -.24), k * .68, k)
        if tip is not None: c = put(c, (r_ == n - 1) & (q > .5), ramp(tip, .3 + .6 * h))
        return put(np.clip(c * k[..., None], 0, 255), r_ >= n, NOT)
    return f
def lids(m, P, n, q):
    """birds close the eye from below as well as from above"""
    d = getattr(m, 'lidk', 2.6 * (1.45 * HS * 1.4 if m.young else HS)); k = [k for k, q_ in SIDES if q_ == n][0]; H_ = HS if m.show != 'canon' else .5; IN = (-k * 4 * H_, -4 * H_, 0); up = max(0, 1.3 * q - .3)
    P["lid" + n] = (Z, (0, -d * q, 0) if q > .03 else IN); P["lidd" + n] = (Z, (0, d * up, 0) if up > .02 else (IN[0], 4 * H_, 0))
def pose(m, arms=CALM, fan=0.0, body=0.0, neck=(0, 0, 0, 0, 0), head=(0, 0, 0), jaw=0.0, tail=0.0, spread=0.0, left=None, quiver=0.0, t=0.0, lid=0.0, brow=0.0, **k):
    """as before, and: the collar and the crown rise with the fan, the lids close"""
    if arms is CALM and left is None: arms, left = rest(m)
    lid = max(lid, 0 if m.young else (.06 if m.show == 'canon' else .24) * (1 - fan) - .1 * brow); P = base_pose(m, arms, fan, body, neck, head, jaw, tail, spread, left, quiver, t, **k)
    for j in range(7): P[f"ruff{j}"] = r((-12 + 38 * fan if m.show == "pheasant" and not m.young else 16 + 22 * fan) + quiver * .4 * math.sin(6.283 * (t * 5 + j * .3)))
    for j in range(5): P[f"bib{j}"] = r(17 * fan + quiver * .4 * math.sin(6.283 * (t * 4 + j * .3)))
    for k_, n in SIDES:                         # folded feathers lie flat under the arm
        for j in range(6): add(P, f"V{n}{j}", x=-17 * (1 - min(1, fan)))
        for j in range(3): add(P, f"X{n}{j}", x=-20 * (1 - min(1, fan)))
    if m.show == "hornbill" and not m.young: P["pouch"] = ((-6 * fan, 0, 0), (0, -5.5 * fan + 3.6 * (1 - fan), -1.5 * fan + 1.5 * (1 - fan)))
    if m.show == "cassowary": P.update({"drop" + n: r(-8 * fan) for n in "LR"})
    for j in range(3): P[f"crown{j}"] = r(-14 * fan * (1 - .5 * j) + 6 * (1 - fan), quiver * .3 * math.sin(6.283 * (t * 5 + j * .4)))
    for k_, n in SIDES:
        for j in range(3): add(P, f"X{n}{j}", z=k_ * -26 * (1 - fan))
    for n in "LR": lids(m, P, n, lid); P["brow" + n] = r(7 * brow - 5 * fan)
    return P
MENACE = ((.66, .3, -.69), (.42, .86, -.28), (-.1, .28, -.95))
def rest(m): return (REST, REST_L) if m.show == 'canon' else STANCES[m.stance]
def menace(m, u=1, **k):
    """low, wide, mouth open: the other face of the old king"""
    P = pose(m, mixd(rest(m)[0], MENACE, u), .8 * u, left=mixd(rest(m)[1], MENACE, u), body=-13 * u, neck=(-16 * u, -8 * u, 4 * u, 10 * u, 12 * u), head=(6 * u, 0, 0), jaw=27 * u, tail=10 * u, spread=.8 * u, brow=-1.5 * u, **k)
    for n in "RL":
        for j in range(3): add(P, f"C{n}{j}0", x=6 * u, y=(j - 1) * (-9 if n == "R" else 9) * u)
    for j in range(7): add(P, f"ruff{j}", x=26 * u)
    return P
def show(m, u=1, **k): return pose(m, mixd(rest(m)[0], WARN, u), u, left=mixd(rest(m)[1], WARN, u), body=9 * u, neck=(-6 * u, 0, 0, 5 * u, 9 * u), head=(-5 * u, 0, 0), jaw=11 * u, tail=-14 * u, spread=u, **k)
# how it moves: every move gives the bones for a moment t, from 0 to 1 --------------------------------------------------
TAU = 2 * math.pi
def way(t, *ks):
    """smooth path through (moment, value) marks"""
    for (a, v), (b, w) in zip(ks, ks[1:]):
        if t <= b: e = ease(a, b, t); return np.asarray(v, float) * (1 - e) + np.asarray(w, float) * e
    return np.asarray(ks[-1][1], float)
def arm(m, P, k, wrist, hand, hint=(.7, -.75, .25)):
    """two bones to a point: shoulder, elbow, wrist; then the hand looks along `hand`"""
    n = "R" if ("R" in [q for j, q in SIDES if j == k]) else "L"; R, t = m.xf("body", P); p = [m.b[b + n][1] for b in "UFW"]; s = R @ p[0] + t; a, b = (np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[1])); w = A(*wrist).astype(float); v = w - s; L = min(np.linalg.norm(v), a + b - .6); d = v / np.linalg.norm(v); al = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(0, a * a - al * al)); e = A(hint[0] * k, hint[1], hint[2]).astype(float); e = e - (e @ d) * d; e /= np.linalg.norm(e); el = s + d * al + e * h
    aim(m, P, "U" + n, el - s); aim(m, P, "F" + n, s + d * L - el); aim(m, P, "W" + n, hand); return n
def off_floor(m, P):
    """no claw goes into the ground: the wrist gives way, as much as it needs"""
    lo = feet(m, {}) + 1.5
    for n in "RL":
        tips = [(b, m.b[b][2][0]) for j in range(3) for b in (f"~C{n}{j}{i}" for i in (2, 4, 6))]
        def low(): return min(min((R @ (c[0] + c[1] * A(.5, a, e)) + t)[1] for a in (0, 1) for e in (0, 1)) for b, c in tips for R, t in [m.xf(b, P)])
        q = low(); g = 0
        while q < lo and g < 30:
            g += 1; add(P, "W" + n, x=4); w = low()
            if w <= q: add(P, "W" + n, x=-4); add(P, "F" + n, x=4); w = low()
            q = w
    return P
def alive(P, m, t, cyc=2):
    """breath, and everything soft that follows it a little later"""
    b = lambda u: math.sin(TAU * cyc * u); add(P, "body", x=.7 * b(t)); add(P, "neck1", x=-.9 * late(b, t, .05)); add(P, "neck3", x=.8 * late(b, t, .09))
    for j in range(7): add(P, f"ruff{j}", x=2.4 * late(b, t, .06 + .008 * j))
    for j in range(5): add(P, f"bib{j}", x=1.8 * late(b, t, .1 + .012 * j), z=1.4 * math.sin(TAU * (t + .13 * j)))
    for j in range(3): add(P, f"crown{j}", x=3 * late(b, t, .05 + .03 * j), y=2 * math.sin(TAU * (2 * t + .2 * j)))
    for j in range(5): add(P, f"plume{j}", x=1.6 * math.sin(TAU * (t - .06 * j)), y=1.2 * math.sin(TAU * (t + .1 * j)))
    add(P, "tail1", x=1.6 * late(b, t, .16), y=3 * math.sin(TAU * t)); return off_floor(m, P) if m.name == N_ else P
def fingers(P, n, t, amp=9, base=0): [add(P, f"C{n}{j}0", x=base + amp * math.sin(TAU * (t - .13 * j)), y=.35 * amp * (j - 1) * math.sin(TAU * t)) for j in range(3)]; return P
def idle(m, t):
    """looks at its claws one by one, as somebody who has all day; drums them on the belly; then remembers that you are there"""
    up = ease(.03, .15, t) * (1 - ease(.5, .62, t)); you = ease(.74, .79, t) * (1 - ease(.93, 1, t)); turn = way(t, (.12, 0), (.24, -1), (.36, .2), (.48, 1), (.56, 0))[()]
    P = pose(m, neck=(1, -3 * up, 0, 0, 0), head=(-15 * up + 9 * you, 12 * up - 16 * you, 13 * up * (.6 + .4 * turn) - 9 * you), lid=max(blink(t * 84, (4, 47, 72), 4), .1 * up), brow=.9 * you - .5 * up); add(P, "neck2", y=-6 * you); add(P, "neck4", y=6 * up - 8 * you, x=-5 * up); add(P, "body", x=2.4 * up)
    if up > .001:
        Q = {n: v for n, v in P.items()}; arm(m, Q, 1, (24, 92, -84), (-.35, .8 + .1 * turn, -.5), (.9, -.6, .2))
        for b in ("UL", "FL", "WL"): P[b] = tuple(tuple(np.asarray(a, float) * (1 - up) + np.asarray(c, float) * up) for a, c in zip(P[b], Q[b]))
    for j in range(3): add(P, f"CL{j}0", x=26 * up * math.sin(math.pi * np.clip((t - .19 - .1 * j) / .12, 0, 1)), y=(j - 1) * -5 * up)
    d = ease(.6, .64, t) * (1 - ease(.76, .8, t))
    for n in "RL":
        for j in range(3): add(P, f"C{n}{j}0", x=15 * d * max(0, math.sin(TAU * (t * 15 - .17 * j - .1 * (n == "L")))))
    return alive(P, m, t)
def snub(m, t):
    """offended: closes everything at once, turns its face away with the beak up and the eye shut, and opens one eye to see if you are still there"""
    o = 1 - ease(.02, .12, t); a = ease(.1, .24, t); hm = math.sin(math.pi * np.clip((t - .24) / .1, 0, 1)); pk = ease(.52, .56, t) * (1 - ease(.74, .78, t)); hm2 = math.sin(math.pi * np.clip((t - .8) / .1, 0, 1)); P = show(m, .55 * o, quiver=1.4 * o, t=t * 3); add(P, "body", x=2 * a - 2.6 * (hm + hm2)); add(P, "neck0", y=-5 * a); add(P, "neck1", x=3 * a, y=-9 * a); add(P, "neck2", y=-12 * a, x=3 * a); add(P, "neck3", y=-13 * a); add(P, "neck4", y=-13 * a, x=4 * a); add(P, "head", x=15 * a + 5 * (hm + hm2) - 7 * pk, y=(-20 + 15 * pk) * a, z=-9 * pk)
    for n in "LR": q = max(.24, a * (1 - pk * (n == "R"))); lids(m, P, n, q); add(P, "brow" + n, x=16 * pk * (n == "R") - 4 * a)
    for j in range(7): add(P, f"ruff{j}", x=9 * a + 9 * (hm + hm2))
    for n in "RL": fingers(P, n, t * 5, 5 * pk)
    return alive(P, m, t)
SW_UP = ((.8, .5, -.05), (.3, .92, .25), (.05, .85, -.5))
SW_DN = ((-.05, -.12, -.99), (-.5, -.42, -.76), (-.62, -.66, -.42))
def cut(t, a):
    """one slash: how far back the arm goes, how far down it comes, and how much of it is left"""
    return ease(a - .09, a - .02, t) * (1 - ease(a - .01, a + .03, t)), ease(a - .01, a + .03, t) * (1 - ease(a + .09, a + .17, t))
CUT = (.52, .66)
def attack(m, t):
    """patience over: low, wide, mouth open; then one slash with each hand"""
    u = ease(.06, .15, t) * (1 - ease(.88, .98, t)); P = menace(m, u, t=t * 4, quiver=2.6 * u * (1 - ease(.4, .46, t)), lid=blink(t * 80, (3, 77), 4)); w = u * (1 - ease(.36, .44, t)); (u1, d1), (u2, d2) = (cut(t, a) for a in CUT)
    add(P, "head", y=9 * w * math.sin(TAU * 2.2 * t), x=2 * w * math.sin(TAU * 13 * t)); add(P, "jaw", x=3 * w * math.sin(TAU * 16 * t)); add(P, "body", x=9 * (u1 + u2) - 12 * (d1 + d2), y=-13 * u1 + 17 * d1 + 13 * u2 - 17 * d2, m=(0, -2 * (d1 + d2), 7 * (u1 + u2) - 13 * (d1 + d2))); add(P, "neck0", x=5 * (u1 + u2)); add(P, "head", x=8 * (d1 + d2)); add(P, "tail0", y=14 * (d1 - d2))
    arms = lambda a, b: mixd(mixd(mixd(CALM, MENACE, u), SW_UP, a), SW_DN, b)
    for k, n in SIDES:
        a, b = (u1, d1) if n == "R" else (u2, d2)
        if a + b > .01:
            for q, d in zip("UFW", arms(a, b)): aim(m, P, q + n, (d[0] * k, d[1], d[2]))
    return alive(P, m, t)
def soft(m, t):
    """bends down to its chick: collar flat, eyes almost closed"""
    a = ease(.42, .62, t) * (1 - ease(.9, 1, t)); P = show(m, .62 * ease(.04, .14, t) * (1 - ease(.32, .42, t)), t=t * 3, quiver=1.6 * ease(.08, .12, t) * (1 - ease(.3, .36, t)), lid=max(.86 * ease(.6, .68, t) * (1 - ease(.86, .92, t)), blink(t * 80, (30,), 4))); rub = math.sin(TAU * 5 * t) * ease(.62, .66, t) * (1 - ease(.84, .88, t)); add(P, "body", x=-26 * a, y=10 * a); add(P, "neck0", x=-30 * a, y=9 * a); add(P, "neck1", x=-14 * a, y=8 * a); add(P, "neck2", x=8 * a, y=7 * a); add(P, "neck3", x=18 * a, y=6 * a); add(P, "neck4", x=26 * a, y=4 * a); add(P, "head", x=26 * a + 2 * rub, y=5 * rub, z=9 * a + 4 * rub)
    for j in range(7): add(P, f"ruff{j}", x=-12 * a)
    if a > .001:                                # hands go back like folded wings: no claw near the small one
        for k, n in SIDES:
            for q, d in zip("UFW", mixd(rest(m)[n == "L"], ((.62, -.2, .76), (.2, -.42, .88), (.12, -.1, .98)), a)): aim(m, P, q + n, (d[0] * k, d[1], d[2]))
    return alive(P, m, t)
def copy_(m, t):
    """copies the warning, late and with too much will"""
    u = ease(.16, .22, t) * (1 - ease(.4, .46, t)); a = ease(.52, .62, t); hop = abs(math.sin(TAU * 7 * t)) * u; P = show(m, 1.05 * u, t=t * 6, quiver=5 * u); add(P, "body", m=(0, 5 * hop, 0), z=5 * u * math.sin(TAU * 7 * t), y=0); add(P, "head", x=26 * a * (1 - ease(.9, 1, t)) + 8 * u, z=7 * math.sin(TAU * 2 * t)); add(P, "neck0", y=10 * math.sin(TAU * 1.0 * t)); q = max(.8 * ease(.64, .7, t) * (1 - ease(.86, .9, t)), blink(t * 80, (8, 44), 4))
    for n in "LR": lids(m, P, n, q)
    return alive(P, m, t, 3)
def walk(m, d, k=1):
    u = d / (36 * K_ * k / .62); s = lambda a: math.sin(TAU * a); base_ = pose(m, neck=(2 * s(2 * u), 0, 0, 0, -2.4 * s(2 * u)), head=(2 * s(2 * u + .16), 0, 0), tail=2 * s(2 * u - .1)); P = walkP(m, d, k, base_=base_); b = lambda v: s(2 * v)
    add(P, "body", z=2 * s(u), m=(0, 1.2 * abs(s(u)), 0)); add(P, "neck0", z=-2 * s(u)); add(P, "tail0", y=5 * s(u - .12)); add(P, "tail2", y=5 * s(u - .24))
    for j in range(7): add(P, f"ruff{j}", x=6 * late(b, u, .2))
    for j in range(5): add(P, f"bib{j}", x=5 * late(b, u, .24), z=3 * s(u - .15)); add(P, f"plume{j}", x=5 * s(2 * u - .3), y=4 * s(u - .3))
    for j in range(3): add(P, f"crown{j}", x=7 * late(b, u, .16))
    for n, q in (("R", 0), ("L", .5)): add(P, "U" + n, x=5 * s(u + q)); add(P, "W" + n, x=6 * s(u + q - .14)); fingers(P, n, u + q, 5)
    return off_floor(m, P)
def warn(m, t):
    """stands tall, waits, then everything opens at once and shakes"""
    dip = ease(.1, .2, t) * (1 - ease(.2, .3, t)); o = ease(.2, .34, t) + .1 * math.sin(math.pi * ease(.3, .44, t)); o *= 1 - ease(.84, .97, t); q = 3.4 * ease(.32, .4, t) * (1 - ease(.74, .84, t)); P = show(m, min(1.08, o), t=t * 3, quiver=q, lid=blink(t * 60, (5, 56), 4)); add(P, "body", x=-7 * dip); add(P, "neck0", x=-12 * dip); add(P, "head", x=8 * dip, y=6 * math.sin(TAU * 2 * t) * o); add(P, "jaw", x=-6 * q / 3.4 * (.6 + .4 * math.sin(TAU * 9 * t)))
    for n in "RL": fingers(P, n, t * 5, 4 * o)
    return alive(P, m, t)
def comb(m, t):
    """both hands up into the hanging fibre, claws open, then down and in: the claws come out full"""
    U = (.18, .4, .82, 1.0); P = pose(m, neck=(6 * ease(0, .25, t) * (1 - ease(.6, .9, t)), 0, 0, 0, 0), head=(way(t, (0, 0), (.3, 16), (.6, 6), (1, -22))[()], 6 * math.sin(TAU * t), 0), lid=blink(t * 40, (17,), 4)); add(P, "body", x=float(way(t, (0, 0), (.3, 9), (.75, -5), (1, 0))))
    for k, n in SIDES: w = way(t, (0, (k * 20, 58, -86)), (.3, (k * 17, 112, -84)), (.42, (k * 14, 110, -90)), (.8, (k * 17, 56, -84)), (1, (k * 21, 66, -84))); h = way(t, (0, (-k * .1, -.5, -.85)), (.3, (-k * .1, .75, -.7)), (.45, (-k * .15, .15, -1)), (.8, (-k * .25, -.6, -.8)), (1, (-k * .62, -.12, -.78))); arm(m, P, k, w, h); fingers(P, n, t * 2, 3, float(way(t, (0, 0), (.28, 14), (.45, -12), (1, -6))))
    return alive(P, m, t, 1)
def wind(m, t, turns=5):
    """the claws laced: one hand goes over while the other goes under, a figure of eight, and the ball turns between them"""
    a = TAU * turns * t; P = pose(m, neck=(-3, 0, 0, 0, 0), head=(-8 + 2 * math.sin(a), -9 + 6 * math.sin(a - .5), 7 + 5 * math.sin(a * .5)), lid=blink(t * 60, (14, 40), 4)); add(P, "body", x=.8 * math.sin(a), z=1.2 * math.sin(a - .4))
    for k, n in SIDES: f = a + (0 if k > 0 else math.pi); arm(m, P, k, (k * (21 + 4 * math.cos(f)), 66 + 7 * math.sin(f), -84 + 6 * math.cos(f)), (-k * .62, -.12 + .16 * math.cos(f), -.78)); fingers(P, n, turns * t + (0 if k > 0 else .5), 11, -6)
    return alive(P, m, t, 2)
HERE = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    (HERE / "pictures").mkdir(exist_ok=True); M_ = {n: beast(show=n) for n in SHOWS}; y = beast(young=True); f = beast(female=True); [print(n, m.stats()) for n, m in {**M_, "female": f, "young": y}.items()]; view = lambda m, P, yaw: framed(D.items(m, P), yaw, 9, 480, 460)
    sheet([view(m, pose(m), 128) for m in M_.values()] + [view(M_["crane"], show(M_["crane"]), 150), view(M_["crane"], menace(M_["crane"]), 150), view(M_["hornbill"], warn(M_["hornbill"], .5), 150), view(f, pose(f), 128), view(y, show(y), 150)], 5, HERE / "pictures" / "therizinosaurus.webp")
