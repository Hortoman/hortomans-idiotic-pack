"""How a boss gets its voice: a real person screams, and nearly nothing is done to it.
The first set (2026-12-31, evening) was bent into shape: stretched, flattened, led along drawn lines of pitch, five layers, a growl made of a sum. He heard it at once: "they all sound pre-generated, I want them lively like screeches". Measured (life.py): in the voices he sent ONE screaming line stands far out of the rest (ridge 2.6), in mine it was a smear (1.6).
So now: one ACTOR for each throat (EmoGator, 357 people acting rage, pain, fear; Apache 2.0; cast by roles.py into cards/cast.json), played SLOWER like a tape, so that size, tearing, cracks and breath all grow together and stay alive. Under it at most one more performance, an octave or so lower, by the same person. Then a little valve, a little colour, a little room."""
import json, functools, subprocess; from pathlib import Path
import numpy as np
from scipy.ndimage import uniform_filter1d, median_filter
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
from throat import BANDS
SR = 44100; SRC = Path.home() / "lab/src"; LAB = SRC / "ESC-50/audio"; ACT = SRC / "EmoGator/data/mp3"; HERE = Path(__file__).parent
def load(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "<f4").astype(float)
half = lambda x: resample_poly(x, 1, 2)          # the measuring tools hear at 22 kHz
sos = lambda k, f, x, n=2: sosfilt(butter(n, f, k, fs=SR, output="sos"), x)
def drive(x, g=3., bias=.15): x = x / (np.abs(x).max() + 1e-9); y = np.tanh(g * x + bias) - np.tanh(bias); return sos("highpass", 60, y)
def fades(x, a=.004, z=.05): n = len(x); i, j = max(1, int(a * SR)), max(1, min(n // 2, int(z * SR))); x = x.copy(); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.cos(np.linspace(0, np.pi / 2, j)); return x
@functools.lru_cache(None)
def actor(f, a, b):
    """one performance as it was given, twice as finely sampled, so that slowing it stays clean. A little of what follows is kept: the end of a scream belongs to it"""
    x = load(ACT / f"{f}.mp3"); x = unclick(sos("highpass", 80, x, 3)); i, j = max(0, int((a - .03) * SR)), min(len(x), int((b + .12) * SR)); y = x[i:j]; e = np.sqrt(np.maximum(0, uniform_filter1d(y ** 2, 700))); k = int(np.argmax(e > e.max() * .42)); y = fades(y[max(0, k - 500):], .007, .1)          # the voices he sent are there at once, in a twentieth of a second; people take a run-up
    return resample_poly(y / (np.abs(y).max() + 1e-9), 2, 1)
def tape(x2, r, end=None, start=None):
    """slower, and lower with it. end: how far the tape sags in the last fifth (the fall over the cliff that all his screams have); start: how it gets up to speed"""
    n = int(len(x2) / 2 / r); u = np.linspace(0, 1, n); q = np.full(n, float(r))
    if end: q *= 1 - (1 - end) * np.clip((u - .8) / .2, 0, 1) ** 1.6
    if start: q *= 1 - (1 - start) * np.clip(1 - u / .12, 0, 1) ** 1.5
    pos = np.cumsum(q) * 2; pos = pos[pos < len(x2) - 2]; i = pos.astype(int); f = pos - i; y = x2[i] * (1 - f) + x2[i + 1] * f; return fades(y, .003, .06)
def air(x, g=.3):
    """slowed, a voice loses its spit: the edge is made again out of what it does itself in the middle, so it comes and goes with the scream"""
    m = sos("highpass", 900, x); m = m / (np.sqrt(np.maximum(1e-9, uniform_filter1d(m ** 2, 3000))) * 3 + .06); y = sos("highpass", 3400, np.tanh(3 * m) ** 2 * np.sign(m)); e = np.sqrt(np.maximum(0, uniform_filter1d(x ** 2, 400))); y = y / (np.abs(y).max() + 1e-9) * e; return x + g * y
def tame(x, k=.35): e = np.sqrt(np.maximum(1e-9, uniform_filter1d(x ** 2, 2600))); return x / (e / e.max() + .1) ** k          # a third of a compressor: quiet cracks are heard, but it still breathes
def unclick(x):
    y = np.abs(sos("highpass", 9000, x, 4)); e = y[:len(y) // 44 * 44].reshape(-1, 44).max(1); bad = np.flatnonzero(e > 4.5 * median_filter(e, 61) + .012); low = sosfiltfilt(butter(2, 1800, fs=SR, output="sos"), x); w = np.zeros(len(x))
    for i in bad: w[max(0, i * 44 - 100):i * 44 + 200] = 1
    w = uniform_filter1d(w, 40); return x * (1 - w) + low * w
@functools.lru_cache(None)
def wild(f, a, b): x = unclick(load(LAB / f"{f}.wav")[int(a * SR):int(b * SR)].copy()); x = fades(sos("highpass", 45, x, 3), .01, .08); return resample_poly(x / (np.abs(x).max() + 1e-9), 2, 1)
def tint(x, want, amount=.4, most=7):
    """a hint of the colour of the voices he sent: seven octaves, how loud each is. Seven numbers, no sound of theirs"""
    F = np.fft.rfft(x, len(x) + 4096); f = np.fft.rfftfreq(len(x) + 4096, 1 / SR); P = np.abs(F) ** 2; have = np.array([10 * np.log10(P[(f >= b / 2 ** .5) & (f < b * 2 ** .5)].sum() / P.sum() + 1e-6) for b in BANDS]); d = np.clip((np.maximum(want, -30) - np.maximum(have, -50)) * amount, -most, most); d -= d.max() * .3; return np.fft.irfft(F * 10 ** (np.interp(np.log2(np.maximum(f, 1)), np.log2(BANDS), d) / 20))[:len(x)]
def colour(*names, w=None): C = [json.loads((HERE / f"cards/voice_{n}.json").read_text())["colour"] for n in names]; return np.average(C, axis=0, weights=w)
@functools.lru_cache(None)
def hall(t60, dark):
    r = np.random.default_rng(5); n = int(t60 * 1.1 * SR); t = np.arange(n) / SR; h = r.normal(size=n) * 10 ** (-3 * t / t60) * np.minimum(1, t / .015); h = sos("lowpass", dark, sos("highpass", 250, h)); h[: int(.012 * SR)] = 0; return h / np.sqrt((h ** 2).sum())
def room(x, t60=.8, wet=.16, dark=3500):
    if not wet: return x
    m = int(t60 * .7 * SR); y = fftconvolve(np.pad(x, (0, m)), hall(t60, dark))[:len(x) + m]; k = np.sqrt((x ** 2).mean() / ((y ** 2)[:len(x)].mean() + 1e-12)); y *= wet * k; y[:len(x)] += x; n = int(.15 * SR); y[-n:] *= np.linspace(1, 0, n); return y
def mix(*layers):
    n = max(len(x) + int(d * SR) for x, g, d in layers); y = np.zeros(n)
    for x, g, d in layers: i = int(d * SR); y[i:i + len(x)] += g * x / (np.sqrt(np.percentile(uniform_filter1d(x ** 2, 2205), 85)) + 1e-9)
    return y / 6
def finish(x, lufs=-13.):
    x = sos("highpass", 60, x, 3); w = sos("highpass", 1000, x, 1) * .8 + x * .6; k = np.sqrt(np.percentile(uniform_filter1d(w ** 2, 4410), 92)); x = x * 10 ** (lufs / 20) / k; x = np.tanh(x * 1.05) * .93; n = 40; x[:n] *= np.linspace(0, 1, n); x[-600:] *= np.linspace(1, 0, 600); return x
