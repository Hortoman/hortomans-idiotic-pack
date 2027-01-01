"""Roar and grab (his words, 2027-01-01, 08:23): the mouth opens 70 degrees, very uncanny; a grab that stabs you with the scythe; if you are low enough he just swallows you. He is the most blindly violent boss so far and destroys himself in his will to flatten: every blow here carries his whole weight and hurts him too.
A doll (bone prey) stands for the player on the page; in the game that bone is only the place where the player hangs."""
from naked import *
PREY = ("prey",); WIDE = 63.; AWAY = V(0, -400., 0); ONB = V(8.6, 2.2, 30.)                          # the jaw is drawn 7 degrees open, so 63 more are 70; where on the blade you hang
def doll(S, B):
    S.add("prey", "root", (0, 16, 60), (0, 32, 60)); flat = lambda *c: paint_(lambda q: (np.ones(q.P.shape) * np.array(c, float) * (1 + .10 * (vn(P_(q), 1.0, 901) - .5))[..., None], 0 * q.u, .2 + 0 * q.u), 1.2, .05); P_ = lambda q: np.floor(q.P)
    box = lambda x, y0, y1, w, d, c: B.loft("prey", [V(x, y0, 60), V(x, y0 + .05, 60), V(x, y1 - .05, 60), V(x, y1, 60)][::3], [w, w], flat(*c), [d, d], sides=4, F=(0, 0, -1), solid=False)
    box(0, 24, 32, 8, 8, (178, 126, 98)); box(0, 12, 24, 8, 4, (38, 128, 128)); box(6, 12, 24, 4, 4, (178, 126, 98)); box(-6, 12, 24, 4, 4, (178, 126, 98)); box(0, 0, 12, 8, 4, (54, 52, 128))
FOLD = (-37, 15, -13)
def roar(keyed, S):
    """what held his mouth is gone: he rears up, it opens, and it does not stop opening. He shakes with it until he falls back on his knuckles"""
    sh = [(.95 + .07 * i, (20 + 3 * (i % 2), 3.2 * (-1) ** i, 5. * (-1) ** i)) for i in range(18)]; jw = [(1.0 + .09 * i, WIDE - 5 * (i % 2)) for i in range(13)]
    return keyed(S, 3.0, dict(pitch=[(0, 0), (.45, -4), (.90, 9), (2.1, 8), (2.45, -3), (3.0, 0)], y=[(0, 0), (.45, -3), (.9, .5), (2.1, .5), (2.45, -2), (3.0, 0)], z=[(0, 0), (.45, 5), (.9, -3), (2.1, -4), (3.0, 0)], neck=[(0, (0, 0, 0)), (.45, (4, 0, 0)), (.88, (20, 0, 0))] + sh + [(2.45, (5, 0, 0)), (3.0, (0, 0, 0))], head=[(0, (0, 0, 0)), (.45, (-10, 0, 0)), (.9, (10, 0, 0)), (2.1, (10, 0, 0)), (2.45, (-6, 0, 0)), (3.0, (0, 0, 0))],
        jaw=[(0, 0), (.45, -4), (.72, 30), (.92, WIDE)] + jw + [(2.25, 40), (2.45, 6), (3.0, 0)], maskjaw=[(0, 0), (.45, 0), (.6, 14), (2.5, 14), (2.9, 0), (3.0, 0)], tongue=[(0, 0), (.9, .10), (1.5, .22), (2.1, .10), (2.4, 0), (3.0, 0)], tailup=[(0, 0), (.45, 8), (.95, -26), (2.1, -24), (3.0, 0)]))
HIT, UP_ = .56, 1.30
def start(a, b, c):
    """the same first half for both: he throws himself behind the blade, chin on the ground, and lifts you up on it"""
    hand = [(0, WRIST), (.18, (23, 20, -12)), (.38, (27, 36, -4)), (HIT, (9, 17, -62)), (.84, (9, 15, -61)), (1.08, (13, 22, -62)), (UP_, (17, 28, -62))] + a; blade = [(0, FOLD), (.18, (-80, 10, -8)), (.38, (-138, 4, 0)), (HIT, (-184, 22, 0)), (.84, (-181, 22, 0)), (1.08, (-158, 26, 6)), (UP_, (-142, 28, 10))] + b
    K = dict(z=[(0, 0), (.38, 8), (HIT, -13), (.84, -12), (UP_, -5)], y=[(0, 0), (.38, -1), (HIT, -5), (.84, -5), (UP_, 0)], pitch=[(0, 0), (.38, 9), (HIT, -9), (.84, -8), (UP_, 4)], roll=[(0, 0), (.38, -5), (HIT, 7), (.84, 6), (UP_, -3)], neck=[(0, (0, 0, 0)), (.38, (10, 8, 0)), (HIT, (17, -12, 0)), (.84, (16, -12, 0)), (1.0, (13, -6, 0)), (UP_, (16, 10, 0))], head=[(0, (0, 0, 0)), (.38, (8, 0, -10)), (HIT, (0, 0, 8)), (UP_, (8, 6, -8))], jaw=[(0, 0), (.38, 22), (HIT, 8), (.84, 12), (UP_, 20)], maskjaw=[(0, 0), (.2, 12), (UP_, 14)], tailup=[(0, 0), (.38, -14), (HIT, 10), (UP_, 0)])
    K = {k: v + c.get(k, []) for k, v in K.items()}; K.update({k: v for k, v in c.items() if k not in K}); K["hand_l"], K["blade_l"] = hand, blade; return K
def skewer(keyed, S):
    """you live: he whips you off the blade so hard that he falls after it"""
    return keyed(S, 2.6, start([(1.50, (27, 42, -24)), (1.68, (8, 24, -60)), (1.95, (4, 13, -54)), (2.3, (14, 14, -26)), (2.6, WRIST)], [(1.50, (-96, 10, -14)), (1.68, (-178, 34, 0)), (1.95, (-182, 40, 0)), (2.3, (-110, 10, -8)), (2.6, FOLD)], dict(z=[(1.50, 7), (1.68, -14), (1.95, -12), (2.6, 0)], y=[(1.5, 1), (1.68, -4), (1.95, -5), (2.6, 0)], pitch=[(1.50, 12), (1.68, -9), (1.95, -8), (2.6, 0)], roll=[(1.5, -8), (1.68, 10), (2.0, 6), (2.6, 0)], neck=[(1.5, (18, 14, 0)), (1.68, (25, -16, 0)), (2.0, (23, -10, 0)), (2.3, (11, -4, 0)), (2.6, (0, 0, 0))], head=[(1.5, (10, 0, -12)), (1.68, (0, 0, 10)), (2.6, (0, 0, 0))], jaw=[(1.5, 34), (1.68, 45), (2.0, 20), (2.6, 0)], maskjaw=[(2.2, 12), (2.6, 0)], tailup=[(1.5, -16), (1.68, 12), (2.6, 0)])))
SNAP, GULP = 2.02, 2.20
def devour(keyed, S):
    """you do not: the mouth goes past everything a mouth should do, and shuts over you and over his own blade"""
    return keyed(S, 3.8, start([(1.70, (16, 30, -64)), (SNAP, (16, 30, -60)), (GULP, (24, 28, -46)), (2.7, (24, 16, -24)), (3.2, WRIST), (3.8, WRIST)], [(1.70, (-140, 30, 12)), (SNAP, (-138, 30, 12)), (GULP, (-100, 14, 8)), (2.7, (-70, 14, -10)), (3.2, FOLD), (3.8, FOLD)], dict(z=[(1.70, 2), (1.9, 3), (SNAP, -7), (GULP, -5), (2.7, 0), (3.8, 0)], y=[(1.7, 1), (SNAP, 1), (2.7, 0), (3.8, 0)], pitch=[(1.70, 10), (1.9, 11), (SNAP, 7), (GULP, 9), (2.7, 6), (3.8, 0)], roll=[(1.7, -2), (GULP, 4), (2.7, 0), (3.8, 0)], neck=[(1.70, (10, 6, 0)), (1.9, (8, 6, 0)), (SNAP, (22, 4, 0)), (GULP, (26, 0, 0)), (2.45, (34, 0, 0)), (2.62, (28, 0, 0)), (2.80, (36, 0, 0)), (3.0, (28, 0, 0)), (3.4, (4, 0, 0)), (3.8, (0, 0, 0))], head=[(1.70, (14, 4, -6)), (1.9, (16, 4, -4)), (SNAP, (16, 2, 0)), (2.45, (18, 0, 0)), (2.9, (16, 0, 0)), (3.4, (0, 0, 8)), (3.8, (0, 0, 0))], jaw=[(1.55, 48), (1.72, WIDE), (1.92, WIDE), (SNAP, 24), (2.08, 2), (2.3, 9), (2.45, 1), (2.62, 11), (2.80, 0), (3.05, 8), (3.4, -4), (3.8, 0)], maskjaw=[(3.2, 12), (3.7, 0), (3.8, 0)], tongue=[(0, 0), (1.5, 0), (1.72, .18), (1.9, .12), (2.0, 0), (3.8, 0)], tailup=[(1.7, -20), (SNAP, 6), (2.6, -6), (3.8, 0)])))
def carry(S, M):
    """where you are in all of it"""
    if "prey" not in S.names(): return M
    from scipy.spatial.transform import Rotation as Rot
    c0 = S["prey"]["head"]; on = lambda P: P.R["scythe_l"] @ (WRIST + ONB - S["scythe_l"]["head"]) + P.H["scythe_l"]
    for k, (F, sec, _) in M.items():
        n = len(F); T = [i * sec / (n - 1) for i in range(n)]
        if k not in ("skewer", "devour"):
            for P in F: P.R["prey"], P.H["prey"] = np.eye(3), AWAY
            continue
        hit = next(i for i, t in enumerate(T) if t >= HIT - 1e-6); G = on(F[hit]); G0 = V(G[0], 16., G[2]); vel = None; last = None
        for i, (t, P) in enumerate(zip(T, F)):
            limp = sm(np.array(t), HIT, HIT + .35); sway = 10 * math.sin(t * 9) * float(limp); R = rx(float(limp) * 24 + sway) @ rz(float(limp) * 14 + .6 * sway); a = on(P)
            if t < HIT: p, R = G0, np.eye(3)
            elif k == "skewer" and t > 1.66:
                if vel is None: vel = V(-4, 9, -15); last = on(F[i - 1])
                last = last + vel; vel = vel - V(0, .62, 0); last[1] = max(last[1], 5); vel = vel * ((.7, 0, .7) if last[1] <= 5 else 1); p = last; R = rx(-t * 700) if last[1] > 5 else rx(-90)
                if t > 2.45: p = AWAY
            elif k == "devour" and t > 1.90:
                w = float(sm(np.array(t), 1.90, SNAP + .02)); w2 = float(sm(np.array(t), SNAP, GULP + .15)); m = P.at("head", HEAD_AT(0, -3.0, -17)); g = P.at("head", HEAD_AT(0, -2.5, -2)); p = a * (1 - w) + (m * (1 - w2) + g * w2) * w; R = R @ rx(-70 * w2)
                if t > SNAP + .07: p = AWAY
            else: p = a
            P.R["prey"], P.H["prey"] = R, p
    return M
