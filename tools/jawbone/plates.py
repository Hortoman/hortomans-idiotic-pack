"""High to low for a body of many small plates: bone by bone, faces that lie nearly in one plane are laid onto ONE plate, and their colours, glow and outline are painted on it (a "billboard cloud").
Bones, joints and clips stay as they are, so nothing else has to know. Reads and writes <kind>.geo.json and <kind>.png.
    python3 tools/jawbone/plates.py            all ten bodies out of out/ into out/plates/ (install.py takes them from there)
    python3 tools/jawbone/plates.py jawbone .5  one, with another tolerance (units a face may stand off its plate)"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"; KINDS = ("jawbone", "thighbone", "spare_arm", "legless", "legs")
TOL = {"head": .16, "jaw": .16, "eyeL": 0, "eyeR": 0, "chest": .5, "pelvis": .8, "spine": .7, "neck": .6}; REST = .5; FINE = {"head": 11.0, "jaw": 9.0, "eyeL": 18.0, "eyeR": 18.0, "chest": 5.0}          # how far a face may stand off its plate; 0: this bone stays as it is; FINE: texels a unit, 4 where nothing is said
def rot(r):
    a, b, c = np.radians(r); x, y, z = -a, b, -c; cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx], [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx], [-sy, cy * sx, cy * cx]])
def euler(R): return [round(float(v), 4) for v in np.degrees((-np.arctan2(R[2, 1], R[2, 2]), -np.arcsin(np.clip(R[2, 0], -1, 1)), -np.arctan2(R[1, 0], R[0, 0])))]
def faces(b):
    """corner, side to the right, side down, normal, texels: of every painted face"""
    for c in b.get("cubes", ()):
        (x0, y0, z0), s = c["origin"], c["size"]; x1, y1, z1 = x0 + s[0], y0 + s[1], z0 + s[2]
        P = dict(north=((x0, y1, z0), (x1, y1, z0), (x0, y0, z0)), south=((x1, y1, z1), (x0, y1, z1), (x1, y0, z1)), east=((x0, y1, z1), (x0, y1, z0), (x0, y0, z1)), west=((x1, y1, z0), (x1, y1, z1), (x1, y0, z0)), up=((x0, y1, z1), (x1, y1, z1), (x0, y1, z0)), down=((x0, y0, z0), (x1, y0, z0), (x0, y0, z1))); N = dict(north=(0, 0, -1), south=(0, 0, 1), up=(0, 1, 0), down=(0, -1, 0), east=(-1, 0, 0), west=(1, 0, 0))
        R = rot(c.get("rotation") or (0, 0, 0)); p = np.array(c.get("pivot") or b.get("pivot") or (0, 0, 0), float)
        for k, f in c["uv"].items():
            if not f.get("uv_size", (1, 1))[0] * f.get("uv_size", (1, 1))[1]: continue
            o, r, d = (R @ (np.array(q, float) - p) + p for q in P[k]); yield o, r - o, d - o, R @ np.array(N[k], float), (*f["uv"], *f.get("uv_size", (1, 1)))
def frame(n, F):
    """axes on the plate: the long way of what lies on it, so the rectangle is small"""
    Q = np.concatenate([[o, o + r, o + d, o + r + d] for o, r, d, *_ in F]); u = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); best = None
    for t in np.radians(np.arange(0, 90, 5)):
        a, b = u * np.cos(t) + v * np.sin(t), -u * np.sin(t) + v * np.cos(t); A, B = Q @ a, Q @ b; s = np.ptp(A) * np.ptp(B)
        if best is None or s < best[0]: best = (s, a, b, A.min(), A.max(), B.min(), B.max())
    return best
def lay(F, tol):
    """F in groups, each near one plane: the plane that takes the most area first, as long as the rectangle is not mostly air"""
    N = np.array([f[3] for f in F]); N /= np.linalg.norm(N, axis=1)[:, None]; C = np.array([[o, o + r, o + d, o + r + d] for o, r, d, *_ in F]); M = C.mean(1); A = np.array([np.linalg.norm(np.cross(r, d)) for _, r, d, *_ in F]); left = np.ones(len(F), bool); G = []
    while left.any():
        best = (0, None); I = np.flatnonzero(left); seeds = I[np.argsort(-A[I])][:90]
        for i in seeds:
            n, m = N[i], M[i]
            for _ in range(3):
                off = np.abs((C[I] - m) @ n).max(1); near = (off <= tol) & (N[I] @ n > .5); J = I[near]
                if not len(J): break
                w = A[J]; n = (N[J] * w[:, None]).sum(0); n /= np.linalg.norm(n); m = (M[J] * w[:, None]).sum(0) / w.sum()
            if not len(J): J = np.array([i]); n, m = N[i], M[i]
            k = (A[J] * (N[J] @ n)).sum(); 
            if k > best[0]: best = (k, J, n, m)
        _, J, n, m = best; G.append((J, n, m)); left[J] = False
    return G
def bake(src, dst, kind, tol=None):
    geo = json.loads((src / f"{kind}.geo.json").read_text()); g = geo["minecraft:geometry"][0]; im = np.asarray(Image.open(src / f"{kind}.png").convert("RGBA")); de = g["description"]; kx, ky = im.shape[1] / de["texture_width"], im.shape[0] / de["texture_height"]; plates, n0 = [], 0
    for b in g["bones"]:
        F = list(faces(b)); n0 += len(F); t = (.1 if kind == "legs" and b["name"][:3] == "eye" else TOL.get(b["name"], REST)) * (tol / .55 if tol else 1); 
        if not F: continue
        DENSE = 7.0 if kind == "legs" and b["name"][:3] == "eye" else FINE.get(b["name"], 4.0)
        for J, n, m in (lay(F, t) if t else [(np.array([i]), f[3], f[0]) for i, f in enumerate(F)]):
            L = [F[j] for j in J]; _, u, v, a0, a1, b0, b1 = frame(n, L); pad = 0 if len(L) == 1 else .12; a0 -= pad; a1 += pad; b0 -= pad; b1 += pad
            W, H = max(1, int(np.ceil((a1 - a0) * DENSE))), max(1, int(np.ceil((b1 - b0) * DENSE))); X, Y = np.meshgrid((np.arange(W) + .5) / W * (a1 - a0) + a0, (np.arange(H) + .5) / H * (b1 - b0) + b0); pic = np.zeros((H, W, 4), np.uint8); z = np.full((H, W), -1e9); e = (.15 if b["name"] in ("head", "jaw") else .5) / DENSE
            for o, r, d, _, (U, V, w, h) in L:
                ru, rv, du, dv = r @ u, r @ v, d @ u, d @ v; E = ru * dv - rv * du
                if abs(E) < 1e-6: continue
                x, y = X - o @ u, Y - o @ v; s, q = (x * dv - y * du) / E, (y * ru - x * rv) / E; es, eq = min(.5, e / max(1e-6, np.hypot(ru, rv))), min(.5, e / max(1e-6, np.hypot(du, dv))); k = (s > -es) & (s < 1 + es) & (q > -eq) & (q < 1 + eq)          # half a texel over its edge, so that no slit opens between two plates
                if not k.any(): continue
                over = np.maximum(np.maximum(-s, s - 1), np.maximum(-q, q - 1)).clip(0) * 4; zz = (o @ n) + s * (r @ n) + q * (d @ n) - over; s_, q_ = s.clip(0, .9999), q.clip(0, .9999); c = im[np.clip((V + q_ * h) * ky, 0, im.shape[0] - 1).astype(int), np.clip((U + s_ * w) * kx, 0, im.shape[1] - 1).astype(int)]; k &= (zz > z) & (c[..., 3] > 0); pic[k] = c[k]; z[k] = zz[k]
            ys, xs = np.flatnonzero(pic[..., 3].any(1)), np.flatnonzero(pic[..., 3].any(0))
            if not len(ys): continue
            y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1; pic = pic[y0:y1, x0:x1]; ax, bx = a0 + x0 / W * (a1 - a0), a0 + x1 / W * (a1 - a0); ay, by = b0 + y0 / H * (b1 - b0), b0 + y1 / H * (b1 - b0)
            plates.append((b["name"], u, v, n, u * (ax + bx) / 2 + v * (ay + by) / 2 + n * (m @ n), bx - ax, by - ay, pic))
    # the sheet: shelves, the tall ones first
    wide = 512; order = sorted(range(len(plates)), key=lambda i: -plates[i][7].shape[0]); at, x, y, row = {}, 0, 0, 0
    flip = {}
    for i in order:
        h, w = plates[i][7].shape[:2]
        if w > wide: raise SystemExit(f"{kind}: a plate wider than the sheet")
        if x + w > wide: x, y, row = 0, y + row, 0
        at[i] = (x, y); x += w; row = max(row, h)
    tall = -(-(y + row) // 16) * 16; S = np.zeros((tall, wide, 4), np.uint8); cubes = {}
    for i, (bone, u, v, n, c, w, h, pic) in enumerate(plates):
        X, Y = at[i]; S[Y:Y + pic.shape[0], X:X + pic.shape[1]] = pic; U = u; 
        if np.cross(u, v) @ n < 0: U = -u; S[Y:Y + pic.shape[0], X:X + pic.shape[1]] = pic[:, ::-1]
        R = np.stack([U, -v, -n], 1); q = [round(float(a), 4) for a in c]; cubes.setdefault(bone, []).append({"origin": [round(q[0] - w / 2, 4), round(q[1] - h / 2, 4), q[2]], "size": [round(float(w), 4), round(float(h), 4), 0], "pivot": q, "rotation": euler(R), "uv": {"north": {"uv": [X, Y], "uv_size": [pic.shape[1], pic.shape[0]]}}})
    for b in g["bones"]: b.pop("cubes", None); b.update({"cubes": cubes[b["name"]]} if b["name"] in cubes else {})
    de.update(texture_width=wide, texture_height=tall); dst.mkdir(parents=True, exist_ok=True); (dst / f"{kind}.geo.json").write_text(json.dumps(geo, separators=(",", ":"))); Image.fromarray(S).save(dst / f"{kind}.png", optimize=True)
    print(f"{dst.parent.name}/{kind}: {n0} faces -> {len(plates)}, sheet {im.shape[1]}x{im.shape[0]} -> {wide}x{tall}, filled {(S[..., 3] > 0).mean():.0%}", flush=True); return n0, len(plates)
if __name__ == "__main__":
    a = sys.argv[1:]; tol = float(a[1]) if len(a) > 1 else None
    for hot in (0, 1):
        for i, k in enumerate(KINDS):
            if a and a[0] != k: continue
            bake(OUT / "marrow" / k if hot else OUT / ("" if i == 0 else k), OUT / "plates" / ("marrow" if hot else "evil"), k, tol)
