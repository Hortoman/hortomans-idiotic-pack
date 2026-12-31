"""Puts Humbaba into the pack from models/game. The work is done by tools/boss/pack_boss.py; here stands only what is his.
python3 install.py            Run it again after game.py. Never edit what it writes by hand"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / "boss")); from pack_boss import pack_boss
import os; SRC = HERE / "models" / os.environ.get("GAME", "game"); CODES = ["".join("abcd"[i] for i in range(4) if m >> i & 1) for m in range(1, 16)]          # phase 4 without some of its limbs: a right arm, b left arm, c right leg, d left leg
def low(c): legs = 2 - ("c" in c) - ("d" in c); return (1.9, {2: 4.2, 1: 3.4, 0: 2.4}[legs] - .3 * (("a" in c) + ("b" in c)))
def after(out): r = json.loads((SRC / "remains/humbaba_remains.moves.json").read_text())["idle"]; out["remains"]["hilt"], out["remains"]["eye"] = r["hilt_at"], r["eye_at"]
BOSS = dict(name="humbaba", src=SRC, by="tools/humbaba/living/install.py", scale=1.55, after=after, dark=("4", *(f"4{c}" for c in CODES)),
    bodies={"0": "phase0", "1": "phase1", "2": "phase2", "3": "phase3", "4": "phase4", **{f"4{c}": f"phase4{c}" for c in CODES}, "dying": "dying", "erased": "erased", "remains": "remains", "skin": "skin", "torn": "torn"},
    names={"0": "Hung Bones", "1": "Humbaba, the Starved", "2": "Humbaba, the Flayed", "3": "Humbaba, the Held", "4": "Humbaba", **{f"4{c}": "Humbaba" for c in CODES}, "dying": "Humbaba", "erased": "Humbaba", "remains": "What is left of Humbaba", "skin": "Skin of Humbaba", "torn": "A piece of Humbaba"},
    health={"1": 600, "2": 520, "3": 520, "4": 800, **{f"4{c}": 800 for c in CODES}}, wears={f"4{c}": "phase4x" for c in CODES}, box={"0": (1.2, 6.0), "1": (1.7, 4.6), "2": (1.6, 4.4), "3": (1.6, 4.4), "4": (1.8, 5.2), **{f"4{c}": low(c) for c in CODES}})          # first guesses: he said health and damage come later
if __name__ == "__main__": pack_boss(BOSS)
