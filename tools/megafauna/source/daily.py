"""Eating and sleeping, one way each, after what each sheet says of its mouth and its body. Poses only: moves.py exports them.
uv run -q --with pillow --with numpy python daily.py sheet | film"""
import sys, tempfile
from gait import *
from gaits2 import add
NAMES = dict(diprotodon="Diprotodon", megatherium="Megatherium", thylacoleo="Thylacoleo", whollydooleya="Whollydooleya", palorchestes="Palorchestes", pangolin="Pangolín gigante", echidna="Equidna gigante")
DOWN = dict(diprotodon=(-34, -20, -5), megatherium=(-34, -24, -4), whollydooleya=(-30, -24, -7), palorchestes=(-22, -16, -4), pangolin=(-20, -14, -3), echidna=(0, -30, 0))
SOFT = ("tongue", "_s", "_b")
def low_of(m, P, names): return min((R @ (c[0] + c[1] * A(i, j, l)) + t)[1] for R, t, cs in D.items(m, P, set(names).__contains__) for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1))
def headset(m):
    s = {"head"}
    for _ in range(8): s |= {k for k, v in m.b.items() if v[0] in s and not k.startswith(SOFT)}
    return {k for k in s if m.b[k][2]}
def stand(m, P, b): return legs(m, P, b, .32, 0, 0, seq={k: 0 for k in ("FL", "FR", "HL", "HR")}) if "FL2" in m.b else P
def lower(n, m, b, y=.6):
    """head down until the mouth is at the ground, feet where they were"""
    ne, he, bo = DOWN[n]; root = next(iter(m.b)); hs = headset(m); floor = low_of(m, b, [k for k in m.b if m.b[k][2]])
    def at_(k): P = dict(b); add(P, "neck", (ne * k, 0, 0)); add(P, "head", (he * k, 0, 0)); add(P, root, (bo * k, 0, 0)); return P
    a, c = 0, 2.4
    for _ in range(18): k = (a + c) / 2; a, c = (k, c) if low_of(m, at_(k), hs) > floor + y else (a, k)
    return at_(a), a
def out(m, P, f): return {**P, **{t: (P[t][0], tuple(v * (1 - f) for v in P[t][1])) for t in P if t.startswith("tongue")}}
def eat(n, m):
    """four seconds, and it closes"""
    b = {k: v for k, v in base(n).items() if k in m.b}; T = 80; s = math.sin; w = 2 * math.pi
    if n == "thylacoleo":      # holds it with both thumbs and shears with the side teeth, head on one side
        for_ = lambda i: ease(6, 18, i) - ease(30, 36, i) + ease(42, 54, i) - ease(68, 76, i); fr = []
        for i in range(T):
            t = for_(i); sd = 1 if i < 39 else -1; g = max(0, s(i * .9)) * t; P = {**REST[n](m, 0), "neck": r(-20 - 6 * t, 10 * sd * t, 0), "head": r(-18 - 4 * t + 3 * g, 14 * sd * t, 26 * sd * t), "jaw": r(-6 - 26 * g), "cheek": r(-14 * g), "chest": r(1.5 * s(w * i / 40)), "FL3": r(20 + 6 * g), "FR3": r(20 + 6 * g)}
            for S, k in (("L", 1), ("R", -1)): P["F" + S] = r(34, 10 * k, 0); P["T" + S] = r(-22 - 26 * t, (26 - 18 * t) * k, 0)
            fr.append(P)
        z0 = {k: fr[0][k][0][0] for k in ("FL", "FR", "neck", "tail0")}
        q = settle(m, fr[0], (("FL", 1), ("FR", 1), ("neck", 1), ("tail0", -1)))
        for P in fr:
            for k in ("FL", "FR", "neck", "tail0"): P[k] = ((P[k][0][0] + q[k][0][0] - z0[k], *P[k][0][1:]), P[k][1])
        return fr
    bow, k = lower(n, m, b); up = dict(b); fr = []
    if n == "megatherium": up["neck"] = r(8); up["lip2"] = r(-20)
    for i in range(T):
        q = ease(0, 14, i) * (1 - ease(46, 58, i)); P = blend(b, bow, q); chew = s(w * i / 8)
        if n == "diprotodon":      # the lip strips, the jaw grinds sideways, the ears turn
            P["lip1"] = r(-16 * q * max(0, s(w * i / 16))); P["lip2"] = r(-34 * q * max(0, s(w * i / 16 + .5))); P["jaw"] = r(-5 - 4 * chew, 5 * s(w * i / 16), 0); add(P, "head", (0, 7 * q * s(w * i / 40), 0)); P["earL"] = r(0, 0, 10 * max(0, s(w * i / 40))); P["earR"] = r(0, 0, -10 * max(0, s(w * i / 40 + 2)))
        if n == "megatherium":     # long lip that curls, slow jaw, the weight goes back
            P["lip"] = r(-8 * q + 6 * chew * q); P["lip2"] = r(-24 * q * (1 + s(w * i / 16))); P["jaw"] = r(-6 - 5 * chew); add(P, "chest", (-2 * q, 0, 0)); tail(P, i / T * w, 3, 2, b)
        if n == "whollydooleya":   # tugs, shakes, crunches
            tug = q * max(0, s(w * i / 10)) ** 2; add(P, "body", (0, 0, 0), (0, 0, 3 * tug)); add(P, "neck", (4 * tug, 9 * q * s(w * i / 6) * (18 < i < 44), 0)); add(P, "head", (6 * tug, 0, 12 * q * s(w * i / 6) * (18 < i < 44))); P["jaw"] = r(-22 * max(0, chew) * (1 if i > 44 else .5)); tail(P, i / T * w * 2, 3, 8, b)
        if n == "palorchestes":    # the tongue takes the root out, the lip helps, one hand holds it
            t = q * max(0, s(w * i / 20)); P = out(m, P, .7 * t); P["lip"] = r(-10 * t); P["tipL"] = r(0, 0, 14 * t); P["tipR"] = r(0, 0, -14 * t); P["jaw"] = r(-3 - 10 * t); P["earL"] = r(-20 * q); P["earR"] = r(-20 * q)
        if n == "pangolin":        # tongue in and out, very quick, the head sweeps
            P = out(m, P, .8 * q * max(0, s(w * i / 7))); add(P, "head", (0, 9 * q * s(w * i / 40), 0)); add(P, "neck", (0, 6 * q * s(w * i / 40), 0))
        if n == "echidna":         # probes: three holes, the beak goes in and turns
            j = min(2, max(0, (i - 10) // 13)); side = (-14, 0, 14)[j]; d = q * max(0, s(math.pi * ((i - 10) % 13) / 13)); add(P, "head", (-14 * d, side * q, 0)); add(P, "chest", (-5 * d, side * .3 * q, 0)); P = out(m, P, .9 * max(0, s(w * i / 9)) * q)
        fr.append(stand(m, P, b))
    return fr
def folded(m, f, h, y=0): return {**{k: v for S, s_ in (("L", 1), ("R", -1)) for k, v in {"F" + S: r(f[0], 0, y * s_), "F" + S + "2": r(f[1]), "F" + S + "3": r(f[2]), "H" + S: r(h[0], 0, y * s_), "H" + S + "2": r(h[1]), "H" + S + "3": r(h[2])}.items() if k in m.b}}
def breath(P, u, root, k=1.0): P = dict(P); add(P, root, (.5 * k * sin(u), 0, 0)); return P
REST = dict(
    diprotodon=lambda m, u: breath({**folded(m, (82, -8, 4), (84, -10, 4), 4), "neck": r(-12), "head": r(-10 + .8 * sin(u + .6)), "lip1": r(26), "lip2": r(44 + 5 * sin(u + 1)), "earL": r(0, 0, 14), "earR": r(0, 0, -14), "tail": r(6)}, u, "body"),
    megatherium=lambda m, u: breath({"body": r(38), "chest": r(-4 + sin(u)), "neck": r(-40), "head": r(-34 + sin(u + .5)), "jaw": r(-3), "lip2": r(-8), "HL": r(46, -16, 0), "HR": r(46, 16, 0), "HL2": r(4), "HR2": r(4), "HL3": r(0), "HR3": r(0), "FL": r(-22, 0, -4), "FR": r(-22, 0, 4), "FL2": r(26, 0, 0), "FR2": r(26, 0, 0), "FL3": r(-62), "FR3": r(-62), "tail0": r(-30), "tail1": r(-10), "tail2": r(0), "tail3": r(4)}, u, "chest", .6),
    thylacoleo=lambda m, u: breath({**folded(m, (34, 46, 0), (70, -62, -8), 8), "FL": r(80, 8, 0), "FR": r(80, -8, 0), "FL2": r(4), "FR2": r(4), "FL3": r(4), "FR3": r(4), "neck": r(-20), "head": r(6 + sin(u + .5), 8, 0), "jaw": r(-1), "tail0": r(-14, 10), "tail1": r(-6, 18), "tail2": r(0, 24), "tail3": r(4, 26), "tail4": r(4, 26)}, u, "body"),
    whollydooleya=lambda m, u: breath({**folded(m, (76, -20, 0), (80, -70, -10), 6), "chest": r(-2, 22, 0), "neck": r(-14, 34, 0), "head": r(-8 + sin(u + .5), 38, 0), "earL": r(0, 0, 16), "earR": r(0, 0, -16), **{f"tail{j}": r(-6 if j < 2 else 2, -26 - 4 * j) for j in range(5)}}, u, "body", 1.6),
    palorchestes=lambda m, u: breath({**base("palorchestes"), **folded(m, (74, -30, 0), (82, -60, -14), 8), "neck": r(-10, 22), "head": r(-8 + sin(u + .5), 26, 0), "earL": r(-40 - 12 * max(0, sin(3 * u)) ** 8), "earR": r(-40), "tail0": r(-10, -14), "tail1": r(-4, -20), "tail2": r(0, -24), "tail3": r(4, -26), "tail4": r(4, -26)}, u, "body"),
    pangolin=lambda m, u: breath({**PG.IN, **folded(m, (60, -30, 0), (70, -50, 0), 0), "mid": r(0, 26), "chest": r(0, 34), "neck": r(-6, 34), "head": r(-6, 30), **{f"tail{j}": r(-3 if j < 2 else 2, -34 - 3 * j) for j in range(6)}}, u, "hips", 1.6),      # a loose ring, as they sleep; the shut ball is a body of its own
    echidna=lambda m, u: {**EC.FLAT, "hips": (EC.FLAT.get("hips", (Z, Z))[0], EC.FLAT.get("hips", (Z, Z))[1]), "head": r(-24 + 1.5 * sin(u)), "chest": r(1.2 * sin(u)), "mid": r(-.8 * sin(u))})
def under(m, top, soft=()):
    s = {top}
    for _ in range(12): s |= {k for k, v in m.b.items() if v[0] in s and not k.startswith(SOFT)}
    return {k for k in s if m.b[k][2]}
def settle(m, P, parts):
    """belly on the ground; then head, arms and tail turn at their root until they touch it too"""
    P = {k: v for k, v in P.items() if k in m.b}; loose = set().union(*(under(m, b) for b, _ in parts)); floor = low_of(m, P, [k for k in m.b if m.b[k][2] and k not in loose and not k.startswith(SOFT)])
    for b, sign in parts:       # sign: which way of turning lifts it
        us = under(m, b); a, c = -70, 70; q = P.get(b, (Z, Z))
        for _ in range(16):
            k = (a + c) / 2; P[b] = ((q[0][0] + sign * k, *q[0][1:]), q[1]); a, c = (a, k) if low_of(m, P, us) > floor + .3 else (k, c)
    return P
LIES = dict(diprotodon=(("neck", 1),), megatherium=(("tail0", -1),), thylacoleo=(("FL", 1), ("FR", 1), ("neck", 1), ("tail0", -1)), whollydooleya=(("FL", 1), ("FR", 1), ("neck", 1), ("tail0", -1)), palorchestes=(("FL", 1), ("FR", 1), ("neck", 1), ("tail0", -1)), pangolin=(("neck", 1), ("tail0", -1)), echidna=(("HL", 1), ("HR", 1), ("FL", -1), ("FR", -1), ("head", 1)))
def sleep(n, m, k=30):
    fix = settle(m, REST[n](m, 0), LIES[n]); still = REST[n](m, 0); fr = []
    for i in range(k + 1):
        P = {a: v for a, v in REST[n](m, i / k).items() if a in m.b}
        for b, _ in LIES[n]: P[b] = (tuple(P.get(b, (Z, Z))[0][j] + (fix[b][0][j] - still.get(b, (Z, Z))[0][j]) for j in range(3)), P.get(b, (Z, Z))[1])
        fr.append(P)
    return fr
def cell(n, m, P, yaw, sc, w=300, h=200, **q):
    lift = -low_of(m, P, [k for k in m.b if m.b[k][2]]); it = at([(R, t + A(0, lift, 0), c) for R, t, c in D.items(m, P)], k=SCALE[n]); im = take(shade(0, 2, 22, 50) + it, yaw=yaw, sc=sc, cx=205, cy=178, hz=70); return im.convert("RGB").resize((w, w * H // W), Image.LANCZOS)
SC = dict(diprotodon=2.7, megatherium=2., thylacoleo=3.4, whollydooleya=5, palorchestes=2.5, pangolin=2.8, echidna=4.6)
if __name__ == "__main__" and sys.argv[1] == "sheet":
    ns = sys.argv[2:] or NAMES; c = Image.new("RGB", (300 * 6, 180 * len(ns)))
    for y, n in enumerate(ns):
        m = beast(n); e = eat(n, m); s = sleep(n, m)
        for x, (P, yaw) in enumerate(((e[0], 128), (e[22], 128), (e[36], 128), (e[36], 70), (s[8], 128), (s[8], 60))): c.paste(cell(n, m, P, yaw, SC[n]), (300 * x, 180 * y))
    c.save(f"{tempfile.gettempdir()}/daily{'_' + ns[0] if len(ns) == 1 else ''}.png"); print(tempfile.gettempdir())
def one(n):
    m = beast(n); N = 40; e = eat(n, m); s = sleep(n, m, N); hard = [k for k in m.b if m.b[k][2] and not k.startswith(SOFT)]; g = -low_of(m, base(n), hard); w, h = 330, 150; o = []
    for i in range(N):
        r = []
        for P, l in ((e[2 * i], g if n != "thylacoleo" else None), (s[i], None)):
            l = -low_of(m, P, hard) if l is None else l; it = at([(R, t + A(0, l, 0), c) for R, t, c in D.items(m, P)], k=SCALE[n]); r.append(take(shade(0, 2, 22, 50) + it, yaw=126, sc=SC[n] * 1.15, cx=214, cy=176, hz=64).convert("RGB").resize((w, w * H // W), Image.LANCZOS).crop((0, 24, w, 24 + h)))
        o.append(r)
    return n, o
if __name__ == "__main__" and sys.argv[1] == "film":
    from multiprocessing import Pool; from PIL import ImageDraw, ImageFont
    with Pool(7) as p: got = dict(p.map(one, NAMES))
    f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 14); fr = []
    for i in range(40):
        c = Image.new("RGB", (334 * 4 - 4, 330 * 2 - 4), (24, 24, 26)); d = ImageDraw.Draw(c)
        for j, n in enumerate(NAMES):
            x, y = 334 * (j % 4), 330 * (j // 4); d.text((x + 6, y + 4), NAMES[n], font=f, fill=(240, 236, 226)); c.paste(got[n][i][0], (x, y + 24)); c.paste(got[n][i][1], (x, y + 175)); d.text((x + 6, y + 28), "Come", font=f, fill=(40, 44, 48)); d.text((x + 6, y + 179), "Duerme", font=f, fill=(40, 44, 48))
        fr.append(c)
    os.makedirs("sheets", exist_ok=True); fr[18].save("sheets/daily.png"); reel(fr, "daily", ms=100, q=55)
