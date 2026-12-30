---
description: "The zoo's island since T40: size, land, road, avenues, the eight plots, what is sacred and how to add an amenity"
type: note
status: active
updated: "2026-12-30"
tags: [zoo, island]
---

# Zoo island

**His word (2026-12-30):** the spirit of the museum layout, the future-proofing and the amenities are sacred; nothing may break or conflict; the island is due an overhaul in size and scope. Then: "build the changes and then well iterate if necessary". Built on branch `hold/anthill-zoo-museum`, mock-tested, not released.

## What stayed
Hub at 0 0, four wings with their corridors of 28 to each side, every amenity at its old place and level: residence, race track, arena, platforms, performance hall, cliffs with stair and waterfall, trail, the deep water (larger now). Basement and safari are untouched.

## What is new (`zoo_island.js`, my design)
- **448 x 448** instead of 256 x 256 (`HALF` 224 in `zoo_land.js`; `CORE` 128 is the old square, the amenities stand inside it).
- **Real land:** hills, a snowy mountain behind the cliffs, a lake with jetty and islet, two streams, woods by district (oak, birch, spruce; cherry in the south-east).
- **It grows into its neighbours:** the last 50 blocks turn to nether ground, end stone or red sand, ragged; on the Mars side the land also climbs to the height Mars really has there (`marsAt`). A gate of that land's stone in each corner.
- **A road** all round, level, through the mountain by a tunnel. **Four avenues** from the wings' far doors to the edge.
- **Eight plots** (`PLOTS`), 40 x 40, level, lit at the corners.

## Rules for growth
- **A plot's number has a fixed place: never renumber or move one.** Building on it: give it a `use` (the lamps at its corners go) and add its fills in `grounds()`.
- An amenity elsewhere needs a line in `PADS`, or a hill may grow through it. `tests/island_test.mjs` checks both.
- A longer wing takes ground from its avenue by itself; past the edge it makes its own strip, as before.
- The land is made one tile at a time (`country`), about 50,000 fills in all, at most some 4,000 a tile. `design()` in `zoo.js` gives everything at once: tests and pictures only.
- Past `CORE` a rebuild clears to the sky, because the endless lands may already stand there in an older world.

Look: `python3 tools/zoo_island_view.py OUTDIR` (pictures), `python3 tools/zoo_map.py` (map). Unknown until he plays: how long building takes on his phone.
