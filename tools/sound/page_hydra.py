"""python3 page_hydra.py    the whole fight of the pale hydra as one track, and its listening page, into out/page_hydra/. First: make.py hydra, fight_hydra.mjs 7 late. Then publish that folder, privately (the address stands in T58)."""
import json, shutil, subprocess
from pathlib import Path
import numpy as np
from make import OUT, load
from whole import lay, mp3
import kit as k
H = Path(__file__).parent; P = OUT / "page_hydra"; shutil.rmtree(P, ignore_errors=True); P.mkdir(parents=True); F = json.loads((OUT / "hydra/fight.json").read_text()); J = json.loads((OUT / "hydra/score.json").read_text())
y = lay("hydra", F["orders"], F["ticks"]); mp3(P / "fight.mp3", y, "The pale hydra, from the shaft to the puddle")
n = 640; w = y.shape[1] // n; rms = np.sqrt((y[:, :w * n].reshape(2, n, w) ** 2).mean(2)); rms = np.round(rms / rms.max(), 3)
for s, v in J["sounds"].items(): x = load(OUT / "hydra" / f"{s}.ogg"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(k.SR), "-ac", "2", "-i", "-", "-c:a", "libmp3lame", "-b:a", "160k", str(P / f"{s}.mp3")], input=x.T.astype("<f4").tobytes(), check=True)
shutil.copy(H / "page_hydra.html", P / "index.html"); [subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / f"../hydra/pictures/{a}.jpg"), "-vf", c, "-q:v", "4", str(P / f"{b}.jpg")], check=True) for a, b, c in (("final_1", "hydra", "crop=640:820:280:40"),)]
chapters = [[t, o.get("scene") or o["bed"]] for t, o in F["orders"] if o.get("scene") or o.get("bed")]
(P / "data.js").write_text("window.DATA = " + json.dumps({"seconds": round(y.shape[1] / k.SR, 1), "left": rms[0].tolist(), "right": rms[1].tolist(), "chapters": chapters, "ticks": {s: v["ticks"] for s, v in J["sounds"].items()}}) + ";\n"); print(len(list(P.iterdir())), "files,", sum(f.stat().st_size for f in P.iterdir()) // 1024, "KB")
