"""His skull, second design (his word, 2026-12-30: narrow, angular, a strong evil face). No round thing in it: a long wedge cut from flat planes, worn pale along every edge.
In its own measure: the neck hole at 0, face to -z. Corners are given for +x and mirrored; what is only on one side says so."""
from king import *
C_ = dict(A0=(0, 21.6, -4.2), A1=(3.3, 20.6, -2.6), A2=(4.6, 17.8, .8), B0=(0, 16.4, -9.0), B1=(2.8, 16.8, -7.6), B2=(5.0, 16.8, -3.6), C0=(0, 10.6, -11.3), C1=(2.5, 12.3, -10.7), C2=(6.2, 16.9, -6.0), I=(.85, 9.7, -9.2), D1=(2.4, 11.2, -8.4), D2=(5.3, 14.6, -5.0),
    E0=(1.1, 8.3, -9.4), E1=(3.4, 8.7, -8.6), E2=(5.9, 11.6, -5.2), F0=(2.0, 9.9, -4.6), F1=(4.0, 11.8, -3.4), G1=(6.3, 9.4, -5.0), G2=(5.0, 6.6, -4.6), N0=(0, 9.0, -10.9), N1=(.85, 7.2, -10.6), N2=(1.35, 4.0, -10.3), N3=(0, 3.4, -11.2), X=(0, 5.9, -7.6), M1=(2.1, 2.8, -10.4), M2=(2.9, 4.2, -7.4), M3=(3.7, 5.2, -3.4), M0=(0, 2.7, -11.4),
    T0=(0, 0, -11.9), T1=(1.95, 0, -10.8), T2=(2.8, .3, -7.2), T3=(3.5, 1.0, -3.0), H1=(4.9, 14.2, -.4), H2=(4.6, 10.4, .8), H3=(3.9, 6.6, 1.4))
BONES = ("A0 A1 B1 B0", "A1 A2 B2 B1", "B0 B1 C1 C0", "B1 B2 C2 C1", "C0 C1 D1 I", "C1 C2 D2 D1", "C0 I E0 N0", "N0 E0 E0 N1", "N1 E0 E1 N2", "N2 E1 M2 M1", "E1 E2 G1 G2", "E1 G2 M3 M2", "N3 N2 M1 M0", "M0 M1 T1 T0", "M1 M2 T2 T1", "M2 M3 T3 T2", "D2 C2 E2 E2", "C2 B2 A2 H1", "C2 H1 H2 E2", "E2 H2 H3 G2")
DARKS = ("I D1 F0 F0", "D1 D2 F1 F0", "D2 E2 F1 F1", "E2 E1 F1 F1", "E1 E0 F0 F1", "E0 I F0 F0", "N0 N1 X X", "N1 N2 X X", "N2 N3 X X")
JAW = dict(P1=(3.9, -1.4, -2.6), P2=(2.9, -3.0, -7.4), P3=(1.5, -4.0, -11.2), P0=(0, -4.2, -12.3), Q1=(4.4, -4.6, -1.4), Q2=(3.1, -7.2, -7.0), Q3=(1.1, -10.6, -11.2), Q0=(0, -12.6, -12.6), R1=(4.4, 9.4, 1.8), R2=(4.8, -2.6, 2.6), R0=(4.2, 8.2, -.6))
JAWS = ("P0 P3 Q3 Q0", "P3 P2 Q2 Q3", "P2 P1 Q1 Q2", "R0 R1 R2 P1", "P1 R2 Q1 Q1")
CUTS = ((1, 1.3, 13.6, 4.5, 16.4, .42, 1), (1, 1.3, 15.4, 4.0, 18.0, .36, 0), (1, 1.2, 17.3, 3.0, 19.4, .28, 0), (-1, 1.5, 15.0, 4.6, 18.0, .34, 0), (-1, 3.4, 7.6, 2.4, 3.6, .16, 0), (1, 4.4, 8.2, 3.0, 4.8, .16, 0))          # side, from, to, how wide, does something burn in it
class Wedge:
    def __init__(s, at, R, k): s.at, s.R, s.k = np.array(at, float), R, k; hinge = V(0, 5.2, .6); O = rx(-13); s.jaw = lambda *p: s(*(hinge + O @ (np.array(p, float) - hinge))); s.hinge = s(*hinge)
    def __call__(s, *p): return s.at + s.R @ (np.array(p, float) * s.k)
    def back(s, P): return (P - s.at) @ s.R / s.k
    def dirv(s, *p): return s.R @ np.array(p, float)
    def planes(s, B, bone, table, faces, paint, F, inside, dark=False):
        for f in faces:
            for e in (-1, 1):
                K = [F(e * table[n][0], *table[n][1:]) for n in f.split()]; K = K if e > 0 else [K[1], K[0], K[3], K[2]]; m = sum(K) / 4; n = nrm(np.cross(K[2] - K[0], K[3] - K[1])); c = F(*inside); n = n if n @ (m - c) > 0 else -n; n = -n if dark else n; B.seed += 1; sd = B.seed; L = float(np.linalg.norm(K[3] - K[0]) + np.linalg.norm(K[2] - K[1])) / 2; w = float(np.linalg.norm(K[1] - K[0]) + np.linalg.norm(K[2] - K[3])) / 2
                B.face(bone, K, m - n * 2, paint, lambda u, v, n=n, sd=sd, L=L, w=w: NS(N=np.broadcast_to(n, u.shape + (3,)).copy(), s=v * L, v=v, L=L, th=(u - .5) * 2, W=max(w, 1.), l=np.stack((u, v, u), -1), seed=sd, end=False, u=u, w=w), 4.8, grow=.10)
    def build(s, B, open_=0):
        k = s.k; go = B.loft; w_ = lambda *a: [x * k for x in a]; up, fw = s.dirv(0, 1, 0), s.dirv(0, 0, -1); base = biopaint(.58, 9.0, .30, 4.8, 0); hull = biopaint(.48, 3.0, .40, 4.4)
        def cutpaint(q):
            c = base(q); l = s.back(q.P); edge = np.minimum(np.minimum(q.u, 1 - q.u) * q.w, np.minimum(q.v, 1 - q.v) * q.L) / k; chip = edge + .35 * (smooth(q.P, .8, 401) - .5); c = np.where((chip < .26)[..., None], c * 1.30 + (20, 15, 9), np.where((chip < .55)[..., None], c * 1.10, c * .90)); c = c * (.92 + .006 * np.clip(l[..., 1], 0, 12))[..., None]
            for e, x0, y0, x1, y1, w, hot in CUTS:
                X, Y = l[..., 0] * e, l[..., 1]; u = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); d = np.hypot(X - x0 - u * (x1 - x0), Y - y0 - u * (y1 - y0)); r = w * (.35 + 1.0 * np.sin(np.pi * np.clip(u * .9 + .05, 0, 1))); f = l[..., 2] < -2; below = (Y - y0 - u * (y1 - y0)) < 0
                c = np.where((f & below & (d < r + .32))[..., None], c * 1.32, c); c = put(c, f & (d < r), np.array((9, 5, 6.))); c = put(c, f & (d < r * .42) & (hot > 0) & (u > .12) & (u < .8), shade(hexs("8a2404", "ff8a1c", "ffe08a"), .9 - u)) if hot else c
            return c
        cp = mat(cutpaint, 4.8); cp.soil = .45; s.planes(B, "skull", C_, BONES, cp, s, (0, 11, -1)); s.planes(B, "skull", C_, DARKS, pitch(.26), s, (0, 11, 4), False)
        B.occ.append(("skull", s.R, s(0, 0, 0), np.array((-3.6, 2, -2.6)) * k, np.array((3.6, 18, 6)) * k)); B.occ.append(("jaw", s.R, s(0, 0, 0), np.array((-2.4, -8, -8)) * k, np.array((2.4, -5, -2)) * k))
        # the brow goes on as a blade past the temple; the cheekbone too, with air behind it
        for e in (-1, 1):
            go("skull", [s(e * 5.2, 15.6, -7.0), s(e * 6.3, 17.2, -4.6), s(e * 7.0, 19.8, .2)], w_(2.0, 1.7, .12), base, w_(1.5, 1.1, .1), 4, s.dirv(e, 0, 0), turn=0, solid=False); go("skull", [s(e * 5.4, 8.6, -6.4), s(e * 6.7, 9.9, -3.6), s(e * 6.1, 11.2, .8), s(e * 4.4, 11.8, 3.6)], w_(1.9, 1.7, 1.1, .9), base, w_(.9, .7, .6, .7), 4, s.dirv(e, 0, 0), turn=0, solid=False)
        # the head drawn out backwards, with a keel
        go("skull", [s(0, 13.6, -2.2), s(0, 14.4, 2.4), s(0, 17.6, 8.0), s(0, 21.2, 13.6), s(0, 25.2, 18.4), s(0, 28.4, 21.6)], w_(9.4, 10.6, 9.4, 7.0, 4.2, .4), hull, w_(14.0, 16.0, 12.2, 8.6, 5.4, .5), 6, up, turn=0)
        for t0, a, w, d in ((s(0, 17.0, 6.8), V(0, .42, .9), 10.3, 12.8), (s(0, 20.4, 12.4), V(0, .58, .81), 8.2, 9.8), (s(0, 23.6, 16.6), V(0, .65, .76), 5.8, 7.0)): ax = s.R @ unit(a); go("skull", [t0 - ax * .6 * k, t0 + ax * .6 * k], w_(w, w * .93), goldpaint(.55, lines=.6), w_(d, d * .93), 6, up, turn=0, solid=False)
        # teeth: needles, no two alike, along the wedge
        def along(names, tab, t):
            Q = [V(-tab[n][0], *tab[n][1:]) for n in names[::-1]] + [V(*tab[n]) for n in names[1:]]; a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; return np.array([np.interp((t * .5 + .5) * a[-1], a, np.array(Q)[:, i]) for i in range(3)])
        def tooth(b, p, L, r, gold, lean):
            F = s if b == "skull" else s.jaw; sg = -1 if b == "skull" else 1; d = V(p[0] * .05, sg, lean); go(b, [F(*(p - d * .4)), F(*(p + d * L * .5 + V(0, 0, -.10 * L))), F(*(p + d * L))], w_(r, r * .80, .08), toothpaint(gold), w_(r * 1.2, r * .95, .08), 4, fw, turn=0, solid=False)
        for t, L, r, g in ((-.86, 2.6, 1.0, 0), (-.66, 3.6, 1.1, 0), (-.46, 7.4, 1.5, 0), (-.27, 3.0, 1.0, 1), (-.09, 4.2, 1.1, 0), (.10, 3.3, 1.05, 0), (.28, 4.0, 1.05, 0), (.47, 5.6, 1.45, 1), (.66, 3.2, 1.05, 0), (.86, 2.3, .95, 0)): tooth("skull", along(("T0", "T1", "T2", "T3"), C_, t) + (0, .1, .5), L, r, g, .06)
        for t, L, r, g in ((-.80, 2.2, .95, 0), (-.58, 4.4, 1.2, 0), (-.36, 2.6, 1.0, 0), (-.17, 3.6, 1.05, 0), (.0, 2.4, .95, 0), (.19, 3.2, 1.0, 0), (.38, 2.4, 1.0, 1), (.60, 5.0, 1.25, 0), (.82, 2.4, .95, 0)): tooth("jaw", along(("P0", "P3", "P2", "P1"), JAW, t) + (0, -.1, .5), L, r, g, -.03)
        J = s.jaw; jp = cp; s.planes(B, "jaw", JAW, JAWS, mat(lambda q: _jaw(q, base, k), 4.8), J, (0, -3, 0)); inner = pitch(.24); go("jaw", [J(0, -4.4, -10.6), J(0, -4.4, -6), J(0, -3.0, .4)], w_(2.6, 5.4, 8.0), inner, w_(.5, .6, .5), 4, up); go("skull", [s(0, .5, -10.4), s(0, .9, -6), s(0, 1.6, -1.0)], w_(3.0, 5.4, 6.4), inner, w_(.5, .6, .6), 4, up); go("skull", [s(0, 7.0, .6), s(0, -3.0, 1.6), s(0, -7.2, .6)], w_(7.4, 8.4, 6.0), inner, w_(.7, .7, .5), 4, fw, solid=False)
        go("jaw", [J(.2, -2.6, -.6), J(-.2, -2.9, -4.2), J(.4, -2.8, -8.0), J(1.0, -1.4, -10.4)], w_(2.6, 2.4, 1.7, .3), tendrilpaint(.40), w_(1.5, 1.4, 1.0, .3), 5, up, smooth=5, solid=False)
        # eyes: two slits that burn, longer than they are high
        for e in (-1, 1):
            K = [s(e * x, y, z) for x, y, z in ((1.45, 9.95, -7.4), (4.75, 13.15, -5.2), (4.85, 12.75, -5.2), (2.9, 9.7, -6.9))]; K = K if e > 0 else K[::-1]; B.face("skull", (K[0], K[1], K[2], K[3]), sum(K) / 4 - fw, mat(lambda q: shade(hexs("6a1402", "e0560a", "ffa426", "ffe48a", "fffbe4"), 1.12 - 1.0 * np.abs(q.v * 2 - 1) ** 1.3 - .95 * np.clip(q.u - .22, 0, 1) - .8 * np.clip(.12 - q.u, 0, 1) * 5 + .5 * (smooth(q.P, .6, 405) - .5)), 8, True), lambda u, v: NS(N=np.broadcast_to(fw, u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 8)
        for e in (-1, 1): [go("skull", [s(e * x0, y0, z0), s(e * (x0 + 1.5), y0 - 1.6, z0 + 3.4), s(e * (x0 + .8), y0 + 1.2, z0 + 7.4), s(e * 3.4, y0 + 5.0, z0 + 10.5)], w_(1.5, 1.6, 1.5, 1.2), hosepaint(.28), None, 4, s.dirv(e, 0, 0), smooth=5, solid=False) for x0, y0, z0 in ((4.0, 8.4, -1.2), (3.8, 11.2, 1.6))]                 # what fed him, plugged in behind the cheek
        # crown: a band as sharp as the bone, a gold blade down to the brow, and the serpent
        gp = goldpaint(.56, 4.4); R_ = [(-5.0, 19.4, 3.6), (-5.1, 18.8, -.8), (-3.5, 18.6, -5.9), (0, 18.2, -8.2), (3.5, 18.6, -5.9), (5.1, 18.8, -.8), (5.0, 19.4, 3.6)]
        for p, q in zip(R_, R_[1:]): go("skull", [s(*p), s(*q)], w_(.8, .8), gp, w_(2.2, 2.2), 4, up, solid=False)
        go("skull", [s(0, 18.6, -8.5), s(0, 14.6, -10.4), s(0, 11.2, -11.7)], w_(2.6, 1.7, .2), gp, w_(.9, .8, .3), 4, fw, turn=0, solid=False); go("skull", [s(0, 17.6, -9.2), s(0, 15.4, -10.2)], w_(1.1, .7), mat(lambda q: shade(LAPIS_, .62 + .3 * q.N[..., 1] + .4 * (smooth(q.P, .7, 79) - .5)), 5), w_(.8, .7), 4, fw, turn=0, solid=False)
        go("skull", [s(0, 18.4, -8.0), s(0, 20.4, -9.6), s(0, 22.8, -9.2), s(0, 24.8, -8.6), s(0, 25.4, -10.8)], w_(1.2, 2.0, 3.6, 1.8, .5), gp, w_(1.0, .9, .8, 1.2, .5), 4, fw, turn=0, solid=False)
        return s
def _jaw(q, base, k):
    c = base(q); edge = np.minimum(np.minimum(q.u, 1 - q.u) * q.w, np.minimum(q.v, 1 - q.v) * q.L) / k + .35 * (smooth(q.P, .8, 403) - .5); return np.where((edge < .26)[..., None], c * 1.42 + (22, 17, 10), np.where((edge < .55)[..., None], c * 1.10, c * .86))
