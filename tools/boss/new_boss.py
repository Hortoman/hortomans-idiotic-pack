#!/usr/bin/env python3
"""Begins a boss: python3 tools/boss/new_boss.py <name> T<number> "what he said"
Writes the page of questions and stations (playgrounds/T<n>-<name>/fight.md), the script from template_boss.js and its packing list. Touches nothing that is there already; wiring it into main.js, radio.js and menu.js comes at station 6."""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
PAGE = """# {N}, the fight

**The plan and the state of this fight.** How a boss is made: [pipeline](../../knowledge/building/boss-pipeline.md). Why it is made so: [combat system](../../knowledge/building/boss-fights.md).

## His words

"{W}"

## To ask him, all at once (station 1)

1. Where does he stand, and what wakes him?
2. How many bodies, and one word for how each **feels**? What must be seen when one becomes the next?
3. The one thing nobody forgets about him: in his outline, and in a move.
4. What may not be missing in the fight, what is forbidden?
5. You die or leave: what then? Once or again?
6. Songs, one for each body? (Files from him; never into the repository.)
7. How does he end, what is left lying there, what is it for?
8. Publish when done, or hold back?

## Stations

{S}
"""
STATIONS = ["Ask him", "Bodies", "Moves", "Export and pack", "Reach", "Script", "Fairness", "Report card", "Look at a fight", "Senses", "Edges", "Changes and the end", "Cheats and court", "Release, on his word"]
def main():
    if len(sys.argv) < 3 or not re.fullmatch(r"[a-z]+", sys.argv[1]) or not re.fullmatch(r"T\d+", sys.argv[2]): sys.exit(__doc__)
    n, t, words = sys.argv[1], sys.argv[2], " ".join(sys.argv[3:]) or "..."; N = n.capitalize()
    t_js = (R / "tools/boss/template_boss.js").read_text().replace("initNAME", "init" + N).replace("NAME", n).replace("T-number", t).replace("T<n>-<name>", f"{t}-{n}").replace("<name>", n)
    files = {R / f".synaptic/playgrounds/{t}-{n}/fight.md": PAGE.format(N=N, W=words, S="\n".join(f"- [ ] {i + 1}. {s}" for i, s in enumerate(STATIONS))), R / f"tools/{n}/{n}.js": t_js,
        R / f"tools/{n}/install.py": f'''"""Puts {N} into the pack from models/game. Run again after the exporter; never edit what it writes. Example: tools/humbaba/living/install.py"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "boss")); from pack_boss import pack_boss
if __name__ == "__main__": pack_boss(dict(name="{n}", src=HERE / "models/game", by="tools/{n}/install.py", scale=1.5, dark=(), bodies={{"1": "phase1"}}, names={{"1": "{N}"}}, health={{"1": 500}}, box={{"1": (1.6, 4.0)}}))
'''}
    for p, s in files.items():
        if p.exists(): print("there already:", p.relative_to(R)); continue
        p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s); print("made", p.relative_to(R))
    print(f"The script waits in tools/{n}/ until its data are there (station 6: move it to QoL_BP/scripts/).")
if __name__ == "__main__": main()
