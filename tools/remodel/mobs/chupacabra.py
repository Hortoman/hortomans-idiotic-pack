"""chupacabra: new body on the joints of today's chupacabra (T18, 2026-12-28). Guided by the two book pictures he sent; our own shapes, nothing traced, the pictures are not kept.
The one part everybody knows: the face, a smooth blue dome with two huge red eyes and a mouthful of fat curved fangs.
Then: tall bat wings, great hooked claws. And a row of red spines down head, back and tail."""
from paint import *
import numpy as np
OLD = "chupacabra"
LOOKS = {   # his three colours, all accepted 2026-12-27
    "a": dict(skin="2b8599", belly="6fb4b4", dark="14485c", memb="642e22", vein="2a140e", spine="9c2c18", claw="453a1a", pale="e4d27c", fang="d68c22", tongue="bc2430", gum="6a1420", torn=0),
    "b": dict(skin="27497a", belly="5576a0", dark="111f3c", memb="24202e", vein="0c0a10", spine="39578c", claw="1e1a20", pale="b8b4a4", fang="d8cea2", tongue="a41c2c", gum="4c0c1c", torn=0),
    "c": dict(skin="747875", belly="a49a8c", dark="3e3f40", memb="604440", vein="2c1a18", spine="642c22", claw="2c221c", pale="c8b488", fang="c49c52", tongue="94333a", gum="5a2628", torn=1),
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

def flesh(K, lo=0.0, stripes=1.0, ribs=False, abs_=False, pale=False):
    """one muscle: swells light in the middle and sinks into shadow at its edges, with fibres along it, mottled hide and a few dark veins"""
    R, V = (mixed(K.skin, K.belly, .75) if pale else K.skin), K.dark
    def f(p, q, s):
        size = s["size"]; thin = int(np.argmin(size)); ax = s["ax"]; side = [i for i in range(3) if i != ax]
        a = q[ax] * 2 - 1; b = q[side[0]] * 2 - 1; c = q[side[1]] * 2 - 1
        edge = np.clip(np.abs(a) ** 2.4 + .5 * (np.abs(b) ** 3 + np.abs(c) ** 3), 0, 1.3)
        t = .76 + lo - .54 * edge + .24 * (q[1] - .55) + .13 * (noise(*p, 2.2) - .5) + .08 * (noise(*p, .6) - .5)
        fibre = np.sin((p[side[0]] + p[side[1]]) * 2.9 + 2.4 * noise(p[0], p[1], p[2], 3))
        t = t - stripes * .11 * (fibre > .6) + stripes * .08 * (fibre < -.8)
        if ribs: rib = np.mod(p[2] * .7 + p[1] * .5, 3.4); flank = (np.abs(p[0]) > 2.2) & (q[1] > .08) & (q[1] < .72); t = np.where(flank & (rib < 1.2), t - .34, np.where(flank & (rib < 2.4), t + .2, t))
        if abs_: t = np.where((np.mod(p[1], 2.3) < .55) | (np.abs(p[0]) < .45), t - .2, t)
        col = ramp(R, np.clip(t, 0, .99))
        vein = (np.abs(noise(p[0], p[1], p[2], 2.1) - .5) < .018) & (q[1] > .3)
        return put(col, vein, ramp(V, np.clip(.3 + .3 * q[1], 0, .99)))
    return Mat(f, 3)

def tooth(K):
    """stained at the gum, amber along the fang, ivory at the point, one wet shine down the front"""
    def f(p, q, s):
        a = along(q, s); t = np.clip(.12 + .78 * a + .12 * (noise(p[0], p[1] * .35, p[2], .45) - .5), 0, .99); c = ramp(K.fang, t)
        c = put(c, a < .14 + .08 * noise(*p, .5), ramp(K.gum, .45 + .3 * a)); c = put(c, a > .66, ramp(K.pale, np.clip(.45 + 1.6 * (a - .66), 0, .99)))
        side = np.abs(q[0] - .5); c = np.clip(c * np.where(side > .34, .66, 1.0)[..., None], 0, 255)
        return put(c, (np.abs(q[0] - .34) < .09) & (a > .28) & (a < .9), A(255, 246, 214))
    return Mat(f, 4)

def quillbone(K):
    """a spine: dark swollen root, blood red shaft, bone point, a lit edge and growth rings"""
    def f(p, q, s):
        a = along(q, s); t = np.clip(.14 + .72 * a + .1 * (noise(*p, .5) - .5), 0, .99); c = ramp(K.spine, t)
        c = put(c, a < .2, ramp(dim(K.spine, .55), .3 + a)); c = put(c, a > .76, ramp(K.pale, np.clip(.3 + 2.4 * (a - .76), 0, .99)))
        c = np.clip(c * np.where(np.abs(q[0] - .5) > .33, .72, 1.0)[..., None], 0, 255)
        return put(c, (np.abs(q[0] - .3) < .11) & (a > .22) & (a < .8), ramp(K.spine, .97 + 0 * a))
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

def shape(m, K):
    """one side is enough: what has a twin is copied to it. The right side is +x"""
    S = flesh(K, lo=.07, stripes=.8); B = skin(K.belly, .2, .85); D = skin(K.dark, .15, .8); R = flesh(K, ribs=True, stripes=0); AB = flesh(K, lo=.02, abs_=True, stripes=.2, pale=True); PEC = flesh(K, lo=.04, pale=True); SH = flesh(K, lo=-.12)
    Q = horn(K.spine, tip=K.pale); C = horn(K.claw, tip=K.pale, rings=4); F = Mat(lambda p, q, s: ramp(K.fang, np.clip(.25 + .65 * along(q, s) + .2 * (q[0] - .5) + .1 * (noise(*p, .6) - .5), 0, .99)), 2); G = plain(tones("5a1016"), .2, .7)
    RED = lambda r: eye(tones(r, lo=.45, hi=1.5), pupil=(16, 2, 2), size=.12, facets=False)
    T = lambda c: plain(tones(c), .25, .75)

    # ---- body, after his picture: all muscle above, a small waist, bare blue skin
    CL = Mat(lambda p, q, s: put(ramp(K.claw, np.clip(.12 + .5 * along(q, s) + .2 * (noise(*p, .7) - .5), 0, .99)), (q[0] > .62) & (q[0] < .86), ramp(K.claw, .86 + 0 * q[0])), 3)   # dark horn with one long shine
    m.on("body0", ball(0, 22.4, -8, 10.6, 12.4, 12.4, R, soft=.2),                        # narrow, deep rib cage
         pair(ball(3.1, 20.8, -13.6, 5.8, 4.6, 3.4, S, soft=.2),                          # flat hard chest
              ball(5.8, 26, -8.2, 4.4, 6.2, 8.4, S, soft=.22),                            # shoulder
              ball(3.6, 26.6, -4.2, 4.2, 5, 8, S, soft=.22),                              # back muscle under the wing
              box(3.5, 17.4, 20.8, -1.6, 3.4, 2.4, S),                                    # hip bone
              box(1.6, 27.4, 30, -15, -9.4, 1.5, SH)),                          # neck tendons
         ball(0, 26.8, -12, 4.6, 6, 6, SH, soft=.2),                                      # thin neck
         drum(-3.4, 2.6, 19.2, 4.8, 6.6, AB), ball(0, 17.8, 2.4, 6.4, 6, 6.6, SH),        # pinched belly, hips
         [box(0, y - 1, y + 1, z - 1.1, z + 1.1, 1.8, S) for y, z in ((29.4, -9.6), (29, -6.2), (27.4, -2.8), (24.6, 0), (22.6, 3))])   # the spine shows
    for z, y, L, w in ((-9.6, 30, 9.4, 2.6), (-6, 29.6, 10.4, 2.8), (-2.6, 28, 8.4, 2.4), (.6, 25.2, 6, 2), (3.2, 23, 4, 1.6)):
        m.curve("body0", (0, y, z), (200, 0, 0), (17, 0, 0), (L * .6, L * .48), w * 1.15, .1, quillbone(K), flat=1.5)

    # ---- the head, after the qualities of his book picture: a long bare skull carried face forward. Broad crown, wide at the eyes, pinched under them,
    # a square muzzle with four great fangs in a row, a ridge down the middle, big oval eyes with no pupil, a tuft of thin spines on top.
    # It is drawn lying flat (the face is the top) and then tipped down, all as one piece.
    H = skin(K.skin, .2, .8); PALE = skin(K.skin, .5, .97); F = tooth(K)
    P = np.array((0., 29., -14.)); PITCH = -58
    def angles(R): return (math.degrees(math.atan2(R[2, 1], R[2, 2])), math.degrees(math.asin(max(-1, min(1, -R[2, 0])))), math.degrees(math.atan2(R[1, 0], R[0, 0])))
    def at(q): return tuple(P + rot(PITCH, 0, 0) @ (np.array(q, float) - P))             # a point of the flat drawing, once tipped
    def tip(*cubes, turn=(0, 0, 0), about=None, joint="head", P_=P, pitch=PITCH):
        c = np.array(P if about is None else about, float); R = rot(pitch, 0, 0) @ rot(*turn); c2 = P_ + rot(pitch, 0, 0) @ (c - P)
        m.turn(joint, tuple(c2), angles(R), *[[c2 + (np.asarray(q[0]) - c), q[1], q[2], {}] for k in cubes for q in flat(k)])
    tip(ball(0, 29.4, -13.6, 10.4, 9, 9, H, soft=.19),                                   # crown
        box(0, 26.5, 33.4, -20.6, -15.4, 8.6, H), box(0, 26.6, 32.4, -25.4, -20, 5.8, H), box(0, 25.8, 32, -30.6, -25, 7.6, H), box(0, 27, 31, -31.6, -30.4, 5.6, H),
        box(0, 24.8, 26.4, -30.4, -25, 6.4, G),                                            # gum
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
    # four heavy fangs side by side, thick at the gum and hooked back to a needle point, needle teeth between and behind
    for x, L, w in ((1.6, (4, 3.6, 3, 2.4), 2.7), (4.7, (3.4, 3, 2.4, 2), 2.4)):
        for sx in (-1, 1): m.curve("head", at((sx * x, 28.8, -31.4)), (28, 0, sx * 7), (-15, 0, 0), L, w, .8, F, flat=1.2)
    for x, z, L in ((2.4, -31.2, (1.2, 1)), (4.4, -28.6, (1.5, 1.1)), (4.2, -26, (1.2, .9)), (3.4, -23.6, (1, .8))):
        for sx in (-1, 1): m.curve("head", at((sx * x, 25.6, z)), (8, 0, sx * 9), (-14, 0, 0), L, .9, .25, F)
    # thin sharp spines: one forward on the brow, a tuft behind it
    for x, z, lean, L, out, w in ((0, -20, 174, 7, 0, 2), (-2.4, -16, 188, 9.6, -17, 2.3), (2.6, -13.8, 194, 11, 17, 2.4), (0, -11, 214, 9.4, 0, 2.6)):
        m.curve("head", at((x, 33.2, z)), (lean, 0, out), (11, 0, 0), (L * .6, L * .48), w * 1.15, .1, quillbone(K), flat=1.35)
    for sx in (-1, 1): m.curve("head", at((sx * 4.6, 31, -12.4)), (196, 0, sx * -30), (9, 0, 0), (2, 1.6), 2.2, .6, H)       # little points of skin, as ears
    # ---- the jaw: narrow, hanging open behind the fangs, and the tongue out between them
    Rj = rot(-14, 0, 0); pj = np.array((0., 21., -18.)); Pj = Rj.T @ (P - pj) + pj
    def low(*cubes): m.turn("jaw", tuple(Pj), (PITCH - 14, 0, 0), *[[Pj + (np.asarray(q[0]) - P), q[1], q[2], {}] for k in cubes for q in flat(k)])
    low(box(0, 21.4, 23.8, -23, -14, 6.2, D), box(0, 21.6, 23.4, -28.4, -22.6, 4.4, D), box(0, 23.6, 24.2, -28, -15, 3.8, G),
        pair(box(1.2, 23.8, 26.6, -28.4, -27.4, .8, F), box(2.2, 23.8, 25.8, -25, -24, .8, F), box(3, 22.4, 25.4, -16.6, -13.6, 1.2, H)))
    m.curve("jaw", (0, 20.4, -21.5), (24, 0, 0), (-10, 0, 0), (4, 4, 3.4, 3), 2.6, 1, plain(tones("e02030"), .35, .8), flat=.45)

    # ---- arms: the book's: a ball of shoulder, a swollen upper arm and forearm, thin at elbow and wrist, a great hand with ringed fingers and long claws
    m.on("upperR", drum(-12, -6, 22.8, 5.4, 5.8, S, x=7),                        # cap of the shoulder
         ball(7.1, 18, -10.4, 3.8, 8, 4.4, S, soft=.22), ball(7, 17.6, -7.8, 3.4, 7.4, 3.4, SH, soft=.22),   # biceps and triceps, a groove between
         box(7, 12.6, 16, -10.6, -7.6, 2.6, SH), box(7, 10.6, 13.6, -10.6, -7, 3.3, S))              # tendon, elbow knob
    m.on("lowerR", box(16, 13.6, 17, -9, -5.4, 3.4, SH), ball(16.3, 11.8, -8, 4.6, 7.4, 4.8, S, soft=.22),
         ball(15.4, 11, -6, 3, 6.4, 3.2, SH, soft=.22), limb("y", (16, -7.2), 9, 3, 2.8, 2.2, SH, 2), box(16, 2.4, 4.6, -9, -5.4, 3.4, S))
    m.on("palmR", ball(15, 8.2, -18.2, 8, 6, 6.6, S, soft=.22), ball(15, 10.4, -17, 5.6, 3.6, 4.6, S))
    for n, ax, az, bx, by, bz, out in (("claw0", 12.4, -21, 11, 5.67, -25.66, -5), ("claw1", 15, -21, 15, 5.59, -25.83, 0), ("claw2", 17.6, -21, 19, 5.67, -25.66, 5)):
        m.on(n + "Ra", box(ax, 7.6 - 1.5, 7.6 + 1.5, az - 1.8, az + 1.8, 3.2, S), box(ax, 3.8, 6.8, az - 1.2, az + 1.2, 2.3, S), box(ax, 3.9 - 1.2, 3.9 + 1.2, az - .2 - 1.6, az - .2 + 1.6, 3, S))      # knuckle, joint, knuckle
        m.curve(n + "Rb", (bx, by + .8, bz), (44, 0, out), (-24, 0, 0), (3.2, 2.9, 2.4, 2), 2.7, .4, CL, flat=1.25)
    m.on("claw0Ra", box(11.2, 8.4 - 1.4, 8.4 + 1.4, -18.8 - 1.7, -18.8 + 1.7, 2.8, S))

    # ---- legs: built to bound: a huge thigh, a hard knob of a knee, a lean shin and long clawed toes
    m.on("thighR", ball(4.8, 15, -.6, 4.8, 8.8, 6.4, S, soft=.22), ball(4.2, 13.4, 1.6, 4, 7.4, 4.4, SH, soft=.22), ball(4.4, 10.4, -1.2, 3.6, 6.4, 4, S, soft=.22), box(4, 5.8, 9, -1.8, 1.8, 3.4, SH))
    m.on("tibR", box(8, 11.4, 15, -10.4, -6.4, 3.6, S), ball(8.1, 10, -6.8, 3.4, 6.6, 4.2, S, soft=.22), limb("y", (8, -8.4), 9, -1, 2.6, 2, SH, 3), box(8, -1.8, 1.4, -9.8, -6.4, 3, S))
    m.on("metaR", limb("y", (8, 5), 7.8, -.4, 2.4, 1.8, SH, 2), box(8, 5.4, 8.4, 3.4, 6.8, 3, S))
    m.on("footR", box(8, .2, 2.6, -3, 1.6, 4, SH))
    for dx in (-2.4, 0, 2.4):
        m.turn("footR", (8 + dx * .5, 1.3, -2), (90, -dx * 7, 0), [A(8 + dx * .5 - .85, -3.8, -2.85), A(1.7, 4.2, 1.7), S, {}])
        m.curve("footR", (8 + dx * 1.1, 3.4, -5.4), (76, 0, 0), (-25, 0, 0), (2.2, 2, 1.6), 1.7, .4, CL)

    # ---- tail
    for i, (z0, w) in enumerate(((3.6, 4.4), (9.6, 3.4), (15.6, 2.5), (21.6, 1.8))):
        j = f"tail{i}"; m.on(j, limb("z", (0, 18), z0, z0 + 7.2, w, w * .8, S, 2), box(0, 18 - w / 2 - .4, 18 - w / 2 + .6, z0 + 1, z0 + 6, w * .5, B))
        m.curve(j, (0, 18 + w * .38, z0 + 3.4), (204, 0, 0), (18, 0, 0), ((4.8 - i * .6) * .6, (4.8 - i * .6) * .5), 2 - i * .2, .25, quillbone(K), flat=1.4)
    for sx in (-1, 0, 1): m.curve("tail3", (sx * .5, 18, 27.6), (-104 if sx == 0 else -90, sx * -36, 0), (-6, 0, 0), (2.6, 2.2), 1.5, .2, quillbone(K))

    # ---- wings, spread wide: dark leathery bones, not blue, the skin reddish brown with fine veins, a deeply scalloped lower edge
    BONE = skin(mixed(K.memb, K.vein, .35), .2, .9); z = -5.2
    m.on("wingR", [A(5, 8, z - .05), A(30, 40, .4), membrane(K), {}], ball(5.8, 28.4, z, 3.6, 3.6, 3, S))
    elbow, wrist = (13, 40.6), (22, 47)
    stick(m, "wingR", (5.4, 28, z), (*elbow, z), 2.8, BONE); stick(m, "wingR", (*elbow, z), (*wrist, z), 2.4, BONE)
    for tip, mid in (((34.4, 36), (29, 44)), ((28.6, 21.4), (27, 35.4)), ((20, 10.4), (22, 28.6)), ((13, 13), (11, 27))):
        if tip[0] > 14: stick(m, "wingR", (*wrist, z - .1), (*mid, z - .1), 1.4, BONE); stick(m, "wingR", (*mid, z - .1), (*tip, z - .1), .9, BONE)
        else: stick(m, "wingR", (*elbow, z - .1), (*tip, z - .1), .9, BONE)
    m.curve("wingR", (22.2, 47.4, z), (150, 0, 24), (-30, 0, 0), (2.4, 2, 1.6), 1.8, .5, CL)
