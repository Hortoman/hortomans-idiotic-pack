"""May an animal wear the plain material, which draws only the outside of its boxes and has no holes (QoL_BP/solid.py)? Two things are asked of its files as they are:
    holes   texels shown that are not fully painted, in every coat: must be 0
    backs   the animal is drawn in every move, its dance too, from many sides: share of the picture where the nearest thing is the inside of a box, seen through a face that was left out. Must be 0
            (a few in a million are the rounding of edges)
    python3 tools/light/plain.py                 every animal with the material for holes, few pictures
    python3 tools/light/plain.py rhino_male -n 8 one, more moments of each move
Formulas in a move count as rest. Needs numpy and pillow."""
import argparse, json, re, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); from unseen import AXIS, PX, pose, rot, sides
ROOT = Path(__file__).resolve().parents[2]; RP, BP = ROOT / "QoL_RP", ROOT / "QoL_BP"; VIEWS = 3
def load(p): return json.loads(re.sub(r"^\s*//.*$", "", Path(p).read_text(encoding="utf-8"), flags=re.M))
@lru_cache(None)
def pack():
    return ({g["description"]["identifier"]: g for p in RP.glob("models/**/*.json") for g in load(p).get("minecraft:geometry", [])}, {k: v for p in RP.glob("animations/**/*.json") for k, v in load(p).get("animations", {}).items()},
            dict(re.findall(r'"([\w:]+)": "(\w+)"', (BP / "scripts/dance_data.js").read_text())))
def rects(c):
    """each face with paint: name, u, v, width, height"""
    uv = c.get("uv", [0, 0])
    if isinstance(uv, dict): return [(f, *q["uv"], *q.get("uv_size", [1, 1])) for f, q in uv.items() if all(q.get("uv_size", [1, 1]))]
    w, h, d = (float(np.floor(s)) for s in c["size"]); u, v = uv; return [r for r in (("up", u + d, v, w, d), ("down", u + d + w, v, w, d), ("east", u, v + d, d, h), ("north", u + d, v + d, w, h), ("west", u + d + w, v + d, d, h), ("south", u + 2 * d + w, v + d, w, h)) if r[3] and r[4]]
def holes(d, geos):
    n = 0
    for t in d["textures"].values():
        a = np.asarray(Image.open(RP / f"{t}.png").convert("RGBA"))[..., 3]; h, w = a.shape
        for g in geos:
            tw, th = g["description"]["texture_width"], g["description"]["texture_height"]
            for _, u, v, uw, vh in (r for b in g["bones"] for c in b.get("cubes", []) for r in rects(c)): x, y = sorted((u / tw * w, (u + uw) / tw * w)), sorted((v / th * h, (v + vh) / th * h)); n += int((a[int(max(0, y[0] + .01)):int(np.ceil(y[1] - .01)), int(max(0, x[0] + .01)):int(np.ceil(x[1] - .01))] < 255).sum())
    return n
def quads(g):
    out = []
    for b in g["bones"]:
        for c in b.get("cubes", []):
            k = c.get("inflate", 0); o, s = np.array(c["origin"], float) - k, np.array(c["size"], float) + 2 * k; p = np.array(c.get("pivot", b.get("pivot", [0, 0, 0])), float); Q = rot(*c.get("rotation", [0, 0, 0]))
            for f in {r[0] for r in rects(c)}:
                ax, far, r, rs, d, ds = AXIS[f]; at = o.copy(); at[ax] += s[ax] * far; R, D, N = np.zeros((3, 3)); R[r] = s[r] * rs; D[d] = s[d] * ds; N[ax] = 1 if far else -1; at -= np.minimum(R, 0) + np.minimum(D, 0); out.append((b["name"], Q @ (at - p) + p, Q @ R, Q @ D, np.sign(np.cross(R, D) @ N)))
    return out
def still(track, rest):
    num = lambda x, r: x if isinstance(x, (int, float)) else r
    if isinstance(track, dict): return {k: still(v, rest) for k, v in track.items() if k not in ("lerp_mode", "easing")}
    return [num(x, r) for x, r in zip(track, rest)] if isinstance(track, list) else num(track, rest[0])
def backs(F, T, view):
    """pixels covered, and those where a back is nearest"""
    P = [(view @ (T[b][0] @ a + T[b][1]) * PX, view @ (T[b][0] @ r) * PX, view @ (T[b][0] @ d) * PX, (view @ np.cross(T[b][0] @ r, T[b][0] @ d))[2] * s > 0) for b, a, r, d, s in F]; c = np.array([a + x * r + y * d for a, r, d, _ in P for x in (0, 1) for y in (0, 1)]); lo = c.min(0) - 2; W, H = np.ceil(c.max(0) - lo)[:2].astype(int) + 3; Z = np.full((2, H, W), -1e9)
    for a, r, d, front in P:
        a = a - lo; E = r[0] * d[1] - r[1] * d[0]
        if abs(E) < .02: continue
        xs, ys = (a[i] + np.array([0, r[i], d[i], r[i] + d[i]]) for i in (0, 1)); x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 2, int(ys.min()), int(ys.max()) + 2; X, Y = np.arange(x0, x1)[None, :] + .5 - a[0], np.arange(y0, y1)[:, None] + .5 - a[1]
        u, v = (X * d[1] - Y * d[0]) / E, (Y * r[0] - X * r[1]) / E; z = a[2] + u * r[2] + v * d[2]; s = Z[int(front), y0:y1, x0:x1]; m = (u >= 0) & (u < 1) & (v >= 0) & (v < 1) & (z > s); s[m] = z[m]
    return int((Z.max(0) > -1e8).sum()), int((Z[0] > np.maximum(Z[1], -1e8) + .05 * PX).sum())
def one(job):
    name, moments = job; geo, anim, dance = pack(); d = load(RP / f"entity/{name}.entity.json")["minecraft:client_entity"]["description"]; geos = [geo[g] for g in d["geometry"].values() if g in geo and any(b.get("cubes") for b in geo[g]["bones"])]
    if not geos or not all((RP / f"{t}.png").exists() for t in d["textures"].values()): return name, None, 0, 0, 0      # a body or a sheet of the game itself
    h = holes(d, geos); S = list(sides()); n = px = bad = 0
    if h: return name, h, 0, 0, 0
    own = set(d.get("animations", {}).values()) | {a for a in anim if a.startswith(f"animation.qol_dance.{dance.get(d['identifier'], '-')}.")}; clips = [anim[a] for a in sorted(own) if a in anim] or [{}]
    for g in geos:
        F = quads(g)
        for c in clips:
            bones = {b: {k: still(v, [1, 1, 1] if k == "scale" else [0, 0, 0]) for k, v in x.items() if k in ("rotation", "position", "scale")} for b, x in c.get("bones", {}).items()}
            for t in np.linspace(0, still(c.get("animation_length", 1), [1]), moments):
                n += 1; T = pose(g, {"bones": bones}, t)
                for j in range(VIEWS): p, b = backs(F, T, S[(n * VIEWS + j) * 11 % 48]); px += p; bad += b
    return name, 0, n * VIEWS, px, bad
if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument("names", nargs="*"); q.add_argument("-n", type=int, default=2, help="moments of each move"); o = q.parse_args()
    todo = o.names or [p.name.split(".")[0] for p in sorted(RP.glob("entity/*.json")) if load(p)["minecraft:client_entity"]["description"].get("materials", {}).get("default") == "entity_alphatest"]
    with ProcessPoolExecutor(3) as pool:
        for name, h, n, px, bad in pool.map(one, [(t, o.n) for t in todo]):
            if h is None: continue
            print(f"{name}: " + (f"{h} texels with a hole: NO" if h else f"no holes; {n} pictures, backs {1e6 * bad / max(1, px):.0f} in a million: {'yes' if bad < px / 50000 else 'NO'}"), flush=True)
