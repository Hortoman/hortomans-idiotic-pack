"""Humbaba phase 1, the binding, on a skeleton that can be asked for things (../../ik). Design: G of ../phase1/model.py, his pick of 2026-12-30.
Paint: the brushes of ../phase1/body.py with Alfaromega's on top (../../baryonyx/polished): domed skin, folds with a lit edge, cords and their hollows, round bone ends, warm and cold patches."""
import sys, math
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; [sys.path.insert(0, str(p)) for p in (HERE.parents[1] / "ik", HERE.parent / "phase1")]
from body import smooth, shade, over, bump, wrap, along_noise, mat, SKIN_, GUT_, MEAT, BONE_, HORN_, GOLD_, STEEL_, GRIP_, metal, hexs, put, NOT
from types import SimpleNamespace as NS
from mesh import Body, unit as nrm
from ik import *
# ---- Alfaromega's brushes, for skin that is not scaly
def lattice(c, s): return np.mod(np.sin(c[..., 0] * 127.1 + c[..., 1] * 311.7 + c[..., 2] * 74.7 + s * 53.3) * 43758.5453, 1)
def domes(P, k, up=(0, 1, -.3), seed=0):
    """skin as low domes: tone of each, the side that takes light, a soft seam"""
    P = P / k + seed; base = np.floor(P); f1 = np.full(P.shape[:-1], 9.0); f2 = f1.copy(); tone = f1 * 0; hi = f1 * 0; up = unit(np.array(up, float))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for l in (-1, 0, 1):
                c = base + (i, j, l); q = P - c - .15 - .7 * np.stack([lattice(c, s) for s in (1, 2, 3)], -1); d = np.linalg.norm(q, axis=-1); near = d < f1; f2 = np.where(near, f1, np.minimum(f2, d)); tone = np.where(near, lattice(c, 4), tone); hi = np.where(near, q @ up, hi); f1 = np.where(near, d, f1)
    return tone - .5, np.clip(hi, -.6, .6), np.clip((f2 - f1) / .2, 0, 1)
def kind(k):
    def d(g):
        def f(*a, **w): m = g(*a, **w); m.kind = k; return m
        return f
    return d
@kind("skin")
def hide(form=None, tone=.6, soot=None, grain=.95, rough=1.0, cords=(), knobs=(), joints=(), sores=0, rays=0, blood=0., res=3.2):
    """cords: (angle, from, to) tendons standing out; knobs: (v, angle, radius) bone ends under the skin; joints: v where it folds; rays: bones side by side, for the back of a hand"""
    def f(q):
        to, hi, se = domes(q.P, grain, seed=3); cloud = smooth(q.P, 6, 3) - .5; streak = along_noise(q, 1.3, 5, 1) - .5; t = tone + .26 * cloud + .09 * streak + rough * (.05 * to + .10 * hi) + .06 * q.N[..., 1]; gain = np.ones(t.shape); a_ = np.abs(q.th)
        if form is not None: t = t + form(q)
        for a, v0, v1 in cords:                                # a cord, and the hollow on each side of it
            x = wrap(q.th - a - .12 * np.sin(q.v * 5)); w = np.clip((q.v - v0) / .14, 0, 1) * np.clip((v1 - q.v) / .14, 0, 1); gain = gain * (1 + w * (.34 * bump(x, 0, .17) - .34 * bump(np.abs(x), .42, .16)))
        for v, a, r in knobs:
            d = np.hypot((q.v - v) * q.L, wrap(q.th - a) * q.W / 2) / r; gain = gain * (1 + .30 * np.exp(-(d / .7) ** 2) - .34 * np.exp(-((d - 1.2) / .25) ** 2))
        if rays: w = np.clip(q.v * 3 - .3, 0, 1) * (np.cos(q.th) > .15); x = q.l[..., 0] / (q.W / 2) * rays / 2; gain = gain * (1 + w * (.24 * np.cos(x * 2 * np.pi) - .06))
        for v in joints: w = np.exp(-((q.v - v) * q.L / 1.5) ** 2); m = np.mod((q.s + .35 * np.sin(q.th * 2 + 1)) / .78, 1); gain = gain * np.where(m < .26, 1 - .42 * w, np.where(m < .52, 1 + .20 * w, 1))
        wr = np.mod(q.s * .55 + 2.2 * smooth(q.P, 3, 17) + .3 * np.sin(q.th), 1); gain = gain * np.where(wr < .10, .84, np.where(wr < .22, 1.07, 1))              # long loose folds
        c = shade(SKIN_, t) * gain[..., None] * (1 - .15 * rough * (1 - se))[..., None]; warm = np.clip((smooth(q.P, 7, 31) - .45) / .3, 0, 1)[..., None]; c = c * (np.array((.95, .97, 1.03)) * (1 - warm) + np.array((1.13, 1.0, .82)) * warm)
        c = over(c, (92, 56, 76), (smooth(q.P, 5, 33) - .6) * 2.6); vein = np.abs(smooth(q.P, 4.6, 4) - .5); c = np.where((vein < .017)[..., None], c * np.array((.72, .80, .88)), np.where((vein < .032)[..., None], c * 1.07, c))
        if soot is not None: c = over(c, (43, 32, 29), np.clip(soot(q) * (.75 + .5 * smooth(q.P, 2.4, 16)) - .25 * np.clip(hi, 0, 1) - .3 * np.clip(gain - 1, 0, 1), 0, .88))
        if sores: s_ = smooth(q.P, 2.3, 41) - (.88 - .05 * sores); raw = s_ > 0; c = np.where((raw & (s_ < .035))[..., None], c * .55, c); c = put(c, s_ > .035, shade(MEAT, .30 + .7 * (smooth(q.P, .8, 42) - .5)) * np.array((.86, .9, .9))); c = np.where(((s_ < 0) & (s_ > -.03))[..., None], c * 1.14, c)
        g = np.clip((12 - q.P[..., 1]) / 12, 0, 1) * (.3 + .7 * smooth(q.P, 2.4, 6)); c = over(c, (49, 34, 28), g * .75)
        if blood: c = over(c, (94, 11, 13), np.clip((along_noise(q, 1.0, 7, 7) - .70 + .3 * (q.v - .7)) * 7, 0, .85) * blood)
        return c
    return mat(f, res)
FRESH = [False]
@kind("gut")
def bowelpaint(tone, per, R=None, res=4.2):
    """bowels days after death: waxy pale, bile soaked through and run down, green-grey where rot has taken hold, dark marbling along the vessels, black where it has broken. FRESH: the living red of the fourth phase"""
    fresh = FRESH[0]; R = GUT_ if fresh else BILE_
    def f(q):
        P = q.P; x = np.mod(q.s / per, 1); pinch = np.exp(-(np.minimum(x, 1 - x) / .11) ** 2); swell = np.sin(np.pi * x); big, mid = fractal(P, 5.0, 501), fractal(P, 1.8, 511); t = tone - .02 - .34 * pinch + .16 * swell + .20 * q.N[..., 1] + (big - .5) * .50 + (mid - .5) * .24; c = shade(R, t)
        w_ = np.mod(q.s / .62 + .30 * np.sin(q.th * 2 + 1.3) + 1.1 * smooth(P, 1.7, 505), 1); c = c * np.where(w_ < .30, .80, np.where(w_ < .55, 1.07, 1.0))[..., None]                                                    # fine wrinkles round the tube: what tells a gut from a bone
        fold = np.abs(np.sin(q.th * 4 + 2.4 * smooth(P, 1.6, 521))); c = c * (1 - (.30 * np.clip((.35 - fold) * 3, 0, 1) * np.clip(pinch * 1.6 + .15, 0, 1)))[..., None]                                   # the pucker at each narrowing
        if fresh: v = np.abs(smooth(P, 2.6, 23) - .5); c = over(c, (104, 22, 40), (v < .02) * .4); return over(c, (244, 214, 196), np.clip(q.N @ np.array((-.33, .8, -.5)) - .62, 0, 1) * 3 * (smooth(P, .55, 25) > .70) * .7)
        c = c * np.where((fractal(P, 3.8, 525) > .54)[..., None], (1.02, .88, .86), 1.0)                                              # still a little flesh in it
        rot = np.clip((fractal(P, 4.4, 531) - .490) * 9, 0, 1); c = c * (1 - rot[..., None] * .75) + shade(ROT_, t * .85 + (mid - .5) * .6) * rot[..., None] * .75; edge = np.clip(1 - np.abs(rot - .5) / .4, 0, 1); c = over(c, (92, 66, 24), edge * (mid > .46) * .55)      # rot, and the brown ring in front of it
        run = smooth(P * (1, .16, 1), .8, 541) * .6 + smooth(P * (1, .3, 1), 2.2, 547) * .4; b = np.clip((run - .50) * 6 + .8 * pinch - .25, 0, 1); c = over(c, (150, 116, 30), b * .46); c = over(c, (108, 78, 12), np.clip(b * pinch * 1.4 - .3, 0, 1) * .55)                 # bile: strong in every hollow, thin in the runs
        for k, w, a in ((3.0, .020, .62), (1.5, .026, .38)): v = np.abs(fractal(P, k, 551 + int(k * 10), 2) - .5); c = over(c, (62, 58, 40) if k > 2 else (92, 56, 58), np.clip(1 - v / w, 0, 1) * a)                                                              # marbling: the vessels gone dark
        c = over(c, (228, 218, 176), np.clip((smooth(P, 1.0, 561) - .74) * 9, 0, 1) * swell * .55)                                                                                                                  # blisters and lumps of tallow
        full_ = np.clip((smooth(np.stack((q.s / 3.4, 0 * q.s + q.seed * .37, 0 * q.s), -1), 1, 571) - .52) * 5, 0, 1) * np.clip(swell * 1.6 - .4, 0, 1) * np.clip((mid - .36) * 5, 0, 1); c = over(c, (74, 52, 22), full_ * .55)                                                         # what is still inside, dark through the wall
        rip = smooth(P, 2.4, 223) + .20 * (smooth(P, .6, 224) - .5); up = P + np.array((0, 1.5, 0)); rip2 = smooth(up, 2.4, 223) + .20 * (smooth(P * (1, .3, 1), .7, 226) - .5); c = over(c, (74, 30, 16), np.clip((rip - .73) * 24, 0, .9)); leak = np.clip((np.maximum(rip - .75, rip2 - .73)) * 26, 0, 1); c = c * (1 - leak[..., None]) + muckcolour(P, q.N) * leak[..., None]; c = over(c, (9, 7, 4), np.clip((rip - .86) * 34, 0, 1))
        return over(c, (246, 240, 206), np.clip(q.N @ np.array((-.33, .8, -.5)) - .62, 0, 1) * 3 * (smooth(P, .5, 25) > .82) * .7 * (1 - pinch))
    return soiled(mat(f, res), 1.0 if fresh else .80)
def raw(tone=.4):
    def f(q): c = shade(MEAT, tone + (along_noise(q, .5, 8, 31) - .5) * .95 + (smooth(q.P, 3, 32) - .5) * .35); c = over(c, (214, 158, 138), (np.abs(along_noise(q, 1.4, 9, 33) - .5) < .024) * .5); c = over(c, (30, 3, 6), np.clip((smooth(q.P, 2.1, 36) - .56) * 5, 0, .82)); return over(c, (255, 206, 192), np.clip((q.N @ np.array((-.33, .8, -.5)) - .62) * 3, 0, 1) * (smooth(q.P, .6, 34) > .62) * .4)
    return mat(f, 3.6)
def gumpaint(dark=0.): return mat(lambda q: over(shade(hexs("1f0509", "3d0d16", "642028", "8f3c45", "b86a6b"), .52 - dark + (along_noise(q, .7, 2, 63) - .5) * .4 + .2 * np.cos(q.s * 3.4) * (q.N[..., 1] < .5)), (255, 210, 204), (smooth(q.P, .7, 64) > .76) * .5), 3.6)
def goredbone():
    """bone fresh out of the meat: yellow, pitted, cracked along its length, blood dried in every hollow and still running below"""
    def f(q):
        t = .66 + (smooth(q.P, 2.4, 41) - .5) * .4 + (along_noise(q, .7, 7, 42) - .5) * .24 + .10 * q.N[..., 1]; c = shade(BONE_, t); pit = smooth(q.P, .62, 46); c = np.where((pit > .80)[..., None], c * .42, np.where((pit > .72)[..., None], c * .78, c)); cr = np.abs(along_noise(q, 1.5, 9, 47) - .5); c = np.where((cr < .02)[..., None], c * .38, np.where((cr < .042)[..., None], c * 1.10, c))
        wet = np.clip((smooth(q.P, 2.0, 43) - .47) * 4 - .5 * q.N[..., 1], 0, .92); c = over(c, (92, 12, 14), wet * .85); c = over(c, (44, 5, 8), np.clip((smooth(q.P, 1.5, 48) - .62) * 6, 0, .85)); m = smooth(q.P, 1.7, 49) + .12 * (np.abs(q.th) > 1.9) > .74; c = put(c, m, shade(MEAT, .40 + .9 * (along_noise(q, .5, 5, 50) - .5)))
        return over(c, (255, 226, 214), (smooth(q.P, .7, 51) > .80) * wet * .6)
    return mat(f, 4)
def torn(tone, holes):
    """muscle ripped off: long fibres, pale sinew, and the end gone to threads"""
    def f(q):
        fib = along_noise(q, .42, 8, 71); c = shade(MEAT, tone + (fib - .5) * 1.0 + (smooth(q.P, 2.2, 72) - .5) * .3); c = over(c, (226, 184, 160), (np.abs(along_noise(q, 1.0, 9, 73) - .5) < .035) * .7); c = over(c, (38, 4, 7), np.clip((smooth(q.P, 1.6, 74) - .6) * 5, 0, .8)); c = over(c, (255, 220, 208), (smooth(q.P, .55, 75) > .84) * .35); return put(c, along_noise(q, .55, 6, 76) < holes * np.clip((q.v - .42) * 2.6, 0, 1.6) + .02, NOT)
    return mat(f, 4.4)
def soiled(m, k): m.soil = k; return m
def shred(holes): return mat(lambda q: put(shade(MEAT, .34 + .8 * (smooth(np.stack((q.th * 2.4, q.s * .3, 0 * q.s + q.seed), -1), 1, 77) - .5) + .2 * q.v), smooth(np.stack((q.th * 3.2, q.s * .4, 0 * q.s + q.seed), -1), 1, 78) < holes * (.4 + 1.1 * q.v), NOT), 5)
def ivory(): return mat(lambda q: over(shade(hexs("3a2a18", "6e5330", "a58450", "cfb27a", "e9d6a6", "f6ecca"), .16 + .85 * np.clip(q.v * 1.35, 0, 1) + (along_noise(q, .45, 6, 61) - .5) * .35 + .1 * np.cos(q.th * 2)), (70, 14, 14), np.clip(.80 - q.v * 2.2 + .4 * (smooth(q.P, .7, 62) - .5), 0, .9)), 4)
def nail(sheath=.22):
    """a claw as he paints them: skin folded over the root, a dark core with growth lines, a groove down each side, a worn pale point"""
    def f(q):
        long_ = along_noise(q, .5, 7, 9) - .5; n = smooth(q.P, .8, 5) - .5; c = shade(HORN_, .10 + .62 * q.v ** 1.5 + .3 * long_ + .12 * (np.abs(q.th) < .6)); c = np.where((np.abs(np.abs(q.th) - 1.5) < .28)[..., None], c * .66, c); c = np.where((np.mod(q.s / .9 + .1 * np.cos(q.th), 1) < .16)[..., None] & (q.v < .65)[..., None], c * .8, c)
        c = put(c, q.v > .88 + .1 * n, shade(HORN_, .95 + .2 * long_)); m = np.mod(q.s / .5, 1); sk = shade(SKIN_, .34 + .2 * np.sin(m * 3.14)) * np.where(m < .25, .6, 1)[..., None]; return np.where((np.abs(q.v - sheath) < .04)[..., None], c * .4, put(c, q.v < sheath + .08 * n, sk))
    return mat(f, 4)
def hornpaint():
    def f(q):
        x = np.mod(q.s / 1.55, 1); rid = np.clip((.80 - q.v) / .2, 0, 1); t = .40 + rid * np.where(x < .24, -.28, np.where(x < .62, .20, .02)) + (along_noise(q, .5, 6, 52) - .5) * .34 + .34 * np.clip((q.v - .55) / .45, 0, 1); c = shade(HORN_, t); crack = np.abs(along_noise(q, 1.2, 10, 53) - .5) < .02; return np.where(crack[..., None], c * .6, c)
    return mat(f, 3.4)
def eyepaint(C, r, axes, blind=False):
    def f(q):
        l = (q.P - C) @ axes / r; x, y = l[..., 0], l[..., 1]; m = np.hypot(x, y); a = np.arctan2(y, x); c = shade(hexs("4a0f08", "a04a12", "e09a1c", "f4cf4a", "e6d07c"), 1.08 - .95 * np.clip(m / .96, 0, 1) ** 1.9 + (smooth(q.P, .55, 301) - .5) * .4)
        for k_, w_ in ((4.5, .13), (7.5, .09)): c = over(c, (122, 12, 10), (np.abs(np.sin(a * k_ + 3.5 * m + 2 * smooth(q.P, .8, 303))) < w_) * (m > .42) * .85)
        c = over(c, (52, 26, 10), np.clip(1 - np.abs(m - .43) / .07, 0, 1) * .8); pup = np.maximum(np.abs(x) * (1.5 if blind else 1.7), np.abs(y) * .85) < (.30 if blind else .31); c = put(c, pup, np.array((96, 92, 84.) if blind else (4, 1, 1.)))
        if blind: c = over(c, (150, 148, 132), np.clip(1.0 - m * 1.2, 0, 1) * .75)
        return put(c, np.hypot(x + .34, y - .44) < .07, np.array((226, 206, 170.)))
    return mat(f, 8, True)
black = lambda: mat(lambda q: shade(hexs("060203", "120507", "24080c"), .4 + (smooth(q.P, 1.5, 65) - .5)), 2, True)
def flayed(tone=.46, ribs=False, prime=False):
    """skin off: long fibres, white sheaths between the bellies of the muscle, dark in the clefts. prime: whole and strong, tendons at both ends, veins that stand out"""
    def f(q):
        fib = along_noise(q, .55, 9, 401); cl = np.abs(np.sin(q.th * (2.5 if prime else 3.5) + .8 * np.sin(q.v * 5) + 1.6 * smooth(q.P, 5, 403))); c = shade(MEAT, tone + (fib - .5) * .75 + (smooth(q.P, 3.2, 405) - .5) * .35 + .12 * q.N[..., 1]); c = over(c, (26, 3, 6), np.clip((.20 - cl) * 5, 0, .85)); c = over(c, (206, 168, 146), np.clip(1 - np.abs(cl - .27) / .05, 0, 1) * (smooth(q.P, 1.8, 407) > .5) * (.34 if prime else .55))
        if ribs: a = np.abs(q.th); x = np.mod((q.s + 2.4 * np.cos(q.th)) / 2.25, 1); w = (a > .25) * (a < 2.7) * (q.v > .34) * (q.v < .63) * (x > .52); c = put(c, w > 0, shade(BONE_, .62 + (smooth(q.P, .9, 409) - .5) * .6 - .25 * (x < .60))); c = over(c, (92, 12, 12), w * np.clip((smooth(q.P, 1.6, 411) - .5) * 5, 0, .8))
        if prime: e = np.clip(np.maximum(.10 - q.v, q.v - .90) * 9, 0, 1); c = over(c, (214, 182, 154), e * (fib > .56) * .5); v = np.abs(smooth(q.P, 3.4, 413) - .5); c = over(c, (62, 10, 34), np.clip(1 - v / .022, 0, 1) * .8); c = over(c, (196, 62, 54), np.clip(1 - np.abs(v - .034) / .014, 0, 1) * .5)
        return over(c, (250, 206, 184), np.clip((q.N @ np.array((-.33, .8, -.5)) - .5) * 3, 0, 1) * (smooth(q.P, .6, 415) > .80) * .4)
    return soiled(mat(f, 3.4), .55 if prime else .9)
def dark(): return mat(lambda q: over(shade(hexs("05030a", "0b0716", "170d2c", "2a1650"), .30 + (fractal(q.P * (1, .35, 1), 2.4, 421) - .5) * 1.5), (74, 40, 130), (np.abs(along_noise(q, 1.1, 8, 423) - .5) < .02) * .6), 2.6, True)
def energy(): return mat(lambda q: put(shade(hexs("2b0f5c", "5a2bb0", "8b52e6", "c39cff", "f3eaff"), .50 + (fractal(q.P, 1.6, 431) - .5) * 1.7 + .25 * np.cos(q.th) ** 2), smooth(q.P, 1.1, 433) < .10 + .32 * np.clip(q.v - .55, 0, 1), NOT), 4, True)
LIVE_ = hexs("180306", "3c080d", "691317", "93221f", "b83e30", "e08a70"); SINEW_ = hexs("5a2a22", "9c6650", "cfa386", "ecd3b6", "f8ead2")
@kind("skin")
def living(tone=.5):
    """muscle that is alive and fed: full bellies parted by dark clefts, fibres that run into pale tendons at both ends, veins on top, wet"""
    def f(q):
        P = q.P; fib, fine = along_noise(q, .42, 9, 401) - .5, along_noise(q, .2, 5, 402) - .5; x = np.abs(np.sin(q.th * 2 + .5 * np.sin(q.v * 4) + 1.1 * (smooth(P, 6, 403) - .5))); t = tone - .05 + .52 * (np.sqrt(x) - .72) + .34 * fib + .16 * fine + .5 * (smooth(P, 5.5, 405) - .5) * .5 + .17 * q.N[..., 1]; c = shade(LIVE_, t); c = over(c, (22, 3, 6), np.clip((.15 - x) * 7, 0, .85)); c = over(c, (222, 176, 150), np.clip(1 - np.abs(x - .21) / .045, 0, 1) * .38)
        e = np.clip(np.maximum(.15 - q.v, q.v - .85) * 9 + fib * 1.3, 0, 1); c = c * (1 - .72 * e[..., None]) + shade(SINEW_, .52 + .7 * fib + .12 * q.N[..., 1]) * .72 * e[..., None]                                                         # the tendon: fibres go pale one by one
        v = np.abs(smooth(P * (1, .55, 1), 3.6, 413) - .5); c = over(c, (66, 14, 44), np.clip(1 - v / .020, 0, 1) * .8); c = over(c, (214, 84, 72), np.clip(1 - np.abs(v - .032) / .012, 0, 1) * .55); wet = np.clip((q.N @ np.array((-.33, .8, -.5)) - .42) * 2.4, 0, 1)
        return over(c, (255, 214, 196), wet * np.clip((along_noise(q, .5, 4, 415) - .60) * 6, 0, 1) * .62)
    return soiled(mat(f, 3.6), .5)
def sinew(tone=.55):
    """a joint of the living: smooth pale cord and capsule over a round bone, a little blood shining through"""
    def f(q): fib = along_noise(q, .4, 8, 421) - .5; c = shade(SINEW_, tone - .08 + .6 * fib + .14 * q.N[..., 1] + .5 * (smooth(q.P, 2.6, 423) - .5)); c = over(c, (168, 44, 38), np.clip((smooth(q.P, 2.2, 425) - .44) * 2.4, 0, 1) * .60); c = c * np.where(np.abs(fib) < .03, .62, 1)[..., None]; return over(c, (255, 244, 230), np.clip((q.N @ np.array((-.33, .8, -.5)) - .55) * 3, 0, 1) * (smooth(q.P, .8, 427) > .62) * .5)
    return soiled(mat(f, 3.6), .25)
def skinned():
    """what the knife showed: red meat under a torn white sheath, lumps of yellow fat, bruises going blue"""
    base = flayed(.44)
    def f(q):
        c = base(q); P = q.P; fascia = np.clip((fractal(P * (1, .6, 1), 3.4, 441) - .535) * 14, 0, 1); web = np.abs(smooth(P, 1.1, 443) - .5) < .10; c = over(c, (206, 176, 160), fascia * np.where(web, .30, .62)); fat = fractal(P, 2.3, 445); lump = smooth(P, .62, 447); c = np.where((fat > .60)[..., None], shade(hexs("6a4214", "a87a2c", "d0a850", "e8cf86"), .45 + .9 * (lump - .5) + .2 * q.N[..., 1]), np.where((fat > .575)[..., None], c * .55, c)); return over(c, (58, 22, 60), np.clip((smooth(P, 4.4, 449) - .62) * 5, 0, .6))
    return soiled(mat(f, 3.6), .85)
def ragpaint(hole):
    """his own skin, cut loose and hanging: grey outside, red where it folds, the edge gone to threads"""
    def f(q): c = shade(SKIN_, .40 + (fractal(q.P, 2.0, 451) - .5) * 1.3 + .10 * np.sin(q.s * 2.2)); c = over(c, (112, 14, 14), np.clip((fractal(q.P * (1, .4, 1), 1.8, 453) - .40) * 6, 0, .85)); return put(c, along_noise(q, .5, 5, 455) < hole * (.25 + .95 * q.v), NOT)
    return soiled(mat(f, 4), .8)
def deadbone():
    """the third phase: bone long dead and broken. Grey-yellow, flaked, split; the splits are black, for something lives in them"""
    base = oldbone(.60, 1.1, 0, 4)
    def f(q):
        c = base(q); P = q.P; cr = np.abs(along_noise(q, 1.9, 7, 751) - .5); cx = np.abs(smooth(P, 2.7, 753) - .5); big = smooth(P, 4, 755) > .42; c = np.where(((cr < .030) & big)[..., None], np.array((9, 5, 16.)), np.where(((cr < .058) & big)[..., None], c * 1.16, c)); c = np.where((cx < .013)[..., None], np.array((14, 8, 20.)), np.where((cx < .034)[..., None], c * .74, c))
        return over(c, (74, 24, 16), np.clip((smooth(P * (1, .4, 1), 1.9, 757) - .60) * 5, 0, .62))
    return mat(f, 4)
# ---- filth, the way Half-Life and Postal 2 got theirs: a photograph is uneven at every size at once, so the paint must be too; dirt is multiplied into the hollows, faint stains lie over one another, contrast goes up, and few colours are left at the end
GUT_ = hexs("1a060a", "46131a", "7e2c31", "ad4f49", "cd7f6e", "eab8a0")
BILE_ = hexs("24170f", "574322", "8c7644", "ab9a62", "c4b880", "d4ca9e"); ROT_ = hexs("14170f", "2f3524", "525a3c", "767d56", "999d74", "b9bb93")      # waxy yellow; grey-green
def fractal(P, k, seed, n=4): return sum(smooth(P, k / 2.1 ** i, seed + 7 * i) * .56 ** i for i in range(n)) / sum(.56 ** i for i in range(n))
def overlay(c, g, a):
    """light lightens, dark darkens, middle grey does nothing"""
    x = np.clip(c, 0, 255) / 255; g = np.clip(g, 0, 1)[..., None]; return 255 * (x * (1 - a) + a * np.where(x < .5, 2 * x * g, 1 - 2 * (1 - x) * (1 - g)))
MUCK_ = hexs("0e0704", "21110a", "381f10", "512f18", "6b4322", "845a32")
def muckcolour(P, N, lift=0.):
    """what was inside the bowels: brown, lumpy, never one tone, with paler bits in it and a greasy shine"""
    lump, fine = fractal(P, 1.5, 601), smooth(P, .5, 611); c = shade(MUCK_, .44 + lift + (lump - .5) * 1.5 + (fine - .5) * .16 + .10 * N[..., 1]); c = over(c, (122, 92, 44), np.clip((smooth(P, .7, 621) - .87) * 14, 0, 1) * .7); c = over(c, (34, 28, 14), np.clip((fractal(P, 2.6, 631) - .56) * 7, 0, 1) * .6); return over(c, (176, 146, 108), np.clip(N @ np.array((-.33, .8, -.5)) - .5, 0, 1) * 3 * (smooth(P * (1.6, .7, 1.6), .7, 641) > .80) * .55)
def reach(P, spots, below=.45): return sum(np.maximum(0, 1 - np.linalg.norm((P - s_) * np.stack((np.ones(P.shape[:-1]), np.where(P[..., 1] < s_[1], below, 1.5), np.ones(P.shape[:-1])), -1), axis=-1) / r) * a for s_, r, a in spots)
def filth(spots, muck=()):
    """spots: (where, how far, how much) blood comes from; it also runs down from there"""
    def f(c, q, o, eye, soil):
        P = q.P; big, fine = fractal(P, 5.2, 201), fractal(P, 1.7, 231); run = smooth(P * (1, .13, 1), .62, 251) * .7 + smooth(P * (1, .10, 1), 1.5, 257) * .3
        if eye: return c * 1.08 * (1 - .55 * np.clip(o * 1.1 + (fine - .5), 0, 1))[..., None]
        c = overlay(c, .5 + (fine - .5) * 1.9 + (big - .5) * 1.3, .58)
        dirt = np.clip(o * 1.05 + (big - .47) * 2.6 + (run - .5) * .9 - .10, 0, 1) * (.55 + .9 * fine); c = c * (1 - np.clip(dirt, 0, 1)[..., None] * np.array((.50, .57, .66)))                 # brown, and into the hollows first
        rot = np.clip((fractal(P, 6.5, 271) - .56) * 7, 0, 1) * .5; g = c.mean(-1, keepdims=True); c = c * (1 - rot[..., None]) + g * np.array((.92, 1.0, .62)) * rot[..., None]                 # patches gone off, greenish
        c = over(c, (12, 9, 8), np.clip((smooth(P, .55, 281) - .88) * 16, 0, 1) * (big > .47) * .8)                                                                                       # specks
        w = sum(np.maximum(0, 1 - np.linalg.norm((P - s_) * np.stack((np.ones(P.shape[:-1]), np.where(P[..., 1] < s_[1], .45, 1.3), np.ones(P.shape[:-1])), -1), axis=-1) / r) * a for s_, r, a in spots); b = np.clip(w, 0, 1.1); b = b * soil; wet = b * .92 + (run - .5) * 1.9 + (fine - .5) * .9 - .47                 # near a wound all of it, further off only the runs
        a = np.clip(wet * 5, 0, 1); dry = np.clip(1 - np.abs(wet - .03) / .06, 0, 1) * (b > .03); c = c * (1 - a[..., None] * .80) + a[..., None] * (np.where((big > .52)[..., None], np.array((104, 10, 9.)), np.array((66, 17, 11.))) * (.35 + 1.0 * fine)[..., None]); c = over(c, (30, 7, 5), dry * .75); c = over(c, (22, 2, 4), np.clip((wet - .42) * 3, 0, .75))      # red where it is fresh, a dry brown rim, black where it clots
        dots = smooth(P, .8, 291) > .93 - .08 * np.clip(b, 0, 1); c = np.where((dots & (b > .04))[..., None], np.array((74, 8, 7.)), c)
        if muck:                                                                               # over the blood in the hollows, under it on what stands out
            m = np.clip(reach(P, muck, .34), 0, 1.15) * min(1, .35 + soil); r2 = smooth(P * (1, .12, 1), .75, 651) * .65 + smooth(P * (1, .10, 1), 1.9, 657) * .35; k = m * .95 + (r2 - .5) * 2.3 + (fractal(P, 1.9, 661) - .5) * 1.3 + .45 * (o - .4) - .64; a2 = np.clip(k * 6, 0, 1) * (m > .02) * np.where(a > .6, .62, 1.0); c = c * (1 - a2[..., None] * .93) + muckcolour(P, q.N) * a2[..., None] * .93; c = over(c, (70, 52, 18), np.clip(1 - np.abs(k + .03) / .05, 0, 1) * (m > .04) * .55)                    # with the stain it leaves round itself
        glint = np.clip((q.N @ np.array((-.33, .8, -.5)) - .45) * 3, 0, 1) * (smooth(P, .5, 295) > .80) * np.clip(a, 0, 1); return over(c, (232, 188, 160), glint * .7)                       # a hard flash, orange, as in a cheap photograph
    return f
TAR_ = hexs("030207", "08050f", "110a1c", "20133a", "4a2f80")
def tarred(base, spots):
    """over the filth: the shadow, thick as tar. It comes out of the hollows and the splits, creeps outward in fingers and hangs"""
    def f(c, q, o, eye, soil):
        c = base(c, q, o, eye, soil)
        if eye: return c
        P = q.P; w = np.clip(reach(P, spots, .40), 0, 1.2); big = fractal(P, 3.8, 801); run = smooth(P * (1, .14, 1), .8, 803) * .65 + smooth(P * (1, .11, 1), 1.9, 805) * .35; vein = np.clip(1 - np.abs(smooth(P, 2.3, 807) - .5) / .045, 0, 1); k = .95 * w + (o - .42) * 1.25 + (big - .5) * 1.7 + (run - .5) * 1.5 * (.3 + w) + .42 * vein * np.clip(w + o, 0, 1) - .56; a = np.clip(k * 9, 0, 1); halo = np.clip(1 - np.abs(k + .05) / .10, 0, 1) * (1 - a)
        c = over(c, (48, 30, 60), halo * .60); t = .26 + (smooth(P * (1, .4, 1), 1.0, 809) - .5) * .9 + .12 * q.N[..., 1]; tar = shade(TAR_, t); tar = over(tar, (150, 138, 186), np.clip((q.N @ np.array((-.33, .8, -.5)) - .45) * 3, 0, 1) * (smooth(P * (1.5, .7, 1.5), .7, 811) > .74) * .75); tar = over(tar, (104, 62, 190), np.clip(1 - np.abs(k - .05) / .035, 0, 1) * .45); return c * (1 - a[..., None]) + tar * a[..., None]
    return f
def clean(spots):
    """the fourth: no dirt. Depth in the hollows, and blood only where he has used mouth and hands"""
    bloody = filth(spots)
    def f(c, q, o, eye, soil):
        if eye: return c * 1.08
        P = q.P; g = c * (1 - np.clip(o * 1.25 - .10, 0, 1)[..., None] * np.array((.66, .76, .72))); g = overlay(g, .5 + (fractal(P, 4.6, 821) - .5) * 1.5 + (fractal(P, 1.5, 823) - .5) * .9, .58); w = np.clip(reach(P, spots, .5) * 1.3 - .25, 0, 1)[..., None] * min(1, .4 + soil); return g * (1 - w) + bloody(c, q, o, eye, soil) * w
    return f
# ---- shape
WARP = np.array([1.0])
def wrong(p):
    if not WARP[0]: return np.array(p, float)
    x, y, z = p; up = max(0, y - 25); x += 3.4 * math.sin(up / 7.2) - .6 * min(up, 4) * .3; a = math.radians(max(-6, min(30, (y - 30) * 2.2))); x, z = x * math.cos(a) + (z - 4) * math.sin(a), 4 - x * math.sin(a) + (z - 4) * math.cos(a); return np.array((x, y - p[0] * .3 * min(1, max(0, (y - 34) / 6)), z))
TILT = rz(27) @ ry(-14) @ rx(8); H = np.array((3.0, 38.5, -15.0)); Z_ = 1.12; OPEN = rx(-13); HINGE = np.array((0, -1.6, -.4)); HS = 1.36
CROOKED = (TILT.copy(), H.copy())
def stance(phase):
    """1 to 3: wrung, head cocked. 4: straight and even"""
    TILT[:], H[:] = (rx(3), (0, 46.5, -16.5)) if phase == 4 else CROOKED; WARP[0] = phase != 4
def h(*p): return H + TILT @ (np.array(p, float) * Z_)
def jw(*p): return h(*(HINGE + OPEN @ (np.array(p, float) - HINGE)))
def curve(pts, n):
    P = np.array(pts, float)
    if len(P) < 3: return np.array([P[0] + (P[-1] - P[0]) * t for t in np.linspace(0, 1, n)])
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T = np.empty_like(P); T[1:-1] = (P[2:] - P[:-2]) / (a[2:] - a[:-2])[:, None]; T[0], T[-1] = (P[1] - P[0]) / a[1], (P[-1] - P[-2]) / (a[-1] - a[-2])
    q = np.linspace(0, a[-1], 400); i = np.clip(np.searchsorted(a, q, "right") - 1, 0, len(P) - 2); g = (a[i + 1] - a[i])[:, None]; u = (q - a[i])[:, None] / g; C = (2 * u ** 3 - 3 * u ** 2 + 1) * P[i] + (u ** 3 - 2 * u ** 2 + u) * g * T[i] + (-2 * u ** 3 + 3 * u ** 2) * P[i + 1] + (u ** 3 - u ** 2) * g * T[i + 1]
    b = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.linspace(0, b[-1], n); return np.stack([np.interp(t, b, C[:, k]) for k in range(3)], 1)
LEAN = True
LONG = ("upper", "mid", "fore", "thigh", "shin", "meta")
class Flesh(Body):
    """the same calls for every phase; what each phase makes of them is decided here"""
    def __init__(s, phase): super().__init__(hi=(52, 92, 44)); s.phase = phase; s.mute = phase == 0          # mute: phase 0 takes the skeleton of the others and none of their flesh
    def face(s, *a, **k): return None if s.mute else Body.face(s, *a, **k)
    def lean(s, bone, pts, W, paint, D=None, sides=6, F=(0, 0, -1), dome=(0, 0), **k):
        """every limb goes through here: two sides less and two rings out of three. What makes it round is the paint, which still knows the true curve. LEAN = False gives the heavy body back"""
        if LEAN and not bone.startswith("eye") and not (bone == "head" and getattr(paint, "kind", "") == "gut"):
            n = {4: 4 if k.get("turn") else 3, 5: 4, 6: 5, 7: 5, 8: 6, 9: 6, 10: 7}.get(sides, sides); g = math.sqrt(math.cos(math.pi / sides) / math.cos(math.pi / n)); W = np.array(W, float) * g if not np.isscalar(W) else W * g; D = None if D is None else np.array(D, float) * g if not np.isscalar(D) else D * g; sides = n
            if (bone[0] == "f" and len(bone) == 4 and bone[1].isdigit() or bone[:2] in ("ta", "tb", "tc")) and len(pts) == 4 and dome[0] == .9: pts = [pts[0], pts[2], pts[3]]; W, D = (x if x is None or np.isscalar(x) else np.array(x)[[0, 2, 3]] * (1.09, .85, 1.04) for x in (W, D))
            if k.get("smooth"): k["smooth"] = max(3, round(k["smooth"] * .55))
            if k.get("cap", 1) == 2: k["cap"] = 1
            if bone[0] in "ft" and bone[2:3] in ("a", "b") and len(bone) == 4 or bone[:2] in ("ta", "tb"): dome = (dome[0], 0)                    # the next joint covers this end
            if sides < 5: dome = tuple(0 if d < .75 else d for d in dome)
        return Body.loft(s, bone, pts, W, paint, D, sides, F, dome, **k)
    def gone(s, b): return s.phase == 3 and (b in ("midL", "foreL", "handL", "shinR", "metaR", "footR", "heelR") or (b[0] in "ft" and b[-1] == "L" and b[1:-1].rstrip("abc").isdigit()) or b in ("taL", "tbL", "tcL"))
    def loft(s, bone, pts, W, paint, D=None, sides=6, F=(0, 0, -1), dome=(0, 0), **k):
        if s.mute: return
        go = s.lean; ph, kd, base = s.phase, getattr(paint, "kind", ""), bone[:-1] if bone[-1] in "RL" else bone; ar = lambda x, f: None if x is None else np.array(x, float) * f
        if ph == 1 or not kd and not s.gone(bone): return go(bone, pts, W, paint, D, sides, F, dome, **k)
        if s.gone(bone): return
        limb = base in LONG or base in ("hand", "foot") or base[0] in "ft" and base not in ("foot", "fore")
        if kd == "gut":
            if ph == 4: return go(bone, pts, ar(W, 1.12), paint, ar(D, 1.12), sides, F, dome, **k) if not limb else None
            if limb or base in ("clav", "thigh") or ph == 3 and not base.startswith("gut"): return
            return go(bone, pts, W, paint, D, sides, F, dome, **k)
        P = np.array(pts, float); W = np.full(len(P), W, float) if np.isscalar(W) else np.array(W, float); D = W.copy() if D is None else np.array(D, float); core = base in LONG and k.get("smooth", 0) >= 5
        if ph == 4:
            f = {"upper": 1.75, "fore": 1.85, "thigh": 1.75, "shin": 1.65, "meta": 1.5, "hand": 1.22, "foot": 1.3}.get(base, 1.0 if not limb else 1.18); return go(bone, P, W * f, hide_ if base in ("foot",) or limb and base not in LONG and base != "hand" else living(.52), D * f, max(sides, 7) if core else sides, F, dome, **k)
        gore = soiled(deadbone() if ph == 3 else goredbone(), .5)
        if limb:
            f = .52 if base in LONG else .60 if base == "hand" else .74 if base == "foot" else .66
            if s.phase == 3 and base in ("upper", "thigh") and (bone in ("upperL", "thighR")) and core: P, W, D = curve(P, 9)[:5], np.interp(range(5), range(5), (W[0], W[0], W[1] * .9, W[1] * .7, .3)), np.interp(range(5), range(5), (W[0], W[0], W[1] * .9, W[1] * .7, .2)); F = np.array(F, float)[0] if np.ndim(F) == 2 else F
            elif s.phase == 3 and (bone in ("upperL", "thighR")): return
            if core:
                k = {**k, "form": lambda v, th: 1 + .62 * (bump(v, .02, .09) + bump(v, .98, .09)) + .10 * bump(abs(th), 1.6, .4) * bump(v, .06, .08)}
                if base in ("fore", "shin") and len(P) > 3:                                            # two bones side by side, as in any forearm
                    ax = unit(P[-1] - P[0]); o = unit(np.cross(ax, V(*np.array(F, float).reshape(-1, 3)[0]))); t = np.linspace(-1, 1, len(P))[:, None]; go(bone, P + o * (.62 + .25 * (1 - t ** 2)), W * f * .72, gore, D * f * .72, 6, F, dome, **k); r = go(bone, P - o * (.72 + .35 * (1 - t ** 2)), W * f * .5, gore, D * f * .5, 5, F, dome, **k)
                else: r = go(bone, P, W * f, gore, D * f, sides, F, dome, **k)
                if ph == 2 or bone == "upperR": o = unit(V(math.sin(P[0] @ (3., 1., 2.)), .4, math.cos(P[0] @ (1., 2., 3.)))); Q = curve(P, 9); m = np.linspace(0, 1, 5); go(bone, [Q[i] + o * (.75 + .3 * math.sin(i)) for i in ((0, 1, 2, 4, 5) if ph == 2 else (0, 1, 2, 3, 4))], [1.7, 2.5, 2.1, 1.3, .3], torn(.44, .34), [.9, 1.3, 1.1, .7, .2], 5, F, (1, 0), smooth=5); r = go(bone, [Q[i] - o * .9 for i in (8, 7, 6, 5)], [1.4, 1.6, 1.1, .2], torn(.40, .36), [.8, .9, .6, .2], 5, F, (1, 0), smooth=4) if ph == 2 else r                 # what the knife left
                return r
            return go(bone, P, W * f, gore, D * f, sides, F, dome, **k)
        if ph == 3: return                                                                            # the trunk of the third is built bone by bone, below
        if base == "spine": return go(bone, P, W * .42, gore, D * .55, 7, F, dome, **{**k, "form": lambda v, th: 1 + .30 * math.sin(v * 70)}) if len(P) > 4 else go(bone, P, W, gore, D, sides, F, dome, **k)
        if base == "chest" and len(P) == 10: dome = (.5, 0)
        if base == "hips" and len(P) == 6: W, D, dome = W * .86, D * .78, (1, .6)
        return go(bone, P, W * .92, flayed(.44, ribs=True) if base == "chest" and len(P) == 10 else skinned(), D * .92, sides, F, dome, **k)
def bones_only(S, B, C, W, D, F, arms, legs):
    """the trunk of the third phase: vertebrae, ribs that miss each other, a cracked pelvis"""
    N = len(C); gore = soiled(deadbone(), .5); go = B.loft; names = lambda v: "hips" if v < .24 else "spine" if v < .36 else "chest" if v < .66 else "neck1" if v < .80 else "neck2"
    for k in range(21):
        v = .10 + .86 * k / 20; i = int(v * (N - 1)); u = unit(C[min(N - 1, i + 2)] - C[max(0, i - 2)]); f = unit(F[i] - u * (F[i] @ u)); c = C[i] - f * D[i] * .24; sd = np.cross(u, f); b = names(v); w = 2.7 + .8 * math.sin(math.pi * v); go(b, [c - u * .95, c - u * .5, c + u * .5, c + u * .95], [w * 1.12, w * .82, w * .82, w * 1.12], gore, None, 6, f, solid=False)
        L = 2.2 + 2.6 * math.sin(math.pi * min(1, v * 1.25)); go(b, [c - f * w * .3, c - f * (w * .4 + L * .6) - u * .3, c - f * (w * .4 + L) - u * 1.3], [1.3, .8, .12], gore, [1.7, 1.2, .15], 4, u, solid=False)
        if v < .68: [go(b, [c, c + sd * e * w * .9 + u * .2, c + sd * e * w * 1.15 - f * .3], [1.0, .8, .2], gore, .7, 4, u, solid=False) for e in (-1, 1)]
    for k in range(7):                                                                         # ribs: from the spine round to the front; some snapped, one only a stump
        v = .375 + .038 * k; i = int(v * (N - 1)); u = unit(C[i + 2] - C[i - 2]); f = unit(F[i] - u * (F[i] @ u)); sd = unit(np.cross(u, f)); w, d = W[i] * .56, D[i] * .60
        for e in (-1, 1):
            cut = {(1, 1): .45, (2, 1): .70, (4, -1): .62, (5, 1): .30, (0, -1): .75}.get((k, e), 1.0); A = np.linspace(2.75, .42, 9)[:max(3, int(9 * cut))]; P = [C[i] + sd * e * math.sin(a) * w * (1.0 + .04 * math.sin(k * 5 + e)) + f * math.cos(a) * d - u * (2.6 * (1 - a / 2.75) + .5 * math.sin(k * 3 + e)) for a in A]; go("chest", P, np.linspace(1.15, 1.35 if cut == 1 else .5, len(P)), gore, np.linspace(1.0, .62 if cut == 1 else .15, len(P)), 5, u, solid=False)
    c = C[int(.60 * (N - 1))]; f = F[int(.5 * (N - 1))]; f = unit(f)
    go("chest", [C[int(v * (N - 1))] + unit(F[int(v * (N - 1))]) * D[int(v * (N - 1))] * .58 - (0, 2.4, 0) for v in (.60, .52, .45, .41)], [2.4, 1.9, 1.7, .4], gore, .8, 5, f, (1, 0), solid=False)
    p = C[int(.09 * (N - 1))]
    for e in (-1, 1): hp = legs[e][0]; n = "R" if e < 0 else "L"; go("hips", [p + (e * .8, 1.0, 2.6), p + (e * 3.6, 4.2 - (e > 0) * 1.6, 2.4), p + (e * 6.0, 4.0 - (e > 0) * 2.4, -.8), hp + (e * 1.0, .6, 0)], [2.0, 5.0, 3.6, 2.6], gore, [1.4, 1.1, 1.1, 2.2], 7, (0, .3, 1), (1, 1), smooth=7, solid=False); go("hips", [hp, p + (e * 2.4, -1.4, -2.8), p + (e * .4, -1.9, -3.6)], [2.2, 1.6, 1.4], gore, None, 5, (0, 0, -1), (1, 1), solid=False)
    for e in (-1, 1): J = arms[e]; X = lambda *q: wrong((e * q[0], q[1], q[2])); n = "R" if e < 0 else "L"; go("clav" + n, [X(1.0, 44.6, -3.6), X(4.2, 46.6, -4.0), J[0]], [1.3, 1.1, 1.9], gore, None, 6, (0, 0, -1), (1, 1), smooth=6, solid=False); go("clav" + n, [X(2.4, 46.8, 5.2), X(4.6, 43.2, 7.4), X(3.6, 38.0, 8.2)], [2.4, 5.0, .9], gore, [.8, .7, .5], 6, (0, .3, 1), (1, 1), smooth=6, solid=False); go("clav" + n, [X(2.6, 46.6, 5.4), X(6.2, 47.2, 3.4), J[0] + (0, 1.2, 0)], [1.2, 1.2, 1.8], gore, None, 5, (0, 1, 0), (1, 1), smooth=5, solid=False)
    for v, L in ((.42, 6.5), (.50, 5.0), (.57, 7.5)): i = int(v * (N - 1)); c = C[i] + unit(F[i]) * D[i] * .35 + (3.0 * math.sin(v * 40), -1, 0); B.sheet("chest", (c - (1.2, 0, 0), c + (1.2, 0, 0), c + (.7, -L, .2), c + (-.5, -L * .9, 0)), shred(.40), 4, (0, 0, -1))
# ---- phase 0: what hung there for ages
OLD_ = hexs("1b120b", "3a2917", "644c30", "8c7551", "ae9a72", "c9b992", "ded3b2")
def oldbone(tone=.62, ends=1.0, stain=0., res=3.2):
    """bone long dry: grey and yellow in turns, split along its length, flaked, spongy and brown at the ends. stain: where old blood ran, from the start of the bone (over 0) or towards its end (under 0)"""
    def f(q):
        big, fib, fine = fractal(q.P, 4.6, 701, 3), along_noise(q, .55, 10, 703), smooth(q.P, .75, 705); e = np.clip(np.maximum(.13 - q.v, q.v - .87) * 8, 0, 1) * ends; t = tone - .02 + (big - .5) * .62 + (fib - .5) * .26 + .10 * q.N[..., 1] - .13 * e; c = shade(OLD_, t)
        grey = np.clip((smooth(q.P, 6.5, 707) - .5) * 3, 0, .7)[..., None]; c = c * (1 - grey) + (c.mean(-1, keepdims=True) * np.array((1.0, 1.0, .95))) * grey                              # bleached here, yellow there
        fl = smooth(q.P * (1, .55, 1), 1.9, 709) + .16 * (fine - .5); c = np.where((fl > .80)[..., None], c * 1.10 + 5, np.where((fl > .765)[..., None], c * .72, c))                                 # the outer skin of the bone comes off in flakes: a dark lip, paler under it
        cr = np.abs(along_noise(q, 1.25, 13, 711) - .5); c = np.where((cr < .011)[..., None], c * .46, np.where((cr < .034)[..., None], c * 1.08, c)); pit = fine > .93 - .20 * e; c = np.where(pit[..., None], c * .74, c)
        if stain: x = q.v if stain > 0 else 1 - q.v; c = over(c, (62, 27, 15), np.clip((along_noise(q, .8, 9, 713) - .42 - .62 * x) * 5 + .25, 0, 1) * abs(stain) * .85)
        return c
    return mat(f, res)
def oldtooth(): return mat(lambda q: over(np.where((np.abs(along_noise(q, .5, 7, 721) - .5) < .035)[..., None], .55, 1.0) * shade(hexs("2b1c10", "5c4427", "927648", "bda674", "dccd9f", "eee6c8"), .22 + .80 * np.clip(q.v * 1.3, 0, 1) + (along_noise(q, .45, 6, 723) - .5) * .4), (48, 26, 15), np.clip(.62 - q.v * 2.4, 0, .85)), 4)
def aged(c, q, o, eye, soil):
    """the coat of phase 0 in place of filth(): dust on top, soil and a little old brown in the hollows, nothing wet"""
    if eye: return c
    P = q.P; big, fine, run = fractal(P, 5.2, 731), fractal(P, 1.5, 733), smooth(P * (1, .14, 1), .7, 735); c = overlay(c, .5 + (fine - .5) * 1.2 + (big - .5) * .9, .45); d = np.clip(o * 1.8 + (run - .5) * .7 + (big - .5) * 1.0 - .26, 0, 1); c = c * (1 - d[..., None] * np.array((.64, .71, .79)))
    c = over(c, (70, 30, 17), np.clip((run * .6 + big * .5 + o * .45 - .80) * 6, 0, 1) * .55); return over(c, (92, 98, 66), np.clip((fractal(P, 3.4, 737) - .57) * 9, 0, 1) * np.clip(q.N[..., 1] * .7 + .45, 0, 1) * .5)                 # and a grey lichen where rain falls
def old_bones(S, B, C, W, D, F, arms, legs):
    """the whole skeleton, every bone where the flesh had it, on the same names. Light: 5 sides to a long bone, 4 to a rib; the rest is paint"""
    N = len(C); go = lambda *a, **k: Body.loft(B, *a, **k); side = lambda a, b: unit(np.cross(a, b)); z = lambda *w: [x * Z_ for x in w]; tooth_ = oldtooth()
    def long(b, p, q, w, k=1.0, f=(0, 0, -1), sides=5, bow=0, paint=None, shut=True, thin=.62):
        """a long bone: two knuckled ends, wider across the hinge, and a waisted shaft"""
        d = q - p; f = np.array(f, float); T, X, Y = zip(*(((-.035, .55, .6), (.02, 1.16, .92), (.14, thin * 1.10, thin * 1.08), (.84, thin, thin), (.98, 1.12, .92), (1.03, .6, .6)) if shut else ((0, 1.1, .95), (.45, thin, thin), (1, 1.0, .9)))); go(b, [p + d * t + f * bow * math.sin(math.pi * min(1, max(0, t))) for t in T], [w * x for x in X], paint or oldbone(), [w * k * y for y in Y], sides, f, solid=shut)
    # ---- spine
    at_ = lambda v: min(N - 2, max(1, int(round(v * (N - 1))))); names = lambda v: "hips" if v < .24 else "spine" if v < .36 else "chest" if v < .66 else "neck1" if v < .80 else "neck2"; K = 16; vb = oldbone(.56, 1.2)
    for k in range(K):
        v = .10 + .86 * k / (K - 1); i = at_(v); u = unit(C[i + 1] - C[i - 1]); f = unit(F[i] - u * (F[i] @ u)); c = C[i] - f * D[i] * .24; sd = np.cross(u, f); b = names(v); w = 2.6 + .9 * math.sin(math.pi * v); g = .5 * .86 / (K - 1) * 48
        go(b, [c - u * g * .92, c, c + u * g * .92], [w * 1.16, w * .74, w * 1.16], vb, [w, w * .7, w], 5, -f, turn=0, solid=True); L = 2.0 + 2.8 * math.sin(math.pi * min(1, v * 1.25)); r = c - f * w * .2; go(b, [r, r - f * L * 1.25 - u * 1.5], [.9, .4], vb, [2.0, .7], 4, u, solid=False)
        if .18 < v < .58: [go(b, [c - f * w * .15, c + sd * e * w * 1.2 + u * .1 - f * .5], [1.1, .55], vb, .7, 4, u, solid=False) for e in (-1, 1)]
    # ---- ribs, all of them, and the breastbone
    st = []
    for k in range(7):
        v = .375 + .038 * k; i = at_(v); u = unit(C[i + 2] - C[i - 2]); f = unit(F[i] - u * (F[i] @ u)); sd = side(u, f); w, d = W[i] * .60, D[i] * .66; far = (.95, .72, .5, .34, .3, .3, .34)[k]
        for e in (-1, 1): A = np.linspace(2.80, far, 6); go("chest", [C[i] + sd * e * math.sin(a) * w * (1.0 + .03 * math.sin(k * 5 + e)) + f * math.cos(a) * d - u * (3.4 * math.sin(max(0, 1 - a / 2.8) * 1.75) + .3 * math.sin(k * 3 + e)) for a in A], np.linspace(1.35, 1.15, len(A)), oldbone(.64, .7), np.linspace(.8, .62, len(A)), 4, u, solid=False)
        if k > 1: st.append(C[i] + f * (d * .97 + .1) - u * 3.2)
    st = st[::-1]; f = unit(F[at_(.5)]); go("chest", [st[0], st[1], st[3], st[4], st[4] * 2 - st[3] - (0, 1.2, 0)], [2.9, 1.9, 2.0, 1.5, .3], oldbone(.60), [.8, .7, .7, .6, .2], 4, f, solid=False)
    # ---- girdles
    p = C[at_(.09)]; bl = oldbone(.60, .8)
    go("hips", [p + (0, 3.2, 1.6), p + (0, .4, 2.6), p + (0, -2.6, 2.2), p + (0, -4.4, .8)], [4.2, 3.2, 1.8, .3], bl, [1.6, 1.5, 1.0, .3], 4, (0, 0, 1), solid=False)                             # sacrum and its little tail
    for e in (-1, 1):
        n = "R" if e < 0 else "L"; hp = legs[e][0]; J = arms[e]; X = lambda *q: wrong((e * q[0], q[1], q[2]))
        go("hips", [p + (e * 1.0, .6, 2.8), p + (e * 3.4, 4.4, 2.6), p + (e * 6.2, 5.0, .2), p + (e * 6.6, 2.6, -1.8), hp + (e * .9, .4, -.2)], [2.2, 5.6, 5.4, 3.6, 2.9], bl, [1.2, .8, .8, 1.0, 2.4], 4, (0, .35, 1), solid=False)                        # the wing of the pelvis
        go("hips", [hp + (e * .5, 0, -.2), p + (e * 2.6, -1.4, -2.9), p + (e * .2, -1.9, -3.6)], [2.4, 1.3, 1.6], bl, None, 4, (0, 0, -1), solid=False); go("hips", [hp + (e * .3, -.6, .4), p + (e * 3.0, -4.6, .2), p + (e * 1.2, -3.4, -3.0)], [2.0, 1.7, 1.0], bl, None, 4, (0, 0, -1), solid=False)
        go("clav" + n, [X(.8, 44.4, -4.2), X(4.4, 46.3, -4.0), J[0] + (0, .8, -.6)], [1.7, 1.0, 1.7], bl, None, 4, (0, 0, -1), solid=False)
        go("clav" + n, [X(2.6, 47.2, 5.0), X(4.8, 44.0, 6.9), X(4.6, 40.6, 7.9), X(3.4, 37.2, 8.1)], [2.6, 5.4, 4.0, .8], bl, [.8, .6, .5, .4], 4, (0, .3, 1), turn=0, solid=False); go("clav" + n, [X(2.4, 45.6, 6.9), X(6.0, 46.8, 5.0), J[0] + (e * .3, 1.4, .4)], [.9, 1.2, 2.4], bl, [1.3, 1.1, 1.0], 4, (0, 1, 0), solid=False)
        # ---- arm: the forearm is two bones; blood ran down it from the wrists for as long as there was any
        sg = [("upper", J[0], J[1])] + ([("mid", J[1], J[2])] if len(J) > 3 else []) + [("fore", J[-2], J[-1])]
        for b, a, c in sg:
            d = unit(c - a); f = V(0, 0, -1) if abs(d[1]) > abs(d[2]) else V(0, 1, 0); f = unit(f - d * (f @ d)); o = np.cross(d, f)
            if b != "fore": long(b + n, a, c, 2.75 if b == "upper" else 2.35, f=f, bow=.5, paint=oldbone(.62, 1.1, .35 if b == "mid" else 0)); continue
            go(b + n, [a - d * 1.4 + o * .3, a + d * .8 + o * .45, a * .75 + c * .25 + o * .75, a * .4 + c * .6 + o * .85, c + o * .55], [1.5, 2.5, 1.35, 1.1, 1.0], oldbone(.63, 1.0, -.95), [1.5, 2.3, 1.4, 1.1, 1.1], 5, f, solid=False)          # with the point of the elbow
            go(b + n, [a + d * .7 - o * .9, a * .72 + c * .28 - o * 1.05, a * .3 + c * .7 - o * 1.0, c - o * .35], [1.5, .95, 1.15, 2.3], oldbone(.60, 1.0, -.95), [1.4, .95, 1.1, 1.7], 5, f, solid=False)
        # ---- hand
        Hd = B.hands[n]; H_, fw, bk = "hand" + n, Hd.along, Hd.back; sd = unit(np.cross(bk, fw)); wr = J[-1]; hb = oldbone(.62, 1.1, .45, 3.8); go(H_, [wr - fw * .5, wr + fw * .7, wr + fw * 2.1], [1.9, 3.1, 3.4], hb, [1.5, 1.7, 1.4], 5, bk, solid=True)
        for fg in Hd.fingers:
            k0 = S[fg[0]]["head"]; x = (k0 - wr) @ sd; long(H_, wr + fw * 1.9 + sd * x * .52 + bk * .1, k0 - fw * .1, 1.55, f=bk, sides=4, bow=.25, paint=hb, shut=False)
            for m, b in enumerate(fg[:2]): long(b, S[b]["head"], S[b]["tail"], (1.62, 1.42, 1.22)[m], f=bk, sides=4, paint=hb, shut=False, thin=.58)
            b = fg[2]; go(b, [S[b]["head"], S[b]["tail"]], [1.2, .95], hb, None, 4, bk, solid=False)
        for m, b in enumerate(Hd.thumb): long(b, S[b]["head"], S[b]["tail"], (1.6, 1.5, 1.25)[m], f=S[b]["F"][:, 2], sides=4, paint=hb, shut=False)
        for b in [fg[-1] for fg in Hd.fingers] + [Hd.thumb[-1]]: t = S[b]["tail"]; d = unit(t - S[b]["head"]); f = S[b]["F"][:, 2]; go(b, [t - d * .5, t + d * 1.7 - f * .1, t + d * 4.3 - f * 1.9], [1.25, 1.0, .1], nail(.10), [1.45, 1.15, .1], 4, f, solid=False)
        # ---- leg
        hp, kn, hk, ft = legs[e]; long("thigh" + n, hp, kn, 3.2, f=unit(V(0, .6, -.8)), bow=.7, paint=oldbone(.62, 1.1)); d0, d1, d2 = unit(kn - hp), unit(hk - kn), unit(ft - hk); o = unit(d0 - d1); x = side(d0, d1)
        go("thigh" + n, [kn + o * 1.3 - d0 * 1.1, kn + o * 1.9, kn + o * 1.4 + d1 * .9], [.6, 2.1, .7], bl, [.4, .9, .4], 4, o, solid=False)                                                    # kneecap
        long("shin" + n, kn + x * .3, hk, 2.7, f=o, bow=.5, paint=oldbone(.62, 1.1, .4), thin=.56); go("shin" + n, [kn - x * 1.5 + d1 * 1.4, kn * .5 + hk * .5 - x * 1.5, hk - x * .9 - d1 * .4], [1.1, .7, 1.1], oldbone(.58), None, 4, o, solid=False)
        long("meta" + n, hk, ft, 2.3, f=(0, 0, -1), paint=oldbone(.60, 1.1, .4), shut=False); go("meta" + n, [hk - d2 * 2.2 + (0, 0, .3), hk + d2 * .6], [1.5, 1.2], bl, None, 4, (0, 0, 1), solid=False)                 # and the heel bone
        for i in (-1, 0, 1):
            y = ft + (-e * .5 + i * 1.6, -.5, -4.2); hb = oldbone(.60, 1.1, 0, 3.6); go("foot" + n, [ft + (i * .75, .1, -.1), y], [1.3, 1.35], hb, None, 4, (0, 1, 0), solid=False)
            go("foot" + n, [y, y + (i * .4, .45, -1.4), y + (i * .7, .1, -2.7)], [1.35, .85, 1.15], hb, None, 4, (0, 1, 0), solid=False); y = y + (i * .7, .1, -2.5); go("foot" + n, [y, y + (i * .4, -.8, -3.4)], [1.1, .1], nail(.10), [1.3, .1], 4, (0, 1, 0), solid=False)
    # ---- skull. Wide orbits that sink at their outer end, a brow bridge, cheek arches with air behind them, a long snout
    Hu, Hf = TILT @ V(0, 1, 0), TILT @ V(0, 0, -1); sk = oldbone(.66, .4, 0, 4.2); pitch_ = lambda t, a: mat(lambda q: shade(hexs("040202", "0d0705", "21130c", "3d2718"), t(q) + (fractal(q.P, 1.3, 441) - .5) * a), 3, True)
    go("head", [h(0, 1.4, 6.2), h(0, 2.4, 5.0), h(0, 3.4, 2.2), h(0, 3.3, -1.6), h(0, 2.0, -4.6), h(0, .9, -7.6)], z(3.4, 6.6, 8.6, 7.4, 3.0, 2.6), sk, z(3.6, 6.4, 7.0, 5.6, 4.0, 3.2), 7, Hu, solid=True)
    for s in (-1, 1):
        c = h(s * 3.30, 1.75, -3.05); look_ = unit(TILT @ V(s * .20, 0, -1)); X = unit(TILT @ V(s, 0, 0)); X = unit(X - look_ * (X @ look_)); Y = unit(np.cross(look_, X)); Y = Y if Y @ Hu > 0 else -Y; th = np.linspace(0, 2 * math.pi, 9)
        go("head", [c + look_ * (1.05 - .55 * max(0, math.sin(t))) * Z_ + (X * math.sin(t) * 2.35 + Y * (math.cos(t) * 2.15 - .55 * math.sin(t))) * Z_ for t in th], np.array([1.15 + .40 * max(0, math.cos(t)) for t in th]) * Z_, sk, np.array([2.8] * 9) * Z_, 4, look_, solid=False)
        rim = [c + look_ * .9 * Z_ + (X * math.sin(t) * 2.1 + Y * (math.cos(t) * 1.95 - .5 * math.sin(t))) * Z_ for t in np.arange(6) * math.pi / 3]; end = c - look_ * 2.0
        for i in range(6): j = (i + 1) % 6; K_ = (rim[i], rim[j], end + (rim[j] - c) * .3, end + (rim[i] - c) * .3); m_ = sum(K_) / 4; B.face("head", K_, m_ * 2 - (c + look_), pitch_(lambda q: .55 * (1 - q.v), .5), lambda u, v: NS(N=np.broadcast_to(-look_, u.shape + (3,)).copy(), s=v, v=v, L=1.0, th=u, W=1.0, l=np.stack((u, v, u), -1), seed=0, end=False, u=v), 3)
        r_ = [end + (q - c) * .32 for q in rim]; [B.face("head", K_, end - look_, pitch_(lambda q: 0 * q.v, .3), lambda u, v: NS(N=np.broadcast_to(look_, u.shape + (3,)).copy(), s=v, v=v, L=1.0, th=u, W=1.0, l=np.stack((u, v, u), -1), seed=0, end=False, u=v), 3) for K_ in ((r_[0], r_[1], r_[2], r_[3]), (r_[3], r_[4], r_[5], r_[0]))]
        go("head", [h(3.4 * s, -.9, -5.6), h(5.3 * s, -.7, -3.0), h(6.0 * s, -.5, .2), h(4.6 * s, .2, 3.0)], z(2.4, 1.9, 1.4, 1.5), sk, z(1.4, 1.3, 1.0, 1.0), 4, Hu, solid=False)                                                          # cheek arch
        go("head", [h(.9 * s, 1.5, -4.6), h(1.4 * s, .3, -7.4), h(1.7 * s, -1.0, -9.8), h(1.0 * s, -1.9, -11.6)], z(2.7, 2.8, 2.5, 1.6), sk, z(3.6, 4.0, 3.4, 1.9), 5, Hu, solid=False)                                                           # snout
        go("head", [h(2.9 * s, -1.6, -2.4), h(2.8 * s, -1.9, -6.2), h(1.9 * s, -2.2, -9.8), h(.3 * s, -2.4, -11.6)], z(1.9, 2.0, 1.8, 1.4), sk, z(1.9, 1.7, 1.7, 1.5), 4, Hu, solid=False)                                                        # tooth row
        go("head", [h(.55 * s, .9, -9.7), h(.75 * s, -.4, -11.3)], z(.45, 1.0), pitch_(lambda q: .1 + 0 * q.v, .3), z(1.3, 1.6), 4, Hf, (0, 1), solid=False)                                                                                    # nose
    pal = pitch_(lambda q: .35 + 0 * q.v, .6); go("head", [h(0, -1.2, .8), h(0, -1.7, -4.4), h(0, -2.2, -10.4)], z(6.0, 5.0, 2.2), pal, z(1.4, .8, .6), 4, Hu, solid=False)
    fang = lambda b, at, x, y, w, dx, dy, dz, r: (lambda T: go(b, [at(x + dx * t, y + dy * t, w + dz * t - .9 * abs(dy) / 5 * math.sin(math.pi * t)) for t in T], [r * Z_ * k for k in ((1.1, .8, .05) if len(T) > 2 else (1.05, .06))], tooth_, None, 4 if len(T) > 2 else 3, Hf, solid=False))((-.08, .5, 1) if abs(dy) > 3.6 else (-.1, 1))
    for s in (-1, 1):
        q, o = "jawR" if s < 0 else "jawL", .5 * s; X = TILT @ OPEN @ V(s, 0, 0); m = lambda x, y, w: jw(x * s, y, w)
        go(q, [m(4.3, -.4, -.2), m(4.5, -3.0, -.2), m(4.7, -6.4, -.2), m(4.5, -8.8, -1.4)], z(2.0, 3.0, 4.2, 3.0), sk, z(1.4, .9, 1.0, 1.4), 4, X, turn=.5, solid=False); go(q, [m(4.4, -3.4, -1.0), m(4.1, .3, -3.1)], z(2.0, .3), sk, z(.8, .3), 4, X, solid=False)
        go(q, [m(4.7, -7.6, .4), m(4.3, -8.8, -3.6), m(3.4, -9.8, -7.4), m(2.0, -10.5, -11.2), m(.7, -10.3, -13.8), m(.3, -9.7, -14.5)], z(1.5, 1.6, 1.6, 1.7, 1.6, .6), sk, z(3.2, 2.8, 2.4, 2.4, 2.1, .8), 5, Hu, solid=False)
        [fang("head", h, x * s, -2.6, w, dx * s, -L, dz, r) for x, w, L, dx, dz, r in ((.5, -11.3, 2.7 + o, .1, -.6, 1.0), (1.3, -11.0, 1.8, .4, -.8, .85), (2.0, -9.7, 6.4 + o, .6, -.5, 1.6), (2.65, -8.2, 3.2 - o, .5, -.2, 1.1), (2.9, -6.6, 2.0, .1, .3, .95), (3.0, -5.1, 3.6 + o, .5, -.3, 1.15), (3.1, -3.5, 2.0, .2, .4, .95))]
        [fang(q, jw, x * s, y, w, dx * s, L, dz, r) for x, y, w, L, dx, dz, r in ((.85, -9.6, -13.9, 3.3 + o, -.1, -1.1, 1.0), (2.3, -9.6, -11.3, 5.8 - o, .7, -1.0, 1.5), (3.0, -9.2, -9.2, 2.3, .5, -.2, .95), (3.4, -8.9, -7.4, 3.8 + o, .6, -.6, 1.15), (3.8, -8.5, -5.6, 2.1, .3, .3, .95), (4.1, -8.0, -4.0, 2.8 - o, .5, -.4, 1.05))]
    # ---- horns, both whole: the curve of the other phases
    for s, turns, L in ((-1, 2.4, 25.8), (1, 2.15, 25.0)):
        b0 = H + V(s * 3.3, 5.0, 1.2) * Z_; ax = unit(V(s * .55, .78, .30)); e1 = unit(np.cross(ax, V(0, 0, 1))); e2 = np.cross(ax, e1); T = np.linspace(-.07, 1, 11); P = [TILT @ (b0 + ax * L * t + V(s * 2.5 * t * t, 0, 4.5 * t * t) + (e1 * math.cos(s * t * turns * 2 * math.pi) + e2 * math.sin(s * t * turns * 2 * math.pi)) * 1.9 * math.sin(math.pi * min(1, max(0, t) * 1.15)) - H) + H for t in T]
        go("head", P, [(3.9 - 3.8 * max(0, t) ** .85) for t in T], hornpaint(), None, 5, (0, 0, -1), solid=False)
def strength(S, B, arms, legs):
    """the fourth phase: what he was before they starved him. Muscles with a belly and two ends, the same on both sides"""
    go = B.lean; m = living
    for s in (-1, 1):
        n = "R" if s < 0 else "L"; J = arms[s]; x = lambda *p: V(s * p[0], p[1], p[2]); a, e, w = J
        go("clav" + n, [x(5.0, 52, .4), a + (s * .8, 2.6, -.6), a + (e - a) * .26 + (s * 1.6, .6, -.4), a + (e - a) * .52 + (s * .8, 0, -.2)], [6.0, 9.6, 8.0, 2.0], m(.54), [7.6, 10.0, 8.4, 2.6], 9, (0, .5, -1), (1, 1), smooth=8)                                   # shoulder
        go("chest", [x(1.0, 41.5, -4.6), x(4.6, 43.4, -5.8), x(8.6, 45.8, -4.4), a + (0, .4, -1.2)], [6.4, 8.8, 7.6, 3.0], m(.52), [3.6, 5.2, 4.8, 2.4], 8, (0, 0, -1), (1, 1), smooth=8)                                                                                     # breast
        go("chest", [x(3.0, 50.6, -4.0), x(4.6, 52.6, -.4), x(6.0, 51.0, 4.2), x(4.0, 44, 8.4)], [4.0, 6.6, 7.6, 3.6], m(.46), [3.6, 5.0, 4.8, 2.6], 8, (0, 1, 0), (1, 1), smooth=8)                                                                                             # nape
        go("chest", [x(9.4, 46, 2.4), x(9.8, 41.5, 4.4), x(7.2, 36, 6.0), x(4.4, 31.5, 6.6)], [5.0, 6.8, 5.0, 1.8], m(.42), [5.4, 6.2, 4.4, 1.6], 8, (s, 0, 0), (1, 1), smooth=8)                                                                                             # flank
        for i in range(4): y = 40.6 - i * 3.1; b = "chest" if i < 2 else "spine" if i < 3 else "hips"; go(b, [x(.35, y, -2.6 + i * 1.1), x(2.4, y + .2, -2.9 + i * 1.1), x(4.4, y + .7, -1.6 + i * 1.1)], [2.5, 3.0, 2.2], m(.50), [1.8, 2.4, 1.6], 6, (0, 0, -1), (1, 1), smooth=5)     # belly
        d = e - a; fr = unit(V(0, .3, -1)); go("upper" + n, [a + d * .22 + fr * 1.6, a + d * .55 + fr * 3.0, a + d * .80 + fr * 2.2, a + d * 1.02 + fr * .8], [3.0, 5.6, 4.4, 1.6], m(.55), [3.0, 5.0, 4.0, 1.6], 8, fr, (1, 1), smooth=8); go("upper" + n, [a + d * .15 - fr * 1.6, a + d * .45 - fr * 3.0, a + d * .78 - fr * 2.0, e - fr * 1.4], [3.0, 5.8, 4.2, 2.0], m(.42), [3.0, 4.6, 3.4, 1.8], 8, fr, (1, 1), smooth=8)
        d = w - e; go("fore" + n, [e + (s * .8, .6, 0), e + d * .24 + (s * 1.8, .4, -.6), e + d * .55 + (s * 1.0, 0, -.5), e + d * .92], [3.4, 6.2, 4.4, 1.8], m(.52), [3.4, 5.6, 4.0, 1.8], 8, fr, (1, 1), smooth=8)
        hp, kn, hk, ft = legs[s]; d = kn - hp; up = unit(V(0, .8, -.6)); go("thigh" + n, [hp + up * 1.2, hp + d * .38 + up * 3.0 + (s * .8, 0, 0), hp + d * .74 + up * 1.9, kn + up * .8], [4.4, 7.4, 5.8, 2.6], m(.54), [4.0, 6.4, 5.0, 2.4], 8, up, (1, 1), smooth=8); go("thigh" + n, [hp - up * 1.0, hp + d * .45 - up * 2.6, kn - up * 1.0], [4.6, 5.8, 2.0], m(.42), [4.0, 4.8, 2.0], 8, up, (1, 1), smooth=7); d = hk - kn; go("shin" + n, [kn + (0, -.4, 1.2), kn + d * .28 + (0, .4, 2.6), kn + d * .62 + (0, .2, 1.4), hk + (0, .4, .4)], [3.0, 5.8, 3.6, 1.4], m(.44), [2.8, 5.0, 3.0, 1.4], 8, (0, 0, 1), (1, 1), smooth=8)
def anatomy(S, B, arms, legs):
    """the fourth, what holds the parts together: neck, back, seat, the V of the ribs"""
    go = B.lean
    for s in (-1, 1):
        n = "R" if s < 0 else "L"; x = lambda *p: V(s * p[0], p[1], p[2])
        for b, w in (("neck1", 1.0), ("neck2", .86)): a, e = S[b]["head"], S[b]["tail"]; d = e - a; go(b, [a - d * .10 + (s * 4.4 * w, 1.0, -.6), a + d * .45 + (s * 4.6 * w, .4, -.9), a + d * 1.05 + (s * 3.6 * w, .2, -.4)], [2.6, 4.2 * w, 2.4], living(.56), [2.8, 4.0 * w, 2.4], 7, (s, .3, -.6), (1, 1), smooth=6)                       # cords of the neck
        go("chest", [x(2.6, 51.0, 6.4), x(3.0, 45.0, 10.0), x(2.8, 38.6, 10.8), x(2.4, 33.6, 9.8)], [2.6, 4.2, 3.8, 2.4], living(.50), [2.4, 3.4, 3.0, 2.0], 7, (0, .2, 1), (1, 1), smooth=8); go("hips", [x(2.3, 34.0, 9.6), x(3.4, 30.4, 9.6), x(5.2, 26.6, 8.4)], [2.6, 5.4, 3.2], living(.48), [2.0, 4.0, 2.6], 7, (0, .3, 1), (1, 1), smooth=6)                           # the two columns of the back, and the seat
        for i in range(3): y = 41.0 - i * 2.7; go("chest", [x(8.6 - i * .5, y + 1.6, -3.4 + i * .4), x(10.0 - i * .6, y, -.6 + i * .3), x(9.6 - i * .5, y - .8, 2.0)], [1.2, 2.7, 1.4], living(.56), [1.2, 2.0, 1.2], 6, (s, 0, -.5), (1, 1), smooth=5)                                                                                                        # fingers of the flank, between the ribs
def hinges(S, B, arms, legs):
    """joints for 2, 3 and 4: a roller across each hinge, a kneecap with its cord, a heel bone with its tendon (bones heelR, heelL as in phase 1). 2: bare and red, rags of sinew; 3: dry, tied with tar; 4: whole"""
    ph, go, back = B.phase, B.lean, V(0, 0, 1); f = {2: .80, 3: .78, 4: 1.38}[ph]; B.tips = {}; bone = lambda: sinew() if ph == 4 else soiled(deadbone() if ph == 3 else goredbone(), .55); cord = lambda t=.42: sinew(.62) if ph == 4 else dark() if ph == 3 else torn(t, .26)
    def roller(b, c, d0, d1, wide, thick, rag=True):
        if B.gone(b): return
        ax = np.cross(d0, d1); ax = unit(ax) if np.linalg.norm(ax) > .15 else unit(np.cross(d0, back)); F_ = unit(unit(d0) - unit(d1)); w, t = wide * f, thick * f; go(b, [c - ax * w * .46, c - ax * w * .12, c + ax * w * .12, c + ax * w * .46], [t * 1.0, t * .86, t * .86, t * 1.0] if ph < 4 else [t * .9, t * 1.05, t * 1.05, t * .9], bone(), None, 7, F_, (.5, .5))
        if rag and ph < 4: [go(b, [c + ax * e * w * .42 - unit(d0) * 2.6 + F_ * .2, c + ax * e * w * .55 + F_ * .3, c + ax * e * w * .40 + unit(d1) * 1.5], [1.1, 1.5, .3], cord(.40 + .08 * e), [.5, .7, .2], 4, ax * e, solid=False) for e in ((-1, 1) if ph == 2 else (1,))]                      # what still holds
    for s, (hp, kn, hk, ft) in legs.items():
        n = "R" if s < 0 else "L"; d0, d1, d2 = unit(kn - hp), unit(hk - kn), unit(ft - hk); o = unit(d0 - d1); post = unit(-d2 + d1 * (d2 @ d1)); tip = hk - d2 * 2.45; top = kn + (hk - kn) * .30 + post * (1.0 if ph == 4 else .5); B.tips[n] = tip; S.add("heel" + n, "shin" + n, top, tip, post); g = max(f, .9)
        if not (ph == 3 and s < 0): roller("thigh" + n, kn - o * .15, d0, d1, 3.6, 3.1); go("thigh" + n, [kn + o * 1.15 * g - d0 * 1.1 * g, kn + o * 1.72 * g - d0 * .1, kn + o * 1.40 * g + d1 * .9 * g], [1.1 * g, 2.1 * g, 1.0 * g], bone(), [.7 * g, 1.0 * g, .6 * g], 6, o, (1, 1))
        if B.gone("shin" + n): continue
        go("shin" + n, [kn + o * 1.35 * g + d1 * .7, kn + o * 1.05 * g + d1 * 2.6, kn + (hk - kn) * .42 + o * .7 * f], [.9 * g, 1.2 * g, .5], cord(), [.8 * g, .8 * g, .4], 5, o, (1, 0)); roller("shin" + n, hk, d1, d2, 2.6, 2.3); go("heel" + n, [top, top * .55 + tip * .45 - post * .25, top * .15 + tip * .85, tip + unit(tip - top) * .35], [1.7 * g, .85 * g, .75 * g, 1.2 * g], sinew(.58) if ph == 4 else torn(.42, .06) if ph == 2 else soiled(deadbone(), .5), [1.2 * g, 1.0 * g, .95 * g, 1.1 * g], 6, post, (.5, .8)); roller("meta" + n, ft + (0, .25, -.25), d2, V(0, -.25, -1), 2.8, 2.1, False)
    for s, J in arms.items():
        n = "R" if s < 0 else "L"; nm = ["upper", "mid", "fore"] if len(J) > 3 else ["upper", "fore"]
        for i in range(1, len(J) - 1): roller(nm[i - 1] + n, J[i], unit(J[i] - J[i - 1]), unit(J[i + 1] - J[i]), 2.5, 2.6)
        Hd = B.hands[n]; roller("fore" + n, J[-1] - unit(J[-1] - J[-2]) * .15, unit(J[-1] - J[-2]), Hd.along + Hd.back * .02, 2.7, 2.1, False)
def burstings(B, marks):
    """phase 2: where a bowel has given way. The wall turned out, and what was in it running down"""
    muckp = soiled(mat(lambda q: put(muckcolour(q.P, q.N, .06), smooth(q.P, .8, 671) < .10 + .25 * np.clip(q.v - .75, 0, 1), NOT), 4.6), .5); wall = lambda q: put(over(shade(BILE_, .5 + (fractal(q.P, 2.2, 311) - .5) * 1.4), (96, 10, 12), np.clip((fractal(q.P, 1.6, 313) - .5) * 6, 0, .8)), fractal(q.P, 1.9, 315, 3) < .3 * (.55 + .75 * q.v), NOT); B.burst = []
    for k, (bn, p, out, w0, L) in enumerate(marks):
        o_ = unit(V(*out)); sd_ = unit(np.cross(o_, V(0, 1, 0))); up_o = np.cross(sd_, o_); B.burst.append((p + o_ * .5, 2.4 + L * .34, .62)); B.lean(bn, [p - o_ * .4, p + o_ * w0 * .55, p + o_ * w0 * .75 + (.1, -L * .3, 0), p + o_ * w0 * .55 + (-.2, -L * .66, .1), p + o_ * w0 * .45 + (.1, -L, .1)], [w0 * .9, w0 * 1.15, w0 * .95, w0 * .55, w0 * .12], muckp, [w0 * .8, w0 * .95, w0 * .7, w0 * .45, w0 * .1], 7, o_ + (0, .01, 0), solid=False, form=lambda v, th: 1 + .22 * math.sin(v * 17 + k) + .14 * math.sin(3 * th + v * 11 + k))
        for i in range(2): a = i * 3.1 + .9 + k; d = sd_ * math.sin(a) + up_o * math.cos(a); e = p + d * w0 * .34; t = np.cross(o_, d); B.sheet(bn, (e - t * w0 * .5, e + t * w0 * .5, e + t * w0 * .28 + d * w0 * .62 + o_ * w0 * .70, e - t * w0 * .22 + d * w0 * .70 + o_ * w0 * .55), mat(wall, 4), 4, o_)
hide_ = None
def build(paint=True, phase=1):
    global hide_; stance(phase); FRESH[0] = phase == 4; hide_ = hide(None, .22, lambda q: .45 + .4 * q.v, 1.0, 1.1, sores=0, blood=.4); whole = phase == 4
    S, B = Skeleton(), Flesh(phase); fr, up = (0, 0, -1), (0, 1, 0); B.chains = []
    arms = {-1: [wrong((-8.4, 44, 0)), V(-20, 46.5, 11), V(-16.5, 12.5, -5)], 1: [wrong((8.4, 44, 0)), V(16, 28, -3), V(22, 25, 9), V(13, 21, -15)]}; legs = {-1: [V(-3.4, 26, 4.5), V(-13.5, 21, -4), V(-4.5, 9, 9), V(-10, 1.9, 1)], 1: [V(3.4, 26, 4.5), V(3.5, 16, -11), V(9.5, 11, 3), V(5.5, 1.9, -5)]}
    if whole: arms = {s: [V(s * 11.5, 48, -1), V(s * 21.5, 33.5, 5), V(s * 18, 17.5, -7)] for s in (-1, 1)}; legs = {s: [V(s * 4.6, 27, 5), V(s * 12, 20, -6), V(s * 8.5, 9, 6), V(s * 9.5, 1.9, -1)] for s in (-1, 1)}
    # ---- trunk
    neck0, skull = V(0, 48.5, -9.5) if whole else V(-3, 40.5, -8), H + TILT @ (V(0, 2.4, 4.6) * Z_); path = [V(0, y, z_) for y, z_ in ((24.5, 5), (28.5, 6), (33.5, 6.4), (39, 5), (44.5, 2.4), (49, -1.4), (50, -5.6))] + [neck0 * .5 + skull * .5 + (0, 1.2, 0), skull] if whole else [wrong(p) for p in ((0, 24, 4), (0, 27.5, 5), (0, 32.5, 6.2), (0, 37, 5.2), (0, 41.5, 3.2), (0, 45, -.6), (0, 45.2, -5))] + [neck0 * .4 + skull * .6 + (0, 2.4, 0), skull]
    wid, dep = [6.6, 9.4, 3.6, 9.0, 12.4, 10.6, 6.6, 5.0, 5.6], [5, 6, 3.2, 7.4, 8.8, 7.2, 5.4, 4.6, 5.0]; wid, dep = ([10.5, 13.5, 11.5, 15.5, 20.5, 18.5, 12.5, 9.0, 8.0], [8, 9, 8.4, 11.4, 13.4, 12, 9.6, 8, 7.4]) if whole else (wid, dep); side = [wrong(V(1, y, 4)) - wrong(V(0, y, 4)) for y in (24, 27.5, 32.5, 37, 41.5, 45, 45.5, 45, 45)]; tg = np.gradient(np.array(path), axis=0); Fs = [np.cross(a, b) for a, b in zip(side, tg)]; Fs = [f * (-1 if f[2] > 0 or (abs(f[2]) < .3 * np.linalg.norm(f) and f[1] > 0) else 1) for f in Fs]
    N = 121; C = curve(path, N); a_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; key = [int(np.argmin(np.linalg.norm(C - p, axis=1))) for p in path]; from scipy.interpolate import PchipInterpolator as Pc; key[0], key[-1] = 0, N - 1; W_, D_ = Pc(key, wid)(range(N)), Pc(key, dep)(range(N)); F_ = np.stack([np.interp(range(N), key, np.array(Fs)[:, i]) for i in range(3)], 1)
    u = lambda k: C[int(round(k * (N - 1)))]
    S.add("hips", None, u(.09), u(.24)); S.add("spine", "hips", u(.24), u(.36)); S.add("chest", "spine", u(.36), u(.64)); S.add("neck1", "chest", u(.64), u(.80), up); S.add("neck2", "neck1", u(.80), u(1), up)
    def trunk(q):
        v = q.v; cage = np.clip((v - .30) / .05, 0, 1) * np.clip((.63 - v) / .05, 0, 1); a = np.abs(q.th); x = np.mod((q.s + 2.4 * np.cos(q.th)) / 2.25, 1); r = np.where(x < .28, -.36, np.where(x < .42, .02, np.where(x < .72, .20, .02))); t = 1.1 * cage * r * (a > .2) * (a < 2.75) + .16 * bump(a, 0, .16) * cage - .12 * bump(a, .3, .12) * cage + .2 * bump(a, np.pi, .2) * np.sin(q.s * 2.9) - .16 * bump(a, 2.6, .25)
        return t - .22 * bump(v, .235, .06) * bump(a, .5, .8) + .13 * np.clip((v - .66) / .05, 0, 1) * np.cos(q.th * 7 + smooth(q.P, 3, 14) * 3)
    tp = hide(trunk, .58, grain=1.15, sores=1.0); ribbed = lambda v, th: 1 + .035 * math.sin(v * 70) * (.3 < v < .62) * (abs(th) > .3)
    for bone, a, b, n, k in (("hips", 0, .27, 6, 1), ("spine", .20, .38, 5, .985), ("chest", .33, .67, 10, 1), ("neck1", .60, .83, 6, .97), ("neck2", .76, 1, 6, .94)):
        i = np.linspace(a * (N - 1), b * (N - 1), n).round().astype(int); B.loft(bone, C[i], W_[i] * k, tp, D_[i] * k, 10, F_[i], (1.1 if a == 0 else 0, 0), L=a_[-1], s0=a_[i[0]], form=ribbed if bone == "chest" else None)
    ridge = hide(lambda q: .16 * bump(q.th, 0, .7), .70, grain=.8, sores=0)
    for i, (y, z) in enumerate(((27, 8), (30, 8.2), (33, 8.2), (36, 8.8), (39, 9.2), (42, 8.6), (45, 6.6), (47.6, 2.4), (48.2, -2.6))):        # thorns of the back: skin to the middle, then bare bone
        if phase == 3: break
        p = wrong((0, y, z + (3.4 if whole else 0))) + (0, 2.2 if whole and i > 5 else 0, 0); g = i / 8; bk = unit(V(0, .8 + .9 * g ** 2, 1 - .7 * g)); L_ = 4.6 + 4.4 * math.sin(math.pi * min(1, .15 + g * .9)); bone = "hips" if i < 2 else "spine" if i < 3 else "chest" if i < 7 else "neck1"
        B.loft(bone, [p - bk * 1.8, p + bk * L_ * .25, p + bk * L_ * .62 + (0, -.4, 0), p + bk * L_ + (0, -1.6, 0)], [3.0, 1.9, 1.1, .12], mat(lambda q: over(shade(SKIN_, .6 + .3 * (smooth(q.P, 1.5, 3) - .5)), shade(BONE_, .45 + .5 * q.v + .3 * (smooth(q.P, .9, 44) - .5)), np.clip((q.v - .38 + .2 * (smooth(q.P, .8, 45) - .5)) * 9, 0, 1)), 3.4), [3.6, 2.6, 1.4, .15], 5, up)
    for s in (-1, 1):
        X = lambda *p: wrong((s * p[0], p[1], p[2])); n = "R" if s < 0 else "L"; J = arms[s]; S.add("clav" + n, "chest", X(2.6, 47 if whole else 45, .5), J[0], up)
        for i in range(5): y = 36.0 + i * 1.95; B.loft("chest", [X(1.2, y - .6, .4 - i * .95), X(4.0, y + .2, .6 - i * .95), X(5.9, y + 1.0, 3.0 - i * .9), X(5.6 - .2 * (i < 1), y + 2.0, 6.4 - i * .9)], [.5, .95, 1.0, .6], ridge, [.6, .8, .8, .5], 5, [(0, 0, -1), (s * .5, 0, -1), (s, 0, 0), (s, 0, .5)], smooth=4, solid=False)
        B.loft("clav" + n, [X(.6, 44.2, -3.4), X(4, 45.8, -4.2), X(7.6, 45.4, -1.8)], [1.2, 1.2, 1.6], ridge, None, 6, fr, (1, 1), smooth=4, solid=False)
        B.loft("clav" + n, [X(1.6, 46.6, 1.2), X(4.6, 46.4, 1.0), J[0], J[0] + (J[1] - J[0]) * .16], [6.0, 5.2, 4.7, 3.7], hide(lambda q: .12 * np.cos(q.th * 5) * q.v, .60, cords=((.6, .1, .95), (-.7, .1, .95)), knobs=((.72, 0, 1.7),)), [5.0, 4.8, 4.5, 3.6], 8, up, (0, .5), smooth=7)
        B.loft("clav" + n, [X(2, 47, 4.0), X(4.2, 43.5, 6.8), X(3.2, 38.4, 8.6)], [1.6, 4.0, 1.2], hide(lambda q: .2 * bump(np.abs(q.th), 1.5, .5) - .1 * bump(q.th, 0, .6), .60, grain=1.1), [1.6, 1.9, 1.0], 6, (0, .3, 1), (1, 1), smooth=6)
    # ---- arms, hands
    B.hands = {}
    for s, J in arms.items():
        n = "R" if s < 0 else "L"; seg_ = [("upper", J[0], J[1])] + ([("mid", J[1], J[2])] if len(J) > 3 else []) + [("fore", J[-2], J[-1])]; par = "clav" + n
        for i, (b, p, q) in enumerate(seg_):
            v = q - p; F = V(0, 0, -1) if abs(v[1]) > abs(v[2]) else V(0, 1, 0); last = b == "fore"; S.add(b + n, par, p, q, F); par = b + n; w = {"upper": 3.0, "mid": 2.6, "fore": 2.7}[b]; bow = V(s * .7, .2, .9 - i * .8) * (.8 if last else 1)
            prof = ((-.03, 1.0), (.10, 1.22), (.3, 1.30), (.55, .96), (.78, .78), (1.0, .90)) if last else ((-.03, 1.0), (.18, 1.22), (.42, 1.16), (.7, .80), (.975, .92)); hollow = (lambda v, th: 1 - .10 * bump(abs(abs(th) - 1.5), 0, .5) * (v > .3)) if last else (lambda v, th: 1 + .10 * bump(th, 0, .8) * bump(v, .35, .25))
            B.loft(b + n, [p + v * t + bow * math.sin(math.pi * min(1, max(0, t))) for t, _ in prof], [w * k for _, k in prof], hide(lambda q: .16 * bump(wrap(q.th - np.pi), 0, .4), .60, (lambda q: np.clip((q.v - .55) * 1.1, 0, .45)) if last else None, cords=((.5, .25, 1.05), (-.5, .35, 1.05), (1.9, .1, .8), (-1.9, .15, .7)), knobs=((.97, 1.5, 1.2), (.97, -1.5, 1.2), (.03, np.pi, 1.4)), joints=(.02, .98), blood=.3 if last else 0), [w * k * .95 for _, k in prof], 8, F, (1, 1 if last else .5), smooth=7 if last else 6, form=hollow)
            if i: d0, d1 = unit(p - seg_[i - 1][1]), unit(v); o = unit(d0 - d1); B.loft(b + n, [p - o * .4 + d1 * .9, p + o * .75 + d1 * .25, p + o * 1.55 + d0 * .35], [2.3, 2.3, 1.25], hide(None, .68, grain=1.1, rough=.4), None, 7, d1, (0, 1), cap=2)        # the point of the elbow
        wr = J[-1]; fw = unit(V(0, -.92, -.38) if s < 0 or whole else V(-.12, -.72, -.68)); sd = V(1, 0, 0); sd = unit(sd - fw * (sd @ fw)); bk = np.cross(sd, fw); bk = bk if bk[2] < 0 or bk[1] > .5 else -bk; at = lambda a, x, o=0.: wr + (fw * a + sd * x + bk * o) * HS
        S.add("hand" + n, "fore" + n, wr, at(4.1, 0), bk); glove = lambda k: (lambda q: k + .25 * q.v); skinh = hide(None, .62, glove(.40), .62, 1.1, rays=4, knobs=((.02, 1.5, 1.1), (.02, -1.5, 1.1)), blood=.2, res=4)
        B.loft("hand" + n, [at(-.7, 0), at(.5, 0, .15), at(2.0, 0, .42), at(3.4, 0, .30), at(4.4, 0, .05)], [w_ * HS for w_ in (2.1, 2.8, 4.3, 5.2, 4.7)], skinh, [w_ * HS for w_ in (2.0, 2.0, 1.95, 1.75, 1.35)], 10, bk, (.8, .5), smooth=7)
        B.loft("hand" + n, [at(.6, -s * 1.1, -.5), at(1.6, -s * 1.9, -.7), at(2.7, -s * 2.2, -.7)], [1.6 * HS, 2.0 * HS, 1.3 * HS], hide(None, .60, glove(.4), .6, sores=0, res=4), None, 6, bk, (1, 1), smooth=4)                          # ball of the thumb
        fing = []; pad = lambda k: hide(lambda q: -.12 * (np.abs(q.th) > 2.2) + .16 * bump(q.th, 0, .5), .60, lambda q: k + .15 * q.v, .5, .9, joints=(.04,), knobs=((.06, 0, .9),), sores=0, blood=.3, res=4.2)
        for i in range(4):
            j = i - 1.5; L = (4.9, 6.6, 7.2, 5.9)[i if s > 0 else 3 - i]; d = unit(fw + sd * j * .10 + bk * .02); p = at(4.05 + (.35 if i in (1, 2) else 0), j * 1.30, .12); f = []; pn = "hand" + n
            for m, (sh, w0, w1) in enumerate(((.46, 1.46, 1.12), (.31, 1.26, 1.0), (.23, 1.08, .82))):
                q = p + d * L * sh * HS; b = f"f{i}{'abc'[m]}{n}"; S.add(b, pn, p, q, bk); pn = b; f.append(b); ln = L * sh * HS
                B.loft(b, [p, p + d * ln * .18, p + d * ln * .55 - bk * .06, q], [w0 * HS, w0 * 1.06 * HS, (w0 + w1) * .43 * HS, w1 * HS], pad(.44 + .16 * m), [w0 * HS, w0 * 1.08 * HS, (w0 + w1) * .45 * HS, w1 * HS], 6, bk, (.9, .8)); p = q
            B.loft(f[-1], [p - d * .7, p + d * 1.1 + bk * .12, p + d * 2.7 - bk * .5, p + d * 4.0 - bk * 2.0], [1.15, 1.2, .82, .08], nail(), [1.35, 1.45, 1.0, .1], 5, bk); fing.append(f)
        p, t = at(1.5, -s * 2.1, -.45), []; pn = "hand" + n; d = unit(fw * .62 - sd * s * .72 - bk * .22)
        for m, (ln, w0, w1) in enumerate(((2.9, 1.7, 1.35), (3.4, 1.42, 1.12), (2.7, 1.2, .9))):
            q = p + d * ln * HS * .82; b = f"t{'abc'[m]}{n}"; S.add(b, pn, p, q, unit(bk - sd * s * .6)); pn = b; t.append(b); L_ = ln * HS * .82; B.loft(b, [p, p + d * L_ * .2, p + d * L_ * .55, q], [w0 * HS, w0 * 1.05 * HS, (w0 + w1) * .44 * HS, w1 * HS], pad(.42 + .14 * m), None, 6, bk, (.9, .8)); p = q; d = unit(d + fw * .28)
        pt = unit(d); B.loft(t[-1], [p - pt * .7, p + pt * 1.0, p + pt * 2.4 - bk * .5, p + pt * 3.4 - bk * 1.7], [1.2, 1.25, .8, .08], nail(), [1.4, 1.45, .95, .1], 5, bk); B.hands[n] = Hand("hand" + n, fing, t, fw, bk, -s * sd, .85)
    # ---- legs
    for s, (hp, kn, hk, ft) in legs.items():
        n = "R" if s < 0 else "L"; S.add("thigh" + n, "hips", hp, kn, (0, .6, -.8)); S.add("shin" + n, "thigh" + n, kn, hk, fr); S.add("meta" + n, "shin" + n, hk, ft, fr); S.add("foot" + n, "meta" + n, ft, ft + (-s * .5, -.6, -5.0), up); v, w = kn - hp, hk - kn
        B.loft("thigh" + n, [hp + (-s * 1.2, .6, 0), hp + v * .18 + (s * .5, .5, -.2), hp + v * .42 + (s * .7, .6, -.5), hp + v * .74 + (s * .2, .3, -.4), kn], [3.4, 4.1, 3.9, 2.8, 2.9], hide(None, .59, cords=((.5, .2, 1), (-.7, .3, 1), (2.3, .3, 1)), knobs=((.96, 1.4, 1.4), (.96, -1.4, 1.4)), joints=(.98,)), [3.8, 4.8, 4.5, 3.1, 3.0], 8, (0, .6, -.8), (1, 1), smooth=6)
        B.loft("shin" + n, [kn, kn + w * .14 + (0, 0, .5), kn + w * .34 + (0, .1, 1.2), kn + w * .66 + (0, .2, .6), hk], [2.8, 2.7, 2.8, 1.7, 1.9], hide(lambda q: .2 * bump(q.th, 0, .3), .59, cords=((2.7, .4, 1.05), (-2.7, .4, 1.05)), knobs=((.05, 0, 1.6), (.97, 1.5, 1.0), (.97, -1.5, 1.0)), joints=(.02,)), [3.0, 3.1, 3.4, 2.1, 2.0], 8, fr, (1, 1), smooth=6, form=lambda v_, th: 1 + .14 * bump(th, 0, .45))
        o = unit(unit(v) - unit(w)); B.loft("shin" + n, [kn + o * .2 + unit(v) * .3, kn + o * 1.2 + unit(w) * .5, kn + o * 1.3 + unit(w) * 1.9], [2.5, 2.4, 1.2], hide(None, .68, grain=1.1, rough=.4), [1.8, 1.7, .9], 7, o, (1, 1))
        B.loft("meta" + n, [hk + unit(hk - ft) * (2.5 if phase else 1.4), hk + (0, .1, .1), (hk * .5 + ft * .5) + (0, .25, .15), ft + (0, .35, -.35)], [1.15, 1.95, 1.55, 2.6], hide(None, .54, lambda q: .15 + .3 * q.v, .7, cords=((2.8, .1, .9),), joints=(.95,)), [1.3, 2.4, 1.7, 2.3], 8, fr, (.8, 1), smooth=5)
        B.loft("foot" + n, [ft + (0, .35, .45), ft + (-s * .2, .15, -1.1), ft + (-s * .4, -.35, -3.1), ft + (-s * .5, -.8, -4.6)], [1.9, 2.9, 4.1, 4.2], hide(None, .54, lambda q: .5 + 0 * q.v, .6, rays=3, sores=0, res=4), [1.7, 2.5, 2.0, 1.3], 8, up, (.7, .7), smooth=6)
        for i in (-1, 0, 1): x = ft + (-s * .5 + i * 1.45, -.7, -4.2); B.loft("foot" + n, [x, x + (i * .5, .62, -1.4), x + (i * .8, .0, -2.8)], [1.5, 1.2, 1.3], hide(None, .54, lambda q: .55 + 0 * q.v, .5, joints=(.4,), sores=0, res=4), [1.4, 1.35, 1.1], 6, up, (.8, .8)); y = x + (i * .8, .05, -2.6); B.loft("foot" + n, [y, y + (i * .3, .25, -1.4), y + (i * .4, -.9, -2.9)], [1.0, .85, .08], nail(), [1.2, 1.0, .1], 4, up)
    # ---- head
    S.add("head", "neck2", h(0, 2.4, 4.6), h(0, .5, -10), TILT @ V(0, 1, 0)); S.add("jaw", "head", h(*HINGE), jw(0, -10.3, -13), TILT @ V(0, 1, 0)); Hu, Hf = TILT @ V(0, 1, 0), TILT @ V(0, 0, -1)
    z = lambda *w: [x * Z_ for x in w]; bone0 = deadbone if phase == 3 else goredbone; rm, gm, tooth_ = soiled(deadbone(), .5) if phase == 3 else raw(.14), gumpaint(), soiled(ivory(), .42)
    B.loft("head", [h(0, 2.2, 5.6), h(0, 3.0, 2.2), h(0, 2.7, -1.6), h(0, 1.6, -4.8), h(0, .5, -8), h(0, -.5, -11.0)], z(5.4, 8.0, 8.2, 4.4, 3.9, 3.0), rm, z(5.2, 7.0, 6.8, 5.2, 3.8, 2.4), 9, Hu, (.8, .7), smooth=7)
    for s in (-1, 1):
        o = 0 if whole else .35 * s; B.loft("head", [h(4.4 * s, 1.0, .8), h(4.7 * s, -.4 + o, -2.6), h(2.9 * s, -.9, -6.0)], z(1.9, 1.9, 1.2), rm, None, 6, TILT @ V(s, 0, 0), smooth=5); c = h(s * 3.30, 1.75 + o, -3.05); n = "R" if s < 0 else "L"; r = 1.46 * Z_; look_ = unit(TILT @ V(s * .20, 0, -1)); X = unit(np.cross(Hu, look_)) * -1; Y = np.cross(look_, X); Y = Y if Y @ Hu > 0 else -Y
        deep_ = 1.5 if phase == 3 else 2.5; rim = [c + look_ * deep_ * Z_ + (X * math.sin(t) + Y * math.cos(t)) * (2.0 if phase == 3 else 2.25) * Z_ for t in np.arange(6) * math.pi / 3]; mid_ = [c + look_ * .5 + (X * math.sin(t) + Y * math.cos(t)) * 2.0 * Z_ for t in np.arange(6) * math.pi / 3]; end_ = [c - look_ * 1.1 + (X * math.sin(t) + Y * math.cos(t)) * .7 * Z_ for t in np.arange(6) * math.pi / 3]
        if phase == 3:                                                                         # the bare skull: a slanting orbit grown into brow, cheek and nose, with nothing in it
            bn_ = soiled(deadbone(), .4); t_ = np.linspace(0, 2 * math.pi, 13); B.loft("head", [c + look_ * (1.0 - .7 * (math.sin(t) * s > 0) * abs(math.sin(t))) * Z_ + (X * (math.sin(t) * 2.15 - .2 * s) + Y * (math.cos(t) * 1.75 + .55 * s * math.sin(t))) * Z_ for t in t_], np.array([1.0 + .75 * max(0, math.cos(t)) for t in t_]) * Z_, bn_, np.array([2.8] * 13) * Z_, 6, look_, solid=False)
            B.loft("head", [h(.4 * s, 3.4, -5.2), h(2.8 * s, 4.5, -4.0), h(5.2 * s, 4.0, -2.0), h(5.6 * s, 2.2, 1.0)], z(1.6, 2.4, 2.4, 2.2), bn_, z(2.6, 3.6, 4.2, 3.2), 7, Hu, (1, 1), smooth=8, solid=False); B.loft("head", [h(2.0 * s, -.5, -7.0), h(3.7 * s, -.9, -5.0), h(5.4 * s, -.3, -2.4), h(5.6 * s, -.5, .6), h(4.6 * s, -.2, 2.6)], z(2.6, 2.6, 2.2, 1.3, 1.3), bn_, z(1.5, 1.5, 1.4, 1.0, 1.0), 6, Hu, (1, 1), smooth=9, solid=False)
            B.loft("head", [h(.2 * s, .9, -5.4), h(1.3 * s, .2, -7.6), h(1.9 * s, -1.0, -9.6), h(1.2 * s, -2.0, -11.2)], z(2.6, 2.9, 2.6, 1.6), bn_, z(2.6, 3.4, 3.4, 2.2), 7, Hu, (1, 1), smooth=8, solid=False); B.loft("head", [h(.62 * s, .1, -10.9), h(.7 * s, -.7, -11.9)], z(.9, .7), black(), z(1.8, 1.2), 5, Hf, (1, 1), solid=False)
        for A_, B_ in ((rim, mid_), (mid_, end_)):                                              # the socket: a pit whose walls look inwards
            for i in range(6): K_ = (A_[i], A_[(i + 1) % 6], B_[(i + 1) % 6], B_[i]); m_ = sum(K_) / 4; B.face("head", K_, m_ * 2 - (c + look_ * (1.5 if A_ is rim else 0)), soiled(mat(lambda q: shade(hexs("060203", "16060a", "340b10", "5a1518"), .85 * (1 - q.v) * (A_ is rim) + (fractal(q.P, 1.3, 441) - .5) * .6), 3, True), 0), lambda u, v: NS(N=np.broadcast_to(-look_, u.shape + (3,)).copy(), s=v, v=v, L=1.0, th=u, W=1.0, l=np.stack((u, v, u), -1), seed=0, end=False, u=v), 3)
        S.add("eye" + n, "head", c, c + look_ * r, Hu); t = np.array((0, .4, .72, .92, 1.0)); phase != 3 and B.loft("eye" + n, [c + look_ * r * k for k in t], [2 * r * math.sqrt(max(0, 1.0004 - k * k)) for k in t], eyepaint(c, r, np.stack((X, Y, look_), 1), s > 0 and not whole), None, 8, Hu, solid=False, res=8)
    # ---- the jaw: flayed. Two bare half-jaws that were never joined at the chin and part when he opens wide, torn chewing muscle, a throat hanging open behind
    gore, gum_, flesh_, deep = soiled(bone0(), .55), soiled(gumpaint(dark=.22), .6), raw(.44), raw(.20); J_ = lambda x, y, w: jw(x, y, w)
    U = [(-3.2, -1.3, -2.2), (-2.8, -1.8, -6.4), (-1.6, -2.1, -10.0), (0, -2.3, -11.0), (1.6, -2.1, -10.0), (2.8, -1.8, -6.4), (3.2, -1.3, -2.2)]; B.loft("head", [h(*p) for p in U], z(1.3, 1.5, 1.6, 1.5, 1.6, 1.5, 1.3), gum_, z(2.4, 2.0, 2.3, 2.0, 2.3, 2.0, 2.4), 6, -Hu, (1, 1), smooth=10)
    B.loft("head", [h(0, 1.0, -1.0), h(0, -1.6, -1.6), h(0, -2.0, -7.6)], z(6.4, 5.6, 3.0), deep, z(2.4, 1.6, 1.0), 6, Hf, smooth=4)                                                      # roof of the mouth
    B.loft("jaw", [jw(0, -2.2, .4), jw(0, -5.4, -.2), jw(0, -8.4, -3.0)], z(5.6, 6.0, 4.6), black(), z(1.6, 1.8, 1.4), 6, Hf, smooth=4)
    B.loft("jaw", [jw(.1, -8.2, -4.2), jw(-.2, -9.9, -2.4), jw(0, -9.6, -.2), jw(0, -7.4, 2.4), jw(0, -3.6, 4.4), jw(0, .2, 5.4)], z(2.2, 4.4, 5.2, 5.4, 5.0, 3.6), torn(.34, .16), z(1.0, 2.2, 3.2, 3.6, 3.4, 2.6), 8, [-Hu, -Hu, -Hu, -Hf, -Hf, -Hf], (1, .6), smooth=9, form=lambda v, th: 1 + .10 * math.sin(v * 44) * (abs(th) < 1.2) + .10 * math.sin(th * 3 + v * 9))   # the sagging throat: closes the back, ringed like a windpipe
    for x, y0, w0 in ((-2.6, 3.4, 3.4), (-1.0, 4.6, 3.8), (.8, 4.8, 3.8), (2.5, 3.6, 3.4), (-3.6, .6, 3.0), (3.6, .8, 3.0)):                                                            # cords of the nape, torn off the shoulders
        e = h(x * .62, y0 * .55 - .2, 9.6 + .8 * math.sin(x * 5)); B.loft("head", [h(x, y0, w0), h(x * .92, y0 * .9, 6.4), e], z(2.3, 1.9, .9), raw(.40 + .05 * math.sin(x * 9)), z(1.8, 1.5, .7), 5, Hu, (0, 0), smooth=4)
    row = {}
    for s in (-1, 1):
        n = "R" if s < 0 else "L"; q = "jaw" + n; S.add(q, "jaw", jw(4.2 * s, -1.0, -.2), jw(1.0 * s, -10.6, -13.4), Hu); X = TILT @ OPEN @ V(s, 0, 0); m = lambda x, y, w: jw(x * s, y, w)
        B.loft(q, [m(4.2, -.6, .1), m(4.4, -3.2, -.5), m(4.7, -6.2, -.5), m(4.6, -8.4, -1.6)], z(3.0, 3.0, 4.0, 3.0), gore, z(1.1, .8, .9, 1.4), 6, X, (1, 0), smooth=6)                       # the upright blade
        B.loft(q, [m(4.6, -6.4, .2), m(4.9, -8.0, 1.7), m(4.8, -9.0, 2.8)], z(1.8, 1.3, .2), gore, z(1.2, .9, .2), 5, X, (1, 0)); B.loft(q, [m(4.3, -2.6, -1.4), m(4.2, -.6, -2.7), m(4.1, .5, -3.4)], z(1.6, 1.1, .15), gore, z(.9, .7, .15), 5, X)            # hooks at the corner and the top
        P_ = [m(4.7, -7.4, -.9), m(4.35, -8.9, -3.6), m(3.5, -9.9, -7.0), m(2.35, -10.6, -10.4), m(1.15, -10.7, -13.0), m(.75, -9.7, -14.4)]; wd = lambda v, th: 1 + .13 * math.sin(v * 23 + s) * (abs(th) > 1.8) + .08 * math.sin(v * 41 + 2 * th)
        B.loft(q, P_, z(1.3, 1.4, 1.5, 1.6, 1.5, .5), gore, z(3.0, 2.7, 2.3, 2.3, 2.0, .6), 7, Hu, (.6, 1), smooth=11, form=wd); up_ = lambda p, k: p + TILT @ OPEN @ V(0, 1, 0) * k * Z_
        B.loft(q, [up_(P_[1], 1.0), up_(P_[2], 1.0), up_(P_[3], .95), up_(P_[4], .8)], z(1.35, 1.5, 1.6, 1.0), gum_, z(1.0, 1.1, 1.2, .8), 5, Hu, (1, 1), smooth=7)
        B.loft(q, [m(3.3, -7.9, -3.2), m(2.8, -9.2, -6.2), m(2.0, -9.9, -9.4), m(1.3, -10.2, -11.8)], z(2.2, 2.4, 1.7, .8), gum_, z(1.0, 1.1, 1.0, .6), 6, Hu, (1, 1), smooth=6)                       # each keeps its own half of the floor of the mouth
        for i, (x, y, w, L, dw) in enumerate(((2.0, -8.8, -4.4, 2.6, 1.0), (1.7, -9.3, -6.4, 4.6 if s > 0 else 3.0, 1.1), (1.2, -9.9, -8.6, 2.4 if s > 0 else 5.2, .9), (.7, -10.3, -10.8, 3.4, .8))): p = m(x, y, w); B.sheet(q, (p + (0, 0, -dw), p + (0, 0, dw), p + (-.5 * s, -L, dw * .6), p + (-.3 * s, -L, -dw * .5)), shred(.46), 4, (s, 0, 0))     # and the rags of where it was one
        # chewing muscle, torn through: one stump hangs from the cheek, the other stands on the jaw and slides behind it
        B.loft("head", [h(4.7 * s, .9, -2.6), h(5.3 * s, -1.6, -2.4), h(5.4 * s, -4.4, -1.5), h(5.2 * s, -6.6, -.9)], z(3.2, 3.6, 2.8, .7), torn(.50, .30), z(1.3, 1.5, 1.1, .4), 6, TILT @ V(s, 0, 0), (1, 0), smooth=6); B.loft(q, [m(4.9, -8.2, -1.2), m(5.0, -6.0, -1.3), m(4.7, -3.6, -1.6), m(4.4, -1.8, -1.8)], z(3.6, 3.3, 2.4, .6), torn(.36, .22), z(1.2, 1.3, .9, .4), 6, X, (1, 0), smooth=5)
        for x, w, L, dx in ((3.3, -5.0, 4.4, .2), (2.2, -9.4, 3.2, -.3), (1.2, -12.6, 5.4, .1)):                                                                                     # meat still clinging under the bone
            p = m(x + 1.0 * (w > -6), -10.4 + .16 * (w + 10) * (w > -10), w); B.loft(q, [p, p + (dx, -L * .4, .3), p + (dx * 2.4, -L * .8, .1), p + (dx * 2, -L, .3)], z(1.3, .8, .55, .1), torn(.42, .12), z(.6, .45, .35, .1), 5, Hf)
        B.loft("jaw", [m(4.0, -8.6, -2.6), m(3.4, -9.8, -5.0), m(2.2, -10.2, -8.2)], z(2.6, 2.4, 1.0), torn(.38, .40), z(.5, .5, .4), 5, Hu, smooth=4, solid=False)
        for i, (x, w, L) in enumerate(((3.1, -3.4, 2.4), (2.95, -6.2, 3.0), (2.3, -8.6, 2.2))): p = h(x * s, -2.6, w); B.sheet("head", (p + (0, 0, -.9), p + (0, 0, .9), p + (.25 * s, -L, .7), p + (.2 * s, -L, -.6)), shred(.52), 4, (s, 0, 0))                        # what is left of the lips
    def fang(bone, at, x, y, w, dx, dy, dz, r, hook=.9): a = V(x, y, w); g_ = abs(dy) > 3.6; B.loft(bone, [at(*(a + V(dx, dy, dz) * t + V(0, 0, -hook * abs(dy) / 5) * math.sin(math.pi * t))) for t in ((-.10, .30, .70, 1) if g_ else (-.12, .5, 1))], [r * Z_ * k for k in ((1.12, .92, .55, .05) if g_ else (1.1, .72, .06))], tooth_, None, 5 if g_ else 4, Hf, solid=False)
    # a pattern first, then the disorder: each lower tooth between two upper ones, lengths and leans that do not match, one snapped
    for s in (-1, 1):
        o = .5 * s; fang("head", h, 1.95 * s, -2.7, -9.8, .7 * s, -6.6 - o, -.5, 1.6, 1.2); [fang("head", h, x * s, -2.5, w, dx * s, -L, dz, r) for x, w, L, dx, dz, r in ((.5, -11.1, 2.6 + o, .1, -.6, .95), (1.2, -10.9, 1.7, .4, -.8, .75), (2.65, -8.4, 3.4 - o, .5, -.2, 1.05), (2.85, -6.9, 1.9, .1, .3, .8), (3.0, -5.4, 3.7 + o, .6, -.3, 1.05), (3.15, -4.0, 1.8, .2, .4, .8), (3.2, -2.8, 2.6, .5, 0, .9))]
        fang("jaw" + n if False else ("jawR" if s < 0 else "jawL"), jw, 2.45 * s, -9.6, -11.2, .8 * s, 6.4 - o, -1.0, 1.5, 1.1); [fang("jawR" if s < 0 else "jawL", jw, x * s, y, w, dx * s, L, dz, r) for x, y, w, L, dx, dz, r in ((.85, -9.7, -14.0, 3.4 + o, -.1, -1.1, .95), (1.45, -9.8, -12.7, 2.2, .5, -1.2, .8), (3.0, -9.2, -9.2, 2.3, .6, -.2, .85), (3.4, -8.9, -7.6, 4.0 + o, .7, -.6, 1.1), (3.75, -8.5, -6.0, 2.0, .3, .3, .85), (4.05, -8.1, -4.5, 3.0 - o, .6, -.4, 1.0), (4.3, -7.5, -3.1, 1.9, .3, .2, .8))]
    for i in range(7): a_ = -2.4 + i * .8; fang("jaw", jw, 1.9 * math.sin(a_), -6.0 + 1.6 * math.cos(a_), -2.0, -.9 * math.sin(a_), -1.1 * math.cos(a_), -1.2, .55)                              # and a second mouth in the throat
    for s, turns, L in (((-1, 1.7, 31.0), (1, 1.7, 31.0)) if whole else ((-1, 2.4, 25.8), (1, 2.15, 22.4))):
        b0 = H + V(s * 3.3, 5.0, 1.2) * Z_; ax = unit(V(s * .55, .78, .30)); e1 = unit(np.cross(ax, V(0, 0, 1))); e2 = np.cross(ax, e1); T = np.linspace(0, 1, 15 if LEAN else 21); P = [TILT @ (b0 + ax * L * t + V(s * 2.5 * t * t, 0, 4.5 * t * t) + (e1 * math.cos(s * t * turns * 2 * math.pi) + e2 * math.sin(s * t * turns * 2 * math.pi)) * 1.9 * math.sin(math.pi * min(1, t * 1.15)) - H) + H for t in T]; P = curve(P, len(T)); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        W = [(3.6 - 3.5 * t ** .85) * (1.15 if whole else 1) for t, r_ in zip(T, run)]
        if phase == 3 and s > 0: P, W = P[:len(T) * 3 // 7], W[:len(T) * 3 // 7]; B.loft("head", [P[-1], P[-1] + unit(P[-1] - P[-2]) * 1.6 + (.4, 0, 0), P[-1] + unit(P[-1] - P[-2]) * 3.6 + (.2, .4, 0)], [W[-1] * .8, W[-1] * .5, .15], soiled(deadbone(), .3), None, 5, fr)        # snapped, the core showing
        B.loft("head", P, W, hornpaint(), None, 6, fr)
        B.loft("head", [TILT @ (b0 - ax * 1.6 - H) + H, TILT @ (b0 + ax * .2 - H) + H, TILT @ (b0 + ax * 1.5 - H) + H], [5.2, 5.0, 3.9], raw(.36), None, 8, fr, solid=False)
    slime = mat(lambda q: over(shade(hexs("4a0a0d", "7c1a1a", "b0443a", "dba08a"), .55 + .5 * (smooth(q.P, .6, 95) - .5)), (255, 236, 226), (q.N @ np.array((-.33, .8, -.5)) > .45) * .5), 5)
    for k, (bn, p, L) in enumerate((("head", h(-2.5, -9.0, -10.6), 7.0), ("jawL", jw(1.3, -11.6, -13.2), 8.0), ("jawR", jw(-3.2, -11.0, -7.6), 6.0))):
        par, names = bn, []; [names.append(S.add(f"drool{k + 1}{'ab'[i]}", par if i == 0 else names[-1], p, p + (0, -L, 0))) for i in range(1)]
        for i, nm in enumerate(names): B.loft(nm, [p + (0, -L * t, 0) for t in (0, .45, .88, 1)], [.5, .22, .62, .1], slime, None, 4, fr, solid=False)
        B.chains.append(names)
    # ---- the bowels. Rings are in the shape: each swelling closes on the next
    def bowel(bone, pts, w, k, taper=1.0, F=(0, .2, 1), ends=(1, 1), part=None, per=1.8 if LEAN else 1.35, sides=5, cap=1, full=False):
        if bone == "head": per, sides, cap = 1.38, min(sides, 6), 1                              # the face keeps its coils
        per_ = per * w * (1 + taper) / 2; Q = curve(pts, 90); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(1, round(run[-1] / per_)); per_ = run[-1] / n; t = np.sort(np.r_[np.arange(n + 1), np.arange(n) + .27, np.arange(n) + .73] if full else np.r_[np.arange(n + 1), np.arange(n) + .5]) * per_; P = np.stack([np.interp(t, run, Q[:, i]) for i in range(3)], 1); f = t / run[-1]
        w_ = w * (1 - (1 - taper) * f) * np.where(np.abs(t / per_ - np.round(t / per_)) < .01, .80, 1.05 if full else 1.10); rg = np.random.default_rng(int(abs(P[0] @ (17., 31., 47.)) * 100) + n); lump = np.repeat(rg.uniform(.80, 1.20, n + 1), 3 if full else 2)[:len(t)]; pinched = np.abs(t / per_ - np.round(t / per_)) < .01; w_ = w_ * np.where(pinched, rg.uniform(.78, 1.02, len(t)), lump); P = P + rg.normal(0, .055, P.shape) * w * (~pinched)[:, None]                 # no two swellings alike, or it is a toy
        B.loft(bone, P, w_, bowelpaint((.66, .52, .40)[k], per_), None, sides, F, ends, cap=cap)
    def strand(name, par, pts, w, k, n, taper=.5, F=(0, 0, -1)):
        if phase == 3 and par == "head": return
        Q = curve(pts, n * 12 + 1); W = lambda t: w * (1 - (1 - taper) * t); names = []
        for i in range(n): b = f"{name}{i + 1}"; S.add(b, par, Q[i * 12], Q[(i + 1) * 12], F); par = b; names.append(b); bowel(b, Q[max(0, i * 12 - (2 if i else 0)):(i + 1) * 12 + 1:2], W(i / n), k, W((i + 1) / n) / W(i / n), F, (.7, 1), cap=2 if i == n - 1 else 1, sides=6)
        B.chains.append(names); return names
    ring = lambda s: [(s * .5, 5.9, -4.6), (s * 2.6, 6.5, -4.6), (s * 5.7, 5.2, -3.6), (s * 6.5, 1.9, -3.8), (s * 5.4, -1.1, -5.2), (s * 3.1, -1.3, -6.9), (s * 1.5, .6, -7.5), (s * 1.3, 3.4, -6.9)]
    for s, k in ((-1, 0), (1, 0)): bowel("head", [h(*p) for p in ring(s)], 2.5 * Z_, k, F=Hf, sides=7, full=True)
    bowel("head", [h(*p) for p in ((-5.8, 5.4, -.4), (-3.2, 7.4, -1.2), (0, 7.7, -2.0), (3.2, 7.4, -1.2), (5.8, 5.4, -.4))], 2.6 * Z_, 1, F=Hf, sides=7, full=True); bowel("head", [h(*p) for p in ((-6.0, 3.0, 1.6), (-4.0, 6.6, 1.8), (0, 7.4, 1.4), (4.0, 6.6, 1.8), (6.0, 3.0, 1.6))], 2.5 * Z_, 0, F=Hf, sides=6, full=True); bowel("head", [h(*p) for p in ((-2.6, -1.0, -8.4), (-1.3, 1.7, -8.8), (1.3, 1.7, -8.8), (2.6, -1.0, -8.4))], 2.0 * Z_, 1, F=Hf); bowel("head", [h(*p) for p in ((-2.4, -1.4, -10.4), (0, 0, -11.9), (2.4, -1.4, -10.4))], 1.8 * Z_, 0, F=Hf)
    S_ = lambda x, y, w, dx, L, fwd=1.2: [h(x, y, w), h(x + dx * .6, y - L * .3, w - fwd), h(x + dx, y - L * .68, w - fwd * .6), h(x + dx * .8, y - L, w + .8)]
    strand("cordA", "head", S_(-5.6, -1, -5.0, -1.8, 17), 2.0 * Z_, 0, 4, F=Hf); strand("cordB", "head", S_(5.7, -1, -5.0, 1.6, 14), 2.0 * Z_, 1, 3, F=Hf); strand("cordC", "head", S_(-2.6, -1, -10.2, -2.2, 10), 1.5 * Z_, 1, 2, F=Hf); strand("cordD", "head", S_(2.6, -1, -10.2, 2.2, 8), 1.5 * Z_, 0, 2, F=Hf)
    # the tongue: out through the gap between the halves and hanging under them, ripped lengthwise; one strip is held by a thread
    def tonguepaint(hole):
        def f(q):
            c = shade(hexs("26090d", "5a1c26", "8a3a40", "ab5f58", "c49a82"), .62 + (fractal(q.P, 1.5, 91) - .5) * 1.1 + .14 * q.N[..., 2]); c = over(c, (150, 132, 92), np.clip((smooth(q.P, 1.1, 93) - .60) * 5, 0, 1) * .55 * (np.abs(q.th) < 1.4)); cut = np.abs(smooth(q.P * (1, .45, 1), 1.5, 94) - .5); c = over(c, (128, 12, 12), np.clip(1 - cut / .06, 0, 1) * .9); c = over(c, (12, 2, 3), np.clip(1 - cut / .022, 0, 1))
            return put(c, smooth(q.P * (1.2, .5, 1.2), 1.0, 95) < hole * np.clip(q.v * 1.6 - .1, 0, 1) + .01, NOT)
        return soiled(mat(f, 4.4), .45)
    r0 = jw(.2, -9.8, -8.2); P = [jw(0, -5.8, -1.4), jw(.1, -7.4, -4.8), jw(.2, -8.6, -7.2), r0 + (0, -2.4, -.5), r0 + (.4, -6.0, -.1), r0 + (.2, -9.4, .2)]; Q = curve(P, 49); Tw = lambda t: float(np.interp(t, (0, .3, .55, .8, 1), z(3.0, 3.4, 4.1, 3.9, 3.0))); par, names = "jaw", []; ragged = lambda v, th: 1 + .16 * math.sin(v * 9 + 2.1 * th) + .10 * math.sin(v * 23 + th)
    for i in range(4): b = f"tongue{i + 1}"; S.add(b, par, Q[i * 12], Q[(i + 1) * 12], Hf); par = b; names.append(b); j = np.arange(i * 12, (i + 1) * 12 + 1, 4); B.loft(b, Q[j], [Tw(k / 48) for k in j], tonguepaint(.10 + .10 * i), [Tw(k / 48) * (.42 - .003 * k) for k in j], 7, Hf, (1, 1), solid=False, form=ragged)
    e = Q[-1]; ends = [(-.95, 5.4, 1.9, "tongueR"), (.85, 3.0, 1.7, "tongueL")]; B.chains.append(names)
    for x, L, w_, nm in ends:
        par, nn = "tongue4", []; pts = curve([e + (x * .8, .8, 0), e + (x * 1.5, -L * .5, -.4), e + (x * 1.3, -L, .3)], 13)
        for i in range(2): b = f"{nm}{i + 1}"; S.add(b, par, pts[i * 6], pts[(i + 1) * 6], Hf); par = b; nn.append(b); j = np.arange(i * 6, (i + 1) * 6 + 1, 2); B.loft(b, pts[j], [w_ * Z_ * (1 - .85 * (k / 12) ** 1.8) for k in j], tonguepaint(.32), [w_ * Z_ * .42 * (1 - .8 * (k / 12) ** 1.8) for k in j], 5, Hf, (1, 1), solid=False, form=ragged)
        B.chains.append(nn)
    p0 = Q[26] + (1.7 * Z_, 0, 0); S.add("tonguerag1", "tongue2", p0, p0 + (1.0, -1.6, 0), Hf); S.add("tonguerag2", "tonguerag1", p0 + (1.0, -1.6, 0), p0 + (1.2, -6.6, .2), Hf); B.loft("tonguerag1", [p0, p0 + (1.0, -1.6, 0)], [.7, .3], torn(.5, .1), None, 4, Hf, solid=False); B.loft("tonguerag2", [p0 + (1.0, -1.4, 0), p0 + (1.3, -2.8, 0), p0 + (1.0, -4.8, .1), p0 + (1.2, -6.6, .2)], [.3, 1.7, 1.5, .15], tonguepaint(.22), [.3, .7, .6, .1], 5, Hf, solid=False, form=ragged); B.chains.append(["tonguerag1", "tonguerag2"])
    # wound round the limbs, piece by piece, so that each belongs to one bone
    def wind(p, q, r, turns, n, start, grow=0.):
        v = q - p; u = unit(v); e = unit(np.cross(u, V(0, 0, 1) if abs(u[2]) < .8 else V(1, 0, 0))); g = np.cross(u, e); return [p + v * t + (e * math.cos(start + t * turns * 2 * math.pi) + g * math.sin(start + t * turns * 2 * math.pi)) * (r + grow * t) for t in np.linspace(0, 1, n)]
    if not whole:
        a, c, d = arms[-1]; bowel("upperR", wind(a + (c - a) * .12, c - (c - a) * .06, 2.0, 1.2, 14, 1.0), 2.2, 0); bowel("foreR", wind(c + (d - c) * .04, c + (d - c) * .80, 1.95, 2.0, 24, .4, -.55), 2.3, 1, .72); a, c, d, e = arms[1]; bowel("upperL", wind(a + (c - a) * .12, c - (c - a) * .05, 1.95, 1.5, 16, 2.0), 2.2, 1); bowel("midL", wind(c + (d - c) * .1, c + (d - c) * .9, 1.8, .9, 9, 1.0), 1.9, 0); bowel("foreL", wind(d + (e - d) * .06, d + (e - d) * .82, 1.8, 1.4, 16, 0., -.5), 2.1, 0, .72)
    for s in (-1, 1): hp, kn, *_ = legs[s]; bowel("thigh" + ("R" if s < 0 else "L"), wind(hp + (kn - hp) * .14, hp + (kn - hp) * .88, 2.7, 1.15, 13, 1.0 * s, -.7), 2.4, 0 if s > 0 else 1, .8)
    for s in (-1, 1): X = wrong((s * 4, 48, 1)); a = arms[s][0]; b = arms[s][1]; bowel("clav" + ("R" if s < 0 else "L"), [X, (X + a) / 2 + (0, 2.0, 0), a + (b - a) * .1 + unit(np.cross(b - a, V(0, 0, 1))) * 1.6], 2.3, 0 if s < 0 else 1)
    w = lambda *P: [wrong(p) for p in P]; bowel("chest", w((-4, 48, 1), (-6, 45.4, -4.6), (-1, 40.4, -2.4), (5.8, 36.6, 1), (4.8, 33.6, 7.6)), 2.6, 0, F=fr); bowel("spine", w((4.8, 33.8, 7.4), (0, 32, 10.0), (-3.4, 31, 7.0), (-4.4, 29, 3)), 2.4, 0, F=fr); bowel("hips", w((-4.5, 29.2, 3.2), (-3.0, 27.4, .4), (0, 26, -.4), (3.4, 27, 1.6)), 2.5, 0, F=fr); bowel("chest", w((4, 48, 1), (6.6, 44, 7), (0, 39.5, 10), (-6.6, 36, 6.4), (-4.6, 33.4, 2.0)), 2.6, 2)
    p = wrong((0, 26, -.6)); strand("gut", "hips", [p, p + (-1.6, -5, -1.4), p + (.6, -10, -1.6), p + (-.8, -15, -1.8)], 2.4, 1, 3, .6)
    if phase in (2, 3):                                                                        # the belly let go
        for k_, (nm, x, L, w0, c0) in enumerate((("gutB", 3.0, 23, 3.1, 0), ("gutC", -3.4, 17, 2.7, 1), ("gutD", 1.0, 12, 2.9, 2)) if phase == 2 else (("gutB", 2.6, 19, 2.4, 1),)): p = wrong((x, 33, 1.0)); strand(nm, "chest", [p, p + (x * .25, -L * .25, -3.4 - k_), p + (x * .55, -L * .6, -3.0 + k_), p + (x * .2, -L, -2.0)], w0, c0, 5 if L > 15 else 3, .7)
    if whole:
        for s in (-1, 1): bowel("chest", [V(s * x, y, z_) for x, y, z_ in ((2.0, 53.5, 3.0), (7.5, 53.6, -1.5), (9.6, 48.5, -7.6), (6.0, 42.5, -9.6), (1.6, 40.0, -8.2))], 3.0, 0, F=fr); bowel("chest", [V(s * x, y, z_) for x, y, z_ in ((5, 53, 5), (11, 47, 7.4), (11.8, 40.5, 3.0), (8.6, 36.5, -3.4), (2.5, 35.2, -6.0))], 2.6, 1, F=fr); bowel("hips", [V(s * x, y, z_) for x, y, z_ in ((.4, 31, -2.2), (5, 31.5, -1.0), (8, 28.5, 2.6), (6, 26, 7.5))], 2.8, 2 if s > 0 else 0, F=fr)        # a mantle and a girdle of his own bowels, worn
    if phase == 3:
        B.ties = [("foreR", arms[-1][1] * .06 + arms[-1][2] * .94, arms[-1][2] - arms[-1][1], 2.1), ("foreR", arms[-1][1] * .97 + arms[-1][2] * .03, arms[-1][2] - arms[-1][1], 2.6), ("neck1", u(.73), u(.76) - u(.70), 4.2), ("chest", u(.55), u(.58) - u(.52), 4.6), ("hips", u(.16), u(.20) - u(.12), 5.0), ("shinL", legs[1][1] * .94 + legs[1][2] * .06, legs[1][2] - legs[1][1], 2.6)]
        for bn, c, d, w_ in B.ties: d = unit(d); B.loft(bn, [c - d * 1.5, c - d * .5, c + d * .6, c + d * 1.5], [w_ * .8, w_ * 1.15, w_ * 1.05, w_ * .7], dark(), None, 7, fr if abs(d[2]) < .8 else up, (.7, .7), solid=False)                                        # where the shadow holds him
    if phase == 3: bones_only(S, B, C, W_, D_, F_, arms, legs)
    if whole: strength(S, B, arms, legs); anatomy(S, B, arms, legs)
    if phase > 1: hinges(S, B, arms, legs)
    if phase == 2:                                                                             # bowels that burst as they fell, and the skin that came off with them
        at_ = lambda b, t=.6: S[b]["head"] * (1 - t) + S[b]["tail"] * t; burstings(B, [("gutB2", at_("gutB2"), (.2, .1, -1), 2.6, 6.5), ("gutB4", at_("gutB4"), (.4, 0, -1), 2.2, 5.5), ("gutC2", at_("gutC2"), (-.4, .1, -1), 2.3, 6.0), ("gutD2", at_("gutD2"), (.1, .1, -1), 2.3, 5.0), ("chest", wrong((2.4, 35.0, -4.2)), (.3, .2, -1), 2.6, 7.0), ("hips", wrong((-2.8, 28, -3.2)), (-.5, .2, -1), 2.3, 6.5), ("head", h(-3.6, 6.9, -2.6), (-.4, .5, -1), 1.9, 4.6)])
        for bn, p, d, L, sd in (("chest", wrong((-6.0, 41, 1)), (.3, 0, 2.6), 10.5, 1), ("chest", wrong((6.0, 40, 2)), (.3, 0, 2.4), 9.0, 1), ("chest", wrong((-1, 35.6, 8.6)), (2.8, 0, .3), 9.0, 0), ("hips", wrong((3.6, 28.4, 5.0)), (.4, 0, 2.2), 9.5, 1), ("hips", wrong((-3.8, 28, 4.6)), (.4, 0, 2.0), 7.5, 1), ("upperR", arms[-1][0] * .45 + arms[-1][1] * .55, unit(arms[-1][1] - arms[-1][0]) * 3.0, 8.0, 1), ("foreL", arms[1][2] * .55 + arms[1][3] * .45, unit(arms[1][3] - arms[1][2]) * 2.2, 6.0, 1)): d = V(*d); B.sheet(bn, (p - d, p + d, p + d * .60 + (.4, -L, .4), p - d * .65 + (.3, -L * .9, .3)), ragpaint(.60), 4, (1, 0, 0) if sd else (0, 0, 1))
    if phase == 3:                                                                             # the tar hangs from every hole it came out of
        B.ooze = [(h(3.3, .6, -4.2), "head", 5.5, 1.5), (h(-3.3, .6, -4.2), "head", 7.0, 1.5), (h(.4, -.6, -11.2), "head", 4.0, 1.0), (jw(3.6, -10.6, -5.0), "jawL", 6.0, 1.2), (jw(-3.0, -10.8, -8.0), "jawR", 5.0, 1.1), (wrong((4.0, 38, -2)), "chest", 7.0, 1.5), (wrong((-4.6, 36, 0)), "chest", 9.0, 1.6), (wrong((0, 41, 6.5)), "chest", 6.0, 1.4), (wrong((-3, 26.4, 0)), "hips", 7.5, 1.5), (wrong((3.6, 26.6, 5)), "hips", 6.0, 1.4), (arms[1][0] + (arms[1][1] - arms[1][0]) * .42, "upperL", 6.5, 1.5), (legs[-1][0] + (legs[-1][1] - legs[-1][0]) * .42, "thighR", 7.0, 1.7), (arms[-1][1] + (0, -.4, 0), "upperR", 6.0, 1.3)]
        for k, (p, bn, L, w_) in enumerate(B.ooze): B.lean(bn, [p + (0, .7, 0), p + (.2 * math.sin(k), -L * .22, .1), p + (0, -L * .62, 0), p + (.1, -L * .86, 0), p + (.1, -L, 0)], [w_ * .9, w_ * .8, w_ * .34, w_ * .50, .08], dark(), None, 5, fr, solid=False)
    if phase == 0: B.mute = False; old_bones(S, B, C, W_, D_, F_, arms, legs); B.mute = True
    film_ = lambda hole: mat(lambda q: put(over(shade(hexs("2a1a0e", "5e4a26", "988454", "c9bc88"), .5 + (fractal(q.P, 2.2, 311) - .5) * 1.5), (96, 10, 12), (np.abs(smooth(q.P, 1.6, 313) - .5) < .035) * .9), fractal(q.P, 1.9, 315, 3) < hole * (.55 + .75 * q.v), NOT), 4)        # the thin skin that held it all together
    for bn, p, d, L, sd in () if phase > 2 else (("head", h(-3.4, -1.6, -6.6), (1.5, .2, -.4), 5.0, 0), ("head", h(3.6, -1.4, -6.2), (1.4, -.2, .8), 3.8, 0), ("head", h(-6.2, 2.0, -1.0), (.3, 0, 1.9), 7.5, 1), ("head", h(6.2, 2.0, -.6), (.3, 0, 1.8), 6.0, 1), ("chest", wrong((-5.6, 37, 0)), (1.8, 0, .4), 7.0, 0), ("chest", wrong((4.2, 36, -1)), (1.7, 0, .2), 5.0, 0), ("hips", wrong((-3.4, 26.4, -.6)), (1.7, 0, -.2), 7.5, 0), ("hips", wrong((3.2, 26.6, 0)), (1.6, 0, .3), 5.6, 0), ("upperR", arms[-1][0] * .55 + arms[-1][1] * .45, unit(arms[-1][1] - arms[-1][0]) * 2.4, 7.0, 1), ("upperL", arms[1][0] * .5 + arms[1][1] * .5, unit(arms[1][1] - arms[1][0]) * 2.2, 5.0, 1), ("foreL", arms[1][2] * .6 + arms[1][3] * .4, unit(arms[1][3] - arms[1][2]) * 1.9, 5.2, 1)): d = V(*d); B.sheet(bn, (p - d, p + d, p + d * .45 + (.3, -L, .3), p - d * .5 + (.2, -L * .92, .2)), film_(.52), 4, (1, 0, 0) if sd else (0, 0, -1))
    if phase == 1:
        muckp = soiled(mat(lambda q: put(muckcolour(q.P, q.N, .06), smooth(q.P, .8, 671) < .10 + .25 * np.clip(q.v - .75, 0, 1), NOT), 4.6), .5); lumpy = lambda k: lambda v, th: 1 + .22 * math.sin(v * 17 + k) + .14 * math.sin(3 * th + v * 11 + k); B.burst = []
        gp = wrong((0, 26, -.6))
        for k, (bn, p, out, w0, L) in enumerate((("hips", gp + (2.6, 1.0, -1.6), (.3, .1, -1), 2.7, 8.5), ("hips", gp + (-2.8, 2.6, -2.4), (-.5, .2, -1), 2.2, 6.5), ("chest", wrong((3.6, 37.2, -4.0)), (.3, .1, -1), 2.4, 6.0), ("head", h(-3.6, 6.9, -2.6), (-.4, .5, -1), 1.9, 4.6), ("head", h(5.6, 1.0, -5.0), (.7, 0, -.8), 1.8, 5.4), ("thighR", legs[-1][0] * .45 + legs[-1][1] * .55 + (-.8, 1.4, -2.2), (-.3, .2, -1), 2.0, 5.2), ("foreR", arms[-1][1] * .62 + arms[-1][2] * .38 + (-.4, 0, -2.0), (-.2, .1, -1), 1.9, 6.0), ("upperR", arms[-1][0] * .5 + arms[-1][1] * .5 + (0, -.6, -2.0), (0, -.2, -1), 1.9, 5.5))):
            o_ = unit(V(*out)); sd_ = unit(np.cross(o_, V(0, 1, 0))); up_o = np.cross(sd_, o_); B.burst.append((p + o_ * .5, 4.0 + L * .75, 1.0))
            B.loft(bn, [p - o_ * .4, p + o_ * w0 * .55 + (0, -.1, 0), p + o_ * w0 * .75 + (.1, -L * .30, 0), p + o_ * w0 * .55 + (-.2, -L * .66, .1), p + o_ * w0 * .45 + (.1, -L, .1)], [w0 * .9, w0 * 1.15, w0 * .95, w0 * .55, w0 * .12], muckp, [w0 * .8, w0 * .95, w0 * .7, w0 * .45, w0 * .1], 7, o_ + (0, .01, 0), (0, 0), solid=False, form=lumpy(k))
            for i in range(3): a = i * 2.1 + .4 + k; d = sd_ * math.sin(a) + up_o * math.cos(a); e = p + d * w0 * .34; t = np.cross(o_, d); B.sheet(bn, (e - t * w0 * .5, e + t * w0 * .5, e + t * w0 * .28 + d * w0 * .62 + o_ * w0 * .70 - (0, .3, 0), e - t * w0 * .22 + d * w0 * .70 + o_ * w0 * .55 - (0, .3, 0)), film_(.30), 4, o_)          # the wall of the gut, turned out
        for bn, p, w0 in (("footR", legs[-1][3] + (.6, .55, -3.1), 1.5), ("footL", legs[1][3] + (-.8, .6, -2.7), 1.4), ("handL", arms[1][-1] + (0, -2.4, -2.0), 1.4)): B.loft(bn, [p + (0, w0 * .35, 0), p, p + (0, -w0 * .5, 0)], [w0 * .5, w0 * 1.5, w0 * 1.7], muckp, [w0 * .5, w0 * 1.2, w0 * 1.4], 6, (0, 0, -1), solid=False, form=lumpy(w0))                       # where it has dropped on him
    if phase == 1:                                                                             # ---- the hinges. A roller across each one, as the end of a real bone: bent or straight, the joint stays round
        B.tips = {}; seed0 = B.seed; jp = lambda t=.64: hide(None, t, grain=1.0, rough=.7, joints=(.5,), sores=0); back = V(0, 0, 1)
        def roller(bone, c, d0, d1, wide, thick, deep=None):
            ax = np.cross(d0, d1); ax = unit(ax) if np.linalg.norm(ax) > .15 else unit(np.cross(d0, back)); F_ = unit(unit(d0) - unit(d1)); B.loft(bone, [c - ax * wide * .42, c, c + ax * wide * .42], [thick * .92, thick * 1.03, thick * .92], jp(), [(deep or thick) * .92, (deep or thick) * 1.0, (deep or thick) * .92], 7, F_, (.55, .55))
        for s, (hp, kn, hk, ft) in legs.items():
            n = "R" if s < 0 else "L"; d0, d1, d2 = unit(kn - hp), unit(hk - kn), unit(ft - hk); o = unit(d0 - d1)
            roller("thigh" + n, kn - o * .15, d0, d1, 3.3, 2.9); B.loft("thigh" + n, [kn + o * 1.15 - d0 * 1.0, kn + o * 1.62 - d0 * .1, kn + o * 1.45 + d1 * .8], [1.1, 1.9, 1.0], jp(.70), [.7, 1.0, .6], 6, o, (1, 1))                                              # knee: condyles and the cap in front
            B.loft("shin" + n, [kn + o * 1.35 + d1 * .7, kn + o * 1.05 + d1 * 2.4, kn + (hk - kn) * .42 + o * .7], [.9, 1.2, .5], jp(.60), [.8, .8, .4], 5, o, (1, 0))                                                                                                      # the cord that holds the cap
            roller("shin" + n, hk, d1, d2, 2.3, 2.15); post = unit(-d2 + d1 * (d2 @ d1)); tip = hk - d2 * 2.45; top = kn + (hk - kn) * .30 + post * 1.0; B.tips[n] = tip; S.add("heel" + n, "shin" + n, top, tip, post)
            B.loft("shin" + n, [kn + (hk - kn) * .08 + post * .7, kn + (hk - kn) * .26 + post * 1.45, kn + (hk - kn) * .48 + post * 1.25, kn + (hk - kn) * .64 + post * .6], [1.6, 2.7, 1.9, .6], hide(lambda q: .10 * np.cos(q.th * 3), .60, grain=.9, rough=.6, sores=0), [1.5, 2.3, 1.5, .5], 7, post, (1, 0))                                       # the calf, on the upper side of a leg bent this way
            B.loft("heel" + n, [top, top * .55 + tip * .45 - post * .25, top * .15 + tip * .85, tip + unit(tip - top) * .35], [1.7, .85, .75, 1.15], hide(lambda q: .12 * np.cos(q.th * 3), .66, grain=.9, rough=.5, sores=0), [1.2, 1.0, .95, 1.1], 6, post, (.5, .8))                                                                  # and its tendon to the heel bone
            roller("meta" + n, ft + (0, .25, -.25), d2, V(0, -.25, -1), 2.7, 2.1)
        for s, J in arms.items():
            n = "R" if s < 0 else "L"; nm = ["upper", "mid", "fore"] if len(J) > 3 else ["upper", "fore"]
            for i in range(1, len(J) - 1): roller(nm[i - 1] + n, J[i], unit(J[i] - J[i - 1]), unit(J[i + 1] - J[i]), 2.0, 2.45)
            Hd = B.hands[n]; roller("fore" + n, J[-1] - unit(J[-1] - J[-2]) * .15, unit(J[-1] - J[-2]), Hd.along + Hd.back * .02, 2.6, 2.1)
        B.seed = seed0
    # ---- Gilgamesh's hilt in the back, and its chain
    gold, steel, grip_ = metal(GOLD_), metal(STEEL_), metal(GRIP_, .7); gold.res = steel.res = grip_.res = 3.2; gold.soil = steel.soil = grip_.soil = 1.0 if phase < 3 else .3; sq = dict(turn=.5, solid=False); a = V(1.2, 45.5, 3.0)
    if phase < 3: sb, g, t, gx = "chest", V(2.6, 51.5, 7.4), V(3.6, 56.6, 10.6), V(4.8, -1, .3)
    else:                                                                                      # torn out of his back and in his fist
        sb = "handR"; Hd = B.hands["R"]; wr = arms[-1][-1]; sd = unit(np.cross(Hd.back, Hd.along)); sd = sd * (1 if sd[0] > 0 else -1); mid_ = wr + Hd.along * 5.6 * HS - Hd.back * 1.7 * HS; g, t, a = mid_ + sd * 3.4 * HS, mid_ - sd * 4.0 * HS, mid_ + sd * 6.0 * HS; gx = Hd.along * 4.6 + Hd.back * .4; sb = "sword"; S.add(sb, "handR", mid_, mid_ + sd * 30, Hd.along)          # a bone of its own: it can leave the hand, and its chain hangs on it
    B.loft(sb, [a, g], 2.8 * 1.41, steel, 1.2 * 1.41, 4, fr, **sq); B.loft(sb, [g - gx, g - gx * .8, g, g + gx * .8, g + gx], [3.0, 2.2, 2.6, 2.2, 3.0], gold, None, 6, fr, (.6, .6), solid=False); B.loft(sb, [g, t], 1.8, grip_, None, 7, fr, solid=False); e_ = unit(t - g); B.loft(sb, [t - e_ * .4, t + e_ * .9, t + e_ * 2.2], [2.6, 3.4, 2.2], gold, None, 7, fr, (.6, .8), solid=False)
    if phase > 2: u_, f_ = -e_, Hd.along; pts = [g + u_ * x + f_ * y for x, y in ((1.5, 0), (7, .2), (13, 1.4), (19, 4.4), (24, 5.6), (28.5, 3.4), (30.5, -.6), (30, -3.6))]; B.loft(sb, pts, [2.2, 3.0, 3.4, 4.4, 5.0, 4.2, 2.8, .3], energy(), [.9, .9, .9, 1.0, 1.0, .9, .7, .2], 6, f_, solid=False, smooth=14)      # the missing blade, a khopesh of light
    c, par, names = t + e_ * 1.6, sb, []
    for i in range(6 if phase < 3 else 7): nx = c + (.6 * math.sin(i * .9), -3.9 if i > 1 or phase > 2 else -.6, 2.0 if i < 3 and phase < 3 else .15); b = f"link{i + 1}"; S.add(b, par, c, nx, fr); par = b; names.append(b); f = V(0, 0, 1) if i % 2 else V(1, 0, 0); B.loft(b, [c - (nx - c) * .12, c + (nx - c) * .15, nx - (nx - c) * .15, nx + (nx - c) * .12], [1.0, 2.2, 2.2, 1.0], steel, .7, 4, f + unit(nx - c) * .01, solid=False); c = nx
    if phase > 2: B.loft(par, [c + (0, .8, 0), c + (0, -2.2, 0), c + (-1.4, -4.4, 0), c + (-3.6, -4.4, 0), c + (-4.6, -2.2, 0), c + (-4.2, -.4, 0)], [1.3, 1.6, 1.7, 1.5, 1.0, .1], steel, None, 5, fr, solid=False, smooth=9)                                             # and the hook
    B.chains.append(names); B.links = names
    B.last = filth([(h(0, -7, -9), 15, 1.15), (h(0, 1.5, -1), 9, .55), (arms[-1][-1] + (0, -8, -2), 13, .95), (arms[1][-1] + (0, -6, -5), 12, .95), (a, 10, 1.0), (wrong((0, 27, -1)), 11, .8), (wrong((0, 38, -3)), 9, .45), (legs[-1][1], 6, .5), (arms[1][1], 6, .55), (arms[-1][1], 6, .55)] + ([(wrong((0, 44, -3)), 9, .8), (wrong((1, 43, 8)), 12, 1.0), (wrong((0, 33, 9)), 8, .7), (legs[1][1], 8, .75), (legs[-1][1], 8, .7), (arms[-1][1] * .45 + arms[-1][2] * .55, 10, .75), (arms[1][2], 7, .7), (legs[-1][3], 7, .6), (legs[1][3], 7, .6)] if phase == 1 else []), (B.burst + [(gp + (0, -3, 0), 11, .45), (legs[-1][3], 6, .8), (legs[1][3], 6, .8), (wrong((0, 26, 7)), 8, 1.0), (legs[-1][0] + (-1, -3, 3.5), 8, .9), (legs[1][0] + (0, -4, 3.5), 9, .95), (legs[-1][2], 6, .6), (legs[1][2], 6, .7), (wrong((-3, 40, 8)), 7, .6)]) if phase == 1 else ())
    if phase == 2: meat = [(wrong((0, 44, -3)), 11, .9), (wrong((1, 43, 8)), 12, 1.0), (wrong((0, 33, 9)), 9, .9), (legs[1][1], 7, .9), (legs[-1][1], 7, .9), (arms[-1][1], 7, .9), (arms[1][1], 7, .9), (arms[1][2], 6, .9), (arms[-1][2], 9, .8), (legs[1][2], 5, .7), (legs[-1][2], 5, .7), (h(0, -7, -9), 15, 1.1), (h(0, 1.5, -1), 9, .55), (a, 9, 1.0)]; B.last = filth(meat, B.burst + [(legs[-1][3], 6, .8), (legs[1][3], 6, .8), (wrong((0, 26, 7)), 7, .8)])
    if phase == 3: B.last = tarred(filth([(h(0, -7, -9), 13, .75), (arms[-1][-1] + (0, -8, -2), 10, .5)]), [(p_ + (0, -.5, 0), 3.4 + 2.2 * w_, 1.0) for p_, _, _, w_ in B.ooze] + [(c_, 4.6, 1.1) for _, c_, _, _ in B.ties] + [(h(0, 3.6, 3), 5, .7), (wrong((0, 40, 5)), 8, .5)])
    if phase == 4: B.last = clean([(h(0, -8, -9), 12, 1.1), (arms[-1][-1] + (0, -9, -2), 9, .9), (arms[1][-1] + (0, -9, -2), 9, .9)])
    if phase == 0: B.last, B.chains = aged, []                                                 # nothing hangs from him any more
    B.buried = B.prune(); B.unseen = 0; f_ = HERE / "models" / f"unseen_{phase}.json"
    if LEAN and f_.exists():                                                                   # faces that no move shows from any side: see slim.py
        import json; d_ = json.loads(f_.read_text())
        if d_["of"] == len(B.quads): drop = set(d_["faces"]); B.quads = [q for i, q in enumerate(B.quads) if i not in drop]; B.unseen = len(drop)
        else: print("unseen faces: the body has changed, run slim.py again")
    if paint: B.paint().few(160, ("eyeR", "eyeL"))
    return S, B
if __name__ == "__main__":
    import time; from collections import Counter; from mesh import scene; from PIL import Image
    t = time.time(); S, B = build(); P = Pose(S); P.root("hips", np.eye(3), S["hips"]["head"]); T = P.bones(); print(len(S.b), "bones", len(B.quads), "faces,", B.buried, "buried", B.texels(), "texels", round(time.time() - t, 1), "s"); print(Counter("".join(c for c in q.bone if not c.isdigit()) for q in B.quads).most_common(30))
    ims = [scene(B.quads, T, y, p, 12.2, 900, 900, (0, 31, 0)) for y, p in ((180, 4), (142, 6), (325, 8))]; ims.append(scene(B.quads, T, 146, 4, 26, 900, 900, h(0, -1.5, -5))); Image.fromarray(np.vstack((np.hstack(ims[:2]), np.hstack(ims[2:])))).save("/tmp/L.png")
