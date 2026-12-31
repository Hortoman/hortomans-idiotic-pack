"""Takes a song apart, section by section, and writes down how each part is MADE, never what it plays: no note order, no riff, no recording.
    python3 dissect.py SONG OUT.json [name]
For each section: speed, how loud against the loudest part, brightness, how much is guitar body / air, drum density (low hits, snare-like hits, cymbal), on which beat the weight falls, how long notes are held, how much time is spent on the lowest note, which distances from it are used most (as shares), how wide, how punchy."""
import json, sys; from pathlib import Path
import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d
from listen import load, SR, NAMES
N, H = 2048, 512; FPS = SR / H; COLOUR = [45 * 2 ** (i / 2) for i in range(16)]          # half octaves from 45 Hz to 8 kHz
def spec(m, n=N, h=H): k = 1 + (len(m) - n) // h; return np.stack([np.abs(np.fft.rfft(m[i * h:i * h + n] * np.hanning(n))) for i in range(k)])
def flux(S, f, a, b): q = np.log1p(30 * S[:, (f >= a) & (f < b)]); d = np.maximum(0, np.diff(q, axis=0, prepend=q[:1])).mean(1); return np.maximum(0, d - uniform_filter1d(d, 19))
def tempo(on, lo=50, hi=230):
    F = np.fft.rfft(on - on.mean(), 2 * len(on)); ac = np.fft.irfft(np.abs(F) ** 2)[:len(on)]; ac /= ac[0] + 1e-9; g = lambda L: np.interp(L, np.arange(len(ac)), ac); b = np.arange(lo, hi, .25); L = 60 / b * FPS
    s = (g(L) + .8 * g(2 * L) + .6 * g(4 * L) + .3 * g(L / 2)) * np.exp(-.5 * (np.log2(b / 125) / 1.) ** 2); i = int(np.argmax(s)); return float(b[i]), float(g(L[i]))
def parts(X, least=9.):
    """where the song turns into something else: a checkerboard over its likeness to itself"""
    q = X[:len(X) // 11 * 11].reshape(-1, 11, X.shape[1]).mean(1); q = (q - q.mean(0)) / (q.std(0) + 1e-6); q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-9; S = q @ q.T; w = 24; g = np.outer(*[np.sign(np.arange(-w, w) + .5) * np.exp(-(np.arange(-w, w) / 14.) ** 2)] * 2); n = np.array([(S[max(0, i - w):i + w, max(0, i - w):i + w] * g[:min(len(S), i + w) - max(0, i - w), :min(len(S), i + w) - max(0, i - w)]).sum() if w <= i < len(S) - w else 0 for i in range(len(S))]); fps = FPS / 11; cut = []; 
    for i in np.argsort(-n):
        if n[i] < n.max() * .16: break
        if all(abs(i - c) > least * fps for c in cut) and i > least * fps * .6 and len(S) - i > least * fps * .6: cut.append(i)
    return [0, *[int(c * 11) for c in sorted(cut)], len(X)]
def match(x, card, a, z, amount=.8, loop=False, most=11):
    """the desk: the colour and the width of the song laid over a mix of mine, as whoever masters a record does with a reference. Colour is 16 numbers for a minute of music: no note is in it"""
    from make import HERE; import kit as k; from scipy.signal import resample_poly
    C = [r for r in json.loads((HERE / "cards" / f"{card}.json").read_text())["sections"] if r["from"] >= a - 1 and r["to"] <= z + 1]; want = np.mean([r["colour"] for r in C], 0); width = np.mean([r["wide"] for r in C])
    for _ in range(2):
        m = resample_poly(x.mean(0), 1, 2); ep = (spec(m) ** 2).sum(0); f = np.fft.rfftfreq(N, 1 / SR); have = np.array([10 * np.log10(ep[(f >= q / 2 ** .25) & (f < q * 2 ** .25)].mean() / ep[(f > 60) & (f < 8000)].mean() + 1e-9) for q in COLOUR]); d = np.clip((want - have) * amount, -most, most); d -= d.mean()
        n = x.shape[1] if loop else 1 << int(np.ceil(np.log2(x.shape[1] + 8192))); X = np.fft.rfft(x, n); F = np.fft.rfftfreq(n, 1 / k.SR); X *= 10 ** (np.interp(np.log2(np.maximum(F, 1)), np.log2(COLOUR), np.convolve(np.pad(d, 1, "edge"), [.2, .6, .2], "valid")) / 20); x = np.fft.irfft(X, n)[:, :x.shape[1]]
    X = np.fft.rfft((x[0] - x[1]) / 2, x.shape[1] if loop else n); F = np.fft.rfftfreq(x.shape[1] if loop else n, 1 / k.SR); X *= np.clip((F - 90) / 160, 0, 1); side = np.fft.irfft(X, x.shape[1] if loop else n)[:x.shape[1]]; mid = x.mean(0); now = np.sqrt((side ** 2).mean() / (mid ** 2).mean()); side *= np.clip(1 + (width / max(now, 1e-3) - 1) * amount, .3, 3.2); x = np.stack([mid + side, mid - side])
    r = np.sqrt((x ** 2).mean()); return np.tanh(x / r * .135) * .93
def main(path, out, name=None):
    x = load(path); m = x.mean(0); m = m / np.abs(m).max(); S = spec(m); f = np.fft.rfftfreq(N, 1 / SR); P = S ** 2; low, sn, cy = flux(S, f, 35, 130), flux(S, f, 180, 900) * .5 + flux(S, f, 1500, 5000), flux(S, f, 6000, 10500); on = low / low.std() + sn / sn.std() + .5 * cy / cy.std()
    M = 8192; Z = spec(np.pad(m, M // 2), M, H)[:len(S)]; f2 = np.fft.rfftfreq(M, 1 / SR); notes = np.arange(24, 76); C = np.stack([Z[:, (f2 > 440 * 2 ** ((n - 69.45) / 12) - 1.4) & (f2 < 440 * 2 ** ((n - 68.55) / 12) + 1.4)].max(1) for n in notes], 1)
    e = 10 * np.log10(uniform_filter1d((P.sum(1)), 21) + 1e-6); bandE = np.log(np.stack([P[:, (f >= a) & (f < b)].sum(1) for a, b in ((30, 80), (80, 160), (160, 320), (320, 640), (640, 1250), (1250, 2500), (2500, 5000), (5000, 10500))], 1) + 1e-6); X = np.concatenate([bandE, C / (C.sum(1, keepdims=True) + 1e-9) * 8, np.stack([uniform_filter1d(q, 43) / q.std() for q in (low, sn, cy)], 1)], 1); cut = parts(X); top = np.percentile(e, 98); R = []
    # what the bottom string is tuned to: the lowest note that is really held somewhere
    bass = median_filter(np.argmax(C[:, :22] * np.linspace(1.15, .9, 22), 1), 9) + 24; loudish = e > top - 14; h = np.bincount(bass[loudish], minlength=60) / max(1, loudish.sum()); root = int(np.argmax(h > .03)) if (h > .03).any() else int(np.argmax(h))
    for a, b in zip(cut, cut[1:]):
        s = slice(a, b); T, firm = tempo(on[s]); beat = 60 / T * FPS; sec = (b - a) / FPS; hits = lambda q: float(((q[s][1:-1] > q.mean() + .9 * q.std()) & (q[s][1:-1] >= q[s][:-2]) & (q[s][1:-1] > q[s][2:])).sum() / sec)
        t = np.arange(b - a); best = max(range(int(beat)), key=lambda o: np.interp(np.arange(o, b - a - 1, beat), t, on[s]).sum()); G = lambda q: np.array([np.interp(np.arange(best + k * beat / 4, b - a - 1, beat), t, q[s]).mean() for k in range(4)])
        bb = bass[s]; run = np.diff(np.flatnonzero(np.diff(bb, prepend=-1, append=-1))) / FPS; d = (bb - root) % 12; w = np.bincount(d, minlength=12) / len(d); ep = P[s].sum(0); seg = m[a * H:b * H]; side = x[0, a * H:b * H] - x[1, a * H:b * H]; mid = x[0, a * H:b * H] + x[1, a * H:b * H]
        R.append({"from": round(a / FPS, 1), "to": round(b / FPS, 1), "bpm": round(T, 1), "firm": round(firm, 2), "loud": round(float(np.median(e[s]) - top), 1), "swing_db": round(float(np.percentile(e[s], 90) - np.percentile(e[s], 10)), 1), "bright": round(float((ep ** .5 * f).sum() / (ep ** .5).sum())), "low_150": round(float(ep[f < 150].sum() / ep.sum()), 2), "mid_1k_5k": round(float(ep[(f > 1000) & (f < 5000)].sum() / ep.sum()), 3), "low_hits": round(hits(low), 1), "snare_hits": round(hits(sn), 1), "cymbal_hits": round(hits(cy), 1), "quarters_low": [round(float(q), 2) for q in G(low) / (G(low).sum() + 1e-9)], "quarters_sn": [round(float(q), 2) for q in G(sn) / (G(sn).sum() + 1e-9)], "held_s": round(float(np.average(run, weights=run)), 2), "on_root": round(float(w[0]), 2), "steps": {str(i): round(float(v), 2) for i, v in sorted(enumerate(w), key=lambda q: -q[1])[:5] if v > .05}, "wide": round(float(np.sqrt((side ** 2).mean() / ((mid ** 2).mean() + 1e-9))), 2), "colour": [round(float(10 * np.log10(ep[(f >= q / 2 ** .25) & (f < q * 2 ** .25)].mean() / ep[(f > 60) & (f < 8000)].mean() + 1e-9)), 1) for q in COLOUR], "punch": round(float(20 * np.log10(np.abs(seg).max() / (np.sqrt((seg ** 2).mean()) + 1e-9))), 1)})
    J = {"name": name or Path(path).stem, "seconds": round(len(m) / SR), "lowest": f"{NAMES[root % 12]}{root // 12 - 1}", "root_midi": root, "sections": R}; Path(out).write_text(json.dumps(J, indent=1) + "\n"); return J
if __name__ == "__main__":
    J = main(*sys.argv[1:]); print(f"== {J['name']}, {J['seconds']} s, lowest {J['lowest']}")
    for r in J["sections"]: print(f"{r['from']:6}-{r['to']:<6} {r['bpm']:6} f{r['firm']:<5} loud {r['loud']:<6} sw {r['swing_db']:<5} bri {r['bright']:<5} low {r['low_150']:<5} mid {r['mid_1k_5k']:<6} hits L{r['low_hits']} S{r['snare_hits']} C{r['cymbal_hits']} qL{r['quarters_low']} qS{r['quarters_sn']} held {r['held_s']} root {r['on_root']} {r['steps']} w{r['wide']} p{r['punch']}")
