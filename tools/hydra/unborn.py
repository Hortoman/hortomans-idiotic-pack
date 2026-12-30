"""The hydra, third body: not a lizard, something that was never finished. python3 unborn.py -> pictures/unborn_<n>.jpg
Out: long tail, raised elbows, claws, cracks like scales. In: big head on a soft trunk, a belly one sees into, the spine as a row of beads, limbs drawn up, paddles with grown-together digits, a torn cord. It goes on elbows and knees."""
import math
import numpy as np
from PIL import Image, ImageDraw
import misborn as M, body as BD, head as H
from head import fb, vn, vein, sm, mix, ramp, FT, HERE
from misborn import R_, L_, view, lift
from body import man, heads, part
SC = 1.16
M.B["D"] = BD.B["D"] = dict(name="THE UNBORN", sub="", rib=.95, sag=.25, rot=.4, folds=.5, toe=13,
    line=[(-124, 131, 9.4, 17, 16.6, .9), (-110, 137, 8.8, 14.4, 14, .9), (-93, 135, 8.0, 11.6, 11.8, .9), (-78, 122, 7.8, 10.4, 11, .9), (-73, 105, 8.2, 10.2, 11, .9), (-79, 89, 9.4, 10.8, 12, .9), (-85, 75, 11.8, 11.6, 14, .86), (-78, 60, 16.5, 12.2, 17, .76), (-60, 50, 23.5, 11.6, 20, .62), (-38, 47, 30, 10.4, 24, .48), (-12, 46, 33, 10, 26, .43), (12, 46, 34, 10, 29, .43), (34, 46, 32.5, 10.6, 28, .46), (54, 45, 29, 11.6, 21, .54), (70, 40, 20, 11.4, 15.5, .70), (81, 33, 10.5, 8, 9, .88), (87, 25, 6.0, 5.2, 5.4, .9), (89, 17.5, 4.2, 3.8, 3.8, .9), (86, 11, 3.0, 2.9, 2.9, .9), (80, 7.5, .5, .7, .7, .9)], legs=[])
SPLIT, FUSED, STUMPS, MANY = [(-.42, 1.05, 1.9), (.50, .85, 1.7)], [(-.62, .62, .9), (-.05, 1.0, 2.1), (.60, .75, 1.0)], [(-.55, .34, .9), (-.10, .75, 1.3), (.36, .26, .8), (.72, .55, 1.0)], [(-.90, .45, .7), (-.56, .72, .9), (-.24, .85, .95), (.10, .9, 1.5), (.46, .78, .9), (.78, .6, .8), (1.06, .36, .6)]
# right arm carries, left one lies on its elbow; right leg kneels, left one is dragged with the sole up
LEGS = [(R_, ((23, 45, -42), (57, 37, -20), (59, 12, -50), (55, 4.4, -35)), (14, 9.2, 6.4), SPLIT, .25), (L_, ((23, 45, -40), (53, 11, -26), (44, 15, -62), (36, 7, -78)), (14, 9.0, 6.2), STUMPS, .45), (R_, ((22, 40, 56), (54, 11, 28), (59, 17, 68), (62, 7, 84)), (16, 10.4, 6.8), MANY, -.3), (L_, ((22, 39, 58), (52, 17, 80), (50, 9, 114), (45, 4.6, 130)), (16, 10, 6.4), FUSED, -.4)]
WITHERED = (L_, ((25, 36, -6), (35, 25, 0), (36, 14, -8), (32, 8, -3)), (4.8, 3.2, 2.4), [(-.5, .42, .7), (.1, .5, .85), (.6, .3, .6)], .5)
CORD = [(1, 20, 14), (3, 12, 13), (8, 5, 10), (17, 2.4, 14), (26, 2.2, 24), (30, 2.2, 37), (24, 2.2, 49), (27, 2.2, 62), (37, 2.2, 69)]
class Unborn(M.Mis):
    def __init__(s, mode, head): super().__init__(mode, head)
    def wear(s, qs): o = np.array((0, 7.6, -4.0)); return super().wear([((K - o) * SC + o, t, p, d) for K, t, p, d in qs])
    def stakes(s):
        s.legq = [len(s.q)]; [s.limb(l) for l in LEGS]; s.limb(WITHERED, True); s.cord(CORD); s.legq.append(len(s.q)); s.count["legs, cord"] = s.legq[1] - s.legq[0]; n = len(s.q); BD.Whole.stakes(s); s.nst = len(s.q) - n
    def cord(s, pts):
        def f(P, N, u, v_): tw = np.mod(P[..., 2] * .16 + P[..., 0] * .10 - P[..., 1] * .10 + np.arctan2(N[..., 1], N[..., 0]) / (2 * np.pi), 1); c = ramp([(58, 36, 36), (112, 82, 74), (158, 134, 114), (194, 176, 150)], .26 + .65 * np.sin(np.pi * tw) + .4 * (fb(P, 6, 901, 2) - .5)); c = mix(c, (72, 20, 34), sm(np.abs(tw - .5), .10, .03) * .75); c = mix(c, (70, 52, 40), sm(P[..., 1], 5, 1) * .45); return c, 1.6 * np.sin(np.pi * tw), 1.6 + 0 * tw
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(pts, float), axis=0), axis=1))]; P = H.Pc(t, np.array(pts, float))(np.linspace(0, t[-1], 11)); s.limb_(P, [3.4, 2.9, 2.7, 2.8, 2.5, 2.7, 2.4, 2.6, 2.3, 2.0, .9], 5, s.keep("cord", f), 1, 2.8, "cord")
    def keep(s, n, f): s.kept = getattr(s, "kept", {}); return s.kept.setdefault(n, f)
    def limb(s, l, dead=False):
        """soft: full near the body, thin further out, no edges; a paddle at the end"""
        sd, pts, r, digits, turn = l; P = np.array(pts, float); skin = s.keep("limb", lambda P_, N, u, v_: s.skin_(P_, N, u, v_, True))
        mid = [P[0] - (0 if dead else 7, 0, 0), P[0] * .62 + P[1] * .38 + (0, .8, 0), P[0] * .22 + P[1] * .78, P[1], P[1] * .74 + P[2] * .26, P[1] * .32 + P[2] * .68, P[2], P[2] * .45 + P[3] * .55 + (0, .8, 0), P[3]]; rad = [r[0] * 1.2, r[0] * 1.06, r[1] * 1.0, r[1] * 1.08, r[1] * .90, r[2] * .84, r[2] * 1.04, r[2] * .98, r[2] * .86]; s.limb_(np.array(mid), rad, 5 if dead else 8, skin, sd, 2.4)
        d = (P[3] - P[2]) * (1, 0, 1); base = math.atan2(d[0], -d[2]) + turn; prev = None
        for a, k, w in digits:
            k *= 13.5; e = np.array((math.sin(base + a), 0, -math.cos(base + a))); rr = r[2] * .44 * w; o = P[3] + e * r[2] * .45; o[1] = o[1] if dead else min(o[1], max(P[3][1] - .4, 3.2)); h0 = o[1]; g = lambda t, y: o + e * k * t + (0, y, 0); low = -(h0 - rr * .8) if not dead and h0 < 6 else -1.5; t = [o, g(.38, 1.0), g(.72, low * .5), g(.98, low * .8)]; s.limb_(np.array(t), [rr * 1.15, rr * 1.0, rr * .84, rr * .28], 5, skin, sd, 2.4)
            if prev is not None and abs(a - prev[2]) < .62: s.quad([prev[0] * (sd, 1, 1), o * (sd, 1, 1), t[2] * (sd, 1, 1), prev[1] * (sd, 1, 1)], [(0, 1., 0)] * 4, s.keep("web", lambda P_, N, u, v_: (lambda c, h, w: (mix(c, (150, 74, 80), .50 + 0 * u), h, w * 1.3))(*s.skin_(P_, N, u, v_, True))), "leg", sd, 2.4)          # skin that never parted
            prev = (o, t[2], a)
    def pose(s, rows, legs=None, jaw=0, nod=0, dead=None, cord=None):
        old = s.limb; s.post = cord or CORD; k = [0]
        def lim(l, d=False):
            old(l, d)
            if d: s.cord(s.post)
        s.limb = lim
        try: return super().pose(rows, legs or LEGS, jaw, nod, dead or WITHERED)
        finally: s.limb = old
    def skin_(s, P, N, u, v_, limb=False):
        """skin before it is skin: wax over water. One sees the liver, the coils, the cage and the beads of the spine; a net of dark vessels; white grease left on it from before birth"""
        x, y = P[..., 0], P[..., 1]; ax = np.abs(x); a, h, q = s.where(P); up = N[..., 1]; nx = np.abs(N[..., 0]); v = dict(s.v, crease=.0, veins=0., rub=.5); near = 0 * ax if limb else np.exp(-(ax / 3.4) ** 1.3); soil = np.clip(sm(y + 14 * (fb(P, 14, 911, 4) - .5), 13, 0) * .8, 0, 1); c, hh, w = H.skin(P * .40 - (0, 0, 400.), v, .5 * near, soil); hh = hh * .5; big = fb(P, 40, 913, 3)
        c = mix(c, (206, 194, 176), np.full(ax.shape, .34)); c = c * (.90, .875, .81); c = c * (.84 + .34 * big)[..., None]; c = mix(c, (146, 128, 126), sm(fb(P, 26, 915, 3), .46, .68) * .50); c = mix(c, (150, 142, 104), sm(fb(P, 32, 961, 3), .54, .68) * .40); wrk = np.abs(fb(P * (1, 1.6, .8), 4.6, 963, 3) - .5); c = c * (1 - .13 * sm(wrk, .055, .0))[..., None]; hh = hh - .28 * sm(wrk, .06, 0) + .8 * (fb(P, 3.0, 965, 2) - .5); mot = fb(P, 5.5, 967, 3); c = mix(c, (158, 92, 80), sm(mot, .55, .70) * .32); c = c * (1 - .30 * sm(fb(P * (1, .28, 1), 11, 969, 4), .53, .67))[..., None]; hol = sm(-up, -.2, .7); c = c * (1 - .22 * hol)[..., None]; w = .9 + .7 * sm(fb(P * (1, .4, 1), 12, 917, 3), .42, .62)
        if limb:
            i = np.min([np.linalg.norm(P - np.array(l[1][j]) * (l[0], 1, 1), axis=-1) for l in LEGS for j in (1, 2)], 0); c = mix(c, (168, 98, 88), sm(i, 15, 3) * .42); e = np.min([np.linalg.norm(P - np.array(l[1][3]) * (l[0], 1, 1), axis=-1) for l in LEGS], 0); c = mix(c, (104, 74, 80), sm(e, 24, 5) * .62); bo = np.exp(-(np.sin(x * .16 + P[..., 2] * .12 + 2 * fb(P, 20, 919, 2)) / .28) ** 2); c = c * (1 + .06 * bo)[..., None]; hh = hh + .7 * bo                  # red over the joints, blue at the ends
        else:
            r, env = s.ribs(a, h, q); side = sm(nx, .2, .75) * sm(h, q[..., 3] * .8, 0) * sm(h, -q[..., 4] * .72, -q[..., 4] * .35) * env * sm(a, s.c1 - 6, s.c1 - 34); rr = sm(r, .35, .75); c = c * (1 + .80 * side * (rr - .72))[..., None]; c = mix(c, (112, 74, 72), side * (1 - rr) * .55); hh = hh + 3.4 * side * rr
            belly = sm(a, s.c0 + 34, s.c0 + 58) * sm(a, s.c1 + 12, s.c1 - 8) * sm(h, 3, -8); liver = sm(fb(P, 24, 921, 2) + .18 * sm(a, s.c0 + 76, s.c0 + 50) - .02, .50, .62); coil = np.abs(np.sin(a * .30 + 2.6 * fb(P, 16, 923, 2) * 2 + h * .16)); c = mix(c, (112, 52, 62), belly * liver * .70); c = mix(c, (152, 104, 96), belly * (1 - liver) * sm(coil, .75, .25) * .60); c = mix(c, (128, 108, 74), belly * sm(fb(P, 13, 925, 3), .58, .68) * .35); hh = hh + 1.3 * belly * coil * (1 - liver); w = w + .5 * belly
            sp = np.mod(a / 8.2, 1); bead = np.exp(-((sp - .5) / .24) ** 2) * np.exp(-((ax - 4.6) / 2.6) ** 2) * sm(h, 0, 5); c = mix(c, (240, 230, 218), bead * .55); c = c * (1 - .22 * np.exp(-((ax - 9.5) / 3) ** 2) * sm(h, 0, 6))[..., None]; hh = hh + 3.0 * bead
            neck = sm(a, s.c0 + 4, s.c0 - 24); wind = np.exp(-(((h + q[..., 4] * .30) / 3.4) ** 2)) * neck * sm(nx, .2, .7); rg = np.abs(np.sin(a * .95)); c = mix(c, (168, 122, 124), wind * (.30 + .30 * rg)); hh = hh + 1.4 * wind * rg; fol = np.exp(-(np.mod(a / 15 + .7 * fb(P, 20, 927, 2), 1) - .5) ** 2 / .003) * neck; c = c * (1 - .16 * fol)[..., None]; hh = hh - 1.2 * fol
        d1 = vein(P, 30, 931); c = mix(c, (122, 116, 128), sm(d1, .045, 0) * .30); k1 = sm(d1, .011, .001); c = mix(c, (74, 60, 80), k1 * .60); d2 = vein(P, 14, 933); c = mix(c, (118, 66, 74), sm(d2, .013, .001) * .50); d3 = vein(P, 6.5, 935); c = mix(c, (140, 54, 50), sm(d3, .022, .003) * .45 * sm(fb(P, 18, 937, 2), .42, .60)); hh = hh + .8 * sm(d1, .05, 0)
        g = fb(P, 11, 941, 4) + .06 * up; gr = sm(g + .05 * (fb(P, 2.6, 971, 2) - .5) * 2, .60, .70) * (1 if limb else 1 - .9 * belly); c = mix(c, (222, 214, 190), gr * .46 * (1 - soil)); hh = hh + .5 * gr * (.6 + .6 * vn(P, 2.4, 943)); w = w * (1 - .45 * gr)
        if not limb:
            m = fb(P * (1, .8, 1), 15, 951, 4) + .10 * np.exp(-(ax / 15) ** 2) * sm(h, 0, 6) * sm(a, s.c0 - 10, s.c0 + 8) - .4 * near; k = sm(m, .652, .662); R, hr, wr = H.raw(P * .45, .06); lip = np.exp(-((m - .652) / .012) ** 2); c = mix(c, c * (.66, .52, .54), sm(m, .57, .65) * .8); c = c * (1 - k[..., None]) + R * k[..., None]; hh = hh * (1 - k) + (hr - 1.4) * k + .8 * lip; w = w * (1 - k) + 1.3 * k; c, hh, w = H.crust(c, hh, w, P * .5, near, 61, 1.0); cut = sm(ax, 1.15, .55); c = mix(c, (20, 4, 6), cut); hh = hh - 2 * cut
        return c, hh, np.clip(w, .5, 2.0)
HUNCH = [50, 52, 53, 51, 47, 41, 34, 26, 18, 11, 7.5]
def rows(neck, y=None, tail=None): return M.rows(neck, y or HUNCH, tail)
# the nape hangs on its right, the snout ends on its left: the face lies ACROSS the neck
WAIT = rows([(-10.5, -111, 131, -93), (-20, -109, 145, -90), (-25, -103, 160, -78), (-16, -90, 169, -52), (-2, -76, 161, -28), (4, -73, 141, -12), (3, -79, 115, -4), (1, -82, 85, 0), (0, -63, 58, 0)])
SQUEEZE = rows([(-5, -100, 111, -95), (-20, -101, 124, -92), (-27, -94, 137, -80), (-18, -79, 144, -54), (0, -62, 136, -30), (9, -57, 117, -14), (9, -65, 95, -5), (3, -77, 73, 0), (0, -61, 54, 0)], [45, 47, 49, 48, 46, 41, 34, 26, 18, 11, 7.5])
STRIKE = rows([(0, -200, 58, 10), (0, -184, 60, 8), (1, -166, 63, 5), (1, -148, 65, 2), (1, -131, 65, 0), (1, -114, 62, 0), (0, -98, 58, 0), (0, -81, 54, 0), (0, -61, 50, 0)], [47, 47, 47, 47, 45, 41, 34, 26, 18, 11, 7.5])
LYING = rows([(22, -186, 14.2, 36), (18, -171, 14.2, 22), (9, -156, 12.8, 10), (-3, -142, 12, 0), (-9, -127, 12.2, 0), (-8, -111, 13.2, 0), (-4, -95, 15.2, 0), (0, -79, 18.6, 0), (0, -61, 22, 0)], [25, 27, 29, 28, 22, 16, 11, 7.6, 5, 3.4, 2.4], [0, 0, 0, 0, 0, 0, 2, 7, 13, 17, 14])
DOWN = [(R_, ((25, 25, -42), (60, 19, -30), (78, 8, -54), (86, 4.4, -42)), LEGS[0][2], SPLIT, .25), (L_, ((25, 25, -40), (58, 14, -30), (62, 8, -66), (56, 4.6, -82)), LEGS[1][2], STUMPS, .45), (R_, ((23, 22, 56), (60, 13, 40), (72, 8, 78), (80, 4.6, 92)), LEGS[2][2], MANY, -.3), (L_, ((23, 21, 58), (54, 12, 80), (56, 7.5, 114), (52, 4.6, 130)), LEGS[3][2], FUSED, -.4)]
DEADDOWN = (L_, ((30, 18, -6), (43, 10, 0), (50, 5, -9), (55, 3.6, -3)), WITHERED[2], WITHERED[3], .5); CORDDOWN = [(20, 6, 20), (32, 4, 18), (42, 2.6, 13), (52, 2.4, 16), (60, 2.2, 25), (63, 2.2, 37), (57, 2.2, 49), (60, 2.2, 62), (70, 2.2, 69)]
def main():
    hd = heads(); a = Unborn("whole", hd["shut"]); S = H.shot; w, q, k = a.pose(WAIT), a.pose(SQUEEZE, jaw=5), a.pose(STRIKE, jaw=24, nod=4); d = a.pose(LYING, DOWN, jaw=5, nod=4, dead=DEADDOWN, cord=CORDDOWN); print("whole", len(a.q), a.count, "stakes", a.nst, sum(x.tex.shape[0] * x.tex.shape[1] for x in a.q), flush=True)
    vw, vq, vk, vd = view(w, [man(82, -128)]), view(q, [man(82, -128)]), view(k, [man(4, -322)]), view(d, [lift(man(-6, -118), 24), lift(man(10, -10), 38)]); b = Unborn("open", hd["split"]); mv = part(b); vo = view(b.q, [man(108, -96)], mv); print("open", len(b.q), b.count)
    P = [(1, "waiting", vw, 860, (180, 4, 4.1, (0, 86, -60)), 700, None), (2, "waiting, side", vw, 660, (90, 6, 3.05, (0, 82, 0)), 1100, None), (3, "waiting, three quarters", vw, 760, (140, 12, 3.3, (0, 74, -10)), 900, None), (4, "the back: beads of the spine, and what shows through", vw, 640, (52, 32, 4.2, (0, 34, 26)), 900, None), (5, "warning: the teeth chatter, then the neck squeezes tight", vq, 760, (150, 6, 3.9, (0, 74, -40)), 800, None), (6, "strike", vk, 560, (90, 6, 2.6, (0, 50, -62)), 1300, None), (7, "staggered: over the neck and onto the back", vd, 660, (122, 26, 3.0, (0, 12, -66)), 1000, None), (8, "open", vo, 760, (180, 17, 3.9, (0, 56, -40)), 560, mv)]
    for n, t, v, h, (yw, pt, sc, at), dist, m in P: im = S(v, 1200, h, yw, pt, sc, at, dist=dist, mv=m); ImageDraw.Draw(im).text((18, 12), t, font=FT(22), fill=(206, 200, 188)); im.save(HERE / "pictures" / f"unborn_{n}.jpg", quality=89)
if __name__ == "__main__": main()
