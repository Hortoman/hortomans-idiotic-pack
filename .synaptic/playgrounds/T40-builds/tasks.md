# T40: every build, rebuilt better

His order (2026-12-30): check all generated structures (museum, zoo island, martian temple, Babel, anthill, Mars and Babel houses), upgrade them, make them change the terrain near them and their own generation so they fit naturally and look alive; study building techniques; **start with Babel**; ask him about the spirit and intent of every build, for example the Humbaba arena on top.

- [x] T40.1 Look at Babel as built (`python3 tools/babel_view.py OUTDIR`)
- [x] T40.2 Three shapes, `babel_shapes.png`
- [x] T40.3 His answers on Babel: in [its note](../../knowledge/game/babel.md)
- [x] T40.4 Babel built and released, 2.72.0 (`tests/babel_test.mjs`, proofs in `babel_tower.py`)
- [ ] T40.4b The whole tower from world generation: test on the official server, [how](../../knowledge/game/babel.md)
- [x] T40.5 Babel's town, 2.73.0 (`tests/babel_test.mjs`): ruined, follows the land, lanes, clustered houses, dry canals and fields, thinning out (his answer)
- [x] T40.6 The martian temple, 2.75.0 (proofs in `mars_tomb.py`, `tests/mars_test.mjs`): [mars](../../knowledge/game/mars.md)
- [x] T40.8 Landing, town and temple on one line, 2.76.0 (his order 2026-12-30; proofs in `mars_tomb.py`): [mars](../../knowledge/game/mars.md)
- Mars towns (the one at the landing is done; the other four kinds can take its domes and greenhouses), his answer 2026-12-30: alien settlers, lived in; domes half dug in, lights, farms; the same aliens as in the temple.
- [x] T40.9 (2.79.0) Mended: the straight northern edge of the red forests ([mars](../../knowledge/game/mars.md))
- **His order, 2026-12-30 09:03:** "Finish mars and ship it then well continue with the generation updates but will hold off on pushing them until all are finished". So: Mars (T42.4 and the other Mars towns) in one release; then anthill, zoo island and museum built one after the other, committed when tested but with NO new version number until all three are done.
- [x] T40.10 The towns of Mars, 2.80.0
- **His answers on the last three (2026-12-30):**
  - Anthill outside: by biome (craters on grass, a clay tower in savanna and desert, a needle heap in forests).
  - Nest inside: a real colony (branching tunnels, fungus gardens, rubbish room, store of stolen things, larva rooms, queen), "but check alfaros notes on the megafauna biome intersctions to implement on his new ants, its been totally revised".
  - Zoo island: "The spirit of the museum layout and future proofing ideas are sacred to the zoo dimension, so are the amenities, any change must make sure nothing is broken or will conflict, an overhaul to the island in size and scope is due but the spirit of it has to be maintained from the current iteration which is functional enough."
  - Museum: dioramas (start with one wing), settle it into the land, richer decoration inside.
- **Held work lies on the branch `hold/anthill-zoo-museum`**, not on main, because every chat releases from main and he wants these three out together. Continue there; merge it when all three are done. Done on it: anthill (T40.11), zoo island (T40.12). Next: the museum (settle it into the land, richer decoration, dioramas in one wing).
- **His second round on the island (2026-12-30 10:15):** likes the trails and the gates. All lands must keep their natural terrain and still meet the island at one height, on one bedrock. His answers: **Nether** on the shared bedrock, "the upper layer of waste netherrack is entirely peeled to reveal the nether lowlands (or so they would seem from the other dimensions)"; **sewer** from the lake to a river in the north-west: "Both entrances would be underwater (a cave in the lake and the sinkhole where the river ends) and somewhere inside it it opens to a huge tunnel with advanced block greeble techniques from human mcbuilders big enough to carry both water and air"; **End** real void below, "generated as if it was at spawn ... if just outside of the island theres the end pillars and end of the inner end island that would be prefered". The island gets a full underground.
- [x] T40.13 Built so, on branch `hold/anthill-zoo-museum` (`tests/island_test.mjs`, `tests/zoo_terrain_test.mjs`): [zoo island](../../knowledge/game/zoo-island.md)
- [x] T40.14 (his orders 2026-12-30 10:42) Sewer checked against safari and museum and moved clear; the [spirit of the zoo](../../knowledge/game/zoo-spirit.md) written; six safari rooms and the dioramas of the east wing built; museum settled into the land, richer inside (`tests/zoo_test.mjs`, `tests/island_test.mjs`)
- [ ] T40.7 Then anthill, zoo island, museum: look, ask, build, one at a time. **No release until all three are done** (his order above)

## Technique (sources read 2026-12-30)
- Gradients: order blocks by shade, never skip a step, no even sprinkling ("smallpox"), no flat layers. Wear where water runs: openings, corners, foot. [WesterosCraft](https://westeroscraft.com/docs/building/fundamentals/gradients)
- Terrain: no natural line straighter than about seven blocks; coarse dirt and plants at worn edges. [minecraft.net](https://www.minecraft.net/ja-jp/article/tutorial--tips-for-landscaping-and-terraforming)
- Etemenanki: mud-brick core, baked-brick skin with bitumen, about 91 m square, paired stairs on one side, a temple on top; the stele shows a tall first stage and buttressed walls. [Etemenanki](https://www.wikiwand.com/en/articles/Etemenanki), [ziggurats](https://archeologie.culture.gouv.fr/orient-cuneiforme/en/architecture-ziggurat)
- Jigsaw: limit 128 blocks from the centre (today 96 are used, 32 spare each side); `terrain_adaptation` can ease the ground. [Bedrock Wiki](https://wiki.bedrock.dev/world-generation/jigsaw-structures)
