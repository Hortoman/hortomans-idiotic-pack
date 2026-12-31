"""The worms into the pack: ONE entity (qol:nyar_worm) with seven shapes and fourteen coats, one set of moves for all, fatness as a scale played on top. And scripts/nyar_worms_data.js: what the fight must know of their moves, in ticks.
    python3 install_worms.py      again after worms.py game"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; G = HERE.parent / "living/models/game"; sys.path.insert(0, str(HERE.parents[1] / "boss")); from pack_boss import BP, RP, save, load
KINDS = ("earthworm", "palelong", "vein", "arm", "entrail", "rot", "turd"); ACTS = ("crawl", "fall", "spring", "nip", "late", "home", "enter", "wither", "burst")
NAMES = "Worm of Nyarlathotep"; T = lambda f: round(f * 2 / 3); N = "nyar_worm"
src = lambda k, w: G / f"worm_{k}" / f"nyarlathotep_worm_{k}{w}"
bones = None
for k in KINDS:
    g = load(src(k, ".geo.json")); b = [(x["name"], x.get("parent"), x["pivot"]) for x in g["minecraft:geometry"][0]["bones"]]; bones = bones or b; assert b == bones, k                 # one skeleton, or the shared moves would be wrong
    g["minecraft:geometry"][0]["description"]["identifier"] = f"geometry.qol_{N}_{k}"; save(RP / f"models/entity/{N}_{k}.geo.json", g); D = RP / f"textures/entity/{N}"; D.mkdir(parents=True, exist_ok=True); [(D / f"{k}_{c}.png").write_bytes(src(k, w + ".png").read_bytes()) for c, w in (("a", ""), ("b", "_full"))]
an = load(src("turd", ".animation.json"))["animations"]; pre = next(iter(an)).rsplit(".", 1)[0]; mv = load(src("turd", ".moves.json")); clips = {f"animation.qol_{N}.{a}": {**an[f"{pre}.{a}"], "loop": True if mv[a].get("loop") else "hold_on_last_frame"} for a in ACTS}; clips |= {f"animation.qol_{N}.fat{i}": an[f"{pre}.fat{i}"] for i in (1, 2, 3)}
for a in ("crawl", "home"): clips[f"animation.qol_{N}.{a}"]["anim_time_update"] = "query.anim_time + query.delta_time * query.property('qol:pace') / 10"
save(RP / f"animations/{N}.animation.json", {"format_version": "1.8.0", "animations": clips}); go = lambda i: [{f"s{j}": f"query.property('qol:act') == {j}"} for j in range(len(ACTS)) if j != i]
save(RP / f"animation_controllers/{N}.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": {f"controller.animation.qol_{N}": {"initial_state": "s0", "states": {f"s{i}": {"animations": [f"a{i}"], "transitions": go(i), "blend_transition": .12, "blend_via_shortest_path": True} for i in range(len(ACTS))}}}})
save(RP / f"render_controllers/{N}.render_controllers.json", {"format_version": "1.8.0", "render_controllers": {f"controller.render.qol_{N}": {"arrays": {"geometries": {"Array.bodies": [f"Geometry.{k}" for k in KINDS]}, "textures": {"Array.coats": [f"Texture.{k}_{c}" for k in KINDS for c in "ab"]}}, "geometry": "Array.bodies[query.property('qol:kind')]", "materials": [{"*": "Material.default"}], "textures": ["Array.coats[query.property('qol:kind') * 2 + (query.property('qol:fat') > 0)]"]}}})
save(RP / f"entity/{N}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{N}", "materials": {"default": "entity_alphatest"}, "textures": {f"{k}_{c}": f"textures/entity/{N}/{k}_{c}" for k in KINDS for c in "ab"}, "geometry": {k: f"geometry.qol_{N}_{k}" for k in KINDS}, "animations": {**{f"a{i}": f"animation.qol_{N}.{a}" for i, a in enumerate(ACTS)}, **{f"fat{i}": f"animation.qol_{N}.fat{i}" for i in (1, 2, 3)}, "acts": f"controller.animation.qol_{N}"},
    "scripts": {"animate": ["acts", *[{f"fat{i}": f"query.property('qol:fat') == {i}"} for i in (1, 2, 3)]]}, "render_controllers": [f"controller.render.qol_{N}"]}}})
P = lambda hi, d=0: {"type": "int", "range": [0, hi], "default": d, "client_sync": True}
save(BP / f"entities/{N}.json", {"format_version": "1.26.0", "minecraft:entity": {"description": {"identifier": f"qol:{N}", "is_spawnable": False, "is_summonable": True, "properties": {"qol:act": P(len(ACTS) - 1, 1), "qol:kind": P(len(KINDS) - 1), "qol:fat": P(3), "qol:pace": P(20, 10)}}, "components": {
    "minecraft:type_family": {"family": ["qol_nyarlathotep_worm", "monster"]}, "minecraft:collision_box": {"width": .9, "height": .7}, "minecraft:health": {"value": 14, "max": 14}, "minecraft:physics": {}, "minecraft:movement": {"value": 0.0}, "minecraft:knockback_resistance": {"value": .6}, "minecraft:fire_immune": {}, "minecraft:persistent": {}, "minecraft:nameable": {"allow_name_tag_renaming": False, "always_show": False}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True}, "minecraft:loot": {"table": "loot_tables/entities/empty.json"}, "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True}, "minecraft:conditional_bandwidth_optimization": {},
    "minecraft:damage_sensor": {"triggers": [{"cause": q, "deals_damage": "no"} for q in ("lightning", "fall", "suffocation", "fire", "fire_tick", "lava", "contact", "falling_block")]}}}})
D = {}
for i, a in enumerate(ACTS):
    m = mv[a]; L = m["travel"]; n = T(len(L)); x = {"i": i, "n": n}
    if m.get("loop"): x["loop"] = 1; x["pace"] = round(max(map(abs, L)) / 16 / (len(L) / 30) * len(L) / (len(L) - 1), 2)
    elif max(map(abs, L)) > 1: x["road"] = [round(L[min(len(L) - 1, round(t * 1.5))] / 16, 3) for t in range(n + 1)]
    if m.get("hits"): h = m["hits"][0]; x["hit"] = [T(h[0]), T(h[1])]
    if m.get("tell"): x["tell"] = [T(q) for q in m["tell"]]
    if m.get("open"): x["open"] = [T(q) for q in m["open"]]
    D[a] = x
(BP / "scripts/nyar_worms_data.js").write_text("// Written by tools/nyarlathotep/fight/install_worms.py. Never edit by hand.\nexport const KINDS = " + json.dumps(KINDS) + ";\nexport const ACTS = " + json.dumps(D, separators=(",", ":")) + ";\n")
L = RP / "texts/en_US.lang"; t = [l for l in L.read_text(encoding="utf-8").splitlines() if not l.startswith(f"entity.qol:{N}.")]; L.write_text("\n".join(t + [f"entity.qol:{N}.name={NAMES}"]) + "\n", encoding="utf-8"); print({k: {q: w for q, w in v.items() if q != "road"} | ({"road": v["road"][-1]} if "road" in v else {}) for k, v in D.items()})
