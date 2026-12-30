"""PHASE 3, WHOSE STRINGS ARE REAL ONES. The same stances and names as strings.py, so the fight treats them alike, but nobody in there swings: the shadow does it with him.
    three things make a puppet and not a fighter:   the shadow goes first and he is dragged after it      every blow starts from a jerk and a dead stop, never from a step      no two beats are equal: a_b comes at once, b_a hangs in the air first
    scuttle(M)   his second way of going: the stilts climb out of the pool and walk like an insect, three down and three up, and he swings underneath, high, looking at you
python3 marionette.py [name ...] -> /tmp/moves"""
from types import SimpleNamespace as NS_
from strings import *
import strings as SG_
P3 = dict(power=(6, 6, 12, 9), step=13.0, off=15.0, far=32.0)
H3 = dict(body=(0, 7, 0, -10, 0, -3), chest=(-14, 0, 6), head=(-14, -8, -16), jaw=14, swing=(46, -40, .78), blade=(.2, .1, .5, -.8))
A3 = dict(body=(4, 6, 0, -19, -30, -9), chest=(-16, -26, 0), head=(-10, 16, -30), jaw=26, swing=(-46, -20, .90), blade=(.45, .88, .16, .1))
B3 = dict(body=(-4, 6.5, 0, -15, 30, 9), chest=(-10, 27, 8), head=(-24, -14, 14), jaw=24, swing=(94, -2, .92), blade=(.6, -.72, .28, .3))
ST3 = dict(H=H3, a=A3, b=B3)
def lead(n, step, t): return np.array([-step * mj(i, *t) for i in range(n)])
def pull(M, name, s0, s1, n, mid, blows=(), step=0.0, go=(0, 1), jerks=(), tell=(0, 0), **more):
    """step: how far; go: when he is dragged. The pool leaves five pictures before him"""
    S, E_ = ST3[s0], ST3[s1]; e = n - 1; w = lambda k: [(0, S[k])] + [z for z in mid.get(k, ()) if 0 < z[0] < e - 1.5] + [(e, E_[k])]
    A = Act(M, n, soft=1.2, breath=.5, look=(0, 14, -80), sharp=[(j + 1, 4, .75) for j in jerks], **{k: w(k) for k in ("body", "chest", "head", "jaw")}, R=dict(swing=w("swing"), blade=w("blade")))
    A.feet = dangling(M, n, jerks); T = lead(n, step, go); A.shift = T; A.k["lock"] = (3, 6); A.k["window"] = np.array([mj(i, 0, 6) * (1 - mj(i, n - 8, n - 1)) for i in range(n)])[:, None]; F = A.run()
    tip = lambda i: F[i].at("sword", M.tip); hits = []
    for a, b, size, pw, how in blows:
        f = min(range(a, b), key=lambda i: abs(tip(i)[0]) if how == "cross" else tip(i)[1] if how == "down" else tip(i)[2] - T[i]); hits.append({**hit(M, F, f, "blade", size, pw), **({"thrust": True} if how == "far" else {})})
    from phases import Shade
    Sh = M.shade = getattr(M, "shade", None) or Shade(M); P_ = lead(n, step, (max(0, go[0] - 5), max(1, go[1] - 5)))
    def shades(i):
        f0 = Sh.feet; Sh.feet = [q + V(0, 0, P_[i]) for q in f0]; T_ = Sh.at(F[i], i / FPS); Sh.feet = f0; T_["pool"] = (T_["pool"][0], T_["pool"][1] + V(0, 0, P_[i])); return T_
    F, x = done(M, F, name, tell, hits, travel=T, events=[dict(frame=j, what="jerk", at="stilts") for j in jerks], shades=shades, more=lambda i: [(Sh.B.quads, shades(i))], **more); x["frm"], x["to"] = s0, s1; return F, x
W4 = SG_.swings(NS_(phase=4))
def cutting(M, name, s0, to, n, c, step, first, off=False):
    """c: the picture in which it breaks loose. Up to there: jerk, dead stop"""
    sg = 1 if to == "a" else -1; s = 7; B = ST3[to]["body"][4]; at = lambda q: [(c + u * s, v) for u, v in q]; j0 = 3 if first else 1
    cock = W4[to]["R"]["swing"][0][1]; mid = dict(body=[(j0 + 5, (-3 * sg, 13 if first else 11, 3, 2, -B * .9, 9 * sg)), (c - 1, (-3 * sg, 10.5, 3, -2, -B * 1.05, 8 * sg)), (c + s * .5, (0, 4, -3, -28, B * .2, 0)), (c + s + 2, (5 * sg, 4.5, -1, -22, B * 1.25, -12 * sg))], chest=[(j0 + 6, (4, -B * .8, 4)), (c, (-2, -B * .9, 4)), (c + s * .7, (-22, B * .3, 0)), (c + s + 3, (-14, B, -4 * sg))],
        head=[(j0 + 8, (-34, 14 * sg, 16 * sg)), (c + 2, (-30, 10 * sg, 10)), (c + s + 1, (10, -18 * sg, -34 * sg)), (c + s + 7, (-22, 12 * sg, 0))], jaw=[(j0 + 6, 6), (c + s * .6, 44), (c + s + 6, 18)], swing=[(j0 + 4, (cock[0] * .9, 14, .86))] * bool(c > j0 + 9) + at(W4[to]["R"]["swing"]), blade=at(W4[to]["R"]["blade"]))
    return pull(M, name, s0, to, n, mid, [(c + 1, c + s + 3, (9, 2.5, 5), P3["power"][0], "cross")], step, (c - 4, c + 6) if not off else (4, c + 1), (j0, c), (2, c))
def slam3(M, name, s0, n, hold):
    """three pulls, each a storey higher, and the shadow lets go of all of it at once"""
    top = 21 + hold; c = top + 5; sd = 1 if s0 == "a" else -1
    return pull(M, name, s0, "H", n, dict(body=[(6, (2 * sd, 10, 3, -4, -10 * sd, 4)), (9, (2 * sd, 11, 3, -2, -8 * sd, 4)), (14, (0, 17, 5, 8, 4 * sd, -4)), (21, (0, 23, 6, 14, 0, 0)), (top, (0, 24, 6, 16, 0, 0)), (c, (0, .5, -3, -42, 0, 0)), (c + 5, (0, 2.6, -2, -36, 0, 2)), (c + 16, (0, 3, 0, -26, 0, -3))], chest=[(14, (6, 0, 0)), (top, (14, 0, 0)), (c, (-26, 0, 0)), (c + 14, (-20, 0, 4))], head=[(9, (-34, 8 * sd, 10)), (18, (-38, 0, -8)), (top + 1, (-40, 0, 4)), (c + 1, (14, 0, -22)), (c + 9, (-30, 0, 14))], jaw=[(16, 30), (top, 12), (c, 48), (c + 12, 26)],
        swing=[(8, (30, 10, .8)), (15, (24, 50, .9)), (21, (16, 92, .97)), (top, (13, 98, .98)), (top + 2, (8, 40, 1)), (c, (2, -26, 1.03)), (c + 4, (3, -38, 1)), (c + 15, (14, -40, .9))], blade=[(15, (.4, .1, .4, .6)), (21, (.5, 0, .2, .9)), (top, (.4, 0, .1, 1)), (c - 1, (.85, 0, .2, -.6)), (c + 14, (.8, 0, .1, -.6))]), [(c - 3, c + 5, (3, 4, 4), P3["power"][2], "down")], 9.0, (top - 1, c + 2), (3, 11, 18), (4, top), open=(c + 6, n - 8))
def reach3(M, name, s0, n):
    """you stepped back, and the shadow throws him at you like a thing: arm first, the rest hanging behind"""
    c, s = 18, 5; sd = 1 if s0 == "a" else -1
    return pull(M, name, s0, "H", n, dict(body=[(7, (-3, 10, 5, 0, 22, 6)), (c - 1, (-3, 9.5, 6, -4, 27, 6)), (c + s, (2, 5, -8, -34, -18, -8)), (c + s + 9, (2, 5, -5, -28, -14, -6))], chest=[(8, (4, 18, 0)), (c, (4, 22, 0)), (c + s, (-24, -20, 0)), (c + s + 9, (-18, -12, 4))], head=[(10, (-34, 6, 8)), (c + 1, (-30, 6, 8)), (c + s + 2, (18, -6, -24)), (c + s + 10, (-28, 0, 6))], jaw=[(10, 6), (c + s, 44), (c + s + 10, 22)],
        swing=[(8, (104, -12, .64)), (c - 1, (100, -16, .56)), (c + 2, (40, -20, .85)), (c + s, (-4, -18, 1.04)), (c + s + 6, (-4, -20, 1.02)), (c + s + 14, (16, -36, .86))], blade=[(9, (.3, -.3, 0, -.6)), (c, (.2, -.1, 0, -1)), (c + s, (.4, .05, -.02, -1)), (c + s + 7, (.4, .05, -.02, -1)), (c + s + 14, (.4, .1, .2, -.9))]), [(c + 1, c + s + 4, (2.5, 2.5, 6), P3["power"][3], "far")], P3["far"], (c - 2, c + s + 1), (4, 13, c), (5, c), open=(c + s + 5, n - 9))
def slack(M, name, s0, n):
    """the threads go slack. He folds, swings out, and hangs there"""
    sd = 1 if s0 == "a" else -1
    return pull(M, name, s0, "H", n, dict(body=[(8, (4 * sd, .5, 2, -22, -20 * sd, -12 * sd)), (15, (-2 * sd, 2, 2, -17, 8 * sd, 7 * sd)), (22, (1 * sd, 4, 1, -14, -5 * sd, -5 * sd))], head=[(8, (-36, 10 * sd, 20)), (16, (-30, -14 * sd, -18)), (24, (-22, 4, 4))], jaw=[(8, 32), (20, 18)], swing=[(9, (20 if sd > 0 else 60, -56, .9)), (17, (44, -52, .86))]), jerks=(n - 9,), open=(2, n - 6))
def scuttle(M, n=32, sp=44.0):
    """six stilts, two sets of three. While a set stands it does not move on the floor by a hair; while it flies it goes over in one snap. He is late in everything"""
    from phases import Shade
    Sh = M.shade = getattr(M, "shade", None) or Shade(M); T = n / FPS; duty = .60; run = sp * T * duty; base = [q * V(1.15, 1, .75) for q in Sh.feet[:6]]; SET = (0, .5, .5, 0, .5, 0); base = [V(p[0] + (4 if p[0] > 0 else -4), 0, p[2]) for p in base]
    def foot(k, i):
        u = (i / n - SET[k]) % 1
        if u < duty: return base[k] + V(0, 0, -run / 2 + run * u / duty)
        v = (u - duty) / (1 - duty); m = mj(v, .08, .92); return base[k] + V(3 * math.sin(math.pi * m) * (1 if base[k][0] > 0 else -1), 11 * math.sin(math.pi * m) ** .8, run / 2 - run * m)
    w = lambda i: 2 * math.pi * i / n; b2 = lambda i, d=0: math.sin(2 * w(i) - d)
    A = Act(M, n, True, soft=.9, body=[(i, (2.6 * math.sin(w(i) - .6), 14.5 + 1.9 * b2(i, .4), 3 + 1.4 * b2(i, 1.6), -25 + 5 * b2(i, 1.2), 7 * math.sin(w(i) - .9), 8 * math.sin(w(i) - .5))) for i in range(n)], chest=[(i, (-12 + 6 * b2(i, 1.9), -8 * math.sin(w(i) - 1.4), -5 * math.sin(w(i) - 1.1))) for i in range(n)], head=[(i, (-12 + 9 * b2(i, 2.6), 9 * math.sin(w(i) - 2), -10 + 12 * math.sin(w(i) - 1.8))) for i in range(n)], jaw=[(i, 20 + 11 * b2(i, 2.9)) for i in range(n)], breath=.3, look=(0, 12, -100),
        R=dict(swing=[(i, (66 + 7 * math.sin(w(i) - 1.6), -50 + 6 * b2(i, 2.2), .88)) for i in range(n)], blade=[(0, (-.1, -.18, -.36, 1.0))]))
    A.feet = lambda P, i: (P.limb(("thighL", "shinL"), P.at("hips", M.S["thighL"]["head"]) + V(2.5 + 2 * math.sin(w(i) - 2), -16.5, 8 + 4 * b2(i, 2.8)), (.2, .1, -1)), P.aim("metaL", V(.05, -.8, .6 + .3 * b2(i, 3.3)), V(0, 0, -1)), P.world("footL", rx(-70 + 12 * b2(i, 3.6))))
    F = A.run()
    def shades(i):
        f0 = Sh.feet; Sh.feet = [foot(k, i) for k in range(6)] + f0[6:]; T_ = Sh.at(F[i], i / FPS); Sh.feet = f0; A_, p = T_["pool"]; T_["pool"] = (A_ @ np.diag((.74, 1, .74)), p); return T_
    return done(M, F, "scuttle", loop=True, speed=sp, shades=shades, more=lambda i: [(Sh.B.quads, shades(i))], events=[dict(frame=f, what="jerk", at="stilts") for f in (0, n // 2)])
STRINGS3 = dict(open_a=lambda M: cutting(M, "open_a", "H", "a", 34, 19, 9, True), open_b=lambda M: cutting(M, "open_b", "H", "b", 38, 23, 9, True), off_a=lambda M: cutting(M, "off_a", "H", "a", 34, 19, -30, True, True), off_b=lambda M: cutting(M, "off_b", "H", "b", 36, 21, -22, True, True),
    a_b=lambda M: cutting(M, "a_b", "a", "b", 22, 8, 13, False), b_a=lambda M: cutting(M, "b_a", "b", "a", 31, 17, 13, False), slam_a=lambda M: slam3(M, "slam_a", "a", 62, 3), slam_b=lambda M: slam3(M, "slam_b", "b", 62, 3), slam_a_late=lambda M: slam3(M, "slam_a_late", "a", 74, 15), slam_b_late=lambda M: slam3(M, "slam_b_late", "b", 74, 15),
    reach_a=lambda M: reach3(M, "reach_a", "a", 56), reach_b=lambda M: reach3(M, "reach_b", "b", 56), back_a=lambda M: slack(M, "back_a", "a", 34), back_b=lambda M: slack(M, "back_b", "b", 34))
if __name__ == "__main__":
    import engine
    M = engine.cast(3, True); M.phase = 3; stance(3)
    for k, fn in {**STRINGS3, "scuttle": scuttle}.items():
        if sys.argv[1:] and k not in sys.argv[1:]: continue
        F, x = fn(M); check(M, F, x); m = len(F); look(M, F, x, out=f"{k}3", frames=[round(j * (m - 1) / 11) for j in range(12)], cols=6, W=330, H=260, sc=2.1, at=(0, 36, -22), yaw=115)
