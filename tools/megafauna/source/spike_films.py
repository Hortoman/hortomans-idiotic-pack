"""Spike T25: the two weak attacks, today's and the proposed one side by side. Previews only.
uv run -q --with pillow --with numpy python spike_films.py [megatherium|palorchestes] [--strip]"""
import sys, tempfile
from films import *
from PIL import ImageDraw, ImageFont
MUD = human((104, 78, 54), (88, 64, 44), (78, 58, 42), None)
def spray(p, u, n, seed, way, v=60, up=46, spread=20, size=3, col=dirt, g_=120):
    """earth thrown one way, u in seconds"""
    if u < 0 or u > 1: return []
    g = np.random.default_rng(seed); o = []
    for i in range(n):
        d = A(g.uniform(-1, 1) * spread, g.uniform(.45, 1) * up, way * g.uniform(.5, 1) * v); q = A(*p) + d * u + A(0, -g_ * u * u / 2, 0); s = size * g.uniform(.5, 1.2)
        if q[1] > -1: o.append((rot(u * 500 * g.uniform(-1, 1), u * 300, 0), q, [cube(0, -s / 2, s / 2, -s / 2, s / 2, s, col)]))
    return o
def down(m, P, b, ahead, curl=0):
    """both hands on the ground, `ahead` units before where they stand"""
    P = legs(m, P, b, 0, 2 * ahead, 0, seq={"FL": 0, "FR": 0})
    for c in ("FL3", "FR3"): P[c] = ((P[c][0][0] + curl, *P[c][0][1:]), P[c][1])
    return P
def hind(m, P, b): return legs(m, P, b, .32, 0, 0, seq={"HL": 0, "HR": 0})
def hook_and_fall():
    m = beast("megatherium"); T = 92; b = base("megatherium"); fr = []
    b2 = lambda **k: {**b, **k}
    reach = b2(body=(r(9)[0], (0, 2, 8)), chest=r(8), neck=r(-12), head=r(-4), jaw=r(-14), FL=r(74, 22, 0), FR=r(74, -22, 0), FL2=r(8), FR2=r(8), FL3=r(-34), FR3=r(-34), tail0=r(-6))
    bite = down(m, b2(body=(r(-7)[0], (0, -5, -10)), chest=r(-5), neck=r(2), head=r(6), jaw=r(-10)), b, 34, -16); rake = down(m, b2(body=(r(4)[0], (0, -1, 9)), chest=r(-3), neck=r(-10), jaw=r(-18)), b, 2, -30)
    top = {**ME.UP, "body": (ME.UP["body"][0], (0, 0, 4)), "FL": r(112, 16, 0), "FR": r(112, -16, 0), "FL2": r(12), "FR2": r(12), "FL3": r(-20), "FR3": r(-20), "jaw": r(-24), "head": r(-12)}
    slam = down(m, b2(body=(r(-9)[0], (0, -7, -14)), chest=r(-7), neck=r(14), head=r(8), jaw=r(-26), tail0=r(20), tail1=r(14), tail2=r(10)), b, 26); low = down(m, b2(body=(r(-4)[0], (0, -3, -8)), chest=r(-3), neck=r(6), tail0=r(6)), b, 22)
    zs = ((-18, -96), (2, -104), (20, -92))
    for i in range(T):
        P = key(i, (6, b), (13, reach), (15, reach), (18, bite), (25, rake), (28, rake), (40, top), (45, top), (50, slam), (53, slam), (62, low), (80, b)); u = (i - 50) * .05; shake = 2.4 * math.sin(i * 2.4) * math.exp(-u * 7) if u >= 0 else 0
        it = shade(0, 2, 36, 84) + world("megatherium", m, hind(m, P, b))
        for k, (x, z) in enumerate(zs):
            z1 = z + .5 * min(i, 16) * -1; pull = ease(16, 23, i); zz = z1 + (-54 - z1) * pull
            if i < 50: it += folk(HURT if 17 <= i < 24 else ZOMBIE, shamble(i / 12) if i < 17 or i > 30 else {"aL": r(150, 0, -30), "aR": r(150, 0, 30), "lL": r(26), "lR": r(-18)}, x, zz, 0 if i < 17 else 180, 3 * math.sin(math.pi * pull))
            else: it += fly(u, x, -54, x * 1.6, -50 - 6 * k, 62, yaw=180)
        it += spray((0, 2, -84), (i - 17) * .05, 12, 5, 1, 40, 24, 24, 2.4) + burst((-14, 2, -50), u, 14, 6, dirt, 3.4, 56, 50) + burst((14, 2, -50), u, 14, 8, dirt, 3.4, 56, 50)
        if 0 <= u < .35: it += ring(20 + 130 * u, 0, 2 * math.pi, z0=-50, y=1.2, n=30, col=solid(206, 190, 150))
        fr.append(take(it, sc=2.0, cx=248, cy=206 + shake, hz=76, lawn=meadow(0, 260, seed=7, n=30, keep=30)))
    return fr
def dig_and_bury():
    m = beast("palorchestes"); T = 80; b = base("palorchestes"); fr = []
    one = lambda L, ahead, curl, P: {**P, **{k: v for k, v in down(m, P, b, ahead, curl).items() if k[:2] == L}}     # one hand after the other, as its sheet says: it rakes, it does not shovel
    def up(L, O): P = {**b, "body": (r(3)[0], (0, -.5, -4)), "neck": r(0, 6 if L == "FL" else -6), "head": r(0), "earL": r(-34), "earR": r(-34), "tail0": r(10)}; P = one(O, -4, 0, P); P[L] = r(62, -8 if L == "FL" else 8, 0); P[L + "2"] = r(4); P[L + "3"] = r(-20); return P
    def dn(L, O): k = 1 if L == "FL" else -1; P = {**b, "body": (r(-9, 5 * k, 4 * k)[0], (0, -3, 7)), "neck": r(10, -8 * k), "head": r(10), "earL": r(-44), "earR": r(-44), "tail0": r(26, 6 * k), "tail1": r(16)}; return one(L, -14, -20, one(O, 8, 0, P))
    beats = (16, 23, 30, 37, 44); ks = [(8, b)]
    for j, t in enumerate(beats): q = ("FL", "FR") if j % 2 == 0 else ("FR", "FL"); ks += [(t - 3, up(*q)), (t, dn(*q)), (t + 1, dn(*q))]
    ks += [(58, b)]
    for i in range(T):
        P = key(i, *ks); it = shade(0, 2, 26, 56) + world("palorchestes", m, hind(m, P, b))
        for x, z, h in ((-11, 62, 20), (8, 70, 27), (0, 88, 34)):
            zz = z + 1.5 * max(0, 22 - i); w = i - h
            if w < 0: it += folk(ZOMBIE, shamble(i / 12), x, zz, 0)
            else: back = ease(8, 22, w); it += folk(MUD, {"aL": r(150 - 110 * back, 0, -20), "aR": r(140 - 90 * back, 0, 20), "head": r(-14 * (1 - back), 60 * math.sin(w * .22)), "lL": r(16 * math.sin(w * .5) * back), "lR": r(-16 * math.sin(w * .5) * back)}, x + 6 * back * math.sin(h), zz + 5 * min(1, w / 5) + .35 * max(0, w - 20), (70 + 90 * (h % 2)) * back)
        for t in beats: it += spray((0, 3, 8), (i - t + 2) * .05, 17, t, 1, 88, 44, 26, 3.6) + spray((0, 2, -24), (i - t + 2) * .05, 6, t + 1, 1, 30, 30, 20, 2.6)
        k = ease(18, 40, i); it += [(I, A(x, .3, z), [cube(0, -.2, .3 + .2 * j, -5, 5, 9, dirt)]) for j, (x, z) in enumerate(((-7, -28), (6, -25), (-3, -20), (9, -33), (-10, -36), (1, -38))) if k * 6 > j]
        fr.append(take(it, yaw=62, sc=2.5, cx=150, cy=186, hz=72, lawn=meadow(0, 240, seed=11, n=28, keep=26)))
    return fr
NEW = dict(megatherium=(hook_and_fall, "megatherium_blow", "Gancho y derrumbe"), palorchestes=(dig_and_bury, "palorchestes_rake", "Cava y te entierra"))
def font(s): return ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", s)
def pair(n):
    f, old, title = NEW[n]; new = f(); o = Image.open(f"{OUT}/films/{old}.webp"); N = len(new); out = []; k = o.n_frames
    for i in range(N):
        o.seek(min(i, k - 1)); c = Image.new("RGB", (W * 2 + 8, H + 26), (24, 24, 26)); c.paste(o.convert("RGB").resize((W, H)), (0, 26)); c.paste(new[i].convert("RGB"), (W + 8, 26)); d = ImageDraw.Draw(c); d.text((8, 5), "Hoy", font=font(14), fill=(170, 170, 170)); d.text((W + 16, 5), "Propuesta: " + title, font=font(14), fill=(255, 214, 120)); out.append(c)
    return out
if __name__ == "__main__":
    for n in [a for a in sys.argv[1:] if a in NEW] or NEW:
        if "--strip" in sys.argv:
            fr = NEW[n][0](); s = [fr[int(j * len(fr) / 15)].convert("RGB") for j in range(15)]; c = Image.new("RGB", (W * 5, H * 3))
            for j, x in enumerate(s): c.paste(x, (W * (j % 5), H * (j // 5)))
            c.resize((1500, 540), Image.LANCZOS).save(f"{tempfile.gettempdir()}/strip_{n}.png")
        else: reel(pair(n), f"spike_{n}")
