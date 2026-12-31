"""THE DARK (T59, his order 2026-12-31): the last two bodies throw no dung.
    well(M)    body 3: what holds him pulls both arms and the head back, the chest opens upwards, swells twice, and the dark comes out between the ribs. Event `well` five times: what flies is the fight's business
    cast(M)    body 4: nothing is taken into the hand. The free (left) arm goes far back behind his ear, the hip goes first, and he throws what the arm is made of: a worm of vein and flesh, or, when it hangs by a thread, the hand itself. Event `cast` in the picture in which it leaves
python3 dark.py          -> contact sheets in /tmp/moves
python3 dark.py add      -> writes both clips and the flying hand into models/game (then install.py)"""
from basics import *
def well(M, n=74):
    hm, r0, l0, b0, c0 = ends_(M); go = 38; sh = lambda i, k: k * math.sin(i * 2.6)
    A = shade_act(M, n, [(10, (0, 6, 3, -16, 0, -3)), (20, (0, 10, 6, 4, 0, 0)), (28, (0, 11.5, 7, 12, 3, 2)), (34, (0, 12, 8, 17, -2, 0)), (go, (0, 9, 1, -4, 0, 0)), (go + 5, (0, 6.5, -3, -22, 0, 0)), (go + 14, (0, 6, -2, -19, 0, -2))],
        [(10, (-22, 0, 4)), (20, (10, 0, 0)), (25, (16, 3, 0)), (28, (13, -2, 0)), (34, (27, 0, 0)), (go, (12, 0, 0)), (go + 5, (-24, 0, 0)), (go + 14, (-20, 0, 3))],
        [(10, (-24, 0, -8)), (20, (22, 0, 0))] + [(i, (30 + sh(i, 2), sh(i + 1, 6), sh(i, 7))) for i in range(24, go - 1, 3)] + [(go + 1, (24, 0, 0)), (go + 6, (-22, 0, 8)), (go + 15, (-16, -4, -6))], [(12, 6), (22, 30), (34, 52), (go + 4, 40), (go + 16, 18)],
        dict(swing=[(10, (30, -50, .72)), (20, (120, -24, .84)), (34, (142, -14, .92)), (go + 1, (118, -20, .95)), (go + 6, (70, -44, .92)), (go + 16, (56, -46, .84))], blade=[(20, (.6, .5, .3, .2)), (34, (.7, .6, .2, .3)), (go + 6, (.6, .1, .3, -.6))]), (9, 19, 33, go))
    A.k["L"] = {**A.k.get("L", {}), "swing": [(0, l0), (10, (16, -60, .74)), (20, (112, -26, .86)), (34, (138, -12, .94)), (go + 1, (112, -22, .95)), (go + 6, (62, -48, .9)), (go + 16, (40, -60, .84)), (n - 1, l0)], "fingers": [(0, "limp"), (20, "splay"), (go + 4, "splay"), (n - 6, "limp")]}
    F = A.run(); return with_shade(M, *done(M, F, "well", (8, 34), [], events=[dict(frame=10, what="belly"), dict(frame=22, what="swells"), dict(frame=31, what="swells")] + [dict(frame=go + k, what="well", power=k + 1) for k in range(5)], open=(go + 10, n - 6)))
def cast(M, n=66):
    """from the films of a throw (fling.py): foot, hip, shoulder, elbow, and the hand last of all"""
    go = 32; stepz = -13.0
    A = lord_act(M, n, [(9, (2, 5, 8, -8, 22, 5)), (20, (-4, 6.5, 12, 3, 46, 9)), (26, (-3, 5, 10, 0, 40, 7)), (30, (2, 3.4, -1, -16, 4, 0)), (34, (6, 2, -5, -30, -30, -8)), (42, (6, 2.6, -4, -30, -40, -9)), (54, (2, 5.4, 2, -12, -14, -3))],
        [(9, (-4, 16, 4)), (20, (10, 34, 8)), (27, (12, 32, 8)), (31, (0, 2, 0)), (35, (-18, -26, -6)), (44, (-14, -30, -7)), (56, (-6, -8, 0))], [(10, (6, -20, 4)), (22, (4, -38, -4)), (29, (8, -20, 0)), (35, (18, 22, 6)), (46, (8, 26, 4))], [(14, 1), (27, 4), (33, 44), (46, 16)],
        dict(swing=[(16, (50, -46, .84)), (28, (26, -48, .80)), (36, (-18, -38, .78)), (48, (6, -46, .82))], blade=[(20, (.4, .5, .3, -.5)), (36, (.5, .8, .1, .1)), (50, (.4, .4, .3, -.6))]),
        dict(swing=[(9, (70, -26, .82)), (16, (128, 18, .78)), (22, (150, 40, .72)), (27, (148, 44, .74)), (30, (96, 52, .92)), (go, (34, 34, 1.03)), (34, (4, 6, 1.05)), (37, (-20, -20, 1.0)), (43, (-34, -40, .92)), (54, (14, -48, .86))], palm=[(18, (0, .3, .9)), (28, (0, .4, .8)), (go, (0, .1, -1)), (37, (.2, -.8, -.4)), (50, (-.5, -.4, .4))], fingers=[(10, "splay"), (24, "claw"), (go - 1, "claw"), (go + 1, "splay"), (46, "limp"), (58, "claw")]),
        fR=[(0, 34, SR, 14, 0), (46, 50, (-12, -2), 6, 4), (58, 999, SR, 14, 3)], fL=[(0, 12, SL, -14, 0), (20, 26, (12, 6), -34, 6), (32, 46, (10, SL[1] + stepz), -6, 6), (57, 999, SL, -14, 4)], sharp=[(31, 5, .8)], thud=[(32, 1.0)], look=(0, 16, -90))
    F = A.run(); return done(M, F, "cast", (6, 27), [], events=[dict(frame=8, what="veins"), dict(frame=17, what="veins"), dict(frame=go, what="cast")], open=(go + 8, n - 8), plants=dict(R=A.k["feetR"], L=A.k["feetL"]))
def add():
    """one more clip for a body that is finished: nothing else of it is touched"""
    import json, game as GM, engine as E, limbs as LB, changes as CG
    from game import Rig, clip, stilts, stretched, shade_at, joints, readback, from_stance, moves_of, OUT, SCALE
    for ph, name, fn in ((3, "well", well), (4, "cast", cast)):
        M = E.cast(ph, True); M.phase = ph; stance(ph); GM.M_ = M; body_ = f"humbaba_phase{ph}"; G = Rig(M); G.add("away", None, (0, 0, 0)); [G.add(f"seg{k}", "away", (0, 0, 0)) for k in range(14)]; [G.q[q.bone].append(q) for q in __import__("chains").chain_quads()]; HIDE = (np.eye(3), np.zeros(3), 1e-3)
        if ph == 3: Sh = CG.SHADE = stilts(G, M); CG.threads(G)
        S0 = moves_of(ph)["idle"](M)[0][0]; F, x = fn(M); F = from_stance(M, F, x, name, S0); F = LB.decent(M, F, name, 0) if ph == 4 else F; W = [{**p.bones(), "away": HIDE} for p in F]
        if ph == 3: W = [{**w, **(stretched(x["shades"](i)) if "shades" in x else shade_at(Sh, p, i / 20)), **{f"thr{k}": HIDE for k in range(CG.THREADS)}} for i, (w, p) in enumerate(zip(W, F))]
        d = OUT / f"phase{ph}"; an = json.loads((d / f"{body_}.animation.json").read_text()); c = clip(G, W, False); known = {b["name"] for b in json.loads((d / f"{body_}.geo.json").read_text())["minecraft:geometry"][0]["bones"]}; lost = set(c["bones"]) - known; c["bones"] = {k: v for k, v in c["bones"].items() if k in known}
        an["animations"][f"animation.{body_}.{name}"] = c; (d / f"{body_}.animation.json").write_text(json.dumps(an, separators=(",", ":")))
        J = json.loads((d / f"{body_}.joints.json").read_text()); J[name] = [joints(M, p, 0) for p in F]; (d / f"{body_}.joints.json").write_text(json.dumps(J)); I = json.loads((d / f"{body_}.moves.json").read_text()); ev = [{k: e[k] for k in ("frame", "what", "power") if k in e} for e in x["events"]]
        I[name] = dict(seconds=round(len(F) / 20, 2), loop=False, warning=list(x["tell"]), blows=[], events=ev, open=list(x["open"]), strikes=[]); (d / f"{body_}.moves.json").write_text(json.dumps(I)); print(body_, name, len(F), "ticks; bones not in the game's model:", sorted(lost), "| off", readback(G, c, W))
def flying_hand():
    """the torn-off left arm on its way (body `torn`, act fly_b): fingers first, open, turning round its own length. One turn in 12 ticks, for as long as it flies"""
    import json; from game import clip, OUT
    d = OUT / "torn"; g = json.loads((d / "humbaba_torn.geo.json").read_text())["minecraft:geometry"][0]["bones"]; f = d / "humbaba_torn.animation.json"; an = json.loads(f.read_text()); T = an["animations"]["animation.humbaba_torn.off_b"]["bones"]
    class G: names = [b["name"] for b in g]; par = {b["name"]: b.get("parent") for b in g}; piv = {b["name"]: V(*b["pivot"]) * (-1, 1, 1) for b in g}; q = {b["name"]: [1] for b in g}
    root = lambda b: b if not G.par[b] else root(G.par[b]); mine = [b for b in G.names if root(b) == "upperL"]; tips = [G.piv[b] for b in mine if b[0] == "f" and b[1:2].isdigit() and b[2] == "c"]; a = G.piv["upperL"]; tip = np.mean(tips, 0); u = unit(tip - a); mid = a * .35 + tip * .65; Q = frame(V(0, 0, -1), V(0, 1, 0)) @ frame(u, V(0, 1, 0) - u * u[1]).T; out = []
    for i in range(13): R = spin(V(0, 0, -1), i * 30) @ Q; out.append({b: (R, V(0, 6, 0) - R @ mid) if b in mine else (np.eye(3), np.zeros(3), 1e-3) if not G.par[b] else (np.eye(3), np.zeros(3)) for b in G.names})
    c = clip(G, out[:12], True); an["animations"]["animation.humbaba_torn.fly_b"] = c; f.write_text(json.dumps(an, separators=(",", ":"))); m = d / "humbaba_torn.moves.json"; I = json.loads(m.read_text()); I["fly_b"] = dict(seconds=.6, loop=True); m.write_text(json.dumps(I)); print("fly_b", len(json.dumps(c)), "axis now", (Q @ u).round(2), "length", round(float(np.linalg.norm(tip - a)) * 1.55 / 16, 1), "blocks")
if __name__ == "__main__":
    if sys.argv[1:] == ["add"]: add(); flying_hand()
    else:
        import engine
        for ph, fn in ((3, well), (4, cast)):
            M = engine.cast(ph, True); M.phase = ph; stance(ph); F, x = fn(M); check(M, F, x); m = len(F)
            for y in (150, 250): look(M, F, x, out=f"{x['name']}_{y}", frames=[round(j * (m - 1) / 11) for j in range(12)], cols=4, W=330, H=300, sc=2.4, at=(0, 34, -8), yaw=y)
