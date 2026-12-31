"""The Tower of Babel, walked through like a boomer shooter. Three parts of the tower, each in the manner of one song of his, each at four strengths: nobody, a few, many, a horde. All four strengths of a part have the same speed and the same length of bar, so the conductor (tower.js) can change at the next bar.
 pit    floors 1 to 11    Blood and Thunder: 184 a minute, a gallop that never lets go, everything hangs on the lowest string
 maze   floors 12 to 26   Raining Blood: 171, twice as many low blows as anything else, thin bright razors, half tones
 sky    floors 27 to 35   Through Silver in Blood: 130, drums first, guitars that grind a half tone against the floor, nobody in charge any more
Every riff is written here from nothing; the songs gave speed, weight, colour and build (cards/), not notes."""
import numpy as np
import kit as k, metal as M
from metal import read, bars, down, guitars, bass, beat, drum
BAR = {"pit": 26, "maze": 28, "sky": 37}; ROOT = {"pit": 33, "maze": 39, "sky": 32}
def R(z, *words): return bars(*[read(w, BAR[z] / 16, ROOT[z]) for w in words])
def new(z, n, seed): k.seed(seed); M._seed.__setitem__(0, k.rng.integers(1 << 30)); return k.Bus(BAR[z] * n, True)
def at(z, i, s=0): return i * BAR[z] + s * BAR[z] / 16
def air(b, lo=150, hi=700, g=.05): [b.held(lambda s: k.wind(int(s * k.SR), lo, hi, .2), g, q, .5) for q in (-.8, .8)]
def clean(b, z, i, notes, g=.16, up=24, every=2): [b.put(M.clean(ROOT[z] + up + n), at(z, i, j * every), g, (-.5, .5)[j % 2], .8) for j, n in enumerate(notes) if n is not None]
OUT = dict(space=1.1, dark=3800, level=1.25)
# ---- pit
# His word (2026-12-31): "too bouncy, a bit like surfer rock. Make some notes more sustained. Not all of them have to be tappings." So: chords that are held, runs only as the way into the next one, a drone below, the snare on two and four, never between the beats
P1 = "0o - - - - - - - 3o - - - 0m 0m 1o -"; P2 = "0o - - - - - 6o - - - - - 5o - 3o -"; P3 = "0t - - - - - - - 3t - - - 6t - - -"; P4 = "0m 0m 0m 0m 8o - - - - - 6o - - - 1o -"
P5 = "10o - - - - - - - 8o - - - 6o - 5o -"; P6 = "3o - - - - - 5o - - - 6o - - - x x"
def pit_calm():
    b = new("pit", 32, 101); air(b)
    for i in range(32):
        if i % 2 == 0: clean(b, "pit", i, (0, None, 6, 3, None, 9, 6, None) if i % 8 < 4 else (0, None, 5, 3, None, 8, 6, None), .13)
        beat(b, {"4": "o.....o.........", "3": "............o..." if i % 4 == 3 else "................"}, BAR["pit"] / 16, at("pit", i), .55, .7)
        if i % 4 == 0: b.put(M.bow(33 + (0, 1, 0, 3)[i // 4 % 4], 5, .5, 0, 1., 900), at("pit", i), .2, 0, .4)
        if i % 8 == 6: b.put(k.anvil(240), at("pit", i, 8), .06, .6, 1.2)
    bass(b, R("pit", *["0s - - - - - - - - - - - - - - -", "_ _ _ _ _ _ _ _ _ _ _ _ 0s - 1s -"] * 16), .22, 1); return b.out(3.5, 2600, .9)
def pit_few():
    b = new("pit", 16, 102); N = R("pit", *["0o - - - - - - - - - - - 3o - 1o -", "0o - - - - - - - 6o - - - - - 0m 0m"] * 8); bass(b, R("pit", *[P1, P2] * 8), .6); guitars(b, N, .3, "beast"); M.drone(b, 33, .1)
    for i in range(16): beat(b, {"k": "x.......x.x.....", "s": "....x.......x...", "h": "x...x...x...x...", "2": "................" if i % 4 < 3 else "............xx.x"}, BAR["pit"] / 16, at("pit", i))
    drum(b, 0, "c"); return b.out(**OUT)
def pit_many():
    b = new("pit", 32, 103); F = [P1, P2, P1, P4, P1, P2, P1, P6, P3, P3, P5, P5, P3, P3, P5, P4] * 2; N = R("pit", *F); guitars(b, N, .42, "beast"); bass(b, down(N, 0), .55); M.drone(b, 33, .2)
    for i in range(32):
        h = i % 16 > 7; beat(b, {"k": ("x.....x.x......." if i % 4 < 3 else "x.......xxxxxxxx") if h else "x...x.x.x...x.x.", "s": "....x.......x..." if not h else "........X.......", ("n" if h else "r"): "x...x...x...x...", "1": "..........xx...." if i % 8 == 7 else ".", "3": "............xxxx" if i % 8 == 7 else "."}, BAR["pit"] / 16, at("pit", i))
        if i % 4 == 0: drum(b, at("pit", i), "cC"[i // 4 % 2])
    return b.out(**OUT)
def pit_horde():
    b = new("pit", 32, 104); A = "0m 0m 0m 0m 6o - - - - - 8o - - - 5o -"; B = "0m 0m 0m 0m 6o - - - 9o - - - 6o - 3o -"; C = "1o - - - - - 3o - - - 6o - - - 3o -"; F = [A, B, A, P4, A, B, C, C, P5, P5, P6, P6, P5, P5, A, B] * 2; N = R("pit", *F); guitars(b, N, .4, "beast"); bass(b, N, .5); M.drone(b, 33, .2)
    hi = [[t, L, m + 24 + (3 if (m - 33) % 12 in (0, 3, 6, 9) else 4), "s"] for t, L, m, q in N if q == "o"]; guitars(b, hi, .13, "beast", .4, sides=(1,)); guitars(b, [[t, L, m + 24, "s"] for t, L, m, q in N if q == "o"], .13, "beast", .4, sides=(-1,))
    for i in range(32):
        roll = i % 8 == 7; beat(b, {"k": "xxxxxxxxxxxxxxxx" if i % 4 == 3 else "x.x.x.x.x.x.x.x.", "s": "xxxxxxxxxxxxxxxx" if roll else "....x.......x..." if i % 16 < 8 else "....x.......x.x.", "C" if i % 16 > 7 else "n": "x.......x.......", "r": "x...x...x...x..."}, BAR["pit"] / 16, at("pit", i), .92)
        if i in (7, 23): b.put(M.squeal(1.5, 88, -20, 11), at("pit", i, 2), .22, .5, .3)
        if i == 15: b.put(M.dive(2.2, 58, -30), at("pit", i), .28, -.4, .3)
    return b.out(**OUT)
# ---- maze
Q1 = "0s 0s 0s 0s 0s 0s 0s 0s 6o - - - - - - -"; Q2 = "1s 1s 1s 1s 1s 1s 1s 1s 8o - - - 7o - - -"; Q3 = "0o - - - - - - - 4o - - - 6o - 5o -"; Q4 = "3o - - - - - 4o - - - 1o - - - - -"
Q5 = "0o - - - 6o - - - 1o - - - 7o - 8o -"; Q6 = "12s - - - - - 11s - - - 8s - - - 6s -"; DRIVE = {"k": "x.x.x.x.x.x.x.x.", "s": "....x.......x...", "r": "x...x...x...x..."}
def maze_calm():
    b = new("maze", 32, 111); air(b, 300, 1600, .06); [b.put(M.feedback(7, 75 + q, .3), at("maze", i), .05, p, .9) for i, q, p in ((2, 0, -.7), (12, 1, .7), (22, 6, 0))]
    for i in range(32):
        beat(b, {"h": "o...o...o...o..."}, BAR["maze"] / 16, at("maze", i), .5, .3)
        if i % 4 == 0: b.put(k.boom(3, 38, .3), at("maze", i), .35, 0, .7)
        if i % 8 == 5: b.put(k.bone(500), at("maze", i, 4), .16, .6, 1.2); b.put(k.bone(470), at("maze", i, 7), .12, .5, 1.2)
        if i % 4 == 2: clean(b, "maze", i, (0, 6, 1, 7) if i % 8 == 2 else (0, 5, 4, 1), .1, 24, 4)
    guitars(b, R("maze", *["_ " * 16, "0m _ 0m _ 0m _ _ _ _ _ _ _ _ _ _ _"] * 16), .09, "tomb", .5, wet=.5); return b.out(4, 2800, .9)
def maze_few():
    b = new("maze", 16, 112); N = R("maze", *["0o - - - - - - - - - - - 1o - - -", "0o - - - - - - - 4o - - - 0m 0m 0m 0m"] * 8); guitars(b, N, .3, "razor"); M.drone(b, 39, .09); bass(b, down(N), .5)
    for i in range(16): beat(b, {"k": "x...x...x...x...", "s": "........x......." if i % 4 < 3 else "........x.x.xxxx", "h": "x...x...x...x...", "3": "..x...x.......x." if i % 2 else "."}, BAR["maze"] / 16, at("maze", i))
    drum(b, 0, "c"); return b.out(**OUT)
def maze_many():
    b = new("maze", 32, 113); F = [Q3, Q4, Q3, Q6, Q1, Q2, Q1, Q4, Q3, Q5, Q3, Q4, Q5, Q5, Q6, Q6] * 2; N = R("maze", *F); guitars(b, N, .42, "razor", .9); bass(b, down(N), .5); M.drone(b, 39, .2)
    for i in range(32):
        j = i % 16
        if j in (12, 13): beat(b, {"4": "x...x...x...x...", "k": "xxxx....xxxx....", "C": "x.......x......."}, BAR["maze"] / 16, at("maze", i))
        else: beat(b, {**DRIVE, "k": "xxxxxxxxxxxxxxxx" if j > 7 else DRIVE["k"]} if j % 8 != 7 else {"k": "x.x.x.x.x.x.x.x.", "s": "x.x.x.x.........", "1": "........xx......", "2": "..........xx....", "3": "............xx..", "4": "..............xx"}, BAR["maze"] / 16, at("maze", i))
        if j % 4 == 0: drum(b, at("maze", i), "cC"[j // 4 % 2])
    return b.out(**OUT)
def maze_horde():
    b = new("maze", 32, 114); q = lambda w: w.replace("s", "o") if 0 else w; F = [Q3, Q4, Q3, Q6, Q2, Q1, Q6, Q6, Q3, Q5, Q4, Q4, Q1, Q2, Q6, Q5] * 2; N = R("maze", *F); guitars(b, N, .4, "razor", .9); bass(b, down(N), .5); M.drone(b, 39, .2)
    for i in range(32): beat(b, {"k": "xoxoxoxoxoxoxoxo", "s": "x.x.x.x.x.x.x.x." if i % 16 < 8 else "....x.......x...", "r": "x...x...x...x...", "C": "x..............." if i % 4 == 0 else "."}, BAR["maze"] / 16, at("maze", i), .9)
    # two people soloing against each other: no tune, only where it goes
    for i in (4, 12, 20, 28):
        s = -1 if i % 16 == 4 else 1; t = 0
        while t < 3.2: L = k.rng.choice([1, 1, 1, 2, 4]); m = 75 + k.rng.integers(0, 17); b.put(M.squeal(L * .1 + .06, m, k.rng.choice([0, 0, 3, -5]), 14), at("maze", i, t * 16), .15, .6 * s, .25); t += L / 16
        b.put(M.dive(1.7, 74, -46), at("maze", i + 3, 8), .26, .6 * s, .3)
    return b.out(**OUT)
# ---- sky
S1 = "0o - - - - - 1o - - - - - 0o - - -"; S2 = "0o - - - - - 1o - 2o - - - 1o - - -"; S3 = "0d - - - - - 7o - - - 6o - - - 1o -"; S4 = "1o - - - - - 0o - - - - - 2o - - -"
def tribe(b, i, v=1., who=0): beat(b, [{"4": "x..x..x...x..x..", "2": "..x..x..x...x..x", "1": "....x..x..x...xx"}, {"4": "x..x..x...x..x..", "3": "..x.x..x.x..x.xx", "1": ".x...x..x..x.x.."}, {"4": "x.x...x.x...x.x.", "3": "...xx....xx....x", "1": ".....xx....xx.x."}][(who + i % 4 // 2) % 3], BAR["sky"] / 16, at("sky", i), v, .35)
def sky_calm():
    b = new("sky", 24, 121); air(b, 200, 1200, .11)
    for i in range(24): tribe(b, i, .42 + .16 * (i % 8) / 8)
    for i, m in ((2, 1), (10, 0), (18, 2)): b.put(M.swell([44 + m, 45 + m], 12, "u", "o", 3, attack=5), at("sky", i), .09, 0, 1); b.put(M.feedback(8, 68 + m, .5), at("sky", i + 3), .045, .6, .8)
    b.held(lambda s: k.ground(k.hz(32), s, .6), .18, 0, .1); return b.out(3.2, 2600, 1.)
def sky_few():
    b = new("sky", 16, 122); N = R("sky", *["0o - - - - - - - - - - - - - - -", "_ _ _ _ _ _ _ _ 1o - - - - - - -"] * 8); bass(b, N, .5, 5); guitars(b, N, .17, "fuzz", .6, wet=.25)
    for i in range(16): tribe(b, i, .95); beat(b, {"k": "x.......x.......", "h": "..x...x...x...x."}, BAR["sky"] / 16, at("sky", i))
    b.put(M.feedback(14, 69, .5), at("sky", 6), .07, .6, .6); return b.out(1.8, 3200, 1.2)
def sky_many():
    b = new("sky", 24, 123); N = R("sky", *[S1, S2, S1, S4, S3, S3, S1, S4] * 3); guitars(b, N, .4, "fuzz", .7, lag=.25); bass(b, N, .6, 5); M.drone(b, 32, .2, "fuzz", (0, 1, 12))
    for i in range(24):
        tribe(b, i, .9, i // 8); beat(b, {"K": "x.....x.....x...", "S": "................" if i % 4 < 3 else "........x...x.xx", "n": "x.......x......."}, BAR["sky"] / 16, at("sky", i))
        if i % 8 == 0: drum(b, at("sky", i), "c"); b.put(M.howl(2.6, 45, 4, 1), at("sky", i + 6), .16, .3, .4)
    return b.out(1.6, 3400, 1.3)
def sky_horde():
    b = new("sky", 24, 124); N = R("sky", *[S3, S4, S3, S2, S4, S4, S3, S3] * 3); guitars(b, N, .38, "fuzz", .75, lag=.4); bass(b, N, .55, 6); guitars(b, R("sky", *["24d - - - 25d - - - 26d - - - 25d - - -"] * 24), .1, "fuzz", .9)
    for i in range(24): tribe(b, i, .85, i // 4); beat(b, {"k": "xxx.xxx.xxx.xxx.", "S": "....x.......x..." if i % 8 < 6 else "x.x.x.x.x.x.x.x.", "C": "x.......x.......", "n": "......x..x......"}, BAR["sky"] / 16, at("sky", i), .9)
    for i in range(0, 24, 4): b.put(M.siren(3.5, 62 + i % 5, 9), at("sky", i + 1), .12, (-.8, .8)[i // 4 % 2], .3); b.put(M.howl(1.7, 50, -7, 1), at("sky", i + 3), .15, (.7, -.7)[i // 4 % 2], .4)
    return b.out(1.6, 3600, 1.35)
BEDS = {f.__name__: f for f in (pit_calm, pit_few, pit_many, pit_horde, maze_calm, maze_few, maze_many, maze_horde, sky_calm, sky_few, sky_many, sky_horde)}
# ---- between the strengths, one bar long each; `clear` rings
class Sting:
    def __init__(s, z, n, tail): s.n, s.name, s.marks = BAR[z] * n, z, []; s.b = k.Bus(s.n, tail=tail)
    def out(s): return s.b.out(1.6, 3600, 1.2)
KIND = {"pit": "beast", "maze": "razor", "sky": "fuzz"}
def opens(z, seed):
    """somebody has seen you: a slap, a scrape, and the drummer throws himself at the first beat"""
    k.seed(seed); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = Sting(z, 1, .5); b = s.b; N = R(z, "0o - - - - x x x _ _ _ _ 1m 1m 1m 1m"); guitars(b, N, .42, KIND[z]); bass(b, N if z != "maze" else down(N), .5); drum(b, 0, "C"); beat(b, {"K": "x...............", "S": "x.......x.x.xxxx", "1": "......xx........", "3": "............x.x."}, BAR[z] / 16); s.marks = [[0, "slap"]]; return s
def more(z, seed):
    k.seed(seed); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = Sting(z, 1, .5); b = s.b; N = R(z, "6o - 0m 0m 6o - 0m 0m 6o - 5o - 3o - 1o -"); guitars(b, N, .42, KIND[z]); bass(b, N if z != "maze" else down(N), .5); beat(b, {"K": "x.xxx.xxx.x.x.x.", "S": "x...x...x.x.xxxx", "C": "x...x...x......."}, BAR[z] / 16); b.put(M.squeal(1.1, 84, 12, 10), 2, .16, .5, .3); return s
def clear(z, seed):
    """the last one falls: one great chord, and it is allowed to ring"""
    k.seed(seed); M._seed.__setitem__(0, k.rng.integers(1 << 30)); s = Sting(z, 2, 3.5); b = s.b; N = read("3o - 1o - 0w " + "- " * 27, BAR[z] / 16, ROOT[z])[0]; guitars(b, N, .4, KIND[z], wet=.25); bass(b, N if z != "maze" else down(N), .5); t = 4 * BAR[z] / 16
    for h, q in (("K", 0), ("S", 0), ("K", t / 2), ("S", t / 2), ("K", t), ("C", t), ("c", t), ("4", t)): drum(b, q, h)
    b.put(M.feedback(4, ROOT[z] + 36, .2), t + 10, .09, .4, .5); s.marks = [[t, "chord"]]; return s
SCENES = {f"{z}_{n}": (lambda f=f, z=z, q=q: f(z, q)) for i, z in enumerate(BAR) for n, f, q in (("open", opens, 130 + i), ("up", more, 140 + i), ("clear", clear, 150 + i))}
CALM = {"pit_calm", "maze_calm", "sky_calm"}; AIM = {**{n: -27 for n in CALM}, **{n: -20 for n in BEDS if n.endswith("few")}, **{n: -17 for n in BEDS if n.endswith("many")}, **{n: -15.5 for n in BEDS if n.endswith("horde")}, **{n: -16 for n in SCENES}}
LIKE = {"pit_many": ("blood_and_thunder", 11, 93), "pit_horde": ("blood_and_thunder", 107, 176), "maze_many": ("raining_blood", 44, 120), "maze_horde": ("raining_blood", 158, 203), "sky_calm": ("through_silver", 17, 95), "sky_few": ("through_silver", 164, 225), "sky_many": ("through_silver", 225, 328), "sky_horde": ("through_silver", 328, 421)}
DESK = {**{n: (*v, .85) for n, v in LIKE.items()}, "sky_calm": ("through_silver", 17, 95, .7), "pit_few": ("blood_and_thunder", 11, 93, .8), "maze_few": ("raining_blood", 44, 120, .75), **{f"{z}_{n}": (*q, .7) for z, q in (("pit", ("blood_and_thunder", 11, 93)), ("maze", ("raining_blood", 44, 120)), ("sky", ("through_silver", 225, 328))) for n in ("open", "up", "clear")}}
WHEN = {"bar": BAR, "zones": [[11, "pit"], [26, "maze"], [35, "sky"]]}
