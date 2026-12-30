"""The beats of the boogie bomb: three he heard on 2026-12-30, `boogie`, the three in one, and `party`, its energetic end made whole, which is what the pack plays, made of nothing but sums: no recording, no song, no real voice. All 14.545 s, two rounds of the longest dance.
    python3 beats.py OUT_FOLDER        party.wav, boogie.wav, yoinky.wav, skinned.wav, hoedown.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR = 44100; SEC = 16 * 2 * 60 / 132; rng = np.random.default_rng(7)
T = lambda s: np.arange(int(s * SR)) / SR
VOW = {"a": (850, 1300, 2700), "i": (330, 2500, 3200), "u": (380, 900, 2400), "e": (560, 2000, 2700), "o": (520, 950, 2500)}
def curve(pts, n): x, y = zip(*pts); return np.interp(np.linspace(0, 1, n), x, y)
def voice(sec, pitch, vowels, tiny=1.55, scream=0.0, vib=(6.5, .02)):
    """a throat the size of a hazelnut. pitch: [(0..1, hertz)], vowels: "aei" in order; tiny: how much smaller than a man's its mouth is; scream: 0..1"""
    n = int(sec * SR); t = T(sec)[:n]; f = curve(pitch, n) * (1 + vib[1] * np.sin(2 * np.pi * vib[0] * t) * np.minimum(1, t * 6)); f = f * (1 + scream * .05 * np.interp(t, np.linspace(0, sec, max(4, int(sec * 90))), rng.normal(0, 1, max(4, int(sec * 90))))); ph = 2 * np.pi * np.cumsum(f) / SR
    F = [curve([(i / max(1, len(vowels) - 1), VOW[v][j] * tiny) for i, v in enumerate(vowels)], n) for j in range(3)]; out = np.zeros(n)
    for k in range(1, 26):
        h = f * k
        if h.min() > 14000: break
        a = sum(g / (1 + ((h - q) / (110 + 60 * j)) ** 2) for j, (q, g) in enumerate(zip(F, (1, .75, .5)))) + .02; out += a * k ** -.25 * np.sin(ph * k + k) * (h < 14000)
    if scream: out = np.tanh(out * (1 + 5 * scream)) * (1 + .35 * scream * np.sin(ph / 2)) + scream * .12 * hp(rng.normal(0, 1, n), 3000)
    env = np.minimum(1, t / .012) * np.minimum(1, (sec - t) / .04); return norm(out * env)
def norm(x): return x / max(1e-9, np.abs(x).max())
def hp(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
def kick(d=1.0): t = T(.34); return np.tanh(2.2 * d * np.sin(2 * np.pi * (46 * t + 11 * (1 - np.exp(-t * 34)))) * np.exp(-t * 9))
def low(f, sec, d=2.0, to=None): t = T(sec); g = f * np.exp(np.log((to or f) / f) * np.minimum(1, t / sec)); return np.tanh(d * np.sin(2 * np.pi * np.cumsum(g) / SR) * np.exp(-t * 2.4 / sec)) * np.minimum(1, (sec - t) / .02)
def clap(): t = T(.2); return norm(hp(rng.normal(0, 1, len(t)), 900) * sum(np.exp(-np.maximum(0, t - q) * 45) * (t >= q) for q in (0, .012, .025)))
def hat(o=False): t = T(.16 if o else .045); return hp(rng.normal(0, 1, len(t)), 7500) * np.exp(-t * (18 if o else 85)) * .5
def sploink(f=500): t = T(.13); return np.sin(2 * np.pi * np.cumsum(f * (1 + 2.6 * (t / .13) ** 2)) / SR) * np.exp(-t * 20) * np.minimum(1, t / .003)
def boing(f=95): t = T(.45); return norm(sum(np.sin(2 * np.pi * f * k * t) / (1 + ((k * f - (700 + 900 * np.abs(np.sin(2 * np.pi * 7 * t)))) / 160) ** 2) for k in range(3, 30)) * np.exp(-t * 6))
def squeak(): t = T(.11); return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(1500 + 900 * np.sin(np.pi * t / .11)) / SR)) * np.sin(np.pi * t / .11) * .7
def yoink(top=1500): return voice(.17, [(0, 420), (.75, top), (1, top * .8)], "uoi")
class Mix:
    def __init__(s, bpm): s.b = 60 / bpm; s.L = np.zeros((2, int(SEC * SR)))
    def __call__(s, beat, x, g=1.0, pan=0.0):
        i = int(beat * s.b * SR); m = min(len(x), s.L.shape[1] - i)
        if m > 0: s.L[0, i:i + m] += x[:m] * g * min(1, 1 - pan); s.L[1, i:i + m] += x[:m] * g * min(1, 1 + pan)
    def out(s): x = np.tanh(s.L / np.abs(s.L).max() * 1.7); n = int(.02 * SR); x[:, -n:] *= np.linspace(1, 0, n); return x / np.abs(x).max() * .89
note = lambda n: 440 * 2 ** ((n - 69) / 12)
def yoinky():
    """132 beats a minute: a bouncing bass, drops of water, a small animal that agrees with everything"""
    m = Mix(132); line = [76, 79, 81, 79, 76, 74, 76, 72]
    for bar in range(8):
        o = bar * 4; m(o, kick()); m(o + 1.5, kick(), .9); m(o + 2.75, kick(), .8); m(o + 1, clap(), .55); m(o + 3, clap(), .55); [m(o + i / 2, hat(i % 4 == 3), .4, .3) for i in range(8)]
        r = (33, 33, 36, 31)[bar % 4]; m(o, low(note(r), .6), .75); m(o + 1.5, low(note(r), .45), .7); m(o + 2.75, low(note(r), .5, to=note(r + 12)), .65)
        [m(o + p, sploink(f), .5, q) for p, f, q in ((.75, 420, -.6), (1.75, 620, .6), (2.25, 520, -.3), (3.5, 760, .5), (3.75, 980, -.5))]; m(o + 2.5, yoink(), .5, .3)
        if bar % 2 == 0: [m(o + i * .5, voice(.2, [(0, note(n) * .9), (.2, note(n)), (1, note(n) * .97)], "ia" if i % 2 else "e"), .55) for i, n in enumerate(line) if i not in (3, 6)]
        else: m(o, voice(.42, [(0, 700), (.4, 1250), (1, 900)], "iai"), .6, -.2); m(o + 1.5, yoink(1900), .55, .4); m(o + 3, voice(.4, [(0, 1300), (.5, 760), (1, 1500)], "aoi", scream=.25), .6)
    return m.out()
def skinned():
    """165: distorted bass, five kicks a bar, and somebody small who is not well at all"""
    m = Mix(165)
    for bar in range(10):
        o = bar * 4; [m(o + p, kick(1.8), .95) for p in (0, 1, 2, 2.75, 3.5)]; [m(o + p, clap(), .5) for p in (1, 3)]; [m(o + i / 4, hat(), .28, .4 * (-1) ** i) for i in range(16)]
        r = (30, 30, 33, 29, 30)[bar % 5]; [m(o + p, low(note(r), .33, 6), .6) for p in (0, 2, 2.75)]; m(o + 3.5, low(note(r + 12), .16, 8, note(r)), .5); [m(o + p, squeak(), .3, q) for p, q in ((.5, -.7), (1.5, .7), (3.25, -.4))]
        if bar % 5 == 4: m(o, voice(1.35, [(0, 900), (.1, 1750), (.5, 1500), (.8, 1950), (1, 600)], "iaea", scream=1.0, vib=(11, .06)), .85)
        elif bar % 2: [m(o + i * .5, voice(.15, [(0, 1050), (.5, 1500 - 60 * i), (1, 900)], "ai", scream=.7), .6, .3 * (-1) ** i) for i in range(7)]
        else: m(o, voice(.6, [(0, 800), (.15, 1600), (1, 1150)], "ae", scream=.85, vib=(9, .05)), .75, -.2); m(o + 2, voice(.55, [(0, 1700), (.3, 1300), (1, 1850)], "ei", scream=.85, vib=(9, .05)), .75, .2)
    return m.out()
def hoedown():
    """99, with a limp: a jaw harp, a choir of rodents in four parts, and a yelp at the end of every line"""
    m = Mix(99); ch = [(69, 72, 76, 81), (65, 69, 72, 77), (72, 76, 79, 84), (67, 71, 74, 79)]; sw = .16
    for bar in range(6):
        o = bar * 4; m(o, kick(), .9); m(o + 2 + sw, kick(), .8); m(o + 2.5 + sw, kick(), .6); [m(o + p, clap(), .6) for p in (1, 3)]; [m(o + i + (.5 + sw) * j, hat(j), .35, .25) for i in range(4) for j in (0, 1)]
        c = ch[bar % 4]; [m(o + p, low(note(c[0] - 36), .5), .7) for p in (0, 2.5 + sw)]; [m(o + p, boing(f), .4, q) for p, f, q in ((.5 + sw, 95, -.5), (1.5 + sw, 110, .5), (3.5 + sw, 80, -.3))]
        for k, n in enumerate(c): m(o, voice(.5, [(0, note(n) * .94), (.12, note(n)), (1, note(n))], "oa"), .24, .5 * (k - 1.5) / 1.5); m(o + 1.5 + sw, voice(.3, [(0, note(n)), (1, note(n) * 1.02)], "ei"), .22, .5 * (1.5 - k) / 1.5)
        m(o + 2.5 + sw, voice(.3, [(0, note(c[2])), (.6, note(c[3])), (1, note(c[3]) * 1.3)], "aei"), .5); m(o + 3.5, voice(.33, [(0, 900), (.35, 2100), (1, 700)], "iau", scream=.55), .55, .2); m(o + 3.25, sploink(700), .5, -.6)
    return m.out()
def boogie():
    """the three in one, 132, all of it in A minor: 1-2 the yoinks, 3-4 the choir and the jaw harp come in, 5-6 the bass breaks and the small one screams, 7-8 everything at once"""
    m = Mix(132); root = (33, 29, 36, 31); ch = [(69, 72, 76, 81), (65, 69, 72, 77), (72, 76, 79, 84), (67, 71, 74, 79)]; line = [[76, 79, 81, 79, 76, 74, 76, 72], [77, 79, 81, 79, 77, 76, 72, 69], [79, 84, 83, 79, 76, 79, 76, 74], [79, 83, 86, 83, 79, 78, 74, 71]]
    for bar in range(8):
        o, r, c = bar * 4, root[bar % 4], ch[bar % 4]; y, h, k = bar < 4 or bar > 5, bar > 1, bar > 3; full = bar > 5
        if k: [m(o + p, kick(1.8), .95) for p in (0, 1, 2, 2.75, 3.5)]; [m(o + p, low(note(r), .4, 5), .62) for p in (0, 2, 2.75)]; m(o + 3.5, low(note(r + 12), .2, 6, note(r)), .5); [m(o + i / 4, hat(), .24, .4 * (-1) ** i) for i in range(16)]
        else: m(o, kick()); m(o + 1.5, kick(), .9); m(o + 2.75, kick(), .8); m(o, low(note(r), .6), .75); m(o + 1.5, low(note(r), .45), .7); m(o + 2.75, low(note(r), .5, to=note(r + 12)), .65); [m(o + i / 2, hat(i % 4 == 3), .38, .3) for i in range(8)]
        [m(o + p, clap(), .55) for p in (1, 3)]; [m(o + p, sploink(f), .42, q) for p, f, q in ((.75, 420, -.6), (1.75, 620, .6), (2.25, 520, -.3), (3.75, 980, -.5))]
        if y: [m(o + i * .5, voice(.2, [(0, note(n) * .9), (.2, note(n)), (1, note(n) * .97)], "ia" if i % 2 else "e"), .42 if full else .52, -.15) for i, n in enumerate(line[bar % 4]) if i not in (3, 6)]; m(o + 2.5, yoink(), .5, .35)
        if h and (not k or full): [m(o + p, boing(note(r + 12)), .36, q) for p, q in ((.5, -.5), (1.5, .5), (3.5, -.3))]; [(m(o, voice(.42, [(0, note(n) * .94), (.12, note(n)), (1, note(n))], "oa"), .2, .5 * (i - 1.5) / 1.5), m(o + 1.5, voice(.3, [(0, note(n)), (1, note(n) * 1.02)], "ei"), .19, .5 * (1.5 - i) / 1.5)) for i, n in enumerate(c)]
        if bar == 4: m(o, voice(.6, [(0, 880), (.15, 1760), (1, 1175)], "ae", scream=.85, vib=(9, .05)), .7, -.2); m(o + 2, voice(.55, [(0, 1700), (.3, 1320), (1, 1850)], "ei", scream=.85, vib=(9, .05)), .7, .2)
        if bar == 5: [m(o + i * .5, voice(.17, [(0, 1050), (.5, 1500 - 60 * i), (1, 900)], "ai", scream=.7), .55, .3 * (-1) ** i) for i in range(5)]; m(o + 2.5, voice(.66, [(0, 700), (1, 2200)], "ui", scream=.6), .6)
        if bar in (1, 3): m(o + 3.25, voice(.33, [(0, 900), (.35, 2100), (1, 700)], "iau", scream=.4), .5, .2)
        if bar == 7: m(o + 2, voice(.88, [(0, 900), (.1, 1760), (.5, 1500), (.8, 1950), (1, 500)], "iaea", scream=1.0, vib=(11, .06)), .7)
    return m.out()
def party():
    """the energetic end of `boogie`, all fourteen seconds of it (his order, 2026-12-30): four chords twice, and the harmony no longer stops: long chords under everything, a second voice over them from the fifth bar"""
    m = Mix(132); root = (33, 29, 36, 31); ch = [(57, 64, 69, 72, 76), (53, 60, 65, 69, 72), (60, 67, 72, 76, 79), (55, 62, 67, 71, 74)]; line = [[76, 79, 81, 79, 76, 74, 76, 72], [77, 79, 81, 79, 77, 76, 72, 69], [79, 84, 83, 79, 76, 79, 76, 74], [79, 83, 86, 83, 79, 78, 74, 71]]; b = m.b
    duck = lambda x: x * (1 - .55 * np.exp(-((np.arange(len(x)) / SR) % b) * 9))               # the choir breathes with the kick
    for bar in range(8):
        o, r, c = bar * 4, root[bar % 4], ch[bar % 4]; two, last = bar > 3, bar == 7
        [m(o + p, kick(1.8), .95) for p in (0, 1, 2, 2.75, 3.5)]; [m(o + p, low(note(r), .4, 5), .6) for p in (0, 2, 2.75)]; m(o + 3.5, low(note(r + 12), .2, 6, note(r)), .5); [m(o + p, clap(), .55) for p in (1, 3)]; [m(o + i / 4, hat(i % 4 == 2), .24, .4 * (-1) ** i) for i in range(16)]
        for i, n in enumerate(c): m(o, duck(voice(4 * b, [(0, note(n) * .97), (.03, note(n)), (1, note(n))], "oaoa" if i % 2 else "aeae", tiny=1.4, vib=(5.5 + i * .3, .012))), .15, .8 * (i - 2) / 2)                    # the harmony, held through the bar
        [[m(o + p, voice(.24, [(0, note(n + 12) * .96), (.15, note(n + 12)), (1, note(n + 12))], "ei"), .13, .6 * (1 - i)) for i, n in enumerate(c[2:])] for p in ((1.5, 2.5, 3.5) if two else (1.5, 3.5))]
        [m(o + i * .5, voice(.2, [(0, note(n) * .9), (.2, note(n)), (1, note(n) * .97)], "ia" if i % 2 else "e"), .42, -.15) for i, n in enumerate(line[bar % 4]) if i not in (3, 6)]
        if two: [m(o + i * .5, voice(.2, [(0, note(n + 4 if n % 12 in (0, 5, 7) else n + 3) * .95), (.2, note(n + 4 if n % 12 in (0, 5, 7) else n + 3)), (1, note(n + 4 if n % 12 in (0, 5, 7) else n + 3) * .98)], "a" if i % 2 else "i"), .26, .35) for i, n in enumerate(line[bar % 4]) if i not in (3, 6)]
        [m(o + p, boing(note(r + 12)), .3, q) for p, q in ((.5, -.5), (1.5, .5), (3.5, -.3))]; [m(o + p, sploink(f), .38, q) for p, f, q in ((.75, 420, -.6), (1.75, 620, .6), (2.25, 520, -.3), (3.75, 980, -.5))]
        if bar % 2: m(o + 3.25, voice(.33, [(0, 900), (.35, 2100), (1, 700)], "iau", scream=.4), .42, .2)
        else: m(o + 2.5, yoink(), .48, .35)
        if bar in (3, 7): m(o + 1.9, voice(.9, [(0, 880), (.1, 1760), (.5, 1568), (.8, 1976), (1, 880)], "iaea", scream=.95, vib=(11, .05)), .5)
    return m.out()
BEATS = {"party": party, "boogie": boogie, "yoinky": yoinky, "skinned": skinned, "hoedown": hoedown}
def save(path, x):
    with wave.open(path, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x.T * 32000).astype("<i2").tobytes())
if __name__ == "__main__":
    for n, f in BEATS.items(): x = f(); save(f"{sys.argv[1]}/{n}.wav", x); print(n, x.shape[1] / SR, "s, loudness", round(20 * np.log10(np.sqrt((x ** 2).mean())), 1), "dB")
