"""2.24.0 ROTATION CONVENTION. In the game (and Blockbench) a bone rotation about Y and Z turns the OPPOSITE way to what the previews did before 2.24.0 (X was right;
checked against vanilla facts: positive head X looks down, positive head Y turns to the mob's right (-x), positive right-arm Z moves it away from the body).
kangaroo_preview.Rm now follows the game. to_game() converts animations or rest rotations written for the old previews, so they look the same and are right in game."""
def flip(v): return [v[0], -v[1], -v[2]]
def to_game(anims):
    for a in anims.values():
        for tr in a["bones"].values():
            r = tr.get("rotation")
            if isinstance(r, dict): tr["rotation"] = {t: flip(v) for t, v in r.items()}
            elif r is not None: tr["rotation"] = flip(r)
    return anims
