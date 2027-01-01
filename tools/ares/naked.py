"""Ares, the war engine: the naked creature under the armour (T64, 2027-01-01; second shape, after his sketches). Our own animal, from the owner's words: knuckle-walker with one iron scythe for a hand, blind bony head,
a beak that is one jagged blade above and one below, loose hide, wings burned off and capped, back spines sawn flat so that the plates would fit.
    python3 naked.py            pictures to /tmp/ares_*.png      python3 moves.py [write]       first moves, game files to models/game/naked"""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / "ik"), str(HERE.parent / "nyarlathotep/living")]
from clay import *
from brush import *
import mesh; mesh.GAMELIGHT = True; mesh.finer(1.4)
from mesh import Body, scene, unit as un, look as camera
from ik import Skeleton, Pose, V, rx, ry, rz, spin, periodic, through, Gait, Limb
import bedrock; bedrock.INSET = .10
from bedrock import write, check
HIDE = hx("2c1b22", "5c3a40", "936562", "c19286", "dcb7a6", "edd6c6", "f9eee4"); BACK = hx("18171e", "302f3a", "535363", "7d7c8a", "a7a3ab", "cec8c8"); LIVID = hx("16060a", "3a1018", "6e2430", "9c4a4c", "c48478", "e4bca8")
IRON = hx("08080a", "17181b", "2b2d31", "474a4e", "6f7376", "a3a6a5", "dfe2de"); BRONZE = hx("100d0a", "2b2118", "4d3c2a", "726046", "9a8868", "cdbf9e"); SKULL = hx("0e0a09", "2c211b", "5a4736", "8c7558", "b8a27c", "dccba4", "f5ecd2"); CHAR = hx("060405", "120c0c", "241716", "43261f")
G = lambda s: (V(s, 1, 1), s)
STUB = V(14.5, 60, 1); STUB0 = V(7.5, 50, -7); WRIST = V(16, 6.5, -15); ELBOW = V(21.5, 27, 3); SHO = V(11.5, 41, -15)
def near_(P, a, r): return np.clip(1 - np.linalg.norm(half(P) - a, axis=-1) / r, 0, 1)
def folds_(Q, per, seed, w=.085):
    """long lines that run, split and end: where a stretched noise crosses its middle. -> dark of the line, how high the skin stands between two"""
    a = np.abs(vn(Q / per, 1.0, seed) * .8 + vn(Q / per + 17, .55, seed + 1) * .2 - .5) * 2; return sm(a, w, .0), sm(a, 0, .42)
def soft(p): p.even = True; return p                                                          # round things: painted so that the flat light of the game does not show the faces
def leather(*a, res=4.6, **k): f = paint_(lambda q: hide_at(q.P, q.N, 0., .1), res, .5); f.even = True; return f
OXIDE = hx("0e0c0c", "1b1413", "2e1f1b", "462c21", "633c28", "86502f", "a86a3a", "bd8c5c")
def traps(q):
    """where water stays on this face: along its lower rim, and in the seam it comes out of; and how far below its upper rim a place lies (that is where streaks begin)"""
    y = q.P[..., 1]; lo, hi = float(y.min()), float(y.max()); steep = np.clip(1.2 - 1.3 * np.abs(q.N[..., 1]), 0, 1); d = np.minimum(np.minimum(q.u, 1 - q.u) * q.W, np.minimum(q.v, 1 - q.v) * q.L); return sm(y - lo, 2.6, .1) * steep * (hi - lo > 1.5), sm(d, .9, .05), hi - y, steep
def oxide(c, h, P, wet=0., q=None, amount=1.):
    """rust as it really grows (his word, 2027-01-01, 16:33: "3, but with better rusting, investigate on rust"). What the sources say: it lies in layers, dark grey to black below (goethite, magnetite), orange outside (lepidocrocite, the young one); it is spotty; it begins at edges, in crevices and where water stays, and holds more water once it is there; it takes more room than the iron, so it stands up and flakes; water carries it down in streaks. So: one field says how far a place has gone, and the colours follow from that alone: clean, ochre breath, orange rim, brown scale, black heart. wet: 0 to 1, where the water stays"""
    low = seam_ = top = 0.; steep = 0.
    if q is not None: low, seam_, top, steep = traps(q)
    wob = np.stack((fb(P, 2.6, 741, 3), fb(P, 2.6, 743, 3), fb(P, 2.6, 745, 3)), -1) - .5; Q = P + 3.2 * wob; big = fb(Q, 8.5, 747, 4); mid = fb(Q, 2.3, 749, 3); fine = fb(P, .75, 751, 2) - .5; speck = vn(P, .62, 753)
    m = .70 * big + .34 * mid - .060 + .34 * (np.asarray(wet) - .35) + .13 * low + .05 * seam_ + .05 * fine + .16 * (amount - 1)          # how far it has gone
    breath, rim, scale, heart = sm(m, .42, .53), sm(m, .535, .575), sm(m, .570, .605), sm(m, .655, .74)
    c = mix(c, c * np.array((.98, .80, .62)) + np.array((20, 10, 2)), breath * .62); c = mix(c, ramp(OXIDE, .72 + .30 * (mid - .5) + .34 * fine), breath * sm(speck, .74, .88) * .55)          # first a brown breath over the steel, and in it single points
    c = mix(c, ramp(OXIDE, .68 + .50 * fine + .5 * (fb(P, 3.1, 767, 2) - .5)), rim * (.35 + .55 * sm(fb(P, 4.5, 769, 2), .40, .62)))                                                                                     # the young rust at the front: orange
    c = mix(c, ramp(OXIDE, .44 + .42 * fine + .55 * (fb(Q, 1.5, 755, 3) - .5)), scale * .94)                                                                     # behind it thick brown scale, never of one colour
    c = mix(c, ramp(OXIDE, .13 + .28 * fine), heart * .90)                                                                                                     # its oldest part is nearly black
    pit = sm(vn(P, 1.05, 757), .74, .90) * scale; c = mix(c, (20, 13, 12), pit * .72)
    cell = fb(Q, 1.25, 759, 2); off = sm(cell, .60, .66) * scale; edge_ = sm(np.abs(cell - .60), .035, .004) * scale; c = mix(c, ramp(OXIDE, .62 + .5 * fine), off * (1 - .55 * heart) * .55); c = mix(c, (12, 8, 8), edge_ * .55)          # where a flake has fallen it is fresh again, and its edge throws a shadow
    lane = fb(P * (1., .05, 1.), .95, 761, 2) + .30 * (fb(P * (1., .25, 1.), 2.2, 763, 2) - .5); long_ = np.clip(1 - np.asarray(top) / (3.5 + 11 * fb(P * (1, .02, 1), 1.7, 765, 2)), 0, 1) if q is not None else 0.; run = sm(lane, .52, .66) * long_ * steep * (1 - scale) * amount; c = mix(c, ramp(OXIDE, .56 + .30 * long_ + .2 * fine), run * .78)          # and what the rain has washed out of the seam above
    h = h + .05 * rim * (1 + 2 * fine) + .42 * scale + .30 * fine * scale - .34 * off - .55 * pit + .10 * heart; return c, h, np.clip(breath * .35 + rim * .5 + scale * .4, 0, 1)
def iron(tone=.46, res=4.5, rust=.5, groove=False):
    def f(q):
        P = loc(q); ham = vn(P, 1.5, 331) - .5; big = fb(P, 4, 333, 3) - .5; scr = sm(vein(P * (1, .22, 1), 1.3, 335), .02, .002); c = ramp(IRON, tone - .02 + .20 * ham + .34 * big); e = np.clip(np.minimum(q.v, 1 - q.v) * 9, 0, 1); c = mix(c, (196, 200, 196), scr * .18); c, h, ru = oxide(c, .16 * ham + .2 * big - .12 * scr, P, .50 + .20 * (1 - e)); return c, h, .50 * (1 - ru)
    return soft(paint_(f, res, .4, .15))
def ballhide(): f = paint_(lambda q: hide_at(q.P, q.N, .05, .15), 3.0, .5); return soft(f)
def bronze(tone=.5, res=5.):
    def f(q): P = loc(q); ham = vn(P, 1.2, 341) - .5; big = fb(P, 3, 343, 3) - .5; c = ramp(BRONZE, tone + .3 * ham + .45 * big); c = mix(c, (58, 104, 88), sm(fb(P, 2, 345, 3), .56, .68) * .6); return c, .25 * ham + .2 * big, .9 + 0 * ham
    return soft(paint_(f, res, .4, .15))
def edge(res=5.):
    """the scythe: forged black spine, a groove, a ground edge that has been used"""
    def f(q):
        P = loc(q); a = np.abs(q.th) / np.pi; ham = vn(P, 1.6, 351) - .5; big = fb(P, 5, 353, 3) - .5; c = ramp(IRON, .34 + .3 * ham + .4 * big); g = np.exp(-((a - .62) / .05) ** 2) * sm(q.v, .04, .1) * sm(q.v, .8, .6); lim = .25 + .22 * (fb(P, 3.2, 355, 3) - .5); k = sm(a, lim + .03, lim); lines = fb(P, 2.4, 357, 3) - .5; c = mix(c, ramp(IRON, .74 + .5 * lines + .5 * sm(a, .10, .0)), k); c = mix(c, (12, 11, 13), sm(np.abs(a - lim - .015), .02, 0) * .6); ru = sm(fb(P, 2.6, 359, 3), .55, .68) * (1 - k); c = mix(c, (70, 38, 22), ru * .5); st = sm(fb(P * (1, .3, 1), 1.8, 361, 3) + .5 * (q.v - .8), .58, .66); c = mix(c, (62, 14, 12), st * .55); return c * (1 - .6 * g[..., None]), .3 * ham * (1 - k) - .5 * g, 1.25 * (1 - .8 * ru)
    return paint_(f, res, .15, .1)
def horn(res=6., t0=.30, t1=.86):
    def f(q): P = loc(q); l = fb(P * (1, .16, 1), .5, 371, 3) - .5; c = ramp(SKULL, t0 + (t1 - t0) * sm(q.v, .05, .8) + .35 * l); c = mix(c, (52, 26, 16), sm(q.v + .3 * l, .22, .0) * .7); return c, .25 * l, .9 + 0 * l
    return soft(paint_(f, res, .15))
def sawn():
    """a spine cut flat: rings of the bone, a dark core"""
    def f(q): P = loc(q); l = fb(P * (1, .3, 1), .7, 373, 3) - .5; return ramp(SKULL, .42 + .6 * l + .30 * sm(q.v, .5, 1)), .3 * l, .3 + 0 * l
    return soft(paint_(f, 5, .4))
# ---------------------------------------------------------------- bones. Shape after his sketches of 2027-01-01: one arched back, a head almost half as long carried low, small hind legs, short tail
NECK = [V(0, 35, -25), V(0, 33, -30.5), V(0, 31.5, -35.5), V(0, 31.5, -40.5)]
TAIL = [V(0, 33.8, 42), V(0, 32.8, 50), V(0, 31.4, 57.5), V(0, 30.6, 65), V(0, 31, 71)]                  # it was long once, and is docked now
LEG = [V(8, 30, 33), V(12.5, 18.5, 24), V(11, 10.5, 34), V(11.5, 2.9, 27.5)]
def px(a, b):
    """a point of his sketch of the head (pixels of the photo) in the measure of the head: y, z"""
    a, b = a - 850., b - 740.; return ((-.843 * a - .539 * b) - 215) * .0269 + 3.3, -(-.539 * a + .843 * b) * .0269
TILT = rx(-15); HK = 1.40; JO = rx(-7); JP = V(0, *px(668, 1022))
def HEAD_AT(*p): return NECK[-1] + TILT @ (V(*p) * HK)
def JAW_AT(*p): return HEAD_AT(*(JO @ (V(*p) - JP) + JP))
TAX = TILT @ rx(3) @ V(0, 0, -1); TON = HEAD_AT(0, -1.6, -5.6); TL = 9.6; NT = 6                               # the tongue: three lengths, one inside the other, on this line
NN = 6; NZ = [V(0, float(np.interp(-z, [25, 30.5, 35.5, 40.5], [35, 33, 31.5, 31.5])), z) for z in np.linspace(-25.6, -41.0, NN + 1)]          # six short pieces: each bends so little that nothing has to cut through its neighbour
def skeleton():
    S = Skeleton(); A = S.add; A("root", None, (0, 0, 0), (0, 4, 0)); A("pelvis", "root", (0, 32, 33), (0, 34, 20)); A("belly", "pelvis", (0, 35, 20), (0, 36, 4)); A("chest", "belly", (0, 36, 4), (0, 35, -22))
    for i in range(NN): A(f"neck{i+1}", f"neck{i}" if i else "chest", NZ[i], NZ[i + 1])
    A("head", f"neck{NN}", NECK[-1], NECK[-1] + V(0, -4, -24)); A("jaw", "head", HEAD_AT(*JP), JAW_AT(0, -5, -22)); [A(f"tongue{i+1}", f"tongue{i}" if i else "head", TON, TON + TAX * TL) for i in range(NT)]
    A("cheek", "head", HEAD_AT(*JP), HEAD_AT(*JP) + V(0, -3, 0)); A("mask", "head", HEAD_AT(0, 5, 6), HEAD_AT(0, 5, -20)); A("maskjaw", "head", HEAD_AT(0, -3.6, 4), HEAD_AT(0, -6, -20))                                                                      # the steel, empty in the naked one
    for i in range(4): A(f"tail{i+1}", f"tail{i}" if i else "pelvis", TAIL[i], TAIL[i + 1])
    for n, s in (("l", 1), ("r", -1)):
        m = lambda p: V(p[0] * s, p[1], p[2]); A("scap_" + n, "chest", m((7, 49, -9)), m(SHO), (0, 0, -1)); A("arm_" + n, "scap_" + n, m(SHO), m(ELBOW)); A("fore_" + n, "arm_" + n, m(ELBOW), m(WRIST)); A("scythe_" + n, "fore_" + n, m(WRIST), m(WRIST + V(1, 1, 10)), (0, 1, 0)); A("fist_" + n, "fore_" + n, m(WRIST), m(WRIST + V(0, -5, 0)), (0, 0, -1)); A("stub_" + n, "chest", m(STUB0), m(STUB))
        A("thigh_" + n, "pelvis", m(LEG[0]), m(LEG[1])); A("shin_" + n, "thigh_" + n, m(LEG[1]), m(LEG[2])); A("foot_" + n, "shin_" + n, m(LEG[2]), m(LEG[3])); A("toes_" + n, "foot_" + n, m(LEG[3]), m(LEG[3] + V(0, -2, -7)))
    for n, s in (("l", 1), ("r", -1)):                                                                  # in-between pieces of hide: each joint has one that turns half as far
        for nm, par, j in (("hs_", "chest", SHO), ("he_", "arm_" + n, ELBOW), ("hh_", "pelvis", LEG[0]), ("hk_", "thigh_" + n, LEG[1])): A(nm + n, par, V(j[0] * s, j[1], j[2]), V(j[0] * s, j[1] - 3, j[2]))
    A("ht", "pelvis", TAIL[0], TAIL[0] + V(0, 0, 4)); A("wattle1", "chest", (0, 27, -22), (0, 18, -22)); A("wattle2", "neck2", (0, 27, -30), (0, 18, -30)); A("wattle3", "neck5", (0, 27, -38), (0, 18, -38)); A("apron", "belly", (0, 20, 6), (0, 11, 6)); return S
# ---------------------------------------------------------------- the head: his outline, traced, and swollen into one smooth bone (his word, 2027-01-01, 01:11: "one smooth shape", not angular). No struts, no spikes
SKULLLINE = ((930, 645), (850, 590), (800, 542), (750, 518), (690, 535), (630, 572), (560, 605), (505, 650), (440, 735), (365, 845), (290, 950), (225, 1050), (182, 1140), (140, 1215), (100, 1290), (72, 1350), (82, 1402), (130, 1424), (195, 1412), (232, 1380), (252, 1335), (320, 1290), (385, 1262), (425, 1210), (446, 1130), (480, 1062), (530, 1008), (600, 985), (640, 1005), (690, 985), (720, 905), (770, 845), (840, 790), (893, 742), (925, 695))
unpx = lambda y, z: (850 + -.843 * ((y - 3.3) / .0269 + 215) - .539 * (-z / .0269), 740 + -.539 * ((y - 3.3) / .0269 + 215) + .843 * (-z / .0269))      # the other way round: from the measure of the head back to his photo
HOOKLINE = tuple(unpx(y, z) for y, z in ((6.6, -23.7), (6.25, -25.4), (5.4, -27.1), (4.1, -28.5), (2.5, -29.4), (.8, -29.65), (-.8, -29.3), (-2.1, -28.5), (-3.0, -27.5), (-1.9, -27.95), (-.8, -28.2), (.4, -28.1), (1.4, -27.6), (2.0, -26.8), (2.4, -25.7), (2.5, -24.5), (3.0, -22.7), (5.0, -22.7)))                          # curled back to a long sheer point like the bill of a bird of prey (his word, 2027-01-01, 06:34: they were straight; 07:37: they used to be sharper)
HX = 1.18                          # two hooks side by side (his word, 01:25: he had drawn them one behind the other by mistake); the hook of the lower jaw goes up between them
LUMPLINE = ((585, 640), (530, 616), (470, 618), (420, 648), (388, 704), (370, 780), (348, 862), (420, 850), (500, 740))
JAWLINE = ((636, 992), (690, 1008), (722, 1055), (708, 1115), (665, 1188), (600, 1268), (535, 1345), (500, 1420), (462, 1508), (405, 1575), (350, 1622), (306, 1640), (258, 1606), (216, 1548), (172, 1448), (232, 1516), (280, 1538), (325, 1515), (378, 1470), (418, 1410), (438, 1330), (442, 1245), (470, 1182), (520, 1146), (575, 1122), (600, 1085), (606, 1040))
class Trace:
    """how deep a point of the side view lies inside a drawn line; from a fine table"""
    def __init__(s, line):
        from scipy.interpolate import CubicSpline; from scipy.ndimage import map_coordinates; s.mc = map_coordinates; K = np.array([px(*p) for p in line]); K = np.concatenate((K, K[:1])); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1) ** .5)]; C = CubicSpline(t, K, bc_type="periodic")(np.linspace(0, t[-1], 420)); s.lo = C.min(0) - 4; s.h = .12; n = np.ceil((C.max(0) + 4 - s.lo) / s.h).astype(int); G = np.stack(np.meshgrid(*[s.lo[i] + np.arange(n[i]) * s.h for i in (0, 1)], indexing="ij"), -1); D = np.full(G.shape[:2], 1e9); ins = np.zeros(G.shape[:2], bool)
        for a, b in zip(C[:-1], C[1:]):
            e = b - a; u = np.clip(((G - a) @ e) / (e @ e + 1e-12), 0, 1); D = np.minimum(D, np.linalg.norm(G - a - u[..., None] * e, axis=-1)); k = (G[..., 0] < a[0]) != (G[..., 0] < b[0]); ins ^= k & (G[..., 1] < a[1] + (G[..., 0] - a[0]) * (e[1] if abs(e[0]) > 1e-9 else 0) / (e[0] if abs(e[0]) > 1e-9 else 1))
        s.D = np.where(ins, D, -D)
    def __call__(s, y, z): q = np.stack(((np.asarray(y) - s.lo[0]) / s.h, (np.asarray(z) - s.lo[1]) / s.h)); return s.mc(s.D, q.reshape(2, -1), order=1, mode="nearest").reshape(np.shape(y))
SKULLT, LUMPT, JAWT, HOOKT = Trace(SKULLLINE), Trace(LUMPLINE), Trace(JAWLINE), Trace(HOOKLINE)
def swollen(t, x, w, r):
    """depth t inside the line -> a cushion of half breadth w, round over r at its rim"""
    k = np.clip(t / r, 0, 1); h = w * np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)); return np.where(t > 0, np.maximum((np.abs(x) - h) * .62, -t), np.hypot(t, np.maximum(np.abs(x), 0)))
def curve_(line, P, w):
    """nearness to a line drawn on the side of the head, 1 on it"""
    K = np.array([px(*p) for p in line]); d = np.full(P.shape[:-1], 1e9); q = P[..., 1:]
    for a, b in zip(K, K[1:]): e = b - a; u = np.clip(((q - a) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - u[..., None] * e, axis=-1))
    return np.exp(-(d / w) ** 2)
RIDGE = ((655, 665), (690, 700), (702, 750), (685, 800), (640, 825), (585, 845), (520, 900)); RIDGE2 = ((425, 995), (412, 1040), (375, 1085), (335, 1130), (295, 1185)); HOLE = px(176, 1275)
def skullsolid(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; t = SKULLT(y, z); W = lin(z, (-30, 1.7), (-26, 1.75), (-21, 1.95), (-16, 2.9), (-11, 4.0), (-5, 4.7), (0, 4.6), (4, 3.9)); W = W * lin(y - lin(z, (-24, 1.2), (-16, 3.2), (-9, 2.2), (0, -2)), (-3.5, .55), (1.0, 1.0)); side = sm(np.abs(x), .8, 2.0)
    W = W + side * (.95 * curve_(RIDGE, P, .95) + .55 * curve_(RIDGE2, P, .9) - .75 * curve_(((600, 745), (560, 790)), P, 1.7))                                                          # his two lines as soft swellings; the blind hollow where an eye would be
    d = swollen(t, x, W, lin(z, (-26, 1.5), (-18, 2.4), (-8, 4.2), (4, 4.0))); d = join(d, swollen(LUMPT(y, z), x, 2.1, 1.7), .9)                                                         # the lump on the crown
    d = join(d, swollen(HOOKT(y, z), np.sqrt((np.abs(x) - HX) ** 2 + 1e-6), .66, .8), .35)
    return cut(d, ball(P, (0, px(660, 1000)[0] - .8, px(660, 1000)[1]), (2.6, 3.0, 4.2)), .6)                          # the hollow between the joints of the jaw
def nostril(P): return np.hypot((P[..., 1] - HOLE[0]) / 1.0, (P[..., 2] - HOLE[1]) / 1.15) - .98
def skullclay(P): return cut(skullsolid(P), nostril(P), .5)
def jawclay(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; c = lin(z, (-13.2, 0), (-10.8, 1.2), (-8, 2.9), (-5, 3.9)); return swollen(JAWT(y, z), np.sqrt((np.abs(x) - c) ** 2 + .0004), lin(z, (-29, 1.0), (-22, 1.35), (-15, 1.3), (-6, 1.35)), 1.5)      # two arms that melt into one beam
UPEDGE = ((586, 984), (545, 1000), (508, 1030), (478, 1066), (457, 1106), (444, 1148), (432, 1192), (412, 1228), (380, 1262), (338, 1282), (292, 1302)); LOWEDGE = ((566, 1126), (530, 1142), (496, 1160), (468, 1186), (450, 1220), (441, 1262), (439, 1306), (433, 1352), (420, 1402), (396, 1444), (360, 1486))
BEAK = [None]                                                                                           # another paint for the cutting edges: the living bird has a beak of one colour
def ridge_(B, bone, line, tr, AT, turn, x0, high, lean, n=17):
    """the cutting edge: the rim of the jaw drawn out into one sickle of the same bone, hollow ground, thinner than paper at the rim (his word, 01:26: incredibly sharp, it cuts by the curve it carries). high: how far it stands out, lean: where along it is deepest. The upper passes beside the lower; as the two curves cross, the cut runs from back to front like shears"""
    from scipy.interpolate import CubicSpline
    K = np.array([px(*p) for p in line]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; L = t[-1]; S_ = CubicSpline(t, K); R_ = []
    for a in np.linspace(0, 1, n):
        q = S_(a * L); g = un(S_(min(L, a * L + .2)) - S_(max(0, a * L - .2))); o = np.array((g[1], -g[0])); o = o if float(tr(*(q + o * .8))) < float(tr(*(q - o * .8))) else -o; h = .03 + high * math.sin(math.pi * a ** lean) ** .82; w = .45 + .55 * math.sin(math.pi * a) ** .5
        R_.append([V(x0 * b + sg * w * k, *(q + o * (h * d - c) + g * .22 * h * d * d)) for sg, k, d, c, b in ((-1, 1.5, 0, 1.1, .2), (-1, .30, .46, .05, .9), (0, 0, 1, 0, 1), (1, .30, .46, .05, .9), (1, 1.5, 0, 1.1, .2))])
    R_ = np.array(R_); du = np.gradient(R_, axis=0); dv = np.gradient(R_, axis=1); Nn = nrm_(np.cross(du, dv)); ctr = R_[:, [0, -1]].mean(1)[:, None]; Nn = np.where((((R_ - ctr) * Nn).sum(-1) < 0)[..., None], -Nn, Nn); Nn[:, 2] = nrm_(R_[:, 2] - ctr[:, 0]); deep = np.array((0, .46, 1, .46, 0)); orig = AT(0, 0, 0)
    def paint(q):
        P = ((q.P - orig) @ turn) / HK; c, h, w = skulllook("", P, q.N, .30 * q.v, .34 * (1 - sm(q.v, 0, .6))); l = fb(P * (1, .30, 1.6), .42, 431, 2) - .5; e = q.v + .04 * (fb(P, 1.6, 433, 2) - .5); hone = sm(e, .66, .70); c = mix(c, ramp(KERATIN, .62 + .6 * l + .3 * e), .5 * (1 - hone)); c = mix(c, ramp(SKULL, .90 + .25 * l), sm(e, .34, .66) * .62); c = mix(c, (250, 249, 240), hone * (.72 + .5 * l)); c = mix(c, (92, 62, 42), sm(np.abs(e - .67), .035, 0) * .65); c = mix(c, (255, 255, 255), sm(e, .93, .99)); drip = fb(P * (1, .16, 1), .55, 571, 2); bb = sm(drip + .55 * (1 - e) - .42, .18, .30) * sm(e, .80, .45) * sm(fb(P, 3.0, 583, 2), .38, .58); c = mix(c, c * (.62, .40, .32), sm(e, .62, .05) * .55); c = mix(c, (74, 20, 17), bb * .72); c = mix(c, (150, 60, 48), sm(drip, .60, .68) * hone * .35); nick = sm(vn(P * (0, 1, 1), .42, 573), .80, .92) * sm(e, .72, .95); c = mix(c, (70, 44, 32), nick * .6); return c, h * (1 - hone) + .05 * l - .25 * sm(e, .30, .60) * (1 - hone), .5 + 1.3 * sm(e, .4, .8)
    pt = BEAK[0] or paint_(paint, 8, .05)
    for i in range(n - 1):
        for k in range(4):
            K4 = [AT(*R_[i, k]), AT(*R_[i, k + 1]), AT(*R_[i + 1, k + 1]), AT(*R_[i + 1, k])]; M = [turn @ Nn[i, k], turn @ Nn[i, k + 1], turn @ Nn[i + 1, k + 1], turn @ Nn[i + 1, k]]
            def args(u, v, M=M, d0=deep[k], d1=deep[k + 1]): from types import SimpleNamespace as NS; a = u[..., None]; b = v[..., None]; return NS(N=un((M[0] * (1 - a) + M[1] * a) * (1 - b) + (M[3] * (1 - a) + M[2] * a) * b), s=v, v=d0 + (d1 - d0) * u, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u)
            B.face(bone, K4, AT(*ctr[i, 0]), pt, args, 8, grow=.04)
# faces in rings along his line, each ring from a point of the upper edge to one of the lower; thinning a fine mesh tore the thin front apart
SKULLR = ((930, 648, 924, 694), (860, 598, 852, 782), (785, 532, 768, 848), (712, 526, 716, 912), (632, 572, 692, 984), (560, 606, 644, 1005), (508, 612, 610, 992), (452, 630, 574, 990), (400, 690, 530, 1008), (372, 775, 500, 1034), (350, 856, 474, 1070), (290, 950, 446, 1130), (225, 1050, 420, 1216), (180, 1145, 335, 1284), (138, 1220, 250, 1332), (98, 1294, 236, 1372), (76, 1350, 232, 1398))
HOOKR = tuple(unpx(*a) + unpx(*b) for a, b in (((6.33, -25.2), (2.68, -23.3)), ((5.3, -27.2), (2.45, -25.4)), ((3.9, -28.65), (2.05, -26.8)), ((2.3, -29.45), (1.35, -27.65)), ((.6, -29.62), (.35, -28.12)), ((-.9, -29.22), (-.8, -28.22)), ((-2.1, -28.48), (-1.95, -27.93)), ((-3.02, -27.5), (-2.98, -27.46))))
ARMR = ((700, 1020, 650, 1000), (722, 1060, 606, 1045), (706, 1118, 598, 1092), (660, 1193, 545, 1135), (620, 1240, 505, 1158)); BEAMR = ((640, 1200, 548, 1140), (600, 1268, 478, 1174), (535, 1345, 442, 1250), (500, 1420, 438, 1332), (462, 1508, 414, 1416), (405, 1575, 376, 1472), (350, 1622, 325, 1515), (304, 1640, 280, 1538), (248, 1598, 238, 1522), (212, 1538, 222, 1504), (174, 1454, 180, 1457))
def rings_(f, pairs, sides, cx=lambda z: 0., plain=None, thin=.5, edge=0.):
    """rings pushed out to the sculpt f; plain: simple ovals of this half breadth instead; thin: from this half depth on they narrow to a needle; edge: the inner side pinched to a cutting edge"""
    Vs, F = [], []
    for a, b, c, d in pairs:
        T, U = np.array(px(a, b)), np.array(px(c, d)); M = (T + U) / 2; r = float(np.linalg.norm(T - U)) / 2; up = (T - U) / (2 * r + 1e-9); x0 = float(cx(M[1]))
        for k in range(sides):
            g = 2 * np.pi * k / sides; o = V(math.sin(g), *(up * math.cos(g))); m = V(x0, *M)
            if plain: Vs.append(m + V(plain * min(1, r / thin) * math.sin(g) * (1 - edge * max(0., -math.cos(g))), *(up * r * math.cos(g)))); continue
            ts = np.linspace(0, r + 1.2, 60); v = f(m + ts[:, None] * o); out = np.where(v > 0)[0]; h = ts[out[0]] if len(out) and out[0] > 0 else r if len(out) == 0 else .06; Vs.append(m + o * h)
    n = len(pairs)
    for i in range(n - 1):
        for k in range(sides): j = (k + 1) % sides; F.append([i * sides + k, i * sides + j, (i + 1) * sides + j, (i + 1) * sides + k])
    return np.array(Vs), F
def bonehead(B, sides, cheeks=True):
    """skull and jaw: his outline as rings, the sculpt photographed onto them, the nostril open right through with a wall of its own"""
    C = Clay([("bone", skullclay)])
    for piece in (0, 1, -1):
        Ve, F = rings_(skullsolid, SKULLR, sides) if not piece else rings_(skullsolid, HOOKR, 8, lambda z: HX * piece, .66, 1.0, .75)
        if not piece: e = Ve[-sides:]; c = e.mean(0) + V(0, *(np.array(px(150, 1424)) - px(150, 1374))); m = len(Ve) - sides; Ve = np.concatenate((Ve, c + (e - e.mean(0)) * .55, c + V(0, *(np.array(px(150, 1430)) - px(150, 1424))) + (e - e.mean(0)) * .04)); F = F + [[m + r * sides + k, m + r * sides + (k + 1) % sides, m + (r + 1) * sides + (k + 1) % sides, m + (r + 1) * sides + k] for r in (0, 1) for k in range(sides)]                                                      # the end between the hooks, closed
        by = [[q for q in F if (float(nostril(np.mean(Ve[q], 0)[None])[0]) < 2.4) == h] for h in (True, False)]
        for h, Q in zip((True, False), by): C.dress(B, "head", Ve, Q, HEAD_AT, TILT, HK, skulllook, 6.6, weld=True, out=.5, far=1.3, hole=(lambda P: nostril(P) < .02) if h else False)
    w = lambda y, z: float(-min(0, 0)) + next((t for t in np.linspace(3, .2, 57) if float(skullsolid(V(t, y, z)[None])[0]) < 0), .9); a = np.linspace(0, 2 * np.pi, 9); E = [(HOLE[0] + 1.0 * math.cos(t), HOLE[1] + 1.15 * math.sin(t)) for t in a]; inner = BEAK[0] or paint_(lambda q: (np.ones(q.u.shape + (3,)) * (30, 19, 15), 0 * q.u, 0 * q.u), 4, .1)
    for (y0, z0), (y1, z1) in zip(E, E[1:]): W0, W1 = w(y0 + (y0 - HOLE[0]) * .2, z0 + (z0 - HOLE[1]) * .2), w(y1 + (y1 - HOLE[0]) * .2, z1 + (z1 - HOLE[1]) * .2); K = [HEAD_AT(*v) for v in ((-W0, y0, z0), (-W1, y1, z1), (W1, y1, z1), (W0, y0, z0))]; B.face("head", K, sum(K) / 4 * 2 - HEAD_AT(0, *HOLE), inner, flatargs(None), 5)
    B.loft("head", [V(0, 30.6, -37.6), V(0, 29.2, -42), V(0, 27.2, -47), V(0, 25.6, -51.4), V(0, 25.2, -54.2)], [7.4, 9.8, 11.6, 12.2, 10.4], gullet(), [6.6, 8.6, 9.6, 9.6, 8.0], sides=12, F=(0, -1, 0), dome=(0, .55))      # the throat: one pad of flesh below the skull, shut in front; the arms of the jaw come out of it, and the joint lies inside
    for s in (1, -1) if cheeks else (): fan(B, s)
    D = Clay([("bone", jawclay)]); arm = lambda z: float(lin(z, (-13.2, 0), (-10.8, 1.2), (-8, 2.9), (-5, 3.9))); Va, Fa = rings_(jawclay, ARMR, 8, arm, 1.3); D.dress(B, "jaw", Va, Fa, JAW_AT, TILT @ JO, HK, skulllook, 6.6, weld=True, out=.5, far=1.6); D.dress(B, "jaw", Va * (-1, 1, 1), [q[::-1] for q in Fa], JAW_AT, TILT @ JO, HK, skulllook, 6.6, weld=True, out=.5, far=1.6); D.dress(B, "jaw", *rings_(jawclay, BEAMR, 8, plain=1.25, thin=.9), JAW_AT, TILT @ JO, HK, skulllook, 6.6, weld=True, out=.5, far=1.6)
def wetrope(tone=.5, barb=False):
    """the tongue: grey and violet on the back of it, raw where it rubs, rings of muscle that never lie quite even, slime"""
    def f(q):
        P = loc(q); l = fb(P * (1, .2, 1), .7, 421, 3) - .5; w = vn(P, 2.0, 425) - .5; r = .5 + .5 * np.cos((q.s + 1.1 * w) * 2 * np.pi / 1.5); big = fb(P, 3.2, 427, 2) - .5; c = ramp(LIVID, tone - .06 + .55 * l + .13 * r + .4 * big); c = mix(c, (104, 78, 92), sm(fb(P, 2.4, 429, 3), .46, .64) * .55); c = mix(c, (66, 20, 30), sm(r, .30, 0) * .40); c = mix(c, (74, 52, 84), sm(vein(P * (1, .4, 1), 2.2, 423), .035, .008) * .6); c = mix(c, (226, 196, 176), sm(vn(P, .42, 435), .82, .93) * .35)
        return c, .30 * r + .35 * l, 1.4 + 0 * l
    return soft(paint_(f, 6.5, .15))
KERATIN = hx("0b0807", "20140f", "40281a", "6e4a2c", "a07a4c", "d2b27e", "f0dfb8"); FLESH_ = hx("140405", "3a0c0d", "6a1a18", "96342c", "be6a56", "e0aa90")
SUTURES = (((236, 1200), (300, 1092), (372, 968), (440, 862), (520, 772), (588, 700)), ((470, 818), (512, 890), (540, 950), (566, 1004)), ((612, 590), (648, 690), (700, 770), (752, 830), (776, 880)), ((668, 1030), (640, 1110), (596, 1190), (540, 1262)))
NERVES = ((470, 1030, .15), (428, 1112, .20), (404, 1176, .12), (352, 1226, .17), (270, 1272, .13), (604, 1206, .19), (556, 1276, .12), (506, 1372, .17), (436, 1496, .13))
KNIFE = (((742, 700), (.5, 1), 3), ((640, 1150), (1, -.5), 3), ((505, 905), (1, .6), 2))
def along(line, y, z):
    """distance to a line drawn on the side of the head"""
    K = np.array([px(*p) for p in line]); q = np.stack((y, z), -1); d = np.full(y.shape, 1e9)
    for a, b in zip(K, K[1:]): e = b - a; u = np.clip(((q - a) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - u[..., None] * e, axis=-1))
    return d
def skulllook(nm, P, N, e, o):
    """his bare face (2027-01-01, 03:01: as good as the hydra or better). Every mark has a reason: black horn on the cutting end, worn through where it rubs; bone behind it, dark in each hollow, pale on each ridge; seams where the bones grew together, holes where the nerves of the beak came out;
    flesh that was left on where the knife could not reach: the joint, the temple, below; and old blood that has run DOWN from it"""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; e, o = np.asarray(e) + 0 * x, np.asarray(o) + 0 * x; down = N[..., 1]; big, mid = fb(P, 6.5, 501, 3) - .5, fb(P, 2.4, 503, 3) - .5; lon = fb(P * (1, 1, .20), .95, 505, 3) - .5; fine = vn(P, .34, 507) - .5; spread = np.abs(x)
    dj = np.hypot(y - px(660, 1010)[0], z - px(660, 1010)[1]); de = np.hypot(y - px(580, 768)[0], (z - px(580, 768)[1]) * .8); hol = np.exp(-(de / 1.9) ** 2) * sm(spread, 1.2, 2.4)                                # the joint of the jaw; the blind hollow where an eye would sit
    # bone
    c = ramp(SKULL, .70 + .40 * big + .34 * mid + .42 * lon + .30 * e - .62 * o - .26 * hol); h = .34 * mid + .26 * lon + .05 * fine; st = fb(P, 5, 509, 4) + .30 * o + .22 * hol - .22 * e; c = mix(c, c * (.76, .55, .42), sm(st, .46, .66) * .85); c = mix(c, (236, 226, 198), sm(e + .8 * mid, .30, .70) * .45)
    pit = sm(vn(P, .46, 511), .76, .92) * sm(fb(P, 3.6, 513, 2) + .12 * sm(z, -6, 2), .46, .62); c = mix(c, (46, 24, 16), pit * .78); h = h - .36 * pit
    web = np.abs(fb(warpP(P, 2.2, 1.0, 515), 2.0, 517, 2) - .5); rough = sm(web, .05, .0) * sm(fb(P, 4.5, 519, 2), .50, .64); c = mix(c, (104, 72, 48), rough * .34); h = h - .12 * rough                       # fine channels where vessels lay on the bone
    cr = vein(P * (1, 1, .55), 5.2, 521); on = sm(fb(P, 6, 523, 2), .46, .56); c = mix(c, (34, 16, 12), sm(cr, .013, .002) * on * .85); c = mix(c, (244, 234, 206), sm(np.abs(cr - .026), .012, 0) * on * .30); h = h - .40 * sm(cr, .014, .002) * on
    wob = 1.5 * (fb(P, .85, 575, 2) - .5) + 1.3 * (fb(P, 2.6, 577, 2) - .5)                                                                                     # seams between the bones, teeth in teeth
    for k, l in enumerate(SUTURES): d = np.abs(along(l, y + wob * .55, z + wob * .45)); w = sm(spread, .5, 1.1) * sm(fb(P, 3.2, 579 + k, 2), .36, .56); c = mix(c, (58, 32, 22), sm(d, .12, .03) * .70 * w); c = mix(c, c * (.80, .64, .52), sm(d, 1.1, .1) * .45 * w); h = h + (.14 * sm(np.abs(d - .28), .22, 0) - .30 * sm(d, .13, .03)) * w
    # horn: what is left of the sheath of the beak
    rag = 5.2 * (fb(P * (1, 1, .55), 2.3, 525, 4) - .5) + 1.6 * (y - 1.0) * .35; kz = -16.2 + rag; k = sm(z, kz + .22, kz - .22); thin_ = sm(z, kz - .2, kz - 4.0); gr = np.mod(z * .62 + .55 * np.sin(y * .7) + .9 * mid, 1); growth = sm(np.abs(gr - .5), .30, .5) * sm(fb(P, 2.2, 581, 2), .42, .6); hl = fb(P * (1.5, 1.5, .16), .55, 527, 3) - .5; tip = sm(z, -19, -28)
    hc = ramp(KERATIN, .60 + .75 * hl + .35 * mid - .30 * tip + .42 * e - .42 * o - .12 * growth); worn = sm(e * 1.1 + .9 * mid + .5 * hl, .36, .62) * (1 - .5 * tip); hc = mix(hc, (226, 204, 160), worn * .62); hc = mix(hc, (18, 10, 8), sm(vein(P * (1, 1, .22), 1.9, 529), .018, .003) * sm(fb(P, 3.5, 531, 2), .50, .64) * .60)
    c = c * (1 - k[..., None]) + hc * k[..., None]; h = h * (1 - k) + k * (.34 + .34 * hl + .14 * growth + .10 * mid); lip = sm(np.abs(z - kz), .30, .04); c = mix(c, (30, 16, 11), lip * .72 * (1 - k)); c = mix(c, (214, 186, 138), sm(np.abs(z - kz + .34), .20, .04) * k * .55)                         # its broken rim: light on the edge, shade below
    for a, b, l in KNIFE:                                                                                                                          # in bundles, as a hand does it
        cy, cz = px(*a); v = V(0, *b); v = v / np.linalg.norm(v); u_ = (y - cy) * v[1] + (z - cz) * v[2]; w_ = (y - cy) * v[2] - (z - cz) * v[1]; id_ = np.round(w_ / .62); off = np.sin(id_ * 12.9 + a[0]); d = np.abs(w_ - id_ * .62 - .16 * off - .03 * u_ * off); ok = (np.abs(id_) <= l / 2) * sm(np.abs(u_ - .8 * off), 1.25 + .5 * off, .5) * sm(spread, .7, 1.3); c = mix(c, (70, 36, 26), sm(d, .08, .02) * ok * .62); c = mix(c, (246, 236, 210), sm(np.abs(d - .15), .07, 0) * ok * .34); h = h - .18 * sm(d, .09, .02) * ok
    # holes of the nerves, each with a stain below it
    for a, b, r in NERVES: cy, cz = px(a, b); d = np.hypot(y - cy, (z - cz) * .72); w = sm(spread, .35, .8); c = mix(c, (20, 8, 7), sm(d, r, r * .55) * .95 * w); h = h + (.16 * sm(np.abs(d - r * 1.35), r * .5, 0) - .5 * sm(d, r, r * .4)) * w; c = mix(c, (92, 34, 24), sm(np.abs(z - cz + .12 * np.sin(y * 3 + a)), .20, .04) * sm(y - cy, .1, -.2) * sm(y - cy, -2.6, -.6) * .55 * w)
    # flesh that was left on: behind, round the joint, in the temple, below
    near = np.maximum.reduce([sm(z, -3.4, 3.2), .96 * np.exp(-(dj / 2.7) ** 2), .20 * hol, .50 * sm(-down, .25, .85) * sm(z, -22, -5), .50 * sm(o, .45, 1.0)]); m = near * .80 + .70 * (fb(P * (1, .9, .5), 2.1, 533, 4) - .5) + .16 * big - .10 * e; mm = sm(m, .455, .485); ang = np.arctan2(y - px(700, 960)[0], z - px(700, 960)[1]); q = np.stack((ang * 2.6 + .25 * mid, dj * .13, x * .5), -1)
    fib = fb(q, .36, 535, 3) - .5; fas = np.abs(vn(q, .62, 537) - .5) * 2; mc = ramp(FLESH_, .50 + 1.05 * fib + .30 * (fas - .5) + .35 * mid - .35 * o); mc = mix(mc, (226, 196, 172), sm(fb(P, 1.3, 539, 2), .58, .72) * .50); mc = mix(mc, (212, 176, 112), sm(fb(P, 1.9, 541, 2) + .25 * sm(z, 0, 4), .62, .74) * .55)          # strands that run to the joint; white skin of the muscle; fat
    c = c * (1 - mm[..., None]) + mc * mm[..., None]; h = h * (1 - .6 * mm) + mm * (.42 + .42 * fib + .30 * fas); film = sm(m, .36, .45) * (1 - mm); c = mix(c, (196, 140, 112), film * .42); c = mix(c, (30, 7, 7), sm(np.abs(m - .462), .022, .002) * .78)
    rn = nostril(P); c = mix(c, (34, 15, 12), sm(rn, 1.1, -.1) * .70 * sm(z, 0, -8))
    # blood: it runs down, dries dark, and lies thick under the flesh
    run = fb(P * (1.25, .13, 1.25), .75, 543, 2); src = sm(fb(P + (0, 1.6, 0), 3.4, 545, 3) + .62 * near + .10 * o, .62, .86); bl = sm(run + .30 * src - .30, .30, .40) * src * (1 - .75 * mm); scab = vn(P, .5, 547); c = mix(c, c * (.70, .32, .26), sm(src, .05, .8) * .50 * (1 - mm)); c = mix(c, np.stack((66 + 46 * scab, 14 + 12 * scab, 12 + 8 * scab), -1), bl * .86); h = h + .16 * bl * (.5 + scab)
    mouth = sm(-down, .30, .80) * sm(spread, 3.2, 1.0) * sm(z, 2, -2) * (1 - mm); c = mix(c, ramp(FLESH_, .30 + .7 * lon + .5 * mid), mouth * .55)
    return c, h, np.clip(.30 + .45 * k * (1 + hl) + .95 * mm + .55 * bl + .5 * mouth - .25 * st * (1 - k), .05, 1.5)
JC = HEAD_AT(*JP)                                                                                       # the joint of the jaw
def gullet():
    """raw throat: long muscle below a wet skin, tendons, a little fat; blood towards the hide"""
    def f(q):
        P = q.P; d = P - JC; r = np.hypot(d[..., 1], d[..., 2]); a = np.stack((P[..., 0] * 1.0, P[..., 1] * .55 + P[..., 2] * .16, 0 * r), -1); w = fb(P, 2.6, 591, 2) - .5; fib = fb(a + .5 * w[..., None], .42, 593, 3) - .5; b = np.abs(vn(a + .7 * w[..., None], 1.15, 595) - .5) * 2; c = ramp(FLESH_, .47 + .62 * fib + .20 * (b - .5) + .30 * w); c = mix(c, (176, 128, 118), .30 + .45 * sm(fb(P, 2.6, 597, 3), .40, .66)); c = mix(c, (206, 176, 130), sm(fb(P, 1.5, 599, 2), .62, .74) * .30); c = mix(c, (84, 24, 24), sm(fb(P * (1, .5, 1), 2.2, 611, 3), .52, .66) * .60); c = mix(c, (28, 6, 8), sm(b, .16, .02) * .60); c = mix(c, (92, 64, 96), sm(vein(P, 2.6, 601), .024, .006) * .55); return c, .34 * b + .22 * fib, .40 + 0 * r
    return soft(paint_(f, 5, .1))
def rope(k):
    """the small muscle in the corner of the mouth, in strands that run in circles round the joint. Three sheets, on the skull, half way and on the jaw; the pattern depends on the distance from the joint ALONE, so when they slide nothing is seen to slip: it only gets longer"""
    def f(q):
        d = q.P - JC; r = np.hypot(d[..., 1], d[..., 2]); th = np.degrees(np.arctan2(-d[..., 1], -d[..., 2])); R1 = lambda a, b: np.stack((r * a, 0 * r + b, 0 * r), -1); a = r * 1.05 + .30 * np.sin(r * 2.3 + 1); i = np.floor(a); t = a - i; own = np.mod(np.sin(i * 12.99 + 2.3) * 43758.5, 1); rd = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)); fib = fb(R1(2.3, 4), .5, 605, 3) - .5; c = ramp(FLESH_, .38 + .30 * (own - .5) + .18 * (rd - .5) + .70 * fib); c = mix(c, (190, 138, 122), .10 + .3 * sm(own, .5, .8)); c = mix(c, (52, 14, 16), sm(rd, .50, .05) * .45); c = mix(c, (70, 18, 18), sm(r, 6.9, 7.7) * .7)
        end = sm(th, -24, -44) if k == 0 else sm(th, 14, 30) if k == 2 else 0 * r; c = mix(c, (214, 186, 158), end * (.35 + .6 * fib)); return c, .30 * rd + .25 * fib, .45 + 0 * r
    return soft(paint_(f, 6.5, .1))
def fan(B, s):
    """one corner of the mouth, in rings round the joint"""
    RR = (2.4, 4.9, 7.3); X = lambda r: float(np.interp(r, RR, (5.1, 3.9, 2.5))); at = lambda r, t, o, k=1.: JC + V(s * (X(r) + o) * k, -r * math.sin(math.radians(t)), -r * math.cos(math.radians(t)))
    for k, (bone, T) in enumerate((("head", (-52, -20, 13)), ("cheek", (-23, 3, 28)), ("jaw", (-10, 12, 32)))):
        pt = rope(k); o = (0., -.10, -.20)[k]
        for i in range(2):
            a, b = (.72 if k == 0 and i == 0 else 1.), (.72 if k == 2 and i == 1 else 1.)
            for g in range(2): K = [at(RR[g], T[i], o, a), at(RR[g + 1], T[i], o, a), at(RR[g + 1], T[i + 1], o, b), at(RR[g], T[i + 1], o, b)]; N_ = V(s, 0, 0); B.face(bone, K, sum(K) / 4 - N_ * 2, pt, lambda u, v, N_=N_: NS_(N=np.broadcast_to(N_, u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 6.5, two=True, grow=.10)
from types import SimpleNamespace as NS_
def peel():
    """the rim of his hide, where they pulled the face off: turned inside out, yellow fat, white web, torn vessels, black along the cut"""
    from head import flayed
    def f(q):
        P = q.P; c, h, w = flayed(P * 1.25, q.th); v = q.v + .20 * (fb(P, 1.5, 561, 3) - .5); c = mix(c, c * (.86, .46, .38), sm(fb(P, 2.6, 563, 3) + .18 * (1 - v), .54, .68) * .80); c = mix(c, (52, 10, 10), sm(v, .30, .0) * .75); c = mix(c, (216, 168, 150), sm(v, .62, .80) * .6); c = mix(c, (44, 10, 11), sm(v, .84, .96) * .7); return c, h + .5 * sm(v, .6, .9), .8 * w, q.v > .80 + .34 * (fb(P, 1.3, 565, 3) - .5) + .14 * np.sin(q.th * 2.1)
    return soft(paint_(f, 6, .2))
def mirror(fn): fn(1, "l"); fn(-1, "r")
def cloth(B, bone, rows, paint, res=4., up=(1, 0, 0)):
    """a loose sheet of quads through rows of points; bone(i): which bone row i hangs on"""
    R = [[V(*p) for p in r] for r in rows]; n = len(R) - 1; m = len(R[0]) - 1
    for i in range(n):
        for j in range(m):
            K = [R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]]; C = sum(K) / 4 - V(*up)
            def args(u, v, i=i, j=j): from types import SimpleNamespace as NS; a, b = (j + u) / m, (i + v) / n; return NS(N=np.broadcast_to(un(V(*up)), u.shape + (3,)).copy(), s=b * 12, v=b, L=12., th=a * 6 - 3, W=6., l=np.stack((a * 12, -b * 12, 0 * a), -1), seed=1, end=False, u=a)
            B.face(bone(i) if callable(bone) else bone, K, C, paint, args, res, two=True)
def flap(tone=.5, torn=1):
    """the same hide with nothing behind it: pleats that hang, blood in it towards the rim"""
    def f(q):
        P = q.P; c, h, w = hide_at(P, q.N, 0., .1 + .25 * (1 - q.v)); m = vn(P, 6, 397) - .5; x = q.th * 1.05 + 1.6 * m; pl = .5 + .5 * np.cos(x * 2 * np.pi / 1.15); deep = sm(pl, .30, 0); c = c * (1 - ((1 - pl) * .16 + .16 * deep)[..., None] * np.array((.6, 1, .85))); c = mix(c, (228, 180, 164), .06 + .26 * q.v); c = mix(c, (112, 88, 128), sm(vein(P * (1, .6, 1), 4.2, 401), .018, .004) * .45); rim = sm(q.v, .70, .95); c = mix(c, (206, 128, 120), rim * .26); tear = q.v > .86 + .11 * np.sin(q.th * 1.25 + P[..., 2] * .11) + .05 * (vn(P, 2.2, 403) - .5); return c, .35 * h + 1.1 * pl, .3 + 0 * c[..., 0], tear & bool(torn)
    f = paint_(f, 4.6, .4); f.even = True; return f
TRUNK = ([(0, 33.6, 46), (0, 34.2, 40), (0, 35.2, 34), (0, 37.6, 26), (0, 39.6, 17), (0, 40.0, 7), (0, 38.9, -3), (0, 37.8, -12), (0, 36.9, -20), (0, 35.7, -26)], [9, 12, 14.4, 15.6, 16, 18, 20.4, 21, 17.4, 13], [12, 15, 17.4, 20.5, 23.4, 27.2, 30, 29.8, 25.4, 19.4])
def head_(B, heads, cheeks=True):
    bonehead(B, heads, cheeks)
    ridge_(B, "head", UPEDGE, SKULLT, HEAD_AT, TILT, .34, 3.5, .86); ridge_(B, "jaw", LOWEDGE, JAWT, JAW_AT, TILT @ JO, -.34, 2.5, .92)        # no teeth, no gum, no palate
    u = un(TAX); up = un(np.cross(V(1, 0, 0), u))                                                      # the tongue
    for i in range(NT): w0 = 2.5 - .24 * i; w1 = w0 - .2; B.loft(f"tongue{i+1}", [TON + u * .3 * i, TON + u * TL * .5, TON + u * (TL + (.4 * i if i < NT - 1 else 0))], [w0, (w0 + w1) / 2, w1], wetrope(.46 + .03 * i), sides=5, F=up, dome=(.3, .4 if i < NT - 1 else 0), solid=False)      # short enough to lie behind the blades; six lengths, one in the other, give it its reach
    e = TON + u * TL; last = f"tongue{NT}"; B.loft(last, [e - u * 1.0, e + u * .9, e + u * 4.2], [1.0, 1.4, .1], horn(6, .34, .95), [1.0, 1.25, .1], sides=4, F=up, turn=0, solid=False)
    for k in range(2):
        for a in ((1, .4), (-1, .4), (0, 1)): o = V(a[0], 0, 0) + up * a[1]; c = e + u * (.3 + 1.2 * k); B.loft(last, [c + o * .3, c + o * (1.6 - .35 * k) - u * 1.6], [.75, .1], horn(6, .5, .9), [.55, .1], sides=3, F=up, solid=False)
def tailend(B, far=0.):
    """where his tail was docked. The same in both forms, like the stumps of the wings: flesh burned shut, and over it a cap of cast iron (his word, 2027-01-01, 15:47). far: how much wider the burnt rim stands, so that it looks out from under the last ring of the hull"""
    a = TAIL[4]; d = un(TAIL[4] - TAIL[3]); burnt = soft(paint_(lambda q: (ramp(CHAR, .5 + 1.2 * (fb(q.P, 1.1, 333, 3) - .5)), fb(q.P, 1.1, 333, 3), .4 + 0 * q.u), 5)); F = (0, 1, 0)
    B.loft("tail4", [a - d * (1.5 + 2 * far), a + d * .9, a + d * 1.5], [4.6 + far, 4.9 + far * .6, 4.2], burnt, sides=8, F=F, dome=(0, .2))
    B.loft("tail4", [a + d * .35, a + d * .4, a + d * 1.7, a + d * 1.75, a + d * 4.1, a + d * 5.0, a + d * 5.05], [3.0, 6.3, 6.3, 5.4, 4.9, 3.4, .1], iron(.46), sides=8, F=F)          # a collar, the cap itself, its blunt end
    e = a + d * 5.0; B.loft("tail4", [e - d * .2, e + d * .7, e + d * .75], [2.0, 1.7, .1], bronze(.5), sides=6, F=F)          # and the bolt that holds it in the bone
    side = V(1, 0, 0); ring = [e + d * (1.5 + 1.7 * math.sin(t)) + side * 1.9 * math.cos(t) for t in np.linspace(-.7, math.pi + .7, 6)]; B.loft("tail4", ring, .9, iron(.5, 5), sides=4, F=np.cross(side, d), solid=False)          # the eye for the third chain (his word, 2027-01-01, 20:20: "chained from three stumps")
def iron_hand(B, n, s, blade=True):
    m = lambda p: V(p[0] * s, p[1], p[2]); L = lambda *p: [m(x) for x in p]; d = un(WRIST - ELBOW); w = WRIST
    B.loft("fore_" + n, [m(w - d * q) for q in (9.6, 9.5, 8.2, 7.8, 3.4, 2.4, 2.3)], [3.0, 9.0, 9.6, 8.6, 9.2, 8.2, 2.0], iron(.44), [3.2, 9.6, 10.2, 9.2, 9.8, 8.8, 2.0], sides=8, F=(0, 0, -1))           # the cuff: one heavy casting, shut at both ends
    for x in (-4.7, 4.7): k = 1 if x > 0 else -1; B.loft("fore_" + n, [m(w + V(x - .9 * k, 0, 0)), m(w + V(x + .8 * k, 0, 0)), m(w + V(x + 1.25 * k, 0, 0)), m(w + V(x + 1.3 * k, 0, 0))], [9.4, 9.4, 7.4, 1], iron(.46), [10.2, 10.2, 8.2, 1], sides=8, F=(0, 0, -1)); k > 0 or B.loft("fore_" + n, [m(w + V(x + 1.0 * k, 0, 0)), m(w + V(x + 2.2 * k, 0, 0)), m(w + V(x + 2.6 * k, 0, 0))], [4.0, 3.2, .1], bronze(.5), [4.0, 3.2, .1], sides=6, F=(0, 0, -1)); B.loft("fore_" + n, [m(w - d * 5.4 + V(x * .94, 0, 0)), m(w - d * .6 + V(x * .98, 0, 0))], [2.2, 2.2], iron(.46), [8.4, 9.0], sides=4, F=(0, 0, -1), turn=.5)     # two cheeks that hold the hinge, and the bolt through it
    B.loft("fist_" + n, [m(w + V(-3.9, 0, 0)), m(w + V(-3.8, 0, 0)), m(w + V(3.8, 0, 0)), m(w + V(3.9, 0, 0))], [1, 8.6, 8.6, 1], iron(.40), [1, 9.2, 9.2, 1], sides=8, F=(0, 0, -1))
    for x in (-2.55, 0, 2.55): B.loft("fist_" + n, [m(w + V(x, 5.2, -2.6)), m(w + V(x, 3.4, -5.6)), m(w + V(x, -1.2, -6.9)), m(w + V(x, -4.9, -4.4)), m(w + V(x, -5.9, -.4))], [2.3, 2.45, 2.45, 2.45, 2.2], iron(.56), [2.0, 2.8, 2.9, 2.7, 1.8], sides=4, F=(0, .2, -1), dome=(.2, .2))                 # three knuckles of iron: he walks on them
    B.loft("scythe_" + n, [m(w + V(x_, 0, 0)) for x_ in (5.7, 5.8, 9.0, 9.1)], [1, 9.4, 8.8, 1], iron(.50), [1, 9.4, 8.8, 1], sides=10, F=(0, 0, -1)); B.loft("scythe_" + n, [m(w + V(x_, 0, 0)) for x_ in (9.0, 10.3, 10.8)], [4.2, 3.4, .1], bronze(.5), [4.2, 3.4, .1], sides=6, F=(0, 0, -1))         # the blade has a hinge of its own OUTSIDE the fist, as the wing finger of a pterosaur (his word, 2027-01-01, 06:11): he walks on the knuckles and it stands folded up beside the arm
    Bl = L(w + V(7.4, .4, 1), w + V(7.8, -.4, 9), w + V(8.4, -.2, 18), w + V(8.9, 1.4, 27), w + V(9.2, 4.6, 35.5), w + V(9.2, 9.6, 43)); B.loft("scythe_" + n, Bl, [3.4, 3.2, 2.8, 2.4, 1.8, .15], edge(), [8.4, 10.4, 11.2, 10.0, 6.6, .3], sides=4, F=(0, .95, -.3), turn=0, smooth=9)                  # as he drew it: the back curved, the edge nearly straight, flat behind him
    B.loft("scythe_" + n, [m(w + V(7.4, .1, 2.6)), m(w + V(7.7, -.2, 7.4))], [4.8, 4.0], iron(.5), [10.2, 11.0], sides=6, F=(0, 1, 0), dome=(.1, .1))
    for x, z in ((-2.9, -4.2), (.2, -4.9), (3.2, -4.0)): B.loft("fore_" + n, [m(w - d * 8.4 + V(x, .6, z * .95)), m(w - d * 5.8 + V(x * 1.15, .4, z * 1.16))], [2.5, 2.1], sawn(), [2.5, 2.1], sides=5, F=(0, 0, -1))      # what is left of his own claws
def cap_(B, n, s):
    m = lambda p: V(p[0] * s, p[1], p[2]); u = un(STUB - STUB0); B.loft("stub_" + n, [m(STUB - u * 5.0), m(STUB - u * 5.2), m(STUB - u * 4.0)], [6.4, 9.0, 9.0], iron(.36, 5), [7, 10, 10], sides=8, F=(0, 0, -1)); B.loft("stub_" + n, [m(STUB - u * 4.4), m(STUB - u * .6), m(STUB + u * .6), m(STUB + u * .9)], [7.6, 7.2, 5.4, .4], iron(.52, 5), [8.6, 8.2, 6.2, .4], sides=8, F=(0, 0, -1)); e1 = un(np.cross(u, V(0, 0, 1))); e2 = np.cross(u, e1)
    for a in (.6, 2.7, 4.8): o = e1 * math.cos(a) + e2 * math.sin(a) * 1.12; c = STUB - u * 2.4 + o * 3.4; B.loft("stub_" + n, [m(c), m(c + o * 1.0)], [1.7, 1.3], bronze(.55), sides=5, dome=(0, .5), F=u * V(s, 1, 1), solid=False)
    ring = [STUB + u * (1.5 + 1.7 * math.sin(t)) + e2 * 1.9 * math.cos(t) for t in np.linspace(-.7, math.pi + .7, 6)]; B.loft("stub_" + n, [m(p) for p in ring], .9, iron(.5, 5), sides=4, F=e1 * V(s, 1, 1), solid=False)       # an eye for the chain he hangs from
def legs_(B, n, s):
    m = lambda p: V(p[0] * s, p[1], p[2]); L = lambda *p: [m(x) for x in p]
    lining(B, "shin_" + n, L((12.5, 19.2, 22.9), (12.4, 16.6, 27), (11.9, 13.8, 30.6), (11.0, 10.7, 34.4)), (4.8, 6.2, 5.0, 3.8), (5.4, 7.0, 5.6, 4.2), 8, (0, .7, -.7), 1.35, caps=(1, 1)); lining(B, "foot_" + n, L((11, 11.0, 34.5), (11.2, 7.0, 31.0), (11.5, 3.0, 27.3)), (3.8, 3.6, 4.4), (4.4, 3.9, 4.4), 7, (0, 0, -1), 1.35, caps=(1, 1), sink=0., res=4.8)
    for a, ln in ((-26, 6.4), (2, 7.8), (30, 6.0), (170, 3.8)): c = V(11.5, 2.7, 27.5); o = ry(-a) @ V(0, 0, -1.0); y = V(0, 1, 0); B.loft("toes_" + n, [m(c), m(c + o * ln * .55 + y * .5), m(c + o * ln - y * .7)], [3.2, 2.6, 2.0], leather(.44, 1.4, 1.), [3.0, 2.5, 1.9], sides=5, dome=(0, 0), F=(0, 1, 0)); B.loft("toes_" + n, [m(c + o * (ln - .8) - y * .4), m(c + o * (ln + 2.0) + y * .3), m(c + o * (ln + 4.4) - y * 2.5)], [1.7, 1.2, .15], horn(6, .16, .5), [2.2, 1.6, .2], sides=4, F=(0, 1, 0))
# ---------------------------------------------------------------- the whole animal as ONE sculpt (his word, 2027-01-01, 01:38: skin and muscles consistent). Every limb used to be a tube with a paint of its own
MUSCLES = (                                                                                            # left side; x, y, z, radius; then how softly it melts into what is there. CORE names those of the trunk
    (((6.6, 50.2, -8.6, 3.6), (11.4, 45.0, -15.4, 4.6), (16.8, 36.0, -9.4, 3.0)), 1.1),                 # 0 shoulder, front head
    (((6.8, 50.6, -3.6, 3.8), (11.8, 45.2, -9.4, 4.9), (17.2, 36.2, -6.0, 3.0)), 1.1),                  # 1 shoulder, hind head
    (((3.6, 50.0, 12, 2.6), (8.4, 45.0, 3, 3.5), (13.4, 38.4, -5.4, 3.2)), 1.3),                        # 2 the broad one from the back to the arm
    (((5.6, 41.0, 13, 2.2), (8.8, 39.0, 4, 3.0), (13.2, 36.4, -5.0, 2.6)), 1.2),                        # 3 its lower strand
    (((2.8, 25.0, -13, 3.9), (7.2, 28.0, -16.6, 4.7), (12.6, 34.0, -15, 3.8)), 1.3),                    # 4 breast
    (((3.0, 29.8, -21, 3.0), (7.6, 32.6, -20, 3.6), (12.0, 37.6, -17, 3.0)), 1.1),                      # 5 breast, upper strand
    (((12.0, 42.0, -9.4, 3.4), (18.6, 34.0, 1.2, 4.3), (21.8, 28.0, 4.6, 2.3)), .8),                    # 6 back of the arm
    (((14.4, 38.0, -7.6, 2.6), (20.0, 32.6, -1.2, 3.4), (22.4, 27.6, 3.4, 2.0)), .7),                   # 7 back of the arm, outer head
    (((12.4, 38.6, -17.0, 3.2), (16.8, 31.2, -9.2, 4.4), (20.2, 25.6, -2.8, 2.0)), .8),                 # 8 front of the arm
    (((21.5, 27.4, 3.0, 3.3), (20.9, 27.0, 3.4, 3.0)), .9),                                             # 9 elbow
    (((21.9, 27.4, 1.2, 2.5), (22.2, 22.8, -2.0, 3.9), (19.8, 16.4, -7.4, 2.4), (17.7, 11.4, -11.0, 2.3)), .7),      # 10 outer forearm
    (((20.4, 27.0, 2.6, 2.3), (19.8, 21.4, .2, 3.5), (18.2, 15.2, -5.6, 2.2), (17.0, 11.2, -9.6, 2.2)), .7),         # 11 inner forearm
    (((20.0, 25.6, -.6, 2.1), (19.0, 20.0, -5.0, 2.9), (17.6, 13.6, -10.2, 1.9), (16.8, 10.6, -12.2, 2.0)), .6),     # 12 thumb side of the forearm
    (((3.4, 42.0, -22, 2.8), (3.6, 37.6, -31, 2.5), (2.9, 35.2, -41, 1.9)), .9),                        # 13 nape
    (((5.2, 32.4, -20, 2.4), (4.8, 31.8, -31, 2.3), (3.6, 31.4, -40.5, 1.9)), .7),                      # 14 side of the throat
    (((6.6, 39.0, 29, 4.0), (5.2, 36.4, 39, 4.3), (2.4, 33.8, 52, 2.3)), 1.5),                          # 15 rump into tail
    (((6.0, 36.0, 34.5, 4.8), (9.2, 30.0, 31.4, 5.5), (11.8, 22.8, 27.2, 3.6), (12.4, 18.8, 24.4, 2.5)), 1.2),       # 16 thigh
    (((6.4, 35.4, 27, 3.2), (10.6, 27.0, 23.8, 3.8), (12.5, 19.8, 22.6, 2.1)), .8),                     # 17 front of the thigh
    (((5.4, 32.4, 40.0, 3.0), (9.2, 24.8, 34.6, 2.9), (11.9, 18.4, 27.8, 1.6)), .8),                    # 18 back of the thigh
    (((12.5, 18.6, 23.8, 2.7), (12.5, 18.2, 24.6, 2.7)), .9),                                           # 19 knee
    (((12.5, 18.2, 25.2, 2.5), (12.5, 15.8, 28.8, 3.1), (11.4, 12.4, 32.4, 1.8), (11.0, 10.4, 34.6, 1.8)), .8),      # 20 calf
    (((11.9, 15.6, 31.8, 1.0), (11.0, 11.0, 36.0, 1.2)), .5),                                           # 21 the cord to the heel
    (((11.0, 10.6, 34.3, 2.0), (11.2, 6.8, 30.8, 1.6), (11.5, 3.2, 27.5, 2.1)), .7),                    # 22 foot
    (((6.2, 48.5, -6.4, 4.8), (9.4, 53.0, -4.8, 3.9), (13.2, 58.4, -.4, 3.1)), 1.6),                     # 23 the stump of the wing
    (((2.9, 48.0, 20, 2.0), (3.3, 51.6, 4, 2.4), (3.6, 50.0, -10, 2.4), (3.0, 43.4, -24, 2.0)), 1.0),   # 24 the long ropes beside the spine
    *[(((7.6 + .5 * k, 31.5 + 1.6 * k, -7 + 5.2 * k, 1.2), (8.9, 36.5 + 1.0 * k, -9 + 5.2 * k, 1.5)), .7) for k in range(4)])        # 25 .. 28 the saw teeth over the ribs
CORE = {2, 3, 4, 5, 13, 14, 15, 24, 25, 26, 27, 28}                                                                         # those that belong to the trunk
class Flesh:
    """the sculpt, worked out once on a fine grid of the left half"""
    def __init__(s, kind="all", st=.5):
        from scipy.ndimage import gaussian_filter, map_coordinates; s.kind = kind; s.mc, s.st, s.lo = map_coordinates, st, np.array((-2., -1., -50.)); hi = np.array((30., 66., 82.)); X = [np.arange(a, b, st) for a, b in zip(s.lo, hi)]; P = np.stack(np.meshgrid(*X, indexing="ij"), -1).astype(np.float32); s.D = gaussian_filter(s.raw(P), .65).astype(np.float32)
    def raw(s, P):
        x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; T, W, D = TRUNK; Z = [p[2] for p in T][::-1]; c, w, h = (np.interp(z, Z, a[::-1]) for a in ([p[1] for p in T], W, D)); r = np.sqrt((x / (w / 2)) ** 2 + ((y - c) / (h / 2)) ** 2); d = np.maximum((r - 1) * np.minimum(w, h) / 2 * .9, np.maximum(z - 46, -27.5 - z) * .9)
        d = d if s.kind != "limbs" else np.full(x.shape, 40.); d = d - .80 * np.cos((z * .90 + y * .34) * 2 * np.pi / 5.2) * sm(x, 5, 9) * sm(z, 24, 14) * sm(z, -6, 2) * sm(y, 20, 27) * sm(y, 45, 38)                                             # ribs
        for i in range(4 if s.kind != "limbs" else 0): a, b = TAIL[i], TAIL[i + 1]; R_ = ((5.8, 4.2), (4.2, 3.1), (3.1, 2.4), (2.4, 2.1))[i]; d = join(d, cap(P, (*a, R_[0]), (*b, R_[1])), 1.6)
        for u in (2.6, -2.6) if s.kind != "limbs" else (): d = join(d, cap(P, *[(0, p[1] + u * k, p[2], r_) for p, r_, k in zip(NECK, (6.6, 5.6, 4.9, 4.4), (1.2, .9, .7, .5))]), 2.0)
        Q = np.stack((x, y, z), -1)
        for i, (k, soft) in enumerate(MUSCLES):
            if s.kind == "all" or (i in CORE) == (s.kind == "core"): d = join(d, cap(Q, *k), soft)
        if s.kind == "limbs": return d
        b = np.abs(np.mod(z + 1.5, 5.2) - 2.6); top = np.interp(z, Z, [p[1] + q / 2 for p, q in zip(T, D)][::-1]); d = join(d, np.sqrt(x ** 2 + (y - top + .6) ** 2 + np.where((z > -24) & (z < 42), b * .8, 9) ** 2) - 1.9, 1.4)                                                              # knuckles of the spine
        d = join(d, cap(P, (0, 21, -14, 2.2), (0, 23.5, -24, 2.4), (0, 27, -38, 1.6)), 2.2); return join(d, cap(P, (0, 18.5, -8, 1.8), (0, 18.6, 8, 1.8), (0, 22, 24, 1.4)), 2.0)               # keel under the throat and the belly: the loose skin grows out of it
    def __call__(s, P): q = (np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1) - s.lo) / s.st; return s.mc(s.D, q.reshape(-1, 3).T, order=1, mode="nearest").reshape(P.shape[:-1])
FLESH = {}
def flesh(kind="all"):
    if kind not in FLESH: FLESH[kind] = Flesh(kind)
    return FLESH[kind]
# ---- which way the folds run: along each limb a length, across it slow; and from limb to limb these melt into each other
def _grain():
    out = []; ch = lambda pts, r, s0: [(V(*a), V(*b), r, s0 + sum(np.linalg.norm(V(*pts[k + 1]) - V(*pts[k])) for k in range(i))) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    out += ch([(0, 34, 44), (0, 36, 20), (0, 36, -6), (0, 35, -25)], 15., 0); out += ch([tuple(p) for p in NECK], 7., 70); out += ch([tuple(p) for p in TAIL], 5., -40); out += ch([(9, 46, -9), (12.5, 41, -14), (21.5, 27, 3), (16.5, 9.5, -12.4)], 7., 40); out += ch([(7, 34, 34), (12.6, 18.6, 24), (11, 10.5, 34.3), (11.5, 3, 27.5)], 6., 12); return out + ch([(7.5, 50, -7), (14.5, 60, 1)], 4., 30)
GRAIN = []
def grain(P):
    GRAIN or GRAIN.extend(_grain()); Q = half(P); S_, W_, X_ = 0., 1e-6, 0.
    for a, b, r, s0 in GRAIN: e = b - a; L = np.linalg.norm(e); t = np.clip(((Q - a) @ e) / (L * L), 0, 1); d = np.linalg.norm(Q - a - t[..., None] * e, axis=-1); w = np.exp(-(d / r) ** 2 * 1.6) + 1e-7; S_ = S_ + w * (s0 + ((Q - a) @ e) / L); W_ = W_ + w; X_ = X_ + w[..., None] * (Q - a - (((Q - a) @ e) / (L * L))[..., None] * e)
    return np.stack((P[..., 0] * .17, S_ / W_, P[..., 1] * .13 + P[..., 2] * .05), -1), X_ / W_[..., None]
def dots(P, size):
    """distance to the nearest of many loose points in space, and a number of its own for that point"""
    Q = P / size + .31; I = np.floor(Q); best = np.full(P.shape[:-1], 9.); own = best * 0
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for g in (-1, 0, 1): J = I + (a, b, g); w = J @ np.array((12.9898, 78.233, 37.719)); k = np.stack([np.mod(np.sin(w + e) * 43758.5453, 1) for e in (0, 1.7, 3.9)], -1); d = np.linalg.norm(Q - J - .5 - (k - .5) * .55, axis=-1) * size; m = d < best; best = np.where(m, d, best); own = np.where(m, np.mod(k[..., 0] * 7.77 + k[..., 1], 1), own)
    return best, own
def hide_at(P, N, e, o):
    """THE hide, everywhere the same, from where it is and which way it looks; e: how much it stands out, o: how deep it lies.
    It is far too big for him and hangs by its own weight (his word, 2027-01-01, 01:55): on top and over whatever stands out it is drawn TIGHT, and muscle, strand by strand, and cords show through; below, and behind every joint, it hangs SLACK in heavy folds.
    And it was plucked: pits in rows, broken quills"""
    n1, n2, n3 = fb(P, 14, 301, 2) - .5, fb(P, 4.6, 303, 3) - .5, fb(P, 1.7, 304, 2) - .5; G0, X_ = grain(P); m1 = vn(P, 9, 341) - .5; G_ = G0 + (3.0 * m1 + 1.0 * (vn(P, 4, 343) - .5))[..., None] * (.25, 1, .5); up = N[..., 1]; e, o = np.asarray(e) + 0 * n1, np.asarray(o) + 0 * n1
    tight = sm(.62 * up + 1.0 * e - 1.1 * o + .8 * n1 + .5 * n2, -.14, .50); slack = 1 - tight
    F_ = np.stack((X_[..., 0], G0[..., 1] * .085, (X_[..., 1] - X_[..., 2]) * .7071), -1) + .9 * n2[..., None]; a1 = np.abs(vn(F_, 1.35, 351) - .5) * 2; strand = sm(a1, 0, .55); gap = sm(a1, .11, .0); a2 = np.abs(vn(F_ + 9, .62, 353) - .5) * 2; fine = sm(a2, 0, .5) - .5                                       # strands run along the limb
    k1, h1 = folds_(G_, 3.5, 305, .085); k2, h2 = folds_(G_ * (1.15, 1, 1.15) + 31, 1.9, 307, .13); on1 = slack * sm(fb(P, 7, 309, 2) + .34 * o, .30, .56); on2 = (.25 + .75 * slack) * sm(fb(P, 4.5, 311, 2) + .22 * o, .36, .62); net = sm(vein(warpP(P, 1.4, .8, 313), 1.7, 315), .050, .008) * sm(fb(P, 5, 316, 2), .34, .54) * slack
    t = .63 + .15 * n1 + .11 * n2 + .04 * n3 + .15 * e - .20 * o + .17 * (h1 - .6) * on1 + .10 * (h2 - .6) * on2 + .13 * (strand - .55) * tight + .07 * fine * tight + .07 * sm(-up, .1, .9); c = ramp(HIDE, t); c = mix(c, (232, 200, 146), sm(n1 + .6 * n2 + .2 * e, -.06, .26) * .34)                                     # yellow fat under thin skin
    dark = sm(up + 1.1 * n1 + .6 * n2 + .025 * (P[..., 1] - 38), -.05, .75); c = mix(c, ramp(BACK, t - .07), dark * .70); c = mix(c, ramp(BACK, t - .18), sm(fb(P, 2.6, 321, 3) + .10 * dark, .58, .72) * .26 * sm(up + n1, -.3, .5))
    meat = ramp(LIVID, .40 + .42 * (strand - .5) + .30 * fine + .25 * e); c = mix(c, meat, tight * (.13 + .13 * sm(fb(P, 6, 355, 2), .42, .62))); cord = sm(np.abs(vn(F_ * (1, .6, 1) + 23, 2.6, 357) - .5), .035, .008) * tight * sm(fb(P, 7, 359, 2), .46, .58); c = mix(c, (214, 190, 158), cord * .50)
    c = mix(c, (232, 186, 170), np.clip(sm(-up, .10, .9) * .40 + .18 * o, 0, .6) * (.5 + .5 * slack)); c = mix(c, (134, 62, 76), np.clip(o - .25, 0, 1) * .50); v1 = sm(vein(P, 6.0, 325), .014, .003) * sm(fb(P, 9, 327, 2) + .2 * e, .46, .58); c = mix(c, (92, 90, 122), v1 * (.22 + .24 * tight))
    dk = .42 * k1 * on1 + .17 * k2 * on2 + .09 * net + .22 * gap * tight; c = c * (1 - np.clip(dk, 0, .6)[..., None] * np.array((.62, .98, .84)))                    # the shade of thin skin is rose and violet, never brown
    there = sm(fb(P, 6, 361, 2), .40, .56); d, rnd = dots(P, 1.45); there = there * (rnd > .18); bump = sm(d, .46, .16) * there; pit = sm(d, .19, .08) * there; c = mix(c, (246, 214, 200), bump * .34); c = mix(c, (118, 66, 78), pit * .58); quill = 0 * d                                    # the pits of the feathers, round wherever they are cut
    skin_ = fb(P, .50, 367, 2) - .5; cell = np.abs(vn(warpP(P, .9, .5, 369), .62, 371) - .5) * 2; cell = np.minimum(cell, np.abs(vn(warpP(P + 31, .8, .5, 373), .50, 375) - .5) * 2.4); c = c * (1 + .17 * skin_ - .13 * sm(cell, .20, .02))[..., None]; c = mix(c, (176, 92, 92), sm(vn(P, .40, 377), .78, .92) * sm(fb(P, 4, 379, 2), .46, .62) * .35)                               # the fine grain of skin: without it a large sheet only shows large blur
    c = c * (1 + .55 * sm(-up, .25, 1.))[..., None]                                                 # what looks down gets next to no light in the game: painted paler, or the belly is a black hole
    dust = sm(P[..., 1], 12, 1) * sm(fb(P, 3.4, 329, 3), .34, .62); c = mix(c, (150, 104, 88), dust * .22); h = 1.25 * h1 * on1 + .46 * h2 * on2 - .10 * net + .16 * n2 + .22 * v1 + tight * (.46 * strand + .14 * fine) + .30 * cord + .34 * bump - .20 * pit + .20 * skin_ - .11 * sm(cell, .20, .02)
    a = V(1, 1, 1); s = np.maximum(near_(P, (STUB0 + STUB) / 2 + V(2.0, 3.4, 2.0), 10), near_(P, WRIST + V(.9, 5.6, 4.6), 10)); s = np.maximum(s, np.clip(1 - np.linalg.norm(P - TAIL[4] - V(0, 0, 1.0), axis=-1) / 10, 0, 1) * 1.05); r = s + .45 * (fb(P, 1.9, 331, 3) - .5); k = sm(r, .06, .50); c = mix(c, ramp(LIVID, .54 + .5 * n2 + .12 * (h2 - .5)), k * .62)
    z = ((P - NECK[-1]) @ TILT)[..., 2] / HK; rag = 9.0 * (fb(P, 2.6, 365, 3) - .5); rim = np.exp(-((z - 1.0 - rag) / 1.25) ** 2) * sm(z, 7, 3) * (np.linalg.norm(P - NECK[-1], axis=-1) < 17); c = mix(c, ramp(hx("1c0505", "4a0e10", "842420", "b64a3c", "d88a70"), .42 + .8 * n3 + .5 * n2), rim * .80); h = h + .5 * rim * (n3 + .3)                                                                                              # here they cut when they took his face
    kb = sm(r, .50, .64); mel = fb(P, 1.1, 333, 3) - .5; c = mix(c, ramp(CHAR, .5 + 1.3 * mel), kb * .9); h = h * (1 - .4 * kb) + kb * .9 * mel; w = .10 + .22 * tight * (.4 + .6 * strand) + .28 * k * (1 - kb) + .5 * kb * sm(mel, .05, .2) + .8 * rim; return mix(c, (120, 36, 26), sm(vein(P, 1.7, 335), .05, .012) * kb * .7), h, w
HIDEBONES = (("pelvis", (0, 34.6, 39.5), (0, 36, 24.5), 9.5), ("belly", (0, 37, 20.5), (0, 38, 9), 11), ("chest", (0, 38, 3), (0, 37, -25), 11.5), ("chest", (7, 48, -6), (12, 42, -14), 5.5),
    *[(f"tail{i+1}", tuple(TAIL[i] + (TAIL[i + 1] - TAIL[i]) * .1), tuple(TAIL[i + 1] - (TAIL[i + 1] - TAIL[i]) * .1), r_) for i, r_ in enumerate((5.4, 4.0, 3.0, 2.5))], ("stub_", tuple(STUB0 + (STUB - STUB0) * .38), tuple(STUB), 4.0), ("arm_", (14.6, 38.6, -11.5), tuple(ELBOW), 5.6), ("fore_", (21.4, 25.6, 1.4), tuple(WRIST), 4.2), ("thigh_", (8.6, 31, 32), (12.4, 19.4, 24.6), 6.4), ("shin_", (12.5, 17.4, 26), tuple(LEG[2]), 3.2), ("foot_", tuple(LEG[2]), tuple(LEG[3]), 2.2))
SKIN = []
def under(o, u):
    """how far from o along u the one hide lies"""
    if not SKIN: return None
    T = SKIN[0]; a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(u[None], e2); d = (e1 * h).sum(1); ok = np.abs(d) > 1e-9; f_ = 1 / np.where(ok, d, 1); s_ = o - a; x = f_ * (s_ * h).sum(1); q = np.cross(s_, e1); y = f_ * (q @ u); t = f_ * (e2 * q).sum(1); ok &= (x >= -.01) & (y >= -.01) & (x + y <= 1.01) & (t > .3); return float(t[ok].min()) if ok.any() else None
lining = lambda *a, **k: skinned(*a, **{"res": 3.0, "sink": .75, "dim": .14, **k})                                    # the limbs below the one hide, only seen where a joint opens
def sleeve(B, sides=13, res=4.8):
    """the neck: short rings of hide on the one sculpt, each running on under its neighbour"""
    f = flesh(); C = Clay([("hide", f)]); R_ = []
    def ring(p, deep): return [p + u * (ts[np.where(f(p + ts[:, None] * u) > 0)[0][0]] - deep) for k in range(sides) for u in [V(math.sin(2 * np.pi * k / sides), math.cos(2 * np.pi * k / sides), 0)] for ts in [np.linspace(2, 17, 220)]]
    for i in range(NN): e = un(NZ[i + 1] - NZ[i]); R_ += [ring(NZ[i], 0.), ring(NZ[i + 1] + e * (.9 if i < NN - 1 else 0), .22)]
    V_ = np.concatenate([np.array(x) for x in R_]); NV = C.N(V_, .5); real = B.face; B.face = lambda *a, **k: real(*a, **{**k, "grow": .14})
    hide_ = hide_at
    for i in range(NN): a = 2 * i * sides; C.dress(B, f"neck{i+1}", V_, [[a + k, a + (k + 1) % sides, a + sides + (k + 1) % sides, a + sides + k] for k in range(sides)], lambda x, y, z: V(x, y, z), np.eye(3), 1.0, lambda nm, P, N, e, o: hide_(P, N, e, np.minimum(o, .45)), res, weld="near", dim=.36, NV=NV)
    B.face = real
JOINT = {"hs_": (SHO, 9.5), "he_": (ELBOW, 6.5), "hh_": (LEG[0], 11.), "hk_": (LEG[1], 5.5), "ht": (TAIL[0], 11.)}
HALF = {("chest", "arm_"): ("hs_", 3.0), ("arm_", "fore_"): ("he_", 1.7), ("pelvis", "thigh_"): ("hh_", 2.8), ("belly", "thigh_"): ("hh_", 2.8), ("shin_", "thigh_"): ("hk_", 1.4), ("pelvis", "tail1"): ("ht", 1.8)}; HALF = {tuple(sorted(k)): v for k, v in HALF.items()}
def onehide(B, n=850, res=4.8):
    """the whole hide as ONE mesh over the one sculpt (his word, 2027-01-01, 03:13: he still saw where boxes begin and end). Every triangle lies flat on its own corners, so neighbours meet exactly; each hangs on the bone it is nearest to. The limbs in rings (skinned) lie below as a lining and are only seen where a joint opens"""
    import hashlib, tempfile, inspect, clay
    f = flesh(); C = Clay([("hide", f)]); key = hashlib.md5((repr(MUSCLES) + repr(TRUNK) + inspect.getsource(Flesh) + inspect.getsource(clay.thin) + inspect.getsource(onehide)[:1600]).encode()).hexdigest()[:12]; cache = Path(tempfile.gettempdir()) / f"ares_hide_{key}.npz"
    if cache.exists(): z = np.load(cache, allow_pickle=True); V_, F_ = z["V"], [list(t) for t in z["F"]]
    else: V_, F_ = C.mesh((-30, 1, -48), (30, 64, 76), .9, n, flat=.96, twin=True, even=.012, fit=f, off=.75); np.savez(cache, V=V_, F=np.array([t + [-1] * (4 - len(t)) for t in F_]))
    F_ = [[i for i in t if i >= 0] for t in F_]
    F_ = [t[1:] + t[:1] if len(t) == 3 and i >= len(F_) // 2 else t for i, t in enumerate(F_)]                # the mirrored triangles start at the mirrored corner, so that both halves can wear one paint
    for _ in range(3): d = f(V_)[:, None]; V_ = V_ - C.N(V_, .4) * np.clip(d, -.6, .6)
    V_[np.abs(V_[:, 0]) < .05, 0] = 0; NV = C.N(V_, .5); M = np.array([V_[t].mean(0) for t in F_]); H = half(M); D = []
    for nm, a, b, rr in HIDEBONES: a, b = V(*a), V(*b); e = b - a; t = np.clip(((H - a) @ e) / (e @ e), 0, 1); D.append(np.linalg.norm(H - a - t[:, None] * e, axis=1) - rr)
    D = np.array(D); who = np.argmin(D, 0); by = {}; edge_ = {}; names = []
    for i, t in enumerate(F_):
        nm = HIDEBONES[who[i]][0]; best = {}
        for k_, h_ in enumerate(HIDEBONES): best[h_[0]] = min(best.get(h_[0], 99), D[k_, i])
        o_ = sorted(best, key=best.get)[:2]; hf = HALF.get(tuple(sorted(o_)))
        if hf and best[o_[1]] - best[o_[0]] < hf[1] and np.linalg.norm(half(V_[t]) - JOINT[hf[0]][0], axis=1).max() < JOINT[hf[0]][1]: nm = hf[0]          # small pieces close to the joint only; a long one would swing out like a thorn
        nm = nm + ("l" if M[i, 0] > 0 else "r") if nm.endswith("_") else nm; names.append(nm)
        for a, b in zip(t, t[1:] + t[:1]): edge_.setdefault((min(a, b), max(a, b)), set()).add(nm)
    keep = []; V2, N2 = [list(v) for v in V_], [list(v) for v in NV]; cutz = NZ[0][2] - .5                      # cut straight across, where the sleeve of the neck comes out
    for t, nm in zip(F_, names):
        if all(V2[i][2] >= cutz for i in t): keep.append((t, nm)); continue
        if all(V2[i][2] < cutz for i in t): continue
        o = []
        for a, b in zip(t, t[1:] + t[:1]):
            za, zb = V2[a][2], V2[b][2]
            if za >= cutz: o.append(a)
            if (za >= cutz) != (zb >= cutz): w_ = (cutz - za) / (zb - za); V2.append(list(np.array(V2[a]) * (1 - w_) + np.array(V2[b]) * w_)); N2.append(list(nrm_(np.array(N2[a]) * (1 - w_) + np.array(N2[b]) * w_))); o.append(len(V2) - 1)
        keep += [(o, nm)] if len(o) <= 4 else [(o[:4], nm), ([o[0]] + o[3:], nm)]
    V_, NV = np.array(V2), np.array(N2); F_, names = [t for t, _ in keep], [n_ for _, n_ in keep]; edge_ = {}
    for t, nm in keep:
        for a, b in zip(t, t[1:] + t[:1]): edge_.setdefault((min(a, b), max(a, b)), set()).add(nm)
    for i, t in enumerate(F_): rim = any(len(edge_[(min(a, b), max(a, b))]) > 1 for a, b in zip(t, t[1:] + t[:1])); by.setdefault((names[i], rim), []).append(t)
    SKIN[:] = [np.array([[V_[t[0]], V_[t[i]], V_[t[i + 1]]] for t in F_ for i in range(1, len(t) - 1)])]; first = len(B.quads); real = B.face; lo_ = lambda nm, P, N, e, o: look_(P, N, e, np.minimum(o, .45)); look_ = hide_at
    for (nm, rim), T in by.items():
        if nm.startswith("foot"): continue
        B.face = lambda *a, rim=rim, **k: real(*a, **{**k, "grow": (.24 if rim else .11) + 1.2 * (k["grow"] - .16)}); C.dress(B, nm, V_, T, lambda x, y, z: V(x, y, z), np.eye(3), 1.0, lo_, res, weld="near", dim=.36, NV=NV)
    B.face = real; B.hide = B.quads[first:]; return len(F_)
def skinned(B, bone, pts, W, D, sides, F=(0, 0, -1), far=1.5, res=4.8, caps=(0, 0), own="limbs", look=None, dim=.36, sink=0.):
    """rings round a limb, pushed out to the sculpt: where two limbs meet, both lie on the same surface. bone: a name, or one for each gap. caps: close an end. own: the sculpt for what lies buried in another part until it moves; None: it never moves, leave those faces out"""
    look = look or hide_at; near_to = 2.4 if own == "core" else 1.2                                # how far a part may follow the common surface past its own flesh; further and its corners lie on the neighbour like flaps
    f, f2 = flesh(), flesh(own or "limbs"); C, C2 = Clay([("hide", f)]), Clay([("hide", f2)]); lost = []; P = np.array(pts, float); n = len(P); T = nrm_(np.gradient(P, axis=0)); F = V(*F); R_ = []
    for i in range(n):
        g = nrm_(F - T[i] * (T[i] @ F)); S_ = np.cross(T[i], g); ring = []
        for k in range(sides):
            a = 2 * np.pi * (k + .5) / sides; d = S_ * math.sin(a) * W[i] / 2 + g * math.cos(a) * D[i] / 2; r = np.linalg.norm(d); u = d / r; ts = np.linspace(.15 * r, far * r, 70); hit = lambda g_: next((ts[q] for q in np.where(g_(P[i] + ts[:, None] * u) > 0)[0][:1] if q > 0), None); h = hit(f); h2 = hit(f2) if own else None; tuck = h is not None and h2 is not None and h > h2 + near_to; h = h2 + near_to if tuck else h; lost.append(h is None or tuck); h = h if h is not None else (.84 if own == "limbs" else 1.) * (hit(f2) or .92 * r); h = h if h is not None else .92 * r
            if sink: t_ = under(P[i], u); h = max(.3, min(h - sink, (t_ if t_ is not None else 99) - 1.1))                   # a lining: always below the one hide
            ring.append(P[i] + u * h)
        R_.append(np.array(ring))
    if caps[0]: R_ = [P[0] + (R_[0] - P[0]) * .5 - T[0] * .4 * W[0] * .5] + R_
    if caps[1]: R_ = R_ + [P[-1] + (R_[-1] - P[-1]) * .5 + T[-1] * .4 * W[-1] * .5]
    lost = [lost[:sides]] * bool(caps[0]) + [lost[q * sides:(q + 1) * sides] for q in range(n)] + [lost[-sides:]] * bool(caps[1]); lost = [b for r in lost for b in r]
    V_ = np.concatenate(R_); m = len(R_) - 1; I = np.eye(3); real = B.face
    def wide(bn, K, *a, **k): m0, m1 = (K[0] + K[1]) / 2, (K[3] + K[2]) / 2; n_ = nrm_(np.cross(m1 - m0, K[1] - K[0] + K[2] - K[3])); tw = max(abs(float((p - (m0 + m1) / 2) @ n_)) for p in K); real(bn, K, *a, **{**k, "grow": .18 + min(.35, .7 * tw)})      # a twisted face reaches further over its neighbours
    B.face = wide                 # bent faces overlap a little more, or light shows through the seams
    nA, nB = C.N(V_, .5), C2.N(V_, .5); NV = {v: nB[v] if lost[v] else nA[v] for v in range(len(V_))}
    for i in range(m):
        b = bone if isinstance(bone, str) else bone[min(max(i - caps[0], 0), len(bone) - 1)]; F_ = [[i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k] for k in range(sides)]
        whole = [q for q in F_ if not any(lost[v] for v in q)]; part = [q for q in F_ if any(lost[v] for v in q) and own]; at_ = lambda x, y, z: V(x, y, z)
        C.dress(B, b, V_, whole, at_, I, 1.0, lambda nm, P, N, e, o: look(P, N, e, np.minimum(o, .45)), res, out=.5, far=1.8, weld="near", dim=dim, NV=NV)
        C2.dress(B, b, V_, part, at_, I, 1.0, lambda nm, P, N, e, o: look(P, N, e, np.minimum(o, .45)) if own == "core" else look(P, N, np.minimum(e, .25), np.clip(o, .08, .22)), res, out=.5, far=1.8, weld="near", dim=dim, NV=NV, over=(C, lambda nm, P, N, e, o: look(P, N, e, np.minimum(o, .45)), lambda P: sm(f(P), -5.5, -3.0)))      # the piece that dives into the body: near the common surface it has the common skin, deeper down its own
    B.face = real
def trunkform(v, th): a = abs(th); return 1 + .07 * math.exp(-(a / .4) ** 2) * (v > .3) - .07 * math.exp(-((a - .95) / .4) ** 2) + .05 * math.exp(-((a - math.pi) / .35) ** 2)
def onback(z): T, _, D = TRUNK; Z = [p[2] for p in T][::-1]; return float(np.interp(z, Z, [p[1] + d * .525 for p, d in zip(T, D)][::-1]))
def build(heads=14):
    S = skeleton(); B = Body(lo=(-52, -6, -96), hi=(52, 76, 84), step=.8); T, W, D = TRUNK; zs = [45, 40, 34, 27.5, 21, 14, 7, 0, -6.5, -13, -19, -24]; Z = [p[2] for p in T][::-1]; at = lambda a: [float(np.interp(z, Z, a[::-1])) for z in zs]
    onehide(B)
    import chains, grab; chains.links(S, B); grab.doll(S, B)
    lining(B, ["pelvis"] * 4 + ["belly"] * 2 + ["chest"] * 6, list(zip([0] * 12, at([p[1] for p in T]), zs)), at(W), at(D), 14, (0, -1, 0), 1.32, caps=(0, 1), own="core")
    sp0 = len(B.quads)
    for z, h, b, n in ((-17, .9, 2.6, "chest"), (-9, 1.3, 3.0, "chest"), (0, 1.5, 3.2, "chest"), (9, 1.3, 3.0, "belly"), (18, .9, 2.6, "belly")):    # spines, sawn flat
        y = onback(z); sl = (onback(z - 2) - onback(z + 2)) / 4; up = un(V(0, 1, sl + .15)); a = V(0, y - 3, z); e = a + up * (h + 2.9); B.loft(n, [a, a + up * 3, e], [b * 1.6, b, b * .8], sawn(), [b * 2.6, b * 1.8, b * 1.5], sides=6); r = V(b * .36, 0, 0); g = un(np.cross(up, V(1, 0, 0))) * b * .72; B.face(n, [e - r - g, e + r - g, e + r + g, e - r + g], e - up, sawn_top(), flatargs(e), 6, grow=.3)
    import rip; rip.rip(S, B, range(sp0, len(B.quads)))
    mid = lambda a, b, t: tuple(V(*a) * (1 - t) + V(*b) * t); N_ = NECK
    sleeve(B)
    a = NECK[-1]; ax = TILT @ V(0, 0, -1); head_(B, heads); e1, e2 = un(np.cross(ax, V(0, 1, 0))), None; e2 = np.cross(e1, ax); pr = peel(); NR = 11
    ringp = lambda k, d, r, w: a + ax * (d + w * math.sin(k * 2.4)) + e1 * math.sin(2 * math.pi * k / NR) * r * .94 + e2 * math.cos(2 * math.pi * k / NR) * r * 1.05
    for k in range(NR):                                                                                # his hide ends here: pulled off like a glove and left turned over
        from types import SimpleNamespace as NS; K = [ringp(k, 1.5, 5.3, 0), ringp(k + 1, 1.5, 5.3, 0), ringp(k + 1, -1.1, 7.3, .5), ringp(k, -1.1, 7.3, .5)]; n0, n1 = (un(ringp(j, 0, 1, 0) - a + ax * .5) for j in (k, k + 1)); B.face(f"neck{NN}", K, a - ax * 2, pr, lambda u, v, n0=n0, n1=n1, k=k: NS(N=un(n0 * (1 - u[..., None]) + n1 * u[..., None]), s=v, v=v, L=1., th=(k + u) % NR, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 6, two=True)
    for i, r in enumerate(((15.5, 11, 8.6), (8.4, 7.4, 6.3), (6.2, 5.5, 4.9), (4.8, 4.5, 4.2))): lining(B, f"tail{i+1}", [mid(TAIL[i], TAIL[i + 1], -.12 if i else -.4), mid(TAIL[i], TAIL[i + 1], .5), mid(TAIL[i], TAIL[i + 1], 1.06 if i < 3 else 1.0)], r, r, 9 if i < 2 else 7, (0, -1, 0), 1.6 if i == 0 else 1.3, own="core", caps=(0, i == 3))
    tailend(B)
    lo = leather()
    def side(s, n):
        m = lambda p: V(p[0] * s, p[1], p[2]); L = lambda *p: [m(x) for x in p]
        lining(B, "arm_" + n, L((12.8, 41.0, -14.2), (15.4, 36.4, -9.6), (18.2, 32.0, -4.0), (20.6, 28.4, .8), (21.9, 26.6, 3.4)), (10.6, 11.4, 10.4, 8.0, 5.4), (13.6, 14.4, 13, 9.6, 6.4), 10, (0, 0, -1), 1.35, caps=(1, 1))
        lining(B, "fore_" + n, L((21.7, 28.4, 3.2), (21.0, 24.4, .2), (19.8, 19.6, -3.8), (18.2, 14.6, -8.0), (17.0, 10.4, -11.6)), (5.8, 8.8, 9.0, 6.6, 5.8), (6.2, 9.8, 9.6, 7.0, 6.2), 10, (0, 0, -1), 1.35, caps=(1, 0))
        d = un(WRIST - ELBOW); w = WRIST; B.loft("fore_" + n, [m(w - d * 15.0), m(w - d * 13.4), m(w - d * 12.4)], [7.0, 8.4, 7.4], lo, [7.8, 9.4, 8.2], sides=9, F=(0, 0, -1), dome=(0, .3))          # one roll of hide, pushed up by the iron
        iron_hand(B, n, s); u = un(STUB - STUB0); lining(B, "stub_" + n, [m(STUB0 - u * 1.5), m(STUB0 + u * 2), m(STUB0 + u * 5), m(STUB0 + u * 8), m(STUB - u * 2.0)], (12, 9.4, 8, 7, 6.6), (14, 11, 8.6, 7.4, 7), 10, (0, 0, -1), 3.0); cap_(B, n, s)
        lining(B, "thigh_" + n, L((6.6, 35.6, 34.6), (8.4, 31.2, 32.4), (10.4, 26.0, 29.2), (11.9, 21.0, 25.8), (12.7, 17.9, 23.6)), (11, 12.2, 10.6, 7.4, 5.0), (15, 16.6, 14, 9.6, 5.8), 10, (0, 0, -1), 1.35, caps=(1, 1)); legs_(B, n, s)
        for bn, j, r_ in (("scap_" + n, SHO + V(.6, -1.2, 1.5), 6.4), ("hh_" + n, LEG[0] + V(1.2, -1, -1), 6.0)):                                # balls in the two great sockets: whichever way the limb swings there is flesh behind the opening
            r_ = min([r_] + [t_ - .9 for a_ in np.linspace(0, 2 * np.pi, 16, endpoint=False) for b_ in (-.9, -.45, 0, .45, .9) for t_ in [under(j, V(math.sin(a_) * math.cos(b_), math.sin(b_), math.cos(a_) * math.cos(b_)))] if t_])      # never as far as the hide
            B.loft(bn, [m(j + V(0, y_, 0) * r_) for y_ in (-.82, -.42, .1, .58, .88)], [2 * r_ * math.sqrt(1 - y_ * y_) for y_ in (-.82, -.42, .1, .58, .88)], ballhide(), sides=9, F=(0, 0, -1), dome=(0, 0))
        cloth(B, "arm_" + n, [[m(p) for p in r] for r in (((12.5, 37.4, -11.5), (17, 32.6, -4.4), (20.6, 27.8, 1.2)), ((12.8, 30.4, -8.6), (17.2, 26.4, -1.0), (21.2, 23.8, 3.6)))], flap(.48), up=(s, 0, 0))         # hide that was made for a wing, hanging from the arm
    mirror(side)
    W_ = ([(.1, 27.5, -19), (-.1, 28, -27), (0, 28.5, -34), (.1, 29, -40.5)], [(.9, 20.4, -19), (-1.1, 20.2, -27), (.8, 22.6, -34.4), (-.3, 26, -41.0)]); [cloth(B, f"wattle{i+1}", [r_[i:i + 2] for r_ in W_], flap(.52)) for i in range(3)]; cloth(B, "apron", [[(0, 26.5, -12), (0, 27, -2), (0, 28.6, 9), (0, 30, 20)], [(1.0, 18.6, -11), (-1.1, 18.4, -1), (.9, 21, 10), (-.4, 25.4, 20)]], flap(.52))
    for bone, p, d, L_ in (("neck1", (3.4, 42.6, -27), (.5, .25, 1), 7), ("neck3", (-2.4, 40.4, -31), (-.4, .3, 1), 6), ("chest", (-7.2, 50.6, -12), (-.5, .2, 1), 8), ("chest", (5.0, 53.4, -4), (.2, .35, 1), 7), ("belly", (-4.0, 52.0, 12), (-.3, .15, 1), 8), ("pelvis", (4.6, 46.0, 28), (.3, .1, 1), 9), ("pelvis", (-3.6, 42.6, 36), (-.25, .1, 1), 8), ("tail2", (2.0, 35.6, 53), (.3, .2, 1), 7), ("arm_l", (19.6, 33.6, -2), (.5, -.1, 1), 7), ("arm_r", (-17.4, 37.0, -6), (-.5, .1, 1), 8)):    # the few feathers they missed
        p, d = onto(flesh(), p, .9), un(V(*d)); d = un(d * (.5, 0, 1) + V(0, -.10, 0)); w = un(np.cross(d, V(np.sign(p[0]) * 1.0, .55, 0))) * 1.5; e = p + d * L_; B.face(bone, [p - w * .5, p + w * .5, e + w, e - w], p - V(0, 3, 0), feather(ragged=.5), flatargs(p), 5, two=True, grow=.02)
    return S, B.twins(middle=B.hide)
FEATHER = hx("050507", "0c0d13", "171a26", "272c40", "46506e", "8692ae")
def feather(ragged=0., gloss=1., res=5):
    """one feather, u across, v along: a pale shaft, barbs that slant off it, black with oil in it: blue, green, violet by the way it lies"""
    def f(q):
        P = q.P; x = (q.u - .5) * 2; a = np.abs(x); barb = np.mod(q.v * 7 - a * 1.6 + .5 * (fb(P, 2, 701, 2) - .5), 1); b = .5 + .5 * np.cos(barb * 2 * np.pi); n = fb(P, 5, 703, 2) - .5; c = ramp(FEATHER, .26 + .16 * (b - .5) + .20 * n + .10 * (1 - a)); hue = .5 + .5 * np.sin(q.v * 5 + 3 * n + x); oil = mix(mix(c * 0 + np.array((26, 60, 92.)), (24, 84, 74), hue), (72, 42, 104), sm(hue, .2, 0)); c = mix(c, oil, gloss * .20 * sm(b * (1 - .5 * a), .35, .95)); sh = sm(a, .10, .04); c = mix(c, (70, 66, 68), sh * .55)
        wide = 1 - np.clip((q.v - .72) / .28, 0, 1) ** 2.2 * .96; split = ragged * (vn(np.stack((np.floor(q.v * 9 - a * 1.6), np.sign(x) * 7, 0 * x), -1), 1.0, 705) - .32); return c, .30 * b + .3 * sh, .45 + 0 * a, (a > wide) | (a > 1 - split)
    return paint_(f, res, .1, .2)
def flatargs(e):
    from types import SimpleNamespace as NS
    return lambda u, v: NS(N=np.broadcast_to(V(0, 1., 0), u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u)
def sawn_top():
    def f(q): r = np.hypot((q.u - .5) * 2, (q.v - .5) * 2); n = fb(q.P, .8, 407, 3) - .5; c = ramp(SKULL, .84 + .5 * n - .1 * np.sin(r * 16)); c = mix(c, (60, 26, 20), sm(r + .5 * n, .48, .34) * .85); return c, .2 * n - .3 * sm(r, .45, .3), .3 + 0 * r, r > .98
    return paint_(f, 7, .2)
def shot(B, P, path, yaw=142, pitch=8, sc=5.4, W=900, H=640, at=(0, 28, -4)):
    from PIL import Image
    fl = lambda x, z: np.array((122, 112, 100.)) * (.9 + .16 * vn(np.stack((x, 0 * x, z), -1), 7, 5))[..., None]
    Image.fromarray(scene(B.quads, P.bones(), yaw, pitch, sc, W, H, at, fl, 2, (150, 156, 162))).save(path)
if __name__ == "__main__":
    S, B = build(); B.prune(); B.paint(); P = Pose(S); print(len(B.quads), "faces", len(S.names()), "bones")
    for k, y, p in (("q", 142, 8), ("side", 90, 4), ("front", 180, 4), ("back", 35, 14)): shot(B, P, f"/tmp/ares_{k}.png", y, p)
    shot(B, P, "/tmp/ares_head.png", 128, 2, 14, 900, 760, (0, 30, -58))
