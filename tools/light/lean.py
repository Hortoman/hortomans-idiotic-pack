"""Makes a finished animal lighter from its own files (model, coats, moves), however it was made. Nothing in the pack is written over: the result goes to a folder.
    python3 tools/light/lean.py look_baryonyx_concept --faces 1200 --out DIR            at most so many faces
    python3 tools/light/lean.py solifuge --out DIR                                      only packs the sheet: not one texel seen changes
    options: --fold            bones that no clip and no --keep names, and that hold no locator, go into their parent; their boxes stay where they are. A bone that a script, a look-at
                              or part_visibility names must be given in --keep
             --density head=4,=2    texels a unit at most, by the beginning of a bone's name, first match counts; nothing before the = is all the rest. Faces with holes keep theirs: their edge is the outline
             --care head,jaw=3      what is seen of these counts so many times when faces are taken
             --hold jaw,mouth       bones that lose only faces nobody ever sees
             --nest            paint that no pose shows gives its place on the sheet to other pieces: what shows keeps each texel. Not for an animal that also stands in poses its clips do not have
             --keep a,b             bones that stay whatever happens
Faces. A face is worth what one would notice without it: at each pixel where it is in front, how far the colour of what stands behind it is from the first picture, and a lot more
where there is only sky. The cheapest go first, a tenth at a time, then all are weighed again, over every clip and from all around. That takes the edges of plates and the insides of
joints, which `unseen.py` must leave because they can be seen. A face seen from behind is lit as a face that looks away: the game may be kinder. Needs numpy and pillow."""
import argparse, json, os, re, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); from unseen import faces, pose, rot, sides
RP = Path(__file__).resolve().parents[2] / "QoL_RP"; WORK, SIDE, PICTURES, SKY = int(os.environ.get("WORK", 4)), 230, 160, 300.      # processes; pixels of a trial picture; how many; what a hole to the sky is worth in steps of colour
def load(p):
    t = Path(p).read_text(encoding="utf-8-sig")
    try: return json.loads(t)
    except ValueError: return json.loads(re.sub(r"(?m)^\s*//.*$", "", t))
# ---- reading and drawing
def plain(g, s=1.):
    """a box with one corner of paint gets a rectangle for each face, in texels of the picture; swelling goes into the size"""
    g = json.loads(json.dumps(g))
    for b in g["bones"]:
        for c in b.get("cubes", []):
            u = c.get("uv", [0, 0]); x, y, z = (int(np.floor(v)) for v in c["size"])
            if isinstance(u, list): o, v = u; c["uv"] = {k: {"uv": list(a), "uv_size": list(q)} for k, a, q in (("east", (o, v + z), (z, y)), ("north", (o + z, v + z), (x, y)), ("west", (o + z + x, v + z), (z, y)), ("south", (o + 2 * z + x, v + z), (x, y)), ("up", (o + z, v), (x, z)), ("down", (o + z + x, v), (x, z)))}
            if any(c.get("rotation", [0])) and "pivot" not in c: c["pivot"] = [a + q / 2 for a, q in zip(c["origin"], c["size"])]
            i = c.pop("inflate", 0)
            if i: c["origin"] = [a - i for a in c["origin"]]; c["size"] = [a + 2 * i for a in c["size"]]
            c["uv"] = {k: {"uv": [a * s for a in q["uv"]], "uv_size": [a * s for a in q["uv_size"]]} for k, q in c["uv"].items() if q["uv_size"][0] * q["uv_size"][1]}
    return g
def animal(geo, coats, clips=()):
    ims = [np.asarray(Image.open(p).convert("RGBA")) for p in coats]; g = load(geo)["minecraft:geometry"][0]; return {"g": plain(g, ims[0].shape[1] / g["description"]["texture_width"]), "ims": ims, "clips": {k.rsplit(".", 1)[1]: v for p in clips for k, v in load(p)["animations"].items()}}
def fixed(clip):
    """formulas that need the game stand still"""
    num = lambda v: [x if isinstance(x, (int, float)) else 0. for x in v] if isinstance(v, list) else ({k: num(x) for k, x in v.items()} if isinstance(v, dict) else v if isinstance(v, (int, float)) else 0.); return {**clip, "bones": {b: {k: num(x) for k, x in c.items()} for b, c in clip.get("bones", {}).items()}}
def posed(a, clip=None, t=0.):
    """corner, right, down of every face, and its rectangle on the sheet"""
    if "F" not in a: a["F"] = faces(a["g"], a["ims"][0][..., 3]); a["U"] = np.array([(*q["uv"], *q["uv_size"]) for b in a["g"]["bones"] for c in b.get("cubes", []) for q in c["uv"].values()], float)
    c = a["clips"].get(clip, {}) if isinstance(clip, str) else clip or {}; T = pose(a["g"], fixed(c), t); return np.array([T[f[0]][0] @ f[3] + T[f[0]][1] for f in a["F"]]), np.array([T[f[0]][0] @ f[4] for f in a["F"]]), np.array([T[f[0]][0] @ f[5] for f in a["F"]]), a["U"]
def raster(P, V, px, box, mid, im):
    """at every pixel the nearest face and the one behind it: their numbers, texels and depths"""
    A, R, D = (q @ V.T * px for q in P[:3]); U = P[3]; W, H = box; m = V @ np.asarray(mid) * px; X0, Y0 = A[:, 0] + W / 2 - m[0], H / 2 + m[1] - A[:, 1]; zb = np.full((2, H, W), -1e9, np.float32); who = np.full((2, H, W), -1, np.int32); tx = np.zeros((2, H, W, 2), np.int32); al = im[..., 3] > 127; h_, w_ = al.shape
    for n in range(len(A)):
        rx, ry, dx, dy = R[n, 0], -R[n, 1], D[n, 0], -D[n, 1]; E = rx * dy - ry * dx
        if abs(E) < .01: continue
        x, y = X0[n], Y0[n]; xs, ys = (x, x + rx, x + dx, x + rx + dx), (y, y + ry, y + dy, y + ry + dy); x0, x1, y0, y1 = max(0, int(min(xs))), min(W, int(max(xs)) + 2), max(0, int(min(ys))), min(H, int(max(ys)) + 2)
        if x0 >= x1 or y0 >= y1: continue
        X, Y = np.arange(x0, x1)[None, :] + .5 - x, np.arange(y0, y1)[:, None] + .5 - y; u, v = (X * dy - Y * dx) / E, (Y * rx - X * ry) / E; k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
        if not k.any(): continue
        q = U[n]; i, j = np.clip(np.floor(q[0] + u * q[2]).astype(int), 0, w_ - 1), np.clip(np.floor(q[1] + v * q[3]).astype(int), 0, h_ - 1); k &= al[j, i]; z = A[n, 2] + u * R[n, 2] + v * D[n, 2]; s = (slice(y0, y1), slice(x0, x1)); f = k & (z > zb[0][s])
        for L in (zb, who, tx): L[1][s][f] = L[0][s][f]
        b = k & ~f & (z > zb[1][s])
        for l, w in ((0, f), (1, b)): zb[l][s][w] = z[w]; who[l][s][w] = n; tx[l][s][w] = np.stack([j[w], i[w]], 1)
    return who, tx, zb
def light(P, V, kind=False):
    """how bright each face is. kind: a face seen from behind is lit as if it looked at us"""
    N = np.cross(P[1], P[2]) @ V.T; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; N = N if not kind else np.where(N[:, 2:] < 0, -N, N); L = np.array([-.4, .8, .5]); return .6 + .46 * np.maximum(0, N @ (L / np.linalg.norm(L)))
def colour(who, tx, im, sh, sky=(150, 175, 190)):
    o = np.empty((*who.shape, 3), np.float32); o[:] = sky; k = who >= 0; o[k] = np.clip(im[tx[k][:, 0], tx[k][:, 1], :3] * sh[who[k]][:, None], 0, 255); return o
def middle(P): c = np.concatenate([P[0] + x * P[1] + y * P[2] for x in (0, 1) for y in (0, 1)]); return (c.min(0) + c.max(0)) / 2, float(np.linalg.norm(np.ptp(c, 0)))
def moments(clips, n):
    c = [v for v in clips.values() if v.get("bones")] or [{}]; return [(c[i % len(c)], c[i % len(c)].get("animation_length", 1) * ((i * .382) % 1)) for i in range(n)]
# ---- faces
def _look(job):
    a, todo, tmp, care = job; n = len(a["U"]) if "U" in a else sum(len(c["uv"]) for b in a["g"]["bones"] for c in b.get("cubes", [])); total, worst = np.zeros(n), np.zeros(n); S = list(sides())
    for i, (clip, t) in todo:
        P = posed(a, clip, t); f = f"{tmp}/{i}.npz"; V = S[i * 11 % 48]; new = not os.path.exists(f)
        if new: mid, size = middle(P)
        else: q = np.load(f); mid, size, first = q["mid"], float(q["size"]), q["first"].astype(np.float32)
        who, tx, zb = raster(P, V, SIDE / size, (SIDE, SIDE), mid, a["ims"][0]); sh = light(P, V); now = colour(who[0], tx[0], a["ims"][0], sh); first = now if new else first
        if new: np.savez(f, mid=mid, size=size, first=now.astype(np.uint8), on=who[0] >= 0)
        then = colour(who[1], tx[1], a["ims"][0], sh); on = who[0] >= 0; d = np.abs(then - first).mean(2) - np.abs(now - first).mean(2) + 3. * (zb[0] - zb[1] > SIDE / size); d = np.where(who[1] < 0, SKY, d); w = np.bincount(who[0][on], d[on], n) * care / max(on.sum(), 1); total += np.maximum(w, 0); worst = np.maximum(worst, w)
    return total, worst
def drop(a, gone):
    k = 0
    for b in a["g"]["bones"]:
        cs = []
        for c in b.get("cubes", []):
            uv = {}
            for f, q in c["uv"].items():
                if k not in gone: uv[f] = q
                k += 1
            if uv: cs.append({**c, "uv": uv})
        b.pop("cubes", None)
        if cs: b["cubes"] = cs
    a.pop("F", 0); a.pop("U", 0)
def spare(a, most, care=(), times=3., say=print, hold=(), free=False):
    """free: only the faces whose loss changes nothing, however many that is"""
    M = list(enumerate(moments(a["clips"], PICTURES)))
    with tempfile.TemporaryDirectory() as tmp, ProcessPoolExecutor(WORK) as pool:
        while True:
            names = [b["name"].lower() for b in a["g"]["bones"] for c in b.get("cubes", []) for _ in c["uv"]]; n = len(names)
            if n <= most: return a
            w = np.array([times if care and x.startswith(care) else 1. for x in names]); q = list(pool.map(_look, [(a, M[k::WORK], tmp, w) for k in range(WORK)])); total, worst = sum(t for t, _ in q), np.max([v for _, v in q], 0); score = total / len(M) + worst / 6; hold = hold or (); score[[bool(hold) and x.startswith(hold) and s > 0 for x, s in zip(names, score)]] = np.inf; first = np.flatnonzero(score == 0) if free else np.argsort(score, kind="stable")[:min(n - most, max(1, n // 12))]
            if not len(first): return a
            drop(a, set(first.tolist())); say(f"  {n} -> {n - len(first)} faces, the dearest of these cost {score[first[-1]]:.3f}", flush=True)
# ---- paint that never shows
def _shown(job):
    a, part, n, side = job; S = list(sides()); H = np.zeros(a["ims"][0].shape[:2], bool); g0 = a["g"]
    for i, (clip, t) in list(enumerate(moments(a["clips"], n)))[part::WORK]:
        r = np.random.default_rng(i); a["g"] = g0 if i % 3 == 0 else {**g0, "bones": [{**b, "rotation": (np.array(b.get("rotation", [0, 0, 0]), float) + r.uniform(-5, 5, 3)).tolist()} for b in g0["bones"]]}        # between two moves the joints pass where no clip goes
        P = posed(a, clip, t); mid, size = middle(P); who, tx, _ = raster(P, S[i * 11 % 48], side / size, (side, side), mid, a["ims"][0]); k = who[0] >= 0; H[tx[0][k][:, 0], tx[0][k][:, 1]] = True
    return H
def nest(a, n=360, side=760, margin=3):
    """paint that no pose shows (the middle of a disc of which only the rim looks out) gives its place on the sheet to other tiles. What shows keeps each texel; holes count as shown"""
    pack(a)
    with ProcessPoolExecutor(WORK) as pool: H = np.any(list(pool.map(_shown, [(a, k, n, side) for k in range(WORK)])), 0)
    a.pop("F", 0); a.pop("U", 0); on = a["ims"][0][..., 3] > 127; tiles = {}
    for b in a["g"]["bones"]:
        for c in b.get("cubes", []):
            for q in c["uv"].values(): (x, y), (w, h) = q["uv"], q["uv_size"]; tiles.setdefault(tuple(int(round(v)) for v in (min(x, x + w), min(y, y + h), abs(w), abs(h))), []).append(q)
    T = []
    for (x, y, w, h), uses in tiles.items():                                                        # the margin stays inside the tile: its neighbour on the sheet is not its neighbour on the body
        m = np.pad(H[y:y + h, x:x + w], margin); m = np.any([np.roll(m, (j, i), (0, 1)) for i in range(-margin, margin + 1) for j in range(-margin, margin + 1)], 0)[margin:margin + h, margin:margin + w] | ~on[y:y + h, x:x + w]; T.append((m, (x, y, w, h), uses))
    T.sort(key=lambda t: (-t[0].sum(), -t[0].size)); best = None
    for W in (256, 512, 1024):
        if max(t[1][2] for t in T) > W or sum(t[0].sum() for t in T) > W * 1024: continue
        full = np.zeros((1024, W), np.float32); at = []; F = np.fft.rfft2(full)
        for m, (_, _, w, h), _ in T:
            if m.sum() == 0: at.append((0, 0)); continue
            M = np.zeros_like(full); M[:h, :w] = m; free = np.fft.irfft2(F * np.conj(np.fft.rfft2(M)), full.shape)[:1025 - h, :W + 1 - w] < .5
            if not free.any(): at = None; break
            y, x = np.unravel_index(free.argmax(), free.shape); at.append((int(x), int(y))); full[y:y + h, x:x + w] += m; F = np.fft.rfft2(full)
        if at and (best is None or W * max(y + t[1][3] for t, (_, y) in zip(T, at)) < best[0]): best = (W * (H_ := max(y + t[1][3] for t, (_, y) in zip(T, at))), W, H_, at)
    if not best: return a
    _, W, high, at = best; deep = np.concatenate(a["ims"], 2); new = np.zeros((high, W, deep.shape[2]), np.uint8)
    for care in (False, True):                                                                      # first whole tiles, so that what is left over still looks like skin; then what shows
        for (m, (x, y, w, h), uses), (X, Y) in zip(T, at):
            k = m if care else np.ones_like(m); new[Y:Y + h, X:X + w][k] = deep[y:y + h, x:x + w][k]
    for (m, (x, y, w, h), uses), (X, Y) in zip(T, at):
        for q in uses: q["uv"] = [q["uv"][0] - x + X, q["uv"][1] - y + Y]
    a["ims"] = [new[..., i:i + 4] for i in range(0, new.shape[2], 4)]; a["g"]["description"].update(texture_width=W, texture_height=high); return a
# ---- bones
def fold(a, keep=()):
    """takes out the bones nobody names; their boxes hang from the parent with the turn they had"""
    named = {b for c in a["clips"].values() for b in c.get("bones", {})} | {b["name"] for b in a["g"]["bones"] if b.get("locators")} | set(keep); B = {b["name"]: b for b in a["g"]["bones"]}; T = pose(a["g"], {}, 0); home = {}
    def to(n): return n if n in named or not B[n].get("parent") else to(B[n]["parent"])
    out = []
    for b in a["g"]["bones"]:
        n = b["name"]; h = to(n)
        if n == h: out.append(b); b["cubes"] = b.get("cubes", []); home[n] = b; b["parent"] = to(b["parent"]) if b.get("parent") else None; continue
        R, t = T[n]; Rh, th = T[h]; Q = Rh.T @ R; s = Rh.T @ (t - th)                              # from the space of the bone to that of its new home
        for c in b.get("cubes", []):
            K = rot(*c.get("rotation", [0, 0, 0])); p = np.array(c.get("pivot", [0, 0, 0]), float); W = Q @ K; mid = np.array(c["origin"], float) + np.array(c["size"], float) / 2; at = Q @ (K @ (mid - p) + p) + s; e = angles(W); home[h]["cubes"].append({**c, "origin": [round(float(x), 4) for x in at - np.array(c["size"]) / 2], "pivot": [round(float(x), 4) for x in at], "rotation": e})
    for b in out:
        b["cubes"] or b.pop("cubes"); b.get("parent") or b.pop("parent", 0)
    P = {}                                                                                          # a kept bone below a turned one that went would lose that turn
    for b in out:
        n = b["name"]; par = b.get("parent")
        if par and B[n] is b and np.abs(pose({"bones": out}, {}, 0)[n][0] - T[n][0]).max() > 1e-6: raise SystemExit(f"{n} hangs from a turned bone that nobody names: --keep it")
    a["g"]["bones"] = out; a.pop("F", 0); a.pop("U", 0); return a
def angles(M):
    """the turn as the file writes it (see rot in unseen.py): Z Y X"""
    y = np.arcsin(np.clip(-M[2, 0], -1, 1)); x, z = (np.arctan2(M[2, 1], M[2, 2]), np.arctan2(M[1, 0], M[0, 0])) if abs(M[2, 0]) < .99999 else (np.arctan2(-M[1, 2], M[1, 1]), 0.); return [round(float(np.degrees(v)), 4) for v in (-x, y, -z)]
# ---- shadow
def shade(a, much=.55, reach=9., rays=48):
    """paints soft shadow where other parts of the same body stand close, as light from a wide sky would leave it. A part is shaded by itself and by what it hangs from, never by what
    hangs from it, so no shadow stays behind when a limb moves. The rays are the same left and right: twins still share their paint"""
    i = np.arange(rays // 2) + .5; y = 1 - 2 * i / (rays // 2); t = np.pi * (1 + 5 ** .5) * i; q = np.sqrt(1 - y * y); S = np.stack([q * np.cos(t), y, q * np.sin(t)], 1); S = np.concatenate([S, S * [-1, 1, 1]]); g = a["g"]; T = pose(g, {}, 0); up = {b["name"]: b.get("parent") for b in g["bones"]}; boxes, F = {}, faces(g, a["ims"][0][..., 3])
    for b in g["bones"]:
        for c in b.get("cubes", []):
            if min(abs(q["uv_size"][0] * q["uv_size"][1]) for q in c["uv"].values()) == 0 or any((~_cut(a, q)).mean() > .45 for q in c["uv"].values()): continue        # bristles throw none
            p = np.array(c.get("pivot", [0, 0, 0]), float); K = rot(*c.get("rotation", [0, 0, 0])); s = np.array(c["size"], float); m = K @ (np.array(c["origin"], float) + s / 2 - p) + p; R, o = T[b["name"]]; boxes.setdefault(b["name"], []).append((R @ m + o, R @ K, s / 2))
    ims = [im.astype(np.float32) for im in a["ims"]]; uv = [q for b in g["bones"] for c in b.get("cubes", []) for q in c["uv"].values()]; where = {}
    for f, q in zip(F, uv): where.setdefault(f[0], []).append((f, q))
    for n, todo in where.items():
        near, k = [], n
        while k: near += boxes.get(k, []); k = up.get(k)
        if not near: continue
        C, M, Hs = (np.array(v) for v in zip(*near)); R, o = T[n]
        for f, q in todo:
            (x, y), (w, h) = q["uv"], q["uv_size"]; W, H = max(1, int(round(abs(w)))), max(1, int(round(abs(h)))); A, r, d = R @ f[3] + o, R @ f[4], R @ f[5]; N = np.cross(d, r); N = -N if np.linalg.det(R) * 1 < 0 else N; N = -N / (np.linalg.norm(N) + 1e-9)
            c = next(c for b in g["bones"] if b["name"] == n for i, c in enumerate(b["cubes"]) if i == f[1]); K = rot(*c.get("rotation", [0, 0, 0])); mid = R @ (K @ (np.array(c["origin"], float) + np.array(c["size"], float) / 2 - np.array(c.get("pivot", [0, 0, 0]), float)) + np.array(c.get("pivot", [0, 0, 0]), float)) + o; N = N if N @ (A + r / 2 + d / 2 - mid) >= 0 else -N
            gu, gv = min(W, 12), min(H, 12); U, V = np.meshgrid((np.arange(gu) + .5) / gu, (np.arange(gv) + .5) / gv); P = (A + U[..., None] * r + V[..., None] * d + N * .35).reshape(-1, 3); D = S[S @ N > .12]; wt = (D @ N) * (1.15 + D[:, 1]); far = np.linalg.norm(C - P.mean(0), axis=1) < reach + np.linalg.norm(Hs, axis=1) + np.linalg.norm(r) / 2 + np.linalg.norm(d) / 2
            if not far.any(): continue
            Po = np.einsum("bji,pbj->pbi", M[far], P[:, None] - C[far]); Do = np.einsum("bji,dj->dbi", M[far], D); Do = np.where(np.abs(Do) < 1e-6, 1e-6, Do); t1 = (-Hs[far] - Po[:, None]) / Do[None]; t2 = (Hs[far] - Po[:, None]) / Do[None]; lo, hi = np.minimum(t1, t2).max(-1), np.maximum(t1, t2).min(-1); hit = np.where((hi > np.maximum(lo, 0)) & (lo > -.05), np.clip(1 - np.maximum(lo, 0) / reach, 0, 1), 0).max(-1); dark = 1 - much * np.round((hit * wt).sum(1) / wt.sum(), 3).reshape(gv, gu); z = np.asarray(Image.fromarray(dark.astype(np.float32)).resize((W, H), Image.BILINEAR)); z = z[:, ::-1] if w < 0 else z; z = z[::-1] if h < 0 else z; x0, y0 = int(round(min(x, x + w))), int(round(min(y, y + h)))
            for im in ims: im[y0:y0 + H, x0:x0 + W, :3] *= z[..., None]
    a["ims"] = [np.clip(np.round(im), 0, 255).astype(np.uint8) for im in ims]; return a
def _cut(a, q): (x, y), (w, h) = q["uv"], q["uv_size"]; t = a["ims"][0][int(min(y, y + h)):int(np.ceil(max(y, y + h))), int(min(x, x + w)):int(np.ceil(max(x, x + w))), 3] > 127; return t if t.size else np.ones((1, 1), bool)
# ---- the sheet
def resize(t, w, h):
    """fewer texels: each new one is the mean of what it covers; it is a hole if most of that was"""
    H, W = t.shape[:2]
    if (w, h) == (W, H): return t
    o = np.zeros((h, w, t.shape[2]), np.uint8); xs, ys = np.linspace(0, W, w + 1), np.linspace(0, H, h + 1)
    for j in range(h):
        for i in range(w): q = t[int(ys[j]):max(int(np.ceil(ys[j + 1])), int(ys[j]) + 1), int(xs[i]):max(int(np.ceil(xs[i + 1])), int(xs[i]) + 1)].reshape(-1, t.shape[2]).astype(float); on = q[:, 3] > 127; o[j, i] = np.round(q[on].mean(0)) if on.mean() >= .5 else 0
    a, b = t[t[..., 3] > 127].astype(float), o[..., 3] > 127                                         # the mean is dull: give the tile back the contrast it had, or scales turn into fog
    if len(a) and b.any(): m = o[b].astype(float); k = np.clip(a.std(0) / np.maximum(m.std(0), 1e-6), 1, 1.8); o[b] = np.clip(np.round(m.mean(0) + (m - m.mean(0)) * k), 0, 255); o[b, 3::4] = 255
    return o
def pack(a, density=(), widths=(64, 128, 256, 512, 1024)):
    """cuts every face out of all coats at once, makes it coarser if asked, keeps one of each (also turned over), and lays them on the smallest sheet"""
    deep = np.concatenate(a["ims"], 2); tiles, use = {}, []
    for b in a["g"]["bones"]:
        most = next((v for k, v in density if b["name"].lower().startswith(k)), None)
        for c in b.get("cubes", []):
            for f, q in c["uv"].items():
                (x, y), (w, h) = q["uv"], q["uv_size"]; x0, x1, y0, y1 = (int(round(v)) for v in (min(x, x + w), max(x, x + w), min(y, y + h), max(y, y + h))); t = deep[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)]; t = t[:, ::-1] if w < 0 else t; t = t[::-1] if h < 0 else t
                if most and (t[..., 3] > 127).all(): s = c["size"]; su, sv = {"n": (s[0], s[1]), "s": (s[0], s[1]), "e": (s[2], s[1]), "w": (s[2], s[1]), "u": (s[0], s[2]), "d": (s[0], s[2])}[f[0]]; t = resize(t, min(t.shape[1], max(1, int(np.ceil(su * most - .01)))), min(t.shape[0], max(1, int(np.ceil(sv * most - .01)))))
                if (t == t[:1, :1]).all(): t = t[:1, :1]                                             # one flat colour needs one texel
                ways = [(t[::j, ::i], i, j) for i in (1, -1) for j in (1, -1)]; hit = next(((k, i, j) for r, i, j in ways for k in [(r.shape, r.tobytes())] if k in tiles), None); k, i, j = hit or ((t.shape, t.tobytes()), 1, 1); tiles.setdefault(k, t); use.append((q, k, i, j))
    order = sorted(tiles, key=lambda k: (-k[0][0], -k[0][1])); best = None
    for W in widths:
        if order and max(k[0][1] for k in order) > W: continue
        sky = np.zeros(W, int); at = {}
        for k in order:                                                                             # lowest place along the skyline
            h, w = k[0][:2]; run = np.lib.stride_tricks.sliding_window_view(sky, w).max(1); x = int(run.argmin()); at[k] = (x, int(run[x])); sky[x:x + w] = run[x] + h
        H = int(sky.max()); size = W * H * (1 + .25 * (max(W, H) > 2 * min(W, H)))
        if H <= 1024 and (best is None or size < best[0]): best = (size, W, H, at)
    if not best: raise SystemExit("does not fit in 1024 x 1024")
    _, W, H, at = best; sheet = np.zeros((H, W, deep.shape[2]), np.uint8)
    for k, (x, y) in at.items(): h, w = k[0][:2]; sheet[y:y + h, x:x + w] = tiles[k]
    for q, k, i, j in use: (x, y), (h, w) = at[k], k[0][:2]; q["uv"] = [x if i > 0 else x + w, y if j > 0 else y + h]; q["uv_size"] = [w * i, h * j]
    a["ims"] = [sheet[..., n:n + 4] for n in range(0, sheet.shape[2], 4)]; a["g"]["description"].update(texture_width=W, texture_height=H); a.pop("F", 0); a.pop("U", 0); return a
def count(a): c = [c for b in a["g"]["bones"] for c in b.get("cubes", [])]; return {"boxes": len(c), "faces": sum(len(q["uv"]) for q in c), "bones": len(a["g"]["bones"]), "sheet": "x".join(map(str, a["ims"][0].shape[1::-1])), "MB": round(sum(i.shape[0] * i.shape[1] * 4 for i in a["ims"]) / 1e6, 2)}
# ---- the check, with moments and sides the choice above never saw
def compare(a, b, n=4, m=12, side=520):
    """outline that differs and colour that differs, in % and steps: mean and worst of n poses from m sides"""
    out = []; names = [k for k, v in a["clips"].items() if v.get("bones")] or [None]
    for i in range(n):
        k = names[(i * max(1, len(names) // n)) % len(names)]; t = (a["clips"][k].get("animation_length", 1) if k else 0) * (.13 + .21 * i)
        for j in range(m):
            V = rot(-(6, 24, -12)[j % 3], 0, 0) @ rot(0, j * 360 / m + 7, 0) @ np.diag([-1., 1, 1]); P, Q = posed(a, k, t), posed(b, k, t); mid, size = middle(P); im = []
            for x, p in ((a, P), (b, Q)): who, tx, _ = raster(p, V, side / size, (side, side), mid, x["ims"][0]); im.append((who[0] >= 0, colour(who[0], tx[0], x["ims"][0], light(p, V))))
            (o, c), (o2, c2) = im; out.append(((o ^ o2).sum() / o.sum() * 100, np.abs(c - c2)[o & o2].mean(), k, round(t, 2), j))
    e = np.array([q[:2] for q in out]); return {"outline %": round(e[:, 0].mean(), 2), "worst": round(e[:, 0].max(), 2), "colour": round(e[:, 1].mean(), 1), "worst colour": round(e[:, 1].max(), 1), "where": out[int(e[:, 0].argmax())][2:]}
def fine(a, b, zones=("neck,nape", "back", "flank", "tail", "head,jaw"), px=16, clip=None, t=0.):
    """what `compare` does not see: the fine drawing of the skin, by zone, close up (3 blocks). For each zone, in % of the first animal: how much contrast of fine detail is left, and how much of it is
    the same drawing. Resampled paint loses both; paint given its contrast back keeps the first and loses the second. back and flank: the bones that begin with body, chest or hip, by the way they face"""
    P, Q = posed(a, clip, t), posed(b, clip, t); mid, size = middle(P); W = int(size * px * .8); names = [f[0].lower() for f in a["F"]]; up = np.cross(P[1], P[2]); up = np.abs(up[:, 1]) / (np.linalg.norm(up, axis=1) + 1e-9); got = {z: [] for z in zones}
    def kind(i): return next((z for z in zones if (z in ("back", "flank") and names[i].startswith(("body", "chest", "hip")) and (up[i] > .6) == (z == "back")) or names[i].startswith(tuple(z.split(",")))), None)
    of_ = np.array([zones.index(kind(i)) if kind(i) else -1 for i in range(len(names))] + [-1])
    def blur(x, n=5): c = np.pad(x, ((n // 2 + 1, n // 2), (n // 2 + 1, n // 2)), "edge").cumsum(0).cumsum(1); return (c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]) / n / n
    for yaw, tip in ((90, 5), (215, 14), (35, 30)):
        V = rot(-tip, 0, 0) @ rot(0, yaw, 0) @ np.diag([-1., 1, 1]); im = []
        for x, p in ((a, P), (b, Q)): who, tx, _ = raster(p, V, px, (W, W), mid, x["ims"][0]); g = colour(who[0], tx[0], x["ims"][0], np.ones(len(p[0]))).mean(2).astype(np.float64); im.append((who[0], g - blur(g)))
        z = of_[im[0][0]]; both = (blur((im[0][0] >= 0).astype(float)) > .99) & (im[1][0] >= 0)
        for i, n in enumerate(zones): k = both & (z == i); got[n].append(np.stack([im[0][1][k], im[1][1][k]]))
    out = {}
    for n, q in got.items():
        q = np.concatenate(q, 1)
        if q.shape[1] > 500: out[n] = (int(round(q[1].std() / q[0].std() * 100)), int(round(np.corrcoef(q)[0, 1] * 100)))
    return out
def save(a, name, coats, out, ident):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); g = a["g"]; high = len(a["ims"][0]); more = -high % 16 if max(a["ims"][0].shape[:2]) >= 128 else 0      # whole blocks of 16 rows, as tools/trim_sheets.py wants
    if more: a["ims"] = [np.pad(i, ((0, more), (0, 0), (0, 0))) for i in a["ims"]]; g["description"]["texture_height"] = high + more
    g["description"]["identifier"] = f"geometry.{ident}"; tidy = lambda v: round(v, 4) if isinstance(v, float) else [tidy(x) for x in v] if isinstance(v, list) else {k: tidy(x) for k, x in v.items()} if isinstance(v, dict) else v
    (out / f"{name}.geo.json").write_text(json.dumps({"format_version": "1.12.0", "minecraft:geometry": [tidy(g)]}, separators=(",", ":")) + "\n"); [Image.fromarray(i).save(out / f"{c}.png", optimize=True) for c, i in zip(coats, a["ims"])]
def of(mob):
    """an animal of the pack: (animal, names of its coats). Its heaviest body, if it has several"""
    d = load(RP / f"entity/{mob}.entity.json")["minecraft:client_entity"]["description"]; ids = set(d["geometry"].values()); G = [(p, g) for p in RP.glob("models/entity/*.json") for g in load(p).get("minecraft:geometry", []) if g["description"]["identifier"] in ids]; p = max(G, key=lambda q: sum(len(b.get("cubes", [])) for b in q[1]["bones"]))[0]; coats = [RP / f"{t}.png" for t in d["textures"].values()]; an = [f for f in RP.glob("animations/*.json") if set(load(f).get("animations", {})) & set(d.get("animations", {}).values())]
    return animal(p, coats, an), [c.stem for c in coats]
if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument("mob"); q.add_argument("--out", required=True); q.add_argument("--faces", type=int); q.add_argument("--fold", action="store_true"); q.add_argument("--density", default=""); q.add_argument("--care", default=""); q.add_argument("--keep", default=""); q.add_argument("--hold", default=""); q.add_argument("--nest", action="store_true"); o = q.parse_args()
    a, coats = of(o.mob); first, _ = of(o.mob); print("was", count(a)); care, _, times = o.care.partition("="); split = lambda s: tuple(v for v in s.lower().split(",") if v)
    if o.fold: fold(a, [v for v in o.keep.split(",") if v])
    if o.faces: spare(a, o.faces, split(care), float(times or 3), hold=split(o.hold))
    pack(a, [(k, float(v)) for k, v in (s.split("=") for s in o.density.lower().split(",") if s)])
    if o.nest: nest(a)
    print("is ", count(a)); print("differs", compare(first, a)); print("fine detail left, and the same drawing, %:", fine(first, a)); save(a, f"{o.mob}_lean", [f"{c}_lean" for c in coats], o.out, f"qol_{o.mob.removeprefix('qol_')}_lean")
