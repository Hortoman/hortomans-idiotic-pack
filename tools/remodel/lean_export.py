"""Writes a mob of mobs/ as light Bedrock files: every look on one layout, no hidden face, few bones, shadow in the paint, left and right sharing it. Nothing goes into the pack.
    python3 tools/remodel/lean_export.py solifuge --out DIR [--faces 900] [--shade .55]    shade: shadow baked into the paint, off because it is hardly seen; the solifuge kept in tools/light/models has it
The kit draws, tools/light/lean.py does the rest. Needs numpy, pillow and scipy."""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "light"))
from remodel import *
import lean
def raw(mob):
    """the mob as it leaves the kit: one box a cube, a bone for each turned box, all looks on one sheet layout"""
    q = model(mob); sheets, geo = [], None
    for look in q.LOOKS:
        m = build(q, look); rects = []; bones = E.part(m, list(m.b), lambda b: m.b[b][2], rects, dict(faces=0, hidden=0, nudged=0)); W = 1024; x = y = h = 0; at = []
        for t, _, _ in rects:
            if x + t.shape[1] > W: x, y, h = 0, y + h, 0
            at.append((x, y)); x += t.shape[1]; h = max(h, t.shape[0])
        im = np.zeros((y + h, W, 4), np.uint8)
        for (t, uv, f), (x, y) in zip(rects, at):
            on = ~(t == np.array(HOLE_)).all(-1); b, a = t.shape[:2]
            if on.any(): im[y:y + b, x:x + a, :3] = np.where(on[..., None], t, 0); im[y:y + b, x:x + a, 3] = on * 255; uv[f] = {"uv": [x, y], "uv_size": [a, b]}
        sheets.append(im); geo = geo or bones
    for b in geo:
        b["cubes"] = [c for c in b.get("cubes", []) if c["uv"]]; b["cubes"] or b.pop("cubes")
    d = next(g for g in load(files()[client(q.OLD)["geometry"]["default"]])["minecraft:geometry"])["description"]
    return {"g": {"description": {**d, "texture_width": 1024, "texture_height": sheets[0].shape[0]}, "bones": geo}, "ims": sheets, "clips": lean.of(q.OLD)[0]["clips"]}, [Path(p).stem for p in client(q.OLD)["textures"].values()]
if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument("mob"); q.add_argument("--out", required=True); q.add_argument("--faces", type=int); q.add_argument("--shade", type=float, default=0); q.add_argument("--care", default="head,jaw,fang"); o = q.parse_args()
    a, coats = raw(o.mob); print("drawn", lean.count(a)); lean.fold(a); print("folded", lean.count(a)["bones"], "bones")
    if o.shade: lean.shade(a, o.shade)
    lean.spare(a, o.faces or 0, tuple(o.care.split(",")), hold=None, free=not o.faces); lean.pack(a); print("is   ", lean.count(a)); lean.save(a, f"{o.mob}_lean", [f"{c}_lean" for c in coats], o.out, f"qol_{o.mob}_lean")
