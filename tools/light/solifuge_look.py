"""Puts the redrawn body of the giant solifuge (`qol:solifuge`) into the pack, from the sources in tools/light/models: the light body and its three coats, and the clips of models/zoo/redrawn.
`walk` and `attack` are the first body's own clips: the joints stand where they stood. `idle` is new, because that one had none: the belly breathes, the jaws take turns to part and shut, the legs shift a little.
    python3 tools/light/solifuge_look.py"""
import json, math, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; RP = HERE.parents[1] / "QoL_RP"; SRC = HERE / "models/zoo/redrawn/solifuge_redrawn.animation.json"
STEP = 2.05                                                   # blocks it covers in one turn of its legs
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def save(p, d): p.write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8")
def wave(size, turns=1, late=0., axis=0, long=4., steps=16, up=False):
    """a soft swing that closes on itself; up: only to one side"""
    f = lambda t: (.5 - .5 * math.cos(2 * math.pi * (turns * t + late))) if up else math.sin(2 * math.pi * (turns * t + late)); return {f"{long * i / steps:.3f}": [round(size * f(i / steps), 2) if a == axis else 0 for a in range(3)] for i in range(steps + 1)}
if __name__ == "__main__":
    idle = {"ring0": wave(1.6), "head": wave(1.2, late=.2)}
    for s, late in (("R", 0.), ("L", .5)): idle |= {f"fangU{s}": wave(-7, 2, late, up=True, steps=24), f"fangL{s}": wave(8, 2, late, up=True, steps=24)}
    idle |= {f"leg{i}": wave(1.2, 1, i * .29, axis=1) for i in range(8)}; was = load(SRC)["animations"]; clips = {"idle": {"loop": True, "animation_length": 4., "bones": {b: {"rotation": r} for b, r in idle.items()}}, **{k: {**was[f"animation.qol_solifuge_redrawn.{k}"], "loop": True} for k in ("walk", "attack")}}
    clips["walk"]["anim_time_update"] = f"variable.step * {clips['walk']['animation_length'] / STEP:.4f}"
    save(RP / "animations/solifuge.animation.json", {"format_version": "1.8.0", "animations": {f"animation.qol_solifuge.{k}": c for k, c in clips.items()}})
    g = load(HERE / "models/solifuge_lean.geo.json"); g["minecraft:geometry"][0]["description"]["identifier"] = "geometry.qol_solifuge"; save(RP / "models/entity/solifuge.geo.json", g)
    for c in "abc": shutil.copyfile(HERE / f"models/qol_solifuge_{c}_lean.png", RP / f"textures/entity/qol_solifuge_{c}.png")
