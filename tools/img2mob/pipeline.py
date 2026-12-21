"""img2mob / pipeline: pictures -> mobspec1 + report + comparison sheet. See ../../docs/REVERSE_ENGINEERING.md for the human procedure around it."""
import json, os
import numpy as np, cv2
from views import View, plan_dims
from hull import carve, extrude, silhouettes
from boxes import decompose, decompose_symmetric, symmetrise, voxels_of, iou, refine
from texture import colour_faces, fill_unknown, pack, paint
from spec import build_spec
from render import render_spec, four_views, silhouette_diff, label

def build(name, front, side=None, top=None, height=32.0, width=None, depth=None, side_facing="right", top_facing="up", symmetric=None, max_boxes=24, profile="ellipse",
          parts=None, seg=None, quantise=0, stats=None, refine_rounds=3, out=None, min_vol=2, coverage=0.99, flip_front=False):
    warn = []; seg = seg or {}
    vf = View("front", front, seg=seg); vs = View("side", side, side_facing, seg) if side else None; vt = View("top", top, top_facing, seg) if top else None
    for v in (vf, vs, vt):
        if v is None: continue
        mh, mw = v.mask_full.shape
        ys, xs = np.where(v.mask_full)
        if ys.min() <= 1 or xs.min() <= 1 or ys.max() >= mh - 2 or xs.max() >= mw - 2: warn.append(f"{v.kind}: the silhouette touches the picture edge; it may be cut off or the background was not removed (try --seg-tol / --seg-mode grabcut)")
    X, Y, Z = plan_dims(vf, vs, vt, height, 1.0, width, depth)
    if Z is None:
        Z = int(depth or round(X * 0.6)); warn.append(f"only a front picture: depth guessed {Z}px with a {profile} profile (give --depth, or better a side picture)")
    if vs is not None and abs(vs.h_px / vs.w_px - Y / Z) / (Y / Z) > 0.35 and not depth: pass
    Fm, Frgb = vf.model_arrays(Y, X); targets = {"F": Fm}; rgbs = {"F": Frgb}; masks = {"F": Fm}
    Sm = Tm = None
    if vs is not None: Sm, Srgb = vs.model_arrays(Y, Z); targets["S"] = Sm; rgbs["S"] = Srgb; masks["S"] = Sm
    if vt is not None:
        Tm, Trgb = vt.model_arrays(Z, X); targets["T"] = Tm; rgbs["T"] = Trgb; masks["T"] = Tm
        if vs is None: pass
    if vs is None and vt is None: V = extrude(Fm, Z, profile)
    else: V = carve(Fm, Sm, Tm)
    if symmetric: V = symmetrise(V, symmetric)
    if not V.any(): raise RuntimeError("empty hull: the silhouettes do not overlap (wrong facing? front and side pictures of different poses?)")
    dec = decompose_symmetric if symmetric else decompose
    boxes, uncovered = dec(V, max_boxes=(max(1, max_boxes // 2) if symmetric else max_boxes), min_vol=min_vol, coverage=coverage)
    if refine_rounds and not symmetric: boxes, _ = refine(boxes, targets, V.shape, refine_rounds)
    Vb = voxels_of(boxes, V.shape); F2, S2, T2 = silhouettes(Vb)
    sy = (lambda a: a | a[:, ::-1]) if symmetric == "or" else ((lambda a: a & a[:, ::-1]) if symmetric == "and" else (lambda a: a))   # symmetric builds are judged against the symmetrised picture
    ious = {"front": iou(F2, sy(Fm))}
    if Sm is not None: ious["side"] = iou(S2, Sm)
    if Tm is not None: ious["top"] = iou(T2, sy(Tm))
    ious["hull_voxels_covered"] = float(1 - (V & ~Vb).sum() / V.sum()); ious["extra_voxels"] = float((Vb & ~V).sum() / Vb.sum())
    faces = fill_unknown(Vb, colour_faces(Vb, rgbs, masks))
    dims = [(x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1) for (x0, y0, z0, x1, y1, z1) in boxes]
    tw, th, pos = pack(dims); sheet = paint(boxes, faces, Vb, tw, th, pos, quantise=quantise)
    bm = [([x0 - X / 2, y0, z0 - Z / 2], [x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1]) for (x0, y0, z0, x1, y1, z1) in boxes]
    sp = build_spec(name, bm, pos, sheet, parts, stats)
    rep = {"name": name, "grid_xyz": [X, Y, Z], "boxes": len(boxes), "uncovered_of_hull": round(uncovered, 4), "iou": {k: round(v, 4) for k, v in ious.items()}, "texture": [tw, th], "warnings": warn,
           "box_table": [{"i": i, "centre": [round(o[0] + s[0] / 2, 1), round(o[1] + s[1] / 2, 1), round(o[2] + s[2] / 2, 1)], "size": s} for i, (o, s) in enumerate(bm)]}
    gates = [ious["front"] >= 0.90] + ([ious["side"] >= 0.90] if "side" in ious else []) + ([ious["top"] >= 0.90] if "top" in ious else []) + [uncovered <= 0.04]
    rep["verdict"] = "PASS" if all(gates) else "NEEDS WORK (raise --boxes, check the pictures)"
    if out:
        os.makedirs(out, exist_ok=True); json.dump(sp, open(f"{out}/{name}.mobspec.json", "w"), indent=1); json.dump(rep, open(f"{out}/{name}.report.json", "w"), indent=1)
        cv2.imwrite(f"{out}/{name}.compare.png", compare_sheet(vf, vs, vt, (sy(Fm), Sm, (sy(Tm) if Tm is not None else None)), (F2, S2, T2), sp)[:, :, ::-1])
        cv2.imwrite(f"{out}/{name}.boxes.png", four_views(sp, 300, labels=True)[:, :, ::-1])
    return sp, rep

def compare_sheet(vf, vs, vt, refs, mods, sp, size=260):
    rows = []
    for v, ref, mod, (yaw, pitch), nm in ((vf, refs[0], mods[0], (0, 0), "front"), (vs, refs[1], mods[1], (90, 0), "side"), (vt, refs[2], mods[2], (0, 90), "top")):
        if v is None: continue
        pic = cv2.resize(np.where(v.mask[..., None], v.rgba[..., :3], 236).astype(np.uint8), (size, size), interpolation=cv2.INTER_AREA) if False else _fit(np.where(v.mask[..., None], v.rgba[..., :3], 236).astype(np.uint8), size)
        diff = silhouette_diff(ref, mod, size); mr = render_spec(sp, yaw, pitch, size)
        rows.append(np.concatenate([label(pic, f"{nm}: reference"), label(diff, f"{nm}: red=missing blue=extra IoU {iou(mod, ref):.3f}"), label(mr, f"{nm}: model")], axis=1))
    rows.append(np.concatenate([render_spec(sp, 35, 28, size), render_spec(sp, 145, 20, size), render_spec(sp, -60, 15, size)], axis=1))
    return np.concatenate(rows, axis=0)

def _fit(img, size):
    h, w = img.shape[:2]; s = size / max(h, w); r = cv2.resize(img, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
    out = np.full((size, size, 3), 236, np.uint8); oy, ox = (size - r.shape[0]) // 2, (size - r.shape[1]) // 2; out[oy:oy + r.shape[0], ox:ox + r.shape[1]] = r; return out
