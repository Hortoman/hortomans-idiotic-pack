"""python3 look.py hydra [names]   a picture of each sound for me: I cannot hear, so I look. Top: loudness with the marks of the game. Below: pitch over time, to 9 kHz. -> out/<score>/look.png"""
import json, sys; from pathlib import Path
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from scipy.signal import stft
sys.path.insert(0, str(Path(__file__).parent)); from make import load, OUT; import kit as k
w, only = sys.argv[1], sys.argv[2:]; J = json.loads((OUT / w / "score.json").read_text())["sounds"]; N = [n for n in J if not only or n in only]; f, A = plt.subplots(len(N), 2, figsize=(20, 2.5 * len(N)), squeeze=False)
for (a, b), n in zip(A, N):
    x = load(OUT / w / f"{n}.ogg"); t = np.arange(x.shape[1]) / k.TICK; h = 441; m = x[:, :x.shape[1] // h * h].reshape(2, -1, h); e = np.abs(m).max(2); a.fill_between(np.arange(e.shape[1]) * h / k.TICK, e[0], -e[1], lw=0); a.set_xlim(0, t[-1]); a.set_ylim(-1, 1); a.set_title(n, loc="left", fontsize=9); [(a.axvline(q, c="r", lw=.7), a.text(q, .8, s, fontsize=7)) for q, s in J[n].get("marks", [])]; a.axvline(J[n]["ticks"], c="k", lw=.7)
    q, s, Z = stft(x.mean(0), k.SR, nperseg=2048, noverlap=1024); g = (q < 9000) & (q > 25); b.pcolormesh(s * 20, q[g], 20 * np.log10(np.abs(Z[g]) + 1e-6), vmin=-95, vmax=-25, cmap="magma", rasterized=True); b.set_yscale("log")
plt.tight_layout(); plt.savefig(OUT / w / "look.png", dpi=60)
