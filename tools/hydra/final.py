"""The hydra as it goes to the game: one body for every phase, only faces that are ever seen, one sheet of paint. python3 final.py -> pictures/final_<n>.jpg, sheet.png and a check
Last coat (`Final`): wounds and rust round the stakes, skin that runs along the neck, shade where one part meets another (`shade`), one grade over head and body (`grade`)."""
import math, sys, pickle
import numpy as np
from numba import njit, prange
from numba.typed import List
from scipy.ndimage import gaussian_filter, zoom
from PIL import Image, ImageDraw
import twins as T, hydra as Y, unborn as U, head as H, changes as C
from head import fb, vein, sm, mix, ramp, FT, HERE
from hydra import view, man, lift, heads, opened
W, HH = 2048, 1024
RES = dict(body=3.1, leg=3.1, cord=2.6, cut=4.1, chest=3.0, bone=4.3, rib=4.0, stake=2.8, staple=2.4)
@njit(parallel=True, fastmath=True, cache=True)
def _rays(P, N, own, A, E1, E2, grp, D, far):
    out = np.zeros(len(P), np.float32)
    for i in prange(len(P)):
        n = N[i]; t = np.array((0., 1., 0.)) if abs(n[1]) < .8 else np.array((1., 0., 0.)); x = np.cross(n, t); x /= np.sqrt((x * x).sum()); y = np.cross(n, x); s = 0.
        for k in range(len(D)):
            dx = x[0] * D[k, 0] + y[0] * D[k, 1] + n[0] * D[k, 2]; dy = x[1] * D[k, 0] + y[1] * D[k, 1] + n[1] * D[k, 2]; dz = x[2] * D[k, 0] + y[2] * D[k, 1] + n[2] * D[k, 2]; best = far
            for j in range(len(A)):
                if own[i, 0] == grp[j, 0] or (own[i, 1] != 0 and own[i, 1] != grp[j, 1]): continue
                e1x, e1y, e1z = E1[j]; e2x, e2y, e2z = E2[j]; px = dy * e2z - dz * e2y; py = dz * e2x - dx * e2z; pz = dx * e2y - dy * e2x; det = e1x * px + e1y * py + e1z * pz
                if abs(det) < 1e-9: continue
                tx, ty, tz = P[i, 0] - A[j, 0], P[i, 1] - A[j, 1], P[i, 2] - A[j, 2]; u = (tx * px + ty * py + tz * pz) / det
                if u < 0 or u > 1: continue
                qx = ty * e1z - tz * e1y; qy = tz * e1x - tx * e1z; qz = tx * e1y - ty * e1x; v = (dx * qx + dy * qy + dz * qz) / det
                if v < 0 or u + v > 1: continue
                d = (e2x * qx + e2y * qy + e2z * qz) / det
                if 0.02 < d < best: best = d
            s += 1 - best / far
        out[i] = s / len(D)
    return out
class Final(T.Twins):
    def __init__(s):
        s.real = None; s.holes = []; s.hidden = set(); s.laced = True; super().__init__("A", heads()["split"]); s.shade(); s.grade()
    # ---- paint
    def where(s, P):
        if s.real is not None and s.real.shape == P.shape: P = s.real
        d, i = s.tree.query(np.stack((P[..., 2], P[..., 1]), -1)); q = s.SP[i]; dz, dy = P[..., 2] - q[..., 0], P[..., 1] - q[..., 1]; T_ = s.T[i]; return np.clip(s.S[i] + dz * T_[..., 0] + dy * T_[..., 1], 0, s.len), -dz * T_[..., 1] + dy * T_[..., 0], q
    def quad(s, K, NK, paint, part, side, res=3, *a, **k):
        if part in ("bone", "rib", "chest") and s.dry is None: K = s.within(K, .84 if part != "chest" else .90)
        n = len(s.q); super().quad(K, NK, paint, part, side, RES.get(part, res), *a, **k)
        if len(s.q) > n: q = s.q[-1]; q.n = np.array(NK, float).mean(0); q.n /= np.linalg.norm(q.n) + 1e-9
    def tube(s, As, n, paint, res):
        """pieces with different numbers of sides never meet exactly: neck and tail reach a little into the body, so no crack shows the inside"""
        As = np.array(As, float)
        if As[0] == 0: As[-1] += 5
        elif n == 8: As[0] -= 5
        return super().tube(As, n, paint, res)
    def within(s, K, k):
        """nothing of the inside may leave the hide when the body is shut: the hide is narrower above and below its middle than at it"""
        K = np.array(K, float); a, h, z = s.where(K)
        for v in range(len(K)):
            lim, lo, hi = 1e9, -1e9, 1e9
            for a_ in (a[v] - 5, a[v], a[v] + 5):                                  # the real outline has corners, and its rings stand apart
                n = 10 if a_ < s.c0 - 6 else 14 if a_ < s.c1 + 14 else 8; c, u, t, _ = s.frame(np.clip(a_, 0, s.len)); R = s.ring(np.clip(a_, 0, s.len), np.arange(n // 2 + 1) / n * 2 * np.pi); y = (R - c) @ u; o = np.argsort(y); hv = np.clip(h[v], y.min() * .9, y.max() * .9); lim = min(lim, np.interp(hv, y[o], np.abs(R[o, 0]))); lo, hi = max(lo, y.min() * .84), min(hi, y.max() * .84)
            kk = k if a[v] > s.c0 + 8 else min(k, .78); K[v, 0] = np.clip(K[v, 0], -lim * kk, lim * kk); d = np.clip(h[v], lo, hi) - h[v]
            if d: T_ = s.T[int(np.argmin(np.abs(s.S - a[v])))]; K[v] += d * np.array((0, T_[0], -T_[1]))
        return K
    def limb_(s, P, r, n, paint, sd, res, part="leg"):
        if part == "stake" and len(P) == 2 and s.dry is None and r[0] < 3: s.holes.append((np.array(P[0]) + (np.array(P[1]) - P[0]) * .16, sd))
        super().limb_(P, r, n, paint, sd, res, part)
    def skin_(s, P, N, u, v_, limb=False):
        if limb or s.real is not None: c, h, w = super().skin_(P, N, u, v_, limb)
        else:
            a, hh, q = s.where(P); k = sm(a, s.c0 + 12, s.c0 - 16); c, h, w = super().skin_(P, N, u, v_)
            if k.max() > 0:                                                       # on the neck grain, runs and veins follow the neck, not the floor
                s.real = P
                try: c2, h2, w2 = super().skin_(np.stack((P[..., 0], 52 + a, hh - 131), -1), N, u, v_)
                finally: s.real = None
                c = c * (1 - k[..., None]) + c2 * k[..., None]; h = h * (1 - k) + h2 * k; w = w * (1 - k) + w2 * k; g = c.mean(-1, keepdims=True); pale = k[..., None] * sm(g, 62, 112); c = mix(c, (g + (c - g) * .72) * (1.10, 1.075, 1.02), pale[..., 0])      # he wants it pale: only what is not wound
        fine = fb(P, 1.05, 1201, 3); pore = sm(fb(P, .75, 1203, 2), .60, .74); c = c * (1 + .10 * (fine - .5) - .07 * pore)[..., None]; h = h + .28 * (fine - .5) - .20 * pore        # pores, close up
        thin = sm(fb(P, 21, 1205, 3), .50, .66); c = mix(c, c * (1.06, .90, .88), thin * .8); cold = sm(fb(P, 27, 1207, 3), .55, .70); c = mix(c, c * (.86, .90, 1.0), cold * .7)                         # warm where blood is near, cold where it is not
        if not limb and s.holes:
            nn = fb(P, 4.5, 1209, 3) - .5
            for B, sd in s.holes:
                if not (np.sign(P[..., 0]) == sd).any(): continue
                Q = P * (sd, 1, 1); d = np.linalg.norm(Q - B, axis=-1) + nn * 3.4; near = d < 40
                if not near.any(): continue
                rim = np.exp(-((d - 4.6) / 1.0) ** 2); c = mix(c, (112, 34, 30), sm(d, 9.5, 4.8) * .75); c = mix(c, (212, 176, 140), rim * .6); c = mix(c, (26, 8, 8), sm(d, 4.0, 3.0)); h = h + 1.2 * rim - 1.6 * sm(d, 4.0, 3.0)
                out = Q[..., 0] - B[0]; along = np.abs(Q[..., 2] - B[2] + nn * 3); L = 20 + 9 * math.sin(B[2] * 1.7 + sd); run = sm(along, 2.9, 1.0) * sm(out + (B[1] - Q[..., 1]) * .8, 1, 4) * sm(out + (B[1] - Q[..., 1]) * .8, L * 1.4, L * .5) * near; c = mix(c, (104, 48, 26), run * .55); c = mix(c, (84, 16, 16), run * sm(along, 1.7, .5) * .75); w = w + .5 * run
        return c, h, w
    def shade(s):
        """where a limb meets the flank, a tooth its gum, an iron the hide: less sky, darker and redder"""
        qs = [(i, q) for i, q in enumerate(s.q) if not q.part.startswith("head")]; tri = []; grp = []
        for i, q in qs:
            for t in ((0, 1, 2), (0, 2, 3)): tri.append(q.K[list(t)]); grp.append((i, q.side))
        tri = np.array(tri); g = np.random.default_rng(2); r1, r2 = (np.arange(40) + .5) / 40, g.random(40); D = np.stack((np.sqrt(r1) * np.cos(2 * np.pi * r2), np.sqrt(r1) * np.sin(2 * np.pi * r2), np.sqrt(1 - r1)), -1); P, N, own, sh = [], [], [], []
        for i, q in qs:
            n = [int(np.clip(round(x / 3.0), 2, 9)) for x in (np.linalg.norm(q.K[1] - q.K[0]) + 1, np.linalg.norm(q.K[3] - q.K[0]) + 1)]; u, v = np.meshgrid(np.linspace(.04, .96, n[0]), np.linspace(.04, .96, n[1]), indexing="ij"); u, v = u[..., None], v[..., None]; p = (q.K[0] * (1 - u) + q.K[1] * u) * (1 - v) + (q.K[3] * (1 - u) + q.K[2] * u) * v; gn = np.cross(q.K[2] - q.K[0], q.K[3] - q.K[1]); gn /= np.linalg.norm(gn) + 1e-9; gn = gn if gn @ q.n > 0 else -gn; P.append((p + gn * .35).reshape(-1, 3)); N.append(np.broadcast_to(gn, P[-1].shape)); own.append(np.tile((i, q.side if q.part in ("cut", "chest", "bone", "rib") else 0), (len(P[-1]), 1))); sh.append(n)
        o = _rays(np.concatenate(P), np.concatenate(N).copy(), np.concatenate(own), tri[:, 0].copy(), tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0], np.array(grp), D, 15.0); k = 0
        for (i, q), n in zip(qs, sh):
            m = n[0] * n[1]; f = o[k:k+m].reshape(n); k += m; a, b = q.tex.shape[:2]; f = H.map_coordinates(f, np.meshgrid(np.linspace(0, n[0] - 1, a), np.linspace(0, n[1] - 1, b), indexing="ij"), order=1); f = np.clip(f, 0, .50 if q.part == "leg" else .85)[..., None]; hole = q.tex[..., 0] < 0; q.tex = (q.tex * (1 - f * np.array((.62, .84, .86)))).astype(np.float32); q.tex[hole] = -1
    def grade(s):
        """the same last glaze on everything: a little sharper, deeper darks that lean to old blood, lights that lean to wax"""
        for q in s.q:
            t = q.tex; hole = t[..., 0] < 0; f = np.where(hole[..., None], t[~hole].mean(0) if (~hole).any() else 0, t); 
            if min(t.shape[:2]) > 5: f = f + (f - gaussian_filter(f, (1.1, 1.1, 0))) * .38
            l = np.clip(f.mean(-1, keepdims=True) / 255, 0, 1); f = f * (.80 + .34 * sm(l, .10, .62)); f = f * (1 + (np.array((1.05, .93, .92)) - 1) * (1 - sm(l, .05, .45)) + (np.array((1.02, 1.0, .955)) - 1) * sm(l, .45, .85)); g = f.mean(-1, keepdims=True); f = g + (f - g) * 1.08; t = np.clip(f, 0, 255).astype(np.float32); t[hole] = -1; q.tex = t
        s.raw_head = [(r[0], q.tex, r[2], r[3]) for q, r in zip(s.head, s.raw_head)]
    # ---- only what is seen
    def pose(s, *a, **k):
        out = super().pose(*a, **k)
        for i, q in enumerate(out): q.n = i
        shut = not isinstance(a[0], dict)                                          # laces hold only while the body is whole
        return [q for q in out if q.n not in s.hidden and (shut or q.part != "lace")]
    def stances(s):
        o = opened(); return [s.pose(U.WAIT, U.LEGS), s.pose(U.LYING, U.DOWN, jaw=5, dead=U.DEADDOWN, cord=U.CORDDOWN), s.pose(o, C.shifted(U.LEGS, o, [(0,)] * 20), jaw=22), s.pair(("look", .75), ("grab", -.9), {1: 24, -1: 34}), s.pair(("drop", .4), ("look", 1.2), {1: 30, -1: 14})]
    def prune(s):
        """draws every stance from 28 sides; what never shows a fiftieth of itself goes"""
        n = len(s.q); best = np.zeros(n + 9); N = 620
        for qs in s.stances():
            allK = np.concatenate([q.K for q in qs]); mid = (allK.min(0) + allK.max(0)) / 2; R = np.linalg.norm(allK - mid, axis=1).max(); f = N * .48 / R; area = np.array([np.linalg.norm(np.cross(q.K[2] - q.K[0], q.K[3] - q.K[1])) / 2 for q in qs]) * f * f
            for pt in (-55, -15, 18, 55):
                for yw in range(0, 360, 45 if abs(pt) == 55 else 40):
                    im = np.zeros((N, N, 3), np.float32); zb = np.zeros((N, N)); cam = H.rot(yw, pt)
                    for q in qs:
                        c = (q.K - mid) @ cam.T; Z = 1500 - c[:, 2]; X, Y_ = N / 2 + c[:, 0] * f * 1500 / Z, N / 2 - c[:, 1] * f * 1500 / Z; t = np.full((2, 2, 3), q.n + 1., np.float32) if (q.tex[..., 0] >= 0).all() else np.where(q.tex < 0, -1, q.n + 1.).astype(np.float32)
                        for I in ((0, 1, 2), (0, 2, 3)): i = np.array(I); H._tri(im, zb, X[i], Y_[i], 1 / Z[i], np.array((0, 1, 1, 0.))[i], np.array((0, 0, 1, 1.))[i], t, 1.0)
                    cnt = np.bincount(np.round(im[..., 0]).astype(int).ravel(), minlength=n + 10)[1:]
                    for q, a in zip(qs, area): best[q.n] = max(best[q.n], cnt[q.n] / max(a, 3))
        s.hidden = {i for i in range(n) if best[i] < .02}; return len(s.hidden)
    # ---- one sheet
    def alive(s): return [(i, q) for i, q in enumerate([q for q in s.q if not q.part.startswith("head")] + list(s.head)) if i not in s.hidden]
    def pack(s):
        """shelves, tallest first; if it does not fit, everything a little coarser. what the game will read is what is drawn from here on"""
        L = s.alive(); k = 1.0
        while True:
            it = []
            for i, q in L: a, b = q.tex.shape[:2]; a, b = max(1, round(a * k)), max(1, round(b * k)); it.append((min(a, b), max(a, b), a > b, i, q))
            it.sort(key=lambda x: (-x[0], -x[1])); sky = np.zeros(W, int); place = {}; ok = True
            for h, w, turn, i, q in it:                                            # skyline: the lowest place that is wide enough
                m = np.lib.stride_tricks.sliding_window_view(sky, w).max(1); x = int(m.argmin()); y = int(m[x])
                if y + h > HH: ok = False; break
                sky[x:x+w] = y + h; place[i] = (x, y, w, h, turn)
            if ok: break
            k *= .985
        sheet = np.zeros((HH, W, 4), np.uint8); used = 0
        for h, w, turn, i, q in it:
            t = q.tex if k == 1 else resize(q.tex, h if not turn else w, w if not turn else h); u = t if not turn else t.transpose(1, 0, 2); x, y = place[i][:2]; al = u[..., 0] >= 0; sheet[y:y+h, x:x+w, :3] = np.clip(np.round(u), 0, 255); sheet[y:y+h, x:x+w, 3] = al * 255; back = sheet[y:y+h, x:x+w, :3].astype(np.float32); back[~al] = -1; q.tex = np.ascontiguousarray(back if not turn else back.transpose(1, 0, 2)); used += w * h
        s.raw_head = [(r[0], q.tex, r[2], r[3]) for q, r in zip(s.head, s.raw_head)]; s.place = place; return Image.fromarray(sheet, "RGBA"), k, used / (W * HH)
def resize(t, a, b):
    """average down, keep holes hard"""
    hole = (t[..., 0] < 0).astype(np.float32); m = 1 - hole; g = np.meshgrid((np.arange(a) + .5) * t.shape[0] / a - .5, (np.arange(b) + .5) * t.shape[1] / b - .5, indexing="ij"); f = lambda z: H.map_coordinates(z, g, order=1, mode="nearest"); w = f(m); c = np.stack([f(np.where(hole > 0, 0, t[..., i])) for i in range(3)], -1) / np.maximum(w, 1e-3)[..., None]; c[w < .5] = -1; return c.astype(np.float32)
def main():
    b = Final(); n = len(b.q); cut = b.prune(); im, k, full = b.pack(); im.save(HERE / "sheet.png", optimize=True); print(f"faces {n} -> {n - cut}; sheet {W} x {HH}, scale {k:.3f}, {full:.0%} full", b.check(), flush=True); pickle.dump((b.hidden, b.place), open("/tmp/final_pack.pkl", "wb")); draw(b)
def draw(b, only=None):
    o = opened(); wait = b.pose(U.WAIT, U.LEGS); down = b.pose(U.LYING, U.DOWN, jaw=5, nod=4, dead=U.DEADDOWN, cord=U.CORDDOWN); opn = b.pose(o, C.shifted(U.LEGS, o, [(0,)] * 20), jaw=10); look = b.pair(("look", .75), ("grab", -.9), {1: 24, -1: 34})
    V = [(1, "waiting", view(wait, [man(82, -128)]), 860, (180, 4, 4.1, (0, 86, -60)), 700), (2, "waiting, side", view(wait, [man(82, -128)]), 660, (90, 6, 3.05, (0, 82, 0)), 1100), (3, "head and neck", view(wait), 800, (152, 6, 8.0, (0, 108, -84)), 700), (4, "back, stakes and hide", view(down, [lift(man(-6, -118), 24)]), 760, (128, 34, 5.0, (0, 20, -20)), 900), (5, "open", view(opn, [man(108, -96)]), 780, (180, 17, 3.7, (0, 58, -40)), 600), (6, "the hollow", view(opn), 860, (180, 26, 7.4, (0, 46, -40)), 600), (7, "the twins", view(look, [man(-28, -205)]), 860, (180, 7, 3.7, (0, 72, -70)), 800), (8, "back and neck of one twin", view([q for q in look if q.side == 1]), 800, (318, 33, 5.0, (72, 88, -26)), 700)]
    for n, t, v, h, (yw, pt, sc, at), dist in V:
        if only and n not in only: continue
        p = H.shot(v, 1200, h, yw, pt, sc, at, dist=dist); ImageDraw.Draw(p).text((18, 12), t, font=FT(22), fill=(206, 200, 188)); p.save(HERE / "pictures" / f"final_{n}.jpg", quality=90)
if __name__ == "__main__": main()
