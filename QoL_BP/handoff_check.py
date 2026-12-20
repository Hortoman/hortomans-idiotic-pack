#!/usr/bin/env python3
"""Package health check for the QoL Toolkit. Run it before and after every change:  python3 handoff_check.py
(Works from the pack folder; looks for the resource pack next to it as ../QoL_RP.)

Checks: versions agree in all 5 manifest places, HANDOFF.md's newest log entry matches that version (if not,
somebody changed the package without documenting it), every script is described in HANDOFF.md, JS syntax,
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

# 2. handoff log ----------------------------------------------------------------------------------------
md_path = os.path.join(here, "HANDOFF.md")
md = open(md_path, encoding="utf-8").read() if os.path.exists(md_path) else ""
if not md: bad("HANDOFF.md is missing")
m = re.search(r"^### v(\d+\.\d+\.\d+)", md, re.M)
logged = m.group(1) if m else None
if logged != current:
    bad(f"UNDOCUMENTED CHANGES: manifest is v{current} but the newest HANDOFF.md log entry is v{logged}. "
        "Another instance changed the package without logging it: diff the code against the module map, then add an 'inferred' entry.")
scripts = sorted(glob.glob(os.path.join(here, "scripts", "*.js")))
for f in scripts:
    if os.path.basename(f) not in md: bad(f"{os.path.basename(f)} is not described in HANDOFF.md (module map)")

for d in sorted(set(re.findall(r"docs/[A-Z_]+\.md", md))):
    if not os.path.exists(os.path.join(here, d)): bad(f"HANDOFF.md names {d} but the file is missing")
if "RESUME BLOCK (ACTIVE)" in md: print("NOTE: a RESUME block is active at the top of HANDOFF.md: finish it first, then remove it")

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
exports = {n: set(re.findall(r"export\s+(?:const|function\*?|let|class)\s+(\w+)", s)) for n, s in src.items()}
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
            if name not in exports[target]: bad(f"{n} imports {name} which {target} does not export")
            if len(re.findall(r"\b%s\b" % re.escape(part.strip().split(" as ")[-1]), s)) < 2:
                print(f"info: {n} imports {name} but never uses it")
print("info: exports nobody imports (dead-code candidates):",
      ", ".join(f"{n}:{e}" for n, es in sorted(exports.items()) for e in sorted(es - imported[n])) or "none")

print("\nALL GOOD" if not problems else f"\n{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
