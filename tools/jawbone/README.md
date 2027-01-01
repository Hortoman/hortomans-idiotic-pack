# The Evil Fucking Skeleton

![four kinds, one row each](pictures/four.jpg)
![the head on legs when it is caught, and the pair](pictures/extras.jpg)

One mob in five kinds, from his picture (2027-01-01): [task](../../.synaptic/playgrounds/T63-jawbone/tasks.md). Its files for the pack wait on the branch `hold/jawbone`.

| File | What |
|---|---|
| `jawbone.py` | clay and paint of the first kind, and all the bones the others borrow. `head`, `body`, `moves`, `write` |
| `cousins.py` | the other three bodies: `thighbone`, `spare_arm`, `legless`. `moves [names]`, `write [names]` |
| `jawmoves.py` | idle, walk, run, stalk, light, heavy_up, heavy_down, mock, rise, quit, leave; `scrape` keeps the weapon on the ground, `sweep` swings it; checks: `clip` (arms in the ribs), `through_him` (weapon in his own body) |
| `cousinmoves.py` | the blows of the other three, the rope of the torn arm, everything of the one without legs (`low`) |
| `extras.py` | the pile and how it puts itself together, the rider of a pair, the fifth kind (a head on legs, with the eyes that pop out) |
| `ribs.py` | the throw, the tearing out, everything done with ribs in the fists |
| `mocks.py` | the dance, the moon, the fall of the Spare Arm |
| `marrow.py` | the burnt ones: paint, the small prisoner, the blowpipe, the ashes. `install.py marrow` puts them in |
| `gang.py` | eighteen scenes for one to four of them; `write` before `install.py` |
| `theatre.py` | all scenes as one model for the live page |
| `page/` | the introduction page: `index.html`, `bones.js` (plays models and clips on a web page), `export.py REPOSITORY FOLDER` makes the data for it |
| `plates.py` | the finished bodies baked onto few plates: after `write`, before `install.py` |
| `seams.py` | jumps between clips and sliding feet, measured in the files of the game |
| `install.py` | all five into the pack as one mob. Run `plates.py` before and `tools/trim_sheets.py` after it |

Needs `numpy`, `scipy`, `pillow`, `scikit-image`, `numba`. About four minutes for all.
