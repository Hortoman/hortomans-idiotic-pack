"""Puts a dance of steps.py on any body: say which bones are the hands and which the feet, the rest is found.
    B = Body(geometry, hands=[["handR", "handL"], ...], feet=["footR", "footL"])      geometry: the dictionary of the game's file; several pairs of hands may dance, each a little later than the one before
    clip = B.dance(DANCES["carlton"])                                                 a clip for the game; B.geo is the geometry it goes with (it may have gained hinges)
How: each limb is cut in two at its best joint, whatever its number of bones, and the two halves keep their rest shape; the hand or the foot goes where the dance says and the joint bends to the side it is told.
A limb of one bone (the game's own humanoids) takes a direction half way between its thigh and its foot, and the body goes up or down until the lowest foot stands.
A body that lies along the ground is stood up on its last pair of legs."""
import copy, math, os, sys
import numpy as np
from scipy.spatial.transform import Rotation as Rot, Slerp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ik"))
from ik import V, unit, frame, between, rx, ry, rz                                             # one set of small tools for both
from bedrock import euler, near, thin, num
from steps import REST
rest_turn = lambda r: Rot.from_euler("xyz", (-r[0], r[1], -r[2]), degrees=True).as_matrix()    # a turn of the file, in the axes of the file: x to the mob's left, front to -z
lean = lambda a: ry(-a[0]) @ rx(-a[1]) @ rz(-a[2])                                             # yaw to his left, pitch forward, roll to his left
def modern(g):
    """the two ways the game writes a geometry -> one"""
    if "description" in g: return copy.deepcopy(g)
    return {"description": {"texture_width": g.get("texturewidth", 64), "texture_height": g.get("textureheight", 64)}, "bones": copy.deepcopy(g["bones"])}
class Limb: pass
class Body:
    def __init__(s, geo, hands, feet, head=None, tilt=None, stand=.74, loose=(), knee=(1, .7, .25), tail=(), fan=.22, spread=.3, rise=1.0):
        s.geo = modern(geo); s.b = {b["name"]: b for b in s.geo["bones"]}; s.loose, s.tail, s.fan = loose, tail, fan; side_of = lambda n: s.corners(s.under(n))[:, 0].mean()
        hands, feet = [sorted(p, key=side_of) for p in hands], sorted(feet, key=side_of); s.pairs = hands; s.feetn = feet       # which is the right one is seen, not read: our models name their sides in two ways
        s.limbs = {}; pairs = [("hand", p) for p in hands] + [("foot", feet)]
        for kind, (r, l) in pairs:
            top = next(a for a in s.up(r)[1:] if a in s.up(l)); [s.limbs.__setitem__(n, s.limb(n, top, kind, side)) for n, side in ((r, -1), (l, 1))]
        L = [s.limbs[n] for n in feet]; A = [s.limbs[n] for n in hands[0]]; s.hips, s.chest = L[0].top, A[0].top
        if s.hips in s.up(s.chest): s.spine = s.up(s.chest)[:s.up(s.chest).index(s.hips)][::-1]
        else: s.hips, s.spine = next(a for a in s.up(s.hips) if a in s.up(s.chest)), []          # legs hang from a branch of their own
        s.Hc = (L[0].at + L[1].at) / 2; Sc = (A[0].at + A[1].at) / 2; d = unit(Sc - s.Hc); s.crawls = d[1] < .6
        s.tilt = (90 if s.crawls else 0) if tilt is None else tilt; s.B = rx(s.tilt); s.wide = abs(A[0].at[0] - A[1].at[0]) / 2
        s.floor = min(q.sole for q in L); s.high = s.Hc[1] - s.floor if not s.crawls else stand * min(q.len for q in L)
        s.stand = V(s.Hc[0], s.floor + s.high * rise, s.Hc[2]) if not s.crawls else V(0, s.floor + s.high, 0)
        for q in L: q.home = q.tip if not s.crawls else V(q.side * (abs(q.at[0]) + spread * q.len), s.floor + q.tip[1] - q.sole, 0)
        s.head = head if head else ("head" if "head" in s.b else None); s.neck = [n for n in s.up(s.head)[1:] if n not in s.up(s.chest)][::-1] if s.head and s.chest in s.up(s.head) else []; s.knee = V(*knee)
    def up(s, n):
        o = [n]
        while s.b[n].get("parent"): n = s.b[n]["parent"]; o.append(n)
        return o
    def pivot(s, n): return np.array(s.b[n].get("pivot", (0, 0, 0)), float)
    def under(s, n): return [m for m in s.b if n in s.up(m)]
    def corners(s, names):
        out = []
        for n in names:
            for c in s.b[n].get("cubes", ()):
                o, z = np.array(c["origin"], float), np.array(c["size"], float); P = np.array([o + z * (i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
                if any(c.get("rotation", ())): pv = np.array(c.get("pivot", s.b[n].get("pivot", (0, 0, 0))), float); P = (P - pv) @ rest_turn(c["rotation"]).T + pv
                for m in s.up(n):
                    r = s.b[m].get("rotation")
                    if r and any(r): P = (P - s.pivot(m)) @ rest_turn(r).T + s.pivot(m)
                out.append(P)
        return np.concatenate(out) if out else np.array([s.pivot(names[0])])
    def limb(s, end, top, kind, side):
        q = Limb(); q.side, q.kind, q.top = side, kind, top; line = s.up(end)[:s.up(end).index(top)][::-1]; root = line[0]; q.flat = None
        P = s.corners(s.under(end)); q.sole = float(P[:, 1].min())
        if kind == "foot" and len(line) > 2: q.flat, tip = end, s.pivot(end)                    # a foot of its own stays flat
        elif kind == "foot": tip = P[P[:, 1] < q.sole + .6].mean(0)
        else: own = s.corners([end]); far = np.linalg.norm(P - s.pivot(root), axis=1); tip = P[far > far.max() * .9].mean(0) if len(line) == 1 else own.mean(0)
        kids = [n for n in s.b if s.b[n].get("parent") == root and any(s.b[n].get("rotation", ()))]
        if len(line) == 2 and len(kids) > 1:                                                    # segments side by side under one bone: give them a hinge
            total = np.linalg.norm(tip - s.pivot(root)); far = [n for n in kids if np.linalg.norm(s.pivot(n) - s.pivot(root)) > .1 * total]; j = max(far, key=lambda n: min(np.linalg.norm(s.pivot(n) - s.pivot(root)), np.linalg.norm(tip - s.pivot(n)))); h = root + "_hinge"; k = np.linalg.norm(s.pivot(j) - s.pivot(root))
            s.b[h] = {"name": h, "parent": root, "pivot": list(s.b[j]["pivot"])}; s.geo["bones"].append(s.b[h]); [s.b[n].__setitem__("parent", h) for n in far if np.linalg.norm(s.pivot(n) - s.pivot(root)) >= k - .01]; line = [root, h, end]
        assert not any(any(s.b[n].get("rotation", ())) for n in s.up(line[0]) + [n for n in line[:-1]]), (end, "a bone with a turn at rest cannot carry a dance")
        J = [s.pivot(n) for n in line]; total = sum(np.linalg.norm(b - a) for a, b in zip(J, J[1:] + [tip]))
        while len(line) > 2 and np.linalg.norm(J[1] - J[0]) < .22 * total: line, J = line[1:], J[1:]             # a collar bone goes with the chest
        q.line, q.at, q.tip = line, J[0], tip; mid = [(min(np.linalg.norm(p - J[0]), np.linalg.norm(tip - p)), i) for i, p in enumerate(J) if i]
        best, i = max(mid) if mid else (0, 0); q.cut = i if best > .15 * np.linalg.norm(tip - J[0]) else 0; q.joint = J[q.cut] if q.cut else None
        if q.cut: q.a, q.c = np.linalg.norm(q.joint - q.at), np.linalg.norm(tip - q.joint); q.len = q.a + q.c
        else: q.len = np.linalg.norm(tip - q.at)
        q.over = float(np.linalg.norm(P - tip, axis=1).max()) if len(line) > 1 else 0.0; q.pole = V(0, 0, 1 if kind == "hand" else -1); q.bent = False
        if q.cut:
            d = unit(tip - q.at); off = (q.joint - q.at) - d * (d @ (q.joint - q.at))
            if np.linalg.norm(off) > .07 * q.len: q.pole, q.bent = unit(off), True
        return q
    def place(s, W, q, target, pole):
        """the limb to its target; returns how far it stayed from it"""
        def carry(n, R, p): W[n] = (R, p - R @ s.pivot(n))
        R, t = W[s.b[q.line[0]]["parent"]]; p = R @ q.at + t; v = target - p; L = np.linalg.norm(v); u = v / max(L, 1e-9); e = pole - u * (u @ pole); sure = np.linalg.norm(e) / np.linalg.norm(pole); e = unit(e); old = s.was.get(q.line[0])
        if old is not None:                                                                    # where the limb nearly points where its joint should, the joint keeps the side it had and comes over slowly
            o = old - u * (u @ old)
            if np.linalg.norm(o) > .05: o = unit(o); a = math.atan2(u @ np.cross(o, e), o @ e); most = math.radians(8 + 26 * sure); e = o * math.cos(x := min(max(a, -most), most)) + np.cross(u, o) * math.sin(x)
        s.now[q.line[0]] = e; hinge, was = np.cross(u, e), np.cross(q.tip - q.at, q.pole); lay = lambda d, d0: frame(d, np.cross(hinge, d)) @ frame(d0, np.cross(was, d0)).T       # both halves turn about one hinge, square to them
        if not q.cut:                                                                          # one bone: half thigh, half foot, as a body of two would do it
            l = min(L / q.len, .995); k = u * l / 2 + e * math.sqrt(max(0, .25 - l * l / 4)); d = unit(k * .9 + u * l * .55); carry(q.line[0], lay(d, q.tip - q.at), p); return 0.0
        l = min(max(L, abs(q.a - q.c) + .02 * q.len), q.len * .997); c = (q.a ** 2 + l * l - q.c ** 2) / (2 * q.a * l); k = p + u * q.a * c + e * q.a * math.sqrt(max(0, 1 - c * c)); end = p + u * l
        Ra, Rc = lay(k - p, q.joint - q.at), lay(end - k, q.tip - q.joint)
        for i, n in enumerate(q.line): (carry(n, Ra, p + Ra @ (s.pivot(n) - q.at)) if i < q.cut else carry(n, Rc, k + Rc @ (s.pivot(n) - q.joint)))
        return max(0.0, L - q.len * .997)
    def pose(s, D, t):
        c = D.at(t); g = s.high; W = {}; Dh = lean(c["turn"]); Dc = Dh @ lean(c["chest"]); one = s.hips == s.chest; low = 0.0; s.now = {}; lifts = min(c["RF"][1], c["LF"][1], 1)
        for _ in range(4):
            Rh = (between(Dh, Dc, .7) if one else Dh) @ s.B; centre = s.stand + V(c["hip"][0], c["hip"][1], -c["hip"][2]) * g + V(0, low, 0); W = {}
            for n in s.up(s.hips)[1:]: W[n] = (np.eye(3), np.zeros(3))
            W[s.hips] = (Rh, centre - Rh @ s.Hc)
            for i, n in enumerate(s.spine): Rp, tp = W[s.b[n]["parent"]]; R = between(Dh, Dc, (i + 1) / len(s.spine)) @ s.B; W[n] = (R, Rp @ s.pivot(n) + tp - R @ s.pivot(n))
            s.fill(W, [s.b[s.limbs[n].line[0]]["parent"] for n in s.limbs]); miss, soles = 0.0, []
            for n, a, k in ((s.feetn[0], "RF", "RK"), (s.feetn[1], "LF", "LK")):
                q = s.limbs[n]; f, pole = c[a], c[k]; goal = q.home + V(q.side * f[0], max(0, f[1]), -f[2]) * g; Dy = ry(-c["turn"][0])
                if s.crawls: w = s.knee + (pole - V(*REST[k])) * .5; pole = V(q.side * w[0], w[1], -w[2])
                elif q.bent: d = pole - V(*REST[k]); pole = q.pole + V(q.side * d[0], d[1], -d[2]) * .7
                else: pole = V(q.side * pole[0], pole[1], -pole[2])
                m = s.place(W, q, goal, Dy @ pole); miss = max(miss, m if f[1] < .03 else 0)
                if q.flat: R = Dy @ rx(-min(35, f[1] * 110)); R0, t0 = W[q.flat]; p = R0 @ s.pivot(q.flat) + t0; W[q.flat] = (R, p - R @ s.pivot(q.flat))
                if not q.cut: R, tt = W[q.line[0]]; soles.append((s.corners([q.line[-1]]) @ R.T + tt)[:, 1].min())
            if soles: step = s.floor + max(0, lifts) * g - min(soles)
            else: step = -miss * 1.02
            if abs(step) < .01: break
            low += step
        for i, pair in enumerate(s.pairs):                                                      # the first pair dances; every pair behind it repeats it a little later and lower
            d = D.at(t - i * .055); C = lean(d["turn"]) @ lean(d["chest"])
            for n, a, k in ((pair[0], "RH", "RE"), (pair[1], "LH", "LE")):
                q = s.limbs[n]; h, e = d[a].copy(), d[k].copy(); A = q.len * (1 if not s.crawls else .86)
                if i: h = h + V(.12, -s.fan, 0) * i; h = h / max(1, np.linalg.norm(h) / .97)
                x = h[0] * A if h[0] > 0 else max(h[0] * A, h[0] / .33 * s.wide) if s.wide / .33 < A else h[0] * A
                if s.crawls: e = e + V(.7, .5, 0)
                R, tt = W[s.b[q.line[0]]["parent"]]; p = R @ q.at + tt; goal = p + C @ V(q.side * x, h[1] * A, -h[2] * A); goal[1] = max(goal[1], s.floor + .02 * g + q.over); s.place(W, q, goal, C @ V(q.side * e[0], e[1], -e[2]))
        if s.head and s.head in s.b:
            Hd = (Dc if not one else between(Dh, Dc, .7)) @ lean(c["head"]) ; Hd = between(np.eye(3), Hd, .85); base = W[s.b[(s.neck or [s.head])[0]]["parent"]][0]; goal = Hd @ (np.eye(3) if s.crawls else rx(s.tilt * .6))
            for i, n in enumerate(s.neck + [s.head]): R = between(base, goal, (i + 1) / (len(s.neck) + 1)); Rp, tp = W[s.b[n]["parent"]]; W[n] = (R, Rp @ s.pivot(n) + tp - R @ s.pivot(n))
        for i, n in enumerate(s.tail): Rp, tp = W[s.b[n]["parent"]]; a = 2 * math.pi * t / D.length * round(D.length / .66); R = Rp @ rx(12) @ ry(7 * math.sin(a - .7 * i)); W[n] = (R, Rp @ s.pivot(n) + tp - R @ s.pivot(n))
        s.fill(W, s.b); s.was = s.now; return W
    def fill(s, W, names):
        for n in names:
            for m in s.up(n)[::-1]:
                if m not in W: W[m] = W[s.b[m]["parent"]] if s.b[m].get("parent") else (np.eye(3), np.zeros(3))
    def frames(s, D, fps=24):
        n = max(8, round(D.length * fps)); s.was = {}
        for _ in range(2): F = [s.pose(D, i / n * D.length) for i in range(n)]                  # twice round, so that the end knows the beginning
        order = sorted(s.loose, key=lambda b: len(s.up(b)))
        if order:                                                                               # what hangs is late and wants to hang: it follows where its parent was a moment ago
            late = max(1, round(.08 * fps))
            for _ in range(2):
                for b in order:
                    par = s.b[b]["parent"]
                    for i in range(n): Rp, tp = F[i][par]; R = between(np.eye(3), F[(i - late) % n][par][0], .6); F[i][b] = (R, Rp @ s.pivot(b) + tp - R @ s.pivot(b))
            for f in F:
                for b in s.b:
                    if b not in order and any(a in order for a in s.up(b)): f[b] = f[s.b[b]["parent"]]
        return F
    def dance(s, D, fps=24, tol=(.6, .05)):
        F = s.frames(D, fps); F.append(F[0]); n = len(F) - 1; out = {}
        for b in s.b:
            par, c = s.b[b].get("parent"), s.pivot(b); last = np.zeros(3); A, X = [], []
            for W in F: R, t = W[b]; Rp, tp = W[par] if par else (np.eye(3), np.zeros(3)); last = near(Rp.T @ R, last); A.append(last); X.append(Rp.T @ (R @ c + t - tp) - c)
            A, X, g = np.array(A) * (-1, 1, -1), np.array(X), {}
            if any(s.b[b].get("rotation", ())) and np.abs(A).max() < .01: continue
            assert max(map(abs, s.b[b].get("rotation", (0,)))) < 5, (b, "turned at rest: whether the game adds or multiplies the two turns is not proved")
            for what, Y, e in (("rotation", A, tol[0]), ("position", X, tol[1])):
                if np.abs(Y).max() < e: continue
                g[what] = [num(v) for v in Y[0]] if np.abs(Y - Y[0]).max() < e else {f"{i / n * D.length:.4f}": [round(float(v), 2) for v in Y[i]] for i in thin(Y, e)}
            if g: out[b] = g
        return {"loop": True, "override_previous_animation": True, "animation_length": round(D.length, 4), "bones": out}
