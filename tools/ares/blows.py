"""HIS BLOWS, drawn anew (his words, 2027-01-01, 11:04 and 11:08): the scythe is a hinge that opens and shuts along the forearm, so every swing comes out of shoulder and elbow · whatever rears up is a sauropod that stamps · the tongue catches you and reels you in, and then he chews · one blow runs into the next, as with the other bosses.
fk_l, fk_r: [(second, share, upper arm az, el, forearm az, el)]. az 0 ahead, 90 outwards, 180 back; el up. blade: degrees open, 0 shut along the forearm, 180 straight on from it. The rest as in fight.py, whose `sets` turns it into one pose a tick.
A swing of a heavy arm: the trunk winds up away from it, the shoulder goes first, the elbow after it, the forearm last, and the blade is open BEFORE it meets anything"""
import math
import numpy as np
SHUT = 8.          # at rest: half up beside the arm (his word, 06:22). Opening it goes DOWN and round to the front, so he lifts the arm first and opens it in the air
def arm(*rows): return [(r[0], tuple(float(v) for v in r[1:])) for r in rows]
def other(K):
    """the same with the other arm"""
    import fight; return fight.flip(K)
LIFTED = (1, 92, -6, 104, 30)
# ---------------------------------------------------------------- one arm
def sweep():
    """he lets himself down on the other arm, lays the open blade flat on the ground beside him and mows, from behind his shoulder across everything before him"""
    return 1.75, dict(
        fk_l=arm((0, 0, 60, -60, 70, -50), (.22, 1, 84, -2, 92, 34), (.34, 1, 100, -10, 122, 24), (.48, 1, 116, -40, 146, 0), (.57, 1, 106, -48, 128, -4), (.66, 1, 66, -54, 70, -5), (.75, 1, 28, -54, 12, -5), (.85, 1, 2, -52, -34, -6), (1.02, 1, -12, -49, -60, -7), (1.20, 1, 10, -18, -30, 20), (1.36, .9, 40, -12, 20, 30), (1.60, 0, 50, -50, 40, -40), (1.75, 0, 60, -60, 70, -50)),
        blade_l=[(0, SHUT), (.14, 12), (.34, 128), (.48, 166), (.57, 172), (1.04, 171), (1.20, 130), (1.42, 20), (1.75, SHUT)],
        y=[(0, 0), (.2, -2), (.46, -7), (.75, -10), (1.02, -9), (1.4, -3), (1.75, 0)], z=[(0, 0), (.46, 5), (.75, -5), (1.02, -7), (1.75, 0)], pitch=[(0, 0), (.46, 1), (.75, -5), (1.02, -5), (1.75, 0)], roll=[(0, 0), (.24, 9), (.46, -4), (.75, -10), (1.02, -4), (1.4, 2), (1.75, 0)], yaw=[(0, 0), (.20, -5), (.46, -15), (.58, -13), (.75, 5), (.90, 17), (1.05, 18), (1.4, 6), (1.75, 0)], chest=[(0, (0, 0, 0)), (.46, (0, -9, 0)), (.75, (-2, 6, 0)), (.92, (-2, 13, 0)), (1.3, (0, 4, 0)), (1.75, (0, 0, 0))],
        neck=[(0, (0, 0, 0)), (.46, (16, 14, 0)), (.66, (22, 6, 0)), (.85, (20, -16, 0)), (1.05, (14, -18, 0)), (1.4, (4, -4, 0)), (1.75, (0, 0, 0))], head=[(0, (0, 0, 0)), (.46, (-4, 4, -10)), (.75, (2, 0, 4)), (1.0, (-4, -6, 12)), (1.75, (0, 0, 0))], hand_r=[(0, None), (.46, (19, 6.5, -20)), (1.1, (20, 6.5, -20)), (1.35, (18, 10, -17)), (1.5, None), (1.75, None)], tailside=[(0, 6), (.5, 18), (.95, 26), (1.75, 6)], tailup=[(0, 0), (.46, -8), (.8, 8), (1.75, 0)]), \
        [(.1, 0.), (.46, 16.), (.78, 32.), (1.5, 0.)], dict(strikes=[(12, 19, "bladeL", 4.5)], events=[(9, "scrape"), (12, "swish"), (16, "drag")], open=[21, 33], tells=[0, 12])
def chop():
    """a mantis: the forearm goes up, the blade snaps open at the top, and the point comes down before him and stays in the ground a moment"""
    return 1.7, dict(
        fk_l=arm((0, 0, 50, -60, 50, -50), (.20, .9, 46, -28, 34, 4), (.46, 1, 40, 14, 22, 58), (.56, 1, 32, 16, 14, 40), (.64, 1, 18, -8, -2, -14), (.71, 1, 11, -30, -12, -40), (1.00, 1, 11, -31, -12, -41), (1.18, 1, 30, -4, 16, 20), (1.32, .9, 42, -6, 30, 34), (1.56, 0, 50, -52, 50, -42), (1.7, 0, 50, -60, 50, -50)),
        blade_l=[(0, SHUT), (.24, 14), (.44, 60), (.56, 142), (.66, 168), (1.02, 168), (1.16, 130), (1.38, 18), (1.7, SHUT)],
        y=[(0, 0), (.44, 1), (.71, -7), (1.0, -7), (1.7, 0)], z=[(0, 0), (.44, 6), (.71, -11), (1.0, -10), (1.7, 0)], pitch=[(0, 0), (.44, 8), (.56, 7), (.71, -8), (1.0, -7), (1.35, 2), (1.7, 0)], roll=[(0, 0), (.44, 11), (.71, -8), (1.0, -7), (1.4, 2), (1.7, 0)], yaw=[(0, 0), (.44, -9), (.71, 9), (1.0, 8), (1.7, 0)], neck=[(0, (0, 0, 0)), (.44, (4, 12, 0)), (.71, (18, 10, 0)), (1.0, (15, 12, 0)), (1.35, (3, 2, 0)), (1.7, (0, 0, 0))], head=[(0, (0, 0, 0)), (.44, (-8, 0, 10)), (.71, (4, 0, -8)), (1.0, (0, 0, -4)), (1.7, (0, 0, 0))], tailup=[(0, 0), (.44, -12), (.72, 14), (1.7, 0)]), \
        [(.1, 0.), (.44, 22.), (.62, 36.), (.74, -7.), (1.2, 8.), (1.5, 0.)], dict(strikes=[(12, 16, "bladeL", 5.5)], events=[(10, "swish"), (14, "stab")], open=[17, 31], tells=[0, 12])
def back():
    """for who stands behind him: the same arm the other way round. The elbow goes back past his ribs, the forearm after it, and the blade lies out as far as his tail"""
    return 1.5, dict(
        fk_l=arm((0, 0, 70, -60, 80, -50), (.18, 1, 80, -2, 66, 34), (.34, 1, 78, -30, 58, 6), (.46, 1, 112, -48, 112, -4), (.58, 1, 138, -52, 158, -5), (.68, 1, 150, -50, 188, -4), (.80, 1, 153, -48, 203, -4), (.88, 1, 153, -48, 205, -5), (1.02, 1, 122, -12, 140, 24), (1.16, .9, 96, -10, 104, 32), (1.38, 0, 70, -50, 80, -40), (1.5, 0, 70, -60, 80, -50)),
        blade_l=[(0, SHUT), (.10, 14), (.30, 150), (.46, 171), (.88, 170), (1.02, 130), (1.22, 18), (1.5, SHUT)],
        y=[(0, 0), (.34, -4), (.6, -8), (.86, -8), (1.5, 0)], z=[(0, 0), (.34, -5), (.62, 6), (1.5, 0)], roll=[(0, 0), (.34, -4), (.6, -9), (.86, -7), (1.5, 0)], yaw=[(0, 0), (.34, 11), (.62, -24), (.86, -24), (1.5, 0)], chest=[(0, (0, 0, 0)), (.34, (0, 5, 0)), (.64, (0, -13, 0)), (.86, (0, -12, 0)), (1.5, (0, 0, 0))], neck=[(0, (0, 0, 0)), (.34, (6, -10, 0)), (.62, (6, 30, 0)), (.86, (6, 28, 0)), (1.5, (0, 0, 0))], head=[(0, (0, 0, 0)), (.62, (0, 14, 10)), (1.5, (0, 0, 0))], tailside=[(0, 6), (.5, 18), (1.5, 6)], tailup=[(0, 0), (.38, -14), (.6, 44), (.86, 38), (1.5, 0)]), \
        [(.1, 0.), (.4, 18.), (.62, 30.), (1.3, 0.)], dict(strikes=[(9, 16, "bladeL", 4.5), (10, 15, "tail", 3)], events=[(9, "swish"), (12, "drag")], open=[18, 28], behind=True, tells=[0, 9])
# ---------------------------------------------------------------- both arms
def reap():
    """both blades laid out wide on the ground, a breath, and shut across each other like shears"""
    L = lambda d: arm((0, 0, 70, -60, 80, -50), (.26, 1, 84, 2, 92, 40), (.42, 1, 98, -4, 116, 30), (.62, 1, 110, -38, 130, -1), (.86, 1, 113, -41, 135, -3), (.94 + d, 1, 96, -46, 108, -4), (1.03 + d, 1, 54, -50, 46, -5), (1.11 + d, 1, 20, -49, -4, -5), (1.20 + d, 1, 4, -47, -36, -6), (1.50, 1, 2, -47, -38, -7), (1.68, 1, 26, -12, 0, 24), (1.84, .9, 54, -8, 44, 34), (2.10, 0, 70, -50, 80, -40), (2.3, 0, 70, -60, 80, -50)); b = [(0, SHUT), (.16, 14), (.42, 140), (.62, 170), (1.52, 170), (1.68, 128), (1.90, 18), (2.3, SHUT)]
    return 2.3, dict(fk_l=L(0), fk_r=L(.06), blade_l=b, blade_r=b, y=[(0, 0), (.3, -4), (.60, -12), (.86, -14), (1.1, -13), (1.5, -12), (1.9, -4), (2.3, 0)], z=[(0, 0), (.55, 8), (.86, 11), (1.1, -12), (1.5, -12), (2.3, 0)], pitch=[(0, 0), (.28, 15), (.60, 9), (.86, 6), (1.1, -6), (1.5, -5), (1.72, 9), (1.95, 5), (2.3, 0)], neck=[(0, (0, 0, 0)), (.55, (16, 0, 0)), (.86, (22, 0, 0)), (1.1, (30, 0, 0)), (1.5, (22, 0, 0)), (2.3, (0, 0, 0))], head=[(0, (0, 0, 0)), (.55, (-10, 0, 0)), (.86, (-14, 0, 12)), (1.15, (6, 0, -6)), (2.3, (0, 0, 0))], tailup=[(0, 0), (.86, -18), (1.15, 16), (2.3, 0)], foot_l=[(0, (0, 0, 0)), (.55, (3, 0, 0)), (1.7, (3, 0, 0)), (2.0, (0, 0, 0)), (2.3, (0, 0, 0))], foot_r=[(0, (0, 0, 0)), (.55, (3, 0, 0)), (1.85, (3, 0, 0)), (2.15, (0, 0, 0)), (2.3, (0, 0, 0))]), \
        [(.2, 0.), (.55, 12.), (.86, 36.), (1.1, 44.), (1.2, -7.), (1.6, 6.), (2.1, 0.)], dict(strikes=[(19, 24, "bladeL", 5.5), (20, 25, "bladeR", 5.5)], events=[(9, "scrape"), (12, "groan"), (19, "swish"), (23, "clash")], open=[26, 42], tells=[0, 19])
# ---------------------------------------------------------------- up on the hind legs, as a sauropod does it: the hips sink and go back under the weight, the trunk swings up round them like a gate, slowly, the tail is the third leg; the forefeet hang. At the top he stands. Then nobody lets him down: he falls, faster and faster, on two straight pillars, and everything that is soft goes on downwards after them
def rise(t0, up, hold, top, K, hang=1.):
    """adds the way up (from t0, `up` seconds), the standing (`hold`) and the fall to K; returns the second in which the feet land"""
    first = not K["pitch"]
    for k in K:
        K[k] = [q for q in K[k] if q[0] < t0 - .03]
        if not first and K[k]: K[k].append((t0, K[k][-1][1]))          # a second time: from where he is
    a, b = t0 + up, t0 + up + hold; fall = .17 + .0038 * top; c = b + fall; g = lambda w: top * (1 - w * w)
    K["pitch"] += [(t0, 0)] * first + [(t0 + .16, -4), (t0 + .30 * up, -1), (t0 + .62 * up, top * .58), (t0 + .84 * up, top * .92), (a, top), (b, top * .97)] + [(b + fall * w, g(w) * .97) for w in (.35, .6, .8)] + [(c, -5), (c + .16, -7), (c + .42, -2)]
    K["y"] += [(t0, 0)] * first + [(t0 + .2, -7), (t0 + .6 * up, -4), (a, -5), (b, -5), (c - .06, -2), (c + .06, -11), (c + .26, -6), (c + .44, -8)]; K["z"] += [(t0, 0)] * first + [(t0 + .22, 6), (t0 + .6 * up, 9), (a, 11), (b, 10), (c, -4), (c + .3, -6)]
    for n, d in (("l", 0), ("r", .05)):
        K["hand_" + n] += [(t0, None)] * first + [(t0 + .30 * up + d, (16, 6.5, -17)), (c - .02, (15, 6.5, -25)), (c + .55, (15, 6.5, -25))]; f = K.setdefault("fk_" + n, []); f += [(t0, (0., 152., -50., 22., -66.))] * first + [(t0 + .30 * up + d, (0., 152., -50., 22., -66.)), (t0 + .56 * up + d, (1., 148., -58., 26., -80.)), (a + d, (1., 140., -44. * hang, 34., -62.)), (b + d, (1., 138., -38. * hang, 30., -52.)), (b + fall * .5, (1., 130., -66., 14., -62.)), (c - .03, (.9, 130., -76., 8., -74.)), (c + .03, (0., 130., -74., 8., -72.))]          # the elbows stay behind him all the way: an arm that bent over forwards turned its blade right round
        K["blade_" + n] += [(t0, SHUT)] * first + [(a, 20), (c - .1, 14), (c + .05, SHUT), (c + .3, SHUT)]
    K["neck"] += [(t0, (0, 0, 0))] * first + [(t0 + .2, (10, 0, 0)), (t0 + .6 * up, (-10, 0, 0)), (a, (-20, 0, 0)), (b, (-14, 0, 0)), (c - .04, (16, 0, 0)), (c + .07, (-6, 0, 0)), (c + .22, (-14, 0, 0)), (c + .46, (2, 0, 0))]; K["head"] += [(t0, (0, 0, 0))] * first + [(a, (-22, 0, 0)), (b, (-16, 0, 0)), (c, (8, 0, 0)), (c + .1, (-8, 0, 0)), (c + .45, (0, 0, 0))]
    K["tailup"] += [(t0, 0)] * first + [(t0 + .62 * up, -6), (a, -top * .45), (b, -top * .45), (c, -16), (c + .14, 14), (c + .45, 0)]; K["tailside"] += [(t0, 6)] * first + [(a, 2), (c, 2), (c + .4, 6)]
    for n, s in (("l", 1), ("r", 0)): K["foot_" + n] += [(t0, (0, 0, 0))] * first + [(t0 + .26 * up + .1 * s, (1, 3 * s, 2 * s)), (t0 + .40 * up + .1 * s, (3, 0, 3 * s)), (c + .5, (3, 0, 3 * s))]
    return c
def new(): return {k: [] for k in ("fk_l", "fk_r", "pitch", "y", "z", "hand_l", "hand_r", "blade_l", "blade_r", "neck", "head", "tailup", "tailside", "foot_l", "foot_r")}
def settle(K, T):
    for k, v in (("pitch", 0), ("y", 0), ("z", 0), ("hand_l", None), ("hand_r", None), ("blade_l", SHUT), ("blade_r", SHUT), ("neck", (0, 0, 0)), ("head", (0, 0, 0)), ("tailup", 0), ("tailside", 6), ("foot_l", (0, 0, 0)), ("foot_r", (0, 0, 0))):
        d = .14 if k in ("hand_r", "foot_r") else 0
        if k.startswith("hand"): K[k] += [(T - .34 + d, (16, 10, -19)), (T - .20 + d, None), (T, None)]
        elif k.startswith("foot"): K[k] += [(T - .30 + d, (1, 3, 1)), (T - .16 + d, v), (T, v)]
        else: K[k].append((T, v))
    for n in "lr": K["fk_" + n].append((T, (0., 14., -66., 20., -74.)))
    return K
tk = lambda s: int(round(s * 20))
def stomp(twice=False):
    K = new(); c = rise(0., 1.05, .22, 50., K); jaw = [(.2, 0.), (1.0, 12.), (1.27, 34.), (c, 40.), (c + .08, -7.), (c + .4, 8.)]; st = [(tk(c) - 2, tk(c) + 1, "fistL", 7), (tk(c) - 2, tk(c) + 1, "fistR", 7)]; ev = [(5, "groan"), (20, "breath"), (tk(c), "stomp")]; e = c
    if twice:          # he bounces up once more, lower, a stride further on: whoever ran straight back stands under it
        t1 = c + .46; c2 = rise(t1, .46, .05, 26., K, .9); K["z"][-2:] = [(c2, -13), (c2 + .3, -12)]; st += [(tk(c2) - 2, tk(c2) + 1, "fistL", 6), (tk(c2) - 2, tk(c2) + 1, "fistR", 6)]; ev += [(tk(t1 + .1), "groan"), (tk(c2), "stomp")]; jaw += [(c2 - .05, 40.), (c2 + .05, -7.)]; e = c2
    T = round((e + 1.15) * 20) / 20; return T, settle(K, T), jaw + [(T - .2, 0.)], dict(strikes=st, events=ev, open=[tk(e) + 4, tk(T) - 3], tells=[0, tk(c) - 2])
def roar(wide):
    """what held his mouth is gone: he goes up like a gate and it opens, and it does not stop opening. Then the weight comes down, and the ground knows it"""
    K = new(); c = rise(0., .85, 1.15, 34., K); K["neck"] = [(0, (0, 0, 0)), (.2, (10, 0, 0)), (.6, (-4, 0, 0)), (.9, (4, 0, 0))] + [(.95 + .08 * i, (4 + 3 * (i % 2), 3.4 * (-1) ** i, 5. * (-1) ** i)) for i in range(13)] + [(c - .04, (16, 0, 0)), (c + .08, (-6, 0, 0)), (c + .24, (-12, 0, 0))]; K["head"] = [(0, (0, 0, 0)), (.9, (6, 0, 0)), (c - .1, (6, 0, 0)), (c + .1, (-8, 0, 0)), (c + .45, (0, 0, 0))]
    T = round((c + 1.05) * 20) / 20; jaw = [(.3, 0.), (.55, -4.), (.78, 30.), (.96, wide)] + [(1.04 + .09 * i, wide - 5 * (i % 2)) for i in range(11)] + [(c - .02, wide * .7), (c + .08, 4.), (T - .2, 0.)]; return T, settle(K, T), jaw, dict(events=[(3, "groan"), (18, "roar"), (tk(c), "stomp")])
def burst(wide):
    """out of the silence: from lying he goes straight up, the mouth first, stands there, and comes down on you"""
    K = new(); K["pitch"] += [(0, -6)]; K["y"] += [(0, -17), (.28, -18.5)]; K["z"] += [(0, -12), (.3, 2)]; K["neck"] += [(0, (10, 0, 0))]; K["head"] += [(0, (0, 0, 14))]; K["tailup"] += [(0, 17)]; K["tailside"] += [(0, 6)]; K["hand_l"] += [(0, (30, 6.5, -26))]; K["hand_r"] += [(0, (16, 6.5, 4))]
    for n in "lr": K["blade_" + n] += [(0, SHUT)]; K["fk_" + n] += [(0, (0., 14., -66., 20., -74.))]; K["foot_" + n] += [(0, (0, 0, 0))]
    c = rise(.30, .52, .62, 44., K, .9); K["roll"] = [(0, 15), (.3, 8), (.6, 0), (c + 1, 0)]; K["neck"] = [q for q in K["neck"] if q[0] < .6 or q[0] > c - .06] + [(.82, (2, 0, 0))] + [(.9 + .08 * i, (3 + 3 * (i % 2), 3 * (-1) ** i, 4. * (-1) ** i)) for i in range(7)]
    T = round((c + 1.0) * 20) / 20; return T, settle(K, T), [(0, 20.), (.3, 0.), (.62, wide * .8), (.85, wide), (c - .05, wide * .7), (c + .08, 2.), (T - .2, 0.)], dict(strikes=[(tk(c) - 2, tk(c) + 1, "fistL", 5), (tk(c) - 2, tk(c) + 1, "fistR", 5)], events=[(7, "burst"), (14, "roar"), (tk(c), "stomp")])
# ---------------------------------------------------------------- the tongue has you
REEL, GULP = .42, 2.10
def chew(swallow=False):
    """the tongue comes in with you on it, the jaws shut, and then he chews, as cattle do: down, across, up. In the end he throws you away, or there is nothing left to throw"""
    bite = [(REEL + .12 + .42 * i, i) for i in range(4 if not swallow else 3)]; jaw = [(0, 18.), (.20, 46.), (REEL, 52.), (REEL + .09, 6.)]; nk, hd = [(0, (14, 0, 0)), (.16, (22, 0, 0)), (REEL, (16, 0, 0))], [(0, (0, 0, 0)), (.16, (10, 0, 0)), (REEL, (4, 0, 0))]
    for t, i in bite: s = (-1) ** i; jaw += [(t + .18, 30.), (t + .34, 3.)]; nk += [(t + .16, (20, 3 * s, 0)), (t + .34, (13, -2 * s, 0))]; hd += [(t + .10, (4, 0, 9 * s)), (t + .22, (0, 5 * s, -4 * s)), (t + .34, (-3, -2 * s, -9 * s))]
    e = bite[-1][0] + .40; ev = [(1, "reel"), (tk(REEL) + 1, "crunch"), *[(tk(t + .33), "crunch") for t, _ in bite]]
    if swallow: T = round((e + 1.5) * 20) / 20; nk += [(e + .2, (34, 0, 0)), (e + .45, (40, 0, 0)), (e + .62, (32, 0, 0)), (e + .8, (40, 0, 0)), (e + 1.1, (8, 0, 0)), (T, (0, 0, 0))]; hd += [(e + .3, (18, 0, 0)), (e + .8, (16, 0, 0)), (e + 1.1, (0, 0, 8)), (T, (0, 0, 0))]; jaw += [(e + .25, 20.), (e + .45, 2.), (e + .8, 2.), (e + 1.1, 14.), (T, 0.)]; ev += [(tk(e + .3), "swallow"), (tk(e + .5), "gulp"), (tk(e + .8), "gulp")]
    else: T = round((e + 1.15) * 20) / 20; nk += [(e + .22, (24, 26, 0)), (e + .36, (24, 20, 0)), (e + .50, (18, -34, 0)), (e + .66, (14, -32, 0)), (T, (0, 0, 0))]; hd += [(e + .22, (8, 10, 14)), (e + .50, (0, -16, -14)), (T, (0, 0, 0))]; jaw += [(e + .24, 4.), (e + .42, 44.), (e + .60, 40.), (e + .85, 6.), (T, 0.)]; ev += [(tk(e + .44), "throw"), (tk(e + .46), "swish")]
    K = dict(neck=nk, head=hd, tongue=[(0, 1.), (.10, 1.), (REEL, .10), (REEL + .1, .02), (T, 0.)], z=[(0, -3), (.16, 7), (REEL, 4), (e, 3), (e + .45, -5), (T, 0)], y=[(0, 0), (REEL, 1), (REEL + .1, -2), (e, 0), (T, 0)], pitch=[(0, 0), (.18, 7), (REEL, 4), (e, 3), (e + .3, 9 if swallow else 6), (T, 0)], yaw=[(0, 0), (e, 0), (e + .22, 9), (e + .50, -12), (T, 0)] if not swallow else [(0, 0), (T, 0)], tailup=[(0, 0), (.18, -14), (REEL + .1, 10), (T, 0)]); i = dict(events=ev, open=[tk(e), tk(T) - 2], hold="chew", reel=tk(REEL), victim=False); return T, K, jaw, i
# ---------------------------------------------------------------- the blade through you
def stab(swallow=False):
    """the arm is a lance: shoulder, elbow, forearm, blade in one line, and the whole trunk behind it. Then the forearm lifts you, and either the arm flings you or the hinge shuts and brings you to his mouth"""
    H = .56; a = [(0, 0, 50, -60, 50, -50), (.20, 1, 100, 0, 78, 30), (.38, 1, 122, -14, 34, 8), (.48, 1, 70, -34, 10, -8), (H, 1, 12, -38, -7, -9), (.84, 1, 12, -38, -7, -9), (1.10, 1, 20, -30, 4, 14), (1.30, 1, 24, -24, 8, 26)]; b = [(0, SHUT), (.12, 16), (.34, 150), (H, 172), (1.30, 168)]
    K = dict(z=[(0, 0), (.38, 9), (H, -15), (.84, -13), (1.30, -4)], y=[(0, 0), (.38, -3), (H, -8), (.84, -8), (1.30, -2)], pitch=[(0, 0), (.38, 4), (H, -7), (.84, -6), (1.30, 7)], roll=[(0, 0), (.38, -6), (H, -7), (.84, -6), (1.30, 4)], yaw=[(0, 0), (.38, -14), (H, 12), (.84, 11), (1.30, 2)], neck=[(0, (0, 0, 0)), (.38, (14, 12, 0)), (H, (22, 16, 0)), (.84, (20, 16, 0)), (1.30, (18, 4, 0))], head=[(0, (0, 0, 0)), (.38, (6, 0, -10)), (H, (0, 0, 8)), (1.30, (4, -4, -8))], tailup=[(0, 0), (.38, -14), (H, 12), (1.30, 0)]); jaw = [(0, 0.), (.38, 22.), (H, 8.), (.84, 12.), (1.30, 24.)]
    if swallow:
        T = 3.9; a += [(1.62, 1, 26, -30, 14, 34), (1.95, 1, 30, -34, 18, 40), (2.25, 1, 34, -40, 30, 20), (2.7, .6, 50, -55, 50, -30), (3.1, 0, 50, -60, 50, -50), (T, 0, 50, -60, 50, -50)]; b += [(1.62, 104), (1.95, 84), (2.25, 60), (2.7, 30), (T, SHUT)]; jaw += [(1.55, 48.), (1.72, 63.), (1.93, 63.), (2.03, 2.), (2.5, 2.), (2.9, 12.), (T, 0.)]
        K["neck"] += [(1.72, (10, 6, 0)), (1.93, (14, 4, 0)), (2.03, (20, 2, 0)), (2.25, (28, 0, 0)), (2.5, (38, 0, 0)), (2.68, (30, 0, 0)), (2.86, (38, 0, 0)), (3.3, (6, 0, 0)), (T, (0, 0, 0))]; K["head"] += [(1.72, (12, 4, -6)), (2.03, (10, 2, 0)), (2.5, (18, 0, 0)), (2.9, (16, 0, 0)), (3.4, (0, 0, 8)), (T, (0, 0, 0))]; K["z"] += [(1.9, 4), (2.03, -6), (2.7, 0), (T, 0)]; K["y"] += [(T, 0)]; K["pitch"] += [(1.9, 10), (2.03, 6), (2.5, 9), (T, 0)]; K["roll"] += [(2.2, 0), (T, 0)]; K["yaw"] += [(1.9, -2), (T, 0)]; K["tailup"] += [(T, 0)]
        i = dict(danger=[10, 14], hold="blade", victim=False, events=[(8, "swish"), (34, "roarlet"), (41, "swallow"), (48, "gulp"), (56, "gulp")], open=[58, 76], tells=[0, 10])
    else:
        T = 2.7; a += [(1.52, 1, 74, -10, 78, 30), (1.66, 1, 40, -24, 22, 6), (1.78, 1, 8, -40, -24, -10), (2.0, 1, 0, -42, -36, -10), (2.18, 1, 30, -8, 10, 28), (2.34, .9, 46, -10, 36, 34), (2.58, 0, 50, -50, 50, -42), (T, 0, 50, -60, 50, -50)]; b += [(2.0, 170), (2.18, 130), (2.40, 18), (T, SHUT)]; jaw += [(1.52, 34.), (1.72, 45.), (2.05, 20.), (T, 0.)]
        K["neck"] += [(1.52, (20, 18, 0)), (1.75, (26, -16, 0)), (2.05, (22, -12, 0)), (T, (0, 0, 0))]; K["head"] += [(1.52, (8, 0, -12)), (1.75, (0, 0, 10)), (T, (0, 0, 0))]; K["z"] += [(1.52, 7), (1.75, -13), (2.05, -11), (T, 0)]; K["y"] += [(1.75, -7), (T, 0)]; K["pitch"] += [(1.52, 10), (1.75, -6), (T, 0)]; K["roll"] += [(1.52, 8), (1.75, -9), (T, 0)]; K["yaw"] += [(1.52, -16), (1.78, 17), (2.05, 16), (T, 0)]; K["tailup"] += [(1.52, -16), (1.78, 12), (T, 0)]
        i = dict(danger=[10, 14], hold="blade", events=[(8, "swish"), (34, "throw"), (36, "thud")], open=[38, 52], tells=[0, 10])
    K.update(fk_l=arm(*a), blade_l=b); return T, K, jaw, i
# ---------------------------------------------------------------- one out of the other: B begins where A has ended. (A, B, seconds of warning)
FLOWS = {1: [("sweep_l", "sweep_r", .72), ("sweep_r", "sweep_l", .72), ("sweep_l", "chop_r", .70), ("sweep_r", "chop_l", .70), ("chop_l", "chop_r", .66), ("chop_r", "chop_l", .66), ("butt", "sweep_l", .68), ("butt", "sweep_r", .68), ("chop_l", "butt", .50), ("chop_r", "butt", .50), ("back_l", "sweep_l", .70), ("back_r", "sweep_r", .70)]}
FLOWS[2] = FLOWS[1] + [("sweep_l", "scissor", .58), ("sweep_r", "scissor", .58), ("scissor", "chop_l", .66), ("scissor", "chop_r", .66), ("butt", "scissor", .54), ("chop_l", "scissor", .56), ("chop_r", "scissor", .56), ("scissor", "harpoon", .62)]
FLOWS[3] = FLOWS[2] + [("sweep_l", "reap", .90), ("sweep_r", "reap", .90), ("chop_l", "reap", .90), ("chop_r", "reap", .90)]
