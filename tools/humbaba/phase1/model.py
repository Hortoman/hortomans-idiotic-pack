"""Humbaba phase 1, three directions on one skeleton: A the hide, B the mask, C the famine. python3 model.py -> pictures/"""
from body import *
def wrong(p):
    """the wrung trunk of ../humbaba.py, unchanged: he said the posture is cool"""
    x, y, z = p; up = max(0, y - 25); x += 3.4 * math.sin(up / 7.2) - .6 * min(up, 4) * .3
    a = math.radians(max(-6, min(30, (y - 30) * 2.2))); x, z = x * math.cos(a) + (z - 4) * math.sin(a), 4 - x * math.sin(a) + (z - 4) * math.cos(a)
    return np.array((x, y - p[0] * .3 * min(1, max(0, (y - 34) / 6)), z))
TILT = rot(8, -14, 27)
SETS = {  # what sets the three apart, in numbers
    "A": dict(H=(2.5, 38.5, -13.5), size=1.0, jaw=0, limb=1.0, waist=1.0, hand=1.12),
    "B": dict(H=(2.5, 38.5, -13.5), size=1.06, jaw=-3, limb=1.06, waist=1.12, hand=1.12),
    "C": dict(H=(3.0, 38.5, -15.0), size=1.12, jaw=13, limb=.8, waist=.72, hand=1.38)}
# round two (2026-12-30): his pick was a mix. Body of C, bowels of B, eyes of A; D, E and F differ in what the bowels do
SETS |= {k: dict(H=(3.0, 38.5, -15.0), size=1.12, jaw=13, limb=.72, waist=.66, hand=1.36) for k in "DEFG"}
def joints(V):
    X = "C" if V in "DEFG" else V
    arms = {-1: [wrong((-7.8, 44, 0)), (-16, 40, 10), (-12.5, 10.5, -3)], 1: [wrong((7.8, 44, 0)), (13, 27, -4), (17.5, 22, 7), (10, 19, -12)]}
    legs = {-1: [(-3.4, 26, 4.5), (-11.5, 19.5, -2), (-3.5, 8.5, 8), (-8.5, 1.6, 2)], 1: [(3.4, 26, 4.5), (2.5, 15, -9), (8.5, 10, 2), (4.5, 1.6, -4)]}
    if X == "C":
        arms = {-1: [wrong((-8.4, 44, 0)), (-20, 46.5, 11), (-16.5, 12.5, -5)], 1: [wrong((8.4, 44, 0)), (16, 28, -3), (22, 25, 9), (13, 21, -15)]}
        legs = {-1: [(-3.4, 26, 4.5), (-13.5, 21, -4), (-4.5, 9, 9), (-10, 1.6, 1)], 1: [(3.4, 26, 4.5), (3.5, 16, -11), (9.5, 11, 3), (5.5, 1.6, -5)]}
    return tuple({s: [np.array(p, float) for p in J] for s, J in q.items()} for q in (arms, legs))
def build(V, fine=1.5):
    fine = fine if V == "G" else False
    X = "C" if V in "DEFG" else V; new = V in "DEFG"; G2 = V == "G"; VEINS[0] = 0.0 if G2 else 1.0; rd = dict(round_=True, k=1.05) if G2 else {}
    K = SETS[V]; b = Beast(V, fine); H = np.array(K["H"]); ARMS, LEGS = joints(V); up, front, lm = (0, 1, 0), (0, 0, -1), K["limb"]; hornm, teeth, claw_ = horn_mat(), tooth(), claw(); gutA, gutB, gutC = gut(.66), gut(.52), gut(.38)
    # ---- trunk: one tube from the hips to the skull
    neck0 = np.array((-2.5, 40, -7.)) if X != "C" else np.array((-3, 40.5, -8.)); skull = H + TILT @ (np.array((0, 2.4, 4.6)) * K["size"])
    path = [wrong((0, 24, 4)), wrong((0, 27.5, 5)), wrong((0, 32.5, 6.2)), wrong((0, 37, 5.2)), wrong((0, 41.5, 3.2)), wrong((0, 45, -.6)), wrong((0, 45.2, -5)), (neck0 * .4 + skull * .6) + (0, 2.4, 0), skull]
    k = K["waist"]; wid = [7, 9.6, 5.0 * k, 9.8, 12.8, 11.4, 7.4, 5.6, 5.8]; dep = [5, 6, 4.0 * k, 7.6, 9, 7.4, 6, 5, 5.2]
    side = [wrong(np.array((1, y, 4.))) - wrong(np.array((0, y, 4.))) for y in (24, 27.5, 32.5, 37, 41.5, 45, 45.5, 45, 45)]; tang = np.gradient(np.array(path, float), axis=0); Fs = [np.cross(q, t) for q, t in zip(side, tang)]; Fs = [f * (-1 if f[2] > 0 or (abs(f[2]) < .3 * np.linalg.norm(f) and f[1] > 0) else 1) for f in Fs]
    rib_k = {"A": 1.0, "B": .55, "C": 1.25}[X]
    def trunk(q):
        y = q.v * 1.0; cage = np.clip((y - .3) / .06, 0, 1) * np.clip((.62 - y) / .05, 0, 1); a = np.abs(q.th); x = np.mod((q.s + 2.4 * np.cos(q.th)) / 2.25, 1); r_ = np.where(x < .3, -.36, np.where(x < .42, .06, np.where(x < .74, .2, .02)))
        t = rib_k * cage * r_ * (a > .2) * (a < 2.75); t = t + .16 * bump(a, 0, .16) * cage - .12 * bump(a, .3, .12) * cage                     # ribs, breastbone
        t = t + .2 * bump(a, np.pi, .2) * np.sin(q.s * 2.9) - .16 * bump(a, 2.6, .25) + .1 * bump(a, 2.0, .3) * cage                                # spine and the furrow beside it
        hollow = bump(q.v, .245, .075); t = t - .2 * hollow * bump(a, .5, .8)
        if X == "B": w_ = np.sin(q.s * 1.15 + 2.2 * np.sin(q.th * 2.0)); t = t + np.clip((.33 - q.v) / .08, 0, 1) * (a < 2.2) * (.17 * w_ - .16 * (np.abs(w_) < .16))        # the bowels show through the belly
        return t + .1 * np.clip((q.v - .66) / .05, 0, 1) * np.cos(q.th * 7 + smooth(q.P, 3, 14) * 3)                                              # cords of the neck
    tr = lambda q: .55 * bump(np.abs(q.th), 1.2, .5) * bump(q.v, .3, .05)
    b.tube("chest", path, wid, skin(trunk, .6, flush=tr), dep, n=12, F=Fs, cross=[1] * 9 + [1, 0, 0], skip=(4, 5, 6) if V == "E" else ())
    sk_hi = skin(tone=.74, bruise=.2, vein=.1); knob = skin(folds(.5, .3, 5, .1), .72, flush=lambda q: .35 * np.ones(q.s.shape), vein=.1)
    if G2: knob = skin(lambda q: .12 * bump(q.th, 0, .6), .66, bruise=.2)
    # spine: what sticks out of a back with nothing on it
    fins = X == "C"
    for i, (y, z) in enumerate(((27, 8), (30, 8.6), (33, 8.9), (36, 9.2), (39, 9.4), (42, 8.6), (45, 6.6), (47.6, 2.4), (48.2, -2.6))):
        p = wrong((0, y, z)); g = i / 8; back = np.array((0, (.8 if X == "C" else .25) + .9 * g ** 2, 1 - .7 * g)); back /= np.linalg.norm(back)
        if fins: L_ = 4.4 + 4.2 * math.sin(math.pi * min(1, .15 + g * .9)); b.tube("spine", [p - back * 1.6, p + back * L_ * .3, p + back * L_ * .65 + (0, -.4, 0), p + back * L_ + (0, -1.4, 0)], [3.2, 1.7, .7, .1], mat(lambda q: over(skin(tone=.7)(q), shade(BONE_, .35 + .4 * smooth(q.P, 1.2, 44)), np.clip((q.v - .5) * 4, 0, 1) * .9)), [3.4, 2.4, 1.0, .1], F=up, n=2 if new else 3, one=True, k=1.3)
        else: b.tube("spine", [p + (0, 1.1, -.4), p + (0, -1.1, -.4)], 2.0 - .5 * (i < 3), sk_hi, 2.2, F=(0, 0, 1))
    for s in (-1, 1):
        S = lambda *p: wrong((s * p[0], p[1], p[2]))
        b.tube("blade", [S(2, 47, 3.6), S(4.4, 43.5, 6.6), S(3.4, 38.6, 8.4)], [2.0, 3.6, 1.6] if G2 else [2.4, 5.2, 1.8], skin(lambda q: .22 * bump(np.abs(q.th), 1.5, .5) - .12 * bump(q.th, 0, .7), .62), [1.4, 1.8, 1.2], F=(0, .3, 1), one=True)
        b.tube("collar", [S(.6, 43.6, -4.4), S(4, 45.4, -4.6), S(8, 45.4, -1.2)], [1.2, 1.1, 1.5], sk_hi, F=front)
        if not G2: b.tube("hip", [S(1.6, 25.2, .9), S(4.6, 28.4, 2.0), S(5.2, 30, 6)], [1.8, 2.0, 1.4], sk_hi, F=front)
        if X != "B" and V != "E":                                  # ribs that stand out for real, where the light catches them
            for i in range(4 if X == "A" else 5): y = 36.0 + i * 1.95; b.tube("rib", [S(1.4, y - .4, .7 - i * .95), S(4.9, y + .5, 1.2 - i * .95), S(6.0 - .2 * (i < 1), y + 1.8, 5.6 - i * .9)], [.7, .95, .7], sk_hi, F=front)
    # ---- arms
    for s, J in ARMS.items():
        a = "armR" if s < 0 else "armL"; N_ = len(J) - 1; red = lambda q: .8 * bump(q.v, 1, .1) + .5 * bump(q.v, 0, .08)
        b.tube(a, [J[0] + (-s * 2.6, .6, 0), J[0], J[0] + (J[1] - J[0]) * .32], np.array([4.4, 5.4, 4.0]) * (.84 if new else 1), skin(lambda q: .12 * np.cos(q.th * 5), .66, bruise=.3), F=up, cross=True, **rd)     # shoulder
        for n in range(N_):
            p, q_ = J[n], J[n + 1]; v = q_ - p; m_ = (p + q_) / 2; F = (0, 0, -1) if abs(v[1]) > abs(v[2]) else (0, 1, 0); last = n == N_ - 1; thick = (3.7 - .35 * n) * lm
            bend = np.array((s * .7, .2, .9 - n * .8)); prof = [1.0, 1.24, 1.02, .74, .92] if not last else [1.1, 1.3, .98, .66, .82]
            pts = [p, p + v * .24 + bend * .8, p + v * .5 + bend, p + v * .78 + bend * .5, q_]
            b.tube(a, pts, np.array(prof) * thick, skin(sinew(3 if n else 2, .2, .05, 1.05, .22, lines=.2), .6, flush=red, blood=0 if G2 else (.5 if new else .9) if last else 0, soot=(lambda q: np.clip((q.v - .5) * .7, 0, .3)) if G2 and last else None), np.array(prof) * thick * .92, n=4 if N_ == 2 or n == 0 else 3, F=F, cross=[1, 1, 0, 0] if N_ == 2 or n == 0 else [1, 1, 0], **rd)
            if n < N_ - 1:                                        # the elbow: a bare knob of bone pushing the skin
                d0, d1 = v / np.linalg.norm(v), (J[n + 2] - q_) / np.linalg.norm(J[n + 2] - q_); o = d0 - d1; o /= np.linalg.norm(o); tg = d0 + d1 + 1e-6; tg /= np.linalg.norm(tg)
                b.tube(a, [q_ - tg * 1.5 - o * .8, q_ - tg * .6 + o * .1, q_ + tg * .6 + o * .1, q_ + tg * 1.5 - o * .8] if G2 else [q_ - o * 1.4, q_ + o * (2.1 if X != "C" else 3.0)], [2.1, 2.7, 2.7, 2.0] if G2 else 2.9 * lm ** .5, knob, [2.1, 2.7, 2.7, 2.0] if G2 else 2.6 * lm ** .5, n=2 if G2 else 1, F=o if G2 else up if abs(o[1]) < .8 else front, cross=True, **rd)
        # ---- hands: broad, long, ending in hooks
        wr = J[-1]; hd = "handR" if s < 0 else "handL"; hs = K["hand"]; low = s < 0
        fw = np.array((0, -.92, -.38)) if low else np.array((-s * .12, -.72, -.68)); fw /= np.linalg.norm(fw); sd = np.array((1., 0, 0)); sd -= fw * (sd @ fw); sd /= np.linalg.norm(sd); bk = np.cross(sd, fw); bk = bk if bk[2] < 0 or bk[1] > .5 else -bk
        at = lambda a_, x, o=0.: wr + (fw * a_ + sd * x + bk * o) * hs
        tend = skin(lambda q: .2 * np.cos(q.l[..., 0] * 3.6) * (np.abs(q.th) < 1.4), .58, flush=lambda q: .5 * bump(q.v, 1, .2), blood=.9, vein=.6)
        if G2:
            tend = skin(lambda q: .13 * np.cos(q.l[..., 0] * 2.6) * (np.abs(q.th) < 1.2) * np.clip(q.v * 3, 0, 1), .62, soot=lambda q: .18 + .4 * q.v, blood=.45, vein=0, bruise=0)
        b.tube(hd, [at(-.8, 0), at(2.0, 0, .3), at(4.0, 0)], np.array([2.7, 4.6, 5.2]) * hs, tend, np.array([2.3, 2.3, 1.9]) * hs, F=bk, cross=[1, 0])
        fing = skin(lambda q: folds(.36, .05, 5, .2)(q) + folds(.7, .05, 5, .2)(q) + .12 * bump(np.abs(q.th), 0, .7), .56, flush=lambda q: .7 * bump(q.v, .34, .07) + .7 * bump(q.v, .68, .07), blood=1., vein=0)
        if G2:
            fing = skin(lambda q: .2 * bump(q.v, .0, .09) + .22 * bump(q.v, .5, .1) + .12 * bump(q.th, 0, .7), .62, soot=lambda q: .5 + .4 * q.v, blood=.55, vein=0, bruise=0)
        reach_ = 1.0 if low else 1.12
        for i in range(4):
            j = i - 1.5; L = (3.6, 5.0, 5.6, 4.4)[i if s > 0 else 3 - i] * reach_; r0 = 3.9 + (.35 if i in (1, 2) else 0)
            curl = (.9, .2) if low else (.9, -1.6)
            P = [at(r0 - .5, j * 1.32), at(r0 + L * .5, j * 1.72, curl[0]), at(r0 + L, j * 2.0, curl[1])]
            b.tube("finger" + a[-1], P, np.array([1.6, 1.25, 1.05] if G2 else [1.5, 1.2, 1.05]) * hs, fing, F=bk, n=2 if X != "B" else 2)
            e = P[-1]; b.tube("finger" + a[-1], [e - fw * .3, e + (fw * 1.7 - bk * .7 + sd * j * .15) * hs, e + (fw * 2.9 - bk * 2.4 + sd * j * .1) * hs], np.array([1.05, .8, .28]) * hs, claw_, F=bk)
        T_ = [at(1.0, -s * 2.0), at(2.8, -s * 3.9, -.6), at(5.4, -s * 4.3, -1.5)]; b.tube("thumb" + a[-1], T_, np.array([1.6, 1.3, 1.0]) * hs, fing, F=bk); b.tube("thumb" + a[-1], [T_[-1], T_[-1] + (fw * 2.4 - bk * 1.3 + sd * s * .5) * hs], np.array([.9, .4]) * hs, claw_, n=1, F=bk)
    # ---- legs
    for s, (hp_, kn, hk, ft) in LEGS.items():
        a = "legR" if s < 0 else "legL"; v = kn - hp_; w_ = hk - kn
        b.tube(a, [hp_ + (-s * .8, .8, 0), hp_ + v * .3 + (s * .9, .8, -.4), hp_ + v * .65 + (s * .4, .4, -.6), kn], np.array([4.8, 5.4, 4.2, 3.4]) * lm, skin(sinew(3, .2, 0, 1, .06, lines=.2), .6, flush=lambda q: .4 * bump(q.v, 1, .12)), np.array([5, 6.0, 4.6, 3.6]) * lm, n=3, F=(0, .6, -.8), cross=[1, 1, 0], **rd)
        d_ = v / np.linalg.norm(v) - w_ / np.linalg.norm(w_); d_ /= np.linalg.norm(d_); tg = v / np.linalg.norm(v) + w_ / np.linalg.norm(w_); tg /= np.linalg.norm(tg); b.tube(a, [kn - tg * 1.8 - d_ * .9, kn - tg * .7, kn + tg * .7, kn + tg * 1.8 - d_ * .9] if G2 else [kn - d_ * 1.2, kn + d_ * 1.9], [2.6, 3.3, 3.2, 2.3] if G2 else 3.3 * lm ** .5, knob, [2.6, 3.3, 3.2, 2.3] if G2 else 3.2 * lm ** .5, n=2 if G2 else 1, F=d_ if G2 else up if abs(d_[1]) < .8 else front, cross=True, **rd)
        b.tube(a, [kn, kn + w_ * .3 + (0, .1, 1.3), kn + w_ * .68 + (0, .2, .6), hk], np.array([2.9, 3.7, 2.2, 2.1]) * lm, skin(sinew(3, .2, .1, 1.1, .2, 0, .2), .6, flush=lambda q: .5 * bump(q.v, 1, .1)), np.array([3, 4.2, 2.5, 2.2]) * lm, n=3, F=front, cross=[1, 0, 0], **rd)
        b.tube(a, [hk + (0, 1.2, 1.3), hk, (hk + ft) / 2 + (0, .3, .2), ft + (0, .4, 0)], np.array([1.7, 2.5, 1.9, 2.6]) * (lm + 1) / 2, skin(sinew(2, .16, .1, 1.1, .1), .54), n=2, F=front, **rd)
        b.tube(a, [(ft[0], 1.9, ft[2] + 2.2), (ft[0] - s * .3, 1.7, ft[2] - .6), (ft[0] - s * .5, 1.2, ft[2] - 4)], [2.6, 3.9, 4.6], skin(lambda q: (.1 if G2 else .18) * np.cos(q.l[..., 0] * 3.8), .5, soot=(lambda q: .6 + 0 * q.v) if G2 else None), [2.8, 2.6, 1.7], F=up)
        for i in (-1, 0, 1): x = ft[0] - s * .5 + i * 1.6; b.tube("claw", [(x, 1.2, ft[2] - 3.6), (x + i * .8, 1.6, ft[2] - 6.2), (x + i * 1.0, .2, ft[2] - 8.4)], [1.5, 1.2, .35], claw_, F=up, n=1 if new else 2)
    # ---- head, drawn straight and then cocked with TILT
    z_ = K["size"]; hinge = np.array((0, -1.6, -.4)); drop = rot(-K["jaw"], 0, 0); h = lambda *p: H + TILT @ (np.array(p, float) * z_); jw = lambda *p: h(*(hinge + drop @ (np.array(p, float) - hinge))); inv = lambda P: (P - H) @ TILT / z_
    Hu, Hf = TILT @ np.array((0, 1., 0)), TILT @ np.array((0, 0, -1.)); eyes = [np.array((s * 3.35, 1.75 + .35 * s, -4.2)) for s in (-1, 1)]
    def face(P):
        """light and folds of the face, by place"""
        l = inv(P); x, y, z = l[..., 0], l[..., 1], l[..., 2]; ax = np.abs(x); t = 0 * x; soot = 0 * x
        for e in eyes: d_ = np.sqrt(((l - e) ** 2 * (1, 1.2, .5)).sum(-1)); soot = np.maximum(soot, np.clip(1.5 - d_ / 2.0, 0, 1)); t = t - .12 * (np.abs(np.sin(d_ * 2.6)) < .28) * (d_ > 2.2) * (d_ < 5.2) * (y < 2.2)
        t = t - .24 * bump(ax, 3.2, .9) * bump(z, -6.4, 1.8) * (y < .8) + .16 * bump(x, 0, .6) * (y > 0)                                  # sunk cheek, bridge of the nose
        t = t - .2 * (np.abs(np.sin(z * 1.75 + ax * .9)) < .24) * (z < -5) * (y > -1.2) * (ax > .5)                                      # the snarl folds the nose
        for s in (-1, 1): soot = np.maximum(soot, 1.2 * np.clip(1.3 - np.sqrt(((x - s * .75) / .55) ** 2 + ((y + .2) / .8) ** 2 + ((z + 10.4) / 1.0) ** 2), 0, 1))
        return t - .18 * bump(z, 1.5, 1.6) * bump(y, 2.4, 1.6) * (ax > 3), soot
    def head_skin(tone=.64, raw_=0., lip=1.):
        base = skin(None, tone, vein=.25, bruise=.35)
        def f(q): t, soot = face(q.P); c = base(q); c = np.where(t[..., None] < 0, c * (1 + t[..., None] * 1.5), c + (255 - c) * t[..., None] * .5); c = over(c, (30, 9, 10), soot * .95); l = inv(q.P); return over(c, (132, 36, 38), lip * np.clip((-.6 - l[..., 1]) * .8, 0, .75) * (l[..., 2] < -3) * (.5 + .6 * smooth(q.P, 1.5, 78)) + raw_ * smooth(q.P, 2, 77))   # raw lip
        return mat(f)
    hs_, dark_, gm = head_skin(), void(), gumflesh()
    if G2: hs_ = meat(-.12, .1)
    b.tube("head", [h(0, 2.2, 5.4), h(0, 3.0, 2.2), h(0, 2.7, -1.6), h(0, 1.7, -4.8), h(0, .5, -8), h(0, -.5, -11.2)], np.array([5.4, 8.2, 8.6, 4.4, 3.9, 3.2]) * z_, hs_, np.array([5.4, 7.2, 7.0, 5.4, 3.9, 2.6]) * z_, n=6, F=Hu, cross=[1, 1, 1, 1, 0, 0])
    for s in (-1, 1):
        o = .35 * s
        if new: b.tube("gut", [h(.5 * s, 2.7 + o, -7.0), h(3.2 * s, 4.1 + o, -6.4), h(5.9 * s, 4.7 + o, -3.4)], (np.array([1.2, 2.1, 1.5]) if G2 else np.array([1.7, 2.3, 2.0])) * z_, gut(.6), F=Hf)      # the lid is bowel too, heavy, slanting to the nose
        else: b.tube("brow", [h(.7 * s, 2.9 + o, -6.4), h(3.2 * s, 4.2 + o, -5.9), h(5.6 * s, 4.7 + o, -2.6)], np.array([1.5, 2.1, 1.5]) * z_, head_skin(.74), np.array([1.4, 1.9, 2.2]) * z_, F=Hf)          # the brow slants down to the nose
        b.tube("cheek", [h(4.6 * s, 1.0, .4), h(4.7 * s, -.4 + o, -2.6), h(2.9 * s, -.9, -6.0)], np.array([1.7, 1.8, 1.2]) * z_, hs_ if G2 else head_skin(.76), F=TILT @ np.array((s, 0, 0.)))
        e = np.array((s * 3.35, 1.75 + o, 0)); r_ = 2.9 if X != "C" or new else 2.5
        b.tube("socket", [h(*(e + (0, 1.7, -4.6))), h(*(e + (0, -1.7, -4.6)))], 3.5 * z_, dark_, 1.6 * z_, n=1, F=Hf, gap=0)
        b.tube("eye", [h(*(e + (0, r_ / 2, -5.7))), h(*(e + (0, -r_ / 2, -5.7)))], r_ * z_, pale_eye(r_ * z_, .36 if X != "C" or new else .27), .35, n=1, F=Hf, gap=0, solid=False)
    # mouth: gums peeled bare above, a mandible hanging below, threads of cheek between
    b.tube("gum", [h(*p) for p in ((-3.1, -1.5, -2.6), (-2.7, -1.9, -6.6), (-1.5, -2.2, -10.4), (0, -2.4, -11.4), (1.5, -2.2, -10.4), (2.7, -1.9, -6.6), (3.1, -1.5, -2.6))], 1.5 * z_, gm, 1.9 * z_, n=6, F=-Hu, one=True)
    b.tube("maw", [h(0, -1.2, -1.2), h(0, -4.2, -1.2), jw(0, -8, -3.4)], np.array([6, 6.2, 5.0]) * z_, dark_, 2.4 * z_, F=Hf)
    jaw_skin = skin(lambda q: .16 * bump(q.th, 0, .5) - .16 * (np.abs(np.sin(q.s * 1.5)) < .2) * (np.abs(q.th) > .6), .6, vein=.3, flush=lambda q: .9 * bump(np.abs(q.th), 0, .7) * np.clip((q.v - .15) * 9, 0, 1) * np.clip((.85 - q.v) * 9, 0, 1)); low = [(-4.3, -1.2, -.2), (-4.0, -7.4, -2.6), (-3.0, -10.3, -8.2), (-1.4, -10.5, -12.2), (0, -10.3, -13.0), (1.4, -10.5, -12.2), (3.0, -10.3, -8.2), (4.0, -7.4, -2.6), (4.3, -1.2, -.2)]
    b.tube("jaw", [jw(*p) for p in low], np.array([1.7, 2.0, 2.0, 2.0, 2.2, 2.0, 2.0, 2.0, 1.7]) * z_, jaw_skin, np.array([3.4, 3.4, 2.6, 2.4, 2.4, 2.4, 2.6, 3.4, 3.4]) * z_, n=8, F=[Hf, Hf, Hu, Hu, Hu, Hu, Hu, Hf, Hf], curve=False)
    b.tube("jaw", [jw(x * .8, y + 1.3, z + .5) for x, y, z in low[1:-1]], 1.35 * z_, gm, 1.5 * z_, n=6, F=Hu, curve=False, one=True)
    b.tube("jaw", [jw(0, -7.4, -2.4), jw(0, -10, -7), jw(0, -10.2, -11.4)], np.array([6.4, 5, 2.2]) * z_, gm, .9 * z_, F=Hu, one=True)                                                                                # floor of the mouth
    if X != "B": b.tube("jaw", [jw(.2, -6.4, -3), jw(.4, -8.6, -7), jw(1.0, -8.3, -11.2), jw(1.9, -10.8, -14.6), jw(2.2, -14.4 if X == "C" else -13.2, -14.8)], np.array([2.8, 2.6, 2.1, 1.6, .8]) * z_, gut(.5, .8), np.array([1.4, 1.3, 1.1, .9, .6]) * z_, F=Hu)      # a tongue too long for him
    def fang(at_, x, y, z, dx, dy, dz, w, two=False):
        part = "jaw" if at_ is jw else "tooth"
        a_, e_ = at_(x, y, z), at_(x + dx, y + dy, z + dz); w *= z_
        if two and G2: q_ = [a_ + (e_ - a_) * t + (at_(0, 0, -.8) - at_(0, 0, 0)) * math.sin(math.pi * t) for t in (0, .3, .55, .78, 1)]; b.tube(part, q_, [w * 1.05, w * 1.0, w * .84, w * .6, w * .25], teeth, F=Hf)
        elif two: m_ = a_ + (e_ - a_) * .55 + (at_(0, 0, -.35) - at_(0, 0, 0)); b.tube(part, [a_, m_, e_], [w, w * .85, w * .25], teeth, F=Hf)
        else: b.tube(part, [a_, e_], [w, w * .55], teeth, n=1, F=Hf)
    for s in (-1, 1):
        fang(h, 1.95 * s, -2.7, -10.0, .55 * s, -5.6 - .5 * s, -.7, 1.45, True); fang(jw, 2.6 * s, -9.2, -10.2, .5 * s, 5.4 + .5 * s, -.7, 1.35, True)
        for x, z, L in ((.55, -11.4, 1.9), (2.6, -8.0, 2.5), (2.8, -6.1, 1.5), (3.05, -4.3, 2.0)): fang(h, x * s, -2.5, z, .15 * s, -L, -.35, .82)
        for x, y, z, L in ((.6, -9.3, -12.7, 2.6), (1.55, -9.3, -12.2, 1.8), (2.95, -8.7, -7.4, 2.7), (3.25, -7.6, -5.2, 1.9)): fang(jw, x * s, y, z, .25 * s, L, -.6, .82)
    # horns: an antelope's, wound like a drill; the two do not match
    for s, turns, L in ((-1, 2.4, 23), (1, 2.15, 20)):
        L *= 1.12 if X == "C" else 1; base = H + np.array((s * 3.3, 5.0, 1.2)) * z_; ax = np.array((s * .55, .78, .30)); ax /= np.linalg.norm(ax); e1 = np.cross(ax, (0, 0, 1.)); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
        P = [TILT @ (base + ax * L * t + np.array((s * 2.5 * t * t, 0, 4.5 * t * t)) + (e1 * math.cos(s * t * turns * 2 * math.pi) + e2 * math.sin(s * t * turns * 2 * math.pi)) * 2.2 * math.sin(math.pi * min(1, t * 1.15)) - H) + H for t in np.linspace(0, 1, 15)]
        b.tube("hornR" if s < 0 else "hornL", P, [3.7 - 3.3 * (i / 14) ** .85 for i in range(15)], hornm, n=11 if new else 14, F=front, cross=[1] * 3 + [0] * 8 if new else [1] * 5 + [0] * 9)
        b.tube("head", [TILT @ (base - ax * 1.4 - H) + H, TILT @ (base + ax * .9 - H) + H], 4.6 * z_, head_skin(.6, .7), n=1, F=front, cross=True)     # skin torn where it breaks through
    # ---- entrails
    def rope(part, pts, w0, w1, g, n, tr=lambda *p: h(*p)): b.tube(part, [tr(*p) for p in pts], np.linspace(w0, w1, len(pts)), g, n=n, F=Hf)
    def loop(a_, c_, sag, w, g, out=(0, 0, 0), n=6):
        a_, c_, out = np.array(a_, float), np.array(c_, float), np.array(out, float); b.tube("hair", [a_ + (c_ - a_) * t + out * math.sin(math.pi * t) - (0, sag * math.sin(math.pi * t) ** .8, 0) for t in np.linspace(0, 1, 7)], [w * .8, w, w * 1.08, w, w * 1.05, w, w * .8], g, n=n - (V == "B"), F=(0, .2, 1), cross=(w > 2.8) if V != "B" else [0, 1, 1, 1, 0])
    def end(part, pts, w, g, n=4): b.tube(part, pts, np.linspace(w, w * .55, len(pts)), g, n=n, F=(0, 0, 1))
    if new:
        B_ = [gut(.7), gut(.56), gut(.42)]
        def bowel(part, pts, w, k, n=None, F=(0, .2, 1), cross=False, taper=1.): 
            W = np.linspace(w, w * taper, len(pts))
            if G2 and taper < 1: pts = list(pts); e_, d_ = np.array(pts[-1], float), np.array(pts[-1], float) - pts[-2]; d_ /= np.linalg.norm(d_); pts += [e_ + d_ * w * taper * .45]; W = np.append(W, w * taper * .5)
            b.tube(part, pts, W, B_[k], n=n, F=F, cross=cross, swell=.07)
        def on(*p): return h(*p)
        # the mask: one unbroken bowel, twice round each eye, wrinkled over the nose; it leaves the teeth alone
        ring = lambda s: [(s * .5, 5.9, -4.6), (s * 2.6, 6.5, -4.6), (s * 5.5, 5.2, -3.6), (s * 6.3, 1.9, -3.6), (s * 5.2, -.9, -5.0), (s * 3.0, -1.2, -6.6), (s * 1.5, .6, -7.2), (s * 1.3, 3.4, -6.7)]
        bowel("gut", [on(*p) for p in ring(-1)], 2.5 * z_, 0, 9, Hf); bowel("gut", [on(*p) for p in ring(1)], 2.5 * z_, 0, 9, Hf)
        bowel("gut", [on(*p) for p in ((-5.6, 5.6, -.6), (-3.2, 7.4, -1.2), (0, 7.6, -2.0), (3.2, 7.4, -1.2), (5.6, 5.6, -.6))], 2.6 * z_, 1, 5, Hf)
        bowel("gut", [on(*p) for p in ((-2.5, -1.0, -8.4), (-1.3, 1.6, -8.8), (1.3, 1.6, -8.8), (2.5, -1.0, -8.4))], 2.0 * z_, 1, 3, Hf); bowel("gut", [on(*p) for p in ((-2.3, -1.4, -10.6), (0, -.1, -12.0), (2.3, -1.4, -10.6))], 1.8 * z_, 0, 3, Hf)
        def strand(x, y, z, dx, L, w, k, n=4, fwd=1.2): bowel("gut", [on(x, y, z), on(x + dx * .6, y - L * .3, z - fwd), on(x + dx, y - L * .68, z - fwd * .6), on(x + dx * .8, y - L, z + .8)], w * z_, k, n, Hf, taper=.5)
        J = ARMS; G = LEGS
    if V == "D":
        # the mantle: bowels heaped round the neck and shoulders like a stole, hanging in front and behind; under it nothing but bone
        for x, z, dx, L, w, k in ((-2.7, -10.0, -2.4, 13, 1.6, 1), (2.7, -10.0, 2.4, 11, 1.6, 0), (-5.6, -5.0, -1.8, 19, 2.0, 0), (5.7, -5.0, 1.6, 16, 2.0, 1)): strand(x, -1.0, z, dx, L, w, k)
        bowel("hair", [wrong(p) for p in ((-7.5, 47.6, 3), (-5.6, 49.4, -1.5), (-1.5, 49.6, -4.2), (3.5, 49, -3.4), (7.2, 47.4, .5), (6.5, 46.4, 5.4))], 3.6, 0, 7, up, True)
        bowel("hair", [wrong(p) for p in ((-6.6, 45.4, 6.4), (-2.5, 47.6, 7.0), (2.0, 47.8, 6.8), (6.6, 45.4, 6.2))], 3.4, 1, 5, (0, 1, 1), [1, 0])
        for s, n_, L_ in ((-1, 6, 24), (1, 6, 20)): p = wrong((s * 5.6, 46.6, -5.0)); bowel("hair", [p, p + (s * .8, -L_ * .22, -1.8), p + (-s * .6, -L_ * .5, -.6), p + (s * .7, -L_ * .78, -1.6), p + (-s * .3, -L_, -.8)], 2.8, 0 if s > 0 else 1, n_, front, [1, 0, 0], .62)
        for s, L_, k in ((-1, 27, 2), (1, 22, 0)): p = wrong((s * 6.8, 46, 7)); bowel("hair", [p, p + (s * 2.6, -L_ * .25, 1.8), p + (s * 1.2, -L_ * .6, 1.4), p + (s * 2.2, -L_, .8)], 2.9, k, 5, (0, 0, 1), False, .6)
        loop_ = lambda a_, c_, sag, w, k, out, n: bowel("hair", [np.array(a_) + (np.array(c_, float) - a_) * t + np.array(out) * math.sin(math.pi * t) - (0, sag * math.sin(math.pi * t) ** .8, 0) for t in np.linspace(0, 1, 7)], w, k, n)
        loop_(wrong((-5, 46, 7.4)), wrong((5.4, 46, 7.4)), 13, 2.8, 2, (0, 0, 3.4), 6)
        bowel("rag", [wrong(p) for p in ((-4.4, 28.6, 2), (-3.0, 24.6, -1.6), (.6, 23.4, -2.6), (3.6, 25, -1.4), (4.4, 28.6, 2))], 2.5, 1, 5, front)
    if V == "E":
        # the cage: the chest is only ribs, and the bowels live inside, pushing out between them
        for x, z, dx, L, w, k in ((-5.6, -5.0, -1.8, 20, 2.0, 0), (5.7, -5.0, 1.6, 15, 2.0, 1), (-2.6, -10.2, -2.0, 7, 1.5, 1), (2.6, -10.2, 2.0, 9, 1.5, 0)): strand(x, -1.0, z, dx, L, w, k, 4 if L > 10 else 2)
        Pt = np.array(path[2:7], float); at_ = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(Pt, axis=0), axis=1)))); T_ = np.linspace(0, at_[-1], 60); cv = self_curve(at_, Pt, T_)
        def frame(t):
            i = min(58, int(t * 59)); c_ = cv[i]; u = cv[i + 1] - cv[i]; u /= np.linalg.norm(u); f = np.stack([np.interp(t * at_[-1], at_, np.array(Fs[2:7])[:, m_]) for m_ in range(3)]); f -= u * (f @ u); f /= np.linalg.norm(f); sd = np.cross(u, f); sd = sd if sd[0] > 0 else -sd; return c_, u, f, sd / np.linalg.norm(sd)
        rib_skin = skin(lambda q: .2 * bump(q.th, 0, .8), .72, vein=.15, flush=lambda q: .5 * bump(q.v, 1, .15))
        for i in range(6):
            t = .16 + i * .125; c_, u, f, sd = frame(t); wd = (4.9, 5.9, 6.7, 7.1, 7.0, 6.2)[i]; dd = (3.6, 4.4, 4.9, 5.0, 4.7, 4.0)[i]
            for s in (-1, 1):
                pts = [c_ + sd * s * wd * math.sin(a_) + f * dd * math.cos(a_) - u * 2.6 * (1 + math.cos(a_)) / 2 for a_ in (3.0, 2.15, 1.3, .42)]
                b.tube("rib", pts, [1.5, 1.35, 1.25, 1.1], rib_skin, [1.1, 1.0, 1.0, 1.0], F=[(pts[m_] - c_) for m_ in range(4)], solid=True)
        c0, c1, c2 = frame(.02), frame(.45), frame(.86); b.tube("spine", [q_[0] - q_[2] * 3.6 for q_ in (c0, c1, c2)], [2.8, 3.0, 3.4], sk_hi, n=4, F=(0, 0, 1))
        bone_f = [q_[0] + q_[2] * 3.9 - q_[1] * 2.4 for q_ in (frame(.2), frame(.5), frame(.8))]; b.tube("rib", bone_f, [1.0, 1.8, 2.0], rib_skin, .9, n=2, F=front)
        pack = []; 
        for i in range(9): c_, u, f, sd = frame(.1 + i * .083); s = -1 if i % 2 else 1; r_ = (1.6, 2.6, 3.2, 3.6, 3.8, 3.8, 3.5, 3.0, 2.2)[i]; pack.append(c_ + sd * s * r_ + f * (.9 if i % 4 < 2 else -.5))
        bowel("chest", pack, 3.3, 1, 15, front, False)
        bowel("hair", [frame(.55)[0] + frame(.55)[3] * 4.5, frame(.5)[0] + frame(.5)[3] * 9.4 - (0, 1, 1), frame(.2)[0] + frame(.5)[3] * 9.6 - (0, 6, 2), frame(.05)[0] + frame(.5)[3] * 6.8 - (0, 9, 2)], 2.7, 0, 6, front, [1, 0], .7)       # one has found its way out between the ribs
        bowel("hair", [frame(.6)[0] - frame(.6)[3] * 4, frame(.5)[0] - frame(.5)[3] * 9.6, frame(.2)[0] - frame(.5)[3] * 9 - (0, 5, 0), frame(.2)[0] - frame(.5)[3] * 4 - (0, 4, 1)], 2.5, 0, 6, front)
        c_ = frame(.1); p = c_[0] + c_[2] * 1.2; bowel("rag", [p, p + (-2.6, -4.6, -2.6), p + (1.4, -8, -4.4), p + (3.4, -4.6, -4.0), p + (.6, -5.6, -4.8), p + (-1.2, -13, -4.0), p + (.6, -19, -3.6)], 2.6, 0, 9, front, False, .6)
        p = c_[0] - c_[2] * 1.0; bowel("rag", [p + (2, 0, 0), p + (3.4, -5, 1.2), p + (1.6, -11, 1.0), p + (2.8, -16, .6)], 2.4, 2, 4, front, False, .6)
    if V in "FG":
        # the binding: he has no muscle left, so the bowels have wound themselves round the bones and move him
        for x, z, dx, L, w, k in ((-5.6, -5.0, -1.8, 17, 2.0, 0), (5.7, -5.0, 1.6, 13, 2.0, 1), (-2.6, -10.2, -2.2, 10, 1.5, 1), (2.6, -10.2, 2.2, 7, 1.5, 0)): strand(x, -1.0, z, dx, L, w, k, 3)
        a, c_, d_ = J[-1]; v = d_ - c_; sh = wrong((-4, 48, 1))
        bowel("armR", [sh] + wind([a, c_], 1.9, 1.3, 7, 1.0), 2.2, 0, 8, up); bowel("armR", wind([c_ + v * .02, c_ + v * .82], 1.7, 2.0, 13, .4, -.5), 2.4, 1, 13, front, False, .7)
        a, c_, d_, e_ = J[1]; sh = wrong((4, 48, 1)); bowel("armL", [sh] + wind([a, c_], 1.9, 1.6, 8, 2.0), 2.2, 1, 9, front); bowel("armL", wind([d_, d_ + (e_ - d_) * .86], 1.6, 1.4, 8, 0., -.4), 2.2, 0, 8, up, False, .7)
        for s in (-1, 1): hp_, kn, hk, ft = G[s]; bowel("legR" if s < 0 else "legL", wind([hp_ + (kn - hp_) * .12, hp_ + (kn - hp_) * .9], 2.3, 1.1, 6, 1.0 * s, -.5), 2.5, 0 if s > 0 else 1, 6, front, False, .8)
        bowel("hair", [wrong(p) for p in ((-4, 48, 1), (-6, 45, -5), (-1, 40.4, -2.4), (5.6, 36.6, 1), (4.6, 33, 8), (-3, 31, 9.4), (-4.6, 28.5, 3), (0, 26, -.6))], 2.6, 0, 12, front)                 # a sash round the ribs, tied off at the hips
        bowel("hair", [wrong(p) for p in ((4, 48, 1), (6.6, 44, 7), (0, 39.5, 10), (-6.6, 36, 6.4), (-4, 32, 1.6))], 2.6, 2, 7, (0, 0, 1)); p = wrong((0, 26, -.6)); bowel("rag", [p, p + (-1.6, -5, -1.4), p + (.6, -10, -1.6), p + (-.8, -15, -1.8)], 2.3, 1, 4, front, False, .6)
    if V == "A":
        rope("gut", [(-1, 6.8, -.6), (-.6, 5.2, -4.4), (-.2, 3.0, -6.4), (-1.0, 1.4, -8.8), (-1.7, -.8, -12.0), (-2.6, -4.5, -12.3), (-3.4, -8.5, -13), (-4.4, -13.5, -12)], 2.4, .9, gutA, 8)
        rope("gut", [(1.4, 6.6, -.8), (1.1, 4.8, -5), (.7, 2.6, -7), (1.3, 1.2, -9.4), (.6, -.6, -12.4), (.2, -4, -13.6), (.7, -10, -15), (.1, -17, -13)], 2.2, .8, gutB, 8)
        rope("gut", [(-3, 6.2, -.6), (-5.2, 4.6, -2.6), (-5.6, 1.2, -3.2), (-5.0, -1.6, -5.4), (-4.8, -6, -6.6), (-5.4, -12, -6), (-4.6, -18, -4.6)], 2.0, .9, gutB, 7)
        rope("gut", [(3.2, 6.2, -.4), (5.6, 4.2, -2.4), (5.4, .6, -3.6), (4.9, -2.4, -6), (4.9, -7.5, -7.4), (5.4, -12.5, -6.4)], 1.9, .9, gutA, 6)
        loop((-4, 48, -3), (-5.5, 45, 7), 9, 2.7, gutA, (-5, 0, 0)); loop((3, 46.5, -4), (6.5, 41, 7), 13, 3.0, gutB, (6, 0, -1)); loop((-3, 47, 7), (5, 43, 8), 12, 2.9, gutA, (0, 0, 4.5))
        end("hair", [(-5, 46.5, 6), (-8.5, 42, 7.5), (-9, 35, 8), (-7.6, 28, 7.4)], 2.8, gutB); end("hair", [(5.6, 42.5, 6.5), (9, 38, 8), (9.4, 31, 8.4), (8.2, 25, 7)], 2.6, gutA)
        b.tube("rag", [wrong(p) for p in ((-3.6, 27.5, 1), (-3.2, 23.5, -1.4), (0, 21.6, -2.4), (3.2, 23.4, -1.4), (3.8, 27.5, 1))], 2.8, gutA, n=5, F=front, cross=True); end("rag", [(.6, 24, 0), (1.6, 19.5, -1.6), (.6, 15, -1.4), (1.6, 11, -2)], 2.4, gutB)
    if V == "B":
        # the clay mask of the British Museum: one line of bowel, never lifted, makes the whole face
        line = [(-.4, 6.9, .8), (-2.8, 6.6, -1.6), (-5.4, 5.0, -2.6), (-5.9, 1.8, -3.0), (-5.0, -1.0, -4.6), (-2.9, -1.0, -6.9), (-1.7, .8, -7.3), (-1.8, 3.4, -6.4), (-1.0, 5.4, -5.2), (.9, 5.4, -5.2), (1.7, 3.6, -6.4), (1.6, 1.0, -7.3), (2.9, -.7, -6.9), (5.0, -.6, -4.6), (6.0, 2.2, -3.0), (5.6, 5.4, -2.6), (3.0, 7.0, -1.6), (.6, 6.9, .8)]
        rope("gut", line, 2.5, 2.5, gutA, 21); rope("gut", [(-2.7, -.8, -8.0), (-1.2, 1.5, -8.8), (1.2, 1.5, -8.8), (2.7, -.6, -8.0)], 2.2, 2.2, gutB, 4); rope("gut", [(-2.3, -1.3, -10.4), (0, -.5, -12.2), (2.3, -1.2, -10.4)], 1.7, 1.7, gutA, 4)      # wrinkles of the nose
        for x, y, z, L, w, g, dx in ((-2.4, -1.2, -11.2, 11, 1.5, gutA, -.8), (-.6, -.8, -12.4, 16, 1.7, gutB, -.5), (1.0, -.8, -12.4, 13, 1.5, gutA, .6), (2.5, -1.2, -11.0, 17, 1.6, gutB, 1.0), (-4.8, -1.6, -5.6, 18, 1.9, gutB, -1.2), (4.9, -1.2, -5.6, 14, 1.9, gutA, .8)): rope("gut", [(x, y, z), (x + dx * 1.2, y - L * .35, z - 1.2), (x + dx * 2, y - L * .7, z - .7), (x + dx * 1.4, y - L, z + 1)], w * 1.15, w * .6, g, 3)
        loop((-3.5, 48, -5), (-6.5, 45, 7), 7, 3.5, gutA, (-6, 0, 0)); loop((3, 46, -6), (7.4, 41, 7), 9, 3.6, gutB, (7, 0, -2)); loop((-6, 47, -4), (6, 41.5, -6), 9, 3.2, gutA, (1, 0, -6)); loop((-5, 47, 6), (6, 42, 7.5), 8, 3.4, gutB, (0, 0, 5)); loop((-6, 45, 6), (6.5, 40, 8), 17, 3.2, gutA, (0, 0, 4)); loop((4, 44, -5), (8, 40, 6), 17, 2.8, gutC, (6, 0, 0))
        end("hair", [(-6, 46, 5), (-10, 42, 7), (-10.5, 34, 8), (-8.5, 25, 7), (-9.5, 19, 7)], 3.0, gutC, 5); end("hair", [(6.4, 41.5, 7), (9.6, 36, 9), (9, 28, 9), (10, 21, 8)], 3.0, gutA, 4)
        b.tube("rag", [wrong(p) for p in ((-4.4, 28, 2), (-4, 23.5, -1.4), (0, 21.8, -3.0), (4, 23.4, -1.4), (4.6, 28, 2))], 3.2, gutB, n=5, F=front, cross=True); b.tube("rag", [wrong(p) for p in ((-3.4, 28.5, .6), (0, 25.4, -2.2), (3.4, 28.5, .6))], 2.8, gutA, n=3, F=front); end("rag", [(-.6, 23, -1), (-1.8, 18, -2.6), (-.4, 13, -2), (-1.6, 8.5, -2.6)], 2.6, gutA)
    if V == "C":
        rope("gut", [(-.4, 6.6, -1), (-.7, 4.6, -5), (-1.2, 1.6, -7.6), (-1.6, -.6, -11.6), (-2.6, -6, -12.6), (-2.8, -13, -13.4), (-3.8, -21, -10)], 2.0, .8, gutB, 8); rope("gut", [(.9, 6.4, -1), (1.1, 4.2, -5.4), (.9, 1.2, -8.2), (1.2, -1, -12.2), (.4, -7, -13.6), (.9, -15, -13.6)], 1.9, .8, gutA, 7)
        rope("gut", [(-4.4, 5.0, -.8), (-5.8, 1.6, -2.4), (-5.4, -4, -4), (-6.4, -12, -3.6), (-5.4, -21, -2)], 1.8, .8, gutA, 6); rope("gut", [(4.4, 5.0, -.8), (5.9, 1.4, -2.4), (5.6, -5, -4.6), (6.2, -13, -4)], 1.8, .8, gutB, 5)
        loop((3, 46.5, -4), (6.5, 41, 7), 14, 2.7, gutA, (6, 0, -1)); loop((-3, 47, 5), (5, 43, 7), 13, 2.6, gutB, (0, 0, 3)); end("hair", [(-5, 47, 4), (-9.6, 42, 6), (-10, 33, 7), (-8.6, 24, 6)], 2.7, gutB)
        end("rag", [(-1, 27, .6), (-2.2, 22, -1.6), (-.6, 16, -2.2), (-2, 10, -2.4)], 2.4, gutA); end("rag", [(1.6, 27, .8), (2.6, 23.5, -1), (1.8, 20, -1.2)], 2.0, gutB, 2)
        # hide that has come loose, hung between arm and flank
        sk_web = lambda k_: web(k_, SKIN_, .56, True, 6, 1.5); J = ARMS[-1]
        for t_, L_, w_ in ((.2, 13, 4.6), (.52, 17, 5.2), (.78, 12, 4.4)): p = J[0] + (J[1] - J[0]) * t_; b.tube("armR", [p, p + (.6, -L_ * .5, .8), p + (0, -L_, 0)], w_, sk_web(.5), .35, n=1, F=np.cross(J[1] - J[0], (0, 1, 0)), solid=False)
        J = ARMS[1]
        for t_, L_, w_ in ((.3, 9, 4.2), (.7, 11, 4.2)): p = J[0] + (J[1] - J[0]) * t_; b.tube("armL", [p, p + (1.2, -L_ * .5, 1), p + (1.0, -L_, 1.4)], w_, sk_web(.5), .35, n=1, F=(1, 0, .4), solid=False)
        for s in (-1, 1): p = wrong((s * 4.8, 29.5, 3)); b.tube("hip", [p, p + (s * .7, -4.5, -.3), p + (s * .4, -10, .3)], 5.4, sk_web(.46), .35, F=(s, 0, -.4), solid=False)
    # ---- Gilgamesh's broken hilt in his back, and its chain
    a_, g_, t_ = np.array((1.2, 45.5, 3.0)), np.array((2.6, 51.5, 7.4)), np.array((3.6, 56.6, 10.6)); gold, steel, grip = metal(GOLD_), metal(STEEL_), metal(GRIP_, .7)
    b.tube("hilt", [a_, g_], 2.8, steel, 1.2, n=1, F=front); b.tube("hilt", [g_ + (-4.8, 1, -.3), g_ + (4.8, -1, .3)], 1.8, gold, n=1, F=front); b.tube("hilt", [g_, t_], 1.6, grip, n=1, F=front); b.tube("hilt", [t_ + (0, -.3, 0), t_ + (.4, 1.9, 1.1)], 2.6, gold, n=1, F=front, cross=True)
    c = t_ + (.3, 1, .9)
    for i in range(7 if new else 9): nx = c + (.6 * math.sin(i * .9), -3.0 if i > 1 else -.6, 2.0 if i < 3 else .15); b.tube("hilt", [c, nx + (nx - c) * .12], 1.8 if i % 2 else .5, steel, .5 if i % 2 else 1.8, n=1, F=front); c = nx
    b.H, b.ARMS, b.LEGS = H, ARMS, LEGS
    return b
def view(it, yaw, pitch, W, H_): return framed(it, yaw, pitch, W, H_, sky=(92, 88, 90))
FACE = ("head", "brow", "cheek", "gum", "tooth", "jaw", "throat", "maw", "socket", "eye", "gut", "hornR", "hornL")
def head_of(b): return [q for n, q in zip(b.m.b, b.items()) if n.split(".")[0] in FACE]
