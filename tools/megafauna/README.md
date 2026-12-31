# Megafauna: what is ready and what comes next

Seven animals of the ice age, designed by a friend of the owner. **Their bodies are in the pack, their behaviour is not.** Copied from here by `tools/looks_to_zoo.py`, they stroll and show their moves in the zoo and, since 2.56.0, in the wild, and do nothing else ([what was tested](../../.synaptic/knowledge/building/megafauna-family.md)). This page is the way in for whoever builds it.

**Read first, and only this:** the [family card](../../.synaptic/knowledge/building/megafauna-family.md) (what each animal does, wild, tamed and with the others) and [class, tier, looks](../../.synaptic/knowledge/building/mob-ranks.md). Then the sheet of the one animal you build, in [science](../../.synaptic/knowledge/science/_index.md).

![The seven and a player, at the size of the game](pictures/family.webp)

**[See them move](films.md):** 49 short drawn films. Walking, ridden, fighting, the six cycles, how they treat each other.

## Ready

| | Model | Coats | Young | Skull, prints | Animations in the files |
|---|---|---|---|---|---|
| Diprotodon, Megatherium, Thylacoleo, Whollydooleya, Palorchestes | yes | 4 and opal | to make | yes | standing only (Thylacoleo: bite and grab too) |
| Giant pangolin | 3 forms, and the ball of each | 4 and opal | yes | yes | stand, rise, close, roll |
| Giant echidna | 3 forms, 12 mixes of pieces | 4 and opal | yes | yes | stand, **walk**, rise, sink, sunk, nose out, flat on stone |

**All seven, grown, with an idle, a walk of their own, eating, sleeping and one to four moves more:** `models/<animal>/adult/`, written by `source/moves.py`. They are in the pack (`python3 tools/looks_to_zoo.py`): tap for the next move, crouch and tap for the next coat. On a phone only the Diprotodon has been reported, ten of them in the performance hall.

- In `models/<animal>/`: geometry, animations, client entity, textures (`_0_` is the usual coat, `_4_` the opal), bare skull, footprints. Pictures in `pictures/`.
- **The [films](films.md) show more than the files have.** They are drawn from the same models by `source/`, as a guide for each animation. Only the last column of the table is exported.
- **State:** checked with an independent reader of the format. Only grown animals are in the pack, not the young. The mechanics that looked risky ran on the official server with plain boxes: walking for ever, plugging a door, standing on the tail, climbing, digging. Wounds and hidden pieces were not.
- **Not tried by anybody:** rolling with a rider, how a mount feels, the camera, several on a phone.

![Seven animals, five coats each](pictures/colours.webp)

![Heads, skulls, footprints](pictures/museum.webp)

![Giant echidna: poses, young, skull, forms, coats, pieces](pictures/echidna_sheet.png)

## In this order

Each step leaves something he can play. Stop after any of them and nothing is half done.

| | Step | What it needs | Done when |
|---|---|---|---|
| 1 | **See them.** A small pack apart: seven spawn eggs, the animals stand and walk about, colours and sizes at random. Nothing else | a behaviour file each, a walk for the first five and the pangolin (the drawn one is in `source/gait.py`, where the feet stay where they step; in the game, copy the echidna's way: two poses and a cosine), a manifest | he has seen them on his phone and says which he likes |
| 2 | **Tiers on two animals he has:** mantis and kangaroo | [How to try it, small](../../.synaptic/knowledge/building/mob-ranks.md) | he taps one and reads "great" |
| 3 | **Walk in the redwood valley** | nothing: [open the file](../redwood/README.md) in a new world | he says whether it goes into the pack |
| 4 | **The giant echidna, whole.** The smallest one: no ride, one trick, all its films made | sink when frightened, bubble and spider eye, wait and prick, spines | it works in the game, end to end |
| 5 | **The giant pangolin.** First only the rolling, with a box and a rider | if rolling feels bad, it stays a safe and does not roll | he has rolled down a hill and laughed |
| 6 | **Palorchestes, Diprotodon, Megatherium, Whollydooleya, Thylacoleo** | in that order: burrows before anybody lives in them, climbing last | one at a time, played before the next |
| 7 | Gear, museum, adobe, the idiot lines | the animals first | |

**Baryonyx and Therizinosaurus, the two icons,** are designed apart and are not part of this list.

## New forms, a proposal

![Forms and coats of the three animals](pictures/forms.webp)

Drawn on the same bones, so films and rides fit. **Not exported, and nobody has said yes in this repository.** The rule: something real behind each, no fantasy, and at most one joke.

| Form | What changes | What stands behind it |
|---|---|---|
| Thylacoleo: **rock painting** | bold short stripes high on the body, a dark brush on the tail | a painting in the Kimberley read as this animal; others say thylacine |
| Thylacoleo: **drop bear** | plain woolly coat, pale chest, round ears | its nearest living relatives are koalas and wombats. The name is the joke |
| Megatherium: **bare skin** | grey folded hide, a crest of bristles | an old argument about overheating; a heat model of 2025 says fur of 3 cm |
| Megatherium: **borrowed coat** | long hair and 78 cords that swing like ropes | the shaggy giant of old drawings; real pelts like that belong to other ground sloths |
| Palorchestes: **old book** | a short trunk | how nearly everybody drew it before 2016 |

- **The Thylacoleo always keeps its tail.** The first complete one, published in 2018, is long and thick at the root.
- **The cords** are 234 bones, three each, moved only with sines, which the game can do too. If a phone complains, use a third of them. Not tried.
- Each form costs one geometry and five textures.

## His to decide

They wait in [questions for him](../../.synaptic/playgrounds/T4-questions/tasks.md), T4.14 to T4.19, each with a recommendation. **Left open on purpose, his to invent:** what the pangolin's scales and the echidna's spines make beyond caltrops and an arrow that slows, the gear of the pangolin, which of the new forms he wants, and which small pieces the other five carry (a torn ear, a short tail).

## Putting one into the pack

1. `models/<animal>/<animal>.geo.json`, `.animation.json`, textures and `.entity.json` go to their folders in `QoL_RP`, by a generator like the others (`make_beasts.py`), never by hand.
2. Models are drawn at double size. The client scale makes them right: 0.5 for the first five, **0.6 for pangolin and echidna**. The collision box is ours to write.
3. **Looks:** colour, size, form and pieces are four draws at birth, none tied to another. Colour and form pick texture and geometry, as the Deinocheirus does. Pieces: three numbers of the echidna (`echidna.properties.json`) and a controller that hides bones (`echidna.render_controllers.json`).
4. **The echidna sinks in its film, its collision box does not:** a component group makes the box low while it is down.
5. The pangolin closes with one model and rolls with another: swap at the end of `close`.

## A finished body in place of the old one

`python3 tools/megafauna/join.py <exports> <animal> ...` checks the files, cuts the empty foot of the sheet, puts body, coats and forms in `models/<animal>/adult/`, and remakes its look in the zoo and its place in the wild. The body it replaces stays in `models/<animal>/archive/first-round/`; `--back <animal>` brings it back. New moves come with `--clips`. `QoL_BP/tests/looks_test.mjs` reads the result. Not seen in the game.

**Forms:** all of one animal share its five pictures. The giant echidna has four in the zoo (usual, crest, thorns, young): crouch and tap past the last coat for the next one.

## Changing a model

`source/` draws and exports everything. A colour, a number of spines, a size: change it there and export again. Needs Python with `numpy` and `pillow`; from `source/`:

- `uv run --with pillow --with numpy python echidna_export.py needles thorns crest young controller`
- `uv run --with pillow --with numpy python pangolin_export.py armour cone polished young`
- `uv run --with pillow --with numpy python export.py thylacoleo`, and the other four by name; then `colours_export.py` for their coats

The exports go to `source/export/`. **Pictures and films** come from the same models and change nothing in the exports:

| Script | Draws |
|---|---|
| `portrait.py family`, `coats`, `museum` | the family, the coats, the skulls (run `colours.py` before `coats`) |
| `films.py walk_echidna`, `pangolin_roll`... | one animal: its walk, its fights, its rider |
| `ties.py cycle_honey`, `tie_feud`... (`-s`: a quick sheet) | the cycles and how they treat each other, with captions |
| `forms.py thylacoleo`, `formfilms.py megatherium_coat` | the new forms, still and moving |
| `smaller.py` | light copies of every film, in `source/films/page/`: copy them to `films/` |

Each runs like the ones above, some seconds a film. What they write inside `source/` stays out of the repository.

An export stops by itself if a coat changes the shape, or if a box lands where the drawing does not have it. `kit.py` is shared by all: change it and check all seven.
