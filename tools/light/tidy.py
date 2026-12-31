"""Tidies the moves of the big looks as they lie in the pack: the drawings and moves in tools/ stay as they were accepted.
    python3 tools/light/tidy.py                 all of LOOKS, or name them. Run it after tools/looks_to_zoo.py, which writes the files anew; once, because each pass may be off by a little more
 1. A key stays only where a straight line between its neighbours, which is what the game draws, would be off by more than TURN degrees or SHIFT units.
 2. A move that repeats and ends in another pose than it began goes back in half a second, instead of jumping. Not the runs: they are whole strides, and a pause there would trip it.
 3. EYES: while it walks it blinks as when it stands. The eyes leave the walk and become a clip of their own, which runs by the clock and not by the steps."""
import json, sys
from pathlib import Path
RP = Path(__file__).resolve().parents[2] / "QoL_RP"; TURN, SHIFT, BACK = .12, .02, .5
LOOKS = [f"look_therizinosaurus_{s}" for s in ("canon", "condor", "cassowary", "crane")] + ["look_baryonyx_concept", "look_baryonyx_fossil_mix"]
EYES = {**{n: ("lid",) for n in LOOKS[:4]}, "look_baryonyx_fossil_mix": ("eyes_",)}
THINNED = {"look_therizinosaurus_canon"}      # its clips come out of its own program with no key to spare: a second pass moved its pouch by a unit and saved a tenth. Only its eyes are parted
end = lambda v, k: v[k] if isinstance(v, dict) else v
same = lambda a, b, e: max(abs(x - y) for x, y in zip(a, b)) <= e
def thin(ch, tol):
    ks = sorted(ch, key=float)
    if any(isinstance(ch[k], dict) for k in ks): return ch                                # eyes that change from one picture to the next
    P = [(float(k), ch[k]) for k in ks]; keep, i = [0], 0
    while i < len(P) - 1:
        j = i + 1
        for n in range(i + 2, len(P)):
            (a, x), (b, y) = P[i], P[n]
            if all(same([p + (q - p) * (t - a) / (b - a) for p, q in zip(x, y)], v, tol) for t, v in P[i + 1:n]): j = n
            else: break
        keep.append(j); i = j
    out = {ks[k]: ch[ks[k]] for k in keep}; return ch[ks[0]] if all(same(v, ch[ks[0]], 1e-9) for v in out.values()) else out
def close(c):
    """goes back to the first pose, softly; what changes at once does so halfway"""
    L = c["animation_length"]; far = [(ch, k) for b in c["bones"].values() for k, ch in b.items() if isinstance(ch, dict) and not same(end(ch[min(ch, key=float)], "post"), end(ch[max(ch, key=float)], "pre"), 1e-6)]
    if not any(k == "rotation" and not same(end(ch[min(ch, key=float)], "post"), end(ch[max(ch, key=float)], "pre"), 2.5) for ch, k in far): return False
    for ch, k in far:
        a, b = end(ch[max(ch, key=float)], "pre"), end(ch[min(ch, key=float)], "post")
        if k == "scale": ch[f"{L + BACK / 2:.3f}"] = {"pre": a, "post": b}; ch[f"{L + BACK:.3f}"] = b
        else: ch.update({f"{L + BACK * q:.3f}": [round(x + (y - x) * q * q * (3 - 2 * q), 4) for x, y in zip(a, b)] for q in (.2, .4, .6, .8, 1.)})
    c["animation_length"] = round(L + BACK, 3); return True
def tidy(n):
    p = RP / f"animations/{n}.animation.json"; x = json.loads(p.read_text()); A = x["animations"]; at = lambda s: f"animation.qol_{n}.{s}"; was = p.stat().st_size; shut = []
    if n in EYES and at("eyes") not in A:
        mine = lambda b: b.startswith(EYES[n]); A[at("eyes")] = {"loop": True, "animation_length": A[at("idle")]["animation_length"], "bones": {b: json.loads(json.dumps(v)) for b, v in A[at("idle")]["bones"].items() if mine(b)}}
        for b in [b for b in A[at("walk")]["bones"] if mine(b)]: del A[at("walk")]["bones"][b]
        q = RP / f"entity/{n}.entity.json"; e = json.loads(q.read_text()); e["minecraft:client_entity"]["description"]["animations"]["eyes"] = at("eyes"); q.write_text(json.dumps(e, separators=(",", ":")) + "\n")
        q = RP / f"animation_controllers/{n}.animation_controllers.json"; e = json.loads(q.read_text()); c, = e["animation_controllers"].values(); c["states"]["walk"]["animations"].append("eyes"); q.write_text(json.dumps(e, separators=(",", ":")) + "\n")
    for a, c in A.items():
        if c.get("loop") and "anim_time_update" not in c and ".run" not in a and close(c): shut.append(a.rsplit(".", 1)[1])
        for b in c["bones"].values():
            for k, ch in b.items():
                if isinstance(ch, dict) and n not in THINNED: b[k] = thin(ch, TURN if k == "rotation" else SHIFT)
    p.write_text(json.dumps(x, separators=(",", ":")) + "\n"); print(f"{n}: {was // 1000} -> {p.stat().st_size // 1000} KB; now they close: {', '.join(shut) or 'none'}")
if __name__ == "__main__":
    for n in sys.argv[1:] or LOOKS: tidy(n)
