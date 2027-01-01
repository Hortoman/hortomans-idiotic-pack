"""Marrow (his order, 2027-01-01): the same five kinds, burnt to chalk, the fire still in the cracks. Everything they do comes from the files of the Evil Fucking Skeleton; here is only what is different:
    burn      the paint: chalk, soot and glowing cracks over what is painted already; `shine` makes the cracks light up in the dark
    imp       instead of the jaw: a small one of the Legs, held by one ankle. "it is not happy by the arrangement": it kicks and shouts in every clip (`life`)
    blow      the thighbone is hollow: to the mouth, and three burning splinters fly out of it
    crumble   how he falls apart into embers
    python3 marrow.py look [kinds]   /tmp/marrow_<kind>.png        python3 marrow.py write [kinds]   out/marrow/<kind>/"""
import json, math, sys
import numpy as np
import jawbone as J, jawmoves as M, cousins as C, cousinmoves as N, extras as E, ribs, mocks
from jawbone import *
from ik import rx, ry, rz, between, V, unit
from jawmoves import hold, open_, S1, sm_, FPS
KINDS = ("jawbone", "thighbone", "spare_arm", "legless", "legs"); BLOW_END, PUFFS, CRUMBLE = 44, (18, 23, 28), 36
EMBER = hx("2a0602", "7a1606", "d8430c", "ff8a1e", "ffd25a")
# ---- paint
def burn(quads, seed=900):
    """over the finished paint. Light and dark of the old one stay, its colours go; cracks run on from face to face, because they are cut out of space and not out of the sheet. All texels at once: face by face it took a quarter of an hour"""
    Ps, Ls, cut = [], [], [0]
    for q in quads: ni, nj = q.tex.shape[:2]; a, b = (np.arange(ni) + .5) / ni, (np.arange(nj) + .5) / nj; Ps.append((q.o + a[:, None, None] * q.eu + b[None, :, None] * q.ev).reshape(-1, 3)); Ls.append(np.nan_to_num(q.tex[..., :3]).mean(-1).ravel() / 255.); cut.append(cut[-1] + ni * nj)
    P, L = np.concatenate(Ps), np.concatenate(Ls); eye = np.repeat([q.bone in ("eyeR", "eyeL") for q in quads], np.diff(cut)); far = lambda f, n=65536: np.concatenate([np.asarray(f(P[i:i + n]), np.float32) for i in range(0, len(P), n)])
    g, m, heat, spot = far(lambda p: fb(p, 4.5, seed, 3)) - .5, far(lambda p: fb(p, .9, seed + 1, 2)) - .5, sm(far(lambda p: fb(p, 9., seed + 4, 2)), .36, .60), far(lambda p: fb(p, 1.8, seed + 6, 2)); big, small = far(lambda p: vein(p, 4.2, seed + 2)), far(lambda p: vein(p, 2.0, seed + 3))
    c = ramp(hx("0e0b09", "2c2723", "625a53", "a79f95", "d9d3c8", "f1ede4"), .10 + .92 * L + .85 * g + .22 * m); k1, k2 = sm(big, .030, .008), sm(small, .022, .006) * sm(heat, .55, .95); near = np.maximum(sm(big, .11, .02), .6 * sm(small, .07, .015) * heat); c = mix(c, (20, 14, 11), near * .82)
    k = np.maximum(k1 * (.25 + .75 * heat), k2); c = mix(c, ramp(EMBER, .30 + .62 * k * (.45 + .55 * heat) + .25 * m), sm(k, .18, .45)); deep = sm(L, .10, .03) * heat * sm(spot, .58, .68); c = mix(c, ramp(EMBER, .30 + .45 * deep), deep * .9)          # and where nobody has looked it still burns
    e = mix(ramp(hx("060302", "1a0a05", "3a1408"), L * 1.6), ramp(EMBER, .55 + .5 * L), sm(L, .40, .62)); c = np.where(eye[:, None], e, c)          # his stare burns too
    for q, i, j in zip(quads, cut, cut[1:]):
        if q.bone in ("eyeR", "eyeL") and q.res <= 7: continue                          # the eyes the small one does not have stay white
        t = q.tex; n = np.asarray(c[i:j], np.float32).reshape(*t.shape[:2], 3); n[np.isnan(t[..., 0])] = np.nan; q.tex = np.concatenate([n, t[..., 3:]], -1).astype(np.float32) if t.shape[-1] > 3 else n
def shine(out, n):
    """entity_emissive_alpha: less alpha, more light of its own. The brighter the ember, the less it cares for the night"""
    from PIL import Image
    f = out / f"{n}.png"; im = np.array(Image.open(f).convert("RGBA")); r, g, b = (im[..., i].astype(int) for i in range(3)); hot = (im[..., 3] > 0) & (r > 110) & (r - b > 75) & (r > g * 1.18); im[..., 3][hot] = np.clip(215 - (r[hot] - 110) * 1.05, 62, 215); Image.fromarray(im).save(f, optimize=True); return round(100 * hot.sum() / max(1, (im[..., 3] > 0).sum()), 1)
# ---- the small one
IMP = np.array([(0, -3.4, -22.), (0, 0, -26.2), (0, -3.0, -18.), (-2.6, -2.5, -13.)]); HIPZ = -16.2
def impface():
    o = S0["weapon"]["head"]; bp = boned(.62)
    def f(q):
        P = q.P - o; c = bp(q); x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; front = sm(y, .6, 1.6); eye_ = sm(np.hypot((x - 1.45) / 1.15, (z + 22.3) / 1.25), 1.05, .75) * front; nose = sm(np.hypot(x / .55, (z + 20.3) / .8), 1.1, .7) * front; c = mix(c, (4, 2, 1), np.maximum(eye_, nose)); spark = sm(np.hypot((x - 1.35) / .42, (z + 22.2) / .42), 1.1, .6) * front; c = mix(c, (255, 190, 70), spark); teeth = sm(z, -19.6, -19.2) * sm(z, -18.3, -18.6) * front; return mix(c, ramp(hx("1a120c", "d8cfbf"), .5 + .9 * np.sin(P[..., 0] * 5.2)), teeth * .9)
    return mat(f, 6.5, True)
def imp(B):
    """his legs are as long as the jaw was; the skull hangs at the far end and looks up, whoever drags it"""
    o = S0["weapon"]["head"]; at = lambda x, y, z: o + V(x, y, z); p, face_ = boned(.6), impface()
    leg = lambda b, a, k, h, s: (B.loft(b[0], [h, (h + k) / 2, k], [1.5, 1.05, 1.35], p, sides=5, dome=(.5, .3)), B.loft(b[1], [k, (k + a) / 2, a], [1.25, .8, 1.0], p, sides=5, dome=(.4, .3)))
    leg(("weapon", "weapon"), at(0, -.1, -1.2), at(.9, 1.2, -8.4), at(1.1, -.2, HIPZ + .6), 1); B.loft("weapon", [at(0, .2, -1.0), at(0, .1, 1.6), at(0, 1.1, 4.4)], [1.2, 1.7, 2.3], p, [1.3, 1.1, .5], sides=5, dome=(.3, .2))
    leg(("wleg", "wshin"), at(-4.6, -3.6, -6.4), at(-3.6, -1.6, -11.6), at(-1.1, -.2, HIPZ), -1); B.loft("wshin", [at(-4.6, -3.6, -6.6), at(-4.9, -4.0, -4.9), at(-5.0, -2.2, -3.4)], [1.1, 1.5, 2.0], p, [1.1, 1.0, .5], sides=5, dome=(.3, .2))
    B.loft("weapon", [at(0, -.6, HIPZ + .9), at(0, -.5, HIPZ - .8), at(0, -.4, HIPZ - 2.2)], [2.4, 3.0, 2.2], J.sinew_(), [1.5, 1.6, 1.6], sides=6, dome=(.5, .2))
    B.loft("weapon", [at(0, .1, -18.1), at(0, .3, -19.4), at(0, .1, -21.2), at(0, -.3, -23.4), at(0, -.3, -25.2), at(0, -.2, -26.1)], [2.3, 2.9, 3.35, 3.5, 2.7, 1.3], face_, [1.9, 2.3, 2.9, 3.2, 2.5, 1.2], sides=9, F=(0, 1, 0), dome=(.1, .7))
    B.loft("wjaw", [at(0, -.3, -18.6), at(0, 1.2, -17.3), at(0, 2.4, -17.0)], [2.3, 2.2, 1.5], p, [1.1, .9, .7], sides=6, F=(0, .3, 1), dome=(.2, .3), solid=False)
IMPB = (("wjaw", "weapon", (0, -.6, -18.9), (0, 2.4, -17.0)), ("wleg", "weapon", (-1.1, -.2, HIPZ), (-3.6, -1.6, -11.6)), ("wshin", "wleg", (-3.6, -1.6, -11.6), (-4.6, -3.6, -6.4)))
def skeleton_():
    S = SKEL()
    for n, par, a, b in IMPB: o = S0["weapon"]["head"]; S.add(n, par, o + V(*a), o + V(*b), (1, 0, 0))
    return S
SKEL = J.skeleton
def build(kind):
    """the body of that kind, made as it always is, with other things in the hand, and then the fire"""
    if kind == "legs": S, B = E.build_legs(); burn(B.quads, 940); return S, B
    held = kind in ("jawbone", "legless"); keep = J.weapon, J.skeleton, C.weapon, C.skeleton
    if held: J.weapon = C.weapon = imp; J.skeleton = C.skeleton = skeleton_
    try: S, B = J.build() if kind == "jawbone" else C.build(kind)
    finally: J.weapon, J.skeleton, C.weapon, C.skeleton = keep
    burn(B.quads, 900 + 10 * KINDS.index(kind)); return S, B
# ---- moves
def life(S, m):
    """it kicks and it shouts, in everything he does; where the blow is, it is flung out straight"""
    for k, (P, sec, loop) in m.items():
        n = len(P); c = max(1, round(sec * 2.2)); d = max(1, round(sec * 3.1)); hard = k in ("light", "heavy_down", "throw")
        for i, p in enumerate(P): u = i / (n if loop else 44.); w, x = S1(c * u) if loop else S1(u * 4.8), S1(d * u, .2) if loop else S1(u * 6.8, .2); a = .35 if hard else 1.; p.turn("wjaw", rx(-(20 + 20 * x))); p.turn("wleg", rx(-12 + 38 * w * a) @ ry(-10 + 14 * x * a)); p.turn("wshin", rx(24 + 34 * S1(c * u if loop else u * 4.8, -.22) * a))
def blow(S):
    """a hollow bone with fire in it: he sets it to his teeth, the skull goes back, and three times everything he has where lungs were"""
    K0 = {}; mouth = dict(hip=(.4, -3.6, 2), hipr=(-2, 4, 0), trunk=(-4, 6, 0), head=(2, 0, 3), bow=J.BOW - 2, jaw=12, wr=(1.9, 61.6, -21), R=hold((-.03, .03, -1), (0, -1, -.03)), wl=(-2.3, 61.0, -24), L=open_((.55, .35, -.75), (.5, .6, .5)), flat=0., out=(1.5, -.5, .1), fl=(-5, 3, -7), fr=(5.4, 3, 5))
    K = {0: {}, 5: dict(hip=(1, -5, 1), trunk=(-16, -14, -5), wr=(13, 40, -10), R=hold((.3, .5, -.8), (.2, -.85, -.5)), wl=(-8, 44, -18), jaw=3), 11: mouth, 15: {**mouth, "trunk": (14, 4, 0), "hip": (.4, -3, 4), "head": (9, 0, 3), "jaw": 16, "wr": (1.9, 64.5, -17.5), "wl": (-2.3, 64, -21)}}
    for t in PUFFS: K[t] = {**mouth, "trunk": (-12, 7, 0), "hip": (.3, -4.6, -2), "jaw": 5, "head": (-2, 0, 3), "wr": (1.9, 60.0, -25), "wl": (-2.3, 59.5, -28)}; K[t + 3] = {**mouth, "trunk": (2, 5, 0), "jaw": 13}
    K[36] = dict(hip=(1, -4, 0), trunk=(-18, -10, -6), wr=(14, 33, -12), R=hold((.5, -.3, -.8), (.2, -.9, .4)), wl=(-9, 30, -12), L=M.LIMP, jaw=8); K[BLOW_END] = {**M.REST}
    return M.keys(S, K, BLOW_END + 1), BLOW_END / FPS, False
def crumble(S, start):
    """from the skull down the joints let go; it lies there for a breath, and then there is only ash, and that is gone too"""
    names = [n for n in reversed(E.ORDER) if n in S.b]; lie = E.heap(S); out = []
    for t in range(CRUMBLE + 1):
        P = J.Pose(S)
        for i, n in enumerate(names):
            s = 9. * i / (len(names) - 1); u = min(1., max(0., (t - s) / 8.)); f = u * u; a, b = start.H[n], lie.H[n]; g = .55; h = a * (1 - u) + V(a[0] * g + b[0] * (1 - g), b[1], a[2] * g + b[2] * (1 - g)) * u; h[1] = a[1] * (1 - f) + b[1] * f - 9. * sm_(t, 19, CRUMBLE); P.H[n] = h; P.R[n] = between(start.R[n], lie.R[n], u)
        out.append(E.rest_of(P, names))
    return out, CRUMBLE / FPS, False
def moves(S, kind):
    if kind == "legs": m = E.leg_moves(S); m["crumble"] = crumble(S, m["idle"][0][0]); return m
    held = kind in ("jawbone", "legless"); rest_, crest = M.REST["R"], N.CREST["R"]; jaw = N.JAWPTS
    try:
        if held: N.JAWPTS = IMP
        if kind == "jawbone": M.KIND = "jaw"; M.PTS = N.JAWPTS; M.REST["R"] = M.scrape(M.REST["wr"], 14); m = M.moves(S)
        else:
            if held: M.KIND = "jaw"; M.PTS = IMP; N.CREST["R"] = M.scrape(N.CREST["wr"], 186)
            m = N.moves(S, kind)
        mocks.add(S, m, kind); ribs.add(S, m, kind); mocks.ribbed(S, m, kind); E.add(S, m, kind)
        if kind == "thighbone": m["blow"] = blow(S)
        m["crumble"] = crumble(S, m["idle"][0][0])
        if held: life(S, m)
    finally: M.REST["R"], N.CREST["R"], N.JAWPTS = rest_, crest, jaw
    return m
if __name__ == "__main__":
    from mesh import scene; from PIL import Image
    import bedrock
    fl = lambda x, z: np.stack([62 + 7 * ((np.floor(x / 16) + np.floor(z / 16)) % 2)] * 3, -1)
    for kind in sys.argv[2:] or KINDS:
        S, B = build(kind); print(kind, "faces", len(B.quads), "bones", len(S.names())); m = moves(S, kind); O = J.HERE / "out" / "marrow" / kind
        if sys.argv[1] == "write":
            size = bedrock.write(O, kind, S, B, m)
            if kind == "legs": O.joinpath("legs.animation.json"); E.toon_scale(O)
            else: M.vanish(O, kind)
            print("  sheet", size, "of it glows", shine(O, kind), "%"); continue
        q = ribs.shown(B.quads, 0, kind) if kind != "legs" else [x for x in B.quads if x.bone not in ("eyeR", "eyeL")]; low = kind == "legless"; pic = lambda c, i, y=205, sc=5.2: scene(q, m[c][0][min(i, len(m[c][0]) - 1)].bones(), y, 8, sc, 330, 420, (0, 15 if low else 24 if kind == "legs" else 33, -3), fl, 2, (40, 38, 40), fog=(90, 60)); big = scene(q, m["idle"][0][0].bones(), 205, 6, 9 if kind != "legs" else 9, 660, 840, (0, 14 if low else 24 if kind == "legs" else 33, -3), fl, 2, (40, 38, 40), fog=(90, 60))
        show = [("run", 3, 235), ("idle", 30, 60), ("idle", 0, 180), ("sleep", 0, 205) if kind == "legs" else ("light", 9, 215)] + ([("blow", i, 225) for i in (11, 15, 18, 28)] if kind == "thighbone" else [("crumble", i, 205) for i in (4, 10, 17, 28)])
        R = [pic(*s) for s in show]; Image.fromarray(np.concatenate([big, np.concatenate([np.concatenate(R[:4], 1), np.concatenate(R[4:], 1)], 0)], 1)).save(f"/tmp/marrow_{kind}.png")
