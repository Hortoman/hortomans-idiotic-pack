---
description: "The floor of the redwoods: litter, trades that open holes in it, the log that termites turn into black earth; commands, and how the next trade plugs in"
type: design
status: draft
updated: "2026-12-31"
tags: [game, biomes, mobs]
---

# The floor of the redwoods

**Off by default. Tested on the stand-in and on the official server, not in the game.** The owner has not seen it. It lives in Minecraft's giant taiga (`mega_taiga`, `redwood_taiga_mutated`) of the overworld.

**The idea:** the litter on the ground is the gauge. It falls all the time; each trade opens a hole in it and something green comes up there. Nobody reads a number: they look down.

## The log, the first trade

| Stage | What one sees |
|---|---|
| sound | a hollow log in the litter |
| lived in | a row of holes on one side, a heap of pale pellets under each |
| soft | it caves in there: one looks into the hollow; moss on the other half |
| black earth | mud where the log was, only its two ends left |
| young trees | five small spruces and three ferns in the mud: the last stage, it stays |

- Three days for each stage (a guess). Two logs of neighbouring squares are never alike: beside one that is lived in, the next is black earth already.
- **Open it** (break its wood) and two workers and the jaw soldier are out for 40 seconds; the soldier drums. Then up to four holes are closed with packed mud. Hit one and the rest go in; kill one and nobody comes, nor does the log age, for ten days.
- **What it leaves alone:** anything within 8 blocks of something built when it is laid; a log with something built, or a strange log, within 2 to 3 blocks when it should age; every block of it that somebody changed. Mostly taken away, it is given up with its marks. Never laid or aged before anybody's eyes; never with mob griefing off; 48 blocks from every anthill, raised or to come.
- A house built only of mossy cobblestone would pass for one of the boulders of this land.

## Commands (cheats)

| `/scriptevent qol:floor` | |
|---|---|
| `on`, `off` | off forgets the record and clears our animals; what was laid stays as plain blocks |
| `day N` | N days later, at once, even before your eyes |
| `log` | takes you to the nearest log |
| `info` | the litter, the log and its stage, who rests |

## How the next trade plugs in

Its file is there, empty and already asked: `floor_grave.js`, `floor_dung.js`, `floor_fire.js`, `floor_sap.js`, `floor_night.js`. Do not open `main.js`. Fill in what it needs of `day`, `look`, `start`, `stop`, `init`, `tell`: the head of `floor.js` says what each one gets.

- **`day` only changes the record.** Days nobody saw are worked out on arrival, at most 24.
- **`look` does one piece of work and answers true**, then the others wait for the next look, 100 ticks later. Ask `watched` first; what can wait goes through `later`, one job for each tick.
- **Ask the land, never read it block by block:** `wild`, `free`, `crowns`, `carpentry` and `logsIn` put one question to the engine for a whole box. All of them throw on land that is not loaded: ask before the first change.
- `strew`, `sprout`, `sign` and `put` lay litter, plants and marks. The marks (pellets, soil, cone, horn, ash, holes) are one block, `qol:floor_sign`, made by `make_floor.py`.
- Animals: the tag `TAG`, and an end. `floor_log.js` clears tagged ones when their land loads: a new trade with animals must tell it which are its own.
- In the record: `f` for the day of the last fire, `rest(r, trade, day)` for a trade that sleeps, and one short field of its own. A saved text holds about 440 squares with a log; the oldest are dropped first and their logs become plain blocks.

## Seen on the official server (1.26.71)

- `leaf_litter` takes `growth` 0 to 7 from a script. The game has four amounts, so 0 to 3 are used; how 4 to 7 look was not checked.
- Spruce saplings, ferns and litter hold on `mud` after a neighbour changes; on stone the sapling and the fern fall.
- `containsBlock` over 9,000 blocks takes about .03 ms; `getBlocks` over the same box about 1 ms.
- A question about land that is not loaded is refused, and the refusal costs about seventy times a good answer: ask `isChunkLoaded` first.
- The whole floor with one player costs about .03 ms a tick while it still looks for places, worst tick 3 ms; both by a clock of whole milliseconds. Most of it is the search: `TURNS` and `SPOTS` in `floor_log.js`.

Related: [ecosystem](../building/ecosystem.md) · [families of mobs](../building/mob-families.md) · [the bugs](hortoark-bugs.md)
