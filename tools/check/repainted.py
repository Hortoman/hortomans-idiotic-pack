"""Where did a repaint land? Every texel that changed in the sheets of one animal, against another commit, by the bone that shows it.
    uv run --with numpy --with pillow python tools/check/repainted.py thylacoleo_adult                     against the last commit
    ... --ref REF      against that commit        --only head,jawL,jawR      ends with 1 when any other bone changed, or the model
    ... --out FILE     the new sheets, dark, with what changed in full colour: for a region inside one bone, look at this
A sheet of another size, or a model with other boxes, cannot be compared: it says so and ends with 1. Nothing is written into the pack."""
import argparse, collections, io, json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]; RP = ROOT / "QoL_RP"; sys.path.insert(0, str(Path(__file__).resolve().parent))
from client_lint import load, names

def before(ref, p):
    r = subprocess.run(["git", "show", f"{ref}:{p.relative_to(ROOT).as_posix()}"], cwd=ROOT, capture_output=True); return r.stdout if r.returncode == 0 else None
def sheet(b): im = np.asarray(Image.open(io.BytesIO(b)).convert("RGBA")).copy(); im[im[..., 3] == 0] = 0; return im
def places(c):
    """the rectangles of the sheet one box reads"""
    if isinstance(c["uv"], dict): return [(*q["uv"], *q["uv_size"]) for q in c["uv"].values()]
    (x, y), (w, h, d) = c["uv"], (math.ceil(v) for v in c["size"]); return [(x + d, y, 2 * w, d), (x, y + d, 2 * (w + d), h)]

a = argparse.ArgumentParser(); a.add_argument("animal"); a.add_argument("--ref", default="HEAD"); a.add_argument("--only"); a.add_argument("--out"); a = a.parse_args()
every = [load(p)["minecraft:client_entity"]["description"] for p in sorted(RP.glob("entity/**/*.json"))]
found = [d for d in every if d["identifier"].split(":")[-1] in (a.animal, f"look_{a.animal}")] or [d for d in every if d["identifier"].endswith(a.animal)]
if len(found) != 1: sys.exit(f"{len(found)} animals end in {a.animal}: {', '.join(d['identifier'] for d in found)}")
d = found[0]; ids = set(d["geometry"].values()); models = {g["description"]["identifier"]: (p, g) for p in RP.glob("models/**/*.json") for g in load(p)["minecraft:geometry"] if g["description"]["identifier"] in ids}
wrong, total, pictures = [], 0, []; only = set(a.only.split(",")) if a.only else None; bones = {b["name"] for _, g in models.values() for b in g["bones"]}
if only and only - bones: sys.exit(f"no such bone: {', '.join(sorted(only - bones))}. There are: {', '.join(sorted(bones))}")
for p in {p for p, _ in models.values()}:
    o = before(a.ref, p)
    if o is None or json.loads(o) != json.loads(p.read_bytes()): wrong.append(f"{p.name}: the model changed too, or is new")
for t in sorted(set(d["textures"].values())):
    p = RP / f"{t}.png"; o = before(a.ref, p)
    if o is None or not p.exists(): wrong.append(f"{t}: not in {a.ref}, or not in the pack"); continue
    A, B = sheet(o), sheet(p.read_bytes())
    if A.shape != B.shape: wrong.append(f"{t}: {A.shape[1]} x {A.shape[0]} before, {B.shape[1]} x {B.shape[0]} now"); continue
    diff = (A != B).any(2); total += int(diff.sum()); by, seen = collections.Counter(), np.zeros_like(diff)
    for _, g in models.values():
        k = B.shape[1] / g["description"]["texture_width"], B.shape[0] / g["description"]["texture_height"]
        for b in g["bones"]:
            m = np.zeros_like(diff)
            for c in b.get("cubes", []):
                for x, y, w, h in places(c) if "uv" in c else []: (x0, x1), (y0, y1) = sorted((x, x + w)), sorted((y, y + h)); m[math.floor(y0 * k[1]):math.ceil(y1 * k[1]), math.floor(x0 * k[0]):math.ceil(x1 * k[0])] = True
            by[b["name"]] = max(by[b["name"]], int((m & diff).sum())); seen |= m
    print(f"{t}: {diff.sum()} of {diff.size} texels changed" + "".join(f"\n    {n:16}{v}" for n, v in by.most_common() if v) + (f"\n    {'(no box)':16}{(diff & ~seen).sum()}" if (diff & ~seen).any() else ""))
    if only: wrong += [f"{t}: {n} changed, {v} texels" for n, v in by.items() if v and n not in only]
    pictures.append(np.where(diff[..., None], B[..., :3], B[..., :3] // 5).astype(np.uint8))
if a.out and pictures: h = max(q.shape[0] for q in pictures); Image.fromarray(np.hstack([np.pad(q, ((0, h - q.shape[0]), (0, 8), (0, 0))) for q in pictures])).save(a.out)
print("\n".join(wrong) or ("only there" if only else f"{total} texels in all")); sys.exit(bool(wrong))
