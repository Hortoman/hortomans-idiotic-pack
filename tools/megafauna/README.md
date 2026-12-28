# Megafauna: what is ready and what comes next

Seven animals of the ice age, designed by a friend of the owner. **Nothing here is loaded by the game**: no script, no entity, no release touches it. This page is the way in for whoever builds it.

**Read first, and only this:** the [family card](../../.synaptic/knowledge/building/megafauna-family.md) (what each animal does, wild, tamed and with the others) and [class, tier, looks](../../.synaptic/knowledge/building/mob-ranks.md). Then the sheet of the one animal you build, in [science](../../.synaptic/knowledge/science/_index.md).

![The first five and a player](pictures/v2_lineup.png)

## Ready

| | Model | Coats | Young | Skull, prints | Films |
|---|---|---|---|---|---|
| Diprotodon, Megatherium, Thylacoleo, Whollydooleya, Palorchestes | yes | 4 and opal | to make | yes | standing only (Thylacoleo: bite and grab too) |
| Giant pangolin | 3 forms, and the ball of each | 4 and opal | yes | yes | stand, rise, close, roll |
| Giant echidna | 3 forms, 12 mixes of pieces | 4 and opal | yes | yes | stand, **walk**, rise, sink, sunk, nose out, flat on stone |

- In `models/<animal>/`: geometry, animations, client entity, textures (`_0_` is the usual coat, `_4_` the opal), bare skull, footprints. Pictures in `pictures/`.
- **State:** checked with an independent reader of the format. **None has been opened in the game.** The mechanics that looked risky ran on the official server with plain boxes: walking for ever, plugging a door, standing on the tail, climbing, digging. Wounds and hidden pieces were not.
- **Not tried by anybody:** rolling with a rider, how a mount feels, the camera, several on a phone.

![Giant echidna: poses, young, skull, forms, coats, pieces](pictures/echidna_sheet.png)

## In this order

Each step leaves something he can play. Stop after any of them and nothing is half done.

| | Step | What it needs | Done when |
|---|---|---|---|
| 1 | **See them.** A small pack apart: seven spawn eggs, the animals stand and walk about, colours and sizes at random. Nothing else | a behaviour file each, a walk for five of them (copy the echidna's way: two poses and a cosine), a manifest | he has seen them on his phone and says which he likes |
| 2 | **Tiers on two animals he has:** mantis and kangaroo | [How to try it, small](../../.synaptic/knowledge/building/mob-ranks.md) | he taps one and reads "great" |
| 3 | **Walk in the redwood valley** | nothing: [open the file](../redwood/README.md) in a new world | he says whether it goes into the pack |
| 4 | **The giant echidna, whole.** The smallest one: no ride, one trick, all its films made | sink when frightened, bubble and spider eye, wait and prick, spines | it works in the game, end to end |
| 5 | **The giant pangolin.** First only the rolling, with a box and a rider | if rolling feels bad, it stays a safe and does not roll | he has rolled down a hill and laughed |
| 6 | **Palorchestes, Diprotodon, Megatherium, Whollydooleya, Thylacoleo** | in that order: burrows before anybody lives in them, climbing last | one at a time, played before the next |
| 7 | Gear, museum, adobe, the idiot lines | the animals first | |

**Baryonyx and Therizinosaurus, the two icons,** are designed apart and are not part of this list.

## His to decide

They wait in [questions for him](../../.synaptic/playgrounds/T4-questions/tasks.md), T4.14 to T4.18, each with a recommendation. **Left open on purpose, his to invent:** what the pangolin's scales and the echidna's spines make beyond caltrops and an arrow that slows, the gear of the pangolin, and which small pieces the other five carry (a torn ear, a short tail).

## Putting one into the pack

1. `models/<animal>/<animal>.geo.json`, `.animation.json`, textures and `.entity.json` go to their folders in `QoL_RP`, by a generator like the others (`make_beasts.py`), never by hand.
2. Models are drawn at double size. The client scale makes them right: 0.5 for the first five, **0.6 for pangolin and echidna**. The collision box is ours to write.
3. **Looks:** colour, size, form and pieces are four draws at birth, none tied to another. Colour and form pick texture and geometry, as the Deinocheirus does. Pieces: three numbers of the echidna (`echidna.properties.json`) and a controller that hides bones (`echidna.render_controllers.json`).
4. **The echidna sinks in its film, its collision box does not:** a component group makes the box low while it is down.
5. The pangolin closes with one model and rolls with another: swap at the end of `close`.

## Changing a model

`source/` draws and exports everything. A colour, a number of spines, a size: change it there and export again. Needs Python with `numpy` and `pillow`; from `source/`:

- `uv run --with pillow --with numpy python echidna_export.py needles thorns crest young controller`
- `uv run --with pillow --with numpy python pangolin_export.py armour cone polished young`
- `uv run --with pillow --with numpy python export.py thylacoleo`, and the other four by name; then `colours_export.py` for their coats

It writes to `source/export/`. It stops by itself if a coat changes the shape, or if a box lands where the drawing does not have it. `kit.py` is shared by all: change it and check all seven.
