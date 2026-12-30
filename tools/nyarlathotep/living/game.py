"""Into the files of the game, and read back: python3 game.py -> models/game/phase1. Prints how far a corner in the files is from the drawing (units), and draws nothing"""
import json
from moves import *
import bedrock
if __name__ == "__main__":
    M = King(); D = HERE / "models" / "game" / "phase1"; mv = {}; info = {}
    for k, f in MOVES.items(): P, x = f(M); mv[k] = (P, len(P) / 30 if x["loop"] else (len(P) - 1) / 30, x["loop"]); info[k] = {a: (np.round(b, 2).tolist() if isinstance(b, np.ndarray) else b) for a, b in x.items()}
    size = bedrock.write(D, "nyarlathotep_phase1", M.S, M.B, mv); (D / "nyarlathotep_phase1.moves.json").write_text(json.dumps(info, separators=(",", ":"))); print("faces", len(M.B.quads), "bones", len(M.S.b), "sheet", size); print("furthest corner", bedrock.check(D, "nyarlathotep_phase1", M.S, M.B, mv))
