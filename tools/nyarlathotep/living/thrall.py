"""Nyarlathotep, third body: the arms of his back have carried him so long that they have grown together behind him, and now they walk. He hangs from the front of them like the figure on the bow of a ship, his toes draw lines in the sand, and his arms still want you.
Above him the worm, thicker, wears his head with both eyes burning.
    M = Thrall(); thrall(M, **what) -> Pose; finish3(M, poses, loop)      python3 thrall.py [out.png]"""
from king import *
sys.path.insert(0, str(HERE))
LEGA = (-58, 66, -101, 112, -149, 163); GROW = (1.0, .90, 1.10, .96, 1.02, 1.12); BEND = (.62, -.48, -.60, .70, .52, -.62); FAT = (.92, .80, 1.10, .88, 1.0, 1.06); LEN = (25, 24.5, 24, 23, 22, 20, 19); MASS = V(0, 76, 13)
out_ = lambda g: V(math.sin(math.radians(g)), 0, -math.cos(math.radians(g)))
def arch(p, q, out, grow=1.0, side=0.0):
    """seven bones from the hump at p to the ground at q, like a root and not like a leg: out, down, and then away over the ground, never with a knee. What is left of its length goes into its bends. The last two bones lie on the sand and curl; when q is in the air they hang"""
    L = np.array(LEN, float) * grow; p, q = np.asarray(p, float), np.asarray(q, float); up = V(0, 1, 0); sd = np.cross(out, up); T = np.linspace(0, 1, 160)[:, None]; need = L[:5].sum(); g = float(np.clip((q[1] - 3) / 14, 0, 1)); g = g * g * (3 - 2 * g); hi = float(np.clip((q[1] - 26) / 40, 0, 1)); hi = hi * hi * (3 - 2 * hi)                       # hi: lifted for a blow. Then it rises in one S and its end curls up and back, as no leg does
    def bow(h): c1 = p + out * h * (.75 + .1 * g) + up * h * (.42 + .5 * g) + sd * side * h * .9; c2 = q - out * (max(h * .62, 30) * (1 - g) - h * .28 * g) + up * (max(h * .10, 5) * (1 - g) + h * .85 * g) * (1 - 1.35 * hi) + out * h * .30 * hi - sd * side * h * 1.2; return (1 - T) ** 3 * p + 3 * (1 - T) ** 2 * T * c1 + 3 * (1 - T) * T ** 2 * c2 + T ** 3 * q
    def march(C):
        X = [C[0]]; k = 0
        for n_, l in enumerate(L[:5]):
            d = np.linalg.norm(C[k:] - X[-1], axis=1); j = np.nonzero(d >= l)[0]
            if not len(j): return X, l - d[-1] + sum(L[n_ + 1:5])
            j = k + j[0]; d1 = d[j - k]; d0 = d[j - k - 1] if j > k else 0; a = (l - d0) / max(1e-6, d1 - d0); X.append(C[j - 1] + (C[j] - C[j - 1]) * a); k = j
        return X, -float(np.linalg.norm(C[-1] - X[-1]))
    far = np.linalg.norm(q - p)
    if far > need * .99: X = [p + unit(q - p) * s for s in np.concatenate(([0], np.cumsum(L[:5])))]; miss = far - need
    else:
        a, b = 0.0, 260.0
        for _ in range(26): m = (a + b) / 2; over = march(bow(m))[1]; a, b = (m, b) if over > 0 else (a, m)
        X, _ = march(bow(b)); X = X + [q] * (6 - len(X)); miss = 0.0
    X = np.array(X[:6]); d = unit(X[-1] - X[-2]); a = math.copysign(1, side or 1); f1, f2 = unit(out + sd * a * .45), unit(out * .7 + sd * a * 1.1 + up * .10); e1 = unit((d + (up * .55 - out * .15) * hi) * g + f1 * (1 - g)); e2 = unit((d * .8 + out * .5 * (1 - 2.4 * hi) + up * (.35 + .75 * hi) + sd * a * .5 * hi) * g + f2 * (1 - g)); Y = [X[-1]]
    for e_, l_, lo in ((e1, L[5], 2.6), (e2, L[6], 1.2)):                                         # the end never goes into the floor: it slides out over it
        y = Y[-1][1] + e_[1] * l_; fl_ = min(lo * grow, Y[-1][1])
        if y < fl_: s_ = (fl_ - Y[-1][1]) / l_; h_ = unit(e_ * (1, 0, 1) + out * .35); e_ = h_ * math.sqrt(max(0, 1 - s_ * s_)) + up * s_
        Y.append(Y[-1] + e_ * l_)
    return np.vstack((X, Y[1], Y[2])), miss
class Thrall(King):
    NECK = ((0, 86, 15), (0, 99, 10), (0, 108.5, 0), (0, 112, -13), (0, 109, -26), (0, 102, -37), (0, 97, -47), (0, 96, -56))
    def __init__(s, paint=True): super().__init__(paint, 3)
    def more(s):
        a = s.S.add; a("mass", "chest", MASS, MASS + V(0, 16, 0)); s.legs = []
        for k, g in enumerate(LEGA): d = out_(g); P, _ = arch(MASS + V(0, (4, 7, -1, 2, -4, 0)[k], 3) + d * 10, V(0, 2, 14) + d * (62, 58, 70, 60, 66, 70)[k], d, GROW[k], BEND[k]); s.legs.append(([a(f"l{k}{j}", f"l{k}{j-1}" if j else "mass", P[j], P[j + 1], (0, 1, 0)) for j in range(7)], P, d))
    def hump(s, go, bn, gb):
        """what holds him: not a back but a knot. Ropes over ropes, and in the folds the places where the worms come out and go home"""
        B = s.B; hot = lambda P: np.maximum(heat(P), .42 * np.clip(1 - np.linalg.norm((P - V(0, 74, 30)) * (.8, .7, 1), axis=-1) / 26, 0, 1)); fl = lambda t=.38, per=2.6: hosepaint(t, per, None, hot, 2.7); red = veinpaint(.30); vb = biopaint(.50)
        go("mass", [V(0, 48, 13), V(0, 56, 19), V(0, 68, 23), V(0, 82, 21), V(0, 92, 14), V(0, 97, 8)], [8, 24, 34, 37, 27, 15], fl(.36), [7, 19, 25, 28, 24, 15], 10, (0, 0, -1), (.5, .3))
        for k in range(7):                                                                        # it is made of ropes: they run up the hump, each its own way
            x = (k - 3) / 3; Q = [V(x * 9, 47 + 2 * abs(k - 3), 16 + 2 * (1 - x * x)), V(x * 17 + 2 * math.sin(k * 2), 62, 30 - 9 * x * x), V(x * 19 - 2 * math.sin(k * 3), 79, 33.5 - 12 * x * x), V(x * 12, 94, 24 - 6 * x * x), V(x * 5, 100, 11)]; go("mass", Q, [3, 7.5, 8.4, 7, 4], fl(.40 if k % 2 else .33, 1.8), [3, 6, 6.6, 6, 4], 7, (0, 0, 1), smooth=6, solid=False)
        for k, y in enumerate(range(56, 98, 6)): z = 33.5 - ((y - 74) / 13) ** 2 * 1.6; h = (6, 9, 13, 10, 15, 9, 6)[k]; lean = 2.4 * math.sin(k * 2.2); go("mass", [V(lean * .3, y, z - 2), V(lean, y + 2, z + h * .5), V(lean * 1.7, y + h * .35, z + h)], [3.8, 2.4, .2], vb, [5.4, 3.0, .3], 5, (0, 1, 0), solid=False)                  # his own backbone has been pulled out through it
        for x, y, z, r in ((-13.5, 72, 28.5, 4.6), (12, 84, 26.5, 4.0), (14.5, 62, 27, 3.6), (-10.5, 89, 22, 3.2)):      # the nests
            n = unit(V(x * .055, .10, 1)); u_ = unit(np.cross(V(0, 1, 0), n)); v_ = np.cross(n, u_); c = V(x, y, z) + n * 3.0; A = np.linspace(0, 2 * math.pi, 8); go("mass", [c + (u_ * math.sin(t) * .8 + v_ * math.cos(t) * 1.25) * r + n * .6 * math.sin(3 * t) for t in A], 2.6, veinpaint(.44), 2.8, 5, n, solid=False); X, Y = u_ * r * .95, v_ * r * 1.4
            B.face("mass", (c - X - Y, c + X - Y, c + X + Y, c - X + Y), c - n, mat(lambda q: put(ramp(FIRE, .50 - .52 * np.hypot(q.u * 2 - 1, q.v * 2 - 1)), np.hypot(q.u * 2 - 1, q.v * 2 - 1) > 1.05, NOT), 5, True), lambda u, v, n=n: NS(N=np.broadcast_to(n, u.shape + (3,)).copy(), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), 5)
        # it holds him: over the shoulders, round the waist, by the hips. Fingers that have no bones
        for e in (-1, 1):
            go("chest", [V(e * 13, 90, 13), V(e * 11.5, 85, 3), V(e * 9.4, 79, -5.5), V(e * 5.6, 71, -10.6), V(e * 1.0, 64 - e, -11.6), V(-e * 6, 59.5 - e, -9.6), V(-e * 12.5, 58, -2)], [9, 7.4, 6.0, 5.0, 4.2, 3.0, .5], fl(.40, 1.6), None, 7, (0, .3, -1), smooth=9, solid=False)
            go("spine1", [V(e * 13, 62, 16), V(e * 14.5, 58, 7), V(e * 11, 55 - e, -2.6), V(e * 3, 53.6 - e, -6.0), V(-e * 5, 54.6 - e, -5.2), V(-e * 9.6, 57, -1)], [7, 5.8, 4.8, 4.2, 3.0, .4], fl(.36, 1.5), None, 6, (0, .3, -1), smooth=8, solid=False)
            go("hips", [V(e * 8, 54, 13), V(e * 13.6, 51, 7), V(e * 13.4, 46.6, -.6), V(e * 9, 42.6, -4.6), V(e * 5.6, 38, -3.4), V(e * 7.6, 33, 1.6)], [6, 5.2, 4.4, 3.6, 2.6, .3], fl(.38, 1.4), None, 6, (e, 0, -.4), smooth=7, solid=False)
        for k in range(8):                                                                        # and below it what has found nothing to hold yet
            x = (k - 3.5) / 3.5; L = (16, 27, 20, 33, 25, 30, 18, 22)[k]; p = V(x * 15, 58 - 3 * (1 - abs(x)), 21 - 6 * x * x + 3 * (k % 2)); w = 4.6 - 1.2 * (k % 3) * .6; go("mass", [p, p + V(x * 3, -L * .4, 2.6), p + V(x * 2 + math.sin(k * 2.7) * 2.4, -L * .75, 1.0), p + V(x * 4 + math.sin(k * 2.7) * 4, -L, 5)], [w, w * .8, w * .5, .15], fl(.36, 1.3), None, 5, (0, 0, 1), solid=False)
        for (x, y, z), d, L in (((17, 90, 10), (.75, .7, -.05), 13), ((-15, 94, 12), (-.55, .85, .1), 16), ((-19, 82, 19), (-.9, .35, .3), 11), ((7, 98, 17), (.3, .8, .55), 10)): p, d = V(x, y, z), unit(V(*d)); go("mass", [p - d * 3, p + d * L * .45, p + d * L], [3.6, 2.8, .2], leafpaint(), [1.6, 1.3, .2], 4, (0, 0, -1), solid=False)      # splinters of the sun, sunk into it
        for k, (row, P, d) in enumerate(s.legs):
            W = np.array((21, 17, 13.4, 10.6, 8.2, 6.0, 3.8, .2)) * FAT[k]; sd = np.cross(d, V(0, 1, 0))
            for j, b in enumerate(row):
                u = P[j + 1] - P[j]; f = unit(np.cross(sd, u)); f = f if f[1] > 0 or j > 3 else -f; f = -f if f[1] < 0 else f; go(b, [P[j] - u * .12, P[j] + u * .5 + f * .4, P[j + 1] + u * (.09 if j < 6 else 0)], [W[j], (W[j] + W[j + 1]) / 2 + .3, W[j + 1]], fl(.39 if k % 2 else .35, 2.2 if j < 3 else 1.6), None, 9 if j < 3 else 7 if j < 5 else 6, f, (.5 if j else 0, 0), s0=j * 23., solid=False)
                if j < 3: a_ = unit(f + sd * (.7, -.7, .5)[j]); go(b, [P[j] + a_ * W[j] * .40 - u * .05, P[j] + u * .5 + a_ * (W[j] + W[j + 1]) * .25, P[j + 1] + a_ * W[j + 1] * .40], np.array((2.4, 5.2, 2.0)) * W[j] / 15, red, None, 5, a_, solid=False)                          # a red cord where it carries him
        for i, j in ((0, 1), (0, 2), (1, 3), (2, 4), (3, 5), (4, 5)): A, C = s.legs[i][1], s.legs[j][1]; lo = V(0, -9, 0); B.sheet("mass", (A[0] * .75 + A[1] * .25 + lo * .4, C[0] * .75 + C[1] * .25 + lo * .4, C[0] + lo * 1.4, A[0] + lo * 1.4), webpaint(.52), 4.0, (0, 1, .1))
REST = dict(chest=V(0, 74, 2), pitch=17.0, yaw=0.0, roll=4.0, bow=(3, 7, 5), sway=0.0, hang=(0.0, 0.0), armR=V(-25, 50, -33), armL=V(19, 40, -30), poleR=V(-1, .3, .5), poleL=V(1, .3, .5), curlR=-12.0, curlL=4.0, handR=(-34, 0, 0), handL=(-14, 0, 0), cage=16.0, bite=(-9, 97, -56), npole=(.25, 1, .1), face=(14, 6, 10), jaw=14.0,
            mass=(0, 0, 0), side=0.0, drag=1.0, **{f"l{k}": tuple(V(0, 3.4, 8) + out_(g) * r_) for k, (g, r_) in enumerate(zip(LEGA, (70, 62, 80, 68, 74, 80)))})
def thrall(M, **k):
    """chest: where the breastbone root of him is held; bow: how the three parts of his back hang under it; sway, hang: his hips swing (about z; forward, sideways). l0..l5: where each arm it walks on stands"""
    q = {**REST, **k}; S = M.S; P = Pose(S); C = ry(q["yaw"]) @ rx(-q["pitch"]) @ rz(q["roll"]); b = q["bow"]; Rs = [C]; [Rs.insert(0, Rs[0] @ (rx(a) @ rz(q["sway"] / 3)).T) for a in (-b[2], -b[1], -b[0])]                   # from the chest down
    P.root("hips", Rs[0], V(0, 0, 0)); [P.world(n, R) for n, R in zip(("spine1", "spine2", "chest"), Rs[1:])]; P.root("hips", Rs[0], np.asarray(q["chest"], float) - P.H["chest"]); [P.world(n, R) for n, R in zip(("spine1", "spine2", "chest"), Rs[1:])]
    P.turn("neck", rz(10) @ rx(-20)); P.turn("mass", ry(q["mass"][1]) @ rx(-q["mass"][0]) @ rz(q["mass"][2])); P.turn("sun")
    for e, n in ((-1, "R"), (1, "L")):
        P.turn("clav" + n, rz(q.get("shrug" + n, 0) * e) @ ry(q.get("push" + n, 0) * e)); P.limb(("upper" + n, "fore" + n), q["arm" + n], q["pole" + n]); h = q["hand" + n]; P.world("hand" + n, P.R["fore" + n] @ rx(-h[0]) @ rz(-e * h[2]) @ ry(-e * h[1])); F = M.fing[n][0]; ax = np.cross(M.fing[n][2], -M.fing[n][3]); [P.turn(m, spin(ax, q["curl" + n] * (1, .9, .6)[j] + (3, -2, 1, 5)[i] * (j == 0))) for i, row in enumerate(F) for j, m in enumerate(row)]
    f = q["face"]; P.look = ry(f[1]) @ rx(-f[0]) @ rz(f[2]); P.jaw, P.cage, P.bite, P.npole, P.side = float(q["jaw"]), float(q["cage"]), q["bite"], q["npole"], float(q["side"]); P.feet = [np.asarray(q[f"l{i}"], float) for i in range(6)]; P.q = q; return P
def finish3(M, poses, loop=False, dt=1 / 30, back=None):
    """his legs hang and are dragged (a weight on a rope, with the floor under it); the arms it walks on; the neck. back: how far the ground has moved (units), so that the toes feel it"""
    S = M.S; n = len(poses); back = np.zeros(n) if back is None else np.asarray(back, float); step = (back[1] - back[0]) if loop else 0; order = list(range(n)) * (3 if loop else 1); X = {}; Vv = {}; got = {}
    for c, i in enumerate([0] * 30 + order):
        P = poses[i]; go_ = 0 if c < 30 else step if loop else (back[i] - back[i - 1] if i else 0)
        for e, m in ((-1, "R"), (1, "L")):
            h = P.at("hips", V(*M.LEG[e][0])); w = h + P.R["hips"] @ V(e * 4, -28, 27) + V(P.q["hang"][1], 0, -P.q["hang"][0]); w[1] = max(h[1] - 37, w[1]); x = X.get(m, w); v = Vv.get(m, V(0, 0, 0)); v = v * .82 + (w - x) * .085; x = x + v
            if x[1] < 12.5: x[1] = 12.5; v[1] = 0; v[2] += .30 * max(0, go_) * P.q["drag"]; v[[0, 2]] *= .86
            d = x - h; L = np.linalg.norm(d); x = h + d * min(1, 39.5 / L); X[m], Vv[m] = x, v
            if c >= 30 + len(order) - n: got[i, m] = x.copy()
    for i, P in enumerate(poses):
        t = i / max(1, n) if loop else i * dt / 3.2; T2 = 2 * math.pi * t; many = 2 if n > 100 or not loop else 1
        for e, m in ((-1, "R"), (1, "L")):
            x = got[i, m]; Y = ry(P.q["yaw"] * .5 - e * 7); air = float(np.clip((x[1] - 12.5) / 14, 0, 1)); P.limb(("thigh" + m, "shin" + m), x + V(0, 6.5, 2), Y @ V(e * .3, .2, -1)); P.aim("meta" + m, Y @ V(0, -1, -.15 + .1 * air), Y @ V(0, 0, -1)); P.world("foot" + m, Y @ rx(-74 + 14 * air)); P.miss.pop("shin" + m, 0); post = S["heel" + m]["F"][:, 2]; P.aim("heel" + m, P.at("meta" + m, M.heel[m]) - P.seat("heel" + m), P.R["shin" + m] @ post)
        for k, (row, R0, d0) in enumerate(M.legs):
            p = P.seat(row[0]); o = P.feet[k].copy(); o[1] = max(o[1], 3.2); g = V(o[0] - p[0], 0, o[2] - p[2]); g = unit(unit(g) * .75 + (P.R["mass"] @ d0) * (1, 0, 1) * .5); high = o[1] > 10; Q, miss = arch(p, o + high * V(1.8 * math.sin(T2 * many + k), 1.4 * math.cos(T2 * many + 2 * k), 0), g, GROW[k], BEND[k] + P.side + .07 * math.sin(T2 + 1.1 * k)); P.miss[row[-1]] = max(0., float(miss)); s0, s1 = np.cross(d0, V(0, 1, 0)), np.cross(g, V(0, 1, 0))
            for j, b in enumerate(row): a, c = R0[j + 1] - R0[j], Q[j + 1] - Q[j]; P.H[b] = Q[j].copy(); P.R[b] = frame(c, np.cross(s1, c)) @ frame(a, np.cross(s0, a)).T
        for a, (row, _) in enumerate(M.tend):
            for j, b in enumerate(row): ph = 2 * math.pi * (t * (1 + a % 2) + .31 * a - .13 * j); P.turn(b, rx((4 + 5 * j) * math.sin(ph)) @ rz((3 + 4.5 * j) * math.cos(ph + a)))
        o_ = P.cage + 3.5 * max(0, math.sin(T2 * many)); P.turn("ribR", ry(o_)); P.turn("ribL", ry(-o_)); [P.turn(b) for b in M.maws]
        P.chain(M.maws, V(*P.bite) + V(2.6 * math.sin(T2), 1.4 * math.sin(2 * T2 + .6), 1.6 * math.cos(T2)), V(*P.npole), .9); P.world("skull", P.look @ rz(3 * math.sin(T2 + 1))); P.turn("jaw", rx(-P.jaw))
    return poses
if __name__ == "__main__":
    from PIL import Image; from moves import sand_
    M = Thrall(); G = sand_(); print("faces", len(M.B.quads), "bones", len(M.S.b), "texels", M.B.texels()); P = finish3(M, [thrall(M)])[0]; print({k: round(float(v), 1) for k, v in P.miss.items() if v > .8}); T = P.bones(); S = lambda y, p, sc, at, W, H: scene(M.B.quads, T, y, p, sc, W, H, at, G if p > 0 else None, 2, (30, 32, 40), (), (130, 70)); o = sys.argv[1] if len(sys.argv) > 1 else "/tmp/thrall.png"
    Image.fromarray(np.concatenate([np.concatenate([S(y, p, 5, (0, 62, 0), 900, 800) for y, p in r], 1) for r in (((172, 4), (128, 7)), ((90, 4), (30, 10)))], 0)).save(o); h = P.at("chest", V(0, 64, -6)); Image.fromarray(np.concatenate([S(y, p, 12, h, 700, 760) for y, p in ((176, 2), (140, 5), (222, -6))], 1)).save(o.replace(".png", "_chest.png"))
