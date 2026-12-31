"""The camera, the night and the light of the film: draws bodies made of Quads in perspective, as a player on top of Babel would see them. Needs numba (it is here); a frame costs well under a second.
    M = cast(1)                              Humbaba(phase=1), kept in SCRATCH so that it is only built again when flesh.py or moves.py change. M.mesh is his body as arrays, M.part says which piece each face belongs to
    W = M.mesh.pose(P.bones())               where every face is now (World). Also: boxes(...), block(...), bolt(...), campfire(...), post(...), ruins()
    im = shoot([W, ...], Cam(eye, look), lights, t=..., pool=(x, z, radius), flash=...)            -> picture, uint8
Light: a G-buffer is filled first, then each lamp (four fires, the moon, a bolt) gets a shadow map of its own. Light and shadow are worked out once per texel, so they are as blocky as the paint.
python3 engine.py -> SCRATCH/still.png, phase 1 on the tower by night, and the time it took"""
import os, sys, math, time, pickle, hashlib
from pathlib import Path
SCRATCH = Path(os.environ.get("FILM", "/tmp/film2")); (SCRATCH / "cache").mkdir(parents=True, exist_ok=True); os.environ.setdefault("NUMBA_CACHE_DIR", str(SCRATCH / "numba"))
HERE = Path(__file__).resolve().parent; [sys.path.insert(0, str(p)) for p in (HERE,) if str(p) not in sys.path]
import numpy as np, numba as nb
from scipy.ndimage import gaussian_filter
F4 = np.float32
# ---- bodies as arrays
class World:
    """faces where they are now. tex: all texels, one after the other (r, g, b, 1 or 0 for a hole)"""
    __slots__ = ("o", "eu", "ev", "n", "two", "glow", "off", "ni", "nj", "tex", "cast")
    def __init__(s, o, eu, ev, n, two, glow, off, ni, nj, tex, cast=True): s.o, s.eu, s.ev, s.n = (np.ascontiguousarray(a, F4) for a in (o, eu, ev, n)); s.two, s.glow, s.off, s.ni, s.nj, s.tex, s.cast = two, glow, off, ni, nj, tex, cast
    def pick(s, k): return World(s.o[k], s.eu[k], s.ev[k], s.n[k], s.two[k], s.glow[k], s.off[k], s.ni[k], s.nj[k], s.tex, s.cast)
    def shift(s, d): return World(s.o + np.asarray(d, F4), s.eu, s.ev, s.n, s.two, s.glow, s.off, s.ni, s.nj, s.tex, s.cast)
    def mid(s): return s.o + (s.eu + s.ev) / 2
class Mesh:
    """the Quads of a body, once, as arrays. kind: 0 flesh and bone, 1 hilt, 2 blade of light, 3 chain, 4 what the shadow holds"""
    def __init__(s, quads, part=None):
        s.names = sorted({q.bone for q in quads}); ix = {n: i for i, n in enumerate(s.names)}; s.bone = np.array([ix[q.bone] for q in quads], int); g = lambda a: np.array([getattr(q, a) for q in quads], float).reshape(-1, 3); s.o, s.eu, s.ev, s.n = g("o"), g("eu"), g("ev"), g("n"); s.two = np.array([bool(q.two) for q in quads]); s.ni, s.nj = (np.array([q.tex.shape[k] for q in quads], np.int32) for k in (0, 1)); m = s.ni * s.nj; s.off = np.r_[0, np.cumsum(m)[:-1]].astype(np.int64)
        T = np.concatenate([q.tex.reshape(-1, 3) for q in quads]) if len(quads) else np.zeros((0, 3)); hole = np.isnan(T[:, 0]); s.tex = np.c_[np.where(hole[:, None], 0, T), ~hole].astype(F4); s.part = np.zeros(len(quads), int) if part is None else np.asarray(part, int); s.kind = np.zeros(len(quads), int); s.glow = np.zeros(len(quads), F4)
    def pose(s, bones, k=None, tex=None):
        """bones: {name: (R, t)}; a bone that is not in it is not drawn"""
        R = np.zeros((len(s.names), 3, 3)); t = np.zeros((len(s.names), 3)); here = np.zeros(len(s.names), bool)
        for i, n in enumerate(s.names):
            if n in bones: R[i], t[i], here[i] = bones[n][0], bones[n][1], True
        k = here[s.bone] if k is None else here[s.bone] & k; b = s.bone[k]; Rb = R[b]; f = lambda v: np.einsum("nij,nj->ni", Rb, v[k]); a, c = f(s.eu), f(s.ev); n = f(s.n)
        return World(f(s.o) + t[b], a, c, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9), s.two[k], s.glow[k], s.off[k], s.ni[k], s.nj[k], s.tex if tex is None else tex)
    def texel_rest(s):
        """where each texel lies on the body at rest, and the face it belongs to: for all that eats or uncovers him texel by texel"""
        if not hasattr(s, "_tr"):
            q = np.repeat(np.arange(len(s.o)), s.ni * s.nj); i = np.arange(len(q)) - s.off[q]; u, v = (i // s.nj[q] + .5) / s.ni[q], (i % s.nj[q] + .5) / s.nj[q]; s._tr = ((s.o[q] + s.eu[q] * u[:, None] + s.ev[q] * v[:, None]).astype(F4), q)
        return s._tr
    def mean(s):
        if not hasattr(s, "_mean"): q = s.texel_rest()[1]; w = np.maximum(np.bincount(q, s.tex[:, 3], len(s.o)), 1); s._mean = np.stack([np.bincount(q, s.tex[:, i] * s.tex[:, 3], len(s.o)) / w for i in range(3)], 1)
        return s._mean
    def sub(s, k):
        """a body of some of its faces; the paint is shared"""
        m = object.__new__(Mesh); m.names, m.tex = s.names, s.tex; [setattr(m, a, getattr(s, a)[k]) for a in ("bone", "o", "eu", "ev", "n", "two", "ni", "nj", "off", "part", "kind", "glow")]; return m
def key(*names): m = hashlib.md5(); [m.update((HERE / n).read_bytes()) for n in names if (HERE / n).exists()]; return m.hexdigest()[:10]
def kept(name, k, make):
    """made once; made again when k changes. FILM_OLD=1: any earlier one will do (while others still work on the body)"""
    f = SCRATCH / "cache" / f"{name}_{k}.pkl"
    if not f.exists() and os.environ.get("FILM_OLD"): f = max(f.parent.glob(f"{name}_*.pkl"), key=lambda p: p.stat().st_mtime, default=f)
    if f.exists(): return pickle.loads(f.read_bytes())
    t = time.time(); x = make(); f.write_bytes(pickle.dumps(x)); print(f"made {name} in {time.time() - t:.0f} s", flush=True); return x
NEW = lambda ph: HERE.parent / "two" / "light" / f"{ph}.pkl"                                            # Humbaba 2.0: the remastered skins
def unpacked():
    """the remastered bodies lie packed beside their folder (light.tar.xz). Without them the old skins of 1.0 would quietly come back: so rather stop"""
    import tarfile
    if NEW(0).exists(): return
    f = HERE.parent / "two" / "light.tar.xz"
    if not f.exists(): sys.exit("two/light.tar.xz is missing: without it this would export the body of Humbaba 1.0")
    NEW(0).parent.mkdir(exist_ok=True); tarfile.open(f).extractall(NEW(0).parent)
unpacked()
def cast(phase, light=False):
    """one phase of him. light: the simple bodies of bake.py, when they are there"""
    def make():
        import moves, mesh
        lab, cnt, loft, face = {}, [0], mesh.Body.loft, mesh.Body.face
        def loft_(s, *a, **k): cnt[0] += 1; return loft(s, *a, **k)
        def face_(s, *a, **k): n = len(s.quads); face(s, *a, **k); [lab.__setitem__(id(q), cnt[0]) for q in s.quads[n:]]
        mesh.Body.loft, mesh.Body.face = loft_, face_                                                 # every loft is one piece: a rib, a tooth, a muscle
        try:
            if light and NEW(phase).exists(): sys.path.insert(0, str(HERE.parent / "two")); import show; M = show.load(phase); import guard; guard.put(M, phase)
            elif light: import importlib.util as iu; sp = iu.spec_from_file_location("living_bake", HERE / "bake.py"); bk = iu.module_from_spec(sp); sp.loader.exec_module(bk); M = bk.lowM(phase)          # by its path: tools/ik has a bake.py too
            else: M = moves.Humbaba(phase=phase)
        finally: mesh.Body.loft, mesh.Body.face = loft, face
        Q = M.B.quads; M.mesh = Mesh(Q, [lab.get(id(q), 0) for q in Q] if not light else touch(Q)); mark(M); light and phase and same(M, cast(phase)); M.B.occ, M.B.grid, M.B.last = [], None, None; [setattr(q, 'f', None) for q in Q]; return M
    return kept(f"body{'L' if light else ''}{phase}", key("flesh.py", *(("bake.py", f"models/low_{phase}.npz", f"../two/light/{phase}.pkl", f"../two/light/{phase}.hung", "../two/guard.py") if light else ())), make)
def touch(Q):
    """pieces of a body that does not say what they are: faces of one bone that touch each other"""
    from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    P = np.array([[q.o, q.o + q.eu, q.o + q.ev, q.o + q.eu + q.ev] for q in Q]).reshape(-1, 3); b = {n: i for i, n in enumerate({q.bone for q in Q})}; P = np.c_[P, np.repeat([b[q.bone] * 1e3 for q in Q], 4)]; e = cKDTree(P).query_pairs(.35, output_type="ndarray") // 4; return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(Q),) * 2), False)[1] + 1
def same(M, heavy):
    """what is hilt or blade on a simple body: whatever lies nearest on the full one"""
    from scipy.spatial import cKDTree
    m, H = M.mesh, heavy.mesh; sb = "sword" if M.phase > 2 else "chest"; a, b = np.array(m.names)[m.bone] == sb, np.array(H.names)[H.bone] == sb; mid = lambda x: x.o + (x.eu + x.ev) / 2; j = cKDTree(mid(H)[b]).query(mid(m)[a])[1]; k = H.kind[b][j]; k = np.where(np.isin(k, (1, 2)), k, 0); m.kind[a] = np.where(k > 0, k, np.where(m.kind[a] == 4, 4, 0)); m.glow[a] = np.where(k == 2, 1.0, 0.0)
def mark(M):
    """what is hilt, blade, chain: found by place and colour, so it holds for any body"""
    m = M.mesh; c = m.mean(); nm = np.array(m.names)[m.bone]; link = np.char.startswith(nm, "link"); m.kind[link] = 3; sat = c.max(1) - c.min(1); violet = (c[:, 2] > c[:, 0] * 1.12) & (c[:, 2] > c[:, 1] * 1.3) & (sat > 12)
    sb = "sword" if M.phase > 2 else "chest"; hold = nm == sb
    if M.phase > 2 and hold.any():
        B, w = M.B.hands["R"], M.S["handR"]["head"]; mid = w + B.along * 5.6 * 1.36 - B.back * 1.7 * 1.36; sd = np.cross(B.back, B.along); sd = sd / np.linalg.norm(sd); p = m.o + (m.eu + m.ev) / 2 - mid
        for l in np.unique(m.part[hold]):
            k = hold & (m.part == l); q = p[k]; reach = np.linalg.norm(q, axis=1).max(); v = violet[k].mean() > .5
            if v and reach > 14: m.kind[k] = 2; m.glow[k] = 1.0
            elif np.linalg.norm(q.mean(0) - sd * (q.mean(0) @ sd)) < 3.0 and abs(q.mean(0) @ sd) < 9 and reach < 12 and np.ptp(q @ sd) > .8 and (q @ B.along).min() > -5.5 and not v: m.kind[k] = 1
    d = (c.max(1) < 60) & violet & (m.kind == 0) & (m.glow == 0); m.kind[d] = 4
def _empty(n): return np.zeros(n, F4)
def boxes(at, half, col, glow=0.0, R=None, cast=False):
    """many small bricks at once: blood, bone dust, embers, sparks, flames. half: (n,) or (n, 3)"""
    at = np.asarray(at, float).reshape(-1, 3); n = len(at); half = np.asarray(half, float); half = np.tile(half.reshape(-1, 1) if half.ndim < 2 else half, (1, 3) if half.ndim < 2 else (1, 1)); half = np.broadcast_to(half, (n, 3)); R = np.broadcast_to(np.eye(3) if R is None else R, (n, 3, 3)); col = np.broadcast_to(np.asarray(col, float), (n, 3)); glow = np.broadcast_to(np.asarray(glow, float), (n,)); O, A, B_, N, C, G = [], [], [], [], [], []
    ax = [R[:, :, i] * half[:, i:i + 1] for i in range(3)]
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for sg in (-1, 1): O.append(at + ax[i] * sg - ax[j] - ax[k]); A.append(ax[j] * 2); B_.append(ax[k] * 2); N.append(R[:, :, i] * sg); C.append(col * (1.0 if i != 1 else 1.08)); G.append(glow)
    m = 6 * n; return World(np.concatenate(O), np.concatenate(A), np.concatenate(B_), np.concatenate(N), np.zeros(m, bool), np.concatenate(G).astype(F4), np.arange(m), np.ones(m, np.int32), np.ones(m, np.int32), np.c_[np.concatenate(C), np.ones(m)].astype(F4), cast)
def block(at, size, paint, R=np.eye(3), res=1.0):
    """one painted brick; paint(P, n) -> colours, P in its own axes"""
    at, h = np.asarray(at, float), np.asarray(size, float) / 2; O, A, B_, N, T, I, J = [], [], [], [], [], [], []
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for sg in (-1, 1):
            e = np.eye(3); o = e[i] * h[i] * sg - e[j] * h[j] - e[k] * h[k]; ni, nj = max(1, round(size[j] * res)), max(1, round(size[k] * res)); u, v = np.meshgrid((np.arange(ni) + .5) / ni, (np.arange(nj) + .5) / nj, indexing="ij"); P = o + e[j] * (size[j] * u)[..., None] + e[k] * (size[k] * v)[..., None]
            O.append(R @ o + at); A.append(R @ e[j] * size[j]); B_.append(R @ e[k] * size[k]); N.append(R @ e[i] * sg); T.append(np.asarray(paint(P, e[i] * sg), float).reshape(-1, 3)); I.append(ni); J.append(nj)
    m = np.array(I) * np.array(J); T = np.concatenate(T); return World(np.array(O), np.array(A), np.array(B_), np.array(N), np.zeros(6, bool), _empty(6), np.r_[0, np.cumsum(m)[:-1]], np.array(I, np.int32), np.array(J, np.int32), np.c_[T, np.ones(len(T))].astype(F4))
def join(ws):
    ws = [w for w in ws if w is not None and len(w.o)]; off = np.cumsum([0] + [len(w.tex) for w in ws]); f = lambda a: np.concatenate([getattr(w, a) for w in ws]); return World(f("o"), f("eu"), f("ev"), f("n"), f("two"), f("glow"), np.concatenate([w.off + o for w, o in zip(ws, off)]), f("ni"), f("nj"), f("tex"), ws[0].cast)
# ---- the kernels
@nb.njit(cache=True)
def _hash(x, y): v = math.sin(x * 12.9898 + y * 78.233) * 43758.5453; return v - math.floor(v)
@nb.njit(cache=True)
def _soft(x, y):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (_hash(i, j) * (1 - u) + _hash(i + 1, j) * u) * (1 - v) + (_hash(i, j + 1) * (1 - u) + _hash(i + 1, j + 1) * u) * v
@nb.njit(cache=True, error_model="numpy")
def _raster(O, A, B, N, two, glow, off, ni, nj, tex, e, r, u, f, foc, z, full, alb, pos, nor, em):
    """full: fill the G-buffer; else only the depth, for a lamp"""
    h, w = z.shape
    for q in range(len(O)):
        rx, ry, rz = O[q, 0] - e[0], O[q, 1] - e[1], O[q, 2] - e[2]; s = 1.0
        if N[q, 0] * rx + N[q, 1] * ry + N[q, 2] * rz >= 0:
            if full and not two[q]: continue                    # for a lamp the back of a face is a face too
            s = -1.0
        cx, cy, cz = rx * r[0] + ry * r[1] + rz * r[2], rx * u[0] + ry * u[1] + rz * u[2], rx * f[0] + ry * f[1] + rz * f[2]
        ax, ay, az = A[q, 0] * r[0] + A[q, 1] * r[1] + A[q, 2] * r[2], A[q, 0] * u[0] + A[q, 1] * u[1] + A[q, 2] * u[2], A[q, 0] * f[0] + A[q, 1] * f[1] + A[q, 2] * f[2]
        bx, by, bz = B[q, 0] * r[0] + B[q, 1] * r[1] + B[q, 2] * r[2], B[q, 0] * u[0] + B[q, 1] * u[1] + B[q, 2] * u[2], B[q, 0] * f[0] + B[q, 1] * f[1] + B[q, 2] * f[2]
        x0 = y0 = 1e9; x1 = y1 = -1e9; ok = True
        for i in range(4):
            a, b = float(i & 1), float(i >> 1); d = cz + a * az + b * bz
            if not d > 1.5: ok = False; break
            X = w * .5 + foc * (cx + a * ax + b * bx) / d; Y = h * .5 - foc * (cy + a * ay + b * by) / d; x0 = min(x0, X); x1 = max(x1, X); y0 = min(y0, Y); y1 = max(y1, Y)
        if not ok or x1 < 0 or y1 < 0 or x0 >= w or y0 >= h: continue
        i0, i1, j0, j1 = max(0, int(x0 - .5)), min(w, int(x1 + 1.5)), max(0, int(y0 - .5)), min(h, int(y1 + 1.5))
        # the ray d = (px, py, 1) hits at depth k where k d = c + u a + v b: solved once for the face, then linear over the picture
        m00, m01, m02 = by * cz - bz * cy, bz * cx - bx * cz, bx * cy - by * cx; m10, m11, m12 = cy * az - cz * ay, cz * ax - cx * az, cx * ay - cy * ax; m20, m21, m22 = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx; det = ax * m00 + ay * m01 + az * m02
        if abs(det) < 1e-9: continue
        det = 1 / det; n_i, n_j, o0 = ni[q], nj[q], off[q]; g = glow[q]
        for j in range(j0, j1):
            py = (h * .5 - j - .5) / foc; U0, V0, K0 = (m01 * py + m02) * det, (m11 * py + m12) * det, (m21 * py + m22) * det
            for i in range(i0, i1):
                px = (i + .5 - w * .5) / foc; K = m20 * det * px + K0
                if K <= 0: continue
                k = 1 / K
                if k >= z[j, i]: continue
                a = (m00 * det * px + U0) * k; b = (m10 * det * px + V0) * k
                if a < 0 or b < 0 or a >= 1 or b >= 1: continue
                iu, iv = int(a * n_i), int(b * n_j); t = o0 + iu * n_j + iv
                if tex[t, 3] < .5: continue
                z[j, i] = k
                if full:
                    a, b = (iu + .5) / n_i, (iv + .5) / n_j
                    for c in range(3): alb[j, i, c] = tex[t, c]; pos[j, i, c] = O[q, c] + A[q, c] * a + B[q, c] * b; nor[j, i, c] = N[q, c] * s
                    em[j, i] = g
@nb.njit(cache=True, error_model="numpy")
def _world(e, r, u, f, foc, z, alb, pos, nor, em, pool, sky, t):
    """what is behind him: the flagstones of the tower, the edge, the night, the clouds far below"""
    h, w = z.shape; T = 11.0 / 16
    for j in range(h):
        py = (h * .5 - j - .5) / foc
        for i in range(w):
            if z[j, i] < 1e8: continue
            px = (i + .5 - w * .5) / foc; dx, dy, dz = f[0] + r[0] * px + u[0] * py, f[1] + r[1] * px + u[1] * py, f[2] + r[2] * px + u[2] * py; hit = False
            if dy < -1e-4:
                k = -e[1] / dy; x, y = e[0] + dx * k, e[2] + dz * k; X, Y = (math.floor(x / T) + .5) * T, (math.floor(y / T) + .5) * T; R = math.sqrt(X * X + Y * Y)
                if R < 150:
                    hit = True; row = math.floor(Y / 11.0); sx = X / 22.0 + .5 * (row % 2); col = math.floor(sx); fx, fy = (sx - col) * 22, Y - row * 11.0; g = _hash(col, row); tone = .78 + .30 * g + .20 * (_hash(math.floor(X / T), math.floor(Y / T)) - .5)
                    if fx < T * 1.01 or fy < T * 1.01: tone *= .46
                    elif fx < 2 * T or fy < 2 * T: tone *= 1.16
                    c = _hash(col + 7, row - 3)
                    if c > .72:                                 # a cracked slab
                        q = fx - 11 + 3.5 * math.sin(fy * .9 + c * 40)
                        if abs(q) < T * .6: tone *= .55
                    m = 1 + .10 * math.sin(X * .031 + 1) * math.sin(Y * .043); a0, a1, a2 = 100 * tone * m, 91 * tone * m, 84 * tone
                    if pool[2] > 0:
                        an = math.atan2(Y - pool[1], X - pool[0]); d = math.sqrt((X - pool[0]) ** 2 + (Y - pool[1]) ** 2) + 1.8 * math.sin(an * 7 + t * 2.1) + 1.3 * math.sin(an * 13 - t * 1.3); q = pool[2] - d
                        if q > 0: v = .5 + .5 * math.sin(d * .55 - t * 3 + 2 * math.sin(an * 5)); s_ = 1.0 if q > 1.4 else 2.2; a0, a1, a2 = (5 + 7 * v) * s_, (3 + 3 * v) * s_, (10 + 16 * v) * s_
                    alb[j, i, 0], alb[j, i, 1], alb[j, i, 2] = a0, a1, a2; pos[j, i, 0], pos[j, i, 1], pos[j, i, 2] = X, 0.02, Y; nor[j, i, 0], nor[j, i, 1], nor[j, i, 2] = 0, 1, 0; z[j, i] = k; em[j, i] = 0
            if hit: continue
            l = math.sqrt(dx * dx + dy * dy + dz * dz); el = dy / l; az = math.atan2(dx, dz); em[j, i] = 2.0; q = min(1.0, max(0.0, el * 1.9)); c0, c1, c2 = 30 * (1 - q) + 6 * q, 23 * (1 - q) + 7 * q, 41 * (1 - q) + 17 * q
            if el > .03:
                a, b = math.floor(az * 210), math.floor(el * 210)
                if _hash(a, b) > .9972: v = 70 + 150 * _hash(b, a); v *= .8 + .2 * math.sin(t * 3 + a); c0 += v * .9; c1 += v * .92; c2 += v
            a, b = math.floor(az * 60) / 60, math.floor(el * 90) / 90; cl = .50 * _soft(a * 3.1 + 40 + t * .02, b * 7 + 9) + .30 * _soft(a * 7.3 + 80 + t * .03, b * 17 + 3) + .20 * _soft(a * 17 + 120, b * 39 + 5)       # heavy clouds, seen when it lightens
            band = max(0.0, 1 - abs(el - .30) / .42); v = max(0.0, cl - .42) * band; c0 = c0 * (1 - .8 * v) + v * 30 + sky * (30 + 330 * v); c1 = c1 * (1 - .8 * v) + v * 25 + sky * (32 + 345 * v); c2 = c2 * (1 - .8 * v) + v * 42 + sky * (48 + 400 * v)
            if el < 0: v = .5 + .5 * math.sin(a * 17 + 60 * b); c0, c1, c2 = 18 + 10 * v + sky * 80, 15 + 8 * v + sky * 84, 27 + 13 * v + sky * 100
            alb[j, i, 0], alb[j, i, 1], alb[j, i, 2] = c0, c1, c2
@nb.njit(cache=True, error_model="numpy")
def _shade(out, z, alb, pos, nor, em, L, maps, amb, up, fog, dens, pool):
    """L: a row for each lamp: place 0-2, colour 3-5, reach 6, its picture: right 7-9, up 10-12, forward 13-15, zoom 16, how much its shadow counts 17"""
    h, w = z.shape; S = maps.shape[1]
    for j in range(h):
        for i in range(w):
            g = em[j, i]
            if g >= 2: out[j, i, 0], out[j, i, 1], out[j, i, 2] = alb[j, i, 0], alb[j, i, 1], alb[j, i, 2]; continue
            x, y, zz = pos[j, i, 0], pos[j, i, 1], pos[j, i, 2]; n0, n1, n2 = nor[j, i, 0], nor[j, i, 1], nor[j, i, 2]; k = .62 + .38 * n1; l0, l1, l2 = amb[0] * k, amb[1] * k, amb[2] * k; l0 += up[0] * max(0.0, -n2) ; l1 += up[1] * max(0.0, -n2); l2 += up[2] * max(0.0, -n2)
            for m in range(len(L)):
                dx, dy, dz = L[m, 0] - x, L[m, 1] - y, L[m, 2] - zz; d2 = dx * dx + dy * dy + dz * dz; d = math.sqrt(d2); nl = (n0 * dx + n1 * dy + n2 * dz) / d; nl = (nl + .18) / 1.18
                if nl <= 0: continue
                at = nl / (1 + d2 / (L[m, 6] * L[m, 6]))
                if at * (L[m, 3] + L[m, 4] + L[m, 5]) < .01: continue
                if L[m, 17] > 0:
                    b = .5 + .012 * d if L[m, 6] < 400 else .9; px, py, pz = x + n0 * b - L[m, 0], y + n1 * b - L[m, 1], zz + n2 * b - L[m, 2]; Z = px * L[m, 13] + py * L[m, 14] + pz * L[m, 15]
                    if Z > 1:
                        u = S * .5 + L[m, 16] * (px * L[m, 7] + py * L[m, 8] + pz * L[m, 9]) / Z; v = S * .5 - L[m, 16] * (px * L[m, 10] + py * L[m, 11] + pz * L[m, 12]) / Z; a, c = int(math.floor(u)), int(math.floor(v))
                        if 0 <= a < S and 0 <= c < S and maps[m, c, a] < Z - .7: at *= 1 - L[m, 17]
                l0 += L[m, 3] * at; l1 += L[m, 4] * at; l2 += L[m, 5] * at
            if g > 0: l0 = l0 * (1 - g) + 1.25 * g; l1 = l1 * (1 - g) + 1.25 * g; l2 = l2 * (1 - g) + 1.25 * g
            F = 1 - math.exp(-max(0.0, z[j, i] - 60) * dens); F *= 1 - .8 * g
            out[j, i, 0] = alb[j, i, 0] * l0 * (1 - F) + fog[0] * F; out[j, i, 1] = alb[j, i, 1] * l1 * (1 - F) + fog[1] * F; out[j, i, 2] = alb[j, i, 2] * l2 * (1 - F) + fog[2] * F
# ---- camera, lamps, the picture
unit = lambda v: np.asarray(v, float) / max(1e-9, float(np.linalg.norm(v)))
def basis(eye, look): f = unit(np.asarray(look, float) - eye); r = np.cross(f, (0, 1.0, 0)) if abs(f[1]) < .999 else np.array((1.0, 0, 0)); r = unit(r); return r, np.cross(r, f), f
class Cam:
    def __init__(s, eye=(0, 17, -108), look=(0, 36, 0), fov=56, roll=0.0): s.eye, s.fov = np.asarray(eye, float), fov; s.r, s.u, s.f = basis(s.eye, look); c, q = math.cos(roll), math.sin(roll); s.r, s.u = s.r * c + s.u * q, s.u * c - s.r * q
class Lamp:
    """aim: what its shadow map looks at; wide: degrees; shade: how dark its shadow is, 0 for none"""
    def __init__(s, at, col, reach, aim=(0, 24, -12), wide=100, shade=1.0): s.at, s.col, s.reach, s.aim, s.wide, s.shade = np.asarray(at, float), np.asarray(col, float), reach, aim, wide, shade
def moon(k=1.0): return Lamp((-330, 620, -560), np.array((.30, .36, .52)) * k, 1e5, (0, 15, -5), 17, .85)
def fire(x, z, k=1.0): return Lamp((x, 11, z), np.array((2.55, 1.32, .50)) * k, 37, (0, 20, -14), 118, .92)
def lightning(x, z, k=1.0, y=150): return Lamp((x, y, z), np.array((1.75, 1.95, 2.3)) * k, 400, (0, 10, -8), 100, .96)
AMB, FILL, FOG = (.25, .26, .35), (.16, .145, .15), (25, 20, 34)
def shoot(ws, cam, lamps, size=(854, 480), ss=2, t=0.0, pool=(0, 0, 0), sky=0.0, white=0.0, dim=1.0, map_=768, sprites=()):
    """sky: how much the clouds light up; white: a blinding share; dim: 0 blacks everything out; sprites: (place, colour, radius in units) soft lights drawn over all"""
    w, h = size[0] * ss, size[1] * ss; foc = h / 2 / math.tan(math.radians(cam.fov / 2)); z = np.full((h, w), 1e9, F4); alb, pos, nor = (np.zeros((h, w, 3), F4) for _ in range(3)); em = np.zeros((h, w), F4); ws = [q for q in ws if q is not None and len(q.o)]; a3 = lambda v: np.asarray(v, F4)
    for q in ws: _raster(q.o, q.eu, q.ev, q.n, q.two, q.glow, q.off.astype(np.int64), q.ni, q.nj, q.tex, a3(cam.eye), a3(cam.r), a3(cam.u), a3(cam.f), float(foc), z, True, alb, pos, nor, em)
    _world(a3(cam.eye), a3(cam.r), a3(cam.u), a3(cam.f), float(foc), z, alb, pos, nor, em, a3(pool), float(sky), float(t))
    L = np.zeros((len(lamps), 18), F4); maps = np.full((max(1, len(lamps)), map_, map_), 1e9, F4); no = np.zeros((1, 1, 3), F4); no1 = np.zeros((1, 1), F4)
    for m, l in enumerate(lamps):
        r, u, f = basis(l.at, l.aim); fo = map_ / 2 / math.tan(math.radians(l.wide / 2)); L[m] = np.r_[l.at, l.col, l.reach, r, u, f, fo, l.shade]
        if l.shade > 0: [_raster(q.o, q.eu, q.ev, q.n, q.two, q.glow, q.off.astype(np.int64), q.ni, q.nj, q.tex, a3(l.at), a3(r), a3(u), a3(f), float(fo), maps[m], False, no, no, no, no1) for q in ws if q.cast]
    im = np.empty((h, w, 3), F4); _shade(im, z, alb, pos, nor, em, L, maps, a3(np.array(AMB) + sky * np.array((.34, .37, .44))), a3(FILL), a3(np.array(FOG) + sky * np.array((60, 64, 80))), .0022, a3(pool))
    im = im.reshape(size[1], ss, size[0], ss, 3).mean((1, 3)); g = np.where((em > 0) & (em < 2), em, 0).reshape(size[1], ss, size[0], ss).mean((1, 3))[..., None] * im
    if g.any():                                                     # what shines, bleeds
        H4, W4 = size[1] // 4, size[0] // 4; s = g[:H4 * 4, :W4 * 4].reshape(H4, 4, W4, 4, 3).mean((1, 3)); b = gaussian_filter(s, (1.6, 1.6, 0)) * .30 + gaussian_filter(s, (7, 7, 0)) * .55; b = np.repeat(np.repeat(b, 4, 0), 4, 1); b = gaussian_filter(b, (2, 2, 0)); im[:H4 * 4, :W4 * 4] += b
    zl = z[::ss, ::ss]; fo = foc / ss
    for p, c, rad in sprites:
        d = np.asarray(p, float) - cam.eye; k = d @ cam.f
        if k < 5: continue
        X, Y = size[0] / 2 + fo * (d @ cam.r) / k, size[1] / 2 - fo * (d @ cam.u) / k; q = rad * fo / k; x0, x1, y0, y1 = max(0, int(X - 3 * q)), min(size[0], int(X + 3 * q) + 1), max(0, int(Y - 3 * q)), min(size[1], int(Y + 3 * q) + 1)
        if x0 < x1 and y0 < y1: yy, xx = np.mgrid[y0:y1, x0:x1]; e = np.exp(-((xx - X) ** 2 + (yy - Y) ** 2) / (q * q) * 1.6); im[y0:y1, x0:x1] += e[..., None] * np.asarray(c, float)
    if white: im = im * (1 - white) + np.array((236, 241, 255.0)) * white
    im = im * dim; hi = im > 170; im[hi] = 170 + 85 * (1 - np.exp(-(im[hi] - 170) / 85)); return np.clip(im, 0, 255).astype(np.uint8)
# ---- what stands on the tower
def _noise(P, k, seed): q = np.floor(P / k); return np.mod(np.sin(q[..., 0] * 127.1 + q[..., 1] * 311.7 + q[..., 2] * 74.7 + seed) * 43758.5453, 1)
def ramp(cs, x): cs = np.array(cs, float); return cs[np.clip((np.asarray(x) * len(cs)).astype(int), 0, len(cs) - 1)]
BARK = ((24, 17, 11), (38, 27, 17), (54, 39, 25), (72, 53, 34), (88, 68, 45)); ROCK = ((44, 41, 40), (60, 56, 54), (76, 71, 68), (92, 87, 82))
bark = lambda P, n: ramp(BARK, .42 + .34 * (_noise(P * (1, .10, 1), 1.0, 3) - .5) * 2 * .8 + .25 * (_noise(P, 1.0, 9) - .5))
ends = lambda P, n: ramp(BARK, .75 + .2 * np.sin(np.hypot(P[..., 0], P[..., 1]) * 2.6)) if abs(n[2]) > .5 else bark(P[..., [0, 2, 1]], n)
rock = lambda s: (lambda P, n: ramp(ROCK, .5 + .55 * (_noise(P, 2.0, s) - .5) + .35 * (_noise(P, .7, s + 5) - .5)))
FIRES = ((-47, -30), (47, -30), (-54, 40), (54, 40))                    # two before him to light his face, two behind him to draw his edge
def post(z=17, h=84): return [block((0, h / 2, z), (11, h, 11), bark, res=1.5)]
_R = {}
def ruins():
    if "ruins" not in _R:
        g = np.random.default_rng(4); W = []
        for i in range(26):
            a = i / 26 * 2 * math.pi; r = 143; p = np.array((math.sin(a) * r, 0, math.cos(a) * r)); hh = 11 * g.choice((1, 1.5, 2, 3)); Q = np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a))))
            if g.random() < .86 and abs(i - 13) > 2: W.append(block(p + (0, hh / 2, 0), (22, hh, 11), rock(i), Q, .7))
        for i, (x, z, hh) in enumerate(((-92, 78, 58), (88, 92, 38), (-38, 122, 74), (30, 126, 26), (112, 20, 47), (-116, 6, 28))):
            W.append(block((x, 3, z), (20, 6, 20), rock(40 + i), res=.8)); W.append(block((x, hh / 2 + 6, z), (13, hh, 13), rock(50 + i), res=.8)); hh > 40 and W.append(block((x, hh + 8, z), (18, 5, 18), rock(60 + i), res=.8))
        _R["ruins"] = [join(W)]
    return _R["ruins"]
def turned(a, axis): c, s = math.cos(a), math.sin(a); return np.array({"y": ((c, 0, s), (0, 1, 0), (-s, 0, c)), "x": ((1, 0, 0), (0, c, -s), (0, s, c)), "z": ((c, -s, 0), (s, c, 0), (0, 0, 1))}[axis])
def campfire(i, t, on=0.0):
    """on: 0 cold, 1 burning; over 1 it flares, as when the bolt strikes"""
    x, z = FIRES[i]
    if ("logs", i) not in _R: _R["logs", i] = [join([block((x + dx, y, z + dz), (3.0, 3.0, 17) , ends, turned(a, "y"), 1.4) for a, dx, dz, y in ((0, -4, 0, 1.5), (0, 4, 0, 1.5), (math.pi / 2, 0, -4, 4.3), (math.pi / 2, 0, 4, 4.3))] + [block((x + 10 * math.sin(k * .785), 1.2, z + 10 * math.cos(k * .785)), (4, 2.6 + k % 3 * .5, 4), rock(70 + k), turned(k * .785, "y"), 1) for k in range(8)])]
    W = list(_R["logs", i])
    if on > 0:
        g = np.random.default_rng(int(t * 12) * 31 + i); n = 26; a, r = g.uniform(0, 6.3, n), g.uniform(0, 1, n) ** .6 * 4.6; hh = g.uniform(.5, 1, n) * (13 - r * 2.1) * min(on, 1.7); wd = g.uniform(.7, 1.5, n) * (1.2 - .1 * r); c = np.array(((236, 196, 104), (228, 140, 34), (206, 86, 14), (150, 40, 8)))[np.clip((r / 1.45).astype(int), 0, 3)]
        at = np.stack((x + np.cos(a) * r, 3 + hh / 2, z + np.sin(a) * r), 1); W.append(boxes(at, np.stack((wd, hh / 2, wd), 1), c, 1.0)); k = np.arange(14); u = np.mod(t * .55 + k * .137 + i * .3, 1); e = np.stack((x + np.sin(k * 5.1 + t * 1.7) * (2 + 5 * u), 8 + 34 * u, z + np.cos(k * 3.3 + t) * (2 + 5 * u)), 1); W.append(boxes(e, .32 * (1.1 - u), (255, 150, 40), 1.0))
    return W
def flicker(i, t): return 1 + .10 * math.sin(t * 17 + i * 2) + .08 * math.sin(t * 29.3 + i * 5) + .06 * math.sin(t * 7.1 + i)
def along(a, b, w, col, glow=0.0):
    """bricks from a to b"""
    a, b = np.asarray(a, float).reshape(-1, 3), np.asarray(b, float).reshape(-1, 3); d = b - a; L = np.linalg.norm(d, axis=1); y = d / np.maximum(L, 1e-6)[:, None]; x = np.cross(y, (0.0, .3, 1.0)); x /= np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-6); zz = np.cross(x, y); w = np.broadcast_to(np.asarray(w, float), L.shape); return boxes((a + b) / 2, np.stack((w / 2, L / 2, w / 2), 1), col, glow, np.stack((x, y, zz), 2))
def bolt(to, seed, w=2.2, top=230):
    """a bolt of jagged bricks with side arms"""
    g = np.random.default_rng(seed); n = 13; to = np.asarray(to, float); s = np.linspace(0, 1, n)[:, None]; P = to + (np.array((g.uniform(-50, 50), top - to[1], g.uniform(0, 50)))) * (1 - s); P[1:-1] += g.uniform(-1, 1, (n - 2, 3)) * (11, 4, 8); A, B_, w_ = list(P[:-1]), list(P[1:]), [w] * (n - 1)
    for i in g.choice(range(2, n - 2), 5, replace=False):
        p = P[i]
        for m in range(3): q = p + g.uniform((-15, -15, -6), (15, -5, 6)); A.append(p); B_.append(q); w_.append(w * (.5 - .13 * m)); p = q
    return along(A, B_, w_, (228, 238, 255), 1.0)
def still(ph=1):
    from PIL import Image
    import phases; M = cast(ph); P = phases.stand(M)[0]; W = M.mesh.pose(P.bones()); fires = [fire(x, z, flicker(i, 0)) for i, (x, z) in enumerate(FIRES)]
    for k, (la, sky) in enumerate(((fires + [moon()], 0), (fires + [moon(), lightning(-70, -60)], .8))):
        for r in range(2): t = time.time(); im = shoot(ruins() + post() + sum((campfire(i, 1.0, 1) for i in range(4)), []) + [W], Cam(), la, sky=sky, t=1.0); print(len(W.o), "faces,", round(time.time() - t, 2), "s")
        Image.fromarray(im).save(SCRATCH / f"still{k}.png")
if __name__ == "__main__": import engine; engine.still(*map(int, sys.argv[1:]))
