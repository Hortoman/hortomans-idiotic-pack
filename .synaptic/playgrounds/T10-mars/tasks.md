# Mars overhaul

**Goal:** Mars terrain and minerals as cohesive and professional as vanilla, caves, then creatures. · **Row:** T10 · **Notes:** [Mars](../../knowledge/game/mars.md)

## His order (2026-12-28 03:12, typos tidied)

"Leave the testing on hold for now, I'll inform. Let's do the martian caves. Remember I showed you the bottom of the world? Chunks didn't load until the world bottom and there was no bedrock. I need for Mars to have a continuous sediment sequence, as there are areas with unconformities in the terracotta, for the mineral veins to not generate so much on the surface; try and take inspiration from vanilla ores and their height distributions while keeping them in their own layers. Also I noticed our custom ores are not affected by mining speed. Tldr make Mars terrain and mineral generation more cohesive and professional (up to vanilla standards) and then we can start thinking about natural generation. I want Mars to be realistic, as the surface is based on reality, but also not boring, so I want to populate it with semi-obscure sci-fi and spec-evo creatures. Some cursorial and desertic ones for the surface and some more fantastical and alien for the verdant underground caves. Those could be inhabited magma tubes with bioluminescent vegetation and full of mosses and small underground rivers and lakes. We could also make a red weed like in The War of the Worlds for the surface, with red forests for the northern lowlands as a surprise, since they'd be far from spawn. First an overhaul to Mars, then the creatures. Ideas for now: surface: arrowtongue from Darwin IV, its prey the daggerwrist, the skewer (flier), the bladderhorn. The future predator from Primeval. A sandworm, not too big, but capable of swimming underground and lunging from it. Undecided for the cave biomes but I appreciate more ideas from media and projects like Snaiad, Serina, Darwin, All Tomorrows, After Man, etc."

Then (03:13): "Annotate everything first in case you run out, so another instance will follow."

## Order of work

Terrain first, creatures after. A working pack after each step. The surface stays as accurate as it is.

- [x] T10.1 Custom ores mine faster with better pickaxes: pickaxe and tier tags, hardness 3 (`make_ores.py`, `blocks/`). Ships in 2.41.0, untested in game
- [x] T10.2 Ground down to y 0 with a bedrock floor: `chunkBoxes`, `bedrockAt` (mock-tested)
- [x] T10.3 One sediment sequence everywhere: `SEDIMENT` in `marsgeo.js` (mock-tested)
- [x] T10.4 Ores by depth, rare at the surface: `DEPTH` in `marsgeo.js` (mock-tested)
- [x] T10.5 Caves: worms with rooms, `scripts/mars_caves.js` (mock-tested, 2.42.0)
- [x] T10.6 Magma tubes: `scripts/mars_tubes.js`, vanilla glowing plants (my choice), level so water stays (mock-tested, 2.43.0)
- [x] T10.7 Red weed and red forests: `scripts/mars_flora.js`, northern lowlands and deep basins (mock-tested, 2.44.0)
- [ ] T10.8 Then natural generation and the creatures (proposals P21 to P23)

## His answers (2026-12-28)

- Caves as common as in old Minecraft. A few open to the surface, mostly in cliffs.
- Asked whether to raise the map: "basins would have their own red forests, and canyons like marineris would have caves intersecting with it". My reading: do not raise it.

## Log

- 2026-12-28: recorded. Cheap facts for the next step: `tests/marsgeo_test.mjs` checks chunks and commands per chunk (< 1500); chunks are built with `fill` boxes (`scripts/mars.js` `buildTick`), so filling to y 0 and caves add boxes; `mars_complex.js` and `mars_towns.js` set their own bottoms (`deepFor`).
- 2026-12-28: he said the mod is beta, do not worry about new generation changing old builds; do the terrain (T10.1 to T10.4), then the caves.
- 2026-12-28: asked him about the forest look and the first creatures; T10.8 waits for his answers.

## Asked 2026-12-28, waiting (* = my recommendation)

1. First creatures: a hunter and prey pair (arrowtongue and daggerwrist roles)*, the sandworm, the flier, the future predator.
2. Sandworm size: horse, bus*, house.
3. Look of our versions: close to the source in silhouette with own details*, very alien, more like real Earth animals.
4. Green caves: glowing grazers and an ambush predator*, water life for rivers and lakes, something humanlike in the All Tomorrows way.
