"""What the first body does. 30 pictures a second. Every move begins and ends in the same stance (stance.py: STAND).
    MOVES[name](M) -> (poses, info)      info: loop, travel (units forward at each picture), hits [(from, to, what)], tell (from, to), open (from, to)
    python3 moves.py [name ...] -> /tmp/nyar/<name>.mp4 and a sheet of pictures"""
from stance import *
from scipy.interpolate import PchipInterpolator as Pc
def key(ks, n):
    """[(picture, value)] -> a value for each picture, never overshooting"""
    f = np.array([k[0] for k in ks], float); v = np.array([k[1] for k in ks], float); return Pc(f, v, axis=0)(np.clip(np.arange(n), f[0], f[-1])) if len(ks) > 1 else np.repeat(v, n, 0)
ease = lambda x: x * x * x * (10 - 15 * x + 6 * x * x)
def act(M, n, travel=None, steps=(), loop=False, late=None, wake=False, **tr):
    """tracks of the arguments of king(); steps: (foot, from, to, (x, z) where it lands in the world, lift, yaw). A planted foot stays where it is however he moves over it"""
    st = stand(M); K = {}
    if late:                                                                                     # the same move, held longer at its top: everything after picture late[0] comes late[1] pictures later
        f_ = lambda k: k + late[1] * (k >= late[0]); n += late[1]; tr = {k: [(f_(a), b) for a, b in v] for k, v in tr.items()}; travel = [(f_(a), b) for a, b in travel] if travel else None; steps = [(q, f_(a), f_(b), *z) for q, a, b, *z in steps]
    for k, v in tr.items():
        s = st.get(k, 0.0); v = list(v)
        if wake and M.phase == 2 and k in ("a0", "a1", "a2", "a3", "a4"): v = [(0, s)] + [x for x in v[1:-1]] + [(n - 1, s)]          # there the arms are awake before and after
        v = ([(0, s)] if v[0][0] > 0 else []) + v; v = v + ([(n - 1, s)] if v[-1][0] < n - 1 and not loop else []); K[k] = key(v, n)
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
add = lambda M, k, *d: tuple(np.array(stand(M)[k], float) + d)
def idle(M, n=150):
    """nothing in him breathes. The body sinks and is pulled up again; only the skull is awake, and it looks at you with small birdlike turns"""
    w = lambda a, p=0, k=1: a * np.sin(2 * np.pi * (k * np.arange(n) / n + p)); out = []; gaze = key([(0, (4, -8, 0)), (22, (4, -8, 0)), (27, (7, 14, 9)), (62, (7, 14, 9)), (66, (1, 10, -4)), (84, (1, 10, -4)), (92, (8, -24, 6)), (118, (8, -24, 6)), (126, (4, -8, 0)), (n - 1, (4, -8, 0))], n); jaw = key([(0, 4), (26, 4), (30, 15), (34, 5), (38, 13), (43, 4), (90, 4), (104, 24), (112, 6), (n - 1, 4)], n)
    for i in range(n): d = w(1)[i]; c = w(1, .12)[i]; out.append(king(M, hips=stand(M)["hips"] + V(.5 * w(1, .25)[i], .7 * d, .3 * c), bow=add(M, "bow", -1.2 * d, -1.6 * c, -2.0 * w(1, .2)[i]), tilt=stand(M)["tilt"] + 1.4 * w(1, .3)[i], armR=add(M, "armR", .8 * c, .9 * d, 1.2 * w(1, .4)[i]), armL=add(M, "armL", .6 * d, 1.3 * w(1, .15)[i], .4 * c), rod=V(.13 + .03 * d, 1, -.07 + .04 * c), face=gaze[i], jaw=jaw[i], curlR=stand(M)["curlR"] + 5 * w(1, .5)[i] + 6 * max(0, w(1, .1, 3)[i])))
    return finish(M, out, True), dict(loop=True, travel=np.zeros(n))
def legs(M, u, stride):
    """the second body goes on more than two: the outer arms of its back walk along, each opposite to the leg beside it"""
    if M.phase == 1: return {}
    out = {}
    for k, x0, g in (("a0", -45, .42), ("a4", 46, .92)):
        x = (u - g) % 1; z = -30 + stride * x if x < .66 else -30 + stride * .66 * (1 - ease((x - .66) / .34)); out[k] = (x0, 2.0 if x < .66 else 2 + 22 * math.sin(math.pi * (x - .66) / .34), z, 1)
    a = 2 * math.pi * u; out["bite"] = (-8 + 4 * math.sin(a), 68 + 2.5 * math.cos(2 * a + .4), -50 - 3.5 * math.cos(2 * a - .5), 1)        # the head goes ahead and does not care how the legs manage
    return out
def walk(M, n=48, stride=34.0):
    """a procession of one: long steps that wait, the mantle dragging, the sceptre set forward with every left foot like a staff, and the skull held level through all of it"""
    g = {"R": 0.0, "L": .5}; duty = .64; out = []
    for i in range(n):
        u = i / n; c, s = math.cos, math.sin; a = 2 * math.pi * u; feet = {}
        for q in "RL":
            x = (u - g[q]) % 1; X = FOOT[q][0] * .80
            if x < duty: z = -stride * duty * .56 + stride * x; feet[q] = (V(X, 2.4, z), 0, 0)
            else: w = (x - duty) / (1 - duty); e = ease(min(1, w * 1.08)); feet[q] = (V(X, 2.4 + 6.2 * math.sin(math.pi * e) ** .8, stride * duty * .44 - stride * duty * e), 0, -34 * math.sin(math.pi * min(1, w * 1.1)))
        side = s(a + .5); b2 = c(2 * a - .7); out.append(king(M, feet=feet, hips=V(-2.2 * side, stand(M)["hips"][1] + 1.1 * -b2, 0), hipturn=(5, 7 * c(a), -3.0 * side), bow=add(M, "bow", 1.2 * b2, .5, -1.5 * c(2 * a - 1.4)), twist=-11 * c(a - .25), tilt=stand(M)["tilt"] + 3.2 * side, **legs(M, u, stride), armR=add(M, "armR", 1.5 * side, 1.5 * b2, -1.0 - 10 * -c(a - .5)), curlR=-6 + 8 * s(a), armL=add(M, "armL", 0, 1.6 * c(a + 3.0), -2 + 4.5 * c(a - .3)), rod=V(.13 + .04 * side, 1, -.07 - .10 * c(a - .6)), face=(5 + 1.2 * b2, -5, 2 * side), jaw=5 + 4 * max(0, s(2 * a))))
    return finish(M, out, True), dict(loop=True, travel=np.arange(n) / n * stride, stride=stride)
def mace(M, n=84, late=None):
    """he lifts his own head over his shoulder and brings it down on you, face first. The jaw is open on the way and shut when it lands"""
    P, T = act(M, n, [(0, 0), (22, -2), (30, -2), (37, 14), (n - 1, 14)], [("R", 26, 36, (-13, -23), 7, 0), ("L", 58, 74, (FOOT["L"][0], FOOT["L"][2] - 14), 6, 0), ("R", 70, 82, (FOOT["R"][0], FOOT["R"][2] - 14), 4, 0)],
        hips=[(14, (2, -4.5, 5)), (28, (3, -1.0, 6)), (36, (-1.5, -9.5, -3)), (44, (-1.5, -10.5, -3)), (58, (-1, -9, -2)), (76, (0, -3, 1))], bow=[(14, (4, 3, 2)), (28, (-4, -6, -4)), (36, (24, 24, 20)), (46, (27, 26, 21)), (58, (24, 22, 18))], twist=[(16, -22), (28, -34), (36, 26), (46, 30), (60, 16)], tilt=[(20, -4), (36, 2)],
        armL=[(12, (30, 62, -8)), (24, (24, 92, 10)), (29, (22, 95, 13)), (33, (13, 82, -26)), (36, (8, 34, -44)), (44, (8, 27, -41)), (58, (9, 27, -40)), (70, (24, 38, -24))], poleL=[(20, (1, .3, -.2)), (30, (1, .4, .1)), (36, (1, .2, .5))], rod=[(12, (.2, 1, .1)), (24, (.1, .75, .75)), (29, (.05, .45, 1)), (33, (-.05, .85, -.6)), (36, (-.05, -.22, -1)), (44, (0, -.30, -1)), (58, (.05, -.12, -1)), (70, (.1, .8, -.5))],
        limp=[(10, .2), (24, 1), (58, 1), (72, 0)], lag=[(20, 0), (30, 3.2), (36, 1.6), (40, 0)], jaw=[(16, 6), (28, 34), (35, 38), (37, 0), (50, 0), (62, 20), (72, 5)], armR=[(14, (-26, 40, -14)), (28, (-24, 48, -24)), (36, (-34, 40, 12)), (50, (-31, 32, 6))], curlR=[(26, -16), (36, -20), (60, 0)], neck=[(28, (-14, 0, 0)), (36, (14, 0, 0))], late=late)
    return P, dict(loop=False, travel=T, tell=(8, 30), hits=[(33 + (late or (0, 0))[1], 37 + (late or (0, 0))[1], "skull")], open=(44 + (late or (0, 0))[1], 70 + (late or (0, 0))[1]))
def flail(M, n=96):
    """the spine goes soft. He lets the head hang, swings it once round behind him to make it heavy, and then the whole length of arm and backbone comes through at the height of your chest"""
    P, T = act(M, n, [(0, 0), (30, 0), (46, 10), (n - 1, 10)], [("R", 30, 42, (-15, -20), 5, 14), ("L", 44, 56, (14, 0), 5, 0), ("L", 74, 84, (FOOT["L"][0], FOOT["L"][2] - 10), 4, 0), ("R", 84, 94, (FOOT["R"][0], FOOT["R"][2] - 10), 4, 0)],
        hips=[(14, (3, -4, 2)), (32, (4, -5, 3)), (44, (-3, -12, -4)), (56, (-4, -11, -2)), (76, (-1, -5, 0))], hipturn=[(14, (4, -16, 0)), (32, (4, -26, 0)), (44, (6, 24, 0)), (56, (6, 34, 0)), (78, (4, 8, 0))], bow=[(16, (7, 7, 8)), (32, (6, 5, 6)), (44, (14, 14, 12)), (56, (13, 14, 14))], twist=[(14, -30), (32, -52), (40, -10), (46, 40), (56, 62), (78, 8)],
        armL=[(12, (36, 48, -8)), (24, (42, 58, 8)), (32, (41, 60, 16)), (38, (42, 42, -14)), (43, (20, 31, -44)), (48, (-10, 30, -42)), (56, (-24, 36, -26)), (72, (6, 48, -30))], poleL=[(24, (.6, .2, .8)), (40, (.8, .5, .3)), (50, (.7, .6, -.2)), (60, (.6, .7, -.4))], rod=[(10, (.6, -.4, .1)), (18, (.7, -.6, .5)), (26, (.6, .5, .8)), (32, (.35, .25, 1)), (38, (1, .02, .1)), (42, (.8, -.10, -1)), (46, (-.25, -.14, -1)), (51, (-1, -.10, -.35)), (58, (-1, .15, .45)), (70, (-.5, .2, -.7)), (82, (.1, .9, -.4))],
        limp=[(8, 1), (72, 1), (86, 0)], axis=[(6, (1, 0, 0)), (16, (.3, -1, 0)), (66, (.1, -1, 0)), (80, (1, 0, 0))], lag=[(8, 5), (30, 5), (44, 3.4), (58, 5), (72, 3), (84, 0)], jaw=[(20, 10), (34, 30), (50, 36), (60, 12), (80, 6)], armR=[(16, (-20, 46, -18)), (32, (-14, 52, -24)), (46, (-34, 48, 8)), (60, (-30, 44, 14))], curlR=[(30, 10), (46, -20)], neck=[(32, (0, -20, 0)), (52, (0, 26, 0))])
    return P, dict(loop=False, travel=T, tell=(10, 36), hits=[(39, 52, "skull")], open=(58, 84))
def rake(M, n=60):
    """the quick one: the empty hand, up from the hip, across, all five gold nails"""
    P, T = act(M, n, [(0, 0), (12, -1), (20, 9), (n - 1, 9)], [("R", 11, 19, (-10, -22), 5, 0), ("L", 34, 44, (FOOT["L"][0], FOOT["L"][2] - 9), 4, 0), ("R", 46, 56, (FOOT["R"][0], FOOT["R"][2] - 9), 3, 0)],
        hips=[(11, (-2, -6, 4)), (20, (1.5, -11, -5)), (30, (2, -9, -4))], twist=[(11, 34), (15, 20), (21, -34), (30, -42)], bow=[(11, (10, 8, 8)), (21, (21, 20, 16)), (30, (18, 17, 15))], armR=[(8, (-36, 34, 8)), (12, (-39, 38, 13)), (16, (-34, 32, -24)), (19, (-12, 26, -46)), (23, (14, 32, -40)), (30, (22, 46, -24)), (44, (-14, 36, -18))], poleR=[(12, (-1, .4, .5)), (22, (-.8, -.6, -.3)), (32, (-.6, -.8, -.4))], curlR=[(9, 26), (15, -26), (21, -14), (30, 14), (44, 0)], handR=[(12, (30, 0, 0)), (19, (-30, 0, 20)), (30, (-20, 0, 30))], armL=[(11, (26, 44, -22)), (21, (34, 42, 2)), (34, (33, 42, 0))], face=[(10, (6, -14, 6)), (22, (6, 10, -8)), (40, (4, -4, 0))], jaw=[(12, 20), (22, 4)])
    return P, dict(loop=False, travel=T, tell=(3, 14), hits=[(15, 23, "handR")], open=(28, 48))
def crown(M, n=138):
    """the signature. He straightens for the first time, lifts his head into the empty sun, and for as long as it stays there he is whole: that is when it looks at you, and the look burns"""
    rod, look, top = V(-.93, .02, .22), (10, 0, 0), V(15, 84, -8); hold = dict(hips=V(0, .4, 1), hipturn=(0, 0, 0), bow=(-6, -4, -3), tilt=0, poleL=V(1, -.15, .1), rod=rod, face=look, neck=(-60, 0, 0))
    for _ in range(6): p = king(M, armL=top, **hold); goal = p.at("sun", V(0, 89.5, 4.6)) + V(0, 9.0, -19); top = top + goal - p.at("skull", M.skull(0, 9, 2))                       # where the hand must be for the head to stand in the sun
    P, T = act(M, n, [(0, 0), (n - 1, 0)], [("L", 6, 18, (14, 4), 3, 0)], cage=[(40, 4), (60, 46), (94, 42), (108, 4)], maw=[(44, 0), (66, 1), (90, 1), (104, 0)],
        hips=[(18, (0, -5, 2)), (40, (0, .2, 1)), (96, (0, .4, 1)), (108, (0, -7, 1)), (122, (0, -6, 1))], hipturn=[(40, (0, 0, 0)), (96, (0, 0, 0))], bow=[(16, (14, 14, 12)), (40, (-5, -4, -3)), (56, (-7, -5, -4)), (96, (-6, -4, -3)), (106, (18, 20, 16)), (122, (17, 17, 14))], tilt=[(40, 0), (96, 0)], twist=[(40, 0), (96, 0)],
        armL=[(16, (22, 44, -28)), (30, (26, 66, -32)), (48, tuple(top + (3, -3, -22))), (56, tuple(top)), (96, tuple(top)), (104, tuple(top * .45 + V(27, 40, -24) * .55)), (110, (27, 36, -20)), (124, (28, 37, -19))], poleL=[(40, (1, -.15, .1)), (96, (1, -.15, .1))], rod=[(16, (0, 1, -.2)), (42, (-.35, .9, -.15)), (56, tuple(rod)), (96, tuple(rod)), (106, (.3, .8, -.5)), (112, (.3, .3, -1)), (124, (.25, .6, -.6))],
        face=[(20, (14, 0, 0)), (44, (-14, 0, 0)), (57, (-16, 0, 0)), (64, (13, -6, 0)), (74, (15, -20, 0)), (92, (15, 20, 0)), (98, (12, 0, 0)), (110, (26, 4, 10)), (124, (16, 0, 5))], jaw=[(44, 0), (56, 0), (62, 27), (92, 25), (100, 6), (112, 22), (124, 14)], armR=[(18, (-22, 30, -16)), (40, (-38, 62, -10)), (56, (-46, 78, -8)), (62, (-47, 80, -8)), (96, (-45, 76, -8)), (108, (-22, 22, -14)), (124, (-20, 22, -14))], poleR=[(40, (-.4, -1, .3)), (96, (-.4, -1, .3))], curlR=[(40, -16), (62, -30), (96, -26), (110, 14)], handR=[(40, (-40, 0, 0)), (96, (-50, 0, 0)), (110, (0, 0, 0))], neck=[(40, (-6, 0, 0)), (54, (-60, 0, 0)), (96, (-60, 0, 0)), (108, (10, 0, 0))])
    return P, dict(loop=False, travel=T, tell=(20, 60), hits=[(62, 92, "gaze")], open=(100, 130))
def pant(M, n=90):
    """spent: the weight of the gold has won. Down on his haunches, the empty hand on the ground, his own head hanging upside down from the fist, and still looking at you"""
    w = lambda a, p=0: a * np.sin(2 * np.pi * (np.arange(n) / n + p)); out = []; feet = {"R": (V(-12, 2.4, -9), 0, 0), "L": (V(12.4, 2.4, 9), 8, 0)}
    for i in range(n): d, c, e = w(1)[i], w(1, .1)[i], w(1, .2)[i]; out.append(king(M, feet=feet, hips=V(1.5, -16.5 + 1.2 * d, 7), hipturn=(14, 6, 0), bow=(17 - 2 * d, 19 - 2.6 * c, 17 - 3 * e), tilt=9, armR=V(-21, 13.5, -25), poleR=V(-1, .3, .6), curlR=-30, handR=(-34, 0, 0), armL=V(28, 47.5 + 1.4 * c, -26), poleL=V(1, .4, .6), cage=9 + 7 * d, maw=.25 + .2 * e, rod=V(.06 + .07 * w(1, .3)[i], -1, -.12 + .05 * e), limp=1.0, axis=V(-1, 0, 0), jaw=-14 + 7 * d, neck=(18, 0, 0)))
    return finish(M, out, True), dict(loop=True, travel=np.zeros(n))
def late(M):
    """the mace again, and at the top it waits"""
    return mace(M, late=(30, 13))
G0 = lambda x, y, z, w=1.0: (x, y, z, w)
def reap(M, n=92):
    """two in one: the claws come across, and before the arm has finished they come back, wider and lower"""
    P, T = act(M, n, [(0, 0), (12, -1), (20, 8), (34, 8), (46, 20), (n - 1, 20)], [("R", 11, 19, (-10, -21), 5, 0), ("L", 32, 42, (13, -24), 6, 0), ("R", 66, 76, (FOOT["R"][0], FOOT["R"][2] - 20), 4, 0), ("L", 78, 88, (FOOT["L"][0], FOOT["L"][2] - 20), 3, 0)],
        hips=[(11, (-2, -6, 4)), (20, (1.5, -11, -5)), (33, (3, -9, 0)), (43, (-3, -12, -5)), (58, (-3, -6, -3))], twist=[(11, 34), (21, -34), (33, -46), (43, 26), (54, 44)], bow=[(11, (10, 8, 8)), (21, (21, 20, 16)), (33, (19, 18, 15)), (43, (22, 21, 16)), (58, (13, 13, 12))],
        armR=[(8, (-36, 34, 8)), (12, (-39, 38, 13)), (16, (-34, 32, -24)), (19, (-12, 26, -46)), (23, (14, 32, -40)), (33, (26, 40, -18)), (38, (4, 26, -46)), (42, (-30, 24, -40)), (48, (-46, 32, -8)), (60, (-40, 36, 8))], poleR=[(12, (-1, .4, .5)), (22, (-.8, -.6, -.3)), (34, (-.6, -.8, -.4)), (44, (-1, .3, .4))], curlR=[(9, 26), (15, -26), (24, -6), (33, 24), (38, -28), (50, -10), (66, 0)], handR=[(12, (30, 0, 0)), (19, (-30, 0, 20)), (33, (10, 0, 30)), (42, (-20, 0, -30))], armL=[(11, (26, 44, -22)), (21, (38, 42, -8)), (43, (22, 50, -24)), (56, (28, 44, -14))], face=[(10, (6, -14, 6)), (22, (6, 10, -8)), (44, (8, -22, 6))], jaw=[(12, 20), (24, 6), (36, 26), (46, 4)])
    return P, dict(loop=False, travel=T, tell=(3, 14), hits=[(15, 23, "handR"), (36, 45, "handR")], open=(54, 78))
def stab(M, n=70):
    """the reach: the spine stiff as a spear, his own open mouth at the end of it. It shuts where your head was"""
    P, T = act(M, n, [(0, 0), (16, -5), (22, -5), (29, 26), (n - 1, 26)], [("L", 20, 28, (12, -46), 9, 0), ("R", 44, 56, (FOOT["R"][0], FOOT["R"][2] - 26), 5, 0), ("L", 57, 66, (FOOT["L"][0], FOOT["L"][2] - 26), 4, 0)],
        hips=[(16, (-1, -7, 7)), (22, (-1, -7.6, 8)), (29, (2, -14, -9)), (40, (2, -13, -8))], hipturn=[(18, (4, -24, 0)), (29, (8, 22, 0)), (42, (8, 18, 0))], bow=[(16, (10, 8, 6)), (29, (22, 16, 12)), (42, (20, 16, 12))], twist=[(18, -34), (29, 34), (42, 28)], armL=[(12, (30, 50, 6)), (20, (31, 54, 16)), (24, (24, 44, -8)), (28, (9, 31, -48)), (38, (9, 29, -47)), (52, (24, 44, -28))], poleL=[(18, (1, .3, .2)), (28, (1, .1, .4))], rod=[(12, (.1, .5, -.8)), (20, (.02, .20, -1)), (28, (-.08, -.06, -1)), (40, (-.06, -.10, -1)), (54, (.1, .8, -.6))], face=[(18, (0, -6, 0)), (28, (2, 4, 0)), (44, (10, 0, 0))], jaw=[(14, 10), (22, 36), (27, 42), (29, 0), (42, 0)], armR=[(18, (-26, 44, -26)), (29, (-34, 46, 18)), (44, (-30, 38, 6))], curlR=[(18, 10), (29, -20)])
    return P, dict(loop=False, travel=T, tell=(4, 21), hits=[(25, 30, "skull")], open=(32, 54))
def leap(M, n=104):
    """for whoever keeps away: all that weight in the air, the sleeping arms trailing like a torn sail, and the head comes down first"""
    far = -64; P, T = act(M, n, [(0, 0), (24, -4), (28, 0), (50, 64), (n - 1, 64)], [("L", 26, 50, (13, far + 4), 45, 0), ("R", 27, 50, (-13, far - 8), 45, 0), ("R", 80, 90, (FOOT["R"][0], FOOT["R"][2] + far), 4, 0), ("L", 90, 100, (FOOT["L"][0], FOOT["L"][2] + far), 4, 0)],
        hips=[(16, (0, -16, 5)), (24, (0, -18, 5)), (28, (0, -4, -2)), (38, (0, 36, 0)), (46, (0, 18, 0)), (50, (0, -8, -1)), (54, (0, -17, -2)), (68, (0, -14, 0)), (90, (0, -5, 1))], bow=[(16, (20, 20, 16)), (24, (22, 22, 18)), (30, (4, 0, -2)), (40, (-6, -8, -8)), (50, (24, 24, 20)), (56, (28, 27, 22)), (70, (22, 22, 18))],
        armL=[(20, (30, 30, 8)), (30, (28, 70, -14)), (40, (22, 96, 8)), (46, (16, 88, -24)), (50, (9, 34, -44)), (58, (9, 24, -42)), (72, (12, 28, -38))], rod=[(20, (.2, .6, .6)), (32, (.1, 1, .2)), (41, (.05, .5, 1)), (46, (0, .8, -.6)), (50, (0, -.25, -1)), (72, (.05, -.1, -1)), (90, (.1, .9, -.4))], limp=[(18, .3), (30, .8), (40, 1), (72, 1), (90, 0)], jaw=[(24, 6), (40, 38), (48, 40), (50, 0), (66, 0), (78, 18)], armR=[(20, (-30, 14, -16)), (26, (-28, 10, -14)), (34, (-44, 74, 12)), (46, (-40, 60, -20)), (51, (-30, 8, -32)), (72, (-28, 9, -30))], curlR=[(20, -20), (36, -30), (52, -30), (90, 0)], cage=[(30, 0), (40, 26), (52, 0)])
    return P, dict(loop=False, travel=T, tell=(6, 27), hits=[(46, 52, "skull"), (49, 53, "slam")], open=(56, 86))
def lash(M, n=84):
    """somebody is behind him. He does not turn round: what hangs there wakes up"""
    w = lambda c, x0, y0, x1, y1, k: [(0, (x0, 14, 40, 0)), (14 + k, (x0, y0, 46, .9)), (24 + k, (x0 * 1.1, y0 + 14, 40, 1)), (31 + k, ((x0 + x1) / 2, (y0 + y1) / 2 + 2, 78, 1)), (37 + k, (x1, y1, 62, 1)), (50 + k, (x1, y1 - 6, 50, .9)), (72, (x1 * .6, 12, 44, 0))]
    P, T = act(M, n, wake=True, travel=[(0, 0), (n - 1, 0)], steps=[], a0=w(0, -44, 40, 10, 18, 0), a1=w(1, -34, 54, 24, 26, 2), a2=[(0, (0, 14, 46, 0)), (18, (0, 74, 40, .9)), (28, (0, 88, 34, 1)), (36, (0, 14, 82, 1)), (50, (0, 5, 78, 1)), (72, (0, 10, 50, 0))], a3=w(3, 34, 54, -24, 26, 6), a4=w(4, 44, 40, -10, 18, 8), hips=[(20, (0, -8, 3)), (34, (0, -5, -4)), (52, (0, -5, -2))], bow=[(20, (16, 14, 14)), (34, (24, 20, 16)), (54, (17, 15, 14))], face=[(8, (4, -8, 0)), (18, (0, 118, 6)), (46, (0, 112, 6)), (62, (6, 20, 0))], armL=[(18, (32, 48, -10)), (48, (32, 48, -8))], jaw=[(18, 26), (30, 10), (36, 30), (50, 8)], cage=[(16, 0), (30, 16), (50, 0)])
    return P, dict(loop=False, travel=T, tell=(6, 26), hits=[(29, 46, "arms")], behind=True, open=(52, 72))
def embrace(M, n=94):
    """for whoever leans on his belly: the ribs open, the arms come round, and it is not he who bites"""
    P, T = act(M, n, [(0, 0), (n - 1, 0)], [], cage=[(8, 0), (22, 62), (34, 66), (40, 14), (62, 10), (70, 0)], bite=[(0, (2, 60, -8, 0)), (14, (5, 58, 2, 1)), (26, (6, 60, 4, 1)), (33, (-1, 47, -21, 1)), (44, (-1, 46, -21, 1)), (48, (1, 49, -19, 1)), (52, (-2, 46, -21, 1)), (66, (2, 60, -8, 0))] if M.phase == 1 else [(14, (6, 74, -24, 1)), (26, (7, 78, -18, 1)), (33, (-1, 30, -44, 1)), (52, (-1, 32, -42, 1))],
        hips=[(20, (0, -3, 4)), (34, (0, -8, -3)), (54, (0, -8, -2))], bow=[(20, (0, -4, -2)), (34, (15, 14, 12)), (54, (14, 13, 12))], tilt=[(20, 0), (54, 0)], armL=[(20, (40, 62, -18)), (28, (40, 60, -22)), (36, (12, 40, -34)), (54, (12, 40, -33))], armR=[(20, (-42, 62, -18)), (28, (-42, 60, -22)), (36, (-10, 36, -31)), (54, (-10, 36, -30))], poleR=[(20, (-1, .1, .5)), (36, (-1, .5, .1))], poleL=[(36, (1, .5, .1))], curlR=[(24, -28), (37, 30), (54, 30)], rod=[(20, (.5, .9, -.1)), (36, (-.2, .9, -.3)), (54, (-.2, .9, -.3))], face=[(20, (10, 10, 0)), (36, (30, 12, 0)), (54, (30, 12, 0))], jaw=[(22, 26), (54, 14)])
    return P, dict(loop=False, travel=T, tell=(6, 28), hits=[(30, 40, "grab")], open=(60, 84))
def roar(M, n=104):
    """once, when half of him is gone: the arms on his back rise and stand round the empty place like the rays of the sun he has lost"""
    fan = lambda x, y, z: [(0, (x * .6, 12, 34, 0)), (16, (x * .8, 40, 38, .8)), (34, (x, y, z, 1)), (72, (x * 1.04, y + 2, z - 2, 1)), (92, (x * .7, 30, 36, .3)), (n - 1, (x * .6, 14, 36, 0))]
    P, T = act(M, n, wake=True, travel=[(0, 0), (n - 1, 0)], steps=[("L", 8, 18, (14, 5), 4, 0)], a0=fan(-50, 78, 18), a1=fan(-32, 116, 14), a2=fan(0, 134, 10), a3=fan(32, 116, 14), a4=fan(50, 78, 18), hips=[(18, (0, -10, 1)), (36, (0, 0, 2)), (76, (0, 0, 2))], bow=[(18, (20, 20, 16)), (36, (-7, -9, -8)), (74, (-6, -8, -7))], tilt=[(20, 0), (76, 0)], neck=[(36, (-40, 0, 0)), (76, (-40, 0, 0))], armL=[(18, (24, 36, -26)), (36, (42, 88, -8)), (76, (42, 89, -8))], poleL=[(36, (1, -.4, .2)), (76, (1, -.4, .2))], rod=[(18, (.1, .9, -.4)), (36, (.35, 1, .1)), (76, (.35, 1, .1))], face=[(18, (20, 0, 0)), (38, (-26, -6, 0)), (72, (-26, -10, 0))], jaw=[(24, 4), (38, 46), (70, 46), (80, 6)], armR=[(18, (-20, 28, -18)), (36, (-44, 78, -10)), (76, (-45, 80, -10))], poleR=[(36, (-.4, -1, .3)), (76, (-.4, -1, .3))], curlR=[(36, -26), (76, -26)], cage=[(20, 0), (38, 52), (72, 52), (84, 2)], maw=[(24, 0), (40, 1), (70, 1), (84, 0)])
    return P, dict(loop=False, travel=T, tell=(0, 30), hits=[(38, 70, "voice")], open=(0, 0))
def stagger(M, n=56):
    """something in him gave way. The body takes it; the skull is offended"""
    P, T = act(M, n, [(0, 0), (8, -10), (n - 1, -10)], [("R", 2, 9, (-13, 9), 4, 0), ("L", 30, 40, (FOOT["L"][0], FOOT["L"][2] + 10), 4, 0), ("R", 40, 50, (FOOT["R"][0], FOOT["R"][2] + 10), 3, 0)], hips=[(5, (3, -3, 7)), (12, (3, -9, 5)), (26, (2, -10, 3))], bow=[(4, (-8, -10, -10)), (13, (17, 19, 17)), (28, (18, 18, 16))], tilt=[(6, -12), (26, -6)], twist=[(5, 26), (16, 8)], armL=[(5, (34, 58, -20)), (14, (31, 30, -22)), (28, (30, 32, -22))], armR=[(5, (-40, 60, -14)), (14, (-30, 22, 4)), (28, (-26, 22, -8))], curlR=[(5, -24), (20, 20)], rod=[(5, (.5, .8, .4)), (14, (.3, .7, -.6)), (30, (.2, .9, -.3))], face=[(5, (-24, 20, 20)), (16, (24, -10, -12)), (30, (10, -16, 0))], jaw=[(5, 34), (16, 4), (24, 16)], cage=[(5, 30), (14, 4)])
    return P, dict(loop=False, travel=T, tell=(0, 0), hits=[], open=(4, 44))
def shed(M, n=128):
    """he lets some of it go. Two sleeping arms rise, come down on both sides of him, hold on to the floor, and he tears himself away from them. What stays lying there is no longer his: leech.py.
    the second body throws them: moves2.py"""
    side = lambda e, k: [(0, (e * 18, 12, 38, 0)), (16 + k, (e * 26, 60, 44, .9)), (30 + k, (e * 34, 92, 10, 1)), (38 + k, (e * 36, 1.5, -30, 1)), (62 + k, (e * 37, 1.5, -31, 1)), (70 + k, (e * 34, 24, -8, 1)), (100, (e * 26, 20, 30, .4)), (118, (e * 18, 12, 38, 0))]
    P, T = act(M, n, [(0, 0), (n - 1, 0)], [("R", 20, 32, (-15, -8), 5, 0), ("L", 24, 36, (15, 4), 5, 0)], a1=side(-1, 0), a3=side(1, 4), short=[(63, (0, 0, 0, 0, 0)), (68, (0, 1, 0, 1, 0)), (86, (0, 1, 0, 1, 0)), (n - 2, (0, 0, 0, 0, 0))], hips=[(16, (0, -8, 3)), (30, (0, -2, 2)), (42, (0, -13, -3)), (56, (0, -10, 2)), (63, (0, -8, 5)), (68, (0, -4, 9)), (80, (0, -7, 5))], bow=[(16, (15, 14, 14)), (30, (-2, -4, -4)), (42, (24, 24, 20)), (58, (20, 18, 14)), (68, (-4, -8, -8)), (84, (13, 14, 14))], tilt=[(30, 0), (44, 7), (48, -7), (52, 8), (56, -8), (60, 8), (66, 0)], twist=[(42, 0), (46, 9), (50, -10), (54, 11), (58, -12), (62, 10), (68, 0)],
        armL=[(18, (30, 46, -24)), (32, (40, 72, -8)), (44, (34, 40, -30)), (62, (34, 42, -28)), (69, (42, 70, -6)), (86, (32, 44, -18))], armR=[(18, (-26, 34, -20)), (32, (-40, 66, -4)), (44, (-34, 22, -26)), (62, (-34, 24, -24)), (69, (-42, 58, 6)), (86, (-30, 30, -6))], curlR=[(32, -26), (44, 20), (62, 34), (69, -28)], rod=[(32, (.4, 1, 0)), (44, (.25, .8, -.5)), (69, (.5, .9, .2))], face=[(30, (-14, 0, 0)), (44, (18, 0, 8)), (52, (18, 0, -10)), (60, (16, 0, 10)), (69, (-24, 0, 0)), (84, (6, -16, 0))], jaw=[(30, 20), (42, 8), (60, 14), (68, 46), (78, 30), (90, 4)], cage=[(40, 0), (54, 20), (68, 40), (84, 2)], maw=[(50, 0), (66, .8), (84, 0)])
    return P, dict(loop=False, travel=T, tell=(8, 36), hits=[(36, 44, "arms")], open=(70, 104), sheds=[(66, "cape1"), (66, "cape3")])
def given(M, n=112):
    """the end of the first body. He lifts his head into the empty sun once more, and this time something comes up to meet it. Last picture = first picture of `birth` in moves2.py; between them the model changes, behind blood and one blink of dark"""
    top = (16.2, 88.8, -6.6); rod = (-.93, .02, .22)
    P, T = act(M, n, [(0, 0), (n - 1, 0)], [("L", 6, 18, (FOOT["L"][0], FOOT["L"][2]), 3, 0)], cage=[(40, 4), (62, 46), (72, 66), (n - 1, 46)], bite=[(0, (2, 60, -8, 0)), (58, (2, 60, -8, 0)), (72, (3, 66, -20, 1)), (84, (6, 72, -16, 1)), (n - 1, (4, 77, -9, 1))], hips=[(18, (0, -5, 2)), (44, (0, .2, 1)), (74, (0, -2, 3)), (90, (0, .4, 1)), (n - 1, (0, .4, 1))], hipturn=[(40, (0, 0, 0)), (n - 1, (0, 0, 0))], bow=[(16, (14, 14, 12)), (44, (-5, -4, -3)), (74, (2, 0, 0)), (92, (-6, -4, -3)), (n - 1, (-6, -4, -3))], tilt=[(40, 0), (n - 1, 0)], twist=[(40, 0), (n - 1, 0)],
        armL=[(16, (24, 44, -28)), (32, (26, 66, -32)), (50, (19, 86, -28)), (62, top), (n - 1, top)], poleL=[(40, (1, -.15, .1)), (n - 1, (1, -.15, .1))], rod=[(16, (0, 1, -.2)), (42, (-.35, .9, -.15)), (62, rod), (n - 1, rod)], face=[(20, (14, 0, 0)), (50, (-12, 0, 0)), (62, (2, 0, 0)), (74, (26, 0, 6)), (88, (24, 6, -8)), (n - 1, (13, 0, 0))], jaw=[(50, 0), (64, 6), (80, 30), (92, 12), (n - 1, 25)], armR=[(18, (-22, 30, -16)), (42, (-38, 62, -10)), (62, (-45, 76, -8)), (n - 1, (-45, 76, -8))], poleR=[(40, (-.4, -1, .3)), (n - 1, (-.4, -1, .3))], curlR=[(42, -16), (62, -26), (n - 1, -26)], neck=[(40, (-6, 0, 0)), (60, (-60, 0, 0)), (n - 1, (-60, 0, 0))])
    return P, dict(loop=False, travel=T, tell=(0, 0), hits=[], open=(0, 0))
MOVES1 = dict(idle=idle, walk=walk, rake=rake, reap=reap, mace=mace, late=late, flail=flail, stab=stab, leap=leap, lash=lash, embrace=embrace, shed=shed, crown=crown, roar=roar, stagger=stagger, pant=pant, given=given)
MOVES = MOVES1
def held_(f, at, d):
    """the same move with a hold of d pictures at picture `at`: he stands there with his fist up, and you see it. All its numbers move along"""
    def g(M, *a, **k):
        P, x = f(M, *a, **k); u = lambda v: v + d if v >= at else v; w = lambda v: [w(q) for q in v] if isinstance(v, (list, tuple)) else u(v) if isinstance(v, (int, np.integer)) and not isinstance(v, bool) else v; T = x.get("travel"); x = {a: (b if a in ("loop", "behind", "stride", "travel") else w(b)) for a, b in x.items()}
        if x.get("tell") and x["tell"][1] >= at - 2: x["tell"] = [x["tell"][0], max(x["tell"][1], at + d)]
        if T is not None: x["travel"] = np.concatenate((T[:at], np.repeat(T[at:at + 1], d), T[at:]))
        return list(P[:at]) + [P[at]] * d + list(P[at:]), x
    return g
SLOW = {1: dict(rake=(13, 5), reap=(13, 5)), 2: dict(strike=(15, 5), maul=(14, 4), rend=(15, 4)), 3: dict(puppet=(13, 3)), "heir": dict(snap=(13, 5), twice=(11, 5), spit=(13, 7), clutch=(12, 9), bore=(12, 5))}          # nothing on a phone comes quicker than half a second after its first sign (tells.py measures it)
def moves_of(ph):
    import flows; m = moves_all(ph); return flows.more(ph, {k: held_(f, *SLOW[ph][k]) if k in SLOW.get(ph, {}) else f for k, f in m.items()})
def moves_all(ph):
    if ph == 3: import moves3; return moves3.MOVES3
    if ph == 'heir': import heir; return heir.HMOVES
    if ph == 'grown': import tower; return tower.GMOVES
    if ph == 'strung2': ph = 2
    if ph == 'strung3': import moves3; return moves3.MOVES3
    if ph == 'bones': import strung; return strung.LYING
    if ph == 4: import tower; return tower.TMOVES
    if ph != 2: return MOVES1
    import moves2; return moves2.MOVES2
def body_of(ph, paint=True):
    if ph in ('strung2', 'strung3', 'bones'): import strung; return dict(strung2=strung.Strung2, strung3=strung.Strung3, bones=strung.Bones)[ph](paint)          # strung: only their look is new, they move as 2 and 3 do
    if ph == 'heir': import heir; return heir.Heir(paint)
    if ph == 'grown': import tower; return tower.Tower(paint, crown=True)
    if ph == 4: import tower; return tower.Tower(paint)
    if ph == 3: import thrall; return thrall.Thrall(paint)
    return King(paint=paint, phase=ph)
def sand_(size=320, step=.5):
    """the floor worked out once"""
    n = int(2 * size / step); u = (np.arange(n) + .5) * step - size; X, Z = np.meshgrid(u, u, indexing="ij"); G = sand(X, Z).astype(np.float32); f = lambda x, z: G[np.clip(((np.nan_to_num(x) + size) / step).astype(int) % n, 0, n - 1), np.clip(((np.nan_to_num(z) + size) / step).astype(int) % n, 0, n - 1)]; return f
def shifted(P, dz): return {b: (R, t + (0, 0, dz)) for b, (R, t) in P.bones().items()}
if __name__ == "__main__":
    from PIL import Image; ph = int(sys.argv[1]) if len(sys.argv) > 1 else 1; out = Path(f"/tmp/nyar{ph}"); out.mkdir(exist_ok=True); M = King(phase=ph); G_ = sand_()
    for name in sys.argv[2:] or moves_of(ph):
        P, x = moves_of(ph)[name](M); T = x["travel"]; n = len(P); bad = {}
        for i, p in enumerate(P): [bad.__setitem__(k, max(bad.get(k, (0, 0)), (round(v, 1), i))) for k, v in p.miss.items() if v > .8 and k[:4] not in ("cape", "maw0") and k[:3] != "maw"]
        print(name, n, "too short:", bad, flush=True); idx = np.linspace(0, n - 1, 14 if not x["loop"] else 7).round().astype(int); ims = [scene(M.B.quads, shifted(P[i], -T[i] * (not x["loop"])), 145, 7, 2.6, 330, 400, (0, 56, -14), G_, 1, (74, 62, 62)) for i in idx]; Image.fromarray(np.concatenate([np.concatenate(ims[k:k + 7], 1) for k in range(0, len(ims), 7)], 0)).save(out / f"{name}.png")
