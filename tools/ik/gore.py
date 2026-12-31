"""Flesh, slime, dried skin, worms, guts, vessels: paint that works like the thing itself (first used on Nyarlathotep the flayed mummy, 2026-12-31). Why each step is there: .synaptic/knowledge/building/flesh-and-slime.md
Three laws do most of it:   veil()  what lies under a skin shows by how thin the skin is, and red comes through first      soak()  wet is darker and stronger in colour      glow_lit()  the shade of flesh is red, not grey
    paint = parchment(...), jerky(), resin(), nightcrawler(...), deepworm(...), gut(...), artery(), veinblue(), sinew(), wetmeat()        paints for mesh.Body.loft, face, sheet
    python3 gore.py [out.png]        a board with a sample of each: try a change there, not on a whole boss"""
import sys, math
from pathlib import Path
import numpy as np
_g = Path(__file__).resolve().parent; sys.path.append(str(_g))
from brush import hx, ramp, mix, sm, fb, vn, vein, warpP, loc, ends, mat, NOT, K_
DRY = hx("0f0806", "26140d", "4d2e1c", "7f5632", "ae8453", "d3b07c", "f0dcb0")                  # skin: black leather .. rust .. parchment .. where it is thinnest and lit
STRING = hx("0e0405", "2a0c0a", "521a14", "7c3222", "a8644a", "d8ac86")                          # muscle that has dried
IVORY = hx("1a110c", "46311f", "806344", "b69a70", "dcc79c", "f4e8c9")
RAW = hx("120305", "340a0c", "611415", "8c2a24", "b45a48", "dca290")                             # fresh and wet
WORM = hx("0b080c", "1c1118", "34202a", "553238", "80564e", "b58c7c", "e4cabc"); PALE = hx("3c2e34", "6c5a60", "9c888a", "c4b2ac", "e2d6cc", "faf4ec")
BOWEL = hx("0c0f0c", "1b2119", "363a28", "4a3038", "7a4350", "b77d7a", "dfb8a6", "f3ddcb")       # dead black-green .. dusky .. sound
EATS = np.array((.55, 1.45, 2.30))                                                               # how greedily skin eats red, green, blue
def veil(under, tint, t, k=1.0):
    """skin of thickness t (0 none, 1 usual, 3 one sees nothing any more) of colour tint over what is under it"""
    T = np.exp(-np.asarray(t, float)[..., None] * EATS * k); o = 1 - T.mean(-1, keepdims=True); return under * T + tint * (.80 * o + .20 * (1 - T))                              # a little of the blue comes back first: that is why veins look blue
def soak(c, w): w = np.clip(w, 0, 2)[..., None]; g = 255 * (np.clip(c, 0, 255) / 255) ** (1 + .34 * w); m = g.mean(-1, keepdims=True); return np.clip(m + (g - m) * (1 + .22 * w), 0, 255)
def slime(c, h, w, P, much=.5, k=2.6, seed=0, tint=(96, 84, 58)):
    """a thick film: it fills what is low until it is level, shines there, and has a pale rim where it ends"""
    lv = (much - .5) * 1.2 + 1.1 * (fb(P, k, 401 + seed, 2) - .5); d = lv - h; in_ = sm(d, .0, .10); c = soak(c, in_ * 1.2); c = mix(c, tint, in_ * np.clip(d * .8, 0, .34)); rim = np.exp(-(d / .045) ** 2); c = mix(c, (226, 214, 188), rim * .34); return c, h + in_ * (lv - h) * .92, w * (1 - in_) + in_ * 2.1 + rim * .5
def glow_lit(c, h, wet, N, U, V_, res, sss=1.0, k=.62, cold=0.):
    """light from the height. In thin or wet flesh the red goes on where green and blue have stopped: the edge of the shade is red"""
    gu = np.gradient(h, axis=0) * res if h.shape[0] > 1 else 0 * h; gv = np.gradient(h, axis=1) * res if h.shape[1] > 1 else 0 * h; gu, gv = np.clip(gu, -3, 3), np.clip(gv, -3, 3)
    n = N - gu[..., None] * U * k - gv[..., None] * V_ * k; n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9); side = N[..., 0] * .5; L = K_ + np.stack((side, 0 * side, 0 * side), -1); L = L / np.linalg.norm(L, axis=-1, keepdims=True); lam = .5 + .5 * (n * L).sum(-1)
    v = np.clip(.36 + .80 * lam, .05, 1.3); s_ = np.asarray(sss, float)[..., None] if np.ndim(sss) else np.full(lam.shape + (1,), float(sss)); c = c * v[..., None] ** (1 + s_ * np.array((-.34, .16, .26)))
    H = np.stack((np.tanh(N[..., 0] * 4) * .46, np.full(h.shape, .60), np.tanh(N[..., 2] * 4) * .66), -1); H = H / np.linalg.norm(H, axis=-1, keepdims=True); s = np.clip((n * H).sum(-1), 0, 1); W_ = np.clip(wet, 0, 2.6); g = s ** 9 * .10 * W_ + s ** 40 * .30 * W_ + s ** 170 * .62 * np.clip(W_ - .4, 0, 2)      # a sheen, a shine, and hard points only where it is really wet; R = np.clip(1 - np.abs(n[..., 2]) - .4, 0, 1) * np.clip(-n[..., 1] + .5, 0, 1) * .10 * np.clip(wet, 0, 2)
    return np.clip(c + g[..., None] * np.array((226, 226, 232)) * .66 + (np.clip(1 - np.abs(n[..., 2]) - .4, 0, 1) * np.clip(-n[..., 1] + .5, 0, 1) * .10 * np.clip(wet, 0, 2))[..., None] * np.array((150, 110, 120)), 0, 255), n
def muck(c, h, w, t, P, y=99., much=.45, k=5.0):
    """earth on something wet: it lies in patches and in the low places, it is dull, and near the floor there is more of it"""
    low = np.clip((14 - y) / 14, 0, 1); m = .55 * fb(P, k, 611, 3) + .45 * fb(P * (1, .35, 1), 1.6, 615, 3) + .24 * low + (much - .5) * .35 - .20 * np.clip(h, -1, 1.2); a = sm(m, .40, .72); f = fb(P, .6, 613, 2) - .5; d = ramp(hx("150c08", "2e1b10", "50321e", "7a5434"), .45 + .7 * f + .3 * (m - .6)); return mix(c, d, a * .70), h + a * (.10 + .3 * f), w * (1 - .85 * a), t * (1 - a)
GRIME = [0.0]                                                                                      # how dirty everything wet is: set it before painting a body (0 clean)
def paint_(f, res=5.0, soil=.4, raw=False):
    """f(q) -> colour, height, wetness, through (how far light goes in, 0..1.6) (, mask of holes). What it leaves on q (q.maps) can go to the game as a real material: gore_maps"""
    def g(q):
        r = f(q); c, h, w, t = r[:4]; P = q.P
        if GRIME[0] and soil < .3: c, h, w, t = muck(c, h, w, t, q.P, q.P[..., 1], GRIME[0])
        u = P[-1, 0] - P[0, 0] if P.shape[0] > 1 else np.array((1., 0, 0)); v = P[0, -1] - P[0, 0] if P.shape[1] > 1 else np.array((0, 1., 0)); u, v = u / (np.linalg.norm(u) + 1e-9), v / (np.linalg.norm(v) + 1e-9); c = soak(c, w * .8); c, n = glow_lit(c, h, w, q.N, u, v, res, t); q.maps = (w, t, (n * u).sum(-1), (n * v).sum(-1))
        if len(r) > 4: c = c.copy(); c[r[4]] = np.nan
        return c
    m = mat(g, res, raw); m.soil = soil; return m
# ---------------------------------------------------------------- dry
def crumple(P, k=2.2, seed=0):
    """what skin and paper do when they dry: flat places that meet in sharp edges. -> height, the edges (0..1)"""
    h, e = 0., 0.
    for i, (q, a) in enumerate(((k, 1.), (k * .46, .55), (k * .21, .30))): v = np.abs(fb(warpP(P, q, q * .5, 601 + seed + i), q, 603 + seed + i * 7, 2, .3) - .5); h = h + a * np.clip(v * 5, 0, 1); e = e + a * sm(v, .034, .0)
    return h / 1.85 - .5, np.clip(e, 0, 1)
def _under(P, over, seed=0):
    """what lies under his skin: bone, dried muscle, or a hollow where something has been eaten"""
    fib = fb(P * (1, .16, 1), .7, 411 + seed, 3) - .5; b = ramp(IVORY, .52 + .5 * (fb(P, 1.6, 413, 3) - .5)); m = ramp(STRING, .46 + 1.0 * fib); k = np.zeros(P.shape[:-1]) + (1. if over == "bone" else 0.) + (sm(fb(P, 5, 415, 2), .47, .56) if over == "mix" else 0); c = b * k[..., None] + m * (1 - k[..., None]); return mix(c, (14, 5, 5), sm(fb(P, 3.6, 417, 3), .56, .70) * (.9 if over == "hollow" else .4)), fib
def skin(P, th, s, dry=.42, over="mix", torn=.0, taut=1.0, up=None, seed=0, resin_=0.0):
    """parchment: a man's skin after three thousand years. dry 0 yellow, 1 black leather; torn 0..1: how much of it is gone; taut: the fine wrinkles run along what is stretched"""
    u, fib = _under(P, over, seed); big, mid = fb(P, 8, 421 + seed, 2) - .5, fb(P, 2.7, 423 + seed, 3) - .5
    d = np.clip(dry + .75 * big + .26 * mid, 0, 1.1); tone = np.interp(d, (0, .30, .62, 1.1), (.84, .67, .38, .08)); A = np.array((1., .62 if taut else 1., 1.)); ch, edge = crumple(P * A, 3.0, seed); fine = fb(P * (1, .5, 1), .42, 425, 2) - .5; cr = np.abs(fb(warpP(P * (1, 1.5, 1), 2.4, 1.4, 427), 2.6, 429, 2) - .5); crease = sm(cr, .040, .0) * sm(fb(P, 5, 428, 2), .42, .56)      # crumpled all over; a few deep creases across the limb
    tint = ramp(DRY, tone + .20 * fine + .40 * ch - .20 * edge - .30 * crease); thin = np.clip(1.05 + 1.3 * mid + .9 * ch + .55 * d, .20, 2.4); c = veil(u, tint, thin)
    c = mix(c, (92, 84, 40), sm(fb(P, 5.5, 431 + seed, 3), .58, .72) * .26); c = mix(c, (72, 30, 48), sm(fb(P, 4.2, 433 + seed, 3), .58, .72) * .36)                      # old bruises: green, plum
    mb = vein(P * (1, .7, 1), 3.4, 435 + seed); c = mix(c, (44, 34, 26), sm(mb, .030, .004) * .50 * sm(fb(P, 6, 437, 2), .40, .60))                                            # the tree of vessels, black under it
    pl = vein(P * (1, .8, 1), 1.45, 439); crack = sm(pl, .022, .003) * sm(d + .2 * mid, .50, .85); c = mix(c, (16, 8, 6), crack * .85); curl = sm(np.abs(pl - .035), .016, 0) * sm(d, .5, .85); c = mix(c, (206, 164, 108), curl * .34)              # where it is oldest it breaks into plates, the edges lift
    h = .95 * ch - .16 * edge + .30 * mid + .12 * fine - .50 * crease - .42 * crack + .22 * curl; w = .16 + .55 * sm(d, .55, .95); thr = np.clip(1.15 - .7 * d, .1, 1.2)
    if up is not None: k = np.clip(up, 0, 1) ** 1.5 * sm(fb(P, 1.4, 441, 3), .40, .62); c = mix(c, (212, 190, 152), k * .48); w = w * (1 - k)                                    # dust lies on it
    if torn > 0:
        e = fb(warpP(P * (1, .55, 1), 2.4, 1.6, 443 + seed), 3.6, 445 + seed, 3); z = np.quantile(e, 0) * 0 + (.70 - .26 * torn); gone = sm(e, z - .004, z + .012); lip = np.exp(-((e - z + .018) / .013) ** 2); far = sm(e, z + .01, z + .07); jr, hj, wj, _ = strings(P, th, s, seed=seed); deep = mix(jr, (18, 5, 5), far * .55); shade_ = np.exp(-((e - z - .012) / .014) ** 2); deep = mix(deep, (10, 3, 3), shade_ * .8)
        c = c * (1 - gone[..., None]) + deep * gone[..., None]; c = mix(c, (228, 194, 142), lip * .72); h = h * (1 - gone) + gone * (hj * .8 - .75) + .55 * lip; w = w * (1 - gone) + wj * gone
    m_ = c.mean(-1, keepdims=True); c = (m_ + (c - m_) * .74) * np.array((.97, 1.0, 1.03))
    if resin_ > 0: c, h, w, thr = pour(c, h, w, thr, P, resin_, seed)
    return c, h, w, thr
def strings(P, th, s, n=11, seed=0, wet=.25):
    """muscle dried to rope: strands apart from each other, dark between, an amber edge where light goes through the thin ones"""
    a = th / (2 * np.pi) * n + .10 * s + .34 * (fb(P * (1, .5, 1), 5, 451 + seed, 2) - .5) * 2 + .10 * np.sin(s * .8 + th * 2); i = np.floor(a); x = a - i; own = np.mod(np.sin(i * 12.99 + 3.1 + seed) * 43758.5, 1); r = np.sqrt(np.clip(1 - ((2 * x - 1) / (.70 + .3 * own)) ** 2, 0, 1)); fi = fb(np.stack((a * 1.2, s * .15, 0 * s), -1) + 60, .30, 453, 2) - .5
    c = ramp(STRING, .30 + .40 * r + .26 * (own - .5) + .55 * fi); c = mix(c, (206, 138, 70), sm(r, .25, .5) * sm(r, .85, .55) * .34); c = mix(c, (190, 168, 128), sm(own, .80, .95) * .55 * r); c = mix(c, (10, 3, 3), sm(r, .30, .02) * .95); return c, .95 * r + .20 * fi, wet + .7 * sm(own, .5, .1), .7 + 0 * r
def pour(c, h, w, thr, P, much=.5, seed=0):
    """black resin of the embalmers: poured from above, it ran and stopped. Thick it is black, at the thin edge honey"""
    Y = P * (1, .24, 1); m = fb(warpP(Y, 2.2, 1.0, 461 + seed), 2.5, 463 + seed, 3) + (much - .5) * .5; t = np.clip((m - .5) * 9, 0, 3); in_ = sm(m, .496, .512); c2 = veil(c, np.array((13., 7, 6)), t * 1.5, 1.5); c2 = mix(c2, (124, 58, 14), np.exp(-((t - .30) / .24) ** 2) * .42); c = c * (1 - in_[..., None]) + c2 * in_[..., None]; hh = h * .35 + .30 + .42 * np.sqrt(np.clip(t / 3, 0, 1)); return c, h * (1 - in_) + hh * in_, w * (1 - in_) + 1.9 * in_, thr * (1 - in_) + .3 * in_
# ---------------------------------------------------------------- wet
def nightcrawler_(q, P, per=2.6, collar=None, tone=0., slimy=.5):
    """the dark earthworm: purple-brown back, flesh-coloured belly, the great vessel along the back with a branch in every ring, and a shimmer that is no colour of its own"""
    W = np.maximum(q.W, .6); per = np.maximum(per, W * .20); y = q.s / per + .10 * np.sin(q.th * 2 + q.seed) + .35 * (fb(P, 6, 471, 2) - .5); x = np.mod(y, 1); i = np.floor(y); own = np.mod(np.sin(i * 78.2 + q.seed) * 43758.5, 1); g = np.minimum(x, 1 - x); groove = np.exp(-(g / .075) ** 2); sub = np.exp(-((np.abs(x - .5) - .17) / .045) ** 2); dome = np.sqrt(np.clip(1 - (2 * x - 1) ** 4, 0, 1))
    big, mid = fb(P, 5, 473, 2) - .5, fb(P, 1.5, 475, 3) - .5; back = np.cos(q.th) + .45 * big + .18 * mid; b = sm(back, -.45, .55)[..., None]; c = ramp(WORM, .36 + tone + .16 * mid + .16 * (own - .5) + .10 * dome); be = ramp(PALE, .46 + .3 * mid + .2 * big); be = veil(np.zeros_like(be) + (128, 24, 28), be, .8 + 1.4 * (dome - .4) + mid); c = c * b + be * (1 - b)
    c = mix(c, (214, 116, 98), groove * .20 * (1 - b[..., 0]) + sub * .05); c = c * (1 - (.62 * groove + .20 * sub)[..., None] * b)
    v = np.abs(np.sin(q.th / 2)) * W * .9 + .25 * (fb(P, 2, 477, 2) - .5); ves = np.exp(-(v / .42) ** 2) * (np.cos(q.th) > 0); br = np.exp(-(((x - .28 - .16 * np.abs(np.sin(q.th)) * np.sign(own - .5)) * per) / .16) ** 2) * sm(np.abs(np.sin(q.th)), .98, .30) * (np.cos(q.th) > -.2); c = mix(c, (120, 10, 18), ves * .80); c = mix(c, (128, 22, 28), br * .42); c = mix(c, (30, 4, 12), np.exp(-((v - .60) / .20) ** 2) * (np.cos(q.th) > 0) * .4)
    h = .52 * dome - .55 * groove - .16 * sub + .22 * ves + .10 * mid; w = 1.35 + .4 * mid; thr = .5 + .8 * (1 - b[..., 0])
    if collar is not None:
        a0, a1 = collar; k = sm(q.s, a0 - .8, a0 + .8) * sm(q.s, a1 + .8, a1 - .8) * sm(np.cos(q.th) + .2 * mid, -.75, -.45); cc = ramp(PALE, .40 + .5 * mid + .16 * dome); cc = veil(np.zeros_like(cc) + (150, 40, 38), cc, 1.0 + 2 * mid); gl = sm(vn(P, .55, 479), .62, .80); cc = mix(cc, (250, 232, 206), gl * .45); c = c * (1 - k[..., None]) + cc * k[..., None]; h = h * (1 - .75 * k) + k * (.55 + .16 * gl); edge = np.exp(-((k - .5) / .16) ** 2); c = mix(c, (110, 34, 40), edge * .45); thr = thr * (1 - k) + 1.3 * k
    ph = q.N[..., 1] * 5.2 + q.N[..., 0] * 3.1 + q.s * .035 + 2 * big; sh = np.stack((np.cos(ph), np.cos(ph + 2.1), np.cos(ph + 4.2)), -1) * .5 + .5; f = np.clip(q.N[..., 1] * .7 + .45, 0, 1) * dome * .30 * b[..., 0]; c = np.clip(c + (sh * np.array((60, 120, 140)) - 18) * f[..., None], 0, 255); return *slime(c, h, w, P, slimy - .1), thr
def deepworm_(q, P, per=2.4, fed=.6, slimy=.45):
    """the pale one from below, that never had a colour: one sees the earth it ate, the vessel, and the loops of its hearts"""
    W = np.maximum(q.W, .6); per = np.maximum(per, W * .19); y = q.s / per + .3 * (fb(P, 6, 481, 2) - .5); x = np.mod(y, 1); i = np.floor(y); own = np.mod(np.sin(i * 51.7 + q.seed) * 43758.5, 1); g = np.minimum(x, 1 - x); groove = np.exp(-(g / .085) ** 2); dome = np.sqrt(np.clip(1 - (2 * x - 1) ** 4, 0, 1)); mid = fb(P, 1.4, 483, 3) - .5; big = fb(P, 5, 485, 2) - .5
    core = np.exp(-(np.abs(np.sin(q.th)) / (.50 + .16 * np.sin(q.s * .7 + 3 * own))) ** 2); fill = sm(fb(P * (1, 1, 1), 2.0, 487, 3) + .5 * core * fed + .16 * (own - .5), .56, .78); un = np.zeros(P.shape) + (150, 104, 104); un = mix(un, (36, 28, 26), fill * .97); un = mix(un, (88, 60, 34), sm(vn(P, .7, 489), .6, .8) * fill * .6)
    lv = np.exp(-(np.sin(q.th / 2) * W / .55) ** 2) * (np.cos(q.th) > 0); un = mix(un, (150, 8, 16), lv); hl = np.exp(-(((x - .5) * per + .5 * np.sin(q.th * 2)) / .24) ** 2) * (own > .45); un = mix(un, (164, 14, 20), hl * .75)
    sk = ramp(PALE, .50 + .34 * mid + .40 * big + .10 * dome) * np.array((1.0, .93, .86)); a = np.clip(.12 + .50 * fill + .55 * lv + .34 * hl * (own > .45) - .30 * groove - .25 * mid, 0, .8); c = sk * (1 - a[..., None]) + un * a[..., None]; c = mix(c, (104, 72, 84), groove * .55); h = .46 * dome - .45 * groove + .12 * mid + .14 * lv; return *slime(c, h, 1.6 + 0 * mid, P, slimy - .1, tint=(150, 136, 120)), .45 + 0 * mid
def gut_(q, P, rot=.5, slimy=.6, seed=0, rise=0.):
    """a bowel that dies from one end: sound, dusky, green, black, and the border between them is sharp. The vessels come from one side, with fat along it"""
    W = np.maximum(q.W, .8); mid, big = fb(P, 1.7, 491 + seed, 3) - .5, fb(P, 6.5, 493 + seed, 2) - .5; per = W * .72; y = q.s / per + .22 * np.sin(q.th + 1.3 * q.seed) + .7 * big; x = np.mod(y, 1); i = np.floor(y); own = np.mod(np.sin(i * 33.3 + q.seed) * 43758.5, 1); dome = np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)); fold = np.exp(-(np.minimum(x, 1 - x) / .10) ** 2)
    r = rot + rise * q.s + 1.05 * big + .16 * (own - .5) + .22 * mid; tone = np.interp(r, (0, .30, .40, .58, .70, .88, 1.05), (.90, .76, .64, .50, .33, .18, .05)); c = ramp(BOWEL, tone + .34 * mid + .12 * (dome - .6)); un = np.zeros(P.shape) + (112, 22, 30); c = veil(un, c, 1.6 + 1.6 * mid + .5 * dome); c = mix(c, (96, 104, 52), sm(r, .56, .66) * sm(r, .92, .74) * .42); c = mix(c, (122, 16, 26), np.exp(-((r - .34) / .035) ** 2) * .55)
    m = -np.cos(q.th); fan = vein(np.stack((q.th * W * .5 * .55, q.s * .9, q.seed * 3 + 0 * q.s), -1), 2.6, 495); vs = sm(fan, .060, .014) * sm(m + .3 * mid, -1.3, .2); c = mix(c, (92, 6, 16), vs * .80 * sm(r, 1.0, .6)); c = mix(c, (20, 16, 22), vs * .8 * sm(r, .55, .8)); f2 = sm(vein(P, 1.2, 497), .030, .004); c = mix(c, (150, 34, 38), f2 * .35 * sm(r, .7, .3))
    fat = sm(vn(P, 1.5, 499) + .5 * (m - .80), .60, .72); c = mix(c, ramp(hx("7a5a22", "b98f3c", "e0c274", "f6e6b0"), .5 + mid * 1.2), fat * .92); bub = sm(vn(P, 1.0, 501), .82, .90) * sm(r, .45, .6); c = mix(c, (150, 146, 110), bub * .45); h = 1.25 * dome - .30 * fold + .30 * vs + .42 * fat + .35 * bub + .12 * mid; c = mix(c, (60, 8, 14), fold * .55); return *slime(c, h, 1.7 + 0 * mid, P, slimy, seed=seed, tint=(112, 104, 58)), 1.0 * sm(r, .8, .2) + .25
def vessel_(q, P, blue=False):
    mid = fb(P, 1.5, 511, 3) - .5; lon = fb(P * (1, .16, 1), .6, 513, 2) - .5
    if blue: be = .5 + .5 * np.cos(q.s * .95 + q.seed); un = np.zeros(P.shape) + (58, 14, 34); c = veil(un, np.zeros(P.shape) + (148, 128, 150), .50 + 1.3 * mid + .5 * (1 - be) + .8 * lon); c = mix(c, (30, 8, 24), sm(mid + .3 * be, .16, .34) * .7); return c, .55 * be + .42 * lon + .3 * mid, 2.0 + 0 * mid, 1.2 + 0 * mid
    un = np.zeros(P.shape) + (124, 16, 20); c = veil(un, np.zeros(P.shape) + (214, 184, 160), .95 + 2.2 * mid + 1.9 * lon); c = mix(c, (56, 4, 8), sm(fb(P * (1, .5, 1), 2.6, 515, 2), .60, .70) * .75); c = mix(c, (130, 12, 18), sm(vein(P, 1.1, 517), .030, .005) * .6); return c, .30 * lon + .42 * mid, 1.9 + 0 * mid, 1.4 + 0 * mid
def cord_(q, P, blood=.6):
    """sinew, wet: white bundles with blood run in between"""
    n = 7; a = q.th / (2 * np.pi) * n + q.s * .10 + .7 * (fb(P, 3, 521, 2) - .5) * 2; i = np.floor(a); x = a - i; own = np.mod(np.sin(i * 12.99 + 1.7) * 43758.5, 1); r = np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)); fi = fb(np.stack((a, s_ := q.s * .14, 0 * s_), -1) + 20, .30, 523, 2) - .5; c = ramp(hx("5a2a24", "a8776a", "dcc0ae", "f6e8da"), .30 + .5 * r + .7 * fi); re = ramp(RAW, .34 + .4 * r + .6 * fi); k = sm(own + 1.1 * (fb(P * (1, .3, 1), 2.2, 525, 3) - .5), 1 - blood - .1, 1 - blood + .12); c = c * (1 - k[..., None]) + re * k[..., None]; c = mix(c, (40, 2, 5), sm(r, .42, .05) * .9); return c, .7 * r + .16 * fi, 1.5 + 0 * r, 1.1 + 0 * r
def meat_(q, P):
    mid = fb(P, 1.5, 531, 3) - .5; big = fb(P, 4.5, 533, 3) - .5; fi = fb(P * (1, .3, 1), .7, 532, 3) - .5; c = ramp(RAW, .44 + .4 * mid + .4 * big + .55 * fi); f = sm(fb(P, 2.4, 535, 3), .54, .70); c = mix(c, (206, 162, 118), f * .5); c = mix(c, (50, 6, 22), sm(vein(P, 2.6, 537), .035, .005) * .7); return *slime(c, .5 * mid + .35 * f + .5 * fi, 1.6 + 0 * mid, P, .6, tint=(120, 40, 34)), 1.2 + 0 * mid
# ---------------------------------------------------------------- the paints
def parchment(dry=.42, over="mix", torn=.3, res=5.0, resin=0., taut=1.0): return paint_(lambda q: skin(loc(q), q.th, q.s, dry, over, torn, taut, q.N[..., 1], int(q.seed) % 7, resin), res, .35)
def jerky(n=11, res=5.0): return paint_(lambda q: strings(loc(q), q.th, q.s, n), res, .3)
def resin(much=.9, res=5.0): return paint_(lambda q: pour(*skin(loc(q), q.th, q.s, .8, "mix", 0), loc(q), much), res, .1)
def oldbone(tone=.56, res=5.0, skinned=.35):
    """ivory gone brown, with rags of skin that stayed on it"""
    def f(q):
        P = loc(q); g = fb(P * (1, .2, 1), 1.0, 541, 3) - .5; mid = fb(P, 3, 543, 3) - .5; cr = sm(vein(P * (1, .22, 1), 4, 545), .014, .002) * .8; pore = sm(vn(P, .5, 547), .80, .93) * sm(ends(q, .3) + .3 * mid, .2, .6); c = ramp(IVORY, tone + .42 * g + .5 * mid - .10 * ends(q, .2)); c = mix(c, (96, 48, 20), sm(fb(P, 4.4, 549, 2), .50, .68) * .50); c = mix(c, (22, 11, 7), cr * .8 + pore * .7); h, w, t = .30 * g + .3 * mid - .4 * cr - .4 * pore, .22 + 0 * g, .5 + 0 * g
        if skinned: m = fb(warpP(P * (1, .5, 1), 2, 1.2, 551), 3.0, 553, 3) + .10 * ends(q, .25); k = sm(m, .60 - .22 * skinned, .612 - .22 * skinned); c2, h2, w2, t2 = skin(P, q.th, q.s, .55, "bone", 0, 1, q.N[..., 1]); lip = np.exp(-((m - .612 + .22 * skinned) / .012) ** 2); c = c * (1 - k[..., None]) + c2 * k[..., None]; c = mix(c, (222, 186, 132), lip * .6); h, w, t = h * (1 - k) + k * (h2 + .5) + .25 * lip, w * (1 - k) + w2 * k, t * (1 - k) + t2 * k
        return c, h, w, t
    return paint_(f, res, .45)
def nightcrawler(per=2.6, collar=None, tone=0., res=4.6, slimy=.5): return paint_(lambda q: nightcrawler_(q, loc(q), per, collar, tone, slimy), res, .12)
def deepworm(per=2.4, fed=.6, res=4.6, slimy=.45): return paint_(lambda q: deepworm_(q, loc(q), per, fed, slimy), res, .12)
def gut(rot=.5, res=4.6, slimy=.6, rise=0.): return paint_(lambda q: gut_(q, loc(q), rot, slimy, rise=rise), res, .15)
def artery(res=5.4): return paint_(lambda q: vessel_(q, loc(q)), res, .1)
def veinblue(res=5.4): return paint_(lambda q: vessel_(q, loc(q), True), res, .1)
def sinew(blood=.6, res=5.4): return paint_(lambda q: cord_(q, loc(q), blood), res, .15)
def wetmeat(res=5.0): return paint_(lambda q: meat_(q, loc(q)), res, .1)
def hung(torn=.5, res=4.4, dry=.30, lit_=1.0):
    """skin stretched in the air with light behind it: amber, the vessels black in it, seams where somebody has sewn it, holes with a hard lip"""
    def f(q):
        P = q.P; mid, big = fb(P, 1.8, 561, 3) - .5, fb(P, 6, 563, 2) - .5; pull = fb(np.stack((q.u * 7, q.v * .7, q.seed * 3.1 + 0 * q.u), -1), .8, 565, 3) - .5; d = np.clip(dry + .9 * big + .3 * mid, 0, 1); tint = ramp(DRY, np.interp(d, (0, .4, 1), (.80, .60, .22)) + .30 * pull); t = np.clip(.75 + 1.5 * mid + .8 * d + .5 * pull, .15, 2.4); far = np.clip(q.v, 0, 1); un = np.zeros(P.shape) + np.array((206., 116, 58)) * lit_; c = veil(un, tint, t + .35); ch, ed = crumple(P, 3.4, 3); c = c * (1 + .34 * ch - .16 * ed)[..., None]; c = mix(c, (112, 30, 22), sm(fb(P, 5, 567, 3), .52, .72) * .42); a_ = (q.u - .5) * 6 + 1.6 * (fb(P, 5, 569, 2) - .5); br = np.minimum(np.abs(a_ - .5 * np.sin(q.s * .3)), np.abs(np.abs(a_) - 1.4 * far - .3 * np.sin(q.s * .5 + 1))); c = mix(c, (44, 14, 12), sm(br, .16 - .08 * far, .02) * .72); v2 = vein(P, 2.0, 571); ve = v2; c = mix(c, (84, 30, 20), sm(v2, .022, .004) * .45)
        m_ = c.mean(-1, keepdims=True); c = m_ + (c - m_) * .76; e = fb(warpP(P, 2.4, 1.7, 573), 3.2, 575, 3) + .16 * sm(q.v, .72, 1.0); z = .74 - .22 * torn; hole = e > z; lip = np.exp(-((e - z + .020) / .016) ** 2); c = mix(c, (38, 16, 9), lip * .55); c = mix(c, (240, 206, 150), np.exp(-((e - z + .045) / .012) ** 2) * .5); return c, .42 * pull + .3 * mid + .6 * ch + .25 * sm(br, .2, 0) + .5 * lip, .30 + 0 * mid, 1.5 + 0 * mid, hole
    return paint_(f, res, .15)
BOARD = [("parchment", lambda: parchment(.30, "mix", .25)), ("old, torn", lambda: parchment(.62, "hollow", .62)), ("resin", lambda: parchment(.5, "mix", .2, resin=.62)), ("strings", jerky), ("bone", oldbone), ("nightcrawler", lambda: nightcrawler(collar=(12, 21))), ("deep worm", deepworm), ("gut, sound", lambda: gut(.18)), ("gut, rotting", lambda: gut(.62)), ("artery", artery), ("vein", veinblue), ("sinew", sinew), ("meat", wetmeat)]
if __name__ == "__main__":
    from PIL import Image, ImageDraw, ImageFont; from mesh import Body, scene
    V = lambda *a: np.array(a, float); n = len(BOARD); B = Body((-100, -4, -20), (100, 48, 20), .8); X = [(i - (n - 1) / 2) * 13.5 for i in range(n)]
    for x, (nm, p) in zip(X, BOARD): w = 5.0 if nm in ("artery", "vein", "sinew") else 9.5; B.loft("a", [V(x, 2, 0), V(x + 1.0, 14, 0), V(x - .8, 28, 0), V(x, 40, 0)], [w * .9, w, w * .96, w * .8], p(), None, 9, (0, .0, -1), (.6, .6), solid=True)
    B.paint(); im = scene(B.quads, {"a": (np.eye(3), np.zeros(3))}, 180, 4, 11, 2000, 600, (0, 21, 0), None, 2, (58, 56, 62)); im = Image.fromarray(im); d = ImageDraw.Draw(im); ft = ImageFont.load_default(22)
    for x, (nm, _) in zip(X[::-1], BOARD): d.text((1000 + x * 11 - 52, 566), nm, fill=(235, 230, 220), font=ft)
    im.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/gore.png")
