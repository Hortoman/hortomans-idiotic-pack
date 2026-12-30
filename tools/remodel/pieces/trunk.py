"""Bodies without stairs, for any animal of kit.py: rings joined by flat plates, a core inside, and a thigh that grows out of the flank. No measure of any animal here.
    board(m, par, p0, p1, q0, q1, fn, res, inside)     one plate through two edges, cut to its four corners, or to an outline `more`
    loft(m, par, rings, pairs, fn, res)                a tube of plates; points of the left side only, the right one is its mirror
    ring8(z, w, lo, hi)                                a round section in four points: 8 plates a length, 7 when the core gives the belly; lid closes an end
    core(...)  quiet(box, 'up', ...)                   the solid inside; faces that nobody sees get one colour and cost one texel
    haunch(m, par, k, top, mid, low, ...)              shoulder or thigh: 4 plates over a core, level with the flank at the top
    lock(...)                                          a lock of mane, two plates that lean on each other
Rules that cost time: plates hang on a real bone, never on another plate · neighbouring rings keep one slope at the corners (`ring8` does) or the plates twist and gape · a length must reach into the next bone, further where the joint turns more
All plates are painted on their outer face only; the game shows that face from behind too (`entity_alphatest`). Look at them with both sides drawn.
check: python trunk.py   the Diprotodon drawn with these pieces, texel by texel against its own"""
import math
from flesh import *
from live_eye import angles, unit
# ---- one plate ------------------------------------------------------------------------------------------------------------------------------
class One(Paint):
    """only the outer face of a plate is painted; the rest are holes, so they cost nothing. wet: ramp of the inner face, for a lip"""
    def __init__(s, p, y1=0, wet=None): super().__init__(p.f, p.res); s.y1, s.wet = y1, wet
    def __call__(s, x, y, z):
        if flat_ax(x, y, z) != 1 or x.size == 1 or (y.flat[0] < s.y1 - .1 and s.wet is None): return np.full(x.shape + (3,), np.nan)
        c = s.f(x, y, z); return c if y.flat[0] > s.y1 - .1 else np.where(np.isnan(c), c, shade(s.wet, .1 + .5 * soft(np.stack([x, y, z], -1), 1.6, 4)))
def board(m, par, p0, p1, q0, q1, fn, res, inside, th=.6, lap=.09, more=(), wet=None):
    """a plate through two edges, p and q, painted by its place on the animal and cut to the four corners, or to the outline `more`. inside: any point behind it"""
    C = [A(*v) for v in (p0, p1, q1, q0)]; o = sum(C) / 4; zz = unit(C[2] + C[3] - C[0] - C[1]); u = (C[1] - C[0]) + (C[2] - C[3]); u = unit(u - zz * (u @ zz)); n = np.cross(zz, u)
    if n @ (o - A(*inside)) < 0: u, n = -u, -n
    R = np.stack([u, n, zz], 1); L = np.array([((A(*c) - o) @ R)[[0, 2]] for c in (more if len(more) else C)]); lo, hi = L.min(0) - lap, L.max(0) + lap; E = np.roll(L, -1, 0) - L; ln = np.hypot(*E.T); ok = ln > .05; W = np.sign(sum(L[i][0] * np.roll(L, -1, 0)[i][1] - L[i][1] * np.roll(L, -1, 0)[i][0] for i in range(len(L))))
    def paint(P, N):
        c = fn(P, N); q = (P - o) @ R; out = np.zeros(P.shape[:-1], bool)
        for i in range(len(L)):
            if ok[i]: out |= W * (E[i][0] * (q[..., 2] - L[i][1]) - E[i][1] * (q[..., 0] - L[i][0])) / ln[i] < -lap - .28 / res
        return put(c, out, NOT)
    m.n_ = getattr(m, "n_", 0) + 1; m.bone(f"~p{m.n_}", par, tuple(o), [bar(o[0] + lo[0], o[0] + hi[0], o[1] - th, o[1], o[2] + lo[1], o[2] + hi[1], One(skin(paint, res, R, o), o[1], wet))], angles(R))
# ---- a length of body -----------------------------------------------------------------------------------------------------------------------
def loft(m, par, rings, pairs, fn, res, thick={}, mid=None, wet=None):
    """rings of points from one end to the other; pairs: which neighbours a plate joins. Those off the middle line are made twice, left and right"""
    X = A(-1, 1, 1)
    for a, b in zip(rings[:-1], rings[1:]):
        c = (sum(A(*v) for v in a) + sum(A(*v) for v in b)) / (len(a) + len(b)) * A(0, 1, 1) if mid is None else A(*mid)
        for i, j in pairs:
            h = thick.get((i, j), .6)
            if i == j: board(m, par, A(*a[i]) * X, a[i], A(*b[i]) * X, b[i], fn, res, c, h, wet=wet)
            else: board(m, par, a[i], a[j], b[i], b[j], fn, res, c, h, wet=wet); board(m, par, A(*a[i]) * X, A(*a[j]) * X, A(*b[i]) * X, A(*b[j]) * X, fn, res, c * X, h, wet=wet)
def carry(fn, top):
    """for the ends of solid slices: the end is the side that goes on round the corner; above `top` it is the back that goes on down the step"""
    def g(P, N):
        if abs(N[2]) < .9: return fn(P, N)
        if P[..., 1].min() > top: h = P[..., 1].max() - P[..., 1]; return fn(np.stack([P[..., 0], P[..., 1] + h, P[..., 2] + np.sign(N[2]) * h], -1), A(0, 1., 0)) * .9
        a = np.abs(P[..., 0]); e = a.max(); Q = np.stack([np.where(P[..., 0] < 0, -e, e), P[..., 1], P[..., 2] - np.sign(N[2]) * (e - a) * .6], -1); return fn(Q, A(1., 0, 0)) * .88
    return g
BELT, OPEN = ((0, 0), (0, 1), (1, 2), (2, 3), (3, 3)), ((0, 0), (0, 1), (1, 2), (2, 3))          # all round; or without the belly, when the bottom of the core is the belly
def ring8(z, w, lo, hi, back, belly, up=1.25, dn=1.45):
    """half of a round section: edge of the back, top of the flank, foot of the flank, edge of the belly. back, belly: half widths of the flat parts; the corners between them and the flank keep one slope, `up` and `dn`, whatever the width. Give all rings of a length the same belly, and the bottom of a core of that width closes it"""
    x = w / 2; return [(back, hi, z), (x, hi - up * (x - back), z), (x, lo + dn * (x - belly), z), (belly, lo, z)]
def lid(m, par, ring, fn, res, out=1, th=.5):
    """closes the end of a tube with one plate cut to the ring. out: 1 looks back, -1 looks ahead"""
    X = A(-1, 1, 1); q = [A(*v) for v in ring]; board(m, par, q[0] * X, q[0], q[-1] * X, q[-1], fn, res, q[0] * A(0, 1, 1) - A(0, 0, out), th, more=[*q, *[v * X for v in q[::-1]]])
FACES = {"front": (2, 0), "back": (2, 1), "up": (1, 1), "down": (1, 0), "left": (0, 0), "right": (0, 1)}
def quiet(c, *names, dark=.8):
    """the named faces of a box get one flat colour, the mean of what was there: the exporter writes such a face as one texel. For faces that show only through a slit, or never. Call it when the box has its last paint"""
    old, lo, hi, off = c[2], c[0].copy(), c[0] + c[1], {FACES[n] for n in names}; f0 = getattr(old, "f", old)
    def f(x, y, z):
        q = np.asarray(f0(x, y, z), float); ax = flat_ax(x, y, z); v = float((x, y, z)[ax].flat[0]); return np.broadcast_to(np.nanmean(q.reshape(-1, 3), 0) * dark, q.shape).copy() if x.size > 1 and (ax, int(v > (lo[ax] + hi[ax]) / 2)) in off else q
    c[2] = Paint(f, getattr(old, "res", 1)); c[3] = {}; return c
def core(x0, x1, y0, y1, z0, z1, fn, res, show=("front", "back"), dark=.8):
    """the solid inside a tube of plates; only the faces in `show` have a drawing"""
    return quiet(bar(x0, x1, y0, y1, z0, z1, skin(fn, res)), *[n for n in FACES if n not in show], dark=dark)
# ---- shoulder and thigh ---------------------------------------------------------------------------------------------------------------------
def haunch(m, par, k, top, mid, low, fn, res):
    """the outer side of an upper leg as one low hill: two plates outside, one slope in front and one behind.
    top, mid: (x, y, front z, back z), x counted outwards; at the top x lies just inside the flank, so the edge drowns in it. low: (x, y, front, back), where front and back are those of the foot of the slopes, on the core (x of the top). k: 1 left, -1 right"""
    X = A(k, 1, 1); xt, yt, ft, bt = top; xm, ym, fm, bm = mid; xl, yl, f0, b0 = low; c = A(xt - 3, ym, (fm + bm) / 2) * X; q = lambda x, y, z: A(x, y, z) * X; ends = []
    for zt, zm, z0 in ((ft, fm, f0), (bt, bm, b0)):
        T, B, M_ = A(xt, yt, zt), A(xt, yl, z0), A(xm, ym, zm); n = np.cross(B - T, M_ - T); ends.append(zt - (n[0] * (xl - xt) + n[1] * (yl - yt)) / n[2])          # the lower corner lies in the plane of the other three
        L = q(xl, yl, ends[-1]); board(m, par, T * X, M_ * X, B * X, L, fn, res, c, more=[T * X, M_ * X, L, B * X])
    board(m, par, q(xt, yt, ft), q(xt, yt, bt), q(xm, ym, fm), q(xm, ym, bm), fn, res, c); board(m, par, q(xm, ym, fm), q(xm, ym, bm), q(xl, yl, ends[0]), q(xl, yl, ends[1]), fn, res, c)
# ---- a lock of mane -------------------------------------------------------------------------------------------------------------------------
def lock(m, name, par, p, H, L, W, fn, res, tips=3, sweep=.5, seed=0, th=.34, sink=.8):
    """hair that stands on a back: two plates, wide apart at the root and joined at the top, both cut to the same tapered tips. p: middle of the root; H high, L long, W wide; sweep: how far the tips lean back, a share of H. fn(P, N, v): v 0 at the root, 1 at the tips. th: over .3, or the exporter drops the bright edge"""
    p = A(*p); lean = math.atan2(W / 2, H)
    def cut(z, y):
        v = y / H; s = (z - sweep * np.maximum(y, 0)) / L + .5; i = np.clip(np.floor(s * tips), 0, tips - 1); a = np.abs(s * tips - i - .5) * 2; n = noise(i, 0 * i + 3, 0 * i + seed); h = .74 + .3 * n + .1 * np.sin(np.clip(s, 0, 1) * math.pi); return (s < -.04) | (s > 1.04) | (v > h * (1 - .42 * np.clip(a, 0, 1.3) ** 1.5)), v / h
    for k, n in SIDES:
        R = rot(0, 0, math.degrees(k * lean)); o = p + A(0, H, 0); hl = math.hypot(H, W / 2)          # hinged at the ridge
        def paint(x, y, z, k=k, R=R, o=o):
            if flat_ax(x, y, z) != 0 or x.size == 1 or (x.flat[0] - o[0]) * k < th / 2: return np.full(x.shape + (3,), np.nan)
            P = (np.stack([x, y, z], -1) - o) @ R.T + o; out, v = cut(P[..., 2] - p[2], P[..., 1] - p[1]); return put(np.clip(fn(P, R[:, 0] * k, v), 0, 255), out, NOT)
        m.bone(f"~{name}{n}", par, tuple(o), [bar(*mir(k, o[0], o[0] + th), o[1] - hl - sink, o[1] + .02 * H, p[2] - L * .54, p[2] + L * .54 + sweep * H, Paint(paint, res))], tuple(angles(R)))
