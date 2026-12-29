"""Boxes with holes in their paint, into Bedrock files, and back again to be looked at. Shared by bedrock.py."""
import json, math, re, sys
from pathlib import Path
import baryonyx                                    # first: it says which kit is used
import kit
from kit import *
import export as E
HOLE_ = (1, 254, 1); _pack = E.pack
def faces(c):
    a, s, f, cache = c; q = getattr(f, "res", 1)
    if not cache:
        for ax in range(3):
            i, j = [k for k in range(3) if k != ax]; ni, nj = max(1, round(s[i] * q)), max(1, round(s[j] * q)); U, W = np.meshgrid((np.arange(ni) + .5) / ni, (np.arange(nj) + .5) / nj, indexing="ij")
            for sg in (0, 1):
                p = [None] * 3; p[ax] = np.full(U.shape, a[ax] + s[ax] * sg + (-.01 if sg else .01)); p[i] = a[i] + U * s[i]; p[j] = a[j] + W * s[j]; cache[ax, sg] = (i, j, ni, nj, np.asarray(f(*p), float).copy())
    return cache
def draw(im, zb, items, cx, cy, sc, yaw, pitch):
    """as the shared one, and texels without colour are holes"""
    V = rot(pitch, 0, 0) @ rot(0, yaw, 0); L = A(-.4, .8, .5); L /= np.linalg.norm(L); H, W = zb.shape
    for R, t, cubes in items:
        Q = V @ R; T = V @ t
        for c in cubes:
            for (ax, sg), (i, j, ni, nj, tex) in D.faces(c).items():
                n = Q[:, ax] / np.linalg.norm(Q[:, ax]) * (1 if sg else -1)
                if n[2] <= .02: continue
                o = c[0].copy(); o[ax] += c[1][ax] * sg; O = Q @ o + T; a = Q[:, i] * c[1][i] * sc; b = Q[:, j] * c[1][j] * sc; ox, oy = cx + O[0] * sc, cy - O[1] * sc
                a2, b2 = (a[0], -a[1]), (b[0], -b[1]); xs = [ox, ox + a2[0], ox + b2[0], ox + a2[0] + b2[0]]; ys = [oy, oy + a2[1], oy + b2[1], oy + a2[1] + b2[1]]
                x0, x1, y0, y1 = max(0, int(min(xs))), min(W, int(max(xs)) + 2), max(0, int(min(ys))), min(H, int(max(ys)) + 2); E = a2[0] * b2[1] - a2[1] * b2[0]
                if x0 >= x1 or y0 >= y1 or abs(E) < 1e-6: continue
                X, Y = np.meshgrid(np.arange(x0, x1) + .5 - ox, np.arange(y0, y1) + .5 - oy); u = (X * b2[1] - Y * b2[0]) / E; v = (Y * a2[0] - X * a2[1]) / E
                d = O[2] * sc + u * a[2] + v * b[2]; k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1) & (d > zb[y0:y1, x0:x1])
                if not k.any(): continue
                col = tex[(u[k] * ni).astype(int), (v[k] * nj).astype(int)]; ok = ~np.isnan(col[:, 0]); k[k] = ok
                zb[y0:y1, x0:x1][k] = d[k]; l = .6 + .46 * max(0, float(n @ L)); im[y0:y1, x0:x1][k] = np.clip(col[ok] * l, 0, 255)
D.faces = kit.faces = faces; D.draw = draw
E.SIDE = re.compile("$^")
E.faces = lambda c: {k: (*q[:4], np.where(np.isnan(q[4]), A(*HOLE_), q[4])) for k, q in kit.faces(c).items()}
def root(m, n):
    while n[0] == "~": n = m.b[n][0]
    return n
def unseen(m):
    """(box, axis, side) of every face to leave out"""
    out, why = set(), dict(inside=0, hole=0, edge=0); W = {n: m.xf(n, {}) for n in m.b}; solid = {}
    for n, (_, _, cs) in m.b.items():
        for c in cs:
            if not any(np.isnan(q[4]).any() for q in kit.faces(c).values()): solid.setdefault(root(m, n), []).append((c, *W[n]))
    for n, (_, _, cs) in m.b.items():
        R, t = W[n]
        for c in cs:
            cut = any(np.isnan(q[4]).any() for q in kit.faces(c).values())
            for (ax, sg), q in kit.faces(c).items():
                if np.isnan(q[4]).all(): out.add((id(c), ax, sg)); why["hole"] += 1; continue
                if cut and min(c[1][q[0]], c[1][q[1]]) < .3: out.add((id(c), ax, sg)); why["edge"] += 1; continue
                g = [np.linspace(c[0][i] + .02, c[0][i] + c[1][i] - .02, max(3, int(c[1][i] * 1.5))) for i in range(3)]; g[ax] = A(c[0][ax] + c[1][ax] * sg); p = np.stack(np.meshgrid(*g, indexing="ij"), -1).reshape(-1, 3) @ R.T + t; ok = np.zeros(len(p), bool)
                for o, Ro, to in solid.get(root(m, n), []):
                    if o is not c: l = (p - to) @ Ro; ok |= ((l > o[0] + 1e-3) & (l < o[0] + o[1] - 1e-3)).all(1)
                if ok.all(): out.add((id(c), ax, sg)); why["inside"] += 1
    return out, why
def merge(geo):
    """plates and claw joints (`~`) become turned boxes of the bone that carries them. As in the pack's bedrock.py, for turns about any axis when the plate is alone"""
    for g in geo["minecraft:geometry"]:
        by = {b["name"]: b for b in g["bones"]}
        for b in g["bones"]:
            if b["name"][0] != "~": continue
            chain = [b]
            while chain[0]["parent"][0] == "~": chain.insert(0, by[chain[0]["parent"]])
            if len(chain) == 1: turn = {k: b[k] for k in ("pivot", "rotation") if k in b}
            else:
                R, t, a = I, A(0., 0, 0), 0
                for o in chain: p, q = A(*o["pivot"]), o.get("rotation", Z); assert not q[1] and not q[2], b["name"]; Q = rot(-q[0], -q[1], q[2]); t = R @ (p - Q @ p) + t; R = R @ Q; a += q[0]
                p = np.linalg.lstsq(I - R, t, rcond=None)[0]; p[0] = b["pivot"][0]; assert np.abs((I - R) @ p - t).max() < 1e-6, b["name"]; turn = dict(pivot=[E.num(v) for v in p], rotation=[E.num(a), 0, 0])
            by[chain[0]["parent"]].setdefault("cubes", []).extend({"origin": c["origin"], "size": c["size"], **turn, "uv": c["uv"]} for c in b.get("cubes", []))
        g["bones"] = [b for b in g["bones"] if b["name"][0] != "~"]
        for b in g["bones"]:                    # a box with no face left is not seen from anywhere
            if "cubes" in b: b["cubes"] = [c for c in b["cubes"] if c["uv"]]
    return geo
def read(out, name):
    """the files as boxes for our camera, at rest. Mirrors x back"""
    import json
    im = np.asarray(Image.open(f"{out}/qol_{name}.png").convert("RGBA")).astype(float); bs = json.load(open(f"{out}/{name}.geo.json"))["minecraft:geometry"][0]["bones"]; by = {b["name"]: b for b in bs}; ours = lambda q: rot(-q[0], -q[1], q[2]); at_ = lambda p: A(-p[0], p[1], p[2])
    def xf(b):
        R, t = np.eye(3), np.zeros(3)
        while b: p = at_(b["pivot"]); Q = ours(b.get("rotation", Z)); t = Q @ (t - p) + p; R = Q @ R; b = by.get(b.get("parent"))
        return R, t
    items = []
    for b in bs:
        R, t = xf(b)
        for c in b.get("cubes", []):
            s = A(*c["size"]).astype(float); o = c["origin"]; a = A(-o[0] - s[0], o[1], o[2]).astype(float); p = at_(c.get("pivot", (0, 0, 0))); Q = ours(c.get("rotation", Z)); f = {}
            for n, q in c["uv"].items():
                ax, sg, u, ur, v, vr = E.FACE[n]; (x, y), (w, h) = q["uv"], q["uv_size"]; T_ = im[min(y, y + h):max(y, y + h), min(x, x + w):max(x, x + w)]; T_ = T_[::-1] if h < 0 else T_; T_ = T_[:, ::-1] if w < 0 else T_; T_ = np.swapaxes(T_, 0, 1); T_ = T_[::-1] if ur else T_; T_ = T_[:, ::-1] if vr else T_; k = T_[..., :3].copy(); k[T_[..., 3] < 128] = np.nan; i, j = [e for e in range(3) if e != ax]; k = k if i == u else np.swapaxes(k, 0, 1); f[ax, sg] = (i, j, *k.shape[:2], k)
            items.append((R @ Q, R @ (p - Q @ p) + t, [[a, s, None, f]]))
    return items
def one_shape(ms):
    a = ms[0]
    for m in ms[1:]:
        assert list(m.b) == list(a.b)
        for n in a.b: p, q = a.b[n], m.b[n]; assert p[0] == q[0] and np.allclose(p[1], q[1]) and np.allclose(a.rest[n], m.rest[n]) and len(p[2]) == len(q[2]) and all(np.allclose(x[0], y[0]) and np.allclose(x[1], y[1]) for x, y in zip(p[2], q[2])), n
def alike(ts):
    """one paint is finer than the other: the coarse one is written at the size of the fine one"""
    H, W = max(t.shape[0] for t in ts), max(t.shape[1] for t in ts); return [t[(np.arange(H) * t.shape[0] // H)][:, np.arange(W) * t.shape[1] // W] for t in ts]
def shelves(rects):
    """rects: ([texture of each coat], uv, face). Equal ones, also mirrored, share their place, but only if they are equal in every coat"""
    first, same = {}, []; near = lambda t, o: (np.abs(t.astype(int) - o).max(-1) > 3).mean() < .01
    for r in rects:
        seen = first.setdefault(r[0][0].shape, [])
        for o in seen:
            hit = next(((fx, fy) for fx in (0, 1) for fy in (0, 1) if all(near(t[::-1 if fy else 1, ::-1 if fx else 1], u) for t, u in zip(r[0], o[0]))), None)
            if hit: same.append((r, o, hit)); break
        else: seen.append(r)
    order = sorted((r for v in first.values() for r in v), key=lambda r: (-r[0][0].shape[0], -r[0][0].shape[1]))
    for W, H in ((512, 512), (1024, 512), (1024, 1024)):
        x = y = h = 0; pos = []
        for ts, *_ in order:
            b, a = ts[0].shape[:2]
            if x + a > W: x, y, h = 0, y + h, 0
            if y + b > H: break
            pos.append((x, y)); x += a; h = max(h, b)
        else: break
    else: raise SystemExit("does not fit in 1024 x 1024")
    ims = [np.zeros((H, W, 4), "uint8") for _ in rects[0][0]]
    for (ts, uv, f), (x, y) in zip(order, pos):
        b, a = ts[0].shape[:2]; uv[f] = {"uv": [x, y], "uv_size": [a, b]}
        for im, t in zip(ims, ts): im[y:y + b, x:x + a, :3] = t; im[y:y + b, x:x + a, 3] = 255
    for (_, uv, f), o, (fx, fy) in same: q = o[1][o[2]]; (x, y), (a, b) = q["uv"], q["uv_size"]; uv[f] = {"uv": [x + a * fx, y + b * fy], "uv_size": [-a if fx else a, -b if fy else b]}
    for im in ims: im[(im[..., :3] == HOLE_).all(-1)] = 0
    return ims, W, H, len(same)
