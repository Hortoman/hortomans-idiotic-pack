# Growth stages and breeding

**Goal:** the animals have young that grow up, and most of them breed. No new models: smaller copies with less health and damage. · **Row:** T24

## Specs (his words, 2026-12-27, by voice and text, tidied)

- S1: **small** animals (the gliders and the like): no young, like the silverfish.
- S2: **medium** animals (for example the trilobite): a baby form, like vanilla animals.
- S3: **large** animals: three stages: young (the size of a small one), teenage (the size of a medium one), adult (today's). Young ones have less health and damage.
- S4: they grow up as vanilla animals do. The world is populated by a variety of small ones; the large ones are rarer.
- S5: most animals can breed.
- S6: every new mob is sorted as small, medium or large from the start. Large are mostly the mounts; some large ones are not mounts, and it will be obvious.

## His answers (2026-12-27)

- No breeding for the non-animals: lurkers, aliens, idiots, astronauts, ants, the chupacabra. Every other animal breeds.
- Each growth stage takes 20 minutes (vanilla speed), food speeds it up.
- A large animal can be tamed at any stage; only adults can be ridden.

- 2026-12-29, he had seen two trilobites ignore each other. 2.61.0: wandering no longer ties with breeding; old animals get breeding. Cause not confirmed in game.

## Tasks

- [x] T24.1 Sort every animal into small, medium, large: a table in a note, and a step in the mob recipe: [growth](../../knowledge/game/growth.md) (`tests/growth_test.mjs`)
- [x] T24.2 Baby form for one medium animal (trilobite), with its mock test; then the rest: 2.37.0, all medium ones (`tests/growth_test.mjs`)
- [x] T24.3 Three stages for one large animal, then the rest; taming and riding per stage: 2.37.0, all large ones; a tamed young one cannot be ridden (`tests/growth_test.mjs`)
- [x] T24.4 Breeding, with the food of each: 2.37.0 (`tests/growth_test.mjs`)
- [x] T24.5 Spawn rates: many small, few large: 2.37.0 (`tests/growth_test.mjs`)
- [ ] T24.6 He tests it
