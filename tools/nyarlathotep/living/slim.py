"""Which faces does nobody ever see, in any move, from any side? python3 slim.py [1|2|3] -> models/unseen_<phase>.json, read by king.py. Run again whenever the shape or a move changes; then game.py"""
import json, multiprocessing as mp
from moves import *
from mesh import seen
VIEWS = [(a, 8) for a in range(0, 360, 36)] + [(a, -28) for a in range(15, 360, 72)] + [(a, 45) for a in range(45, 360, 90)]
def job(T): return seen(QS, [T], VIEWS, *CAM)
if __name__ == "__main__":
    ph = sys.argv[1] if len(sys.argv) > 1 else '1'; ph = int(ph) if ph.isdigit() else ph; f = HERE / "models" / f"unseen_{ph}.json"; f.parent.mkdir(exist_ok=True); f.exists() and f.unlink(); M = body_of(ph); QS = M.B.quads; B = []; CAM = (4.6, 640) if ph not in (3, 4, 'grown', 'strung3') else (3.6, 860) if ph in (3, 'strung3') else (2.6, 900)
    for name, g in moves_of(ph).items(): P = g(M)[0]; k = 1 if name in ("idle", "pant", "rake", "late") else 2; B += [P[int(len(P) * (i + .5) / k)].bones() for i in range(k)]
    B += [moves_of(ph)[k](M)[0][0 if k == 'birth' else -1].bones() for k in ('birth', 'death') if k in moves_of(ph)]          # and how each phase begins and ends
    with mp.get_context("fork").Pool(2) as pool: best = np.max(pool.map(job, B, 1), 0)
    drop = [int(i) for i in np.nonzero(best < np.array([3 if q.bone in ("skull", "jaw") or q.bone[0] in "ft" and len(q.bone) == 4 else 18 if ph not in (4, 'grown') else 8 for q in QS]))[0]]; f.write_text(json.dumps({"of": len(QS), "faces": drop}, separators=(",", ":"))); print("phase", ph, "faces", len(QS), "never seen", len(drop), "left", len(QS) - len(drop))
