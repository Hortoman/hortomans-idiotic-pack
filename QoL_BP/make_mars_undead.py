#!/usr/bin/env python3
"""2.29.0 DEAD ASTRONAUTS (docs/ARTHROPODS.md): the husk and the parched in a broken space suit (design A). The mob inside is the VANILLA one: its look,
animations and behaviour are copied from Mojang's bedrock-samples, and our suit is a second layer that moves with the same bones.
Run from QoL_BP: python3 make_mars_undead.py /path/to/bedrock-samples"""
import base64, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "design"))
import mars_undead as D
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)

def load(path):   # the samples have comments and trailing commas
    t = open(path).read(); out, i, instr = [], 0, False
    while i < len(t):
        c = t[i]
        if instr:
            out.append(c)
            if c == "\\": out.append(t[i + 1]); i += 1
            elif c == '"': instr = False
        elif c == '"': instr = True; out.append(c)
        elif t.startswith("//", i):
            while i < len(t) and t[i] != "\n": i += 1
            continue
        elif t.startswith("/*", i): i = t.index("*/", i) + 2; continue
        else: out.append(c)
        i += 1
    return json.loads(re.sub(r",(\s*[}\]])", r"\1", "".join(out)))

# vanilla bone names, parents and pivots (husk.geo.json / parched.geo.json), so the vanilla animations move the suit too
RIG = {
 "husk": dict(root="waist", rootPivot=[0, 12, 0], arm=5.0, leg=1.9, suit_arm=6.0, suit_leg=2.0),
 "parched": dict(root="parched", rootPivot=[0, 12, 0], arm=5.5, leg=2.0, suit_arm=5.5, suit_leg=2.0),
}
NAMES = {"husk": "Dead Astronaut (husk)", "parched": "Old Astronaut (parched)"}

def suit(kind):
    R = RIG[kind]; s = json.load(open(D.undead("a", D.SUITS["a"], kind, suit_only=True))); geo = s["files"]["geometry"]; g = geo["minecraft:geometry"][0]
    old = {b["name"]: b for b in g["bones"]}; bones = [{"name": R["root"], "pivot": R["rootPivot"]}]
    plan = (("body", "body", R["root"], [0, 24, 0], 0), ("head", "head", "body", [0, 24, 0], 0),
            ("rightArm", "armR", "body", [-R["arm"], 22, 0], -1), ("leftArm", "armL", "body", [R["arm"], 22, 0], 1),
            ("rightLeg", "legR", "body", [-R["leg"], 12, 0], -1), ("leftLeg", "legL", "body", [R["leg"], 12, 0], 1))
    for name, src, parent, pivot, sd in plan:
        cubes = old[src].get("cubes", [])
        if sd:   # slide the sleeve / trouser leg onto the vanilla limb
            want = R["suit_arm"] if "Arm" in name else R["suit_leg"]; had = 6.4 if "Arm" in name else 2.0
            for c in cubes: c["origin"][0] = round(c["origin"][0] + sd * (want - had), 2)
        bones.append({"name": name, "parent": parent, "pivot": pivot, "cubes": cubes})
    g["bones"] = bones
    g["description"].update(identifier=f"geometry.qol_suit_{kind}", visible_bounds_width=2, visible_bounds_height=3, visible_bounds_offset=[0, 1.5, 0])
    wj(os.path.join(RP, "models", "entity", f"astronaut_{kind}.geo.json"), geo)
    open(os.path.join(RP, "textures", "entity", f"qol_suit_{kind}.png"), "wb").write(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))

def client(kind, V):
    d = load(os.path.join(V, "resource_pack", "entity", f"{kind}.entity.json")); e = d["minecraft:client_entity"]["description"]
    e["identifier"] = f"qol:astronaut_{kind}"
    for key in ("textures", "geometry"): e[key].pop("baby", None)
    e["textures"]["suit"] = f"textures/entity/qol_suit_{kind}"; e["geometry"]["suit"] = f"geometry.qol_suit_{kind}"
    e["materials"]["suit"] = "entity_alphatest"
    base = "controller.render.husk" if kind == "husk" else "controller.render.default"
    e["render_controllers"] = [base, "controller.render.qol_suit"]
    e["spawn_egg"] = {"base_color": "#d0cec6", "overlay_color": "#d46e28" if kind == "husk" else "#9c3e22"}
    wj(os.path.join(RP, "entity", f"astronaut_{kind}.entity.json"), d)

DROP = re.compile(r"transform|convert|camel|jockey|rider|baby|born|frostbite|environment_sensor")
def server(kind, V):
    d = load(os.path.join(V, "behavior_pack", "entities", f"{kind}.json")); e = d["minecraft:entity"]
    e["description"] = {"identifier": f"qol:astronaut_{kind}", "is_spawnable": True, "is_summonable": True, "is_experimental": False, "spawn_category": "monster"}
    c = e["components"]; c["minecraft:type_family"] = {"family": ["qol_astronaut", "undead", "monster", "mob"] + (["zombie"] if kind == "husk" else ["skeleton"])}
    for k in ("minecraft:environment_sensor", "minecraft:offspring", "minecraft:spawn_egg_interaction", "minecraft:behavior.stomp_turtle_egg", "minecraft:behavior.mount_pathing", "minecraft:behavior.find_mount"):
        if kind == "husk" or k != "minecraft:environment_sensor": c.pop(k, None)
    if kind == "husk":
        groups = e["component_groups"]; adult = dict(groups["minecraft:zombie_husk_adult"]); adult.pop("minecraft:behavior.mount_pathing", None); adult.pop("minecraft:rideable", None)
        c.update(adult); e.pop("component_groups"); e.pop("events")
    wj(os.path.join(H, "entities", f"astronaut_{kind}.json"), d)

def lang():
    names = {}
    for k, n in NAMES.items(): names[f"entity.qol:astronaut_{k}.name"] = n; names[f"item.spawn_egg.entity.qol:astronaut_{k}.name"] = n + " Spawn Egg"
    p = os.path.join(RP, "texts", "en_US.lang"); L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
    open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")

def picture():
    D.sheet([D.V(D.undead("a", D.SUITS["a"], k)) for k in ("husk", "parched")] + [D.V(D.undead("a", D.SUITS["a"], "husk", suit_only=True))],
            ["Dead astronaut (husk)", "Old astronaut (parched)", "The suit alone (the real mob goes inside)"], os.path.join(os.path.dirname(H), "images", "astronauts.gif"), ("head",), "shambling", (-34, 0), yaw=30, cview=(18, 6), still=4)

if __name__ == "__main__":
    V = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/mojang/bedrock-samples"
    wj(os.path.join(RP, "render_controllers", "qol_suit.render_controllers.json"), {"format_version": "1.8.0", "render_controllers": {"controller.render.qol_suit": {
        "geometry": "Geometry.suit", "materials": [{"*": "Material.suit"}], "textures": ["Texture.suit"]}}})
    for kind in ("husk", "parched"): suit(kind); client(kind, V); server(kind, V)
    lang(); picture(); print("astronauts made")
