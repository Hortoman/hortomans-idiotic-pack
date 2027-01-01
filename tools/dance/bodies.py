"""Who can dance: for each body its geometry, its paint, its hands and its feet. A new dancer is one line here."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(HERE, "..", "..", "QoL_RP")
def box(o, s, c): return {"origin": o, "size": s, "uv": {f: {"uv": [c * 4 + 1, 1], "uv_size": [2, 2]} for f in ("north", "south", "east", "west", "up", "down")}}
def dummy():
    """the base rig: a jointed doll. Right side orange, left side blue, so that a crossed arm can be read"""
    B = [{"name": "root", "pivot": [0, 0, 0]}, {"name": "hips", "parent": "root", "pivot": [0, 15, 0], "cubes": [box([-3.4, 13.4, -2], [6.8, 3.4, 4], 0)]}, {"name": "belly", "parent": "hips", "pivot": [0, 16.5, 0], "cubes": [box([-2.7, 16, -1.6], [5.4, 3.6, 3.2], 1)]},
         {"name": "chest", "parent": "belly", "pivot": [0, 19, 0], "cubes": [box([-4, 19, -2.1], [8, 6, 4.2], 0), box([-1.2, 20.4, -2.3], [2.4, 2.4, .3], 4)]}, {"name": "neck", "parent": "chest", "pivot": [0, 25, 0], "cubes": [box([-1.1, 25, -1.1], [2.2, 1.2, 2.2], 1)]},
         {"name": "head", "parent": "neck", "pivot": [0, 26, 0], "cubes": [box([-2.6, 26, -2.7], [5.2, 5.6, 5.2], 0), box([-1.7, 28.8, -2.9], [1.1, 1.1, .3], 5), box([.6, 28.8, -2.9], [1.1, 1.1, .3], 5), box([-1.2, 27.1, -2.9], [2.4, .6, .3], 5)]}]
    for n, x, c in (("R", -1, 2), ("L", 1, 3)):
        b = lambda cx, w: cx * x - w / 2
        B += [{"name": "arm" + n, "parent": "chest", "pivot": [4.9 * x, 24, 0], "cubes": [box([b(4.9, 2), 18.6, -1], [2, 6, 2], c)]}, {"name": "fore" + n, "parent": "arm" + n, "pivot": [4.9 * x, 18.8, 0], "cubes": [box([b(4.9, 1.7), 14.4, -.85], [1.7, 4.8, 1.7], c)]},
              {"name": "hand" + n, "parent": "fore" + n, "pivot": [4.9 * x, 14.4, 0], "cubes": [box([b(4.9, 1.3), 12.2, -1.1], [1.3, 2.4, 2.2], 0)]},
              {"name": "thigh" + n, "parent": "hips", "pivot": [1.9 * x, 14.4, 0], "cubes": [box([b(1.9, 2.6), 7.8, -1.3], [2.6, 6.8, 2.6], c)]}, {"name": "shin" + n, "parent": "thigh" + n, "pivot": [1.9 * x, 8, 0], "cubes": [box([b(1.9, 2.1), 1.4, -1.05], [2.1, 6.6, 2.1], c)]},
              {"name": "foot" + n, "parent": "shin" + n, "pivot": [1.9 * x, 1.5, 0], "cubes": [box([b(1.9, 2.3), 0, -3.2], [2.3, 1.6, 4.5], 0)]}]
    return {"description": {"identifier": "geometry.dance_dummy", "texture_width": 24, "texture_height": 4}, "bones": B}
def modern(g): from_fit = __import__("fit"); return from_fit.modern(g)
def ours(name):
    """a body whose idle bones were folded (tools/light/bones.py) is read as it was before, while it is still the same body: a leg in one piece cannot be told to bend"""
    g = next(g for f in glob.glob(RP + "/models/entity/*.geo.json") for g in json.load(open(f))["minecraft:geometry"] if g["description"]["identifier"] == "geometry." + name); f = os.path.join(HERE, "whole", name + ".json")
    if not os.path.exists(f): return g
    whole = json.load(open(f)); at = {b["name"]: b["pivot"] for b in whole["bones"]}; return whole if all(at.get(b["name"]) == b["pivot"] for b in g["bones"]) else g
def still(mob, clip="idle", t=0):
    """how the mob stands in the game: the first picture of a clip of its own"""
    sys.path.insert(0, os.path.join(HERE, "..")); import mob_raster as M
    A = {}; [A.update(json.load(open(f))["animations"]) for f in glob.glob(RP + "/animations/*.json")]; c = M.client(mob); return {b: {k: M.number(ch[k], t, (1, 1, 1) if k == "scale" else (0, 0, 0)).tolist() for k in ch if not isinstance(ch[k], str)} for b, ch in A[c["animations"][clip]]["bones"].items()}
def kippah_alien():
    g = ours("qol_alien_gun"); g = json.loads(json.dumps(g)); g["bones"] = [b for b in g["bones"] if b["name"] != "tamed"]; g["description"].update(texture_width=80, texture_height=64)
    for c in ours("qol_kippa")["bones"][1]["cubes"]: c = json.loads(json.dumps(c)); c["origin"][1] -= 14.3; [u.__setitem__("uv", [u["uv"][0] + 64, u["uv"][1]]) for u in c["uv"].values()]; next(b for b in g["bones"] if b["name"] == "head")["cubes"].append(c)
    return g
def vanilla(root, file, name): return json.load(open(os.path.join(root, "models/entity", file)))[name]
CORDS = "cordA1 cordA2 cordA3 cordA4 cordB1 cordB2 cordB3 cordC1 cordC2 cordD1 cordD2 tongue1 tongue2 tongue3 tongue4 gut1 gut2 gut3".split()
MOBS = {
    "dummy": dict(hands=[["handR", "handL"]], feet=["footR", "footL"], hip="hips"),
    "jawbone": dict(hands=[["handR", "handL"]], feet=["footR", "footL"], hip="pelvis", pose=lambda: still("jawbone")),
    "zombie": dict(hands=[["rightArm", "leftArm"]], feet=["rightLeg", "leftLeg"], hip="waist"),
    "humbaba": dict(hands=[["handR", "handL"]], feet=["footR", "footL"], hip="hips", tilt=34, rise=1.14, loose=CORDS),
    "solifuge": dict(hands=[["palpBR", "palpBL"], ["tarsus0", "tarsus1"], ["tarsus2", "tarsus3"], ["tarsus4", "tarsus5"]], feet=["tarsus6", "tarsus7"], hip="ring0", tilt=78, tail=["ring0", "ring1", "ring2", "ring3", "ring4"]),
    "baryonyx": dict(hands=[["hand_right", "hand_left"]], feet=["foot_right", "foot_left"], tail=["tail1", "tail2", "tail3", "tail4", "tail5"], pose=lambda: still("look_baryonyx_concept")),
    "therizinosaurus": dict(hands=[["WR", "WL"]], feet=["PR", "PL"], crawls=False, tail=["tail0", "tail1", "tail2", "tail3", "tail4"], pose=lambda: still("look_therizinosaurus_canon")),
    "alien_kippah": dict(hands=[["armR", "armL"]], feet=["legR", "legL"]),
    "amblypygid": dict(hands=[["clawR", "clawL"], ["tarsus0", "tarsus1"], ["tarsus2", "tarsus3"]], feet=["tarsus4", "tarsus5"], hip="ring0", tilt=78, tail=["ring0", "ring1", "ring2", "ring3"])}
HIDE = {"therizinosaurus": ("nailb", "nailc", "seta_", "billb_", "billc_")}
GEO = {"solifuge": lambda: ours("qol_solifuge"), "baryonyx": lambda: ours("qol_look_baryonyx_concept"), "therizinosaurus": lambda: ours("qol_look_therizinosaurus_canon"), "alien_kippah": kippah_alien, "dummy": dummy, "humbaba": lambda: ours("qol_look_humbaba_phase1"), "amblypygid": lambda: ours("qol_amblypygid")}
PAINT = {"solifuge": "textures/entity/qol_solifuge_a.png", "baryonyx": "textures/entity/look_baryonyx_concept_a_blue.png", "therizinosaurus": "textures/entity/look_therizinosaurus_canon_a_jungle.png", "humbaba": "textures/entity/look_humbaba_phase1_a.png", "amblypygid": "textures/entity/qol_amblypygid_umber.png"}
