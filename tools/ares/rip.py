"""The back of the Forgotten Abomination, made to open (his word, 2027-01-01, 20:04: "the back splits open", and his sketch: one long slit, a V between the shoulders seen from the front).
His hide is a mesh with an edge along the middle of the back, so it can really be parted there: what lies between that edge and a hinge on either side hangs on bones of its own (rip1 chest, rip2 belly, rip3 pelvis; l and r). Shut they do nothing. Below them lies a hollow with cut ribs, and the flaps are raw on the inside."""
from naked import *
from gore import wetmeat, meat_
import gore
Z0, Z1, WIDE = -25.5, 31., 9.6          # from where to where along the back, half as wide as this in the middle
SPAN = ((1, "chest", -25.5, -6.), (2, "belly", -6., 12.), (3, "pelvis", 12., 31.))
def half_(z): u = np.clip((z - (Z0 + Z1) / 2) / ((Z1 - Z0) / 2), -1, 1); return WIDE * (1 - np.abs(u) ** 2.2) ** .6
HY = lambda z, x: onback(z) - .055 * x * x          # the back, x from the middle: round
def deep(t):
    """raw, and the deeper the darker"""
    def f(q): c, *r = meat_(q, q.P); return (c * t, *r)
    return gore.paint_(f, 4., .05)
def bones(S):
    for i, par, a, b in SPAN:
        zc = (a + b) / 2; w = float(half_(zc))
        for n, s in (("l", 1), ("r", -1)): S.add(f"rip{i}_{n}", par, V(s * w, HY(zc, w), zc), V(s * w, HY(zc, w), zc + 4))
def rip(S, B, spines=()):
    """spines: the numbers of the faces of the sawn spines; they all stay on the left flap"""
    bones(S); spines = set(spines); n0 = len(B.quads); moved = 0
    for i, q in enumerate(B.quads):
        if q.bone not in ("chest", "belly", "pelvis"): continue
        c = q.o + (np.asarray(q.eu) + np.asarray(q.ev)) / 2; z = c[2]
        if i in spines: q.bone = f"rip{next((k for k, _, a, b in SPAN if z < b), 3)}_l"; continue
        if not Z0 < z < Z1 or abs(c[0]) > half_(z) or c[1] < HY(z, c[0]) - 6.5: continue
        q.bone = f"rip{next(k for k, _, a, b in SPAN if z < b)}_{'l' if c[0] > 0 else 'r'}"; moved += 1
    fa = flatargs
    for i, par, a, b in SPAN:
        st = np.linspace(a, b, 4)
        for z0, z1 in zip(st, st[1:]):
            w0, w1 = max(.2, half_(z0)), max(.2, half_(z1)); zc = (z0 + z1) / 2
            for n, s in (("l", 1), ("r", -1)):
                for u0, u1 in ((0., .5), (.5, 1.02)):          # the inner side of the flap
                    K = [V(s * w0 * u0, HY(z0, w0 * u0) - 1.5, z0), V(s * w0 * u1, HY(z0, w0 * u1) - 1.5, z0), V(s * w1 * u1, HY(z1, w1 * u1) - 1.5, z1), V(s * w1 * u0, HY(z1, w1 * u0) - 1.5, z1)]; m = sum(K) / 4; B.face(f"rip{i}_{n}", K, m + V(0, 4, 0), deep(.58), fa(m), 4., grow=.12)
                ring = ((1.05, -.6), (.92, -6.), (.52, -11.), (0., -13.))                                          # the hollow
                for (u0, d0), (u1, d1) in zip(ring, ring[1:]):
                    k0, k1 = w0 / WIDE, w1 / WIDE; p = lambda w, z, u, d, k: V(s * w * u, HY(z, w) + d * (.35 + .65 * k), z); K = [p(w0, z0, u0, d0, k0), p(w0, z0, u1, d1, k0), p(w1, z1, u1, d1, k1), p(w1, z1, u0, d0, k1)]; m = sum(K) / 4; B.face(par, K, m + V(s * 6, -6, 0), deep(.46 if d1 > -7 else .30 if d1 > -12 else .18), fa(m), 4., grow=.15)
    for z in (-14., -4., 7., 18.):                                                                                # ribs, broken off
        w = float(half_(z)); par = next(p for _, p, a, b in SPAN if z < b)
        for s in (1, -1): a = V(s * w * .98, HY(z, w) - 5.0, z); B.loft(par, [a, a + V(-s * 1.0, 2.9, -.5), a + V(-s * 3.0, 5.0 - .2 * abs(z) % 1, -.9)], [1.7, 1.4, .5], horn(5, .5, .9), sides=4, F=(0, 0, 1), dome=(0, .2), solid=False)
    print("rip:", moved, "faces of the hide on the flaps,", len(B.quads) - n0, "new"); return S, B
def open_(P, k, wave=0.):
    """k 0 shut, 1 wide open; the middle goes first"""
    for i, far in ((1, .96), (2, 1.), (3, .84)):
        for n, s in (("l", 1), ("r", -1)): P.turn(f"rip{i}_{n}", rz(-s * (118 * k * far + wave * (i - 2))))
    return P
if __name__ == "__main__":
    import naked, fight, pickle, chains; from PIL import Image
    from fight import *
    naked.head_ = lambda *a, **k: None
    S, B = naked.build(); B.paint(); F = fight.sets(1., {}) if False else None; r = fight.die(1)[0][-1]; Ps = []
    for k in (0., .35, 1.): P = fight.draw(S, [r])[0]; Ps.append(open_(P, k))
    o = Image.new("RGB", (560 * 3, 420 * 3))
    for j, P in enumerate(Ps):
        for i, (y, p) in enumerate(((180, 12), (138, 32), (90, 55))): shot(B, P, "/tmp/_r.png", y, p, 5.2, 560, 420, (0, 22, 0)); o.paste(Image.open("/tmp/_r.png").convert("RGB"), (560 * i, 420 * j))
    o.save("/tmp/rip.png")
