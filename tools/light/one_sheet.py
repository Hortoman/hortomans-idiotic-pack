"""One common sheet for all coats of an animal: each different piece of paint once, and a body a coat that only differs in where it reads. Same paint to the last texel, less memory.
    uv run --with pillow --with numpy python tools/light/one_sheet.py                what it wins, animal by animal, and the proof: every face of every coat reads what it read. Writes nothing
    ... one_sheet.py --out DIR                                                       also writes the changed files there, to look at them or to run tools/check/client_lint.py on them
tools/release.py calls it on its copies, so the repository keeps a sheet a coat and no generator has to know. A coat that goes or comes needs nothing here.
Taken: animals whose boxes name each face on whole texels, and whose render controller picks the sheet as Array.coats[...] over one body. Kept as they are: all others, those that win less than LEAST, and APART.
APART are the pack owner's bosses and skeletons: nothing of theirs is drawn anew without his word."""
import io, json, math, re, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE)); from squeeze import load, text
LEAST, APART = .3e6, re.compile(r"humbaba|nyar|hydra|skeleton|painting|cost_|lab_")          # bytes of memory
def sheet(b):
    from PIL import Image
    return np.asarray(Image.open(io.BytesIO(b)).convert("RGBA"))
def face(q): (x, y), (w, h) = q["uv"], q["uv_size"]; return min(x, x + w), min(y, y + h), abs(w), abs(h)
def each(g): return (q for b in g["bones"] for c in b.get("cubes", []) for _, q in sorted(c["uv"].items()))
def shown(g, im): return [im[y:y + h, x:x + w] for x, y, w, h in map(face, each(g))]
def shelf(shapes):
    """tallest first, in rows; the width that ends smallest"""
    order = sorted(range(len(shapes)), key=lambda i: (-shapes[i][0], -shapes[i][1])); best = None
    for W in (128, 192, 256, 384, 512, 768, 1024, 1536, 2048):
        if max(w for _, w in shapes) > W: continue
        x = y = row = 0; at = {}
        for i in order:
            h, w = shapes[i]
            if x + w > W: x, y, row = 0, y + row, 0
            at[i] = x, y; x += w; row = max(row, h)
        H = math.ceil((y + row) / 16) * 16
        if H <= 4096 and (best is None or W * H < best[0] * best[1]): best = W, H, at
    return best
def frozen(e, coats, bodies, rc):
    """a figure that wears one coat for ever (the Pantheon): which coat, or None. Its controller says only Texture.default and Geometry.default, and many share it"""
    k = e.get("render_controllers", []); c = rc[k[0]][1] if len(k) == 1 and isinstance(k[0], str) and k[0] in rc else {}
    return coats.index(e["textures"]["default"]) if c.get("geometry", "").lower() == "geometry.default" and [x.lower() for x in c.get("textures", [])] == ["texture.default"] and "arrays" not in c and "uv_anim" not in c and list(e.get("textures", {})) == ["default"] and e["textures"]["default"] in coats and e.get("geometry") == {"default": bodies[0]} else None
def animals(pack):
    """(coats, body, its file, [(entity file, controller file, controller, pick)]) for each animal this understands"""
    J = {n: load(b) for n, b in pack.items() if n.endswith(".json") and n.startswith(("QoL_RP/entity/", "QoL_RP/attachables/", "QoL_RP/render_controllers/", "QoL_RP/models/"))}; rc = {k: (n, c) for n, d in J.items() for k, c in d.get("render_controllers", {}).items()}; geo = {g["description"]["identifier"]: (n, g, len(d["minecraft:geometry"])) for n, d in J.items() for g in d.get("minecraft:geometry", [])}
    wear = [(n, next(v for k, v in d.items() if k != "format_version")["description"]) for n, d in J.items() if n.startswith(("QoL_RP/entity/", "QoL_RP/attachables/"))]; out, seen = [], set(); other = b"\n".join(b for n, b in pack.items() if n.endswith((".json", ".js")) and not n.startswith(("QoL_RP/entity/", "QoL_RP/attachables/", "QoL_RP/models/"))).decode("utf-8", "ignore")
    for _, d in wear:
        coats, bodies = list(d.get("textures", {}).values()), list(d.get("geometry", {}).values())
        if len(coats) < 2 or len(bodies) != 1 or bodies[0] in seen or bodies[0] not in geo or APART.search(bodies[0]) or APART.search(coats[0]): continue
        seen.add(bodies[0]); who = []; f, g, alone = geo[bodies[0]]
        for n, e in wear:
            mine = set(e.get("textures", {}).values())
            if not mine & set(coats) and bodies[0] not in e.get("geometry", {}).values(): continue
            if (one := frozen(e, coats, bodies, rc)) is not None and n.startswith("QoL_RP/entity/"): who.append((n, None, None, one)); continue
            r = e.get("render_controllers", []); k = r[0] if len(r) == 1 and isinstance(r[0], str) and r[0] in rc else None; c = rc[k][1] if k else {}; pick = re.fullmatch(r"Array\.(\w+)\[(.+)\]", (c.get("textures") or [""])[0]) if len(c.get("textures", [])) == 1 else None
            fits = pick and n.startswith("QoL_RP/entity/") and list(e["geometry"].values()) == bodies and c.get("geometry", "").lower() == "geometry." + next(iter(e["geometry"])).lower() and "geometries" not in c.get("arrays", {}) and [e["textures"].get(t.split(".", 1)[1]) for t in c["arrays"]["textures"].get(f"Array.{pick[1]}", [])] == coats and list(e["textures"].values()) == coats and not any(k in x.get("render_controllers", []) for m, x in wear if m != n)
            if not fits: break
            who.append((n, rc[k][0], k, pick[2]))
        else:
            ok = alone == 1 and all(isinstance(c.get("uv"), dict) and not c.get("mirror") and all(v == int(v) for q in c["uv"].values() for v in (*q["uv"], *q["uv_size"])) for b in g["bones"] for c in b.get("cubes", [])) and not any(b.get("poly_mesh") or b.get("texture_meshes") for b in g["bones"]) and not any(f'"{w}"' in other for w in (*coats, *bodies))
            if ok: out.append((coats, g, f, who))
    return out
def one_sheet(pack):
    """{name: bytes} in, {name: bytes} out with fewer sheets; and a line for each animal: (name, coats, memory before, after, faces read again)"""
    from PIL import Image
    out, told = dict(pack), []
    for coats, g, f, who in animals(pack):
        ims = [sheet(pack[f"QoL_RP/{t}.png"]) for t in coats]; d = g["description"]; W, H = d["texture_width"], d["texture_height"]
        if any(im.shape[:2] != (H, W) for im in ims): continue
        pieces, where = {}, []; read = [shown(g, im) for im in ims]
        for p in (p for r in read for p in r): pieces.setdefault((p.shape, p.tobytes()), p)
        names = [k for k in pieces if pieces[k].size]; w, h, at = shelf([pieces[k].shape[:2] for k in names]); was = sum(im.size for im in ims)
        if was - w * h * 4 < LEAST: continue
        new = np.zeros((h, w, 4), np.uint8); spot = {}
        for i, k in enumerate(names): x, y = at[i]; p = pieces[k]; new[y:y + p.shape[0], x:x + p.shape[1]] = p; spot[k] = x, y
        bodies = []
        for i, r in enumerate(read):
            b = json.loads(json.dumps(g)); b["description"].update(identifier=f"{d['identifier']}_coat{i}", texture_width=w, texture_height=h)
            for q, p in zip(each(b), r): x0, y0, *_ = face(q); x, y = spot.get((p.shape, p.tobytes()), (x0, y0)); q["uv"] = [q["uv"][0] - x0 + x, q["uv"][1] - y0 + y]
            bodies.append(b)
        buf = io.BytesIO(); Image.fromarray(new).save(buf, "PNG", optimize=True); name = f"{coats[0].rsplit('/', 1)[0]}/{d['identifier'].split('.', 1)[1]}_coats"; whole = load(pack[f]); whole["minecraft:geometry"] = bodies; out[f] = text(whole); out[f"QoL_RP/{name}.png"] = buf.getvalue()
        for t in coats: del out[f"QoL_RP/{t}.png"]
        for n, c, k, pick in who:
            e = load(out[n]); q = next(v for x, v in e.items() if x != "format_version")["description"]
            if k is None: q["textures"] = {"default": name}; q["geometry"] = {"default": bodies[pick]["description"]["identifier"]}; out[n] = text(e); continue
            q["textures"] = {"coats": name}; q["geometry"] = {f"coat{i}": b["description"]["identifier"] for i, b in enumerate(bodies)}; out[n] = text(e)
            e = load(out[c]); q = e["render_controllers"][k]; q["arrays"] = {"geometries": {"Array.bodies": [f"Geometry.coat{i}" for i in range(len(bodies))]}}; q["geometry"] = f"Array.bodies[{pick}]"; q["textures"] = ["Texture.coats"]; out[c] = text(e)
        told.append((d["identifier"].split(".", 1)[1], len(coats), was, w * h * 4, prove(pack, out, coats, g, f, who)))
    return out, told
def prove(old, new, coats, g, f, who):
    """reads the written files as the game would, by way of entity and controller: coat i must show on every face what coat i showed, and boxes and bones be the same"""
    bare = lambda d: [{**b, "cubes": [{**c, "uv": {s: q["uv_size"] for s, q in c["uv"].items()}} for c in b.get("cubes", [])]} for b in d["bones"]]; B = {x["description"]["identifier"]: x for x in load(new[f])["minecraft:geometry"]}; n = 0
    for e, c, k, pick in who:
        d = next(v for x, v in load(new[e]).items() if x != "format_version")["description"]
        if k is None: im, pairs = sheet(new[f"QoL_RP/{d['textures']['default']}.png"]), [(coats[pick], "Geometry.default")]
        else:
            r = load(new[c])["render_controllers"][k]; im = sheet(new[f"QoL_RP/{d['textures'][r['textures'][0].split('.')[1]]}.png"]); order = r["arrays"]["geometries"]["Array.bodies"]; pairs = list(zip(coats, order))
        if k is not None and (r["geometry"] != f"Array.bodies[{pick}]" or len(order) != len(coats)): raise SystemExit(f"{k}: picks another way")
        for t, o in pairs:
            b = B[d["geometry"][o.split(".")[1]]]; was = sheet(old[f"QoL_RP/{t}.png"])
            if bare(b) != bare(g) or [b["description"][x] for x in ("texture_width", "texture_height")] != [im.shape[1], im.shape[0]]: raise SystemExit(f"{t}: more than the paint moved")
            for p, q, u, v in zip(shown(g, was), shown(b, im), each(g), each(b)):
                if p.shape != q.shape or (p != q).any() or u["uv_size"] != v["uv_size"]: raise SystemExit(f"{t}: a face reads other paint")
                n += 1
    return n
if __name__ == "__main__":
    import subprocess
    names = [n for n in subprocess.run(["git", "ls-files", "-z", "QoL_RP", "QoL_BP/scripts"], cwd=ROOT, capture_output=True, check=True).stdout.decode().split("\0") if n.endswith((".json", ".js", ".png"))]; old = {n: (ROOT / n).read_bytes() for n in names}; new, told = one_sheet(old)
    for n, k, a, b, f in told: print(f"{n}: {k} coats, {a / 1e6:.2f} -> {b / 1e6:.2f} MB in memory, {f} faces read the same")
    print(f"{len(told)} animals, {sum(a - b for _, _, a, b, _ in told) / 1e6:.2f} MB of memory less")
    if "--out" in sys.argv:
        for n, b in new.items():
            if old.get(n) != b: p = Path(sys.argv[sys.argv.index("--out") + 1]) / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
