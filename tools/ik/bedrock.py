"""From skeleton, skin and poses to the files of the game: geometry (every face a box with one side drawn), one texture sheet, animations as keys. The game knows nothing of inverse kinematics: it gets the turns, already worked out.
Axes as in ../megafauna/source/export.py: x runs the other way in the files; a turn (a, b, c) of ours is written (-a, -b, c), order Z Y X.
    write(folder, name, S, body, {"walk": (poses, seconds, loop)})      check(folder, name, S, body, moves) -> worst distance in units between a corner read back from the files and the drawing"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation as Rot
num = lambda v: round(float(v), 3) + 0.0
def euler(R):
    if abs(R[2, 0]) > .999999: return np.array((0.0, -90.0 * np.sign(R[2, 0]), math.degrees(math.atan2(-R[0, 1], R[1, 1]))))          # looking straight along the axis two of the three turns are one: give it all to the last
    return np.degrees([math.atan2(R[2, 1], R[2, 2]), math.asin(float(np.clip(-R[2, 0], -1, 1))), math.atan2(R[1, 0], R[0, 0])])
def near(R, last):
    a = euler(R); b = np.array((a[0] + 180, 180 - a[1], a[2] + 180)); return min((q + 360 * np.round((last - q) / 360) for q in (a, b)), key=lambda q: np.abs(q - last).sum())
INSET = 0                                                                  # .04: each face keeps that much away from its neighbours on the sheet, or fine lines of their colours show along the edges (Ares)
SQUEEZE = 1.0                                                              # .84: a body that spills a little over one sheet gives up to 16 % of its sharpness to fit into half the memory
def squeezed(texs):
    k = 1.0; near_ = lambda t: t[(np.arange(max(1, round(t.shape[0] * k))) + .5).astype(float).__mul__(t.shape[0] / max(1, round(t.shape[0] * k))).astype(int)][:, ((np.arange(max(1, round(t.shape[1] * k))) + .5) * t.shape[1] / max(1, round(t.shape[1] * k))).astype(int)]
    im, pos = pack(texs)
    if SQUEEZE >= 1: return texs, im, pos
    H0, W0 = im.shape[:2]
    while k > SQUEEZE:
        k -= .02; T = [near_(t) for t in texs]; im2, pos2 = pack(T)
        if im2.size < H0 * W0 * 4: return T, im2, pos2
    return texs, im, pos
def pack(texs):
    """each face where the skyline is lowest: fills a sheet to some 95 % (from the hydra)"""
    size = [t.shape[1::-1] if t.ndim < 3 else (t.shape[1], t.shape[0]) for t in texs]; order = sorted(range(len(texs)), key=lambda i: (-size[i][0], -size[i][1])); area = sum(a * b for a, b in size)
    for W, H in ((256, 256), (512, 256), (512, 512), (1024, 512), (1024, 1024), (2048, 1024), (2048, 2048)):
        if area > W * H or max(a for a, _ in size) > W: continue
        sky = np.zeros(W, int); pos = {}
        for i in order:
            w, h = size[i]; m = np.lib.stride_tricks.sliding_window_view(sky, w).max(1); x = int(m.argmin()); y = int(m[x])
            if y + h > H: break
            sky[x:x + w] = y + h; pos[i] = (x, y)
        else:
            im = np.zeros((H, W, 4), np.uint8)
            for i, (x, y) in pos.items(): t = texs[i]; ok = ~np.isnan(t[..., 0]); im[y:y + t.shape[0], x:x + t.shape[1], :3][ok] = np.nan_to_num(t[ok]).astype(np.uint8); im[y:y + t.shape[0], x:x + t.shape[1], 3] = ok * 255
            return im, pos
    raise ValueError("too much texture")
def geometry(name, S, body):
    texs, cubes = [], {n: [] for n in S.names()}; home = {}; wait = []
    for q in body.quads:
        X, Y = q.eu / np.linalg.norm(q.eu), q.ev / np.linalg.norm(q.ev); w, l = np.linalg.norm(q.eu), np.linalg.norm(q.ev); t = q.tex; Z = np.cross(X, Y); o = q.o
        if Z @ q.n > 0: o, X, Z, t = o + q.eu, -X, -Z, t[::-1]                          # the drawn side is the one that looks to -z
        c = o + X * w / 2 + Y * l / 2; a = euler(np.stack((X, Y, Z), 1)); t = np.swapaxes(t[::-1, ::-1], 0, 1); tw = q.src[0] if q.src else None
        if tw is not None and id(tw) in home:                                            # the same picture as its twin, turned over: no room of its own
            j = home[id(tw)]; T = texs[j]; fx, fy = next((a, b) for a in (1, -1) for b in (1, -1) if np.array_equal(T[::b, ::a], t, equal_nan=True)); i = (j, fx, fy)
        else: i = len(texs); texs.append(t); home[id(q)] = i
        cubes[q.bone].append((i, {"origin": [num(-c[0] - w / 2), num(c[1] - l / 2), num(c[2])], "size": [num(w), num(l), 0], "pivot": [num(-c[0]), num(c[1]), num(c[2])], "rotation": [num(-a[0]), num(-a[1]), num(a[2])]}))
    texs, im, pos = squeezed(texs); bones = []
    for n in S.names():
        b = S[n]; g = {"name": n, **({"parent": b["par"]} if b["par"] else {}), "pivot": [num(-b["head"][0]), num(b["head"][1]), num(b["head"][2])]}
        for i, c in cubes[n]: i, fx, fy = i if isinstance(i, tuple) else (i, 1, 1); h, w = texs[i].shape[:2]; x, y = pos[i]; I = INSET; c["uv"] = {"north": {"uv": [x + I if fx > 0 else x + w - I, y + I if fy > 0 else y + h - I], "uv_size": [fx * (w - 2 * I), fy * (h - 2 * I)]}}
        if cubes[n]: g["cubes"] = [c for _, c in cubes[n]]
        bones.append(g)
    H, W = im.shape[:2]; return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.{name}", "texture_width": W, "texture_height": H, "visible_bounds_width": 12, "visible_bounds_height": 9, "visible_bounds_offset": [0, 3, 0]}, "bones": bones}]}, im
def thin(Y, tol):
    keep, todo = {0, len(Y) - 1}, [(0, len(Y) - 1)]
    while todo:
        a, c = todo.pop()
        if c - a < 2: continue
        u = np.linspace(0, 1, c - a + 1)[:, None]; d = np.abs(Y[a:c + 1] - ((1 - u) * Y[a] + u * Y[c])).max(1); i = int(d.argmax())
        if d[i] > tol: keep.add(a + i); todo += [(a, a + i), (a + i, c)]
    return sorted(keep)
def animation(S, poses, seconds, loop, tol=(.2, .03)):
    F = [p.bones() for p in poses]; F = F + F[:1] if loop else F; n = len(F); out = {}
    for b in S.names():
        par, c = S[b]["par"], S[b]["head"]; last = np.zeros(3); A, X = [], []
        for W in F: R, t = W[b]; Rp, tp = W[par] if par else (np.eye(3), np.zeros(3)); last = near(Rp.T @ R, last); A.append(last); X.append(Rp.T @ (R @ c + t - tp) - c)
        A, X = np.array(A) * (-1, -1, 1), np.array(X) * (-1, 1, 1); g = {}
        for what, Y, e in (("rotation", A, tol[0]), ("position", X, tol[1])):
            if np.abs(Y).max() < e: continue
            k = thin(Y, e); g[what] = [num(v) for v in Y[0]] if np.abs(Y - Y[0]).max() < e else {f"{i / (n - 1) * seconds:.4f}": [num(v) for v in Y[i]] for i in k}
        if g: out[b] = g
    return {"loop": True if loop else "hold_on_last_frame", "animation_length": round(seconds, 4), "bones": out}
def write(folder, name, S, body, moves):
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True); geo, im = geometry(name, S, body); an = {"format_version": "1.8.0", "animations": {f"animation.{name}.{k}": animation(S, *v) for k, v in moves.items()}}
    (folder / f"{name}.geo.json").write_text(json.dumps(geo, separators=(",", ":"))); (folder / f"{name}.animation.json").write_text(json.dumps(an, separators=(",", ":"))); Image.fromarray(im).save(folder / f"{name}.png", optimize=True); return im.shape[1], im.shape[0]
# ---- read back, by the rules of the game and with nothing of the above but the files
def _turn(r): return Rot.from_euler("xyz", (-r[0], r[1], -r[2]), degrees=True).as_matrix()      # in the axes of the file: X first, then Y, then Z
def _value(ch, t, rest):
    if ch is None: return np.array(rest, float)
    if isinstance(ch, list): return np.array(ch, float)
    k = sorted((float(a), v) for a, v in ch.items()); ts = [a for a, _ in k]; return np.array([np.interp(t, ts, [v[i] for _, v in k]) for i in range(3)])
def check(folder, name, S, body, moves):
    folder = Path(folder); bones = json.loads((folder / f"{name}.geo.json").read_text())["minecraft:geometry"][0]["bones"]; an = json.loads((folder / f"{name}.animation.json").read_text())["animations"]; order = {}; [order.setdefault(q.bone, []).append(q) for q in body.quads]; worst = {}
    for k, (poses, sec, loop) in moves.items():
        a = an[f"animation.{name}.{k}"]["bones"]; n = len(poses) + bool(loop); w = 0.0
        for i in range(0, len(poses), max(1, len(poses) // 8)):
            t = i / (n - 1) * sec; W, T = {}, poses[i].bones()
            for b in bones:
                g = a.get(b["name"], {}); R = _turn(_value(g.get("rotation"), t, (0, 0, 0))); p = np.array(b["pivot"], float); x = _value(g.get("position"), t, (0, 0, 0)); Rp, tp = W[b["parent"]] if "parent" in b else (np.eye(3), np.zeros(3)); W[b["name"]] = (Rp @ R, Rp @ (p + x - R @ p) + tp); Rb, tb = W[b["name"]]; Ro, to = T[b["name"]]
                for c, q in zip(b.get("cubes", ()), order.get(b["name"], ())):
                    o, s, pv, Q = np.array(c["origin"], float), np.array(c["size"], float), np.array(c["pivot"], float), _turn(c["rotation"]); C = np.array([Rb @ (Q @ (o + s * (u, v, 0) - pv) + pv) + tb for u in (0, 1) for v in (0, 1)]) * (-1, 1, 1); D = np.array([Ro @ (q.o + q.eu * u + q.ev * v) + to for u in (0, 1) for v in (0, 1)]); w = max(w, float(np.linalg.norm(C[:, None] - D[None], axis=-1).min(1).max()))
        worst[k] = round(w, 3)
    return worst
