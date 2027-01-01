"""Puts Ares into the pack from models/game. Run again after the exporter; never edit what it writes. Example: tools/humbaba/living/install.py"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "boss")); from pack_boss import pack_boss
if __name__ == "__main__": pack_boss(dict(name="ares", src=HERE / "models/game", by="tools/ares/install.py", scale=1.5, dark=(), bodies={"1": "phase1"}, names={"1": "Ares"}, health={"1": 500}, box={"1": (1.6, 4.0)}))
