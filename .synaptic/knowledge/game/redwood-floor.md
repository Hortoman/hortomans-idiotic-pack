---
description: "The floor of the redwoods: litter, the log that termites turn into black earth, the grave of a small animal, the quiet fire; how they touch each other, commands, and how the next trade plugs in"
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
- **How soon one comes** (`sh tests/run_tests.sh floor_find.mjs`, made-up hills and trees): walking on, half the walks have their first log within 10 seconds where trees are thin, a minute with 7 trees a chunk, and in the thickest wood (10) hardly ever. **It is the trees more than the slope;** both together are worst. So a walk without one is slow, not broken. The room it asks for was made smaller for that: no trunk within two blocks, no leaf that touches it. That found two to three times as many places.
- A house built only of mossy cobblestone would pass for one of the boulders of this land.

## The grave, the second trade

A small wild animal dies, by anybody's hand or none, and the ground takes it. Nobody buries it before your eyes and nobody tells you: the burying beetle has no body yet.

| When | What one sees |
|---|---|
| a second or so after the death | a small body on its side, within three blocks of where it fell |
| the first night, 2 hours after dusk | a finger lower, crumbs of soil beside it |
| towards midnight | half sunk; the litter comes up round it, a leaf at a time |
| before dawn | hardly to be seen |
| next morning | no body: a ring of turned soil, three blocks wide |
| two days later | four ferns in it; from then on it belongs to the wood |

- **Which animals** (from the game's own files, 1.26.71): rabbit, chicken, bat, parrot and our shrew; of fox and ocelot only the young. Rule: no wider than .6 and no higher than 1 as it stands, at most 6 health. Size alone will not do: a wolf has the box of a chicken.
- **None** for an animal with a name, tamed, on a lead, of the zoo, or born beside something built while the floor was on.
- **What it leaves alone:** drops and experience of the death; every block of earth; flowers, ferns and saplings. It takes only air, litter and short grass.
- **Where not:** within 8 blocks of something built, 12 of the log, near an anthill, in a cave or under a roof, with mob griefing off.
- **How many:** one within ten blocks, two in a square, 60 in the record. Ten days after its ferns a ring is forgotten and another may lie there. A massacre leaves one.
- **Seen or not:** one may watch it sink, one step for each look of the floor (5 seconds). The soil and the ferns wait until nobody looks.
- **Given up at once** if somebody breaks the body, puts something on it or builds within 2 blocks; its soil goes too.
- All the hours and days are guesses.
- **Not every death leaves one:** on real land about two in three do; the others fall near an anthill, on broken ground or by something that looks built.
- **To see it sink:** `/time set 15000`, then `18000`, then `21000`; `day 1` makes the ring, `day 2` more the ferns.
- **For the beetle:** a grave begins in `layAt`, `gravesNear` says where one lies, it ends in `advance` at `RING`.

## The quiet fire, the third trade

| When | What one sees |
|---|---|
| always | a stretch of litter among the trunks, 17 blocks by 9, as deep as the record: it thickens from day to day |
| the evening before | a thread of smoke over it, grey flecks in the air |
| the next day | a low line of embers walks through it, one block in three seconds; one heart a second for whoever stands in it, nothing for animals |
| 0 to 2 days after | black ground (`ash`), open cones (`open_cone`, the fire's own mark), up to three slabs of bark at the foot of a trunk |
| 3 to 5 days | green points: ferns and short grass |
| from day 6 | up to five spruce saplings where cones lay, then litter again |

- **When:** litter 4, and 12 to 15 days after the last fire for the smoke, one more for the fire. Where trades kept the litter down past that day it comes later and burns three wide, not nine.
- **Bark stops it.** `qol:bark_slab` laid across the stretch, straight or slanting. A gap lets it through. A slab and a spruce log make four slabs.
- **What it leaves alone:** trunks, leaves, every sapling, flowers, mushrooms, berries, water, marks of the other trades. Anything built, or a field, within 8 blocks: it does not burn, and another stretch is looked for. Built beside it while it burns: it ends there.
- **Off** with mob griefing or fire spread off (`mobGriefing`, `doFireTick`). No block of fire or light is ever placed: embers are particles.
- **Nobody there:** only the record moves; the clearing is found at its age, laid when nobody looks. A line that breaks off (he leaves, a restart) ends the same way.
- The saplings are ordinary ones. They grow into ordinary spruces, one trunk each, never two by two; those the fire finds it leaves standing, so an old clearing slowly closes. None is planted within 8 blocks of a field.

In the record: `r.fire = [x, y, z, way, shown, day, marks]`, explained at the head of `floor_fire.js`.

## How they touch each other (`floor_together_test.mjs`)

- **A grave takes one step of litter** when its ring is made: a square where something works burns later, and three wide.
- **The fire goes round a small body;** it is no house. Any other block of a new trade counts as built: name it in `quiet` of `floor_fire.js`, or the fire gives up its stretch.
- **Bark beside a body** does not end its grave. A body in ground that burnt still sinks, but no ring comes: the black turns green by itself.
- **A log is never laid in the fire's stretch** nor within its eight blocks (`inStretch`).

## Commands (cheats)

| `/scriptevent qol:floor` | |
|---|---|
| `on`, `off` | off forgets the record and clears our animals; what was laid stays as plain blocks |
| `day N` | N days later, at once, even before your eyes |
| `log` | takes you to the nearest log |
| `log 1` to `log 5` | a log at that stage, a few steps before you and at once: sound, lived in, soft, black earth, young trees. One that lies within 48 blocks is brought to it |
| `fire` | takes you to the nearest stretch of deep litter; smoke, then it burns within ten seconds |
| `info` | the litter, the log and its stage, who rests |

## How the next trade plugs in

Its file is there, empty and already asked: `floor_dung.js`, `floor_sap.js`, `floor_night.js`. A block needs a generator of its own (`make_floor_<name>.py`; order: `make_floor.py`, the others, `make_zoo.py`), a test the wood of `tests/floor_wood.mjs`. Do not open `main.js`. Fill in what it needs of `day`, `look`, `start`, `stop`, `init`, `tell`: the head of `floor.js` says what each one gets.

- **`day` only changes the record.** Days nobody saw are worked out on arrival, at most 24.
- **`look` does one piece of work and answers true**, then the others wait for the next look, 100 ticks later. Ask `watched` first; what can wait goes through `later`, one job for each tick.
- **Ask the land, never read it block by block:** `wild`, `free`, `crowns`, `carpentry` and `logsIn` put one question to the engine for a whole box. All of them throw on land that is not loaded: ask before the first change.
- `strew`, `sprout`, `sign` and `put` lay litter, plants and marks. The marks (pellets, soil, cone, horn, ash, holes) are one block, `qol:floor_sign`, made by `make_floor.py`.
- Animals: the tag `TAG`, and an end. `floor_log.js` clears tagged ones when their land loads: a new trade with animals must tell it which are its own.
- In the record: `f` for the day of the last fire, `rest(r, trade, day)` for a trade that sleeps, and one short field of its own. A saved text holds about 440 squares with a log alone, 200 to 300 with all three; the oldest are dropped first and their logs become plain blocks.

## Seen on the official server (1.26.71)

- `leaf_litter` takes `growth` 0 to 7 from a script. The game has four amounts, so 0 to 3 are used; how 4 to 7 look was not checked.
- Spruce saplings, ferns and litter hold on `mud` after a neighbour changes; on stone the sapling and the fern fall.
- `containsBlock` over 9,000 blocks takes about .03 ms; `getBlocks` over the same box about 1 ms.
- A question about land that is not loaded is refused, and the refusal costs about seventy times a good answer: ask `isChunkLoaded` first.
- `getTopmostBlock` returns a plate three pixels high if it has a collision box; one without is skipped.
- A mark that covers ground must fill its 16 pixels, or many of them look like stains.
- Seven fires burned to the end on real land with no trunk or leaf changed; bark held; twelve graves went from body to ferns; both records outlived a restart.
- The whole floor with one player costs about .03 ms a tick while it still looks for places, worst tick 3 ms; both by a clock of whole milliseconds. Most of it is the search: `TURNS` and `SPOTS` in `floor_log.js`.

Related: [ecosystem](../building/ecosystem.md) · [animals that live together](../building/mob-families.md) · [the bugs](hortoark-bugs.md)
