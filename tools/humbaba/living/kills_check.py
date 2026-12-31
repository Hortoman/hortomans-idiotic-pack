"""Where the caught player and his head are, in every kill, from the game's own files: nothing under the floor, everything on it at the end. python3 kills_check.py (after kills_page.py /tmp/kall phase1 phase4a:phase4x ...)"""
import glob, importlib.util, json, sys
from pathlib import Path
import numpy as np
root = sys.argv[1] if len(sys.argv) > 1 else "/tmp/kall"; sys.argv = ["x"]; sp = importlib.util.spec_from_file_location("L", Path(__file__).resolve().parents[2] / "ik/live.py"); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L); bad = 0
for d in sorted(glob.glob(root + "/*")):
    G = json.load(open(glob.glob(d + "/*.geo.json")[0]))["minecraft:geometry"][0]; B = {b["name"].lower(): b for b in G["bones"] if b["name"].startswith("pl_")}
    for k, a in json.load(open(glob.glob(d + "/*.animation.json")[0]))["animations"].items():
        m = k.split(".")[-1]
        if m == "idle": continue
        ch = {x.lower(): v for x, v in a["bones"].items()}; res = []
        for t in np.linspace(0, a["animation_length"], 60):
            W, low = {}, {"h": 99, "b": 99}
            for n, b in B.items():
                c = ch.get(n, {}); p = np.array(b["pivot"], float); R = L.turn(L.value(c.get("rotation"), t, (0, 0, 0))) * L.value(c.get("scale"), t, (1, 1, 1)); x = p + L.value(c.get("position"), t, (0, 0, 0)) - R @ p
                if b.get("parent"): Rp, tp = W[b["parent"].lower()]; R, x = Rp @ R, Rp @ x + tp
                W[n] = (R, x); w = "h" if n == "pl_head" else "b"
                for q in b.get("cubes", []): low[w] = min(low[w], (L.corners(q, b) @ R.T + x)[:, 1].min() * 1.55 / 16)
            res.append((low["b"], low["h"]))
        r = np.array(res); end = m.split("_")[-1] in ("slice", "carrot", "bite", "maw", "head", "shake", "slam", "bites", "held"); wrong = r.min() < -.3 or end and r[-1].max() > .6; bad += wrong; print(("BAD " if wrong else "ok  ") + f"{Path(d).name} {m}: end body {r[-1][0]:.2f} head {r[-1][1]:.2f}, lowest {r[:, 0].min():.2f} {r[:, 1].min():.2f}") if wrong or "-v" in sys.argv else None
print("kills:", "all on the floor, none in it" if not bad else f"{bad} wrong"); sys.exit(bad > 0)
