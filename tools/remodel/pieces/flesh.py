"""Flesh, hair and eyes for any animal of kit.py. No measure of any animal here.
Use: from flesh import *   Then the ramps and the tables of your animal. Which piece for what: README.md"""
import math
from hair import *
SKIN = hexs("151113", "241d1f", "372d2f", "504243", "6e5c5b"); CLAW = hexs("2a211c", "5d4c38", "a8926a", "e0cc9c", "fbf1d4"); TOOTH = hexs("93794c", "c4ab78", "e6d6ae", "f3e8cc", "fbf4e2"); MOUTH = hexs("2a0d11", "44171b", "642a2c", "8a4644")
# ---- paint that knows where it is on the animal: fn(P, N) -----------------------------------------------------------------------------------
def shade(R, t):
    """a ramp without steps: soft wide shades do not turn into camouflage"""
    t = np.clip(t, 0, 1) * (len(R) - 1); i = np.minimum(t.astype(int), len(R) - 2); return R[i] + (R[i + 1] - R[i]) * (t - i)[..., None]
def blend(a, b, w): w = np.clip(w, 0, 1)[..., None]; return a * (1 - w) + b * w
def soft(P, size, seed=0):
    """slow cloudy change, 0 to 1"""
    q = P / size + seed * 7.3; b = np.floor(q); f = q - b; f = f * f * (3 - 2 * f); o = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): o = o + noise(b[..., 0] + i, b[..., 1] + j, b[..., 2] + k) * np.where(i, f[..., 0], 1 - f[..., 0]) * np.where(j, f[..., 1], 1 - f[..., 1]) * np.where(k, f[..., 2], 1 - f[..., 2])
    return o
def rise(q, a, b): q = np.clip((q - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
def blob(P, c, r_):
    """a soft patch round a point, the same on both sides"""
    return np.exp(-(((np.abs(P[..., 0]) - c[0]) / r_[0]) ** 2 + ((P[..., 1] - c[1]) / r_[1]) ** 2 + ((P[..., 2] - c[2]) / r_[2]) ** 2))
def light(P, spots):
    """light and shade by areas: (centre, size, strength); above 0 lit, below 0 dark"""
    k = np.ones(P.shape[:-1])
    for c, r_, s in spots: k = k + s * blob(P, c, r_)
    return np.clip(k, .3, 1.6)
def fold(c, u, v, pts, w, k):
    """a crease: a dark line with a lit edge on its lower side. pts run from front to back"""
    P = np.array(pts, float); d = np.full(u.shape, 99.); side = u * 0; run = u * 0; n = len(P) - 1
    for i in range(n):
        a, e = P[i], P[i + 1] - P[i]; t = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / (e @ e), 0, 1); x, y = u - a[0] - t * e[0], v - a[1] - t * e[1]; h = np.hypot(x, y); near = h < d
        d = np.where(near, h, d); side = np.where(near, np.sign(y), side); run = np.where(near, (i + t) / n, run)
    s = np.sin(np.clip(run, .03, .97) * math.pi) ** .5; return c * (1 - k * s * np.exp(-(d / w) ** 2) + .4 * k * s * np.exp(-((d - 2 * w) / w) ** 2) * (side < 0))[..., None]
def skin(fn, res, R=I, piv=Z):
    """paint that knows where it is on the animal, also on a box with its own turn. fn(P, N): places, and the way the face looks (without its sign)"""
    R, piv = np.asarray(R), A(*piv)
    def f(x, y, z): return np.clip(fn((np.stack([x, y, z], -1) - piv) @ R.T + piv, R[:, flat_ax(x, y, z)]), 0, 255)
    return Paint(f, res)
def slant(m, n, par, piv, turn, boxes, fn, res):
    """boxes with one turn of their own (not a bone), painted with the same skin as what they lie on"""
    p = skin(fn, res, rot(*turn), piv); m.turn(n, par, piv, [bar(*b, p) for b in boxes], turn)
def combed(u, v, L=5.5, seed=0):
    """short hair seen at a few texels for each unit: lanes one hair wide that lie in tufts, each hair dark at the root and light at the tip. Gives the change of tone, and the tuft"""
    g = np.floor(u / 5 + .35 * np.sin(v * .31)); uu = u + 1.1 * np.sin(v * .42 + 6 * noise(g, 0 * g, 0 * g + seed)); lane = np.floor(uu); a = noise(lane, 0 * g, 0 * g + seed + 1); l_ = L * (.7 + .6 * a)
    q = v / l_ + 5 * noise(lane, 0 * g, 0 * g + seed + 2); row = np.floor(q); q = q - row; tuft = noise(g, np.floor(v / L / 2 + 3 * noise(g, 0 * g, 0 * g)), 0 * g + seed + 4)
    return .2 * (np.minimum(q / .8, 1) - .55) + .13 * (noise(lane, row, 0 * g + seed + 3) - .5) + .08 * (tuft - .5), tuft
GRAIN = 1.0                                          # hairs for each unit, with the texels: only the trial of densities changes it
def pelt(P, N, D_, coats, s=2.0, amp=1.0, seed=0):
    """short dense hair combed along D_. coats: (ramp, tone, where 0..1), each over the one before; their borders are made of hairs"""
    s = s * GRAIN; D_ = np.asarray(D_(P.reshape(-1, 3).mean(0)) if callable(D_) else D_, float); d = D_ - N * (N @ D_)
    if np.linalg.norm(d) < .25 * np.linalg.norm(D_): d = A(0, -1, 0) - N * -N[1]
    if np.linalg.norm(d) < .1: d = A(0, 0, 1.)
    d = d / np.linalg.norm(d); t, g = combed((P @ np.cross(N, d)) * s + 50, (P @ d) * s, 9, seed); t = t * amp; c = None
    for R, T, w in coats: k = shade(R, T + t); c = k if c is None else blend(c, k, rise(w + 1.1 * t, .3, .7))
    return c * (1 + (g - .5)[..., None] * A(.05, 0, -.06))
def barrel(P, yc, hx, hy):
    """1 on top of a round body, -1 under it: shades stepped boxes as one round thing"""
    a, b = P[..., 0] / hx, (P[..., 1] - yc) / hy; return b / np.maximum(np.hypot(a, b), .3)
def ball(u, v, iris, r_=1.0, wide=.36, slit=True, lit_=1.0):
    """an eye, u along the head to the nose, v up, 1 = edge of the opening. Threads of two hues, dark ring, pupil, shade of the lid from above, one light. r_: size of the iris"""
    q = np.hypot(u, v) / r_; a = np.arctan2(v, u); thr = noise(np.floor(a * 9), 0 * a, 0 * a + 3) - .5; c = shade(iris, .78 - .5 * q ** 2 + .3 * thr - .35 * v)
    c = c * (1 - .72 * rise(q, .78, .98))[..., None]; w = wide * np.sqrt(np.clip(1 - (v / r_ / .86) ** 2, 0, 1)); pup = (np.abs(u) / r_ < w) if slit else q < wide
    c = put(c, pup, A(9, 7, 8)); c = c * (1 - .4 * rise(v, .35, .95))[..., None]; return put(c, np.hypot(u - .36, v - .42) < .2 * lit_, A(250, 250, 240))
def opening(u, v): return (np.abs(u / 1.06) ** 2.4 + np.abs(v / .98) ** 2.4) ** (1 / 2.4)
def nail(z0, z1, res=3, R=None):
    """a claw along -z, from root z0 to point z1: dark skin at the root, growth lines, light along the top, worn pale point"""
    R = CLAW if R is None else R
    def f(x, y, z): q = np.clip((z0 - z) / (z0 - z1), 0, 1); n = noise(np.floor(x * 3), np.floor(y * 3), 0 * z); c = shade(R, .1 + .85 * q + .16 * (n - .5)); return c * np.where(np.mod(q * (z0 - z1) * 1.1, 1) < .22, .86, 1)[..., None]
    return Paint(f, res)
def enamel(root, tip, ax=1, res=3):
    """a tooth: tartar at the gum, fine upright flutes, clean point"""
    def f(*p): q = np.clip((p[ax] - root) / (tip - root), 0, 1); a = p[0] if np.ptp(p[0]) > .01 else p[2]; n = noise(np.floor(a * 3), 0 * a, 0 * a + 4); return shade(TOOTH, .36 + .6 * rise(q, -.1, .8) + .14 * (n - .5)) * np.where((q > 0) & (q < .12), .8, 1)[..., None]
    return Paint(f, res)
def flesh(res=3, R=None, seed=0):
    """gum, palate, tongue: wet, with a slow change of tone"""
    def f(x, y, z): P = np.stack([x, y, z], -1); n = soft(P, 1.1, seed); return shade(MOUTH if R is None else R, .2 + .6 * n) * np.where(n > .8, 1.22, 1)[..., None]
    return Paint(f, res)
def leather(P, tone, seed=0):
    """bare skin of nose, pads and fingers: small grains with soft seams"""
    a = noise(*np.moveaxis(np.floor(P * 1.7), -1, 0)); return shade(SKIN, tone + .22 * (a - .5) + .3 * (soft(P, 1.3, seed) - .5))
# ---- paint by box: f(x, y, z), with a slope of the hair ------------------------------------------------------------------------------------
def over(c, col, m): return c + (col - c) * np.clip(m, 0, 1)[..., None]
def spot(a, b, ca, cb, ra, rb): return np.exp(-((a - ca) / ra) ** 2 - ((b - cb) / rb) ** 2)
def grain(x, y, z, k=2.0, seed=0): return noise(np.floor(x * k), np.floor(y * k), np.floor(z * k) + seed) - .5
def fleece(x, y, z, tone, slope, dens=None, under=None, seed=0, deep=.12, hue=1.0, **k):
    """hair by hair. tone(x, y, z, t) gives the colour, t the light of each hair, so one coat can hold several palettes. dens: 1 thick, 0 bare; under: the skin"""
    u, v = flow(x, y, z, slope); d = np.ones(x.shape) if dens is None else np.clip(dens, 0, 1); on, t, q, g = strokes(u, v, d, seed, **k)
    c = tone(x, y, z, t); c = c + (vary(c, g, 0 * g) - c) * hue; low = tone(x, y, z, -deep + .06 * (noise(np.floor(u), np.floor(v / 4), 0 * u + seed) - .5))
    if under is not None: low = np.where((d > .8)[..., None], low, under * (1 - .16 * np.clip(d * 2.2, 0, 1) * (d < .8))[..., None])
    return np.where(on[..., None], c, low)
def nap(x, y, z, tone, slope, dens=None, under=None, seed=0, W=1.0, L=6, hue=.25):
    """short fur that reads even at two texels a unit: broad overlapping tufts, dark at the root, light at the tip, no locks. Same use as fleece"""
    u, v = flow(x, y, z, slope); d = np.ones(x.shape) if dens is None else np.clip(dens, 0, 1); T = np.full(x.shape, -.16); on = np.zeros(x.shape, bool); G = np.zeros(x.shape)
    for i in range(4):
        c = np.floor(u / W + i * .5); a = np.mod(u / W + i * .5, 1) * 2 - 1; rv = v / L + noise(c, 0 * c, 0 * c + seed + i) * 5 + i * .25; row = np.floor(rv); q = rv - row; h, h2 = noise(c, row, 0 * c + seed + i), noise(c, row, 0 * c + seed + i + 50)
        ok = (np.abs(a) < 1.02 - q ** 3) & (h2 < d); T = np.where(ok, (h - .5) * .2 + .26 * q - .14, T); G = np.where(ok, h2 * 9, G); on |= ok
    c = tone(x, y, z, T); c = c + (vary(c, np.floor(G), 0 * G) - c) * hue; return c if under is None else np.where((on | (d > .85))[..., None], c, under)
def crease(col, s, y, lines):
    """each line: points (s, y), then width and depth. A dark line, a lit edge under it (or behind it when it runs upright)"""
    for *pts, w, k in lines:
        P = A(*pts); up = np.ptp(P[:, 1]) > np.ptp(P[:, 0]); u, v = (y, s) if up else (s, y); q, o = (P[:, 1], P[:, 0]) if up else (P[:, 0], P[:, 1]); i = np.argsort(q); q, o = q[i], o[i]
        d = (v - np.interp(u, q, o)) * (-1 if up else 1); t = (u - q[0]) / (q[-1] - q[0]); f = np.where((t > 0) & (t < 1), np.sin(np.clip(t, .03, .97) * math.pi) ** .5, 0)
        col = col * (1 - k * f * np.exp(-(d / w) ** 2) + .42 * k * f * np.exp(-((d + 2.1 * w) / (1.1 * w)) ** 2))[..., None]
    return col
def hide(x, y, z, t, R, seed=0, k=1.5):
    """bare skin: small soft bumps, two hues in patches"""
    b = noise(np.floor(x * k), np.floor(y * k), np.floor(z * k) + seed) - .5; w = swell(z + x, y, 6, seed)[..., None] - .5; return shade(R, t + .1 * b + .06 * grain(x, y, z, 2.6, seed)) * (1 + w * A(.16, -.02, -.08))
def talon(R, piv, L, seed=0, res=2, w=5):
    """a claw painted whole over its pieces: dark root under a cuticle, growth lines, a lit ridge, a worn pale point"""
    x0, y0, z0 = piv
    def f(x, y, z):
        q = np.clip((z0 - z) / L, 0, 1); a = x - x0; n = noise(np.floor(a * 1.5), np.floor((y - y0) * 1.2), 0 * x + seed) - .5; ring = np.mod(z0 - z + .5 * np.sin(a * 1.3 + seed), 2.6) < .5
        t = .04 + .86 * q ** 1.1 + .1 * n + .07 * np.clip((y - y0) / 3, -1, 1) + .1 * np.exp(-(a / (w * .16)) ** 2) * (y > y0); c = shade(R, t) * np.where(ring & (q < .8), .93, 1)[..., None]
        chip = (q > .82) & (noise(np.floor(z * 1.5), np.floor(a * 1.5), 0 * x + seed + 4) > .62); return np.clip(put(c, chip, shade(R, .98 + 0 * q)) * (1 - .5 * np.exp(-(q / .05) ** 2))[..., None], 0, 255)
    return Paint(f, res)
def eyeball(s, v, R, r=2.1, pupil=1.12, rim=2.6, skin=None, seed=0):
    """a round open eye in paint. s towards the snout, v up, both from its middle. Light comes from the sky: shade at the top, a glow at the bottom, one small light"""
    d = np.hypot(s, v); an = np.arctan2(v, s); th = noise(np.floor(an * 7), 0 * d, 0 * d + seed) - .5; c = shade(R, .62 + .16 * th - .5 * np.clip((d - .62 * r) / (.38 * r), 0, 1) ** 1.6 + .2 * np.clip(-v / r, -1, 1) + .12 * np.exp(-((d - pupil - .3) / .3) ** 2))
    c = put(c, d < pupil, A(9, 6, 6)); c = put(c, np.hypot(s - .38 * r, v - .42 * r) < .2 * r, A(255, 251, 240)); c = put(c, np.hypot(s + .4 * r, v + .45 * r) < .1 * r, shade(R, .99 + 0 * d))
    c = put(c, d > r, A(17, 11, 11)); c = put(c, (d > r * .98) & (np.hypot(s - rim * .98, v + .35) < .62), A(150, 62, 58)); return c if skin is None else np.where((d > rim)[..., None], skin, c)
def parted(s, v, open_, half=2.75, y0=-.45):
    """what two lids leave open, held at both corners. -> where skin is, distance to the edge of the lid. open_ 0 shut, 1 wide"""
    b = np.cos(np.clip(s / half, -1, 1) * math.pi / 2); up, lo = y0 - .6 * b * (1 - open_) + 2.7 * open_ * b, y0 - .6 * b * (1 - open_) - 1.75 * open_ * b; return (v > up) | (v < lo) | (np.abs(s) > half), np.minimum(np.abs(v - up), np.abs(v - lo)), up
def at(T, s): return [float(np.interp(s, T[:, 0], T[:, i])) for i in range(1, T.shape[1])]
def slices(T, E, tiers, z0, f):
    """a tapered part from a table (s, width, low, high): each slice in tiers (from, to, share of the width)"""
    o = []
    for a, b in zip(E[:-1], E[1:]): w, lo, hi = at(T, (a + b) / 2); h = hi - lo; o += [cube(0, lo + h * p - .1 * (p > 0), lo + h * q, z0 - b, z0 - a + .1, w * k, f) for p, q, k in tiers]
    return o
