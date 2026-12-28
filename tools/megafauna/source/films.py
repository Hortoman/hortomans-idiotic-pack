"""Films of the family: walking, ridden, fighting. uv run -q --with pillow --with numpy python films.py [name ...]"""
import sys
from gait import *
CAM = dict(diprotodon=(3.7, 206), megatherium=(2.6, 212), thylacoleo=(4.6, 196), whollydooleya=(7.4, 194), palorchestes=(3.7, 200), pangolin=(4.3, 180), echidna=(6.4, 192))
SHADE = dict(diprotodon=(24, 58), megatherium=(36, 84), thylacoleo=(16, 44), whollydooleya=(9, 26), palorchestes=(26, 56), pangolin=(17, 60), echidna=(17, 28))
BEAT = dict(diprotodon=30, megatherium=34, thylacoleo=26, whollydooleya=20, palorchestes=28, pangolin=24, echidna=24)
def walk(n):
    m = beast(n); N = BEAT[n]; d = pace(n); sc, cy = CAM[n]; F_ = [world(n, m, step(n, m, i / N)) for i in range(N)]      # two steps of ground for one of the legs: less of a pattern
    reel([take(shade(0, 2, *SHADE[n]) + F_[i % N], sc=sc, cy=cy, hz=70, lawn=meadow(d * i / N, d * 2, seed=4, keep=SHADE[n][0] * .8, big=min(1, 4 / sc))) for i in range(N * 2)], "walk_" + n)

# ridden, fighting, and what only one of them does ------------------------------
def key(t, *ks):
    """poses at moments: ((t, pose), ...), eased between"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, p), (b, q) in zip(ks, ks[1:]):
        if t <= b: return blend(p, q, ease(a, b, t))
    return ks[-1][1]
val = lambda t, *ks: float(np.interp(t, [k[0] for k in ks], [k[1] for k in ks]))
def planted(n, m, P, extra=(), **w):
    """stands on its hind feet: they stay where they were"""
    z = lambda P: np.mean([(m.xf(b, P)[0] @ m.b[b][1] + m.xf(b, P)[1])[2] for b in ("HL3", "HR3")]); it = D.items(m, P); lo = min((R @ (c[0] + c[1] * A(i, j, l)) + t)[1] for R, t, cs in it for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1)); d = A(0, -lo, z({}) - z(P))
    return at([(R, t + d, c) for R, t, c in it + list(extra)], k=SCALE[n], **w)
def charge_diprotodon():
    m = beast("diprotodon"); N, C, v = 12, 5, 0; k = 1.9; v = pace("diprotodon", k, .5) / N; T = N * C; fr = []; over = {"neck": r(-15), "head": r(-7)}; Zs = ((-6, -108, -46), (7, -196, 40), (-2, -262, -60))
    for i in range(T):
        P = step("diprotodon", m, i / N, k, TROT, .5, over); ex = rider("diprotodon", m, P, "body", (0, 58, -8), {**SIT, "aL": r(62, 0, -6), "aR": r(62, 0, 6), "head": r(-4)})
        it = shade(0, 2, 24, 58) + world("diprotodon", m, P, ex)
        for x, z0, vx in Zs:
            hit = (-z0 - 45) / v; z = z0 + v * i
            it += folk(ZOMBIE, shamble(i / 14), x, z, 180) if i < hit else fly((i - hit) * .05, x, -45, vx, v * 20 * .75, 80, yaw=180)
        for j in (i % 6, i % 6 + 6): it += burst((-8, 0, 24), j * .05, 5, i // 6, dirt, 2.4, 26, 26)
        fr.append(take(it, sc=3, cx=214, cy=196, hz=66, lawn=meadow(v * i, v * T, seed=5, n=26, keep=20)))
    reel(fr, "diprotodon_charge")
STONE = lambda s=0, a=1, b=2: (lambda x, y, z: ramp(hexs("55585a", "6b6e70", "7c7f80", "8c8f90"), np.where((np.mod([x, y, z][a] + s, 8) < .8) | (np.mod([x, y, z][b] + 8 * (np.mod(np.floor(([x, y, z][a] + s) / 8), 2)), 16) < .8), .05, .35 + .5 * noise(np.floor(([x, y, z][a] + s) / 8), np.floor([x, y, z][b] / 8), x * 0) + .15 * noise(x, y, z))))
def plug_diprotodon():
    m = beast("diprotodon"); fr = []; F_ = STONE(0, 1, 0); wall = [(I, A(*Z), [bar(-96, -13, 0, 56, 4, 20, F_), bar(13, 96, 0, 56, 4, 20, F_), bar(-13, 13, 32, 56, 4, 20, F_)])]; T = 72; hits = (30, 52)
    for i in range(T):
        back = val(i, (0, -34), (14, 0)); j = sum(6 * max(0, 1 - abs(i - h - 1) / 3) for h in hits); P = step("diprotodon", m, -i / 14, .8) if i < 14 else {**DI.sway({"neck": r(-4), "head": r(3)}, i / 58, 1), "rump": r(2 * j, 0, 0)}
        it = wall + world("diprotodon", m, P, z=back + j)
        for q, h in enumerate(hits):
            u = i - h; x = (-5, 6)[q]; z = 31 - 1.7 * u if u < 0 else 31
            it += folk(ZOMBIE, shamble(i / 12), x, z) if u < 0 else fly(u * .05, x, 31, (-14, 16)[q], 74, 62, spin=(170, 0, 60)) if u < 26 else []
        fr.append(take(it, yaw=32, pitch=13, sc=3.3, cx=140, cy=140, hz=20, lawn=[a for a in meadow(0, 200, seed=2, n=26, keep=0, wide=90) if a[1][2] > 28]))
    reel(fr, "diprotodon_plug")
def bath_diprotodon():
    m = beast("diprotodon"); fr = []; T = 64; mud = of(hexs("4a3524", "57402c", "654b34"), 0, .99, 3); pool = [(I, A(0, 0, 0), [cube(0, 0, .5, -46, 46, 62, mud), cube(0, 0, .5, -38, 38, 84, mud)])]
    for i in range(T):
        a = key(i, (2, {"x": r()}), (16, {"x": r(0, 0, 170)}), (46, {"x": r(0, 0, 170)}), (60, {"x": r()}))["x"][0][2]; w = ease(14, 20, i) * (1 - ease(44, 50, i)); s = lambda f, p: math.sin(i * f + p)
        P = DI.sway({"neck": r(-6 + 8 * w), "head": r(4 + 8 * w * s(.4, 1), 10 * w * s(.3, 0))}, i / T, 1 + 1.6 * w); P["body"] = r(0, 7 * w * s(.45, 0), a + 9 * w * s(.45, 1)); q = ease(4, 16, i) * (1 - ease(46, 58, i))
        for L, p in (("FL", 0), ("FR", 2), ("HL", 3.4), ("HR", 5)): P[L] = r(q * (8 + 24 * w * s(.62, p))); P[L + "2"] = r(q * (-34 if L[0] == "F" else 34)); P[L + "3"] = r(q * -14)
        it = pool + at(ground(m, P), k=.5, x=0) + sum([burst((x, 1, z), ((i + o) % 16) * .05, 5, o, mud, 2.4, 30, 46) for x, z, o in ((-14, -14, 0), (12, 10, 7), (-12, 20, 11))], []) * (w > .3)
        fr.append(take(it, pitch=14, sc=3.4, cx=205, cy=178, hz=40, lawn=meadow(0, 200, seed=3, n=22, keep=46)))
    reel(fr, "diprotodon_bath")
def stand_megatherium():
    m = beast("megatherium"); fr = []; T = 76; b = base("megatherium"); U = {**ME.UP, "FL": r(96, 4, 0), "FR": r(20)}; hitL = {**U, "FL": r(34, -6, 0), "FL3": r(-10), "head": r(-10)}; windR = {**hitL, "FR": r(100, -4, 0), "FR3": r(-30)}; hitR = {**windR, "FR": r(34, 6, 0), "FR3": r(-6), "FL": r(20)}
    tree = [(I, A(0, 0, -84), [cube(0, 0, 100, -8, 8, 16, bark)])]; leaf = [(I, A(0, 0, -84), [cube(0, 88, 118, -34, 30, 60, leafc), cube(0, 116, 136, -22, 20, 40, leafc)])]
    red = of(hexs("a8281e", "c83a2a", "e0604a"), 0, .99)
    for i in range(T):
        P = key(i, (6, b), (24, U), (28, {**U, "FL": r(108, 4, 0)}), (32, hitL), (40, windR), (44, hitR), (54, {**hitR, "head": r(-22)}), (70, b)); ex = rider("megatherium", m, P, "chest", (0, 80, -12), {**SIT, "aL": r(70, 0, -8), "aR": r(70, 0, 8)}, .55); sh = sum(1.5 * math.sin(i * 2.2) for h in (31, 43) if 0 <= i - h < 7)
        it = shade(0, 14, 36, 84) + at(tree, x=0) + at(leaf, x=sh) + planted("megatherium", m, P, ex) + burst((-6, 92, -62), (i - 31) * .05, 16, 1, leafc, 5, 34, 14) + burst((6, 92, -62), (i - 43) * .05, 16, 2, leafc, 5, 34, 14)
        for q, (x, z, t0) in enumerate(((-12, -58, 32), (8, -52, 34), (-4, -64, 45), (14, -58, 46))):
            u = (i - t0) * .05
            if u > 0: it += [(I, A(x, max(0, 88 - 95 * u * u), z), [cube(0, 0, 4, -2, 2, 4, red), cube(0, 4, 5.4, -.4, .4, .8, bark)])]
        fr.append(take(it, pitch=7, sc=1.62, cx=170, cy=216, hz=150, lawn=meadow(0, 300, seed=6, n=30, keep=34)))
    reel(fr, "megatherium_stand")
def blow_megatherium():
    m = beast("megatherium"); fr = []; T = 64; b = base("megatherium"); wind = {**b, "chest": r(9), "neck": r(-4), "FR": r(74, 66, 0), "FR2": r(16), "FR3": r(-26), "jaw": r(-12)}; hit = {**b, "chest": r(3), "neck": r(-4, 14, 0), "FR": r(64, -58, 0), "FR2": r(6), "FR3": r(-14), "jaw": r(-20)}; Zs = ((-24, -62, 28), (-2, -72, 30), (20, -64, 32))
    for i in range(T):
        P = key(i, (10, b), (24, wind), (32, hit), (40, hit), (54, b)); P = legs(m, P, b, .3, 0, 0, seq={k: 0 for k in ("HL", "HR", "FL")}); it = shade(0, 2, 36, 84) + world("megatherium", m, P)
        for x, z, h in Zs: it += folk(ZOMBIE, shamble(i / 12), x, z - max(0, 22 - i) * 1.5, 180) if i < h else fly((i - h) * .05, x, z, 34 + x, -58, 84, yaw=180)
        fr.append(take(it, sc=2.15, cx=232, cy=196, hz=80, lawn=meadow(0, 260, seed=7, n=30, keep=30)))
    reel(fr, "megatherium_blow")
def drop_thylacoleo():
    m = beast("thylacoleo"); fr = []; T = 80; b = base("thylacoleo"); top = 74
    lie = {**b, "neck": r(-8), "head": r(-14), "FL": r(34), "FR": r(34), "FL2": r(-62), "FR2": r(-62), "FL3": r(28), "FR3": r(28), "HL": r(-22), "HR": r(-22), "HL2": r(38), "HR2": r(38), "HL3": r(-16), "HR3": r(-16), **{f"tail{j}": r(-16) for j in range(5)}}
    coil = {**lie, "head": r(-26), "neck": r(-20), "jaw": r(-10)}; dive = {**b, "body": r(-46), "neck": r(20), "head": r(16), "jaw": r(-46), "cheek": r(-22), "FL": r(78, 0, -8), "FR": r(78, 0, 8), "FL3": r(20), "FR3": r(20), "HL": r(-46), "HR": r(-46), "HL2": r(20), "HR2": r(20)}
    pin = {**b, "chest": r(-6), "neck": r(-18), "head": r(-8), "jaw": r(-30), "cheek": r(-15), "FL": r(16), "FR": r(16), "FL2": r(-10), "FR2": r(-10)}; bite = {**pin, "neck": r(-34), "head": r(-22), "jaw": r(-4)}
    tree = [(I, A(0, 0, 0), [cube(0, 0, 150, 34, 52, 18, bark), cube(0, top - 9, top, -34, 40, 9, bark), cube(0, 112, 150, 0, 86, 80, leafc)])]
    for i in range(T):
        P = key(i, (16, lie), (28, coil), (31, coil), (37, dive), (42, pin), (50, pin), (53, bite), (56, pin), (60, bite), (63, pin), (80, pin)); u = ease(31, 42, i) if i > 31 else 0; y = top * (1 - max(0, (i - 31) / 11) ** 1.7) if 31 < i < 42 else (top if i <= 31 else 4); z = -40 * min(1, max(0, (i - 31) / 11))
        cat = at(ground(m, P), k=.5, y=y, z=z); hit = i >= 41
        v = folk(HURT if hit and i < 47 else ZOMBIE, shamble(i / 12) if not hit else {"aL": r(160, 0, -30), "aR": r(160, 0, 30)}, 0, -58 - 1.6 * max(0, 36 - i) if not hit else -58, 180 if not hit else 0, 0 if not hit else -9, None if not hit else (-90, 0, 0))
        it = tree + cat + v + (shade(0, -44, 16, 44) if hit else []) + sum([burst((x, top + 40, z_), (i - t0) * .05, 5, t0, leafc, 4, 16, 2, 60) + [(rot(0, i * 20, 20), A(x + 3 * math.sin(i * .4 + t0), top + 30 - (i - t0) * 3.4, z_), [cube(0, 0, .6, -1.6, 1.6, 3.2, leafc)])] * (0 < i - t0 < 30) for x, z_, t0 in ((-8, -20, 10), (6, -34, 14), (-2, -8, 18), (4, -26, 24))], []) + burst((0, 2, -58), (i - 41) * .05, 10, 9, dirt, 2.4, 40, 30)
        fr.append(take(it, pitch=6, sc=2.15, cx=196, cy=216, hz=140, lawn=meadow(0, 260, seed=8, n=26, keep=22)))
    reel(fr, "thylacoleo_drop")
def climb_thylacoleo():
    m = beast("thylacoleo"); N, C = 16, 2; k = 48 / C / pace("thylacoleo", 1.0); T = N * C; fr = []; strap = of(hexs("5a3218", "74431f"), 0, .99)
    for i in range(T):
        P = step("thylacoleo", m, i / N, k, over={**base("thylacoleo"), "neck": r(10), "head": r(6)}); R, t = m.xf("chest", P); ex = rider("thylacoleo", m, P, "chest", (0, 42, -4), {**SIT, "aL": r(80, 0, -8), "aR": r(80, 0, 8), "head": r(24)}, 1) + [(R, t, [cube(0, 15, 43, -10, -5, 21, strap), cube(0, 15, 43, 6, 11, 20, strap)])]
        s = 48 * i / T; B = rot(90, 0, 0); cat = [(B @ R_, B @ t_ + A(0, 62, 0), c) for R_, t_, c in world("thylacoleo", m, P, ex)]
        wall = [(I, A(*Z), [cube(0, -96, 192, -40, 0, 150, STONE(s, 1, 0))])]; moss = [(I, A(x, (y - s) % 144 - 10, 0), [cube(0, 0, h, 0, 1.2, w, BLADE)]) for x, y, h, w in ((-52, 20, 22, 9), (40, 70, 16, 12), (-34, 110, 14, 7), (60, 130, 26, 8))]
        moss = [(I, A(x, (y - s) % 48 + 48 * j - 20, 0), [cube(0, 0, h, 0, 1.2, w, BLADE)]) for x, y, h, w in ((-54, 20, 18, 8), (44, 34, 12, 11)) for j in range(-1, 4)]
        fr.append(take(wall + moss + cat, yaw=54, pitch=-6, sc=3.1, cx=150, cy=300, hz=500, sky=SKY))
    reel(fr, "thylacoleo_climb")
def ring(rad, a0, a1, z0=0, x0=0, n=26, y=8, col=solid(250, 246, 226)): return [(rot(0, -math.degrees(a), 0), A(x0 + rad * math.sin(a), y, z0 - rad * math.cos(a)), [cube(0, -.7, .7, -.8, .8, rad * (a1 - a0) / n * .55, col)]) for a in np.linspace(a0, a1, n)]
def scandal_whollydooleya():
    ms = [beast("whollydooleya"), beast("whollydooleya", ear=("whole", "notch"), blind=False, split=False, scars=False), beast("whollydooleya", ear=("torn", "whole"), blind=False, split=True, scars=True, stump=True)]; fr = []; T = 56; b = base("whollydooleya")
    for i in range(T):
        o = ease(6, 13, i) * (1 - ease(44, 52, i)); sh = math.sin(i * 2.4) * o; it = []
        for q, (m, x, z, yaw, d) in enumerate(zip(ms, (0, 18, -18), (6, 14, 16), (0, 6, -6), (0, 2, 3))):
            w = ease(6 + d, 13 + d, i) * (1 - ease(44, 52, i)); S = {k: v for k, v in WD.SCREAM.items() if k[0] not in "FH"}; P = blend(b, S, w); P["head"] = r(4 + 16 * w, 5 * sh * (1 if q else -1), 3 * sh); it += shade(x, z, 9, 26) + world("whollydooleya", m, P, x=x, z=z, yaw=yaw)
        for p in range(4):
            u = (i - 11 - p * 8) / 16
            if 0 < u < 1: it += ring(18 + 62 * u, -.62, .62, 4, y=9 + 4 * u)
        for x, z, h in ((-12, -46, 0), (14, -54, 2)):
            dz = -16 * ease(16 + h, 40, i) + 16 * ease(44, 56, i) * 1; w = ease(14 + h, 20, i) * (1 - ease(44, 52, i)); lean = [0, 13 * w + 3 * sh]; it += folk(ZOMBIE, {**shamble(i / (12 + 14 * w)), **({"aL": r(150, 0, 30), "aR": r(150, 0, -30), "head": r(-18)} if w > .5 else {})}, x, z + dz, 180, 0, (lean[1], 0, 0))
        fr.append(take(it, pitch=13, sc=3.5, cx=258, cy=178, hz=54, lawn=meadow(0, 220, seed=9, n=26, keep=24)))
    reel(fr, "whollydooleya_scandal")
def pup_whollydooleya():
    a = beast("whollydooleya"); a2 = beast("whollydooleya", ear=("whole", "notch"), blind=False, split=False, scars=False); pup = beast("whollydooleya", ear=("whole", "whole"), blind=False, split=False, scars=False); N, C = 10, 5; k = 1.7; du = .42; v = pace("whollydooleya", k, du) / N; T = N * C; fr = []
    for i in range(T):
        s = max(0, math.sin(i * 2 * math.pi / 25)) ** .5; P = {**base("whollydooleya"), "jaw": r(-62 * s), "cheek": r(-30 * s), "head": r(18 * s, 8 * math.sin(i * 1.3), 0), **{L: r(30 * math.sin(i * 1.1 + p)) for L, p in (("FL", 0), ("FR", 2), ("HL", 4), ("HR", 5))}}
        you = folk(YOU, {**run(i / N, 1.4), "aL": r(74, 0, 16), "aR": r(74, 0, -16), "body": r(-8)}, 0, -26, 0, 1.4 * abs(math.sin(math.pi * i / N * 2))); pp = at([(R, t - A(0, 24, 10), c) for R, t, c in D.items(pup, P)], 0, -36, 62, 18 + abs(math.sin(math.pi * i / N * 2)), k=.2)
        it = shade(0, -26, 9, 12) + you + pp + [q for x, z, m, ph in ((-9, 26, a, 0), (13, 36, a2, .4)) for q in shade(x, z, 9, 26) + world("whollydooleya", m, step("whollydooleya", m, i / N + ph, k, BOUND, du, {**base("whollydooleya"), "jaw": r(-30), "cheek": r(-15)}), x=x, z=z, y=1.5 * abs(math.sin(math.pi * (i / N + ph))))]
        for p in range(2):
            u = ((i - 5) % 25 - p * 5) / 9
            if 0 < u < 1: it += ring(3 + 12 * u, -math.pi * .75, math.pi * .75, -40, 0, 14, 25)
        fr.append(take(it, sc=4, cx=196, cy=182, hz=48, lawn=meadow(v * i, v * T, seed=10, n=30, keep=15, big=.8)))
    reel(fr, "whollydooleya_pup")
def tunnel_palorchestes():
    m = beast("palorchestes"); N, C = 20, 3; v = pace("palorchestes", .9) / N; T = N * C; L_ = v * T; fr = []; g = np.random.default_rng(3); stones = [(g.uniform(0, L_), g.uniform(3, 60), g.uniform(3, 8)) for _ in range(9)]
    dim = lambda f: (lambda x, y, z: f(x, y, z) * .5)
    def soil(s): return lambda x, y, z: ramp(hexs("4d3724", "5d4430", "6d5139", "7d5f44"), .1 + .5 * noise(np.floor(np.mod(z - s, L_) / 4), np.floor(y / 4), np.floor(x / 4)) + .3 * noise(np.floor(np.mod(z - s, L_)), y, x))
    for i in range(T):
        s = v * i; F_ = soil(s); u = i / N; P = step("palorchestes", m, u, .9)
        for S_, ph in (("L", 0), ("R", .5)):
            q = (u + ph) % 1; c = ease(0, .45, q) * (1 - ease(.5, .72, q)); P["F" + S_] = r(-4 + 66 * c, (10 if S_ == "L" else -10) * c, 0); P["F" + S_ + "2"] = r(14 * c); P["F" + S_ + "3"] = r(-34 * ease(.45, .65, q) * (1 - ease(.7, 1, q)))
        P["neck"] = r(2 + 3 * sin(2 * u)); ex = rider("palorchestes", m, P, "body", (0, 50, -6), {**SIT, "body": r(-24), "head": r(16)}, .5)
        earth_ = [(I, A(*Z), [cube(0, -26, 0, -130, 130, 48, F_), cube(0, 50, 66, -130, 130, 48, F_), cube(0, 66, 70, -130, 130, 48, BLADE), bar(24, 26, 0, 50, -130, 130, dim(F_)), cube(0, 0, 50, -130, -60, 48, F_)])]; peb = [(I, A(-24, y - 20 if y < 20 else 51 + y / 5, (z + s) % L_ + j * L_ - 2 * L_), [cube(0, 0, h * .6, 0, h, 1, solid(120, 118, 112))]) for z, y, h in stones for j in range(5)]
        it = earth_ + peb + world("palorchestes", m, P, ex, z=4) + sum([burst((x, 18, -56), ((i + o) % N) * .05, 9, 3 + o, dirt, 3.4, 30, 30) for x, o in ((-12, 9), (10, 19))], [])
        fr.append(take(it, yaw=112, pitch=9, sc=2.9, cx=196, cy=184, hz=400))
    reel(fr, "palorchestes_tunnel")
def rake_palorchestes():
    m = beast("palorchestes"); fr = []; T = 60; b = base("palorchestes"); up = {**b, "body": r(20), "neck": r(-12), "head": r(-6), "jaw": r(-18), "HL": r(-20), "HR": r(-20), "FL": r(84, -8, 0), "FR": r(84, 8, 0), "FL3": r(20), "FR3": r(20), "earL": r(-30), "earR": r(-30)}; dn = {**up, "body": r(8), "HL": r(-8), "HR": r(-8), "FL": r(20, 10, 0), "FR": r(20, -10, 0), "FL3": r(-20), "FR3": r(-20), "neck": r(-6)}
    for i in range(T):
        P = key(i, (10, b), (20, up), (24, up), (28, dn), (34, dn), (48, b)); it = shade(0, 2, 26, 56) + planted("palorchestes", m, P); h = 27
        for x, z, h in ((-9, -58, 27), (9, -62, 28)): it += folk(ZOMBIE, shamble(i / 12), x, z - 1.4 * max(0, 20 - i), 180) if i < h else fly((i - h) * .05, x, z, x * 3, -62, 66, yaw=180, spin=(200, 0, 100))
        fr.append(take(it + burst((0, 2, -44), (i - 28) * .05, 12, 4, dirt, 3, 40, 40), sc=2.8, cx=232, cy=186, hz=72, lawn=meadow(0, 240, seed=11, n=28, keep=26)))
    reel(fr, "palorchestes_rake")
def roll_pangolin():
    m, b = beast("pangolin"), PG.ball(); N = 10; w = pace("pangolin", 1.5) / N; T = 92; fr = []; runs = [0]; ang = 0; spd = lambda i: w if i < 20 or i >= 82 else val(i, (20, w), (30, 0), (40, 9), (66, 9), (74, 0), (82, w))
    for i in range(T): runs.append(runs[-1] + spd(i))
    tot = runs[-1]; zi = 50; stand = base("pangolin")
    for i in range(T):
        s = runs[i]; it = []; P = step("pangolin", m, i / N, 1.5) if i < 20 or i >= 82 else stand; c = ease(20, 28, i) * (1 - ease(74, 82, i))
        if c < 1:
            P = blend(P, PG.CURL, c); body = at(ground(m, P), k=.6) if c else world("pangolin", m, P); q = 1 - ease(20, 26, i) * (1 - ease(76, 82, i)); R, t = m.xf("mid", P); lo = min((R_ @ (x[0] + x[1] * A(a, b_, l)) + t_)[1] for R_, t_, cs in D.items(m, P) for x in cs for a in (0, 1) for b_ in (0, 1) for l in (0, 1)); seat = R @ A(0, 33, -2) + t - A(0, lo, 0)
            it += body
            if q > .05: it += [(R_ * q, (t_ - A(0, 11, 0)) * q + seat * .6 * A(1, q, 1), x) for R_, t_, x in D.items(YOU, {**SIT, "body": r(-14 * (1 - c))})]
        else:
            hop = max(0, 1 - ((i - 61) / 7) ** 2) * 24; ang = (s - runs[28]) / 14.7 * 57.3; pop = val(i, (28, .86), (30, 1.06), (32, 1), (72, 1), (74, .88)); it += at(PG.closed(b, ang), k=.6 * pop, y=hop)
        it = shade(0, 2, 22, 50 if c < 1 else 26) + it
        for x, z in ((-3, 0),):
            zz = -20 - (runs[zi] - s); it += (folk(ZOMBIE, shamble(i / 12), x, zz, 180) if zz > -150 else []) if i < zi else fly((i - zi) * .05, x, -20, -52, 60, 70, yaw=180) if i < zi + 22 else []
        fr.append(take(it, sc=3.3, cx=206, cy=186, hz=60, lawn=meadow(s, tot, seed=12, n=50, keep=20)))
    reel(fr, "pangolin_roll", 45)
def bug(u, k=1.0): c = of(hexs("26222a", "3a3440", "4c4452"), 0, .99); return at([(I, A(*Z), [cube(0, 2, 7, -4, 5, 8, c), cube(0, 2.4, 6.4, -9, -4, 6, c), *[cube(x, 4.4, 5.6, -9.3, -9, 1, solid(200, 30, 30)) for x in (-1.6, 1.6)]])] + [(rot(0, (a + 9 * math.sin(u * 5 + a)) * sg, -22 * sg), A(4 * sg, 4, 0), [bar(*mir(sg, 0, 10), -.6, .6, -.6, .6, c)]) for sg in (-1, 1) for a in (-34, -12, 12, 34)], k=k)
def tongue_pangolin():
    m = beast("pangolin"); fr = []; T = 56; b = base("pangolin"); aim = {**b, "neck": r(8), "head": r(-6), "FL": r(-6), "FR": r(8)}; far = 50; pink = of(TONGUE, .2, .9)
    for i in range(T):
        P = key(i, (8, b), (16, aim), (36, aim), (40, {**aim, "head": r(16), "neck": r(16)}), (44, {**aim, "head": r(4)}), (54, b)); it = shade(0, 2, 17, 60) + world("pangolin", m, P); R, t = m.xf("tongue0", P); q = (R @ (m.b["tongue0"][1] + A(0, 0, -3)) + t - A(0, FLOOR["pangolin"], 0)) * .6; reach = far * ease(16, 20, i) * (1 - ease(23, 32, i)); goal = A(0, 4, q[2] - far); tip = q + (goal - q) * reach / far
        if reach > 1: d = tip - q; L_ = np.linalg.norm(d); a = math.degrees(math.asin(d[1] / L_)); it += [(rot(a, 0, 0), q, [cube(0, -.8, .8, -L_, 0, 1.8, pink), cube(0, -1.3, 1.3, -L_ - 2, -L_ + 1, 3, pink)])]
        if i < 32: g = goal if i < 21 else tip; k = 1 if i < 27 else 1 - .6 * ease(27, 32, i); it += at(bug(i * .3 if i < 20 else 0, k), 0, g[2] - 4 * k - 1.2 * max(0, 14 - i), 180, 0 if i < 21 else max(0, g[1] - 4 * k))
        fr.append(take(it, sc=3.9, cx=246, cy=186, hz=60, lawn=meadow(0, 200, seed=13, n=24, keep=18)))
    reel(fr, "pangolin_tongue")
def trap_echidna():
    L_ = A(-.4, .8, .5); top_ = .6 + .46 * float((rot(13, 0, 0) @ rot(0, 128, 0) @ A(0, 1, 0)) @ L_ / np.linalg.norm(L_)); m = beast("echidna"); fr = []; T = 84; hits = (26, 38, 50, 60)
    for i in range(T):
        it = [(I, A(*Z), [cube(0, -30, 0, -400, 400, 800, solid(*(A(*MEADOW) / top_)))])] + at(EC.earth() + EC.free(m, EC.SUNK), k=.6); z = val(i, (0, -66), (24, -17), (60, 7), (99, 7)); hurt = any(0 <= i - h < 5 for h in hits); hop = sum(3 * max(0, 1 - abs(i - h - 2) / 2.5) for h in hits); slow = i > 24
        it += folk(HURT if hurt else ZOMBIE, shamble(i / (12 if not slow else 26)), 0, z, 180, hop + (4 if slow else 0), (4 * math.sin(i * 1.9) if hurt else 0, 0, 0)) if i < 62 else folk(HURT if i < 66 else ZOMBIE, {"aL": r(160, 0, -30), "aR": r(160, 0, 30)}, 0, z + 14, 0, val(i, (62, 6), (68, -10)), (90 * ease(62, 68, i), 0, 0)) if i < 80 else []
        it += folk(YOU, {"aL": r(4, 0, 0), "aR": r(4 + 150 * ease(64, 70, i) * (1 - ease(78, 83, i))), "head": r(0, 30, 0)}, -26, 32, 24)
        fr.append(take(it, pitch=13, sc=4, cx=186, cy=176, hz=44, lawn=meadow(0, 180, seed=14, n=26, keep=16, big=.8)))
    reel(fr, "echidna_trap")
def rise_echidna():
    m = beast("echidna"); fr = []; T = 70; st = {**EC.STAND, **EC.IN}; tr = at(EC.trunk(), k=.6)
    for i in range(T):
        u = ease(4, 18, i) * (1 - ease(56, 68, i)); P = blend(st, EC.UP, u); n = math.sin(i * .9) * (u > .95); P["head"] = r(P["head"][0][0] + 5 * n) if "head" in P else r(5 * n); out = max(0, math.sin(i * .45)) * (u > .95)
        for j in range(4): q = P.get(f"tongue{j}", (Z, Z)); P[f"tongue{j}"] = (q[0], (q[1][0], q[1][1], q[1][2] * (1 - out)))
        fr.append(take(shade(0, 6, 17, 24) + tr + at(ground(m, P), k=.6, z=9 * (1 - ease(3, 14, i) * (1 - ease(58, 68, i)))), yaw=74, pitch=9, sc=4.6, cx=196, cy=204, hz=84, lawn=meadow(0, 160, seed=15, n=22, keep=18, big=.7)))
    reel(fr, "echidna_rise")
ACTS = ["diprotodon_charge", "diprotodon_plug", "diprotodon_bath", "megatherium_stand", "megatherium_blow", "thylacoleo_drop", "thylacoleo_climb", "whollydooleya_scandal", "whollydooleya_pup", "palorchestes_tunnel", "palorchestes_rake", "pangolin_roll", "pangolin_tongue", "echidna_trap", "echidna_rise"]
WALKS = ["walk_" + n for n in SCALE]
if __name__ == "__main__":
    for a in sys.argv[1:] or WALKS + ACTS: walk(a[5:]) if a[:5] == "walk_" else globals()["_".join(a.split("_")[::-1])]()
