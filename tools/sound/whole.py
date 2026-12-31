"""python3 whole.py    puts everything end to end, by the orders of the conductors, as the game would play it: out/whole/humbaba.mp3 (the recorded ritual and fight) and babel.mp3 (one walk up the tower, written in walk.mjs)."""
import json, subprocess
from functools import lru_cache
import numpy as np
from make import OUT, load
import kit as k
def lay(which, orders, ticks):
    n = int((ticks + 60) * k.TICK); y = np.zeros((2, n + k.SR * 9), np.float32); J = json.loads((OUT / which / "score.json").read_text())["sounds"]; bed = None; ev = []
    get = lru_cache(None)(lambda s: load(OUT / which / f"{s}.ogg").astype(np.float32))
    for t, o in orders:
        if "bed" in o:
            if bed: ev.append((bed[0], bed[1], t))
            bed = (o["bed"], t) if o["bed"] else None
        if "scene" in o or "over" in o: ev.append((o.get("scene") or o["over"], t, None))
        if "cut" in o: i = max(j for j, e in enumerate(ev) if e[0] == o["cut"]); ev[i] = (ev[i][0], ev[i][1], t)
    if bed: ev.append((bed[0], bed[1], ticks))
    f = 530; F = int(.3 * k.SR)          # an old loop rings out for a third of a second under the new sound, as the pages do it
    for s, a, z in ev:
        x = get(s); i = a * k.TICK; L = x.shape[1] if z is None else (z - a) * k.TICK
        if J[s].get("loop"): x = np.tile(x, (1, L // x.shape[1] + 2))[:, :L + f].copy()
        else: x = x[:, :L + f].copy()
        if J[s].get("loop"): x = np.tile(get(s), (1, L // get(s).shape[1] + 2))[:, :L + F].copy(); x[:, -F:] *= np.linspace(1, 0, F)
        elif z is not None and x.shape[1] > f: x[:, -f:] *= np.linspace(1, 0, f)
        y[:, i:i + x.shape[1]] += x[:, :y.shape[1] - i]
    e = int(4 * k.SR); y = y[:, :n]; y[:, -e:] *= np.linspace(1, 0, e) ** 1.5; return np.clip(y, -.98, .98)
def mp3(p, y, title): p.parent.mkdir(exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(k.SR), "-ac", "2", "-i", "-", "-c:a", "libmp3lame", "-b:a", "192k", "-metadata", f"title={title}", str(p)], input=y.T.astype("<f4").tobytes(), check=True); print(p.name, round(y.shape[1] / k.SR), "s", p.stat().st_size // 1024, "KB")
if __name__ == "__main__":
    F = json.loads((OUT / "humbaba/fight.json").read_text()); mp3(OUT / "whole/humbaba.mp3", lay("humbaba", F["orders"], F["ticks"]), "Humbaba, from the first gift to the last bolt")
    W = json.loads(subprocess.run(["node", "walk.mjs"], capture_output=True, check=True, text=True, cwd=OUT.parent).stdout); (OUT / "whole/walk.json").write_text(json.dumps(W)); mp3(OUT / "whole/babel.mp3", lay("babel", W["orders"], W["ticks"]), "The Tower of Babel, one walk up")
