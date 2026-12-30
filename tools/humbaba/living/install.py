"""Puts Humbaba, the boss, into the pack from models/game: bodies, moves, coats, entities, and scripts/humbaba_data.js (what the fight must know of every move, tick by tick).
python3 install.py            Run it again after game.py. Never edit what it writes by hand"""
import json, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; BP, RP = ROOT / "QoL_BP", ROOT / "QoL_RP"; SRC = HERE / "models" / "game"; SCALE = 1.55
BODY = {"0": "phase0", "1": "phase1", "2": "phase2", "3": "phase3", "4": "phase4", "dying": "dying", "erased": "erased", "remains": "remains", "skin": "skin"}
NAME = {"0": "Hung Bones", "1": "Humbaba, the Starved", "2": "Humbaba, the Flayed", "3": "Humbaba, the Held", "4": "Humbaba", "dying": "Humbaba", "erased": "Humbaba", "remains": "What is left of Humbaba", "skin": "Skin of Humbaba"}
HEALTH = {"1": 600, "2": 520, "3": 520, "4": 800}; BOX = {"0": (1.2, 6.0), "1": (1.7, 4.6), "2": (1.6, 4.4), "3": (1.6, 4.4), "4": (1.8, 5.2)}          # first guesses: he said health and damage come later
MELT = {"walk": .3, "idle": .2}          # seconds in which one move becomes the next: longest out of the walk, whose hands may be anywhere
def load(p): return json.loads(p.read_text())
def save(p, d): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d, separators=(",", ":")) + "\n")
def pack(J):
    """joints of every second tick as text: one letter a number, 1/25 block fine, from -20 to 20 blocks"""
    f = lambda v: chr(0x100 + max(0, min(1000, round((v + 20) * 25)))); s = J[::2] + ([J[-1]] if len(J) % 2 == 0 else []); return "".join(f(v) for j in s for p in j for v in p)
def acts_of(b, moves): a = list(moves); return [*[n for n in ("idle", "walk") if n in a], *[n for n in a if n not in ("idle", "walk")]]
def entity(b, id_, acts, coats):
    w, h = BOX.get(b, (.4, .4)); fight = b in HEALTH; prop = {"qol:act": {"type": "int", "range": [0, max(1, len(acts) - 1)], "default": 0, "client_sync": True}, "qol:coat": {"type": "int", "range": [0, max(1, len(coats) - 1)], "default": 0, "client_sync": True}, "qol:beaten": {"type": "bool", "default": False}}
    c = {"minecraft:type_family": {"family": ["qol_humbaba", *(["monster"] if fight else ["inanimate"])]}, "minecraft:collision_box": {"width": w, "height": h}, "minecraft:physics": {} if fight else {"has_gravity": False, "has_collision": False}, "minecraft:persistent": {}, "minecraft:movement": {"value": 0.0}, "minecraft:knockback_resistance": {"value": 1.0}, "minecraft:fire_immune": {}, "minecraft:nameable": {"allow_name_tag_renaming": False, "always_show": False},
         "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True}, "minecraft:loot": {"table": "loot_tables/entities/empty.json"}, "minecraft:conditional_bandwidth_optimization": {"default_values": {"max_optimized_distance": 80.0, "max_dropped_ticks": 0, "use_motion_prediction_hints": True}}, "minecraft:pushable_by_entity": {"value": False} if False else None, "minecraft:health": {"value": HEALTH.get(b, 20), "max": HEALTH.get(b, 20)}}
    c = {k: v for k, v in c.items() if v is not None}
    if fight:       # the killing blow is stopped and a flag goes up: humbaba.js plays the change. Lightning, falls and walls never hurt him
        c["minecraft:damage_sensor"] = {"triggers": [{"cause": q, "deals_damage": "no"} for q in ("lightning", "fall", "suffocation", "fire", "fire_tick", "lava", "contact", "falling_block", "block_explosion")] + [{"on_damage": {"filters": {"test": "has_damage", "subject": "self", "value": "fatal"}, "event": "qol:beaten", "target": "self"}, "deals_damage": "no"}]}
        c["minecraft:boss"] = {"should_darken_sky": b == "4", "hud_range": 55, "name": NAME[b]}; c["minecraft:variable_max_auto_step"] = {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 0.5625}
    else: c["minecraft:damage_sensor"] = {"triggers": [{"cause": "all", "deals_damage": "no"}]}
    return {"format_version": "1.26.0", "minecraft:entity": {"description": {"identifier": id_, "is_spawnable": False, "is_summonable": True, "properties": prop}, "components": c, "events": {"qol:beaten": {"set_property": {"qol:beaten": True}}}}}
def client(b, id_, n, acts, coats, anims):
    return {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": id_, "materials": {"default": "entity_alphatest"}, "textures": {c: f"textures/entity/humbaba/{n}_{c}" for c in coats}, "geometry": {"default": f"geometry.qol_{n}"}, "animations": {**{f"a{i}": anims[a] for i, a in enumerate(acts)}, "acts": f"controller.animation.qol_{n}"},
        "scripts": {"scale": str(SCALE), "animate": ["acts"], "should_update_bones_and_effects_offscreen": "1.0"}, "render_controllers": [f"controller.render.qol_{n}"]}}}
def main():
    out = {}; lang = []; (RP / "textures/entity/humbaba").mkdir(parents=True, exist_ok=True); [p.unlink() for p in (RP / "textures/entity/humbaba").glob("*.png")]
    for b, src in BODY.items():
        d = SRC / src; f = d / f"humbaba_{src}"; n = f"humbaba_{src}"; id_ = f"qol:humbaba_{b}"; geo = load(Path(f"{f}.geo.json")); an = load(Path(f"{f}.animation.json")); mv = load(Path(f"{f}.moves.json")); acts = acts_of(b, mv); g = geo["minecraft:geometry"][0]["description"]; g["identifier"] = f"geometry.qol_{n}"
        coats = sorted((p.stem.rsplit("_", 1)[1] for p in d.glob("*.png")), key=lambda c: (c != "a", len(c), c)); [shutil.copyfile(d / f"qol_humbaba_{src}_{c}.png", RP / f"textures/entity/humbaba/{n}_{c}.png") for c in coats]
        anims = {a: f"animation.qol_{n}.{a}" for a in acts}; clips = {anims[a]: an["animations"][f"animation.{n}.{a}"] for a in acts}
        for a in acts: clips[anims[a]]["loop"] = True if mv[a].get("loop") else "hold_on_last_frame"
        save(RP / f"models/entity/{n}.geo.json", geo); save(RP / f"animations/{n}.animation.json", {"format_version": "1.8.0", "animations": clips})
        go = lambda i: [{f"s{j}": f"query.property('qol:act') == {j}"} for j in range(len(acts)) if j != i]
        # a blow that has begun must be there at once; only the way back to standing melts longer
        states = {f"s{i}": {"animations": [f"a{i}"], "transitions": go(i), "blend_transition": MELT.get(acts[i], .15), "blend_via_shortest_path": True} for i in range(len(acts))}
        save(RP / f"animation_controllers/{n}.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": {f"controller.animation.qol_{n}": {"initial_state": "s0", "states": states}}})
        save(RP / f"render_controllers/{n}.render_controllers.json", {"format_version": "1.8.0", "render_controllers": {f"controller.render.qol_{n}": {"arrays": {"textures": {"Array.coats": [f"Texture.{c}" for c in coats]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.coats[query.property('qol:coat')]"]}}})
        save(RP / f"entity/{n}.entity.json", client(b, id_, n, acts, coats, anims)); save(BP / f"entities/{n}.json", entity(b, id_, acts, coats)); lang.append(f"entity.{id_}.name={NAME[b]}")
        J = load(Path(f"{f}.joints.json")) if Path(f"{f}.joints.json").exists() else {}; A = {}
        for i, a in enumerate(acts):
            m = mv[a]; x = {"i": i, "n": round(m["seconds"] * 20)}
            if m.get("loop"): x["loop"] = 1
            if m.get("blocks_a_second"): x["pace"] = m["blocks_a_second"]
            if m.get("strikes") and not a.startswith("chain") and a != "burst": x["hit"] = [[s["a"], s["b"], s["limb"], s["power"]] for s in m["strikes"]]
            if m.get("road"): x["road"] = [round(-v, 2) for v in m["road"]]
            if m.get("held"): x["held"] = [q[:3] for q in m["held"]]
            if m.get("events"): x["ev"] = [[e["frame"], e["what"]] + ([e["power"]] if e.get("power") else []) for e in m["events"]]
            for k in ("open", "links", "tells"):
                if m.get(k): x[k] = m[k]
            if m.get("behind"): x["behind"] = 1
            if m.get("coats"): x["coat"] = [[c["frame"], coats.index(c["coat"])] for c in m["coats"]]
            if a in J: x["j"] = pack(J[a])
            A[a] = x
        out[b] = {"id": id_, "health": HEALTH.get(b, 0), "acts": A}
    rest = load(SRC / "remains" / "humbaba_remains.moves.json")["idle"]; out["remains"]["hilt"], out["remains"]["eye"] = rest["hilt_at"], rest["eye_at"]
    (BP / "scripts/humbaba_data.js").write_text("// Written by tools/humbaba/living/install.py from the drawn moves. Never edit by hand.\n// acts: i number of the clip, n ticks, hit [from, to, limb, power], road blocks forward at each tick, held where a caught one hangs, ev [tick, what], open [from, to] when he can be punished, links ticks where a string may end, j joints of every second tick (21 of them, see JOINTS)\nexport const BODIES = " + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    L = RP / "texts/en_US.lang"; t = [l for l in L.read_text(encoding="utf-8").splitlines() if not l.startswith("entity.qol:humbaba_")]; L.write_text("\n".join(t + lang) + "\n", encoding="utf-8")
    print("data", round((BP / "scripts/humbaba_data.js").stat().st_size / 1000), "KB;", {b: list(v["acts"]) for b, v in out.items()})
if __name__ == "__main__": main()
