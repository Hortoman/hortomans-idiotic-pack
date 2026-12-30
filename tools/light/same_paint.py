"""Proof that a new sheet shows the same animal: every face of every body reads, texel by texel and in every coat, what it read in another commit; nothing else in the model changed.
    uv run --with pillow --with numpy python tools/light/same_paint.py HEAD~1            against that commit; also draws each body from 12 sides, in every coat, standing and moving, and counts pixels that differ
It holds for any pose, because it looks at the paint and not at pictures. Paint so small that one flat texel stands for a whole face counts as the same when every texel of the face had that colour."""
import io, json, math, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent)]
import lean, trim_sheets
RP, ROOT = trim_sheets.RP, trim_sheets.ROOT
def before(ref, p): return subprocess.run(["git", "show", f"{ref}:{p.relative_to(ROOT).as_posix()}"], cwd=ROOT, capture_output=True, check=True).stdout
def sheet(b): return np.asarray(Image.open(io.BytesIO(b)).convert("RGBA"))
def bare(d): d = json.loads(json.dumps(d)); [(g["description"].pop("texture_width"), g["description"].pop("texture_height"), [c.update(uv=sorted(c["uv"]) if isinstance(c["uv"], dict) else 0) for b in g["bones"] for c in b.get("cubes", [])]) for g in d["minecraft:geometry"]]; return d
def read(c, im):
    """what each face shows, as the game reads it: the turned ones turned"""
    if isinstance(c["uv"], dict):
        out = []
        for f, q in sorted(c["uv"].items()): (x, y), (w, h) = q["uv"], q["uv_size"]; t = im[min(y, y + h):max(y, y + h), min(x, x + w):max(x, x + w)]; out.append(t[::-1 if h < 0 else 1, ::-1 if w < 0 else 1])
        return out
    (x, y), (w, h, d) = c["uv"], (math.ceil(v) for v in c["size"])
    if any(v != int(v) for v in c["size"]): return [im[y:y + d + h, x:x + 2 * (w + d)]]            # rounded up or down, the net lies in here
    return [im[y:y + d, x + d:x + d + 2 * w], im[y + d:y + d + h, x:x + 2 * (w + d)]]
def same(a, b): return a.shape == b.shape and (a == b).all() or b.shape[:2] == (1, 1) and a.size > 0 and (a == b).all()
def one(job):
    ref, tex, files = job; bad, faces, pics, worst = [], 0, 0, 0; new = {t: sheet((RP / f"{t}.png").read_bytes()) for t in tex}; old = {t: sheet(before(ref, RP / f"{t}.png")) for t in tex}; name = files[0].stem
    for p in files:
        A, B = json.loads(before(ref, p)), trim_sheets.load(p)
        if bare(A) != bare(B): bad.append(f"{p.name}: more than the paint changed")
        for g, h in zip(A["minecraft:geometry"], B["minecraft:geometry"]):
            if [h["description"][k] for k in ("texture_width", "texture_height")] != list(new[tex[0]].shape[1::-1]): bad.append(f"{p.name}: the sheet has another size")
            for t in tex:
                for c, d in ((c, d) for x, y in zip(g["bones"], h["bones"]) for c, d in zip(x.get("cubes", []), y.get("cubes", []))):
                    q = list(zip(read(c, old[t]), read(d, new[t]))); faces += len(q); bad += [f"{p.name} {t}"] * (not all(same(u, v) for u, v in q))
            a, b = ({"g": lean.plain(x), "ims": [m[t] for t in tex], "clips": {}} for x, m in ((g, old), (h, new))); turn = {"bones": {x["name"]: {"rotation": [(13 * i) % 25 - 12, (7 * i) % 21 - 10, (5 * i) % 17 - 8]} for i, x in enumerate(g["bones"])}}
            for clip in (None, turn):
                P, Q = lean.posed(a, clip), lean.posed(b, clip); mid, size = lean.middle(P)
                for j in range(6):
                    V = lean.rot(-(8, 30, -20)[j % 3], 0, 0) @ lean.rot(0, j * 60 + 11, 0) @ np.diag([-1., 1, 1]); s = [lean.raster(z, V, 300 / size, (300, 300), mid, x["ims"][0]) for z, x in ((P, a), (Q, b))]
                    for i in range(len(tex)): u, v = (lean.colour(who[0], tx[0], x["ims"][i], np.ones(len(z[0]))) for (who, tx, _), x, z in ((s[0], a, P), (s[1], b, Q))); pics += 1; worst = max(worst, int((u != v).any(2).sum()))
    return name, len(files), len(tex), faces, pics, worst, sorted(set(bad))
if __name__ == "__main__":
    ref = sys.argv[1] if len(sys.argv) > 1 else "HEAD"; moved = set(subprocess.run(["git", "diff", "--name-only", ref, "--", "QoL_RP"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()); jobs = [(ref, t, [p for p, _ in g]) for t, g in trim_sheets.groups() if any(p.relative_to(ROOT).as_posix() in moved for p, _ in g)]
    had = set(subprocess.run(["git", "ls-tree", "-r", "--name-only", ref, "--", "QoL_RP"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")); known = lambda j: all(p.relative_to(ROOT).as_posix() in had for p in [*j[2], *(RP / f"{t}.png" for t in j[1])])
    for j in jobs: known(j) or print("not in that commit, nothing to compare:", j[2][0].stem)
    jobs = [j for j in jobs if known(j)]
    with ProcessPoolExecutor(lean.WORK) as pool: R = sorted(pool.map(one, jobs))
    for n, f, c, k, p, w, bad in R: print(f"{'FAIL' if bad or w else 'same'} {n}: {f} bodies, {c} coats, {k} faces read, {p} pictures, {w} pixels differ", *bad)
    fail = sum(bool(r[5] or r[6]) for r in R); print(f"{len(R)} animals, {sum(r[3] for r in R)} faces, {sum(r[4] for r in R)} pictures: " + (f"FAIL {fail}" if fail else "all the same")); sys.exit(bool(fail))
