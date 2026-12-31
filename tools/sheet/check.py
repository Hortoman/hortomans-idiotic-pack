"""Does the page put every corner where the other reader of the pack (tools/ik/live.py) puts it? Two programs written apart, all mobs, several moments of every move.
    python3 tools/sheet/check.py [end of a name ...]        needs numpy and node. Says nothing about the game itself."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / "ik")]
import sheet, live
MATHS = (HERE / "page.html").read_text(encoding="utf-8").split('"use strict";', 1)[1].split("/*END*/")[0]
RUN = MATHS + """const O=[];for(const[M,J]of JSON.parse(require('fs').readFileSync(0,'utf8')))O.push(J.map(([c,t])=>{const B=pose(M,M.clips[c],t);return faces(M).map(f=>[f.b,f.i,f.P.map(p=>add(app(B[f.b].R,p),B[f.b].t))])}));console.log(JSON.stringify(O))"""
def theirs(d, g, clips, c, t):
    a = clips.get(c, {}); ch = {k.lower(): v for k, v in a.get("bones", {}).items()}; B = {b["name"].lower(): b for b in g["bones"]}; W, o = {}, {}
    def bone(n):
        if n not in W:
            b, q = B[n], ch.get(n, {}); p = np.array(b.get("pivot", (0, 0, 0)), float); R = live.turn(live.value(q.get("rotation"), t, (0, 0, 0)) + np.array(b.get("rotation", (0, 0, 0)), float)) * live.value(q.get("scale"), t, (1, 1, 1)); x = p + live.value(q.get("position"), t, (0, 0, 0)) - R @ p
            if b.get("parent"): P, y = bone(b["parent"].lower()); R, x = P @ R, P @ x + y
            W[n] = R, x
        return W[n]
    for j, b in enumerate(g["bones"]):
        R, x = bone(b["name"].lower())
        for i, q in enumerate(b.get("cubes", [])): o[j, i] = (live.corners(q, b) @ R.T + x) * (-1, 1, 1)
    return o
def main():
    P = sheet.pack(); far, seen, moments, jobs = [], 0, 0, []
    for i, ent in P["ent"].items():
        if sys.argv[1:] and not any(i.endswith(n) for n in sys.argv[1:]): continue
        try: d, _, _, g = sheet.page(i, light=True)
        except sheet.No: continue
        clips = {"M." + k: P["clip"][v] for k, v in ent.get("animations", {}).items() if v in P["clip"]}
        steps = lambda a: any(isinstance(k, dict) and "pre" in k for b in a.get("bones", {}).values() for c in b.values() if isinstance(c, dict) for k in c.values()); J = [(c, d["clips"][c]["len"] * f) for c in d["clips"] if c in clips and not steps(clips[c]) for f in (0, .31, .74)][:24]
        if J: jobs.append((i, d, g, clips, J))
    for at in range(0, len(jobs), 12):
        part = jobs[at:at + 12]; out = json.loads(subprocess.run(["node", "-e", RUN], input=json.dumps([(d, J) for _, d, _, _, J in part]), capture_output=True, text=True, check=True).stdout)
        for (i, d, g, clips, J), O in zip(part, out):
            worst = 0
            for (c, t), F in zip(J, O):
                T = theirs(d, g, clips, c, t); moments += 1
                for j, k, f in F: worst = max(worst, np.linalg.norm(T[j, k][:, None] - np.array(f)[None], axis=2).min(0).max())
            seen += 1
            if worst > .01: far.append(f"{i}: {worst:.3f}")
    print(f"{seen} mobs, {moments} moments; {len(far)} with a corner over 0.01 units away", *far, sep="\n  "); sys.exit(bool(far))
main()
