"""Many poses on one picture, quickly: dots of paint, no surfaces. For looking at my own work, not for him.  python3 sheet.py out.jpg [--yaw 40] 4a:walk:.0 4a:walk:.5 ..."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
import moves as V, attacks as A, limbs as LB, install as I
from stump import caps
_c = {}
def dots(step=2):
    if _c: return _c
    for b, o, eu, ev, t, part in V.RIG["faces"] + caps(V.RIG["limbs"]):
        h, w = t.shape[:2]; v, u = np.mgrid[0:h:step, 0:w:step]; q = t[v, u]; ok = ~np.isnan(q[..., 0]); n = np.cross(eu, ev); n = n / (np.linalg.norm(n) + 1e-9); _c.setdefault(b, []).append((o + ((u[ok] + .5) / w)[:, None] * eu + ((v[ok] + .5) / h)[:, None] * ev, q[ok], np.tile(n, (ok.sum(), 1))))
    for b in _c: _c[b] = [np.concatenate(z) for z in zip(*_c[b])]
    return _c
def hidden(b):
    e, m = I.split_(b); h = set()
    for i, n in enumerate(("arR", "arL", "lgR", "lgL")):
        if m >> i & 1: h |= {n[:2] + "2" + n[2], n[:2] + "3" + n[2]}
    return h
def draw(b, name, t, W=440, H=300, yaw=40, pitch=14, sc=.92, F=None):
    F = F or A.frames(b, name); j = min(len(F) - 1, round(t * V.FPS)); o = V.Pose(F[j]).bones(); info = A.M[b][name][3]; o = I.placed(o, info, j / V.FPS) if info.get("place") else o; h = hidden(b); P, C, N = [], [], []; shift = np.zeros(3)
    for k, (p, c, n) in dots().items():
        if k in h or b[0] == "R" and (k[-1] == "L" or k[:2] == "wt" or k == "lace") or b[0] == "L" and (k[-1] == "R" or k[:2] == "cd" or k == "lace") or k == "lace" and F[j][1 if 1 in F[j] else -1].lace < .5: continue
        R, q = o[k]; P.append(p @ R.T + q); C.append(c); N.append(n @ R.T)
    P, C, N = np.concatenate(P), np.concatenate(C), np.concatenate(N); a, e = math.radians(yaw), math.radians(pitch); f = np.array((-math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e))); r = np.cross((0, 1., 0), f); r /= np.linalg.norm(r); up = np.cross(f, r); im = np.full((H, W, 3), (214, 210, 204), np.uint8); c0 = np.array((0, 45, -30.))
    g = np.array([(x, 0, z) for x in range(-260, 261, 16) for z in np.arange(-300, 261, 2.)] + [(x, 0, z) for z in range(-300, 261, 16) for x in np.arange(-260, 261, 2.)], float); x, y = ((g - c0) @ r * sc + W / 2).astype(int), (H * .56 - (g - c0) @ up * sc).astype(int); ok = (x >= 0) & (x < W) & (y >= 0) & (y < H); im[y[ok], x[ok]] = (188, 184, 178)
    l = .62 + .38 * np.abs(N @ np.array((.35, .8, -.48))); C = np.clip(C * l[:, None] * np.where(P[:, 1:2] < -1.5, .4, 1), 0, 255); C[P[:, 1] < -1.5] = (30, 60, 220); d = (P - c0) @ f; k = np.argsort(d); x, y = ((P - c0) @ r * sc + W / 2).astype(int)[k], (H * .56 - (P - c0) @ up * sc).astype(int)[k]
    for dx, dy in ((1, 0), (0, 1), (0, 0)): X_, Y_ = x + dx, y + dy; ok = (X_ >= 0) & (X_ < W) & (Y_ >= 0) & (Y_ < H); im[Y_[ok], X_[ok]] = C[k][ok]
    q = Image.fromarray(im); ImageDraw.Draw(q).text((6, 4), f"{b} {name} {t:.2f}", fill=(0, 0, 0)); return q
def main():
    a = sys.argv[1:]; out = a.pop(0); yaw = 40.
    if a[0] == "--yaw": a.pop(0); yaw = float(a.pop(0))
    cache = {}; L = []
    for s in a: b, n, t = s.split(":"); F = cache.setdefault((b, n), A.frames(b, n)); L.append(draw(b, n, float(t), yaw=yaw, F=F))
    c = 4 if len(L) > 6 else 3 if len(L) > 2 else len(L); r = -(-len(L) // c); W, H = L[0].size; im = Image.new("RGB", (W * c, H * r)); [im.paste(q, (i % c * W, i // c * H)) for i, q in enumerate(L)]; im.save(out, quality=88)
if __name__ == "__main__": main()
