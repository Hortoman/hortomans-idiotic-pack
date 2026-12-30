"""High to low, as film and games do it: the heavy body is the sculpt, a body of few faces wears its colours, its relief and its torn edges.
    with Tap() as tap: M = Heavy()                       remembers which faces came from which `loft` (a piece) and how each was cut
    H = Heavy_(tap.pieces, M.B.quads)                     the sculpt, ready to be asked by rays
    H.shell(pieces, sides, tol, ...) -> faces             one closed tube round one or several pieces: rings only where the outline needs them
    H.paint(faces) -> quads                               every texel shoots a ray at the axis and takes what it meets: colour, and how that spot looks at the light
    save(file, quads, mark), load(file) -> quads, mark
The light of ../ik/mesh.py `draw` (.62 + .44 n.L) is worked out for the fine face and for the plain one, and the difference is painted in."""
import math
import numpy as np
from scipy.ndimage import distance_transform_edt
import mesh
from mesh import Body, Quad, unit
class Tap:
    """while it is open, every piece of every Body is written down"""
    def __enter__(s):
        s.pieces, s.lofts, s.old = [], [], (Body.loft, Body.sheet, Body.face); lo, sh, fa = s.old
        def start(b, kind, name): s.pieces.append(dict(id=len(s.pieces), kind=kind, name=name, axis=None, K=[], q=[], bones=[]))
        name = lambda p: getattr(p, "__qualname__", "").split(".")[0]
        def loft(b, bone, pts, W, paint, *a, **k): start(b, getattr(paint, "kind", ""), name(paint)); p = s.pieces[-1]; P = lo(b, bone, pts, W, paint, *a, **k); p["axis"] = np.array(P, float); s.lofts.append(p["axis"]); start(b, "", "loose"); return P
        def sheet(b, bone, *a, **k): start(b, "sheet", "sheet"); sh(b, bone, *a, **k); start(b, "", "loose")
        def face(b, bone, K, *a, **k):
            n = len(b.quads); fa(b, bone, K, *a, **k)
            if len(b.quads) > n: s.pieces or start(b, "", "loose"); p = s.pieces[-1]; p["K"].append(np.array(K, float)); p["q"].append(b.quads[-1]); p["bones"].append(bone)
        Body.loft, Body.sheet, Body.face = loft, sheet, face; return s
    def __exit__(s, *a):
        Body.loft, Body.sheet, Body.face = s.old; out = []
        for p in s.pieces:                                          # a piece that runs over two bones becomes two
            for b in dict.fromkeys(p["bones"]): i = [j for j, c in enumerate(p["bones"]) if c == b]; out.append(dict(p, id=len(out), bone=b, K=[p["K"][j] for j in i], q=[p["q"][j] for j in i], bones=None))
        s.pieces = out
def light(n):
    """how the game's lamp stands for someone who looks at a face from in front of it"""
    z = np.array((n[0], 0, n[2])); z = z / np.linalg.norm(z) if np.linalg.norm(z) > .2 else np.array((0, 0, -1.)); y = np.array((0, 1., 0)); x = np.cross(y, z); L = -.25 * x + .8 * y + .5 * z; return L / np.linalg.norm(L)
class Heavy_:
    def __init__(s, pieces, quads):
        alive = {id(q) for q in quads}; s.pieces = pieces; Q = [q for p in pieces for q in p["q"]]; i = 0
        for p in pieces: p["i"] = np.arange(i, i + len(p["q"])); i += len(p["q"])
        s.o, s.eu, s.ev, s.n = (np.array([getattr(q, k) for q in Q], float) for k in ("o", "eu", "ev", "n")); s.a, s.b = s.eu / (s.eu ** 2).sum(1, keepdims=True), s.ev / (s.ev ** 2).sum(1, keepdims=True); s.two = np.array([q.two for q in Q]); s.res = np.array([q.res for q in Q], float)
        s.live = np.array([id(q) in alive and q.tex is not None for q in Q]); s.sh = np.array([q.tex.shape[:2] if l else (1, 1) for q, l in zip(Q, s.live)]); s.at = np.r_[0, np.cumsum(s.sh.prod(1))]; s.bone = np.array([q.bone for q in Q]); s.tex = np.concatenate([(q.tex if l else np.full((1, 1, 3), -1.)).reshape(-1, 3) for q, l in zip(Q, s.live)]).astype(np.float32); s.Q = Q
        for p in pieces:
            p["C"] = np.array([k.mean(0) for k in p["K"]]); p["area"] = float(sum(np.linalg.norm(np.cross(k[2] - k[0], k[3] - k[1])) / 2 for k in p["K"])); p["live"] = float(np.mean(s.live[p["i"]])); h = t = 0
            for k, q in zip(p["K"], p["q"]):                        # holes well inside the cut of a face: torn, not only trimmed
                if id(q) not in alive or q.tex is None: continue
                ni, nj = q.tex.shape[:2]; X = q.o + ((np.arange(ni) + .5) / ni)[:, None, None] * q.eu + ((np.arange(nj) + .5) / nj)[None, :, None] * q.ev; inn = np.ones((ni, nj), bool); m = k.mean(0)
                for a, b in zip(k, np.roll(k, -1, 0)):
                    e = np.cross(q.n, b - a); L = np.linalg.norm(e)
                    if L > .03: e = e / L; e = e if e @ (m - a) > 0 else -e; inn &= (X - a) @ e > .22
                h += (np.isnan(q.tex[..., 0]) & inn).sum(); t += inn.sum()
            p["torn"] = h > .03 * max(1, t)
    # ---- the plain body
    def shell(s, ps, m=5, tol=.3, axis=None, most=99, fit=.55, ends=(None, None), turn=None, res=None, dense=0, keep=None, wide=1.0, trim=.30, part=.16, least=.12, cap=(0, 0), full=None, most_=.9, tip=0.0, open_end=False):
        """m sides. tol: how far (units) the outline may stray before another ring is spent. fit: 0 corners on the sculpt, 1 faces on it. keep(centre, normal): which sides to make"""
        main = max(ps, key=lambda p: p["area"] if p["axis"] is not None else 0); A = np.array(main["axis"] if axis is None else axis, float); A = A[np.r_[True, np.linalg.norm(np.diff(A, axis=0), axis=1) > 1e-4]]
        w = np.array([(0, 0), (1, 0), (0, 1), (1, 1), (.5, 0), (.5, 1), (0, .5), (1, .5), (.5, .5)]); X = np.concatenate([k[0] * ((1 - w[:, :1]) * (1 - w[:, 1:])) + k[1] * (w[:, :1] * (1 - w[:, 1:])) + k[2] * w.prod(1, keepdims=True) + k[3] * ((1 - w[:, :1]) * w[:, 1:]) for p in ps for k in p["K"]])
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; D = np.diff(A, axis=0); L2 = (D ** 2).sum(1); tt = np.einsum("nsk,sk->ns", X[:, None] - A[None, :-1], D) / L2; e = 0 if len(ps) == 1 else 2.5; lo = np.where(np.arange(len(D)) == 0, -e / np.sqrt(L2), 0); hi = np.where(np.arange(len(D)) == len(D) - 1, 1 + e / np.sqrt(L2), 1); tc = np.clip(tt, lo, hi); d = np.linalg.norm(X[:, None] - A[None, :-1] - tc[..., None] * D[None], axis=-1); j = d.argmin(1); S = run[j] + tc[np.arange(len(X)), j] * np.sqrt(L2[j])
        a, b = max(S.min(), -ends[0] if ends[0] is not None else -9e9), min(S.max(), run[-1] + ends[1] if ends[1] is not None else 9e9); n = dense or max(3, min(40, len(A) + 2 * (len(ps) > 1))); G = np.unique(np.round(np.r_[a, np.clip(run, a, b), b], 3)) if len(ps) == 1 and not dense else np.linspace(a, b, max(n, 9)); G = G[np.r_[True, np.diff(G)[:-1] > min(.15, .02 * (b - a)), True]]
        at = lambda x: np.stack([np.interp(x, run, A[:, k]) for k in range(3)], 1) + np.minimum(0, x - run[0])[:, None] * unit(D[0]) + np.maximum(0, x - run[-1])[:, None] * unit(D[-1]); P = at(G); e = max(.25, .05 * (b - a)); T = unit(at(G + e) - at(G - e)); f = np.zeros_like(P); r = unit(X[0] - A[0]); r = r if abs(r @ T[0]) < .9 else np.roll(T[0], 1)
        for k in range(len(P)): r = unit(r - T[k] * (r @ T[k])); f[k] = r                      # carried along without winding
        g = np.cross(T, f); gap = np.r_[np.diff(G)[0], np.minimum(np.diff(G)[:-1], np.diff(G)[1:]) if len(G) > 2 else [], np.diff(G)[-1]] * (.52 if len(ps) == 1 else .8) * wide; Y = [np.nonzero(np.abs(S - x) <= max(q, 1e-3) + 1e-3)[0] for x, q in zip(G, gap)]; loc = []
        for k, y in enumerate(Y):
            if len(y) < 3: y = np.argsort(np.abs(S - G[k]))[:9]
            v = X[y] - P[k]; loc.append(np.stack((v @ g[k], v @ f[k]), 1))
        al = np.concatenate([l - l.mean(0) for l in loc]); c = np.cov(al.T); ew, ev = np.linalg.eigh(c); ph = math.atan2(ev[1, 1], ev[0, 1]) if ew[1] > 1.3 * ew[0] else 0.0
        if turn is not None: ph = turn
        R2 = np.array([[math.cos(ph), math.sin(ph)], [-math.sin(ph), math.cos(ph)]]); th = (np.arange(m) + .5) / m * 2 * np.pi; U = np.stack((np.sin(th), np.cos(th)), 1) if m != 3 else np.stack((np.sin(th), np.cos(th)), 1); V = np.empty((len(G), m, 3)); Cn = np.empty((len(G), 3)); k_ = (1 / math.cos(math.pi / m)) ** fit
        for k, l in enumerate(loc):
            l = l @ R2.T; h0, h1 = l.min(0), l.max(0); c, r = (h0 + h1) / 2, np.maximum((h1 - h0) / 2, .02); z = (l - c) / r; rad = np.clip((z @ U.T).max(0), .55, 1.42) * (k_ if m > 4 else 1); rad = np.where(rad * (1 if m > 4 else k_) > (1.42 if m > 3 else 1.9), 1.42 if m > 3 else 1.9, rad * (1 if m > 4 else k_)); q = (c + U * rad[:, None] * r) @ R2; V[k] = P[k] + q[:, :1] * g[k] + q[:, 1:] * f[k]; Cn[k] = V[k].mean(0)
        if len(ps) > 1 and len(G) > 4:                                                            # several pieces: calm the outline between slices
            Vc = V.copy(); V[1:-1] = Vc[1:-1] * .5 + (Vc[:-2] + Vc[2:]) * .25; Cn = V.mean(1)
        if tip: w0 = float(np.linalg.norm(V[0] - Cn[0], axis=1).mean()); V[-1] = Cn[-1] + (V[-1] - Cn[-1]) * max(1, tip * w0 / max(1e-6, float(np.linalg.norm(V[-1] - Cn[-1], axis=1).mean())))          # a blunt point: a straight side then has the belly of the curved one
        on = [0, len(G) - 1]
        for end in (0, 1):                                                                        # close an end like a ball, one ring more
            if not cap[end]: continue
            i = 0 if end == 0 else -1; r = float(np.linalg.norm(V[i] - Cn[i], axis=1).mean()); sg = -1 if end == 0 else 1; c = Cn[i] + T[i] * sg * r * .55 * cap[end]; v = c + (V[i] - Cn[i]) * .38; put_ = lambda A, x, i=end: np.concatenate((x[None], A) if i == 0 else (A, x[None])); V, Cn, T, G = put_(V, v), put_(Cn, c), put_(T, T[i]), np.r_[G[0] - r * .5, G] if end == 0 else np.r_[G, G[-1] + r * .5]; on = [0, len(G) - 1] + [k + (end == 0) for k in on if k not in (0, len(G) - 2)] + ([1] if end == 0 else [len(G) - 2]) + ([1] if cap[0] else [])
        on = sorted(set(on))
        while len(on) < min(most, len(G)):                                                       # another ring where the straight run is furthest from the truth
            I = np.array(sorted(on)); E = np.zeros(len(G))
            for i, k in zip(I[:-1], I[1:]):
                if k - i > 1: u = ((G[i + 1:k] - G[i]) / (G[k] - G[i]))[:, None, None]; E[i + 1:k] = np.linalg.norm(V[i + 1:k] - V[i] * (1 - u) - V[k] * u, axis=-1).mean(1)
            if E.max() < tol: break
            on.append(int(E.argmax()))
        I = sorted(on); bone = main["bone"]; src = np.concatenate([p["i"] for p in ps]); torn = any(p["torn"] for p in ps); res = res or float(np.median(s.res[src])); out = []
        for i, k in zip(I[:-1], I[1:]):
            for j in range(m):
                q = (j + 1) % m; K = np.array((V[i, j], V[i, q], V[k, q], V[k, j])); C = (Cn[i] + Cn[k]) / 2; d = np.array([unit(p - o - t * ((p - o) @ t)) for p, o, t in zip(K, (Cn[i], Cn[i], Cn[k], Cn[k]), (T[i], T[i], T[k], T[k]))])
                if keep is None or keep(K.mean(0), unit(K.mean(0) - C)): out.append(dict(bone=bone, K=K, C=C, D=d, src=src, torn=torn and not (cap[0] and i == 0 or cap[1] and k == len(G) - 1), res=res, full=None if open_end and k == I[-1] else full, most=most_, least=least, trim=trim, part=min(part, .1) if i in (0, I[-2]) and k in (I[1], I[-1]) else part, ids=[p["id"] for p in ps]))
        return out
    # ---- and what it wears
    def ask(s, O, D, far, src, both=False):
        """rays from O along -D: colour, normal, 0 nothing / 1 hit / 2 only something that was never painted / 3 only through a tear"""
        n = s.n[src]; dn = D @ n.T; w = np.einsum("mk,mk->m", s.o[src], n) - O @ n.T
        with np.errstate(all="ignore"): t = -w / dn
        ok = ((dn > .03) | ((s.two[src] | both) & (np.abs(dn) > .03))) & (t >= 0) & (t <= far[:, None]); k, m = np.nonzero(ok); T = np.full(dn.shape, np.inf); q = src[m]; X = O[k] - D[k] * t[k, m][:, None] - s.o[q]; u, v = (X * s.a[q]).sum(1), (X * s.b[q]).sum(1); inn = (u >= 0) & (u < 1) & (v >= 0) & (v < 1); k, m, q, u, v = k[inn], m[inn], q[inn], u[inn], v[inn]
        c = s.tex[s.at[q] + (u * s.sh[q, 0]).astype(int) * s.sh[q, 1] + (v * s.sh[q, 1]).astype(int)]; nan = np.isnan(c[:, 0]); state = np.zeros(len(O), int); state[k[nan]] = 3; k, m, q, c = k[~nan], m[~nan], q[~nan], c[~nan]; T[k, m] = t[k, m]; best = T.argmin(1); hit = np.isfinite(T[np.arange(len(O)), best]); col = np.full((len(O), 3), np.nan); N = np.zeros((len(O), 3)); C = np.zeros((*T.shape, 3), np.float32); C[k, m] = c; i = np.nonzero(hit)[0]; col[i] = C[i, best[i]]; N[i] = n[best[i]]; f = np.sign((N * D).sum(1)); N = N * np.where(f == 0, 1, f)[:, None]; state[i] = np.where(col[i, 0] < 0, 2, 1); return col, N, state
    def paint(s, faces, grow=.10, trim=.30, relief=.85):
        """faces -> quads. A corner that would stick out less than `trim` is filled, so that the face has no holes"""
        quads = []; s.lost = 0; s.of = {}
        for F in faces:
            if "quad" in F: quads.append(F["quad"]); continue
            a0, b0, b1, a1 = K = F["K"]; m0, m1 = (a0 + b0) / 2, (a1 + b1) / 2; l = unit(m1 - m0); w = (b0 - a0) + (b1 - a1)
            if np.linalg.norm(w) < 1e-6 or np.linalg.norm(m1 - m0) < 1e-6: continue
            w = unit(w - l * (w @ l)); n = np.cross(l, w); mid = (m0 + m1) / 2; n = -n if n @ (mid - F["C"]) < 0 else n; k = np.array([((p - mid) @ w, (p - mid) @ l) for p in K]); g = min(grow, .07 * float(np.linalg.norm(b0 - a0) + np.linalg.norm(b1 - a1)) / 2 + .02); W, H = np.abs(k).max(0) + g; res = F["res"]; ni, nj = max(1, round(2 * W * res)), max(1, round(2 * H * res))
            xs = np.sort([[k[0][0], k[3][0]], [k[1][0], k[2][0]]], axis=1); xs = xs[np.argsort(xs.mean(1))]; full = F.get("full"); L_, R_ = (-W, W) if full is None else (xs[0, 1] + (xs[0, 0] - xs[0, 1]) * full - g, xs[1, 0] + (xs[1, 1] - xs[1, 0]) * full + g)          # full: the box is as wide as the middle of a tapering side, not as its wide end, and then nothing has to be cut
            if full is not None and max(xs[0, 1] - xs[0, 0], xs[1, 1] - xs[1, 0]) * full > F.get("most", .9): L_, R_, full = -W, W, None
            ni = max(1, round((R_ - L_) * res)); Ux, Ty = np.meshgrid(L_ + (np.arange(ni) + .5) / ni * (R_ - L_), ((np.arange(nj) + .5) / nj * 2 - 1) * H, indexing="ij"); area = sum(k[i][0] * k[(i + 1) % 4][1] - k[(i + 1) % 4][0] * k[i][1] for i in range(4)); kk = k if area > 0 else k[::-1]; over = np.zeros(Ux.shape)
            for (x0, y0), (x1, y1) in zip(kk, np.roll(kk, -1, 0)):
                L = math.hypot(x1 - x0, y1 - y0)
                if L > .03: over = np.maximum(over, -((x1 - x0) * (Ty - y0) - (y1 - y0) * (Ux - x0)) / L)
            cut = over > max(g, .22 / res); cut &= full is None and over.max() > min(F.get('trim', trim), F.get('part', .16) * float(np.linalg.norm(b0 - a0) + np.linalg.norm(b1 - a1)))
            y0, y1 = (k[0][1] + k[1][1]) / 2, (k[2][1] + k[3][1]) / 2; v = np.clip((Ty - y0) / (y1 - y0), 0, 1); xa, xb = k[0][0] + (k[3][0] - k[0][0]) * v, k[1][0] + (k[2][0] - k[1][0]) * v; u = np.clip((Ux - xa) / np.where(np.abs(xb - xa) < 1e-6, 1e-6, xb - xa), 0, 1); P = mid + Ux[..., None] * w + Ty[..., None] * l; d = F["D"]; u_, v_ = u[..., None], v[..., None]
            D = unit((d[0] * (1 - u_) + d[1] * u_) * (1 - v_) + (d[3] * (1 - u_) + d[2] * u_) * v_ + n * .15) if not F.get("flat") else np.broadcast_to(n, P.shape); R = float(np.linalg.norm(K - F["C"], axis=1).mean()); up = F.get("up", .5 + .35 * R); O, D = (P + D * up).reshape(-1, 3), np.array(D).reshape(-1, 3); far = np.full(len(O), up + F.get("deep", 1.05 * R + .3)); col, N, st = s.ask(O, D, far, F["src"])
            for src in (F["src"], np.nonzero(s.bone == F["bone"])[0]):                                  # what the slanted ray missed: straight in, then whatever else the bone has there
                m = np.nonzero(st == 0)[0]
                if len(m) and not F.get("flat"): c2, n2, s2 = s.ask(P.reshape(-1, 3)[m] + n * .5, np.broadcast_to(n, (len(m), 3)), np.full(len(m), .5 + 1.1 * R), src); g2 = s2 == 1; col[m[g2]], N[m[g2]], st[m[g2]] = c2[g2], n2[g2], 1
            if cut.all() or (st == 1)[~cut.ravel()].mean() < F.get("least", .12): s.lost += 1; continue              # nothing painted under it: a face nobody sees
            L = light(n); lamp = lambda x: .62 + .44 * np.maximum(0, x @ L); f = np.clip(1 + relief * (lamp(N) / lamp(n) - 1), .60, 1.18); col = (col * f[:, None]).reshape(ni, nj, 3); st = st.reshape(ni, nj); good = st == 1
            j = distance_transform_edt(~good, return_distances=False, return_indices=True); col = col[j[0], j[1]]; hole = cut | ((st == 3) if F["torn"] else False) | ((st == 0) if F.get("flat") else False); hole &= hole.mean() > F.get('stray', .04); col = np.clip(col, 0, 255); col[hole] = np.nan
            if hole.all(): continue
            q = Quad(); q.o, q.eu, q.ev, q.f, q.bone, q.tex, q.n, q.res, q.two = mid + w * L_ - l * H, w * (R_ - L_), l * 2 * H, None, F["bone"], col.astype(np.float32), n, res, F.get("two", False); quads.append(q); s.of[id(q)] = F["ids"][0]
        return quads
    def carve(s, quads, eye, look_, r, far=11.0):
        """an eye must see what it saw before: where the sculpt left it open and a plain face now stands in the way, that spot is cut out"""
        side = unit(np.cross(look_, (.3, 1, .2))); up = np.cross(side, look_); W = [unit(look_ + side * a + up * b) for a in (-.8, -.4, 0, .4, .8) for b in (-.8, -.4, 0, .4, .8)]; n = 0
        for q in quads:
            if id(q) not in s.of or np.linalg.norm(q.o + (q.eu + q.ev) / 2 - eye) > far + 4: continue
            ni, nj = q.tex.shape[:2]; P = (q.o + ((np.arange(ni) + .5) / ni)[:, None, None] * q.eu + ((np.arange(nj) + .5) / nj)[None, :, None] * q.ev).reshape(-1, 3); k = np.nonzero(~np.isnan(q.tex[..., 0].ravel()) & (np.linalg.norm(P - eye, axis=-1) < far))[0]; src = np.nonzero((s.bone == q.bone) & s.live)[0]; free, met = np.zeros(len(k)), np.zeros(len(k))
            for d in W:                                                                             # d: from the eye to someone who looks at it
                v = P[k] - eye; a = v @ d; off = np.linalg.norm(v - a[:, None] * d, axis=1); m = np.nonzero((off < r * 1.03) & (a > 0))[0]
                if not len(m): continue
                back = np.sqrt(np.maximum(0, r * r - off[m] ** 2)) * .8; m, back = m[a[m] > back], back[a[m] > back]
                if len(m): L = far + 2 - back; O = P[k][m] + d * (far + 2 - a[m])[:, None]; st = s.ask(O, np.broadcast_to(d, O.shape), L - .05, src, True)[2]; met[m] += 1; free[m] += (st == 0) | (st == 3)
            cut = k[(met > 0) & (free >= .2 * met)]; q.tex.reshape(-1, 3)[cut] = np.nan; n += len(cut)
        return n
# ---- on disk: a palette and one byte a texel
def save(file, quads, mark=""):
    names = list(dict.fromkeys(q.bone for q in quads)); T = np.concatenate([q.tex.reshape(-1, 3) for q in quads]); nan = np.isnan(T[:, 0]); C = np.nan_to_num(T).astype(np.uint8); key = C[:, 0].astype(int) << 16 | C[:, 1].astype(int) << 8 | C[:, 2]; pal, ix = np.unique(key[~nan], return_inverse=True); I = np.full(len(key), 65535 if len(pal) > 255 else 255, np.uint16 if len(pal) > 255 else np.uint8); I[~nan] = ix
    np.savez_compressed(file, g=np.array([(q.o, q.eu, q.ev, q.n) for q in quads], np.float32), sh=np.array([q.tex.shape[:2] for q in quads], np.uint16), res=np.array([q.res for q in quads], np.float32), two=np.array([q.two for q in quads]), bone=np.array([names.index(q.bone) for q in quads], np.uint8), names=np.array(names), pal=pal.astype(np.uint32), ix=I, mark=np.array(mark))
def load(file):
    Z = np.load(file); pal = Z["pal"].astype(int); ix = Z["ix"]; no = 65535 if ix.dtype == np.uint16 else 255; pal = np.stack((pal >> 16, pal >> 8 & 255, pal & 255), 1).astype(np.float32); hole = ix == no; T = pal[np.where(hole, 0, ix)]; T[hole] = np.nan; names = [str(x) for x in Z["names"]]; at = 0; out = []
    for g, (ni, nj), r, t, b in zip(Z["g"].astype(float), Z["sh"].astype(int), Z["res"], Z["two"], Z["bone"]): q = Quad(); q.o, q.eu, q.ev, q.n = g; q.f, q.bone, q.tex, q.res, q.two = None, names[b], T[at:at + ni * nj].reshape(ni, nj, 3), float(r), bool(t); at += ni * nj; out.append(q)
    return out, str(Z["mark"])
