#!/usr/bin/env python3
"""STILLS for the museum's dioramas (T39, his design 2026-12-30): "still models in action poses", like the American Museum of Natural History.
Each mob of STILLS gets a second entity, qol:still_<mob>: same model, skin and size, no mind, no weight, cannot be hurt. Its poses are moments taken from the mob's own moves, frozen into plain numbers.
A new pose: one entry here, [(move, second, weight)] and, if needed, bones turned by hand. Then: python3 make_stills.py. Who stands where: scripts/zoo_dioramas.js. Look: python3 tools/diorama_view.py OUTDIR"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, ".."); RP = os.path.join(R, "QoL_RP"); sys.path.insert(0, os.path.join(R, "tools"))
from mob_raster import bake, client
W = lambda t, w=1: ("walk", t, w)
SAT = {k: {"position": [0, -100, 0], "scale": [0, 0, 0]} for k in ("legR", "legL")}          # a sitting bird's move sends the legs far up; here they shrink instead
STILLS = {
    "therizinosaurus": {"rear": ([("attack", .8)], {}), "threat": ([("attack", 1.15)], {}), "swipe": ([("attack", 1.5)], {}), "stand": ([W(.4, .5)], {}), "feed": ([W(1.2, .5)], {"neck0": [-14, 0, 0], "neck1": [-10, 0, 0], "head": [18, 0, 0]})},
    "baryonyx": {"grab": ([("attack", 1.5)], {}), "roar": ([("attack", .8)], {}), "step": ([W(.4)], {}), "tug": ([("attack", 1.35), W(1.0, .6)], {})},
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
    "look_humbaba_phase4": {"stand": ([("idle", 1)], {}), "sweep": ([("blade_sweep", 2)], {}), "throw": ([("chain_throw", 2.8)], {})},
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
    "devils_horse": {"rear": ([("attack", .3)], {}), "walk": ([W(.2)], {})},
}
AGES = ("young", "teen", "adult")
def dump(path, d): os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "w").write(json.dumps(d, separators=(",", ":")) + "\n")
def build(mob, poses):
    n = f"still_{mob}"; src = json.load(open(f"{H}/entities/{mob}.json")); e = src["minecraft:entity"]; c = client(mob); groups = e.get("component_groups", {}); ages = {a: groups["qol:" + a]["minecraft:scale"] for a in AGES if "minecraft:scale" in groups.get("qol:" + a, {})}
    # as many coats as the render controller knows
    rcs = {}
    for f in os.listdir(f"{RP}/render_controllers"): rcs.update(json.load(open(f"{RP}/render_controllers/{f}")).get("render_controllers", {}))
    coats = max(len(c["textures"]), 1); names = list(poses); rcn = c["render_controllers"]; rcn = [x if isinstance(x, str) else next(iter(x)) for x in rcn]
    props = {"qol:pose": {"type": "int", "range": [0, max(1, len(names) - 1)], "default": 0, "client_sync": True}, "qol:coat": {"type": "int", "range": [0, max(1, coats - 1)], "default": 0, "client_sync": True}}
    size = e["components"].get("minecraft:collision_box", {"width": 1, "height": 1}); comp = {"minecraft:type_family": {"family": ["qol_still", "inanimate"]}, "minecraft:health": {"value": 20, "max": 20}, "minecraft:collision_box": size, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:nameable": {}, "minecraft:persistent": {}, "minecraft:knockback_resistance": {"value": 1.0}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no" if src["format_version"] >= "1.26" else False}]}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True, "breathes_air": True}, "minecraft:fire_immune": {}, "minecraft:body_rotation_blocked": {}, "minecraft:conditional_bandwidth_optimization": {}}
    if e["components"].get("minecraft:scale"): comp["minecraft:scale"] = e["components"]["minecraft:scale"]
    d = {"description": {"identifier": f"qol:{n}", "is_spawnable": False, "is_summonable": True, "is_experimental": False, "properties": props}, "components": comp}
    if ages: d["component_groups"] = {f"qol:{a}": {"minecraft:scale": s} for a, s in ages.items()}; d["events"] = {f"qol:{a}": {"remove": {"component_groups": [f"qol:{b}" for b in ages if b != a]}, "add": {"component_groups": [f"qol:{a}"]}} for a in ages}
    dump(f"{H}/entities/{n}.json", {"format_version": min(src["format_version"], "1.26.0"), "minecraft:entity": d})
    # what is seen: the mob's own parts, the coat by property, one frozen pose at a time
    new = []
    for r in rcn:
        if r not in rcs: new.append(r); continue
        t = json.dumps(rcs[r], separators=(",", ":")); t = re.sub(r"(?:query|q)\.variant|(?:query|q)\.property\('qol:look_coat'\)", "query.property('qol:coat')", t); t = re.sub(r"(?:query|q)\.property\('(?!qol:coat)[^']+'\)", "0.0", t); m = f"controller.render.qol_{n}" + (f"_{len(new)}" if new else ""); new.append(m); dump(f"{RP}/render_controllers/{n}{'_' + str(len(new) - 1) if len(new) > 1 else ''}.render_controllers.json", {"format_version": "1.8.0", "render_controllers": {m: json.loads(t)}})
    an, short = {}, {}
    for k, (parts, extra) in poses.items(): full = f"animation.qol_{n}.{k}"; an[full] = {"loop": True, "animation_length": 1.0, "bones": {b: v for b, v in bake(mob, parts, extra).items() if v}}; short[k] = full
    dump(f"{RP}/animations/{n}.animation.json", {"format_version": "1.8.0", "animations": an})
    v = {"identifier": f"qol:{n}", "materials": c["materials"], "textures": c["textures"], "geometry": c["geometry"], "animations": short, "scripts": {"animate": [{k: f"query.property('qol:pose') == {i}"} for i, k in enumerate(names)]}, "render_controllers": new}
    if "scale" in c.get("scripts", {}): v["scripts"]["scale"] = c["scripts"]["scale"]
    dump(f"{RP}/entity/{n}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": v}})
    return {"poses": names, "coats": coats, "ages": list(ages), "w": size["width"], "h": size["height"]}
if __name__ == "__main__":
    out = {m: build(m, p) for m, p in STILLS.items()}
    open(f"{H}/scripts/zoo_stills.js", "w").write("// GENERATED by make_stills.py. Do not edit. What each still can do: its poses in order, how many coats, its ages, its size.\nexport const STILLS = " + json.dumps(out, indent=1) + ";\n")
    p = f"{RP}/texts/en_US.lang"; t = open(p, encoding="utf-8").read(); keep = [l for l in t.split("\n") if not l.startswith("entity.qol:still_")]; name = {m: next((l.split("=", 1)[1] for l in keep if l.startswith(f"entity.qol:{m}.name=")), m) for m in STILLS}
    while keep and not keep[-1].strip(): keep.pop()
    open(p, "w", encoding="utf-8").write("\n".join(keep + [f"entity.qol:still_{m}.name={v.strip()}, still" for m, v in name.items()]) + "\n"); print(len(out), "stills,", sum(len(v["poses"]) for v in out.values()), "poses")
