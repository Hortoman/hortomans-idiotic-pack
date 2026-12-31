#!/usr/bin/env python3
"""Render crisp 256x256 RGBA UV-textured 3D portraits for the two Kings (9 variants).
Excludes bones scaled to 0 at t=0 of the entity's idle clip (prevents stacked spare eyes/mouths/throats)
and keeps only one set of claws, one tail and one bill per Therizinosaurus Canon coat.

Run from repo root:
    uv run --with pillow --with numpy python tools/render_king_portraits.py
"""
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RP = ROOT / "QoL_RP"
OUT = RP / "textures" / "ui" / "tome"

# Same Bedrock -> kit face mapping as tools/megafauna/source/export.py (front is -z in kit space)
FACE = {
    "north": (2, 0, 0, 1, 1, 1),
    "south": (2, 1, 0, 0, 1, 1),
    "east":  (0, 1, 2, 1, 1, 1),
    "west":  (0, 0, 2, 0, 1, 1),
    "up":    (1, 1, 0, 1, 2, 1),
    "down":  (1, 0, 0, 1, 2, 0),
}

ZERO = (0.0, 0.0, 0.0)


def A(*v):
    return np.array(v, float)


def rot(rx, ry, rz):
    sx, cx = math.sin(math.radians(rx)), math.cos(math.radians(rx))
    sy, cy = math.sin(math.radians(ry)), math.cos(math.radians(ry))
    sz, cz = math.sin(math.radians(rz)), math.cos(math.radians(rz))
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], float)
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], float)
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], float)
    return Z @ Y @ X


def _is_zero_scale(val):
    if isinstance(val, (int, float)):
        return float(val) == 0.0
    if isinstance(val, list) and len(val) >= 3:
        return all(float(x) == 0.0 for x in val[:3])
    if isinstance(val, dict) and val:
        # Check t=0.0 key if present, else earliest numeric timestamp
        def _tkey(k):
            try:
                return float(k)
            except Exception:
                return 1e9
        first = val[min(val.keys(), key=_tkey)]
        if isinstance(first, dict):
            first = first.get("post", first.get("pre", 1))
        return _is_zero_scale(first)
    return False


def idle_hidden_bones(entity_name):
    anim_path = RP / "animations" / f"{entity_name}.animation.json"
    if not anim_path.exists():
        return set()
    anims = json.loads(anim_path.read_text(encoding="utf-8")).get("animations", {})
    idle_key = next((k for k in anims if k.endswith(".idle")), None)
    if not idle_key:
        return set()
    hidden = set()
    for bname, bdata in anims[idle_key].get("bones", {}).items():
        if "scale" in bdata and _is_zero_scale(bdata["scale"]):
            hidden.add(bname)
    return hidden


def load_entity_items(entity_name, tex_key, hide_prefixes=(), extra_hidden=(), moment=None):
    """moment: a second of the idle clip to stand in. Needed where lids and a pouch work by scale: without a clip the eye is shut and the pouch full"""
    geo_path = RP / "models" / "entity" / f"{entity_name}.geo.json"
    ent_path = RP / "entity" / f"{entity_name}.entity.json"
    ent_desc = json.loads(ent_path.read_text(encoding="utf-8"))["minecraft:client_entity"]["description"]
    tex_rel = ent_desc["textures"][tex_key]
    tex_path = RP / f"{tex_rel}.png"

    im = np.asarray(Image.open(tex_path).convert("RGBA")).astype(float)
    geo = json.loads(geo_path.read_text(encoding="utf-8"))["minecraft:geometry"][0]
    bs = geo["bones"]
    by = {b["name"]: b for b in bs}
    geo_w = float(geo["description"].get("texture_width", im.shape[1]))
    geo_h = float(geo["description"].get("texture_height", im.shape[0]))
    sx = im.shape[1] / geo_w
    sy = im.shape[0] / geo_h

    hidden_direct = idle_hidden_bones(entity_name) | set(extra_hidden)

    def is_hidden(b):
        cur = b
        while cur:
            nm = cur["name"]
            if cur.get("neverRender") or nm in hidden_direct:
                return True
            if hide_prefixes and any(nm.startswith(p) for p in hide_prefixes):
                return True
            cur = by.get(cur.get("parent"))
        return False

    pose = {}
    if moment is not None:
        import mob_raster
        pose = mob_raster.bake(entity_name, [("idle", moment)])

    ours = lambda q: rot(-q[0], -q[1], q[2])
    at_ = lambda p: A(-p[0], p[1], p[2])

    def xf(b):
        R, t = np.eye(3), np.zeros(3)
        cur = b
        while cur:
            p, now = at_(cur.get("pivot", ZERO)), pose.get(cur["name"], {})
            Q = ours(np.add(cur.get("rotation", ZERO), now.get("rotation", ZERO))) @ np.diag(now.get("scale", (1, 1, 1)))
            t = Q @ (t - p) + p + at_(now.get("position", ZERO))
            R = Q @ R
            cur = by.get(cur.get("parent"))
        return R, t

    items = []
    for b in bs:
        if is_hidden(b):
            continue
        R, t = xf(b)
        for c in b.get("cubes", []):
            uv_map = c.get("uv")
            if not isinstance(uv_map, dict):
                continue
            s = A(*c["size"]).astype(float)
            o = c["origin"]
            a = A(-o[0] - s[0], o[1], o[2]).astype(float)
            p = at_(c.get("pivot", ZERO))
            Q = ours(c.get("rotation", ZERO))
            faces = {}
            for fn, q in uv_map.items():
                if fn not in FACE:
                    continue
                ax, sg, u, ur, v, vr = FACE[fn]
                (ux, uy), (uw, vh) = q["uv"], q["uv_size"]
                x0 = int(round(min(ux, ux + uw) * sx))
                x1 = int(round(max(ux, ux + uw) * sx))
                y0 = int(round(min(uy, uy + vh) * sy))
                y1 = int(round(max(uy, uy + vh) * sy))
                x0 = max(0, min(im.shape[1], x0))
                x1 = max(x0 + 1, min(im.shape[1], x1)) if x1 > x0 else min(im.shape[1], x0 + 1)
                y0 = max(0, min(im.shape[0], y0))
                y1 = max(y0 + 1, min(im.shape[0], y1)) if y1 > y0 else min(im.shape[0], y0 + 1)
                T_ = im[y0:y1, x0:x1]
                if T_.size == 0:
                    continue
                if vh < 0:
                    T_ = T_[::-1]
                if uw < 0:
                    T_ = T_[:, ::-1]
                T_ = np.swapaxes(T_, 0, 1)
                if ur:
                    T_ = T_[::-1]
                if vr:
                    T_ = T_[:, ::-1]
                rgb = T_[..., :3].copy()
                rgb[T_[..., 3] < 128] = np.nan
                i, j = [e for e in range(3) if e != ax]
                k = rgb if i == u else np.swapaxes(rgb, 0, 1)
                faces[ax, sg] = (i, j, k.shape[0], k.shape[1], k)
            if faces:
                items.append((R @ Q, R @ (p - Q @ p) + t, (a, s, faces)))
    return items


def render_portrait(items, yaw=122.0, pitch=10.0, size=512, out_size=256, pad=0.07):
    V = rot(pitch, 0, 0) @ rot(0, yaw, 0)
    L = A(-0.42, 0.78, 0.46)
    L /= np.linalg.norm(L)
    L2 = A(0.55, 0.25, -0.35)
    L2 /= np.linalg.norm(L2)

    # First pass: compute projected bounding box for tight auto-framing
    corners = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)
    min_x = min_y = 1e9
    max_x = max_y = -1e9
    for R, t, (a, s, _) in items:
        Q = V @ R
        T = V @ t
        pts = (a + corners * s) @ Q.T + T
        min_x = min(min_x, float(pts[:, 0].min()))
        max_x = max(max_x, float(pts[:, 0].max()))
        min_y = min(min_y, float(pts[:, 1].min()))
        max_y = max(max_y, float(pts[:, 1].max()))

    span_x = max(1e-3, max_x - min_x)
    span_y = max(1e-3, max_y - min_y)
    usable = size * (1.0 - 2.0 * pad)
    sc = usable / max(span_x, span_y)
    mid_x = 0.5 * (min_x + max_x)
    mid_y = 0.5 * (min_y + max_y)
    cx = size * 0.5 - mid_x * sc
    cy = size * 0.5 + mid_y * sc

    im = np.zeros((size, size, 4), np.uint8)
    zb = np.full((size, size), -1e12, float)

    for R, t, (a, s, faces) in items:
        Q = V @ R
        T = V @ t
        for (ax, sg), (i, j, ni, nj, tex) in faces.items():
            col_ax = Q[:, ax]
            nlen = float(np.linalg.norm(col_ax))
            if nlen < 1e-8:
                continue
            n = (col_ax / nlen) * (1.0 if sg else -1.0)
            if n[2] <= 0.01:
                continue
            o = a.copy()
            o[ax] += s[ax] * sg
            O = Q @ o + T
            va = Q[:, i] * s[i] * sc
            vb = Q[:, j] * s[j] * sc
            ox, oy = cx + O[0] * sc, cy - O[1] * sc
            a2 = (va[0], -va[1])
            b2 = (vb[0], -vb[1])
            xs = (ox, ox + a2[0], ox + b2[0], ox + a2[0] + b2[0])
            ys = (oy, oy + a2[1], oy + b2[1], oy + a2[1] + b2[1])
            x0 = max(0, int(min(xs)))
            x1 = min(size, int(max(xs)) + 2)
            y0 = max(0, int(min(ys)))
            y1 = min(size, int(max(ys)) + 2)
            det = a2[0] * b2[1] - a2[1] * b2[0]
            if x0 >= x1 or y0 >= y1 or abs(det) < 1e-6:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1) + 0.5 - ox, np.arange(y0, y1) + 0.5 - oy)
            u = (X * b2[1] - Y * b2[0]) / det
            v = (Y * a2[0] - X * a2[1]) / det
            d = O[2] * sc + u * va[2] + v * vb[2]
            mask = (u >= 0) & (u < 1) & (v >= 0) & (v < 1) & (d > zb[y0:y1, x0:x1])
            if not mask.any():
                continue
            ui = np.clip((u[mask] * ni).astype(int), 0, ni - 1)
            vi = np.clip((v[mask] * nj).astype(int), 0, nj - 1)
            col = tex[ui, vi]
            valid = ~np.isnan(col[:, 0])
            if not valid.any():
                continue
            sub_mask = mask.copy()
            sub_mask[mask] = valid
            zb[y0:y1, x0:x1][sub_mask] = d[sub_mask]
            light = 0.62 + 0.36 * max(0.0, float(n @ L)) + 0.10 * max(0.0, float(n @ L2))
            rgb = np.clip(col[valid] * light, 0, 255).astype(np.uint8)
            im[y0:y1, x0:x1, :3][sub_mask] = rgb
            im[y0:y1, x0:x1, 3][sub_mask] = 255

    # Tighten final alpha crop cleanly with balanced margin
    ys_nz, xs_nz = np.where(im[..., 3] > 0)
    if len(xs_nz):
        bx0, bx1 = int(xs_nz.min()), int(xs_nz.max()) + 1
        by0, by1 = int(ys_nz.min()), int(ys_nz.max()) + 1
        crop = Image.fromarray(im[by0:by1, bx0:bx1], "RGBA")
        cw, ch = crop.size
        target = int(round(size * (1.0 - 2.0 * pad)))
        scale = target / max(cw, ch)
        nw, nh = max(1, int(round(cw * scale))), max(1, int(round(ch * scale)))
        resized = crop.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2), resized)
    else:
        canvas = Image.fromarray(im, "RGBA")
    return canvas.resize((out_size, out_size), Image.LANCZOS)


JOBS = [
    # (output_stem, entity_name, texture_key, hide_prefixes, yaw, pitch[, second of idle to stand in])
    ("look_therizinosaurus_canon",           "look_therizinosaurus_canon",     "a_jungle",    ("nailb", "nailc", "seta_", "billb_", "billc_"), 124.0, 10.0, 1.0),
    ("look_therizinosaurus_canon_tragopan",  "look_therizinosaurus_canon",     "b_tragopan",  ("naila", "nailc", "seta_", "billb_", "billc_"), 124.0, 10.0, 1.0),
    ("look_therizinosaurus_condor",          "look_therizinosaurus_condor",    "a_condor",    (),                 124.0, 10.0),
    ("look_therizinosaurus_cassowary",       "look_therizinosaurus_cassowary", "a_night",     (),                 124.0, 10.0),
    ("look_therizinosaurus_crane",           "look_therizinosaurus_crane",     "a_grey",      (),                 124.0, 10.0),
    ("look_baryonyx_concept",                "look_baryonyx_concept",          "a_blue",      (),                 120.0, 11.0),
    ("look_baryonyx_concept_river",          "look_baryonyx_concept",          "b_river",     (),                 120.0, 11.0),
    ("look_baryonyx_concept_mud",            "look_baryonyx_concept",          "c_mud",       (),                 120.0, 11.0),
    ("look_baryonyx_fossil_mix",             "look_baryonyx_fossil_mix",       "shore",       (),                 120.0, 11.0),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for stem, ent, tex_key, hide_pfx, yaw, pitch, *moment in JOBS:
        items = load_entity_items(ent, tex_key, hide_prefixes=hide_pfx, moment=moment[0] if moment else None)
        img = render_portrait(items, yaw=yaw, pitch=pitch, size=512, out_size=256, pad=0.06)
        dest = OUT / f"{stem}.png"
        img.save(dest)
        alpha = np.asarray(img)[..., 3]
        cov = float((alpha > 16).mean()) * 100.0
        print(f"rendered {dest.name:44s} cubes={len(items):3d} cov={cov:4.1f}% size={dest.stat().st_size}B")


if __name__ == "__main__":
    main()
