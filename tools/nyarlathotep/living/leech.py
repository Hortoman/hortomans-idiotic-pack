"""What he sheds: a piece of the thing in his chest, as long as two blocks, that goes on by itself. It lies curled, it draws itself back like a spring, it trembles, and then all of it is where you were.
A body is a line of points on the ground, tail first; the bones lie along it (lay). Moves as in moves.py: 30 pictures a second, travel forward (-z).
    W = Leech(); LMOVES[name](W) -> (poses, info)          python3 leech.py [fat]: sheets in /tmp/leech; python3 leech.py game [fat]: files of the game, read back"""
from king import *
from mummy import *; from flesh import curve; sys.path.insert(0, str(HERE))
from scipy.interpolate import PchipInterpolator as Pc
gore.GRIME[0] = .18                                                                              # cleaner than their mother: on brown earth one must SEE them
N, SEG = 7, 5.0
class Leech:
    def __init__(s, paint=True, fat=False, kind="dark"):
        """fat: after it has drunk. Same bones, same moves, another skin: stretched thin, and what it took shines through"""
        s.S = Skeleton(); s.B = Skin((-16, -4, -30), (16, 16, 30), .7); a = s.S.add; P = [V(0, 2.6, N * SEG / 2 - SEG * i) for i in range(N + 1)]; s.P = P
        for i in range(N): a(f"w{i}", f"w{i-1}" if i else None, P[i], P[i + 1], (0, 1, 0))
        h = P[-1]; [a("jaw" + n, f"w{N-1}", h + V(e * 1.3, 0, 1.6), h + V(e * 1.6, 0, -3.6), (0, 1, 0)) for e, n in ((-1, "R"), (1, "L"))]
        skin_ = dict(dark=lambda: nightcrawler(2.2, (12, 21), .24), pale=lambda: deepworm(2.0, .8), gut=lambda: gut(.40, 4.6, .7, rise=.012), blood=lambda: sinew(.6, 4.6), fed=lambda: artery())["fed" if fat else kind]       # one body, several animals
        go = s.B.loft; W = (2.0, 5.4, 9.0, 10.6, 9.8, 7.4, 5.4, 4.6) if fat else (2.0, 3.4, 4.5, 5.0, 4.9, 4.4, 4.0, 4.4); hot = lambda q: np.clip(1 - np.abs(q[..., 2] - (2 if fat else -8)) / (15 if fat else 12), 0, 1) * (.95 if fat else .52)
        for i in range(N):
            d = P[i + 1] - P[i]; go(f"w{i}", [P[i] - d * .10, P[i] + d * .5, P[i + 1] + d * (.08 if i < N - 1 else -.1)], [W[i], (W[i] + W[i + 1]) / 2 + .3, W[i + 1]], skin_(), [W[i] * .92, (W[i] + W[i + 1]) / 2 + .2, W[i + 1] * 1.05], 8, (0, 1, 0), (.6 if i else 0, 0), s0=i * SEG)
        for k, (z, h_, x_) in enumerate(((10, 3.4, -.5), (4.5, 1.6, .6), (-1, 2.8, .1), (-7, 1.4, -.4))): i = min(N - 1, int((P[0][2] - z) / SEG)); y_ = float(np.interp(P[0][2] - z, [SEG * a for a in range(N + 1)], W)) * .42; go(f"w{i}", [V(x_ * .4, y_ + 1.4, z - .4), V(x_, y_ + 2.8 + h_ * .5, z + .8), V(x_ * 2, y_ + 2.6 + h_, z + 2.6)], [1.5, 1.0, .1], whitebone(), [2.4, 1.3, .2], 4, (0, 0, 1), solid=False)                                                                    # splinters of his backbone that came away with it
        for k in range(5): a = 2 * math.pi * k / 5 + .4; o = V(math.cos(a), math.sin(a) * .8 + .1, 0); L_ = (5.5, 3.2, 6.8, 2.6, 4.4)[k]; go("w0", [P[0] + o * .5 - V(0, 0, 1.2), P[0] + o * 1.3 + V(0, 0, L_ * .5), P[0] + o * 1.5 + V(0, -.8, L_)], [1.4, .8, .08], (artery() if k % 2 else sinew()), None, 3, (0, 1, 0), solid=False)                                                                                                  # the end where it was torn out
        go(f"w{N-1}", [h + V(0, 0, 3.0), h + V(0, 0, .8)], [4.4, 3.4], pitch(.3), [4.8, 4.4], 6, (0, 1, 0), solid=False); c = h + V(0, 0, .6)
        s.B.face(f"w{N-1}", (c + V(-1.9, -2.4, 0), c + V(1.9, -2.4, 0), c + V(1.9, 2.4, 0), c + V(-1.9, 2.4, 0)), c + V(0, 0, 2), mat(lambda q: put(ramp(FIRE, .56 - .62 * np.hypot(q.u * 2 - 1, q.v * 2 - 1)), np.hypot(q.u * 2 - 1, q.v * 2 - 1) > 1.05, NOT), 6, True), lambda u, v: NS(N=np.broadcast_to(V(0, 0, -1), u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 6)                                                                            # the throat
        for e, n in ((-1, "R"), (1, "L")):                                                         # the mouth stands upright, so the jaws open sideways
            b = "jaw" + n; go(b, [h + V(e * 1.4, 0, 2.4), h + V(e * 2.4, 0, -.4), h + V(e * 2.1, 0, -2.8), h + V(e * 1.0, 0, -4.2)], [1.9, 2.0, 1.6, .7], skin_(), [4.4, 5.8, 5.4, 3.0], 7, (0, 1, 0), (.5, 0), solid=False)
            B_ = V(e * 1.35, 0, -1.2); K = [h + V(e * 1.35, y, z) for y, z in ((-1.9, 1.2), (1.9, 1.2), (1.8, -3.4), (-1.8, -3.4))]; s.B.face(b, K, sum(K) / 4 + V(e, 0, 0), webface(), lambda u, v, e=e: NS(N=np.broadcast_to(V(-e, 0, 0), u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 5)
            for k, (y, z, L) in enumerate(((2.5, -.8, 2.0), (2.3, -2.6, 3.4), (1.3, -4.0, 2.2), (.1, -4.3, 4.0), (-1.1, -4.1, 2.0), (-2.2, -2.8, 3.6), (-2.5, -1.0, 1.8))): L *= 1 + .16 * math.sin(k * 2.3 + e); go(b, [h + V(e * 1.8, y, z + .5), h + V(e * (1.5 - L * .35), y * .96, z - L * .42), h + V(e * (1.3 - L * .62), y * .80, z - L * .72)], [.95, .62, .05], glasspaint(), .8, 3, (0, 1, 0), solid=False)
        s.B.prune(); s.B.last = dust([(V(0, 3, 16), 12, 1.1), (V(0, 3, -17), 5, .6)]); (s.B.paint() and s.B.few(90)) if paint else None
def webface(): return paint_(lambda q: (ramp(hx("12040a", "4a1016", "9a2c1c", "e07a30"), .62 - .7 * np.abs(q.u * 2 - 1) + .5 * (fb(q.P, .8, 161, 2) - .5)), .3 * fb(q.P, .7, 163, 2), 1.4 + 0 * q.u), 5, 0)
def lay(W, C, gape=0.0, roll=0.0, up=(0, 1, 0)):
    """the bones on a line: as much of it as he is long, measured from the head back"""
    Q = curve(C, 60)[::-1]; a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; at = lambda x: np.array([np.interp(x, a, Q[:, k]) for k in range(3)]) + (0 if x <= a[-1] else (Q[-1] - Q[-6]) / np.linalg.norm(Q[-1] - Q[-6]) * (x - a[-1])); X = [at(SEG * (N - i)) for i in range(N + 1)]; P = Pose(W.S); f = np.array(up, float); p = X[0]
    for i in range(N):
        d = unit(X[i + 1] - p); f = unit(np.array(up, float) * .5 + f * .5 - d * (d @ f) * .5); R = spin(d, roll * (i + 1) / N) @ frame(d, f) @ W.S[f"w{i}"]["F"].T; (P.root if i == 0 else lambda n, R, h: P.world(n, R))(f"w{i}", R, p); p = P.tail(f"w{i}")
    P.turn("jawR", ry(gape)); P.turn("jawL", ry(-gape)); return P
def play(W, n, C, gape=((0, 4),), roll=((0, 0),), loop=False, travel=None, shiver=None):
    """C: [(picture, five or more points)]"""
    k = lambda ks: Pc([a for a, _ in ks], np.array([b for _, b in ks], float), axis=0)(np.clip(np.arange(n), ks[0][0], ks[-1][0])) if len(ks) > 1 else np.repeat(np.array([ks[0][1]], float), n, 0); X, G, Ro = k(C), k(gape), k(roll); out = []
    for i in range(n):
        c = X[i].copy()
        if shiver and shiver[0] <= i < shiver[1]: c[-3:, 0] += .7 * math.sin(i * 2.9); c[-2:, 1] += .4 * math.sin(i * 3.7)
        c[:, 1] = np.maximum(c[:, 1], 2.3); out.append(lay(W, c, float(G[i]), float(Ro[i])))
    return out, dict(loop=loop, travel=np.zeros(n) if travel is None else k(travel))
LIE = ((5, 2.4, 17), (-6, 2.4, 13), (5, 2.5, 5), (-4, 2.5, -4), (0, 3.4, -13)); REAR = ((5, 2.4, 9), (-4, 2.4, 9), (-4, 2.5, 2), (1, 6, 1), (2, 14, 6), (0, 18, -1)); LIE6 = ((5, 2.4, 17), (-5, 2.4, 14), (4, 2.5, 7), (-3, 2.5, 0), (2, 2.6, -7), (0, 3.4, -14))
def fall(W, n=62):
    """torn off: it hits the floor, thrashes, and finds out which end is the head"""
    F = lambda s, h=2.4: ((s * 9, h, 9), (s * 2, h + 1, 15), (-s * 8, h, 6), (-s * 3, h, -5), (s * 7, h + 1.5, -3), (s * 3, h + 3, -13)); return play(W, n, [(0, ((1, 5, 18), (0, 7, 12), (0, 8, 5), (0, 7, -2), (0, 5, -9), (0, 3, -16))), (6, F(1)), (12, F(-1.1)), (18, F(1.2)), (25, F(-1)), (33, F(.7)), (44, LIE6), (n - 1, LIE6)], gape=[(0, 10), (8, 46), (16, 10), (24, 40), (40, 6)], roll=[(0, 0), (8, 70), (16, -80), (25, 50), (40, 0)])
def crawl(W, n=32):
    """it does not glide, it hauls itself: the back rises, the head reaches, the tail is fetched"""
    out = []
    for i in range(n):
        u = i / n; X = []
        for j in range(9): s_ = j / 8; ph = 2 * math.pi * (u - s_ * .85); X.append((5.6 * math.sin(ph) * (1 - .65 * s_ ** 3), 2.4 + 3.4 * max(0, math.sin(2 * ph + 1)) * math.sin(math.pi * s_), 15 - 30 * s_ + 1.6 * math.cos(2 * math.pi * u)))
        X[-1] = (X[-1][0], 4.6 + 1.2 * math.sin(2 * math.pi * u), X[-1][2]); out.append(lay(W, X, 7 + 6 * math.sin(2 * math.pi * u)))
    return out, dict(loop=True, travel=np.arange(n) / n * 16.0)
def spring(W, n=88, hold=0):
    """gathers itself (0 to 20), draws the head back over its own coils and trembles (20 to 36: this is the warning), goes (37 to 45), lies there emptied (46 to 72: this is your turn)"""
    h = hold; n += h; far = 82; fly = ((0, 7, 19), (0, 10, 12), (0, 12, 4), (0, 13, -4), (0, 12.5, -11), (0, 11, -18)); hit = ((1, 3, 18), (-1, 5, 12), (1, 4, 5), (0, 3, -2), (0, 2.5, -9), (0, 2.4, -16)); slack = ((5, 2.4, 16), (-3, 2.4, 13), (3, 2.4, 6), (-2, 2.4, -1), (3, 2.4, -7), (1, 2.3, -14)); deep = ((5, 2.4, 9), (-4, 2.4, 9), (-4, 2.6, 3), (0, 7, 4), (3, 13, 11), (0, 15, 4))
    P, x = play(W, n, [(0, LIE6), (18, REAR), (33 + h, REAR), (37 + h, deep), (40 + h, ((3, 5, 17), (-2, 8, 12), (1, 11, 5), (0, 13, -3), (0, 14, -10), (0, 13, -17))), (43 + h, fly), (48 + h, hit), (55 + h, slack), (72 + h, slack), (n - 1, LIE6)], gape=[(0, 6), (16, 8), (30 + h, 30), (37 + h, 14), (41 + h, 58), (46 + h, 58), (48 + h, 0), (72 + h, 3), (n - 1, 6)], travel=[(0, 0), (37 + h, 0), (39 + h, 8), (47 + h, far), (52 + h, far + 6), (n - 1, far + 6)], shiver=(20, 37 + h)); x.update(tell=(14, 37 + h), hits=[(40 + h, 48 + h, "head")], open=(50 + h, 74 + h)); return P, x
def twice(W):
    """from the second body on: the same spring, but it holds the tremble longer, and you will have rolled"""
    return spring(W, hold=11)
def wither(W, n=54):
    """dies as worms do: it knots itself, and then the knot lets go"""
    K = ((2, 2.4, 5), (7, 3, 1), (2, 5, -5), (-5, 4, -3), (-4, 6, 4), (2, 7, 3)); return play(W, n, [(0, LIE6), (5, ((8, 3, 12), (-6, 8, 9), (3, 12, 2), (-3, 10, -4), (4, 8, -8), (0, 14, -9))), (15, K), (32, K), (44, ((4, 2.3, 9), (7, 2.3, 3), (3, 2.3, -4), (-4, 2.3, -3), (-5, 2.4, 4), (1, 2.4, 5))), (n - 1, ((4, 2.3, 9), (7, 2.3, 3), (3, 2.3, -4), (-4, 2.3, -3), (-5, 2.4, 4), (1, 2.4, 5)))], gape=[(0, 10), (5, 60), (15, 20), (36, 4)], roll=[(0, 0), (15, 60), (44, 110)])
def feast(W, n=48):
    """it has you. The mouth is at (0, 18, -14) and stays there (the game hangs it on the player); the rest of it hangs down, and swallows: a lump runs from the head to the tail, twice in a round"""
    out = []
    for i in range(n):
        u = i / n; w = lambda p, f=1: math.sin(2 * math.pi * (f * u + p)); g = max(0, w(0, 2)); X = [(3.5 * w(.1), 2.6 + 1.5 * max(0, w(.4)), 6 + 2 * w(.2)), (2.5 * w(.2), 5.5, 4 + 1.5 * w(.3)), (2 * w(.3), 9.5 + g, 1.5 + 2.4 * w(.35, 2)), (1.4 * w(.4), 14 + g, -3 + 1.8 * w(.2, 2)), (0, 18, -8 + .8 * g), (0, 18, -14)]; out.append(lay(W, X, 34 - 20 * g, 10 * w(.1)))
    return out, dict(loop=True, travel=np.zeros(n), drinks=[0, n // 2])
def home(W, n=44):
    """full: it drags itself back to him, slower than you walk. This is the time to kill it, or he gets it back"""
    out = []
    for i in range(n):
        u = i / n; push = .5 - .5 * math.cos(2 * math.pi * u); X = []
        for j in range(9): s_ = j / 8; X.append((3.0 * math.sin(2 * math.pi * (u - s_ * .7)) * (1 - .4 * s_), 4.4 + 2.4 * math.sin(math.pi * s_) * (.4 + .6 * math.sin(2 * math.pi * (u - s_) + .6)), 15 - 30 * s_ + 2.4 * math.cos(2 * math.pi * u) * (1 - s_)))
        X[-1] = (X[-1][0], 5.4 - 1.6 * push, X[-1][2]); out.append(lay(W, X, 6 + 10 * push))
    return out, dict(loop=True, travel=np.arange(n) / n * 9.0)
def burst(W, n=66):
    """from the third body on they go into the floor and come up under you. At 0 the mouth is still below the ground (the game shows the earth heave for .7 s first); it stands up out of it to the height of your chest, shuts, and falls over"""
    up = lambda y0, y1, x=0., b=0.: tuple((x * math.sin(k * 1.3), y0 + (y1 - y0) * k / 5, b * (k / 5) ** 2) for k in range(6)); L6 = LIE6; ks = [(0, up(-44, -9)), (5, up(-26, 9, .6)), (10, up(-9, 26, .8)), (15, up(-4, 31, 1.4, -2)), (21, up(-3, 29, 2.0, -7)), (29, ((3, -1, 5), (-2, 9, 3), (1, 17, -1), (0, 18, -8), (0, 13, -14), (0, 6, -18))), (35, ((4, 2, 12), (-3, 3, 9), (3, 4, 3), (-2, 3, -4), (1, 2.6, -11), (0, 2.6, -18))), (52, L6), (n - 1, L6)]
    X = Pc([a for a, _ in ks], np.array([b for _, b in ks], float), axis=0)(np.arange(n)); G = Pc((0, 6, 11, 14, 21, 35, 52, n - 1), (20, 56, 60, 0, 0, 24, 8, 6))(np.arange(n)); return [lay(W, x, float(g), 0, (0, .25, 1)) if i < 29 else lay(W, x, float(g)) for i, (x, g) in enumerate(zip(X, G))], dict(loop=False, travel=np.zeros(n), tell=(0, 5), hits=[(6, 14, "head")], open=(22, 58))
def enter(W, n=40):
    """home: it rears up against him, bores in with the head and is gone, tail last. The game takes it away at the end; he heals at picture 26"""
    X = Pc((0, 8, 14, 20, 27, n - 1), np.array([LIE6, ((3, 2.4, 14), (-3, 3, 11), (2, 5, 5), (0, 12, 1), (0, 20, -2), (0, 26, -7)), ((2, 2.4, 12), (-2, 4, 8), (1, 9, 3), (0, 17, -2), (0, 24, -9), (0, 27, -17)), ((1, 4, 8), (-1, 8, 3), (0, 14, -2), (0, 21, -8), (0, 26, -16), (0, 28, -25)), ((1, 12, 2), (-1, 16, -3), (0, 21, -9), (0, 25, -16), (0, 28, -24), (0, 29, -33)), ((0, 22, -12), (0, 24, -18), (0, 26, -24), (0, 28, -31), (0, 29, -38), (0, 30, -46))], float), axis=0)(np.arange(n)); G = Pc((0, 8, 13, 16, n - 1), (6, 50, 54, 8, 4))(np.arange(n)); return [lay(W, x, float(g), 22 * math.sin(i * .9) * (i > 14), (0, 1, .4)) for i, (x, g) in enumerate(zip(X, G))], dict(loop=False, travel=np.zeros(n), heals=26)
def nip(W):
    """the second and third leap: shorter, straight out of the lying down. The warning is as long as before"""
    P, x = spring(W); k = np.r_[0:9:2, 12:88]; f = lambda v: int(np.searchsorted(k, v)); return [P[i] for i in k], dict(loop=False, travel=x["travel"][k] * .8, tell=(f(16), f(37)), hits=[(f(40), f(48), "head")], open=(f(50), f(74)))
LMOVES = dict(enter=enter, nip=nip, burst=burst, fall=fall, crawl=crawl, spring=spring, late=twice, feast=feast, home=home, wither=wither)
if __name__ == "__main__":
    from PIL import Image; from moves import sand_, shifted
    fat = "fat" in sys.argv; KIN = [a for a in sys.argv if a in ("pale", "gut", "blood")]; kind = KIN[0] if KIN else "dark"; sys.argv = [a for a in sys.argv if a != "fat" and a not in KIN]; W = Leech(fat=fat, kind=kind); print("faces", len(W.B.quads), "bones", len(W.S.b)); G = sand_(); out = Path("/tmp/leech" + "_fat" * fat); out.mkdir(exist_ok=True); LMOVES = {k: LMOVES[k] for k in (("home", "feast", "wither") if fat else LMOVES)}
    if sys.argv[1:] == ["board"]:
        P = Pose(W.S); P.root("w0", np.eye(3), W.S["w0"]["head"]); P.turn("jawR", ry(24)); P.turn("jawL", ry(-24)); T = P.bones(); Image.fromarray(np.concatenate([scene(X.B.quads, T, 128, 24, 12, 420, 400, (0, 3, -2), G, 2, (74, 62, 62)) for X in [W] + [Leech(kind=k) for k in ("pale", "gut", "blood")] + [Leech(fat=True)]], 1)).save("/tmp/leeches.png"); sys.exit()
    if sys.argv[1:] == ["skins"]:                                                                  # the other skins on the same model: only the sheet differs, and this checks that it does
        import bedrock, tempfile, shutil; D = HERE / "models/game/leech"; geo = next(D.glob("*.geo.json")).read_bytes()
        for k in ("pale", "gut", "blood"): X = Leech(kind=k); t = Path(tempfile.mkdtemp()); bedrock.write(t, "nyarlathotep_leech", X.S, X.B, dict(crawl=(crawl(X)[0], 32 / 30, True))); print(k, "same model:", next(t.glob("*.geo.json")).read_bytes() == geo); shutil.copy(next(t.glob("*.png")), D / f"nyarlathotep_leech_{k}.png")
        sys.exit()
    if sys.argv[1:] == ["game"]:
        N_ = "nyarlathotep_leech" + "_fat" * fat; import bedrock, json; mv, info = {}, {}
        for k, f in LMOVES.items(): P, x = f(W); mv[k] = (P, len(P) / 30 if x["loop"] else (len(P) - 1) / 30, x["loop"]); info[k] = {a: (np.round(b, 2).tolist() if isinstance(b, np.ndarray) else b) for a, b in x.items()}
        D = HERE / "models" / "game" / ("leech" + "_fat" * fat); print("sheet", bedrock.write(D, N_, W.S, W.B, mv), "furthest corner", bedrock.check(D, N_, W.S, W.B, mv)); (D / f"{N_}.moves.json").write_text(json.dumps(info, separators=(",", ":"))); sys.exit()
    for k, f in LMOVES.items():
        P, x = f(W); T = x["travel"]; idx = np.linspace(0, len(P) - 1, 12 if not x["loop"] else 6).round().astype(int); ims = [scene(W.B.quads, shifted(P[i], -T[i] * (not x["loop"])), 125, 14, 5.2, 420, 260, (0, 8, -26 if not x["loop"] else 0), G, 2, (74, 62, 62)) for i in idx]; Image.fromarray(np.concatenate([np.concatenate(ims[a:a + 6], 1) for a in range(0, len(ims), 6)], 0)).save(out / f"{k}.png")
    P = Pose(W.S); P.root("w0", np.eye(3), W.S["w0"]["head"]); P.turn("jawR", ry(24)); P.turn("jawL", ry(-24)); T = P.bones(); Image.fromarray(np.concatenate([scene(W.B.quads, T, y, p, sc, 560, 420, at, G if p > 0 else None, 2, (104, 98, 100)) for y, p, sc, at in ((180, 4, 26, (0, 4, -14)), (142, 14, 15, (0, 3, -6)), (92, 6, 12, (0, 4, 0)))], 1)).save(out / "body.png")
