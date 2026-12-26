# CARGO BIRDS (owner 2026-12-25 21:53): frigatebird and pelican
His words: like the kangaroo, but they work as CHESTS instead of portable rooms. Tameable with fish, can FLY, can be told to WAIT, CROUCH + interact opens their contents. Each model has an EMPTY sack and a FULL sack (0 / more than 0 items). Three looks per bird, same behaviour; he picks one look for each.
**Status: round 1 shown (models only, nothing in the pack).** `design/birds.py` -> `design/birds/*.mobspec.json`, `images/frigatebirds.gif`, `images/pelicans.gif`.
Frigatebird: A Magnificent male (sleek), B Great hen (round), C Christmas Island (pirate). Pelican: A Great white, B Brown (low, grumpy), C Australian (giant bill).
Build after he picks (not agreed yet: 27 slots like a single chest; what happens to the contents on death = drop, like the kangaroo). Sack / wings / legs toggle by part_visibility from entity properties. Bedrock entity inventories can be opened by a tamed owner; crouch-interact and the empty/full check need research before building.

## Round 2 (2026-12-25 21:59): picks and build plan
He picked **C for both** ("no fish on the pelican though, it will store items instead"). Also asked: a **seagull** (not tameable, wild, swoops down if you hold food, takes it, 1 damage), frilled lizard versions, and biome spawns for all mobs. Built in 2.23.0:
- `make_birds.py` (models from `design/birds.py`, seagull, pack files), `scripts/birds.js` (wait, full/empty sack, seagull theft).
- Tame with cod / salmon / tropical fish. Tamed: follows, **interact = wait / follow**, **crouch + interact = open** (27 slots, contents drop on death).
- Spawns (`spawn_rules/`): frigatebird warm coasts and mangroves; pelican beaches, rivers, swamps; seagull coasts and stony shores.
- UNTESTED assumption: that an un-cancelled crouch-interact opens a custom entity inventory. Bone rotation signs are unverified too (wings and legs could move backwards).

## Frilled lizard round 1 (2.23.0)
`design/lizard.py` -> `design/lizard/*.mobspec.json`, `images/frilled_lizards.gif`: A from his picture, B upright sprinter, C horned brute. NOT in the pack; awaiting his pick. Joint angles are bone rotations whose sign is unverified in game.

## 2.24.0 (his 2.23.0 test: "look and behave great", but waiting birds float; 2026-12-26)
Waiting birds are moved down to the ground or water by script. The seagull holds the stolen item in its bill (`rightItem` bone, `replaceitem`), eats it after 50 ticks, drops it if killed; 3 idiot points. Lizard round 1 is decided: see LIZARDS.md.
