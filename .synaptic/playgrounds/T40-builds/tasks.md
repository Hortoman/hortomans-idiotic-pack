# T40: every build, rebuilt better

His order (2026-12-30): check all generated structures (museum, zoo island, martian temple, Babel, anthill, Mars and Babel houses), upgrade them, make them change the terrain near them and their own generation so they fit naturally and look alive; study building techniques; **start with Babel**; ask him about the spirit and intent of every build, for example the Humbaba arena on top.

- [x] T40.1 Look at Babel as built (`python3 tools/babel_view.py OUTDIR`)
- [x] T40.2 Three shapes, `babel_shapes.png` (`python3 tools/babel_shapes.py OUT.png`)
- [ ] T40.3 His answers on Babel
- [ ] T40.4 Babel built and released
- [ ] T40.5 Babel's houses, then martian temple, Mars houses, anthill, zoo island, museum: look, ask, build, one at a time

## What I found in Babel (2026-12-30)
- 38 copies of one storey with a needle on top, 8 wide: **no room for the arena** (Humbaba is about 6 tall). One flat wall material, no buttresses, no wear, a ruler-straight rim, no change to the land around.
- **A way round the broken dig (T13), not proven in game:** generation places blocks but not air. Fill the pit's air with an invisible block you can walk through (`light_block_0`) and generation carves the pit itself, at once; a script may turn it into air later, near players, in any order. Water needs its own cells: it may not flow through that block.

## Technique (sources read 2026-12-30)
- Gradients: order blocks by shade, never skip a step, no even sprinkling ("smallpox"), no flat layers. Wear where water runs: openings, corners, foot. [WesterosCraft](https://westeroscraft.com/docs/building/fundamentals/gradients)
- Terrain: no natural line straighter than about seven blocks; coarse dirt and plants at worn edges. [minecraft.net](https://www.minecraft.net/ja-jp/article/tutorial--tips-for-landscaping-and-terraforming)
- Etemenanki: mud-brick core, baked-brick skin with bitumen, about 91 m square, paired stairs on one side, a temple on top; the stele shows a tall first stage and buttressed walls. [Etemenanki](https://www.wikiwand.com/en/articles/Etemenanki), [ziggurats](https://archeologie.culture.gouv.fr/orient-cuneiforme/en/architecture-ziggurat)
- Jigsaw: limit 128 blocks from the centre (today 96 are used, 32 spare each side); `terrain_adaptation` can ease the ground. [Bedrock Wiki](https://wiki.bedrock.dev/world-generation/jigsaw-structures)
