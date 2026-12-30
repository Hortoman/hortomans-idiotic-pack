"""How mouths work, for any animal of kit.py: teeth cut to a curve, the jaw as a machine in numbers, and one bite that any clip can call. No measure of any animal here.
    blade(m, name, par, ...)      a cutting cheek tooth: three thin plates, thick at the root, thin at the edge, cut to the curve you give
    fang(m, name, par, ...)       a curved front tooth: the claw of paws.py with the paint of a tooth
    closing(up, dn, hinge)        when each place of two edges meets; food(...) where a piece goes while they close
    bite(kind, u, ...)            one bite: numbers for jaw, lip, head, neck, whiskers and eye. u in pictures, 20 a second
    wear(P, q, HOW)               puts those numbers on the bones of one animal
Why, and the sources: .synaptic/knowledge/building/mob-mouths.md. Signs: x > 0 lifts the nose; the jaw opens by its own table in HOW."""
import math
from flesh import *
from live_eye import angles
import paws
FPS = 20
paws.KINDS.setdefault("tooth", dict(fall=1.7, thin=.5, drop=.3))          # stout, and only then a point
# ---- 1. teeth ------------------------------------------------------------------------------------------------------------------------------------
def curve(*pts):
    """a smooth edge through points (s, value), s from 0 at the front to 1 at the back; it never swings past them"""
    from scipy.interpolate import PchipInterpolator
    x, y = zip(*pts); f = PchipInterpolator(x, y); return lambda s: f(np.clip(s, x[0], x[-1]))
def enamel_(R, h, s, e, n, gum=None, edge=.24, shine=1.0):
    """paint of a tooth. h: 0 at the root, 1 at the edge; s: along it; e: distance to the edge, in units; n: noise. Stained root, a swollen lit body, one clean line at the edge"""
    t = .4 + .42 * rise(h, .02, .42) + .06 * n + .08 * np.exp(-((h - .45) / .2) ** 2) - .13 * rise(h, .6, .98); t = np.where(e < edge, .82 + .18 * shine, t); return shade(R, t) * (1 - .2 * np.exp(-((e - edge - .1) / .12) ** 2) * shine)[..., None]
def blade(m, name, par, k, z, root, edge, face, thick, R, out=1, lean=.8, thin_=.34, taper=.35, gum=None, worn=False, marks=(), res=6, plate=.3):
    """a cheek tooth that cuts. k: side of the animal, 1 or -1 · z: (front, back) at the root · root: height of the root · edge: curve(s) -> height of the edge · face: x of the flat side, the one that slides on its partner
    thick: thickness at the root · out: 1 swells outwards (upper tooth), -1 inwards (lower) · lean: how far the front border goes back from root to point · taper: how much thinner the back is · gum: curve(s) -> height of the gum, None for bare bone
    worn: a wide worn band on the flat side · marks: places s of upright grooves (depth)"""
    z0, z1 = z; ss = np.linspace(0, 1, 60); ys = edge(ss); down = ys.mean() < root; tip = ys.min() if down else ys.max(); sg = 1 if down else -1; H = abs(tip - root); before = set(m.b)
    along = lambda P: (P[..., 2] - z0) / (z1 - z0); high = lambda P: np.clip((P[..., 1] - root) / (tip - root), -.2, 1); start = lambda P: z0 + lean * np.clip(high(P), 0, 1)
    off = lambda P: (sg * (P[..., 1] - edge(along(P))) < 0) | (P[..., 2] < start(P) - .1) | (P[..., 2] > z1 - .25 * np.clip(high(P), 0, 1) ** 3)
    def body(P, flat):
        s, h = along(P), high(P); x, y, z_ = np.moveaxis(P, -1, 0); e = np.abs(y - edge(s)); n = noise(np.floor(z_ * 5), 0 * s, 0 * s + 6) - .5; wr = noise(np.floor(z_ * 3 + .3 * np.sin(y * 2.2)), 0 * s, 0 * s + 11) - .5
        band = (.3 + .55 * rise(s, .3, 0) + .2 * rise(s, .7, 1)) if worn and flat else .2; c = enamel_(R, h, s, e, .8 * n + .9 * wr * rise(h, .9, .3), edge=band)
        if worn and flat: c = put(c, (e < band * .62) & (e > .1), shade(R, .5 + .2 * n))          # the softer heart of the tooth, a shade darker than the enamel round it
        for a, d in marks: c = c * (1 - d * np.exp(-((s - a) / .013) ** 2) * rise(h, 1.02, .5) + .5 * d * np.exp(-((s - a - .03) / .018) ** 2))[..., None]
        c = c * (1.04 - .2 * rise(s, .55, 1.1))[..., None]
        if gum is not None:
            g = sg * (y - gum(s)) - .12 * n; wet = shade(MOUTH, .42 + .3 * noise(np.floor(z_ * 2), np.floor(y * 2), 0 * s) - .2 * rise(g, .2, 1.4)); c = c * (1 - .4 * np.exp(-(np.minimum(g, 0) / .2) ** 2))[..., None]; c = c * (1 - ((.36 + .2 * wr) * np.exp(-(np.minimum(g, 0) / .85) ** 2))[..., None] * A(.45, .8, 1.5)); c = put(c, g > 0, wet)
        return np.clip(c, 0, 255)
    def slab(tag, o, Q, sgn, box, fn):
        def f(P, s):
            if s not in (1, -1): return np.full(P.shape, np.nan)
            return fn(P, s == sgn)
        n = f"{name[:-1]}{tag}{name[-1]}" if name[-1] in "LR" else f"{name}{tag}"; paws.turned(m, n, par, o, Q, box, f, res)
    zc = (z0 + z1) / 2; half = (z1 - z0) / 2 + .1; y0 = min(root, tip); up = lambda v: A(k * v[0], v[1], v[2])
    # the flat side, upright
    flat_out = -out * k                                   # which way its open face looks, in x
    slab("f", A(k * face, y0, zc), np.eye(3), flat_out, ((0, plate) if out * k > 0 else (-plate, 0)) + (0, H, -half, half), lambda P, o_: put(body(P, True) if o_ else body(P, True) * .86, off(P), NOT))
    # the swollen side: a plane that leans out towards the root and in towards the back
    al = (thick - thin_) / H * -(-1 if down else 1); be = -taper * thick / (z1 - z0); v = unit_(A(out * k * al, 1, 0)); w = A(out * k * be, 0, 1); w = unit_(w - v * (v @ w)); u = np.cross(v, w); sgn = 1 if u[0] * out * k > 0 else -1
    xm = face + out * (thin_ + (0 if down else thick - thin_) + be * (zc - z0)); L_ = H / v[1]
    slab("s", A(k * xm, y0, zc), np.stack([u, v, w], 1), sgn, ((-plate, 0) if sgn > 0 else (0, plate)) + (0, L_, -half, half), lambda P, o_: put(body(P, False), off(P), NOT) if o_ else np.full(P.shape, np.nan))
    # the front: closes the wedge, wide at the root, a point at the edge
    a = A(0, tip, z0 + lean); b = A(0, root, z0); v = unit_((b - a) * (1 if down else -1)); u = np.cross(v, A(1., 0, 0)); sgn = 1 if u[2] < 0 else -1; low_ = a if down else b; wide = lambda P: thin_ + (thick - thin_) * (1 - np.clip(high(P), 0, 1))
    def front(P, o_):
        q = (P[..., 0] * k - face) * out; ww = wide(P); s = 0 * q + .02; h = high(P); n = noise(np.floor(q * 5), 0 * q, 0 * q + 3) - .5; c = enamel_(R, h, s, np.abs(P[..., 1] - tip), n, edge=.3) * (1.1 - .3 * np.abs(q / ww - .55) ** 1.5)[..., None]
        if gum is not None: g = sg * (P[..., 1] - gum(0)); c = put(c, g > 0, shade(MOUTH, .4 + .3 * n))
        return put(np.clip(c, 0, 255), (q < -.03) | (q > ww + .08), NOT)
    x0, x1 = sorted((out * 0, out * thick)); xs = sorted((k * (face + x0), k * (face + x1))); slab("p", A((xs[0] + xs[1]) / 2, low_[1], low_[2] - .05), np.stack([u, v, A(1., 0, 0)], 1), sgn, ((-plate * .7, 0) if sgn > 0 else (0, plate * .7)) + (0, np.linalg.norm(b - a), -(xs[1] - xs[0]) / 2, (xs[1] - xs[0]) / 2), front)
    return [n for n in m.b if n not in before]
def unit_(v): return v / np.linalg.norm(v)
def fang(m, name, par, p, L, H, W, R, F, k=1, drop=.3, parts=2, back=.5, res=7, out=.12, seed=0, kind="tooth", blunt=.9, hide=None):
    """a front tooth on the bones of paws.claw: a roof of plates with its ridge on the bulging side, open and hollow behind, as the back of a real one is flattened. blunt: roundness of the point, in units. hide: fn(P) -> places not drawn, such as what is above the gum. p: middle of the root · F: 3 x 3, the way it grows (-z) and the side that bulges (y)"""
    before = set(m.b); paws.claw(m, name, par, p, L, H, W, R, turn=angles(F), kind=kind, drop=drop, parts=parts, back=back, res=res, thick=.3, seed=seed); p = A(*p); top, low = paws.outline(L, H, kind, drop, parts); new = [n for n in m.b if n not in before]
    J = [A(0, top(t), -L * t) for t in paws.nodes(parts)]; way = [unit_(b - a) for a, b in zip(J, J[1:])]
    for j, n in enumerate(new):
        i = j // 2; o = m.b[n][1]; Q = rot(*m.rest[n]); c = m.b[n][2][0]; old = c[2].f; end = c[0][2]; c[0][1] -= .8; c[1][1] += .8          # deeper, or the plate ends before its cut outline at the joint
        def f(x, y, z, old=old, o=o, Q=Q, i=i, end=end):
            was = old(x, y, z); q = ((np.stack([x, y, z], -1) - o) @ Q.T + o - p) @ F; t = np.clip(-q[..., 2] / L, -.2, 1); a, b = top(t), low(t); h = np.clip((q[..., 1] - b) / np.maximum(a - b, .05), 0, 1); s = q[..., 0] * k / W
            fl = noise(np.floor(h * 5), 0 * t, 0 * t + seed) - .5; v = .42 + .44 * rise(t, .0, .42) + .07 * fl + .1 * rise(h, .7, 1) - .26 * rise(.4 - h, 0, .4) * (1 - .5 * rise(t, .5, 1)) + .12 * rise(t, .88, .96); col = shade(R, v) * (1 - .4 * np.exp(-(np.clip(t - out, 0, 1) / .05) ** 2))[..., None]
            if np.ptp(x) < 1e-6 and abs(x.mean() - o[0]) < .15: col = shade(R, .2 + .3 * np.clip(t, 0, 1) + .08 * fl) * .82
            cut = 0 * t > 1                                        # parts meet on the plane between them, not one over the other; the last one ends round, not in two points
            if i < parts - 1: cut |= (q - J[i + 1]) @ unit_(way[i] + way[i + 1]) > .1
            if i > 0: cut |= (q - J[i]) @ unit_(way[i] + way[i - 1]) < -.1
            if i == parts - 1: cut |= (o[1] - y) ** 2 > 2 * blunt * np.maximum(z - end, 0)
            if hide is not None: cut |= hide(q @ F.T + p)
            return np.where(np.isnan(was) | cut[..., None], np.nan, np.clip(col, 0, 255))
        c[2] = Paint(f, res); c[3] = {}
    return new
# ---- 2. the machine, in numbers: places are (z, y) in the animal, front is -z -------------------------------------------------------------------------
def opened(q, hinge, g):
    """points of the lower jaw when it is open by g degrees; q is where they are with the mouth shut"""
    d = np.asarray(q, float) - A(*hinge); c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return np.stack([d[..., 0] * c - d[..., 1] * s, d[..., 1] * c + d[..., 0] * s], -1) + A(*hinge)
def gap(up, dn, hinge, g, z):
    """room between the two edges at each z, less than 0 where they have passed each other"""
    q = opened(dn, hinge, g); q = q[np.argsort(q[:, 0])]; u = up[np.argsort(up[:, 0])]; o = np.interp(z, u[:, 0], u[:, 1]) - np.interp(z, q[:, 0], q[:, 1]); o[(z < max(q[0, 0], u[0, 0])) | (z > min(q[-1, 0], u[-1, 0]))] = np.nan; return o
def closing(up, dn, hinge, wide=60, step=.1, n=81):
    """-> places z, and for each the gape in degrees at which the edges meet there while the mouth shuts"""
    z = np.linspace(max(up[:, 0].min(), dn[:, 0].min()), min(up[:, 0].max(), dn[:, 0].max()), n); o = np.full(n, np.nan)
    for g in np.arange(wide, -step, -step): q = gap(up, dn, hinge, g, z); new = np.isnan(o) & (q <= 0); o[new] = g
    return z, o
def holds(up, dn, hinge):
    """does it trap? -> gape at which the front end meets, the back end, the last place to meet and where it is (0 front, 1 back), degrees during which something is shut in between two closed ends"""
    z, o = closing(up, dn, hinge); o = np.nan_to_num(o, nan=0.); n = len(z); i = int(np.argmin(o[2:-2])) + 2; f, b = o[:i + 1].max(), o[i:].max(); return dict(front=round(float(f), 1), back=round(float(b), 1), last=round(float(o[i]), 1), where=round(i / (n - 1), 2), shut_in=round(float(min(f, b) - o[i]), 1))
def food(up, dn, hinge, at, size, grip=0.0, wide=60, step=.25, path=None):
    """a round piece of this thickness, laid at `at` (0 front, 1 back), while the mouth shuts. grip: friction between tooth and food; it slides only if the edges stand at more than twice the angle of friction
    -> gape at which it is caught, angle between the edges there, where it ends, and whether it was lost out of the front. path: a list that receives (gape, place)"""
    z0, z1 = max(up[:, 0].min(), dn[:, 0].min()), min(up[:, 0].max(), dn[:, 0].max()); z = np.linspace(z0, z1, 161); x = z0 + at * (z1 - z0); hold = 2 * math.degrees(math.atan(grip)); caught = None; dz = z[1] - z[0]
    for g in np.arange(wide, -step, -step):
        q = gap(up, dn, hinge, g, z)
        if np.isnan(q).all(): continue
        ok = ~np.isnan(q); q = np.interp(z, z[ok], q[ok]); j = int(round((x - z0) / dz)); r_ = max(2, int(size / 2 / dz)); f = lambda j: (q[min(160, j + r_)] - q[max(0, j - r_)]) / (z[min(160, j + r_)] - z[max(0, j - r_)])
        if q[j] > size: continue
        if caught is None: caught = (g, abs(math.degrees(math.atan(f(j)))))
        if path is not None: path.append((float(g), float((x - z0) / (z1 - z0))))
        if q[j] <= .05: break
        for _ in range(4):
            a = f(j)
            if abs(math.degrees(math.atan(a))) <= hold + .5: break
            j += 1 if a > 0 else -1; x = z0 + j * dz
            if j <= 2: return dict(caught=round(float(caught[0]), 1), nip=round(caught[1], 1), ends=0., lost=True)
            if j >= 158: break
    return dict(caught=None if caught is None else round(float(caught[0]), 1), nip=None if caught is None else round(caught[1], 1), ends=round(float((x - z0) / (z1 - z0)), 2), lost=False)
# ---- 3. bites -------------------------------------------------------------------------------------------------------------------------------------------
# Each channel is a row of marks (picture, value) or (picture, value, how): soft in and out by default, "hit" gets faster to its end, "give" starts fast and dies out. 1 = the full amount in AMP.
# jaw: open · slide: the jaw goes forward · side: it goes sideways, to the side that works · lip, tongue, whisk (-1 flat, 1 forward) · pitch, yaw, roll: the head · neck: up · reach: neck forward · lids 0 to 1 · look: up · pupil 0 to 1
KINDS = {
    "shear": dict(long=52, bites=(18,), gives=23, amp=dict(jaw=34, slide=.5, side=0, lip=26, tongue=6, pitch=10, yaw=9, roll=24, neck=5, reach=0, look=-14, pull=1), marks=dict(
        look=((0, 0), (3, 1), (42, 1), (50, 0)), pupil=((0, .4), (8, .85), (40, .85), (52, .4)), whisk=((0, 0), (3, 0), (8, .9), (36, .9), (48, 0)), lip=((0, .35), (4, .4), (11, 1), (30, 1), (46, .35)),
        roll=((0, .25), (4, .3), (13, 1), (34, 1), (48, .25)), yaw=((0, .2), (4, .2), (13, 1), (34, .8), (48, .2)), jaw=((0, 0), (4, 0), (13, 1), (15, 1), (18, .14, "hit"), (23, .1), (25, 0, "hit"), (36, 0), (42, .16), (47, 0), (52, 0)), slide=((0, 0), (5, 0), (13, 1), (15, 1), (18, 0, "hit"), (52, 0)),
        pitch=((0, 0), (5, 0), (13, .5), (15, .5), (18, -.35, "hit"), (20, -.2), (24, -.2), (32, .8), (36, .75), (48, 0)), neck=((0, 0), (15, -.2), (18, -.5, "hit"), (24, -.4), (32, 1), (36, .9), (48, 0)), tongue=((0, 0), (6, 0), (13, 1), (16, .2), (40, 0), (44, 1), (48, 0)), lids=((0, 0), (15, 0), (18, .45, "hit"), (26, .35), (36, 0)))),
    "prong": dict(long=56, bites=(15,), gives=40, amp=dict(jaw=30, slide=1.0, side=0, lip=20, tongue=0, pitch=15, yaw=5, roll=6, neck=9, reach=1.5, look=-10, pull=1), marks=dict(
        look=((0, 0), (3, 1), (44, 1), (52, 0)), pupil=((0, .4), (7, .15), (14, .15), (18, .8), (44, .7), (56, .4)), whisk=((0, 0), (2, 0), (7, 1), (40, .8), (52, 0)), lip=((0, 0), (3, .1), (9, 1), (42, .8), (52, 0)), roll=((0, 0), (16, 0), (22, 1), (26, -1), (30, .8), (34, -.5), (40, 0)), yaw=((0, 0), (17, 0), (22, 1), (26, -1), (30, .7), (34, -.4), (40, 0)),
        jaw=((0, 0), (3, 0), (11, 1), (12, 1), (15, .24, "hit"), (17, .2), (40, .2), (46, .4), (51, 0), (56, 0)), slide=((0, 0), (4, 0), (11, 1), (13, 1), (16, .4), (30, 0), (56, 0)), pitch=((0, 0), (4, .1), (11, .7), (15, -.5, "hit"), (19, -.35), (40, .6), (52, 0)), neck=((0, 0), (11, .2), (15, -.8, "hit"), (19, -.6), (24, .3), (28, .1), (34, .8), (40, 1), (54, 0)),
        reach=((0, 0), (8, -.4), (11, -.4), (15, 1, "hit"), (20, .7), (38, -.6), (54, 0)), tongue=((0, 0), (56, 0)), lids=((0, 0), (12, 0), (15, .5, "hit"), (38, .4), (46, 0)))),
    "snap": dict(long=44, bites=(13,), gives=22, amp=dict(jaw=38, slide=0, side=0, lip=0, tongue=0, pitch=12, yaw=26, roll=8, neck=8, reach=4, look=-6, pull=0), marks=dict(
        look=((0, 0), (2, 1), (36, 1), (42, 0)), pupil=((0, .5), (4, .1), (30, .1), (44, .5)), yaw=((0, 0), (9, -.35), (13, 1, "hit"), (17, .85), (32, 0)), jaw=((0, 0), (4, .15), (10, 1), (11, 1), (13, .12, "hit"), (22, .12), (25, .4), (27, .1, "hit"), (30, .35), (32, 0, "hit"), (44, 0)), pitch=((0, 0), (10, .2), (13, -.2, "hit"), (20, 0), (26, 1), (33, .9), (44, 0)),
        neck=((0, 0), (9, .2), (13, -.4, "hit"), (26, 1), (33, 1), (44, 0)), reach=((0, 0), (8, -.5), (13, 1, "hit"), (20, .5), (32, 0)), roll=((0, 0), (9, 0), (13, 1, "hit"), (30, 0)), lids=((0, 0), (11, 0), (13, .6, "hit"), (20, 0)))),
    "grind": dict(long=78, bites=(26, 52, 78), amp=dict(jaw=9, slide=0, side=5, lip=12, tongue=0, pitch=2, yaw=1.5, roll=2.5, neck=0, reach=0, look=0, pull=0), marks=dict(            # three chews of 26; on the third the lip gathers and it swallows
        jaw=sum((((26 * i, 0), (26 * i + 9, 1), (26 * i + 15, .3), (26 * i + 17, .12), (26 * i + 25, 0)) for i in range(3)), ()) + ((78, 0),), side=sum((((26 * i, -.25), (26 * i + 5, -.3), (26 * i + 12, 1), (26 * i + 16, .9), (26 * i + 25, -.2)) for i in range(3)), ()) + ((78, -.25),),
        lip=((0, .1), (10, .5), (24, .1), (36, .55), (48, .15), (56, .3), (64, 1), (72, .5), (78, .1)), roll=((0, 0), (12, 1), (25, 0), (38, 1), (51, 0), (64, .7), (78, 0)), yaw=((0, 0), (12, 1), (25, 0), (38, 1), (51, 0), (64, .5), (78, 0)), pitch=((0, 0), (52, 0), (60, .4), (68, 1), (78, 0)), lids=((0, .1), (46, .1), (56, .3), (70, .3), (78, .1)), look=((0, 0), (78, 0)))),
    "tongue": dict(long=32, bites=(), amp=dict(jaw=5, slide=0, side=0, lip=0, tongue=1, pitch=1.5, yaw=0, roll=0, neck=0, reach=0, look=0, pull=0), marks=dict(                                       # four flicks, 2.5 a second; out slower than in
        jaw=((0, .6), (16, 1), (32, .6)), tongue=sum((((8 * i, .1), (8 * i + 5, 1), (8 * i + 7, .1, "hit")) for i in range(4)), ()) + ((32, .1),), pitch=((0, 0), (16, 1), (32, 0)), lids=((0, .35), (32, .35)))),
    "beak": dict(long=40, bites=(12,), gives=20, amp=dict(jaw=16, slide=0, side=0, lip=0, tongue=0, pitch=22, yaw=0, roll=0, neck=14, reach=3, look=0, pull=0), marks=dict(                                    # it opens on the way down, no more than the food asks; two tosses bring the food to the throat
        pitch=((0, 0), (5, .1), (10, -1, "hit"), (13, -.9), (20, .5), (24, .1), (28, .7), (32, .3), (40, 0)), neck=((0, 0), (5, .1), (10, -1, "hit"), (13, -.9), (21, .3), (40, 0)), reach=((0, 0), (5, -.3), (10, 1, "hit"), (13, .9), (21, 0)), jaw=((0, 0), (5, .1), (9, 1), (10, 1), (12, .35, "hit"), (19, .35), (21, 1), (23, .4, "hit"), (27, .9), (29, 0, "hit"), (40, 0)),
        lids=((0, 0), (8, 0), (10, .7), (13, .5), (17, 0)), pupil=((0, .5), (4, .1), (12, .1), (24, .5)))),
}
def level(ks, u):
    """value of a row of marks at picture u"""
    if u <= ks[0][0]: return float(ks[0][1])
    for a, b in zip(ks, ks[1:]):
        if u < b[0]: q = (u - a[0]) / (b[0] - a[0]); how = b[2] if len(b) > 2 else ""; q = q ** 2 if how == "hit" else 1 - (1 - q) ** 2 if how == "give" else q * q * (3 - 2 * q); return float(a[1] + (b[1] - a[1]) * q)
    return float(ks[-1][1])
FACE = ("lids", "pupil", "whisk")
def bite(kind, u, side=1, power=1.0, loop=True, stop=0., **amp):
    """the numbers of one bite at picture u (20 a second; it may be a fraction). side: 1 left cheek, -1 right · power: all of it bigger or smaller, but not lids and pupil · amp: another amount for one channel, e.g. jaw=45 degrees, slide=2 units
    stop: gape in degrees at which the food between the teeth halts the jaw (closing() and food() give it); the jaw waits there until the picture `gives` of the kind, then goes on. Chewing and the tongue have no such wait and ignore it"""
    K = KINDS[kind]; u = u % K["long"] if loop else min(max(u, 0), K["long"]); a = {**K["amp"], **amp}; o = {c: level(ks, u) * (1 if c in FACE else a.get(c, 1) * power) for c, ks in K["marks"].items()}
    if stop and "gives" in K and K["bites"][0] - 3 <= u < K["gives"] + 2: o["jaw"] = max(o["jaw"], stop * (1 - max(0, (u - K["gives"]) / 2) ** 2))
    for c in ("side", "yaw", "roll"): o[c] = o.get(c, 0) * side
    return {**{c: 0. for c in ("jaw", "slide", "lip", "tongue", "pitch", "neck", "reach", "look", "whisk", "lids")}, "pupil": .5, **o}
def moments(kind):
    """pictures at which something changes: where a clip wants its keys"""
    return sorted({k[0] for ks in KINDS[kind]["marks"].values() for k in ks})
def wear(P, q, how):
    """adds a bite to a pose. how: channel -> rows of (bone, "turn" or "shift", (x, y, z) for each unit of the channel). A channel without a row does nothing"""
    o = dict(P)
    for c, rows in how.items():
        for n, what, v in rows:
            t = o.get(n, (Z, Z)); i = what == "shift"; w = [tuple(x) for x in t]; w[i] = tuple(float(a + b * q.get(c, 0.)) for a, b in zip(w[i], v)); o[n] = tuple(w)
    return o
def eye(q, yaw=0.):
    """what live() of an animal wants for the eye"""
    return dict(look=(yaw, q["look"]), pupil=q["pupil"], lids=q["lids"])
