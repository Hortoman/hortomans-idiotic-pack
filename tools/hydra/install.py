"""Puts the hydra into the pack: one body, one sheet, one file of moves, seven entities that share them, and scripts/hydra_data.js with every joint of every move. python3 install.py (after rig.py). Never edit what it writes."""
import json, math, sys, shutil, subprocess
import numpy as np
from pathlib import Path
import moves as V, attacks as A, story as ST, bedrock as K
from moves import SK, FPS, IX, PIV, TAG, S
sys.path.insert(0, str(V.HERE.parents[0] / "boss")); import pack_boss as PB, goop
ROOT = V.HERE.parents[1]; BP, RP = ROOT / "QoL_BP", ROOT / "QoL_RP"
JN = [("bd1", 0), ("bd0", 0), ("bd3", 0), ("tl2", 0)] + [(n, sd) for sd in (1, -1) for n in ("nk8", "nk4", "hd", "snout", "chin")] + [("hand", 1), ("hand", -1), ("foot", 1), ("foot", -1), ("elbow", 1), ("elbow", -1), ("maw", 0)]
SN, CHN = PIV[IX["hd"]] + V.F0 @ np.array((0, 2, -66.)), PIV[IX["hd"]] + V.F0 @ np.array((0, -6, -60.)); MAW = V.at(V.RP, V.fr.c0 + 28) + (0, -10, 0)
def joints(o, only=0):
    def pt(b, p): R, t = o[b]; return R @ p + t
    out = []
    for n, sd in JN:
        L = [only] if only else [sd] if sd else [1, -1]; q = []
        for s in L:
            g = TAG[s]
            q.append(pt("hd" + g, SN) if n == "snout" else pt("jw" + g, CHN) if n == "chin" else pt("ar3" + g, V.LIMB[s, "ar"].p[3]) if n == "hand" else pt("lg3" + g, V.LIMB[s, "lg"].p[3]) if n == "foot" else pt("ar2" + g, V.LIMB[s, "ar"].p[1]) if n == "elbow" else pt("bd0" + g, MAW) if n == "maw" else pt(n + g, PIV[IX[n]]))
        p = np.mean(q, 0) / 16; out.append([round(float(v), 3) for v in p])
    return out
def placed(o, name, t, info=None):
    """moves in which the halves walk apart, or round each other, carry their places in the two half bones"""
    if name == "tear": g = S(t - .3, 1.0, 1.95) ** 1.5; pl = {1: (V.XF * g, 0, 0, 0), -1: (-V.XF * g, 0, 0, 0)}
    elif name == "enter" and t < A.ENTER[info["how"]]: _, q, _ = A.entered(info["how"], t); pl = {s: (*q[s], 0) for s in q}
    else:
        k = t if name == "ring" else t - A.ENTER[info["how"]] + A.JOIN if name == "enter" else V.END_T + t; sp = 0 if k < 1.6 else (k - 1.6) ** 1.5 * 9 if k < 6 else 4.4 ** 1.5 * 9 + 60 * (1 - math.exp(-(k - 6) * 1.2)); off = 70 * (1 - min(1, k / 1.25)) ** 3; sink = 0; pl = {}
        for s, ya in ((1, 0.), (-1, 180.)): h = ST.turn((s * 34, s * off), sp); pl[s] = (h[0], h[1], ya + sp, sink)
    out = dict(o)
    for sd in (1, -1):
        x, z, yw, y = pl[sd]; a = math.radians(yw); R = np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a)))); t_ = np.array((x, y, z)); out["half" + TAG[sd]] = (R, t_)
        for n, (r, q) in o.items():
            if n[:4] != "half" and n != "root" and (n[-1] == TAG[sd] or (n[:2] == "wt" and sd < 0) or (n[:2] == "cd" or n == "lace") and sd > 0): out[n] = (R @ r, R @ q + t_)
    return out
TIP = {"head": (7, 12), "headR": (7,), "headL": (12,), "neck": (5, 10), "handR": (14,), "handL": (15,), "footR": (16,), "footL": (17,)}
def settle(x, J, catch):
    """springs let a blow arrive a little later than it was drawn: when it can hit is read from the finished move. What is fast and low enough, from the first moment to the tick after the last"""
    P = np.array(J); V_ = np.r_[np.zeros((1, 21)), np.linalg.norm(np.diff(P, axis=0), axis=-1)]
    def live(a, b, js, low=2.9, fast=.42):
        c = [t for t in range(max(a - 1, 0), min(b + 6, len(P))) for j in js if P[t, j, 1] < low and V_[t, j] > fast]; return [min(c), min(max(c) + 1, len(P) - 1)] if c else [a, b]
    late = 0
    for h in x.get("hit", ()):
        if h[2] in TIP: a, b = live(h[0], h[1], TIP[h[2]]); late = max(late, b - h[1]) if h[2][:4] == "head" else late; h[0], h[1] = a, b
    if catch: a, b = live(*x["danger"], (7, 12)); late = b - x["danger"][1]; x["danger"] = [a, min(b + 2, len(P) - 1)]
    for e in x.get("ev", ()): e[0] += max(0, min(late, 2)) if e[1] in ("snap", "thud") else 0
class P_:
    def __init__(s, o): s.o = o
    def bones(s): return s.o
def tops(L, side=(1, -1)):
    """where one can stand on what lies there: [x, height, z] in blocks"""
    out = []; fr = V.fr
    def add(o, a, x, sds):
        q = []
        for sd in sds: b, p = ST.back(a); R, t = o[b + TAG[sd]]; q.append(R @ (p + np.array((x, -abs(x) * .10, 0))) + t)
        q = np.mean(q, 0) / 16; out.append([round(float(v), 2) for v in q])
    o = V.Pose(L).bones(); near = np.linalg.norm(o["nk6R"][0] @ PIV[IX["nk6"]] + o["nk6R"][1] - o["nk6L"][0] @ PIV[IX["nk6"]] - o["nk6L"][1]) < 6
    for a in np.arange(2, fr.c0 + 2, 13): [add(o, a, 0, z) for z in (((1, -1),) if near else ((1,), (-1,)))]
    for a in np.arange(fr.c0 + 8, fr.c1 + 22, 13): [add(o, a, x, (1 if x > 0 else -1,)) for x in (9, -9, 24, -24)]
    h = [o["hd" + g][0] @ (PIV[IX["hd"]] + V.F0 @ np.array((0, 13 - k * .12, -k))) + o["hd" + g][1] for k in (12, 28, 44, 58) for g in ("R", "L")]; out += [[round(float(v), 2) for v in (p / 16)] for p in (h[::2] if near else h)]
    return out
def stakes(L, As, x):
    o = V.Pose(L).bones(); out = []
    for i, a in enumerate(As): sd = 1 if i % 2 else -1; b, p = ST.back(a); R, t = o[b + TAG[sd]]; out.append([round(float(v), 2) for v in (R @ (p + np.array((sd * x, 5, 0))) + t) / 16])
    return out
NAMES_ = {"1": "The Pale Hydra", "2": "The Pale Hydra, unhinged", "3": "The Pale Hydra, of two minds", "4": "The Pale Hydra, laid open", "R": "Right Half", "L": "Left Half", "5": "Itself"}; HEALTH = {"1": 420, "2": 340, "3": 420, "4": 420, "R": 100, "L": 100}
def main(folder=None):
    import seam as SEAM
    ST.OUT.mkdir(exist_ok=True); test = ST.export() if "geo" in sys.argv or not (ST.OUT / "hydra.geo.json").exists() else None; clips, out = {}, {}
    for b, mv in A.M.items():
        acts = PB.acts_of(b, mv); out[b] = {"id": f"qol:hydra_{b.lower()}", "health": HEALTH.get(b, 0), "acts": {}}
        for i, n in enumerate(acts):
            f, T, loop, info = mv[n]; key = f"animation.qol_hydra.{'t' if b in 'RL' else b}_{n}"; N = A.fr_(T)
            if b == "L": F = CACHE[n]
            else:
                F = A.frames(b, n); 
                if b == "R": CACHE[n] = F
            wrong = SEAM.check(b, n, F)
            if wrong: sys.exit("the seam: " + "; ".join(wrong))          # a move that opens what is sewn, or sews what is torn, does not get into the pack
            O = [V.Pose(P).bones() for P in F]; O = [placed(o, info["place"], j / FPS, info) for j, o in enumerate(O)] if info.get("place") else O
            if b != "L":
                c = K.animation(SK, [P_(o) for o in O], T, loop, tol=(.7, .12) if b != "5" else (1.3, .3)); c["loop"] = True if loop else "hold_on_last_frame"; lace = [P[1].lace for P in F]
                if min(lace) < .5: j = next(q for q, v in enumerate(lace) if v < .5); c["bones"].setdefault("lace", {})["scale"] = [0, 0, 0] if j == 0 else {"0.0": [1, 1, 1], f"{(j - 1) / FPS:.4f}": [1, 1, 1], f"{j / FPS:.4f}": [0, 0, 0]}
                if b in "R5": c["bones"].setdefault("cd0", {})["scale"] = [0, 0, 0]
                if info.get("place") == "melt":          # it runs: each half goes flat over the floor and wide, thick lumps last
                    LT = {"R": info.get("late", {}).get(1, 0.), "L": info.get("late", {}).get(-1, .5)}
                    for g in "RL": c["bones"].setdefault("half" + g, {})["scale"] = {f"{q:.2f}": [round(1 + .16 * S(q, 3.0 + LT[g], 7.6 + LT[g]), 3), round(1 - .93 * S(q, 2.8 + LT[g], 7.4 + LT[g]) ** .9, 3), round(1 + .16 * S(q, 3.0 + LT[g], 7.6 + LT[g]), 3)] for q in np.arange(0, T + .01, .25)}
                if info.get("place") == "tear": c["bones"].setdefault("cd0", {})["scale"] = {"0.0": [1, 1, 1], "1.75": [1, 1, 1], "1.80": [0, 0, 0]}
                if info.get("pace") or info.get("turns"): c["anim_time_update"] = "query.anim_time + query.delta_time * query.property('qol:pace') / 10"
                clips[key] = c
            only = {"R": 1, "L": -1}.get(b, 0); J = [joints(o, only) for o in O]; x = {"i": i, "n": N}
            if loop: x["loop"] = 1
            if info.get("pace"): x["pace"] = round(info["pace"], 3)
            if info.get("turns"): x["turns"] = round(info["turns"], 3)
            if info.get("danger"): x["danger"] = list(info["danger"])
            if info.get("strikes"): x["hit"] = [[h["a"], h["b"], h["limb"], h["power"]] for h in info["strikes"]]
            if info.get("place") == "melt": x["coat"] = [[int(k * 9 * T / 8.5), k] for k in range(12)]          # flesh turns the colour of what it becomes
            if info.get("road"): r = info["road"]; x["road"] = [round((r(j / FPS) - r(0)) / 16, 2) for j in range(N)]
            x["ev"] = [[e["frame"], e["what"]] for e in info.get("events", ())]
            for k in ("open", "links", "release", "behind"):
                if info.get(k): x[k] = info[k]
            if info.get("held"):
                rel = info["release"]; h = []
                for j, o in enumerate(O):
                    q = J[j]; side = 1 if b != "L" else -1; sn = np.array(q[7 if side > 0 else 12]) if b in "RL" or info["held"] == "maw" else (np.array(q[7]) + q[12]) / 2
                    if info["held"] == "mouth": p = sn - (0, 1.1, 0)
                    else: at_ = {"maw": 1.25, "back": 1.0}[info["held"]]; into = np.array(q[20]) + ((0, -.7, 0) if info["held"] == "maw" else (np.array(q[0]) - q[20]) * (.6, 0, .6) + (0, -.35, 0)); w = S(j / FPS, at_, at_ + .3); p = (sn - (0, 1.1, 0)) * (1 - w) + into * w; u = j / FPS; ch = S(u, at_ + .3, at_ + .6) * (1 - S(u, rel / FPS - .45, rel / FPS - .1)); p = p + np.array((.12 * math.sin(u * 17), -.42 * ch * S(u, at_ + .3, at_ + 1.5) + .24 * ch * math.sin(u * 17.6), .10 * ch * math.sin(u * 23)))          # chewed: thrown about, and lower with every bite
                    h.append([round(float(v), 2) for v in p])
                x["held"] = h
            if n != "charge": settle(x, J, n.split("_from_")[0] in ("gape", "herd", "snatch"))
            x["ev"] = sorted(x["ev"] + [[j, w] for j, w in A.CLACKS.get(("R" if b == "L" else b, n), {}).items()], key=lambda e: e[0])
            Js = J + ([J[0]] if loop else []); x["j"] = PB.pack(Js); out[b]["acts"][n] = x
        print(b, len(acts), "moves", flush=True)
    slot = lambda q: {TAG[s]: [round(q[s][0] / 16, 3), round(q[s][1] / 16, 3), round(q[s][2], 1)] for s in (1, -1)}
    out["5"]["slots"] = {"idle": slot({1: (34, 70, 0), -1: (-34, -70, 180)}), **{n: slot(A.entered(n, 0)[1]) for n in A.ENTER}}          # where each half stands, and how it is turned, when an ending begins
    c0, c1 = V.fr.c0, V.fr.c1; out["2"]["climb"] = dict(plates=tops(V.LIE), stakes=stakes(V.LIE, np.linspace(24, c0 - 12, 6), 2)); out["3"]["climb"] = dict(plates=tops(V.LNECK), stakes=stakes(V.LNECK, np.linspace(c0 + 6, c1 - 12, 6), 8)); out["4"]["climb"] = dict(plates=tops(V.LCH), stakes=stakes(V.LCH, np.linspace(c1 - 40, c1 + 20, 5), 7))
    (BP / "scripts/hydra_data.js").write_text("// Written by tools/hydra/install.py from the drawn moves. Never edit by hand.\n// acts: i number of the clip, n ticks, hit [from, to, limb, power], road blocks forward, held where a caught one hangs, release tick in which it is let go, danger [from, to] when it can catch, ev [tick, what], open, links, j 21 joints of every second tick (tools/hydra/install.py: JN). climb: plates to stand on, stakes to break\nexport const BODIES = " + json.dumps(out, separators=(",", ":")) + ";\n")
    for g in OUCH: clips[f"animation.qol_hydra.flinch_{g}"] = flinch(g)
    for g in JOLT: clips[f"animation.qol_hydra.jolt_{g}"] = jolt(g)
    for n in CHAT: clips[f"animation.qol_hydra.chat_{n}"] = chat(("RL",), n); clips[f"animation.qol_hydra.talk_{n}"] = chat(("R", "L"), n)
    geo = json.loads((ST.OUT / "hydra.geo.json").read_text()); PB.save(RP / "models/entity/hydra.geo.json", geo); (RP / "textures/entity/hydra").mkdir(parents=True, exist_ok=True); shutil.copyfile(ST.OUT / "hydra.png", RP / "textures/entity/hydra/hydra.png"); PB.save(RP / "animations/hydra.animation.json", {"format_version": "1.8.0", "animations": clips}); PB.save(ST.OUT / "moves.animation.json", {"format_version": "1.8.0", "animations": clips})
    ctl, rc, lang = {}, {}, []; ctl["controller.animation.qol_hydra_chat"] = {"initial_state": "s0", "states": {f"s{i}": {**({"animations": [f"c{i}"]} if i else {}), "transitions": [{f"s{j}": f"query.property('qol:chat') == {j}"} for j in range(4) if j != i], "blend_transition": .05} for i in range(4)}}; ctl["controller.animation.qol_hydra_ouch"] = {"initial_state": "s0", "states": {f"s{i}": {**({"animations": ["o" + OUCH[(i - 1) // 2]]} if i else {}), "transitions": [{f"s{j}": f"query.property('qol:ouch') == {j}"} for j in range(1, 7) if j != i], "blend_transition": .04} for i in range(7)}}; ctl["controller.animation.qol_hydra_jolt"] = {"initial_state": "s0", "states": {f"s{i}": {**({"animations": ["j" + JOLT[(i - 1) // 2]]} if i else {}), "transitions": [{f"s{j}": f"query.property('qol:jolt') == {j}"} for j in range(1, 2 * len(JOLT) + 1) if j != i], "blend_transition": .05} for i in range(2 * len(JOLT) + 1)}}; hide = {"R": ["*L", "wt*", "lace"], "L": ["*R", "cd*", "lace"]}
    for b in A.M:
        acts = list(out[b]["acts"]); n = "hydra_" + b.lower(); go = lambda i: [{f"s{j}": f"query.property('qol:act') == {j}"} for j in range(len(acts)) if j != i]; MELT = {"walk": .3, "run": .25, "turn_r": .25, "turn_l": .25, "idle": .3}
        ctl[f"controller.animation.qol_{n}"] = {"initial_state": "s0", "states": {f"s{i}": {"animations": [f"a{i}"], "transitions": go(i), "blend_transition": MELT.get(a, .12), "blend_via_shortest_path": True} for i, a in enumerate(acts)}}
        rc[f"controller.render.qol_{n}"] = {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"], **({"overlay_color": {"r": .42, "g": .03, "b": .035, "a": "math.min(0.62, query.property('qol:coat') * 0.06)"}} if b == "5" else {}), **({"part_visibility": [{"*": True}, *[{q: False} for q in hide[b]]]} if b in hide else {})}
        t = "t" if b in "RL" else b; PB.save(RP / f"entity/{n}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{n}", "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/entity/hydra/hydra"}, "geometry": {"default": "geometry.qol_hydra"}, "animations": {**{f"a{i}": f"animation.qol_hydra.{t}_{a}" for i, a in enumerate(acts)}, "acts": f"controller.animation.qol_{n}", **({**{f"c{i}": f"animation.qol_hydra.{'talk' if b == '3' else 'chat'}_{i}" for i in CHAT}, "chat": "controller.animation.qol_hydra_chat"} if b != "5" else {}), **({**{"o" + g: f"animation.qol_hydra.flinch_{g}" for g in OUCH}, "ouch": "controller.animation.qol_hydra_ouch"} if b in "1234" else {}), **({**{"j" + g: f"animation.qol_hydra.jolt_{g}" for g in JOLT}, "jolt": "controller.animation.qol_hydra_jolt"} if b in "RL" else {})}, "scripts": {"animate": ["acts", *(["chat"] if b != "5" else []), *(["ouch"] if b in "1234" else []), *(["jolt"] if b in "RL" else [])], "should_update_bones_and_effects_offscreen": "1.0"}, "render_controllers": [f"controller.render.qol_{n}"]}}})
        B_ = dict(name="hydra", health=HEALTH, names=NAMES_, box={**{q: (2.6, 3.2) for q in "1234"}, "R": (1.8, 3.4), "L": (1.8, 3.4)}, dark=("1", "2", "3", "4", "R", "L")); e = PB.entity(B_, b, f"qol:{n}", acts, ["a"] if b != "5" else ["a"] * 12); c = e["minecraft:entity"]["components"]
        if b in HEALTH: c["minecraft:damage_sensor"] = {"triggers": [{"cause": "all", "deals_damage": "no"}]}          # hydra.js counts every blow itself: only what is open can be hurt
        if b != "5": e["minecraft:entity"]["description"]["properties"]["qol:chat"] = {"type": "int", "range": [0, 3], "default": 0, "client_sync": True}          # how fast its teeth go while it only watches: the nearer you are, the faster
        if b in "1234": e["minecraft:entity"]["description"]["properties"]["qol:ouch"] = {"type": "int", "range": [0, 6], "default": 0, "client_sync": True}          # which head has just been hit, and one of two numbers for each, so that the next blow shows too
        if b in "RL": e["minecraft:entity"]["description"]["properties"]["qol:jolt"] = {"type": "int", "range": [0, 2 * len(JOLT)], "default": 0, "client_sync": True}          # what the other half has just done to its neck while both run on
        if b in "RL": c.pop("minecraft:boss", None)
        PB.save(BP / f"entities/{n}.json", e); lang.append(f"entity.qol:{n}.name={NAMES_[b]}")
    PB.save(RP / "animation_controllers/hydra.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": ctl}); PB.save(RP / "render_controllers/hydra.render_controllers.json", {"format_version": "1.8.0", "render_controllers": rc})
    PB.save(BP / "entities/hydra_plate.json", {"format_version": "1.26.0", "minecraft:entity": {"description": {"identifier": "qol:hydra_plate", "is_spawnable": False, "is_summonable": True}, "components": {"minecraft:type_family": {"family": ["qol_hydra", "inanimate"]}, "minecraft:collision_box": {"width": 1.15, "height": .5}, "minecraft:is_collidable": {}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:knockback_resistance": {"value": 1.0}, "minecraft:movement": {"value": 0.0}, "minecraft:fire_immune": {}, "minecraft:health": {"value": 20, "max": 20}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:conditional_bandwidth_optimization": {}}}})
    PB.save(RP / "models/entity/hydra_plate.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_hydra_plate", "texture_width": 16, "texture_height": 16}, "bones": [{"name": "root", "pivot": [0, 0, 0]}]}]}); PB.save(RP / "entity/hydra_plate.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:hydra_plate", "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/entity/hydra/plate"}, "geometry": {"default": "geometry.qol_hydra_plate"}, "render_controllers": ["controller.render.default"]}}}); lang += ["entity.qol:hydra_plate.name=Hydra", goop.write(BP, RP, ST.OUT, PB.save)]
    # what the spawn egg calls: a thing without a body; scripts/hydra.js lays the hydra in its place (egg icon: tools/hydra/egg.py)
    PB.save(BP / "entities/hydra.json", {"format_version": "1.26.0", "minecraft:entity": {"description": {"identifier": "qol:hydra", "is_spawnable": True, "is_summonable": True}, "components": {"minecraft:type_family": {"family": ["qol_hydra_egg", "inanimate"]}, "minecraft:collision_box": {"width": .5, "height": .5}, "minecraft:physics": {}, "minecraft:health": {"value": 20, "max": 20}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}}}})
    PB.save(RP / "entity/hydra_egg.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:hydra", "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/entity/hydra/plate"}, "geometry": {"default": "geometry.qol_hydra_plate"}, "render_controllers": ["controller.render.default"], "spawn_egg": {"texture": "qol_hydra_egg", "texture_index": 0}}}}); lang += ["entity.qol:hydra.name=Pale Hydra", "item.spawn_egg.entity.qol:hydra.name=Pale Hydra Spawn Egg"]
    L = RP / "texts/en_US.lang"; t = [l for l in L.read_text(encoding="utf-8").splitlines() if not l.startswith(("entity.qol:hydra", "item.spawn_egg.entity.qol:hydra"))]; L.write_text("\n".join(t + lang) + "\n", encoding="utf-8")
    import subprocess; subprocess.run([sys.executable, str(BP.parent / "tools/trim_sheets.py")], check=True)          # empty rows cost memory (sheets_test)
    for p in (BP / "scripts/hydra_data.js", RP / "animations/hydra.animation.json", RP / "models/entity/hydra.geo.json", RP / "textures/entity/hydra/hydra.png"): print(p.name, p.stat().st_size // 1024, "KB")
CACHE = {}
def flinch(sides):
    """laid over whatever it is doing when a blow lands on a head: skull first, then the kick runs down the neck and comes back. ends at nothing"""
    b = {}; key = lambda t, v: (f"{t:.2f}", [round(x, 2) for x in v])
    for g in sides:
        y = 1 if g == "R" or len(sides) == 2 else -1
        for i, (n, k, lag) in enumerate([("hd", 1., 0.), *[(f"nk{j}", .52 - .035 * j, .015 * (j + 1)) for j in range(9)]]): b[n + g] = {"rotation": dict([key(0, (0, 0, 0)), key(.05 + lag, (-9 * k, 8 * k * y, 5 * k * y)), key(.15 + lag, (4.5 * k, -4 * k * y, -2 * k * y)), key(.27 + lag, (-1.6 * k, 1.4 * k * y, 0)), key(.52, (0, 0, 0))])}
        b["jw" + g] = {"rotation": dict([key(0, (0, 0, 0)), key(.06, jawturn(16)), key(.2, jawturn(3)), key(.52, (0, 0, 0))])}
    return {"loop": "hold_on_last_frame", "animation_length": .52, "bones": b}
OUCH = ["RL", "R", "L"]
JOLT = ["bash_r", "bash_l", "bump_r", "bump_l", "nip_r", "nip_l"]
def jolt(name):
    """T59: the twins like two excited horses before one carriage. Laid over the gallop, so that the legs never stop: only neck, skull and jaw. _r: the other half is on its right (plus in the file is towards the right, the same for both halves).
    bash: it swings away and knocks its skull against the other's; bump: the other's shoulder hits it and the neck whips after; nip: it turns its head and snaps twice at what crowds it"""
    kind, d = name[:-2], 1 if name.endswith("_r") else -1
    side, nod, jaw = dict(bash=([(0, 0), (.10, -20), (.24, 50), (.31, 22), (.38, 34), (.52, -9), (.72, 0)], [(0, 0), (.10, -7), (.24, 5), (.31, -9), (.5, 3), (.72, 0)], [(0, 0), (.10, 14), (.24, 0), (.31, 20), (.40, 2), (.50, 12), (.72, 0)]),
        bump=([(0, 0), (.08, 22), (.20, -34), (.36, 10), (.62, 0)], [(0, 0), (.08, -4), (.20, 9), (.34, -5), (.62, 0)], [(0, 0), (.08, 22), (.30, 4), (.62, 0)]),
        nip=([(0, 0), (.16, 44), (.27, 58), (.34, 46), (.46, 60), (.56, 44), (.85, 0)], [(0, 0), (.16, -6), (.27, 4), (.34, -4), (.46, 5), (.85, 0)], [(0, 0), (.16, 28), (.26, 0), (.35, 26), (.45, 0), (.60, 9), (.85, 0)]))[kind]
    b = {}; T = side[-1][0]; W = [.05, .07, .09, .11, .12, .13, .13, .11, .09]          # how the turn is shared out along the neck; the skull takes the rest
    def at_(keys, t): return float(np.interp(t, *zip(*keys)))
    ts = sorted({t for t, _ in side} | {t for t, _ in nod}); f = lambda v: [round(float(x), 2) for x in v]
    for g in "RL":
        for j, w in enumerate(W): lag = .012 * (8 - j) if kind != "bump" else .012 * j; b[f"nk{j}{g}"] = {"rotation": {f"{t + (lag if 0 < t < T else 0):.3f}": f((at_(nod, t) * w, 0, d * at_(side, t) * w)) for t in ts}}
        b["hd" + g] = {"rotation": {f"{t:.3f}": f((at_(nod, t) * .5, d * at_(side, t) * .16, d * at_(side, t) * .12)) for t in ts}}; b["jw" + g] = {"rotation": {f"{t:.3f}": f(jawturn(v)) for t, v in jaw}}
    return {"loop": "hold_on_last_frame", "animation_length": T, "bones": b}
def jawturn(deg):
    """what the file needs to open a jaw by so many degrees"""
    from scipy.spatial.transform import Rotation as Rot
    from moves import H, F0
    e = Rot.from_matrix(F0 @ H.rot(0, -deg) @ F0.T).as_euler("xyz", degrees=True); return np.array((-e[0], e[1], -e[2]))
CHAT = {1: (6, 24, 1, 13), 2: (3, 27, 5, 17), 3: (2, 16, 8, 21)}          # near, nearer, under it: ticks from clack to clack, length of the round, how many clacks in it, degrees
def chat(sides, n):
    """teeth, laid over whatever it does while it only watches or walks. sides: who claps when: both together, or one asks and the other answers (then the round is twice as long)"""
    p, L, k, amp = CHAT[n]; turnby = len(sides) == 2 and sides[0] != sides[1]; N = L * (2 if turnby else 1); b = {}
    for g in ("R", "L"):
        for q, who in enumerate(sides):
            if g not in who: continue
            o = q * L if turnby else 0; key = {}; tr = {}
            for c in range(k): t0 = o + c * p; m = t0 + max(1, p // 2); key[t0] = 0; key[m] = 1; key[t0 + p] = 0; tr[t0] = 0; tr[m] = 1 if c % 2 else -1; tr[t0 + p] = 0
            for d in (key, tr): d.setdefault(0, 0); d[N] = 0
            b["jw" + g] = {"rotation": {f"{t / 20:.2f}": [round(float(v), 2) for v in jawturn(amp) * key[t]] for t in sorted(key)}}; b["hd" + g] = {"rotation": {f"{t / 20:.2f}": [round(-1.1 * abs(tr[t]), 2), 0, round(1.6 * tr[t], 2)] for t in sorted(tr)}}
            if not turnby: break
    return {"loop": True, "animation_length": N / 20, "bones": b}
if __name__ == "__main__": main()
