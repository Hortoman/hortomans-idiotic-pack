"""The materials of the flayed king, and the kinds of things that live in him. He is dry: parchment, dried string, brown ivory. They are wet, and no two of them are the same animal.
The names are those king.py, abyss.py, thrall.py, heir.py and tower.py ask for; what they do is in ../../ik/gore.py"""
import math, sys
from pathlib import Path
import numpy as np
sys.path.append(str(Path(__file__).resolve().parents[2] / "ik"))
import gore
from gore import veil, slime, parchment, jerky, resin, hide, glove, mask, dung, squid, rotmeat, suet, wetmeat, oldbone, nightcrawler, deepworm, gut, artery, veinblue, sinew, wetmeat, hung, loc, sm, fb, mix, ramp, hx, warpP, vein, DRY, IVORY, RAW
from ik import V, unit
def biopaint(tone=.44, seg=3.4, gold=0.0, res=5.0, **k): return oldbone(tone + .08, res, .10 if tone >= .5 else .42)
def veinpaint(tone=.46, res=5.0): return sinew(.75, res) if tone < .35 else jerky(7, res)
def capsule(tone=.55): return oldbone(.66, 5, .55)
def webpaint(hole=.47): return hung(.62, 4.6, .34, .8)
def whitebone(): return oldbone(.80, 5, 0)
def railpaint(): return jerky(6, 5.2)
def goldpaint(tone=.6, res=5.0, lines=0.0): return gore.paint_(lambda q: (lambda P: (lambda l: (mix(ramp(hx("0c0605", "2a170d", "5a3a1e", "93693a", "cfa869"), .22 + .75 * q.v + .5 * l), (14, 7, 5), sm(q.v, .2, .0) * .6), .3 * l, .8 + 0 * l, .8 * q.v))(fb(P * (1, .14, 1), .5, 581, 3) - .5))(loc(q)), res, .2)          # what were his nails: horn, brown, split
leafpaint = goldpaint
def hosepaint(tone=.36, per=1.6, R=None, hot=None, res=5.0, flesh=True):
    """an arm of the lodger where nothing says which: dark worm, and in the folds near his heart it still glows, as through a hand held before a lamp"""
    def f(q):
        P = loc(q); c, h, w, t = gore.nightcrawler_(q, P, per * 1.5, None, tone - .38, .5)
        if hot is not None: b = np.clip(hot(q.P) * 1.1 - .12, 0, 1); c = veil(np.zeros_like(c) + (255, 116, 30), c, 3.2 - 3.0 * b * (.55 + .45 * np.clip(h + .5, 0, 1)) + .8 * (fb(P, 1.8, 583, 2) - .5)) * b[..., None] + c * (1 - b[..., None])
        return c, h, w, t
    return gore.paint_(f, min(res, 4.8), .12)
gore.GRIME[0] = .50
# ---- the arms: a kind each. go = Body.loft; row = bones; P = their joints; W = thickness at the joints; F = the side that is the back
def tentacle(go, row, P, W, kind, F=(0, 0, 1), sides=8, twist=.05, res=4.6):
    P = [np.asarray(p, float) for p in P]; n = len(row); W = np.array(W, float); L = np.r_[0, np.cumsum([np.linalg.norm(P[i + 1] - P[i]) for i in range(n)])]; T = L / L[-1]; F_ = F if callable(F) else (lambda j: np.asarray(F, float))
    if kind in ("crawler", "deep", "gut", "rot", "flesh"):
        if kind == "crawler": a, b = .27 * L[-1], .40 * L[-1]; paint = nightcrawler(2.6, (a, b), 0., res)
        elif kind == "flesh": paint = nightcrawler(2.6, None, .05, res)
        elif kind == "deep": paint = deepworm(2.4, .7, res)
        else: paint = gut(.24 if kind == "gut" else .46, res, .6, rise=(.55 if kind == "gut" else .50) / L[-1])
        for j, b_ in enumerate(row):
            d = P[j + 1] - P[j]; f = F_(j); m = (W[j] + W[j + 1]) / 2
            if kind == "crawler": m *= 1.24 if .24 < (T[j] + T[j + 1]) / 2 < .44 else 1.02
            if kind in ("gut", "rot"): m *= 1.22 if j % 2 else .98
            go(b_, [P[j] - d * .10, (P[j] + P[j + 1]) / 2 + f * W[j] * .03, P[j + 1] + d * (.08 if j < n - 1 else 0)], [W[j], m, W[j + 1]], paint, None, sides if j < n - 2 else max(5, sides - 2), f, (.5 if j else 0, 0), s0=L[j], solid=False)
        return
    names = dict(cords=(artery, veinblue, sinew), blood=(artery, sinew, artery), nerve=(sinew, veinblue))[kind]; m = len(names)                                             # a plait of vessels: each strand goes its own way at the end
    for k, mk in enumerate(names):
        paint = mk(); a0 = 2 * math.pi * k / m
        def at(j, h):
            p = P[j] + (P[j + 1] - P[j]) * h; d = unit(P[j + 1] - P[j]); f = unit(F_(j) - d * (F_(j) @ d)); g = np.cross(d, f); s = L[j] + (L[j + 1] - L[j]) * h; w = W[j] + (W[j + 1] - W[j]) * h; a = a0 + s * twist + .5 * math.sin(s * .11 + 2 * k); r = w * (.30 + .10 * math.sin(s * .13 + k * 2.2)) + .5 * T[j] ** 3 * (k - 1); return p + (f * math.cos(a) + g * math.sin(a)) * r, w * (.62, .52, .44)[k]
        for j, b_ in enumerate(row): X = [at(j, h) for h in (-.10, .5, 1.08 if j < n - 1 else 1.0 + .12 * k)]; go(b_, [x[0] for x in X], [x[1] for x in X], paint, None, 5, F_(j), (.4 if j else 0, 0), s0=L[j], solid=False)
def fan(B, b, foot, tips, w=2.6, dip=.74, torn=.55, back=1.):
    """the skin of his back, pulled off to both sides and pinned to ribs that go on growing: raw where it is still grown to him, hanging in curves from pin to pin outside"""
    F, T_ = [V(*p) for p in foot], [V(*p) for p in tips]; pt = oldbone(.70, 5, .25); mid = [f * .52 + t * .48 + V(0, .05 * np.linalg.norm(t - f), .06 * np.linalg.norm(t - f)) for f, t in zip(F, T_)]; n = np.cross(T_[-1] - T_[0], T_[len(T_) // 2] - F[len(F) // 2]); up = unit(n if n[2] < 0 else -n)
    for f, m, t in zip(F, mid, T_): B.loft(b, [f, m, t], [w, w * .60, .15], pt, None, 5, (0, 0, -1), solid=False)
    for i in range(len(F) - 1): B.sheet(b, (F[i], F[i + 1], mid[i + 1], mid[i]), hide("in", torn, 4.0), 4.0, up); k = .86; p, q = mid[i] * (1 - k) + T_[i] * k, mid[i + 1] * (1 - k) + T_[i + 1] * k; B.sheet(b, (mid[i], mid[i + 1], q, p), hide("out", torn, 4.2, i % 4 == 1), 4.2, up)
def rag(B, b, a, c, down, torn=.7, dry=.42):
    """a piece of him that hangs by one edge"""
    a, c, d = V(*a), V(*c), V(*down); m0, m1 = a + d * .55 + unit(np.cross(c - a, d)) * .8, c + d * .5 + unit(np.cross(c - a, d)) * .5; [B.sheet(b, K, hide(r_, t_, 4.6, False, True), 4.6, unit(np.cross(c - a, d))) for K, r_, t_ in (((a, c, m1, m0), "in", .3), ((m0, m1, c + d - (c - a) * .2, a + d + (c - a) * .25), "out", torn))]
def empty(B, b, at, down, side, w=9.0):
    """the skin of his arm and hand, hanging by the wrist"""
    p, d, s = V(*at), V(*down), unit(V(*side)); u = unit(np.cross(s, d)); m, e = p + d * .50 + u * 1.2, p + d + u * .2; B.sheet(b, (p - s * w * .40, p + s * w * .40, m + s * w * .5, m - s * w * .5), glove(4.8, 0), 4.8, u); B.sheet(b, (m - s * w * .5, m + s * w * .5, e + s * w * .52, e - s * w * .52), glove(4.8, 1), 4.8, u)
def face_off(B, b, at, down, side, w=11.0):
    """and somebody's face"""
    p, d, s = V(*at), V(*down), unit(V(*side)); u = unit(np.cross(s, d)); B.sheet(b, (p - s * w / 2, p + s * w / 2, p + d + s * w / 2, p + d - s * w / 2), mask(5.6), 5.6, u)
def spike(go, b, p, d, L, w=3.6, bend=(0, 0, 0)): d = unit(np.asarray(d, float)); go(b, [p - d * w * .3, p + d * L * .45 + np.asarray(bend, float) * .3, p + d * L + np.asarray(bend, float)], [w, w * .62, .14], whitebone(), [w * 1.25, w * .7, .2], 5, (0, 1, .01), solid=False)
def face_skin(P, N, e, o, seed=0):
    """a dead man's face: one skin over the whole of it, shrunk on to the bone. It gathers in folds that run towards the holes (the eyes, the lips), it is thin and pale on the edges, brown and hollow between, and here and there it has given way"""
    Q = np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1); big, mid, fine = fb(P, 6, 621, 3) - .5, fb(P, 2.2, 623, 3) - .5, fb(P, .5, 625, 2) - .5
    dx, dy = Q[..., 0] - 4.5 + .5 * (Q[..., 2] + 5.9), Q[..., 1] - 11.9; r = np.hypot(dx, dy); a = np.arctan2(dy, dx); w1 = fb(np.stack((a * 3.2, r * .10, 0 * r), -1) + 30, .55, 627, 3) - .5; k1 = sm(r, 3.0, 4.4) * sm(r, 10.5, 5.5)                      # folds round the eye
    w2 = fb(np.stack((Q[..., 0] * 1.1 + Q[..., 2] * .8, P[..., 1] * .13, 0 * r), -1) + 50, .60, 629, 3) - .5; k2 = np.maximum(sm(P[..., 1], 7.2, 4.4), .15) * (1 - k1)                                                                    # and down to the teeth
    w3 = fb(P * (1.1, .5, .22), .85, 631, 3) - .5; f = w1 * k1 * 1.25 + w2 * k2 * 1.25 + w3 * (1 - np.maximum(k1, k2)) * .9; line = sm(np.abs(f + .05 * mid), .035, .0) * sm(fb(P, 3, 633, 2), .40, .55)
    d = np.clip(.26 + .55 * big + .30 * mid + .60 * np.clip(o, 0, 1) - .30 * e, 0, 1.1); c = ramp(DRY, np.interp(d, (0, .35, .7, 1.1), (.94, .80, .50, .16)) + .55 * f + .10 * fine - .22 * line); c = veil(ramp(IVORY, .80 + .3 * fine), c, .75 + 1.3 * d + .8 * mid)
    c = mix(c, (96, 84, 52), sm(fb(P, 4.4, 635, 3), .56, .72) * .30); c = mix(c, (78, 34, 46), sm(fb(P, 3.6, 637, 3), .56, .72) * .34); mb = vein(P, 3.0, 639); c = mix(c, (58, 40, 38), sm(mb, .026, .004) * .42 * sm(fb(P, 5, 641, 2), .44, .60)); m_ = c.mean(-1, keepdims=True); c = m_ + (c - m_) * .72
    b = sm(fb(P * (1, .7, .7), 3.0, 643, 3) + .20 * e - .25 * np.clip(o, 0, 1), .66, .70); lip = np.exp(-((b - .35) / .22) ** 2); iv = ramp(IVORY, .84 + .5 * (fb(P * (1, .4, .3), .8, 645, 3) - .5)); c = c * (1 - b[..., None]) + iv * b[..., None]; c = mix(c, (70, 38, 24), lip * .55)                              # where it has given way: clean bone, a curled lip round it
    h = 1.5 * f - .45 * line + .25 * mid + .10 * fine + .5 * lip - .35 * b; w = .22 + .5 * sm(d, .6, 1.0); c = np.clip(c * 1.10 + 6, 0, 255)
    k = sm(P[..., 1] + 2.2 * (fb(P * (1, .3, 1), 2.6, 589, 3) - .5) * 3 + .25 * P[..., 2], 17.5, 22.5); c2, h2, w2, _ = gore.pour(c, h, w, 0 * h, P, .50 + .42 * k, seed); c, h, w = (x * (1 - (k > .02)[..., None]) + y * (k > .02)[..., None] if x.ndim > k.ndim else np.where(k > .02, y, x) for x, y in ((c, c2), (h, h2), (w, w2))); return mix(c, (9, 4, 4), np.clip(o * 1.2 - .30, 0, 1) * .92), h, w
