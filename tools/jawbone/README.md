# The Evil Fucking Skeleton

![four kinds, one row each](pictures/four.jpg)

One mob in four kinds, from his picture (2027-01-01): [task](../../.synaptic/playgrounds/T63-jawbone/tasks.md). Its files for the pack wait on the branch `hold/jawbone`.

| File | What |
|---|---|
| `jawbone.py` | clay and paint of the first kind, and all the bones the others borrow. `head`, `body`, `moves`, `write` |
| `cousins.py` | the other three bodies: `thighbone`, `spare_arm`, `legless`. `moves [names]`, `write [names]` |
| `jawmoves.py` | idle, walk, run, stalk, light, heavy_up, heavy_down, mock, rise, quit, leave; `scrape` keeps the weapon on the ground, `sweep` swings it; checks: `clip` (arms in the ribs), `through_him` (weapon in his own body) |
| `cousinmoves.py` | the blows of the other three, the rope of the torn arm, everything of the one without legs (`low`) |
| `install.py` | all four into the pack as one mob. Run `tools/trim_sheets.py` after it |

Needs `numpy`, `scipy`, `pillow`, `scikit-image`, `numba`. About four minutes for all.
