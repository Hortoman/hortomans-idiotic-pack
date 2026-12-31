"""Writes the dances of the boogie bomb: a clip for every skeleton of the pack and of the game that can be understood, and the list that says who uses which.
    VANILLA=<bedrock-samples>/resource_pack python3 make_dances.py            -> QoL_RP/animations/dance_*.animation.json, QoL_BP/scripts/dance_data.js
    ... make_dances.py add NAME ...                                          only new ones, by the name of their entity file: a minute instead of five, and no Mojang files needed
    ... make_dances.py look OUT.png                                          a picture of each one instead
Run it again after a new mob, a new body or new steps. Whoever is not in the list dances anyway, without a clip: scripts/boogie.js turns it and makes it hop."""
import glob, hashlib, json, os, sys
import numpy as np
import bodies
from fit import Body, modern
from guess import guess
from steps import DANCES, Dance
HERE = os.path.dirname(os.path.abspath(__file__)); RP = bodies.RP; BP = os.path.join(HERE, "..", "..", "QoL_BP")
BEAT = 60 / 132; ROUTINE = {"default": (14, 1), "gangnam": (16, 1), "carlton": (3, 4)}          # beats of one round, rounds in a dance: all of them on the beat of the music, whoever dances what
THINGS = "lab_board cost_body beam cat_shot laser_ ufo chainsword splash foreskin study_bar idiot boogie anomalocaris mosasaur elasmosaur ant_larva look_rhino_grub look_humbaba_phase0 look_humbaba_phase3 look_humbaba_erased look_humbaba_dying humbaba_phase0 humbaba_phase3 humbaba_dying humbaba_erased humbaba_remains humbaba_skin".split()
SAME = {"solifuge": "solifuge", "amblypygid": "amblypygid", "look_baryonyx_concept": "baryonyx", "look_therizinosaurus_canon": "therizinosaurus", "look_humbaba_phase1": "humbaba", "look_humbaba_phase2": "humbaba", "look_humbaba_phase4": "humbaba", "humbaba_phase1": "humbaba", "humbaba_phase2": "humbaba", "humbaba_phase4": "humbaba"}                                     # tuned by hand in bodies.py
TAILS = {"megatherium": ["tail0", "tail1", "tail2", "tail3"], "palorchestes": ["tail0", "tail1", "tail2", "tail3", "tail4"], "pangolin": ["tail0", "tail1", "tail2", "tail3", "tail4", "tail5"], "thylacoleo": ["tail0", "tail1", "tail2", "tail3", "tail4"], "whollydooleya": ["tail0", "tail1", "tail2", "tail3"], "diprotodon": ["tail", "tail2"]}
HAND = {"baryonyx": dict(hands=[["palmR", "palmL"]], feet=["footR", "footL"], tail=[f"tail{i}" for i in range(8)]), "look_baryonyx_fossil_mix": dict(hands=[["hand_right", "hand_left"]], feet=["foot_right", "foot_left"], tail=[f"tail{i}" for i in range(1, 6)]),
        "spitter": dict(hands=[["foreR", "foreL"]], feet=["footR", "footL"], tail=[f"tail{i}" for i in range(6)]),
        "alien_gun": dict(hands=[["armR", "armL"]], feet=["legR", "legL"]), "alien_dome": dict(hands=[["armR", "armL"]], feet=["legR", "legL"]), "tree_lurker": dict(hands=[["armR", "armL"]], feet=["legR", "legL"]),
        **{f"look_{k}_adult": dict(hands=[["FR3", "FL3"]], feet=["HR3", "HL3"], tilt=62, **({"tail": t} if (t := TAILS.get(k)) else {})) for k in "diprotodon echidna megatherium palorchestes pangolin thylacoleo whollydooleya".split()},
        **{f"look_therizinosaurus_{k}": dict(hands=[["WR", "WL"]], feet=["PR", "PL"], crawls=False, tail=["tail0", "tail1", "tail2", "tail3", "tail4"]) for k in ("cassowary", "condor", "crane")}}
HIDDEN = {"look_humbaba_phase4": ["away"], "humbaba_phase1": ["dung"], "humbaba_phase2": ["dung"], "humbaba_phase4": ["away"]}                  # bones that every clip of its own keeps too small to see: a dance replaces those clips, so it must hide them itself
LOOSE_THINGS = ("away", "seg", "pool", "dung", "sword", "link")
NAMED = {f"humbaba_phase{i}": f"humbaba_{i}" for i in (1, 2, 4)}                                                          # its name in the game, where that is not the name of the file
APART = tuple("armadillo axolotl cat ocelot creeper frog polar_bear sniffer strider copper_golem".split())                 # their bare geometry is in pieces that only a clip of Mojang puts together: looked at one by one, 2026-12-30
class Slow:
    """a dance at the pace of the music"""
    def __init__(s, d, length): s.d, s.length, s.name = d, length, d.name
    def at(s, t): return s.d.at(t / s.length * s.d.length)
def ours():
    out = []
    for f in sorted(glob.glob(RP + "/entity/*.entity.json")):
        n = os.path.basename(f)[:-12]
        if n.startswith("still_") or any(n.startswith(t) for t in THINGS): continue
        c = json.load(open(f))["minecraft:client_entity"]["description"]; g = c["geometry"].get("suit") or c["geometry"].get("default") or next(iter(c["geometry"].values()))
        try: G = bodies.ours(g.replace("geometry.", "", 1))
        except StopIteration: out.append((n, None, None, "no geometry of ours")); continue
        if n in HIDDEN: G = json.loads(json.dumps(G)); [b.pop("cubes", 0) for b in G["bones"] if b["name"].startswith(LOOSE_THINGS)]          # what is hidden or hangs from the hand does not count as body
        if n in SAME: k = dict(bodies.MOBS[SAME[n]]); k["pose"] = k["pose"]() if "pose" in k else None
        else:
            k = dict(HAND[n]) if n in HAND else guess(G); pose = None
            if k is not None and n.startswith("look_") and "idle" in c.get("animations", {}):
                pose = bodies.still(n)
                if n not in HAND: k = guess_posed(G, pose) or k
            if k is not None: k["pose"] = pose
        out.append((n, G, k, "" if k else "nothing found"))
    return out
def guess_posed(G, pose):
    G = json.loads(json.dumps(G))
    for b in G["bones"]:
        if b["name"] in pose: b["rotation"] = np.add(b.get("rotation") or (0, 0, 0), pose[b["name"]].get("rotation", (0, 0, 0))).tolist()
    return guess(G)
def vanilla():
    V = os.environ["VANILLA"]; geo = {}
    def add(k, bones, up): geo[k] = (bones, up)
    for f in [V + "/models/mobs.json"] + sorted(glob.glob(V + "/models/entity/*.json")):
        try: d = json.load(open(f))
        except ValueError: continue                                                             # some of Mojang's files have remarks in them
        if isinstance(d.get("minecraft:geometry"), list): [add(g["description"]["identifier"], g.get("bones", []), None) for g in d["minecraft:geometry"]]
        for k, g in d.items():
            if k.startswith("geometry."): a, _, b = k.partition(":"); add(a, g.get("bones", []), b or None)
    def bones(k):
        b, up = geo[k]; o = bones(up) if up in geo else {}; o = {n: dict(v) for n, v in o.items()}; [o.setdefault(x["name"].lower(), {}).update({**x, "name": x["name"].lower(), **({"parent": x["parent"].lower()} if x.get("parent") else {})}) for x in b]; return o                # the game does not mind capitals, and Mojang mixes them
    out = []
    for f in sorted(glob.glob(V + "/entity/*.json")):
        try: c = json.load(open(f))["minecraft:client_entity"]["description"]
        except (ValueError, KeyError): continue
        n = c["identifier"].split(":")[1]; age = [int(x) for x in str(c.get("min_engine_version", "0")).split(".") if x.isdigit()]; g = c.get("geometry", {}); g = g.get("default") or next(iter(g.values()), None)
        if g not in geo or n in ("armor_stand", "agent", "npc", "tripod_camera") + APART: continue
        G = {"description": {}, "bones": [b for b in bones(g).values()]}; [b.pop("cubes", 0) for b in G["bones"] if b.get("neverRender")]
        try: k = guess(G)
        except Exception: k = None
        out.append((age, (n, G, k, "" if k else "nothing found")))
    last = {}; [last.__setitem__(q[0], q) for a, q in sorted(out, key=lambda o: o[0])]; return list(last.values())          # several ages of one mob: the newest
def sane(B, F):
    """nothing far under the ground, no foot far from its place"""
    names = [n for n in B.b if B.b[n].get("cubes")]; low = []
    for W in F[::6]: low.append(min((B.corners([n]) @ W[n][0].T + W[n][1])[:, 1].min() for n in names))
    if os.environ.get("TALK"): print("   sunk", round((B.floor - min(low)) / B.high, 2), "float", round((max(low) - B.floor) / B.high, 2), "tilt", B.tilt, "crawls", B.crawls, [(q.line, q.cut) for q in B.limbs.values()][::3])
    return B.floor - min(low) < (.4 if B.tail else .16) * B.high and max(low) - B.floor < .6 * B.high
def clips(G, k):
    """the tail goes up until it is off the ground"""
    for up in (1.0, 1.5, 2.0) if k.get("tail") and k["tail"][0].startswith("tail") else (1.0,):
        c, B = once(G, {**k, "high_tail": up})
        if c: break
    return c, B
def once(G, k):
    B = Body(G, **k); out = {}
    for n, (beats, rounds) in ROUTINE.items():
        D = Slow(DANCES[n], beats * BEAT); F = B.frames(D, 20)
        if not sane(B, F): return None, B
        out[n] = B.dance(D, 20, (1.8, .12), beats * BEAT * rounds)
    return out, B
def look(out, todo):
    """each one at three moments"""
    from PIL import Image, ImageDraw
    import mob_raster as M; M.ADDED = True; cells = []
    for n, G, k in todo:
        if n.startswith("minecraft:") and os.path.exists("/tmp/none"): continue
        try: B = Body(G, **k)
        except Exception as e: print(n, repr(e)[:80]); continue
        P = B.corners([b for b in B.b if B.b[b].get("cubes")]); T = []
        for d, t in (("default", 2.25), ("default", 3.09), ("carlton", .52), ("gangnam", 3.41)):
            B.was = {}; W = B.pose(DANCES[d], t); W = B.pose(DANCES[d], t); Q = [(p @ W[b][0].T + W[b][1], (int(60 + 40 * ((i * 7) % 5)), int(90 + 30 * ((i * 3) % 5)), int(200 - 30 * ((i * 5) % 6)), 255)) for i, b in enumerate(x for x in B.b if B.b[x].get("cubes")) for p in (B.corners([b]).reshape(-1, 8, 3))]
            F = [(np.array([c[a] for a in f]), np.array([[col]], np.uint8)) for c, col in Q for f in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))]; A = np.concatenate([f for f, _ in F]) * (-1, 1, -1) / 16; T.append((F, A))
        lo, hi = np.min([a.min(0) for _, a in T], 0), np.max([a.max(0) for _, a in T], 0); lo[1] = min(lo[1], B.floor / 16); mid = (lo + hi) / 2; r = np.abs(hi - lo)[:2].max() / 2 * 1.15; y = (.35, .15, 1)
        for F, _ in T:
            img, dep = np.full((130, 130, 3), 215.), np.full((130, 130), 1e9); f = B.floor; F = F + [(np.array([(-900, f, -900), (900, f, -900), (900, f, 900), (-900, f, 900)], float), np.array([[(150, 120, 190, 255)]], np.uint8))]; M.put(img, dep, F, np.zeros(3), 0, 1, M.camera(mid + np.array(y) / np.linalg.norm(y) * r * 4.2, mid, 28)); im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[:, ::-1]); ImageDraw.Draw(im).text((2, 1), n.split(":")[1][:20], fill="black"); cells.append(np.asarray(im))
    rows = [np.concatenate(cells[i:i + 12], 1) for i in range(0, len(cells), 12)]; rows[-1] = np.concatenate([rows[-1], np.full((130, 1560 - rows[-1].shape[1], 3), 255, np.uint8)], 1); Image.fromarray(np.concatenate(rows)).save(out)
if __name__ == "__main__":
    from multiprocessing import get_context
    todo = [("qol:" + n, G, k) for n, G, k, _ in ours() if k] + ([("minecraft:" + n, G, k) for n, G, k, _ in vanilla() if k] if sys.argv[1:2] != ["add"] else [])
    if sys.argv[1:2] == ["look"]: look(sys.argv[2], [q for q in todo if len(sys.argv) < 4 or any(a in q[0] for a in sys.argv[3:])]); sys.exit()
    add = sys.argv[1:2] == ["add"]                                                              # add NAME ...: only these, everybody else keeps his clip
    if add: todo = [q for q in todo if q[0].split(":")[1] in sys.argv[2:]]
    elif len(sys.argv) > 1:                                                                       # only try these
        for n, G, k in todo:
            if any(a in n for a in sys.argv[1:]): print(n, bool(clips(G, k)[0]))
        sys.exit()
    def one(q):
        """what a body holds by scale while it stands (lids that open, a pouch half full) is written too: a dance replaces every other clip, and at scale 1 the eye is shut and the pouch full"""
        n, G, k = q
        try:
            c, B = clips(G, k); f = n.split(":")[1]; [a["bones"].setdefault(b, {}).__setitem__("scale", v["scale"]) for a in (c or {}).values() for b, v in (k.get("pose") or {}).items() if v.get("scale", [1, 1, 1]) != [1, 1, 1]]; [a["bones"].__setitem__(b, {"scale": .001}) for a in (c or {}).values() for b in HIDDEN.get(f, ()) if n.startswith("qol:")]; return n, c, "" if c else "goes through the ground"
        except Exception as e: return n, None, repr(e)[:80]
    with get_context("fork").Pool(2) as p: done = p.map(one, todo, 1)          # fork: a Mac starts helpers afresh, they never find one() and it waits for ever
    who, seen, size = {}, {}, 0
    if add: who = json.loads("{" + open(BP + "/scripts/dance_data.js").read().split("CLIP = {")[1].split("};")[0].strip().rstrip(",") + "}")
    else: [os.remove(f) for f in glob.glob(RP + "/animations/dance_*.animation.json")]
    for n, c, why in done:
        if not c: print("no clip:", n, why); continue
        text = json.dumps(c, separators=(",", ":")); h = hashlib.md5(text.encode()).hexdigest()
        if h not in seen: seen[h] = n.split(":")[1]; t = json.dumps({"format_version": "1.8.0", "animations": {f"animation.qol_dance.{seen[h]}.{d}": a for d, a in c.items()}}, separators=(",", ":")); size += len(t); open(f"{RP}/animations/dance_{seen[h]}.animation.json", "w").write(t)
        who["qol:" + NAMED[n[4:]] if n[:4] == "qol:" and n[4:] in NAMED else n] = seen[h]
    secs = {d: round(b * BEAT * r, 2) for d, (b, r) in ROUTINE.items()}
    with open(BP + "/scripts/dance_data.js", "w") as f: f.write("// Written by tools/dance/make_dances.py. Do not edit: run it again.\n// SECONDS: how long each dance lasts; it is done twice. CLIP: which clip a mob dances with (animation.qol_dance.<clip>.<dance>)\nexport const SECONDS = " + json.dumps(secs) + ";\nexport const CLIP = {\n" + "".join(f'  "{a}": "{b}",\n' for a, b in sorted(who.items())) + "};\n")
    print(len(who), "mobs,", len(seen), "skeletons,", size // 1024, "KB")
