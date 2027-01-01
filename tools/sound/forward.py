"""python3 forward.py SOUND_OR_SONG...    how near a mix stands: loudness by band (dB under the whole), and how many clear strikes a second there are between 1.5 and 6 kHz. Under 2 a second a loud loop is still a blanket (the hydra, 2027-01-01); Rebirth has 3.6 to 6.8."""
import sys; from pathlib import Path
import numpy as np, kit as k
from make import load
BANDS = [(40, 90), (90, 200), (200, 450), (450, 1000), (1000, 2200), (2200, 4500), (4500, 9000)]
def row(name, x):
    m = x.mean(0); r = np.sqrt((x ** 2).mean()); b = [20 * np.log10(np.sqrt((k.bp(m, a, z, 2) ** 2).mean()) / r) for a, z in BANDS]; h = k.bp(m, 1500, 6000, 2); n = 441; e = 20 * np.log10(np.sqrt((h[:len(h) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-5); d = e[2:] - e[:-2]; on = (d > 4) & (d >= np.roll(d, 1)) & (d >= np.roll(d, -1))
    print(f"{name:26}", " ".join(f"{v:6.1f}" for v in b), f"| strikes a second {on.sum() / (len(m) / k.SR):4.1f}, size {np.percentile(d, 97):4.1f} dB")
if __name__ == "__main__": print(" " * 26, " ".join(f"{a:>6}" for a, _ in BANDS)); [row(Path(f).stem[-26:], load(f)) for f in sys.argv[1:]]
