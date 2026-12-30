"""Which faces does nobody ever see, in any move, from any side? python3 slim.py -> models/unseen_1.json, read by king.py. Run again whenever the shape or a move changes; then game.py"""
import json, multiprocessing as mp
from moves import *
from mesh import seen
VIEWS = [(a, 8) for a in range(0, 360, 30)] + [(a, -28) for a in range(15, 360, 60)] + [(a, 45) for a in range(45, 360, 90)]
def job(T): return seen(QS, [T], VIEWS, 5.0, 620)
if __name__ == "__main__":
    f = HERE / "models" / "unseen_1.json"; f.parent.mkdir(exist_ok=True); f.exists() and f.unlink(); M = King(); QS = M.B.quads; B = []
    for name, k in dict(idle=1, walk=3, rake=3, mace=4, flail=5, crown=4, pant=1).items(): P = MOVES[name](M)[0]; B += [P[int(len(P) * (i + .5) / k)].bones() for i in range(k)]
    with mp.get_context("fork").Pool(2) as pool: best = np.max(pool.map(job, B, 1), 0)
    drop = [int(i) for i in np.nonzero(best < np.array([3 if q.bone in ("skull", "jaw") or q.bone[0] in "ft" and len(q.bone) == 4 else 20 for q in QS]))[0]]; f.write_text(json.dumps({"of": len(QS), "faces": drop}, separators=(",", ":"))); print("faces", len(QS), "never seen", len(drop), "left", len(QS) - len(drop))
