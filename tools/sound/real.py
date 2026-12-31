"""The real things: a guitar, a bass and a drum kit somebody recorded and gave to everybody (CC0), and metal amplifiers and speakers somebody measured. `sh fetch.sh` brings them; they stay outside the repository.
Why: the guitar made of sums sounded like a piano or an arcade machine (his words, 2026-12-31). What a sum has not got: a pick that scrapes before the string speaks, partials that are a little too high and die each at its own speed, no two strokes alike, an amplifier whose answer depends on what it has just played, and a loudspeaker."""
import json, os, glob, re, subprocess
from functools import lru_cache
from pathlib import Path
import numpy as np
from numba import njit
from scipy.signal import resample_poly, fftconvolve, butter, sosfilt
LAB = Path(os.environ.get("LAB", Path.home() / "lab")); SR = 48000; OUT = 44100; NOTE = {n: i for i, n in enumerate("c db d eb e f gb g ab a bb b".split())}
def load(p, sr=SR, ch=1): r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(r, "<f4").astype(np.float32); return x if ch == 1 else x.reshape(-1, ch).T
def filt(x, f, kind, n=2): return sosfilt(butter(n, f, kind, fs=SR, output="sos"), x).astype(np.float32)
def pitch(x, near):
    """what it really is, in half tones: nobody tunes perfectly"""
    y = x[int(.25 * SR):int(1.6 * SR)]; X = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 19)); f = np.fft.rfftfreq(1 << 19, 1 / SR); best = max(np.arange(-1.2, 1.2, .02), key=lambda d: sum(X[np.searchsorted(f, 440 * 2 ** ((near + d - 69) / 12) * k)] ** .5 for k in range(1, 7))); return near + best
def start(x): a = np.abs(x); return max(0, int(np.argmax(a > a.max() * .06)) - 60)
@lru_cache
def neck(kind="guitar"):
    """{midi: [strokes]}, every stroke at twice the rate, so that a bend does not lisp"""
    out = {}
    if kind == "guitar": L = [(p, 12 * (int(m[2]) + 1) + NOTE[m[1]]) for p in glob.glob(str(LAB / "emily/notes/*.wav")) if (m := re.match(r"([a-g]b?)(\d)_(f|mf)_", Path(p).name))]
    else: L = [(p, 12 * int(m[2]) + NOTE[m[1]]) for p in glob.glob(str(LAB / "pastabass/samples/tagliatelle/*.wav") if kind == "muted" else str(LAB / "pastabass/samples/linguine/*.wav")) if (m := re.match(r"([a-g]b?)(\d)_vl([34])", Path(p).name)) and int(m[2]) < 4]
    for p, n in sorted(L): x = load(p); x = x[start(x):]; real = pitch(x, n); out.setdefault(n, []).append((resample_poly(x / (np.abs(x[:SR // 2]).max() + 1e-9), 2, 1).astype(np.float32), real))
    return out
@njit(cache=True)
def _read(x, rate, n):
    y = np.zeros(n, np.float32); p = 0.
    for i in range(n):
        j = int(p); 
        if j + 1 >= len(x): break
        y[i] = x[j] + (x[j + 1] - x[j]) * (p - j); p += rate[i]
    return y
_last = {}
def stroke(m, n, bend=None, kind="guitar", rng=np.random.default_rng(0)):
    """one string struck once, n samples of it. bend: half tones over the time. Never the same recording twice running"""
    N = neck(kind); near = sorted(N, key=lambda q: abs(q - m) + (.6 if q > m else 0)); k = near[0]; S = N[k]; i = rng.integers(len(S)); i = (i + 1) % len(S) if _last.get(kind) == (k, i) else i; _last[kind] = (k, i); x, real = S[i]
    r = 2 * 2 ** ((m - real + (0 if bend is None else bend)) / 12); return _read(x, np.broadcast_to(np.asarray(r, np.float32), (n,)), n)
def palm(x):
    """the heel of the hand on the strings at the bridge: the high partials die in a few hundredths, the lowest a little later"""
    t = np.arange(len(x)) / SR; a = filt(x, 210, "low"); c = filt(x, 1100, "high"); b = x - a - c; return (a * np.exp(-t / .15) * 1.25 + b * np.exp(-t / .055) + c * np.exp(-t / .022) * 1.1).astype(np.float32)
@lru_cache
def scrapes(): return [x / np.abs(x).max() for p in sorted(glob.glob(str(LAB / "emily/noises/muted*.wav"))) for x in [load(p)]]
# ---- the amplifiers: small neural nets, each has learnt one real one (format of Neural Amp Modeler: a WaveNet)
class Amp:
    def __init__(s, name):
        d = json.loads((LAB / "NAM_models" / f"{name}.nam").read_text()); W = np.array(d["weights"], np.float32); p = 0
        def take(*sh): nonlocal p; n = int(np.prod(sh)); q = W[p:p + n].reshape(sh); p += n; return q
        s.A = []
        for c in d["config"]["layers"]:
            ch, k = c["channels"], c["kernel_size"]; g = 2 if c["gated"] else 1; re = take(ch, c["input_size"]); L = [(take(ch * g, ch, k), take(ch * g), take(ch * g, c["condition_size"]), take(ch, ch), take(ch), dil) for dil in c["dilations"]]; s.A.append((re, L, take(c["head_size"], ch), take(c["head_size"]) if c["head_bias"] else 0, c["gated"]))
        s.scale = float(take(1)[0]); assert p == len(W), (name, p, len(W))
    def __call__(s, x, block=SR * 8):
        R = 4200; out = [s._run(np.concatenate([np.zeros(max(0, R - i), np.float32), x[max(0, i - R):i + block]]))[R:] for i in range(0, len(x), block)]; return np.concatenate(out)
    def _run(s, x):
        c = x[None].astype(np.float32); z = c; H = None
        for re, L, hw, hb, gated in s.A:
            z = re @ z; h = H if H is not None else 0
            for cw, cb, mix, w1, b1, dil in L:
                k = cw.shape[2]; y = mix @ c + cb[:, None]
                for i in range(k): lag = (k - 1 - i) * dil; y[:, lag:] += cw[:, :, i] @ (z[:, :z.shape[1] - lag] if lag else z)
                y = np.tanh(y) if not gated else np.tanh(y[:len(y) // 2]) / (1 + np.exp(-y[len(y) // 2:])); h = h + y; z = z + w1 @ y + b1[:, None]
            H = hw @ h + (hb[:, None] if not np.isscalar(hb) else 0)
        return s.scale * H[0]
@lru_cache
def net(name): return Amp(name)
@lru_cache
def box(path): x = load(LAB / "Speaker-Cabinets-IRs" / path); x = x[max(0, int(np.argmax(np.abs(x) > np.abs(x).max() * .02)) - 4):][:int(.17 * SR)]; x = x * np.concatenate([np.ones(len(x) * 2 // 3), np.linspace(1, 0, len(x) - len(x) * 2 // 3)]); return (x / np.sqrt((np.abs(np.fft.rfft(x, SR)[80:5000]) ** 2).mean())).astype(np.float32)
def gate(x, dry, floor=.012):
    e = np.sqrt(np.maximum(0, fftconvolve(dry ** 2, np.ones(480) / 480, "full")[:len(dry)])); g = np.clip(e / floor, 0, 1) ** 2; g = np.maximum.accumulate(g[::1].reshape(-1)[:len(g) // 240 * 240].reshape(-1, 240).max(1)[None])[0] * 0 + g[:len(g) // 240 * 240].reshape(-1, 240).max(1); g = np.interp(np.arange(len(x)), np.arange(len(g)) * 240 + 120, np.convolve(g, np.ones(5) / 5, "same")); return x * g
def through(dry, amp, cab, drive=1., tight=70, edge=5.):
    """guitar in, record out. tight: what is taken off the lows before the amp, as a pedal does; edge: the strings of this guitar are flat wound and dull, so the pick is given back what new strings have"""
    x = filt(dry, tight, "high", 1); x = x + (10 ** (edge / 20) - 1) * filt(x, 1500, "high", 1) * .6; x = np.clip(x * .32 * drive, -1, 1); y = net(amp)(x); y = gate(y, dry); w = fftconvolve(y, box(cab))[:len(y)]; return filt(w, 45, "high")
# ---- the drums
D = {"k": ("kick_24/kick", ("kick", "oh"), (1., .35), "hard"), "s": ("snare_14/rimshot", ("top", "btm", "oh"), (1., .5, .7), "hard"), "g": ("snare_14/center", ("top", "btm", "oh"), (.8, .4, .5), "soft"), "1": ("tom_14/center", ("cl", "oh"), (1., .6), "hard"), "2": ("tom_15/center", ("cl", "oh"), (1., .6), "hard"), "3": ("tom_18/center", ("cl", "oh"), (1., .6), "hard"), "4": ("tom_22/center", ("cl", "oh"), (1., .6), "hard"),
     "h": ("hihat_14/tc", ("cl", "oh"), (.7, .8), "hard"), "H": ("hihat_14/ho", ("cl", "oh"), (.7, .8), "hard"), "r": ("ride_22/bl", ("cl", "oh"), (.7, .8), "hard"), "c": ("crash_17/cr", ("cl", "oh"), (.5, 1.), "hard"), "n": ("china_18/cn", ("cl", "oh"), (.5, 1.), "hard")}
@lru_cache
def hits(h):
    """all the good strokes on one drum, close and overhead microphones mixed, stereo, 44100"""
    d, mics, g, how = D[h]; root = LAB / "big-rusty-drums/Samples" / d; F = sorted(os.listdir(root / mics[0]), key=lambda q: [int(v) for v in re.findall(r"\d+", q)][-2:]); F = F[-8:] if how == "hard" else F[:8]; out = []
    for q in F:
        X = [load(root / m / q, OUT, 2) * w for m, w in zip(mics, g) if (root / m / q).exists()]; n = min(min(x.shape[1] for x in X), int(5.5 * OUT)); x = sum(q2[:, :n] for q2 in X); a = np.abs(x).max(0); i = max(0, int(np.argmax(a > a.max() * .08)) - 40); x = x[:, i:]; f = min(x.shape[1] // 4, OUT); x = x.copy(); x[:, -f:] *= np.linspace(1, 0, f); out.append(x / np.abs(x).max())
    return out
