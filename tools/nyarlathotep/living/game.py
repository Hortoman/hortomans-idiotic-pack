"""Into the files of the game, and read back: python3 game.py [1|2|3] -> models/game/phase<n>. Prints how far a corner in the files is from the drawing (units). The worm: leech.py game"""
import json
from moves import *
import bedrock
if __name__ == "__main__":
    ph = sys.argv[1] if len(sys.argv) > 1 else '1'; ph = int(ph) if ph.isdigit() else ph; M = body_of(ph); D = HERE / "models" / "game" / (f"phase{ph}" if isinstance(ph, int) else ph); N_ = "nyarlathotep_" + D.name; mv = {}; info = {}
    for k, f in ({} if str(ph).startswith('strung') else moves_of(ph)).items(): P, x = f(M); mv[k] = (P, len(P) / 30 if x["loop"] else (len(P) - 1) / 30, x["loop"]); info[k] = {a: (np.round(b, 2).tolist() if isinstance(b, np.ndarray) else b) for a, b in x.items()}
    size = bedrock.write(D, N_, M.S, M.B, mv); (D / f"{N_}.moves.json").write_text(json.dumps(info, separators=(",", ":"))); print("phase", ph, "faces", len(M.B.quads), "bones", len(M.S.b), "sheet", size); print("furthest corner", bedrock.check(D, N_, M.S, M.B, mv))
