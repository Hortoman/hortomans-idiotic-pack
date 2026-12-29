"""Chupacabra on the megafauna kit: its own skeleton, hide with scales, ragged wing skin, three coats. A drawing, never opened in the game.
    python3 chupacabra.py          -> ../pictures/chupacabra.webp
Front is -z; 1 block is 32 units. Every joint is placed by two points in space and hangs from its parent, so nothing can come apart."""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "megafauna" / "source"), str(HERE.parents[1] / "therizinosaurus" / "archive" / "first-round" / "source")]
from kit import *
import kit, therizinosaurus as T          # its paint with its own density, and texels that are holes
Paint, NOT = T.Paint, T.NOT

def angles(R): return (math.degrees(math.atan2(R[2, 1], R[2, 2])), math.degrees(math.asin(max(-1, min(1, -R[2, 0])))), math.degrees(math.atan2(R[1, 0], R[0, 0])))
COATS = dict(
    blue=dict(skin=hexs("06303a", "0a4452", "0f5a6a", "167284", "1f8b9e", "2fa6b8", "49c0ce"), belly=hexs("3a6a62", "4e8276", "689a88", "86b29c", "a8c8b0"), web=hexs("2a0e0a", "44170e", "602214", "7c2e1a", "983e24", "b25232"), spine=hexs("3a0806", "5e0e08", "86180c", "ac2a12", "cc461c")),
    deep=dict(skin=hexs("0a1030", "101a46", "18265c", "203474", "2a448c", "3858a4", "4c70bc"), belly=hexs("2c3c58", "3a4e6c", "4c6282", "627898", "7c92ae"), web=hexs("0c0a12", "14111c", "1e1a28", "2a2536", "383246"), spine=hexs("240818", "3c0e28", "581438", "741c48", "902a58")),
    ash=dict(skin=hexs("222220", "32322e", "43433e", "56564f", "6a6a62", "808076", "98988c"), belly=hexs("6a645a", "807a6e", "989284", "b0aa9a", "c6c0ae"), web=hexs("241814", "34231d", "463028", "5a3e34", "6e4e42"), spine=hexs("2a0c0a", "481410", "681e16", "88301e", "a8462a")))
FANG = hexs("5a2206", "8a3c08", "b8600c", "dc8a14", "f0ae2c", "f8cc5a"); TIP = hexs("e8c860", "f6e294", "fff6cc")
CLAW = hexs("120e0a", "1e1810", "322616", "4c3a20", "6e5830")
HOOK = hexs("140f0a", "2c2012", "5c481e", "a08438", "d8bc6a", "f4e2a4"); GUM = hexs("2a060a", "44090f", "621018", "801a22"); RED = hexs("3c0000", "760404", "b40c08", "e42a10", "ff6a2a"); TONG = hexs("5c0e14", "8c1a20", "b82a2e", "d84644")

def hide(R, lo=.5, y0=None, y1=None, W=2.6, seed=0, belly=None):
    """small domed scales with soft seams, light above and in front, creases across the ends where a joint folds, dark warts"""
    def f(x, y, z):
        ax = 0 if np.ptp(x) < 1e-6 else 1 if np.ptp(y) < 1e-6 else 2
        u, v = (z, y) if ax == 0 else (x, z) if ax == 1 else (x, y)
        row = np.floor(v / W); uu = u + np.mod(row, 2) * W / 2; col_ = np.floor(uu / W); a = np.mod(uu / W, 1) - .5; b = np.mod(v / W, 1) - .5
        d = np.sqrt(a * a + b * b); h = noise(col_, row, row * 0 + seed)
        t = lo + .16 * (h - .5) + .12 * (.34 - d) + .09 * (b > .08) * (d < .42) + .12 * (noise(x, y, z, 4) - .5) - .13 * (d > .5)
        t = t + (-.08 if ax == 2 else 0) * (z > z.mean()) 
        if y0 is not None:
            s = np.clip((y - y0) / max(y1 - y0, 1), 0, 1); t = t + .12 * (np.sin(math.pi * s) - .55)
            near = (s < .2) | (s > .82); t = np.where(near & (np.mod(y + 1.2 * noise(x, y, z, 3), 1.7) < .45), t - .17, t)
        t = t - .2 * (noise(x, y, z, 2) > .83) + .1 * ((noise(x + 9, y, z, 1) > .9))
        c = ramp(R, np.clip(t, 0, .99))
        if belly is not None:
            band = np.mod(y, 2.2) < .5; c = put(c, (ax == 2) & (np.abs(x) < 4.6), ramp(belly, np.clip(t + .08 - .25 * band, 0, .99)))
        return c
    return Paint(f, 2.2)
def run(R, y0, y1, tip=None, root=None, res=2.5):
    """one smooth run down a hanging piece: root at the top (y1), point at the bottom (y0), one shine"""
    def f(x, y, z):
        a = np.clip((y1 - y) / max(y1 - y0, .1), 0, 1); c = ramp(R, np.clip(.2 + .72 * a + .1 * (noise(x, y * .25, z, 1) - .5), 0, .99))
        if root is not None: c = put(c, a < .16 + .06 * noise(x, y, z), ramp(root, .3 + 2 * a))
        if tip is not None: c = put(c, a > .8, ramp(tip, np.clip((a - .8) * 4, 0, .99)))
        if np.ptp(z) < 1e-6: c = np.clip(c * np.where(np.abs(x - (x.min() + x.max()) / 2 + .35) < .3, 1.3, 1.0)[..., None], 0, 255)
        return c
    return Paint(f, res)

class Beast:
    def __init__(s, name): s.m = M(name); s.n = 0
    def node(s, name, parent, at, R=I, cubes=None):
        """a joint at a point in space, turned R in space; `cubes(p)` draws in its own frame round its pivot p"""
        Rp, tp = s.m.xf(parent, {}) if parent else (I, np.zeros(3)); p = Rp.T @ (np.array(at, float) - tp)
        s.m.bone(name, parent, tuple(p), cubes(p) if cubes else [], angles(Rp.T @ R)); return name
    def seg(s, parent, a, b, w, d=None, paint=None, over=.7, name=None):
        a, b = np.array(a, float), np.array(b, float); v = b - a; L = float(np.linalg.norm(v)); u = v / L; d = d or w
        rx = math.degrees(math.asin(max(-1, min(1, -u[2])))); rz = math.degrees(math.atan2(u[0], -u[1])); s.n += 1
        return s.node(name or f"s{s.n}", parent, a, rot(rx, 0, rz), lambda p: [bar(p[0] - w / 2, p[0] + w / 2, p[1] - L - over, p[1] + over, p[2] - d / 2, p[2] + d / 2, paint(p[1] - L, p[1]))])
    def horn_(s, parent, pts, widths, R_, tip=None, root=None, flat=1.0):
        """a fang, spine or claw through the points, one smooth colour from root to point"""
        lens = [float(np.linalg.norm(np.subtract(b, a))) for a, b in zip(pts, pts[1:])]; tot = sum(lens); done = 0
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            L = lens[i]; paint = lambda y0, y1, done=done, L=L: run(R_, y1 + done - tot, y1 + done, tip, root)
            parent = s.seg(parent, a, b, widths[i], widths[i] * flat, paint, over=.35); done += L
        return parent

def bez(a, c, b, n): a, c, b = map(lambda v: np.array(v, float), (a, c, b)); return [(1 - t) ** 2 * a + 2 * (1 - t) * t * c + t * t * b for t in np.linspace(0, 1, n)]

def beast(coat="blue"):
    K = COATS[coat]; S, B = K["skin"], K["belly"]; s = Beast("chupacabra"); m = s.m
    skin = lambda lo=.56, W=2.6, seed=0: (lambda y0, y1: hide(S, lo, y0, y1, W, seed))
    bone_ = lambda lo=.4: (lambda y0, y1: hide(S, lo, y0, y1, 1.8, 7))
    # ---- hips and a starved trunk: pelvis, a waist of nothing, a deep narrow rib cage with the ribs standing off it
    s.node("hips", None, (0, 26, 9), I, lambda p: [bar(-4.2, 4.2, p[1] - 3.4, p[1] + 3.2, p[2] - 4, p[2] + 4, hide(S, .5, p[1] - 3, p[1] + 3))] + both(3.6, 5.8, p[1] - 1.4, p[1] + 4.4, p[2] - 3, p[2] + 1.4, hide(S, .66, seed=3)))
    waist = s.seg("hips", (0, 27.5, 7), (0, 32, 1), 4.6, 4.2, skin(.4), name="waist")
    chest = s.node("chest", waist, (0, 32, 1), rot(-24, 0, 0), lambda p: [bar(-3.8, 3.8, p[1] - 2, p[1] + 10.5, p[2] - 10, p[2] + 1, hide(S, .24, seed=1, belly=K["belly"] * .45))])
    R, t = m.xf("chest", {}); local = m.b["chest"][1]
    ribs = []
    for i in range(4):
        z = local[2] - 1.6 - 2.5 * i; y = local[1]; top = 11 - .2 * i
        for k in (-1, 1):
            ribs += [bar(*mir(k, 3.4, 6.6), y + 3.4 - .6 * i, y + top, z - .8, z + .8, hide(S, .66, y + 2, y + top, 1.8, i)),
                     bar(*mir(k, 2, 5.4), y + 1.6 - .6 * i, y + 3.8 - .6 * i, z - 1.5, z + .3, hide(S, .58, seed=i))]
    y, z = local[1], local[2]
    ribs += [bar(-.8, .8, y - 1.4, y + 9, z - 10.9, z - 9.6, hide(S, .66, W=1.8))] + both(.8, 5.8, y + 6, y + 10.2, z - 10.8, z - 8.6, hide(S, .6, y + 5, y + 11)) + [bar(-4.4, 4.4, y + 9.6, y + 12, z - 9, z + 1.4, hide(S, .56, seed=4))]
    m.bone("ribs", "chest", tuple(local), ribs)
    for i, (yy, zz) in enumerate(((31.5, 5.2), (35.5, 3.4), (40, .4), (43, -3.6), (44.2, -8))):   # backbone and its spines
        s.seg("chest" if i else waist, (0, yy - 1.6, zz - 1), (0, yy, zz), 2.4, 2.4, skin(.64, 1.6), .5)
        L = (5, 7.6, 10, 10.5, 8.5)[i]
        s.horn_("chest" if i else waist, bez((0, yy - .4, zz), (0, yy + L * .75, zz + L * .1), (0, yy + L * .62, zz + L * .82), 4), (2.3, 1.5, .7), K["spine"], TIP, CLAW, .7)
    # ---- neck and head
    n1 = s.seg(chest, (0, 39, -9), (0, 43.5, -12.5), 4.8, 4.4, skin(.46), name="neck0")
    n2 = s.seg(n1, (0, 43.5, -12.5), (0, 46.5, -16.5), 4.4, 4, skin(.5), name="neck1")
    for k in (-1, 1): s.seg(n1, (k * 2.2, 40, -10.5), (k * 1.9, 46.5, -15.6), 1.3, 1.6, skin(.68, 1.6), .5)
    s.seg(n1, (0, 40.5, -9), (0, 45.5, -15), 3, 2.4, skin(.34, 1.6), 1)
    def head(p):
        x, y, z = p; c = lambda x0, x1, y0, y1, z0, z1, f: bar(x0, x1, y + y0, y + y1, z + z0, z + z1, f)
        o = [c(-5.2, 5.2, -2, 5.6, -5.4, 1.6, hide(S, .62, seed=11)), c(-4.2, 4.2, 5.2, 7.2, -5, .8, hide(S, .7, seed=12)), c(-2.6, 2.6, 6.8, 8.2, -4, -.4, hide(S, .66, seed=13)),
             c(-3.7, 3.7, -1.8, 3.2, -10, -5.2, hide(S, .7, seed=14, W=2.2)), c(-3, 3, -1.8, 2, -13.4, -9.8, hide(S, .72, seed=15, W=2)),
             c(-1.3, 1.3, 2, 4.4, -10.6, -5, hide(S, .8, seed=16, W=1.6)), c(-3.9, 3.9, -3, -1.6, -13.6, -4.6, hide(GUM, .6, W=1.4))]
        for k in (-1, 1):
            c2 = lambda x0, x1, *a: bar(*mir(k, x0, x1), y + a[0], y + a[1], z + a[2], z + a[3], a[4])
            ex, ey, ez = 5.6, 2.8, -6.2
            eye = Paint(lambda X, Y, Z, k=k: ramp(RED, np.clip(1.08 - np.sqrt((np.abs(X) - ex - .5) ** 2 + (Y - y - ey - .5) ** 2 + (Z - z - ez + 3) ** 2) / 5.2 + .07 * noise(X, Y, Z), 0, .99)), 3)
            o += [c2(ex - 2.6, ex + 2.6, ey - 3.2, ey + 3.2, ez - 2.2, ez + 2.4, eye), c2(ex - 3.2, ex + 3.2, ey - 2.4, ey + 2.4, ez - 1.6, ez + 1.8, eye), c2(ex - 1.8, ex + 1.8, ey - 2, ey + 2, ez - 3, ez - 2, eye),
                  c2(ex - .35, ex + .35, ey - 1.8, ey + 1.6, ez - 3.15, ez - 2.95, solid(14, 0, 0)), c2(ex + .8, ex + 1.5, ey + .2, ey + .9, ez - 3.25, ez - 2.9, solid(255, 214, 190)),
                  c2(1.6, 4.4, 2.2, 4.4, -10.4, -7.6, hide(S, .4, seed=23, W=1.4)), c2(3.6, 9, 3.9, 5.8, -10.2, -6.8, hide(S, .46, seed=24, W=1.4)),
                  c2(1.8, 8.8, 5.6, 7.6, -8, -3.6, hide(S, .5, seed=20, W=1.6)), c2(8.4, 9.4, 1.4, 5.6, -6.4, -3, hide(S, .42, seed=21)), c2(.9, 2.1, .4, 1.6, -13.7, -13, solid(14, 6, 6)),
                  c2(3.6, 5.6, -1.6, 1.4, -5.6, -.6, hide(S, .5, seed=22))]
        return o
    hr = rot(9, 0, 11)                                    # chin down a little, and cocked to one side
    s.node("head", n2, (0, 46.8, -16.5), hr, head)
    H = lambda x, y, z: m.xf("head", {})[0] @ (np.array(m.b["head"][1], float) + (x, y, z)) + m.xf("head", {})[1]
    for k in (-1, 1):
        # four great fangs: the outer pair much the longer, hooked back at the point
        s.horn_("head", bez(H(k * 3.2, -2, -12), H(k * 4.6, -9.5, -15.5), H(k * 3.4, -15.5, -11.6), 5), (2.5, 2, 1.4, .7), FANG, TIP, GUM)
        s.horn_("head", bez(H(k * 1.1, -2, -13), H(k * 1.4, -6.5, -15.6), H(k * 1.1, -9.6, -13.4), 4), (1.9, 1.3, .6), FANG, TIP, GUM)
        for zz, L in ((-9.8, 2.8), (-7, 2.2), (-5, 1.6)): s.horn_("head", [H(k * 3.5, -2.8, zz), H(k * 3.9, -2.8 - L, zz - .4)], (.9,), FANG, TIP)
        s.horn_("head", bez(H(k * 3.4, 6, -3), H(k * 5.4, 11, -2), H(k * 5.8, 12.5, 3.4), 4), (1.8, 1.2, .6), K["spine"], TIP, CLAW, .8)
    for zz, L in ((-5.6, 6), (-2.6, 9.5), (.6, 8)):
        s.horn_("head", bez(H(0, 7.4, zz), H(0, 7.4 + L * .85, zz - .6), H(0, 7.4 + L * .8, zz + L * .66), 4), (2.2, 1.45, .7), K["spine"], TIP, CLAW, .65)
    def jaw(p):
        x, y, z = p; c = lambda x0, x1, y0, y1, z0, z1, f: bar(x0, x1, y + y0, y + y1, z + z0, z + z1, f)
        return [c(-3.2, 3.2, -3.4, -1.2, -9.4, .4, hide(S, .52, seed=30, W=2)), c(-2.6, 2.6, -1.4, -.6, -9, -1, hide(GUM, .7, W=1.4))] + [c(k * 2.2 - .35, k * 2.2 + .35, -1, .8, zz - .35, zz + .35, run(FANG, y - 1, y + .8, TIP)) for k in (-1, 1) for zz in (-8.4, -6.6, -4.8)]
    jr = hr @ rot(-26, 0, 0); s.node("jaw", "head", H(0, -1.6, -2), jr, jaw)
    J = lambda x, y, z: m.xf("jaw", {})[0] @ (np.array(m.b["jaw"][1], float) + (x, y, z)) + m.xf("jaw", {})[1]
    s.horn_("jaw", bez(J(0, -.4, -4), J(.4, -.8, -13), J(1.6, -8.5, -14), 6), (2, 1.8, 1.5, 1.1, .6), TONG, None, None, .45)
    # ---- arms: collarbone into shoulder, elbow out and back, wrist forward; then thumb, pointer and middle stand apart and close on one point
    for k, side in SIDES:
        sh, el, wr = np.array((k * 8.4, 40.5, -7.5)), np.array((k * 17, 29.5, -4.5)), np.array((k * 13.5, 24, -19))
        s.seg("chest", (k * 2, 40, -11), sh, 2.6, 2.6, skin(.6, 1.8))
        up = s.seg("chest", sh, el, 2.8, 2.8, bone_(), name=f"upper{side}")
        s.seg(up, sh + (0, 1.2, -.4), sh + (el - sh) * .34 + (k * .8, 0, -.4), 4.8, 4.8, skin(.62), .4)          # shoulder muscle
        s.seg(up, sh + (el - sh) * .2 + (0, .4, -1.2), sh + (el - sh) * .74 + (0, .4, -1.2), 3.4, 3.2, skin(.66, 2), .3)   # biceps
        fo = s.seg(up, el, wr, 2.2, 2.2, bone_(), name=f"fore{side}")
        s.seg(fo, el, el + (wr - el) * .5, 4, 3.8, skin(.6), .9)
        for dx in (-1.1, 1.1): s.seg(fo, el + (wr - el) * .42 + (dx, .5, 0), wr + (dx * .7, .3, 0), 1.2, 1.2, skin(.7, 1.6), .2)
        s.horn_(up, [el, el + (k * 2.6, -1.8, 3.2)], (1.5,), CLAW, TIP)
        hand = s.seg(fo, wr, wr + (0, .2, -2.6), 4.6, 3.4, skin(.56, 1.8), 1, name=f"hand{side}")
        base = wr + (0, .2, -2); G = wr + (-k * .5, -2.6, -9.5)
        G = wr + (-k * .5, -3.2, -11.6)
        for j, (kn, mid, w, tip) in enumerate((((-k * 5.8, -1.8, -2.8), (-k * 8.3, -4.3, -7.8), 3.1, (-k * 2.2, -.5, -.8)),     # thumb, inward and low
                                             ((0, 6, -4.3), (0, 7, -10), 2.7, (0, 2.2, -.8)),                             # pointer, up
                                             ((k * 6.8, 0, -4), (k * 9.2, -.8, -9.5), 2.6, (k * 2.8, 0, -1)))):           # middle, outward
            a = base + np.array(kn); b = base + np.array(mid)
            p1 = s.seg(hand, base, a, w, w, skin(.6, 1.6), .6, name=f"dig{side}{j}"); p2 = s.seg(p1, a, b, w * .78, w * .78, skin(.56, 1.6), .5, name=f"tip{side}{j}")
            s.seg(p1, a + (0, -.2, 0), a + (b - a) * .14, w * 1.18, w * 1.18, skin(.68, 1.4), .3)                        # knuckle
            end = G + np.array(tip); ctrl = b + (b - a) / np.linalg.norm(b - a) * 4.6
            s.horn_(p2, bez(b, ctrl, end, 6), (w * .84, w * .72, w * .58, w * .42, .45), HOOK, TIP, None, .72)
    # ---- legs: haunch, a long shin, the heel high, two hooked toes
    for k, side in SIDES:
        hip, knee, ank, ball_ = np.array((k * 5, 25.5, 9)), np.array((k * 10.5, 17.5, -1.5)), np.array((k * 9, 9, 10.5)), np.array((k * 9.6, 2.4, 3.5))
        th = s.seg("hips", hip, knee, 3, 3, bone_(), name=f"thigh{side}")
        s.seg(th, hip, hip + (knee - hip) * .7, 4.8, 5.8, skin(.58), .9); s.seg(th, knee + (0, .3, 0), knee + (0, -1.2, -.6), 3.8, 3.8, skin(.66, 1.6), .5)
        sn = s.seg(th, knee, ank, 2.3, 2.3, bone_(.46), name=f"shin{side}"); s.seg(sn, knee + (0, -.6, .8), knee + (ank - knee) * .5 + (0, 0, .8), 3.2, 3.6, skin(.6), .4)
        me = s.seg(sn, ank, ball_, 2.4, 2.4, skin(.5, 1.8), 1, name=f"meta{side}"); s.horn_(sn, [ank, ank + (0, 1.2, 3.4)], (1.3,), CLAW, TIP)
        for j, dx in enumerate((-1, 1)):
            a = ball_ + (dx * 2.6, -.6, -4.4); t1 = s.seg(me, ball_, a, 2.5, 2.2, skin(.56, 1.6), .5, name=f"toe{side}{j}")
            s.horn_(t1, bez(a, a + (dx * .8, 3.6, -4), (a[0] + dx * 1.2, .3, a[2] - 5), 5), (2.1, 1.6, 1.05, .45), HOOK, TIP, None, .7)
    # ---- tail
    par = "hips"; pts = [(0, 25, 12), (0, 20.5, 19), (0, 17, 26.5), (0, 15.6, 34), (0, 16.4, 41), (0, 19, 47)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        w = (4.4, 3.4, 2.6, 1.9, 1.3)[i]; par = s.seg(par, a, b, w, w, skin(.54, 2), .8, name=f"tail{i}")
        L = 5.2 - .7 * i; mid = (np.array(a) + b) / 2
        s.horn_(par, bez(mid + (0, w * .3, 0), mid + (0, w * .4 + L * .8, .6), mid + (0, w * .3 + L * .7, L * .8), 3), (1.6 - .18 * i, .6), K["spine"], TIP, CLAW, .7)
    # ---- wings: arm, four long fingers and between them torn skin
    for k, side in SIDES:
        root, elbow, wrist = np.array((k * 4.6, 41, -1)), np.array((k * 16, 55, 5)), np.array((k * 27, 64, 9))
        tips = [np.array(v, float) * (k, 1, 1) for v in ((60, 66, 14), (56, 45, 15), (42, 30, 14), (24, 25, 11))]
        w0 = s.seg("chest", root, elbow, 2.6, 2.6, skin(.46, 1.8), name=f"wing{side}"); w1 = s.seg(w0, elbow, wrist, 2.1, 2.1, skin(.5, 1.6), name=f"wingf{side}")
        for t_ in tips: s.seg(w1, wrist, wrist + (t_ - wrist) * .55, 1.5, 1.2, skin(.44, 1.4), .4); s.seg(w1, wrist + (t_ - wrist) * .52, t_, .9, .9, skin(.38, 1.4), .3)
        s.horn_(w1, bez(wrist, wrist + (k * .5, 6, 0), wrist + (k * 4, 7, -2), 4), (1.8, 1.2, .5), CLAW, TIP)
        poly = [root, elbow, wrist] + [tips[0]]
        for a, b in zip(tips, tips[1:] + [np.array((k * 5, 30, 4.0))]):          # scallops between the finger points
            mid = (a + b) / 2; poly += [a + (mid - a) * .5 + (wrist - mid) * .13, mid + (wrist - mid) * .24, b + (mid - b) * .5 + (wrist - mid) * .13, b]
        P2 = np.array([(p[0], p[1]) for p in poly]); spokes = [(wrist, t_) for t_ in tips] + [(wrist, np.array((k * 5, 30, 4.0))), (elbow, tips[3])]
        lo, hi = P2.min(0), P2.max(0)
        def web(x, y, z, P2=P2, spokes=spokes, wrist=wrist):
            inside = np.zeros(x.shape, bool); j = len(P2) - 1
            for i in range(len(P2)):
                xi, yi = P2[i]; xj, yj = P2[j]; cross = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi); inside ^= cross; j = i
            d = np.full(x.shape, 99.0)
            for a, b in spokes:
                ab = b[:2] - a[:2]; t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * ab[0], y - a[1] - t * ab[1]))
            far = np.clip(np.hypot(x - wrist[0], y - wrist[1]) / 38, 0, 1)
            tone = .8 - .46 * far - .16 * np.clip(1 - d / 2.4, 0, 1) + .2 * (noise(x, y, z * 0, 5) - .5) + .1 * (noise(x, y, z * 0, 1) - .5)
            vein = np.abs(noise(x, y, z * 0, 4) - .5) < .03
            c = ramp(K["web"], np.clip(tone - .2 * vein, 0, .99))
            hole = (noise(x, y, z * 0, 3) > .88) & (d > 2.6) & (far > .55)
            return put(c, ~inside | hole, NOT)
        s.node(f"web{side}", w1, (0, 40, 9), I, lambda p, lo=lo, hi=hi, web=web: [bar(p[0] + lo[0], p[0] + hi[0], p[1] + lo[1] - 40, p[1] + hi[1] - 40, p[2] + .9, p[2] + 1.1, Paint(lambda X, Y, Z, dx=p[0], dy=p[1] - 40: web(X - dx, Y - dy, Z), 2))])
    return m

def view(m, yaw, pitch, W, H, **kw): return framed(ground(m, {}), yaw, pitch, W, H, **kw)
if __name__ == "__main__":
    from PIL import Image
    ms = {c: beast(c) for c in COATS}; m = ms["blue"]
    top = [view(m, 180, 6, 800, 700), view(m, 142, 12, 800, 700), view(m, 90, 6, 800, 700)]
    big = [view(m, 180, 0, 1200, 1000), view(m, 140, 8, 1200, 1000)]
    sheet(big, 2, HERE.parent / "pictures" / "close.webp")
    mid = [view(m, 215, 8, 800, 700), view(ms["deep"], 142, 12, 800, 700), view(ms["ash"], 142, 12, 800, 700)]
    sheet(top + mid, 3, HERE.parent / "pictures" / "chupacabra.webp")
    print(m.stats())
