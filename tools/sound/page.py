"""python3 page.py    lays the listening page into out/page/: page.html, conductor.js, the sounds, data.js (a recorded ritual and fight, the shape of every sound). whole.py first. Then publish that folder, privately."""
import json, shutil
from pathlib import Path
import numpy as np
from make import OUT, load
import kit as k
P = OUT / "page"; shutil.rmtree(P, ignore_errors=True); P.mkdir(); H = Path(__file__).parent; shutil.copy(H / "page.html", P / "index.html"); shutil.copy(H / "conductor.js", P / "conductor.js"); D = {"shape": {}, "sounds": {}, "score": {}}
for w in ("babel", "humbaba"):
    J = json.loads((OUT / w / "score.json").read_text()); D["score"][w] = {"when": J["when"], "sounds": {n: {"ticks": v["ticks"]} for n, v in J["sounds"].items()}}
    for n, v in J["sounds"].items():
        shutil.copy(OUT / w / f"{n}.ogg", P / f"{n}.ogg"); D["sounds"][n] = {"ticks": v["ticks"], "marks": v.get("marks", []), "loop": v.get("loop", False)}
        if w == "humbaba": x = load(OUT / w / f"{n}.ogg"); h = k.TICK * 2; m = np.abs(x[:, :x.shape[1] // h * h]).reshape(2, -1, h); D["shape"][n] = "".join("0123456789abcdefghijklmnopqrstuvwxyz"[int(min(35, q * 36))] for q in np.sqrt((m ** 2).mean(2)).max(0) * 2.3)
D["fight"] = json.loads((OUT / "humbaba" / "fight.json").read_text()); D["fight"].pop("states"); D["walk"] = json.loads((OUT / "whole/walk.json").read_text())["way"]; [shutil.copy(OUT / f"whole/{n}.mp3", P / f"{n}.mp3") for n in ("babel", "humbaba")]; (P / "data.js").write_text("export const DATA = " + json.dumps(D) + ";\n"); print(len(list(P.iterdir())), "files,", sum(f.stat().st_size for f in P.iterdir()) // 1024, "KB")
