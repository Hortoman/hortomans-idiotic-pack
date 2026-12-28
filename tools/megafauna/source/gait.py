"""A stage for films: a walk whose feet stay where they step, a jointed player and zombie, riders, ground that passes by. Preview only."""
from kit import *
import pangolin_v2 as PG, echidna_v2 as EC, thylacoleo_v2 as TH, whollydooleya_v2 as WD, palorchestes_v2 as PA, diprotodon_v3 as DI, megatherium_v2 as ME
from pangolin_v2 import at, blend
from echidna_v1 import beside
sin = lambda u: math.sin(2 * math.pi * u)
SCALE = dict(diprotodon=.5, megatherium=.5, thylacoleo=.5, whollydooleya=1 / 3, palorchestes=.5, pangolin=.6, echidna=.6)
MEADOW = (122, 153, 78)
# legs ----------------------------------------------------------------------
SEQ = {"HL": 0, "FL": .25, "HR": .5, "FR": .75}; TROT = {"HL": 0, "FR": .03, "HR": .5, "FL": .53}; BOUND = {"HL": 0, "HR": .08, "FL": .45, "FR": .53}
def legs(m, P, base, u, stride, up, duty=.64, seq=SEQ, toe=22):
    """bends every leg so that its foot is on its mark; base is the standing pose the marks come from"""
    P = dict(P)
    for L, ph in seq.items():
        a, b, c = L, L + "2", L + "3"; piv = m.b[c][1]; Rs, ts = m.xf(c, base); mark = Rs @ piv + ts; p = (u + ph) % 1
        if p < duty: dz, dy, tip = stride * (p / duty - .5), 0, 0
        else: q = (p - duty) / (1 - duty); e = q * q * (3 - 2 * q); dz, dy, tip = stride * (.5 - e), up * math.sin(math.pi * q), -toe * math.sin(math.pi * q) * (1 - q) * 1.6
        goal = mark + A(0, dy, dz); q = np.zeros(2); A0, B0 = base.get(a, (Z, Z)), base.get(b, (Z, Z))
        def foot(q): P[a] = ((A0[0][0] + q[0], *A0[0][1:]), A0[1]); P[b] = ((B0[0][0] + q[1], *B0[0][1:]), B0[1]); R, t = m.xf(c, P); return (R @ piv + t)[1:]
        for _ in range(9):
            f = foot(q); e_ = goal[1:] - f
            if np.hypot(*e_) < .05: break
            J = np.stack([(foot(q + d) - f) / 1.5 for d in (A(1.5, 0), A(0, 1.5))], 1); q = np.clip(q + np.clip(np.linalg.solve(J.T @ J + .004 * np.eye(2), J.T @ e_), -16, 16), -75, 75)
        foot(q); C0 = base.get(c, (Z, Z)); P[c] = ((C0[0][0], *C0[0][1:]), C0[1]); R, _ = m.xf(c, P); f0 = Rs @ A(0, 0, -1); f1 = R @ A(0, 0, -1); turn = math.degrees(math.atan2(f0[1], -f0[2]) - math.atan2(f1[1], -f1[2])); P[c] = ((C0[0][0] + turn + tip, *C0[0][1:]), C0[1])
    return P
def tail(P, u, n, amp, base={}):
    for i in range(n): b = base.get(f"tail{i}", (Z, Z))[0]; P[f"tail{i}"] = r(b[0] + amp * .3 * sin(2 * u - .1 * i), b[1] + amp * sin(u - .09 * i), b[2])
    return P
def nod(P, u, k, **who):
    for n, ph in who.items(): b = P.get(n, (Z, Z)); P[n] = ((b[0][0] + k * sin(2 * u + ph), *b[0][1:]), b[1])
    return P
STRIDE = dict(diprotodon=(26, 5), megatherium=(30, 7), thylacoleo=(24, 6), whollydooleya=(20, 6), palorchestes=(24, 6), pangolin=(15, 4), echidna=(12, 3.4))
DUTY = .64
def beast(n, **k): b = dict(diprotodon=DI, megatherium=ME, thylacoleo=TH, whollydooleya=WD, palorchestes=PA, pangolin=PG, echidna=EC)[n]; m = b.beast(**k); return EC.wear(m) if n == "echidna" else m
def base(n):
    if n == "thylacoleo": return {"neck": r(-2), "head": r(-4), "jaw": r(-2)}
    if n == "whollydooleya": return {"neck": r(-6), "head": r(4), "lipL": r(0, 0, 16), "lipR": r(0, 0, -16)}
    if n == "palorchestes": return {"neck": r(-6), "head": r(-4), **PA.TL(0, 0, 0, 0, 0, 0, out=0), "jaw": r(-3)}
    if n == "megatherium": return {"neck": r(2), "head": r(-6), "jaw": r(-3)}
    if n == "pangolin": return {"head": r(8), "neck": r(6), **PG.IN}
    if n == "echidna": return {k: v for k, v in EC.WALK.items() if k[0] not in "FH"}
    return {"neck": r(-4), "head": r(3)}
def step(n, m, u, k=1.0, seq=SEQ, duty=DUTY, over=None):
    """one frame of the walk, u in cycles; k stretches the stride"""
    s, up = STRIDE[n]; b = {**base(n), **(over or {})}; P = dict(b); big = n in ("diprotodon", "megatherium"); root = next(iter(m.b)); lift_ = (.9 if big else .6) * k
    P[root] = ((P.get(root, (Z, Z))[0][0], P.get(root, (Z, Z))[0][1], (1.6 if big else 1.2) * sin(u + .1)), (0, lift_ * sin(2 * u + .1) - .5 * k, 0))
    nod(P, u, 2.2, neck=.1, head=.6)
    if n == "diprotodon": P = {**DI.sway(dict(P), u % 1, 1.1), "neck": P["neck"], "head": P["head"]}
    if n == "megatherium": tail(P, u, 4, 3)
    if n == "thylacoleo": tail(P, u, 5, 7, TH.STAND); P["chest"] = r(0, 3 * sin(u), 0); P["loins"] = r(0, -4 * sin(u), 0)
    if n == "whollydooleya": tail(P, u, 5, 6); P["chest"] = r(0, 3 * sin(u), 0)
    if n == "palorchestes": tail(P, u, 5, 4); P["earL"] = r(8 * sin(u), 0, 0); P["earR"] = r(8 * sin(u + .4), 0, 0)
    if n == "pangolin": tail(P, u, 5, 6); P["mid"] = r(0, 3 * sin(u)); P["chest"] = r(0, 3 * sin(u + .1))
    if n == "echidna": P["chest"] = r(0, 4 * sin(u), 0)
    return legs(m, P, b, u, s * k, up * k, duty, seq)
def pace(n, k=1.0, duty=DUTY): return STRIDE[n][0] * k / duty * SCALE[n]      # pixels of the game the ground moves in one cycle
FLOOR = {}
def world(n, m, P, extra=(), **where):
    """standing height, not the lowest point of each frame, so nothing trembles"""
    if n not in FLOOR: FLOOR[n] = min((R @ (c[0] + c[1] * A(i, j, l)) + t)[1] for R, t, cs in D.items(m, base(n)) for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1))
    return at([(R, t - A(0, FLOOR[n], 0), c) for R, t, c in D.items(m, P) + list(extra)], k=SCALE[n] * where.pop("size", 1), **where)
# people ----------------------------------------------------------------------
def human(skin=(196, 150, 118), shirt=(60, 132, 150), legs_=(62, 66, 110), hair_=(84, 58, 40)):
    from diprotodon_v2 import noise as nz
    fl = lambda c: (lambda x, y, z: A(*c) * (.93 + .12 * nz(x, y, z, 1))[..., None]); g, s, t = fl(skin), fl(shirt), fl(legs_); m = M("human", 1)
    m.bone("body", None, (0, 12, 0), [cube(0, 12, 24, -2, 2, 8, s)]); m.bone("head", "body", (0, 24, 0), [cube(0, 24, 32, -4, 4, 8, g)] + ([cube(0, 30, 32.4, -4.2, 4.2, 8.4, fl(hair_))] if hair_ else []) + [cube(k * 2, 27, 28.4, -4.3, -4, 1.4, solid(24, 20, 20)) for k in (-1, 1)])
    for k, n in SIDES: m.bone("a" + n, "body", (k * 6, 22, 0), [cube(k * 6, 12, 24, -2, 2, 4, g)]); m.bone("l" + n, "body", (k * 2, 12, 0), [cube(k * 2, 0, 12, -2, 2, 3.98, t)])
    return m
YOU = human(); ZOMBIE = human((86, 128, 72), (44, 116, 122), (58, 54, 116), None); HURT = human((206, 92, 74), (170, 76, 84), (150, 60, 96), None)
SIT = {"lL": r(72, 0, 24), "lR": r(72, 0, -24), "aL": r(48, 0, -6), "aR": r(48, 0, 6)}
def run(u, k=1.0): return {"lL": r(34 * k * sin(u)), "lR": r(-34 * k * sin(u)), "aL": r(-30 * k * sin(u)), "aR": r(30 * k * sin(u))}
def shamble(u): return {"lL": r(24 * sin(u)), "lR": r(-24 * sin(u)), "aL": r(86 + 4 * sin(u)), "aR": r(86 - 4 * sin(u))}
def rider(n, m, P, bone, seat, pose=SIT, lean=.6, who=None):
    """sits on a bone of the beast, in the beast's own units"""
    R, t = m.xf(bone, P); p = R @ A(*seat) + t; a = math.degrees(math.atan2((R @ A(0, 0, -1))[1], -(R @ A(0, 0, -1))[2])); Q = rot(a * lean, 0, 0) / SCALE[n]; return [(Q @ R_, Q @ (t_ - A(0, 11, 0)) + p, c) for R_, t_, c in D.items(who or YOU, pose)]
def folk(m, P, x=0, z=0, yaw=0, y=0, spin=None):
    it = D.items(m, P)
    if spin: S = rot(*spin); it = [(S @ R, S @ (t - A(0, 14, 0)) + A(0, 14, 0), c) for R, t, c in it]
    return at(it, x, z, yaw, y)
# ground ----------------------------------------------------------------------
BLADE = of(hexs("4f6d33", "5d7d3b", "6c8d45"), 0, .99); DARKER = solid(110, 140, 70)
def meadow(run_, period, seed=1, n=9, wide=120, near=70, keep=20, colour=DARKER, big=1.0):
    """tufts and patches that pass by; the pattern repeats after `period`, so the film closes"""
    g = np.random.default_rng(seed); o = []; reps = math.ceil(420 / period) + 1; n = max(n, round(period / 9))
    for i in range(n):
        x = -keep - (wide - keep) * ((i // 2 + g.uniform(0, 1)) / (n / 2)) if i % 2 else keep + (near - keep) * ((i // 2 + g.uniform(0, 1)) / (n / 2)); z0 = g.uniform(0, period); h = g.uniform(2.5, 6) * big; s = g.uniform(5, 15) * big
        for j in range(reps):
            z = (z0 + run_) % period + (j - reps / 2) * period
            o += [(I, A(x, 0, z), [cube(a * big, 0, h * q, (b - .7) * big, (b + .7) * big, 1.5 * big, BLADE) for a, b, q in ((0, 0, 1), (2.4, 1.3, .65), (-2.2, -.9, .55))])] if i % 3 else [(I, A(x, 0, z), [cube(0, -.4, .05, -s * .4, s * .4, s, colour)])]
    return o
def shade(x, z, w, l, yaw=0, y=0): return at([(I, A(*Z), [cube(0, 0, .12, -l / 2, l / 2, w * .72, solid(92, 120, 58)), cube(0, 0, .1, -l * .38, l * .38, w, solid(92, 120, 58))])], x, z, yaw, y)
def burst(p, u, n=9, seed=3, col=None, size=2.2, v=34, up=40, g_=90):
    """bits that fly from a point, u in seconds"""
    if u < 0 or u > .9: return []
    g = np.random.default_rng(seed); col = col or of(hexs("6b4a30", "84603f", "5a7a38"), 0, .99); o = []
    for i in range(n):
        d = A(g.uniform(-1, 1) * v, g.uniform(.4, 1) * up, g.uniform(-1, 1) * v); q = A(*p) + d * u + A(0, -g_ * u * u / 2, 0); s = size * g.uniform(.6, 1.2)
        if q[1] > -1: o.append((rot(u * 400 * g.uniform(-1, 1), u * 300, 0), q, [cube(0, -s / 2, s / 2, -s / 2, s / 2, s, col)]))
    return o
def fly(u, x0, z0, vx, vz, up=70, g_=190, yaw=0, spin=(-260, 0, 120)):
    """a zombie thrown at u = 0 (seconds)"""
    y = up * u - g_ * u * u / 2; land = 2 * up / g_
    if u < land: return folk(HURT if u < .35 else ZOMBIE, {"aL": r(150, 0, -40), "aR": r(150, 0, 40), "lL": r(30), "lR": r(-30)}, x0 + vx * u, z0 + vz * u, yaw, max(0, y), tuple(s * u for s in spin))
    return folk(ZOMBIE, {"aL": r(160, 0, -30), "aR": r(160, 0, 30)}, x0 + vx * land, z0 + vz * land, yaw, -10, (-90, 0, 0))
# camera ----------------------------------------------------------------------
W, H = 400, 240
def take(it, yaw=128, pitch=9, sc=2, cx=200, cy=190, hz=None, sky=SKY, soil=MEADOW, ss=2, lawn=()):
    """lawn: tufts, left out where they would stand against the sky"""
    V = rot(pitch, 0, 0) @ rot(0, yaw, 0); it = [(R, t, c) for R, t, c in lawn if cy - (V @ t)[1] * sc > (hz or 96) + 9 * sc * (c[0][1][1] > 1)] + it
    return shot(it, yaw, pitch, sc, cx, cy, W, H, hz=hz or 96, sky=sky, soil=soil, ss=ss)
def reel(fr, name, ms=50, q=62): os.makedirs(f"{OUT}/films", exist_ok=True); fr[0].save(f"{OUT}/films/{name}.webp", save_all=True, append_images=fr[1:], duration=ms, loop=0, quality=q, method=6); print(name, len(fr), "frames", os.path.getsize(f"{OUT}/films/{name}.webp") // 1000, "KB", flush=True)
def strip(names, path, cols=6, w=300):
    """a contact sheet: a row of moments for each film"""
    rows = []
    for n in names:
        im = Image.open(f"{OUT}/films/{n}.webp"); k = im.n_frames; row = []
        for i in range(cols): im.seek(int(i * k / cols)); row.append(im.convert("RGB").resize((w, w * im.height // im.width), Image.LANCZOS))
        rows += row
    sheet(rows, cols, path)
