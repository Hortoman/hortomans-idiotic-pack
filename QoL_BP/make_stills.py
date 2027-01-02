#!/usr/bin/env python3
"""STILLS for the museum's dioramas (T39, his design 2026-12-30): "still models in action poses", like the American Museum of Natural History.
Each mob of STILLS that stands in a scene gets a second entity, qol:still_<mob> (the others only lend their poses to the Pantheon): same model, skin and size, no mind, no weight, cannot be hurt. Its poses are moments taken from the mob's own moves, frozen into plain numbers.
A new pose: one entry here, [(move, second, weight)] and, if needed, bones turned by hand. Then: python3 make_stills.py. Who stands where: scripts/zoo_dioramas.js. Look: python3 tools/diorama_view.py OUTDIR
Over the pose lies a small motion, LIFE (head, neck, eyes, tail; never a leg nor what carries one, so the feet hold), played by the visitor's own device and only near him. SHOW: the moves behind "See It Move"."""
import json, math, os, re, subprocess, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, ".."); RP = os.path.join(R, "QoL_RP"); sys.path.insert(0, os.path.join(R, "tools"))
import mob_raster
from mob_raster import bake, client, number
W = lambda t, w=1: ("walk", t, w)
SAT = {k: {"position": [0, -100, 0], "scale": [0, 0, 0]} for k in ("legR", "legL")}          # a sitting bird's move sends the legs far up; here they shrink instead
STILLS = {
    "deinocheirus": {"wade": ([W(.4)], {}), "call": ([("attack", .8)], {}), "reach": ([("attack", 1.5)], {}), "step": ([W(1.1)], {})},
    "gigantoraptor": {"guard": ([("attack", .5)], {}), "scream": ([("attack", 1.1)], {}), "brood": ([], {"root": {"position": [0, -26, 0]}, "neck0": [8, 18, 0], "armR": [0, 0, 28], "armL": [0, 0, -28]}), "step": ([W(.4)], {})},
    "saurophaganax": {"bite": ([("attack", 1.5)], {}), "roar": ([("attack", .8)], {}), "step": ([W(.4)], {})},
    "maip": {"leap": ([("attack", 1.1), W(.4, 1.2)], {"root": [-16, 0, 0]}), "bite": ([("attack", 1.5)], {}), "step": ([W(.4)], {}), "run": ([W(.9, 1.4)], {"root": [6, 0, 0]})},
    "chupacabra": {"pounce": ([("attack", .4), ("walk", .3, .6)], {"root": [14, 0, 0]}), "land": ([("attack", 1.2)], {}), "creep": ([("walk", .3)], {})},
    "komodo": {"wrestle": ([("angry", .5), ("move", .3, .6)], {"root": {"rotation": [-46, 0, 0], "position": [0, 9, 0]}, "tail0": [22, 0, 0], "tail1": [14, 0, 0]}), "creep": ([("move", .3)], {}), "hiss": ([("angry", .7)], {}), "rest": ([("idle", 1)], {})},
    "spitter": {"frill": ([("angry", .4)], {}), "run": ([("move", .3)], {}), "rest": ([("idle", 1)], {})},
    "mixopterus": {"caught": ([("attack", .9)], {"root": [0, 0, 24]}), "walk": ([("walk", .3)], {})},
    "kangaroo": {"flee": ([("walk", .3)], {}), "alert": ([("idle", .5)], {})},
    "shrew": {"steal": ([("walk", .1)], {}), "bite": ([("attack", .5)], {})},
    "alien_dome": {"sleep": ([("sleep", 0)], {}), "sit": ([("sit", 0)], {}), "run": ([("walk", .3)], {})},
    "alien_gun": {"aim": ([("walk", 0)], {}), "run": ([("walk", .3)], {})},
    "look_therizinosaurus_canon": {"warn": ([("warn", 2.4)], {}), "stand": ([("idle", 1)], {})},
    "look_therizinosaurus_condor": {"attack": ([("attack", 2.2)], {}), "stand": ([("idle", 1)], {})},
    "look_therizinosaurus_cassowary": {"comb": ([("comb", 2)], {}), "stand": ([("idle", 1)], {})},
    "look_therizinosaurus_crane": {"soft": ([("soft", 2.4)], {}), "stand": ([("idle", 1)], {})},
    "look_baryonyx_concept": {"scream": ([("scream", 1)], {}), "snap": ([("run_snaps", .5)], {}), "strike": ([("strike", 1.2)], {})},
    "look_baryonyx_fossil_mix": {"bite": ([("bite", .7)], {}), "show": ([("show", 2.2)], {})},
    # the other three wings and the basement (2026-12-30)
    "mosasaur": {"swim": ([("swim", .4)], {}), "bite": ([("attack", .4), ("swim", .2)], {}), "turn": ([("swim", 1.1)], {})},
    "elasmosaur": {"swim": ([("swim", .5)], {}), "strike": ([("attack", .5)], {}), "turn": ([("swim", 1.6)], {})},
    "anomalocaris": {"swim": ([W(.3)], {}), "grab": ([("attack", .35)], {})},
    "jaekelopterus": {"walk": ([W(.4)], {}), "grab": ([("attack", .7)], {})},
    "trilobite": {"walk": ([W(.2)], {}), "turned": ([W(.5)], {"body0": {"rotation": [0, 0, 172], "position": [0, 9, 0]}})},
    "mantis": {"threat": ([("attack", .3)], {}), "strike": ([("attack", .55)], {}), "walk": ([W(.3)], {})},
    "mantis_male": {"creep": ([W(.3)], {}), "jump": ([("jump", .5)], {})},
    "scorpion": {"threat": ([("attack", .5)], {}), "sting": ([("sting", .3)], {}), "walk": ([W(.3)], {})},
    "solifuge": {"run": ([W(.12)], {}), "bite": ([("attack", .5)], {})},
    "amblypygid": {"walk": ([W(.2)], {}), "grab": ([("attack", .6)], {})},
    "uropygid": {"walk": ([W(.4)], {}), "grab": ([("attack", .7)], {}), "spray": ([("spray", .4)], {})},
    "worker_ant": {"walk": ([W(.2)], {}), "carry": ([W(.6)], {}), "bite": ([("attack", .25)], {})},
    "soldier_ant": {"guard": ([("attack", .25)], {}), "walk": ([W(.2)], {})},
    "ant_queen": {"rest": ([("idle", 1)], {}), "rear": ([("attack", .45)], {})},
    "ant_larva": {"lie": ([W(.2)], {}), "curl": ([W(.7)], {})},
    "look_termite_queen": {"lay": ([("lay", 1.2)], {})},
    "look_termite_king": {"bow": ([("bow", .7)], {})},
    "look_termite_jaws": {"snap": ([("snap", .5)], {}), "drum": ([("drum", 1)], {})},
    "look_termite_glue": {"squirt": ([("squirt", .8)], {}), "walk": ([W(.2)], {})},
    "look_termite_worker": {"gnaw": ([("gnaw", 1)], {}), "walk": ([W(.2)], {})},
    "look_beetle_adult": {"dig": ([("dig", 1.2)], {}), "toss": ([("toss", .7)], {}), "walk": ([W(.2)], {})},
    "look_beetle_ball": {"push": ([W(1)], {}), "dance": ([("dance", 1.8)], {})},
    "look_rhino_male": {"lift": ([("lift", 1)], {}), "brace": ([W(.3)], {}), "thrown": ([("idle", 1)], {"all": {"rotation": [20, 0, 150], "position": [0, 30, 0]}})},
    "look_rhino_female": {"dig": ([("dig", 1.2)], {})},
    "look_rhino_grub": {"coil": ([("coil", 1)], {})},
    "hatzegopteryx": {"stand": ([("fold", 0)], {}), "stalk": ([("fold", 0), W(.4)], {}), "fly": ([("air", .4)], {})},
    "look_diprotodon_adult": {"stand": ([("idle", 1)], {}), "charge": ([("charge", 3.4)], {}), "eat": ([("eat", 2.6)], {}), "walk": ([W(.3)], {})},
    "look_megatherium_adult": {"harvest": ([("harvest", 3.5)], {}), "swipe": ([("attack", 2.4)], {}), "eat": ([("eat", 2.8)], {})},
    "look_thylacoleo_adult": {"drop": ([("drop", 1.4)], {}), "grab": ([("grab", 1.4)], {}), "climb": ([("climb", 2)], {}), "bite": ([("bite", 1.3)], {})},
    "look_whollydooleya_adult": {"scream": ([("scream", 1.3)], {}), "brawl": ([("brawl", 2.2)], {}), "eat": ([("eat", 2)], {}), "attack": ([("attack", 1.6)], {})},
    "look_palorchestes_adult": {"rake": ([("rake", 1.4)], {}), "dig": ([("dig", 1.4)], {}), "eat": ([("eat", 2)], {}), "sleep": ([("sleep", 3)], {})},
    "look_pangolin_adult": {"tongue": ([("tongue", 1.6)], {}), "curl": ([("curl", 1.9)], {}), "walk": ([W(.2)], {})},
    "look_echidna_adult": {"walk": ([W(.2)], {}), "trunk": ([("trunk", 2.6)], {}), "sink": ([("sink", 2.6)], {})},
    "look_humbaba_phase0": {"hang": ([("idle", 1)], {})},
    "look_humbaba_phase2": {"swipe": ([("long_swipe", 2)], {}), "overhead": ([("overhead", 2)], {}), "lunge": ([("lunge", 1.7)], {})},
    "look_humbaba_phase4": {"stand": ([("idle", 1)], {}), "sweep": ([("blade_sweep", 2)], {}), "throw": ([("chain", 1.45)], {})},
    "microraptor": {"stand": ([("ground", 0)], {}), "glide": ([("air", .4)], {}), "cling": ([("cling", 0)], {})},
    "sharovipteryx": {"stand": ([("ground", 0)], {}), "glide": ([("air", .4)], {}), "cling": ([("cling", 0)], {})},
    "pelican": {"wait": ([("wait", 1)], SAT), "fly": ([("fly", .3)], {}), "walk": ([W(.2)], {})},
    "frigatebird": {"wait": ([("wait", 1)], SAT), "fly": ([("fly", .6)], {}), "bank": ([("fly", 1.6)], {"root": [0, 0, 28]})},
    "seagull": {"walk": ([W(.1)], {}), "fly": ([("fly", .2)], {}), "swoop": ([("swoop", .6)], {})},
    "alien_cat": {"sit": ([("sit", 0)], {}), "run": ([W(.3)], {})},
    "tree_lurker": {"creep": ([W(.3)], {}), "reach": ([W(.9)], {})},
    "rock_troll": {"walk": ([W(.25)], {}), "strain": ([W(.7)], {})},
    "astronaut_husk": {"reach": ([], {"rightArm": [-78, 8, 0], "leftArm": [-64, -8, 0], "head": [8, 0, 0], "rightLeg": [22, 0, 0], "leftLeg": [-22, 0, 0]}), "look": ([], {"head": [-28, 20, 0], "rightArm": [-150, 0, 14], "leftArm": [6, 0, -6]})},
    "astronaut_parched": {"sit": ([], {"rightLeg": [-84, 10, 0], "leftLeg": [-84, -10, 0], "head": [24, 0, 0], "rightArm": [-34, 0, 0], "leftArm": [-20, 0, -8]}), "walk": ([], {"rightArm": [-34, 0, 0], "leftArm": [30, 0, 0], "rightLeg": [28, 0, 0], "leftLeg": [-28, 0, 0], "head": [10, -18, 0]})},
    "idiot": {"stand": ([], {}), "fall": ([], {"body": {"rotation": [78, 0, 0], "position": [0, 5, 0]}}), "tilt": ([], {"body": [0, 0, 24]})},
    "gigatitan": {"watch": ([("watch", 1)], {}), "strike": ([("strike", .4)], {}), "walk": ([W(.3)], {}), "glide": ([("glide", 1)], {})},
    # the gods: one body each, the most telling; the skeletons: one pose for each of the five kinds, which is their coat. What the game hides of them (daggers, the arm he carries) is made small here as well
    "nyarlathotep_phase3": {"loom": ([("a0", .5)], {})}, "hydra_1": {"coil": ([("a0", .5)], {})},
    **{m: {k: ([(f"{k}_idle", .5)], {b: {"scale": [0, 0, 0]} for b in ("dagR", "dagL", *(["armL"] if k == "spare_arm" else []))}) for k in ("jawbone", "thighbone", "spare_arm", "legless", "legs")} for m in ("evil_skeleton", "marrow_skeleton")},
    "devils_horse": {"rear": ([("attack", .3)], {}), "walk": ([W(.2)], {})},
}
# ---- LIFE: what moves while it stands. A clip of its own (the difference from the frozen moment, so nothing counts twice), or one written here for who has none.
# look(chain, [(second, turn, nod)], how long a turn takes): it looks there and holds. sway: a slow wave down a chain. twitch: a short jerk at these seconds.
def ease(a): return a * a * (3 - 2 * a)
def look(chain, seq, slow): return lambda t, T: _look(t, T, chain, seq, slow)
def _look(t, T, chain, seq, slow):
    k = max((i for i, q in enumerate(seq) if q[0] <= t), default=-1); now = seq[k]; old = seq[k - 1]; a = ease(min(1, ((t - now[0]) % T) / slow)); y, x = (old[j] + (now[j] - old[j]) * a for j in (1, 2)); w = [1.0] * (len(chain) - 1) + [1.6 if len(chain) > 1 else 1]; n = sum(w)
    return {b: ("rotation", [x * q / n, y * q / n, 0]) for b, q in zip(chain, w)}
def sway(chain, axis, much, beats, lag=.6, start=0): return lambda t, T: {b: ("rotation", [much * math.sin(2 * math.pi * beats * t / T - i * lag - start) * (j == axis) for j in range(3)]) for i, b in enumerate(chain)}
def twitch(bones, axis, much, at, long=.35): return lambda t, T: {b: ("rotation", [(much if i % 2 == 0 else -much) * sum(math.sin(math.pi * min(1, max(0, (t - a) / long))) for a in at) * (j == axis) for j in range(3)]) for i, b in enumerate(bones)}
def nod(bones, axis, much, at, long): return lambda t, T: {b: ("rotation", [much * sum(math.sin(math.pi * min(1, max(0, (t - a) / long))) for a in at) * (j == axis) for j in range(3)]) for b in bones}
N = lambda n, k="neck": [f"{k}{i}" for i in range(n)]
HEAD = ["head"]
NAMED = {"nyarlathotep_phase3": "nyarlathotep_1"}          # a phase has no name of its own
LIFE = {
    # the first bodies of the big ones: each its own way of looking
    "gigantoraptor": (9, [look(N(4) + HEAD, [(0, 0, 0), (1.1, 18, 0), (2, 30, 6), (4.2, -14, 4), (5, -26, -6), (7.4, 4, 0)], .25), sway(N(6, "tail"), 1, 1.6, 2), sway(["armR", "armL"], 2, 1.5, 3, math.pi)]),
    "deinocheirus": (14, [look(N(4) + HEAD, [(0, 0, 0), (2, 12, 10), (6, 16, 2), (8.5, -18, 0), (11.5, -6, 8)], 1.1), nod(["jaw"], 0, 7, [3, 3.9, 7, 12], .7), sway(N(7, "tail"), 1, 2, 2), sway(["body0"], 0, .6, 4)]),
    "saurophaganax": (12, [look(N(3) + HEAD, [(0, 0, 0), (2, 20, 2), (6.5, -18, 2)], 1.6), nod(["jaw"], 0, -6, [.5, 2.5, 4.5, 6.5, 8.5, 10.5], 1.4), sway(N(8, "tail"), 1, 2.6, 2, .45), sway(["body0"], 0, .7, 6)]),
    "maip": (8, [look(N(3) + HEAD, [(0, 0, 0), (.9, 16, -4), (2.6, 22, 4), (3.4, -20, 0), (6.2, 0, -4)], .3), nod(["jaw"], 0, -5, [1.5, 4.6], .5), sway(N(8, "tail"), 1, 3, 2, .45)]),
    "chupacabra": (7, [look(HEAD, [(0, 0, 0), (1, 20, -6), (3.2, -24, 4), (5.3, -6, -10)], .25), nod(["jaw"], 0, 8, [1.6, 1.9, 3.8], .25), sway(N(4, "tail"), 1, 5, 2, .7), twitch(["wingR", "wingL"], 2, 4, [2.4, 5.8])]),
    "shrew": (4, [look(HEAD, [(0, 0, 0), (.5, 14, -8), (1.2, 4, 6), (1.7, -16, -4), (2.9, -4, 6)], .15), nod(HEAD, 0, 4, [.6, .8, 1, 1.9, 2.1, 2.3], .14), sway(N(5, "tail"), 1, 4, 2, .7)]),
    "alien_dome": (9, [look(HEAD, [(0, 0, 0), (1.5, 28, 0), (4.5, -24, -6), (7.3, 4, 6)], .5), sway(["armR", "armL"], 0, 2.5, 3, math.pi)]),
    "alien_gun": (7, [look(HEAD, [(0, 0, 0), (1, 18, 4), (2.8, -22, 0), (5, -8, -4)], .35)]),
    "alien_cat": (8, [look(HEAD, [(0, 0, 0), (1.2, 26, 0), (3, 26, 12), (4.6, -22, 0)], .3), sway(["tail"], 1, 9, 3)]),
    # the sea: who swims goes on swimming (LOOP); these stand on the bottom
    "jaekelopterus": (8, [nod(["fingerR"], 1, -14, [.6, 4.4], 1), nod(["fingerL"], 1, 14, [1.4, 5], 1), sway(N(11, "tail"), 0, 1.1, 2, .4), sway(["paddleR", "paddleL"], 1, 6, 3, 1.2)]),
    "mixopterus": (7, [sway(N(9, "tail") + ["sting0", "sting1"], 0, 1.3, 2, .35), nod(["arm0R", "arm1R"], 1, 9, [.8, 3.9], .9), nod(["arm0L", "arm1L"], 1, -9, [1.5, 4.8], .9), sway(["paddleR", "paddleL"], 1, 5, 3, 1)]),
    "trilobite": (6, [sway(["antennaR"], 1, 12, 2), sway(["antennaL"], 1, 12, 3)]),
    # many legs: no head to turn, each feels and works with what it has
    "mantis": (10, [look(["head"], [(0, 0, 0), (1.2, 26, 0), (4.4, -30, 0), (7.5, -8, -6)], .2), sway(["neck"], 2, 1.6, 5), nod(["jawR"], 2, 10, [2, 2.4, 5.5], .3), nod(["jawL"], 2, -10, [2, 2.4, 5.5], .3), sway(N(5, "ring"), 0, .8, 3)]),
    "mantis_male": (9, [look(["head"], [(0, 0, 0), (.9, -24, 0), (3.1, 22, 0), (6, 6, 6)], .2), sway(["neck"], 2, 2.2, 6), sway(N(5, "ring"), 0, 1, 4)]),
    "scorpion": (8, [sway(N(5, "tail") + ["bulb"], 0, 1.5, 2, .5), sway(["tail0"], 1, 4, 1), nod(["fingerR"], 1, -16, [.8, 1.5, 5], .5), nod(["fingerL"], 1, 16, [2.6, 5.6, 6.2], .5)]),
    "solifuge": (4, [sway(["fangLR", "fangLL"], 0, 11, 4, math.pi), sway(["jawR", "jawL"], 0, 3, 4, math.pi), sway(["ring0"], 0, 1.6, 2)]),
    "amblypygid": (9, [sway(["feelR"], 1, 24, 2), sway(["feelL"], 1, 20, 3, 0, 1.2), sway(["foreR", "foreL"], 1, 3, 2, math.pi), sway(["jawR", "jawL"], 0, 5, 6, math.pi)]),
    "uropygid": (8, [sway(["tail1", "tail2", "tail3", "tail4", "tail5"], 1, 5, 2, .5), nod(["movR"], 1, 14, [1, 4.6], .6), nod(["movL"], 1, -14, [2, 5.4], .6), sway(["jawR", "jawL"], 0, 5, 5, math.pi)]),
    # the fliers on the ground
    "hatzegopteryx": (13, [look(N(3) + HEAD, [(0, 0, 0), (2, 14, 2), (5.2, 18, 14), (8, -16, 0), (11, -4, 4)], .7)]),
    "microraptor": (6, [look(HEAD, [(0, 0, 0), (.7, 26, 0), (1.6, 34, -8), (2.9, -18, 4), (4.3, -30, 0)], .12), sway(N(3, "tail"), 0, 2, 3)]),
    "sharovipteryx": (7, [look(HEAD, [(0, 0, 0), (1.9, 20, -6), (4, -18, 0)], .15), sway(N(5, "tail"), 1, 3, 1, .5)]),
    "seagull": (6, [look(HEAD, [(0, 0, 0), (.6, 28, 0), (2, -22, 6), (3.1, -30, -4), (4.6, 8, 0)], .15)]),
    # the basement
    "tree_lurker": (12, [sway(["armR", "armL"], 2, 2, 2, 2), sway(["armR", "armL"], 0, 2.5, 3, 1.4)]),                             # as a tree in the wind
    "rock_troll": (10, [sway(["arm_R", "arm_L"], 0, 5, 3, .8), nod(["arm_R"], 0, -16, [6.5], 1.6)]),
    "astronaut_husk": (9, [look(HEAD, [(0, 0, 0), (2, 22, 4), (5, -20, -4)], .9), sway(["rightArm", "leftArm"], 0, 3, 3, 1.1)]),
    "astronaut_parched": (11, [look(HEAD, [(0, 0, 0), (3, 12, 10), (7, -16, 4)], 1.2), sway(["rightArm", "leftArm"], 0, 2, 2, 1.5)]),
    "devils_horse": (5, [twitch(["wing0", "wing1", "wing1_copy", "wing0_copy"], 2, 5, [.6, .8, 1, 3.1, 3.3], .12), sway(["tail"], 0, 2, 2)]),
    "ant_larva": ("walk", .3),                                                                                                     # (its own clip, how fast)
    "gigatitan": ("watch", 1), "nyarlathotep_phase3": ("a0", .8, r"^(neck|sun|n\d\d|maw|skull|jaw)"), "hydra_1": ("a0", .8, r"^(nk|hd|jw|tg|tl)"),      # (and only these bones: three gods stand before one visitor)
    **{m: (6, [look(["neck", "head"], [(0, 0, 0), (1, 16, 0), (2.6, -18, 4), (4.4, -4, -6)], .25), nod(["jaw"], 0, 14, [.5, .9, 1.3, 3.2, 3.5], .3), sway(["foreR", "foreL"], 0, 3, 3, 1.1)]) for m in ("evil_skeleton", "marrow_skeleton")},
}
# its own clips over any pose, for who has them; idiot: a flat card, it stays as it is
OWN = ["idle", "life", "eyes"]
# a pose that is a moment of work goes on with that work. AIR: with the whole body, for nothing of it stands on the ground
WORK = {"eat", "sleep", "lay", "gnaw", "drum", "coil", "wait", "bow", "dig", "comb", "soft"}; AIR = {"swim", "fly", "air"}; WHOLE = {"anomalocaris": {"walk"}}
# the button "See It Move": its best moves one after another, [clip, how many rounds]. "poses": through the moments above, for who has no such clip
SHOW = {
    "look_therizinosaurus_canon": ["warn", "slash"], "komodo": [["move", 2], ["angry", 2]], "spitter": [["angry", 2], ["move", 3]], "kangaroo": [["walk", 3]], "alien_dome": [["walk", 3]], "alien_gun": [["walk", 3]],
    "mosasaur": [["swim", 1], ["attack", 2]], "elasmosaur": [["attack", 2], ["swim", 1]], "anomalocaris": [["walk", 2], ["attack", 3]], "trilobite": [["walk", 3]], "mantis": [["attack", 2], ["walk", 2]], "mantis_male": ["jump", ["walk", 2]],
    "scorpion": ["attack", ["walk", 2]], "solifuge": [["walk", 4], ["attack", 2]], "uropygid": ["attack", "spray"], "worker_ant": [["walk", 2], ["attack", 3]], "soldier_ant": [["walk", 2], ["attack", 3]], "ant_queen": [["attack", 2], ["walk", 2]],
    "look_termite_queen": ["lay", "lay"], "look_termite_king": ["bow", "bow"], "look_termite_jaws": ["drum", ["snap", 2]], "look_beetle_ball": ["dance", "walk"], "look_beetle_adult": ["toss", "dig"], "look_rhino_male": ["lift", "lift"], "look_rhino_female": ["dig"],
    "look_diprotodon_adult": ["charge"], "look_megatherium_adult": ["harvest", "attack"], "look_thylacoleo_adult": ["bite", "drop"], "look_whollydooleya_adult": ["scream", "attack"], "look_palorchestes_adult": ["rake", "dig"], "look_pangolin_adult": ["tongue", "curl", "uncurl"], "look_echidna_adult": ["trunk"],
    "look_humbaba_phase4": [["walk", 3]], "microraptor": [["air", 2], ["walk", 3]], "sharovipteryx": [["air", 2], ["walk", 3]], "pelican": [["walk", 2], ["fly", 2]], "frigatebird": [["fly", 2], ["walk", 2]], "seagull": [["walk", 3], ["fly", 3]], "hatzegopteryx": [["walk", 2], ["air", 2]],
    "shrew": [["walk", 4], ["attack", 2]], "jaekelopterus": [["walk", 1], ["attack", 2]], "mixopterus": [["attack", 2], ["walk", 2]], "amblypygid": [["attack", 2], ["walk", 2]], "alien_cat": [["walk", 3]], "devils_horse": [["walk", 2], ["attack", 2]],
    **{m: [["walk", 1], "attack"] for m in ("deinocheirus", "gigantoraptor", "saurophaganax", "maip", "chupacabra")},
    "gigatitan": [["strike", 2], ["call", 2]], "nyarlathotep_phase3": ["a13"], "hydra_1": ["a7"], "evil_skeleton": ["jawbone_dance"], "marrow_skeleton": ["jawbone_dance"],
    "tree_lurker": "poses", "rock_troll": "poses", "astronaut_husk": "poses", "astronaut_parched": "poses", "idiot": "poses", "ant_larva": "poses",
}
NEAR = (12, 18)                                                 # blocks from the eye: all of the motion, none of it
ROAM_NEAR = (24, 26)                                            # wider crisp viewing band for roaming exhibits so the sign and full crossing see full weight 1.0
ROAM_PILOT = {"look_therizinosaurus_canon"}                     # pilot exhibits: omit body_rotation_blocked and drive distinct client patrol loops around fixed anchors
ROAM = {
    "look_therizinosaurus_canon": {
        "speed": 0.755,                                         # blocks/s matched to walk clip stance speed (1.811 blocks per 2.4s stride) -> zero foot sliding
        "poses": {
            # East sentinel (anchor 3.6, 120.0, yaw 172): 29.0s loop, steps east-northeast, combs, feeds, returns
            "warn": [
                ("rest", 4.6, {"look": [(0.0, 6, 0), (1.4, -14, -2), (3.1, 10, 2)]}),
                ("turn", 1.2, -40.0),
                ("walk", 2.4, None),
                ("turn", 1.2, 56.0),
                ("comb", 4.0, None),
                ("feed", 3.0, {"dip": 1.0, "look": [(0.0, 8, 0), (2.2, 4, -4)]}),
                ("turn", 2.2, 124.0),
                ("walk", 2.4, None),
                ("turn", 2.4, -140.0),
                ("rest", 5.6, {"look": [(0.0, 0, 0), (1.6, 16, 0), (3.8, -6, -3)]}),
            ],
            # West grazer (anchor -6.0, 121.6, yaw -154): 37.0s loop (coprime with 29.0s), steps north-northeast, turns via open east/center (-90 deg) away from west boulder, feeds twice, combs, returns
            "stand": [
                ("rest", 7.0, {"look": [(0.0, 0, 0), (2.0, -16, 2), (4.8, 12, -2)]}),
                ("turn", 0.8, 12.0),
                ("walk", 2.4, None),
                ("turn", 1.0, -16.0),
                ("feed", 5.2, {"dip": 2.0, "look": [(0.0, -8, 0), (2.6, 8, -3), (4.3, -4, 0)]}),
                ("comb", 4.0, None),
                ("turn", 2.6, -164.0),
                ("walk", 2.4, None),
                ("turn", 2.8, 168.0),
                ("rest", 8.8, {"look": [(0.0, 0, 0), (2.4, -14, -2), (5.6, 14, 2), (7.6, 0, 0)]}),
            ],
        },
    }
}
LEGS = re.compile(r"^(leg|shin|foot|feet|thigh|meta|toe|tibia|tarsus|t[ai]\d|hind|lg\d|ar\d|l[0-5]\d$|rightLeg|leftLeg|sail)", re.I)
def tree(mob):
    try: g = mob_raster.geometry(next(iter(client(mob)["geometry"].values())))["bones"]
    except KeyError: return {}                                     # a body of the game itself
    return {b["name"]: b.get("parent") for b in g}
def planted(up):
    """every leg, what hangs on it and what carries it"""
    codes = {"HL", "HR", "FL", "FR"} if "HL" in up else {"TL", "TR"} if "TR" in up else set(); legs = {b for b in up if b in codes or LEGS.match(b)}; out = set()
    for b in up:
        c = b
        while c:
            if c in legs: out.add(b); break
            c = up.get(c)
    for b in legs:
        while b: out.add(b); b = up.get(b)
    return out
def thin(ks, tol):
    """keys of one channel without those a straight line gives anyway"""
    keep = [0, len(ks) - 1]; todo = [(0, len(ks) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        (ta, va), (tb, vb) = ks[a], ks[b]; d = [np.abs(v - (va + (vb - va) * (t - ta) / (tb - ta))).max() for t, v in ks[a + 1:b]]; i = int(np.argmax(d))
        if d[i] > tol: keep.append(a + 1 + i); todo += [(a, a + 1 + i), (a + 1 + i, b)]
    return [ks[i] for i in sorted(set(keep))]
def clip(curves, T, pace=1):
    """{bone: {channel: [(second, value)]}} -> a clip, only what moves"""
    R = lambda v: [round(float(x), 2) + 0.0 for x in v]; bones = {}
    for b, chs in curves.items():
        for ch, ks in chs.items():
            rest = 1 if ch == "scale" else 0; tol = {"rotation": .25, "position": .04, "scale": .02}[ch]
            if max(np.abs(v - rest).max() for _, v in ks) < tol: continue
            bones.setdefault(b, {})[ch] = {f"{t / pace:.2f}": R(v) for t, v in thin(ks, tol)}
    return {"loop": True, "animation_length": round(T / pace, 2), "bones": bones}
def moves(mob): bake(mob, []); return {n: mob_raster.ANIM[x] for n, x in client(mob).get("animations", {}).items() if x in mob_raster.ANIM}
def value(a, b, ch, t): return number(a["bones"].get(b, {}).get(ch), t, (1, 1, 1) if ch == "scale" else (0, 0, 0))
def own(mob, name, t0, free, pace=1):
    """a clip of the mob, less the moment t0 that the pose already holds"""
    a = moves(mob)[name]; T = float(a["animation_length"]); n = max(8, int(math.ceil(T / .1))); out = {}
    for b, chs in a["bones"].items():
        if b not in free: continue
        for ch in ("rotation", "position", "scale"):
            if not isinstance(chs.get(ch), dict): continue
            z = value(a, b, ch, t0)
            if ch == "scale" and abs(z - 1).max() > .01: continue    # the pose has made it smaller or larger: left alone
            out.setdefault(b, {})[ch] = [(T * i / n, value(a, b, ch, T * i / n) - (z - 1 if ch == "scale" else z)) for i in range(n + 1)]
    return clip(out, T, pace)
def made(T, parts, free, up):
    n = int(T * 10); out = {}
    for i in range(n + 1):
        t = T * i / n; now = {}
        for f in parts:
            for b, (ch, v) in f(t % T, T).items(): now[b] = now.get(b, 0) + np.array(v, float)
        for b, v in now.items():
            if up and b not in up: raise SystemExit(f"no bone {b}")
            if b in free: out.setdefault(b, {"rotation": []})["rotation"].append((t, v))
    return clip(out, T)
def build_roam(mob, pose_name, pose_spec, seq, speed):
    """Compile a closed client-side living patrol loop around the fixed anchor as an additive delta over the frozen pose.
    At weight 1.0: base_pose + delta = exact target locomotion; at weight 0.0: frozen base_pose. Zero server teleports."""
    M = moves(mob); base = bake(mob, *pose_spec); sc = float(str(client(mob).get("scripts", {}).get("scale", 1)).split(":")[-1])
    upb = 16.0 / sc; spd_u = speed * upb; T = round(sum(d for _, d, _ in seq), 2); BLEND = 0.35
    eye_bones = {"lidL", "liddL", "lidR", "liddR"}
    neck_chain = ["neck0", "neck1", "neck2", "neck3", "neck4", "head"]
    # Precompute segment intervals and exact anchor-relative pivot trajectory (pos_x, pos_z, yaw_deg)
    segs = []; t0 = 0.0; px = 0.0; pz = 0.0; yaw = 0.0
    for kind, dur, meta in seq:
        segs.append((t0, t0 + dur, kind, dur, meta, px, pz, yaw))
        if kind == "turn": yaw += float(meta)
        elif kind == "walk":
            r = math.radians(yaw); dist = spd_u * dur
            px += -math.sin(r) * dist; pz += -math.cos(r) * dist
        t0 += dur
    # Verify exact closed loop back to anchor (0, 0, 0)
    if abs(px) > 1.0 or abs(pz) > 1.0 or abs(yaw) > 0.5:
        raise SystemExit(f"roam loop for {mob}:{pose_name} not closed: ({px:.2f}, {pz:.2f}, {yaw:.2f})")
    def sample_clip(name, lt):
        a = M[name]; L = float(a["animation_length"]); lt = lt % L
        out = {}
        for b, chs in a["bones"].items():
            if b in eye_bones or b == "pivot": continue
            o = {}
            for ch in ("rotation", "position"):
                if ch in chs: o[ch] = value(a, b, ch, lt)
            if o: out[b] = o
        return out
    def seg_pose(seg, t_rel):
        _, _, kind, dur, meta, _, _, _ = seg
        if kind == "walk": return sample_clip("walk", t_rel)
        if kind == "turn": return sample_clip("turnl" if float(meta) > 0 else "turnr", t_rel)
        if kind == "comb": return sample_clip("comb", t_rel)
        p = sample_clip("idle", t_rel)
        # Layer gentle look cadence and/or feeding bow on neck/head/arms during rest/feed
        if meta and "look" in meta:
            lk = _look(t_rel, dur, neck_chain, meta["look"], 0.65)
            for b, (_, v) in lk.items():
                p.setdefault(b, {})["rotation"] = p.get(b, {}).get("rotation", np.zeros(3)) + np.array(v, float)
        if kind == "feed":
            dips = float((meta or {}).get("dip", 1.0))
            # Smooth bell-shaped browsing dips: neck and head dip toward snow/shoots while scythe arms tuck slightly back/up so claws stay well above floor
            phase = min(1.0, max(0.0, (t_rel - 0.35) / max(0.5, dur - 0.7)))
            bow = math.sin(math.pi * phase * dips) ** 2 if 0.0 < phase < 1.0 else 0.0
            for b, deg in (("chest", 3.5), ("neck0", 6.5), ("neck1", 7.5), ("neck2", 7.5), ("neck3", 6.0), ("neck4", 4.5), ("head", 4.0), ("jaw", -8.0 * abs(math.sin(t_rel * 4.0))), ("UL", -10.0), ("UR", -10.0), ("FL", -6.0), ("FR", -6.0)):
                p.setdefault(b, {})["rotation"] = p.get(b, {}).get("rotation", np.zeros(3)) + np.array([deg * bow, 0.0, 0.0])
        return p
    def pivot_at(t):
        for s0, s1, kind, dur, meta, sx, sz, syaw in segs:
            if t < s1 or s1 >= T - 1e-6:
                u = min(1.0, max(0.0, (t - s0) / dur))
                if kind == "turn":
                    return np.array([sx, 0.0, sz]), np.array([0.0, syaw + float(meta) * ease(u), 0.0])
                if kind == "walk":
                    # Smooth step-matched progress: constant velocity inside stance with gentle 10% ease at start/end
                    r = math.radians(syaw); dist = spd_u * dur * u
                    return np.array([sx - math.sin(r) * dist, 0.0, sz - math.cos(r) * dist]), np.array([0.0, syaw, 0.0])
                return np.array([sx, 0.0, sz]), np.array([0.0, syaw, 0.0])
        return np.zeros(3), np.zeros(3)
    all_bones = {b for name in ("idle", "walk", "turnr", "turnl", "comb") if name in M for b in M[name]["bones"] if b not in eye_bones} | set(base.keys()) | {"pivot"}
    n = int(round(T * 10)); curves = {}
    for i in range(n + 1):
        t = T * i / n; t_mod = t % T
        # Find active segment and blend smoothly across boundaries (including wrap T -> 0)
        idx = next((j for j, s in enumerate(segs) if t_mod < s[1]), len(segs) - 1)
        seg = segs[idx]; t_rel = t_mod - seg[0]
        cur = seg_pose(seg, t_rel)
        if t_rel < BLEND:
            prev = segs[(idx - 1) % len(segs)]
            prv = seg_pose(prev, prev[3] - (BLEND - t_rel))
            w = ease(t_rel / BLEND)
        else:
            prv = None; w = 1.0
        ppos, prot = pivot_at(0.0 if i == n else t_mod)
        for b in all_bones:
            for ch in ("rotation", "position"):
                if b == "pivot":
                    val = prot if ch == "rotation" else ppos
                else:
                    v1 = cur.get(b, {}).get(ch, np.zeros(3))
                    if prv is not None:
                        v0 = prv.get(b, {}).get(ch, np.zeros(3))
                        val = v0 + (v1 - v0) * w
                    else:
                        val = v1
                b0 = np.array(base.get(b, {}).get(ch, (0.0, 0.0, 0.0)), float)
                delta = val - b0
                curves.setdefault(b, {}).setdefault(ch, []).append((t, delta))
    R = lambda v: [round(float(x), 2) + 0.0 for x in v]; bones = {}
    for b, chs in curves.items():
        for ch, ks in chs.items():
            tol = 0.35 if ch == "rotation" else 0.06
            if max(np.abs(v).max() for _, v in ks) < tol: continue
            bones.setdefault(b, {})[ch] = {f"{t:.2f}": R(v) for t, v in thin(ks, tol)}
    return {"loop": True, "animation_length": T, "bones": bones}
def life(mob, poses):
    """{name of a clip: clip}, and for each pose the names it plays"""
    up = tree(mob); free = set(up) - planted(up) if up else {"head", "rightArm", "leftArm"}; M = moves(mob) if up else {}; clips, plays = {}, {}
    if mob in ROAM:
        spec = ROAM[mob]
        if "eyes" in M and len(M["eyes"].get("bones", {})): clips["live_eyes"] = own(mob, "eyes", 1, free)
        for idx, (k, pspec) in enumerate(poses.items()):
            seq = spec["poses"].get(k)
            if seq:
                cname = f"live_roam_{idx}"
                clips[cname] = build_roam(mob, k, pspec, seq, spec["speed"])
                plays[k] = [cname] + (["live_eyes"] if "live_eyes" in clips else [])
            else:
                plays[k] = ["live_eyes"] if "live_eyes" in clips else []
        return {k: v for k, v in clips.items() if v["bones"]}, {k: [b for b in p if clips[b]["bones"]] for k, p in plays.items()}
    base = []
    if mob in LIFE and isinstance(LIFE[mob][0], str): base = ["live"]; n, pace, *only = LIFE[mob]; some = {b for b in free if re.match(only[0], b)} if only else free; clips["live"] = own(mob, n, next((t for ps, _ in poses.values() for m, t, *_ in ps if m == n), next(iter(poses.values()))[0][0][1]), some, pace)
    elif mob in LIFE: base = ["live"]; clips["live"] = made(*LIFE[mob], free, up)
    else:
        for n in OWN:
            if n in M and len(M[n].get("bones", {})): clips["live_" + n] = own(mob, n, 1, free); base.append("live_" + n)
    for k, (parts, _) in poses.items():
        plays[k] = [] if k in ("sleep", "curl") and mob != "ant_larva" else base                 # asleep, or rolled up: nobody looks about
        if not parts or parts[-1][0] not in WORK | AIR | WHOLE.get(mob, set()): continue
        n, t0 = parts[-1][:2]
        if "animation_length" not in M[n]: continue
        c = own(mob, n, t0, set(up) if n in AIR | WHOLE.get(mob, set()) else free, .8 if n in AIR else 1)
        if c["bones"]: clips["work_" + k] = c; plays[k] = ["work_" + k] + [b for b in base if b in ("live_eyes",) and n not in AIR]
    return {k: v for k, v in clips.items() if v["bones"] and any(k in p for p in plays.values())}, {k: [b for b in p if clips[b]["bones"]] for k, p in plays.items()}
def show(mob, poses):
    """[(name, clip, seconds)]: the moves behind the button, with no time or sound of their own"""
    w = SHOW.get(mob, "poses")
    if w == "poses":
        ks = list(poses); still_ = {k: bake(mob, *poses[k]) for k in ks}; order = [ks[0], *ks[1:], ks[0]] if len(ks) > 1 else ks * 2; T = 1.6 * (len(order) - 1) + .8; out = {}
        for b in {b for p in still_.values() for b in p}:
            for ch in {c for p in still_.values() for c in p.get(b, {})}:
                at = lambda t: (lambda i, a: (lambda u, v: u + (v - u) * ease(a))(*(np.array(still_[order[j]].get(b, {}).get(ch, (1, 1, 1) if ch == "scale" else (0, 0, 0)), float) for j in (i, min(i + 1, len(order) - 1)))))(min(int(t / 1.6), len(order) - 1), min(1, (t % 1.6) / .7) if int(t / 1.6) < len(order) - 1 else 0)
                out.setdefault(b, {})[ch] = [(T * i / 60, at(T * i / 60)) for i in range(61)]
        return [("act1", clip(out, T), T)]
    M = moves(mob); out = []
    for i, x in enumerate(w):
        n, times = x if isinstance(x, list) else (x, 1); a = M[n]; T = float(a["animation_length"]); same = not {"anim_time_update", "sound_effects", "particle_effects", "timeline", "blend_weight"} & set(a) and a.get("loop") is True; c = client(mob)["animations"][n] if same else {"loop": True if times > 1 else "hold_on_last_frame", "animation_length": T, "bones": a["bones"]}; out.append((f"act{i + 1}", c, round(T * times, 2)))
    return out
AGES = ("young", "teen", "adult")
SUNK = {"dig", "sink"}; FOOT = {"look_humbaba_phase4": .48}            # these have their claws in the ground, as they are; his blade hangs lower than he stands, so this is the height of his feet
def dump(path, d): os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "w").write(json.dumps(d, separators=(",", ":")) + "\n")
def build(mob, poses):
    n = f"still_{mob}"; src = json.load(open(f"{H}/entities/{mob}.json")); e = src["minecraft:entity"]; c = client(mob); groups = e.get("component_groups", {}); ages = {a: groups["qol:" + a]["minecraft:scale"] for a in AGES if "minecraft:scale" in groups.get("qol:" + a, {})}
    # as many coats as the render controller knows
    rcs = {}
    for f in os.listdir(f"{RP}/render_controllers"): rcs.update(json.load(open(f"{RP}/render_controllers/{f}")).get("render_controllers", {}))
    coats = max(len(c["textures"]), 1); names = list(poses); rcn = c["render_controllers"]; rcn = [x if isinstance(x, str) else next(iter(x)) for x in rcn]
    props = {"qol:pose": {"type": "int", "range": [0, max(1, len(names) - 1)], "default": 0, "client_sync": True}, "qol:coat": {"type": "int", "range": [0, max(1, coats - 1)], "default": 0, "client_sync": True}, "qol:show": {"type": "int", "range": [0, 3], "default": 0, "client_sync": True}}
    size = e["components"].get("minecraft:collision_box", {"width": 1, "height": 1}); comp = {"minecraft:type_family": {"family": ["qol_still", "inanimate"]}, "minecraft:health": {"value": 20, "max": 20}, "minecraft:collision_box": size, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:nameable": {}, "minecraft:persistent": {}, "minecraft:knockback_resistance": {"value": 1.0}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no" if src["format_version"] >= "1.26" else False}]}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True, "breathes_air": True}, "minecraft:fire_immune": {}, **({} if mob in ROAM_PILOT else {"minecraft:body_rotation_blocked": {}}), "minecraft:conditional_bandwidth_optimization": {}}
    if e["components"].get("minecraft:scale"): comp["minecraft:scale"] = e["components"]["minecraft:scale"]
    d = {"description": {"identifier": f"qol:{n}", "is_spawnable": False, "is_summonable": True, "is_experimental": False, "properties": props}, "components": comp}
    if ages: d["component_groups"] = {f"qol:{a}": {"minecraft:scale": s} for a, s in ages.items()}; d["events"] = {f"qol:{a}": {"remove": {"component_groups": [f"qol:{b}" for b in ages if b != a]}, "add": {"component_groups": [f"qol:{a}"]}} for a in ages}
    dump(f"{H}/entities/{n}.json", {"format_version": min(src["format_version"], "1.26.0"), "minecraft:entity": d})
    # what is seen: the mob's own parts, the coat by property, one frozen pose at a time
    new = []
    for r in rcn:
        if r not in rcs: new.append(r); continue
        t = json.dumps(rcs[r], separators=(",", ":")); t = re.sub(r"(?:query|q)\.variant|(?:query|q)\.property\('qol:(?:look_coat|kind|dress)'\)", "query.property('qol:coat')", t); t = re.sub(r"(?:query|q)\.property\('(?!qol:coat)[^']+'\)", "0.0", t); m = f"controller.render.qol_{n}" + (f"_{len(new)}" if new else ""); new.append(m); dump(f"{RP}/render_controllers/{n}{'_' + str(len(new) - 1) if len(new) > 1 else ''}.render_controllers.json", {"format_version": "1.8.0", "render_controllers": {m: json.loads(t)}})
    an, short = {}, {}; add = lambda k, a: (an.__setitem__(f"animation.qol_{n}.{k}", a), short.__setitem__(k, f"animation.qol_{n}.{k}"))
    for k, (parts, extra) in poses.items(): add(k, {"loop": True, "animation_length": 1.0, "bones": {b: v for b, v in bake(mob, parts, extra).items() if v}})
    clips, plays = life(mob, poses); acts = show(mob, poses)
    for k, a in clips.items(): add(k, {**a, "anim_time_update": "query.life_time + variable.phase"})
    for k, a, _ in acts:
        if isinstance(a, str): short[k] = a                      # its own clip, as it is
        else: add(k, a)
    dump(f"{RP}/animations/{n}.animation.json", {"format_version": "1.8.0", "animations": an})
    n_near = ROAM_NEAR if mob in ROAM else NEAR
    near = f"math.clamp(({n_near[1]} - query.distance_from_camera) / {n_near[1] - n_near[0]}, 0.0, 1.0)"; on = {k: [i for i, p in enumerate(names) if k in plays[p]] for k in clips}; cond = lambda l: " || ".join(f"query.property('qol:pose') == {i}" for i in l)
    go = lambda here: [{"rest" if j == 0 else f"show{j}": f"query.property('qol:show') == {j}"} for j in range(len(acts) + 1) if j != here]
    states = {"rest": {"animations": [{k: cond([i])} for i, k in enumerate(names)] + [{k: f"({cond(l)}) ? {near} : 0.0"} for k, l in on.items()], "transitions": go(0), "blend_transition": .4}, **{f"show{j + 1}": {"animations": [f"act{j + 1}"], "transitions": go(j + 1), "blend_transition": .4} for j in range(len(acts))}}
    dump(f"{RP}/animation_controllers/{n}.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": {f"controller.animation.qol_{n}": {"initial_state": "rest", "states": states}}}); short["scene"] = f"controller.animation.qol_{n}"
    v = {"identifier": f"qol:{n}", "materials": c["materials"], "textures": c["textures"], "geometry": c["geometry"], "animations": short, "scripts": {"initialize": ["variable.phase = math.random(0.0, 60.0);"], "animate": ["scene"]}, "render_controllers": new}
    if "scale" in c.get("scripts", {}): v["scripts"]["scale"] = c["scripts"]["scale"]
    dump(f"{RP}/entity/{n}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": v}})
    return {"poses": names, "coats": coats, "ages": list(ages), "show": [q for *_, q in acts], "tone": tones(mob, coats), "w": size["width"], "h": size["height"]}
GROUNDS = "snow calcite diorite smooth_sandstone packed_ice grass_block podzol moss_block coarse_dirt dirt dirt_with_roots mud packed_mud sand red_sand red_sandstone gravel clay stone tuff andesite cobbled_deepslate green_concrete green_terracotta lime_terracotta brown_terracotta red_terracotta orange_terracotta yellow_terracotta cyan_terracotta gray_terracotta light_gray_terracotta white_terracotta blue_terracotta light_blue_terracotta pink_terracotta hardened_clay black_concrete gray_concrete light_gray_concrete brown_concrete blue_concrete light_blue_concrete orange_concrete sandstone smooth_sandstone smooth_stone blackstone netherrack soul_soil crimson_nylium basalt".split()
def lab(c):
    c = np.array(c, float) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92) @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / (.9505, 1, 1.089); f = np.where(c > .008856, np.cbrt(c), 7.787 * c + 16 / 116); return [round(float(x)) for x in (116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2]))]
def tones(mob, coats):
    """the mean colour of each coat, as much of every face as one sees from the side and the front (CIELAB): the scene picks floor and backdrop by it"""
    out = []
    for c in range(coats):
        n = np.zeros(3); k = 0
        for P, T in mob_raster.faces(mob, c, {}):
            N = np.cross(P[1] - P[0], P[3] - P[0]); a = np.linalg.norm(N)
            if a < 1e-9 or N[1] / a < -.5: continue                # the belly is not seen
            on = T[..., 3] > 127
            if on.any(): a *= on.mean(); n += T[..., :3][on].mean(0) * a; k += a
        out.append(lab(n / max(k, 1e-9)))
    return out
if __name__ == "__main__":
    from zoo_common import color
    only = [a for a in sys.argv[1:] if not a.startswith("-")] if "--only" in sys.argv else None
    def write(out): open(f"{H}/scripts/zoo_stills.js", "w").write("// GENERATED by make_stills.py. Do not edit. What each still can do: its poses in order, how many coats, its ages, its size, how long its moves take, its colour (CIELAB), and how far each pose is lifted to stand on its feet (foot).\nexport const STILLS = {\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(v)}" for k, v in out.items()) + "\n};\n// the colour of the blocks that lie under and behind them\nexport const TONES = " + json.dumps({b: lab(color(b)) for b in GROUNDS}) + ";\n")
    shown = {m: STILLS[m] for m in json.loads(subprocess.run(["node", "--input-type=module", "-e", f"import {{ DIORAMAS }} from '{H}/scripts/zoo_dioramas.js'; console.log(JSON.stringify([...new Set(Object.values(DIORAMAS).flatMap((d) => d.cast.map((c) => c[0])))]))"], capture_output=True, text=True, check=True).stdout)}
    if only:
        stills_path = f"{H}/scripts/zoo_stills.js"
        raw = open(stills_path, encoding="utf-8").read()
        def patch_lines(updates):
            txt = raw
            for k, v in updates.items():
                txt = re.sub(rf'^ {re.escape(json.dumps(k))}: .*?(,?)$', f' {json.dumps(k)}: {json.dumps(v)}\\1', txt, count=1, flags=re.M)
            open(stills_path, "w", encoding="utf-8").write(txt)
        out = {m: build(m, shown[m]) for m in only}; patch_lines(out)
        import still_space
        for m in only:
            v = out[m]
            def low(i, p):
                f = still_space.figure(m, p, i if m.endswith("_skeleton") else 0, "adult" if "adult" in v["ages"] else None); y = [float(still_space.points(f, b)[:, 1].min()) for b in (None, *(b for n, _, b in still_space.moments(f) if n == "rest"))]; return -(min(y) + max(y)) / 2
            foot = [FOOT.get(m) or (0 if p in SUNK else round(low(i, p), 2) + 0) for i, p in enumerate(v["poses"])]
            if any(abs(f) >= .03 for f in foot): v["foot"] = foot
        patch_lines(out); print(len(only), "stills updated:", ", ".join(only)); sys.exit(0)
    for d in (f"{H}/entities", *(f"{RP}/{k}" for k in ("entity", "animations", "animation_controllers", "render_controllers"))):          # whoever left the museum leaves no files
        for f in os.listdir(d):
            if f.startswith("still_") and re.sub(r"(_\d+)?\.(entity|animation|animation_controllers|render_controllers)?\.?json$", "", f)[6:] not in shown and re.sub(r"\..*$", "", f)[6:] not in shown: os.remove(f"{d}/{f}")
    out = {m: build(m, p) for m, p in shown.items()}; write(out)
    import still_space                      # reads what was just written
    for m, v in out.items():
        def low(i, p):                         # the middle of what its lowest point does, held and in its small motion
            f = still_space.figure(m, p, i if m.endswith("_skeleton") else 0, "adult" if "adult" in v["ages"] else None); y = [float(still_space.points(f, b)[:, 1].min()) for b in (None, *(b for n, _, b in still_space.moments(f) if n == "rest"))]; return -(min(y) + max(y)) / 2
        foot = [FOOT.get(m) or (0 if p in SUNK else round(low(i, p), 2) + 0) for i, p in enumerate(v["poses"])]        # of the skeletons each pose is another body
        if any(abs(f) >= .03 for f in foot): v["foot"] = foot
    write(out)
    p = f"{RP}/texts/en_US.lang"; t = open(p, encoding="utf-8").read(); keep = [l for l in t.split("\n") if not l.startswith("entity.qol:still_")]; name = {m: next((l.split("=", 1)[1] for l in keep if l.startswith(f"entity.qol:{NAMED.get(m, m)}.name=")), m) for m in shown}
    while keep and not keep[-1].strip(): keep.pop()
    open(p, "w", encoding="utf-8").write("\n".join(keep + [f"entity.qol:still_{m}.name={v.strip()}, still" for m, v in name.items()]) + "\n"); print(len(out), "stills,", sum(len(v["poses"]) for v in out.values()), "poses")
