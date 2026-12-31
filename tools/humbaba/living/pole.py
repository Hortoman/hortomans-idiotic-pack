"""THE BEGINNING, as he acted it himself (video, 2026-12-31, lying on a terrace: the ground is the post). He hangs by the crossed wrists; wakes; knees up, legs over his head, and squats on the post ABOVE his own nailed hands, belly to the wood, face down. He strains. One hand tears loose: the elbow flies up, the forearm dangles, the head comes round and looks at you. Then the other. Then backwards up the post like a spider that will not turn its back, over the edge, and squats on top: `rise` (body 0).
There the bare bones stand up, throw the arms out and hold still for half a second (still `rise`). In ONE tick the bolt strikes, he has flesh and the roar breaks out of him: `descend` (body 1) begins there; he roars, coils, and jumps on you.
python3 pole.py [rise|descend] [picture ...]  -> /tmp/pole.png
World as in gibbet.py: the post stands at z 11.9 .. 22.2, he looks towards -z. One block is 10.32 units."""
from limbs import *
import gibbet as GB, fight as FI
BL = 16 / 1.55; TALL = 21; TOP = TALL * BL; FR = GB.AXIS - BL / 2; N_RISE, N_DOWN = 266, 124; STRUCK = 20; EYE = V(0, 18, -150)
LEAP, LANDS = 66, 88          # counted from the moment he stands up; the clip of body 1 begins at STRUCK
nz = lambda v: V(*v) / max(1e-9, np.linalg.norm(v)); sm = lambda x: x * x * (3 - 2 * x)
def track(keys, i, P):
    """keys (picture, f(P) -> tuple of vectors): eases from one to the next"""
    if i <= keys[0][0]: return keys[0][1](P)
    if i >= keys[-1][0]: return keys[-1][1](P)
    k = max(j for j, (t, _) in enumerate(keys) if t <= i); (a, fa), (b, fb) = keys[k], keys[k + 1]; w = sm((i - a) / (b - a)); return tuple(x * (1 - w) + y * w for x, y in zip(fa(P), fb(P)))
def leg(M, P, n, ankle, up, toe, knee):
    """a foot on any surface: up out of the surface, toe where it points"""
    y = nz(up); d = nz(V(*toe) - y * (y @ V(*toe))); R = np.stack((np.cross(y, -d), y, -d), 1); hock = V(*ankle) + R @ M.meta0[n]; e = P.limb(("thigh" + n, "shin" + n), hock, nz(knee)); d_ = V(*ankle) - e; P.aim("meta" + n, d_, np.cross(R @ V(1, 0, 0), d_)); P.world("foot" + n, R)
    if hasattr(M.S.b, "get") and "heel" + n in M.S.b and hasattr(M.B, "tips"): b = "heel" + n; P.turn(b); P.aim(b, P.at("meta" + n, M.B.tips[n]) - P.seat(b), P.R["shin" + n] @ M.S[b]["F"][:, 2])
def facing_(d, up): d = nz(d); f = np.cross(V(*up), d); f = nz(f) if np.linalg.norm(f) > .05 else V(1, 0, 0); return np.stack((-f, np.cross(d, f), -d), 1) @ TILT.T
def number(keys, n, hz=2.4, z=.62): return spring(held_keys(keys, n), hz, z)
def step(a, b, t, dt, lift):
    """from one hold to the next: off, over, on. a, b: hold tuples"""
    m = tuple((x + y) / 2 for x, y in zip(a, b)); m = (m[0] + V(*lift), *m[1:]); return [(t, lambda P: a), (t + dt * .5, lambda P: m), (t + dt, lambda P: b)]
def climb(holds, start):
    """[(picture, ticks, hold)] after the hold `start`"""
    K = []; cur = start
    for t, dt, nx, lift in holds: K += step(cur, nx, t, dt, lift); cur = nx
    return K
foot_on = lambda s, y, out=0: (V(s * 6.4, y, FR + 1.5), V(s * 1, .1, -.55), V(-s * .15, -1, .35), V(s * 1.0, -.25, -.9))          # soles against the sides of the post, knees wide: a spider
foot_top = lambda s: (V(s * 4.6, TOP + 1.9, GB.AXIS + 2.2), V(0, 1, 0), V(s * .30, 0, -1), V(s * 1.0, .25, -.75))
hand_on = lambda s, y: (V(s * 6.2, y, FR - 2.6), V(-s * .30, -1, .22), V(s * .25, .12, -1), V(s * 1.0, .35, -.9))
hand_edge = lambda s, k=0: (V(s * 4.4, TOP + 2.8, FR - 2.2 + k), V(-s * .12, -1, .20), V(s * .15, .15, -1), V(s * 1.0, .55, -.25))
def pinned(n, turn_):
    """nailed through the wrist: all it can do is turn round the nail"""
    a0 = {"R": V(.30, .95, -.05), "L": V(-.34, .93, -.12)}[n]; s = SD[n]; return lambda P: (GB.WRIST[n], rz(-s * turn_) @ a0, V(0, .1, 1), V(s, -.1, -.5))
def rise(M):
    n = N_RISE; stance(M.phase); P0 = GB.hung(M, 0, 0); h0 = P0.H["hips"]; X0 = h0[0]
    w0, f0, hold, r1, l1, up_, over = 26, 40, 84, 112, 150, 182, 218
    H = number([(0, h0), (f0, h0), (f0 + 5, h0 + (0, -1.5, -3)), (f0 + 12, (1, h0[1] + 14, h0[2] - 16)), (f0 + 18, (1, 90, -26)), (f0 + 25, (1, 121, -33)), (f0 + 32, (.5, 143, -25)), (f0 + 40, (0, 153, -9)), (hold + 6, (0, 154, -11)), (hold + 9, (1, 160, -13)), (hold + 13, (0, 153, -10)), (hold + 17, (-2, 162, -14)), (hold + 21, (0, 153, -10)), (r1 - 2, (2, 164, -15)), (r1 + 3, (3, 158, -18)), (r1 + 30, (2, 156, -15)), (l1 - 4, (-1, 162, -14)), (l1 + 4, (-3, 157, -17)), (l1 + 16, (0, 152, -12)), (up_, (0, 152, -11)), (up_ + 10, (1, 163, -12)), (up_ + 20, (-1, 176, -12)), (up_ + 30, (1, 192, -12)), (over, (0, 205, -11)), (over + 9, (0, 221, -3)), (over + 19, (0, 233, 13)), (over + 28, (0, TOP + 16.5, 19)), (n, (0, TOP + 15.5, 19))], n, 2.8, .7)
    TH = number([(0, 7), (f0, 7), (f0 + 5, -4), (f0 + 12, 48), (f0 + 18, 100), (f0 + 25, 150), (f0 + 32, 190), (f0 + 40, 224), (r1, 224), (r1 + 6, 230), (l1, 224), (l1 + 6, 230), (l1 + 18, 220), (over - 6, 218), (over + 2, 236), (over + 10, 268), (over + 19, 312), (over + 28, 326), (n, 324)], n, 2.8, .72)[:, 0]
    TW = number([(0, (3, 4)), (f0 + 10, (0, 0)), (r1 - 2, (0, 0)), (r1 + 4, (-20, 12)), (r1 + 26, (-15, 9)), (l1 - 6, (0, 0)), (l1 + 4, (24, -12)), (l1 + 14, (6, 0)), (up_, (0, 0)), (up_ + 6, (7, 5)), (up_ + 14, (-8, -6)), (up_ + 22, (8, 6)), (up_ + 31, (-7, -5)), (over + 4, (0, 0)), (n, (0, 0))], n, 3.0, .5)                # hips: turned, leaning
    CU = number([(0, (5, 8)), (f0, (5, 8)), (f0 + 12, (-20, -16)), (f0 + 25, (-24, -20)), (f0 + 38, (-8, -6)), (hold + 4, (4, 8)), (hold + 9, (-12, -10)), (hold + 13, (4, 8)), (hold + 17, (-14, -12)), (hold + 21, (4, 8)), (r1 - 2, (-12, -10)), (r1 + 4, (6, 6)), (l1 - 3, (-8, -8)), (l1 + 4, (6, 6)), (up_, (2, 8)), (over + 4, (0, 6)), (over + 14, (-14, -6)), (over + 28, (-8, 4)), (n, (-8, 4))], n, 3.0, .6)                 # how far the back is rolled up
    FO = lambda s, a, up, toe, kn: (lambda P: (P.at("hips", M.S["hips"]["head"] + V(*a) * (s, 1, 1)), P.R["hips"] @ V(*up), P.R["hips"] @ V(s * toe[0], *toe[1:]), P.R["hips"] @ V(s * kn[0], *kn[1:])))          # a leg in the air: seen from his hips
    def dead(q): b = (P0.H["foot" + q].copy(), P0.R["foot" + q] @ V(0, 1, 0), P0.R["foot" + q] @ V(0, 0, -1), V(SD[q] * .35, 0, -1)); return lambda P: b
    def legs(q):
        s = SD[q]; d = 0 if q == "R" else 2                                      # never both at once
        air = [(f0 + 1, dead(q)), (f0 + 7 + d, FO(s, (6, -34, -12), (0, 1, .1), (0, -.4, -1), (.35, .3, -1))), (f0 + 13 + d, FO(s, (7, -16, -27), (0, .9, -.4), (0, -.6, -1), (.5, .5, -1))), (f0 + 19 + d, FO(s, (7, -12, -30), (0, .8, -.5), (0, -.4, -1), (.6, .5, -1))), (f0 + 26 + d, FO(s, (8, -26, -22), (0, 1, -.2), (0, -.5, -1), (.8, .3, -1)))]
        on = {"R": 160, "L": 166}[q]; a = foot_on(s, on); air += [(f0 + 34 + d, lambda P: a)]
        hs = {"R": [(up_ + 10, 6, foot_on(1 * s, 194), (s * 5, 0, -7)), (up_ + 29, 8, foot_top(s), (s * 7, 8, -6))], "L": [(up_, 6, foot_on(s, 181), (s * 5, 0, -7)), (up_ + 19, 6, foot_on(s, 201), (s * 5, 0, -7)), (up_ + 38, 8, foot_top(s), (s * 7, 8, -6))]}[q]
        return air + climb(hs, a)
    def hands(q):
        s = SD[q]; pin = [(0, pinned(q, 0)), (f0 + 14, pinned(q, 0)), (f0 + 22, pinned(q, 60)), (f0 + 30, pinned(q, 125)), (f0 + 38, pinned(q, 168))]; t = r1 if q == "R" else l1; g = hand_on(s, 121 if q == "R" else 126); sh = lambda P: P.seat("upper" + q)
        fling_ = lambda P: (sh(P) + V(s * 17, -6, -27), V(s * .5, .5, -.8), V(s * .3, 1, .3), V(s * .4, 1.0, -.7)); hang = lambda a: (lambda P: (sh(P) + V(s * (13 + a), -24, -19), V(s * .05 * a, -1, .05), V(s * .5, .1, -1), V(s * .5, 1.0, -.9)))
        end = t + (30 if q == "R" else 16); K = pin + [(t, pinned(q, 172)), (t + 4, fling_), (t + 9, hang(0))] + ([(t + 14, hang(4)), (t + 19, hang(-2)), (t + 23, hang(1))] if q == "R" else []) + [(end - 5, lambda P: (sh(P) + V(s * 14, -14, -22), V(-s * .1, -.8, .7), V(s * .2, .4, -1), V(s, .5, -.9))), (end, lambda P: g)]
        ed = hand_edge(s); hs = {"R": [(up_ + 5, 6, hand_on(s, 136), (s * 4, 0, -8)), (up_ + 24, 6, hand_on(s, 166), (s * 4, 0, -8)), (up_ + 40, 6, hand_on(s, 192), (s * 4, 0, -8)), (up_ + 52, 6, ed, (s * 5, 5, -8))], "L": [(up_ + 14, 6, hand_on(s, 150), (s * 4, 0, -8)), (up_ + 33, 6, hand_on(s, 180), (s * 4, 0, -8)), (up_ + 46, 7, ed, (s * 5, 5, -8))]}[q]
        return K + climb(hs, g)
    LG, HN = {q: legs(q) for q in "RL"}, {q: hands(q) for q in "RL"}; F = []
    def fingers(q, i):
        t = r1 if q == "R" else l1; e = t + (30 if q == "R" else 16); D = GB.DEAD if q == "R" else mixh(GB.DEAD, "limp", .35)
        if i < hold: return D
        if i < t: return mixh(D, "splay", .5 + .5 * math.sin(i * .9))            # the pain in them
        if i < e - 5: return mixh("splay", "limp", mj(i, t + 3, t + 9))
        return "hook" if i > e else mixh("limp", "splay", mj(i, e - 5, e))
    for i in range(n):
        if i < f0 - 6: F.append(GB.hung(M, i / 20, .92 * mj(i, 6, w0), EYE)); continue
        st = math.sin(i * 2.1) * (.9 if hold < i < r1 or r1 + 30 < i < l1 else .25)          # he shakes when he pulls
        P = Pose(M.S); P.root("hips", rx(TH[i]) @ ry(TW[i, 0]) @ rz(TW[i, 1] + st), H[i]); P.turn("spine", rx(CU[i, 0]) @ ry(TW[i, 0] * .4)); P.turn("chest", rx(CU[i, 1]) @ ry(TW[i, 0] * .8) @ rz(st)); ch = P.R["chest"]
        limp_ = ch @ rx(-34) @ rz(10 * math.sin(i * .13)); down = facing_(V(.15, -1, .10), V(0, 0, -1)) @ rz(8 * math.sin(i * .21)); see_ = lambda up, r: facing_(EYE - P.at("chest", M.S["head"]["head"]), up) @ TILT @ rz(r) @ TILT.T
        w = mj(i, f0 + 24, f0 + 38); R = between(limp_, down, w); w = mj(i, r1 + 12, r1 + 24) * (1 - .8 * mj(i, l1 - 12, l1 - 4)) + .8 * mj(i, l1 + 4, l1 + 12) * (i > l1 - 4); R = between(R, see_(V(0, -.2, -1) if i < over + 4 else V(0, 1, 0), 0) if i < over - 4 or i > over + 14 else between(see_(V(0, -.2, -1), 0), see_(V(0, 1, 0), 0), mj(i, over - 4, over + 14)), min(1.0, w)); tw = 26 * math.exp(-((i - r1 - 18) / 5) ** 2) - 20 * math.exp(-((i - up_ - 12) / 4) ** 2) + 18 * math.exp(-((i - up_ - 32) / 4) ** 2); P.blend(("neck1", "neck2", "head"), R @ TILT @ rz(tw) @ TILT.T)
        P.turn("jaw", TILT @ rx(8 + 10 * mj(i, r1 - 4, r1) * (1 - mj(i, r1 + 10, r1 + 20)) + 16 * mj(i, l1 - 3, l1) * (1 - mj(i, l1 + 8, l1 + 16)) + 2 * st) @ TILT.T); P.jaw = (0, 0); M.halves(P); P.turn("clavR", rz(-14 * mj(i, r1, r1 + 4) * (1 - mj(i, r1 + 24, r1 + 30)))); P.turn("clavL", rz(14 * mj(i, l1, l1 + 4) * (1 - mj(i, l1 + 10, l1 + 16))))
        for q in "RL": leg(M, P, q, *track(LG[q], i, P)); a = track(HN[q], i, P); M.arm(P, q, a[0], (nz(a[1]), nz(a[2])), fingers(q, i), nz(a[3]))
        if i < f0 + 4: P = FI.mixed(M, GB.hung(M, i / 20, .92, EYE), P, mj(i, f0 - 6, f0 + 4))
        F.append(P)
    F += descend(M, F[-1], F[-1], only=STRUCK); M.finish(F, False); ev = [(n + 3, "draws"), (n + 13, "hush"), (6, "eye"), (f0 + 8, "creak"), (f0 + 34, "grips"), (hold + 9, "strains"), (hold + 17, "strains"), (r1 - 2, "strains"), (r1, "rips"), (r1 + 30, "grips"), (l1 - 4, "strains"), (l1, "rips"), (l1 + 16, "grips")] + [(up_ + k, "grips") for k in (6, 11, 16, 20, 25, 30, 39, 46, 53, 58)] + [(n - 2, "on_top")]
    return F, dict(events=[dict(frame=a, what=b) for a, b in ev])
def descend(M, last, home=None, only=None):
    """last: where body 0 was in its last picture"""
    n = N_DOWN; stance(M.phase); home = home or CGidle(M); S0 = FI.carry(M, [last])[0]; hh = home.H["hips"]; fl = 2 * (TOP + 34 - 14) / 17 ** 2
    H = number([(0, last.H["hips"]), (4, (0, TOP + 13, 18)), (12, (0, TOP + 24, 17)), (18, (0, TOP + 26, 17)), (50, (0, TOP + 26, 17)), (56, (0, TOP + 12, 19)), (LEAP - 2, (0, TOP + 11, 19)), (LEAP, (0, TOP + 15, 16))], n, 3.0, .72)
    y0 = float(H[LEAP][1])
    def hip(i):
        if i <= LEAP: return H[i]
        if i <= LANDS: t = i - LEAP; T_ = LANDS - LEAP; v = 26.0 / 6; g_ = 2 * (y0 - 13 + v * T_) / T_ ** 2; return V(0, y0 + v * t - g_ * t * t / 2, 16 * (1 - t / T_) + hh[2] * t / T_)
        w = mj(i, LANDS + 6, n - 4); return V(hh[0] * w, 13 - 5 * math.sin(math.pi * min(1, (i - LANDS) / 7)) * (i < LANDS + 7) + (hh[1] - 13) * w, hh[2])
    TH = number([(0, -36), (4, -44), (12, 4), (50, 8), (56, -48), (LEAP - 1, -52), (LEAP + 4, -20), (LEAP + 11, -44), (LANDS - 3, -30), (LANDS + 2, -52), (n, -52)], n, 3.0, .7)[:, 0]; CU = number([(0, (-8, 4)), (12, (4, 6)), (17, (8, 12)), (21, (14, 22)), (50, (12, 20)), (56, (-10, -4)), (LEAP + 3, (10, 16)), (LANDS - 3, (-6, -8)), (LANDS + 2, (-6, 6)), (n, (-6, 4))], n, 3.0, .6); HD = number([(0, 0), (9, -10), (13, 14), (18, 26), (22, 96), (50, 90), (56, 0), (n, 0)], n, 3.4, .55)[:, 0]; JW = number([(0, 6), (9, 2), (18, 4), (21, 48), (50, 44), (55, 8), (LEAP + 1, 40), (LANDS - 1, 42), (LANDS + 3, 4), (n, 6)], n, 4.0, .6)[:, 0]
    F = []; up3 = V(0, 1, 0)
    def legs(q):
        s = SD[q]; t = lambda P: foot_top(s); hp = lambda a: (lambda P: P.at("hips", M.S["hips"]["head"] + V(*a) * (s, 1, 1))); air = lambda a, u, d, k: (lambda P: (hp(a)(P), P.R["hips"] @ V(*u), P.R["hips"] @ V(*d), V(s * k[0], *k[1:]))); g = (V(s * 13, 1.9, 6 if q == "R" else 1), up3, V(s * .2, 0, -1), V(s * .7, .6, -1)); return [(0, t), (LEAP + 1, t), (LEAP + 6, air((5, -38, 14), (0, 1, .5), (0, -1, -.6), (.3, -.2, -1))), (LEAP + 13, air((9, -24, -12) if q == "R" else (8, -32, 10), (0, 1, -.1), (0, -.5, -1), (.8, .3, -1))), (LANDS, lambda P: g), (n, lambda P: g)]
    def hands(q):
        s = SD[q]; sh = lambda P: P.seat("upper" + q); e = lambda P: hand_edge(s); wide = lambda a, u: (lambda P: (sh(P) + V(s * 31, 15 + a, -10 + u), V(s * .55, .8, -.35), V(s * .5, -.1, .9), V(s * .5, -.7, .5))); fore_ = lambda P: (sh(P) + V(s * 17, 15, -29), V(s * .2, .3, -1), V(0, 1, .3), V(s, .3, .5)); g = (V(s * 17, 3.4, -31), V(s * .15, -.45, -1), V(0, 1, -.4), V(s, .8, .4)); return [(0, e), (4, e), (12, wide(-5, 0)), (18, wide(-3, 2)), (22, wide(5, 4)), (29, wide(-2, -2)), (36, wide(4, 3)), (43, wide(-2, -1)), (50, wide(0, 0)), (56, e), (LEAP - 1, e), (LEAP + 5, wide(8, -10)), (LEAP + 13, wide(-6, -14)), (LANDS - 4, fore_), (LANDS, lambda P: g), (n, lambda P: g)]
    LG, HN = {q: legs(q) for q in "RL"}, {q: hands(q) for q in "RL"}
    for i in range(n):
        shake_ = math.sin(i * 2.4) * (.8 if 13 < i < 20 else 3 if 19 < i < 50 else 0); P = Pose(M.S); P.root("hips", rx(TH[i]) @ rz(shake_ * .4), hip(i)); P.turn("spine", rx(CU[i, 0])); P.turn("chest", rx(CU[i, 1]) @ ry(shake_)); at_ = EYE if i < LEAP + 8 else V(0, 14, -60); R = facing_(at_ - P.at("chest", M.S["head"]["head"]), up3); R = R @ TILT @ rx(HD[i]) @ ry(shake_ * 2) @ rz(-10 + shake_) @ TILT.T; P.blend(("neck1", "neck2", "head"), R); jw = float(JW[i]); P.turn("jaw", TILT @ rx(-jw) @ TILT.T); P.jaw = (15 * min(1, max(0, (jw + 5) / 9)) + max(0.0, (jw - 6) * .55), min(1, max(0, (jw + 5) / 9))); M.halves(P)
        for q in "RL": P.turn("clav" + q); leg(M, P, q, *track(LG[q], i, P)); a = track(HN[q], i, P); M.arm(P, q, a[0], (nz(a[1]), nz(a[2])), "splay" if 8 < i < 53 or LEAP < i < LANDS - 1 else "hook", nz(a[3]))
        if i < 5: P = FI.mixed(M, S0, P, mj(i, 0, 5))
        if i > LANDS + 8: P = FI.mixed(M, P, home, mj(i, LANDS + 8, n - 1))
        F.append(P)
        if only and i == only - 1: return F
    F = F[STRUCK:]; M.finish(F, False); T = np.array([-60.0 * min(1, max(0, (i - LEAP) / (LANDS - LEAP))) for i in range(STRUCK, n)])
    return F, T, dict(events=[dict(frame=1, what="roars"), dict(frame=LEAP - STRUCK, what="leaps"), dict(frame=LANDS - STRUCK, what="comes_down")])
def CGidle(M): import changes as CG; return CG.A_idle(M)
def draw(M, F, pics, yaw=90, W=300, H_=430, sc=2.6, near=None):
    from PIL import Image, ImageDraw; from mesh import Body
    B = Body(); a = GB.AXIS
    for k in range(TALL): GB.box(B, (0, (k + .5) * BL, a), (BL / 2,) * 3, lambda s, k=k: GB.bark(k * 7 + s) * (1, .86, .8, .9)[s], GB.rings(5) if k == TALL - 1 else None)
    out = []
    for i in pics: im = Image.fromarray(scene(M.B.quads, F[i].bones(), yaw=yaw, pitch=6, sc=sc, W=W, H=H_, at=V(0, F[i].H["hips"][1], 0) if near else V(0, 112, -6), floor=tiles(0) if "tiles" in globals() else None, ss=1, more=[(B.quads, {"post": (np.eye(3), np.zeros(3))})])); ImageDraw.Draw(im).text((4, 4), str(i), fill=(255, 255, 120)); out.append(np.array(im))
    return np.hstack(out)
if __name__ == "__main__":
    import engine as E; from PIL import Image
    what = sys.argv[1] if len(sys.argv) > 1 else "rise"; M0 = E.cast(0, True); F, x = rise(M0); M = M0; pics = [int(a) for a in sys.argv[2:]]
    if what == "descend": M = E.cast(1, True); F, _, x = descend(M, F[N_RISE - 1])
    print(len(F), "worst miss", {k: round(max(P.miss.get(k, 0) for P in F), 1) for k in ("foreR", "foreL", "shinR", "shinL")}, "late", {k: [i for i, P in enumerate(F) if P.miss.get(k, 0) > 1.5][:12] for k in ("foreR", "foreL", "shinR", "shinL")}); pics = pics or [round(j * (len(F) - 1) / 11) for j in range(12)]; r = [draw(M, F, pics[k:k + 6], y, near=True, H_=330, sc=3.2) for k in range(0, len(pics), 6) for y in (90, 205)]; w = max(a.shape[1] for a in r); Image.fromarray(np.vstack([np.pad(a, ((0, 0), (0, w - a.shape[1]), (0, 0))) for a in r])).save("/tmp/pole.png")
