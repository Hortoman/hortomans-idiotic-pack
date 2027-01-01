---
description: "The zoo's island since T40: size, land, road, avenues, the eight plots, what is sacred and how to add an amenity"
type: note
status: active
updated: "2027-01-01"
tags: [zoo, island]
---

# Zoo island

First read [the spirit of the zoo](zoo-spirit.md). Since layout 27 this island is **Nature**: the museum, both small houses, the basement and the hub left for [the museum island](museum-v2.md). Where they stood there is a round plaza (`PLAZA` in `zoo_land.js`) with a small pavilion: its stair leads to the safari. What is said of wings below is history.

**His word (2026-12-30):** the spirit of the museum layout, the future-proofing and the amenities are sacred; nothing may break or conflict; the island is due an overhaul in size and scope. Then: "build the changes and then well iterate if necessary". Released in 2.82.0, mock-tested.

## What stayed
Hub at 0 0, four wings with their corridors of 28 to each side, every amenity at its old place and level: residence, race track, arena, platforms, cliffs with stair and waterfall, trail, the deep water (larger now). Basement and safari are untouched. The test hall left for [an island of its own](zoo-isles.md) with layout 25; its ground is meadow. Track, court, stands and ruins left for [Games](zoo-isles.md) with layout 26, at the same coordinates; what is said of them below holds there.

## What is new (`zoo_island.js`, my design)
- **448 x 448** instead of 256 x 256 (`HALF` 224 in `zoo_land.js`; `CORE` 128 is the old square, the amenities stand inside it).
- **Real land:** hills, a snowy mountain behind the cliffs, a lake with jetty and islet, two streams, woods by district (oak, birch, spruce; cherry in the south-east).
- **It grows into its neighbours:** the last 50 blocks turn to nether ground, end stone or red sand, ragged; on the Mars side the land also climbs to the height Mars really has there (`marsAt`). A gate of that land's stone in each corner.
- **A road** all round, level, through the mountain by a tunnel. **Four avenues** from the wings' far doors to the edge.
- **Eight plots** (`PLOTS`), 40 x 40, level, lit at the corners. All free again since layout 27.

## One bedrock, one height (second round, his order and answers 2026-12-30)
Every land keeps its own terrain, has its bedrock at y -64 and meets the island at y 64. `zoo_terrain.js` says how; in short:
- **Overworld:** not moved at all. Before the first piece is copied, `scout` tries up to 8 places far out in his world for dry ground near y 64 along the island's edge and keeps the best (`qol:zoo_over_src`). What still differs is sloped over 16 blocks (`seam`).
- **Mars:** starts at the place `MARS_AT` on its map: ground 122 to 133 above bedrock along the whole edge, found by a search over the map. The rim of Valles Marineris is 10 to 110 blocks past the north edge, close behind the gate, and drops some 120 blocks. The map goes round east to west; its ice wall ends the north, 2,592 blocks away. **Its alien towns (2.84.0, greenlit):** `zoo_mars.js` hands `marsFills` the same towns the map has; nearest at zoo 544 -16, then 864 -416. Settlers only near somebody (`tendSettlers`); no doors that open by themselves and no beds at night there, that code runs on Mars only. No temple: it exists once. A tile marked "1" (made before) is made again if a town stands on it, new ones are marked "2".
- **Nether:** moved down 64, so its lava sea lies at y -33. "The upper layer of waste netherrack is entirely peeled to reveal the nether lowlands (or so they would seem from the other dimensions)": copied up to its y 100, then cut by `netherTop` (valleys and hills, my choice of shape). A scree slope (`apron`) leads down from every border, a dark stone way from the gate, always one step at a time.
- **End:** "as if it was at spawn": its 0 0 lies at 256 256, so main island and pillars begin at the island's corner. Void below, as in the real one. Its portal is taken out, or it would throw him out of the zoo.
- **The island** is solid down to the bedrock (`below`), with bands of other stone; towards the End a cliff that draws in with depth.
- Ground of an older version is cleared and made again (`qol:zoo_land2_`).

## The sewer (`zoo_sewer.js`), his design
"Both entrances would be underwater (a cave in the lake and the sinkhole where the river ends) and somewhere inside it it opens to a huge tunnel with advanced block greeble techniques ... big enough to carry both water and air." Under the west avenue, 120 long, 23 wide, 25 high from bed to crown; channel 11 wide and 7 deep, walks on both sides, ribs, eight bays of four kinds (drain, pipes and valve, workmen's niche, fallen wall), two bridges, a round hall with a great valve. Its water stands at y 38 and both caves come in below that line, so nothing can run out.
**His question (2026-12-30): does it get in the way of the safari or of the museum?** The safari: no, all 32 rooms stay 5 blocks clear. The museum: the round hall stood under the west corridor and its light shaft would have come up inside the wing after about five more exhibits. So the hall moved north of the corridor (`HALL`, z -38), its grating lies in the grass there, and under the corridor only the plain vault runs, below y 59. Swapping the falls was not needed.
New for it: a river in the north-west (`RIVER`), from a spring near the edge to the sinkhole.

## Rules for growth
- **A plot's number has a fixed place: never renumber or move one.** Building on it: give it a `use` (the lamps at its corners go) and add its fills in `grounds()`.
- An amenity elsewhere needs a line in `PADS`, or a hill may grow through it. `tests/island_test.mjs` checks both.
- A longer wing takes ground from its avenue by itself; past the edge it makes its own strip, as before.
- The land is made one tile at a time (`country`), about 50,000 fills in all, at most some 4,000 a tile. `design()` in `zoo.js` gives everything at once: tests and pictures only.
- Past `CORE` a rebuild clears to the sky, because the endless lands may already stand there in an older world.

## The amenities, dressed (2.84.0, T44)
`zoo_outdoors.js`: `stands`, `track`, `ruins` (called from `zoo_games.js`), `crags`, `residence` (from `grounds()`). His first rule, one ring of stands between track and court, is replaced (below). Lanes, court, posts, gaps and heights did not move; `tests/games_test.mjs` and `tests/zoo_mars_test.mjs` hold them. Look: `python3 tools/amenity_view.py OUTDIR`. Left plain on purpose: the performance hall (it measures) and the kangaroo's pouch. Free: eight plots, safari room 8.

Look: `python3 tools/zoo_island_view.py OUTDIR` (pictures), `python3 tools/zoo_map.py` (the one map, `images/zoo_map.png`, redrawn 2026-12-30: whole dimension, cut, every floor, sewer, safari; gold numbers are dioramas. The Overworld and End on it are only sketched, they are copies of his world). Unknown until he plays: how long building takes on his phone.

## The court, with bosses (2026-12-30, held with T11)

Humbaba and five of the game's own (`GUESTS`) can be picked at the arena post. Animals now look for a family **or a tag** of the same name (`make_arena.py`), because the game's own creatures cannot get a family. Details: [fight](../../playgrounds/T11-humbaba/fight.md).

**2.92.0 (2026-12-31), his order:** the court fills all the ground inside the track; the stands belong outside it ("it should have been outside the track to begin with"); the whole ground moved outwards a little so that the awnings keep clear of the museum (4 east, 3 south; awning to museum 7 blocks); bell and race clock stand side by side (`POSTS`). Humbaba hangs on his own half and looks at the other: his star can lie turned (`points`, a radius of 109 is a star of 9 with his post east). Mine: blue is now the half by the bell, red the far one; fighters begin 28 blocks apart, because the animals look for a foe within 40; no stand to the east, only trees; the start sign has one leg, the other would stand on the court.
