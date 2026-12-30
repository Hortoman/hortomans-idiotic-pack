---
description: "The Tower of Babel, version 3: his decisions, how it is built, placed and proven, what is left to try, and the traps that cost most"
type: knowledge
status: active
updated: "2026-12-30"
tags: [game, babel]
---

# The Tower of Babel

His rule here: **concept, architecture and inspiration win; exact numbers do not matter.** Ancient, huge, calm, wet, green, gilded: a stepped tower rising from a square hole, with water, gardens and terraces (ziggurats, Bruegel, Chand Baori).

## Version 3 (2.72.0, T40; mock-tested, waits for his test)

**His decisions (2026-12-30):** the ziggurat shape (A) with the hanging gardens of C; calm below, wrong above; the summit a dead cedar grove; the pit already there when found, no sinking ("we made it sink because we couldnt generate such a big structure"); every floor a dungeon plan or maze that makes sense to the next one, stairs taken into account; **no outside stairs, no help to skip the mazes**; use the height of a stage to hide treasure and stairs; around the pit **a ruined town that follows the land** (2.73.0).

- **Files:** `babel_calc.py` the pit's numbers; `babel_maze.py` the 35 plans; `babel_tower.py` every block, and the proofs; `babel_gen.py` writes the pieces and `scripts/babel_rooms.js`. Pictures: `python3 tools/babel_view.py OUTDIR`. Block names: `python3 tools/check_blocks.py`.
- **Proofs at every build:** from the rim every room, chest and the summit is walked to; with the stair of one floor walled up (nine floors tried) nothing above is reached, outside included.
- **Generation:** only the middle piece comes from the world (the game never makes the other eight, below). `babel.js` finds the 4 x 4 gold hidden at `MARK_Y`, loads the ground, clears what is above the pit, places nine pieces a second apart. The pieces hold air, so the pit is open at once. Then `easeColumn` slopes 15 blocks of land to the rim.
- **The town (2.73.0):** `babel_town.js`, pure. `townPlan(site)` draws it from the site's place (lanes, canal, fields, then houses along lanes), `townElement` gives the commands of one element on the real ground; `townTick` in babel.js builds the nearest first and notes each in the site's `t`. A house is refused on water, on made blocks, and where the ground differs by more than 6. Sites with `h` (the ring of houses of 2.72.0) get no town until rebuilt. Look: `python3 tools/town_view.py OUTDIR`.
- **Kept from before:** `rotate`, one filling per room; the record is now one world property per tower.
- **For Humbaba (T11, held):** `scripts/humbaba_summit.js` lays everything of his on the summit floor (`ARENA_Y`): pentagram of radius 11, post on its northern point, four fires, four altars. The generator only leaves the ground free, some 16 blocks round the middle; the stair comes out at -13, 13.
- Gold frames and hidden cells hold about 400 gold blocks, the blue stage about 20000 lapis blocks. My choice; say so if it spoils mining.

## The whole tower from the world: the test still to run

He wants it if it can be done (2026-12-30). Needs a chat that reaches the official server (this one could not). Try, in this order:
1. **Slices as features.** Cut the build into 16 x 384 x 16 columns, each a `structure_template_feature` with a fixed `facing_direction`; one rule whose `iterations` is a Molang test of the chunk's place against the tower's corner, so each chunk places its own slice. Not known: whether the chunk's origin can be read there, whether 384 high is allowed, whether air in a feature digs. If it does not dig, fill the pit with `light_block_0`: unseen, walked through, water passes.
2. The price: such a tower stands at places fixed by a formula, whatever the biome, sea included.
3. If it works: the script needs only houses, slope and rooms, and "Where is Babel" can name every tower.

## Why the script places it (2026-12-30, 2.70.1)

- Official server 1.26.71, seed 20261230, tower at -352, 688: world generation places **only the first of nine jigsaw pieces**. Why is not known; `max_distance_from_center` with a vertical of 400 changed nothing. `structureManager.place` places all nine.
- A chunk not loaded yet can give a block that throws when it is read: every chunk is checked first, the action bar counts the missing ones, the chat says why once a minute.
- With the shortest simulation distance (64 blocks) it starts when he is some 80 to 100 blocks from the middle.
- **If it fails:** ask him only for the words in the chat.

## Audit of 2.50.2 (2026-12-28, his order, lamarck2)

Removed the early test structures, the coloured "ghost" pieces and the three rim heights. Every generated file stayed byte-identical. `rotate` now lives once, in `babel_floors.js`.

## Learned the hard way

- Generation places blocks but **does not dig**: air in a generated piece leaves the ground. A script placing the same piece does dig: used since 2.72.0.
- `/locate structure qol:babel` works on 1.26.71 (2026-12-30); on older versions it found no custom structure.
- Changes to structures only reach new chunks. Old towers stay as they were.
- Underground water filled stairs and slabs: `ignore_waterlogging` plus sealing the walls (2.16.0).
- The structure files (about 325 MB) are not in git: `cd QoL_BP && python3 babel_gen.py`.
- `babel_rooms.js` is generated. Never edit it by hand.

**Tested in game:** generation, pit, waterfall and pavilion of the 2.2 versions (2026-12-19). After the 2.13.0 change he reported water columns and badly placed houses; fixed in 2.16.0. **On 2026-12-27 he says the tower is broken**, task T13. **What he saw** (2026-12-27): the pit is not dug, or is badly placed, and the houses around it. The houses stay empty (no beds or villagers, his answer).

Original, with inspirations, walk-through, floor table and research: [BABEL](../../references/raw/2026-12-26/docs/BABEL.md)
