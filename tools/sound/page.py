"""python3 page.py    lays the listening page into out/page/: page.html, the sounds as the game would get them, data.js (the recorded fight and the shape of every sound). Then publish that folder, privately."""
import json, shutil, sys
from pathlib import Path
import numpy as np
from make import OUT, load
import kit as k
P = OUT / "page"; P.mkdir(exist_ok=True); shutil.copy(Path(__file__).with_name("page.html"), P / "index.html"); D = {"shape": {}, "sounds": {}}
for w in ("hydra", "mars"):
    J = json.loads((OUT / w / "score.json").read_text())
    for n, v in J["sounds"].items():
        shutil.copy(OUT / w / f"{n}.ogg", P / f"{n}.ogg"); x = load(OUT / w / f"{n}.ogg"); h = k.TICK * 2; m = np.abs(x[:, :x.shape[1] // h * h]).reshape(2, -1, h); D["shape"][n] = "".join("0123456789abcdefghijklmnopqrstuvwxyz"[int(min(35, q * 36))] for q in np.sqrt((m ** 2).mean(2)).max(0) * 1.9); D["sounds"][n] = {"ticks": v["ticks"], "marks": v.get("marks", []), "loop": v.get("loop", False)}
D["fight"] = json.loads((OUT / "hydra" / "fight.json").read_text()); (P / "data.js").write_text("const DATA = " + json.dumps(D) + ";\n"); print(sum(f.stat().st_size for f in P.iterdir()) // 1024, "KB")
