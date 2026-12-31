"""What a device may be paying for, or losing, without need: view boxes, work off screen, clips always on, materials.
    python3 tools/check/draw_audit.py [pack root] [--only scorpion]       needs numpy; half a minute for the whole pack
View box (visible_bounds): the game stops drawing a mob when this box leaves the screen. Too small: a mob vanishes at the edge while part of it is in view.
Too large: it is drawn for nothing. Reach is measured from the boxes with every bone turned, at rest and at five moments of every clip, in blocks of the model before
the entity's scale. Whether the game scales the view box with the mob is not known here: at scale 1 or more a small box is a fault either way, under 1 perhaps not."""
import argparse, collections, json, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ik"))
from live import corners, turn, value

def load(p): return json.loads(re.sub(r"^\s*//.*$", "", p.read_text(encoding="utf-8"), flags=re.M))
def table(ch):
    if not isinstance(ch, dict): return ch
    k = sorted((float(t), v.get("post", v.get("pre")) if isinstance(v, dict) else v) for t, v in ch.items())
    return np.array([t for t, _ in k]), np.array([v if isinstance(v, list) else [v] * 3 for _, v in k], float)
def at(ch, t, rest): return np.array([np.interp(t, ch[0], ch[1][:, i]) for i in range(3)]) if isinstance(ch, tuple) else value(ch, t, rest)
def reach(g, clip, times):
    """for each moment: furthest corner to a side, and highest, in blocks; parts shrunk to nothing do not count"""
    B = {b["name"].lower(): b for b in g["bones"]}; ch = {k.lower(): {c: table(q) for c, q in v.items()} for k, v in clip.get("bones", {}).items()}
    pts = {n: np.concatenate([corners(c, b) for c in b["cubes"]]) for n, b in B.items() if b.get("cubes")}
    for t in times:
        W = {}; side = up = 0
        def bone(n):
            if n not in W:
                b, q = B[n], ch.get(n, {}); p = np.array(b.get("pivot", (0, 0, 0)), float)
                R = turn(at(q.get("rotation"), t, (0, 0, 0)) + np.array(b.get("rotation", (0, 0, 0)), float)) * at(q.get("scale"), t, (1, 1, 1)); x = p + at(q.get("position"), t, (0, 0, 0)) - R @ p
                if b.get("parent"): P, y = bone(b["parent"].lower()); R, x = P @ R, P @ x + y
                W[n] = R, x
            return W[n]
        for n, q in pts.items():
            R, x = bone(n)
            if np.linalg.norm(R, axis=0).max() > .05: P = q @ R.T + x; side = max(side, np.abs(P[:, [0, 2]]).max()); up = max(up, P[:, 1].max())
        yield side / 16, up / 16

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("root", nargs="?", default=Path(__file__).resolve().parents[2]); a.add_argument("--only", default=""); a = a.parse_args(); R = Path(a.root) / "QoL_RP"
geo = {g["description"]["identifier"]: g for p in R.glob("models/**/*.json") for g in load(p).get("minecraft:geometry", [])}
clips = {k: v for p in R.glob("animations/**/*.json") for k, v in load(p)["animations"].items()}
materials, busy, always, small, large, none, skipped = collections.Counter(), [], [], [], [], [], []
for p in sorted(R.glob("entity/**/*.json")):
    d = load(p)["minecraft:client_entity"]["description"]; n = d["identifier"].split(":")[-1]; s = d.get("scripts", {})
    if a.only not in n: continue
    materials.update(set(d.get("materials", {}).values()))
    busy += [f"{n}: {k}" for k in ("should_update_bones_and_effects_offscreen", "should_update_effects_offscreen") if s.get(k)]
    always.append((sum(isinstance(x, str) for x in s.get("animate", [])), n))
    g = geo.get(next(iter(d.get("geometry", {}).values()), None))
    if not g or not any(b.get("cubes") for b in g["bones"]): continue
    q = g["description"]; w, h = q.get("visible_bounds_width"), q.get("visible_bounds_height"); off = q.get("visible_bounds_offset", [0, 0, 0])
    if not w: none.append(n); continue
    seen = []; size = s.get("scale", 1)
    for k, c in [("rest", {})] + [(k, clips[v]) for k, v in d.get("animations", {}).items() if v in clips]:
        if re.search(r"query|math|variable|\b[qv]\.", json.dumps(c.get("bones", {})), re.I): skipped.append(f"{n}.{k}"); continue
        seen += [(*r, k) for r in reach(g, c, np.linspace(0, c.get("animation_length") or 1, 5) if c else [0])]
    rest, side, up = seen[0], max(seen), max((y, k) for _, y, k in seen)
    if rest[0] > w / 2 + .25 or rest[1] > off[1] + h / 2 + .25: small.append((1, f"{n}: view box {w} x {h}, the resting body needs {2 * rest[0]:.1f} x {rest[1]:.1f} high; scale {size}"))
    elif side[0] > w / 2 + 1 or up[0] > off[1] + h / 2 + 1: small.append((0, f"{n}: view box {w} x {h}; reaches {2 * side[0]:.1f} in {side[2]}, {up[0]:.1f} high in {up[1]}; scale {size}"))
    if w > 2 * 2 * side[0] and w - 2 * side[0] > 3: large.append(f"{n}: view box {w}, never wider than {2 * side[0]:.1f}")
def show(title, rows): print(f"\n{title}: {len(rows) or 'none'}", *rows, sep="\n  ")
print("materials:", ", ".join(f"{k} {v}" for k, v in materials.most_common()))
show("view box smaller than the body at rest", [m for r, m in small if r]); show("smaller than some move", [m for r, m in small if not r]); show("over twice the widest move", large); show("no view box", none)
show("worked out off screen too", busy); show("most clips always on", [f"{n}: {k}" for k, n in sorted(always, reverse=True)[:5]]); show("clips with formulas, not measured", skipped if len(skipped) < 20 else skipped[:20] + ["..."])
