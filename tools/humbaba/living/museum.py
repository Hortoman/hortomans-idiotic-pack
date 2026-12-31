"""The seven figures of the zoo's museum out of the bodies of the fight: same model and sheet, only a few moves each (a figure needs no chain of blows). Writes models/museum; then python3 tools/looks_to_zoo.py humbaba"""
import json, shutil
from pathlib import Path
M = Path(__file__).resolve().parent / "models"; SRC, OUT = M / "game", M / "museum"
PICK = dict(phase0=("idle", "walk"), phase1=("idle", "walk", "long_swipe", "overhead", "lunge", "frenzy", "skitter", "grab_bites", "burst"), phase2=("idle", "walk", "long_swipe", "overhead", "lunge", "frenzy", "fling", "grab_bites", "fall_apart"), phase3=("idle", "walk", "chain", "yank", "reel", "fall_apart"), phase4=("idle", "walk", "blade_sweep", "chain", "pounce", "whirl"), dying=("idle", "walk"), erased=("idle", "walk"))
shutil.rmtree(OUT, ignore_errors=True)
for n, keep in PICK.items():
    s, d, name = SRC / n, OUT / n, f"humbaba_{n}"; d.mkdir(parents=True); shutil.copy(s / f"{name}.geo.json", d); shutil.copy(s / f"{name}.entity.json", d)
    for p in s.glob("*.png"):
        if n == "erased" or p.stem.endswith("_a"): shutil.copy(p, d)
    a = json.loads((s / f"{name}.animation.json").read_text()); A = a["animations"]; own = {k.rsplit(".", 1)[1]: v for k, v in A.items()}
    if "peel" in own:
        for b, ch in own["peel"]["bones"].items():
            for c, v in ch.items(): own["idle"]["bones"].setdefault(b, {}).setdefault(c, v)
    missing = [k for k in keep if k not in own]; a["animations"] = {f"animation.{name}.{k}": own[k] for k in keep if k in own}; (d / f"{name}.animation.json").write_text(json.dumps(a, separators=(",", ":"))); print(n, "ok" if not missing else f"missing {missing}")
