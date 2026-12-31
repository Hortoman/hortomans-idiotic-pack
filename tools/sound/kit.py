"""The instruments. Everything here is sums, noise and filters: no recording, no sample, nobody's song. One tick of the game is exactly 2205 samples, so a tick is the unit of time everywhere.
    b = Bus(ticks=960, loop=True); b.put(tom(70), tick=12, gain=.8, pan=-.3, wet=.4); x = b.out(space=4)
loop=True: whatever rings over the end is laid over the beginning, echo included, so the loop has no seam."""
import numpy as np
from numba import njit
from scipy.signal import butter, sosfilt, lfilter
SR = 44100; TICK = SR // 20; rng = np.random.default_rng(1)
def seed(n):
    global rng; rng = np.random.default_rng(n)
T = lambda s: np.arange(int(s * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
norm = lambda x: x / max(1e-9, np.abs(x).max())
def filt(x, f, kind="low", n=2): return sosfilt(butter(n, np.clip(np.asarray(f, float), 15, SR * .47), kind, fs=SR, output="sos"), x)
lp = lambda x, f, n=2: filt(x, f, "low", n); hp = lambda x, f, n=2: filt(x, f, "high", n); bp = lambda x, a, b, n=2: filt(x, (a, b), "band", n)
def peak(x, f, q, db):
    A = 10 ** (db / 40); w = 2 * np.pi * f / SR; a = np.sin(w) / (2 * q); c = np.cos(w); return lfilter([(1 + a * A) / (1 + a / A), -2 * c / (1 + a / A), (1 - a * A) / (1 + a / A)], [1, -2 * c / (1 + a / A), (1 - a / A) / (1 + a / A)], x)
def ad(n, a=.005, r=.05): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (n / SR - t) / max(r, 1e-4)).clip(0)
def wander(n, rate, lo=0., hi=1.):          # a slow hand on a knob
    k = max(4, int(n / SR * rate) + 3); p = rng.uniform(lo, hi, k); x = np.linspace(0, k - 1.001, n); i = x.astype(int); u = x - i; u = u * u * (3 - 2 * u); return p[i] * (1 - u) + p[np.minimum(i + 1, k - 1)] * u
noise = lambda n: rng.normal(0, 1, n)

# ---- strings
@njit(cache=True)
def _pluck(x, n, period, damp, keep):
    N = int(period); fr = period - N; buf = np.zeros(n); last = 0.
    for i in range(n):
        v = x[i] if i < len(x) else 0.
        if i > N + 1:
            d = buf[i - N] * (1 - fr) + buf[i - N - 1] * fr; last = d * (1 - damp) + last * damp; v += last * keep
        buf[i] = v
    return buf
def pluck(f, sec, damp=.35, decay=3., pick=.6):
    p = SR / f - damp / (1 - damp); k = lp(noise(int(SR / f) + 1), 1500 + 7000 * pick, 1); return _pluck(k, int(sec * SR), p, damp, .001 ** (1 / f / decay))
def amp(x, drive=8., dark=4200.):
    """an amplifier that has had enough, and the box in front of it"""
    x = hp(norm(x), 90); y = np.tanh(drive * peak(x, 700, .7, 5)); y = np.tanh(1.6 * y + .15) - .148; return norm(lp(peak(peak(hp(y, 70), 110, 1, 4), 2300, 1.1, 4), dark, 4))
def chord(m, sec, drive=8., mute=False, notes=(0, 7, 12), dark=4200., scrape=.25):
    """a distorted chord, root as a midi note. mute: the palm on the strings"""
    n = int(sec * SR); d, dec = (.62, .22) if mute else (.3, 5.); x = sum(pluck(hz(m + k) * (1 + rng.normal(0, .0009)), sec, d, dec, .35 if mute else .7) * g for k, g in zip(notes, (1, .8, .6, .5, .5)))
    x = amp(x, drive * (.8 if mute else 1), dark); s = hp(noise(n), 2500) * np.exp(-T(sec)[:n] * 90) * scrape; return (x + s) * ad(n, .001, min(.06, sec / 4)) * (np.exp(-T(sec)[:n] * 5) if mute else 1)
def saw(f, n, ph=None):
    f = np.broadcast_to(np.asarray(f, float), (n,)); d = f / SR; p = (np.cumsum(d) + (rng.uniform() if ph is None else ph)) % 1; y = 2 * p - 1; a = p < d; b = p > 1 - d; u = np.where(a, p / d, 0); v = np.where(b, (p - 1) / d, 0); return y - np.where(a, 2 * u - u * u - 1, 0) - np.where(b, v * v + 2 * v + 1, 0)
def bowed(m, sec, press=.5, slide=0., attack=.35, bright=1800.):
    """something with strings, bowed too hard. press: how much it grates; slide: half tones it moves on the way"""
    n = int(sec * SR); t = np.linspace(0, 1, n); f = hz(m + slide * t ** 1.5) * (1 + .004 * press * lp(noise(n), 30) * 8 + .0025 * np.sin(2 * np.pi * 5.1 * T(sec)[:n])); x = saw(f, n) + .6 * saw(f * 1.004, n)
    x *= 1 + press * .9 * norm(lp(noise(n), 60)); x += press * .35 * bp(noise(n), 900, 3500) * np.abs(x); y = sum(bp(x, c / 1.25, c * 1.25, 1) * g for c, g in ((130, .8), (290, 1), (460, .9), (850, .7), (1500, .5))) + .35 * lp(x, 200)
    return norm(lp(np.tanh((1 + 2 * press) * norm(y)), bright)) * ad(n, attack, min(.5, sec / 3))
# ---- throats
VOW = {"a": (700, 1150, 2600), "o": (450, 800, 2500), "u": (310, 720, 2300), "e": (500, 1800, 2500), "i": (290, 2200, 2900)}
def choir(ms, sec, vowel="o", to=None, n_each=4, air=.05, attack=.8, shift=0.):
    """many low voices. ms: midi notes; to: the vowel they open into; shift: half tones all of them slide"""
    n = int(sec * SR); u = np.linspace(0, 1, n); x = np.zeros(n)
    for m in ms:
        for _ in range(n_each): x += saw(hz(m + shift * u ** 2 + rng.normal(0, .09)) * (1 + .006 * np.sin(2 * np.pi * rng.uniform(4.3, 5.8) * T(sec)[:n] + rng.uniform(0, 6)) + .003 * wander(n, 2, -1, 1)), n) * wander(n, 1.2, .5, 1)
    x = lp(x, 3800) + air * noise(n) * len(ms); say = lambda v: sum(bp(x, f * .9, f * 1.1, 1) * g for f, g in zip(VOW[v], (1, .6, .22))); y = say(vowel); y = y * (1 - u) + say(to) * u if to else y
    return norm(y) * ad(n, min(attack, sec / 2), min(1.2, sec / 2.5))
def throat(sec, m=38, up=5., rough=.8, vowel="a", to="o"):
    """one very big animal: opens, breaks, falls"""
    n = int(sec * SR); u = np.linspace(0, 1, n); f = hz(m + up * np.sin(np.pi * u ** .55)) * (1 + .05 * rough * norm(lp(noise(n), 45))); x = saw(f, n) + .8 * saw(f / 2, n) * rough + .5 * noise(n) * rough
    y = sum(bp(x, f0 * .8, f0 * 1.25, 1) * g for f0, g in zip(VOW[vowel], (1, .8, .5))) * (1 - u) + sum(bp(x, f0 * .8, f0 * 1.25, 1) * g for f0, g in zip(VOW[to], (1, .8, .4))) * u; return norm(np.tanh(4 * norm(y)) * (1 + .5 * rough * np.sin(2 * np.pi * 27 * T(sec)[:n]))) * ad(n, .05, sec * .45)
def breath(sec, inn=True, deep=.5):
    n = int(sec * SR); u = np.linspace(0, 1, n); x = noise(n); lo, hi = bp(x, 180, 700), bp(x, 800, 2600); e = u ** 1.4 * np.minimum(1, (1 - u) * 14) if inn else np.minimum(1, u * 12) * (1 - u) ** 1.6; return norm((lo * (1 + deep) + hi * (u if inn else 1 - u) * .9) * (1 + .35 * norm(lp(noise(n), 18)))) * e
# ---- things that are struck
def modal(f, ratios, decay, sec, hard=.3, spread=.004):
    t = T(sec); x = sum(np.sin(2 * np.pi * f * r * (1 + rng.normal(0, spread)) * t + rng.uniform(0, 6)) * g * np.exp(-t / (decay * (1.6 / (1 + .35 * i)))) for i, (r, g) in enumerate(ratios) if f * r < SR * .45); return norm(x + hard * hp(noise(len(t)), 1500) * np.exp(-t * 160)) * ad(len(t), .0008, min(.05, sec / 3))
GONG = [(1, 1), (1.47, .9), (1.93, .7), (2.41, .8), (2.98, .6), (3.71, .5), (4.45, .45), (5.63, .35), (6.9, .3), (8.8, .2)]; BONE = [(1, 1), (2.71, .6), (5.15, .35), (8.4, .2)]; LINK = [(1, 1), (1.52, .8), (2.76, .8), (4.07, .6), (5.4, .5), (7.7, .4)]
gong = lambda f=62, sec=5: modal(f, GONG, sec / 3, sec, .15); bone = lambda f=950: modal(f * rng.uniform(.94, 1.06), BONE, .022, .16, .5); link = lambda f=1400: modal(f * rng.uniform(.9, 1.1), LINK, .12, .5, .3); anvil = lambda f=520: modal(f, LINK, .5, 1.8, .6)
def tom(f=70, sec=.9, hit=.5, skin=.35):
    t = T(sec); x = np.sin(2 * np.pi * np.cumsum(f * (1 + hit * np.exp(-t * 28))) / SR) * np.exp(-t * 3.6 / sec) + .4 * np.sin(2 * np.pi * f * 1.59 * t) * np.exp(-t * 11); return norm(np.tanh(2.2 * x) + skin * bp(noise(len(t)), 300, 3200) * np.exp(-t * 55)) * ad(len(t), .001, .1)
def kick(sec=.45): t = T(sec); return norm(np.tanh(3 * np.sin(2 * np.pi * (47 * t + 5.5 * (1 - np.exp(-t * 32)))) * np.exp(-t * 8)) + .35 * bp(noise(len(t)), 1500, 5000) * np.exp(-t * 200)) * ad(len(t), .0006, .08)
def snare(sec=.35): t = T(sec); return norm(np.sin(2 * np.pi * 178 * t) * np.exp(-t * 22) + .9 * bp(noise(len(t)), 700, 7500) * np.exp(-t * 15)) * ad(len(t), .0006, .05)
def ride(sec=.6): t = T(sec); return norm(modal(3100, LINK, .3, sec, .5) * .5 + hp(noise(len(t)), 6500) * np.exp(-t * 9) * .7)
# ---- air, water, depth
def drip(f=900, sec=.12): t = T(sec); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * (t / sec) ** 2)) / SR) * np.exp(-t * 34) * ad(len(t), .002, .02)
def ground(f, sec, depth=.6): n = int(sec * SR); t = T(sec)[:n]; return norm(np.tanh(1.8 * np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.003 * t)) * wander(n, .4, 1 - depth, 1)) * ad(n, 1, 1)
def wind(n, lo=200, hi=900, gust=.25): x = noise(n); a, b = bp(x, lo, (lo * hi) ** .5), bp(x, (lo * hi) ** .5, hi); w = wander(n, gust); return norm(a * (.4 + .6 * w) + b * w ** 2)
def riser(sec, m=38, up=12, rough=.5):
    """goes somewhere and stops dead when it is there"""
    n = int(sec * SR); u = np.linspace(0, 1, n); x = sum(saw(hz(m + k + up * u ** 2.2) * (1 + .002 * j), n) for k in (0, 6, 13) for j in (-1, 1)); x = lp(x, 500, 1) * (1 - u) + lp(x, 5000, 1) * u; x = norm(x) + rough * norm(bp(noise(n), 600, 6000)) * u ** 2; return norm(x * (1 + .4 * np.sin(2 * np.pi * np.cumsum(3 + 15 * u ** 2) / SR))) * (.03 + .97 * u ** 2.4) * ad(n, .02, .012)
def boom(sec=2.6, f=34, dirt=.6): t = T(sec); x = np.tanh(3 * np.sin(2 * np.pi * (f * t + 9 * (1 - np.exp(-t * 11)))) * np.exp(-t * 2.6 / sec * 1.8)); return norm(x + dirt * lp(noise(len(t)), 900) * np.exp(-t * 7) + .4 * bp(noise(len(t)), 900, 5000) * np.exp(-t * 45)) * ad(len(t), .0006, .4)

# ---- the room and the way out
def room(sec, dark=3200., n=None):
    m = int(sec * 1.3 * SR); t = np.arange(m) / SR; out = []
    for _ in (0, 1): x = noise(m); lo, hi = lp(x, dark * .35, 1), x - lp(x, dark * .35, 1); y = lo * np.exp(-6.9 * t / sec) + lp(hi, dark, 1) * np.exp(-6.9 * t / sec * 2.2); y *= np.minimum(1, t / .02 + .15); [y.__setitem__(int(rng.uniform(.008, .09) * SR), rng.uniform(-9, 9)) for _ in range(9)]; out.append(y / np.sqrt((y ** 2).sum()))
    return np.stack(out)
class Bus:
    def __init__(s, ticks, loop=False, tail=3.): s.loop = loop; s.n = int(ticks * TICK); s.len = s.n if loop else s.n + int(tail * SR); s.dry = np.zeros((2, s.len)); s.wet = np.zeros((2, s.len))
    def put(s, x, tick=0., gain=1., pan=0., wet=.2, duck=None):
        i = int(round(tick * TICK)); x = np.asarray(x); x = x if x.ndim == 2 else np.stack([x * min(1, 1 - pan), x * min(1, 1 + pan)]); x = x * gain
        if s.loop:
            k = 0; i %= s.len
            while k < x.shape[1]: m = min(s.len - i, x.shape[1] - k); s.dry[:, i:i + m] += x[:, k:k + m] * (1 - wet * .5); s.wet[:, i:i + m] += x[:, k:k + m] * wet; k += m; i = 0
            return s
        if i < 0: x = x[:, -i:]; i = 0
        m = min(s.len - i, x.shape[1])
        if m > 0: s.dry[:, i:i + m] += x[:, :m] * (1 - wet * .5); s.wet[:, i:i + m] += x[:, :m] * wet
        return s
    def held(s, x_of, gain=1., pan=0., wet=.3):
        """something that never stops, in a loop: made two seconds too long, and the end is folded over the beginning"""
        f = 2 * SR; x = x_of(s.n / SR + 2.01)[:s.n + f]; u = np.linspace(0, np.pi / 2, f); y = x[:s.n].copy(); y[:f] = y[:f] * np.sin(u) + x[s.n:s.n + f] * np.cos(u); return s.put(y, 0, gain, pan, wet)
    def cut(s, a, b, fade=.02):
        """silence, room and all, between two ticks (scenes only)"""
        i, j, k = int(a * TICK), int(b * TICK), int(fade * SR); e = np.ones(s.len); e[i:j] = 0; e[max(0, i - k):i] = np.linspace(1, 0, i - max(0, i - k)); s.gate = getattr(s, "gate", 1) * e; return s
    def out(s, space=3., dark=3200., level=1.6, floor=28):
        h = room(space, dark); N = s.len if s.loop else s.len + h.shape[1]; N2 = N if s.loop else 1 << int(np.ceil(np.log2(N)))
        if s.loop and h.shape[1] > N: h = h[:, :N]
        w = np.fft.irfft(np.fft.rfft(s.wet, N2) * np.fft.rfft(h, N2), N2)[:, :s.len]; x = s.dry + w * 1.1; x = x * getattr(s, "gate", 1.)
        X = np.fft.rfft(x, s.len if s.loop else N2); f = np.fft.rfftfreq(s.len if s.loop else N2, 1 / SR); X *= 1 / np.sqrt(1 + (floor / np.maximum(f, 1)) ** 6); x = np.fft.irfft(X, s.len if s.loop else N2)[:, :s.len]
        r = np.sqrt((x ** 2).mean()); x = np.tanh(x / max(r, 1e-9) * .085 * level) * .93          # the last tanh knows no time, so a loop stays a loop
        if not s.loop: k = int(1.2 * SR); x[:, -k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
        return x
