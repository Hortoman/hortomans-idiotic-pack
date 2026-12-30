"""His skull, after his body is gone. The thing that ate him needs a hand that can hold still, so it has grown the head a body: ropes of itself, braided in a hurry into something with two arms and two legs. It hangs from a cord that comes out of the back of the skull. The cord moves first, then the head, then whatever else is attached.
    M = Orphan(); OMOVES[name](M) -> (poses, info)     python3 orphan.py [move ... | slim | game]: see chaos.bench"""
from chaos import *
from skull import Wedge
ORE = dict(hip=V(0, 24, 3), turn=(0, 0, 0), bend=(16, 18), twist=0.0, neck=-26.0, look=(0, 0, 0), jaw=10.0, haR=V(-15, 13, -8), haL=V(16, 15, -4), foR=V(-7.5, 3, -4), foL=V(8, 3, 5), cord=(0, 0), curl=0.0)
class Orphan:
    def __init__(s, paint=True): s.S = Skeleton(); s.B = Skin((-34, -3, -34), (34, 110, 44), 1.0); s.frame(); s.flesh(); s.B.prune(); Chaos.drop(s); s.B.last = dust([(V(0, 40, 0), 9, .8)]); (s.B.paint() and s.B.few(120)) if paint else None
    phase = "orphan"
    def frame(s):
        a = s.S.add; a("hips", None, V(0, 24, 3), V(0, 31, 4)); a("chest", "hips", V(0, 31, 4), V(0, 41, 3)); a("neck", "chest", V(0, 41, 3), V(0, 47, 1)); s.skull = Wedge(V(0, 47.5, 1), rx(0), .92); a("skull", "neck", V(0, 47, 1), s.skull(0, 12, 0)); a("jaw", "skull", s.skull(0, 5.2, .6), s.skull(0, -4, -9)); s.cord = curve([s.skull(0, 24, 17), V(0, 75, 27), V(2, 85, 31), V(-1, 96, 30), V(0, 108, 27)], 6); s.cb = [a(f"u{i}", f"u{i-1}" if i else "skull", s.cord[i], s.cord[i + 1], (0, 0, -1)) for i in range(5)]
        for e, m in ((-1, "R"), (1, "L")):
            sh, el, w = V(e * 7.5, 39, 3), V(e * 14, 28, 10), V(e * 15, 13, -5); a("upper" + m, "chest", sh, el); a("fore" + m, "upper" + m, el, w); d = unit(w - el)
            for i in range(3): g = unit(d + V(e * (i - 1) * .34, -.25, -.12 * i)); a(f"c{i}{m}", "fore" + m, w, w + g * (11, 13, 10)[i], (0, 1, 0))
            h, k, f = V(e * 4.5, 24, 3), V(e * 7.5, 14, -3), V(e * 7.5, 3, 4); a("thigh" + m, "hips", h, k); a("shin" + m, "thigh" + m, k, f); a("foot" + m, "shin" + m, f, f + V(e * 1, -1.6, -7), (0, 1, 0))
    def flesh(s):
        B, S = s.B, s.S; go = B.loft; T = Parts(B); s.skull.build(B); hot = lambda P: np.clip(1 - np.linalg.norm(P - V(0, 36, 0), axis=-1) / 9, 0, 1); fl = lambda t=.38, per=1.7: hosepaint(t, per, BEAST_, hot, 3.6, True)
        def braid(b, p, q, r, w, n=3, turns=.55, f=(0, 0, -1), w1=None, r1=None, paint=None):         # n ropes wound round the line p to q
            d = unit(q - p); x = unit(np.cross(d, V(*f))); y = np.cross(x, d); w1, r1 = w1 or w, r if r1 is None else r1
            for i in range(n): go(b, [p + (q - p) * t + (x * math.cos(a) + y * math.sin(a)) * (r + (r1 - r) * t) for t in (-.06, .3, .66, 1.04) for a in (2 * math.pi * (i / n + turns * t),)], [w, w * .92, w1 * 1.05, w1], paint or (T.red if i == 1 else fl()), None, 6, f, smooth=4)
        braid("hips", V(0, 22.6, 3.4), V(0, 32, 4), 1.4, 3.0, 4, .4, w1=4.8, r1=3.2, paint=fl(.36)); braid("chest", V(0, 30, 4), V(0, 42, 3), 3.6, 4.8, 5, .4, r1=2.4, w1=3.8); braid("neck", V(0, 40, 3), V(0, 49, 1.5), 1.8, 3.4, 3, .5); go("chest", [V(0, 33, 1.5), V(0, 37, 1), V(0, 40, 1.5)], [3, 5, 3], pitch(.3), None, 6)
        for k, y in enumerate((33, 36, 39)):                                                         # it has seen ribs, and has tried
            for e in (-1, 1): go("chest", [V(e * 2, y, 7), V(e * 6.6, y + .6, 4), V(e * 6.2, y - .8, -2), V(e * (1.4 + (k + (e > 0)) % 2 * 1.8), y - 2, -4)], [2.0, 2.0, 1.5, .4], T.bn if (k + (e > 0)) % 3 else fl(.44), None, 4, (0, 1, 0), smooth=6, solid=False)
        for e, m in ((-1, "R"), (1, "L")):
            sh, el, w = (S[b + m]["head"] for b in ("upper", "fore", "c1")); go("chest", [V(0, 40, 4), V(e * 4, 41, 4), sh], [4, 4.4, 4.2], fl(), None, 6, (0, 1, 0), smooth=4); T.roller("upper" + m, sh, V(0, .3, 1), 4.6, 4.4); braid("upper" + m, sh, el, 1.3, 2.7, 3, .6); T.roller("upper" + m, el, V(1, 0, 0), 4.6, 3.8); braid("fore" + m, el, w, 1.4, 2.5, 3, .7, w1=1.8, r1=1.0); T.cord("fore" + m, (el + V(0, 1, 3), el + V(0, 4, 5)), (1.7, .2), T.bn)
            for i in range(3): b = f"c{i}{m}"; p, q = S[b]["head"], S[b]["tail"]; u = q - p; go(b, [p - u * .06, p + u * .35 + V(0, .7, 0), p + u * .7, q], [2.3, 1.7, 1.3, .1], T.gb if i == 1 else fl(.40, 1.1), None, 5, (0, 1, 0), solid=False)
            h, k, f = (S[b + m]["head"] for b in ("thigh", "shin", "foot")); T.roller("hips", h, V(1, 0, 0), 4.6, 4.6); braid("thigh" + m, h, k, 1.6, 3.0, 3, .5); T.roller("shin" + m, k, V(1, 0, 0), 4.8, 4.0); T.cord("shin" + m, (k + V(0, 1.5, -2), k + V(0, -.4, -2.8), k + V(0, -3, -1.6)), (1.4, 2.4, 1), T.bn); braid("shin" + m, k, f, 1.4, 2.6, 3, .6, w1=2.0, r1=1.0)
            for i, g in enumerate((-46, -8, 32, 150)): d = ry(-g) @ V(0, 0, -1); go("foot" + m, [f + V(0, .6, 0), f + d * 3.4 + V(0, -.4, 0), f + d * (7.6, 9, 7, 5.4)[i] + V(0, -2.5, 0)], [2.7, 1.9, .2], fl(.40, 1.1), None, 5, (0, 1, 0), smooth=4, solid=False)         # feet: roots
        C = s.cord; W = (4.8, 4.4, 4.0, 3.5, 2.8, 1.6)
        for i, b in enumerate(s.cb): p, q = C[i], C[i + 1]; u = q - p; go(b, [p - u * .10, q + u * .08], [W[i], W[i + 1]], fl(.42, 1.6), None, 7, (0, 0, -1), (.5, 0), s0=i * 11.); braid(b, p, q, W[i] * .42, 1.5, 2, .5, w1=1.3, r1=W[i + 1] * .42, paint=T.red)
        for i in range(5): a = 2 * math.pi * i / 5; o = V(math.cos(a), math.sin(a) * .7, math.sin(a) * -.7); go("skull", [s.skull(0, 23.5, 16.5) + o * 1.2, s.skull(0, 21.5, 14) + o * 4.6, s.skull(0, 17.5, 8.5) + o * 6.2, s.skull(0, 14.5, 3) + o * 6.4], [2.0, 1.9, 1.3, .2], T.red if i % 2 else fl(.42, 1.1), None, 4, o, smooth=5, solid=False)         # and holds the skull with its fingers
def puppet(M, t=0.0, **k):
    q = {**ORE, **k}; S = M.S; P = Pose(S); a, b, c = q["turn"]; sn = lambda f, p: math.sin(2 * math.pi * (t * f + p)); P.root("hips", ry(b) @ rz(c) @ rx(-a), np.asarray(q["hip"], float)); P.turn("chest", ry(q["twist"]) @ rx(-q["bend"][0])); P.turn("neck", ry(q["twist"] * .4) @ rx(-q["bend"][1])); l = q["look"]; P.turn("skull", ry(l[0]) @ rz(l[1]) @ rx(-q["neck"] - l[2])); P.turn("jaw", rx(q["jaw"]))
    # the cord hangs from above: whatever the head does, it leads upwards and back
    H = P.R["skull"]
    for i, b_ in enumerate(M.cb): g = math.radians(q["cord"][0] + 5 * sn(1, .12 * i)); h = math.radians(q["cord"][1] + 6 * sn(1, .3 + .12 * i)); d = unit(V(math.sin(h) * (1 + .3 * i), math.cos(h) * math.cos(g), math.sin(g) + .55 - .22 * i)); w = i / 4; d = unit(d * (.45 + .55 * w) + (H @ unit(S[b_]["tail"] - S[b_]["head"])) * (.55 - .55 * w)); P.aim(b_, d, V(0, 0, -1))
    for e, m in ((-1, "R"), (1, "L")):
        P.limb(("upper" + m, "fore" + m), np.asarray(q["ha" + m], float), V(e * .8, .3, 1)); [P.turn(f"c{i}{m}", rx(-q["curl"] + 5 * sn(1, .2 * i + .3 * e))) for i in range(3)]
        F = np.asarray(q["fo" + m], float); P.limb(("thigh" + m, "shin" + m), F, V(e * .35, .1, -1)); P.world("foot" + m, ry(-e * 10) @ rx(-min(50, max(0, (F[1] - 3) * 5))))
    return P
def oact(M, n, travel=None, **k):
    K = {}
    for a, v in k.items(): s_ = ORE[a]; v = list(v); v = ([(0, s_)] if v[0][0] else []) + v; v += [(n - 1, s_)] if v[-1][0] < n - 1 else []; K[a] = tr(v, n)
    T = tr(travel, n) if travel else np.zeros(n); f = lambda x: x if np.ndim(x) else float(x); return [puppet(M, t=i / 60, **{a: f(v[i] if v.ndim > 1 else v[i]) for a, v in K.items()}) for i in range(n)], T
def oidle(M, n=120):
    """it hangs more than it stands: sinks, is pulled up short, and the head looks somewhere else each time"""
    y = tr([(0, 0), (40, -2.6), (46, 1.2), (52, 0), (92, -3), (97, 1.6), (104, 0), (n - 1, 0)], n); l = tr([(0, (0, 0, 0)), (40, (4, 6, 10)), (46, (-22, -14, -6)), (90, (-18, -10, 6)), (97, (20, 16, -4)), (n - 1, (0, 0, 0))], n); w = lambda i, p: math.sin(2 * math.pi * (i / n + p)); return [puppet(M, t=i / n, hip=V(1.2 * w(i, .2), 24 + y[i], 3), look=l[i], jaw=10 - y[i] * 4, haR=ORE["haR"] + V(1.5 * w(i, .1), y[i] * .8, 2 * w(i, .3)), haL=ORE["haL"] + V(1.5 * w(i, .6), y[i] * .8, 2 * w(i, .8)), cord=(-y[i] * 3, 0)) for i in range(n)], dict(loop=True, travel=np.zeros(n))
def owalk(M, n=36, stride=26.0):
    """somebody else's idea of walking: the head arrives first, the feet are thrown after it"""
    out = []; duty = .56
    for i in range(n):
        u = i / n; c, s_ = lambda p, f=1: math.cos(2 * math.pi * (f * u + p)), lambda p, f=1: math.sin(2 * math.pi * (f * u + p)); F = {}
        for m, ph, e in (("R", 0, -1), ("L", .46, 1)):
            x = (u - ph) % 1
            if x < duty: F[m] = V(e * 7, 3, -stride * duty * .5 + stride * x)
            else: w = (x - duty) / (1 - duty); k = w ** 1.6 * (3 - 2 * w) if w < 1 else 1; F[m] = V(e * (7 + 4 * math.sin(math.pi * w)), 3 + 9 * math.sin(math.pi * w ** 1.4), stride * duty * .5 - stride * duty * min(1, k))
        out.append(puppet(M, t=u, hip=V(1.6 * s_(.1), 23 + 2.0 * abs(s_(.05)) , 2), turn=(12, 8 * s_(.2), 5 * c(.05)), bend=(18 + 4 * s_(0, 2), 16), twist=-10 * s_(.2), neck=-34 + 5 * s_(.2, 2), look=(5 * s_(.4), 9 * c(.1), 0), foR=F["R"], foL=F["L"], haR=V(-17 - 2 * s_(.2), 16 + 3 * s_(.4), 2 + 9 * s_(.02)), haL=V(17 + 2 * c(.2), 17 + 3 * c(.4), 2 - 9 * s_(.02)), jaw=9 + 9 * max(0, s_(0, 2)), cord=(18 + 6 * s_(.3, 2), 8 * s_(.1))))
    return out, dict(loop=True, travel=np.arange(n) / n * stride, stride=stride)
def oslash(M, n=74):
    """the arm is thrown, not swung: once across, once back with the other"""
    P, T = oact(M, n, [(12, 0), (22, 14), (36, 14), (44, 26)], hip=[(12, (3, 21, 6)), (22, (-2, 22, 0)), (32, (-3, 21, 3)), (44, (2, 22, 0)), (56, (1, 20, 3))], twist=[(12, -42), (22, 34), (32, 46), (42, -36), (54, -28)], bend=[(12, (8, 8)), (22, (24, 20)), (42, (24, 20))], look=[(12, (34, 12, 0)), (22, (-24, -10, 0)), (32, (-34, -14, 0)), (42, (26, 10, 0))], haR=[(12, (-24, 46, 18)), (17, (-32, 38, -10)), (21, (-8, 26, -30)), (25, (18, 20, -20)), (36, (4, 16, -16))], haL=[(20, (22, 22, 10)), (32, (25, 48, 16)), (38, (32, 38, -10)), (42, (8, 26, -30)), (46, (-18, 20, -20)), (56, (0, 14, -18))], curl=[(12, -24), (22, 20), (32, -10), (42, 20)], jaw=[(12, 26), (22, 4), (32, 30), (42, 2)], foR=[(14, (-8, 3, 0)), (18, (-7, 9, -6)), (22, (-6, 3, -9)), (52, (-6, 3, -9)), (60, (-7, 6, -6))], foL=[(34, (8, 3, 6)), (39, (8, 9, -2)), (44, (7, 3, -7)), (56, (7, 3, -7)), (66, (8, 6, 0))], cord=[(12, (-10, -24)), (22, (20, 26)), (32, (-8, 24)), (42, (20, -26))])
    return P, dict(loop=False, travel=T, tell=(3, 16), hits=[(18, 24, "c1R"), (39, 45, "c1L")], open=(48, 66))
def oyank(M, n=78):
    """the cord goes tight, and the head flies at you with a body behind it"""
    far = 74; P, T = oact(M, n, [(22, 0), (25, 6), (36, far), (44, far + 6)], hip=[(12, (0, 17, 10)), (21, (0, 15, 12)), (28, (0, 33, 4)), (35, (0, 26, 6)), (42, (0, 13, 6)), (58, (0, 13, 5))], turn=[(12, (6, 0, 0)), (21, (2, 0, 0)), (28, (64, 0, 0)), (35, (58, 0, 0)), (43, (34, 0, 6)), (58, (32, 0, 6))], bend=[(21, (34, 24)), (28, (6, 0)), (36, (8, 4)), (44, (22, 20))], neck=[(21, -30), (28, -62), (36, -60), (44, -44), (58, -30)], look=[(18, (0, 0, 0)), (20, (8, 8, 0)), (22, (-8, -8, 0)), (24, (0, 0, 0))], jaw=[(18, 6), (28, 50), (34, 52), (37, 0), (46, 0), (60, 22)], haR=[(20, (-14, 8, -4)), (28, (-14, 24, 32)), (36, (-16, 16, 28)), (43, (-17, 4, -14)), (58, (-17, 4, -14))], haL=[(20, (14, 8, -4)), (28, (14, 26, 32)), (36, (16, 16, 28)), (43, (17, 4, -14)), (58, (17, 4, -14))], foR=[(23, (-8, 3, 0)), (29, (-6, 16, 24)), (36, (-7, 9, 25)), (43, (-9, 3, 16)), (58, (-9, 3, 16)), (68, (-8, 5, 4))], foL=[(23, (8, 3, 5)), (29, (6, 14, 27)), (36, (7, 9, 27)), (43, (9, 3, 19)), (58, (9, 3, 19)), (68, (8, 5, 9))], cord=[(20, (-34, 0)), (28, (60, 0)), (44, (10, 0))])
    return P, dict(loop=False, travel=T, tell=(4, 24), hits=[(28, 38, "skull")], open=(42, 66))
LYING = dict(hip=(0, 8.5, 6), turn=(62, 14, 24), bend=(26, 14), neck=-72., look=(22, 40, 0), jaw=26., haR=(-20, 4, -14), haL=(15, 4, -22), foR=(-10, 3, 20), foL=(8, 3, 22), cord=(10, 40))
def odrop(M, n=60):
    """when the big one is down, nobody holds the strings"""
    P, T = oact(M, n, **{a: [(6, ORE[a]), (18, b if a in ("hip", "foR", "foL") else ORE[a]), (26, b), (n - 1, b)] for a, b in LYING.items()}); return P, dict(loop=False, travel=T, open=(20, n))
def orise(M, n=64):
    """picked up by the head"""
    P, T = oact(M, n, **{a: [(0, b), (14, b), (30 if a in ("neck", "look", "cord", "jaw") else 44, ORE[a]), (n - 1, ORE[a])] for a, b in LYING.items()}); return P, dict(loop=False, travel=T)
OMOVES = dict(idle=oidle, walk=owalk, slash=oslash, yank=oyank, drop=odrop, rise=orise)
if __name__ == "__main__":
    def stills(M, p): h = p.at("skull", M.skull(0, 7, -2)); return dict(body=[(y, a, 7.4, 560, 860, (0, 50, 4)) for y, a in ((180, 4), (146, 8), (92, 5), (26, 10))], face=[(180, 2, 15, 560, 600, h), (146, 4, 15, 560, 600, h), (178, 4, 14, 560, 600, (0, 28, 0)), (138, 8, 14, 560, 600, (0, 28, 0))])
    bench(Orphan, OMOVES, "orphan", "orphan", stills, (0, 44, -14), 4.0, 7.0)
