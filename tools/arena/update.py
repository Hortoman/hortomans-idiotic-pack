"""Did a boss change? Builds the arena out of main and the branches where a boss is still held back, and says which files of the page are new.
    python3 tools/arena/update.py [OUT=/tmp/arena]        "nothing new", or it builds, runs check.mjs and lists the files to publish (same page, note: .synaptic/knowledge/building/arena.md)
    python3 tools/arena/update.py OUT --done              after publishing: writes tools/arena/published.json, to be saved on main
It reads git only and changes no branch. What is held back stays held back: nothing of it goes into main, only onto the page."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
HELD = ["hold/ares"]          # where a boss waits. Released: take it out. Another one: put it in
R = Path(__file__).resolve().parents[2]; BOOK = R / "tools/arena/published.json"; OUT = Path(next((a for a in sys.argv[1:] if a[0] != "-"), "/tmp/arena")); git = lambda *a: subprocess.run(["git", "-C", str(R), *a], check=True, capture_output=True).stdout
MINE = re.compile(r"QoL_BP/scripts/(util|ruler|boss_\w+|voice_data|humbaba\w*|hydra\w*|nyar\w*|ares\w*|phoenix\w*|evil_skeleton|skeleton_squad)\.js$|QoL_BP/entities/(evil|marrow)_skeleton|QoL_RP/(entity|models/entity|animations|animation_controllers|textures/entity)/(qol_)?(humbaba|hydra|nyar|ares|(black_)?phoenix|evil_|marrow_|rock_troll)|QoL_RP/sounds/sound_definitions\.json$|tools/(sound/(conductor\.js|standins\.py)|ik/live\.html)$")
ARENA = re.compile(r"tools/arena/(?!published\.json|update\.py|odds|tune|practise)")
def tree(ref): return {p: b for l in git("ls-tree", "-r", ref).decode().splitlines() for m, p in [l.split("\t", 1)] for b in [m.split()[2]]}
git("fetch", "-q", "origin", "main"); main = tree("origin/main"); base = {p: b for p, b in main.items() if MINE.match(p) or ARENA.match(p)}; book = json.loads(BOOK.read_text()) if BOOK.exists() else {}
if "--done" in sys.argv: made = json.loads((OUT.parent / (OUT.name + ".json")).read_text()); BOOK.write_text(json.dumps(made, indent=0) + "\n"); print("written down:", made["state"]); sys.exit()
REST = [p for p in main if re.match(r"QoL_RP/sounds/|tools/sound/|tools/arena/", p)]
state = lambda w: hashlib.sha256(json.dumps(sorted(w.items())).encode()).hexdigest()[:16]
def over(want, h, c, notes):
    """want with what this boss's branch has changed up to commit c; the rest of the pack stays as on main"""
    want = dict(want); old, new = tree(git("merge-base", "origin/main", c).decode().strip()), tree(c)
    for p in sorted(set(old) | set(new)):
        if not MINE.match(p) or old.get(p) == new.get(p): continue
        if old.get(p) != main.get(p) and main.get(p) != new.get(p): notes.append(f"changed in main and in {h}, taken from {h}: {p}")
        want.pop(p, None) if p not in new else want.__setitem__(p, new[p])
    return want
def lay(want, T, need=()):
    proc = subprocess.Popen(["git", "-C", str(R), "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for p in dict.fromkeys([*need, *want]):
        proc.stdin.write((want.get(p, main.get(p)) + "\n").encode()); proc.stdin.flush(); n = int(proc.stdout.readline().split()[2]); b = proc.stdout.read(n); proc.stdout.read(1); (T / p).parent.mkdir(parents=True, exist_ok=True); (T / p).write_bytes(b)
    proc.stdin.close(); proc.wait()
def runs(want):
    """do the scripts load together at all? A boss in the middle of being built may not"""
    with tempfile.TemporaryDirectory() as tmp:
        T = Path(tmp); lay({p: b for p, b in want.items() if not re.search(r"\.(png|ogg)$|/(models|animations)/", p)}, T, REST); (T / "package.json").write_text('{"type":"module"}'); ok = subprocess.run([sys.executable, str(T / "tools/arena/build.py"), str(T / "out")], env={**os.environ, "QUICK": "1"}, capture_output=True, text=True)
        return not ok.returncode and not subprocess.run(["node", "-e", f"import('{T}/out/sim.js').then(()=>process.exit(0),()=>process.exit(1))"], capture_output=True).returncode
want = base; notes = []; held = {}
for h in HELD:
    if subprocess.run(["git", "-C", str(R), "fetch", "-q", "origin", f"+refs/heads/{h}:refs/remotes/origin/{h}"], capture_output=True).returncode: notes.append(f"{h} is gone: take it out of HELD if its boss is in main now"); continue
    for i, c in enumerate(git("rev-list", "-15", f"origin/{h}", "^origin/main").decode().split()):
        n = []; w = over(want, h, c, n)
        if state(w) == book.get("state") or runs(w): want = w; notes += n; held[h] = c; i and notes.append(f"{h}: the newest {i} commits do not run yet (half built), taken: {c[:7]}"); break
    else: print(f"LOOK {h}: none of its last 15 commits runs. Nothing built: the page keeps its boss as it is"); sys.exit(1)
for n in notes: print("LOOK", n)
if book.get("state") == state(want): print("nothing new"); sys.exit()
with tempfile.TemporaryDirectory() as tmp:
    T = Path(tmp); lay(want, T, REST); src = (T / "tools/arena/build.py").read_text()
    for f in (T / "QoL_BP/scripts").glob("*.js"):
        if re.search(r'from "\./boss_kit\.js"', f.read_text()) and "begin" in f.read_text() and not re.search(rf'"{f.stem}[ "]|[ "]{f.stem}[ "]', src) and not f.stem.startswith("boss_"): print(f"LOOK a boss the arena does not know: {f.stem}.js (BOSS in build.py, KIT in sim.js, ALL in roster.js)")
    subprocess.run([sys.executable, str(T / "tools/arena/build.py"), str(OUT)], check=True)
(OUT.parent / "package.json").write_text('{"type":"module"}\n') if not (OUT.parent / "package.json").exists() else None
files = {str(f.relative_to(OUT)): hashlib.sha256(f.read_bytes()).hexdigest()[:16] for f in sorted(OUT.rglob("*")) if f.is_file()}; (OUT.parent / (OUT.name + ".json")).write_text(json.dumps(dict(state=state(want), held=held, files=files))); was = book.get("files", {})
parts = [subprocess.Popen(["node", str(R / "tools/arena/check.mjs"), str(OUT), "1"], env={**os.environ, "ONLY": q}) for q in ("^(humbaba|hydra|nyar)", "^(?!humbaba|hydra|nyar).*ares", "^(?!humbaba|hydra|nyar)(?!.*ares)")]; ok = not any([p.wait() for p in parts])
print("\nPUBLISH", *(f for f in files if files[f] != was.get(f)), sep="\n  "); gone = [f for f in was if f not in files]; gone and print("REMOVE", *gone, sep="\n  "); print("check: " + ("every fight ended clean" if ok else "LOOK above, do not publish before that is understood")); sys.exit(0 if ok else 1)
