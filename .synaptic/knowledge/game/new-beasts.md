---
description: "Mosasaur, elasmosaur, Hatzegopteryx, sharovipteryx, microraptor: what he asked for"
type: knowledge
status: active
updated: "2026-12-27"
tags: [game, mobs]
---

# New beasts

Asked on 2026-12-26, to follow ship 1. Propose each as real animated models (one sensible, one strange, one frightening).

- **Big ones, all rideable, offer special uses:** a flowy mosasaur; an elasmosaur with accurate flipper beats; Hatzegopteryx with an accurate launch into flight, possibly a bigger double-chest carrier like the [frigatebird and pelican](birds.md).
- **Small ones, to fill the world like the game's parrots and bats:** sharovipteryx rests on walls or the top of raised blocks, then glides straight to another; no powered flight, may run. Microraptor works the same way.

## In the pack since 2.30.0 (step 1)

`make_beasts.py`. Wild only. The two small ones use the parrot's flight for now, not real gliding; the Hatzegopteryx only walks. The launch animation is not in the game yet. Health, damage and spawn weights are my choice.

## Looks: he picked 1 for all five (2026-12-27)

`python3 design/beasts.py` (preview only) makes `images/<name>_options.gif`. 1 sensible, 2 strange, 3 frightening.

| Beast | 1 | 2 | 3 |
|---|---|---|---|
| Mosasaur | real, slate | ribbon leviathan | Trench Maw |
| Elasmosaur | real, sea-green | reef garden on its back | the Drowned |
| Hatzegopteryx | real, red crest | sky caravan, painted sail | bone stork |
| Sharovipteryx | bark green | stained glass | corpse kite |
| Microraptor | blue-black | parrot raptor | grave sickle |

- Rare variant of the sharovipteryx (his order): the stained glass glider in LGBT rainbow colours. How rare: 1 in 20 (my choice). `images/sharovipteryx_rare_options.gif` (in the history before 2.91.0).
- Special uses I offered (my ideas, not approved): mosasaur lunge that leaps out of the water with you; elasmosaur neck fishes for you; Hatzegopteryx the use button launches.
- **Hatzegopteryx carries in its throat** (his correction, 2026-12-27: not chests on its back), like the pelican and frigatebird, maybe bigger (a double chest of room). The pouch is in the model since 2.30.1; storing things comes with its riding step (T16).
- Flippers in the preview: up and down with a twist, hind pair a quarter cycle behind ([Muscutt 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5577481): the best delay changes with speed).
- Not researched: flying or gliding with a rider, clinging to walls, the launch in the game.


## Decided 2026-12-27

- Mosasaur and elasmosaur: the same leap, **no fishing**. Hatzegopteryx rideable.
- In 2.31.0: the game's nautilus steering and dash, happy-ghast flying for the Hatzegopteryx, pouch 16 slots (my choice; he wondered about a double chest). Untested in game.

## Shrew and sea scorpions (asked 2026-12-27)

Small shrew; **Jaekelopterus** as another water mount; a smaller **wild** spiny sea scorpion (I use Mixopterus, my choice). `design/critters.py`, `images/{shrew,jaekelopterus,mixopterus}_options.gif`, three realistic colourings each, waiting for his pick. Recommended: all three of each, as variants (my choice).

His picks (2026-12-27): shrew **1 brown only**, smaller than a silverfish; Jaekelopterus and Mixopterus **all three**; Hatzegopteryx pouch **double chest**. In the pack since 2.32.0 (`make_critters.py`). Pouch: `container_type` "container", 54; not verified that the game shows all slots.

## Gliding (2.34.0)

`scripts/gliders.js`, mock only. The game has no glide or perch behaviour for a mob (my knowledge, not researched), so the script teleports it along the path each tick. Climbing is scripted too. Distances and times are my choice.
