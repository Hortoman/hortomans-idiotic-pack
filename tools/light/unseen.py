"""Finds the painted faces of a finished animal that no pose of its clips ever shows, from any side, and takes them out of its geometry. Looks do not change; the phone draws less.
    python3 tools/light/unseen.py echidna ...            counts only
    python3 tools/light/unseen.py --cut echidna ...      takes them out of models/<animal>/adult/, then run tools/looks_to_zoo.py with the same names
Run it after join.py, which writes whole bodies again. A face counts as seen if one of its painted texels comes within SLACK of the front in one picture, so what is only just hidden stays.
Each clip is drawn at moments spread over it, each moment from sides that differ from the last. Holes are looked through. Blends between two clips are not drawn. Needs numpy and pillow."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
HOME = Path(__file__).resolve().parents[1] / "megafauna/models"; PX, SLACK, SIDES, MOMENTS, WORK = 5., .5, 7, 9, 3       # pixels a unit; units; sides for each moment; moments for each clip; processes
AXIS = {"north": (2, 0, 0, 1, 1, -1), "south": (2, 1, 0, -1, 1, -1), "east": (0, 0, 2, -1, 1, -1), "west": (0, 1, 2, 1, 1, -1), "up": (1, 1, 0, 1, 2, -1), "down": (1, 0, 0, 1, 2, 1)}   # axis, far side, axis and sense of the picture's right, axis and sense of its down: in the numbers of the file, where x runs against the game
def rot(x, y, z):
    """a turn as the file writes it"""
    x, y, z = np.radians([-x, y, -z]); X = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]]); Y = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]]); Z = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]]); return Z @ Y @ X
def value(track, t, rest):
    if track is None: return np.array(rest, float)
    if isinstance(track, list): return np.array(track, float)
    if not isinstance(track, dict): return np.array([track] * 3, float)
    flat = lambda v, k: np.array(v[k] if isinstance(v, dict) else v, float); ks = sorted(track, key=float); ts = [float(k) for k in ks]; i = int(np.searchsorted(ts, t, "right"))
    if i == 0: return flat(track[ks[0]], "pre")
    if i == len(ks): return flat(track[ks[-1]], "post")
    a, b = flat(track[ks[i - 1]], "post"), flat(track[ks[i]], "pre"); return a + (b - a) * (t - ts[i - 1]) / (ts[i] - ts[i - 1])
def faces(g, alpha, paint=None):
    """every painted face: its bone, corner and two sides in the space of the bone, and which of its texels are painted (or their colours, if `paint` is given)"""
    out = []
    for b in g["bones"]:
        for i, c in enumerate(b.get("cubes", [])):
            o, s = np.array(c["origin"], float), np.array(c["size"], float); p = np.array(c.get("pivot", [0, 0, 0]), float); Q = rot(*c.get("rotation", [0, 0, 0]))
            for f, q in c["uv"].items():
                ax, far, r, rs, d, ds = AXIS[f]; (x, y), (w, h) = q["uv"], q["uv_size"]; xs, ys = sorted((x, x + w)), sorted((y, y + h)); t = (alpha > 127 if paint is None else paint)[int(np.floor(ys[0])):max(int(np.ceil(ys[1])), int(ys[0]) + 1), int(np.floor(xs[0])):max(int(np.ceil(xs[1])), int(xs[0]) + 1)]
                if w < 0: t = t[:, ::-1]
                if h < 0: t = t[::-1]
                at = o.copy(); at[ax] += s[ax] * far; R = np.zeros(3); R[r] = s[r] * rs; D = np.zeros(3); D[d] = s[d] * ds; at -= np.minimum(R, 0) + np.minimum(D, 0); out.append((b["name"], i, f, Q @ (at - p) + p, Q @ R, Q @ D, t))
    return out
def pose(g, clip, t):
    B = {b["name"]: b for b in g["bones"]}; T = clip.get("bones", {}); memo = {}
    def bone(n):
        if n not in memo:
            b = B[n]; R, m = bone(b["parent"]) if b.get("parent") in B else (np.eye(3), np.zeros(3)); q = T.get(n, {}); p = np.array(b["pivot"], float); Q = rot(*(np.array(b.get("rotation", [0, 0, 0]), float) + value(q.get("rotation"), t, [0, 0, 0]))) * np.maximum(value(q.get("scale"), t, [1, 1, 1]), 1e-4); memo[n] = R @ Q, R @ (p - Q @ p + value(q.get("position"), t, [0, 0, 0])) + m
        return memo[n]
    return {n: bone(n) for n in B}
def picture(quads, seen, view):
    """two rounds: how near the front is at every pixel, then who comes within SLACK of it"""
    P = [(view @ a * PX, view @ r * PX, view @ d * PX, t) for a, r, d, t in quads]; c = np.array([a + x * r + y * d for a, r, d, _ in P for x in (0, 1) for y in (0, 1)]); lo = c.min(0) - 2; W, H = np.ceil(c.max(0) - lo)[:2].astype(int) + 3; zb = np.full((H, W), -1e9)
    def cover(a, r, d, t):
        a = a - lo; E = r[0] * d[1] - r[1] * d[0]
        if abs(E) < .02: return None
        xs = a[0] + np.array([0, r[0], d[0], r[0] + d[0]]); ys = a[1] + np.array([0, r[1], d[1], r[1] + d[1]]); x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 2, int(ys.min()), int(ys.max()) + 2; X, Y = np.arange(x0, x1)[None, :] + .5 - a[0], np.arange(y0, y1)[:, None] + .5 - a[1]; u, v = (X * d[1] - Y * d[0]) / E, (Y * r[0] - X * r[1]) / E; k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1); h, w = t.shape
        if not t.all(): k &= t[np.clip(v * h, 0, h - 1).astype(int), np.clip(u * w, 0, w - 1).astype(int)]
        return (slice(y0, y1), slice(x0, x1)), k, a[2] + lo[2] + u * r[2] + v * d[2]
    got = [cover(*q) for q in P]
    for g in got:
        if g: s, k, z = g; q = zb[s]; m = k & (z > q); q[m] = z[m]
    for i, g in enumerate(got):
        if g and not seen[i]: s, k, z = g; seen[i] = bool((k & (z > zb[s] - SLACK * PX)).any())
def sides():
    i = np.arange(48) + .5; y = 1 - 2 * i / 48; a = np.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - y * y)
    for n in np.stack([r * np.cos(a), y, r * np.sin(a)], 1): u = np.cross([0, 1, .001], n); u /= np.linalg.norm(u); yield np.stack([u, np.cross(n, u), n])
def part(job):
    geo, anim, png, k = job; g = json.loads(Path(geo).read_text())["minecraft:geometry"][0]; F = faces(g, np.asarray(Image.open(png).convert("RGBA"))[..., 3]); seen = np.zeros(len(F), bool); S = list(sides()); n = 0
    for clip in json.loads(Path(anim).read_text())["animations"].values():
        for t in np.linspace(0, clip.get("animation_length", 1), MOMENTS):
            n += 1
            if n % WORK != k: continue
            T = pose(g, clip, t); quads = [(T[b][0] @ a + T[b][1], T[b][0] @ r, T[b][0] @ d, h) for b, _, _, a, r, d, h in F]
            for j in range(SIDES): picture(quads, seen, S[(n * SIDES + j) * 11 % 48])
    return seen
if __name__ == "__main__":
    cut = "--cut" in sys.argv; todo = [a for a in sys.argv[1:] if a[0] != "-"] or sys.exit(__doc__)
    with ProcessPoolExecutor(WORK) as pool:
        for a in todo:
            d = HOME / a / "adult"
            for geo in sorted(d.glob("*.geo.json")):
                seen = np.any(list(pool.map(part, [(geo, d / f"{a}_adult.animation.json", sorted(d.glob("*.png"))[0], k) for k in range(WORK)])), 0); x = json.loads(geo.read_text()); g = x["minecraft:geometry"][0]; cubes = [(b["name"], i, c) for b in g["bones"] for i, c in enumerate(b.get("cubes", []))]; order = [(b, i, f) for b, i, c in cubes for f in c["uv"]]; gone = {o for o, s in zip(order, seen) if not s}; empty = {(b, i) for b, i, c in cubes if all((b, i, f) in gone for f in c["uv"])}
                by = {}; [by.__setitem__(b, by.get(b, 0) + 1) for b, _, _ in gone]; print(f"{geo.name}: {len(order)} faces, {len(gone)} never seen; {len(cubes)} boxes, {len(empty)} never seen. {', '.join(f'{b} {n}' for b, n in sorted(by.items(), key=lambda q: -q[1])[:8])}", flush=True)
                if cut:
                    for b in g["bones"]:
                        if "cubes" not in b: continue
                        b["cubes"] = [{**c, "uv": {f: q for f, q in c["uv"].items() if (b["name"], i, f) not in gone}} for i, c in enumerate(b["cubes"]) if (b["name"], i) not in empty]
                        if not b["cubes"]: del b["cubes"]
                    geo.write_text(json.dumps(x, separators=(",", ":")) + "\n", encoding="utf-8")
