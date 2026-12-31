"""Humbaba, from the dead grove on top of Babel to his last bolt. Four faces, four songs; the songs gave speed, weight, colour and build (cards/), every note is written here.
 the grove, the ritual   Through Silver in Blood's beginning: drums alone, a little more with every gift. That song needs five minutes to stand up; here each gift is one of those minutes
 1 the wild creature     Raining Blood: 171, razors, half tones, squeals. It attacks because it is alive again
 2 the decrepit one      Blood and Thunder with the life running out of it: 92, the same kind of gallop, but it stumbles, a beat goes missing, the strings sag, a heart that skips; twice it pulls itself together for two bars
 3 sinister, wrong       Repulsive in Its Splendid Beauty: 133 that feels like 66, held chords as wide as the sky, the second guitar always late, dead stops like a puppet whose strings are let go, and a pretty line that is a half tone off
 4 the affront           Through Silver in Blood at its height: three drummers who do not agree, guitars that grind a half tone, sirens, many throats. With limbs gone: the end of that song, slow, 109, crawling, and still hitting"""
import numpy as np
import kit as k, metal as M
from metal import read, bars, down, guitars, bass, beat, drum
from score import Palette, Scene, clips
from scores.babel import tribe as _tribe
P = Palette(root=33, drive=9, dark=3800, space=3.)
def new(ticks, seed): k.seed(seed); M._seed.__setitem__(0, k.rng.integers(1 << 30)); return k.Bus(ticks, True)
def R(bar, root, *words): return bars(*[read(w, bar / 16, root) for w in words])
# ---- the grove: 41 ticks a bar, 117 a minute
GB = 41
def grove(gifts):
    b = new(GB * 24, 200 + gifts); at = lambda i, s=0: i * GB + s * GB / 16; [b.held(lambda s: k.wind(int(s * k.SR), 160, 900, .2), .16, q, .5) for q in (-.8, .8)]; b.held(lambda s: k.ground(k.hz(32), s, .6), .14 + .05 * gifts, 0, .1)
    for i in (1, 7, 13, 19): b.put(M.bow(56 + i % 4, 1.7, 1.4, -2, .3, 1500), at(i, 5), .06, (-.4, .4)[i % 2], .9)          # he hangs there, and the wood complains
    for i in range(24):
        beat(b, {"4": "x.....x........." if gifts == 0 else "x..x..x...x....." if gifts == 1 else "x..x..x...x..x..", **({"3": "........x.....x."} if gifts >= 1 else {}), **({"2": "..x..x..x...x..x", "1": "....x...x..x...."} if gifts >= 2 else {}), **({"1": "....x.x.x..x..xx", "K": "x.......x.......", "n": "x..............."} if gifts >= 3 else {})}, GB / 16, at(i), (.35, .5, .62, .78)[gifts], .45)
        if gifts >= 1 and i % 8 == 4: b.put(k.link(900), at(i), .12, .6, 1.2)
    for g, (m, i) in enumerate(((44, 2), (45, 8), (51, 14), (50, 19))):
        if g < gifts + 1: b.put(M.swell([m, m + 1] if gifts > 1 else [m], 11, "u", "o" if gifts < 3 else "a", 3, attack=4), at(i), .05 + .035 * gifts, 0, 1)
    if gifts >= 2: N = R(GB, 32, *["0o - - - - - - - - - - - - - - -", "- - - - - - - - 1o - - - - - - -"] * 12); guitars(b, N, .06 + .06 * (gifts - 2), "fuzz", .8, wet=.5); bass(b, N, .2 + .1 * (gifts - 2), 4)
    if gifts == 3: b.put(M.feedback(12, 68, .6), at(4), .06, -.5, .8); b.put(M.feedback(12, 69, .6), at(14), .06, .5, .8)
    return b.out(3.8, 2800, 1.)
# ---- the four faces
def wild():
    B = 28; b = new(B * 40, 211); at = lambda i, s=0: i * B + s * B / 16; W = lambda *w: R(B, 39, *w)
    A = ["0o - - - - - - - - - - - 1o - - -", "0o - - - - - - - 6o - - - 5o - - -"]; U = ["0s 0s 0s 0s 0s 0s 0s 0s 1s 1s 1s 1s 1s 1s 1s 1s", "6s 6s 6s 6s 6s 6s 6s 6s 4o - - - - - - -"]; Z = ["0m 0m 0m 0m 8o - - - 7o - - - 6o - 3o -", "0m 0m 0m 0m 9o - - - - - 5o - - - 4o -"]; G = ["0o - - - - - - - 1o - - - - - - -", "0o - - - - - - - 7t - - - - - x x"]
    F = A * 4 + U * 4 + Z * 4 + G * 4 + A * 4; N = W(*F); guitars(b, N, .42, "razor", .9); bass(b, down(N), .48); M.drone(b, 39, .2)
    for i in range(40):
        if 24 <= i < 32: beat(b, {"4": "x.......x....x..", "K": "x.......x.......", "S": "....x.......x...", "C": "x.......x......." if i % 2 == 0 else "."}, B / 16, at(i))          # it stamps
        elif i % 8 == 7: beat(b, {"k": "x.x.x.x.x.x.x.x.", "s": "....x...xx......", "1": "..........xx....", "2": "............xx..", "4": "..............xx"}, B / 16, at(i))
        else: beat(b, {"k": "xxxxxxxxxxxxxxxx" if i >= 32 or i % 8 == 3 else "x.x.x.x.x.x.x.x.", "s": "....x.......x...", "r" if i % 16 > 7 else "h": "x...x...x...x..."}, B / 16, at(i))
        if i % 4 == 0: drum(b, at(i), "cC"[i // 4 % 2])
    M.lead(b, [(at(32), 75), (at(33, 8), 76), (at(34, 8), 81), (at(36), 80), (at(37, 8), 76), (at(38, 8), 75), (at(39, 12), None)], .2, "razor", .35); M.lead(b, [(at(8), 63), (at(10), 64), (at(12), 69), (at(14), 67), (at(15, 12), None)], .12, "razor", -.4)
    for i, q in ((6, .6), (23, .5), (30, -.5)): b.put(M.squeal(1.3, 90, -18, 16), at(i, 4), .2, q, .3)
    for i, u in ((24, 5), (28, 9)): b.put(M.howl(1.5, 45, u, 1), at(i), .22, 0, .3)
    return b.out(1.1, 4200, 1.25)
def decrepit():
    B = 52; b = new(B * 16, 212); at = lambda i, s=0: i * B + s * B / 16
    A = "0o - - - - - - - 3o - - - 6o - - -"; H = "0o - - - - - - - 6o - - - - - _ _"; L = "0o - - - - - - - - - - - 1o - - -"; E = "10o - - - - - - - 8o - - - 6o - - -"; E2 = "9o - - - - - 6o - - - 1o - - - - -"
    F = [A, H, A, L, E, E2, H, L, None, None, E, E2, A, H, None, L]; N, t = [], 0
    for w in F:
        if w: N += [[q[0] + t, *q[1:]] for q in read(w, B / 16, 33)[0]]
        else: N += [[q[0] + t + j * B / 2, *q[1:]] for j in (0, 1) for q in read(("0m 0m 0m 0m 3o - - - 6o - - - 8o - - -", "0m 0m 0m 0m 9o - - - 8o - - - 6o - 5o -")[j], B / 32, 33)[0]]          # two bars in which it is young again
        t += B
    sag = lambda t: -.9 * max(0, ((t % (2 * B)) / (2 * B) - .55) / .45) ** 2 * (0 if 8 <= t // B < 10 or t // B == 14 else 1) - .12 * np.sin(t / 31); guitars(b, N, .42, "beast", .85, sag=sag, lag=.12); bass(b, N, .55, 3, sag=sag); M.drone(b, 33, .2, "beast"); M.lead(b, [(at(4), 64), (at(5), 63), (at(5, 10), 57), (at(7), 58), (at(7, 14), None)], .13, "tomb", .4); M.lead(b, [(at(10), 69), (at(11), 67), (at(11, 10), 63), (at(13), 57), (at(13, 14), None)], .13, "tomb", -.4)
    for i, w in enumerate(F):
        if w is None: beat(b, {"k": "x.x.x.x.x.x.x.x.x.x.x.x.xxxxxxxx", "s": "....x.......x.......x.......x...", "n": "x...x...x...x...x...x...x...x..."}, B / 32, at(i)); drum(b, at(i), "C"); continue
        beat(b, {A: {"k": "x.....x.x.......", "s": "....x.......x...", "r": "x...x...x...x..."}, H: {"k": "x.....x.........", "s": "....x...........", "r": "x...x...x......."}, L: {"k": "x...............", "s": "....x.....x.....", "4": "...........x...x"}, E: {"K": "x...x...x...x...", "S": "..............x.", "4": "x.x...x...x...xx"}, E2: {"K": "x...x.....x.....", "4": "..x...x........."}}[w], B / 16, at(i), .95)
        if i % 4 == 0: drum(b, at(i), "c")
        skip = i in (3, 7, 13); [(b.put(M.tom(46, .5), at(i, q), .4 * v, 0, .1)) for q, v in ((0, 1), (2, .7), (8, 1), (10, .7)) if not (skip and q >= 8)]
    for i, inn in ((1, 1), (3, 0), (5, 1), (7, 0), (11, 0), (13, 1), (15, 0)): b.put(k.breath(1.9, bool(inn), .8), at(i, 9), .26, (-.2, .2)[inn], .25)
    b.put(M.bow(57, 5, 1.3, -3, .5, 2200), at(6), .12, .5, .5); b.put(M.bow(60, 5, 1.3, -4, .5, 2200), at(10), .12, -.5, .5); return b.out(1.5, 3600, 1.25)
def sinister():
    B = 36; b = new(B * 32, 213); at = lambda i, s=0: i * B + s * B / 16
    A = ["0o - - - - - - - - - - - 1o - - -", "- - - - - - 8o - - - - - 7o - - -"]; C = ["8o - - - - - - - - - - - - - 10o -", "- - - - - - - - 7t - - - - - - -"]; S = ["0o - - - - - - - _ _ _ _ _ _ _ _", "1t - - - - - - - _ _ _ _ _ _ 0m 0m"]; D = ["0o - - - - - 0m 0m 11o - - - - - - -", "- - - - 8o - - - - - - - 1o - - -"]
    F = A * 3 + S + C * 3 + S + A * 2 + D * 4 + C + S; N = R(B, 32, *F); guitars(b, N, .42, "tomb", .95, lag=1.15, wet=.18); guitars(b, [[t, L, m + 12, "s"] for t, L, m, q in N if q == "o"], .1, "tomb", .5, lag=1.6, wet=.4); bass(b, N, .55, 3); M.drone(b, 32, .2, "tomb", (0, 1, 12)); M.lead(b, [(at(8), 68), (at(10), 69), (at(12), 76), (at(14), 75), (at(15, 12), None)], .12, "tomb", .5, .5, .5)
    for i in range(32):
        stop = F[i] in S; first = F[i] == S[0]
        if stop: beat(b, {"K": "x..............." if first else "x.............xx", "S": "................" if first else "x...........x.x.", "C": "x..............."}, B / 16, at(i))
        else: beat(b, {"K": "x.........x....." if i % 2 == 0 else "x.....x.........", "S": "........x.......", "n" if i % 8 > 3 else "H": "x...x...x...x...", "4": "..............xx" if i % 4 == 3 else "."}, B / 16, at(i))
        if stop and not first: [b.put(k.bone(700 - 60 * j), at(i, 5 + j), .3, .5 - .2 * j, .9) for j in range(5)]
    # the pretty thing: a slow music box, a half tone away from where it should be
    for i in range(0, 32, 4):
        for j, m in enumerate(((68, 76, 75, 71), (68, 75, 74, 69))[i // 4 % 2]): b.put(k.modal(k.hz(m + (.45 if j == 2 else 0)), [(1, 1), (2.76, .35), (5.4, .12)], 1.1, 3, .1), at(i, j * 13), .07, (-.6, .6)[j % 2], .9)
    for i, ms, v in ((4, (44, 45), "u"), (12, (52, 51), "o"), (20, (44, 51, 52), "u"), (28, (45, 44), "a")): b.put(M.swell(ms, 5, v, "o", 4, attack=2, shift=-1), at(i), .17, 0, .9)
    return b.out(2.6, 3400, 1.25)
def affront():
    B = 37; b = new(B * 32, 214); at = lambda i, s=0: i * B + s * B / 16
    F = ["0d - - - - - 1o - - - - - 0d - 1o -", "0d - - - - - 7t - - - 6o - 1o - 2o -", "1o - - - - - 0o - - - - - 2o - - -", "0d - - - - - - - 1d - - - 13d - - -"]; N = R(B, 32, *[F[q] for q in (0, 1, 0, 1, 0, 1, 2, 3)] * 4); guitars(b, N, .4, "fuzz", .8, lag=.5); bass(b, N, .55, 6); M.drone(b, 32, .22, "fuzz", (0, 1, 12, 13))
    guitars(b, [[t, 7 * B / 16, 32 + m, "d"] for j, t in enumerate(np.arange(0, B * 32, 7 * B / 16)) for m in [(24, 25, 24, 27, 26)[j % 5]]], .07, "fuzz", .9, sides=(1,), wet=.2)          # seven against sixteen, on one side only
    for i in range(32):
        _tribe_b(b, i, at(i), .85); beat(b, {"K": "x.....x.....x...", "S": "....x.......x..." if i >= 16 else "............x...", "C": "x..............." if i % 4 == 0 else ".", "k": "..x.x..x.xx.x.x." if i >= 16 else "."}, B / 16, at(i), .95)
    for j, t in enumerate(np.arange(0, B * 32 - 3, 11 * B / 16)): drum(b, t, "n", .55)          # and a third who counts to eleven
    for i in range(0, 32, 4): b.put(M.siren(3.6, 62 + i % 5, 10, 1.5), at(i + 1), .1 + .002 * i, (-.8, .8)[i // 4 % 2], .3)
    for i in range(2, 32, 3): b.put(M.howl(k.rng.uniform(.8, 2), k.rng.integers(40, 56), k.rng.choice([-9, 7, 12]), 1), at(i, k.rng.integers(0, 12)), .17, k.rng.uniform(-.8, .8), .4)
    b.put(M.swell([44, 45, 50, 51, 57], 9, "o", "a", 3, attack=3, shift=1), at(12), .2, 0, .7); b.put(M.swell([45, 46, 51, 52, 58], 9, "a", "e", 3, attack=3, shift=-2), at(26), .22, 0, .7); return b.out(1.8, 3600, 1.3)
def _tribe_b(b, i, t, v): beat(b, [{"4": "x..x..x...x..x..", "2": "..x..x..x...x..x", "1": "....x..x..x...xx"}, {"4": "x.x...x.x...x.x.", "3": "...xx....xx....x", "1": ".....xx....xx.x."}, {"4": "xx.x.xx.xx.x.xx.", "2": "..x.x...x.x..x.x"}][i // 4 % 3], 37 / 16, t, v, .3)
def cripple():
    """what is left of him crawls, and it crawls towards you"""
    B = 44; b = new(B * 16, 215); at = lambda i, s=0: i * B + s * B / 16; F = ["0o - - - - - 1o - - - - - 0o - 1o -", "2o - - - 1o - - - 0d - - - - - x x", "0o - - - - - 1o - - - 7t - - - 6o -", "0d - - - - - - - 0d - - - - - 1d -"]; N = R(B, 32, *F * 4); guitars(b, N, .42, "fuzz", .85, lag=.6, sag=lambda t: -.25 * np.sin(t / 19)); bass(b, N, .6, 6); M.drone(b, 32, .22, "fuzz", (0, 1, 12))
    for i in range(16): beat(b, {"K": "x.....x.......x.", "S": "........x.......", "n": "x.......x.......", "4": "...x..x....xx.xx", "2": "x.x.xx..x.xx.x.."}, B / 16, at(i)); b.put(k.norm(k.bp(k.noise(int(.9 * k.SR)), 200, 1200) * np.linspace(0, 1, int(.9 * k.SR)) ** 2), at(i, 8), .22, (-.5, .5)[i % 2], .25)
    for i in (2, 5, 9, 12, 15): b.put(M.howl(1.8, 46 + i % 5, (-12, 9)[i % 2], 1), at(i, 4), .26, (-.5, .5)[i % 2], .4)
    b.held(lambda s: M.feedback(s, 69, 1.2), .05, .7, .5); return b.out(1.8, 3300, 1.3)
def after():
    """he is gone. The grove, the wind, and for the first time a chord that is at rest"""
    b = new(GB * 24, 216); at = lambda i: i * GB; [b.held(lambda s: k.wind(int(s * k.SR), 200, 1300, .2), .15, q, .5) for q in (-.8, .8)]
    for i, ms in ((1, (44, 51, 56)), (9, (44, 52, 59)), (17, (44, 51, 60))): b.put(M.swell(ms, 13, "u", None, 4, attack=5), at(i), .12, 0, 1)
    for i in (4, 12, 20): [b.put(M.clean(m, 4, 2600), at(i) + j * 14, .12, (-.3, 0, .3)[j], 1) for j, m in enumerate((56, 63, 68))]
    return b.out(5, 2800, .9)
BEDS = {"grove0": lambda: grove(0), "grove1": lambda: grove(1), "grove2": lambda: grove(2), "grove3": lambda: grove(3), "wild": wild, "decrepit": decrepit, "sinister": sinister, "affront": affront, "cripple": cripple, "after": after}

# ---- the scenes
def band(s, words, step, root, kind, t=0, g=.45, low=0, **q): N = [[a + t, *r] for a, *r in read(words, step, root)[0]]; guitars(s.b, N, g, kind, **q); bass(s.b, down(N, low), .55)
def strike_(b, t, near=1., g=.9): b.put(M.thunder(4.5, near), t, g, 0, .25); b.put(k.boom(2.4, 31), t, .6, 0, .3)
def free(name, n, marks, tail=3.):
    s = Scene.__new__(Scene); s.p, s.n, s.name, s.ev = P, n, name, marks; s.b = k.Bus(n, tail=tail); s.marks = [list(m) for m in marks]; return s
def gift(i):
    """18 ticks it hangs in the frame, then the sky takes it; the fire runs for 26"""
    k.seed(220 + i); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = free("gift", 48, [(18, "bolt")]); b = s.b; s.toward(18, 17, .3 + .08 * i, .6); b.put(M.swell([44 + i, 45 + i], 1.1, "u", "a", 3, attack=.7), 0, .25, 0, .6); s.hush(18, 2); strike_(b, 18); band(s, "0w " + "- " * 15, 2.4, 32 + (0, 0, 1, 6)[i], "fuzz", 18, .16 + .07 * i, wet=.3); b.put(k.norm(k.hp(k.noise(int(1.4 * k.SR)), 700)) * np.linspace(0, 1, int(1.4 * k.SR)) ** .6 * k.ad(int(1.4 * k.SR), .05, .3), 18, .1, 0, .3); drum(b, 18, "4"); drum(b, 18, "C", .6); return s
def last_gift():
    """the fourth: bolt at 18, the star closes to his post at 46, all of it goes up at 76, and at 96 he is awake"""
    s = gift(3); g = s.b; s2 = free("last", 96, [(18, "bolt"), (76, "crash")], 2.); s2.b.dry[:, :min(g.len, s2.b.len)] += g.dry[:, :s2.b.len]; s2.b.wet[:, :min(g.len, s2.b.len)] += g.wet[:, :s2.b.len]; s2.b.gate = np.pad(g.gate, (0, max(0, s2.b.len - g.len)), constant_values=1)[:s2.b.len]; b = s2.b
    beat(b, {"4": "x..x..x...x..x..x..x..xx.xxxxxxx", "1": "....x...x..x....x.x.x.xxxxxxxxxx"}, 50 / 32, 26, .8, .4); s2.toward(76, 46, .5).hush(76, 2); k.seed(229); M._seed.__setitem__(0, k.rng.integers(1 << 30)); strike_(b, 76, .4); band(s2, "0t " + "- " * 15, 2, 32, "fuzz", 76, .42, wet=.3); drum(b, 76, "C"); drum(b, 76, "4"); return s2
def wake():
    """an eye; then nothing but wood, breath and a heart. He climbs backwards up his own post, one hand after the other, and the string climbs with him. He fills a chest without lungs. Then the hush, and the bolt is the next sound's first tick"""
    k.seed(230); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = Scene("humbaba", "0:wake", P, tail=.4); b = s.b; b.put(k.modal(k.hz(80), [(1, 1), (2.4, .4)], 1.8, 5, 0), s.at("eye"), .3, 0, 1); H = [4, 16, 28] + list(range(46, 266, 22)); [(b.put(M.tom(48, .5), t, .55, 0, .3), b.put(M.tom(44, .45), t + 4, .4, 0, .3)) for t in H]
    for i, t in enumerate(s.all("strains") + s.all("creak")): b.put(M.bow(50 + i, 1.1, 1.4, 2, .1, 2600), t, .3, (-.5, .5)[i % 2], .6)
    for t in s.all("rips"): b.put(k.norm(k.bp(k.noise(int(.8 * k.SR)), 200, 2200) * k.wander(int(.8 * k.SR), 22) ** 3), t, .55, 0, .35); drum(b, t, "4"); s.mark(t, "rips")
    G = s.all("grips"); [(b.put(M.tom(95 - 2 * i, .5), t, .3 + .03 * i, (-.6, .6)[i % 2], .4), b.put(k.bone(420), t, .3, (-.6, .6)[i % 2], .5)) for i, t in enumerate(G)]
    L = (266 - 112) / 20; b.put(M.bow(45, L, 1.1, 13, 1.5, 2800), 112, .3, -.4, .4); b.put(M.bow(46, L, 1.1, 13, 1.5, 2800), 112, .28, .4, .4); b.put(M.swell([44, 45, 51], 5, "u", "a", 3, attack=3, shift=5), 166, .25, 0, .7); b.put(k.breath((279 - 269) / 20 + .15, True, 1.6), 267, 1., 0, .2); s.b.cut(279, 286, .06); return s
def free_():
    """the bolt gives him flesh: roar on the post, the leap, and he comes down with the whole band"""
    k.seed(231); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = Scene("humbaba", "1:break_free", P, tail=1.); b = s.b; strike_(b, 0); b.put(M.howl(2.4, 45, 9, 1), 1, .8, 0, .5); b.put(M.howl(2.2, 38, 7, 1), 2, .6, .3, .5); band(s, "0w " + "- " * 25, 1.75, 39, "razor", 0, .4, 12, wet=.2); drum(b, 0, "C"); b.put(M.squeal(1.2, 78, 14, 12), s.at("leaps"), .3, 0, .4); beat(b, {"s": "xxxxxxxxxxxx"}, 1.75, 46, .7); t = s.at("comes_down"); s.b.cut(t - 2, t); s.mark(t, "crash"); k.seed(232); b.put(k.boom(2., 34), t, .9, 0, .2)
    band(s, "0o - - x 1o - - x 0m 0m 0m 0m 6o - 5o -" + " 0s 0s 0s 0s", 1.8, 39, "razor", t, .45, 12); beat(b, {"K": "x...x...x.x.x.x.xxxx", "S": "x...x...x.x.x.x.xxxx", "C": "x...x..............."}, 1.8, t); return s
def skin():
    """his skin goes: 64 ticks of cracks over a riff that is being pulled apart. The bolt is the next clip's"""
    k.seed(233); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = Scene("humbaba", "1:burst", P, tail=.4, n=64); b = s.b; band(s, "0t - - - - - - - - - - - - - - -", 4, 39, "razor", 0, .36, 12, sag=lambda t: -(t / 64) * 7); C = s.all("crack"); [(b.put(k.boom(.9, 44), t, .7, 0, .2), drum(b, t, "S"), b.put(k.bone(380), t, .6, (-.5, .5)[i % 2], .3), s.mark(t, "crack")) for i, t in enumerate(C)]; s.toward(64, 40, .5, .8); b.cut(62, 64); s.marks = [m for m in s.marks if m[0] < 64]; return s
def opened():
    """what stands there now is old. The roar comes late and it breaks"""
    k.seed(234); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = free("opened", 101, [(0, "burst"), (66, "roar")], 2.); b = s.b; strike_(b, 0); b.put(k.norm(k.lp(k.noise(int(1.4 * k.SR)), 800) * k.wander(int(1.4 * k.SR), 16) ** 2) * np.exp(-k.T(1.4) * 2), 0, .7, 0, .3); band(s, "0w " + "- " * 15, 3.6, 33, "beast", 0, .4, sag=lambda t: -(t / 60) ** 2 * 3, wet=.25); [b.put(M.tom(46, .5), t, .5, 0, .2) for t in (30, 34, 50, 54)]; b.put(k.breath(1.1, True, 1.4), 42, .6, 0, .2); b.cut(64, 66)
    b.put(M.howl(1.9, 40, 4, 1, "a", "u"), 66, .9, 0, .5); band(s, "0o - - - 3o - - - 6o - - -", 2.9, 33, "beast", 66, .42); drum(b, 66, "C"); drum(b, 66, "K"); beat(b, {"4": "x...x...x.xx"}, 2.9, 66); return s
BONES = [14, 20, 26, 33, 41]
def _heap(b, f=560): [(b.put(k.bone(f - 40 * i), t, .55, (-.6, .5, -.2, .7, 0)[i], .5), b.put(M.tom(120 - 12 * i, .4), t, .4, (-.6, .5, -.2, .7, 0)[i], .4)) for i, t in enumerate(BONES)]
def puppet():
    """he falls apart, and it is nearly quiet. Then something else picks the bones up: a thread for each, and they all pull together at the roar"""
    k.seed(235); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = free("puppet", 219, [(0, "bolt"), (184, "roar")], 2.); b = s.b; strike_(b, 0); band(s, "0o " + "- " * 9, 4, 33, "beast", 0, .4, sag=lambda t: -(t / 40) ** 1.5 * 9); _heap(b); b.cut(70, 78, .3)
    for i, t in enumerate(range(100, 146, 8)): b.put(k.bone(330 + 35 * i), t, .3, (-.7, .7)[i % 2], .8); b.put(M.bow(68 + (0, 1, 7, 8, 11, 13)[i], (184 - t) / 20, .9, 1.5, .5, 3000), t, .12, (-.8, .8)[i % 2] * (1 - i / 7), .6)
    b.put(M.swell([44, 45, 51, 52], 5.2, "u", "o", 4, attack=4), 78, .4, 0, .9); s.toward(184, 40, .3, .3).hush(184, 6); band(s, "0o - - - - - - - 1o - - -", 3, 32, "tomb", 184, .5, lag=1.15, wet=.25); b.put(M.swell([44, 45, 51, 52, 56], 2.4, "a", "o", 4, attack=.02), 184, .6, 0, .8); b.put(M.howl(2., 33, 3, .5, "o", "u"), 184, .6, 0, .7); drum(b, 184, "C"); drum(b, 184, "K"); drum(b, 184, "4"); return s
def risen():
    """a hand, a hand, the sword, and then it heaves itself out: each a blow of one more drummer, until nobody can count them"""
    k.seed(236); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = free("risen", 246, [(0, "bolt"), (211, "roar")], 2.); b = s.b; strike_(b, 0); _heap(b, 460); band(s, "0o " + "- " * 9, 4, 32, "tomb", 0, .4, sag=lambda t: -(t / 40) ** 1.5 * 12, lag=1.); b.cut(62, 66, .4); o = 100
    E = [(12, "3"), (25, "3"), (40, "4"), (48, "4"), (64, "4"), (78, "4"), (92, "4")]
    for i, (t, h) in enumerate(E): b.put(k.boom(1., 40), o + t, .4 + .05 * i, 0, .3); drum(b, o + t, h, 1.2); (drum(b, o + t, "K"), band(s, "0d - -", 2.3, 32, "fuzz", o + t, .25 + .04 * i)) if i > 1 else None; b.put(M.howl(.9, 40 + i, 6, 1), o + t, .12 + .06 * i, (-.6, .6)[i % 2], .4)
    for j, (h, st) in enumerate((("2", 7), ("1", 5), ("3", 3))): [drum(b, t, h, .35 + .5 * (t - 150) / 61) for t in np.arange(150 + 12 * j, 207, st)]
    s.toward(211, 60, .5, .8).hush(211, 4); b.put(M.swell([44, 45, 50, 51, 57, 58], 2.6, "a", "e", 4, attack=.02), 211, .6, 0, .7); [b.put(M.howl(2.1, m, u, 1), 211, .5, q, .5) for m, u, q in ((38, 9, 0), (45, -7, -.7), (52, 12, .7))]; band(s, "0d - - - - - 1o - 0o - 1o - 2o - -", 2.3, 32, "fuzz", 211, .45); strike_(b, 211, .3, .5); drum(b, 211, "C"); beat(b, {"4": "x.x.x.x.xxxxxxx", "2": ".x.x.x.xx.x.x.x"}, 2.3, 211, .9); return s
def limb():
    """something comes off him. One blow over the music, not instead of it"""
    k.seed(237); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = free("limb", 30, [(1, "torn")], 1.5); b = s.b; b.put(k.norm(k.bp(k.noise(int(.5 * k.SR)), 250, 3500) * np.exp(-k.T(.5) * 6)), 1, 1.5, 0, .2); drum(b, 1, "S", 1.2); b.put(M.howl(1.6, 50, 10, 1), 3, .5, 0, .5); b.put(M.dive(1.5, 62, -34), 3, .3, .4, .3); b.put(k.boom(1.2, 38), 14, .7, 0, .3); return s
def _end(name, seed, n, flesh, begs, dust, last, falls=()):
    """the bolt takes the flesh back. He begs, on one string. The dust goes note by note, highest first, and into the silence the last bolt; what rings after it is at rest"""
    k.seed(seed); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = free(name, n, [(flesh, "bolt"), (last, "bolt")], 5.); b = s.b; strike_(b, flesh); band(s, "0w " + "- " * 11, 3, 32, "fuzz", flesh, .4, sag=lambda t: -((t - flesh) / 36) ** 2 * 5, wet=.3); 
    for t in falls: drum(b, t, "4", 1.1); b.put(k.boom(1., 42), t, .5, 0, .3); b.put(M.howl(1., 45, -8, 1), t, .3, 0, .4)
    for i, t in enumerate(begs): b.put(M.bow(63 - i, 1.5, .5, -2.5, .25, 2600), t, .34, 0, .8); b.put(M.howl(1.1, 57, -6, .35, "u", "o"), t, .22, 0, .8)
    for i, t in enumerate(dust): b.put(k.modal(k.hz((80, 75, 71, 68, 63, 59, 56, 51, 47, 44)[i % 10]), [(1, 1), (2.76, .3)], .9, 2.4, .05), t, .24 * .86 ** i, (-.5, .5)[i % 2], .9); b.put(k.norm(k.hp(k.noise(int(.5 * k.SR)), 2500)) * np.exp(-k.T(.5) * 7), t, .07, (-.5, .5)[i % 2], .5)
    b.cut(last - 6, last, .15); k.seed(seed + 50); strike_(b, last, 1., 1.); band(s, "0w " + "- " * 20, 4, 32, "tomb", last, .36, wet=.4); drum(b, last, "C"); b.put(M.swell([44, 51, 56, 60], 6, "a", "u", 4, attack=.4), last + 4, .4, 0, .9); return s
def death(): return _end("death", 238, 145, 9, [39, 71], [92 + t for t in (3, 7, 11, 15, 19, 23, 27, 31, 35, 39)], 144)
def death_cut(): return _end("death_cut", 239, 215, 116, [140, 158], [166 + t for t in (3, 7, 11, 15, 19, 23, 27, 31, 35)], 214, falls=(26, 88))
def one(name, parts, bridge=None):
    """moments that always follow each other, as one sound (his word, 2026-12-31: cut into clips they "cut out a bit weird"). parts: [(tick, scene)]. What one leaves ringing rings on under the next"""
    n = max(t + q.n for t, q in parts); s = free(name, n, sorted([t + a, w] for t, q in parts for a, w in q.marks), 4.); s.marks = [list(m) for m in s.marks]
    for i, (t, q) in enumerate(parts):
        a = int(t * k.TICK); g = np.broadcast_to(getattr(q.b, "gate", 1.), q.b.dry.shape[1:]); g = np.maximum(g, .0)
        for A, X in ((s.b.dry, q.b.dry), (s.b.wet, q.b.wet)): w = X * g; m = min(w.shape[1], A.shape[1] - a); A[:, a:a + m] += w[:, :m] * q.gain
    if bridge: bridge(s.b)
    return s
def _awake(first):
    """the last gift, the eye, the climb, the flesh, the leap: one breath of 24 seconds. What holds it together is a string that never stops: from the moment the star burns it climbs an octave with him, and is still there when the band comes in"""
    L = ([(0, last_gift())] if first else []) + [(96 if first else 0, wake()), (382 if first else 286, free_())]; o = L[-1][0]
    for t, q in L: q.gain = 1.
    L[-2][1].gain = 1.5; a = 76 if first else 0
    def bridge(b): M.drone(b, 32, .16, "tomb", (0, 1), lambda u: 7 * u ** 2.2, a=a, z=o + 2); M.lead(b, [(a + 40, 56), (a + 120, 57), (a + 190, 63), (o - 60, 68), (o - 20, 69), (o + 8, None)], .13, "tomb", -.3, .5, .8); M.drone(b, 39, .2, "razor", (0, 7), a=o, z=o + 104)
    return one("awake" if first else "rise", L, bridge)
def second():
    """his skin tears, and in the same breath the old one stands there"""
    A, B = skin(), opened(); A.gain = B.gain = 1.; return one("second", [(0, A), (64, B)], lambda b: M.drone(b, 33, .2, "beast", (0, 7), lambda u: 6 * np.clip(1 - u * 2.6, 0, 1) - 1.5 * u, a=0, z=165))
# ---- riffs that fall in with what he does, on top of the loop and in its time: `hit` with a heavy blow, `cry` under a roar. Like the one when a limb comes off, which he liked
FACE = {"wild": (28, 39, "razor", "0o - - x 1o - - - 6o - - - 5o - - -", "0w - - - - - - - 1w - - - - - - -", 12), "decrepit": (52, 33, "beast", "0o - - - 6o - - -", "0w - - - - - - -", 0), "sinister": (36, 32, "tomb", "0t - - - - - - - 13s - - - - - - -", "0t - - - - - - - 1t - - - - - - -", 0), "affront": (37, 32, "fuzz", "0d - 1d - 0d - - - 13d - - - - - - -", "0d - - - - - - - 1d - - - - - - -", 0), "cripple": (44, 32, "fuzz", "0d - - - 1d - - - 0d - - - - - - -", "0d - - - - - - - 1d - - - - - - -", 0)}
def accent(face, big):
    B, root, kind, short, long_, low = FACE[face]; k.seed(260 + 2 * list(FACE).index(face) + big); M._seed.__setitem__(0, k.rng.integers(1 << 30)); n = B; s = free("over", n, [(0, "slap")], 2.2); b = s.b; w = long_ if big else short; band(s, w, B / 16, root + (12 if not big else 0), kind, 0, .5, low + (12 if not big else 0), wet=.12); drum(b, 0, "C"); drum(b, 0, "K", 1.2); drum(b, 0, "4"); b.put(k.boom(1.2, 38), 0, .5, 0, .2)
    if big: M.lead(b, [(0, root + 24), (B * .35, root + 25), (B * .7, root + 30), (B + 20, None)], .3, kind, .3, .35, .2); [drum(b, B * q / 16, "4", .8) for q in (8, 12, 14)]
    else: b.put(M.squeal(.9, root + 45, -12, 9), B * .5, .22, .4, .3); drum(b, B / 2, "S")
    return s
SCENES = {"awake": lambda: _awake(True), "rise": lambda: _awake(False), "second": second, **{f"{f}_{w}": (lambda f=f, q=q: accent(f, q)) for f in FACE for q, w in ((0, "hit"), (1, "cry"))}, "gift1": lambda: gift(0), "gift2": lambda: gift(1), "gift3": lambda: gift(2), "puppet": puppet, "risen": risen, "limb": limb, "death": death, "death_cut": death_cut}
S_ = "through_silver"; LIKE = {"grove2": (S_, 17, 95), "grove3": (S_, 164, 225), "wild": ("raining_blood", 44, 131), "decrepit": ("blood_and_thunder", 11, 107), "sinister": ("repulsive", 0, 128), "affront": (S_, 299, 383), "cripple": (S_, 432, 587)}
DESK = {**{n: (*v, .85) for n, v in LIKE.items()}, "grove0": (S_, 17, 48, .5), "grove1": (S_, 17, 95, .6), **{n: (*LIKE[q], .45) for n, q in (("awake", "wild"), ("rise", "wild"), ("second", "decrepit"), ("puppet", "sinister"), ("risen", "affront"))}}
AIM = {"grove0": -30, "grove1": -27, "grove2": -24, "grove3": -21, "after": -28, "wild": -16, "decrepit": -17.5, "sinister": -17, "affront": -15.5, "cripple": -16, "awake": -17, "rise": -17, **{f"{f}_{w}": -15.5 for f in FACE for w in ("hit", "cry")}, "gift1": -20, "gift2": -18, "gift3": -17, "limb": -15}
WHEN = {"grove": ["grove0", "grove1", "grove2", "grove3"], "bed": {"1": "wild", "2": "decrepit", "3": "sinister", "4": "affront", "4x": "cripple"}, "after": "after", "bar": {f: v[0] for f, v in FACE.items()}, "awake": 96, "second": 64}
