"""First moves of the naked Ares, only to judge the body in motion (station 2; the real set is station 3).
    python3 moves.py [naked] [armour]           sheets to /tmp      python3 moves.py write       game files, read back and measured"""
from naked import *
from scipy.spatial.transform import Rotation as Rot
FPS = 20; SHUT = [0.]                                                                               # under steel the beak stays shut until the steel opens
FOLD = (-21, 0, 0)                                                                               # the blade at rest: up beside the arm and outwards, like the folded wing finger of a pterosaur; half way between flat and upright (his word, 06:22). 0 lies back along the ground, -90 stands up, -180 points ahead
SW = {n: V(1, 1, 1) if n == "l" else V(-1, 1, 1) for n in "lr"}
from ik import unit, spin
D_ = unit(WRIST - ELBOW); B_ = unit(V(9.2, 8, 41)); HINGE = unit(np.cross(-D_, B_)); SHUTAT = math.degrees(math.acos(float(-D_ @ B_)))          # the pin of the blade: square to the forearm, lying across; how far it is open in the drawing
def opened(b):
    """degrees open. Older moves still name three turns in the air: of those only the first meant opening"""
    return float(b) if np.ndim(b) == 0 else float(b[0]) if np.size(b) == 1 else float(np.clip(24 - 37 - np.ravel(b)[0], 4, 172))
def between(a, b, k):
    """a direction on the way from a to b"""
    c = float(np.clip(a @ b, -1, 1)); g = math.acos(c); return b if g < 1e-4 else unit((math.sin((1 - k) * g) * a + math.sin(k * g) * b) / max(1e-6, math.sin(g)))
def pose(S, y=0., z=0., pitch=0., roll=0., yaw=0., chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=0., hands=None, feet=None, blades=None, tail=(0, 0), t=0., flutter=1., tongue=0., mask=0., maskjaw=0., x=0., fk=None, elbow=None, rip=0.):
    """hands, feet: {l, r: where the wrist, the ankle of the toes is}; blades: how far the scythe stands open, 0 shut along the forearm, 180 straight on from it. IT IS A HINGE AND NOTHING ELSE (his word, 2027-01-01, 11:08: "the scythe should only move up and down relative to the forearm, to swipe the ground the arm needs to pivot, not the blade").
    fk: {l, r: (share, upper arm az, el, forearm az, el)}: the arm led by its own angles instead of by the hand. az 0 ahead, 90 outwards, 180 back; el up. That is how he swings"""
    P = Pose(S); H = S["pelvis"]["head"]; P.root("root", np.eye(3), V(0, 0, 0)); P.root("pelvis", ry(yaw) @ rx(pitch) @ rz(roll), H + V(x, y, z)); c = V(*chest) / 2
    P.turn("belly", ry(c[1]) @ rx(c[0]) @ rz(c[2])); P.turn("chest", ry(c[1]) @ rx(c[0]) @ rz(c[2])); k = (V(*neck) + .45 * V(*head) + V(3. if SHUT[0] else 0., 0, 0)) / NN; head = tuple(.55 * V(*head))             # the neck takes part in every turn of the head
    for i in range(NN): P.turn(f"neck{i+1}", ry(k[1]) @ rx(k[0]) @ rz(k[2]))
    P.turn("head", ry(head[1]) @ rx(head[0]) @ rz(head[2])); k = min(1., max(0., maskjaw / 12)); P.turn("jaw", rx(-((1 - k) * -SHUT[0] + k * max(-SHUT[0], jaw)) if SHUT[0] else -jaw)); P.turn("mask"); P.turn("maskjaw")
    P.turn("cheek", rx(-.5 * (-SHUT[0] if SHUT[0] and maskjaw <= 0 else jaw)))
    for i in range(NT): P.turn(f"tongue{i+1}"); P.H[f"tongue{i+1}"] = P.H[f"tongue{i+1}"] + P.R["head"] @ TAX * TL * .90 * tongue * (.55 if i == 0 else 1)
    for i in range(4): P.turn(f"tail{i+1}", ry(tail[0] * (.4 + .25 * i) * math.sin(t * 2 * math.pi - i * .7)) @ rx(tail[1] / 4))
    for n in "lr":
        w = V(*(hands or {}).get(n, S["fore_" + n]["tail"])); pole = SW[n] * V(.35, .1, 1); K_ = (fk or {}).get(n, (0., 0., 0., 0., 0.)); way = lambda az, el: SW[n] * V(math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)))
        def led(p): e = p + way(*K_[1:3]) * S["arm_" + n]["L"]; h = e + way(*K_[3:5]) * S["fore_" + n]["L"]; h[1] = max(h[1], 6.5); return e, h
        ik = w.copy()
        if K_[0] > .001: w = ik * (1 - K_[0]) + led(P.H["chest"] + P.R["chest"] @ (S["arm_" + n]["head"] - S["chest"]["head"]))[1] * K_[0]
        q_ = P.R["chest"].T @ (w - P.H["chest"]) - (S["fore_" + n]["tail"] - S["chest"]["head"]); P.turn("scap_" + n, rx(float(np.clip(-.34 * q_[2] + .10 * q_[1], -11, 14))))          # the shoulder blade goes with the arm, on and back and up: a third of the reach of a heavy animal comes from there
        P.turn("stub_" + n, rx(4 * math.sin(t * 2 * math.pi + 1) * flutter)); 
        if K_[0] > .001:          # from standing to swinging and back both bones turn the short way, each by its share. (The hand on a line from one to the other made the elbow jump over, and the blade with it)
            p = P.seat("arm_" + n); P.limb(("arm_" + n, "fore_" + n), ik, pole); e0, h0 = P.H["fore_" + n].copy(), P.tail("fore_" + n); e, h = led(p); u = between(unit(e0 - p), unit(e - p), K_[0]); f = between(unit(h0 - e0), unit(h - e), K_[0]); e = p + u * S["arm_" + n]["L"]; w = e + f * S["fore_" + n]["L"]; w[1] = max(w[1], 6.5); pole = e - (p + w) / 2
        P.limb(("arm_" + n, "fore_" + n), w, pole); b = opened((blades or {}).get(n, FOLD)); k_ = min(1., max(0., (w[1] - 7.) / 14)); P.world("fist_" + n, Rot.from_rotvec(Rot.from_matrix(P.R["fore_" + n]).as_rotvec() * k_).as_matrix()); P.world("scythe_" + n, P.R["fore_" + n] @ spin(HINGE * (1, SW[n][0], SW[n][0]), b - SHUTAT))
        f = V(*(feet or {}).get(n, S["foot_" + n]["tail"])); P.chain(("thigh_" + n, "shin_" + n, "foot_" + n), f); P.world("toes_" + n, rx(-min(38, max(0, f[1] - 2.9) * 6)));
    for i in range(3): P.turn(f"wattle{i+1}", rx(3 * flutter * math.sin(t * 4 * math.pi)) @ rz(6 * flutter * math.sin(t * 2 * math.pi - .6 - .3 * i)))
    for h, (a, b, j) in dict(ht=("pelvis", "tail1", 0), **{k + n: (x if x in ("chest", "pelvis") else x + n, y + n, 0) for n in "lr" for k, x, y in (("hs_", "chest", "arm_"), ("he_", "arm_", "fore_"), ("hh_", "pelvis", "thigh_"), ("hk_", "thigh_", "shin_"))}).items():
        v = Rot.from_matrix(P.R[a].T @ P.R[b]).as_rotvec(); P.world(h, P.R[a] @ Rot.from_rotvec(v * .5).as_matrix())
    P.turn("apron", rz(6 * flutter * math.sin(t * 2 * math.pi - 1.6)))
    for c_, r_, A, a, Bn, b in getattr(S, "rams", ()):                                                   # a piston: barrel on one bone, rod on the other, each turned towards the other's eye
        d = P.at(Bn, b) - P.at(A, a); d = d / np.linalg.norm(d); d0 = (b - a) / np.linalg.norm(b - a)
        for nm, par in ((c_, A), (r_, Bn)):
            v = P.R[par] @ d0; ax = np.cross(v, d); sn = np.linalg.norm(ax); q = np.eye(3) if sn < 1e-7 else Rot.from_rotvec(ax / sn * math.atan2(sn, float(v @ d))).as_matrix(); P.world(nm, q @ P.R[par])
        m_ = getattr(S, "mids", {}).get(c_)
        if m_: P.world(m_, P.R[c_]); P.H[m_] = (P.at(A, a) + P.at(Bn, b)) / 2                          # the middle tube of a telescope
    if getattr(S, "torn", ()): import blown; blown.swing(S, P, t)
    if "rip1_l" in S.names(): import rip as rip_; rip_.open_(P, rip)
    return P
def keyed(S, sec, K):
    """K: name -> [(second, value)]"""
    n = round(sec * FPS) + 1; tr = {k: through([(a * FPS, v) for a, v in ks], n) for k, ks in K.items()}; out = []
    for i in range(n):
        g = {k: v[i] for k, v in tr.items()}; one = lambda k, d=0.: float(g[k][0]) if k in g else d; vec = lambda k: tuple(g[k]) if k in g else (0, 0, 0); w0 = S["fore_l"]["tail"]
        out.append(pose(S, one("y"), one("z"), one("pitch"), one("roll"), one("yaw"), vec("chest"), vec("neck"), vec("head"), one("jaw"), {s: SW[s] * V(*g["hand_" + s]) if "hand_" + s in g else SW[s] * w0 for s in "lr"}, None, {s: vec("blade_" + s) if "blade_" + s in g else FOLD for s in "lr"}, (6, one("tailup")), i / (n - 1), 1., one("tongue"), one("mask"), one("maskjaw")))
    return out
def idle(S):
    n = 100; out = []                                                                                  # blind: he does not look, he points his skull and listens
    hy = periodic([(0, 0), (.16, 16), (.34, 18), (.44, -4), (.62, -20), (.82, -16)], n); hr = periodic([(0, 0), (.2, 14), (.34, 10), (.5, -4), (.66, -16), (.84, -8)], n); hp = periodic([(0, 0), (.3, -7), (.5, 5), (.72, -9), (.9, 2)], n); jw = periodic([(0, -4), (.24, -12), (.40, -2), (.44, -13), (.48, -3), (.7, -11), (.86, 0)], n)
    for i in range(n): u = i / n; b = math.sin(4 * math.pi * u); out.append(pose(S, .5 * b, 0, .5 * b, 1.2 * math.sin(2 * math.pi * u), 0, (.8 * b, 0, 0), (float(hp[i][0]), float(hy[i][0]) * .8, 0), (0, float(hy[i][0]) * .5, float(hr[i][0])), float(jw[i][0]), tail=(5, 2 * b), t=u, x=2.2 * math.sin(2 * math.pi * u)))
    return out
def loose(S):
    """phase 2, standing: nothing holds the jaw any more. It hangs open, works, and never quite shuts"""
    n = 100; out = []; hy = periodic([(0, 0), (.16, 18), (.34, 20), (.44, -6), (.62, -24), (.82, -18)], n); hr = periodic([(0, 0), (.2, 20), (.34, 14), (.5, -6), (.66, -22), (.84, -10)], n); hp = periodic([(0, 10), (.3, 5), (.5, 14), (.72, 4), (.9, 11)], n); jw = periodic([(0, 15), (.10, 19), (.22, 13), (.30, 22), (.36, 9), (.42, 20), (.55, 15), (.70, 24), (.78, 10), (.84, 21)], n)
    for i in range(n): u = i / n; b = math.sin(6 * math.pi * u); out.append(pose(S, .8 * b, 0, 1.0 * b, 1.2 * math.sin(2 * math.pi * u), 0, (1.4 * b, 0, 0), (float(hp[i][0]), float(hy[i][0]) * .8, 0), (0, float(hy[i][0]) * .5, float(hr[i][0])), float(jw[i][0]), tail=(8, 3 * b), t=u, maskjaw=14., x=2.6 * math.sin(2 * math.pi * u)))
    return out
def walk(S):
    """he hauls himself along on his arms; the small hind legs trip after them, two steps to one"""
    n = 48; st = 32.; w, f = S["fore_l"]["tail"], S["foot_l"]["tail"]; lim = lambda p, s, ph, d, lead, lift: Limb(V(p[0] * s, p[1], p[2]), ph, d, lead, lift); g = Gait(st, hl=lim(w, 1, .25, .62, 12, 8), hr=lim(w, -1, .75, .62, 12, 8)); g2 = Gait(st / 2, fl=lim(f, 1, .1, .62, 5.5, 5), fr=lim(f, -1, .6, .62, 5.5, 5)); out = []
    for i in range(n):
        u = i / n; v = (2 * u) % 1; L = {k: g.load(k, u) for k in g.limbs}; lean = L["hl"] - L["hr"]; hd, dn = {}, {}
        for s in "lr": p, down, x = g.foot("h" + s, u); hd[s] = p; dn[s] = (FOLD[0] - (0 if down else 9 * math.sin(math.pi * x)), FOLD[1], FOLD[2])
        out.append(pose(S, -1.0 + .8 * math.cos(4 * math.pi * u), 0, 1.8 * math.sin(4 * math.pi * u + .5), 2.0 * math.sin(4 * math.pi * u), 2 * math.sin(2 * math.pi * u), (1.4 * math.sin(4 * math.pi * u), -4 * math.sin(2 * math.pi * u), -5 * lean), (-3 + 5 * math.sin(4 * math.pi * u + 1.2), 5 * math.sin(2 * math.pi * u), 0), (3 * math.sin(4 * math.pi * u), 0, 5 * lean), -3, hd, {s: g2.foot("f" + s, v)[0] for s in "lr"}, dn, (7, 0), u, 1.4))
    return out
def scissor(S):
    """the beak: he draws back, the mouth falls open, and the blades go past each other twice"""
    return keyed(S, 1.7, dict(z=[(0, 0), (.45, 7), (.62, -9), (1.0, -8), (1.7, 0)], y=[(0, 0), (.45, -1), (.62, -2), (1.7, 0)], neck=[(0, (0, 0, 0)), (.45, (26, 0, 0)), (.62, (16, 0, 0)), (1.05, (14, 0, 0)), (1.7, (0, 0, 0))], head=[(0, (0, 0, 0)), (.45, (-6, 0, 14)), (.62, (0, 0, 6)), (.74, (0, 0, -12)), (.92, (0, 0, 12)), (1.1, (0, 0, 0)), (1.7, (0, 0, 0))], jaw=[(0, 0), (.45, 24), (.58, 26), (.66, -10), (.78, 22), (.88, -10), (1.1, -6), (1.7, 0)], pitch=[(0, 0), (.45, 4), (.62, -3), (1.7, 0)],
        maskjaw=[(0, 0), (.40, 20), (.58, 17), (.68, 10), (.78, 17), (.90, 10), (1.15, 10), (1.5, 0), (1.7, 0)], mask=[(0, 0), (.40, 24), (.58, 24), (.68, 12), (.78, 22), (.90, 10), (1.5, 0), (1.7, 0)]))
def harpoon(S):
    """the tongue: the mouth opens a little, holds quite still, and it is out and in you before you hear it; then he reels it in"""
    return keyed(S, 1.8, dict(neck=[(0, (0, 0, 0)), (.4, (12, 0, 0)), (.62, (12, 0, 0)), (.70, (3, 0, 0)), (1.0, (2, 0, 0)), (1.35, (12, 0, 0)), (1.8, (0, 0, 0))], head=[(0, (0, 0, 0)), (.4, (-8, 0, 10)), (.62, (-14, 0, 10)), (.70, (-13, 0, 0)), (.95, (0, 0, -8)), (1.2, (-6, 0, 6)), (1.8, (0, 0, 0))], jaw=[(0, 0), (.4, 14), (.62, 15), (.70, 18), (1.35, 15), (1.5, -8), (1.8, 0)], tongue=[(0, 0), (.62, -.04), (.70, 1), (.95, .97), (1.38, 0), (1.8, 0)], z=[(0, 0), (.62, 4), (.70, -3), (1.2, 3), (1.8, 0)],
        maskjaw=[(0, 0), (.36, 16), (1.4, 16), (1.55, 0), (1.8, 0)], mask=[(0, 0), (.36, 22), (1.4, 22), (1.55, 0), (1.8, 0)]))
def reap(S):
    """he stands up on his hind legs, the scythes open like a mantis, and both come down across each other"""
    a = [(0, WRIST), (.22, (19, 24, -26)), (.42, (25, 48, -32)), (.75, (30, 70, -26)), (1.1, (32, 76, -18)), (1.28, (13, 36, -56)), (1.40, (5, 22, -48)), (1.8, (7, 21, -44)), (2.12, (20, 47, -34)), (2.4, (22, 46, -26)), (2.7, (19, 20, -20)), (3.0, WRIST)]; b = [(0, FOLD), (.18, FOLD), (.42, (-92, 0, -10)), (.75, (-118, 0, -4)), (1.1, (-112, 0, 0)), (1.28, (-195, 24, 0)), (1.40, (-230, 44, 0)), (1.8, (-238, 42, 0)), (2.12, (-205, 20, 0)), (2.4, (-140, 6, -6)), (2.7, (-88, 0, -12)), (3.0, FOLD)]; late = lambda k: [(t + (.04 if 1.2 < t < 1.5 else 0), v) for t, v in k]
    return keyed(S, 3.0, dict(y=[(0, 0), (.7, 1), (1.1, 1.5), (1.32, -2), (1.8, -2), (3.0, 0)], z=[(0, 0), (.7, 4), (1.1, 5), (1.32, -8), (1.8, -6), (3.0, 0)], pitch=[(0, 0), (.7, 34), (1.1, 38), (1.32, 5), (1.8, 3), (3.0, 0)], neck=[(0, (0, 0, 0)), (.7, (-12, 0, 0)), (1.1, (-8, 0, 0)), (1.32, (8, 0, 0)), (3.0, (0, 0, 0))], head=[(0, (0, 0, 0)), (.7, (-16, 0, 0)), (1.1, (-18, 0, 0)), (1.32, (0, 0, 0)), (3.0, (0, 0, 0))], jaw=[(0, 0), (.6, -8), (.9, 26), (1.25, 30), (1.4, -8), (3.0, 0)], maskjaw=[(0, 0), (.6, 0), (.85, 34), (1.3, 34), (1.42, 0), (3.0, 0)], mask=[(0, 0), (.6, 0), (.85, 16), (1.3, 16), (1.42, 0), (3.0, 0)], tailup=[(0, 0), (.7, -34), (1.32, 12), (3.0, 0)], hand_l=a, hand_r=late(a), blade_l=b, blade_r=late(b)))
def all_(S): import chains, grab; return chains.hang(S, grab.carry(S, {"idle": (idle(S), 5.0, True), **({"idle_loose": (loose(S), 5.0, True)} if getattr(S, "torn", ()) else {}), "walk": (walk(S), 2.2, True), "scissor": (scissor(S), 1.7, False), "harpoon": (harpoon(S), 1.8, False), "reap": (reap(S), 3.0, False), "roar": (grab.roar(keyed, S), 3.0, False), "skewer": (grab.skewer(keyed, S), 2.6, False), "devour": (grab.devour(keyed, S), 3.8, False)}), 1.3 if not SHUT[0] else 4.2)
if __name__ == "__main__":
    from PIL import Image; from mesh import seen; from armour import dressed; import exo, armour, os; look = os.environ.get("LOOK", ""); armour.LOOK[0] = int(look or armour.LOOK[0])          # LOOK=1, 2 or 3: one of the three versions of the steel, written beside the others
    WHO = {"naked": build, "armour": dressed, "frame": exo.frame, "hull": exo.hull, "rams": exo.rams}
    for who in [a for a in sys.argv[1:] if a in WHO] or ("naked", "armour"):
        S, B = WHO[who](); SHUT[0] = 7. if who != "naked" else 0.; M = all_(S); B.paint(); far = [M[k][0][int(i * len(M[k][0]))].bones() for k, i in (("idle", 0), ("reap", .25), ("reap", .37), ("reap", .47), ("scissor", .33), ("scissor", .5), ("walk", .15), ("walk", .65), ("harpoon", .42), ("reap", .30), ("reap", .42), ("reap", .8), ("reap", .7))]; import blown; far += [M["roar"][0][30].bones(), M["roar"][0][44].bones(), M["skewer"][0][11].bones(), M["devour"][0][36].bones()]
        if who in ("hull", "naked"):          # what the fight shows decides which faces are left out: arms in the air, standing up, lying
            import fight; fight.ONLY = {"sweep_l", "chop_l", "back_l", "stomp", "spill_l", "skewer"}; keep_ = SHUT[0]; Q = fight.all_(S, 2 if who == "hull" else 3); SHUT[0] = keep_; fight.ONLY = None; far += [Q[k][0][t].bones() for k, t in (("sweep_l", 7), ("sweep_l", 10), ("sweep_l", 15), ("sweep_l", 19), ("sweep_l", 26), ("chop_l", 10), ("chop_l", 15), ("chop_l", 24), ("back_l", 6), ("back_l", 14), ("stomp", 21), ("stomp", 26), ("stomp", 32), ("spill_l", 14), ("skewer", 11), ("skewer", 26))]; far += [Q["run"][0][i].bones() for i in (0, 4, 8, 11)]
            if who == "hull": fight.ONLY = {"hang", "cut"}; Q = fight.all_(S, 1); fight.ONLY = None; far += [Q["hang"][0][0].bones(), Q["cut"][0][20].bones()]
            if who == "naked": fight.ONLY = {"split"}; Q = fight.all_(S, 3); fight.ONLY = None; far += [Q["split"][0][t].bones() for t in (58, 66, 74, 100)]
        eyes = [(y, p) for y in range(0, 360, 45) for p in (6, 38)] + [(150, -30), (30, -30), (90, 75), (230, -30)]; look_ = lambda off: (lambda I: np.bincount(I, seen([B.quads[i] for i in I], far, eyes, 7.0, 1000), len(B.quads)).astype(int))(np.array([i for i, q in enumerate(B.quads) if not q.bone.startswith(off)])); v = look_(blown.BLOWN); v = np.maximum(v, look_(blown.WHOLE)) if getattr(S, "torn", ()) else v; B.quads = [q for q, n in zip(B.quads, v) if n > (110 if q.res < 4.3 else 2 if q.bone in ("head", "jaw") and 6 < q.res < 7.5 else 0 if q.bone == "prey" else 3 if q.bone == "tail4" or q.bone.startswith(blown.BLOWN) else 22 if who not in ("naked", "armour") else 5)]
        low = {k: round(min(float((R @ (q.o + q.eu * a + q.ev * b) + t)[1]) for f in M[k][0][::3] for bn in [f.bones()] for q in B.quads if q.bone != "prey" for R, t in [bn[q.bone]] for a in (0, 1) for b in (0, 1)), 1) for k in M}; print(who, len(B.quads), "faces", len(S.names()), "bones; lowest point", low)
        if "write" in sys.argv: D = HERE / "models/game" / (who + (f"_{look}" if look else "")); print(write(D, f"ares_{who}", S, B, M), check(D, f"ares_{who}", S, B, M))
        else:
            for k, y, p in (("q", 142, 8), ("side", 90, 4), ("front", 180, 4)): shot(B, M["idle"][0][0], f"/tmp/ares_{who}_{k}.png", y, p)
            shot(B, M["idle"][0][0], f"/tmp/ares_{who}_arm.png", 112, 10, 15, 900, 640, (14, 30, -8)); shot(B, M["idle"][0][0], f"/tmp/ares_{who}_hind.png", 60, 14, 13, 900, 640, (8, 26, 34)); shot(B, M["reap"][0][22], f"/tmp/ares_{who}_up.png", 125, 2, 8, 900, 640, (0, 46, -10))
            shot(B, M["scissor"][0][10], f"/tmp/ares_{who}_head.png", 118, 4, 11, 900, 640, (0, 32, -56)); ims = []
            for k, u in (("walk", .15), ("walk", .65), ("harpoon", .42), ("scissor", .33), ("reap", .16), ("reap", .37), ("reap", .47), ("reap", .8)): shot(B, M[k][0][int(u * len(M[k][0]))], f"/tmp/_{who}.png", 128, 8, 3.0, 450, 400, (0, 36, -16)); ims.append(Image.open(f"/tmp/_{who}.png").copy())
            o = Image.new("RGB", (1800, 800)); [o.paste(im, (450 * (j % 4), 400 * (j // 4))) for j, im in enumerate(ims)]; o.save(f"/tmp/ares_{who}_moves.png")
