"""img2mob / ptex: textured perspective rendering of boxes (used to make synthetic test pictures and to check results) and PROJECTIVE TEXTURING: paint every visible texel of every box face
with the colour the picture shows there, then fill what the picture cannot see (mirror twin, nearest texel, the box's own average, darker on the hidden / under sides).
Face layout and orientation are the Bedrock box-UV ones verified against the real Mob Forge render (same table as render.py)."""
import math
import numpy as np, cv2
from scipy import ndimage as ndi
import persp

LIGHT = {"up": 1.0, "north": 0.93, "south": 0.84, "east": 0.8, "west": 0.8, "down": 0.6}
FACES = ["north", "south", "east", "west", "up", "down"]

def face_of(ax, sgn):
    """(axis, ray moves in +axis) -> face name"""
    return {(2, True): "north", (2, False): "south", (0, False): "east", (0, True): "west", (1, False): "up", (1, True): "down"}[(int(ax), bool(sgn))]

def dims_of(size):
    return [int(math.ceil(v - 1e-9)) for v in size]            # W, H, D

def face_rect(name, uv, size):
    """(u0, v0, cols, rows) of the face inside the texture"""
    U, V = uv; W, H, D = dims_of(size)
    return {"north": (U + D, V + D, W, H), "south": (U + 2 * D + W, V + D, W, H), "east": (U, V + D, D, H), "west": (U + D + W, V + D, D, H), "up": (U + D, V, W, D), "down": (U + D + W, V, W, D)}[name]

def point_at(name, lo, hi, cc, rr):
    """3D point of the face texel position (cc, rr) (float, texel units from the face's top-left corner)"""
    x0, y0, z0 = lo; x1, y1, z1 = hi
    return {"north": (x1 - cc, y1 - rr, z0), "south": (x0 + cc, y1 - rr, z1), "east": (x1, y1 - rr, z1 - cc), "west": (x0, y1 - rr, z0 + cc), "up": (x1 - cc, y1, z1 - rr), "down": (x1 - cc, y0, z0 + rr)}[name]

def texcoord(name, lo, hi, p):
    """inverse of point_at: face-local (col, row) of a point on the face"""
    x0, y0, z0 = lo; x1, y1, z1 = hi; px, py, pz = p[..., 0], p[..., 1], p[..., 2]
    return {"north": (x1 - px, y1 - py), "south": (px - x0, y1 - py), "east": (z1 - pz, y1 - py), "west": (pz - z0, y1 - py), "up": (x1 - px, z1 - pz), "down": (x1 - px, pz - z0)}[name]

def render_textured(lo, hi, uvs, tex, cam, bg=(236, 233, 226), light=True):
    """-> rgb (H,W,3) uint8, mask, who, t"""
    who, t, ax, sg = persp.raycast(lo, hi, cam); P = who >= 0; img = np.empty((cam.H, cam.W, 3), np.uint8); img[:] = bg
    pts = persp.hit_points(cam, np.where(P, who, 0), np.where(P, t, 0.0)); th, tw = tex.shape[:2]; mask = P.copy()
    for k in np.unique(who[P]):
        sel = who == k
        for fi, nm in enumerate(FACES):
            a, s = {"north": (2, True), "south": (2, False), "east": (0, False), "west": (0, True), "up": (1, False), "down": (1, True)}[nm]
            m = sel & (ax == a) & (sg == s)
            if not m.any(): continue
            u0, v0, cols, rows = face_rect(nm, uvs[k], hi[k] - lo[k]); c, r = texcoord(nm, lo[k], hi[k], pts[m])
            tx = np.clip(u0 + np.floor(c).astype(int), 0, tw - 1); ty = np.clip(v0 + np.floor(r).astype(int), 0, th - 1); texel = tex[ty, tx]
            rgb = texel[:, :3].astype(np.float32) * (LIGHT[nm] if light else 1.0); out = img[m]; out[:] = np.clip(rgb, 0, 255).astype(np.uint8)
            out[texel[:, 3] == 0] = bg; img[m] = out; mm = mask[m]; mm[texel[:, 3] == 0] = False; mask[m] = mm
    return img, mask, who, t

def boxes_of_spec(spec):
    """cubes of a mobspec1 file -> lo, hi, uvs, owner bone names (bone rotations ignored)"""
    lo, hi, uv, nm = [], [], [], []
    for b in spec["model"]["bones"]:
        for c in b["cubes"]:
            o = np.array(c["o"], float); s = np.array(c["s"], float); lo.append(o); hi.append(o + s); uv.append(tuple(c["uv"])); nm.append(b["name"])
    return np.array(lo), np.array(hi), uv, nm

# ------------------------------------------------------------------------------------------- projective texturing
def _levels(img):
    return {0: img.astype(np.float32)}

def project_texture(lo, hi, cam, rgb, mask, twins=None, unshade=True, erode=1, tex_size=None, uvs=None, pack=None):
    """Paint the texture of every box from the picture.
    lo, hi (B,3) boxes (model px); cam = the fitted camera; rgb (H,W,3) picture at the camera's resolution; mask = mob mask; twins = {box index: mirror twin index} (the twin is filled from it when unseen).
    Returns per box dict face -> (rgb float (rows, cols, 3), known bool (rows, cols))."""
    H, W = cam.H, cam.W; who, t, ax, sg = persp.raycast(lo, hi, cam); O = cam.origin(); m_er = ndi.binary_erosion(mask, iterations=erode) if erode else mask
    f_px = (H / 2) / math.tan(math.radians(cam.fov) / 2); out = []
    base = rgb.astype(np.float32); blur = {}
    def blurred(sig):
        key = round(sig * 2) / 2
        if key not in blur: blur[key] = cv2.GaussianBlur(base, (0, 0), key) if key > 0.3 else base
        return blur[key]
    for k in range(len(lo)):
        res = {}
        for nm in FACES:
            u0, v0, cols, rows = face_rect(nm, (0, 0), hi[k] - lo[k])
            cc, rr = np.meshgrid(np.arange(cols) + 0.5, np.arange(rows) + 0.5)
            pts = np.stack(np.broadcast_arrays(*point_at(nm, lo[k], hi[k], cc, rr)), -1).reshape(-1, 3)
            px, z = cam.project(pts); n = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}[nm]
            facing = ((O - pts) @ np.array(n, float)) > 0.02
            xi = np.round(px[:, 0]).astype(int); yi = np.round(px[:, 1]).astype(int); inside = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H) & facing
            xi = np.clip(xi, 0, W - 1); yi = np.clip(yi, 0, H - 1)
            dist = np.linalg.norm(pts - O, axis=1); vis = inside & (who[yi, xi] == k) & (np.abs(t[yi, xi] - dist) < 1.0 + 0.01 * dist) & m_er[yi, xi]
            foot = f_px / max(float(np.median(z)), 1e-3)            # picture pixels per texel at this face
            img = blurred(0.3 * foot) if foot > 1.5 else base
            col = np.zeros((len(pts), 3), np.float32)
            if vis.any(): col[vis] = cv2.remap(img, px[vis, 0:1].astype(np.float32), px[vis, 1:2].astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3)
            if unshade: col /= {"up": 1.0, "down": 0.6}.get(nm, 0.85)
            res[nm] = (col.reshape(rows, cols, 3), vis.reshape(rows, cols))
        out.append(res)
    return out

def _mirror_face(nm):
    return {"east": "west", "west": "east"}.get(nm, nm)

def fill_unknown(faces, lo, hi, twins=None, noise=0.03, seed=1):
    """in place: unseen texels <- mirror twin (flip), then nearest seen texel of the same face, then the box's own mean (hidden sides darker)."""
    rng = np.random.default_rng(seed); B = len(faces); twins = twins or {}
    for k in range(B):                                                         # 1. mirror twin
        j = twins.get(k)
        if j is None: continue
        for nm in FACES:
            col, kn = faces[k][nm]; col2, kn2 = faces[j][_mirror_face(nm)]
            if col.shape[:2] != col2.shape[:2]:
                continue
            m = ~kn & kn2[:, ::-1]; col[m] = col2[:, ::-1][m]; kn[m] = True   # (a mirrored face is the other face, reversed left-right)
    for k in range(B):
        seen = np.concatenate([faces[k][nm][0][faces[k][nm][1]] for nm in FACES]) if any(faces[k][nm][1].any() for nm in FACES) else None
        mean = seen.mean(0) if seen is not None and len(seen) else None
        for nm in FACES:
            col, kn = faces[k][nm]
            if kn.all(): continue
            if kn.any():                                                       # 2. nearest seen texel
                idx = ndi.distance_transform_edt(~kn, return_distances=False, return_indices=True); col[:] = col[idx[0], idx[1]]
            elif mean is not None:                                             # 3. own average, a bit darker on the hidden side, with a little grain
                f = 0.72 if nm == "down" else 0.9; col[:] = mean * f * (1 + rng.normal(0, noise, col.shape[:2] + (1,)))
            else:
                col[:] = 120
    return faces

def paint_sheet(faces, uvs, sizes, tw, th):
    sheet = np.zeros((th, tw, 4), np.uint8)
    for k, fs in enumerate(faces):
        for nm in FACES:
            u0, v0, cols, rows = face_rect(nm, uvs[k], sizes[k]); col = np.clip(fs[nm][0], 0, 255).astype(np.uint8)
            hh, ww = min(rows, th - v0), min(cols, tw - u0)
            if hh > 0 and ww > 0: sheet[v0:v0 + hh, u0:u0 + ww, :3] = col[:hh, :ww]; sheet[v0:v0 + hh, u0:u0 + ww, 3] = 255
    return sheet
