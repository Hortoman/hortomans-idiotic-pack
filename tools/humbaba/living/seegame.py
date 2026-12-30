"""Draws a move from the FILES OF THE GAME and nothing else: what is wrong in them is wrong here. Turns, places and stretching are passed on from bone to bone as the game does; coats change when .moves.json says so; what is under the floor is not drawn.
python3 seegame.py phase3 chain_grab [yaw=130 sc=2.6 every=8 y=36 z=-30 cols=5]  -> /tmp/game/<body>_<move>.png"""
import json, sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1] / "ik")]
from ik import V, ry, unit
from mesh import scene, Quad
from bedrock import _turn
from moves import tiles
def load(body):
    d = HERE / "models" / "game" / body; n = f"humbaba_{body}"; return n, json.loads((d / f"{n}.geo.json").read_text())["minecraft:geometry"][0]["bones"], json.loads((d / f"{n}.animation.json").read_text())["animations"], json.loads((d / f"{n}.moves.json").read_text()), {p.stem.rsplit("_", 1)[1]: np.asarray(Image.open(p).convert("RGBA"), float) for p in d.glob("*.png")}
def quads(bones, im):
    out = []
    for b in bones:
        for c in b.get("cubes", ()):
            w, l, _ = c["size"]; R = _turn(np.array(c.get("rotation", (0, 0, 0)), float)); p = V(*c.get("pivot", (0, 0, 0))); o = V(*c["origin"]); u, v = map(int, c["uv"]["north"]["uv"]); du, dv = c["uv"]["north"]["uv_size"]; t = im[v:v + dv, u:u + du].astype(float).copy(); t[t[..., 3] < 128] = np.nan; q = Quad()
            q.o, q.eu, q.ev, q.n = R @ (o + V(w, 0, 0) - p) + p, R @ V(-w, 0, 0), R @ V(0, l, 0), R @ V(0, 0, -1); q.tex = np.swapaxes(t[::-1, :, :3], 0, 1); q.bone, q.two, q.res, q.f, q.src = b["name"], True, 1, None, None; out.append(q)          # the north side seen from the front: its first column lies at the larger x of the file
    return out
def value(ch, t, rest):
    if ch is None: return np.array(rest, float)
    if isinstance(ch, (int, float)): return np.full(3, float(ch))
    if isinstance(ch, list): return np.array(ch, float)
    k = sorted((float(a), v) for a, v in ch.items()); ts = [a for a, _ in k]; return np.array([np.interp(t, ts, [v[i] for _, v in k]) for i in range(3)])
def pose(bones, an, t, layer=None):
    """layer: (clip, weight), added to the turns and places as the game does it"""
    W = {}
    for b in bones:
        g = an["bones"].get(b["name"], {}); c = V(*b["pivot"]); k = layer[0]["bones"].get(b["name"], {}) if layer else {}; M = _turn(value(g.get("rotation"), t, (0, 0, 0)) + (layer[1] * value(k.get("rotation"), t, (0, 0, 0)) if k else 0)) @ np.diag(value(g.get("scale"), t, (1, 1, 1))); x = value(g.get("position"), t, (0, 0, 0)) + (layer[1] * value(k.get("position"), t, (0, 0, 0)) if k else 0); Rp, tp = W[b["parent"]] if b.get("parent") else (np.eye(3), np.zeros(3)); Rb = Rp @ M; W[b["name"]] = (Rb, Rp @ (c + x) + tp - Rb @ c)
    return W
def frames(body, move, fr, **k):
    n, bones, an, info, coats = load(body); A = an[f"animation.{n}.{move}"]; mv = info.get(move, {}); ch = mv.get("coats"); first = "a" if "a" in coats else "s1"; Q = {c: None for c in coats}; F = np.diag((-1, 1, 1)); out = []; k = {**dict(yaw=130, pitch=8, sc=2.6, W=400, H=340, ss=1), **k}; k["at"] = V(k.pop("x", 0), k.pop("y", 36), k.pop("z", -30)) if "at" not in k else k["at"]
    for i in fr:
        c = first if not ch else [z["coat"] for z in ch if z["frame"] <= i][-1]; Q[c] = Q[c] or quads(bones, coats[c]); W = {b: (F @ R, F @ t) for b, (R, t) in pose(bones, A, min(i / 20, A["animation_length"])).items()}; q = [a for a in Q[c] if (W[a.bone][0] @ (a.o + (a.eu + a.ev) / 2) + W[a.bone][1])[1] > -.6 and abs(np.linalg.det(W[a.bone][0])) > 1e-6]
        for a in q: a.two = True
        im = Image.fromarray(scene(q, W, floor=tiles(0), **k)); ImageDraw.Draw(im).text((5, 4), f"{move} {i} {c}", fill=(255, 255, 255)); out.append(im)
    return out
def total(body, move): return round(load(body)[2][f"animation.humbaba_{body}.{move}"]["animation_length"] * 20)
def sheet(ims, cols=5): w, h = ims[0].size; G = Image.new("RGB", (w * cols, h * -(-len(ims) // cols))); [G.paste(m, (j % cols * w, j // cols * h)) for j, m in enumerate(ims)]; return G
if __name__ == "__main__":
    body, move = sys.argv[1:3]; k = {a: float(b) for a, b in (z.split("=") for z in sys.argv[3:])}; e = int(k.pop("every", 8)); cols = int(k.pop("cols", 5)); [k.__setitem__(z, int(k[z])) for z in ("W", "H") if z in k]; p = Path("/tmp/game"); p.mkdir(exist_ok=True); sheet(frames(body, move, range(0, total(body, move) + 1, e), **k), cols).save(p / f"{body}_{move}.png"); print(p / f"{body}_{move}.png")
