"""A band: two guitars, a bass, a drummer. What makes it sound like one and not like a toy: a guitar part is played dry from end to end, each note choking the one before, and only then goes through ONE amplifier, so notes tread on each other in the distortion as they do in a real one; and it is played twice, a little differently, left and right.
The strings, the drums and the bass are real ones, the amplifiers and speakers real ones that were measured (real.py).
A riff is written one word for each sixteenth:   "0m 0m 3o - 2o - _ x"
  number: half tones above the root   m muted with the palm   o open power chord   s single string   d two strings a half tone apart (ugly)   t tritone chord   q octave higher single   -  goes on   _  silence   x  scratch"""
import numpy as np
from scipy.signal import resample_poly
import kit as k, real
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
GEAR = {  # (amp, speaker) for the left and the right hand, drive, tight. Found by measuring ten amps through seventy speakers against the guitars of each song (tools/sound/README.md)
    "beast": (("Helga B III Red - 805 Boost", "Rectifier_Setup_da_impact/rectifier AT4033_impact.wav"), ("Helga B 6534+ OD808", "Orange_Custom_4x12/orange cust_sm57 1.wav"), 1., 75),
    "razor": (("Helga B 6505+ Red ch - MXR Drive", "Marshall_JCM900_Setup_the_sea/JCM900 3-rm.wav"), ("Helga B III Red - 805 Boost", "[SP] MB Trad 4x12 V30/MB Trad 4x12 V30 57 07.wav"), 1., 105),
    "tomb": (("Helga B 6534+ OD808", "[SP] MB Trad 4x12 V30/MB Trad 4x12 V30 57 03.wav"), ("Helga B 6505+ Red ch - MXR Drive", "[SP] NGL Pro 4x12 V30/NGL Pro 4x12 V30 57 New 06.wav"), 1.1, 50),
    "fuzz": (("Helga B JSX-Crunch-OD808-ESR0,007", "Kalthallen/002b-SM57-V30-4x12.wav"), ("Helga B 6505+ Red ch - MXR Drive", "Kalthallen/003b-SM57-V30-4x12.wav"), 1.6, 45)}
_seed = [0]
def _own(): _seed[0] += 1; return np.random.default_rng(_seed[0])
def dry(N, n, sag=None, late=0., kind="guitar", loose=.05, pre=0):
    """the strings alone, at 48000. N: notes in ticks; n: samples; pre: samples before tick 0"""
    g = _own(); y = np.zeros(n + 48000, np.float32); T48 = 2400; N = sorted(N, key=lambda q: q[0]); down_ = True
    for i, (t, L, m, kd) in enumerate(N):
        a = pre + int((t + late + g.normal(0, loose)) * T48); e = pre + int((t + L + late) * T48)
        if i + 1 < len(N): e = min(e, pre + int((N[i + 1][0] + late) * T48))
        d = max(500, e - a); mute, fade = kd == "m", 170 if kd == "m" else 340; down_ = not down_ if L < 3 else True
        if a < 0 or a >= len(y) - 600: continue
        if kd == "x": S = real.scrapes(); w = S[g.integers(len(S))][:d + fade].copy() * .5; parts = [(0, w)]
        else:
            C = SHAPE[kd] if kind == "guitar" else (0,); C = C if down_ else C[::-1]; gap = (55 if mute else 150) if L < 3 else 260; bend = None
            if sag: u = t + np.arange(d + fade) / T48; bend = np.interp(u, np.linspace(u[0], u[-1], 40), [sag(v) for v in np.linspace(u[0], u[-1], 40)])
            else:          # the left hand does what left hands do: it slides into a chord now and then, and shakes what it holds
                u = np.arange(d + fade) / 48000; far = i and N[i - 1][2] != m; held = L >= 7 and not mute
                if held or (far and not mute and L >= 2.5 and g.uniform() < .4): bend = (-2. * np.maximum(0, 1 - u / .07) if far and g.uniform() < .45 else 0 * u) + (.13 * np.sin(2 * np.pi * 5.1 * np.maximum(0, u - .28)) * np.clip((u - .28) * 3, 0, 1) if held else 0) + .22 * np.exp(-u * 26)          # a string struck hard starts a little sharp
                elif kd != "x": bend = .3 * np.exp(-u * 30)
            parts = [(int(j * gap * g.uniform(.7, 1.3)), real.stroke(m + c + g.normal(0, .025), d + fade, bend, kind, g) * (1, .85, .7, .55)[SHAPE[kd].index(c) if kind == "guitar" else 0]) for j, c in enumerate(C)]
            if mute and kind == "guitar": parts = [(o, real.palm(w)) for o, w in parts]
        v = g.uniform(.86, 1.) * (1. if down_ else .92)
        for o, w in parts:
            w = w.copy(); f = min(fade, len(w)); w[-f:] *= np.linspace(1, 0, f) ** 1.5; q = min(len(w), len(y) - a - o); y[a + o:a + o + q] += w[:q] * v
    return y[:n] / 1.7
def _loop(b, N, pre_s=3.):
    """in a loop the last seconds are played before the first as well, so that it is already ringing when it begins"""
    if not b.loop: return N, 0, int(b.len / SR * 48000)
    L = b.n / TICK; p = min(pre_s, L / 20 * .9); return [[t - L, *q] for t, *q in N if t + q[0] > L - p * 20] + [list(q) for q in N] + [[t + L, *q] for t, *q in N if t < 6], int(p * 48000), int(p * 48000) + int((b.n + SEAM) / SR * 48000) + 8
SEAM = 660
def _close(b, y):
    """what would come after the end is laid over the beginning for 15 thousandths of a second: the wave goes on where it stopped"""
    if not b.loop: return _down48(y, b.len)
    y = _down48(y, b.n + SEAM); u = np.linspace(0, 1, SEAM); y[:SEAM] = y[b.n:] * (1 - u) + y[:SEAM] * u; return y[:b.n]
def _down48(y, n): y = resample_poly(y, 147, 160); y = np.pad(y, (0, max(0, n - len(y))))[:n]; return y
def guitars(b, N, gain=.4, kind="beast", wide=.85, late=.0, sag=None, wet=.08, sides=(-1, 1), hold=None, lag=0.):
    """both hands, or one side only: played twice, by another hand, on another amp"""
    if not N: return b
    M, pre, n = _loop(b, N); g = GEAR[kind]; L = b.n / TICK; f = (lambda t: sag(t % L)) if sag and b.loop else sag
    for s in sides:
        amp_, cab = g[0 if s < 0 else 1]; y = real.through(dry(M, n, f, late + (lag if s > 0 else 0), pre=pre), amp_, cab, g[2], g[3])[pre:]; y = _close(b, y); b.put(y / (np.sqrt((y ** 2).mean()) + 1e-9) * _level(N, b) * gain, 0, 1., s * wide, wet)
    return b
def drone(b, m, gain=.16, kind="tomb", notes=(0, 7), curve=None, wide=.9, wet=.12, a=0., z=None):
    """the string that never lets go, under everything else: bowed by nobody, driven into the same amps. In a loop it goes round without a seam; in a scene it lasts from tick a to z.
    curve(0..1) -> half tones. His word (2026-12-31): it bounced like surf music; what was missing is what lies still while the rest moves"""
    n = b.n if b.loop else int(((z or b.n / TICK) - a) * TICK); more = int(2.2 * SR); L = (n + (more if b.loop else 0)) / SR
    for s, (amp_, cab) in zip((-1, 1), GEAR[kind][:2]):
        y = sum(hold(m + q + s * .035, L, curve) * (1., .7, .55, .4)[i] for i, q in enumerate(notes)); y = real.through(np.pad(y / (y.std() + 1e-9) * .16, (0, 200)).astype(np.float32), amp_, cab, 1.3, 60, 3); y = _down48(y, n + (more if b.loop else 0))
        if b.loop: u = np.linspace(0, np.pi / 2, more); w = y[:n].copy(); w[:more] = w[:more] * np.sin(u) + y[n:n + more] * np.cos(u); y = w
        else: q = min(n // 4, int(.4 * SR)); y = y * k.ad(n, q / SR, q / SR)
        b.put(y / (y.std() + 1e-9) * .30 * gain, a, 1., s * wide, wet)
    return b
def lead(b, line, gain=.14, kind="beast", pan=.3, wet=.3, glide=.14):
    """one long note sliding into the next, like a voice: [(tick, midi), ...], the last one None. For what must be sung and not picked"""
    T0, T1 = line[0][0], line[-1][0]; n = int((T1 - T0) * TICK); t = np.arange(400) / 399 * (T1 - T0) / 20; c = np.full(400, 0.); base = line[0][1]
    for (u0, m0), (u1, m1) in zip(line[:-1], line[1:]):
        if m1 is not None: c += (m1 - m0) / (1 + np.exp(-np.clip((t - (u1 - T0) / 20) / (glide / 6), -40, 40)))
    c = c + .16 * np.sin(2 * np.pi * 4.7 * t) * np.clip(t - .4, 0, 1); y = hold(base, n / SR, lambda u: np.interp(u, np.linspace(0, 1, 400), c)); y = real.through((y / (y.std() + 1e-9) * .16).astype(np.float32), *GEAR[kind][0], 1.6, 130, 4); y = _down48(y, n) * k.ad(n, .25, min(1.2, n / SR / 4)); return b.put(y / (y.std() + 1e-9) * .30 * gain, T0, 1., pan, wet)
def _level(N, b): return .30 * np.sqrt(min(1., sum(min(q[1], 40) for q in N) / (b.len / TICK)))          # as loud as the band was mixed for, less if it plays only now and then
def lies(N, least=4.5):
    """what the bass makes of a riff: it does not pick along. Runs and muted notes become one long note under them, only what is held changes it"""
    out = []
    for t, L, m, kd in sorted(N, key=lambda q: q[0]):
        if kd == "x": continue
        prev = out[-1] if out else None; near = prev and t - (prev[0] + prev[1]) < .3
        if near and (m == prev[2] or L < least): prev[1] = t + L - prev[0]; continue          # the same note, or one that only passes by
        out.append([t, L, m, "s"])
    return out
def bass(b, N, gain=.5, grit=2.5, sag=None):
    """his word (2026-12-31): "the constant bass picking sounds too bouncy, a bit too arcadey". It was struck with every stroke of the guitar, up to eight times a second, and each stroke clicked and died. Now it lies: long notes, no click, even in loudness, dirtier"""
    if not N: return b
    M, pre, n = _loop(b, lies(N)); L = b.n / TICK; f = (lambda t: sag(t % L)) if sag and b.loop else sag; again = []
    for t, l, m, _ in M:          # a string dies after some seconds: it is woken again, unheard
        while l > 50: again.append([t, 40, m]); t += 40; l -= 40
        again.append([t, l, m])
    y = np.zeros(n + 48000, np.float32); g = _own(); T48 = 2400; skip = 1900
    for t, l, m in again:
        a = pre + int(t * T48); d = int((l + 1.6) * T48)
        if a < 0 or a >= n: continue
        u = t + np.arange(0, d + skip) / T48; bend = np.interp(u, np.linspace(u[0], u[-1], 40), [f(v) for v in np.linspace(u[0], u[-1], 40)]) if f else None
        w = real.stroke((m - 12 if m >= 40 else m) + g.normal(0, .02), d + skip, bend, "bass", g)[skip:].copy(); e = np.sqrt(np.maximum(0, real.fftconvolve(w ** 2, np.ones(4800) / 4800, "same"))); w = w / (e + e.max() * .12) ** .85; up, out_ = min(1700, d // 4), min(int(1.6 * T48), d // 3); w[:up] *= np.sin(np.linspace(0, np.pi / 2, up)); w[-out_:] *= np.cos(np.linspace(0, np.pi / 2, out_)); q = min(d, len(y) - a); y[a:a + q] += w[:q]
    d = y[:n] / (np.abs(y).max() + 1e-9) * .6; x = real.filt(d, 35, "high"); dirt = real.net("Jason Z Tech21 dUg DP3X bass preamp pedal all dimed no shift")(np.clip(x * .7, -1, 1)); dirt = real.filt(real.filt(dirt, 220, "high"), 2600, "low"); clean = real.filt(np.tanh(1.8 * x), 300, "low"); y = clean / (clean.std() + 1e-9) + .3 * min(grit, 5) / 2.5 * dirt / (dirt.std() + 1e-9); y = _close(b, y[pre:]); return b.put(y / (np.sqrt((y ** 2).mean()) + 1e-9) * _level(N, b) * gain * .9, 0, 1., 0, .03)
def clean(m, sec=2.6, bright=3200.):
    """one clean note, soft, through a speaker"""
    n = int(sec * 48000); y = real.stroke(m, n, None, "guitar", _own()); y = real.fftconvolve(np.tanh(1.3 * y), real.box("Orange_Custom_4x12/orange cust_sm57 1.wav"))[:n]; y = _down48(y * np.minimum(1, (n - np.arange(n)) / 12000), int(sec * SR)); return norm(lp(y, bright))
def voice(sec, m, curve, amp_=("Helga B 5150 BlockLetter - Boosted", "Marshall_JCM900_Setup_the_sea/JCM900 3-rm.wav"), drive=1.8):
    """a guitar that cries: one real string, and the hand that bends it. curve: 0..1 -> half tones"""
    n = int(sec * 48000); u = np.linspace(0, 1, n); y = real.stroke(m, n, curve(u), "guitar", _own()); y = y / (np.sqrt(np.maximum(0, real.fftconvolve(y ** 2, np.ones(2400) / 2400, "same"))) + .08) * .5; y = real.through(y.astype(np.float32), *amp_, drive, 150, 7); return norm(_down48(y, int(sec * SR))) * k.ad(int(sec * SR), .002, min(.12, sec / 4))
def down(N, by=12): return [[t, L, m - by, kd] for t, L, m, kd in N]
def bars(*R):
    """riffs one after the other"""
    out, t = [], 0
    for N, L in R: out += [[q[0] + t, *q[1:]] for q in N]; t += L
    return out
# ---- the drummer: real strokes on a real, very large kit
HIT = {"k": ("k", .85, 0, .03), "K": ("k", 1.05, 0, .05), "s": ("s", .8, .05, .1), "S": ("s", 1., .05, .18), "g": ("g", .5, .05, .1), "h": ("h", .3, .45, .04), "H": ("H", .32, .45, .06), "r": ("r", .3, -.45, .06), "c": ("c", .5, -.5, .12), "C": ("c", .6, .5, .16), "n": ("n", .5, .65, .12), "1": ("1", .8, -.4, .14), "2": ("2", .85, -.1, .14), "3": ("3", .95, .3, .16), "4": ("4", 1.1, .1, .2)}
_kit, _was = {}, {}
DEEP = [1.]          # how far the kit stands out of the guitars. In his songs the blows are 11 to 13 dB over the middle, in my loops they were 15: that, too, bounces
def drum(b, at, h, v=1., wet=None):
    f, g, p, w = HIT[h]; L = real.hits(f); i = int(k.rng.integers(len(L))); i = (i + 1) % len(L) if _was.get(f) == i else i; _was[f] = i; x = L[i]; x = np.stack([x[0] * min(1, 1 - p * .7), x[1] * min(1, 1 + p * .7)])
    if h in "kK": x = x + .35 * np.stack([k.bp(q, 2500, 7000) for q in x])          # the beater must be heard through the guitars
    b.put(x, at + k.rng.normal(0, .035), g * v * DEEP[0] * k.rng.uniform(.88, 1.04), 0, w if wet is None else wet)
def beat(b, lines, step, at=0., v=1., wet=None, times=1):
    """lines: {"k": "x...x...", ...}, one letter for each sixteenth; X is louder, o quiet. A line may be shorter than the others: it goes round (two pulses against each other)"""
    n = max(len(q.replace(" ", "").replace("|", "")) for q in lines.values()) * times
    for h, q in lines.items():
        q = q.replace(" ", "").replace("|", "")
        for i in range(n):
            c = q[i % len(q)]
            if c != ".": drum(b, at + i * step, h, v * {"x": 1., "X": 1.25, "o": .5}[c] * (1. if i % 4 == 0 else .93 if i % 2 == 0 else .84), wet)          # an arm falls heavier on the beat
# ---- what a guitar does when nobody plays notes on it
def squeal(sec=1.2, m=86, fall=-14, shake=9., kind="razor"): return voice(sec, min(m, 84), lambda u: fall * u ** 2.2 + .9 * np.sin(2 * np.pi * min(shake, 7.5) * sec * u) * np.minimum(1, u * 4))
def dive(sec=1.6, m=52, fall=-26): return voice(sec, m, lambda u: fall * u ** 1.1)
def feedback(sec, m=74, wob=.25):
    n = int(sec * SR); parts = int(np.ceil(sec / 2.2)); out = np.zeros(n + 5 * SR); w = k.rng.uniform(-wob, wob, parts + 2)
    for i in range(parts): y = voice(3.4, m if i % 2 == 0 else m, lambda u: w[i] + (w[i + 1] - w[i]) * u, drive=2.2); a = int(i * 2.2 * SR); e = np.minimum(1, np.minimum(np.arange(len(y)) / (.9 * SR), (len(y) - np.arange(len(y))) / (1.2 * SR))); out[a:a + len(y)] += y * e
    return norm(lp(out[:n], 3200)) * k.ad(n, min(1.2, sec / 3), min(1., sec / 3))
def hold(m, sec, curve=None):
    """a string that never stops: strokes without their beginnings, laid over each other, always equally loud"""
    n = int(sec * 48000); y = np.zeros(n + 4 * 48000, np.float32); step, long = int(1.9 * 48000), int(2.7 * 48000); f = long - step; e = np.ones(long); e[:f] = np.sin(np.linspace(0, np.pi / 2, f)); e[-f:] = np.cos(np.linspace(0, np.pi / 2, f)); g = _own(); skip = 9600
    for a in range(-step, n, step): u = np.clip((a + np.arange(-skip, long)) / n, 0, 1); w = real.stroke(m + g.normal(0, .03), long + skip, curve(u) if curve else None, "guitar", g)[skip:]; w = w / (np.sqrt(np.maximum(0, real.fftconvolve(w ** 2, np.ones(4800) / 4800, "same"))) + .004) * e; i = max(0, -a); y[a + i:a + long] += w[i:len(y) - a]
    return y[:n] * .14
def swell(ms, sec, vowel="o", to=None, n_each=4, air=.05, attack=.8, shift=0.):
    """many guitars far away, no pick, only the string: in place of a choir made of sums (same words as kit.choir)"""
    n = int(sec * SR); y = sum(hold(m + d, sec, (lambda u: shift * u ** 2) if shift else None) for m in ms for d in (-.06, .07)); y = np.tanh(y / (y.std() + 1e-9) * .8); y = real.fftconvolve(y, real.box("[SP] MB Trad 4x12 V30/MB Trad 4x12 V30 57 03.wav"))[:len(y)]; y = _down48(y, n); u = np.linspace(0, 1, n); dull, open_ = lp(y, 900), lp(y, 2600); br = {"u": .15, "o": .4, "a": .8, "e": 1.}; q = br[vowel] * (1 - u) + br[to or vowel] * u; return norm(dull * (1 - q) + open_ * q) * k.ad(n, min(attack, sec / 2), min(1.2, sec / 2.5))
def bow(m, sec, press=.5, slide=0., attack=.35, bright=1800.):
    """a string that is scraped, not struck; press: how much it hurts (same words as kit.bowed)"""
    y = hold(m, sec, lambda u: slide * u ** 1.5 + .12 * press * np.sin(u * sec * 31)); y = real.through(y, *GEAR["tomb"][0], .25 + .9 * press, 90, 5); n = int(sec * SR); y = _down48(y, n); return norm(lp(y, bright * 1.5)) * k.ad(n, attack, min(.5, sec / 3))
def howl(sec, m=38, up=5., rough=.8, vowel="a", to="o"):
    """a guitar that screams. No throat in the music (his word, 2026-12-31): the monsters' voices are a layer of their own (T60)"""
    return voice(sec, min(80, m + 24), lambda u: up * np.sin(np.pi * u ** .55) + .5 * rough * np.sin(u * sec * 38), drive=2.4) * k.ad(int(sec * SR), .03, sec * .45)
def siren(sec, m, swing=9., times=1.):
    """a string pushed up and down by the whammy bar until nobody knows what note it was"""
    return voice(sec, m, lambda u: swing * np.sin(np.pi * times * u) ** 2, drive=2.5) * k.ad(int(sec * SR), .4, .6)
def tom(f, sec=.9):
    """the drum of the kit that is nearest to this pitch"""
    h = "4" if f < 66 else "3" if f < 86 else "2" if f < 112 else "1"; L = real.hits(h); x = L[int(k.rng.integers(len(L)))][:, :int((sec + .5) * SR)].copy(); q = min(x.shape[1], int(.3 * SR)); x[:, -q:] *= np.linspace(1, 0, q); return x
def rise(sec, m=50, up=12, rough=.5):
    """up to somewhere, and it stops dead there: a cymbal played backwards and a string picked faster and faster while it climbs"""
    n = int(sec * SR); c = real.hits("c")[-1]; q = min(n, c.shape[1]); r = np.zeros((2, n)); r[:, n - q:] = c[:, :q][:, ::-1]; r *= np.linspace(0, 1, n) ** 1.5; t, N = 0., []
    while t < sec * 20 - .6: u = t / (sec * 20); N.append([t, max(.9, 2.4 - 1.6 * u), m - 12 + round(up * u ** 1.3), "s"]); t += N[-1][1]
    y = real.through(dry(N, int(sec * 48000)), *GEAR["razor"][0], 1.2, 120); y = _down48(y, n); y = y / (np.abs(y).max() + 1e-9) * np.linspace(.05, 1, n) ** 1.6; return (r / (np.abs(r).max() + 1e-9) * (.5 + .4 * rough) + y * .6) * k.ad(n, .01, .01) * .8
def thunder(sec=5., near=1.): n = int(sec * SR); t = T(sec)[:n]; c = hp(noise(n), 1200) * np.exp(-t * 16) * near + bp(noise(n), 200, 2500) * np.exp(-t * 7) * near; r = lp(noise(n), 160) * 6 * np.exp(-t * .8) * k.wander(n, 5, .2, 1) + lp(noise(n), 480) * 1.5 * np.exp(-t * 1.6) * k.wander(n, 8, 0, 1); return norm(np.tanh(1.5 * (norm(c) * near + norm(r) * .9))) * k.ad(n, .0006 if near > .5 else .3, sec / 3)
def rain(n): x = hp(noise(n), 900) * .5 + bp(noise(n), 400, 1600) * .3; d = np.zeros(n); i = k.rng.integers(0, n, n // 700); d[i] = k.rng.uniform(.3, 1, len(i)); return norm(norm(x) * .5 + norm(bp(d, 1500, 7000)) * .6)
