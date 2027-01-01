"""Ares under steel, step 1: the whole machine (T62), after his third sketch of 2027-01-01. Same bones as naked.py, another model. A smooth spearhead with one short jagged line for a mouth, and inside it the real head;
a riveted sleeve over each arm; plates that lie over one another to the tail. Martian: dark steel, copper in the seams, red dust where dust would lie."""
from naked import *
MARS = hx("1c0a07", "4a1c10", "7c3520", "a9563a", "cc8562"); GUN = hx("060709", "111419", "20252c", "343b43", "545d65", "8b959b", "d3dadb"); COPPER = hx("160804", "431d0f", "7e3d20", "b9683a", "e2a06c", "f8d8b0")
def plate(tone=.40, rim=(0, 1), rivets=(), res=3.6, per=4.6):
    """smooth and heavy: broad light, few scars. rim: a copper lip at the start, the end; rivets: rows at these places along it"""
    def f(q):
        P = q.P; big, mid = fb(P, 12, 501, 2) - .5, fb(P, 3.4, 503, 3) - .5; c = ramp(GUN, tone + .30 * big + .12 * mid + .10 * q.N[..., 1]); h = .10 * mid; dust = sm(q.N[..., 1] * .55 + 1.5 * (fb(P, 7, 505, 4) - .5), .22, .75); c = mix(c, ramp(MARS, .48 + .8 * mid), dust * .55); low = sm(P[..., 1], 14, 2) * sm(fb(P, 4, 507, 3), .35, .6); c = mix(c, ramp(MARS, .36 + .7 * mid), low * .5)
        scr = sm(vein(P * (1, .5, .25), 3.4, 509), .012, .002) * sm(fb(P, 6, 511, 2), .54, .62); c = mix(c, (176, 186, 188), scr * .22); h = h - .05 * scr; a = q.v * q.L; b = (1 - q.v) * q.L; w = 1.15 * (1 - .7 * dust)
        for on, d in ((rim[0], a), (rim[1], b)):
            if on: k = sm(d, 1.05, .8); g = sm(np.abs(d - 1.25), .28, 0); c = mix(c, ramp(COPPER, .56 + .6 * mid), k * .9); c = c * (1 - .8 * g[..., None]); h = h + .4 * k - .3 * g
        for r in rivets: x = (np.mod(q.th * q.W / 2 / per + .5, 1) - .5) * per; y = a - r if r > 0 else b + r; d = np.hypot(x, y); k = sm(d, .85, .65); g = sm(np.abs(d - 1.0), .25, 0); c = mix(c, ramp(COPPER, .66 - .25 * d), k); c = c * (1 - .6 * g[..., None]); h = h + .6 * k * (1 - d * .6)
        return c, h, w
    return paint_(f, res, .35, .1)
# ---------------------------------------------------------------- the spearhead, in the measure of the head
TAB = ((-48, 1.2, .25, .4), (-43.5, .7, 1.7, 2.9), (-37, -.3, 3.4, 6.5), (-29.5, -1.3, 5.0, 9.8), (-20, -1.5, 6.8, 11.0), (-10, -.9, 8.4, 11.0), (0, -.5, 9.4, 11.8), (7, -.2, 9.0, 11.6), (12, 0, 8.4, 11.0)); LINE = ((-49, 1.4), (-45, .2), (-37.5, -4.6), (-33.5, -2.4), (-28, -6.0), (-22, -4.0), (-16, -5.2), (-9, -4.9), (3, -4.6), (13, -4.4))
tab = lambda z, i: np.interp(z, [t[0] for t in TAB], [t[i] for t in TAB]) + (1.6 if i == 1 else 0)
def hull(P, g=0.):
    z = P[..., 2]; W, H = tab(z, 2) + g, tab(z, 3) + g; y = P[..., 1] - tab(z, 1); x = np.abs(P[..., 0]); W, H = np.maximum(W, .1), np.maximum(H, .1); r = ((x / W) ** 2.0 + (np.abs(y) / H) ** 1.7) ** .54; return np.maximum((r - 1) * np.minimum(W, H) * .92, np.maximum(-48.2 - z, z - (11 if g == 0 else 30)))
def seam_(P): return P[..., 1] - 1.6 - np.interp(P[..., 2], [a for a, _ in LINE], [b for _, b in LINE])
def shell(up):
    """the lower lip goes up behind the upper one: shut is shut"""
    def f(P): d = np.maximum(hull(P), -hull(P, -1.15)) if up else np.maximum(hull(P, -.35), -hull(P, -1.6)); k = (.10 - seam_(P)) if up else (seam_(P) - 1.9); d = np.maximum(d, k * .75); return d if up else np.maximum(d, -40.2 - P[..., 2] + .30 * (P[..., 1] + 4.4))
    return f
def steel_look(nm, P, N, e, o):
    big, mid = fb(P, 10, 521, 2) - .5, fb(P, 2.8, 523, 3) - .5; ins = sm(hull(P, -.6), .15, -.15); c = ramp(GUN, .42 + .26 * big + .10 * mid + .10 * N[..., 1] + .16 * e); dust = sm(N[..., 1] * .55 + 1.5 * (fb(P, 6, 525, 4) - .5), .26, .78) * (1 - ins); c = mix(c, ramp(MARS, .48 + .8 * mid), dust * .5); h = .08 * mid; w = 1.2 * (1 - .7 * dust)
    y = P[..., 1] - tab(P[..., 2], 1); z = P[..., 2]
    for a in (-3.0, 1.0, 5.0): g = sm(np.abs(z - a - .16 * y ** 2 / 4 + .5), .30, .10) * sm(np.abs(y + 1.0), 6.6, 6.0) * (1 - ins); c = c * (1 - .85 * g[..., None]); c = mix(c, ramp(COPPER, .55 + .6 * mid), sm(np.abs(z - a - .16 * y ** 2 / 4 - .15), .30, .12) * sm(np.abs(y + 1.0), 6.6, 6.0) * (1 - ins) * .8); h = h - .4 * g      # three slits like gills: he breathes in there
    s = np.abs(seam_(P)); lip = sm(s, .95, .6) * (1 - ins); c = mix(c, ramp(COPPER, .60 + .7 * mid), lip * .92); c = c * (1 - .75 * (sm(np.abs(s - 1.1), .25, 0) * (1 - ins))[..., None]); k = sm(np.abs(z - 9.6), .9, .6); c = mix(c, ramp(COPPER, .52 + .6 * mid), k * .9)
    scr = sm(vein(P * (1, .7, .2), 3.0, 527), .012, .002) * sm(fb(P, 5, 529, 2), .54, .62); c = mix(c, (150, 160, 164), scr * .22); c = mix(c, ramp(LIVID, .20 + .5 * mid), ins * .75); return c, h, w * (1 - ins)
def band(B, bone, z0, z1, k0, k1, sides=14, riv=True):
    """one plate round the trunk; its hind edge stands off and lies over the next one"""
    T, W, D = TRUNK; Z = np.array([p[2] for p in T], float)[::-1]; at = lambda z: (V(0, np.interp(z, Z, [p[1] for p in T][::-1]) + .6, z), np.interp(z, Z, W[::-1]), np.interp(z, Z, D[::-1])); zs = [z0, (z0 + z1) / 2, z1 - .6, z1, z1 - 1.6]; ks = [k0, (k0 + k1) / 2 + .015, k1, k1 - .02, k0 - .06]; R = [at(z) for z in zs]
    B.loft(bone, [r[0] for r in R[:4]], [r[1] * k for r, k in zip(R, ks)][:4], plate(.40, (0, 1), (-3.0,) if riv else ()), [r[2] * k for r, k in zip(R, ks)][:4], sides=sides, F=(0, -1, 0), form=trunkform, turn=0); B.loft(bone, [R[3][0], R[4][0]], [R[3][1] * ks[3], R[4][1] * ks[4]], plate(.12, (0, 0)), [R[3][2] * ks[3], R[4][2] * ks[4]], sides=sides, F=(0, -1, 0), turn=0, form=trunkform)
def dressed(heads=12, helm=(330, 310)):
    S = skeleton(); B = Body(lo=(-52, -6, -110), hi=(52, 76, 84), step=.8); T, W, D = TRUNK; dark = leather(.24, 4, 1.)
    B.loft(lambda i, n: "pelvis" if i < 2 else "belly" if i < 4 else "chest", T, [w * .96 for w in W], dark, [d * .96 for d in D], sides=8, F=(0, -1, 0), dome=(.4, 0), smooth=8)                                   # what is under the plates: only seen through the gaps
    for bone, z0, z1, a, b in (("chest", -27, -10, 1.04, 1.16), ("chest", -13, 3, 1.04, 1.17), ("belly", 0, 15, 1.04, 1.17), ("belly", 12, 27, 1.04, 1.18), ("pelvis", 24, 41, 1.05, 1.22)): band(B, bone, z0, z1, a, b)
    nw = [(14.5, 21), (12.4, 16.5), (10.4, 13.6), (9.6, 12)]
    for i in range(3): d = NECK[i + 1] - NECK[i]; B.loft(f"neck{i+1}", [NECK[i] - d * .3, NECK[i] + d * .5, NECK[i + 1]], [nw[i][0] * .98, nw[i][0] * .95, nw[i + 1][0]], dark, [nw[i][1] * .98, nw[i][1] * .95, nw[i + 1][1]], sides=8, F=(0, -1, -.2)); B.loft(f"neck{i+1}", [NECK[i] + d * .9, NECK[i] + d * .1, NECK[i] - d * .25], [nw[i][0] * 1.10, nw[i][0] * 1.18, nw[i][0] * 1.26], plate(.36, (0, 1)), [nw[i][1] * 1.10, nw[i][1] * 1.16, nw[i][1] * 1.22], sides=10, F=(0, -1, -.2))
    tw = [(11, 14), (8.4, 10), (5.8, 6.8), (3.6, 4.2), (.6, .7)]
    for i in range(4): d = TAIL[i + 1] - TAIL[i]; k = 1.24; B.loft(f"tail{i+1}", [TAIL[i] - d * .15, TAIL[i] + d * .5, TAIL[i + 1] + d * (.16 if i < 3 else .2)], [tw[i][0] * 1.08, (tw[i][0] + tw[i + 1][0]) / 2 * 1.2, max(tw[i + 1][0] * 1.34, .3)], plate(.40, (0, i < 3)), [tw[i][1] * 1.08, (tw[i][1] + tw[i + 1][1]) / 2 * 1.2, max(tw[i + 1][1] * 1.34, .3)], sides=8, F=(0, -1, 0))
    head_(B, heads)
    for nm, up, n, lo, hi in (("mask", True, helm[0], (-10.5, -6.5, -49.5), (10.5, 14.5, 12.5)), ("maskjaw", False, helm[1], (-10.5, -13.5, -43), (10.5, 3.1, 12.5))): C = Clay([("steel", shell(up))]); Ve, F = C.mesh(lo, hi, .42, n, twin=True); C.dress(B, nm, Ve, F, HEAD_AT, TILT, HK, steel_look, 4.0, out=.7, far=2.0)
    def side(s, n):
        m = lambda p: V(p[0] * s, p[1], p[2]); L = lambda *p: [m(x) for x in p]; d = un(WRIST - ELBOW); w = WRIST; fr = (0, .3, -1)
        B.loft("scap_" + n, L((6.5, 52.5, -8), (11.0, 49.5, -11), (14.6, 42.5, -13.5), (15.6, 35.5, -13.0)), [11, 16, 17.5, 16.5], plate(.44, (0, 1), (-3.2,)), [17, 25, 27, 26], sides=11, F=(0, 0, -1), dome=(.6, 0))                                                                # shoulder: the tall riveted plate of his sketch
        B.loft("arm_" + n, L((12.5, 40, -14.0), (16.0, 34.6, -7.6), (19.6, 29.6, -.8), (21.4, 27.2, 2.6)), [15, 16, 14.4, 12.6], plate(.38, (0, 1)), [18, 18.6, 16, 13.8], sides=9, F=(0, 0, -1)); B.loft("arm_" + n, [m(ELBOW + V(-6.4, 0, 0)), m(ELBOW + V(7.0, 0, 0))], [11, 11], iron(.40), [11, 11], sides=8, F=(0, 0, -1), dome=(.2, .3))
        B.loft("fore_" + n, [m(ELBOW - d * 3.5), m(ELBOW + d * 4), m(ELBOW + d * 13), m(w - d * 3.2), m(w - d * 1.4)], [10, 15.6, 16.2, 14.0, 12.4], plate(.44, (1, 1), (4.0, -4.4)), [11, 17.0, 17.4, 15.0, 13.4], sides=10, F=(0, 0, -1), dome=(.6, 0)); iron_hand(B, n, s); cap_(B, n, s)
        u = un(STUB - STUB0); B.loft("stub_" + n, [m(STUB0 + u * 1), m(STUB - u * 3)], [7.4, 6.4], leather(.45, 1.9, 1., back=.4), [8.6, 7.4], sides=7, F=(0, 0, -1)); B.loft("chest", [m(STUB0 + u * 1.0), m(STUB0 + u * 4.2), m(STUB0 + u * 4.4)], [14.5, 11.4, 8.4], plate(.34, (0, 0)), [16.5, 13, 9.6], sides=8, F=(0, 0, -1))
        B.loft("thigh_" + n, L((6.8, 37.0, 35.5), (10, 31.5, 33), (12.6, 25.0, 28.4), (13.6, 21.0, 25.4)), [11, 14.5, 14.5, 12.4], plate(.42, (0, 1), (-3.0,)), [18, 21, 18.5, 15], sides=10, F=(0, 0, -1), dome=(.8, 0)); legs_(B, n, s); B.loft("shin_" + n, L((12.7, 18.4, 23.0), (12.4, 15.6, 27.2), (11.4, 11.8, 32)), [9.6, 9.8, 7.0], plate(.40, (0, 1)), [10.6, 11, 7.8], sides=8, F=(0, .7, -.7), dome=(.4, 0))
    mirror(side); return S, B
