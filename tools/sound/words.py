"""Humbaba's few words. A speaking model only lends the MOUTH (when which hollow opens, and the consonants); what sounds is a real person's scream, one new performance for each syllable, so that every syllable has its own attack, tear and fall.
    python3 words.py find       tries many mouths and screams, keeps what a speech recogniser still understands and what is torn enough -> cards/words.json
    python3 words.py            makes them into out/words
Mouth: Piper, voice LibriTTS high (CC BY 4.0). Ear: Whisper base.en. Both in ~/lab/tts (fetch.sh), neither ships."""
import json, sys, re, functools; from pathlib import Path
import numpy as np, scipy.io.wavfile as wav
from scipy.ndimage import uniform_filter1d
from beast import *
from throat import pitch
TTS = Path.home() / "lab/tts/x"; H = 256; N = 1024
LINES = {  # name: (phonemes, what the ear has to understand, laugh after it)
    "fuck": ("fˈʌːk jˈuːː!", "fuck you", 0), "guts": ("aɪl ˈiːːt jʊɹ ɡˈʌːts!", "i'll eat your guts", 1), "worm": ("wˈɜːːɹm!", "worm", 0), "look": ("lˈʊːk æt mˈiːː!", "look at me", 0), "back": ("kˈʌm bˈæːk hˈɪːːɹ!", "come back here", 0)}
@functools.lru_cache(None)
def _tts():
    import onnxruntime as o; o.set_default_logger_severity(3); d = TTS / "libritts"; return o.InferenceSession(str(d / "en-us-libritts-high.onnx")), json.loads((d / "en-us-libritts-high.onnx.json").read_text())["phoneme_id_map"]
@functools.lru_cache(256)
def mouth(ph, who, slow=1.35, wild=.8):
    s, M = _tts(); ids = [M["^"][0], M["_"][0]]
    for c in ph: ids += [M[c][0], M["_"][0]]
    ids.append(M["$"][0]); y = s.run(None, dict(input=np.array([ids], np.int64), input_lengths=np.array([len(ids)], np.int64), scales=np.array([wild, slow, .7], np.float32), sid=np.array([who], np.int64)))[0].ravel().astype(float); y = resample_poly(y / (np.abs(y).max() + 1e-9), 2, 1); e = uniform_filter1d(np.abs(y), 900); on = np.flatnonzero(e > .02); return y[max(0, on[0] - 800):on[-1] + 1500]
def frames(x): k = max(1, (len(x) - N) // H + 1); return np.fft.rfft(np.lib.stride_tricks.sliding_window_view(np.pad(x, (0, max(0, N - len(x)))), N)[::H][:k] * np.hanning(N), axis=1)
def hollow(S, q=46):
    """the shape of the mouth without the voice in it: the slow part of the spectrum"""
    c = np.fft.irfft(np.log(np.abs(S) + 1e-4), axis=1); w = np.zeros(c.shape[1]); w[:q] = 1; w[-q + 1:] = 1; w[q - 12:q] = np.linspace(1, 0, 12); w[-q + 1:-q + 13] = np.linspace(0, 1, 12); return np.exp(np.fft.rfft(c * w, axis=1).real)
def scream_words(y, screams, r=1., skull=.88, keep=.25, bite=.5, soft=.45, own=0.):
    """y: the mouth; screams: performances, one for each syllable"""
    S = frames(y); T = len(S); P = np.abs(S) ** 2; f = np.fft.rfftfreq(N, 1 / SR); low = P[:, (f > 100) & (f < 1500)].sum(1); high = P[:, f > 3500].sum(1); L = np.sqrt(P.sum(1)); L /= L.max(); voiced = uniform_filter1d(((low > high * 1.2) & (L > .07)).astype(float), 5) > .5; e = np.diff(np.concatenate([[0], voiced.astype(int), [0]])); runs = [(a, b) for a, b in zip(np.flatnonzero(e == 1), np.flatnonzero(e == -1)) if b - a > 6]
    X = np.zeros(len(y) + SR); g = np.zeros(T + 4)
    for j, (a, b) in enumerate(runs):
        m = actor(*screams[j % len(screams)][:3]); need = (b - a) * H + 1400; q = screams[j % len(screams)][3] * r; w = tape(m, q)
        if len(w) < need: w = tape(m, max(.36, q * len(w) / need))
        w = w[:need]; w = w if len(w) >= need else np.pad(w, (0, need - len(w))); w = fades(tame(w, .5), .006, .05); X[a * H:a * H + need] += w / (np.sqrt((w ** 2).mean()) + 1e-9); g[a:b] = 1
    X = X[:len(y)]; Q = frames(X)[:T]; A = hollow(S); fr = np.arange(A.shape[1]); A = np.stack([np.interp(fr / skull, fr, a) for a in A]); B = hollow(Q); tilt = (1 + f / 900) ** .55; body = Q / (B + B.max(1, keepdims=True) * .02) ** (1 - keep) * A ** (1 - keep) * tilt
    lv = np.sqrt((np.abs(body) ** 2).sum(1)); want = uniform_filter1d(np.maximum(L, .0) ** soft, 5) * uniform_filter1d(g[:T], 3); body *= (want / (lv + 1e-6))[:, None]; hiss = S * (f > 1500); hv = np.sqrt((np.abs(hiss) ** 2).sum(1)); teeth = hiss / (hv.max() + 1e-9) * (.25 + .75 * (1 - g[:T]))[:, None] * bite          # the consonants stay the mouth's own
    Z = body + teeth * 1.; w = np.hanning(N); out = np.zeros(T * H + N)
    for i, z in enumerate(Z): out[i * H:i * H + N] += np.fft.irfft(z, N) * w
    if own: d = drive(y, 5.); d = d[:len(out)] if len(d) > len(out) else np.pad(d, (0, len(out) - len(d))); out = out / (np.sqrt((out ** 2).mean()) + 1e-9) + own * d / (np.sqrt((d ** 2).mean()) + 1e-9)          # the mouth's own voice, overdriven: for soft words that drown (w, m)
    return out
# ---- the ear
@functools.lru_cache(None)
def _ear():
    import onnxruntime as o; d = next(TTS.glob("sherpa*")); T = [None] * 60000
    import base64
    for l in open(next(d.glob("*tokens.txt"))): a, b = l.split(); T[int(b)] = base64.b64decode(a)
    f = np.linspace(0, 8000, 201); hz = lambda m: np.where(m < 15, m * 200 / 3, 1000 * np.exp((m - 15) * np.log(6.4) / 27)); ml = lambda q: np.where(q < 1000, q * 3 / 200, 15 + np.log(np.maximum(q, 1) / 1000) * 27 / np.log(6.4)); e = hz(np.linspace(0, ml(np.array(8000.)), 82)); W = np.stack([np.maximum(0, np.minimum((f - a) / (b - a), (c - f) / (c - b))) * 2 / (c - a) for a, b, c in zip(e, e[1:], e[2:])]); return o.InferenceSession(str(next(d.glob("*encoder.int8*")))), o.InferenceSession(str(next(d.glob("*decoder.int8*")))), T, W
def hear(x, sr=SR):
    E, D, T, W = _ear(); x = resample_poly(x, 160, sr // 100); x = x / (np.abs(x).max() + 1e-9) * .7; x = np.pad(x, (4000, max(0, 480000 - len(x) - 4000)))[:480000]; p = np.pad(x, 200, mode="reflect"); S = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(p, 400)[::160][:3000] * np.hanning(401)[:-1], axis=1)) ** 2; m = np.log10(np.maximum(S @ W.T, 1e-10)).T; m = (np.maximum(m, m.max() - 8) + 4) / 4; k, v = E.run(None, {"mel": m[None].astype(np.float32)})
    a = b = np.zeros((6, 1, 448, 512), np.float32); tok = [50257, 50362]; out, off, lp = [], 0, 0.
    for _ in range(24):
        l, a, b = D.run(None, dict(tokens=np.array([tok], np.int64), in_n_layer_self_k_cache=a, in_n_layer_self_v_cache=b, n_layer_cross_k=k, n_layer_cross_v=v, offset=np.array([off], np.int64))); q = l[0, -1]; q[50257:] = -99; off += len(tok); n = int(q.argmax()); lp += float(q[n] - np.log(np.exp(q - q.max()).sum()) - q.max())
        if n == 50256: break
        out.append(n); tok = [n]
    return b"".join(T[i] or b"" for i in out).decode(errors="ignore").strip()
plain = lambda s: re.sub(r"[^a-z' ]", "", s.lower().replace("*", "")).strip()
def close(a, b):
    """how much of it was understood, 0 to 1"""
    a, b = plain(a).replace("i will", "i'll").replace(" ", ""), plain(b).replace(" ", ""); D = np.arange(len(b) + 1)
    for i, c in enumerate(a): p = D.copy(); D[0] = i + 1; [D.__setitem__(j + 1, min(p[j] + (c != d), p[j + 1] + 1, D[j] + 1)) for j, d in enumerate(b)]
    return max(0., 1 - D[-1] / max(1, len(b)))
CAST = json.loads((HERE / "cards/cast.json").read_text()); LOW = [q for r in ("h1.low", "h4.under", "h1.blow", "h1.heavy", "h2.heavy", "h2.blow", "h3.blow", "h4.blow") for q in CAST[r]]; HIGH = [q for r in ("h4.roar", "h4.heavy", "h4.hurt", "h1.roar", "h3.roar", "h4.blow", "h1.hurt") for q in CAST[r]]
def line(who, name, c):
    """one line, finished. who: h3 (dry, strangers, low) or h4 (screamed, other heads behind it)"""
    from cries import throat_, plays, CREAK, fit
    ph, text, laugh = LINES[name]; ph = c.get("ph", ph); y = mouth(ph, c["mouth"], c["slow"]); pool = HIGH if who == "h4" else LOW; z = scream_words(y, [pool[i % len(pool)] for i in c["screams"]], c["r"], c["skull"], c["keep"], c["bite"], c.get("soft", .45), c.get("own", 0.)); L = [(z, 1, 0)]
    if who == "h4": under = scream_words(y, [LOW[i % len(LOW)] for i in c["screams"]], .8, .8, c["keep"], .2); L.append((under, .38, .02))
    else: L.append((tape(wild(*CREAK[c["screams"][0] % 4]), .8)[:len(z)], .14, 0))
    if laugh: L.append((plays("h4.mutter", 1, 1.5, .7) if who == "h4" else plays("h3.laugh", c["screams"][0], 1.05, .6), .95, len(z) / SR + .02)); L.append((plays("h3.laugh", c["screams"][1], .8, .6), .5, len(z) / SR + .1))
    return throat_(who, mix(*L), -11.5 if who == "h4" else -12.5, .12 if who == "h4" else .05, .3)
def trial(q):
    who, name, seed = q; r = np.random.default_rng(seed); c = dict(mouth=int(r.choice([60, 333, 0, 200, 14, 87, 120, 250, 410, 500, 640, 777, 850])), slow=float(r.choice([1.5, 1.8, 2.1])), screams=[int(v) for v in r.integers(0, 60, 5)], r=float(r.choice([.7, .85, 1.])), skull=float(r.choice([.84, .9, .96])), keep=float(r.choice([.06, .12, .2, .3])), bite=float(r.choice([.5, .8, 1.1])))
    if name == "worm": c.update(soft=float(r.choice([.6, .9, 1.2])), own=float(r.choice([.35, .6, .9, 1.3])), slow=float(r.choice([1.6, 2., 2.5, 3.])))
    try:
        from life import life; x = line(who, name, c); n = int(len(x)); head = x if not LINES[name][2] else x[:len(mouth(LINES[name][0], c["mouth"], c["slow"])) + 2000]; h = hear(head); l = life(half(head)); return (close(h, LINES[name][1]), l[6], l[8], round(n / SR, 2), h, who, name, c)
    except Exception as e: return (0, 0, 0, 0, repr(e)[:80], who, name, c)
def find(n=70, only=None):
    from multiprocessing import Pool; Q = [(w, l, 1000 * i + 17 * j + (w == "h4")) for w in ("h3", "h4") for j, l in enumerate(LINES) if not only or l == only for i in range(n)]; best = {}
    with Pool(2) as p:
        for t in p.imap_unordered(trial, Q, 4): best.setdefault(f"{t[5]}.{t[6]}", []).append(t)
    out = {}
    for k, L in best.items():
        L.sort(key=lambda t: -(2.2 * min(t[0], .95) + .5 * min(t[1], 2.6) + 2 * min(t[2], .28))); ok = sum(t[0] > .8 for t in L); print(k, f"understood {ok} of {len(L)}", *[f"\n    {t[0]:.2f} ridge {t[1]:.2f} torn {t[2]:.2f} {t[3]} s | {t[4]}" for t in L[:4]], flush=True); out[k] = [t[7] for t in L[:2]]
    p = HERE / "cards/words.json"; p.write_text(json.dumps({**(json.loads(p.read_text()) if p.exists() else {}), **out})); return out
def made(who, name, i):
    """the finished line. The speaking model rolls dice each time, so it is made again until the ear understands it, and then kept: out/words"""
    p = HERE / f"out/words/{who}.{name}{i + 1}.wav"
    if not p.exists():
        c = json.loads((HERE / "cards/words.json").read_text())[f"{who}.{name}"][i]; p.parent.mkdir(parents=True, exist_ok=True); best = (-1,)
        for k in range(40):
            mouth.cache_clear(); x = line(who, name, c); h = hear(x); g = close(h[:len(LINES[name][1]) + 6] if LINES[name][2] else h, LINES[name][1])
            if name == "worm": g = float("worm" in plain(h))
            if LINES[name][2]: y = plain(h); g = max(g, float("eat your gut" in y))
            if g > best[0]: best = (g, x, h)
            if g > .95: break
        print(p.stem, f"{best[0]:.2f} after {k + 1}:", best[2], flush=True); wav.write(p, SR, (np.clip(best[1], -1, 1) * 32767).astype(np.int16))
    return wav.read(p)[1] / 32767.
if __name__ == "__main__":
    if sys.argv[1:2] == ["find"]: find(int(sys.argv[2]) if len(sys.argv) > 2 else 70, sys.argv[3] if len(sys.argv) > 3 else None)
    else: [made(*k.split("."), i) for k, L in json.loads((HERE / "cards/words.json").read_text()).items() for i in range(len(L))]
