"""The plain body an animal wears when it is far away: the same bones, moves, paint and eyes, with only the boxes that count from there. No picture is added.
    python3 tools/light/far.py look_diprotodon_adult 150            a trial: only writes models/entity/look_diprotodon_adult_far.geo.json, with at most 150 boxes
    python3 tools/light/far.py all                                 every animal in FAR, body and wiring; or name them. Run it after tools/looks_to_zoo.py or make_ants.py, which write the files anew
    python3 tools/light/far.py look_diprotodon_adult 180 --keep eye,lid,pupil,iris --mind fl3,fr3,hl3,hr3
Every box is weighed by how much of it is seen, over the clips and from all around. The lightest go first, a tenth at a time, and the rest are weighed again, because what stood behind now shows.
Bones that begin like a word of --keep never lose a box (a:8: is only the ninth box of a, where a chain of boxes would break); those of --mind (feet) count as much as the head. Reads the pack, not the sources: run it again after a new body or new moves. Needs numpy and pillow."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent)); from unseen import faces, pose, rot, sides
FACE, HOLE = 3., 6.          # how much more a pixel counts: on the head, where one looks; and where nothing stands behind it, so that the sky would show
RP = Path(__file__).resolve().parents[2] / "QoL_RP"
def draw(quads, view, px, box, at):
    """number of the face in front at every pixel, and where on it. quads: corner, two sides, painted texels"""
    W, H = box; zb = np.full((H, W), -1e9); who = np.full((H, W), -1); uv = np.zeros((H, W, 2), np.float32); deep = np.zeros((H, W), np.uint8)
    for n, (a, r, d, t) in enumerate(quads):
        a, r, d = view @ a * px, view @ r * px, view @ d * px; x, y = a[0] + at[0], at[1] - a[1]; rx, ry, dx, dy = r[0], -r[1], d[0], -d[1]; E = rx * dy - ry * dx
        if abs(E) < .01: continue
        xs, ys = x + np.array([0, rx, dx, rx + dx]), y + np.array([0, ry, dy, ry + dy]); x0, x1, y0, y1 = max(0, int(xs.min())), min(W, int(xs.max()) + 2), max(0, int(ys.min())), min(H, int(ys.max()) + 2)
        if x0 >= x1 or y0 >= y1: continue
        X, Y = np.arange(x0, x1)[None, :] + .5 - x, np.arange(y0, y1)[:, None] + .5 - y; u, v = (X * dy - Y * dx) / E, (Y * rx - X * ry) / E; k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1); z = a[2] + u * r[2] + v * d[2]; s = (slice(y0, y1), slice(x0, x1))
        if not t.all(): h, w = t.shape; k &= t[np.clip(v * h, 0, h - 1).astype(int), np.clip(u * w, 0, w - 1).astype(int)]
        deep[s] += k; k &= z > zb[s]
        zb[s][k] = z[k]; who[s][k] = n; uv[s][k] = np.stack([u[k], v[k]], 1)
    return who, uv, deep
def quads(F, T): return [(T[b][0] @ a + T[b][1], T[b][0] @ r, T[b][0] @ d, h) for b, _, _, a, r, d, h in F]
def moments(anims, n):
    """n moments spread over all the clips"""
    c = [v for v in anims.values() if v.get("bones")]; return [(c[i % len(c)], c[i % len(c)].get("animation_length", 1) * ((i * .382) % 1)) for i in range(n)]
def weigh(g, F, anims, n=26, px=1.6):
    w = {}; S = list(sides())
    for j, (clip, t) in enumerate(moments(anims, n)):
        Q = quads(F, pose(g, clip, t)); c = np.array([a + x * r + y * d for a, r, d, _ in Q for x in (0, 1) for y in (0, 1)]); mid = (c.min(0) + c.max(0)) / 2; R = int(np.linalg.norm(c.max(0) - c.min(0)) * px) + 6
        for q in range(3):
            V = S[(j * 3 + q) * 11 % 48]; m = V @ mid * px; who, _, deep = draw(Q, V, px, (R, R), (R / 2 - m[0], R / 2 + m[1])); on = who >= 0; v = np.bincount(who[on], 1. + (HOLE - 1) * (deep[on] <= 2), len(F))
            for i in np.flatnonzero(v): key = F[i][:2]; w[key] = w.get(key, 0) + v[i]
    return w
def far(name, most, keep=(), mind=()):
    x = json.loads((RP / f"models/entity/{name}.geo.json").read_text()); g = x["minecraft:geometry"][0]; anims = json.loads((RP / f"animations/{name}.animation.json").read_text())["animations"]; pic = sorted(RP.glob(f"textures/entity/{name}_[a-z]_*.png")) or sorted(RP.glob(f"textures/entity/*{name}.png")); alpha = np.asarray(Image.open(pic[0]).convert("RGBA"))[..., 3]; F = faces(g, alpha); n = len({f[:2] for f in F}); was = n
    up = {b["name"]: b.get("parent") for b in g["bones"]}; ofhead = lambda b: b is not None and (b.lower().startswith("head") or ofhead(up.get(b)))
    size = {b["name"]: len(b.get("cubes", [])) for b in g["bones"]}; swap = str.maketrans("LR", "RL"); twin = lambda b: b.translate(swap) if size.get(b.translate(swap)) == size[b] else b      # left and right lose the same boxes
    while n > most:
        w = {k: v * (FACE if ofhead(k[0]) or k[0].lower().startswith(mind or "\0") else 1) for k, v in weigh(g, F, anims).items()}; w = {k: max(v, w.get((twin(k[0]), k[1]), 0)) for k, v in w.items()}; boxes = sorted({f[:2] for f in F if not any(f"{f[0]}:{f[1]}:".lower().startswith(k) for k in keep)}, key=lambda b: w.get(b, 0)); out = set(boxes[:min(n - most, max(1, n // 10))]); out |= {(twin(b), i) for b, i in out}; F = [f for f in F if f[:2] not in out]; n = len({f[:2] for f in F})
    stay = {f[:2] for f in F}
    for b in g["bones"]:
        if "cubes" in b: b["cubes"] = [c for i, c in enumerate(b["cubes"]) if (b["name"], i) in stay]; b["cubes"] or b.pop("cubes")
    g["description"]["identifier"] += "_far"; out = RP / f"models/entity/{name}_far.geo.json"; out.write_text(json.dumps(x, separators=(",", ":")) + "\n"); print(f"{name}: boxes {was} -> {n}, faces {len(F)}"); return out
# who has a plain body, at most how many boxes it has, from how many blocks away it is worn, and what to look after when boxes go
FAR = {
    "look_diprotodon_adult": dict(most=180, blocks=14, keep=("eye", "lid", "pup", "iris"), mind=("fl3", "fr3", "hl3", "hr3")),
    "worker_ant": dict(most=60, blocks=8, keep=("ti", "ta", "sc", "gaster:8:", "gaster:10:"), mind=("fe", "waist", "gaster", "sc", "fu")),
    "soldier_ant": dict(most=60, blocks=12, keep=("ti", "ta", "sc", "gaster:8:", "gaster:10:"), mind=("fe", "waist", "gaster", "sc", "fu")),
}
def wire(name, blocks):
    """the entity gets a second geometry and its render controller chooses by distance, on each player's own device"""
    e = RP / f"entity/{name}.entity.json"; x = json.loads(e.read_text()); d = x["minecraft:client_entity"]["description"]; d["geometry"]["far"] = d["geometry"]["default"] + "_far"; rc = f"controller.render.qol_{name.removeprefix('qol_')}"; path = RP / f"render_controllers/{name}.render_controllers.json"
    if d["render_controllers"] == ["controller.render.default"]: d["render_controllers"] = [rc]; r = {"format_version": "1.8.0", "render_controllers": {rc: {"arrays": {}, "geometry": "", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}}}
    else: r = json.loads(path.read_text())
    c, = r["render_controllers"].values(); c.setdefault("arrays", {})["geometries"] = {"Array.bodies": ["Geometry.default", "Geometry.far"]}; c["geometry"] = f"Array.bodies[query.distance_from_camera > {blocks}]"
    for p, v in ((e, x), (path, r)): p.write_text(json.dumps(v, separators=(",", ":")) + "\n")
def look(geo, name, clip, t, yaw, px, box, pitch=8, sky=(156, 178, 190)):
    """a picture of one body: geo, a clip and its second, seen from yaw at px pixels a unit, drawn at three times the size and made small"""
    g = json.loads(Path(geo).read_text())["minecraft:geometry"][0]; pic = np.asarray(Image.open((sorted(RP.glob(f"textures/entity/{name}_[a-z]_*.png")) or sorted(RP.glob(f"textures/entity/*{name}.png")))[0]).convert("RGBA")); F = faces(g, pic[..., 3]); C = faces(g, pic[..., 3], pic[..., :3]); Q = quads(F, pose(g, clip, t)); V = rot(-pitch, 0, 0) @ rot(0, yaw, 0) @ np.diag([-1., 1, 1]); k = 3; W, H = box[0] * k, box[1] * k; c = np.array([a + x * r + y * d for a, r, d, _ in Q for x in (0, 1) for y in (0, 1)]); m = V @ np.array([(c[:, 0].min() + c[:, 0].max()) / 2, 0, (c[:, 2].min() + c[:, 2].max()) / 2]) * px * k; who, uv, _ = draw(Q, V, px * k, (W, H), (W / 2 - m[0], H * .88 + m[1])); im = np.empty((H, W, 3)); im[:] = sky; L = np.array([-.4, .8, .5]); L /= np.linalg.norm(L)
    for i in np.unique(who[who >= 0]):
        k_ = who == i; t_ = C[i][6]; h, w = t_.shape[:2]; n = np.cross(Q[i][1], Q[i][2]); n = V @ n / (np.linalg.norm(n) + 1e-9); n = n if n[2] > 0 else -n; im[k_] = np.clip(t_[np.clip(uv[k_][:, 1] * h, 0, h - 1).astype(int), np.clip(uv[k_][:, 0] * w, 0, w - 1).astype(int)] * (.6 + .46 * max(0, float(n @ L))), 0, 255)
    return Image.fromarray(im.astype("uint8")).resize(box, Image.BOX), Image.fromarray(((who >= 0) * 255).astype("uint8")).resize(box, Image.BOX)
if __name__ == "__main__":
    a = sys.argv[1:]; take = lambda o: tuple(a.pop(a.index(o) + 1).lower().split(",")) if o in a else (); keep, mind = take("--keep"), take("--mind"); a = [v for v in a if v[:2] != "--"]
    if a and len(a) == 2 and a[1].isdigit(): far(a[0], int(a[1]), keep, mind)
    elif a and set(a) <= {*FAR, "all"}:
        for n in FAR if "all" in a else a: q = FAR[n]; far(n, q["most"], q["keep"], q["mind"]); wire(n, q["blocks"])
    else: sys.exit(__doc__)
