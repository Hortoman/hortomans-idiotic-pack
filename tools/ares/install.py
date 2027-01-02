"""Puts Ares into the pack: his drawn bodies (models/game/hull and naked, written by moves.py) and the moves of fight.py, through tools/boss/pack_boss.py. Never edit what it writes; draw again and run this again.
    python3 install.py            everything      python3 install.py 2:butt,ram 3:frenzy      only these moves drawn again, the rest from ~/.cache/ares (the first full run makes it)
Bodies: 1 War Engine Ares and 2 (the same animal with its mouth open, clips `o_`) are ONE entity, qol:ares_1, and the render controller hides the one or the other state of his jaw pistons (blown.py); 3 the Forgotten Abomination, naked. The doll (bone prey) stays out of the pack."""
import json, re, shutil, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / "ik"), str(HERE.parent / "boss")]
import numpy as np
import gaits, fight, grab, chains, exo, blown, naked, bedrock
from pack_boss import pack_boss, backwards, BP, RP, save
NAMES = {"1": "War Engine Ares", "3": "Forgotten Abomination"}; HEALTH = {"1": 2130, "3": 1030}; FOLDER = {"1": "engine", "3": "abomination"}; SRC = {"1": "hull", "2": "hull", "3": "naked"}
# His word, 2027-01-01, 11:04: phases 1 and 2 share one health bar, and the opening of the mouth is only something that happens on the way. So they are ONE entity now: every blow is there twice, shut and open (`o_`), the gaits once with a layer for the loose jaw (`open_`), and the property qol:dress says which pistons are to be seen
GAITS = ("walk", "trot", "run", "turn_r", "turn_l")
SIZE = 2.0          # his word, 2027-01-01, 10:33: "needs to be like twice as big". The drawings stay as they are; here everything the script knows of them grows, and the game draws the model twice as large
SLOW = lambda k: 1.3 if k.rstrip("+-") in (*GAITS, "idle") else 1.0 if k in ("rub", "sink", "breach", "die", "split", "husk", "hang", "cut", "skid", "pant", "chew", "bolt", "roar") else 1.35 if k == "leap" else 1.55 if k == "drop" else 1.1 if k == "stomp" else 1.15          # twice as long is 1.41 times as slow in nature; a little less, or the fight falls asleep
CACHE = Path.home() / ".cache/ares"; N = fight.LIMBS
def bodies():
    """only the skeletons are needed here, with every bone the model has"""
    return {"hull": exo.hull()[0], "naked": naked.build()[0]}
def first(v): return list(v.values())[0] if isinstance(v, dict) else v
def one(S, b, only=None):
    """-> clips, joints, moves of one body"""
    f = CACHE / f"{b}.json"
    if only is not None and not only: q = json.loads(f.read_text()); return q["clips"], q["joints"], q["mv"]
    M = fight.all_(S, int(b)); only = only and [*only, *[k + w for k in only for w in "+-" if k + w in M]]; know = {k: v[3] for k, v in M.items()}; M = {k: v[:3] for k, v in M.items() if not only or k in only or k == "idle"}; M = {**chains.hang(S, {k: v for k, v in M.items() if k[-1] not in "+-"}, 1.3 if b == "3" else 4.2), **{k: v for k, v in M.items() if k[-1] in "+-"}}; clips, joints, mv = {}, {}, {}
    if "prey" in S.names(): grab.carry(S, M)
    for k, (F, sec, loop) in M.items():
        x = know[k]; sec = len(F) / 20 if loop else sec; old = sec; sec = round(sec * 20 * SLOW(k)) / 20 if sec > .2 else sec; r_ = sec / old; at = lambda t: int(round(t * r_)); clips[k] = bedrock.animation(S, F, sec, loop, tol=(.35, .05)); clips[k]["bones"].pop("prey", None); J = np.array([fight.points(S, P) for P in F]) * SIZE; n = round(sec * 20)
        if len(F) != n + (0 if loop else 1): i = np.arange(n) * len(F) / n if loop else np.arange(n + 1) * (len(F) - 1) / n; a = np.floor(i).astype(int) % len(F); w = (i % 1)[:, None, None]; J = J[a] * (1 - w) + J[(a + 1) % len(F)] * w          # drawn slower or faster than it is played
        joints[k] = np.round(J, 3).tolist(); m = dict(seconds=round(sec, 4), loop=loop)
        if x.get("strikes"): m["strikes"] = [dict(a=at(p), b=at(q), limb=l, power=w) for p, q, l, w in x["strikes"]]
        if x.get("events"): m["events"] = [dict(frame=at(t), what=w) for t, w in x["events"]]
        if x.get("road"): R_ = np.interp(np.arange(n + 1) / r_, np.arange(len(x["road"])), x["road"]) * SIZE; m["road"] = [round(-float(v), 3) for v in R_]
        for w in ("blocks_a_second", "open", "links", "tells", "behind", "turns", "lean"):
            if x.get(w): m[w] = [at(t) for t in x[w]] if w in ("open", "links", "tells") else round(x[w] * SIZE / r_, 3) if w == "blocks_a_second" else round(x[w] / r_, 3) if w in ("turns", "lean") else x[w]
        if x.get("hold"):
            H = J[:, 21] - (0, .95, 0); mouth = (J[:, 5] + J[:, 6] + J[:, 7]) / 3 - (0, .8, 0)
            if x["hold"] == "chew": w = np.clip((np.arange(len(J)) / r_ - x["reel"]) / 3, 0, 1)[:, None]; H = (J[:, 20] - (0, .9, 0)) * (1 - w) + mouth * w          # first on the tongue, then between the jaws
            if k == "devour":
                for i in range(len(H)): w = float(np.clip((i / r_ - 37) / 4, 0, 1)); H[i] = H[i] * (1 - w) + mouth[i] * w
            H[:, 1] = np.maximum(.02, H[:, 1]); m["held"] = np.round(H, 2).tolist()
        mv[k] = m
    for k in [k[:-1] for k in clips if k.endswith("+")]:          # the layers that lie over the gaits: into the bend, and his weight when he starts and stops
        p, m = clips.pop(k + "+"), clips.pop(k + "-"); [d.pop(k + w, None) for d in (joints, mv) for w in "+-"]; flat = k in ("surge", "gaze"); clips[k if flat else f"lean_{k}"] = gaits.layer(p, m, clips.get(k) or {"bones": {}} if not flat else {**p, "bones": {b_: {c: [(x + y) / 2 for x, y in zip(first(v), first(m["bones"][b_][c]))] for c, v in q_.items() if c in m["bones"].get(b_, {})} for b_, q_ in p["bones"].items()}})
    if only: q = json.loads(f.read_text()); keep = lambda A, B: {**A, **{k: v for k, v in B.items() if k in only or k.removeprefix("lean_") in only}}; clips, joints, mv = keep(q["clips"], clips), keep(q["joints"], joints), keep(q["mv"], mv)
    clips = json.loads(json.dumps(clips)); CACHE.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(clips=clips, joints=joints, mv=mv))); return clips, joints, mv
def reach(J, x):
    """for every blow: how near and how far, in blocks before him, its limb meets somebody who stands straight ahead, and how far he has gone himself by then (boss_kit.js, S.late: the feet carry the blow after you)"""
    L = {k: json.loads(v) for k, v in re.findall(r"(\w+): (\[\[.*?\]\])", (HERE.parents[1] / "QoL_BP/scripts/ares.js").read_text().split("export const LIMB = ")[1].split("\n")[0])}; out = []
    for s in x["strikes"]:
        near, far = 99, 0
        for i in range(s["a"], min(len(J), s["b"] + 1)):
            for a, b, r in L[s["limb"]]:
                p, q = np.array(J[i][a]), np.array(J[i][b])
                for u in np.linspace(0, 1, 7):
                    c = p + (q - p) * u
                    if abs(c[0]) < 1.1 + r and c[1] < 2.6 + r and c[2] < 0: near, far = min(near, -c[2] - r), max(far, -c[2] + r)
        rd = x.get("road") or [0] * 999; out.append([round(max(0, near), 1), round(far, 1), round(-rd[min(len(rd) - 1, s["a"])], 1)] if far else [0, 0, 0])
    return out
def twice(c):
    """the whole difference, not half of it"""
    f = lambda v: {t: [round(2 * x, 2) for x in q] for t, q in v.items()} if isinstance(v, dict) else [round(2 * x, 2) for x in v]; return {**c, "bones": {b: {k: f(v) for k, v in q.items()} for b, q in c["bones"].items()}}
YOUNG = 1.0                   # the newborn: half of him, so that it fits inside him. Grown it has his scale, SIZE, and with it exactly his measures: the same skull, the same trunk (his word, 2027-01-01, 21:00)
def bird(out):
    """body 4, the Black Phoenix (phoenix.py). It never fights, so it is no boss for pack_boss; phoenix.js leads it"""
    import phoenix; S = phoenix.bones_(); M = phoenix.all_(S); n = "ares_phoenix"; d = out / "phoenix"; d.mkdir(parents=True); src = HERE / "models/game/species"; clips, J, mv = {}, {}, {}
    for k, (F, sec, loop, x) in M.items():
        clips[f"animation.{n}.{k}"] = bedrock.animation(S, F, sec, loop, tol=(.4, .06)); J[k] = np.round(np.array([phoenix.points(S, P) for P in F]) * YOUNG, 3).tolist(); mv[k] = dict(seconds=round(len(F) / 20 if loop else (len(F) - 1) / 20, 4), loop=loop, events=[dict(frame=t, what=w) for t, w in x["events"]])
    a, b = (bedrock.animation(S, phoenix.gaze(S, v), .2, True, tol=(.01, .01)) for v in (60., -60.)); clips[f"animation.{n}.gaze"] = gaits.layer(a, b, {**a, "bones": {k_: {c: [(x + y) / 2 for x, y in zip(first(v), first(b["bones"][k_][c]))] for c, v in q.items() if c in b["bones"].get(k_, {})} for k_, q in a["bones"].items()}})
    GAZE[0] = {**clips[f"animation.{n}.gaze"], "loop": True}
    g = json.loads((src / "ares_species.geo.json").read_text()); g["minecraft:geometry"][0]["description"].update(visible_bounds_width=24, visible_bounds_height=18, visible_bounds_offset=[0, 4, 0]); miss = {x for c in clips.values() for x in c["bones"]} - {e["name"] for e in g["minecraft:geometry"][0]["bones"]}; assert not miss, miss
    (d / f"{n}.geo.json").write_text(json.dumps(g)); (d / f"{n}.animation.json").write_text(json.dumps(dict(format_version="1.8.0", animations=clips))); shutil.copy(src / "ares_species.png", d / f"qol_{n}_a.png"); (d / f"{n}.joints.json").write_text(json.dumps(J)); (d / f"{n}.moves.json").write_text(json.dumps(mv)); print("4", len(mv), "moves", flush=True)
def wall(out):
    """body 5: the three chains from his stumps to the walls (wall_chains.py)"""
    n = "ares_wall_chains"; src = HERE / "models/game/wall_chains"; d = out / "wall_chains"; d.mkdir(parents=True); g = json.loads((src / f"{n}.geo.json").read_text()); g["minecraft:geometry"][0]["description"].update(visible_bounds_width=92, visible_bounds_height=98, visible_bounds_offset=[0, 46, 0]); (d / f"{n}.geo.json").write_text(json.dumps(g)); a = json.loads((src / f"{n}.animation.json").read_text()); (d / f"{n}.animation.json").write_text(json.dumps(a)); shutil.copy(src / f"{n}.png", d / f"qol_{n}_a.png")
    (d / f"{n}.moves.json").write_text(json.dumps({k.split(".")[-1]: dict(seconds=v["animation_length"], loop=k.endswith("idle")) for k, v in a["animations"].items()}))
def grown():
    """two sizes of one bird (qol:grown), and a head that looks where the script says (qol:look, twentieths of 60 degrees)"""
    for who in ("engine", "abomination"):
     p = BP / f"entities/ares_{who}.json"; d = json.loads(p.read_text()); m = d["minecraft:entity"]; bar = m["components"].pop("minecraft:boss"); m["component_groups"] = {"qol:bar": {"minecraft:boss": bar}}; m["events"]["minecraft:entity_spawned"] = {"add": {"component_groups": ["qol:bar"]}}; m["events"]["qol:dead"] = {"remove": {"component_groups": ["qol:bar"]}}; save(p, d)          # the carcass has no health bar, and under the lava he shows none: you think you have won
    p = RP / "entity/ares_wall_chains.entity.json"; d = json.loads(p.read_text()); d["minecraft:client_entity"]["description"]["scripts"]["scale"] = "1.0"; save(p, d)          # drawn in units of the game
    n = "ares_phoenix"; p = BP / f"entities/{n}.json"; d = json.loads(p.read_text()); q = d["minecraft:entity"]["description"]["properties"]; q["qol:grown"] = {"type": "bool", "default": False, "client_sync": True}; q["qol:look"] = {"type": "int", "range": [-20, 20], "default": 0, "client_sync": True}; d["minecraft:entity"]["component_groups"] = {"qol:big": {"minecraft:collision_box": {"width": 4.6, "height": 3.6}}}; d["minecraft:entity"]["events"]["qol:grow"] = {"add": {"component_groups": ["qol:big"]}, "set_property": {"qol:grown": True}}; d["minecraft:entity"]["components"]["minecraft:type_family"]["family"].append("qol_phoenix"); save(p, d)
    p = RP / f"entity/{n}.entity.json"; d = json.loads(p.read_text()); e = d["minecraft:client_entity"]["description"]; e["scripts"]["scale"] = f"query.property('qol:grown') ? {SIZE} : {YOUNG}"; e["animations"]["gaze"] = f"animation.qol_{n}.gaze"; e["scripts"]["animate"].append({"gaze": "query.property('qol:look') / 20"}); save(p, d)
    p = RP / f"animations/{n}.animation.json"; a = json.loads(p.read_text()); a["animations"][f"animation.qol_{n}.gaze"] = GAZE[0]; save(p, a)
GAZE = [None]
def ridden():
    """the same bird with a saddle: qol:black_phoenix, grown (the owner, 22:24). Body, paint and clips are those of body 4; here are its own clips for the neck, what leans it, which clip when, and the animal itself. What it does in the air and with its beak: scripts/phoenix_ride.js"""
    import phoenix; S = phoenix.bones_(); N = "ares_phoenix"; A_ = "animation.qol_ares_phoenix."; p = RP / f"animations/{N}.animation.json"; a = json.loads(p.read_text()); A = a["animations"]; neck = ("neck", "head", "jaw", "tongue")
    for k, (F, sec, loop) in phoenix.maw(S).items(): c = bedrock.animation(S, F, sec, loop, tol=(.3, .06)); A[A_ + k] = {**c, "loop": loop, "bones": {b: v for b, v in c["bones"].items() if b.startswith(neck)}}
    A[A_ + "lean"] = {"loop": True, "animation_length": 1.0, "bones": {"root": {"rotation": ["-variable.climb", 0, "variable.bank"]}}}
    big = f"({phoenix.TINY} + {SIZE - phoenix.TINY} * (1 - variable.young))"          # how large it is drawn at its age
    for k, go in (("stalk", 50 / 16 / 1.2), ("run", 112 / 16 / .7), ("patter", 17 / .55 / 16 / .45)): A[f"{A_}ride_{k}"] = {**A[A_ + k], "anim_time_update": f"query.anim_time + query.delta_time * math.clamp(query.ground_speed / ({go:.2f} * {big}), 0.45, 2.2)"}
    grow = lambda v: [f"1 + variable.young * {x - 1:.2f}" for x in (v if isinstance(v, tuple) else (v,) * 3)]; A[A_ + "young"] = {"loop": True, "animation_length": 1.0, "bones": {b: {"scale": grow(v)} for b, v in phoenix.CHICK.items()}}
    save(p, a); p = RP / f"models/entity/{N}.geo.json"; g = json.loads(p.read_text()); next(b for b in g["minecraft:geometry"][0]["bones"] if b["name"] == "root")["pivot"] = [float(v) for v in phoenix.SADDLE]; save(p, g)          # it leans round the saddle; no other clip turns this bone
    here = lambda k: f"query.property('qol:{k}')"; wings, beat = here("wings"), here("beat"); to = lambda **q: [{k: v} for k, v in q.items()]; st = {
        "foot": {"animations": [{"peep": "variable.chick * (1 - variable.go)"}, {"patter": "variable.chick * variable.go"}, {"hope": "(1 - variable.chick) * (1 - variable.go)"}, {"walk": "(1 - variable.chick) * variable.go * (1 - variable.haste)"}, {"run": "(1 - variable.chick) * variable.go * variable.haste"}], "transitions": to(beat=f"{wings} && {beat} == 1", soar=wings)},
        "soar": {"animations": ["lean", {"soar": "1 - variable.dive"}, {"stoop": "variable.dive"}], "transitions": to(foot=f"!{wings}", beat=f"{beat} == 1")}, "beat": {"animations": ["lean", "beats"], "transitions": to(foot=f"!{wings}", soar=f"{beat} == 0")}}
    for v in st.values(): v.update(blend_transition=.2, blend_via_shortest_path=True)
    st["beat"]["blend_transition"] = .55          # out of a beat the wings settle; from beat to beat nothing blends, it is one clip
    save(RP / "animation_controllers/black_phoenix.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": {"controller.animation.qol_black_phoenix": {"initial_state": "foot", "states": st}}}); ease = lambda k, src, r: f"variable.{k} = math.lerp(variable.{k}, {src}, math.min(1, query.delta_time * {r}));"
    save(RP / "entity/black_phoenix.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:black_phoenix", "spawn_egg": {"base_color": "#14121a", "overlay_color": "#b4301c"}, "materials": {"default": "entity_alphatest"}, "textures": {"a": "textures/entity/ares/ares_phoenix_a"}, "geometry": {"default": "geometry.qol_ares_phoenix"}, "animations": {"peep": A_ + "peep", "patter": A_ + "ride_patter", "young": A_ + "young", "bite": A_ + "bite", "hope": A_ + "hope", "walk": A_ + "ride_stalk", "run": A_ + "ride_run", "soar": A_ + "soar", "stoop": A_ + "stoop", "beats": A_ + "beats", "reach": A_ + "reach", "grip": A_ + "grip", "lean": A_ + "lean", "ride": "controller.animation.qol_black_phoenix"},
        "scripts": {"scale": big, "initialize": [*[f"variable.{k} = 0;" for k in ("bank", "climb", "dive", "go", "haste", "gape", "chick")], f"variable.young = 1 - {here('age')} / 100;"], "pre_animation": [ease("young", f"1 - {here('age')} / 100", 1), "variable.chick = math.clamp((variable.young - 0.35) / 0.25, 0, 1);", ease("bank", here("bank"), 7), ease("climb", here("climb"), 7), ease("dive", here("dive") + " / 100", 4), ease("go", "math.clamp(query.ground_speed / 2, 0, 1)", 8), ease("haste", "math.clamp((query.ground_speed - 5) / 4, 0, 1)", 5), ease("gape", f"({here('maw')} > 0)", 12)], "animate": ["young", "ride", {"bite": "variable.attack_time > 0"}, {"reach": f"variable.gape * ({here('maw')} < 2)"}, {"grip": f"variable.gape * ({here('maw')} == 2)"}], "should_update_bones_and_effects_offscreen": "1.0"}, "render_controllers": ["controller.render.qol_ares_phoenix"]}}})
    num = lambda a, b: {"type": "int", "range": [a, b], "default": 0, "client_sync": True}; flag = {"type": "bool", "default": False, "client_sync": True}; sw = lambda on, off, **q: {"sequence": [{"remove": {"component_groups": [off]}}, {"add": {"component_groups": [on]}}, *([{"set_property": q_}] if (q_ := {f"qol:{k}": v for k, v in q.items()}) else [])]}
    save(BP / "entities/black_phoenix.json", {"format_version": "1.26.0", "minecraft:entity": {"description": {"identifier": "qol:black_phoenix", "is_spawnable": True, "is_summonable": True, "properties": {"qol:wings": flag, "qol:waiting": flag, "qol:strike": flag, "qol:age": {**num(0, 100), "default": 100}, "qol:stage": {"type": "int", "range": [0, 2], "default": 2, "client_sync": False}, "qol:beat": num(0, 1), "qol:maw": num(0, 2), "qol:bank": num(-50, 50), "qol:climb": num(-65, 65), "qol:dive": num(0, 100), "qol:coat": num(0, 1)}},
        "components": {"minecraft:type_family": {"family": ["qol_phoenix", "mob", "qol_mount"]}, "minecraft:health": {"value": 260, "max": 260}, "minecraft:collision_box": {"width": 2.6, "height": 3.4}, "minecraft:physics": {}, "minecraft:nameable": {}, "minecraft:persistent": {}, "minecraft:fire_immune": {}, "minecraft:knockback_resistance": {"value": 0.9}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": True}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True}, "minecraft:navigation.walk": {"can_path_over_water": False, "avoid_damage_blocks": True}, "minecraft:movement.basic": {"max_turn": 90}, "minecraft:jump.static": {}, "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 0.5625}, "minecraft:conditional_bandwidth_optimization": {"default_values": {"max_optimized_distance": 80.0, "max_dropped_ticks": 0, "use_motion_prediction_hints": True}}, "minecraft:loot": {"table": "loot_tables/entities/empty.json"}, "minecraft:attack": {"damage": 28}, "minecraft:damage_sensor": {"triggers": [{"cause": c, "deals_damage": "no"} for c in ("fall", "fly_into_wall", "suffocation")]}, "minecraft:tameable": {"probability": 1.0, "tame_items": []}, "minecraft:is_tamed": {}, "minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.melee_box_attack": {"priority": 3, "speed_multiplier": 1.25, "track_target": True, "cooldown_time": 1.0}, "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 12}},
        "component_groups": {"qol:tamed": {"minecraft:rideable": {"seat_count": 1, "crouching_skip_interact": True, "family_types": ["player"], "interact_text": "action.interact.ride.horse", "seats": [{"position": [0, 6.1, -.5], "third_person_camera_radius": 12.0, "camera_relax_distance_smoothing": 6.0}]}, "minecraft:behavior.player_ride_tamed": {}, "minecraft:can_power_jump": {}, "minecraft:horse.jump_strength": {"value": 1.0}},
            "qol:chick": {"minecraft:collision_box": {"width": .7, "height": .9}, "minecraft:health": {"value": 40, "max": 40}, "minecraft:attack": {"damage": 5}}, "qol:fledgling": {"minecraft:collision_box": {"width": 1.5, "height": 1.9}, "minecraft:health": {"value": 120, "max": 120}, "minecraft:attack": {"damage": 14}},
            "qol:follow": {"minecraft:movement": {"value": .34}, "minecraft:behavior.follow_owner": {"priority": 5, "speed_multiplier": 1.0, "start_distance": 10, "stop_distance": 4, "can_teleport": True}, "minecraft:behavior.owner_hurt_by_target": {"priority": 1}, "minecraft:behavior.owner_hurt_target": {"priority": 2}}, "qol:waiting": {"minecraft:movement": {"value": .34}}, "qol:foot": {"minecraft:physics": {}, "minecraft:input_ground_controlled": {}}, "qol:air": {"minecraft:physics": {"has_gravity": False}}},
        "events": {"qol:hatched": {"add": {"component_groups": ["qol:chick", "qol:follow"]}, "set_property": {"qol:age": 0, "qol:stage": 0}}, "qol:fledged": {"remove": {"component_groups": ["qol:chick"]}, "add": {"component_groups": ["qol:fledgling"]}, "set_property": {"qol:stage": 1}}, "qol:tamed": {"sequence": [{"remove": {"component_groups": ["qol:chick", "qol:fledgling"]}}, {"add": {"component_groups": ["qol:tamed", "qol:foot", "qol:follow"]}}, {"set_property": {"qol:age": 100, "qol:stage": 2}}]}, "qol:wait": sw("qol:waiting", "qol:follow"), "qol:follow": sw("qol:follow", "qol:waiting"), "qol:open": sw("qol:air", "qol:foot", wings=True), "qol:shut": sw("qol:foot", "qol:air", wings=False)}}})
    (BP / "scripts/phoenix_ride_data.js").write_text("// GENERATED by tools/ares/install.py. Do not edit by hand. Where the beak of the grown phoenix is, blocks from the saddle [ahead, up]: gliding, in each tick of a beat, on its feet; and how the young one differs (phoenix.py: beaks, CHICK, TINY)\n" + f"export const BEAK = {json.dumps(phoenix.beaks(S))};\nexport const SADDLE = {json.dumps([float(v) / 8 for v in phoenix.SADDLE])};\nexport const CHICK = {json.dumps({k: list(v) if isinstance(v, tuple) else [v] * 3 for k, v in phoenix.CHICK.items()})}, TINY = {phoenix.TINY};\n")
    p = RP / "texts/en_US.lang"; L = p.read_text(encoding="utf-8").split("\n"); key = "entity.qol:black_phoenix.name="; egg = "item.spawn_egg.entity.qol:black_phoenix.name="; L = [l for l in L if not l.startswith((key, egg))]; p.write_text("\n".join([*[l for l in L if l.strip()], key + "Black Phoenix", egg + "Black Phoenix Spawn Egg", ""]), encoding="utf-8")
def main():
    want = {a.split(":")[0]: a.split(":")[1].split(",") for a in sys.argv[1:] if ":" in a}; S = bodies() if not want or True else {}; out = Path(tempfile.mkdtemp())
    made = {b: one(S[SRC[b]], b, want.get(b, [] if want else None)) for b in "123"}; (c1, j1, m1), (c2, j2, m2) = made["1"], made["2"]
    opens = {f"open_{k}": twice(gaits.layer(c2[k], c1[k], c1[k])) for k in GAITS}; opens["open_back"] = backwards(opens["open_walk"]); [A.update({f"o_{k}": v for k, v in B.items() if k not in GAITS and not k.startswith("lean_") and k not in ("surge", "gaze")}) for A, B in ((c1, c2), (j1, j2), (m1, m2))]
    for b, folder in FOLDER.items():
        clips, J, mv = made[b]; [v.__setitem__("reach", reach(J[k], v)) for k, v in mv.items() if v.get("strikes") and not v.get("behind") and k not in ("ram", "o_ram")]; d = out / folder; d.mkdir(parents=True); n = f"ares_{folder}"; src = HERE / "models/game" / SRC[b]; g = json.loads((src / f"ares_{SRC[b]}.geo.json").read_text()); q = g["minecraft:geometry"][0]
        for e in q["bones"]:
            if e["name"] in grab.PREY: e.pop("cubes", None)
        q["bones"] = [e for e in q["bones"] if e["name"] not in grab.PREY]; q["description"].update(visible_bounds_width=18, visible_bounds_height=12 if b != "1" else 40, visible_bounds_offset=[0, 3 if b != "1" else 15, 0]); have = {e["name"] for e in q["bones"]}; miss = {x for c in clips.values() for x in c["bones"]} - have; assert not miss, (b, miss)
        (d / f"{n}.geo.json").write_text(json.dumps(g)); (d / f"{n}.animation.json").write_text(json.dumps(dict(format_version="1.8.0", animations={f"animation.{n}.{k}": v for k, v in clips.items()}))); shutil.copy(src / f"ares_{SRC[b]}.png", d / f"qol_{n}_a.png"); (d / f"{n}.joints.json").write_text(json.dumps(J)); (d / f"{n}.moves.json").write_text(json.dumps(mv)); print(b, len(mv), "moves", flush=True)
    bird(out); wall(out)
    pack_boss(dict(name="ares", src=out, by="tools/ares/install.py", scale=SIZE, dark=(), surge=True, gaze=("idle", "walk", "trot", "run", *[o + k for o in ("", "o_") for k in ("idle", "ram", "skid", "spill_l", "spill_r", "pant")]), bodies={**FOLDER, "4": "phoenix", "5": "wall_chains"}, names={**NAMES, "4": "Black Phoenix", "5": "Chains of Ares"}, health=HEALTH, box={**{b: (4.6, 5.2) for b in FOLDER}, "4": (2.6, 1.8)}))
    grown(); ridden()
    n = "ares_engine"; p = RP / f"render_controllers/{n}.render_controllers.json"; r = json.loads(p.read_text()); r["render_controllers"][f"controller.render.qol_{n}"]["part_visibility"] = [{"*": True}, *[{x + s: f"query.property('qol:dress') == {v}"} for off, v in ((blown.BLOWN, 1), (blown.WHOLE, 0)) for x in off for s in "lr"]]; save(p, r)          # one model, two states of the mouth
    p = BP / f"entities/{n}.json"; d = json.loads(p.read_text()); d["minecraft:entity"]["description"]["properties"]["qol:dress"] = {"type": "int", "range": [0, 1], "default": 0, "client_sync": True}; save(p, d)
    p = RP / f"animations/{n}.animation.json"; d = json.loads(p.read_text()); A = d["animations"]; q = RP / f"entity/{n}.entity.json"; e = json.loads(q.read_text()); E = e["minecraft:client_entity"]["description"]["animations"]; c_ = RP / f"animation_controllers/{n}.animation_controllers.json"; c = json.loads(c_.read_text()); st = c["animation_controllers"][f"controller.animation.qol_{n}"]["states"]
    for k, v in opens.items():
        full = f"animation.qol_{n}.{k}"; g = k[5:]; A[full] = {**v, "anim_time_update": A[f"animation.qol_{n}.{g}"]["anim_time_update"]}; E[k] = full; i = next(a[1:] for a, b in E.items() if re.fullmatch(r"a\d+", a) and b.endswith("." + g)); st["s" + i]["animations"].append({k: "query.property('qol:dress')"})
    save(p, d); save(q, e); save(c_, c)
    shutil.rmtree(out)
    for p in sorted([*RP.glob("animations/ares_*"), *RP.glob("models/entity/ares_*"), *RP.glob("textures/entity/ares/*")]): print(p.name, p.stat().st_size // 1024, "KB")
if __name__ == "__main__": main()
