"""The 15 crippled bodies of phase 4 as files of the game. They share one model and one sheet (phase4x); each has a folder of its own with its moves (phase4a, phase4ac, ...), because each is an entity of its own: low ones get a low box, and no animation controller has two hundred doors.
python3 limbs_game.py [state ...]   ("x": the model)      -> models/<GAME>/phase4*"""
from game import *
import game as GM, limbs as LB
from limbs import *
NAME = "humbaba_phase4x"; H1 = (np.eye(3), np.zeros(3), 1e-3)
def tol_(b): return (.7, .10) if b.startswith(FINE) or b == "sword" else (9.0, .5) if b.startswith(("blood", "link", "tongue", "drool", "gut")) else (4.0, .35)              # cripples move fast and there are fifteen of them: looser than the whole one
def body():
    M = E.cast(4, True); M.phase = 4; stance(4); HOME(M); ST = LB.stumps(M); G = Rig(M); G.par["sword"] = None; G.names.remove("sword"); G.names.insert(0, "sword"); lk = [b for b in G.names if b.startswith("link")]; [G.names.remove(b) for b in lk]; G.names[1:1] = lk
    for b, (p, h0, Q) in ST.items(): G.add(b, p, h0); G.q[b] = Q
    import gibbet as GB
    EY = GB.Eye(M); G.add("eye", "head", EY.c); G.q["eye"] = list(EY.B.quads); return M, G, ST, EY
def model():
    M, G, ST, EY = body(); d = OUT / "phase4x"; d.mkdir(parents=True, exist_ok=True); geo, im = G.geometry(NAME); from PIL import Image
    (d / f"{NAME}.geo.json").write_text(json.dumps(geo, separators=(",", ":"))); Image.fromarray(im).save(d / f"qol_{NAME}_a.png", optimize=True); print(NAME, sum(map(len, G.q.values())), "faces", len(G.names), "bones", im.shape[:2], flush=True)
def rejoin(M, F, x, a, S0):
    """every blow of a cripple begins and ends in the stance of his own idle: else the next one starts with a jump"""
    if x["loop"] or a in ("death", "stagger", "idle"): return F
    from fight import mixed; n = len(F); F = list(F); T = x["travel"]; k = 6 if not x.get("hits") else min(6, max(2, x["hits"][0]["frame"] - 8)); e = 10
    if x.get("frm", "H") == "H": F[:k] = [mixed(M, GM.moved_z(S0, T[i]), F[i], mj(i, 0, k)) for i in range(k)]
    if x.get("to", "H") == "H" and a not in ("seize", "snap"): F[n - e:] = [mixed(M, F[i], GM.moved_z(S0, T[i]), mj(i, n - e, n - 1)) for i in range(n - e, n)]
    return F
def state(m):
    M, G, ST, EY = body(); dead = LB.bare(M, m); c = LB.code(m); name = f"humbaba_phase4{c}"; C, info, J, X = {}, {}, {}, {}; tops = {b for b in dead if M.S[b]["par"] not in dead}
    GM.tol = tol_; S0 = None
    import limbs_kill as LK
    for a, fn in {**LB.MOVES(m), **LK.cuts(m)}.items():
        GM.M_ = M; F, x = GM.quicker(*fn(M), a, .84 if a.endswith("_late") else .74 if a in ("leap", "chop", "roll") else .64, .60) if a not in ("stagger", "death") and not a.startswith(("seize", "snap")) else fn(M); road = [round(float(z) * SCALE / 16, 2) for z in x["travel"]]; S0 = F[0] if a == "idle" else S0; F = rejoin(M, F, x, a, S0); F = LB.decent(M, F, a, m); J[a] = [joints(M, p, t) for p, t in zip(F, x["travel"])]; X[a] = x; W = []
        for i, (P, z) in enumerate(zip(F, x["travel"])):
            T = P.bones(); w = {b: (R, t - V(0, 0, z)) for b, (R, t) in T.items() if b not in dead}
            for b in tops: w[b] = (*[(R, t - V(0, 0, z)) for R, t in (T[M.S[b]["par"]],)][0], 1e-3)          # what is gone is a point at its joint; what hangs on it is gone with it
            for b in ST: l = b[5:]; w[b] = (T[l][0], T[l][1] - V(0, 0, z)) if l in dead else (*w[M.S[l]["par"]][:2], 1e-3)
            o = mj(i, 86, 90) * (.25 if i in (93, 94) else 1) if a == "death" else 0
            if o > 0: R, t = EY.at(P, (0, 14, -90), 1.0)["eyeR"]; w["eye"] = (R, t - V(0, 0, z), (max(1e-3, o),) * 3)
            else: w["eye"] = (*w["head"][:2], 1e-3)
            W.append(w)
        C[a] = (W, bool(x["loop"])); y = dict(seconds=round(len(F) / 20, 2), loop=bool(x["loop"]), warning=list(x.get("tell", (0, 0)))); info[a] = y
        for k in ("open", "behind"):
            if x.get(k): y[k] = x[k]
        if x.get("player"): y["held"], y["victim"] = x["feet"], 1; GM.VICTIM[f"4{c}_{a}"] = x["player"]
        if x.get("events"): y["events"] = [{z: e[z] for z in ("frame", "what", "power") if z in e} for e in x["events"]]
        if x["loop"] and x.get("speed"): y["blocks_a_second"] = round(x["speed"] * SCALE / 16, 2)
        if abs(road[-1]) > .1: y["road"] = road
        y["strikes"] = GM.strikes(4, a, J[a], x)
        y["reach"] = GM.reach_of(J[a], y["strikes"], road)
        if a == "death": h_ = F[-1]; pl = lambda p: [round(float(v) * SCALE / 16, 2) for v in p]; y["hilt_at"], y["eye_at"] = pl(h_.at("sword", M.S["sword"]["head"])), pl(EY.at(h_, (0, 14, -90), 1.0)["eyeR"][0] @ EY.c + EY.at(h_, (0, 14, -90), 1.0)["eyeR"][1])
    GM.keep_victims(); skip = dead - tops; G.names = [b for b in G.names if b not in skip]; an = {}; worst = {}
    for k, (F, l) in C.items(): an[f"animation.{name}.{k}"] = clip(G, F, l); worst[k] = readback(G, an[f"animation.{name}.{k}"], F)[:2]
    d = OUT / f"phase4{c}"; d.mkdir(parents=True, exist_ok=True); dump = lambda p, x: p.write_text(json.dumps(x, separators=(",", ":"))); dump(d / f"{name}.animation.json", {"format_version": "1.8.0", "animations": an}); dump(d / f"{name}.moves.json", info); dump(d / f"{name}.joints.json", J)
    print(name, len(C), "moves", round((d / f"{name}.animation.json").stat().st_size / 1000), "KB, worst", max(worst.items(), key=lambda z: z[1][0]), {k: [(s["a"], s["b"], s["limb"]) for s in v["strikes"]] for k, v in info.items() if v["strikes"]}, flush=True)
if __name__ == "__main__":
    for a in sys.argv[1:] or ["x", *map(str, ALL16)]: model() if a == "x" else state(int(a))
