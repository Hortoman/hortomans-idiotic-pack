"""A throat that is not there: real recordings of animals and people (all given to the public, CC0), bent into the shape of a monster's cry.
Nothing here is made of sums. A cry is: a LEAD (what screams) led along a line of pitch, a WEIGHT under it (a bull, a snore), GRIT, breath; torn the way a real throat tears (it slips into half and third of its own pitch); then the colour of the voices he sent, and a little room.
What was learned from those voices, and where the numbers come from: cards/voice_*.json (throat.py), told in .synaptic/knowledge/building/boss-voices.md"""
import json, functools, subprocess; from pathlib import Path
import numpy as np
from scipy.ndimage import uniform_filter1d, median_filter
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
from throat import pitch, BANDS
SR = 44100; LAB = Path.home() / "lab/src/ESC-50/audio"; HERE = Path(__file__).parent
# name: (recording, from, to) in seconds. ESC-50 keeps the freesound number in the name; who recorded what: voices_from.md
CLIPS = dict(pig_scream=("1-260640-A-2", .3, 3.2), pig_scream2=("1-260640-B-2", 1.2, 4.6), pig_scream3=("1-260640-C-2", .2, 3.4), pig_96=("3-233151-A-2", 0, 1.5), pig_fight=("4-132383-B-2", .4, 4.4), pig_grunt=("2-166644-B-2", 0, 4.6), pig_grunt2=("2-166644-C-2", 2.85, 4.2), pig_sleep=("2-158746-B-2", 1.8, 4.8),
    bull=("1-202111-A-3", .56, 1.9), bull2=("1-202111-A-3", 3.04, 4.3), cow_far=("5-194899-B-3", .1, 2.4), cow_torn=("5-194899-A-3", .4, 1.25), cow_torn2=("5-194899-D-3", 0, 2.2), cow_old=("5-194899-C-3", .74, 2.45), cow_long=("2-104877-A-3", 0, 3.6), cow_near=("3-163727-A-3", 0, 1.95),
    cock=("3-154957-A-1", .1, 2.5), cock2=("5-200334-A-1", .92, 2.4), cock3=("4-208021-A-1", .05, 1.95), cock4=("3-163288-A-1", 2.2, 3.8), cock5=("1-27724-A-1", 0, 2.),
    cat_fight=("4-133047-B-5", 0, 1.), cat_fight2=("4-133047-B-5", 1.18, 1.95), cat_howl=("4-133047-A-5", 0, 4.6), cat_howl2=("4-133047-C-5", 0, 4.7), cat_attack=("3-146972-A-5", .08, .67), cat_low=("3-146965-A-5", 0, 2.4), cat_wants=("4-149940-A-5", 0, 4.8),
    child=("1-211527-A-20", .75, 4.6), child2=("3-151080-A-20", 1.54, 4.7), child3=("3-152007-D-20", .06, 2.7), child4=("4-185575-A-20", .08, 2.95), child5=("1-187207-A-20", .3, 1.9),
    laugh=("4-164243-A-26", 0, 4.2), laugh2=("4-167571-A-26", 0, 1.95), laugh3=("5-259514-A-26", 2.56, 4.95), laugh4=("5-263775-B-26", 3.16, 4.75), laugh5=("1-33658-A-26", 0, 1.3), laugh6=("3-118487-A-26", .97, 2.2),
    cough=("1-63679-A-24", 0, 1.5), cough2=("2-87799-A-24", .38, 2.1), cough3=("4-154443-A-24", .02, .8), cough4=("5-184871-A-24", 3.38, 4.35), cough5=("5-184871-A-24", .13, 1.1), breath=("1-30709-A-23", 0, 4.4), breath2=("2-54961-A-23", 0, 2.5), breath3=("4-205526-B-23", 0, 4.8), breath_scared=("5-238492-A-23", 0, 2.4), breath_w=("3-112557-A-23", 2.5, 3.6),
    snore=("2-52001-A-28", 0, 1.05), snore2=("3-151557-B-28", 1.46, 3.), snore3=("1-20545-A-28", 0, .9), snore_dog=("5-234145-A-28", 0, 3.1),
    creak=("1-51805-A-33", 2., 4.7), creak2=("1-51805-C-33", .03, 2.15), creak3=("1-51805-G-33", .03, 2.5), creak4=("4-107122-A-33", 0, 4.2), creak5=("4-132839-A-33", 0, 4.9), creak6=("1-51805-F-33", 0, 1.4), wood=("3-94355-A-33", 0, 2.5), pier=("5-191497-A-33", 0, 3.9), crow=("4-138344-A-9", 0, 3.))
def load(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "<f4").astype(float)
half = lambda x: resample_poly(x, 1, 2)          # the measuring tools hear at 22 kHz
sos = lambda k, f, x, n=2: sosfilt(butter(n, f, k, fs=SR, output="sos"), x)
def clean(x): x = sos("highpass", 45, x, 3); x = x / (np.abs(x).max() + 1e-9); n = 400; x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
def unclick(x):
    """a knock on the microphone, taken out: only what is suddenly bright for a thousandth of a second"""
    y = np.abs(sos("highpass", 9000, x, 4)); e = y[:len(y) // 44 * 44].reshape(-1, 44).max(1); bad = np.flatnonzero(e > 4.5 * median_filter(e, 61) + .012); low = sosfiltfilt(butter(2, 1800, fs=SR, output="sos"), x); w = np.zeros(len(x))
    for i in bad: w[max(0, i * 44 - 100):i * 44 + 200] = 1
    w = uniform_filter1d(w, 40); return x * (1 - w) + low * w
def even(x, how=.7):
    """a scream does not breathe: the loudness of a recording is laid flat, as a compressor does"""
    e = np.sqrt(np.maximum(1e-9, uniform_filter1d(x ** 2, 2200))); return x / (e + e.max() * .06) ** how * e.max() ** how
@functools.lru_cache(None)
def clip(n):
    f, a, b = CLIPS[n]; x = clean(unclick(load(LAB / f"{f}.wav")[int(a * SR):int(b * SR)].copy())); P = pitch(half(x)); s = P[:, 1] > .5; base = float(np.median(P[s, 0])) if s.any() else 300.; p = P[:, 0].copy(); p[~s] = np.nan
    while True:                                                                       # the ear jumps an octave where the throat did not
        q = np.where(p > base * 1.6, p / 2, np.where(p < base / 1.6, p * 2, p)); 
        if np.allclose(np.nan_to_num(q), np.nan_to_num(p)) or not np.isfinite(q).any(): break
        p = np.where(np.abs(np.log2(np.nan_to_num(q, nan=base) / base)) < np.abs(np.log2(np.nan_to_num(p, nan=base) / base)), q, p)
        break
    i = np.arange(len(p)); ok = np.isfinite(p); p = np.interp(i, i[ok], p[ok]) if ok.any() else np.full(len(p), base); return x, median_filter(p, 9), base
def stretch(x, n):
    """longer or shorter without changing the pitch: pieces of 60 ms laid where they fit best"""
    n = int(n); w, h, s = 2646, 661, 500; win = np.hanning(w); y = np.zeros(n + 2 * w); c = np.zeros(n + 2 * w); L = len(x) - w - 2 * s - 1
    if L < h: x = np.concatenate([x] * (2 + (w + 2 * s) // max(1, len(x)))); L = len(x) - w - 2 * s - 1
    last = None
    for k in range(n // h + 1):
        at = int(k * h / max(n, 1) * L) + s
        if last is not None: want = x[last + h:last + h + 900]; zone = x[at - s:at + s + 900]; r = np.correlate(zone, want, "valid"); e = np.sqrt(np.maximum(1e-9, np.convolve(zone ** 2, np.ones(900), "valid"))); at = at - s + int(np.argmax(r / e))
        y[k * h:k * h + w] += x[at:at + w] * win; c[k * h:k * h + w] += win; last = min(at, len(x) - w - h - 901) if len(x) > w + h + 901 else at
    return (y / np.maximum(c, .3))[:n]
def line(points, n): u, f = zip(*points); g = np.interp(np.linspace(0, 1, n), u, np.log2(f)); return 2 ** uniform_filter1d(g, max(3, int(.02 * SR)), mode="nearest")
def shake(n, hz, r):
    """an unsteady hand: smooth chance, about hz times a second"""
    k = max(4, int(n / SR * hz) + 3); return np.interp(np.linspace(0, k - 1, n), np.arange(k), r.normal(size=k))
def lead(name, points, secs, r, jitter=.012, flat=.75, free=0.):
    """the recording is made to follow a line of pitch [(when 0..1, Hz)...], its own small breaks left in. free: how much of its own melody stays"""
    x, p, base = clip(name); x = even(x, flat); n = int(secs * SR); f = line(points, n) * 2 ** (shake(n, 28, r) * jitter + shake(n, 5, r) * jitter * 1.5); src = lambda u: np.interp(u * len(p), np.arange(len(p)), p); u = np.linspace(0, 1, n); s = src(u) ** (1 - free) * base ** free; rate = f / s; pos = np.cumsum(rate); y = stretch(x, int(pos[-1]) + 64); y = np.interp(pos, np.arange(len(y)), y); return y, f
def bend(name, ratio, secs, r, wob=.01, flat=.6):
    """a recording only slowed or sped, not led: for grunts, breath, creaks, whatever has no note"""
    x = even(clip(name)[0], flat); n = int(secs * SR); rate = ratio * 2 ** (shake(n, 6, r) * wob * 3) if np.isscalar(ratio) else line(ratio, n); pos = np.cumsum(np.broadcast_to(rate, n)); y = stretch(x, int(pos[-1]) + 64); return np.interp(pos, np.arange(len(y)), y)
def tear(x, f, how, r):
    """a throat pushed too far swings at half and at a third of its pitch as well: that is what a growl is"""
    n = len(x); f = np.asarray(f)[:n]; ph = 2 * np.pi * np.cumsum(f * (1 + .03 * shake(n, 60, r))) / SR; w = np.clip(.5 + .6 * shake(n, 4, r), 0, 1); s = w * np.sin(ph / 2) + (1 - w) * np.sin(ph / 3) + .5 * shake(n, 90, r); return x * (1 - how * .5 * (1 + np.clip(s, -1, 1)))
def drive(x, g=3., bias=.15): x = x / (np.abs(x).max() + 1e-9); y = np.tanh(g * x + bias) - np.tanh(bias); return sos("highpass", 60, y)
def shape(n, up=.03, down=.18, body=((0, 1), (1, .85))): t = np.arange(n) / SR; T = n / SR; e = np.interp(t / T, *zip(*body)); return e * np.minimum(1, t / up) ** .7 * np.clip((T - t) / down, 0, 1) ** 1.3
VOWELS = dict(a=(760, 1250, 2600), e=(480, 1900, 2550), i=(290, 2250, 3000), o=(480, 850, 2500), u=(310, 760, 2300), r=(420, 1150, 1500), h=(600, 1500, 2500))
def say(x, sounds, big=1.):
    """a mouth around any sound: the three hollows of each vowel, gliding from one into the next. big: the size of the skull"""
    N, H = 1024, 256; n = len(x); x = np.pad(x, (N, 2 * N)); k = (len(x) - N) // H; w = np.hanning(N); F = np.fft.rfftfreq(N, 1 / SR); y = np.zeros(len(x)); V = np.log(np.array([VOWELS[s] for s in sounds], float) / big); u = np.clip((np.arange(k) * H - N) / n, 0, 1) * (len(sounds) - 1)
    for i in range(k):
        a = int(min(u[i], len(sounds) - 1.001)); q = u[i] - a; q = q * q * (3 - 2 * q); f = np.exp(V[a] * (1 - q) + V[min(a + 1, len(V) - 1)] * q); G = .05 + sum(g / (1 + ((F - c) / (70 + c * .07)) ** 2) for c, g in zip(f, (1, .8, .5))); y[i * H:i * H + N] += np.fft.irfft(np.fft.rfft(x[i * H:i * H + N] * w) * G) * w
    return y[N:N + n] / 1.5
def through(mod, car, bands=26):
    """what the first one says, said by the second: a person's voice in the mouth of creaking wood"""
    n = min(len(mod), len(car)); mod, car = mod[:n], car[:n]; e = np.geomspace(90, 9000, bands + 1); out = np.zeros(n)
    for a, b in zip(e[:-1], e[1:]):
        s = butter(2, [a, b], "band", fs=SR, output="sos"); m, c = sosfilt(s, mod), sosfilt(s, car); env = lambda q: np.sqrt(np.maximum(0, uniform_filter1d(q ** 2, 700))); out += c / (env(c) + 1e-3) * env(m)
    return out / (np.abs(out).max() + 1e-9)
def tint(x, want, amount=.75, most=14):
    """the colour of the voices he sent: seven octaves, how loud each is. Seven numbers, no sound of theirs"""
    F = np.fft.rfft(x, len(x) + 4096); f = np.fft.rfftfreq(len(x) + 4096, 1 / SR); P = np.abs(F) ** 2; have = np.array([10 * np.log10(P[(f >= b / 2 ** .5) & (f < b * 2 ** .5)].sum() / P.sum() + 1e-6) for b in BANDS]); d = np.clip((np.maximum(want, -34) - np.maximum(have, -60)) * amount, -most, most); d -= d.max() * .3; return np.fft.irfft(F * 10 ** (np.interp(np.log2(np.maximum(f, 1)), np.log2(BANDS), d) / 20))[:len(x)]
def colour(*names, w=None): C = [json.loads((HERE / f"cards/voice_{n}.json").read_text())["colour"] for n in names]; return np.average(C, axis=0, weights=w)
@functools.lru_cache(None)
def hall(t60, dark):
    r = np.random.default_rng(5); n = int(t60 * 1.1 * SR); t = np.arange(n) / SR; h = r.normal(size=n) * 10 ** (-3 * t / t60) * np.minimum(1, t / .015); h = sos("lowpass", dark, sos("highpass", 250, h)); h[: int(.012 * SR)] = 0; return h / np.sqrt((h ** 2).sum())
def room(x, t60=.9, wet=.25, dark=3500):
    if not wet: return x
    y = fftconvolve(np.pad(x, (0, int(t60 * .75 * SR))), hall(t60, dark))[:len(x) + int(t60 * .75 * SR)]; k = np.sqrt((x ** 2).mean() / ((y ** 2)[:len(x)].mean() + 1e-12)); y *= wet * k; y[:len(x)] += x; n = int(.15 * SR); y[-n:] *= np.linspace(1, 0, n); return y
def mix(*layers):
    n = max(len(x) + int(d * SR) for x, g, d in layers); y = np.zeros(n)
    for x, g, d in layers: i = int(d * SR); y[i:i + len(x)] += g * x / (np.sqrt((x ** 2).mean()) + 1e-9)
    return y / 6
def finish(x, lufs=-13.):
    x = sos("highpass", 55, x, 3); w = sos("highpass", 1000, x, 1) * .8 + x * .6; k = np.sqrt(np.percentile(uniform_filter1d(w ** 2, 4410), 90)); x = x * 10 ** (lufs / 20) / k; x = np.tanh(x * 1.05) * .93; n = 60; x[:n] *= np.linspace(0, 1, n); x[-600:] *= np.linspace(1, 0, 600); return x
