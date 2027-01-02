"""From drawing to game, for any boss: bodies, moves, coats, entities, words, and scripts/<boss>_data.js (what the fight must know of every move, tick by tick).
Used by a small file of the boss's own (tools/humbaba/living/install.py), which calls pack_boss(BOSS). Never edit by hand what it writes. The whole way: .synaptic/knowledge/building/boss-pipeline.md
BOSS: name, src (folder), folder(body) -> name of its folder and files, bodies {id: folder}, names {id: shown name}, health {id: n} (only the bodies that fight), box {id: (width, height)}, dark (ids that darken the sky), like {id: id} (a body that wears the model and the coats of another; `wears` names a folder with only a model), scale, after(out) (last additions to the data), dress {id: folder} another look for the same bones (qol:dress), dressed {id: bones}
In each folder: <boss>_<x>.geo.json, .animation.json, .moves.json, .joints.json and one <picture>_<coat>.png per coat, "a" first.
moves.json, per move: seconds, loop, blocks_a_second, strikes [{a, b, limb, power}], road, held, events [{frame, what, power}], open, links, tells, behind, coats [{frame, coat}], frm and to (the stance a cut begins and ends in; H, or nothing, is standing)
joints.json, per move: for every tick the joints in blocks, x to one side, y up, front -z, in the order the boss's script names them"""
import json, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; BP, RP = ROOT / "QoL_BP", ROOT / "QoL_RP"
GAIT = ("walk", "back", "trot", "run", "turn_r", "turn_l"); MELT = {"trot": .3, "turn_r": .2, "turn_l": .2, "walk": .3, "back": .3, "run": .3, "idle": .2, "grab_now": .3}          # seconds in which one move becomes the next: longest out of the walk, whose hands may be anywhere
def load(p): return json.loads(p.read_text())
def save(p, d): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d, separators=(",", ":")) + "\n")
def pack(J):
    """joints of every second tick as text: one letter a number, 1/25 block fine, from -20 to 20 blocks"""
    f = lambda v: chr(0x100 + max(0, min(1000, round((v + 20) * 25)))); s = J[::2] + ([J[-1]] if len(J) % 2 == 0 else []); return "".join(f(v) for j in s for p in j for v in p)
def backwards(clip):
    """the same clip from its end to its beginning: going back is walking, seen the other way round"""
    L = clip["animation_length"]; turn = lambda c: {f"{max(0, L - float(t)):.2f}": v for t, v in reversed(list(c.items()))} if isinstance(c, dict) else c; return {**clip, "bones": {b: {k: turn(c) for k, c in q.items()} for b, q in clip["bones"].items()}}
def acts_of(b, moves): a = [k for k, v in moves.items() if not isinstance(v, dict) or not v.get("same") and not v.get("hidden")]; return [*[n for n in ("idle", "walk") if n in a], *[n for n in a if n not in ("idle", "walk")]]
def entity(B, b, id_, acts, coats):
    HEALTH, NAME = B["health"], B["names"]; w, h = B["box"].get(b, (.4, .4)); fight = b in HEALTH; prop = {"qol:act": {"type": "int", "range": [0, max(1, len(acts) - 1)], "default": 0, "client_sync": True}, "qol:coat": {"type": "int", "range": [0, max(1, len(coats) - 1)], "default": 0, "client_sync": True}, "qol:beaten": {"type": "bool", "default": False}}
    if fight: prop["qol:pace"] = {"type": "int", "range": [0, 20], "default": 10, "client_sync": True}; prop["qol:lean"] = {"type": "int", "range": [-13, 13], "default": 0, "client_sync": True}; B.get("gaze") and prop.__setitem__("qol:gaze", {"type": "int", "range": [-20, 20], "default": 0, "client_sync": True}); B.get("surge") and prop.__setitem__("qol:surge", {"type": "int", "range": [-10, 10], "default": 0, "client_sync": True})          # surge: his own weight, thrown on when he starts and when he stops. pace: tenths of the drawn speed, the legs go as fast as he does. lean: tenths of the drawn bend
    c = {"minecraft:type_family": {"family": [f"qol_{B['name']}", *(["monster"] if fight else ["inanimate"])]}, "minecraft:collision_box": {"width": w, "height": h}, "minecraft:physics": {} if fight else {"has_gravity": False, "has_collision": False}, "minecraft:persistent": {}, "minecraft:movement": {"value": 0.0}, "minecraft:knockback_resistance": {"value": 1.0}, "minecraft:fire_immune": {}, "minecraft:nameable": {"allow_name_tag_renaming": False, "always_show": False},
         "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True}, "minecraft:loot": {"table": "loot_tables/entities/empty.json"}, "minecraft:conditional_bandwidth_optimization": {"default_values": {"max_optimized_distance": 80.0, "max_dropped_ticks": 0, "use_motion_prediction_hints": True}}, "minecraft:health": {"value": HEALTH.get(b, 20), "max": HEALTH.get(b, 20)}}
    if fight:       # the killing blow is stopped and a flag goes up: humbaba.js plays the change. Lightning, falls and walls never hurt him
        c["minecraft:damage_sensor"] = {"triggers": [{"cause": q, "deals_damage": "no"} for q in ("lightning", "fall", "suffocation", "fire", "fire_tick", "lava", "contact", "falling_block", "block_explosion")] + [{"on_damage": {"filters": {"test": "has_damage", "subject": "self", "value": "fatal"}, "event": "qol:beaten", "target": "self"}, "deals_damage": "no"}]}
        c["minecraft:boss"] = {"should_darken_sky": b in B.get("dark", ()), "hud_range": 55, "name": NAME[b]}; c["minecraft:variable_max_auto_step"] = {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 0.5625}
    else: c["minecraft:damage_sensor"] = {"triggers": [{"cause": "all", "deals_damage": "no"}]}
    return {"format_version": "1.26.0", "minecraft:entity": {"description": {"identifier": id_, "is_spawnable": False, "is_summonable": True, "properties": prop}, "components": c, "events": {"qol:beaten": {"set_property": {"qol:beaten": True}}}}}
def client(B, id_, n, acts, coats, anims, lean=None, nl=None, layers=()):
    nl = nl or n
    return {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": id_, "materials": {"default": "entity_alphatest"}, "textures": {c: f"textures/entity/{B['name']}/{nl}_{c}" for c in coats}, "geometry": {"default": f"geometry.qol_{nl}"}, "animations": {**{f"a{i}": anims[a] for i, a in enumerate(acts)}, "acts": f"controller.animation.qol_{n}", **{f"lean_{a}": f"animation.qol_{n}.lean_{a}" for a in lean or ()}, **{f"layer_{l}": f"animation.qol_{n}.{l}" for l in layers}},
        "scripts": {"scale": str(B["scale"]), "animate": ["acts"], "should_update_bones_and_effects_offscreen": "1.0"}, "render_controllers": [f"controller.render.qol_{n}"]}}}
def dress(B, b, n, geo):
    """the same body, bones and moves with another look: property qol:dress 0 or 1, which the script sets. dressed[b]: turns that lie over every move while it wears it"""
    w = B["dress"][b]; N = B["name"]; m = f"{N}_{w}"; other = load(Path(B["src"]) / w / f"{m}.geo.json"); g = other["minecraft:geometry"][0]; g["description"]["identifier"] = f"geometry.qol_{m}"; file_ = RP / f"models/entity/{m}.geo.json"
    if w not in B["bodies"].values(): save(file_, other); shutil.copyfile(Path(B["src"]) / w / f"qol_{m}_a.png", RP / f"textures/entity/{N}/{m}_a.png")
    miss = {q["name"] for q in g["bones"]} ^ {q["name"] for q in geo["minecraft:geometry"][0]["bones"]}; assert miss <= {"skull", "jaw"}, (n, m, miss)
    q = RP / f"entity/{n}.entity.json"; d = load(q); c = d["minecraft:client_entity"]["description"]; c["textures"]["dress"] = f"textures/entity/{N}/{m}_a"; c["geometry"]["dress"] = f"geometry.qol_{m}"
    if b in B.get("dressed", {}): c["animations"]["dress"] = f"animation.qol_{n}.dress"; c["scripts"]["animate"].append({"dress": "query.property('qol:dress')"}); r = RP / f"animations/{n}.animation.json"; a = load(r); a["animations"][f"animation.qol_{n}.dress"] = {"loop": True, "animation_length": 1.0, "bones": B["dressed"][b]}; save(r, a)
    save(q, d); q = RP / f"render_controllers/{n}.render_controllers.json"; d = load(q); r = d["render_controllers"][f"controller.render.qol_{n}"]; r["arrays"] = {"geometries": {"Array.looks": ["Geometry.default", "Geometry.dress"]}, "textures": {"Array.coats": ["Texture.a", "Texture.dress"]}}; r["geometry"] = "Array.looks[query.property('qol:dress')]"; r["textures"] = ["Array.coats[query.property('qol:dress')]"]; save(q, d)
    q = BP / f"entities/{n}.json"; d = load(q); d["minecraft:entity"]["description"]["properties"]["qol:dress"] = {"type": "int", "range": [0, 1], "default": 0, "client_sync": True}; save(q, d)
def pack_boss(B):
    N = B["name"]; SRC = Path(B["src"]); HEALTH, NAME = B["health"], B["names"]; out = {}; lang = []; T = RP / f"textures/entity/{N}"; T.mkdir(parents=True, exist_ok=True); [p.unlink() for p in T.glob("*.png")]
    for b, src in B["bodies"].items():
        d = SRC / src; f = d / f"{N}_{src}"; n = f"{N}_{src}"; id_ = f"qol:{N}_{b}"; look = B.get("wears", {}).get(b); geo = load(SRC / look / f"{N}_{look}.geo.json") if look else load(Path(f"{f}.geo.json")); dl, nl = (SRC / look, f"{N}_{look}") if look else (d, n); an = load(Path(f"{f}.animation.json")); mv = load(Path(f"{f}.moves.json")); fight = b in HEALTH and "walk" in mv
        if fight: mv["back"] = {k: v for k, v in mv["walk"].items() if k in ("seconds", "loop", "blocks_a_second")}; an["animations"][f"animation.{n}.back"] = backwards(an["animations"][f"animation.{n}.walk"])
        acts = acts_of(b, mv); g = geo["minecraft:geometry"][0]["description"]; g["identifier"] = f"geometry.qol_{nl}"
        coats = sorted((p.stem.rsplit("_", 1)[1] for p in dl.glob("*.png")), key=lambda c: (c != "a", len(c), c)); [shutil.copyfile(dl / f"qol_{nl}_{c}.png", T / f"{nl}_{c}.png") for c in coats]
        lean = [a for a in ("walk", "trot", "run") if fight and mv.get(a, {}).get("lean")]; anims = {a: f"animation.qol_{n}.{a}" for a in acts}; clips = {anims[a]: an["animations"][f"animation.{n}.{a}"] for a in acts}
        for a in acts: clips[anims[a]]["loop"] = True if mv[a].get("loop") else "hold_on_last_frame"
        layers = {m["layer"] for m in mv.values() if m.get("layer")}          # a clip that lies over several moves
        for l in layers: clips[f"animation.qol_{n}.{l}"] = {**an["animations"][f"animation.{n}.{l}"], "loop": "hold_on_last_frame"}
        for a in GAIT:
            if fight and a in acts: clips[anims[a]]["anim_time_update"] = "query.anim_time + query.delta_time * query.property('qol:pace') / 10"
        quick = {a for a in acts if fight and B.get("dial", True) and a not in GAIT and mv[a].get("strikes") and not a.startswith(("chain", "whirl")) and not mv[a].get("loop")}          # blows on the same dial: script and picture can go faster together (x.q)
        for a in quick: clips[anims[a]]["anim_time_update"] = "query.anim_time + query.delta_time * query.property('qol:pace') / 10"
        for a in lean: clips[f"animation.qol_{n}.lean_{a}"] = {**an["animations"][f"animation.{n}.lean_{a}"], "anim_time_update": clips[anims[a]]["anim_time_update"]}
        for l in [q for q in ("surge", "gaze") if B.get(q) and fight]: layers.add(l); clips[f"animation.qol_{n}.{l}"] = {**an["animations"][f"animation.{n}.{l}"], "loop": True}          # layers the script turns up and down
        save(RP / f"models/entity/{nl}.geo.json", geo); save(RP / f"animations/{n}.animation.json", {"format_version": "1.8.0", "animations": clips})
        go = lambda i: [{f"s{j}": f"query.property('qol:act') == {j}"} for j in range(len(acts)) if j != i]
        # a blow that has begun must be there at once; only the way back to standing melts longer
        states = {f"s{i}": {"animations": [f"a{i}"] + ([f"layer_{mv[acts[i]]['layer']}"] if mv[acts[i]].get("layer") else []) + ([{f"lean_{acts[i]}": "query.property('qol:lean') / 10"}] if acts[i] in lean else []) + ([{"layer_surge": "query.property('qol:surge') / 10"}] if B.get("surge") and acts[i] in lean else []) + ([{"layer_gaze": "query.property('qol:gaze') / 20"}] if fight and acts[i] in (B.get("gaze") or ()) else []), "transitions": go(i), "blend_transition": MELT.get(acts[i], .15), "blend_via_shortest_path": True} for i in range(len(acts))}
        save(RP / f"animation_controllers/{n}.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": {f"controller.animation.qol_{n}": {"initial_state": "s0", "states": states}}})
        save(RP / f"render_controllers/{n}.render_controllers.json", {"format_version": "1.8.0", "render_controllers": {f"controller.render.qol_{n}": {"arrays": {"textures": {"Array.coats": [f"Texture.{c}" for c in coats]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.coats[query.property('qol:coat')]"]}}})
        save(RP / f"entity/{n}.entity.json", client(B, id_, n, acts, coats, anims, lean, nl, layers)); save(BP / f"entities/{n}.json", entity(B, b, id_, acts, coats)); lang.append(f"entity.{id_}.name={NAME[b]}")
        if b in B.get("dress", {}): dress(B, b, n, geo)
        J = load(Path(f"{f}.joints.json")) if Path(f"{f}.joints.json").exists() else {}; A = {}
        if fight and "walk" in J: w = round(mv["walk"]["seconds"] * 20); J["back"] = [J["walk"][-t % w] for t in range(len(J["walk"]))]
        for a in [*acts, *[k for k, v in mv.items() if v.get("same")]]:
            m = mv[a]; i = acts.index(m.get("same", a)); x = {"i": i, "n": round(m["seconds"] * 20)}; a in quick and x.__setitem__("q", 1)
            if m.get("loop"): x["loop"] = 1
            if m.get("blocks_a_second"): x["pace"] = m["blocks_a_second"]
            if m.get("strikes") and not a.startswith("chain") and a not in ("burst", "breach"): x["hit"] = [[s["a"], s["b"], s["limb"], s["power"]] for s in m["strikes"]]
            if m.get("road"): x["road"] = [round(-v, 2) for v in m["road"]]
            if m.get("held"): x["held"] = [q[:3] for q in m["held"]]
            if m.get("events"): x["ev"] = [[e["frame"], e["what"]] + ([e["power"]] if e.get("power") else []) for e in m["events"]]
            for k in ("open", "links", "tells", "frm", "to", "turns", "lean", "reach", "hilt_at", "eye_at"):
                if m.get(k): x[k] = m[k]
            if m.get("behind"): x["behind"] = 1
            if m.get("victim"): x["victim"] = 1
            if m.get("coats"): x["coat"] = [[c["frame"], coats.index(c["coat"])] for c in m["coats"]]
            if m.get("same", a) in J: x["j"] = pack(J[m.get("same", a)])
            A[a] = x
        out[b] = {"id": id_, "health": HEALTH.get(b, 0), "acts": A}
    if (SRC / "victims.json").exists():                                 # what happens to a caught player, on his own model: script plays animation.qol_<boss>_victim.<body>_<move> on him
        V_ = load(SRC / "victims.json"); used = {f"{b}_{a}" for b, v in out.items() for a, x in v["acts"].items() if x.get("victim")}; lost = used - set(V_); assert not lost, lost
        save(RP / f"animations/{N}_victim.animation.json", {"format_version": "1.8.0", "animations": {**{f"animation.qol_{N}_victim.{k}": V_[k] for k in sorted(used)}, f"animation.qol_{N}_victim.none": {"loop": False, "animation_length": 0.05, "bones": {}}}})
    if "after" in B: B["after"](out)
    (BP / f"scripts/{N}_data.js").write_text(f"// Written by {B['by']} from the drawn moves. Never edit by hand.\n// acts: i number of the clip, n ticks, hit [from, to, limb, power], road blocks forward at each tick, held where a caught one hangs, ev [tick, what], open [from, to] when he can be punished, links ticks where a string may end, j joints of every second tick (21 of them, see JOINTS)\nexport const BODIES = " + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    L = RP / "texts/en_US.lang"; t = [l for l in L.read_text(encoding="utf-8").splitlines() if not l.startswith(f"entity.qol:{N}_")]; L.write_text("\n".join(t + lang) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "tools/trim_sheets.py")], check=True, stdout=subprocess.DEVNULL)          # the game unpacks every empty row of a sheet into memory
    print("data", round((BP / f"scripts/{N}_data.js").stat().st_size / 1000), "KB;", {b: list(v["acts"]) for b, v in out.items()})
