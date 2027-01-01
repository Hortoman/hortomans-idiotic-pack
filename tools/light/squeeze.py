"""Packs what goes into the download tighter. tools/release.py calls it on its copies; the repository keeps the originals, so no make_*.py has to know.
    uv run --python 3.12 --with pillow --with numpy --with pyoxipng==9.1.1 python tools/light/squeeze.py          what it saves, kind by kind; writes nothing
    ... squeeze.py --prove                                                                                         and measures the clips again with the other eye, unseen.pose
Pictures: packed again without loss, read back and compared, the colour under see-through texels too. The kinds of PNG stay those the pack has always had (no grey, no texels under 8 bits).
Bodies: the same values without blanks and noughts. Paint, boxes and bones keep every digit.
Clips: turns with one decimal, places with two, as long as no corner of any bone moves LIMIT blocks away from where the original puts it, at the animal's largest size, at every key and half way between two.
    Where it would, the bones with the longest reach get a digit more, then all of them, and at last the clip stays as it was. Times, sizes and formulas are never rounded. What is held in the hand or worn is left alone: it is seen from a hand's breadth.
    The limit holds for each clip by itself: two that play together may add up."""
import io, json, re, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE)); import short
LIMIT, FAR = .02, (1e9, 6, 3, 1.5, .8, .4, .2)          # blocks; bones that reach farther than this many blocks get the digit more
def load(b): return json.loads(re.sub(r"(?m)^\s*//.*$", "", b.decode("utf-8-sig")), object_pairs_hook=short.once)
def text(d): return json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode()
# ---- pictures
def picture(b):
    import oxipng
    from PIL import Image
    new = oxipng.optimize_from_memory(b, level=4, optimize_alpha=False, grayscale_reduction=False, bit_depth_reduction=False, strip=oxipng.StripChunks.safe()); x, y = (Image.open(io.BytesIO(q)).convert("RGBA") for q in (b, new))
    if x.size != y.size or x.tobytes() != y.tobytes(): raise SystemExit("a picture came back different")
    return new if len(new) < len(b) else b
# ---- bodies
def body(b):
    d = load(b); new = text(short.short(d)); return new if short.flat(json.loads(new)) == short.flat(d) and len(new) < len(b) else b
# ---- clips
numbers = lambda v: isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) for x in v)
def turned(v):
    """many turns at once, as unseen.rot does one"""
    a = np.radians(v * [-1, 1, -1]); (x, y, z), (X, Y, Z) = np.moveaxis(np.cos(a), -1, 0), np.moveaxis(np.sin(a), -1, 0)
    return np.stack([np.stack([z * y, z * Y * X - Z * x, z * Y * x + Z * X], -1), np.stack([Z * y, Z * Y * X + z * x, Z * Y * x - z * X], -1), np.stack([-Y, y * X, y * x], -1)], -2)
class Body:
    """the bones of a model: who hangs from whom, and the box round what each carries"""
    def __init__(s, g, size):
        B = {b["name"].lower(): b for b in g["bones"]}; s.names = []; s.size = size
        def add(n):
            if n in s.names: return
            p = B[n].get("parent", "").lower()
            if p in B: add(p)
            s.names.append(n)
        for n in B: add(n)
        at = {n: i for i, n in enumerate(s.names)}; s.at = at; s.up = np.array([at.get(B[n].get("parent", "").lower(), -1) for n in s.names]); deep = []
        for i, u in enumerate(s.up): deep.append(0 if u < 0 else deep[u] + 1)
        s.levels = [np.flatnonzero(np.array(deep) == d) for d in range(max(deep) + 1)]; s.pivot = np.array([B[n].get("pivot", [0, 0, 0]) for n in s.names], float); s.rest = np.array([B[n].get("rotation", [0, 0, 0]) for n in s.names], float); s.box = np.zeros((len(s.names), 8, 3)); s.full = np.zeros(len(s.names), bool)
        for i, n in enumerate(s.names):
            C = []
            for c in B[n].get("cubes", []):
                o, z = np.array(c["origin"], float) - c.get("inflate", 0), np.array(c["size"], float) + 2 * c.get("inflate", 0); q = np.array([o + z * [j & 1, j >> 1 & 1, j >> 2] for j in range(8)]); p = np.array(c.get("pivot", o + z / 2), float); C.append((q - p) @ turned(np.array(c.get("rotation", [0, 0, 0]), float)).T + p)
            C += [np.array([v if isinstance(v, list) else v["offset"]], float) for v in B[n].get("locators", {}).values()]
            if C: C = np.concatenate(C); lo, hi = C.min(0), C.max(0); s.box[i] = [lo + (hi - lo) * [j & 1, j >> 1 & 1, j >> 2] for j in range(8)]; s.full[i] = True
        R, t = s.stand(s.rest[None], np.zeros((1, len(B), 3)), np.ones((1, len(B), 3))); w = np.einsum("nij,nkj->nki", R[0], s.box) + t[0][:, None]; s.reach = np.zeros(len(B))
        for i in range(len(B)):
            if not s.full[i]: continue
            j = i
            while j >= 0: s.reach[j] = max(s.reach[j], np.linalg.norm(w[i] - (R[0, j] @ s.pivot[j] + t[0, j]), axis=1).max() * size / 16); j = s.up[j]
    def stand(s, turn, place, size):
        Q = turned(turn) * np.maximum(size, 1e-4)[..., None, :]; m = s.pivot - np.einsum("tnij,nj->tni", Q, s.pivot) + place; R, t = Q.copy(), m.copy()
        for l in s.levels[1:]: u = s.up[l]; R[:, l] = R[:, u] @ Q[:, l]; t[:, l] = np.einsum("tnij,tnj->tni", R[:, u], m[:, l]) + t[:, u]
        return R, t
    def moves(s, clip, T):
        """turn, place and size of every bone at the times T; what is a formula stands still"""
        out = [np.repeat(s.rest[None], len(T), 0), np.zeros((len(T), len(s.names), 3)), np.ones((len(T), len(s.names), 3))]
        for b, c in clip.get("bones", {}).items():
            i = s.at.get(b.lower())
            if i is None: continue
            for o, k in zip(out, ("rotation", "position", "scale")):
                v = c.get(k); base = s.rest[i] if k == "rotation" else 0
                if numbers(v): o[:, i] = base + np.array(v, float)
                elif isinstance(v, (int, float)): o[:, i] = base + v
                elif isinstance(v, dict):
                    K = sorted(v, key=float); V = [v[q].get("post", v[q].get("pre")) if isinstance(v[q], dict) else v[q] for q in K]
                    if all(map(numbers, V)): V = np.array(V, float); t = [float(q) for q in K]; o[:, i] = base + np.stack([np.interp(T, t, V[:, j]) for j in range(3)], -1)
        return out
    def corners(s, clip, T): R, t = s.stand(*s.moves(clip, T)); f = s.full; return np.einsum("tnij,nkj->tnki", R[:, f], s.box[f]) + t[:, f][:, :, None]
def times(clip):
    t = sorted({0., *(float(k) for b in clip.get("bones", {}).values() for v in b.values() if isinstance(v, dict) for k in v)}); return np.array(sorted({*t, *((a + b) / 2 for a, b in zip(t, t[1:]))}))
def cut(clip, more, finer=0):
    """fewer digits; `more` holds the bones that keep one more"""
    def few(v, d): return [round(x, d) for x in v]
    def channel(k, v, d): return v if k not in ("rotation", "position") else few(v, d) if numbers(v) else {t: few(x, d) for t, x in v.items()} if isinstance(v, dict) and all(map(numbers, v.values())) else v
    return {**clip, "bones": {b: {k: channel(k, v, finer + (b.lower() in more) + (1 if k == "rotation" else 2)) for k, v in c.items()} if isinstance(c, dict) else c for b, c in clip.get("bones", {}).items()}}
def clips(job):
    """one file: its new bytes, and for each clip how far its farthest corner strays, in blocks (None: left as it was)"""
    b, worn = job; d = load(b); told = {}; made = {}
    for name, clip in d["animations"].items():
        on = [made.get((id(g), z)) or made.setdefault((id(g), z), Body(g, z)) for g, z in worn.get(name, [])]; told[name] = None
        if not on or not clip.get("bones"): continue
        T = times(clip); was = [o.corners(clip, T) for o in on]
        for far, finer in [(f, 0) for f in FAR] + [(1e9, 1), (1e9, 2)]:
            new = cut(clip, {n for o in on for n, r in zip(o.names, o.reach) if r > far}, finer); off = max(float(np.linalg.norm(o.corners(new, T) - w, axis=-1).max(initial=0)) * o.size / 16 for o, w in zip(on, was))
            if off < LIMIT: d["animations"][name] = new; told[name] = off; break
    new = text(short.short(d)); return (new, told) if len(new) < len(b) else (b, dict.fromkeys(told))
def wearers(pack):
    """{clip: [(body, size)]}: every body that plays it, at its largest. A clip that only scripts name goes with each body that has all its bones"""
    G, size, play, hand = {}, {}, {}, set(); known = {k: load(b) for k, b in pack.items() if k.endswith(".json") and k.startswith(("QoL_RP/models/", "QoL_RP/animations/", "QoL_RP/entity/", "QoL_RP/attachables/", "QoL_BP/entities/"))}; grown = {}
    for n, b in known.items():
        if n.startswith("QoL_RP/models/"): G.update({g["description"]["identifier"]: g for g in b.get("minecraft:geometry", [])})
        if n.startswith("QoL_BP/entities/"): e = b["minecraft:entity"]; grown[e["description"]["identifier"]] = max([1., *(float(v) for v in re.findall(r'"minecraft:scale":\s*\{\s*"value":\s*([\d.]+)', json.dumps(e)))])
    steady = {}                                                                                      # a clip that holds a root bone at another size makes the whole animal larger
    for n, b in known.items():
        if n.startswith("QoL_RP/animations/"):
            for name, c in b["animations"].items(): steady[name] = max([1., *(float(x) for o in c.get("bones", {}).values() if isinstance(o, dict) for v in [o.get("scale")] for x in (v if isinstance(v, list) else [v]) if isinstance(x, (int, float))), ])
    for n, b in known.items():
        if not n.startswith(("QoL_RP/entity/", "QoL_RP/attachables/")): continue
        d = next(v for k, v in b.items() if k != "format_version")["description"]; mine = [a for a in d.get("animations", {}).values() if isinstance(a, str)]
        if n.startswith("QoL_RP/attachables/") or d["identifier"] == "minecraft:player": hand.update(mine); continue
        s = d.get("scripts", {}).get("scale", 1); s = max([float(x) for x in re.findall(r"\d+\.?\d*", str(s))] or [1]) * grown.get(d["identifier"], 1) * max([steady.get(a, 1) for a in mine] or [1])
        for g in d.get("geometry", {}).values():
            if g in G:
                size[g] = max(size.get(g, 0), s)
                for a in mine: play.setdefault(a, set()).add(g)
    have = {i: {b["name"].lower() for b in g["bones"]} for i, g in G.items()}; out = {}
    for n, b in known.items():
        if not n.startswith("QoL_RP/animations/"): continue
        for name, c in b["animations"].items():
            if name in hand or any(w in name for w in ("idle_hand", "qol_held", "laser_gun")): continue
            need = {x.lower() for x in c.get("bones", {})}; once = {}
            for i in play.get(name) or [i for i, h in have.items() if need and need <= h and i in size]:
                k = json.dumps([[{q: v for q, v in x.items() if q != "uv"} for x in o.get("cubes", [])] + [{q: v for q, v in o.items() if q != "cubes"}] for o in G[i]["bones"]])
                if k not in once or once[k][1] < size[i]: once[k] = G[i], size[i]
            out[name] = list(once.values())
    return out
def squeeze(pack, work=4):
    """{name: bytes} in, the same names out, lighter. Also how far each clip strays"""
    out = dict(pack); png = [n for n in pack if n.endswith(".png")]; mob = [n for n in pack if n.startswith("QoL_RP/models/")]; ani = [n for n in pack if n.startswith("QoL_RP/animations/")]; worn = wearers(pack); told = {}
    jobs = [(pack[n], {a: worn[a] for a in load(pack[n])["animations"] if worn.get(a)}) for n in ani]
    with ProcessPoolExecutor(work) as pool:
        for n, (b, t) in zip(ani, pool.map(clips, jobs)): out[n] = b; told.update(t)
        out.update(zip(mob, pool.map(body, [pack[n] for n in mob])))
    with ThreadPoolExecutor(2) as pool: out.update(zip(png, pool.map(picture, [pack[n] for n in png])))     # oxipng shares one picture among all processors by itself
    return out, told
# ---- by hand
def kind(n): p = n.split("/"); return p[2] + " pictures" if p[1] == "textures" and len(p) > 3 else p[1]
def prove(old, new, told, many=400):
    """unseen.pose, which knows nothing of the class above, puts the corners of the boxes where they go: clips drawn by lot and the ones that came nearest the limit, each at seven moments"""
    from unseen import pose
    worn = wearers(old); A, B = ({k: v for n, b in q.items() if n.startswith("QoL_RP/animations/") for k, v in load(b)["animations"].items()} for q in (old, new)); R = np.random.default_rng(7); near = sorted((k for k, v in told.items() if v is not None), key=lambda k: -told[k]); worst = 0, ""
    still = lambda c: {"bones": {b: {k: v if numbers(v) or isinstance(v, dict) else 1 if k == "scale" else 0 for k, v in q.items()} for b, q in c["bones"].items()}}
    for k in {*near[:many // 4], *R.choice(near, min(many, len(near)), replace=False)}:
        g, size = worn[k][0]; end = max(times(A[k])[-1], .01)
        for t in R.uniform(0, end, 7):
            P, Q = pose(g, still(A[k]), t), pose(g, still(B[k]), t)
            for b in g["bones"]:
                for c in b.get("cubes", []):
                    o, z = np.array(c["origin"], float), np.array(c["size"], float); x = o + z * R.integers(0, 2, 3); (U, u), (V, v) = P[b["name"]], Q[b["name"]]
                    if "rotation" not in c: worst = max(worst, (float(np.linalg.norm(U @ x + u - V @ x - v)) * size / 16, k))
    return worst
if __name__ == "__main__":
    import subprocess, time, zlib
    from collections import Counter
    from concurrent.futures import ThreadPoolExecutor as Pool
    t = time.time(); names = [n for n in subprocess.run(["git", "ls-files", "-z", "QoL_RP", "QoL_BP/entities"], cwd=ROOT, capture_output=True, check=True).stdout.decode().split("\0") if n]; old = {n: (ROOT / n).read_bytes() for n in names}; new, told = squeeze(old, 6); got = [v for v in told.values() if v is not None]
    with Pool(6) as pool: W = [Counter(), Counter()]; once = {b: n for n, b in reversed(old.items())}.values(); [w.update({kind(n): z}) for w, q in zip(W, (old, new)) for n, z in zip(once, pool.map(lambda n: len(zlib.compress(q[n], 9)), once))]      # twins count once, as release.py packs them
    for k, v in W[0].most_common(): print(f"{k:22} {v / 1e6:7.2f} -> {W[1][k] / 1e6:6.2f} MB")
    print(f"{'in all':22} {sum(W[0].values()) / 1e6:7.2f} -> {sum(W[1].values()) / 1e6:6.2f} MB in the zip; {len(got)} of {len(told)} clips rounded, the farthest corner strays {max(got):.4f} blocks (limit {LIMIT}); {time.time() - t:.0f} s")
    if "--prove" in sys.argv: w, k = prove(old, new, told); print(f"{'FAIL' if w > LIMIT else 'same'}: measured by unseen.pose, {w:.4f} blocks at most, in {k}"); sys.exit(w > LIMIT)
