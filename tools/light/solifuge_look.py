"""Gets the redrawn solifuge ready for the zoo, where it stands beside today's: tools/light/models/zoo/redrawn, as tools/looks_to_zoo.py wants it. The body and the coats are those of tools/light/models;
walk and attack are today's own clips, untouched; `idle` is new, because today's has none: the belly breathes, the jaws take turns to part and shut, the legs shift a little.
    python3 tools/light/solifuge_look.py && python3 tools/looks_to_zoo.py solifuge      then QoL_BP/make_zoo.py runs by itself"""
import json, math, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; RP = HERE.parents[1] / "QoL_RP"; OUT, N = HERE / "models/zoo/redrawn", "solifuge_redrawn"
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def save(p, d): p.write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8")
def wave(size, turns=1, late=0., axis=0, long=4., steps=16, up=False):
    """a soft swing that closes on itself; up: only to one side"""
    f = lambda t: (.5 - .5 * math.cos(2 * math.pi * (turns * t + late))) if up else math.sin(2 * math.pi * (turns * t + late)); return {f"{long * i / steps:.3f}": [round(size * f(i / steps), 2) if a == axis else 0 for a in range(3)] for i in range(steps + 1)}
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); now = load(RP / "animations/solifuge.animation.json")["animations"]; idle = {"ring0": wave(1.6), "head": wave(1.2, late=.2)}
    for s, late in (("R", 0.), ("L", .5)): idle |= {f"fangU{s}": wave(-7, 2, late, up=True, steps=24), f"fangL{s}": wave(8, 2, late, up=True, steps=24)}
    idle |= {f"leg{i}": wave(1.2, 1, i * .29, axis=1) for i in range(8)}
    save(OUT / f"{N}.animation.json", {"format_version": "1.8.0", "animations": {f"animation.qol_{N}.idle": {"loop": True, "animation_length": 4., "bones": {b: {"rotation": r} for b, r in idle.items()}}, **{f"animation.qol_{N}.{k}": now[f"animation.qol_solifuge.{k}"] for k in ("walk", "attack")}}})
    save(OUT / f"{N}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{N}", "scripts": {"scale": "1.0"}}}}); shutil.copyfile(HERE / "models/solifuge_lean.geo.json", OUT / f"{N}.geo.json")
    for c in "abc": shutil.copyfile(HERE / f"models/qol_solifuge_{c}_lean.png", OUT / f"qol_{N}_{c}.png")
    print("ready:", *sorted(p.name for p in OUT.iterdir()))
