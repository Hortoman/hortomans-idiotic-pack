#!/usr/bin/env python3
"""T56: WHERE STUFF STICKS ON A BODY. For every mob (ours and the game's) five places on its skin where poop, water or lava is drawn. Worked out once, here, from the model: in the game only one turn for each point is left.
   VANILLA=<bedrock-samples>/resource_pack python3 tools/coat/make_points.py [look OUT.png name name ...]
How: every bone is put where it stands at rest (forward kinematics); legs, arms, wings, fins and tails are left out, by the same reading of the skeleton that lets mobs dance (tools/dance/guess.py, inverse kinematics) and by name:
they swing, and a spot on them would float in the air. Of what is left, only skin that nothing covers; then five points as far from each other as can be. Without VANILLA the game's mobs keep what is written in points.json."""
import glob, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..", ".."); sys.path[:0] = [os.path.join(R, "tools"), os.path.join(R, "tools", "dance")]
import bodies, guess as GU, mob_raster as M
LIMB = re.compile(r"leg|arm|foot|feet|hand|palm|paw|wing|fin|tail|claw|finger|toe|thigh|shin|hoof|antenn|horn|whip|sting|jaw|tongue|rein|saddle|bag|chest_|chest1|chest2|held|item|cape|hat|sleeve|pants|jacket|bridle|bit|muzzle|tentacle|rod|spike|blade|sword|link|chain|cord|gut|drool|away|seg|pool|dung|(^|_)ear|ear[lr12]?$|tendril|chel|mand|palp|fang|beak|snout|nose|root_hidden", re.I); N = 5
def world(G):
    """{bone: (rotation, place)} at rest"""
    B = {b["name"]: b for b in G["bones"]}; W = {}
    def at(n):
        if n in W: return W[n]
        b = B[n]; Rp, tp = at(b["parent"]) if b.get("parent") in B else (np.eye(3), np.zeros(3)); c = np.array(b.get("pivot", (0, 0, 0)), float); r = M.turn(b["rotation"]) if any(b.get("rotation") or ()) else np.eye(3); W[n] = (Rp @ r, tp + Rp @ (c - r @ c)); return W[n]
    [at(n) for n in B]; return W
def drawn(b, W):
    """older models of the game stand upright in the file and are laid down for the boxes of that bone alone (bind_pose_rotation)"""
    Rb, tb = W[b["name"]]; q = b.get("bind_pose_rotation")
    if not q: return Rb, tb
    c = np.array(b.get("pivot", (0, 0, 0)), float); r = M.turn(q); return Rb @ r, tb + Rb @ (c - r @ c)
def limbs(G):
    B = {b["name"]: b for b in G["bones"]}; out = {n for n in B if LIMB.search(n)}
    try: k = GU.guess(json.loads(json.dumps(G)))
    except Exception: k = None
    if k: out |= {n for n in [x for p in k.get("hands", []) for x in p] + list(k.get("feet", [])) if n in B}
    grown = True
    while grown: more = {n for n, b in B.items() if b.get("parent") in out} - out; out |= more; grown = bool(more)           # what hangs from a limb swings with it
    return out
def skin(G, skip):
    """points on the faces of the boxes, each with the way it looks; only what no other box covers"""
    W = world(G); boxes, P = [], []
    for b in G["bones"]:
        Rb, tb = drawn(b, W)
        for q in b.get("cubes", ()):
            o, s, f = np.array(q["origin"], float), np.array(q["size"], float), q.get("inflate", 0); lo, hi = o - f, o + s + f; cr = M.turn(q["rotation"]) if any(q.get("rotation") or ()) else np.eye(3); pv = np.array(q["pivot"], float) if "pivot" in q else (lo + hi) / 2; RR, tt = Rb @ cr, tb + Rb @ (pv - cr @ pv); boxes.append((RR, tt, lo, hi))
            if b["name"] in skip or min(s) < 0 or sorted(s)[1] < 1.5: continue
            for ax in range(3):
                u, v = [i for i in range(3) if i != ax]
                for side, sign in ((lo, -1), (hi, 1)):
                    for a in (.25, .5, .75):
                        for c in (.25, .5, .75): p = np.zeros(3); p[ax] = side[ax] + sign * .4; p[u] = lo[u] + (hi[u] - lo[u]) * a; p[v] = lo[v] + (hi[v] - lo[v]) * c; n = np.zeros(3); n[ax] = sign; P.append((RR @ p + tt, RR @ n, s[u] * s[v]))
    P = [q for q in P if q[1][1] > -.5]
    if len(P) > 1500: rng = np.random.default_rng(1); w = np.array([a for _, _, a in P]); P = [P[i] for i in sorted(rng.choice(len(P), 1500, replace=False, p=w / w.sum()))]          # big faces first
    X = np.array([p for p, _, _ in P]).reshape(-1, 3); hid = np.zeros(len(P), bool)
    for RR, tt, lo, hi in boxes: q = (X - tt) @ RR; hid |= ((q > lo) & (q < hi)).all(1)
    out = [q for q, h in zip(P, hid) if not h]; return out
def spread(S, n=N):
    """the first on the biggest upper face, then always the one farthest from those taken; a spot looking up counts a little more: that is where things land"""
    if not S: return []
    P = np.array([p for p, _, _ in S]); up = np.array([q[1] for _, q, _ in S]); area = np.array([a for _, _, a in S]); i = int(np.argmax(area * (1 + up))); got = [i]
    while len(got) < min(n, len(S)): d = np.min([np.linalg.norm(P - P[j], axis=1) for j in got], 0) * (1 + .25 * up) * (.6 + .4 * np.sqrt(area / area.max())); got.append(int(np.argmax(d)))
    return P[got]
def size_of(name, V):
    """how much the game enlarges the model"""
    k = 1.
    for f in (f"{V}/../behavior_pack/entities/{name}.json" if V else "", f"{R}/QoL_BP/entities/{name}.json"):
        try: k *= float(json.load(open(f))["minecraft:entity"]["components"].get("minecraft:scale", {}).get("value", 1))
        except Exception: pass
    return k
THINGS = r"laser|board|beam|cat_shot|thrown|goop|_bar|painting|cost_body|far_herd|remains|torn|_skin|link"
def tall(name, V):
    n = name.split(":")[1]
    for f in ([f"{V}/../behavior_pack/entities/{n}.json"] if V and name.startswith("minecraft") else [f"{R}/QoL_BP/entities/{n}.json"]):
        try: return float(json.load(open(f))["minecraft:entity"]["components"]["minecraft:collision_box"]["height"])
        except Exception: return None
def scale_of(c):
    q = re.search(r"([\d.]+)\s*$", str(c.get("scripts", {}).get("scale", 1))); return float(q.group(1)) if q else 1.              # "query.is_baby ? 2.0 : 1.0": the grown one
def bodies_ours():
    for f in sorted(glob.glob(f"{R}/QoL_RP/entity/*.entity.json")):
        n = os.path.basename(f)[:-12]
        if n.startswith("still_"): continue
        c = json.load(open(f))["minecraft:client_entity"]["description"]; g = c.get("geometry", {}); g = g.get("suit") or g.get("default") or next(iter(g.values()), "")
        try: G = bodies.ours(g.replace("geometry.", "", 1))
        except StopIteration: continue
        yield c["identifier"], G, scale_of(c) * size_of(n, None)
def bodies_game(V):
    import make_dances as D; pass          # what D.APART names is in pieces until a clip of the game puts it together: those get the spots of their box (coat.js)
    cl = {}
    for f in glob.glob(V + "/entity/*.json"):
        try: c = json.load(open(f))["minecraft:client_entity"]["description"]; cl[c["identifier"].split(":")[1]] = c
        except (ValueError, KeyError): pass
    for n, G, _, _ in D.vanilla():
        try: G = bodies.modern(G)
        except Exception: pass
        yield "minecraft:" + n, G, scale_of(cl.get(n, {})) * size_of(n, V)
def cube(lo, hi):
    (x0, y0, z0), (x1, y1, z1) = lo, hi; return [[(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)], [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)], [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)], [(x1, y1, z1), (x0, y1, z1), (x0, y1, z0), (x1, y1, z0)], [(x1, y0, z0), (x0, y0, z0), (x0, y0, z1), (x1, y0, z1)]]
def points(G, k):
    skip = limbs(G); S = skin(G, skip); S = S if len(S) >= N else skin(G, set()); P = spread(S); return [[round(float(v) * k / 16 * 100) for v in (p[0], p[1], -p[2])] for p in P]        # hundredths of a block, as the mob stands looking south
if __name__ == "__main__":
    V = os.environ.get("VANILLA"); store = os.path.join(HERE, "points.json"); old = json.load(open(store)) if os.path.exists(store) else {}
    all_ = {**{n: p for n, p in old.items() if n.startswith("minecraft:")}}; bad = []; kept = {}
    for name, G, k in list(bodies_ours()) + (list(bodies_game(V)) if V else []):
        try: p = points(G, k)
        except Exception as e: bad.append(f"{name}: {type(e).__name__} {e}"); continue
        if len(p) < 3 or re.search(THINGS, name): bad.append(name + ": no skin, or no body"); all_.pop(name, None); continue
        h = tall(name, V); top = max(q[1] for q in p) / 100
        if h and not .45 * h < top < 1.6 * h: bad.append(f"{name}: spots up to {top:.1f}, box {h}"); all_.pop(name, None); continue
        all_[name] = p; kept[name] = (G, p, k)
    json.dump(all_, open(store, "w"), separators=(",", ":"), sort_keys=True)
    open(f"{R}/QoL_BP/scripts/coat_data.js", "w").write("// GENERATED by tools/coat/make_points.py. Five places on the skin of every mob, hundredths of a block from its feet, as it stands looking south (z ahead).\nexport const SPOTS = " + json.dumps({n: [v for q in p for v in q] for n, p in sorted(all_.items())}, separators=(",", ":")) + ";\n")
    print(len(all_), "bodies;", len(bad), "left out:", "; ".join(bad)[:900])
    if "look" in sys.argv:
        import guns_view as V2; from PIL import Image
        i = sys.argv.index("look"); cells = []; dot = np.full((1, 1, 4), 255, np.uint8); dot[0, 0, :3] = (255, 0, 160); grey = {}
        for name in [n for n in sys.argv[i + 2:] if n in kept]:
            G, p, k = kept[name]; W = world(G); fs = []
            for b in G["bones"]:
                Rb, tb = drawn(b, W); col = np.full((1, 1, 4), 255, np.uint8); col[0, 0, :3] = (150, 132, 110) if b["name"] not in limbs(G) else (96, 110, 130)
                for q in b.get("cubes", ()):
                    o, s, f = np.array(q["origin"], float), np.abs(np.array(q["size"], float)), q.get("inflate", 0); lo, hi = o - f, o + s + f; cr = M.turn(q["rotation"]) if any(q.get("rotation") or ()) else np.eye(3); pv = np.array(q["pivot"], float) if "pivot" in q else (lo + hi) / 2; fs += [(np.array([Rb @ (cr @ (np.array(c) - pv) + pv) + tb for c in F]), col) for F in cube(lo, hi)]
            r = max(np.ptp(np.concatenate([f for f, _ in fs]), 0)) * .03
            for q in p: c = np.array([q[0], q[1], -q[2]]) * 16 / 100 / k; fs += [(np.array(F, float), dot) for F in cube(c - r, c + r)]
            cells.append((name.split(":")[1], V2.view(fs, (1, .7, 1.1), 300, 260, 1.1)))
        V2.page(cells, 5, sys.argv[i + 1])
