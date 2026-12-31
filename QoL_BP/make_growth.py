#!/usr/bin/env python3
"""T24 (2026-12-27): sizes, young ones, breeding and how common each animal is. RUN THIS LAST, after any generator that rewrites an entity or a
spawn rule; it patches their result and leaves an already patched entity alone. tests/growth_test.mjs fails when one was forgotten. Run from QoL_BP.
His rules: small have no young; medium have a baby; large are young (small size), teen (medium size), adult. 20 minutes a stage, food speeds it up.
Non-animals (ants, lurkers, aliens, astronauts, idiots, chupacabra) are not in SIZES: no growth, no breeding. Tame at any age, ride adults only."""
import copy, json, os
H = os.path.dirname(os.path.abspath(__file__))
FISH = ["minecraft:cod", "minecraft:salmon"]
MEAT = ["minecraft:beef", "minecraft:porkchop", "minecraft:chicken", "minecraft:mutton", "minecraft:rabbit"]
BUG = ["minecraft:spider_eye"]
SEEDS = ["minecraft:wheat_seeds"]
SIZES = {
    "small": {"shrew": BUG + SEEDS, "sharovipteryx": BUG, "microraptor": MEAT + FISH},
    "medium": {"trilobite": ["minecraft:kelp", "minecraft:seagrass"], "seagull": FISH + ["minecraft:bread"], "pelican": FISH, "frigatebird": FISH,
               "mixopterus": FISH, "komodo": MEAT, "spitter": BUG, "kangaroo": ["minecraft:carrot"]},
    "large": {"mantis": MEAT, "mantis_male": MEAT, "gigatitan": MEAT, "solifuge": MEAT, "scorpion": BUG, "amblypygid": ["minecraft:glow_berries"],
              "uropygid": ["minecraft:fermented_spider_eye"], "anomalocaris": FISH, "mosasaur": FISH, "elasmosaur": FISH, "jaekelopterus": FISH,
              "hatzegopteryx": MEAT, "gigantoraptor": MEAT + SEEDS, "therizinosaurus": ["minecraft:apple", "minecraft:wheat"],
              "deinocheirus": FISH + ["minecraft:kelp"], "maip": MEAT, "baryonyx": FISH + MEAT, "saurophaganax": MEAT},
}
# size, health and damage as a share of the adult; a medium animal has only the first
STAGES = {"medium": {"young": (0.5, 0.4, 0.4)}, "large": {"young": (0.25, 0.2, 0.25), "teen": (0.55, 0.55, 0.6)}, "small": {}}
STAGE_NO = {"young": 0, "teen": 1, "adult": 2}
CHANCE = {"medium": {"young": 10}, "large": {"young": 10, "teen": 10}}     # of 100 wild ones (my choice)
SECONDS = 1200
WEIGHT = {"small": lambda w: max(w, 10), "medium": lambda w: w, "large": lambda w: min(w, 3)}     # many small, few large
RIDE = ("minecraft:rideable", "minecraft:input_ground_controlled", "minecraft:input_air_controlled", "minecraft:behavior.player_ride_tamed", "minecraft:behavior.player_ride",
        "minecraft:can_power_jump", "minecraft:horse.jump_strength")
PARENTS = {"mantis": "mantis_male", "mantis_male": "mantis"}

def load(p):
    with open(p) as f: return json.load(f)
def save(p, d):
    with open(p, "w") as f: json.dump(d, f, indent=2)

def patch(name, size, food):
    path = os.path.join(H, "entities", name + ".json"); d = load(path); e = d["minecraft:entity"]
    base = e["components"]; groups = e.setdefault("component_groups", {}); events = e.setdefault("events", {})
    mate = "qol:" + PARENTS.get(name, name); new = tuple(map(int, d["format_version"].split("."))) >= (1, 26, 0)     # from 1.26 on, who mates and what is born are two components
    if new: base["minecraft:offspring"] = {"offspring_pairs": {mate: "qol:" + name}}
    breed = {"minecraft:breedable": {"require_tame": False, "require_full_health": False, "allow_sitting": True, "breed_items": food,
                                     "breeds_with": {mate: {}} if new else {"mate_type": mate, "baby_type": "qol:" + name}},
             "minecraft:behavior.breed": {"priority": 3, "speed_multiplier": 1.0}}
    stages = STAGES[size]
    if not stages:                       # small: nothing to grow, so it can sit on the animal itself
        if "minecraft:breedable" not in base: base.update(breed); save(path, d)
        return
    if "qol:adult" in groups: return
    e["description"].setdefault("properties", {})["qol:stage"] = {"type": "int", "range": [0, 2], "default": 2, "client_sync": False}
    scale = base.get("minecraft:scale", {}).get("value", 1.0); hp = base["minecraft:health"]["value"]; attack = base.get("minecraft:attack"); loot = base.get("minecraft:loot")
    def body(share):
        s, h, a = share; n = max(2, round(hp * h))
        g = {"minecraft:scale": {"value": round(scale * s, 3)}, "minecraft:health": {"value": n, "max": n}}
        if attack: g["minecraft:attack"] = dict(attack, damage=max(1, round(attack["damage"] * a)))
        return g
    for stage, share in stages.items():
        nxt = "qol:grow_teen" if (stage == "young" and "teen" in stages) else "qol:grow_adult"
        g = body(share)
        g["minecraft:ageable"] = {"duration": SECONDS, "feed_items": food, "grow_up": {"event": nxt, "target": "self"}}
        if stage == "young":
            g["minecraft:is_baby"] = {}; g["minecraft:behavior.follow_parent"] = {"priority": 4, "speed_multiplier": 1.1}
            if loot: g["minecraft:loot"] = {"table": "loot_tables/entities/qol_nothing.json"}
        groups["qol:" + stage] = g
    adult = dict(body((1, 1, 1)), **breed)
    if loot: adult["minecraft:loot"] = copy.deepcopy(loot)
    groups["qol:adult"] = adult

    def become(stage, others):
        step = {"add": {"component_groups": ["qol:" + stage]}, "set_property": {"qol:stage": STAGE_NO[stage]}}
        if others: step["remove"] = {"component_groups": ["qol:" + o for o in others]}
        if stage == "young" and "qol:hunt" in groups: step.setdefault("remove", {"component_groups": []})["component_groups"].append("qol:hunt")
        return step
    names = list(stages) + ["adult"]
    for stage in names: events["qol:" + stage] = become(stage, [o for o in names if o != stage])     # menu and tests
    ridden = [c for c in groups.get("qol:tamed", {}) if c in RIDE]
    if ridden: groups["qol:tamed_young"] = {k: v for k, v in groups["qol:tamed"].items() if k not in RIDE}
    tame = {"test": "has_component", "value": "minecraft:is_tamed"}
    for stage in ("teen", "adult"):
        if stage not in names: continue
        step = [become(stage, [o for o in names if o != stage])]
        if stage == "adult" and ridden: step.append({"filters": tame, "remove": {"component_groups": ["qol:tamed_young"]}, "add": {"component_groups": ["qol:tamed"]}})
        events["qol:grow_" + stage] = {"sequence": step}

    spawned = events.get("minecraft:entity_spawned", {})
    share = CHANCE[size]
    pick = [dict(become(s, []), weight=w) for s, w in share.items()] + [dict(become("adult", []), weight=100 - sum(share.values()))]
    events["minecraft:entity_spawned"] = {"sequence": [s for s in (copy.deepcopy(spawned),) if s] + [{"randomize": pick}]}
    events["minecraft:entity_born"] = {"sequence": [s for s in (copy.deepcopy(spawned),) if s] + [become("young", [])]}

    if ridden:                           # a young one is tamed like any other, but cannot carry anybody yet
        old = events["qol:tamed"]; steps = old.get("sequence", [old])
        gone = [g for x in steps for g in x.get("remove", {}).get("component_groups", [])]
        rest = [g for x in steps for g in x.get("add", {}).get("component_groups", []) if g != "qol:tamed"]
        first = {"remove": {"component_groups": gone}}
        if rest: first["add"] = {"component_groups": rest}
        events["qol:tamed"] = {"sequence": [first,
            {"filters": {"test": "int_property", "domain": "qol:stage", "operator": "==", "value": 2}, "add": {"component_groups": ["qol:tamed"]}},
            {"filters": {"test": "int_property", "domain": "qol:stage", "operator": "<", "value": 2}, "add": {"component_groups": ["qol:tamed_young"]}}]}
    if "qol:hunt" in events:
        events["qol:hunt"] = {"sequence": [dict(events["qol:hunt"], filters={"test": "int_property", "domain": "qol:stage", "operator": ">", "value": 0})]}
    save(path, d)

def rarity(name, size):
    path = os.path.join(H, "spawn_rules", name + ".json")
    if not os.path.exists(path): return
    d = load(path)
    for c in d["minecraft:spawn_rules"]["conditions"]:
        w = c.get("minecraft:weight")
        if w: w["default"] = WEIGHT[size](w["default"])
    save(path, d)

def unblock(name):
    """2026-12-28: two trilobites ignored each other. Idle wandering had breeding's priority, so it could hold breeding back."""
    path = os.path.join(H, "entities", name + ".json"); d = load(path); c = d["minecraft:entity"]["components"]; old = json.dumps(c)
    for k in ("minecraft:behavior.random_stroll", "minecraft:behavior.random_swim", "minecraft:behavior.random_fly"):
        if k in c and c[k].get("priority", 0) <= 3: c[k]["priority"] = 6
    if json.dumps(c) != old: save(path, d)

def main():
    save(os.path.join(H, "loot_tables", "entities", "qol_nothing.json"), {"pools": []})
    for size, mobs in SIZES.items():
        for name, food in mobs.items():
            patch(name, size, food); unblock(name); rarity(name, size)

if __name__ == "__main__":
    main()
