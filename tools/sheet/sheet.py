"""A sheet of any mob to comment on: the animal in 3D, every part, move and coat with a name that never changes, and a Note button.
    python3 tools/sheet/sheet.py thylacoleo_adult [--out page.html] [--lang es]      any entity of the pack, by the end of its name
    ... --coat KEY             only that coat: a light page     --height 780     for a frame inside a chat, which has no height of its own
    ... --body KEY             another of its bodies, when it has several
    ... --with FILE.json       names and lines written by hand (README): they take the place of the automatic ones
    ... --shot "P.neck,M.walk,0.8" [--yaw 35 --pitch 10 --dist 200]      a picture of one note, beside the page (needs node with playwright)
    python3 tools/sheet/sheet.py --all       tries every mob and says which cannot be done, and why
Reads the pack, never writes there. No dependencies; with Pillow the page weighs less."""
import argparse, base64, gzip, io, json, os, re, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; RP, BP = ROOT / "QoL_RP", ROOT / "QoL_BP"
W = json.loads((HERE / "words.json").read_text(encoding="utf-8"))
class No(Exception): pass

def load(p): return json.loads(re.sub(r"^\s*//.*$", "", Path(p).read_text(encoding="utf-8-sig"), flags=re.M))
def three(v): return [float(x) for x in v] if isinstance(v, list) else [float(v)] * 3

_pack = {}
def pack():
    """every entity, geometry, clip, render controller and behaviour of the pack, read once"""
    if not _pack:
        P = _pack; P["geo"] = {}; P["clip"] = {}; P["rc"] = {}
        for f in sorted(RP.glob("models/**/*.json")): P["geo"].update({g["description"]["identifier"]: g for g in load(f).get("minecraft:geometry", [])})
        for f in sorted(RP.glob("animations/**/*.json")): P["clip"].update(load(f).get("animations", {}))
        for f in sorted(RP.glob("render_controllers/**/*.json")): P["rc"].update(load(f)["render_controllers"])
        P["ent"] = {(d := load(f)["minecraft:client_entity"]["description"])["identifier"]: d for f in sorted(RP.glob("entity/**/*.json"))}
        P["beh"] = {(d := load(f)["minecraft:entity"])["description"]["identifier"]: d for f in sorted(BP.glob("entities/**/*.json"))}
        P["wild"] = {load(f)["minecraft:spawn_rules"]["description"]["identifier"] for f in BP.glob("spawn_rules/**/*.json")}
        P["lang"] = dict(l.split("#")[0].strip().split("=", 1) for l in (RP / "texts/en_US.lang").read_text(encoding="utf-8").splitlines() if "=" in l)
    return _pack

def find(name):
    ids = pack()["ent"]; n = name.split(":")[-1]; hit = [i for i in ids if i.split(":")[-1] == n] or [i for i in ids if n in i.split(":")[-1]]
    if len(hit) != 1: raise No(f"{name}: " + ("which one? " + " ".join(sorted(h.split(":")[-1] for h in hit)) if hit else "no entity of the pack has that name"))
    return hit[0]

# ---- the model
def turn_uv(c, bone):
    """box uv written out as one rectangle a face, as the game unfolds it"""
    u = c.get("uv", [0, 0])
    if isinstance(u, dict): return {f: list(q["uv"]) + list(q.get("uv_size", [1, 1])) for f, q in u.items()}
    a, b = u; w, h, d = (int(s) for s in c["size"]); o = {"east": [a, b + d, d, h], "north": [a + d, b + d, w, h], "west": [a + d + w, b + d, d, h], "south": [a + 2 * d + w, b + d, w, h], "up": [a + d, b, w, d], "down": [a + d + w, b, w, d]}
    if c.get("mirror", bone.get("mirror")):
        o["east"], o["west"] = o["west"], o["east"]; o = {f: [q[0] + q[2], q[1], -q[2], q[3]] for f, q in o.items()}
    return o
def model(g):
    bones, cubes = [], []; low = {b["name"].lower(): b["name"] for b in g["bones"]}
    for j, b in enumerate(g["bones"]):
        bones.append({"n": b["name"], "p": low.get(str(b.get("parent", "")).lower()), "pv": b.get("pivot", [0, 0, 0]), "r": b.get("rotation", [0, 0, 0])})
        for i, c in enumerate(b.get("cubes", [])):
            f = c.get("inflate", b.get("inflate", 0)); uv = {k: q for k, q in turn_uv(c, b).items() if q[2] and q[3]}
            if uv: cubes.append({"b": j, "i": i, "o": [x - f for x in c["origin"]], "s": [x + 2 * f for x in c["size"]], **({"r": c["rotation"], "pv": c.get("pivot", b.get("pivot", [0, 0, 0]))} if any(c.get("rotation", ())) else {}), "uv": uv})
    return bones, cubes, low

# ---- the moves
def clip(a, low):
    def keys(v):
        if not isinstance(v, dict): return [[0, *three(v)]]
        if not re.match(r"[\d.]", next(iter(v), "0")): return [[0, *three(v.get("post", v.get("pre")))]]
        o = []
        for t, q in sorted(v.items(), key=lambda x: float(x[0])):
            for e in ([q[k] for k in ("pre", "post") if k in q] if isinstance(q, dict) else [q]): o.append([float(t), *three(e)])
        return o
    if re.search(r"query|math|variable|\b[qv]\.", json.dumps(a.get("bones", {})), re.I): raise No("formulas")
    bones = {low[n.lower()]: {c[:3]: keys(v) for c, v in b.items() if c in ("rotation", "position", "scale")} for n, b in a.get("bones", {}).items() if n.lower() in low}
    if not bones: raise No("moves no bone of this body")
    last = max((k[-1][0] for b in bones.values() for k in b.values()), default=0); m = re.search(r"(?:variable\.step|distance_moved) \* ([\d.]+)", str(a.get("anim_time_update", "")))
    return {"len": a.get("animation_length") or last or 1, "bones": bones, **({"blocks": 1 / float(m[1])} if m and float(m[1]) else {})}

# ---- what shows and what hides
def rule(e, value):
    """does the bone show when every property is `value`? None: cannot tell"""
    e = re.sub(r"(?:q|query)\.is_on_ground", "1.0", str(e)); e = re.sub(r"(?:query|q)\.property\('[^']*'\)|(?:query|q|variable|v)\.\w+", str(float(value)), e)
    e = e.replace("&&", " and ").replace("||", " or "); e = re.sub(r"!(?!=)", " not ", e)
    if not re.fullmatch(r"(?:[\d.\s()<>=!+*/-]|and|or|not|True|False)+", e): return None
    try: return bool(eval(e, {"__builtins__": {}}))
    except Exception: return None
def sets(ent, bones, L):
    """(which bones each variant hides) from the part_visibility of the render controllers"""
    R = {}
    for r in ent.get("render_controllers", []):
        for part in pack()["rc"].get(r if isinstance(r, str) else next(iter(r)), {}).get("part_visibility", []):
            for k, e in part.items():
                if k != "*": R.update({b["n"]: e for b in bones if re.fullmatch(re.escape(k).replace(r"\*", ".*"), b["n"], re.I)})
    pick = {n: int(m[1]) for n, e in R.items() if (m := re.fullmatch(r"\s*(?:query|q)\.property\('[^']*'\)\s*==\s*(\d+)\s*", str(e)))}; rest = {n: rule(e, 0) for n, e in R.items() if n not in pick}
    gone = {n for n, s in rest.items() if s is False}
    if pick: return [(f"U.{k}", f"{W['facts']['set'][L]} {k + 1}", gone | {n for n, v in pick.items() if v != k}) for k in sorted(set(pick.values()))]
    other = {n for n, e in R.items() if rule(e, 1) is False}
    return [("U.rest", W["facts"]["asis"][L], gone)] + ([("U.other", W["facts"]["other"][L], other)] if other != gone and gone else [])

# ---- names
def stem(n):
    s = re.sub(r"\d+", "", n); s = re.sub(r"^(?:left|right)(?=[A-Z_])", "", s, flags=re.I); return re.sub(r"_?(?:L|R|_l|_r|[Ll]eft|[Rr]ight)$", "", s).strip("_.") or n
def parts(bones, cubes, L):
    stems = {stem(b["n"]) for b in bones}; out = {}; full = {c["b"] for c in cubes}; known = 0
    for j, b in enumerate(bones):
        if j not in full: continue
        s = stem(b["n"]); w = next((x for x in W["parts"] if (re.fullmatch(x[0], s) or len(s) > 2 and re.fullmatch(x[0], s.lower())) and (len(x) < 5 or x[4] in stems)), None); known += bool(w) * sum(c["b"] == j for c in cubes)
        out.setdefault(w[1] if w else s, (w[2 + L] if w else spaced(s), []))[1].append(b["n"])
    order = [x[1] for x in W["parts"]]; return [{"code": f"P.{k}", "name": v[0], "of": [re.escape(n) for n in v[1]]} for k, v in sorted(out.items(), key=lambda x: order.index(x[0]) if x[0] in order else 999)], known / max(1, len(cubes))
def spaced(k): return re.sub(r"[_.]+", " ", re.sub(r"^[a-e]_", "", k)).strip().capitalize()

def automatic(i, ent, bones, cubes, low, g, L):
    P = pack(); n = i.split(":")[-1]; notes = []; T = lambda k: W["facts"][k][L]
    moves, clips = [], {}; todo = [(k, v) for k, v in ent.get("animations", {}).items() if v in P["clip"]] + [("dance" if c.endswith(".default") else "dance_" + c.split(".")[-1], c) for c in P["clip"] if c.startswith(f"animation.qol_dance.{n}.")]
    for k, v in todo:
        try: c = clip(P["clip"][v], low)
        except No as e: notes.append(f"{k} left out: {e}"); continue
        w = W["moves"].get(k) or W["moves"].get(re.sub(r"[_\d].*$", "", k)); extra = re.sub(r"^[a-z]+[_]?", "", k) if w and k not in W["moves"] else ""
        clips[f"M.{k}"] = c; moves.append({"code": f"M.{k}", "name": f"{w[L]} {extra}".strip() if w else spaced(k), "mark": "game"})
    if not moves: clips["M.none"] = {"len": 1, "bones": {}}; moves = [{"code": "M.none", "name": "-", "mark": "missing"}]; notes.append("it has no move this page can play")
    moves.sort(key=lambda m: ["idle", "stand", "walk", "run"].index(m["code"][2:]) if m["code"][2:] in ("idle", "stand", "walk", "run") else 9)
    ps, share = parts(bones, cubes, L); comp = P["beh"].get(i, {}).get("components", {}); get = lambda k, f: (lambda v: v.get(f) if isinstance(v, dict) else None)(comp.get("minecraft:" + k)); faces = sum(len(c["uv"]) for c in cubes); d = g["description"]
    num = lambda v: (f"{v:g}" if isinstance(v, (int, float)) else "-".join(map(str, v.values() if isinstance(v, dict) else v)) if isinstance(v, (dict, list)) else str(v)).replace(".", ",."[1 - L])
    facts = [("size", "{size}")]
    if (h := get("health", "value")) is not None: facts.append(("health", T("hearts").format(num(h), num(h / 2) if isinstance(h, (int, float)) else "?")))
    if comp: a = get("attack", "damage"); facts.append(("attack", T("blow").format(num(a)) if a is not None else T("noblow")))
    if (v := get("movement", "value")) is not None: facts.append(("speed", T("speeds").format(num(v))))
    if comp: t = get("loot", "table"); facts += [("wild", T("isWild" if i in P["wild"] else "notWild")), ("loot", T("lootNone") if not t or "empty" in t else T("lootHas").format(t.split("/")[-1]))]
    facts.append(("weight", T("cost").format(len(cubes), faces, len(bones), d["texture_width"], d["texture_height"])))
    has = {p["code"][2:]: p for p in ps}; bone = lambda *k: next((has[x]["of"][0].replace("\\", "") for x in k if x in has), None); V = lambda k: W["views"][k][L]
    views = [{"name": V("whole"), "yaw": -125, "pitch": 9, "fit": 1}, {"name": V("side"), "yaw": -90, "pitch": 4, "fit": 1}, {"name": V("front"), "yaw": 180, "pitch": 4, "fit": 1}, {"name": V("behind"), "yaw": -28, "pitch": 14, "fit": 1}] + [{"name": V(k), "yaw": y, "pitch": p, "bone": b} for k, y, p, b in (("head", -118, 5, bone("head", "jaw")), ("hand", -140, 10, bone("hand", "palm", "forearm")), ("foot", -135, 14, bone("foot", "tarsus"))) if b] + [{"name": V("eye"), "yaw": -150, "eye": 1}]
    U = sets(ent, bones, L); S = W["sections"]
    sec = [{"id": "looks", "name": S["looks"][L], "from": "coats"}] + ([{"id": "sets", "name": S["sets"][L], "from": "claws"}] if len(U) > 1 else []) + [{"id": "parts", "name": S["parts"][L], "from": "parts"}, {"id": "moves", "name": S["moves"][L], "from": "moves"}, {"id": "facts", "name": S["facts"][L], "lines": [{"code": f"F.{k}", "name": T(k), "text": t, "mark": "game", **({"show": "person"} if k == "size" else {})} for k, t in facts]}, {"id": "decide", "name": S["decide"][L], "lines": [{"code": q[0], "name": q[1 + L], "text": q[3 + L], "mark": "missing"} for q in W["decide"]]}]
    return dict(id=n, name=P["lang"].get(f"entity.{i}.name") or spaced(n), parts=ps, moves=moves, clips=clips, claws=[{"code": c, "name": m, "hide": "^(?:" + "|".join(map(re.escape, sorted(h))) + ")$" if h else "(?!)"} for c, m, h in U], sections=sec, marks={k: {"name": v[0][L], "text": v[1][L]} for k, v in W["marks"].items()}, views=views), notes, share

# ---- by hand
def by_hand(d, ent, low, i):
    """a file with its own codes: parts by box, moves by clip, lines of its own"""
    P = pack(); n = i.split(":")[-1]; files = {}
    def take(m):
        f = m.pop("file", None); want = m["clip"] if "clip" in m else None
        if f: files.setdefault(f, load(RP / f"animations/{f}.animation.json")["animations"]); return next(v for k, v in files[f].items() if k.endswith("." + want))
        return P["clip"][ent["animations"][want]]
    d["clips"] = {}
    for m in d["moves"]:
        if "clip" not in m: continue
        c = clip(take(m), low)
        if "with" in m: c["bones"].update(clip(P["clip"][ent["animations"][m.pop("with")]], low)["bones"])
        d["clips"][m["code"]] = c
    return d

def part_of(ps, bone, i):
    for k, p in enumerate(ps):
        for r in p["of"]:
            n, _, q = r.partition(":") if re.search(r":\d", r) else (r, "", ""); a, _, b = q.partition("-")
            if re.fullmatch(n, bone) and (not q or int(a) <= i <= int(b or a)): return k
    raise No(f"box {i} of bone {bone} belongs to no part: name it in the file")

def picture(p):
    raw = p.read_bytes()
    try:
        from PIL import Image
        im = Image.open(p).convert("RGBA"); b = io.BytesIO(); im.save(b, "WEBP", lossless=True, exact=True, quality=100, method=6)
        if Image.open(io.BytesIO(b.getvalue())).convert("RGBA").tobytes() == im.tobytes() and len(b.getvalue()) < len(raw): return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
    except ImportError: pass
    return "data:image/png;base64," + base64.b64encode(raw).decode()

def page(name, L=0, hand=None, coat=None, height=None, light=False, body=None):
    i = find(name); P = pack(); ent = P["ent"][i]; geos = [(k, P["geo"][v]) for k, v in ent.get("geometry", {}).items() if v in P["geo"]]
    if not geos: raise No("its body is one of the game's own, not in the pack")
    if body and body not in dict(geos): raise No("bodies: " + " ".join(k for k, _ in geos))
    g = dict(geos).get(body or "default", geos[0][1]); bones, cubes, low = model(g); notes = []; share = 1
    if not cubes: raise No("its body has no boxes: it exists only for its effects or its script")
    if len(geos) > 1: notes.append("it has more bodies than the one shown: " + " ".join(k for k, v in geos if v is not g))
    tex = {k: RP / (v + ".png") for k, v in ent.get("textures", {}).items()}; lost = [k for k, f in tex.items() if not f.exists()]; tex = {k: f for k, f in tex.items() if f.exists()}
    if lost: notes.append("textures not in the pack: " + " ".join(lost))
    if not tex: raise No("no texture in the pack")
    d, more, share = automatic(i, ent, bones, cubes, low, g, L); notes += more; coats = [{"code": f"L.{k}", "name": spaced(k), "file": k} for k in tex]
    if hand: d.update(by_hand(load(hand), ent, low, i)); coats = d.get("coats", coats)
    if coat: coats = [c for c in coats if coat in (c["file"], c["code"])] or sys.exit(f"no coat {coat}: " + " ".join(c["file"] for c in coats))
    for c in cubes: c["k"] = part_of(d["parts"], bones[c["b"]]["n"], c["i"])
    empty = [p["code"] for k, p in enumerate(d["parts"]) if not any(c["k"] == k for c in cubes)]
    if empty: raise No(f"parts with no box: {empty}")
    codes = [x["code"] for x in coats + d["claws"] + d["parts"] + d["moves"] + [l for s in d["sections"] for l in s.get("lines", [])]]; twice = {c for c in codes if codes.count(c) > 1}
    if twice: raise No(f"codes used twice: {twice}")
    scale = str(ent.get("scripts", {}).get("scale", 1)); own = P["beh"].get(i, {}).get("components", {}).get("minecraft:scale", 1); own = own.get("value", 1) if isinstance(own, dict) else own
    try: scale = float(scale) * float(own)
    except (TypeError, ValueError): scale = 1.0; notes.append("its size is a formula: shown at 1")
    v = load(BP / "manifest.json")["header"]["version"]
    for p in d["parts"]: p.pop("of")
    for x in ("pack", "look"): d.pop(x, None)
    d.update(version=".".join(map(str, v)) if isinstance(v, list) else str(v), lang=("en", "es")[L], ui={k: q[L] for k, q in W["ui"].items()}, scale=scale, bones=bones, cubes=cubes, coats=coats, tw=g["description"]["texture_width"], th=g["description"]["texture_height"])
    if light: return d, notes, share, g
    pack64 = lambda o: base64.b64encode(gzip.compress(json.dumps(o, ensure_ascii=False, separators=(",", ":")).encode(), mtime=0)).decode()
    qr = re.sub(r"^export ", "", (BP / "scripts/diag_qr.js").read_text(encoding="utf-8"), flags=re.M); h = (HERE / "page.html").read_text(encoding="utf-8")
    if height:
        for a, b in (("height:100vh;height:100dvh;", f"height:{height}px;"), ("height:40vh;height:40dvh;", f"height:{int(height * .4)}px;")): assert a in h; h = h.replace(a, b)
    for a, b in (("__LANG__", d["lang"]), ("__TITLE__", d["name"].replace("&", "&amp;").replace("<", "&lt;")), ("/*__QR__*/", qr), ("__DATA__", pack64(d)), ("__TEX__", json.dumps([picture(tex[c["file"]]) for c in coats]))): h = h.replace(a, b, 1)
    return d, notes, share, h

SHOT = """const {chromium}=require('playwright');(async()=>{const [f,at,y,p,d,o]=process.argv.slice(2),b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']}),g=await b.newPage({viewport:{width:1200,height:800}});g.on('pageerror',e=>{console.error(String(e));process.exitCode=1});await g.goto('file://'+f);await g.waitForFunction('window.sheet&&window.sheet.done',null,{timeout:60000});await g.addStyleTag({content:'#list,#bar,#views,#qr{display:none!important}body{grid-template-columns:1fr 0!important}'});await g.waitForTimeout(300);
const no=await g.evaluate(([at,y,p,d])=>sheet.shot(at,y,p,d),[at,...[y,p,d].map(v=>v===''?null:+v)]);if(no.length){console.error('the page has no '+no.join(' '));process.exitCode=1}await g.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));await g.waitForTimeout(400);await g.screenshot({path:o});console.log(o);await b.close()})().catch(e=>{console.error(String(e));process.exit(1)})"""
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("mob", nargs="?"); a.add_argument("--out"); a.add_argument("--lang", choices=("en", "es"), default="en"); a.add_argument("--with", dest="hand"); a.add_argument("--coat"); a.add_argument("--body"); a.add_argument("--height", type=int); a.add_argument("--all", action="store_true"); a.add_argument("--shot"); a.add_argument("--yaw", default=""); a.add_argument("--pitch", default=""); a.add_argument("--dist", default=""); a = a.parse_args(); L = a.lang == "es"
    if a.all:
        good, bad, named = 0, [], []
        for i in pack()["ent"]:
            try: _, n, s, _ = page(i, L, light=True); good += 1; named.append(s); print(f"{i.split(':')[-1]:38}{s:5.0%} of its boxes named" + ("" if not n else "   " + "; ".join(n)))
            except No as e: bad.append(f"{i.split(':')[-1]}: {e}")
        print(f"\n{good} of {good + len(bad)} can have a sheet; {sum(named) / len(named):.0%} of the boxes have a name in words", *bad, sep="\n  "); return
    if not a.mob: sys.exit(__doc__)
    try: d, notes, share, h = page(a.mob, L, a.hand, a.coat, a.height, body=a.body)
    except No as e: sys.exit(str(e))
    out = Path(a.out or Path(tempfile.gettempdir()) / f"sheet_{d['id']}.html").resolve(); out.write_text(h, encoding="utf-8"); print(out, f"{out.stat().st_size / 1e6:.2f} MB, {len(d['parts'])} parts, {len(d['clips'])} moves, {len(d['coats'])} coats, {share:.0%} of the boxes named", *notes, sep="\n  ", flush=True)
    if a.shot:
        js = Path(tempfile.mkdtemp()) / "shot.js"; js.write_text(SHOT); env = dict(os.environ); env.setdefault("NODE_PATH", subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
        sys.exit(subprocess.run(["node", str(js), str(out), a.shot, a.yaw, a.pitch, a.dist, str(out.with_name(out.stem + "_" + re.sub(r"[^\w.]+", "_", a.shot) + ".png"))], env=env).returncode)
if __name__ == "__main__": main()
