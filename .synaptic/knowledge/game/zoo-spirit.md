---
description: "Read before any change to the zoo dimension: what it is for, what is sacred, where things go, how it grows. His words, condensed"
type: note
status: active
updated: "2027-01-01"
tags: [zoo, rules]
---

# The spirit of the zoo

He asked for this page (2026-12-30): "Condense and clean up the 'spirit of the zoo dimension' so every future tweak takes it to heart". Details live in [museum](museum-v2.md), [safari](safari.md), [zoo island](zoo-island.md) and [the islands](zoo-isles.md).

**What it is.** The place where everything in the pack can be seen and tried without searching a world for it. It updates itself: what the pack gains appears here on the next visit. It should feel like a real institution in a real landscape, not a test map: a Victorian natural history museum on an island where four worlds meet.

**The three ways to meet an animal**
1. **Three houses**, above ground: the museum for real animals, the insect house for every bug, the house of gods and monsters. One diorama per species, in one house only, open at the front; the figures live in their places but have no mind, hurt nobody and never leave. The pedestal before each opens its page. Every age, a small story.
2. **Safari**, below: special biomes, alive, that Alfaromega makes; for now only the Outback. Other animals are met alive through Tame One on the page at their pedestal.
3. **Amenities**, outside: do something with them. Swim, fly, climb. Race, fight and jump have an island apart: [Games](zoo-isles.md); measuring and comparing too: Tests.

**Sacred**
- **The layout.** Hub at 0 0; four wings on the axes, two floors, families kept together; the basement for aliens and astronauts.
- **Growth.** Everything grows in its own direction and never into another's. Wings: outwards in their corridor (28 to each side), to the edge and past it. Safari: 32 rooms on four levels under the hub. New amenities: the eight numbered plots (4 and 5 are taken). **A room, a slot, a plot is a number with a fixed place: never renumber, never move.** (Once, with layout 24, rooms did move, to make three houses of one: [museum](museum-v2.md#three-houses).)
- **The amenities.** Each keeps its place and its level ground. Changing one never costs another.
- **The four lands.** Each keeps its natural terrain; all stand on one bedrock (y -64) and meet the island at one height (y 64).
- **The phone.** Animals exist only near someone. Land is made one tile at a time, faster only while everybody stands still (`rush.js`). No feature may need everything at once.

**Who owns which ground** (`tests/island_test.mjs` fails when two overlap)

| Ground | Belongs to |
|---|---|
| x or z within 28 of the axis, y 60 up | the wings, for ever |
| x -100 to 98, z -40 to 66, y -50 to 45 | the safari (`RESERVE`) |
| x -147 to -105, z -87 to 75, y 29 to 59 | the sewer; under the west corridor only the plain vault |
| within 128 of the hub, outside the corridors | the amenities (`PADS`) |
| the ring from the road to the edge | plots, woods, gates |
| plot 4 (x 37 to 76, z 152 to 191), its cellar down to y 54, and a path 5 wide up to the road | the insect house (`zoo_bugs.js`), his yes of 2026-12-31; since layout 24 every bug lives there and only there |
| plot 5 (x -129 to -90, z 152 to 191), its path to the road, and the rock south of it: x -135 to -83, z 191 to 225, y 47 to 62 | the house of gods and monsters and its cavern (`zoo_gods.js`) |
| x 34 to 126, z 33 to 124 of the main island | free again: meadow where track, court, ruins and the test hall stood until layout 26 |
| the dimension `qol:games`: x 10 to 148, z 2 to 166 | the Games island (`zoo_games.js`) |
| the dimension `qol:tests`: hall x 97 to 123, z 85 to 121; the Pantheon west and north of it, growing north | the Tests island (`zoo_isles.js`, `pantheon.js`) |
| solid rock below all that | free: say here who takes it |

**Before a change, ask**
1. Does it still work when there are ten times as many animals?
2. Whose ground is it? Add a line to the table if it is new.
3. Does it look as if it belonged: cut into the land, worn at the edges, no straight lines in nature, no bare boxes?
4. Can one walk there from the hub, and see something on the way?
5. After it: tests, then the map (`python3 tools/zoo_map.py`) and the one on the hub's wall (`python3 tools/zoo_mural.py`, needs numpy and pillow; `tests/mural_test.mjs` says when it is old), then this page if a rule changed.
