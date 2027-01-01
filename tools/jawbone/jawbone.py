"""The skeleton of his picture (2027-01-01), with the jaw of a donkey. The gaze first, the rest after. Sculpted in clay (../ik/clay.py), painted in the colours of the jaw he drags (his word: the black and white was only the picture).
Measured on the picture (32.8 pixels a unit, 2 units one of the game: scale .5): eyes 6.1 apart, brow at half the height, crown 10.8 above the eyes, chin 11 below.
What makes the gaze: the head is bowed and the eyes look UP from under the brow; a lid of bone with the same middle as the eyeball falls to the nose and covers half the iris from EVERY side (his word); the lower rim of the socket is lit, the rest of the hole is black.
    python3 jawbone.py head      /tmp/jb_head.png       python3 jawbone.py body      /tmp/jb_body.png       python3 jawbone.py write      out/"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[0] / "ik"))
from clay import *
from mesh import Body, scene, seen
from gore import jerky
from ik import Skeleton, Pose, rx, ry, rz, spin, V, unit
CHAR = hx("0c0604", "1c100a", "3a2618", "6b4f36", "a08460", "c9b48c", "ead9b4"); EYE = V(3.05, -.80, -4.55); HEAD = V(0, 61.0, -4.2); BOW = 13.0
# ---- the head; its own measure: between the eyes at 0, face to -z, the lit side is x < 0
def sock(P):
    Q = half(P); q = (Q - V(3.15, -.95, -6.0)) @ rz(-11); return ball(q, (0, 0, 0), (2.45, 1.60, 3.3))
def nosehole(P): Q = half(P); return np.minimum(ball(Q, (.72, -4.15, -7.0), (.80, 1.35, 2.6)), ball(Q, (.42, -2.95, -7.4), (.48, 1.2, 2.2)))
def skull(P):
    Q = half(P); d = ball(P, (0, 4.3, 1.6), (6.5, 6.6, 8.0)); d = join(d, ball(P, (0, 4.6, -2.6), (5.7, 5.2, 4.6)), 1.6)                                          # the tall forehead
    d = join(d, ball(P, (0, -1.6, -1.6), (4.6, 4.6, 4.4)), 1.2); d = cut(d, ball(Q, (7.6, -1.2, -1.4), (2.3, 3.4, 3.6)), .9)                                          # middle of the face; temples
    d = join(d, cap(P * (.92, 1, 1), (0, -2.6, -4.4, 2.4), (0, -5.6, -4.9, 2.55)), .9)                                                                               # upper jaw
    d = join(d, beam(Q, (2.0, -4.4, -5.9, 1.0, 1.0), (4.4, -3.35, -5.2, 1.0, 1.05), (5.7, -2.5, -2.8, .7, 1.0), (5.6, -1.9, .6, .6, .85), (4.3, -1.2, 3.6, .9, 1.0)), .6)                          # cheekbone
    d = join(d, beam(Q, (5.35, 1.5, -4.4, .75, .8), (5.5, -.8, -4.0, .6, .6), (5.3, -3.0, -4.4, .8, .8)), .4); d = join(d, beam(P, (0, .4, -6.5, .95, .9), (0, -1.9, -7.3, .62, .7)), .5)
    d = cut(d, sock(P), .28)
    d = join(d, beam(Q, (0, .45, -6.35, .9, 1.0), (1.5, .50, -6.75, 1.2, 1.05), (3.3, 1.15, -6.45, 1.25, 1.1), (5.2, 2.0, -4.6, .95, 1.0)), 1.0)                                  # the brow, last: it hangs over the hole and falls to the nose
    nose = nosehole(P); d = cut(d, nose, .16); return d
def jawbone_(P):
    Q = half(P); d = beam(Q, (0, -10.1, -6.1, 1.0, 1.1), (1.7, -10.0, -5.6, .9, 1.05), (3.0, -8.9, -2.6, .7, 1.1), (3.9, -7.6, .2, .6, 1.5), (4.5, -3.0, 1.1, .5, 1.3)); return join(d, cap(P, (0, -8.9, -5.3, .8), (0, -8.7, -4.9, .8)), .5)
def crackline(P):
    """his two cracks: one jagged across the forehead right above the brow, one higher, like an old seam"""
    x, y = P[..., 0], P[..., 1]; z = .26 * np.sin(x * 2.7) + .34 * np.abs(np.mod(x * .55 + .3, 1) - .5) * 2 + .5 * (fb(P, 1.1, 301, 2) - .5); x = -x; a = np.abs(y - (2.3 + .05 * x * x - .55 * np.exp(-((x + .1) / .8) ** 2) + z)); b = np.abs(y - (7.1 - .045 * x * x + 1.3 * (fb(P, 1.5, 303, 3) - .5) + .3 * np.sin(x * 2.1))); return np.where(P[..., 2] < 0, np.minimum(a, b * .9), 9)
def soot(P, white, grain=.55, seed=0):
    """old bone as the jaw has it: dark brown in the depth, ivory where it is worn, earth and old blood in patches. white 0..1: how much is worn"""
    g, m, f = fb(P, 3.0, 311 + seed, 3) - .5, fb(P, 1.05, 313 + seed, 3) - .5, vn(P, .34, 315 + seed) - .5; t = white + .10 + .55 * g + grain * m + .34 * f; t = .06 + .94 * sm(t, .22, .92); cr = vein(P, 2.1, 317 + seed); k = sm(cr, .030, .004) * sm(fb(P, 3.6, 319, 2), .36, .52); pit = sm(vn(P, .5, 321), .74, .90); t = t * (1 - .85 * k) * (1 - .6 * pit); c = ramp(CHAR, t); c = mix(c, (98, 62, 30), sm(fb(P, 4.6, 323, 3), .50, .70) * .38); c = mix(c, (58, 15, 10), sm(fb(P, 3.4, 325 + seed, 3), .60, .72) * .55); return c, .5 * g + .35 * m - .5 * k - .3 * pit
def lookhead(nm, P, N, e, o):
    x, y, z = -P[..., 0], P[..., 1], P[..., 2]; ax = np.abs(x); lit_ = sm(x, 3.8, -.8); g = fb(P, 2.6, 335, 3) - .5                                                          # x < 0: his right, the left of the picture, is the white half; the other is burnt
    fore = np.exp(-(np.abs((x + 1.2) / 4.3) ** 2.6 + np.abs((y - 3.9) / 3.5) ** 2.8)) * sm(z, 1, -3); high = sm(y, 6.0, 7.5) * sm(y, 11.5, 9)
    w = .30 + .52 * fore + .13 * high + .20 * lit_ * sm(y, 9.5, 5) * sm(z, 1, -4) + .22 * e - .30 * sm(x, 2.0, 5.2) * sm(y, -1, 1.5) * sm(z, 2, -2) + .05 * sm(z, -2.5, 2) + .22 * sm(z, -1, 5) * sm(g, -.1, .15) * (.5 + .5 * lit_)
    q = (half(P) - V(3.15, -.95, -6.0)) @ rz(-11); r = np.hypot(q[..., 0] / 2.5, q[..., 1] / 1.66); bow = np.exp(-((r - 1.10) / .15) ** 2) * sm(q[..., 1], -.1, -.75) * sm(z, -2.6, -3.6); w = w + 1.15 * bow * (.60 + .40 * lit_)            # the lit lower rim: a bright bow under each eye
    bridge = np.exp(-((ax / .95) ** 2 + ((y + 1.5) / .95) ** 2)) * sm(z, -5, -6.4); w = w + .55 * bridge + .30 * np.exp(-((ax / 2.4) ** 2 + ((y + 6.2) / .8) ** 2)) * sm(z, -4, -6) - .30 * sm(y, -2.9, -3.8) * sm(y, -7.2, -5.6) * sm(ax, 1.2, 2.2) + .30 * np.exp(-((ax - 1.75) / .22) ** 2) * sm(y, -2.6, -3.4) * sm(y, -6.2, -5) * sm(z, -4, -5.5)
    lash = sm(np.abs(q[..., 1] - 1.35), .55, .15) * sm(q[..., 0], -2.9, -2.2) * sm(q[..., 0], 3, 2.3) * sm(z, -3, -4.5) * sm(N[..., 1], .35, -.1); hole = np.maximum(np.maximum(np.maximum(sm(sock(P), .10, -.06), lash), sm(nosehole(P), .06, -.06) * (1 - .55 * np.exp(-(ax / .13) ** 2))), sm(o, .62, .95))
    if nm == "jaw": w = .20 + .34 * e + .20 * fb(P, 2, 331, 2) + .14 * lit_; hole = sm(o, .6, .9)
    c, h = soot(P, w * (1 - hole), .55, 23); k = sm(crackline(P), .17, .05) if nm != "jaw" else 0 * x; mouth = np.exp(-((y + 8.2) / 2.2) ** 2) * sm(z, -1, -5) * sm(fb(P, 1.6, 337, 3), .42, .58); c = mix(c, (60, 14, 9), mouth * .75); c = mix(c, (20, 11, 7), k * .92); c = mix(c, (8, 4, 3), hole * .95); return c, h - .8 * k, .10 + .25 * (1 - w)
EYER, LIDR, SLANT = 1.62, 1.74, 15.0
def eyeaxes(s):
    """where the eye looks at rest (up by the bow, so at you), and the plane of the lid: through the middle of the ball AND of the iris, falling to the nose. Same middle for both, so from every side half of the iris is under it"""
    d = rx(BOW) @ V(0, 0, -1); side = V(s, 0, 0); up = unit(np.cross(side, d)); up = up if up[1] > 0 else -up; R = spin(d, SLANT * s * (1 if d[2] < 0 else -1)); a, b = R @ side, R @ up
    return (d, a, b) if a[1] * s * s > 0 else (d, R.T @ side, R.T @ up)
def eyeball(B, bone, s):
    o = HEAD + EYE * V(s, 1, 1); d, a, b = eyeaxes(s); pt = lambda az, el, r: o + r * (math.cos(el) * (math.cos(az) * d + math.sin(az) * a) + math.sin(el) * b); rad = math.radians
    def iris(q):
        n = q.P - o; n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9); x, y = n @ a, n @ b; r = np.arctan2(np.hypot(x, y), n @ d) / rad(1); g = fb(np.stack((np.arctan2(y, x) * 2.4, r * .03, 0 * r + s), -1), .42, 341, 2) - .5; glow_ = sm(r, 11, 14) * sm(r, 42, 36); c = ramp(hx("0a0403", "2a130b", "5a331c", "8a5c38"), .10 + .4 * g + .10 * sm(r, 64, 46)); c = c * (1 - glow_[..., None]) + ramp(hx("7a4a18", "d8a04a", "f8dc9a", "fffbe8"), .62 + .8 * g + .25 * sm(r, 14, 30)) * glow_[..., None]; c = mix(c, (5, 2, 2), sm(r, 13, 11)); return mix(c, (16, 7, 5), np.exp(-((r - 43) / 3.) ** 2) * .9)
    def lid(q):
        n = q.P - o; n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9); e = np.degrees(np.arcsin(np.clip(n @ b, -1, 1))); c, h = soot(q.P * 1.0, .02 + .16 * sm(e, 12, 40), .5, 5); return mix(c, (10, 5, 3), sm(e, 3, -2) * .95)
    def patch(nm, A, E, rr, f, two):
        for i in range(len(A) - 1):
            for j in range(len(E) - 1): K = [pt(rad(A[i]), rad(E[j]), rr), pt(rad(A[i + 1]), rad(E[j]), rr), pt(rad(A[i + 1]), rad(E[j + 1]), rr), pt(rad(A[i]), rad(E[j + 1]), rr)]; B.face(nm, K, o, mat(f, 11.0, True), lambda u, v: NS(N=np.broadcast_to(d, u.shape + (3,)).copy(), s=v, v=v, u=u, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False), 11.0, grow=.04, two=two)
    patch(bone, (-72, -24, 24, 72), (-62, -22, 22), EYER, iris, False); patch("head", (-82, -28, 28, 82), (-4, 30, 66), LIDR, lid, True)
def toothp(own, white):
    def f(q): g = fb(loc(q) * (1, .25, 1), .55, 351, 3) - .5; w = white + .25 * sm(q.v, .1, .5) - .45 * sm(q.v, .22, .0) + .5 * g; t = np.abs(np.mod(q.th / 1.9 + own, 1) - .5); c = ramp(CHAR, .10 + .9 * w); return mix(mix(c, (26, 14, 8), sm(t, .03, .0) * .5), (70, 20, 12), sm(q.v, .30, .0) * .45), .2 * g, .6 + 0 * g
    return paint_(f, 5, .1)
def night(): return mat(lambda q: ramp(CHAR, .05 + .10 * fb(q.P, 1.2, 361, 2)), 3, True)                                                   # the dark of the mouth: nobody sees the sky through his grin
def teeth(B):
    H = lambda p: HEAD + V(*p); rng = np.random.default_rng(7)
    def row(bone, n, y0, arch, L, wd, gone, up):
        for i in range(n):
            u = (i + .5) / n * 2 - 1; 
            if i in gone: continue
            a = u * 1.12; p = V(math.sin(a) * arch[0], 0, -math.cos(a) * arch[1] - arch[2]); y = y0 + .19 * p[0] ** 2 * (1.0 if p[0] > 0 else .62); l = L * (1 - .28 * abs(u)) * rng.uniform(.82, 1.14); w = wd * (1 - .12 * abs(u)) * rng.uniform(.9, 1.08); o = unit(V(math.sin(a), 0, -math.cos(a))); sd = -1 if up else 1; lean = rng.uniform(-.12, .12)
            a_, b_ = H(p + V(0, y, 0)), H(p + V(lean, y + sd * l, 0) + o * .12); white = .86 - .40 * sm(np.array(-p[0]), .9, 3.0)
            B.loft(bone, [a_ - V(0, sd * .35, 0), a_ * .5 + b_ * .5, b_], [w * .72, w, w * .74], toothp(rng.uniform(), float(white)), [w * .8, w * .85, w * .42], sides=5, F=tuple(o), solid=False)
            tip = b_; B.loft(bone, [tip, tip + V(0, sd * .16, 0)], [w * .74, w * .30], toothp(.3, float(white)), [w * .42, w * .16], sides=4, F=tuple(o), solid=False)
    row("head", 11, -6.75, (3.3, 2.7, 4.05), 1.55, .66, (9,), True); row("jaw", 10, -9.45, (2.9, 2.5, 3.95), 1.0, .58, (1, 8), False)
def head(B, faces=(430, 64)):
    place = lambda *p: HEAD + V(*p); I = np.eye(3); c = Clay([("bone", skull)]); v, t = c.mesh((-8, -8.5, -9.5), (8, 12, 11), .36, faces[0] * 2, twin=True, hold=12.); c.dress(B, "head", v, t, place, I, 1., lookhead, 4.8, far=3.4, sss=0., even=.7)
    c = Clay([("jaw", jawbone_)]); v, t = c.mesh((-7, -12.5, -8.5), (7, -1, 3), .36, faces[1] * 2, twin=True, hold=12.); c.dress(B, "jaw", v, t, place, I, 1., lookhead, 4.4, far=3, sss=0., even=.7)
    teeth(B); H = lambda *p: HEAD + V(*p); B.loft("head", [H(0, -5.2, -2.2), H(0, -8.6, -2.3)], [6.0, 5.0], night(), [5.4, 4.6], sides=6, dome=(0, .3), solid=False); B.loft("jaw", [H(0, -8.2, -2.0), H(0, -10.3, -2.4)], [5.4, 4.0], night(), [5.6, 5.0], sides=6, dome=(.3, 0), solid=False)
    for s, n in ((1, "R"), (-1, "L")): eyeball(B, "eye" + n, s)
    B.occ.append(("head", I, HEAD, np.array((-4.6, 0, -3.0)), np.array((4.6, 9, 7)))); B.occ.append(("head", I, HEAD, np.array((-2.6, -6, -3.2)), np.array((2.6, 0, 1))))
# ---- the rest: (+x is his right hand)
HIP, KNEE, ANK, TOE = V(3.3, 35, .2), V(3.9, 19.0, -1.2), V(3.9, 3.0, .8), V(4.3, .9, -4.2); SHO, ELB, WRI = V(8.3, 50.4, .6), V(10.0, 36.6, 1.9), V(10.6, 23.4, -1.0); PY = 20.8; PALM = V(10.6, PY, -1.6); LEG = 5.0                                          # LEG: so much longer are the legs than first drawn
def boned(white=.40, res=5.0, side=0.):
    """a burnt bone: black, the white worn through along the ridge that looks forward"""
    def f(q): e = ends(q, .16); front = sm(-q.N[..., 2] + .35 * q.N[..., 1], -.2, .9); c, h = soot(loc(q) * (1, .55, 1), white + .24 * front + .22 * e + side + .10 * sm(q.P[..., 0], -4, 8), .6, q.seed % 7); return c, h, .25 + 0 * h
    return paint_(f, res, .2, 0.)
def sinew_(dark=.85): j = jerky(); return mat(lambda q: j(q) * dark, j.res, True)
def ivorypaint(blood=1.):
    """the jaw of the donkey: the palest thing he has, and the only one with a colour: what dried on it"""
    def f(q):
        P = loc(q); g = fb(P, 1.9, 371, 3) - .5; c = ramp(IVORYS, .62 + .5 * g + .2 * sm(q.v, 0, .5)); t = np.abs(np.mod(q.th / 1.1 + .3 * g, 1) - .5); c = mix(c, (40, 26, 18), sm(t, .10, .02) * .7); m = sm(fb(P, 1.5, 373, 3) + .18 * q.v, .44, .58); c = mix(c, (52, 11, 8), m * .85 * blood); return c, .3 * g - .2 * sm(t, .1, 0), .4 + .5 * m
    return paint_(f, 7, .1)
IVORYS = hx("140d09", "3a2a1c", "66543c", "98846a", "c4b496", "e2d8c0", "f6f2e4")
def donkey(P):
    """half the lower jaw: held by the thin part in front, where a donkey has no teeth. Along -z from the fist; teeth and ramus look down, so it bites when it falls"""
    Q = np.stack((P[..., 0], -P[..., 1], -P[..., 2]), -1); d = beam(Q, (0, 1.5, -5.0, .8, .7), (0, .5, -2.5, .75, .95), (0, .0, 2.5, .72, 1.0), (0, -.5, 9.0, .8, 2.0), (0, -.2, 15.5, .75, 2.9)); d = join(d, beam(Q, (0, .2, 15.6, .75, 2.8), (0, 5.0, 18.2, .5, 2.5), (0, 9.0, 18.8, .5, 1.9), (0, 11.0, 19.9, .6, 1.0)), .9)
    d = join(d, ball(Q, (0, 11.0, 20.1), (1.3, .75, .85)), .7); d = join(d, beam(Q, (0, 8.0, 18.0, .5, 1.3), (0, 12.4, 16.7, .38, .75)), .5); d = join(d, cap(Q, (0, -2.4, 15.0, .55), (0, -1.0, 18.9, .6), (0, 3.0, 20.8, .55)), .5); return cut(d, ball(half(Q), (1.1, 3.6, 17.4), (.85, 2.6, 1.5)), .3)
def donkeylook(nm, P, N, e, o):
    g, m = fb(P * (1, 1, .4), 2.0, 381, 3) - .5, fb(P, .8, 383, 2) - .5; cr = vein(P * (1, 1, .5), 2.6, 385); k = sm(cr, .022, .003); z = -P[..., 2]; t = .60 + .55 * g + .22 * m + .30 * e - .45 * o; c = ramp(IVORYS, t); c = mix(c, (24, 15, 10), k * .8); hand_ = sm(z, 4.5, 2.5); c = mix(c, (22, 18, 16), hand_ * .55)
    b = sm(-P[..., 1] + 4.5 * g + .16 * (z - 12), 2.2, 5.0) * sm(z, 3, 8); c = mix(c, ramp(hx("0c0303", "1e0706", "3a0c09", "561510"), .5 + 1.1 * g), b * .88); return c, .5 * g + .2 * m - .4 * k, .3 + .5 * b
def skeleton():
    S = Skeleton(); S.add("pelvis", None, (0, 31.5, 1), (0, 35, 1)); S.add("spine", "pelvis", (0, 34, 1.4), (0, 40, 2.2)); S.add("chest", "spine", (0, 40, 2.4), (0, 51, 1.2)); S.add("neck", "chest", (0, 51, 1.2), HEAD + V(0, -3.5, 3.6)); S.add("head", "neck", HEAD + V(0, -3.5, 3.6), HEAD + V(0, 6, -3)); S.add("jaw", "head", HEAD + V(0, -3.0, 1.1), HEAD + V(0, -10, -6))
    for s, n in ((1, "R"), (-1, "L")):
        m = V(s, 1, 1); S.add("eye" + n, "head", HEAD + EYE * m, HEAD + EYE * m + V(0, 0, -1.6), (0, 1, 0)); S.add("collar" + n, "chest", V(1.2, 51.0, -2.6) * m, SHO * m); S.add("arm" + n, "collar" + n, SHO * m, ELB * m, (0, 0, -1)); S.add("fore" + n, "arm" + n, ELB * m, WRI * m, (0, 0, -1)); S.add("hand" + n, "fore" + n, WRI * m, PALM * m, (-s, 0, 0))
        S.add("thigh" + n, "pelvis", HIP * m, KNEE * m); S.add("shin" + n, "thigh" + n, KNEE * m, ANK * m); S.add("foot" + n, "shin" + n, ANK * m, TOE * m, (0, 1, 0))
    for i in range(4): a = V(-10.6, PY, -3.0 + 1.25 * i); S.add(f"claw{i}", "handL", a, a + V(.1, -2.6, -.1), (1, 0, 0)); S.add(f"tip{i}", f"claw{i}", a + V(.1, -2.6, -.1), a + V(.5, -5.0, -.1), (1, 0, 0))
    S.add("weapon", "handR", PALM + V(0, -.6, 0), PALM + V(0, -.6, -12), (0, 1, 0))
    for s, n in ((1, "R"), (-1, "L")): m = V(s, 1, 1); S.add("rib" + n, "chest", V(1.5, 44.2, 2.6) * m, V(6.0, 42.5, -1.0) * m, (0, 1, 0)); S.add("dag" + n, "hand" + n, (PALM + V(0, -.6, 0)) * m, (PALM + V(0, -.6, -12)) * m, (0, 1, 0))          # the rib he tears out, and the same rib in his fist
    return S
RIB = 5
def daggers(hands="RL"):
    """a rib as a dagger: held by its thick end, still wet there, split to a point where it broke. Not painted with the rest: the weapon it takes the place of would hide it"""
    D = Body((-16, 10, -18), (16, 34, 8), .55); p = boned(.5); wet = sinew_()
    for n in hands:
        o = S0["weapon"]["head"] * V(1 if n == "R" else -1, 1, 1); s = 1 if n == "R" else -1; at = lambda x, y, z: o + V(s * x, y, -z)
        D.loft("dag" + n, [at(.3, .2, -3.4), at(0, 0, -1), at(-.5, .1, 4), at(-.4, .5, 8), at(.5, 1.2, 11.5), at(1.5, 2.0, 14)], [1.5, 1.15, 1.25, 1.2, .9, .12], p, [1.0, .9, .85, .75, .5, .1], sides=4, solid=False); D.loft("dag" + n, [at(.3, .2, -3.2), at(.5, -1.0, -4.0), at(.2, -2.6, -3.8)], [.9, .5, .1], wet, sides=3, solid=False)
    D.paint(); return D.quads
def limb_(B, bone, a, b, w, P, flat=1., sides=5, knob=1.55):
    """a long bone: thin in the middle, two knuckles at each end"""
    a, b = V(*a), V(*b); t = lambda k: a + (b - a) * k; B.loft(bone, [t(0), t(.10), t(.30), t(.70), t(.90), t(1)], [w * knob * .8, w * knob, w, w * .92, w * knob * .95, w * knob * .75], P, [w * knob * .7 * flat, w * knob * .8 * flat, w * .95, w * .9, w * knob * .8 * flat, w * knob * .6 * flat], sides=sides, dome=(.5, .5), solid=True)
def body(B, G):
    bp, dim, pale = boned(), boned(.30), boned(.52); rng = np.random.default_rng(3); I = np.eye(3)
    for i in range(5): y = 34.6 + 1.35 * i; z = 1.5 + .16 * i; B.loft("spine", [(0, y - .5, z), (0, y, z), (0, y + .5, z)], [2.3, 1.8, 2.3], bp, sides=6); B.loft("spine", [(0, y, z + .6), (0, y - .5, z + 3.0)], [.8, .35], dim, [1.2, .6], sides=4, solid=False)
    for i in range(7): y = 41.2 + 1.5 * i; z = 2.5 + .9 * math.sin(i / 6 * 3.14); B.loft("chest", [(0, y - .62, z), (0, y + .62, z)], [2.2, 2.2], dim, sides=5); B.loft("chest", [(0, y, z + .6), (0, y - 1.0, z + 3.1)], [.8, .3], bp, [1.3, .6], sides=4, solid=False)
    a, b = V(0, 51, 1.2), HEAD + V(0, -4.2, 3.4)
    for i in range(5): p = a + (b - a) * (i / 4.4); B.loft("neck", [p + V(0, -.5, .1), p + V(0, .05, 0), p + V(0, .55, -.1)], [2.5, 1.7, 2.5], pale, [2.2, 1.6, 2.2], sides=6); B.loft("neck", [p + V(0, 0, .6), p + V(0, -.5, 2.6)], [.7, .3], dim, sides=4, solid=False)
    for s in (1, -1):                                                                     # ribs: back, out and down, and forward to the breastbone; one broken
        for i in range(9):
            y = 50.6 - 1.28 * i; w = (4.0, 5.0, 5.6, 5.9, 6.0, 5.9, 5.5, 4.9, 4.1)[i]; f = (3.3, 4.2, 4.8, 5.2, 5.4, 5.3, 4.6, 3.0, 1.0)[i]; d = .9 + .30 * i; u = np.linspace(.06, 1, 7) if not (s < 0 and i == 4) else np.linspace(.06, .60, 6)
            X = [V(s * (w * math.sin(min(t, .93) * 2.72 + .05)), y + .7 * math.sin(t * 3.1) - d * t ** 1.3 * 1.25, 2.9 - (2.9 + f) * (1 - math.cos(t * 2.95)) / 2) for t in u]
            if i < 7 and len(u) == 7: X[-1] = V(s * .9, 48.9 - 1.05 * i, -f + .1)
            B.loft("chest" if i != RIB else "ribR" if s > 0 else "ribL", X, [.95] + [.72] * (len(u) - 2) + [.95], pale if i < 5 else bp, [1.05] + [1.15] * (len(u) - 2) + [.8], sides=4, solid=i % 2 == 0)
    B.loft("chest", [(0, 50.8, -3.0), (0, 49, -3.9), (0, 45.5, -5.0), (0, 42.6, -5.4), (0, 41.2, -5.3)], [2.9, 1.9, 1.7, 1.8, .7], pale, [.9, .8, .8, .8, .5], sides=6, dome=(.3, .2))
    B.loft("chest", [(0, 49.5, .4), (0, 46, .2), (0, 42, .0), (0, 39.6, .6)], [5.0, 7.2, 7.0, 3.0], mat(lambda q: ramp(CHAR, .04 + .30 * (fb(q.P * (1, .4, 1), 1.3, 391, 3) - .32)), 4, True), [4.2, 6.4, 6.2, 3.0], sides=8, dome=(.3, .5))                       # what is left inside: burnt
    for s, n in ((1, "R"), (-1, "L")):
        m = V(s, 1, 1); wh = boned(.50 if s > 0 else .28); B.loft("collar" + n, [V(.9, 50.9, -2.9) * m, V(3.4, 51.9, -3.1) * m, V(6.2, 51.9, -1.4) * m, V(8.6, 51.8, -.2) * m], [1.7, 1.25, 1.2, 1.9], wh, [1.5, 1.1, 1.0, 1.3], sides=6, dome=(.4, .4))                   # the collarbones of the picture
        B.loft("collar" + n, [V(8.2, 51.6, .8) * m, V(5.9, 49.0, 3.4) * m, V(3.9, 44.8, 4.9) * m, V(3.5, 42.8, 4.9) * m], [2.0, 4.0, 2.3, .8], dim, [1.2, .7, .6, .5], sides=6, F=(0, .3, 1)); B.loft("collar" + n, [V(3.2, 48.4, 4.9) * m, V(6.0, 50.2, 4.2) * m, V(9.2, 52.0, 1.0) * m], [.6, .8, 1.5], wh, sides=4)
        ap = boned(.42 if s > 0 else .24); limb_(B, "arm" + n, SHO * m, ELB * m, 1.55, ap); B.loft("arm" + n, [SHO * m + V(-s * .5, 1.0, 0), SHO * m + V(0, -.9, 0)], [2.9, 2.7], ap, sides=7, dome=(.8, .4))
        o = V(.62 * s, 0, 0); limb_(B, "fore" + n, ELB * m + o * .8, WRI * m + o, .95, ap, 1, 4, 1.5); limb_(B, "fore" + n, ELB * m - o * .8 + V(0, 1.0, .4), WRI * m - o + V(0, .6, 0), .85, ap, 1, 4, 1.5)
        limb_(G, "thigh" + n, HIP * m + V(s * .6, 0, 0), KNEE * m + V(0, .6, 0), 1.95, boned(.36 if s > 0 else .22), 1, 5, 1.6); G.loft("thigh" + n, [HIP * m + V(-s * 1.2, .9, 0), HIP * m + V(s * .9, -.3, 0)], [2.3, 1.7], dim, sides=6, dome=(.8, 0)); G.loft("shin" + n, [KNEE * m + V(0, 1.1, -1.5), KNEE * m + V(0, -.9, -1.6)], [1.7, 1.2], pale, [1.0, .8], sides=6, dome=(.6, .6))
        limb_(G, "shin" + n, KNEE * m + V(-s * .2, -.2, 0), ANK * m + V(-s * .3, .2, 0), 1.6, boned(.38 if s > 0 else .24), 1, 5, 1.6); limb_(G, "shin" + n, KNEE * m + V(s * 1.4, -1.4, .7), ANK * m + V(s * .9, -.1, .2), .7, dim, 1, 4, 1.4)
        G.loft("foot" + n, [ANK * m + V(0, -.2, 2.2), ANK * m + V(0, -.5, .6), ANK * m + V(s * .1, -.9, -1.6)], [1.6, 2.2, 2.6], bp, [1.9, 2.1, 1.5], sides=6, dome=(.7, .2))
        for i in range(5): x = s * (i - 2) * .86; a_ = ANK * m + V(x * .55 + s * .2, -1.3, -1.6); b_ = ANK * m + V(x * 1.02 + s * .4, -2.35, -5.0 + .25 * i); G.loft("foot" + n, [a_, (a_ + b_) / 2 + V(0, .25, 0), b_, b_ + V(s * .05, -.15, -1.9 + .2 * i)], [.75, .55, .7, .3], bp, sides=4, solid=False)
        for i in range(4):                                                             # hands: the left one open, the right one round the jaw
            z = -3.0 + 1.25 * i; k0 = WRI * m + V(0, -.5, .25 * (i - 1.5)); k1 = V(10.6 * s, PY, z); B.loft("hand" + n, [k0, (k0 + k1) / 2, k1], [.8, .6, .85], ap, sides=4, solid=False)
            if s < 0: [B.loft(b0, [S_(b0, 0), (S_(b0, 0) + S_(b0, 1)) / 2, S_(b0, 1)], [.80, .55, .70] if b0[0] == "c" else [.68, .5, .2], ap, sides=4, dome=(.5, 0), solid=False) for b0 in (f"claw{i}", f"tip{i}")]
            else: c_ = V(10.6, 0, 0); B.loft("handR", [k1, k1 + V(1.0, -1.1, 0), k1 + V(.75, -2.4, 0), k1 + V(-.6, -2.9, 0), k1 + V(-1.5, -2.1, 0), k1 + V(-1.45, -1.1, 0)], [.85, .7, .78, .66, .6, .3], ap, sides=4, solid=False)
        t0 = WRI * m + V(-s * .5, -.6, -.9); B.loft("hand" + n, [t0, t0 + V(-s * 1.1, -1.5, -1.6), t0 + V(-s * 1.4, -3.0, -2.5) if s < 0 else t0 + V(-.9, -2.9, -2.6), t0 + V(-s * 1.1, -4.4, -2.9) if s < 0 else t0 + V(.4, -3.6, -3.2)], [.9, .7, .7, .25], ap, sides=4, solid=False)
    def hips(P): Q = half(P); d = beam(Q, (1.0, 33.2, 2.6, 1.2, 2.2), (3.6, 34.4, 1.8, .7, 2.6), (5.6, 35.4, -.2, .5, 1.5), (5.3, 34.0, -2.2, .5, .8)); d = join(d, cap(Q, (4.0, 33.4, .6, 1.2), (3.6, 30.4, .2, 1.5), (2.4, 28.6, -1.0, .8), (0, 28.8, -2.0, .75)), .8); d = join(d, cap(Q, (3.3, 30, .8, 1.0), (2.9, 27.2, 1.6, .75), (1.9, 27.4, .2, .6), (1.6, 28.7, -1.4, .6)), .5); d = join(d, beam(P, (0, 34.6, 2.4, 1.9, 1.2), (0, 31.2, 3.6, 1.1, .9), (0, 29.0, 2.8, .4, .5)), .7); return d
    def hiplook(nm, P, N, e, o): c, h = soot(P, .24 + .5 * e - .35 * o + .12 * sm(P[..., 0], -2, 5) + .12 * sm(-N[..., 2], 0, 1)); return c, h, .2 + 0 * h
    c = Clay([("bone", hips)]); v, t = c.mesh((-7.5, 25, -4.5), (7.5, 38, 6), .4, 150, twin=True, hold=4.); c.dress(B, "pelvis", v, t, lambda *p: V(*p), I, 1., hiplook, 4.5, far=3, sss=0., even=.6); B.occ.append(("pelvis", I, V(0, 31, 1), V(-4, -2, -1.5), V(4, 3, 2)))
    j = sinew_()                                                                       # what dried on him: cords from rib to hip, at the elbow, the neck
    for a_, b_, w in (((2.2, 41.5, -3.6), (3.4, 35.6, -1.0), .8), ((-2.2, 41.0, -3.8), (-3.9, 35.4, -.8), .9), ((-.6, 41.3, -4.6), (.5, 34.6, -.4), .7), ((3.7, 41.4, 1.5), (4.4, 35.4, 1.0), .8), ((-3.8, 41.8, 1.2), (-4.2, 35.6, 1.0), .6)): a_, b_ = V(*a_), V(*b_); B.loft("spine", [a_, a_ * .55 + b_ * .45 + V(0, 0, .9), b_], [w * 1.3, w * .6, w * 1.2], j, sides=4, solid=False)
    hung_ = rag(); 
    for bone, K, up in (("spine", ((-3.8, 41.6, -4.4), (-.2, 41.0, -5.3), (-1.4, 35.4, -4.0), (-3.2, 36.6, -3.4)), (0, 0, -1)), ("collarR", ((7.6, 51.0, -1.6), (10.0, 51.0, .6), (10.4, 45.6, -.2), (8.6, 46.6, -1.9)), (.6, 0, -1)), ("pelvis", ((1.2, 33.8, -2.0), (5.4, 35.2, -2.6), (5.2, 25.4, -3.4), (2.2, 24.0, -3.0)), (0, 0, -1)), ("pelvis", ((-4.8, 34.8, 2.0), (-.8, 33.6, 4.2), (-1.4, 23.6, 4.6), (-4.0, 25.4, 3.6)), (0, 0, 1))): B.sheet(bone, K, hung_, 6, up)
def rag():
    """skin that hangs and has dried: long drops torn out of it, the free end in points, a pale lip along every tear"""
    def f(q):
        x, v = q.th, q.v; P = q.P; g = fb(P * (1, .3, 1), 1.0, 401, 3) - .5; hang = .62 + .36 * fb(np.stack((x * 2.2 + q.seed * 3.1, 0 * v, 0 * v), -1), .5, 403, 2) * 1.2; gone = sm(v, hang - .01, hang + .01) + sm(fb(P * (1, .28, 1), 1.9, 405, 2) + .10 * v, .62, .635); lip = np.exp(-((v - hang + .05) / .04) ** 2); c = ramp(hx("140a07", "341d12", "5e3a22", "8a5d38", "b48a5c"), .46 + 1.1 * g - .15 * v); c = mix(c, (196, 164, 120), lip * .5); return c, .6 * g, .1 + 0 * g, (gone > .5) | (np.abs(x) > .96 - .25 * v * fb(P, .9, 407, 2))
    return paint_(f, 6, .2, 0., True)
S0 = skeleton(); S_ = lambda b, e: S0[b]["tail" if e else "head"]
def weapon(B):
    o = S0["weapon"]["head"]; c = Clay([("ivory", donkey)]); v, t = c.mesh((-2.2, -14, -22.5), (2.2, 4.4, 6.5), .34, 210); c.dress(B, "weapon", v, t, lambda *p: o + V(*p), np.eye(3), 1., donkeylook, 6.0, far=2.5, sss=.3, even=.6); ip = ivorypaint()
    for i in range(6): z = -6.2 - 1.62 * i; y0 = -1.0 - .22 * i; B.loft("weapon", [o + V(0, y0 + .6, z), o + V(0, y0 - 1.7 - .12 * i, z + .1)], [1.25, 1.05], ip, [1.75, 1.6], sides=4, F=(0, 0, -1), dome=(0, .25), solid=False)
    for i in (-1, 0, 1): B.loft("weapon", [o + V(i * .5, -1.6, 4.8), o + V(i * .75, -2.3, 6.9)], [.7, .6], ivorypaint(0.), [1.0, .35], sides=4, solid=False)
HK = .40                                                                              # the head is drawn large, for the gaze; on the body it is this much smaller: he is 7 to 9 heads tall (his word)
LEGS = ("thighR", "thighL", "shinR", "shinL", "footR", "footL")
def lift(S, B):
    """everything that is not a leg stands LEG higher"""
    u = V(0, LEG, 0)
    for q in B.quads: q.o = q.o + u
    for n in S.names():
        if n not in LEGS: S[n]["head"], S[n]["tail"] = S[n]["head"] + u, S[n]["tail"] + u
def shrink(S, B):
    p = S["head"]["head"].copy(); H = ("head", "jaw", "eyeR", "eyeL")
    for q in B.quads:
        if q.bone in H: q.o, q.eu, q.ev, q.res = p + (q.o - p) * HK, q.eu * HK, q.ev * HK, q.res / HK
    for n in H: b = S[n]; b["head"], b["tail"], b["L"] = p + (b["head"] - p) * HK, p + (b["tail"] - p) * HK, b["L"] * HK
def unseen(S, B):
    """faces nobody ever sees, in several poses from all around"""
    P = Pose(S); P.root("pelvis", np.eye(3), S["pelvis"]["head"]); gaze(P); Q = Pose(S); Q.root("pelvis", np.eye(3), S["pelvis"]["head"]); Q.turn("chest", rx(-25) @ ry(30)); gaze(Q, 0, 30, jaw=-22); [Q.turn(b, rx(70)) for b in ("armR", "armL", "thighR")]; [Q.turn(b, rx(-50)) for b in ("shinR", "shinL", "foreR") if b in S.b]
    held, B.quads = [q for q in B.quads if q.bone[:3] == "dag"], [q for q in B.quads if q.bone[:3] != "dag"]          # where the weapon is now
    n = seen(B.quads, [P.bones(), Q.bones()], [(y, pi) for y in range(0, 360, 45) for pi in (-25, 15, 55)], 11., 900); k = [q for q, c in zip(B.quads, n) if c > (1 if q.bone in ("head", "jaw", "eyeR", "eyeL") else 26)]; d = len(B.quads) - len(k); B.quads = k + held; return d
def build():
    S = skeleton(); B = Body((-18, -3, -28), (18, 76, 14), .55); G = Body((-12, -3, -12), (12, 42, 8), .55); head(B); body(B, G); weapon(B); B.prune(); G.prune(); B.paint(); G.paint(); B.quads += daggers(); shrink(S, B); lift(S, B); B.quads += G.quads; print("never seen", unseen(S, B)); return S, B
def gaze(P, bow=BOW, yaw=0., roll=0., up=None, side=0., jaw=0.):
    """the head bows by `bow`; the eyes are built looking up by as much"""
    P.turn("head", ry(yaw) @ rx(-bow) @ rz(roll)); P.turn("jaw", rx(jaw)); [P.turn(e, ry(side)) for e in ("eyeL", "eyeR")]
if __name__ == "__main__":
    from PIL import Image
    if sys.argv[1] == "head":
        S = skeleton(); B = Body((-14, 44, -18), (14, 76, 12), .5); head(B); B.paint(); print("faces", len(B.quads), "texels", B.texels()); P = Pose(S); P.root("pelvis", np.eye(3), S["pelvis"]["head"]); gaze(P); at = tuple(HEAD + V(0, 0, 0)); O = []
        for y, pi, sc in ((180, 0, 27), (150, 4, 27), (180, -28, 27), (180, 25, 27), (125, -18, 27)): O.append(scene(B.quads, P.bones(), y, pi, sc, 560, 660, at, None, 2, (52, 54, 54)))
        Image.fromarray(np.concatenate(O, 1)).save("/tmp/jb_head.png")
    if sys.argv[1] == "body":
        S, B = build(); hh = (10.9 + 11.2) * HK; print("faces", len(B.quads), "texels", B.texels(), "bones", len(S.names()), "heads tall", round((S["head"]["head"][1] + (10.9 + 3.5) * HK) / hh, 2)); P = Pose(S); P.root("pelvis", np.eye(3), S["pelvis"]["head"]); gaze(P)
        Image.fromarray(np.concatenate([scene(B.quads, P.bones(), y, pi, 12, 480, 960, (0, 36, -2), None, 2, (92, 94, 94)) for y, pi in ((180, 0), (148, 6), (90, 2), (25, 8))], 1)).save("/tmp/jb_body.png")
    if sys.argv[1] in ("write", "moves"):
        import jawmoves; jawmoves.write(sys.argv[1] == "moves")
