"""mantis: new body on the joints of today's mantis. Worked example: read it before drawing another insect.
Real: the triangular head with three small eyes on top, the long toothed neck shield, the comb of spines on the inside of the arms, the eye-spots, the two tail feelers, the leaf lobes (Deroplatys) and the horned brow (Idolomantis)."""
from paint import *
OLD = "mantis"
ALSO = {"mantis_male": .68}    # same joints, this many times the size
# frill and crest: the parts only some looks have. The boxes are always there; where a look has none, the paint is a hole
LOOKS = {
    "green": dict(body="4f8a2c", belly="a3b04a", dark="2a5020", joint="6f9e34", eye="c4d046", spot="e2462a", vein="4c7c26", wing="9cc84e", spine="e6dcb0", hook="2a1c16", inside="e8b038", frill=0, crest=0),
    "leaf":  dict(body="7a5632", belly="a8824e", dark="432c1a", joint="93683a", eye="a43a22", spot="d8a23c", vein="6a4424", wing="b98a4c", spine="e2cfa0", hook="22160f", inside="d86a2a", frill=1, crest=1),
    "devil": dict(body="cfc4a6", belly="b43c34", dark="4a1c26", joint="8c2a34", eye="b8182a", spot="d01e30", vein="6a1824", wing="ddd0b2", spine="f4ead0", hook="1c0e12", inside="3a6ac8", frill=0, crest=1),
}
def only(on, mat): return mat if on else plain(np.full((8, 3), np.nan))
def lobe(R, vein, on, res=2):
    """a ragged dead-leaf flap: the outer edge is bitten"""
    def f(p, q, s):
        a = np.abs(p[0]) - min(abs(s["piv"][0]), 99); u = np.clip(q[0] if s["far"] else 1 - q[0], 0, 1); h = noise(*p, 1.5); c = put(ramp(R, np.clip(.3 + .4 * u + .3 * (h - .5), 0, .99)), np.mod(q[1] * 5 + u * 2, 1) < .16, ramp(vein, .4 + 0 * u)); return put(c, (u > .72 + .26 * np.sin(q[1] * 17) ** 2) | (not on), NOT)
    return Mat(f, res)
def inner(R, patch, spot):
    """arm: shell outside; the inner side shows a bright patch with an eye-spot when it is raised"""
    base = shell(R).f
    def f(p, q, s):
        c = base(p, q, s); a = along(q, s); d = np.hypot((a - .34) * s["size"][s["ax"]], (q[2] - .5) * s["size"][2]); i = (np.abs(p[0]) < abs(s["piv"][0])) & (flat_ax(*p) == 0); h = noise(*p, .5)
        c = put(c, i & (a > .1) & (a < .86), ramp(patch, np.clip(.4 + .4 * h, 0, .99))); return put(put(c, i & (d < 1.9), ramp(spot, .05 + 0 * h)), i & (d < .8), A(250, 244, 226))
    return Mat(f)
def shape(m, K):
    """one side is enough: what has a twin is copied to it"""
    B = shell(K.body, under=K.belly, spots=K.dark); D = shell(K.dark); J = shell(K.joint); G = horn(K.spine); H = horn(K.hook, tip=K.spine)
    # chest
    m.on("body0", drum(-6, 7, 21.4, 11, 9.5, B), box(0, 25.4, 27.2, -5, 6.4, 4, D), box(0, 15.6, 17.6, -4, 6, 5, shell(K.belly)), pair(box(5.6, 18.6, 21.4, -3.6, -.4, 1.6, J), box(5.6, 18.6, 21.4, 2.4, 5.6, 1.6, J)))
    # belly: five slices, each with a darker lip over the next one, a pale keel and a row of breathing holes
    for i, (z0, z1, y, w, h) in enumerate(((5, 16.4, 20.2, 12, 10), (15, 25.4, 19.6, 15.5, 12.4), (24, 34.4, 19.2, 16, 12.6), (33, 42.4, 18.8, 13, 10), (41, 49, 18.4, 8.4, 6.6))):
        j = f"ring{i}"; m.on(j, drum(z0, z1, y, w, h, B), drum(z1 - 1, z1 + .3, y + .2, w + .5, h + .4, shell(K.joint, under=K.belly)), box(0, y - h / 2 - 1.2, y - h / 2 + .8, z0 + 1, z1 - 1, w * .42, shell(K.belly, bands=2)), pair(box(w / 2 + .1, y - .4, y + 1.2, z0 + 3, z0 + 5, .8, D)))
        m.turn(j, (w / 2 - .6, y - 1.6, 0), (0, 0, -34), [A(w / 2 - .6, y - 2.1, z0 + 1.4), A(3.6 + i % 2, .8, z1 - z0 - 3), lobe(K.body, K.vein, K.frill), {}], both=True)
        m.turn(j, (w / 2 - 1.2, y - h * .3, 0), (0, 0, -52), box(w / 2 + .3, y - h * .3 - .5, y - h * .3 + .5, z0 + 3.4, z1 - 1.4, 2.6, J), both=True)
    m.curve("ring4", (2.4, 18, 48), (62, 14, 0), (7, 0, 0), (3, 3, 2.6), 1.6, .8, horn(K.joint, rings=3), both=True); m.on("ring4", box(0, 14.4, 17.6, 45, 52, 2.6, shell(K.dark)))
    # neck shield: a narrow column, wide where the arms start, with a keel and toothed edges
    N = (0, 21, -2); m.turn("neck", N, (-27.5, 0, 0), limb("y", (0, -2), 20, 34, 6.4, 5, B, 3, 1.0), limb("y", (0, -2), 33.4, 41, 7.6, 8.6, B, 2, .74), limb("y", (0, -2), 40.6, 49, 6.4, 5, B, 2, .9),
        box(0, 21, 48.4, .5, 2.1, 5.2, shell(K.joint, spots=K.dark)), box(0, 33, 41.6, .3, 1.9, 9.6, shell(K.joint, spots=K.dark)), box(0, 23, 47.4, 1.6, 2.9, 1.2, D), [q for y in (24, 27.4, 30.8, 43, 46) for q in pair(box(3, y, y + 1.3, .6, 1.8, 1.6, G))], [q for y in (34.6, 38) for q in pair(box(5.2, y, y + 1.5, .5, 1.8, 1.8, G))])
    m.turn("neck", (0, 21, -2), (-27.5, 0, 0), [A(2.4, 24, .9), A(9.4, 23.6, .8), lobe(K.wing, K.vein, K.frill), {}], both=True)
    # head: a triangle, two great eyes at the corners, three small ones on the brow
    F = shell(K.body, spots=K.dark); m.on("head", box(0, 49.4, 54, -20.4, -15.6, 11, F), box(0, 45.6, 50, -21, -16.4, 7.4, F), box(0, 41.6, 46, -21.6, -17.4, 4.4, shell(K.belly)), box(0, 46.4, 52.6, -22, -20, 3.6, shell(K.joint)), box(0, 43.4, 46.8, -22.4, -21, 5, shell(K.joint)), box(0, 40.2, 42.4, -22.6, -19, 3.2, D),
        box(0, 53.6, 55, -19.6, -16.2, 7, D), [box(x, y, y + 1.5, -21.4, -19.8, 1.5, eye(K.spot, size=.0)) for x, y in ((0, 54.2), (-2, 52.6), (2, 52.6))])
    m.turn("head", (2.4, 42, -19), (0, 0, -29), box(2, 41, 53, -20.8, -16.6, 2.6, F), both=True)
    m.turn("head", (6.4, 50, -18.4), (0, 0, -20), ball(9.2, 51.8, -18.4, 6.4, 9.6, 7.4, eye(K.eye, size=.15)), box(6.4, 48, 55.6, -21, -16, 1.6, D), both=True)
    m.curve("head", (0, 54, -18), (164, 0, 0), (9, 0, 0), (4, 3.6, 3), 2.8, 1, only(K.crest, H)); m.curve("head", (7.4, 56, -18), (170, 0, 14), (8, 0, 6), (2.6, 2.4), 1.8, .9, only(K.crest, H), both=True)
    m.curve("jawR", (2.4, 43.6, -21), (12, 0, 14), (-8, 0, -26), (3, 3, 2.4), 2.4, 1, H); m.curve("jawR", (3.4, 44, -22), (-22, 0, 26), (16, 0, -14), (2.6, 2.6, 2), 1.1, .7, horn(K.belly))
    m.on("scapeR", limb("y", (2, -19), 53, 34, 1.7, .9, horn(K.dark, rings=6), 3)); m.on("whipR", limb("y", (9, -25), 70, 52, .8, .5, horn(K.dark, tip=K.spine, rings=9), 2))
    # arm: long hip, thick thigh with a double comb of spines, shin with a saw that closes on it, hook
    m.on("coxaR", limb("y", (4, -11), 38.4, 20.4, 5.8, 3.8, inner(K.body, K.inside, K.dark), 3), box(4, 34.6, 39.6, -13.8, -8.2, 5.4, J)); m.turn("coxaR", (4, 37, -11), (0, 0, 0), *[box(5.6, y, y + 1.1, -14.4, -12.6, 1, G) for y in (24, 27, 30, 33)])
    m.on("thighR", limb("y", (8, -20), 26, 16, 5, 6.4, inner(K.body, K.inside, K.dark), 3, 1.1), limb("y", (8, -20), 16.4, 4.6, 6.2, 3.8, B, 4, 1.1), box(8, 22.4, 27, -23.2, -16.8, 5.8, J))
    T = (8, 24, -20); c = lambda x, d, L, lean: m.curve("spikesR", tuple(np.array(T) + rot(43.6, 0, 0) @ A(x, 1.6, -d)), (223.6, 0, lean), (-9, 0, 0), (L * .6, L * .4), 1.5, .8, G)
    for i, d in enumerate((4.6, 7.2, 9.8, 12.4, 15)): c(2.1, d, 7.4 if i % 2 == 0 else 4.6, 9); c(-2.1, d + 1.2, 4.4 if i % 2 == 0 else 6.6, -9)
    m.on("shinR", limb("y", (8, -34), 37.4, 18.2, 4, 2.4, shell(K.joint, spots=K.dark), 3), ball(8, 37, -34, 4.6, 4.6, 4.6, J), box(8, 36.2, 37.8, -34.8, -33.2, 5, shell(K.spot)))
    m.turn("sawR", (8, 37, -34), (-69.7, 0, 0), [box(7.1 if i % 2 else 8.9, 33 - i * 2.1, 34.1 - i * 2.1, -38 + i * .12, -35, 1, H) for i in range(7)])
    m.curve("hookR", (8, 37.6, -34), (0, 0, 0), (-15, 0, 0), (4.4, 4, 3.4), 3, 1.1, H)
    # walking legs: thin, a knob at each joint, bristles, a flat foot
    for t, s, a, z, k, zk, g in (("thighw0", "shinw0", 4, -2, 17, -9, (-12.4, 0, -10.6)), ("thighw2", "shinw2", 4, 4, 18, 14, (20, 0, -12.6))):
        m.on(t, limb("y", (a, z), 19.4, -1, 4.2, 2.2, B, 3), box(a, 16.4, 20.4, z - 2.3, z + 2.3, 4.6, J)); m.on(s, limb("y", (k, zk), 28.8, 1.4, 2.6, 1.4, shell(K.joint, spots=K.dark, bands=2), 3), box(k, 26.6, 30, zk - 1.8, zk + 1.8, 3.4, D), [box(k + 1.2 * (-1) ** i, y, y + .8, zk - .4, zk + .4, 2, G) for i, y in enumerate((8, 11, 14, 17, 20))])
        m.turn(s, (k, 1.4, zk), g, box(k, -.1, 1.3, zk - 5, zk + 1.2, 1.6, D), box(k + 1, -.1, .8, zk - 6.4, zk - 4.6, .7, H), box(k - 1, -.1, .8, zk - 6.4, zk - 4.6, .7, H))
        m.turn(t, (a, 9, z), (0, 0, 0), [A(a + .8, 3, z - .3), A(4.6, 8, .7), lobe(K.wing, K.vein, K.frill), {}])
    # wings folded on the back: the leathery pair on top, slightly roofed, the skin pair below
    m.turn("foreR", (0, 28.8, 0), (-4.6, 0, -9), box(5, 28.1, 28.9, -2, 44, 10, wing(K.wing, K.vein, spot=K.spot, torn=.5 * K.frill))); m.turn("hindR", (0, 27.4, 0), (-4.6, 0, -5), box(5.9, 26.7, 27.2, -1, 38, 11, wing(K.joint, K.dark, torn=.7 * K.frill)))
