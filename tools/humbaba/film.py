"""Proof of concept of the whole fight, seen from where the player stands on Babel.
python3 film.py FIRST LAST (frames to /tmp/film), then python3 film.py join -> pictures/fight.mp4"""
import sys, math, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent; SHOTS = Path("/tmp/film"); SHOTS.mkdir(exist_ok=True)
if sys.argv[1] == "join":
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "15", "-i", str(SHOTS / "%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", str(HERE / "pictures" / "fight.mp4")], check=True); sys.exit()
ARGS = [int(a) for a in sys.argv[1:]]
RG = (HERE / "rig.py").read_text(); exec(compile(RG[:RG.index("def still():")], "rig", "exec"))
from scipy.spatial.transform import Rotation as Rot
W_, H_F = 640, 400; FOC = (H_F / 2) / math.tan(math.radians(28))
PX, PY = np.meshgrid((np.arange(W_) + .5 - W_ / 2) / FOC, (H_F / 2 - np.arange(H_F) - .5) / FOC)
rnd = np.random.default_rng(5)
GLOW = set()
def lit(f): GLOW.add(id(f)); return f
for f_ in (EMBER, ENERGY, ENERGY_HOT): lit(f_)
FIRE = [lit(solid(*c)) for c in ((255, 120, 24), (255, 176, 40), (255, 226, 120))]; WHITE = lit(solid(236, 244, 255)); EYE = lit(solid(255, 214, 60)); HOT = lit(solid(255, 250, 200))
def box(name, fill): m[name] = M(name, 2); return name
def got(name): return D.items(m[name], {})
# ---- the camera
def camera(eye, look):
    f = look - eye; f /= np.linalg.norm(f); r = np.cross(f, (0, 1.0, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); return eye, r, u, f
def ground(cam, fires, pool):
    """sky above, the tower's flagstones below"""
    eye, r, u, f = cam; d = r * PX[..., None] + u * PY[..., None] + f
    t = np.clip(d[..., 1] * 2.2 + .1, 0, 1)[..., None]; im = np.array((34, 26, 40.0)) * (1 - t) + np.array((8, 8, 18.0)) * t
    stars = (np.mod(np.sin(np.floor(d[..., 0] / d[..., 2] * 260) * 12.9898 + np.floor(d[..., 1] / d[..., 2] * 260) * 78.233) * 43758.5453, 1) > .9975) & (d[..., 1] > .08); im[stars] = (190, 190, 210)
    z = np.full(PX.shape, 1e9); k = np.where(d[..., 1] < -1e-4, -eye[1] / np.minimum(d[..., 1], -1e-4), -1)
    P_ = eye + d * k[..., None]; on = (k > 0) & (np.hypot(P_[..., 0], P_[..., 2]) < 150)
    q = P_[on] / 11.0; bx, bz = np.floor(q[:, 0] + .5 * (np.floor(q[:, 2]) % 2)), np.floor(q[:, 2])
    tone = np.mod(np.sin(bx * 12.9898 + bz * 78.233) * 43758.5453, 1); grain = np.mod(np.sin(np.floor(q[:, 0] * 11) * 3.1 + np.floor(q[:, 2] * 11) * 7.7) * 9631.7, 1)
    seam = (np.mod(q[:, 0] + .5 * (np.floor(q[:, 2]) % 2), 1) < .07) | (np.mod(q[:, 2], 1) < .07)
    col = np.array((74, 70, 68.0)) * (.8 + .3 * tone + .14 * grain)[:, None]; col[seam] *= .55
    warm = sum((np.exp(-((P_[on][:, 0] - a) ** 2 + (P_[on][:, 2] - b) ** 2) / 700.0) * s for a, b, s in fires), np.zeros(len(q)))
    col = col * (.62 + warm[:, None] * np.array((1.5, .72, .22)))
    if pool[1] > 0:
        dist = np.hypot(P_[on][:, 0] - pool[0][0], P_[on][:, 2] - pool[0][1]) + 2.5 * np.sin(np.arctan2(P_[on][:, 2], P_[on][:, 0]) * 7 + pool[2])
        a_ = np.clip((pool[1] - dist) / 3, 0, 1)[:, None]; col = col * (1 - a_) + np.array((7, 3, 14.0)) * a_
    im[on] = col; z[on] = k[on]; return im, z, d
def draw3(im, z, d, cam, items_, fires):
    eye, r, u, f = cam; sun = np.array((-.45, .72, -.52))
    for R, t, cs in items_:
        for c in cs:
            a, s = c[0], c[1]; mid = R @ (a + s / 2) + t; rel = mid - eye; cz = rel @ f
            if cz < 6: continue
            glow = id(c[2]) in GLOW
            warm = 0 if glow else sum(math.exp(-((mid[0] - x) ** 2 + (mid[2] - y) ** 2) / 1100.0) * s_ for x, y, s_ in fires)
            for (ax, sg), (i, j, ni, nj, tex) in D.faces(c).items():
                n = R[:, ax] * (1 if sg else -1); o = a.copy(); o[ax] += s[ax] * sg; P0 = R @ o + t; den0 = n @ (P0 - eye)
                if den0 >= -1e-6: continue
                e1 = R[:, i] * s[i]; e2 = R[:, j] * s[j]; cor = np.array((P0, P0 + e1, P0 + e2, P0 + e1 + e2)) - eye; dz = cor @ f
                if not np.isfinite(dz).all() or dz.min() < 4: continue
                sx = W_ / 2 + FOC * (cor @ r) / dz; sy = H_F / 2 - FOC * (cor @ u) / dz
                x0, x1 = max(0, int(sx.min())), min(W_, int(sx.max()) + 2); y0, y1 = max(0, int(sy.min())), min(H_F, int(sy.max()) + 2)
                if x0 >= x1 or y0 >= y1: continue
                dd = d[y0:y1, x0:x1]; den = dd @ n; den[den == 0] = -1e-9; k = den0 / den
                h = eye - P0 + dd * k[..., None]; U = h @ e1 / (e1 @ e1); V = h @ e2 / (e2 @ e2)
                ok = (U >= -.004) & (U <= 1.004) & (V >= -.004) & (V <= 1.004) & (k > 0) & (k < z[y0:y1, x0:x1])
                if not ok.any(): continue
                col = tex[np.clip((U[ok] * ni).astype(int), 0, ni - 1), np.clip((V[ok] * nj).astype(int), 0, nj - 1)]
                seen = ~np.all(np.abs(col - np.array(NOT, float)) < 1, axis=-1) if np.ndim(NOT) else np.ones(len(col), bool)
                if not glow: col = col * (.56 + .42 * max(0, n @ sun) + .08 * max(0, n[1])) + warm * np.array((48, 20, 3.0))
                iy, ix = np.nonzero(ok); iy, ix = iy[seen] + y0, ix[seen] + x0; im[iy, ix] = col[seen]; z[iy, ix] = k[ok][seen]
# ---- moving whole groups of boxes about
def moved(items_, Q, u_): return [(Q @ R, Q @ t + u_, c) for R, t, c in items_]
def centre(it): R, t, c = it; return R @ (c[0][0] + c[0][1] / 2) + t
def morph(a_, b_, w):
    """each box of a_ travels to its twin in b_; w is one share or one per box"""
    w = np.broadcast_to(w, (len(a_),)); Ra = Rot.from_matrix(np.array([i[0] for i in a_])); Rb = Rot.from_matrix(np.array([i[0] for i in b_]))
    step = (Rb * Ra.inv()).as_rotvec(); Rm = (Rot.from_rotvec(step * w[:, None]) * Ra).as_matrix(); out = []
    for k_, (it, jt) in enumerate(zip(a_, b_)):
        c = it[2]; loc = c[0][0] + c[0][1] / 2; p = centre(it) * (1 - w[k_]) + centre(jt) * w[k_]; out.append((Rm[k_], p - Rm[k_] @ loc, c))
    return out
def heap(items_, seed, spread=15):
    """where each box lies once nothing holds it: flat on the stone"""
    g = np.random.default_rng(seed); out = []
    for it in items_:
        R, t, c = it; p = centre(it); flat = Rot.from_euler("y", g.uniform(0, 6.3)).as_matrix() @ Rot.from_euler("x", math.pi / 2).as_matrix(); loc = c[0][0] + c[0][1] / 2
        at = np.array((p[0] * .8 + g.uniform(-spread, spread), 1 + g.uniform(0, 3), p[2] * .6 + g.uniform(-spread * .7, spread * .7))); out.append((flat, at - flat @ loc, c))
    return out
# ---- what stands on the tower
def bolt(x, z_, y_end, seed, w=2.2):
    n = box("bolt", None); g = np.random.default_rng(seed); top = 190
    pts = [np.array((x + (g.uniform(-9, 9) if 0 < i < 9 else 0), top + (y_end - top) * i / 9, z_ + (g.uniform(-7, 7) if 0 < i < 9 else 0))) for i in range(10)]
    for a_, b_ in zip(pts, pts[1:]): seg(n, "dummy", a_, b_, w, w, WHITE)
    for i in (3, 6): seg(n, "dummy", pts[i], pts[i] + (g.uniform(-22, 22), -g.uniform(8, 18), g.uniform(-8, 8)), w * .45, w * .45, WHITE)
    return got(n)
LOG = Paint(lambda x, y, z: ramp(hexs("120d08", "1e160d", "2b2014", "382a1b"), np.clip(.5 + (smooth(x * 3, y * .35, z * 3, 1.6, 5) - .5) * 1.5, 0, .99)), 1)
STONE = mottled(hexs("2e2b2a", "454140", "5c5755", "716b68"), .5, .5, 3, 0, .6)
def still_things():
    n = box("post", None)
    for i in range(7): seg(n, "dummy", (0, i * 11, 17), (0, i * 11 + 11, 17), 11, 11, LOG)
    for i in range(24):
        a = i / 24 * 2 * math.pi; p = np.array((math.sin(a) * 150, 0, math.cos(a) * 150))
        if p[2] > -40: seg(n, "dummy", p, p + (0, 11 + 11 * (i % 2), 0), 16, 16, STONE)
    return got(n)
SCENE = still_things()
CAMP = ((-50, 24), (-24, 44), (24, 44), (50, 24))
def campfire(i, on, f):
    x, z_ = CAMP[i]; n = box("camp", None)
    for dz in (-3, 3): seg(n, "dummy", (x - 7, 1.4, z_ + dz), (x + 7, 1.4, z_ + dz), 2.8, 2.8, LOG)
    for dx in (-3, 3): seg(n, "dummy", (x + dx, 4, z_ - 7), (x + dx, 4, z_ + 7), 2.8, 2.8, LOG)
    if on:
        g = np.random.default_rng(f * 7 + i)
        for k in range(16):
            p = np.array((x + g.uniform(-4, 4), 4, z_ + g.uniform(-4, 4))); h = g.uniform(3, 13) * (1 - abs(p[0] - x) / 7); w = g.uniform(1.2, 2.6)
            seg(n, "dummy", p, p + (g.uniform(-1, 1), h, g.uniform(-1, 1)), w, w, FIRE[0 if h > 8 else 1 if h > 4 else 2])
    return got(n)
# ---- the skeleton: everything under the flesh, built from joints so it can hang anywhere
def skull_items():
    n = box("skull", None)
    for part, p, q, w, d, mat, r_ in list(SPEC):
        if part in ("head", "brow", "cheek", "muzzle", "jaw", "jawR", "jawL"): seg(n, part, p, q, w * .8, d * .8, bone_, r_)
        elif part in ("tooth", "hornR", "hornL"): seg(n, part, p, q, w, d, mat, r_)
    for s_ in (-1, 1):
        e = H + (2.85 * s_, 1.75 + .35 * s_, 0); seg(n, "socket", e + (0, 1.7, -3.9), e + (0, -1.7, -3.9), 3.5, 1.2, glow(hexs("000000", "060304"), 1))
        for a_, b_ in (((-2.1, 2), (2.1, 2.2)), ((-2.1, -2), (2.1, -1.9)), ((-2.1, 2), (-2, -2)), ((2.1, 2.2), (2.1, -1.9))): seg(n, "socket", e + (a_[0], a_[1], -4.6), e + (b_[0], b_[1], -4.6), 1.1, 1.3, bone_)
    return moved(got(n), TILT.T, H - TILT.T @ H)            # level again
SKULL = skull_items()
def skeleton(sh, el, wr, hip, kn, an, chest_at=(0, 40, 3), pelvis=(0, 27, 5), skull_at=(0, 45, -9), droop=(-20, 0, 8)):
    n = box("skel", None); P = lambda v: np.array(v, float)
    def bone(a_, b_, w):
        a_, b_ = P(a_), P(b_); seg(n, "dummy", a_, b_, w, w, bone_); 
        for p in (a_, b_): seg(n, "dummy", p + (0, w * .75, 0), p - (0, w * .75, 0), w * 1.5, w * 1.5, bone_, True)
    c, p0 = P(chest_at), P(pelvis)
    for i in range(8):
        a_ = p0 + (c + (0, 7, 0) - p0) * i / 8; b_ = p0 + (c + (0, 7, 0) - p0) * (i + .7) / 8; seg(n, "dummy", a_, b_, 2.6, 2.6, bone_, True)
    for s_ in (-1, 1):
        for i in range(5):
            y = -5.5 + i * 3; a_ = c + (s_ * .8, y, 3); mid = c + (s_ * (6.6 - abs(i - 2) * .5), y - 1.2, 0); end = c + (s_ * 1.6, y - 2.6, -4.6)
            seg(n, "dummy", a_, mid, 1.1, 1.1, bone_); seg(n, "dummy", mid, end, .9, .9, bone_)
        bone(p0 + (s_ * 1, -1, 0), p0 + (s_ * 4.6, 2.4, -.6), 1.8); seg(n, "dummy", c + (s_ * 1, 6, -2), P(sh[s_]), 1.2, 1.2, bone_)
        bone(sh[s_], el[s_], 1.7); bone(el[s_], wr[s_], 1.4)
        v = P(wr[s_]) - P(el[s_]); v /= np.linalg.norm(v)
        for i in range(4):
            off = np.array(((i - 1.5) * 1.3, 0, 0)); a_ = P(wr[s_]) + off * .6; b_ = a_ + v * 4.5 + off; seg(n, "dummy", a_, b_, .7, .7, bone_); seg(n, "dummy", b_, b_ + v * 3 + (0, 0, -1.6), .5, .5, bone_)
        bone(hip[s_], kn[s_], 2); bone(kn[s_], an[s_], 1.5)
        for i in (-1, 0, 1): seg(n, "dummy", P(an[s_]), P(an[s_]) + (i * 1.8, -3.4, -4), 1, 1, horn_)
    bone(c + (0, 7, -1), P(skull_at) + (0, 0, 4), 1.6)
    Q = rot(*droop); return got(n) + moved(SKULL, Q, P(skull_at) - Q @ (H + (0, 1.5, 0)))
both_ = lambda f: {-1: f(-1), 1: f(1)}
HANGING = skeleton(both_(lambda s: (s * 7.5, 47, 7)), both_(lambda s: (s * 12.5, 60, 8)), both_(lambda s: (s * 1.6, 72.5, 9)), both_(lambda s: (s * 4.4, 25, 8)), both_(lambda s: (s * 6.4, 16, 2)), both_(lambda s: (s * 2.4, 7, 8)),
                   chest_at=(0, 40, 8), pelvis=(0, 27, 9), skull_at=(1, 48, -1), droop=(-28, 0, 12))
def pin():
    """the broken hilt, driven through both wrists into the wood, its chain hanging"""
    n = box("pin", None); at = np.array((0, 72.5, 9.0))
    seg(n, "dummy", at + (0, 0, 5), at + (0, 0, -3), 3, 1.2, STEEL); seg(n, "dummy", at + (-5.5, 0, -3.5), at + (5.5, 0, -3.5), 2, 2, GOLD)
    seg(n, "dummy", at + (0, 0, -4), at + (0, .4, -10), 1.8, 1.8, GRIP); seg(n, "dummy", at + (0, .4, -10), at + (0, .5, -12.6), 2.8, 2.8, GOLD)
    links(n, [at + (0, -1, -11.5), at + (9, -5, -9), at + (16, -20, -4), at + (15, -40, -2)])
    return got(n)
PIN = pin()
def eye(a_):
    n = box("eye", None); Q = rot(-28, 0, 12); at = np.array((1, 48, -1.0)); p = at + Q @ (np.array((-2.85, -.1, -5.2)))
    seg(n, "dummy", p + (0, 1.25 * a_, 0), p - (0, 1.25 * a_, 0), 2.6 * a_, .7, EYE); seg(n, "dummy", p + (0, .45, -.45), p - (0, .45, -.45), .9, .4, HOT); return got(n)
# ---- the acting
def pose_at(seq, i): return seq[max(0, min(len(seq) - 1, i))]
def act(p, cubes=None, at=(0, 0, 0), turn=0):
    body = rig(p, cubes); Q = rot(0, turn, 0); return moved(body, Q, np.array(at, float) - Q @ np.array((0, 0, 3.0)) + np.array((0, 0, 3.0)))
def overhead(s, x, y, z): return tuple(np.array((s * x, y, z), float) - ARM[s][-1])
def break_free():
    up = dict(plant=1, y=14, lean=-8, chest=-6, head=-18, hr=overhead(-1, 1.5, 72, 9), hl=overhead(1, 1.5, 72, 9), fr=(3, 8, 4), fl=(-3, 8, 4), jaw=4)
    wrench = {**up, "twist": 34, "chest": 18, "head": 26, "jaw": 46, "y": 10, "fr": (5, 14, -6), "fl": (-2, 4, 6), "tilt": 22}
    wrench2 = {**up, "twist": -38, "chest": -22, "head": 34, "jaw": 50, "y": 17, "fr": (0, 3, 8), "fl": (-6, 17, -8), "tilt": -24}
    rip = dict(plant=1, y=6, fwd=10, lean=26, chest=24, head=34, jaw=50, hr=overhead(-1, 30, 44, -10), hl=overhead(1, 30, 44, -10), fr=(-4, 12, -6), fl=(4, 8, -4))
    land = dict(y=-12, fwd=17, lean=36, chest=24, head=-6, jaw=20, hr=(-8, -2, -12), hl=(8, -8, -8), fr=(-6, 0, -12), fl=(6, 0, -8))
    return flow([(0, up), (4, wrench), (8, wrench2), (11, wrench), (14, up), (17, rip), (21, land), (27, {**land, "y": -9, "head": 12, "jaw": 40, "tilt": 18}), (35, dict(fwd=17, fr=(0, 0, -17), fl=(0, 0, -17)))], lag=dict(hr=.4, hl=.6, head=.6))
FREE = break_free()
IDLE = idle()
BURST = attack(K(y=-9, lean=30, chest=28, head=-30, hr=(10, 10, -6), hl=(-10, 6, -4), jaw=2, breath=-1.5),
               K(y=2, lean=-20, chest=-30, head=46, jaw=46, hr=(-24, 24, 2), hl=(22, 18, 6), breath=3, fr=(-4, 0, 0), fl=(4, 0, 0), sway=5),
               K(y=0, lean=-24, chest=-34, head=52, tilt=10, jaw=40, hr=(-26, 18, 6), hl=(24, 12, 10), breath=2, fr=(-4, 0, 0), fl=(4, 0, 0)))
# the run: a lopsided gallop. Each stride says which arms take the ground.
PERIOD = 11
STRIDES = ((1, 1), (1, 0), (1, 1), (0, 1), (1, 0), (1, 0), (1, 1), (0, 1), (1, 1), (1, 0), (1, 1))
def gait(i):
    k = min(i // PERIOD, len(STRIDES) - 1); u = (i % PERIOD) / PERIOD; a = u * 2 * math.pi
    def step(v, front, back, high, down=.5):
        v %= 1
        if v < down: return front + (back - front) * v / down, 0.0
        w = (v - down) / (1 - down); return back + (front - back) * w * w * (3 - 2 * w), high * math.sin(math.pi * w)
    hands = {}
    for s, lead, use in ((-1, 0.0, STRIDES[k][0]), (1, .18, STRIDES[k][1])):
        if use: z_, y_ = step(u + .55 + lead, -34, 2, 22); hands[s] = tuple(np.array((s * (12 if sum(STRIDES[k]) > 1 else 6), 11 + y_, z_)) - ARM[s][-1])
        else:   hands[s] = tuple(np.array((s * 22, 36 + 7 * math.sin(a + s), 6 + 8 * math.cos(a))) - ARM[s][-1])    # flung back, trailing
    fr, fl = step(u, -14, 16, 14), step(u + .16, -10, 18, 12)
    lop = STRIDES[k][1] - STRIDES[k][0]
    return K(plant=1, hr=hands[-1], hl=hands[1], fr=(-2, fr[1], fr[0]), fl=(2, fl[1], fl[0]), y=-6 + 6 * math.sin(a - .7), lean=22 + 12 * math.sin(a + .9), chest=8 + 16 * math.sin(a + .4), head=18 - 12 * math.sin(a + .9),
             roll=9 * lop, twist=-20 * lop + 6 * math.sin(a), tilt=-12 * lop, jaw=18 + 12 * math.sin(2 * a), phase=a * 2, sway=5 * math.sin(a - 1.4))
def mixp(a_, b_, w): return mix(a_, b_, min(1, max(0, w)))
def smoothed(i):
    """neighbouring strides run into each other"""
    p, q, r_ = gait(max(0, i - 1)), gait(i), gait(i + 1); return {k_: (tuple((x + 2 * y + z) / 4 for x, y, z in zip(p[k_], q[k_], r_[k_])) if isinstance(q[k_], tuple) else q[k_]) for k_ in q}
def track(u):
    """the run's path on the roof: out to the left, round the back of the post, past the right, and at the player"""
    pts = np.array(((0, -16), (-42, -20), (-66, 22), (-30, 66), (30, 66), (66, 24), (42, -28), (6, -44), (0, -14)), float)
    s = u * (len(pts) - 1); i = min(int(s), len(pts) - 2); t = s - i; p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
    return .5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
TURN_SIGN = 1 if (rot(0, 90, 0) @ (0, 0, -1))[0] > 0 else -1
def heading(v): return TURN_SIGN * math.degrees(math.atan2(v[0], -v[1]))
RUN = 110
# phase 3 and 4, as drawn
AHEAD = np.array((0, 0, -20.0))        # the later acts play in front of the post
THREE = moved(items("three"), np.eye(3), AHEAD)
HEAP3 = heap(THREE, 31)
y3 = np.array([centre(i)[1] for i in THREE])
FOUR = moved(items("four"), np.eye(3), AHEAD)
SHADE = lit(glow(hexs("010002", "05030a", "0b0614", "150a24", "2a1246"), 51))
def shadow_mass(f, height, fat):
    n = box("mass", None); g = np.random.default_rng(1234)
    for k in range(420):
        h = g.uniform(0, 1); a = g.uniform(0, 6.3) + f * .22 * (1 + h); rad = g.uniform(0, 1) ** .5 * fat * (1.15 - .5 * h + .25 * math.sin(h * 9 + f * .3))
        p = np.array((math.cos(a) * rad, h * height, 3 + math.sin(a) * rad * .7)) + AHEAD; w = g.uniform(2, 5.5) * (1.15 - .5 * h)
        seg(n, "dummy", p, p + (math.sin(a) * 2, g.uniform(3, 9), -math.cos(a) * 2), w, w, SHADE)
    return got(n) if height > 1 else []
def tethers(grow, bob=0.0, items_bob=True):
    n = box("tether", None)
    for k, (name, j, along, w_) in enumerate(GRIPS):
        j = np.array(j, float) + (0, LIFT + bob, 0) + AHEAD; u_ = np.array(along, float); u_ /= np.linalg.norm(u_); g_ = min(1, max(0, grow * 1.6 - k * .1))
        if g_ <= 0: continue
        foot = np.array((j[0], 0, j[2])); tip = foot + (j - foot) * g_ + np.array((math.sin(grow * 17 + k) * 5 * (1 - g_), 0, 0))
        seg(n, "dummy", foot, foot + (tip - foot) * .45, 1.4, 1.4, STILT); seg(n, "dummy", foot + (tip - foot) * .45, tip, .9, .9, STILT)
        seg(n, "dummy", foot + (0, 1.6, 0), foot, 3, 3, DARKEST)
        if g_ >= 1:
            seg(n, "dummy", j - u_ * 1.3, j + u_ * 1.3, w_, w_, STILT)
            for o in (-1.9, 1.9): seg(n, "dummy", j + u_ * (o - .35), j + u_ * (o + .35), w_ * .82, w_ * .82, DARKEST)
        else: seg(n, "dummy", tip, tip + (0, 2.4, 0), 2.4, 2.4, STILT)
    return got(n)
def ease_(a_, b_, f): q = min(1, max(0, (f - a_) / (b_ - a_))); return q * q * (3 - 2 * q)
# ---- the script
STRIKES = (40, 62, 84, 106); EYE_AT = 134; SMITE = 180; FREE_AT = 186; IDLE_AT = 222; BURST_AT = 258; RUN_AT = 294
BREAK_AT = RUN_AT + RUN; POOL_AT = BREAK_AT + 28; GRAB_AT = POOL_AT + 14; RISE_AT = GRAB_AT + 16; IDLE3_AT = RISE_AT + 30; CRUMBLE_AT = IDLE3_AT + 52; MASS_AT = CRUMBLE_AT + 20; FALL_AT = MASS_AT + 42; FOUR_AT = FALL_AT + 30; END = FOUR_AT + 60
def scene(f):
    bodies, extra, fires, flash, shake, pool = [], [], [], 0.0, 0.0, ((0, -17), 0, f * .15)
    look = np.array((0, 40, 0.0)); eye_ = np.array((math.sin(f * .045) * 1.2, 19 + math.sin(f * .08) * .35, -104.0))
    for i, t0 in enumerate(STRIKES):
        on = f >= t0 + 2; extra += campfire(i, on, f)
        if on: fires.append((*CAMP[i], .8 + .12 * math.sin(f * 1.7 + i) + .08 * math.sin(f * 4.1 + i * 3)))
        if t0 <= f < t0 + 4: extra += bolt(CAMP[i][0], CAMP[i][1], 4, t0 + f // 2); flash = max(flash, (.55, .3, .12, .05)[f - t0]); shake = 1.2 * (1 - (f - t0) / 4)
    if f < SMITE + 4:
        bodies = HANGING; extra += PIN
        if f > EYE_AT: extra += eye(ease_(EYE_AT, EYE_AT + 7, f))
        k = ease_(EYE_AT, SMITE, f); eye_ = eye_ + (0, 0, 24 * k); look = look + (0, 8 * k, 0)              # drawn closer
    if SMITE <= f < SMITE + 14:
        extra += bolt(1, 4, 46, f, 4.5) if f < SMITE + 8 else []
        flash = max(flash, min(1, (f - SMITE) / 3 + .35) if f < FREE_AT + 1 else max(0, 1 - (f - FREE_AT) / 8)); shake = 2.6 * (1 - (f - SMITE) / 14)
    if SMITE + 4 <= f < IDLE_AT:
        bodies = act(pose_at(FREE, int((f - FREE_AT) * 1.0))); shake = max(shake, 2.2 * max(0, 1 - abs(f - FREE_AT - 21) / 5))
    elif IDLE_AT <= f < BURST_AT: bodies = act({**pose_at(IDLE, f - IDLE_AT), "fwd": 17, "fr": (0, 0, -17), "fl": (0, 0, -17)})
    elif BURST_AT <= f < RUN_AT:
        i = f - BURST_AT; p = {**BURST[i], "fwd": 17 + BURST[i]["fwd"]}; p["fr"] = (p["fr"][0], p["fr"][1], p["fr"][2] - 17); p["fl"] = (p["fl"][0], p["fl"][1], p["fl"][2] - 17)
        bodies = act(p, CUBES_2 if i >= 16 else None)
        if 13 <= i < 20: extra += bolt(2, -12, 58, f, 3); flash = max(flash, (.3, .5, .9, .6, .35, .18, .08)[i - 13]); shake = 2.4 * (1 - (i - 13) / 7)
        if 17 <= i <= 27:
            g = np.random.default_rng(3); n = box("gore", None); red = mottled(FLESH, .6, .6, 1); c_ = np.array((0, 42, -14.0)); age = i - 17
            for _ in range(80):
                v = g.normal(size=3); v /= np.linalg.norm(v); p_ = c_ + v * (8 + age * g.uniform(2, 4.5)) - (0, age * age * .28, 0)
                if p_[1] > 1: seg(n, "dummy", p_, p_ + v * 3, 1.3, 1.3, red)
            extra += got(n)
    elif RUN_AT <= f < BREAK_AT:
        i = f - RUN_AT; u = i / (RUN - 1); here, soon = track(u), track(min(1, u + .02)); v = soon - here if u < .97 else np.array((0, -1.0))
        w = ease_(0, 9, i) * (1 - ease_(RUN - 10, RUN - 1, i)); p = mixp(K(), smoothed(i), w)
        turn = heading(v) * w if abs(heading(v)) <= 180 else 0
        if i < 9: turn = heading(v) * ease_(0, 9, i)
        if i >= RUN - 10: turn = heading(track((RUN - 10) / (RUN - 1) + .02) - track((RUN - 10) / (RUN - 1))) * w
        pos = here * ease_(0, 6, i); bodies = act(p, CUBES_2, (pos[0], 0, pos[1]), turn)
        look = np.array((pos[0] * .8, 32, pos[1] * .5)); shake = .8 * max(0, math.cos(i / PERIOD * 2 * math.pi + .6)) * w
    elif BREAK_AT <= f < POOL_AT + 6:
        start = act({**K(), "y": -3}, CUBES_2, (0, 0, -20)); i = f - BREAK_AT; look = np.array((0, 30, -5.0))
        if i < 10: bodies = moved(start, rot(0, 0, math.sin(i * 2.6) * i * .5), np.array((math.sin(i * 3.1) * i * .25, -i * .2, 0)))
        else:
            down = heap(start, 17); h_ = np.array([centre(x_)[1] for x_ in start]); w = np.clip(((i - 10) / 15 - (1 - h_ / 75) * .25), 0, 1) ** 2
            bodies = morph(start, down, w); shake = 2.5 * max(0, 1 - abs(i - 24) / 6)
            if i >= 26: bodies = down
    if f >= POOL_AT: pool = ((0, -17), 40 * ease_(POOL_AT, POOL_AT + 18, f) * (1 - ease_(FOUR_AT, FOUR_AT + 30, f)), f * .15)
    if POOL_AT + 6 <= f < RISE_AT + 30:
        # the fallen flesh sinks into the pool while the bones stir
        down = heap(act({**K(), "y": -3}, CUBES_2, (0, 0, -20)), 17); sink = ease_(POOL_AT + 6, GRAB_AT + 10, f)
        flesh = [(R, t - (0, sink * 6, 0), c) for R, t, c in down] if sink < 1 else []
        w = np.clip((f - RISE_AT) / 24 - (y3.max() - y3) / (y3.max() - y3.min()) * .2 + .0, 0, 1); w = w * w * (3 - 2 * w)
        bodies = flesh + morph(HEAP3, THREE, w); look = np.array((0, 26 + 14 * ease_(RISE_AT, RISE_AT + 24, f), 0.0))
        if f >= GRAB_AT: extra += tethers(ease_(GRAB_AT, RISE_AT + 24, f) if f >= RISE_AT else .5 * ease_(GRAB_AT, RISE_AT, f))
    elif IDLE3_AT <= f < CRUMBLE_AT:
        a = (f - IDLE3_AT) / 26 * 2 * math.pi; bob = 2.2 * math.sin(a); Q = rot(2 * math.sin(a - .7), 3.5 * math.sin(a * .5), 2.5 * math.sin(a * .5 + 1)); piv = np.array((0, 45, -16.0))
        jerk = 1 if (f - IDLE3_AT) in (30, 31, 33) else 0
        bodies = moved(THREE, Q, piv - Q @ piv + (0, bob + jerk * 2.5, 0)); extra += tethers(1, bob + jerk * 2.5)
    elif CRUMBLE_AT <= f < MASS_AT + 18:
        i = f - CRUMBLE_AT; w = np.clip(i / 16 - (y3.max() - y3) / (y3.max() - y3.min()) * .15, 0, 1) ** 2
        bodies = morph(THREE, HEAP3, w); extra += tethers(1 - ease_(CRUMBLE_AT, CRUMBLE_AT + 10, f)) if i < 10 else []; shake = 1.5 * max(0, 1 - abs(i - 14) / 6)
    if MASS_AT <= f < FOUR_AT:
        rise = ease_(MASS_AT, MASS_AT + 34, f); fall = ease_(FALL_AT, FOUR_AT, f); height = 92 * rise * (1 - fall)
        extra += shadow_mass(f, height, 10 + 16 * rise * (1 - .5 * fall))
        look = np.array((0, 26 + 22 * rise * (1 - .6 * fall), 0.0)); shake = max(shake, .9 * rise * (1 - fall))
        if f >= FALL_AT: bodies = [it for it in FOUR if centre(it)[1] > height - 2]            # uncovered from the horns down
    if f >= FOUR_AT:
        a = (f - FOUR_AT) / 30 * 2 * math.pi; roar = ease_(FOUR_AT + 18, FOUR_AT + 26, f) * (1 - ease_(FOUR_AT + 46, FOUR_AT + 56, f))
        piv = np.array((0, 26, -16.0)); Q = rot(-2.5 * math.sin(a) + 9 * roar, 0, 0); bodies = []
        for it in FOUR:
            p_ = centre(it); up = min(1, max(0, (p_[1] - 24) / 26)); Q_ = Rot.from_matrix(Q).as_rotvec() * up; Q_ = Rot.from_rotvec(Q_).as_matrix()
            bodies.append((Q_ @ it[0], Q_ @ it[1] + piv - Q_ @ piv + (0, up * (math.sin(a) * .9 + roar * 2), 0), it[2]))
        look = np.array((0, 42, 0.0)); eye_ = eye_ + (0, 0, 10 * ease_(FOUR_AT, END, f)); shake = 1.6 * roar
    if shake:
        g = np.random.default_rng(f); look = look + g.uniform(-shake, shake, 3)
    return SCENE + extra + bodies, camera(eye_, look), fires, pool, flash
LOOK_PREV = {}
def shoot(f):
    stuff, cam, fires, pool, flash = scene(f)
    im, z, d = ground(cam, fires, pool); draw3(im, z, d, cam, stuff, fires)
    if EYE_AT < f < SMITE:                                                   # the stare bleeds light
        eye_, r_, u_, fw = cam; p = np.array((1, 48, -1.0)) + rot(-28, 0, 12) @ np.array((-2.85, -.1, -5.6)) - eye_; cz = p @ fw
        dx = np.arange(W_) - (W_ / 2 + FOC * (p @ r_) / cz); dy = np.arange(H_F)[:, None] - (H_F / 2 - FOC * (p @ u_) / cz)
        pulse = ease_(EYE_AT, EYE_AT + 10, f) * (.8 + .2 * math.sin(f * .35))
        im = im + (np.exp(-(dx * dx + dy * dy) / 90.0) * 190 * pulse + np.exp(-(dx * dx + dy * dy) / 900.0) * 55 * pulse)[..., None] * np.array((1, .72, .12))
    if flash: im = im * (1 - flash) + np.array((238, 242, 255.0)) * flash
    Image.fromarray(np.clip(np.nan_to_num(im), 0, 255).astype("uint8")).save(SHOTS / f"{f:04d}.png")
for f in (range(ARGS[0], min(ARGS[1], END)) if len(ARGS) == 2 else ARGS): shoot(f)
