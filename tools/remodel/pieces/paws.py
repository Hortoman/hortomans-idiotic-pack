"""Claws, toes and the skin of a hand or foot, for any animal of kit.py. No measure of any animal here.
A claw is two thin plates that lean on each other like a roof: the ridge on top, open underneath, both cut to the same curved outline. The hollow IS the groove a real claw has.
    claw(m, name, par, p, L, H, W, R, ...)   p: middle of the root; it points along -z and curves down, then `turn` turns it whole
    toe(...)                                 one box: hair over the root, folds, dark flanks
    spread(P, xs, ...) arch(P, ...)          factors for the light of the hand's own skin: creases between toes, hollow of the sole
    bean(...)                                a pad that looks round on a square box
Frame of all paints: P, places on the animal before any bone turns."""
from flesh import *
from live_eye import angles
KINDS = dict(knife=dict(fall=1.9, thin=.72, drop=.36), hook=dict(fall=1.6, thin=1.2, drop=.5))    # how late it bends, how it thins (over 1: hollow belly), how far the point falls (share of the length)
def outline(L, H, kind, drop=None, parts=1):
    """ridge and lower edge of a claw at t (0 root, 1 point). The ridge is straight within each part, so it is the clean edge of a plate and not a stair of texels"""
    K = KINDS[kind]; dr = K["drop"] if drop is None else drop; ed = nodes(parts); ys = H / 2 - (H * .5 + dr * L) * ed ** K["fall"] if parts > 1 else H / 2 - (H * .5 + dr * L) * ed
    top = lambda t: np.interp(np.clip(t, 0, 1), ed, ys) + np.minimum(t, 0) * (ys[1] - ys[0]) / (ed[1] - ed[0]); return top, lambda t: top(t) - H * np.clip(1 - t, 0, 1.2) ** K["thin"]
def nodes(parts): return np.linspace(0, 1, parts + 1) ** .85
def horn(P, L, top, low, R, kind="knife", seed=0, tone=(.2, .74), out=.06):
    """paint of a claw in its own frame: dark at the root, a lit ridge, a dark lower flank, growth lines that follow the curve, a worn point"""
    t = np.clip(-P[..., 2] / L, -.2, 1); a, b = top(t), low(t); h = np.clip((P[..., 1] - b) / np.maximum(a - b, .05), 0, 1); n = noise(np.floor(h * 4), 0 * t, 0 * t + seed) - .5
    c = tone[0] + tone[1] * rise(t, out - .04, .74) + .1 * n + .17 * rise(h, .74, .96) - .3 * rise(.42 - h, 0, .34) * (1 - .6 * rise(t, .6, 1))
    ring = np.mod(t * L * .62 - .7 * (1 - h) ** 2 + .17 * seed, 1) < .2; c = shade(R, c) * np.where(ring & (t < .72), .9, 1)[..., None]
    chip = (t > .8) & (h < .5) & (noise(np.floor(P[..., 2] * 2), 0 * t, 0 * t + seed + 4) > .6); return np.clip(put(c, chip, c * .88) * (1 - .5 * np.exp(-(np.clip(t - out, 0, 1) / .06) ** 2))[..., None], 0, 255)
def under(P, L, R, seed=0): return shade(R, .1 + .34 * np.clip(-P[..., 2] / L, 0, 1) + .08 * (soft(P, .8, seed) - .5)) * .84
def turned(m, name, par, o, Q, box, f, res):
    """a box with its own turn: box = (x0, x1, y0, y1, z0, z1) round o; f(P, sign): places in the frame of the animal, the side of the face that looks out (9: the upper edge, 0: the other edges)"""
    x0, x1, y0, y1, z0, z1 = box
    def g(x, y, z):
        P = np.stack([x, y, z], -1); d = x.mean() - o[0] - (x0 + x1) / 2; side = np.ptp(x) < 1e-6 and abs(d) > .4 * (x1 - x0); s = np.sign(d) if side else 9 if np.ptp(y) < 1e-6 and y.mean() > o[1] + y1 - .05 else 0; return f((P - o) @ Q.T + o, s)      # an edge one texel thick is flat both ways
    m.bone("~" + name, par, tuple(o), [bar(o[0] + x0, o[0] + x1, o[1] + y0, o[1] + y1, o[2] + z0, o[2] + z1, Paint(g, res))], angles(Q))
def claw(m, name, par, p, L, H, W, R, turn=Z, kind="knife", drop=None, parts=1, back=.6, res=3, seed=0, thick=.3, tone=(.2, .74), out=.06, ways="roof"):
    """back: how far it runs on behind p, inside the toe. parts: lengths, 2 plates each; 2 for a claw much longer than its toe. thick: .3 or more, or the exporter drops the ridge as an edge. out: share of the length hidden in the toe. ways: roof (2 plates a part), or the two tried and left: boxes (2), box+plate (2)"""
    p = A(*p); F_ = rot(*turn); top, low = outline(L, H, kind, drop, parts); out_ = lambda P: horn(P, L, top, low, R, kind, seed, tone, out); own = lambda P: (P - p) @ F_
    if ways != "roof":
        e = .56 if ways == "boxes" else .5; bend = math.degrees(math.atan2(top(0) - H / 2 - (top(e) + low(e)) / 2, L * e)); full = lambda P, s: out_(own(P)); q = F_ @ rot(-bend, 0, 0); turned(m, name + "a", par, p, q, (-W / 2, W / 2, -H / 2, H / 2, -L * e, back), full, res)
        if ways == "boxes": c = p + q @ A(0, 0, -L * e); tip = p + F_ @ A(0, (top(1) + low(1)) / 2, -L); z = unit_(c - tip); x = F_[:, 0]; turned(m, name + "b", par, c, np.stack([x, np.cross(z, x), z], 1), (-W * .28, W * .28, -H * .3, H * .34, -np.linalg.norm(c - tip), .4), full, res); return
        ts = np.linspace(0, 1, 30); lo, hi = low(ts).min(), top(ts).max()
        def cut(P, s): q = own(P); t = -q[..., 2] / L; return put(out_(q), (q[..., 1] > top(t)) | (q[..., 1] < low(t)), NOT) if s else np.full(q.shape, np.nan)
        turned(m, name + "b", par, p, F_, (-thick / 2, thick / 2, lo, hi, -L, 0), cut, res); return
    ed = nodes(parts)
    for i, (t0, t1) in enumerate(zip(ed[:-1], ed[1:])):
        a, b = A(0, top(t0), -L * t0), A(0, top(t1), -L * t1); z = unit_(a - b); up = A(0, z[2], -z[1]); tan = W / 2 / H; run = back if i == 0 else .1; ts = np.linspace(t0 - run / L, t1, 40); q = np.concatenate([np.stack([0 * ts, f(ts), -L * ts], 1) for f in (top, low)]) - a; v, s_ = q @ up * math.hypot(1, tan), q @ z
        for k, n in SIDES:
            ux = unit_(up - A(k * tan, 0, 0)); nx = np.cross(ux, z); Q = F_ @ np.stack([nx, ux, z], 1); o = p + F_ @ a       # x of the box looks right on both; the roof leans outwards as it goes down
            def f(P, s, k=k):
                if not s: return np.full(P.shape, np.nan)
                q = own(P); t = -q[..., 2] / L; c = out_(q - A(0, .1 * H, 0) * (s == 9))
                if s == -k: c = under(q, L, R, seed)
                return put(c, q[..., 1] < low(t), NOT)
            turned(m, f"{name}{'ab'[i] if parts > 1 else ''}{n}", par, o, Q, ((0, thick) if k > 0 else (-thick, 0)) + (v.min(), 0, -np.linalg.norm(a - b), run), f, res)
def unit_(v): return v / np.linalg.norm(v)
# ---- toes and the skin of the hand -------------------------------------------------------------------------------------------------------------
def toe(X, w, y0, y1, zf, zb, bare, hair=None, res=3, fall=.55, seed=0, folds=1.5, pad=None):
    """bare, hair: fn(P, N). zf: its front, zb: its back. fall: how far down the toe the hair hangs, 0 to 1. pad: ramp of the cushion painted under it"""
    def fn(P, N):
        x, y, z = np.moveaxis(P, -1, 0); q = (z - zb) / (zf - zb); u = np.clip((x - X) / (w / 2), -1, 1); h = np.clip((y - y0) / (y1 - y0), 0, 1); c = bare(P, N)
        c = c * (1 - .3 * np.exp(-((np.mod(q * folds * (1 + .1 * seed) + .12 * u ** 2, 1) - .5) / .13) ** 2) * (q < .95))[..., None]
        if hair is not None: lock = np.floor((x if abs(N[0]) < .5 else y) * 1.9 + seed); edge = fall * (.55 + .75 * noise(lane_(lock), 0 * q, 0 * q + seed)) * (.55 + .45 * h); c = blend(c, hair(P, N), rise(edge - q, -.03, .05)); c = c * (1 - .3 * np.exp(-((q - edge - .06) / .06) ** 2))[..., None]
        if pad is not None and abs(N[1]) > .5 and h.mean() < .5: e = (np.abs(u) ** 2.4 + np.abs((q - .55) / .45) ** 2.4) ** (1 / 2.4); return np.clip(np.where((e < .94)[..., None], shade(pad, .85 - .4 * e ** 2), c * .6), 0, 255)
        k = (.52 + .3 * h) if abs(N[0]) > .5 else (1.14 - .5 * np.abs(u) ** 3) if abs(N[1]) > .5 else (.62 + .5 * h) * (1.08 - .45 * np.abs(u) ** 3); return np.clip(c * np.broadcast_to(k, x.shape)[..., None], 0, 255)
    return cube(X, y0, y1, min(zf, zb), max(zf, zb), w, skin(fn, res))
def lane_(q): return np.floor(q)
def spread(P, N, xs, zf, zb, deep=.6, wide=.3):
    """creases between toes that start open at the front and close towards the wrist, a lit tendon over each toe. xs: middles of the toes"""
    x, z = P[..., 0], P[..., 2]; xs = np.sort(A(*xs)); gap = (xs[1:] + xs[:-1]) / 2; f = np.clip((z - zb) / (zf - zb), 0, 1); mid = xs.mean(); xx = mid + (x - mid) / (.72 + .28 * f)
    if abs(N[0]) > .5: return np.ones(x.shape)
    d, e = (np.min(np.abs(xx[..., None] - g), -1) for g in (gap, xs)); return 1 - deep * f ** .7 * np.exp(-(d / (wide * (.6 + .7 * f))) ** 2) + .2 * f ** .5 * np.exp(-(e / (1.4 * wide)) ** 2)
def arch(P, N, y0, y1, zf, zb):
    """the inner sole does not touch: a dark rising curve on the flank between ball and heel, light on the ball and the heel"""
    y, z = P[..., 1], P[..., 2]; q = np.clip((z - zf) / (zb - zf), 0, 1); h = (y - y0) / (y1 - y0); a = .5 * np.clip(np.sin(np.clip((q - .28) / .5, 0, 1) * math.pi), 0, 1)
    return np.ones(y.shape) if abs(N[1]) > .5 else (1 - .34 * rise(a - h, -.2, .12) * (a > .02)) * (.8 + .26 * np.clip(h, 0, 1)) if abs(N[0]) > .5 else .8 + .26 * np.clip(h, 0, 1)
def muscle(P, N, lumps, zc=0, hz=9, top=99, turn_=.36):
    """relief on the flat side of a limb: each lump (y, z, half height, half width, strength) is lit from above and in front and dark below and behind, and the whole limb turns away at its two edges. top: height where the limb goes into the body; there it takes the tone of the body, or it shines as a board"""
    y, z = P[..., 1], P[..., 2]; k = np.ones(y.shape)
    if abs(N[1]) > .7: return k
    if abs(N[0]) > .5:
        for cy, cz, ry, rz, s in lumps: u, v = (z - cz) / rz, (y - cy) / ry; g = np.exp(-u * u - v * v); k = k + s * g * (.12 + 1.2 * v - .55 * u)
        k = k * (1.04 - turn_ * np.clip(np.hypot((z - zc) / hz, np.clip(y - top + 7, 0, 9) / 8), 0, 1.2) ** 2.4)
    return np.clip(k, .4, 1.6)
def relight(c, *ks, res=None):
    """a box that already has the animal's skin: the same paint times factors k(P, N)"""
    old = c[2]; f0 = getattr(old, "f", old)
    def f(x, y, z):
        P = np.stack([x, y, z], -1); q = np.asarray(f0(x, y, z), float); N = np.eye(3)[flat_ax(x, y, z)]
        for k in ks: q = q * np.broadcast_to(k(P, N), x.shape)[..., None]
        return np.clip(q, 0, 255)
    c[2] = Paint(f, res or getattr(old, "res", 1)); c[3] = {}; return c
def bean(c, R, edge, res=2, seed=0):
    """paint for a pad box: a round cushion, its corners in the colour of the hand. c: the box; edge: that colour"""
    a, s = c[0].copy(), c[1].copy(); m_ = a + s / 2
    def f(x, y, z):
        P = np.stack([x, y, z], -1); d = (np.abs((x - m_[0]) / (s[0] / 2)) ** 2.6 + np.abs((z - m_[2]) / (s[2] / 2)) ** 2.6) ** (1 / 2.6); n = soft(P, .9, seed) - .5; k = shade(R, .74 - .34 * np.clip(d, 0, 1) ** 2 + .24 * n)
        k = k * (1 - .16 * (np.abs(np.mod((x - z * .4) * .9 + n, 1) - .5) < .08))[..., None]; k = put(k, d > .97, np.broadcast_to(edge, P.shape) * (.8 + .3 * n)[..., None]) if flat_ax(x, y, z) == 1 else k * .72; return np.clip(k, 0, 255)
    return Paint(f, res)
