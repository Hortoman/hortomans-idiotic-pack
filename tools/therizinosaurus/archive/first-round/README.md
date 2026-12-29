# Therizinosaurus, first round (archive)

**Replaced on 2026-12-29 by the [four current looks](../../README.md).** Kept whole, with its source. `canon` here is the fossil one. The text below is as it was; its paths are from this folder.

- Back in the zoo: `python3 tools/looks_to_zoo.py therizinosaurus_female therizinosaurus_young`. The other five need `home="therizinosaurus/archive/first-round/models"` in that file.
- Draw it again, from `source/`: `PYTHONPATH=../../../../megafauna/source uv run --with pillow --with numpy python bedrock.py`. Checked: it writes the same files.

![Five shapes, the threat, female and young](pictures/therizinosaurus.webp)

**State: drawn and exported. A real Bedrock server loads it and spawns it; nobody has seen it in the game yet, nor on a phone.** From the designer of the megafauna, pair to the new [Baryonyx](../../../baryonyx/README.md). It is a look with its moves: use it, take pieces or leave it. What the animal does is for the owner to decide ([P28](../../../../.synaptic/proposals/INDEX.md)).

## See it in the game first

`python3 tools/looks_to_zoo.py`, then a [release](../../../../.synaptic/knowledge/building/release-steps.md). Every new shape of both kings gets a glass box in his zoo and a spawn egg in its chests, beside today's animals, which do not change. Hand on it: next move. Crouch and hand: next coat. They hurt nobody. `--out` takes them all away.

Good to say to him: the Baryonyx is longer than its box and sticks out, as today's does. With the eggs they can also be put in the yard, or in a new creative world made only to watch them.

## What is here

| Shape | Coats | Boxes, bones |
|---|---|---|
| `crane`: red crown, fans on the arms | **crane**, umber, moss, night, ivory | 440, 79 |
| `cassowary`: helmet, blue neck | **night** | 424, 76 |
| `pheasant`: long tail, cape | **moss** | 438, 77 |
| `hornbill`: great bill, black | **ink** | 442, 76 |
| `canon`: as close to the fossils as one can be, but for its size | **earth** | 410, 59 |
| `female`, `young` | **crane** | 440, 79 · 374, 71 |

All sheets 512x512. The heaviest mob of the pack has 425 boxes, today's Therizinosaurus 91.

- `models/<shape>/`: geometry, textures, animations, client entity, skull.
- `source/therizinosaurus.py`: model, coats, moves. `source/bedrock.py` writes `models/` again. Both run with `uv run --with pillow --with numpy python <file>`.

**Animations:** `idle`, `walk`, `warn` (rears, opens the arms), `attack`, `snub` (looks away, offended), `soft` (gentle with someone it trusts), `comb` (combs a tree with its claws), `wind` (winds a ball between them, loop). The young: `idle`, `walk`, `copy` (imitates its elders).

## Before it replaces today's

1. **Look only.** `qol:therizinosaurus` stays as id, with health, damage, behaviour and **his three approved colours**, which these coats are not: paint them on the shape he picks. Change the generator, not the files it writes.
2. **Size:** client scale 0.5. The young is drawn as large as the adult: scale it down.
3. **Holes in the texture** (feathers) need the material `entity_alphatest`.
4. **Hit box.** With today's 1.9 x 3.8 about a quarter of the body is outside; with 2.6 x 4.4 a tenth. Measured on the drawing.
5. **Walk:** one turn of it covers 1.81 blocks. Tie it to the ground covered, as `looks_to_zoo.py` does, or the feet slide.
6. **Not in the model:** the tree, the fibre, the ball.
7. **Too heavy for a phone?** `canon` first: no fans, no crown.

## An idea that comes with it

An old oak with hanging fibre. It combs the fibre down, winds it between its claws and drops a ball: rope, nets, saddles. Without the animal, shears give a little. `comb` and `wind` are drawn for that; nothing else of it exists.

## Real or made up

[Sheet](../../../../.synaptic/knowledge/science/therizinosaurus.md). **Real:** the arms and the three long claws. **Made up:** crests, bills, colours, fans, the threat, combing trees. Head, neck and feathers are not known from its own bones.
