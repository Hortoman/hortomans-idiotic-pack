#!/usr/bin/env python3
"""img2mob / fitmob: picture(s) + sketch -> mobspec1 (v2 pipeline, see docs/REVERSE_ENGINEERING.md).  python3 fitmob.py job.json OUTDIR
job.json = {"name": "rock_troll", "stats": {...},
  "views": [ {"image": "troll.png", "seg": {"rect": [x, y, w, h], "fg": [strokes], "bg": [strokes]}, "camera": {"yaw": 0, "pitch": 6, "fov": 25}, "exact_angles": true} , ...],
  "parts": [ {"name": "body", "box": [x0,y0,z0,x1,y1,z1], "bone": "body", "mirror": false, "lock_axes": "z"}, ... ]   # see fit.py; "bone" groups parts into one animated bone (R / L suffix for mirrored)
  "bones": {"arm": {"pivot": "top", "walk": "armA", "walk_L": "armB"}, ...}}
Writes OUTDIR/<name>.mobspec.json, OUTDIR/overlay_<view>.png (picture | fitted render | outline on picture), OUTDIR/report.txt. Everything is geometry from the picture + sketch; texture is projected from the picture."""
import sys, os, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, fit as F, persp, ptex, spec as S, texture as T

def load_view(v, base, work_h=200, full_h=640):
    rgba = np.array(Image.open(os.path.join(base, v["image"])).convert("RGBA")); s0 = min(1.0, 1100 / max(rgba.shape[:2])); sg = v["seg"]
    if s0 < 1: rgba = np.array(Image.fromarray(rgba).resize((int(rgba.shape[1] * s0), int(rgba.shape[0] * s0)), Image.LANCZOS))
    sc = lambda L: [([[c * s0 for c in p] for p in it[:-1]] + [max(1.5, it[-1] * s0)]) if isinstance(it[0], (list, tuple)) else [it[0] * s0, it[1] * s0, max(1.5, it[2] * s0)] for it in L]
    mask = common.segment_scribble(rgba, tuple(int(c * s0) for c in sg["rect"]), sc(sg.get("fg", [])), sc(sg.get("bg", [])), iters=10)
    ys, xs = np.where(mask); m = int(0.06 * max(np.ptp(ys), np.ptp(xs))); y0, y1, x0, x1 = max(0, ys.min() - m), min(mask.shape[0], ys.max() + m + 1), max(0, xs.min() - m), min(mask.shape[1], xs.max() + m + 1)
    rgb, mk = rgba[y0:y1, x0:x1, :3], mask[y0:y1, x0:x1]
    def at(h): f = h / rgb.shape[0]; w = int(round(rgb.shape[1] * f)); return cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA), cv2.resize(mk.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST).astype(bool)
    return dict(work=at(work_h), full=at(full_h), cam0=v.get("camera", {}), exact=v.get("exact_angles", False), name=os.path.splitext(os.path.basename(v["image"]))[0])

def finalize_boxes(parts):
    lo, hi, own = F.expand(parts); lo = np.round(lo * 2) / 2; sz = np.maximum(1, np.ceil(hi - lo - 1e-6)); hi = lo + sz; return lo, hi, own

def run(job, base, out):
    os.makedirs(out, exist_ok=True); views = [load_view(v, base) for v in job["views"]]
    probs = [F.Problem(*v["work"], w_edge=0.0) for v in views]; sketch = {"parts": job["parts"], "camera": [v["cam0"] for v in views]}
    log = open(os.path.join(out, "report.txt"), "w")
    def P(*a): s = " ".join(str(x) for x in a); print(s); log.write(s + "\n"); log.flush()
    res = F.fit(probs, sketch, passes=3, log=P, lock_angles=all(v["exact"] for v in views), cam_free=job.get("cam_free", ["sx", "sy", "ldist"]) if all(v["exact"] for v in views) else None)
    parts = res["parts"]; lo, hi, own = finalize_boxes(parts); dy = lo[:, 1].min(); lo[:, 1] -= dy; hi[:, 1] -= dy; target = res["target"].copy(); target[1] -= dy
    P("silhouette IoU per view (work res):", [round(i, 3) for i in res["ious"]], " boxes:", len(lo))
    dims = [tuple(int(v) for v in (hi[k] - lo[k])) for k in range(len(lo))]; tw, th, pos = T.pack(dims)
    twins = {}; byp = {}
    for k, (pi, side) in enumerate(own): byp.setdefault(pi, {})[side] = k
    for pi, d in byp.items():
        if "R" in d and "L" in d: twins[d["L"]] = d["R"]; twins[d["R"]] = d["L"]
    faces = None; cams_full = []
    for v, cp in zip(views, res["cams"]):
        rgb, mask = v["full"]; cam = F.cam_from(cp, rgb.shape[1], rgb.shape[0], target); cams_full.append(cam)
        fs = ptex.project_texture(lo, hi, cam, rgb, mask, unshade=job.get("unshade", True))
        if faces is None: faces = fs
        else:
            for k in range(len(lo)):
                for nm in ptex.FACES:
                    c1, k1 = faces[k][nm]; c2, k2 = fs[k][nm]; m = ~k1 & k2; c1[m] = c2[m]; k1[m] = True
    seen = sum(int(faces[k][nm][1].sum()) for k in range(len(lo)) for nm in ptex.FACES); tot = sum(faces[k][nm][1].size for k in range(len(lo)) for nm in ptex.FACES)
    ptex.fill_unknown(faces, lo, hi, twins); sheet = ptex.paint_sheet(faces, pos, [hi[k] - lo[k] for k in range(len(lo))], tw, th)
    P(f"texels seen in the picture(s): {seen}/{tot} ({100 * seen / tot:.0f}%), the rest filled from mirror twin / neighbours; texture {tw}x{th}")
    # bones
    bones = job.get("bones", {}); rules = []; names = {}
    for pi, p in enumerate(parts):
        b = p.get("bone", "body")
        if b == "body": continue
        for side, k in byp[pi].items():
            nm = b + ("_" + side if side else ""); names.setdefault(nm, []).append(k)
    for nm, idx in names.items():
        base_nm = nm.rsplit("_", 1)[0] if nm.endswith(("_R", "_L")) else nm; cfg = bones.get(base_nm, {}); isL = nm.endswith("_L")
        rules.append({"name": nm, "boxes": idx, "pivot": cfg.get("pivot", "center"), "walk": cfg.get("walk_L" if isL else "walk", "none"), "atk": cfg.get("atk", "none")})
    spec = S.build_spec(job["name"], [(lo[k], hi[k] - lo[k]) for k in range(len(lo))], pos, sheet, {"parts": rules}, job.get("stats"))
    json.dump(spec, open(os.path.join(out, job["name"] + ".mobspec.json"), "w"), indent=1)
    # overlays: picture | fitted textured render (same camera) | outline of the fitted boxes on the picture
    tex = sheet
    for v, cam in zip(views, cams_full):
        rgb, mask = v["full"]; img, m2, who, t = ptex.render_textured(lo, hi, pos, tex, cam, bg=(236, 233, 226), light=job.get("unshade", True))
        over = rgb.copy(); b = np.zeros(who.shape, bool); f = who.astype(np.int32); b[:, 1:] |= f[:, 1:] != f[:, :-1]; b[1:, :] |= f[1:, :] != f[:-1, :]; over[b] = (255, 0, 255)
        cnt = (cv2.dilate(mask.astype(np.uint8), np.ones((3, 3), np.uint8)) - cv2.erode(mask.astype(np.uint8), np.ones((3, 3), np.uint8))) > 0; over[cnt] = (0, 255, 255)
        sheet_img = np.concatenate([rgb, img, over], 1); Image.fromarray(sheet_img).save(os.path.join(out, f"overlay_{v['name']}.png"))
        iou = ((who >= 0) & mask).sum() / max(1, ((who >= 0) | mask).sum()); err = np.abs(img.astype(float) - rgb.astype(float))[mask & (who >= 0)].mean()
        P(f"view {v['name']}: full-res silhouette IoU {iou:.3f}, mean colour error inside {err:.1f}/255")
    return spec, res

if __name__ == "__main__":
    job = json.load(open(sys.argv[1])); run(job, os.path.dirname(os.path.abspath(sys.argv[1])), sys.argv[2])
