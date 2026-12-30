"""The last phase: two halves, each on its own arm and leg. Three designs of the teeth on back and neck. python3 twins.py -> pictures/twins_<A|B|C>_<1..3>.jpg
The neck arches sideways like a swan's, so that nothing is twisted: the eye looks at the player, the jaws stand left and right of him like mandibles."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
import hydra as Y, unborn as U, head as H
from head import fb, vn, vein, sm, mix, ramp, FT, HERE
from hydra import Leg, LINE, ROWL, view, man, lift, heads
class Carried(list):
    """rows whose fourth number is a twist added to a frame that is carried along from the tail; no pole, no spin"""
unit = lambda v: np.array(v, float) / np.linalg.norm(v)
class Twins(Y.Hydra):
    NAMES = dict(A="A: grinders", B="B: barbed bone", C="C: forked fangs")
    def __init__(s, style, head): s.style = style; super().__init__("open", head)
    def bend(s, rows):
        if not isinstance(rows, Carried): return super().bend(rows)
        W = np.array(rows, float); f = H.Pc(ROWL, W); q = f(s.S); p = q[:, [0, 2, 1]]; T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.zeros_like(p); r = math.radians(rows.end); x = unit(np.array((1., 0, 0)) - T[-1] * T[-1, 0]); x = x * math.cos(r) + np.cross(T[-1], x) * math.sin(r)
        for i in range(len(p) - 1, -1, -1): x = unit(x - T[i] * (x @ T[i])); X[i] = x
        V = np.cross(T, X); t = np.radians(q[:, 3])[:, None]; return p, X * np.cos(t) + V * np.sin(t), V * np.cos(t) - X * np.sin(t), T, f
    # ---- teeth: nearly one size from nape to hips, and the ribs their equals
    def reach(s, a, kind):
        w = float(s.at(a)[2]); m = float(np.clip((a - s.c0) / (s.c1 - s.c0), 0, 1)); return 13.2 + 1.6 * math.sin(m * math.pi) if kind == "rib" else min(w * .90, 8.0 + 4.6 * float(sm(a, s.c0 - 40, s.c0 + 8)) + 1.2 * math.sin(m * math.pi))
    def ivory(s, seed, z0, z1, kind):
        """z0..z1: how far down the tooth this piece lies. gum, neck of the tooth stained brown, grooves, rings of growth, cracks, a glassy worn end"""
        def f(P, N, u, v_):
            t = z0 + (z1 - z0) * v_; g = np.stack((u * 5 + seed * 1.7, t * 2.2, 0 * u + seed * 3.1), -1); lon = fb(g, .5, 183, 3); rings = fb(np.stack((0 * u + seed, t * 16, u * .6), -1), 1.0, 187, 2); BO, hb, w = H.bone(P * .5 + seed, s.v); fl = np.abs(np.sin(u * np.pi * (3 if kind == "A" else 2) + seed)); c = ramp(H.TOOTH_, .70 + .6 * (lon - .5) + .30 * (rings - .5) + .18 * t - .20 * (1 - fl)); bare = {"A": sm(t, .30, .12), "B": sm(t + .3 * (lon - .5), .74, .46), "C": sm(t, .40, .20)}[kind][..., None]; c = c * (1 - bare) + BO * bare
            crack = sm(np.abs(fb(g * (1, .35, 1), .8, 189, 3) - .5), .018, .002) * (t > .2); c = mix(c, (64, 34, 24), crack * .75); neck_ = np.exp(-((t - .20) / .05) ** 2); c = mix(c, (74, 40, 24), neck_ * .60); pus = sm(fb(P, 2.6, 191, 2), .54, .62) * sm(t, .22, .10); gum = sm(t, .15, .07); c = mix(c, (132, 54, 52), gum * .9); c = mix(c, (206, 190, 128), pus * .55); bl = lon * .45 + fb(P, 3, 985, 2) * .55 + .28 * sm(t, .55, .1); c = mix(c, (84, 24, 20), sm(bl, .60, .72) * .62); worn = sm(t, .86, .97); c = mix(c, (238, 226, 194) if kind != "A" else (150, 118, 78), worn * .6)
            return c, .9 * lon + .8 * fl + .5 * rings - 1.2 * crack + .5 * hb * bare[..., 0], .9 + .6 * gum + .5 * worn
        return f
    def horn(s, Q, R, n, sd, part, z, seed, cap=False, chip=0.):
        """rings of (along the spine, across it) round the points Q. z: place of every ring on the tooth from 0 gum to 1 point"""
        Q = np.array(Q, float); R = [(r, r) if np.isscalar(r) else r for r in R]; T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); Z = np.array((0, 0, 1.)); X = Z - T * (T @ Z)[:, None]; X /= np.linalg.norm(X, axis=1, keepdims=True); W = np.cross(T, X); th = np.arange(n + 1) / n * 2 * np.pi + np.pi / n; D = np.array([x * np.cos(th)[:, None] + w * np.sin(th)[:, None] for x, w in zip(X, W)]); P = np.array([q + x * np.cos(th)[:, None] * r[0] * 1.3 + w * np.sin(th)[:, None] * r[1] * 1.3 for q, x, w, r in zip(Q, X, W, R)]); mir = np.array((sd, 1, 1.))
        if chip: P[-1] += T[-1] * (np.cos(th)[:, None] * chip)
        for i in range(len(Q) - 1):
            f = s.ivory(seed, z[i], z[i+1], s.style)
            for j in range(n): s.quad([P[i, j] * mir, P[i, j+1] * mir, P[i+1, j+1] * mir, P[i+1, j] * mir], [D[i, j] * mir, D[i, j+1] * mir, D[i+1, j+1] * mir, D[i+1, j] * mir], f, part, sd, 4.2, .08)
        if cap: s.quad([P[-1, k] * mir for k in range(4)], [T[-1] * mir] * 4, s.ivory(seed, .97, 1., s.style), part, sd, 4.2, .02)
    def grow(s):
        s.teeth = []; X = np.array((1., 0, 0)); g = np.random.default_rng(11); web = {}
        spots = [(a, "bone", 1 if i % 2 == 0 else -1, i) for i, a in enumerate(s.bones) if a <= s.c1 + 10] + [(a, "rib", 1 if i % 2 else -1, 40 + i) for i, a in enumerate(np.arange(s.c0 - 3, s.c1 - 3, 8.6))]
        for a, part, sd, seed in spots:
            c, u, t, (w, hu, hd, p) = s.frame(a); rib = part == "rib"; chest = a > s.c0 - 8; L = s.reach(a, "rib" if rib else "spine") * g.uniform(.96, 1.04); L = min(L, w * .93); k = float(s.size(a)) if not rib else 1.; k = max(k, .8) * (.86 if not chest else 1.); s.keyed = a; fl = float(s.floor(a)); lean = t * g.uniform(-1.4, 1.4); inn = u if rib else -u      # inn: towards the hollow
            root = c + u * (fl - .2 if rib else float(s.spine(a)) - .4); bow = (3.6 if chest else 1.0)                                              # both rows bow the same way over the hollow, like the two lids of a flytrap
            P = lambda x, b=0., q=0.: root - X * L * x + inn * bow * b + lean * x + t * q
            stem = [c + X * w * .66 + u * fl * .36, c + X * w * .44 + u * fl * .80] if rib else []
            sz, sr = ([.0, .05], [1.8, 2.3]) if rib else ([], [])
            base = root + X * 1.4
            if s.style == "A":                                                        # a horse's tooth: a plate with a crown, chipped slantwise, a crooked small one crowding behind
                s.horn(stem + [base, P(.16, .1), P(.62, .5), P(1., 1.3)], sr + [(2.9 * k, 2.5 * k), (2.5 * k, 1.8 * k), (3.3 * k, 1.9 * k), (2.5 * k, .75 * k)], 4, sd, part, sz + [.04 if not rib else .08, .18, .6, 1.], seed, True, g.uniform(-1.8, 1.8))
                if chest: q = g.choice((-1, 1)) * 3.1; b0 = base + inn * 2.2 + t * q; s.horn([b0, b0 - X * L * .30 + inn * .6, b0 - X * L * .60 + inn * 2.4 - t * q * .4], [(2.1, 1.6), (1.8, 1.2), (.9, .4)], 3, sd, part, [.05, .5, 1.], seed + 90)
            elif s.style == "B":                                                      # the bone itself grown out: a hooked blade with thorns, two wings at the root as a vertebra has
                s.horn(stem + [base, P(.16, 0), P(.58, .35), P(1., 2.0)], sr + [2.9 * k, (2.0 * k, 2.4 * k), (1.6 * k, 2.0 * k), .12], 4, sd, part, sz + [.06, .18, .6, 1.], seed)
                for q in (-1, 1):
                    if not rib: o = P(.12, .1, q * 1.2 * k); s.horn([o, o + t * q * 5.0 * k - X * 3.4 * k], [1.5 * k, .08], 3, sd, part, [.12, 1.], seed + q + 60)
                if chest:
                    for x_, b_ in ((.34, .1), (.62, .5)): o = P(x_, b_); s.horn([o, o + inn * 4.6 - X * 2.0], [1.2, .06], 3, sd, part, [.4, 1.], seed + 70)
            else:                                                                     # one root, two or three prongs like a cat's cheek tooth pulled long, skin hanging between neighbours
                s.horn(stem + [base, P(.34, .1)], sr + [(3.0 * k, 2.3 * k), (3.0 * k, 1.7 * k)], 4, sd, part, sz + [.06, .4], seed)
                for q, m, th_ in ((-1, 1., 1.) if seed % 4 < 2 else (1, 1., 1.), (1, .74, .82) if seed % 4 < 2 else (-1, .74, .82)): s.horn([P(.30, .05, q * 1.2 * k), P(.30 + .38 * m, .5, q * 2.6 * k), P(m, 1.5, q * 1.9 * k)], [1.75 * th_ * k, 1.35 * th_ * k, .08], 3, sd, part, [.3, .65, 1.], seed + 20 * q)
                if chest:
                    e = (P(.02, 0), P(.72, .5)); o = web.get((part, sd))
                    if o is not None and abs(o[2] - a) < 20:
                        def skin(P_, N, u_, v_, sg=seed): lo = 1 - v_; sag = .42 + 2.2 * (u_ - .5) ** 2 + .22 * (fb(np.stack((u_ * 5, v_ * 3, 0 * u_ + sg), -1), 1., 193, 3) - .5); hole = lo > sag; hol2 = fb(np.stack((u_ * 5, v_ * 3, 0 * u_ + sg + 5), -1), .8, 195, 2) > .66; c_ = ramp([(96, 30, 32), (158, 76, 68), (204, 142, 124), (226, 190, 164)], .5 + .8 * (fb(P_, 3, 197, 3) - .5)); c_ = mix(c_, (92, 18, 26), sm(vein(P_, 6, 199), .03, .005) * .7); c_ = mix(c_, (70, 14, 16), sm(lo, sag - .10, sag) * .7); c_ = c_.copy(); c_[hole | hol2] = np.nan; return c_, 0 * u_, 1.6 + 0 * u_
                        m = np.array((sd, 1, 1.)); s.keyed = None; n = len(s.q); s.quad([o[1] * m, e[1] * m, e[0] * m, o[0] * m], [inn * m] * 4, skin, part, sd, 4, .1); s.loc[n] = (o[2], a, a, o[2])
                    web[part, sd] = (*e, a)
            s.keyed = None; s.teeth.append((part, sd, a, L))
    def check(s):
        o = {}
        for part in ("bone", "rib"):
            for sd in (1, -1): r = [x[3] for x in s.teeth if x[0] == part and x[1] == sd and x[2] > s.c0 - 8]; o[part, sd] = (len(r), round(min(r), 1), round(max(r), 1))
        return o, "faces of teeth", sum(q.part in ("bone", "rib") for q in s.q), "longer than the other half is thick:", sum(t[3] > float(s.at(t[2])[2]) * .95 for t in s.teeth)
    # ---- standing
    AIMED = True
    BENDS = dict(look=[(0, .45, .9), (0, .9, .5), (0, 1, .1), (.25, 1, 0), (.7, .75, .05), (1, .0, .2), (.62, -.78, .2), (.16, -1, .12)],
                 grab=[(0, .35, 1), (0, .75, .7), (0, 1, .4), (.15, .9, .6), (.5, .35, .8), (.75, -.2, .6), (.5, -.8, .45), (.10, -1, .30)],
                 drop=[(0, 1, .5), (0, 1, .1), (0, 1, 0), (0, 1, -.2), (.1, .8, -.7), (.1, .15, -1), (0, -.35, -1), (0, -.62, -.9)])       # every bone of the neck from the shoulders up: inwards, up, forward
    def twin(s, sd, x0, kind, phase, H0=74, aim=(-20, 40, -330)):
        rs = Carried()
        for i, l in enumerate(LINE): rs.append([x0, l[0], H0 + ([2, 1, 0, -1, -3, -7, -13, -20, -27, -34, -38][i - 9] if i > 8 else 3), 0.])
        for i, d in zip(range(7, -1, -1), s.BENDS[kind]): d = unit(d) * (ROWL[i+1] - ROWL[i]); n = rs[i+1]; rs[i] = [n[0] - sd * d[0], n[1] - d[2], n[2] + d[1], 0.]
        rs.end = -90 * sd
        if s.AIMED and kind != "drop":                                                        # whatever the neck does, the last bones turn the eye to the player
            for _ in range(2):
                p, X, V, T, _f = s.bend(rs); to = unit(np.array(aim, float) - p[0]); d = math.degrees(math.atan2(sd * V[0] @ to, sd * X[0] @ to))
                for i, k in enumerate((1, 1, .82, .62, .42, .24, .10)): rs[i][3] += d * k
        ar, lg = Leg(U.LEGS[0 if sd > 0 else 1]), Leg(U.LEGS[2 if sd > 0 else 3]); S1, S2 = s.spot(rs, s.az(-40), sd * 17, -3), s.spot(rs, s.az(57), sd * 15, -5); st = 26 * math.sin(phase); up1, up2 = max(0, math.cos(phase)) * 13, max(0, -math.cos(phase)) * 13; F1, F2 = np.array((S1[0], 4.6 + up1, S1[2] - 8 - st)), np.array((S2[0], 4.6 + up2, S2[2] + 6 + st)); mir = lambda v: np.array(v) * (sd, 1, 1)
        return rs, ar.to(mir(S1), mir(F1), mir(S1 + (0, -30, 60)), (0, 1, .35), (0, 0, 0)), lg.to(mir(S2), mir(F2), mir(S2 + (0, -30, -60)), (0, 1, .45), (0, 0, 0))
    def pair(s, right, left, jaw, gap=84):
        (r1, a1, l1), (r2, a2, l2) = s.twin(1, gap, *right), s.twin(-1, -gap, *left); dy = s.spot(r2, s.az(-8), -30, -12); lp = np.array(U.WITHERED[1][0]); wr = (U.L_, tuple((np.array((-dy[0], dy[1], dy[2])) + (np.array(p) - lp) * (.5, 1, 1)) for p in U.WITHERED[1])) + tuple(U.WITHERED[2:]); return s.pose({1: r1, -1: r2}, [a1, a2, l1, l2], dead=wr, cord=[(gap + 4, 66 - 6 * i, 10 + 5 * i) for i in range(9)], jaw=jaw, nod=-8)
def main(which="ABC", only=None):
    hd = heads()
    for st in which:
        b = Twins(st, hd["split"]); print(st, "faces", len(b.q), b.check(), flush=True); look = b.pair(("look", .75), ("grab", -.9), {1: 24, -1: 34}); drop = b.pair(("drop", .4), ("look", 1.2), {1: 26, -1: 14}); tl = b.twin(1, 84, "drop", .4)[0]; nose = b.spot(tl, 0, 0, 0)
        P = [(1, "the twins", view(look, [man(-28, -205)]), 860, (180, 7, 3.7, (0, 72, -70)), 800), (2, "back and neck", view([q for q in look if q.side == 1]), 800, (318, 33, 5.3, (72, 92, -30)), 700), (3, "what it wants to do with you", view(drop, [lift(man(84, 28), 92), man(0, -170)]), 800, (218, 20, 2.75, (10, 84, -20)), 1000)]
        for n, t, v, h, (yw, pt, sc, at), dist in P:
            if only and n not in only: continue
            im = H.shot(v, 1200, h, yw, pt, sc, at, dist=dist); ImageDraw.Draw(im).text((18, 12), Twins.NAMES[st] + ", " + t, font=FT(22), fill=(206, 200, 188)); im.save(HERE / "pictures" / f"twins_{st}_{n}.jpg", quality=89)
if __name__ == "__main__": main(*sys.argv[1:2])
