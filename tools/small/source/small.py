"""The small ones become Bedrock files: dung beetle (alone, and with its ball), termites (worker, glue soldier, jaw soldier, queen, king), rhinoceros beetle (male, female, grub). Bodies from insects.py.
uv run -q --with pillow --with numpy python small.py [beetle] [termite] [--sheet]   -> export/looks/<animal>_<shape>.*   (--sheet: a picture to check them, only beside therizinosaurus_v3.py)   (names as tools/looks_to_zoo.py wants them)
Reads the files back and stops if a corner of a box, in any sampled frame, is not where the preview puts it."""
import json, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[2] / "megafauna/source"))
import insects as N, pangolin_export as X
from insects import *
from export import export
from moves import play
DIR = f"{OUT}/export/looks"; SIZE = {"beetle": .3, "termite": .22, "rhino": .34}; pi2 = 2 * math.pi; DUNG = of(hexs("3c2c1c", "4c3a26", "5c4830", "6c563a"), 0, .99, 3); RB = 22
def bump(i, a, b, c, d): return ease(a, b, i) * (1 - ease(c, d, i))
def mix(P, Q): return {n: tuple(tuple(a + b for a, b in zip(P.get(n, (Z, Z))[j], Q.get(n, (Z, Z))[j])) for j in (0, 1)) for n in {*P, *Q}}
def breath(i, n): a = pi2 * i / n; return {"antR": r(7 * math.sin(a), 9 * math.sin(a + 1)), "antL": r(7 * math.sin(a + 2), 9 * math.sin(a + 3)), "scR": r(6 * math.sin(a), 9 * math.sin(a + 1)), "scL": r(6 * math.sin(a + 2), 9 * math.sin(a + 3)), "head": r(1.6 * math.sin(a))}
def kick(i, k=1): return {f"leg{j}{n}": r(0, 0, (18 * math.sin(i * .9 + j * 2 + (n == "R"))) * k) for j in range(3) for n in "RL"}
def loop(f, n): return [f(i) for i in range(n + 1)]
def under(m, n):
    """a new root over the old one, so that the whole animal can turn about the ground"""
    old = next(iter(m.b)); b = {n: (None, A(0, 0, 0), [])}
    for k, (p, v, c) in m.b.items(): b[k] = (n if k == old else p, v, c)
    m.b = b; m.rest[n] = Z; return m
# dung beetle -----------------------------------------------------------------
def alone(): return under(N.beetle("dung"), "all")
def dig(i): d = ease(4, 40, i); s = math.sin(i * .9) * bump(i, 2, 8, 38, 46); return mix({"all": ((-10 * bump(i, 0, 8, 30, 44), 9 * s, 0), (0, -30 * d, 0)), "head": r(-14 * bump(i, 0, 6, 40, 48) + 16 * s)}, kick(i, bump(i, 0, 6, 40, 48)))
def toss(i): o = bump(i, 0, 8, 9, 12); s = bump(i, 9, 12, 16, 26); return {"all": ((-9 * o + 13 * s, 0, 0), (0, 4 * s, 7 * o - 9 * s)), "head": r(-16 * o + 40 * s), "leg0R": r(16 * s, 14 * s), "leg0L": r(16 * s, -14 * s)}
def over(i):
    """on its back, all six in the air, rocking until it comes round"""
    up = ease(0, 9, i) - ease(44, 54, i); rock = 13 * math.sin(i * .55) * bump(i, 9, 14, 38, 44); a = 180 * up + rock; h = 29 * up; return mix({"all": ((0, 0, a), (0, h + 9 * math.sin(math.pi * min(1, i / 9)) * (i < 9) + 9 * math.sin(math.pi * max(0, (i - 44) / 10)) * (i > 44), 0))}, kick(i, 1.6 * bump(i, 6, 12, 40, 46)))
ALONE = [("idle", loop(lambda i: breath(i, 40), 40), 3, True), ("walk", loop(lambda i: mix(N.tripod(i / 16, 18), breath(i, 16)), 16), .7, True), ("dig", loop(dig, 48), 2.4, False), ("toss", loop(toss, 28), 1.4, False), ("over", loop(over, 56), 2.8, False)]
# rhinoceros beetle -------------------------------------------------------------
def lift(i):
    """the horn goes under, the hind legs push, and up"""
    o = bump(i, 0, 10, 13, 16); s = bump(i, 13, 18, 26, 38); sh = math.sin(i * 1.5) * bump(i, 17, 19, 24, 28); P = {"all": ((-11 * o + 17 * s, 5 * sh, 0), (0, 3 * s, 8 * o - 12 * s)), "head": r(-15 * o + 26 * s, 6 * sh)}
    for n in "RL": P["leg0" + n] = r(14 * s + 6 * sh * (1 if n == "R" else -1)); P["leg2" + n] = r(-12 * s)
    return P
def curl(i, n=40): a = pi2 * i / n; return {f"s{j}": r(-2.2 * math.sin(a - j * .5), .5 * math.sin(a - j * .7)) for j in range(1, 8)}
def crawl_(i, n=20):
    """nearly straight, and a wave runs along it"""
    a = pi2 * i / n; return {"head": r(-14 + 3 * math.sin(a)), **{f"s{j}": r(14 + 9 * math.sin(a - j * .9)) for j in range(1, 8)}}
def coil(i): b = bump(i, 0, 8, 26, 36); return mix({**{f"s{j}": r(-9 * b, 1.4 * b * math.sin(i * .9 - j)) for j in range(1, 8)}, "head": r(-16 * b)}, curl(i))
def onside(): m = under(N.grub(), "all"); m.rest["all"] = (0, 0, 90); return m      # a C lies on its side
STEP16 = ("walk", loop(lambda i: mix(N.tripod(i / 16, 18), breath(i, 16)), 16), .8, True)
OCT = [(a, b, c) for b in (1, -1) for a in (1, -1) for c in (1, -1)]; BZ = -30
def withball():
    m = alone(); m.rest["all"] = (0, 180, 0); o = []; n = 9; h = 2 * RB / n
    for j in range(n): y = -RB + h * (j + .5); q = math.sqrt(RB * RB - y * y * .94); o += [cube(0, RB + y - h / 2, RB + y + h / 2, BZ - q, BZ + q, q * 1.36, DUNG), cube(0, RB + y - h / 2, RB + y + h / 2, BZ - q * .68, BZ + q * .68, 2 * q, DUNG)]
    m.bone("ball", None, (0, RB, BZ), o)
    for j, (a, b, c) in enumerate(OCT): m.bone(f"bit{j}", "ball", (a * 10.6, RB + b * 10.6, BZ + c * 10.6), [cube(a * 10.6, RB + b * 10.6 - 10.4, RB + b * 10.6 + 10.4, BZ + c * 10.6 - 10.4, BZ + c * 10.6 + 10.4, 20.8, DUNG)])
    return m
IN = {f"bit{j}": (Z, (-a * 10.6, -b * 10.6, -c * 10.6)) for j, (a, b, c) in enumerate(OCT)}; ZB = 27.
TILT, UP_, STEPS = -24, 14.4, 10; STANCE = {"all": ((TILT, 0, 0), (0, UP_, ZB)), "leg2L": ((24, 0, -30), (0, 9, 4)), "leg2R": ((24, 0, 30), (0, 9, 4)), "head": r(24), **IN}
def roll(i, n=80):
    """only the front feet walk, as many steps as the ball needs for one turn; the other four hold it and let it slip by"""
    a = pi2 * STEPS * i / n; t = N.tripod(-STEPS * i / n, 17.7); s = lambda n_: 7 * math.sin(a + (0 if n_ == "R" else math.pi)); return mix(mix({**STANCE, "ball": r(-360 * i / n)}, {k: v for k, v in t.items() if k[3] == "0"}), {f"leg{j}{n_}": r(s(n_) * (1 if j == 2 else .7)) for j in (1, 2) for n_ in "RL"})
def carve(i):
    """a cube arrives. It takes the corners off, one after another"""
    P = {"all": ((0, 180 + 7 * math.sin(i * .25), 0), (0, 0, 31 + 3 * math.sin(i * .9))), "head": r(-4 + 15 * math.sin(i * .9)), "leg0R": r(20 + 14 * math.sin(i * .9), 8), "leg0L": r(20 - 14 * math.sin(i * .9), -8)}
    for j, (a, b, c) in enumerate(OCT): t = min(1, max(0, (i - 8 - 6 * j) / 16)); y = 10.6 * b; out = 1 - (1 - t) ** 2; P[f"bit{j}"] = ((60 * t * c, 0, -60 * t * a), (a * 16 * out, (9 * math.sin(math.pi * min(1, t * 1.6)) if t < .62 else 0) - (RB + y + 24) * t * t, c * 9 * out))
    return P
def dance(i, n=72):
    """up on the ball, one slow turn with the head high: it is reading the sky"""
    u = bump(i, 0, 14, 58, 72); a = 360 * ease(14, 56, i); base_ = STANCE["all"]; P = {k: v for k, v in STANCE.items() if k not in ("leg2L", "leg2R")}; q = 1 - u
    P["all"] = ((TILT * q + 8 * math.sin(math.pi * min(1, i / 14)) * (i < 14), a, 0), (0, UP_ * q + (2 * RB - .6) * u, ZB * q + (BZ - 0) * u)); P["head"] = r(24 * q + 16 * u); P["leg2L"] = ((24 * q, 0, -30 * q), (0, 9 * q, 4 * q)); P["leg2R"] = ((24 * q, 0, 30 * q), (0, 9 * q, 4 * q))
    grip = lambda s: {f"leg{j}{n}": r(0, 5 * math.sin(i * .7 + j * 2) * u, -s * 20 * u) for j in range(3) for n in ("R" if s < 0 else "L")}
    return mix(mix(P, grip(1)), grip(-1))
BALL = [("idle", loop(lambda i: mix(STANCE, breath(i, 40)), 40), 3, True), ("walk", loop(roll, 80), 3, True), ("carve", loop(carve, 80), 4, False), ("dance", loop(dance, 72), 3.6, False)]
# termites --------------------------------------------------------------------
def body_(caste, kind):
    m = under(N.termite(caste, kind), "all")
    if caste == "soldier" and kind == "tree": m.bone("glue", "head", (0, 12.9, -20), [cube(0, 12.5, 13.3, -32, -12, .8, of(hexs("e8dca8", "fff6d0"), 0, .99, 2))])
    if caste == "queen": z = max(c[0][2] + c[1][2] for n in m.b if n.startswith("ab") for c in m.b[n][2]); m.bone("egg", "ab7", (0, 12, z - 7), [cube(0, 10, 14, z - 10, z - 4, 3.6, of(hexs("e6dcc4", "fffaf0"), 0, .99, 2))])
    return m
def wave(i, n, k): a = pi2 * i / n; return {f"ab{j}": r(k * math.sin(a - j * .8), .5 * k * math.sin(a - j * .8 + 1)) for j in range(1, 8)}
def gnaw(i): s = math.sin(i * 1.05); b = bump(i, 0, 5, 34, 40); return mix({"head": r((-10 + 5 * s) * b, 8 * math.sin(i * .3) * b), "jawR": r(0, -16 * s * b), "jawL": r(0, 16 * s * b), "all": ((-4 * b, 0, 0), Z)}, breath(i, 40))
def drum(i): b = bump(i, 0, 4, 36, 40); s = abs(math.sin(i * .78)); return mix({"head": r((-26 + 34 * s) * b), "all": ((3 * s * b, 0, 0), Z)}, breath(i, 40))
def squirt(i): a = bump(i, 0, 8, 26, 34); s = bump(i, 9, 12, 20, 25); return {"all": ((-5 * a, 0, 0), (0, 0, 3 * a - 6 * s)), "head": r(5 * a + 6 * s, 9 * math.sin(i * .5) * s), "glue": (Z, (0, 0, -21 * s)), "antR": r(20 * a, -14 * a), "antL": r(20 * a, 14 * a)}
def snap(i): o = bump(i, 0, 8, 9, 11); s = bump(i, 9, 11, 14, 22); return {"all": ((4 * o, 0, 0), (0, 0, 4 * o - 7 * s)), "head": r(12 * o - 8 * s), "jawR": r(0, -34 * o + 14 * s), "jawL": r(0, 34 * o - 14 * s)}
def bow(i): b = bump(i, 0, 8, 20, 30); return mix({"head": r(-24 * b), "all": ((-7 * b, 0, 0), (0, -1 * b, 0)), "leg0R": r(0, 12 * b), "leg0L": r(0, -12 * b)}, breath(i, 30))
def lay(i): e = ease(16, 30, i); return mix({**wave(i, 24, 1.3), "egg": ((0, 0, 0), (0, -9 * ease(22, 34, i) - 14 * ease(40, 48, i), 13 * e))}, breath(i, 48))
step_ = lambda m=None: ("walk", loop(lambda i: mix(N.tripod(i / 12, 20, 2), breath(i, 12)), 12), .5, True); rest_ = ("idle", loop(lambda i: breath(i, 40), 40), 3, True)
SMALL = {("rhino", "male"): (lambda: under(N.beetle("rhino", True), "all"), [("idle", loop(lambda i: breath(i, 40), 40), 3, True), STEP16, ("lift", loop(lift, 40), 2, False)]), ("rhino", "female"): (lambda: under(N.beetle("rhino", False), "all"), [("idle", loop(lambda i: breath(i, 40), 40), 3, True), STEP16, ("dig", loop(dig, 48), 2.4, False)]),
    ("rhino", "grub"): (onside, [("idle", loop(curl, 40), 3, True), ("walk", loop(crawl_, 20), 1.2, True), ("coil", loop(coil, 40), 2, False)]),
    ("beetle", "adult"): (alone, ALONE), ("beetle", "ball"): (withball, BALL),
    ("termite", "worker"): (lambda: body_("worker", "tree"), [rest_, step_(), ("gnaw", loop(gnaw, 40), 2, False)]), ("termite", "glue"): (lambda: body_("soldier", "tree"), [rest_, step_(), ("squirt", loop(squirt, 36), 1.8, False), ("drum", loop(drum, 40), 2, False)]),
    ("termite", "jaws"): (lambda: body_("soldier", "compass"), [rest_, step_(), ("snap", loop(snap, 24), 1.2, False), ("drum", loop(drum, 40), 2, False)]), ("termite", "king"): (lambda: body_("king", "tree"), [rest_, step_(), ("bow", loop(bow, 30), 1.5, False)]),
    ("termite", "queen"): (lambda: body_("queen", "tree"), [("idle", loop(lambda i: mix(wave(i, 60, .7), breath(i, 60)), 60), 4, True), ("walk", loop(lambda i: mix(N.tripod(i / 12, 14, 2), wave(i, 12, .4)), 12), .8, True), ("lay", loop(lay, 48), 2.4, False)])}
def boxes(m, P): return [(R @ (c[0] + c[1] * A(i, l, k)) + t) * A(-1, 1, 1) for R, t, cs in D.items(m, P) for c in cs for i in (0, 1) for l in (0, 1) for k in (0, 1)]
def write(who, shape):
    make, films = SMALL[who, shape]; m = make(); q = f"{who}_{shape}"; lo = min(p[1] for p in boxes(m, films[0][1][0])); root = next(iter(m.b)); q0 = np.array(boxes(m, films[0][1][0])); off = A(-(q0[:, 0].max() + q0[:, 0].min()) / 2, lo, (q0[:, 2].max() + q0[:, 2].min()) / 2) if shape == "grub" else A(0, lo, 0) * (shape != "ball")
    films = [(a, [{**P, root: (P.get(root, (Z, Z))[0], tuple(float(v) for v in A(*P.get(root, (Z, Z))[1]) - off))} for P in fr], s, l) for a, fr, s, l in films]
    spec, _, im, rep = export(m, films, ident=q); geo = X.merge(spec["files"]["geometry"]); an = spec["files"]["animation"]; worst = 0
    for name, fr, _, _ in films:
        for j in sorted({0, len(fr) // 4, len(fr) // 2, 3 * len(fr) // 4, len(fr) - 1}): a, d = play(geo, an["animations"][f"animation.qol_{q}.{name}"], name, j), np.array(boxes(m, fr[j])); assert len(a) == len(d); g = max(X.apart(a, d), X.apart(d, a)); worst = max(worst, g); assert g < .13, (q, name, j, "boxes moved", g)
    spec["files"]["client_entity"]["minecraft:client_entity"]["description"]["scripts"]["scale"] = str(SIZE[who]); os.makedirs(DIR, exist_ok=True)
    for f, d in (("geo", geo), ("animation", an), ("entity", spec["files"]["client_entity"])): json.dump(d, open(f"{DIR}/{q}.{f}.json", "w"), separators=(",", ":"))
    Image.fromarray(im).save(f"{DIR}/qol_{q}_a.png", optimize=True); print(f"{q}: {', '.join(f'{a} {s}s' for a, _, s, _ in films)} | {sum(len(b.get('cubes', [])) for b in geo['minecraft:geometry'][0]['bones'])} boxes, sheet {rep['sheet']}, films {os.path.getsize(f'{DIR}/{q}.animation.json') // 1024} KB, furthest corner off {worst:.3f}", flush=True); return m, films
if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a[0] != "-"]
    for (w, s) in SMALL:
        if want and w not in want and f"{w}_{s}" not in want: continue
        m, films = write(w, s)
        if "--sheet" in sys.argv:
            rows = [named(pic(D.items(m, fr[round((len(fr) - 1) * t)]), 300, 210, *(() if s != "queen" else ())), f"{a} {t}") for a, fr, _, _ in films for t in (0, .2, .35, .5, .7, .85)]; sheet(rows, 6, f"{DIR}/_{w}_{s}.png")
