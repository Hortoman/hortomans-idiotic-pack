"""Fewer keys in finished animation files: a bone may be off by so much that nothing it carries moves more than `far` units (16 = a block) at that joint. A hip keeps its fifth of a degree, a finger tip gets a whole one. Reads and writes *.animation.json beside its *.geo.json.
    python3 slim_keys.py [--far .22] FOLDER ..."""
import json, sys
from pathlib import Path
import numpy as np
def thin(t, Y, e):
    keep = {0, len(t) - 1}; todo = [(0, len(t) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        w = ((t[a + 1:b] - t[a]) / (t[b] - t[a]))[:, None]; d = np.abs(Y[a + 1:b] - (Y[a] * (1 - w) + Y[b] * w)).max(1); i = int(d.argmax())
        if d[i] > e: k = a + 1 + i; keep.add(k); todo += [(a, k), (k, b)]
    return sorted(keep)
def slim(folder, far=.22):
    F = next(Path(folder).glob("*.animation.json")); G = json.loads(next(Path(folder).glob("*.geo.json")).read_text())["minecraft:geometry"][0]["bones"]; P = {b["name"]: np.array(b["pivot"], float) for b in G}; up = {b["name"]: b.get("parent") for b in G}; lever = {n: 3. for n in P}
    for b in G:
        pts = [P[b["name"]]] + [np.array(c["origin"], float) + np.array(c["size"], float) / 2 for c in b.get("cubes", ())]; n = b["name"]
        while n: lever[n] = max(lever[n], max(float(np.linalg.norm(p - P[n])) for p in pts)); n = up[n]
    A = json.loads(F.read_text()); a = b_ = 0
    for clip in A["animations"].values():
        for n, ch in clip.get("bones", {}).items():
            for w, c in ch.items():
                if not isinstance(c, dict) or w == "scale": continue
                K = list(c); a += len(K); t = np.array(list(map(float, K))); Y = np.array([c[k] for k in K], float); e = min(1.5, max(.2, np.degrees(far / lever[n]))) if w == "rotation" else .05; k = thin(t, Y, e); b_ += len(k); ch[w] = {K[i]: [round(v, 2) for v in c[K[i]]] for i in k}
    s0 = F.stat().st_size; F.write_text(json.dumps(A, separators=(",", ":"))); print(Path(folder).name, "keys", a, "->", b_, " KB", s0 >> 10, "->", F.stat().st_size >> 10)
if __name__ == "__main__":
    a = sys.argv[1:]; far = float(a.pop(a.index("--far") + 1)) if "--far" in a else .22; [slim(f, far) for f in a if f != "--far"]
