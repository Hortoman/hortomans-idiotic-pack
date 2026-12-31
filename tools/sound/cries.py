"""Every cry of every boss. What each throat is, and why: .synaptic/knowledge/building/boss-voices.md
    python3 cries.py [OUT=out/voices] [only]      writes OUT/<name>.wav and a sheet of numbers
    python3 cries.py pack                         then into the pack"""
import sys, json, zlib, re; from pathlib import Path
import numpy as np, scipy.io.wavfile as wav
from beast import *
CRY = {}
def cry(name, n=1):
    def d(fn): [CRY.__setitem__(f"{name}{i + 1}", (fn, i)) for i in range(n)]; return fn
    return d
pick = lambda i, *a: a[i % len(a)]
FALL = lambda top, end=.4, at=.84: [(0, top * .62), (.06, top * .95), (.3, top), (at, top * .93), (1, top * end)]          # what every scream of theirs does: there at once, holds, and drops off a cliff
# ---------- HUMBABA 1: a wild thing. A stuck pig on top, a bull under it; short, strong, dumb. (Cleric Beast)
WILD = lambda: colour("cleric", "orphan") + np.array([14, 14, 7, 1, 0, 0, 0])
def wild(top, secs, r, a="pig_scream", b="cow_torn2", torn=.35, weight=.5, grit=.16, ring=.22, end=.4, low=None, loud=-13):
    x, f = lead(a, FALL(top, end), secs, r); n = len(x); x = drive(tear(x, f, torn, r), 2.6); lo = low or top / 6; y, g = lead(b, [(0, lo * .8), (.15, lo * 1.15), (.8, lo), (1, lo * .7)], secs * 1.04, r, .02); y = drive(tear(y, g, .4, r), 4); z = bend("pig_grunt", .62, secs, r)
    return finish(room(tint(mix((x * shape(n, .02, .14), 1, 0), (y * shape(len(y), .04, .2), weight, 0), (z * shape(n, .05, .1), grit, 0)), WILD()), .9, ring), loud)
@cry("h1.hurt", 3)
def _(i, r): return wild(pick(i, 820, 700, 930), pick(i, .5, .62, .42), r, pick(i, "cat_fight", "pig_scream3", "cock4"), weight=.4, ring=.14, end=.45)
@cry("h1.blow", 4)
def _(i, r): return wild(pick(i, 430, 500, 390, 460), pick(i, .42, .36, .5, .4), r, pick(i, "pig_fight", "cow_torn", "pig_scream3", "cow_near"), pick(i, "bull", "cow_torn", "bull2", "cow_torn2"), torn=.5, weight=.9, grit=.3, ring=.1, end=.6, low=pick(i, 92, 104, 84, 98), loud=-15)
@cry("h1.heavy", 3)
def _(i, r): return wild(pick(i, 640, 560, 720), pick(i, .95, 1.1, .85), r, pick(i, "cock5", "pig_scream", "pig_scream3"), pick(i, "bull", "bull2", "cow_torn2"), torn=.4, weight=.65, low=pick(i, 96, 88, 104))
@cry("h1.roar", 2)
def _(i, r): return wild(pick(i, 780, 700), pick(i, 2.5, 2.2), r, pick(i, "cock", "pig_scream3"), "cow_long", torn=.35, weight=.6, grit=.18, ring=.3, low=pick(i, 100, 92), loud=-11.5)
@cry("h1.breath", 2)
def _(i, r): n = 1.25; a = bend(pick(i, "breath", "breath3"), .5, n, r); b = bend("snore3", pick(i, .8, .7), n, r); e = shape(len(a), .25, .4); return finish(room(tint(mix((a * e, 1, 0), (b * e, .7, .03)), WILD() + np.array([6, 6, 4, 0, 0, 0, 0]), .5), .5, .08), -19)
# ---------- HUMBABA 2: older than he can carry. The voice cracks, gives out, turns into a cough; he begs. (Vicar Amelia, worn out)
OLD = lambda: colour("amelia") + np.array([10, 10, 3, 0, 2, 5, 3])
def old(points, secs, r, a="cow_old", torn=.35, cracks=1, rattle=.5, ring=.16, loud=-14, up=.06):
    x, f = lead(a, points, secs, r, .025, free=.25); n = len(x); x = tear(x, f, torn, r)
    for _ in range(cracks): k = int(r.uniform(.25, .8) * n); w = int(r.uniform(.03, .08) * SR); x[k:k + w] *= np.linspace(.9, .08, len(x[k:k + w]))          # the voice gives out for a moment
    air = bend("breath2", .7, secs, r); s = bend("snore", pick(cracks, 1.1, .9), secs, r); return finish(room(tint(mix((drive(x, 1.8) * shape(n, up, .3, ((0, .8), (.3, 1), (1, .45))), 1, 0), (air * shape(n, .02, .3), .28, 0), (s * shape(n, .15, .15, ((0, .2), (.6, .5), (1, 1))), rattle, .05)), OLD()), .9, ring), loud)
@cry("h2.hurt", 3)
def _(i, r): t = pick(i, 520, 440, 610); return old([(0, t * .7), (.12, t), (.5, t * .8), (1, t * .45)], pick(i, .6, .75, .5), r, pick(i, "cow_old", "cock4", "cat_low"), .45, 1, .4)
@cry("h2.blow", 3)
def _(i, r): c = clip(pick(i, "cough", "cough3", "cough5"))[0]; n = pick(i, .5, .45, .55); a = bend(pick(i, "cough", "cough3", "cough5"), pick(i, .6, .55, .65), n, r, flat=.3); x, f = lead("cow_old", [(0, 210), (.3, 260), (1, 150)], n, r); return finish(room(tint(mix((drive(a, 2) * shape(len(a), .01, .2), 1, 0), (tear(x, f, .5, r) * shape(len(x), .03, .15), .8, 0)), OLD()), .7, .1), -15.5)
@cry("h2.heavy", 3)
def _(i, r): t = pick(i, 390, 460, 340); return old([(0, t * .5), (.35, t), (.6, t * .9), (.72, t * 1.25), (.8, t * .8), (1, t * .4)], pick(i, 1., .9, 1.15), r, pick(i, "cow_near", "cow_old", "cat_low"), .45, 2, .6)
@cry("h2.roar", 2)
def _(i, r):
    t = pick(i, 420, 470); a = old([(0, t * .45), (.2, t), (.45, t * .95), (.55, t * 1.3), (.62, t * .85), (.85, t * .7), (1, t * .35)], pick(i, 2.3, 2.), r, pick(i, "cat_howl", "cow_long"), .4, 4, .7, .25, -13); c = finish(tint(bend(pick(i, "cough2", "cough"), .62, 1.1, r, flat=.3), OLD()), -17); return finish(mix((a, 1, 0), (c, .5, len(a) / SR * .72)), -13)
@cry("h2.breath", 2)
def _(i, r): n = 1.7; a = bend(pick(i, "breath_scared", "breath2"), .62, n, r); s = bend(pick(i, "snore", "snore2"), .8, n, r); e = shape(len(a), .3, .5); return finish(room(tint(mix((a * e, 1, 0), (s * e, .8, .1)), OLD(), .5), .5, .06), -19)
@cry("h2.beg", 2)
def _(i, r): t = pick(i, 560, 480); return old([(0, t * .8), (.2, t), (.45, t * .82), (.55, t * .95), (1, t * .5)], pick(i, 1.25, 1.4), r, pick(i, "cat_low", "child4"), .15, 2, .25, .2, -17, .15)
# ---------- HUMBABA 3: bones on strings that remember how people talk. Dry, close, no hall; wood in the mouth, other people's laughter. (Fiddlesticks)
DRY = lambda: colour("fiddle")
def wooden(mod, sounds, secs, r, wood="creak4", big=1.15, under=.5, low=70, loud=-14, ring=.05):
    """someone else's voice (mod) shaped into almost words (sounds), then spoken by creaking wood, with the voice itself left a hand's breadth beneath"""
    m = say(mod, sounds, big) * 6; m = m / (np.abs(m).max() + 1e-9); n = len(m); m = m * np.minimum(1, np.minimum(np.arange(n) / 250, np.arange(n)[::-1] / 1300)); c = mix((bend(wood, .8, secs, r, flat=.95), 1, 0), (bend("creak3", .45, secs, r, flat=.95), .6, 0), (bend("snore_dog", .7, secs, r, flat=.9), .5, 0))[:n]; c = np.pad(c, (0, max(0, n - len(c)))); w = through(m, c) * np.minimum(1, np.arange(n)[::-1] / 1300); g, f = lead("cow_torn2", [(0, low), (.5, low * 1.1), (1, low * .8)], secs, r, .03); e = np.sqrt(np.maximum(0, uniform_filter1d(m ** 2, 1200))); g = g[:n] if len(g) >= n else np.pad(g, (0, n - len(g))); g = tear(g, np.resize(f, n), .6, r) * e / (e.max() + 1e-9) * np.minimum(1, np.arange(n)[::-1] / 1300)
    return finish(room(tint(mix((w, 1, 0), (drive(m, 2), under, .012), (g, .45, 0)), DRY(), .7), .35, ring), loud)
def syllables(parts, r):
    """bits of different people, cut and glued: (clip, from, long, pitch)"""
    out = []
    for c, a, d, q in parts: x = even(clip(c)[0], .5); i = int(a * len(x)); s = x[i:i + int(d * q * SR) + 2600]; s = np.interp(np.arange(int(d * SR)) * q, np.arange(len(s)), s, right=0); out.append(s * shape(len(s), .012, .04) / (np.sqrt((s ** 2).mean()) + 1e-6)); out.append(np.zeros(int(r.uniform(.0, .07) * SR)))
    return np.concatenate(out) / 5
@cry("h3.words", 4)
def _(i, r):
    P = pick(i, [("laugh4", .1, .2, .7), ("cough4", .1, .16, .75), ("laugh6", .3, .3, .5), ("child5", .3, .42, .55)], [("cough5", .05, .15, .7), ("laugh5", .1, .2, .62), ("laugh5", .4, .18, .5), ("cat_howl", .3, .5, .55)], [("laugh2", .1, .3, .9), ("laugh6", .1, .2, .5), ("child3", .3, .24, .5), ("laugh4", .5, .2, .55), ("cough4", .4, .3, .6)], [("child4", .2, .3, .48), ("laugh5", .5, .22, .55), ("laugh", .3, .45, .6)])
    m = syllables(P, r); return wooden(m, pick(i, "hiora", "eaui", "uhaeio", "oiaa"), len(m) / SR, r, pick(i, "creak4", "creak5", "creak2", "pier"), pick(i, 1.2, 1.05, 1.3, 1.15), .55)
@cry("h3.laugh", 2)
def _(i, r): x = bend(pick(i, "laugh3", "laugh"), [(0, pick(i, .8, .7)), (.6, .62), (1, .42)], pick(i, 1.7, 1.9), r, flat=.35); return wooden(x[::-1] if i else x, pick(i, "aeae", "uoao"), len(x) / SR, r, pick(i, "creak2", "creak"), 1.1, .9)
@cry("h3.hurt", 3)
def _(i, r): m = bend(pick(i, "laugh6", "cat_attack", "child5"), pick(i, 1., .7, .8), pick(i, .38, .45, .4), r); return wooden(m, pick(i, "ai", "ea", "io"), len(m) / SR, r, pick(i, "creak", "creak6", "creak2"), 1., .5, 90)
@cry("h3.blow", 3)
def _(i, r): m = bend(pick(i, "breath_w", "cough5", "laugh5"), pick(i, .8, .7, .75), pick(i, .4, .36, .42), r); return wooden(m, pick(i, "ha", "ho", "he"), len(m) / SR, r, pick(i, "creak6", "wood", "creak3"), 1.25, .4, 60, -16)
@cry("h3.heavy", 3)
def _(i, r): t = pick(i, 420, 350, 500); m, f = lead(pick(i, "child2", "laugh4", "cat_howl2"), [(0, t * .5), (.5, t * .8), (.8, t * 1.5), (1, t * 1.7)], pick(i, 1., 1.15, .9), r, .02, free=.3); m = tear(m, f, .5, r) * shape(len(m), .15, .03); return wooden(m, pick(i, "uoa", "oei", "uia"), len(m) / SR, r, pick(i, "creak5", "creak4", "creak"), 1.2, .55, 66)          # it goes UP and stops, where the others fall: a question nobody asked
@cry("h3.roar", 2)
def _(i, r):
    a, f = lead(pick(i, "child2", "cat_howl"), [(0, 240), (.25, 620), (.5, 560), (.52, 880), (.85, 820), (.87, 300), (1, 210)], pick(i, 2.3, 2.1), r, .03); a = tear(a, f, .5, r); b, g = lead("laugh4", [(0, 170), (.5, 330), (1, 120)], pick(i, 2.3, 2.1), r, .03, free=.4); m = mix((a * shape(len(a), .1, .1), 1, 0), (b, .8, .05)); return wooden(m, pick(i, "uoaeiao", "oaiaeou"), len(m) / SR, r, pick(i, "creak5", "creak4"), 1.15, .8, 72, -12, .12)
@cry("h3.breath", 2)
def _(i, r): a = bend("breath_w", pick(i, .5, .42), 1.5, r) * shape(int(1.5 * SR), .4, .5); w = bend(pick(i, "creak3", "pier"), .5, 1.5, r); return finish(room(tint(mix((a, 1, 0), (through(a, w), .8, 0)), DRY(), .4), .3, .04), -20)
# ---------- HUMBABA 4: four heads that never agreed. Every one screams its own note, a moment too late or too early. (Orphan of Kos, and all the rest at once)
MAD = lambda: colour("orphan", "cleric", w=[2, 1]) + np.array([10, 12, 8, 2, 0, 1, 2])
CHOIR = [("pig_scream", 1., 0.), ("child", .71, .045), ("cat_howl2", 1.42, .02), ("cock", .53, .08), ("laugh4", .84, .11)]
def mad(top, secs, r, k=4, off=0, torn=.5, weight=.7, ring=.28, loud=-12.5, end=.38):
    L = []
    for j in range(k): c, q, d = CHOIR[(j + off) % 5]; q *= 1 + r.normal() * .03; T = secs * r.uniform(.82, 1.05); x, f = lead(c, [(0, top * q * .6), (r.uniform(.05, .12), top * q), (r.uniform(.4, .6), top * q * r.uniform(.88, 1.12)), (.86, top * q * .92), (1, top * q * end)], T, r, .02); L.append((drive(tear(x, f, torn, r), 2.4) * shape(len(x), .02, .15), (1, .62, .5, .55, .5)[j], d * min(1, secs)))
    y, g = lead("cow_torn2", [(0, 88), (.3, 116), (1, 70)], secs * 1.05, r, .03); L += [(drive(tear(y, g, .5, r), 4) * shape(len(y), .03, .2), weight, 0), (bend("pig_fight", .7, secs, r) * shape(int(secs * SR), .02, .1), .35, 0)]; return finish(room(tint(mix(*L), MAD()), 1., ring), loud)
@cry("h4.hurt", 4)
def _(i, r): return mad(pick(i, 900, 780, 1020, 700), pick(i, .55, .65, .45, .7), r, 2, i, ring=.18, weight=.45)
@cry("h4.blow", 4)
def _(i, r): return mad(pick(i, 520, 610, 460, 560), pick(i, .42, .36, .5, .4), r, 2, i + 1, .7, 1., .12, -14.5, .6)
@cry("h4.heavy", 3)
def _(i, r): return mad(pick(i, 760, 860, 680), pick(i, 1.05, .9, 1.2), r, 3, i, .55, .8)
@cry("h4.roar", 2)
def _(i, r): return mad(pick(i, 880, 800), pick(i, 2.8, 2.5), r, 5, i, .5, .8, .34, -11)
@cry("h4.mutter", 3)
def _(i, r):          # the heads among themselves, when nothing happens
    out = [(drive(tear(*lead(c, [(0, t), (.3, t * 1.2), (.6, t * .85), (1, t * .7)], d, r, .03, free=.4), .4, r), 1.6) * shape(int(d * SR), .08, .2), g, at) for c, t, d, g, at in pick(i, [("laugh2", 260, .8, 1, 0), ("child4", 330, .9, .6, .5), ("cow_old", 120, 1.2, .8, .3)], [("child5", 380, .6, .7, 0), ("laugh", 230, .9, 1, .35), ("cat_low", 300, .8, .6, .8)], [("cow_torn", 105, .9, 1, 0), ("laugh6", 340, .7, .8, .4), ("laugh6", 250, .7, .7, .9)])]; return finish(room(tint(mix(*out), MAD() + np.array([4, 4, 4, 0, -2, -3, -3])), .7, .14), -18)
@cry("h4.breath", 2)
def _(i, r): e = lambda n: shape(int(n * SR), .3, .4); return finish(room(tint(mix((bend("breath", .45, 1.4, r) * e(1.4), 1, 0), (bend("breath_scared", .7, 1., r) * e(1.), .6, .35), (bend("pig_sleep", .6, 1.4, r) * e(1.4), .6, .1)), MAD() + np.array([4, 4, 4, 0, 0, 0, 0]), .5), .6, .1), -18)
# ---------- the hand opens: every other cry falls, this one RISES and is cut off. It is a warning, so it must never be mistaken
def reach(a, lo, hi, secs, r, want, wood=None):
    x, f = lead(a, [(0, lo), (.6, lo * 1.25), (1, hi)], secs, r, .02); y = bend("breath3", [(0, .5), (1, 1.3)], secs, r); e = shape(len(x), secs * .6, .025); m = mix((drive(tear(x, f, .55, r), 2.4), 1, 0), (y, .7, 0))[:len(x)] * e; return wooden(m, "uoai", len(m) / SR, r, "creak5", 1.2, .6, 70, -13) if wood else finish(room(tint(m, want), .7, .12), -12.5)
@cry("h1.grab")
def _(i, r): return reach("pig_fight", 260, 760, .95, r, WILD())
@cry("h2.grab")
def _(i, r): return reach("cow_old", 190, 560, 1.05, r, OLD())
@cry("h3.grab")
def _(i, r): return reach("child2", 210, 820, .95, r, None, 1)
@cry("h4.grab")
def _(i, r): return finish(mix((reach("child", 300, 1000, .95, r, MAD()), 1, 0), (reach("cat_howl2", 220, 640, .95, r, MAD()), .8, 0)), -12.5)
@cry("ny.grab")
def _(i, r): return finish(mix((reach("child4", 150, 420, 1.1, r, MANY()), .7, 0), (say(bend("breath_w", [(0, .5), (1, 1.1)], 1.1, r), "uoai") * shape(int(1.1 * SR), .8, .03), 1, 0)), -14)
# ---------- his end
@cry("h4.death")
def _(i, r):
    a = mad(860, 1.7, r, 5, 0, .5, .8, .25, -12, .3); L = [(a, 1, 0)]
    for j, (c, t, at) in enumerate([("child", 420, 1.5), ("cat_howl", 330, 2.05), ("cow_far", 150, 2.5), ("laugh6", 210, 3.1)]): x, f = lead(c, [(0, t), (.2, t * 1.1), (1, t * .45)], .8 + .12 * j, r, .03); L.append((room(tear(x, f, .45, r) * shape(len(x), .04, .5), 1., .3), .62 - .09 * j, at))          # one head after the other falls silent
    return finish(mix(*L), -12.5)
# ---------- THE PALE HYDRA: hunger with two throats. Long, high, hollow, mourning; no word, no joke. (Vicar Amelia)
PALE = lambda: colour("amelia") + np.array([8, 8, 2, 0, 1, 3, 3])
def pale(top, secs, r, a="cat_howl", b="cow_far", second=.86, torn=.3, ring=.3, loud=-13, air=.25, end=.42, up=.05):
    x, f = lead(a, FALL(top, end, .88), secs, r, .01, free=.12); y, g = lead(b, FALL(top * second, end, .82), secs * .97, r, .012, free=.12); z, h = lead("cow_torn2", [(0, 90), (.4, 104), (1, 80)], secs, r, .02)
    return finish(room(tint(mix((drive(tear(x, f, torn, r), 2.) * shape(len(x), up, .2), 1, 0), (drive(tear(y, g, torn, r), 2.) * shape(len(y), up * 1.5, .2), .7, .05), (drive(z, 3) * shape(len(z), .1, .25), .4, 0), (bend("breath", 1., secs, r) * shape(len(x), .02, .2), air, 0)), PALE()), 1.15, ring), loud)
@cry("hy.hurt", 4)
def _(i, r): return pale(pick(i, 760, 680, 840, 720), pick(i, .55, .65, .48, .6), r, pick(i, "cat_fight", "cat_howl2", "cat_fight2", "child2"), "cock3", pick(i, .75, 1.19, .84, .8), .45, .16)
@cry("hy.blow", 4)
def _(i, r): return pale(pick(i, 380, 430, 350, 400), pick(i, .45, .38, .5, .42), r, pick(i, "cat_low", "cow_near", "cat_wants", "cow_old"), "cow_torn", .75, .6, .1, -15.5, .5, .6)
@cry("hy.roar", 2)
def _(i, r): return pale(pick(i, 520, 470), pick(i, 2.6, 2.9), r, pick(i, "cat_howl", "cock2"), "cow_long", pick(i, .84, 1.19), .4, .34, -11.5)
@cry("hy.wail", 2)
def _(i, r): return pale(pick(i, 640, 590), pick(i, 2.4, 2.7), r, pick(i, "cat_howl2", "child3"), pick(i, "cat_howl", "cock2"), pick(i, 1.06, .94), .2, .38, -13, .3, .35, .16)
@cry("hy.scream", 2)
def _(i, r): return pale(pick(i, 1040, 960), pick(i, 1.5, 1.7), r, pick(i, "pig_scream", "cat_fight"), pick(i, "cat_howl2", "pig_scream3"), pick(i, .8, .84), .4, .3, -12)
@cry("hy.gasp", 2)
def _(i, r): x = bend("breath_scared", pick(i, .7, .6), .8, r)[::-1] * shape(int(.8 * SR), .35, .05); y, f = lead("cat_low", [(0, 260), (1, 420)], .8, r); return finish(room(tint(mix((x, 1, 0), (tear(y, f, .5, r) * shape(len(y), .4, .05), .35, 0)), PALE(), .6), .6, .14), -17)
@cry("hy.breath", 2)
def _(i, r): a = bend(pick(i, "breath", "breath3"), .55, 1.5, r); b = bend("snore2", .8, 1.5, r); e = shape(len(a), .3, .5); return finish(room(tint(mix((a * e, 1, 0), (b * e, .45, .06)), PALE(), .5), .6, .1), -19)
@cry("hy.inhale")
def _(i, r): x = bend("breath3", [(0, .35), (1, 1.1)], 2., r) * shape(2 * SR, 1.7, .04); y, f = lead("cow_long", [(0, 70), (1, 210)], 2., r); return finish(room(tint(mix((x, 1, 0), (tear(y, f, .5, r) * shape(len(y), 1.7, .04), .6, 0)), PALE(), .6), .7, .15), -14.5)
@cry("hy.death")
def _(i, r): a = pale(620, 2.4, r, "cat_howl", "cock2", .84, .35, .4, -12.5, .3, .25, .1); x, f = lead("cow_far", [(0, 230), (.3, 190), (1, 70)], 2.2, r, .03); b = bend("snore", .55, 1.3, r) * shape(int(1.3 * SR), .1, .9); return finish(mix((a, 1, 0), (room(tear(x, f, .5, r) * shape(len(x), .1, 1.2), 1.1, .3), .6, 2.), (b, .3, 3.4)), -12.5)
# ---------- NYARLATHOTEP: the crowd inside him. He does not roar: he calls, seldom, with everybody he ever ate.
MANY = lambda: colour("fiddle", "amelia") + np.array([6, 6, 2, 0, 0, 2, 2])
def many(points, secs, r, k=9, loud=-13, whisper=.5, who=("child3", "cat_howl", "laugh4", "child", "cow_long", "cock2", "cat_howl2", "child4", "laugh")):
    L = []
    for j in range(k): q = 2 ** (pick(j, 0, -5, 7, -12, 1, -7, 12, -11, 6) / 12) * (1 + r.normal() * .012); T = secs * r.uniform(.85, 1.); x, f = lead(who[j % len(who)], [(u, p * q) for u, p in points], T, r, .015, free=.1); L.append((tear(x, f, .25, r) * shape(len(x), r.uniform(.15, .5), .4), .9 / (1 + j * .25), r.uniform(0, .25) * secs * .3))
    m = say(bend("breath_w", .8, secs, r), "ihauoei", 1.) * 5; L.append((m * shape(len(m), .3, .4), whisper, 0)); return finish(room(tint(mix(*L), MANY()), 1.4, .4, 2800), loud)
@cry("ny.call", 2)
def _(i, r): t = pick(i, 330, 290); return many([(0, t * .7), (.2, t), (.55, t * pick(i, 1.06, .94)), (.8, t), (1, t * .5)], pick(i, 3.2, 3.5), r, 9, -11.5)
@cry("ny.sniff", 2)
def _(i, r): x = bend("breath_w", pick(i, .75, .6), 1.1, r)[::-1] * shape(int(1.1 * SR), .5, .06); return finish(room(tint(mix((x, 1, 0), (say(x, "iau", .9) * 5, .8, .08)), MANY(), .5), .8, .2), -18)
@cry("ny.listen", 2)
def _(i, r): t = pick(i, 180, 210); return many([(0, t), (.5, t * 1.06), (1, t * .94)], 1.8, r, 4, -18, 1.2)
@cry("ny.heave", 2)
def _(i, r): t = pick(i, 240, 200); return many([(0, t * .6), (.4, t), (1, t * .6)], .9, r, 4, -15, .6, ("cow_torn2", "child4", "pig_fight", "laugh4"))
def main(out=HERE / "out/voices", only=""):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); from throat import one; rows = {}
    for n, (fn, i) in CRY.items():
        if only and not n.startswith(only): continue
        x = fn(i, np.random.default_rng(zlib.crc32(n.encode()))); wav.write(out / f"{n}.wav", SR, (np.clip(x, -1, 1) * 32767).astype(np.int16)); rows[n] = one(half(x)); rows[n]["peak"] = round(float(np.abs(x).max()), 2); print(n.ljust(11), rows[n], flush=True)
    return rows
def pack(out=HERE / "out/voices"):
    """into the pack: small mono files (the game only places mono in the world), their names, and their lengths for the script that chooses"""
    import subprocess, math; R = HERE.parents[1]; D = R / "QoL_RP/sounds/qol/boss"; D.mkdir(parents=True, exist_ok=True); [p.unlink() for p in D.glob("*.ogg")]; J = R / "QoL_RP/sounds/sound_definitions.json"; end = "\n" * J.read_text().endswith("\n"); q = json.loads(J.read_text()); S = q["sound_definitions"]; [S.pop(k) for k in [k for k in S if k.startswith("qol.boss.")]]; L = {}
    for n in sorted(CRY):
        w = Path(out) / f"{n}.wav"; k = n.replace(".", "_"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(w), "-ac", "1", "-c:a", "libvorbis", "-q:a", "3", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags", "+bitexact", str(D / f"{k}.ogg")], check=True); far = re.search(r"roar|wail|scream|death|call", n); S["qol.boss." + n] = {"category": "hostile", "min_distance": 10.0 if far else 6.0, "max_distance": 72.0 if far else 44.0, "sounds": [{"name": f"sounds/qol/boss/{k}", "volume": 1.0}]}
        s, x = wav.read(w); L.setdefault(n.rstrip("0123456789"), []).append(math.ceil(len(x) / s * 20))
    J.write_text(json.dumps(q, indent=2, ensure_ascii=False) + end); (R / "QoL_BP/scripts/voice_data.js").write_text("// GENERATED by tools/sound/cries.py: how many cries of each kind there are (qol.boss.<kind><1..n>), and how long each is, in ticks\nexport const CRIES = " + json.dumps(L, separators=(",", ":")) + ";\n"); print(len(CRY), "cries", round(sum(p.stat().st_size for p in D.glob("*.ogg")) / 2 ** 20, 2), "MB")
if __name__ == "__main__": pack() if sys.argv[1:] == ["pack"] else main(*sys.argv[1:])
