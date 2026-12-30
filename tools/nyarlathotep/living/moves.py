"""What the first body does. 30 pictures a second. Every move begins and ends in the same stance (stance.py: STAND).
    MOVES[name](M) -> (poses, info)      info: loop, travel (units forward at each picture), hits [(from, to, what)], tell (from, to), open (from, to)
    python3 moves.py [name ...] -> /tmp/nyar/<name>.mp4 and a sheet of pictures"""
from stance import *
from scipy.interpolate import PchipInterpolator as Pc
def key(ks, n):
    """[(picture, value)] -> a value for each picture, never overshooting"""
    f = np.array([k[0] for k in ks], float); v = np.array([k[1] for k in ks], float); return Pc(f, v, axis=0)(np.clip(np.arange(n), f[0], f[-1])) if len(ks) > 1 else np.repeat(v, n, 0)
ease = lambda x: x * x * x * (10 - 15 * x + 6 * x * x)
def act(M, n, travel=None, steps=(), loop=False, **tr):
    """tracks of the arguments of king(); steps: (foot, from, to, (x, z) where it lands in the world, lift, yaw). A planted foot stays where it is however he moves over it"""
    K = {}
    for k, v in tr.items():
        s = STAND.get(k, 0.0); v = list(v); v = ([(0, s)] if v[0][0] > 0 else []) + v; v = v + ([(n - 1, s)] if v[-1][0] < n - 1 and not loop else []); K[k] = key(v, n)
    T = key(travel, n) if travel else np.zeros(n); out = []; L = {q: [(-1, -1, (FOOT[q][0], FOOT[q][2]), 0, 0)] for q in "RL"}; [L[q].append((a, b, xz, up, yaw)) for q, a, b, xz, up, yaw in steps]
    for i in range(n):
        feet = {}
        for q in "RL":
            p, yaw, h, roll = np.array(L[q][0][2], float), 0.0, 0.0, 0.0
            for a, b, xz, up, y in L[q][1:]:
                if i >= a: u = ease(min(1, (i - a) / (b - a))); p = p + (np.array(xz, float) - p) * u; yaw = yaw + (y - yaw) * u; h = up * math.sin(math.pi * u) ** .8 if u < 1 else 0; roll = -30 * math.sin(math.pi * u) if u < 1 else 0
            feet[q] = (V(p[0], 2.4 + h, p[1] + T[i]), yaw, roll)
        out.append(king(M, feet=feet, **{k: v[i] for k, v in K.items()}))
    return finish(M, out, loop), T
S_ = STAND; add = lambda k, *d: tuple(np.array(S_[k], float) + d)
def idle(M, n=150):
    """nothing in him breathes. The body sinks and is pulled up again; only the skull is awake, and it looks at you with small birdlike turns"""
    w = lambda a, p=0, k=1: a * np.sin(2 * np.pi * (k * np.arange(n) / n + p)); out = []; gaze = key([(0, (4, -8, 0)), (22, (4, -8, 0)), (27, (7, 14, 9)), (62, (7, 14, 9)), (66, (1, 10, -4)), (84, (1, 10, -4)), (92, (8, -24, 6)), (118, (8, -24, 6)), (126, (4, -8, 0)), (n - 1, (4, -8, 0))], n); jaw = key([(0, 4), (26, 4), (30, 15), (34, 5), (38, 13), (43, 4), (90, 4), (104, 24), (112, 6), (n - 1, 4)], n)
    for i in range(n): d = w(1)[i]; c = w(1, .12)[i]; out.append(king(M, hips=V(.5 * w(1, .25)[i], -2.9 + .7 * d, 1 + .3 * c), bow=(9 - 1.2 * d, 10 - 1.6 * c, 12 - 2.0 * w(1, .2)[i]), tilt=5 + 1.4 * w(1, .3)[i], armR=add("armR", .8 * c, .9 * d, 1.2 * w(1, .4)[i]), armL=add("armL", .6 * d, 1.3 * w(1, .15)[i], .4 * c), rod=V(.13 + .03 * d, 1, -.07 + .04 * c), face=gaze[i], jaw=jaw[i], curlR=5 * w(1, .5)[i] + 6 * max(0, w(1, .1, 3)[i])))
    return finish(M, out, True), dict(loop=True, travel=np.zeros(n))
def walk(M, n=48, stride=34.0):
    """a procession of one: long steps that wait, the mantle dragging, the sceptre set forward with every left foot like a staff, and the skull held level through all of it"""
    g = {"R": 0.0, "L": .5}; duty = .64; out = []
    for i in range(n):
        u = i / n; c, s = math.cos, math.sin; a = 2 * math.pi * u; feet = {}
        for q in "RL":
            x = (u - g[q]) % 1; X = FOOT[q][0] * .80
            if x < duty: z = -stride * duty * .56 + stride * x; feet[q] = (V(X, 2.4, z), 0, 0)
            else: w = (x - duty) / (1 - duty); e = ease(min(1, w * 1.08)); feet[q] = (V(X, 2.4 + 6.2 * math.sin(math.pi * e) ** .8, stride * duty * .44 - stride * duty * e), 0, -34 * math.sin(math.pi * min(1, w * 1.1)))
        side = s(a + .5); b2 = c(2 * a - .7); out.append(king(M, feet=feet, hips=V(-2.2 * side, -2.6 + 1.1 * -b2, 0), hipturn=(5, 7 * c(a), -3.0 * side), bow=(10 + 1.2 * b2, 11, 12 - 1.5 * c(2 * a - 1.4)), twist=-11 * c(a - .25), tilt=5 + 3.2 * side, armR=add("armR", 1.5 * side, 1.5 * b2, -1.0 - 10 * -c(a - .5)), curlR=-6 + 8 * s(a), armL=add("armL", 0, 1.6 * c(a + 3.0), -2 + 4.5 * c(a - .3)), rod=V(.13 + .04 * side, 1, -.07 - .10 * c(a - .6)), face=(5 + 1.2 * b2, -5, 2 * side), jaw=5 + 4 * max(0, s(2 * a))))
    return finish(M, out, True), dict(loop=True, travel=np.arange(n) / n * stride, stride=stride)
def mace(M, n=84):
    """he lifts his own head over his shoulder and brings it down on you, face first. The jaw is open on the way and shut when it lands"""
    P, T = act(M, n, [(0, 0), (22, -2), (30, -2), (37, 14), (n - 1, 14)], [("R", 26, 36, (-13, -23), 7, 0), ("L", 58, 74, (FOOT["L"][0], FOOT["L"][2] - 14), 6, 0), ("R", 70, 82, (FOOT["R"][0], FOOT["R"][2] - 14), 4, 0)],
        hips=[(14, (2, -4.5, 5)), (28, (3, -1.0, 6)), (36, (-1.5, -9.5, -3)), (44, (-1.5, -10.5, -3)), (58, (-1, -9, -2)), (76, (0, -3, 1))], bow=[(14, (4, 3, 2)), (28, (-4, -6, -4)), (36, (24, 24, 20)), (46, (27, 26, 21)), (58, (24, 22, 18))], twist=[(16, -22), (28, -34), (36, 26), (46, 30), (60, 16)], tilt=[(20, -4), (36, 2)],
        armL=[(12, (30, 62, -8)), (24, (24, 92, 10)), (29, (22, 95, 13)), (33, (13, 82, -26)), (36, (8, 34, -44)), (44, (8, 27, -41)), (58, (9, 27, -40)), (70, (24, 38, -24))], poleL=[(20, (1, .3, -.2)), (30, (1, .4, .1)), (36, (1, .2, .5))], rod=[(12, (.2, 1, .1)), (24, (.1, .75, .75)), (29, (.05, .45, 1)), (33, (-.05, .85, -.6)), (36, (-.05, -.22, -1)), (44, (0, -.30, -1)), (58, (.05, -.12, -1)), (70, (.1, .8, -.5))],
        limp=[(10, .2), (24, 1), (58, 1), (72, 0)], lag=[(20, 0), (30, 3.2), (36, 1.6), (40, 0)], jaw=[(16, 6), (28, 34), (35, 38), (37, 0), (50, 0), (62, 20), (72, 5)], armR=[(14, (-26, 40, -14)), (28, (-24, 48, -24)), (36, (-34, 40, 12)), (50, (-31, 32, 6))], curlR=[(26, -16), (36, -20), (60, 0)], neck=[(28, (-14, 0, 0)), (36, (14, 0, 0))])
    return P, dict(loop=False, travel=T, tell=(8, 30), hits=[(33, 37, "skull")], open=(44, 70))
def flail(M, n=96):
    """the spine goes soft. He lets the head hang, swings it once round behind him to make it heavy, and then the whole length of arm and backbone comes through at the height of your chest"""
    P, T = act(M, n, [(0, 0), (30, 0), (46, 10), (n - 1, 10)], [("R", 30, 42, (-15, -20), 5, 14), ("L", 44, 56, (14, 0), 5, 0), ("L", 74, 84, (FOOT["L"][0], FOOT["L"][2] - 10), 4, 0), ("R", 84, 94, (FOOT["R"][0], FOOT["R"][2] - 10), 4, 0)],
        hips=[(14, (3, -4, 2)), (32, (4, -5, 3)), (44, (-3, -6.5, -3)), (56, (-4, -6.5, -2)), (76, (-1, -4, 0))], hipturn=[(14, (4, -16, 0)), (32, (4, -26, 0)), (44, (6, 24, 0)), (56, (6, 34, 0)), (78, (4, 8, 0))], bow=[(16, (7, 7, 8)), (32, (6, 5, 6)), (44, (14, 14, 12)), (56, (13, 14, 14))], twist=[(14, -30), (32, -52), (40, -10), (46, 40), (56, 62), (78, 8)],
        armL=[(12, (36, 48, -8)), (24, (42, 58, 8)), (32, (41, 60, 16)), (38, (42, 56, -14)), (43, (20, 54, -42)), (48, (-10, 54, -40)), (56, (-24, 56, -24)), (72, (6, 48, -30))], poleL=[(24, (.6, .2, .8)), (40, (.8, .5, .3)), (50, (.7, .6, -.2)), (60, (.6, .7, -.4))], rod=[(10, (.6, -.4, .1)), (18, (.7, -.6, .5)), (26, (.6, .5, .8)), (32, (.35, .25, 1)), (38, (1, .1, .1)), (42, (.8, .02, -1)), (46, (-.25, 0, -1)), (51, (-1, .05, -.35)), (58, (-1, .15, .45)), (70, (-.5, .2, -.7)), (82, (.1, .9, -.4))],
        limp=[(8, 1), (72, 1), (86, 0)], axis=[(6, (1, 0, 0)), (16, (.3, -1, 0)), (66, (.1, -1, 0)), (80, (1, 0, 0))], lag=[(8, 5), (30, 5), (44, 3.4), (58, 5), (72, 3), (84, 0)], jaw=[(20, 10), (34, 30), (50, 36), (60, 12), (80, 6)], armR=[(16, (-20, 46, -18)), (32, (-14, 52, -24)), (46, (-34, 48, 8)), (60, (-30, 44, 14))], curlR=[(30, 10), (46, -20)], neck=[(32, (0, -20, 0)), (52, (0, 26, 0))])
    return P, dict(loop=False, travel=T, tell=(10, 36), hits=[(39, 52, "skull")], open=(58, 84))
def rake(M, n=60):
    """the quick one: the empty hand, up from the hip, across, all five gold nails"""
    P, T = act(M, n, [(0, 0), (12, -1), (20, 9), (n - 1, 9)], [("R", 11, 19, (-10, -22), 5, 0), ("L", 34, 44, (FOOT["L"][0], FOOT["L"][2] - 9), 4, 0), ("R", 46, 56, (FOOT["R"][0], FOOT["R"][2] - 9), 3, 0)],
        hips=[(11, (-2, -5, 4)), (20, (1.5, -5.5, -4)), (30, (2, -5, -4))], twist=[(11, 34), (15, 20), (21, -34), (30, -42)], bow=[(11, (10, 8, 8)), (21, (15, 15, 14)), (30, (14, 14, 14))], armR=[(8, (-36, 34, 8)), (12, (-39, 38, 13)), (16, (-34, 50, -22)), (19, (-10, 62, -42)), (23, (14, 72, -32)), (30, (20, 74, -20)), (44, (-14, 40, -18))], poleR=[(12, (-1, .4, .5)), (22, (-.8, -.6, -.3)), (32, (-.6, -.8, -.4))], curlR=[(9, 26), (15, -26), (21, -14), (30, 14), (44, 0)], handR=[(12, (30, 0, 0)), (19, (-30, 0, 20)), (30, (-20, 0, 30))], armL=[(11, (26, 44, -22)), (21, (34, 42, 2)), (34, (33, 42, 0))], face=[(10, (6, -14, 6)), (22, (6, 10, -8)), (40, (4, -4, 0))], jaw=[(12, 20), (22, 4)])
    return P, dict(loop=False, travel=T, tell=(3, 14), hits=[(15, 23, "handR")], open=(28, 48))
def crown(M, n=138):
    """the signature. He straightens for the first time, lifts his head into the empty sun, and for as long as it stays there he is whole: that is when it looks at you, and the look burns"""
    rod, look, top = V(-.93, .02, .22), (10, 0, 0), V(15, 84, -8); hold = dict(hips=V(0, .4, 1), hipturn=(0, 0, 0), bow=(-6, -4, -3), tilt=0, poleL=V(1, -.15, .1), rod=rod, face=look, neck=(-60, 0, 0))
    for _ in range(6): p = king(M, armL=top, **hold); goal = p.at("sun", V(0, 89.5, 4.6)) + V(0, 11.5, -17); top = top + goal - p.at("skull", M.skull(0, 9, 2))                       # where the hand must be for the head to stand in the sun
    P, T = act(M, n, [(0, 0), (n - 1, 0)], [("L", 6, 18, (14, 4), 3, 0)], cage=[(40, 4), (60, 46), (94, 42), (108, 4)], maw=[(44, 0), (66, 1), (90, 1), (104, 0)],
        hips=[(18, (0, -5, 2)), (40, (0, .2, 1)), (96, (0, .4, 1)), (108, (0, -7, 1)), (122, (0, -6, 1))], hipturn=[(40, (0, 0, 0)), (96, (0, 0, 0))], bow=[(16, (14, 14, 12)), (40, (-5, -4, -3)), (56, (-7, -5, -4)), (96, (-6, -4, -3)), (106, (18, 20, 16)), (122, (17, 17, 14))], tilt=[(40, 0), (96, 0)], twist=[(40, 0), (96, 0)],
        armL=[(16, (22, 44, -28)), (30, (26, 66, -32)), (44, tuple(top + (9, -4, -16))), (56, tuple(top)), (96, tuple(top)), (104, tuple(top * .45 + V(27, 40, -24) * .55)), (110, (27, 36, -20)), (124, (28, 37, -19))], poleL=[(40, (1, -.15, .1)), (96, (1, -.15, .1))], rod=[(16, (0, 1, -.2)), (42, (-.35, .9, -.15)), (56, tuple(rod)), (96, tuple(rod)), (106, (.3, .8, -.5)), (112, (.3, .3, -1)), (124, (.25, .6, -.6))],
        face=[(20, (14, 0, 0)), (44, (-14, 0, 0)), (57, (-16, 0, 0)), (64, (13, -6, 0)), (74, (15, -20, 0)), (92, (15, 20, 0)), (98, (12, 0, 0)), (110, (26, 4, 10)), (124, (16, 0, 5))], jaw=[(44, 0), (56, 0), (62, 27), (92, 25), (100, 6), (112, 22), (124, 14)], armR=[(18, (-22, 30, -16)), (40, (-38, 62, -10)), (56, (-46, 78, -8)), (62, (-47, 80, -8)), (96, (-45, 76, -8)), (108, (-22, 22, -14)), (124, (-20, 22, -14))], poleR=[(40, (-.4, -1, .3)), (96, (-.4, -1, .3))], curlR=[(40, -16), (62, -30), (96, -26), (110, 14)], handR=[(40, (-40, 0, 0)), (96, (-50, 0, 0)), (110, (0, 0, 0))], neck=[(40, (-6, 0, 0)), (54, (-60, 0, 0)), (96, (-60, 0, 0)), (108, (10, 0, 0))])
    return P, dict(loop=False, travel=T, tell=(20, 60), hits=[(62, 92, "gaze")], open=(100, 130))
def pant(M, n=90):
    """spent: the weight of the gold has won. Down on his haunches, the empty hand on the ground, his own head hanging upside down from the fist, and still looking at you"""
    w = lambda a, p=0: a * np.sin(2 * np.pi * (np.arange(n) / n + p)); out = []; feet = {"R": (V(-12, 2.4, -9), 0, 0), "L": (V(12.4, 2.4, 9), 8, 0)}
    for i in range(n): d, c, e = w(1)[i], w(1, .1)[i], w(1, .2)[i]; out.append(king(M, feet=feet, hips=V(1.5, -16.5 + 1.2 * d, 7), hipturn=(14, 6, 0), bow=(17 - 2 * d, 19 - 2.6 * c, 17 - 3 * e), tilt=9, armR=V(-21, 13.5, -25), poleR=V(-1, .3, .6), curlR=-30, handR=(-34, 0, 0), armL=V(27, 45 + 1.4 * c, -25), poleL=V(1, .4, .6), cage=9 + 7 * d, maw=.25 + .2 * e, rod=V(.06 + .07 * w(1, .3)[i], -1, -.12 + .05 * e), limp=1.0, axis=V(-1, 0, 0), jaw=-14 + 7 * d, neck=(18, 0, 0)))
    return finish(M, out, True), dict(loop=True, travel=np.zeros(n))
MOVES = dict(idle=idle, walk=walk, rake=rake, mace=mace, flail=flail, crown=crown, pant=pant)
def pictures(M, P, T, idx, yaw, pitch, sc, W, H, at, sky=(74, 62, 62)): return [scene(M.B.quads, shifted(P[i], -T[i]), yaw, pitch, sc, W, H, at, sand, 2, sky) for i in idx]
def shifted(P, dz): return {b: (R, t + (0, 0, dz)) for b, (R, t) in P.bones().items()}
if __name__ == "__main__":
    from PIL import Image; out = Path("/tmp/nyar"); out.mkdir(exist_ok=True); M = King()
    for name in sys.argv[1:] or MOVES:
        P, x = MOVES[name](M); T = x["travel"]; n = len(P); bad = {}
        for i, p in enumerate(P): [bad.__setitem__(k, max(bad.get(k, (0, 0)), (round(v, 1), i))) for k, v in p.miss.items() if v > .8]
        wr = max((math.degrees(math.acos(np.clip(unit(p.tail("foreL") - p.H["foreL"]) @ (p.R["handL"] @ M.fing["L"][2]), -1, 1))), i) for i, p in enumerate(P)); print(name, n, "too short:", bad, "wrist L %.0f at %d" % wr, flush=True)
        idx = np.linspace(0, n - 1, 12).round().astype(int); ims = pictures(M, P, T * (0 if x["loop"] else 1), idx, 145, 7, 3.6, 380, 440, (0, 50, -8)); Image.fromarray(np.concatenate([np.concatenate(ims[:6], 1), np.concatenate(ims[6:], 1)], 0)).save(out / f"{name}.png")
