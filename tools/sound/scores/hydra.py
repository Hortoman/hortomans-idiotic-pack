"""The pale hydra, from the shaft of daylight to the puddle. His two songs (2027-01-01) gave speed, weight, colour and build (cards/); every note is written here.
 Yekteniya V     a litany: half a minute of men alone, then a wall at 120 that hardly breathes (1 dB between loud and soft), held notes creeping a half tone and a tone over the lowest string, the voices on top of it
 Rebirth         72, as wide as a cave, notes held one to two seconds; twice it falls away to one note that lies for seven; between them surges at 115, and one grinder with three quarters of its weight under 150 Hz
THE SEAM: there is one theme of eight notes, and it is cut lengthwise like the animal. Whole while it is whole; four voices one after the other when the head is a mouth four ways; when the neck parts the notes are dealt out,
 first to the right guitar, second to the left, and only both together are the theme; a head that hangs leaves holes where its notes were; each twin gallops with its own four notes, one high and one low, out of step;
 and when they have eaten each other the two halves lie on each other for the first time, and dissolve.
No bones, clicks or wood in the fights: the chattering teeth are its warning (who runs when they stop gets away), so that place is left to them. No throats either: the chant is strings through the shape of a mouth, nobody sang."""
import numpy as np
import kit as k, metal as M
from metal import read, bars, down, guitars, bass, beat, drum
from score import Palette, Scene
P = Palette(root=33, drive=9, dark=4000, space=4.)
ROOT = 33; TH = (0, 3, 1, 6, 5, 1, -1, 0); RIGHT, LEFT = TH[::2], TH[1::2]
def seed(n): k.seed(n); M._seed.__setitem__(0, k.rng.integers(1 << 30))
def new(ticks, n): seed(n); return k.Bus(ticks, True)
def R(bar, root, *words): return bars(*[read(w, bar / 16, root) for w in words])
def word(*q): return " ".join(q)
def long_(notes, each, root, kind="o", t=0, up=0): return [[t + i * each, each, root + n + up, kind] for i, n in enumerate(notes) if n is not None]
def trem(notes, each, root, t=0, step=1.25, kind="s", up=12):
    """one string picked so fast that it stands still: what both bands do instead of a riff"""
    return [[t + i * each + j * step, step, root + n + up, kind] for i, n in enumerate(notes) if n is not None for j in range(int(round(each / step)))]
# ---- the men who are not there
def chant(b, line, gain=.2, pan=0., wet=.75, vowels="oau", men=3, under=None, dull=2600.):
    """[(tick, midi), ..., (end, None)]: real strings that are held and never picked, pushed a little, then through the shape of a mouth (VOW in kit.py), a new vowel on each syllable. Every man a little off and a little late.
    under: a second choir that stays on this note, as the bass of an orthodox choir does"""
    T0, T1 = line[0][0], line[-1][0]; n = int((T1 - T0) * k.TICK); tt = np.linspace(0, 1, 500); tick = T0 + tt * (T1 - T0); base = line[0][1]; notes = [q for q in line if q[1] is not None]; out = np.zeros((2, n))
    for w in range(men + (2 if under else 0)):
        low = under and w >= men; late = k.rng.uniform(-.5, 1.3); c = np.zeros(500)
        if not low:
            for (_, m0), (t1, m1) in zip(notes, notes[1:]): c += (m1 - m0) / (1 + np.exp(-np.clip((tick - t1 - late) / .9, -40, 40)))
        c += .07 * np.sin(2 * np.pi * k.rng.uniform(4.2, 5.2) * tt * n / k.SR + k.rng.uniform(0, 6)) + k.rng.normal(0, .07); y = M.hold(under if low else base, n / k.SR, lambda u: np.interp(u, tt, c)); y = M._down48(y, n); y = np.tanh(y / (y.std() + 1e-9) * 1.7); y = y + .05 * k.noise(n) * np.abs(y)
        mouth = {v: sum(k.bp(y, f * .84, f * 1.19, 1) * g for f, g in zip(k.VOW[v], (1, .75, .3))) + .25 * k.lp(y, 260) for v in set(vowels)}; z = np.zeros(n); dip = np.ones(n); x = T0 + np.arange(n) / k.TICK
        for i, (t, _) in enumerate(notes):
            e = notes[i + 1][0] if i + 1 < len(notes) else T1; a = 1 / (1 + np.exp(-np.clip((x - t - late) / .5, -40, 40))) if i else 1.; o = 1 / (1 + np.exp(-np.clip((x - e - late) / .5, -40, 40))) if i + 1 < len(notes) else 0.; z += mouth[vowels[i % len(vowels)]] * (a - o)
            if i: dip *= 1 - .6 * np.exp(-((x - t - late + .4) / .9) ** 2)
        z = k.lp(z, dull) * dip; z /= np.sqrt((z ** 2).mean()) + 1e-9; q = (w - (men - 1) / 2) * .35 if not low else (-.3, .3)[w - men]; out += np.stack([z * min(1, 1 - q), z * min(1, 1 + q)]) * (.8 if low else 1)
    return b.put(out / (men + 1) ** .5 * .16 * k.ad(n, min(.5, n / k.SR / 5), min(1.4, n / k.SR / 4)) * gain * 2.2, T0, 1., pan, wet)
def says(t, B, notes, end=None, root=45):
    """a litany speaks on one note and only bends at the end. notes: [(beats, half tones)]"""
    out = []
    for q, m in notes: out.append((t, root + m)); t += q * B / 4
    return out + [(end or t, None)]
def water(b, v=1.):
    b.held(lambda s: k.lp(k.noise(int(s * k.SR)), 1500) * (.5 + .5 * k.wander(int(s * k.SR), 2.2)), .035 * v, -.7, .5); b.held(lambda s: k.bp(k.noise(int(s * k.SR)), 500, 2400) * k.wander(int(s * k.SR), 7) ** 2, .03 * v, .8, .5)
    for _ in range(int(b.n / k.TICK / 46)): b.put(k.drip(k.rng.uniform(600, 1500)), k.rng.uniform(0, b.n / k.TICK), k.rng.uniform(.05, .16) * v, k.rng.uniform(-.9, .9), 1.)
# ---- before and after
def cave():
    """it lies in the light. Somebody is holding a service for it very far up the shaft"""
    L = 1320; b = new(L, 310); b.held(lambda s: k.wind(int(s * k.SR), 110, 620, .15), .14, 0, .6); b.held(lambda s: k.ground(k.hz(33), s, .7), .1, 0, .1); water(b)
    chant(b, says(60, 48, [(6, 0), (2, 1), (4, 0), (4, -2)]), .22, -.2, 1., under=33, dull=1500); chant(b, says(400, 48, [(5, 0), (1, 3), (2, 1), (6, 0)]), .24, .25, 1., under=33, dull=1600)
    chant(b, says(740, 48, [(6, 0), (1, 3), (1, 1), (2, 6), (5, 5)]), .26, -.1, 1., under=33, dull=1800); chant(b, says(1060, 48, [(3, 1), (3, -1), (8, 0)]), .22, .2, 1., under=33, dull=1500)
    for i, t in enumerate((250, 690, 1010)): b.put(M.bow(57 + i, 2.4, .8, -1.5, .8, 1400), t, .05, (-.6, .6, 0)[i], 1.)
    return b.out(6, 2600, .9)
def rest():
    """nothing is left that could be called it. The same voices, and they come to rest on a clean fifth"""
    L = 1200; b = new(L, 311); b.held(lambda s: k.wind(int(s * k.SR), 140, 900, .15), .13, 0, .6); water(b, 1.3)
    for t, m, u in ((40, [(4, 0), (2, 3), (2, 2), (6, 0)], 33), (460, [(4, 7), (2, 5), (2, 3), (6, 2)], 33), (850, [(3, 3), (3, 2), (7, 0)], 40)): chant(b, says(t, 48, m), .24, 0, 1., "ou", under=u, dull=1900)
    for t in (330, 750, 1130): [b.put(M.clean(m, 4, 2400), t + j * 12, .1, (-.3, 0, .3)[j], 1) for j, m in enumerate((57, 64, 69))]
    return b.out(6, 2800, .9)
# ---- the bodies
def whole():
    """1, whole: Rebirth's first minute and a half. Two chords a bar, as wide as the cave, and the theme in one piece"""
    B = 66; b = new(B * 16, 322); at = lambda i, s=0: i * B + s * B / 16
    N = long_(TH, B / 2, ROOT, "w") + long_(TH, B / 2, ROOT, "w", at(4)) + [[at(8), B * 1.5, 36, "w"], [at(9, 8), B / 2, 34, "w"], [at(10), B * 1.5, 39, "w"], [at(11, 8), B / 2, 38, "t"]] + long_(TH, B / 2, ROOT, "w", at(12)); guitars(b, N, .42, "razor", 1., wet=.2); bass(b, N, .46, 2.5); M.drone(b, 33, .16, "razor", (0, 7, 12), wet=.25)
    up = trem(TH, B / 2, ROOT + 12, at(4), 1.375) + trem(TH, B / 2, ROOT + 12, at(12), 1.375); guitars(b, up, .15, "razor", .95, wet=.4)
    M.lead(b, [(at(8), 64), (at(9, 8), 63), (at(10), 70), (at(11, 8), 69), (at(12), 64), (at(12, 12), None)], .15, "razor", .4, .5, .35)
    for i in range(16):
        if 8 <= i < 12: beat(b, {"K": "x.........x.....", "S": "........x.......", "4": "............x.xx" if i % 2 else ".", "n" if i == 8 else "r": "x.......x......."}, B / 16, at(i), 1., .22); continue
        beat(b, {"K": "x.....x...x....." if i % 2 == 0 else "x.....x.x.....x.", "S": "....x.......x...", "r": "x...x...x...x..."}, B / 16, at(i), 1., .2)
        if i >= 12 or 4 <= i < 8: beat(b, {"k": "..x.x.x.x.x.x.x."}, B / 16, at(i), .6)
        if i % 4 == 3: beat(b, {"3": "........x.x.....", "4": "............xxxx"}, B / 16, at(i), .85)
        if i % 4 == 0: drum(b, at(i), "C")
    chant(b, says(at(8), B, [(6, 0), (2, 1), (5, 3), (3, 1)]), .2, 0, .8, under=33); return b.out(3.2, 4200, 2.)
def blast(b, step, t, v=.5): beat(b, {"s": ".x.x.x.x.x.x.x.x"}, step, t, v, .1)          # the snare after every foot, half as loud: fast enough to be a surface, as in both songs, and not a bounce
def four():
    """2, one mouth, four ways: the wall of Yekteniya. The theme comes in from four sides, a bar apart, and over it the litany"""
    B = 40; b = new(B * 32, 313); at = lambda i, s=0: i * B + s * B / 16; N = []
    for i in range(0, 32, 8):
        if i in (0, 24): N += long_(TH, B, ROOT, "w", at(i))
        elif i == 8: N += long_((0, 0, 1, 2, 0, 0, 2, 1), B, ROOT, "w", at(i))
        else: N += long_((1, 2, 1, 2, 3, 2, 1, -1), B, ROOT, "w", at(i))
    guitars(b, N, .42, "beast", .9, wet=.1); bass(b, N, .55, 3.5); M.drone(b, 33, .2, "beast", (0, 7, 12))
    for j, (s, up) in enumerate(((-1, 12), (1, 12), (-1, 24), (1, 24))):          # four quarters of one mouth
        for i in (8, 24): q = [(TH[n - j] if n - j >= 0 else None) for n in range(8)]; guitars(b, trem(q, B, ROOT, at(i), 1.25, up=up), .1 if up == 24 else .14, "razor", (.95, .95, .5, .5)[j], sides=(s,), wet=.3)
    for i in range(32):
        part = i // 8; kick = ("x.x...x.x.x...x.", "x.x.x.x.x.x.x.x.", "xxxxxxxxxxxxxxxx", "x.x.x.x.x.x.x.x.")[part]; sn = ("........x.......", "....x.......x...", "....x.......x...", "....x.......x...")[part]
        if i % 8 == 7: beat(b, {"k": "x.x.x.x.x.x.x.x.", "s": "....x.....x.x.xx", "3": "........xx......", "4": "..........xxxxxx"}, B / 16, at(i), 1., .15)
        else: beat(b, {"k": kick, "S": sn, "r" if part % 2 else "n": "x...x...x...x..."}, B / 16, at(i), 1., .12)
        if part in (1, 2, 3) and i % 8 != 7: blast(b, B / 16, at(i), .55 if part == 2 else .42)
        if i % 4 == 0: drum(b, at(i), "cC"[i // 4 % 2])
    for i, line in ((0, [(8, 0), (4, 1), (4, 0), (6, 0), (2, 3), (6, 1)]), (16, [(7, 7), (1, 8), (8, 7), (4, 10), (4, 8), (7, 7)]), (24, [(8, 0), (4, 3), (4, 1), (8, 6), (7, 5)])): chant(b, says(at(i), B, line), .56 if i == 16 else .47, 0, .5, men=4, under=33 if i != 16 else 45, dull=3200)
    return b.out(2.6, 4000, 2.8)
def two(both=True):
    """3, two heads: Rebirth's surge. One asks on the right, the other answers on the left; in the last eight bars they begin to agree. One head hangs: the same music with holes in it, and nobody fills them"""
    B = 42; n = 32 if both else 16; b = new(B * n, 314 if both else 315); at = lambda i, s=0: i * B + s * B / 16; NR, NL = [], []
    def deal(t, each, kind="w", up=0):
        for i, m in enumerate(TH): (NL if i % 2 else NR).append([t + i * each, each * (1.12 if each > 20 else 1), ROOT + m + up, kind])
    for i in range(0, 8 if both else 16, 4): deal(at(i), B / 2)
    if both:
        for i in range(8, 16, 8): deal(at(i), B, "w")
        for i in range(16, 24, 2): deal(at(i), B / 4, "o")
        NR += long_(TH, B, ROOT, "w", at(24)); NL += long_(TH, B, ROOT, "w", at(24))
        guitars(b, NL, .42, "beast", .95, sides=(-1,), wet=.12)
    guitars(b, NR, .42, "razor", .95, sides=(1,), wet=.12 if both else .35); bass(b, NR + (NL if both else []) if not both else sorted([q for q in NR if q[0] < at(24)] + NL), .5, 3); M.drone(b, 33, .2, "razor" if both else "tomb", (0, 7) if both else (0, 1))
    if both: guitars(b, trem(RIGHT, B, ROOT, at(8), 1.3125, up=12) + trem(RIGHT, B, ROOT, at(12), 1.3125, up=12) + trem(TH, B, ROOT, at(24), 1.3125, up=12), .15, "razor", .9, sides=(1,), wet=.3); guitars(b, trem(LEFT, B, ROOT, at(10), 1.3125, up=12) + trem(TH, B, ROOT, at(24), 1.3125, up=19), .15, "beast", .9, sides=(-1,), wet=.3)
    else: M.lead(b, [(at(0, 8), 64), (at(2), 61), (at(4, 8), 63), (at(6), 57), (at(7, 8), None)], .2, "tomb", -.5, .7, .6); M.lead(b, [(at(8, 8), 67), (at(10), 64), (at(12, 8), 63), (at(14), 56), (at(15, 8), None)], .2, "tomb", -.5, .7, .6)
    for i in range(n):
        if not both: beat(b, {"K": "x.......x.x.....", "S": "................" if i % 2 else "........x.......", "4": "............x.x." if i % 2 else ".", "r": "x...x...x...x..."}, B / 16, at(i), .9, .25)
        elif i % 8 == 7: beat(b, {"k": "x.x.x.x.x.x.x.x.", "s": "....x...x.x.xxxx", "2": "x.x.............", "4": "........x.x.x.x."}, B / 16, at(i))
        else: beat(b, {"k": "xxxxxxxxxxxxxxxx" if i >= 24 or 8 <= i < 16 else "x.x.x.x.x.x.x.x." if i < 8 else "x...x.x.x...x.x.", "S": "....x.......x...", "r" if i >= 8 else "h": "x...x...x...x..."}, B / 16, at(i), 1., .12)
        if both and i >= 8 and i % 8 != 7: blast(b, B / 16, at(i), .55 if i >= 24 else .42)
        if i % 4 == 0: drum(b, at(i), "cC"[i // 4 % 2])
    if both:
        for i, (m, q) in enumerate(((0, .6), (7, -.6), (1, .6), (8, -.6))): chant(b, says(at(8 + 2 * i), B, [(4, m), (2, m + 1), (2, m)]), .44, q, .5, men=3, dull=3000)          # one choir on each side
        chant(b, says(at(24), B, [(8, 0), (8, 3), (8, 6), (7, 5)]), .48, 0, .5, men=4, under=45, dull=3000)
    return b.out(2.6 if both else 4.2, 4100, 2.4 if both else 1.6)
def chest():
    """4, the hollow: Rebirth's grinder, three quarters of it under 150 Hz, chewing in threes, and a service held inside the ribs that breathes in every fourth bar"""
    B = 44; b = new(B * 32, 316); at = lambda i, s=0: i * B + s * B / 16
    G = ["0o - - 0o - - 1o - - 1o - - 6t - 5t -", "0o - - 0o - - 1o - - - - - - - - -", "-1o - - -1o - - 0o - - 0o - - 3o - 1o -", "0d - - - - - - - 1d - - - - - - -"]; H = ["0w - - - - - - - 3w - - - - - - -", "1w - - - - - - - 6t - - - - - - -", "5w - - - - - - - 1w - - - - - - -", "-1w - - - - - - - 0w - - - - - - -"]
    F = G * 2 + H * 2 + G * 2 + H * 2; N = R(B, ROOT, *F); guitars(b, N, .42, "fuzz", .8, wet=.1); bass(b, N, .72, 5); M.drone(b, 33, .24, "fuzz", (0, 1, 12)); M.drone(b, 28, .1, "tomb", (0, 12))
    for a in (8, 24): guitars(b, trem(TH, B / 2, ROOT, at(a), 1.375, up=12) + trem(TH, B / 2, ROOT, at(a + 4), 1.375, up=13 if a == 24 else 12), .15, "razor", .9, wet=.3)
    for i in range(32):
        g = F[i] in G
        beat(b, {"K": "x..x..x..x..x.x." if g else "x.x.x.x.x.x.x.x.", "S": "........x......." if g else "....x.......x...", "4": "...x..x..x..xxxx" if i % 4 == 3 else "x.....x.....x..." if g else ".", "n" if g else "r": "x.......x......." if g else "x...x...x...x..."}, B / 16, at(i), 1., .12)
        if i >= 16 and not g: beat(b, {"k": ".x.x.x.x.x.x.x.x"}, B / 16, at(i), .7)
        if not g: blast(b, B / 16, at(i), .5)
        if i % 4 == 0: drum(b, at(i), "C")
        if i % 8 == 3: x = M.swell([45, 46, 51], 2.1, "a", "o", 3, attack=.05)[::-1]; b.put(x * np.linspace(.1, 1, len(x)) ** 1.5, at(i + 1) - 42, .3, 0, .5)          # it breathes in
    for a, m in ((0, 0), (16, 1)): chant(b, says(at(a), B, [(6, m), (2, m + 1), (8, m), (4, m + 3), (4, m + 1), (7, m)]), .4, 0, .9, "ou", men=4, under=33, dull=1500)
    for a in (8, 24): chant(b, says(at(a), B, [(4, 7), (4, 10), (4, 8), (4, 13), (8, 12), (7, 7)]), .54, 0, .6, "oa", men=4, under=45, dull=3400)
    return b.out(2.4, 3600, 2.8)
def twins(quarrel=False):
    """a half each: two bands on one field. The run of a twin is 18 ticks with a foot at 0 and at 9, so a beat is 9 ticks. Right: its four notes high, left: its four low and always late. When they have had enough of each other the left one counts in three against four"""
    B = 36; n = 24 if quarrel else 32; b = new(B * n, 318 if quarrel else 317); at = lambda i, s=0: i * B + s * B / 16; L = B * n; NR = [[t, B, ROOT + 2 + RIGHT[i % 4], "w"] for i, t in enumerate(range(0, L, B))]; each = 27 if quarrel else B; lag = 2.25 if not quarrel else 0.; NL = [[t, each, ROOT - 2 + LEFT[i % 4], "w"] for i, t in enumerate(range(0, L, each))]
    guitars(b, [[t, l, m + 12, "o"] for t, l, m, _ in NR], .3, "razor", .95, sides=(1,), wet=.1); guitars(b, NL, .42, "beast", .95, sides=(-1,), late=lag, wet=.1); hi = [q for i in range(0, n, 4) for q in trem(RIGHT, B, ROOT + 2, at(i), 1.125, up=24)]; lo = [q for i, t in enumerate(range(0, L, each)) for q in trem([LEFT[i % 4]], each, ROOT - 2, t, 1.125, up=12)]
    guitars(b, [q for q in hi if q[0] >= at(8)], .12, "razor", .8, sides=(1,), wet=.3); guitars(b, [q for q in lo if quarrel or q[0] >= at(16)], .15, "beast", .8, sides=(-1,), late=lag, wet=.25); bass(b, NL, .5, 4); M.drone(b, 31, .17, "beast", (0, 1, 12) if quarrel else (0, 7, 12))
    for i in range(n):
        if i % 8 == 7: beat(b, {"k": "x.x.x.x.x.x.x.x.", "s": "x.x.x.x.xxxxxxxx", "4": "x...x...x.x.x.x."}, B / 16, at(i))
        else: beat(b, {"k": "x.x.x.x.x.x.x.x." if i % 8 < 4 and not quarrel else "xxxxxxxxxxxxxxxx", "S": "....x.......x..." if i % 16 < 8 and not quarrel else "..x...x...x...x.", "4": "x...x...x...x..." if i < 8 or quarrel else ".", "n" if quarrel else "r": "x...x...x...x..."}, B / 16, at(i), 1., .1)
        if i % 4 == 0: drum(b, at(i), "cC"[i // 4 % 2])
    for i in range(0, n, 8): chant(b, says(at(i), B, [(4, RIGHT[j] + 14) for j in range(4)]), .3, .7, .45, "ae", men=2, dull=3800); chant(b, [(t + 14, m) for t, m in says(at(i + 3), B, [(4, LEFT[j] - 2) for j in range(4)])], .34, -.7, .45, "ou", men=3, dull=2200)
    if quarrel: [b.put(M.siren(3, 60 + 3 * i, 7, 1.5), at(4 + 8 * i), .1, (-.8, .8)[i % 2], .3) for i in range(3)]
    return b.out(2., 4200, 2.6)
BEDS = {"cave": cave, "whole": whole, "four": four, "two": two, "one": lambda: two(False), "chest": chest, "twins": twins, "quarrel": lambda: twins(True), "rest": rest}

# ---- the moments
def band(s, words, step, root, kind, t=0, g=.45, low=0, **q): N = [[a + t, *r] for a, *r in read(words, step, root)[0]]; guitars(s.b, N, g, kind, **q); bass(s.b, down(N, low), .55); return s
def ring(s, notes, t, sec, root=ROOT, kind="beast", g=.44, **q): N = [[t, sec * 20, root + n, c] for n, c in notes]; guitars(s.b, N, g, kind, **{"wet": .25, **q}); bass(s.b, N[:1], .5); return s
def free(name, n, marks, tail=3.):
    s = Scene.__new__(Scene); s.p, s.n, s.name, s.ev = P, n, name, marks; s.b = k.Bus(n, tail=tail); s.marks = [list(m) for m in marks]; return s
def blow(b, t, v=1., deep=True): b.put(k.boom(2.2, 33), t, .7 * v, 0, .3); drum(b, t, "C", v); drum(b, t, "K", 1.2 * v); drum(b, t, "4", v)
def snap(b, t, v=1., i=0):
    """one staple out of it: a wire that lets go, on a guitar"""
    drum(b, t, "S", .8 * v); b.put(M.voice(.5, 76 - 2 * (i % 4), lambda u: -20 * u ** .6), t, .32 * v, (-.6, .6)[i % 2], .35)
def tear(b, t, sec, v=.8): n = int(sec * k.SR); b.put(k.norm(k.bp(k.noise(n), 180, 2400) * k.wander(n, 20) ** 2) * k.ad(n, .01, sec * .6), t, v, 0, .3); b.put(M.voice(sec, 45, lambda u: 9 * u + .6 * np.sin(u * sec * 60)), t, .3 * v, .3, .3)
def wake():
    """a small hand moves; it fills two lungs that were never finished; the service overhead stops in the middle of a word. Then the roar"""
    seed(330); s = Scene("hydra", "1:wake", P, tail=2.5); b = s.b; r = s.at("roar"); chant(b, [(0, 45), (22, 46), (34, 45), (46, None)], .1, 0, 1., under=33, dull=1500); b.put(M.tom(48, .6), s.at("twitch"), .5, .3, .6)
    for t in (30, 52, 72, 86, 96, 104): b.put(M.tom(46, .5), t, .5, 0, .25); b.put(M.tom(42, .45), t + 3.4, .36, 0, .25)
    M.drone(b, 33, .1, "tomb", (0, 1), lambda u: 6 * u ** 2.5, a=30, z=r - 3); M.drone(b, 45, .12, "razor", (0, 1), lambda u: 6 * u ** 2, a=72, z=r - 3); [b.put(M.bow(50 + 3 * i, 1.4, 1.2, 2, .15, 2200), t, .26, (-.5, .5)[i], .6) for i, t in enumerate(s.all("creak"))]; s.toward(r, 44, .5, .7).hush(r, 3); s.mark(r, "roar"); seed(331)
    blow(b, r); ring(s, ((0, "w"),), r, 1.65, kind="razor"); N = [[r + 16.5, 16.5, ROOT + 3, "w"]]; guitars(b, N, .44, "razor", wet=.2); beat(b, {"4": "x.x.xxxx"}, 4.125, r + 0, .8); chant(b, [(r, 57), (r + 16, 60), (r + 36, None)], .5, 0, .6, "a", men=4, under=45, dull=3600); return s
def crack():
    """three blows from inside, two rows of staples, and the snout opens along the wrong line: one chord that becomes four"""
    seed(332); s = Scene("hydra", "1:crack", P, tail=2.5); b = s.b; o = s.at("burst")
    for i, t in enumerate(s.all("hit")): drum(b, t, "4", 1. + .15 * i); drum(b, t, "K"); b.put(k.boom(1., 40), t, .5 + .1 * i, 0, .2); ring(s, ((TH[i], "o"),), t, .55, kind="razor", g=.3 + .05 * i)
    for j, t in enumerate(s.all("staples_head")): [snap(b, t + 2 * i, .55 + .2 * j, i + j) for i in range(4)]
    M.drone(b, 33, .2, "razor", (0, 7), lambda u: 5 * u ** 2, a=0, z=o - 3); s.toward(o, 24, .5, .8).hush(o, 3); s.mark(o, "burst"); seed(333); blow(b, o); tear(b, o, 1., .6)
    for i, (m, q, kd) in enumerate(((0, -1, "beast"), (6, 1, "beast"), (13, -1, "razor"), (19, 1, "razor"))): guitars(b, [[o + 5 * i, 42 - 5 * i, ROOT + m, "s" if m > 12 else "o"]], .3, kd, (.95, .95, .45, .45)[i], sides=(q,), wet=.25)
    bass(b, [[o, 42, ROOT, "s"]], .6); beat(b, {"4": "x...x...x.x.x.xx", "K": "x...x...x...x..."}, 2.5, o + 13, .9); chant(b, [(o + 2, 52), (o + 20, 51), (o + 46, None)], .5, 0, .6, "ae", men=4, under=45, dull=3600); return s
def climb():
    """down, and you on it: 39 ticks of falling, then 320 in which the stakes must come out. Rebirth falls away to one note here, twice. A heart that doubles and doubles again, the string under it climbs, and at the end of it it gets up"""
    F, L = 39, 320; seed(334); s = free("climb", F + L, [(26, "thud")], 1.); b = s.b; guitars(b, [[2, 24, ROOT + 6, "w"]], .36, "razor", sag=lambda t: -(max(0, t - 2) / 24) ** 1.6 * 11, wet=.2); drum(b, 2, "C"); b.cut(24.5, 26, .01); blow(b, 26, 1.1); ring(s, ((0, "w"),), 26, 3.4, kind="tomb", g=.34)
    M.drone(b, 33, .2, "tomb", (0, 7), lambda u: 0 * u, a=34, z=F + L - 2); M.drone(b, 45, .15, "razor", (0, 1), lambda u: 12 * u ** 2, a=F + 70, z=F + L - 2); M.lead(b, [(F + 30, 57), (F + 74, 60), (F + 118, 58), (F + 162, 63), (F + 206, 62), (F + 250, 58), (F + 284, 56), (F + 306, None)], .18, "razor", -.2, .6, .4)
    chant(b, says(F + 26, 44, [(5, 0), (1, 3), (1, 1), (8, 0)]), .2, .2, .9, under=33, dull=1700); chant(b, says(F + 200, 44, [(4, 3), (2, 6), (3, 5), (1, 6)]), .32, -.1, .8, under=33, dull=2600)
    t = F + 6.
    while t < F + L - 4:
        u = (t - F) / L; gap = 22 if u < .4 else 15 if u < .66 else 11 if u < .85 else 5.5; v = .5 + .5 * u; b.put(M.tom(46, .5), t, v, 0, .15); b.put(M.tom(42, .45), t + min(3.6, gap * .4), v * .7, 0, .15); drum(b, t, "K", .25 + .7 * u)
        if u > .66: drum(b, t, "3", .3 + .5 * u)
        t += gap
    s.toward(F + L, 60, .5, .7); b.cut(F + L - 1.5, F + L + 30, .02); return s
def rise():
    """too slow"""
    seed(335); s = Scene("hydra", "2:rise", P, tail=2.); b = s.b; r = s.at("roar"); b.put(M.bow(45, 1.05, 1.4, 7, .1, 2400), 1, .5, 0, .4); [drum(b, t, "4", .5 + .06 * i) for i, t in enumerate(np.linspace(3, 18, 8))]; s.toward(r, 20, .5, .8).hush(r, 2); s.mark(r, "roar"); blow(b, r); ring(s, ((1, "w"),), r, .8, kind="beast"); guitars(b, [[r + 15, 15, ROOT, "w"]], .44, "beast", wet=.2); beat(b, {"4": "x.x.x.xxxxxx"}, 2.5, r); return s
def neck():
    """the neck parts under you: staples fly from the nape down, and what was one guitar in the middle goes left and right"""
    seed(336); s = Scene("hydra", "2:split", P, tail=2.5); b = s.b; r = s.at("roar"); tear(b, 0, 2.4, .7); drum(b, 0, "C"); drum(b, 0, "4")
    for j, t in enumerate(s.all("staples_neck")): [snap(b, t + 2 * i, .5 + .15 * j, i + j) for i in range(6)]; drum(b, t, "K"); drum(b, t, "3")
    for q, u in ((1, 7), (-1, -5)): guitars(b, [[0, r - 3, ROOT + 3, "o"]], .34, "razor" if q > 0 else "beast", .95, sides=(q,), sag=lambda t, u=u: u * (np.clip(t / (r - 3), 0, 1)) ** 1.6, wet=.2)
    bass(b, [[0, r - 3, ROOT, "s"]], .5); s.toward(r, 30, .5, .8).hush(r, 3); s.mark(r, "roar"); seed(337); blow(b, r); t = r
    for i, m in enumerate(TH[:4]): guitars(b, [[t, 11, ROOT + m, "w"]], .44, "beast" if i % 2 else "razor", .95, sides=(-1 if i % 2 else 1,), wet=.2); drum(b, t, "K"); drum(b, t, "4"); t += 10.5
    bass(b, [[r, 40, ROOT, "s"]], .55); chant(b, [(r, 57), (r + 21, 58), (r + 40, None)], .4, .7, .5, "a", men=3, dull=3600); chant(b, [(r + 10, 51), (r + 31, 52), (r + 42, None)], .4, -.7, .5, "a", men=3, dull=3000); return s
def ribs():
    """the chest: laces, a burst, it throws you; then it breathes in, for a second and a half the whole cave is drawn into it, and the hollow speaks"""
    seed(338); s = Scene("hydra", "3:split", P, tail=2.5); b = s.b; o, i0, r = s.at("burst"), s.at("inhale"), s.at("roar"); tear(b, 1, 1., .8); [snap(b, s.at("laces") + 2.2 * i, .6, i) for i in range(5)]; M.drone(b, 33, .22, "beast", (0, 7), lambda u: 6 * u, a=0, z=o - 1.5); b.cut(o - 1.5, o, .01); s.mark(o, "burst"); blow(b, o); ring(s, ((0, "w"), ), o, 2.2, kind="fuzz", g=.4, sag=lambda t: -(max(0, t - o) / 44) ** 1.5 * 5); drum(b, s.at("throw"), "4", 1.2); drum(b, s.at("throw"), "S")
    x = M.swell([45, 46, 51, 57], (r - i0) / 20, "a", "u", 4, attack=.05)[::-1]; b.put(x * np.linspace(.05, 1, len(x)) ** 1.4, i0, .7, 0, .5); b.put(k.breath((r - i0) / 20, True, 1.4), i0, .5, 0, .3); s.toward(r, r - i0, .35, .5).hush(r, 3); s.mark(r, "roar"); seed(339)
    blow(b, r, 1.1); band(s, "0o - - 0o - - 1o -", 2.75, ROOT, "fuzz", r, .46, wet=.15); [drum(b, r + 2.75 * q, h) for q, h in ((3, "K"), (3, "4"), (6, "K"), (6, "4"))]; chant(b, [(r, 57), (r + 11, 64), (r + 24, None)], .55, 0, .6, "oa", men=5, under=45, dull=3600); return s
def parting():
    """it tears in two: both halves fall, and it is over. Three seconds of nothing. One twitches. Then one wails high, and the other low"""
    seed(340); s = Scene("hydra", "4:split", P, tail=2.); b = s.b; o, f, tw = s.at("burst"), s.at("thud"), s.at("twitch"); w1, w2 = s.all("wail"); tear(b, 2, 1.2, .9); ring(s, ((0, "w"),), 0, 1.2, kind="fuzz", sag=lambda t: 7 * (t / 24) ** 1.4); beat(b, {"4": "x.x.x.xxxxx"}, 2.1, 1, .8); b.cut(o - 2, o, .01); s.mark(o, "burst"); blow(b, o, 1.15)
    for q, u in ((1, 12), (-1, -12)): guitars(b, [[o, 19, ROOT + 6, "w"]], .4, "razor" if q > 0 else "beast", .95, sides=(q,), sag=lambda t, u=u: u * (np.clip((t - o) / 19, 0, 1)) ** 1.7, wet=.3)
    seed(341); s.mark(f, "thud"); blow(b, f, 1.); b.put(M.feedback((w1 - f) / 20 - .9, 69, .5), f + 14, .05, 0, .8); b.put(M.tom(48, .6), tw, .6, .5, .7); [b.put(M.tom(46, .5), t, .35 + .05 * i, (.5, -.5)[i % 2], .4) for i, t in enumerate((84, 93, 102, 108))]
    M.drone(b, 35, .18, "razor", (0, 12), lambda u: 0 * u, a=w1, z=160, wide=.9); guitars(b, trem(RIGHT[:2], 23, ROOT + 2, w1, 1.125, up=24), .28, "razor", .95, sides=(1,), wet=.3); drum(b, w1, "C"); drum(b, w1, "4"); s.b.put(k.boom(1.6, 40), w1, .5, .4, .3); guitars(b, trem(LEFT[:1], 22, ROOT - 2, w2, 1.125, up=12) + [[w2, 22, ROOT - 2 + 3, "w"]], .4, "beast", .95, sides=(-1,), wet=.2); drum(b, w2, "C"); drum(b, w2, "K"); b.put(k.boom(1.6, 34), w2, .6, -.4, .3)
    beat(b, {"4": "x...x...x.x.xxxxxxxx", "s": "............xxxxxxxx"}, 2.25, w1, .9); return s
# ---- the end
def _seamed(b, t, each, up=0, v=.3, n=8, gone=1.):
    """both halves at once: right over left, note on note. Together they are consonant more often than either was alone"""
    for i in range(4):
        f = gone ** i; guitars(b, [[t + i * each, each, ROOT + RIGHT[i] + 12, "s"]], v * f, "razor", .8, sides=(1,), wet=.5); guitars(b, [[t + i * each, each, ROOT + LEFT[i], "w"]], v * f, "tomb", .8, sides=(-1,), wet=.5)
def _eat(clip, n_seed):
    """they have found each other. Two bands run into one place, and grind; every six ticks the picture chews, and so does the band"""
    seed(n_seed); s = Scene("hydra", clip, P, tail=3.); b = s.b; W = s.all("wail"); o = s.all("burst")[-1]; G = [t for t in s.all("grind") if t > o - 1] or s.all("grind"); s.marks = []
    guitars(b, trem(RIGHT, 1.125 * int((o - 3) / 4.5), ROOT + 2, 0, 1.125, up=24), .3, "razor", .95, sides=(1,), wet=.2); guitars(b, [[0, (o - 3) / 2, ROOT - 2 + LEFT[0], "w"], [(o - 3) / 2, (o - 3) / 2, ROOT - 2 + LEFT[1], "w"]], .42, "beast", .95, sides=(-1,), wet=.15); bass(b, [[0, o - 3, ROOT - 2, "s"]], .5); drum(b, 0, "C"); hits = [t for t, w in s.ev if w in ("snap", "ram")]; [(drum(b, t, "S"), drum(b, t, "4"), b.put(k.boom(1., 42), t, .5, 0, .2)) for t in hits]
    beat(b, {"k": "x" * int(o // 2.25)}, 2.25, 0, .7); b.cut(o - 2, o, .01); s.mark(o, "burst"); blow(b, o, 1.15)
    for i, t in enumerate(G): a = 1 - .5 * i / len(G); guitars(b, [[t, 5.2, ROOT + (0, 1, 0, 6, 0, 1, -1, 0)[i % 8], "d" if i % 2 else "t"]], .36 * a, "fuzz", .8, wet=.12); bass(b, [[t, 5.8, ROOT, "s"]], .5 * a, 5); drum(b, t, "K", a); drum(b, t, "3" if i % 2 else "4", .9 * a); (drum(b, t, "n", .6 * a) if i % 4 == 0 else None)
    z = s.n; M.drone(b, 33, .24, "fuzz", (0, 1, 12), lambda u: -3 * u ** 2, a=o, z=z)
    for t in W:
        if t > o: b.put(M.howl(1.8, 50, 6, 1), t, .3, .5, .5); b.put(M.howl(1.8, 43, -5, 1), t + 3, .3, -.5, .5)
    chant(b, [(o + 10, 57), (o + 34, 58), (o + 58, 55), (min(z - 4, o + 92), None)], .36, 0, .7, "ao", men=3, dull=3000); return s
def _sink(clip, n_seed):
    """the flesh runs. The two halves of the theme lie on each other for the first time, every note lower in the puddle than the last, and the voices finish the word they broke off when it woke"""
    seed(n_seed); s = Scene("hydra", clip, P, tail=6.); b = s.b; g, sl = s.at("goop"), s.all("slump"); s.marks = []; M.drone(b, 33, .2, "tomb", (0, 1, 7), lambda u: -2 * u, a=0, z=sl[0] + 10); b.put(M.howl(2.2, 50, -9, 1), s.at("wail"), .35, .5, .6); b.put(M.howl(2.2, 43, -11, 1), s.at("wail") + 4, .35, -.5, .6); b.put(k.norm(k.lp(k.noise(int(2.4 * k.SR)), 600) * k.wander(int(2.4 * k.SR), 14) ** 2) * k.ad(int(2.4 * k.SR), .3, 1.2), g, .5, 0, .3)
    for i, t in enumerate(sl): drum(b, t, "4", .9 - .15 * i); b.put(k.boom(1.8, 34 - 2 * i), t, .7 - .12 * i, 0, .4); b.put(M.dive(1.6, 50 - 3 * i, -22), t, .25, (-.4, .4, 0)[i], .5)
    each = (s.n - sl[0] - 6) / 4; _seamed(b, sl[0], each, v=.34, gone=.84); bass(b, [[sl[0] + i * each, each, ROOT + LEFT[i], "s"] for i in range(4)], .35, 2)
    e = s.n + 50; chant(b, [(sl[0] + 8, 45), (sl[0] + each, 48), (sl[0] + 2 * each, 46), (s.n - 30, 45), (e, None)], .4, 0, 1., "oau", men=4, under=33, dull=2200); return s
def join(name, parts):
    """moments that always follow each other, as one sound; what the first leaves ringing rings on under the second"""
    s = free(name, sum(q.n for q in parts), [], 6.); t = 0
    for q in parts:
        a = int(t * k.TICK); g = np.broadcast_to(getattr(q.b, "gate", 1.), q.b.dry.shape[1:])
        for A, X in ((s.b.dry, q.b.dry), (s.b.wet, q.b.wet)): w = X * g; m = min(w.shape[1], A.shape[1] - a); A[:, a:a + m] += w[:, :m]
        s.marks += [[t + u, w] for u, w in q.marks]; t += q.n
    return s
# ---- on top of the loop
def over(name, n, tail, f): seed(name); s = free("over", n, [(0, "slap")], tail); f(s, s.b); return s
def stake():
    """a stake comes out: over the climb, and it must be felt in the hand"""
    def f(s, b): snap(b, 0, 1.1); drum(b, 0, "4", 1.2); drum(b, 0, "K"); b.put(k.boom(1., 42), 0, .6, 0, .2); ring(s, ((0, "o"), ), 0, .9, kind="beast", g=.3)
    return over(360, 20, 1.5, f)
def wall():
    """it ran into stone. Everything you were waiting for"""
    def f(s, b): blow(b, 0, 1.2); drum(b, 0, "S", 1.2); guitars(b, [[0, 30, ROOT + 1, "w"]], .46, "beast", .9, sag=lambda t: -(t / 30) ** 1.5 * 8, wet=.2); b.put(M.feedback(1.8, 74, .4), 8, .12, .5, .6)
    return over(361, 36, 2., f)
def caught():
    """it has you: one string, scraped upwards, and blows where it chews"""
    def f(s, b): drum(b, 0, "C"); drum(b, 0, "S", 1.1); guitars(b, [[0, 40, ROOT + 12, "d"]], .4, "razor", .9, sag=lambda t: 5 * (t / 40) ** 2, wet=.2); [(drum(b, t, "4"), drum(b, t, "K")) for t in (9, 18, 27, 36)]
    return over(362, 44, 1.5, f)
CRY = {"whole": (66, "razor", "0w - - - - - 1w -", 0), "four": (40, "beast", "0w - - - - - - - 6t - - - 5t - - -", 0), "two": (42, "razor", "0w - - - - - - - 1w - - - - - - -", 0), "chest": (44, "fuzz", "0w - - - - - 6t - - - - - 5t - - -", 0)}
def cry(w):
    """under its roar: the band steps on the same spot, and a line goes up with it"""
    B, kind, words, _ = CRY[w]; step = B / 16; n = len(words.split()) * step
    def f(s, b): blow(b, 0, .9); band(s, words, step, ROOT + 12, kind, 0, .46, 12, wet=.15); M.lead(b, [(0, 57), (n * .4, 58), (n * .7, 63), (n + 16, None)], .28, kind, .3, .35, .2); [drum(b, n * q, "4", .8) for q in (.5, .75, .875)]
    return over(370 + list(CRY).index(w), int(np.ceil(n)), 2., f)
SCENES = {"wake": wake, "crack": crack, "climb": climb, "rise": rise, "neck": neck, "ribs": ribs, "parting": parting, "clash": lambda: join("clash", [_eat("5:clash", 342), _sink("5:death", 343)]), "chase": lambda: join("chase", [_eat("5:chase_r", 344), _sink("5:death_r", 345)]), "feast": lambda: _eat("5:idle", 346), "death": lambda: _sink("5:death", 347), "death_long": lambda: _sink("5:death_r", 348), "stake": stake, "wall": wall, "caught": caught, **{f"{w}_cry": (lambda w=w: cry(w)) for w in CRY}}
Y, G_ = "yekteniya", "rebirth"
LIKE = {"whole": (G_, 19, 96), "four": (Y, 44, 192), "two": (G_, 96, 146), "one": (G_, 56, 96), "chest": (G_, 262, 288), "twins": (Y, 191, 268), "quarrel": (Y, 245, 268)}
DESK = {**{n: (*v, .85) for n, v in LIKE.items()}, "cave": (Y, 6, 29, .35), "rest": (Y, 6, 29, .3), **{n: (*LIKE[q], .45) for n, q in (("wake", "whole"), ("crack", "four"), ("rise", "four"), ("neck", "two"), ("ribs", "chest"), ("parting", "twins"), ("clash", "twins"), ("chase", "twins"), ("feast", "twins"))}}
AIM = {"cave": -29, "rest": -28, "whole": -17.5, "four": -16, "two": -16, "one": -18.5, "chest": -15.5, "twins": -15.5, "quarrel": -15, "climb": -18, "clash": -16.5, "chase": -16.5, "death": -19, "death_long": -19, "stake": -14.5, "wall": -14.5, "caught": -15.5, **{f"{w}_cry": -15.5 for w in CRY}}
WHEN = {"sleep": "cave", "after": "rest", "bed": {"1": "whole", "2": "four", "3": "two", "3x": "one", "4": "chest", "twins": "twins", "quarrel": "quarrel"}, "bar": {"whole": 66, "four": 40, "two": 42, "one": 42, "chest": 44, "twins": 36, "quarrel": 36}, "cry": {"whole": "whole", "four": "four", "two": "two", "one": "two", "chest": "chest"}, "fall": 39, "meal": {"clash": 171, "chase": 172}, "quarrel": 8}
