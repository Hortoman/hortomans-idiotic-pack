"""Puts the new looks of the two kings, the seven megafauna and the small ones in the zoo, to be seen in the game: each shape becomes an animal of its own, in its own glass box, with its spawn egg.
They only stand, stroll and show their moves. Nobody is hurt and today's animals are not touched. Hand on it: next move. Crouch and hand on it: next coat (and, where claws, tails or bills change hands, another set of each by chance).
    python3 tools/looks_to_zoo.py                    all of them, but for the ones in ASIDE
    python3 tools/looks_to_zoo.py therizinosaurus    one animal; or a shape: therizinosaurus_canon
    python3 tools/looks_to_zoo.py baryonyx_river     those in ASIDE only come back when named: baryonyx_river, therizinosaurus_female
    python3 tools/looks_to_zoo.py --out              takes every one of them out again (or only the animals named)
The others stay as they are. For the megafauna and the small ones run QoL_BP/make_spawns.py afterwards: it gives them back their place in the wild. For the two kings run tools/light/tidy.py with their names: it closes and thins the moves this writes.
Read from the folder of a shape, when they are there (tools/megafauna/join.py writes them): a clip `calm`, eyes open and at rest, which runs beside every other; <name>.<form>.geo.json, more bodies for the same pictures, reached after the last coat;
<name>.controller.json, a finished controller: then its states m1, m2... say the moves, and its clips keep their own loop and pace.
Runs make_zoo.py at the end, and trim_sheets.py if this Python has pillow (else it says how to run it). The rest of a release is in .synaptic/knowledge/building/release-steps.md."""
import importlib.util, json, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; BP, RP = ROOT / "QoL_BP", ROOT / "QoL_RP"; LANG = RP / "texts" / "en_US.lang"; MARK = "look_"
sys.path.insert(0, str(BP)); from solid import skin
# voice: what its clips call by a short name, sounds qol.<animal>.<name>. chase: it defends itself (QoL_BP/scripts/claws.js), and this is its pace when angry; hill: the same uphill; run: blocks of ground for one turn of the clip `run`, which then goes by the ground covered and by its own clock on the spot. box: the one proposed for each new body; step: blocks of ground for one turn of the walk; any_coat: born with any of its coats, not always the first; young: size of the young against the adult
KINGS = {
    "therizinosaurus": dict(scale=.45, box=(2.34, 4.32), step=1.629, speed=.12, young=.5, egg=("#3b3c3f", "#c4642c"), names=dict(canon="Canon", condor="Condor", cassowary="Cassowary", crane="Crane", female="Female", young="Young"),
        # canon carries three sets of claws, two tails (hanging, straight) and three bills (pincers, hook, blunt) in its model, one of each shown at a time: a set is a list of beginnings of bone names, the first one is what is born by default.
        # coat_slots: it once had three coats; the property keeps its size, so that an animal saved with the third one loads and wears a coat that exists. Female and young are still those of the first round
        own=dict(canon=dict(scale=.41, box=(2.13, 4.3), step=1.82, speed=.166, health=90, chase=.38, hill=.18, run=4.36, coat_slots=3, any_coat=True, voice=("calm", "warn", "snub", "soft"), sets=dict(claw=("naila", "nailb", "nailc"), tail=(("setb_", "cu", "cv", "ce"), "seta_"), bill=("billa_", "billb_", "billc_"))), cassowary=dict(box=(2.16, 4.23)), female=dict(home="therizinosaurus/archive/first-round/models", box=(2.6, 4.4)), young=dict(home="therizinosaurus/archive/first-round/models", box=(2.6, 4.4)))),
    # fossil_mix stands at life size, one metre one block; concept and the Therizinosaurus a tenth under it, so that they fit the screen: scale, box and step go together. `at` is their own folder. The rest are the looks made before them
    "baryonyx": dict(box=(1.6, 2.6), step=3.25, speed=.16, young=.34, egg=("#506446", "#c85a28"),
        own=dict(concept=dict(at="baryonyx/polished/models", any_coat=True, scale=.9, box=(1.62, 3.24), step=5.184, speed=.14, egg=("#28363f", "#b4a990")), fossil_mix=dict(at="baryonyx/fossil/models/mix", scale=1, box=(1.6, 2.7), step=2.47, speed=.14, egg=("#4a3a28", "#b8502c"))),
        names=dict(concept="Concept", fossil_mix="Fossil", river="River", mud="Mud", heron="Heron", young_river="Young river", young_mud="Young mud", young_heron="Young heron")),
}
# the megafauna keep their files together; only the grown one, in the form the owner chose
KINGS |= {a: dict(home=f"megafauna/models/{a}", box=box, step=step, speed=speed, egg=egg, names=dict(adult="")) for a, box, step, speed, egg in (
    ("diprotodon", (1.3, 1.8), 1.9, .11, ("#a9713f", "#e2c79a")), ("megatherium", (1.8, 2.5), 2.1, .12, ("#b08a58", "#5b4028")), ("thylacoleo", (.8, 1.2), .9, .1, ("#c08a4a", "#3a2a20")),
    ("whollydooleya", (.6, .9), 1.1, .14, ("#7a3020", "#1d1716")), ("palorchestes", (1.2, 1.5), 1.1, .08, ("#5a3d2b", "#c48a5a")), ("pangolin", (.9, 1.1), 1., .08, ("#b8782e", "#5e3c1c")), ("echidna", (.9, .9), .5, .07, ("#2e2622", "#e0c070")))}
KINGS["echidna"]["young"] = .5
# the small ones. own: what one shape has different from the rest; the queen never leaves her place
KINGS |= {
    "beetle": dict(home="small/models/beetle", family=("arthropod",), title="Dung beetle", box=(.8, .6), step=.385, speed=.07, egg=("#1e2c26", "#74947c"), names=dict(adult="", ball="With ball"), own=dict(ball=dict(box=(1., .9), step=2.59, speed=.06))),
    "rhino": dict(home="small/models/rhino", family=("arthropod",), title="Rhinoceros beetle", box=(.9, .7), step=.436, speed=.06, egg=("#622614", "#bc6e4a"), names=dict(male="Male", female="Female", grub="Grub"), own=dict(grub=dict(box=(.7, .3), step=.25, speed=.03))),
    "termite": dict(home="small/models/termite", family=("arthropod",), box=(.5, .3), step=.252, speed=.06, egg=("#e6d4b0", "#9a6428"), names=dict(worker="Worker", glue="Glue soldier", jaws="Jaw soldier", king="King", queen="Queen"), own=dict(queen=dict(box=(1., .6), speed=0.))),
}
# a new drawing beside today's animal, which stays; tools/light/solifuge_look.py writes its folder
KINGS["solifuge"] = dict(home="light/models/zoo", family=("arthropod",), title="Solifuge", box=(1.6, 1.5), step=2.05, speed=.2, any_coat=True, egg=("#8a6e47", "#7c2d0e"), names=dict(redrawn="Redrawn"))
# the boss of Babel, only to be looked at: he hurts nobody here. Written by tools/humbaba/living/game.py. step: blocks one round of his walk covers. erased: its coats s1 to s8 are the stages of being erased
KINGS["humbaba"] = dict(home="humbaba/living/models/museum", title="Humbaba", box=(1.8, 5.8), step=19.1, speed=.16, egg=("#cbbf8c", "#7a1512"), names=dict(phase0="Hung skeleton", phase1="Starved", phase2="Flayed", phase3="Held by the shadow", phase4="Whole", dying="Dying", erased="Erased"),
    own=dict(phase0=dict(speed=0., step=1), phase3=dict(speed=0., step=1), phase4=dict(step=9.), dying=dict(speed=0., step=1), erased=dict(speed=0., step=1)))
# replaced or waiting for a new drawing: an animal or a shape
ASIDE = {"baryonyx_river", "baryonyx_mud", "baryonyx_heron", "baryonyx_young_river", "baryonyx_young_mud", "baryonyx_young_heron", "therizinosaurus_female", "therizinosaurus_young"}
TEXTS = {"action.interact.qol_look_move": "Next move", "action.interact.qol_look_coat": "Next coat"}
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def save(p, d): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8")
def clear(names):
    """takes out the files and the names of these animals; `therizinosaurus` or `baryonyx_river`"""
    n = 0; mine = lambda t: any(t == f"{MARK}{a}" or t.startswith((f"{MARK}{a}_", f"{MARK}{a}.")) for a in names)
    for d in (BP / "entities", RP / "entity", RP / "models/entity", RP / "animations", RP / "animation_controllers", RP / "render_controllers", RP / "textures/entity"):
        for p in d.glob(f"{MARK}*"):
            if mine(p.name): p.unlink(); n += 1
    keep = [l for l in LANG.read_text(encoding="utf-8").splitlines() if not (f"qol:{MARK}" in l and mine(l.split("qol:", 1)[1].split("=")[0])) and "qol_look_" not in l]; LANG.write_text("\n".join(keep) + "\n", encoding="utf-8"); return n
def guard(pace, uphill, roam, still):
    """One that defends itself. claws.js says when and lands the blow, so nothing here hurts anybody. Each group ends by its own clock: a server that stopped half way leaves no animal frozen, nor one that hunts."""
    ends = lambda s: {"minecraft:timer": {"looping": False, "time": s, "time_down_event": {"event": "qol:calm", "target": "self"}}}
    hold, chase, player, flat, hill = "qol:hold", "qol:chase", "qol:chase_player", "qol:flat", "qol:hill"; swap = lambda add: {"remove": {"component_groups": [g for g in (roam, still, hold, chase, player, flat, hill) if g not in add]}, "add": {"component_groups": add}}; change = lambda a, b: {"remove": {"component_groups": [a]}, "add": {"component_groups": [b]}}   # the pace stands in a group of its own: a group taken away takes its parts along
    return {hold: {"minecraft:movement": {"value": 0.0}, **ends(12)}, flat: {"minecraft:movement": {"value": pace}}, hill: {"minecraft:movement": {"value": uphill}}, chase: {"minecraft:attack": {"damage": 0}, "minecraft:follow_range": {"value": 32, "max": 32}, "minecraft:behavior.melee_box_attack": {"priority": 3, "speed_multiplier": 1.0, "track_target": True, "cooldown_time": 60}, **ends(30)},
            player: {"minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": False, "within_radius": 28, "reselect_targets": True, "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 28}]}}}, \
           {"qol:hold": swap([hold]), "qol:chase": swap([chase, flat]), "qol:chase_player": swap([chase, player, flat]), "qol:uphill": change(flat, hill), "qol:level": change(hill, flat), "qol:calm": {**swap([roam]), "set_property": {"qol:look_move": 0}}}
def body(id_, k, young, moves, coats, forms):
    sets = k.get("sets", {}); luck = lambda e: {"sequence": [e, *({"randomize": [{"weight": 1, "set_property": {f"qol:look_{s}": i}} for i in range(len(v))]} for s, v in sets.items())]} if sets else e; slots = max(len(coats), k.get("coat_slots", 0)); w, h = k["box"]; still, roam = "qol:still", "qol:roam"; me = lambda op, v: {"test": "int_property", "subject": "self", "domain": "qol:look_move", "operator": op, "value": v}
    tap = lambda crouch, event, text: {"on_interact": {"filters": {"all_of": [{"test": "is_family", "subject": "other", "value": "player"}, {"test": "is_sneaking", "subject": "other", "value": crouch}]}, "event": event, "target": "self"}, "interact_text": text, "swing": True, "cooldown": .5}
    # one step for each number: the last one goes back to 0. From the top down, so that no step feeds the next one
    count = lambda prop, n: [{"filters": {"test": "int_property", "subject": "self", "domain": prop, "operator": "==", "value": i}, "set_property": {prop: (i + 1) % n}} for i in range(n)]
    # after the last coat comes the first one of the next form. A young form is written as big as the grown one, so that it can wear its clips, and made small here
    small = [bool(f) and f.startswith("young") for f in forms]; look = count("qol:look_coat", len(coats)) + [{"filters": {"test": "int_property", "subject": "self", "domain": "qol:look_coat", "operator": "==", "value": i}, "set_property": {"qol:look_coat": (i + 1) % len(coats)}} for i in range(len(coats), slots)]   # a coat that is gone is drawn as i % coats
    if len(forms) > 1: at = lambda p, v: {"test": "int_property", "subject": "self", "domain": p, "operator": "==", "value": v}; look = look[:-1] + [{"filters": {"all_of": [at("qol:look_coat", len(coats) - 1), at("qol:look_form", i)]}, "set_property": {"qol:look_coat": 0, "qol:look_form": (j := (i + 1) % len(forms))}, **({"remove": {"component_groups": ["qol:look_grown" if small[j] else "qol:look_small"]}, "add": {"component_groups": ["qol:look_small" if small[j] else "qol:look_grown"]}} if small[i] != small[j] else {})} for i in range(len(forms))]
    sizes = {"qol:look_small": {"minecraft:scale": {"value": k["young"]}}, "qol:look_grown": {"minecraft:scale": {"value": 1.0}}} if any(small) else {}
    birth = [{"add": {"component_groups": [roam]}}] + [{"randomize": [{"weight": 1, "set_property": {"qol:look_coat": i}} for i in range(len(coats))]}] * bool(k.get("any_coat")) + luck({"sequence": []})["sequence"][1:]
    wild = (BP / f"spawn_rules/{id_[4:]}.json").exists()   # it has a place in the wild (QoL_BP/make_spawns.py): it may leave when nobody is near
    parts = {"minecraft:type_family": {"family": ["qol_look", *k.get("family", ())]}, "minecraft:health": {"value": k.get("health", 40), "max": k.get("health", 40)}, "minecraft:collision_box": {"width": w, "height": h}, "minecraft:physics": {}, "minecraft:nameable": {}, **({} if wild else {"minecraft:persistent": {}}), "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True},
             "minecraft:knockback_resistance": {"value": 1.0}, "minecraft:movement.basic": {}, "minecraft:jump.static": {}, "minecraft:navigation.walk": {"can_path_over_water": True, "avoid_damage_blocks": True}, "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": .5625},
             "minecraft:loot": {"table": "loot_tables/entities/empty.json"}, "minecraft:behavior.float": {"priority": 0}, "minecraft:conditional_bandwidth_optimization": {}, "minecraft:interact": {"interactions": [tap(True, "qol:look_coat", "action.interact.qol_look_coat")] * (len(coats) * len(forms) > 1) + [tap(False, "qol:look_move", "action.interact.qol_look_move")]}}
    if wild: parts["minecraft:despawn"] = {"despawn_from_distance": {}}
    if young: parts["minecraft:scale"] = {"value": k["young"]}
    groups, acts = guard(k["chase"], k["hill"], roam, still) if "chase" in k else ({}, {})
    if groups: parts["minecraft:behavior.hurt_by_target"] = {"priority": 1}
    return {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": id_, "is_spawnable": True, "is_summonable": True, "is_experimental": False, "properties": {"qol:look_move": {"type": "int", "range": [0, max(1, len(moves))], "default": 0, "client_sync": True}, "qol:look_coat": {"type": "int", "range": [0, max(1, slots - 1)], "default": 0, "client_sync": True}, **{f"qol:look_{s}": {"type": "int", "range": [0, len(v) - 1], "default": 0, "client_sync": True} for s, v in sets.items()}, **({"qol:look_form": {"type": "int", "range": [0, len(forms) - 1], "default": 0, "client_sync": True}} if len(forms) > 1 else {})}},
        "components": parts, "component_groups": {roam: {"minecraft:movement": {"value": k["speed"]}, "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": .8, "interval": 60}}, still: {"minecraft:movement": {"value": 0.0}}, **sizes, **groups},
        "events": {"minecraft:entity_spawned": {"sequence": birth} if len(birth) > 1 else birth[0], "qol:look_coat": luck({"first_valid": look}), "qol:look_move": {"first_valid": [{**s, **({"remove": {"component_groups": [roam]}, "add": {"component_groups": [still]}} if i < len(moves) else {"remove": {"component_groups": [still]}, "add": {"component_groups": [roam]}})} for i, s in enumerate(count("qol:look_move", len(moves) + 1))]}, **acts}}}
def screen(id_, n, k, young, src, moves, coats, geo, anims, bones, forms, ctl):
    going = "query.modified_move_speed > 0.02"; wet = "query.is_in_water"; rest = {"calm": ("idle", f"!({going})"), "walk": ("walk", going)}
    if "swim" in anims: rest = {"swim": ("swim", wet), "calm": ("idle", f"!({going}) && !{wet}"), "walk": ("walk", f"{going} && !{wet}")}
    when = {s: f"query.property('qol:look_move') == 0 && {q}" for s, (_, q) in rest.items()} | {f"m{i}": f"query.property('qol:look_move') == {i}" for i in range(1, len(moves) + 1)}; plays = {s: a for s, (a, _) in rest.items()} | {f"m{i + 1}": a for i, a in enumerate(moves)}
    save(RP / f"animation_controllers/{MARK}{n}.animation_controllers.json", ctl or {"format_version": "1.10.0", "animation_controllers": {f"controller.animation.qol_look_{n}": {"initial_state": "calm", "states": {s: {"animations": [a], "transitions": [{o: q} for o, q in when.items() if o != s], "blend_transition": .3} for s, a in plays.items()}}}})
    save(RP / f"render_controllers/{MARK}{n}.render_controllers.json", {"format_version": "1.8.0", "render_controllers": {f"controller.render.qol_look_{n}": {"arrays": {"textures": {"Array.coats": [f"Texture.{c}" for c in coats]}, **({"geometries": {"Array.forms": [f"Geometry.{f or 'default'}" for f in forms]}} if len(forms) > 1 else {})}, "geometry": "Array.forms[query.property('qol:look_form')]" if len(forms) > 1 else "Geometry.default", "materials": [{"*": "Material.default"}], "textures": [f"Array.coats[math.mod(query.property('qol:look_coat'), {len(coats)})]" if k.get("coat_slots", 0) > len(coats) else "Array.coats[query.property('qol:look_coat')]"], **({"part_visibility": [{"*": True}] + [{b: f"query.property('qol:look_{s}') == {i}"} for s, v in k["sets"].items() for i, c in enumerate(v) for b in bones if b.startswith(c)]} if "sets" in k else {})}}})
    for c in coats: shutil.copyfile(src / f"qol_{n}_{c}.png", RP / f"textures/entity/{MARK}{n}_{c}.png")
    pace = "".join(f" / (query.property('qol:look_form') == {i} ? {k['young']} : 1.0)" for i, f in enumerate(forms) if f.startswith("young"))   # short legs, more steps
    old = load(src / f"{n}.entity.json")["minecraft:client_entity"]["description"]
    return {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": id_, "materials": {"default": skin(MARK + n)}, "textures": {c: f"textures/entity/{MARK}{n}_{c}" for c in coats}, "geometry": {f or "default": geo + (f and f"_{f}") for f in forms}, "animations": {**{a: v for a, v in anims.items()}, "look": f"controller.animation.qol_look_{n}"}, **({"sound_effects": {v: f"qol.{n.split('_')[0]}.{v}" for v in k["voice"]}} if "voice" in k else {}),
        "scripts": {"scale": str(k.get("scale", old["scripts"]["scale"])), "initialize": ["variable.step = 0.0;"], "pre_animation": [f"variable.step = variable.step + query.delta_time * query.ground_speed{pace};"], "animate": ["calm"] * ("calm" in anims and not ctl) + ["look"]}, "render_controllers": [f"controller.render.qol_look_{n}"], "spawn_egg": {"base_color": k["egg"][0], "overlay_color": k["egg"][1]}}}}
def by_ground(length, blocks): return f"query.anim_time + query.delta_time * (query.ground_speed > 0.5 ? query.ground_speed * {length / blocks:.4f} : 1.0)"   # the feet hold at any speed; on the spot, shown by hand, it runs by the clock
def put(animal, shape):
    k = KINGS[animal]; k = {**k, **k.get("own", {}).get(shape, {})}; n = f"{animal}_{shape}"; id_ = f"qol:{MARK}{n}"; src = ROOT / "tools" / k.get("at", f"{k.get('home', f'{animal}/models')}/{shape}"); young = shape.startswith("young"); geo = load(src / f"{n}.geo.json"); an = load(src / f"{n}.animation.json"); g = geo["minecraft:geometry"][0]["description"]; g["identifier"] = f"geometry.qol_{MARK}{n}"
    coats = sorted(p.stem[len(f"qol_{n}_"):] for p in src.glob("*.png")); coats.sort(key=lambda c: ((s := c.rstrip("0123456789")), int(c[len(s):] or 0))); coats.sort(key=lambda c: not shape.endswith(c)); short = {a: a.rsplit(".", 1)[1] for a in an["animations"]}; moves = [a for a in short.values() if a not in ("idle", "walk", "calm")]
    forms = ["", *sorted(p.name[len(n) + 1:-9] for p in src.glob(f"{n}.*.geo.json"))]; ctl = src / f"{n}.controller.json"; ctl = load(ctl) if ctl.exists() else None
    if ctl: (c, q), = ctl["animation_controllers"].items(); ctl["animation_controllers"] = {f"controller.animation.qol_look_{n}": q}; q = q["states"]; moves = [q[f"m{i}"]["animations"][0] for i in range(1, len(q)) if f"m{i}" in q]
    else:
        for a in short: an["animations"][a]["loop"] = True
    w = an["animations"][next(a for a, s in short.items() if s == "walk")]; w["anim_time_update"] = ctl and w.get("anim_time_update") or f"variable.step * {w['animation_length'] / k['step'] / (k['young'] if young else 1):.4f}"
    if "run" in k: r = an["animations"][next(a for a, s in short.items() if s == "run")]; r["anim_time_update"] = by_ground(r["animation_length"], k["run"])
    an["animations"] = {f"animation.qol_{MARK}{n}.{s}": an["animations"][a] for a, s in short.items()}; save(RP / f"models/entity/{MARK}{n}.geo.json", geo)
    for f in forms[1:]: x = load(src / f"{n}.{f}.geo.json"); x["minecraft:geometry"][0]["description"]["identifier"] = f"{g['identifier']}_{f}"; save(RP / f"models/entity/{MARK}{n}_{f}.geo.json", x)
    save(RP / f"animations/{MARK}{n}.animation.json", an)
    save(BP / f"entities/{MARK}{n}.json", body(id_, k, young, moves, coats, forms)); save(RP / f"entity/{MARK}{n}.entity.json", screen(id_, n, k, young, src, moves, coats, g["identifier"], {s: f"animation.qol_{MARK}{n}.{s}" for s in short.values()}, [b["name"] for b in geo["minecraft:geometry"][0]["bones"]], forms, ctl))
    name = f"New {k.get('title', animal.title())}: {k['names'][shape]}".rstrip(": "); print(f"{name}: moves {', '.join(moves)}; coats {', '.join(coats)}" + f"; forms {', '.join(f or 'usual' for f in forms)}" * (len(forms) > 1)); return [f"entity.{id_}.name={name}", f"item.spawn_egg.entity.{id_}.name={name} Spawn Egg"]
if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a[0] != "-"]; all_ = [(a, s) for a in KINGS for s in KINGS[a]["names"]]; pick = [(a, s) for a, s in all_ if f"{a}_{s}" in want or (a in want and f"{a}_{s}" not in ASIDE) or not (want or {a, f"{a}_{s}"} & ASIDE)]
    if not pick: sys.exit("no such look; there are: " + ", ".join(f"{a}_{s}" for a, s in all_))
    gone = clear(want or list(KINGS)); lines = []
    if "--out" in sys.argv: print(gone, "files taken out")
    else: lines = [l for a, s in pick for l in put(a, s)]
    if any((BP / "entities").glob(f"{MARK}*")): lines += [f"{k}={v}" for k, v in TEXTS.items()]
    with open(LANG, "a", encoding="utf-8") as f: f.writelines(l + "\n" for l in lines)
    subprocess.run([sys.executable, str(BP / "make_zoo.py")], check=True)
    if importlib.util.find_spec("PIL"): subprocess.run([sys.executable, str(ROOT / "tools" / "trim_sheets.py")], check=True)
    else: print("The new sheets keep their empty rows: this Python has no pillow. Run: uv run --with pillow python tools/trim_sheets.py")
