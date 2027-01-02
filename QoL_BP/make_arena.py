#!/usr/bin/env python3
"""2.62.0: real fights. Gives every animal of the arena three component groups: wait, red, blue (and solo against a player), so that the game's own
AI does the fighting. RUN AFTER make_growth.py and after any generator that rewrites an entity; tests/arena_test.mjs fails when one was forgotten."""
import glob, json, os
H = os.path.dirname(os.path.abspath(__file__))
NEVER = {"ant_queen", "ant_larva", "study_bar", "black_phoenix"}
NS = "minecraft:behavior."

def foe_is(value):
    """animals of the pack carry a family; what the game itself brings to the court (golem, Wither) and Humbaba carry a tag of the same name"""
    if not value.startswith("qol_arena_"): return {"test": "is_family", "subject": "other", "value": value}
    return {"any_of": [{"test": "is_family", "subject": "other", "value": value}, {"test": "has_tag", "subject": "other", "value": value}]}

def target(value):
    return {"priority": 1, "must_see": False, "reselect_targets": True, "within_radius": 40, "scan_interval": 20,
            "entity_types": [{"filters": foe_is(value), "max_dist": 40}]}

def patch(path):
    d = json.load(open(path)); e = d["minecraft:entity"]; desc = e["description"]
    name = desc["identifier"].split(":")[1]
    if not desc.get("is_spawnable") or name in NEVER or name.startswith("look_"): return
    base = e["components"]; groups = e.setdefault("component_groups", {}); events = e.setdefault("events", {})
    family = [f for f in base.get("minecraft:type_family", {}).get("family", []) if not f.startswith("qol_arena")]
    hp = base.get("minecraft:health", {}).get("max", 10)
    for key, side, foe in (("wait", "red", "qol_nobody"), ("red", "red", "qol_arena_blue"), ("blue", "blue", "qol_arena_red"), ("solo", "red", "player")):
        g = {"minecraft:type_family": {"family": family + ["qol_arena_" + side]},
             NS + "nearest_attackable_target": target(foe),
             NS + "hurt_by_target": {"priority": 2, "entity_types": [{"filters": foe_is(foe)}]}}
        if NS + "ranged_attack" not in base and not any(NS + k in base for k in ("melee_attack", "melee_box_attack")):
            g[NS + "melee_box_attack"] = {"priority": 3, "speed_multiplier": 1.3, "track_target": True}
        if "minecraft:attack" not in base: g["minecraft:attack"] = {"damage": max(1, round(hp / 10))}
        if NS + "panic" in base: g[NS + "panic"] = {"priority": 20, "speed_multiplier": 1.0}          # no running away
        if NS + "avoid_mob_type" in base: g[NS + "avoid_mob_type"] = {"priority": 20, "entity_types": []}
        groups["qol:arena_" + key] = g
    keys = ["qol:arena_" + k for k in ("wait", "red", "blue", "solo")]
    for k in keys: events[k] = {"remove": {"component_groups": [o for o in keys if o != k]}, "add": {"component_groups": [k]}}
    json.dump(d, open(path, "w"), indent=2)

if __name__ == "__main__":
    for f in sorted(glob.glob(os.path.join(H, "entities", "*.json"))): patch(f)
