"""A MOVE FROM A FILM OF A MAN. The owner showed it himself, twice, from two sides (2026-12-30); what is taken from him is the order and the beat, not the poses: his rig is not Humbaba's.
What the films say, in his own time (a throw of 2.7 s):   0.0 stands low and wide    0.3 the HAND goes behind him first, only then does the body follow it down    0.6 to 1.0 deep, still, he strains
    1.1 hips open    1.2 the shoulder    1.3 last of all the arm, low and far behind    1.45 past the front at the height of the chest    1.6 across him    1.8 the trunk falls after it, far over    2.1 the arm swings home by itself    2.5 up
A giant takes a third longer, the flayed one hardly.
    fling(M)   phases 1 and 2: he empties himself into his long hand and slings it in a swoop before him
    lump(M)    what lies in the hand, a bone of its own (`dung`): grows while he strains, gone when the hand opens. What flies is the fight's business (humbaba.js, sling)
python3 fling.py -> /tmp/moves"""
from basics import *
from flesh import mat, over, shade, hexs, fractal
from mesh import Body
BEAT = {1: dict(n=92, back=9, down=20, out=38, go=44, cross=50, low=57), 2: dict(n=74, back=7, down=15, out=29, go=34, cross=39, low=45)}
def muck(): return mat(lambda q: over(shade(hexs("140b04", "2c1a09", "4b3012", "6d4a1e", "94702f"), .44 + (fractal(q.P, 1.5, 611) - .5) * 1.5), (150, 128, 40), (np.clip(fractal(q.P, 2.6, 613) - .62, 0, 1) * 2.2)), 2.6, True)
def lump(M):
    Hd = M.B.hands["R"]; w = M.S["handR"]["head"]; a, b = unit(Hd.along), unit(Hd.back); s = unit(np.cross(a, b)); c = w + a * 6.0 * HS - b * 4.2 * HS; B = Body(); K = 15; pts, rad = [], []
    for i in range(K): u = i / (K - 1); r = 5.0 * (1 - .75 * u); t = u * 2 * math.pi * 2.3; pts.append(c + (a * math.cos(t) + s * math.sin(t)) * r - b * (8.0 * u - 1.5)); rad.append(3.1 * (1 - .45 * u) * (1 if i < K - 1 else .4))
    B.loft("dung", [tuple(p) for p in pts], rad, muck(), None, 6, tuple(-b), solid=False); B.paint(); return B, w
def held_lump(i, M):
    """how big it is in picture i: it comes in three pushes"""
    T = BEAT[M.phase]; d, o = T["down"], T["go"]; k = .42 * mj(i, d + 1, d + 3) + .28 * mj(i, d + 6, d + 8) + .30 * mj(i, d + 11, d + 13); return max(1e-3, k) if i <= o else 1e-3
def fling(M):
    T = BEAT[M.phase]; n, bk, dn, out, go, cr, lo = (T[k] for k in ("n", "back", "down", "out", "go", "cross", "low")); q = M.phase == 2; push = [dn + 1, dn + 6, dn + 11]
    st = lambda i: sum(math.exp(-(i - p) / 2.6) * (1 - math.exp(-(i - p) / .7)) for p in push if i > p)          # three pushes, each through the whole of him
    strain = [(i, (-1.5 + .25 * math.sin(i * 2.6), -1.4 - 1.7 * st(i), 13.5, -34 - 6 * st(i), 15, 3 + 1.1 * math.sin(i * 2.1))) for i in range(dn, out - 3, 2)]
    A = beast(M, n, [(bk, (-3, 9.5, 7, -14, 13, 4)), *strain, (out, (-3, 5, 8, -18, 6, 3)), (go - 1, (0, 9.4, 3, -14, -14, -2)), (cr, (4, 8, 0, -22, -36, -7)), (lo, (5, 3.4, -2, -37, -44, -9)), (lo + 7, (3, 4.4, 1, -31, -30, -5)), (n - 15, (0, 8.5, 6, -14, -6, 0))],
        [(bk, (-6, 12, 3)), (dn, (-16, 14, 5)), (out - 4, (-18, 15, 5)), (out + 1, (6, 26, 4)), (go, (2, 4, 0)), (cr, (-8, -26, -5)), (lo, (-16, -32, -6)), (lo + 9, (-12, -14, -2)), (n - 14, (-7, 0, 0))],
        [(bk - 1, (10, 34, 8)), (dn, (-6, 8, -8)), (dn + 4, (20, 0, 10)), (out - 4, (24, -4, 14)), (out + 2, (8, -8, -6)), (cr, (4, 20, -14)), (lo, (14, 34, -20)), (lo + 12, (6, 8, -8))], [(bk, 6), (dn + 1, 2), *[(p + 1, 20) for p in push], *[(p + 4, 5) for p in push], (out, 10), (go + 1, 44), (lo, 34), (lo + 12, 10)],
        dict(swing=[(bk, (128, -58, .66)), (dn, (166, -52, .52)), (out - 3, (168, -50, .52)), (out + 1, (166, -40, .82)), (go - 3, (132, -34, .98)), (go - 1, (92, -24, 1.02)), (go + 1, (44, -16, 1.03)), (go + 3, (4, -12, 1.03)), (cr, (-42, -10, .98)), (lo, (-52, -26, .92)), (lo + 8, (-38, -40, .86)), (lo + 16, (18, -56, .86)), (n - 9, (40, -56, .88))],
            palm=[(bk, (.3, .4, -.8)), (dn, (.3, .9, .2)), (out, (.3, .8, -.4)), (go - 1, (.9, .4, .1)), (go + 3, (.9, 0, .4)), (cr, (.4, -.5, .7)), (lo + 8, (.5, -.3, .8))], flex=[(dn, 26), (out, 22), (go - 1, 30), (go + 2, -30), (lo, -12)], fingers=[(bk, "claw"), (dn, "claw"), (go - 1, "claw"), (go + 1, "splay"), (lo + 4, "splay"), (lo + 15, "claw")]),
        dict(swing=[(bk, (30, -36, .74)), (dn, (22, -50, .78)), (out - 3, (20, -52, .80)), (out + 2, (62, -20, .92)), (go, (92, -8, .95)), (cr, (104, -14, .90)), (lo, (92, -10, .92)), (lo + 12, (50, -40, .8))], palm=[(dn, (0, -1, .2)), (go, (-.2, -.4, -1))], fingers=[(dn, "claw"), (out, "hook"), (go, "splay"), (lo + 12, "claw")]),
        fR=[(0, 3, ST["R"], 16, 0), (11 if not q else 9, n - 14, (-18, 9), 30, 5), (n - 4, 999, ST["R"], 16, 4)], fL=[(0, 8, ST["L"], -14, 0), (17 if not q else 14, out, (13, 1), -26, 5), (go + 1, n - 20, (13, -11), -6, 5), (n - 10, 999, ST["L"], -14, 4)], sharp=[(go, 5, .85)], thud=[(go + 2, .6), (lo, .5)])
    F0 = A.run(); rump = [F.at("hips", M.S["hips"]["head"] + (-2.5, -9, 12)) for F in F0]
    def under(i):
        """palm up, right under him: the hand is led there by where he sits, not the other way round"""
        al = unit(V(.72, .12, .30)); back = unit(V(-.05, -1, .25) - al * (al @ V(-.05, -1, .25))); return rump[i] - al * 6.0 * HS + V(0, -2.2, 0), al, back
    A.k["R"]["hold"] = [(dn - 4, out - 2, 7, 6, under)]; F = A.run(); tip = [hand_at(M, f, "R") for f in F]; B, w = getattr(M, "dung", None) or lump(M); M.dung = (B, w)
    ev = [dict(frame=2, what="belly")] + [dict(frame=p + 1, what="push") for p in push] + [dict(frame=go - 1 + k, what="sling", power=k + 1) for k in range(5)] + [dict(frame=lo + 5, what="mess")]
    def size(i): R, t = F[i].R["handR"], F[i].bones()["handR"][1]; k = held_lump(i, M); return R, t + R @ w * (1 - k), k
    x = done(M, F, "fling", (bk, out), [], plants=dict(R=A.k["feetR"], L=A.k["feetL"]), events=ev, open=(lo + 2, n - 10), more=lambda i: [(B.quads, {"dung": (size(i)[0] @ np.diag((size(i)[2],) * 3), size(i)[1])})] if size(i)[2] > .01 else [])
    x[1]["dung"] = lambda i: size(i) if size(i)[2] > .01 else None; return x
if __name__ == "__main__":
    import engine
    for ph in (1, 2):
        M = engine.cast(ph, True); M.phase = ph; stance(ph); F, x = fling(M); check(M, F, x); m = len(F)
        for y in (115, 200): look(M, F, x, out=f"fling{ph}_{y}", frames=[round(j * (m - 1) / 17) for j in range(18)], cols=6, W=330, H=260, sc=2.4, at=(0, 34, -14), yaw=y)
