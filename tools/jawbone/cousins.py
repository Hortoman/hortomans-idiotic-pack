"""Three cousins of the Jawbone (his order, 2027-01-01: "make a broken femur spear version, one using his own missing arm and one that crawls without legs"). Same bones, same gaze, same mind (scripts/jawbone.js).
    thighbone   a thighbone of something far larger, snapped: he holds the shaft, the splinters are the point
    spare_arm   his left arm is off, and he hits you with it; elbow and wrist still swing
    legless     torn off below the hips; hauls himself along with the donkey's jaw, hooked into the ground
    python3 cousins.py moves [names]     /tmp/<name>.png        python3 cousins.py write [names]     out/<name>/"""
import sys
import jawbone as J
from jawbone import *
NAMES = ("thighbone", "spare_arm", "legless"); TINT = dict(thighbone=(.97, .95, .93), spare_arm=(1.0, .95, .90), legless=(.88, .79, .68)); GONE = ("armL", "foreL", "handL", "claw0", "claw1", "claw2", "claw3", "tip0", "tip1", "tip2", "tip3")
def spearpaint():
    def f(q):
        P = q.P - S0["weapon"]["head"]; z = -P[..., 2]; g, m = fb(P * (1, 1, .3), 1.9, 501, 3) - .5, fb(P, .8, 503, 2) - .5; cr = vein(P * (1, 1, .4), 2.4, 505); k = sm(cr, .024, .003); c = ramp(IVORYS, .62 + .5 * g + .22 * m); c = mix(c, (26, 16, 10), k * .8); c = mix(c, (26, 19, 15), np.exp(-((z - 0) / 3.2) ** 2) * .55)
        b = sm(z + 6 * g, 11, 20); c = mix(c, ramp(hx("140505", "2c0a07", "4a120c", "6a1c12"), .5 + 1.1 * g), b * .82); return c, .4 * g + .2 * m - .4 * k, .3 + .5 * b
    return paint_(f, 6, .1)
def spear(B):
    o = S0["weapon"]["head"]; p = spearpaint(); at = lambda x, y, z: o + V(x, y, -z)
    B.loft("weapon", [at(0, .2, -11), at(0, .1, -7), at(0, 0, 0), at(0, .2, 9), at(0, .1, 17)], [3.0, 2.1, 1.75, 1.85, 2.2], p, [2.6, 2.0, 1.75, 1.85, 2.1], sides=7, smooth=7, F=(0, 1, 0), dome=(.4, 0), solid=True)
    for s in (1, -1): B.loft("weapon", [at(s * 1.25, .3, -9.6), at(s * 1.5, -.3, -11.6), at(s * 1.35, -.9, -12.8)], [2.3, 2.7, 1.5], p, [2.6, 3.1, 1.8], sides=6, F=(0, 1, 0), dome=(.3, .8), solid=False)
    for x, y, L, w in ((.55, .5, 9.5, 1.35), (-.5, .45, 6.2, 1.2), (-.45, -.6, 4.0, 1.1), (.6, -.55, 3.0, 1.0), (0., .1, 11.5, .9)): B.loft("weapon", [at(x, y, 16.2), at(x * .9, y * .9, 16.2 + L * .5), at(x * .25, y * .3 + .15, 16.2 + L)], [w, w * .72, .12], p, [w * .7, w * .5, .1], sides=4, F=(x, y + .01, 0), solid=False)       # it broke along its grain
def stump(B):
    j = sinew_(); p = V(-8.3, 50.4, .6)
    for a, b in (((0, .4, 0), (-.9, -2.6, .5)), ((.5, 0, -.7), (.3, -3.4, -1.0)), ((.3, .1, .8), (.9, -2.0, 1.1))): a, b = p + V(*a), p + V(*b); B.loft("collarL", [a, (a + b) / 2, b], [1.1, .7, .15], j, sides=4, solid=False)
    B.loft("collarL", [p + V(.9, .9, 0), p + V(-.5, -.2, 0)], [2.0, 1.5], boned(.2), sides=6, dome=(.3, .6), solid=False)
def stubs(G):
    for s, n, L in ((1, "R", 8.5), (-1, "L", 4.2)):
        a = HIP * V(s, 1, 1); d = V(s * .10, -1, .03); p = boned(.34); G.loft("thigh" + n, [a + V(-s * .9, .8, 0), a + V(s * .6, -.5, 0), a + d * 2.6, a + d * L], [2.4, 2.9, 2.1, 1.9], p, [2.3, 2.4, 1.95, 1.8], sides=6, dome=(.8, 0))
        for x, z, l in ((.5, .4, 2.6), (-.5, .3, 1.5), (.1, -.6, 2.0)): b = a + d * (L - .3) + V(x, 0, z); G.loft("thigh" + n, [b, b + d * l * .5, b + d * l], [1.0, .7, .1], p, sides=4, solid=False)
def build(kind):
    S = skeleton(); B = Body((-18, -3, -30), (18, 76, 16), .55); G = Body((-12, -3, -12), (12, 42, 8), .55); head(B)
    if kind == "legless": body(B, Body()); stubs(G)
    else: body(B, G)
    spear(B) if kind == "thighbone" else weapon(B) if kind == "legless" else stump(B)
    B.prune(); G.prune(); B.paint(); G.paint(); B.quads += daggers("RL" if kind == "thighbone" else "R"); shrink(S, B); lift(S, B); B.quads += G.quads
    if kind != "thighbone": S.b.pop("dagL")          # one hand for the rib: the other is his club, or carries him
    if kind == "legless": [S.b.pop(n + s) for s in "RL" for n in ("foot", "shin")]
    if kind == "spare_arm":
        o, a = S["weapon"]["head"] + V(0, 0, 3.4), S["armL"]["head"].copy(); Q = rz(180) @ rx(90); f = lambda p: o + Q @ (p - a)
        for q in B.quads:
            if q.bone in GONE: q.o, q.eu, q.ev, q.n = f(q.o), Q @ q.eu, Q @ q.ev, Q @ q.n
        for n in GONE: b = S.b.pop(n); S.add(n, "weapon" if n == "armL" else b["par"], f(b["head"]), f(b["tail"]), tuple(Q @ b["F"][:, 2]))
    for q in B.quads:
        if q.bone not in ("eyeL", "eyeR"): q.tex = (q.tex * np.array(TINT[kind], np.float32)).astype(np.float32)
    print(kind, "never seen", unseen(S, B)); return S, B
if __name__ == "__main__":
    import cousinmoves; [cousinmoves.write(n, sys.argv[1] == "moves") for n in (sys.argv[2:] or NAMES)]
