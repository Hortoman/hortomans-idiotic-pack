"""Does client_lint.py catch what it says it catches? A small whole pack of one animal, then one fault for each rule.
    python3 tools/check/prove_client_lint.py        works in a folder of its own, deleted at the end"""
import copy, json, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from client_lint import lint

G, C, K, D = "geometry.qol_x", "animation.qol_x.walk", "controller.animation.qol_x.move", "controller.render.qol_x"
WHOLE = {
    "QoL_BP/entities/x.json": {"minecraft:entity": {"description": {"identifier": "qol:x", "properties": {"qol:mood": {}}}}},
    "QoL_BP/blocks/x.json": {},
    "QoL_RP/models/entity/x.geo.json": {"minecraft:geometry": [{"description": {"identifier": G}, "bones": [{"name": "body"}, {"name": "leg", "parent": "body"}]}]},
    "QoL_RP/animations/x.json": {"animations": {C: {"bones": {"leg": {}}}}},
    "QoL_RP/animation_controllers/x.json": {"animation_controllers": {K: {"initial_state": "still", "states": {"still": {"transitions": [{"go": "q.property('qol:mood') == 1 && v.pace > 0"}]}, "go": {"animations": ["walk"]}}}}},
    "QoL_RP/render_controllers/x.json": {"render_controllers": {D: {"geometry": "Geometry.default", "textures": ["Texture.default"], "materials": [{"*": "Material.default"}], "part_visibility": [{"leg": "q.is_on_ground"}]}}},
    "QoL_RP/particles/x.json": {"particle_effect": {"description": {"identifier": "qol:dust"}}},
    "QoL_RP/entity/x.json": {"minecraft:client_entity": {"description": {"identifier": "qol:x", "geometry": {"default": G}, "textures": {"default": "textures/entity/x"}, "materials": {"default": "entity"},
        "animations": {"walk": C, "move": K}, "scripts": {"pre_animation": ["v.pace = 1;"], "animate": ["move"]}, "render_controllers": [D], "particle_effects": {"dust": "qol:dust"}}}},
}
E, M, S, R = "QoL_RP/entity/x.json", "QoL_RP/models/entity/x.geo.json", "QoL_RP/animation_controllers/x.json", "QoL_RP/render_controllers/x.json"
ent = lambda p: p[E]["minecraft:client_entity"]["description"]
geo = lambda p: p[M]["minecraft:geometry"]
ctl = lambda p: p[S]["animation_controllers"][K]
ren = lambda p: p[R]["render_controllers"][D]
def twice(f): return lambda p: p.update({f.replace("x.", "y."): copy.deepcopy(p[f])})
FAULTS = [   # what is done to the pack, what must be said
    (twice(M), "is defined twice"), (twice("QoL_RP/animations/x.json"), "is defined twice"), (twice(S), "is defined twice"), (twice(R), "is defined twice"),
    (lambda p: geo(p)[0]["bones"].append({"name": "Leg"}), "a bone stands twice"),
    (lambda p: geo(p)[0]["bones"][1].update(parent="trunk"), "hangs on trunk"),
    (lambda p: ent(p)["geometry"].update(default="geometry.other"), "no body"),
    (lambda p: ent(p)["textures"].update(default="textures/entity/y"), "no picture"),
    (lambda p: ent(p)["animations"].update(walk="animation.other"), "no clip or controller"),
    (lambda p: ent(p)["animations"].update(move="controller.animation.other"), "no clip or controller"),
    (lambda p: p["QoL_RP/animations/x.json"]["animations"][C]["bones"].update(wing={}), "moves wing"),
    (lambda p: ent(p)["scripts"].update(animate=["moove"]), "animate names moove"),
    (lambda p: ctl(p).update(initial_state="asleep"), "starts in a state"),
    (lambda p: ctl(p)["states"]["go"].update(animations=["run"]), "plays run"),
    (lambda p: ctl(p)["states"]["go"].update(transitions=[{"rest": "1"}]), "goes to rest"),
    (lambda p: ent(p).update(render_controllers=["controller.render.other"]), "no render controller"),
    (lambda p: ren(p).update(textures=["Texture.night"]), "Texture.night"),
    (lambda p: ren(p).update(geometry="Geometry.baby"), "Geometry.baby"),
    (lambda p: ren(p).update(materials=[{"*": "Material.glow"}]), "Material.glow"),
    (lambda p: ren(p).update(part_visibility=[{"horn": "1"}]), "hides horn"),
    (lambda p: p["QoL_BP/entities/x.json"]["minecraft:entity"]["description"].update(properties={}), "asks for the property"),
    (lambda p: ent(p)["scripts"].update(pre_animation=[]), "reads variable.pace"),
    (lambda p: ent(p)["particle_effects"].update(dust="qol:smoke"), "no particle"),
    (lambda p: p.update({"QoL_BP/entities/y.json": {"minecraft:entity": {"description": {"identifier": "qol:y"}}}}), "would be invisible"),
    (lambda p: p.pop("QoL_BP/entities/x.json"), "no entity"),
]
def run(fault=None):
    pack = copy.deepcopy(WHOLE)
    if fault: fault(pack)
    with tempfile.TemporaryDirectory() as d:
        for f, j in pack.items():
            q = Path(d) / f; q.parent.mkdir(parents=True, exist_ok=True); q.write_text(json.dumps(j))
        t = Path(d) / "QoL_RP/textures/entity"; t.mkdir(parents=True); (t / "x.png").write_bytes(b"")
        return lint(d)[0]
missed = [f"the whole pack: {m}" for m in run()] + [f"fault {i + 1} went by unseen: {want}" for i, (fault, want) in enumerate(FAULTS) if not any(want in m for m in run(fault))]
print(f"{len(FAULTS)} faults put in, {len(FAULTS) - sum('unseen' in m for m in missed)} caught", *missed, sep="\n  ")
sys.exit(bool(missed))
