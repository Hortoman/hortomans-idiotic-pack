#!/usr/bin/env python3
"""THE PANTHEON: every body of the pack once, standing still, on the zoo's Tests island. Made from tools/roster.json alone; a new animal needs nothing here.
Each body gets an entity qol:pan_<body>: the animal's own model and its main coat, frozen in its pose at rest. No mind, no clip that runs, no property, no sound. Nothing is drawn or painted again: model and sheet are the animal's files.
Read from the roster: "bodies" (the stages of a boss, the kinds of a skeleton; "id:n" = its n-th model and coat), "show" (museum, active, archive: where it is proposed to stand; without the word: active), "lives" and "plate" (words for the plate where the rule does not fit: wild by its spawn rules, a look only here, the rest by an event), "rest" (a clip and its second, where the pose found by itself does not suit).
Writes the figures, one file of poses, one of render controllers and scripts/pantheon_data.js (size, feet, plate). Run after make_stills.py and make_zoo.py. Who stands where: scripts/pantheon.js. Look at it: python3 tools/pantheon_view.py OUTDIR"""
import glob, json, math, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, ".."); RP = os.path.join(R, "QoL_RP"); sys.path.insert(0, os.path.join(R, "tools")); sys.path.insert(0, H)
import mob_raster
from mob_raster import bake, client
from make_stills import LEGS, STILLS
mob_raster.ADDED = True                                         # as the game adds a pose to the turn a bone has at rest
load = lambda p: json.loads(open(p, encoding="utf-8-sig").read())
RCS = {}
for f in sorted(glob.glob(f"{RP}/render_controllers/*.json")):
    if not os.path.basename(f).startswith(("still_", "pantheon")): RCS.update(load(f).get("render_controllers", {}))
RESTS = ["stand", "ground", "idle", "life", "a0"]                     # a pose or a clip by one of these names is how it stands; else the model as it was drawn
SHARED = "controller.render.qol_pantheon"
def truth(s, coat):
    """a line of Molang that depends on nothing but the coat, for an adult that stands on the ground, belongs to nobody and does nothing"""
    if isinstance(s, (bool, int, float)): return float(s)
    s = s.lower(); s = re.sub(r"\b(?:query|q)\.variant|\b(?:query|q)\.property\('qol:(?:look_coat|coat|kind|dress)'\)", str(coat), s)
    s = re.sub(r"\b(?:query|q)\.is_on_ground", "1", s); s = re.sub(r"\b(?:query|q)\.property\('[^']+'\)|\b(?:query|q)\.[a-z_]+", "0", s); s = re.sub(r"(variable|v|math)\.[a-z_.]+", "0", s) if "math.mod" not in s else s.replace("math.mod", "MOD")
    m = re.fullmatch(r"(.+?)\?(.+?):(.+)", s)
    if m: return truth(m[2] if truth(m[1], coat) else m[3], coat)
    return float(eval(s.replace("&&", " and ").replace("||", " or ").replace("!=", "#").replace("!", " not ").replace("#", "!="), {"MOD": lambda a, b: a % b}))
def name_of(ref, rc, coat):
    """Array.skins[...] or Texture.default -> the name behind the dot"""
    m = re.fullmatch(r"(Array\.\w+)\[(.+)\]", ref, re.S)
    if m: of = next(v for kind in rc["arrays"].values() for k, v in kind.items() if k.lower() == m[1].lower()); return name_of(of[int(truth(m[2], coat)) % len(of)], rc, coat)
    if "?" in ref: a, b = re.fullmatch(r".+?\?\s*(\S+)\s*:\s*(\S+)", ref).groups(); return name_of(b, rc, coat)
    return ref.split(".", 1)[1]
def look(mob, coat=0):
    """[{geometry, texture, material, hidden bones, part materials}] of one body in one coat: what its render controllers show of it"""
    c = client(mob); low = lambda d: {k.lower(): v for k, v in d.items()}; G, T = low(c["geometry"]), low(c["textures"]); out = []
    for r in c["render_controllers"]:
        rc = RCS.get(r if isinstance(r, str) else next(iter(r)))
        if rc is None: rc = {"geometry": "Geometry.default", "textures": ["Texture.default"], "materials": [{"*": "Material.default"}]}       # one of the game's own
        g, t = name_of(rc["geometry"], rc, coat).lower(), name_of(rc["textures"][0], rc, coat).lower(); hidden = {}
        for p in rc.get("part_visibility", []):
            for b, s in p.items(): hidden[b] = not truth(s, coat)
        out.append({"geometry": G[g], "texture": T[t], "materials": rc.get("materials", [{"*": "Material.default"}]), "hidden": hidden})
    return out
def unseen(name, hidden):
    """the last line that fits a bone decides, as in the game"""
    gone = False
    for k, v in hidden.items():
        if re.fullmatch(re.escape(k.lower()).replace(r"\*", ".*"), name.lower()): gone = v
    return gone
def ours(geometry):
    try: return mob_raster.geometry(geometry)
    except KeyError: return None                                # a body of the game itself: a person's measures
def skins(mob, coat): return len({l["texture"] for l in look(mob, coat)})
def parts(mob, coat, pose, hide=None):
    """[(corners, paint, bone)] of what one sees of it, in pixels of the model"""
    out = []; real = mob_raster.client
    for l in look(mob, coat):
        g = ours(l["geometry"])
        if g is None: continue
        mob_raster.GEO["pantheon"] = {**g, "bones": [{**b, "cubes": [] if unseen(b["name"], l["hidden"]) or b["name"] in (hide or {}) else b.get("cubes", [])} for b in g["bones"]]}
        mob_raster.client = lambda _: {"geometry": {"default": "pantheon"}, "textures": {"default": l["texture"]}}
        try: out += [(P, T) for P, T in mob_raster.faces(mob, 0, pose) if (T[..., 3] > 127).any()]
        finally: mob_raster.client = real
    return out
def heading(mob, coat, pose):
    """which way the head looks, in degrees from straight ahead, or None for a body without one"""
    for l in look(mob, coat):
        g = ours(l["geometry"])
        if g is None: continue
        bones = {b["name"]: b for b in g["bones"]}; head = next((n for n in ("head", "Head", "hd", "hd0", "skull", "headR") if n in bones), None)
        if not head: return None
        chain = []; n = head
        while n: chain.append(n); n = bones[n].get("parent")
        M = np.eye(3)
        for n in reversed(chain): M = M @ mob_raster.turn(np.add(pose.get(n, {}).get("rotation", (0, 0, 0)), (0, 0, 0)))          # only what the pose adds: how the model was drawn is ahead
        v = M @ np.array([0, 0, -1.0]); return round(math.degrees(math.atan2(v[0], -v[2])), 1)
def size_of(mob, age="adult"):
    e = load(f"{H}/entities/{mob}.json")["minecraft:entity"]; k = e["components"].get("minecraft:scale", {"value": 1})["value"]; g = e.get("component_groups", {}); s = g.get(f"qol:{age}", g.get("qol:look_grown", {})).get("minecraft:scale")
    return (s["value"] if s else k) * truth(str(client(mob).get("scripts", {}).get("scale", 1)), 0)
def moment(mob, clip, t, coat=0):
    """a clip at second t; where its head looks aside just then, the nearest moment at which it looks ahead"""
    if clip not in client(mob)["animations"]: return bake(mob, *STILLS[mob][clip])
    bake(mob, []); long = float(mob_raster.ANIM[client(mob)["animations"][clip]].get("animation_length", 0)); best = bake(mob, [(clip, t)]); off = abs(heading(mob, coat, best) or 0)
    for i in range(1, 41):
        if off < 3 or not long: break
        now = bake(mob, [(clip, t + long * i / 40)]); h = abs(heading(mob, coat, now) or 0)
        if h < off: best, off = now, h
    return best
def rest_of(mob, kind, row, coat=0):
    """the pose at rest as plain numbers"""
    clips = client(mob).get("animations", {}); bake(mob, []); own = {k for k, v in clips.items() if v in mob_raster.ANIM}; want = row.get("rest"); want = want.get(mob) if isinstance(want, dict) else want; poses = STILLS.get(mob, {})
    if want == "drawn": return {}
    if want: return moment(mob, *(want if isinstance(want, list) else (want, 0)), coat)
    if kind in poses: return bake(mob, *poses[kind])
    if f"{kind}_idle" in own: return bake(mob, [(f"{kind}_idle", 0)])
    for n in RESTS:
        if n in poses and len(poses[n][0]) == 1: m, t, *w = poses[n][0][0]; return moment(mob, m, t, coat) if not w and not poses[n][1] and m in own else bake(mob, *poses[n])
        if n in own: return moment(mob, n, 0, coat)
    return {}
def feet(mob, coat, pose):
    """how much higher its lowest foot hangs than the lowest point of it, in pixels: a claw or a tail that reaches below the floor"""
    l = look(mob, coat)[0]; g = ours(l["geometry"])
    if g is None: return 0
    up = {b["name"]: b.get("parent") for b in g["bones"]}; legs = {b for b in up if LEGS.match(b) and not unseen(b, l["hidden"])}
    if not legs: return 0
    real = l["hidden"]; low = lambda hide: min((p[:, 1].min() for p, _ in parts(mob, coat, pose, hide)), default=0)
    under = lambda b: b is not None and (b in legs or under(up.get(b)))
    return low({b: True for b in up if not under(b)}) - low({})
def bodies():
    """every body, in the order of the roster: (its name, the animal, its number among the models, the row, its place among its stages or kinds, how many)"""
    for r in load(f"{R}/tools/roster.json"):
        of = r.get("bodies", [r["id"]])
        for i, b in enumerate(of): mob, _, n = b.partition(":"); yield b.replace(":", "_"), mob, int(n or 0), r, i, len(of)
def dump(path, d): open(path, "w").write(json.dumps(d, separators=(",", ":")) + "\n")
def main():
    lang = dict(l.strip().split("=", 1) for l in open(f"{RP}/texts/en_US.lang", encoding="utf-8") if "=" in l); wild = {os.path.basename(f)[:-5] for f in glob.glob(f"{H}/spawn_rules/*.json")}; rows = load(f"{R}/tools/roster.json"); ids = {r["id"] for r in rows}
    for f in glob.glob(f"{H}/entities/pan_*.json") + glob.glob(f"{RP}/entity/pan_*.entity.json"): os.remove(f)
    species = {r["id"]: r.get("design_of") or next((o for o in ids if o != r["id"] and re.match(rf"look_{o}_", r["id"])), r["id"]) for r in rows}; designs = {}          # look_x_y is a later design of x; "design_of" says so where x itself has left the pack
    for r in rows: designs.setdefault(species[r["id"]], []).append(r["id"])
    poses, controllers, out = {}, {}, []
    controllers[SHARED] = {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}
    kin_of = lambda r: designs[species[r["id"]]]
    for name, mob, kind, r, i, n in bodies():
        c = client(mob); e = load(f"{H}/entities/{mob}.json"); ls = look(mob, kind); geo = list(c["geometry"]); pose = rest_of(mob, geo[kind] if len(geo) > kind else "", r, kind); k = size_of(mob); fs = parts(mob, kind, pose)
        P = np.concatenate([p for p, _ in fs]) * (-1, 1, -1) / 16 * k                                   # blocks, as it stands at yaw 0 (it looks to +z)
        if any(ours(l["geometry"]) is None for l in ls): P = np.concatenate([P, [(-.5, 0, -.15), (.5, 1.95, .15)]])          # a body of the game under a suit of ours
        lo, hi = P.min(0), P.max(0); nm = f"controller.render.qol_pan_{name}"; use = []
        for j, l in enumerate(ls):
            plain_ = not any(l["hidden"].values()) and l["materials"] == [{"*": "Material.default"}]
            if plain_ and len(ls) == 1: use.append(SHARED); continue
            q = nm + (f"_{j}" if j else ""); s = str(j) if j else "default"; mats = [{b: f"Material.{m.split('.', 1)[1]}" if "[" not in m and "?" not in m else "Material.default" for b, m in x.items()} for x in l["materials"]]
            controllers[q] = {"geometry": f"Geometry.{'g' + s if j else s}", "materials": mats, "textures": [f"Texture.{'t' + s if j else s}"], **({"part_visibility": [{"*": True}] + [{b: False} for b, v in l["hidden"].items() if v and b != "*" and (not ours(l["geometry"]) or any(x["name"] == b for x in ours(l["geometry"])["bones"]))]} if any(l["hidden"].values()) else {})}; use.append(q)
        have = {b["name"] for l in ls for b in (ours(l["geometry"]) or {"bones": []})["bones"]}; pose = {b: v for b, v in pose.items() if b in have} if all(ours(l["geometry"]) for l in ls) else pose          # a clip for several kinds moves bones this one has not
        key = lambda j, w: f"{w}{j}" if j else "default"; anim = {}
        if pose: poses[f"animation.qol_pan.{name}"] = {"loop": True, "animation_length": 1.0, "bones": pose}; anim = {"animations": {"rest": f"animation.qol_pan.{name}"}}
        v = {"identifier": f"qol:pan_{name}", "materials": c["materials"], "textures": {key(j, "t"): l["texture"] for j, l in enumerate(ls)}, "geometry": {key(j, "g"): l["geometry"] for j, l in enumerate(ls)}, **anim, "scripts": {"scale": f"{k:.6g}", **({"animate": ["rest"]} if pose else {})}, "render_controllers": use}
        dump(f"{RP}/entity/pan_{name}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": v}})
        box = {"width": 0.5, "height": 0.5}; new = e["format_version"] >= "1.26"
        dump(f"{H}/entities/pan_{name}.json", {"format_version": min(e["format_version"], "1.26.0"), "minecraft:entity": {"description": {"identifier": f"qol:pan_{name}", "is_spawnable": False, "is_summonable": True, "is_experimental": False}, "components": {
            "minecraft:type_family": {"family": ["qol_still", "inanimate"]}, "minecraft:health": {"value": 20, "max": 20}, "minecraft:collision_box": box, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False},
            "minecraft:persistent": {}, "minecraft:knockback_resistance": {"value": 1.0}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no" if new else False}]}, "minecraft:fire_immune": {} if new else True}}})
        group = e["minecraft:entity"].get("component_groups", {}); ages = sum(f"qol:{a}" in group and "minecraft:scale" in group[f"qol:{a}"] for a in ("young", "teen")); kinds = len(r["bodies"]) if "bodies" in r and ":" in r["bodies"][0] else 0; kin = designs[species[r["id"]]]
        coats = 0 if kinds or len(ls) > 1 else len(set(c["textures"].values())) - 1
        title = lang.get(f"entity.{c['identifier']}.name", mob.replace("_", " ").title())
        row = {"id": name, "of": r["id"], "name": title.strip(), **({"part": r["parts"][i]} if "parts" in r else {}), **({"plate": r["plate"]} if "plate" in r else {}), "show": r.get("show", "active"), "house": r.get("house", ""), "family": r["family"], "set": "qol:" + species[r["id"]],
               "lives": r["lives"] if "lives" in r else "old" if mob not in wild and not mob.startswith("look_") and any(q in wild for q in kin_of(r)) else "wild" if mob in wild or (kinds and r["id"] in wild) else "zoo" if mob.startswith("look_") else "event", "coats": coats, "ages": ages, "bones": sum(len(ours(l["geometry"])["bones"]) if ours(l["geometry"]) else 7 for l in ls), "box": [round(float(x), 2) for x in (lo[0], lo[2], hi[0], hi[2])], "high": round(float(hi[1] - lo[1]), 2), "lift": round(float(-lo[1]), 3)}
        if n > 1: row["nth"] = [i + 1, n, "kind" if kinds else "stage"]
        elif (acts := [q["id"] for q in rows if q.get("house") == "gods" and r["id"].startswith("look_") and q["id"].split("_")[:2] == r["id"].split("_")[:2]]) and len(acts) > 1: row["nth"] = [acts.index(r["id"]) + 1, len(acts), "stage"]          # a boss whose stages have rows of their own
        elif len(kin) > 1: row["nth"] = [kin.index(r["id"]) + 1, len(kin), "design"]; row["use"] = row["lives"] == "wild"
        h = heading(mob, kind, pose)
        if h is not None: row["head"] = h
        gap = feet(mob, kind, pose) / 16 * k; foot = lo[1] + gap
        if gap > .1 and lo[1] < -.1 and abs(foot) < .12: row["lift"], row["deep"] = round(float(-foot), 3), round(gap, 2)          # it stands on its feet, as in the game, and a hand or a chain goes into the ground
        out.append(row)
    dump(f"{RP}/animations/pantheon.animation.json", {"format_version": "1.8.0", "animations": poses}); dump(f"{RP}/render_controllers/pantheon.render_controllers.json", {"format_version": "1.8.0", "render_controllers": controllers})
    open(f"{H}/scripts/pantheon_data.js", "w").write("// GENERATED by make_pantheon.py from tools/roster.json. Do not edit. box: how far it reaches from its middle [x0, z0, x1, z1] when it looks to +z; lift: how high its middle hangs so that its feet stand on the floor; head: degrees its head is turned aside; nth: [which, of how many, of what]; use: this design is the one that lives in the wild.\nexport const BODIES = [\n" + ",\n".join(" " + json.dumps(r) for r in out) + "\n];\n")
    print(len(out), "bodies,", sum(r["bones"] for r in out), "bones,", len(poses), "poses")
if __name__ == "__main__": main()
