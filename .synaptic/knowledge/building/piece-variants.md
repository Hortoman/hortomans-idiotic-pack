---
description: "Reusable piece: random colours on one body, and where to look when the body changes too"
type: pattern
status: active
updated: "2026-12-31"
tags: [building, mobs]
---

# Piece: colour variants

**His rule (2026-12-26): colour variants are the same species, so one body.** Like the variants of the game. Since 2026-12-28 a species may also have **different bodies**, by pieces that show or hide, or by forms: [how](mob-ranks.md). This note is only for colours.

- One model, one animation, one texture per colour; the entity picks one at random when it appears (`minecraft:variant`, groups `qol:v0`...).
- `make_scorpion.py` checks that all colours share the model: keep that check.
- When he likes all the colours, they all go in. He does not have to choose.
- Female and male are different: they may change size and behaviour.

## When the coats differ a little in shape

Made for the main look of the [Therizinosaurus](../../../tools/therizinosaurus/README.md) (`tools/looks_to_zoo.py`, `claws`). Mock-tested, not seen in the game.

- **First ask if it is a new look at all.** Same outline with other colours and claws is one look with coats. A new look needs another head and another outline.
- **One geometry for all coats.** Give it every plate any coat needs; a coat that lacks one paints it clear. Two faces may share a place in the sheet only if they are equal in every coat.
- **Parts that change hands** (claws, horns, crests): all sets in the model, on bones with a name of their own. A property says which one, `part_visibility` of the render controller hides the rest, and `randomize` with `set_property` picks one when the animal appears. Two coats, three sets of claws, two tails and three bills give 36 animals.
- Price: every set travels in the file. The animal has 577 boxes and shows 449.
- **More than one kind of set:** `sets` in `tools/looks_to_zoo.py` takes any number: claws, tails, bills; each gets its own `qol:look_<name>`. A set whose bones hang from each other names all of them, not only the first. Whoever draws the animal outside the game (portraits, dances, sheets) must hide the spare sets too.
- **Fewer coats than before:** `coat_slots` keeps the size of the property and the picture is taken with `math.mod`. An animal saved with a coat that is gone loads, and shows one that exists.
