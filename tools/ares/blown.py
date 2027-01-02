"""Phase 2, Runaway Ares: the two pistons that kept his mouth shut are blown (his words, 2027-01-01, 07:37 and 08:18: "so the mouth pistons are visibly blown"). Same model: both states hang on it, and the game shows one of them.
    whole (phase 1)  jwc_ jwr_        blown (phase 2)  jbc_ the barrel, split open, swinging from the helm · jbr_ the rod, bent and snapped, on the jaw · jbo_ jbj_ oil and the marks of his own claws on helm and jaw"""
from armour import *
WHOLE, BLOWN = ("jwc_", "jwr_"), ("jbc_", "jbr_", "jbo_", "jbj_"); HANG = un(V(.48, -1., .02))
def scorched(tone=.60, end=None, far=6., rim=False):
    """iron that burst: clean above, black and blue from the heat towards the torn end (end: that point). rim: the torn lip, bright bare steel where it ripped"""
    def f(q):
        P = q.P; n = fb(P, 1.4, 811, 3) - .5; c, h, w = (rusted if LOOK[0] != 3 else oxide)(ramp(COLD, tone + .22 * n), .1 * n, P); k = sm(np.linalg.norm(P - end, axis=-1) + 2.4 * n, far, far * .25); c = mix(c, (34, 30, 31), k * .72); c = mix(c, (70, 78, 120), sm(np.abs(np.linalg.norm(P - end, axis=-1) + 1.5 * n - far * .8), 1.2, .2) * .45); c = mix(c, (150, 92, 48), sm(np.abs(np.linalg.norm(P - end, axis=-1) + 1.5 * n - far * 1.05), 1.0, .2) * .35)
        if rim: e = sm(q.v + .35 * n, .58, .86); c = mix(c, ramp(hx("2a2e33", "6b747c", "b9c2c7", "eef2f3"), .55 + .7 * n), e); w = w + .6 * e
        return c, h, w
    return paint_(f, 5.5, .15)
def bare(): return paint_(lambda q: (ramp(hx("2a2e33", "5b646c", "a8b2b8", "e6ecee"), .62 + .5 * (fb(q.P, .7, 817, 2) - .5) + .18 * np.cos(q.th * 2)), .1 * fb(q.P, .7, 817, 2), 1. + 0 * q.u), 5.5, .1)
def marks(c0, oil, claws):
    """what lies on the steel: oil that ran down from c0, and gouges where he clawed at it; everything else is a hole"""
    g = un(V(0, -.55, -1.)); x_ = V(0, 1., -.55) / 1.1413
    def f(q):
        P = q.P; d = P - c0; d = np.stack((d[..., 0] * 0, d[..., 1], d[..., 2]), -1); n = fb(P, 1.1, 821, 2) - .5; c = np.ones(P.shape) * np.array((15., 12, 10)); c = mix(c, (64, 46, 26), sm(fb(P, 1.8, 823, 2), .60, .74) * .5); wet = 1.5 + 0 * n
        run = sm(vn(P * (0, .10, 1), .85, 825), .44, .58) * sm(-d[..., 1], -1.2, .3) * sm(-d[..., 1] + 4.5 * (vn(P * (0, .02, 1), .9, 827) - .5), oil, oil * .55) * sm(np.abs(d[..., 2] + .5), 4.2, 2.6); pool = sm(np.hypot(d[..., 1] * .9, d[..., 2]) + 2.2 * n, 2.7, 2.2); see = (run > .5) | (pool > .5)
        if claws:
            a = d @ g; b = d @ x_ + .35 * np.sin(a * .45) + .15 * n; k = np.round((b - .4) / 1.55); e = np.abs(b - .4 - k * 1.55); on = (np.abs(k) <= 1.5) & (a > -5.5 + .9 * k) & (a < 7.5 - 1.1 * np.abs(k)); wd = .46 * np.clip(np.minimum(a + 6, 8 - a) / 4, .15, 1); cut = on & (e < wd); c = np.where(cut[..., None], ramp(hx("15171a", "2c3136", "59626a", "98a3a9"), np.clip(e / wd * 1.05 + .45 * n, 0, 1)), c); wet = np.where(cut, .9, wet); see = see | cut
        return c, .1 * n, wet, ~see
    return paint_(f, 6., .1)
def blown(S, B, a, b, r):
    """a, b: where the whole piston is held, on the helm and on the jaw (left side)"""
    d = un(b - a); L = np.linalg.norm(b - a); old = list(B.quads); steel = {id(q) for q in B.iron}; e1 = un(np.cross(HANG, V(0, 0, 1))); e2 = np.cross(HANG, e1); o = un(np.cross(d, np.cross(X_ := V(1, 0, 0), d))); S.torn = []
    for n, s in (("l", 1), ("r", -1)):
        M = np.array((s, 1., 1)); m = lambda p: V(*p) * M; pa, pb = m(a), m(b)
        for nm, par, p, t in (("jbc_", "mask", a, a + HANG), ("jbr_", "jaw", b, b - d), ("jbo_", "mask", a, a + HANG), ("jbj_", "jaw", b, b - d)): S.add(nm + n, par, m(p), m(t))
        S.torn.append(("jbc_" + n, HANG * M)); ln = L * .33
        B.loft("jbc_" + n, [m(a + HANG * t) for t in (-r * .9, -r * .85, ln * .80, ln * .82, ln)], [.3, 2.1 * r, 2.15 * r, 2.5 * r, 2.7 * r], scorched(end=m(a + HANG * ln)), sides=6, F=e1 * M, solid=False, cap=0)
        for k in range(6):                                                                             # the end: torn open into six tongues of steel, each bent out its own way
            t0, t1 = 2 * math.pi * (k - .5) / 6, 2 * math.pi * (k + .5) / 6; ring = lambda t, q, w: a + HANG * q + (e1 * math.cos(t) + e2 * math.sin(t)) * w; out = (2.0, 1.0, 2.7, 1.5, 2.4, .8)[k]; lg = (2.6, 2.2, 2.9, 2.5, 2.2, 1.9)[k]; tm = (t0 + t1) / 2
            K = [ring(t0, ln - .2, r * 1.32), ring(t1, ln - .2, r * 1.32), ring(tm + .16, ln + lg, r * 1.3 + out * r), ring(tm - .16, ln + lg, r * 1.3 + out * r)]; k0 = len(B.quads); put(B, "jbc_" + n, [m(x) for x in K], m(a + HANG * ln), scorched(.56, m(a + HANG * ln), 3.5, True)); [setattr(q, "two", True) for q in B.quads[k0:]]
        B.loft("jbr_" + n, [pb + m(d) * r * .9, pb + m(d) * r * .85, pb - m(d) * r * .7, pb - m(d) * r * .75], [.3, 1.9 * r, 1.9 * r, .5], iron(.5, 5), sides=5, F=m(o), solid=False)
        p1 = b - d * L * .20; p2 = p1 + un(-d * .35 + V(1, .10, .25)) * 3.0; p3 = p2 + un(V(.55, .75, .55)) * 2.3; B.loft("jbr_" + n, [pb, m(p1), m(p2), m(p3), m(p3 + un(V(.3, 1, .4)) * 1.5)], [1.15 * r, 1.15 * r, 1.0 * r, .8 * r, .08], bare(), sides=5, F=m(o), solid=False)                    # the rod: kinked outwards and snapped
        h0 = a + V(-.4, 1.2, 3.0); H = [h0, h0 + V(1.6, -.6, .6), h0 + V(2.3, -3.2, .9), h0 + V(1.5, -6.2, .2), h0 + V(2.2, -8.6, -1.2)]; B.loft("jbo_" + n, [m(p) for p in H], [1.0, 1.0, .95, .95, .9], soft(paint_(lambda q: (ramp(COLD, .16 + .07 * np.cos(q.s * 7)), .2 * np.cos(q.s * 7), .7 + 0 * q.s), 5, .1)), sides=5, F=(0, 0, -1), smooth=5, solid=False)                                                                      # the hose that fed it, torn off
        for k in range(3): B.loft("jbo_" + n, [m(H[-1]), m(H[-1] + un(V((.5, -.5, .1)[k], -1, (.2, .3, -.7)[k])) * (1.8, 1.5, 2.1)[k])], [.34, .1], bronze(.6), sides=3, solid=False)
        for bn, par, c, oil, cl, zr in (("jbo_", "mask", a, 10., True, 11.), ("jbj_", "jaw", b, 6., False, 8.)):
            pt = marks(c * M, oil, cl)
            for q in [q for q in old if id(q) in steel and q.bone == par and q.n[0] * s > .25]:
                K = [q.o, q.o + q.eu, q.o + q.eu + q.ev, q.o + q.ev]; P = np.array(K)
                if (P[:, 2].max() < c[2] - zr) or (P[:, 2].min() > c[2] + zr) or (P[:, 1].max() < c[1] - oil - 2) or (P[:, 0] * s).max() < 3: continue
                # only the part round the piston: the rectangle is cut down to what can be marked
                g = np.linspace(0, 1, 41); U, W = np.meshgrid(g, g, indexing="ij"); Q = q.o + U[..., None] * q.eu + W[..., None] * q.ev; near = (np.abs(Q[..., 2] - c[2]) < zr) & (Q[..., 1] > c[1] - oil - 2) & (Q[..., 1] < c[1] + 6)
                if near.sum() < 12: continue
                i, j = np.where(near); u0, u1, w0, w1 = g[i.min()], g[i.max()], g[j.min()], g[j.max()]; of = q.n * .10; K = [q.o + q.eu * x + q.ev * y + of for x, y in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))]; N0 = q.n.copy(); src = q
                def only(z, pt=pt, src=src):
                    """never beyond the steel below it: where that face has no paint, this has none"""
                    c_ = pt(z); t = src.tex
                    if t is None: src.tex = t = src.f() if src.src is None else None
                    if t is not None: d_ = z.P - src.o; x = np.clip((d_ @ src.eu / (src.eu @ src.eu) * t.shape[0]).astype(int), 0, t.shape[0] - 1); y = np.clip((d_ @ src.ev / (src.ev @ src.ev) * t.shape[1]).astype(int), 0, t.shape[1] - 1); c_ = c_.copy(); c_[np.isnan(t[x, y, 0])] = np.nan
                    return c_
                only.soil = .1; only.raw = getattr(pt, "raw", False); only.even = getattr(pt, "even", False); B.face(bn + n, K, sum(K) / 4 - N0 * 2, only, lambda u, v, N0=N0: NS(N=np.broadcast_to(N0, u.shape + (3,)).copy(), s=v, v=v, L=9., th=u, W=9., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 6., grow=0.)
def swing(S, P, t):
    """the burst barrels hang from their pins by their own weight, a little late"""
    for k, (nm, u0) in enumerate(getattr(S, "torn", ())):
        s = 1 if nm.endswith("l") else -1; d = un(V(s * .46, -1., .02 + .16 * math.sin(t * 4 * math.pi + k * 1.3) + .06 * math.sin(t * 10 * math.pi))); R = P.R["mask"]; v = R @ u0; c = float(v @ d); w = np.cross(v, d); K = np.array(((0, -w[2], w[1]), (w[2], 0, -w[0]), (-w[1], w[0], 0))); P.world(nm, (np.eye(3) + K + K @ K / max(1 + c, .05)) @ R)
def states(out):
    """for the page: the one model twice, each time with one state of the mouth, as the game will show it"""
    import json, shutil
    src = HERE / "models/game/hull"; G = json.loads((src / "ares_hull.geo.json").read_text()); A = json.loads((src / "ares_hull.animation.json").read_text())
    for nm, off, drop in (("war", BLOWN, ("idle_loose", "roar", "skewer", "devour")), ("runaway", WHOLE, ("idle",))):
        d = Path(out) / nm; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); g = json.loads(json.dumps(G)); a = json.loads(json.dumps(A))
        for b in g["minecraft:geometry"][0]["bones"]: b["name"].startswith(off) and b.pop("cubes", None)
        a["animations"] = {k.replace("idle_loose", "idle"): v for k, v in a["animations"].items() if k.split(".")[-1] not in drop}; (d / f"ares_{nm}.geo.json").write_text(json.dumps(g)); (d / f"ares_{nm}.animation.json").write_text(json.dumps(a)); shutil.copy(src / "ares_hull.png", d / f"ares_{nm}.png")
if __name__ == "__main__": import sys; states(sys.argv[1])
