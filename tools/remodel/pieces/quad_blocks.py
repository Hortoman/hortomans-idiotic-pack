"""The smallest animal that uses quad.py: a beast of plain boxes, one walk and one rest. Copy it as quad_<animal>.py and change the numbers.

    python quad_blocks.py <out.webp>       a film of the two, and the check of quad_check.py over them
What an animal has to bring: `rig` (which bones are thigh, shin, foot, neck, tail) and one function a clip. Blocks a stride and seconds first; everything else has a middle value in quad.BODY and quad.FOOT."""
import math, sys
from hair import *                                       # sets the path to paint.py and kit.py
from kit import M, Z, r, bar, solid
import quad as Q
from quad import pulse, blink
sin = lambda u: math.sin(2 * math.pi * u)
def beast():
    m = M("blocks"); C = solid(150, 116, 84); D_ = solid(112, 84, 62); E = solid(40, 28, 24)
    m.bone("body", None, (0, 26, 0), []); m.bone("chest", "body", (0, 26, -8), [bar(-8, 8, 18, 36, -20, 0, C)]); m.bone("loins", "body", (0, 26, 8), [bar(-7.5, 7.5, 18, 35, 0, 18, C)])
    m.bone("neck", "chest", (0, 30, -18), [bar(-4, 4, 25, 36, -27, -16, C)]); m.bone("head", "neck", (0, 32, -26), [bar(-5, 5, 27, 37, -38, -25, C), bar(-5.3, 5.3, 32.5, 34.5, -34, -32, E)]); m.bone("jaw", "head", (0, 28, -28), [bar(-4, 4, 25, 27, -37, -27, D_)])
    for i in range(3): m.bone(f"tail{i}", f"tail{i - 1}" if i else "loins", (0, 31 - 2 * i, 17 + 8 * i), [bar(-2.6 + .6 * i, 2.6 - .6 * i, 28 - 2 * i, 33 - 2.6 * i, 16 + 8 * i, 26 + 8 * i, D_)])
    for n, z, up, bend in (("F", -13, "chest", 1), ("H", 12, "loins", -1)):
        for s, k in (("L", 1), ("R", -1)):
            b = lambda y0, y1, a, w: bar(k * 6 - w, k * 6 + w, y0, y1, z + a[0], z + a[1], C); m.bone(n + s, up, (k * 6, 26, z), [b(13, 27, (-4, 4), 3)]); m.bone(n + s + "2", n + s, (k * 6, 14, z - bend * -1), [b(3, 15, (-3, 3), 2.4)]); m.bone(n + s + "3", n + s + "2", (k * 6, 3.5, z), [b(0, 4, (-6, 3), 3.2)])
    return m
def rig(): return Q.Rig(beast(), {n: dict(bones=(n, n + "2", n + "3"), least=16.) for n in ("FL", "FR", "HL", "HR")}, front="chest", hind="loins", tail=("tail0", "tail1", "tail2"), stand={"tail0": r(12)})
def walk(g):
    sec, blocks = 1.1, 1.0
    pose = lambda t: {"head": r(-2 * math.cos(4 * math.pi * (t / sec - .3))), "jaw": r(-1.5 + 1.5 * sin(t / sec))}          # the head answers the feet a little late, and little
    return Q.clip(g, "walk", Q.run(g, sec, 56, blocks, .64, B=dict(low=2., bob=.9, roll=3.), S=dict(up=2.4, peel=18, fold=22), pose=pose), sec, step=blocks, travel=lambda t: blocks * g.unit * t / sec)
def idle(g):
    sec = 6.; feet = Q.standing(g, [("FL", 2.2, 2.65, 0, 0), ("HR", 4.4, 4.9, 0, 0)])          # breath, weight from side to side, a foot lifted now and then
    body = lambda t: dict(y=.4 * sin(t / 3), x=1.4 * sin(t / sec + .1), roll=1.2 * sin(t / sec + .1))
    pose = lambda t: {"head": r(4 * pulse(t, 1.2, 2.4), 14 * pulse(t, 1., 2.5) - 11 * pulse(t, 3.9, 5.), 3 * pulse(t, 1.1, 2.4)), "tail0": r(0, 5 * sin(t / 3)), "tail1": r(0, 6 * sin(t / 3 - .12)), "tail2": r(0, 7 * sin(t / 3 - .24))}
    return Q.clip(g, "idle", Q.move(g, 90, sec, feet, dict(low=1.4, roll=0., drop=1., twist=0., bob=0., lean=0.), dict(up=1.5, peel=8, fold=10, land=2), body=body, pose=pose), sec)
def clips(g, *only): return {f.__name__: f(g) for f in (walk, idle) if not only or f.__name__ in only}
if __name__ == "__main__":
    import quad_check as C
    from multiprocessing import get_context
    g = rig(); cs = clips(g); C.table(C.Body(g), cs.values(), None)
    F = [Image.fromarray(np.concatenate([np.asarray(Q.picture(g.m, c.at(i / 20 % c.sec), c.travel(i / 20) if c.step else 0., 90, sc=4.2, W=420, H=300)) for c in cs.values()], 1)) for i in range(66)]
    F[0].save(sys.argv[1], save_all=True, append_images=F[1:], duration=50, loop=0, quality=60); print(sys.argv[1])
