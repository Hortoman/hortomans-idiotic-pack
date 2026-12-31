"""What Humbaba 2.0 is made of. Four materials far apart in tone, so that he can be read small: waxy yellow bowel, near black hide, wet red meat, old ivory. look(C, I, P, n, edge, hollow, oc) -> colour, height, wetness (below 0: it shines by itself)"""
from sculpt import *
from brush import hx, ramp, mix, sm, fb, vn, vein, warpP, bone as _bone, gilt, BONE, MEAT, GOLD, TOOTH
GUT = hx("140c07", "43301a", "82693c", "b39f68", "d3c594", "eee4c0"); LIVE = hx("14080a", "4a2222", "8c5148", "c08a76", "dfb79e", "f6e2cc"); ROT = hx("10130c", "2a3020", "515a3a", "7b8358", "a3a67c")
HIDE = hx("060505", "14100f", "2a211d", "463930", "6e5d4d", "a3917a"); RED = hx("0c0204", "2c060a", "611115", "94231f", "bd4a3a", "e6a084"); SIN = hx("3a1814", "84503f", "c29a7c", "e6d0b0", "faf0dc")
MUCK = hx("0c0604", "20110a", "3c2311", "593619", "7a5128"); DRY = hx("0e0a0a", "2b221c", "5c4d3c", "93805f", "c3b088", "ebdfbf"); TAR = hx("020104", "07050d", "0f0a1a", "20143c", "4a2f86", "9a78e0"); STEEL = hx("0b0c10", "23262d", "464b55", "757c88", "b3bac4", "eef2f6"); GRIP = hx("0e0504", "2c100b", "521f12", "7c3a20", "a8683c")
class Look:
    """spots of blood and dung: (place, how far, how much). ph: which body"""
    def __init__(s, ph, blood=(), muck=(), tar=()): s.ph, s.blood, s.muck, s.tars = ph, blood, muck, tar; s.b0, s.m0 = {0: (.10, .16), 1: (.17, .33), 2: (.30, .10), 3: (.16, 0), 4: (.40, 0)}[ph]             # how filthy he is where nothing in particular has happened
    def near(s, P, L, down):
        w = np.zeros(len(P))
        for p, r, a in L: d = P - np.asarray(p, float); d = d * np.stack((np.ones(len(P)), np.where(d[:, 1] < 0, down, 1.4), np.ones(len(P))), 1); w = np.maximum(w, np.clip(1 - np.linalg.norm(d, axis=1) / r, 0, 1) * a)
        return w
    def __call__(s, C, I, P, n, e, o, oc):
        c, h, w = np.zeros(P.shape), np.zeros(len(P)), np.zeros(len(P)); soil = np.zeros(len(P))
        for i, m in enumerate(C.mats):
            k = I.mat == i
            if k.any(): J = NS(**{a: b[k] for a, b in vars(I).items()}); r = getattr(s, m)(C, J, P[k], n[k], e[k], o[k]); c[k], h[k], w[k] = r[:3]; soil[k] = r[3] if len(r) > 3 else .8
        raw = w < 0
        # dirt, the way a photograph has it: uneven at every size, first in the hollows, then running down
        run = fb(P * (1, .13, 1), .9, 301, 3) * .65 + fb(P * (1, .10, 1), 2.2, 303, 2) * .35; big = fb(P, 5.5, 305, 3); fine = fb(P, 1.3, 307, 3)
        g = 1 + soil * ((big - .5) * .85 + (fine - .5) * .55); q = c * g[:, None]
        if s.muck: a = np.clip((np.maximum(s.near(P, s.muck, .30), s.m0) * 1.05 + (run - .5) * 2.1 + (fine - .5) * 1.2 + .35 * o - .52) * 5, 0, 1) * np.clip(soil * 1.3, 0, 1); q = q * (1 - a[:, None] * .94) + ramp(MUCK, .46 + 1.3 * (fine - .5) + .25 * e) * a[:, None] * .94; h = h + .35 * a * fine; w = w * (1 - a) + 1.0 * a
        if s.blood:
            b = np.maximum(s.near(P, s.blood, .42), s.b0); k = b * 1.05 + (run - .5) * 1.9 + (big - .5) * 1.1 + (fine - .5) * .45 + .30 * o - .47; k = k - (.75 * s.near(P, s.muck, .30) if s.muck else 0) * (1 - np.clip(b - .8, 0, .3) * 2); clot = sm(fb(P, 1.0, 309, 3) + .25 * o, .62, .72); a = np.clip(k * 5, 0, 1) * np.clip(soil * 1.25, 0, 1); rim = np.clip(1 - np.abs(k - .02) / .07, 0, 1) * (b > .02) * soil; col = ramp(hx("1c0203", "48080a", "86100e", "b0201a"), .35 + 1.3 * (fine - .4) + .3 * (big - .5) - .3 * np.clip(k - .5, 0, 1)); col = mix(col, (18, 2, 4), clot * .8); q = q * (1 - a[:, None] * .90) + col * a[:, None] * .90; h = h + .35 * a * clot; q = mix(q, (44, 16, 9), rim * .7); w = np.maximum(w, a * 1.5); h = h + .10 * a
        if s.tars:
            b = s.near(P, s.tars, .38); k = b * 1.0 + (run - .5) * 1.7 + (big - .5) * 1.0 + .55 * o - .50; k = np.maximum(k, np.clip(b * 1.5, 0, 1) * (.30 - vein(warpP(P, 2, 1.2, 401), 3.6, 403) * 5.6)) if s.ph == 4 else k; a = np.clip(k * 7, 0, 1) * (soil > 0); rim = np.clip(1 - np.abs(k - .03) / (.022 if s.ph == 4 else .05), 0, 1); q = q * (1 - a[:, None]) + ramp(TAR, .28 + .7 * (fine - .5) + .2 * e) * a[:, None]; q = mix(q, (88, 44, 172) if s.ph == 4 else (92, 52, 170), rim * (.8 * np.clip((b - .22) * 5, 0, 1) if s.ph == 4 else .55) * (b > .02)); h = h + .4 * a; w = np.maximum(w, 1.7 * a)
        return np.where(raw[:, None], c, q), np.where(raw, 0, h), np.where(raw, w, w)
    # ---- the materials
    def gut(s, C, I, P, n, e, o):
        """a bowel days dead: fine rings round it, puckers, vessels gone dark, rot in patches, what is inside shows through"""
        big, mid, fin = fb(P, 5, 11, 3) - .5, fb(P, 1.9, 13, 3) - .5, fb(P, .7, 15, 2) - .5; x = I.s / .62 + .8 * np.sin(I.th * 2 + I.s * .7) * .35 + 2.2 * mid; ring = np.sin(x * 2 * np.pi); ring2 = np.sin((I.s / 2.1 + 1.2 * mid) * 2 * np.pi); live = s.ph == 4; R = LIVE if live else GUT
        c = ramp(R, .60 + .50 * big + .40 * mid + .10 * ring + .08 * ring2 + .32 * e - .42 * o); rot = sm(fb(P, 4.6, 17, 3), .52, .64)
        if not live: c = mix(c, ramp(ROT, .55 + .8 * mid + .3 * e), rot * .72); c = mix(c, (96, 62, 24), np.clip(1 - np.abs(rot - .35) / .35, 0, 1) * .45); c = mix(c, (128, 92, 18), np.clip(o * 1.3 - .25, 0, 1) * .45)
        in_ = sm(fb(np.stack((I.s / 4.2, I.c * 3.3, 0 * I.s), -1), 1, 19, 2), .52, .66) * sm(mid, -.1, .12); c = mix(c, (150, 40, 38) if live else (70, 44, 20), in_ * .42); d1, d2 = vein(P, 3.4, 21), vein(P, 1.5, 23); c = mix(c, (92, 20, 40) if live else (58, 46, 50), sm(d1, .045, .006) * .62); c = mix(c, (150, 34, 34) if live else (112, 52, 44), sm(d2, .035, .006) * .45)
        k = fb(warpP(P, 1.6, 1.0, 321), 2.7, 323, 3); hole = sm(k, .655, .675); lip = np.clip(1 - np.abs(k - .652) / .014, 0, 1); below = sm(fb(warpP(P + np.array((0, 1.5, 0)), 1.6, 1.0, 321), 2.7, 323, 3), .640, .670); leak = below * (1 - hole); wc = ramp(MEAT, .5 + mid) if live else ramp(MUCK, .5 + 1.2 * mid); c = c * (1 - leak[:, None] * .85) + wc * leak[:, None] * .85; c = c * (1 - hole[:, None]) + np.array((24, 6, 6)) * hole[:, None]; c = mix(c, (150, 40, 32), lip * .8)               # burst, and running out
        return c, -.7 * hole + .45 * lip + .3 * leak + .16 * ring * (1 - e * .4) + .18 * ring2 + .55 * mid + .25 * sm(d1, .05, 0) + .12 * fin, 1.25 + 0 * e, 1.0 if False else np.full(len(P), .85 if not live else .45)
    def hide(s, C, I, P, n, e, o):
        """skin of a thing starved for four thousand years: black, dry, split along its length like the bark of his cedars, polished where bone presses from inside"""
        L = np.stack((I.th * I.r * 1.0, I.s * .16, I.c * 2.7), -1); lon = fb(L + 40, .9, 31, 3) - .5; mid = fb(P, 2.6, 33, 3) - .5; big = fb(P, 6.5, 35, 2) - .5; split = np.abs(fb(L * (1, .55, 1) + 9, 1.35, 37, 2) - .5); crk = sm(split, .030, .006) * sm(fb(P, 5, 39, 2), .40, .56); fold = np.sin((I.s / .85 + 1.6 * mid + .4 * np.sin(I.th * 2)) * 2 * np.pi)
        c = ramp(HIDE, .56 + .50 * lon + .42 * mid + .5 * big + .46 * e - .34 * o + .05 * fold); c = mix(c, (92, 58, 66), sm(fb(P, 4.6, 41, 3), .56, .70) * .42); c = mix(c, (92, 22, 20), crk * .75); c = mix(c, (8, 4, 4), sm(split, .012, .002) * crk); h = .55 * lon + .5 * mid - .55 * crk + .10 * fold; k = fb(warpP(P, 2, 1.4, 311), 4.2, 313, 3) + .16 * s.near(P, s.blood, .6); v = sm(k, .565, .590); r = np.clip(1 - np.abs(k - .565) / .016, 0, 1); mc, mh, mw, _ = s.meat(C, I, P, n, e, o); c = c * (1 - v[:, None]) + mc * v[:, None]; c = mix(c, (206, 160, 128), r * .55); return c, h * (1 - v) + (mh - .6) * v + .5 * r, .5 + .5 * e + v, .75 + .2 * v                     # the skin has given way and the meat stands open
    def meat(s, C, I, P, n, e, o):
        """muscle with the skin off: bundles along its own pull, white sheath, wet"""
        v = P * .55; a = I.th * np.maximum(I.r, .4) * 1.0; f = np.stack((a, I.s * .11 + 0 * a, I.c * 1.7), -1) + 60; bun = fb(f, 1.15, 51, 2) - .5; fin = fb(f * (1, 1.6, 1), .34, 53, 2) - .5; mid = fb(P, 2.6, 55, 3) - .5; groove = sm(np.abs(fb(f, 1.7, 57, 2) - .5), .055, .008); live = s.ph == 4
        c = ramp(RED, (.40 if live else .54) + .55 * bun + .50 * fin + .40 * mid + .30 * e - .38 * o); sh = sm(fb(P * (1, .7, 1), 3.0, 59, 3) + .25 * e, .60, .72); c = c * (1 - sh[:, None] * .62) + ramp(SIN, .55 + 1.1 * fin + .3 * mid) * sh[:, None] * .62; c = mix(c, (14, 2, 5), groove * .8)
        if not live: c = mix(c, (190, 150, 70), sm(fb(P, 1.9, 61, 3), .64, .72) * .7); c = mix(c, (52, 26, 48), sm(fb(P, 4, 63, 2), .60, .74) * .5)
        if live:
            a_ = np.stack((I.th * I.r, I.s * .30, I.c * 1.7), -1) + 15; k = np.abs(fb(warpP(a_, 1.2, .8, 351), 2.3, 353, 2) - .5) + .10 * sm(fb(P, 6, 355, 2), .52, .40); gap = sm(k, .034, .012); lip = np.clip(1 - np.abs(k - .044) / .014, 0, 1); inn = ramp(hx("0c0204", "4a070c", "b0241f", "f07858"), .45 + 1.1 * fin); c = c * (1 - gap[:, None]) + inn * gap[:, None]; c = mix(c, (240, 206, 172), lip * .75); groove = np.maximum(groove, gap)
        d = vein(P, 3.8, 65); c = mix(c, (54, 12, 40), sm(d, .035, .004) * .7); return c, .55 * bun + .30 * fin - .45 * groove + .28 * sm(d, .04, 0), 1.45 + 0 * e, np.full(len(P), .55)
    def sinew(s, C, I, P, n, e, o):
        f = np.stack((I.th * I.r, I.s * .10, I.c * 1.3), -1) + 20; fin = fb(f, .42, 71, 3) - .5; m = fb(P, 2.2, 73, 2) - .5; c = ramp(SIN, .52 + .9 * fin + .4 * m + .3 * e - .5 * o); c = mix(c, (150, 34, 32), np.clip(o * 1.2 + m, 0, 1) * .55); return c, .5 * fin, 1.2 + 0 * e, np.full(len(P), .6)
    def bone(s, C, I, P, n, e, o):
        c, h, w, soil = s.bone_(C, I, P, n, e, o); much = {0: -.10, 1: .03, 2: .07, 3: .015, 4: .05}[s.ph]; L = np.stack((I.th * I.r, I.s * .25, I.c * 1.9), -1); k = fb(L + 30, 2.2, 331, 3) * .5 + fb(P, 3.4, 333, 3) * .5 + .14 * o - .10 * e + much; v = sm(k, .545, .575); r = np.clip(1 - np.abs(k - .545) / .018, 0, 1); mc, mh, mw, _ = s.meat(C, I, P, n, e, o); c = c * (1 - v[:, None]) + mc * v[:, None]; c = mix(c, (30, 5, 7), r * .7); return c, h * (1 - v) + (mh + .4) * v, w * (1 - v) + mw * v, soil + .15                    # shreds of meat still on it
    def raw(s, C, I, P, n, e, o):
        """the inside of a muscle that has split: brighter than its skin, fibres ends up, very wet"""
        f = np.stack((I.th * np.maximum(I.r, .4), I.s * .16, I.c * 1.7), -1) + 90; fin = fb(f, .40, 341, 3) - .5; m = fb(P, 1.5, 343, 3) - .5; c = ramp(hx("1a0306", "5a0a10", "a01a1c", "d2463c", "f09a80", "fce0c8"), .50 + .9 * fin + .7 * m + .3 * e - .45 * o); c = mix(c, (244, 214, 180), sm(fb(f, .7, 345, 2), .66, .74) * .7); return c, .6 * fin + .5 * m, 1.9 + 0 * e, np.full(len(P), .15)
    def dung(s, C, I, P, n, e, o): m = fb(P, 1.5, 347, 3) - .5; f = fb(P, .6, 349, 2) - .5; return ramp(MUCK, .55 + 1.3 * m + .5 * f + .3 * e - .4 * o), .8 * m + .4 * f, 1.3 + 0 * e, np.full(len(P), .3)
    def bone_(s, C, I, P, n, e, o):
        if s.ph in (0, 3, 4): c, h, w = _bone(P, .66, (.6, .6, .6), e, np.clip(o * 1.05 - .1, 0, 1), .10, 5); g = ramp(DRY, .66 + .9 * (fb(P, 1.8, 81, 3) - .5) + .34 * e - .62 * o); c = c * .22 + g * .78; k = sm(np.abs(fb(P, 3.2, 83, 2) - .5), .016, .003) * sm(fb(P, 6, 85, 2), .42, .55); c = mix(c, (12, 6, 16), k * .95); return c, h - .4 * k, w * .5, np.full(len(P), .45)
        c, h, w = _bone(P, .74, (.6, .6, .6), e, np.clip(o * 1.15 - .1, 0, 1), .30, 5); g = ramp(DRY, .70 + .8 * (fb(P, 1.6, 81, 3) - .5) + .30 * e - .55 * o); c = c * .5 + g * .5; return c, h, w, np.full(len(P), .42)
    def gum(s, C, I, P, n, e, o): m = fb(P, 1.1, 91, 3) - .5; c = ramp(hx("150306", "3c0b10", "6e1f22", "a04a44", "cf8a78"), .50 + .8 * m + .35 * e - .4 * o); return c, .5 * m, 1.6 + 0 * e, np.full(len(P), .4)
    def pit(s, C, I, P, n, e, o): m = fb(P, 1.6, 93, 2) - .5; return ramp(hx("030102", "0c0304", "210709", "3c1010"), .35 + .7 * m + .3 * e), .3 * m, .8 + 0 * e, 0 * e
    def tar(s, C, I, P, n, e, o): m = fb(P * (1, .5, 1), 1.8, 95, 3) - .5; d = vein(P * (1, .45, 1), 3.0, 97); c = ramp(TAR, .26 + .5 * m + .30 * e); c = mix(c, (112, 66, 214), sm(d, .030, .004) * .75); return c, .5 * m, 1.7 + 0 * e, 0 * e
    def glow(s, C, I, P, n, e, o): m = fb(P, 1.5, 99, 3) - .5; return ramp(hx("2b0f5c", "5a2bb0", "8f55ea", "c8a4ff", "f8f0ff"), .42 + 1.5 * m + .22 * e), 0 * e, 0 * e - 1, 0 * e
    def gold(s, C, I, P, n, e, o): c, h, w = gilt(P, .56); return mix(c, (255, 232, 160), e * .55), h, w, np.full(len(P), .7)
    def steel(s, C, I, P, n, e, o): m = fb(P, 1.6, 111, 3) - .5; c = ramp(STEEL, .46 + .6 * m + .55 * e - .4 * o); c = mix(c, (88, 42, 20), sm(fb(P, 1.4, 113, 3), .55, .66) * .7); return c, .3 * m, 1.1 + 0 * e, np.full(len(P), .7)
    def grip(s, C, I, P, n, e, o): x = np.sin((I.s / 1.0 + I.th / (2 * np.pi)) * 2 * np.pi); m = fb(P, 1, 115, 2) - .5; return ramp(GRIP, .5 + .22 * x + .5 * m + .2 * e), .3 * x, .6 + 0 * e, np.full(len(P), .7)
    def horn(s, C, I, P, n, e, o):
        """rings that come from growing, split along the length, pale and worn at the tip"""
        L = C.ends[I.c] if hasattr(C, "ends") else 26.; v = I.s / L; x = np.mod(I.s / 1.7 + .10 * np.sin(I.th + 1), 1); r = np.clip((.86 - v) / .2, 0, 1); lon = fb(np.stack((I.th * I.r, I.s * .10, 0 * I.s), -1), .6, 121, 3) - .5; saw = np.where(x < .72, x / .72, (1 - x) / .28); c = ramp(hx("090606", "1f1510", "433023", "755a3e", "ab9068", "e2d0a4"), .30 + .34 * saw * r + .8 * lon + .42 * np.clip((v - .55) / .45, 0, 1) + .3 * e); return c, .75 * saw * r + .4 * lon, .8 + 0 * e, np.full(len(P), .22)
    def tooth(s, C, I, P, n, e, o): v = I.s / np.maximum(I.r * 3 + 3, 1); l = fb(P * (1, .18, 1), .5, 131, 3) - .5; return ramp(TOOTH, .55 + .7 * l + .25 * e - .5 * o), .2 * l, 1.3 + 0 * e, np.full(len(P), .25)
