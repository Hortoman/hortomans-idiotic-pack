"""Bones that nothing ever moves cost a phone almost as much as those that move (perf: MORE BONES, BONES STILL). This finds them in the finished animals of the pack and gives their boxes to their parent.
    python3 tools/light/bones.py                    who has them, most first
    python3 tools/light/bones.py --cut scorpion ... takes them out of every body of these animals, far ones and coats too, and of tools/small/models where they come from
A bone stays if a clip, a dance, a still of the animal, part_visibility, a script of its entity or a look-at of the game names it; if it is a root, holds a locator, or is one the game knows (head, rightItem, leftItem).
Also if it stands turned and carries one that stays: that one's own turn would no longer add up. Every corner of every face is then compared in every move: it stops if one is off by more than OFF.
After this, a new move cannot use a bone that went. The body as it was stays in tools/dance/whole: the dance maker reads the limbs from there, and a bone can be taken back from it.
Needs numpy and pillow."""
import argparse, json, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lean import fold; from plain import load, still; from unseen import pose, rot
ROOT = Path(__file__).resolve().parents[2]; RP, BP, WHOLE = ROOT / "QoL_RP", ROOT / "QoL_BP", ROOT / "tools/dance/whole"; OFF, GAME = .001, {"head", "rightitem", "leftitem"}
def num(x): x = round(float(x), 4) + 0.; return int(x) if x == int(x) else x
def read():
    """for each model: its file, who wears it, the bones somebody names, the clips it can play"""
    geo = {g["description"]["identifier"]: (p, g) for p in sorted(RP.glob("models/**/*.json")) for g in load(p).get("minecraft:geometry", [])}; anim = {k: v for p in RP.glob("animations/**/*.json") for k, v in load(p).get("animations", {}).items()}; rcs = {k: v for p in RP.glob("render_controllers/**/*.json") for k, v in load(p).get("render_controllers", {}).items()}
    dance = dict(re.findall(r'"([\w:]+)": "(\w+)"', (BP / "scripts/dance_data.js").read_text())); out = {}
    for p in sorted(RP.glob("entity/*.json")):
        d = load(p)["minecraft:client_entity"]["description"]; mine = set(d.get("animations", {}).values()) | {a for a in anim if a.startswith(f"animation.qol_dance.{dance.get(d['identifier'], '-')}.")}; clips = {a: anim[a] for a in mine if a in anim}
        named = {b.lower() for c in clips.values() for b in c.get("bones", {})} | {b.lower() for b in re.findall(r"bone_\w+\('(\w+)'", json.dumps(d))}
        for r in (list(x)[0] if isinstance(x, dict) else x for x in d.get("render_controllers", [])): named |= {b.lower() for k in ("part_visibility", "materials") for e in rcs.get(r, {}).get(k, []) for b in e}
        for i in d.get("geometry", {}).values():
            if i in geo: o = out.setdefault(i, dict(file=geo[i][0], g=geo[i][1], who=[], named=set(), clips={})); o["who"].append(d["identifier"].split(":")[1]); o["named"] |= named; o["clips"] |= clips
    return out
def stay(o):
    B = {b["name"]: b for b in o["g"]["bones"]}; keep = {n for n, b in B.items() if n.lower() in o["named"] | GAME or not b.get("parent") or any(k in b for k in ("locators", "poly_mesh", "binding"))}
    for n in list(keep):
        while (n := B[n].get("parent")) and n in B:
            if any(B[n].get("rotation", [0, 0, 0])): keep.add(n)
    return keep
def corners(g, clip, t):
    """where every corner of every box is: boxes in a fixed order, whatever bone holds them"""
    T = pose(g, clip, t); out = []
    for b in g["bones"]:
        R, m = T[b["name"]]
        for c in b.get("cubes", []):
            o, s = np.array(c["origin"], float), np.array(c["size"], float); p = np.array(c.get("pivot", [0, 0, 0]), float); Q = rot(*c.get("rotation", [0, 0, 0])); w = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)]) * s + o; out.append((json.dumps([c["size"], c["uv"], c.get("inflate", 0)]), ((w - p) @ Q.T + p) @ R.T + m))
    return out
def worst(a, b, clips):
    """the furthest any corner is from where it was, over every move; boxes with the same paint and size are matched by where they stand at rest"""
    x, y = corners(a, {}, 0), corners(b, {}, 0); free = {}; [free.setdefault(k, []).append(i) for i, (k, _) in enumerate(y)]; pair = []
    if sorted(k for k, _ in x) != sorted(k for k, _ in y): return 9e9
    for k, v in x: i = min(free[k], key=lambda i: np.abs(y[i][1] - v).max()); free[k].remove(i); pair.append(i)
    far = 0
    for c in [{}, *clips.values()]:
        c = {"bones": {b: {k: still(v, [1, 1, 1] if k == "scale" else [0, 0, 0]) for k, v in q.items() if k in ("rotation", "position", "scale")} for b, q in c.get("bones", {}).items()}, "animation_length": still(c.get("animation_length", 1), [1])}
        for t in np.linspace(0, c["animation_length"], 4): X, Y = corners(a, c, t), corners(b, c, t); far = max(far, max(np.abs(X[i][1] - Y[j][1]).max() for i, j in enumerate(pair)))
    return far
def cut(was, keep, clips):
    g = json.loads(json.dumps(was)); a = {"g": g, "clips": {}}
    if any(k in b for b in g["bones"] for k in ("mirror", "inflate", "reset")): raise SystemExit("a bone gives something to its boxes: teach this first")
    had = {id(c) for b in g["bones"] for c in b.get("cubes", [])}; order = [b["name"] for b in g["bones"]]; fold(a, keep); g = a["g"]
    for b in g["bones"]:
        for i, c in enumerate(b.get("cubes", [])):
            if id(c) in had: continue
            c = {k: [num(x) for x in v] if k in ("origin", "pivot", "rotation") else v for k, v in c.items()}
            if not any(c["rotation"]): c.pop("rotation"); c.pop("pivot")
            b["cubes"][i] = c
    far = worst(was, g, clips)
    if far > OFF: raise SystemExit(f"{g['description']['identifier']}: a corner moves {far:.4f}, nothing written")
    return g, far
def keep_whole(i, g):
    """the first cut keeps the body as it was; a second one, after new moves, adds nothing that is not there"""
    p = WHOLE / f"{i.removeprefix('geometry.')}.json"; WHOLE.mkdir(exist_ok=True); old = load(p) if p.exists() else None
    if old is None or not {b["name"] for b in g["bones"]} <= {b["name"] for b in old["bones"]}: p.write_text(json.dumps(g, separators=(",", ":")) + "\n", encoding="utf-8")
def write(p, i, g):
    was = p.read_text(encoding="utf-8"); x = json.loads(was); x["minecraft:geometry"] = [{**h, "bones": g["bones"]} if h["description"]["identifier"] == i else h for h in x["minecraft:geometry"]]
    p.write_text((json.dumps(x, indent=2) if was.startswith("{\n") else json.dumps(x, separators=(",", ":"))) + ("\n" if was.endswith("\n") else ""), encoding="utf-8")
if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument("names", nargs="*"); q.add_argument("--cut", action="store_true"); o = q.parse_args(); all_ = read(); n = 0
    for i, m in sorted(all_.items(), key=lambda e: len(stay(e[1])) - len(e[1]["g"]["bones"])):
        B = m["g"]["bones"]; gone = [b["name"] for b in B if b["name"] not in stay(m)]
        if not gone or o.names and not set(o.names) & set(m["who"]): continue
        n += len(gone); line = f"{i}: {len(B)} bones, {len(gone)} that nothing moves"
        if o.cut:
            keep = stay(m); g, far = cut(m["g"], keep, m["clips"]); keep_whole(i, m["g"]); write(m["file"], i, g); line += f"; now {len(g['bones'])}, no corner off by more than {far:.5f}"
            for s in (ROOT / "tools/small/models").glob(f"*/*/{m['file'].name.removeprefix('look_')}"):
                x = load(s)["minecraft:geometry"][0]
                if [b["name"] for b in x["bones"]] != [b["name"] for b in B]: raise SystemExit(f"{s}: not the same bones as in the pack, do it by hand")
                write(s, x["description"]["identifier"], cut(x, keep, m["clips"])[0]); line += f"; {s.relative_to(ROOT)} too"
        else: line += ": " + " ".join(gone[:12]) + (" ..." if len(gone) > 12 else "")
        print(line, flush=True)
    print(n, "bones in all")
