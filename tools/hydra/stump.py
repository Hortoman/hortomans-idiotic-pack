"""What is seen where a limb came off: raw end, bone in the middle. On the stump and on the piece that lies on the floor; hidden inside the joint as long as both are together."""
import numpy as np
def paint(n, seed, bone=False):
    r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2; d = np.hypot(x, y) / (n / 2); a = np.arctan2(y, x); edge = .93 + .07 * np.sin(a * 5 + seed) * np.cos(a * 3); t = np.zeros((n, n, 3)); g = r.normal(0, 1, (n, n)); fibre = np.sin(a * 17 + 4 * np.sin(d * 9 + seed)) * .5 + .5
    t[:] = np.array((122, 26, 28)) + (fibre * 46)[..., None] * (1, .35, .34) + g[..., None] * (9, 4, 4); t[d > .80] = np.array((196, 150, 138)) + g[d > .80][:, None] * 7; t[(d > .70) & (d <= .80)] = np.array((74, 12, 16)) + g[(d > .70) & (d <= .80)][:, None] * 5
    b = np.hypot(x - n * .06, y + n * .05) / (n / 2); t[b < .36] = np.array((214, 200, 168)) + g[b < .36][:, None] * 7; t[b < .17] = np.array((92, 22, 20)) + g[b < .17][:, None] * 6; t[(b >= .36) & (b < .44)] = (60, 10, 14); t[d > edge] = np.nan; return t
def disc(bone, c, d, r, seed):
    d = d / np.linalg.norm(d); u = np.cross(d, (0, 1., 0)); u /= np.linalg.norm(u); v = np.cross(d, u); n = max(8, int(round(2 * r))); return (bone, c - (u + v) * r, u * 2 * r, v * 2 * r, paint(n, seed), "stump")
def rag(bone, c, d, r, seed):
    """strips of hide and sinew that hang on after the cut"""
    q = np.random.default_rng(seed); d = d / np.linalg.norm(d); out = []; e = np.cross(d, (0, 1., 0)); e /= np.linalg.norm(e); f = np.cross(d, e)
    for i in range(3):
        a = i * 2.1 + seed; w = np.cos(a) * e + np.sin(a) * f; side = np.cross(d, w); n, m = 9, 6; t = np.zeros((n, m, 3)); t[:] = np.array((150, 60, 56)) + q.normal(0, 14, (n, m))[..., None]; t[:, 0] = t[:, -1] = (92, 20, 24); k = q.integers(3, n + 1, m); [t[k[j]:, j].fill(np.nan) for j in range(m)]; out.append((bone, c + w * r * .72 - side * 3, side * 6, d * 5.5, t, "stump"))
    return out
def caps(limbs):
    out = []
    for i, (n, s) in enumerate((("ar", "R"), ("ar", "L"), ("lg", "R"), ("lg", "L"))):
        sd, p, r = limbs[i][0][0], np.array(limbs[i][0][1], float) * (limbs[i][0][0], 1, 1), limbs[i][0][2]; up, dn = p[1] - p[0], p[2] - p[1]; up, dn = up / np.linalg.norm(up), dn / np.linalg.norm(dn)
        out += [disc(f"{n}1{s}", p[1] + up * 2.2, up, r[1] * .94, i), disc(f"{n}2{s}", p[1] - dn * 1.5, -dn, r[1] * .90, i + 7), *rag(f"{n}1{s}", p[1] + up * 1.5, up, r[1], i)]
    return out
