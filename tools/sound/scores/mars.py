"""Mars, the open plain. Thin air: nothing low, nothing near. Sand that hisses, one bowed note a long way off that is never quite the same, iron that groans when it gets cold. No beat. Every 80 seconds or so three notes that might be a tune if there were anybody left to remember it."""
import numpy as np
import kit as k
from score import Palette
P = Palette(root=28, beat=15, scale=(0, 2, 3, 7, 8, 10, 11), dark=5200, space=7.)
def plain():
    k.seed(51); b = k.Bus(P.bar * 27, True); [b.held(lambda s: k.wind(int(s * k.SR), a, z, .16), g, q, .4) for a, z, g, q in ((260, 1100, .2, -.8), (300, 1300, .2, .8), (2200, 6500, .05, 0))]; b.held(lambda s: k.ground(k.hz(P.root + 12), s, .9), .14, 0, .3)
    for bar, d, up, sl, q in ((1, 0, 3, 0, -.6), (7, 4, 3, -1, .6), (12, 3, 3, 0, -.3), (17, 6, 3, 1, .5), (22, 1, 3, -2, 0)): b.put(k.bowed(P.note(d, up), 11, .35, sl, 4, 2600), bar * P.bar, .17, q, .9)
    for i, d in enumerate((4, 3, 1)): b.put(k.modal(k.hz(P.note(d, 4)), [(1, 1), (2.01, .3), (3.9, .12)], 2.4, 6, 0), 20 * P.bar + i * 45, .13, (-.3, .1, .4)[i], 1.1)
    for t, f, q in ((5, 95, .7), (14.5, 71, -.7), (24, 83, .3)): b.put(k.lp(k.gong(f, 7), 900), t * P.bar, .16, q, 1.1); b.put(k.bowed(P.root + 19, 2.6, 1.3, -3, .9, 1500), t * P.bar + 6, .07, q, 1.)
    b.put(k.choir([P.note(0, 2), P.note(3, 2)], 12, "u", None, 3, attack=5), 9 * P.bar, .07, 0, 1); return b.out(P.space, P.dark, .9)
BEDS, SCENES, PLACE, WHEN = {"plain": plain}, {}, "plain", {"bed": {}, "scene": {}}
