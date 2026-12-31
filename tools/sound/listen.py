"""Listens to a song he likes and writes down HOW it is, never WHAT it plays: speed, weight, dirt, room, how it breathes. No melody, no riff, no recording is kept, only the numbers.
    python3 listen.py SONG [SONG ...]            prints a card for each and keeps it in cards/<name>.json
    python3 listen.py --truth                    checks itself on beats whose speed and key are known
The numbers become the knobs of a palette (palette.py). The file itself never goes into the repository.
Not measured: how distorted it is (three measures tried, none told a filthy guitar from a choir), and whether bpm is the beat or half of it. Those two I judge by what he says."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent; SR = 22050; H = 512; N = 2048; NAMES = "C C# D Eb E F F# G Ab A Bb B".split()
MAJ, MIN = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]), np.array([6.33, 2.68, 3.52, 5.38, 2.6, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
def load(p): r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; return np.frombuffer(r, "<f4").reshape(-1, 2).T.astype(float)
def card(x):
    m = x.mean(0); k = 1 + (len(m) - N) // H; S = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m, N)[::H] * np.hanning(N), axis=1)) + 1e-9; f = np.fft.rfftfreq(N, 1 / SR); P = S ** 2; fps = SR / H
    flux = np.maximum(0, np.diff(np.log1p(S * 20), axis=0)); bands = [flux[:, (f >= a) & (f < b)].mean(1) for a, b in ((30, 160), (160, 1200), (1200, 9000))]; on = sum(b / (b.std() + 1e-9) for b in bands); on = np.maximum(0, on - np.convolve(on, np.ones(17) / 17, "same"))
    F = np.fft.rfft(on, 2 * len(on)); ac = np.fft.irfft(np.abs(F) ** 2)[:len(on)]; ac /= ac[0] + 1e-9; best = []
    for bpm in np.arange(45, 210, .25):
        L = 60 / bpm * fps; g = lambda q: np.interp(q, np.arange(len(ac)), ac); best.append((sum(g(L * j) * w for j, w in ((1, 1), (2, .8), (4, .7), (.5, .35))) * np.exp(-.5 * (np.log2(bpm / 115) / .9) ** 2), bpm, g(L)))
    s, bpm, firm = max(best); loud = 20 * np.log10(np.sqrt(np.convolve((m ** 2), np.ones(SR) / SR, "same")[::SR // 2]) + 1e-6)
    M = 8192; S2 = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(np.pad(m, (0, max(0, M - len(m)))), M)[::M // 2] * np.hanning(M), axis=1)); f2 = np.fft.rfftfreq(M, 1 / SR); C = np.zeros(12)          # a longer look for the notes: low ones stand too close together in a short one
    for n in range(36, 92):
        q = 440 * 2 ** ((n - 69) / 12); b = (f2 > q * 2 ** (-.4 / 12) - 1.4) & (f2 < q * 2 ** (.4 / 12) + 1.4); C[n % 12] += (S2[:, b].max(1) / (S2.sum(1) + 1e-9)).mean()
    r = [(np.corrcoef(np.roll(q, i), C)[0, 1], NAMES[i], n) for i in range(12) for q, n in ((MAJ, "major"), (MIN, "minor"))]; r.sort(reverse=True)
    low = f[(f > 28) & (f < 130)][np.argmax(np.median(P[:, (f > 28) & (f < 130)], 0))]; e = P.sum(1); T = P.sum(); cen = np.median((P ** .5 * f).sum(1) / (P ** .5).sum(1)); thr = on.mean() + on.std(); hits = ((on[1:-1] > thr) & (on[1:-1] >= on[:-2]) & (on[1:-1] > on[2:])).sum() / (len(m) / SR)
    q = np.array_split(loud, 12); L = np.array([10 * np.log10((10 ** (v / 10)).mean()) for v in q]); quiet = float((loud < loud.max() - 14).mean()); step = float(np.max(np.diff(loud[::4]))) if len(loud) > 8 else 0
    side = float(np.sqrt(((x[0] - x[1]) ** 2).mean()) / (np.sqrt(((x[0] + x[1]) ** 2).mean()) + 1e-9)); crest = float(20 * np.log10(np.abs(m).max() / np.sqrt((m ** 2).mean())))
    return {"seconds": round(len(m) / SR), "bpm": round(float(bpm), 1), "beat_firm": round(float(firm), 2), "key": f"{r[0][1]} {r[0][2]}", "key_sure": round(float(r[0][0] - r[1][0]), 3), "lowest_hz": round(float(low)), "hits_per_second": round(float(hits), 1), "bright_hz": round(float(cen)), "low_share": round(float(P[:, f < 150].sum() / T), 2), "range_db": round(float(np.percentile(loud, 95) - np.percentile(loud, 10)), 1), "quiet_share": round(quiet, 2), "biggest_leap_db": round(step, 1), "wide": round(side, 2), "punch_db": round(crest, 1), "arc_db": [round(float(v - L.max()), 1) for v in L]}
def words(c):
    w = ["crawling" if c["bpm"] < 75 else "walking" if c["bpm"] < 105 else "marching" if c["bpm"] < 140 else "running", "locked to the beat" if c["beat_firm"] > .35 else "loose, hardly a beat", "dark" if c["bright_hz"] < 1500 else "harsh" if c["bright_hz"] > 3000 else "in the middle", "breathes, quiet parts" if c["range_db"] > 12 else "a wall, never quiet" if c["range_db"] < 5 else "some air"]; return ", ".join(w)
def truth():
    sys.path.insert(0, str(HERE.parent / "dance")); import beats; from scipy.signal import resample_poly; bad = 0
    for n, bpm in (("party", 132), ("yoinky", 132), ("skinned", 165), ("hoedown", 99)):
        c = card(resample_poly(beats.BEATS[n](), 1, 2, axis=1)); r = c["bpm"] / bpm; good = min(abs(r / k - 1) for k in (1, .5, 2)) < .02; bad += not good; print("ok  " if good else "FAIL", n, "is", bpm, "heard", c["bpm"], "| key", c["key"], "|", words(c))
    sys.path.insert(0, str(HERE)); import kit; rel = lambda i, k: NAMES[(i + 3) % 12] + " major" if k == "minor" else NAMES[(i + 9) % 12] + " minor"
    for i in (2, 4, 6, 9, 11):                                                      # five filthy guitars in minor: the key or its major twin counts
        b = kit.Bus(8 * 24); [b.put(kit.chord(38 + (i - 2) % 12 + d, 1.2, notes=(0, 7, 12, 15 if d in (0, 5) else 16)), j * 24) for j, d in enumerate((0, 8, 3, 10, 0, 5, 7, 0))]; b.put(kit.bowed(50 + (i - 2) % 12, 9), 0, .5); c = card(resample_poly(b.out(1), 1, 2, axis=1)); good = c["key"] in (NAMES[i] + " minor", rel(i, "minor")); bad += not good; print("ok  " if good else "FAIL", "guitars in", NAMES[i], "minor, heard", c["key"], "|", words(c))
    sys.exit(bad > 0)
if __name__ == "__main__":
    if sys.argv[1:] == ["--truth"]: truth()
    (HERE / "cards").mkdir(exist_ok=True)
    for p in map(Path, sys.argv[1:]):
        c = card(load(p)); c = {"name": p.stem, "words": words(c), **c}; (HERE / "cards" / (p.stem.lower().replace(" ", "_") + ".json")).write_text(json.dumps(c, indent=1) + "\n"); print(json.dumps(c))
