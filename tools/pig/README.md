# The pig

![A ginger, B woolly, C old boar: face, in the arms, from behind](pictures/options.jpg)

Three versions of one face, from his picture of a ginger pig held like a baby (2027-01-01). **Proposal, not in the pack:** [task](../../.synaptic/playgrounds/T62-pig/tasks.md).

| File | What |
|---|---|
| `pig.py` | the clay, the paint, the hair. `python3 pig.py head A` the face alone, `body`, `write` the files of the game |
| `pigmoves.py` | idle, walk, run, root, hug, oink, attack |
| `out/<name>/` | model, sheet and moves of each, as the game reads them: `python3 tools/ik/live.py tools/pig/out/pig_ginger` |

Needs `numpy`, `scipy`, `pillow`, `scikit-image`. The three take a minute.
