"""A SECOND GAIT FOR EVERY BODY THAT WALKS: one for near you, one for getting to you. What his limbs are busy with decides how many he walks on.
    prowl(M)   phase 4: on THREE. The left hand carries, both legs swing past it one after the other, the sword is held out behind, its point just off the floor
    lope(M)    phase 1: on three too, the other way round: the long right arm is the crutch, the left one hangs from him as if it hurt
    creep(M)   phase 2, near: all fours, slow, belly low, the head nailed to you; one limb at a time like a cat
Three limbs, from apes that really do it (white-handed gibbon, Vereecke and others 2006): a hand down, both legs swing over it and land in turn, at most three on the ground at once, trunk well forward, on the knuckles.
python3 prowl.py [name ...] -> /tmp/moves"""
from gaits import *
import curve as CV
UP, FT, PEEL = dict(prowl=5.0, lope=5.0, creep=4.5), dict(prowl=5, lope=5, creep=5), dict(prowl=(26, 6), lope=(26, 6), creep=(24, 6))
def paws(M, g, tilt=(7, -14)):
    def paw(q):
        def at(i):
            p, down, x, _ = g.foot("hand" + q, i / FPS); tl = -24 + 46 * x if down else 22 - 46 * mj(x, .05, 1) + 44 * math.sin(math.pi * x ** .8) ** 2; Q = ry(tilt[0] if q == "R" else tilt[1]) @ rx(-tl); al, bk = Q @ V(0, -1, 0), Q @ V(0, 0, -1); R = np.stack((np.cross(bk, al), al, bk), 1) @ M.hand0[q].T; return p + (0, .95 * HS * .75, 0) - R @ M.knuckle[q], al, bk
        return at
    return paw
def legs(M, g, yaw=(14, -15), peel=40, lift=14):
    def feet(P, i):
        for q, yw in zip("RL", yaw): p, down, x, _ = g.foot("foot" + q, i / FPS); M.leg(P, q, p, peel * mj(x, .45, 1) if down else peel * (1 - mj(x, 0, .9)) + lift * math.sin(math.pi * x) ** 2, yw, -10 - 10 * x if down else -20 + 10 * mj(x))
    return feet
def three(M, name, q, n, sp, high, hand, fR, fL, body, chest, head, jaw, arm, **k):
    """q: the hand that carries. Beats of one stride: hand, one leg past it, the other leg, a moment on both legs while the hand flies forward"""
    g = Glide(sp, n / FPS, **{"hand" + q: [hand]}, footR=[fR], footL=[fL]); g = CV.bent(g); o = "L" if q == "R" else "R"; f = lambda a: a * n; A = Act(M, n, True, soft=2.0, body=[(f(a), (v[0], v[1] + high, *v[2:])) for a, v in body], chest=[(f(a), v) for a, v in chest], head=[(f(a), v) for a, v in head], jaw=[(f(a), v) for a, v in jaw], breath=.3, look=(0, 18, -110), clavmax=34,
        **{q: dict(fingers=[(0, "knuckles"), (f(.44), "knuckles"), (f(.66), "claw"), (f(.90), "knuckles")], hold=[(-5, 999, 1, 0, paws(M, g)(q))]), o: {c: [(f(a), v) for a, v in w] for c, w in arm.items()}}, **k)
    CV.bank(A); A.feet = legs(M, g, peel=PEEL[name][0], lift=PEEL[name][1]); A.k["carried"] = carried(g, n); F = A.run(); return done(M, F, name, loop=True, speed=sp)
def prowl(M, n=26):
    T = n / FPS; return three(M, "prowl", "L", n, 54.0, UP["prowl"], (0, .44 * T, (13, 0, -36), 12), (.40 * T, .78 * T, (-10, 1.9, -17), FT["prowl"]), (.62 * T, 1.0 * T, (9, 1.9, -15), FT["prowl"]),
        [(0, (3, 1.6, 3, -30, -11, 6)), (.14, (4.5, .4, 4, -33, -4, 7)), (.34, (4, 4.2, 6, -29, 8, 3)), (.50, (0, 4.4, 5, -25, 12, -3)), (.68, (-3, 2.0, 4, -22, 4, -5)), (.86, (-1, 4.4, 2, -23, -8, 0))], [(0, (-10, -9, 5)), (.20, (-3, -2, 7)), (.45, (7, 9, 0)), (.72, (3, 7, -4)), (.90, (-8, -6, 0))], [(0, (2, 0, 2)), (.30, (-2, 0, 0)), (.60, (2, 0, -3))], [(0, 12), (.3, 5), (.62, 20)],
        dict(swing=[(0, (128, -34, .92)), (.25, (120, -40, .90)), (.52, (112, -32, .93)), (.78, (124, -30, .94))], blade=[(0, (.35, -.12, -.20, 1)), (.5, (.35, -.18, -.10, 1))]))
def lope(M, n=32):
    T = n / FPS; return three(M, "lope", "R", n, 40.0, UP["lope"], (0, .48 * T, (-16, 0, -41), 15), (.60 * T, 1.02 * T, (-10, 1.9, -14), FT["lope"]), (.40 * T, .84 * T, (8, 1.9, -18), FT["lope"]),
        [(0, (-3, 4.5, 3, -36, 10, -6)), (.14, (-5, 2.4, 4, -40, 3, -8)), (.34, (-4.5, 6.4, 7, -33, -7, -4)), (.52, (0, 6.2, 6, -28, -11, 3)), (.70, (3, 3.2, 4, -26, -3, 6)), (.88, (0, 6, 3, -28, 8, 0))], [(0, (-12, 9, -5)), (.20, (-2, 2, -9)), (.45, (8, -8, 0)), (.72, (3, -7, 5)), (.90, (-10, 6, 0))], [(0, (8, 0, -14)), (.18, (14, -8, 6)), (.42, (0, 4, -20)), (.75, (6, 0, -8))], [(0, 24), (.2, 38), (.5, 10), (.8, 18)],
        dict(swing=[(0, (62, -52, .56)), (.18, (54, -60, .60)), (.5, (70, -46, .52)), (.8, (58, -54, .56))], palm=[(0, (-.2, -.4, 1))], flex=[(0, 40)], fingers=[(0, "limp"), (.3, "claw"), (.55, "limp")]))
def creep(M, n=60):
    T = n / FPS; sp = 24.0; d = .70; z = lambda x, y, m: (x, y, m - sp * d * T / 2); on = lambda a: (a * T, (a + d) * T)
    g = Glide(sp, T, footL=[(*on(0), z(9, 1.9, 0), FT["creep"])], handL=[(*on(.23), z(15, 0, -32), 9)], footR=[(*on(.5), z(-11, 1.9, 1), FT["creep"])], handR=[(*on(.73), z(-17, 0, -33), 10)]); g = CV.bent(g); f = lambda a: a * n
    A = Act(M, n, True, soft=3.0, body=[(f(a), (v[0], v[1] + UP["creep"], *v[2:])) for a, v in ((0, (-2.5, 1.2, 4, -33, 6, -3)), (.23, (-3, .4, 5, -35, 0, -4)), (.5, (2.5, 1.2, 4, -33, -6, 3)), (.73, (3, .4, 5, -35, 0, 4)))], chest=[(f(a), v) for a, v in ((0, (-2, 8, 4)), (.23, (-6, 9, 6)), (.5, (-2, -8, -4)), (.73, (-6, -9, -6)))], head=[(0, (2, 0, -6)), (f(.40), (4, 0, -7)), (f(.62), (4, 3, 12)), (f(.80), (2, 0, -6))], jaw=[(0, 6), (f(.3), 14), (f(.62), 4), (f(.8), 10)], twitch=[(f(.58), .8)], breath=.4, look=(0, 14, -120), clavmax=34,
        R=dict(fingers=[(0, "knuckles"), (f(.6), "claw"), (f(.74), "knuckles")], hold=[(-5, 999, 1, 0, paws(M, g)("R"))]), L=dict(fingers=[(0, "claw"), (f(.24), "knuckles")], hold=[(-5, 999, 1, 0, paws(M, g)("L"))]))
    CV.bank(A); A.feet = legs(M, g, peel=PEEL["creep"][0], lift=PEEL["creep"][1]); A.k["carried"] = carried(g, n); return done(M, A.run(), "creep", loop=True, speed=sp)
RUN = {1: dict(lope=lope), 2: dict(creep=creep), 4: dict(prowl=prowl)}
if __name__ == "__main__":
    import engine
    for ph, d in RUN.items():
        todo = {k: v for k, v in d.items() if not sys.argv[1:] or k in sys.argv[1:]}
        if not todo: continue
        M = engine.cast(ph, True); M.phase = ph; stance(ph)
        for k, fn in todo.items(): F, x = fn(M); check(M, F, x); m = len(F); look(M, F, x, out=k, frames=[round(j * m / 12) for j in range(12)], cols=6, W=330, H=260, sc=2.3, at=(0, 34, -14), yaw=115)
