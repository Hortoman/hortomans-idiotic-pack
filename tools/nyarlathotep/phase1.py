"""Nyarlathotep, phase 1: the headless king carrying his own skull. A drawing only. python3 phase1.py writes pictures/phase1.png."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "chupacabra" / "source"))
from skull import skull, bone, BONE, BLACK, GOLD, LAPIS, FANG, Paint, NOT
from chupacabra import Beast, bez
from kit import *
TENDRIL = hexs("12020a", "260612", "400c1e", "5e142c", "7e203c"); LINEN = hexs("241a10", "3c2e1c", "58462c", "76603e", "928058")

from PIL import Image

def boss():
    s = Beast("phase1"); m = s.m; V = np.array
    b = lambda lo=.6, seed=0: bone(BLACK, lo, seed=seed, gilt=False)
    gb = lambda lo=.6, seed=0: bone(BLACK, lo, seed=seed, gilt=True)
    bp = lambda lo=.6, seed=0: (lambda y0, y1: b(lo, seed))
    gold = lambda y0, y1: Paint(lambda x, y, z: ramp(GOLD, np.clip(.55 + .6 * (noise(x, y, z, 2) - .5), 0, .99)), 3)
    meat = lambda y0, y1: Paint(lambda x, y, z: ramp(TENDRIL, np.clip(.5 + .45 * (noise(x, y, z, 2) - .5) + .25 * (np.mod(y, 2.4) < .5), 0, .99)), 3)
    B = lambda p, x0, x1, y0, y1, z0, z1, f: bar(p[0] + x0, p[0] + x1, p[1] + y0, p[1] + y1, p[2] + z0, p[2] + z1, f)
    def joint(par, at, r, lo=.66): s.n += 1; s.node(f"k{s.n}", par, at, I, lambda p: [B(p, -r, r, -r, r, -r, r, gb(lo, s.n))])
    def long(par, a, b_, w, lo=.6, name=None):
        n = s.seg(par, a, b_, w, w, bp(lo, s.n), .5, name=name); joint(n, a, w * .78); return n
    def curve(par, pts, w0, w1, paint):
        for i, (a, c) in enumerate(zip(pts, pts[1:])):
            w = w0 + (w1 - w0) * i / max(len(pts) - 2, 1); par = s.seg(par, a, c, w, w, paint, .4)
        return par
    # the pelvis, two flared blades
    s.node("hips", None, (0, 46, 4), I, lambda p: [B(p, -3, 3, -3, 4, -3, 2.5, gb(.55))] + [x for k in (-1, 1) for x in (B(p, *mir(k, 2, 7), -1, 5.5, -2, 1.6, gb(.66, 2)), B(p, *mir(k, 5, 10.5), 2.5, 8.5, -1.4, 1, gb(.6, 3)), B(p, *mir(k, 8.5, 11.5), 6, 9.5, -2.6, .2, gb(.72, 4)), B(p, *mir(k, 2, 5), -5, -.5, -2.6, .4, gb(.5, 5)))])
    # a long bowed spine, every knuckle of it showing
    spine = [(0, 48, 5), (0, 53, 7.5), (0, 59, 8.6), (0, 65, 7.6), (0, 71, 5), (0, 76, 1), (0, 79.5, -3.5), (0, 80.5, -8)]
    par = "hips"; names = []
    for i, (a, c) in enumerate(zip(spine, spine[1:])):
        par = s.seg(par, a, c, 2.4, 2.4, bp(.5, i), .4, name=f"sp{i}"); names.append(par)
        for t in (.1, .58):
            q = V(a) + (V(c) - V(a)) * t
            s.node(f"v{i}{int(t*10)}", par, q, I, lambda p: [B(p, -2.3, 2.3, -1.1, 1.1, -1.6, 1.6, gb(.66, i)), B(p, -.7, .7, -.6, .9, 1.4, 4.4 + (i % 3), b(.78, i))])
    # ribs: too many, too long, reaching round like fingers and never closing
    for i, (y, z, par_, w, fr) in enumerate(((75, 1.8, names[4], 9.5, -8), (71.5, 4.6, names[3], 12, -11), (67.5, 6.8, names[3], 13.5, -13), (63.5, 8, names[2], 13.5, -13.5), (59.5, 8.4, names[2], 12, -12), (55.5, 7.8, names[1], 10, -9))):
        for k in (-1, 1):
            short = 1.0 if not (i == 3 and k > 0) else .55                      # one is snapped
            pts = bez((k * 2, y, z), (k * w * 1.45, y - 1.5, z - 3), (k * w * .62, y - 7, z + fr), 8)
            curve(par_, pts[: int(2 + 6 * short)], 1.9, .75, bp(.7, i))
    # breastbone hanging loose, and the broad collar of a king, broken
    for k in (-1, 1):
        pts = bez((k * 2.5, 75.5, -5.5), (k * 8, 72.5, -7.5), (k * 13, 77, -1), 6); curve(names[5], pts, 1.3, 1.3, bp(.66))
        for j, (a, c) in enumerate(zip(bez((k * .8, 68.5, -10), (k * 9, 69, -10.5), (k * 13.5, 77.5, -2), 7)[:-1], bez((k * .8, 68.5, -10), (k * 9, 69, -10.5), (k * 13.5, 77.5, -2), 7)[1:])):
            if not (k < 0 and j == 1):
                s.seg(names[5], a, c, 3.4, 1.1, gold, .2)
                s.seg(names[5], a + (0, -2.4, -.3), a + (0, -5.4 - (j % 2) * 1.5, -.5), 1.1, .6, lambda y0, y1: Paint(lambda x, y, z: ramp(LAPIS, np.clip(.6 + .6 * (noise(x, y, z, 1) - .5), 0, .99)), 3), 0)
    # the neck ends in nothing: broken bone, and something small moving in it
    for x_, h in ((-1.6, 3), (0, 1.6), (1.7, 4)): s.seg(names[-1], (x_, 79.8, -7.6), (x_ * 1.5, 80.6 + h * .5, -8.6 - h * .4), 1, 1, bp(.8), .3)
    for tx, ty, tz in ((-4.5, 85, -11), (3, 87.5, -8), (.5, 83, -14)): curve(names[-1], bez((tx * .15, 79.6, -8), (tx * .3, ty + 3, -8), (tx, ty, tz), 7), 1.3, .45, meat)
    for k, y in ((1, 63), (-1, 59)): curve(names[2], bez((k * 1, y, 6), (k * 5, y + 2, -2), (k * 4, y - 9, -5), 8), 1.1, .4, meat)
    # arms: longer than the legs have a right to expect, two bones below the elbow
    def hand(par, wr, fingers, spread_w=1.15):
        h = s.seg(par, wr, fingers[0][0], 2.6, 1.6, bp(.55), .6)
        for base, mid, tip in fingers:
            f1 = long(h, wr, base, 1.2, .6); f2 = long(f1, base, mid, spread_w, .66); s.horn_(f2, bez(mid, V(mid) + (V(mid) - V(base)) * .55, tip, 5), (spread_w, .85, .6, .35), FANG, None, None, .8)
    def arm(k, el, wr):
        sh = V((k * 13.5, 76.5, -1.5)); el, wr = V(el), V(wr)
        sc = s.seg(names[4], (k * 3, 72, 6), sh, 4.4, 1.4, bp(.6, 9), .5)
        s.horn_(sc, bez(sh, sh + (k * 3, 8, 3), sh + (k * 2, 11, 8), 4), (2, 1.4, .7), BLACK, None, None, .8)
        up = long(sc, sh, el, 2.8, .62); joint(up, el, 2.4, .72)
        fo = long(up, el + (k * .9, 0, 0), wr + (k * 1.2, 0, 0), 1.6, .66); long(up, el - (k * 1.1, 0, 0), wr - (k * 1.2, 0, 0), 1.4, .52)
        s.node(f"band{k}", fo, el + (wr - el) * .78, I, lambda p: [B(p, -2.4, 2.4, -1.4, 1.4, -2, 2, gold(0, 1))])
        s.horn_(up, [el, el + (k * 2, -1, 5.5)], (1.5,), BLACK, None, None, .8)
        return fo, wr
    fo, wr = arm(1, (22, 57, 2), (19, 40, -9))                                  # the right arm carries the skull low, at the hip, away from the empty neck
    hand(fo, wr, [((16, 37.5, -14), (11, 37, -20), (10, 41, -24)), ((19.5, 36.5, -15), (17, 36.5, -23), (15, 40, -28)), ((23, 37.5, -14), (25, 38, -20), (23, 43, -24)), ((23, 42, -8), (25, 46, -11), (23.5, 50, -15))])
    fo, wr = arm(-1, (-21, 57, 4), (-19, 37, -3))                                # the left hangs, nearly to the knee
    hand(fo, wr, [((-20, 31.5, -5), (-21, 25, -6.5), (-18.5, 20.5, -8)), ((-23, 32, -3), (-25.5, 26, -3), (-24, 21, -5)), ((-17, 32, -5.5), (-15.5, 26.5, -8.5), (-15, 22, -10)), ((-16, 34, -1), (-13.5, 30, -2), (-12, 26.5, -5))])
    # legs: thighs, a doubled shin, the heel raised like a beast's
    for k in (-1, 1):
        hip, knee, ank, ball_ = V((k * 6, 45, 3)), V((k * 10, 26, -5)), V((k * 9, 10, 7)), V((k * 10, 2.5, -1))
        th = long("hips", hip, knee, 3.2, .62, f"thigh{k}"); joint(th, knee, 2.6, .74)
        sn = long(th, knee + (k * 1, 0, 0), ank + (k * 1, 0, 0), 1.9, .66); long(th, knee - (k * .9, 0, -.8), ank - (k * 1, 0, -.6), 1.3, .5)
        me = long(sn, ank, ball_, 2.6, .58); s.horn_(sn, [ank, ank + (0, 1.5, 4.5)], (1.6,), BLACK, None, None, .8)
        for dx, dz in ((-3.4, -6), (0, -8), (3.6, -5.5)):
            t1 = long(me, ball_, ball_ + (dx, -1.2, dz), 1.4, .62); a = ball_ + (dx, -1.2, dz)
            s.horn_(t1, bez(a, a + (dx * .2, 1.6, -3), (a[0] + dx * .25, .2, a[2] - 4), 4), (1.3, .9, .45), FANG, None, None, .8)
    # what is left of the burial linen
    def rags(par, at, w, h, seed):
        def f(x, y, z, x0, y0):
            u = x - x0; v = (y0 - y) / h
            torn = (noise(u * 1.7, y * .25, z * 0 + seed, 1) < v * .8 - .2) | ((noise(u, y, z * 0 + seed, 3) > .8) & (v > .3))
            c = ramp(LINEN, np.clip(.62 - .35 * v + .35 * (noise(u * 3, y * .5, z * 0, 2) - .5) - .18 * (np.mod(y + u * .3, 2.6) < .5), 0, .99))
            return put(c, torn, NOT)
        s.node(f"rag{seed}", par, at, I, lambda p: [bar(p[0] - w / 2, p[0] + w / 2, p[1] - h, p[1], p[2] - .1, p[2] + .1, Paint(lambda x, y, z, x0=p[0], y0=p[1]: f(x, y, z, x0, y0), 3))])
    s.node("belt", "hips", (0, 46, 4), I, lambda p: [B(p, -7.5, 7.5, .5, 3, -3.6, -2.6, gold(0, 1)), B(p, -2.4, 2.4, -1, 4.4, -4.2, -3.4, gold(0, 1))])
    rags("hips", (0, 46.5, -.8), 8, 30, 1); rags("hips", (-6.5, 47, 1), 6, 22, 2); rags("hips", (6.5, 47, 1), 5.5, 26, 3); rags("hips", (0, 49, 7), 15, 34, 4); rags(names[4], (0, 74, 11), 19, 40, 5)
    # his own skull, held out in the right hand
    d = np.array((16.5, 45, -17)); k = .76
    def moved(c):
        g = c[2]; lo = d + k * np.asarray(c[0], float)
        return [lo, np.asarray(c[1], float) * k, Paint(lambda x, y, z, g=g: g((x - d[0]) / k, (y - d[1]) / k, (z - d[2]) / k), getattr(g, "res", 1) / k), {}]
    s.node("skull", None, (0, 0, 0), I, lambda p: [moved(c) for c in skull("C").b["skull"][2]])
    return m

if __name__ == "__main__":
    m = boss()
    ims = [framed(ground(m, {}), yaw, pitch, 700, 900) for yaw, pitch in ((180, 4), (143, 9), (95, 3))]
    ims = [i if hasattr(i, "width") else Image.fromarray(i) for i in ims]
    from PIL import Image
    row = Image.new("RGB", (2100, 900)); x = 0
    for i in ims: row.paste(i.convert("RGB"), (x, 0)); x += i.width
    row.save(HERE / "pictures" / "phase1.png"); print(m.stats())
