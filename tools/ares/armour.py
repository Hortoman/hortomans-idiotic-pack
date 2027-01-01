"""Ares under steel, step 1: the whole machine (T62), after his third sketch of 2027-01-01. Same bones as naked.py, another model. A smooth spearhead with one short jagged line for a mouth, and inside it the real head;
a riveted sleeve over each arm; plates that lie over one another to the tail. Martian: dark steel, copper in the seams, red dust where dust would lie."""
from naked import *
MARS = hx("1c0a07", "4a1c10", "7c3520", "a9563a", "cc8562"); GUN = hx("060709", "111419", "20252c", "343b43", "545d65", "8b959b", "d3dadb"); COPPER = hx("160804", "431d0f", "7e3d20", "b9683a", "e2a06c", "f8d8b0")
def plate(tone=.40, rim=(0, 1), rivets=(), res=2.8, per=4.6):
    """smooth and heavy: broad light, few scars. rim: a copper lip at the start, the end; rivets: rows at these places along it"""
    def f(q):
        P = q.P; big, mid = fb(P, 12, 501, 2) - .5, fb(P, 3.4, 503, 3) - .5; c = ramp(GUN, tone + .30 * big + .12 * mid + .17 * np.exp(-((q.N[..., 1] - .1) / .45) ** 2) - .12 * sm(q.N[..., 1], .5, 1)); h = .10 * mid; dust = sm(q.N[..., 1] * .55 + 1.5 * (fb(P, 7, 505, 4) - .5), .22, .75); c = mix(c, ramp(MARS, .48 + .8 * mid), dust * .45); low = sm(P[..., 1], 14, 2) * sm(fb(P, 4, 507, 3), .35, .6); c = mix(c, ramp(MARS, .36 + .7 * mid), low * .5)
        scr = sm(vein(P * (1, .5, .25), 3.4, 509), .012, .002) * sm(fb(P, 6, 511, 2), .54, .62); c = mix(c, (176, 186, 188), scr * .22); h = h - .05 * scr; a = q.v * q.L; b = (1 - q.v) * q.L; w = 1.15 * (1 - .7 * dust)
        for on, d in ((rim[0], a), (rim[1], b)):
            if on: k = sm(d, 1.05, .8); g = sm(np.abs(d - 1.25), .28, 0); c = mix(c, ramp(COPPER, .56 + .6 * mid), k * .9); c = c * (1 - .8 * g[..., None]); h = h + .4 * k - .3 * g
        for r in rivets: x = (np.mod(q.th * q.W / 2 / per + .5, 1) - .5) * per; y = a - r if r > 0 else b + r; d = np.hypot(x, y); k = sm(d, .85, .65); g = sm(np.abs(d - 1.0), .25, 0); c = mix(c, ramp(COPPER, .66 - .25 * d), k); c = c * (1 - .6 * g[..., None]); h = h + .6 * k * (1 - d * .6)
        return c, h, w
    return paint_(f, res, .35, .1)
# ---------------------------------------------------------------- the steel head, in the measure of the head. Barracuda, not shark (his word, 2027-01-01, 01:22): slim, flat on top, one long straight mouth, the LOWER jaw longer than the upper, no gill slits
BACKPART = ((-20, 1.5, 5.8, 7.9), (-10, 2.3, 7.0, 8.7), (0, 2.5, 8.0, 9.2), (7, 2.3, 8.5, 9.6), (12, 2.1, 8.2, 9.4))
SHAPES = {                                                                                             # z, middle, half breadth, half height
    "a": dict(name="Barracuda", tab=((-54, 5.2, .3, .4), (-51, 4.0, 1.5, 1.9), (-46, 2.6, 2.7, 3.2), (-41, 2.1, 3.3, 4.2), (-35, 1.7, 4.0, 5.4), (-28, 1.4, 4.8, 6.7)) + BACKPART, lip=-42, line=((-42, 3.0), (-38.5, .8), (-36, 2.0), (-32.5, .2), (-29.5, .9), (-25, -.4), (-12, -1.1), (3, -1.7), (12, -2.0)), bands=5),
    "b": dict(name="Pike", tab=((-50, 2.0, 2.6, .5), (-48, 1.9, 5.6, 1.3), (-43, 1.6, 7.4, 2.2), (-36, 1.3, 7.3, 3.9), (-28, 1.1, 6.3, 6.3)) + BACKPART, lip=-45, line=((-45, 1.9), (-40, 1.2), (-37, .1), (-33, 1.0), (-28, -.3), (-12, -1.0), (3, -1.7), (12, -2.0)), bands=3),
    "c": dict(name="Needle", tab=((-68, 2.4, .25, .3), (-65, 2.2, .9, 1.1), (-54, 1.8, 1.7, 2.1), (-43, 1.4, 2.7, 3.6), (-32, 1.0, 4.3, 6.0)) + BACKPART, lip=-61, line=((-61, 2.3), (-56, 1.4), (-53, 2.0), (-48, 1.0), (-44, 1.5), (-38, .4), (-28, -.3), (-12, -1.0), (3, -1.7), (12, -2.0)), bands=8)}
NOW = [SHAPES["a"]]
def tab(z, i): return np.interp(z, [t[0] for t in NOW[0]["tab"]], [t[i] for t in NOW[0]["tab"]])
def seam_(P): return P[..., 1] - np.interp(P[..., 2], [a for a, _ in NOW[0]["line"]], [b for _, b in NOW[0]["line"]])
def steel_look(P, N, inside):
    """silver flank, dark back, pale belly, faint bars over the back as the fish has them; copper along the lip; one long curved edge where its gill cover would end"""
    big, mid = fb(P, 10, 521, 2) - .5, fb(P, 2.8, 523, 3) - .5
    if inside: return ramp(LIVID, .24 + .5 * mid), .2 * mid, .25 + 0 * mid
    y, z = P[..., 1] - tab(P[..., 2], 1), P[..., 2]; H = np.maximum(tab(z, 3), .4); r = y / H; c = ramp(GUN, .50 + .20 * big + .10 * mid + .16 * np.exp(-((r - .05) / .42) ** 2) - .20 * sm(r, .25, .95)); bar = sm(np.sin((z + 1.1 * np.abs(y)) * .78 + 2 * big), .15, .8) * sm(r, .12, .55); c = c * (1 - .28 * bar)[..., None]; dust = sm(N[..., 1] * .55 + 1.5 * (fb(P, 6, 525, 4) - .5), .34, .86); c = mix(c, ramp(MARS, .48 + .8 * mid), dust * .42); h = .06 * mid; w = 1.25 * (1 - .7 * dust)
    o = z - (1.5 - .055 * y ** 2); g = sm(np.abs(o), .34, .1); c = c * (1 - .8 * g[..., None]); k = sm(np.abs(o - .75), .5, .25); c = mix(c, ramp(COPPER, .55 + .6 * mid), k * .85); h = h - .4 * g + .25 * sm(o, 0, .3)
    s = np.abs(seam_(P)); on = z > NOW[0]["lip"] - .1; lip = sm(s, .72, .45) * on; c = mix(c, ramp(COPPER, .58 + .7 * mid), lip * .9); c = c * (1 - .7 * (sm(np.abs(s - .84), .2, 0) * on))[..., None]; k = sm(np.abs(z - 11.2), .8, .5); c = mix(c, ramp(COPPER, .52 + .6 * mid), k * .9); scr = sm(vein(P * (1, .7, .2), 3.0, 527), .012, .002) * sm(fb(P, 5, 529, 2), .54, .62); return mix(c, (150, 160, 164), scr * .2), h, w
def shell_(B, up, m=9):
    """one half of the head in rings; the lower lip goes up behind the upper one, so shut is shut"""
    s = NOW[0]; line, lip = s["line"], s["lip"]; zs = sorted({t[0] for t in s["tab"]} | {a for a, _ in line} | {-16., -6.}); zs = [z for z in zs if z >= lip] if up else [z for z in zs if z < lip] + [lip - .05] + [z for z in zs if z >= lip]; zs = [zs[0]] + [b for a, b in zip(zs, zs[1:]) if b - a > .9 or b in (lip, lip - .05)]; out = ([], [])
    for z in zs:
        c, W, H = (float(tab(z, i)) for i in (1, 2, 3)); y = float(np.interp(z, [a for a, _ in line], [b for _, b in line])) if z >= lip else c + H
        if not up: y = min(y + (1.5 if z >= lip else 0), c + H * .97)
        for q, k in zip(out, (0, 1)):
            th = (0 if up else .60) + k * min(1.1, .30 * H); w_, h_ = max(W - th, .08), max(H - th, .08); a0 = math.asin(float(np.clip((y - c) / h_, -.995, .995))); A = np.linspace(a0, math.pi - a0, m) if up else np.linspace(a0, -math.pi - a0, m); q.append([V(w_ * np.sign(math.cos(a)) * abs(math.cos(a)) ** .86, c + h_ * np.sign(math.sin(a)) * abs(math.sin(a)) ** .92, z) for a in A])
    O, I = np.array(out[0]), np.array(out[1]); bone = "mask" if up else "maskjaw"; orig = HEAD_AT(0, 0, 0); n = len(zs)
    def normals(R_): mid = np.stack((0 * R_[..., 0], tab(R_[..., 2], 1), R_[..., 2]), -1); N = nrm_(np.cross(np.gradient(R_, axis=0), np.gradient(R_, axis=1))); return np.where((((R_ - mid) * N).sum(-1) < 0)[..., None], -N, N)
    def lay(R_, flip, rim=None):
        N = normals(R_) if rim is None else None
        pt = paint_(lambda q: steel_look(((q.P - orig) @ TILT) / HK, q.N @ TILT, flip), 3.6 if not flip else 2.0, .2)
        for i in range(R_.shape[0] - 1):
            for k in range(R_.shape[1] - 1):
                K = [HEAD_AT(*R_[i, k]), HEAD_AT(*R_[i, k + 1]), HEAD_AT(*R_[i + 1, k + 1]), HEAD_AT(*R_[i + 1, k])]; M = [TILT @ x for x in (N[i, k], N[i, k + 1], N[i + 1, k + 1], N[i + 1, k])] if rim is None else [V(0, -1. if up else 1., 0)] * 4; M = [-x for x in M] if flip else M; C0 = sum(K) / 4 - sum(M) / 4 * 3
                def args(u, v, M=M): from types import SimpleNamespace as NS; a, b = u[..., None], v[..., None]; return NS(N=un((M[0] * (1 - a) + M[1] * a) * (1 - b) + (M[3] * (1 - a) + M[2] * a) * b), s=v, v=v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u)
                B.face(bone, K, C0, pt, args, 3.6 if not flip else 2.0, grow=.06)
    lay(O, False); lay(I[:, ::2] if m % 2 else I, True); [lay(np.stack((O[:, e], I[:, e]), 1), False, True) for e in (0, -1)]
    lay(np.stack((O[-1], I[-1]), 0), False) if 0 else None
def band(B, bone, z0, z1, k0, k1, sides=14, riv=True):
    """one plate round the trunk; its hind edge stands off and lies over the next one"""
    T, W, D = TRUNK; Z = np.array([p[2] for p in T], float)[::-1]; at = lambda z: (V(0, np.interp(z, Z, [p[1] for p in T][::-1]) + .6, z), np.interp(z, Z, W[::-1]), np.interp(z, Z, D[::-1])); zs = [z0, (z0 + z1) / 2, z1 - .6, z1, z1 - 1.6]; ks = [k0, (k0 + k1) / 2 + .015, k1, k1 - .02, k0 - .06]; R = [at(z) for z in zs]
    B.loft(bone, [r[0] for r in R[:4]], [r[1] * k for r, k in zip(R, ks)][:4], plate(.40, (0, 1), (-3.0,) if riv else ()), [r[2] * k for r, k in zip(R, ks)][:4], sides=sides, F=(0, -1, 0), form=trunkform, turn=0); B.loft(bone, [R[3][0], R[4][0]], [R[3][1] * ks[3], R[4][1] * ks[4]], plate(.12, (0, 0)), [R[3][2] * ks[3], R[4][2] * ks[4]], sides=sides, F=(0, -1, 0), turn=0, form=trunkform)
def fin(B, bone, p, q, c0, c1, thick=1.5):
    """a steel blade for a fin: from p to q, c0 long at the foot, c1 at the end, bent back"""
    p, q = V(*p), V(*q); m = p + (q - p) * .5 + V(0, 0, -.10 * np.linalg.norm(q - p)); d = q - p; f = un(V(0, 0, -1) - d * (V(0, 0, -1) @ d) / (d @ d)); B.loft(bone, [p, m, q], [thick, thick * .7, .2], plate(.50, (0, 0), res=2.6), [c0, (c0 + c1) * .54, c1], sides=4, F=f, turn=0)
def fins(B, shape):
    top = lambda z: onback(z) * 1.05
    if shape == "a": fin(B, "belly", (0, top(10) - 2, 10), (0, top(10) + 5.5, 22), 8, 1.2); fin(B, "pelvis", (0, top(36) - 2, 36), (0, top(36) + 5.5, 47), 8, 1.2); fin(B, "tail4", (0, 30.4, 70), (0, 47, 89), 9, 1.2); fin(B, "tail4", (0, 30.4, 70), (0, 15, 88), 9, 1.2)              # two fins far apart, a forked tail
    elif shape == "b": fin(B, "pelvis", (0, top(31) - 2, 31), (0, top(31) + 11, 42), 19, 9); fin(B, "tail4", (0, 30.4, 68), (0, 42, 82), 11, 7); fin(B, "tail4", (0, 30.4, 68), (0, 20, 81), 11, 7)                                                                                          # one broad fin, far back
    else: [fin(B, "chest" if z < 4 else "belly" if z < 21 else "pelvis", (0, top(z) - 1, z), (0, top(z) + 6.5 - .05 * z, z + 8), 6.5, .8, 1.1) for z in (9, 17, 25, 33)]; fin(B, "tail4", (0, 30.6, 72), (0, 41, 92), 5, .6, 1.1); fin(B, "tail4", (0, 30.6, 72), (0, 21, 91), 5, .6, 1.1)   # a comb of small ones
def dressed(shape="a", heads=12):
    """shape a, b, c: three heads, and three ways to lay the plates of the back: five even ones, three long smooth ones, eight narrow ones"""
    NOW[0] = SHAPES[shape]; S = skeleton(); B = Body(lo=(-52, -6, -140), hi=(52, 76, 84), step=.9); T, W, D = TRUNK; dark = leather(.24, 4, 1., res=2.4)
    B.loft(lambda i, n: "pelvis" if i < 2 else "belly" if i < 4 else "chest", T, [w * .96 for w in W], dark, [d * .96 for d in D], sides=8, F=(0, -1, 0), dome=(.4, 0), smooth=8)                                   # what is under the plates: only seen through the gaps
    n = NOW[0]["bands"]; E = np.linspace(-27, 38, n + 1)
    for i in range(n): m = (E[i] + E[i + 1]) / 2; band(B, "chest" if m < 3 else "belly" if m < 21 else "pelvis", E[i], E[i + 1] + 3, 1.04, 1.13 + .25 / n + (.04 if i == n - 1 else 0), riv=n < 8)
    fins(B, shape)
    nw = [(14.5, 21), (12.4, 16.5), (10.4, 13.6), (9.6, 12)]
    for i in range(3): d = NECK[i + 1] - NECK[i]; B.loft(f"neck{i+1}", [NECK[i] - d * .3, NECK[i] + d * .5, NECK[i + 1]], [nw[i][0] * .98, nw[i][0] * .95, nw[i + 1][0]], dark, [nw[i][1] * .98, nw[i][1] * .95, nw[i + 1][1]], sides=8, F=(0, -1, -.2)); B.loft(f"neck{i+1}", [NECK[i] + d * .9, NECK[i] + d * .1, NECK[i] - d * .25], [nw[i][0] * 1.10, nw[i][0] * 1.18, nw[i][0] * 1.26], plate(.36, (0, 1)), [nw[i][1] * 1.10, nw[i][1] * 1.16, nw[i][1] * 1.22], sides=10, F=(0, -1, -.2))
    tw = [(11, 14), (8.4, 10), (5.8, 6.8), (3.6, 4.2), (.6, .7)]
    for i in range(4): d = TAIL[i + 1] - TAIL[i]; k = 1.24; B.loft(f"tail{i+1}", [TAIL[i] - d * .15, TAIL[i] + d * .5, TAIL[i + 1] + d * (.16 if i < 3 else .2)], [tw[i][0] * 1.08, (tw[i][0] + tw[i + 1][0]) / 2 * 1.2, max(tw[i + 1][0] * 1.34, .3)], plate(.40, (0, i < 3)), [tw[i][1] * 1.08, (tw[i][1] + tw[i + 1][1]) / 2 * 1.2, max(tw[i + 1][1] * 1.34, .3)], sides=8, F=(0, -1, 0))
    head_(B, heads, False)
    shell_(B, True); shell_(B, False)
    def side(s, n):
        m = lambda p: V(p[0] * s, p[1], p[2]); L = lambda *p: [m(x) for x in p]; d = un(WRIST - ELBOW); w = WRIST; fr = (0, .3, -1)
        B.loft("scap_" + n, L((6.5, 52.5, -8), (11.0, 49.5, -11), (14.6, 42.5, -13.5), (15.6, 35.5, -13.0)), [11, 16, 17.5, 16.5], plate(.44, (0, 1), (-3.2,)), [17, 25, 27, 26], sides=11, F=(0, 0, -1), dome=(.6, 0))                                                                # shoulder: the tall riveted plate of his sketch
        B.loft("arm_" + n, L((12.5, 40, -14.0), (16.0, 34.6, -7.6), (19.6, 29.6, -.8), (21.4, 27.2, 2.6)), [15, 16, 14.4, 12.6], plate(.38, (0, 1)), [18, 18.6, 16, 13.8], sides=9, F=(0, 0, -1)); B.loft("arm_" + n, [m(ELBOW + V(-6.4, 0, 0)), m(ELBOW + V(7.0, 0, 0))], [11, 11], iron(.40), [11, 11], sides=8, F=(0, 0, -1), dome=(.2, .3))
        B.loft("fore_" + n, [m(ELBOW - d * 3.5), m(ELBOW + d * 4), m(ELBOW + d * 13), m(w - d * 3.2), m(w - d * 1.4)], [10, 15.6, 16.2, 14.0, 12.4], plate(.44, (1, 1), (4.0, -4.4)), [11, 17.0, 17.4, 15.0, 13.4], sides=10, F=(0, 0, -1), dome=(.6, 0)); iron_hand(B, n, s); cap_(B, n, s)
        u = un(STUB - STUB0); B.loft("stub_" + n, [m(STUB0 + u * 1), m(STUB - u * 3)], [7.4, 6.4], leather(.45, 1.9, 1., back=.4), [8.6, 7.4], sides=7, F=(0, 0, -1)); B.loft("chest", [m(STUB0 + u * 1.0), m(STUB0 + u * 4.2), m(STUB0 + u * 4.4)], [14.5, 11.4, 8.4], plate(.34, (0, 0)), [16.5, 13, 9.6], sides=8, F=(0, 0, -1))
        B.loft("thigh_" + n, L((6.8, 37.0, 35.5), (10, 31.5, 33), (12.6, 25.0, 28.4), (13.6, 21.0, 25.4)), [11, 14.5, 14.5, 12.4], plate(.42, (0, 1), (-3.0,)), [18, 21, 18.5, 15], sides=10, F=(0, 0, -1), dome=(.8, 0)); legs_(B, n, s); B.loft("shin_" + n, L((12.7, 18.4, 23.0), (12.4, 15.6, 27.2), (11.4, 11.8, 32)), [9.6, 9.8, 7.0], plate(.40, (0, 1)), [10.6, 11, 7.8], sides=8, F=(0, .7, -.7), dome=(.4, 0))
    mirror(side); return S, B
