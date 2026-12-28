"""chupacabra: new body on the joints of today's chupacabra (T18, 2026-12-28). Guided by the two book pictures he sent; our own shapes, nothing traced, the pictures are not kept.
The one part everybody knows: the face, a smooth blue dome with two huge red eyes and a mouthful of fat curved fangs.
Then: tall bat wings, great hooked claws. And a row of red spines down head, back and tail."""
from paint import *
OLD = "chupacabra"
LOOKS = {   # his three colours, all accepted 2026-12-27
    "a": dict(skin="2b8599", belly="6fb4b4", dark="14485c", memb="5c3424", vein="2a140e", spine="9c2c18", claw="4a4a1e", pale="e4d27c", fang="dc9c24", tongue="bc2430", torn=0),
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

def membrane(K):
    """the whole wing skin on one thin sheet: what lies outside its outline is a hole. x runs from the shoulder outwards"""
    R, V = K.memb, K.vein
    def f(x, y, z):
        a = np.abs(x); u = np.clip((a - 5) / 30, 0, 1)
        top = np.interp(u, [0, .2, .45, .62, .8, 1], [30, 40, 47.5, 46.5, 43, 37])
        low = np.interp(u, [0, .08, .2, .3, .42, .54, .66, .78, .89, 1], [16, 13, 19.5, 10.5, 20.5, 14.5, 26, 22, 32, 36.5])
        t = .3 + .45 * np.clip((y - low) / np.maximum(top - low, 1), 0, 1) + .26 * (noise(x, y, z, 2.4) - .5) + .1 * (noise(x, y, z, .5) - .5)
        c = ramp(R, np.clip(t, 0, .99))
        d = np.hypot(a - 8, y - 32); ang = np.arctan2(y - 32, a - 8)
        vein = (np.abs(np.mod(ang * 6.5 + .35 * np.sin(d * .7), 1) - .5) > .465) & (d > 5)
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
    S = skin(K.skin); B = skin(K.belly, .2, .85); D = skin(K.dark, .15, .8); R = skin(K.skin, ribs=True)
    Q = horn(K.spine, tip=K.pale); C = horn(K.claw, tip=K.pale, rings=4); F = horn(K.fang, tip=K.pale); G = plain(tones("5a1016"), .2, .7)
    RED = lambda r: eye(tones(r, lo=.45, hi=1.5), pupil=(16, 2, 2), size=.12, facets=False)
    T = lambda c: plain(tones(c), .25, .75)

    # ---- body: a starved waist under a bull's chest and shoulders
    m.on("body0", drum(-13, -1.5, 21.4, 15.5, 13.4, R), drum(-3, 6, 18.6, 9, 9, D),
         box(0, 14.4, 16.6, -11.5, -2.5, 8.4, B),                                   # belly of the chest
         pair(ball(6.4, 24.4, -8.6, 6.8, 7.4, 8, S), box(3.7, 16.6, 23, -14, -12.6, 6, S)),     # shoulders, breast
         box(0, 26.8, 29, -11.5, -1.5, 7, S),                                       # the hump between the wings
         [box(0, y, y + 1.8, z, z + 2.2, 3, D) for y, z in ((28.6, -10.4), (28.8, -6.6), (27.6, -2.8), (23.2, .8), (22.6, 3.4))])
    for z, y, L in ((-9.6, 29.4, 7), (-5.8, 29.6, 8), (-2, 28.4, 6.4), (2, 23.6, 4.6)):
        m.curve("body0", (0, y, z), (196, 0, 0), (16, 0, 0), (L * .45, L * .35, L * .3), 2.6, .7, Q, flat=1.3)

    # ---- the head: long and animal, nearly a skull: a round back of the head, a long bridge of the nose, hollow cheeks, bug eyes
    H = skin(K.skin, .2, .86); BONY = skin(K.belly, .3, .9)
    m.on("head", ball(0, 28.6, -14.6, 9.4, 10, 10, H, soft=.2),                     # back of the skull
         box(0, 26, 31.2, -23, -17.6, 6.4, H), box(0, 24.2, 29, -28, -22.4, 5.4, H), box(0, 22.8, 27, -32.6, -27.4, 4.6, H),   # the long face, stepping down
                  box(0, 21.8, 23, -31.8, -18, 4.4, G),                                      # gums
         pair(box(1.3, 24.8, 26.4, -32.9, -32.5, 1, T("07090c")),                   # nostril slits
              box(3.2, 23.2, 26.4, -23.4, -17.6, 1.2, T("081a22")),                 # the hollow of the cheek
              box(4.2, 25.8, 27.2, -23, -14.4, 1.8, BONY),                          # cheekbone
              box(4.4, 22.4, 26.4, -17, -13.4, 2.2, H),                             # hinge of the jaw
              box(2.8, 23.6, 25, -28.4, -23, .8, BONY),                             # edge of the upper jaw
              box(3.8, 27.4, 32, -22.4, -17.2, 2.4, T("0a1c24")),                   # socket
              ball(5.6, 30, -20, 5.6, 6.4, 5.8, RED("d21408"), soft=.2),            # the eye, standing right out
              box(6.6, 31.4, 32.8, -23.2, -22.8, 1.2, T("ffd8c8"))))
    m.turn("head", (0, 31, -19), (-20, 0, 0), box(0, 28.6, 31.2, -33, -19, 4.4, H), box(0, 31, 31.9, -32, -20, 1.6, BONY))      # the bridge of the nose
    for sx in (-1, 1): m.turn("head", (sx * 4.6, 33.6, -20), (10, 0, sx * 18), box(sx * 5, 32.6, 33.6, -22.4, -17, 4.2, D))      # brow ridge
    # fangs: two great ones at the tip of the snout, smaller ones down the side of the jaw
    for x, y, z, lens, w in ((1.6, 23.6, -31.2, (4, 3.4, 2.8), 2.5), (2.6, 23.2, -26.4, (2.2, 1.6), 1.4), (2.8, 22.8, -22, (1.6, 1.2), 1.2)):
        for sx in (-1, 1): m.curve("head", (sx * x, y, z), (8, 0, sx * 6), (-13, 0, 0), lens, w, .4, F)
    # spines on the skull, swept back
    for y, z, L in ((33, -17, 7.4), (32.8, -13.6, 6.4), (30.8, -10.8, 5)):
        m.curve("head", (0, y, z), (198, 0, 0), (17, 0, 0), (L * .45, L * .35, L * .3), 2.2, .6, Q, flat=1.25)
    for sx in (-1, 1): m.curve("head", (sx * 3.2, 31.8, -13.6), (196, 0, sx * -24), (16, 0, 0), (2.4, 2, 1.6), 1.5, .5, Q)
    # ---- the jaw: long and thin like the face, with its own fangs and the drinking tongue
    m.on("jaw", box(0, 17.8, 20, -23, -16, 5.6, D), box(0, 18, 19.8, -29.6, -22.4, 4, D), box(0, 17, 18, -27, -17, 3, B),
         box(0, 19.8, 20.4, -29.2, -17, 3.4, G), pair(box(3, 18.2, 21.8, -18.2, -15.4, 1.4, H)))
    for x, z, lens, w in ((1.6, -28.6, (2.6, 2, 1.4), 1.6), (2.4, -23, (1.6, 1.1), 1.1)):
        for sx in (-1, 1): m.curve("jaw", (sx * x, 20, z), (174, 0, sx * -7), (-11, 0, 0), lens, w, .4, F)
    m.curve("jaw", (0, 20.6, -27), (76, 0, 0), (-22, 0, 0), (4, 3.6, 3.2, 2.6), 2.4, .9, horn(K.tongue), flat=.4)

    # ---- arms: huge, the fist as big as the head
    m.on("upperR", limb("y", (7, -9), 24.4, 11, 6, 4.4, S, 3, 1.05), ball(7.3, 19, -9, 6.6, 8, 6.8, S), ball(7, 11.6, -9, 4.8, 4.8, 4.8, D))
    m.on("lowerR", limb("y", (16, -7), 17.6, 3, 4.2, 4.4, S, 3), ball(16, 11.4, -7, 6, 8, 6.4, S), box(16, 3.4, 5.4, -10, -4, 5.6, D))
    m.turn("lowerR", (16, 13, -4), (-28, 0, 0), box(16, 9.4, 13, -4.6, -3.4, 1.4, T("7a2416")))           # a spur at the elbow
    m.on("palmR", ball(15, 8, -18.4, 7, 6.4, 6.4, S), box(15, 4.6, 7, -20.6, -16, 6.4, D))
    for n, x, ax, az, bx, by, bz in (("claw0", 12.4, 12.4, -21, 11, 5.67, -25.66), ("claw1", 15, 15, -21, 15, 5.59, -25.83), ("claw2", 17.6, 17.6, -21, 19, 5.67, -25.66)):
        m.on(n + "Ra", limb("y", (ax, az), 8.8, 3.2, 2.8, 2.2, S, 2), box(ax, 4, 6.4, az - 1.6, az + 1.2, 2.8, D))
        m.curve(n + "Rb", (bx, by + .5, bz), (26, 0, 0), (-25, 0, 0), (2.4, 2.2, 1.9, 1.5), 2.3, .5, C, flat=1.35)

    # ---- legs: heavy haunches, long shins
    m.on("thighR", limb("y", (4, 0), 18.4, 7, 7, 4.6, S, 3, 1.15), ball(4.4, 14, 0, 7.4, 8.4, 8.6, S), ball(4, 7.4, 0, 4.6, 4.6, 4.6, D))
    m.on("tibR", limb("y", (8, -8), 14.6, -1.2, 4.2, 3, S, 3), ball(8, 10.2, -7.6, 4.8, 7, 5.4, S), box(8, -1.2, 1.4, -9.8, -6.2, 3.8, D))
    m.on("metaR", limb("y", (8, 5), 7.8, -.4, 2.8, 2.6, D, 2))
    m.on("footR", box(8, 0, 2.6, -3.4, 1.8, 5, S))
    for dx in (-2.4, 0, 2.4):
        m.turn("footR", (8 + dx * .5, 1.2, -2), (90, -dx * 6, 0), [A(8 + dx * .5 - .9, -3.8, -2.9), A(1.8, 4.2, 1.8), D, {}])
        m.curve("footR", (8 + dx * 1.05, 2, -5.4), (78, 0, 0), (-22, 0, 0), (1.8, 1.6, 1.3), 1.5, .5, C)

    # ---- tail
    for i, (z0, w) in enumerate(((3.6, 5.4), (9.6, 4.2), (15.6, 3.2), (21.6, 2.3))):
        j = f"tail{i}"; m.on(j, limb("z", (0, 18), z0, z0 + 7.2, w, w * .8, S, 2), box(0, 18 - w / 2 - .4, 18 - w / 2 + .6, z0 + 1, z0 + 6, w * .5, B))
        m.curve(j, (0, 18 + w * .38, z0 + 3.4), (204, 0, 0), (18, 0, 0), ((4.4 - i * .6) * .6, (4.4 - i * .6) * .5), 1.8 - i * .2, .5, Q, flat=1.3)
    for sx in (-1, 0, 1): m.curve("tail3", (sx * .5, 18, 27.6), (-104 if sx == 0 else -90, sx * -36, 0), (-6, 0, 0), (2.4, 2), 1.3, .4, Q)

    # ---- wings: arm bone, wrist with a hooked thumb, three fingers, the skin between
    BONE = skin(K.skin, .2, .8); z = -5.2
    m.on("wingR", [A(5, 8, z - .05), A(30, 40, .4), membrane(K), {}])
    elbow, wrist = (11.5, 40.2), (19, 47.2)
    stick(m, "wingR", (5.4, 28, z), (*elbow, z), 3, BONE); stick(m, "wingR", (*elbow, z), (*wrist, z), 2.6, BONE)
    for tip, mid in (((35, 36.6), (28, 44.6)), ((29, 22.4), (26, 36)), ((20, 10.8), (21, 29)), ((13, 13.4), (10.4, 27))):
        if tip[0] > 14: stick(m, "wingR", (*wrist, z - .1), (*mid, z - .1), 1.6, BONE); stick(m, "wingR", (*mid, z - .1), (*tip, z - .1), 1.1, BONE)
        else: stick(m, "wingR", (*elbow, z - .1), (*tip, z - .1), 1, BONE)
    m.curve("wingR", (19.2, 47.6, z), (150, 0, 24), (-30, 0, 0), (2.4, 2, 1.6), 1.8, .5, C)
