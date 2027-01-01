"""His order (2027-01-01): "Make all skeletons capable of throwing their weapon and then do the rib thing, using them as daggers".
    throw            the weapon leaves the hand at FREE (from there scripts/evil_skeleton.js flies a thing of its own)
    tear             he digs into his own chest and pulls the rib out, sideways (RIP; who has two free hands does it twice)
    d_...            everything he does that looks different with ribs in his fists; whatever is not here he does as before
The rib is there twice, in the chest and in the fist; the script says which of the two is seen (qol:arms: 0 weapon, 1 nothing, 2 one rib, 3 two).
    python3 ribs.py [jawbone|thighbone|spare_arm|legless]      /tmp/ribs_<kind>.png"""
import math, sys
from copy import deepcopy
import numpy as np
import jawbone as J, jawmoves as M
from ik import between, rx, ry, rz, V, unit
from jawmoves import hold, open_, S1, sm_, FPS
THROW_END, FREE, TEAR2, TEAR1, RIP, STAB_END, STAB, PLUNGE_END = 28, 14, 44, 28, (12, 27), 30, (7, 13), 36          # ticks; the script knows them
dag = hold                                                                              # both fists: where the rib points, where the knuckles look
def rest(P, left=False):
    """everything that hangs on a hand, once the hand has been moved"""
    for n in P.S.names():
        if n in ("weapon", "dagR", "dagL") or n in ("armL", "foreL", "handL") and P.S["armL"]["par"] == "weapon": P.turn(n)
    for i in range(4): P.turn(f"claw{i}", rz(72 if left else 8 + 6 * (i % 2))); P.turn(f"tip{i}", rz(80 if left else 20))
    return P
def arm(P, n, off, d, t, pole=(1.3, -.5, .5)):
    """one arm, its wrist seen from its shoulder; only the turn of the chest to the side goes with it"""
    s = 1 if n == "R" else -1; f = P.R["chest"] @ V(0, 0, -1); g = math.degrees(math.atan2(-f[0], -f[2])); Y = ry(g * .6); m = V(s, 1, 1); P.limb(("arm" + n, "fore" + n), P.seat("arm" + n) + Y @ (V(*off) * m), Y @ (V(*pole) * m)); P.world("hand" + n, Y @ dag(tuple(V(*d) * m), tuple(V(*t) * m))); return P
def over(poses, fR, fL=None):
    """the same legs, back and skull as with the weapon, other arms. fR, fL: share of the clip -> what arm() wants"""
    out = []
    for i, p in enumerate(poses):
        p = deepcopy(p); u = i / len(poses); arm(p, "R", *fR(u))
        if fL: arm(p, "L", *fL(u))
        out.append(rest(p, bool(fL)))
    return out
def walker(S, m, two):
    k0 = dict(wr=(12.5, 25.5, -7), R=M.LIMPR); E0 = dict(hip=(.6, -3.2, 0), hipr=(-7, 0, 0), trunk=(-15, 0, -3), fl=(-4.2, 3, -3), fr=(4.4, 3, 3), **k0); spear = M.KIND == "spear"
    def once(K, n, left=False): return [rest(p, left) for p in M.keys(S, K, n + 1)], n / FPS, False
    # the throw: dragged up behind him, a whole body bent back like a bow, and over the front leg
    back = dict(hip=(1.6, -4.5, 5), hipr=(8, -34, 0), trunk=(16, -40, -6), head=(0, 0, 16), jaw=22, wr=(15.5, 62, 15), R=hold((.10, .10, -1), (0, -1, -.1)) if spear else hold((.25, .45, .86), (.1, .88, -.46)), wl=(-9, 47, -22), L=open_((.1, .2, -1), (.3, -1, 0)), flat=1., out=(1.3, -.3, .4), fl=(-5, 7, -7), fr=(6, 3, 6), tl=-10)
    go = dict(hip=(-.3, -5.5, -8), hipr=(-12, 14, 0), trunk=(-14, 24, 0), head=(0, 0, -6), jaw=34, wr=(7.5, 62, -24), R=hold((0, .05, -1), (0, -1, -.05)) if spear else hold((-.05, .62, -.78), (0, -.78, -.62)), wl=(-13, 30, 3), L=M.LIMP, flat=0., fl=(-5, 3, -14), tl=0, fr=(5.5, 4, 8), tr=42)
    throw = once({0: {}, 4: dict(hip=(1.6, -6, 2), hipr=(-4, -24, 0), trunk=(-14, -30, -6), jaw=3, head=(0, 0, 10), wr=(16, 34, 12), R=hold((.5, -.35, .8), (.2, -.8, -.5))), 9: back, 11: {**back, "jaw": 30, "trunk": (20, -43, -7)}, FREE: go, 17: dict(hip=(-.8, -8, -10), hipr=(-16, 22, 0), trunk=(-34, 32, 2), wr=(-3, 33, -28), R=hold((-.5, -.7, -.5), (-.3, -.3, .9)), jaw=16), 21: dict(head=(0, 0, 12), jaw=8), THROW_END: E0}, THROW_END)
    # the tear: fingers in between his own ribs, a jerk, and it comes; he does not even look at it
    gR, gL = dict(wr=(10.5, 46.5, -9.5), R=hold((-.75, .25, -.55), (-.55, .05, .8)), out=(1.6, -.5, .2)), dict(wl=(-10.5, 46.5, -9.5), L=hold((.75, .25, -.55), (.55, .05, .8)))
    yR, yL = dict(wr=(22.5, 44, -10), R=hold((.55, .45, -.7), (.8, -.2, .5)), hipr=(-6, -10, 0), trunk=(-4, -26, -8), head=(0, 0, -14), jaw=34), dict(wl=(-22.5, 44, -10), L=hold((-.55, .45, -.7), (-.8, -.2, .5)), hipr=(-6, 10, 0), trunk=(-4, 26, 8), head=(0, 0, 16), jaw=34)
    G = dict(hip=(.3, -5.0, -1), hipr=(-10, -4, 0), trunk=(-22, -4, -3), head=(0, 0, 7), jaw=9, wr=(15.5, 31.5, -13), R=dag((-.22, .12, -1), (0, -1, -.12)), fl=(-5.2, 3, -6), fr=(5.6, 3, 4), out=(1.5, -.3, .5), tr=10)
    if two: G.update(wl=(-15.5, 31.5, -13), L=dag((.22, .12, -1), (0, -1, -.12)))
    K = {0: E0, 5: {**gR, "trunk": (-20, 6, 2), "head": (-6, 0, 4), "jaw": 4}, 8: dict(wr=(9.3, 46.5, -8), trunk=(-23, 8, 3), jaw=2), 10: dict(wr=(9.2, 46.8, -8), trunk=(-20, 10, 3)), RIP[0]: yR, 15: {**yR, "jaw": 20, "wr": (21, 41, -12)}}
    if two: K.update({20: {**gL, "wr": (17, 33, -11), "R": G["R"], "trunk": (-20, -6, -2), "hipr": (-8, 0, 0), "head": (-6, 0, 4), "jaw": 4}, 25: dict(wl=(-9.2, 46.8, -8), trunk=(-21, -10, -3), jaw=2), RIP[1]: yL, 30: {**yL, "jaw": 20, "wl": (-21, 41, -12)}, 37: {**G, "jaw": 24, "head": (0, 0, -4)}, TEAR2: G})
    else: K.update({21: {**G, "jaw": 24, "head": (0, 0, -4)}, TEAR1: G})
    tear = once(K, TEAR2 if two else TEAR1)
    if two:
        for i, p in enumerate(tear[0]):                                                 # the left fist closes round it
            for c in range(4): u = sm_(i, 20, 25); p.turn(f"claw{c}", rz(8 + 64 * u)); p.turn(f"tip{c}", rz(20 + 60 * u))
    # one rib, the other, and everything he weighs behind each
    sR, sL = dict(wr=(3.5, 45, -36), R=dag((-.06, -.06, -1), (0, -1, .06))), dict(wl=(-3.5, 43, -36), L=dag((.06, -.06, -1), (0, -1, .06))); cR, cL = dict(wr=(17, 40, 7), R=dag((0, .05, -1), (0, -1, -.05))), dict(wl=(-17, 40, 7), L=dag((0, .05, -1), (0, -1, -.05)))
    first = dict(hip=(-.2, -6.5, -9), hipr=(-14, 16, 0), trunk=(-20, 28, 0), head=(0, 0, -4), jaw=30, fl=(-5, 3, -15), tr=34, **sR, **(cL if two else {})); second = dict(hip=(.4, -7.5, -12), hipr=(-14, -12, 0), trunk=(-22, -26, 0), jaw=34, fl=(-5, 3, -18), tr=44, **(dict(**cR, **sL) if two else {}))
    if not two: second.update(hipr=(-14, 18, 0), trunk=(-24, 32, 0), **{**sR, "wr": (3, 38, -37)})
    mid = {} if two else {10: dict(hip=(0, -6.5, -8), hipr=(-12, -4, 0), trunk=(-18, -6, 0), jaw=12, **cR)}
    stab = once({0: G, 4: dict(hip=(1.2, -5.5, 2), hipr=(-6, -22, 0), trunk=(-14, -26, -3), head=(0, 0, 18), jaw=3, **cR, **(dict(wl=(-13, 36, -18)) if two else {})), STAB[0]: first, **mid, STAB[1]: second, 16: {**second, "jaw": 12}, 22: dict(head=(0, 0, 12), jaw=7, hip=(.4, -6, -7)), STAB_END: G}, STAB_END, two)
    d = dict(throw=throw, tear=tear, d_light=stab)
    if two:                                                                             # both at once, from above, and his weight after them
        up = dict(hip=(.4, -1.5, 3), hipr=(10, 0, 0), trunk=(26, 0, 0), head=(0, 0, 12), bow=J.BOW + 3, jaw=32, wr=(8, 71, 2), R=dag((-.1, -.25, -.97), (.1, .96, -.25)), wl=(-8, 71, 2), L=dag((.1, -.25, -.97), (-.1, .96, -.25)), fl=(-4.8, 3, -7), fr=(5.4, 3, 5), tr=10, out=(1.4, 0, .5)); dn = dict(hip=(.2, -15, -13), hipr=(-30, 0, 0), trunk=(-34, 0, 0), head=(0, 0, 4), bow=J.BOW - 2, jaw=36, wr=(5.5, 27, -32), R=dag((-.1, -.72, -.69), (.1, .69, -.72)), wl=(-5.5, 27, -32), L=dag((.1, -.72, -.69), (-.1, .69, -.72)), fl=(-5.4, 3, -16), fr=(5.8, 3.6, 9), tr=58)
        d["d_heavy_up"] = once({0: G, 4: dict(hip=(.5, -8, -1), trunk=(-28, 0, 0), jaw=3, wr=(14, 26, -3), wl=(-14, 26, -3)), 7: dict(hip=(.4, -4, 2), trunk=(4, 0, 0), wr=(16, 50, 2), wl=(-16, 50, 2), jaw=18), 10: up}, 10, True)
        d["d_heavy_down"] = once({0: up, 3: {**up, "trunk": (33, 0, 0), "jaw": 44, "head": (0, 0, -8), "tr": 24}, 5: dict(hip=(.3, -5, -7), hipr=(-14, 0, 0), trunk=(-4, 0, 0), wr=(7, 60, -20), wl=(-7, 60, -20), fl=(-5.2, 6, -14), tr=40), 7: dn, 10: {**dn, "jaw": 12}, 18: {**dn, "jaw": 8, "head": (0, 0, 14)}, 22: dict(head=(0, 0, -10), jaw=18), 29: dict(hip=(.4, -8, -6), hipr=(-14, 0, 0), trunk=(-28, 0, 0), wr=(13, 29, -20), wl=(-13, 29, -20), jaw=8, head=(0, 0, 8), fl=(-5.2, 3, -10), tr=22), PLUNGE_END: G}, PLUNGE_END, True)
    else:
        for c in ("heavy_up", "heavy_down"): d["d_" + c] = ([rest(deepcopy(p)) for p in m[c][0]], *m[c][1:])
    # on the way: run with the arms torn back, near you with both ribs in front
    fr = lambda a, b, d_, t: (lambda u: ((a[0] + b[0] * S1(u), a[1] + b[1] * S1(u, .2), a[2] + b[2] * S1(u, .1)), d_, t)); fl = lambda a, b, d_, t: (lambda u: ((a[0] + b[0] * S1(u, .5), a[1] + b[1] * S1(u, .7), a[2] + b[2] * S1(u, .6)), d_, t)); fw = ((-.22, .12, -1), (0, -1, -.12)); bk = ((.35, -.55, .75), (0, -.8, -.6))
    for c, a, b, q in (("idle", (6.5, -21.5, -9), (.5, .5, .7), fw), ("walk", (5.5, -22.5, -7), (.4, .6, 3.2), fw), ("stalk", (7.5, -17.5, -13), (.8, .7, 1.2), fw), ("run", (9.5, -15, 15.5), (.8, 1.2, 2.5), bk)): d["d_" + c] = (over(m[c][0], fr(a, b, *q), fl(a, b, *q) if two else None), *m[c][1:])
    return d
def crawler(S, m):
    """on his belly he throws, tears and stabs with the one arm, the other carries him; and he hauls himself along with the rib as he did with the jaw"""
    import cousinmoves as N
    def once(K, n): return [rest(p) for p in N.lkeys(S, K, n + 1)], n / FPS, False
    up = dict(wl=(-9.5, 2.2, -7), poll=(-1., .2, .9)); E0 = dict(sh=14, arch=10, wr=(12, 3.6, -16), R=hold((.3, .1, -1), (0, -1, -.1)), polr=(1.3, .8, .5))
    back = dict(sh=22.5, arch=20, pz=8, yaw=-30, roll=-8, head=(0, 0, 14), jaw=24, wr=(17, 38, 8), R=hold((.25, .45, .86), (.1, .88, -.46)), polr=(1.4, -.3, .4), **up)
    throw = once({0: {}, 4: dict(sh=14, yaw=-16, wr=(15, 14, -8), R=hold((.5, -.1, .85), (-.1, -.9, -.3)), jaw=3), 9: back, 11: {**back, "jaw": 32, "yaw": -33}, FREE: dict(sh=20, arch=8, yaw=14, roll=4, head=(0, 0, -6), jaw=34, wr=(8, 33, -28), R=hold((-.05, .62, -.78), (0, -.78, -.62))), 17: dict(sh=13, yaw=26, wr=(1, 9, -30), R=hold((-.5, -.5, -.7), (-.3, -.5, .8)), jaw=16), THROW_END: {**N.CREST, **E0}}, THROW_END)
    g = dict(sh=19, arch=16, pz=9, head=(-6, 0, 4), jaw=4, yaw=8, wr=(8.6, 15.5, -9.5), R=hold((-.75, .25, -.55), (-.55, .05, .8)), polr=(1.6, -.4, .3), **up); y = dict(wr=(22, 18, -14), R=hold((.55, .45, -.7), (.8, -.2, .5)), yaw=-26, roll=-10, head=(0, 0, -14), jaw=34); home = dict(wr=(10.5, 9.5, -20.), R=dag((0, -.86, -.5), (0, -.5, .86)))
    tear = once({0: {**N.CREST, **E0}, 6: g, 9: dict(wr=(8.2, 15.5, -8.6), jaw=2, yaw=10), RIP[0]: y, 15: {**y, "jaw": 20}, 21: dict(yaw=0, roll=0, head=(0, 0, -4), jaw=24, wr=(14, 14, -24), R=dag((-.2, .1, -1), (0, -1, -.1))), TEAR1: {**N.CREST, **home}}, TEAR1)
    cock = dict(sh=17, arch=10, yaw=-24, roll=-5, jaw=3, head=(0, 0, 18), wr=(17, 14, -2), R=dag((0, .05, -1), (0, -1, -.05)), polr=(1.4, .1, .6), **up); hit = dict(sh=14, yaw=18, roll=4, pz=5, jaw=32, head=(0, 0, -4), wr=(4, 12, -38), R=dag((-.06, -.02, -1), (0, -1, .02)), st=(20, -14))
    stab = once({0: {**N.CREST, **home}, 4: cock, STAB[0]: hit, 10: {**cock, "yaw": -10, "jaw": 12, "pz": 5}, STAB[1]: {**hit, "pz": 2, "yaw": 22, "wr": (3, 9, -41)}, 17: dict(jaw=10), 24: dict(sh=13, yaw=6, wr=(9, 10, -28), pz=7), STAB_END: {**N.CREST, **home}}, STAB_END)
    d = dict(throw=throw, tear=tear, d_light=stab)
    for c in ("heavy_up", "heavy_down"): d["d_" + c] = ([rest(deepcopy(p)) for p in m[c][0]], *m[c][1:])
    for c in ("idle", "walk", "run", "stalk"):
        Q = []
        for p in m[c][0]: p = deepcopy(p); f = p.R["chest"] @ V(1, 0, 0); p.world("handR", ry(math.degrees(math.atan2(-f[2], f[0])) * .6) @ home["R"]); Q.append(rest(p))
        d["d_" + c] = (Q, *m[c][1:])
    return d
def add(S, m, kind): m.update(crawler(S, m) if kind == "legless" else walker(S, m, kind != "spare_arm"))
def reach(S, m):
    """how far the point of the rib is in front of him when it arrives, in blocks"""
    f = lambda k, i: round(float(max(-m[k][0][i].at(b, S[b]["head"] + V(0, 2, -14))[2] for b in ("dagR", "dagL") if b in S.b)) * M.SCALE / 16, 2); return dict(light=[f("d_light", i) for i in STAB], heavy=f("d_heavy_down", 7))
def shown(quads, arms, kind):
    """as qol:arms says"""
    gone = {"dagR"} * (arms < 2) if False else set(); gone |= ({"dagR"} if arms < 2 else {"ribR"}) | ({"dagL"} if arms < 3 else {"ribL"})
    if arms: gone |= {"weapon"} | ({"armL", "foreL", "handL", *(a + str(i) for a in ("claw", "tip") for i in range(4))} if kind == "spare_arm" else set())
    return [q for q in quads if q.bone not in gone]
if __name__ == "__main__":
    import cousins as C, cousinmoves as N
    from mesh import scene; from PIL import Image
    fl = lambda x, z: np.stack([86 + 8 * ((np.floor(x / 16) + np.floor(z / 16)) % 2)] * 3, -1)
    for kind in sys.argv[1:] or ("jawbone",) + C.NAMES:
        if kind == "jawbone": M.KIND = "jaw"; M.PTS = N.JAWPTS; S, B = J.build(); m = M.moves(S)
        else: S, B = C.build(kind); m = N.moves(S, kind)
        add(S, m, kind); low = kind == "legless"; two = "dagL" in S.b; full = 3 if two else 2; print(kind, "faces", len(B.quads), "reach", reach(S, m), "missed", {k: round(max(max(p.miss.values(), default=0) for p in v[0]), 1) for k, v in m.items() if k[:2] == "d_" or k in ("throw", "tear")})
        pic = lambda c, i, a, y=215: scene(shown(B.quads, a, kind), m[c][0][i].bones(), y, 8, 4.9, 300, 380, (0, 14 if low else 33, -5), fl, 2, (96, 98, 98), fog=(90, 60))
        rows = [[pic("throw", i, 0 if i < FREE else 1) for i in (2, 5, 9, 12, 14, 15, 17, 20, 28)], [pic("tear", i, 1 if i < RIP[0] else 2 if i < RIP[1] or not two else 3) for i in ((3, 8, 12, 16, 22, 25, 27, 33, 44) if two else (3, 6, 9, 11, 12, 14, 18, 22, 28))], [pic("d_light", i, full) for i in (0, 3, 5, 7, 9, 11, 13, 18, 30)], [pic(c, i, full, y) for c, i, y in (("d_heavy_up", 5, 215), ("d_heavy_up", 10, 215), ("d_heavy_down", 5, 215), ("d_heavy_down", 7, 215), ("d_heavy_down", 24, 215), ("d_idle", 0, 205), ("d_walk", 4, 235), ("d_run", 3, 235), ("d_stalk", 4, 205))]]
        Image.fromarray(np.concatenate([np.concatenate(r, 1) for r in rows], 0)).save(f"/tmp/ribs_{kind}.png")
