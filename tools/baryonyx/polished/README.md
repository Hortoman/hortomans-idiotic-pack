# Baryonyx, your concept, polished

![Moments of every move, drawn from the files in `models/`](pictures/moves.png)

**State: finished as a drawing and exported with bones and moves. Never opened in the game or in Blockbench: every check was made by reading the files back.** It stands in the zoo, twice this size, as [a harmless look](../README.md). It starts from your drawing in [`../concept`](../concept): coiled S neck, folded arms, cold stare, and all control lost when its young are touched. Use it whole, take pieces, or build your own on it. [All the moves, 29 s](pictures/moves.mp4). The animal without the licence: [the fossil version](../fossil/README.md).

## What is here

| | |
|---|---|
| `models/` | geometry, 10 animations, client entity, three coats: blue (yours), river, mud |
| `source/` | the code that draws it and writes `models/` again, in half a minute |

462 boxes in 70 bones, 429 seen at once; the heaviest mob in the pack has 425. Texture 1024x1024, material `entity_alphatest`, scale 0.5.

**Animations:** `idle`, `walk`, `run`, `swim` (loops) · `strike`, `scream` (once) · `run_bite`, `run_feint`, `run_gulp`, `run_snaps` (once, over whole strides: play one in place of `run`, then go back to it). `scream` ends on the first picture of `run`.

## Three things to know before touching it

1. **Eyes and open mouth are spare pieces that change places.** Bones `eyes_*` (wide, needle, veil, shut, blank...) and `mouth_shut_*` / `mouth_open_*` lie on top of each other, and every animation shows one and shrinks the rest to 0. With no animation playing you see them all at once. A new animation must do the same.
2. **To look at the player it must show the side of its head.** The eyes are at the sides, as in the skull; if the snout points at you, they hide.
3. **The head leads.** It darts to a new look, holds it, and the neck follows from the chest up.

**The legs** bend only as hinges and are driven by the thigh; the toes open when they land, bend as the heel rises and close in the air. Measured against hens and guineafowl. They come from [`legs.py`](../../megafauna/source/legs.py), made for any animal that walks on its toes: bring its measures, take the stride and the bones.

**The hands** at rest and in the strike have the palms facing each other, as hunting dinosaurs had: they could not turn them down. The great claw still hangs in full view. In the scream and in the run on its knuckles they do what your concept asks for.

## Change it

`uv run --with pillow --with numpy --with scipy python source/bedrock.py` writes the models. Add `check` to measure them, `sheet out.png` or `film out.mp4` to see them.

- `source/baryonyx.py`: shape, paint, coats, eyes, teeth. The hands: `hand_()`.
- `source/baryonyx_moves.py`: the moves. `source/cadence.py`: how head and neck follow the step.
- `../../megafauna/source/legs.py`: how a hind leg bends, steps and is built. Lengths and stride of this one: `HEAVY` there, `WALK` and `RUN` in `baryonyx_moves.py`.
- `source/bedrock.py`: bones and export. Every bone is a group of box numbers: if you add or take away boxes, correct the numbers in `skeleton()`.
- The fossil version imports these files: after a change here, run its `check` too.

**Made up here:** upright pupil and scaly lids (borrowed from crocodiles), running on its knuckles, the swimming tail, every colour. What is known of the real animal: [sheet](../../../.synaptic/knowledge/science/baryonyx.md).
