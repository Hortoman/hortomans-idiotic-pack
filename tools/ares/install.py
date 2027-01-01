"""Puts Ares into the pack: his drawn bodies (models/game/hull and naked, written by moves.py) and the moves of fight.py, through tools/boss/pack_boss.py. Never edit what it writes; draw again and run this again.
    python3 install.py            everything      python3 install.py 2:butt,ram 3:frenzy      only these moves drawn again, the rest from ~/.cache/ares (the first full run makes it)
Bodies: 1 War Engine Ares and 2 (the same animal with its mouth open, clips `o_`) are ONE entity, qol:ares_1, and the render controller hides the one or the other state of his jaw pistons (blown.py); 3 the Forgotten Abomination, naked. The doll (bone prey) stays out of the pack."""
import json, re, shutil, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / "ik"), str(HERE.parent / "boss")]
import numpy as np
import gaits, fight, grab, chains, exo, blown, naked, bedrock
from pack_boss import pack_boss, backwards, BP, RP, save
NAMES = {"1": "War Engine Ares", "3": "Forgotten Abomination"}; HEALTH = {"1": 2130, "3": 1030}; FOLDER = {"1": "engine", "3": "abomination"}; SRC = {"1": "hull", "2": "hull", "3": "naked"}
# His word, 2027-01-01, 11:04: phases 1 and 2 share one health bar, and the opening of the mouth is only something that happens on the way. So they are ONE entity now: every blow is there twice, shut and open (`o_`), the gaits once with a layer for the loose jaw (`open_`), and the property qol:dress says which pistons are to be seen
GAITS = ("walk", "trot", "run", "turn_r", "turn_l")
SIZE = 2.0          # his word, 2027-01-01, 10:33: "needs to be like twice as big". The drawings stay as they are; here everything the script knows of them grows, and the game draws the model twice as large
SLOW = lambda k: 1.3 if k.rstrip("+-") in (*GAITS, "idle") else 1.0 if k in ("rub", "topple", "burst", "die", "skid", "pant", "chew", "bolt", "roar") else 1.35 if k == "leap" else 1.55 if k == "drop" else 1.1 if k == "stomp" else 1.15          # twice as long is 1.41 times as slow in nature; a little less, or the fight falls asleep
CACHE = Path.home() / ".cache/ares"; N = fight.LIMBS
def bodies():
    """only the skeletons are needed here, with every bone the model has"""
    return {"hull": exo.hull()[0], "naked": naked.build()[0]}
def first(v): return list(v.values())[0] if isinstance(v, dict) else v
def one(S, b, only=None):
    """-> clips, joints, moves of one body"""
    f = CACHE / f"{b}.json"
    if only is not None and not only: q = json.loads(f.read_text()); return q["clips"], q["joints"], q["mv"]
    M = fight.all_(S, int(b)); only = only and [*only, *[k + w for k in only for w in "+-" if k + w in M]]; know = {k: v[3] for k, v in M.items()}; M = {k: v[:3] for k, v in M.items() if not only or k in only or k == "idle"}; M = {**chains.hang(S, {k: v for k, v in M.items() if k[-1] not in "+-"}, 1.3 if b == "3" else 4.2), **{k: v for k, v in M.items() if k[-1] in "+-"}}; clips, joints, mv = {}, {}, {}
    if "prey" in S.names(): grab.carry(S, M)
    for k, (F, sec, loop) in M.items():
        x = know[k]; sec = len(F) / 20 if loop else sec; old = sec; sec = round(sec * 20 * SLOW(k)) / 20 if sec > .2 else sec; r_ = sec / old; at = lambda t: int(round(t * r_)); clips[k] = bedrock.animation(S, F, sec, loop, tol=(.35, .05)); clips[k]["bones"].pop("prey", None); J = np.array([fight.points(S, P) for P in F]) * SIZE; n = round(sec * 20)
        if len(F) != n + (0 if loop else 1): i = np.arange(n) * len(F) / n if loop else np.arange(n + 1) * (len(F) - 1) / n; a = np.floor(i).astype(int) % len(F); w = (i % 1)[:, None, None]; J = J[a] * (1 - w) + J[(a + 1) % len(F)] * w          # drawn slower or faster than it is played
        joints[k] = np.round(J, 3).tolist(); m = dict(seconds=round(sec, 4), loop=loop)
        if x.get("strikes"): m["strikes"] = [dict(a=at(p), b=at(q), limb=l, power=w) for p, q, l, w in x["strikes"]]
        if x.get("events"): m["events"] = [dict(frame=at(t), what=w) for t, w in x["events"]]
        if x.get("road"): R_ = np.interp(np.arange(n + 1) / r_, np.arange(len(x["road"])), x["road"]) * SIZE; m["road"] = [round(-float(v), 3) for v in R_]
        for w in ("blocks_a_second", "open", "links", "tells", "behind", "turns", "lean"):
            if x.get(w): m[w] = [at(t) for t in x[w]] if w in ("open", "links", "tells") else round(x[w] * SIZE / r_, 3) if w == "blocks_a_second" else round(x[w] / r_, 3) if w in ("turns", "lean") else x[w]
        if x.get("hold"):
            H = J[:, 21] - (0, .95, 0); mouth = (J[:, 5] + J[:, 6] + J[:, 7]) / 3 - (0, .8, 0)
            if x["hold"] == "chew": w = np.clip((np.arange(len(J)) / r_ - x["reel"]) / 3, 0, 1)[:, None]; H = (J[:, 20] - (0, .9, 0)) * (1 - w) + mouth * w          # first on the tongue, then between the jaws
            if k == "devour":
                for i in range(len(H)): w = float(np.clip((i / r_ - 37) / 4, 0, 1)); H[i] = H[i] * (1 - w) + mouth[i] * w
            H[:, 1] = np.maximum(.02, H[:, 1]); m["held"] = np.round(H, 2).tolist()
        mv[k] = m
    for k in [k[:-1] for k in clips if k.endswith("+")]:          # the layers that lie over the gaits: into the bend, and his weight when he starts and stops
        p, m = clips.pop(k + "+"), clips.pop(k + "-"); [d.pop(k + w, None) for d in (joints, mv) for w in "+-"]; flat = k in ("surge", "gaze"); clips[k if flat else f"lean_{k}"] = gaits.layer(p, m, clips.get(k) or {"bones": {}} if not flat else {**p, "bones": {b_: {c: [(x + y) / 2 for x, y in zip(first(v), first(m["bones"][b_][c]))] for c, v in q_.items() if c in m["bones"].get(b_, {})} for b_, q_ in p["bones"].items()}})
    if only: q = json.loads(f.read_text()); keep = lambda A, B: {**A, **{k: v for k, v in B.items() if k in only or k.removeprefix("lean_") in only}}; clips, joints, mv = keep(q["clips"], clips), keep(q["joints"], joints), keep(q["mv"], mv)
    clips = json.loads(json.dumps(clips)); CACHE.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(clips=clips, joints=joints, mv=mv))); return clips, joints, mv
def reach(J, x):
    """for every blow: how near and how far, in blocks before him, its limb meets somebody who stands straight ahead, and how far he has gone himself by then (boss_kit.js, S.late: the feet carry the blow after you)"""
    L = {k: json.loads(v) for k, v in re.findall(r"(\w+): (\[\[.*?\]\])", (HERE.parents[1] / "QoL_BP/scripts/ares.js").read_text().split("export const LIMB = ")[1].split("\n")[0])}; out = []
    for s in x["strikes"]:
        near, far = 99, 0
        for i in range(s["a"], min(len(J), s["b"] + 1)):
            for a, b, r in L[s["limb"]]:
                p, q = np.array(J[i][a]), np.array(J[i][b])
                for u in np.linspace(0, 1, 7):
                    c = p + (q - p) * u
                    if abs(c[0]) < 1.1 + r and c[1] < 2.6 + r and c[2] < 0: near, far = min(near, -c[2] - r), max(far, -c[2] + r)
        rd = x.get("road") or [0] * 999; out.append([round(max(0, near), 1), round(far, 1), round(-rd[min(len(rd) - 1, s["a"])], 1)] if far else [0, 0, 0])
    return out
def twice(c):
    """the whole difference, not half of it"""
    f = lambda v: {t: [round(2 * x, 2) for x in q] for t, q in v.items()} if isinstance(v, dict) else [round(2 * x, 2) for x in v]; return {**c, "bones": {b: {k: f(v) for k, v in q.items()} for b, q in c["bones"].items()}}
def main():
    want = {a.split(":")[0]: a.split(":")[1].split(",") for a in sys.argv[1:] if ":" in a}; S = bodies() if not want or True else {}; out = Path(tempfile.mkdtemp())
    made = {b: one(S[SRC[b]], b, want.get(b, [] if want else None)) for b in "123"}; (c1, j1, m1), (c2, j2, m2) = made["1"], made["2"]
    opens = {f"open_{k}": twice(gaits.layer(c2[k], c1[k], c1[k])) for k in GAITS}; opens["open_back"] = backwards(opens["open_walk"]); [A.update({f"o_{k}": v for k, v in B.items() if k not in GAITS and not k.startswith("lean_") and k not in ("surge", "gaze")}) for A, B in ((c1, c2), (j1, j2), (m1, m2))]
    for b, folder in FOLDER.items():
        clips, J, mv = made[b]; [v.__setitem__("reach", reach(J[k], v)) for k, v in mv.items() if v.get("strikes") and not v.get("behind") and k not in ("ram", "o_ram")]; d = out / folder; d.mkdir(parents=True); n = f"ares_{folder}"; src = HERE / "models/game" / SRC[b]; g = json.loads((src / f"ares_{SRC[b]}.geo.json").read_text()); q = g["minecraft:geometry"][0]
        for e in q["bones"]:
            if e["name"] in grab.PREY: e.pop("cubes", None)
        q["bones"] = [e for e in q["bones"] if e["name"] not in grab.PREY]; q["description"].update(visible_bounds_width=18, visible_bounds_height=12, visible_bounds_offset=[0, 3, 0]); have = {e["name"] for e in q["bones"]}; miss = {x for c in clips.values() for x in c["bones"]} - have; assert not miss, (b, miss)
        (d / f"{n}.geo.json").write_text(json.dumps(g)); (d / f"{n}.animation.json").write_text(json.dumps(dict(format_version="1.8.0", animations={f"animation.{n}.{k}": v for k, v in clips.items()}))); shutil.copy(src / f"ares_{SRC[b]}.png", d / f"qol_{n}_a.png"); (d / f"{n}.joints.json").write_text(json.dumps(J)); (d / f"{n}.moves.json").write_text(json.dumps(mv)); print(b, len(mv), "moves", flush=True)
    pack_boss(dict(name="ares", src=out, by="tools/ares/install.py", scale=SIZE, dark=(), surge=True, gaze=("idle", "walk", "trot", "run", *[o + k for o in ("", "o_") for k in ("idle", "ram", "skid", "spill_l", "spill_r", "pant")]), bodies=FOLDER, names=NAMES, health=HEALTH, box={b: (4.6, 5.2) for b in FOLDER}))
    n = "ares_engine"; p = RP / f"render_controllers/{n}.render_controllers.json"; r = json.loads(p.read_text()); r["render_controllers"][f"controller.render.qol_{n}"]["part_visibility"] = [{"*": True}, *[{x + s: f"query.property('qol:dress') == {v}"} for off, v in ((blown.BLOWN, 1), (blown.WHOLE, 0)) for x in off for s in "lr"]]; save(p, r)          # one model, two states of the mouth
    p = BP / f"entities/{n}.json"; d = json.loads(p.read_text()); d["minecraft:entity"]["description"]["properties"]["qol:dress"] = {"type": "int", "range": [0, 1], "default": 0, "client_sync": True}; save(p, d)
    p = RP / f"animations/{n}.animation.json"; d = json.loads(p.read_text()); A = d["animations"]; q = RP / f"entity/{n}.entity.json"; e = json.loads(q.read_text()); E = e["minecraft:client_entity"]["description"]["animations"]; c_ = RP / f"animation_controllers/{n}.animation_controllers.json"; c = json.loads(c_.read_text()); st = c["animation_controllers"][f"controller.animation.qol_{n}"]["states"]
    for k, v in opens.items():
        full = f"animation.qol_{n}.{k}"; g = k[5:]; A[full] = {**v, "anim_time_update": A[f"animation.qol_{n}.{g}"]["anim_time_update"]}; E[k] = full; i = next(a[1:] for a, b in E.items() if re.fullmatch(r"a\d+", a) and b.endswith("." + g)); st["s" + i]["animations"].append({k: "query.property('qol:dress')"})
    save(p, d); save(q, e); save(c_, c)
    shutil.rmtree(out)
    for p in sorted([*RP.glob("animations/ares_*"), *RP.glob("models/entity/ares_*"), *RP.glob("textures/entity/ares/*")]): print(p.name, p.stat().st_size // 1024, "KB")
if __name__ == "__main__": main()
