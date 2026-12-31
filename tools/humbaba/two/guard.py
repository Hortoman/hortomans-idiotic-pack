"""The guard of Gilgamesh's sword. In the light bodies it was a plain bar: here two bull's horns that bend towards the blade, and between them a boss with an empty socket, where the eye sits when he is dead. Put on after the light body is loaded."""
import math, numpy as np
unit = lambda v: v / np.linalg.norm(v)
def corners(q): return np.array([q.o, q.o + q.eu, q.o + q.ev, q.o + q.eu + q.ev])
def put(M, phase):
    from mesh import Quad
    own = "sword" if phase > 2 else "chest"; S = M.S["sword"] if phase > 2 else None; near = S["head"] if S else np.array((3.0, 53.5, 8.8))
    def gold(q): c = np.nanmean(q.tex[..., :3], axis=(0, 1)); return c[0] > 90 and c[0] > 2.0 * c[2] and c[1] > .55 * c[0]
    G = [q for q in M.B.quads if q.bone == own and np.linalg.norm(corners(q).mean(0) - near) < (16 if S else 9) and gold(q)]; u = unit(S["tail"] - S["head"]) if S else -unit(np.array((3.6, 56.6, 10.6)) - np.array((2.6, 51.5, 7.4)))
    if not G: return                                                       # the bones on the post have no sword yet
    z = np.array([(corners(q).mean(0) - near) @ u for q in G]); cut = (z.max() + z.min()) / 2; old = [q for q, k in zip(G, z) if k > cut]; P = np.concatenate([corners(q) for q in old]); g = (P.max(0) + P.min(0)) / 2
    P = P - g; x = np.linalg.svd(P - (P @ u)[:, None] * u)[2][0]; x = unit(x - (x @ u) * u); y = np.cross(u, x); half = np.abs(P @ x).max(); mean = lambda q: np.nanmean(q.tex[..., :3], axis=(0, 1)); gone = set(map(id, old)) | {id(q) for q in M.B.quads if q.bone == own and (np.linalg.norm(corners(q) - g, axis=1) < half + 2.5).all() and (abs((corners(q) - g) @ u) < 3).all() and mean(q)[0] > 1.7 * mean(q)[2] and mean(q)[1] > .5 * mean(q)[0]} | {id(q) for q in M.B.quads if q.bone == own and (abs((corners(q) - g) @ u) < 3.4).all() and (abs((corners(q) - g) @ x) > 2.2).all() and (abs((corners(q) - g) @ y) < 3.6).all()}; M.B.quads[:] = [q for q in M.B.quads if id(q) not in gone]; rg = np.random.default_rng(phase + 40); src = max((q.tex[..., :3] for q in old), key=lambda T_: T_.shape[0] * T_.shape[1]).copy(); src = np.where(np.isnan(src), np.nanmean(src, axis=(0, 1)), src)
    def face(a, b, c, d, lit, dark=None):
        """a b c d round; paint in the gold of the old guard, darker towards `dark`"""
        q = Quad(); q.o, q.eu, q.ev = a, b - a, d - a; n = np.cross(q.eu, q.ev); q.n = unit(n); q.bone, q.two, q.f, q.res = own, False, None, 6; w, h = max(4, round(np.linalg.norm(q.eu) * 6)), max(4, round(np.linalg.norm(q.ev) * 6)); i, j = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h), indexing="ij"); a0, b0 = rg.integers(0, 200, 2); T = src[(a0 + np.arange(w))[:, None] % src.shape[0], (b0 + np.arange(h))[None] % src.shape[1]].astype(np.float32); T = T * (lit * (.62 + .75 * np.sin(np.pi * j) ** .8) * (1 - .34 * (np.sin(i * w * .75) > .8)))[..., None]
        if dark: r = np.hypot((i - .5) * 2, (j - .5) * 2); T = np.where((r < .62)[..., None], np.array((16, 6, 10)) * (1 + rg.random((w, h, 1))), T); T = np.where((abs(r - .72) < .1)[..., None], T * .55, T)
        q.tex = T.astype(np.float32); return q
    out = []; ring = lambda c, a, b, ra, rb: [c + a * ra, c + b * rb, c - a * ra, c - b * rb]
    for s in (1, -1):                                                      # a horn: out, round, and up along the blade
        c = [g + x * s * r + u * k for r, k in ((half * .12, .2), (half * .72, -1.0), (half * 1.28, .7), (half * 1.42, 5.6))]; R = []
        for i, (ra, rb) in enumerate(((1.9, 1.9), (1.7, 1.6), (1.15, 1.1), (.08, .08))): d = unit(c[min(i + 1, 3)] - c[max(i - 1, 0)]); side = unit(np.cross(d, y)); R.append(ring(c[i], unit(side + y), unit(side - y), ra, rb))
        for i in range(3):
            for k in range(4):
                A, B, C_, D = R[i][k], R[i + 1][k], R[i + 1][(k + 1) % 4], R[i][(k + 1) % 4]; m = (A + B + C_ + D) / 4 - (c[i] + c[i + 1]) / 2; B2 = A + ((B - A) + (C_ - D)) / 2; w = (np.linalg.norm(D - A) + np.linalg.norm(C_ - B)) / 2 / np.linalg.norm(D - A); D2 = A + (D - A) * 1
                q = face(A, B2, None, D2, .82 + .15 * (m @ y > 0)); mid = (A + D) / 2; mid2 = (B + C_) / 2; e = (D - A); q.o = mid - e / 2; q.eu = mid2 - mid; q.ev = e
                if w < .97:                                                # it grows thinner: the paint leaves the corners out, a Quad is a parallelogram
                    W, H_ = q.tex.shape[:2]; ii, jj = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H_) + .5) / H_, indexing="ij"); q.tex[np.abs(jj - .5) > .5 * (1 - (1 - w) * ii) + .02] = np.nan
                q.n = unit(m); q.two = True; out.append(q)
    a, b, c_ = x * 1.9, u * 1.9, y * 2.1; box = [(c_, a, b, 1), (-c_, a, b, 1), (a, b, c_, 0), (-a, b, c_, 0), (b, a, c_, 0), (-b, a, c_, 0)]
    for n, e, f, eye in box: q = face(g + n - e - f, g + n + e - f, None, g + n - e + f, .86, eye); q.n = unit(n); q.two = True; out.append(q)
    M.B.quads += out
