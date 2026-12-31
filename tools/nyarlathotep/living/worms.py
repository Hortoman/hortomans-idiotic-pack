"""What comes out of him: seven species on one set of bones, so that every move of leech.py fits them all (his order, 2026-12-31: worms, veins, tentacles, arteries, rotting flesh, entrails, "even some worms of animated feces").
Each has its own outline, not only its own paint. The body hangs on bones f0..f6, one inside each of w0..w6: they carry no motion, only a scale, and that is how a worm gets fatter with every bite (fed 0..3) without a second model.
    python3 worms.py: /tmp/worms.png (all, hungry and full)          python3 worms.py game: models/game/worm_<species>, read back"""
from leech import *
import gore
FATK = (.45, .80, 1.08, 1.18, 1.06, .72, .30); rnd = lambda k, a=1.: math.sin(k * 12.9898 + a * 78.233) * .5 + .5
SPECIES = dict(                                                                                   # thickness at the eight joints, tail first; how much earth sticks to it
    earthworm=((.9, 3.4, 4.4, 4.7, 4.8, 4.6, 4.0, 4.0), .15), palelong=((.5, 2.0, 2.7, 3.0, 3.1, 3.0, 2.9, 3.4), .22), vein=((1.4, 2.0, 2.4, 2.3, 2.7, 2.4, 2.5, 3.2), .10), arm=((.5, 2.2, 3.4, 4.6, 5.6, 6.0, 5.4, 4.8), .08),
    entrail=((3.4, 5.6, 4.2, 6.0, 4.6, 5.6, 4.2, 4.4), .16), rot=((2.0, 5.0, 6.0, 5.4, 6.2, 5.0, 4.4, 4.6), .10), turd=((.4, 3.4, 5.6, 6.6, 6.4, 6.8, 5.8, 5.2), .0))
SKIN = dict(earthworm=lambda: nightcrawler(2.0, (18, 25), .20), palelong=lambda: deepworm(1.7, .9), vein=lambda: artery(4.6), arm=squid, entrail=lambda: gut(.30, 4.6, .7, rise=.012), rot=rotmeat, turd=dung)
HURTS = dict(earthworm="straight lunge", palelong="long lunge, low", vein="drinks quickest", arm="holds on for a second", entrail="leaves a puddle where it dies", rot="bursts into two maggots' worth of stink: slows", turd="its lunge blinds and stinks: nausea for a moment")
class Worm(Leech):
    def __init__(s, kind="earthworm", fed=0, paint=True, red=None):
        s.kind = kind; s.S = Skeleton(); s.B = Skin((-18, -4, -32), (18, 20, 34), .7); a = s.S.add; P = [V(0, 2.6, N * SEG / 2 - SEG * i) for i in range(N + 1)]; s.P = P; W0, dirt = SPECIES[kind]
        for i in range(N): a(f"w{i}", f"w{i-1}" if i else None, P[i], P[i + 1], (0, 1, 0))
        h = P[-1]; [a("jaw" + n, f"w{N-1}", h + V(e * 1.3, 0, 1.6), h + V(e * 1.6, 0, -3.6), (0, 1, 0)) for e, n in ((-1, "R"), (1, "L"))]
        for i in range(N): a(f"f{i}", f"w{i}", P[i], P[i + 1], (0, 1, 0))
        k_ = np.array([1 + fed / 3 * FATK[i] for i in range(N)]); go = s.B.loft; sk = SKIN[kind]; m = lambda i, w: w * k_[i]
        for i in range(N):
            d = P[i + 1] - P[i]; mid = (W0[i] + W0[i + 1]) / 2 * (1.16 if kind in ("entrail", "turd") else 1.05 + .05 * fed / 3); w = [m(i, W0[i]), m(i, mid), m(i, W0[i + 1])]; o = V(math.sin(i * 2.1) * .5, .4 * math.cos(i * 1.7), 0) if kind in ("turd", "rot", "entrail") else V(0, 0, 0)
            go(f"f{i}", [P[i] - d * .10, P[i] + d * .5 + o, P[i + 1] + d * (.08 if i < N - 1 else -.1)], w, sk(), [x * (.80 if kind == "arm" else .94) for x in w], 8 if kind != "vein" else 6, (0, 1, 0), (.6 if i else 0, 0), s0=i * SEG)
        at = lambda z: min(N - 1, max(0, int((P[0][2] - z) / SEG))); WK = [W0[j] * (k_[min(j, N - 1)] + k_[max(j - 1, 0)]) / 2 for j in range(N + 1)]; wd = lambda z: float(np.interp(P[0][2] - z, [SEG * q for q in range(N + 1)], WK)) * .5; thin = lambda i, p, q, r, w, mk, n=4: go(i, [p, q, r], [w, w * .7, .12], mk, None, n, (0, 1, 0), solid=False)
        if kind in ("vein", "palelong", "entrail", "rot"):                                        # the end where it was torn out
            for k in range(5 if kind != "palelong" else 3): g = 2 * math.pi * k / 5 + .4; o = V(math.cos(g), math.sin(g) * .8 + .1, 0); L_ = (6.5, 3.6, 8.4, 3.0, 5.2)[k]; thin("w0", P[0] + o * .4 - V(0, 0, 1.2), P[0] + o * 1.4 + V(0, 0, L_ * .5), P[0] + o * 1.9 + V(0, -.8, L_), 1.3, (artery() if k % 2 else sinew()), 3)
        if kind == "vein":                                                                        # it branches, as it did in the wall of him
            for k in range(9): z = 13 - 3.3 * k; e = 1 if k % 2 else -1; y = wd(z); c = P[at(z)] * 0 + V(e * y * .7, 2.6, z); L_ = 4 + 5 * rnd(k); q = c + V(e * L_ * .6, 1.6 * rnd(k, 2) - .6, 1.5 + L_ * .4); thin(f"w{at(z)}", c, q, q + V(e * L_ * .3, -1.4, L_ * .5), 1.3, (veinblue(5) if k % 3 == 0 else artery(5)), 4); thin(f"w{at(z)}", q, q + V(e * .3, 1.0, L_ * .3), q + V(-e * .5, 1.2, L_ * .7), .8, artery(5), 3)
        if kind == "arm":                                                                         # two rows of suckers, seen when it rears
            for k in range(12): z = -14 + 2.6 * k; r = 1.25 - .07 * k; y = wd(z); [go(f"f{at(z)}", [V(e * y * .52, 2.6 - y * .62, z), V(e * y * .62, 2.6 - y * .98, z)], [r * 1.0, r * 1.45], wetmeat(6) if k < 0 else sinew(.1, 6), None, 6, (0, 0, 1), solid=False) for e in (-1, 1)]
        if kind == "entrail":                                                                     # the apron of fat it hung on trails beside it
            for i in range(1, N - 1): y0, y1 = WK[i] * .42, WK[i + 1] * .42; A, C = P[i] + V(1.0, y0, 0), P[i + 1] + V(1.0, y1, 0); s.B.sheet(f"f{i}", (A, C, C + V(5.4 + 1.4 * math.sin(i * 2), 1.6 - .8 * (i % 2), 0), A + V(5.4 + 1.4 * math.sin(i * 2 - 2), 1.6 - .8 * ((i - 1) % 2), 0)), suet(4.6), 4.6, (-.3, 1, 0))
        if kind == "rot":                                                                         # ribs and splinters came along, and rags of it hang
            for k, (z, L_, x) in enumerate(((11, 5.0, -.5), (6, 3.0, .7), (1, 6.0, -.2), (-4, 3.4, .6), (-9, 4.6, -.4))): i = at(z); y = wd(z); go(f"f{i}", [V(x * .5, 2 + y * .7, z - .6), V(x * 1.4, 2.6 + y + L_ * .5, z + .7), V(x * 3.4, 2.4 + y + L_, z + 3.0)], [1.7, 1.1, .1], whitebone(), [2.4, 1.3, .2], 4, (0, 0, 1), solid=False)
            for k in range(5): z = 10 - 5 * k; e = 1 if k % 2 else -1; y = wd(z); s.B.sheet(f"f{at(z)}", (V(e * y * .8, 3.6, z + 2.4), V(e * y * .8, 3.6, z - 2.2), V(e * (y + 3.6), .5, z - 1.4), V(e * (y + 3.2), .4, z + 2.8)), pelt("out", .6, 4.6, False, True), 4.6, (e * .4, 1, 0))
        if kind == "earthworm": [go(f"w{at(z)}", [V(e * 1.5, .9, z), V(e * 2.3, .1, z + .7)], [.55, .06], glasspaint(), None, 3, (0, 1, 0), solid=False) for z in (12, 8, 4, 0, -4, -8, -12) for e in (-1, 1)]                               # bristles it holds the ground with
        if kind == "turd":
            for k in range(9): g = rnd(k) * 2.4 - 1.2; z = 11 - 3.0 * k; y = wd(z) * .92; c = V(math.sin(g) * y, 2.6 + math.cos(g) * y, z); o = V(math.sin(g), math.cos(g), 0); go(f"f{at(z)}", [c - o * .5, c + o * .75], [1.7, 1.1], cornpaint(), None, 5, (0, 0, 1), solid=False)                              # the corn. There is always corn
            thin("w0", P[0], P[0] + V(.4, 1.6, 2.4), P[0] + V(-.3, 4.4, 2.6), 2.2, dung(), 5)
        dun = kind == "turd"; go(f"w{N-1}", [h + V(0, 0, 3.0), h + V(0, 0, .8)], [min(4.4, W0[-1] * 1.1), 3.4], pitch(.3), [4.4, 4.0], 6, (0, 1, 0), solid=False); c = h + V(0, 0, .6); flat_ = lambda n: lambda u, v: NS(N=np.broadcast_to(n, u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u)
        s.B.face(f"w{N-1}", (c + V(-1.9, -2.4, 0), c + V(1.9, -2.4, 0), c + V(1.9, 2.4, 0), c + V(-1.9, 2.4, 0)), c + V(0, 0, 2), mat(lambda q: put(ramp(gore.RAW, .52 - .62 * np.hypot(q.u * 2 - 1, q.v * 2 - 1)), np.hypot(q.u * 2 - 1, q.v * 2 - 1) > 1.05, NOT), 6, True), flat_(V(0, 0, -1)), 6); f_ = W0[-1] / 4.4
        for e, n in ((-1, "R"), (1, "L")):                                                         # jaws that open sideways
            b = "jaw" + n; go(b, [h + V(e * 1.4, 0, 2.4), h + V(e * 2.4 * f_, 0, -.4), h + V(e * 2.1 * f_, 0, -2.8), h + V(e * 1.0, 0, -4.2)], [1.9, 2.0, 1.6, .7], sk(), [4.4 * f_, 5.8 * f_, 5.4 * f_, 3.0 * f_], 7, (0, 1, 0), (.5, 0), solid=False); K = [h + V(e * 1.35, y * f_, z) for y, z in ((-1.9, 1.2), (1.9, 1.2), (1.8, -3.4), (-1.8, -3.4))]; s.B.face(b, K, sum(K) / 4 + V(e, 0, 0), webface(), flat_(V(-e, 0, 0)), 5)
            for k, (y, z, L) in enumerate(((2.5, -.8, 2.0), (2.3, -2.6, 3.4), (1.3, -4.0, 2.2), (.1, -4.3, 4.0), (-1.1, -4.1, 2.0), (-2.2, -2.8, 3.6), (-2.5, -1.0, 1.8))):
                y *= f_; L *= (1 + .16 * math.sin(k * 2.3 + e)) * (.55 if dun else 1); go(b, [h + V(e * 1.8, y, z + .5), h + V(e * (1.5 - L * .35), y * .96, z - L * .42), h + V(e * (1.3 - L * .62), y * .80, z - L * .72)], [1.5, 1.3, .7] if dun else [.95, .62, .05], cornpaint() if dun else glasspaint(), 1.3 if dun else .8, 4 if dun else 3, (0, 1, 0), solid=False)
        s.B.prune(); s.B.last = dust([(V(0, 3, 16), 12, 1.1), (V(0, 3, -17), 5, .6)])
        if paint: g0, f0 = gore.GRIME[0], gore.FED[0]; gore.GRIME[0], gore.FED[0] = dirt, fed / 3 if red is None else red; s.B.paint(); s.B.few(110); gore.GRIME[0], gore.FED[0] = g0, f0
def cornpaint(): return gore.paint_(lambda q: (ramp(hx("6a3c0c", "b87a1c", "eab93e", "fbe39a"), .62 + .5 * (fb(q.P, .8, 771, 2) - .5) - .3 * np.abs(np.cos(q.th * 1.0))), .3 * np.cos(q.th), 1.2 + 0 * q.th, .9 + 0 * q.th), 6, .5)
if __name__ == "__main__":
    from PIL import Image, ImageDraw, ImageFont; from moves import sand_
    if sys.argv[1:2] == ["game"]:
        import bedrock, json, shutil, tempfile
        for kind in sys.argv[2:] or SPECIES:
            W = Worm(kind); N_ = "nyarlathotep_worm_" + kind; D = HERE / "models/game" / ("worm_" + kind); mv, info = {}, {}
            for k, f in LMOVES.items(): P, x = f(W); mv[k] = (P, len(P) / 30 if x["loop"] else (len(P) - 1) / 30, x["loop"]); info[k] = {a: (np.round(b, 2).tolist() if isinstance(b, np.ndarray) else b) for a, b in x.items()}
            size = bedrock.write(D, N_, W.S, W.B, mv); far = bedrock.check(D, N_, W.S, W.B, mv); X = Worm(kind, red=1.0); t = Path(tempfile.mkdtemp()); bedrock.write(t, N_, X.S, X.B, dict(crawl=mv["crawl"])); same = next(t.glob("*.geo.json")).read_bytes() == next(D.glob("*.geo.json")).read_bytes(); shutil.copy(next(t.glob("*.png")), D / f"{N_}_full.png")
            F = next(D.glob("*.animation.json")); A = json.loads(F.read_text()); pre = next(iter(A["animations"])).rsplit(".", 1)[0]                          # fat1..fat3 are played on top of whatever it does: only the scale of f0..f6
            for g in (1, 2, 3): A["animations"][f"{pre}.fat{g}"] = dict(loop=True, animation_length=1, bones={f"f{i}": dict(scale=[round(1 + g / 3 * FATK[i], 3)] * 2 + [1]) for i in range(N)})
            F.write_text(json.dumps(A, separators=(",", ":"))); (D / f"{N_}.moves.json").write_text(json.dumps(info, separators=(",", ":"))); print(kind, len(W.B.quads), "sheet", size, "full sheet fits:", same, "furthest corner", max(far.values()), flush=True)
        sys.exit()
    G = sand_(); R = []; ft = ImageFont.load_default(34); names = [a for a in sys.argv[1:] if a in SPECIES] or list(SPECIES)
    LABEL = dict(earthworm="earthworm", palelong="pale worm", vein="torn-out vein", arm="sucker arm", entrail="entrail", rot="rotting flesh", turd="the turd")
    for kind in names:
        row = []
        for fed, pose in ((0, crawl), (3, home)):
            W = Worm(kind, fed); T = (pose(W)[0][8] if fed else spring(W)[0][30]).bones(); row.append(scene(W.B.quads, T, 128, 20, 14 if fed else 15.5, 520, 380, (0, 5, 0) if fed else (0, 9.6, 1), G, 2, (104, 92, 88)))
        im = Image.fromarray(np.concatenate(row, 1)); ImageDraw.Draw(im).text((12, 10), LABEL[kind], fill=(240, 230, 214), font=ft); R.append(np.asarray(im)); print(kind, len(W.B.quads), W.B.texels(), flush=True)
    Image.fromarray(np.concatenate([np.concatenate(R[i:i + 2] + ([np.zeros_like(R[0])] if len(R[i:i + 2]) < 2 and len(R) > 1 else []), 1) for i in range(0, len(R), 2)], 0)).save("/tmp/worms.png")
