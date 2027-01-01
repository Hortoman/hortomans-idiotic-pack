"""Do the client's files fit together? The server never reads them and the game drops a wrong name without a word.
    python3 tools/check/client_lint.py [pack root]       no dependencies, about 3 seconds; ends with 1 when something is wrong
Every name an entity or a held item uses must exist: body, picture, clip, controller, state, bone, material, property, variable, particle.
Names of the base game cannot be looked up from here: VANILLA lists the families we use. Handoff_check.py runs this; prove_client_lint.py proves it."""
import json, re, sys
from pathlib import Path

VANILLA = re.compile(r"textures/(entity/(parched|zombie)|misc)/|(controller\.)?animation\.(actor|humanoid|skeleton|zombie)\.|geometry\.(item_sprite|parched|zombie\.husk|humanoid\.armor\.(helmet|chestplate|leggings|boots))|controller\.render\.(default|husk|item_sprite|armor)$")
BY_THE_GAME = {"attack_time", "gliding_speed_value", "tcos0", "is_first_person", "swim_amount"}   # variables the game itself sets

def load(p): return json.loads(re.sub(r"^\s*//.*$", "", p.read_text(encoding="utf-8"), flags=re.M))
def names(x):
    for a in x or []: yield from [a] if isinstance(a, str) else a

def lint(root):
    """(what is wrong, bodies nobody uses)"""
    R, B = Path(root) / "QoL_RP", Path(root) / "QoL_BP"; bad = []
    geo, clips, controllers, renders = {}, {}, {}, {}
    for p in sorted(R.glob("models/**/*.json")):
        for g in load(p).get("minecraft:geometry", []):
            n = g["description"]["identifier"]; bones = [b["name"].lower() for b in g.get("bones", [])]
            if n in geo: bad.append(f"{n} is defined twice, again in {p.name}")
            geo[n] = set(bones)
            if len(geo[n]) != len(bones): bad.append(f"{n}: a bone stands twice")
            bad += [f"{n}: bone {b['name']} hangs on {b['parent']}, which is not there" for b in g.get("bones", []) if "parent" in b and b["parent"].lower() not in geo[n]]
    for folder, into in (("animations", clips), ("animation_controllers", controllers), ("render_controllers", renders)):
        for p in sorted(R.glob(f"{folder}/**/*.json")):
            for k, v in load(p).get(folder, {}).items():
                if k in into: bad.append(f"{k} is defined twice, again in {p.name}")
                into[k] = v
    particles = {load(p)["particle_effect"]["description"]["identifier"] for p in R.glob("particles/**/*.json")}
    server = {d["identifier"]: set(d.get("properties", {})) for p in B.glob("entities/**/*.json") for d in [load(p)["minecraft:entity"]["description"]]}
    picture = lambda t: any((R / (t + e)).exists() for e in (".png", ".tga"))
    client, used = set(), set()
    files = [(p, True) for p in sorted(R.glob("entity/**/*.json"))] + [(p, False) for p in sorted(R.glob("attachables/**/*.json"))]
    for p, entity in files:
        j = load(p); d = (j.get("minecraft:client_entity") or j.get("minecraft:attachable"))["description"]; n = d["identifier"]
        if entity: client.add(n)
        say = lambda m: bad.append(f"{p.name}: {m}")
        missing = lambda x, have: x not in have and not VANILLA.match(x)
        bodies = list(d.get("geometry", {}).values()); used |= set(bodies); known = bool(bodies) and all(g in geo for g in bodies)
        nowhere = lambda bone: known and not any(bone.lower() in geo[g] for g in bodies)
        for g in bodies:
            if missing(g, geo): say(f"no body {g}")
        for t in d.get("textures", {}).values():
            if not picture(t) and not VANILLA.match(t): say(f"no picture {t}")
        A, s = d.get("animations", {}), d.get("scripts", {})
        for v in A.values():
            if missing(v, controllers if v.startswith("controller.") else clips): say(f"no clip or controller {v}")
            for b in clips.get(v, {}).get("bones", {}):
                if nowhere(b): say(f"clip {v} moves {b}, a bone of none of its bodies")
        for a in names(s.get("animate")):
            if a not in A: say(f"animate names {a}, not in its animations")
        for v in A.values():
            c = controllers.get(v)
            if not c: continue
            if c.get("initial_state", "default") not in c["states"]: say(f"{v} starts in a state that is not there")
            for q, z in c["states"].items():
                bad += [f"{p.name}: {v}, state {q}, plays {a}, not in its animations" for a in names(z.get("animations")) if a not in A]
                bad += [f"{p.name}: {v}, state {q}, goes to {to}, no such state" for t in z.get("transitions", []) for to in t if to not in c["states"]]
        for r in names(d.get("render_controllers")):
            if missing(r, renders): say(f"no render controller {r}")
            if r not in renders: continue
            t = json.dumps(renders[r])
            for kind, have in (("Texture", d.get("textures", {})), ("Geometry", d.get("geometry", {})), ("Material", d.get("materials", {}))):
                lost = {x.lower() for x in re.findall(kind + r"\.(\w+)", t, re.I)} - {h.lower() for h in have}
                bad += [f"{p.name}: {r} asks for {kind}.{x}" for x in sorted(lost)]
            bad += [f"{p.name}: {r} hides {b}, a bone of none of its bodies" for v in renders[r].get("part_visibility", []) for b in v if "*" not in b and nowhere(b)]
        for fx in d.get("particle_effects", {}).values():
            if fx not in particles and not fx.startswith("minecraft:"): say(f"no particle {fx}")
        if n in server:
            text = json.dumps([d, [controllers.get(v) for v in A.values()], [clips.get(v) for v in A.values()], [renders.get(r) for r in names(d.get("render_controllers"))]])
            for q in sorted(set(re.findall(r"property\('([^']+)'\)", text)) - server[n]): say(f"asks for the property {q}, which the entity lacks")
            written = set(re.findall(r"\bv(?:ariable)?\.(\w+)\s*=[^=]", text))
            for q in sorted(set(re.findall(r"\bv(?:ariable)?\.(\w+)", text)) - written - BY_THE_GAME): say(f"reads variable.{q}, which nobody sets")
    bad += [f"{i} has no client file: it would be invisible" for i in sorted(set(server) - client)]
    bad += [f"{i} has a client file and no entity" for i in sorted(client - set(server)) if i.startswith("qol:")]
    in_blocks = "".join(p.read_text(encoding="utf-8") for p in B.glob("blocks/**/*.json"))
    return bad, [g for g in sorted(set(geo) - used) if g not in in_blocks], len(files)

if __name__ == "__main__":
    bad, idle, n = lint(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2])
    print(f"{n} client files, {len(bad)} faults", *bad, sep="\n  ")
    if idle: print("bodies no entity, held item or block uses:", *idle, sep="\n  ")
    sys.exit(bool(bad))
