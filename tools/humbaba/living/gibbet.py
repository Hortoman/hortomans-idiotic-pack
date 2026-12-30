"""Phase 0: what is left of Humbaba, hung by the wrists from a post of logs, pinned there with the broken hilt. python3 gibbet.py [folder] -> pictures (default /tmp/gibbet)
    M = Humbaba(phase=0); G = post(); E = Eye(M)
    P = hung(M, t, wake, look)                                    a pose; t in seconds, a loop of LOOP; wake 0..1 lifts the head until it faces `look`
    scene(M.B.quads, P.bones(), ..., more=[(G.quads, POST), (E.B.quads, E.at(P, target, open_))])
The post stands behind him, its middle at (0, 0, AXIS); the hilt, its chain, the rope and the nails are part of the post, on the bone "post". Blocks are 11 units, 16 texels, as in the game. A mock drawing: never opened in the game"""
import sys
from moves import *
from mesh import Quad
BLOCK, TALL, AXIS, LOOP = 11.0, 12, 17.0, 6.0
FRONT = AXIS - BLOCK / 2                                       # the side of the post his back is turned to
WRIST = {"R": V(.9, 119.0, FRONT - 3.6), "L": V(-.9, 119.6, FRONT - 1.5)}          # crossed: the long arm in front
POST = {"post": (np.eye(3), np.zeros(3))}
# ---- the post, painted as the game paints: whole texels, few tones
BARK_, RING_, STONE_, MOSS_ = hexs("1b120b", "2a1d11", "3b2a19", "4d3822", "62492d"), hexs("4a3520", "6d5130", "8b6a40", "a5824f", "b89660"), hexs("2f2f30", "474746", "5e5e5b", "777671", "8d8b84"), hexs("2c3a1c", "46562a", "5f7038")
def cell(*k): return np.mod(np.sin(sum(np.asarray(x, float) * m for x, m in zip(k, (127.1, 311.7, 74.7, 53.3)))) * 43758.5453, 1)
def grid(a, b=16): return np.meshgrid(np.arange(a), np.arange(b), indexing="ij")
def bark(seed, light=0.):
    """furrows that run up the log, a knot here and there"""
    i, j = grid(16); r = cell(i, 0 * i, seed); w = np.mod(i + (cell(j // 5, i // 4, seed) > .6), 16); t = .50 + .34 * (cell(w, j // 4, seed) - .5) + .22 * (cell(i, j, seed) - .5) + light; t = np.where((np.mod(w * 5 + seed, 16) < 5) & (cell(w, j // 6, seed + 3) < .8), t - .30, t)
    c = shade(BARK_, t); kx, ky = 3 + int(cell(seed, 1) * 10), 3 + int(cell(seed, 2) * 10); d = np.maximum(np.abs(i - kx), np.abs(j - ky)); return np.where(((d == 2) & (cell(seed, 5) > .55))[..., None], c * 1.3, np.where(((d < 2) & (cell(seed, 5) > .55))[..., None], c * .5, c))
def bare(seed):
    """bark gone: grey dry wood with splits"""
    i, j = grid(16); c = shade(hexs("3a2d1f", "5b4932", "786347", "93805f"), .55 + .5 * (cell(i, j // 7, seed) - .5) + .15 * (cell(i, j, seed) - .5)); return np.where((cell(i, j // 9, seed + 1) < .13)[..., None], c * .45, c)
def rings(seed):
    i, j = grid(16); d = np.maximum(np.abs(i - 7.5), np.abs(j - 7.5)); c = shade(RING_, .55 + .35 * (np.mod(d + .5, 3) < 1.1) - .15 * (np.mod(d + .5, 3) > 2) + .2 * (cell(i, j, seed) - .5)); c = np.where(((np.abs(i - 7.5 + (j - 7.5) * .4) < .7) & (j > 6))[..., None], c * .35, c); return np.where((d > 6.6)[..., None], shade(BARK_, .5 + .4 * (cell(i, j, seed) - .5)), c)
def stone(n, m, seed):
    """rough blocks with moss in the joints"""
    i, j = grid(n, m); row = j // 5; k = (i + row * 4) // 7; e = (np.mod(j, 5) == 0) | (np.mod(i + row * 4, 7) == 0); c = shade(STONE_, .50 + .45 * (cell(k, row, seed) - .5) + .25 * (cell(i, j, seed) - .5)); c = np.where(e[..., None], c * .55, c); return np.where((cell(i // 2, j // 2, seed + 5) > .70 + .25 * (~e))[..., None], shade(MOSS_, cell(i, j, seed)), c)
def plate(B, o, eu, ev, tex, two=False, bone="post"):
    """one flat face with its paint as given; o corner, eu and ev edges, the face looks along eu x ev"""
    q = Quad(); q.o, q.eu, q.ev = (V(*x) for x in (o, eu, ev)); q.n = unit(np.cross(q.eu, q.ev)); q.tex = np.clip(np.array(tex, np.float32), 0, 255); q.f, q.bone, q.res, q.two = None, bone, tex.shape[0] / float(np.linalg.norm(q.eu)), two; B.quads.append(q)
def box(B, c, half, tex, top=None, turn=0, skip=()):
    """four sides and a lid. tex(side) -> texels, first index along, second up; side 0 looks at -z, 1 at +x, 2 at +z, 3 at -x"""
    R = ry(turn); c = V(*c); x, y, z = half
    for k, (n, u, w, d) in enumerate((((0, 0, -1), (-1, 0, 0), x, z), ((1, 0, 0), (0, 0, -1), z, x), ((0, 0, 1), (1, 0, 0), x, z), ((-1, 0, 0), (0, 0, 1), z, x))):
        if k not in skip: n, u = R @ V(*n), R @ V(*u); plate(B, c + n * d - u * w - (0, y, 0), u * 2 * w, (0, 2 * y, 0), tex(k))
    if top is not None: plate(B, c + (0, y, 0) + R @ V(-x, 0, z), R @ V(2 * x, 0, 0), R @ V(0, 0, -2 * z), top)
def post(blocks=TALL):
    """the whole gibbet as one Body on the bone "post": logs, stone foot, rope, nails, the hilt through both wrists and its chain"""
    B = Body(); a = AXIS; top = blocks * BLOCK; wy = WRIST["R"][1]
    for k in range(blocks):
        def side(s, k=k):
            seed = k * 7 + s * 3 + 1; c = bare(seed) if (k, s) in ((3, 0), (6, 0), (6, 1), (4, 2), (8, 3)) else bark(seed); i, j = grid(16); y = (k + (j + .5) / 16) * BLOCK
            if (k, s) in ((3, 0), (6, 0)): c = np.where(((j < 2 + 3 * cell(i // 2, k)) | (j > 13 - 3 * cell(i // 2, k + 9)))[..., None], bark(seed), c)                      # torn off, not cut out
            if s == 0:                                                                       # what ran down from the wrists
                w = np.clip((wy - y) / 6, 0, 1) * np.clip(1.15 - (wy - y) / 78, 0, 1); m = np.exp(-((i - 7.5 - 1.5 * np.sin(y * .11)) / 3.4) ** 2); run = cell(i, 0 * i, 77) * .75 + cell(i, j // 5, k) * .35; c = over(c, (30, 11, 8), np.clip((w * m * 1.6 + run - 1.02) * 3.5, 0, .88))
            c = over(c, (56, 66, 34), np.clip((BLOCK * 1.7 - y) / 14, 0, 1) * (cell(i // 2, j // 2, seed) > .45) * .75); return c * (np.array((1.0, .86, .80, .90))[s] * (1 - .30 * np.clip(1 - y / 9, 0, 1)))[..., None]
        box(B, (0, (k + .5) * BLOCK, a), (5.5, 5.5, 5.5), side, rings(5) if k == blocks - 1 else None)
    f = lambda n, m, sd, d=1.0: (lambda s: stone(n, m, sd + s) * d * (1.0, .86, .8, .9)[s])
    box(B, (0, 2.75, a), (11, 2.75, 11), f(32, 8, 20), stone(32, 32, 31) * 1.05); box(B, (0, 8.25, a), (7.5, 2.75, 7.5), f(22, 8, 40), stone(22, 22, 51) * 1.05)                                                    # the foot: a slab, and a collar on it
    rope = lambda seed: (lambda s: shade(hexs("2a1e10", "5a4526", "80683c", "9c8450"), .55 + .55 * (np.mod(grid(18, 3)[0] + grid(18, 3)[1], 4) < 2) - .25 + .3 * (cell(*grid(18, 3), seed + s) - .5)) * (1.0, .86, .8, .9)[s])
    for i, (y, t) in enumerate(((wy - 5.4, 1), (wy - 3.0, -1.5), (wy + 4.2, 2))): box(B, (0, y, a), (6.0, 1.0, 6.0), rope(i), np.full((2, 2, 3), 70.) * (1, .8, .5), turn=t)
    rust = lambda s: shade(hexs("1d0f0a", "43200f", "6b3516", "8a4e22"), .5 + .7 * (cell(*grid(2, 2), 3 + s) - .5))
    for x, y in ((-3.6, 14.5), (3.4, 41.0), (-3.2, 58.0), (3.8, 71.5), (4.1, 84.0), (-3.9, 125.0)): box(B, (x, y, FRONT - .5), (.7, .7, .7), rust, rust(1))                                                                                 # nails of others before him
    # the broken hilt of phase 1: what is left of the blade goes through both wrists into the wood
    gold, steel, grip_ = metal(hexs("1c140a", "38290f", "584219", "7d6127", "a8894a"), .9), metal(hexs("1c1412", "38271f", "54402f", "6e6156", "938b80"), .9), metal(GRIP_, .7); gold.res = steel.res = grip_.res = 3.2; way = unit(V(-.10, .16, -1)); p = V(0, wy, FRONT); up = V(0, 1, 0); g = p + way * 7.6; t = g + way * 6.2; gx = unit(V(1, .10, 0)) * 4.8; L = B.loft; k = dict(solid=False)
    L("post", [p - way * .6, g], 2.8 * 1.41, steel, 1.2 * 1.41, 4, up, **k); L("post", [g - gx, g - gx * .8, g, g + gx * .8, g + gx], [2.2, 2.2, 2.7, 2.2, 2.2], gold, None, 5, up, (.6, .6), **k); L("post", [g, t], 1.9, grip_, None, 5, up, **k); L("post", [t - way * .4, t + way * .9, t + way * 2.2], [2.6, 3.4, 2.2], gold, None, 6, up, (0, .8), **k)
    c = t + way * 1.4 - (0, 1.2, 0)
    for i in range(5): n = c + (.25 * math.sin(i * 1.9), -3.7, .15); L("post", [c + (0, .5, 0), c + (0, -.5, 0), n + (0, .5, 0), n - (0, .5, 0)], [1.0, 2.1, 2.1, 1.0], steel, .7, 4, V(0, 0, 1) if i % 2 else V(1, 0, .2), **k); c = n
    B.grid = [(np.zeros((4, 4, 4), np.float32), 1.6)] * 3; B.paint(); return B
# ---- the hanging
DEAD = ([(6, 30, 24), (14, 40, 30), (2, 34, 26), (20, 52, 34)], (-9, -3, 3, 10), (10, 20, 20))
def hung(M, t=0.0, wake=0.0, look=(0, 18, -70)):
    """all the weight on the wrists: arms drawn long, shoulders pulled up to the ears, the back sagging away from the post, the head on the chest. t: a breath of wind, loops in LOOP seconds. wake: the head comes up by itself, last the chin; the rest stays dead"""
    s = lambda k=1, a=0.0: math.sin(2 * math.pi * (k * t / LOOP) + a); sw = .7 * s(); w = ease(wake, 0, 1)
    P = M.body((0, 0, 0), (7 + .3 * s(1, .4), 3, 4 + sw), (5, 2, -3), (8, -7, -5), (0, 0, 0), 0, ((-6, 0, -52), (-4, 0, 44)), split=0)
    sh = {n: P.seat("upper" + n) for n in "RL"}; mid = (sh["R"] + sh["L"]) / 2; go = V(1.0, WRIST["R"][1] - 47.0, FRONT - 9.5) - mid; P = M.body(go, (7 + .3 * s(1, .4), 3, 4 + sw), (5, 2, -3), (8, -7, -5), (0, 0, 0), 0, ((-6, 0, -52), (-4, 0, 44)), split=0)
    low = ry(10) @ rz(-12 + .8 * s(1, -.5)) @ rx(-52 + .6 * s(1, -.9))                              # the head as it fell
    if w > 0:
        P.blend(("neck1", "neck2", "head"), low); d = unit(V(*look) - P.at("head", h(0, 1, -4))); d = unit(V(d[0], max(d[1], -.42), d[2])); f = unit(np.cross(V(0, 1, 0), d)); u = np.cross(d, f); face = np.stack((-f, u, -d), 1); up_ = face @ rz(9) @ TILT.T; q = between(low, up_, w) @ rx(-5 * math.sin(math.pi * w)); P.blend(("neck1", "neck2", "head"), q)
    else: P.blend(("neck1", "neck2", "head"), low)
    P.turn("jaw", TILT @ rx(13 - s(1, -1.2) - 6 * w) @ rz(2) @ TILT.T); P.jaw = (0, 0); M.halves(P)                    # whole, hanging a little open, a little crooked
    M.arm(P, "R", WRIST["R"], (V(.30, .95, -.05), V(.1, .05, 1)), DEAD, (-1, 0, -.35)); M.arm(P, "L", WRIST["L"], (V(-.34, .93, -.12), V(-.1, .12, 1)), mixh(DEAD, "limp", .35), (1, -.1, -.3))
    for n, k, dn, fw, pole in (("R", -1, 25.0, 1.0, (-.35, 0, -1)), ("L", 1, 21.0, 2.0, (.3, 0, -1))):
        a = .8 * s(1, -.8 - .5 * k); P.limb(("thigh" + n, "shin" + n), P.seat("thigh" + n) + (k * 1.6 + a * .5, -dn, fw + a * .4), pole); P.aim("meta" + n, V(.04 * k + .012 * a, -1, -.10 - .02 * a), V(0, 0, -1)); P.world("foot" + n, ry(-10 * k) @ rx(-66 + 3 * k + 1.5 * s(1, -1.8 - k)))
    return P
# ---- the eye
class Eye:
    """one yellow eye with a slit, in the socket on his x- side, his own left in the pictures and in the first film (bone "eyeR"). Shut by default: at(P) draws nothing. It does not blink and does not wander: give it the player's head and it looks there"""
    def __init__(s, M):
        s.M = M; b = M.S["eyeR"]; s.c, s.d = b["head"], unit(b["tail"] - b["head"]); s.r = r = 1.25 * Z_; s.c = s.c - TILT @ V(0, .30, 0) + s.d * .25; s.B = B = Body(); X = unit(np.cross(TILT @ V(0, 1, 0), s.d)); Y = np.cross(s.d, X)
        def f(q): l = (q.P - s.c) / r; x, y = l @ X, l @ Y; m = np.hypot(x, y); c = shade(hexs("8a5a04", "e0a80c", "ffd81e", "fff06a", "fffbd0"), 1.02 - .95 * np.clip(m, 0, 1) ** 1.6 + (smooth(q.P, .4, 903) - .5) * .25); return put(c * 1.25, np.abs(x) * 2.6 + np.abs(y) * .62 < .50, np.array((14, 3, 0.)))
        k = np.array((.15, .6, .88, 1.0)); B.loft("eyeR", [s.c + s.d * r * x for x in k], [2 * r * math.sqrt(max(.004, 1 - x * x)) for x in k], mat(f, 9, True), None, 8, TILT @ V(0, 1, 0), solid=False); B.paint()
    def at(s, P, target=(0, 18, -70), open_=0.0):
        """bones for scene(more=...). open_: 0 dark, 1 lit; between, it grows out of the back of the socket"""
        c = P.at("head", s.c); R = P.R["head"]; d = unit(V(*target) - c); f = R @ s.d; g = math.degrees(math.acos(np.clip(f @ d, -1, 1))); d = d if g < 34 else unit(f + (d - f) * 34 / g); Q = frame(d, R @ TILT @ V(0, 1, 0)) @ frame(s.d, TILT @ V(0, 1, 0)).T * max(1e-5, open_); return {"eyeR": (Q, c - R @ s.d * .35 * (1 - open_) - Q @ s.c)}
def pictures(out="/tmp/gibbet", W=560, H=760, only=None):
    from PIL import Image
    out = Path(out); out.mkdir(exist_ok=True); M = Humbaba(phase=0); G = post(); E = Eye(M); Sm, Bm = man(); Mn = Pose(Sm); Mn.root("man", ry(180), V(-15, 9, -56)); eye = Mn.at("skull", (0, 17.5, 0)); print("faces: bones", len(M.B.quads), "post", len(G.quads), "eye", len(E.B.quads), "| texels", M.B.texels(), G.texels(), "| bones", len(M.S.b))
    P0, P1 = hung(M), hung(M, 0, 1.0, eye); print("wrist missed by", {k: round(v, 2) for k, v in P0.miss.items()}, "| shoulders", {n: P0.seat("upper" + n).round(1).tolist() for n in "RL"}, "| lowest", round(min((T[q.bone][0] @ (q.o + (q.eu + q.ev) / 2) + T[q.bone][1])[1] for T in (P0.bones(),) for q in M.B.quads if q.bone[:4] == "foot"), 1))
    def pic(P, y, p, sc, at, w=W, h_=H, open_=0.0): return Image.fromarray(scene(M.B.quads, P.bones(), y, p, sc, w, h_, at, floor=tiles(0), more=[(G.quads, POST), (Bm.quads, Mn.bones())] + ([(E.B.quads, E.at(P, eye, open_))] if open_ else [])))
    c = (0, 66, 4); face = lambda P: P.at("head", h(0, -3, -6)); full = dict(front=(P0, 180, 4, 5.3, c), three_quarter=(P0, 145, 7, 5.3, c), side=(P0, 90, 4, 5.3, c), other=(P0, 222, 5, 5.3, c), face=(P0, 175, -12, 20, face(P0)), hands=(P0, 160, 4, 15, WRIST["R"]), awake=(P1, 180, 4, 5.3, c, W, H, 1.0), eye=(P0, 186, -25, 20, face(P0), W, H, 1.0), awake_face=(P1, 190, -22, 20, face(P1), W, H, 1.0))
    for n, k in full.items():
        if not only or n in only: pic(*k).save(out / f"{n}.png")
    return M, G, E
if __name__ == "__main__": pictures(*sys.argv[1:2])
