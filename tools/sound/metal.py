"""A band: two guitars, a bass, a drummer. What makes it sound like one and not like a toy: a guitar part is played dry from end to end, each note choking the one before, and only then goes through ONE amplifier, so notes tread on each other in the distortion as they do in a real one; and it is played twice, a little differently, left and right.
A riff is written one word for each sixteenth:   "0m 0m 3o - 2o - _ x"
  number: half tones above the root   m muted with the palm   o open power chord   s single string   d two strings a half tone apart (ugly)   t tritone chord   q octave higher single   -  goes on   _  silence   x  scratch"""
import numpy as np
from scipy.signal import resample_poly
import kit as k
from kit import SR, TICK, hz, lp, hp, bp, peak, norm, noise, T
SHAPE = {"m": (0, 7), "o": (0, 7, 12), "s": (0,), "d": (0, 1), "t": (0, 6, 12), "q": (12,), "w": (0, 7, 12, 19)}
def read(riff, step, root):
    """-> [(tick, length in ticks, midi, kind)]"""
    W = riff.replace("|", " ").split(); out = []
    for i, w in enumerate(W):
        if w == "-" and out: out[-1][1] += step; continue
        if w in "_-": continue
        if w == "x": out.append([i * step, step, root, "x"]); continue
        out.append([i * step, step, root + int(w[:-1]), w[-1]])
    return out, len(W) * step
AMP = {  # tight and bright (thrash), thick (sludge that runs), huge and dark (sludge that stands), fuzz that falls apart
    "razor": dict(tight=130, push=900, gain=26, scoop=-6, bite=(2900, 5), top=6200, body=2), "beast": dict(tight=85, push=650, gain=22, scoop=-1, bite=(2100, 5), top=5200, body=4),
    "tomb": dict(tight=60, push=480, gain=18, scoop=1, bite=(1700, 3), top=4300, body=5), "fuzz": dict(tight=50, push=900, gain=60, scoop=3, bite=(1500, 4), top=3700, body=4)}
def amp(x, tight, push, gain, scoop, bite, top, body):
    y = resample_poly(hp(x, tight), 4, 1); f = lambda y, fn, *a: fn(y, *a); import scipy.signal as s; up = 4 * SR; pk = lambda y, c, q, d: _peak4(y, c, q, d)
    y = y / (np.percentile(np.abs(y), 99.5) + 1e-9); y = np.tanh(gain * pk(y, push, .8, 6) + .25) - np.tanh(.25); y = s.sosfilt(s.butter(1, 7000, fs=up, output="sos"), y); y = np.tanh(2.2 * y)
    y = resample_poly(y, 1, 4)[:len(x)]; y = peak(peak(peak(hp(y, 72), 115, .9, body), 420, .8, scoop), bite[0], 1.1, bite[1]); return norm(lp(y, top, 4))
def _peak4(x, f, q, db):
    from scipy.signal import lfilter; A = 10 ** (db / 40); w = 2 * np.pi * f / (4 * SR); a = np.sin(w) / (2 * q); c = np.cos(w); return lfilter([(1 + a * A) / (1 + a / A), -2 * c / (1 + a / A), (1 - a * A) / (1 + a / A)], [1, -2 * c / (1 + a / A), (1 - a / A) / (1 + a / A)], x)
def strings(N, n, loose=.012, sag=None, late=0., damp=.28):
    """the dry strings. N: notes, n: samples. sag: function tick -> half tones the whole guitar is out of tune by"""
    x = np.zeros(n + 2 * SR); N = sorted(N, key=lambda q: q[0])
    for i, (t, L, m, kd) in enumerate(N):
        a = int((t + late + abs(k.rng.normal(0, loose)) * 8) * TICK); z = int((t + L + late) * TICK)
        if i + 1 < len(N): z = min(z, int((N[i + 1][0] + late) * TICK) + 90)
        d = max(400, z - a); s = d / SR
        if kd == "x": y = bp(noise(d), 300, 2500) * np.exp(-np.arange(d) / SR * 60) * .8
        else:
            m2 = m + (sag(t) if sag else 0); mu = kd == "m"; y = sum(k.pluck(hz(m2 + c + k.rng.normal(0, .035)), s + .01, .55 if mu else damp, .28 if mu else 6., .75 if mu else .9)[:d] * g for c, g in zip(SHAPE[kd], (1, .85, .6, .4))); y = np.pad(y, (0, max(0, d - len(y)))); y = y * (1.5 if mu else 1.) * k.rng.uniform(.9, 1.05); q = min(d, int(.004 * SR)); y[:q] += hp(noise(q), 1800) * np.linspace(.5, 0, q)
            if sag: pass
        f = min(d // 3, 160); y[-f:] *= np.linspace(1, 0, f)
        if a < 0: y = y[-a:]; a = 0
        e = min(len(x), a + len(y)); x[a:e] += y[:e - a]
    return x[:n]
def guitars(b, N, gain=.4, kind="beast", wide=.85, late=.0, sag=None, wet=.08, sides=(-1, 1), hold=None, lag=0.):
    """both hands, or one side only. In a loop the part is played twice round and the second round is kept, so it is already ringing when it begins"""
    n = b.n; R = 2 if b.loop else 1; tail = 0 if b.loop else b.len - b.n
    for s in sides:
        M = [[t + r * n / TICK, *q] for r in range(R) for t, *q in N]; x = amp(strings(M, R * n + tail, sag=(lambda t: sag(t % (n / TICK))) if sag else None, late=late + (lag if s > 0 else 0)), **AMP[kind]); b.put(x[(R - 1) * n:][: b.len], 0, gain, s * wide, wet)
    return b
def bass(b, N, gain=.5, grit=2.5, sag=None):
    n = b.n; R = 2 if b.loop else 1; tail = 0 if b.loop else b.len - b.n; M = [[t + r * n / TICK, L, m, "x" if kd == "x" else "s"] for r in range(R) for t, L, m, kd in N]; x = strings(M, R * n + tail, damp=.5, sag=(lambda t: sag(t % (n / TICK))) if sag else None); x = norm(x); y = lp(x, 260) * 1.3 + .5 * lp(hp(np.tanh(grit * 4 * x), 300), 2200); return b.put(norm(np.tanh(1.6 * norm(y)))[(R - 1) * n:][: b.len], 0, gain, 0, .03)
def down(N, by=12): return [[t, L, m - by, kd] for t, L, m, kd in N]
def bars(*R):
    """riffs one after the other"""
    out, t = [], 0
    for N, L in R: out += [[q[0] + t, *q[1:]] for q in N]; t += L
    return out
# ---- the drummer
def kick(v=1.): t = T(.32); return (np.tanh(3.2 * np.sin(2 * np.pi * (52 * t + 4.2 * (1 - np.exp(-t * 45)))) * np.exp(-t * 13)) + .55 * bp(noise(len(t)), 2200, 6500) * np.exp(-t * 260) + .25 * np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 300)) * k.ad(len(t), .0004, .06) * v
def snare(v=1., f=192): t = T(.38); return norm(.9 * np.sin(2 * np.pi * (f * t + 1.1 * (1 - np.exp(-t * 60)))) * np.exp(-t * 19) + .45 * np.sin(2 * np.pi * f * 1.78 * t) * np.exp(-t * 26) + .8 * bp(noise(len(t)), 1200, 9000) * np.exp(-t * 17) + .8 * bp(noise(len(t)), 300, 1500) * np.exp(-t * 34)) * k.ad(len(t), .0004, .06) * v
def _plate(sec, lo, hi, n, dec): t = T(sec); f = k.rng.uniform(lo, hi, n); return sum(np.sin(2 * np.pi * q * t + 6 * k.rng.uniform()) * np.exp(-t * dec * (.6 + q / hi)) for q in f) / np.sqrt(n)
def crash(sec=2.2): t = T(sec); return norm(.55 * norm(_plate(sec, 380, 7500, 46, 1.9)) + hp(noise(len(t)), 3800) * np.exp(-t * 2.6) * .28 + hp(noise(len(t)), 1500) * np.exp(-t * 28) * .5) * k.ad(len(t), .001, .5)
def china(sec=1.3): t = T(sec); return norm(np.tanh(2 * norm(_plate(sec, 300, 5200, 40, 4.))) + bp(noise(len(t)), 1500, 8000) * np.exp(-t * 6) * .6) * k.ad(len(t), .001, .3)
def hat(o=0): t = T(.3 if o else .06); return norm(hp(noise(len(t)), 6800) + .5 * _plate(len(t) / SR, 5200, 9800, 14, 2)) * np.exp(-t * (11 if o else 75))
def ride(): t = T(.7); return norm(_plate(.7, 2300, 9000, 16, 5) + np.sin(2 * np.pi * 3400 * t) * np.exp(-t * 14) + .25 * hp(noise(len(t)), 6000) * np.exp(-t * 60)) * k.ad(len(t), .0006, .2)
HIT = {"k": (kick, .8, 0, .04), "K": (kick, 1., 0, .06), "s": (snare, .78, .05, .16), "S": (snare, .95, .05, .24), "g": (lambda: snare(.35), .5, .05, .12), "h": (hat, .2, .45, .05), "H": (lambda: hat(1), .26, .45, .08), "r": (ride, .26, -.45, .1), "c": (crash, .42, -.55, .2), "C": (crash, .5, .55, .25), "n": (china, .4, .7, .18),
       "1": (lambda: k.tom(142, .5), .7, -.45, .22), "2": (lambda: k.tom(108, .6), .75, 0, .22), "3": (lambda: k.tom(82, .8), .85, .4, .25), "4": (lambda: k.tom(60, 1.1), .95, .15, .3)}
_kit = {}
def drum(b, at, h, v=1., wet=None):
    f, g, p, w = HIT[h]; L = _kit.setdefault(h, []); 
    if len(L) < 5: L.append(f())
    b.put(L[k.rng.integers(len(L))], at + k.rng.normal(0, .035), g * v * k.rng.uniform(.88, 1.04), p, w if wet is None else wet)
def beat(b, lines, step, at=0., v=1., wet=None, times=1):
    """lines: {"k": "x...x...", ...}, one letter for each sixteenth; X is louder, o quiet. A line may be shorter than the others: it goes round (two pulses against each other)"""
    n = max(len(q.replace(" ", "").replace("|", "")) for q in lines.values()) * times
    for h, q in lines.items():
        q = q.replace(" ", "").replace("|", "")
        for i in range(n):
            c = q[i % len(q)]
            if c != ".": drum(b, at + i * step, h, v * {"x": 1., "X": 1.25, "o": .5}[c], wet)
# ---- what a guitar does when nobody plays notes on it
def squeal(sec=1.2, m=86, fall=-14, shake=9., kind="razor"): n = int(sec * SR); u = np.linspace(0, 1, n); f = hz(m + fall * u ** 2.2 + 1.3 * np.sin(2 * np.pi * shake * T(sec)[:n]) * u ** .5); ph = 2 * np.pi * np.cumsum(f) / SR; return amp((np.sin(ph) + .5 * np.sin(2 * ph) + .02 * noise(n)) * k.ad(n, .01, .1), **{**AMP[kind], "gain": 7}) * k.ad(n, .008, .15)
def dive(sec=1.6, m=52, fall=-26): n = int(sec * SR); u = np.linspace(0, 1, n); ph = 2 * np.pi * np.cumsum(hz(m + fall * u ** .8)) / SR; return amp(np.sin(ph) + .6 * np.sin(2 * ph) + .3 * np.sin(3.01 * ph), **AMP["razor"]) * k.ad(n, .004, .3)
def feedback(sec, m=74, wob=.25): n = int(sec * SR); f = hz(m + wob * k.wander(n, .7, -1, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; w = k.wander(n, .5); return norm(np.tanh(3 * (np.sin(ph) * w + np.sin(2 * ph) * (1 - w) * .7 + .05 * noise(n)))) * k.ad(n, min(1.2, sec / 3), min(1., sec / 3))
def thunder(sec=5., near=1.): n = int(sec * SR); t = T(sec)[:n]; c = hp(noise(n), 1200) * np.exp(-t * 16) * near + bp(noise(n), 200, 2500) * np.exp(-t * 7) * near; r = lp(noise(n), 160) * 6 * np.exp(-t * .8) * k.wander(n, 5, .2, 1) + lp(noise(n), 480) * 1.5 * np.exp(-t * 1.6) * k.wander(n, 8, 0, 1); return norm(np.tanh(1.5 * (norm(c) * near + norm(r) * .9))) * k.ad(n, .0006 if near > .5 else .3, sec / 3)
def rain(n): x = hp(noise(n), 900) * .5 + bp(noise(n), 400, 1600) * .3; d = np.zeros(n); i = k.rng.integers(0, n, n // 700); d[i] = k.rng.uniform(.3, 1, len(i)); return norm(norm(x) * .5 + norm(bp(d, 1500, 7000)) * .6)
