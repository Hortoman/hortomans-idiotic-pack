"""The changes of phase, as stills: two moments of each, and the end. python3 changes.py [numbers] -> pictures/change_<n>.jpg
Stills only, for choosing. What moves is made as a game animation, never as a film."""
import math, sys
import numpy as np
from PIL import ImageDraw
import hydra as Y, twins as T, unborn as U, head as H
from head import fb, sm, mix, ramp, FT, HERE
from hydra import Leg, LINE, ROWL, opened, view, man, lift, heads
from twins import Carried, unit
def splay(b, deg):
    """the two halves of the face swing apart at the nape"""
    old = b.raw_head; out = []
    for K, tex, pt, side in old:
        a = math.radians(deg) * side; c, s = math.cos(a), math.sin(a); P = K - (0, 0, 2); out.append((np.stack((P[:, 0] * c - P[:, 2] * s, P[:, 1], P[:, 0] * s + P[:, 2] * c), -1) + (0, 0, 2), tex, pt, side))
    b.raw_head = out; return old
def turned(qs, at, yaw=0, tilt=0, roll=0):
    a, b, c = np.radians((yaw, tilt, roll)); R = np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a)))) @ np.array(((1, 0, 0), (0, math.cos(b), -math.sin(b)), (0, math.sin(b), math.cos(b)))) @ np.array(((math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1.)))
    for q in qs: q.K = (q.K - at) @ R.T + at
    return qs
def box(p, d, r, col):
    """a thin bar from p along d"""
    d = np.array(d, float); x = unit(np.cross(d, (.3, 1, .2))) * r; y = unit(np.cross(d, x)) * r; p = np.array(p, float); c = [x + y, x - y, -x - y, y - x]; out = []
    for i in range(4): q = H.Q_(); q.K = np.array((p + c[i], p + c[(i+1) % 4], p + d + c[(i+1) % 4], p + d + c[i])); q.tex = np.clip(np.array(col, np.float32) * (.75 + .5 * fb(np.random.default_rng(i).random((6, 6, 3)) * 9, 2, 71, 2)[..., None]), 0, 255).astype(np.float32); q.part, q.side = "bit", 0; out.append(q)
    return out
def flying(at, n, spread, size, seed, drift=(0, 1, 0)):
    """staples in the air: a back and two legs"""
    g = np.random.default_rng(seed); out = []
    for i in range(n):
        p = np.array(at[i % len(at)], float) + g.normal(0, 1, 3) * spread + np.array(drift) * g.uniform(.2, 1.4) * np.max(spread); d = unit(g.normal(0, 1, 3)); e = unit(np.cross(d, g.normal(0, 1, 3))); L = size * g.uniform(.8, 1.3); col = (118, 72, 46) if i % 3 else (132, 130, 128); out += box(p, d * L, size * .10, col) + box(p, e * L * .5, size * .09, col) + box(p + d * L, e * L * .5, size * .09, col)
    return out
def pool(x, z, r, seed=3):
    """muck and old blood on the floor"""
    q = H.Q_(); n = 300; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing="ij"); P = np.stack((u * r, 0 * u, v * r), -1); f = np.hypot(u, v) + .55 * (fb(P + seed, r * .35, 881, 4) - .5) * 2; k = fb(P, 9, 883, 4); c = ramp([(34, 10, 12), (74, 18, 20), (120, 36, 32), (150, 118, 84)], .30 + 1.0 * (k - .4)); c = mix(c, (224, 190, 170), sm(np.abs(fb(P, 7, 887, 2) - .5), .012, 0) * .35); c[f > .82] = np.nan; q.K = np.array(((x - r, .6, z - r), (x + r, .6, z - r), (x + r, .6, z + r), (x - r, .6, z + r))); c[np.isnan(c)] = -1; q.tex, q.part, q.side = c.astype(np.float32), "pool", 0; return [q]
def apart(rows, f, roll=0):
    """one list of rows made into two, moved sideways by f(i)"""
    return {sd: [(r[0] + sd * f(i), r[1], r[2], r[3] + sd * roll * min(1, f(i) / 12)) for i, r in enumerate(rows)] for sd in (1, -1)}
def shifted(legs, R, base):
    """limbs go with the piece of body they hang on"""
    return [(l[0], tuple(np.array(p) + ((R[l[0]][k][0] - base[k][0]) * l[0], 0, 0) for p in l[1])) + tuple(l[2:]) for l, k in zip(legs, (9, 9, 14, 14))]
def fallen(b, sd, x0):
    """a half on its outer side, limbs thrown out, neck along the floor"""
    rs = Carried([x0, l[0], 33 + ([0, 0, 0, 0, -1, -3, -6, -10, -14, -17, -19][i - 9] if i > 8 else 0), 0.] for i, l in enumerate(LINE)); rs.end = -90 * sd
    for i, d in zip(range(7, -1, -1), [(-.2, -.35, 1), (-.6, -.45, .8), (-.9, -.3, .7), (-.5, -.1, 1), (-.1, 0, 1), (.25, 0, 1), (.5, 0, .9), (.55, 0, .8)]): d = unit(d) * (ROWL[i+1] - ROWL[i]); n = rs[i+1]; rs[i] = [n[0] - sd * d[0], n[1] - d[2], max(n[2] + d[1], 14), 0.]
    ar, lg = Leg(U.LEGS[0 if sd > 0 else 1]), Leg(U.LEGS[2 if sd > 0 else 3]); S1, S2 = b.spot(rs, b.az(-40), sd * 12, -8), b.spot(rs, b.az(57), sd * 11, -8); m = lambda v: np.array(v) * (sd, 1, 1); return rs, ar.to(m(S1), m(S1 * (1, 0, 1) + (-sd * 56, 5, -34)), m(S1 + (-sd * 30, 30, -60)), (.8, .25, .4), (0, 0, 0)), lg.to(m(S2), m(S2 * (1, 0, 1) + (sd * 30, 5, 72)), m(S2 + (sd * 60, 25, 10)), (-.5, .25, -.6), (0, 0, 0))
def main(only=None):
    b = T.Twins("A", heads()["split"]); both = lambda r: {1: r, -1: r}; P = []; want = lambda n: not only or n in only
    # 1. the head
    up = {0: 13, 1: 9, 2: 6, 3: 4, 4: 2}; bow = [(0, r[1], r[2] + 8 + up.get(i, 0), 0) for i, r in enumerate(U.STRIKE)]
    for n, t, sp, jw, nd in ((1, "1. the head cracks: stitches snap from the nose back", 7, 3, 0), (2, "1. the head cracks: one mouth, four ways", 30, 34, 14)):
        if want(n): old = splay(b, sp); q = b.pose(both(bow), U.LEGS, jaw=jw, nod=nd); b.raw_head = old; P.append((n, t, view(q + flying([(0, 104, -262 + 12 * i) for i in range(5)] if n == 1 else [(0, 96, -240)], 11 if n == 1 else 7, (9, 7, 9) if n == 1 else (40, 26, 20), 7, 4 + n, (0, 1, -.4)), [man(-70 if n == 1 else -84, -214 if n == 1 else -190)]), 800, (161, 30, 6.6, (0, 66, -240)) if n == 1 else (180, 3, 6.4, (0, 66, -240)), 560))
    # 2. the neck
    if want(3): f = lambda i: 26 * max(0, 1 - i / 6.6) ** 1.25; R = apart(U.LYING, f, -14); q = b.pose(R, U.DOWN, jaw=8, nod=4, dead=U.DEADDOWN, cord=U.CORDDOWN); P.append((3, "2. the neck parts under you: staples fly at your face", view(q + flying([(-2, 32, -150), (0, 34, -132), (0, 36, -118)], 13, (10, 8, 10), 7, 9, (0, 1.2, .8)), [lift(man(-3, -90), 27)]), 760, (150, 30, 4.7, (0, 20, -116)), 800))
    if want(4): R = opened(0, 30); q = b.pose(R, U.LEGS, jaw=16); P.append((4, "2. two necks, and it throws you off", view(q + flying([(0, 120, -90)], 9, (40, 26, 20), 7, 12), [turned(lift(man(0, -150), 128), np.array((0, 144, -150)), 20, 60, 50)]), 860, (180, 10, 3.4, (0, 86, -80)), 700))
    # 3. the chest
    spread = lambda i: 34 * (1 - i / 10) ** .8 + 9 if i < 8 else 9 * float(np.clip((16 - i) / 6, 0, 1))
    if want(5): R = apart(U.LYING, spread); q = b.pose(R, shifted(U.DOWN, R, U.LYING), jaw=10, nod=4, dead=U.DEADDOWN, cord=U.CORDDOWN); P.append((5, "3. the chest parts under you: the stakes lean out", view(q + flying([(0, 52, -30), (0, 52, 10)], 9, (12, 6, 20), 7, 15), [lift(man(10, 4), 39)]), 760, (150, 38, 4.4, (0, 24, -34)), 800))
    if want(6): R = opened(); q = b.pose(R, shifted(U.LEGS, R, [(0,)] * 20), jaw=20); P.append((6, "3. it breathes in, and the hollow is a mouth", view(q, [turned(lift(man(0, -112), 34), np.array((0, 50, -112)), 0, -62, 14)]), 800, (180, 15, 4.3, (0, 56, -50)), 600))
    # 4. the parting
    if want(7): (r1, a1, l1), (r2, a2, l2) = fallen(b, 1, 70), fallen(b, -1, -70); q = b.pose({1: r1, -1: r2}, [a1, a2, l1, l2], dead=U.DEADDOWN, cord=U.CORDDOWN, jaw=10); q = [x for x in q if x.part != "cord"]; P.append((7, "4. the hips tear, both halves fall and lie still", view(pool(0, 10, 92) + q, [man(4, -150)]), 800, (164, 36, 2.8, (0, 12, -50)), 1000))
    if want(8): (r1, a1, l1), (r2, a2, l2) = fallen(b, 1, 78), b.twin(-1, -62, "grab", -.9, H0=62); q = b.pose({1: r1, -1: r2}, [a1, a2, l1, l2], dead=U.DEADDOWN, cord=U.CORDDOWN, jaw={1: 8, -1: 20}); q = [x for x in q if x.part != "cord"]; P.append((8, "4. one puts a hand down and stands; then the other", view(pool(10, 10, 92) + q, [man(14, -196)]), 800, (166, 16, 3.0, (0, 50, -60)), 1000))
    # the end
    if want(9):
        b.BENDS = dict(b.BENDS, ring=[(0, 1, .15), (.1, 1, 0), (.4, .9, -.1), (.8, .5, -.3), (1, 0, -.3), (.95, -.35, -.35), (.35, -.8, -.5), (.05, -.8, -.6)], gnir=[(0, 1, .15), (-.1, 1, 0), (-.4, .9, -.1), (-.8, .5, -.3), (-1, 0, -.3), (-.95, -.35, -.35), (-.35, -.8, -.5), (-.05, -.8, -.6)])
        r1, a1, l1 = still(b, 1, 34, "ring", .6); r2, a2, l2 = still(b, -1, 34, "gnir", -.8); q = b.pose({1: r1, -1: r2}, [a1, a2, l1, l2], dead=U.DEADDOWN, cord=U.CORDDOWN, jaw=20); q = [x for x in q if x.part != "cord"]; turned([x for x in q if x.side == -1], np.zeros(3), 180); g = np.random.default_rng(5); bits = []
        for i in range(26): p = np.array((g.choice((-34, 34)) + g.normal(0, 16), g.uniform(84, 150), g.normal(0, 26))); bits += box(p, unit(g.normal(0, 1, 3)) * g.uniform(3, 8), g.uniform(.6, 1.6), (112, 26, 24) if i % 3 else (214, 198, 160))
        P.append((9, "the end: each one in the other's back", view(pool(0, 0, 130, 8) + q + bits, [man(-118, -96)]), 860, (148, 24, 3.7, (0, 78, 0)), 900))
    for n, t, v, h, (yw, pt, sc, at), dist in P: im = H.shot(v, 1200, h, yw, pt, sc, at, dist=dist); ImageDraw.Draw(im).text((18, 12), t, font=FT(22), fill=(206, 200, 188)); im.save(HERE / "pictures" / f"change_{n}.jpg", quality=89); print(n, flush=True)
def still(b, sd, x0, kind, phase): old = b.AIMED; b.AIMED = False; r = b.twin(sd, x0, kind, phase); b.AIMED = old; return r
if __name__ == "__main__": main([int(x) for x in sys.argv[1:]] or None)
