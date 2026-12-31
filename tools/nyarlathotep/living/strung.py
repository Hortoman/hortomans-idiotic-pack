"""His order, 2026-12-31, 22:18: the skull with nothing but tendrils to carry it. "A version of phase 2 that has no skeleton, only tendrils", and the same of phase 3. The rig is the old one, bone for bone, so both move exactly as the second and third body do and need no clips of their own; only what hangs on the bones is new: where a bone was, a rope grips into the next.
    Strung2() on the moves of 2, Strung3() on the moves of 3        python3 strung.py -> /tmp/strung.png"""
from thrall import *
from flesh import curve
def ropes(s, go, tone=(0, 1, 2, 3)):
    """what stands where he had a backbone: four ropes laid round each other, a knot where the legs hang, a knot where the arms do"""
    C = curve([V(*p) for p in s.SPINE], 60); name = lambda y: "hips" if y < 53 else "spine1" if y < 62 else "spine2" if y < 70.5 else "chest" if y < 77 else "neck"
    MIX = (nightcrawler(2.6, None, .05, 3.6), gut(.34, 3.6), deepworm(2.4, .7, 3.6), sinew(.75, 3.8), artery(3.8)); big = s.phase == 2
    for k in range(4):
        a0 = k * math.pi / 2 + .3; I = [int(i) for i in np.linspace(0, 59, 11)]; Q = []
        for j, i in enumerate(I): u = unit(C[min(59, i + 2)] - C[max(0, i - 2)]); x = V(1, 0, 0); y = np.cross(u, x); a = a0 + j * .62; r = 4.0 + 1.9 * math.sin(j * 1.1 + k * 2); Q.append(C[i] + (x * math.cos(a) + y * math.sin(a) * .85) * r)
        W = np.array([6.4 + 1.7 * math.sin(j * .9 + k * 1.7) for j in range(11)]) * (1 if big else .86); go(lambda i, n, Q=Q: name((Q[i][1] + Q[min(i + 1, n)][1]) / 2), Q, W, MIX[tone[k]], None, 7, (0, 0, -1), solid=False)
    for b, c, r, m in (("hips", V(0, 47.5, 3.6), 9.2, 5), ("chest", V(0, 74.5, 3.4), 10.6, 6)):                                       # the knots: loops that go in and come out again
        for k in range(m):
            t = k * math.pi / m; ax = unit(V(math.cos(t), .5 * math.sin(k * 2.1), math.sin(t))); e1 = unit(np.cross(ax, V(0, 1, .2))); e2 = np.cross(ax, e1); A = np.linspace(.3 * k, .3 * k + 4.6, 9); go(b, [c + (e1 * math.cos(a) * 1.12 + e2 * math.sin(a) * .8) * r * (.72 + .10 * math.sin(3 * a + k)) for a in A], np.array((2.2, 4.4, 5.2, 5.6, 5.4, 5.6, 5.0, 3.8, 1.0)) * r / 10, MIX[(k + 1) % 5], None, 6, (0, 0, -1), solid=False)
    for k in range(7): x = (k - 3) / 3; L = (13, 21, 15, 26, 17, 23, 12)[k]; p = V(x * 8, 43.5 + abs(x), 3 + 2 * (k % 2)); w = 3.4 - .5 * (k % 3); go("hips", [p, p + V(x * 2.4, -L * .45, 1.6), p + V(x * 1.6 + math.sin(k * 2.7) * 1.6, -L * .8, .4), p + V(x * 3 + math.sin(k * 2.7) * 3, -L, 3)], [w, w * .78, w * .5, .15], MIX[(k + 2) % 5], None, 5, (0, 0, 1), solid=False)
def limbs_(s, go):
    """no bone, no joint: a rope that thickens where it carries, and a thinner one that has wound itself round it"""
    S = s.S; fat = 1.0 if s.phase == 2 else .82; ks = {("L", 1): "crawler", ("R", 1): "gut", ("L", 0): "deep", ("R", 0): "rot"}
    def round_(row, P, w, turns, paint, a0):
        for j, b in enumerate(row):
            p, q = P[j], P[j + 1]; d = unit(q - p); x = unit(np.cross(d, V(.2, .1, 1))); y = np.cross(d, x); A = np.linspace(0, 1, 6); go(b, [p + (q - p) * t + (x * math.cos(a0 + (j + t) * turns * 6.283) + y * math.sin(a0 + (j + t) * turns * 6.283)) * w[j] * .52 for t in A], [w[j] * .34 * (1 if .05 < t < .95 else .8) for t in A], paint, None, 4, (0, 0, -1), solid=False)
    for e, n in ((-1, "R"), (1, "L")):
        hp, kn, hk, ft = [V(*p) for p in s.LEG[e]]; P = [hp + V(0, 1.5, 0), kn, hk, ft, ft + V(e * 1.5, -.9, -10)]; row = [b + n for b in ("thigh", "shin", "meta", "foot")]; W = np.array((12.4, 10.4, 8.0, 6.2, .3)) * fat
        tentacle(go, row, P, W, ks[n, 1], lambda j: V(0, .3, -1) if j < 3 else V(0, 1, 0), 8, .05, 3.8); round_(row[:3], P, W, .8, sinew(.7, 4.2) if e > 0 else artery(4.2), e)
        def knot(b, c, u, r, paint): u = unit(u); go(b, [c - u * r * .95, c - u * r * .5, c + u * r * .5, c + u * r * .95], np.array((.9, 1.9, 1.9, .9)) * r, paint, None, 8, (0, 0, -1), (.6, .6), solid=False)          # a rope that bends sharply bulges
        for b, i in (("shin", 1), ("meta", 2), ("foot", 3)): knot(b + n, P[i], unit(P[i] - P[i - 1]) + unit(P[i + 1] - P[i]), W[i] * .60, gut(.42, 3.8) if (i + (e > 0)) % 2 else nightcrawler(2.6, None, .05, 3.8))
        for k, (x, z, L) in enumerate(((-4.2, -6.5, 8), (4.0, -5.0, 7.5), (e * 5.5, 3.5, 8))): a = ft + V(0, .6, -1); go("foot" + n, [a, a + V(x * .6, .2, z * .5), a + V(x * 1.35, -1.5, z * 1.2), a + V(x * 1.9, -1.2, z * 1.9 + math.sin(k * 2) * 2)], np.array((3.6, 3.0, 1.9, .15)) * fat, gut(.3, 4.0) if k % 2 else nightcrawler(2.6, None, .05, 4.0), None, 5, (0, 1, 0), solid=False)          # it stands on roots
        J = [V(*p) for p in s.ARM[e]]; F, th, fw, bk, sd = s.fing[n]; P = [V(e * 3, 75.6, 2), J[0], J[1], J[2], J[2] + fw * 5.0]; row = [b + n for b in ("clav", "upper", "fore", "hand")]; W = np.array((8.0, 9.4, 7.2, 5.6, 4.2)) * (fat * .96)
        tentacle(go, row, P, W, ks[n, 0], (0, .2, -1), 7, .05, 3.9); round_(row[1:3], P[1:], W[1:], 1.1, artery(4.2) if e > 0 else sinew(.7, 4.2), 2 * e)
        for b, i in (("upper", 1), ("fore", 2), ("hand", 3)): knot(b + n, P[i], unit(P[i] - P[i - 1]) + unit(P[i + 1] - P[i]), W[i] * .58, nightcrawler(2.6, None, .05, 3.9) if (i + (e > 0)) % 2 else gut(.42, 3.9))
        for i, r in enumerate(F + [th]): Q = [S[r[0]]["head"] - fw * 1.6, S[r[0]]["tail"], S[r[1]]["tail"], S[r[2]]["tail"] + (S[r[2]]["tail"] - S[r[2]]["head"]) * 1.1]; tentacle(go, r, Q, np.array((2.9, 2.5, 1.9, .15)) * (fat ** .5), ("gut", "flesh", "deep", "crawler", "rot")[i], (0, 0, -1), 5, .05, 4.2)
def carried(s, go):
    """the worm that wears him, and the thin ones in its nape"""
    M = s.maw; W_ = (9.4, 9.6, 9.4, 8.6, 7.8, 7.0, 6.0, 5.0) if s.phase == 2 else (15, 14, 13, 11.6, 10, 8.4, 7.2, 6.0); tentacle(go, s.maws, M, W_, "crawler", lambda j: unit(np.cross(np.cross(unit(M[j + 1] - M[j]), V(.25, 1, .35)), unit(M[j + 1] - M[j]))), 9, .05, 4.0); s.face(go, s.skull(0, .6, 3.2), s.skull(0, 1.2, -5.4), "skull", .74); s.skull.build(s.B)
    for k, (row, pts) in enumerate(s.tend): tentacle(go, row, pts, np.linspace((4.8, 4.2, 5.4)[k], .3, 5), ("gut", "deep", "flesh")[k], (0, .4, -1), 6, .05, 4.2)
class Strung2(King):
    def __init__(s, paint=True): s.unseen = "strung2"; super().__init__(paint, 2)
    def flesh(s): s.spots = [(V(0, 78, -2), 10, .8), (s.skull(0, 0, -2), 7, .6)]; go = s.B.loft; ropes(s, go); limbs_(s, go); s.sleepers(go); carried(s, go)
class Strung3(Thrall):
    def __init__(s, paint=True): s.unseen, s.bare = "strung3", True; super().__init__(paint)
    def flesh(s):
        s.spots = [(V(0, 80, 6), 12, .8), (s.skull(0, 0, -2), 7, .6)]; go = s.B.loft; ropes(s, go, (1, 0, 3, 2)); limbs_(s, go); carried(s, go)
        def soft(b, pts, W, *a, **k):          # his spine and the spikes of him stay behind with the skeleton
            w = np.atleast_1d(np.array(W, float))
            if b in ("mass", "chest") and len(pts) <= 4 and w[-1] < .35 and w[0] > 3 and len(w) == 3: return
            return go(b, pts, W, *a, **k)
        s.hump(soft, None, None)
        for k in range(15):                                                                       # where his skin was spread: the ropes that have nothing to do yet. They stand up and taste
            x = (k - 7) / 7; a = x * 1.75; L = (30, 44, 36, 58, 40, 62, 50, 74, 47, 60, 38, 55, 42, 34, 28)[k]; o = V(math.sin(a), math.cos(a) * .95, .22); p = V(math.sin(a) * 15, 80 + 12 * math.cos(a), 21 + 3 * (k % 2)); c = V(math.cos(a), -math.sin(a), .5) * (1 if k % 2 else -1); Q = [p, p + o * L * .3 + c * 1.5, p + o * L * .58 + c * (4 + k % 3), p + o * L * .82 + c * (2 + 3 * (k % 2)) + V(0, 0, 3), p + o * L - c * 4 + V(0, -2, 8)]
            w = (6.0, 4.6, 5.4)[k % 3]; tentacle(go, ["mass"] * 4, Q, np.array((w, w * .86, w * .66, w * .42, .15)), ("crawler", "gut", "deep", "rot", "flesh")[k % 5], (0, .1, 1), 6, .05, 4.2)
HIS = ("hips", "spine", "chest", "neck", "clav", "upper", "fore", "hand", "f0", "f1", "f2", "f3", "ta", "tb", "tc", "thigh", "shin", "meta", "foot", "heel", "rib")
class Bones(King):
    """what the first tower leaves lying when it falls: his skeleton, without a head"""
    def __init__(s, paint=True): s.unseen = "bones"; super().__init__(paint, 2)
    def flesh(s): super().flesh(); s.B.quads = [q for q in s.B.quads if q.bone.startswith(HIS)]; s.webs = []
class Laid:
    """a pose, laid on its back"""
    def __init__(s, P, M): s.P, s.M, s.miss = P, M, {}
    def bones(s):
        G = rz(9) @ rx(83); B = {n: (G @ R, G @ t) for n, (R, t) in s.P.bones().items()}; low = min(float((B[q.bone][0] @ q.o + B[q.bone][1])[1]) for q in s.M.B.quads); d = V(0, 3.5 - np.percentile([float((B[q.bone][0] @ q.o + B[q.bone][1])[1]) for q in s.M.B.quads], 12), -62); return {n: (R, t + d) for n, (R, t) in B.items()}
def lying(M):
    import moves2; P = moves2.MOVES2["idle"](M)[0][0]; L = Laid(P, M); return [L] * 30, dict(loop=True, travel=np.zeros(30))
LYING = dict(idle=lying)
if __name__ == "__main__":
    from PIL import Image; from moves import sand_, moves_of; G = sand_(); R = []
    for C, ph in ((Strung2, 2), (Strung3, 3)):
        M = C(); print(C.__name__, "faces", len(M.B.quads), "bones", len(M.S.b)); T = moves_of(ph)["idle"](M)[0][0].bones(); c = (0, 52, 0) if ph == 2 else (0, 62, 0); k = 5.4 if ph == 2 else 3.6; R.append(np.concatenate([scene(M.B.quads, T, y, 8, k, 620, 640, c, G, 2, (30, 32, 40), (), (130, 70)) for y in (165, 120, 20)], 1))
    Image.fromarray(np.concatenate(R, 0)).save("/tmp/strung.png")
