# The Jawbone

![his gaze, circling, light, heavy up, heavy down](pictures/jawbone.jpg)

A burnt skeleton in black and white with the jaw of a donkey, from his picture (2027-01-01): [task](../../.synaptic/playgrounds/T63-jawbone/tasks.md). Its files for the pack wait on the branch `hold/jawbone`.

| File | What |
|---|---|
| `jawbone.py` | clay and paint. `head` the face alone, `body`, `moves` a sheet of poses, `write` the files of the game into `out/` |
| `jawmoves.py` | idle, walk, run, circle, light, heavy_up, heavy_down, hurt; the shine of the eyes |
| `install.py` | from `out/` into the pack, with entity and controllers. Run `tools/trim_sheets.py` after it |

Needs `numpy`, `scipy`, `pillow`, `scikit-image`, `numba`. About a minute.
