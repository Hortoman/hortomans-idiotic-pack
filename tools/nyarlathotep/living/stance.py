"""How he stands, and the one function every move goes through: king(M, **what) -> Pose. Cloth and tendrils follow afterwards: finish(M, poses, loop).
    python3 stance.py [out.png]"""
from king import *
FOOT = {"R": V(-11.6, 2.4, -6.5), "L": V(10.6, 2.4, 6.0)}
STAND = dict(hips=V(0, -2.6, 1.0), hipturn=(4, 5, 0), bow=(9, 10, 12), twist=0.0, tilt=5.0, armR=V(-23, 25, -9), poleR=V(-1, .25, .7), armL=V(31, 41, -23), poleL=V(1, -.15, .9), rod=V(.13, 1, -.07), limp=0.0, lag=0.0, axis=V(1, 0, 0), face=(2, -4, 0), jaw=0.0, neck=(4, 0, 0), handR=(0, 0, 0), curlR=0.0, cage=0.0, maw=0.0, bite=(0, 0, 0, 0), a0=(0, 0, 0, 0), a1=(0, 0, 0, 0), a2=(0, 0, 0, 0), a3=(0, 0, 0, 0), a4=(0, 0, 0, 0), short=(0, 0, 0, 0, 0), feet=FOOT)
# the second body: it carries him more than he carries it. The arms of his back are awake (a0..a4: where each tip wants to be, and how much), the hand he does not use hangs
STAND2 = {**STAND, **dict(npole=(.35, .9, .1), hips=V(0, -4.0, 3.0), hipturn=(6, 3, 0), bow=(6, 6, 4), tilt=-5.0, armR=V(-24, 27, -7), armL=V(24, 26, -3), poleL=V(1, .25, .7), curlR=14.0, curlL=8.0, handL=(0, 0, 0), face=(6, 8, 12), jaw=14.0, cage=16.0, bite=(-8, 70, -46, 1), a0=(-62, 30, -10, 1), a1=(-62, 96, 14, 1), a2=(16, 134, 34, 1), a3=(64, 88, 18, 1), a4=(64, 24, -6, 1))}
stand = lambda M: STAND2 if M.phase == 2 else STAND
def king(M, **k):
    q = {**stand(M), **k}; S = M.S; P = Pose(S); hx, hy, hz = q["hipturn"]; P.root("hips", ry(hy) @ rz(hz) @ rx(-hx), S["hips"]["head"] + q["hips"]); b = q["bow"]; tw = q["twist"] / 3
    for n, a in zip(("spine1", "spine2", "chest"), b): P.turn(n, ry(tw) @ rx(-a) @ rz(q["tilt"] / 3))
    P.turn("neck", ry(q["neck"][1]) @ rx(sum(b) * .55 - q["neck"][0]) @ rz(q["neck"][2])); yaw = math.degrees(math.atan2(P.R["chest"][0, 2], P.R["chest"][2, 2])); up_ = ry(yaw) @ rx(-(b[0] + b[1] + b[2]) * .20) @ rz(-9); P.world("sun", between(P.R["chest"], up_, .92))
    for e, n in ((-1, "R"), (1, "L")): P.turn("clav" + n, rz(q.get("shrug" + n, 0) * e) @ ry(q.get("push" + n, 0) * e)); P.limb(("upper" + n, "fore" + n), q["arm" + n], q["pole" + n])
    P.cage, P.maw = float(q["cage"]), float(q["maw"]); P.npole = q.get("npole"); P.bite, P.arms, P.short = q["bite"], [q[f"a{c}"] for c in range(5)], q["short"]; foreR = P.R["foreR"]; P.world("handR", foreR @ rx(-q["handR"][0]) @ rz(q["handR"][2]) @ ry(q["handR"][1])); M.phase > 1 and P.world("handL", P.R["foreL"] @ rx(-q["handL"][0]) @ rz(-q["handL"][2]) @ ry(-q["handL"][1])); M.phase > 1 or P.world("handL", frame(q["rod"], unit(P.tail("foreL") - P.H["foreL"]) * .7 + V(0, 0, -.45)) @ frame(M.rod, M.fing["L"][2]).T)
    F, th = M.fing["R"][:2]; ax = np.cross(M.fing["R"][2], -M.fing["R"][3])
    for i, row in enumerate(F): [P.turn(n, spin(ax, q["curlR"] * (1, .9, .6)[j] + (3, -2, 1, 5)[i] * (j == 0))) for j, n in enumerate(row)]
    if M.phase > 1: F, th = M.fing["L"][:2]; ax = np.cross(M.fing["L"][2], -M.fing["L"][3]); [P.turn(n, spin(ax, q["curlL"] * (1, .9, .6)[j] + (3, -2, 1, 5)[i] * (j == 0))) for i, row in enumerate(F) for j, n in enumerate(row)]
    f = q["face"]; P.look, P.limp, P.lag, P.jaw = ry(f[1]) @ rx(-f[0]) @ rz(f[2]), float(q["limp"]), float(q["lag"]), float(q["jaw"]); P.axis = np.asarray(q["axis"], float); P.rod = P.R["handL"]; M.phase > 1 or rope(M, P, [P.rod] * 4)
    for e, n in ((-1, "R"), (1, "L")):
        ft = q["feet"][n]; ft, yaw, roll = (ft, 0, 0) if isinstance(ft, np.ndarray) else ft; Y = ry(yaw); toe = np.asarray(ft, float); hock = toe + Y @ rx(roll) @ (S["meta" + n]["head"] - S["meta" + n]["tail"]); P.limb(("thigh" + n, "shin" + n), hock, Y @ V(e * .25, .1, -1)); P.aim("meta" + n, toe - P.tail("shin" + n), Y @ V(0, 0, -1)); P.world("foot" + n, Y @ rx(roll * .0)); P.aim("heel" + n, P.at("meta" + n, M.heel[n]) - P.seat("heel" + n), P.R["shin" + n] @ S["heel" + n]["F"][:, 2])
    return P
def rope(M, P, R):
    """the torn spine and what sits on it. R: how the hand was turned now and a little while ago, once for each joint. limp 0: the skull looks where it likes; 1: it goes where the spine throws it, face first when it is swung round `axis`"""
    P.turn("scep"); [P.world(n, R[i + 1]) for i, n in enumerate(("sc1", "sc2"))]; d = unit(R[3] @ M.rod); P.world("skull", between(P.look, frame(d, np.cross(d, unit(P.axis)) + 1e-3) @ frame(M.rod, V(0, 0, -1)).T, P.limp)); P.turn("jaw", spin(M.skull.R @ V(1, 0, 0), -P.jaw))
# ---- what hangs. Each chain wants its own shape, turned less than the chest is, and gets there late
HANG = [("cape%d" % c, 6, .72, .30) for c in range(5)]
def finish(M, poses, loop=False, dt=1 / 30, seed=1, wild=1.0):
    """gravity, drag and the memory of a shape; the floor and his own legs push the cloth away"""
    S = M.S; n = len(poses)
    for i, P in enumerate(poses):
        if P.lag and M.phase == 1:                                                                                # a whip: every joint does what the hand did a moment ago
            def ago(d): x = i - d; x = x % n if loop else max(0, x); a = int(math.floor(x)); return between(poses[a].rod, poses[(a + 1) % n if loop else min(n - 1, a + 1)].rod, x - a)
            rope(M, P, [P.rod] + [ago(P.lag * k) for k in (.33, .66, 1.0)])
    order = list(range(n)) * (3 if loop else 1); order = [0] * 24 + order; X = {}; Vv = {}; keep = {}
    for step, i in enumerate(order):
        P = poses[i]
        for name, m, hang, lag in HANG:
            par = S[name + "0"]["par"]; root = P.at(par, S[name + "0"]["head"]); R = P.R[par]; prev = root; yaw = math.atan2(R[0, 2], R[2, 2]); Y = ry(math.degrees(yaw))
            for j in range(m):
                b = f"{name}{j}"; d0 = S[b]["tail"] - S[b]["head"]; L = S[b]["L"]; c_ = int(name[4]); ph = 2 * math.pi * ((i / n if loop else i * dt / 4) * (1 + (loop and n > 100)) + .23 * c_ - .17 * j); want = unit(unit((R @ d0) * (1 - hang) + (Y @ d0) * hang) + (.05 + .04 * j) * V(math.sin(ph), .4 * math.cos(ph), .7 * math.sin(ph + c_))); x = X.get(b, prev + want * L); v = Vv.get(b, V(0, 0, 0)); goal = prev + want * L; v = v * (.80 if j else .7) + (goal - x) * (lag * .5 / (1 + .28 * j)); x = x + v
                if name[:4] == "cape":
                    c = int(name[4]); near_ = [X[f"cape{m_}{j}"] + Y @ (S[b]["tail"] - S[f"cape{m_}{j}"]["tail"]) for m_ in (c - 1, c + 1) if f"cape{m_}{j}" in X]; x = x * .92 + sum(near_) / len(near_) * .08 if near_ else x                       # they keep out of each other
                    ys, zs = zip(*sorted((P.at(g, S[g]["head"])[1], P.at(g, S[g]["head"])[2]) for g in ("hips", "spine1", "spine2", "chest"))); lim = float(np.interp(x[1], ys, zs)) + 10.5; x[2] = max(x[2], lim - (x[0] / 9.0) ** 2 * .9)
                x[1] = max(x[1], 1.6)
                x = prev + unit(x - prev) * L; Vv[b] = v; X[b] = x; prev = x
        if step >= len(order) - n: keep[i] = {k: v.copy() for k, v in X.items()}
    for i, P in enumerate(poses):
        for name, m, _, _ in HANG:
            par = S[name + "0"]["par"]; F0 = P.R[par]
            for j in range(m):
                b = f"{name}{j}"; d0 = unit(S[b]["tail"] - S[b]["head"]); head = P.at(par, S[b]["head"]) if j == 0 else P.tail(f"{name}{j-1}"); d = unit(keep[i][b] - head); cur = F0 @ d0; ax = np.cross(cur, d); g = math.degrees(math.atan2(np.linalg.norm(ax), cur @ d)); P.H[b] = head; P.R[b] = (spin(ax, g) if g > .01 else np.eye(3)) @ F0; F0 = P.R[b]
        for c in range(5):
            names = [f"cape{c}{j}" for j in range(6)]; tx, ty, tz, w = P.arms[c]
            if w > .01:                                                                           # awake: the tip goes where it is sent, and never quite holds still
                old = [P.R[b] for b in names]; tt = i / n if loop else i * dt / 4; sw = [3.2 * math.sin(2 * math.pi * (tt * (1 + c % 2) + .21 * c + .33 * a)) * (ty > 14) for a in range(3)]; P.bow(names, V(tx + sw[0], max(1.2, ty + sw[1]), tz + sw[2]), V((c - 2) * .75, 1.0, .75), .25 * (-1) ** c); new = [P.R[b] for b in names]
                for j, b in enumerate(names): P.world(b, between(old[j], new[j], min(1, w)))
            if P.short[c] > .01:                                                                  # torn off: the stump draws back into itself, and grows again
                for j in (3, 4, 5): pr = names[j - 1]; P.world(names[j], P.R[names[j]]); P.H[names[j]] = P.tail(pr) - (P.tail(pr) - P.H[pr]) * .90 * float(P.short[c])
        t = i / max(1, n) if loop else i * dt / 3.2                                             # the living things in the neck: each on its own time, whole turns in a loop
        for a, (row, _) in enumerate(M.tend):
            for j, b in enumerate(row): ph = 2 * math.pi * (t * (1 + a % 2) + .31 * a - .13 * j); P.turn(b, rx(wild * (4 + 5 * j) * math.sin(ph)) @ rz(wild * (3 + 4.5 * j) * math.cos(ph + a)))
        # it breathes, he does not: the head sways behind the gate, pushes, and the gate gives a little. cage: degrees; maw: 0 lies in there, 1 looks out
        b_ = math.sin(2 * math.pi * t * (2 if n > 100 or not loop else 1)); o_ = P.cage + 3.5 * max(0, b_); P.turn("ribR", ry(o_)); P.turn("ribL", ry(-o_)); m_ = P.maw
        for j, b in enumerate(M.maws): ph = 2 * math.pi * (t * (2 if n > 100 or not loop else 1) - .16 * j); P.turn(b, ry((5 + 3 * min(j, 2)) * math.sin(ph + 1) * (1 - .5 * m_)) @ rx((3 + 2 * min(j, 2)) * math.cos(ph) + m_ * (-16, -12, 6, 0, 0, 0, 0)[j]))
        if M.phase > 1:                                                                          # the worm with his head on: it sways like something that weighs you up, and the skull stays level whatever the neck does
            tt = 2 * math.pi * t; g = V(*P.bite[:3]) + V(2.6 * math.sin(tt), 1.4 * math.sin(2 * tt + .6), 1.6 * math.cos(tt)) * float(P.bite[3]); P.chain(M.maws, g, V(*P.npole), 1.0); d_ = P.tail(M.maws[-1]) - P.H[M.maws[-1]]; P.world("skull", P.look @ rz(3 * math.sin(tt + 1))); P.turn("jaw", rx(-P.jaw)); continue
        if P.bite[3] > .01:                                                                       # it goes for you, neck and all; the head stays level
            old = [P.R[b] for b in M.maws]; P.chain(M.maws, V(*P.bite[:3]), V(.3, 1, 0), .5); new = [P.R[b] for b in M.maws]; new[-1] = between(new[-1], frame(unit(V(*P.bite[:3]) - P.H["spine2"] + V(0, -4, -14)), V(0, 1, 0)) @ frame(unit(S[M.maws[-1]]["tail"] - S[M.maws[-1]]["head"]), V(0, 1, 0)).T, .8); [P.world(b, between(o, w_, min(1, P.bite[3]))) for b, o, w_ in zip(M.maws, old, new)]
        for j in range(3):                                                                       # the lower end hangs, a little behind the hand
            past = poses[(i - 3 - 2 * j) % n if loop else max(0, i - 3 - 2 * j)]; d = unit((past.H["handL"] - P.H["handL"]) * .10 + V(.12 * math.sin(2 * math.pi * t - j), -1, .15) + .5 * (P.rod @ (S["tail1"]["tail"] - S["tail1"]["head"])) / 4); P.aim(f"tail{j+1}", between(P.rod, np.eye(3), .3 + .3 * j) @ unit(S[f"tail{j+1}"]["tail"] - S[f"tail{j+1}"]["head"]) * .5 + d * .8, V(0, 0, -1))
    return poses
if __name__ == "__main__":
    import time; o = sys.argv[1] if len(sys.argv) > 1 else "/tmp/stance.png"; M = King(phase=int(sys.argv[2]) if len(sys.argv) > 2 else 1); print("faces", len(M.B.quads), "bones", len(M.S.b)); P = finish(M, [king(M, jaw=8)])[0]; print({k: round(v, 2) for k, v in P.miss.items() if v > .1}); sheet(M, o, P, at=(0, 48, -3), W=640); c = P.at("skull", M.skull(0, 7, 0)); sheet(M, o.replace(".png", "_chest.png"), P, views=((180, 2), (150, 4), (215, -10), (30, 10)), sc=13, W=500, H=560, at=P.at("chest", V(0, 67, 2))); sheet(M, o.replace(".png", "_leg.png"), P, views=((180, 4), (100, 4), (62, 8), (240, 6)), sc=14, W=500, H=640, at=P.at("shinL", M.S["shinL"]["head"]) + V(-8, -4, 0)); sheet(M, o.replace(".png", "_hand.png"), P, views=((180, 4), (100, 4), (250, 8), (300, 6)), sc=18, W=500, H=640, at=P.at("foreR", M.S["handR"]["head"])); sheet(M, o.replace(".png", "_face.png"), P, views=((180, 2), (146, 4), (214, -14), (95, 3)), sc=14.5, W=500, H=560, at=c)
