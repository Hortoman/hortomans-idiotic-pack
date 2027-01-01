"""Ares under iron, three directions for him to choose from (2027-01-01, 05:43: "less plates and more mechanic exoskeleton"). Each is a machine that explains itself: what carries, what turns, what pushes.
    frame   an open cage: one spine rail, hoops, a girder along every limb, a hinge at every joint
    hull    a sealed machine: one casting for each part of the body, tubes that slide into each other, ball turrets at the shoulders
    rams    hydraulics: thick ribs on a spine of blocks, cuffs on the limbs, and pistons where muscles would pull
A piston (ram) is real: barrel on one bone, rod on the other, both turned towards each other by moves.pose.        python3 moves.py frame hull rams [write]"""
from armour import *
X = V(1, 0, 0); STEEL = hx("1a1d21", "3a4046", "6b737a", "a2abb1", "d4dade", "f4f8fa")
T_, _, _ = TRUNK; ZT = [p[2] for p in T_]; CUM = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(T_, float), axis=0), axis=1))]; LZ = lambda z: float(np.interp(-z, [-a for a in ZT], CUM / CUM[-1]))
def surfaces():
    return NS(tr=axis(T_, (0, 1, 0), "core"), nk=axis(NZ, (0, 1, 0), "core"), tl=axis(TAIL, (0, 1, 0), "core", 12), sh=axis([(7.6, 49.0, -8.2), (11.2, 43.4, -12.4), (15.0, 36.6, -9.6)], X, "all", 15), ar=axis([(13.4, 40, -12.4), (15.4, 36.4, -9.6), (18.2, 32.0, -4.0), (21.6, 27.2, 2.6)], X, "limbs", 13), fo=axis([(21.5, 27, 2.4), (21.0, 24.4, .2), (19.8, 19.6, -3.8), (18.2, 14.6, -8.0), (17.2, 11.4, -10.8)], X, "limbs", 11),
              th=axis([(7.4, 33.4, 33.4), (8.4, 31.2, 32.4), (10.4, 26.0, 29.2), (11.9, 21.0, 25.8), (12.7, 17.9, 23.6)], X, "limbs", 13), si=axis([(12.5, 18.4, 24.6), (12.4, 16.6, 27), (11.9, 13.8, 30.6), (11.0, 10.7, 34.4)], X, "limbs", 8), ft=axis([(11.0, 10.6, 34.3), (11.5, 3.6, 27.9)], X, "limbs", 7))
def bar(B, bone, p, q, w, h, out=X, paint=None, both=True, h1=None, side=None):
    """a straight beam from p to q: w thick along `out`, h high across it"""
    p, q = V(*p), V(*q); d = un(q - p); o = un(V(*out) - d * (V(*out) @ d)); m = np.cross(d, o); h1 = h1 or h; paint = paint or cast(.50, web=True); side = side or cast(.44, "side"); mid = (p + q) / 2; C = [[c + o * (w / 2 * a) + m * (hh / 2 * b) for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for c, hh in ((p, h), (q, h1))]
    for s in (1, -1) if both else (1,):
        bn = bone + ("l" if s > 0 else "r") if bone.endswith("_") else bone
        for k in range(4): j = (k + 1) % 4; put(B, bn, [C[0][k], C[0][j], C[1][j], C[1][k]], mid, paint if k == 0 else side, s)
        for c in C: put(B, bn, c, mid, side, s)
def hubcap(c, r, tone=.50):
    """the face of a round casting: a turned ring, a circle of bolts"""
    base = cast(tone, "side")
    def f(q):
        a, h, w = raw_(q); d = q.P - c; rr = np.sqrt((d ** 2).sum(-1)); an = np.arctan2(d[..., 1], d[..., 2]); g = sm(np.abs(rr - .66 * r), .16, .04); a = a * (1 - .55 * g[..., None]); k = np.mod(an / (2 * np.pi) * 8, 1) - .5; b = np.hypot(k * 2 * np.pi / 8 * .82 * r, rr - .82 * r); a = mix(a, (16, 18, 21), sm(np.abs(b - .34), .13, .03) * .8); a = mix(a, (140, 148, 154), sm(b, .30, .16) * .5); a = mix(a, (160, 168, 174), sm(np.abs(rr - .96 * r), .3, .05) * .5); return a, h - .5 * g + .4 * sm(b, .32, .2), w
    def raw_(q): return base.raw_look(q)
    return paint_(f, 5., .2, .1)
def disc(B, bone, c, r, t, ax=X, n=8, both=True, hub=.42, tone=.50):
    """a hinge: a round casting whose axis runs through the joint"""
    c, ax = V(*c), un(V(*ax)); e1 = un(np.cross(ax, V(0, 1, .01))); e2 = np.cross(ax, e1); R = [e1 * math.cos(2 * math.pi * (k + .5) / n) + e2 * math.sin(2 * math.pi * (k + .5) / n) for k in range(n)]; rim = cast(tone - .06, "side")
    for s in (1, -1) if both else (1,):
        bn = bone + ("l" if s > 0 else "r") if bone.endswith("_") else bone
        for k in range(n): j = (k + 1) % n; put(B, bn, [c + R[k] * r, c + R[j] * r, c + R[j] * r * .93 + ax * t, c + R[k] * r * .93 + ax * t], c, rim, s)
        cap = hubcap(c + ax * t if s > 0 else (c + ax * t) * (-1, 1, 1), r * .93, tone); F = [c + x * r * .93 + ax * t for x in R]
        for a in range(0, n - 2, 2): put(B, bn, [F[0], F[a + 1], F[a + 2], F[(a + 3) % n]], c, cap, s)
    if hub: disc(B, bone, c + ax * t, r * hub, t * .7, ax, 6, both, 0, tone + .05)
def hoop(B, bone, surf, s, width, TH, off=.5, thick=1.5, both=True, tone=.50, closed=False):
    """a flat bar bent round the body: outer face and two edges"""
    Ls = np.linalg.norm(surf.mid(1.) - surf.mid(0.)) if not hasattr(surf, "L") else surf.L; e = width / 2 / Ls; top, side = cast(tone), cast(tone - .06, "side"); mid = surf.mid(s); O = [[surf(s + k * e, t, off + thick) for t in TH] for k in (-1, 1)]; I = [[surf(s + k * e, t, off - .6) for t in TH] for k in (-1, 1)]; n = len(TH)
    for sg in (1, -1) if both else (1,):
        bn = bone + ("l" if sg > 0 else "r") if bone.endswith("_") else bone
        for k in range(n if closed else n - 1):
            j = (k + 1) % n; put(B, bn, [O[0][k], O[0][j], O[1][j], O[1][k]], mid, top, sg)
            for a in (0, 1): put(B, bn, [I[a][k], I[a][j], O[a][j], O[a][k]], (O[0][k] + O[1][j]) / 2, side, sg)
        if not closed:
            for k in (0, n - 1): put(B, bn, [I[0][k], O[0][k], O[1][k], I[1][k]], (O[0][1 if k == 0 else n - 2] + O[1][1 if k == 0 else n - 2]) / 2, side, sg)
def shell(B, bone, surf, S, off, A, both=True, tone=.50, lift=None, lips=(1, 1), web=False, flute=None, points=(0., 0.)):
    """one casting all the way round: stations S with their distance from the body, corners at the angles A; lift(station, angle): ridges; lips: closed down to the body at its ends. flute (up, down): every second corner is a ridge, the one between a fold; points: how much further the ridges reach at the two ends, in units, so that the rim is a row of points"""
    lk = LOOK[0] if flute else 0; pat = None; S, off = list(S), list(off)
    if lk == 1: flute, points, off = (flute[0] * 1.75, flute[1] * 1.9), tuple(x * 1.4 for x in points), [o + .5 for o in off]
    if lk == 2:          # every piece has a waist and opens like a bell to where it stands free
        lo_, hi_ = (0, 1) if off[-1] >= off[0] and points[1] >= points[0] else (1, 0)
        if len(S) == 2: S, off = [S[0], S[0] + (S[1] - S[0]) * (.56 if hi_ else .44), S[1]], [off[0], min(off) + .2, off[1]]
        off = [o + (1.5 if (i == len(S) - 1 and points[1]) or (i == 0 and points[0]) else 0 if i in (0, len(S) - 1) else -.3) for i, o in enumerate(off)]; points = tuple(x * 1.9 for x in points); flute = (flute[0] * 1.15, flute[1] * 1.1)
    if lk == 3:          # keel, hollow, hollow, keel
        A = [30 * k for k in range(12)] if len(A) > 8 else [40 * k for k in range(9)]; pat = [k % 3 == 0 for k in range(len(A))]; flute, points = (flute[0] * 2.1, flute[1] * 1.15), tuple(x * 1.8 for x in points); off = [o + .2 for o in off]
    top, side = cast(tone, solid=True), cast(tone - .03, "side", solid=True); lip_ = cast(tone + .16, solid=True); n = len(A); Ls = sum(np.linalg.norm(surf.mid(b) - surf.mid(a)) for a, b in zip(S, S[1:])) / max(1e-6, abs(S[-1] - S[0])); way = 1 if S[-1] > S[0] else -1; keel_ = lambda k: pat[k] if pat else k % 2 == 0; fl = lambda k: 0 if not flute else flute[0] if keel_(k) else -flute[1]
    far = lambda i, k: (-points[0] if i == 0 else points[1] if i == len(S) - 1 else 0) * way / Ls * (1 if keel_(k) else -.35) if flute else 0; R = [[surf(min(1.02, max(-.02, a + far(i, k))), t, max(o + fl(k) + (lift(i, t) if lift else 0), .55 if lk else -9)) for k, t in enumerate(A)] for i, (a, o) in enumerate(zip(S, off))]
    for s in (1, -1) if both else (1,):
        bn = bone + ("l" if s > 0 else "r") if bone.endswith("_") else bone
        for i in range(len(S) - 1):
            for k in range(n): j = (k + 1) % n; put(B, bn, [R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]], surf.mid((S[i] + S[i + 1]) / 2), top if not flute else forged(tone, 2 if not keel_(k) and not keel_(j) else int((not keel_(k)) != (s < 0)), 0 if i == 0 and points[0] else 1 if i == len(S) - 2 and points[1] else None), s)
        for w, i, i2 in ((0, 0, 1), (1, -1, -2)):
            if not lips[w]: continue
            c0, c1 = surf.mid(S[i]), surf.mid(S[i2])
            for k in range(n): j = (k + 1) % n; put(B, bn, [R[i][k], R[i][j], R[i][j] + (c0 - R[i][j]) * .3, R[i][k] + (c0 - R[i][k]) * .3], c1, lip_, s)
def rod():
    def f(q): P = q.P; n = fb(P, 2.5, 691, 2) - .5; c = ramp(STEEL, .58 + .2 * n + .14 * np.cos(q.th * 2)); return mix(c, (30, 28, 28), sm(fb(P, 1.6, 693, 3), .58, .70) * .5), .05 * n, 1.0 + 0 * n
    return paint_(f, 5., .1)
def ram(S, B, name, A, a, Bn, b, r=1.5, both=True, k=.60, stage=False):
    """a piston between point a on bone A and point b on bone Bn. Alone it may go from .62 to 1.2 of its length at rest; with stage (a tube in the middle) to 1.6"""
    if not hasattr(S, "rams"): S.rams = []
    for s, x in ((1, "l"), (-1, "r")) if both else ((1, ""),):
        M = np.array((s, 1., 1)); pa, pb = V(*a) * M, V(*b) * M; d = pb - pa; L = np.linalg.norm(d); d = d / L; bA, bB = (A + x if A.endswith("_") else A), (Bn + x if Bn.endswith("_") else Bn); c, t = f"{name}c{x}", f"{name}r{x}"; c, t = (f"{name}c_{x}", f"{name}r_{x}") if both else (c, t); S.add(c, bA, pa, pa + d); S.add(t, bB, pb, pb - d); S.rams.append((c, t, bA, pa, bB, pb)); mid_ = f"{name}m_{x}" if both else f"{name}m{x}"
        if stage: S.add(mid_, bA, (pa + pb) / 2, (pa + pb) / 2 + d); S.mids = getattr(S, "mids", {}); S.mids[c] = mid_; B.loft(mid_, [(pa + pb) / 2 + d * L * q for q in (-.27, .22, .225, .27, .275)], [1.5 * r, 1.5 * r, 1.9 * r, 1.9 * r, .9 * r], rod(), sides=6, F=un(np.cross(d, V(0, 0, 1)) + (0, 1e-3, 0)))
        F = un(np.cross(d, V(0, 0, 1)) + (0, 1e-3, 0))
        B.loft(c, [pa - d * r * .7, pa - d * r * .65, pa + d * L * k * .86, pa + d * L * k * .88, pa + d * L * k, pa + d * (L * k + .1)], [.3, 2 * r, 2 * r, 2.5 * r, 2.5 * r, .9 * r], iron(.46, 5), sides=6, F=F); B.loft(t, [pb + d * r * .7, pb, pb - d * L * .62], [.3, 1.15 * r, 1.05 * r], rod(), sides=5, F=F); B.loft(t, [pb + d * r * .9, pb + d * r * .85, pb - d * r * .7, pb - d * r * .75], [.3, 1.9 * r, 1.9 * r, .5], iron(.5, 5), sides=5, F=F)
def outside(p, c=.8, kind="limbs"):
    """from p straight outwards until c beyond the skin"""
    p = V(*p); ts = np.linspace(.2, 14, 280); v = flesh(kind)(p + ts[:, None] * X); k = np.where(v > 0)[0]; return p + X * ((ts[k[0]] if len(k) else 5) + c)
def along_(p, q, c=.5):
    """two ends of a beam that clears the limb on its whole length"""
    p, q = V(*p), V(*q)
    for _ in range(30):
        t = np.linspace(.05, .95, 15)[:, None]
        if flesh("limbs")(p * (1 - t) + q * t).min() > c: break
        p, q = p + X * .25, q + X * .25
    return p, q
def hose(B, bone, pts, r=.8, both=True):
    for s in (1, -1) if both else (1,): B.loft(bone + ("l" if s > 0 else "r") if bone.endswith("_") else bone, [V(*p) * (s, 1, 1) for p in pts], 2 * r, soft(paint_(lambda q: (ramp(COLD, .20 + .10 * np.cos(q.s * 7) + .1 * (fb(q.P, 2, 695, 2) - .5)), .2 * np.cos(q.s * 7), .6 + 0 * q.s), 5, .1)), sides=5, F=(0, 0, -1) if abs(pts[0][2] - pts[-1][2]) < 6 else (0, 1, 0), smooth=min(6, 2 * len(pts)))
def skinx(y, z, kind="core"):
    """how far from the middle the skin lies at this height and length (left side)"""
    ts = np.linspace(0, 30, 600); v = flesh(kind)(np.stack((ts, 0 * ts + y, 0 * ts + z), -1)); k = np.where(v <= 0)[0]; return float(ts[k[-1]]) if len(k) else 0.
def eye(B, bone, p, foot, w=2.6, h=4.2):
    """what holds the end of a piston: a block of iron that grows out of the body (foot) and ends round the pin (p). No end of a piston may hang in the air (his word, 2027-01-01, 07:05)"""
    p, foot = V(*p), V(*foot); d = un(p - foot); q = p + d * .9; o = V(0, 1, 0) if abs(d[1]) < .8 else V(0, 0, 1); bar(B, bone, foot, q, w, h, o, cast(.46, solid=True), True, h * .72)
def slab(B, bone, K, t=1.5, tone=.50):
    """a flat thick casting with four corners K (left side), mirrored"""
    K = [V(*p) for p in K]; n = un(np.cross(K[2] - K[0], K[3] - K[1])); n = n if n[0] + .3 * n[1] > 0 else -n; c = sum(K) / 4; lo = [p - n * t / 2 for p in K]; hi = [p + (c - p) * .07 + n * t / 2 for p in K]; top, side = cast(tone, solid=True), cast(tone - .05, "side", solid=True)
    for s in (1, -1):
        put(B, bone, hi, c, top, s); put(B, bone, lo, c, side, s); [put(B, bone, [lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]], c, side, s) for k in range(4)]
def jawrams(S, B, r=1.05, x=0.): ram(S, B, "jw", "mask", HEAD_AT(4.9 + x, 4.4, -9.6), "jaw", JAW_AT(3.7 + x * .9, -3.6, -18.0), r)
def joints():
    W_ = V(*WRIST); sh, el, hp, kn, an = outside(SHO + V(1.5, -1, 1), 1.0), outside(ELBOW, .8), outside(LEG[0] + V(1, -1, -1), 1.0), outside(LEG[1], .7), outside(LEG[2], .7); el1, _ = along_(el, el); a0, a1 = along_(sh, el); f0, f1 = along_(a1 + X * 1.2, outside(W_ + V(0, 4, 2.5), 2.2)); t0, t1 = along_(hp, kn); s0, s1 = along_(t1 + X * 1.0, an); return NS(a0=a0, a1=a1, f0=f0, f1=f1, t0=t0, t1=t1, s0=s0, s1=s1)
LINKS = (("chest", -14.6, -25.0), ("chest", -4.0, -14.0), ("chest", 6.0, -3.4), ("belly", 14.0, 6.6), ("belly", 22.0, 14.6), ("pelvis", 31.6, 22.6), ("pelvis", 41.8, 32.2))
def spine(S, B, G, w, h, off, tone=.52, web=True):
    """the rail everything hangs on: a link on every piece of the back, neck and tail, a pin between two"""
    P_ = cast(tone, web=web)
    def link(bn, sf, a, b, w, h, off): bar(B, bn, sf(a, 0, off + w / 2), sf(b, 0, off + w / 2), w, h, (0, 1, 0), P_, False)
    for bn, a, b in LINKS: link(bn, G.tr, LZ(a), LZ(b), w, h, off)
    for i in range(NN): link(f"neck{i+1}", G.nk, (i + .08) / NN, (i + .94) / NN, w * .8, h * .8, off)
    for i in range(4): link(f"tail{i+1}", G.tl, (i + .05) / 4, (i + .93) / 4, w * (.85 - .1 * i), h * (.85 - .12 * i), off)
    for bn, a, b in LINKS: p = G.tr(LZ(b) + .004, 0, off + w * .45); B.loft(bn, [p - X * h * .72, p - X * h * .70, p + X * h * .70, p + X * h * .72], [.2, w * .9, w * .9, .2], iron(.5, 5), sides=6, F=(0, 1, 0))
# ================================================================ 1. the frame
def frame():
    def iron_(S, B):
        G = surfaces(); J = joints(); spine(S, B, G, 2.6, 4.4, .8); RB = (16, 42, 68, 94, 120, 146, 166)
        for bn, z in (("chest", -20.5), ("chest", 2.5), ("belly", 10.5), ("belly", 18.3), ("pelvis", 26.5), ("pelvis", 39.5)): hoop(B, bn, G.tr, LZ(z), 2.5, RB, .3, 1.5)
        for bn, a, b in (("chest", 4.4, -23), ("belly", 20.4, 6.0), ("pelvis", 40.5, 22.4)): bar(B, bn, G.tr(LZ(a), 180, 1.3), G.tr(LZ(b), 180, 1.3), 2.0, 4.0, (0, -1, 0), cast(.46, web=True), False)          # the keel, and a stringer along each flank
        for bn, a, b in (("belly", 19.6, 9.2), ("pelvis", 40.6, 25.4)): bar(B, bn, G.tr(LZ(a), 84, 2.0), G.tr(LZ(b), 84, 2.0), 1.4, 2.6, X)
        for i in range(NN): hoop(B, f"neck{i+1}", G.nk, (i + .5) / NN, 1.75, [22.5 + 45 * k for k in range(8)], .3, 1.5, False, .50 + .03 * (i % 2), True)
        for i in range(4): hoop(B, f"tail{i+1}", G.tl, (i + .55) / 4, 2.2, [22.5 + 45 * k for k in range(8)], .3, 1.2, False, .5, True)
        # shoulder: two straps from the rail to the hinge; then girder, hinge, girder, hinge
        plate(B, "scap_", G.sh, (.02, .5, .98), (-62, -34), 1.9, tone=.50, TH1=(-24, 4)); plate(B, "scap_", G.sh, (.05, .5, .98), (30, 58), 1.9, tone=.50, TH1=(0, 28)); disc(B, "scap_", J.a0 - X * 1.1, 5.0, 2.2); bar(B, "arm_", J.a0 + X * 1.5, J.a1 + X * .2, 2.0, 4.8, X, h1=3.8); disc(B, "arm_", J.a1 - X * .6, 3.9, 1.9, hub=0); bar(B, "fore_", J.f0 + X * 1.0, J.f1 + X * .6, 2.1, 5.0, X, h1=4.2); disc(B, "fore_", J.f0 + X * .2, 3.1, 2.1)
        for bn, sf, ss in (("arm_", G.ar, (.46, .80)), ("fore_", G.fo, (.24, .58))): [hoop(B, bn, sf, a, 1.9, [22.5 + 45 * k for k in range(8)], .2, 1.2, True, .47, True) for a in ss]
        hoop(B, "pelvis", G.tr, LZ(33.0), 2.8, (16, 42, 70), .3, 1.8); disc(B, "pelvis", J.t0 - X * 1.0, 4.9, 2.1); bar(B, "thigh_", J.t0 + X * 1.5, J.t1 + X * .2, 2.0, 4.8, X, h1=3.4); disc(B, "thigh_", J.t1 - X * .5, 3.3, 1.7, hub=0); bar(B, "shin_", J.s0 + X * .9, J.s1, 1.7, 3.4, X, h1=2.6); disc(B, "shin_", J.s0 + X * .2, 2.6, 1.8); disc(B, "foot_", J.s1 + X * .5, 2.1, 1.3, hub=0)
        for a in (.36, .74): hoop(B, "thigh_", G.th, a, 1.9, [22.5 + 45 * k for k in range(8)], .2, 1.2, True, .47, True)
        hoop(B, "shin_", G.si, .52, 1.5, [22.5 + 45 * k for k in range(8)], .2, .9, True, .47, True); q = outside((11.4, 4.6, 28.6), .5); bar(B, "foot_", J.s1 + X * .3, q, 1.3, 2.2, X)
        ram(S, B, "rs", "scap_", J.a0 + V(-1.2, 7.4, 6.5), "arm_", J.a0 * .36 + J.a1 * .64 + V(-.4, 2.6, 2.6), 1.4, stage=True); ram(S, B, "re", "arm_", J.a0 * .62 + J.a1 * .38 + V(-.2, 3.2, 3.2), "fore_", J.f0 * .72 + J.f1 * .28 + V(-.4, .8, 3.6), 1.3); ram(S, B, "rh", "pelvis", J.t0 + V(-.6, 5.2, 7.0), "thigh_", J.t0 * .36 + J.t1 * .64 + V(.1, .6, 3.2), 1.4); ram(S, B, "rk", "thigh_", J.t0 * .45 + J.t1 * .55 + V(.3, -.6, 3.4), "shin_", J.s0 * .45 + J.s1 * .55 + V(.2, .9, 1.9), 1.0); jawrams(S, B)
    return dressed(10, iron_, False)
# ================================================================ 2. the hull
OCT = [22.5 + 45 * k for k in range(8)]
def ball(B, bone, c, r, tone=.44, both=True, sides=8):
    """the iron inside a joint: whichever way it bends, iron lies behind the gap"""
    for s in (1, -1) if both else (1,): B.loft(bone + ("l" if s > 0 else "r") if bone.endswith("_") else bone, [V(c[0] * s, c[1] + y * r, c[2]) for y in (-.95, -.6, 0, .6, .95)], [2 * r * math.sqrt(1 - y * y) for y in (-.95, -.6, 0, .6, .95)], iron(tone, 4), sides=sides, F=(0, 0, -1))
def hull():
    """his choice (2027-01-01, 06:00): pistons like the other two, everything overlapping so that it is solid. From front to back each piece runs on over the next like the scales of an armadillo; where a limb bends there is a ball of iron"""
    def iron_(S, B):
        G = surfaces(); J = joints(); DEC = [0, 32, 66, 104, 146, 180, 214, 256, 294, 328]; STAR = [45 * k for k in range(8)]; F = (1.5, 1.1); f_ = (1.0, .8); rid = lambda e: lambda i, t: e if abs(t) < 1 else .5 * e if abs(t - 180) < 1 else 0
        shell(B, "chest", G.tr, [LZ(z) for z in (9.4, 2, -13, -27.2)], [3.0, 3.6, 3.9, 3.0], DEC, False, .50, rid(1.0), flute=(1.8, 1.5) if not LOOK[0] else (2.0, 1.9), points=(3.0, 1.5))
        for k, (bn, a, b) in enumerate((("belly", 13.4, 6.6), ("belly", 17.0, 10.6), ("belly", 20.6, 14.2), ("pelvis", 25.0, 18.0))): shell(B, bn, G.tr, [LZ(a), LZ(b)], [2.7, 1.7], DEC, False, .48 + .02 * (k % 2), rid(.8), (1, 0), flute=F, points=(2.6, 0))
        shell(B, "pelvis", G.tr, [LZ(z) for z in (48.5, 41, 30, 22.4)], [2.7, 3.1, 3.2, 1.6], DEC, False, .50, rid(1.0), (1, 0), flute=F, points=(2.4, 0))
        for i in range(NN): shell(B, f"neck{i+1}", G.nk, [(i - .15) / NN if i else 0, min(1, (i + 1.35) / NN)], [1.5 - .05 * i, 2.7 - .12 * i], STAR, False, .46 + .035 * (i % 2), None, (0, 1), flute=f_, points=(0, 1.3))
        lip = axis([(0, 36.5, -15), (0, 35.3, -22), (0, 33.6, -28), (0, 32.2, -33), (0, 31.5, -38)], (0, 1, 0), "core", 30); plate(B, "chest", lip, (.10, .44, .62, .80), (-112, -58, -20, 20, 58, 112), 1.3, .8, base=1.5, tone=.49, both=False, end=(1., 1.6), flute=(0, .5, 1.2, 1.2, .5, 0), TH1=(-88, -46, -16, 16, 46, 88))          # the lip of the chest: comes out from under the hump and lies over the neck, so that nothing gapes behind it, straight or rolled up
        for i in range(NN): plate(B, f"neck{i+1}", G.nk, (max(0, (i - 1.2) / NN), min(1, (i + 2.2) / NN)), (-96, -46, 0, 46, 96), 1.3, .9, base=(4.4, 4.1, 3.8, 3.4, 2.9, 2.3)[i], tone=.47 + .03 * (i % 2), both=False, end=(.7, .7), flute=(0, .2, 1.2, .2, 0), TH1=(-82, -40, 0, 40, 82))          # the nape: scales twice as long as the rings, so that it stays shut when he rolls himself up (20:04)
        for i in range(4): shell(B, f"tail{i+1}", G.tl, [max(0, (i - .12) / 4), min(1, (i + 1.14) / 4)], [1.4, 2.4 - .25 * i], STAR, False, .47 + .03 * (i % 2), None, (0, 1), flute=f_, points=(0, 1.8))
        stb = axis([tuple(STUB0), tuple(STUB)], X, "all", 9); shell(B, "stub_", stb, [.30, .56, .86], [1.6, 1.1, .9], OCT, True, .46, None, (0, 1))
        # shoulder: a turret, a second scale below it, then the sleeve of the arm, drawn up high
        plate(B, "scap_", G.sh, (.0, .48, .98), (-100, -50, -8, 34, 76), 3.0, 1.2, base=.9, tone=.50, end=(.7, 1.), bev=1.2, flute=(0, 2.4, -.9, 2.4, 0)); plate(B, "hs_", G.sh, (.60, 1.), (-62, -26, 0, 26, 58), 2.2, .5, base=.5, tone=.47, flute=(0, 1.5, -.5, 1.5, 0)); disc(B, "scap_", J.a0 + X * 1.3, 6.4, 1.8, n=10, hub=.56, tone=.53)
        shell(B, "arm_", G.ar, [.04, .32, .64, .94], [1.4, 2.5, 2.6, 1.8], STAR, True, .49, None, (0, 1), flute=f_, points=(0, 1.8)); ball(B, "he_", ELBOW, 5.5); disc(B, "he_", J.a1 - X * .2, 4.4, 2.4, hub=.5); shell(B, "fore_", G.fo, [.04, .34, .72, .97], [1.5, 3.2, 2.4, 1.7], STAR, True, .52, None, (1, 0), flute=f_, points=(1.8, 0)); plate(B, "fore_", G.fo, (.16, .70), (-26, 20), 1.0, base=2.4, tone=.44, TH1=(-14, 10))
        shell(B, "thigh_", G.th, [.02, .30, .62, .94], [1.7, 2.9, 2.7, 1.6], STAR, True, .50, None, (0, 1), flute=f_, points=(0, 1.6)); disc(B, "hh_", J.t0 + X * .9, 5.2, 1.8, n=10, hub=.56, tone=.53); ball(B, "hk_", LEG[1], 4.2); disc(B, "hk_", J.t1, 3.4, 2.0, hub=.5); shell(B, "shin_", G.si, [.02, .34, .96], [1.2, 2.1, 1.3], STAR, True, .50, None, (1, 0), flute=(.8, .6), points=(1.3, 0)); ball(B, "foot_", LEG[2], 3.1, .44, True, 6); shell(B, "foot_", G.ft, [.04, .90], [.9, .7], OCT, True, .47)
        # the pistons: shoulder (a telescope), elbow, hip, knee, neck, jaw
        ram(S, B, "rs", "scap_", J.a0 + V(-.4, 7.8, 8.6), "arm_", J.a0 * .34 + J.a1 * .66 + V(.2, 3.6, 5.4), 1.7, stage=True); ram(S, B, "re", "arm_", J.a0 * .55 + J.a1 * .45 + V(-.6, 4.2, 6.2), "fore_", J.f0 * .58 + J.f1 * .42 + V(-.8, 1.6, 6.4), 1.7)
        h0, h1, k0, k1 = V(14.4, 36.6, 41.0), J.t0 * .62 + J.t1 * .38 + V(.3, 1.4, 5.4), J.t0 * .40 + J.t1 * .60 + V(-.2, -1.6, 5.4), J.s0 * .36 + J.s1 * .64 + V(-.2, 1.0, 3.2); ram(S, B, "rh", "pelvis", h0, "thigh_", h1, 1.7); ram(S, B, "rk", "thigh_", k0, "shin_", k1, 1.2); ram(S, B, "rn", "chest", G.tr(LZ(-23.0), 74, 3.9), "mask", HEAD_AT(5.9, 3.2, 1.2), 1.5, stage=True); jawrams(S, B, 1.15, 1.55); import blown; blown.blown(S, B, HEAD_AT(4.9 + 1.55, 4.4, -9.6), JAW_AT(3.7 + 1.55 * .9, -3.6, -18.0), 1.15)
        near = lambda sf, p: min((sf.mid(x) for x in np.linspace(.05, .95, 40)), key=lambda m: np.linalg.norm(m - p)); out_ = lambda sf, p, r: near(sf, p) + un(p - near(sf, p)) * r                      # every end stands on a block that grows out of the piece it pushes
        slab(B, "pelvis", [G.tr(LZ(23.4), 62, -2.5), G.tr(LZ(37.6), 62, -2.5), (17.4, 34.6, 37.2), (18.0, 35.0, 24.4)], 1.6, .51); eye(B, "pelvis", h0, (skinx(36.0, 40.0) - 1, 36.0, 40.0), 2.6, 3.8); eye(B, "thigh_", h1, out_(G.th, h1, 3), 3.0, 4.0); eye(B, "thigh_", k0, out_(G.th, k0, 2), 2.4, 3.2); eye(B, "shin_", k1, out_(G.si, k1, 1.5), 2.2, 2.8); eye(B, "scap_", J.a0 + V(-.4, 7.8, 8.6), (skinx(45.5, -6) - 1, 45.0, -6.4), 3.4, 5.0); e0 = J.a0 * .34 + J.a1 * .66 + V(.2, 3.6, 5.4); eye(B, "arm_", e0, out_(G.ar, e0, 3), 2.8, 3.6); eye(B, "chest", G.tr(LZ(-23.0), 74, 3.9), G.tr(LZ(-21.6), 74, -1.), 3.0, 4.0)
        br = axis([(4.2, 26.5, -14.5), (8.6, 30.0, -16.0), (13.0, 35.5, -14.5)], (.25, -.35, -1), "all", 9); plate(B, "scap_", br, (.0, .5, 1.), (-95, -30, 30, 95), 2.0, .5, base=.6, tone=.46)                     # the breast in front of the arm
    return dressed(10, iron_, True, lambda *a, **k: iron(.50, 4))
# ================================================================ 3. the rams
def rams():
    def iron_(S, B):
        G = surfaces(); J = joints(); spine(S, B, G, 3.6, 7.6, .4, .50, False); RB = (18, 46, 76, 106, 138, 164)
        for bn, z, w in (("chest", -20.0, 5.6), ("chest", 2.0, 5.2), ("belly", 14.2, 4.2), ("pelvis", 27.0, 5.2), ("pelvis", 39.5, 4.6)): hoop(B, bn, G.tr, LZ(z), w, RB, .2, 2.2)                     # few ribs, thick as beams
        plate(B, "chest", G.tr, (LZ(3.6), LZ(-22)), (146, 180, 214), 2.6, 1.0, both=False, tone=.47); plate(B, "pelvis", G.tr, (LZ(40), LZ(24)), (152, 180, 208), 2.0, .8, both=False, tone=.47)
        for i in range(0, NN): hoop(B, f"neck{i+1}", G.nk, (i + .5) / NN, 2.2, OCT, .2, 1.3, False, .46, True)
        for i in range(4): hoop(B, f"tail{i+1}", G.tl, (i + .5) / 4, 3.0, OCT, .2, 1.3, False, .48, True)
        # yokes: cuffs that carry the eyes of the pistons
        plate(B, "scap_", G.sh, (.10, .56, .98), (-70, -20, 36, 70), 2.6, .9, tone=.50, bev=1.1); disc(B, "scap_", J.a0 + X * .2, 4.6, 2.4, hub=.5, tone=.54); shell(B, "arm_", G.ar, [.50, .74], [1.5, 1.5], OCT, True, .50); disc(B, "arm_", J.a1 - X * .4, 4.0, 2.2, hub=.5); shell(B, "fore_", G.fo, [.26, .46, .78], [1.6, 2.6, 1.6], OCT, True, .52); shell(B, "thigh_", G.th, [.34, .68], [1.6, 1.5], OCT, True, .50); disc(B, "pelvis", J.t0 - X * .2, 4.8, 2.2, hub=.5, tone=.54); disc(B, "thigh_", J.t1 - X * .4, 3.3, 2.0, hub=.5); shell(B, "shin_", G.si, [.38, .80], [1.2, 1.0], OCT, True, .50); disc(B, "foot_", J.s1 - X * .2, 2.2, 1.5, hub=0); shell(B, "foot_", G.ft, [.30, .84], [.8, .6], OCT, True, .47)
        ar = lambda s, t, o: G.ar(s, t, o); fo = lambda s, t, o: G.fo(s, t, o)
        ram(S, B, "ra", "scap_", J.a0 + V(-2.0, 7.0, 8.5), "arm_", J.a0 * .30 + J.a1 * .70 + V(-.6, 3.0, 4.4), 1.9, stage=True); ram(S, B, "rb", "chest", J.a0 + V(-5.5, -4.5, -9.0), "arm_", J.a0 * .42 + J.a1 * .58 + V(-2.0, -5.0, -3.2), 1.7, k=.5, stage=True)
        ram(S, B, "re", "arm_", J.a0 * .50 + J.a1 * .50 + V(-1.0, 3.6, 5.4), "fore_", J.f0 * .58 + J.f1 * .42 + V(-1.2, 1.6, 5.8), 1.9)
        ram(S, B, "rh", "pelvis", J.t0 + V(-1.0, 6.0, 9.0), "thigh_", J.t0 * .36 + J.t1 * .64 + V(-.4, 1.2, 5.2), 1.9); ram(S, B, "rg", "pelvis", J.t0 + V(-.6, 5.5, -7.0), "thigh_", J.t0 * .40 + J.t1 * .60 + V(0, .4, -4.4), 1.5, stage=True); ram(S, B, "rk", "thigh_", J.t0 * .44 + J.t1 * .56 + V(-.4, -1.0, 5.0), "shin_", J.s0 * .40 + J.s1 * .60 + V(-.4, 1.2, 3.2), 1.3)
        ram(S, B, "rn", "chest", G.tr(LZ(-22.5), 76, 2.8), "mask", HEAD_AT(5.9, 3.2, 1.2), 1.6); jawrams(S, B, 1.2)
        for bn, pts in (("chest", [G.tr(LZ(-3), 34, 1.2), G.tr(LZ(-9), 62, 1.6), G.tr(LZ(-17), 50, 1.4)]), ("belly", [G.tr(LZ(21), 60, .9), G.tr(LZ(14), 84, 1.0), G.tr(LZ(7.4), 66, .9)]), ("belly", [G.tr(LZ(21), 100, .9), G.tr(LZ(14), 118, 1.0), G.tr(LZ(7.4), 102, .9)])): hose(B, bn, pts, .85)
    return dressed(10, iron_, False)
