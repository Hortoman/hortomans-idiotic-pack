"""Which faces does nobody ever see, or only as a speck (under .16 square units)? python3 slim.py [phase] -> models/unseen_<phase>.json, read by flesh.build. Run it again whenever the shape changes"""
import json; from moves import *; from mesh import seen; import multiprocessing as mp
VIEWS = [(y, p) for y, p in [(a, 8) for a in range(0, 360, 30)] + [(a, -28) for a in range(15, 360, 60)] + [(a, 48) for a in range(45, 360, 90)]]
def job(T): return seen(QS, [T], VIEWS)
if __name__ == "__main__":
    ph = int(sys.argv[1]) if len(sys.argv) > 1 else 1; f = HERE / "models" / f"unseen_{ph}.json"; f.exists() and f.unlink(); M = Humbaba(phase=ph); QS = M.B.quads; w = walk(M)[0]; poses = w[::18]
    if ph == 1: mm = maul(M, man())[0]; poses += [mm[i] for i in (12, 36, 46, 62, 70, 86, 113, 124)]
    B = [p.bones() for p in poses]
    with mp.get_context("fork").Pool(2) as pool: best = np.max(pool.map(job, B, 1), 0)
    drop = [int(i) for i in np.nonzero(best < 8)[0]]; f.write_text(json.dumps({"of": len(QS), "faces": drop}, separators=(",", ":"))); print("phase", ph, "faces", len(QS), "never seen", len(drop), "left", len(QS) - len(drop))
