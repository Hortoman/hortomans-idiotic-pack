"""Draws mobs from the pack's own files (model, texture, animation) into a picture with depth, so they can stand in a scene of blocks (diorama_view.py)."""
import glob, json, os
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation as Rot
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); RP = os.path.join(ROOT, "QoL_RP")
turn = lambda r: Rot.from_euler("xyz", (-r[0], r[1], -r[2]), degrees=True).as_matrix()          # in the axes of the file: X first, then Y, then Z (tools/ik/bedrock.py)
GEO, ANIM = {}, {}; ADDED = False          # ADDED: a move is added to the turn a bone has at rest, channel by channel, as Mojang's Animations page says; the older pictures multiply the two
def geometry(name):
    if not GEO:
        for f in glob.glob(RP + "/models/**/*.json", recursive=True):
            for g in json.load(open(f)).get("minecraft:geometry", ()): GEO[g["description"]["identifier"]] = g
    return GEO[name]
def client(mob): return json.load(open(f"{RP}/entity/{mob}.entity.json"))["minecraft:client_entity"]["description"]
def number(v, t, rest):
    if v is None: return np.array(rest, float)
    if isinstance(v, (int, float)): return np.full(3, float(v))
    if isinstance(v, list): return np.array(v, float)
    k = sorted((float(a), w["post"] if isinstance(w, dict) and "post" in w else w["pre"] if isinstance(w, dict) else w) for a, w in v.items()); return np.array([np.interp(t, [a for a, _ in k], [(w if isinstance(w, list) else [w] * 3)[i] for _, w in k]) for i in range(3)])
def bake(mob, parts, extra=None):
    """still values of several animations added up: parts [(name, second, weight)], extra {bone: [rx, ry, rz] or {"rotation", "position"}} -> {bone: {rotation, position, scale}}"""
    if not ANIM: [ANIM.update(json.load(open(f)).get("animations", {})) for f in glob.glob(RP + "/animations/*.json")]
    an = ANIM; c = client(mob); out = {}
    for n, t, *w in parts:
        w = w[0] if w else 1; a = an[c["animations"][n]]
        for b, ch in a.get("bones", {}).items():
            o = out.setdefault(b, {"rotation": np.zeros(3), "position": np.zeros(3), "scale": np.ones(3)}); o["rotation"] += number(ch.get("rotation"), t, (0, 0, 0)) * w; o["position"] += number(ch.get("position"), t, (0, 0, 0)) * w; o["scale"] *= 1 + (number(ch.get("scale"), t, (1, 1, 1)) - 1) * w
    for b, v in (extra or {}).items():
        o = out.setdefault(b, {"rotation": np.zeros(3), "position": np.zeros(3), "scale": np.ones(3)}); v = v if isinstance(v, dict) else {"rotation": v}
        for k, x in v.items(): o[k] = o[k] + np.array(x, float) if k != "scale" else o[k] * np.array(x, float)
    return {b: {k: [round(float(x), 2) for x in v] for k, v in o.items() if (k == "scale" and abs(v - 1).max() > .005) or (k != "scale" and abs(v).max() > .02)} for b, o in out.items()}
def faces(mob, coat, pose):
    """[(corners 4x3 in pixels of the model, texture patch)] of a posed mob; coat = its number among geometry and texture"""
    c = client(mob); pick = lambda d: d[(list(d) if "legless" in d else sorted(d))[min(coat, len(d) - 1)]] if len(d) > 1 else next(iter(d.values())); suit = "suit" in c["geometry"]; g = geometry(c["geometry"]["suit"] if suit else pick(c["geometry"])); path = f"{RP}/{c['textures']['suit'] if suit else pick(c['textures'])}"; im = Image.open(path + (".png" if os.path.exists(path + ".png") else ".tga")).convert("RGBA"); k = im.width / g["description"].get("texture_width", im.width); im = np.asarray(im); W, out = {}, []
    up = {b["name"]: b.get("parent") for b in g["bones"]}; deep = lambda n: 0 if n is None else 1 + deep(up.get(n))
    for b in sorted(g["bones"], key=lambda b: deep(b["name"])):          # a parent may stand after its child
        p = pose.get(b["name"], {}); c0 = np.array(b.get("pivot", (0, 0, 0)), float); r0 = turn(b.get("rotation", (0, 0, 0))); M = turn(np.add(p.get("rotation", (0, 0, 0)), b["rotation"])) if ADDED and b.get("rotation") else turn(p.get("rotation", (0, 0, 0))) @ r0 if any(b.get("rotation", ())) else turn(p.get("rotation", (0, 0, 0))); M = M @ np.diag(p.get("scale", (1, 1, 1))); Rp, tp = W[b["parent"]] if b.get("parent") else (np.eye(3), np.zeros(3)); Rb = Rp @ M; W[b["name"]] = (Rb, Rp @ (c0 + np.array(p.get("position", (0, 0, 0)), float) * (1, 1, 1)) + tp - Rb @ c0); R, t = W[b["name"]]
        for q in b.get("cubes", ()):
            o, s = np.array(q["origin"], float), np.array(q["size"], float); f = q.get("inflate", 0); lo, hi = o - f, o + s + f; cr = turn(q["rotation"]) if any(q.get("rotation", ())) else None; pv = np.array(q.get("pivot", b.get("pivot", (0, 0, 0))), float); w, h, d = np.floor(s); x0, y0, z0 = lo; x1, y1, z1 = hi
            F = {"north": [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)], "south": [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], "east": [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)], "west": [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)], "up": [(x1, y1, z1), (x0, y1, z1), (x0, y1, z0), (x1, y1, z0)], "down": [(x1, y0, z0), (x0, y0, z0), (x0, y0, z1), (x1, y0, z1)]}
            uv = q.get("uv", (0, 0))
            if isinstance(uv, dict): U = {n: (*v["uv"], *v.get("uv_size", (1, 1))) for n, v in uv.items()}
            else: u, v = uv; U = {"east": (u, v + d, d, h), "north": (u + d, v + d, w, h), "west": (u + d + w, v + d, d, h), "south": (u + 2 * d + w, v + d, w, h), "up": (u + d, v, w, d), "down": (u + d + w, v, w, d)}
            for n, (u, v, a, e) in U.items():
                if a == 0 or e == 0: continue
                P = np.array(F[n], float); P = (cr @ (P - pv).T).T + pv if cr is not None else P; P = (R @ P.T).T + t; ua, ub = sorted((u, u + a)); va, vb = sorted((v, v + e)); T = im[int(round(va * k)):max(int(round(va * k)) + 1, int(round(vb * k))), int(round(ua * k)):max(int(round(ua * k)) + 1, int(round(ub * k)))]
                if a < 0: T = T[:, ::-1]
                if e < 0: T = T[::-1]
                if T.size: out.append((P, T))
    return out
def put(img, depth, fs, place, yaw, scale, cam, sun=(.4, .8, .3), light=.55):
    """img h x w x 3 float, depth h x w distances from the eye. place in blocks, yaw as in the game (0 looks to +z). cam = (eye, forward, right, up, tan of half the width)"""
    eye, f, r, u, k = cam; h, w = depth.shape; a = np.radians(yaw); c, s = np.cos(a), np.sin(a); S = np.array(sun) / np.linalg.norm(sun)
    for P, T in fs:
        Q = P * (-1, 1, -1) / 16 * scale; Q = np.stack([c * Q[:, 0] - s * Q[:, 2], Q[:, 1], s * Q[:, 0] + c * Q[:, 2]], 1) + place; N = np.cross(Q[1] - Q[0], Q[3] - Q[0]); n = np.linalg.norm(N)
        if n < 1e-9: continue
        N /= n; D = Q - eye; z = D @ f
        if z.min() < .05: continue
        if N @ D[0] > 0: N = -N
        X, Y = (D @ r / z / k + 1) / 2 * w, (1 - D @ u / z / (k * h / w)) / 2 * h; x0, x1, y0, y1 = max(0, int(X.min())), min(w, int(X.max()) + 2), max(0, int(Y.min())), min(h, int(Y.max()) + 2)
        if x0 >= x1 or y0 >= y1: continue
        px, py = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); shade = light + (1 - light) * 1.15 * max(0, N @ S) + .12 * N[1]
        for (i, j, m), (ta, tb, tc) in (((0, 1, 2), ((0, 0), (1, 0), (1, 1))), ((0, 2, 3), ((0, 0), (1, 1), (0, 1)))):
            det = (Y[j] - Y[m]) * (X[i] - X[m]) + (X[m] - X[j]) * (Y[i] - Y[m])
            if abs(det) < 1e-9: continue
            A = ((Y[j] - Y[m]) * (px - X[m]) + (X[m] - X[j]) * (py - Y[m])) / det; B = ((Y[m] - Y[i]) * (px - X[m]) + (X[i] - X[m]) * (py - Y[m])) / det; C = 1 - A - B; ins = (A >= -1e-4) & (B >= -1e-4) & (C >= -1e-4)
            if not ins.any(): continue
            iz = A / z[i] + B / z[j] + C / z[m]; zz = 1 / iz; U = (A * ta[0] / z[i] + B * tb[0] / z[j] + C * tc[0] / z[m]) * zz; V = (A * ta[1] / z[i] + B * tb[1] / z[j] + C * tc[1] / z[m]) * zz; t = T[np.clip((V * T.shape[0]).astype(int), 0, T.shape[0] - 1), np.clip((U * T.shape[1]).astype(int), 0, T.shape[1] - 1)]
            ray = zz * np.sqrt(1 + ((px / w * 2 - 1) * k) ** 2 + ((1 - py / h * 2) * k * h / w) ** 2); d = depth[y0:y1, x0:x1]; m2 = ins & (ray < d) & (t[..., 3] > 127); d[m2] = ray[m2]; img[y0:y1, x0:x1][m2] = t[..., :3][m2] * shade
def camera(eye, look, fov): f = np.array(look, float) - eye; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); return np.array(eye, float), f, r, np.cross(r, f), np.tan(np.radians(fov / 2))
