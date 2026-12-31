"""Writes the numbers of a clip file as short as they go: 0 for 0.0, "1.55" for "1.5500", no blanks. Not one value changes, and it stops if one would.
    python3 tools/light/short.py look_diprotodon_adult ...      names in QoL_RP/animations; without names, the seven of the first family
It saves text to read, hardly any download: the zip squeezes the noughts by itself. quad.py writes this way from the start."""
import json, re, sys
from pathlib import Path
RP = Path(__file__).resolve().parents[2] / "QoL_RP/animations"; SEVEN = "diprotodon echidna megatherium palorchestes pangolin thylacoleo whollydooleya".split(); TIME = re.compile(r"\d+(\.\d+)?")
def once(pairs):
    if len({k for k, _ in pairs}) < len(pairs): raise ValueError("a name twice in one place: the game may read the other one")
    return dict(pairs)
def at(k): return str(float(k)) if TIME.fullmatch(k) else k
def short(o):
    if isinstance(o, dict): return once([(at(k), short(v)) for k, v in o.items()])
    if isinstance(o, list): return [short(v) for v in o]
    return int(o) if isinstance(o, float) and o == int(o) else o
def flat(o, way=()):
    """every value with its way to it, times as numbers: what the game reads"""
    if isinstance(o, dict): return [e for k, v in o.items() for e in flat(v, (*way, float(k) if TIME.fullmatch(k) else k))]
    if isinstance(o, list): return [e for i, v in enumerate(o) for e in flat(v, (*way, i))]
    return [(way, o)]
def shorten(p):
    was = p.read_text(encoding="utf-8"); old = json.loads(was, object_pairs_hook=once); new = json.dumps(short(old), separators=(",", ":"), ensure_ascii=False) + "\n"
    if flat(json.loads(new)) != flat(old): raise SystemExit(f"{p.name}: a value would change, nothing written")
    p.write_text(new, encoding="utf-8"); return len(was), len(new), len(flat(old))
if __name__ == "__main__":
    for p in [RP / f"{n}.animation.json" for n in sys.argv[1:]] or sorted(q for n in SEVEN for q in RP.glob(f"look_{n}*.json")):
        a, b, n = shorten(p); print(f"{p.name}: {a // 1000} -> {b // 1000} KB, {n} values as they were")
