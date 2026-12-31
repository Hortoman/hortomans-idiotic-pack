"""Humbaba 2.0. The same joints as the first (../living/flesh.py), so every move, reach and hit of the fight still fits; everything on them is new, sculpted in clay (sculpt.py) and photographed (looks.py).
One idea runs through all bodies: his face IS his bowels. One rope climbs out of the open belly, over the breast and round the throat, and winds itself into the mask that the clay tablets show. Body by body it is taken from him, and in the last he has grown into it.
    M = make(phase)            a moves.Humbaba whose skin is the new one           python3 remaster.py 1 [fast]"""
from looks import *
import flesh as F_
from flesh import wrong, h, jw, stance, V, unit, HS, Z_, TILT, H as HEAD, OPEN
sys.path.insert(0, str(TOOLS / 'humbaba' / 'living')); import moves as MV
from ik import rx, ry, rz, spin
TR = ("hips", "spine", "chest", "neck1", "neck2", "clavR", "clavL"); HD = ("head", "neck2")
def helix(p, q, r, turns, n, start=0., grow=0., t0=0., t1=1.):
    v = q - p; u = unit(v); a = unit(np.cross(u, V(0, 0, 1) if abs(u[2]) < .8 else V(1, 0, 0))); b = np.cross(u, a); return [p + v * (t0 + (t1 - t0) * t) + (a * math.cos(start + t * turns * 2 * math.pi) + b * math.sin(start + t * turns * 2 * math.pi)) * (r + grow * t) for t in np.linspace(0, 1, n)]
LIGHT = float(os.environ.get('LIGHT', 1))                                                      # below 1: the build for the game. Same clay, same paint, few faces, one sheet of 1024
SHEET = 1.02e6                                                                                    # texels before the unseen ones go; what is left fits the sheet
def few(ph):
    """faces for each piece of the light build: most where the player stares and where the outline is"""
    d = dict(head=300 if ph in (1, 2) else 236, jawR=46, jawL=46, hips=62, spine=32, chest=140, neck1=26, neck2=16, clavR=20, clavL=20, upperR=32, foreR=34, upperL=26, midL=14, foreL=22, thighR=30, thighL=30, shinR=16, shinL=16, metaR=10, metaL=10, footR=22, footL=22, heelR=4, heelL=4, handR=30, handL=30, blade=26)
    if ph == 4: d.update(chest=150, clavR=26, clavL=26, upperR=44, upperL=44, foreR=40, foreL=40, thighR=36, thighL=36, shinR=22, shinL=24, hips=60, head=220)
    return d
class Maker:
    def __init__(s, ph, fast=False):
        s.ph, s.fast = ph, fast; s.M = MV.Humbaba(paint=False, phase=ph); s.S, s.O = s.M.S, s.M.B; s.C = Sculpt(); s.jobs = []; s.nr = 0; s.over = {}; s.rags = []; s.black = []; s.hung = []; s.rg = np.random.default_rng(7); stance(ph)
        s.arms = {n: [s.S[b]["head"] for b in s.M.J[n]] + [s.S["hand" + n]["head"]] for n in "RL"}; s.legs = {n: [s.S[b + n]["head"] for b in ("thigh", "shin", "meta", "foot")] for n in "RL"}
        s.w = (lambda *p: wrong(p)) if ph < 4 else (lambda *p: V(*p))
    def has(s, b): return b in s.S.names() and not s.O.gone(b)
    def rope(s, bone, pts, r, k=.05, n=0, wave=.16, per=3.3, mat="gut", F=(0, .2, 1), ends=True, tube=True, sides=5):
        """a bowel: swellings that close on each other, no two alike. bone: a name, or f(place) -> name"""
        L = float(np.linalg.norm(np.diff(np.array([p[:3] for p in pts], float), axis=0), axis=1).sum()); r = np.full(len(pts), r, float) if np.isscalar(r) else np.array(r, float); m = max(4, int(L / (per / 4))) if not n else n; Q = curve(np.c_[np.array(pts, float), r], m); t = np.linspace(0, L, m) / per; lump = np.repeat(s.rg.uniform(.86, 1.14, int(t[-1]) + 3), 1); f = lump[t.astype(int)] * (1 + wave * (np.abs(np.sin(np.pi * t)) ** .6 * 2 - 1.2)); R = Q[:, 3] * f
        if ends: R[0] *= .8; R[-1] *= .75
        if tube:
            nm = [bone] * m if isinstance(bone, str) else [bone(p) for p in Q[:, :3]]; i = 0; step = max(2, round(per * .56 / (L / m)))
            while i < m - 1:
                j = i + 1
                while j < m - 1 and nm[j] == nm[i]: j += 1
                a, b = max(0, i - 1), min(m, j + 2); s.nr += 1; p = f'~{s.nr}'; s.C.bar(p, mat, Q[a:b, :3], R[a:b], None, F, k, s0=a * L / m); x = sorted(set(list(range(a, b - 1, step)) + [b - 1])); P_ = Q[x, :3].copy(); u0, u1 = unit(P_[0] - P_[1]), unit(P_[-1] - P_[-2]); P_[0] += u0 * R[a] * .5; P_[-1] += u1 * R[b - 1] * .6
                s.jobs.append(('wrap', p, P_, dict(sides=sides, R=4.0, base=False, tip=True, F=F), nm[i])); s.over.setdefault(nm[i], []).append(p); i = j
            return Q[:, :3]
        if isinstance(bone, str): s.C.bar(bone, mat, Q[:, :3], R, None, F, k); return Q[:, :3]
        nm = [bone(p) for p in Q[:, :3]]; i = 0; run = 0.
        while i < m - 1:
            j = i + 1
            while j < m - 1 and nm[j] == nm[i]: j += 1
            a, b = max(0, i - 1), min(m, j + 2); s.C.bar(nm[i], mat, Q[a:b, :3], R[a:b], None, F, k, s0=a * L / m); i = j
        return Q[:, :3]
    # ---- bones all bodies share. fat: how much of them (1 bare)
    def longbone(s, b, p, q, w, F=(0, 0, -1), mat="bone", bow=0., heads=(1.45, 1.35), thin=.62, two=0.):
        v = q - p; f = unit(V(*F) - unit(v) * (unit(v) @ V(*F))); sd = np.cross(unit(v), f); at = lambda t, x=0.: p + v * t + f * bow * math.sin(math.pi * t) + sd * x
        if two:
            for e in (-1, 1): s.C.bar(b, mat, [at(.02, e * two * .5), at(.2, e * two * .8), at(.55, e * two), at(.85, e * two * .7), at(.98, e * two * .5)], [w * heads[0] * .75, w * .62, w * .50, w * .58, w * heads[1] * .75], None, F, .5, 9)
        else: s.C.bar(b, mat, [at(.0), at(.10), at(.3), at(.6), at(.88), at(1.0)], [w * heads[0], w * 1.0, w * thin, w * thin * .92, w * .95, w * heads[1]], None, F, .4, 11)
        for t, r in ((.0, heads[0]), (1., heads[1])): [s.C.bar(b, mat, [at(t, e * w * .75) - f * w * .15, at(t, e * w * .75) + f * w * .5], w * r * .62, None, F, .5) for e in (-1, 1)]
    def skull(s, bare=True, horns=True):
        """one skull for every body, half beast and half man: deep round sockets, a ridge down the middle, a long blunt muzzle, cheek arches with air behind them"""
        C, hd, k = s.C, "head", Z_; b = lambda *a, D=None, F=(0, 1, 0), kk=.9, n=0: C.bar(hd, "bone", [h(*p[:3]) for p in a], [p[3] * k for p in a], None if D is None else [d * k for d in D], TILT @ V(*F), kk, n)
        b((0, 2.0, 4.4, 2.6), (0, 3.0, 2.2, 3.9), (0, 2.6, -1.6, 4.0), (0, 1.5, -4.2, 2.6), D=(2.4, 3.3, 3.2, 2.7), n=8); b((0, 1.5, -4.0, 1.9), (0, .3, -7.8, 1.7), (0, -.8, -11.2, 1.35), D=(2.4, 2.2, 1.6), n=6)                                      # brain case, muzzle
        b((0, 5.8, 3.4, .3), (0, 6.3, 0, .45), (0, 4.6, -3.6, .5), (0, 3.2, -6.2, .4), kk=.7, n=8)                                                                                                                         # the ridge
        for e in (-1, 1):
            b((e * .7, 3.7, -5.0, .8), (e * 2.6, 4.6, -4.7, 1.0), (e * 4.7, 4.0, -3.3, 1.0), (e * 5.5, 2.0, -1.8, .8), (e * 5.0, -.4, -1.8, .75), kk=.6, n=9)                                                               # rim of the socket above and outside
            b((e * 1.5, .2, -6.8, .9), (e * 3.4, -.9, -5.4, .9), (e * 5.2, -.5, -2.4, .85), (e * 5.7, .1, 1.0, .7), (e * 4.3, .6, 3.2, .8), kk=.6, n=9)                                                                    # cheek arch
            b((e * 1.3, -1.9, -11.2, .9), (e * 2.1, -1.7, -8.6, 1.1), (e * 2.7, -1.5, -5.4, 1.0), (e * 2.6, -1.2, -2.2, .9), kk=.6, n=7)                                                                                   # the row the teeth stand in
            C.cut(hd, "bone hide", [h(e * 3.2, 1.8, -7.2), h(e * 3.0, 1.75, -1.0)], [2.15 * k, 1.3 * k], .35); C.cut(hd, "bone", [h(e * .75, .3, -12.4), h(e * .7, 1.2, -8.6)], [.72 * k, .4 * k], .25); C.cut(hd, "bone", [h(e * 6.2, 1.8, 1.4), h(e * 5.2, 2.8, 2.6)], 1.3 * k, .4)
            C.bar(hd, "pit", [h(e * 2.9, 1.7, -1.6), h(e * 2.9, 1.7, .4)], 1.5 * k)
        C.bar(hd, "gum" if s.ph in (1, 2) else "pit", [h(0, -1.3, 1.0), h(0, -1.7, -5), h(0, -1.6, -9.6)], [2.3 * k, 2.0 * k, 1.0 * k], [.8 * k, .7 * k, .5 * k], TILT @ V(0, 1, 0))                                       # roof of the mouth
        if s.ph in (1, 2): 
            for e in (-1, 1): C.bar(hd, "gum", [h(e * 1.2, -2.5, -11.2), h(e * 2.05, -2.45, -8.6), h(e * 2.6, -2.3, -5.4), h(e * 2.6, -2.0, -2.4)], .85 * k, None, (0, 1, 0), .4, 8)
        for e in (-1, 1): q = "jawR" if e < 0 else "jawL"; s.halfjaw(q, e)
    def halfjaw(s, q, e):
        k = Z_; m = lambda x, y, z: jw(x * e, y, z); b = lambda *a, D=None, kk=.6, n=8, mat="bone": s.C.bar(q, mat, [m(*p[:3]) for p in a], [p[3] * k for p in a], None if D is None else [d * k for d in D], TILT @ OPEN @ V(0, 1, 0), kk, n)
        b((4.5, -.2, -.3, .8), (4.7, -3.4, .3, 1.0), (4.7, -6.8, .2, 1.1), (4.4, -8.9, -1.6, 1.2), D=(.8, 1.5, 1.7, 1.4)); b((4.6, -8.0, -.4, 1.1), (4.2, -9.0, -4.0, 1.0), (3.3, -9.9, -7.8, 1.0), (2.0, -10.5, -11.2, 1.1), (.8, -10.2, -13.8, 1.0), D=(1.7, 1.45, 1.3, 1.35, 1.2), n=10)
        b((.8, -11.0, -13.4, .8), (.5, -13.2, -14.4, .35), (.2, -14.4, -14.2, .05), n=5); b((4.7, -7.6, .6, .9), (5.5, -10.0, 2.0, .55), (5.9, -12.0, 4.0, .05), n=5)                                                               # a spur at the chin and one behind
        if s.ph in (1, 2): b((4.0, -7.7, -3.4, .8), (3.3, -8.6, -7.8, .85), (2.1, -9.1, -11.0, .9), (1.0, -8.9, -13.3, .7), mat="gum"); b((4.6, -1.6, -1.6, .8), (4.4, -5.0, -2.2, 1.3), (4.0, -8.4, -3.6, 1.0), D=(1.0, 1.6, 1.0), mat="meat")                      # gum and the muscle that shuts it
    def teeth(s, snapped=()):
        """few and long, each lower one between two upper ones; as bodies of their own, for the outline"""
        B = s.B; tp = paint_(s.toothp, 7, .3); k = Z_; Hf = TILT @ V(0, 0, -1)
        def fang(b, at, x, y, z, dx, dy, dz, r, hook=.9): a = V(x, y, z); T = (-.10, .42, 1) if abs(dy) > 3 else (-.1, 1); B.loft(b, [at(*(a + V(dx, dy, dz) * t + V(0, 0, -hook * abs(dy) / 5) * math.sin(math.pi * t))) for t in T], [r * k * q for q in ((1.15, .85, .06) if len(T) > 2 else (1.1, .08))], tp, None, 4, Hf, solid=False)
        for e in (-1, 1):
            o = .5 * e if s.ph < 4 else 0; q = "jawR" if e < 0 else "jawL"
            [fang("head", h, x * e, y, z, dx * e, -L, dz, r) for x, y, z, L, dx, dz, r in ((.5, -2.5, -11.7, 3.2 + o, .1, -.7, 1.0), (1.35, -2.5, -11.0, 2.2, .5, -.8, .85), (2.05, -2.5, -9.6, 7.4 + o, .8, -.6, 1.65), (2.5, -2.4, -7.9, 3.4 - o, .5, -.1, 1.05), (2.7, -2.4, -6.3, 2.2, .3, .2, .9), (2.75, -2.3, -4.7, 4.0 + o, .6, .2, 1.1), (2.7, -2.1, -3.2, 2.2, .4, .4, .9))]
            [fang(q, jw, x * e, y, z, dx * e, L, dz, r) for x, y, z, L, dx, dz, r in ((.75, -9.3, -14.0, 3.6 + o, -.1, -1.1, 1.0), (1.4, -9.2, -12.9, 2.4, .5, -1.1, .85), (2.3, -9.0, -11.0, 7.0 - o, .9, -1.0, 1.6), (2.9, -8.7, -9.2, 2.6, .6, -.2, .9), (3.3, -8.4, -7.4, 4.3 + o, .7, -.5, 1.1), (3.7, -8.0, -5.7, 2.3, .4, .2, .9), (4.0, -7.7, -4.2, 3.2 - o, .6, .2, 1.0))]
    def toothp(s, q): P = q.P; l = fb(P * (1, .2, 1), .5, 121, 3) - .5; b = fb(P, 1.6, 123, 2) - .5; v = q.v; c = ramp(TOOTH, .36 + .62 * sm(v, .02, .55) + .3 * l + .3 * b); c = mix(c, (34, 20, 16) if s.ph in (0, 3, 4) else (92, 18, 16), sm(v + .3 * b, .30, .0) * .9); c = mix(c, (64, 44, 24), sm(l, .10, .24) * .5); return c, .24 * l + .1 * b, 1.2 + 0 * v
    def horns(s, snap=False):
        """antelope horns, a twist and a half; the left one is worn by the post he hung on"""
        for e, turns, L in (((-1, 1.6, 31.0), (1, 1.6, 31.0)) if s.ph == 4 else ((-1, 2.2, 26.5), (1, 2.0, 23.0))):
            b0 = HEAD + V(e * 3.1, 4.6, 1.0) * Z_; ax = unit(V(e * .55, .78, .30)); e1 = unit(np.cross(ax, V(0, 0, 1))); e2 = np.cross(ax, e1); T = np.linspace(0, 1, 26); P = [TILT @ (b0 + ax * L * t + V(e * 2.5 * t * t, 0, 4.5 * t * t) + (e1 * math.cos(e * t * turns * 2 * math.pi) + e2 * math.sin(e * t * turns * 2 * math.pi)) * 1.9 * math.sin(math.pi * min(1, t * 1.15)) - HEAD) + HEAD for t in T]; W = [(2.05 - 1.98 * t ** .85) * (1.2 if s.ph == 4 else 1.05) * (1 + .07 * math.sin(t * L / 1.7 * 2 * math.pi) * (t < .8)) for t in T]
            cutat = 11 if snap and e > 0 else len(T); s.C.bar("hornR" if e < 0 else "hornL", "horn", P[:cutat], W[:cutat], None, (0, 0, -1), .02); i = np.linspace(0, cutat - 1, 6 if cutat < 26 else 13).round().astype(int); s.jobs.append(("wrap", "hornR" if e < 0 else "hornL", [P[j] for j in i], dict(sides=5, R=3.4, tip=cutat == 26, base=False), "head"))
            s.C.bar("head", "meat" if s.ph in (1, 2, 4) else "bone", [TILT @ (b0 - ax * 1.4 - HEAD) + HEAD, TILT @ (b0 + ax * 1.4 - HEAD) + HEAD], [2.9, 2.35], None, (0, 0, -1), .5)
    def hands(s, mat="hide"):
        """long hands, knuckles like knots, and nails; what the player sees coming, so the palm is the palest place on him"""
        C = s.C
        for n in "RL":
            if not s.has("hand" + n): continue
            Hd = s.O.hands[n]; wr = s.S["hand" + n]["head"]; al, bk = Hd.along, Hd.back; sd = unit(np.cross(al, bk)); b = "hand" + n; live = s.ph == 4; g = 1.18 if live else 1.0; bare = mat == "bone"
            kn = [s.S[f[0]]["head"] for f in Hd.fingers]
            for p in kn: C.bar(b, mat, [wr + (p - wr) * .02, wr + (p - wr) * .45 + bk * .35, p + bk * .15], [.95 * HS * g, .60 * HS * (1.25 if not bare else .72) * g, .80 * HS * g], None, bk, .5 if not bare else .1, 5)
            if not bare: C.bar(b, mat, [wr + al * .5, wr + al * 3.6 * HS], [1.5 * HS * g, 2.5 * HS * g], [.95 * HS * g, .72 * HS * g], bk, .8, 4)
            else: C.bar(b, mat, [wr - sd * 1.2 + al * .7, wr + sd * 1.2 + al * .7], .95 * HS, None, bk, .3)
            t0 = s.S[Hd.thumb[0]]["head"]; C.bar(b, mat, [wr + al * .8, t0], [1.1 * HS * g, 1.05 * HS * g], None, bk, .6)
            for f in list(Hd.fingers) + [Hd.thumb]:
                th = f is Hd.thumb
                for i, q in enumerate(f):
                    p, e = s.S[q]["head"], s.S[q]["tail"]; d = e - p; r = ((.80, .70, .58) if not th else (.88, .76, .64))[i] * HS * g * (.78 if bare else 1); u = unit(d); F = s.S[q]["F"][:, 2]
                    C.bar(q, mat, [p - u * .15, p + d * .22, p + d * .58, e], [r * 1.12, r * .92, r * .66, r * (1.0 if i < 2 else .8)], [r * 1.12, r * .95, r * .72, r], F, .2, 6); s.jobs.append(("wrap", q, [p - u * r * .85, p + d * .10, p + d * .58, e + u * r * (.3 if i < 2 else .1)], dict(sides=4, R=2.6, base=False, F=F, turn=.5), None))
                e = s.S[f[-1]]["tail"]; u = unit(e - s.S[f[-1]]["head"]); F = s.S[f[-1]]["F"][:, 2]; s.claw(f[-1], [e - u * .7 + F * .1, e + u * 1.6 + F * .1, e + u * 4.2 - F * 1.9], [1.25 * g, 1.0 * g, .08], F)
    def claw(s, b, pts, W, F):
        def f(q): P = q.P; l = fb(P * (1, .2, 1), .5, 141, 3) - .5; v = q.v; c = ramp(hx("080505", "1c1410", "43321f", "8a7146", "d8c592"), .22 + .70 * v ** 1.6 + .5 * l + .1 * np.cos(q.th)); c = mix(c, (86, 14, 12) if s.ph in (1, 2, 4) else (40, 26, 18), sm(v + .3 * l, .26, .05) * .8); return c, .3 * l, 1.2 + 0 * v
        s.lofts.append((b, pts, W, f, F))
    lofts = None
    def scraps(s):
        """what still holds the bare jaw to the bare skull"""
        C = s.C
        for e in (-1, 1): C.bar("head", "meat", [h(e * 4.8, 1.2, 2.4), h(e * 5.5, -.8, .2), h(e * 4.6, -2.4, -1.2)], [1.3, 1.3, .5], [.7, .7, .4], TILT @ V(-e, 0, 0), .4, 7); C.bar("jawR" if e < 0 else "jawL", "meat", [jw(e * 4.6, -1.6, -1.6), jw(e * 4.5, -5.0, -2.2), jw(e * 4.0, -8.2, -3.6)], [.9, 1.4, .8], [.8, 1.2, .8], None or (0, 0, -1), .4, 7)
    # ---- body one: starved
    def starved(s):
        C, w = s.C, s.w; H = "hide"
        # trunk: a cage with skin on it, no belly
        ys = ((24.6, 3.6, 2.7, 4.0), (28.0, 4.4, 3.0, 4.9), (31.5, 2.2, 2.0, 6.0), (34.2, 3.4, 3.0, 5.8), (37.5, 6.0, 4.6, 4.9), (41.5, 6.8, 5.2, 3.2), (44.6, 5.8, 4.4, .4), (45.6, 3.6, 3.2, -3.4)); mid = lambda y: V(*[np.interp(y, [a[0] for a in ys], [a[i] for a in ys]) for i in (1, 2, 3)])
        for b, a, e in (("hips", 24.6, 32.5), ("spine", 30.5, 37.5), ("chest", 35.5, 45.6)): Y = np.linspace(a, e, 9); X = [mid(y) for y in Y]; fr = wrong(V(0, 38, -1)) - wrong(V(0, 38, 0)); C.bar(b, H, [w(0, y, x[2]) for y, x in zip(Y, X)], [x[0] * .93 for x in X], [x[1] * .93 for x in X], fr if b == "chest" else (0, 0, -1), .6)
        for e in (-1, 1):
            for i in range(7):                                                                    # ribs: they stand out of him like the staves of a wreck
                y = 44.2 - i * 1.62; x = mid(y); m = mid(y - 2.4); q = [w(e * .8, y + 1.0, x[2] + x[1] * 1.0), w(e * x[0] * .72, y + .8, x[2] + x[1] * .74), w(e * x[0] * 1.03, y - .4, x[2]), w(e * m[0] * .80, y - 1.9, m[2] - m[1] * .74), w(e * (.9 + .32 * i), y - 2.0 - .28 * i, m[2] - m[1] * (1.0 - .03 * i))]; C.bar("chest" if y > 37.2 else "spine", H if i < 5 else "bone", q, [.40, .56, .60, .52, .36], None, (0, 0, -1), .55, 10)
            C.bar("chest", H, [w(e * 1.0, 45.6, -5.2), w(e * 4.2, 46.6, -4.0), w(e * 7.6, 45.4, -1.6)], [.65, .55, .8], None, (0, 1, 0), .6, 6)                                          # collarbone
            C.bar("hips", "bone", [w(e * 1.6, 25.4, 6.6), w(e * 4.4, 28.6, 6.0), w(e * 5.3, 30.2, 3.2), w(e * 4.2, 28.2, .6)], [.8, .75, .85, .55], None, (0, 1, 0), .5, 8)                  # the wing of the pelvis has come through
            n = "R" if e < 0 else "L"; a = s.arms[n]; C.bar("clav" + n, H, [w(e * 2.4, 46.6, .8), w(e * 5.2, 46.6, 1.4), a[0], a[0] + (a[1] - a[0]) * .12], [2.2, 2.0, 2.2, 1.6], [1.8, 1.7, 2.1, 1.5], (0, 1, 0), .6, 7); C.bar("clav" + n, H, [w(e * 1.8, 47.0, 4.8), w(e * 5.4, 46.2, 5.6), w(e * 4.6, 41.6, 7.6), w(e * 3.2, 38.0, 8.2)], [.7, 1.4, 1.1, .4], [.6, .8, .7, .4], (0, .2, 1), .5, 8)      # shoulder blade
        C.bar("chest", H, [w(0, 43.6, -5.0), w(0, 40.0, -2.6), w(0, 37.2, -.4)], [.8, .9, .3], [.6, .7, .3], (0, 0, -1), .5, 5)
        C.cut("hips spine chest", H, [w(.6, 37.4, -2.2), w(.2, 33.0, .6), w(-.4, 28.4, .2), w(0, 25.6, -.6)], [.5, 1.9, 2.3, .8], .3, 8); C.bar("spine", "pit", [w(0, 36.6, 3.4), w(0, 31.4, 5.0)], [2.4, 1.6]); C.bar("hips", "pit", [w(0, 31.4, 5.0), w(0, 26, 3.6)], [1.6, 2.6])                                  # torn open from the breastbone to the groin
        s.thorns(1.0); s.neck(H)
        # arms and legs: skin on bone, cords that stand out, joints wider than what they join
        for n, J in s.arms.items():
            nm = s.M.J[n]
            for i, b in enumerate(nm):
                p, q = J[i], J[i + 1]; last = i == len(nm) - 1; r = 1.35 if n == "R" else 1.12; f = (0, 1, 0) if abs((q - p)[1]) < abs((q - p)[2]) + abs((q - p)[0]) else (0, 0, -1)
                C.bar(b, H, [p, p + (q - p) * .12, p + (q - p) * .34, p + (q - p) * .64, p + (q - p) * .90, q], [r * 1.25, r * 1.05, r * 1.10, r * .74, r * .80, r * 1.10], None, f, .4, 9); s.cords(b, p, q, r, f)
                if i: d0, d1 = unit(p - J[i - 1]), unit(q - p); o = unit(d0 - d1); C.bar(b, H, [p + o * .2 + d1 * 1.0, p + o * 1.6, p + o * 2.3 + d0 * .5], [1.2, 1.15, .45], None, f, .7)                                    # elbow
        for n, (hp, kn, hk, ft) in s.legs.items(): s.leg(n, hp, kn, hk, ft, H)
        s.hands(H); s.skull(); s.horns(); s.mask()
        # ---- the rope
        a = s.arms["R"]; b = s.arms["L"]; L = s.legs
        fr = lambda p: min((("hips", w(0, 27, 0)), ("spine", w(0, 33.5, 1)), ("chest", w(0, 41, -2)), ("neck1", (s.S["neck1"]["head"] + s.S["neck1"]["tail"]) / 2), ("neck2", (s.S["neck2"]["head"] + s.S["neck2"]["tail"]) / 2)), key=lambda q: np.linalg.norm(q[1] - p))[0]
        s.rope(fr, [w(-1.0, 27.0, -.6), w(2.6, 29.4, -1.6), w(3.4, 33.0, -1.0), w(5.0, 36.6, -3.0), w(4.0, 40.6, -5.0), w(-1.2, 42.4, -6.4), w(-5.4, 44.4, -5.6), w(-5.6, 47.4, -5.4), s.S["neck1"]["tail"] + (-3.6, 2.2, .4), s.S["neck2"]["tail"] + (-4.6, 1.2, 1.6)], [1.5, 1.7, 1.55, 1.7, 1.65, 1.7, 1.6, 1.6, 1.5, 1.5], per=3.6)                                                                    # out of the belly, over the breast, round the throat, to the face
        s.rope(fr, [w(3.0, 46.8, -5.4), w(6.4, 47.8, -1.2), w(6.4, 46.8, 5.0), w(2.0, 45.6, 8.4), w(-4.0, 45.0, 7.4), w(-7.0, 46.2, 3.4), w(-6.4, 48.0, -1.6), w(-3.0, 48.2, -5.6)], 1.55, per=3.4)                                                                                                                                  # and round the shoulders, like the yoke of an ox
        for p, r in (((( -2.6, 26.4, .4), (-3.0, 28.8, -1.6), (.4, 29.6, -2.6), (2.0, 27.2, -2.4), (-.6, 25.2, -1.6), (-3.2, 24.8, .4)), 1.55), (((-1.6, 31.6, .8), (.8, 32.4, -1.2), (2.4, 31.0, -1.0), (.2, 30.4, -2.0)), 1.2)): s.rope("hips", [w(*x) for x in p], r, per=3.0)
        s.rope("upperR", helix(a[0], a[1], 1.7, 1.5, 12, 1.0, .1, .06, .94), 1.35, per=3.2); s.rope("foreR", helix(a[1], a[2], 1.45, 1.6, 14, .4, -.35, .06, .62), [1.45] + [1.3] * 9 + [1.1, .95, .8, .5], per=3.2); s.rope("upperL", helix(b[0], b[1], 1.5, 1.6, 12, 2.0, 0, .08, .9), 1.15, per=2.9)
        s.rope("thighR", helix(L["R"][0], L["R"][1], 2.3, 1.3, 11, 1.0, -.5, .10, .82), 1.4, per=3.2); s.rope("thighL", helix(L["L"][0], L["L"][1], 2.3, 1.2, 11, -1.0, -.5, .10, .80), 1.4, per=3.2)
        s.dangling(); s.hilt(); s.gore(); g = w(0, 26, -.6)
        for x in (("hips", g + (2.6, 1.0, -1.8), (.3, .1, -1), 1.8, 8.5), ("hips", g + (-3.0, 2.4, -2.0), (-.5, .2, -1), 1.5, 6.5), ("chest", w(4.2, 38.4, -5.0), (.4, .1, -1), 1.6, 6.5), ("chest", w(-5.8, 45.4, -6.6), (-.4, 0, -1), 1.3, 5), ("head", h(-3.4, 7.8, -3.4), (-.4, .5, -1), 1.35, 4.6), ("head", h(7.3, -.6, -3.4), (.8, 0, -.7), 1.3, 5.6), ("thighR", L["R"][0] * .45 + L["R"][1] * .55 + (-.8, 1.8, -2.6), (-.3, .2, -1), 1.4, 5.4), ("thighL", L["L"][0] * .5 + L["L"][1] * .5 + (2.8, 0, -.6), (1, .1, -.3), 1.4, 5.6), ("foreR", a[1] * .66 + a[2] * .34 + (-.4, 0, -2.0), (-.2, .1, -1), 1.3, 6.0), ("upperR", a[0] * .5 + a[1] * .5 + (0, -.8, -2.0), (0, -.2, -1), 1.3, 5.5)): s.burst(*x)
        for b_, p, d, l, k in (("head", h(-6.8, 1.6, -1.0), (.3, 0, 2.0), 8.5, "film"), ("head", h(7.2, 1.0, -.8), (.3, 0, 1.9), 7.5, "film"), ("chest", w(-5.8, 37.6, 0), (2.0, 0, .4), 8.5, "film"), ("chest", w(4.6, 36.4, -1.4), (2.0, 0, .3), 7, "film"), ("chest", w(-6.8, 41, 2.4), (.3, .4, 2.4), 9, "hide"), ("chest", w(6.6, 40, 3), (.3, .3, 2.4), 8, "hide"), ("spine", w(0, 34.4, 8.6), (2.6, 0, .3), 8, "hide"), ("hips", w(-3.6, 26.4, -.6), (1.9, 0, -.2), 8.5, "film"), ("hips", w(3.4, 26.6, 0), (1.8, 0, .3), 7, "film"), ("hips", w(0, 25.6, 6.6), (2.6, 0, .2), 7, "hide"), ("upperR", a[0] * .55 + a[1] * .45 + (0, -1.2, 0), unit(a[1] - a[0]) * 2.6, 8.5, "film"), ("upperL", b[0] * .5 + b[1] * .5 + (0, -.8, 0), unit(b[1] - b[0]) * 2.4, 6, "hide"), ("foreL", b[2] * .6 + b[3] * .4 + (0, -.8, 0), unit(b[3] - b[2]) * 2.2, 6, "hide"), ("thighL", L["L"][0] * .4 + L["L"][1] * .6 + (0, -1.6, 0), unit(L["L"][1] - L["L"][0]) * 2.4, 6, "hide"), ("thighR", L["R"][0] * .4 + L["R"][1] * .6 + (0, -1.6, 0), unit(L["R"][1] - L["R"][0]) * 2.4, 6, "hide")): s.rag(b_, p, d, l, k)
        s.look = Look(1, blood=[(h(0, -8, -10), 14, 1.1), (h(0, -1.8, -10), 6.5, 1.1), (h(3.4, -1.6, -6), 5, 1.0), (h(-3.4, -1.6, -6), 5, 1.0), (w(-1, 42, -4), 11, 1.05), (w(0, 38, 2), 9, .95), (a[2] * .7 + a[1] * .3, 8, .95), (a[1], 6, .7), (b[1], 6, .7), (a[2] + (0, -9, -3), 10, .85), (b[3] + (0, -6, -5), 8, .85), (w(1, 46, 3), 9, 1.0), (w(0, 30, -1), 8, .8), (a[2], 5, .9), (L["L"][1], 6, .7), (L["R"][1], 6, .7), (w(4.5, 29.5, 4), 5, .8)], muck=[(w(0, 27, 5), 12, 1.15), (L["R"][0] + (-2, -3, 3), 11, 1.05), (L["L"][0] + (0, -4, 3), 11, 1.1), (L["R"][1], 6, .8), (L["L"][1], 6, .8), (L["R"][3], 9, 1.0), (L["L"][3], 9, 1.0), (L["R"][2], 6, .85), (L["L"][2], 6, .85), (w(-1, 26.5, -3), 9, .95), (s.S["gut3"]["tail"], 7, .9), (w(-3, 41, 8), 8, .8), (a[1] * .6 + a[2] * .4, 7, .85), (a[0] * .5 + a[1] * .5 + (0, 1, 0), 5, .7), (h(5.5, 4.5, 0), 8, 1.0), (h(-4, 7.5, -1), 7, 1.0), (h(0, 6, 2), 7, .95), (h(6.6, -2.5, -2.5), 5, .9), (w(5.4, 47, 2), 7, .9), (w(-5, 47, -1), 6, .85), (b[3], 5, .7)])
    def cords(s, b, p, q, r, F, mat=None):
        v = q - p; u = unit(v); f = unit(V(*F) - u * (u @ V(*F))); sd = np.cross(u, f)
        for a, t0, t1 in ((.6, .30, 1.02), (-.6, .36, 1.02), (2.4, .10, .85), (-2.4, .16, .8)): d = f * math.cos(a) + sd * math.sin(a); s.C.bar(b, mat or "hide", [p + v * t0 + d * r * .9, p + v * (t0 + t1) / 2 + d * r * .92, p + v * t1 + d * r * .85], [.22, .34, .26], None, F, .30, 5)
    def leg(s, n, hp, kn, hk, ft, mat, fat=1.0):
        C = s.C; e = -1 if n == "R" else 1; d0, d1, d2 = unit(kn - hp), unit(hk - kn), unit(ft - hk); o = unit(d0 - d1); v = kn - hp; up = V(0, .7, -.7); post = unit(-d2 + d1 * (d2 @ d1)); g = fat
        C.bar("thigh" + n, mat, [hp + (-e * .6, .4, 0), hp + v * .2, hp + v * .5 + up * .3, hp + v * .82, kn], [2.1 * g, 2.2 * g, 1.8 * g, 1.35 * g, 1.7 * g], [2.4 * g, 2.6 * g, 2.2 * g, 1.5 * g, 1.7 * g], up, .5, 9); s.cords("thigh" + n, hp, kn, 1.6 * g, up, mat)
        C.bar("thigh" + n, mat, [kn + o * 1.2 - d0 * 1.0, kn + o * 1.85, kn + o * 1.3 + d1 * .8], [.7, 1.15, .6], [.5, .6, .4], o, .4)                                           # kneecap
        w = hk - kn; C.bar("shin" + n, mat, [kn + d1 * .2, kn + w * .2 + post * .5, kn + w * .42 + post * .5, kn + w * .75, hk], [1.6 * g, 1.45 * g, 1.2 * g, .85, 1.25], [1.7 * g, 1.8 * g, 1.5 * g, .95, 1.3], (0, 0, -1), .5, 9); C.bar("shin" + n, mat, [kn + o * 1.1 + d1 * .8, kn + w * .4 + o * .75, hk - d1 * 1.6 + o * .4], [.55, .42, .3], None, o, .4, 6)
        tip = s.O.tips[n] if hasattr(s.O, "tips") else hk - d2 * 2.4; hl = "heel" + n
        if hl in s.S.names(): t0 = s.S[hl]["head"]; C.bar(hl, "sinew" if mat != "hide" else mat, [t0, t0 * .5 + tip * .5 - post * .2, tip], [.75, .40, .55], [.6, .45, .55], post, .3, 7)
        C.bar("meta" + n, mat, [tip, hk, hk * .5 + ft * .5 + (0, .2, .1), ft + (0, .3, -.2)], [.85, 1.05, .82 * g, 1.25], [1.0, 1.3, .95 * g, 1.15], (0, 0, -1), .5, 8)
        for i in (-1, 0, 1): x = ft + (-e * .5 + i * 1.6, -.75, -4.2); C.bar("foot" + n, mat, [ft + (i * .5, .2, 0), ft + (-e * .2 + i * 1.0, .1, -2.2), x], [1.05, .80, .85], None, (0, 1, 0), .5, 5); C.bar("foot" + n, mat, [x, x + (i * .5, .65, -1.4), x + (i * .8, -.1, -2.7)], [.85, .62, .72], None, (0, 1, 0), .3, 6); y = x + (i * .8, -.05, -2.5); s.claw("foot" + n, [y + (0, .2, .5), y + (i * .3, .45, -1.3), y + (i * .5, -1.0, -3.3)], [1.2, .95, .08], (0, 1, 0))
        C.bar("foot" + n, mat, [ft + (0, -.1, .6), ft + (-e * .3, -.6, -3.8)], [1.3, 2.1], [1.1, .75], (0, 1, 0), .7)
    def thorns(s, k, mat="bone"):
        for i, (y, z) in enumerate(((27, 8), (30, 8.2), (33, 8.4), (36, 9.0), (39, 9.0), (42, 8.0), (45, 5.4), (47.4, 1.4), (48.2, -2.6))):
            p = wrong((0, y, z)); g = i / 8; bk = unit(V(0, .8 + .9 * g ** 2, 1 - .7 * g)); L = (3.6 + 4.6 * math.sin(math.pi * min(1, .15 + g * .9))) * k * (1, .75, 1.1, .85)[i % 4]; b = "hips" if i < 2 else "spine" if i < 3 else "chest" if i < 7 else "neck1"
            s.C.bar(b, mat, [p - bk * 1.6, p + bk * L * .3, p + bk * L * .7 + (0, -.4, 0), p + bk * L + (0, -1.3, 0)], [1.0, .66, .42, .06], [1.4, .95, .6, .08], (0, 1, 0), .4, 7); s.C.bar(b, mat, [p - bk * 1.0 + (-1.5, 0, 0), p - bk * .2, p - bk * 1.0 + (1.5, 0, 0)], [.35, .8, .35], None, (0, 1, 0), .5)
    def neck(s, mat, fat=1.0):
        for b in ("neck1", "neck2"):
            p, q = s.S[b]["head"], s.S[b]["tail"]; v = q - p; u = unit(v); f = unit(V(0, 1, 0) - u * u[1]); sd = np.cross(u, f); s.C.bar(b, mat, [p - v * .1, p + v * .5, q + v * .1], [2.0 * fat, 1.7 * fat, 1.9 * fat], [2.2 * fat, 1.9 * fat, 2.0 * fat], f, .5, 5)
            for a in (-2.6, -1.5, -.6, .6, 1.5, 2.6): d = f * math.cos(a) + sd * math.sin(a); s.C.bar(b, mat, [p - v * .1 + d * 2.0 * fat, p + v * .5 + d * 1.75 * fat, q + v * .1 + d * 1.9 * fat], [.55, .45, .5], None, f, .35)
    def mask(s, live=False, part=0):
        """the face of the clay tablets: a single bowel without an end. It rings both eyes, runs down the nose as two lines, folds back along the lip and climbs over the skull in rows. part: how much of it has been torn off (0 none, 1 his right half)"""
        P = lambda *a: [h(*p) for p in a]; r = Z_; k = "head"; f = TILT @ V(0, 0, -1); one = lambda pts, R, per=2.9, w_=.15: s.rope(k, P(*pts), np.array(R, float) * r if not np.isscalar(R) else R * r, per=per * r, F=f, wave=w_, ends=False, tube=False)
        S_ = (-1, 1) if not part else (1,)
        for e in S_:
            one([(e * 1.0, 4.0, -6.6), (e * 2.7, 5.9, -6.0), (e * 5.4, 5.7, -4.2), (e * 7.1, 2.6, -2.9), (e * 6.5, -1.4, -3.6), (e * 4.1, -2.7, -5.6), (e * 1.9, -1.4, -7.5), (e * .95, 1.4, -7.7), (e * .9, 3.8, -6.8)], 1.05, 2.5)                                                              # the ring round the eye
            one([(e * 1.0, 3.6, -7.2), (e * .95, 1.4, -8.9), (e * .9, -.2, -11.2), (e * 1.5, -1.3, -12.3), (e * 2.7, -1.5, -10.9), (e * 3.4, -1.9, -8.4), (e * 4.6, -2.3, -5.6), (e * 6.8, -2.0, -2.0), (e * 7.6, .4, -.6), (e * 7.3, 3.4, -.6), (e * 5.6, 6.2, -1.8)], [.92, .95, .95, .9, .95, 1.0, 1.15, 1.2, 1.2, 1.15, 1.1], 2.6)          # down the nose, round the nostril, back along the lip and up the cheek
        if not part: one([(5.6, 6.2, -1.8), (3.0, 7.4, -2.8), (0, 7.6, -3.6), (-3.0, 7.4, -2.8), (-5.8, 6.3, -1.4), (-5.8, 6.0, -.2), (-3.0, 7.9, -.8), (0, 8.4, -1.0), (3.0, 7.9, -.8), (5.8, 6.0, .4), (6.4, 4.4, 2.0), (3.4, 7.4, 2.0), (0, 8.0, 1.8), (-3.4, 7.4, 2.0), (-6.4, 4.4, 2.2), (-6.8, 1.6, 1.4), (-6.6, -1.6, .2)], 1.18, 2.8)          # in rows over the skull, like a brain
        else: one([(5.2, 5.6, -2.8), (3.0, 7.0, -3.2), (.8, 7.2, -3.4), (.6, 7.8, -1.2), (3.0, 7.9, -.8), (5.8, 6.0, .4), (6.4, 4.4, 2.0), (3.4, 7.4, 2.2), (.6, 7.4, 2.2)], 1.15, 2.8)
    def strand_(s, name, w0, w1, per=2.6, mat="gut"):
        i = 1; nm = []
        while f"{name}{i}" in s.S.names(): nm.append(f"{name}{i}"); i += 1
        if not nm: return
        pts = [s.S[b]["head"] for b in nm] + [s.S[nm[-1]]["tail"]]; n = len(nm)
        for i, b in enumerate(nm): a, e = w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n; u = unit(pts[i + 1] - pts[i]); s.rope(b, [pts[i] - u * .4, pts[i] * .5 + pts[i + 1] * .5, pts[i + 1] + u * .2], [a, (a + e) / 2, e * (.6 if i == n - 1 else 1)], per=per, F=(0, 0, -1), ends=False, mat=mat, tube=False); s.jobs.append(("wrap", b, [pts[i] - u * .5, pts[i] * .72 + pts[i + 1] * .28, pts[i] * .3 + pts[i + 1] * .7, pts[i + 1] + u * (.3 if i < n - 1 else .9)], dict(sides=5, R=3.2, base=False), None))
    def dangling(s):
        for nm, a, b in ((("cordA", 1.15, .7), ("cordB", 1.15, .7), ("cordC", .85, .5), ("cordD", .85, .5)) if s.ph < 3 else ()) + (("gut", 1.35, .85),): s.strand_(nm, a, b)
        for nm, a, b in (("gutB", 1.7, 1.1), ("gutC", 1.5, 1.0), ("gutD", 1.6, 1.1)): s.strand_(nm, a, b, 3.2)
    def hilt(s):
        """Gilgamesh's sword, broken off in his back; in the last two bodies he has it in his fist, and light takes the place of the blade"""
        C = s.C; gp = lambda q: gilt(q.P, .60); L_ = s.lofts
        def gr(q): P = q.P; x = np.sin((q.s / 1.1 + q.th / (2 * np.pi)) * 2 * np.pi); m = fb(P, 1, 115, 2) - .5; return ramp(GRIP, .5 + .25 * x + .5 * m), .3 * x, .6 + 0 * m
        if s.ph < 3:
            sb, a, g, t, gx = "chest", V(1.2, 45.5, 3.0), V(2.6, 51.5, 7.4), V(3.6, 56.6, 10.6), V(4.8, -1, .3); e = unit(t - g); L_.append((sb, [a, g], [3.6, 4.0], s.steelp, (0, 0, -1), .34)); f = V(0, 0, -1)
        else:
            sb = "sword"; Hd = s.O.hands["R"]; wr = s.S["handR"]["head"]; sd = unit(np.cross(Hd.back, Hd.along)); sd = sd * (1 if sd[0] > 0 else -1); m = wr + Hd.along * 5.6 * HS - Hd.back * 1.7 * HS; g, t = m + sd * 3.4 * HS, m - sd * 4.0 * HS; gx = Hd.along * 4.6 + Hd.back * .4; e = unit(t - g); f = Hd.along; u = -e
            L_.append((sb, [g, g + u * 3.2, g + u * 5.4 + f * 1.2], [3.6, 3.2, .3], s.steelp, f, .30)); C.bar("blade", "glow", [g + u * x + f * y for x, y in ((2.2, 0), (8, .3), (14, 1.6), (20, 4.6), (25, 5.8), (29.5, 3.6), (31.5, -.6), (31, -4.0))], [.30, .38, .4, .42, .42, .4, .3, .06], [1.1, 1.5, 1.7, 2.2, 2.5, 2.1, 1.3, .1], f, .02, 18); s.jobs.append(("skin", "blade", 60, dict(step=.3), sb))
        L_.append((sb, [g - gx, g - gx * .72, g, g + gx * .72, g + gx], [2.9, 1.8, 2.5, 1.8, 2.9], gp, f, 1, 5)); L_.append((sb, [g, g * .5 + t * .5, t], [1.7, 2.0, 1.7], gr, f, 1, 6)); L_.append((sb, [t - e * .5, t + e * .4, t + e * 1.6, t + e * 2.5], [1.6, 3.3, 3.1, .9], gp, f, 1, 6))
        i = 1
        while f"link{i}" in s.S.names():
            b = f"link{i}"; p, q = s.S[b]["head"], s.S[b]["tail"]; v = q - p; n = unit(np.cross(v, (0, 0, 1) if i % 2 else (1, 0, 0))); c = (p + q) / 2; L = np.linalg.norm(v) * .62; pts = [c + unit(v) * L * math.cos(x) + n * 1.05 * math.sin(x) for x in np.linspace(0, 2 * math.pi, 11)]; s.lofts.append((b, [p - v * .12, p + v * .14, q - v * .14, q + v * .12], [1.0, 2.2, 2.2, 1.0], s.steelp, np.cross(unit(v), n) + 1e-3, .7)); i += 1
        if s.ph > 2: c = s.S[f"link{i - 1}"]["tail"]; s.lofts.append((f"link{i - 1}", curve([c + (0, .8, 0), c + (0, -2.2, 0), c + (-1.4, -4.4, 0), c + (-3.6, -4.4, 0), c + (-4.6, -2.2, 0), c + (-4.2, -.4, 0)], 8), [1.3, 1.6, 1.7, 1.6, 1.4, 1.1, .8, .1], s.steelp, (0, 0, -1)))
    def steelp(s, q): P = q.P; m = fb(P, 1.4, 111, 3) - .5; c = ramp(STEEL, .5 + .7 * m); return mix(c, (88, 42, 20), sm(fb(P, 1.4, 113, 3), .52, .64) * .75), .3 * m, 1.1 + 0 * m
    def tongue(s):
        """out through the gap between the halves of the jaw, ripped lengthwise"""
        def f(q): P = q.P; m = fb(P, 1.3, 151, 3) - .5; g = fb(P * (1, .3, 1), .7, 153, 2) - .5; c = ramp(hx("050308", "120b16", "2a1c26", "4c3638", "7c6258") if s.ph > 2 else hx("120407", "35100f", "64242a", "8d4a48", "bb8a78"), .55 + .7 * m + .4 * g); k = sm(np.abs(fb(P * (1, .4, 1), 2.0, 155, 2) - .5), .03, .005); c = mix(c, (20, 8, 30) if s.ph > 2 else (96, 8, 10), k * .9); c = mix(c, (150, 128, 84), sm(m, .08, .2) * .35); return c, .4 * m - .5 * k + .2 * g, .9 + 0 * m
        pts = [s.S[f"tongue{i}"]["head"] for i in range(1, 5)] + [s.S["tongue4"]["tail"]]; Hf = TILT @ V(0, 0, -1); w = [3.2, 3.8, 4.4, 4.0, 3.0]
        for i in range(4): a, b = pts[i], pts[i + 1]; u = unit(b - a); s.lofts.append((f"tongue{i + 1}", [a - u * .5, a * .5 + b * .5, b + u * .3], [w[i], (w[i] + w[i + 1]) * .54, w[i + 1]], f, Hf, .40, 6))
        for nm, k in (("tongueR", 1.9), ("tongueL", 1.7)):
            for i in (1, 2): b = s.S[f"{nm}{i}"]; s.lofts.append((f"{nm}{i}", [b["head"], b["head"] * .5 + b["tail"] * .5, b["tail"]], [k * (1 if i == 1 else .8), k * (.95 if i == 1 else .6), k * (.8 if i == 1 else .05)], f, Hf, .42, 5))
        for i in (1, 2):
            if f"tonguerag{i}" in s.S.names(): b = s.S[f"tonguerag{i}"]; s.lofts.append((f"tonguerag{i}", [b["head"], b["head"] * .5 + b["tail"] * .5, b["tail"]], [.5, 1.2 if i > 1 else .5, .1], f, Hf, .4, 4))
        sl = lambda q: (ramp(TAR, .3 + .6 * (fb(q.P, .7, 157, 2) - .5)) if s.ph > 2 else ramp(hx("4a0a0d", "7c1a1a", "b0443a", "dba08a"), .55 + .9 * (fb(q.P, .7, 157, 2) - .5)), 0 * q.v, 1.8 + 0 * q.v)
        for b in s.S.names():
            if b.startswith("drool"): p, L = s.S[b]["head"], s.S[b]["L"]; s.lofts.append((b, [p + (0, -L * t, 0) for t in (0, .45, .88, 1)], [.5, .22, .62, .1], sl, (0, 0, -1), 1, 3))
    def eyes(s):
        """one golden slit, the same eye that falls, lies on the ground and sits in the sword; the other is dead until the last body"""
        blind = s.ph < 4
        for n, e in (("R", -1), ("L", 1))[:1 if s.ph == 2 else 2]:                                     # 1: one eye alive, one dead. 2: the dead one is gone, something black looks out. 3: both. 4: it pours
            b = s.S["eye" + n]; c0 = b["head"] + unit(b["tail"] - b["head"]) * .0; lk = unit(b["tail"] - b["head"]); X = unit(np.cross(TILT @ V(0, 1, 0), lk)) * -1; Y = np.cross(lk, X); Y = Y if Y @ (TILT @ V(0, 1, 0)) > 0 else -Y; c = c0 + lk * 1.9 + Y * .75; r = 1.85 * Z_; dead = blind and n == "L"
            _ = 0
            def f(q, c=c, X=X, Y=Y, r=r, dead=dead, lk=lk):
                d = nrm_(q.P - c); x, y = d @ X, d @ Y; m = np.hypot(x, y); a = np.arctan2(y, x); fr = (d @ lk) > 0; no = fb(q.P, .5, 161, 3) - .5; iris = sm(m, .74, .66)
                c_ = ramp(hx("3a0806", "8a2a0c", "d8860f", "f6c93a", "fff2a0"), .92 - .75 * m / .74 + .9 * no * .5 + .12 * np.sin(a * 17 + 9 * no)); w_ = ramp(hx("2a0a08", "7a2c1c", "b88a50", "e0cf98"), .62 + .8 * no - .3 * m); v = np.abs(np.sin(a * 5 + 3 * m + 4 * no)) < .12; w_ = np.where((v & (m > .5))[..., None], np.array((130, 12, 10.)), w_)
                if dead: c_ = ramp(hx("3a3830", "77766a", "a9a896", "d6d6c4"), .6 + 1.2 * no - .3 * m); pu = np.zeros(m.shape)
                else: pu = sm(np.abs(x) * 2.6 + np.abs(y) * .52, .40, .33)
                o = w_ * (1 - iris[..., None]) + c_ * iris[..., None]; o = mix(o, (20, 6, 3), np.clip(1 - np.abs(m - .72) / .06, 0, 1) * .85); o = o * (1 - pu[..., None]) + np.array((4, 1, 1.)) * pu[..., None]; o = np.where(((np.hypot(x + .32, y - .40) < .12) & fr)[..., None], np.array((255, 250, 230.)), o); return np.where(fr[..., None], o, w_ * .5)
            K = 8; ring = lambda z, q: [c + lk * z * r + (X * math.sin(t) + Y * math.cos(t)) * q * r for t in np.arange(K) * 2 * math.pi / K]; A, B_ = ring(.35, .94), ring(.86, .52)
            pn = mat_(f, 13, True); ar = lambda u, v: NS(N=np.broadcast_to(lk, u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u)
            for i in range(K): j = (i + 1) % K; s.B.face("eye" + n, (A[i], A[j], B_[j], B_[i]), c - lk, pn, ar, 13)
            for q in ((0, 1, 2, 3), (3, 4, 7, 0), (4, 5, 6, 7)): s.B.face("eye" + n, tuple(B_[i] for i in q), c - lk, pn, ar, 13)
    # ---- what bodies 0, 2 and 3 have in common: the skeleton
    def ribcage(s, open_=0., broken=(), mat="bone"):
        """spine, ribs, breastbone, pelvis, in the wrung line of his back. open_: how far the front has sprung apart, like a gate"""
        C, w = s.C, s.w; ax = [(24.5, 6.6), (26.5, 7.2), (28.5, 7.8), (30.5, 8.3), (32.5, 8.6), (34.5, 8.8), (36.5, 8.8), (38.5, 8.4), (40.5, 7.6), (42.5, 6.4), (44.2, 4.6), (45.2, 2.2), (45.6, -.6), (45.6, -3.4)]
        for i, (y, z) in enumerate(ax): b = "hips" if y < 32 else "spine" if y < 37 else "chest"; b = "neck1" if i == 13 else b; p, q = ax[max(0, i - 1)], ax[min(len(ax) - 1, i + 1)]; u = unit(V(0, q[0] - p[0], q[1] - p[1])); C.bar(b, mat, [w(0, y - u[1] * .8, z - 1.6 - u[2] * .8), w(0, y, z - 1.6), w(0, y + u[1] * .8, z - 1.6 + u[2] * .8)], [1.35, 1.0, 1.35], None, (0, 0, 1), .12); C.bar(b, mat, [w(-1.9, y, z - .9), w(0, y, z - 1.2), w(1.9, y, z - .9)], [.4, .6, .4], None, (0, 1, 0), .3)
        prof = lambda y: V(*[np.interp(y, (31, 34, 38, 42, 45), a) for a in ((4.2, 5.4, 6.7, 6.9, 5.0), (3.6, 4.6, 5.4, 5.2, 4.0), (5.6, 5.4, 4.4, 2.6, -.2))])
        for e in (-1, 1):
            for i in range(8):
                y = 45.0 - i * 1.62; x, m, l = prof(y), prof(y - 2.0), prof(y - 3.2); g = open_ * (1 - .08 * i); cut_ = (e, i) in broken; X = [w(e * 1.0, y + .8, x[2] + x[1] * 1.0), w(e * x[0] * .74, y + .9, x[2] + x[1] * .74), w(e * x[0] * 1.04, y - .4, x[2]), w(e * (m[0] * .84 + g * 2.6), y - 1.9 + g * .4, m[2] - m[1] * .74 - g * 2.2), w(e * ((1.0 if i < 5 else 2.4) + g * 6.2), y - 2.7 + g * 1.6, l[2] - l[1] * 1.0 - g * 4.4)]; X = X[:3] if cut_ else X; W = [.50, .66, .74, .62, .30][:len(X)]
                if cut_: W[-1] = .25
                s.stave("chest" if y > 37.4 else "spine", mat, X, W, [q * .72 for q in W])
            C.bar("chest", mat, [w(e * .8, 45.8, -5.4), w(e * 4.2, 47.0, -4.0), w(e * 7.8, 45.8, -1.0)], [.7, .55, .8], None, (0, 1, 0), .2, 7); n = "R" if e < 0 else "L"; a = s.arms[n]
            C.bar("clav" + n, mat, [w(e * 1.8, 47.2, 5.2), w(e * 5.6, 46.6, 5.8), w(e * 4.8, 41.6, 8.0), w(e * 3.2, 37.6, 8.8)], [.8, 2.2, 1.7, .3], [.35, .5, .4, .2], (0, .3, 1), .3, 9); C.bar("clav" + n, mat, [w(e * 2.4, 46.8, 5.4), w(e * 5.6, 47.4, 3.6), a[0]], [.45, .6, 1.5], None, (0, 1, 0), .4, 6)
            C.bar("hips", mat, [w(e * .8, 25.0, 6.8), w(e * 3.6, 28.6, 7.4), w(e * 5.2, 30.6, 4.4), w(e * 4.4, 28.4, 1.0), w(e * 3.0, 25.6, 1.4), w(e * .8, 24.6, -.4)], [1.1, 1.5, 1.0, .8, 1.0, .8], [.7, .6, .7, .7, .9, .7], (0, .2, 1), .5, 12); C.bar("hips", mat, [w(e * 3.4, 26.0, 4.4), w(e * 3.4, 26, 4.6)], 1.8, None, (0, 1, 0), .5)
        if not open_: C.bar("chest", mat, [w(0, 44.2, -5.2), w(0, 40.0, -3.2), w(0, 37.6, -1.6)], [1.0, 1.1, .4], [.45, .45, .3], (0, 0, -1), .3, 6)
        for b in ("neck1", "neck2"):
            p, q = s.S[b]["head"], s.S[b]["tail"]; v = q - p; u = unit(v); f = unit(V(0, 1, 0) - u * u[1])
            for t in (.18, .52, .86): c = p + v * t; C.bar(b, mat, [c - u * .75, c, c + u * .75], [1.4, 1.05, 1.4], None, f, .12); C.bar(b, mat, [c, c + f * 2.5 - u * .6], [.8, .15], None, u, .3); C.bar(b, mat, [c + np.cross(u, f) * 2.0, c - np.cross(u, f) * 2.0], .45, None, f, .3)
        s.thorns(.8, mat)
    def stave(s, bone, mat, X, W, D):
        """one rib, with faces of its own: thinned together with its neighbours a cage turns to splinters"""
        s.nr += 1; p = f"~{s.nr}"; F = (0, 1, 0); Q = s.C.bar(p, mat, X, np.array(W) * 1.12, np.array(D) * 1.2, F, .1, 13); k = [0, 3, 6, 9, 12]; s.jobs.append(("wrap", p, Q[k], dict(sides=4, R=2.0, base=False, F=F, turn=0), bone)); s.over.setdefault(bone, []).append(p)
    def bonelimbs(s, mat="bone"):
        for n, J in s.arms.items():
            for i, b in enumerate(s.M.J[n]):
                if not s.has(b): continue
                p, q = J[i], J[i + 1]; f = (0, 1, 0) if abs((q - p)[1]) < abs((q - p)[0]) + abs((q - p)[2]) else (0, 0, -1); s.longbone(b, p, q, 1.15 if n == "R" else 1.0, f, mat, bow=.5, two=1.15 if b.startswith("fore") else 0)
        for n, (hp, kn, hk, ft) in s.legs.items():
            e = -1 if n == "R" else 1; s.longbone("thigh" + n, hp, kn, 1.45, (0, .7, -.7), mat, bow=.6); o = unit(unit(kn - hp) - unit(hk - kn))
            if s.has("shin" + n): s.C.bar("thigh" + n, mat, [kn + o * 1.9 - unit(kn - hp) * .8, kn + o * 2.3, kn + o * 1.9 + unit(hk - kn) * .8], [.6, 1.0, .5], [.5, .55, .4], o, .3); s.longbone("shin" + n, kn, hk, 1.25, o, mat, bow=.4, two=.95); s.foot_(n, hk, ft, e, mat)
    def foot_(s, n, hk, ft, e, mat):
        C = s.C; d2 = unit(ft - hk); tip = s.O.tips[n] if hasattr(s.O, "tips") and n in s.O.tips else hk - d2 * 2.4; C.bar("meta" + n, mat, [tip, hk, hk * .5 + ft * .5 + (0, .2, .1), ft + (0, .3, -.2)], [.95, .95, .62, 1.1], None, (0, 0, -1), .4, 9)
        if "heel" + n in s.S.names(): t0 = s.S["heel" + n]["head"]; C.bar("heel" + n, "sinew" if s.ph == 2 else "tar" if s.ph == 3 else mat, [t0, t0 * .5 + tip * .5, tip], [.6, .32, .5], None, (0, 0, 1), .3, 5)
        for i in (-1, 0, 1): x = ft + (-e * .5 + i * 1.6, -.75, -4.2); C.bar("foot" + n, mat, [ft + (i * .7, .1, 0), ft + (-e * .2 + i * 1.1, .1, -2.2), x], [.85, .48, .72], None, (0, 1, 0), .15, 5); C.bar("foot" + n, mat, [x, x + (i * .5, .55, -1.4), x + (i * .8, -.1, -2.7)], [.72, .42, .60], None, (0, 1, 0), .15, 6); y = x + (i * .8, -.05, -2.5); s.claw("foot" + n, [y + (0, .2, .5), y + (i * .3, .45, -1.3), y + (i * .5, -1.0, -3.3)], [1.2, .95, .08], (0, 1, 0))
    def web(s, b, pts, r0, r1, mat="meat", k=.3, n=9): s.C.bar(b, mat, pts, [r0] + [(r0 + r1) / 2 * .55] * (len(pts) - 2) + [r1], None, (0, 0, -1), k, n)
    # ---- gore with a body of its own
    def cloth(s, kind, hole=.5):
        """what hangs in rags: hide, meat, film (the thin skin that held his bowels), blood in strings, sinew. The edge goes to threads"""
        R = dict(hide=(HIDE, .62), meat=(RED, .52), film=(GUT, .50), web=(SIN, .62), fray=(SIN, .74), ooze=(TAR, .30), drop=(hx("300305", "6a0a0c", "a81412", "e0503c"), .5), blood=(hx("1c0203", "5a0a0a", "9a1210", "d04a38"), .5), sinew=(SIN, .60))[kind]
        def f(q):
            P = q.P; x = (q.u if hasattr(q, "u") else q.v) * 1.; f_ = np.stack((q.l[..., 0], q.l[..., 1] * .16, 0 * x + q.seed * .73), -1); g = fb(f_, .55, 361, 3) - .5; m = fb(P, 1.4, 363, 3) - .5; c = ramp(R[0], R[1] + .8 * g + .6 * m - .2 * q.v)
            if kind == "film": c = mix(c, (128, 22, 22), sm(vein(P, 1.5, 365), .05, .01) * .8)
            if kind not in ("blood", "drop", "ooze"): c = mix(c, (112, 10, 12), sm(fb(P * (1, .3, 1), 1.6, 367, 3) + .16 * q.v, .52, .62) * .85)
            top = .12 if kind == "blood" else .30; cutat = hole * np.clip((q.v - top) / (1 - top), 0, 1) ** (.6 if kind == "blood" else 1.) + (.30 if kind == "film" else 0) * hole * (fb(P, 1.7, 369, 2) > .56); cutat = 1.25 * np.clip(1 - np.abs(q.v - .5) * 1.7, 0, 1) if kind == "web" else cutat
            if kind == "fray": return c, .4 * g, 1.3 + 0 * g, np.abs(getattr(q, "th", 0 * q.v)) > np.maximum(1 - q.v, .22)
            if kind in ("drop", "ooze"): u_ = np.abs(getattr(q, "th", 0 * q.v)); w_ = np.interp(q.v, (0, .10, .35, .78, .90, .97, 1), (1.0, .55, .30, .20, .62, .50, 0)); return c, .2 * m, 1.9 + 0 * g, u_ > np.maximum(w_, .30)
            th = fb(f_ + 7, .8 if kind != "blood" else .5, 371, 2); return c, .5 * g + .3 * m, 1.6 + 0 * g, th < .28 + .42 * cutat - .30 * (q.v < .08) - .30 * (kind == "web") * (q.v > .92)
        return paint_(f, 3.2 if s.fast else 6.5, .3)
    def rag(s, b, p, d, L, kind="film", hole=.8, lean=(0, 0, 0)):
        """p the middle of the upper edge, d half of it, L how far it hangs"""
        p, d, l = V(*p), V(*d), V(*lean); u = np.cross(d, (0, 1, 0)); u = unit(u) if np.linalg.norm(u) > .1 else V(0, 0, 1); s.rags.append((b, (p - d, p + d, p + d * .72 + (0, -L, 0) + l, p - d * .8 + (0, -L * .94, 0) + l), kind, hole, u))
    def burst(s, b, p, out, r, L, mat="dung"):
        """a bowel that has given way: the load hangs out, the wall is turned back round the hole"""
        p, o = V(*p), unit(V(*out)); s.nr += 1; q = f"~{s.nr}"; g = [p - o * .5, p + o * r * .7, p + o * r * .9 + (.1, -L * .3, 0), p + o * r * .6 + (-.2, -L * .66, .1), p + o * r * .5 + (.1, -L, .1)]; Q = s.C.bar(q, mat, g, [r * .6, r * .85, r * .72, r * .44, r * .12], None, o + 1e-3, .4, 9)
        for i in range(3): s.C.bar(q, mat, [g[1] + (0, -L * .22 * i, 0) + s.rg.normal(0, .35, 3) * r * .6], .1) if False else s.C.bar(q, mat, [g[1 + i % 3] + s.rg.normal(0, .4, 3) * r * .5, g[1 + i % 3] + s.rg.normal(0, .5, 3) * r * .6], r * .42, None, o + 1e-3, .5)
        s.jobs.append(("wrap", q, Q[[0, 2, 3, 5, 7, 8]], dict(sides=6, R=4.0, base=False, tip=True, F=o + 1e-3), b)); s.over.setdefault(b, []).append(q); a = unit(np.cross(o, (0, 1, .01))); c = np.cross(a, o)
        for i in range(3): x = i * 2.1 + .5; d = a * math.sin(x) + c * math.cos(x); t = np.cross(o, d); e = p + d * r * .4; s.rags.append((b, (e - t * r * .6, e + t * r * .6, e + t * r * .4 + d * r * .9 + o * r * .8, e - t * r * .35 + d * r * .95 + o * r * .6), "film" if mat == "dung" else "meat", .45, o))
    def gore(s):
        """rags and strings every wet body has at the mouth"""
        for e in (-1, 1):
            q = "jawR" if e < 0 else "jawL"
            for x, y, z, w_, L in ((4.4, -8.6, -2.4, 1.5, 6.5), (3.6, -9.6, -7.0, 1.7, 5.0), (2.0, -10.4, -11.0, 1.4, 7.5)): s.rag(q, jw(e * x, y, z), TILT @ V(-e * .35, -.12, -1) * w_, L, "blood", .95)
            s.rag(q, jw(e * 4.0, -8.0, -5.0), TILT @ V(0, 0, -1.6), 4.6, "meat", .7, (0, 0, .6)); s.rag("head", h(e * 3.0, -2.2, -4.4), TILT @ V(-e * .1, 0, -1.5), 3.8, "meat", .8); s.rag("head", h(e * 2.4, -2.4, -8.4), TILT @ V(-e * .3, 0, -1.4), 3.0, "meat", .85)
    def tearing(s):
        """the last body has grown faster than it can hold: bellies of muscle split, pulled off the bone at one end and rolled up; the tendon that held them is stretched to strings, or has snapped and curls away"""
        C = s.C; ax = lambda p, q, f: (lambda v: (v, unit(v), unit(V(*f) - unit(v) * (unit(v) @ V(*f)))))(q - p)
        def split(b, p, q, f, r, t0, t1, w_=.55):                                                # the skin of the muscle has burst and its inside wells out between two lips
            v, u, d = ax(p, q, f); sd = np.cross(u, d); a, e = p + v * t0 + d * r, p + v * t1 + d * r; m = (a + e) / 2; w_ = w_ * 1.7; C.cut(b, "meat", [a, m + d * .2, e], [w_ * .25, w_, w_ * .25], .15, 7, [.9, 1.7, .9], d); C.bar(b, "raw", [a - d * .9, m - d * .15, e - d * .9], [w_ * .4, w_ * .80, w_ * .4], [.5, .8, .5], d, .3, 7)
            C.bar(b, "tar", [a + (m - a) * .45 - d * .1, m + d * .42, e + (m - e) * .45 - d * .1], [w_ * .22, w_ * .52, w_ * .22], [.4, .55, .4], d, .4, 7); C.bar(b, "glow", [a + (m - a) * .6 + d * .55, m + sd * .15 + d * 1.02, e + (m - e) * .6 + d * .55], [.10, .20, .10], None, d, .1, 6); s.black.append((m, 2.6 + w_, .95)); s.drip(b, m + d * .5 + (e - m) * .5, 1.6 + 1.2 * s.rg.random(), .42)
            for x in (-1, 1): C.bar(b, "meat", [a - d * .3, m + sd * x * w_ * 1.15 + d * .15, e - d * .3], [.35, .55, .35], [.4, .75, .4], d, .22, 7)
        def off(b, p, q, f, r, t0, t1, thick, roll=1.):                                          # still held at t0; torn off at t1, and it stands away from the bone like a peeled bark
            v, u, d = ax(p, q, f); sd = np.cross(u, d); sg = np.sign(t1 - t0); L = float(np.linalg.norm(v)) * abs(t1 - t0); u = u * sg; a = p + v * t0 + d * r * .8; thick = thick * 1.35; K = [a - u * 1.0 - d * .6, a + u * L * .22 + d * 1.0, a + u * L * .46 + d * 3.0 * roll, a + u * L * .62 + d * 5.6 * roll, a + u * L * .56 + d * 7.8 * roll]; s.nr += 1; n_ = f"~{s.nr}"
            Q = C.bar(n_, "meat", K, [thick * .8, thick * 1.2, thick * 1.25, thick * 1.0, thick * .55], [thick * .6, thick * .85, thick * .85, thick * .65, thick * .35], d, .3, 13); C.bar(n_, "raw", [Q[-3], Q[-1], Q[-1] + (Q[-1] - Q[-2]) * .7], [thick * .5, thick * .75, thick * .25], [thick * .4, thick * .5, thick * .2], d, .2); s.jobs.append(("wrap", n_, Q[[0, 3, 5, 7, 9, 11, 12]], dict(sides=6, R=5.5, base=False, F=sd), b)); s.over.setdefault(b, []).append(n_)
            g0, g1 = p + v * (t0 + (t1 - t0) * .34), p + v * (t1 + (1.0 - t1) * .3 * (sg > 0)); C.cut(b, "meat", [g0 + d * r * 1.1, (g0 + g1) / 2 + d * r * .75, g1 + d * r * .9], [r * .5, r * 1.0, r * .75], .3, 7)                    # the bed it lay in, open down to the bone
            C.bar(b, "bone", [g0 - u * 1.2 + d * r * .05, (g0 + g1) / 2 + d * r * .05, g1 + u * .6 + d * r * .10], [r * .50, r * .36, r * .55], None, d, .2, 7); C.bar(b, "raw", [g0 - u * .8 + d * r * .3, g0 + u * .3 + d * r * .35], [r * .75, r * .35], None, d, .3)
            end, root = Q[-1], p + v * t1 + d * r * .35; mid = (g0 + g1) / 2
            q = s.hang(b, end, 7); [s.bleed(q, end + sd * x * thick * .5 - (0, .3, 0), 3.0 + 6.0 * s.rg.random(), .30) for x in (-.8, -.2, .5, 1.)]; s.rags.append((q, (end - sd * thick * .8, end + sd * thick * .8, end + sd * thick * .6 - (0, 5.5, 0), end - sd * thick * .6 - (0, 6.5, 0)), "blood", .9, d))
            C.bar(b, "tar", [g0 + d * r * .30 - sd * r * .45, mid + d * r * .18 - sd * r * .62, g1 + d * r * .25 - sd * r * .35], [.45, .85, .35], [.4, .6, .3], d, .5, 7); C.bar(b, "tar", [g0 + d * r * .34 + sd * r * .4, mid + d * r * .42 + sd * r * .1, g1 + d * r * .30 - sd * r * .2], [.5, .42, .6], None, d, .5, 7); C.bar(b, "glow", [g0 + d * r * .5, mid + d * r * .52 - sd * r * .35, g1 + d * r * .42 - sd * r * .3], [.12, .18, .10], None, d, .1, 6)
            C.bar(n_, "tar", [Q[-5] + sd * thick * .3, Q[-3] - sd * thick * .1, Q[-1] - sd * thick * .15], [thick * .25, thick * .42, thick * .40], None, d, .4, 5); s.black += [(mid, r * 1.7 + 1.5, 1.0), (end, thick * 1.6 + 1.2, .95), (root, r * 1.1 + 1, .8)]
            for x, bow in ((-.75, 1.6), (.25, .5), (.85, 2.2))[:3 if LIGHT == 1 else 1]: g, z = end + sd * x * thick * .5, root + sd * x * thick * .5 + u * .4; s.ink(b, [g, g * .66 + z * .34 + d * bow * .6 + sd * x * .8, g * .3 + z * .7 + d * bow * .4, z], [.62, .26, .30, .70])
            s.drip(b, end - d * .3, 2.0 + 1.2 * s.rg.random(), .55); s.drip(b, mid + d * r * .3, 1.5 + 1.0 * s.rg.random(), .40)
            for i, x in enumerate((-1.0, -.45, .1, .6, 1.05)):                                     # five strings: two still hold, three have snapped and sprung back
                g = end + sd * x * thick * .55; z = root + sd * x * thick * .35 + u * .6 * (i % 2)
                if i in (1, 3): s.cord(b, [g, g * .5 + z * .5 + d * .6, z], .26)
                else: k = (.55, 0, .38, 0, .62)[i]; s.cord(b, [g, g + (z - g) * k * .6 + sd * x * .5, g + (z - g) * k + sd * x * 1.5 + d * .8, g + (z - g) * k * .8 + sd * x * 2.4 + d * 1.6], .30, True); s.cord(b, [z, z + d * 1.4 + sd * x * .5, z + d * 2.5 + sd * x * 1.4 - u * .9], .30, True)
            s.rags.append((b, (end - sd * thick * .75, end + sd * thick * .75, root + sd * thick * .6, root - sd * thick * .6), "web", .62, d))                                              # the white sheath between them, stretched until it is all holes
        for n, J in s.arms.items():
            e = -1 if n == "R" else 1; a, b, c = J; split("upper" + n, a, b, (e * .9, .2, -.5), 2.7, .22, .70); split("upper" + n, a, b, (0, .3, 1), 2.6, .30, .80, .45); split("fore" + n, b, c, (0, .5, -1), 2.5, .30, .74, .45)
            if n == "R": off("upperR", a, b, (e * .5, 1, .25), 2.5, .16, .92, 1.5); off("foreR", b, c, (e * 1, .2, .3), 2.2, .10, .72, 1.15, .75)
            else: off("upperL", a, b, (.2, .4, -1), 2.5, .14, .88, 1.45, .8); off("foreL", b, c, (e * 1, .3, .2), 2.2, .12, .80, 1.35)
            for t_, f in ((.2, (e, .4, .2)), (.6, (-e * .4, .2, -1))): v, u, d = ax(a, b, f); s.cord("fore" + n, [b - u * .4 + d * 2.6, b + unit(c - b) * 1.6 + d * 2.4, b + unit(c - b) * 4.4 + d * 1.6], .34)
        for n, (hp, kn, hk, ft) in s.legs.items():
            e = -1 if n == "R" else 1; split("thigh" + n, hp, kn, (e * 1, .5, -.3), 3.1, .25, .78, .6); split("shin" + n, kn, hk, (0, .3, 1), 2.4, .16, .52, .45)
            if n == "R": off("thighR", hp, kn, (0, .8, -.6), 2.9, .10, .86, 1.7, .85)
            else: off("shinL", kn, hk, (.3, .2, 1), 2.0, .10, .80, 1.25, .8); off("thighL", hp, kn, (1, -.2, .4), 2.8, .18, .88, 1.4, .7)
            s.cord("shin" + n, [kn + V(0, .6, -2.2), kn * .7 + hk * .3 + (0, 0, -1.6), kn * .45 + hk * .55 + (0, 0, -.9)], .36)
        for e in (-1, 1):                                                                         # the breast and the back have come open along the ribs
            C.cut("chest", "meat", [V(e * 7.6, 45.4, -5.6), V(e * 9.0, 42.4, -2.6), V(e * 8.6, 39.4, .6)], [1.6, 2.5, 1.5], .4, 6, [1.6, 2.2, 1.5]); C.bar("chest", "raw", [V(e * 6.2, 45, -3.2), V(e * 6.8, 42, -.8), V(e * 6.6, 39, 1.4)], [1.8, 2.3, 1.6], None, (0, 0, -1), .5, 6)
            for i in range(4): y = 45.6 - i * 2.0; s.stave("chest", "bone", [V(e * 8.6, y + .8, 2.4), V(e * 9.3, y, -.6), V(e * 8.2, y - .9, -3.8), V(e * 6.0, y - 1.5, -6.0)], [.55, .70, .66, .40], [.5, .55, .5, .3])
            x = V(e * 4.4, 47.0, 10.6) if e < 0 else V(4.8, 43.0, 11.0); off("chest", x, x + (e * 1.0, -11, -1.6), (e * .35, 0, 1), .6, .05, .92, 1.9, .8); s.burst("chest", (e * 8.8, 41.4, -2.6), (e, 0, -.5), 1.5, 4.6, "raw")
        s.rope("hips", [V(3.2, 34.6, -2.6), V(.6, 33.6, -4.8), V(-2.8, 34.4, -3.8), V(-3.6, 32.6, -4.4), V(.4, 31.4, -5.0), V(3.4, 31.6, -3.6)], 1.35, per=3.4); s.burst("hips", (-1.4, 32.4, -5.4), (-.2, .1, -1), 1.7, 6.0, "raw")
        for b, p, d, L in (("chest", (-9.4, 40, .4), (0, .3, 2.0), 7), ("chest", (9.4, 39.6, .8), (0, .3, 2.0), 8.5), ("hips", (5.6, 29.4, 0), (.5, 0, 1.6), 7.5), ("hips", (-5.6, 29.2, .4), (.5, 0, 1.6), 6), ("chest", (0, 37.6, 11.4), (2.6, 0, 0), 7)): s.rag(b, p, d, L, "meat", .75)
        # it climbs his back in roots from the spine, and feelers of it stand out of him, as they stood out of the pool
        for e in (-1, 1):
            for y0, X_ in ((50.5, ((1.2, 50.5, 9.6), (5.0, 50.4, 10.4), (9.6, 50.6, 6.2), (13.0, 50.0, 3.0))), (45.0, ((1.0, 45.0, 11.4), (4.0, 46.2, 11.6), (8.0, 45.0, 9.0), (10.4, 43.0, 4.6))), (39.0, ((1.0, 39.0, 11.8), (3.6, 38.0, 11.8), (7.0, 38.6, 8.8), (8.6, 40.0, 4.4)))): C.bar("chest", "tar", [V(e * x, y, z) for x, y, z in X_], [1.0, .75, .55, .25], [.8, .6, .45, .2], (0, .3, 1), .5, 10); C.bar("chest", "glow", [V(e * x * .96, y, z + .55) for x, y, z in X_[:3]], [.10, .16, .06], None, (0, .3, 1), .1, 7); s.black += [(V(e * x, y, z), 3.4, .85) for x, y, z in X_[:3]]
            for p, a_, l, w_ in (((3.0, 51.5, 8.5), (.25, .8, .6), 8.5, .62), ((8.0, 51.0, 6.5), (.6, .7, .45), 7.0, .55), ((5.0, 43.0, 11.0), (.5, .15, 1), 6.5, .5)): p, a_ = V(e * p[0], *p[1:]), unit(V(e * a_[0], *a_[1:])); o = V(e * .9, .2, -.4); X_ = curve([(*(p - a_ * 1.6), 1.25 * w_), (*(p + a_ * l * .35 + o * 1.4), .8 * w_), (*(p + a_ * l * .72 - o * 1.2), .5 * w_), (*(p + a_ * l + o * 2.2 - (0, 1.6, 0)), .05)], 8); s.ink("chest", X_[:, :3], X_[:, 3])
        C.bar("chest", "tar", [V(0, 51, 8.6), V(0, 45, 11.6), V(0, 38.5, 11.8)], [.9, 1.1, .8], None, (0, 0, 1), .5, 7); s.black += [(V(0, 45, 11), 6, .8), (V(9, 42, -2), 5, .8), (V(-9, 42, -2), 5, .8), (V(0, 33, -4), 4.5, .75)]
        s.void(-1, .74, 11.0); s.void(1, .74, 11.0); s.dripping(1.25)                              # no eyes any more: it pours out of them, down over the teeth
        C.bar("head", "tar", [h(0, -3.4, .6), h(0, -4.6, -2.0)], [2.5 * Z_, 1.9 * Z_], [1.9 * Z_, 1.5 * Z_], (0, 1, 0), .5); C.bar("head", "glow", [h(0, -4.4, -4.2), h(0, -4.0, -2.0)], .55 * Z_)                      # and there is a third light, far down in the throat
        for e in (-1, 1):
            for x, y, z, l in ((1.2, -2.6, -11.6, 5), (3.3, -2.4, -7.2, 7), (4.8, -2.6, -4.0, 8)): s.ink("head", [h(e * x, y + .8, z), h(e * x, y - .6, z), h(e * x, y - .6, z) + (0, -l * .8, 0), h(e * x, y - .6, z) + (0, -l, 0)], [.5, .30, .34, .04])
            s.black += [(h(e * 3.2, 1.6, -5.0), 5.2, 1.15), (h(e * 3.2, -1.4, -7.0), 4.4, 1.1), (h(e * 1.0, -1.2, -11.8), 2.6, .9)]
            for p, L in (((e * 9, 40, -2), 9), ((e * 6, 38, -5), 8), ((e * 3, 36, -6), 10), ((e * 10, 45, 4), 7), ((e * 5, 37, 10.6), 9), ((e * 8, 39, 7), 7)): s.bleed("chest", p, L, .34); s.rag("chest", V(*p) + (0, .6, 0), (.5, 0, 1.3), L * .75, "blood", .95)
            for p, L in (((e * 4, 30, -3), 9), ((e * 6.4, 29, 1), 8), ((e * 2, 28, -4.4), 11), ((e * 3, 28, 10), 8)): s.bleed("hips", p, L, .34); s.rag("hips", V(*p) + (0, .6, 0), (.5, 0, 1.2), L * .7, "blood", .95)
        for n, J in s.arms.items(): v = unit(J[1] - J[0]); s.rag("upper" + n, J[0] * .45 + J[1] * .55 + (0, -1.8, 0), v * 2.6, 6.0, "meat", .8); s.rag("fore" + n, J[1] * .6 + J[2] * .4 + (0, -1, 1.4), unit(J[2] - J[1]) * 2.0, 5.0, "blood", .9)
    def ink(s, b, pts, W):
        """the shadow as a string, a drip or a feeler: black, wet, violet where the light catches it"""
        def f(q): P = q.P; m = fb(P * (1, .5, 1), 1.2, 391, 3) - .5; d = vein(P * (1, .45, 1), 1.9, 393); c = ramp(TAR, .24 + .6 * m); return mix(c, (104, 58, 200), sm(d, .040, .008) * .8), .3 * m, .7 + 0 * m
        s.lofts.append((b, pts, [w * 2 for w in W], f, (0, .2, 1), 1, 4))
    def void(s, e, light=.5, pour=0.):
        """a socket with nothing in it but the shadow, and a light that is no eye. pour: how far it runs down the face"""
        C = s.C; C.bar("head", "tar", [h(e * 3.05, 1.7, -2.9), h(e * 3.0, 1.7, .4)], [1.85 * Z_, 1.4 * Z_]); C.bar("head", "glow", [h(e * 3.05, 1.75, -4.75), h(e * 3.05, 1.85, -3.4)], light * Z_)
        for x, y, l, w in ((2.3, .3, .8, .5), (3.4, 0, 1., .62), (4.6, .2, .65, .42)):
            if pour: s.ink("head", curve([h(e * x, y + .1, -4.9), h(e * x * 1.02, y - .8, -6.9), h(e * x * 1.02, y - 2.4, -7.4), h(e * x, y - 2.4, -7.4) + (0, -pour * l, 0)], 7), [w, w * .9, w * .75, w * .5, w * .36, w * .5, .05])
    def bleed(s, b, p, L, r=.24):
        """blood that is just letting go: a string, thin in the middle, with a drop at its end"""
        def f(q): m = fb(q.P * (1, .3, 1), .8, 411, 2) - .5; return ramp(hx("300305", "6a0a0c", "a81412", "e0503c"), .5 + .9 * m - .1 * q.v), .2 * m, 2.0 + 0 * m
        p = V(*p)
        if LIGHT < 1: a = s.rg.random() * 3.14; s.rags.append((b, *(lambda d: ((p - d + (0, .4, 0), p + d + (0, .4, 0), p + d - (0, L, 0), p - d - (0, L, 0)), "drop", .5, unit(np.cross(d, (0, 1, 0)))))(V(math.cos(a), 0, math.sin(a)) * r * 2.4))); return
        s.lofts.append((b, [p + (0, .4, 0), p + (0, -L * .30, 0), p + (0, -L * .80, 0), p + (0, -L * .92, 0), p + (0, -L, 0)], [r * 3, r * 1.1, r * .8, r * 2.1, .05], f, (0, 0, -1), 1, 3))
    def hang(s, b, p, L):
        """a bone that hangs from a limb by itself, like the drool: whatever the arm does, blood falls down"""
        n = f"blood{len(s.hung) + 1}a"; p = V(*p); s.S.add(n, b, p, p + (0, -L, 0)); s.hung.append((n, b, p, L)); return n
    def dripping(s, much=1.):
        """from the finger tips, the elbows, the knees, the jaw"""
        g = lambda a, b: (a + (b - a) * s.rg.random()) * much
        for n in "RL":
            if not s.has("hand" + n): continue
            for f in (s.O.hands[n].fingers[0], s.O.hands[n].fingers[2], s.O.hands[n].thumb):
                e_ = s.S[f[-1]]; p = e_["tail"] + unit(e_["tail"] - e_["head"]) * 2.4; l = g(3.0, 7.5); s.bleed(s.hang(f[-1], p, l), p, l, .24)
            J = s.arms[n]; b_ = s.M.J[n][-1]; q = s.hang(b_, J[-2] + (0, -1.2, 0), 6); [s.bleed(q, J[-2] + (x, -1.2, z), g(3.5, 8.0), .26) for x, z in ((-.9, .3), (.2, -.8), (1.0, .6))]
        for e in (-1, 1): [s.bleed("jawR" if e < 0 else "jawL", jw(e * x, y, z), g(4.0, 10.0), .28) for x, y, z in ((4.6, -9.0, -1.4), (3.9, -10.2, -5.4), (3.0, -11.2, -8.4), (1.7, -11.8, -11.6), (.5, -13.4, -14.0))]
    def drip(s, b, p, L, r):
        p = V(*p)
        if LIGHT < 1: d = V(r * 1.8, 0, r * .8); s.rags.append((b, (p - d + (0, .5, 0), p + d + (0, .5, 0), p + d - (0, L, 0), p - d - (0, L, 0)), "ooze", .5, unit(np.cross(d, (0, 1, 0))))); return
        s.ink(b, [p + (0, .5, 0), p + (.1, -L * .35, 0), p + (0, -L * .78, .1), p + (0, -L, 0)], [r, r * .42, r * .62, .04])
    def cord(s, b, pts, r, free=False):
        """a tendon: white, taut, or snapped with a frayed end"""
        if LIGHT < 1: a, m, e = V(*pts[0]), V(*pts[len(pts) // 2]), V(*pts[-1]); d = np.cross(e - a, m - a); d = unit(d if np.linalg.norm(d) > .05 else np.cross(e - a, (.3, 1, .2))) * r * 1.6; e = m + (e - m) * (.8 if free else 1.); s.rags.append((b, (a - d, a + d, e + d, e - d), "fray", .5, unit(np.cross(d, e - a)))); return
        def f(q): P = q.P; g = fb(np.stack((q.th, q.s * .12, 0 * q.s + q.seed), -1), .5, 381, 2) - .5; c = ramp(SIN, .70 + .7 * g); return mix(c, (140, 20, 18), sm(fb(P, 1.1, 383, 2), .56, .68) * .8), .4 * g, 1.4 + 0 * g
        s.lofts.append((b, pts, [r * 2] * (len(pts) - 1) + [r * (.2 if free else 2)], f, (0, .2, 1), 1, 3))
    # ---- body two: flayed
    def flayed(s):
        C, w = s.C, s.w; a, b, L = s.arms["R"], s.arms["L"], s.legs; s.ribcage(open_=.75, broken=((-1, 5), (1, 3))); s.bonelimbs(); s.hands("bone"); s.skull(); s.horns(); s.mask(part=1)
        C.bar("chest", "pit", [w(0, 44.5, 2.0), w(0, 40.5, 5.0), w(0, 37.0, 6.4)], [3.6, 4.6, 3.4], [2.0, 2.2, 1.8], (0, 0, -1), .8, 6); C.bar("chest", "tar", [w(-1.2, 43.4, -.2), w(.4, 40.6, .8), w(1.0, 38.0, 2.6)], [1.3, 2.4, .9], None, (0, 0, -1), .8, 7)             # what lives in him is already there, a black knot where the heart was
        for x, y, z in ((-3.8, 44.5, 2), (4.2, 43, 3), (3.0, 37.6, 5.6), (-3.6, 38.6, 5.2), (.6, 46, -1)): C.bar("chest", "tar", [w(.2, 41, .6), w(x * .6, 41 * .4 + y * .6, z * .6 + .2), w(x, y, z)], [.7, .32, .42], None, (0, 0, -1), .4, 6)
        for e in (-1, 1):
            n = "R" if e < 0 else "L"; J = s.arms[n]; m = lambda bn, p, W, D=None, F=(0, 0, 1), q=9: C.bar(bn, "meat", p, W, D, F, .35, q)
            m("chest", [w(e * 1.4, 46.6, 5.2), w(e * 3.6, 44.4, 7.6), w(e * 4.4, 40, 8.2), w(e * 3.0, 34.6, 8.6)], [1.0, 2.0, 1.7, .5], [.9, 1.2, 1.0, .4]); m("chest", [w(e * 1.8, 47.6, -2.0), w(e * 4.6, 48.0, 1.0), w(e * 7.0, 46.6, 3.2)], [1.4, 1.9, 1.0], [1.0, 1.3, .8], (0, 1, 0)); m("clav" + n, [w(e * 4.6, 47.4, 2.0), J[0] + (0, 1.0, 0), J[0] + (J[1] - J[0]) * .30], [1.6, 2.4, .7], [1.5, 2.2, .6], (0, 1, 0))
            m("hips", [w(e * 1.6, 33.0, 8.0), w(e * 2.4, 30.0, 8.6), w(e * 3.6, 27.0, 7.4)], [.8, 1.6, .9]); hp, kn, hk, ft = L[n]; u = V(0, .7, -.7); m("thigh" + n, [hp + u * .8, hp + (kn - hp) * .3 + u * 1.5, hp + (kn - hp) * .6 + u * 1.1], [1.2, 1.7, .3], None, u); m("shin" + n, [kn + (hk - kn) * .06, kn + (hk - kn) * .3 + V(0, 0, 1.0), kn + (hk - kn) * .62 + V(0, .2, .6)], [.7, 1.3, .25])
        s.web("upperR", [a[0], a[0] * .6 + a[1] * .4 + (0, -1.5, 0), a[1] * .85 + a[0] * .15], 1.3, .4); s.web("foreR", [a[1] + (0, -.6, .6), a[1] * .7 + a[2] * .3 + (.6, 0, 1.4), a[1] * .35 + a[2] * .65 + (0, 0, .8)], 1.3, .3); s.web("foreR", [a[1] * .6 + a[2] * .4, a[1] * .5 + a[2] * .5 + (-1.6, -2.0, .4), a[1] * .42 + a[2] * .58 + (-1.4, -5.0, .2)], .5, .15); s.web("upperL", [b[0], b[0] * .5 + b[1] * .5 + (.8, .6, -1.2), b[1] * .9 + b[0] * .1], 1.2, .4); s.web("foreL", [b[2], b[2] * .7 + b[3] * .3 + (0, 1.0, 0), b[2] * .35 + b[3] * .65 + (0, .4, 0)], 1.0, .3)
        for nk in ("neck1", "neck2"):
            p, q = s.S[nk]["head"], s.S[nk]["tail"]; u = unit(q - p); f = unit(V(0, 1, 0) - u * u[1]); sd = np.cross(u, f)
            for t in (-1.9, -.9, .9, 1.9, 3.1): d = f * math.cos(t) + sd * math.sin(t); C.bar(nk, "meat", [p - u * .4 + d * 1.7, (p + q) / 2 + d * 1.75, q + u * .4 + d * 1.6], [.75, 1.0, .75], None, f, .25)
        C.bar("head", "meat", [h(-4.6, 1.2, 2.6), h(-5.6, -.8, .4), h(-4.8, -2.6, -1.4)], [1.5 * Z_, 1.5 * Z_, .8 * Z_], [.8 * Z_, .8 * Z_, .5 * Z_], TILT @ V(-1, 0, 0), .4, 7); C.bar("head", "meat", [h(-3.0, 4.6, -1.0), h(-4.8, 3.4, .4), h(-5.2, .6, .6)], [1.2, 1.7, .9], [.5, .8, .5], TILT @ V(-1, 0, 0), .4, 7)                       # the muscles that shut the jaw, bare on the side where the mask is gone
        s.rope("spine", [w(0, 36.0, 3.0), w(2.6, 34.4, .6), w(.6, 33.0, -1.0), w(-1.8, 32.4, 1.4)], 1.3); s.rope("hips", [w(-1.8, 32.2, 1.8), w(-3.0, 29.6, 1.0), w(.2, 28.0, -1.4), w(3.2, 27.2, .4), w(.6, 25.6, 1.0)], 1.5); s.dangling(); s.hilt(); s.gore(); s.void(1, .30); s.dripping(.6)
        for x in (("chest", s.S["gutB2"]["head"], (.2, .1, -1), 1.7, 6.5), ("chest", w(2.4, 36, -3.4), (.3, .2, -1), 1.6, 7), ("hips", w(-3.0, 28.6, -2.2), (-.5, .2, -1), 1.6, 6.5), ("head", h(-3.4, 7.6, -3.2), (-.4, .5, -1), 1.3, 4.6)): s.burst(*x)
        for b_, p, d, l, k in (("chest", w(-6.4, 42, 2), (.3, 0, 2.8), 10.5, "hide"), ("chest", w(6.4, 41, 3), (.3, 0, 2.6), 9.5, "hide"), ("chest", w(-1, 36, 9.0), (3, 0, .3), 9.5, "hide"), ("hips", w(4.4, 28.6, 5), (.4, 0, 2.4), 9.5, "hide"), ("hips", w(-4.4, 28.2, 4.8), (.4, 0, 2.2), 8, "meat"), ("head", h(6.0, -.4, -1.4), (.2, 0, 2.0), 7, "meat"), ("head", h(5.0, 3.6, 0), (.2, 0, 1.8), 5, "hide")) + tuple((q + n, P_[i] * .55 + P_[i + 1] * .45 + (0, -.8, 0), unit(P_[i + 1] - P_[i]) * 2.8, l, k) for n, q, P_, i, l, k in (("R", "upper", a, 0, 8, "meat"), ("R", "fore", a, 1, 6, "meat"), ("L", "upper", b, 0, 6.5, "meat"), ("L", "fore", b, 2, 6.5, "meat"), ("R", "thigh", L["R"], 0, 6, "meat"), ("L", "thigh", L["L"], 0, 7, "meat"), ("R", "shin", L["R"], 1, 4.5, "meat"), ("L", "shin", L["L"], 1, 4.5, "meat"))): s.rag(b_, p, d, l, k)
        for q, p0, p1, r in (("foreR", a[1], a[2], 1.1), ("upperR", a[0], a[1], 1.2), ("foreL", b[2], b[3], .9), ("shinR", L["R"][1], L["R"][2], 1.0), ("shinL", L["L"][1], L["L"][2], 1.0)): s.web(q, helix(p0, p1, 1.1, 1.1, 7, 1.0, 0, .04, .8), r * .9, .3); s.cord(q, [p0 + (.6, 0, 1.2), p0 * .5 + p1 * .5 + (1.4, 0, 1.6), p1 * .85 + p0 * .15 + (.5, 0, .8)], .3)
        s.look = Look(2, blood=[(h(0, -8, -10), 13, 1.05), (h(-3, 2.5, -3), 7, .95), (a[2] + (0, -7, -3), 12, .75), (b[3] + (0, -5, -5), 10, .75), (w(0, 42, 4), 13, .95), (w(0, 29, 3), 9, .9), (a[1], 7, .9), (b[1], 6, .9), (b[2], 6, .9), (L["L"][1], 7, .85), (L["R"][1], 7, .85), (L["L"][2], 5, .7), (L["R"][2], 5, .7)], muck=[(w(0, 27, 5), 6, .7), (s.S["gutB3"]["head"], 6, .7), (s.S["gutC2"]["head"], 5, .7)])
    # ---- body three: held up by the shadow. ---- body nought: what hangs on the post
    def bare(s):
        C, w = s.C, s.w; dead = s.ph == 0; s.ribcage(broken=() if dead else ((-1, 2), (-1, 6), (1, 1), (1, 4), (1, 7))); s.bonelimbs(); s.hands("bone"); s.skull(); s.horns(snap=not dead); a, b, L = s.arms["R"], s.arms["L"], s.legs
        if dead:
            for b_, p, d, l, k in (("chest", w(-5.8, 40, 3), (.3, 0, 2.4), 7, "hide"), ("chest", w(5.6, 38, 4), (.3, 0, 2.2), 8, "hide"), ("spine", w(0, 34.6, 7), (2.2, 0, .3), 6, "hide"), ("hips", w(-3.4, 26.6, 2), (1.8, 0, .3), 6, "hide")): s.rag(b_, p, d, l, k, .9)
            s.look = Look(0, blood=[(h(0, -7, -9), 9, .55), (a[2], 8, 1.0), (b[3], 8, 1.0), (w(1, 45, 3), 7, .7)], muck=[(w(0, 26, 5), 9, .8), (L["R"][3], 6, .6), (L["L"][3], 6, .6)]); return
        t = lambda bn, p, W, D=None, q=9: C.bar(bn, "tar", p, W, D, (0, 0, -1), .5, q)
        for bn, c, d, r in s.O.ties: d = unit(d); t(bn, [c - d * 1.8, c - d * .6, c + d * .6, c + d * 1.8], [r * .34, r * .60, r * .56, r * .30])
        for x, y, z in ((-4.6, 43, 1), (4.6, 42, 2.4), (3.6, 37.0, 5.0), (-3.8, 38.6, 4.0), (0, 45.4, -3), (0, 36, 7)): t("chest", [w(0, 41, 3), w(x * .5, 41 * .5 + y * .5, 1.5 + z * .5), w(x, y, z)], [1.5, .55, .75])
        t("chest", [w(-.6, 43.6, 1.0), w(.4, 41, 2.0), w(.6, 38, 4.0)], [1.5, 2.3, 1.0]); t("spine", [w(.4, 38, 5), w(-.4, 34.6, 5.6), w(0, 32, 6)], [1.2, .7, 1.0]); t("hips", [w(0, 32, 6), w(.4, 29, 4.6), w(0, 26.6, 3)], [1.0, .8, 1.3])
        s.void(-1, .72, 3.0); s.void(1, .42, 2.0); s.dripping(.45)                                              # nothing in the sockets but what looks through them
        for p, bn, l, r in s.O.ooze: C.bar(bn, "tar", [p + (0, .8, 0), p + (.2, -l * .25, 0), p + (0, -l * .62, 0), p + (.1, -l * .86, 0), p + (.1, -l, 0)], [r * .55, r * .42, r * .15, r * .26, .05], None, (0, 0, -1), .4, 9)
        if s.has("upperL"): C.bar("upperL", "tar", [b[1] + (0, .2, 0), b[1] + unit(b[1] - b[0]) * 1.6], [1.5, .4], None, (0, 0, -1), .3)
        s.dangling(); s.hilt(); s.gore()
        s.scraps()
        for q, p0, p1 in (("foreR", a[1], a[2]), ("upperR", a[0], a[1]), ("thighL", L["L"][0], L["L"][1]), ("upperL", b[0], b[1])): s.web(q, helix(p0, p1, 1.0, .9, 7, 2.0, 0, .05, .6), .95, .25)
        for b_, p, d, l, k in (("chest", w(-5.8, 40, 3), (.3, 0, 2.6), 8, "meat"), ("chest", w(5.8, 39, 3.6), (.3, 0, 2.4), 9, "meat"), ("spine", w(0, 34.6, 8.4), (2.4, 0, .3), 7, "meat"), ("hips", w(-3.6, 26.6, 2), (1.8, 0, .3), 7.5, "meat"), ("hips", w(3.6, 26.6, 4), (1.8, 0, .3), 6, "blood"), ("head", h(5.6, -.4, -1.4), (.2, 0, 1.8), 6, "meat"), ("head", h(-5.6, -.4, -1.4), (.2, 0, 1.8), 7, "meat"), ("foreR", a[1] * .7 + a[2] * .3, unit(a[2] - a[1]) * 2.6, 5, "meat"), ("thighL", L["L"][0] * .5 + L["L"][1] * .5 + (0, -.6, 0), unit(L["L"][1] - L["L"][0]) * 2.6, 6, "meat")): s.rag(b_, p, d, l, k)
        s.look = Look(3, blood=[(h(0, -8, -10), 13, .95), (h(0, 4, 2), 6, .75), (w(0, 42, 4), 12, .85), (w(0, 28, 4), 8, .8), (a[1], 7, .8), (b[0], 6, .8), (L["L"][1], 6, .8), (a[2] + (0, -6, -2), 7, .6)], tar=[(p, 3.4 + 1.6 * r, 1.0) for p, _, _, r in s.O.ooze] + [(c, 4.6, 1.1) for _, c, _, _ in s.O.ties] + [(h(3, 1.7, -4), 4.4, 1.0), (h(-3, 1.7, -4), 4.4, 1.0), (h(0, 5.6, 2), 4, .8), (w(0, 41, 4), 8, .6)])
    # ---- body four: whole
    def whole(s):
        C = s.C; ph = 4; X = lambda e: (lambda *p: V(e * p[0], p[1], p[2])); half = lambda q: q / 2 if np.isscalar(q) else [x / 2 for x in q]
        class Fake:
            phase = 4
            def lean(_, b, pts, W, paint, D=None, sides=6, F=(0, 0, -1), dome=(0, 0), smooth=0, **k):
                F = np.array(F, float); F = F[0] if F.ndim > 1 else F
                if b[:4] == "clav": pts, W, D, smooth = pts[:3], [W[0], W[1], W[2] * .55], [D[0], D[1], D[2] * .55], 6                   # the shoulder ends where the arm begins to turn
                C.bar(b, "meat", pts, half(W), None if D is None else half(D), F, .42, smooth or 0)
        J4 = {e: s.arms[n] for e, n in ((-1, "R"), (1, "L"))}; L4 = {e: s.legs[n] for e, n in ((-1, "R"), (1, "L"))}; F_.strength(s.S, Fake(), J4, L4); F_.anatomy(s.S, Fake(), J4, L4)
        for bn, Q in (("hips", ((24.5, 5, 4.6, 3.8), (28.5, 6, 6.0, 4.3), (32.5, 6.4, 5.2, 4.0))), ("spine", ((31.5, 6.4, 5.0, 4.0), (35, 6.3, 5.2, 4.2), (38, 5.6, 6.2, 4.8))), ("chest", ((37, 5.8, 6.0, 4.6), (41, 4.2, 8.0, 5.8), (45, 2.2, 9.0, 6.2), (48.6, -.6, 7.6, 5.4)))): C.bar(bn, "meat", [V(0, y, z) for y, z, *_ in Q], [q[2] for q in Q], [q[3] for q in Q], (0, 0, -1), .6, 8)
        s.neck("meat", 2.0)
        for n, J in s.arms.items(): e = -1 if n == "R" else 1; C.bar("fore" + n, "meat", [J[1], J[1] * .7 + J[2] * .3, J[1] * .3 + J[2] * .7, J[2]], [2.2, 2.7, 1.7, 1.7], None, (0, 0, -1), .5, 7); C.bar("upper" + n, "meat", [J[0], J[0] * .5 + J[1] * .5, J[1]], [2.8, 2.4, 2.1], None, (0, 0, -1), .5, 5); o = unit(unit(J[1] - J[0]) - unit(J[2] - J[1])); C.bar("upper" + n, "sinew", [J[1] + V(-1.2, 0, 0) * e, J[1] + V(1.2, 0, 0) * e], 1.9, None, o, .4)
        s.tearing()
        for n, (hp, kn, hk, ft) in s.legs.items(): s.leg(n, hp, kn, hk, ft, "meat", 1.5)
        s.hands("meat"); s.skull(); s.horns(); s.scraps()                          # the bare skull of the third body, carried on: his face never comes back
        for i, (y, z) in enumerate(((28, 11), (31.5, 11.4), (35, 11.8), (38.6, 12.2), (42.2, 12.0), (45.8, 10.8), (49.2, 8.4), (51.8, 4.8), (52.6, .6))): g = i / 8; k = unit(V(0, .5 + 1.0 * g, 1 - .6 * g)); l = 3.6 + 3.8 * math.sin(math.pi * min(1, .2 + g * .8)); p = V(0, y, z); C.bar("hips" if i < 2 else "spine" if i < 3 else "chest" if i < 7 else "neck1", "bone", [p - k * 2.4, p + k * l * .3, p + k * l + (0, -1.2, 0)], [1.2, .75, .06], [1.7, 1.1, .08], (0, 1, 0), .4, 7)
        fr = lambda p: "chest" if p[1] > 38 else "hips"
        for e in (-1, 1):
            x = X(e); s.rope("chest", [x(5.4, 46.6, -11.0), x(8.4, 50.0, -7.0), x(8.0, 53.2, -1.0), x(5.0, 53.6, 4.6), x(1.6, 52.4, 7.4)], [1.5, 1.8, 2.0, 1.9, 1.6], per=4); s.rope("chest", [x(3.4, 44.4, -9.6), x(8.6, 45.6, -8.0), x(12.2, 49.8, -3.6), x(11.4, 52.0, 3.0), x(7.4, 50.6, 8.0), x(2.4, 48.4, 10.0)], [1.4, 1.7, 1.8, 1.7, 1.6, 1.4], per=4)       # the mane: the mask goes on over his shoulders, both sides alike
            s.rope("hips", [x(.3, 31.0, -.6), x(4.6, 32.0, .2), x(7.2, 30.4, 4.0), x(5.0, 29.0, 9.6), x(.4, 28.6, 10.8)], [1.6, 1.7, 1.7, 1.6, 1.4], per=4)
        s.dangling(); s.hilt(); s.gore(); s.look = Look(4, blood=[(h(0, -8, -10), 13, 1.05), (h(0, -1.5, -10), 5, .7), (V(0, 40, -6), 9, .6), (V(0, 28, -1), 7, .6), (s.arms["R"][2] + (0, -9, -2), 9, .7), (s.arms["L"][2] + (0, -9, -2), 9, .7), (s.legs["R"][3], 7, .8), (s.legs["L"][3], 7, .8)] + [(p, 7, .8) for n in "RL" for p in (s.arms[n][0], s.arms[n][1], s.arms[n][2], s.legs[n][1])] + [(V(x, 41, -2), 8, .9) for x in (-9, 9)] + [(V(0, 42, 11), 9, .85)], tar=s.black)
    # ---- from clay to body
    SK = dict(head=520, jawR=78, jawL=78, hips=150, spine=80, chest=330, neck1=62, neck2=44, clavR=44, clavL=44, upperR=78, foreR=84, upperL=64, midL=30, foreL=44, thighR=74, thighL=74, shinR=34, shinL=34, metaR=20, metaL=20, footR=46, footL=46, heelR=10, heelL=10, handR=44, handL=44)
    def finish(s):
        s.B = Body(hi=(52, 92, 44)); s.B.occ = []; C = s.C; C.pack(); C.ends = np.array([np.linalg.norm(np.diff(c["Q"][:, :3], axis=0), axis=1).sum() + c["s0"] for c in C.ch]); done = {j[1] for j in s.jobs}; bones = [b for b in dict.fromkeys(C.cb) if b not in done]
        bones = [b for b in bones if b[0] != "~"]; sk = {**s.SK, **(dict(head=760, chest=460, clavR=70, clavL=70, upperL=130, foreL=120, upperR=130, foreR=120, thighR=120, thighL=120, shinR=60, shinL=70) if s.ph == 4 else {})}; J = [("skin", b, sk.get(b, 30) if LIGHT == 1 else few(s.ph).get(b, 14), dict(step={"head": .42, "chest": .5, "hips": .5}.get(b, .4)), None) for b in bones] + s.jobs; import multiprocessing as mp; global _S; _S = (s, J)
        with mp.get_context("fork").Pool(2) as p: R = p.map(_mesh, range(len(J)), 1)
        def put_on(fit):
            s.B.quads = []
            for (kind, b, *_, onto_), (bn, V_, Fq) in zip(J, R):
                n0 = len(s.B.quads); cl = TR if b in TR else ("head", "neck2", "hornR", "hornL") if b in ("head", "hornR", "hornL") else ("jawR", "jawL") if b[:3] == "jaw" else (b,); cl = TR if onto_ in TR else cl if onto_ is None or b[0] != "~" else (onto_,); cl = list(cl) + [x for q in cl for x in s.over.get(q, ())]; res = (3 if s.fast else {"head": 9.5, "jawR": 8.5, "jawL": 8.5, "blade": 5, "sword": 6}.get(b, 7.0 if b in TR else 6.4)) * fit; C.photo(s.B, b, V_, Fq, s.look, res, clan=cl)
                for q in s.B.quads[n0:]: q.bone = onto_ or b
            s.teeth(); s.eyes() if s.ph in (1, 2) else s.bare_eye()
            if s.ph != 0: s.tongue()
            rs = 3 if s.fast else 6.5 * fit
            for l in s.lofts: b, pts, W, f, F = l[:5]; fl = l[5] if len(l) > 5 else 1.; sd_ = l[6] if len(l) > 6 else 4; pts, W, sd_ = slim_(pts, W, sd_); s.B.loft(b, pts, W, paint_(f, rs, .3), None if fl == 1 else [w * fl for w in W], sd_, F, solid=False)
            for b, K, kind, hole, u in s.rags: s.B.sheet(b, K, s.cloth(kind, hole), 3.2 if s.fast else 6.5 * fit, u)
        s.tally = {}; put_on(1.0)
        if LIGHT < 1 and not s.fast: n = sum(np.linalg.norm(q.eu) * np.linalg.norm(q.ev) * q.res ** 2 for q in s.B.quads); fit = min(1.0, math.sqrt(SHEET / n)); print('   paint at', round(fit, 2), flush=True); put_on(fit)
        bake(s.B); s.M.B.quads = s.B.quads; return s
    def bare_eye(s): pass
def slim_(pts, W, sides):
    """a small loose piece of the light build: three sides, and only the rings that bend it"""
    if LIGHT == 1: return pts, W, sides
    n = len(pts); k = list(range(n)) if n < 4 else [0, n // 2, n - 1] if n < 8 else [0, n // 3, 2 * n // 3, n - 1]; k = [0, 2] if n == 3 and np.linalg.norm(np.cross(unit(V(*pts[1]) - V(*pts[0])), unit(V(*pts[2]) - V(*pts[1])))) < .22 and abs(W[1] - (W[0] + W[2]) / 2) < .25 * max(W) else k
    return [pts[i] for i in k], [W[i] for i in k], 3 if sides < 5 else 4
def _mesh(i):
    s, J = _S; k, b, a, *r = J[i]
    if k == "wrap" and LIGHT < 1: d = dict(r[0]); n = len(a); m = 8 if b[:4] == "horn" else 3 if n < 6 else 4 if n < 8 else max(4, round(n * .46)); a = [a[j] for j in np.linspace(0, n - 1, m).round().astype(int)]; d["sides"] = 3 if b[0] in "ft" and len(b) == 4 or b[:2] in ("ta", "tb", "tc") else 4; r = [d] + r[1:]
    return s.C.skin(b, a, **r[0]) if k == "skin" else s.C.wrap(b, a, **r[0])
def make(ph, fast=False):
    s = Maker(ph, fast); s.lofts = []; {0: s.bare, 1: s.starved, 2: s.flayed, 3: s.bare, 4: s.whole}[ph](); return s.finish()
def store(ph, fast=False, at=os.environ.get('AT', '/tmp/humbaba2')):
    """builds one body and keeps it: faces with their paint"""
    import pickle, time; t0 = time.time(); s = make(ph, fast); from scipy.spatial import cKDTree; O = np.array([q.o + (q.eu + q.ev) / 2 for q in s.B.quads]); z = np.array([max(np.linalg.norm(q.eu), np.linalg.norm(q.ev)) for q in s.B.quads]); d = cKDTree(O).query(O, 5)[0][:, 4]; s.B.quads = [q for q, a, b in zip(s.B.quads, d, z) if a < 3 + b]; Path(at).mkdir(exist_ok=True); pickle.dump([(q.o, q.eu, q.ev, q.n, q.bone, np.where(np.isnan(q.tex), -1, q.tex).astype(np.int16), q.two) for q in s.B.quads], open(f"{at}/{ph}.pkl", "wb")); pickle.dump(s.hung, open(f"{at}/{ph}.hung", "wb")); print('  ', s.tally, flush=True) if hasattr(s, 'tally') else None; print("body", ph, len(s.B.quads), "faces", s.B.texels(), "texels", round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": [store(int(a), "fast" in sys.argv) for a in sys.argv[1:] if a.isdigit()]
