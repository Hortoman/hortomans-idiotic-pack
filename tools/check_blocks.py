#!/usr/bin/env python3
"""Does the game know every block we build with? Checks names and states against Mojang's own list (blocks.json, from bedrock-samples).
python3 tools/check_blocks.py      the fill lists of all the zoo's islands, their lamps, and Babel's palette"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(HERE, "blocks.json")))
def wrong(name, states=None):
    """None when the game knows it, else what is wrong."""
    name = name.replace("minecraft:", "")
    if ":" in name: return None                                    # our own blocks
    if name not in D["blocks"]: return "no such block"
    for k, v in (states or {}).items():
        if k not in D["blocks"][name]: return "has no state " + k
        if v not in D["states"][k] and not (isinstance(v, bool) and int(v) in D["states"][k]) and not (v in (0, 1) and bool(v) in D["states"][k]): return f"{k} cannot be {v}"
def text(t):
    """'oak_log ["pillar_axis"="x"]', as a command writes it"""
    n, _, s = t.partition(" "); return wrong(n, {k: json.loads(v) for k, v in re.findall(r'"([^"]+)"=("[^"]*"|[^,\]]+)', s)})
if __name__ == "__main__":
    sys.path[:0] = [HERE, os.path.join(HERE, "..", "QoL_BP")]
    from zoo_common import dump; zoo = dump()
    import babel_tower as T
    bad = {t: text(t) for t in {o[6] for l in [zoo["ops"], zoo["lamps"], *(i["ops"] for i in zoo["isles"])] for o in l} if text(t)}; bad.update({t: "no such block after replace" for *_, t in zoo["lamps"] if " replace " in t and wrong(t.split(" replace ")[1])}); bad.update({"babel " + k: w for k, b in T.BL.items() if (w := wrong(b["name"], {s: v.v for s, v in b["states"].items()}))})
    src = "".join(open(os.path.join(HERE, "..", "QoL_BP", "scripts", f + ".js")).read() for f in ("marsgeo", "mars_deep", "mars_tubes", "mars_flora"))      # the land of Mars: every quoted word that is put down
    bad.update({"mars " + t: w for t in set(re.findall(r'"([a-z_]+)"', "".join(l for l in src.split("\n") if re.search(r"put\(|set\(|leaf|const n = q|SEDIMENT|LAVA|surf:", l)))) | set(re.findall(r"'(azalea[^']+)'", src)) if len(t) > 2 and t != "persistent_bit" and (w := text(t))})
    print("\n".join(f"{k}: {v}" for k, v in sorted(bad.items())) or "every block and state is known to " + D["version"]); sys.exit(bool(bad))
