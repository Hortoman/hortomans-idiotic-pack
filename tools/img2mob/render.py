"""img2mob / render: a small exact RAY-CASTING renderer for ANY mobspec1 file (orthographic camera, textured, no GPU, no browser). It reads the geometry + texture straight from the spec,
so it checks the FILE the game will read. Bone rest rotations are ignored (all img2mob models have none). Also: reference-vs-model comparison sheets with IoU.
yaw 0 = looking at the front of the mob (camera at -z), 90 = its right side (camera at +x), 180 = back, -90 = left; pitch 90 = from above (front at the top of the picture)."""
import base64, io, json, math
import numpy as np, cv2
from PIL import Image

BG = (236, 233, 226)
LIGHT = {"up": 1.0, "north": 0.93, "south": 0.84, "east": 0.8, "west": 0.8, "down": 0.6}

def spec_cubes(spec):
    out = []
    for b in spec["model"]["bones"]:
        for c in b["cubes"]: out.append((b["name"], c))
    return out

def spec_texture(spec):
    png = spec["texture"]["png"].split(",", 1)[1]; return np.array(Image.open(io.BytesIO(base64.b64decode(png))).convert("RGBA"))

def render_spec(spec, yaw=0.0, pitch=0.0, size=360, labels=False, tex=None, bg=BG):
    tex = spec_texture(spec) if tex is None else tex; cubes = spec_cubes(spec)
    lo = np.array([c["o"] for _, c in cubes], float); sz = np.array([c["s"] for _, c in cubes], float); hi = lo + sz
    centre = (lo.min(0) + hi.max(0)) / 2; diag = float(np.linalg.norm(hi.max(0) - lo.min(0)))
    ya, pa = math.radians(yaw), math.radians(pitch)
    cam = np.array([math.sin(ya) * math.cos(pa), math.sin(pa), -math.cos(ya) * math.cos(pa)]); d = -cam
    up_w = np.array([0, 1.0, 0]) if abs(pitch) < 89 else np.array([0, 0, -1.0])
    r = np.cross(d, up_w); r /= np.linalg.norm(r); u = np.cross(r, d)
    scale = size * 0.92 / diag
    ii, jj = np.meshgrid(np.arange(size), np.arange(size)); sx = (ii - size / 2) / scale; sy = -(jj - size / 2) / scale
    P = centre[None, None, :] + r * sx[..., None] + u * sy[..., None] - d * diag * 2; P = P.reshape(-1, 3)
    D = np.where(np.abs(d) < 1e-9, 1e-9, d)
    best = np.full(len(P), np.inf); who = np.full(len(P), -1); face_ax = np.zeros(len(P), int)
    for k in range(len(cubes)):
        t1 = (lo[k] - P) / D; t2 = (hi[k] - P) / D; tn = np.minimum(t1, t2); tf = np.maximum(t1, t2)
        te = tn.max(1); tx = tf.min(1); hit = (tx > te) & (te < best)
        who[hit] = k; best[hit] = te[hit]; face_ax[hit] = tn[hit].argmax(1)
    img = np.empty((len(P), 3), np.uint8); img[:] = bg; th, tw = tex.shape[:2]
    for k in np.unique(who[who >= 0]):
        m = who == k; name, c = cubes[k]; x0, y0, z0 = c["o"]; w, h, dd = c["s"]; x1, y1, z1 = x0 + w, y0 + h, z0 + dd; U, Vv = c["uv"]
        p = P[m] + best[m, None] * d; ax = face_ax[m]; sgn = d[ax] > 0   # entering through the LOW face when moving +
        col = np.zeros(m.sum(), int); row = np.zeros(m.sum(), int); fx = np.zeros(m.sum(), int); fy = np.zeros(m.sum(), int); light = np.zeros(m.sum())
        W, H, Dd = int(math.ceil(w)), int(math.ceil(h)), int(math.ceil(dd))
        def setf(sel, name_, ox, oy, cc, rr):
            fx[sel] = ox; fy[sel] = oy; col[sel] = np.floor(cc[sel]).astype(int); row[sel] = np.floor(rr[sel]).astype(int); light[sel] = LIGHT[name_]
        px, py, pz = p[:, 0], p[:, 1], p[:, 2]
        setf((ax == 2) & sgn, "north", U + Dd, Vv + Dd, x1 - px, y1 - py)
        setf((ax == 2) & ~sgn, "south", U + 2 * Dd + W, Vv + Dd, px - x0, y1 - py)
        setf((ax == 0) & ~sgn, "east", U, Vv + Dd, z1 - pz, y1 - py)
        setf((ax == 0) & sgn, "west", U + Dd + W, Vv + Dd, pz - z0, y1 - py)
        setf((ax == 1) & ~sgn, "up", U + Dd, Vv, x1 - px, z1 - pz)
        setf((ax == 1) & sgn, "down", U + Dd + W, Vv, x1 - px, pz - z0)
        col = np.clip(col, 0, 10 ** 6); row = np.clip(row, 0, 10 ** 6)
        tx_ = np.clip(fx + col, 0, tw - 1); ty_ = np.clip(fy + row, 0, th - 1); texel = tex[ty_, tx_]
        rgb = (texel[:, :3] * light[:, None]).astype(np.uint8); rgb[texel[:, 3] == 0] = bg
        img[m] = rgb
    img = img.reshape(size, size, 3)
    if labels:
        for k, (name, c) in enumerate(cubes):
            ctr = np.array(c["o"]) + np.array(c["s"]) / 2; v = ctr - centre
            x_, y_ = int(size / 2 + np.dot(v, r) * scale), int(size / 2 - np.dot(v, u) * scale)
            cv2.putText(img, str(k), (x_ - 5, y_ + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 255), 1, cv2.LINE_AA)
    return img

def four_views(spec, size=300, labels=False):
    vs = [(0, 0), (90, 0), (180, 0), (35, 28), (0, 90)]
    return np.concatenate([render_spec(spec, y, p, size, labels) for y, p in vs], axis=1)

def silhouette_diff(ref, mod, size=200):
    """ref/mod bool arrays (any shape, resized to size x size keeping the model aspect) -> RGB: grey = both, red = reference only (MISSING in the model), blue = model only (EXTRA)"""
    h, w = ref.shape; s = size / max(h, w); nh, nw = max(1, int(h * s)), max(1, int(w * s))
    a = cv2.resize(ref.astype(np.uint8), (nw, nh), interpolation=cv2.INTER_NEAREST).astype(bool); b = cv2.resize(mod.astype(np.uint8), (nw, nh), interpolation=cv2.INTER_NEAREST).astype(bool)
    out = np.full((size, size, 3), 255, np.uint8); oy, ox = (size - nh) // 2, (size - nw) // 2; sub = out[oy:oy + nh, ox:ox + nw]
    sub[a & b] = (170, 170, 170); sub[a & ~b] = (220, 60, 60); sub[~a & b] = (70, 90, 220); return out

def label(img, text):
    img = img.copy(); cv2.putText(img, text, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (20, 20, 20), 1, cv2.LINE_AA); return img
