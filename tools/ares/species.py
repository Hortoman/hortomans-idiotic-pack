"""What Ares was before they took him (his words, 2027-01-01, 01:55): an animal like a swift that almost never touches the ground. Black, feathered all over, FOUR long strong wings, legs next to nothing, a long tail that ends in a swirl.
Two wings were cut off (his capped stumps), two were made into claws (his scythe arms), the tail was docked, he was plucked and his face peeled off. Same skull, same trunk and the same roots of the wings as naked.py.
    python3 species.py          the portrait to pictures/species.jpg, plates to /tmp/species_*.png      python3 species.py write       game files to models/game/species"""
import naked
from naked import *
from mesh import draw, look as camera
from PIL import Image
HORN = hx("040405", "101013", "24242a", "44434a", "77727a", "b6adac")
def plumage(P, N, e, o):
    """small feathers in rows that lie over each other from head to tail; black, with oil in them"""
    G0, X_ = grain(P); n = fb(P, 6, 711, 2) - .5; u = G0[..., 1] / 2.3 + .35 * n; an = np.arctan2(X_[..., 1], X_[..., 0] + 1e-6); r = np.linalg.norm(X_, axis=-1) + .5; v = an * np.maximum(r, 2.5) / 2.1; row = np.floor(u); cv = np.mod(v + .5 * np.mod(row, 2), 1) - .5; cu = np.mod(u, 1)
    edge_ = cu - .30 * (1 - (2 * cv) ** 2); tip = sm(np.abs(edge_ - .60), .13, .02); body_ = np.mod(edge_ - .60, 1); sh = sm(np.abs(cv), .07, .02) * .5; barb = .5 + .5 * np.cos((cu * 5 + np.abs(cv) * 5) * 2 * np.pi); c = ramp(FEATHER, .30 + .24 * n + .22 * e - .20 * o + .16 * (body_ - .5) + .05 * (barb - .5) + .10 * sm(N[..., 1], 0, 1)); hue = .5 + .5 * np.sin(G0[..., 1] * .16 + 5 * n + 1.5 * N[..., 1]); oil = mix(mix(0 * c + np.array((30, 66, 104.)), (26, 92, 80), hue), (80, 46, 112), sm(hue, .22, 0))
    c = mix(c, oil, .22 * sm(body_, .35, .95) * (.5 + .7 * sm(N[..., 1], -.3, .8))); c = c * (1 - .55 * tip)[..., None]; return c, .55 * body_ + .25 * sh - .2 * tip, .75 + .3 * e
SOLID = np.array((17., 17, 20))                                                                       # one colour for the whole beak: fully black (his word, 2027-01-01, 08:42; my first try was pale bone), glossy, so that it stands out from the feathers
def facecoat(nm, P, N, e, o):
    """the face he had: feathers up to the beak, lying back; the beak of one solid colour, with one clean edge"""
    z = P[..., 2]; W_ = HEAD_AT(0, 0, 0) + (P * HK) @ TILT.T; c, h, w = plumage(W_, N @ TILT.T, e, o); k = sm(z + .9 * (vn(P, 1.1, 723) - .5), -12.3, -12.9); return c * (1 - k[..., None]) + SOLID * k[..., None], h * (1 - k), w * (1 - k) + k * 1.3
def quillbone(t=.3):
    def f(q): c, h, w = plumage(q.P, q.N, .2, .1); return c, h, w
    return paint_(f, 3.4, .1)
def plume(B, bones, path, width, up, res=3.2, ragged=0.):
    """a long feather: quads along a path; each belongs to the bone named for it"""
    Q = np.array(path, float); n = len(Q) - 1; T = nrm_(np.gradient(Q, axis=0)); S_ = nrm_(np.cross(T, np.asarray(up, float))); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; L = L / L[-1]; W = lambda v: width * (.45 + .55 * sm(v, 0, .18))
    base = naked.feather(ragged, 1., res)
    for i in range(n):
        a, b = L[i], L[i + 1]; K = [Q[i] - S_[i] * W(a) / 2, Q[i] + S_[i] * W(a) / 2, Q[i + 1] + S_[i + 1] * W(b) / 2, Q[i + 1] - S_[i + 1] * W(b) / 2]; N_ = nrm_(np.cross(S_[i], T[i])); N_ = N_ if N_ @ up > 0 else -N_
        from types import SimpleNamespace as NS
        B.face(bones[min(i, len(bones) - 1)], K, sum(K) / 4 - N_, base, lambda u, v, a=a, b=b, N_=N_: NS(N=np.broadcast_to(N_, u.shape + (3,)).copy(), s=v, v=a + (b - a) * v, L=1., th=u, W=1., l=np.stack((u, v, u), -1), seed=0, end=False, u=u), res, two=True, grow=.04)
WINGS = {"f": dict(pts=((10.5, 42, -14), (27, 47, -23), (50, 50, -22), (70, 51, -10)), tip=(172, 50, 78), last=(50, 47, 22), sec=23, par="chest"), "b": dict(pts=((8.5, 51, -5), (20, 60, -3), (37, 68, 3), (52, 73, 12)), tip=(134, 88, 92), last=(35, 65, 36), sec=20, par="chest")}
# hind legs as his are, joint for joint (the owner, 2027-01-01, 22:27: the same flowing walk and run as the abomination): on the little swift's feet it had before nothing could walk
LEG = (("thigh", "pelvis", (7.5, 30., 32.), (12., 18.5, 24.)), ("shin", "thigh", (12., 18.5, 24.), (11., 10.5, 34.)), ("foot", "shin", (11., 10.5, 34.), (11.5, 2.9, 27.5)), ("toes", "foot", (11.5, 2.9, 27.5), (11.5, .9, 20.5)))
def swirl(n=24):
    """long, one soft wave, and then it rolls up"""
    P = [V(0, 33.8, 42)]; a, step = -4., 9.0
    for i in range(n): a += (1.5 if i < 4 else -5 if i < 8 else 4 if i < 11 else 15 + 4.2 * (i - 11)); st = step if i < 11 else step * (1.06 - .058 * (i - 10)); P.append(P[-1] + st * V(.10 * math.sin(i * .7), math.sin(math.radians(a)), math.cos(math.radians(a))))
    return P
def bones_():
    S = Skeleton(); A = S.add; A("root", None, (0, 0, 0), (0, 4, 0)); A("pelvis", "root", (0, 34, 33), (0, 37, 20)); A("belly", "pelvis", (0, 38, 20), (0, 40, 4)); A("chest", "belly", (0, 40, 4), (0, 37, -22))
    for i in range(3): A(f"neck{i+1}", f"neck{i}" if i else "chest", NECK[i], NECK[i + 1])
    A("head", "neck3", NECK[-1], NECK[-1] + V(0, -4, -24)); A("jaw", "head", HEAD_AT(*JP), JAW_AT(0, -5, -22)); [A(f"tongue{i+1}", f"tongue{i}" if i else "head", TON, TON + TAX * TL) for i in range(NT)]; Q = swirl()
    for i in range(len(Q) - 1): A(f"tail{i+1}", f"tail{i}" if i else "pelvis", Q[i], Q[i + 1])
    for n, s in (("l", 1), ("r", -1)):
        m = lambda p: V(p[0] * s, p[1], p[2])
        for w, d in WINGS.items():
            p = d["pts"]; e = V(*p[3]); t = V(*d["tip"]); A(f"{w}_arm_{n}", d["par"], m(p[0]), m(p[1]), (0, 1, 0)); A(f"{w}_fore_{n}", f"{w}_arm_{n}", m(p[1]), m(p[2]), (0, 1, 0)); A(f"{w}_hand_{n}", f"{w}_fore_{n}", m(p[2]), m(p[3]), (0, 1, 0)); A(f"{w}_tip_{n}", f"{w}_hand_{n}", m(e + (t - e) * .36), m(t), (0, 1, 0))
            A(f"{w}_fana_{n}", f"{w}_hand_{n}", m(p[2]), m(d["last"]), (0, 1, 0)); A(f"{w}_fanb_{n}", f"{w}_hand_{n}", m((V(*p[2]) + V(*p[3])) / 2), m((V(*d["last"]) + V(*d["tip"])) / 2), (0, 1, 0)); c_ = (V(*p[1]) + V(*p[2])) / 2; A(f"{w}_sec_{n}", f"{w}_fore_{n}", m(c_), m(c_ + V(0, 0, d["sec"])), (0, 1, 0))          # the feathers of hand and forearm close like a fan
        for b, p_, a, e in LEG: A(f"{b}_{n}", p_ if p_ == "pelvis" else f"{p_}_{n}", m(a), m(e))
    return S
def living():
    S = bones_(); B = Body(lo=(-60, 0, -96), hi=(60, 96, 120), step=1.0); T, W, D = TRUNK; zs = [45, 38, 30, 21, 12, 3, -6, -14, -24]; Z = [p[2] for p in T][::-1]; at = lambda a: [float(np.interp(z, Z, a[::-1])) for z in zs]; mid = lambda a, b, t: tuple(V(*a) * (1 - t) + V(*b) * t); keep = naked.flesh; naked.flesh = lambda kind="all": keep("core")
    try:
        skinned(B, ["pelvis"] * 3 + ["belly"] * 2 + ["chest"] * 4, list(zip([0] * 9, at([p[1] for p in T]), zs)), at(W), at(D), 14, (0, -1, 0), 1.32, res=3.4, caps=(0, 1), own="core", look=plumage)
        for i, (w, d) in enumerate((((15, 13, 11.6), (20, 17, 15)), ((12.2, 11.2, 10.4), (16, 14, 12.8)), ((10.8, 10.4, 10.6), (13.2, 12.4, 12.4)))): skinned(B, f"neck{i+1}", [mid(NECK[i], NECK[i + 1], -.22 if i else -.5), mid(NECK[i], NECK[i + 1], .4), mid(NECK[i], NECK[i + 1], 1.12)], w, d, 10, (0, -1, -.2), 1.3, res=3.4, own="core", look=plumage)
    finally: naked.flesh = keep
    for bn, za, zb in (("belly", 27., -3.), ("pelvis", 30., 15.)): zz = np.linspace(za, zb, 4); B.loft(bn, [V(0, float(np.interp(z, Z, [p[1] for p in T][::-1])), z) for z in zz], [.90 * float(np.interp(z, Z, W[::-1])) for z in zz], quillbone(), [.90 * float(np.interp(z, Z, D[::-1])) for z in zz], sides=9, F=(0, -1, 0), solid=False)          # below the joints of the trunk, so that nothing gapes when it throws itself back
    k = naked.skulllook, naked.leather, naked.flap, naked.gullet; naked.gullet = lambda *a, **q: quillbone(); naked.skulllook = facecoat; naked.BEAK[0] = paint_(lambda q: (np.ones(q.P.shape) * SOLID, 0 * q.u, 1.3 + 0 * q.u), 8, 0.); naked.leather = lambda *a, **q: quillbone(); naked.flap = lambda *a, **q: quillbone()
    try: head_(B, 14, False)
    finally: naked.skulllook, naked.leather, naked.flap, naked.gullet = k; naked.BEAK[0] = None
    for i, (y, z, L_) in enumerate(((9.4, -3, 13), (8.4, -7.5, 11), (6.6, 1.0, 14))):                     # a few long feathers laid back from the crown
        for s in (1, -1): a = HEAD_AT((1.0 + i) * s, y - 1.4 * i * .2, z); plume(B, ["head"], [a, a + V(.10 * s * L_, .10 * L_, L_ * .55), a + V(.22 * s * L_, .02 * L_, L_ * 1.05)], 3.2, V(.4 * s, 1, 0))
    Q = swirl(); n = len(Q) - 1; rad = lambda i: 9.2 * (1 - i / n) ** 1.5 + .9
    for i in range(n): d = Q[i + 1] - Q[i]; B.loft(f"tail{i+1}", [Q[i] - d * .14, Q[i + 1] + d * .02], [rad(i), rad(i + 1)], quillbone(), [rad(i) * 1.06, rad(i + 1) * 1.06], sides=7 if i < 7 else 5, F=(0, 1, 0), dome=(0, .5 if i == n - 1 else 0))
    for i in range(11, n):                                                                                # a vane on the outer side of the swirl, longest where it begins to roll
        d = un(Q[i + 1] - Q[i]); out = un(np.cross(d, V(1, 0, 0))); out = out if i < 12 or out @ (Q[i] - Q[min(n, i + 4)]) > 0 else -out; L_ = 5.5 + 2.5 * math.sin(math.pi * (i - 10) / (n - 9)); plume(B, [f"tail{i+1}"], [Q[i], Q[i] + d * L_ * .66 + out * L_ * .16, Q[i] + d * L_ * 1.25 + out * L_ * .34], 3.2, V(1, 0, 0), 3)
    for n_, s in (("l", 1), ("r", -1)):
        m = lambda p: V(p[0] * s, p[1], p[2])
        for w, d in WINGS.items():
            p = [V(*q) for q in d["pts"]]; tip, last = V(*d["tip"]), V(*d["last"]); k = 1. if w == "f" else .84; names = [f"{w}_{q}_{n_}" for q in ("arm", "fore", "hand", "tip")]
            for i, (a, b, ra, rb) in enumerate(((p[0] * V(.55, 1, 1), p[1], 11, 7.2), (p[1], p[2], 7.4, 5.4), (p[2], p[3], 5.6, 2.6))): B.loft(names[i], [m(a), m((a + b) / 2 + V(0, .5, 0)), m(b)], [ra * k, (ra + rb) / 2 * k * (1.06 if i < 2 else 1), rb * k], quillbone(), [ra * k * .8, (ra + rb) / 2 * .78 * k, rb * k * .8], sides=7, F=(0, 1, 0), dome=(0, .7))
            hand = lambda t: p[2] * (1 - t) + p[3] * t
            for j in range(10):                                                                          # the ten of the hand: a swift is nearly all hand
                t = j / 9; a = hand(.06 + .94 * t); e = last * (1 - t ** .92) + tip * t ** .92; lift = V(0, .22 * (j % 2) + .05 * j, 0); bow = V(0, 1.5, -6.0 * t - 1.0) * k; L1, L2 = a + (e - a) * .36 + bow, a + (e - a) * .70 + bow * .9; plume(B, [names[2], names[3], names[3]] if t > .74 else [f"{w}_fana_{n_}" if j < 4 else f"{w}_fanb_{n_}"] * 3, [m(a + lift), m(L1 + lift), m(L2 + lift), m(e + lift)], (9.6 - 2.2 * t) * k, (0, 1, 0), 3.0)
            for j in range(7): t = j / 6; a = p[1] * (1 - t) + p[2] * t; e = a + (V(-3.5 + 5 * t, -1.2, d["sec"] + 5 * t) if w == "f" else V(-1.5 + 4 * t, -1.5 + 1 * t, d["sec"] + 6 * t)); lift = V(0, -.3 - .2 * (j % 2), 0); plume(B, [f"{w}_sec_{n_}"], [m(a + lift), m((a + e) / 2 + V(0, .9, 0) + lift), m(e + lift)], 7.0 * k, (0, 1, 0), 3.0)
            for j in range(4): t = j / 3; a = p[0] * (1 - t) + p[1] * t; e = a + V(-1.5, -1.5, d["sec"] - 4 + 2 * t); lift = V(0, -.5 - .2 * (j % 2), 0); plume(B, [names[0]], [m(a + lift), m(e + lift)], 7.6 * k, (0, 1, 0), 3.0)
            for i, (a, b, c) in enumerate(((p[0], p[1], 3), (p[1], p[2], 5), (p[2], p[3], 4))):        # coverts, above and below
                for j in range(c):
                    t = (j + .5) / c; o = a * (1 - t) + b * t; e = o + un((tip - p[3]) * .55 * (i == 2) * t + V(2, -.3, 20)) * (12.5 if i < 2 else 15) * k
                    for y in (1.5, -1.3): plume(B, [names[i]], [m(o + V(0, y, 0)), m(e + V(0, y * .35, 0))], 6.6 * k, (0, 1 if y > 0 else -1, 0), 3.0)
        hip, kn, an, ba, to = LEG[0][2], LEG[0][3], LEG[1][3], LEG[2][3], LEG[3][3]; mix_ = lambda a, b, t: tuple(V(*a) * (1 - t) + V(*b) * t)
        B.loft("thigh_" + n_, [m(mix_(hip, kn, -.15)), m(mix_(hip, kn, .35)), m(mix_(hip, kn, 1.05))], [6.2, 6.6, 3.6], quillbone(), [8.2, 7.6, 4.0], sides=7, F=(0, 0, -1), dome=(.5, .5)); B.loft("shin_" + n_, [m(kn), m(mix_(kn, an, .5)), m(an)], [3.3, 2.7, 1.5], quillbone(), [3.8, 3.0, 1.6], sides=6, F=(0, 1, 0), dome=(.4, .3)); B.loft("foot_" + n_, [m(an), m(ba)], [1.5, 1.35], horn(5, .10, .22), sides=5, dome=(.4, .3))
        for a, L_ in ((-.55, .9), (0., 1.1), (.55, .9)): o = V(*ba); e = V(math.sin(a), 0, -math.cos(a)) * 8.5 * L_; B.loft("toes_" + n_, [m(o + V(0, -.4, 0)), m(o + e * .6 + V(0, -.6, 0)), m(o + e * .95 + V(0, .1, 0)), m(o + e * 1.28 + V(0, -2.5, 0))], [1.3, 1.1, .95, .1], horn(5, .08, .3), sides=4)
        B.loft("toes_" + n_, [m(V(*ba)), m(V(*ba) + V(-.6, -.8, 3.6)), m(V(*ba) + V(-.8, -2.5, 5.4))], [1.1, .8, .1], horn(5, .08, .3), sides=4)
        for a, b, w_, up in ((hip, (9.5, 17., 37.), 6.5, 1), ((9.5, 25., 28.), (12.4, 11.5, 36.), 5.5, 1)): plume(B, ["thigh_" + n_], [m(a), m(mix_(a, b, .55)), m(b)], w_, V(s, .2, .2), 3.0)          # feathered breeches over the knee
    return S, B
def air(S, u, beat=1., glide=0., roll=0.):
    """one moment of flight; the hind pair beats a third of a turn after the front pair"""
    P = Pose(S); w = 2 * math.pi * u; P.root("root", np.eye(3), V(0, 0, 0)); lift = -2.6 * beat * math.sin(w + .5); P.root("pelvis", rz(roll) @ rx(2 * math.sin(w)), S["pelvis"]["head"] + V(0, lift + 22, 0)); P.turn("belly", rx(-1.5 * math.sin(w))); P.turn("chest", rx(-1.5 * math.sin(w)))
    for i in range(3): P.turn(f"neck{i+1}", rx(4 + 1.2 * math.sin(w + 2)))
    P.turn("head", rx(4 - 2 * math.sin(w + 2))); P.turn("jaw", rx(7)); [P.turn(f"tongue{i+1}") for i in range(3)]
    for i in range(24): P.turn(f"tail{i+1}", ry((1.2 + .08 * i) * math.sin(w - i * .42)) @ rx((1.0 + .05 * i) * math.sin(w - i * .42 + 1.1)))
    for n, s in (("l", 1), ("r", -1)):
        for k, ph, am in (("f", 0, 1.), ("b", 2.1, .8)):
            a = math.sin(w + ph); b = math.sin(w + ph - .7); c = math.sin(w + ph - 1.35); A = beat * am; P.turn(f"{k}_arm_{n}", rz(s * (A * 24 * a + glide * (3 if k == "f" else 2)))); P.turn(f"{k}_fore_{n}", rz(s * (A * 13 * b - 2))); P.turn(f"{k}_hand_{n}", rz(s * (A * 14 * b - 3)) @ ry(s * 5 * A * (b < 0) * b)); P.turn(f"{k}_tip_{n}", rz(s * (A * 17 * c - 4)))
        [P.turn(f"{b}_{n}") for b in ("thigh", "shin", "foot", "toes")]
    return P
def moves_(S): return {"fly": ([air(S, i / 40) for i in range(40)], 1.5, True), "glide": ([air(S, i / 80, .16, 1.) for i in range(80)], 5.0, True)}
def dusk(W, H, seed=3):
    """the sky he lived in: a thin dusty one"""
    X, Y = np.meshgrid(np.arange(W) / H, np.arange(H) / H); c = ramp(hx("3a2a38", "6a4248", "a4665a", "d69a76", "efc9a0", "f4dcc0"), Y * .95 + .02); n = fb(np.stack((X * 3 + 4, Y * 15, 0 * X + seed), -1), 2.2, 801, 4) - .5; c = mix(c, (250, 226, 196), sm(n, .02, .22) * .42 * sm(Y, .1, .6)); c = mix(c, (96, 58, 62), sm(-n, .06, .25) * .35); d = np.hypot(X - 1.16, Y - .66); c = mix(c, (255, 244, 224), sm(d, .052, .047)); c = c + 60 * np.exp(-(d / .24) ** 2)[..., None]; g = .93 + .035 * np.sin(X * 5) + .05 * (fb(np.stack((X * 2, 0 * X, 0 * X), -1), .5, 803, 4) - .5); return np.clip(mix(c, (74, 42, 42), sm(Y - g, 0, .01) * .92), 0, 255)
def portrait(B, poses, path, W=1400, H=1000):
    ss = 2; im = np.kron(dusk(W, H), np.ones((ss, ss, 1))).astype(np.float32); zb = np.full((H * ss, W * ss), -1e9, np.float32)
    for P, yaw, pitch, sc, (fx, fy), at in poses: cam = camera(yaw, pitch); z2 = np.full_like(zb, -1e9); c = cam @ np.array(at, float); k = sc * ss; draw(im, z2, B.quads, P.bones(), cam, fx * W * ss - c[0] * k, fy * H * ss + c[1] * k, k)
    Image.fromarray(np.clip(im.reshape(H, ss, W, ss, 3).mean((1, 3)), 0, 255).astype(np.uint8)).save(path, quality=90)
if __name__ == "__main__":
    S, B = living(); B.paint(); print(len(B.quads), "faces", len(S.names()), "bones", B.texels()); M = moves_(S)
    if "write" in sys.argv: D = HERE / "models/game/species"; print(write(D, "ares_species", S, B, M), check(D, "ares_species", S, B, M)); sys.exit()
    for k, y, p, P in (("top", 180, 80, air(S, .1, .16)), ("tail", 90, 2, air(S, .1, .16)), ("side", 90, 4, air(S, .0, .5)), ("q", 138, 20, air(S, .20)), ("below", 205, -30, air(S, .62))): shot(B, P, f"/tmp/species_{k}.png", y, p, 2.5, 900, 700, (0, 66, 26))
    portrait(B, [(air(S, .55, .5, 0, -30), 228, -6, .62, (.88, .30), (0, 60, 20)), (air(S, .05, .6, 0, 20), 205, -4, .42, (.79, .17), (0, 60, 20)), (air(S, .04, .55, 1, 44), 126, 8, 3.55, (.43, .48), (0, 60, 26))], HERE / "pictures/species.jpg")
