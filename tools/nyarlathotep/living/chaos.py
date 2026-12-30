"""Nyarlathotep, fourth body: what was in the chest has eaten its way through him. A long head without a face, one upright mouth in it, its crest bent back into a ring: the sun it broke, made again out of itself. Six arms of it for legs, four that remember his.
    M = Chaos(); CMOVES[name](M) -> (poses, info)      python3 chaos.py [move ...]: sheets in /tmp/phase4; slim, game: see bench"""
from king import *
from flesh import curve
from scipy.interpolate import PchipInterpolator as Pc
sys.path.insert(0, str(HERE))
class Parts:
    """the pieces every limb is made of; the rules are those of King.limbs"""
    def __init__(s, B): s.B, s.go = B, B.loft; s.cap, s.ten, s.red, s.bn, s.gb = capsule(), veinpaint(.40), veinpaint(.26), biopaint(.44), biopaint(.48, 4.2, .15)
    def shaft(s, b, p, q, w, f=(0, 0, -1), bow=0., thin=.44, paint=None): d = q - p; f = V(*f); X = np.array((1.0, .82, thin, thin, .86, 1.06)); s.go(b, [p + d * t + f * bow * math.sin(math.pi * t) for t in (0, .1, .3, .7, .9, 1)], w * X, paint or s.gb, None, 6, f)
    def roller(s, b, c, ax, wide, thick): ax = unit(ax); f = np.cross(ax, V(0, 0, 1)); s.go(b, [c - ax * wide * .53, c - ax * wide * .33, c + ax * wide * .33, c + ax * wide * .53], np.array((.1, 1, 1, .1)) * thick, s.cap, None, 8, f if np.linalg.norm(f) > .1 else (0, 1, 0), solid=False)
    def cord(s, b, pts, w, paint=None, flat=.7, f=(0, 0, -1)): W = np.array(w, float); s.go(b, [V(*p) for p in pts], W, paint or s.ten, W * flat, 5, f, solid=False)
    def web(s, b, K, up=(0, 0, -1), hole=.47): s.B.sheet(b, K, webpaint(hole), 4.4, up)
hot4 = lambda P: np.maximum(np.clip(1 - np.linalg.norm((P - V(0, 88, 0)) * (.8, .45, .8), axis=-1) / 14, 0, 1), .55 * np.clip(1 - np.abs(P[..., 1] - 54) / 14, 0, 1) * np.clip(1 - np.hypot(P[..., 0], P[..., 2] - 8) / 26, 0, 1))
def limbflesh(tone=.36, per=3.4): return hosepaint(tone, per, BEAST_, hot4, 3.6, True)
LEGA = (-32, 32, -90, 90, -148, 148)
class Chaos:
    phase = 4
    def __init__(s, paint=True): s.S = Skeleton(); s.B = Skin((-84, -4, -84), (84, 190, 90), 1.3); s.frame(); s.flesh(); s.B.prune(); s.drop(); s.B.last = dust([(V(0, 136, -18), 14, .9), (V(0, 100, -4), 9, .5)]); (s.B.paint() and s.B.few(200)) if paint else None
    def drop(s):
        import json; f = HERE / "models" / f"unseen_{s.phase}.json"; d = json.loads(f.read_text()) if f.exists() else {}
        if d.get("of") == len(s.B.quads): k = set(d["faces"]); s.B.quads = [q for i, q in enumerate(s.B.quads) if i not in k]
        elif d: print(f.name, "is old")
    def frame(s):
        a = s.S.add; a("core", None, V(0, 50, 8), V(0, 66, 10)); a("belly", "core", V(0, 66, 10), V(0, 82, 8)); a("chest", "belly", V(0, 82, 8), V(0, 100, 2)); a("h0", "chest", V(0, 100, 2), V(0, 112, -4)); a("h1", "h0", V(0, 112, -4), V(0, 123, -8)); a("visage", "h1", V(0, 123, -8), V(0, 148, -9))
        for e, n in ((-1, "R"), (1, "L")): a("jaw" + n, "visage", V(e * 5.5, 136, -9), V(e * 5.5, 136, -20), (0, 1, 0))
        s.crest = curve([V(*p) for p in ((0, 147, -8), (2, 164, -2), (6, 175, 13), (4, 173, 32), (-5, 159, 43), (-9, 141, 40), (-4, 130, 27))], 8); s.cb = [a(f"t{i}", f"t{i-1}" if i else "visage", s.crest[i], s.crest[i + 1], (0, 0, 1)) for i in range(7)]
        s.legs = []
        for k, g in enumerate(LEGA):
            r_ = math.radians(g); d = V(math.sin(r_), 0, -math.cos(r_)); P = curve([V(0, 0, 8) + d * r + V(0, y, 0) for r, y in ((5, 57), (22, 68), (40, 60), (53, 38), (59, 14), (68, 2.6))], 7); s.legs.append(([a(f"l{k}{j}", f"l{k}{j-1}" if j else "core", P[j], P[j + 1], d) for j in range(6)], P, d))
        s.arms = {}
        for e, m in ((-1, "R"), (1, "L")):
            for u, J in (("a", ((15, 99, 2), (41, 106, 12), (47, 78, -20))), ("b", ((10, 84, 3), (27, 72, 9), (22, 62, -17)))):
                J = [V(e * x, y, z) for x, y, z in J]; n = u + m; z = 1.0 if u == "a" else .68; a("clav" + n, "chest" if u == "a" else "belly", V(e * 2, J[0][1] - 2, 4), J[0]); a("upper" + n, "clav" + n, J[0], J[1]); a("fore" + n, "upper" + n, J[1], J[2]); fw = unit(unit(J[2] - J[1]) * .7 + V(0, -.25, -.6)); bk = unit(V(0, 1, 0) - fw * fw[1]); sd = np.cross(fw, bk); w = J[2]; a("hand" + n, "fore" + n, w, w + fw * 7 * z, bk); F = []
                for i in range(4 if u == "a" else 3):
                    p = w + fw * 7 * z + sd * (i - (1.5 if u == "a" else 1)) * 2.6 * z; row = []; g = 0
                    for j, L in enumerate((9.0, 10.5) if u == "a" else (8, 8)): g += (10, 34)[j]; dd = spin(np.cross(fw, -bk), g) @ unit(fw + sd * (i - 1.5) * .16); row.append(a(f"f{i}{'ab'[j]}{n}", row[-1] if row else "hand" + n, p, p + dd * L * z, bk)); p = p + dd * L * z
                    F.append(row)
                s.arms[n] = (J, F, fw, bk, sd, z, e)
    def flesh(s):
        B, S = s.B, s.S; go = B.loft; T = Parts(B); fl = limbflesh
        # legs: thick as trunks where they leave him, with the skin stretched between them
        for k, (row, P, d) in enumerate(s.legs):
            W = np.array((15, 13.5, 11, 8.4, 6.0, 3.6, .3)) * (1.0 if k < 2 else 1.08)
            for j, b in enumerate(row): u = P[j + 1] - P[j]; go(b, [P[j] - u * .10, P[j] + u * .5 + unit(np.cross(u, np.cross(u, V(0, 1, 0)))) * -.5, P[j + 1] + u * (.08 if j < 5 else 0)], [W[j], (W[j] + W[j + 1]) / 2 + .5, W[j + 1]], fl(), None, 9, V(0, 1, 0) if j < 2 else d, (.5 if j else 0, 0), s0=j * 15.)
            sd = np.cross(d, V(0, 1, 0))
            for j in range(5):
                u = P[j + 1] - P[j]; up = unit(np.cross(sd, u)); up = up if up[1] > 0 or j > 3 else -up
                for e in (-1, 1): a_ = unit(up + sd * e * .9); go(row[j], [P[j] + a_ * W[j] * .46 - u * .04, P[j] + u * .5 + a_ * (W[j] + W[j + 1]) * .27, P[j + 1] + a_ * W[j + 1] * .44], np.array((2.2, 4.4, 1.8)) * W[j] / 13, T.red if (j + k) % 3 else T.bn, None, 5, a_, solid=False)
            for j in (1, 2, 3): c = (P[j] + P[j + 1]) / 2; up = unit(np.cross(np.cross(P[j + 1] - P[j], V(0, 1, 0)), P[j + 1] - P[j])); go(row[j], [c + up * W[j] * .38, c + up * (W[j] * .5 + 5.5 - j) + d * 2.0], [3.0 - .4 * j, .2], T.bn, [4.2 - .5 * j, .3], 5, d, solid=False)                    # bone still stands in them
        order = [0, 2, 4, 5, 3, 1]
        for i, j in zip(order, order[1:] + order[:1]): A, C = s.legs[i][1], s.legs[j][1]; T.web("core", (A[0] * .5 + A[1] * .5, C[0] * .5 + C[1] * .5, C[0] * .75 + C[1] * .25 - V(0, 9, 0), A[0] * .75 + A[1] * .25 - V(0, 9, 0)), (0, -1, .1), .56)
        go("core", [V(0, 46, 8), V(0, 54, 8), V(0, 62, 9), V(0, 69, 10)], [10, 21, 17, 12], fl(.36), [10, 20, 16, 11], 9, (0, 0, -1), (.6, 0))
        # trunk: cords wound round what is left of his back, and down the front the row of fires
        for k in range(6):
            a0 = k * math.pi / 3 + .3; Q = [V(math.sin(a0 + v * 1.5) * r_, y, z - math.cos(a0 + v * 1.5) * r_ * .85) for v, r_, y, z in ((0, 6.5, 62, 10), (.33, 5.2, 74, 9.5), (.66, 6.6, 86, 7), (1, 8.6, 98, 3))]; go(lambda i, n: ("core", "belly", "chest")[min(2, int(3 * i / n))], Q, [6.5, 5.6, 5.8, 5.0], fl(.38, 1.7), None, 6, (0, 0, -1), smooth=7)
        for k in range(9):
            y = 66 + k * 4.4; b = "belly" if y < 82 else "chest"; z = 10.5 + 5.5 * math.sin((y - 60) / 14); go(b, [V(0, y - 1.9, z + 3), V(0, y, z + 3), V(0, y + 1.9, z + 3)], [6, 4.2, 6], T.gb, None, 6, (0, 0, 1)); go(b, [V(0, y, z + 5), V(0, y - 3.4, z + 13 + 3 * math.sin(k))], [2.4, .25], T.bn, [4, .5], 4, (0, 1, 0), solid=False)
        go(lambda i, n: "belly" if i < 3 else "chest", [V(0, y, -z) for y, z in ((68, -1.5), (74, -.2), (80, .8), (86, 2.6), (92, 5.4), (98, 8.4), (102, 9.2))], [1.5, 3.6, 4.4, 4.8, 4.6, 3.6, .8], railpaint(), [1.2, 2.4, 2.8, 3, 2.8, 2.4, .6], 6, (0, 0, -1), solid=False)
        for k, (y, w) in enumerate(((97, 13), (92, 16), (87, 16), (82, 13.5), (77, 10.5))):                             # his ribs, bent open: now they are a ruff of hooks
            for e in (-1, 1): Q = [V(e * w * r_, y + h + (2 if k < 2 else 0), z) for r_, h, z in ((.22, 0, 13), (.72, 2.0, 10), (1.05, 1.0, 1), (1.12, -1.0, -8), (.86 + .1 * math.sin(k * 3), -4, -15))]; go("chest" if y > 82 else "belly", Q, [2.6, 3.0, 2.6, 1.8, .2], T.gb if k % 2 else T.bn, [1.6, 1.5, 1.3, 1.0, .2], 4, (0, 1, 0), smooth=6, solid=False)
        # neck and head
        go("h0", [V(0, 96, 4), V(0, 104, 0), V(0, 113, -4.5)], [17, 12.5, 11], fl(.40, 1.6), [14, 11.5, 11], 9, (0, 0, -1)); go("h1", [V(0, 111, -3.6), V(0, 118, -6.6), V(0, 124.5, -8)], [11.2, 10.6, 12], fl(.42, 1.6), [11, 10.6, 11.4], 9, (0, 0, -1), (.4, 0))
        go("visage", [V(0, 122, -7), V(0, 128, -6.2), V(0, 136, -5.4), V(0, 143, -6), V(0, 149, -7.6)], [13, 19, 22, 20.5, 17.5], fl(.44, 2.6), [11.6, 13.6, 14.4, 15, 16], 10, (0, 0, -1), (.4, 0)); c = V(0, 136, -13.4)
        B.face("visage", (c + V(-6.4, -12, 0), c + V(6.4, -12, 0), c + V(6.4, 12, 0), c + V(-6.4, 12, 0)), c + V(0, 0, 3), mat(lambda q: put(shade(hexs("ffcf60", "f07818", "8c2408", "2a0705", "080203"), np.hypot(q.u * 2 - 1, (q.v * 2 - 1) * .85) * 1.1), np.hypot(q.u * 2 - 1, (q.v * 2 - 1) * .95) > 1.06, NOT), 4, True), lambda u, v: NS(N=np.broadcast_to(V(0, 0, -1), u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 4)
        for e, n in ((-1, "R"), (1, "L")):
            j = "jaw" + n; Q = [V(e * x, 136 + y, z) for x, y, z in ((1.0, -14.5, -11.5), (4.6, -10, -15), (6.4, -3.5, -17), (6.4, 3.5, -17), (4.4, 10, -15.4), (.8, 14.5, -11.8))]; go(j, Q, [1.6, 4.2, 5.4, 5.4, 4.2, 1.6], veinpaint(.40), [3, 6, 8, 8, 6, 3], 6, (0, 0, -1), smooth=8, solid=False)
            for i, y in enumerate(np.linspace(-11.5, 11.5, 10)): x = 5.6 * math.sqrt(max(.05, 1 - (y / 14.5) ** 2)); L = (6.8, 4.2, 5.4, 3.6)[(i + (e > 0) * 2) % 4]; z = -18.0 + 3.2 * (abs(y) / 12) ** 2; go(j, [V(e * (x + .8), 136 + y, z + 1.4), V(e * (x - L * .5), 136 + y * .97, z - .8), V(e * (x - L), 136 + y * .93, z - .2)], [1.7, 1.25, .1], toothpaint(), None, 4, (0, 1, 0), solid=False)
            [T.web(j, K, (e, 0, -.3), h) for K, h in (((V(e * 6.6, 148, -11), V(e * 9.6, 137, -8), V(e * 6.6, 137, -17), V(e * 3.8, 146, -15)), .7), ((V(e * 9.6, 137, -8), V(e * 6.4, 123, -9), V(e * 3.8, 126, -15), V(e * 6.6, 137, -17)), .7))]
            for i, (y, h) in enumerate(((131, 9), (138, 12), (144, 8))): go("visage", [V(e * 8.6, y, -4), V(e * (11 + h * .35), y + 1, 1), V(e * (9 + h * .3), y + 4, 4 + h)], [2.8, 1.9, .15], fl(.40, 1.1), None, 5, (0, 1, 0), solid=False)
        W = (17.5, 13.6, 10.8, 8.6, 6.6, 4.8, 2.8, .2)
        for e in (-1, 1):
            for x, w in ((.42, 4.2), (.86, 3.4)): go('visage', [V(e * x * 5, 121, -10), V(e * x * 10.2, 130, -9.5 + x * 4), V(e * x * 11.4, 139, -9 + x * 4.6), V(e * x * 9.4, 149, -13 + x * 5)], [1.4, w, w, 2], T.red if x > .5 else T.ten, [1, 3, 3, 1.6], 5, (0, 0, -1), smooth=6, solid=False)
        for i, b in enumerate(s.cb): p, q = s.crest[i], s.crest[i + 1]; u = q - p; go(b, [p - u * .10, q + u * (.08 if i < 6 else 0)], [W[i], W[i + 1]], fl(.40, 2.0), None, 9, (1, 0, 0), (.5, 0), s0=i * 17.); go(b, [(p + q) / 2 + unit(np.cross(u, V(1, 0, 0))) * W[i] * .42, (p + q) / 2 + unit(np.cross(u, V(1, 0, 0))) * (W[i] * .5 + (15, 10, 17, 11, 15, 9, 7)[i])], [3.6 - .3 * i, .2], leafpaint(), [1.8, .2], 4, unit(u), solid=False)                             # and the rays of the old sun stand on it
        for i in range(9):                                                                              # splinters of the broken one, grown in round the neck
            a = -2.3 + 4.6 * i / 8
            if i in (3, 6): continue
            c = V(7.6 * math.sin(a), 104 - 4 * math.cos(a), 0 - 6.6 * math.cos(a)); t = V(math.cos(a), .3 * math.sin(a), .68 * math.sin(a)); o = unit(V(math.sin(a), .35, -.6 * math.cos(a))); go("chest", [c - t * 3.2, c + t * 3.2], 3.4, leafpaint(), 1.8, 5, o, solid=False); go("chest", [c + o * 1, c + o * (8 + 3 * math.sin(i * 5))], [2.3, .2], leafpaint(), [1.3, .2], 3, t, solid=False)
        # arms
        for n, (J, F, fw, bk, sd, z, e) in s.arms.items():
            d0, d = unit(J[1] - J[0]), unit(J[2] - J[1]); hinge = unit(np.cross(d0, d)); fr = unit(np.cross(hinge, d0)); L0, L = float(np.linalg.norm(J[1] - J[0])), float(np.linalg.norm(J[2] - J[1])); o = hinge; f = unit(np.cross(o, d)); ff = unit(-d0 + d * (d0 @ d)); cl = "clav" + n
            go(cl, [V(e * 2, J[0][1] - 3, 5), (V(e * 2, J[0][1] - 3, 5) + J[0]) / 2 + V(0, 2.5, 1), J[0]], np.array((7, 7.5, 6.0)) * z, fl(.40, 1.6), None, 7, (0, 1, 0)); T.roller(cl, J[0], V(0, .3, 1), 7 * z, 6.6 * z); T.shaft("upper" + n, J[0] + d0, J[1] - d0, 5.6 * z, (0, 1, 0), 1.2); T.roller("upper" + n, J[1], hinge, 7 * z, 4.6 * z)
            T.cord("upper" + n, (J[0] + fr * 2 * z + d0, J[0] + d0 * L0 * .34 + fr * 3.6 * z, J[0] + d0 * L0 * .7 + fr * 2.6 * z, J[1] + fr * 2.2 * z - d0 * 2), np.array((1.6, 4.2, 2, 1.2)) * z, T.red, .8, fr); T.cord("upper" + n, (J[0] - fr * 2.4 * z + d0 * 3, J[0] + d0 * L0 * .5 - fr * 3.4 * z, J[1] - fr * 2.6 * z), np.array((1.4, 2.8, 1.4)) * z, None, .7, -fr)
            T.web(cl, (J[0] + V(0, -2, 0), J[0] + V(-e * 7, 1, 2), V(e * 4, J[0][1] - 12, 5), V(e * 9, J[0][1] - 9, 3)), (0, 0, -1), .50)
            for sg, w in ((1, 1.0), (-1, .8)): go("fore" + n, [J[1] - d * (5 if sg > 0 else -1) * z - ff * (1.4 if sg > 0 else 0) * z + o * sg * .4, J[1] + d * 3 * z + o * sg * 1.6 * z, J[1] + d * L * .42 + o * sg * 2.9 * z, J[1] + d * L * .8 + o * sg * 2.4 * z, J[2] - d * .6 + o * sg * 1.4 * z], np.array((1.2, 3.4, 1.9, 1.9, 3.0)) * z * w, T.gb if sg > 0 else T.bn, None, 6, f)
            for a, b_ in ((.16, .40), (.40, .62), (.62, .86)): T.web("fore" + n, (J[1] + d * L * a + o * 2.4 * z, J[1] + d * L * a - o * 2.4 * z, J[1] + d * L * b_ - o * 2.4 * z, J[1] + d * L * b_ + o * 2.4 * z), f)
            T.cord("fore" + n, (J[1] + d * 2.5 + f * 2.2 * z, J[1] + d * L * .34 + f * 3.6 * z, J[1] + d * L * .68 + f * 2.2 * z, J[2] + f * 1.7 * z), np.array((1.6, 3.6, 1.5, 1.2)) * z, T.red, .8, f); w = J[2]; T.roller("hand" + n, w, sd, 5.4 * z, 3.2 * z)
            for i, row in enumerate(F):
                h = S[row[0]]["head"]; k = (h - w) @ sd; go("hand" + n, [w + fw * .8 + sd * k * .5, h - fw * 3 * z, h], np.array((2.0, 1.3, 1.9)) * z, T.bn, None, 5, bk, solid=False); go("hand" + n, [w + bk * 1.6 * z + sd * k * .35, h + bk * 1.2 * z], [.8 * z, .6 * z], T.ten, .5, 3, bk, solid=False)
                for j, b in enumerate(row):
                    p, q = S[b]["head"], S[b]["tail"]; u = unit(q - p); x = S[b]["F"][:, 2]; g = (2.5, 2.1)[j] * z; go(b, [p - u * .9 * z, p + u * .2, p + u * 1.2 * z], [g * .5, g * 1.25, g * .7], T.cap, None, 6, x, solid=False)
                    if j == 0: go(b, [p + u * .8, (p + q) / 2, q - u * .4], [g * .84, g * .55, g * .95], T.bn, None, 5, x, solid=False)
                    else: go(b, [p + u * .8, p + (q - p) * .5, q, q + u * 4 * z - x * 2.2 * z], [g * .84, g * .8, g * .55, .12], T.gb, None, 5, x, solid=False)
            for a, b in zip(F, F[1:]): p0, p1 = S[a[0]]["head"], S[b[0]]["head"]; T.web("hand" + n, (p0, p1, p1 - fw * 4 * z, p0 - fw * 4 * z), bk)
# ---- pose
REST = dict(core=V(0, 0, 0), turn=(0, 0, 0), bend=(4, 6), twist=0.0, neck=(10, 8, -14), look=(0, 0), gape=8.0, crest=(0, 0), aaR=V(-45, 74, -26), aaL=V(47, 80, -20), abR=V(-20, 60, -20), abL=V(22, 62, -17), palR=(0, 0, 0), palL=(0, 0, 0), curlR=0.0, curlL=0.0, curlb=10.0, wave=1.0)
FEET4 = [V(0, 2.6, 8) + d * 68 for d in (V(math.sin(math.radians(g)), 0, -math.cos(math.radians(g))) for g in LEGA)]
def chaos(M, feet=None, t=0.0, **k):
    """core: moved from its place; turn, bend: of the trunk; neck: bend of h0, h1 and the head (+ is forward); look: (left and right, tilt); feet: where the six tips are; aaR...: the wrists of the upper pair, abR... of the lower; t: time in whole turns, for all that is never still"""
    q = {**REST, **k}; S = M.S; P = Pose(S); a, b, c = q["turn"]; w = q["wave"]; sn = lambda f, p: math.sin(2 * math.pi * (t * f + p)); P.root("core", ry(b) @ rz(c) @ rx(-a), S["core"]["head"] + np.asarray(q["core"], float)); P.turn("belly", ry(q["twist"] / 2) @ rx(-q["bend"][0])); P.turn("chest", ry(q["twist"] / 2) @ rx(-q["bend"][1]))
    n = q["neck"]; lk = q["look"]; P.turn("h0", ry(lk[0] * .3) @ rx(-n[0])); P.turn("h1", ry(lk[0] * .3) @ rx(-n[1])); P.turn("visage", ry(lk[0] * .4) @ rz(lk[1]) @ rx(-n[2])); P.turn("jawR", ry(q["gape"])); P.turn("jawL", ry(-q["gape"]))
    for i, b_ in enumerate(M.cb): P.turn(b_, rx(q["crest"][0] / 7 + w * (2 + i) * sn(1, -.10 * i)) @ rz(q["crest"][1] / 7 + w * (1.5 + .9 * i) * sn(1, .25 - .12 * i)))
    F = feet if feet is not None else FEET4
    for k_, (row, X, d) in enumerate(M.legs): P.chain(row, np.asarray(F[k_], float) + (V(0, w * .8 * (1 + sn(1, .17 * k_)), 0) if F[k_][1] > 4 else 0), V(d[0] * .5, 1, d[2] * .5), .85)
    for n_, (J, Fg, fw, bk, sd, z, e) in M.arms.items():
        P.turn("clav" + n_); P.limb(("upper" + n_, "fore" + n_), np.asarray(q["a" + n_], float), V(e * .8, .7, .5) if n_[0] == "a" else V(e, -.2, .5)); pl = q["pal" + n_[1]] if n_[0] == "a" else (0, 0, 0); P.turn("hand" + n_, spin(sd, pl[0]) @ spin(fw, pl[1]) @ spin(bk, pl[2])); ax = np.cross(fw, -bk); cu = q["curl" + n_[1]] if n_[0] == "a" else q["curlb"]
        for i, r_ in enumerate(Fg): [P.turn(b_, spin(ax, cu * (1, 1.2)[j] + w * 5 * sn(1, .13 * i + .2 * e + (.3 if n_[0] == "b" else 0)) * (1 + j)) @ (spin(bk, (i - 1.5) * -max(0, -cu) * .25) if j == 0 else np.eye(3))) for j, b_ in enumerate(r_)]
    return P
def tr(ks, n): return Pc([a for a, _ in ks], np.array([b for _, b in ks], float), axis=0)(np.clip(np.arange(n), ks[0][0], ks[-1][0])) if len(ks) > 1 else np.repeat(np.array([ks[0][1]], float), n, 0)
def act4(M, n, steps=(), travel=None, **k):
    """steps: (leg, from, to, where in the world, lift). Tracks begin and end at rest"""
    K = {}
    for a, v in k.items(): s_ = REST[a]; v = list(v); v = ([(0, s_)] if v[0][0] else []) + v; v += [(n - 1, s_)] if v[-1][0] < n - 1 else []; K[a] = tr(v, n)
    T = tr(travel, n) if travel else np.zeros(n); out = []
    for i in range(n):
        F = [f.copy() for f in FEET4]
        for l, a, b, to, up in steps:
            if i >= a: u = min(1, (i - a) / (b - a)); e = u * u * (3 - 2 * u); F[l] = F[l] + (V(*to) - F[l]) * e + V(0, up * math.sin(math.pi * u), 0)
        out.append(chaos(M, feet=[f + V(0, 0, T[i]) for f in F], t=i / 120, **{a: v[i] for a, v in K.items()}))
    return out, T
def idle4(M, n=150):
    out = []; w = lambda p, f=1: math.sin(2 * math.pi * (f * i / n + p)); lk = tr([(0, (0, 0)), (20, (0, 0)), (30, (16, 6)), (70, (16, 6)), (84, (-20, -8)), (118, (-20, -8)), (132, (0, 0)), (n - 1, (0, 0))], n); g = tr([(0, 8), (34, 8), (42, 26), (52, 8), (90, 8), (98, 34), (108, 6), (n - 1, 8)], n)
    for i in range(n): out.append(chaos(M, t=i / n, core=V(1.5 * w(.25), 1.6 * w(0), 0), bend=(4 + 1.5 * w(.1), 6 + 2 * w(.15)), neck=(10 + 2 * w(.2), 8 + 2 * w(.3), -14 + 3 * w(.4)), look=lk[i], gape=g[i], aaR=REST["aaR"] + V(1.5 * w(.3), 2.5 * w(.1), 2 * w(.5)), aaL=REST["aaL"] + V(1.5 * w(.7), 2.5 * w(.2), 2 * w(.6)), abR=REST["abR"] + V(3 * w(.2, 2), 1.5 * w(0), 0), abL=REST["abL"] + V(3 * w(.6, 2), 1.5 * w(.1), 0), curlR=6 * w(.4), curlL=6 * w(.9)))
    return out, dict(loop=True, travel=np.zeros(n))
def walk4(M, n=60, stride=46.0):
    """three and three, but never quite together: it does not march, it pours. The body hangs between the legs and arrives after them"""
    ph = (0, .5, .56, .06, .10, .60); duty = .62; out = []
    for i in range(n):
        u = i / n; c, s_ = lambda p, f=1: math.cos(2 * math.pi * (f * u + p)), lambda p, f=1: math.sin(2 * math.pi * (f * u + p)); F = []
        for k, f in enumerate(FEET4):
            x = (u - ph[k]) % 1
            if x < duty: F.append(f + V(0, 0, -stride * duty * .5 + stride * x))
            else: w = (x - duty) / (1 - duty); e = w * w * (3 - 2 * w); F.append(f + V(0, 17 * math.sin(math.pi * w), stride * duty * .5 - stride * duty * e))
        out.append(chaos(M, feet=F, t=u, core=V(2.4 * s_(.1), 2.0 * c(.2, 2) - 1, 2.0 * s_(.3, 2)), turn=(4, 4 * s_(.15), 2.5 * c(.1)), bend=(7 + 2 * s_(.1, 2), 8 + 2 * s_(.2, 2)), twist=-6 * s_(.2), neck=(12 + 2 * s_(.3, 2), 6, -14 - 3 * s_(.35, 2)), look=(4 * s_(.4), 3 * c(.1)), aaR=REST["aaR"] + V(0, 3 * s_(.2), 7 * s_(.6)), aaL=REST["aaL"] + V(0, 3 * s_(.7), 7 * s_(.1)), gape=8 + 4 * max(0, s_(0, 2))))
    return out, dict(loop=True, travel=np.arange(n) / n * stride, stride=stride)
def sweep4(M, n=92):
    """one long arm, all the way round, at the height of your head. The trunk goes first, the hand comes last"""
    P, T = act4(M, n, [(0, 30, 42, FEET4[0] + V(6, 0, -14), 16), (0, 74, 88, FEET4[0], 10)], core=[(20, (6, -3, 6)), (30, (7, -4, 7)), (44, (-6, -9, -10)), (62, (-5, -7, -8))], twist=[(22, -38), (31, -44), (44, 34), (56, 46), (78, 6)], bend=[(24, (2, 0)), (44, (12, 14)), (60, (10, 12))], neck=[(24, (4, 2, -10)), (44, (18, 14, -24)), (62, (14, 10, -20))], look=[(24, (30, 0)), (44, (-24, 0)), (62, (-30, 0))], aaR=[(18, (-52, 96, 24)), (30, (-50, 98, 34)), (37, (-74, 60, -24)), (41, (-44, 40, -70)), (46, (8, 36, -80)), (51, (46, 42, -66)), (59, (58, 56, -40)), (74, (-20, 70, -34))], palR=[(30, (-30, 0, 0)), (42, (0, 0, -20)), (56, (20, 0, 0))], curlR=[(26, -26), (42, -8), (50, 24), (66, 10)], aaL=[(30, (40, 72, -34)), (46, (54, 90, 10)), (66, (52, 86, 0))], gape=[(28, 30), (44, 10)])
    return P, dict(loop=False, travel=T, tell=(8, 32), hits=[(38, 50, "handaR")], open=(56, 82))
def stomp4(M, n=100):
    """the two front legs go up, higher than his shoulders, stand there, and fall"""
    L = FEET4; up = [(0, 12, 34, L[0] + V(8, 92, -4), 0), (1, 15, 37, L[1] + V(-8, 98, -4), 0), (0, 46, 52, L[0] + V(16, 0, -14), 0), (1, 49, 55, L[1] + V(-16, 0, -20), 0), (0, 76, 90, L[0], 14), (1, 84, 97, L[1], 14)]; P, T = act4(M, n, up, core=[(34, (0, 9, 15)), (45, (0, 11, 17)), (53, (0, -12, -10)), (70, (0, -10, -7))], turn=[(34, (-16, 0, 0)), (45, (-19, 0, 0)), (53, (15, 0, 0)), (70, (10, 0, 0))], neck=[(40, (-6, -8, 6)), (54, (24, 16, -20)), (72, (18, 12, -18))], aaR=[(36, (-60, 112, 4)), (46, (-62, 116, 6)), (55, (-50, 52, -34)), (72, (-48, 54, -30))], aaL=[(36, (60, 112, 4)), (46, (62, 116, 6)), (55, (50, 52, -34)), (72, (48, 54, -30))], curlR=[(40, -28), (56, 18)], curlL=[(40, -28), (56, 18)], gape=[(30, 12), (44, 48), (54, 4)], crest=[(44, (-30, 0)), (56, (34, 0))])
    return P, dict(loop=False, travel=T, tell=(12, 47), hits=[(49, 53, "l05"), (52, 56, "l15")], open=(58, 88))
def bite4(M, n=84):
    """the long head comes down out of the dark, mouth first, to the floor"""
    P, T = act4(M, n, [], core=[(20, (0, 4, 10)), (30, (0, 5, 12)), (38, (0, -32, -16)), (52, (0, -31, -14))], turn=[(20, (-6, 0, 0)), (30, (-8, 0, 0)), (38, (40, 0, 0)), (52, (38, 0, 0))], bend=[(28, (-6, -10)), (38, (32, 20)), (52, (30, 20))], neck=[(28, (-22, -26, 20)), (38, (2, -2, -4)), (52, (4, 0, -4)), (68, (10, 6, -14))], gape=[(18, 14), (30, 52), (36, 60), (39, 0), (52, 0), (62, 20)], crest=[(28, (24, 0)), (40, (-40, 0)), (56, (-20, 0))], abR=[(28, (-30, 70, -20)), (38, (-24, 12, -44)), (54, (-24, 12, -42))], abL=[(28, (30, 70, -20)), (38, (24, 12, -44)), (54, (24, 12, -42))], aaR=[(28, (-58, 92, 10)), (38, (-42, 24, -44)), (54, (-42, 22, -42))], aaL=[(28, (58, 92, 10)), (38, (42, 24, -44)), (54, (42, 22, -42))], curlR=[(38, -20)], curlL=[(38, -20)])
    return P, dict(loop=False, travel=T, tell=(10, 32), hits=[(35, 40, "visage")], open=(42, 68))
def scream4(M, n=140):
    """it stands up as far as it goes, the ring closes behind its head, and the mouth opens all the way: a pillar of fire that comes out at you and is dragged across the floor"""
    P, T = act4(M, n, [], core=[(26, (0, -14, 4)), (46, (0, 20, 2)), (110, (0, 19, 2)), (122, (0, -10, 0))], bend=[(26, (16, 18)), (46, (-6, -8)), (110, (-4, -6)), (122, (16, 18))], neck=[(26, (22, 20, -30)), (46, (-10, -10, 0)), (56, (6, 6, 8)), (108, (8, 8, 12)), (122, (24, 18, -20))], look=[(54, (-34, 0)), (62, (-34, 0)), (104, (34, 0)), (118, (10, 0))], gape=[(40, 4), (52, 66), (106, 62), (114, 2), (126, 24)], crest=[(28, (30, 0)), (50, (-48, 0)), (108, (-46, 0))], aaR=[(28, (-34, 62, -30)), (48, (-68, 126, 6)), (108, (-68, 124, 6))], aaL=[(28, (34, 62, -30)), (48, (68, 126, 6)), (108, (68, 124, 6))], abR=[(48, (-38, 78, -14)), (108, (-38, 78, -14))], abL=[(48, (38, 78, -14)), (108, (38, 78, -14))], curlR=[(48, -30), (108, -30)], curlL=[(48, -30), (108, -30)], curlb=[(48, -24), (108, -24)])
    return P, dict(loop=False, travel=T, tell=(14, 54), hits=[(58, 104, "fire")], open=(112, 134))
def shed4(M, n=110):
    """it shakes itself like a wet dog, and what flies off is alive"""
    sh = [(24 + 4 * i, 26 * (-1) ** i) for i in range(9)]; P, T = act4(M, n, [], core=[(18, (0, -14, 4)), (60, (0, -10, 0)), (74, (0, 8, 0))], twist=[(18, 0)] + sh + [(66, 0)], look=[(18, (0, 0))] + [(a, (b * 1.2, b * .6)) for a, b in sh] + [(66, (0, 0))], crest=[(18, (20, 0))] + [(a + 2, (10, b * 3)) for a, b in sh] + [(68, (0, 0))], bend=[(18, (18, 20)), (60, (10, 12)), (74, (-2, -4))], neck=[(18, (24, 20, -20)), (60, (14, 10, -16)), (76, (-4, -4, 0))], gape=[(20, 6), (40, 40), (62, 10), (76, 44), (92, 8)], aaR=[(20, (-30, 60, -34)), (74, (-62, 104, 0))], aaL=[(20, (30, 60, -34)), (74, (62, 104, 0))])
    return P, dict(loop=False, travel=T, tell=(6, 26), hits=[], open=(78, 106), sheds=[(30, "t6"), (38, "l25"), (46, "l35"), (54, "t6")])
def pant4(M, n=90):
    out = []
    for i in range(n): w = lambda p: math.sin(2 * math.pi * (i / n + p)); out.append(chaos(M, t=i / n, core=V(0, -24 + 2.5 * w(0), 0), turn=(12, 0, 4), bend=(20 - 3 * w(.05), 22 - 4 * w(.1)), neck=(26 + 3 * w(.2), 22, -16 + 5 * w(.3)), look=(10, 16), gape=16 + 12 * w(.1), crest=(-46 + 5 * w(.3), 26), aaR=V(-46, 14, -40), aaL=V(48, 14, -34), abR=V(-22, 40, -28), abL=V(24, 40, -26), curlR=-16., curlL=-12.))
    return out, dict(loop=True, travel=np.zeros(n))
CMOVES = dict(idle=idle4, walk=walk4, sweep=sweep4, stomp=stomp4, bite=bite4, scream=scream4, shed=shed4, pant=pant4)
def seenjob(T):
    from mesh import seen; from slim import VIEWS; return seen(QS, [T], VIEWS, SC, 640)
def bench(make, MV, name, phase, stills, cam, sc=1.95, slimsc=3.6):
    """the bench for the bodies that are not King: [move ...] sheets in /tmp/<name>; slim: which faces nobody sees; game: files, read back"""
    global QS, SC
    from PIL import Image; from moves import sand_, shifted; import json; a = sys.argv[1:]; f = HERE / "models" / f"unseen_{phase}.json"; out = Path("/tmp") / name; out.mkdir(exist_ok=True)
    if a == ["slim"]:
        import multiprocessing as mp; f.exists() and f.unlink(); M = make(); QS, SC = M.B.quads, slimsc; B = []
        for k, g in MV.items(): P = g(M)[0]; n = 1 if k in ("idle", "pant") else 3; B += [P[int(len(P) * (i + .5) / n)].bones() for i in range(n)]
        with mp.get_context("fork").Pool(2) as pool: best = np.max(pool.map(seenjob, B, 1), 0)
        d = [int(i) for i in np.nonzero(best < 14)[0]]; f.write_text(json.dumps({"of": len(QS), "faces": d}, separators=(",", ":"))); print("faces", len(QS), "never seen", len(d), "left", len(QS) - len(d)); return
    M = make(); print("faces", len(M.B.quads), "bones", len(M.S.b), flush=True)
    if a == ["game"]:
        import bedrock; mv, info = {}, {}
        for k, g in MV.items(): P, x = g(M); mv[k] = (P, len(P) / 30 if x["loop"] else (len(P) - 1) / 30, x["loop"]); info[k] = {u: (np.round(b, 2).tolist() if isinstance(b, np.ndarray) else b) for u, b in x.items()}
        D = HERE / "models" / "game" / name; N_ = "nyarlathotep_" + name; print("sheet", bedrock.write(D, N_, M.S, M.B, mv), "furthest corner", bedrock.check(D, N_, M.S, M.B, mv)); (D / f"{N_}.moves.json").write_text(json.dumps(info, separators=(",", ":"))); return
    G = sand_(); p = MV["idle"](M)[0][10]
    for file, rows in stills(M, p).items(): Image.fromarray(np.concatenate([scene(M.B.quads, p.bones(), y, e, s_, W, H, at, G if e > 0 else None, 2, (104, 98, 100), (), (120, 70)) for y, e, s_, W, H, at in rows], 1)).save(out / f"{file}.png")
    for k in [k for k in a if k in MV]: P, x = MV[k](M); T = x["travel"]; idx = np.linspace(0, len(P) - 1, 12 if not x["loop"] else 6).round().astype(int); ims = [scene(M.B.quads, shifted(P[i], -T[i] * (not x["loop"])), 146, 8, sc, 400, 460, cam, G, 1, (74, 62, 62), (), (120, 70)) for i in idx]; Image.fromarray(np.concatenate([np.concatenate(ims[i:i + 6], 1) for i in range(0, len(ims), 6)], 0)).save(out / f"{k}.png")
if __name__ == "__main__":
    def stills(M, p): h, c = p.at("visage", V(0, 136, -10)), p.at("chest", V(0, 92, 0)); return dict(body=[(y, a, 3.9, 620, 860, (0, 92, 0)) for y, a in ((180, 4), (148, 8), (92, 5), (24, 10))], face=[(180, 2, 11, 560, 600, h), (146, -8, 11, 560, 600, h), (176, 2, 11, 560, 600, c), (140, 6, 11, 560, 600, c)])
    bench(Chaos, CMOVES, "phase4", 4, stills, (0, 88, -8))
