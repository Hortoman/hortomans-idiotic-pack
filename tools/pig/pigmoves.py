"""The pig moves. Feet first (ik.py), then the trunk, then a head with a will of its own. `hug` is his picture: upright against a chest, chin over a shoulder, eyes going shut."""
from pig import *
import bedrock, json
FPS = 20
S1 = lambda u, f=0.: math.sin(2 * math.pi * (u + f))
def pulse(t, a, b, r=.12): return float(sm(np.array(t), a, a + r) * sm(np.array(t), b + r, b))
class Pig:
    def __init__(s, k, S): s.k, s.S = k, S; s.home = {n: S[n + "3"]["head"].copy() for n in LEG}
    def pose(s, y=0., z=0., pitch=0., roll=0., yaw=0., feet={}, hoof={}, head=(0, 0, 0), jaw=0., ears=(0, 0), droop=0., lids=0., tail=0., sway=0.):
        """feet: where the ankles are, moved from home; head: nose up, turned to its left, tilted; ears: each forward; lids 0 open, 1 shut"""
        P = Pose(s.S); P.root("body", ry(yaw) @ rx(pitch) @ rz(roll), s.S["body"]["head"] + V(0, y, z))
        for n in LEG:
            t = s.home[n] + V(*feet.get(n, (0, 0, 0))); P.limb((n, n + "2"), t, P.R["body"] @ V(0, 0, 1 if n[0] == "F" else -1)); P.world(n + "3", rx(-hoof.get(n, 0.)))
        P.turn("head", ry(head[1]) @ rx(head[0]) @ rz(head[2])); P.turn("jaw", rx(-jaw))
        for m, i, sg in (("L", 0, 1), ("R", 1, -1)):
            P.turn("ear" + m, ry(sg * ears[i]) @ rz(-sg * droop)); P.turn("lid" + m); q = min(1, max(0, lids)); P.H["lid" + m] = P.H["lid" + m] + P.R["head"] @ V(0, .9 * (1 - q) * (q > .02), -2.0 * min(1, q * 3))
            if s.k["wattle"]: P.turn("wattle" + m, rx(-sway * 1.0) @ rz(sway * .5) @ rx(-head[0] * .7 - pitch * .8))
        for i in range(3): P.turn(f"tail{i}", ry(tail * (1 + .4 * i)) @ rx(sway * .3))
        return P
    def loop(s, sec, f): n = round(sec * FPS); return [f(i / n) for i in range(n)], sec, True
    def once(s, sec, f): n = round(sec * FPS) + 1; return [f(i / (n - 1) * sec) for i in range(n)], sec, False
    def go(s, sec, stride, duty, phase, lift, bob, nod, pitch=0., jaw=0., ear=0.):
        L = stride * duty / 2; G = Gait(stride, **{n: dict_(s.home[n], phase[n], duty, L, lift) for n in LEG})
        def f(u):
            feet, hoof = {}, {}
            for n in LEG: p, down, x = G.foot(n, u); feet[n] = p - s.home[n]; hoof[n] = (-24 * max(0., x - .72) / .28 if down else -24 * (1 - x) ** 2 + 26 * math.sin(math.pi * x) * (1 - x) + 10 * x * x * (1 - x) * 2)
            return s.pose(y=bob * S1(2 * u, .1) - .5, pitch=pitch + 1.2 * S1(2 * u, .3), roll=1.8 * S1(u, .05), yaw=1.2 * S1(u, .2), feet=feet, hoof=hoof, head=(nod * S1(2 * u, .55) - pitch, 2.0 * S1(u, .7), 1.2 * S1(u, .45)), jaw=jaw, ears=(ear + 7 * S1(2 * u, .6), ear + 7 * S1(2 * u, .65)), tail=14 * S1(u, .3), sway=10 * S1(2 * u, .7))
        return s.loop(sec, f)
def dict_(m, p, d, l, h):
    from ik import Limb
    return Limb(m, p, d, l, h)
def moves(k, S):
    g = Pig(k, S); w = k["wild"]
    def idle(u):
        t = u * 6; sn = pulse(t, 3.2, 4.5); look_ = pulse(t, .7, 2.3, .25); return g.pose(y=.22 * S1(3 * u) - .35, roll=.6 * S1(u), head=(1.2 * S1(3 * u, .2) + 7 * sn + 1.6 * sn * S1(t * 3.5), 17 * look_ - 12 * pulse(t, 4.9, 5.5, .2), 7 * look_), jaw=1.2 * sn * (1 + S1(t * 3.5)), ears=(20 * pulse(t, 1.1, 1.16, .08) + 20 * pulse(t, 1.4, 1.46, .08), 22 * pulse(t, 3.6, 3.66, .08)), lids=max(pulse(t, .6, .66, .07), pulse(t, 2.7, 2.76, .07), pulse(t, 4.8, 4.86, .07)), tail=18 * S1(u * 6) * (.3 + .7 * pulse(t, 2.2, 4.2, .3)), sway=3 * S1(3 * u, .3))
    def root(u):
        t = u * 3; push = S1(u * 3); return g.pose(y=-2.2, pitch=-9 - .8 * push, z=-.5 * push, head=(-33 + 7 * push, 9 * S1(u), 5 * S1(u, .2)), jaw=4 + 4 * S1(u * 6), ears=(-8 + 5 * S1(3 * u), -8 + 5 * S1(3 * u, .1)), lids=.0 + pulse(t, 1.4, 1.5, .07), tail=22 * S1(u * 3), sway=12 * S1(3 * u, .2))
    def hug(u):
        t = u * 6; b = S1(2 * u); up = {"FL": (-1.0, 11.5, -15 + .3 * b), "FR": (1.0, 11.5, -15 + .3 * b), "HL": (0, 4.0 + .5 * S1(u), -9), "HR": (0, 4.0 - .5 * S1(u), -9)}
        R = rx(72); c = S["body"]["head"]; q = {n: tuple(R @ (g.home[n] + V(0, 1.6, (2.6 if n[0] == "F" else 4.2) + .5 * S1(u, .2 * (n[1] == "L"))) - c) + c + V(0, 6, 0) - g.home[n]) for n in LEG}
        P = g.pose(y=6 + .25 * b, pitch=72 + .7 * b, feet=q, hoof={n: -72 - 22 for n in LEG}, head=(-66 + 1.5 * b, 5, 9 + 1.5 * S1(u)), jaw=0, ears=(-6, -6 + 24 * pulse(t, 2.0, 2.06, .08)), droop=10, lids=(.55 if t < 1.6 else .55 + .45 * pulse(t, 1.9, 4.9, .5)), tail=12 * S1(u * 3), sway=3 * b); return P
    def oink(t):
        a = pulse(t, .15, .32, .07) + pulse(t, .55, .95, .08); return g.pose(y=-.3 + .5 * a, pitch=1.5 * a, head=(10 * a, 0, 3 * a), jaw=(13 + 3 * S1(t * 9)) * a, ears=(-14 * a, -14 * a), lids=.0, tail=25 * a * S1(t * 4), sway=6 * a)
    def attack(t):                                                             # gore: down, then a hook upwards; the blow lands at .30 s
        d = pulse(t, .0, .16, .1); h = float(sm(np.array(t), .22, .32) * sm(np.array(t), .75, .42)); return g.pose(y=-1.4 * d - .3 * h, z=1.2 * d - 2.0 * h, pitch=-5 * d + 5 * h, head=(-20 * d + 27 * h, 4 * d - 14 * h, -12 * h), jaw=9 * h, ears=(-16 * (d + h), -16 * (d + h)), tail=10 * h)
    walk = g.go(1.0, 17, .64, dict(HL=.0, FL=.25, HR=.5, FR=.75), 2.4, .35, 2.2); trot = g.go(.5, 21, .46, dict(HL=.0, FR=.03, HR=.5, FL=.53), 4.2, .9, 2.0, 1.5, 2, -6)
    return dict(idle=g.loop(6, idle), walk=walk, run=trot, root=g.loop(3, root), hug=g.loop(6, hug), oink=g.once(1.3, oink), attack=g.once(.8, attack))
def write(kinds):
    for x in kinds:
        k, S, B = build(x); n = B.prune(); m = moves(k, S); out = HERE / "out" / k["name"]; bedrock.SQUEEZE = .74; size = bedrock.write(out, k["name"], S, B, m); print(x, "faces", len(B.quads), "buried", n, "sheet", size, "misread", bedrock.check(out, k["name"], S, B, m), "missed", {q: round(max(max(p.miss.values()) for p in v[0]), 2) for q, v in m.items()})
