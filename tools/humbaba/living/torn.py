"""What comes off lies there: the four limbs of phase 4 as a thing of their own (models/<GAME>/torn). off_a..off_d: it flies out, turns over once, hits the ground, bounces, closes its fingers twice more, and is still. gone_a..gone_d: it sinks into what it has bled.
python3 torn.py          a right arm, b left arm, c right leg, d left leg"""
from game import *
import game as GM, limbs as LB
from limbs import *
from fight import mixed
from scipy.spatial.transform import Rotation as RO
LET = {"a": ("R", 1, "upper"), "b": ("L", 2, "upper"), "c": ("R", 4, "thigh"), "d": ("L", 8, "thigh")}; N, LAND, SINK = 90, 15, 30; HID = (np.eye(3), np.zeros(3), 1e-3)
def rags(top, h0, u, L, cut, r, rg):
    """the end that was inside him: torn sleeve and splintered bone, pointing back to where it belongs"""
    out = []; a = unit(np.cross(u, (0, 0, 1.))); c = np.cross(u, a); mid = h0 + u * cut * L; back = -u
    for n_, rr, len_, bone in ((7, r, 4.2, False), (3, 1.2, 7.5, True)):
        for k in range(n_):
            t0, t1 = k * 2 * math.pi / n_, (k + 1.12) * 2 * math.pi / n_; e0, e1 = (a * math.cos(z) + c * math.sin(z) for z in (t0, t1)); z = Quad(); z.o = mid + e0 * rr; z.eu = (e1 - e0) * rr; z.ev = back * len_ * (.6 + .7 * rg.random()) + (e0 + e1) * (.25 * rr if not bone else -.3); z.n = unit(e0 + e1); z.bone, z.two, z.f, z.res = top, True, None, 6
            w, h_ = (10, 34) if bone else (20, 28); g = rg.random((w, h_, 1)); T = (np.array((206, 188, 150)) * (.7 + .3 * g) if bone else np.array((122, 14, 14)) * (.45 + .9 * g)).astype(np.float32)
            if bone: T[:, :int(h_ * .5)] = np.array((110, 20, 16)) * (.5 + .7 * g[:, :int(h_ * .5)])
            else:
                for i in range(w): T[i, h_ - rg.integers(0, h_ // 2):] = np.nan
            z.tex = T; out.append(z)
    return out
def main():
    M = E.cast(4, True); M.phase = 4; stance(4); HOME(M); G0 = Rig(M); G = Rig(M, True); G.names, G.par, G.piv, G.q = [], {}, {}, {}; rg = np.random.default_rng(11); limb = {}
    MV = LB.MOVES(0); A = LB.MOVES(4)["idle"](M)[0][0]; D = MV["death"](M)[0][-1]; GM.M_ = M
    for k, (q, bit, up) in LET.items():
        dead = [b for b in M.S.names() if b in LB.bare(M, bit) and b != "sword" and not b.startswith("link")]; top = up + q; S = M.S[top]; h0, u, L = S["head"], unit(S["tail"] - S["head"]), S["L"]; limb[k] = (top, dead)
        for b in dead:
            G.add(b, None if b == top else M.S[b]["par"], M.S[b]["head"]); G.q[b] = [x for x in G0.q[b] if b != top or ((x.o + (x.eu + x.ev) / 2) - h0) @ u > .30 * L]
        G.q[top] += rags(top, h0, u, L, .32, 3.2 if up == "upper" else 3.5, rg)
    C, info = {}, {}; hide = lambda k: {b: HID if b == t else HID[:2] for z, (t, B_) in limb.items() if z != k for b in B_}
    for k, (top, bones) in limb.items():
        q = LET[k][0]; sd = SD[q]; pts = {b: np.concatenate([np.array([x.o, x.o + x.eu, x.o + x.ev, x.o + x.eu + x.ev]) for x in G.q[b]]) for b in bones if G.q[b] and not b.startswith("blood")}
        cloud = lambda T: np.concatenate([p @ T[b][0].T + T[b][1] for b, p in pts.items()])
        twitch = lambda i: (0 if i < 0 else 1.0) * (mj(i, 2, LAND)) - .34 * (mj(i, 34, 37) - mj(i, 38, 46)) - .26 * (mj(i, 52, 54) - mj(i, 55, 64)) - .14 * (mj(i, 74, 76) - mj(i, 77, 84))
        T0 = A.bones(); X0 = cloud(T0); c0 = X0.mean(0); T1 = mixed(M, A, D, 1.0).bones(); X1 = cloud(T1); c1 = X1.mean(0)
        U = np.linalg.svd(X1 - c1, full_matrices=False)[2]; long_, flat_ = U[0], U[2]; best = None          # it comes to rest on its broad side, along the ground, pointing away from him
        for s1 in (1, -1):
            for s2 in (1, -1):
                l, f = long_ * s1, flat_ * s2; m_ = np.cross(l, f); a_ = np.stack([l, f, m_], 1); tl = unit(V(sd * .8, 0, .6)); b_ = np.stack([tl, V(0, 1, 0), np.cross(tl, V(0, 1, 0))], 1); R = b_ @ a_.T; an = np.linalg.norm(RO.from_matrix(R).as_rotvec()); best = (an, R) if best is None or an < best[0] else best
        rv = RO.from_matrix(best[1]).as_rotvec(); ax = unit(V(.35, .15, -sd)); spin = 2 * math.pi; F = []; far = V(sd * 30, 0, 12); ground = None
        for i in range(N + SINK):
            j = min(i, N - 1); Ti = mixed(M, A, D, max(0.0, min(1.0, twitch(j)))).bones(); X = cloud(Ti); c = X.mean(0); e = j / LAND
            w = min(1.0, e) ** .85; R = RO.from_rotvec(rv * w).as_matrix() @ RO.from_rotvec(ax * spin * w).as_matrix(); b2 = (j - LAND) / 7
            if 0 < b2 < 1: R = RO.from_rotvec(ax * .22 * math.sin(math.pi * b2)).as_matrix() @ R
            Y = (X - c) @ R.T; low = Y[:, 1].min(); slide = min(1.0, e) + (.16 * (1 - math.exp(-(j - LAND) / 5)) if j > LAND else 0); p = c0 + far * slide
            fly = c0[1] + 46 * e - (c0[1] + 46 + low * 0) * e * e if e < 1 else -99; hop = 5.5 * 4 * b2 * (1 - b2) if 0 < b2 < 1 else 0; p[1] = max(fly, -low - .5 + hop)
            if i >= N: s = (i - N) / SINK; p[1] -= 26 * s * s
            F.append({**hide(k), **{b: (R @ Rb, R @ (tb - c) + p) for b, (Rb, tb) in Ti.items() if b in bones}})
        C[f"off_{k}"] = (F[:N], False); C[f"gone_{k}"] = (F[N - 1:], False); at_ = [round(float(v) * SCALE / 16, 2) for v in (c0[0] + far[0] * 1.16, 0, c0[2] + far[2] * 1.16)]
        info[f"off_{k}"] = dict(seconds=N / 20, loop=False, events=[dict(frame=f, what=w, power=at_) for f, w in ((LAND, "limb_falls"), (LAND + 7, "limb_falls"), (36, "limb_twitches"), (54, "limb_twitches"), (75, "limb_twitches"))]); info[f"gone_{k}"] = dict(seconds=round((SINK + 1) / 20, 2), loop=False)
    C = {"idle": (C["off_a"][0][-1:] * 2, True), **C}; info = {"idle": dict(seconds=.1, loop=True), **info}; save("humbaba_torn", G, C, info)
if __name__ == "__main__": main()
