"""What the third body does (2026-12-31). Nobody in there wants the same thing: the arms walk, the worm hunts, and the dead man in front claws at whatever comes close, whether it helps or not.
    l0 front right, l1 front left, l2 l3 the sides, l4 l5 behind. steps: (arm, from, to, (x, z) in the world, how high)      python3 moves3.py [move ...] -> sheets in /tmp/nyar3"""
from thrall import *
from scipy.interpolate import PchipInterpolator as Pc
ease = lambda x: x * x * x * (10 - 15 * x + 6 * x * x)
def key(ks, n): f = np.array([k[0] for k in ks], float); v = np.array([np.asarray(k[1], float) for k in ks]); return Pc(f, v, axis=0)(np.clip(np.arange(n), f[0], f[-1])) if len(ks) > 1 else np.repeat(v, n, 0)
R0 = lambda k, *d: tuple(np.asarray(REST[k], float) + (d or 0))
W0 = lambda k, x=0, z=0: (REST[f"l{k}"][0] + x, REST[f"l{k}"][2] + z)
def act3(M, n, travel=None, steps=(), late=None, **tr):
    if late: f_ = lambda k: k + late[1] * (k >= late[0]); n += late[1]; tr = {k: [(f_(a), b) for a, b in v] for k, v in tr.items()}; travel = [(f_(a), b) for a, b in travel] if travel else None; steps = [(q, f_(a), f_(b), *z) for q, a, b, *z in steps]
    K = {}
    for k, v in tr.items(): s = REST[k]; v = list(v); v = ([(0, s)] if v[0][0] > 0 else []) + v; v = v + ([(n - 1, s)] if v[-1][0] < n - 1 else []); K[k] = key(v, n)
    T = key(travel, n) if travel else np.zeros(n); L = {k: [W0(k)] for k in range(6)}; St = {k: [s for s in steps if s[0] == k] for k in range(6)}; out = []
    for i in range(n):
        F = {}
        for k in range(6):
            if f"l{k}" in K: continue
            p = np.array(W0(k), float); h = 0.0
            for _, a, b, xz, up in St[k]:
                if i >= a: u = ease(min(1, (i - a) / (b - a))); p = p + (np.array(xz, float) - p) * u; h = up * math.sin(math.pi * u) ** .9 if u < 1 else 0
            F[f"l{k}"] = (p[0], 3.4 + h, p[1] + T[i])
        out.append(thrall(M, **F, **{k: (float(v[i]) if v.ndim == 1 else tuple(v[i])) for k, v in K.items()}))
    return finish3(M, out, False, back=T), T
def home(far, at, gap=5, up=9): return [(k, at + gap * j, at + gap * j + 14, W0(k, 0, -far), up) for j, k in enumerate((0, 3, 4, 1, 2, 5))]                  # the arms follow, one after another
info = lambda T, tell, hits, open_, **k: dict(loop=False, travel=T, tell=tell, hits=hits, open=open_, **k)
def idle3(M, n=150):
    """the hump breathes. The head looks for you, both hands open and shut, never together, and his feet turn a little in the sand"""
    w = lambda a, p=0, k=1: a * np.sin(2 * np.pi * (k * np.arange(n) / n + p)); B = key([(0, R0("bite")), (30, (-22, 92, -54)), (54, (-24, 90, -55)), (76, (12, 104, -50)), (100, (16, 90, -56)), (124, (4, 88, -60)), (n - 1, R0("bite"))], n); F = key([(0, REST["face"]), (28, (12, 24, 16)), (54, (16, 18, -8)), (74, (2, -10, -12)), (100, (16, -20, 14)), (124, (18, -2, -6)), (n - 1, REST["face"])], n); g = lambda p: np.maximum(0, w(1, p, 2)) ** 2
    return finish3(M, [thrall(M, chest=V(*REST["chest"]) + V(1.2 * w(1, .2)[i], 1.6 * w(1)[i], .8 * w(1, .4)[i]), roll=4 + 2 * w(1, .1)[i], sway=8 * w(1, .3)[i], bow=R0("bow", 0, 1.5 * w(1)[i], 0), armR=R0("armR", 2 * w(1, .1)[i], 5 * g(.1)[i], -4 * g(.1)[i]), armL=R0("armL", 2 * w(1, .5)[i], 7 * g(.4)[i], -3 * g(.4)[i]), curlR=-14 + 44 * g(.02)[i], curlL=2 + 40 * g(.30)[i], bite=B[i], face=tuple(F[i]), jaw=12 + 10 * max(0, w(1, .4)[i]), cage=16 + 6 * w(1)[i]) for i in range(n)], True), dict(loop=True, travel=np.zeros(n))
def walk3(M, n=54, stride=46.0):
    """it pours itself forward: each arm lets go when its neighbour has hold, and he swings between them like a bell"""
    ph = (.00, .52, .36, .86, .70, .20); duty = .66; out = []
    for i in range(n):
        u = i / n; a = 2 * math.pi * u; F = {}
        for k in range(6):
            x = (u - ph[k]) % 1; x0, z0 = W0(k)
            if x < duty: F[f"l{k}"] = (x0, 3.4, z0 - stride * duty * .5 + stride * x)
            else: w = (x - duty) / (1 - duty); e = ease(min(1, w * 1.05)); F[f"l{k}"] = (x0 * (1 + .06 * math.sin(math.pi * w)), 3.4 + 15 * math.sin(math.pi * w) ** .9, z0 + stride * duty * .5 - stride * duty * e)
        s, c = math.sin, math.cos; out.append(thrall(M, **F, chest=V(*REST["chest"]) + V(3.2 * s(a), 2.0 * c(2 * a + .5), -5 + 2 * s(2 * a)), pitch=20 + 2.5 * s(2 * a + 1), yaw=5 * s(a + .6), roll=4 + 5 * s(a - .4), sway=14 * s(a - 1.2), hang=(8 * s(2 * a - 1), 9 * s(a - 1.4)), armR=R0("armR", 3 * s(a), 3 * s(2 * a), -4 - 8 * s(a + 1)), armL=R0("armL", 3 * s(a), 3 * s(2 * a + 1), -4 + 8 * s(a + 1)), bite=(-6 + 5 * s(a), 92 + 3 * c(2 * a), -62 - 3 * c(2 * a - .6)), face=(12, 4 * s(a), 6 * s(a + .8)), jaw=16 + 6 * s(2 * a)))
    T = np.arange(n) / n * stride; return finish3(M, out, True, back=T), dict(loop=True, travel=T, stride=stride)
def snap(M, late=None, n=70):
    """the neck lies back over the hump and comes over the top of him"""
    d = (late or (0, 0))[1]; P, T = act3(M, n, [(0, 0), (14, -3), (22, 9), (n - 1, 9)], home(9, 34, 4, 7), late=late, chest=[(14, (0, 78, 9)), (18, (0, 78, 9)), (23, (0, 62, -4)), (36, (0, 63, -3))], pitch=[(14, 8), (18, 8), (23, 28), (36, 27)], bite=[(9, (-14, 116, -22)), (14, (-8, 122, 2)), (18, (-8, 122, 3)), (23, (-2, 32, -64)), (34, (-2, 31, -61)), (50, (-12, 72, -54))], npole=[(14, (.2, 1, .5)), (23, (0, 1, 0))], face=[(9, (-8, 8, 20)), (18, (-10, 0, 24)), (23, (26, 0, 0)), (34, (28, 0, -6)), (50, (16, 6, 6))], jaw=[(12, 26), (18, 46), (22, 50), (24, 0), (34, 0), (46, 20)], armR=[(16, (-34, 62, -16)), (24, (-22, 26, -42)), (38, (-22, 24, -40))], armL=[(16, (32, 60, -14)), (24, (22, 24, -38)), (38, (22, 24, -36))])
    return P, info(T, (4, 18 + d), [(20 + d, 24 + d, "skull")], (26 + d, 48 + d))
def later(M): """it waits with the head laid back, and watches which way you roll"""; return snap(M, (15, 17))
def puppet(M, n=84):
    """he does it himself. Nobody told him to: right, left, both, and it hurts whatever stands in front of him"""
    P, T = act3(M, n, [(0, 0), (14, -2), (20, 5), (34, 12), (48, 20), (n - 1, 20)], [(0, 12, 21, W0(0, 0, -12), 8), (1, 26, 35, W0(1, 0, -16), 8)] + home(20, 50, 4, 7), chest=[(12, (0, 76, 6)), (20, (4, 66, -4)), (28, (0, 68, -4)), (34, (-4, 66, -6)), (42, (0, 76, 4)), (48, (0, 60, -8)), (60, (0, 60, -6))], pitch=[(12, 8), (20, 22), (42, 4), (48, 34), (60, 32)], yaw=[(12, -22), (20, 26), (26, 26), (34, -26), (42, 0)], sway=[(20, 20), (34, -20), (48, 0)], hang=[(20, (10, 10)), (34, (10, -10)), (48, (22, 0))],
        armR=[(8, (-38, 66, -8)), (13, (-38, 74, -4)), (17, (-30, 60, -38)), (21, (12, 40, -46)), (28, (14, 38, -30)), (40, (-26, 92, -22)), (44, (-22, 90, -30)), (49, (-10, 20, -52)), (62, (-12, 18, -44))], armL=[(20, (36, 56, -10)), (27, (36, 74, -6)), (31, (30, 60, -40)), (35, (-12, 36, -48)), (40, (26, 90, -22)), (44, (22, 90, -30)), (49, (10, 20, -52)), (62, (12, 18, -44))], curlR=[(12, -26), (20, 10), (40, -26), (49, 26), (62, 40)], curlL=[(27, -26), (34, 10), (40, -26), (49, 26), (62, 40)], bite=[(14, (-20, 112, -36)), (28, (20, 112, -36)), (42, (0, 118, -30)), (52, (0, 92, -52))], face=[(14, (24, -10, -20)), (28, (24, 10, 20)), (42, (20, 0, 0)), (52, (28, 0, 0))])
    return P, info(T, (3, 15), [(16, 22, "handR"), (30, 36, "handL"), (45, 50, "handR"), (45, 50, "handL")], (52, 74))
def pillars(M, n=104):
    """both front arms go up, higher than the head. They hang there. Then they are where you stand"""
    up = lambda e, k: [(0, REST[f"l{k}"]), (16, (e * 50, 40, -50)), (30, (e * 34, 112, -46)), (39, (e * 26, 116, -44)), (45, (e * (14 if k else 18), 3.4, -84)), (62, (e * (14 if k else 18), 3.4, -84)), (82, (e * 40, 22, -52)), (n - 1, REST[f"l{k}"])]
    P, T = act3(M, n, None, (), l0=up(-1, 0), l1=up(1, 1), chest=[(28, (0, 84, 16)), (39, (0, 86, 18)), (45, (0, 60, -8)), (62, (0, 60, -8))], pitch=[(28, -10), (39, -14), (45, 32), (62, 31)], hang=[(39, (24, 0)), (48, (-14, 0))], bite=[(20, (-6, 104, -46)), (39, (0, 118, -34)), (46, (0, 78, -58)), (62, (0, 74, -60))], face=[(39, (4, 0, 0)), (48, (26, 0, 0)), (62, (24, 0, 12))], jaw=[(30, 30), (39, 44), (46, 6), (60, 14)], armR=[(39, (-42, 78, -10)), (47, (-22, 22, -36))], armL=[(39, (42, 78, -10)), (47, (22, 22, -36))])
    return P, info(T, (12, 41), [(42, 47, "l05"), (42, 47, "l15")], (48, 80))
def sweep(M, n=100):
    """one arm, lying flat, drawn through the sand from one side to the other. What it does not hit it pushes in front of it. Jump, or be closer than it thinks"""
    Q = [(math.sin(a) * r, 4.0, -math.cos(a) * r - 6) for a, r in zip(np.radians((-96, -70, -40, -10, 22, 52, 78)), (74, 84, 88, 88, 84, 76, 62))]
    P, T = act3(M, n, None, [(3, 10, 24, W0(3, 4, -14), 8), (3, 76, 90, W0(3), 8)], l0=[(0, REST["l0"]), (14, (-70, 30, 16)), (26, (-78, 14, 14)), (31, (-76, 5, 8))] + [(33 + 3 * i, q) for i, q in enumerate(Q)] + [(62, (50, 6, -30)), (76, (-10, 40, -66)), (n - 1, REST["l0"])], chest=[(28, (4, 74, 8)), (42, (0, 58, -2)), (58, (-4, 62, -2))], yaw=[(28, -24), (52, 24), (64, 18)], roll=[(28, 14), (44, -8), (60, -8)], sway=[(28, -20), (52, 24)], hang=[(28, (0, -12)), (52, (0, 16))], bite=[(26, (18, 110, -44)), (44, (4, 104, -52)), (60, (-14, 100, -50))], face=[(26, (22, 26, 0)), (44, (30, 0, 0)), (54, (28, -24, 0))])
    return P, info(T, (8, 32), [(33, 52, "l05"), (33, 52, "l06")], (56, 84))
def roots(M, n=150):
    """four arms go into the ground, and it grows quiet. Then the floor under you moves. (The game heaves the earth at each of the four times, .7 s ahead, and the arm comes up there)"""
    dn = lambda k, a: [(0, REST[f"l{k}"]), (a, tuple(np.array(REST[f"l{k}"]) * (.92, 1, .92) + (0, 44, 0))), (a + 7, tuple(np.array(REST[f"l{k}"]) * (.80, 0, .80) + (0, 3.4, 0))), (118, tuple(np.array(REST[f"l{k}"]) * (.80, 0, .80) + (0, 3.4, 0))), (128, tuple(np.array(REST[f"l{k}"]) * (.9, 0, .9) + (0, 26, 0))), (n - 1, REST[f"l{k}"])]
    P, T = act3(M, n, None, (), l0=dn(0, 14), l1=dn(1, 18), l2=dn(2, 24), l3=dn(3, 28), chest=[(20, (0, 80, 4)), (36, (0, 56, 0)), (116, (0, 55, 0)), (130, (0, 78, 2))], pitch=[(20, 10), (36, 24), (116, 25)], bite=[(20, (0, 108, -46)), (38, (0, 60, -64)), (60, (-16, 56, -64)), (88, (18, 56, -64)), (112, (0, 58, -64)), (130, (0, 112, -42))], face=[(38, (24, 0, 0)), (60, (22, 22, 20)), (88, (22, -22, -20)), (112, (20, 0, 0)), (130, (-6, 0, 0))], jaw=[(38, 4), (110, 4), (130, 40)], armR=[(40, (-22, 14, -30)), (110, (-22, 14, -30))], armL=[(40, (21, 12, -30)), (110, (21, 12, -30))])
    return P, info(T, (10, 36), [(54, 58, "ground"), (68, 72, "ground"), (82, 86, "ground"), (96, 100, "ground")], (100, 126), sinks=[(21, "l0"), (25, "l1"), (31, "l2"), (35, "l3")], heaves=[33, 47, 61, 75])
def fall3(M, n=116, far=74.0):
    """for whoever keeps away: all six let go at once. It is in the air longer than anything that size should be, and he hangs under it with his arms out"""
    z = lambda k, s=1.0: REST[f"l{k}"]; fly = lambda k: [(0, REST[f"l{k}"]), (20, REST[f"l{k}"]), (27, tuple(np.array(REST[f"l{k}"]) * (1, 0, 1) + (0, 34, 20))), (36, tuple(np.array(REST[f"l{k}"]) * (1.05, 0, 1.05) + (0, 58, -4))), (43, tuple(np.array(REST[f"l{k}"]) * (1.08, 0, 1.08) + (0, 3.4, 0))), (74, tuple(np.array(REST[f"l{k}"]) * (1.08, 0, 1.08) + (0, 3.4, 0))), (88 + 2 * k, tuple(np.array(REST[f"l{k}"]) * (1.03, 0, 1.03) + (0, 8, 0))), (n - 1, REST[f"l{k}"])]
    P, T = act3(M, n, [(0, 0), (20, -5), (24, 0), (43, far), (n - 1, far)], (), **{f"l{k}": fly(k) for k in range(6)}, chest=[(18, (0, 50, 8)), (21, (0, 50, 8)), (32, (0, 116, 0)), (37, (0, 112, -2)), (43, (0, 45, -2)), (50, (0, 49, -2)), (72, (0, 48, -2)), (90, (0, 70, 2))], pitch=[(18, 26), (28, -4), (36, 14), (43, 34), (72, 32)], hang=[(28, (30, 0)), (42, (-20, 0)), (50, (6, 0))], bite=[(18, (0, 60, -56)), (30, (0, 150, -36)), (38, (0, 136, -48)), (44, (0, 56, -62)), (72, (-6, 50, -62)), (90, (-8, 84, -56))], face=[(18, (10, 0, 0)), (30, (20, 0, 0)), (44, (22, 0, 0)), (72, (24, 8, 24))], jaw=[(28, 40), (40, 48), (44, 2), (72, 22)], armR=[(18, (-26, 20, -26)), (32, (-52, 98, -18)), (43, (-34, 12, -32)), (72, (-30, 12, -30))], armL=[(18, (24, 20, -26)), (32, (52, 98, -18)), (43, (34, 12, -32)), (72, (30, 12, -30))])
    return P, info(T, (6, 24), [(41, 46, "body")], (48, 86), air=(24, 43))
def ring(M, n=150):
    """the mouth of the worm opens behind his teeth, and it draws a ring of fire round itself with its head. It does not reach what stands at his chest: only his hands do"""
    A = np.radians((-150, -110, -60, 0, 60, 110, 150)); P, T = act3(M, n, None, (), bite=[(18, (-30, 84, -40)), (34, (-44, 120, 40))] + [(44 + 11 * i, (math.sin(a) * 58, 98 - 12 * math.cos(a), 6 - math.cos(a) * 58)) for i, a in enumerate(A)] + [(124, (40, 116, 30)), (134, (18, 112, -34))], npole=[(34, (0, 1, 0)), (112, (0, 1, 0))], face=[(30, (0, 140, 0))] + [(44 + 11 * i, (44, -math.degrees(a), 0)) for i, a in enumerate(A)] + [(122, (10, -110, 0)), (134, (4, -30, 14))], jaw=[(30, 12), (40, 54), (112, 56), (120, 8)], chest=[(34, (4, 70, 8)), (76, (0, 78, 6)), (112, (-4, 72, 6))], roll=[(34, -8), (76, 0), (112, 10)], sway=[(44, -14), (112, 18)], armR=[(44, (-26, 60, -30)), (70, (-14, 44, -42)), (96, (-26, 60, -30))], armL=[(44, (20, 44, -36)), (70, (26, 62, -30)), (96, (14, 44, -40))])
    return P, info(T, (10, 42), [(44, 110, "fire")], (114, 144))
def offer(M, n=140):
    """an arm closes round you, lifts you, and holds you out: first to him, who tears at you, then to the worm. What it drinks here it keeps"""
    L_ = [(0, REST["l1"]), (12, (58, 34, -34)), (20, (62, 18, -40)), (28, (4, 6, -74)), (36, (-2, 8, -66)), (52, (2, 58, -62)), (94, (2, 60, -60)), (102, (26, 70, -50)), (108, (56, 30, -70)), (120, (60, 14, -40)), (n - 1, REST["l1"])]
    P, T = act3(M, n, None, (), l1=L_, chest=[(24, (0, 66, 0)), (50, (0, 76, 8)), (96, (0, 76, 8))], yaw=[(20, 14), (28, -8), (50, 0)], armR=[(48, (-24, 54, -34)), (58, (-6, 52, -44)), (64, (-22, 60, -36)), (70, (-6, 52, -44)), (78, (-26, 54, -34))], armL=[(50, (24, 60, -30)), (61, (8, 52, -44)), (67, (22, 62, -34)), (73, (8, 52, -44)), (82, (22, 52, -32))], curlR=[(56, 0), (64, 34), (70, 0), (78, 30)], curlL=[(60, 0), (67, 34), (73, 0), (82, 30)], bite=[(28, (-8, 104, -44)), (52, (-6, 118, -38)), (78, (-4, 120, -34)), (84, (0, 94, -44)), (94, (0, 95, -43)), (100, (0, 124, -34)), (110, (-12, 104, -48))], face=[(28, (28, 0, 0)), (52, (36, 0, 14)), (78, (30, 0, -10)), (84, (44, 0, 0)), (94, (44, 0, 10)), (102, (-24, 0, 0))], jaw=[(70, 14), (80, 50), (85, 6), (89, 18), (93, 4), (102, 44), (112, 10)])
    return P, info(T, (6, 24), [(24, 30, "grab")], (112, 136), claws=[58, 61, 70, 73], feasts=[85, 93], throws=107)
def kick(M, n=76):
    """for who thinks a thing that hangs in front must be blind behind: both hind arms go up and come down crossed"""
    b = lambda e, k: [(0, REST[f"l{k}"]), (14, (e * 30, 74, 74)), (22, (e * 24, 80, 78)), (28, (-e * 12, 4, 90)), (42, (-e * 12, 4, 90)), (58, (e * 30, 26, 72)), (n - 1, REST[f"l{k}"])]
    P, T = act3(M, n, None, (), l4=b(-1, 4), l5=b(1, 5), chest=[(22, (0, 70, -8)), (28, (0, 78, 6)), (42, (0, 76, 6))], pitch=[(22, 30), (28, 4), (42, 6)], hang=[(28, (-16, 0))], bite=[(20, (26, 116, -28)), (30, (34, 112, -6)), (44, (30, 112, -14))], face=[(20, (10, -70, 0)), (30, (16, -120, 0)), (44, (14, -110, 0))])
    return P, info(T, (6, 23), [(25, 30, "l45"), (25, 30, "l55")], (32, 60))
def shed3(M, n=130):
    """the hump swells, and the nests open. They do not crawl out: they are pressed out. And it leaves the nests open for them, because they will come home"""
    s = [(i, 1.0) for i in range(0)]; P, T = act3(M, n, None, (), chest=[(16, (0, 80, 2)), (30, (0, 60, -4)), (36, (0, 58, -4)), (41, (0, 80, 2)), (47, (0, 66, 0)), (53, (0, 80, 2)), (59, (0, 66, 0)), (66, (0, 80, 2)), (90, (0, 66, 0))], pitch=[(16, 8), (34, 42), (41, 30), (66, 34), (90, 28)], mass=[(16, (-6, 0, 0)), (34, (12, 0, 0)), (41, (-8, 6, 0)), (47, (6, 0, 0)), (53, (-8, -8, 0)), (59, (6, 0, 0)), (66, (-8, 0, 0)), (90, (0, 0, 0))], bite=[(16, (0, 118, -34)), (34, (0, 58, -64)), (66, (0, 60, -64)), (92, (-6, 74, -60))], face=[(16, (-20, 0, 0)), (34, (30, 0, 0)), (66, (28, 0, 16))], jaw=[(16, 40), (34, 4), (70, 30)], armR=[(34, (-20, 18, -34)), (70, (-20, 18, -34))], armL=[(34, (20, 18, -34)), (70, (20, 18, -34))], hang=[(41, (14, 6)), (53, (14, -6)), (66, (14, 0))])
    return P, info(T, (8, 36), [], (68, 114), sheds=[(41, "nest0"), (47, "nest1"), (53, "nest2"), (66, "nest3")])
def fed(M, n=74):
    """one has come home, and it was full. For a moment it forgets you"""
    P, T = act3(M, n, None, (), chest=[(12, (0, 62, 4)), (24, (0, 82, 0)), (50, (0, 80, 0))], mass=[(12, (8, 0, 0)), (24, (-10, 0, 0)), (32, (-2, 0, 0)), (40, (-9, 0, 0))], pitch=[(12, 24), (24, 2), (50, 4)], bite=[(14, (-10, 92, -56)), (30, (0, 146, -12)), (50, (0, 144, -14))], face=[(14, (20, 0, 0)), (30, (-40, 0, 0)), (50, (-38, 0, 12))], jaw=[(30, 50), (50, 40)], armR=[(28, (-44, 70, -14))], armL=[(28, (42, 66, -12))], curlR=[(28, -28)], curlL=[(28, -28)])
    return P, info(T, (0, 0), [], (14, 62), heals=26)
def roar3(M, n=112):
    """it stands up on its hind arms and shows you what it is wearing"""
    f = lambda e, k: [(0, REST[f"l{k}"]), (20, (e * 60, 50, -40)), (32, (e * 82, 104, -26)), (76, (e * 84, 106, -24)), (94, (e * 60, 20, -40)), (n - 1, REST[f"l{k}"])]
    P, T = act3(M, n, None, (), l0=f(-1, 0), l1=f(1, 1), chest=[(16, (0, 62, 4)), (34, (0, 92, 20)), (76, (0, 91, 20)), (94, (0, 66, 0))], pitch=[(16, 26), (34, -22), (76, -20), (94, 24)], hang=[(34, (-10, 0)), (54, (-10, 10)), (66, (-10, -10))], bite=[(16, (0, 70, -60)), (34, (0, 138, -20)), (42, (0, 134, -32)), (76, (0, 133, -32)), (94, (-8, 80, -56))], face=[(16, (24, 0, 0)), (34, (-36, 0, 0)), (42, (0, 0, 0)), (50, (0, 16, 12)), (59, (0, -16, -12)), (68, (0, 14, 10)), (76, (0, 0, 0))], jaw=[(34, 10), (41, 56), (74, 54), (84, 6)], armR=[(34, (-46, 104, 2)), (56, (-48, 98, -6)), (76, (-46, 104, 2))], armL=[(34, (46, 100, 2)), (56, (48, 106, -6)), (76, (46, 100, 2))], curlR=[(34, -28), (76, -28)], curlL=[(34, -28), (76, -28)])
    return P, info(T, (0, 38), [(41, 74, "voice")], (0, 0))
def stagger3(M, n=64):
    """the arms on one side give way, and for a moment nobody holds anybody"""
    P, T = act3(M, n, [(0, 0), (9, -12), (n - 1, -12)], [(0, 1, 10, W0(0, -6, 14), 5), (4, 3, 12, W0(4, -8, 16), 5)] + [(k, 34 + 3 * j, 46 + 3 * j, W0(k, 0, 12), 7) for j, k in enumerate((1, 3, 5, 0, 2, 4))], chest=[(6, (-6, 62, 8)), (13, (-14, 50, 6)), (28, (-12, 50, 4)), (44, (0, 68, 2))], roll=[(8, 24), (16, 28), (28, 24)], pitch=[(6, 0), (16, 26)], hang=[(8, (20, 16)), (18, (0, -10))], bite=[(5, (14, 132, -6)), (12, (26, 100, -38)), (18, (12, 34, -54)), (30, (4, 33, -56)), (46, (-10, 78, -54))], face=[(5, (-38, -20, -20)), (12, (4, -30, -40)), (18, (28, -8, 28)), (30, (26, 6, 22))], jaw=[(5, 44), (18, 6), (30, 26)], armR=[(8, (-42, 60, -6)), (20, (-32, 16, -22))], armL=[(8, (38, 74, -2)), (20, (24, 26, -28))])
    return P, info(T, (0, 0), [], (5, 48))
def pant3(M, n=96):
    """spent: the hump has sunk between its arms, the head lies on the ground, and he is folded under it on his knees. The burning belly in his ribs stands open"""
    w = lambda a, p=0: a * np.sin(2 * np.pi * (np.arange(n) / n + p)); F = {f"l{k}": tuple(np.array(REST[f"l{k}"]) * (1.16, 1, 1.16)) for k in range(6)}
    return finish3(M, [thrall(M, **F, chest=V(2, 47 + 2.0 * w(1)[i], 4), pitch=14 - 2 * w(1)[i], roll=9, bow=(2, 4, 3), cage=52 + 6 * w(1)[i], armR=V(-30, 6, -22), armL=V(28, 7 + w(1, .2)[i], -26), curlR=-20, curlL=-16, handR=(-50, 0, 0), handL=(-46, 0, 0), bite=(20, 27 + 1.2 * w(1, .1)[i], -58), npole=(.5, 1, .1), face=(8, 16, -40 + 3 * w(1, .2)[i]), jaw=20 + 9 * w(1)[i]) for i in range(n)], True), dict(loop=True, travel=np.zeros(n), open=(0, n))
def birth3(M, n=150):
    """the change. The second body lies where it fell; then what is behind it stands up, and takes him along"""
    low = lambda k: tuple(np.array(REST[f"l{k}"]) * (.80, 1, .80)); P, T = act3(M, n, None, (), **{f"l{k}": [(0, low(k)), (20 + 7 * j, low(k)), (30 + 7 * j, tuple(np.array(REST[f"l{k}"]) * (.95, 0, .95) + (0, 46, 0))), (37 + 7 * j, REST[f"l{k}"]), (n - 1, REST[f"l{k}"])] for j, k in enumerate((2, 1, 4, 0, 3, 5))}, chest=[(0, (0, 40, 2)), (26, (0, 40, 2)), (76, (0, 52, 2)), (96, (0, 100, 8)), (112, (0, 98, 8)), (130, (0, 72, 2))], pitch=[(0, 46), (30, 46), (76, 36), (96, -8), (112, -4)], roll=[(0, 10), (60, -8), (96, 0)], hang=[(96, (10, 0)), (106, (-10, 8)), (116, (8, -6))], bite=[(0, (6, 30, -52)), (40, (6, 30, -54)), (60, (-14, 60, -56)), (98, (0, 146, -18)), (114, (0, 138, -32)), (134, (-8, 100, -54))], face=[(0, (10, 14, -40)), (40, (10, 14, -40)), (60, (20, 10, 0)), (98, (-34, 0, 0)), (114, (0, 0, 0))], jaw=[(0, 6), (90, 6), (102, 56), (118, 50), (132, 10)], armR=[(0, (-26, 6, -30)), (74, (-24, 8, -34)), (98, (-34, 62, -14)), (112, (-24, 74, -36)), (128, (-28, 60, -32))], armL=[(0, (24, 6, -32)), (74, (24, 8, -34)), (98, (32, 60, -10)), (108, (28, 60, -28)), (124, (18, 68, -38))])
    return P, info(T, (0, 0), [], (0, 0), voice=(98, 120))
MOVES3 = dict(birth=birth3, idle=idle3, walk=walk3, snap=snap, later=later, puppet=puppet, pillars=pillars, sweep=sweep, roots=roots, fall=fall3, ring=ring, offer=offer, kick=kick, shed=shed3, fed=fed, roar=roar3, stagger=stagger3, pant=pant3)
if __name__ == "__main__":
    from PIL import Image; from moves import sand_, shifted; import multiprocessing as mp
    out = Path("/tmp/nyar3"); out.mkdir(exist_ok=True); M = Thrall(); G_ = sand_(); print("faces", len(M.B.quads))
    def job(name):
        P, x = MOVES3[name](M); T = x["travel"]; n = len(P); bad = {}; low = 99
        for i, p in enumerate(P): [bad.__setitem__(k, max(bad.get(k, (0, 0)), (round(float(v), 1), i))) for k, v in p.miss.items() if v > 1.5 and k[:3] != "maw"]; low = min(low, *(p.at(b, q.o + a * q.eu + c * q.ev)[1] for b in ("skull", "jaw") for q in M.B.quads if q.bone == b and hash(q.o[0]) % 4 == 0 for a, c in ((0, 0), (1, 1)))) if i % 3 == 0 else low
        idx = np.linspace(0, n - 1, 12 if not x["loop"] else 6).round().astype(int); ims = [scene(M.B.quads, shifted(P[i], -T[i] * (not x["loop"])), 145, 7, 1.9, 330, 330, (0, 62, -14), G_, 1, (74, 62, 62)) for i in idx]; Image.fromarray(np.concatenate([np.concatenate(ims[k:k + 6], 1) for k in range(0, len(ims), 6)], 0)).save(out / f"{name}.png"); return f"{name} {n} short {bad} skull low {low:.1f}"
    with mp.get_context("fork").Pool(2) as pool: [print(r, flush=True) for r in pool.imap(job, sys.argv[1:] or MOVES3)]
