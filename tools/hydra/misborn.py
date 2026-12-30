"""The Starved, second round: limbs that grew wrong, a flatter back, and the three ways it holds itself. python3 misborn.py -> pictures/misborn_look.jpg, misborn_poses.jpg
The body is painted once at rest and then bent: `pose` gives every row of the line a new place (x, z, y) and a roll; legs are drawn again along other joints with the same paint."""
import sys, math, copy
import numpy as np
from PIL import Image, ImageDraw
import body as BD, head as H
from body import Whole, B, heads, ground, man, part, Scene
from head import FT, HERE
B["D"] = dict(name="THE STARVED, misborn", sub="", rib=1.1, sag=.12, rot=.45, folds=.7, toe=15,
    line=[(-124, 131, 8.2, 15, 14.4, .9), (-110, 136, 8.0, 13.2, 12.8, .9), (-93, 134, 7.8, 11.2, 11.4, .9), (-78, 122, 7.8, 10.2, 10.8, .9), (-73, 106, 8.2, 10, 11, .9), (-79, 91, 9.2, 10.4, 11.8, .9), (-85, 78, 11.2, 11, 13.4, .86), (-78, 65, 15.5, 11.4, 16.4, .74), (-60, 57, 22.5, 10.6, 20, .54), (-38, 55, 30, 9, 24, .42), (-12, 54, 33.5, 8.6, 25, .38), (12, 54, 31, 8.6, 17, .38), (34, 54, 25, 8.8, 10.5, .44), (56, 53, 27, 10, 12, .46), (74, 49, 18, 9.6, 12, .66), (94, 42, 10, 8, 9, .85), (122, 32, 6, 6, 6.4, .9), (154, 21, 4, 4.2, 4.6, .9), (188, 13, 2.4, 2.6, 2.8, .9), (212, 10, .5, .7, .7, .9)], legs=[])
# digits: (turn from the middle, length, thickness). Fused ones are broad, missing ones leave a gap
SPLIT = [(-.62, 1.15, 1.9), (.60, 1.0, 1.7)]; FUSED = [(-.80, .72, .9), (-.12, 1.1, 2.1), (.62, .95, 1.0), (.98, .55, .6)]; STUMPS = [(-.7, .40, .8), (-.25, .95, 1.25), (.22, .30, .7), (.70, .85, 1.0)]; MANY = [(-1.05, .5, .55), (-.68, .85, .85), (-.32, 1.0, .9), (.06, 1.05, 1.6), (.52, .9, .85), (.88, .75, .8), (1.2, .45, .5)]
R_, L_ = 1, -1
# shoulder, elbow, wrist, foot: the knee breaks one way, the ankle the other, and the foot looks behind
LEGS = [(R_, ((25, 54, -40), (60, 73, -20), (69, 21, -52), (74, 4.6, -31)), (13, 9.4, 7), SPLIT, 0.), (L_, ((25, 54, -36), (57, 76, -42), (70, 26, -10), (75, 5, -33)), (12.5, 9, 6.8), STUMPS, .35), (R_, ((21, 52, 58), (56, 74, 80), (69, 19, 46), (75, 4.6, 69)), (13.5, 9.8, 7.2), MANY, -.25), (L_, ((21, 52, 60), (59, 70, 54), (66, 24, 86), (73, 4.8, 104)), (13.5, 9.6, 7), FUSED, .3)]
WITHERED = (L_, ((23, 43, -14), (35, 31, -8), (37, 19, -17), (34, 12, -11)), (4.6, 3.1, 2.3), [(-.5, .42, .6), (.1, .5, .75), (.6, .3, .5)], .5)
class Mis(Whole):
    def __init__(s, mode, head): s.dry = None; s.loc = {}; super().__init__("D", mode, head)
    def quad(s, K, *a, **k):
        if s.dry is not None: s.dry.append(np.array(K, float)); return
        super().quad(K, *a, **k)
    def tube(s, As, n, paint, res):
        n0 = len(s.q); R = super().tube(As, n, paint, res); th = np.arange(n + 1) / n * 2 * np.pi; k = n0
        for i in range(len(As) - 1):
            for j in range(n): s.loc[k] = (As[i], As[i], As[i+1], As[i+1]); k += 1
        return R
    def leg(s, *a): pass
    def stakes(s):
        s.legq = [len(s.q)]; [s.limb(l) for l in LEGS]; s.limb(WITHERED, True); s.legq.append(len(s.q)); s.count["legs"] = s.legq[1] - s.legq[0]; super().stakes()
    def limb(s, l, dead=False):
        sd, pts, r, digits, turn = l; P = np.array(pts, float); skin = s.leg_paint = getattr(s, "leg_paint", None) or (lambda P_, N, u, v_: s.skin_(P_, N, u, v_, True)); M = np.array((sd, 1, 1.)); knob = 1.0 if dead else 1.22
        mid = [P[0] - (0 if dead else 7, 0, 0), P[0] * .62 + P[1] * .38, P[0] * .20 + P[1] * .80, P[1], P[1] * .78 + P[2] * .22, P[1] * .32 + P[2] * .68, P[2], P[2] * .45 + P[3] * .55 + (0, .8, 0), P[3]]; rad = [r[0] * 1.25, r[0] * 1.02, r[1] * .82, r[1] * 1.16, r[1] * .92, r[2] * .82, r[2] * knob, r[2] * .98, r[2] * .70]; s.limb_(np.array(mid), rad, 5 if dead else 7, skin, sd, 2.4)
        d = (P[3] - P[2]) * (1, 0, 1); base = math.atan2(d[0], -d[2]) + turn; L = 15.
        for a, k, w in digits:
            k *= L; e = np.array((math.sin(base + a), 0, -math.cos(base + a))); rr = r[2] * .46 * w; drop = np.array((0, -.6 if dead else 0, 0)); o = P[3] + (0, -1.0, 0) + e * r[2] * .35; o[1] = o[1] if dead else 3.4; t = [o, o + e * k * .42 + (0, 1.9, 0) + drop * k * .4, o + e * k * .78 - (0, 1.0, 0) + drop * k]; s.limb_(np.array(t), [rr * 1.1, rr * .92, rr * .72], 4, skin, sd, 2.4)
            for side in ((-.42, .42) if w > 1.5 else (0,)): e2 = np.array((math.sin(base + a + side * .5), 0, -math.cos(base + a + side * .5))); q = t[2] + np.cross(e, (0, 1., 0)) * side * rr * -.9; s.claw(np.array([q, q + e2 * k * .24 + (0, .5, 0), q + e2 * k * .50 - (0, 1.5, 0)]), [rr * (.42 if w > 1.5 else .66), rr * (.3 if w > 1.5 else .44), .14], sd)          # a fused digit keeps both its claws
    def pose(s, rows, legs=None, jaw=0, nod=0, dead=None):
        """rows: (x, z, y, roll) for each row of the line -> all faces, bent"""
        L = np.array(s.b["line"], float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; W = np.array(rows, float); f = H.Pc(t, W); S = s.S; p = f(S)[:, [0, 2, 1]]; roll = np.radians(f(S)[:, 3]); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.array((1., 0, 0)) - T * T[:, :1]; X /= np.linalg.norm(X, axis=1, keepdims=True); U = np.cross(T, X); c, n = np.cos(roll)[:, None], np.sin(roll)[:, None]; X, U = X * c + U * n, U * c - X * n
        at = lambda A, a: np.stack([np.interp(a, S, A[:, i]) for i in range(3)], -1); un = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
        out = []; s.dry = []; [s.limb(l) for l in (legs or LEGS)]; s.limb(dead or WITHERED, True); leg = s.dry; s.dry = None
        for i, q in enumerate(s.q):
            if q.part.startswith("head"): continue
            r = H.Q_(); r.tex, r.part, r.side = q.tex, q.part, q.side
            if s.legq[0] <= i < s.legq[1]: r.K = leg[i - s.legq[0]]
            else:
                K = q.K; a = np.array(s.loc[i]) if i in s.loc else s.where(K)[0]; c0 = np.stack((0 * a, np.interp(a, S, s.SP[:, 1]), np.interp(a, S, s.SP[:, 0])), -1); tz, ty = np.interp(a, S, s.T[:, 0]), np.interp(a, S, s.T[:, 1]); m = np.hypot(tz, ty); tz, ty = tz / m, ty / m; dz, dy = K[:, 2] - c0[:, 2], K[:, 1] - c0[:, 1]; h, l = -dz * ty + dy * tz, dz * tz + dy * ty; r.K = at(p, a) + un(at(X, a)) * K[:, :1] + un(at(U, a)) * h[:, None] + un(at(T, a)) * l[:, None]
            out.append(r)
        o = np.array((0, 7.6, -4.0)); M = np.stack((X[0], U[0], T[0])); N = H.rot(0, -nod).T; piv = np.array((0, 1.0, -8.0)) + (4.0, 0, 0)
        for K, tex, pt, side in s.raw_head:
            if jaw and pt == "jaw": K = (K - piv) @ H.rot(0, -jaw).T + piv
            r = H.Q_(); r.K = ((K - o) @ N) @ M + p[0] + T[0] * 1.5; r.tex, r.part, r.side = tex, "head_" + pt, side; out.append(r)
        if not jaw:                                                    # what closes the mouth in the middle, so that nobody looks through between the teeth
            K = np.array(((0, 9, -64), (0, 12, -20), (0, -3, -20), (0, -4, -64.))); r = H.Q_(); r.K = ((H.warp(K, 'G') - o) @ N) @ M + p[0] + T[0] * 1.5; r.tex, r.part, r.side = np.full((4, 4, 3), (34, 13, 13), np.float32), 'head_up', 0; out.append(r)
        return out
    def wear(s, qs): s.raw_head = qs; return super().wear(qs)
def rows(neck, y=None, tail=None):
    """neck: nine places from the nape to the shoulders; the rest of the line stays, or sinks to y"""
    L = B["D"]["line"]; out = list(neck)
    for i, (z, yy, w, hu, hd, p) in enumerate(L[9:]): out.append((0 if tail is None else tail[i], z, yy if y is None else y[i], 0))
    return out
# it waits: the neck climbs, folds over and hangs, turned so that one side of the crooked face lies along it and the other looks at you
WAIT = rows([(-9, -106, 126, -93), (-9, -107, 140, -90), (-5, -102, 152, -78), (4, -90, 156, -52), (11, -77, 147, -28), (12, -74, 129, -12), (8, -79, 108, -4), (3, -81, 82, 0), (0, -64, 61, 0)])
STRIKE = rows([(0, -196, 60, 8), (0, -181, 62, 6), (1, -164, 65, 4), (1, -146, 67, 2), (1, -130, 67, 0), (1, -114, 65, 0), (0, -98, 62, 0), (0, -82, 59, 0), (0, -62, 57, 0)])
LYING = rows([(20, -186, 12.4, 34), (17, -172, 13, 22), (9, -157, 12.6, 10), (-3, -143, 12, 0), (-9, -127, 12.2, 0), (-8, -111, 13.2, 0), (-4, -95, 15.0, 0), (0, -79, 18.6, 0), (0, -61, 22.5, 0)], y=[25.4, 26, 20.5, 17, 16, 14.4, 11, 8, 5.6, 3.6, 2.4], tail=[0, 0, 0, 0, 0, 0, -3, -12, -24, -30, -26])
DOWN = [(R_, ((25, 25, -40), (62, 30, -26), (88, 11, -48), (104, 4.6, -36)), LEGS[0][2], SPLIT, 0.), (L_, ((25, 25, -36), (58, 34, -48), (86, 12, -28), (98, 5, -44)), LEGS[1][2], STUMPS, .35), (R_, ((21, 21, 58), (56, 30, 78), (84, 11, 60), (96, 4.6, 80)), LEGS[2][2], MANY, -.25), (L_, ((21, 21, 60), (60, 27, 58), (82, 12, 88), (90, 4.8, 106)), LEGS[3][2], FUSED, .3)]
DEADDOWN = (L_, ((26, 18, -14), (42, 14, -8), (52, 7, -16), (59, 4, -11)), WITHERED[2], WITHERED[3], .5)
def sheet(file, title, sub, rows_):
    W = 1200; hs = [r[0] for r in rows_]; im = Image.new("RGB", (W, 100 + sum(hs) + 4 * (len(hs) - 1)), (14, 17, 17)); d = ImageDraw.Draw(im); d.text((24, 12), title, font=FT(40), fill=(236, 226, 214)); d.text((26, 64), sub, font=FT(18), fill=(170, 164, 154)); y = 100
    for h, cells in rows_:
        x = 0; w = (W - 4 * (len(cells) - 1)) // len(cells)
        for f, t in cells: im.paste(f(w, h), (x, y)); d.text((x + 18, y + 12), t, font=FT(21), fill=(206, 200, 188)); x += w + 4
        y += h + 4
    im.save(HERE / "pictures" / file, quality=91)
def view(qs, men=(), mv=None): v = Scene(); v.k = "N"; t = Scene(); t.q = qs; v.q = [ground(t, mv)] + list(qs) + [m for p in men for m in p]; return v
def lift(m, y):
    for q in m: q.K = q.K + (0, y, 0)
    return m
def main():
    hd = heads(); a = Mis("whole", hd["shut"]); wait, strike, down = a.pose(WAIT), a.pose(STRIKE, jaw=24, nod=4), a.pose(LYING, DOWN, jaw=5, nod=4, dead=DEADDOWN); S = H.shot; me = man(30, -232)
    bare = view([q for q in wait if not q.part.startswith('head') and not (q.part == 'body' and q.K[:, 1].min() > 95)]); vw, vs, vd = view(wait, [man(84, -128)]), view(strike, [man(4, -312)]), view(down, [lift(man(-6, -118), 24), lift(man(9, -10), 34)])
    sheet("misborn_look.jpg", "THE STARVED, misborn", "long limbs with every joint wrong, feet that look behind, digits fused and missing, one withered limb on its chest", [(860, [(lambda w, h: S(vw, w, h, 180, 4, 4.1, (0, 82, -60), dist=700), "waiting: what you see when you stand before it")]), (640, [(lambda w, h: S(vw, w, h, 90, 6, 2.9, (0, 74, 18), dist=1100), "waiting, side")]), (560, [(lambda w, h: S(bare, w, h, 112, 12, 6.0, (62, 32, -34), dist=700), "right hand: two fused claws, turned back"), (lambda w, h: S(bare, w, h, 236, 8, 5.6, (-50, 32, -20), dist=700), "left: stumps, and the withered limb")]), (560, [(lambda w, h: S(vw, w, h, 90, 80, 2.75, (0, 30, 18), dist=1300), "from above")])])
    print("whole", len(a.q), a.count, flush=True); b = Mis("open", hd["split"]); mv = part(b); vo = view(b.q, [man(108, -96)], mv); print("open", len(b.q), b.count)
    sheet("misborn_poses.jpg", "How it holds itself", "waiting with its face against its own neck, striking, lying where it can be climbed, and open", [(560, [(lambda w, h: S(vw, w, h, 128, 8, 2.35, (0, 74, -20), dist=1000), "1  waits, one eye on you"), (lambda w, h: S(vs, w, h, 128, 8, 2.0, (0, 50, -60), dist=1000), "2  the neck strikes")]), (560, [(lambda w, h: S(vs, w, h, 90, 6, 2.35, (0, 52, -40), dist=1300), "2  strike, side: the reach")]), (660, [(lambda w, h: S(vd, w, h, 122, 26, 2.75, (0, 12, -50), dist=1000), "3  staggered: flat on the ground, up the neck and onto the back")]), (520, [(lambda w, h: S(vd, w, h, 90, 5, 2.4, (0, 40, -38), dist=1300), "3  the way up, side")]), (740, [(lambda w, h: S(vo, w, h, 180, 17, 3.9, (0, 56, -40), dist=560, mv=mv), "4  open")])])
if __name__ == "__main__": main()
