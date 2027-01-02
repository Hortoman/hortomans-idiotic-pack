---
description: "Read before any change to the zoo dimension: what it is for, what is sacred, where things go, how it grows. His words, condensed"
type: note
status: active
updated: "2027-01-01"
tags: [zoo, rules]
---

# The spirit of the zoo

He asked for this page (2026-12-30): "Condense and clean up the 'spirit of the zoo dimension' so every future tweak takes it to heart". Details live in [museum](museum-v2.md), [safari](safari.md), [zoo island](zoo-island.md) and [the islands](zoo-isles.md).

**What it is.** The place where everything in the pack can be seen and tried without searching a world for it. It updates itself: what the pack gains appears here on the next visit. It should feel like a real institution in a real landscape, not a test map: a Victorian natural history museum, and a land where four worlds meet. Since 2027-01-01 it is **four islands**, each for one purpose: Museum, Nature, Games, Tests ([how](zoo-isles.md)).

**The three ways to meet an animal**
1. **The museum**, an island of three small houses: large animals, insects, gods and monsters. Only the best bodies of today, one scene each; the figures live in their places but have no mind, hurt nobody and never leave. The pedestal before each opens its page. Every age, a small story.
2. **Safari**, deep under the plaza of Nature: special biomes, alive; for now only the Outback. Other animals are met alive through Tame One on the page at their pedestal.
3. **Amenities**: do something with them. Swim, fly and climb on Nature; race, fight and jump on [Games](zoo-isles.md). Every other body of the pack stands in the Pantheon on Tests, to compare.

**Sacred**
- **The layout of Nature.** Its plaza at 0 0, avenues on the axes, the road round it. (Until layout 26 the hub with its four museum wings stood there, and was sacred. It moved because one building for everything made the zoo slow to build and its rooms small: it went out in 2.111.0 before he had seen it, so **his yes is still wanted.**)
- **Growth.** Everything grows in its own direction and never into another's. Museum: a house at its far end. Safari: 32 rooms on four levels under the plaza. New amenities of Nature: the eight numbered plots, all free. **A slot, a plot is a number with a fixed place: never renumber, never move.**
- **One purpose an island.** What is to be admired goes to the museum, what lives to Nature, what one plays to Games, what one measures or compares to Tests. Nothing stands in two of them.
- **The amenities.** Each keeps its place and its level ground. Changing one never costs another.
- **The four lands.** Each keeps its natural terrain; all stand on one bedrock (y -64) and meet the island at one height (y 64).
- **The phone.** Animals exist only near someone. Land is made one tile at a time, faster only while everybody stands still (`rush.js`). No feature may need everything at once.

**Who owns which ground** (`tests/island_test.mjs` fails when two overlap)

| Ground | Belongs to |
|---|---|
| x or z within 28 of the axis, y 60 up | free since the museum left: plaza and avenues; ask before building there |
| x -100 to 98, z -40 to 66, y -50 to 45 | the safari (`RESERVE`) |
| x -147 to -105, z -87 to 75, y 29 to 59 | the sewer |
| within 128 of the plaza, outside the avenues | the amenities (`PADS`) |
| the ring from the road to the edge | plots, woods, gates |
| the dimension `qol:museum`: x -96 to 95, z -14 to 146 | the museum island: hall x -23 to 23, insect house x 39 to 85, gods and monsters x -81 to -43 and their cavern behind it (`zoo_museum.js`, `zoo_bugs.js`, `zoo_gods.js`) |
| x 34 to 126, z 33 to 124 of Nature | free again: meadow where track, court, ruins and the test hall stood until layout 26 |
| the dimension `qol:games`: x 10 to 148, z 2 to 166 | the Games island (`zoo_games.js`) |
| the dimension `qol:tests`: hall x 97 to 123, z 85 to 121; the Pantheon west and north of it, growing north | the Tests island (`zoo_isles.js`, `pantheon.js`) |
| solid rock below all that | free: say here who takes it |

**Before a change, ask**
1. Does it still work when there are ten times as many animals?
2. Whose ground is it? Add a line to the table if it is new.
3. Does it look as if it belonged: cut into the land, worn at the edges, no straight lines in nature, no bare boxes?
4. Can one walk there from the arrival, and see something on the way?
5. After it: tests, then the map (`python3 tools/zoo_map.py`) and the one on the front of the museum (`python3 tools/zoo_mural.py`, needs numpy and pillow; `tests/mural_test.mjs` says when it is old), then this page if a rule changed.
