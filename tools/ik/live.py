"""One live page for any mob or boss: plays the game files (geometry, animation, texture), with every move on a button. Not a film: what is wrong in the files is wrong here.
    python3 tools/ik/live.py FOLDER [FOLDER ...] [--out page.html] [--title "The pale hydra"] [--scale 1.5]      one folder a body or phase: *.geo.json, *.animation.json, *.png
    run.json in a folder, {"walk": units a second}: the floor goes by under that move
    ... --weigh                 only the numbers: faces, bones, sheet, what a boss still lacks, floor, seams of the loops
    ... --still idle:0,bite:1.2 [--yaw 35] [--pitch 12] [--zoom .8] [--body 0]      single pictures 1200 x 800 beside the page (needs node with playwright)
The page is one file; publish it as his private page and update the same one. Needs numpy. Guide for a boss: 2500 faces, 135 bones (boss-pipeline.md)."""
import argparse, base64, gzip, json, math, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; NEED = ("idle", "walk", "stagger", "roar", "pant")
b64 = lambda b: base64.b64encode(b).decode()
def one(folder, what):
    f = sorted(Path(folder).glob(what))
    if not f: sys.exit(f"{folder}: no {what}")
    if len(f) > 1 and "png" not in what: sys.exit(f"{folder}: more than one {what}, name a folder with one body")
    return f
def label(f): return one(f, "*.geo.json")[0].name[:-len(".geo.json")]
def turn(r):
    (a, b, c), S, C = np.radians((-r[0], r[1], -r[2])), np.sin, np.cos
    return np.array([[C(c), -S(c), 0], [S(c), C(c), 0], [0, 0, 1]]) @ np.array([[C(b), 0, S(b)], [0, 1, 0], [-S(b), 0, C(b)]]) @ np.array([[1, 0, 0], [0, C(a), -S(a)], [0, S(a), C(a)]])
def value(ch, t, rest):
    if ch is None: return np.array(rest, float)
    if not isinstance(ch, dict): return np.array(ch if isinstance(ch, list) else [ch] * 3, float)
    k = sorted((float(a), v.get("post", v.get("pre")) if isinstance(v, dict) else v) for a, v in ch.items()); ts = [a for a, _ in k]; return np.array([np.interp(t, ts, [float((v if isinstance(v, list) else [v] * 3)[i]) for _, v in k]) for i in range(3)])
def corners(c, b):
    f = c.get("inflate", 0); o = np.array(c["origin"], float) - f; s = np.array(c["size"], float) + 2 * f; P = o + s * np.array([(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)])
    if any(c.get("rotation", ())): p = np.array(c.get("pivot", b.get("pivot", (0, 0, 0))), float); P = (P - p) @ turn(c["rotation"]).T + p
    return P
def drawn(c): u = c.get("uv", (0, 0)); return 6 if not isinstance(u, dict) else sum(1 for v in u.values() if all(v.get("uv_size", (1, 1))))
def weigh(folder, boss=False):
    g = json.loads(one(folder, "*.geo.json")[0].read_text())["minecraft:geometry"][0]; an = json.loads(one(folder, "*.animation.json")[0].read_text())["animations"]; B = {b["name"].lower(): b for b in g["bones"]}; d = g["description"]
    up = lambda n: 0 if not B[n].get("parent") else 1 + up(B[n]["parent"].lower()); names = sorted(B, key=up); pts = {n: np.concatenate([corners(c, B[n]) for c in B[n]["cubes"]]) for n in names if B[n].get("cubes")}
    def pose(a, t):
        W, X = {}, []; chs = {k.lower(): v for k, v in a.get("bones", {}).items()}
        for n in names:
            b, ch = B[n], chs.get(n, {}); p = np.array(b.get("pivot", (0, 0, 0)), float); R = turn(value(ch.get("rotation"), t, (0, 0, 0)) + np.array(b.get("rotation", (0, 0, 0)), float)) * value(ch.get("scale"), t, (1, 1, 1)); x = p + value(ch.get("position"), t, (0, 0, 0)) - R @ p
            if b.get("parent"): Rp, tp = W[b["parent"].lower()]; R, x = Rp @ R, Rp @ x + tp
            W[n] = R, x
            if n in pts: X.append(pts[n] @ R.T + x)
        return np.concatenate(X)
    n = sum(drawn(c) for b in g["bones"] for c in b.get("cubes", ())); out = [f"{label(folder)}: {n} faces, {len(B)} bones, sheet {d['texture_width']} x {d['texture_height']}, {d['texture_width'] * d['texture_height'] * 4 / 2 ** 20:.1f} MB in memory, {len(an)} moves"]
    if n > 2500: out.append(f"  over the guide of 2500 faces by {n - 2500}")
    if len(B) > 135: out.append(f"  over the guide of 135 bones by {len(B) - 135}")
    clips = {k.split(".")[-1]: a for k, a in an.items()}; first = next((clips[k] for k in ("idle", "watch", "walk") if k in clips), next(iter(clips.values()))); ground = min(0, pose(first, 0)[:, 1].min()); lost = [w for w in NEED if w not in clips]
    if boss and lost: out.append("  a boss still lacks: " + ", ".join(lost))
    for k, a in clips.items():
        bones = {b.lower() for b in a.get("bones", {})} - set(B); T = a.get("animation_length", 1); P = [pose(a, t) for t in np.linspace(0, T, 9)]; low = min(p[:, 1].min() for p in P); say = []
        if bones: say.append("moves bones the model does not have: " + ", ".join(sorted(bones)[:4]))
        if low < ground - 5: say.append(f"{-low:.0f} units under the floor (or a hidden part is)")
        if a.get("loop") is True and (gap := np.linalg.norm(P[0] - P[-1], axis=1).max()) > 1: say.append(f"the loop jumps {gap:.1f} units at its seam")
        if say: out.append(f"  {k}: " + "; ".join(say))
    return "\n".join(out)
def page(folders, title, scale, names=None, coat=None):
    D = []
    for j, f in enumerate(folders):
        f, _, look = f.partition("@"); look = look or f; same = next((i for i, d in enumerate(D) if d["_look"] == look), None)          # FOLDER@LOOK: the moves of one folder on the model of another; shared models are stored once
        coats = [p for p in one(look, "*.png") if not coat or p.stem.endswith("_" + coat)]; D.append(dict(_look=look, run=json.loads((Path(f) / "run.json").read_text()) if (Path(f) / "run.json").exists() else {}, name=names[j] if names else label(look), scale=scale, geo=same if same is not None else b64(gzip.compress(one(look, "*.geo.json")[0].read_bytes(), mtime=0)), anim=b64(gzip.compress(one(f, "*.animation.json")[0].read_bytes(), mtime=0)), coats=same if same is not None else [(p.stem, b64(p.read_bytes())) for p in coats]))
    [d.pop("_look") for d in D]
    return (HERE / "live.html").read_text().replace('id="man" aria-pressed="true"', 'id="man" aria-pressed="false"' if os.environ.get("NOMAN") else 'id="man" aria-pressed="true"').replace("__TITLE__", title.replace("&", "&amp;").replace("<", "&lt;")).replace("__DATA__", json.dumps(D, separators=(",", ":")).replace("<", "\\u003c"))
SHOT = """const {chromium}=require('playwright');(async()=>{const [f,b,y,p,z,...s]=process.argv.slice(2),br=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']}),g=await br.newPage({viewport:{width:1200,height:1000}});g.on('pageerror',e=>{console.error(String(e));process.exitCode=1});await g.goto('file://'+f);await g.waitForFunction('window.ready',null,{timeout:60000});
for(const q of s){const [k,t]=q.split(':'),names=await g.evaluate(([b,k,t,y,p,z])=>still(b,k,t,y,p,z),[+b,k,+(t||0),+y,+p,+z]);if(!names.includes(k)){console.error('no move '+k+', there are: '+names.join(' '));process.exitCode=1;continue}const o=f.replace(/\\.html$/,'')+'_'+k+'_'+(t||0)+'.png';await g.evaluate(()=>{document.getElementById('bar').style.display='none'});await g.setViewportSize({width:1200,height:800});await g.evaluate(()=>show());await g.locator('#stage').screenshot({path:o});console.log(o)}await br.close()})().catch(e=>{console.error(String(e));process.exit(1)})"""
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("folders", nargs="+"); a.add_argument("--out"); a.add_argument("--title", default="It moves"); a.add_argument("--scale", type=float, default=1.0); a.add_argument("--names", default="", help="names for the buttons, with | between"); a.add_argument("--coat", help="only this coat, such as a"); a.add_argument("--weigh", action="store_true"); a.add_argument("--boss", action="store_true", help="also name the moves every boss body needs")
    a.add_argument("--still", default=""); a.add_argument("--yaw", type=float, default=35); a.add_argument("--pitch", type=float, default=12); a.add_argument("--zoom", type=float, default=.8); a.add_argument("--body", type=int, default=0); a = a.parse_args()
    for f in a.folders if not os.environ.get("QUICK") else []: print(weigh(f, a.boss)) if "@" not in f else None
    if a.weigh: return
    out = Path(a.out or Path(tempfile.gettempdir()) / "live.html").resolve(); out.write_text(page(a.folders, a.title, a.scale, a.names.split("|") if a.names else None, a.coat)); size = out.stat().st_size / 2 ** 20; print(out, f"{size:.1f} MB" + (": too big for one page (16), fewer folders" if size > 16 else ""))
    if a.still:
        js = Path(tempfile.mkdtemp()) / "shot.js"; js.write_text(SHOT); env = dict(os.environ); env.setdefault("NODE_PATH", subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
        sys.exit(subprocess.run(["node", str(js), str(out), str(a.body), str(a.yaw), str(a.pitch), str(a.zoom), *a.still.split(",")], env=env).returncode)
if __name__ == "__main__": main()
