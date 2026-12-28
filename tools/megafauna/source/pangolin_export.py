"""Bedrock files of the giant pangolin: three forms, five coats, young, ball, skull. A plate becomes a turned box of its parent bone, not a bone.
uv run -q --with pillow --with numpy python pangolin_export.py <form>|young ...   -> export/pangolin/
Stops if a coat changes shape or texture layout, or if the written boxes do not land where the preview draws them."""
import json, sys
from pangolin_v2 import *
from export import export
DIR = f"{OUT}/export/pangolin"; os.makedirs(DIR, exist_ok=True)
N = 10; to = lambda a, b: [blend(a, b, ease(0, 1, i / N)) for i in range(N + 1)]
FILMS = [("stand", [WALK], 1, True), ("rise", to(WALK, UP), .6, False), ("close", to(WALK, CURL), .36, False)]; ROLL = [("roll", [{"ball": r(-90 * i)} for i in range(5)], 1, True)]

def merge(geo):
    """plate bones -> boxes with their own pivot and rotation in the parent bone"""
    for g in geo["minecraft:geometry"]:
        by = {b["name"]: b for b in g["bones"]}
        for b in g["bones"]:
            if b["name"][0] == "_": by[b["parent"]].setdefault("cubes", []).extend({"origin": c["origin"], "size": c["size"], "pivot": b["pivot"], "rotation": b["rotation"], "uv": c["uv"]} if any(b.get("rotation", Z)) else c for c in b.get("cubes", []))
        g["bones"] = [b for b in g["bones"] if b["name"][0] != "_"]
    return geo
def corners(geo):
    """reads the file back: every corner of every box, in the file's own space"""
    B = {b["name"]: b for b in geo["minecraft:geometry"][0]["bones"]}; memo = {}
    def turn(R, t, o): p = A(*o["pivot"]); a, b, c = o.get("rotation", Z); Q = mirrored(a, b, c); return R @ Q, R @ (p - Q @ p) + t
    def bone(n):
        if n not in memo: b = B[n]; memo[n] = turn(*(bone(b["parent"]) if "parent" in b else (I, A(0, 0, 0))), b)
        return memo[n]
    o = []
    for n, b in B.items():
        for c in b.get("cubes", []):
            R, t = turn(*bone(n), c) if "rotation" in c else bone(n); o += [R @ (A(*c["origin"]) + A(*c["size"]) * A(i, j, k)) + t for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    return np.array(o)
def mirrored(a, b, c):
    """Bedrock x runs the other way: file (a, b, c) is our (-a, -b, c) seen in a mirror"""
    X = np.diag([-1., 1, 1]); return X @ rot(-a, -b, c) @ X
def drawn(m): return np.array([(R @ (c[0] + c[1] * A(i, j, k)) + t) * A(-1, 1, 1) for R, t, cs in D.items(m, {}) for c in cs for i in (0, 1) for j in (0, 1) for k in (0, 1)])
def apart(a, b):
    """furthest any corner of a is from the nearest corner of b"""
    return max(np.sqrt(((b[None] - a[i:i + 400, None]) ** 2).sum(-1)).min(1).max() for i in range(0, len(a), 400))

def write(make, name, films, skull=False):
    first = None; kb = 0; w = lambda f, d: json.dump(d, open(f"{DIR}/{f}", "w"), separators=(",", ":"))
    for i, coat in enumerate(COATS):
        m = make(coat); spec, bare, im, rep = export(m, films, ident=name); geo = merge(spec["files"]["geometry"]); spec["files"]["client_entity"]["minecraft:client_entity"]["description"]["scripts"]["scale"] = str(round(SIZE / m.den, 4)); s = json.dumps(geo); first = first or s; assert s == first, (name, coat, "shape or layout changed")
        f = f"{DIR}/qol_{name}_{i}_{coat.replace(' ', '_')}.png"; Image.fromarray(im).save(f, optimize=True); kb += os.path.getsize(f) / 1024
        if i: continue
        a, b = corners(geo), drawn(m); gap = max(apart(a, b), apart(b, a)); assert gap < .09 and len(a) == len(b), (name, "boxes moved", gap)
        w(f"{name}.mobspec.json", spec); w(f"{name}.geo.json", geo); w(f"{name}.animation.json", spec["files"]["animation"]); w(f"{name}.entity.json", spec["files"]["client_entity"])
        if skull:
            w(f"{name}_skull.geo.json", merge(bare)); [m.sole(x).save(f"{DIR}/{name}_print_{n}.png") for x, n in (("FL3", "front"), ("HL3", "hind"))]
        note = f"{len(a) // 8} boxes, {len(geo['minecraft:geometry'][0]['bones'])} bones, sheet {rep['sheet']}, furthest corner off {gap:.3f} units, hidden faces {rep['hidden']}, nudged {rep['nudged']}"
    print(f"{name}: {note}; 5 coats same layout, {kb:.0f} KB")
if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a == "young": write(lambda c: beast(coat=c, young=True), "pangolin_young", FILMS); continue
        s = "" if a == "armour" else "_" + a; write(lambda c: beast(a, c), "pangolin" + s, FILMS, a == "armour"); write(lambda c: ball(a, c), "pangolin_ball" + s, ROLL)
