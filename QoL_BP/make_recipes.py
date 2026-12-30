#!/usr/bin/env python3
"""2.3.2: recipe variants. The recipes of 2.1.x - 2.3.1 (variant A, `recipes/<name>.json`, shapeless, format 1.21.60) never crafted in the user's game and the cause is unknown.
Until the Content Log (Settings > Creator) says why, every recipe also exists in two more formats under other identifiers (`<id>_b`, `<id>_c`): any that the game accepts crafts.
 B = format 1.20.10 with `unlock: AlwaysUnlocked` (the form Microsoft's own troubleshooting page shows, plus an explicit unlock)
 C = format 1.12 (the oldest form of the wiki examples) with `priority: 0`
Variant A files are the master: edit those, then run `python3 make_recipes.py`.  Files named *_b.json / *_c.json are generated and overwritten."""
if __name__ == "__main__": __import__("guard").old(__file__)
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "recipes")
def variants(a):
    body = a["minecraft:recipe_shapeless"]
    out = {}
    for suffix, fv, extra in (("b", "1.20.10", {"unlock": {"context": "AlwaysUnlocked"}}), ("c", "1.12", {"priority": 0})):
        b = json.loads(json.dumps(body)); b["description"]["identifier"] += "_" + suffix; b.update(extra)
        out[suffix] = {"format_version": fv, "minecraft:recipe_shapeless": b}
    return out
if __name__ == "__main__":
    for f in sorted(glob.glob(os.path.join(D, "*.json"))):
        name = os.path.basename(f)[:-5]
        if name.endswith("_b") or name.endswith("_c"): continue
        a = json.load(open(f))
        if "minecraft:recipe_shapeless" not in a: continue
        for s, v in variants(a).items(): json.dump(v, open(os.path.join(D, f"{name}_{s}.json"), "w"), indent=2)
    print(len(glob.glob(os.path.join(D, "*.json"))), "recipe files")
