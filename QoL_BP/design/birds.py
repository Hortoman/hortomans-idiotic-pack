#!/usr/bin/env python3
"""CARGO BIRDS round 1: three frigatebirds and three pelicans as REAL box models (mobspec1, openable in Mob Forge) with fly / walk / wait animations and an EMPTY and a FULL sack.
Nothing here is in the pack: it is for the owner to pick. Sack, open wings, folded wings and legs are separate bones shown or hidden (Bedrock part_visibility does the same).
Run from QoL_BP: python3 design/birds.py  -> design/birds/*.mobspec.json, images/frigatebirds.gif, images/pelicans.gif"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import json
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
from make_mobs import Mob
from kangaroo_preview import Model, Rm, at
from pose import to_game

def c(o, s, col, ov=()): return dict(o=o, s=s, kw=dict(base=col), overlay=list(ov))
def eye(ring, rows=None):   # a round eye on the two sides of a head
    r = rows or [".....", ".RR..", ".RK..", ".....", "....."]
    pal = {"R": ring, "K": (14, 10, 10)}
    return [dict(face="left", rows=r, pal=pal), dict(face="right", rows=[x[::-1] for x in r], pal=pal)]
def both(fn):   # build right (-x) and left (+x) from one description
    for sd, n in ((-1, "R"), (1, "L")): fn(sd, n)
def bx(sd, x0, w): return x0 if sd > 0 else -x0 - w   # mirror a box given as distance from the middle

# ------------------------------------------------------------------ frigatebirds
FRIG = {
 "a": dict(title="A  Magnificent: sleek, scissor tail", body=(26, 24, 32), sheen=(62, 38, 92), belly=None, bill=(150, 152, 160), ring=(70, 90, 140), sac=(214, 32, 40), sacd=(150, 24, 30), feet=(120, 70, 70)),
 "b": dict(title="B  Great (hen): round, white bib", body=(44, 36, 36), sheen=(78, 62, 56), belly=(236, 232, 224), bill=(196, 160, 170), ring=(220, 80, 110), sac=(232, 116, 130), sacd=(176, 76, 92), feet=(206, 120, 130)),
 "c": dict(title="C  Christmas Island: ragged pirate", body=(20, 30, 34), sheen=(34, 82, 76), belly=(232, 232, 226), bill=(96, 92, 96), ring=(214, 40, 40), sac=(190, 14, 22), sacd=(112, 8, 16), feet=(90, 60, 66)),
}
def frigate(k):
    L = FRIG[k]; B, S = L["body"], L["sheen"]; round_, pirate = k == "b", k == "c"
    m = Mob(f"frigatebird_{k}", 256, 256, 11 + ord(k))
    g = 1.5 if round_ else 0
    m.bone("root", None, [0, 0, 0], [])
    body = [c([-4 - g, 6 - g, -5], [8 + 2 * g, 7 + 2 * g, 11], B), c([-3, 8, 6], [6, 4, 4], B), c([-3.5, 12.4 + g, -3], [7, 1, 8], S)]
    if round_: body += [c([-4, 5, -6.4], [8, 9, 2], L["belly"])]
    if pirate: body += [c([-4.3, 5.7, 0], [8.6, 3, 5], L["belly"])]
    m.bone("torso", "root", [0, 9, 0], body)
    m.bone("neck", "torso", [0, 11, -4], [c([-2.5, 10, -8], [5, 7, 5], B)])
    head = [c([-3, 14, -11], [6, 6, 6], B, eye(L["ring"], ["......", "..RR..", "..RK..", "......", "......", "......"]))]
    if pirate: head += [c([-0.5, 20, -9], [1, 2, 3], S), c([-0.5, 19.5, -6], [1, 2, 3], B)]
    if round_: head += [c([-2.4, 14, -11.3], [4.8, 2.2, 1], L["belly"])]
    m.bone("head", "neck", [0, 15, -7], head)
    n = 2 if pirate else 0
    m.bone("bill", "head", [0, 16.5, -11], [c([-1, 16, -19 - n], [2, 1.6, 8 + n], L["bill"]), c([-1, 14, -20 - n], [2, 3, 1.6], L["bill"]), c([-0.8, 15, -18 - n], [1.6, 1, 7 + n], tuple(int(v * 0.7) for v in L["bill"]))])
    # the sack: a wrinkled flap when empty, a balloon when something is inside
    m.bone("sack_empty", "neck", [0, 14, -8], [c([-1.5, 9.5, -9], [3, 4.6, 1], L["sacd"]), c([-1, 8.8, -8.9], [2, 1, 0.8], L["sac"])])
    big = 1.5 if pirate else 0
    m.bone("sack_full", "neck", [0, 14, -8], [c([-4 - big / 2, 6.5 - big, -13 - big], [8 + big, 7.5 + big, 6 + big], L["sac"]), c([-3 - big / 2, 5.5 - big, -12 - big], [6 + big, 9.5 + big, 4 + big], L["sac"]),
                                          c([-2, 7.5, -14 - 2 * big], [4, 4.5, 1], tuple(min(255, v + 44) for v in L["sac"]))])
    span = 0.8 if round_ else 1.0
    def wing(sd, nm):
        a, b = round(12 * span), round(13 * span)
        m.bone(f"wing{nm}", "torso", [sd * 4, 12, -1], [c([bx(sd, 4, a), 11.6, -4], [a, 1, 7], B), c([bx(sd, 4, a), 12.5, -3], [a, 0.4, 2], S)])
        tip = [c([bx(sd, 4 + a, b), 11.7, -2.5], [b, 0.8, 4.5], B)]
        for i, (z, ln) in enumerate(((-2.5, 6), (0.4, 4), (2.4, 2)) if pirate else ((-2.5, 5),)): tip.append(c([bx(sd, 4 + a + b, ln), 11.8, z], [ln, 0.6, 1.4], B))
        if pirate: tip.append(c([bx(sd, 6 + a, 7), 12.4, -1], [7, 0.3, 1.5], (150, 130, 110)))
        m.bone(f"tip{nm}", f"wing{nm}", [sd * (4 + a), 12, -1], tip)
        m.bone(f"fold{nm}", "torso", [sd * 4, 12, -2], [c([bx(sd, 4 + g, 1.4), 7, -4], [1.4, 6, 11], B), c([bx(sd, 3 + g, 1.2), 8.5, 6], [1.2, 3, 8], B), c([bx(sd, 2, 1), 9.5, 13], [1, 1.5, 7], S)])
        m.bone(f"leg{nm}", "root", [sd * 2, 7, 1], [c([bx(sd, 1, 1.6), 1, 0], [1.6, 6, 1.6], L["feet"]), c([bx(sd, 0.6, 2.6), 0, -2.6], [2.6, 1, 4.2], L["feet"])])
    both(wing)
    def prong(sd, nm):
        ln = 9 if round_ else 15
        m.bone(f"tail{nm}", "torso", [sd * 1.5, 10, 9], [c([bx(sd, 0.4, 2.4), 9.6, 9], [2.4, 0.8, 7], B), c([bx(sd, 0.9, 1.3), 9.7, 16], [1.3, 0.6, ln - 6], B)])
    both(prong)
    return m

# ------------------------------------------------------------------ pelicans
PEL = {
 "a": dict(title="A  Great white: tall, yellow sack", body=(238, 234, 228), back=(222, 216, 210), wtip=(34, 30, 34), head=(240, 236, 230), bill=(236, 200, 120), nail=(226, 112, 40), sac=(250, 196, 46), sacd=(214, 152, 30), feet=(232, 140, 90), ring=(236, 170, 150)),
 "b": dict(title="B  Brown: low, grumpy, big belly", body=(112, 96, 82), back=(150, 140, 128), wtip=(58, 46, 40), head=(236, 230, 206), bill=(186, 160, 136), nail=(214, 108, 40), sac=(100, 104, 84), sacd=(66, 68, 56), feet=(62, 56, 56), ring=(240, 208, 80)),
 "c": dict(title="C  Australian: giant pink bill", body=(244, 242, 238), back=(32, 30, 38), wtip=(24, 22, 30), head=(244, 242, 238), bill=(238, 168, 170), nail=(112, 140, 190), sac=(244, 140, 150), sacd=(206, 100, 120), feet=(130, 146, 170), ring=(250, 214, 60)),
}
def pelican(k):
    L = PEL[k]; B = L["body"]; brown, aus = k == "b", k == "c"
    m = Mob(f"pelican_{k}", 256, 256, 41 + ord(k))
    g = 1.5 if brown else 0; y = -2 if brown else 0; t = 1.5 if aus else 0   # belly, squat, height
    m.bone("root", None, [0, 0, 0], [])
    torso = [c([-5 - g, 6 + y + t, -6], [10 + 2 * g, 9 + g, 13], B), c([-4, 8 + y + t, 7], [8, 6, 3], B), c([-4.4, 14.6 + y + t + g, -3], [8.8, 1, 10], L["back"]), c([-3, 9 + y + t, 10], [6, 2.5, 4], L["wtip"] if aus else B)]
    m.bone("torso", "root", [0, 10 + y + t, 0], torso)
    ny = y + t
    if brown: neck = [c([-2.5, 12 + ny, -8], [5, 6, 5], (150, 82, 46)), c([-2.6, 12 + ny, -8.1], [5.2, 6, 1.5], L["head"])]
    else: neck = [c([-2.5, 12 + ny, -8], [5, 5, 5], B), c([-2, 16 + ny, -8], [4, 7, 4], B)]
    m.bone("neck", "torso", [0, 13 + ny, -5], neck)
    hy = (16 if brown else 22) + ny
    head = [c([-3, hy, -10], [6, 6, 6], L["head"], eye(L["ring"], ["......", ".RR...", ".RK...", "......", "......", "......"]))]
    if brown: head.append(c([-2, hy + 6, -9], [4, 1, 4], (232, 196, 70)))
    elif not aus: head.append(c([-0.5, hy + 5.5, -6], [1, 1.5, 4], (246, 232, 210)))
    else: head.append(c([-1, hy + 5.8, -7], [2, 1.5, 3], (120, 118, 126)))
    m.bone("head", "neck", [0, hy + 1, -6], head)
    ln = 20 if aus else 13 if brown else 16
    m.bone("bill", "head", [0, hy + 2, -10], [c([-2, hy + 2, -10 - ln], [4, 1.6, ln], L["bill"]), c([-1, hy + 3.5, -10 - ln + 1], [2, 0.5, ln - 2], tuple(int(v * 0.8) for v in L["bill"])),
                                              c([-1.2, hy + 0.6, -11.6 - ln], [2.4, 3, 2], L["nail"]), c([-1.8, hy + 1, -10 - ln + 1], [3.6, 0.9, ln - 1], L["sacd"])])
    m.bone("sack_empty", "bill", [0, hy + 1, -10], [c([-1.2, hy - 0.6, -9 - ln * 0.8], [2.4, 1.6, ln * 0.8], L["sac"]), c([-1, hy - 2, -13], [2, 1.6, 4], L["sacd"])])
    full = [c([-3.5, hy - 5, -9 - ln * 0.7], [7, 6, ln * 0.7], L["sac"]), c([-4.5, hy - 7, -8 - ln * 0.55], [9, 6, ln * 0.45], L["sac"]), c([-3, hy - 8, -6 - ln * 0.5], [6, 2, ln * 0.3], L["sacd"]),
            c([-2.5, hy - 1.5, -10 - ln + 2], [5, 2.5, 3], L["sac"])]
    m.bone("sack_full", "bill", [0, hy + 1, -10], full)
    def wing(sd, nm):
        m.bone(f"wing{nm}", "torso", [sd * 5, 13 + ny, -1], [c([bx(sd, 5, 12), 12.5 + ny, -5], [12, 1.2, 9], L["back"] if aus else B), c([bx(sd, 5, 12), 12.4 + ny, 4], [12, 0.8, 2], L["wtip"])])
        m.bone(f"tip{nm}", f"wing{nm}", [sd * 17, 13 + ny, -1], [c([bx(sd, 17, 9), 12.6 + ny, -4], [9, 1, 8], L["wtip"]), c([bx(sd, 26, 3), 12.7 + ny, -4], [3, 0.7, 2], L["wtip"]), c([bx(sd, 26, 2), 12.7 + ny, -0.6], [2, 0.7, 2], L["wtip"])])
        m.bone(f"fold{nm}", "torso", [sd * 5, 13 + ny, -3], [c([bx(sd, 5 + g, 1.5), 8 + ny, -4], [1.5, 7, 11], L["back"] if aus else B), c([bx(sd, 4 + g, 1.4), 9 + ny, 6], [1.4, 4, 8], L["wtip"])])
        top = 7 + y + t
        m.bone(f"leg{nm}", "root", [sd * 3, top, 1], [c([bx(sd, 2, 2), 1, 0], [2, top - 1, 2], L["feet"]), c([bx(sd, 1, 4.5), 0, -4], [4.5, 1, 6], L["feet"])])
    both(wing)
    return m

# ------------------------------------------------------------------ animations (made in code, sampled 8 to 16 keys a cycle)
def keys(length, fn, n=16): return {f"{length * i / n:.3f}": [round(v, 2) for v in fn(i / n)] for i in range(n + 1)}
S = lambda p: math.sin(2 * math.pi * p)
def anims(bird, kind):
    frig = bird == "frigatebird"
    # fly: frigate = few deep strokes then a long glide with the wings in an M; pelican = steady slow beats, neck pulled back
    def beat(p, lag=0.0):
        if frig: return 30 * math.sin(2 * math.pi * ((p * 2.5) - lag)) if p < 0.4 else 5
        return 28 * math.sin(2 * math.pi * (p - lag))
    T = 2.4 if frig else 1.4; sweep = 14 if frig else 4
    fly = {"root": {"position": keys(T, lambda p: (0, 15 - 1.6 * S(p), 0))},
           "wingR": {"rotation": keys(T, lambda p: (0, -sweep, -beat(p)), 24)}, "wingL": {"rotation": keys(T, lambda p: (0, sweep, beat(p)), 24)},
           "tipR": {"rotation": keys(T, lambda p: (0, sweep * 2.2, -beat(p, 0.12) * 0.6), 24)}, "tipL": {"rotation": keys(T, lambda p: (0, -sweep * 2.2, beat(p, 0.12) * 0.6), 24)},
           "legR": {"rotation": [75, 0, 0]}, "legL": {"rotation": [75, 0, 0]}, "sack_full": {"rotation": keys(T, lambda p: (8 * S(p - 0.2), 0, 3 * S(p)))}}
    if frig: fly["tailR"] = {"rotation": keys(T, lambda p: (0, -7 - 9 * max(0, S(p)), 0))}; fly["tailL"] = {"rotation": keys(T, lambda p: (0, 7 + 9 * max(0, S(p)), 0))}
    else: fly["neck"] = {"rotation": [-28, 0, 0], "position": [0, -2, 2]}; fly["head"] = {"rotation": [28, 0, 0], "position": [0, -1, 1]}
    # walk: frigatebirds barely can (a low hopping shuffle); pelicans waddle
    if frig:
        walk = {"root": {"position": keys(0.8, lambda p: (0, 2.2 * abs(S(p)) - 2, 0)), "rotation": keys(0.8, lambda p: (0, 0, 4 * S(p)))},
                "legR": {"rotation": keys(0.8, lambda p: (22 * S(p), 0, 0))}, "legL": {"rotation": keys(0.8, lambda p: (22 * S(p), 0, 0))},
                "neck": {"rotation": keys(0.8, lambda p: (6 * S(p), 0, 0))}}
    else:
        walk = {"root": {"rotation": keys(1.0, lambda p: (0, 0, 8 * S(p))), "position": keys(1.0, lambda p: (0, abs(S(p)), 0))},
                "legR": {"rotation": keys(1.0, lambda p: (32 * S(p), 0, 0))}, "legL": {"rotation": keys(1.0, lambda p: (-32 * S(p), 0, 0))},
                "neck": {"position": keys(1.0, lambda p: (0, 0, 1.3 * S(2 * p)))}, "head": {"rotation": keys(1.0, lambda p: (5 * S(2 * p), 0, 0))}}
    walk["sack_full"] = {"rotation": keys(0.8 if frig else 1.0, lambda p: (10 * S(p + 0.25), 0, 7 * S(p)))}
    # wait: sat down on the belly, looking round
    drop = -5.5 if frig else {"a": -6, "b": -4, "c": -7.5}[kind]
    wait = {"root": {"position": [0, drop, 0]}, "legR": {"position": [0, 100, 0]}, "legL": {"position": [0, 100, 0]},
            "head": {"rotation": keys(3.0, lambda p: (4 * S(2 * p), 34 * S(p), 0))}, "torso": {"position": keys(3.0, lambda p: (0, 0.4 * abs(S(p)), 0))}}
    return to_game({f"animation.qol_{bird}_{kind}.{n}": {"loop": True, "animation_length": ln, "bones": b} for n, b, ln in (("fly", fly, T), ("walk", walk, 0.8 if frig else 1.0), ("wait", wait, 3.0))})

# ------------------------------------------------------------------ seagulls
GULL = {
 "a": dict(title="A  Herring gull: the classic chip thief", head=(244, 244, 240), body=(244, 244, 240), back=(150, 160, 172), wtip=(32, 32, 38), bill=(246, 196, 44), spot=(214, 44, 34), feet=(232, 150, 150), ring=(250, 210, 60), brow=False),
 "b": dict(title="B  Black-headed: brown hood, red beak", head=(70, 46, 36), body=(246, 244, 242), back=(186, 192, 200), wtip=(24, 24, 28), bill=(176, 34, 34), spot=(176, 34, 34), feet=(176, 40, 40), ring=(240, 240, 240), brow=False),
 "c": dict(title="C  Scruffy young one: mottled, furious", head=(186, 170, 150), body=(196, 182, 164), back=(128, 108, 90), wtip=(62, 50, 42), bill=(70, 60, 58), spot=(40, 34, 34), feet=(190, 150, 140), ring=(230, 70, 40), brow=True),
}
def seagull(k):
    L = GULL[k]; B = L["body"]
    m = Mob(f"seagull_{k}", 128, 128, 77 + ord(k))
    m.bone("root", None, [0, 0, 0], [])
    m.bone("torso", "root", [0, 6, 0], [c([-3, 4, -4], [6, 5, 9], B), c([-2.5, 8.6, -2], [5, 1, 7], L["back"]), c([-2, 6, 5], [4, 2.5, 3], B), c([-1.6, 6.4, 8], [3.2, 1, 3], L["wtip"])])
    head = [c([-2.5, 9, -7], [5, 5, 5], L["head"], eye(L["ring"], [".....", ".RK..", ".....", ".....", "....."]))]
    if L["brow"]: head += [c([-2.7, 12.6, -7.2], [5.4, 0.8, 1.6], L["wtip"])]
    m.bone("head", "torso", [0, 10, -4], head)
    m.bone("bill", "head", [0, 11, -7], [c([-1, 10.6, -11], [2, 1.4, 4], L["bill"]), c([-0.8, 9.8, -10.6], [1.6, 0.8, 3.6], L["bill"]), c([-1.05, 9.9, -10.2], [2.1, 0.7, 1], L["spot"])])
    def wing(sd, nm):
        m.bone(f"wing{nm}", "torso", [sd * 3, 8, 0], [c([bx(sd, 3, 8), 7.5, -3], [8, 0.8, 6], L["back"])])
        m.bone(f"tip{nm}", f"wing{nm}", [sd * 11, 8, 0], [c([bx(sd, 11, 6), 7.6, -2.5], [6, 0.6, 4.5], L["back"]), c([bx(sd, 17, 4), 7.6, -2], [4, 0.6, 3], L["wtip"])])
        m.bone(f"fold{nm}", "torso", [sd * 3, 8, -2], [c([bx(sd, 3, 0.9), 5, -2.5], [0.9, 4, 8], L["back"]), c([bx(sd, 2.2, 0.9), 6, 5.5], [0.9, 2, 5], L["wtip"])])
        m.bone(f"leg{nm}", "root", [sd * 1.5, 4.5, 1], [c([bx(sd, 1, 1), 0.6, 0.5], [1, 4, 1], L["feet"]), c([bx(sd, 0.4, 2.4), 0, -1.6], [2.4, 0.6, 3], L["feet"])])
    both(wing)
    return m
def gull_anims(k):
    T = 0.9
    flap = lambda p: 34 * S(p)
    fly = {"root": {"position": keys(T, lambda p: (0, 14 - 1.2 * S(p), 0))},
           "wingR": {"rotation": keys(T, lambda p: (0, -6, -flap(p)))}, "wingL": {"rotation": keys(T, lambda p: (0, 6, flap(p)))},
           "tipR": {"rotation": keys(T, lambda p: (0, 8, -22 * S(p - 0.15)))}, "tipL": {"rotation": keys(T, lambda p: (0, -8, 22 * S(p - 0.15)))},
           "legR": {"rotation": [75, 0, 0]}, "legL": {"rotation": [75, 0, 0]}}
    swoop = {"root": {"position": keys(1.4, lambda p: (0, 24 - 20 * S(p / 2), 0))}, "torso": {"rotation": keys(1.4, lambda p: (34 * math.cos(math.pi * p), 0, 0))},
             "wingR": {"rotation": [0, -34, -24]}, "wingL": {"rotation": [0, 34, 24]}, "tipR": {"rotation": [0, -30, 8]}, "tipL": {"rotation": [0, 30, -8]},
             "legR": {"rotation": keys(1.4, lambda p: (75 if p < 0.4 else -35, 0, 0))}, "legL": {"rotation": keys(1.4, lambda p: (75 if p < 0.4 else -35, 0, 0))},
             "bill": {"rotation": keys(1.4, lambda p: (12 * max(0, S(2 * p)), 0, 0))}}
    walk = {"legR": {"rotation": keys(0.5, lambda p: (34 * S(p), 0, 0))}, "legL": {"rotation": keys(0.5, lambda p: (-34 * S(p), 0, 0))},
            "head": {"position": keys(0.5, lambda p: (0, 0, 0.9 * S(2 * p)))}, "root": {"position": keys(0.5, lambda p: (0, 0.5 * abs(S(p)), 0))}}
    return to_game({f"animation.qol_seagull_{k}.{n}": {"loop": True, "animation_length": ln, "bones": b} for n, b, ln in (("fly", fly, T), ("swoop", swoop, 1.4), ("walk", walk, 0.5))})

# ------------------------------------------------------------------ preview
class Bird(Model):
    def show(self, anim, t, full, W, Hh, S, yaw):
        air = anim in ("fly", "swoop")
        hide = {"sack_empty" if full else "sack_full"} | ({"foldR", "foldL"} if air else {"wingR", "wingL", "tipR", "tipL"}) | ({"legR", "legL"} if anim == "wait" else set())
        a = self.anims[anim]; length = a["animation_length"]; M = {}
        def mat(name):
            if name not in M:
                b = self.bones[name]; tr = a["bones"].get(name, {}); R = Rm(*at(tr.get("rotation"), t, length)); pv = np.array(b["pivot"], float)
                T = pv - R @ pv + at(tr.get("position"), t, length)
                if "parent" in b: PR, PT = mat(b["parent"]); R, T = PR @ R, PR @ T + PT
                M[name] = (R, T)
            return M[name]
        if air: yaw, S = 30, S * 0.95
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); V = Rm(28 if air else 12, 0, 0) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); out = []
        mid = V @ np.array([0, 0, -5.0])
        for name, pts, n, col in self.quads:
            if name in hide: continue
            R, T = mat(name); nn = V @ R @ n
            if nn[2] >= 0: continue
            p = (V @ (R @ pts.T + T[:, None])).T
            light = 0.66 + 0.34 * max(0, float(nn @ np.array([0.3, 0.6, -0.74])))
            out.append((p[:, 2].mean(), [(W / 2 - (x - mid[0]) * S, Hh - 40 - y * S) for x, y, _ in p], tuple(int(c * light) for c in col)))
        im = Image.new("RGB", (W, Hh), (126, 172, 214)); d = ImageDraw.Draw(im)
        d.rectangle([0, Hh - 58, W, Hh], fill=(212, 190, 138)); d.ellipse([W / 2 - 14 * S, Hh - 48, W / 2 + 14 * S, Hh - 30], fill=(174, 150, 104))
        for _, poly, col in sorted(out, key=lambda q: -q[0]): d.polygon(poly, fill=col, outline=col)
        return im

def gulls():
    outdir = os.path.join(H, "design", "birds"); models = {}
    for k in GULL:
        m = seagull(k); a = gull_anims(k)
        sp = m.spec(a[f"animation.qol_seagull_{k}.walk"]["bones"], 0.5, dict(health=10, damage=1, speed=0.25, move="walk")); sp["files"]["animation"]["animations"] = a
        p = os.path.join(outdir, f"seagull_{k}.mobspec.json"); json.dump(sp, open(p, "w")); models[k] = Bird(p)
    W, Hh = 380, 290; font = ImageFont.load_default(size=16); big = ImageFont.load_default(size=20); frames, durs = [], []
    plan = [("fly", "FLYING", i * 0.09, 0.09) for i in range(30)] + [("swoop", "SWOOPING AT YOUR CHIPS", i * 0.07, 0.07) for i in range(40)] + [("walk", "WALKING", i * 0.07, 0.07) for i in range(30)]
    for anim, label, t, dt in plan:
        im = Image.new("RGB", (W * 3, Hh + 44), (24, 20, 24)); d = ImageDraw.Draw(im)
        for i, k in enumerate(GULL):
            cell = models[k].show(anim, t, False, W, Hh, 7.0, 62); cd = ImageDraw.Draw(cell)
            if i == 0: cd.text((8, 6), label, fill=(60, 30, 30), font=big)
            im.paste(cell, (i * W, 44)); d.text((i * W + 10, 12), GULL[k]["title"], fill=(240, 240, 240), font=font)
        frames.append(im); durs.append(int(dt * 1000))
    pal = Image.new("RGB", (frames[0].width, frames[0].height * 3))
    for j, i in enumerate((5, 45, -1)): pal.paste(frames[i], (0, j * frames[0].height))
    sheet = pal.copy(); sheet.save("/tmp/gull_sheet.png"); pal = pal.quantize(colors=200)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(os.path.join(H, "..", "images", "seagulls.gif"), save_all=True, append_images=q[1:], duration=durs, loop=0)
    print("seagulls.gif", len(frames))

def main():
    outdir = os.path.join(H, "design", "birds"); os.makedirs(outdir, exist_ok=True)
    W, Hh, sc = 380, 290, 5.0; font = ImageFont.load_default(size=16); big = ImageFont.load_default(size=20)
    for bird, looks, build, out, yaw in (("frigatebird", FRIG, frigate, "frigatebirds.gif", 58), ("pelican", PEL, pelican, "pelicans.gif", 66)):
        models = {}
        for k in looks:
            m = build(k); a = anims(bird, k)
            s = m.spec(a[f"animation.qol_{bird}_{k}.walk"]["bones"], 1.0, dict(health=20, damage=0, speed=0.25, move="walk"))
            s["files"]["animation"]["animations"] = a
            p = os.path.join(outdir, f"{bird}_{k}.mobspec.json"); json.dump(s, open(p, "w")); models[k] = Bird(p)
        plan = [("fly", "FLYING", i * 0.1, 0.1) for i in range(48 if bird == "frigatebird" else 42)] + [("walk", "WALKING", i * 0.08, 0.08) for i in range(30)] + [("wait", "TOLD TO WAIT", i * 0.15, 0.15) for i in range(20)]
        frames, durs = [], []
        for anim, label, t, dt in plan:
            im = Image.new("RGB", (W * 3, Hh * 2 + 44), (24, 20, 24)); d = ImageDraw.Draw(im)
            for i, k in enumerate(looks):
                d.text((i * W + 10, 12), looks[k]["title"], fill=(240, 240, 240), font=font)
                for row, full in enumerate((False, True)):
                    cell = models[k].show(anim, t, full, W, Hh, sc, yaw); cd = ImageDraw.Draw(cell); cd.text((8, 6), "FULL" if full else "EMPTY", fill=(20, 20, 30), font=big)
                    if i == 0 and not full: cd.text((100, 6), label, fill=(60, 30, 30), font=big)
                    im.paste(cell, (i * W, 44 + row * Hh))
            for x in (W, 2 * W): d.line([x, 0, x, im.height], fill=(24, 20, 24), width=4)
            d.line([0, 44 + Hh, im.width, 44 + Hh], fill=(24, 20, 24), width=4)
            frames.append(im); durs.append(int(dt * 1000))
        pal = Image.new("RGB", (frames[0].width, frames[0].height * 3)); 
        for j, f in enumerate((frames[0], frames[-25], frames[-1])): pal.paste(f, (0, j * f.height))
        pal = pal.quantize(colors=220)
        q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
        q[0].save(os.path.join(H, "..", "images", out), save_all=True, append_images=q[1:], duration=durs, loop=0)
        # contact sheet for my own check
        picks = [2, len(plan) - 40, len(plan) - 10]
        sheet = Image.new("RGB", (W * 3, (Hh * 2 + 44) * 3))
        for j, i in enumerate(picks): sheet.paste(frames[i], (0, j * frames[0].height))
        sheet.save(f"/tmp/{bird}_sheet.png"); print(out, len(frames), "frames", os.path.getsize(os.path.join(H, "..", "images", out)) // 1024, "kB")
if __name__ == "__main__": main(); gulls()
