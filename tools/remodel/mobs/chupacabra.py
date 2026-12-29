"""chupacabra: new body on the joints of today's chupacabra (T18, 2026-12-28). Guided by the two book pictures he sent; our own shapes, nothing traced, the pictures are not kept.
The one part everybody knows: the face, a smooth blue dome with two huge red eyes and a mouthful of fat curved fangs.
Then: tall bat wings, great hooked claws. And a row of red spines down head, back and tail."""
from paint import *
import numpy as np
OLD = "chupacabra"
LOOKS = {   # his three colours, all accepted 2026-12-27
    "a": dict(skin="2b8599", belly="6fb4b4", dark="14485c", memb="642e22", vein="2a140e", spine="9c2c18", claw="453a1a", pale="e4d27c", fang="d68c22", tongue="bc2430", torn=0),
    "b": dict(skin="27497a", belly="5576a0", dark="111f3c", memb="24202e", vein="0c0a10", spine="39578c", claw="1e1a20", pale="b8b4a4", fang="d8cea2", tongue="a41c2c", torn=0),
    "c": dict(skin="747875", belly="a49a8c", dark="3e3f40", memb="604440", vein="2c1a18", spine="642c22", claw="2c221c", pale="c8b488", fang="c49c52", tongue="94333a", torn=1),
}

def skin(R, lo=.12, hi=.78, ribs=False):
    """bare hide: blotches, creases across the limb, lighter on top. ribs: dark hollows between them"""
    def f(p, q, s):
        t = lo + (hi - lo) * q[1] + .2 * (noise(*p, 2.6) - .5) + .1 * (noise(*p, .7) - .5)
        a = q[s["ax"]] * s["size"][s["ax"]]; t = np.where(np.mod(a + 2.2 * noise(p[0], p[1] * 0, p[2], 3), 4.6) < .7, t - .13, t)
        t = np.where((q[1] > .93), t + .12, t)
        if ribs: t = np.where((np.mod(p[2] + p[1] * .55, 2.7) < .9) & (q[1] > .12) & (q[1] < .66), t - .24, t)
        return ramp(R, np.clip(t, 0, .99))
    return Mat(f, 2)

def wiry(K, lo=0.0, pale=False):
    """starved hide stretched over one part: light along its crown, shadow toward its edges, and on it the skin itself:
    pebbled grain, creases where it folds near the ends, a few warts with a lit top, dark broken stripes down the back"""
    R = mixed(K.skin, K.belly, .7) if pale else K.skin
    def f(p, q, s):
        ax = s["ax"]; side = [i for i in range(3) if i != ax]; a = q[ax] * 2 - 1; b = q[side[0]] * 2 - 1; c = q[side[1]] * 2 - 1
        edge = np.clip(.5 * np.abs(a) ** 3 + .5 * (np.abs(b) ** 3 + np.abs(c) ** 3), 0, 1.2)
        t = .7 + lo - .34 * edge + .24 * (q[1] - .55) + .1 * (noise(*p, 3.2) - .5) + .13 * (noise(*p, .75) - .5)
        fold = (np.abs(a) > .5) & (np.mod(p[ax] * 1.15 + 1.6 * noise(p[0], p[1], p[2], 2), 1) < .24)
        t = np.where(fold, t - .15, t)
        stripe = (q[1] > .72) & (np.mod(p[2] * .55 + p[0] * .2 + 1.4 * noise(p[0], p[1], p[2], 2.6), 1) < .3)
        t = np.where(stripe, t - .2, t)
        wart = noise(*p, 1.15); t = np.where(wart > .86, t + .17, np.where(wart < .11, t - .14, t))
        return ramp(R, np.clip(t, 0, .99))
    return Mat(f, 3)

def keen(R, root, tip):
    """a fang or a spine: one smooth run from a darker root to a pale point, one thin shine"""
    def f(p, q, s):
        a = along(q, s); c = ramp(R, np.clip(.3 + .6 * a + .08 * (q[1] - .5), 0, .99))
        c = put(c, a < .14, ramp(root, .4 + 1.6 * a)); c = put(c, a > .82, ramp(tip, np.clip(.6 + 2 * (a - .82), 0, .99)))
        return put(c, (np.abs(q[0] - .3) < .09) & (a > .2) & (a < .82), np.clip(ramp(R, .9 + 0 * a) * 1.12, 0, 255))
    return Mat(f, 4)

def membrane(K):
    """the whole wing skin on one thin sheet: what lies outside its outline is a hole. x runs from the shoulder outwards"""
    R, V = K.memb, K.vein
    def f(x, y, z):
        a = np.abs(x); u = np.clip((a - 5) / 30, 0, 1)
        top = np.interp(u, [0, .2, .45, .62, .8, 1], [30, 40, 47.5, 46.5, 43, 37])
        low = np.interp(u, [0, .08, .2, .3, .42, .54, .66, .78, .89, 1], [16, 13, 19.5, 10.5, 20.5, 14.5, 26, 22, 32, 36.5])
        t = .26 + .5 * np.clip((y - low) / np.maximum(top - low, 1), 0, 1) + .12 * (noise(x, y, z, 2.4) - .5) + .1 * (noise(x, y, z, .5) - .5)
        c = ramp(R, np.clip(t, 0, .99))
        d = np.hypot(a - 8, y - 32); ang = np.arctan2(y - 32, a - 8)
        vein = (np.abs(np.mod(ang * 8 + .35 * np.sin(d * .7), 1) - .5) > .475) & (d > 5)
        c = put(c, vein, ramp(V, np.clip(.35 + .3 * noise(x, y, z), 0, .99)))
        c = put(c, (y - low) < 1.1, ramp(V, .3 + 0 * a))
        hole = (y > top) | (y < low) | (a < 5) | (a > 35)
        if K["torn"]: hole = hole | ((noise(x, y * 0 + np.floor(y / 1.5), z * 0, 1.9) > .86) & (noise(x, y, z, 3.3) > .45) & (y < top - 3))
        return put(c, hole, NOT)
    return Paint(f, 2)

def stick(m, joint, a, b, w, mat, z=None):
    """a straight piece from a to b in the flat of the wing (x, y)"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = float(np.hypot(d[0], d[1])); th = math.degrees(math.atan2(d[0], -d[1]))
    m.turn(joint, tuple(a), (0, 0, th), [A(a[0] - w / 2, a[1] - L - w * .3, a[2] - w / 2), A(w, L + w * .5, w), mat, {}])

def angles(R): return (math.degrees(math.atan2(R[2, 1], R[2, 2])), math.degrees(math.asin(max(-1, min(1, -R[2, 0])))), math.degrees(math.atan2(R[1, 0], R[0, 0])))

def swing(m, joint, P, S, k=1.0):
    """turns everything drawn on a joint by the matrix S about the point P and scales it by k, keeping its paint; the joint itself and its moves stay"""
    P = np.array(P, float)
    def moved(c, p, p2):
        g = c[2]; lo = p2 + k * (np.asarray(c[0], float) - p)
        return [lo, np.asarray(c[1], float) * k, Paint(lambda x, y, z, g=g, p=p, p2=p2: g(p[0] + (x - p2[0]) / k, p[1] + (y - p2[1]) / k, p[2] + (z - p2[2]) / k), getattr(g, "res", 1) / min(k, 1)), {}]
    for n in [n for n in m.b if n[0] == "~" and m.b[n][0] == joint]:
        par, piv, cubes = m.b[n]; p = np.array(piv, float); p2 = P + k * (S @ (p - P)); R = rot(*m.rest[n])
        m.b[n] = (par, tuple(p2), [moved(c, p, p2) for c in cubes]); m.rest[n] = angles(S @ R)
    plain_ = [moved(c, P, P) for c in m.b[joint][2]]
    if plain_: m.b[joint][2].clear(); M.bone(m, f"~{len(m.b)}", joint, tuple(P), plain_, angles(S))

SWEEP = (20, 6)      # how far the wings are drawn back (about y) and tipped back (about x), degrees
COCK = 10           # the head hangs to one side
HEAD = .77          # size of the head: the goat picture, not the lunging one

def to_joint(m, joint):
    """what was drawn on a tipped joint where it should be SEEN is turned back into the joint's own coordinates"""
    R, t = m.xf(joint, {})
    def moved(c, d):
        g = c[2]
        return [np.asarray(c[0], float) + d, c[1], Paint(lambda x, y, z, g=g, d=d: g(x - d[0], y - d[1], z - d[2]), getattr(g, "res", 1)), {}]
    P = np.array(m.b[joint][1], float)
    for n in [n for n in m.b if n[0] == "~" and m.b[n][0] == joint]:
        par, piv, cubes = m.b[n]; p = np.array(piv, float); p2 = R.T @ (p - t); Q = rot(*m.rest[n])
        m.b[n] = (par, tuple(p2), [moved(c, p2 - p) for c in cubes]); m.rest[n] = angles(R.T @ Q)
    plain_ = list(m.b[joint][2])
    if plain_:
        p2 = R.T @ (P - t); m.b[joint][2].clear(); M.bone(m, f"~{len(m.b)}", joint, tuple(p2), [moved(c, p2 - P) for c in plain_], angles(R.T))

FINGER, CLAW, GIRTH = .7, 1.5, 1.05     # length of the fingers, length of the claws, thickness
HAND = "talons"     # "curved", "curled" (two folded fingers as well) or "talons"

def shape(m, K):
    """one side is enough: what has a twin is copied to it. The right side is +x"""
    S = wiry(K); B = skin(K.belly, .2, .85); D = skin(K.dark, .15, .8); SH = wiry(K, -.2); PALE_ = wiry(K, .06, pale=True)
    Q = keen(K.spine, K.claw, K.pale); C = horn(K.claw, tip=K.pale, rings=4); F = keen(K.fang, K.spine, K.pale); G = plain(tones("5a1016"), .2, .7)
    RED = lambda r: eye(tones(r, lo=.45, hi=1.5), pupil=(16, 2, 2), size=.12, facets=False)
    T = lambda c: plain(tones(c), .25, .75)

    # ---- body, after his picture: all muscle above, a small waist, bare blue skin
    CL = keen(K.claw, K.claw, K.pale)                                                    # dark hook, pale point
    m.on("body0", box(0, 17.6, 27, -13.4, -2.6, 6.4, D),                                  # the dark hollow the ribs stand on
         [pair(box(3.9, 17.4 + .5 * i, 26.6, z, z + 1.5, 1.7, S),                         # four ribs a side,
               box(2.2, 16.2 + .5 * i, 18.2 + .5 * i, z + .4, z + 1.9, 2.4, S)) for i, z in enumerate((-13.4, -10.4, -7.4, -4.4))],   # bent in underneath
         box(0, 16.6, 26, -14.6, -12.8, 2.2, PALE_),                                      # breastbone
         pair(box(3.2, 22.6, 27.4, -14.4, -12.6, 4.8, PALE_),                             # thin hard chest muscle
              ball(5.6, 26.4, -8.6, 4, 4.6, 6.4, S, soft=.22),                            # shoulder blade
              box(3, 18, 21.4, -.2, 3.4, 2, S)),                                          # hip bone, standing out
         box(0, 25.2, 28.6, -12, -2.6, 7.4, S),                                           # back
         box(0, 25.6, 30.4, -14.6, -10, 3.4, SH), pair(box(1.9, 26.4, 29.6, -15, -9.6, .9, S)),   # stalk of a neck, two tendons
         box(0, 19, 21.6, -3.4, 1.6, 2.8, SH), box(0, 17.4, 21.4, .6, 4.4, 4.6, S),       # a waist of nothing, hips
         [box(0, y, y + 2, z, z + 1.8, 1.7, S) for y, z in ((28.2, -10.4), (28.4, -6.8), (27.2, -3.2), (22.6, -.4), (21, 2.6))])   # backbone
    for z, y, L in ((-9.6, 30.4, 7.6), (-5.8, 30.4, 8.4), (-2, 28.4, 6.4), (2, 23.6, 4.6)):
        m.curve("body0", (0, y, z), (196, 0, 0), (16, 0, 0), (L * .45, L * .35, L * .3), 2, .45, keen(K.spine, K.claw, K.pale))

    # ---- the head, after the qualities of his book picture: a long bare skull carried face forward. Broad crown, wide at the eyes, pinched under them,
    # a square muzzle with four great fangs in a row, a ridge down the middle, big oval eyes with no pupil, a tuft of thin spines on top.
    # It is drawn lying flat (the face is the top) and then tipped down, all as one piece.
    H = skin(K.skin, .22, .84); PALE = skin(K.skin, .5, .98)
    P = np.array((0., 29., -14.)); PITCH = -58
    def angles(R): return (math.degrees(math.atan2(R[2, 1], R[2, 2])), math.degrees(math.asin(max(-1, min(1, -R[2, 0])))), math.degrees(math.atan2(R[1, 0], R[0, 0])))
    def at(q): return tuple(P + rot(PITCH, 0, 0) @ (np.array(q, float) - P))             # a point of the flat drawing, once tipped
    def tip(*cubes, turn=(0, 0, 0), about=None, joint="head", P_=P, pitch=PITCH):
        c = np.array(P if about is None else about, float); R = rot(pitch, 0, 0) @ rot(*turn); c2 = P_ + rot(pitch, 0, 0) @ (c - P)
        m.turn(joint, tuple(c2), angles(R), *[[c2 + (np.asarray(q[0]) - c), q[1], q[2], {}] for k in cubes for q in flat(k)])
    tip(ball(0, 29.4, -13.6, 10.4, 9, 9, H, soft=.19),                                   # crown
        box(0, 26.5, 33.4, -20.6, -15.4, 8.6, H), box(0, 26.6, 32.4, -25.4, -20, 5.8, H), box(0, 25.8, 32, -30.6, -25, 7.6, H), box(0, 27, 31, -31.6, -30.4, 5.6, H),
        box(0, 24.4, 26.6, -31.2, -24.4, 8.2, G),                                            # gum
        box(0, 33.2, 34.6, -22.6, -11.6, 1.5, PALE), box(0, 31.8, 33.2, -28.6, -22, 1.6, PALE),   # the ridge from crown to nose
        pair(box(4, 28.4, 32.6, -23.4, -15.2, 1.6, H),                                     # the rim of the eye socket
             box(2.4, 31.2, 32.7, -30, -26, 2, PALE),                                      # cheek of the muzzle
             box(1.5, 31.7, 32.6, -26.4, -24.2, 1.1, T("06131a")),                         # the two holes of the nose
             box(3, 26.6, 30.6, -24.6, -21.4, .8, T("0c2630"))))                           # the hollow under the eye
    def gloss(q_):                                                                        # a bulging eye: all red, dark round the edge, one soft shine, no pupil
        R_ = tones("c4140c", lo=.34, hi=1.35)
        def f(p, q, s):
            d = np.hypot(q[0] - .5, q[2] - .45) * 2; c = ramp(R_, np.clip(.78 - .46 * d ** 2 + .22 * (q[1] - .5) + .06 * (noise(*p, .5) - .5), 0, .99))
            g = np.hypot((q[0] - q_) * 1.25, q[2] - .33); c = put(c, g < .17, A(255, 120, 86)); return put(c, g < .08, A(255, 236, 222))
        return Mat(f, 3)
    for sx in (-1, 1):
        e = (sx * 5.3, 31.6, -19); slant = (0, sx * 22, sx * -24)
        tip(ball(*e, 6, 4.4, 8.6, H, soft=.2), turn=slant, about=e)                      # the lid round it
        e2 = (sx * 5.9, 32.7, -19); tip(ball(*e2, 4.8, 4.6, 7.4, gloss(.62 if sx < 0 else .38), soft=.2), turn=slant, about=e2)
    tip(box(0, 22.4, 27.4, -18, -11.6, 6.6, D), box(0, 20.6, 23.4, -16.6, -12.4, 5.4, D))      # cheeks and throat, down to the hinge of the jaw
    # four great fangs side by side across the front of the muzzle, and two little ones behind
    for x, L, w in ((1.15, (3.4, 3, 2.4), 2.1), (3.6, (5.6, 4.8, 3.8), 2.5)):
        for sx in (-1, 1): m.curve("head", at((sx * x, 28.6, -31.4)), (17, 0, sx * 3), (-10, 0, 0), L, w, .5, F)
    for sx in (-1, 1): m.curve("head", at((sx * 3.3, 25.4, -26.4)), (6, 0, sx * 8), (-10, 0, 0), (1.8, 1.4), 1.1, .4, F)
    # thin sharp spines: one forward on the brow, a tuft behind it
    for x, z, lean, L, out in ((0, -20, 172, 8, 0), (-2.2, -16, 186, 9.6, -15), (2.4, -14, 192, 11, 15), (0, -11.6, 212, 9, 0), (-3, -10.6, 220, 6.4, -28)):
        m.curve("head", at((x, 33.2, z)), (lean, 0, out), (7, 0, 0), (L * .42, L * .34, L * .24), 1.6, .35, keen(K.spine, K.claw, K.pale))
    for sx in (-1, 1): m.curve("head", at((sx * 4.6, 31, -12.4)), (196, 0, sx * -30), (9, 0, 0), (2, 1.6), 2.2, .6, H)       # little points of skin, as ears
    # ---- the jaw: narrow, hanging open behind the fangs, and the tongue out between them
    Rj = rot(-14, 0, 0); pj = np.array((0., 21., -18.)); Pj = Rj.T @ (P - pj) + pj
    def low(*cubes): m.turn("jaw", tuple(Pj), (PITCH - 14, 0, 0), *[[Pj + (np.asarray(q[0]) - P), q[1], q[2], {}] for k in cubes for q in flat(k)])
    low(box(0, 21.4, 23.8, -23, -14, 6.2, D), box(0, 21.6, 23.4, -28.4, -22.6, 4.4, D), box(0, 23.6, 24.2, -28, -15, 3.8, G),
        pair(box(1.5, 23.8, 26.4, -28, -26.8, 1, F), box(2, 23.8, 25.6, -24.6, -23.4, .9, F), box(3, 22.4, 25.4, -16.6, -13.6, 1.2, H)))
    m.curve("jaw", (0, 20.4, -21.5), (24, 0, 0), (-10, 0, 0), (4, 4, 3.4, 3), 2.6, 1, plain(tones("e02030"), .35, .8), flat=.45)

    # ---- arms: the book's: a ball of shoulder, a swollen upper arm and forearm, thin at elbow and wrist, a great hand with ringed fingers and long claws
    def seg(joint, a, b, w0, w1, mat, over=.5):
        """a straight piece from point a to point b, a little past both ends so that nothing gapes"""
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = float(np.linalg.norm(d)); u = d / L
        turn_ = (math.degrees(math.asin(max(-1, min(1, -u[2])))), 0, math.degrees(math.atan2(u[0], -u[1])))
        start = a - u * over; full = L + 2 * over; w = (w0 + w1) / 2
        m.turn(joint, tuple(start), turn_, [start - A(w / 2, full, w / 2), A(w, full, w), mat, {}])
    def knob(joint, at, size, mat): m.on(joint, ball(*at, size, size, size, mat, soft=.22))
    HORN_DARK = Mat(lambda p, q, s: ramp(K.claw, np.clip(.38 + .34 * (q[0] > .66) + .14 * (noise(*p, .7) - .5), 0, .99)), 3)   # one dark hook, a single shine, no rings
    HORN_TIP = Mat(lambda p, q, s: ramp(K.pale, np.clip(.35 + .4 * (q[0] > .6), 0, .99)), 3)
    DK = wiry(K, -.22); NAIL = keen(K.claw, K.claw, K.pale)
    shoulder, elbow, wrist = np.array((7., 26.6, -6.2)), np.array((15.8, 20.6, -6.8)), np.array((15., 20., -19.4))
    # collarbone and chest muscle into the shoulder, so the arm grows out of the body
    seg("body0", (1.2, 24.6, -13.4), shoulder, 2.4, 2.4, S, .8); seg("body0", (2.6, 22, -13), (8.6, 25.4, -7.4), 3, 2.4, PALE_, .6)
    knob("upperR", shoulder, 5.4, S)
    mid = (shoulder + elbow) / 2
    seg("upperR", shoulder, elbow, 2.8, 2.8, DK)                                          # the bone
    seg("upperR", shoulder + (.2, 1, -.6), mid + (.6, .2, -.8), 3.6, 3.6, S)               # biceps
    seg("upperR", mid + (-.4, -.8, .8), elbow + (-.4, .2, .4), 2.2, 2.2, S)                # triceps cord
    knob("upperR", elbow, 3.8, S)
    seg("upperR", elbow, elbow + (2.4, -1.6, 2.6), 1.3, 1.3, NAIL, .2)                     # elbow spur
    fore = elbow + (wrist - elbow) * .5
    knob("lowerR", elbow, 3.4, DK)
    seg("lowerR", elbow, wrist, 2.3, 2.3, DK)
    seg("lowerR", elbow + (.2, .3, -.6), fore + (.3, .2, 0), 3.7, 3.7, S, .2)              # the swell below the elbow
    seg("lowerR", elbow + (-1.3, .2, -1), wrist + (-.9, .3, .8), 1.1, 1.1, S)              # two tendons
    seg("lowerR", elbow + (1.3, -.2, -1), wrist + (.9, -.2, .8), 1.1, 1.1, S)
    knob("lowerR", wrist, 3.2, S)

    # hands, after his photograph: thumb, pointer and middle finger stand off in three directions and curl in on one point
    seg("palmR", wrist, (15, 20.2, -21.6), 4.2, 4.2, S); knob("palmR", (15, 20.2, -21.4), 4.4, S)
    def curve3(a, c, b, n): a, c, b = (np.array(v, float) for v in (a, c, b)); return [(1 - t) ** 2 * a + 2 * (1 - t) * t * c + t * t * b for t in np.linspace(0, 1, n)]
    def chain(joint, pts, w0, w1, mat, over=.45):
        n = len(pts) - 1
        for i in range(n):
            v = w0 + (w1 - w0) * i / max(n - 1, 1); seg(joint, pts[i], pts[i + 1], v, v, mat(i) if callable(mat) and not isinstance(mat, Mat) else mat, over)
    # fingers are smooth curves that thin to the claw, and the claw carries the same curve on: no knobs, no straight bars
    thick = 1.3 if HAND == "talons" else 1.0
    for n, knuckle, end, w, tip in (("claw1", (15, 27.4, -23.6), (15, 24.6, -29.2), 2.3, (15.1, 19.4, -30.6)),       # pointer
                                    ("claw0", (8.8, 17.6, -21.8), (9.6, 16, -27.4), 2.8, (13.6, 17, -30.4)),        # thumb
                                    ("claw2", (21.8, 20.4, -23), (21.6, 19, -28.6), 2.2, (17.2, 18.4, -30.4))):     # middle
        knuckle, end, tip = (np.array(v, float) for v in (knuckle, end, tip)); w *= thick * GIRTH
        base = np.array((15, 20.2, -21.)); claw_ = tip - end                  # proportions: finger length and claw length on their own
        knuckle, end = base + (knuckle - base) * FINGER, base + (end - base) * FINGER; tip = end + claw_ * CLAW
        root = np.array((15, 20.2, -21)) + (knuckle - np.array((15, 20.2, -21))) * .18
        chain(n + "Ra", curve3(root, knuckle, end, 5), w * 1.15, w * .72, S)
        run_on = end + (end - knuckle) / np.linalg.norm(end - knuckle) * (5.2 if HAND == "talons" else 3.8) * CLAW
        if HAND == "talons": tip = end + (tip - end) * 1.3
        chain(n + "Rb", curve3(end, run_on, tip, 6), w * (.8 if HAND == "talons" else .68), .75, lambda i: HORN_DARK if i < (3 if HAND == "talons" else 4) else HORN_TIP, .3)
    if HAND == "curled":                                                     # ring and little finger folded into the palm, as in his photo
        for dx, drop, w in ((1.6, 0, 2), (3.6, .9, 1.7)):
            a = np.array((15 + dx, 18.8 - drop, -20.6))
            chain("palmR", curve3(a, a + (.4, -3.4, -4.6), a + (-1, -.6, -4.4), 4), w, w * .8, S)
            chain("palmR", curve3(a + (-1, -.6, -4.4), a + (-1.8, 1.4, -3.6), a + (-2, .8, -1.6), 4), w * .75, .4, lambda i: S if i < 2 else HORN_DARK)

    for n in ("upperR", "lowerR", "palmR", "claw0Ra", "claw0Rb", "claw1Ra", "claw1Rb", "claw2Ra", "claw2Rb"): to_joint(m, n)

    # ---- legs: built to bound: a huge thigh, a hard knob of a knee, a lean shin and long clawed toes
    m.on("thighR", ball(4.6, 14.6, -.4, 3.8, 8.4, 5.4, S, soft=.22), box(4.2, 7.4, 13, -1.2, 1.4, 2.4, SH), box(4, 5.6, 8.8, -1.8, 1.8, 3.2, S))
    m.on("tibR", box(8, 11.6, 14.8, -10, -6.6, 3.2, S), ball(8, 10, -7, 2.6, 6, 3.4, S, soft=.22), limb("y", (8, -8.2), 10, -1, 2, 1.6, SH, 3), box(8, -1.6, 1.2, -9.6, -6.6, 2.8, S))
    m.on("metaR", limb("y", (8, 5), 7.8, -.4, 1.9, 1.5, SH, 2), box(8, 5.6, 8.4, 3.6, 6.6, 2.7, S))
    m.on("footR", box(8, .2, 2.4, -2.8, 1.4, 3.6, S))
    for dx in (-1.9, 1.9):
        m.turn("footR", (8 + dx * .5, 1.3, -2), (90, -dx * 7, 0), [A(8 + dx * .5 - .85, -3.8, -2.85), A(1.7, 4.2, 1.7), S, {}])
        m.curve("footR", (8 + dx * 1.15, 3.6, -5.4), (88, 0, 0), (-33, 0, 0), (2.6, 2.3, 2), 2.3, .4, CL, flat=1.2)

    # ---- tail
    for i, (z0, w) in enumerate(((3.6, 3.8), (9.6, 2.9), (15.6, 2.2), (21.6, 1.6))):
        j = f"tail{i}"; m.on(j, limb("z", (0, 18), z0, z0 + 7.2, w, w * .8, S, 2), box(0, 18 - w / 2 - .4, 18 - w / 2 + .6, z0 + 1, z0 + 6, w * .5, B))
        m.curve(j, (0, 18 + w * .38, z0 + 3.4), (204, 0, 0), (18, 0, 0), ((4.4 - i * .6) * .6, (4.4 - i * .6) * .5), 1.8 - i * .2, .5, Q, flat=1.3)
    for sx in (-1, 0, 1): m.curve("tail3", (sx * .5, 18, 27.6), (-104 if sx == 0 else -90, sx * -36, 0), (-6, 0, 0), (2.4, 2), 1.3, .4, Q)

    # ---- wings, spread wide: dark leathery bones, not blue, the skin reddish brown with fine veins, a deeply scalloped lower edge
    BONE = skin(mixed(K.memb, K.vein, .35), .2, .9); z = -5.2
    m.on("wingR", [A(5, 8, z - .05), A(30, 40, .4), membrane(K), {}], ball(5.8, 28.4, z, 3.6, 3.6, 3, S))
    elbow, wrist = (13, 40.6), (22, 47)
    stick(m, "wingR", (5.4, 28, z), (*elbow, z), 2.8, BONE); stick(m, "wingR", (*elbow, z), (*wrist, z), 2.4, BONE)
    for tip, mid in (((34.4, 36), (29, 44)), ((28.6, 21.4), (27, 35.4)), ((20, 10.4), (22, 28.6)), ((13, 13), (11, 27))):
        if tip[0] > 14: stick(m, "wingR", (*wrist, z - .1), (*mid, z - .1), 1.4, BONE); stick(m, "wingR", (*mid, z - .1), (*tip, z - .1), .9, BONE)
        else: stick(m, "wingR", (*elbow, z - .1), (*tip, z - .1), .9, BONE)
    m.curve("wingR", (22.2, 47.4, z), (150, 0, 24), (-30, 0, 0), (2.4, 2, 1.6), 1.8, .5, CL)

    # ---- last: both sides are there, then the wings are set back and the head is cocked
    m.mirror()
    for side, joint in ((1, "wingR"), (-1, "wingL")):
        swing(m, joint, (side * 5.6, 28.4, -5.2), rot(SWEEP[1], 0, 0) @ rot(0, -side * SWEEP[0], 0))
    for joint in ("head", "jaw"): swing(m, joint, (0, 26, -12.5), rot(0, 0, COCK), HEAD)
