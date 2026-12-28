# Ants, rethought

**Goal:** natural nests with a living colony, and a separate ant raid. · **Row:** T9 · **What he said:** [ants](../../knowledge/game/ants.md)

## Specs

- S1: no anthill entrance block.
- S2: a new anthill structure that generates naturally, not tied to an event.
- S3: the event is an ant raid, independent of any nest.
- S4: in a nest, workers care for larvae; soldiers kidnap mobs into the nest, the ants kill them together and share out the drops.
- S5: the queen must move (she does not, today). Rideable soldier ants, asked earlier.

## Tasks

- [x] T9.1 Plan and Bedrock limit: [ants](../../knowledge/game/ants.md)
- [x] T9.2 He picked 2, leafcutter craters (2026-12-27); built in 2.36.0 (`tests/nest_test.mjs`)
- [x] T9.3 2.35.0: no entrance block, nest digs itself (`tests/nest_test.mjs`, `nests_test.mjs`)
- [x] T9.4 2.35.0: the raid is a random event with no anthill (`tests/nests_test.mjs`)
- [x] T9.5 Colony life: the queen walks (2.35.0), workers carry larvae to cells, soldiers kidnap, the ants kill together and share the drops (`scripts/colony.js`, `tests/colony_test.mjs`, 2.47.0). My choices: one hunt per nest, 32 blocks, a blocked soldier jumps the last way, drops go to the queen or a larva without a worker carrying them
- [x] T9.6 Rideable soldier: his pick "pheromone, then sugar" (2026-12-28); built in 2.48.0 (`mounts.js`, `soldier_ant.json`, `tests/colony_test.mjs`). Seat height and no climbing under a rider are my choices
- [ ] T9.7 He tests it
