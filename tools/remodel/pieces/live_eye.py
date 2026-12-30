"""A living eye and whiskers for any animal of kit.py. No measure of any animal here.
An eye is a stack of plates behind a rim with a hole, so it has a socket, looks to the sides without the head, and has parallax. Front to back:
lids (in front of the rim) | rim | light of the cornea | third lid, two plates shown in turn | pupil | iris | back of the socket, with the white of the eye.
Every state is a bone that slides, turns or takes a scale: no change of texture, nothing repainted, cut-out holes only (`entity_alphatest`).

    import live_eye as LE
    E = LE.add(m, at=(6, 35, -40), r=1.6, out=56, stand=1.7, iris=IRIS, skin=fur_face)      # both sides, the left one is x > 0
    W = LE.whiskers(m, "whisk", "head", (4.8, 31, -46), LE.MUZZLE)
    P = E.pose(P, look=(20, 0), pupil=.1, veil=0, lids=0);  P = W.pose(P, 1)

A pose may hold a third value, the scale: P[bone] = (turn, shift, scale). Only models that went through here understand it.
See it: python show.py <out.png>"""
import math, types
from flesh import *
from flesh import skin as flesh_skin
from kit import shot, framed
SIDE_K = {"R": -1, "L": 1}
WET = hexs("0d090a", "2a1a1a", "54302e", "8a5650"); BALL = hexs("1c1112", "4a302c", "8c6c5e", "c0a48e"); FILM = hexs("5c6660", "8b9690", "b4bcb0", "d4d8c8"); HAIR = hexs("171112", "4a3c34", "a8977e", "efe6d0")
# ---- a pose with scale ----------------------------------------------------------------------------------------------------------------------
def xf(s, n, P):
    R, t = np.eye(3), np.zeros(3)
    while n:
        par, p, _ = s.b[n]; q, m, *k = P.get(n) or s.calm.get(n, (Z, Z)); Q = rot(*(q[i] + s.rest[n][i] for i in range(3)))
        if k: Q = Q * np.maximum(np.asarray(k[0], float), 1e-4)
        t = Q @ (t - p) + p + A(*m); R = Q @ R; n = par
    return R, t
def scaled(m):
    """calm: what a bone does when a pose does not name it. Lids and third lid are away, so old poses work as they are"""
    m.xf = types.MethodType(xf, m); m.calm = getattr(m, "calm", {}); return m
def angles(R):
    if abs(R[2, 0]) > 1 - 1e-9: return math.degrees(math.atan2(-R[1, 2], R[1, 1])), math.degrees(math.asin(max(-1, min(1, -R[2, 0])))), 0.     # a face straight to the side: only the sum of the other two is known
    return tuple(math.degrees(a) for a in (math.atan2(R[2, 1], R[2, 2]), math.asin(max(-1, min(1, -R[2, 0]))), math.atan2(R[1, 0], R[0, 0])))
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
# ---- shapes, in the plane of the eye: u towards the snout, v up, 1 = the radius ----------------------------------------------------------------
def opening(u, v, corner=.3):
    """below 1 between the lids: round, a little flat above. corner: how far the wet corner by the snout runs out (0 for a bird or a reptile)"""
    w = 1.05 + corner * np.exp(-((v + .3) / .24) ** 2) * (u > 0); return (np.abs(u / w) ** 2.3 + np.abs(v / np.where(v > 0, .96, 1.0)) ** 2.3) ** (1 / 2.3)
def beads(d, a, seed=0):
    """rows of small scales round the opening: d, distance out in rows; a, place along the row"""
    row = np.floor(d); ph = np.mod(a + .5 * np.mod(row, 2), 1); return np.clip(1.25 - np.hypot((ph - .5) * 1.9, (np.mod(d, 1) - .5) * 1.9), 0, 1), noise(np.floor(a + .5 * np.mod(row, 2)), row, 0 * d + seed)
def bare(R, d, a, v, kind):
    """skin of ring and lids. d: distance from the wet edge, a: along it, both in radii"""
    if kind == "scales": b, h = beads(d / .24, a * 4); return shade(R, .1 + .5 * b + .2 * (h - .5) - .1 * (v > .3))
    n = noise(np.floor(a * 7), np.floor(d * 6), 0 * d) - .5; low = rise(-v, -.2, .6); t = .2 + .1 * n + (.28 + .3 * low) * np.exp(-((d - .24) / .15) ** 2) + .2 * low * np.exp(-((d - .52) / .1) ** 2); return shade(R, t) * (1 - .45 * np.exp(-((d - .4) / .05) ** 2))[..., None]
def iris_(u, v, R, seed=0):
    """threads of two hues seamless round the pupil, blots, a pale collar, a dark ring at the border, the shade of the upper lid"""
    q = np.hypot(u, v); a = np.arctan2(v, u); c_, s_ = np.cos(a), np.sin(a); thr = soft(np.stack([c_ * 7, s_ * 7, q * 1.4], -1), 1, seed) - .5; fine = noise(np.floor(a * 13), np.floor(q * 3 + 2 * thr), 0 * q + seed) - .5; blot = soft(np.stack([u * 2.6, v * 2.6, 0 * u], -1), 1, seed + 4) - .5
    t = .92 - .44 * q ** 1.8 + .62 * thr + .26 * fine + .36 * blot - .24 * v + .1 * np.exp(-((q - .5) / .1) ** 2); c = shade(R, t) * (1 + .1 * blot[..., None] * A(.6, 0, -1.4)); c = c * (1 - .82 * rise(q, .84, .99))[..., None]; return c * (1 - .5 * rise(v + .12 * u * u, .3, .95))[..., None]
def white_(u, v, R, wet, seed=0):
    """the white of the eye, seldom seen: deep in shade under the upper lid, veins from the border, the red corner by the snout"""
    q = np.hypot(u, v); n = soft(np.stack([u * 3, v * 3, 0 * u], -1), 1, seed + 9) - .5; vein = np.abs(np.mod(np.arctan2(v, u) * 2.2 + 1.7 * n, 1) - .5) < .06; e = shade(R, .82 - .34 * q ** 2 - .4 * rise(v, .1, .9) + .2 * n); e = np.where((vein & (q > .6))[..., None], e * A(1, .72, .68), e)
    return blend(e, shade(wet, .85 + .3 * n), np.exp(-((u - 1.2) / .2) ** 2 - ((v + .3) / .26) ** 2))
def pupil_(u, v, iris):
    """black, with what comes back from the bottom of the eye"""
    k = np.exp(-((v + .3) / .26) ** 2 - ((u + .04) / .18) ** 2); return shade(iris, .16 + .5 * k) * (.12 + .5 * k)[..., None]
def hole_(u, v, shape):
    """the pupil when wide open"""
    if shape == "round": return np.hypot(u, v) / .6
    if shape == "bar": return np.hypot(u / .74, np.sign(v) * np.abs(v / .34) ** 1.3)
    return np.abs(u) / np.maximum(.46 * np.sqrt(np.clip(1 - (v / .8) ** 2, 0, 1)), 1e-3)
SMALL = dict(slit=(.17, 1, 1), round=(.26, .26, 1), bar=(1, .3, 1))          # the scale of the pupil at its smallest
DEPTH = dict(lid=-.09, low=-.12, glint=.05, veil=.13, pupil=.21, iris=.28, back=.32)          # in radii, behind the front of the rim
TOP = 1.16                                           # where the lids are hinged, above and below the middle
class Eye:
    def __init__(s, m, par, at, turn, r, ball, shape, stand, high): s.m, s.par, s.at, s.turn, s.r, s.ball, s.shape, s.stand, s.high = m, par, at, turn, r, ball, shape, stand, high
    def turned(s, k): return (s.turn[0], -k * s.turn[1], -k * s.turn[2])
    def towards(s, P, point):
        """the look of each eye that aims at a point of the world: {"L": (yaw, pitch), "R": ...}, before the limits"""
        o = {}
        for n, k in SIDE_K.items(): R, t = s.m.xf("eye" + n, P); d = (R / np.linalg.norm(R, axis=0)).T @ (A(*point) - (R @ A(k * s.at[0], *s.at[1:]) + t)); o[n] = (math.degrees(math.atan2(d[0], -d[2])), math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]))))
        return o
    def pose(s, P=None, look=(0, 0), pupil=.5, veil=0, lids=0, upright=1.0):
        """look: degrees (to the animal's left, up), the same for both eyes, or {"L": .., "R": ..} · pupil 0 needle, 1 wide · veil: third lid, 0 away, .5 half way, 1 across · lids: 0 open, .5 half, 1 shut · upright: how much of the turn of the head the pupil and the light undo. Under the third lid the eye comes back to the middle, so that no plate leaves its box"""
        P = dict(P or {}); r = s.r; small = np.array(SMALL[s.shape])
        for n, k in SIDE_K.items():
            yaw, pit = look[n] if isinstance(look, dict) else look; d = A(math.sin(math.radians(max(-90, min(90, yaw)))), math.sin(math.radians(max(-90, min(90, pit)))) * .8) * s.ball * r; far = np.hypot(*d) / ((.52 - .32 * min(1, 4 * veil)) * r); d = d / max(1, far); d[1] = max(-1, min(1, d[1] / ((s.high - 1.16) * r))) * (s.high - 1.16) * r; T = rot(*s.turned(k))
            P["iris" + n] = (Z, (d[0], d[1], 0)); up = (s.m.xf(s.par, P)[0] @ T).T @ A(0, 1, 0); roll = math.degrees(math.atan2(-up[0], up[1])) * upright * min(1, 2 * math.hypot(up[0], up[1]))
            P["pupil" + n] = ((0, 0, roll), Z, tuple(small + (1 - small) * max(0, min(1, pupil)))); P["glint" + n] = ((0, 0, roll), Z)
            P["veila" + n], P["veilb" + n] = (((0, 0, roll), Z, (float(on),) * 3) for on in (.25 < veil < .75, veil >= .75))
            for b, e in (("lid", TOP), ("low", -TOP)): q = max(0, min(1, lids)); P[b + n] = (Z, tuple(T @ A(0, e * r * (1 - q), 0)), (1, q, 1)) if q > 0 else (Z, Z, (0, 0, 0))
        return P
def add(m, at, r, iris, skin, par="head", out=56, up=0, roll=0, stand=1.0, box=(1.8, 1.68, 2.6), shape="slit", ring=SKIN, wet=WET, ball=BALL, film=FILM, lid="bare", corner=.3, reach=1.25, fine=13, res=6, seed=0):
    """both eyes. at: middle of the left one (x > 0), in units of the model · r: radius of the opening · out, up, roll: where it faces, degrees from straight ahead · stand: how far the rim stands out from `at`
    iris, ring, wet, ball, film: ramps, dark to light · skin(P, N): the coat round it · shape: slit, round or bar · lid: "bare" (mammal) or "scales" · corner: wet corner by the snout, 0 to .4
    box: half width, half height and depth of the block, in radii · reach: radius of the ball, how far a look moves the iris · fine: texels in one radius of the ball; res: texels a unit on the rim
    Twelve boxes and eight bones a side (one of them empty), and five of the boxes do not move. Returns the rig: its .pose gives the states"""
    scaled(m); E = Eye(m, par, tuple(at), (up, out, roll), r, reach, shape, stand, box[1]); fr = fine / r
    for n, k in SIDE_K.items():
        ex, ey, ez = k * at[0], at[1], at[2]; turn = E.turned(k); T = rot(*turn); z0 = ez - stand; zed = lambda w: z0 + DEPTH[w] * r; uv = lambda x, y, ex=ex, ey=ey, k=k: (-k * (x - ex) / r, (y - ey) / r); face = -T[:, 2]
        def plate_(paint, dens=fr, uv=uv):
            """a plate seen from the front only: its back and its edges are holes"""
            def f(x, y, z): return paint(*uv(x, y)) if flat_ax(x, y, z) == 2 and x.size > 1 and z.flat[0] < z_cut[0] else np.broadcast_to(NOT, x.shape + (3,)).copy()
            z_cut = [0]; return f, z_cut, dens
        def put_plate(name, parent, w, paint, u0, u1, v0, v1, rest=Z, dens=fr, plate_=plate_):
            f, cut, d = plate_(paint, dens); z = zed(w); cut[0] = z + .02; x0, x1 = sorted((ex - k * u0 * r, ex - k * u1 * r)); m.bone(name, parent, (ex, ey, ez), [bar(x0, x1, ey + v0 * r, ey + v1 * r, z, z + .04, Paint(f, d))], rest)
        def rim(P, N, k=k, T=T, ex=ex, ey=ey, face=face):
            c = skin(P, N)
            if abs(N @ face) < .9: return c
            L = (P - A(ex, ey, ez)) @ T; u, v = -k * L[..., 0] / r, L[..., 1] / r; o = opening(u, v, corner); a = np.arctan2(v, u); d = o - 1.06; g = bare(ring, np.maximum(d, 0), a, v, lid); fade = rise(1.66 - o, 0, .26); c = blend(c * (1 - .3 * np.exp(-((o - 1.62) / .2) ** 2))[..., None], g, fade)
            c = put(c, o < 1.09, shade(wet, .12 + .5 * rise(-v, -.1, .9) + .3 * rise(u, .8, 1.2))); inn = opening(u, v, 0); c = put(c, (o < 1) & (inn >= 1), shade(wet, .62 + .5 * rise(-inn, -1.3, -1) - .3 * rise(v, -.3, .1))); return put(c, (inn < 1) | (L[..., 2] > -stand + .1), NOT)
        def back(P, N, k=k, T=T, ex=ex, ey=ey, face=face):
            c = skin(P, N)
            if abs(N @ face) < .9: return c
            L = (P - A(ex, ey, ez)) @ T; u, v = -k * L[..., 0] / r, L[..., 1] / r; return c if L[..., 2].min() > 0 else blend(shade(wet, 0 * u), white_(u, v, ball, wet, seed), rise(1.42 - np.hypot(u, v), 0, .3))
        bw, bh, bd = (q * r for q in box); zb = zed("back")
        m.bone("~" + "socket" + n, par, (ex, ey, ez), [bar(ex - bw, ex + bw, ey - bh, ey + bh, zb, z0 + bd, flesh_skin(back, res, T, (ex, ey, ez)))], turn); inner = Paint(lambda x, y, z: shade(wet, .03 + 0 * x), res)          # two walls and the floor of the hollow: without them what is behind shows through beyond some 60 degrees
        m.bone("~" + "rim" + n, par, (ex, ey, ez), [bar(ex - bw, ex + bw, ey - bh, ey + bh, z0, zb, flesh_skin(rim, res, T, (ex, ey, ez))), *[bar(ex + a * r, ex + b * r, ey + c * r, ey + d * r, z0 + .02 * r, zb, inner) for a, b, c, d in ((-1.44, -1.38, -1.2, 1.2), (1.38, 1.44, -1.2, 1.2), (-1.3, 1.3, -1.28, -1.22))]], turn)
        m.bone("eye" + n, par, (ex, ey, ez), [], turn)
        put_plate("iris" + n, "eye" + n, "iris", lambda u, v: put(put(iris_(u, v, iris, seed), np.hypot(u, v) > .99, shade(wet, .04 + 0 * u)), np.hypot(u, v) > 1.13, NOT), -1.15, 1.15, -1.15, 1.15)
        def pup(u, v): return put(pupil_(u, v, iris), hole_(u, v, shape) > 1, NOT)
        pw, ph = dict(slit=(.5, .84), round=(.63, .63), bar=(.78, .4))[shape]; put_plate("pupil" + n, "iris" + n, "pupil", pup, -pw, pw, -ph, ph)
        def glint(u, v): a, b = (u - .31) / .17, (v - .43) / .15; q = np.maximum(np.abs(a), np.abs(b)); return put(put(A(250, 251, 246) + 0 * u[..., None], (a < -.45) | (b < -.55), A(190, 200, 202)), (q > 1) | (np.abs(a) + np.abs(b) > 1.6), NOT)
        put_plate("glint" + n, "eye" + n, "glint", glint, .12, .5, .26, .6)
        for i, (nm, edge0) in enumerate((("veila", .02), ("veilb", -1.3))):
            def veil(u, v, edge0=edge0):
                """a clear skin over the eye: the game has no see-through paint, so the eye is painted on it as it shows behind, pupil at the middle. Threads of blood, a pale thick edge"""
                q = np.hypot(u, v); h = hole_(u, v, shape) if shape == "round" else np.abs(u) / np.maximum(.27 * np.sqrt(np.clip(1 - (v / .8) ** 2, 0, 1)), 1e-3) if shape == "slit" else hole_(u, v / .65, shape); e = put(put(iris_(u, v, iris, seed), q > .99, shade(wet, .04 + 0 * u)), q > 1.13, white_(u, v, ball, wet, seed)); e = put(e, h < (.65 if shape == "round" else 1), pupil_(u, v, iris))
                w = soft(np.stack([u * 2.4, v * 2.4, 0 * u], -1), 1, seed + 17) - .5; vein = np.abs(np.mod(v * 2.3 + .9 * w + .35 * u, 1) - .5) < .045; f = shade(film, .42 + .5 * w + .3 * np.sqrt(np.clip(1 - q * q, 0, 1)) - .3 * rise(v, .2, .9)); f = np.where(vein[..., None], f * A(1.02, .78, .72), f); c = blend(e, f, .52 + 0 * u); edge = edge0 + .3 * v * v
                return put(put(c, np.abs(u - edge - .04) < .045, shade(film, .95 - .4 * rise(v, .3, 1))), (u < edge) | (q > 1.35), NOT)
            put_plate(nm + n, "iris" + n, "veil", veil, -1.36, 1.36, -1.36, 1.36)
        for low in (False, True):
            def lid_(u, v, low=low):
                """upper edge a bow, lower edge a bow upside down and in front: half shut leaves an almond, shut leaves a line that hangs"""
                arc = np.sqrt(np.clip(1 - (u / 1.28) ** 2, 0, 1)); e = (.15 - .37 * arc) if low else (.5 * arc - .8); d = (e - v) if low else (v - e); c = bare(ring, d, u * 1.2, -1 + 0 * v, lid) * (1 + .75 * np.exp(-((d - .62) / .32) ** 2) * (1 - (u / 1.3) ** 2) - .2 * rise(np.abs(u), .8, 1.25))[..., None]
                c = put(c, d < .1, shade(wet, .02 + 0 * u)); return put(c, (d < 0) | (opening(u, v, .16) > 1.22) | (np.abs(v) > TOP), NOT)
            nm = "low" if low else "lid"; put_plate(nm + n, par, nm, lid_, -1.3, 1.3, -TOP, TOP, turn)
    m.calm.update(E.pose()); return E
# ---- whiskers ----------------------------------------------------------------------------------------------------------------------------------
# (height of the root, degrees up from the way they lie, length, how far the tip falls), for each of the two crossed plates of a side
MUZZLE = (((1.4, 13, 8.6, 2.6), (.3, 3, 10.6, 3.4), (-.9, -8, 7.4, 2.2)), ((1.1, 9, 9.6, 3.0), (0, -5, 8, 2.2), (-1.2, -16, 6.4, 1.6)))
BROW = (((0, 8, 5.2, 2.2), (.5, 26, 3.8, 1.6)),)
class Whiskers:
    def __init__(s, name, swing): s.name, s.swing = name, swing
    def pose(s, P=None, q=0, away=0.0):
        """q: 1 forward (curious, biting), 0 at rest, -1 flat against the face (angry) · away: how far the watcher is, in blocks. The hairs draw back into the skin between 7 and 11, before they turn into loose grey dots"""
        k_ = 1 - rise(away, 7, 11) if away else 1.0; k_ = float(k_)
        P = dict(P or {})
        for n, k in SIDE_K.items(): P[s.name + n] = ((0, k * (s.swing[0] * q if q > 0 else s.swing[1] * -q), 0), Z, (k_,) * 3)
        return P
def whiskers(m, name, par, root, sets=MUZZLE, lie=(.74, -.2, .64), rolls=(38, -52), swing=(52, -26), R=HAIR, res=7, long=1.0):
    """a few long hairs a side, on their own bone. root: where they grow on the left (x > 0) · sets: one list of hairs for each plate, in units (`long` stretches them all) · lie: the way they lie, out, up and back · rolls: turn of each plate about that way; two crossed plates are never both on edge
    swing: degrees forward and back · R: ramp, root to tip. One box for each plate, one bone a side. Far away they vanish: see `away` in Whiskers.pose; in the game, the same scale from the distance to the camera"""
    scaled(m)
    for n, k in SIDE_K.items():
        p = A(k * root[0], *root[1:]); m.bone(name + n, par, tuple(p), [])
        for i, (hs, roll) in enumerate(zip(sets, rolls)):
            a = unit(lie); b = unit(A(0, 1, 0) - a * a[1]); c = np.cross(a, b); g = math.radians(roll); b = b * math.cos(g) + c * math.sin(g); a, b = a * A(k, 1, 1), b * A(k, 1, 1); Q = np.stack([a, b, np.cross(a, b)], 1); H = []
            for y0, deg, l, fall in hs: q = np.linspace(0, 1, 60); g = math.radians(deg); H.append((q, l * long * q * math.cos(g), y0 + l * long * q * math.sin(g) - fall * long * q ** 2))
            x1 = max(h[1].max() for h in H) + .3; lo, hi = min(h[2].min() for h in H) - .3, max(h[2].max() for h in H) + .3
            def f(x, y, z, H=H, p=p):
                if x.size == 1 or flat_ax(x, y, z) != 2: return np.broadcast_to(NOT, x.shape + (3,)).copy()
                c = np.broadcast_to(NOT, x.shape + (3,)).copy(); u, v = x - p[0], y - p[1]
                for j, (q, X, Y) in enumerate(H):
                    G = .5 * np.maximum(np.abs(np.gradient(Y, X)) - .12, 0)                               # column by column: a line one texel wide, two at the root, without knots, higher where it is steep so that it never breaks into dots
                    w = np.interp(u, X, q, left=-1, right=2); on = (np.abs(v - np.interp(u, X, Y)) < np.where(w < .16, 1.0, .5 + np.interp(u, X, G)) / res) & (w >= 0) & (w <= 1); c = np.where(on[..., None], shade(R, .04 + .95 * rise(w, .06, .62) + .08 * (np.mod(j, 2) - .5)), c)
                return c
            m.bone(f"~{name}{i}{n}", name + n, tuple(p), [bar(p[0] - .2, p[0] + x1, p[1] + lo, p[1] + hi, p[2] - .02, p[2] + .02, Paint(f, res))], angles(Q))
    return Whiskers(name, swing)
