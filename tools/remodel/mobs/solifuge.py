"""solifuge: new body on the joints of today's solifuge, the first animal drawn with single plates (tube, fringe): one painted face where a box would draw six.
Known by its jaws: two swollen bulbs, each with a pair of toothed fingers that close up and down, as big as the head.
Real: the domed head, widest in front, with two eyes on a small hill in the middle; the soft banded belly; long sparse bristles; feelers that end in a pale sucker; a first pair of legs
thin as feelers and hardly used to walk; the row of little fans (malleoli) under the last pair. Ours: the size and the three colours, which are those of today."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pieces"))
from paint import *
from trunk import board
OLD = "solifuge"
LOOKS = {
    "a": dict(body="8a6e47", head="7c441e", leg="735331", joint="5e3820", jaw="7c2d0e", hair="f0dcae", belly="b3966a", stripe="6e4a2c", tip="1c1210"),
    "b": dict(body="1e1511", head="1c0a07", leg="1e1410", joint="8a3a1c", jaw="6c0b04", hair="b08a5a", belly="42301f", stripe="1e1816", tip="120c0c"),
    "c": dict(body="a39b89", head="8b704f", leg="8c7d61", joint="744a2c", jaw="a24818", hair="fdf6e2", belly="c6bca2", stripe="9a7c58", tip="24160f"),
}
# ---- shapes
def tube(m, bone, rings, sides, fn, res, turn=0., mid=None):
    """a tapering body of single plates. rings: (x, y, z, width, height) from one end to the other, along z or y; sides: 4 for a limb, 8 for a body"""
    V = np.array(rings[-1][:3], float) - np.array(rings[0][:3], float); up = abs(V[1]) > abs(V[2]); k = 1 / np.cos(np.pi / sides)
    def ring(r_): x, y, z, w, h = r_; a = np.pi * (2 * np.arange(sides) + 1) / sides + np.radians(turn); u, v = np.cos(a) * w / 2 * k, np.sin(a) * h / 2 * k; return np.stack([x + u, y + 0 * u, z + v], 1) if up else np.stack([x + u, y + v, z + 0 * u], 1)
    for p, q in zip(rings[:-1], rings[1:]):
        P, Q = ring(p), ring(q); c = (np.array(p[:3], float) + np.array(q[:3], float)) / 2
        for i in range(sides): j = (i + 1) % sides; board(m, bone, P[i], P[j], Q[i], Q[j], fn, res, c, th=.3)
def sheet_(m, bone, o, u, v, w, h, f, res):
    """one plate seen from both sides, painted once. o: middle; u, v: the way its width and its height run; f(a, b): a across, b along, both in units from the middle"""
    u, v = (np.array(q, float) / np.linalg.norm(q) for q in (u, v)); n = np.cross(v, u); R = np.stack([u, n, v], 1); o = np.array(o, float)
    def g(x, y, z):
        if flat_ax(x, y, z) != 1 or x.size == 1 or y.flat[0] < o[1] - .05: return np.full(x.shape + (3,), np.nan)
        return f(x - o[0], z - o[2])
    from live_eye import angles
    m.n_ = getattr(m, "n_", 0) + 1; m.bone(f"~p{m.n_}", bone, tuple(o), [[o - A(w / 2, .1, h / 2), A(w, .1, h), Paint(g, res), {}]], tuple(angles(R)))
def bristles(R, half, length, wide, step, seed, lean=.7, only=0, skin=None):
    """strong bristles, few and apart, that start inside the limb and lie towards its far end (+b). half(b): where the skin ends; every one its own place, length and bow. Thick at the root, a point at the
    end, and never so thin that a slanted one falls apart into loose squares: its texels always meet side by side. skin: the colour of the limb, which the root still has"""
    def f(a, b):
        c = np.full(a.shape + (3,), np.nan); n = max(1, int(round(2 * length / step))); step_ = 2 * length / n
        for s in (-1, 1):
            if only and s != only: continue
            for i in range(n):
                h, g = noise(A(i), A(s), A(seed))[0], noise(A(i), A(s), A(seed + 9))[0]; b0 = -length + (i + .1 + .5 * h) * step_; L = wide * (.6 + .4 * g); t = (np.abs(a) - half(b0)) / L; line = b0 + L * lean * (.6 * t + .4 * t * np.abs(t)); on = (np.sign(a) == s) & (t >= -1.6 / L) & (t <= 1) & (np.abs(b - line) < .95 - .5 * np.clip(t, 0, 1))
                q = ramp(R, np.clip(.2 + .5 * t + .1 * (h - .5), 0, .99)); k = np.clip(1 - t / .4, 0, 1)[..., None]; c = put(c, on, q if skin is None else q * (1 - k) + skin[1] * k)
        return c
    return f
# ---- paint: P where the texel is on the animal, N the way its face looks
def grain(P, k=1.): return noise(P[..., 0], P[..., 1], P[..., 2], k) - .5
def horny(R, mid, half, dark=None, ends=(), ax=2, glow=.5, streak=.16, seed=0):
    """hard skin: pale above, deep below, a wet line of light on the upper flank, streaks along the part; dark towards `ends` (place, reach)"""
    def f(P, N):
        h = np.clip((P[..., 1] - mid) / half, -1, 1) if ax == 2 else np.full(P.shape[:-1], N[1] * .3 + .25 * N[0]); q = P * (A(1.7, 1.7, .35) if ax == 2 else A(1.7, .35, 1.7)); c = np.clip(.46 + .3 * h + streak * (noise(q[..., 0], q[..., 1], q[..., 2]) - .5) * 2 + .1 * grain(P, .5), 0, .99); o = ramp(R, c)
        if ax == 2: o = o * (1 + glow * .5 * np.exp(-((h - .62) / .12) ** 2))[..., None]
        for at, reach in ends: k = np.clip(1 - np.abs(P[..., ax] - at) / reach, 0, 1) ** 1.3; o = o * (1 - .75 * k)[..., None] + (dark if dark is not None else R[0] * .5) * (.75 * k)[..., None]
        return np.clip(o, 0, 255)
    return f
def soft_belly(K):
    """ten soft rings: each pale at the fore edge, dark in the fold behind; a dark stripe down the back; short hair lying back"""
    B, S, U = K.body, K.stripe, K.belly
    def f(P, N):
        x, y, z = np.moveaxis(P, -1, 0); s = np.mod((z - 6) / 3.7 + .12 * np.cos(x * .25), 1); h = np.clip((y - 17.5) / 9, -1, 1); hr = noise(np.floor(x * 1.6), np.floor(y * 1.6), np.floor(z / 2.2 + 3 * noise(np.floor(x * 1.6), np.floor(y * 1.6), 0 * z))) - .5
        c = ramp(B, np.clip(.5 + .22 * h + .3 * hr, 0, .99)); u = np.clip((-.1 - h) / .5, 0, 1); c = c * (1 - u)[..., None] + ramp(U, np.clip(.55 + .3 * hr, 0, .99)) * u[..., None]
        k = np.clip(1.25 - np.abs(x) / (3.6 - .9 * np.abs(s - .5) + 1.2 * hr), 0, 1) * (h > .3); c = c * (1 - .9 * k)[..., None] + ramp(S, np.clip(.2 + .5 * hr, 0, .99)) * (.9 * k)[..., None]
        return np.clip(c * (np.where(s > .86, .55, np.where(s < .16, 1.18, 1.04 - .16 * s)))[..., None], 0, 255)
    return f
def limb_paint(R, J, top, low, knee=2.6, foot=2.):
    """a leg: dark at both joints, pale in the middle, long pale ribs on the outer edge"""
    def f(P, N):
        y = P[..., 1]; q = P * A(1.8, .3, 1.8); n = noise(q[..., 0], q[..., 1], q[..., 2]) - .5; c = ramp(R, np.clip(.52 + .16 * N[0] + .12 * N[1] - .14 * N[2] + .3 * n + .14 * grain(P, .5), 0, .99)); k = np.maximum(np.clip(1.25 - (top - y) / knee, 0, 1), np.clip(1.25 - (y - low) / foot, 0, 1)) + .35 * n * 1.; k = np.clip(k, 0, 1)
        return np.clip(c * (1 - .85 * k)[..., None] + ramp(J, np.clip(.5 + .5 * n, 0, .99)) * (.85 * k)[..., None], 0, 255)
    return f
def eye_(P0, r_):
    def f(p, q, s):
        i = flat_ax(*p); u, w = [k for k in range(3) if k != i]; d = np.hypot(q[u] - .5, q[w] - .5) * 2; c = ramp(hexs("050405", "0c0a0c", "1a1518", "33282a"), np.clip(.2 + .5 * q[1] + .2 * d, 0, .99)); v = w if w == 1 or u != 1 else u; o = u if v == w else w; g = np.hypot(q[o] - .36, q[v] - .7); c = put(c, d > .98, A(74, 46, 30)); return put(c, (g < .15) & ((i == 1) | ((i == 2) & (p[2] < -20))), A(255, 246, 226))
    return Mat(f, 3.5)
def shape(m, K):
    B, H, J, W = K.body, K.head, K.joint, K.jaw; hair = K.hair; tip = K.tip[2]
    # chest: three small shields
    tube(m, "body0", [(0, 17.2, -8, 13.4, 10.6), (0, 17.4, -2.6, 14.6, 11.4), (0, 17.6, 2.4, 14.4, 11.6), (0, 17.6, 7.4, 12.4, 10)], 8, horny(B, 17.5, 6, K.stripe[2], [(-2.6, 1.1), (2.4, 1.1), (7.4, 1.6)]), 2)
    # belly
    R5 = [(6, 11.6, 9), (12, 17.6, 13.6), (20, 21.6, 16.6), (28, 20.6, 15.8), (36, 14.6, 11.6), (43, 6.4, 5.2)]; G = [(0, 18 - (z - 6) * .075, z, w, h) for z, w, h in R5]; e_ = G[-1]; tube(m, "ring0", G, 8, soft_belly(K), 2)
    m.on("ring0", box(0, e_[1] - .9, e_[1] + .9, e_[2] + 1, e_[2] + 1.6, 2.2, plain(K.stripe, 0, .3, 2)))
    at = lambda z, i: float(np.interp(z, [q[0] for q in R5], [q[i] for q in R5])) / 2; e = G[-1]; tube(m, "ring0", [e, (e[0], e[1], e[2] + 1.6, 2.6, 2.2)], 4, lambda P, N: ramp(K.stripe, .3 + .4 * noise(P[..., 0], P[..., 1], P[..., 2])), 2)
    for z0, z1 in ((8, 26), (25, 44)):
        c, L = (z0 + z1) / 2, (z1 - z0) / 2; y = 18 - (c - 6) * .075; side = lambda b, c=c: (at(c + b, 1) + at(c + b, 2)) / 2      # two slanted rows over the back: a level one shows its edge to whoever stands beside it
        for x in (-1, 1): sheet_(m, "ring0", (0, y, c), (.75 * x, .66, 0), (0, -.075, 1), 30, 2 * L + 5, bristles(hair, side, L, 5.4, 4.2, 3 + z0 + x, .6, 1, B), 2.5)
        sheet_(m, "ring0", (1.2, y, c), (0, 1, 0), (0, -.075, 1), 26, 2 * L + 5, bristles(hair, lambda b, c=c: at(c + b, 2), L, 5, 4, 5 + z0, .6, 1, B), 2.5)
    # head: a dome, widest in front
    HD = horny(H, 19.5, 6.6, H[0] * .45, [(-19.4, 1.1), (-5.4, 1.5)], glow=.7)
    tube(m, "head", [(0, 17.6, -5.4, 11.6, 9), (0, 19.2, -10, 17.4, 13), (0, 19.4, -15.6, 19.6, 13.4), (0, 18.6, -19.4, 17, 11.4)], 8, HD, 3)
    m.on("head", box(0, 16.4, 24, -19.2, -18, 14, plain(H, 0, .45, 2)), box(0, 13.4, 16.6, -19.2, -18, 8, plain(MOUTH, 0, .6, 2)), box(0, 23.6, 26.2, -19.6, -14.6, 7.4, shell(K.head, res=3)))
    m.on("head", pair(box(2.5, 24.6, 28, -20.9, -17.4, 3.5, eye_(0, 0))))
    sheet_(m, "head", (0, 22.6, -11.6), (1, 0, 0), (0, 0, 1), 32, 17, bristles(hair, lambda b: 9.2, 6.6, 6, 4.4, 21, .5, skin=H), 2.5)
    for x in (3.4, 7): sheet_(m, "head", (x, 24, -11), (0, 1, 0), (0, 0, 1), 15, 15, bristles(hair, lambda b, x=x: 1.4 if x < 5 else .2, 5, 5.6, 4.6, 31 + int(x), .5, 1, H), 2.5); sheet_(m, "head", (-x, 24, -11), (0, 1, 0), (0, 0, 1), 15, 15, bristles(hair, lambda b, x=x: 1.4 if x < 5 else .2, 5, 5.6, 4.6, 31 + int(x), .5, 1, H), 2.5)
    # jaws: the bulb, two fingers of three pieces, teeth
    JW = horny(W, 19.5, 6.8, W[0] * .4, [(-16, 1.4)], glow=.2, streak=.24)
    def bulb(P, N):
        c = JW(P, N); z, x, y = P[..., 2], P[..., 0] - 6, P[..., 1] - 19; r_ = np.mod(np.arctan2(y, x) * 3.2 + .16 * z, 1); c = c * (1 - .26 * np.clip(y / 6, 0, 1))[..., None]; return np.clip(c * np.where((r_ < .14) & (z < -19), .82, 1)[..., None] * (1 - .35 * np.clip((-26.5 - z) / 4, 0, 1))[..., None], 0, 255)
    tube(m, "jawR", [(6, 19, -15.4, 8.6, 10), (6, 19.4, -19, 11.2, 14), (6, 19.4, -24, 10.8, 13.4), (6, 18.6, -28.4, 7.4, 10)], 8, bulb, 3)
    m.on("jawR", box(6, 14.4, 22.8, -28.4, -27.4, 6.2, plain(W * .5, .1, .7, 2)))
    sheet_(m, "jawR", (6, 20.5, -22.6), (1, 0, 0), (0, 0, -1), 25, 15, bristles(hair, lambda b: 5.3, 5.4, 6, 4.2, 47, .5, 1, W), 2.5)
    def finger(z0, z1):
        def f(P, N): t = np.clip((z0 - P[..., 2]) / (z0 - z1), 0, 1); c = ramp(W, np.clip(.5 + .28 * N[1] + .25 * grain(P * A(1.6, 1.6, .4)), 0, .99)) * .92; k = np.clip((t - .28) / .5 + .3 * grain(P), 0, 1)[..., None]; c = c * (1 - k) + ramp(K.tip, np.clip(.45 + .4 * N[1] + .3 * grain(P, .5), 0, .99)) * k; return np.clip(c, 0, 255)
        return f
    T = finger(-27, -43)
    for s, y, a, b, c in ((1, 20, "fangUR", "hookUR", "tipUR"), (-1, 15.4, "fangLR", "hookLR", "tipLR")):
        tube(m, a, [(6, y, -26.6, 5.6, 6.4), (6, y + .2 * s, -35.4, 4.1, 4.9)], 4, T, 3, 0); tube(m, b, [(6, y + .5 * s, -34.4, 4.1, 4.9), (6, y + .5 * s, -40.2, 2.7, 3.3)], 4, T, 3, 0); tube(m, c, [(6, y + .5 * s, -39.4, 2.7, 3.3), (6, y + .5 * s, -45, .5, .6)], 4, T, 3, 0)
        for bone, z0, z1, big in ((a, -28.4, -35, (3.6, 2.2, 3)), (b, -35.4, -39.6, (2.6, 1.8))):
            n = len(big); L = z0 - z1; h0 = (2.7 if bone == a else 2.1); yy = y - s * h0 + (.5 * s if bone == b else 0)
            def teeth(a_, b_, n=n, L=L, big=big): i = np.clip(np.floor((b_ + L / 2) / L * n), 0, n - 1).astype(int); u = (b_ + L / 2) / L * n - i; hh = np.array(big)[i]; t = (a_ + 1.8) / hh; k = (np.abs(u - .5 - .16 * t) < .46 * np.clip(1 - t, 0, 1) ** .8) & (t < 1) & (t > -.4); return put(np.full(a_.shape + (3,), np.nan), k, ramp(IVORY * A(.97, .9, .78), np.clip(.12 + .95 * t, 0, .99)))
            for x in (5.1, 6.9): sheet_(m, bone, (x, yy - s * 1.6, (z0 + z1) / 2), (0, -s, 0), (0, 0, -1), 4.2, L, teeth, 3.5)
    # feelers: as strong as a leg, held out, a pale sucker at the end
    def leg(bone, x, z, top, low, w0, w1, w2, bulge, res, sd, hairs, wide, crossed=True, side=1):
        M_ = top + (low - top) * .42; f = limb_paint(K.leg, J, top, low); tube(m, bone, [(x, top + .8, z, w0, w0), (x, M_, z, w1 + bulge, w1 + bulge), (x, low, z, w2, w2)], 4, f, res)
        L = (top - low) / 2; half = lambda b: float(np.interp(b, [-L, L], [w0, w2])) * .72
        for i, u in enumerate(((1, 0, 1), (1, 0, -1)) if crossed else ((1, 0, side),)): sheet_(m, bone, (x, (top + low) / 2, z), u, (0, -1, 0), 2 * wide + w0 + 1, 2 * L + 1, bristles(hair, half, L - .5, wide, hairs, sd + i * 3, .5, skin=K.leg), 2.5)
    knee = lambda bone, x, y, z, w: m.on(bone, box(x, y - w * .5, y + w * .5, z - w / 2, z + w / 2, w, shell(J, res=2)))
    leg("palpAR", 9, -12, 16, -1.6, 4.2, 3.6, 3.4, .5, 2, 60, 5.4, 3.6, False, -1); leg("palpBR", 18, -24, 25, -.4, 4, 3, 2.8, .4, 2, 66, 5, 5, False, -1); knee("palpBR", 18, 25, -24, 4.3)
    m.on("padR", box(17, 4, 8, -43, -39, 3.8, shell(J, res=2)), box(17, 4.6, 7.4, -44.2, -43, 2.8, plain(K.belly, .5, .99, 3)))
    # legs: feeler-thin in front, strongest behind
    for i, (fz, fl, kx, ky, kz, tl, ax, az, tr, w) in enumerate(((-4, -2.8, 17, 26, -13, 5.4, 22, -18, -2.4, 2.9), (-1, -3.8, 20, 27, -3, 5.4, 27, -3, -.4, 3.4), (2, -4.8, 20, 27, 8, 4.4, 27, 12, -1.4, 3.6), (5, -9.8, 18, 30, 20, 3.4, 25, 31, -4.4, 4.1))):
        n = 2 * i; leg(f"femur{n}", 7, fz, 15, fl, w * .95, w * 1.08, w * .82, .2, 2, 70 + i, 5.6, 4, False); leg(f"tibia{n}", kx, kz, ky, tl, w * .86, w * .7, w * .5, .3, 2, 80 + i, 5.2, 4.8); knee(f"tibia{n}", kx, ky, kz, w * .98)
        tube(m, f"tarsus{n}", [(ax, 7.8, az, w * .56, w * .56), (ax, tr + 1.2, az, w * .3, w * .3)], 4, limb_paint(J, K.tip, 9, tr, .1, 2.4), 2)
        def claw(a_, b_): t = (b_ + 1.7) / 3.4; return put(np.full(a_.shape + (3,), np.nan), np.abs(np.abs(a_) - .35 - 1.05 * np.sin(t * 2.6)) < .52 * (1 - .6 * t), ramp(K.tip, np.clip(.75 - .5 * t, 0, .99)))
        sheet_(m, f"tarsus{n}", (ax, tr + .6, az), (1, 0, 0), (0, -1, 0), 3.8, 3.4, claw, 3)
    def fans(a_, b_): u = np.mod(b_ + 9, 4) - 2; t = (a_ + 2.6) / 5.2; k = np.where(t < .5, np.abs(u) < .34, (np.abs(u) < 1.75 * np.sqrt(np.clip((t - .5) * 3, 0, 1))) & (t < .97 - .06 * u * u)); return put(np.full(a_.shape + (3,), np.nan), k, ramp(K.belly, np.clip(.35 + .6 * t, 0, .99)))
    sheet_(m, "femur6", (3.4, 4, 5), (-1, 0, 0), (0, -1, 0), 5.2, 18, fans, 3)
