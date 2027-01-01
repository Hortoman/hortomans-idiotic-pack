---
description: "The safari under the zoo since 2.70.0: fixed room slots, how to add an ecosystem, the Outback, what he wants next"
type: note
status: active
updated: "2027-01-01"
tags: [zoo, safari]
---

# Safari

First read [the spirit of the zoo](zoo-spirit.md).

## What he decided (2026-12-30)
- The museum's exhibits become **still models in action poses**, like the dioramas of the American Museum of Natural History. Not built yet: T39.
- The **living** animals move to a new part under the basement, akin to a safari. No lack of space there: **whole ecosystems**, so their complex interactions can be seen.
- First order: plan the underground for the future, some empty rooms to hold the space, one example room: the **Outback**, with the megafauna Alfaromega made.

## His latest word (2026-12-30, for 2.84.0): only the Outback lives
"the biomes are only for special biomes alfaro will craft, you can keep the ones that exist but only the outback megafauna biome will actually exist (with ants included)".
- So: the Outback has its herd plus worker and soldier ants at a hill and termites at a mound. The six other rooms keep their scenery and stand empty (`ASLEEP` in `zoo_safari.js`; my reading of "keep"). To wake one: take its key out of `ASLEEP`, its herd is still listed.
- New rooms are Alfaromega's special biomes. Do not invent more.

## His answers (2026-12-30, after 2.70.0)
- Behaviour between the Outback animals: **wait for Alfaromega's full implementation**. Do not build interactions of my own.
- The megafauna stay together, South American and Asian ones too: "They have been designed together".
- Dioramas (T39): **a small scene and every age, mixed**. A humanoid or another animal may join a scene if something cool can be set up.

## As built (`zoo_safari.js`), my choices
- **A room is a slot number with a fixed place; never renumber or move one.** Level 0 (floor y 24): corridor west to east, four rooms each side, 48 x 48 inside, 20 high. Slots 8-15 the same a level lower (y 0), 16-23 below that.
- **A new ecosystem:** one entry in `ECOSYSTEMS` (next free slot, animals and how many) and its scenery in `room`. An entry-less slot is an empty lit room.
- Way in: the pavilion on the plaza of Nature, stairs down. Rooms: glass front, one gate (1 wide, so large animals stay in), light blocks.
- Level 1 needs: its own stairs from the corridor, and `BUILT_SLOTS` raised. Below y 0 the rebuild's clearing (`buildTile` in zoo.js) must reach lower.
- Outback: kangaroo and all seven megafauna. They stay together (his word).

## The rooms (six more built 2026-12-30, his order; which and with whom is my choice)
| Slot | Room | Who lives there |
|---|---|---|
| 0 | The Outback | kangaroos, all seven megafauna |
| 1 | The Valley of the Claws | Therizinosaurus, Baryonyx, Deinocheirus, Gigantoraptor, Saurophaganax, Maip |
| 2 | The Old Sea | Mosasaur, Elasmosaur, Anomalocaris, Jaekelopterus, Mixopterus, trilobites; a glass tunnel leads in |
| 3 | The Dry Night | scorpions, solifuges, whip scorpion, chupacabras |
| 4 | The Undergrowth | mantes, whip spiders, whip scorpion, Komodo, spitters, ants, beetles; the wood floor at their size |
| 5 | The Cliffs | Hatzegopteryx, pelicans, frigatebirds, seagulls |
| 6 | The Old Wood | Microraptor, Sharovipteryx, shrews |
| 7 | empty | kept for the next one |

Scenery: `zoo_biomes.js`, one entry per room; places of the animals in `ECOSYSTEMS`. Pictures: `python3 tools/safari_view.py OUTDIR`. `RESERVE` is the safari's ground.

## Not done
- **Interactions.** The megafauna are still look-only models that wander (tap: next move). Hunting, drinking, herding and the like are new behaviour work, per species.
- Look at it without the game: `python3 tools/safari_view.py OUTDIR`.
