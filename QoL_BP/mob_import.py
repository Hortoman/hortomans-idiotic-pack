#!/usr/bin/env python3
"""Mob Forge mobspec1 -> pack files (the converter the handoff asked for).
   python3 mob_import.py mobspecs/worker_ant.mobspec.json [...]     (run from QoL_BP; the resource pack is ../QoL_RP)
RP:  models/entity/<n>.geo.json, animations/<n>.animation.json, entity/<n>.entity.json, textures/entity/qol_<n>.png  (straight from `files` / `texture`)
BP:  entities/<n>.json, built from a PROFILE below (stats in the mobspec are Mob Forge defaults, so health / damage / size are set here).
Ants are aggressive by default; the pheromone tag `qol_pheromone` on a player calms them, and the `qol:anger` event (sent by scripts/ants.js)
makes an ant hostile to everyone for good (`qol_angry`). Larvae are harmless and always drop one larva item."""
import io, json, os, sys, base64

from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(HERE, "..", "QoL_RP")

PROFILES = {
    # box = collision width x height in blocks (the body, not the legs). scale = render scale put in the client entity (`scripts.scale`): the
    # editable model stays as the user built it, the game shows it smaller. center = recentre the model on the entity origin on import.
    "worker_ant": dict(kind="ant", family=["qol_ant", "arthropod"], health=8, damage=1, speed=0.25, box=(0.5, 0.6), carry=True, scale=0.5),
    "soldier_ant": dict(kind="ant", family=["qol_ant", "arthropod"], health=20, damage=3, speed=0.27, box=(0.9, 1.1), carry=False, scale=0.5),
    # the queen: stationary, script-driven (eggs, hunger tantrum); her model sits off-centre in Mob Forge, so it is recentred on import
    "ant_queen": dict(kind="queen", family=["qol_ant", "arthropod"], health=150, damage=0, speed=0.0, box=(2.4, 2.7), carry=False, scale=1.0, center=True),
    # 2.5.0: the three aliens (ranged, each fires its own colour of laser; the gun one jams and explodes 1% of the time, see scripts/lasers.js) and the tree lurker
    "alien_gun": dict(kind="alien", tame="qol:glasses", family=["qol_alien", "monster"], health=10, damage=2, speed=0.28, box=(0.35, 0.65), scale=0.55, laser="qol:laser_red", jam=True),
    # 2.6.0 (owner: "only the gun alien should shoot lasers"): the dome alien is a slow tough MELEE brute, the cat alien a fast frail MELEE biter
    "alien_dome": dict(kind="alien", tame="qol:kippa", family=["qol_alien", "monster"], health=16, damage=3, speed=0.22, box=(0.4, 0.7), scale=0.55),
    "alien_cat": dict(kind="alien", tame="qol:dead_bat", family=["qol_alien", "monster"], health=8, damage=2, speed=0.36, box=(0.4, 0.75), scale=0.5),
    # 2.6.0 (owner: "i want it to be a hit with a lot of knockback like golems ... it needs to shove you"): the lurkers ATTACK; scripts/lurkers.js launches whoever they hit
    "tree_lurker": dict(kind="lurker", family=["qol_lurker", "monster"], health=60, damage=3, speed=0.2, box=(1.3, 5.0), scale=1.0),
    # 2.7.0: the ROCK TROLL (stone-faced lurker, ambushes miners); the model is replaced by the one built from the owner's picture (see HANDOFF v2.7.0)
    "rock_troll": dict(kind="lurker", family=["qol_lurker", "monster"], health=40, damage=4, speed=0.22, box=(1.1, 1.35), scale=1.0),
    # the devil's horse = damselfly = dragonfly = the water lurker (ONE mob, the owner's words): flying, same shove
    "devils_horse": dict(kind="lurker", family=["arthropod", "qol_lurker", "monster"], health=12, damage=2, speed=0.3, box=(1.0, 0.6), scale=1.0, fly=True, center=True, ground=True, always_animate=True),
    # 2.20.0: the kangaroo (docs/KANGAROO.md); scripts/pouch.js does the pouch
    "kangaroo": dict(kind="kangaroo", family=["qol_kangaroo", "mob"], health=30, damage=0, speed=0.28, box=(0.9, 2.3), scale=0.9),
    "ant_larva": dict(kind="larva", family=["qol_larva", "arthropod"], health=4, damage=0, speed=0.06, box=(0.4, 0.3), carry=False, scale=1.0),
}

def write(path, data, binary=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb" if binary else "w") as f:
        f.write(data) if binary else json.dump(data, f, indent=2)

def alien_social(c, groups, events, p):
    """2.14.0, docs/ALIENS.md: neutral colonists on Mars (scripts/aliens.js sends the events), beds at night, and the game's own pet components."""
    nobody = {"priority": 2, "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "qol_nobody"}, "max_dist": 1}]}
    c["minecraft:tameable"] = {"probability": 1.0, "tame_items": [p["tame"]], "tame_event": {"event": "qol:tamed", "target": "self"}}
    groups["qol:colonist"] = {"minecraft:behavior.nearest_attackable_target": nobody,
                              "minecraft:behavior.hurt_by_target": {"priority": 1, "alert_same_type": True},
                              "minecraft:home": {"restriction_radius": 10, "restriction_type": "random_movement"}}
    groups["qol:night"] = {"minecraft:behavior.go_home": {"priority": 5, "speed_multiplier": 1.0, "interval": 1, "goal_radius": 1.0}}
    groups["qol:asleep"] = {"minecraft:movement": {"value": 0}, "minecraft:variant": {"value": 1}}
    groups["qol:awake"] = {"minecraft:movement": {"value": p["speed"]}}   # removing the sleep group may not restore the base speed
    groups["qol:tamed"] = {
        "minecraft:is_tamed": {}, "minecraft:movement": {"value": p["speed"]}, "minecraft:type_family": {"family": ["qol_alien", "qol_tamed"]}, "minecraft:persistent": {},
        "minecraft:sittable": {}, "minecraft:behavior.stay_while_sitting": {"priority": 2},
        "minecraft:behavior.follow_owner": {"priority": 3, "speed_multiplier": 1.2, "start_distance": 4, "stop_distance": 2, "can_teleport": True},
        "minecraft:behavior.owner_hurt_by_target": {"priority": 1}, "minecraft:behavior.owner_hurt_target": {"priority": 2},
        "minecraft:behavior.nearest_attackable_target": {"priority": 4, "must_see": True, "within_radius": 16, "entity_types": [{"filters": {"all_of": [
            {"test": "is_family", "subject": "other", "value": "monster"}, {"test": "is_family", "subject": "other", "operator": "!=", "value": "qol_alien"}]}, "max_dist": 16}]}}
    add = lambda *g: {"add": {"component_groups": list(g)}}
    drop = lambda *g: {"remove": {"component_groups": list(g)}}
    events.update({"qol:settle": add("qol:colonist"), "qol:night": add("qol:night"), "qol:sleep": add("qol:asleep"), "qol:wake": {**drop("qol:asleep", "qol:night"), **add("qol:awake")},
                   "qol:tamed": {**drop("qol:colonist", "qol:night", "qol:asleep"), **add("qol:tamed")}})

# 2.16.0 (owner: tamed aliens show how they were tamed): extra cubes on the head, shown only when tamed. (origin, size, swatch)
FRAME, LENS, CAP, TRIM, BLOOD, DRIP = 0, 1, 2, 3, 4, 5
SWATCH = [(20, 18, 22, 255), (150, 205, 225, 255), (38, 70, 160, 255), (235, 235, 240, 255), (150, 6, 10, 255), (96, 2, 6, 255)]
def _frame(x0, x1):
    return [([x0, 15.0, -4.5], [x1 - x0, 0.5, 0.4], FRAME), ([x0, 12.0, -4.5], [x1 - x0, 0.5, 0.4], FRAME), ([x0, 12.0, -4.5], [0.5, 3.5, 0.4], FRAME),
            ([x1 - 0.5, 12.0, -4.5], [0.5, 3.5, 0.4], FRAME), ([x0 + 0.5, 14.3, -4.3], [0.8, 0.5, 0.2], LENS)]
TAMED_LOOK = {
    "alien_gun": _frame(-4.5, -0.8) + _frame(0.8, 4.5) + [([-0.8, 14.0, -4.5], [1.6, 0.5, 0.4], FRAME), ([-5.3, 14.0, -4.5], [0.8, 0.5, 4.5], FRAME), ([4.5, 14.0, -4.5], [0.8, 0.5, 4.5], FRAME)],
    "alien_dome": [([-2.6, 19.6, -2.6], [5.2, 0.9, 5.2], CAP), ([-2.6, 19.9, -2.65], [5.2, 0.3, 0.1], TRIM), ([-1.6, 20.5, -1.6], [3.2, 0.6, 3.2], CAP)],
    "alien_cat": [([-1.4, 15.0, -3.08], [1.8, 0.9, 0.06], BLOOD), ([-0.6, 13.8, -3.08], [0.5, 1.4, 0.06], DRIP), ([-4.2, 14.6, -2.58], [1.8, 1.2, 0.06], BLOOD),
                  ([-3.6, 13.4, -2.58], [0.5, 1.4, 0.06], DRIP), ([2.2, 16.2, -2.58], [1.4, 0.8, 0.06], BLOOD), ([2.8, 13.6, -2.58], [0.6, 2.6, 0.06], DRIP), ([0.8, 14.7, -3.08], [0.7, 0.6, 0.06], BLOOD)],
}
def tamed_look(name, geometry, png):
    """Adds the `tamed` bone to the geometry and paints its colours into the bottom row of the texture. Returns the new PNG bytes."""
    g = geometry["minecraft:geometry"][0]; w, h = g["description"]["texture_width"], g["description"]["texture_height"]
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    for i, c in enumerate(SWATCH): im.paste(c, (w - 2 * (i + 1), h - 2, w - 2 * i, h))
    cubes = [{"origin": o, "size": s, "uv": {f: {"uv": [w - 2 * (k + 1) + 0.5, h - 1.5], "uv_size": [1, 1]} for f in ("north", "south", "east", "west", "up", "down")}} for o, s, k in TAMED_LOOK[name]]
    g["bones"] = [b for b in g["bones"] if b["name"] != "tamed"] + [{"name": "tamed", "parent": "head", "pivot": next(b for b in g["bones"] if b["name"] == "head")["pivot"], "cubes": cubes}]
    out = io.BytesIO(); im.save(out, "PNG"); return out.getvalue()

def alien_poses(name, ce):
    """Sitting and lying-asleep poses for the three aliens (client entity + animations/qol_<name>.pose.animation.json)."""
    g = json.load(open(os.path.join(RP, "models", "entity", f"{name}.geo.json")))["minecraft:geometry"][0]["bones"]
    hip = next(b for b in g if b["name"] == "torso")["pivot"][1]
    legs = [b["name"] for b in g if b["name"].startswith("leg")]
    write(os.path.join(RP, "animations", f"qol_{name}.pose.animation.json"), {"format_version": "1.8.0", "animations": {
        f"animation.qol_{name}.sit": {"loop": True, "bones": {"torso": {"position": [0, -(hip - 1), 0]}, **{l: {"rotation": [-90, 0, 0]} for l in legs}}},
        f"animation.qol_{name}.sleep": {"loop": True, "bones": {"torso": {"rotation": [-90, 0, 0], "position": [0, -(hip - 2), 0]}}}}})
    d = ce["minecraft:client_entity"]["description"]
    d["animations"].update({"sit": f"animation.qol_{name}.sit", "sleep": f"animation.qol_{name}.sleep"})
    a = [x for x in d["scripts"]["animate"] if not (isinstance(x, dict) and ("sit" in x or "sleep" in x))]
    d["scripts"]["animate"] = a + [{"sit": "query.is_sitting"}, {"sleep": "query.variant == 1"}]

def bp_entity(name, p):
    ident = f"qol:{name}"
    seat_z, sc = p.get("seat_z", 0.9), p.get("scale", 1.0)
    seat = {"seat_count": 1, "family_types": ["qol_larva"], "seats": [{"position": [0, round(0.55 * sc, 3), round(seat_z * sc, 3)], "min_rider_count": 0, "max_rider_count": 1}]}
    c = {
        "minecraft:type_family": {"family": p["family"]},
        "minecraft:health": {"value": p["health"], "max": p["health"]},
        "minecraft:collision_box": {"width": p["box"][0], "height": p["box"][1]},
        "minecraft:movement": {"value": p["speed"]},
        "minecraft:nameable": {},
        "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True, "breathes_water": False},
        "minecraft:physics": {},
        "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True},
        "minecraft:jump.static": {},
        "minecraft:movement.basic": {},
        "minecraft:conditional_bandwidth_optimization": {},
        "minecraft:behavior.float": {"priority": 0},
        "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.8 if p["kind"] == "ant" else 0.4},
    }
    groups, events = {}, {}
    if p["kind"] == "probe":   # harmless copy of the worker for in-game A/B tests: strolls, can carry a larva, never attacks
        c["minecraft:navigation.walk"] = {"can_path_over_water": False, "avoid_damage_blocks": True}
        c["minecraft:rideable"] = seat
    elif p["kind"] == "queen":   # never walks; she shares the `qol:anger` event so a sweep over the ant family can not fail on her
        c["minecraft:movement"] = {"value": 0}
        c.pop("minecraft:behavior.random_stroll", None)
        c["minecraft:knockback_resistance"] = {"value": 1.0}
        c["minecraft:persistent"] = {}
        c["minecraft:behavior.look_at_player"] = {"priority": 7, "look_distance": 12, "probability": 0.02}
        groups["qol:angry"] = {}
        events["qol:anger"] = {"add": {"component_groups": ["qol:angry"]}}
    elif p["kind"] == "ant":
        c.update({
            "minecraft:attack": {"damage": p["damage"]},
            "minecraft:can_climb": {},
            "minecraft:navigation.climb": {"can_path_over_water": False, "can_pass_doors": False, "can_break_doors": False, "avoid_damage_blocks": True},
            "minecraft:behavior.hurt_by_target": {"priority": 1},
            # basic aggro: players WITHOUT the pheromone tag
            "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": False, "within_radius": 24, "reselect_targets": True, "entity_types": [
                {"filters": {"all_of": [{"test": "is_family", "subject": "other", "value": "player"}, {"test": "has_tag", "subject": "other", "operator": "!=", "value": "qol_pheromone"}]}, "max_dist": 24}]},
            "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.1, "track_target": True},
            "minecraft:behavior.random_look_around": {"priority": 8},
        })
        if p["carry"]:   # the worker carries a larva in its mouth (a seat at the head; the sign of z is checked in game)
            c["minecraft:rideable"] = seat
        # once angry (`qol:anger`, sent by scripts) an ant is hostile to EVERY player until it dies
        groups["qol:angry"] = {"minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": False, "within_radius": 32, "reselect_targets": True,
                               "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 32}]}}
        events["qol:anger"] = {"add": {"component_groups": ["qol:angry"]}}
    if p["kind"] == "alien" and not p.get("laser"):   # 2.6.0: melee alien (dome / cat): chases players and bites
        c["minecraft:navigation.walk"] = {"can_path_over_water": False, "avoid_damage_blocks": True, "can_pass_doors": True}
        c["minecraft:behavior.random_stroll"] = {"priority": 7, "speed_multiplier": 0.8}
        c.update({
            "minecraft:attack": {"damage": p["damage"]},
            "minecraft:behavior.hurt_by_target": {"priority": 1},
            "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "within_radius": 20, "reselect_targets": True,
                "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 20}]},
            "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.2, "track_target": True},
            "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 10, "probability": 0.02},
            "minecraft:behavior.random_look_around": {"priority": 9},
            "minecraft:loot": {"table": "loot_tables/entities/empty.json"},
        })
    if p["kind"] == "alien" and p.get("laser"):   # hostile to players, keeps its distance and fires lasers (minecraft:shooter + ranged_attack, like a skeleton)
        c["minecraft:navigation.walk"] = {"can_path_over_water": False, "avoid_damage_blocks": True, "can_pass_doors": True}
        c["minecraft:behavior.random_stroll"] = {"priority": 7, "speed_multiplier": 0.8}
        c.update({
            "minecraft:shooter": {"def": p["laser"]},
            "minecraft:behavior.hurt_by_target": {"priority": 1},
            "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "within_radius": 20, "reselect_targets": True,
                "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 20}]},
            "minecraft:behavior.ranged_attack": {"priority": 3, "speed_multiplier": 1.0, "attack_interval_min": 0.4, "attack_interval_max": 0.8, "attack_radius": 16},
            "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 10, "probability": 0.02},
            "minecraft:behavior.random_look_around": {"priority": 9},
        })
        if p.get("jam"):   # the gun jams (scripts/lasers.js triggers `qol:jam` on 1% of the shots): red, beeping, then he blows up
            groups["qol:jammed"] = {"minecraft:mark_variant": {"value": 1}, "minecraft:explode": {"fuse_length": 2.0, "fuse_lit": True, "power": 1.2, "max_resistance": 3, "causes_fire": False, "breaks_blocks": False, "fire_affected_by_griefing": False, "destroy_affected_by_griefing": False}}
            events["qol:jam"] = {"add": {"component_groups": ["qol:jammed"]}}
        c["minecraft:loot"] = {"table": "loot_tables/entities/alien_gun.json" if p.get("jam") else "loot_tables/entities/empty.json"}
    if p["kind"] == "alien":
        alien_social(c, groups, events, p)
    if p["kind"] == "lurker":   # 2.6.0: hostile giant. Its hit does `damage` and scripts/lurkers.js launches the victim like an iron golem does (big knockback, NO feather falling)
        c.pop("minecraft:behavior.float", None)
        c["minecraft:behavior.random_stroll"] = {"priority": 6, "speed_multiplier": 0.6}
        c["minecraft:navigation.walk"] = {"can_path_over_water": False, "avoid_damage_blocks": True}
        c["minecraft:knockback_resistance"] = {"value": 1.0}
        c.update({
            "minecraft:attack": {"damage": p["damage"]},
            "minecraft:behavior.hurt_by_target": {"priority": 1},
            "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": False, "within_radius": 18, "reselect_targets": True,
                "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 18}]},
            "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.0, "track_target": True},
            "minecraft:behavior.look_at_player": {"priority": 7, "look_distance": 12, "probability": 0.02},
            "minecraft:behavior.random_look_around": {"priority": 8},
            "minecraft:loot": {"table": "loot_tables/entities/empty.json"},
            "minecraft:despawn": {"despawn_from_distance": {}},
        })
        if p.get("fly"):   # the devil's horse: hovers like a bee (components copied from Mojang's bee.json sample), wanders around, dives at players
            for k in ("minecraft:movement.basic", "minecraft:jump.static", "minecraft:navigation.walk", "minecraft:behavior.random_stroll"): c.pop(k, None)
            c.update({"minecraft:movement.hover": {}, "minecraft:can_fly": {}, "minecraft:flying_speed": {"value": 0.2},
                      "minecraft:jump.static": {},
                      "minecraft:navigation.hover": {"can_path_over_water": True, "can_sink": False, "can_pass_doors": False, "can_path_from_air": True, "avoid_water": False, "avoid_damage_blocks": True, "avoid_sun": False},
                      "minecraft:behavior.random_hover": {"priority": 6, "xz_dist": 10, "y_dist": 4, "y_offset": 0, "interval": 1, "hover_height": [1.5, 5]},
                      "minecraft:behavior.float": {"priority": 19}})
    if p["kind"] == "kangaroo":   # tame with a carrot; sits, follows; a tamed one does not wander off
        c.pop("minecraft:behavior.random_stroll", None)
        c.update({"minecraft:navigation.walk": {"can_path_over_water": False, "avoid_damage_blocks": True}, "minecraft:leashable": {},
                  "minecraft:behavior.look_at_player": {"priority": 7, "look_distance": 8, "probability": 0.02}, "minecraft:behavior.random_look_around": {"priority": 8}})
        groups["qol:wild"] = {"minecraft:tameable": {"probability": 0.5, "tame_items": ["minecraft:carrot"], "tame_event": {"event": "qol:tamed", "target": "self"}},
                              "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.8},
                              "minecraft:behavior.tempt": {"priority": 4, "speed_multiplier": 1.0, "items": ["minecraft:carrot"]},
                              "minecraft:behavior.panic": {"priority": 1, "speed_multiplier": 1.4}}
        groups["qol:tamed"] = {"minecraft:is_tamed": {}, "minecraft:persistent": {}, "minecraft:sittable": {}, "minecraft:behavior.stay_while_sitting": {"priority": 2},
                               "minecraft:behavior.follow_owner": {"priority": 3, "speed_multiplier": 1.3, "start_distance": 6, "stop_distance": 3, "can_teleport": True}}
        events.update({"minecraft:entity_spawned": {"add": {"component_groups": ["qol:wild"]}}, "qol:tamed": {"remove": {"component_groups": ["qol:wild"]}, "add": {"component_groups": ["qol:tamed"]}}})
    if p["kind"] == "larva":
        c["minecraft:navigation.walk"] = {"can_path_over_water": False, "avoid_damage_blocks": True}
        c["minecraft:loot"] = {"table": "loot_tables/entities/ant_larva.json"}
    if p["kind"] == "ant":
        c["minecraft:loot"] = {"table": "loot_tables/entities/empty.json"}
    ent = {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": ident, "is_spawnable": True, "is_summonable": True, "is_experimental": False}, "components": c}}
    if groups: ent["minecraft:entity"]["component_groups"] = groups
    if events: ent["minecraft:entity"]["events"] = events
    return ent

def fix_sideways_legs(spec):
    """A leg that lies along x (a 16 x 1 x 1 cube out of the side of the body) must sweep about Y, like a real insect leg. Mob Forge's leg preset rotates
    it about X, which only spins the thin leg around its own length: nothing moves. Rewrites those walk keyframes as a tripod gait (front-left, middle-right
    and back-left legs move together, the other three opposite): the Y sign = phase x side, because the same Y rotation moves a +x leg and a -x leg in opposite
    fore/aft directions. Returns the legs it changed."""
    g = spec["files"]["geometry"]["minecraft:geometry"][0]; walk = None
    for k, a in spec["files"]["animation"]["animations"].items():
        if k.endswith(".walk"): walk = a
    if not walk: return []
    legs = []
    for b in g["bones"]:
        c = b["cubes"][0] if b["cubes"] else None
        if c and b["name"].startswith("leg") and c["size"][0] >= 8 * max(c["size"][1], c["size"][2]) and b["name"] in walk["bones"]:
            legs.append((b["name"], 1 if c["origin"][0] + c["size"][0] / 2 > 0 else -1, c["origin"][2] + c["size"][2] / 2))
    changed = []
    for side in (1, -1):
        row = sorted([l for l in legs if l[1] == side], key=lambda l: l[2])           # front (-z) to back (+z)
        for i, (name, _, _) in enumerate(row):
            phase = 1 if (i + (0 if side > 0 else 1)) % 2 == 0 else -1
            kf = {}
            for n in range(9):
                t = n / 8; import math
                kf[f"{t:g}" if t not in (0.0, 1.0) else f"{t:.1f}"] = [0, round(28 * phase * side * math.sin(2 * math.pi * t), 4), 0]
            walk["bones"][name] = {"rotation": kf}; changed.append(name)
    return changed

def ground_model(spec):
    """Shift the geometry down so its lowest cube sits at y = 0 (a model that floats above its own feet would float above its hitbox). Returns the shift."""
    g = spec["files"]["geometry"]["minecraft:geometry"][0]
    lo = min(c["origin"][1] for b in g["bones"] for c in b["cubes"]); dy = -lo
    if not dy: return 0
    for b in g["bones"]:
        b["pivot"] = [b["pivot"][0], b["pivot"][1] + dy, b["pivot"][2]]
        for c in b["cubes"]: c["origin"] = [c["origin"][0], c["origin"][1] + dy, c["origin"][2]]
    for b in spec["model"]["bones"]:
        b["pivot"] = [b["pivot"][0], b["pivot"][1] + dy, b["pivot"][2]]
        for c in b["cubes"]: c["o"] = [c["o"][0], c["o"][1] + dy, c["o"][2]]
    return dy

def center_model(spec):
    """Shift the whole geometry (cube origins and bone pivots) so its x / z extents are centred on the entity origin: the game puts the model at the
    entity's position, so an off-centre model would sit beside its own hitbox. Returns the shift."""
    g = spec["files"]["geometry"]["minecraft:geometry"][0]
    xs = [v for b in g["bones"] for c in b["cubes"] for v in (c["origin"][0], c["origin"][0] + c["size"][0])]
    zs = [v for b in g["bones"] for c in b["cubes"] for v in (c["origin"][2], c["origin"][2] + c["size"][2])]
    dx, dz = -round((min(xs) + max(xs)) / 2), -round((min(zs) + max(zs)) / 2)
    for b in g["bones"]:
        b["pivot"] = [b["pivot"][0] + dx, b["pivot"][1], b["pivot"][2] + dz]
        for c in b["cubes"]: c["origin"] = [c["origin"][0] + dx, c["origin"][1], c["origin"][2] + dz]
    for b in spec["model"]["bones"]:
        b["pivot"] = [b["pivot"][0] + dx, b["pivot"][1], b["pivot"][2] + dz]
        for c in b["cubes"]: c["o"] = [c["o"][0] + dx, c["o"][1], c["o"][2] + dz]
    return dx, dz

def convert(path):
    convert_spec(json.load(open(path)))

def convert_spec(spec):
    name = spec["name"]; f = spec["files"]
    assert spec["format"] == "mobspec1", spec["format"]
    prof = PROFILES[name]
    if prof.get("center"): print("  recentred by", center_model(spec), "(x, z units)")
    if prof.get("ground"): print("  grounded by", ground_model(spec), "px")
    legs = fix_sideways_legs(spec)
    if legs: print("  legs now sweep about Y (tripod gait):", ", ".join(legs))
    png = base64.b64decode(spec["texture"]["png"].split(",", 1)[1])
    if prof["kind"] == "alien": png = tamed_look(name, f["geometry"], png)
    write(os.path.join(RP, "models", "entity", f"{name}.geo.json"), f["geometry"])
    write(os.path.join(RP, "animations", f"{name}.animation.json"), f["animation"])
    ce = f["client_entity"]
    if prof.get("always_animate"):   # a flier flaps even when it hovers on the spot
        for a in ce["minecraft:client_entity"]["description"].get("scripts", {}).get("animate", []):
            if isinstance(a, dict) and "walk" in a: a["walk"] = "1.0"
    if prof.get("scale", 1.0) != 1.0: ce["minecraft:client_entity"]["description"].setdefault("scripts", {})["scale"] = str(prof["scale"])
    if prof["kind"] == "alien":   # own render controller: the `tamed` bone only on a pet; 2.11.0: a jammed gun alien flashes red (mark_variant 1)
        ctl = f"controller.render.qol_{name}"
        ce["minecraft:client_entity"]["description"]["render_controllers"] = [ctl]
        rc = {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"], "part_visibility": [{"*": True}, {"tamed": "query.is_tamed"}]}
        if prof.get("jam"): rc["overlay_color"] = {"r": "1.0", "g": "0.0", "b": "0.0", "a": "query.mark_variant == 1 ? (math.mod(math.floor(query.life_time * 8), 2) == 1 ? 0.9 : 0.35) : 0.0"}
        write(os.path.join(RP, "render_controllers", f"qol_{name}.json"), {"format_version": "1.10.0", "render_controllers": {ctl: rc}})
    if prof["kind"] == "alien": alien_poses(name, ce)
    if prof["kind"] == "kangaroo":   # idle / sit animations come in the mobspec; a spawn egg
        d = ce["minecraft:client_entity"]["description"]
        d["animations"].update({k: f"animation.qol_{name}.{k}" for k in ("idle", "sit")})
        d["scripts"]["animate"] = [{"walk": "query.modified_move_speed > 0.01 && !query.is_sitting"}, {"idle": "query.modified_move_speed <= 0.01 && !query.is_sitting"}, {"sit": "query.is_sitting"}]
        d["spawn_egg"] = {"base_color": "#b06034", "overlay_color": "#e2be96"}
    write(os.path.join(RP, "entity", f"{name}.entity.json"), ce)
    write(os.path.join(RP, "textures", "entity", f"qol_{name}.png"), png, binary=True)
    write(os.path.join(HERE, "entities", f"{name}.json"), bp_entity(name, prof))
    print("imported", name)

def negate_rotations(spec):
    """Every bone rest rotation and every animation rotation keyframe negated (the A/B test for Mob Forge's rotation sign)."""
    for b in spec["files"]["geometry"]["minecraft:geometry"][0]["bones"]:
        if "rotation" in b: b["rotation"] = [-v for v in b["rotation"]]
    for a in spec["files"]["animation"]["animations"].values():
        for bone in a.get("bones", {}).values():
            rot = bone.get("rotation")
            if isinstance(rot, dict):
                for t in rot: rot[t] = [-v if isinstance(v, (int, float)) else v for v in rot[t]]
            elif isinstance(rot, list): bone["rotation"] = [-v if isinstance(v, (int, float)) else v for v in rot]

def rename(o, old, new):
    if isinstance(o, dict): return {rename(a, old, new): rename(b, old, new) for a, b in o.items()}
    if isinstance(o, list): return [rename(x, old, new) for x in o]
    if isinstance(o, str): return o.replace(old, new)
    return o

def probes(worker_path):
    """qol:ant_probe_a (as exported), _b (rotations negated), _c (as exported, carry seat at -0.9): harmless workers to compare in game."""
    base = json.load(open(worker_path))
    for tag, neg, seat in (("a", False, 0.9), ("b", True, 0.9), ("c", False, -0.9)):
        spec = json.loads(json.dumps(base)); spec["files"] = rename(spec["files"], "worker_ant", f"ant_probe_{tag}"); spec["name"] = f"ant_probe_{tag}"
        if neg: negate_rotations(spec)
        PROFILES[spec["name"]] = dict(kind="probe", family=["qol_probe", "arthropod"], health=8, damage=0, speed=0.2, box=(0.5, 0.6), carry=True, scale=0.5, seat_z=seat)
        convert_spec(spec)

if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--probes": probes(args[1])
    else:
        for p in args: convert(p)
