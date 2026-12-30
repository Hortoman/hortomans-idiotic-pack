# T40: every build, rebuilt better

His order (2026-12-30): check all generated structures (museum, zoo island, martian temple, Babel, anthill, Mars and Babel houses), upgrade them, make them change the terrain near them and their own generation so they fit naturally and look alive; study building techniques; **start with Babel**; ask him about the spirit and intent of every build, for example the Humbaba arena on top.

- [x] T40.1 Look at Babel as built (`python3 tools/babel_view.py OUTDIR`)
- [x] T40.2 Three shapes, `babel_shapes.png`
- [x] T40.3 His answers on Babel: in [its note](../../knowledge/game/babel.md)
- [x] T40.4 Babel built and released, 2.72.0 (`tests/babel_test.mjs`, proofs in `babel_tower.py`)
- [ ] T40.4b The whole tower from world generation: test on the official server, [how](../../knowledge/game/babel.md)
- [x] T40.5 Babel's town, 2.73.0 (`tests/babel_test.mjs`): ruined, follows the land, lanes, clustered houses, dry canals and fields, thinning out (his answer)
- [ ] T40.6 The martian temple (Tomb of the Iron Pharaoh): looked at (`python3 tools/tomb_view.py OUTDIR`), questions asked 2026-12-30, then build
- [ ] T40.7 Then Mars houses, anthill, zoo island, museum: look, ask, build, one at a time

## What I found in the Tomb (2026-12-30)
- The front is a flat slab whose west side and top stand clear of the canyon wall like a crate; the causeway from the landing is a plain sandstone wall over 30 high; the stairs down hang in the air on that side.
- Four equal colossi, no wear, no rubble; walls inside are one flat block; the hall ends in a blank wall.
- The Pharaoh's room is 17 x 17 and 9 high: too small for the fight of Nyarlathotep (T36), who is summoned there by his skull on an armor stand.

## Technique (sources read 2026-12-30)
- Gradients: order blocks by shade, never skip a step, no even sprinkling ("smallpox"), no flat layers. Wear where water runs: openings, corners, foot. [WesterosCraft](https://westeroscraft.com/docs/building/fundamentals/gradients)
- Terrain: no natural line straighter than about seven blocks; coarse dirt and plants at worn edges. [minecraft.net](https://www.minecraft.net/ja-jp/article/tutorial--tips-for-landscaping-and-terraforming)
- Etemenanki: mud-brick core, baked-brick skin with bitumen, about 91 m square, paired stairs on one side, a temple on top; the stele shows a tall first stage and buttressed walls. [Etemenanki](https://www.wikiwand.com/en/articles/Etemenanki), [ziggurats](https://archeologie.culture.gouv.fr/orient-cuneiforme/en/architecture-ziggurat)
- Jigsaw: limit 128 blocks from the centre (today 96 are used, 32 spare each side); `terrain_adaptation` can ease the ground. [Bedrock Wiki](https://wiki.bedrock.dev/world-generation/jigsaw-structures)
