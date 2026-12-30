"""Hair and scales for any of our animals, painted and glued.
Painted hair is made of strokes, one by one: wide at the root, thin at the tip, gathered in locks. `cover` thins it until the skin shows.
Glued hair uses the same strokes, so that both read as one coat. A card is closed for its first half and only then opens into tapered tips; nothing is a strip from root to end.
Scales are pebbles of uneven shape that do not overlap, with folds where the animal bends."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paint import *
def vary(c, a, b):
    """not one brown but three: rust, straw and ash, lock by lock"""
    h = noise(np.floor(a), np.floor(b), 0 * a + 17)[..., None]; return np.clip(c * np.where(h < .3, A(1.03, .97, .9), np.where(h > .66, A(.93, .98, 1.06), A(.98, .99, .97))), 0, 255)
def strokes(u, v, dens=1.0, seed=0, W=1.5, L=11, lock=6.5, layers=5, pull=.55, end=None):
    """for each texel: is there a hair, how light it is, how near its tip, which lock. end: where the last hairs of a card stop (an array)"""
    on = np.zeros(u.shape, bool); t = np.zeros(u.shape); q_ = np.zeros(u.shape); g_ = np.zeros(u.shape); lane = np.zeros(u.shape)
    for i in range(layers):
        for sh in (0, .5):                       # two sets of locks, so that no straight gap runs between them
            o = (i * .37 + sh) * lock; g = np.floor((u + o) / lock); c = (g + .5) * lock - o; ph = noise(g, 0 * g + i, 0 * g + seed + 40 * sh); w = W * (1.2 - .1 * i)
            if end is None: rv = (v + ph * L * 3) / L
            else: rv = (v - end(c) * (1 - .22 * ph) + (layers - 1 - i) * L * .22) / L - 1e-6
            row = np.floor(rv); q = rv - row; uu = c + (u - c + .8 * np.sin(v * .21 + 6 * ph) * q) / (1 - pull * q ** 1.4); k = np.floor((uu - c) / w); a = ((uu - c) / w - k) * 2 - 1
            h = noise(k + 31 * g, row, 0 * g + seed + i + 9 * sh); h2 = noise(k + 17 * g, row, 0 * g + seed + i + 60 + 9 * sh); p = 1.05 - np.clip(q / (.7 + .3 * h), 0, 2) ** 2.4
            ok = (np.abs(uu - c) < lock / 2) & (np.abs(a) < p) & (h2 < dens)
            if end is not None: ok &= row < 0
            t = np.where(ok, (h - .5) * .17 + (ph - .5) * .13 + .3 * q ** 1.3 - .09 * (q < .16) - .05 * (a > .45), t); q_ = np.where(ok, q, q_); g_ = np.where(ok, g + 100 * i, g_); on |= ok
    return on, t, q_, g_
def flow(x, y, z, slope):
    """across and along the hair. slope: 0 hangs down, 1.2 lies back along z, negative: towards the front, as on the arms"""
    if flat_ax(x, y, z) == 1 and abs(slope) > .1: return x, z * np.sign(slope) + 0 * x
    return lay(x, y, z, slope)
def hairs(R, tone, slope=.6, cover=None, under=None, seed=0, res=2, **k):
    """painted: hair over skin, or over its own dark undercoat. The coat throws a shadow on the skin at its edge"""
    def f(x, y, z):
        u, v = flow(x, y, z, slope); c0 = 9.0 if cover is None else cover(x, y, z); d = np.clip(c0, 0, 1); on, t, q, g = strokes(u, v, d, seed, **k); T = tone(x, y, z)
        c = vary(ramp(R, np.clip(T + t, 0, .99)), g, 0 * g); dark = ramp(R, np.clip(T - .15 + .08 * (noise(np.floor(u), np.floor(v / 5), 0 * u + seed) - .5), 0, .99))
        base = dark if under is None else np.where((d > .8)[..., None], dark, under.f(x, y, z) * (1 - .5 * np.clip((c0 + .45) / .6, 0, 1))[..., None]); return np.where(on[..., None], c, base)
    return Paint(f, res)
def alone(m):
    """what to cut: everything without colour, and texels that hang from nothing"""
    if m.ndim == 2 and min(m.shape) > 2: q = np.pad(m, 1).astype(int); m = m & (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] > 1)
    return ~m
def card(R, tone, uv, l, w, seed=0, res=2, shut=.5, short=.3, **k):
    """glued: closed near the root, locks that thin out at the end. The outline is made of the hairs themselves"""
    def f(x, y, z):
        u, v = uv(x, y, z); edge = lambda c: l * (1 - short * np.clip((np.abs(c) / (w / 2)) ** 2, 0, 1)); on, t, q, g = strokes(u + 50, v, 1, seed, end=lambda c: edge(c - 50), **k); T = tone(x, y, z)
        c = vary(ramp(R, np.clip(T + t + .1 * v / l, 0, .99)), g, 0 * g); dark = ramp(R, np.clip(T - .13 + .08 * (noise(np.floor(u), np.floor(v / 4), 0 * u + seed) - .5), 0, .99)); base = v < edge(u) * shut * (.85 + .3 * noise(np.floor(u / 2), 0 * u, 0 * u + seed))
        side = np.abs(u) > w / 2 * (1 - .16 * np.clip(v / l, 0, 1) - .1 * noise(np.floor(v / 3), 0 * v, np.sign(u) + seed)); return put(np.clip(np.where(on[..., None], c, dark) * np.where(v < l * .08, .7, 1)[..., None], 0, 255), alone((on | base) & ~side), NOT)
    return Paint(f, res)
def shell(R, tone, slope, n, cover=None, seed=0, res=2, skip=2, dens=(.78, .5, .3), W=1.8, L=9):
    """a second skin a little further out, with holes: only hairs, fewer in each layer. It gives depth to a plain surface, costs no bones and moves with the body. skip: the axis of the faces nobody sees"""
    def f(x, y, z):
        if flat_ax(x, y, z) == skip: return np.full(x.shape + (3,), np.nan)
        u, v = flow(x, y, z, slope); d = dens[n - 1] * (1 if cover is None else np.clip(cover(x, y, z), 0, 1)); on, t, q, g = strokes(u + 3 * n, v + 4 * n, d, seed + n, W=W, L=L, layers=2, pull=.45); on &= d > .3 * dens[n - 1]; return put(vary(ramp(R, np.clip(tone(x, y, z) + .04 * n + t, 0, .99)), g, 0 * g), alone(on), NOT)
    return Paint(f, res)
def fin(R, t0, h, z0, y0, seed=0, res=2, way=1):
    """hair along a crest, seen from the side: rooted in the coat, swept back, the outline made of locks"""
    def f(x, y, z):
        up, b = y - y0, (z - z0) * way; s = 1.15; along = up * 1.25 + 0 * b; across = b - up * s; on, t, q, g = strokes(across + 40, along, 1, seed, W=2.1, L=h * .8, layers=4, lock=6, end=lambda c: h * 1.25 * (.62 + .38 * noise(np.floor(c / 6), 0 * c, 0 * c + seed)))
        base = up < h * (.34 + .12 * noise(np.floor(across / 3), 0 * up, 0 * up + seed)); return put(np.where(on[..., None], vary(ramp(R, np.clip(t0 + t + .1 * up / h, 0, .99)), g, 0 * g), ramp(R, np.clip(t0 - .1 + 0 * up, 0, .99))), alone(on | base), NOT)
    return Paint(f, res)
def blade(R, tone, uv, l, w, seed=0, res=2.5, root=.72):
    """one broad filament, as in Beipiaosaurus: a single stiff band with a pale midline, dark at the root, that narrows in its last third"""
    def f(x, y, z):
        u, v = uv(x, y, z); q = v / l; a = np.abs(u) / (w / 2); lim = np.where(q > .55, 1 - np.clip((q - .55) / .47, 0, 1) ** 1.8, 1) * np.where(q < .12, .7 + 2.5 * q, 1); h = noise(np.floor(v / 4), 0 * u, 0 * u + seed)
        c = vary(ramp(R, np.clip(tone(x, y, z) - .1 + .46 * q + (h - .5) * .06 - .12 * (a > .62) + .1 * (a < .24), 0, .99)), 0 * u + seed, 0 * u); return put(np.clip(c * np.where(q < .14, root, 1)[..., None], 0, 255), a > lim, NOT)
    return Paint(f, res)
def vane(R, t0, uv, l, w, seed=0, res=2, dark=None, band=.8):
    """a real feather, for the animals that have them: a closed vane with a round end, a thin shaft, barbs that slant to the edge and two or three small splits. dark: the ramp of the end, from `band` on"""
    def f(x, y, z):
        u, v = uv(x, y, z); q = np.clip(v / l, 0, 1.2); a = np.abs(u) / (w / 2); sd = np.sign(u); b = v - np.abs(u) * 1.1; g = np.floor(b / 1.1); h = noise(g, sd, 0 * g + seed); h2 = noise(np.floor(b / 5), sd, 0 * g + seed + 3)
        lim = np.interp(q, (0, .1, .35, .8, .92, .98, 1.03), (.3, .55, .86, 1, .84, .52, 0)) - .05 * h; split = (h2 > .72) & (np.mod(b, 5) < .8) & (a > .5) & (q > .3)
        c = ramp(R, np.clip(t0 + .16 * q + (h - .5) * .1 - .16 * (a > lim - .13) + .06 * (sd > 0), 0, .99))
        if dark is not None: c = np.where((q > band + .05 * (h2 - .5) + .05 * a)[..., None], ramp(dark, np.clip(.45 + (h - .5) * .16 - .12 * (a > lim - .13), 0, .99)), c)
        c = np.where((np.abs(u) < .42)[..., None], ramp(R, np.clip(t0 + .3 - .22 * q + 0 * u, 0, .99)), c); return put(np.clip(c * np.where(q < .06, .7, 1)[..., None], 0, 255), (a > lim) | split, NOT)
    return Paint(f, res)
def swell(u, v, k, seed=0):
    """slow light and shade, without steps"""
    a, b = u / k, v / k; i, j = np.floor(a), np.floor(b); f, g = a - i, b - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); n = lambda p, q: noise(p, q, 0 * p + seed + 70); return (n(i, j) * (1 - f) + n(i + 1, j) * f) * (1 - g) + (n(i, j + 1) * (1 - f) + n(i + 1, j + 1) * f) * g
def pebbles(R, tone, size=2.2, res=2.2, seed=0, big=.12, folds=(), sl=0, amp=.09, seam=.74):
    """uneven round scales that touch and do not overlap, each a small dome with light on its upper side and a dark seam round it: about six texels each, or they turn into noise; a few larger ones; folds: (function of the place -> distance across the fold in units, strength 0..1)"""
    def f(x, y, z):
        u, v = lay(x, y, z, sl); U, V = u / size, v / size; iu, iv = np.floor(U), np.floor(V); d1 = np.full(u.shape, 9.0); d2 = d1.copy(); id_ = np.zeros(u.shape); hy = np.zeros(u.shape)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                a, b = iu + i, iv + j; n1, n2, n3 = (noise(a, b, 0 * a + seed + s) for s in (1, 2, 3)); d = np.hypot(U - a - .5 - .62 * (n1 - .5), V - b - .5 - .62 * (n2 - .5)) - .26 * (n3 < big); near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); hy = np.where(near, V - b - .5 - .62 * (n2 - .5), hy); id_ = np.where(near, n3 + .001 * n1, id_); d1 = np.where(near, d, d1)
        e = d2 - d1; big_ = id_ < big; t = tone(x, y, z) + (id_ - .5) * amp + .06 * big_ + .16 * (swell(u, v, 11, seed) - .5); dome = 1.07 - .22 * np.clip(d1, 0, .8) ** 1.5 - .12 * hy; k = np.where(e < .5 / (size * res) + .06, seam, dome)
        for g in folds: w, s = g(x, y, z); k = k * (1 - .66 * s * np.exp(-(w / .62) ** 2)) * (1 + .34 * s * np.exp(-((w - 1.3) / .7) ** 2)) * (1 - .2 * s * np.exp(-((w + 1.3) / .9) ** 2))
        warm = (swell(u, v, 14, seed + 5) - .5)[..., None] * A(.12, .02, -.12) + 1; return np.clip(ramp(R, np.clip(t, 0, .99)) * k[..., None] * warm, 0, 255)
    return Paint(f, res)
def lit(p, *spots, lo=.5, hi=1.4):
    """light and shade laid over a skin, so that the forms read: each spot is (axes, middle, reach, how much). axes: which of x, y, z it looks at"""
    def f(x, y, z):
        q = (np.abs(x), y, z); k = np.ones(x.shape)
        for ax, at, far, m in spots: k = k + m * np.exp(-sum(((q[a] - c) / r) ** 2 for a, c, r in zip(ax, at, far)))
        return p.f(x, y, z) * np.clip(k, lo, hi)[..., None]
    return Paint(f, p.res)
def waves(ax, step, amp=1.0, at=None, far=9, seed=0):
    """folds across a limb. ax: the axis the limb runs along; at: only round this place"""
    def g(x, y, z):
        p = (x, y, z); s, o = p[ax], p[2 if ax == 1 else 1]; q = s + 1.1 * np.sin(o * .42 + seed) + .5 * np.sin(o * 1.1 + x * .6); n = np.floor(q / step); w = (q / step - n - .5) * step; k = amp * (.45 + .55 * noise(n, 0 * n, np.floor((o + x) / 7) + seed)); return w, k * (1 if at is None else np.exp(-((s - at) / far) ** 2))
    return g
