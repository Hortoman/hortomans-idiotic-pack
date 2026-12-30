---
description: "The Tower of Babel: how it generates, the pit, floors, houses, and the traps that cost most"
type: knowledge
status: active
updated: "2026-12-30"
tags: [game, babel]
---

# The Tower of Babel

His rule here: **concept, architecture and inspiration win; exact numbers do not matter.** Ancient, huge, calm, wet, green, gilded: a stepped tower rising from a square hole, with water, gardens and terraces (ziggurats, Bruegel, Chand Baori).

- **Size:** 192 wide, from bedrock to the build limit, 38 storeys, a pit of 13 steps. Numbers live as parameters in `babel_calc.py`.
- **How it appears (2.13.0):** generates with the world in new plains, desert and savanna: nine pieces, only the solid blocks. The script finds it by its gold crown and digs the pit layer by layer, carrying the surface down, while somebody is within 220 blocks. Around it, some 60 houses you enter by the roof.
- **Inside:** six kinds of floor by size: pillared halls, labyrinth, catacombs, trial chambers, vaults, nook. 481 rooms, filled with mobs and chests when you come near, harder as you climb.
- **Menu:** Cheats > Babel: build it here, where is it, dig the nearest tower again, drain the water.
- **Next there:** the arena of [Humbaba](../../playgrounds/T11-humbaba/tasks.md).

## The repair of 2.39.0 (2026-12-28; still broken, 2026-12-30)

Two faults found by reading the code, not seen by him as such: the crown is only readable within simulation distance (about 64 blocks), so the dig did not start from the rim; and a dig resumed after walking away left the last surface layer floating. Now tall sandstone or a distant crown makes ticking areas load the rest, the last layer is redone on resume, and Cheats > Babel > Dig the nearest tower again repairs an old one. Where the tower stands (fixed height) and the houses are unchanged: if houses still look wrong, he needs to say how.

## Still broken (2026-12-30)

His words: "Babel doesnt dig its stairwell". Version, place and how the tower was made (found or built from Cheats) unknown. My reading: the stepped pit round the tower, as on 2026-12-27; it could also mean the spiral stair inside, whose part below ground is cleared by the same dig.

- **Checked:** `babel_test` passes on 2.69.0: in the fake game the dig starts and leaves no pit cell filled. The dig's plan includes the inner stairwell. So the fault is something the fake game does not show; **cause not found**.
- **Lead, inferred:** `digTick` waits until the ground of all nine pieces is loaded, with no time limit and no message. If the game refuses or never fills the two ticking areas, he reads "The sand under the great tower begins to move" and nothing follows. First step of the repair: make it say what it waits for, and try again.

## Audit of 2.50.2 (2026-12-28, his order, lamarck2)

Removed the early test structures, the coloured "ghost" pieces and the three rim heights. Every generated file stayed byte-identical. `rotate` now lives once, in `babel_floors.js`.

## Learned the hard way

- Generation places blocks but **does not dig**: air in a generated piece leaves the ground. A script placing the same piece does dig.
- `/locate` never finds custom structures.
- Changes to structures only reach new chunks. Old towers stay as they were.
- Underground water filled stairs and slabs: `ignore_waterlogging` plus sealing the walls (2.16.0).
- The structure files (about 325 MB) are not in git: `cd QoL_BP && python3 babel_gen.py`.
- `babel_pit.js` and `babel_rooms.js` are generated. Never edit them by hand.

**Tested in game:** generation, pit, waterfall and pavilion of the 2.2 versions (2026-12-19). After the 2.13.0 change he reported water columns and badly placed houses; fixed in 2.16.0. **On 2026-12-27 he says the tower is broken**, task T13. **What he saw** (2026-12-27): the pit is not dug, or is badly placed, and the houses around it. The houses stay empty (no beds or villagers, his answer).

Original, with inspirations, walk-through, floor table and research: [BABEL](../../references/raw/2026-12-26/docs/BABEL.md)
