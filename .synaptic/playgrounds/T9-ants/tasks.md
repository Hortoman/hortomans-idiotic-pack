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
- [ ] T9.5 Colony life: larvae, kidnapping, sharing the drops; the queen moves. `(later)` The queen's walk is in 2.35.0; larvae, kidnapping and drops are not built
- [ ] T9.6 `(later)` Rideable soldier
- [ ] T9.7 He tests it
