"""RUNNING IN A CURVE. A planted foot stays put in the world, so under a body that goes round a bend it travels an arc, not a line; and whoever is heavy leans into the bend, or falls out of it.
Each run is drawn twice more, bending both ways at W0 degrees a tick; what the game gets is only half the difference (the clip `lean`: turns and places of the main bones, NEVER a size), laid over the run with a weight from -1 to 1 (qol:lean). One small clip for every bend.
    bent(g) and bank(A, n) stand in the gaits and do nothing while CURVE is 0"""
import math, numpy as np
CURVE = 0.0                                                             # degrees a tick, + is the way the game's yaw grows (towards +x of the drawing)
W0 = {1: dict(run=2.2, walk=2.4), 2: dict(run=3.4, walk=1.1), 4: dict(run=4.0, walk=1.5)}          # no foot can stay under a body that turns more than some 45 degrees over it: W0 <= 45 / (seconds it stands * 20)
BANK = 1.0
def V(*a): return np.array(a, float)
class Arc:
    def __init__(s, g): s.g = g; s.w = math.radians(CURVE) * 20
    def __getattr__(s, k): return getattr(s.g, k)
    def off(s, p, half, tau):
        """by how much the arc leaves the line, tau seconds after the middle of the stand"""
        v, w = s.g.speed, s.w; f = w * tau; c, z = math.cos(f), math.sin(f); m = p + V(0, 0, v * half); x, y = m[0] - v / w * (1 - c), m[2] + v / w * z; return V(x * c + y * z, 0, -x * z + y * c) - V(m[0], 0, m[2] + v * tau)
    def foot(s, name, t):
        g = s.g; p, down, x, d = g.foot(name, t); F = g.limbs[name]; t %= g.loop; F = [(a + k * g.loop, b + k * g.loop, q, h) for k in (-1, 0, 1) for a, b, q, h in F]; i = max(j for j, f in enumerate(F) if f[0] <= t + 1e-9); a, b, q, _ = F[i]; h = (b - a) / 2
        if t < b: return p + s.off(q, h, t - a - h), down, x, d
        a1, b1, q1, _ = F[i + 1]; e = (t - b) / (a1 - b); e = e * e * (3 - 2 * e); h1 = (b1 - a1) / 2; return p + s.off(q, h, h) * (1 - e) + s.off(q1, h1, -h1) * e, down, x, d
def bent(g): return Arc(g) if CURVE else g
def bank(A):
    if not CURVE: return
    k = 1 if CURVE > 0 else -1; plain = A.curve; add = dict(body=(2.2 * k, -.8, 0, 0, -5 * k, -9 * k), chest=(0, -8 * k, -4 * k), head=(0, -12 * k, 7 * k))
    A.curve = lambda key, late=0.0, soft=None, src=None: plain(key, late, soft, src) + (BANK * np.array(add[key], float) if key in add and src is None else 0)
BONES = ("hips", "spine", "chest", "neck1", "neck2", "head", "clavR", "clavL", "upperR", "upperL", "midL", "foreR", "foreL", "handR", "handL", "thighR", "thighL", "shinR", "shinL", "metaR", "metaL", "footR", "footL")
def half_difference(plus, minus, straight, n):
    """two clips of the same length -> the layer. Turns are compared the short way round, both measured from the straight run"""
    from seegame import value
    out = {}; worst = (0, "")
    for b in BONES:
        ch = {}
        for c in ("rotation", "position"):
            K = [k["bones"].get(b, {}).get(c) for k in (plus, minus, straight)]
            if all(k is None for k in K): continue
            S = [np.array([value(k, i / 20, (0, 0, 0)) for i in range(n + 1)]) for k in K]
            if c == "rotation":                                         # one and the same turn can be written in two ways, (x, y, z) and (x + 180, 180 - y, z + 180): the one nearer to the straight run
                near = lambda q: S[2] + (q - S[2] + 180) % 360 - 180
                def best(q): a, b = near(q), near(np.stack((q[:, 0] + 180, 180 - q[:, 1], q[:, 2] + 180), 1)); return np.where(np.abs(a - S[2]).sum(1, keepdims=True) <= np.abs(b - S[2]).sum(1, keepdims=True), a, b)
                S = [best(q) for q in S[:2]]
            d = (S[0] - S[1]) / 2; d[-1] = d[0]
            if c == "rotation": wild = np.abs(d).max(1) > 30; d[wild] = 0 if wild.all() else np.stack([np.interp(np.flatnonzero(wild), np.flatnonzero(~wild), d[~wild, k]) for k in range(3)], 1); print(f"   {b}: {wild.sum()} pictures too wild, bridged") if wild.any() else None; top = float(np.abs(d).max())
            if c == "rotation": worst = max(worst, (round(top), b))
            if top > .15: ch[c] = {f"{i / 20:.2f}": [round(float(v), 2) for v in d[i]] for i in ([*range(0, n, 2 if n > 80 else 1)] + [n])}
        if ch: out[b] = ch
    print("   lean: biggest turn", worst); return {"loop": True, "animation_length": plus["animation_length"], "bones": out}
