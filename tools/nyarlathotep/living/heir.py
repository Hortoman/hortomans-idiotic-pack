"""Nyarlathotep, fourth phase, the one that got the head: the worm has torn itself loose with his skull and has grown its own way to walk. Two rows of small soft arms, no two the same, that ripple under it. Nothing in it is an insect: no shell, no knee, no feelers.
    M = Heir(); heir(M, path, face, jaw, ...) -> Pose      python3 heir.py [move ... | slim | game | still]
    path: seven points from the neck back to the tail; the nine bones of the body lie on the curve through them"""
from thrall import *
from flesh import curve
from scipy.interpolate import PchipInterpolator as Pc
SEG_ = (13, 13, 13, 13, 13, 12.5, 12, 11, 11); NB = len(SEG_); NL = 7; WID = np.array((9.5, 11.5, 13.5, 15.5, 16.5, 16, 14, 11, 7.5, 3.6))
PATH = ((0, 50, -30), (0, 47, -14), (0, 30, -3), (0, 14, 12), (0, 11.5, 34), (0, 10.5, 58), (0, 7, 84))
def along(path):
    """the ten joints of the body on the curve, from the neck back"""
    C = curve([V(*p) for p in path], 240); X = [C[0]]; k = 0
    for l in SEG_:
        d = np.linalg.norm(C[k:] - X[-1], axis=1); j = np.nonzero(d >= l)[0]
        if len(j): j = k + j[0]; d1 = d[j - k]; d0 = d[j - k - 1] if j > k else 0; a = (l - d0) / max(1e-6, d1 - d0); X.append(X[-1] + unit(C[j - 1] + (C[j] - C[j - 1]) * a - X[-1]) * l if j else X[-1]); k = j
        else: X.append(X[-1] + unit(C[-1] - C[-8]) * l)
    return np.array(X)
class Heir:
    phase = "heir"
    def __init__(s, paint=True):
        s.S = Skeleton(); s.B = Skin((-62, -8, -74), (62, 96, 108), 1.0); s.frame(); s.flesh(); s.B.prune(); s.drop(); s.B.last = dust([(s.skull(0, 0, -2), 7, .6)]); (s.B.paint() and s.B.few(200)) if paint else None
    def drop(s):
        import json; f = HERE / "models" / "unseen_heir.json"; d = json.loads(f.read_text()) if f.exists() else {}
        if d.get("of") == len(s.B.quads): k = set(d["faces"]); s.B.quads = [q for i, q in enumerate(s.B.quads) if i not in k]
        elif d: print(f.name, "is old")
    def frame(s):
        from abyss import Abyss
        a = s.S.add; X = s.X = along(PATH); s.body = [a(f"b{i}", f"b{i-1}" if i else None, X[i], X[i + 1], (0, 1, 0)) for i in range(NB)]
        s.skull = Abyss(X[0] + V(0, 1, 0), rx(4), 1.22, host=2); a("skull", "b0", X[0], s.skull(0, 12, 0)); a("jaw", "skull", s.skull.hinge, s.skull.jaw(0, -4.4, -13)); s.legs = {}
        for i in range(NL):
            b = i + 2 if i < 7 else 8; c = (X[b] + X[b + 1]) / 2 if b < NB else X[-1]
            for e, n in ((-1, "R"), (1, "L")):
                k = 1 + .22 * math.sin(i * 2.4 + e * 1.3); p = X[b] * (.6 if e > 0 else .4) + X[b + 1] * (.4 if e > 0 else .6) + V(e * WID[b] * .40, -WID[b] * .18, 0); d = (V(e * .85, -.42, -.22), V(e * .9, -.30, .30), V(e * .7, -.05, .65)); L = (10.5 * k, 10 * k, 10 * k); P = [p]; [P.append(P[-1] + unit(x) * l) for x, l in zip(d, L)]; s.legs[i, n] = ([a(f"g{i}{j}{n}", f"g{i}{j-1}{n}" if j else f"b{b}", P[j], P[j + 1], (0, 1, 0)) for j in range(3)], P, k, e)
        s.mane = []
        for i, (g, l) in enumerate(((-62, 26), (-24, 34), (18, 30), (57, 37), (118, 24), (-125, 28))):   # longer ones round the neck: these it uses for hands
            r_ = math.radians(g); o = V(math.sin(r_), math.cos(r_), 0); p = X[1] + o * 4.6; Q = [p, p + o * l * .34 + V(0, 0, l * .16), p + o * l * .62 + V(0, 0, l * .46), p + o * l * .72 + V(0, 0, l * .84)]; s.mane.append(([a(f"m{i}{j}", f"m{i}{j-1}" if j else "b1", Q[j], Q[j + 1], (0, 0, 1)) for j in range(3)], Q))
    def flesh(s):
        B, X = s.B, s.X; go = B.loft; vb = biopaint(.50); red = veinpaint(.30); top = lambda P: np.clip((P[..., 1] - np.interp(P[..., 2], (-30, -3, 12, 84), (47, 30, 13, 8))) / 9, -1, 1); hot = lambda P: np.clip(.36 - .62 * top(P), 0, .95)                       # it burns from below, between its feet
        fl = lambda t=.38, per=1.8: hosepaint(t, per, None, hot, 4.4)
        dors = lambda j: unit(np.cross(np.cross(X[j + 1] - X[j], V(0, 1, .35)), X[j + 1] - X[j])); vb = whitebone(); tentacle(go, s.body, X, WID, "crawler", dors, 10, .05, 4.0)
        for i, b in enumerate(s.body):
            u = X[i + 1] - X[i]
            f = unit(np.cross(np.cross(u, V(0, 1, .35)), u))
            for h in (.25, .75):                                                                   # his neck came along, and his back
                w = 4.4 - .34 * i; c = X[i] + u * h + f * ((WID[i] * (1 - h) + WID[i + 1] * h) * .43); L_ = (9, 13, 17, 18, 16, 13, 10, 7, 5)[i] * (1 if h < .5 else .62); d = unit(u)
                if w > 1.6: go(b, [c - d * 1.6, c, c + d * 1.6], [w, w * .7, w], vb, None, 5, f, solid=False); go(b, [c + f * .8, c + f * L_ * .55 + d * 2.0, c + f * L_ + d * 6.4], [2.4, 1.5, .15], vb, [3.4, 2.0, .2], 4, d, solid=False)
            for e in (-1, 1):                                                                      # cords along the flank, and from each a rib of gristle that goes nowhere
                sd = V(e, 0, 0); g = lambda t: X[i] + u * t + sd * (WID[i] * (1 - t) + WID[i + 1] * t) * .47 + f * (1.5 * math.sin(i * 1.7 + 3 * t + e)); go(b, [g(-.06), g(.5), g(1.04)], [2.2, 3.4, 2.0], red, [1.4, 2.0, 1.3], 5, sd, solid=False)
        go("b0", [X[0] + V(0, .6, 2.6), X[0] + V(0, 1.0, -5.6)], [9.4, 6.0], fl(.40), None, 8, (0, 1, 0), solid=False)
        LEGP = (deepworm(2.0, .5, 4.6), nightcrawler(2.0, None, .1, 4.6), gut(.3, 4.6), sinew(.6, 4.8)); MANE = (artery(4.8), gut(.5, 4.6), deepworm(2.2, .6, 4.6), sinew(.7, 4.8), veinblue(4.8), nightcrawler(2.2, None, .05, 4.6))
        for (i, n), (row, P, k, e) in s.legs.items():
            W = np.array((6.0, 4.4, 2.8, .12)) * k
            for j, b in enumerate(row): u = P[j + 1] - P[j]; go(b, [P[j] - u * .16, P[j] + u * .55, P[j + 1] + u * (.10 if j < 2 else 0)], [W[j], (W[j] + W[j + 1]) / 2 + .2, W[j + 1]], LEGP[(2 * i + (e > 0)) % 4], None, 6, (0, 1, 0), (.5 if j else 0, 0), s0=j * 9., solid=False)
        for i, (row, Q) in enumerate(s.mane):
            W = (4.6, 3.4, 2.1, .12)
            for j, b in enumerate(row): u = Q[j + 1] - Q[j]; go(b, [Q[j] - u * .14, Q[j + 1] + u * (.08 if j < 2 else 0)], [W[j], W[j + 1]], MANE[i], None, 6, (0, 0, 1), (.5 if j else 0, 0), s0=j * 11., solid=False)
        for k in range(5): a = 2 * math.pi * k / 5; o = V(math.cos(a), math.sin(a) * .7, 0); L_ = (16, 9, 20, 11, 14)[k]; z = X[-1]; go(s.body[-1], [z + o * 1.2 - V(0, 0, 4), z + o * 3 + V(0, 0, L_ * .5), z + o * 4.4 + V(0, -1.6, L_)], [3.4, 2.0, .12], (gut(.8), sinew(.9))[k % 2], None, 5, (0, 1, 0), solid=False)                              # where it was one with him
        A = np.linspace(-2.1, 2.1, 11); p0 = X[1] * .7 + X[0] * .3; fan(B, "b0", [p0 + V(math.sin(a) * 5, math.cos(a) * 5, 0) for a in A], [p0 + V(math.sin(a) * (32 + 5 * math.sin(i * 2.9)), 5 + math.cos(a) * (34 + 5 * math.sin(i * 2.9)), 12) for i, a in enumerate(A)], 3.0, .80, .42)
        empty(B, "b0", p0 + V(-17, 6, 7), (-6, -24, 3), (1, 0, .4), 10)
        s.skull.build(B)
def heir(M, path=PATH, face=(6, 0, 0), jaw=10.0, u=0.0, t=0.0, step=0.0, lift=0.0, flare=0.0, side=0.0, roll=0.0):
    """u: where in the ripple the small arms are; step: how long their stride is; lift 1: they let go of the ground; flare: the mane spreads; t: turns of its own unrest"""
    S = M.S; P = Pose(S); X = along(path); T2 = 2 * math.pi * t; X0 = M.X; ups = []
    for i, b in enumerate(M.body):
        d0, d = X0[i + 1] - X0[i], X[i + 1] - X[i]; a = unit(np.cross(V(1, 0, 0), d0)); lat = ups[-1] if ups else V(1, 0, 0); h = V(d[2], 0, -d[0]); h = unit(h) if np.linalg.norm(h) > .25 * np.linalg.norm(d) else lat; h = h if h @ (ups[-1] if ups else V(1, 0, 0)) > 0 or not ups else -h; h = unit(h * .7 + lat * .3); ups.append(h); up = unit(np.cross(h, d)); rr = roll * (0, .55, 1, 1, 1, .9, .6, .3, .1)[i]; up = spin(d, rr) @ up if abs(rr) > .1 else up; P.H[b] = X[i].copy(); P.R[b] = frame(d, up) @ frame(d0, unit(np.cross(V(1, 0, 0), d0))).T
    P.world("skull", ry(face[1]) @ rx(-face[0]) @ rz(face[2] + 3 * math.sin(T2 + 1))); P.turn("jaw", rx(-jaw))
    for (i, n), (row, Q0, k, e) in M.legs.items():
        p = P.seat(row[0]); par = S[row[0]]["par"]; R = P.R[par]; o = unit((R @ V(e, 0, 0)) * (1, .0, 1)); fw = unit(np.cross(o, V(0, 1, 0)) * e * -1); x = (u - .145 * i - (.5 if e > 0 else 0)) % 1; duty = .62
        if x < duty: f = step * (x / duty - .5); h = 0.
        else: w = (x - duty) / (1 - duty); w = w * w * (3 - 2 * w); f = step * (.5 - w); h = 7.5 * math.sin(math.pi * w) * min(1, step / 8)
        far = 24.5 * k + 2.0 * math.sin(i * 1.9 + e); g = p + o * far - fw * f; high = float(np.clip((p[1] - 15) / 10, 0, 1)); high = max(high, lift, min(1., abs(roll) / 60)); g[1] = 1.3 + h; w1 = math.sin(T2 * 2 + i * .9 + e); w2 = math.cos(T2 + i * 1.7 + e); air = p + (R @ V(e * (19 + 2 * w1), -16 + 4 * w2, 6 + 3 * w1)) * k; g = g * (1 - high) + air * high; g[1] = max(1.3, g[1]); s_ = math.sin(i * 1.3 + e + 2 * math.pi * x) * .5 + .75; Lk = [S[b_]["L"] for b_ in row]; q1 = p + unit(unit(g - p) * (1, 1, 1) + V(0, -.10 - .15 * high, 0) - fw * .62 * s_ * (1 - high)) * Lk[0]; v = g - q1; D = float(np.linalg.norm(v)); D_ = min(D, (Lk[1] + Lk[2] * .55) * .98); a_ = unit(v); A_ = float(np.clip((Lk[1] ** 2 + D_ ** 2 - (Lk[2] * .55) ** 2) / (2 * Lk[1] * max(D_, 1e-3)), -1, 1)); bend = unit(fw * .9 * s_ + V(0, .22 + .5 * high, 0)); bend = unit(bend - a_ * (bend @ a_)); q2 = q1 + (a_ * A_ + bend * math.sqrt(1 - A_ * A_)) * Lk[1]; q2[1] = max(1.8, q2[1]); q2 = q1 + unit(q2 - q1) * Lk[1]; e_ = unit(unit(g - q2) * .6 + (o * .5 - fw * .75 * s_) * (1 - .6 * high) + V(0, .5 * high * (1 + w2) - .25 * high, 0)); q3 = q2 + e_ * Lk[2]; q3[1] = max(1.0, q3[1]); Q = [p, q1, q2, q3]          # never a knee: it bends along the ground, like something poured out
        for j, b_ in enumerate(row): c0, c1 = Q0[j + 1] - Q0[j], Q[j + 1] - Q[j]; P.H[b_] = np.array(Q[j]); P.R[b_] = frame(c1, V(0, 1, 0) if abs(unit(c1)[1]) < .95 else o) @ frame(c0, V(0, 1, 0)).T
        
    for a, (row, _) in enumerate(M.mane):
        g = math.radians((-62, -24, 18, 57, 118, -125)[a]); o = V(math.sin(g), math.cos(g), 0); ax = np.cross(o, V(0, 0, 1))
        for j, b in enumerate(row): ph = T2 * (1 + a % 2) + .9 * a - 1.1 * j; P.turn(b, spin(ax, -flare * (30, 22, 14)[j]) @ rx((5 + 6 * j) * math.sin(ph)) @ rz((4 + 6 * j) * math.cos(ph + a)))
    return P
REST_H = dict(roll=0.0, path=PATH, face=(6, 0, 0), jaw=10.0, lift=0.0, flare=0.0)
def hkey(ks, n): f = np.array([k[0] for k in ks], float); v = np.array([np.asarray(k[1], float) for k in ks]); return Pc(f, v, axis=0)(np.clip(np.arange(n), f[0], f[-1])) if len(ks) > 1 else np.repeat(v, n, 0)
def hact(M, n, travel=None, stride=34.0, end=None, **tr):
    """tracks of heir(); where it moves over the ground the small arms ripple as fast as the ground goes by"""
    K = {}
    for k in REST_H:
        s = REST_H[k]; v = list(tr.get(k, [])); v = ([(0, s)] if not v or v[0][0] > 0 else []) + v; v = v + ([(n - 1, s)] if v[-1][0] < n - 1 and end is None else []); K[k] = hkey(v, n)
    T = hkey(travel, n) if travel else np.zeros(n); return [heir(M, K["path"][i], tuple(K["face"][i]), float(K["jaw"][i]), T[i] / stride + .3 * i / 30 * (abs(T[min(i + 1, n - 1)] - T[max(i - 1, 0)]) < .4), i / 100, min(20., 6 + abs(T[min(i + 1, n - 1)] - T[max(i - 1, 0)]) * 6), float(K["lift"][i]), float(K["flare"][i]), 0., float(K["roll"][i])) for i in range(n)], T
mv = lambda *d: tuple(tuple(np.add(p, d)) for p in PATH)
def cob(h, x=0., z=0., lean=0.): return ((x, h, -30 + z), (x * .9, h - 3, -13 + z), (x * .6, h * .62, 0 + z * .3 + lean), (x * .25, h * .26 + 2, 13), (0, 11.5, 33), (0, 10.5, 57), (0, 7, 83))
def flat(x=0., z=0., y=20.): return ((x, y, -58 + z), (x * .8, y - 4, -42 + z), (x * .5, 14, -22 + z), (x * .2, 12, 2 + z), (0, 11.5, 28 + z), (0, 10.5, 54 + z), (0, 7, 80 + z))
IH = lambda T, tell, hits, op, **k: dict(loop=False, travel=T, tell=tell, hits=hits, open=op, **k)
def h_idle(M, n=120):
    """it never holds the head still, and never the same way twice; the small arms feel the floor for you"""
    out = []
    for i in range(n): a = 2 * math.pi * i / n; s, c = math.sin(a), math.cos(a); x = 13 * s; h = 50 + 4 * math.sin(2 * a + .5); out.append(heir(M, ((x, h, -30 + 2 * c), (x * .9, h - 3, -14), (x * .5 - 2 * c, 30, -3), (-3 * c, 14, 12), (4 * math.sin(a + 1), 11.5, 34), (-5 * math.sin(a + .4), 10.5, 57), (7 * math.sin(a - .4), 7, 82)), (6 + 4 * math.sin(2 * a), -10 * s, 9 * math.sin(a + .8)), 10 + 8 * max(0, math.sin(2 * a)), i / n, i / n, 6))
    return out, dict(loop=True, travel=np.zeros(n))
def h_run(M, n=30, stride=68.0):
    """low and fast, the head out in front; the body follows it like water follows a finger"""
    out = []
    for i in range(n): a = 2 * math.pi * i / n; X = [(8 + 1.6 * k) * math.sin(a - .85 * k) for k in range(7)]; B = flat(0, 4, 31 + 2.5 * math.sin(2 * a)); out.append(heir(M, tuple((X[k] * (.5 if k == 0 else 1), B[k][1], B[k][2]) for k in range(7)), (10, 7 * math.cos(a), 8 * math.sin(a + .5)), 16 + 8 * math.sin(2 * a), 2 * i / n, i / n, 22, 0, -.6))
    return out, dict(loop=True, travel=np.arange(n) / n * stride, stride=stride)
def h_snap(M, n=54):
    """back, and through you"""
    P, T = hact(M, n, [(0, 0), (12, -5), (18, 30), (n - 1, 30)], path=[(6, cob(70, -12, 10, 4)), (13, cob(78, -18, 18, 6)), (18, flat(0, 0, 25)), (30, flat(0, 3, 24))], face=[(6, (-4, -10, 18)), (12, (-8, -14, 30)), (18, (12, 0, 0)), (30, (14, 0, -8))], jaw=[(12, 46), (17, 50), (19, 0), (30, 4)], flare=[(12, 1), (18, -.8), (30, 0)]); return P, IH(T, (3, 13), [(15, 20, "skull")], (22, 42))
def h_twice(M, n=74):
    """right, and before you are up, left"""
    P, T = hact(M, n, [(0, 0), (11, -3), (17, 16), (27, 16), (34, 38), (n - 1, 38)], path=[(6, cob(60, 26, 6, 3)), (10, cob(62, 34, 12, 5)), (17, flat(-22, 4, 25)), (25, cob(60, -32, 12, 4)), (33, flat(22, 0, 25)), (46, flat(18, 4, 24))], face=[(10, (0, -20, -20)), (17, (12, 18, 10)), (25, (0, 24, 20)), (33, (12, -18, -10)), (46, (14, -8, 0))], jaw=[(10, 40), (18, 0), (25, 44), (34, 0), (46, 12)], flare=[(10, .8), (17, -.6), (25, .8), (33, -.6)]); return P, IH(T, (3, 12), [(14, 19, "skull"), (30, 35, "skull")], (38, 62))
def h_whirl(M, n=80):
    """it bites its own tail for a moment, and then lets the tail go"""
    def curl(g, r=30., open_=0.): return tuple((math.sin(math.radians(g - 46 * k)) * (r * (.55 + .12 * k) + open_ * k * 3.2), 12 + (18 if k == 0 else 6 if k == 1 else 0) - .4 * k, -math.cos(math.radians(g - 46 * k * (1 - .5 * open_))) * (r * (.55 + .12 * k) + open_ * k * 3.2) + 14) for k in range(7))
    P, T = hact(M, n, None, path=[(16, curl(20)), (22, curl(0)), (28, curl(120, 30, .5)), (35, curl(265, 30, 1)), (44, curl(350, 30, 1)), (54, curl(380, 32, .7))], face=[(16, (20, -30, 0)), (22, (22, 0, 0)), (28, (20, -120, 0)), (35, (20, -265, 0)), (44, (18, -350, 0)), (54, (14, -372, 0)), (n - 1, (6, -360, 0))], jaw=[(16, 4), (54, 20)]); return P, IH(T, (6, 23), [(25, 43, "b8"), (25, 43, "b7")], (46, 68))
def h_spring(M, n=78, far=96.0):
    """gathers into a spring; goes over your head as easily as at it"""
    low = ((0, 26, -16), (6, 18, -6), (-16, 12, 4), (17, 12, 16), (-15, 11, 28), (12, 10, 40), (0, 7, 54)); air = lambda h, a: tuple((0, h + a * (3 - k) * 5.5 - 1.6 * (k - 3) ** 2 + 12, -56 + 23 * k) for k in range(7))
    P, T = hact(M, n, [(0, 0), (20, -6), (23, 4), (38, far), (n - 1, far)], path=[(14, low), (20, low), (26, air(44, 1.4)), (32, air(58, 0)), (38, tuple((0, max(12, 30 + (k - 2) * 7), -52 + 21 * k) for k in range(7))), (45, flat(0, 2, 25)), (56, flat(4, 6, 27))], face=[(20, (-14, 0, 0)), (27, (-20, 0, 0)), (37, (30, 0, 0)), (46, (14, 0, 0))], jaw=[(20, 20), (28, 54), (36, 54), (39, 0), (50, 14)], lift=[(20, 0), (25, 1), (37, 1), (42, 0)], flare=[(20, 0), (28, 1.1), (36, 1.1), (42, -.4)]); return P, IH(T, (6, 21), [(30, 40, "skull")], (42, 66), air=(23, 40))
def h_bore(M, n=128):
    """into the ground, head first, all of it. (The game heaves the earth where you stand.) Then it stands up through you"""
    under = tuple((0, -46 - 6 * k, -20 + 6 * k) for k in range(7)); up = lambda y: tuple((1.5 * math.sin(k * 1.4), y - 15.5 * k, -20 + .8 * k) for k in range(7))
    P, T = hact(M, n, None, path=[(12, cob(66, 0, 8, 4)), (20, ((0, 16, -34), (0, 30, -28), (0, 34, -12), (0, 20, 4), (0, 12, 24), (0, 11, 48), (0, 7, 74))), (27, ((0, -30, -30), (0, -8, -32), (0, 14, -26), (0, 24, -8), (0, 14, 14), (0, 11, 38), (0, 7, 64))), (36, ((0, -62, -20), (0, -46, -24), (0, -26, -28), (0, -4, -30), (0, 14, -18), (0, 12, 4), (0, 7, 30))), (46, under), (70, up(-34)), (76, up(74)), (80, up(82)), (90, up(78)), (104, cob(58, 8, 0, 0))], face=[(12, (-10, 0, 0)), (20, (62, 0, 0)), (46, (80, 0, 0)), (60, (-74, 0, 0)), (78, (-74, 0, 0)), (90, (0, 0, 16)), (104, (10, 0, 8))], jaw=[(12, 30), (20, 6), (60, 50), (74, 54), (79, 0), (90, 20)], lift=[(16, 0), (24, 1), (92, 1), (108, 0)], flare=[(20, -1), (70, -1), (84, 1), (104, 0)]); return P, IH(T, (6, 22), [(18, 24, "skull"), (71, 78, "skull")], (84, 116), under=(44, 70), heaves=[50])
def h_spit(M, n=92):
    """it coughs up what it has left of him: three burning lumps, each at where you are going to be"""
    k = lambda a, x: [(a - 5, cob(60, x, 12, 4)), (a, cob(50, x, -10, -3)), (a + 5, cob(56, x * .5, 2, 0))]; P, T = hact(M, n, None, path=[(7, cob(82, -2, 6, 5)), (13, cob(88, -4, 12, 8)), (18, cob(50, -8, -10, -3)), (23, cob(56, -4, 2, 0))] + k(33, 9) + k(48, 0) + [(66, cob(46, 0, 0, 0))], face=[(7, (-30, 0, 0)), (13, (-46, 6, 0)), (18, (10, 6, 0)), (28, (-18, -6, 0)), (33, (10, -6, 0)), (43, (-18, 0, 0)), (48, (12, 0, 0)), (62, (18, 0, 14))], jaw=[(13, 8), (17, 54), (23, 10), (28, 8), (32, 54), (38, 10), (43, 8), (47, 56), (62, 26)], flare=[(13, 1.6), (18, -.3), (28, .9), (33, -.3), (43, 1.1), (48, -.4)]); return P, IH(T, (4, 16), [], (54, 82), throws=[18, 33, 48])
def h_clutch(M, n=114):
    """the long ones round its neck close on you, and it chews. What it takes it keeps"""
    b = lambda y: ((0, y, -26), (0, y - 1, -10), (0, 33, 1), (0, 15, 13), (0, 11.5, 34), (0, 10.5, 58), (0, 7, 84)); P, T = hact(M, n, [(0, 0), (12, -4), (20, 34), (n - 1, 34)], path=[(6, cob(36, 0, 10, 0)), (12, cob(27, 0, 16, 0)), (20, flat(0, 4, 27)), (25, flat(0, 6, 27)), (38, b(62)), (80, b(60)), (86, cob(48, 0, -8, 0))], face=[(12, (0, 0, 0)), (20, (10, 0, 0)), (38, (34, 0, 0)), (46, (34, 10, 14)), (54, (34, -10, -14)), (62, (34, 10, 14)), (76, (30, 0, 0)), (86, (-6, 0, 0))], jaw=[(12, 40), (20, 46), (24, 14), (40, 30), (46, 4), (50, 26), (56, 3), (60, 28), (66, 3), (80, 50), (90, 8)], flare=[(6, 2.2), (12, 3.0), (19, 2.2), (24, -2.6), (78, -2.6), (85, 1.4)]); return P, IH(T, (3, 15), [(17, 24, "grab")], (88, 110), feasts=[46, 56, 66], throws=84)
def h_roar(M, n=88):
    """the head goes up and back, the long arms stand round it: it has made itself a crown"""
    P, T = hact(M, n, None, path=[(12, cob(36, 0, 4, 0)), (26, cob(76, 0, 14, 4)), (64, cob(75, 0, 12, 4))], face=[(12, (20, 0, 0)), (26, (-30, 0, 0)), (32, (0, 0, 0)), (40, (0, 14, 12)), (48, (0, -14, -12)), (56, (0, 12, 10)), (64, (0, 0, 0))], jaw=[(24, 8), (31, 58), (62, 56), (70, 6)], flare=[(12, -1), (28, 1.9), (64, 1.9)]); return P, IH(T, (0, 30), [(31, 62, "voice")], (0, 0))
def h_rage(M, n=130):
    """the other one is dead. It goes still, looks at what is left over there, and then it is no longer afraid of anything"""
    P, T = hact(M, n, None, path=[(14, cob(58, 26, 12, 0)), (46, cob(57, 26, 12, 0)), (62, cob(24, 0, 2, 0)), (76, cob(22, 0, 4, 0)), (90, cob(80, 0, 16, 4)), (118, cob(76, 0, 12, 3))], face=[(14, (10, -64, 0)), (46, (12, -64, 18)), (62, (30, 0, 0)), (76, (30, 0, 0)), (90, (-34, 0, 0)), (98, (0, 0, 0)), (104, (0, 18, 16)), (111, (0, -18, -16)), (118, (0, 0, 0))], jaw=[(46, 2), (62, 0), (76, 0), (92, 60), (116, 58)], flare=[(46, -.6), (76, -1.4), (92, 2.1), (116, 2.0)]); return P, IH(T, (0, 0), [], (0, 0), voice=(92, 118))
def h_stagger(M, n=52):
    P, T = hact(M, n, [(0, 0), (9, -16), (n - 1, -16)], path=[(5, cob(66, 14, 22, 8)), (12, cob(40, -20, 12, 6)), (19, cob(25, -22, -6, 0)), (30, cob(26, -14, -8, 0))], face=[(5, (-40, 20, 20)), (12, (0, 30, 40)), (19, (26, 10, 30)), (30, (22, 0, 10))], jaw=[(5, 46), (19, 6), (30, 24)], flare=[(5, 1.4), (19, -1)]); return P, IH(T, (0, 0), [], (4, 40))
def h_pant(M, n=84):
    """rolled over, the burning belly up, the small arms feeling for a floor that is not there"""
    w = lambda i, p=0: math.sin(2 * math.pi * (i / n + p)); return [heir(M, ((14, 24 + w(i), -40), (15, 17, -25), (6, 12.5, -6), (-8, 11.5, 12), (-6, 11 + .7 * w(i, .2), 34), (8, 10, 54), (4, 7, 78)), (8, -14, 46 + 3 * w(i, .3)), 22 + 10 * w(i), 0, i / n, 3 + 2 * w(i, .1), .7, -.7, 0., 118 + 5 * w(i)) for i in range(n)], dict(loop=True, travel=np.zeros(n), open=(0, n))
def h_birth(M, n=110):
    """torn off: it falls out of the other one, lies there, and finds out that it can walk"""
    fall_ = lambda y: tuple((0, y + 6 * abs(k - 2), -30 + 15 * k) for k in range(7)); heap = ((-10, 23, -34), (4, 16, -26), (16, 12, -10), (2, 11.5, 6), (-16, 11, 18), (-2, 10, 38), (14, 7, 52)); P, T = hact(M, n, None, path=[(0, fall_(70)), (9, fall_(24)), (13, heap), (40, heap), (58, cob(30, -8, 2, 0)), (70, cob(28, 0, 2, 0)), (84, cob(72, 0, 14, 4)), (98, cob(64, 0, 6, 2))], face=[(0, (20, 0, 0)), (13, (10, 30, 50)), (40, (10, 30, 50)), (58, (20, 10, 0)), (84, (-26, 0, 0)), (96, (0, 0, 0))], jaw=[(0, 40), (13, 4), (40, 4), (72, 6), (86, 56), (98, 40)], lift=[(0, 1), (13, .8), (30, .5), (52, 0)], flare=[(0, .8), (13, -1), (60, -1), (86, 1.8)]); return P, IH(T, (0, 0), [], (0, 0), voice=(86, 100))
def h_bloom(M, n=130):
    """five meals. It stops, wherever it stands; it winds itself up, everything on it spreads, and it swells (the game scales it, see swell). It takes double while it does. Then it is not small any more: tower.birth, crown=True"""
    coil = lambda h, r, g=0.: tuple((math.sin(k * 1.15 + g) * r * (1 - .02 * k), max(9 - .3 * k, h * (1 - k / 3.2)), math.cos(k * 1.15 + g) * r - 6) for k in range(7)); P, T = hact(M, n, None, end=1, path=[(10, cob(58, 0, 4, 2)), (30, cob(26, 0, -4, 0)), (50, coil(40, 16)), (84, coil(62, 15, .5)), (112, coil(72, 13, .9)), (n - 1, coil(40, 12, 1.1))], face=[(10, (0, 0, 14)), (30, (30, 0, -20)), (50, (0, 0, 10)), (84, (-50, 0, -8)), (112, (-64, 0, 0)), (n - 1, (-20, 0, 0))], jaw=[(10, 10), (30, 4), (56, 30), (84, 54), (112, 58), (n - 1, 30)], flare=[(30, -1.2), (56, 1.4), (84, 2.4), (112, 3.0), (n - 1, 3.2)], lift=[(30, 0), (60, .8), (n - 1, 1)]); return P, IH(T, (0, 0), [], (24, 118), voice=(84, 116), swell=[(30, 1.0), (56, 1.12), (70, 1.08), (96, 1.35), (n - 1, 1.8)])
def h_eat(M, n=46):
    """a fed worm has come. It takes it as a heron takes an eel: up, and down"""
    P, T = hact(M, n, None, path=[(7, cob(48, 0, 2, 0)), (12, flat(0, 2, 20)), (16, flat(0, 4, 20)), (24, cob(80, 0, 8, 4)), (34, cob(74, 0, 8, 4))], face=[(12, (22, 0, 0)), (24, (-58, 0, 0)), (34, (-40, 0, 10))], jaw=[(9, 50), (14, 6), (20, 26), (24, 4), (28, 24), (32, 4)], flare=[(12, .6), (24, 1.4), (34, .4)]); return P, IH(T, (0, 0), [], (18, 40), swallows=24)
def h_death(M, n=100):
    """all the small arms let go, one row after the other, and the eyes are the last thing"""
    end = ((18, 22, -34), (10, 15, -22), (-4, 11, -6), (-14, 9.5, 12), (-4, 9, 32), (12, 8, 50), (20, 6, 72)); P, T = hact(M, n, None, end=1, path=[(8, cob(74, -10, 16, 6)), (26, cob(70, 10, 12, 6)), (40, cob(40, 16, 0, 0)), (48, end), (n - 1, end)], face=[(8, (-40, -20, -10)), (26, (-30, 24, 16)), (40, (10, 0, 20)), (48, (10, -30, 64)), (n - 1, (10, -30, 64))], jaw=[(8, 56), (30, 50), (48, 10), (60, 26), (n - 1, 30)], flare=[(8, 1.8), (40, .4), (54, -1.6), (n - 1, -1.8)], lift=[(30, 0), (60, .4), (n - 1, .4)], roll=[(36, 0), (52, 95), (n - 1, 104)]); return P, IH(T, (0, 0), [], (0, 0))
HMOVES = dict(birth=h_birth, idle=h_idle, run=h_run, snap=h_snap, twice=h_twice, whirl=h_whirl, spring=h_spring, bore=h_bore, spit=h_spit, clutch=h_clutch, roar=h_roar, rage=h_rage, stagger=h_stagger, pant=h_pant, death=h_death, bloom=h_bloom, eat=h_eat)
if __name__ == "__main__":
    from PIL import Image; from moves import sand_
    from moves import shifted
    M = Heir(); G = sand_()
    if len(sys.argv) > 1 and sys.argv[1] == "moves":
        import multiprocessing as mp; out = Path("/tmp/heirm"); out.mkdir(exist_ok=True)
        def job(name):
            P, x = HMOVES[name](M); n = len(P); T = x["travel"]; I = np.linspace(0, n - 1, 8 if not x["loop"] else 4).round().astype(int); ims = [scene(M.B.quads, shifted(P[i], -T[i] * (not x["loop"]) * .6), 140, 9, 2.7, 330, 280, (0, 36, 4), G, 1, (74, 62, 62)) for i in I]; Image.fromarray(np.concatenate(ims, 1)).save(out / f"{name}.png"); low = min(p.at(b, q.o + a * q.eu + c * q.ev)[1] for p in P[::4] for b in ("skull", "jaw") for q in M.B.quads[::3] if q.bone == b for a, c in ((0, 0), (1, 1))); return f"{name} {n} low {low:.1f}"
        with mp.get_context("fork").Pool(2) as pool: [print(r, flush=True) for r in pool.imap(job, sys.argv[2:] or HMOVES)]
        sys.exit()
    print("faces", len(M.B.quads), "bones", len(M.S.b), "texels", M.B.texels()); T = heir(M).bones(); S = lambda y, p, sc, at, W, H: scene(M.B.quads, T, y, p, sc, W, H, at, G if p > 0 else None, 2, (30, 32, 40), (), (130, 70))
    Image.fromarray(np.concatenate([np.concatenate([S(y, p, 7, (0, 34, 14), 900, 700) for y, p in r], 1) for r in (((160, 5), (118, 10)), ((90, 4), (35, 24)))], 0)).save("/tmp/heir.png")
