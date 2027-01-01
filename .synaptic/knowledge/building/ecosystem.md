---
description: "The world that remembers: a small record for each region, traces on arrival, and a budget of animals near a player"
type: technique
status: draft
updated: "2027-01-01"
tags: [building, mobs, performance]
---

# The world that remembers

**Off by default; only mock-tested.** `/scriptevent qol:eco on` switches it on for the world, `tell` says the numbers of the land. Code: `ecosystem.js`, test: `ecosystem_test.mjs`.

**The idea:** animals are a few actors near the player. The ecosystem is three numbers for each region of 320 blocks (those of the anthills): prey, plants, ants, from 1 to 10, never zero. They move once a day, and only when somebody arrives: nothing runs for land where nobody is. What happened meanwhile is not acted; the player finds its trace (bones, a beaten path, bare earth), near him, on loaded wild ground, 8 blocks from anything built, never with mob griefing off.

**The budget.** Before adding an animal ask `mayEnter(id, player)`: star 4, herd 2, swarm 0.5, ceiling 24 for each player within 64 blocks. Only this is measured, on one phone: five stars cost nothing that shows, ten cost 8 frames a second. Every other number is a guess.

**To add**
- a land with its own numbers: `feedLand((x, z, nest) => [prey, plants, ants])`
- an event: a row in `EVENTS` (what it needs, what it moves) and one in `TRACES` (what it leaves)
- an animal: its class, `crowd` in its row of `tools/roster.json` (star, herd or swarm), what it lives on in `NEEDS`

**With travelling herds on** (`herds.js`) the days of a region no longer depend on who looks when, and a herd that crosses is felt: [large scale](large-scale.md).

**The plain game underneath:** an absent animal is either gone or frozen, never living on: [who stays and who leaves](spawns.md#who-stays-and-who-leaves). **To compare with:** without our pack, 20 minutes of walking over land met 738 heads of 32 kinds within 40 blocks, caves included, most of them monsters; 28 of the kinds came in the first ten minutes (official server 1.26.71, one seed, 2027-01-01).

**Not covered:** animals that the game adds by its own spawn rules do not ask the budget. Scenes with a cast near the player are not built: the megafauna have no behaviour yet.

Related: [megafauna](megafauna-family.md) · [measuring performance](performance.md) · [animals that live together](mob-families.md)
