"""From the drawings of ../living to the pack: bodies, coats, moves, and scripts/nyarlathotep_data.js with 28 joints of every body at every second tick. The packing itself is tools/boss/pack_boss.py; here stands only what is his.
    python3 install.py                    everything, again after every game.py. Never edit what it writes. strung2, strung3 and bones: slim.py and game.py, then this. `flows`: only the moves of ../living/flows.py
    python3 install.py 1:rake,stab 4:maw  only these moves drawn again: into models/game too, no paint, no new sheet. The rest comes from ~/.cache/nyar (made by the first full run)
Joints (JOINTS in nyarlathotep.js must say the same): see POINTS. Limbs and flesh are named per body there."""
import json, math, os, shutil, sys, tempfile
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; LIV = HERE.parent / "living"; os.chdir(LIV); sys.path[:0] = [str(LIV), str(HERE.parents[1] / "boss")]
from moves import body_of, moves_of
from pack_boss import pack_boss
N = 28; arm = lambda c: [(f"cape{c}2", "t"), (f"cape{c}5", "t")]
KING = lambda two: [("skull", "h"), ("skull", (0, 8, -12)), ("maw4", "h") if two else ("scep", "h"), ("jaw", "tip"), ("chest", "t"), ("hips", "h"), ("upperR", "h"), ("foreR", "h"), ("handR", "h"), ("f1bR", "t"), ("upperL", "h"), ("foreL", "h"), ("handL", "h"), ("f1bL", "t"), ("shinR", "h"), ("footR", "t"), ("shinL", "h"), ("footL", "t"), *[q for c in range(5) for q in arm(c)]]
leg = lambda k: [(f"l{k}1", "t"), (f"l{k}3", "t"), (f"l{k}6", "h")]
TOWER = lambda crown: [("t0", "h"), ("t1", "t"), ("t3", "t"), ("c5", "t"), *[q for k in range(4) for q in ((f"a{k}2", "t"), (f"a{k}6", "h"))], *[q for k in range(6) for q in ((f"l{k}2", "t"), (f"l{k}6", "h"))], ("lip1R", "t"), ("lip1L", "t"), *([("skull", "h"), ("skull", (0, 8, -12))] if crown else [("t2", "h"), ("t2", "h")])]
POINTS = {"1": KING(False), "2": KING(True), "3": [("skull", "h"), ("skull", (0, 8, -12)), ("maw4", "h"), ("jaw", "tip"), ("mass", "h"), ("hips", "h"), ("f1bR", "t"), ("foreR", "h"), ("f1bL", "t"), ("foreL", "h"), *[q for k in range(6) for q in leg(k)]],
    "4": TOWER(False), "6": TOWER(True), "5": [("skull", "h"), ("skull", (0, 8, -12)), ("jaw", "tip"), *[(f"b{i}", "h") for i in range(9)], ("b8", "t"), *[(f"m{i}2", "t") for i in range(6)], *[("b4", "h")] * 9]}
WHAT = {"1": (1, "phase1"), "2": (2, "phase2"), "3": (3, "phase3"), "4": (4, "phase4"), "5": ("heir", "heir"), "6": ("grown", "grown"), "7": ("bones", "bones")}          # 7 is no body that fights: the skeleton the first tower leaves lying
DRESS = {"2": "strung2", "3": "strung3", "4": "grown", "6": "phase4"}                             # what else a body can wear (qol:dress 1): without the skeleton · the tower with the skull in it, and without
AIR = ("voice", "gaze", "fire", "ground", "slam", "grab", "body")                                 # these are no limbs: the script does them, from the events
POWER = {"1": dict(rake=3, reap=3, mace=5, late=5, flail=4, stab=4, leap=5, lash=3.5), "2": dict(strike=3, held=4, maul=3, scythe=4.5, anvil=5.5, haul=4, behind=4, rend=3, spears=3), "3": dict(snap=3.5, later=4.5, puppet=2.5, pillars=5.5, sweep=4.5, kick=4.5), "4": dict(sweep=5, crush=6.5, maw=6), "6": dict(sweep=4.5, crush=6, maw=5.5), "5": dict(snap=3, twice=3, whirl=4, spring=4.5, bore=4)}
HOLD = {("1", "embrace"): ("handR", "handL", 1.0), ("2", "seize"): ("handR", "handL", 1.0), ("3", "offer"): ("l06", "l16", 1.0), ("4", "gather"): ("a06", "a16", 1.0), ("6", "gather"): ("a06", "a16", 1.0), ("5", "clutch"): ("m02", "m32", .8)}
T = lambda f: int(round(f * 2 / 3))                                                               # pictures (30 a second) to ticks (20)
def rest(M, b, w):
    S = M.S[b]; return S["head"] if w == "h" else S["tail"] if w == "t" else M.skull.jaw(0, -4.4, -13) if w == "tip" else M.skull(*w)
CACHE = Path.home() / ".cache/nyar"
def one(b, only=None):
    if b == "7": return "bones", {}, {"idle": dict(seconds=1.0, loop=True)}
    ph, folder = WHAT[b]; file_ = CACHE / f"{b}.json"
    if only is not None and not only: q = json.loads(file_.read_text()); return folder, q["joints"], q["mv"]
    M = body_of(ph, False); pts = [(q, np.array(rest(M, q, w), float)) for q, w in POINTS[b]]; assert len(pts) == N or b == "5" and len(pts) == N, (b, len(pts))
    joints, mv, clips, info = {}, {}, {}, {}
    for name, f in moves_of(ph).items():
        if only and name not in only: continue
        P, x = f(M); clips[name] = (P, len(P) / 30 if x["loop"] else (len(P) - 1) / 30, x["loop"]); info[name] = {a: (np.round(v, 2).tolist() if isinstance(v, np.ndarray) else v) for a, v in x.items()}; L = len(P); loop = bool(x["loop"]); sec = L / 30 if loop else (L - 1) / 30; n = round(sec * 20); O = [p.bones() for p in P]; at = lambda B, i: B[pts[i][0]][0] @ pts[i][1] + B[pts[i][0]][1]
        J = np.array([[at(B, i) for i in range(N)] for B in O]) / 16; tr = np.asarray(x.get("travel", np.zeros(L)), float) / 16; f_ = np.arange(n + 1) * 1.5; i0 = np.floor(f_).astype(int); w = f_ - i0; pick = (lambda i: i % L) if loop else (lambda i: np.minimum(i, L - 1)); mixp = lambda A: A[pick(i0)] * (1 - w).reshape(-1, *[1] * (A.ndim - 1)) + A[pick(i0 + 1)] * w.reshape(-1, *[1] * (A.ndim - 1))
        joints[name] = np.round(mixp(J)[:n if loop else n + 1], 3).tolist(); m = dict(seconds=round(sec, 4), loop=loop); ev = []; say = lambda f, what, p=0: ev.append(dict(frame=T(f), what=what, power=p) if p else dict(frame=T(f), what=what))
        if loop and x.get("stride"): m["blocks_a_second"] = round(x["stride"] / 16 / sec, 3)
        if not loop and abs(tr[-1]) + np.abs(tr).max() > .2: m["road"] = np.round(-mixp(tr), 3).tolist()
        hits = x.get("hits") or []; limb = lambda l: f"{b}{l}"; st = [dict(a=T(a), b=max(T(a) + 1, T(z)), limb=limb(l), power=POWER[b].get(name.split("_from_")[0], 3)) for a, z, l in hits if l not in AIR]
        if st: m["strikes"] = st
        for a, z, l in hits:
            if l in AIR: say(a, l, T(z) - T(a))
        for k, what in (("sheds", "shed"),):
            for a, q in x.get(k) or []: say(a, f"{what}:{q}")
        for k, what in (("looses", "skull"), ("heaves", "heave"), ("feasts", "feast"), ("claws", "claw"), ("swallows", "swallow"), ("heals", "heal")):
            for a in np.atleast_1d(x[k]) if k in x else []: say(int(a), what)
        th = x.get("throws"); [say(a, "spit") for a in th] if isinstance(th, list) else say(th, "throw") if th else None
        if x.get("voice"): say(x["voice"][0], "scream", T(x["voice"][1]) - T(x["voice"][0]))
        if x.get("under"): say(x["under"][0], "under"); say(x["under"][1], "over")
        if x.get("sinks"): [say(a, "sink") for a, _ in x["sinks"]]
        if x.get("swell"): m["swell"] = [[T(a), v] for a, v in x["swell"]]
        if x.get("open") and x["open"][1] > x["open"][0]: m["open"] = [T(x["open"][0]), T(x["open"][1])]
        if x.get("tell") and x["tell"][1]: m["tells"] = [T(x["tell"][0]), T(x["tell"][1])]
        if x.get("behind") or name in ("behind", "kick"): m["behind"] = True
        if (b, name.split("_from_")[0]) in HOLD: A, C, k = HOLD[b, name.split("_from_")[0]]; g = lambda B, q: B[q][0] @ M.S[q]["tail"] + B[q][1]; H = np.array([(g(B, A) + g(B, C)) / 2 for B in O]) / 16; H[:, 1] = np.maximum(0, H[:, 1] - 1.0); m["held"] = np.round(mixp(H), 2).tolist()
        if ev: m["events"] = sorted(ev, key=lambda e: e["frame"])
        mv[name] = m
    if only:                                                                                       # the drawn files of the living bodies get the same new moves
        import bedrock; n = f"nyarlathotep_{folder}"; d = LIV / "models/game" / folder; F = d / f"{n}.animation.json"; an = json.loads(F.read_text())
        for k, v in clips.items(): an["animations"][f"animation.{n}.{k}"] = json.loads(json.dumps(bedrock.animation(M.S, *v)))
        F.write_text(json.dumps(an, separators=(",", ":"))); I = d / f"{n}.moves.json"; I.write_text(json.dumps({**json.loads(I.read_text()), **json.loads(json.dumps(info))}, separators=(",", ":"))); q = json.loads(file_.read_text()); joints, mv = {**q["joints"], **joints}, {**q["mv"], **mv}
    if b == "5": mv["walk"], joints["walk"] = dict(mv["run"]), joints["run"]                       # it has one gait, and goes it slowly or fast
    CACHE.mkdir(parents=True, exist_ok=True); file_.write_text(json.dumps(dict(joints=joints, mv=mv))); return folder, joints, mv
def stage(b, out, got):
    folder, J, mv = got; src = LIV / "models/game" / folder; d = out / folder; d.mkdir(parents=True); n = f"nyarlathotep_{folder}"
    shutil.copy(src / f"{n}.geo.json", d); an = json.loads((src / f"{n}.animation.json").read_text())
    if b == "5": an["animations"][f"animation.{n}.walk"] = an["animations"][f"animation.{n}.run"]
    (d / f"{n}.animation.json").write_text(json.dumps(an, separators=(",", ":"))); shutil.copy(src / f"{n}.png", d / f"qol_{n}_a.png"); (d / f"{n}.joints.json").write_text(json.dumps(J)); (d / f"{n}.moves.json").write_text(json.dumps(mv)); print(folder, len(mv), "moves", flush=True)
def after(out):
    for b in ALL:
        for a, m in ALL[b].items():
            if "swell" in m: out[b]["acts"][a]["swell"] = m["swell"]
if __name__ == "__main__":
    import multiprocessing as mp
    out = Path(tempfile.mkdtemp()); ALL = {}; ask = {b: __import__("flows").names(ph) for b, (ph, _) in WHAT.items()} if sys.argv[1:] == ["flows"] else {a.split(":")[0]: a.split(":")[1].split(",") for a in sys.argv[1:]}
    with mp.get_context("fork").Pool(2) as pool: G = dict(zip(WHAT, pool.starmap(one, [(b, ask.get(b, []) if ask else None) for b in WHAT], 1)))
    for b in WHAT: stage(b, out, G[b]); ALL[b] = json.loads((out / WHAT[b][1] / f"nyarlathotep_{WHAT[b][1]}.moves.json").read_text())
    for f in ("strung2", "strung3"): d = out / f; d.mkdir(); n = f"nyarlathotep_{f}"; shutil.copy(LIV / f"models/game/{f}/{n}.geo.json", d); shutil.copy(LIV / f"models/game/{f}/{n}.png", d / f"qol_{n}_a.png")
    lips = lambda k: {f"lip{i}{e}": {"rotation": [0, k * (-1 if e == "R" else 1) * 28 * (.8, 1.1, .8)[i], 0]} for i in range(3) for e in "RL"}          # the skull keeps the seam open; gone, it closes
    pack_boss(dict(name="nyarlathotep", dress=DRESS, dressed={"4": lips(1), "6": lips(-1)}, src=out, by="tools/nyarlathotep/fight/install.py", scale=1.0, after=after, dial=False, dark=("3", "4", "5", "6"), bodies={b: f for b, (_, f) in WHAT.items()},
        names={"1": "Nyarlathotep", "2": "Nyarlathotep, Worn", "3": "Nyarlathotep, Carried", "4": "Nyarlathotep, the Mouth", "5": "What Wears the Skull", "6": "What Wore the Skull", "7": "What Is Left of Him"}, health={"1": 660, "2": 700, "3": 780, "4": 860, "5": 280, "6": 420},
        box={"1": (1.6, 5.4), "2": (1.6, 5.6), "3": (2.6, 6.0), "4": (3.4, 9.0), "5": (1.6, 3.2), "6": (3.0, 8.0), "7": (0.4, 0.4)}))
    from pack_boss import BP, save, load
    for _, f in list(WHAT.values())[:6]:                                                                     # his health is counted by the script (nyar_blood.js): nothing hurts the entity itself
        q = BP / f"entities/nyarlathotep_{f}.json"; d = load(q); d["minecraft:entity"]["components"]["minecraft:damage_sensor"] = {"triggers": [{"cause": "all", "deals_damage": "no"}]}; save(q, d)
