"""Takes a recording of voices apart, cry by cry, and writes down how they are MADE: never the sound itself.
    python3 throat.py RECORDING OUT.json [name]
For each cry: how long, how fast it opens, its pitch at the start, the middle and the end (the fall), how torn it is (roughness: how much its loudness shakes 30 to 150 times a second), how much is tone and how much is breath, the share below 200 Hz, its colour, and how long the room rings after it."""
import json, sys
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt, hilbert
from listen import load, SR
H = 220
def loud(m, w=H): return 20 * np.log10(np.sqrt(np.maximum(0, uniform_filter1d(m ** 2, w * 3)[::w])) + 1e-6)
def cries(m, floor=-34, gap=.12, least=.18):
    """[from, to] of every cry in samples: from the first loud moment to where it lets go (18 dB under its top); the room after it is counted apart"""
    L = loud(m); L -= L.max(); on, out, i = L > floor, [], 0
    while i < len(L):
        if not on[i]: i += 1; continue
        j = i; quiet = 0
        while j < len(L) and quiet < gap * SR / H: quiet = 0 if on[j] else quiet + 1; j += 1
        j -= quiet; top = L[i:j].max(); k = i + np.flatnonzero(L[i:j] > top - 14)
        if (j - i) * H / SR > least: out.append((i * H, int(k[-1] + 1) * H, j * H))
        i = j + 1
    return out
def pitch(m, lo=70, hi=1800, n=2048, h=441):
    """the pitch every 10 ms with how sure it is: the ear's own way, likeness of the wave to itself a little later"""
    o = []
    for i in range(0, max(1, len(m) - n), h):
        x = m[i:i + n] * np.hanning(n); F = np.fft.rfft(x, 2 * n); a = np.fft.irfft(np.abs(F) ** 2)[:n]; w = np.hanning(n); W = np.fft.irfft(np.abs(np.fft.rfft(w, 2 * n)) ** 2)[:n]; r = a / (a[0] + 1e-12) / (W / W[0] + 1e-3); A, B = int(SR / hi), int(SR / lo); q = r[A:B]
        p = np.flatnonzero((q[1:-1] > q[:-2]) & (q[1:-1] > q[2:])) + 1
        if not len(p) or q[p].max() <= .05: o.append((0, 0)); continue
        b = q[p].max(); k = p[np.flatnonzero(q[p] > b * .88)[0]]; o.append((SR / (A + k), float(q[k])))
    return np.array(o)
def torn(m):
    e = np.abs(hilbert(sosfiltfilt(butter(3, [300, 5000], "band", fs=SR, output="sos"), m))); e = e / (uniform_filter1d(e, int(SR * .06)) + 1e-6); return float(np.std(sosfiltfilt(butter(2, [30, 150], "band", fs=SR, output="sos"), e)))
BANDS = [100, 200, 400, 800, 1600, 3200, 6400]
def colour(m): F = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); t = F.sum() + 1e-9; return [round(float(10 * np.log10(F[(f >= b / 2 ** .5) & (f < b * 2 ** .5)].sum() / t + 1e-6)), 1) for b in BANDS]
def one(m, tail=None):
    P = pitch(m); s = P[:, 1] > .45; n = len(P); g = lambda a, b: (lambda q: round(float(np.median(q))) if len(q) else 0)(P[int(a * n):max(int(a * n) + 1, int(b * n)), 0][s[int(a * n):max(int(a * n) + 1, int(b * n))]]); L = loud(m); up = np.flatnonzero(L > L.max() - 6)
    F = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR)
    return dict(long=round(len(m) / SR, 2), opens=round(float(up[0] * H / SR), 3), pitch=[g(0, .15), g(.35, .65), g(.92, 1)], tone=round(float(P[:, 1].mean()), 2), torn=round(torn(m), 3), low=round(float(F[f < 200].sum() / F.sum()), 3), colour=colour(m), **({"rings": round(tail, 2)} if tail is not None else {}))
def main(path, out, name=""):
    m = load(path).mean(0); R = [dict(at=round(a / SR, 1), **one(m[a:b], (c - b) / SR)) for a, b, c in cries(m)]; med = lambda k: float(np.median([r[k] for r in R]))
    json.dump(dict(name=name, cries=len(R), usual={k: round(med(k), 3) for k in ("long", "opens", "tone", "torn", "low", "rings")}, colour=[round(float(np.median([r["colour"][i] for r in R])), 1) for i in range(7)], each=R), open(out, "w"), indent=None); return R
if __name__ == "__main__":
    for r in main(*sys.argv[1:4]): print(r)
