"""The pale hydra and its cave. The pulse is 12 ticks (100 a minute) because its teeth clap every 2, 3 or 4 ticks: all three go into 12, so it bites in time with its own music whatever it does.
Tuned to D, with the flat second and the tritone. It is starved, blind, sewn shut: at first there is hardly a tune, only wood, bone and one bowed string. What it tears open, the music gets: a second guitar with the second head, everything with the chest. The twins have two bars of different length that never agree."""
import numpy as np
import kit as k
from score import Palette, Scene, _roar, _hit
P = Palette(root=26, beat=12, drive=9, dark=3800, space=3.2); G = P.but(space=6.)
B = P.beat; S16 = B / 4
# ---- pieces
def drums(b, bar, hits, g=1.): [b.put({"T": lambda: k.tom(62, 1.1), "t": lambda: k.tom(88, .8), "k": k.kick, "s": k.snare, "f": lambda: k.tom(47, 1.4, .7)}[h](), bar * P.bar + i * S16, g * {"T": .75, "t": .55, "k": .8, "s": .6, "f": .95}[h], {"T": -.35, "t": .4}.get(h, 0), .28) for i, h in enumerate(hits) if h != "."]
def riff(b, bar, steps, side=None, g=.3, drive=None, notes=(0, 7, 12), up=1):
    """steps: (sixteenth, degree, length in sixteenths, muted). side None: both hands play, one a hair late"""
    for i, d, n, m in steps:
        for s in ((-.8, .8) if side is None else (side,)): b.put(k.chord(P.note(d, up), n * S16 / 20 + .05, drive or P.drive, m, notes, P.dark, .3), bar * P.bar + i * S16 + (.12 if s > 0 else 0), g * (1.25 if m else 1), s, .16)
def teeth(b, t, pat, g=.22): [b.put(k.bone(k.rng.uniform(850, 1100)), t + i * S16, g * (1 if h == "x" else .5), k.rng.uniform(-.8, .8), .4) for i, h in enumerate(pat) if h != "."]
def string(b, bar, d, bars=1, g=.3, press=.7, slide=0, pan=0, up=2): b.put(k.bowed(P.note(d, up), bars * P.bar / 20, press, slide), bar * P.bar, g, pan, .45)
def floor_(b, g=.35): f = k.hz(P.root); n = b.n / k.SR; b.held(lambda s: k.ground(f, s, .5), g, 0, .1); b.held(lambda s: k.lp(k.saw(2 * f, int(s * k.SR)) + k.saw(2 * f * 1.003, int(s * k.SR)), 300) * k.wander(int(s * k.SR), .3, .3, 1), g * .5, 0, .3)

# ---- beds
def cave():
    """asleep: a shaft of 50 blocks with air in it, water, and something down there that breathes"""
    k.seed(11); b = k.Bus(P.bar * 24, True); floor_(b, .22); [b.held(lambda s: k.wind(int(s * k.SR), 180, 800, .22), .17, q, .5) for q in (-.8, .8)]
    for t in np.sort(k.rng.uniform(0, P.bar * 24, 46)): f = k.rng.uniform(600, 1900); b.put(k.drip(f), t, k.rng.uniform(.05, .2), k.rng.uniform(-.9, .9), 1.2)
    for bar in range(0, 24, 4): b.put(k.breath(2.6, True, 1.2), bar * P.bar + 12, .16, .25, .6); b.put(k.breath(3.4, False, 1.6), bar * P.bar + 70, .2, .25, .6)
    for bar, m, v in ((2, (38, 45), "u"), (9, (38, 39), "u"), (16, (33, 44), "o")): b.put(k.choir([P.root + q - 14 for q in m], 9, v, None, 3, attack=4), bar * P.bar, .15, 0, .9)
    for bar in (6, 14, 21): [b.put(k.bone(900), bar * P.bar + i * 3, .1 * (1 - i / 6), .3, .8) for i in range(5)]
    string(b, 11, 1, 2, .09, 1.1, -1, -.5); string(b, 19, 4, 2, .09, 1.1, 1, .5); return b.out(6.5, 2600, .9)
def one_head():
    """phase 1: wood and bone, one string, one guitar that only falls down now and then"""
    k.seed(21); b = k.Bus(P.bar * 16, True); floor_(b, .2)
    for bar in range(16):
        drums(b, bar, ("f...T..t....T.t.", "f.....T...t.T...", "f...T..t....T.t.", "f..T..T..T..tttt")[bar % 4]); teeth(b, bar * P.bar, ("....x.x.x.......", "..........x.x.x.", "x.x.x...........", "........x.oxoxox")[bar % 4])
        if bar % 4 == 0: string(b, bar, (0, 1, 0, 4)[bar // 4], 2, .34, .8, (0, 0, 1, -1)[bar // 4], -.3)
        if bar % 4 == 2: string(b, bar, (1, 0, 4, 3)[bar // 4], 2, .3, .9, 0, .3)
        if bar >= 4 and bar % 2 == 0: riff(b, bar, [(0, 0, 14, False)] if bar % 4 == 0 else [(0, 1, 8, False), (8, 0, 7, False)], g=.27)
        if bar >= 8: riff(b, bar, [(i, 0, 1.6, True) for i in ((4, 6, 7, 12) if bar % 2 else (10, 12, 14))], g=.24)
        if bar % 8 == 7: b.put(k.choir([P.root + 24, P.root + 25], P.bar / 20, "u", "o", 3, attack=1.4), bar * P.bar, .2, 0, .8)
    return b.out(P.space, P.dark, 1.35)
def four_jaws():
    """phase 2: the head has four parts and so has the riff: it bites at 1, 4, 7 and 11"""
    k.seed(22); b = k.Bus(P.bar * 16, True); floor_(b, .16); A = [(0, 0, 3, True), (3, 0, 3, True), (6, 1, 4, False), (10, 0, 2, True), (12, 4, 4, False)]; C = [(0, 0, 3, True), (3, 0, 3, True), (6, 3, 4, False), (10, 1, 6, False)]; D = [(0, 5, 6, False), (6, 4, 4, False), (10, 1, 2, True), (12, 1, 2, True), (14, 0, 2, True)]
    for bar in range(16):
        late = bar >= 8; riff(b, bar, D if bar % 8 == 7 else C if bar % 4 == 3 else A, g=.33); drums(b, bar, ("k..kT.k.s..kT.t.", "k..kT.k.s...TTtt")[bar % 2], .95); teeth(b, bar * P.bar, "..x...x...x...x." if late else "......x.......x.", .24)
        if late: [b.put(k.ride(), bar * P.bar + i * B, .14, .35, .3) for i in range(4)]
        if bar % 4 == 0: string(b, bar, (0, 4, 1, 5)[bar // 4], 4, .2, .9, (0, -1, 0, 1)[bar // 4], (-.4, .4)[bar // 4 % 2], 3)
        if bar in (7, 15): b.put(k.choir([P.root + 24, P.root + 30, P.root + 31], P.bar / 20, "o", "a", 3, attack=1), bar * P.bar, .28, 0, .7)
    return b.out(2.4, 4200, 1.5)
def two_heads():
    """phase 3: one asks in the left ear, the other answers in the right, a tritone up; every fourth bar they bite together"""
    k.seed(23); b = k.Bus(P.bar * 16, True); floor_(b, .16); ask = [(0, 0, 2, True), (2, 0, 2, True), (4, 3, 4, False)]; ans = [(8, 4, 2, True), (10, 4, 2, True), (12, 1, 4, False)]; both = [(0, 0, 4, False), (4, 1, 4, False), (8, 4, 4, False), (12, 5, 2, True), (14, 5, 2, True)]
    for bar in range(16):
        if bar % 4 == 3: riff(b, bar, both, g=.36)
        else: riff(b, bar, ask, -.85, .46); riff(b, bar, ans, .85, .46, notes=(0, 6, 12)); [b.put(k.chord(P.note(d, 1), .9, 6, False, (0, 7), 2000), bar * P.bar + t * S16, .13, -q, .5) for t, d, q in ((8, 3, -.5), (0, 1, .5))]
        drums(b, bar, ("k.k.s.Tkk.k.s.tt", "k.k.s.Tkk.kks.TT", "k.k.s.Tkk.k.s.tt", "f.kkf.kkf.kksssf")[bar % 4]); teeth(b, bar * P.bar, "x.x.......x.x...", .24)
        if bar % 8 < 4: string(b, bar, (0, 1, 3, 4)[bar % 4], 1, .2, 1, .5, -.5, 3); string(b, bar, (4, 5, 6, 7)[bar % 4], 1, .18, 1, -.5, .5, 3)
        elif bar % 2 == 0: b.put(k.choir([P.root + 24 + q for q in ((0, 6), (1, 8), (0, 7), (1, 6))[bar // 2 % 4]], 2 * P.bar / 20, "o", "a", 3), bar * P.bar, .24, 0, .7)
    return b.out(2.4, 4200, 1.55)
def the_chest():
    """phase 4: the maw. A wall; the string climbs a half tone every two bars and falls back to the floor"""
    k.seed(24); b = k.Bus(P.bar * 16, True); floor_(b, .2)
    for bar in range(16):
        d = (0, 0, 1, 1, 0, 0, 4, 5)[bar % 8]; riff(b, bar, [(i, d, 2, True) for i in (0, 2, 3, 5, 6, 8)] + [(10, d + 1, 3, False), (13, d, 3, False)], g=.34); drums(b, bar, ("kkk.skk.kkk.skkk", "kkk.skk.kkk.sTTf")[bar % 2], .85); [b.put(k.ride(), bar * P.bar + i * B, .16, .35, .25) for i in range(4)]
        if bar % 2 == 0: b.put(k.choir([P.root + 24 + bar % 8 // 2, P.root + 31 + bar % 8 // 2, P.root + 36 + bar % 8 // 2], 2 * P.bar / 20, "a", "o", 3, attack=.3), bar * P.bar, .3, 0, .7); b.put(k.breath(2.2, True, 1.4), bar * P.bar + 40, .3, 0, .4)
        string(b, bar, bar % 8, 1, .16, 1.1, 1, (-.5, .5)[bar % 2], 3)
    return b.out(2.6, 4600, 1.7)
def twins():
    """the halves: 12 sixteenths left, 9 right, over the same drum. They fall together only every 36, and that is where they hit each other"""
    k.seed(25); L, R = 12, 9; n = 36 * 6; b = k.Bus(n * S16, True); floor_(b, .16); q = P.but(root=P.root)
    for i in range(0, n, L): [b.put(k.chord(q.note(d, 1), l * S16 / 20 + .04, 11, m, (0, 6, 12), 4400, .4), (i + a) * S16, .42, -.9, .14) for a, d, l, m in ((0, 0, 2, True), (2, 1, 4, False), (7, 0, 2, True), (9, 4, 3, False))]
    for i in range(0, n, R): [b.put(k.chord(q.note(d, 1) + 6, l * S16 / 20 + .04, 11, m, (0, 7, 13), 4400, .4), (i + a) * S16, .4, .9, .14) for a, d, l, m in ((0, 0, 3, False), (4, 1, 2, True), (6, 0, 2, True))]
    for i in range(n):
        if i % 2 == 0: b.put(k.kick(), i * S16, .5, 0, .1)
        if i % 12 == 6: b.put(k.snare(), i * S16, .6, 0, .25)
        if i % 9 == 0: b.put(k.tom(80, .7), i * S16, .5, .6, .3)
        if i % 36 == 0: b.put(k.boom(1.6), i * S16, .6, 0, .3); b.put(k.gong(70, 3), i * S16, .25, 0, .5)
        if i % 3 != 1: b.put(k.bone(1000 if i % 2 else 820), i * S16, .16, (-.8, .8)[i % 2], .3)
    for i in range(0, n, 72): b.put(k.throat(1.6, P.root + 26, 7, 1), (i + 30) * S16, .3, -.6, .5); b.put(k.throat(1.4, P.root + 32, -5, 1), (i + 50) * S16, .3, .6, .5)
    return b.out(1.8, 4600, 1.6)
BEDS = {"cave": cave, "one_head": one_head, "four_jaws": four_jaws, "two_heads": two_heads, "the_chest": the_chest, "twins": twins}

# ---- scenes: each is as long as its clip and knows its ticks
def wake():
    k.seed(31); s = Scene("hydra", "1:wake", G); b = s.b; b.put(k.ground(k.hz(P.root), 6), 0, .3); s.play(skip=("roar", "clack", "twitch"), creak=1.3); t = s.at("roar"); b.put(k.bone(700), s.at("twitch"), .5, .3, 1)
    b.put(k.breath(1.4), s.at("gasp"), .5, 0, .5); C = s.all("clack"); [b.put(k.bone(900), c, .5, (-.6, .6)[i % 2], .5) for i, c in enumerate(C)]
    for i, c in enumerate(np.concatenate([np.arange(C[0] - 24, C[0], 6), np.arange(C[0], t, 3)])): b.put(k.tom(58 + i * 2, .7), c, .16 + .05 * i, (-.4, .4)[i % 2], .35)
    s.toward(t, 60, .55).hush(t, 3); _roar(b, G, t, 1.15); s.mark(t, "roar"); [b.put(k.tom(60, 1), t + 12 * i, .7, 0, .4) for i in (1, 2)]; return s
def crack():
    k.seed(32); s = Scene("hydra", "1:crack", P); b = s.b; [(_hit(.4 + .25 * i)(b, P, t, .8), b.put(k.chord(P.note(i, 1), .5, 10, False, (0, 6, 12)), t, .3 + .1 * i, 0, .3), s.mark(t, "hit")) for i, t in enumerate(s.all("hit"))]
    s.play(only=("staples_head",)); t = s.at("burst"); s.toward(t, 30, .6).hush(t, 5); _roar(b, P, t, 1.2); s.mark(t, "burst"); drums(b, 0, "................"); [b.put(k.tom(60 + 9 * (i % 3), .8), 116 - 24 + i * 3, .35 + .05 * i, (-.5, .5)[i % 2], .3) for i in range(8)]; return s
def fall(): k.seed(33); s = Scene("hydra", "2:fall", P); t = s.at("thud"); s.b.put(k.throat(1.3, P.root + 26, -8), s.at("pain"), .5, 0, .5); s.b.put(k.chord(P.note(4, 1), 1.3, 8, False, (0, 6)) , 0, .3, 0, .4); s.b.cut(t - 4, t); _hit(1.)(s.b, P, t, 1.1); s.mark(t, "thud"); return s
def climb():
    """sixteen seconds, because that is how long it lies there. A heart, a string that rises all the way, and a beat that doubles twice: without looking at the clock you hear how much is left"""
    k.seed(34); s = Scene("hydra", "2:lie", P, n=320); b = s.b; N = 320; b.put(k.bowed(P.note(0, 2), N / 20, .9, 12, 3, 2600), 0, .3, -.3, .5); b.put(k.bowed(P.note(0, 2) + 6, N / 20, .9, 13, 5, 2600), 0, .24, .3, .5); t = 0
    while t < N - 6: u = t / N; b.put(k.tom(52, .6), t, .5 + .3 * u, 0, .3); b.put(k.tom(48, .5), t + 3, .35 + .2 * u, 0, .3); t += 24 if u < .45 else 12 if u < .78 else 6
    for t in range(24, N, 12): b.put(k.link(1500), t, .06 + .12 * t / N, (-.7, .7)[t // 12 % 2], .4)
    b.put(k.choir([P.root + 24, P.root + 25], 8, "u", "a", 3, attack=5, shift=6), 160, .3, 0, .7); s.toward(N, 70, .55); s.mark(N, "gets up"); return s
def rise(): k.seed(35); s = Scene("hydra", "2:rise", P); s.play(only=("creak",)); t = s.at("roar"); s.toward(t, 18, .4); _roar(s.b, P, t); s.mark(t, "roar"); [s.b.put(k.tom(64, .8), 36 + 3 * i, .5, (-.4, .4)[i % 2], .3) for i in range(5)]; return s
def _split(clip, seed, last, up):
    k.seed(seed); s = Scene("hydra", clip, P); b = s.b; end = s.at(last)
    b.put(k.norm(k.bp(k.noise(int(end / 20 * k.SR)), 200, 1800) * k.wander(int(end / 20 * k.SR), 14, 0, 1) ** 3), 0, .5, 0, .3); b.put(k.bowed(P.note(0, 1), end / 20, 1.3, up, .1, 3000), 0, .5, -.4, .3); b.put(k.bowed(P.note(0, 1), end / 20, 1.3, -min(up, 7), .1, 3000), 0, .45, .4, .3)
    s.play(skip=(last, "clack", "roar", "wail", "throw", "twitch")); s.toward(end, min(50, end - 4), .6).hush(end, 3); _roar(b, P, end, 1.2); s.mark(end, last); return s, end
def neck(): return _split("2:split", 36, "roar", 7)[0]
def chest():
    s, e = _split("3:split", 37, "roar", 12); t = s.at("inhale"); s.b.put(k.breath((e - t - 3) / 20, True, 1.4), t, .9, 0, .4); return s
def torn():
    """torn in two. After the thud there is nothing for more than two seconds. Then one of the two is heard, and then the other"""
    k.seed(38); s = Scene("hydra", "4:split", P); b = s.b; u, t = s.at("burst"), s.at("thud"); b.put(k.bowed(P.note(0, 1), t / 20, 1.4, 13, .1, 3400), 0, .55, -.6, .3); b.put(k.bowed(P.note(0, 1), t / 20, 1.4, -10, .1, 3400), 0, .5, .6, .3); s.play(only=("tear", "burst")); b.cut(t - 3, t); _hit(1.)(b, P, t, 1.2); s.mark(t, "thud")
    W = s.all("wail"); b.cut(t + 16, W[0], .5); [(b.put(k.throat(1.5, P.root + m, up_, 1), w, .7, q, .6), b.put(k.chord(P.note(0, 1) + d, 1.4, 11, False, (0, 6, 12)), w, .5, q * 1.2, .3), s.mark(w, "wail")) for w, m, up_, q, d in ((W[0], 26, 7, -.7, 0), (W[1], 32, 6, .7, 6))]; return s
def meet(clip="5:clash", seed=39):
    k.seed(seed); s = Scene("hydra", clip, P); b = s.b; s.play(skip=("wail", "snap", "grind", "clack")); G_ = s.all("grind"); [(b.put(k.anvil(300 + 25 * (i % 3)), t, .4, (-.5, .5)[i % 2], .35), b.put(k.chord(P.note(0, 1) + i % 2, .28, 12, True, (0, 6, 12)), t, .5, 0, .2), b.put(k.tom(55, .6), t, .6, 0, .3), s.mark(t, "grind")) for i, t in enumerate(G_)]
    for i, t in enumerate(s.all("wail")): b.put(k.throat(1.5, P.root + (26, 32)[i % 2], 6, 1), t, .55, (-.7, .7)[i % 2], .6)
    for t in s.all("snap"): _hit(.7)(b, P, t, .8); s.mark(t, "snap")
    if s.n > max(G_) + 20: s.toward(s.n, s.n - max(G_) - 8, .3)
    return s
def end(clip="5:death", seed=41):
    """it melts. Every guitar slides down until it is only air, and the last thing is the cave, as it was before anybody came"""
    k.seed(seed); s = Scene("hydra", clip, G, tail=6); b = s.b; n = s.n / 20; [b.put(k.lp(k.amp(k.saw(k.hz(P.note(0, 1) + d) * 2 ** (-np.linspace(0, 1, int(n * k.SR)) ** 1.6 * 1.6), int(n * k.SR)), 5, 2600), 2600) * np.linspace(1, 0, int(n * k.SR)) ** 1.2, 0, .4, q, .4) for d, q in ((0, -.7), (6, .7))]
    s.play(only=("goop", "slump", "gasp"), slump=1.3); [b.put(k.throat(2.4, P.root + 26, -14, .9), t, .4, (-.4, .4)[i % 2], .7) for i, t in enumerate(s.all("wail"))]; [b.put(k.chord(P.note(0, 1), .3, 12, True, (0, 6)), t, .4 * .9 ** i, 0, .3) for i, t in enumerate(s.all("grind"))]
    t = max(s.all("slump") or [s.n - 60]); b.put(k.choir([P.root + 24, P.root + 31, P.root + 36], 6, "a", "u", 4, attack=1.5), t, .45, 0, .9); s.mark(t, "slump"); [b.put(k.drip(f), t + q, .2, p_, 1.2) for f, q, p_ in ((900, 40, .4), (1400, 63, -.6), (760, 90, .1), (1100, 120, .7))]; return s
SCENES = {"wake": wake, "crack": crack, "fall": fall, "climb": climb, "rise": rise, "neck": neck, "chest": chest, "torn": torn, "clash": meet, "chase": lambda: meet("5:chase_r", 40), "pass": lambda: meet("5:idle", 43), "end": end, "end_long": lambda: end("5:death_r", 42)}
# ---- when. `bed`: what plays while a body fights. `scene`: "body:clip" -> its music
PLACE = "cave"
WHEN = {"bed": {"sleep": "cave", "1": "one_head", "2": "four_jaws", "3": "two_heads", "4": "the_chest", "R": "twins", "L": "twins"},
        "scene": {"1:wake": "wake", "1:crack": "crack", **{f"{i}:{a}": m for i in "234" for a, m in (("fall", "fall"), ("lie", "climb"), ("rise", "rise"))}, "2:split": "neck", "3:split": "chest", "4:split": "torn", "5:clash": "clash", "5:idle": "pass", "5:chase_r": "chase", "5:chase_l": "chase", "5:death": "end", "5:death_r": "end_long", "5:death_l": "end_long"}}
