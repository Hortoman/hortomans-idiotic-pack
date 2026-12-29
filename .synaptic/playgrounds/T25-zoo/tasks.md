# Zoo dimension

**Goal:** a museum world to test everything, instead of a testing world. · **Row:** T25

## Specs (his words, 2026-12-28, tidied)

- S1: a custom dimension, for now reached only from the Cheats menu.
- S2: every mod feature ready to test.
- S3: every mod item, and every item needed to lure and tame the animals.
- S4: every animal in a small enclosure with glass walls, all visible from a network of hallways, like a museum.
- S5: it updates to show all content whenever content is added.
- S6 (2026-12-28, second order): like a superflat world, with water falling into the void, a dome, forests and terrain nearby, cliffs, platforms to test mounts, a trail or track, and a large pond. No old unused ant models.
- S7 (2026-12-28, third order): the layout is open to the museum growing, maybe without end: for now in length, later north, south and west wings (plan only). Spawn and utilities in the exact centre, where the four wings will meet; the amenities round it.

- S8 (2026-12-28, fourth order): note for the future: the museum will grow indefinitely, and the amenities will need to expand to cover it.
- S9 (2026-12-28, fifth order): the central floating island is the dimension's origin. Each quadrant gets the natural terrain of one dimension: north-west Overworld, south-west Nether, north-east Mars, south-east End. The terrain meets the central island and zoo at about the same height. He invited questions first.

- S10 (2026-12-28, his answers): copy real land from his world; the island complex is the centre, like Kami's small heavenly house in Dragon Ball; the lands generate like a regular dimension, only chosen by coordinates, all four mixed for ease of testing. He also asked for buildings like those on Little Saint James: **not done and not to be done** (children were abused there). The island has an original villa terrace instead.

- S11 (2026-12-29): commit to the four-wing museum and prepare it for ever longer arms. He will test later.

## Tasks

- [x] T25.1 Check what the game allows for a custom dimension from scripts (there is a `DimensionRegistry` since about 26.x) against the pack's script version
- [x] T25.2 Plan the museum; exhibits come from the pack's own lists, and a test fails when something is missing (S5)
- [x] T25.3 Build: dimension, halls, enclosures, supply room, the way in and out
- [x] T25.4 Features that need more than a room (events, Babel, Mars, nests): a button or a wing for each
- [ ] T25.5 He tests it

## Log

- 2026-12-29, his order: every size of every mob. 2.61.0, mock-tested: young and teenage have their own boxes, and are kept at that size.

- 2026-12-28, he: some enclosures are empty. Cause not confirmed; a guess of mine is Peaceful (removes the `monster` family). 2.46.0 reports empty boxes and the error; found and fixed: mosasaur, elasmosaur, anomalocaris and jaekelopterus had dry boxes.
- 2026-12-28, first look: custom dimensions exist in Bedrock. Only an empty (void) world, no portals or commands: a script moves you in and out, builds the museum and keeps it loaded. Sources: [Bedrock Wiki](https://wiki.bedrock.dev/world-generation/dimensions), [DimensionRegistry](https://jaylydev.github.io/scriptapi-docs/latest/classes/_minecraft_server.DimensionRegistry.html). Still open for T25.1: which `@minecraft/server` version is needed (the pack uses 2.5.0) and whether it needs a beta switch.
- 2026-12-28, T25.1: no script upgrade needed. The pack already has two custom dimensions as JSON (`dimensions/`, Mars and the pouch, 26.50); the zoo is the third.
- 2026-12-28, T25.2 and T25.3, built in 2.40.0, mock-tested (`tests/zoo_test.mjs`): `make_zoo.py` writes `scripts/zoo_data.js`; `scripts/zoo.js` builds, stocks, populates; the museum rebuilds when that data changes. My choices: no doors in the boxes (break the glass, or spawn another in the yard), boxes 5 or 9 wide, open yard with a pool.
- 2026-12-28, his order: creatures carry their default name as name tag so they do not despawn (the zoo does this).
- 2026-12-28, T25.4: events triggered from Cheats run in the yard, Mars has its own page; Babel and anthills stay overworld only (my choice).
- 2026-12-28, audit (T28, 2.50.2): checked against S1 to S5; luring and taming items are all in the chests. S2 gap left: Babel and anthills still need the overworld (my choice).
- 2026-12-28, 2.51.0 (lamarck2), mock-tested: rebuilt as a floating island (`zoo_land.js`); the three Ant Probe test mobs are deleted. My choices: the dimension stays a void one and the script lays superflat layers in it; the dome covers the museum; only the museum stays ticking during a visit. To check in game: build time on the phone, whether the water falls, mounts on the track, pond and platforms.
- 2026-12-28, 2.52.0 (lamarck2), mock-tested: hub at 0 0; wings are named in `WINGS` in `zoo_land.js` (add a name to open one); corridors are 28 to each side of an axis and everything else stays in the corners of a 256 square; the island gets a strip under a wing that outgrows it; building goes one 128 tile at a time. Limits to watch: build time grows with size, and 32 supply chests.
- 2026-12-28, S9 checked (lamarck2): a custom dimension can only be empty ([Bedrock Wiki](https://wiki.bedrock.dev/world-generation/world-generation-intro)), so the game will not generate terrain there. Ways: copy real land from his world's Overworld, Nether and End with structures and compute Mars with our own generator (my recommendation, not tried), or draw look-alikes by script. Questions asked; nothing built yet.
- 2026-12-28, 2.54.0 (lamarck2), mock-tested: `zoo_terrain.js`, one 64-block tile at a time within 96 of a player. Zoo height now -64 to 319; rim removed. Source offsets: Overworld -48000 -48000, Nether -8000 +8000 (heights 5 to 62, moved up 32), End +1024 +1024, Mars 400 blocks south of the landing. Overworld height is measured once so its ground meets the island. Unproven: that the game generates never-visited chunks under a ticking area, the copy call, speed on a phone. Mars tombs and towns are not included.
- 2026-12-29, 2.55.0 (lamarck2), mock-tested up to 2000 animals: all four wings open. An arm past the central square gets a strip cleared from -64 to 319; ground left open by a shortened arm is made again. Still to do for long arms: S8 (amenities expanding with the museum) is not built, and the whole zoo rebuilds when content changes, so build time grows with length.
- 2026-12-29, 2.56.0–2.58.0: Hub-first sequential `64×64` streaming with hover, preload ticking areas, rollback, 5s probe, and `zoo_diag.js` JSON diagnostics; confirmed loading on Android (2026-12-29). The glass dome (`y=82..86`) and quartz ribs (`x=0`/`z=0`/`u=24+12k`) drove the minimap's 2-step glass probe, 5×5 median anchor, pale quartz facade, and 1-row thin-arch cap.
