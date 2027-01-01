---
description: "Mars today: one flat map that wraps, the landing town and the temple of the black pharaoh, travel, and what he wants next"
type: knowledge
status: active
updated: "2026-12-30"
tags: [game, mars]
---

# Mars

**One flat, continuous map** since 2.11.0. The cube planet of 2.9.0 and 2.10.0 is gone: he found the edges janky, and gravity cannot turn in Bedrock.

- **Size** 8192 x 4096, made from real altitude data. Walk east or west for ever: 24 blocks past the line you are moved one map width, and the ground there is identical. North and south end in an ice wall.
- **Heights** y = 96 + 10 per km. Canyon about 130 deep at the landing, Olympus Mons up to about y 310.
- **Look:** red sand and sandstone, layered cliffs, basalt volcanoes, polar ice, clay plains in the north; orange sky instead of fog (his request).
- **Built by script** as you walk; you hover until the ground exists. Changes only reach land not visited before. Needs Minecraft 26.50.
- **Ores:** one per terracotta colour, big coltan veins in the plain one (2.20.0). Since 2.41.0 set by depth (share of column height: iron middle, gold and redstone low, coltan low-middle) and rare just under the surface; the numbers are my choice (`DEPTH` in `marsgeo.js`). See [guns](guns.md).
- **Underground (2.41.0):** solid to bedrock at y 0; one sediment sequence everywhere, basalt and ice only lie on top. Worst chunk 1097 fill commands of 1500, so caves have about 400 to spend.
- **Landforms (2.80.0, T42):** `mars_forms.js`, called by `heightIn` (shape), `ground` (skin) and `chunkBoxes` (towers' caps, arches, boulders). His words: "in areas of the map that fit ... the map wouldnt look any different really but people on the ground would notice the diversity". Real places: chaos regions, rims of Valles Marineris, dark basalt (dark dunes, as in reality), the dune belt under the north polar cap, old southern highlands; never on the volcanoes. `wild` in `marsgeo.js` keeps landing, temple, hell, menu sights and towns out (`mars_spots.js` knows the towns). `tools/mars_forms_view.py`, map `images/mars_biomes.png`. Sharp lone cones on Mars are real mountains of the data, not a fault.
- **Alien towns (rebuilt 2.80.0):** `mars_towns.js`, look of the landing town: shells of radius 4, sand banks, glass farm at +14, lamps. `tools/mars_town_view.py`. A chunk with a town takes up to about 2100 commands.
- **Green underworld (2.79.0, T42):** `mars_deep.js`. His idea, 2026-12-30: "a true voyage to the centre of the earth type deal", dead tubes that "connect to an entire nether like subterranean green ecosystem"; the red forests stay in the basins "as if they were close enough to aquifers", with "intertidal zones" where "the underground and the red forests compete for domination". One level for the planet, water y 22; highlands lie 50 above its roof, the red lowlands on it. `net` says where it is, `fallen` where the roof is gone (only under `redZone`), `rule` who wins, `above` where green has come up. `shy` keeps it from the landing, temple, hell and the Hellas jump. No worm caves beside its lakes. Green air `qol:deep_fog`.
- **Lava tubes (2.43.0, rebuilt 2.79.0):** `mars_tubes.js`; mouth on land above y 78, end on the underworld's ground, never across a canyon; where a tube breaks through the roof below, a ridge of lava carries on (without it one fell 20 blocks). In a sample of 59, 57 could be walked from end to end. No plants in them (his answer; the moss of 2.43.0 is gone).
- Pictures: `tools/mars_deep_view.py`, `tools/mars_cut.py`. A chunk now takes up to about 1600 fill commands (tests allow 2000).
- **Caves (2.42.0):** `mars_caves.js`, cut as air after the ground. None where the ground is under 25 high or near the landing and Tomb. The map was not raised (my reading of his answer: basins get red forests instead).

- **Red forests (2.44.0):** `mars_flora.js`, zones in `redZone` (`marsgeo.js`): northern lowlands and deep basins, never Marineris, at least 700 from the landing (nearest about 800, east-north-east). Vanilla crimson blocks (my choice).

- **Fauna:** none. The Harpooner and Sailrunner of 2.45.0 were removed in 2.47.0: "they were a failure" (his words, 2026-12-28).

## The landing, the town and the temple (2.76.0, T40; 2.75.0 had the temple in the north wall, before that the Tomb of the Iron Pharaoh)

**His orders:** 2026-12-30, first: the black pharaoh built it for Nyarlathotep, the aliens moved in later; carved out of the living cliff; a descent with tricks. Then: "Redo the temple interior so the layout can make it work, also the exterior layout to make more sense": symmetrical sphinxes, an alien town at the landing, the temple on the other side of the canyon "so the bridge actually gets used", pyramids with the sphinxes and the town. "I liked the old sphynx design though. But the black pyrammid in the distance looks very cool": the sphinx is the first temple's, block for block; keep both.

- **One line, dx 0 from north to south** (all in `mars_tomb.py`, numbers at its top): town, steps, bridge at y 57, court, front at dz 118, hall, false tombs y 45, scales, gallery up, coffin y 84 (dz 164..208) under the great pyramid, hole, gate at dz 212, y 62.
- **Behind the gate (2.77.0):** hell, `mars_hell.py` with its own cells (dx = x - 128, dz = z + 207), its answers and rejections in [T41](../../playgrounds/T41-hell/tasks.md). Pieces only where something is not plain air; plain air is dug with `fill` (`AIR` in the data). `digBelow` in `mars.js` lays it after the ground; a chunk is then "2" instead of "1", and `olderGround` adds it to ground built before 2.77.0. Its red air is the fog `qol:hell_fog`. Pictures `tools/hell_view.py`, map of the whole way `tools/mars_map.py`. The export `HELL` is the place before the gate. The summoning stand comes there, not in the temple (his answer).
- **Going up inside** (my choice): from y 45 no room was left to go lower and still look down into hell from above; the coffin under the pyramid gives the pyramid a reason.
- **Files:** `mars_tomb.py` makes every block on the game's own ground (it runs `marsgeo.js` in node) and proves the walks; run by `babel_gen.py`. One structure per chunk, `structures/qol/tomb_<x>_<z>`; `mars.js` places it when that chunk's ground is laid. `mars_complex.js` loot and places, `mars_tomb_data.js` generated. Pictures: `python3 tools/tomb_view.py OUTDIR`. Parts drawn for the first temple keep their old numbers inside `with old():`.
- **Cut, not built:** what is cut away is air, so the layers of the rock run on over columns and statues.
- **Proofs:** from the pad every chest, place and doormat is walked to; with the gravel left alone the coffin is not reached; a cell is shut but for its gravel and leads home; the court is the same on both sides.
- **The town's houses** are ordinary ones for the game: `HOME` in `mars_towns.js`, `housesNear` for all towns together.
- **Seen from the landing:** the far side is beyond the chunks the game keeps, so `vista()` in `mars.js` holds 10 x 10 chunks with a ticking area until they are built once.
- **Old worlds:** "Rebuild temple & town" forgets today's chunks and those of the first temple (`wiped()`); every such chunk is emptied before its ground is laid.
- **The clue:** observers are the carved faces; they look at the real way.
- If `marsgeo.js` changes, run `babel_gen.py` again; `marsgeo_test` tells when the ground no longer fits.

## Trails grown by a slime mould (T64, 2027-01-01, held back; mock-tested)

**His order:** "find a slime mold algorythm to populate mars with trails between areas with towns and other actual landmarks like the temple and factory as nodes of the network". [The net](../../../tools/ares/pictures/mars_trails.jpg).

- **The algorithm:** Tero and others' equations for Physarum polycephalum ("Rules for biologically inspired adaptive network design", Science 2010, the railways of Tokyo): tubes that carry flow grow, the others wither. In ours the length of a tube is what it costs to **walk** it on the real ground, so the mould finds passes by itself. Jones' swarm of agents was not taken: it does not promise that two towns are joined.
- **Nodes, 231:** all 155 towns, the landing (east of its town), the factory's gate, its quarry, Olympus Mons, the canyon floor, Hellas; and 70 ways down into the underworld. Not the temple's own side of the canyon: the bridge joins it to the landing.
- **Caves weigh less** (his answer, 18:40, tidied: "make the trails that lead to entrances more basic and the ones connecting artificial structures have some lights, incomprehensible signs at crossroads with random gibberish, and give lower priority to caves especially in the north where they are more common; southern ones are important entrances to the underground; add some camps near some entrances and abandoned mine huts"). The mould lives twice: first it grows the roads between towns and landmarks, then thin feelers from the ways down to those roads. One way down for each area: south 54 (400 apart), north 16 (650 apart); the spacing is my choice.
- **Result:** 426 trails, 106 000 blocks, one net with ways round. Roads 5, 4 or 3 wide after how much the mould sent through, a lamp every 56, 84 or 112 blocks. Footpaths 2 wide in the south, 1 in the north, half worn away, no lamps.
- **Counted by walking** (`tools/mars/entrances_*`: lay all of Mars block by block, a quarter of an hour, walk it; result `entrances.json`): 2472 holes in the surface; 1942 are nooks or closed caves; 530 lead to green halls, 488 of those into the one great net, 430 when the holes of one entrance count once (211 lava tubes, 209 fallen-in hollows, 10 worm caves). 13 of the 226 tubes have no door one can walk through.
- **No trail closes a cave:** the first net had filled 17 of them. Now every door, hollow and ramp of a tube is shut for the mould, tubes and underworld are shaped by the bare ground (`bareAt`), and after every new growth the planet is walked again (`entrances_still.py`).
- **Beside the trails** (`mars_posts.js`, places in `mars_posts_data.js`): 23 camps (striped tents, one fallen, dead fire, mast, a grave, a barrel; they belong to the dead astronauts who wander about, my choice), 17 huts of miners (planks with holes, roof of our rusted iron, furnace, chest, a bit of track, ore), at two of three ways down in the south, one of four in the north; 199 signs at 104 crossroads, warped wood, each with its own gibberish, never the same, never a rude word by accident (tested).
- **On the ground:** the bed is part of `heightIn` (`natural` is the land without it), shoulders of four blocks, hardly ever steeper than a block up for a block forward. Darker tread (packed mud, brown terracotta; lighter on dark rock), as dust devils leave dark tracks on the real Mars. No tree, cave or boulder on them.
- **Files:** `make_trails.py` (two minutes; again when towns, factory or `marsgeo.js` change, then `mars_factory.py` by `babel_gen.py`), `scripts/mars_trails.js`, `mars_trails_data.js`. Pictures: `tools/trails_view.py`, `tools/trail_look.py`, `tools/post_look.py`.
- **Old worlds:** ground that was visited before keeps its look; there a trail begins at the edge of the new land.

## Travel

The Martian Beacon works both ways, under open sky, 3 seconds. The old gold platform is gone.

## What he wants next

- **T10, ordered 2026-12-28** ([tasks](../../playgrounds/T10-mars/tasks.md), his full words there): no bedrock underside, uneven layers and depth; long worm-like caves with rooms, like old Minecraft; moss, greenery and creatures; rarer minerals, fewer on the surface. The surface must stay as accurate as it is.
- **T8:** husk and parched in broken spacesuits, look A (his pick, 2026-12-26). Only the suit is ours; the body is the vanilla mob. `design/mars_undead.py`.

**Tested in game:** the dimension loads and travel works (2.9.0). He later saw the alien towns badly placed on the ground (fixed in 2.16.0). Mars, its towns and the cell work, he says (2026-12-27). Wrap line, Tomb and ores: not confirmed one by one.

Maps (his order, 2026-12-30: "satellite, biome, temple complex"; they replaced the four older ones): `python3 tools/mars_atlas.py images` draws `mars_satellite.jpg`, `mars_biomes.png` and `mars_under.jpg` (the underworld with its roof off, every tree where the game puts it, four windows of real blocks), `python3 tools/mars_map.py images/mars_temple_map.png` the temple with both storeys, side cut and hell, all from the code itself; the older maps of Mars are deleted, on his word (two old notes in `references/raw` still name them); run both again when towns, caves, forests or the temple change.
Files: `scripts/mars.js`, `marsgeo.js`, `mars_complex.js`, `mars_tomb.py`, `mars_data.js` (generated by `make_mars_data.py`).
Originals: [MARS](../../references/raw/2026-12-26/docs/MARS.md) (section 7 is current, sources at the end), [MARS_COMPLEX](../../references/raw/2026-12-26/docs/MARS_COMPLEX.md) (sizes of each room)
