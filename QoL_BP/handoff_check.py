#!/usr/bin/env python3
"""Package health check for the QoL Toolkit. Run it before and after every change:  python3 handoff_check.py
(Needs the whole repository: the resource pack, CHANGELOG.md and .synaptic/ are next to this folder. It does not work on the .mcaddon alone.)

Checks: versions agree in every manifest place, CHANGELOG.md's newest entry matches that version (if not,
somebody changed the package without documenting it), every script has its row in the module map of the brain
(../.synaptic/knowledge/building/module-map.md), every link in the brain leads to a real file, JS syntax,
imports resolve to real exports. Prints exports nobody imports (dead-code candidates) for information.
Exit code 1 = a real problem."""
import glob, json, os, re, shutil, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
problems = []
def bad(msg): problems.append(msg); print("PROBLEM:", msg)

# 1. versions -------------------------------------------------------------------------------------------
bp = json.load(open(os.path.join(here, "manifest.json")))
rp_path = os.path.join(here, "..", "QoL_RP", "manifest.json")
vers = {"BP header": bp["header"]["version"], "BP script module": bp["modules"][0]["version"]}
for _i, _m in enumerate(bp["modules"][1:], 1): vers[f"BP {_m['type']} module"] = _m["version"]   # 2.1.25: the data module
rp_uuid = None
if os.path.exists(rp_path):
    rp = json.load(open(rp_path))
    rp_uuid = rp["header"]["uuid"]
    vers["RP header"] = rp["header"]["version"]
    vers["RP module"] = rp["modules"][0]["version"]
    dep = [d for d in bp["dependencies"] if d.get("uuid") == rp_uuid]
    if dep: vers["BP -> RP dependency"] = dep[0]["version"]
    else: bad("BP manifest has no dependency on the RP uuid")
else:
    print("note: ../QoL_RP not found, resource-pack versions not checked")
if len({tuple(v) for v in vers.values()}) != 1: bad(f"manifest versions disagree: {vers}")
current = ".".join(map(str, bp["header"]["version"]))
print("manifest version:", current)

# 2. notes -----------------------------------------------------------------------------------------------
repo = os.path.dirname(here)
brain = os.path.join(repo, ".synaptic")
def read(path): return open(path, encoding="utf-8").read() if os.path.exists(path) else ""
log = read(os.path.join(repo, "CHANGELOG.md"))
if not log: bad("CHANGELOG.md is missing")
m = re.search(r"^- \*\*(\d+\.\d+\.\d+)\*\*", log, re.M)
logged = m.group(1) if m else None
if logged != current:
    bad(f"UNDOCUMENTED CHANGES: manifest is v{current} but the newest CHANGELOG.md entry is v{logged}. "
        "Another chat changed the package without logging it: compare the code with the module map, then add an entry marked (inferred).")
shown = re.search(r'PACK_VERSION = "([\d.]+)"', read(os.path.join(here, "scripts", "pack_diag.js")))
if not shown or shown.group(1) != current: bad(f"PACK_VERSION in scripts/pack_diag.js is {shown and shown.group(1)}, the manifest is {current}: the diagnostics would name the wrong version")
modules = read(os.path.join(brain, "knowledge", "building", "module-map.md"))
if not modules: bad("the module map is missing: .synaptic/knowledge/building/module-map.md")
scripts = sorted(glob.glob(os.path.join(here, "scripts", "*.js")))
for f in scripts:
    if f"| {os.path.basename(f)} |" not in modules: bad(f"{os.path.basename(f)} has no row in the module map")

notes = [os.path.join(repo, "CLAUDE.md"), os.path.join(repo, "TODO.md"), os.path.join(here, "HANDOFF.md"), os.path.join(here, "docs", "README.md")]
notes += [f for f in glob.glob(os.path.join(brain, "**", "*.md"), recursive=True) if os.sep + "references" + os.sep not in f]
for f in notes:
    name = os.path.relpath(f, repo)
    text = read(f)
    if not text: bad(f"{name} is missing"); continue
    for link in re.findall(r"\]\(([^)#\s]+)", text):
        if "://" not in link and not os.path.exists(os.path.join(os.path.dirname(f), link)): bad(f"{name} links to {link} but the file is missing")
    if re.search(r"^\W*HALF DONE:", text, re.M): print(f"NOTE: {name} says HALF DONE: finish that first, then remove the line")

# 3. syntax ---------------------------------------------------------------------------------------------
node = shutil.which("node")
for f in scripts:
    if node:
        r = subprocess.run([node, "--input-type=module", "--check"], stdin=open(f, "rb"), capture_output=True)
        if r.returncode: bad(f"syntax error in {os.path.basename(f)}: {r.stderr.decode()[:300]}")
    else:
        print("note: node not found, syntax not checked"); break
for f in glob.glob(os.path.join(here, "..", "QoL_RP", "**", "*.json"), recursive=True) + [os.path.join(here, "manifest.json")]:
    try: json.load(open(f, encoding="utf-8"))
    except Exception as e: bad(f"invalid JSON {f}: {e}")

# 4. imports / exports ----------------------------------------------------------------------------------
src = {os.path.basename(f): open(f, encoding="utf-8").read() for f in scripts}
exports = {n: set(re.findall(r"export\s+(?:const|(?:async\s+)?function\*?|let|class)\s+(\w+)", s)) for n, s in src.items()}
imported = {n: set() for n in src}
for n, s in src.items():
    for names, mod in re.findall(r'import\s*\{([^}]+)\}\s*from\s*"([^"]+)"', s):
        if not mod.startswith("./"): continue
        target = os.path.basename(mod)
        if target not in src: bad(f"{n} imports missing module {mod}"); continue
        for part in names.split(","):
            name = part.strip().split(" as ")[0].strip()
            if not name: continue
            imported[target].add(name)
            if name not in exports[target] and not re.search(rf"(?m)^export (?:const|let) .*[, ]{name}\s*=|^export \{{[^}}]*\b{name}\b", src[target]): bad(f"{n} imports {name} which {target} does not export")
            if len(re.findall(r"\b%s\b" % re.escape(part.strip().split(" as ")[-1]), s)) < 2:
                print(f"info: {n} imports {name} but never uses it")
print("info: exports nobody imports (dead-code candidates):",
      ", ".join(f"{n}:{e}" for n, es in sorted(exports.items()) for e in sorted(es - imported[n])) or "none")

import glob
towers = glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "structures", "qol", "babel_*.mcstructure"))
tombs = glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "structures", "qol", "tomb_*.mcstructure"))
if not glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "structures", "qol", "hell_*.mcstructure")): bad("no pieces of the land below the temple: run babel_gen.py before building")
if not tombs: bad("no pieces of the temple on Mars: run babel_gen.py before building")
if len(towers) != 9: bad(f"{len(towers)} of 9 Babel structures: run babel_gen.py before building")
# one name for one thing: a merge once left two names for the cursed sword, and the old one could win (2.91.0)
_names = [l.split("=")[0] for l in read(os.path.join(repo, "QoL_RP", "texts", "en_US.lang")).split("\n") if "=" in l and not l.startswith("#")]
if len(_names) != len(set(_names)): bad(f"en_US.lang names something twice: {sorted({n for n in _names if _names.count(n) > 1})}")
# every mob dances (2.87.0): a clip that fits its bones, or a line with the reason in tools/dance/hops.json
def every_mob_dances():
    rp = os.path.join(repo, "QoL_RP"); clip = dict(re.findall(r'"([\w:]+)": "(\w+)"', read(os.path.join(here, "scripts", "dance_data.js")).split("CLIP", 2)[-1])); hops = json.load(open(os.path.join(repo, "tools", "dance", "hops.json")))
    bones = {g["description"]["identifier"]: {b["name"].lower() for b in g.get("bones", [])} for f in glob.glob(rp + "/models/**/*.json", recursive=True) for g in json.load(open(f)).get("minecraft:geometry", [])}
    for f in sorted(glob.glob(here + "/entities/*.json")):
        e = json.load(open(f))["minecraft:entity"]; i = e["description"]["identifier"]; c = e.get("components", {}); family = c.get("minecraft:type_family", {}).get("family", [])
        if "minecraft:health" not in c or "inanimate" in family: continue
        if i not in clip:
            if i not in hops: bad(f"{i} has no dance and no reason in tools/dance/hops.json: the mob recipe, step 5")
            continue
        n = i.split(":")[1]; look = os.path.join(rp, "entity", n + ".entity.json"); moves = os.path.join(rp, "animations", f"dance_{clip[i]}.animation.json")
        if not os.path.exists(moves): bad(f"{i}: its dance {clip[i]} has no file"); continue
        if not os.path.exists(look): continue
        g = json.load(open(look))["minecraft:client_entity"]["description"]["geometry"]; g = g.get("suit") or g.get("default") or next(iter(g.values()))
        lost = {b.lower() for a in json.load(open(moves))["animations"].values() for b in a["bones"]} - bones.get(g, set())
        if g in bones and lost: bad(f"{i}: its dance moves bones the model no longer has ({', '.join(sorted(lost)[:4])}): run tools/dance/make_dances.py")
every_mob_dances()
# the client drops a wrong name without a word: every body, picture, clip, state, bone and property a client file names must exist
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(repo, "tools", "check"))
import client_lint
for m in client_lint.lint(repo)[0]: bad(m)
# a rule against damage is written false up to format 1.21 and "no" from 1.26: the other way the game drops it without a word, and 57 figures could be killed
for f in sorted(glob.glob(here + "/entities/*.json")):
    t = read(f); new = tuple(map(int, re.search(r'"format_version":\s*"(\d+)\.(\d+)', t).groups())) >= (1, 26)
    if re.search(r'"deals_damage":\s*' + ('(true|false)' if new else '"'), t): bad(f"{os.path.basename(f)}: deals_damage is not written the way its format_version reads it")
# FEATURES.md is ordered by type: a new top-level section means something was recorded in the wrong place
FEATURE_SECTIONS = ["1. Mobs", "2. Items and crafting", "3. Dimensions and places", "4. Events", "5. Religion", "6. Menu, HUD and quality of life"]
found = [l[3:] for l in read(os.path.join(repo, "FEATURES.md")).split("\n") if l.startswith("## ")]
if len(found) != len(FEATURE_SECTIONS) or not all(f.startswith(s) for f, s in zip(found, FEATURE_SECTIONS)):
    bad(f"FEATURES.md sections are {found}: file the entry under its type, see release steps")
# every entry has a picture of its own, and images/ holds nothing else (2.91.0; his order: only current ones, no leftovers). Draw one: tools/feature_pictures.py. A *.gif there is only a preview, git leaves it out
import re as _re
page = read(os.path.join(repo, "FEATURES.md")); shown = _re.findall(r"\]\(images/([^)#\s]+)\)", page); there = {f for f in os.listdir(os.path.join(repo, "images")) if not f.endswith(".gif")}
for f in sorted(set(shown) - there): bad(f"FEATURES.md shows images/{f}, which is not there")
for f in sorted(there - set(shown) - set(_re.findall(r"images/([\w.]+)", read(os.path.join(repo, "README.md"))))): bad(f"images/{f} is shown nowhere: put it on the page or delete it")
for f in sorted({f for f in shown if shown.count(f) > 1}): bad(f"images/{f} is shown twice: each entry has its own picture")
parts = _re.split(r"\n(?=#{2,4} )", page)
for i, b in enumerate(parts):
    level = len(b) - len(b.lstrip("#")); group = i + 1 < len(parts) and len(parts[i + 1]) - len(parts[i + 1].lstrip("#")) > level          # a heading that only gathers others needs none
    if level > 2 and not group and "](images/" not in b: bad(f"FEATURES.md, '{b.splitlines()[0].strip('# ')}' has no picture")
anchor = lambda h: _re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-"); names = {anchor(l.lstrip("#")) for l in page.split("\n") if l.startswith("#")}
for a in _re.findall(r"\]\(#([^)]+)\)", page):
    if a not in names: bad(f"FEATURES.md links to #{a}, which is no heading")

print("\nALL GOOD" if not problems else f"\n{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
