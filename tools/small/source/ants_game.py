"""The three ants as Bedrock files: bodies from insects.py, with moves of their own. Replaces worker_ant, soldier_ant and ant_queen.
uv run -q --with pillow --with numpy python ants_game.py [--check]      -> export/ants/   (into the pack: --pack <folder>)
Reads the files back and stops if a corner of a box, in any sampled frame, is not where the drawing puts it."""
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[2] / "megafauna/source"))
import insects as N, pangolin_export as X
from insects import *
from export import export
from moves import play
from small import loop, mix, bump, pi2, boxes
DIR = Path(OUT) / "export/ants"
# scale: as long as the old ones. ahead: the middle of the body stands over the middle of its box
MOBS = {"worker_ant": dict(caste="worker", scale=.21, ahead=6, bounds=(4, 3)), "soldier_ant": dict(caste="soldier", scale=.42, ahead=6, bounds=(6, 4)), "ant_queen": dict(caste="queen", scale=.75, ahead=24, bounds=(10, 7))}
def tip(m, P, leg):
    R, t = m.xf("ta" + leg, P); c = m.b["ta" + leg][2][-1]; return R @ (c[0] + c[1] * A(.5, 0, 0)) + t
def planted(m, P, legs=("0R", "0L", "1R", "1L", "2R", "2L")):
    """turns each leg at the hip until its foot is back where it stood; a little slack in the hip takes the rest"""
    P = dict(P)
    for g in legs:
        goal = tip(m, {}, g); v = np.zeros(6); k = "leg" + g; w = A(.02, .02, .02, .5, .5, .5)
        def off(v): return np.concatenate([tip(m, {**P, k: (tuple(v[:3]), tuple(v[3:]))}, g) - goal, v * w])
        for _ in range(14):
            e = off(v); J = np.stack([(off(v + h) - e) / .05 for h in np.eye(6) * .05], 1); v = v - np.linalg.solve(J.T @ J + 1e-6 * np.eye(6), J.T @ e)
        P[k] = (tuple(float(x) for x in v[:3]), tuple(float(x) for x in v[3:]))
    return P
def about(m, a, bone):
    """tips the body by a degrees round the joint of another bone, which stays still"""
    p, w = m.b["body"][1], m.b[bone][1]; d = (w - p) - rot(a, 0, 0) @ (w - p); return {"body": ((a, 0, 0), tuple(float(x) for x in d)), bone: r(-a)}
def alive(i, n, g=1.4): a = pi2 * i / n; return {"antR": r(8 * math.sin(a), 9 * math.sin(a + 1)), "antL": r(8 * math.sin(a + 2), 9 * math.sin(2 * a + 1)), "scR": r(5 * math.sin(2 * a)), "scL": r(5 * math.sin(2 * a + 2)), "gaster": r(g * math.sin(a)), "head": r(1.5 * math.sin(a + 1), 4 * math.sin(a))}
def bite(i):
    """10 frames: open, snap, shake. The game runs it once for each blow"""
    o = bump(i, 0, 3, 3.4, 4.6); s = bump(i, 3.4, 4.6, 7, 10); sh = math.sin(i * 2.1) * s
    return {"body": ((-4 * o + 3 * s, 0, 0), (0, -1.4 * o, 3 * o - 5 * s)), "head": r(13 * o - 12 * s, 8 * sh), "jawR": r(0, -26 * o + 12 * s), "jawL": r(0, 26 * o - 12 * s), "antR": r(20 * o + 20 * s), "antL": r(20 * o + 20 * s)}
def rear(m, i):
    """18 frames, as long as qol:strike: chest and two front legs up, a snap at the top, down again"""
    u = bump(i, 0, 5, 13, 18); s = bump(i, 5, 7, 8.5, 11); a = 34 * u - 9 * s; P = about(m, a, "waist"); f = 6 * math.sin(i * 1.1) * u
    P.update({"head": r(-24 * u + 9 * s, 5 * math.sin(i * 1.3) * u), "jawR": r(0, -24 * u + 36 * s), "jawL": r(0, 24 * u - 36 * s), "leg0R": r(21 * u + f - 26 * s, 7 * u), "leg0L": r(21 * u - f - 26 * s, -7 * u), "antR": r(-8 * u), "antL": r(-8 * u)}); return planted(m, P, ("1R", "1L", "2R", "2L"))
def films(m, caste):
    n = 16; walk = ("walk", [mix(N.tripod(i / n, 20 if caste != "queen" else 16, 2.6), {"body": (Z, (0, .35 * math.sin(2 * pi2 * i / n), 0))}) for i in range(n + 1)], .8, True)
    if caste == "queen": return [("idle", loop(lambda i: alive(i, 60, 1.1), 60), 4, True), walk, ("attack", loop(lambda i: rear(m, i), 18), .9, True)]
    return [("idle", loop(lambda i: alive(i, 40), 40), 3, True), walk, ("attack", [planted(m, bite(i)) for i in range(11)], .5, True)]
def stride(m, fr):
    return 2 * float(np.mean([np.ptp([tip(m, P, f"{j}{n}")[2] for P in fr]) for j in range(3) for n in "RL"]))
SIDE_ = re.compile(r"^(jaw|ant|sc|fu|leg\d|fe\d|ti\d|ta\d)([RL])$")
def side(n): q = SIDE_.match(n); return q[1] + "LR"["RL".index(q[2])] if q else n      # our R is the animal's left
def write(mob):
    K = MOBS[mob]; m = N.ant("fire", K["caste"]); q0 = np.array(boxes(m, {})); lo = q0[:, 1].min(); fl = films(m, K["caste"])
    spec, _, im, rep = export(m, fl, ident=mob); geo = X.merge(spec["files"]["geometry"]); an = spec["files"]["animation"]; worst = 0; bones = geo["minecraft:geometry"][0]["bones"]
    for a, fr, _, _ in fl:
        for j in sorted({0, len(fr) // 4, len(fr) // 2, 3 * len(fr) // 4, len(fr) - 1}): p, d = play(geo, an["animations"][f"animation.qol_{mob}.{a}"], a, j), np.array(boxes(m, fr[j])); g = max(X.apart(p, d), X.apart(d, p)); worst = max(worst, g); assert len(p) == len(d) and g < .13, (mob, a, j, "boxes moved", g)
    for b in bones:                                                        # feet on 0, body over the middle, names as the animal has its sides
        b["name"] = side(b["name"]); b.update({"parent": side(b["parent"])} if "parent" in b else {})
        for v in [b["pivot"]] + [c["origin"] for c in b.get("cubes", [])]: v[1] = round(v[1] - lo, 4); v[2] = round(v[2] - K["ahead"], 4)
    d = geo["minecraft:geometry"][0]["description"]; w, h = K["bounds"]; d.update(visible_bounds_width=w, visible_bounds_height=h, visible_bounds_offset=[0, h / 2 - .5, 0]); step = stride(m, fl[1][1]) * K["scale"] / 16
    for k, v in an["animations"].items(): v["bones"] = {side(n): x for n, x in v["bones"].items()}
    A_ = an["animations"]; A_[f"animation.qol_{mob}.walk"]["anim_time_update"] = f"variable.step * {.8 / step:.4f}"
    if K["caste"] != "queen": A_[f"animation.qol_{mob}.attack"]["anim_time_update"] = "variable.attack_time * 0.499"
    DIR.mkdir(parents=True, exist_ok=True)
    for f, x in (("geo", geo), ("animation", an)): (DIR / f"{mob}.{f}.json").write_text(json.dumps(x, separators=(",", ":")) + "\n")
    Image.fromarray(im).save(DIR / f"qol_{mob}.png", optimize=True)
    slip = max(float(np.linalg.norm(tip(m, P, g) - tip(m, {}, g))) for P in fl[2][1] for g in (("1R", "1L", "2R", "2L") if K["caste"] == "queen" else ("0R", "0L", "1R", "1L", "2R", "2L")))
    print(f"{mob}: {sum(len(b.get('cubes', [])) for b in bones)} boxes, sheet {rep['sheet']}, corners off {worst:.3f}; one turn of the walk {step:.2f} blocks; feet move {slip * K['scale'] / 16:.3f} blocks in the attack; body w h l {np.round(np.ptp(q0, 0) * K['scale'] / 16, 2)}", flush=True); return m, fl
def install(pack):
    """puts them in the pack. Health, damage, taming and everything else stay as they are"""
    B, R_ = Path(pack) / "QoL_BP", Path(pack) / "QoL_RP"; ld = lambda p: json.loads(p.read_text()); sv = lambda p, d: p.write_text(json.dumps(d, indent=2) + ("\n" if p.read_text().endswith("\n") else ""))
    for mob, K in MOBS.items():
        for f, to in ((f"{mob}.geo.json", "models/entity"), (f"{mob}.animation.json", "animations"), (f"qol_{mob}.png", "textures/entity")): (R_ / to / f).write_bytes((DIR / f).read_bytes())
        p = R_ / f"entity/{mob}.entity.json"; d = ld(p); e = d["minecraft:client_entity"]["description"]; e["animations"] = {a: f"animation.qol_{mob}.{a}" for a in ("idle", "walk", "attack")}; s = e["scripts"]; s["scale"] = str(K["scale"]); s["initialize"] = ["variable.step = 0.0;"]; s["pre_animation"] = ["variable.step = variable.step + query.delta_time * query.ground_speed;"]
        s["animate"] = ["idle", {"walk": "query.modified_move_speed > 0.01"}, {"attack": "query.property('qol:strike')" if K["caste"] == "queen" else "variable.attack_time > 0.0"}]; sv(p, d)
    p = B / "entities/ant_queen.json"; d = ld(p); d["minecraft:entity"]["components"]["minecraft:collision_box"] = {"width": 2.6, "height": 1.7}; sv(p, d)
    p = B / "entities/soldier_ant.json"; d = ld(p); d["minecraft:entity"]["component_groups"]["qol:tamed"]["minecraft:rideable"]["seats"][0]["position"] = [0, 1.14, 0]; sv(p, d)
if __name__ == "__main__":
    for mob in MOBS:
        m, fl = write(mob)
        if "--check" in sys.argv:
            rows = [named(pic([(R, t - A(0, min(x[1] for x in boxes(m, {})), 0), c) for R, t, c in D.items(m, fr[round((len(fr) - 1) * u)])], 330, 220), f"{a} {u}") for a, fr, _, _ in fl[1:] for u in (0, .2, .3, .42, .6, .8)]; sheet(rows, 6, DIR / f"_{mob}.png")
    if "--pack" in sys.argv: install(sys.argv[sys.argv.index("--pack") + 1])
